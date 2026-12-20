"""Viabilidade em unidades contáveis (cap. 2, subsecção «Compensa?»): contas sobre os CSV do Anexo G.

Funções puras, sem acesso a bases: leem os resultados exportados do DW (`docs/relatorio/anexos/repositorio/G_*.csv`)
e reproduzem os números da subsecção, sem preços nem custos:

* alertas, falsos positivos e acertos do M2 face ao M0, nos 4 cortes de 2019 (G.4). Os orçamentos de alertas são
  diferentes: cada modelo marca os produtos acima do seu próprio limiar;
* acertos no top-10%, em 2019 e em 2018, do M2 face ao M0 e face à regra sem modelo (G.1 e G.3). A precisão no
  top-10% de um corte é acertos ÷ tamanho da lista prevista (`deteccao_precoce.precisao_top`). Com previsões
  contínuas, sem empates, o tamanho só depende do número de produtos de teste, e os acertos são precisão × tamanho.
  A regra ordena por talões inteiros, com empates, e a sua lista pode ser maior: os seus acertos contam-se numa lista
  do tamanho da do M2 («cerca de» quando não dão inteiros);
* a carga de revisão (alertas por semana) e o limiar por alerta r > (1 − p)/p, em que r é a razão entre o ganho líquido
  de agir sobre um alerta certo e a perda de agir sobre um alerta errado, e p a precisão dos alertas.
  (1 − p)/p é falsos positivos ÷ acertos. É uma ilustração com os pressupostos à vista, não uma estimativa.

Uso: python -m src.analise.viabilidade
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.analise.deteccao_precoce import PERCENTIL_ALERTA
from src.config import RAIZ_PROJETO

PASTA_G = RAIZ_PROJETO / "docs" / "relatorio" / "anexos" / "repositorio"
M0, M2, REGRA = "P_M0", "P_M2_TALOES", "R_REGRA_D14"
# Variante de `ml.avaliacao_deteccao` com os modelos e com a regra, por período (G.1 e G.3).
VARIANTES = {"2019": ("oficial", "referencia_2019"), "2018": ("retroativo_2018", "retroativo_2018")}
# Semanas do calendário de 2019: as coortes dos 4 cortes têm os lançamentos do ano todo, mas não há lançamentos em
# todas as semanas; alertas ÷ 52 é a carga média por semana de operação, não por semana com lançamentos.
SEMANAS_2019 = 52
# Publicados no cap. 7 e não no Anexo G: os alertas emitidos pelo M2 em 2019, incluindo o produto ainda sem valor real
# (Tabela 7.15; o G.4 conta só os 387 com valor real), e os alertas por atributo em 2019 (secção 7.1; o G.4 só dá o
# total de 2018 a 2020, 192).
ALERTAS_M2_EMITIDOS_2019 = 388
ALERTAS_ATRIBUTO_2019 = 121


def ler(nome: str, pasta: Path = PASTA_G) -> pd.DataFrame:
    return pd.read_csv(pasta / nome)


def tamanho_lista_top(n: int, q: float = PERCENTIL_ALERTA) -> int:
    """Produtos com previsão ≥ quantil q (interpolação linear, como em `precisao_top`), se as n previsões não empatam."""
    posicoes = np.arange(n, dtype="float64")
    return int((posicoes >= np.quantile(posicoes, q)).sum())


def acertos_top(aval: pd.DataFrame, variante: str, modelo: str, tamanhos: pd.Series | None = None) -> pd.Series:
    """Acertos no top-10% por corte = precisão × tamanho da lista (por omissão, a lista do próprio modelo)."""
    linhas = aval[(aval["variante"] == variante) & (aval["modelo_codigo"] == modelo)].set_index("data_corte")
    k = linhas["n_teste"].map(tamanho_lista_top) if tamanhos is None else tamanhos.reindex(linhas.index)
    return linhas["prec_top10"] * k


def ganhos_top10(aval: pd.DataFrame, robustez: pd.DataFrame) -> pd.DataFrame:
    """Acertos no top-10% do M2 e de cada referência (M0 e regra), com a diferença de precisão e o IC 95% do G.3."""
    linhas = []
    for periodo, (var_modelos, var_regra) in VARIANTES.items():
        m2 = acertos_top(aval, var_modelos, M2)
        lista = aval[(aval["variante"] == var_modelos) & (aval["modelo_codigo"] == M2)].set_index("data_corte")
        k = lista["n_teste"].map(tamanho_lista_top)
        for ref, var in ((M0, var_modelos), (REGRA, var_regra)):
            b = acertos_top(aval, var, ref, k)
            r = robustez[(robustez["periodo"].astype(str) == periodo) & (robustez["modelo_a"] == M2)
                         & (robustez["modelo_b"] == ref) & (robustez["metrica"] == "prec_top10")].iloc[0]
            linhas.append({"periodo": periodo, "referencia": ref, "lista": int(k.sum()), "acertos_m2": m2.sum(),
                           "acertos_ref": b.sum(), "diferenca": m2.sum() - b.sum(), "dif_precisao": r["diferenca"],
                           "ic95_inf": r["ic95_inf"], "ic95_sup": r["ic95_sup"]})
    return pd.DataFrame(linhas)


def alertas(antecedencia: pd.DataFrame) -> pd.DataFrame:
    """Alertas, acertos, falsos positivos, precisão e limiar (1 − p)/p por modelo (G.4, cortes de 2019)."""
    a = antecedencia.set_index("modelo_codigo")[["n_alertas", "n_verdadeiros"]].astype(int)
    a = a.rename(columns={"n_alertas": "alertas", "n_verdadeiros": "acertos"})
    a["falsos_positivos"] = a["alertas"] - a["acertos"]
    a["precisao"] = a["acertos"] / a["alertas"]
    a["limiar_r"] = a["falsos_positivos"] / a["acertos"]
    return a


def ganhos_alertas(antecedencia: pd.DataFrame) -> dict[str, int]:
    """M2 − M0 em alertas, falsos positivos e acertos (orçamentos de alertas diferentes)."""
    a = alertas(antecedencia)
    return {c: int(a.at[M2, c] - a.at[M0, c]) for c in ("alertas", "falsos_positivos", "acertos")}


def carga_semanal() -> dict[str, float]:
    """Alertas por semana em 2019: de produto (M2) e de atributo."""
    return {"produto": ALERTAS_M2_EMITIDOS_2019 / SEMANAS_2019, "atributo": ALERTAS_ATRIBUTO_2019 / SEMANAS_2019}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    antecedencia = ler("G_antecedencia_deteccao.csv")
    a = alertas(antecedencia)
    print("Alertas nos cortes de 2019 (G.4):")
    print(a.loc[[M0, M2]].round(3).to_string())
    print("M2 − M0:", ganhos_alertas(antecedencia))
    print("\nAcertos no top-10% (G.1 e G.3):")
    top = ganhos_top10(ler("G_avaliacao_deteccao.csv"), ler("G_robustez_deteccao.csv"))
    print(top.round(3).to_string(index=False))
    print("\nAlertas por semana em 2019:", {k: round(v, 2) for k, v in carga_semanal().items()})


if __name__ == "__main__":
    main()
