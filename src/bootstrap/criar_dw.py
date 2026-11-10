"""Cria ou atualiza a estrutura do Data Warehouse `visuelle_dw`.

Executa os ficheiros database/dw/NN_*.sql, ligado APENAS à base do DW (nunca toca em
visuelle_origem). Os ficheiros aplicados ficam registados em `ctl.script_sql` (nome, SHA-256,
data), para que uma fase nova se possa acrescentar a um DW existente sem o recriar.

Uso (a partir da raiz do projeto):
    python -m src.bootstrap.criar_dw              # primeira criação (recusa se já existir; código 2)
    python -m src.bootstrap.criar_dw --atualizar  # aplica só os ficheiros ainda não aplicados (06 na Fase 3, 07 na Fase 4, 08–09 na Fase 5, 10 na Fase 6, 11 na Fase 7)
    python -m src.bootstrap.criar_dw --recriar    # apaga e recria os esquemas do DW (perde os dados do DW)
"""
from __future__ import annotations

import argparse
import hashlib
import sys

from src.config import RAIZ_PROJETO, Config, carregar_config
from src.utils.bd import criar_engine

PASTA_SQL = RAIZ_PROJETO / "database" / "dw"
# Numeração (decisão I28): 06 factos internos · 07 Google Trends · 08 factos analíticos · 09 ml · 10 vistas · 11 vistas BI
# · 12 reviews da Amazon (ADR-0019) · 13 avaliação dos alertas (D-03) · 14 sMAPE e RMSE (D-09)
# · 15 vista loja × semana (D-12)
FICHEIROS_SQL = ("01_esquemas.sql", "02_ctl.sql", "03_raw.sql", "04_stg.sql", "05_dimensoes.sql",
                 "06_factos_internos.sql", "07_google_trends.sql", "08_factos_analiticos.sql", "09_ml.sql",
                 "10_vistas.sql", "11_vistas_bi.sql", "12_reviews.sql", "13_avaliacao_alertas.sql",
                 "14_metricas_smape_rmse.sql", "15_vista_loja_semana.sql")
FICHEIROS_FASE2 = FICHEIROS_SQL[:5]
ESQUEMAS_DW = ("raw", "stg", "dw", "ml", "ctl")

SQL_REGISTO = """
CREATE TABLE IF NOT EXISTS ctl.script_sql (
    nome         varchar(60) PRIMARY KEY,
    sha256       char(64)    NOT NULL,
    aplicado_em  timestamptz NOT NULL DEFAULT now(),
    modo         varchar(20) NOT NULL CHECK (modo IN ('criacao', 'atualizacao', 'pre_existente'))
);
COMMENT ON TABLE ctl.script_sql IS
  'Ficheiros database/dw/*.sql aplicados a este DW (permite acrescentar fases sem recriar o DW)';
"""


class EstruturaJaExiste(RuntimeError):
    """O DW já tem os esquemas e não foi pedida a recriação."""


class EstruturaInexistente(RuntimeError):
    """Pedida uma atualização, mas o DW ainda não foi criado."""


def sha256_sql(nome: str) -> str:
    return hashlib.sha256((PASTA_SQL / nome).read_bytes()).hexdigest()


def esquemas_existentes(cursor) -> list[str]:
    cursor.execute("SELECT nspname FROM pg_namespace WHERE nspname = ANY(%s) ORDER BY 1", (list(ESQUEMAS_DW),))
    return [r[0] for r in cursor.fetchall()]


def _registar(cur, nome: str, modo: str) -> None:
    cur.execute("INSERT INTO ctl.script_sql (nome, sha256, modo) VALUES (%s, %s, %s)",
                (nome, sha256_sql(nome), modo))


def _aplicar(cur, nome: str, modo: str) -> None:
    cur.execute((PASTA_SQL / nome).read_text(encoding="utf-8"))
    _registar(cur, nome, modo)
    print(f"  aplicado {nome}")


def _ligacao_dw(cfg: Config):
    engine = criar_engine(cfg.dw)
    ligacao = engine.raw_connection()
    cur = ligacao.cursor()
    cur.execute("SELECT current_database()")
    base = cur.fetchone()[0]
    if base != cfg.dw.nome or base == cfg.origem.nome:
        ligacao.close()
        engine.dispose()
        raise RuntimeError(f"Ligação inesperada à base '{base}': o DW tem de ser '{cfg.dw.nome}'")
    return engine, ligacao, cur


def criar(cfg: Config | None = None, recriar: bool = False,
          ficheiros: tuple[str, ...] = FICHEIROS_SQL) -> list[str]:
    """Cria a estrutura (numa transação). `ficheiros` permite criar um DW de uma fase anterior (testes)."""
    cfg = cfg or carregar_config()
    engine, ligacao, cur = _ligacao_dw(cfg)
    try:
        try:
            existentes = esquemas_existentes(cur)
            if existentes and not recriar:
                raise EstruturaJaExiste(
                    f"O DW já tem os esquemas {existentes}. Nada foi alterado. "
                    "Use --atualizar para aplicar só os ficheiros novos, ou --recriar para apagar e recriar.")
            for esquema in existentes:
                cur.execute(f"DROP SCHEMA {esquema} CASCADE")
            for nome in ficheiros:
                cur.execute((PASTA_SQL / nome).read_text(encoding="utf-8"))
                print(f"  aplicado {nome}")
            cur.execute(SQL_REGISTO)
            for nome in ficheiros:
                _registar(cur, nome, "criacao")
            ligacao.commit()
        except Exception:
            ligacao.rollback()
            raise
    finally:
        ligacao.close()
        engine.dispose()
    return list(ESQUEMAS_DW)


def atualizar(cfg: Config | None = None) -> list[str]:
    """Aplica, numa única transação, os ficheiros SQL ainda não aplicados a um DW existente.

    Um DW criado na Fase 2 não tem `ctl.script_sql`: nesse caso confirma que as tabelas de 01–05
    existem e regista-os como 'pre_existente' (sem os voltar a executar). Nunca apaga dados.
    Devolve a lista dos ficheiros aplicados (vazia se já estava atualizado).
    """
    cfg = cfg or carregar_config()
    engine, ligacao, cur = _ligacao_dw(cfg)
    aplicados: list[str] = []
    try:
        try:
            if set(esquemas_existentes(cur)) != set(ESQUEMAS_DW):
                raise EstruturaInexistente("O DW ainda não foi criado: use python -m src.bootstrap.criar_dw")
            cur.execute("SELECT to_regclass('ctl.script_sql') IS NOT NULL")
            if not cur.fetchone()[0]:
                cur.execute("SELECT to_regclass('dw.dim_data') IS NOT NULL AND to_regclass('ctl.quarentena') IS NOT NULL")
                if not cur.fetchone()[0]:
                    raise EstruturaInexistente("O DW não tem a estrutura da Fase 2 (01–05): não é possível atualizar.")
                cur.execute(SQL_REGISTO)
                for nome in FICHEIROS_FASE2:
                    _registar(cur, nome, "pre_existente")
                print("  registados 01–05 como já existentes (DW da Fase 2)")
            cur.execute("SELECT nome FROM ctl.script_sql")
            ja = {r[0] for r in cur.fetchall()}
            for nome in FICHEIROS_SQL:
                if nome not in ja:
                    _aplicar(cur, nome, "atualizacao")
                    aplicados.append(nome)
            ligacao.commit()
        except Exception:
            ligacao.rollback()
            raise
    finally:
        ligacao.close()
        engine.dispose()
    return aplicados


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cria ou atualiza a estrutura do Data Warehouse visuelle_dw.")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--recriar", action="store_true", help="apaga e recria os esquemas do DW (não toca na origem)")
    grupo.add_argument("--atualizar", action="store_true",
                       help="aplica só os ficheiros SQL ainda não aplicados (não apaga dados)")
    args = parser.parse_args(argv)
    if args.atualizar:
        try:
            aplicados = atualizar()
        except EstruturaInexistente as erro:
            print(f"ATUALIZAÇÃO RECUSADA: {erro}")
            return 2
        print("DW atualizado: " + (", ".join(aplicados) if aplicados else "nada a aplicar (já estava atualizado)"))
        return 0
    try:
        esquemas = criar(recriar=args.recriar)
    except EstruturaJaExiste as erro:
        print(f"CRIAÇÃO RECUSADA: {erro}")
        return 2
    print(f"Estrutura do DW criada: esquemas {', '.join(esquemas)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
