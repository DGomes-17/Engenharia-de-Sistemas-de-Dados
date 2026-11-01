"""Painel par x semana (camada ml) e agregados por atributo — Fase 5.

Definição de par ativo (C2, definição B da análise exploratória): o par produto x loja está ativo
durante `semanas` semanas a partir da segunda-feira que fica `desfasamento` dias depois da segunda-feira
da 1.ª reposição (base: 7 dias, 12 semanas). O painel tem ZEROS (semanas ativas sem venda).

Regras anti-fuga (C1), à data de referência `ref`:
  * só entram semanas já terminadas: semana + 7 <= ref;
  * a 1.ª reposição de um par só é conhecida quando a sua semana terminou (é sempre anterior às semanas
    ativas, que começam depois dela);
  * unidades = talões de clientes fidelizados, sem clientes anómalos (dw.fact_compra). O relatório de
    vendas (fact_relatorio_vendas) não é usado.

O painel é construído em SQL dentro do DW (milhões de linhas); os agregados por atributo são pequenos e
seguem para pandas (indicadores.py).
"""
from __future__ import annotations

from datetime import date

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection

DESFASAMENTO_BASE, SEMANAS_BASE = 7, 12
MIN_PARES = 30          # cobertura mínima para calcular a intensidade de um atributo numa semana

# Pares ativos x semana, com as unidades dos talões (parametrizado para a análise de sensibilidade)
_SQL_PAINEL = """
WITH pares AS (
    SELECT f.produto_key, f.loja_key, min(d.data) AS primeira_reposicao
    FROM dw.fact_reposicao f JOIN dw.dim_data d USING (data_key)
    WHERE d.data + 7 <= :ref
    GROUP BY f.produto_key, f.loja_key
),
semanas AS (
    SELECT p.produto_key, p.loja_key, k::smallint AS semana_ciclo,
           (p.primeira_reposicao + :desf + 7 * k) AS semana
    FROM pares p CROSS JOIN generate_series(0, :semanas - 1) AS k
),
vendas AS (
    SELECT c.produto_key, c.loja_key, d.inicio_semana AS semana, sum(c.unidades_fidelizadas) AS unidades
    FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key)
    WHERE NOT c.cliente_anomalo AND c.data_hora < :ref
    GROUP BY 1, 2, 3
)
SELECT s.produto_key, s.loja_key, dd.data_key, s.semana, s.semana_ciclo,
       coalesce(v.unidades, 0)::integer AS unidades_fidelizadas
FROM semanas s
JOIN dw.dim_data dd ON dd.data = s.semana
LEFT JOIN vendas v ON v.produto_key = s.produto_key AND v.loja_key = s.loja_key AND v.semana = s.semana
WHERE s.semana + 7 <= :ref
"""


def construir_painel(c: Connection, ref: date) -> int:
    """(Re)constrói ml.painel_par_semana na definição base. Devolve o nº de linhas."""
    c.execute(text("TRUNCATE ml.painel_par_semana"))
    return c.execute(text(f"""
        INSERT INTO ml.painel_par_semana (produto_key, loja_key, data_key, semana_ciclo, unidades_fidelizadas)
        SELECT produto_key, loja_key, data_key, semana_ciclo, unidades_fidelizadas FROM ({_SQL_PAINEL}) p"""),
        {"ref": ref, "desf": DESFASAMENTO_BASE, "semanas": SEMANAS_BASE}).rowcount


_SQL_POR_ATRIBUTO = """
SELECT a.atributo_key, a.tipo, a.valor AS termo, p.semana, count(*) AS pares_ativos,
       sum(p.unidades_fidelizadas) AS unidades
FROM ({fonte}) p
JOIN dw.dim_produto pr USING (produto_key)
JOIN dw.dim_atributo a ON a.atributo_key IN (pr.categoria_key, pr.cor_key, pr.tecido_key)
WHERE a.atributo_key > 0
GROUP BY 1, 2, 3, 4
"""


def semanal_por_atributo(c: Connection, ref: date, desfasamento: int | None = None,
                         semanas: int | None = None) -> pd.DataFrame:
    """Pares ativos e unidades por atributo x semana.

    Sem parâmetros lê o painel materializado (definição base); com parâmetros calcula a definição pedida
    diretamente (análise de sensibilidade), sem a materializar.
    """
    if desfasamento is None and semanas is None:
        fonte = ("SELECT pp.produto_key, d.data AS semana, pp.unidades_fidelizadas FROM ml.painel_par_semana pp "
                 "JOIN dw.dim_data d USING (data_key) WHERE d.data + 7 <= :ref")
        params = {"ref": ref}
    else:
        fonte = _SQL_PAINEL
        params = {"ref": ref, "desf": DESFASAMENTO_BASE if desfasamento is None else desfasamento,
                  "semanas": SEMANAS_BASE if semanas is None else semanas}
    df = pd.read_sql(text(_SQL_POR_ATRIBUTO.format(fonte=fonte)), c, params=params)
    df["semana"] = pd.to_datetime(df["semana"])
    return df


def diario_por_atributo(c: Connection, ref: date) -> pd.DataFrame:
    """Unidades dos talões por atributo x dia (todos os pares; sem clientes anómalos; antes de ref)."""
    df = pd.read_sql(text("""
        SELECT a.atributo_key, d.data AS dia, sum(f.unidades_fidelizadas) AS unidades
        FROM dw.fact_compra f JOIN dw.dim_data d USING (data_key)
        JOIN dw.dim_produto pr USING (produto_key)
        JOIN dw.dim_atributo a ON a.atributo_key IN (pr.categoria_key, pr.cor_key, pr.tecido_key)
        WHERE a.atributo_key > 0 AND NOT f.cliente_anomalo AND f.data_hora < :ref
        GROUP BY 1, 2"""), c, params={"ref": ref})
    df["dia"] = pd.to_datetime(df["dia"])
    return df


def unidades_totais(c: Connection, ref: date) -> int:
    """Total de unidades dos talões (sem clientes anómalos) antes de ref — denominador da cobertura."""
    return int(c.execute(text("SELECT coalesce(sum(unidades_fidelizadas), 0) FROM dw.fact_compra "
                              "WHERE NOT cliente_anomalo AND data_hora < :ref"), {"ref": ref}).scalar_one())


# ====================================================================== sensibilidade (C2)
DESFASAMENTOS, SEMANAS_ATIVAS = (0, 7, 14), (8, 12, 16)


def sensibilidade(c: Connection, ref: date, limite: date | None = None) -> pd.DataFrame:
    """Compara definições de par ativo (desfasamento 0/7/14 dias x 8/12/16 semanas) com a base (7, 12).

    Medidas: cobertura (unidades dos talões dentro das janelas / total), nº de células atributo x semana com
    >= 30 pares, correlação do log da intensidade com a base (células comuns) e MAE do sazonal ingénuo a
    1 semana em 2019 (categorias). `limite` (por omissão ref) corta as semanas analisadas.
    """
    import numpy as np
    limite = limite or ref
    c.execute(text("""CREATE TEMP TABLE tmp_pares ON COMMIT DROP AS
        SELECT f.produto_key, f.loja_key, min(d.data) AS primeira_reposicao
        FROM dw.fact_reposicao f JOIN dw.dim_data d USING (data_key) WHERE d.data + 7 <= :ref GROUP BY 1, 2"""),
              {"ref": ref})
    c.execute(text("""CREATE TEMP TABLE tmp_vendas ON COMMIT DROP AS
        SELECT c.produto_key, c.loja_key, d.inicio_semana AS semana, sum(c.unidades_fidelizadas) AS unidades
        FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key)
        WHERE NOT c.cliente_anomalo AND c.data_hora < :lim GROUP BY 1, 2, 3"""), {"lim": limite})
    c.execute(text("CREATE INDEX ON tmp_vendas (produto_key, loja_key, semana)"))
    total = float(c.execute(text("SELECT sum(unidades) FROM tmp_vendas")).scalar_one())
    atributos = pd.read_sql(text("""SELECT p.produto_key, a.atributo_key, a.tipo FROM dw.dim_produto p
        JOIN dw.dim_atributo a ON a.atributo_key IN (p.categoria_key, p.cor_key, p.tecido_key)
        WHERE a.atributo_key > 0"""), c)
    series, linhas = {}, []
    for desf in DESFASAMENTOS:
        for sem in SEMANAS_ATIVAS:
            df = pd.read_sql(text("""
                SELECT s.produto_key, s.semana, count(*) AS pares, sum(coalesce(v.unidades, 0)) AS unidades
                FROM (SELECT p.produto_key, p.loja_key, p.primeira_reposicao + :desf + 7 * k AS semana
                      FROM tmp_pares p CROSS JOIN generate_series(0, :sem - 1) k) s
                LEFT JOIN tmp_vendas v ON v.produto_key = s.produto_key AND v.loja_key = s.loja_key AND v.semana = s.semana
                WHERE s.semana + 7 <= :lim
                GROUP BY 1, 2"""), c, params={"desf": desf, "sem": sem, "lim": limite})
            cobertura = float(df["unidades"].sum()) / total if total else np.nan
            a = df.merge(atributos, on="produto_key").groupby(["atributo_key", "tipo", "semana"])[["pares", "unidades"]].sum()
            a = a[a["pares"] >= MIN_PARES]
            y = np.log(a["unidades"] / a["pares"] + 0.05).rename("y")
            series[(desf, sem)] = y
            linhas.append({"desfasamento_dias": desf, "semanas_ativas": sem, "cobertura_unidades": cobertura,
                           "celulas_cobertas": int(len(y))})
    base = series[(DESFASAMENTO_BASE, SEMANAS_BASE)]
    for linha in linhas:
        y = series[(linha["desfasamento_dias"], linha["semanas_ativas"])]
        comum = y.index.intersection(base.index)
        linha["correlacao_com_base"] = float(np.corrcoef(y.loc[comum], base.loc[comum])[0, 1]) if len(comum) > 2 else None
        cat = y.xs("categoria", level="tipo").reset_index()
        cat["semana"] = pd.to_datetime(cat["semana"])
        ant = cat.assign(semana=cat["semana"] + pd.Timedelta(weeks=52))
        m = cat.merge(ant, on=["atributo_key", "semana"], suffixes=("", "_ant"))
        m = m[m["semana"].dt.year == 2019]
        linha["mae_sazonal_2019"] = float((m["y"] - m["y_ant"]).abs().mean()) if len(m) else None
    return pd.DataFrame(linhas)
