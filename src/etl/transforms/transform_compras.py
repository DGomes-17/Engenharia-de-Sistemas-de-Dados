"""Transformação dos talões (origem.compra_cliente) para stg.compra_cliente / dw.fact_compra.

Função pura: recebe o incremento extraído e devolve as linhas para stg e os problemas de
qualidade (Q03, Q05, Q06). Não usa informação posterior à data de referência.
"""
from __future__ import annotations

import pandas as pd

from src.etl.transforms.validacoes import (CLIENTE_DESCONHECIDO, CLIENTES_ANOMALOS, INICIO_FORA_PERIODO,
                                           Problema, ResultadoTransformacao, agregado_por_semana)

COLUNAS_CONTEUDO = ["cliente_id", "loja_id", "produto_id", "data_hora", "quantidade"]
COLUNAS_STG = ["linha_id", "cliente_id", "loja_id", "produto_id", "data_hora", "quantidade",
               "cliente_anomalo", "cliente_desconhecido", "fora_periodo"]


def transformar_compras(compras: pd.DataFrame) -> ResultadoTransformacao:
    df = compras.sort_values("linha_id").reset_index(drop=True)

    # Q03 — duplicado exato (todas as colunas exceto linha_id): fica a primeira ocorrência.
    # As cópias têm a mesma data_hora, logo estão sempre na mesma janela incremental.
    duplicado = df.duplicated(COLUNAS_CONTEUDO, keep="first")
    primeira = df[~duplicado].set_index(COLUNAS_CONTEUDO)["linha_id"]
    rejeitados = df[duplicado].copy()
    if not rejeitados.empty:
        rejeitados["duplicado_de"] = [primeira.loc[tuple(r)] for r in rejeitados[COLUNAS_CONTEUDO].itertuples(index=False)]
    df = df[~duplicado].copy()

    # Indicadores (Q05, cliente desconhecido, Q06)
    df["cliente_anomalo"] = df["cliente_id"].isin(CLIENTES_ANOMALOS)
    df["cliente_desconhecido"] = df["cliente_id"].eq(CLIENTE_DESCONHECIDO)
    df["fora_periodo"] = df["data_hora"] >= INICIO_FORA_PERIODO

    # Q05 — um registo por cliente anómalo, com o detalhe do incremento
    anomalos = df[df["cliente_anomalo"]]
    if anomalos.empty:
        q05 = pd.DataFrame(columns=["cliente_id", "linhas", "unidades", "primeira", "ultima", "detalhe"])
    else:
        g = anomalos.groupby("cliente_id")
        q05 = pd.DataFrame({"linhas": g.size(), "unidades": g["quantidade"].sum(),
                            "primeira": g["data_hora"].min().astype(str),
                            "ultima": g["data_hora"].max().astype(str)}).reset_index()
        q05["detalhe"] = q05[["linhas", "unidades", "primeira", "ultima"]].to_dict("records")

    # Q06 — um registo por semana fora do período
    q06 = agregado_por_semana(df[df["fora_periodo"]], "data_hora", "quantidade")

    return ResultadoTransformacao(
        stg=df[COLUNAS_STG],
        problemas=[
            Problema("Q03", rejeitados, ["linha_id"]),
            Problema("Q05", q05, ["cliente_id"], "detalhe"),
            Problema("Q06", q06, ["semana_inicio"], "detalhe"),
        ])
