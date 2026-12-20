"""Fase 9 — transformação das reviews da Amazon (ADR-0019): filtro de vestuário, correspondência de atributos,
qualidade (Q11–Q13) e agregação ao grão atributo x semana.

Funções puras, testadas sem bases de dados. A correspondência é feita pelo TEXTO do produto (título, categorias,
características e detalhes), porque as chaves estruturadas de `details` são raras no vestuário (Material em 0,7%
dos produtos, estudo de viabilidade de 2026-11-08). Termos com limites de palavra, os mais longos primeiro; os
termos ambíguos (dw.dim_atributo.termo_ambiguo) ficam de fora porque o ETL não os passa.
O filtro de vestuário usa o título, porque `main_category` tem um só valor («AMAZON FASHION»). Expressões de
vestuário com uma palavra de acessório («dress with belt», «boot cut jeans») não excluem o produto, e no texto o
hífen entre duas palavras conta como espaço («long-sleeve» → «long sleeve»), sem partir «t-shirt» (P-07).
"""
from __future__ import annotations

import re
from typing import Iterable

import pandas as pd

from src.etl.transforms.validacoes import Problema, ResultadoTransformacao, segunda_feira

VESTUARIO = re.compile(
    r"\b(?:dress|dresses|top|tops|shirt|shirts|t-shirt|t-shirts|tee|tees|blouse|blouses|skirt|skirts|coat|coats|"
    r"jacket|jackets|blazer|blazers|cardigan|cardigans|sweater|sweaters|jumper|pullover|pants|trousers|jeans|"
    r"leggings|shorts|jumpsuit|jumpsuits|romper|rompers|tunic|tunics|hoodie|hoodies|sweatshirt|sweatshirts|vest|"
    r"kimono|capri|capris|culottes|duster|poncho|overalls|bodysuit)\b")
EXCLUIDOS = re.compile(
    r"\b(?:sock|socks|shoe|shoes|boot|boots|sneaker|sneakers|sandal|sandals|slipper|slippers|watch|watches|earring|"
    r"earrings|necklace|bracelet|ring|rings|wallet|bag|bags|purse|handbag|backpack|glove|gloves|hat|beanie|scarf|bra|"
    r"bras|panties|underwear|lingerie|briefs|boxer|boxers|swim|swimsuit|swimwear|bikini|trunks|belt|sunglasses|"
    r"jewelry|costume|mask|keychain|shirt stays?)\b")
# Expressões de vestuário com uma palavra de acessório (P-07, achado MB-11): saem do título antes das exclusões
EXCECOES = re.compile(r"\b(?:with (?:a )?belt|boot[- ]?cut|paper[- ]bag|scarf[- ]neck|o[- ]ring|bra[- ]friendly)\b")
# Hífen entre duas palavras de 2 ou mais letras («long-sleeve», «red-black») conta como espaço; «t-shirt» fica
HIFEN_ENTRE_PALAVRAS = re.compile(r"(?<=[a-z]{2})-(?=[a-z]{2})")
NOTAS_VALIDAS = (1, 2, 3, 4, 5)
COLUNAS_STG = ["termo", "semana", "n_reviews", "n_produtos", "soma_notas", "n_positivas", "n_verificadas",
               "n_reviews_vestuario_semana"]


def e_vestuario(titulo) -> bool:
    t = titulo.lower() if isinstance(titulo, str) else ""
    return bool(VESTUARIO.search(t)) and not EXCLUIDOS.search(EXCECOES.sub(" ", t))


def padrao_termos(termos: Iterable[str]) -> re.Pattern:
    usados = sorted({t.strip().lower() for t in termos if t and t.strip()}, key=lambda t: (-len(t), t))
    if not usados:
        raise ValueError("sem termos de atributo para procurar")
    return re.compile(r"\b(" + "|".join(re.escape(t) for t in usados) + r")\b")


def texto_produto(titulo, categorias, caracteristicas, detalhes) -> str:
    partes = [titulo if isinstance(titulo, str) else ""]
    for lista in (categorias, caracteristicas):
        if isinstance(lista, (list, tuple)):
            partes += [str(x) for x in lista]
    if isinstance(detalhes, dict):
        partes += [f"{k} {v}" for k, v in detalhes.items()]
    return HIFEN_ENTRE_PALAVRAS.sub(" ", " ".join(partes).lower())


def termos_do_produto(produto, padrao: re.Pattern) -> set[str]:
    return set(padrao.findall(texto_produto(produto.titulo, produto.categorias, produto.caracteristicas,
                                            produto.detalhes)))


def semana(timestamp_ms: pd.Series) -> pd.Series:
    """Segunda-feira (UTC) da semana de cada timestamp em milissegundos."""
    datas = pd.to_datetime(timestamp_ms.astype("int64"), unit="ms")
    return segunda_feira(datas)


def produtos_vestuario(produtos: pd.DataFrame, termos: Iterable[str]) -> tuple[pd.DataFrame, set[str]]:
    """Pares (parent_asin, termo) dos produtos de vestuário com metadados (um produto pode ter vários termos)
    e o conjunto de todos os produtos de vestuário (com ou sem termo: entram no denominador da quota)."""
    padrao = padrao_termos(termos)
    p = produtos[produtos["tem_metadados"].astype(bool)]
    p = p[p["titulo"].map(e_vestuario)]
    pares = [(r.parent_asin, t) for r in p.itertuples(index=False) for t in sorted(termos_do_produto(r, padrao))]
    return pd.DataFrame(pares, columns=["parent_asin", "termo"]), set(p["parent_asin"])


def transformar_reviews(reviews: pd.DataFrame, produtos: pd.DataFrame, termos: Iterable[str]) -> ResultadoTransformacao:
    """reviews:  review_id, parent_asin, timestamp (ms), nota, compra_verificada, ocorrencias
    produtos: parent_asin, tem_metadados, titulo, categorias, caracteristicas, detalhes
    Devolve stg.opiniao_atributo (termo x semana) e os problemas Q11 (sinalizar), Q12 e Q13 (rejeitar)."""
    if reviews.empty:
        return ResultadoTransformacao(stg=pd.DataFrame(columns=COLUNAS_STG))
    r = reviews.copy()
    r["semana"] = semana(r["timestamp"])
    registo = lambda df: df[["review_id", "parent_asin", "nota"]].assign(semana=df["semana"].dt.strftime("%Y-%m-%d"))
    problemas = []

    repetidas = r[r["ocorrencias"] > 1]
    if not repetidas.empty:
        problemas.append(Problema("Q11", registo(repetidas).assign(
            detalhe=[{"ocorrencias": int(n)} for n in repetidas["ocorrencias"]]), ["review_id"], "detalhe"))
    nota_ok = r["nota"].isin(NOTAS_VALIDAS)
    if (~nota_ok).any():
        problemas.append(Problema("Q13", registo(r[~nota_ok]), ["review_id"]))
    com_meta = set(produtos.loc[produtos["tem_metadados"].astype(bool), "parent_asin"])
    sem_meta = nota_ok & ~r["parent_asin"].isin(com_meta)
    if sem_meta.any():
        problemas.append(Problema("Q12", registo(r[sem_meta]), ["review_id"]))

    pares, vestuario = produtos_vestuario(produtos, termos)
    v = r[nota_ok & ~sem_meta & r["parent_asin"].isin(vestuario)]
    v = v.assign(positiva=v["nota"] >= 4, verificada=v["compra_verificada"].fillna(False).astype(bool))
    total = v.groupby("semana").size().rename("n_reviews_vestuario_semana")
    x = v.merge(pares, on="parent_asin")
    if x.empty:
        return ResultadoTransformacao(stg=pd.DataFrame(columns=COLUNAS_STG), problemas=problemas)
    stg = (x.groupby(["termo", "semana"])
             .agg(n_reviews=("review_id", "size"), n_produtos=("parent_asin", "nunique"), soma_notas=("nota", "sum"),
                  n_positivas=("positiva", "sum"), n_verificadas=("verificada", "sum"))
             .reset_index()
             .join(total, on="semana"))
    for coluna in COLUNAS_STG[2:]:
        stg[coluna] = stg[coluna].round().astype("int64")
    return ResultadoTransformacao(stg=stg[COLUNAS_STG].sort_values(["termo", "semana"], ignore_index=True),
                                  problemas=problemas)
