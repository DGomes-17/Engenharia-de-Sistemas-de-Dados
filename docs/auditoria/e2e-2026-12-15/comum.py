"""E23 (P-22): funções comuns às ferramentas desta pasta (só de leitura; fora de src/).

As credenciais vêm do .env indicado (o do repositório principal ou o do clone) e nunca se imprimem.
Todas as sessões PostgreSQL abrem com as definições fixadas no registo: só leitura, extra_float_digits = 1,
TimeZone = 'UTC' e DateStyle = 'ISO, YMD', para que cada valor tenha o mesmo texto nas duas bases.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import psycopg2
from dotenv import dotenv_values

OPCOES_SESSAO = ("-c default_transaction_read_only=on -c extra_float_digits=1 "
                 "-c TimeZone=UTC -c DateStyle=ISO,YMD")
BASES_PRINCIPAIS = {"visuelle_origem", "visuelle_dw", "visuelle_dw_demo", "visuelle_dw_demo_inst",
                    "visuelle_dw_antes", "metabase_app", "reviews_amazon"}


def ler_env(ficheiro: str | Path) -> dict[str, str]:
    return {k: v for k, v in dotenv_values(ficheiro).items() if v is not None}


def ligar_pg(env: dict[str, str], servidor: str, base: str):
    """servidor: 'ORIGEM' ou 'DW'. Devolve um cursor em autocommit, só de leitura, e confirma a base."""
    c = psycopg2.connect(host=env[f"{servidor}_HOST"], port=int(env[f"{servidor}_PORT"]), dbname=base,
                         user=env[f"{servidor}_USER"], password=env[f"{servidor}_PASSWORD"],
                         options=OPCOES_SESSAO, gssencmode="disable")
    c.set_session(readonly=True, autocommit=True)
    cur = c.cursor()
    cur.execute("select current_database(), inet_server_port(), current_setting('transaction_read_only'), "
                "current_setting('extra_float_digits'), current_setting('TimeZone'), current_setting('DateStyle')")
    r = cur.fetchone()
    if r[0] != base or r[2] != "on":
        raise SystemExit(f"ligação inesperada: {r[:3]}")
    return cur


def tabelas(cur) -> list[tuple[str, str]]:
    cur.execute("""select table_schema, table_name from information_schema.tables
                   where table_type = 'BASE TABLE' and table_schema not in ('pg_catalog', 'information_schema')
                   order by 1, 2""")
    return [tuple(x) for x in cur.fetchall()]


def colunas(cur, esquema: str, tabela: str) -> list[tuple[str, str]]:
    cur.execute("""select column_name, data_type from information_schema.columns
                   where table_schema = %s and table_name = %s order by ordinal_position""", (esquema, tabela))
    return [tuple(x) for x in cur.fetchall()]


def ligar_mongo(env: dict[str, str], base: str):
    """Liga com o utilizador só de leitura da base indicada (os utilizadores são criados na própria base)."""
    from pymongo import MongoClient
    cli = MongoClient(host=env.get("MONGO_HOST", "localhost"), port=int(env.get("MONGO_PORT", "17017")),
                      username=env["MONGO_LEITURA_USER"], password=env["MONGO_LEITURA_PASSWORD"], authSource=base,
                      serverSelectionTimeoutMS=10000)
    return cli, cli[base]


def impressao_colecao(db, nome: str) -> tuple[int, str]:
    """Contagem e SHA-256 dos documentos em JSON canónico (Extended JSON canónico, chaves ordenadas), por _id."""
    from bson import json_util
    opcoes = json_util.CANONICAL_JSON_OPTIONS
    h = hashlib.sha256()
    n = 0
    for doc in db[nome].find({}, batch_size=5000).sort("_id", 1):
        h.update(json_util.dumps(doc, json_options=opcoes, sort_keys=True, separators=(",", ":"),
                                 ensure_ascii=False).encode("utf-8"))
        h.update(b"\n")
        n += 1
    return n, h.hexdigest()


def gravar_json(obj, caminho: str | Path) -> None:
    Path(caminho).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
