"""Experiência isolada e só de leitura: o M2 contra a decisão revelada da empresa (pré-registo P-10, E25; emenda
ao ADR-0010).

Referência nova, R_EMPRESA_D14 («decisão revelada»): ordena os produtos de teste pelo `stock_inicial` de
ml.variaveis_produto_d14, as unidades repostas nas semanas terminadas até à origem D+14. Não está nas unidades do
alvo: só tem Spearman e precisão no top-10%. Cortes, coortes, conglomerados e sorteio são os da P-06
(src/analise/experiencia_robustez.py): 4 cortes de 2018 e os 4 de 2019, bootstrap por conglomerado (semana de
lançamento dentro do corte), o mesmo sorteio para todos os modelos, 2 000 réplicas, semente 0, percentis.

Comparações: (P_M2_TALOES, R_EMPRESA_D14) decide; (P_M0, R_EMPRESA_D14) é descritiva. Antes de ler o resultado, o
script para se:
  1. as 28 linhas de ml.robustez_deteccao, recalculadas com as comparações alargadas, não ficarem iguais (diferença 0);
  2. as métricas de 2019 dos modelos do catálogo não forem iguais às da variante oficial de ml.avaliacao_deteccao.

Só lê o DW (SELECT em transações só de leitura) e não regista execuções em ctl.execucao. Antes e depois, um resumo
MD5 das tabelas de resultados (regras comuns do pré-registo); os dois têm de coincidir. Saída:
docs/relatorio/anexos/repositorio/G_referencia_empresa_d14.csv (métricas por corte da referência e diferenças com IC,
com precisão total, no formato dos outros G_*.csv). A leitura segue a regra registada (a da P-06, sem condição de
cortes) e sai impressa, para o ficheiro de resultados.

Uso (a partir da raiz do projeto, com o DW a correr):
    python -m src.analise.experiencia_empresa_d14
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import re
import sys
import time
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from src.analise import experiencia_robustez as er
from src.analise.deteccao_precoce import MIN_TESTE, treino_e_teste
from src.config import Config, carregar_config
from src.utils.bd import criar_engine

EMPRESA = "R_EMPRESA_D14"
PERIODOS = er.PERIODOS                              # 2018: CORTES_2018; 2019: CORTES_AVALIACAO
COMPARACOES_EMPRESA = [(er.M2, EMPRESA), (er.M0, EMPRESA)]           # a 1.ª decide; a 2.ª é descritiva
COMPARACOES_ALARGADAS = [*er.COMPARACOES, *COMPARACOES_EMPRESA]
SO_ORDENACAO_ALARGADA = frozenset({*er.SO_ORDENACAO, EMPRESA})      # sem WAPE do stock contra o alvo
METRICAS_EMPRESA = ("spearman", "prec_top10")
NOME_METRICA = {"spearman": "Spearman", "prec_top10": "precisão no top-10 %"}
TABELAS_MD5 = ("dw.fact_previsao", "dw.fact_tendencia_atributo", "ml.avaliacao_deteccao", "ml.antecedencia_deteccao",
               "ml.persistencia_alertas", "ml.comparacao_atributo", "ml.robustez_deteccao", "ml.robustez_leitura")
COLUNAS_CSV = ["tipo", "periodo", "data_corte", "modelo_a", "modelo_b", "metrica", "n_cortes", "n_teste", "valor",
               "media_a", "media_b", "diferenca", "ic95_inf", "ic95_sup", "cortes_a_melhor", "replicas", "semente"]
INTEIRAS = ("n_cortes", "n_teste", "cortes_a_melhor", "replicas", "semente")
REAIS = ("valor", "media_a", "media_b", "diferenca", "ic95_inf", "ic95_sup")
SAIDA = (Path(__file__).resolve().parents[2] / "docs" / "relatorio" / "anexos" / "repositorio"
         / "G_referencia_empresa_d14.csv")
_NOME_TABELA = re.compile(r"[a-z_]+\.[a-z_]+")


# ====================================================================== previsões (funções puras)
def previsoes_empresa(var: pd.DataFrame, cortes) -> pd.DataFrame:
    """Uma linha R_EMPRESA_D14 por produto de teste com alvo, em cada corte com treino e teste (os cortes em que
    `previsoes_por_corte` treina os modelos), com `valor_previsto = stock_inicial` e a semana de lançamento."""
    lancamento = var.set_index("produto_key")["data_lancamento"]
    partes = []
    for corte in cortes:
        treino, teste = treino_e_teste(var, corte)
        if treino.empty or teste.empty:
            continue
        partes.append(pd.DataFrame({
            "modelo_codigo": EMPRESA, "produto_key": teste["produto_key"].to_numpy(), "data_corte": corte,
            "valor_previsto": teste["stock_inicial"].astype("float64").to_numpy(),
            "valor_real": teste["alvo_d14_d84"].astype("float64").to_numpy()}))
    if not partes:
        return pd.DataFrame(columns=["modelo_codigo", "produto_key", "data_corte", "valor_previsto", "valor_real",
                                     "semana_lancamento"])
    p = pd.concat(partes, ignore_index=True)
    p = p[p["valor_real"].notna()].copy()
    p["semana_lancamento"] = er.semana_de_lancamento(p["produto_key"].map(lancamento)).to_numpy()
    return p


def previsoes(var: pd.DataFrame, cortes) -> pd.DataFrame:
    """As previsões da P-06 (catálogo, log-linear e regra) seguidas das da referência da empresa."""
    return pd.concat([er.previsoes(var, cortes), previsoes_empresa(var, cortes)], ignore_index=True)


def metricas_empresa(prev: pd.DataFrame) -> pd.DataFrame:
    """Spearman e precisão no top-10% da referência por corte (cortes com pelo menos MIN_TESTE produtos com alvo)."""
    linhas = []
    for corte, g in prev[prev["modelo_codigo"] == EMPRESA].groupby("data_corte", sort=True):
        if len(g) < MIN_TESTE:
            continue
        y, yh = g["valor_real"].to_numpy(dtype="float64"), g["valor_previsto"].to_numpy(dtype="float64")
        linhas.append({"data_corte": pd.Timestamp(corte).date(), "n_teste": len(g),
                       **{m: er._metrica(m, y, yh) for m in METRICAS_EMPRESA}})
    return pd.DataFrame(linhas, columns=["data_corte", "n_teste", *METRICAS_EMPRESA])


def calcular(var: pd.DataFrame, replicas: int = er.REPLICAS) -> dict[str, pd.DataFrame]:
    """Métricas por corte da referência, intervalos de todas as comparações (as da P-06 e as da P-10) e as métricas
    de 2019 dos modelos do catálogo (para a comparação com a variante oficial)."""
    emp, ics, catalogo = [], [], None
    for periodo, cortes in PERIODOS.items():
        prev = previsoes(var, cortes)
        emp.append(metricas_empresa(prev).assign(periodo=periodo))
        ics.append(er.intervalos(prev, periodo, replicas, comparacoes=COMPARACOES_ALARGADAS,
                                 so_ordenacao=SO_ORDENACAO_ALARGADA))
        if periodo == "2019":
            n_treino = {corte: len(treino_e_teste(var, corte)[0]) for corte in cortes}
            catalogo = er.metricas_por_corte(prev[prev["modelo_codigo"].isin(er.CATALOGO)], n_treino)
    return {"metricas_empresa": pd.concat(emp, ignore_index=True)[["periodo", "data_corte", "n_teste",
                                                                    *METRICAS_EMPRESA]],
            "intervalos": pd.concat(ics, ignore_index=True), "metricas_catalogo_2019": catalogo}


# ====================================================================== verificações antes da leitura
def diferencas_robustez(ic: pd.DataFrame, guardado: pd.DataFrame) -> list[str]:
    """Linhas das comparações da P-06 em que o recálculo difere de ml.robustez_deteccao (exige-se diferença 0, em
    todas as colunas) ou que faltam de um dos lados."""
    chave = ["periodo", "modelo_a", "modelo_b", "metrica"]
    pares = set(er.COMPARACOES)
    novo = ic[[(a, b) in pares for a, b in zip(ic["modelo_a"], ic["modelo_b"])]][er.COLUNAS_IC]
    m = novo.merge(guardado[er.COLUNAS_IC], on=chave, how="outer", suffixes=("", "_guardado"), indicator=True)
    diferente = m["_merge"] != "both"
    for col in er.COLUNAS_IC:
        if col not in chave:
            a, b = m[col], m[f"{col}_guardado"]
            diferente |= ~((a == b) | (a.isna() & b.isna()))
    return [f"{r.periodo} {r.modelo_a} − {r.modelo_b} {r.metrica}" for r in m[diferente].itertuples()]


def verificar(r: dict[str, pd.DataFrame], guardado: pd.DataFrame, oficial: pd.DataFrame) -> None:
    """As duas verificações do pré-registo, antes de ler o resultado: levanta RuntimeError se alguma falhar."""
    d = diferencas_robustez(r["intervalos"], guardado)
    if d:
        raise RuntimeError(f"as comparações da P-06 recalculadas diferem de ml.robustez_deteccao em {len(d)} linhas "
                           f"({', '.join(d[:5])}): o script para antes de ler o resultado")
    d = er.diferencas_da_oficial(r["metricas_catalogo_2019"], oficial)
    if d:
        raise RuntimeError("as métricas de 2019 dos modelos do catálogo diferem das da variante oficial de "
                           f"ml.avaliacao_deteccao ({', '.join(d[:5])}): o script para antes de ler o resultado")


# ====================================================================== regra de leitura (P-10)
def celula(linha: pd.Series) -> str:
    """Regra da P-06 sem condição de cortes: «confirmada» (diferença > 0 e IC a excluir 0), «não confirmada com
    significância» (diferença > 0 e IC a incluir 0) ou «refutada» (diferença <= 0)."""
    return er._hipotese(linha)


def _num(x: float) -> str:
    return f"{x:+.3f}".replace(".", ",").replace("-", "−")


def _frase(r) -> str:
    if r.resultado == "confirmada":
        verbo = "ordena melhor do que a decisão revelada"
    elif r.resultado == "não confirmada com significância":
        verbo = "não se distingue da decisão revelada"
    else:
        verbo = "fica atrás da decisão revelada" if r.diferenca < 0 else "não fica à frente da decisão revelada"
    dif = "diferença nula" if r.diferenca == 0 else f"diferença {_num(r.diferenca)}"
    return (f"{r.periodo}, {NOME_METRICA[r.metrica]}: o M2 {verbo} ({dif} [IC 95 % {_num(r.ic95_inf)}; "
            f"{_num(r.ic95_sup)}]; melhor em {r.cortes_a_melhor} de {r.n_cortes} cortes)")


def leitura(ic: pd.DataFrame) -> dict:
    """Aplica a regra registada às 4 células (período x métrica) de M2 − R_EMPRESA_D14 e descreve M0 − referência."""
    colunas = ["periodo", "metrica", "n_cortes", "n_teste", "media_a", "media_b", "diferenca", "ic95_inf", "ic95_sup",
               "cortes_a_melhor"]
    linhas = []
    for periodo in PERIODOS:
        for metrica in METRICAS_EMPRESA:
            linha = er._linha(ic, periodo, er.M2, EMPRESA, metrica)
            if linha is None:
                raise ValueError(f"falta a célula {periodo} x {metrica} de {er.M2} − {EMPRESA}")
            linhas.append({**{k: linha[k] for k in colunas}, "resultado": celula(linha)})
    cel = pd.DataFrame(linhas, columns=[*colunas, "resultado"])
    confirmada = bool((cel["resultado"] == "confirmada").all())
    frases = [_frase(r) for r in cel.itertuples()]
    limitacoes = [f"{r.periodo}, {NOME_METRICA[r.metrica]}" for r in cel.itertuples() if r.resultado == "refutada"]
    if confirmada:
        texto = ("O M2 ordena melhor do que a decisão revelada da empresa, nos dois anos e nas duas métricas: "
                 + "; ".join(frases) + ".")
    else:
        texto = ("Hipótese não confirmada: o M2 não ordena melhor do que a decisão revelada da empresa nos dois anos "
                 "e nas duas métricas. Célula a célula: " + "; ".join(frases) + ".")
        if limitacoes:
            um = len(limitacoes) == 1
            texto += (f" {'A célula refutada' if um else 'As células refutadas'} ({'; '.join(limitacoes)}) "
                      f"{'entra' if um else 'entram'} no cap. 9 como limitação.")
    m0 = ic[(ic["modelo_a"] == er.M0) & (ic["modelo_b"] == EMPRESA)][["modelo_a", "modelo_b", *colunas]]
    m0 = m0.reset_index(drop=True)
    texto_m0 = "Descritivo, sem regra (M0 − decisão revelada): " + "; ".join(
        f"{r.periodo}, {NOME_METRICA[r.metrica]}: {_num(r.diferenca)} [IC 95 % {_num(r.ic95_inf)}; "
        f"{_num(r.ic95_sup)}], melhor em {r.cortes_a_melhor} de {r.n_cortes} cortes" for r in m0.itertuples()) + "."
    return {"hipotese": "confirmada" if confirmada else "não confirmada", "celulas": cel, "texto": texto,
            "limitacoes": limitacoes, "descritivo_m0": m0, "texto_m0": texto_m0}


# ====================================================================== CSV do Anexo G
def tabela_csv(met_empresa: pd.DataFrame, ic: pd.DataFrame) -> pd.DataFrame:
    """Linhas «corte» (métrica da referência por corte) e «diferenca» (a − R_EMPRESA_D14, média dos cortes, com IC),
    numa só tabela; as colunas que não se aplicam ficam vazias."""
    linhas = []
    for r in met_empresa.sort_values(["periodo", "data_corte"]).itertuples():
        for m in METRICAS_EMPRESA:
            linhas.append({"tipo": "corte", "periodo": r.periodo, "data_corte": pd.Timestamp(r.data_corte).date()
                           .isoformat(), "modelo_a": EMPRESA, "metrica": m, "n_teste": r.n_teste,
                           "valor": getattr(r, m)})
    for periodo in PERIODOS:
        for a, b in COMPARACOES_EMPRESA:
            for m in METRICAS_EMPRESA:
                linha = er._linha(ic, periodo, a, b, m)
                if linha is not None:
                    linhas.append({"tipo": "diferenca", **{k: linha[k] for k in er.COLUNAS_IC}})
    t = pd.DataFrame(linhas, columns=COLUNAS_CSV)
    for col in INTEIRAS:
        t[col] = t[col].astype("Int64")
    for col in REAIS:
        t[col] = t[col].astype("float64")
    return t


def _real_psql(x) -> str:
    """Um real como o `\\copy … CSV` do PostgreSQL o escreve: a representação mais curta que volta ao mesmo valor,
    sem «.0» nos inteiros (0, 1, -0); nulo vazio."""
    if pd.isna(x):
        return ""
    r = repr(float(x))
    return r[:-2] if r.endswith(".0") else r


def escrever_csv(t: pd.DataFrame, caminho: Path) -> None:
    """Como os G_*.csv (\\copy … CSV HEADER): vírgula, LF, UTF-8, nulos vazios e reais com precisão total."""
    t = t.copy()
    for col in REAIS:
        t[col] = t[col].map(_real_psql).astype("object")
    t.to_csv(caminho, index=False, lineterminator="\n", encoding="utf-8")


# ====================================================================== base de dados (só leitura)
@contextlib.contextmanager
def leitura_so(engine: Engine):
    """Ligação numa transação só de leitura (SET TRANSACTION READ ONLY), desfeita no fim."""
    with engine.connect() as c:
        c.execute(text("SET TRANSACTION READ ONLY"))
        if c.execute(text("SHOW transaction_read_only")).scalar_one() != "on":
            raise RuntimeError("a transação não ficou só de leitura")
        try:
            yield c
        finally:
            c.rollback()


def consulta_md5(tabela: str) -> str:
    """Linhas e MD5 de todas as linhas da tabela (texto de cada linha, por ordem fixa)."""
    if not _NOME_TABELA.fullmatch(tabela):
        raise ValueError(f"nome de tabela inválido: {tabela!r}")
    return (f"SELECT count(*) AS linhas, md5(coalesce(string_agg(t::text, E'\\n' ORDER BY t::text), '')) AS md5 "
            f"FROM {tabela} t")


def resumo_md5(c: Connection) -> pd.DataFrame:
    linhas = []
    for tabela in TABELAS_MD5:
        n, md5 = c.execute(text(consulta_md5(tabela))).one()
        linhas.append({"tabela": tabela, "linhas": int(n), "md5": md5})
    return pd.DataFrame(linhas, columns=["tabela", "linhas", "md5"])


def md5_diferentes(antes: pd.DataFrame, depois: pd.DataFrame) -> list[str]:
    m = antes.merge(depois, on="tabela", how="outer", suffixes=("_antes", "_depois"))
    dif = (m["linhas_antes"] != m["linhas_depois"]) | (m["md5_antes"] != m["md5_depois"])
    return list(m.loc[dif, "tabela"])


def md5_global(resumo: pd.DataFrame) -> str:
    texto = "\n".join(f"{r.tabela}:{r.linhas}:{r.md5}" for r in resumo.itertuples())
    return hashlib.md5(texto.encode("utf-8")).hexdigest()


def ler_robustez(c: Connection) -> pd.DataFrame:
    return pd.read_sql(text(f"SELECT {', '.join(er.COLUNAS_IC)} FROM ml.robustez_deteccao"), c)


def ler_oficial(c: Connection) -> pd.DataFrame:
    return pd.read_sql(text("SELECT modelo_codigo, data_corte, wape, spearman, prec_top10 "
                            "FROM ml.avaliacao_deteccao WHERE variante = 'oficial'"), c)


def executar(cfg: Config | None = None, saida: Path = SAIDA, replicas: int = er.REPLICAS) -> dict:
    t0 = time.perf_counter()
    cfg = cfg or carregar_config()
    dw = criar_engine(cfg.dw)
    try:
        with leitura_so(dw) as c:
            md5_antes = resumo_md5(c)
            var, guardado, oficial = er.ler_variaveis(c), ler_robustez(c), ler_oficial(c)
        if var.empty or oficial.empty or guardado.empty:
            raise RuntimeError("faltam ml.variaveis_produto_d14, a variante oficial de ml.avaliacao_deteccao ou "
                               "ml.robustez_deteccao")
        r = calcular(var, replicas)
        verificar(r, guardado, oficial)                     # para aqui, antes de ler o resultado, se falhar
        tabela = tabela_csv(r["metricas_empresa"], r["intervalos"])
        escrever_csv(tabela, saida)
        with leitura_so(dw) as c:
            md5_depois = resumo_md5(c)
    finally:
        dw.dispose()
    diferentes = md5_diferentes(md5_antes, md5_depois)
    if diferentes:
        raise RuntimeError(f"o resumo MD5 mudou durante a execução em {', '.join(diferentes)}")
    return {**r, "tabela": tabela, "leitura": leitura(r["intervalos"]), "md5_antes": md5_antes,
            "md5_depois": md5_depois, "n_robustez": len(guardado), "n_oficial": len(oficial),
            "segundos": time.perf_counter() - t0}


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(description="Experiência P-10: o M2 contra a decisão revelada da empresa (ordenar pelo "
                                        "stock até D+14).").parse_args(argv)
    r = executar()
    lt = r["leitura"]
    md5 = r["md5_antes"].merge(r["md5_depois"], on="tabela", suffixes=("_antes", "_depois"))
    with pd.option_context("display.width", 250, "display.max_colwidth", 80, "display.precision", 17):
        print("Verificações antes da leitura:")
        print(f"  1. {r['n_robustez']} linhas de ml.robustez_deteccao recalculadas com as comparações alargadas: "
              "iguais (diferença 0)")
        print(f"  2. métricas de 2019 do catálogo iguais às da variante oficial ({r['n_oficial']} linhas)")
        print("\nResumo MD5 (antes e depois):")
        print(md5.to_string(index=False))
        print(f"  global antes: {md5_global(r['md5_antes'])}; depois: {md5_global(r['md5_depois'])}")
        print("\nMétricas por corte da R_EMPRESA_D14:")
        print(r["metricas_empresa"].to_string(index=False))
        print("\nDiferenças a − R_EMPRESA_D14 (média dos cortes) e IC 95%:")
        print(r["intervalos"][r["intervalos"]["modelo_b"] == EMPRESA][er.COLUNAS_IC].to_string(index=False))
        print("\nCélulas (M2 − R_EMPRESA_D14):")
        print(lt["celulas"].to_string(index=False))
        print(f"\nHipótese: {lt['hipotese']}")
        print(f"Texto: {lt['texto']}")
        print(lt["texto_m0"])
        print(f"\nCSV: {SAIDA} ({len(r['tabela'])} linhas)")
        print(f"Tempo: {r['segundos']:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
