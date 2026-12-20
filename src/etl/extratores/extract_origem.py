"""Extração da base de origem `visuelle_origem` (só leitura).

Fase 2: dados mestre para as dimensões. Fase 3: incrementos das fontes internas por janela
temporal (entre o watermark e a data de referência), lidos com COPY. Todas as leituras correm numa transação
só de leitura (SET TRANSACTION READ ONLY). As compras dos clientes da lista de supressão (RC8; `src.utils.supressao`)
não são extraídas, nem contam para os marcos dos produtos.

Regra de disponibilidade temporal (decisão D6/C1), usada aqui para os marcos dos produtos:
  * talões:     data_hora < data_referencia
  * reposições: semana_inicio + 7 dias <= data_referencia  (a semana já terminou)
"""
from __future__ import annotations

import io
from datetime import date, datetime

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine


def _ler(origem: Engine, sql: str, params: dict | None = None) -> pd.DataFrame:
    """SELECT numa transação só de leitura (RO3; achado ETL-03): a origem nunca é alterada pelo ETL."""
    with origem.connect() as c:
        c.exec_driver_sql("SET TRANSACTION READ ONLY")
        return pd.read_sql(text(sql), c, params=params)


def extrair_produtos(origem: Engine) -> pd.DataFrame:
    """Catálogo de produtos (dados mestre: conhecidos antes do lançamento). Sem caminho_imagem (D9)."""
    return _ler(origem, "SELECT produto_id, estacao, categoria, cor, tecido, atributos_conhecidos "
                        "FROM origem.produto ORDER BY produto_id")


def extrair_lojas(origem: Engine) -> pd.DataFrame:
    return _ler(origem, "SELECT loja_id FROM origem.loja ORDER BY loja_id")


def extrair_marcos_produto(origem: Engine, data_referencia: date,
                           excluir_clientes: frozenset[int] = frozenset()) -> pd.DataFrame:
    """Data do PRIMEIRO evento de cada produto já conhecida na data de referência.

    Só usa eventos anteriores à data de referência: um produto cuja primeira reposição ou
    compra ainda não aconteceu fica com NULL (não há informação futura nas dimensões).
    """
    sem_suprimidos = " AND NOT (cliente_id = ANY(:excluir))" if excluir_clientes else ""
    sql = f"""
        SELECT p.produto_id, r.primeira_reposicao, c.primeira_compra
        FROM origem.produto p
        LEFT JOIN (SELECT produto_id, min(semana_inicio) AS primeira_reposicao
                   FROM origem.reposicao
                   WHERE semana_inicio + 7 <= :ref
                   GROUP BY produto_id) r USING (produto_id)
        LEFT JOIN (SELECT produto_id, min(data_hora) AS primeira_compra
                   FROM origem.compra_cliente
                   WHERE data_hora < :ref{sem_suprimidos}
                   GROUP BY produto_id) c USING (produto_id)
        ORDER BY p.produto_id"""
    params = {"ref": data_referencia} | ({"excluir": sorted(excluir_clientes)} if excluir_clientes else {})
    df = _ler(origem, sql, params)
    df["primeira_reposicao"] = pd.to_datetime(df["primeira_reposicao"])
    df["primeira_compra"] = pd.to_datetime(df["primeira_compra"])
    return df


# ====================================================================== Fase 3: incrementos
# Disponibilidade (D6/C1) e janela incremental (watermark = maior data de negócio já carregada):
#   talões:      data_hora < ref               e  data_hora > watermark
#   semanais:    semana_inicio + 7 dias <= ref  e  semana_inicio > watermark
# Todas as linhas com data de negócio <= watermark já estavam disponíveis na carga anterior
# (a data de referência nunca recua), por isso a janela não perde nem repete linhas.

def _copiar_para_dataframe(origem: Engine, sql: str, params: dict, datas: list[str],
                           reais: tuple[str, ...] = ()) -> pd.DataFrame:
    """Executa um SELECT na origem com COPY ... TO STDOUT (rápido para milhões de linhas).

    As colunas `reais` (double precision) são lidas como texto e convertidas com o conversor do
    Python/numpy, que é exato (ida e volta), em vez do conversor rápido do leitor de CSV, que pode
    diferir na última casa decimal e cujo modo exato (`float_precision`) foi descontinuado.
    """
    ligacao = origem.raw_connection()
    try:
        cur = ligacao.cursor()
        cur.execute("SET TRANSACTION READ ONLY")
        consulta = cur.mogrify(sql, params).decode()
        buf = io.StringIO()
        cur.copy_expert(f"COPY ({consulta}) TO STDOUT WITH (FORMAT csv, HEADER true)", buf)
        ligacao.rollback()       # só leitura: nada a confirmar
    finally:
        ligacao.close()
    buf.seek(0)
    df = pd.read_csv(buf, parse_dates=datas, dtype={c: object for c in reais})
    for coluna in reais:
        df[coluna] = df[coluna].astype("float64")
    for coluna in datas:                 # um incremento vazio não traz tipos: garantir datas
        df[coluna] = pd.to_datetime(df[coluna])
    return df


def _janela(coluna: str, semanal: bool) -> str:
    disponivel = f"{coluna} + 7 <= %(ref)s" if semanal else f"{coluna} < %(ref)s"
    return f"{disponivel} AND (%(wm)s::timestamp IS NULL OR {coluna} > %(wm)s::timestamp)"


def extrair_compras(origem: Engine, ref: date, watermark: datetime | None,
                    excluir: frozenset[int] = frozenset()) -> pd.DataFrame:
    sem_suprimidos = " AND NOT (cliente_id = ANY(%(excluir)s))" if excluir else ""
    sql = ("SELECT linha_id, cliente_id, loja_id, produto_id, data_hora, quantidade FROM origem.compra_cliente "
           f"WHERE {_janela('data_hora', semanal=False)}{sem_suprimidos} ORDER BY linha_id")
    params = {"ref": ref, "wm": watermark} | ({"excluir": sorted(excluir)} if excluir else {})
    return _copiar_para_dataframe(origem, sql, params, ["data_hora"])


def extrair_reposicoes(origem: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    sql = ("SELECT reposicao_id, produto_id, loja_id, ano_iso, semana_iso, semana_inicio, quantidade "
           f"FROM origem.reposicao WHERE {_janela('semana_inicio', semanal=True)} ORDER BY reposicao_id")
    return _copiar_para_dataframe(origem, sql, {"ref": ref, "wm": watermark}, ["semana_inicio"])


def extrair_relatorio(origem: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    sql = ("SELECT produto_id, loja_id, semana_ciclo, semana_inicio, unidades FROM origem.venda_semanal_relatorio "
           f"WHERE {_janela('semana_inicio', semanal=True)} ORDER BY produto_id, loja_id, semana_ciclo")
    return _copiar_para_dataframe(origem, sql, {"ref": ref, "wm": watermark}, ["semana_inicio"])


def extrair_descontos(origem: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    sql = ("SELECT produto_id, loja_id, semana_ciclo, semana_inicio, desconto FROM origem.desconto_semanal "
           f"WHERE {_janela('semana_inicio', semanal=True)} ORDER BY produto_id, loja_id, semana_ciclo")
    return _copiar_para_dataframe(origem, sql, {"ref": ref, "wm": watermark}, ["semana_inicio"], ("desconto",))


def extrair_precos_pares(origem: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    """Preço normalizado dos pares com semanas do relatório na janela (só descritivo; sem release_date)."""
    sql = ("SELECT l.produto_id, l.loja_id, l.preco_normalizado FROM origem.lancamento_produto_loja l "
           "WHERE EXISTS (SELECT 1 FROM origem.venda_semanal_relatorio v "
           "              WHERE v.produto_id = l.produto_id AND v.loja_id = l.loja_id AND "
           f"             {_janela('v.semana_inicio', semanal=True)}) "
           "ORDER BY l.produto_id, l.loja_id")
    return _copiar_para_dataframe(origem, sql, {"ref": ref, "wm": watermark}, [], ("preco_normalizado",))
