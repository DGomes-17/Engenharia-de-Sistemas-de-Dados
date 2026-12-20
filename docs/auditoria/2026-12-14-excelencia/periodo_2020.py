"""Programa de excelência (14/12/2026) — script SÓ DE LEITURA: o que os dados têm depois de 2019.

Fonte das frases qualitativas do cap. 9 sobre 2020 (tab-9-1, tab-9-3 e o parágrafo do I72):
  1. talões por mês, de 2019-11 a 2021-06, lidos do CSV original (o DW principal acaba em 2020-02-24, I58):
     colapsam a partir de março de 2020;
  2. média mensal dos pares ativos no DW principal (soma por semana no tipo «categoria», em que cada par
     conta uma vez), de 2018-11 a 2020-02: em janeiro e fevereiro de 2020 ficam abaixo dos mesmos meses
     de 2019, sobretudo em fevereiro, porque não há lançamentos depois de dezembro de 2019.
Não escreve em nenhum ficheiro nem em nenhuma base. O relatório não cita estes números, só o sentido.

Uso (a partir da raiz, com o ambiente virtual ativo e o DW a correr):
    python docs/auditoria/2026-12-14-excelencia/periodo_2020.py
"""
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))

import pandas as pd  # noqa: E402
from sqlalchemy import text  # noqa: E402

from src.config import carregar_config  # noqa: E402
from src.utils.bd import criar_engine  # noqa: E402

cfg = carregar_config()
taloes = pd.read_csv(cfg.caminho_fonte("customer_data.csv"), usecols=["data", "qty"], parse_dates=["data"])
por_mes = taloes.groupby(taloes["data"].dt.to_period("M")).agg(linhas=("qty", "size"), unidades=("qty", "sum"))
por_mes = por_mes.reindex(pd.period_range("2019-11", "2021-06", freq="M"), fill_value=0)
print("Talões por mês (CSV original):")
print(por_mes.to_string())

with criar_engine(cfg.dw).connect() as c:
    pares = pd.read_sql(text("""
        SELECT date_trunc('month', d.data)::date AS mes, round(avg(s.pares)) AS pares_ativos_medios
        FROM (SELECT t.data_key, sum(t.pares_ativos) AS pares
              FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key)
              WHERE a.tipo = 'categoria' GROUP BY t.data_key) s
        JOIN dw.dim_data d USING (data_key)
        WHERE d.data >= DATE '2018-11-01'
        GROUP BY 1 ORDER BY 1"""), c)
print("\nPares ativos, média mensal (DW principal):")
print(pares.to_string(index=False))
