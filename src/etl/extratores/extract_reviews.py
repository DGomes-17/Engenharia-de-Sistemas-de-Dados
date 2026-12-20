"""Fase 9 — extração das reviews da Amazon a partir do MongoDB (ADR-0019).

O ETL lê com o utilizador só de leitura (`reviews_leitura`) e extrai por pipeline de agregação:
  * as reviews da janela [início, fim): só semanas já terminadas na data de referência e posteriores ao
    watermark (a mesma regra das fontes semanais, decisão I42);
  * os produtos dessas reviews: $group por parent_asin e $lookup na coleção `produtos`.
A projeção (só os campos usados) é o contrato entre o MongoDB e o DW. Antes de extrair, confirma que a
última carga do MongoDB veio dos ficheiros do manifesto (SHA-256). A janela é extraída por blocos de semanas
(`blocos`), para limitar a memória do processo. As reviews dos utilizadores da lista de supressão (RC8;
`src.utils.supressao`) ficam de fora das duas extrações.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

from src.reviews import FICHEIROS_REVIEWS, JANELA_INICIO, MANIFESTO_REVIEWS, ms
from src.utils.integridade import ler_manifesto

COLUNAS_REVIEWS = ["review_id", "parent_asin", "timestamp", "nota", "compra_verificada", "ocorrencias"]
COLUNAS_PRODUTOS = ["parent_asin", "tem_metadados", "titulo", "categorias", "caracteristicas", "detalhes"]


class CargaMongoInvalida(RuntimeError):
    """O MongoDB não tem uma carga concluída a partir dos ficheiros do manifesto."""


def ultima_carga(db, manifesto: Path = MANIFESTO_REVIEWS) -> dict:
    carga = db.cargas.find_one(sort=[("terminada_em", -1)])
    if carga is None:
        raise CargaMongoInvalida("o MongoDB ainda não tem reviews: corra python -m src.bootstrap.importar_reviews")
    esperado = {nome: sha for nome, (_, sha) in ler_manifesto(manifesto).items() if nome in FICHEIROS_REVIEWS}
    if carga.get("sha256") != esperado:
        raise CargaMongoInvalida("a última carga do MongoDB não veio dos ficheiros do manifesto (SHA-256 diferente)")
    return carga


def janela(ref: date, watermark: datetime | date | None) -> tuple[date | None, date]:
    """[início, fim) a extrair: fim = segunda-feira da semana de `ref` (só semanas terminadas);
    início = segunda-feira a seguir à semana do watermark (None na carga inicial)."""
    fim = ref - timedelta(days=ref.weekday())
    if watermark is None:
        return None, fim
    wm = watermark.date() if isinstance(watermark, datetime) else watermark
    return wm + timedelta(days=7), fim


SEMANAS_POR_BLOCO = 13          # ≈ um trimestre (medição da memória em docs/fase9_reviews.md)


def blocos(inicio: date | None, fim: date, semanas: int | None = None) -> list[tuple[date | None, date]]:
    """Divide [início, fim) em blocos de `semanas` semanas (por omissão SEMANAS_POR_BLOCO; o último pode ser mais
    curto). Os cortes são segundas-feiras: nenhuma semana fica repartida entre blocos, por isso o grão do facto não
    muda. Na carga inicial (sem início), os cortes contam-se a partir de JANELA_INICIO e o primeiro bloco fica sem
    limite inferior, como a janela."""
    passo = timedelta(weeks=semanas or SEMANAS_POR_BLOCO)
    cortes, corte = [], (inicio or JANELA_INICIO) + passo
    while corte < fim:
        cortes.append(corte)
        corte += passo
    limites = [inicio, *cortes, fim]
    return list(zip(limites[:-1], limites[1:]))


def _filtro(inicio: date | None, fim: date, excluir: frozenset[str] = frozenset()) -> dict:
    condicao = {"$lt": ms(fim)}
    if inicio is not None:
        condicao["$gte"] = ms(inicio)
    filtro = {"timestamp": condicao}
    if excluir:
        filtro["user_id"] = {"$nin": sorted(excluir)}
    return filtro


def extrair_reviews(db, inicio: date | None, fim: date, excluir: frozenset[str] = frozenset()) -> pd.DataFrame:
    pipeline = [{"$match": _filtro(inicio, fim, excluir)},
                {"$project": {"_id": 1, "parent_asin": 1, "timestamp": 1, "rating": 1, "verified_purchase": 1,
                              "_ocorrencias": 1}}]
    df = pd.DataFrame(list(db.reviews.aggregate(pipeline, allowDiskUse=True, batchSize=10_000)))
    if df.empty:
        return pd.DataFrame(columns=COLUNAS_REVIEWS)
    df = df.rename(columns={"_id": "review_id", "rating": "nota", "verified_purchase": "compra_verificada",
                            "_ocorrencias": "ocorrencias"})
    for coluna, omissao in (("ocorrencias", 1), ("compra_verificada", None), ("nota", None)):
        if coluna not in df:
            df[coluna] = omissao
    df["ocorrencias"] = df["ocorrencias"].fillna(1).astype("int64")
    return df[COLUNAS_REVIEWS].sort_values("review_id", ignore_index=True)


def extrair_produtos(db, inicio: date | None, fim: date, excluir: frozenset[str] = frozenset()) -> pd.DataFrame:
    pipeline = [{"$match": _filtro(inicio, fim, excluir)},
                {"$group": {"_id": "$parent_asin"}},
                {"$lookup": {"from": "produtos", "localField": "_id", "foreignField": "_id", "as": "p"}},
                {"$project": {"_id": 0, "parent_asin": "$_id", "tem_metadados": {"$gt": [{"$size": "$p"}, 0]},
                              "titulo": {"$first": "$p.title"}, "categorias": {"$first": "$p.categories"},
                              "caracteristicas": {"$first": "$p.features"}, "detalhes": {"$first": "$p.details"}}}]
    df = pd.DataFrame(list(db.reviews.aggregate(pipeline, allowDiskUse=True, batchSize=10_000)))
    if df.empty:
        return pd.DataFrame(columns=COLUNAS_PRODUTOS)
    for coluna in COLUNAS_PRODUTOS:
        if coluna not in df:
            df[coluna] = None
    return df[COLUNAS_PRODUTOS].sort_values("parent_asin", ignore_index=True)


def _json(valor) -> str | None:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return None
    return json.dumps(valor, ensure_ascii=False, sort_keys=True).replace("\\u0000", "")


def produtos_para_raw(produtos: pd.DataFrame, execucao_id: int) -> pd.DataFrame:
    """Linhas para raw.produtos_amazon: campos JSON como texto e o SHA-256 do conteúdo (identidade da linha)."""
    if produtos.empty:
        return pd.DataFrame(columns=["parent_asin", "conteudo_sha256", "execucao_id", "tem_metadados", "titulo",
                                     "categorias", "caracteristicas", "detalhes"])
    out = pd.DataFrame({"parent_asin": produtos["parent_asin"], "tem_metadados": produtos["tem_metadados"].astype(bool),
                        "titulo": produtos["titulo"].where(produtos["titulo"].notna(), None)})
    for coluna in ("categorias", "caracteristicas", "detalhes"):
        out[coluna] = [_json(v) for v in produtos[coluna]]
    conteudo = (out["titulo"].fillna("").astype(str) + "\x1f" + out["categorias"].fillna("") + "\x1f"
                + out["caracteristicas"].fillna("") + "\x1f" + out["detalhes"].fillna(""))
    out["conteudo_sha256"] = [hashlib.sha256(t.encode("utf-8")).hexdigest() for t in conteudo]
    out["execucao_id"] = execucao_id
    return out[["parent_asin", "conteudo_sha256", "execucao_id", "tem_metadados", "titulo", "categorias",
                "caracteristicas", "detalhes"]]


def reviews_para_raw(reviews: pd.DataFrame, execucao_id: int) -> pd.DataFrame:
    """Linhas para raw.reviews_amazon (data_hora em UTC, sem fuso)."""
    out = reviews[["review_id", "parent_asin", "nota", "compra_verificada", "ocorrencias"]].copy()
    out.insert(2, "data_hora", pd.to_datetime(reviews["timestamp"], unit="ms"))
    out.insert(0, "execucao_id", execucao_id)
    return out
