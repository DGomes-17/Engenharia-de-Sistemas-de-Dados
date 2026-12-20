"""E51 — papel só de leitura na origem relacional (idempotente; não altera dados).

Até aqui o ETL lia a origem com o utilizador que a criou, e a única proteção era o SET TRANSACTION READ ONLY, que o
próprio código pode desligar. O MongoDB (reviews_leitura) e o Metabase (metabase_leitura) já tinham papéis só de
leitura; este comando faz o mesmo na origem. Cria ou atualiza o papel ORIGEM_LEITURA_USER:
  * LOGIN sem superutilizador, sem criar bases nem papéis; transações só de leitura por omissão;
  * CONNECT à base de origem, USAGE no esquema `origem` e SELECT em todas as tabelas (também nas que o dono
    criar depois, por privilégios por omissão);
  * nenhum INSERT, UPDATE, DELETE, TRUNCATE nem CREATE: mesmo que uma sessão desligue o modo só de leitura, o
    servidor responde «permission denied».
Os GRANT pertencem ao esquema, e `importar_origem` apaga-o e recria-o: por isso chama este comando no fim de cada
importação. Os verificadores e as auditorias continuam a ligar-se com o dono (ORIGEM_USER).

Uso (a partir da raiz do projeto, com ORIGEM_LEITURA_USER e ORIGEM_LEITURA_PASSWORD no .env):
    python -m src.bootstrap.configurar_leitura_origem
"""
from __future__ import annotations

import sys

import psycopg2
from psycopg2 import sql

from src.config import BaseDados, ConfigError, carregar_config

ATRIBUTOS = "LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT CONNECTION LIMIT 10"


class PapelRecusado(RuntimeError):
    """O papel pedido não pode ser o papel só de leitura; nada foi alterado."""


def motivo_recusa(nome: str, dono: str, superutilizador: bool | None) -> str | None:
    """`superutilizador`: None se o papel ainda não existe."""
    if nome == dono:
        return f"'{nome}' é o dono da origem (ORIGEM_USER): perderia os privilégios. Use outro nome em ORIGEM_LEITURA_USER."
    if superutilizador:
        return (f"'{nome}' já existe e é superutilizador: este comando não rebaixa papéis existentes. "
                "Use outro nome em ORIGEM_LEITURA_USER.")
    return None


def configurar(origem: BaseDados, utilizador: str, palavra_passe: str) -> dict[str, str]:
    """Cria ou atualiza o papel e os privilégios numa só transação, ligado como dono da origem."""
    ligacao = psycopg2.connect(host=origem.host, port=origem.porta, dbname=origem.nome, user=origem.utilizador,
                               password=origem.palavra_passe, connect_timeout=10)
    try:
        cur = ligacao.cursor()
        cur.execute("SELECT current_database(), to_regnamespace('origem') IS NOT NULL")
        base, tem_esquema = cur.fetchone()
        if base != origem.nome:
            raise PapelRecusado(f"ligação inesperada à base '{base}' (esperava '{origem.nome}').")
        if not tem_esquema:
            raise PapelRecusado("a base ainda não tem o esquema origem: corra primeiro python -m src.bootstrap.importar_origem.")
        cur.execute("SELECT rolsuper FROM pg_roles WHERE rolname = %s", (utilizador,))
        linha = cur.fetchone()
        motivo = motivo_recusa(utilizador, origem.utilizador, None if linha is None else bool(linha[0]))
        if motivo:
            raise PapelRecusado(motivo)
        papel = sql.Identifier(utilizador)
        comando = "ALTER ROLE {} WITH " if linha else "CREATE ROLE {} WITH "
        cur.execute(sql.SQL(comando + ATRIBUTOS + " PASSWORD {}").format(papel, sql.Literal(palavra_passe)))
        cur.execute(sql.SQL("ALTER ROLE {} SET default_transaction_read_only = on").format(papel))
        cur.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(sql.Identifier(origem.nome), papel))
        cur.execute(sql.SQL("REVOKE ALL ON ALL TABLES IN SCHEMA origem FROM {}").format(papel))
        cur.execute(sql.SQL("GRANT USAGE ON SCHEMA origem TO {}").format(papel))
        cur.execute(sql.SQL("GRANT SELECT ON ALL TABLES IN SCHEMA origem TO {}").format(papel))
        cur.execute(sql.SQL("ALTER DEFAULT PRIVILEGES FOR ROLE {} IN SCHEMA origem GRANT SELECT ON TABLES TO {}")
                    .format(sql.Identifier(origem.utilizador), papel))
        cur.execute("SELECT count(*) FROM information_schema.role_table_grants "
                    "WHERE grantee = %s AND table_schema = 'origem' AND privilege_type = 'SELECT'", (utilizador,))
        tabelas = cur.fetchone()[0]
        ligacao.commit()
    except Exception:
        ligacao.rollback()
        raise
    finally:
        ligacao.close()
    return {"papel": "atualizado" if linha else "criado", "tabelas": str(tabelas)}


def main() -> int:
    try:
        cfg = carregar_config()
    except ConfigError as erro:
        print(f"ERRO: {erro}")
        return 1
    if cfg.origem_leitura is None:
        print("ERRO: defina ORIGEM_LEITURA_USER e ORIGEM_LEITURA_PASSWORD no .env (ver .env.example).")
        return 1
    try:
        r = configurar(cfg.origem, *cfg.origem_leitura)
    except PapelRecusado as erro:
        print(f"RECUSADO (nada foi alterado): {erro}")
        return 2
    print(f"Papel só de leitura '{cfg.origem_leitura[0]}': {r['papel']}; SELECT em {r['tabelas']} tabelas do esquema "
          f"origem de {cfg.origem.nome} (sem escrita nem criação de objetos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
