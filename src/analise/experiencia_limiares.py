"""Experiência descritiva P-11 (E33): curva de limiares dos alertas, P90 no produto e |z| >= 3 no atributo.

Pré-registo: docs/ideias.md, «P-11» e «Regras comuns às P-11, P-12 e P-14 a P-18». Os limiares oficiais
(`deteccao_precoce.PERCENTIL_ALERTA = 0.9`, `indicadores.LIMIAR_Z = 3.0`) ficam como estão: a curva descreve o que se
ganha e o que se perde em precisão e cobertura ao mudar o limiar, sobre dados já vistos, e não escolhe nenhum.

Produto (dw.fact_previsao, nível produto, 4 cortes de 2019, 5 modelos do catálogo, só produtos com valor_real):
  alerta(P) = percentil_previsto >= P, com P = 0,80 … 0,95 (16 valores); o alvo fica fixo, o top-10% real de cada corte
  (valor_real >= quantil 0,9 do corte, como em avaliacao_alertas.resumo_antecedencia). Por modelo e P, com os 4 cortes
  juntos: alertas, verdadeiros positivos, precisão, cobertura e fração de produtos marcados (com o mínimo e o máximo por
  corte). A linha «P90 oficial» (regra `classe_alerta`) usa a classe guardada e reproduz ml.antecedencia_deteccao.

Atributo (dw.fact_tendencia_atributo, semanas com z): alerta(L) com a regra de indicadores.py e L no lugar de 3,
L = 2,00 … 3,50; persistência, taxa de base e lift com as funções publicadas (avaliacao_alertas.persistencia_por_semana
e resumo_persistencia), com a coluna `alerta` recalculada; cobertura semanal dentro da curva; quase-alertas
(2 <= |z| < 3) contra as semanas com |z| < 2.

Só leitura: lê o DW com SELECT numa transação READ ONLY, não regista execuções em ctl e não escreve em nenhuma base.
Antes e depois do cálculo regista um resumo MD5 (por SELECT) das 8 tabelas das regras comuns; se os dois diferirem, ou se
as verificações do registo falharem, não grava os CSV.

Uso (a partir da raiz do projeto, com a stack a correr):
    python -m src.analise.experiencia_limiares                 # calcula, verifica e grava os 2 CSV do Anexo G
    python -m src.analise.experiencia_limiares --so-md5        # só o resumo MD5 das 8 tabelas
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import sys
import time
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.analise.avaliacao_alertas import (ALERTA_PRODUTO, COLUNAS_PERSISTENCIA, DIRECOES, LIMIAR_PERSISTENCIA,
                                           persistencia_por_semana, resumo_persistencia)
from src.analise.deteccao_precoce import CORTES_AVALIACAO, INGENUO, MODELOS, PERCENTIL_ALERTA
from src.analise.indicadores import LIMIAR_Z
from src.config import RAIZ_PROJETO, carregar_config
from src.utils.bd import criar_engine

# ---------------------------------------------------------------------- desenho registado (P-11)
LIMIARES_PRODUTO: tuple[float, ...] = tuple(k / 100 for k in range(80, 96))      # 0,80; 0,81; …; 0,95
LIMIARES_Z: tuple[float, ...] = (2.0, 2.25, 2.5, 2.75, 3.0, 3.25, 3.5)
QUASE_ALERTA: tuple[float, float] = (2.0, 3.0)                                     # 2 <= |z| < 3, base |z| < 2
CATALOGO: tuple[str, ...] = (INGENUO, *MODELOS)
CORTES = CORTES_AVALIACAO
M2 = "P_M2_TALOES"
LIFT_MINIMO_A1 = 2.0
TIPOS = ("categoria", "cor", "tecido", "todos")                                   # os de resumo_persistencia
NOMES_DIRECAO = {"subida_anomala": "subida", "queda_anomala": "queda"}
TABELAS_MD5 = ("dw.fact_previsao", "dw.fact_tendencia_atributo", "ml.avaliacao_deteccao", "ml.antecedencia_deteccao",
               "ml.persistencia_alertas", "ml.comparacao_atributo", "ml.robustez_deteccao", "ml.robustez_leitura")
TOLERANCIA_VERIFICACAO = 1e-12          # o registo pede reprodução exata; espera-se diferença 0

SAIDA = RAIZ_PROJETO / "docs" / "relatorio" / "anexos" / "repositorio"
CSV_PRODUTO, CSV_ATRIBUTO = "G_curva_limiares_produto.csv", "G_curva_limiares_atributo.csv"
COLUNAS_PRODUTO = ["modelo_codigo", "regra", "limiar", "n_cortes", "n_produtos", "n_top10", "n_alertas",
                   "n_verdadeiros", "precisao_alertas", "cobertura_alertas", "prop_marcados", "prop_marcados_min_corte",
                   "prop_marcados_max_corte", "precisao_min_corte", "precisao_max_corte", "cobertura_min_corte",
                   "cobertura_max_corte", "n_diferem_percentil_p90"]
COLUNAS_ATRIBUTO = ["grupo", "limiar_z", "limiar_z_sup", "tipo", "direcao", "n_alertas", "n_avaliaveis",
                    "n_persistentes", "taxa_persistencia", "taxa_base", "lift", "n_semanas_alvo", "cobertura_semanal"]
COLUNAS_DIVERGENCIA = ["modelo_codigo", "data_corte", "n_produtos", "n_percentil_p90", "n_classe_oficial", "n_diferem",
                       "n_so_percentil", "n_so_classe"]


# ====================================================================== atributo
def classificar_z(z, limiar: float) -> pd.Series:
    """A regra de indicadores.py (`calcular_indicadores`) com `limiar` no lugar de LIMIAR_Z: subida se z >= L, queda se
    z <= −L, normal se |z| < L; nulo sem z."""
    z = pd.Series(z, dtype="float64")
    rotulo = np.where(z >= limiar, "subida_anomala", np.where(z <= -limiar, "queda_anomala", "normal"))
    return pd.Series(rotulo, index=z.index, dtype=object).where(z.notna())


def classificar_quase_alerta(z, inferior: float = QUASE_ALERTA[0], superior: float = QUASE_ALERTA[1]) -> pd.Series:
    """Quase-alertas: inferior <= |z| < superior, com o sentido dado pelo sinal de z; normal se |z| < inferior. As semanas
    com |z| >= superior (e sem z) ficam nulas: saem da comparação, mas o seu crescimento continua na série."""
    z = pd.Series(z, dtype="float64")
    a = z.abs()
    rotulo = np.where(a < inferior, "normal", np.where(z > 0, "subida_anomala", "queda_anomala"))
    return pd.Series(rotulo, index=z.index, dtype=object).where(z.notna() & (a < superior))


def cobertura_semanal(por_semana: pd.DataFrame, tipos: pd.Series,
                      limiar: float = LIMIAR_PERSISTENCIA) -> pd.DataFrame:
    """Alertas persistentes num sentido ÷ semanas avaliáveis (com z e z futuro) seguidas de um desvio >= 1 MAD nesse
    sentido, por tipo de atributo (como resumo_persistencia) e por sentido."""
    d = por_semana.assign(tipo=por_semana["atributo_key"].map(tipos))
    linhas = []
    for tipo in TIPOS:
        t = d if tipo == "todos" else d[d["tipo"] == tipo]
        avaliaveis = t[t["z_futuro"].notna()]
        for direcao, sinal in DIRECOES.items():
            alvo = avaliaveis[sinal * avaliaveis["z_futuro"] >= limiar]
            persistentes = int((alvo["alerta"] == direcao).sum())
            linhas.append({"tipo": tipo, "direcao": direcao, "n_semanas_alvo": len(alvo),
                           "cobertura_semanal": persistentes / len(alvo) if len(alvo) else np.nan})
    return pd.DataFrame(linhas, columns=["tipo", "direcao", "n_semanas_alvo", "cobertura_semanal"])


def curva_atributo(ind: pd.DataFrame, tipos: pd.Series, limiares=LIMIARES_Z) -> pd.DataFrame:
    """Persistência, taxa de base, lift e cobertura semanal para cada L, com as funções publicadas e `alerta`
    recalculado. `ind`: atributo_key, semana, crescimento_homologo, zscore_anomalia."""
    partes = []
    for limiar in limiares:
        por_semana = persistencia_por_semana(ind.assign(alerta=classificar_z(ind["zscore_anomalia"], limiar)))
        r = resumo_persistencia(por_semana, tipos).merge(cobertura_semanal(por_semana, tipos), on=["tipo", "direcao"],
                                                         how="left")
        partes.append(r.assign(grupo="curva", limiar_z=float(limiar), limiar_z_sup=np.nan))
    return pd.concat(partes, ignore_index=True)[COLUNAS_ATRIBUTO]


def quase_alertas(ind: pd.DataFrame, tipos: pd.Series, inferior: float = QUASE_ALERTA[0],
                  superior: float = QUASE_ALERTA[1]) -> pd.DataFrame:
    """Quase-alertas (inferior <= |z| < superior) contra as semanas com |z| < inferior, com as mesmas funções. A
    cobertura semanal só se mostra dentro da curva: aqui fica vazia."""
    rotulos = ind.assign(alerta=classificar_quase_alerta(ind["zscore_anomalia"], inferior, superior))
    r = resumo_persistencia(persistencia_por_semana(rotulos), tipos)
    return r.assign(grupo="quase_alerta", limiar_z=float(inferior), limiar_z_sup=float(superior),
                    n_semanas_alvo=np.nan, cobertura_semanal=np.nan)[COLUNAS_ATRIBUTO]


def tabela_atributo(ind: pd.DataFrame, tipos: pd.Series) -> pd.DataFrame:
    return pd.concat([curva_atributo(ind, tipos), quase_alertas(ind, tipos)], ignore_index=True)


# ====================================================================== produto
def com_alvo(prev: pd.DataFrame) -> pd.DataFrame:
    """Só produtos com valor_real, com o alvo fixo: top-10% real de cada modelo x corte (valor_real >= quantil 0,9,
    interpolação linear, como em avaliacao_alertas.resumo_antecedencia)."""
    p = prev[prev["valor_real"].notna()].copy()
    q = p.groupby(["modelo_codigo", "data_corte"])["valor_real"].transform(lambda s: s.quantile(PERCENTIL_ALERTA))
    p["top10"] = (p["valor_real"] >= q).astype(bool)
    return p


def _resumo(g: pd.DataFrame, alerta: pd.Series) -> dict:
    """Contagens com os cortes juntos, e o mínimo e o máximo por corte das três proporções (sem alertas num corte, a
    precisão desse corte fica indefinida e não entra no mínimo nem no máximo)."""
    alerta = alerta.astype(bool)
    d = pd.DataFrame({"corte": g["data_corte"], "alerta": alerta, "top": g["top10"], "vp": alerta & g["top10"]})
    c = d.groupby("corte").agg(n=("alerta", "size"), alertas=("alerta", "sum"), top=("top", "sum"), vp=("vp", "sum"))
    precisao = c["vp"] / c["alertas"].where(c["alertas"] > 0)
    cobertura = c["vp"] / c["top"].where(c["top"] > 0)
    marcados = c["alertas"] / c["n"]
    n, n_top, n_alertas, n_vp = (int(c[k].sum()) for k in ("n", "top", "alertas", "vp"))
    return {"n_cortes": len(c), "n_produtos": n, "n_top10": n_top, "n_alertas": n_alertas, "n_verdadeiros": n_vp,
            "precisao_alertas": n_vp / n_alertas if n_alertas else np.nan,
            "cobertura_alertas": n_vp / n_top if n_top else np.nan, "prop_marcados": n_alertas / n if n else np.nan,
            "prop_marcados_min_corte": float(marcados.min()), "prop_marcados_max_corte": float(marcados.max()),
            "precisao_min_corte": float(precisao.min()), "precisao_max_corte": float(precisao.max()),
            "cobertura_min_corte": float(cobertura.min()), "cobertura_max_corte": float(cobertura.max())}


def curva_produto(prev: pd.DataFrame, limiares=LIMIARES_PRODUTO) -> pd.DataFrame:
    """Por modelo: uma linha por limiar P (regra `percentil_previsto`) e a linha «P90 oficial» (regra `classe_alerta`),
    com o número de produtos em que (percentil >= 0,90) e (classe = aceleracao_forte) diferem."""
    p = com_alvo(prev)
    linhas = []
    for modelo, g in p.groupby("modelo_codigo", sort=True):
        for limiar in limiares:
            linhas.append({"modelo_codigo": modelo, "regra": "percentil_previsto", "limiar": float(limiar),
                           **_resumo(g, g["percentil_previsto"] >= limiar), "n_diferem_percentil_p90": np.nan})
        oficial = g["classe_alerta"].eq(ALERTA_PRODUTO)
        diferem = int(((g["percentil_previsto"] >= PERCENTIL_ALERTA) != oficial).sum())
        linhas.append({"modelo_codigo": modelo, "regra": "classe_alerta", "limiar": PERCENTIL_ALERTA,
                       **_resumo(g, oficial), "n_diferem_percentil_p90": diferem})
    return pd.DataFrame(linhas, columns=COLUNAS_PRODUTO)


def divergencias_p90(prev: pd.DataFrame) -> pd.DataFrame:
    """Por modelo e corte (produtos com valor_real): produtos em que (percentil_previsto >= 0,90) e
    (classe_alerta = aceleracao_forte) diferem, separados pelo lado da divergência."""
    p = prev[prev["valor_real"].notna()]
    linhas = []
    for (modelo, corte), g in p.groupby(["modelo_codigo", "data_corte"], sort=True):
        pct, classe = g["percentil_previsto"] >= PERCENTIL_ALERTA, g["classe_alerta"].eq(ALERTA_PRODUTO)
        linhas.append({"modelo_codigo": modelo, "data_corte": pd.Timestamp(corte).date(), "n_produtos": len(g),
                       "n_percentil_p90": int(pct.sum()), "n_classe_oficial": int(classe.sum()),
                       "n_diferem": int((pct != classe).sum()), "n_so_percentil": int((pct & ~classe).sum()),
                       "n_so_classe": int((classe & ~pct).sum())})
    return pd.DataFrame(linhas, columns=COLUNAS_DIVERGENCIA)


# ====================================================================== verificações antes de ler
def _comparar(novo: pd.DataFrame, oficial: pd.DataFrame, chave: list[str], inteiros: list[str],
              reais: list[str]) -> tuple[pd.DataFrame, float]:
    """Junta as duas tabelas pela chave; devolve as linhas que faltam de um dos lados ou diferem (inteiros iguais,
    reais a menos de TOLERANCIA_VERIFICACAO) e a maior diferença absoluta nos reais."""
    m = novo[chave + inteiros + reais].merge(oficial[chave + inteiros + reais], on=chave, how="outer",
                                            suffixes=("", "_oficial"), indicator=True)
    diferente = m["_merge"] != "both"
    maior = 0.0
    for k in inteiros:
        diferente |= m[k].astype("float64").ne(m[f"{k}_oficial"].astype("float64"))
    for k in reais:
        a, b = m[k].astype("float64").to_numpy(), m[f"{k}_oficial"].astype("float64").to_numpy()
        diferente |= ~np.isclose(a, b, rtol=0, atol=TOLERANCIA_VERIFICACAO, equal_nan=True)
        dif = np.abs(a - b)
        if np.isfinite(dif).any():
            maior = max(maior, float(np.nanmax(dif)))
    return m[diferente], maior


def comparar_persistencia(tabela: pd.DataFrame, oficial: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    l3 = tabela[(tabela["grupo"] == "curva") & (tabela["limiar_z"] == LIMIAR_Z)]
    return _comparar(l3, oficial, ["tipo", "direcao"], ["n_alertas", "n_avaliaveis", "n_persistentes"],
                     ["taxa_persistencia", "taxa_base", "lift"])


def diferencas_persistencia(tabela: pd.DataFrame, oficial: pd.DataFrame) -> list[str]:
    """Linhas (tipo, sentido) em que a curva em L = 3 não reproduz ml.persistencia_alertas."""
    return [f"{r.tipo} {r.direcao}" for r in comparar_persistencia(tabela, oficial)[0].itertuples()]


def comparar_antecedencia(curva: pd.DataFrame, oficial: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    p90 = curva[curva["regra"] == "classe_alerta"]
    return _comparar(p90, oficial, ["modelo_codigo"], ["n_cortes", "n_top10", "n_alertas", "n_verdadeiros"],
                     ["precisao_alertas", "cobertura_alertas"])


def diferencas_antecedencia(curva: pd.DataFrame, oficial: pd.DataFrame) -> list[str]:
    """Modelos em que a linha «P90 oficial» não reproduz ml.antecedencia_deteccao."""
    return [r.modelo_codigo for r in comparar_antecedencia(curva, oficial)[0].itertuples()]


# ====================================================================== regras de leitura fixadas no registo
def _dec(x: float, casas: int) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def _pct(x: float) -> str:
    return f"{_dec(100 * x, 1)} %"


def frase_produto(tabela: pd.DataFrame, modelo: str = M2) -> str:
    """Frase fixada: os valores do M2 nos extremos da grelha (P = 0,80 e P = 0,95), com os 4 cortes juntos."""
    t = tabela[(tabela["modelo_codigo"] == modelo) & (tabela["regra"] == "percentil_previsto")].set_index("limiar")
    p0, p1 = LIMIARES_PRODUTO[0], LIMIARES_PRODUTO[-1]
    a, b = t.loc[p0], t.loc[p1]
    return (f"Entre P = {_dec(p0, 2)} e P = {_dec(p1, 2)}, a precisão dos alertas do M2 vai de "
            f"{_pct(a['precisao_alertas'])} a {_pct(b['precisao_alertas'])}, a cobertura de "
            f"{_pct(a['cobertura_alertas'])} a {_pct(b['cobertura_alertas'])}, e os produtos marcados de "
            f"{_pct(a['prop_marcados'])} a {_pct(b['prop_marcados'])}.")


def leitura_a1(tabela: pd.DataFrame) -> tuple[str, str]:
    """A1: a frase mantém-se em toda a grelha se o lift (todos os tipos) for >= 2 nos dois sentidos em todos os L; se
    falhar, diz-se em que limiares e sentidos (um lift indefinido conta como falha)."""
    c = tabela[(tabela["grupo"] == "curva") & (tabela["tipo"] == "todos")]
    falhas = []
    for limiar in LIMIARES_Z:
        for direcao, nome in NOMES_DIRECAO.items():
            lift = float(c[(c["limiar_z"] == limiar) & (c["direcao"] == direcao)]["lift"].iloc[0])
            if not (math.isfinite(lift) and lift >= LIFT_MINIMO_A1):
                falhas.append(f"L = {_dec(limiar, 2)} ({nome}, "
                              + (f"lift {_dec(lift, 2)})" if math.isfinite(lift) else "sem lift calculável)"))
    frase = "A frase «os alertas persistem mais do que a taxa de base»"
    if not falhas:
        return "mantém-se", (f"{frase} mantém-se em toda a grelha (L de {_dec(LIMIARES_Z[0], 2)} a "
                             f"{_dec(LIMIARES_Z[-1], 2)}, nos dois sentidos, todos os tipos; lift mínimo "
                             f"{_dec(float(c['lift'].min()), 2)}).")
    if len(falhas) == 2 * len(LIMIARES_Z):
        return "falha em toda a grelha", f"{frase} (lift ≥ 2, todos os tipos) falha em toda a grelha: {'; '.join(falhas)}."
    return "falha em parte da grelha", (f"{frase} (lift ≥ 2, todos os tipos) falha em {'; '.join(falhas)}; "
                                        "mantém-se nos restantes limiares e sentidos da grelha.")


def leitura_a2(tabela: pd.DataFrame) -> tuple[str, str]:
    """A2: compara a taxa de persistência dos alertas com |z| >= 3 com a dos quase-alertas (todos os tipos), por
    sentido. Os lifts publicam-se ao lado, mas não decidem."""
    a = tabela[(tabela["grupo"] == "curva") & (tabela["limiar_z"] == LIMIAR_Z) & (tabela["tipo"] == "todos")] \
        .set_index("direcao")
    q = tabela[(tabela["grupo"] == "quase_alerta") & (tabela["tipo"] == "todos")].set_index("direcao")
    maior, partes = {}, []
    for direcao, nome in NOMES_DIRECAO.items():
        ta, tq = float(a.loc[direcao, "taxa_persistencia"]), float(q.loc[direcao, "taxa_persistencia"])
        maior[direcao] = ta > tq
        partes.append(f"{nome}: {_pct(ta)} contra {_pct(tq)}, lift {_dec(float(a.loc[direcao, 'lift']), 2)} contra "
                      f"{_dec(float(q.loc[direcao, 'lift']), 2)}")
    detalhe = "; ".join(partes)
    if all(maior.values()):
        return "nos dois sentidos", f"Um alerta com |z| ≥ 3 persiste mais do que um quase-alerta ({detalhe})."
    if any(maior.values()):
        nome = NOMES_DIRECAO[next(d for d, v in maior.items() if v)]
        return f"só na {nome}", (f"Um alerta com |z| ≥ 3 persiste mais do que um quase-alerta só na {nome} "
                                 f"({detalhe}).")
    return "em nenhum sentido", ("Com estes dados, um alerta com |z| ≥ 3 não persiste mais do que um quase-alerta "
                                 f"({detalhe}).")


# ====================================================================== resumo MD5 e CSV
def consultas_md5(tabelas=TABELAS_MD5) -> list[tuple[str, str]]:
    """Uma consulta SELECT por tabela: número de linhas e MD5 dos MD5 das linhas (texto da linha inteira), ordenados,
    para não depender da ordem física."""
    return [(t, f"SELECT count(*) AS linhas, md5(coalesce(string_agg(md5(x::text), '' ORDER BY md5(x::text)), '')) "
                f"AS md5 FROM {t} x") for t in tabelas]


def md5_global(resumo: pd.DataFrame) -> str:
    linhas = "\n".join(f"{r.tabela}:{r.linhas}:{r.md5}" for r in resumo.itertuples())
    return hashlib.md5(linhas.encode("utf-8")).hexdigest()


def resumo_md5(c: Connection) -> pd.DataFrame:
    linhas = []
    for tabela, sql in consultas_md5():
        r = c.execute(text(sql)).one()
        linhas.append({"tabela": tabela, "linhas": int(r.linhas), "md5": r.md5})
    return pd.DataFrame(linhas, columns=["tabela", "linhas", "md5"])


def formatar_valor(v) -> str:
    """Como o `\\copy … CSV` do psql nos G_*.csv: reais com a representação mais curta e exata (sem «.0» nos
    inteiros), inteiros sem casas e nulos vazios."""
    if v is None or v is pd.NA or v is pd.NaT:
        return ""
    if isinstance(v, (bool, np.bool_)):
        return "t" if v else "f"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        f = float(v)
        if math.isnan(f):
            return ""
        if math.isinf(f):
            return "Infinity" if f > 0 else "-Infinity"
        return str(int(f)) if f.is_integer() and abs(f) < 1e15 else repr(f)
    if isinstance(v, (pd.Timestamp, datetime)):
        return v.date().isoformat()
    if isinstance(v, date):
        return v.isoformat()
    return str(v)


def escrever_csv(df: pd.DataFrame, caminho: Path) -> None:
    """CSV com cabeçalho, vírgula e fim de linha LF, como os G_*.csv exportados pelo gerar_anexo_g.py."""
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(list(df.columns))
        for linha in df.itertuples(index=False, name=None):
            w.writerow([formatar_valor(v) for v in linha])


# ====================================================================== base de dados (só SELECT)
def ler_tendencias(c: Connection) -> tuple[pd.DataFrame, pd.Series]:
    ind = pd.read_sql(text("SELECT t.atributo_key, d.data AS semana, t.crescimento_homologo, t.zscore_anomalia, "
                           "t.alerta FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key) "
                           "ORDER BY t.atributo_key, d.data"), c)
    ind["semana"] = pd.to_datetime(ind["semana"])
    for col in ("crescimento_homologo", "zscore_anomalia"):
        ind[col] = ind[col].astype("float64")
    tipos = pd.read_sql(text("SELECT atributo_key, tipo FROM dw.dim_atributo"), c).set_index("atributo_key")["tipo"]
    return ind, tipos


def ler_previsoes(c: Connection) -> pd.DataFrame:
    prev = pd.read_sql(text(
        "SELECT m.codigo AS modelo_codigo, f.produto_key, cd.data AS data_corte, f.valor_previsto, f.valor_real, "
        "f.percentil_previsto, f.classe_alerta FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) "
        "JOIN dw.dim_data cd ON cd.data_key = f.data_corte_treino_key "
        "WHERE m.nivel = 'produto' AND m.versao = 1 AND f.produto_key <> -2 AND cd.data = ANY(:cortes) "
        "ORDER BY m.codigo, cd.data, f.produto_key"), c, params={"cortes": [d.date() for d in CORTES]})
    prev["data_corte"] = pd.to_datetime(prev["data_corte"])
    for col in ("valor_previsto", "valor_real", "percentil_previsto"):
        prev[col] = prev[col].astype("float64")
    return prev


def ler_oficiais(c: Connection) -> tuple[pd.DataFrame, pd.DataFrame]:
    persistencia = pd.read_sql(text(f"SELECT {', '.join(COLUNAS_PERSISTENCIA)} FROM ml.persistencia_alertas"), c)
    antecedencia = pd.read_sql(text("SELECT modelo_codigo, n_cortes, n_top10, n_alertas, n_verdadeiros, "
                                    "precisao_alertas, cobertura_alertas FROM ml.antecedencia_deteccao"), c)
    return persistencia, antecedencia


def _ler_md5(engine) -> pd.DataFrame:
    with engine.connect() as c:
        c.execute(text("SET TRANSACTION READ ONLY"))
        r = resumo_md5(c)
        c.rollback()
    return r


def calcular(ind: pd.DataFrame, tipos: pd.Series, prev: pd.DataFrame, pers_oficial: pd.DataFrame,
             ant_oficial: pd.DataFrame) -> dict:
    """Curvas, divergências, verificações do registo e leituras (sem acesso a bases)."""
    atributo, produto = tabela_atributo(ind, tipos), curva_produto(prev)
    dif_pers, max_pers = comparar_persistencia(atributo, pers_oficial)
    dif_ant, max_ant = comparar_antecedencia(produto, ant_oficial)
    z = ind[ind["zscore_anomalia"].notna()]
    contagens = {"previsoes": len(prev), "previsoes_com_alvo": int(prev["valor_real"].notna().sum()),
                 "produtos_por_modelo": prev.groupby("modelo_codigo")["produto_key"].size().to_dict(),
                 "produtos_com_alvo_por_modelo": prev[prev["valor_real"].notna()].groupby("modelo_codigo").size()
                 .to_dict(), "modelos": sorted(prev["modelo_codigo"].unique()),
                 "cortes": sorted(pd.Timestamp(x).date().isoformat() for x in prev["data_corte"].unique()),
                 "semanas_com_z": len(z), "atributos_com_z": int(z["atributo_key"].nunique()),
                 "primeira_semana_z": z["semana"].min().date().isoformat() if len(z) else None,
                 "ultima_semana_z": z["semana"].max().date().isoformat() if len(z) else None}
    r = {"atributo": atributo, "produto": produto, "divergencias": divergencias_p90(prev), "contagens": contagens,
         "verificacao_persistencia": dif_pers, "max_dif_persistencia": max_pers,
         "verificacao_antecedencia": dif_ant, "max_dif_antecedencia": max_ant}
    r["verificacoes_ok"] = dif_pers.empty and dif_ant.empty and list(CATALOGO) == contagens["modelos"]
    if r["verificacoes_ok"]:
        r["frase_produto"] = frase_produto(produto)
        r["a1"], r["a2"] = leitura_a1(atributo), leitura_a2(atributo)
    return r


def executar(saida: Path = SAIDA, gravar: bool = True) -> dict:
    t0 = time.perf_counter()
    engine = criar_engine(carregar_config().dw)
    try:
        md5_antes = _ler_md5(engine)
        with engine.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            ind, tipos = ler_tendencias(c)
            prev = ler_previsoes(c)
            pers_oficial, ant_oficial = ler_oficiais(c)
            c.rollback()
        r = calcular(ind, tipos, prev, pers_oficial, ant_oficial)
        md5_depois = _ler_md5(engine)
    finally:
        engine.dispose()
    r.update(md5_antes=md5_antes, md5_depois=md5_depois, md5_global_antes=md5_global(md5_antes),
             md5_global_depois=md5_global(md5_depois), pers_oficial=pers_oficial, ant_oficial=ant_oficial)
    r["md5_ok"] = md5_antes.equals(md5_depois)
    r["gravado"] = []
    if gravar and r["md5_ok"] and r["verificacoes_ok"]:
        saida.mkdir(parents=True, exist_ok=True)
        for nome, df in ((CSV_PRODUTO, r["produto"]), (CSV_ATRIBUTO, r["atributo"])):
            escrever_csv(df, saida / nome)
            r["gravado"].append(saida / nome)
    r["segundos"] = time.perf_counter() - t0
    return r


# ====================================================================== saída em Markdown (para o ficheiro de resultados)
def tabela_md(df: pd.DataFrame, formatos: dict[str, str] | None = None) -> str:
    formatos = formatos or {}

    def celula(col, v):
        if isinstance(v, (float, np.floating)) and math.isnan(float(v)):
            return "—"
        if col in formatos and isinstance(v, (int, float, np.integer, np.floating)):
            return formatos[col].format(v).replace(".", ",")
        return formatar_valor(v)

    linhas = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    linhas += ["| " + " | ".join(celula(c, v) for c, v in zip(df.columns, row)) + " |"
               for row in df.itertuples(index=False, name=None)]
    return "\n".join(linhas)


def relatorio(r: dict) -> str:
    p = "{:.4f}"
    md5 = r["md5_antes"].merge(r["md5_depois"], on="tabela", suffixes=("_antes", "_depois"))
    partes = ["## Resumo MD5 (antes e depois do cálculo)", tabela_md(md5),
              f"Global antes: `{r['md5_global_antes']}`; depois: `{r['md5_global_depois']}`; "
              f"coincidem: {'sim' if r['md5_ok'] else 'NÃO'}.",
              "## Contagens dos dados", "\n".join(f"- {k}: {v}" for k, v in r["contagens"].items()),
              "## Verificações antes de ler",
              f"- L = 3 contra ml.persistencia_alertas: {len(r['verificacao_persistencia'])} linhas diferentes; maior "
              f"diferença absoluta nos reais = {r['max_dif_persistencia']:.3g}",
              f"- «P90 oficial» contra ml.antecedencia_deteccao: {len(r['verificacao_antecedencia'])} modelos "
              f"diferentes; maior diferença absoluta nos reais = {r['max_dif_antecedencia']:.3g}"]
    if not r["verificacao_persistencia"].empty:
        partes.append(tabela_md(r["verificacao_persistencia"]))
    if not r["verificacao_antecedencia"].empty:
        partes.append(tabela_md(r["verificacao_antecedencia"]))
    prod = r["produto"]
    fmt_prod = {k: p for k in COLUNAS_PRODUTO if k.startswith(("precisao", "cobertura", "prop"))}
    partes += ["## Produto: curva do M2 (os outros modelos ficam só no CSV)",
               tabela_md(prod[prod["modelo_codigo"] == M2].drop(columns=["n_diferem_percentil_p90"]), fmt_prod),
               "## Produto: linha «P90 oficial» (classe_alerta) nos 5 modelos",
               tabela_md(prod[prod["regra"] == "classe_alerta"], fmt_prod),
               "## Produto: percentil >= 0,90 contra classe_alerta, por modelo e corte", tabela_md(r["divergencias"])]
    atr = r["atributo"]
    fmt_atr = {k: p for k in ("taxa_persistencia", "taxa_base", "lift", "cobertura_semanal")}
    fmt_atr.update(limiar_z="{:.2f}", limiar_z_sup="{:.2f}")
    partes += ["## Atributo: curva, todos os tipos",
               tabela_md(atr[(atr["grupo"] == "curva") & (atr["tipo"] == "todos")], fmt_atr),
               "## Atributo: quase-alertas (2 <= |z| < 3) contra |z| < 2",
               tabela_md(atr[atr["grupo"] == "quase_alerta"], fmt_atr),
               "## Atributo: curva por tipo (só descritivo)",
               tabela_md(atr[(atr["grupo"] == "curva") & (atr["tipo"] != "todos")], fmt_atr)]
    if r["verificacoes_ok"]:
        partes += ["## Leituras (regras fixadas no registo)", f"- Produto: {r['frase_produto']}",
                   f"- A1 ({r['a1'][0]}): {r['a1'][1]}", f"- A2 ({r['a2'][0]}): {r['a2'][1]}"]
    else:
        partes.append("## Leituras: não aplicadas (as verificações antes de ler falharam)")
    partes.append(f"Ficheiros gravados: {', '.join(str(x) for x in r['gravado']) or 'nenhum'}. "
                  f"Tempo: {r['segundos']:.1f} s.")
    return "\n\n".join(partes) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Experiência P-11: curva de limiares dos alertas (só leitura).")
    parser.add_argument("--saida", type=Path, default=SAIDA, help="pasta dos 2 CSV (por omissão, a do Anexo G)")
    parser.add_argument("--so-md5", action="store_true", help="só o resumo MD5 das 8 tabelas das regras comuns")
    parser.add_argument("--sem-gravar", action="store_true", help="calcula e verifica, mas não grava os CSV")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.so_md5:
        engine = criar_engine(carregar_config().dw)
        try:
            r = _ler_md5(engine)
        finally:
            engine.dispose()
        print(tabela_md(r))
        print(f"\nGlobal: `{md5_global(r)}`")
        return 0
    r = executar(args.saida, gravar=not args.sem_gravar)
    print(relatorio(r))
    if not r["md5_ok"]:
        print("ERRO: o resumo MD5 mudou durante a execução; os CSV não foram gravados.")
        return 3
    if not r["verificacoes_ok"]:
        print("ERRO: as verificações antes de ler falharam; os CSV não foram gravados e as leituras não se aplicam.")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
