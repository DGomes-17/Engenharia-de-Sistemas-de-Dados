"""Fase 9 — reviews da Amazon (Amazon Reviews 2023, Amazon_Fashion) guardadas em MongoDB (ADR-0019).

Configuração partilhada pelo bootstrap (`configurar_mongo`, `importar_reviews`), pelo ETL (etapa `reviews`),
pelo verificador e pelos testes. As variáveis MONGO_* e DADOS_REVIEWS_DIR são opcionais no .env (têm valores
por omissão para desenvolvimento local), para que um .env das fases anteriores continue a funcionar.

Papéis no MongoDB (mínimo privilégio, como na origem relacional):
  * root    — administrador criado pelo contentor; só `configurar_mongo` e os testes o usam;
  * escrita — `reviews_carga` (readWrite): só o carregador escreve;
  * leitura — `reviews_leitura` (read): ETL e verificador.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Mapping

from dotenv import dotenv_values

from src.config import FICHEIRO_ENV, RAIZ_PROJETO, avisar_palavras_passe_de_exemplo, palavras_passe_de_exemplo

POR_OMISSAO = {
    "MONGO_HOST": "localhost",
    "MONGO_PORT": "17017",                    # D-07: fora da gama dinâmica do Windows (ADR-0015)
    "MONGO_DB": "reviews_amazon",
    "MONGO_ROOT_USER": "reviews_admin",
    "MONGO_ROOT_PASSWORD": "reviews_admin",
    "MONGO_ESCRITA_USER": "reviews_carga",
    "MONGO_ESCRITA_PASSWORD": "reviews_carga",
    "MONGO_LEITURA_USER": "reviews_leitura",
    "MONGO_LEITURA_PASSWORD": "reviews_leitura",
    "DADOS_REVIEWS_DIR": "../amazon_reviews_2023",
}

FICHEIRO_REVIEWS = "Amazon_Fashion.jsonl.gz"
FICHEIRO_PRODUTOS = "meta_Amazon_Fashion.jsonl.gz"
FICHEIROS_REVIEWS = (FICHEIRO_REVIEWS, FICHEIRO_PRODUTOS)
MANIFESTO_REVIEWS = RAIZ_PROJETO / "data" / "sources" / "manifesto_reviews_sha256.csv"

# Janela do Visuelle 2.0 alinhada às segundas-feiras (173 semanas completas, UTC); o fim é exclusivo.
JANELA_INICIO = date(2016, 10, 31)
JANELA_FIM = date(2020, 2, 24)


def ms(d: date) -> int:
    """Meia-noite UTC de `d` em milissegundos (a unidade do campo `timestamp` das reviews)."""
    return int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)


@dataclass(frozen=True)
class ConfigReviews:
    host: str
    porta: int
    base: str
    root: tuple[str, str]
    escrita: tuple[str, str]
    leitura: tuple[str, str]
    dados_dir: Path

    def caminho(self, nome_ficheiro: str) -> Path:
        return self.dados_dir / nome_ficheiro


def config_reviews(env: Mapping[str, str] | None = None) -> ConfigReviews:
    """Valores por omissão, depois o .env e as variáveis de ambiente. `env` permite injetar valores (testes)."""
    v = dict(POR_OMISSAO)
    if env is None:
        if FICHEIRO_ENV.exists():
            v.update({k: x for k, x in dotenv_values(FICHEIRO_ENV).items() if k in POR_OMISSAO and x})
        v.update({k: os.environ[k] for k in POR_OMISSAO if os.environ.get(k)})
    else:
        v.update({k: x for k, x in env.items() if k in POR_OMISSAO and x})
    if env is None:
        avisar_palavras_passe_de_exemplo("MongoDB", palavras_passe_de_exemplo(v, POR_OMISSAO))
    pasta = Path(v["DADOS_REVIEWS_DIR"]).expanduser()
    if not pasta.is_absolute():
        pasta = (RAIZ_PROJETO / pasta).resolve()
    return ConfigReviews(v["MONGO_HOST"], int(v["MONGO_PORT"]), v["MONGO_DB"],
                         (v["MONGO_ROOT_USER"], v["MONGO_ROOT_PASSWORD"]),
                         (v["MONGO_ESCRITA_USER"], v["MONGO_ESCRITA_PASSWORD"]),
                         (v["MONGO_LEITURA_USER"], v["MONGO_LEITURA_PASSWORD"]), pasta)


def cliente(cfg: ConfigReviews, papel: str = "leitura", timeout_ms: int = 5000):
    """MongoClient com o utilizador do papel pedido ('root', 'escrita' ou 'leitura')."""
    from pymongo import MongoClient

    utilizador, palavra_passe = {"root": cfg.root, "escrita": cfg.escrita, "leitura": cfg.leitura}[papel]
    return MongoClient(host=cfg.host, port=cfg.porta, username=utilizador, password=palavra_passe,
                       authSource="admin" if papel == "root" else cfg.base,
                       serverSelectionTimeoutMS=timeout_ms)
