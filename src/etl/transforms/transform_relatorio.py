"""Transformação do relatório de vendas (venda_semanal_relatorio + desconto_semanal + preço do par)
para stg.relatorio_vendas / dw.fact_relatorio_vendas.

Grão: produto x loja x semana do ciclo (0–11). Problemas: Q01 (unidades negativas) e Q02
(desconto em falta ou fora de [0, 1)). O preço normalizado fica só como atributo descritivo.
"""
from __future__ import annotations

import pandas as pd

from src.etl.transforms.validacoes import DESCONTO_MAX_EXCLUSIVO, DESCONTO_MIN, Problema, ResultadoTransformacao

CHAVE = ["produto_id", "loja_id", "semana_ciclo"]
COLUNAS_STG = CHAVE + ["semana_inicio", "unidades", "unidades_validas", "unidades_negativas",
                       "desconto", "desconto_em_falta", "preco_normalizado"]


def transformar_relatorio(vendas: pd.DataFrame, descontos: pd.DataFrame, precos: pd.DataFrame) -> ResultadoTransformacao:
    # Junção pela chave composta: cada semana do relatório tem exatamente um desconto
    df = vendas.merge(descontos, on=CHAVE, how="outer", suffixes=("", "_desconto"), indicator=True)
    sem_par = df["_merge"] != "both"
    if sem_par.any():
        raise ValueError(f"{int(sem_par.sum())} semanas do relatório sem desconto correspondente (ou vice-versa)")
    if (df["semana_inicio"] != df["semana_inicio_desconto"]).any():
        raise ValueError("semana_inicio diferente entre o relatório de vendas e os descontos")
    df = df.drop(columns=["_merge", "semana_inicio_desconto"])

    df = df.merge(precos, on=["produto_id", "loja_id"], how="left", validate="many_to_one")

    # Q01 — unidades líquidas negativas: mantêm-se; unidades válidas = max(0, u)
    df["unidades_negativas"] = df["unidades"] < 0
    df["unidades_validas"] = df["unidades"].clip(lower=0)
    q01 = df.loc[df["unidades_negativas"], CHAVE + ["semana_inicio", "unidades"]]

    # Q02 — desconto em falta ou fora de [0, 1): fica NULL com indicador
    fora = df["desconto"].notna() & ~df["desconto"].between(DESCONTO_MIN, DESCONTO_MAX_EXCLUSIVO, inclusive="left")
    q02 = df.loc[df["desconto"].isna() | fora, CHAVE + ["semana_inicio", "desconto"]].copy()
    q02["motivo"] = q02["desconto"].map(lambda d: "em_falta" if pd.isna(d) else "fora_intervalo")
    df.loc[fora, "desconto"] = None
    df["desconto_em_falta"] = df["desconto"].isna()

    return ResultadoTransformacao(
        stg=df.sort_values(CHAVE)[COLUNAS_STG],
        problemas=[
            Problema("Q01", q01, CHAVE),
            Problema("Q02", q02, CHAVE),
        ])
