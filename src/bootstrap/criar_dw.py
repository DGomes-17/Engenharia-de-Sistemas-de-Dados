"""Cria ou atualiza a estrutura do Data Warehouse `visuelle_dw`.

Executa os ficheiros database/dw/NN_*.sql, ligado APENAS à base do DW (nunca toca em
visuelle_origem). Os ficheiros aplicados ficam registados em `ctl.script_sql` (nome, SHA-256,
data), para que uma fase nova se possa acrescentar a um DW existente sem o recriar.

Uso (a partir da raiz do projeto):
    python -m src.bootstrap.criar_dw              # primeira criação (recusa se já existir; código 2)
    python -m src.bootstrap.criar_dw --atualizar  # aplica só os ficheiros ainda não aplicados (06 na Fase 3, 07 na Fase 4, 08–09 na Fase 5, 10 na Fase 6, 11 na Fase 7, 12–18 depois)
    python -m src.bootstrap.criar_dw --recriar    # apaga e recria os esquemas do DW (perde os dados do DW)

Um ficheiro já aplicado não volta a ser executado: se mudar, --atualizar recusa (ETL-09) e a mudança vai para um
script novo. O manifesto database/dw/manifesto_sha256.csv guarda o SHA-256 de cada script, e um teste unitário
(tests/unitarios/test_scripts_sql_aplicados.py) compara-o com os ficheiros na CI e no hook, sem DW.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys

from src.config import RAIZ_PROJETO, Config, carregar_config
from src.utils.bd import criar_engine

PASTA_SQL = RAIZ_PROJETO / "database" / "dw"
# Numeração (decisão I28): 06 factos internos · 07 Google Trends · 08 factos analíticos · 09 ml · 10 vistas · 11 vistas BI
# · 12 reviews da Amazon (ADR-0019) · 13 avaliação dos alertas (D-03) · 14 sMAPE e RMSE (D-09)
# · 15 vista loja × semana (D-12) · 16 robustez da deteção e comentários corrigidos (auditoria final)
# · 17 comentário do Google Trends (verificação final) · 18 operação e monitorização (ADR-0025)
FICHEIROS_SQL = ("01_esquemas.sql", "02_ctl.sql", "03_raw.sql", "04_stg.sql", "05_dimensoes.sql",
                 "06_factos_internos.sql", "07_google_trends.sql", "08_factos_analiticos.sql", "09_ml.sql",
                 "10_vistas.sql", "11_vistas_bi.sql", "12_reviews.sql", "13_avaliacao_alertas.sql",
                 "14_metricas_smape_rmse.sql", "15_vista_loja_semana.sql", "16_robustez_e_correcoes.sql",
                 "17_comentario_google_trends.sql", "18_operacao_monitorizacao_e_lojas.sql")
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


class ScriptAlterado(RuntimeError):
    """Um ficheiro SQL já aplicado mudou depois de aplicado (o SHA-256 não corresponde ao registado)."""


def sha256_sql(nome: str) -> str:
    return hashlib.sha256((PASTA_SQL / nome).read_bytes()).hexdigest()


def _variantes_sha256(conteudo: bytes) -> set[str]:
    """SHA-256 do ficheiro tal como está, com fins de linha LF e com CRLF: o Git converte-os no checkout
    (.gitattributes), por isso o mesmo script pode ter sido registado noutra plataforma."""
    lf = conteudo.replace(b"\r\n", b"\n")
    return {hashlib.sha256(x).hexdigest() for x in (conteudo, lf, lf.replace(b"\n", b"\r\n"))}


def scripts_alterados(registados: dict[str, str], pasta=PASTA_SQL, ficheiros: tuple[str, ...] = FICHEIROS_SQL) -> list[str]:
    """Ficheiros já aplicados (`registados`: nome -> SHA-256 em ctl.script_sql) cujo conteúdo mudou (achado ETL-09)."""
    return [nome for nome in ficheiros
            if nome in registados and registados[nome].strip() not in _variantes_sha256((pasta / nome).read_bytes())]


MANIFESTO_SQL = PASTA_SQL / "manifesto_sha256.csv"


def ler_manifesto_sql(caminho=MANIFESTO_SQL) -> dict[str, str]:
    """Nome -> SHA-256 de cada script do DW. As linhas de 01–17 são as de `ctl.script_sql` do DW principal a
    14/12/2026, com os fins de linha de quem aplicou cada script (CRLF em 01–11, LF em 12–17).
    Recusa (ValueError) um cabeçalho diferente, um nome repetido e um SHA-256 que não tenha 64 dígitos hexadecimais.
    Aceita o BOM que o Excel e alguns editores de Windows gravam antes do cabeçalho."""
    manifesto: dict[str, str] = {}
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        leitor = csv.DictReader(f)
        if leitor.fieldnames != ["nome", "sha256"]:
            raise ValueError(f"{caminho.name}: cabeçalho {leitor.fieldnames}; esperava ['nome', 'sha256']")
        for numero, linha in enumerate(leitor, start=2):
            nome, sha = linha["nome"].strip(), (linha["sha256"] or "").strip()
            if nome in manifesto:
                raise ValueError(f"{caminho.name}, linha {numero}: {nome} repetido (uma só linha por script)")
            if re.fullmatch(r"[0-9a-f]{64}", sha) is None:
                raise ValueError(f"{caminho.name}, linha {numero}: SHA-256 inválido para {nome} ({sha!r}); "
                                 "esperava 64 dígitos hexadecimais em minúsculas")
            manifesto[nome] = sha
    return manifesto


def problemas_manifesto(manifesto: dict[str, str], pasta=PASTA_SQL,
                        ficheiros: tuple[str, ...] = FICHEIROS_SQL) -> list[str]:
    """ETL-09 sem base de dados (CI e hook): diferenças entre os scripts e o manifesto (lista vazia = coincidem)."""
    destino = MANIFESTO_SQL.relative_to(RAIZ_PROJETO).as_posix()
    erros = [f"{nome}: está no manifesto e não em FICHEIROS_SQL; um script aplicado não se retira (ETL-09)"
             for nome in manifesto if nome not in ficheiros]
    for nome in ficheiros:
        if nome not in manifesto:
            sha = hashlib.sha256((pasta / nome).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            erros.append(f"{nome}: não está no manifesto; um script novo acrescenta a linha «{nome},{sha}» a {destino}")
    erros += [f"{nome}: mudou depois de aplicado (SHA-256 diferente do manifesto). Um script aplicado não se edita "
              f"(ETL-09): ponha a mudança num script novo. Se mudaram só comentários ou formatação, atualize a linha "
              f"de {destino} no mesmo commit, diga porquê na mensagem e corra `criar_dw --atualizar "
              f"--aceitar-alterados` em cada DW já criado (sem isso, o --atualizar recusa o script)."
              for nome in scripts_alterados(manifesto, pasta, ficheiros)]
    return erros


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


def atualizar(cfg: Config | None = None, aceitar_alterados: bool = False) -> list[str]:
    """Aplica, numa única transação, os ficheiros SQL ainda não aplicados a um DW existente.

    Um DW criado na Fase 2 não tem `ctl.script_sql`: nesse caso confirma que as tabelas de 01–05
    existem e regista-os como 'pre_existente' (sem os voltar a executar). Nunca apaga dados.
    Recusa (ScriptAlterado) se um ficheiro já aplicado mudou, porque não volta a ser executado: as mudanças a um
    script aplicado vão para um script novo. `aceitar_alterados` regista o SHA-256 atual sem o reexecutar.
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
            cur.execute("SELECT nome, sha256 FROM ctl.script_sql")
            ja = dict(cur.fetchall())
            alterados = scripts_alterados(ja)
            if alterados and not aceitar_alterados:
                raise ScriptAlterado(
                    f"Os ficheiros {alterados} mudaram depois de aplicados e não voltam a ser executados. Nada foi "
                    "alterado. Ponha a mudança num script novo; se a mudança não altera a estrutura (comentários, "
                    "formatação), use --aceitar-alterados para registar o SHA-256 atual.")
            for nome in alterados:
                cur.execute("UPDATE ctl.script_sql SET sha256 = %s WHERE nome = %s", (sha256_sql(nome), nome))
                print(f"  {nome}: SHA-256 atualizado sem reaplicar (--aceitar-alterados)")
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
    parser.add_argument("--aceitar-alterados", action="store_true",
                        help="com --atualizar: regista o SHA-256 atual dos ficheiros já aplicados que mudaram, sem os "
                             "reexecutar (só para mudanças que não alteram a estrutura)")
    args = parser.parse_args(argv)
    if args.aceitar_alterados and not args.atualizar:
        parser.error("--aceitar-alterados só se usa com --atualizar")
    if args.atualizar:
        try:
            aplicados = atualizar(aceitar_alterados=args.aceitar_alterados)
        except (EstruturaInexistente, ScriptAlterado) as erro:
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
