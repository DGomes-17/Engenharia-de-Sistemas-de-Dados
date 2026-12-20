"""Catálogo dos modelos previstos no plano (fonte única para dw.dim_modelo e para as Fases 5–6).

Decisão C3: o nível distingue
  * produto  — previsão das vendas fidelizadas no resto do ciclo de vida (D+14 a D+83), avaliada com
               WAPE, Spearman e precisão no top-10%;
  * categoria / cor / tecido — previsão da intensidade semanal (vendas fidelizadas / pares ativos)
               a 1, 4 e 8 semanas, avaliada com MAE, WAPE, MASE e viés.
As métricas são SEMPRE calculadas separadamente por nível.
"""
from __future__ import annotations

ALVO_PRODUTO = "Unidades fidelizadas do produto de D+14 a D+83 após o lançamento, inclusive (todas as lojas)"
ALVO_ATRIBUTO = "Intensidade semanal: unidades fidelizadas / pares ativos, a 1, 4 e 8 semanas"

_PRODUTO = [
    ("P_INGENUO_CAT", "Média da categoria (ingénuo)", "ingenuo", "média histórica da categoria (só treino)", False, False),
    ("P_M0", "M0 — informação de lançamento", "gradient_boosting",
     "atributos (codificação só com treino), mês, lojas abastecidas e stock reposto antes da origem", False, False),
    ("P_M1_GT", "M1 — lançamento + Google Trends", "gradient_boosting",
     "M0 + nível e variação homóloga do interesse de pesquisa dos 3 atributos (semanas já terminadas)", True, False),
    ("P_M2_TALOES", "M2 — lançamento + talões dos primeiros 14 dias", "gradient_boosting",
     "M0 + vendas D1–7 e D8–14, lojas com venda, aceleração, vendas por loja abastecida, venda sobre stock", False, True),
    ("P_M3_TALOES_GT", "M3 — talões + Google Trends", "gradient_boosting", "M2 + variáveis de M1", True, True),
]

_ATRIBUTO = [
    ("A_B0_PURO", "Sazonal ingénuo puro", "ingenuo", "y[t+h-52] (sem parâmetros)", False, False),
    ("A_B0_CONST", "Sazonal ingénuo com constante", "ingenuo", "y[t+h-52] + desvio médio do treino", False, False),
    ("A_ETS", "ETS / Holt-Winters", "ets", "própria série (sazonalidade de 52 semanas)", False, False),
    ("A_MOMENTUM", "Regressão com momentum dos talões", "regressao",
     "sazonal ingénuo + crescimento homólogo dos talões nos últimos 14 dias", False, True),
    ("A_MOMENTUM_ACEL", "Regressão com momentum e aceleração", "regressao", "A_MOMENTUM + aceleração a 7 dias", False, True),
    ("A_GT", "Regressão com Google Trends", "regressao",
     "sazonal ingénuo + variação homóloga do interesse de pesquisa (4 semanas)", True, False),
    ("A_MOMENTUM_GT", "Regressão com momentum e Google Trends", "regressao", "A_MOMENTUM + A_GT", True, True),
]

NIVEIS_ATRIBUTO = ("categoria", "cor", "tecido")


def catalogo() -> list[dict]:
    linhas = [dict(codigo=c, nivel="produto", versao=1, nome=n, familia=f, alvo=ALVO_PRODUTO,
                   variaveis=v, usa_gt=gt, usa_taloes=tal) for c, n, f, v, gt, tal in _PRODUTO]
    for nivel in NIVEIS_ATRIBUTO:
        linhas += [dict(codigo=c, nivel=nivel, versao=1, nome=n, familia=f, alvo=ALVO_ATRIBUTO,
                        variaveis=v, usa_gt=gt, usa_taloes=tal) for c, n, f, v, gt, tal in _ATRIBUTO]
    return linhas
