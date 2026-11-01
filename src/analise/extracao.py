"""Leitura, a partir do DW, dos dados de entrada das análises da Fase 5 (só leitura, à data de referência).

Todas as consultas aplicam a regra de disponibilidade: talões com data_hora < ref; semanas (reposições,
Google Trends) com semana + 7 <= ref. Só talões de clientes fidelizados sem clientes anómalos; o relatório
de vendas não é lido.
"""
from __future__ import annotations

from datetime import date

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection


def _ler(c: Connection, sql: str, ref: date, datas: tuple[str, ...]) -> pd.DataFrame:
    df = pd.read_sql(text(sql), c, params={"ref": ref})
    for col in datas:
        df[col] = pd.to_datetime(df[col])
    return df


def produtos(c: Connection, ref: date) -> pd.DataFrame:
    return _ler(c, """
        SELECT p.produto_key, p.categoria_key, p.cor_key, p.tecido_key, r.primeira_reposicao, cp.primeira_compra
        FROM dw.dim_produto p
        LEFT JOIN (SELECT f.produto_key, min(d.data) AS primeira_reposicao
                   FROM dw.fact_reposicao f JOIN dw.dim_data d USING (data_key)
                   WHERE d.data + 7 <= :ref GROUP BY 1) r USING (produto_key)
        LEFT JOIN (SELECT produto_key, min(data_hora) AS primeira_compra
                   FROM dw.fact_compra WHERE data_hora < :ref GROUP BY 1) cp USING (produto_key)
        WHERE p.produto_key > 0""", ref, ("primeira_reposicao", "primeira_compra"))


def reposicoes(c: Connection, ref: date) -> pd.DataFrame:
    return _ler(c, """
        SELECT f.produto_key, f.loja_key, d.data AS semana, f.unidades_repostas AS unidades
        FROM dw.fact_reposicao f JOIN dw.dim_data d USING (data_key)
        WHERE d.data + 7 <= :ref""", ref, ("semana",))


def compras_diarias(c: Connection, ref: date) -> pd.DataFrame:
    return _ler(c, """
        SELECT f.produto_key, f.loja_key, d.data AS dia, sum(f.unidades_fidelizadas)::integer AS unidades
        FROM dw.fact_compra f JOIN dw.dim_data d USING (data_key)
        WHERE NOT f.cliente_anomalo AND f.data_hora < :ref
        GROUP BY 1, 2, 3""", ref, ("dia",))


def google_trends(c: Connection, ref: date) -> pd.DataFrame:
    return _ler(c, """
        SELECT f.atributo_key, d.data AS semana, f.indice_interesse
        FROM dw.fact_interesse_pesquisa f JOIN dw.dim_data d USING (data_key)
        WHERE d.data + 7 <= :ref""", ref, ("semana",))
