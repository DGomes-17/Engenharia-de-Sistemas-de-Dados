"""Análises descritivas do M2 e das séries por atributo (E52; pré-registo P-14 a P-18 em docs/ideias.md).

Script SÓ DE LEITURA: lê o DW com SELECT, numa ligação com `default_transaction_read_only = on`, e grava CSV em
`docs/auditoria/2026-12-14-excelencia/` (fora do Anexo G, como diz o registo). Não escreve no DW, não cria tabelas
nem vistas e não altera os módulos da análise: reutiliza as funções de `deteccao_precoce`, `previsao` e
`experiencia_robustez`. Antes e depois de cada parte calcula um resumo MD5 (por SELECT) das 8 tabelas das regras
comuns; se os dois resumos não coincidirem, não grava nada.

Partes (uma por execução, pela ordem do registo):
  a  P-14  ganho face ao sazonal ingénuo por origem (6 modelos × 3 tipos × 3 horizontes; razão de somas)
  b  P-15  importância por permutação agrupada no M2 e no M0 (8 cortes, 20 permutações, semente 0)
  c  P-16  autocorrelação a 52 semanas (ACF52) e semanas com intensidade, de 2016-12-05 a 2018-12-31
  d  P-17  sensibilidade do M2 e do M0 a 11 configurações (d1) e curva de aprendizagem do M2 (d2)
  e  P-18  erros por segmento (categoria, tercil do previsto, categoria rara) e ganho do momentum por termo

Uso (na raiz do repositório, com a stack a correr):
    python -m src.analise.experiencia_descritivas --parte a
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.analise import deteccao_precoce
from src.analise.deteccao_precoce import (CORTES_AVALIACAO, MODELOS, _codificar, metricas, precisao_top,
                                          treino_e_teste, wape)
from src.analise.experiencia_robustez import CORTES_2018, REGRA, ler_variaveis, vendas_d14
from src.analise.previsao import EPS, FIM_TESTE_EXPLORATORIO, INICIO_TESTE

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "docs" / "auditoria" / "2026-12-14-excelencia"
M0, M2 = "P_M0", "P_M2_TALOES"
B0 = "A_B0_PURO"
PERIODOS = {"2018": CORTES_2018, "2019": CORTES_AVALIACAO}
PERIODO_2 = "2019-12-23_a_2020-02"
TOLERANCIA = 1e-9
TABELAS_MD5 = ("dw.fact_previsao", "dw.fact_tendencia_atributo", "ml.avaliacao_deteccao", "ml.antecedencia_deteccao",
               "ml.persistencia_alertas", "ml.comparacao_atributo", "ml.robustez_deteccao", "ml.robustez_leitura")
ORDEM_TIPO = {"categoria": 0, "cor": 1, "tecido": 2}

# P-15
N_PERMUTACOES, SEMENTE_PERMUTACOES = 20, 0
GRUPOS = {"taloes": list(deteccao_precoce.TAL), "abastecimento": ["lojas_abastecidas", "stock_inicial"],
          "atributos": ["te_categoria", "te_cor", "te_tecido"], "mes": ["mes"]}

# P-16
INICIO_ACF, FIM_ACF = pd.Timestamp("2016-12-05"), INICIO_TESTE - pd.Timedelta(weeks=1)     # 109 semanas
MIN_PARES_ACF = 26
POPULACAO_A = {"categoria": 22, "cor": 10, "tecido": 22}                      # os 54 termos com previsões

# P-17
OFICIAL = "lr0.05_it300"
FRACOES = {"25%": 0.25, "50%": 0.50, "75%": 0.75}
TAMANHOS_2018 = dict(zip(CORTES_AVALIACAO, (1583, 1932, 2316, 2767)))       # n_treino dos cortes de 2018
SEMENTES_CURVA = range(5)

# P-18
MIN_PRODUTOS_CATEGORIA, MIN_TREINO_RARA = 30, 20
ESPERADO_P18 = {"2018": "S1 com 15 categorias e 1601 produtos; S3 com 107",
                "2019": "S1 com 15 categorias e 1718 produtos; S3 com 50"}


# ====================================================================== comum
def md5_global(linhas) -> str:
    """MD5 da lista (tabela, linhas, md5 da tabela), na ordem dada."""
    return hashlib.md5(";".join(f"{t}:{n}:{h}" for t, n, h in linhas).encode("utf-8")).hexdigest()


def resumo_md5(c: Connection) -> list[tuple[str, int, str]]:
    """Por tabela: número de linhas e MD5 dos MD5 das linhas (texto da linha), ordenados; só SELECT."""
    linhas = []
    for tabela in TABELAS_MD5:
        n, h = c.execute(text(
            f"SELECT count(*), md5(coalesce(string_agg(md5(x::text), '' ORDER BY md5(x::text)), '')) "
            f"FROM {tabela} x")).one()
        linhas.append((tabela, int(n), h))
    return linhas


def periodo_da_origem(origens: pd.Series) -> np.ndarray:
    """«2019» até 2019-12-16 (inclusive) e o período seguinte depois (previsao.py:176)."""
    return np.where(pd.to_datetime(origens) <= FIM_TESTE_EXPLORATORIO, "2019", PERIODO_2)


def escrever_csv(df: pd.DataFrame, caminho: Path) -> None:
    """CSV como os G_*.csv: vírgula, cabeçalho, fim de linha LF, UTF-8, nulos vazios e precisão total."""
    df.to_csv(caminho, index=False, lineterminator="\n", na_rep="", encoding="utf-8")


def ligar():
    from src.config import carregar_config
    from src.utils.bd import criar_engine
    return criar_engine(carregar_config().dw, connect_args={"options": "-c default_transaction_read_only=on"})


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8").stdout.strip()


# ====================================================================== leituras (só SELECT)
def ler_previsoes_atributo(c: Connection) -> pd.DataFrame:
    p = pd.read_sql(text("""
        SELECT m.nivel AS tipo, m.codigo AS modelo_codigo, f.atributo_key, f.horizonte_semanas AS horizonte,
               o.data AS origem, a.data AS alvo, f.valor_previsto, f.valor_real
        FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
        JOIN dw.dim_data o ON o.data_key = f.data_origem_key
        JOIN dw.dim_data a ON a.data_key = f.data_alvo_inicio_key
        WHERE m.nivel <> 'produto' AND f.medida = 'log_intensidade' AND f.valor_real IS NOT NULL"""), c)
    for col in ("origem", "alvo"):
        p[col] = pd.to_datetime(p[col])
    p["horizonte"] = p["horizonte"].astype(int)
    return p


def ler_previsoes_produto(c: Connection) -> pd.DataFrame:
    p = pd.read_sql(text("""
        SELECT m.codigo AS modelo_codigo, f.produto_key, ct.data AS data_corte, f.valor_previsto, f.valor_real
        FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
        JOIN dw.dim_data ct ON ct.data_key = f.data_corte_treino_key
        WHERE m.nivel = 'produto'"""), c)
    p["data_corte"] = pd.to_datetime(p["data_corte"])
    return p


def ler_avaliacao(c: Connection) -> pd.DataFrame:
    a = pd.read_sql(text("SELECT variante, modelo_codigo, data_corte, n_treino, n_teste, wape, spearman, prec_top10 "
                         "FROM ml.avaliacao_deteccao"), c)
    a["data_corte"] = pd.to_datetime(a["data_corte"])
    return a


def ler_atributos(c: Connection) -> pd.DataFrame:
    return pd.read_sql(text("SELECT atributo_key, tipo, valor FROM dw.dim_atributo"), c)


# ====================================================================== P-14 (E52-a)
def emparelhar(prev: pd.DataFrame) -> pd.DataFrame:
    """Cada linha de um modelo que não é o B0, com o erro do A_B0_PURO na mesma (atributo, origem, semana-alvo)."""
    chave = ["atributo_key", "origem", "alvo"]
    p = prev.assign(erro=(prev["valor_previsto"] - prev["valor_real"]).abs())
    b0 = p[p["modelo_codigo"] == B0][chave + ["erro"]].rename(columns={"erro": "erro_b0"})
    if b0.duplicated(chave).any():
        raise RuntimeError("linhas do A_B0_PURO repetidas na mesma chave")
    m = p[p["modelo_codigo"] != B0].merge(b0, on=chave, how="left")
    if m["erro_b0"].isna().any():
        raise RuntimeError(f"{int(m['erro_b0'].isna().sum())} linhas sem a linha do A_B0_PURO na mesma chave")
    return m[["tipo", "modelo_codigo", "horizonte", "atributo_key", "origem", "alvo", "erro", "erro_b0"]]


def _periodo_janela(periodos: list[str]) -> str:
    if all(p == "2019" for p in periodos):
        return "2019"
    if all(p == PERIODO_2 for p in periodos):
        return PERIODO_2
    return "transição"


def ganho_por_origem(pares: pd.DataFrame) -> pd.DataFrame:
    """Por tipo × horizonte × modelo × origem: n, Σe, Σe0 e ganho = 1 − Σe/Σe0; ganho móvel das 4 origens
    consecutivas da série que terminam na origem (razão de somas; vazio nas 3 primeiras)."""
    serie = ["tipo", "horizonte", "modelo_codigo"]
    g = (pares.groupby(serie + ["origem"], sort=True)
         .agg(n=("erro", "size"), soma_erro=("erro", "sum"), soma_erro_b0=("erro_b0", "sum")).reset_index())
    g["ganho"] = 1 - g["soma_erro"] / g["soma_erro_b0"]
    g["periodo"] = periodo_da_origem(g["origem"])
    partes = []
    for _, s in g.groupby(serie, sort=False):
        s = s.sort_values("origem").copy()
        e4 = s["soma_erro"].rolling(4, min_periods=4).sum()
        e04 = s["soma_erro_b0"].rolling(4, min_periods=4).sum()
        s["origem_inicio_janela"] = s["origem"].shift(3)
        s["periodo_janela"] = [None if k < 3 else _periodo_janela(list(s["periodo"].iloc[k - 3:k + 1]))
                               for k in range(len(s))]
        s["soma_erro_4"], s["soma_erro_b0_4"], s["ganho_movel_4"] = e4, e04, 1 - e4 / e04
        partes.append(s)
    out = pd.concat(partes, ignore_index=True)
    out = out.sort_values(["tipo", "modelo_codigo", "horizonte", "origem"],
                          key=lambda c: c.map(ORDEM_TIPO) if c.name == "tipo" else c).reset_index(drop=True)
    return out[["tipo", "horizonte", "modelo_codigo", "origem", "periodo", "n", "soma_erro", "soma_erro_b0", "ganho",
                "origem_inicio_janela", "periodo_janela", "soma_erro_4", "soma_erro_b0_4", "ganho_movel_4"]]


def verificar_agregado(por_origem: pd.DataFrame, comparacao: pd.DataFrame) -> pd.DataFrame:
    """Somando as origens de cada período: ganho, n e número de origens face a ml.comparacao_atributo."""
    a = (por_origem.groupby(["tipo", "horizonte", "modelo_codigo", "periodo"])
         .agg(n=("n", "sum"), n_origens=("origem", "nunique"), se=("soma_erro", "sum"), se0=("soma_erro_b0", "sum"))
         .reset_index())
    a["ganho"] = 1 - a["se"] / a["se0"]
    m = a.merge(comparacao[["tipo", "horizonte", "modelo_codigo", "periodo", "n", "n_origens", "ganho_vs_b0_puro"]],
                on=["tipo", "horizonte", "modelo_codigo", "periodo"], how="outer", suffixes=("", "_publicado"),
                indicator=True)
    m["dif_ganho"] = m["ganho"] - m["ganho_vs_b0_puro"]
    m["dif_n"] = m["n"] - m["n_publicado"]
    m["dif_origens"] = m["n_origens"] - m["n_origens_publicado"]
    return m


def contagem_a_favor(por_origem: pd.DataFrame, modelo: str = "A_MOMENTUM") -> pd.DataFrame:
    """Por tipo × horizonte × período: origens em que o modelo erra menos do que o B0 (ganho > 0) e total."""
    g = por_origem[por_origem["modelo_codigo"] == modelo]
    return (g.groupby(["tipo", "horizonte", "periodo"])
            .agg(a_favor=("ganho", lambda s: int((s > 0).sum())), origens=("ganho", "size")).reset_index())


def frases_p14(contagem: pd.DataFrame) -> list[str]:
    frases = []
    for r in contagem.sort_values(["tipo", "horizonte", "periodo"],
                                  key=lambda c: c.map(ORDEM_TIPO) if c.name == "tipo" else c).itertuples():
        frases.append(f"{r.tipo}, h = {r.horizonte}, período {r.periodo}: em {r.a_favor} de {r.origens} origens, "
                      "o A_MOMENTUM erra menos do que o sazonal ingénuo.")
    return frases


def parte_a(c: Connection) -> dict:
    prev = ler_previsoes_atributo(c)
    comp = pd.read_sql(text("SELECT tipo, horizonte, modelo_codigo, periodo, n, n_origens, ganho_vs_b0_puro "
                            "FROM ml.comparacao_atributo"), c)
    comp["horizonte"] = comp["horizonte"].astype(int)
    pares = emparelhar(prev)
    g = ganho_por_origem(pares)
    v = verificar_agregado(g, comp[comp["modelo_codigo"] != B0])
    if (v["_merge"] != "both").any() or v["dif_ganho"].abs().max() > TOLERANCIA or (v["dif_n"] != 0).any() \
            or (v["dif_origens"] != 0).any():
        raise RuntimeError("o agregado por período não reproduz ml.comparacao_atributo:\n" + v.to_string())
    origens = g[g["modelo_codigo"] == "A_MOMENTUM"].groupby("horizonte")["origem"].agg(["nunique", "min", "max"])
    cont = contagem_a_favor(g)
    csv = g.assign(origem=g["origem"].dt.date, origem_inicio_janela=g["origem_inicio_janela"].dt.date)
    return {"csv": {"E52a_ganho_por_origem.csv": csv},
            "verificacao": [f"{len(prev)} linhas do nível atributo lidas; {len(pares)} linhas emparelhadas com o "
                            f"A_B0_PURO (0 em falta)",
                            f"agregado por período = ml.comparacao_atributo em {len(v)} células: "
                            f"máx |dif. do ganho| = {v['dif_ganho'].abs().max():.3e}; n e n_origens iguais",
                            "origens do A_MOMENTUM por horizonte: " + "; ".join(
                                f"h = {h}: {r['nunique']} ({r['min'].date()} a {r['max'].date()})"
                                for h, r in origens.iterrows())],
            "leitura": frases_p14(cont), "tabela": cont}


# ====================================================================== modelos do produto (P-15, P-17, P-18)
def ajustar_modelos(treino: pd.DataFrame, alvos: list[pd.DataFrame], parametros: dict | None = None,
                    modelos=(M0, M2)) -> tuple[dict[str, list[np.ndarray]], dict]:
    """Réplica de `deteccao_precoce._ajustar` só para os modelos pedidos e com hiperparâmetros à escolha.

    Mesma codificação (`_codificar`, in place, fora da dobra no treino), mesmo alvo log1p, mesmas colunas e a mesma
    retransformação (expm1, corte em 0). Com os parâmetros por omissão (`PARAMETROS_HGB`), as previsões são iguais
    às de `_ajustar` (teste unitário)."""
    parametros = deteccao_precoce.PARAMETROS_HGB if parametros is None else parametros
    _codificar(treino, alvos)
    ytr = np.log1p(treino["alvo_d14_d84"].astype("float64"))
    previsoes, ajustados = {}, {}
    for codigo in modelos:
        cols = MODELOS[codigo]
        mdl = HistGradientBoostingRegressor(**parametros).fit(treino[cols], ytr)
        previsoes[codigo] = [np.expm1(mdl.predict(a[cols])).clip(min=0) for a in alvos]
        ajustados[codigo] = mdl
    return previsoes, ajustados


def _corte(var: pd.DataFrame, corte: pd.Timestamp, parametros: dict | None = None, modelos=(M0, M2),
           treino: pd.DataFrame | None = None):
    """Treino e teste do corte, modelos ajustados e teste com alvo (com a codificação aplicada)."""
    tr, teste = treino_e_teste(var, corte)
    tr = tr if treino is None else treino
    teste = teste.copy()
    prev, aj = ajustar_modelos(tr.copy(), [teste], parametros, modelos)
    com_alvo = teste["alvo_d14_d84"].notna().to_numpy()
    return tr, teste[com_alvo].copy(), {k: v[0][com_alvo] for k, v in prev.items()}, aj


def _comparar_com_oficial(previsto: pd.DataFrame, oficiais: pd.DataFrame, avaliacao: pd.DataFrame,
                          metricas_corte: pd.DataFrame) -> list[str]:
    """Previsões de 2019 face a dw.fact_previsao e métricas de 2018 (e 2019) face a ml.avaliacao_deteccao."""
    m = previsto.merge(oficiais, on=["modelo_codigo", "produto_key", "data_corte"], how="left",
                       suffixes=("", "_dw"))
    if m["valor_previsto_dw"].isna().any():
        raise RuntimeError("previsões de 2019 sem a linha de dw.fact_previsao")
    dif_prev = float((m["valor_previsto"] - m["valor_previsto_dw"]).abs().max())
    a = metricas_corte.merge(avaliacao, on=["modelo_codigo", "data_corte"], how="left", suffixes=("", "_publicada"))
    if a["wape_publicada"].isna().any():
        raise RuntimeError("métricas sem a linha de ml.avaliacao_deteccao")
    dif_met = max(float((a[k] - a[f"{k}_publicada"]).abs().max()) for k in ("wape", "spearman", "prec_top10"))
    dif_n = int((a["n_teste"] != a["n_teste_publicada"]).sum() + (a["n_treino"] != a["n_treino_publicada"]).sum())
    if dif_prev > TOLERANCIA or dif_met > TOLERANCIA or dif_n:
        raise RuntimeError(f"não reproduz a execução oficial: previsões {dif_prev:.3e}, métricas {dif_met:.3e}, "
                           f"tamanhos diferentes {dif_n}")
    return [f"previsões do M0 e do M2 de 2019 = dw.fact_previsao ({len(m)} linhas; máx |dif.| = {dif_prev:.3e})",
            f"WAPE, Spearman e top-10% por corte = ml.avaliacao_deteccao (oficial em 2019, retroativo_2018 em "
            f"2018; {len(a)} linhas; máx |dif.| = {dif_met:.3e}; n_treino e n_teste iguais)"]


def _avaliacao_de_referencia(avaliacao: pd.DataFrame) -> pd.DataFrame:
    a = avaliacao[((avaliacao["variante"] == "oficial") & avaliacao["data_corte"].isin(CORTES_AVALIACAO)) |
                  ((avaliacao["variante"] == "retroativo_2018") & avaliacao["data_corte"].isin(CORTES_2018))]
    return a[a["modelo_codigo"].isin([M0, M2])].drop(columns="variante")


# ====================================================================== P-15 (E52-b)
def permutacoes(n: int, k: int = N_PERMUTACOES, semente: int = SEMENTE_PERMUTACOES) -> list[np.ndarray]:
    """k permutações das n linhas, de um gerador `np.random.default_rng(semente)` criado de novo."""
    rng = np.random.default_rng(semente)
    return [rng.permutation(n) for _ in range(k)]


def _previsao(modelo, X: pd.DataFrame) -> np.ndarray:
    return np.expm1(modelo.predict(X)).clip(min=0)


def importancia(modelo, colunas: list[str], X: pd.DataFrame, y: np.ndarray, grupos: dict[str, list[str]],
                perms: list[np.ndarray]) -> pd.DataFrame:
    """ΔWAPE = WAPE com permutação − original e ΔSpearman = original − com permutação, por grupo; a mesma
    permutação aplica-se a todas as colunas do grupo, e as mesmas permutações servem a todos os grupos."""
    X = X[colunas].reset_index(drop=True)
    y = np.asarray(y, dtype="float64")
    base = _previsao(modelo, X)
    w0, s0 = wape(y, base), float(spearmanr(y, base)[0])
    linhas = []
    for grupo, cols in grupos.items():
        dw, ds = [], []
        for p in perms:
            Xp = X.copy()
            Xp[cols] = X[cols].to_numpy()[p]
            yh = _previsao(modelo, Xp)
            dw.append(wape(y, yh) - w0)
            ds.append(s0 - float(spearmanr(y, yh)[0]))
        linhas.append({"grupo": grupo, "permutacoes": len(perms), "wape_original": w0, "spearman_original": s0,
                       "dwape_media": float(np.mean(dw)), "dwape_min": float(np.min(dw)), "dwape_max": float(np.max(dw)),
                       "dspearman_media": float(np.mean(ds)), "dspearman_min": float(np.min(ds)),
                       "dspearman_max": float(np.max(ds))})
    return pd.DataFrame(linhas)


def resumo_anual_permutacao(por_corte: pd.DataFrame) -> pd.DataFrame:
    """Por ano × modelo × grupo: a média dos cortes das médias das permutações."""
    a = (por_corte.groupby(["periodo", "modelo_codigo", "grupo"], sort=False)
         .agg(n_cortes=("data_corte", "size"), n_teste=("n_teste", "sum"), permutacoes=("permutacoes", "first"),
              semente=("semente", "first"), wape_original=("wape_original", "mean"),
              spearman_original=("spearman_original", "mean"), dwape_media=("dwape_media", "mean"),
              dspearman_media=("dspearman_media", "mean")).reset_index())
    a["data_corte"] = None
    return a


def frases_p15(anual: pd.DataFrame) -> dict[str, dict]:
    """Em cada ano: o grupo com maior ΔWAPE média no M2 e se é o mesmo no ΔSpearman."""
    saida = {}
    for periodo, g in anual[anual["modelo_codigo"] == M2].groupby("periodo"):
        gw = g.loc[g["dwape_media"].idxmax(), "grupo"]
        gs = g.loc[g["dspearman_media"].idxmax(), "grupo"]
        saida[periodo] = {"maior_dwape": gw, "maior_dspearman": gs, "igual": bool(gw == gs)}
    return saida


def parte_b(c: Connection) -> dict:
    var = ler_variaveis(c)
    oficiais = ler_previsoes_produto(c)
    avaliacao = _avaliacao_de_referencia(ler_avaliacao(c))
    linhas, previsto, met = [], [], []
    for periodo, cortes in PERIODOS.items():
        for corte in cortes:
            tr, teste, prev, aj = _corte(var, corte)
            y = teste["alvo_d14_d84"].to_numpy(dtype="float64")
            perms = permutacoes(len(teste))
            for codigo in (M2, M0):
                cols = MODELOS[codigo]
                grupos = {g: cols_g for g, cols_g in GRUPOS.items() if set(cols_g) <= set(cols)}
                r = importancia(aj[codigo], cols, teste, y, grupos, perms)
                if not np.array_equal(_previsao(aj[codigo], teste[cols]), prev[codigo]):
                    raise RuntimeError("previsão sem permutação diferente da do ajuste")
                linhas.append(r.assign(periodo=periodo, data_corte=corte.date(), modelo_codigo=codigo,
                                       n_teste=len(teste), semente=SEMENTE_PERMUTACOES))
                previsto.append(pd.DataFrame({"modelo_codigo": codigo, "produto_key": teste["produto_key"].to_numpy(),
                                              "data_corte": corte, "valor_previsto": prev[codigo]}))
                met.append({"modelo_codigo": codigo, "data_corte": corte, "n_treino": len(tr), "n_teste": len(teste),
                            **metricas(y, prev[codigo])})
    por_corte = pd.concat(linhas, ignore_index=True)
    previsto = pd.concat(previsto, ignore_index=True)
    verif = _comparar_com_oficial(previsto[previsto["data_corte"].isin(CORTES_AVALIACAO)],
                                  oficiais[oficiais["modelo_codigo"].isin([M0, M2])][
                                      ["modelo_codigo", "produto_key", "data_corte", "valor_previsto"]],
                                  avaliacao, pd.DataFrame(met))
    por_corte["n_cortes"] = 1
    anual = resumo_anual_permutacao(por_corte)
    colunas = ["periodo", "data_corte", "n_cortes", "modelo_codigo", "grupo", "n_teste", "permutacoes", "semente",
               "wape_original", "spearman_original", "dwape_media", "dwape_min", "dwape_max", "dspearman_media",
               "dspearman_min", "dspearman_max"]
    csv = pd.concat([por_corte, anual], ignore_index=True)[colunas]
    csv["n_teste"] = csv["n_teste"].astype(int)
    frases = frases_p15(anual)
    leitura = []
    for periodo in PERIODOS:
        f = frases[periodo]
        leitura.append(f"{periodo}: no M2, o grupo com maior ΔWAPE média é «{f['maior_dwape']}»; no ΔSpearman, o "
                       f"maior é «{f['maior_dspearman']}» ({'o mesmo' if f['igual'] else 'outro grupo'}).")
    tabela = anual.pivot_table(index=["periodo", "modelo_codigo", "grupo"], values=["dwape_media", "dspearman_media"])
    return {"csv": {"E52b_permutacao_agrupada.csv": csv}, "verificacao": verif, "leitura": leitura,
            "tabela": tabela.reset_index()}


# ====================================================================== P-16 (E52-c)
def medidas_atributo(intensidade: pd.Series) -> dict:
    """`intensidade` com o índice semanal completo (2016-12-05 a 2018-12-31; nulo = semana sem intensidade)."""
    semanas = len(intensidade)
    com = intensidade.notna()
    n_com = int(com.sum())
    zero = int((intensidade[com] == 0).sum())
    y = np.log(intensidade + EPS)
    atras = y.shift(52)                                    # índice contínuo de 7 em 7 dias: y(t − 52 semanas)
    par = y.notna() & atras.notna()
    n_pares = int(par.sum())
    acf = np.nan
    if n_pares >= MIN_PARES_ACF:
        a, b = y[par].to_numpy(), atras[par].to_numpy()
        if np.std(a) > 0 and np.std(b) > 0:
            acf = float(np.corrcoef(a, b)[0, 1])
    return {"semanas": semanas, "semanas_com_intensidade": n_com, "pct_com_intensidade": n_com / semanas,
            "semanas_intensidade_zero": zero, "pct_intensidade_zero": zero / n_com if n_com else np.nan,
            "pares_acf52": n_pares, "acf52": acf}


def classe_sazonalidade(mediana: float) -> str:
    if mediana >= 0.5:
        return "sazonalidade anual forte"
    if mediana >= 0.2:
        return "moderada"
    return "fraca"


def resumo_por_tipo(por_atributo: pd.DataFrame) -> pd.DataFrame:
    """Por tipo × população (A: termos com previsões; B: todos) × medida: n, excluídos, mediana, quartis e IIQ."""
    linhas = []
    for populacao, d in (("A", por_atributo[por_atributo["populacao_a"] == 1]), ("B", por_atributo)):
        for tipo, g in sorted(d.groupby("tipo"), key=lambda kv: ORDEM_TIPO.get(kv[0], 9)):
            for medida in ("pct_com_intensidade", "pct_intensidade_zero", "acf52"):
                v = g[medida].dropna().to_numpy(dtype="float64")
                q1, med, q3 = (np.quantile(v, [0.25, 0.5, 0.75]) if len(v) else (np.nan,) * 3)
                linhas.append({"populacao": populacao, "tipo": tipo, "medida": medida, "atributos": len(g),
                               "n": len(v), "n_excluidos": int(len(g) - len(v)), "mediana": med, "q1": q1, "q3": q3,
                               "iiq": q3 - q1})
    return pd.DataFrame(linhas)


def parte_c(c: Connection) -> dict:
    tend = pd.read_sql(text("""
        SELECT t.atributo_key, a.tipo, a.valor, d.data AS semana, t.intensidade
        FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key)
        JOIN dw.dim_data d USING (data_key)"""), c)
    tend["semana"] = pd.to_datetime(tend["semana"])
    termos_a = set(pd.read_sql(text("SELECT DISTINCT f.atributo_key FROM dw.fact_previsao f "
                                    "JOIN dw.dim_modelo m USING (modelo_key) WHERE m.nivel <> 'produto'"), c)
                   ["atributo_key"])
    semanas = pd.date_range(INICIO_ACF, FIM_ACF, freq="7D")
    if len(semanas) != 109:
        raise RuntimeError(f"esperavam-se 109 semanas, há {len(semanas)}")
    janela = tend[(tend["semana"] >= INICIO_ACF) & (tend["semana"] <= FIM_ACF)]
    if janela.duplicated(["atributo_key", "semana"]).any():
        raise RuntimeError("semanas repetidas em dw.fact_tendencia_atributo")
    linhas = []
    for (chave, tipo, valor), _ in tend.groupby(["atributo_key", "tipo", "valor"], dropna=False):
        s = janela[janela["atributo_key"] == chave].set_index("semana")["intensidade"].reindex(semanas)
        linhas.append({"atributo_key": chave, "tipo": tipo, "valor": valor, "populacao_a": int(chave in termos_a),
                       **medidas_atributo(s.astype("float64"))})
    por_atributo = pd.DataFrame(linhas).sort_values(["tipo", "atributo_key"], key=lambda c: c.map(ORDEM_TIPO)
                                                    if c.name == "tipo" else c).reset_index(drop=True)
    resumo = resumo_por_tipo(por_atributo)
    a = por_atributo[por_atributo["populacao_a"] == 1]
    contagem_a = a.groupby("tipo").size().to_dict()
    if len(termos_a) != len(a) or contagem_a != POPULACAO_A:
        raise RuntimeError(f"a população A não é a do registo ({POPULACAO_A}): {contagem_a}, {len(termos_a)} termos")
    criterio = int((a["pct_com_intensidade"] <= 0.5).sum())
    verif = [f"{len(semanas)} semanas ({semanas[0].date()} a {semanas[-1].date()}); população A: {len(a)} termos "
             f"({contagem_a}); população B: {len(por_atributo)} atributos",
             f"termos da população A com {'≤'} 50 % de semanas com intensidade: {criterio} (esperado 0, por construção)"]
    leitura = []
    for r in resumo[(resumo["populacao"] == "A") & (resumo["medida"] == "acf52")].itertuples():
        leitura.append(f"{r.tipo}: ACF52 mediana = {r.mediana:.3f} (n = {r.n}, excluídos {r.n_excluidos}) → "
                       f"«{classe_sazonalidade(r.mediana)}».")
    return {"csv": {"E52c_acf52_atributos.csv": por_atributo, "E52c_acf52_resumo.csv": resumo},
            "verificacao": verif, "leitura": leitura, "tabela": resumo}


# ====================================================================== P-17 (E52-d)
def configuracoes() -> list[tuple[str, dict]]:
    """As 11 configurações registadas: 3 × 3 (learning_rate × max_iter) e min_samples_leaf 10 e 40 na oficial."""
    c = [(f"lr{lr}_it{it}", {"max_iter": it, "learning_rate": lr, "random_state": 0})
         for lr in (0.025, 0.05, 0.1) for it in (150, 300, 600)]
    c += [(f"{OFICIAL}_msl{m}", {"max_iter": 300, "learning_rate": 0.05, "random_state": 0, "min_samples_leaf": m})
          for m in (10, 40)]
    return c


def tamanho_subamostra(n: int, fracao: float) -> int:
    """Arredondamento convencional (metade para cima) de fracao × n."""
    return int(np.floor(fracao * n + 0.5))


def subamostra(n: int, k: int, semente: int) -> np.ndarray:
    """k linhas de n, sem reposição, com `np.random.default_rng(semente)`; pela ordem original do treino."""
    return np.sort(np.random.default_rng(semente).choice(n, k, replace=False))


def leitura_robustez(resumo: pd.DataFrame) -> dict[str, str]:
    """P-05 (2019) e H1 (2018): M2 com WAPE menor do que o M0 em >= 3 de 4 cortes em todas as configurações."""
    saida = {}
    for hip, periodo in (("P-05", "2019"), ("H1", "2018")):
        r = resumo[resumo["periodo"] == periodo]
        falha = r[r["cortes_m2_melhor_wape"] < 3]["configuracao"].tolist()
        if not falha:
            saida[hip] = (f"robusta à configuração: o M2 tem WAPE menor do que o M0 em pelo menos 3 dos 4 cortes "
                          f"de {periodo} nas {len(r)} configurações")
        else:
            saida[hip] = (f"não robusta à configuração: o M2 não tem WAPE menor do que o M0 em pelo menos 3 dos 4 "
                          f"cortes de {periodo} em {len(falha)} de {len(r)} configurações ({', '.join(falha)})")
    return saida


def leitura_h2(resumo: pd.DataFrame) -> str:
    r = resumo[resumo["periodo"] == "2018"]
    acima = r[r["dif_prec_top10_m2_regra"] > 0]["configuracao"].tolist()
    if not acima:
        return "a H2 fica refutada em todas as configurações"
    return (f"diferença M2 − regra no top-10% de 2018 > 0 em {len(acima)} de {len(r)} configurações "
            f"({', '.join(acima)}); o resultado oficial não muda, porque adotar essa configuração seria escolher "
            "pelo teste")


def leitura_tamanho(prec_m2: float, prec_regra: float) -> str:
    if prec_m2 < prec_regra:
        return "o tamanho do treino, sozinho, é compatível com a H2 refutada em 2018"
    return "o tamanho do treino, sozinho, não explica a H2"


def _metricas3(y, yh, so_ordenacao: bool = False) -> dict:
    m = {"wape": np.nan if so_ordenacao else wape(y, yh), "spearman": float(spearmanr(y, yh)[0]),
         "prec_top10": precisao_top(y, yh)}
    return m


def parte_d(c: Connection) -> dict:
    var = ler_variaveis(c)
    oficiais = ler_previsoes_produto(c)
    avaliacao = _avaliacao_de_referencia(ler_avaliacao(c))
    regra_2019 = pd.read_sql(text("SELECT DISTINCT prec_top10_vendas_d14 FROM ml.antecedencia_deteccao"), c)
    if len(regra_2019) != 1:
        raise RuntimeError(f"prec_top10_vendas_d14 não é única em ml.antecedencia_deteccao: {regra_2019}")
    regra_2019 = float(regra_2019.iloc[0, 0])
    conf = configuracoes()
    if dict(conf)[OFICIAL] != deteccao_precoce.PARAMETROS_HGB:
        raise RuntimeError("a configuração oficial da grelha não é a de deteccao_precoce.PARAMETROS_HGB")
    # ---- d1: grelha
    linhas, previsto, met_of = [], [], []
    for periodo, cortes in PERIODOS.items():
        for corte in cortes:
            tr, teste = treino_e_teste(var, corte)
            com_alvo = teste[teste["alvo_d14_d84"].notna()]
            y = com_alvo["alvo_d14_d84"].to_numpy(dtype="float64")
            linhas.append({"configuracao": None, "periodo": periodo, "data_corte": corte.date(), "modelo_codigo": REGRA,
                           "n_treino": 0, "n_teste": len(y), **_metricas3(y, vendas_d14(com_alvo), True)})
            for nome, p in conf:
                _, t2, prev, _ = _corte(var, corte, p)
                for codigo in (M0, M2):
                    linhas.append({"configuracao": nome, "periodo": periodo, "data_corte": corte.date(),
                                   "modelo_codigo": codigo, "n_treino": len(tr), "n_teste": len(y),
                                   **_metricas3(y, prev[codigo])})
                    if nome == OFICIAL:
                        previsto.append(pd.DataFrame({"modelo_codigo": codigo, "produto_key": t2["produto_key"].to_numpy(),
                                                      "data_corte": corte, "valor_previsto": prev[codigo]}))
                        met_of.append({"modelo_codigo": codigo, "data_corte": corte, "n_treino": len(tr),
                                       "n_teste": len(y), **_metricas3(y, prev[codigo])})
    sens = pd.DataFrame(linhas)
    n18 = sens[(sens["periodo"] == "2018") & (sens["configuracao"] == OFICIAL) & (sens["modelo_codigo"] == M2)]
    if n18["n_treino"].tolist() != list(TAMANHOS_2018.values()):
        raise RuntimeError(f"os tamanhos do treino de 2018 não são os do registo: {n18['n_treino'].tolist()}")
    previsto = pd.concat(previsto, ignore_index=True)
    verif = _comparar_com_oficial(previsto[previsto["data_corte"].isin(CORTES_AVALIACAO)],
                                  oficiais[oficiais["modelo_codigo"].isin([M0, M2])][
                                      ["modelo_codigo", "produto_key", "data_corte", "valor_previsto"]],
                                  avaliacao, pd.DataFrame(met_of))
    sens = acrescentar_parametros(sens)
    resumo = resumo_sensibilidade(sens)
    # ---- d2: curva de aprendizagem (só 2019, só o M2, configuração oficial)
    curva = []
    for corte in CORTES_AVALIACAO:
        tr, teste = treino_e_teste(var, corte)
        n = len(tr)
        tamanhos = [(rot, tamanho_subamostra(n, f)) for rot, f in FRACOES.items()] + \
                   [("tamanho_2018", TAMANHOS_2018[corte])]
        _, t2, prev, _ = _corte(var, corte, modelos=(M2,))
        y = t2["alvo_d14_d84"].to_numpy(dtype="float64")
        curva.append({"data_corte": corte.date(), "subamostra": "100%", "semente": None, "n_treino_total": n,
                      "n_treino": n, "n_teste": len(y), **_metricas3(y, prev[M2])})
        for rot, k in tamanhos:
            for s in SEMENTES_CURVA:
                sub = tr.iloc[subamostra(n, k, s)].copy()
                _, t2, prev, _ = _corte(var, corte, modelos=(M2,), treino=sub)
                curva.append({"data_corte": corte.date(), "subamostra": rot, "semente": s, "n_treino_total": n,
                              "n_treino": k, "n_teste": len(y), **_metricas3(y, prev[M2])})
    curva = pd.DataFrame(curva)
    curva["semente"] = curva["semente"].astype("Int64")
    curva.insert(2, "modelo_codigo", M2)
    cheio = curva[curva["subamostra"] == "100%"].set_index("data_corte")
    of = sens[(sens["configuracao"] == OFICIAL) & (sens["modelo_codigo"] == M2) & (sens["periodo"] == "2019")]
    of = of.set_index("data_corte")
    dif_cheio = max(float((cheio[k] - of.loc[cheio.index, k]).abs().max()) for k in ("wape", "spearman", "prec_top10"))
    if dif_cheio > TOLERANCIA:
        raise RuntimeError(f"a curva com 100% do treino não reproduz o ponto oficial ({dif_cheio:.3e})")
    verif.append(f"curva com 100% do treino = ponto oficial (máx |dif.| = {dif_cheio:.3e})")
    verif.append(f"tamanhos do treino dos cortes de 2018 = {list(TAMANHOS_2018.values())} (os do registo)")
    regra_d1 = sens[(sens["modelo_codigo"] == REGRA) & (sens["periodo"] == "2019")]["prec_top10"].mean()
    verif.append(f"referência da regra em 2019: prec_top10_vendas_d14 de ml.antecedencia_deteccao = {regra_2019!r} "
                 f"(média dos 4 cortes recalculada: {regra_d1!r}; |dif.| = {abs(regra_d1 - regra_2019):.3e})")
    p2018 = curva[curva["subamostra"] == "tamanho_2018"]["prec_top10"].mean()
    lr = leitura_robustez(resumo)
    leitura = [f"P-05 (2019): {lr['P-05']}. É uma leitura sem IC, mais fraca do que a oficial, e não a substitui.",
               f"H1 (2018): {lr['H1']}. É uma leitura sem IC, mais fraca do que a oficial, e não a substitui.",
               f"H2: {leitura_h2(resumo)}.",
               f"Tamanho do treino: precisão no top-10% do M2 em 2019 com os tamanhos de 2018 (média de 4 cortes × 5 "
               f"sementes) = {p2018:.4f}, contra {regra_2019:.4f} da regra → «{leitura_tamanho(p2018, regra_2019)}»."]
    return {"csv": {"E52d_sensibilidade.csv": sens, "E52d_sensibilidade_resumo.csv": resumo,
                    "E52d_curva_aprendizagem.csv": curva},
            "verificacao": verif, "leitura": leitura, "tabela": resumo}


def acrescentar_parametros(sens: pd.DataFrame) -> pd.DataFrame:
    """Colunas learning_rate, max_iter e min_samples_leaf de cada configuração (nulas na regra, que não tem
    configuração; com o pandas 3 o nulo da coluna de texto é NaN, por isso testa-se o tipo e não a verdade)."""
    params = dict(configuracoes())
    tem = sens["configuracao"].map(lambda n: isinstance(n, str))
    sens = sens.copy()
    sens["learning_rate"] = [params[n]["learning_rate"] if t else np.nan for n, t in zip(sens["configuracao"], tem)]
    sens["max_iter"] = pd.array([params[n]["max_iter"] if t else None for n, t in zip(sens["configuracao"], tem)],
                                dtype="Int64")
    sens["min_samples_leaf"] = pd.array([params[n].get("min_samples_leaf", 20) if t else None
                                         for n, t in zip(sens["configuracao"], tem)], dtype="Int64")
    return sens[["configuracao", "learning_rate", "max_iter", "min_samples_leaf", "periodo", "data_corte",
                 "modelo_codigo", "n_treino", "n_teste", "wape", "spearman", "prec_top10"]]


def resumo_sensibilidade(sens: pd.DataFrame) -> pd.DataFrame:
    """Por configuração × período: cortes em que o M2 tem WAPE menor do que o M0, médias e diferença M2 − regra no
    top-10% (média dos cortes) com o número de cortes em que o M2 fica acima da regra."""
    regra = sens[sens["modelo_codigo"] == REGRA].set_index(["periodo", "data_corte"])
    linhas = []
    for (nome, periodo), g in sens[sens["configuracao"].notna()].groupby(["configuracao", "periodo"], sort=False):
        m2 = g[g["modelo_codigo"] == M2].set_index("data_corte")
        m0 = g[g["modelo_codigo"] == M0].set_index("data_corte")
        rg = regra.loc[periodo].loc[m2.index]
        linhas.append({"configuracao": nome, "periodo": periodo, "n_cortes": len(m2),
                       "wape_m2": m2["wape"].mean(), "wape_m0": m0["wape"].mean(),
                       "dif_wape_m2_m0": m2["wape"].mean() - m0["wape"].mean(),
                       "cortes_m2_melhor_wape": int((m2["wape"] < m0.loc[m2.index, "wape"]).sum()),
                       "spearman_m2": m2["spearman"].mean(), "spearman_m0": m0["spearman"].mean(),
                       "prec_top10_m2": m2["prec_top10"].mean(), "prec_top10_m0": m0["prec_top10"].mean(),
                       "prec_top10_regra": rg["prec_top10"].mean(),
                       "dif_prec_top10_m2_regra": m2["prec_top10"].mean() - rg["prec_top10"].mean(),
                       "cortes_m2_melhor_prec_top10_regra": int((m2["prec_top10"] > rg["prec_top10"]).sum())})
    return pd.DataFrame(linhas)


# ====================================================================== P-18 (E52-e)
def tercis(yh: np.ndarray) -> np.ndarray:
    """T1: ŷ <= quantil 1/3; T2: até ao quantil 2/3; T3: acima (quantis com interpolação linear)."""
    q1, q2 = np.quantile(yh, [1 / 3, 2 / 3])
    return np.where(yh <= q1, "T1", np.where(yh <= q2, "T2", "T3"))


def categoria_rara(treino: pd.DataFrame, teste: pd.DataFrame, limiar: int = MIN_TREINO_RARA) -> np.ndarray:
    """Categoria com menos de `limiar` produtos no treino do corte (0 incluído)."""
    n = treino["categoria_key"].value_counts()
    return (teste["categoria_key"].map(n).fillna(0) < limiar).to_numpy()


def wape_e_vies(y, yh) -> dict:
    y, yh = np.asarray(y, dtype="float64"), np.asarray(yh, dtype="float64")
    return {"wape": wape(y, yh), "vies": float((yh.sum() - y.sum()) / y.sum())}


def metricas_por_segmento(d: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por produto de teste com alvo (colunas periodo, categoria, tercil, rara, valor_real e uma por
    modelo). Por ano × segmentação × segmento × modelo, com os 4 cortes juntos: n, Σy, Σŷ, WAPE, viés e Spearman
    (a regra só tem Spearman). S1 só com as categorias com >= 30 produtos no ano."""
    d = d.assign(rara_txt=np.where(d["rara"], "rara", "não rara"))
    linhas = []
    for periodo, dp in d.groupby("periodo", sort=True):
        n_cat = dp["categoria"].value_counts()
        elegiveis = set(n_cat[n_cat >= MIN_PRODUTOS_CATEGORIA].index)
        for segmentacao, coluna, filtro in (("S1", "categoria", dp["categoria"].isin(elegiveis)),
                                            ("S2", "tercil", np.ones(len(dp), dtype=bool)),
                                            ("S3", "rara_txt", np.ones(len(dp), dtype=bool))):
            for segmento, g in dp[np.asarray(filtro)].groupby(coluna, sort=True):
                y = g["valor_real"].to_numpy(dtype="float64")
                for codigo in (M2, M0, REGRA):
                    yh = g[codigo].to_numpy(dtype="float64")
                    m = wape_e_vies(y, yh) if codigo != REGRA else {"wape": np.nan, "vies": np.nan}
                    linhas.append({"periodo": periodo, "segmentacao": segmentacao, "segmento": segmento,
                                   "modelo_codigo": codigo, "n": len(g), "soma_real": float(y.sum()),
                                   "soma_previsto": float(yh.sum()) if codigo != REGRA else np.nan, **m,
                                   "spearman": float(spearmanr(y, yh)[0])})
    return pd.DataFrame(linhas)


def ganho_por_termo(pares: pd.DataFrame, modelo: str = "A_MOMENTUM", horizonte: int = 1) -> pd.DataFrame:
    """1 − Σe/Σe0 por termo, no período «2019»."""
    p = pares[(pares["modelo_codigo"] == modelo) & (pares["horizonte"] == horizonte)]
    p = p[periodo_da_origem(p["origem"]) == "2019"]
    g = (p.groupby(["tipo", "atributo_key"])
         .agg(n=("erro", "size"), soma_erro=("erro", "sum"), soma_erro_b0=("erro_b0", "sum")).reset_index())
    g["ganho"] = 1 - g["soma_erro"] / g["soma_erro_b0"]
    return g


def consistencia(seg: pd.DataFrame) -> pd.DataFrame:
    """S2 e S3: ordem dos segmentos em cada métrica × modelo, em cada ano, e se é a mesma nos dois anos (o único
    caso em que o registo deixa comentar uma diferença, e só como descrição)."""
    linhas = []
    for segmentacao in ("S2", "S3"):
        s = seg[seg["segmentacao"] == segmentacao]
        for codigo in (M2, M0, REGRA):
            for metrica in (("spearman",) if codigo == REGRA else ("wape", "vies", "spearman")):
                ordens = {}
                for periodo, g in s[s["modelo_codigo"] == codigo].groupby("periodo"):
                    g = g.sort_values(metrica, ascending=False)
                    ordens[periodo] = " > ".join(g["segmento"].tolist())
                linhas.append({"segmentacao": segmentacao, "modelo_codigo": codigo, "metrica": metrica,
                               "ordem_2018": ordens.get("2018"), "ordem_2019": ordens.get("2019"),
                               "mesmo_sentido": ordens.get("2018") == ordens.get("2019")})
    return pd.DataFrame(linhas)


def parte_e(c: Connection) -> dict:
    var = ler_variaveis(c)
    oficiais = ler_previsoes_produto(c)
    aval_todas = ler_avaliacao(c)
    avaliacao = _avaliacao_de_referencia(aval_todas)
    atributos = ler_atributos(c)
    nomes = atributos.set_index("atributo_key")["valor"]
    vista = pd.read_sql(text("SELECT modelo_codigo, vies, wape FROM dw.vw_avaliacao_modelo WHERE nivel = 'produto'"), c)
    produtos, previsto, met = [], [], []
    for periodo, cortes in PERIODOS.items():
        for corte in cortes:
            tr, teste, prev, _ = _corte(var, corte)
            y = teste["alvo_d14_d84"].to_numpy(dtype="float64")
            produtos.append(pd.DataFrame({
                "periodo": periodo, "data_corte": corte, "produto_key": teste["produto_key"].to_numpy(),
                "categoria": teste["categoria_key"].map(nomes).fillna(teste["categoria_key"].astype(str)).to_numpy(),
                "tercil": tercis(prev[M2]),
                "rara": categoria_rara(tr, teste), "valor_real": y, M2: prev[M2], M0: prev[M0],
                REGRA: vendas_d14(teste)}))
            for codigo in (M0, M2):
                previsto.append(pd.DataFrame({"modelo_codigo": codigo, "produto_key": teste["produto_key"].to_numpy(),
                                              "data_corte": corte, "valor_previsto": prev[codigo]}))
                met.append({"modelo_codigo": codigo, "data_corte": corte, "n_treino": len(tr), "n_teste": len(y),
                            **_metricas3(y, prev[codigo]), **{"vies": wape_e_vies(y, prev[codigo])["vies"]}})
    d = pd.concat(produtos, ignore_index=True)
    previsto = pd.concat(previsto, ignore_index=True)
    met = pd.DataFrame(met)
    verif = _comparar_com_oficial(previsto[previsto["data_corte"].isin(CORTES_AVALIACAO)],
                                  oficiais[oficiais["modelo_codigo"].isin([M0, M2])][
                                      ["modelo_codigo", "produto_key", "data_corte", "valor_previsto"]],
                                  avaliacao, met.drop(columns="vies"))
    v19 = met[met["data_corte"].isin(CORTES_AVALIACAO)].groupby("modelo_codigo")["vies"].mean()
    dif_vies = max(abs(v19[k] - vista.set_index("modelo_codigo").loc[k, "vies"]) for k in (M0, M2))
    if dif_vies > TOLERANCIA:
        raise RuntimeError(f"o viés de 2019 não reproduz dw.vw_avaliacao_modelo ({dif_vies:.3e})")
    verif.append(f"viés por corte de 2019 (média dos 4 cortes, a que a vista expõe) = dw.vw_avaliacao_modelo no M0 e "
                 f"no M2 (máx |dif.| = {dif_vies:.3e})")
    seg = metricas_por_segmento(d)
    for periodo in PERIODOS:
        dp = d[d["periodo"] == periodo]
        s1 = seg[(seg["periodo"] == periodo) & (seg["segmentacao"] == "S1") & (seg["modelo_codigo"] == M2)]
        verif.append(f"{periodo}: {len(dp)} produtos de teste com alvo; S1 com {len(s1)} categorias e "
                     f"{int(s1['n'].sum())} produtos; S3 com {int(dp['rara'].sum())} produtos em categoria rara "
                     f"(o registo diz {ESPERADO_P18[periodo]})")
    # (e2) ganho do A_MOMENTUM por termo, a 1 semana, no período «2019»
    pares = emparelhar(ler_previsoes_atributo(c))
    termos = ganho_por_termo(pares)
    termos.insert(2, "valor", termos["atributo_key"].map(nomes).to_numpy())
    termos.insert(0, "periodo", "2019")
    termos.insert(1, "modelo_codigo", "A_MOMENTUM")
    termos.insert(2, "horizonte", 1)
    termos = termos.sort_values(["tipo", "atributo_key"], key=lambda c: c.map(ORDEM_TIPO) if c.name == "tipo" else c)
    cont = termos.groupby("tipo").agg(termos=("ganho", "size"), ganho_positivo=("ganho", lambda s: int((s > 0).sum())))
    cons = consistencia(seg)
    leitura = ["Só números, sempre com o n (frase fixada). Diferenças entre segmentos só se comentam se aparecerem nos "
               "dois anos e no mesmo sentido, e só como descrição:"]
    for r in cons.itertuples():
        leitura.append(f"{r.segmentacao}, {r.modelo_codigo}, {r.metrica}: 2018 {r.ordem_2018}; 2019 {r.ordem_2019} → "
                       f"{'mesmo sentido nos dois anos' if r.mesmo_sentido else 'sentido diferente: não se comenta'}")
    for tipo, r in cont.iterrows():
        leitura.append(f"(e2) {tipo}: {r['ganho_positivo']} de {r['termos']} termos com ganho do A_MOMENTUM > 0 "
                       "a 1 semana no período «2019».")
    return {"csv": {"E52e_erros_segmento.csv": seg, "E52e_ganho_por_termo.csv": termos},
            "verificacao": verif, "leitura": leitura, "tabela": cons}


# ====================================================================== execução
PARTES = {"a": ("P-14 (E52-a)", parte_a), "b": ("P-15 (E52-b)", parte_b), "c": ("P-16 (E52-c)", parte_c),
          "d": ("P-17 (E52-d)", parte_d), "e": ("P-18 (E52-e)", parte_e)}


def executar(parte: str, saida: Path = SAIDA) -> dict:
    registo, funcao = PARTES[parte]
    t0 = time.perf_counter()
    inicio = datetime.now().astimezone()
    eng = ligar()
    try:
        with eng.connect() as c:
            if c.execute(text("SHOW default_transaction_read_only")).scalar() != "on":
                raise RuntimeError("a ligação não está em modo só de leitura")
            antes = resumo_md5(c)
            r = funcao(c)
            c.rollback()
        with eng.connect() as c:
            depois = resumo_md5(c)
    finally:
        eng.dispose()
    if antes != depois:
        raise RuntimeError("os resumos MD5 antes e depois não coincidem: nada foi gravado")
    saida.mkdir(parents=True, exist_ok=True)
    for nome, df in r["csv"].items():
        escrever_csv(df, saida / nome)
    r.update(registo=registo, antes=antes, depois=depois, inicio=inicio, segundos=time.perf_counter() - t0)
    return r


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Análises descritivas E52 (pré-registo P-14 a P-18), só de leitura.")
    ap.add_argument("--parte", choices=sorted(PARTES), required=True)
    args = ap.parse_args(argv)
    commit, sujo = _git("rev-parse", "HEAD"), _git("status", "--porcelain")
    r = executar(args.parte)
    with pd.option_context("display.width", 220, "display.max_columns", 40, "display.max_rows", 400):
        print(f"# {r['registo']} — python -m src.analise.experiencia_descritivas --parte {args.parte}")
        print(f"início: {r['inicio'].isoformat(timespec='seconds')}; commit {commit}; árvore "
              f"{'com alterações por gravar' if sujo else 'limpa'}; duração {r['segundos']:.1f} s")
        print("\nResumo MD5 (antes | depois):")
        for (t, n, h), (_, n2, h2) in zip(r["antes"], r["depois"]):
            print(f"  {t:28s} {n:>7d} {h} | {n2:>7d} {h2}")
        print(f"  {'global':28s} {'':>7s} {md5_global(r['antes'])} | {'':>7s} {md5_global(r['depois'])}  "
              f"({'coincidem' if r['antes'] == r['depois'] else 'DIFEREM'})")
        print("\nVerificações:")
        for v in r["verificacao"]:
            print(f"  - {v}")
        print("\nCSV gravados:")
        for nome, df in r["csv"].items():
            print(f"  - {(SAIDA / nome).relative_to(RAIZ).as_posix()} ({len(df)} linhas)")
        print("\nLeitura (regra registada):")
        for linha in r["leitura"]:
            print(f"  {linha}")
        print("\nTabela:")
        print(r["tabela"].to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
