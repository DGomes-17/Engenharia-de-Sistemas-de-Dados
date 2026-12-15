"""Experiência isolada (E24): previsão por atributo nas origens do 2.º semestre de 2018, com pré-registo.

A Fase 6 avaliou as origens de 2019, que a análise exploratória também usou para escolher os sinais. Aqui o protocolo
repete-se com o início do teste em 2018-07-02 e avaliam-se as origens de 2018-07-02 a 2018-12-31: um período nunca
usado como teste nem na escolha dos sinais. Não é um período nunca visto: os pares de 2018 entraram no treino das
regressões, na análise exploratória e na execução oficial, como os produtos de 2018 na P-06. Com este início, a
seleção dos termos e a padronização usam só as semanas anteriores (previsao.prever, parâmetro inicio_teste). Fica sem
ETS, que precisa de 104 semanas contíguas antes de cada origem.

Métricas: avaliacao.metricas (comparação emparelhada com o sazonal ingénuo; IC de 95% por bootstrap em blocos de 4
semanas de origens), só sobre as previsões de 2018. O gerador aleatório é partilhado pelos grupos, e juntar estas
previsões às da execução oficial mudaria os IC publicados. Com 27 origens há 7 blocos, por isso o IC é aproximado
(coluna n_blocos).

Hipótese H3 (REGRA_H3; o texto do pré-registo em docs/ideias.md tem de ser este): a 1 semana, o A_MOMENTUM tem ganho
de MAE face ao A_B0_PURO em pelo menos 2 dos 3 tipos, com o IC a excluir 0. Leituras: «confirmada»; «não confirmada
com significância» (ganho positivo em 2 ou 3 tipos, mas o IC exclui 0 em menos de 2); «refutada» (ganho positivo em
menos de 2 tipos). A 4 e 8 semanas, o resultado é descritivo.

Só lê o DW, numa transação READ ONLY, e grava dois CSV para o Anexo G. Não escreve em nenhuma base.

Uso (a partir da raiz do projeto, SÓ depois do commit do pré-registo):
    python -m src.analise.experiencia_atributo_2018 --data-referencia 2020-02-24
"""
from __future__ import annotations

import argparse
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from src.analise.avaliacao import BLOCO_DIAS, escala_mase, metricas
from src.analise.previsao import HORIZONTES, W, prever
from src.config import RAIZ_PROJETO, carregar_config
from src.utils.bd import criar_engine

INICIO_TESTE_2018 = pd.Timestamp("2018-07-02")
FIM_TESTE_2018 = pd.Timestamp("2018-12-31")
ROTULO = "2018-07-02_a_2018-12-31"
PERIODOS_2018 = ((FIM_TESTE_2018, ROTULO), (None, "depois_do_teste"))
ULTIMO_ALVO = FIM_TESTE_2018 + max(HORIZONTES) * W
TIPOS = ("categoria", "cor", "tecido")
MODELO, REFERENCIA, HORIZONTE_H3 = "A_MOMENTUM", "A_B0_PURO", 1
REGRA_H3 = (f"a {HORIZONTE_H3} semana, ganho de MAE do {MODELO} face ao {REFERENCIA} > 0 com o IC de 95% a excluir 0 "
            "em pelo menos 2 dos 3 tipos")
DATA_REFERENCIA_PADRAO = date(2020, 2, 24)
PASTA_SAIDA = RAIZ_PROJETO / "docs" / "relatorio" / "anexos" / "repositorio"
FICHEIRO_METRICAS, FICHEIRO_LEITURA = "G_previsao_atributo_2018.csv", "G_previsao_atributo_2018_leitura.csv"
CHAVE = ["tipo", "horizonte", "periodo", "modelo_codigo"]
COLUNAS_METRICAS = ["periodo", "tipo", "horizonte", "modelo_codigo", "n", "n_origens", "n_blocos", "mae", "mae_b0_puro",
                    "ganho_vs_b0_puro", "ganho_vs_b0_const", "ic95_inf", "ic95_sup", "mase", "wape", "vies", "smape",
                    "rmse"]
COLUNAS_LEITURA = ["hipotese", "periodo", "regra", "resultado", "detalhe"]
SQL_TENDENCIA = """
    SELECT t.atributo_key, a.tipo, d.data AS semana, t.intensidade, t.momentum_14d, t.aceleracao_7d,
           t.interesse_homologo_gt
    FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key)
    JOIN dw.dim_data d USING (data_key) WHERE d.data + 7 <= :ref"""


# ====================================================================== previsões e métricas (funções puras)
def previsoes_2018(tend: pd.DataFrame) -> pd.DataFrame:
    """Previsões das origens de 2018-07-02 a 2018-12-31, sem ETS. As semanas depois do último alvo ficam de fora."""
    t = tend[tend["semana"] <= ULTIMO_ALVO]
    p = prever(t, com_ets=False, inicio_teste=INICIO_TESTE_2018, periodos=PERIODOS_2018)
    return p[p["periodo"] == ROTULO].reset_index(drop=True)


def n_blocos(prev: pd.DataFrame) -> pd.DataFrame:
    """Número de blocos do bootstrap por grupo, com a partição de avaliacao.metricas (28 dias desde a 1.ª origem)."""
    p = prev.dropna(subset=["y", "previsto"])
    blocos = p.groupby(CHAVE)["origem"].agg(lambda o: ((o - o.min()).dt.days // BLOCO_DIAS).nunique())
    return blocos.rename("n_blocos").reset_index()


def comparar(tend: pd.DataFrame) -> pd.DataFrame:
    """Métricas por tipo, horizonte e modelo, calculadas só sobre as previsões de 2018."""
    t = tend[tend["semana"] <= ULTIMO_ALVO]
    prev = previsoes_2018(t)
    met = metricas(prev, escala_mase(t)).merge(n_blocos(prev), on=CHAVE, validate="1:1")
    return met[COLUNAS_METRICAS].sort_values(["periodo", "tipo", "modelo_codigo", "horizonte"]).reset_index(drop=True)


def _texto(tipo: str, linha: pd.Series) -> str:
    ic = ("sem IC" if pd.isna(linha["ic95_inf"])
          else f"IC 95% {linha['ic95_inf']:+.4f}; {linha['ic95_sup']:+.4f}")
    return (f"{tipo}: ganho {linha['ganho_vs_b0_puro']:+.4f} [{ic}]; n = {int(linha['n'])}; "
            f"{int(linha['n_origens'])} origens; {int(linha['n_blocos'])} blocos")


def leitura_h3(met: pd.DataFrame) -> pd.DataFrame:
    """Aplica a regra de leitura da H3 às métricas de 2018."""
    g = met[(met["modelo_codigo"] == MODELO) & (met["horizonte"] == HORIZONTE_H3) & (met["periodo"] == ROTULO)]
    g = g.set_index("tipo")
    no_sentido = [t for t in TIPOS if t in g.index and g.at[t, "ganho_vs_b0_puro"] > 0]
    significativos = [t for t in no_sentido if pd.notna(g.at[t, "ic95_inf"]) and g.at[t, "ic95_inf"] > 0]
    resultado = ("confirmada" if len(significativos) >= 2
                 else "não confirmada com significância" if len(no_sentido) >= 2 else "refutada")
    detalhe = " | ".join(_texto(t, g.loc[t]) if t in g.index else f"{t}: sem previsões" for t in TIPOS)
    return pd.DataFrame([{"hipotese": "H3", "periodo": ROTULO, "regra": REGRA_H3, "resultado": resultado,
                          "detalhe": detalhe}], columns=COLUNAS_LEITURA)


def gravar(met: pd.DataFrame, leitura: pd.DataFrame, pasta: Path = PASTA_SAIDA) -> list[Path]:
    """Os dois CSV do Anexo G, com precisão total e fins de linha LF."""
    caminhos = [pasta / FICHEIRO_METRICAS, pasta / FICHEIRO_LEITURA]
    for df, caminho in zip((met, leitura), caminhos):
        df.to_csv(caminho, index=False, lineterminator="\n")
    return caminhos


# ====================================================================== leitura do DW (só leitura)
@contextmanager
def so_leitura(engine: Engine) -> Iterator[Connection]:
    with engine.connect() as c:
        c.execute(text("SET TRANSACTION READ ONLY"))
        yield c


def ler_tendencia(c: Connection, ref: date) -> pd.DataFrame:
    """A mesma consulta da etapa previsao da análise; recusa se as tendências não estiverem calculadas até `ref`."""
    tend_ref = c.execute(text("SELECT data_referencia FROM ctl.watermark WHERE fonte = 'analise.tendencias'")
                         ).scalar_one_or_none()
    if tend_ref is None or tend_ref < ref:
        raise SystemExit(f"As tendências do DW estão a {tend_ref}, antes de {ref}: corra primeiro a etapa tendencias.")
    t = pd.read_sql(text(SQL_TENDENCIA), c, params={"ref": ref})
    t["semana"] = pd.to_datetime(t["semana"])
    return t


def executar(ref: date, pasta: Path = PASTA_SAIDA) -> tuple[pd.DataFrame, pd.DataFrame]:
    engine = criar_engine(carregar_config().dw)
    try:
        with so_leitura(engine) as c:
            tend = ler_tendencia(c, ref)
    finally:
        engine.dispose()
    met = comparar(tend)
    leitura = leitura_h3(met)
    for caminho in gravar(met, leitura, pasta):
        print(f"gravado: {caminho}")
    return met, leitura


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Previsão por atributo nas origens do 2.º semestre de 2018 (E24; "
                                                 "experiência isolada, só depois do pré-registo).")
    parser.add_argument("--data-referencia", type=date.fromisoformat, default=DATA_REFERENCIA_PADRAO)
    parser.add_argument("--saida", type=Path, default=PASTA_SAIDA, help="pasta dos CSV (por omissão, a do Anexo G)")
    args = parser.parse_args(argv)
    met, leitura = executar(args.data_referencia, args.saida)
    print(f"H3: {leitura.iloc[0]['resultado']} — {leitura.iloc[0]['detalhe']}")
    print(f"({len(met)} linhas de métricas; período {ROTULO})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
