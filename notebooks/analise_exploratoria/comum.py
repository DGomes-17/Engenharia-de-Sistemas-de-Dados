"""Funções partilhadas pelas análises exploratórias do Visuelle 2.0.

Só lê os CSV originais; não escreve nada na pasta do dataset.
Uso: os scripts recebem o caminho da pasta do dataset como 1.º argumento.
"""
import numpy as np
import pandas as pd

SEMANAS = [str(i) for i in range(12)]
# Clientes com volume incompatível com uma pessoa (34k/12k/9k linhas em 69 lojas em 4-6 dias).
CLIENTES_ANOMALOS = [170903, 171118, 171119]
FIM_ANALISE = pd.Timestamp("2020-02-24")  # antes do confinamento COVID (março 2020)


def carregar_vendas_longas(pasta):
    """sales.csv em formato longo: uma linha por par produto x loja x semana ativa.

    Definição de ATIVO: o par produto x loja está ativo na semana w se w estiver
    dentro das 12 semanas registadas a partir do seu release_date (k = 0..11).
    """
    s = pd.read_csv(f"{pasta}/sales.csv", index_col=0)
    s["release_date"] = pd.to_datetime(s["release_date"])
    p = pd.read_csv(f"{pasta}/price_discount_series.csv")
    longo = s.melt(
        id_vars=["external_code", "retail", "category", "color", "fabric", "release_date"],
        value_vars=SEMANAS, var_name="k", value_name="unid",
    )
    desc = p.melt(id_vars=["external_code", "retail"], value_vars=SEMANAS,
                  var_name="k", value_name="desconto")
    longo = longo.merge(desc, on=["external_code", "retail", "k"], how="left")
    longo["k"] = longo["k"].astype(int)
    longo["semana"] = longo["release_date"] + pd.to_timedelta(longo["k"] * 7, unit="D")
    return s, p, longo


def carregar_talões(pasta):
    c = pd.read_csv(f"{pasta}/customer_data.csv")
    c = c.drop_duplicates()
    c["data"] = pd.to_datetime(c["data"])
    c = c[~c["customer"].isin(CLIENTES_ANOMALOS)]
    c = c[c["data"] < FIM_ANALISE]
    return c


def carregar_gtrends(pasta):
    g = pd.read_csv(f"{pasta}/vis2_gtrends_data.csv", parse_dates=["date"]).set_index("date")
    return g.where(g >= 0)  # -1 é sentinela de série em falta


def intensidade_semanal(longo, atributo, min_ativos=30):
    """Painel atributo x semana: unidades, pares ativos, intensidade e controlos."""
    a = longo.groupby([atributo, "semana"]).agg(
        unid=("unid", "sum"), ativos=("unid", "size"),
        idade=("k", "mean"), desconto=("desconto", "mean"),
    ).reset_index()
    a = a[a["ativos"] >= min_ativos].copy()
    a["intens"] = a["unid"].clip(lower=0) / a["ativos"]
    a["y"] = np.log(a["intens"] + 0.05)
    a["log_unid"] = np.log(a["unid"].clip(lower=0) + 1)
    return a.rename(columns={atributo: "termo"})


def yoy(df, cols, chave="termo", tempo="semana", lag=52):
    """Diferença face à mesma semana do ano anterior (t - 52 semanas), por termo."""
    df = df.sort_values([chave, tempo]).copy()
    ant = df[[chave, tempo] + cols].copy()
    ant[tempo] = ant[tempo] + pd.Timedelta(weeks=lag)
    m = df.merge(ant, on=[chave, tempo], suffixes=("", "_ant"))
    for c in cols:
        m["d_" + c] = m[c] - m[c + "_ant"]
    return m
