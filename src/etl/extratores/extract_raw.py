"""Extração a partir da camada raw de um DW, para reprocessar sem voltar à origem nem ao MongoDB (E50).

Cada função devolve o mesmo que o extrator que substitui (mesmas colunas, tipos e ordem), com a mesma janela
]watermark, referência[ e a mesma regra de disponibilidade (D6/C1). Por isso liga-se ao código de carga do ETL
(`carregar_fonte`, `etapa_dimensoes`) sem mudar nada a jusante:
  * incrementos (talões, reposições, relatório, descontos, Google Trends, reviews): uma chave extraída mais de uma
    vez, como as reviews na recarga de 2026-12-10, conta pela última cópia (maior execucao_id). A raw não regista
    ausências: uma chave que uma extração posterior já não trouxe continua a contar, e a comparação com o DW mostra-o;
  * dados versionados (produtos, lojas, marcos, preços dos pares, produtos da Amazon): a última versão de cada chave;
  * lista de supressão (RC8): os talões dos clientes da lista ficam de fora, como na extração da origem, para que um
    titular eliminado não volte num reprocessamento. Os marcos dos produtos são os guardados na raw, calculados com a
    lista que existia à data de cada extração.
Todas as leituras correm numa transação só de leitura: o DW de onde se lê a raw nunca é alterado.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Callable

import pandas as pd
from sqlalchemy.engine import Engine

from src.etl.extratores.extract_origem import _copiar_para_dataframe, _janela, _ler
from src.etl.extratores.extract_reviews import COLUNAS_PRODUTOS, COLUNAS_REVIEWS
from src.utils.supressao import ListaSupressao

Extrator = Callable[[Engine, date, datetime | None], pd.DataFrame]


def _ultima(chave: str, colunas: str, tabela: str, condicao: str = "true") -> str:
    """A última cópia (ou versão) de cada chave: a de maior execucao_id."""
    return f"SELECT DISTINCT ON ({chave}) {colunas} FROM {tabela} WHERE {condicao} ORDER BY {chave}, execucao_id DESC"


# ====================================================================== fontes internas (extract_origem)
def extrair_compras(raw: Engine, ref: date, watermark: datetime | None,
                    excluir: frozenset[int] = frozenset()) -> pd.DataFrame:
    sem_suprimidos = " AND NOT (cliente_id = ANY(%(excluir)s))" if excluir else ""
    sql = _ultima("linha_id", "linha_id, cliente_id, loja_id, produto_id, data_hora, quantidade",
                  "raw.compra_cliente", _janela("data_hora", semanal=False) + sem_suprimidos)
    params = {"ref": ref, "wm": watermark} | ({"excluir": sorted(excluir)} if excluir else {})
    return _copiar_para_dataframe(raw, sql, params, ["data_hora"])


def extrair_reposicoes(raw: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    sql = _ultima("reposicao_id", "reposicao_id, produto_id, loja_id, ano_iso, semana_iso, semana_inicio, quantidade",
                  "raw.reposicao", _janela("semana_inicio", semanal=True))
    return _copiar_para_dataframe(raw, sql, {"ref": ref, "wm": watermark}, ["semana_inicio"])


def extrair_relatorio(raw: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    sql = _ultima("produto_id, loja_id, semana_ciclo", "produto_id, loja_id, semana_ciclo, semana_inicio, unidades",
                  "raw.venda_semanal_relatorio", _janela("semana_inicio", semanal=True))
    return _copiar_para_dataframe(raw, sql, {"ref": ref, "wm": watermark}, ["semana_inicio"])


def extrair_descontos(raw: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    sql = _ultima("produto_id, loja_id, semana_ciclo", "produto_id, loja_id, semana_ciclo, semana_inicio, desconto",
                  "raw.desconto_semanal", _janela("semana_inicio", semanal=True))
    return _copiar_para_dataframe(raw, sql, {"ref": ref, "wm": watermark}, ["semana_inicio"], ("desconto",))


def extrair_precos_pares(raw: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    """Preço dos pares com semanas do relatório na janela (a raw só guarda o preço quando é novo ou muda)."""
    com_semanas = ("EXISTS (SELECT 1 FROM raw.venda_semanal_relatorio v "
                   "WHERE v.produto_id = l.produto_id AND v.loja_id = l.loja_id AND "
                   f"{_janela('v.semana_inicio', semanal=True)})")
    sql = (f"SELECT DISTINCT ON (l.produto_id, l.loja_id) l.produto_id, l.loja_id, l.preco_normalizado "
           f"FROM raw.lancamento_produto_loja l WHERE {com_semanas} "
           "ORDER BY l.produto_id, l.loja_id, l.execucao_id DESC")
    return _copiar_para_dataframe(raw, sql, {"ref": ref, "wm": watermark}, [], ("preco_normalizado",))


# Os nomes são os dos DataFrames de cada FonteInterna (main_etl.FONTES_INTERNAS: raw e raw_versionado)
EXTRATORES_POR_FONTE: dict[str, dict[str, Extrator]] = {
    "origem.compra_cliente": {"compras": extrair_compras},
    "origem.reposicao": {"reposicoes": extrair_reposicoes},
    "origem.venda_semanal_relatorio": {"vendas": extrair_relatorio, "descontos": extrair_descontos,
                                       "precos": extrair_precos_pares},
}


def extrator(fonte: str) -> Callable[[Engine, date, datetime | None, ListaSupressao], dict[str, pd.DataFrame]]:
    """O `extrair` de uma FonteInterna, a ler da raw do DW cujo engine recebe (no lugar do da origem).

    Tem o mesmo contrato que o extrator da origem que substitui (main_etl.FonteInterna.extrair), incluindo a lista de
    supressão, que se aplica aos talões (os únicos com cliente_id)."""
    funcoes = EXTRATORES_POR_FONTE[fonte]

    def extrair(raw: Engine, ref: date, watermark: datetime | None, lista: ListaSupressao) -> dict[str, pd.DataFrame]:
        return {nome: f(raw, ref, watermark, lista.clientes) if f is extrair_compras else f(raw, ref, watermark)
                for nome, f in funcoes.items()}
    return extrair


def extrair_mestre(raw: Engine, ref: date) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Produtos, lojas e marcos dos produtos, como os extratores da origem da etapa dimensoes.

    `ref` não filtra os marcos: a última versão guardada é a da última execução das dimensões, que a regra da ETL-07
    põe à mesma data de referência dos factos internos (a que o reprocessamento usa)."""
    produtos = _ler(raw, _ultima("produto_id", "produto_id, estacao, categoria, cor, tecido, atributos_conhecidos",
                                 "raw.produto"))
    lojas = _ler(raw, _ultima("loja_id", "loja_id", "raw.loja"))
    marcos = _ler(raw, _ultima("produto_id", "produto_id, primeira_reposicao, primeira_compra", "raw.produto_marco"))
    marcos["primeira_reposicao"] = pd.to_datetime(marcos["primeira_reposicao"])
    marcos["primeira_compra"] = pd.to_datetime(marcos["primeira_compra"])
    return produtos, lojas, marcos


# ====================================================================== Google Trends (extract_gtrends.janela)
def extrair_interesse(raw: Engine, ref: date, watermark: datetime | None) -> pd.DataFrame:
    """semana, termo e valor (como no CSV, −1 incluído) das semanas terminadas e posteriores ao watermark."""
    sql = _ultima("semana, termo", "semana, termo, valor", "raw.gtrends_interesse", _janela("semana", semanal=True))
    df = _copiar_para_dataframe(raw, sql, {"ref": ref, "wm": watermark}, ["semana"], ("valor",))
    # a ordem do ficheiro é a do pandas, que pode não coincidir com a ordenação do texto no PostgreSQL
    return df.sort_values(["semana", "termo"], kind="stable", ignore_index=True)


# ====================================================================== reviews da Amazon (extract_reviews)
_JANELA_REVIEWS = ("{t}.data_hora < :fim AND (CAST(:inicio AS timestamp) IS NULL OR {t}.data_hora >= :inicio) "
                   "AND (CAST(:ate AS bigint) IS NULL OR {t}.execucao_id <= :ate)")


def reviews_da_raw(df: pd.DataFrame) -> pd.DataFrame:
    """Linhas de raw.reviews_amazon na forma de extract_reviews.extrair_reviews (o inverso de reviews_para_raw)."""
    if df.empty:
        return pd.DataFrame(columns=COLUNAS_REVIEWS)
    out = df.assign(timestamp=(pd.to_datetime(df["data_hora"]) - pd.Timestamp(0)) // pd.Timedelta(milliseconds=1),
                    ocorrencias=df["ocorrencias"].astype("int64"))
    return out[COLUNAS_REVIEWS].sort_values("review_id", ignore_index=True)


def produtos_da_raw(df: pd.DataFrame) -> pd.DataFrame:
    """Linhas de raw.produtos_amazon na forma de extract_reviews.extrair_produtos (o jsonb já chega convertido)."""
    if df.empty:
        return pd.DataFrame(columns=COLUNAS_PRODUTOS)
    out = df[COLUNAS_PRODUTOS].assign(tem_metadados=df["tem_metadados"].astype(bool))
    return out.sort_values("parent_asin", ignore_index=True)


def extrair_reviews(raw: Engine, inicio: date | None, fim: date, ate_execucao: int | None = None) -> pd.DataFrame:
    """Reviews de [início, fim), como as devolve o MongoDB. `ate_execucao` lê só as extrações até essa execução."""
    sql = _ultima("review_id", "review_id, parent_asin, data_hora, nota, compra_verificada, ocorrencias",
                  "raw.reviews_amazon r", _JANELA_REVIEWS.format(t="r"))
    return reviews_da_raw(_ler(raw, sql, {"inicio": inicio, "fim": fim, "ate": ate_execucao}))


def extrair_produtos_amazon(raw: Engine, inicio: date | None, fim: date,
                            ate_execucao: int | None = None) -> pd.DataFrame:
    """Produtos das reviews de [início, fim), na última versão guardada até `ate_execucao`.

    raw.produtos_amazon guarda uma linha por conteúdo distinto, com o execucao_id da primeira extração desse conteúdo
    (ON CONFLICT DO NOTHING): um produto que mudasse e voltasse depois a um conteúdo anterior seria lido com o
    conteúdo intermédio, e a comparação com o DW mostraria a diferença."""
    das_reviews = f"SELECT r.parent_asin FROM raw.reviews_amazon r WHERE {_JANELA_REVIEWS.format(t='r')}"
    sql = _ultima("parent_asin", "parent_asin, tem_metadados, titulo, categorias, caracteristicas, detalhes",
                  "raw.produtos_amazon p",
                  f"p.parent_asin IN ({das_reviews}) AND (CAST(:ate AS bigint) IS NULL OR p.execucao_id <= :ate)")
    return produtos_da_raw(_ler(raw, sql, {"inicio": inicio, "fim": fim, "ate": ate_execucao}))
