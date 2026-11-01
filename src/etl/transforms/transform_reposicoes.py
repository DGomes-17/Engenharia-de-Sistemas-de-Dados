"""Transformação das reposições (origem.reposicao) para stg.reposicao / dw.fact_reposicao.

Grão do facto: produto x loja x semana ISO (segunda-feira). Problemas: Q04 (chave repetida,
quantidades somadas) e Q06 (semanas a partir de 2020-02-24).
"""
from __future__ import annotations

import pandas as pd

from src.etl.transforms.validacoes import INICIO_FORA_PERIODO, Problema, ResultadoTransformacao, agregado_por_semana

CHAVE = ["produto_id", "loja_id", "semana_inicio"]
COLUNAS_STG = CHAVE + ["quantidade", "n_linhas_origem", "chave_duplicada", "fora_periodo"]


def transformar_reposicoes(reposicoes: pd.DataFrame) -> ResultadoTransformacao:
    df = reposicoes.sort_values("reposicao_id")

    # Coerência estrutural: semana_inicio é a segunda-feira da semana ISO indicada
    iso = df["semana_inicio"].dt.isocalendar()
    incoerentes = (df["semana_inicio"].dt.day_of_week != 0) | (iso["year"] != df["ano_iso"]) | (iso["week"] != df["semana_iso"])
    if incoerentes.any():
        raise ValueError(f"{int(incoerentes.sum())} reposições com semana_inicio incoerente com ano/semana ISO")

    # Q04 — chave repetida: soma das quantidades no grão produto x loja x semana.
    # As linhas repetidas têm a mesma semana, logo estão sempre na mesma janela incremental.
    g = df.groupby(CHAVE, sort=True)
    stg = g.agg(quantidade=("quantidade", "sum"), n_linhas_origem=("reposicao_id", "size")).reset_index()
    stg["chave_duplicada"] = stg["n_linhas_origem"] > 1
    stg["fora_periodo"] = stg["semana_inicio"] >= INICIO_FORA_PERIODO

    repetidas = stg[stg["chave_duplicada"]][CHAVE]
    if repetidas.empty:
        q04 = pd.DataFrame(columns=["produto_id", "loja_id", "ano_semana_iso", "linhas", "quantidade_somada"])
    else:
        linhas = df.merge(repetidas, on=CHAVE)
        q04 = (linhas.groupby(CHAVE)
               .apply(lambda x: pd.Series({
                   "ano_semana_iso": f"{int(x['ano_iso'].iloc[0])}-W{int(x['semana_iso'].iloc[0]):02d}",
                   "linhas": x[["reposicao_id", "quantidade"]].to_dict("records"),
                   "quantidade_somada": int(x["quantidade"].sum())}), include_groups=False)
               .reset_index())
        q04 = q04[["produto_id", "loja_id", "ano_semana_iso", "linhas", "quantidade_somada"]]

    q06 = agregado_por_semana(df[df["semana_inicio"] >= INICIO_FORA_PERIODO], "semana_inicio", "quantidade")

    return ResultadoTransformacao(
        stg=stg[COLUNAS_STG],
        problemas=[
            Problema("Q04", q04, ["produto_id", "loja_id", "ano_semana_iso"]),
            Problema("Q06", q06, ["semana_inicio"], "detalhe"),
        ])
