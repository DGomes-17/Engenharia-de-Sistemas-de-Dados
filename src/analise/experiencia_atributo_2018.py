"""Experiência isolada (E24, pré-registo P-09 em docs/ideias.md): previsão por atributo nas origens do 2.º semestre
de 2018, avaliação retroativa.

A Fase 6 avaliou as origens de 2019, que também orientaram a escolha dos sinais. Aqui o protocolo repete-se com o
início do teste em 2018-07-02 e avaliam-se as 27 origens de 2018-07-02 a 2018-12-31: um período nunca usado como teste
nem na escolha dos sinais. Não é virgem (foi treino e padronização das previsões de 2019, e os seus valores são o
sazonal ingénuo dos alvos de 2019), por isso nunca se escreve «validação independente». Com este início, a seleção
dos termos e a padronização usam só as semanas anteriores (previsao.prever, parâmetro inicio_teste). Fica sem ETS,
que precisa de 104 semanas contíguas antes de cada origem. As previsões com origem depois de 2018-12-31 descartam-se
antes das métricas.

Métricas: uma só chamada a avaliacao.metricas, com as previsões de 2018 (o gerador aleatório do bootstrap é partilhado
pelos grupos, e juntá-las às da execução oficial mudaria os IC publicados). Com 27 origens há 7 blocos de 28 dias, por
isso o IC é aproximado (coluna n_blocos).

Hipótese H3: no 2.º semestre de 2018, a 1 semana, o A_MOMENTUM tem ganho de MAE face ao A_B0_PURO, nas mesmas linhas,
com o IC de 95% a excluir 0 em pelo menos 2 dos 3 tipos. Cada tipo fica «a favor com significância» (ganho > 0 e
ic95_inf > 0), «a favor sem significância» (ganho > 0 e ic95_inf <= 0 ou sem IC) ou «contra» (ganho <= 0). Leituras:
«confirmada» (pelo menos 2 tipos a favor com significância); «não confirmada com significância» (não confirmada, mas
pelo menos 2 tipos com ganho > 0); «refutada» (menos de 2 tipos com ganho > 0). Qualificador: num tipo a favor com
ganho face ao A_B0_CONST <= 0, parte do ganho pode vir de uma mudança de nível entre 2017 e 2018; o viés do B0 sai ao
lado. Os horizontes de 4 e 8 semanas, os outros modelos e as outras métricas são descritivos.

Só lê o DW, numa transação READ ONLY, e grava um CSV para o Anexo G. Não escreve em nenhuma base.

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
FAVOR_SIG, FAVOR, CONTRA, SEM = "a favor com significância", "a favor sem significância", "contra", "sem previsões"
DATA_REFERENCIA_PADRAO = date(2020, 2, 24)
PASTA_SAIDA = RAIZ_PROJETO / "docs" / "relatorio" / "anexos" / "repositorio"
FICHEIRO = "G_previsao_atributo_2018s2.csv"
CHAVE = ["tipo", "horizonte", "periodo", "modelo_codigo"]
COLUNAS_METRICAS = ["periodo", "tipo", "horizonte", "modelo_codigo", "n", "n_origens", "n_blocos", "mae", "mae_b0_puro",
                    "ganho_vs_b0_puro", "ganho_vs_b0_const", "ic95_inf", "ic95_sup", "mase", "wape", "vies", "smape",
                    "rmse"]
COLUNAS_LEITURA = ["tipo", "classe", "ganho_vs_b0_puro", "ic95_inf", "ic95_sup", "ganho_vs_b0_const",
                   "qualificador_nivel", "vies_b0_puro", "n", "n_origens", "n_blocos"]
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


def _classe(ganho: float, ic95_inf: float) -> str:
    if pd.isna(ganho):
        return SEM
    if ganho <= 0:
        return CONTRA
    return FAVOR_SIG if pd.notna(ic95_inf) and ic95_inf > 0 else FAVOR


def leitura_h3(met: pd.DataFrame) -> tuple[str, pd.DataFrame]:
    """Resultado da H3 e, por tipo, a classe, o qualificador de nível e o viés do B0 (regra de leitura da P-09)."""
    h = met[(met["horizonte"] == HORIZONTE_H3) & (met["periodo"] == ROTULO)]
    mom = h[h["modelo_codigo"] == MODELO].set_index("tipo").reindex(list(TIPOS))
    vies_b0 = h[h["modelo_codigo"] == REFERENCIA].set_index("tipo")["vies"].reindex(list(TIPOS))
    tab = mom[["ganho_vs_b0_puro", "ic95_inf", "ic95_sup", "ganho_vs_b0_const", "n", "n_origens", "n_blocos"]].copy()
    tab["classe"] = [_classe(g, i) for g, i in zip(tab["ganho_vs_b0_puro"], tab["ic95_inf"])]
    tab["qualificador_nivel"] = tab["classe"].isin([FAVOR_SIG, FAVOR]) & (tab["ganho_vs_b0_const"] <= 0)
    tab["vies_b0_puro"] = vies_b0
    tab = tab.rename_axis("tipo").reset_index()[COLUNAS_LEITURA]
    significativos = int((tab["classe"] == FAVOR_SIG).sum())
    a_favor = int(tab["classe"].isin([FAVOR_SIG, FAVOR]).sum())
    resultado = ("confirmada" if significativos >= 2
                 else "não confirmada com significância" if a_favor >= 2 else "refutada")
    return resultado, tab


def gravar(met: pd.DataFrame, pasta: Path = PASTA_SAIDA) -> Path:
    """O CSV do Anexo G, com precisão total e fins de linha LF."""
    caminho = pasta / FICHEIRO
    met.to_csv(caminho, index=False, lineterminator="\n")
    return caminho


# ====================================================================== leitura do DW (só leitura)
@contextmanager
def so_leitura(engine: Engine) -> Iterator[Connection]:
    with engine.connect() as c:
        c.execute(text("SET TRANSACTION READ ONLY"))
        yield c


def ler_tendencia(c: Connection, ref: date) -> pd.DataFrame:
    """A mesma consulta da etapa previsao da análise; recusa se as tendências não estiverem calculadas até `ref`."""
    minimo = (ULTIMO_ALVO + W).date()                  # a leitura só inclui as semanas terminadas antes de `ref`
    if ref < minimo:
        raise SystemExit(f"A data de referência {ref} deixa de fora a semana do último alvo ({ULTIMO_ALVO:%Y-%m-%d}): "
                         f"use uma data a partir de {minimo}.")
    tend_ref = c.execute(text("SELECT data_referencia FROM ctl.watermark WHERE fonte = 'analise.tendencias'")
                         ).scalar_one_or_none()
    if tend_ref is None or tend_ref < ref:
        raise SystemExit(f"As tendências do DW estão a {tend_ref}, antes de {ref}: corra primeiro a etapa tendencias.")
    t = pd.read_sql(text(SQL_TENDENCIA), c, params={"ref": ref})
    t["semana"] = pd.to_datetime(t["semana"])
    return t


def executar(ref: date, pasta: Path = PASTA_SAIDA) -> tuple[pd.DataFrame, str, pd.DataFrame]:
    engine = criar_engine(carregar_config().dw)
    try:
        with so_leitura(engine) as c:
            tend = ler_tendencia(c, ref)
    finally:
        engine.dispose()
    met = comparar(tend)
    resultado, tab = leitura_h3(met)
    print(f"gravado: {gravar(met, pasta)}")
    return met, resultado, tab


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Previsão por atributo nas origens do 2.º semestre de 2018 (E24, "
                                                 "P-09; experiência isolada, só depois do pré-registo).")
    parser.add_argument("--data-referencia", type=date.fromisoformat, default=DATA_REFERENCIA_PADRAO)
    parser.add_argument("--saida", type=Path, default=PASTA_SAIDA, help="pasta do CSV (por omissão, a do Anexo G)")
    args = parser.parse_args(argv)
    met, resultado, tab = executar(args.data_referencia, args.saida)
    print(f"\nH3 ({MODELO} face ao {REFERENCIA}, {HORIZONTE_H3} semana, período {ROTULO}): {resultado}")
    with pd.option_context("display.width", 200):
        print(tab.to_string(index=False))
    print(f"({len(met)} linhas de métricas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
