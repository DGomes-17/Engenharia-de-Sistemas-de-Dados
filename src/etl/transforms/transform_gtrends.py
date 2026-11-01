"""Transformação do Google Trends (formato longo) para stg.interesse_pesquisa / dw.fact_interesse_pesquisa.

Funções puras (sem acesso a bases):

* `transformar_interesse`: valida cada valor. O índice é RELATIVO (0–100, normalizado por série):
  - 0 é um valor real (interesse residual) e mantém-se;
  - -1 (série indisponível no fornecedor), vazio ou fora de [0, 100] -> NULL com `valor_em_falta`
    (Q09; um registo por termo na quarentena, com o detalhe desta deteção).
* `qualidade_series`: classifica cada série com as semanas JÁ carregadas (à data de referência):
  em_falta (nenhum valor), esparsa (Q10: > 50% de zeros nos valores existentes) ou valida.
  É só descritiva (C1): os modelos avaliam a qualidade à data da previsão.
"""
from __future__ import annotations

import pandas as pd

from src.etl.transforms.validacoes import Problema, ResultadoTransformacao

VALOR_INDISPONIVEL = -1.0
INDICE_MIN, INDICE_MAX = 0.0, 100.0
LIMIAR_ESPARSA = 0.5            # Q10: proporção de zeros ESTRITAMENTE superior a 50% (catálogo da Fase 2)
COLUNAS_STG = ["termo", "semana", "indice_interesse", "valor_em_falta"]


def motivo_invalido(valor: pd.Series) -> pd.Series:
    """Motivo pelo qual cada valor não é um índice válido (None se for válido)."""
    motivo = pd.Series(None, index=valor.index, dtype=object)
    motivo[valor.isna()] = "vazio"
    motivo[valor.eq(VALOR_INDISPONIVEL)] = "indisponivel_-1"
    fora = valor.notna() & ~valor.eq(VALOR_INDISPONIVEL) & ~valor.between(INDICE_MIN, INDICE_MAX)
    motivo[fora] = "fora_intervalo"
    return motivo


def transformar_interesse(longo: pd.DataFrame) -> ResultadoTransformacao:
    df = longo.copy()
    motivo = motivo_invalido(df["valor"])
    df["valor_em_falta"] = motivo.notna()
    df["indice_interesse"] = df["valor"].where(~df["valor_em_falta"])

    # Q09 — um registo por termo (identidade estável), com o detalhe desta deteção
    invalidos = df[df["valor_em_falta"]].assign(motivo=motivo[df["valor_em_falta"]])
    if invalidos.empty:
        q09 = pd.DataFrame(columns=["termo", "detalhe"])
    else:
        linhas = []
        for termo, g in invalidos.groupby("termo", sort=True):
            linhas.append({"termo": termo, "detalhe": {
                "semanas": int(len(g)),
                "motivos": {k: int(v) for k, v in g["motivo"].value_counts().sort_index().items()},
                "primeira": g["semana"].min().strftime("%Y-%m-%d"),
                "ultima": g["semana"].max().strftime("%Y-%m-%d")}})
        q09 = pd.DataFrame(linhas)

    stg = df.sort_values(["termo", "semana"])[COLUNAS_STG].reset_index(drop=True)
    return ResultadoTransformacao(stg=stg, problemas=[Problema("Q09", q09, ["termo"], "detalhe")])


def qualidade_series(serie: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por termo: semanas carregadas, valores existentes, zeros, tem_serie_gt e qualidade_gt.

    `serie` tem as colunas termo, indice_interesse (NULL = em falta) com TODAS as semanas já carregadas.
    """
    g = serie.groupby("termo")["indice_interesse"]
    q = pd.DataFrame({"semanas": g.size(), "com_valor": g.count(),
                      "zeros": g.apply(lambda s: int((s == 0).sum()))}).reset_index()
    q["prop_zeros"] = (q["zeros"] / q["com_valor"]).where(q["com_valor"] > 0)
    q["tem_serie_gt"] = q["com_valor"] > 0
    q["qualidade_gt"] = "valida"
    q.loc[q["prop_zeros"] > LIMIAR_ESPARSA, "qualidade_gt"] = "esparsa"
    q.loc[~q["tem_serie_gt"], "qualidade_gt"] = "em_falta"
    return q
