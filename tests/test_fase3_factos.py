"""Fase 3 — ETL dos factos internos com carga incremental simulada.

Dois grupos de testes:

1. DW principal (`visuelle_dw`), depois de
       python -m src.bootstrap.criar_dw --atualizar
       python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24
   Verificações só de leitura, mais uma reexecução idempotente (incremental à mesma data de
   referência), que não pode alterar nada.

2. Bases TEMPORÁRIAS no servidor do DW (criadas e apagadas pelos próprios testes; nunca tocam no
   DW principal nem na origem): equivalência entre cargas incrementais e uma carga única, carga
   completa até 2022 (reconciliação total com a origem), falha simulada, modos recusados e migração
   de um DW da Fase 2. Precisam de permissão CREATEDB (o utilizador do contentor Docker é superutilizador).

Marcadores:
  * rápidos (`pytest -m "not lento and not completo"`): DW principal, equivalência num período curto
    (2017-03 a 2017-06), modos recusados, falha simulada e migração;
  * `completo` (`pytest -m completo`): equivalência e reconciliação com TODO o histórico (até 2022),
    incluindo a passagem pelo período fora de análise (Q06). Carrega ~3,2 M talões duas vezes.

Adaptação na Fase 6 (docs/fase6_previsao.md, "Testes das fases anteriores"): o esquema dw passa a ter a vista
vw_avaliacao_modelo; o teste das medidas deixa de exigir zero vistas e passa a exigir que nenhuma vista leia
talões e relatório em conjunto; a migração de um DW da Fase 2 aplica 06 a 10 (06 a 11 desde a Fase 7, com as vistas
para o Metabase, que também leem talões e relatório em vistas separadas).
"""
from __future__ import annotations

import dataclasses
from datetime import date, datetime, timedelta

import pandas as pd
import pytest
from sqlalchemy import text

from src.bootstrap.criar_dw import FICHEIROS_FASE2, FICHEIROS_SQL, atualizar, criar
from src.config import carregar_config
from src.etl.transforms.validacoes import CLIENTES_ANOMALOS
from src.main_etl import (FONTES_INTERNAS, CargaRecusada, carregar_fonte, etapa_dimensoes,
                          etapa_factos_internos)
from src.utils.bd import criar_engine

pytestmark = pytest.mark.integracao
CFG = carregar_config()
FONTES = {f.nome for f in FONTES_INTERNAS}
FACTOS = ("fact_compra", "fact_reposicao", "fact_relatorio_vendas")
REF_FINAL = date(2022, 3, 7)        # depois da última semana de reposição (2022-02-14) terminar
INICIO_FORA = date(2020, 2, 24)


# ====================================================================== apoio
def q(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).all()


def um(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar_one()


@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(CFG.dw)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def origem():
    engine = criar_engine(CFG.origem)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def ref_principal(dw):
    refs = {r[0] for r in q(dw, "SELECT data_referencia FROM ctl.watermark WHERE fonte = ANY(:f)", f=list(FONTES))}
    assert len(refs) == 1, f"As 3 fontes internas devem estar carregadas à mesma data de referência: {refs}"
    return refs.pop()


class DwTemporario:
    """Base temporária no servidor do DW com a estrutura completa (01–06) ou só a da Fase 2."""

    def __init__(self, nome: str, ficheiros=None):
        assert nome.startswith("visuelle_dw_teste_") and nome not in (CFG.dw.nome, CFG.origem.nome)
        self.nome = nome
        self.cfg = dataclasses.replace(CFG, dw=dataclasses.replace(CFG.dw, nome=nome))
        self._admin = criar_engine(CFG.dw, isolation_level="AUTOCOMMIT")
        with self._admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{nome}" WITH (FORCE)'))
            c.execute(text(f'CREATE DATABASE "{nome}"'))
        if ficheiros is None:
            criar(self.cfg)
        else:
            criar(self.cfg, ficheiros=ficheiros)
        self.engine = criar_engine(self.cfg.dw)

    def apagar(self):
        self.engine.dispose()
        with self._admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{self.nome}" WITH (FORCE)'))
        self._admin.dispose()


def estado_factos(engine) -> dict:
    """Conteúdo dos 3 factos por chaves NATURAIS (sem chaves artificiais nem execucao_id)."""
    consultas = {
        "fact_compra": """SELECT count(*), sum(hashtextextended(concat_ws('|', f.linha_id, f.data_key, p.produto_id,
                              l.loja_id, f.cliente_id, f.data_hora, f.unidades_fidelizadas, f.cliente_anomalo,
                              f.cliente_desconhecido, f.fora_periodo), 0)::numeric), sum(f.unidades_fidelizadas)
                          FROM dw.fact_compra f JOIN dw.dim_produto p USING (produto_key) JOIN dw.dim_loja l USING (loja_key)""",
        "fact_reposicao": """SELECT count(*), sum(hashtextextended(concat_ws('|', p.produto_id, l.loja_id, f.data_key,
                              f.unidades_repostas, f.n_linhas_origem, f.chave_duplicada, f.fora_periodo), 0)::numeric),
                              sum(f.unidades_repostas)
                          FROM dw.fact_reposicao f JOIN dw.dim_produto p USING (produto_key) JOIN dw.dim_loja l USING (loja_key)""",
        "fact_relatorio_vendas": """SELECT count(*), sum(hashtextextended(concat_ws('|', p.produto_id, l.loja_id, f.semana_ciclo,
                              f.data_key, f.unidades_reportadas, f.unidades_reportadas_validas, f.unidades_negativas,
                              f.desconto::text, f.desconto_em_falta, f.preco_normalizado::text), 0)::numeric),
                              sum(f.unidades_reportadas)
                          FROM dw.fact_relatorio_vendas f JOIN dw.dim_produto p USING (produto_key) JOIN dw.dim_loja l USING (loja_key)""",
    }
    return {nome: tuple(q(engine, sql)[0]) for nome, sql in consultas.items()}


def violacoes_futuro(engine, ref: date) -> list[str]:
    """Registos no DW que ainda não estavam disponíveis na data de referência (deve ser vazia)."""
    erros = []
    if um(engine, "SELECT count(*) FROM dw.fact_compra WHERE data_hora >= :r", r=ref):
        erros.append(f"fact_compra com data_hora >= {ref}")
    for facto in ("fact_reposicao", "fact_relatorio_vendas"):
        if um(engine, f"SELECT count(*) FROM dw.{facto} f JOIN dw.dim_data d USING (data_key) "
                      "WHERE d.data + 7 > :r", r=ref):
            erros.append(f"{facto} com semana ainda não terminada em {ref}")
    if um(engine, "SELECT count(*) FROM raw.compra_cliente WHERE data_hora >= :r", r=ref):
        erros.append("raw.compra_cliente com dados futuros")
    for tabela in ("raw.reposicao", "raw.venda_semanal_relatorio", "raw.desconto_semanal"):
        if um(engine, f"SELECT count(*) FROM {tabela} WHERE semana_inicio + 7 > :r", r=ref):
            erros.append(f"{tabela} com semanas futuras")
    if um(engine, "SELECT count(*) FROM ctl.watermark WHERE data_referencia > :r "
                  "OR (fonte = 'origem.compra_cliente' AND ultima_data_negocio >= :r) "
                  "OR (fonte <> 'origem.compra_cliente' AND ultima_data_negocio + interval '7 days' > :r)", r=ref):
        erros.append("watermark posterior à data de referência")
    return erros


def estado_controlo(engine) -> dict:
    return {
        "watermark": {r[0]: (r[1], r[2]) for r in q(engine, "SELECT fonte, ultima_data_negocio, data_referencia FROM ctl.watermark")},
        "quarentena": {tuple(r) for r in q(engine, "SELECT regra, fonte, chave_origem FROM ctl.quarentena WHERE regra <> 'Q07'")},
        "raw": {t: um(engine, f"SELECT count(*) FROM raw.{t}") for t in
                ("compra_cliente", "reposicao", "venda_semanal_relatorio", "desconto_semanal")},
    }


# ====================================================================== 1. DW principal
def test_ficheiro_06_registado(dw):
    registados = {r[0] for r in q(dw, "SELECT nome FROM ctl.script_sql")}
    assert {"01_esquemas.sql", "05_dimensoes.sql", "06_factos_internos.sql"} <= registados


def test_tabelas_da_fase3(dw):
    tabelas = {r[0] for r in q(dw, "SELECT table_schema || '.' || table_name FROM information_schema.tables "
                                   "WHERE table_schema IN ('raw','stg','dw','ctl')")}
    esperadas = {"raw.compra_cliente", "raw.reposicao", "raw.venda_semanal_relatorio", "raw.desconto_semanal",
                 "raw.lancamento_produto_loja", "stg.compra_cliente", "stg.reposicao", "stg.relatorio_vendas",
                 "dw.fact_compra", "dw.fact_reposicao", "dw.fact_relatorio_vendas", "ctl.quarentena_detecao",
                 "ctl.script_sql"}
    assert esperadas <= tabelas
    nao_registadas = {r[0] for r in q(dw, "SELECT relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                                          "WHERE n.nspname = 'stg' AND c.relkind = 'r' AND c.relpersistence = 'u'")}
    assert {"compra_cliente", "reposicao", "relatorio_vendas"} <= nao_registadas


def test_chaves_e_indices_dos_factos(dw):
    pk = dict(q(dw, """SELECT c.relname, pg_get_constraintdef(k.oid) FROM pg_constraint k
                       JOIN pg_class c ON c.oid = k.conrelid JOIN pg_namespace n ON n.oid = c.relnamespace
                       WHERE n.nspname = 'dw' AND k.contype = 'p' AND c.relname = ANY(:f)""", f=list(FACTOS)))
    # Fase 4: restringido aos 3 factos internos (fact_interesse_pesquisa é verificado em test_fase4_google_trends.py)
    assert pk == {"fact_compra": "PRIMARY KEY (linha_id)",
                  "fact_reposicao": "PRIMARY KEY (produto_key, loja_key, data_key)",
                  "fact_relatorio_vendas": "PRIMARY KEY (produto_key, loja_key, semana_ciclo)"}
    fks = {(r[0], r[1]) for r in q(dw, """
        SELECT c1.relname, n2.nspname || '.' || c2.relname FROM pg_constraint k
        JOIN pg_class c1 ON c1.oid = k.conrelid JOIN pg_namespace n1 ON n1.oid = c1.relnamespace
        JOIN pg_class c2 ON c2.oid = k.confrelid JOIN pg_namespace n2 ON n2.oid = c2.relnamespace
        WHERE k.contype = 'f' AND n1.nspname = 'dw' AND c1.relname LIKE 'fact%' AND k.convalidated""")}
    for facto in FACTOS:
        for dim in ("dw.dim_data", "dw.dim_produto", "dw.dim_loja", "ctl.execucao"):
            assert (facto, dim) in fks, (facto, dim)
    indices = {r[0] for r in q(dw, "SELECT indexname FROM pg_indexes WHERE schemaname = 'dw' AND tablename LIKE 'fact%'")}
    assert {"ix_fact_compra_data", "ix_fact_compra_produto", "ix_fact_compra_loja", "ix_fact_reposicao_data",
            "ix_fact_reposicao_loja", "ix_fact_relatorio_data", "ix_fact_relatorio_loja"} <= indices
    assert um(dw, "SELECT count(*) FROM pg_indexes WHERE schemaname = 'ctl' AND indexname = 'ux_quarentena_problema'") == 1


def test_medidas_com_nomes_distintos_e_nunca_somadas(dw):
    """Talões e relatório sobrepõem-se (~84%): medidas com nomes distintos e nenhum objeto que as some."""
    colunas = {t: {r[0] for r in q(dw, "SELECT column_name FROM information_schema.columns "
                                       "WHERE table_schema = 'dw' AND table_name = :t", t=t)} for t in FACTOS}
    assert "unidades_fidelizadas" in colunas["fact_compra"]
    assert {"unidades_reportadas", "unidades_reportadas_validas"} <= colunas["fact_relatorio_vendas"]
    assert not any("unidades_reportadas" in c for c in colunas["fact_compra"])
    assert not any("fidelizadas" in c for c in colunas["fact_relatorio_vendas"])
    assert all("unidades" not in colunas[t] for t in FACTOS)       # nenhuma medida ambígua "unidades"
    # Fase 6: passa a existir dw.vw_avaliacao_modelo (avaliação de previsões); nenhuma vista lê as duas fontes
    for nome, definicao in q(dw, "SELECT viewname, definition FROM pg_views WHERE schemaname = 'dw'"):
        assert not ("fact_compra" in definicao and "fact_relatorio_vendas" in definicao), nome
        assert not ("unidades_fidelizadas" in definicao and "unidades_reportadas" in definicao), nome


def test_factos_carregados_e_watermarks(dw, ref_principal):
    # Fase 4: passa a existir também o watermark do Google Trends (ver test_fase4_google_trends.py)
    assert FONTES <= set(r[0] for r in q(dw, "SELECT fonte FROM ctl.watermark"))
    for f in FACTOS:
        assert um(dw, f"SELECT count(*) FROM dw.{f}") > 0, f
    wm = dict(q(dw, "SELECT fonte, ultima_data_negocio FROM ctl.watermark"))
    assert wm["origem.compra_cliente"] == um(dw, "SELECT max(data_hora) FROM dw.fact_compra")
    for fonte, facto in (("origem.reposicao", "fact_reposicao"), ("origem.venda_semanal_relatorio", "fact_relatorio_vendas")):
        assert wm[fonte].date() == um(dw, f"SELECT max(d.data) FROM dw.{facto} JOIN dw.dim_data d USING (data_key)")


def test_nenhuma_informacao_posterior_a_data_de_referencia(dw, ref_principal):
    assert violacoes_futuro(dw, ref_principal) == []


def test_reconciliacao_com_a_origem(dw, origem, ref_principal):
    r = {"r": ref_principal}
    # talões: todas as linhas disponíveis menos os duplicados exatos rejeitados (Q03)
    o_linhas, o_unid = q(origem, "SELECT count(*), sum(quantidade) FROM origem.compra_cliente WHERE data_hora < :r", **r)[0]
    dup_linhas, dup_unid = q(origem, """SELECT count(*), coalesce(sum(quantidade), 0) FROM (
        SELECT quantidade, row_number() OVER (PARTITION BY cliente_id, loja_id, produto_id, data_hora, quantidade
                                              ORDER BY linha_id) n
        FROM origem.compra_cliente WHERE data_hora < :r) x WHERE n > 1""", **r)[0]
    assert dup_linhas == 1
    assert q(dw, "SELECT count(*), sum(unidades_fidelizadas) FROM dw.fact_compra")[0] == (o_linhas - dup_linhas, o_unid - dup_unid)
    # reposições: todas as unidades; linhas = chaves distintas (Q04 somada)
    o = q(origem, """SELECT count(DISTINCT (produto_id, loja_id, semana_inicio)), sum(quantidade)
                     FROM origem.reposicao WHERE semana_inicio + 7 <= :r""", **r)[0]
    assert q(dw, "SELECT count(*), sum(unidades_repostas) FROM dw.fact_reposicao")[0] == tuple(o)
    # relatório: unidades líquidas, descontos e preços exatos (via ::text::numeric)
    o = q(origem, """SELECT count(*), sum(v.unidades), sum(greatest(v.unidades, 0)), sum(d.desconto::text::numeric),
                            sum(l.preco_normalizado::text::numeric)
                     FROM origem.venda_semanal_relatorio v JOIN origem.desconto_semanal d USING (produto_id, loja_id, semana_ciclo)
                     JOIN origem.lancamento_produto_loja l USING (produto_id, loja_id)
                     WHERE v.semana_inicio + 7 <= :r""", **r)[0]
    d = q(dw, """SELECT count(*), sum(unidades_reportadas), sum(unidades_reportadas_validas), sum(desconto::text::numeric),
                        sum(preco_normalizado::text::numeric) FROM dw.fact_relatorio_vendas""")[0]
    assert tuple(d) == tuple(o)


def test_indicadores_e_quarentena_na_data_de_referencia(dw, origem, ref_principal):
    r = {"r": ref_principal}
    regras = dict(q(dw, "SELECT regra, count(*) FROM ctl.quarentena GROUP BY regra"))
    # Q01: um registo por semana negativa; o mesmo número de linhas sinalizadas no facto
    negativos = um(origem, "SELECT count(*) FROM origem.venda_semanal_relatorio WHERE unidades < 0 AND semana_inicio + 7 <= :r", **r)
    assert regras.get("Q01", 0) == negativos == um(dw, "SELECT count(*) FROM dw.fact_relatorio_vendas WHERE unidades_negativas")
    # Q02: desconto em falta
    em_falta = um(origem, "SELECT count(*) FROM origem.desconto_semanal WHERE desconto IS NULL AND semana_inicio + 7 <= :r", **r)
    assert regras.get("Q02", 0) == em_falta == um(dw, "SELECT count(*) FROM dw.fact_relatorio_vendas WHERE desconto_em_falta")
    # Q03 e Q04: o duplicado do talão e a chave repetida das reposições (somada: 1 + 8 = 9)
    assert regras["Q03"] == 1 and regras["Q04"] == 1
    assert q(dw, "SELECT chave_origem FROM ctl.quarentena WHERE regra = 'Q04'") == [("3848|19|2019-W27",)]
    assert q(dw, """SELECT unidades_repostas, n_linhas_origem FROM dw.fact_reposicao f
                    JOIN dw.dim_produto p USING (produto_key) JOIN dw.dim_loja l USING (loja_key)
                    WHERE p.produto_id = 3848 AND l.loja_id = 19 AND f.chave_duplicada""") == [(9, 2)]
    dup = int(q(dw, "SELECT chave_origem FROM ctl.quarentena WHERE regra = 'Q03'")[0][0])
    assert um(dw, "SELECT count(*) FROM dw.fact_compra WHERE linha_id = :l", l=dup) == 0
    # Q05: um registo por cliente anómalo; todas as linhas desses clientes sinalizadas
    assert {int(r_[0]) for r_ in q(dw, "SELECT chave_origem FROM ctl.quarentena WHERE regra = 'Q05'")} == set(CLIENTES_ANOMALOS)
    assert um(dw, "SELECT count(*) FROM dw.fact_compra WHERE cliente_anomalo") == \
        um(origem, "SELECT count(*) FROM origem.compra_cliente WHERE cliente_id = ANY(:c) AND data_hora < :r",
           c=list(CLIENTES_ANOMALOS), **r)
    assert um(dw, "SELECT count(*) FROM dw.fact_compra WHERE cliente_desconhecido") == \
        um(origem, "SELECT count(*) FROM origem.compra_cliente WHERE cliente_id = 0 AND data_hora < :r", **r)
    # Q06: só aparece se a referência ultrapassar 2020-02-24; Q08: nenhuma chave sem dimensão
    fora = um(dw, "SELECT count(*) FROM dw.fact_compra WHERE fora_periodo")
    assert (fora > 0) == (ref_principal > INICIO_FORA) and (regras.get("Q06", 0) > 0) == (fora > 0)
    assert regras.get("Q08", 0) == 0


def test_quarentena_com_identidade_estavel(dw):
    assert um(dw, "SELECT count(*) FROM (SELECT 1 FROM ctl.quarentena GROUP BY regra, fonte, chave_origem "
                  "HAVING count(*) > 1) x") == 0
    assert um(dw, "SELECT count(*) FROM ctl.quarentena q WHERE NOT EXISTS "
                  "(SELECT 1 FROM ctl.quarentena_detecao d WHERE d.quarentena_id = q.quarentena_id)") == 0
    assert um(dw, "SELECT count(*) FROM ctl.quarentena WHERE regra = 'Q07'") == 222
    # cada execução da etapa dimensoes deteta os 222 produtos sem atributos (histórico preservado)
    assert um(dw, "SELECT count(*) FROM ctl.quarentena_detecao d JOIN ctl.quarentena q USING (quarentena_id) "
                  "WHERE q.regra = 'Q07'") == 222 * um(dw, "SELECT count(*) FROM ctl.execucao WHERE etapa = 'dimensoes' "
                                                          "AND estado = 'sucesso'")


def test_raw_guarda_so_incrementos(dw):
    assert um(dw, "SELECT count(*) - count(DISTINCT linha_id) FROM raw.compra_cliente") == 0
    assert um(dw, "SELECT count(*) - count(DISTINCT reposicao_id) FROM raw.reposicao") == 0
    assert um(dw, "SELECT count(*) - count(DISTINCT (produto_id, loja_id, semana_ciclo)) FROM raw.venda_semanal_relatorio") == 0
    # dados estáticos: nenhuma versão igual à anterior da mesma chave (só se grava o que mudou)
    for tabela, chave, colunas in (("raw.produto", "produto_id", "estacao, categoria, cor, tecido, atributos_conhecidos"),
                                   ("raw.loja", "loja_id", "loja_id"),
                                   ("raw.lancamento_produto_loja", "produto_id, loja_id", "preco_normalizado")):
        # (as cópias por execução gravadas na Fase 2, antes do 06, ficam como histórico)
        repetidas = um(dw, f"""SELECT count(*) FROM (
            SELECT ({colunas}) IS NOT DISTINCT FROM lag(({colunas})) OVER w AS igual, execucao_id
            FROM {tabela} WINDOW w AS (PARTITION BY {chave} ORDER BY execucao_id)) x
            WHERE igual AND execucao_id IN (SELECT e.execucao_id FROM ctl.execucao e
                                            JOIN ctl.script_sql s ON s.nome = '06_factos_internos.sql'
                                            WHERE e.inicio >= s.aplicado_em)""")
        assert repetidas == 0, tabela


def test_execucoes_registadas(dw, ref_principal):
    for f in FACTOS:
        linhas = q(dw, "SELECT estado, data_referencia, modo FROM ctl.execucao WHERE etapa = :e AND estado = 'sucesso' "
                       "ORDER BY execucao_id", e=f)
        assert linhas and linhas[0][2] == "inicial" and linhas[-1][1] == ref_principal, f
    assert um(dw, "SELECT count(*) FROM ctl.execucao WHERE estado = 'em_curso'") == 0


def test_origem_continua_intacta(origem):
    contagens = dict(q(origem, """SELECT 'compra', count(*) FROM origem.compra_cliente UNION ALL
                                  SELECT 'reposicao', count(*) FROM origem.reposicao UNION ALL
                                  SELECT 'venda', count(*) FROM origem.venda_semanal_relatorio UNION ALL
                                  SELECT 'desconto', count(*) FROM origem.desconto_semanal UNION ALL
                                  SELECT 'importacao', count(*) FROM origem.importacao"""))
    assert contagens == {"compra": 3_184_162, "reposicao": 949_766, "venda": 1_282_200, "desconto": 1_282_200,
                         "importacao": 4}
    assert um(origem, "SELECT sum(quantidade) FROM origem.compra_cliente") == 3_232_399
    assert um(origem, "SELECT sum(quantidade) FROM origem.reposicao") == 4_943_230
    assert um(origem, "SELECT sum(unidades) FROM origem.venda_semanal_relatorio") == 1_599_100


def test_reexecucao_a_mesma_data_e_idempotente(dw, ref_principal):
    """Repetir a carga incremental com a mesma data de referência não altera nem duplica nada."""
    antes = (estado_factos(dw), estado_controlo(dw))
    linhagem = {f: um(dw, f"SELECT sum(execucao_id::numeric) FROM dw.{f}") for f in FACTOS}
    n_exec = um(dw, "SELECT max(execucao_id) FROM ctl.execucao")
    resumo = etapa_factos_internos(ref_principal, "incremental")
    assert all(resumo[f"{f}.facto"] == 0 and resumo[f"{f}.raw"] == 0 for f in FACTOS)
    assert (estado_factos(dw), estado_controlo(dw)) == antes
    assert {f: um(dw, f"SELECT sum(execucao_id::numeric) FROM dw.{f}") for f in FACTOS} == linhagem
    novas = q(dw, "SELECT etapa, estado, linhas_carregadas FROM ctl.execucao WHERE execucao_id > :n AND etapa LIKE 'fact%'", n=n_exec)
    assert sorted(novas) == sorted((f, "sucesso", 0) for f in FACTOS)


# ====================================================================== 2. bases temporárias
# Sequência incremental: inicial, uma referência a meio da semana (semana ainda por terminar),
# 12 cargas semanais, saltos maiores e a passagem pelo início do período fora de análise.
SEQUENCIA_A = ([date(2017, 3, 6), date(2017, 3, 8)]
               + [date(2017, 3, 13) + timedelta(weeks=k) for k in range(12)]
               + [date(2019, 7, 3), date(2020, 2, 24), date(2020, 2, 26), date(2020, 3, 2), REF_FINAL])


@pytest.fixture(scope="module")
def dw_completo():
    """Carga ÚNICA (modo inicial) até REF_FINAL: todo o histórico das fontes internas."""
    base = DwTemporario("visuelle_dw_teste_f3_unica")
    try:
        etapa_factos_internos(REF_FINAL, "inicial", base.cfg)
        yield base
    finally:
        base.apagar()


@pytest.fixture(scope="module")
def dw_incremental():
    """Carga inicial seguida de N cargas incrementais até REF_FINAL; regista violações a cada passo."""
    base = DwTemporario("visuelle_dw_teste_f3_incremental")
    base.violacoes = {}
    try:
        for i, ref in enumerate(SEQUENCIA_A):
            etapa_factos_internos(ref, "inicial" if i == 0 else "incremental", base.cfg)
            base.violacoes[ref] = violacoes_futuro(base.engine, ref)
        yield base
    finally:
        base.apagar()


@pytest.mark.completo
def test_carga_completa_reconcilia_com_a_origem(dw_completo, origem):
    e = dw_completo.engine
    assert q(e, "SELECT count(*), sum(unidades_fidelizadas) FROM dw.fact_compra")[0] == \
        (3_184_162 - 1, 3_232_399 - um(origem, """SELECT b.quantidade FROM origem.compra_cliente a JOIN origem.compra_cliente b
            USING (cliente_id, loja_id, produto_id, data_hora, quantidade) WHERE a.linha_id < b.linha_id"""))
    assert q(e, "SELECT count(*), sum(unidades_repostas) FROM dw.fact_reposicao")[0] == (949_766 - 1, 4_943_230)
    assert q(e, "SELECT count(*), sum(unidades_reportadas), sum(unidades_reportadas_validas) FROM dw.fact_relatorio_vendas")[0] == \
        (1_282_200, 1_599_100, 1_599_100 + 3_445)
    o = q(origem, """SELECT sum(d.desconto::text::numeric), sum(l.preco_normalizado::text::numeric)
                     FROM origem.desconto_semanal d JOIN origem.lancamento_produto_loja l USING (produto_id, loja_id)""")[0]
    assert q(e, "SELECT sum(desconto::text::numeric), sum(preco_normalizado::text::numeric) FROM dw.fact_relatorio_vendas")[0] == o
    # raw guarda exatamente o que foi extraído (uma vez)
    assert um(e, "SELECT count(*) FROM raw.compra_cliente") == 3_184_162
    assert um(e, "SELECT count(*) FROM raw.reposicao") == 949_766
    assert um(e, "SELECT count(*) FROM raw.lancamento_produto_loja") == 106_850


@pytest.mark.completo
def test_carga_completa_quarentena_e_indicadores(dw_completo, origem):
    e = dw_completo.engine
    regras = dict(q(e, "SELECT regra, count(*) FROM ctl.quarentena GROUP BY regra"))
    assert {k: regras[k] for k in ("Q01", "Q02", "Q03", "Q04", "Q05", "Q07")} == \
        {"Q01": 3_386, "Q02": 1, "Q03": 1, "Q04": 1, "Q05": 3, "Q07": 222}
    assert regras.get("Q08", 0) == 0
    assert um(e, "SELECT count(*) FROM dw.fact_relatorio_vendas WHERE unidades_negativas") == 3_386
    assert um(e, "SELECT count(*) FROM dw.fact_relatorio_vendas WHERE desconto_em_falta") == 1
    assert um(e, "SELECT count(*) FROM dw.fact_compra WHERE cliente_anomalo") == 34_346 + 12_367 + 9_196 == 55_909
    assert um(e, "SELECT count(*) FROM dw.fact_compra WHERE cliente_desconhecido") == 1
    # Q06: indicador linha a linha e um registo por semana fora do período
    assert um(e, "SELECT count(*) FROM dw.fact_compra WHERE fora_periodo") == \
        um(origem, "SELECT count(*) FROM origem.compra_cliente WHERE data_hora >= '2020-02-24'") == 33_477
    assert um(e, "SELECT sum(n_linhas_origem) FROM dw.fact_reposicao WHERE fora_periodo") == 10_087
    semanas = {r[0] for r in q(e, "SELECT chave_origem FROM ctl.quarentena WHERE regra = 'Q06' AND fonte = 'origem.compra_cliente'")}
    assert semanas == {r[0].isoformat() for r in q(e, """SELECT DISTINCT d.inicio_semana FROM dw.fact_compra f
                                                           JOIN dw.dim_data d USING (data_key) WHERE f.fora_periodo""")}
    assert um(e, "SELECT count(*) FROM ctl.quarentena WHERE regra = 'Q06' AND fonte = 'origem.reposicao'") == \
        um(e, "SELECT count(DISTINCT data_key) FROM dw.fact_reposicao WHERE fora_periodo")


@pytest.mark.completo
def test_nenhum_passo_incremental_carrega_informacao_futura(dw_incremental):
    assert len(dw_incremental.violacoes) == len(SEQUENCIA_A)
    assert {ref: v for ref, v in dw_incremental.violacoes.items() if v} == {}


@pytest.mark.completo
def test_equivalencia_incremental_vs_carga_unica(dw_incremental, dw_completo):
    """Inicial + N incrementais até REF_FINAL = uma única carga até REF_FINAL (factos, watermarks, quarentena, raw)."""
    a, b = dw_incremental.engine, dw_completo.engine
    assert estado_factos(a) == estado_factos(b)
    assert estado_controlo(a) == estado_controlo(b)
    # registos em quarentena: mesmas identidades (o registo guarda a 1.ª deteção, que pode ser parcial)
    assert set(q(a, "SELECT regra, fonte, chave_origem FROM ctl.quarentena")) == \
        set(q(b, "SELECT regra, fonte, chave_origem FROM ctl.quarentena"))
    # todas as execuções da sequência terminaram com sucesso, uma por fonte e por data de referência
    n = um(a, "SELECT count(*) FROM ctl.execucao WHERE etapa LIKE 'fact%' AND estado = 'sucesso'")
    assert n == 3 * len(SEQUENCIA_A)
    # histórico de deteções: um problema visto em várias execuções fica uma só vez em ctl.quarentena
    # (Q07: em cada execução das dimensões; Q06: a semana de 2020-02-24 chega em dois incrementos)
    assert um(a, "SELECT count(*) FROM ctl.quarentena_detecao d JOIN ctl.quarentena q USING (quarentena_id) "
                 "WHERE q.regra = 'Q07'") == 222 * len(SEQUENCIA_A)
    assert um(a, """SELECT count(*) FROM ctl.quarentena_detecao d JOIN ctl.quarentena q USING (quarentena_id)
                    WHERE q.regra = 'Q06' AND q.fonte = 'origem.compra_cliente' AND q.chave_origem = '2020-02-24'""") == 2
    assert um(b, """SELECT count(*) FROM ctl.quarentena_detecao d JOIN ctl.quarentena q USING (quarentena_id)
                    WHERE q.regra = 'Q06' AND q.fonte = 'origem.compra_cliente' AND q.chave_origem = '2020-02-24'""") == 1


# ---------------------------------------------------------------------- equivalência rápida
# Período curto (marcador normal): inicial, referência a meio da semana, 8 cargas semanais e um salto.
SEQUENCIA_CURTA = ([date(2017, 3, 6), date(2017, 3, 8)]
                   + [date(2017, 3, 13) + timedelta(weeks=k) for k in range(8)] + [date(2017, 6, 5)])


def test_equivalencia_incremental_vs_carga_unica_periodo_curto():
    unica = DwTemporario("visuelle_dw_teste_f3_curta_unica")
    incremental = DwTemporario("visuelle_dw_teste_f3_curta_incremental")
    try:
        etapa_factos_internos(SEQUENCIA_CURTA[-1], "inicial", unica.cfg)
        for i, ref in enumerate(SEQUENCIA_CURTA):
            etapa_factos_internos(ref, "inicial" if i == 0 else "incremental", incremental.cfg)
            assert violacoes_futuro(incremental.engine, ref) == [], ref
        assert estado_factos(incremental.engine) == estado_factos(unica.engine)
        assert estado_controlo(incremental.engine) == estado_controlo(unica.engine)
        assert all(estado_factos(unica.engine)[f][0] > 0 for f in FACTOS)
    finally:
        unica.apagar()
        incremental.apagar()


@pytest.fixture()
def dw_pequeno():
    base = DwTemporario("visuelle_dw_teste_f3_pequeno")
    try:
        yield base
    finally:
        base.apagar()


def test_modos_recusados_nao_alteram_nada(dw_pequeno):
    e, cfg = dw_pequeno.engine, dw_pequeno.cfg
    with pytest.raises(CargaRecusada):                       # incremental sem carga inicial
        etapa_factos_internos(date(2017, 3, 6), "incremental", cfg)
    assert um(e, "SELECT count(*) FROM ctl.execucao") == 0
    etapa_factos_internos(date(2017, 3, 6), "inicial", cfg)
    antes = (estado_factos(e), estado_controlo(e), um(e, "SELECT count(*) FROM ctl.execucao"))
    with pytest.raises(CargaRecusada):                       # segunda carga inicial
        etapa_factos_internos(date(2017, 3, 13), "inicial", cfg)
    with pytest.raises(CargaRecusada):                       # data de referência a recuar
        etapa_factos_internos(date(2017, 3, 1), "incremental", cfg)
    assert (estado_factos(e), estado_controlo(e), um(e, "SELECT count(*) FROM ctl.execucao")) == antes


def test_falha_simulada_nao_deixa_factos_nem_watermark(dw_pequeno, origem):
    e, cfg = dw_pequeno.engine, dw_pequeno.cfg
    etapa_factos_internos(date(2017, 3, 6), "inicial", cfg)
    antes = (estado_factos(e), estado_controlo(e), um(e, "SELECT count(*) FROM ctl.quarentena_detecao"))
    fonte = FONTES_INTERNAS[0]

    def falhar(conn):
        assert um_conn(conn, "SELECT count(*) FROM dw.fact_compra") > antes[0]["fact_compra"][0]  # o facto já foi escrito
        raise RuntimeError("falha simulada depois da carga do facto")

    with pytest.raises(RuntimeError, match="falha simulada"):
        carregar_fonte(fonte, "incremental", date(2017, 4, 3), cfg, apos_carga=falhar)
    assert (estado_factos(e), estado_controlo(e), um(e, "SELECT count(*) FROM ctl.quarentena_detecao")) == antes
    falha = q(e, "SELECT execucao_id, estado FROM ctl.execucao WHERE etapa = 'fact_compra' ORDER BY execucao_id DESC LIMIT 1")[0]
    assert falha[1] == "falha"
    assert um(e, "SELECT count(*) FROM ctl.erro WHERE execucao_id = :i", i=falha[0]) == 1
    # a execução seguinte repete o mesmo lote e fica igual a uma carga sem falha
    carregar_fonte(fonte, "incremental", date(2017, 4, 3), cfg)
    assert violacoes_futuro(e, date(2017, 4, 3)) == []
    assert um(e, "SELECT max(data_hora) FROM dw.fact_compra") < datetime(2017, 4, 3)
    assert um(e, "SELECT count(*) FROM dw.fact_compra") == um(e, "SELECT count(*) FROM raw.compra_cliente") == \
        um(origem, "SELECT count(*) FROM origem.compra_cliente WHERE data_hora < '2017-04-03'")


def um_conn(conn, sql, **p):
    return conn.execute(text(sql), p).scalar_one()


# ---------------------------------------------------------------- retoma de cargas interrompidas (decisão I75)
REF_RETOMA = date(2017, 4, 3)


def _falhar_na_fonte(monkeypatch, indice: int) -> None:
    """Faz a fonte `indice` falhar na transformação (depois de as anteriores terem sido confirmadas)."""
    import src.main_etl as etl

    def rebentar(_dados):
        raise RuntimeError(f"falha simulada em {FONTES_INTERNAS[indice].nome}")
    fontes = list(FONTES_INTERNAS)
    fontes[indice] = dataclasses.replace(fontes[indice], transformar=rebentar)
    monkeypatch.setattr(etl, "FONTES_INTERNAS", tuple(fontes))


def _rasto_da_fonte(engine, fonte) -> dict:
    """Tudo o que a carga de uma fonte deixa no DW: facto (com linhagem), raw, watermark e execuções."""
    raw = dict(fonte.raw)[fonte.raw[0][0]]
    return {
        "facto": estado_factos(engine)[fonte.etapa],
        "linhagem": q(engine, f"SELECT execucao_id, count(*) FROM {fonte.facto} GROUP BY 1 ORDER BY 1"),
        "raw": q(engine, f"SELECT execucao_id, count(*) FROM {raw} GROUP BY 1 ORDER BY 1"),
        "watermark": q(engine, "SELECT ultima_data_negocio, data_referencia, execucao_id FROM ctl.watermark "
                               "WHERE fonte = :f", f=fonte.nome),
        "execucoes": q(engine, "SELECT execucao_id, estado FROM ctl.execucao WHERE etapa = :e ORDER BY 1",
                       e=fonte.etapa),
        "detecoes": um(engine, "SELECT count(*) FROM ctl.quarentena_detecao d JOIN ctl.quarentena p "
                               "USING (quarentena_id) WHERE p.fonte = :f", f=fonte.nome),
    }


def _qualidade(engine) -> dict:
    return {tuple(r[:2]): r[2] for r in q(engine, "SELECT regra, fonte, count(*) FROM ctl.quarentena GROUP BY 1, 2")}


def test_retoma_da_carga_inicial_interrompida(monkeypatch):
    """Falha na 2.ª fonte durante a carga inicial; repetir --modo inicial à mesma data completa a etapa,
    sem reprocessar a fonte já concluída, e o resultado é igual ao de uma carga inicial sem falhas."""
    retomada = DwTemporario("visuelle_dw_teste_f3_retoma")
    sem_falha = DwTemporario("visuelle_dw_teste_f3_retoma_ref")
    taloes = FONTES_INTERNAS[0]
    try:
        e = retomada.engine
        _falhar_na_fonte(monkeypatch, 1)
        with pytest.raises(RuntimeError, match="falha simulada"):
            etapa_factos_internos(REF_RETOMA, "inicial", retomada.cfg)
        monkeypatch.undo()
        # estado depois da falha: talões confirmados; reposições desfeitas; relatório não processado
        assert {r[0] for r in q(e, "SELECT fonte FROM ctl.watermark")} == {taloes.nome}
        assert estado_factos(e)["fact_reposicao"][0] == estado_factos(e)["fact_relatorio_vendas"][0] == 0
        assert [r[1] for r in q(e, "SELECT etapa, estado FROM ctl.execucao WHERE etapa = 'fact_reposicao'")] == ["falha"]
        assert um(e, "SELECT count(*) FROM ctl.execucao WHERE etapa = 'fact_relatorio_vendas'") == 0
        antes = _rasto_da_fonte(e, taloes)
        assert antes["facto"][0] > 0

        # o modo incremental continua recusado (faltam cargas iniciais) e não escreve nada
        n_exec = um(e, "SELECT count(*) FROM ctl.execucao")
        with pytest.raises(CargaRecusada, match="retoma"):
            etapa_factos_internos(REF_RETOMA, "incremental", retomada.cfg)
        assert um(e, "SELECT count(*) FROM ctl.execucao") == n_exec

        # retoma: repetir a carga inicial à mesma data
        resumo = etapa_factos_internos(REF_RETOMA, "inicial", retomada.cfg)
        assert resumo["fact_compra.ja_concluida"] == 1
        assert "fact_compra.facto" not in resumo
        assert resumo["fact_reposicao.facto"] > 0 and resumo["fact_relatorio_vendas.facto"] > 0
        # a fonte já concluída não foi reprocessada: facto, linhagem, raw, watermark, execuções e deteções iguais
        assert _rasto_da_fonte(e, taloes) == antes

        # resultado final = carga inicial sem falhas (linhas, quantidades, chaves naturais, indicadores,
        # watermarks, raw, quarentena) e sem informação futura
        etapa_factos_internos(REF_RETOMA, "inicial", sem_falha.cfg)
        r = sem_falha.engine
        assert estado_factos(e) == estado_factos(r)
        assert estado_controlo(e) == estado_controlo(r)
        assert _qualidade(e) == _qualidade(r)
        chaves = "SELECT produto_id, produto_key FROM dw.dim_produto ORDER BY 1"
        assert q(e, chaves) == q(r, chaves)
        assert all(estado_factos(e)[f][0] > 0 for f in FACTOS)
        assert violacoes_futuro(e, REF_RETOMA) == []
        assert um(e, "SELECT count(*) FROM ctl.execucao WHERE estado = 'em_curso'") == 0

        # etapa concluída: uma nova carga inicial volta a ser recusada, à mesma data ou a outra
        rasto = (estado_factos(e), estado_controlo(e), um(e, "SELECT count(*) FROM ctl.execucao"))
        for ref in (REF_RETOMA, REF_RETOMA + timedelta(days=7)):
            with pytest.raises(CargaRecusada):
                etapa_factos_internos(ref, "inicial", retomada.cfg)
        assert (estado_factos(e), estado_controlo(e), um(e, "SELECT count(*) FROM ctl.execucao")) == rasto
    finally:
        retomada.apagar()
        sem_falha.apagar()


def test_retoma_recusa_estados_inconsistentes(dw_pequeno, monkeypatch):
    e, cfg = dw_pequeno.engine, dw_pequeno.cfg
    _falhar_na_fonte(monkeypatch, 2)              # talões e reposições concluídos; relatório em falha
    with pytest.raises(RuntimeError, match="falha simulada"):
        etapa_factos_internos(REF_RETOMA, "inicial", cfg)
    monkeypatch.undo()

    def foto():
        return estado_factos(e), estado_controlo(e), um(e, "SELECT count(*) FROM ctl.execucao")

    antes = foto()
    # retoma com outra data de referência (mais tarde ou mais cedo): recusada
    for ref in (REF_RETOMA + timedelta(days=7), REF_RETOMA - timedelta(days=7)):
        with pytest.raises(CargaRecusada, match="outra data de referência"):
            etapa_factos_internos(ref, "inicial", cfg)
    assert foto() == antes
    # uma fonte com dados no facto e sem watermark, ao lado de outra concluída: recusado em qualquer modo
    with e.begin() as c:
        c.execute(text("DELETE FROM ctl.watermark WHERE fonte = :f"), {"f": FONTES_INTERNAS[1].nome})
    antes = foto()
    with pytest.raises(CargaRecusada, match="inconsistente"):
        etapa_factos_internos(REF_RETOMA, "inicial", cfg)
    with pytest.raises(CargaRecusada):
        etapa_factos_internos(REF_RETOMA, "incremental", cfg)
    assert foto() == antes
    # nenhuma fonte com watermark mas factos com dados: recusado (regra anterior da carga inicial)
    with e.begin() as c:
        c.execute(text("DELETE FROM ctl.watermark WHERE fonte = :f"), {"f": FONTES_INTERNAS[0].nome})
    antes = foto()
    with pytest.raises(CargaRecusada, match="já existe uma carga"):
        etapa_factos_internos(REF_RETOMA, "inicial", cfg)
    assert foto() == antes
    # modo desconhecido continua a ser rejeitado
    with pytest.raises(ValueError):
        etapa_factos_internos(REF_RETOMA, "parcial", cfg)


def test_retoma_de_carga_incremental_interrompida(monkeypatch):
    """Falha na 2.ª fonte numa carga incremental; repetir --modo incremental completa a etapa (comportamento
    anterior, mantido) e o resultado é igual ao de uma carga única à mesma data."""
    incremental = DwTemporario("visuelle_dw_teste_f3_retoma_inc")
    unica = DwTemporario("visuelle_dw_teste_f3_retoma_inc_ref")
    try:
        e = incremental.engine
        etapa_factos_internos(date(2017, 3, 6), "inicial", incremental.cfg)
        _falhar_na_fonte(monkeypatch, 1)
        with pytest.raises(RuntimeError, match="falha simulada"):
            etapa_factos_internos(REF_RETOMA, "incremental", incremental.cfg)
        monkeypatch.undo()
        refs = {r[0]: r[1] for r in q(e, "SELECT fonte, data_referencia FROM ctl.watermark")}
        assert refs[FONTES_INTERNAS[0].nome] == REF_RETOMA
        assert refs[FONTES_INTERNAS[1].nome] == refs[FONTES_INTERNAS[2].nome] == date(2017, 3, 6)
        etapa_factos_internos(REF_RETOMA, "incremental", incremental.cfg)
        etapa_factos_internos(REF_RETOMA, "inicial", unica.cfg)
        assert estado_factos(e) == estado_factos(unica.engine)
        assert estado_controlo(e) == estado_controlo(unica.engine)
        assert violacoes_futuro(e, REF_RETOMA) == []
    finally:
        incremental.apagar()
        unica.apagar()


def test_atualizar_dw_da_fase2_consolida_quarentena():
    """Migração do DW da Fase 2 (--atualizar): aplica só o 06, preserva o histórico e remove repetições."""
    base = DwTemporario("visuelle_dw_teste_f3_migracao", ficheiros=FICHEIROS_FASE2)
    try:
        e = base.engine
        with e.begin() as c:   # o DW da Fase 2 foi criado antes de existir o registo dos scripts
            c.execute(text("DROP TABLE ctl.script_sql"))
        with e.begin() as c:   # estado típico da Fase 2: os mesmos 3 problemas Q07 em duas execuções
            ids = [c.execute(text("INSERT INTO ctl.execucao (processo, etapa, modo, estado, fim) "
                                  "VALUES ('etl', 'dimensoes', 'completo', 'sucesso', now()) RETURNING execucao_id")).scalar_one()
                   for _ in range(2)]
            for i in ids:
                for p in (1, 2, 3):
                    c.execute(text("INSERT INTO ctl.quarentena (execucao_id, regra, fonte, tabela_destino, chave_origem, registo) "
                                   "VALUES (:i, 'Q07', 'origem.produto', 'dw.dim_produto', :p, '{}')"), {"i": i, "p": f"teste{p}"})
        # Fases 4 a 7: a atualização de um DW da Fase 2 aplica todos os ficheiros seguintes (06 a 11)
        assert atualizar(base.cfg) == list(FICHEIROS_SQL[len(FICHEIROS_FASE2):])
        assert atualizar(base.cfg) == []                                 # segunda vez: nada a aplicar
        assert q(e, "SELECT chave_origem, execucao_id, ultima_execucao_id FROM ctl.quarentena ORDER BY 1") == \
            [(f"teste{p}", ids[0], ids[1]) for p in (1, 2, 3)]
        assert um(e, "SELECT count(*) FROM ctl.quarentena_detecao") == 6
        assert dict(q(e, "SELECT nome, modo FROM ctl.script_sql")) == \
            {**{f: "pre_existente" for f in FICHEIROS_FASE2},
             **{f: "atualizacao" for f in FICHEIROS_SQL[len(FICHEIROS_FASE2):]}}
        # depois da migração, a etapa das dimensões deteta os 222 produtos sem repetir registos
        etapa_dimensoes(date(2020, 2, 24), base.cfg)
        etapa_dimensoes(date(2020, 2, 24), base.cfg)
        assert um(e, "SELECT count(*) FROM ctl.quarentena WHERE regra = 'Q07'") == 3 + 222
        assert um(e, "SELECT count(*) FROM raw.produto") == 5_577          # a 2.ª execução não repete o catálogo
    finally:
        base.apagar()
