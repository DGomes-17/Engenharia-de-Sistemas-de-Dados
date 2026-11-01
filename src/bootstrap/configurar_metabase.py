"""Fase 7 — prepara o servidor do DW para o Metabase (idempotente; não altera dados nem a origem).

1. Utilizador só de leitura `metabase_leitura` (configurável no .env):
   - LOGIN sem superutilizador, sem criar bases nem papéis; transações só de leitura por omissão;
   - CONNECT à base do DW e USAGE só no esquema `dw`;
   - SELECT só nos objetos de `src.metabase.OBJETOS_LEITURA` (dimensões, factos analíticos e vistas);
   - sem acesso a raw, stg, ml, ctl nem aos factos ao nível da linha de talão.
2. Base `metabase_app` (e o papel com o mesmo nome) para os metadados do próprio Metabase (perguntas,
   dashboards, utilizadores), no mesmo servidor PostgreSQL do DW; sem CONNECT para PUBLIC.

Uso (a partir da raiz do projeto, com o DW já atualizado com `criar_dw --atualizar`):
    python -m src.bootstrap.configurar_metabase
"""
from __future__ import annotations

import sys

import psycopg2
from psycopg2 import sql

from src.metabase import OBJETOS_LEITURA, ConfigMetabase, config_metabase

ATRIBUTOS_LEITURA = "LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT CONNECTION LIMIT 20"


def _papel(cur, nome: str, palavra_passe: str, atributos: str) -> str:
    cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (nome,))
    existe = cur.fetchone() is not None
    comando = "ALTER ROLE {} WITH " if existe else "CREATE ROLE {} WITH "
    cur.execute(sql.SQL(comando + atributos + " PASSWORD {}").format(sql.Identifier(nome), sql.Literal(palavra_passe)))
    return "atualizado" if existe else "criado"


def configurar(mb: ConfigMetabase) -> dict[str, str]:
    ligacao = psycopg2.connect(host=mb.dw.host, port=mb.dw.porta, dbname=mb.dw.nome, user=mb.dw.utilizador,
                               password=mb.dw.palavra_passe, connect_timeout=10)
    ligacao.autocommit = True           # CREATE DATABASE não corre dentro de uma transação
    resultado = {}
    try:
        cur = ligacao.cursor()
        cur.execute("SELECT current_database()")
        if cur.fetchone()[0] != mb.dw.nome:
            raise RuntimeError("Ligação inesperada: o bootstrap do Metabase só corre na base do DW.")
        cur.execute("SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = 'dw' AND c.relname = ANY(%s)", (list(OBJETOS_LEITURA),))
        em_falta = sorted(set(OBJETOS_LEITURA) - {r[0] for r in cur.fetchall()})
        if em_falta:
            raise RuntimeError(f"Objetos do DW em falta {em_falta}: corra primeiro python -m src.bootstrap.criar_dw --atualizar")

        # ---------------------------------------------------------------- utilizador só de leitura
        papel = sql.Identifier(mb.leitura.utilizador)
        resultado["papel_leitura"] = _papel(cur, mb.leitura.utilizador, mb.leitura.palavra_passe, ATRIBUTOS_LEITURA)
        for parametro, valor in (("default_transaction_read_only", "on"), ("statement_timeout", "120s"),
                                 ("search_path", "dw")):
            cur.execute(sql.SQL("ALTER ROLE {} SET {} = {}").format(papel, sql.Identifier(parametro), sql.Literal(valor)))
        cur.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(sql.Identifier(mb.dw.nome), papel))
        for esquema in ("raw", "stg", "ml", "ctl", "public"):
            cur.execute(sql.SQL("REVOKE ALL ON ALL TABLES IN SCHEMA {e} FROM {p}; REVOKE ALL ON SCHEMA {e} FROM {p}")
                        .format(e=sql.Identifier(esquema), p=papel))
        cur.execute(sql.SQL("REVOKE ALL ON ALL TABLES IN SCHEMA dw FROM {}").format(papel))
        cur.execute(sql.SQL("GRANT USAGE ON SCHEMA dw TO {}").format(papel))
        cur.execute(sql.SQL("GRANT SELECT ON {} TO {}").format(
            sql.SQL(", ").join(sql.Identifier("dw", o) for o in OBJETOS_LEITURA), papel))
        resultado["objetos_leitura"] = str(len(OBJETOS_LEITURA))

        # ---------------------------------------------------------------- base de metadados do Metabase
        resultado["papel_app"] = _papel(cur, mb.app_user, mb.app_password, "LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE")
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (mb.app_db,))
        if cur.fetchone() is None:
            cur.execute(sql.SQL("CREATE DATABASE {} OWNER {} ENCODING 'UTF8'").format(
                sql.Identifier(mb.app_db), sql.Identifier(mb.app_user)))
            resultado["base_app"] = "criada"
        else:
            resultado["base_app"] = "já existia (mantida)"
        cur.execute(sql.SQL("REVOKE CONNECT, TEMPORARY ON DATABASE {} FROM PUBLIC").format(sql.Identifier(mb.app_db)))
        cur.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(sql.Identifier(mb.app_db), sql.Identifier(mb.app_user)))
    finally:
        ligacao.close()
    return resultado


def main() -> int:
    mb = config_metabase()
    try:
        r = configurar(mb)
    except RuntimeError as erro:
        print(f"ERRO: {erro}")
        return 1
    print(f"Utilizador só de leitura '{mb.leitura.utilizador}': {r['papel_leitura']}; SELECT em {r['objetos_leitura']} "
          f"objetos do esquema dw (sem raw, stg, ml, ctl nem factos ao nível do talão)")
    print(f"Base de metadados do Metabase '{mb.app_db}' (dono '{mb.app_user}'): {r['base_app']}")
    print("Seguinte: docker compose --env-file .env -f docker/docker-compose.yml up -d metabase")
    return 0


if __name__ == "__main__":
    sys.exit(main())
