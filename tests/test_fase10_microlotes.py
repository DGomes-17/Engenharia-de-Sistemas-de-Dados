"""Fase 10 — velocidade emulada em micro-lotes (decisão D-02, ADR-0005).

1. Unitários (marcador `unitario`): calendário dos lotes, datas aceites, etapas de análise, recusa das bases
   principais e especificação da dashboard da demonstração. Não precisam das bases nem do .env.
2. Integração (`integracao`, `lento`, ~9 min): numa base TEMPORÁRIA no servidor do DW
   (`visuelle_dw_teste_microlotes`, criada e apagada pelo teste; nunca toca no DW principal nem na origem),
   preparação a 2019-02-04 só com as tendências e 2 micro-lotes. Verifica que:
   * os watermarks avançam uma semana por lote e nunca passam a data de referência;
   * cada passo de cada lote fica com uma execução «sucesso»;
   * repetir o último lote não muda os factos (idempotência);
   * o DW principal fica igual.
"""
from __future__ import annotations

from datetime import date, timedelta

import pytest
from sqlalchemy import text

from src.config import carregar_config
from src.main_microlotes import (BASE_DEMO, INICIO_MINIMO, REFERENCIA_MAXIMA, MicroloteRecusado, avancar, calendario,
                                 config_demo, etapas_analise, executar_lote, preparar, validar_referencia)
from src.utils.bd import criar_engine

ENV = {"ORIGEM_DB": "visuelle_origem", "ORIGEM_USER": "origem", "ORIGEM_PASSWORD": "origem",
       "ORIGEM_HOST": "localhost", "ORIGEM_PORT": "5434", "DW_DB": "visuelle_dw", "DW_USER": "dw",
       "DW_PASSWORD": "dw", "DW_HOST": "localhost", "DW_PORT": "5433", "DADOS_ORIGEM_DIR": "../visuelle2/visuelle2"}
SEMANALS = ("origem.reposicao", "origem.venda_semanal_relatorio", "gtrends.vis2_gtrends_data")


# ====================================================================== 1. unitários
@pytest.mark.unitario
def test_calendario_avanca_uma_semana_por_lote():
    assert calendario(date(2019, 10, 7), 3) == [date(2019, 10, 14), date(2019, 10, 21), date(2019, 10, 28)]


@pytest.mark.unitario
@pytest.mark.parametrize("atual, semanas", [(date(2019, 10, 7), 0), (REFERENCIA_MAXIMA - timedelta(weeks=1), 2)])
def test_calendario_recusa_zero_semanas_e_o_fim_do_periodo(atual, semanas):
    with pytest.raises(MicroloteRecusado):
        calendario(atual, semanas)


@pytest.mark.unitario
@pytest.mark.parametrize("ref, aceite", [
    (date(2019, 10, 7), True), (INICIO_MINIMO, True), (REFERENCIA_MAXIMA, True),
    (date(2019, 10, 8), False),                       # terça-feira
    (INICIO_MINIMO - timedelta(weeks=1), False),      # antes dos cortes de 2019 da deteção e da previsão
    (REFERENCIA_MAXIMA + timedelta(weeks=1), False),  # depois do período de análise
])
def test_referencias_aceites(ref, aceite):
    if aceite:
        assert validar_referencia(ref) == ref
    else:
        with pytest.raises(MicroloteRecusado):
            validar_referencia(ref)


@pytest.mark.unitario
def test_etapas_de_analise_na_ordem_da_analise():
    assert etapas_analise("nenhuma") == ()
    assert etapas_analise("todas") == ("tendencias", "deteccao", "sensibilidade", "previsao")
    assert etapas_analise(" deteccao, tendencias ") == ("tendencias", "deteccao")
    for invalido in ("previsao", "xpto", ","):
        with pytest.raises(MicroloteRecusado):
            etapas_analise(invalido)


@pytest.mark.unitario
def test_so_corre_numa_base_de_demonstracao():
    cfg = carregar_config(ENV)
    for principal in (cfg.dw.nome, cfg.origem.nome, "metabase_app", "postgres", "template1", "outra_base"):
        with pytest.raises(MicroloteRecusado):
            config_demo(cfg, principal)
    assert config_demo(cfg, "visuelle_dw_teste_microlotes").dw.nome == "visuelle_dw_teste_microlotes"
    demo = config_demo(cfg)
    assert demo.dw.nome == BASE_DEMO and demo.dw.porta == cfg.dw.porta and demo.origem == cfg.origem


@pytest.mark.unitario
def test_dashboard_da_demonstracao_reutiliza_consultas_e_fica_fora_dos_seis():
    from src.metabase.consultas import ler_consultas
    from src.metabase.dashboards import DASHBOARD_DEMO, DASHBOARDS, FILTROS

    consultas = ler_consultas()
    assert DASHBOARD_DEMO not in DASHBOARDS
    ocupadas = set()
    for c in DASHBOARD_DEMO["cartoes"]:
        assert 0 <= c["col"] and c["col"] + c["size_x"] <= 24
        celulas = {(r, k) for r in range(c["row"], c["row"] + c["size_y"]) for k in range(c["col"], c["col"] + c["size_x"])}
        assert not celulas & ocupadas, c.get("chave")
        ocupadas |= celulas
        if "chave" in c:
            q = consultas[c["chave"]]                     # nenhuma consulta nova
            assert set(c["filtros"]) <= set(DASHBOARD_DEMO["filtros"])
            ligadas = {FILTROS[f].get("variavel", f) for f in c["filtros"]}
            assert set(q.obrigatorias) <= ligadas, (c["chave"], q.obrigatorias)


# ====================================================================== 2. integração
NOME_TESTE = "visuelle_dw_teste_microlotes"


def _um(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar_one()


def _estado_factos(engine) -> dict:
    consultas = {
        "fact_compra": "SELECT count(*), sum(unidades_fidelizadas) FROM dw.fact_compra",
        "fact_reposicao": "SELECT count(*), sum(unidades_repostas) FROM dw.fact_reposicao",
        "fact_relatorio_vendas": "SELECT count(*), sum(unidades_reportadas) FROM dw.fact_relatorio_vendas",
        "fact_interesse_pesquisa": "SELECT count(*), sum(indice_interesse) FROM dw.fact_interesse_pesquisa",
        "fact_tendencia_atributo": """SELECT count(*), sum(hashtextextended(concat_ws('|', atributo_key, data_key,
                                      intensidade::text, zscore_anomalia::text, alerta), 0)::numeric)
                                      FROM dw.fact_tendencia_atributo""",
    }
    with engine.connect() as c:
        return {n: tuple(c.execute(text(s)).one()) for n, s in consultas.items()}


@pytest.fixture(scope="module")
def demo():
    cfg_principal = carregar_config()
    cfg = config_demo(cfg_principal, NOME_TESTE)
    principal = criar_engine(cfg_principal.dw)
    antes = (_um(principal, "SELECT count(*) FROM ctl.execucao"), _estado_factos(principal))
    preparacao = preparar(cfg_principal, cfg, INICIO_MINIMO, recriar=True, etapas=("tendencias",))
    lotes = avancar(cfg, 2, ("tendencias",))
    engine = criar_engine(cfg.dw)
    yield {"cfg": cfg, "engine": engine, "preparacao": preparacao, "lotes": lotes, "principal": principal,
           "antes_principal": antes}
    engine.dispose()
    principal.dispose()
    admin = criar_engine(cfg_principal.dw, isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text(f'DROP DATABASE IF EXISTS "{NOME_TESTE}" WITH (FORCE)'))
    admin.dispose()


@pytest.mark.integracao
@pytest.mark.lento
def test_watermarks_avancam_uma_semana_por_lote_sem_passar_a_referencia(demo):
    lotes = demo["lotes"]
    assert [l.referencia for l in lotes] == [INICIO_MINIMO + timedelta(weeks=1), INICIO_MINIMO + timedelta(weeks=2)]
    for lote in lotes:
        ref = lote.referencia
        for fonte in ("origem.compra_cliente",) + SEMANALS:
            wm_antes, _ = lote.antes[fonte]
            wm, ref_wm = lote.depois[fonte]
            assert ref_wm == ref, fonte
            if fonte == "origem.compra_cliente":
                assert ref - timedelta(days=7) <= wm.date() < ref                # talões da semana do lote
            else:
                assert wm.date() == wm_antes.date() + timedelta(days=7)        # uma semana nova
                assert wm.date() + timedelta(days=7) <= ref                    # só semanas já terminadas
    engine, ref = demo["engine"], lotes[-1].referencia
    assert _um(engine, "SELECT count(*) FROM dw.fact_compra WHERE data_hora >= :r", r=ref) == 0
    for facto in ("fact_reposicao", "fact_relatorio_vendas"):
        assert _um(engine, f"SELECT count(*) FROM dw.{facto} f JOIN dw.dim_data d USING (data_key) "
                           "WHERE d.data + 7 > :r", r=ref) == 0


@pytest.mark.integracao
@pytest.mark.lento
def test_cada_passo_de_cada_lote_com_sucesso(demo):
    esperados = {("etl", "dimensoes"), ("etl", "fact_compra"), ("etl", "fact_reposicao"),
                 ("etl", "fact_relatorio_vendas"), ("etl", "fact_interesse_pesquisa"), ("analise", "tendencias")}
    for lote in [demo["preparacao"], *demo["lotes"]]:
        assert {(p["processo"], p["etapa"]) for p in lote.passos} == esperados, lote.referencia
        assert all(p["estado"] == "sucesso" for p in lote.passos), lote.referencia
        assert lote.duracao_s > 0
    assert all(len(l.passos) == len(esperados) for l in demo["lotes"])


@pytest.mark.integracao
@pytest.mark.lento
def test_repetir_o_ultimo_lote_nao_muda_os_factos(demo):
    engine, ref = demo["engine"], demo["lotes"][-1].referencia
    antes = _estado_factos(engine)
    lote = executar_lote(demo["cfg"], ref, ("tendencias",))
    assert all(p["estado"] == "sucesso" for p in lote.passos)
    assert _estado_factos(engine) == antes
    assert lote.depois == lote.antes                                          # os watermarks não mexem


@pytest.mark.integracao
@pytest.mark.lento
def test_dw_principal_fica_igual(demo):
    execucoes, factos = demo["antes_principal"]
    principal = demo["principal"]
    assert _um(principal, "SELECT count(*) FROM ctl.execucao") == execucoes
    assert _estado_factos(principal) == factos
