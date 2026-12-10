"""Fase 5 — Indicadores de tendência e deteção precoce.

Grupos:
1. Funções puras com dados sintéticos (sem bases): definições dos indicadores, z-score robusto, regras de
   disponibilidade das variáveis D+14, origem móvel.
2. Anti-fuga com DADOS REAIS (lidos do DW, só leitura): alterar tudo o que é posterior a um instante t não
   muda nenhum indicador nem nenhuma variável calculada para antes de t.
3. DW principal depois de `python -m src.main_analise --etapa todas --data-referencia 2020-02-24`:
   estrutura, painel, factos, revalidação, sensibilidade, recusas e reexecução idempotente.
4. `completo`: base temporária carregada até 2020-04-27 — o indicador de anomalia sinaliza março de 2020.
"""
from __future__ import annotations

import dataclasses
import tempfile
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from src.analise import extracao, painel
from src.analise.deteccao_precoce import MODELOS, previsoes_por_corte
from src.analise.indicadores import calcular_indicadores
from src.analise.variaveis import FIM_ANALISE, variaveis_d14
from src.bootstrap.criar_dw import criar
from src.config import carregar_config
from src.main_analise import AnaliseRecusada, executar
from src.utils.bd import criar_engine

unitario, integracao = pytest.mark.unitario, pytest.mark.integracao
CFG = carregar_config()
REF = date(2020, 2, 24)
W, D = pd.Timedelta(weeks=1), pd.Timedelta(days=1)
CODIGOS = {"P_INGENUO_CAT"} | set(MODELOS)
# Resultados da análise exploratória (teste 2a, alvo nos talões, médias dos 4 cortes de 2019)
EXPLORATORIO = {"P_M0": (0.449, 0.45, 0.40), "P_M2_TALOES": (0.396, 0.64, 0.47)}


def q(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).all()


def um(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar_one()


# ====================================================================== 1. funções puras (sintético)
def _sintetico(n_semanas=140, pares=40, base=2.0, queda_em=None):
    """Um atributo com sazonalidade anual simples; opcionalmente uma queda forte a partir de `queda_em`."""
    semanas = pd.date_range("2017-01-02", periods=n_semanas, freq="7D")
    fator = 1 + 0.3 * np.sin(2 * np.pi * np.arange(n_semanas) / 52)
    ruido = 1 + 0.1 * np.random.default_rng(3).standard_normal(n_semanas)      # sem ruído o MAD seria 0
    unid = np.round(base * pares * fator * ruido).astype(int)
    if queda_em is not None:
        unid[semanas >= pd.Timestamp(queda_em)] = 0
    semanal = pd.DataFrame({"atributo_key": 1, "semana": semanas, "pares_ativos": pares, "unidades": unid})
    dias = pd.date_range(semanas[0], semanas[-1] + 6 * D)
    diario = pd.DataFrame({"atributo_key": 1, "dia": dias,
                           "unidades": np.repeat(unid / 7.0, 7)[:len(dias)]})
    gt = pd.DataFrame({"atributo_key": 1, "semana": semanas, "indice_interesse": 50.0})
    return semanal, diario, gt


@unitario
def test_intensidade_e_crescimento_homologo():
    semanal, diario, gt = _sintetico()
    ind = calcular_indicadores(semanal, diario, gt, date(2020, 1, 1)).set_index("semana")
    s = ind.loc[pd.Timestamp("2018-03-05")]
    assert s["intensidade"] == pytest.approx(s["unidades_fidelizadas_ativas"] / s["pares_ativos"])
    ant = ind.loc[pd.Timestamp("2018-03-05") - 52 * W]
    assert s["crescimento_homologo"] == pytest.approx(np.log(s["intensidade"] + 0.05) - np.log(ant["intensidade"] + 0.05))
    assert np.isnan(ind.iloc[10]["crescimento_homologo"])                     # sem ano anterior
    assert ind["interesse_homologo_gt"].dropna().eq(0).all()                  # GT constante -> 0


@unitario
def test_sem_cobertura_nao_ha_intensidade():
    semanal, diario, gt = _sintetico(pares=20)                                  # < 30 pares ativos
    ind = calcular_indicadores(semanal, diario, gt, date(2020, 1, 1))
    assert not ind["cobertura_suficiente"].any() and ind["intensidade"].isna().all()
    assert ind["momentum_14d"].isna().all() and ind["alerta"].isna().all()


@unitario
def test_zscore_robusto_sinaliza_queda_e_exige_historico():
    semanal, diario, gt = _sintetico(queda_em="2019-06-03")
    ind = calcular_indicadores(semanal, diario, gt, date(2020, 1, 1)).set_index("semana")
    assert ind.loc[pd.Timestamp("2019-06-03"), "alerta"] == "queda_anomala"
    assert ind.loc[pd.Timestamp("2019-05-27"), "alerta"] == "normal"
    assert ind.loc[pd.Timestamp("2019-06-10"), "momentum_14d"] < -1          # 14 dias já todos sem vendas
    # o z-score precisa de 52 semanas para o resíduo + 26 resíduos anteriores
    assert ind.loc[:pd.Timestamp("2017-12-25"), "zscore_anomalia"].isna().all()


@unitario
def test_indicadores_nao_usam_informacao_posterior_sintetico():
    semanal, diario, gt = _sintetico()
    t = pd.Timestamp("2018-09-03")                                            # instante t
    base = calcular_indicadores(semanal, diario, gt, date(2020, 1, 1))
    s2, d2, g2 = semanal.copy(), diario.copy(), gt.copy()
    s2.loc[s2["semana"] >= t, ["unidades", "pares_ativos"]] *= 7               # muda TUDO a partir de t
    d2.loc[d2["dia"] >= t, "unidades"] *= 7
    g2.loc[g2["semana"] >= t, "indice_interesse"] = 99.0
    alterado = calcular_indicadores(s2, d2, g2, date(2020, 1, 1))
    antes = lambda df: df[df["semana"] + W <= t].reset_index(drop=True)
    pd.testing.assert_frame_equal(antes(base), antes(alterado))


def _produto(primeira_reposicao="2019-03-04", primeira_compra=None):
    return pd.DataFrame({"produto_key": [1], "categoria_key": [10], "cor_key": [20], "tecido_key": [30],
                         "primeira_reposicao": [pd.Timestamp(primeira_reposicao) if primeira_reposicao else pd.NaT],
                         "primeira_compra": [pd.Timestamp(primeira_compra) if primeira_compra else pd.NaT]})


@unitario
def test_variaveis_d14_janelas_e_disponibilidade():
    # lançamento = 2019-03-11 (1.ª reposição + 7); origem = 2019-03-25; alvo = [2019-03-25, 2019-06-03)
    rep = pd.DataFrame({"produto_key": 1, "loja_key": [1, 2, 3], "unidades": [10, 5, 99],
                        "semana": pd.to_datetime(["2019-03-04", "2019-03-11", "2019-03-18"])})   # a 3.ª acaba na origem
    comp = pd.DataFrame({"produto_key": 1, "loja_key": [1, 1, 2, 2, 3],
                         "dia": pd.to_datetime(["2019-03-10", "2019-03-11", "2019-03-18", "2019-03-25", "2019-06-03"]),
                         "unidades": [100, 1, 2, 7, 1000]})
    gt = pd.DataFrame({"atributo_key": 10, "semana": pd.date_range("2017-01-02", "2019-03-18", freq="7D"),
                       "indice_interesse": 10.0})
    v = variaveis_d14(_produto(), rep, comp, gt, date(2019, 7, 1)).iloc[0]
    assert v["data_lancamento"] == pd.Timestamp("2019-03-11") and v["data_origem"] == pd.Timestamp("2019-03-25")
    assert (v["tal_d1_7"], v["tal_d8_14"], v["lojas_com_venda"]) == (1, 2, 2)    # 10/03 é antes do lançamento
    assert (v["lojas_abastecidas"], v["stock_inicial"]) == (3, 114)            # semana de 18/03 termina a 25/03
    assert v["alvo_d14_d84"] == 7                                             # 03/06 já está fora do alvo
    assert v["data_max_informacao"] < v["data_origem"]
    assert v["gt_categoria_nivel"] == 0 and np.isnan(v["gt_cor_nivel"])
    # alvo desconhecido se o período ainda não terminou
    assert pd.isna(variaveis_d14(_produto(), rep, comp, gt, date(2019, 6, 2)).iloc[0]["alvo_d14_d84"])
    # produto sem reposições: lançamento no dia da 1.ª compra
    v2 = variaveis_d14(_produto(None, "2019-03-10 15:00"), rep.iloc[0:0], comp, gt, date(2019, 7, 1)).iloc[0]
    assert v2["origem_lancamento"] == "primeira_compra" and v2["data_lancamento"] == pd.Timestamp("2019-03-10")


@unitario
def test_alvo_nunca_passa_do_fim_do_periodo_de_analise():
    rep = pd.DataFrame({"produto_key": [1], "loja_key": [1], "unidades": [5], "semana": [pd.Timestamp("2019-12-30")]})
    comp = pd.DataFrame({"produto_key": [1], "loja_key": [1], "dia": [pd.Timestamp("2020-01-20")], "unidades": [3]})
    sem_gt = pd.DataFrame({"atributo_key": pd.Series(dtype=int), "semana": pd.Series(dtype="datetime64[ns]"),
                           "indice_interesse": pd.Series(dtype=float)})
    v = variaveis_d14(_produto("2019-12-30"), rep, comp, sem_gt, date(2020, 6, 1)).iloc[0]
    assert v["data_fim_alvo"] >= FIM_ANALISE and pd.isna(v["alvo_d14_d84"])


# ====================================================================== 2. anti-fuga com dados reais
@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(CFG.dw)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def dados_reais(dw):
    with dw.connect() as c:
        return {"semanal": painel.semanal_por_atributo(c, REF), "diario": painel.diario_por_atributo(c, REF),
                "gt": extracao.google_trends(c, REF), "produtos": extracao.produtos(c, REF),
                "reposicoes": extracao.reposicoes(c, REF), "compras": extracao.compras_diarias(c, REF)}


@integracao
def test_indicadores_reais_nao_mudam_com_dados_posteriores(dados_reais):
    d, t = dados_reais, pd.Timestamp("2019-01-07")
    base = calcular_indicadores(d["semanal"], d["diario"], d["gt"], REF)
    s2, d2, g2 = d["semanal"].copy(), d["diario"].copy(), d["gt"].copy()
    s2.loc[s2["semana"] >= t, "unidades"] = s2.loc[s2["semana"] >= t, "unidades"] * 3 + 11
    d2.loc[d2["dia"] >= t, "unidades"] = 0
    g2.loc[g2["semana"] >= t, "indice_interesse"] = 100.0
    alterado = calcular_indicadores(s2, d2, g2, REF)
    antes = lambda df: df[df["semana"] + W <= t].reset_index(drop=True)
    assert len(antes(base)) > 3_000
    pd.testing.assert_frame_equal(antes(base), antes(alterado))
    assert not antes(base).equals(base)                                       # o resto mudou de facto


@integracao
def test_variaveis_reais_nao_usam_dados_da_origem_em_diante(dados_reais):
    d = dados_reais
    base = variaveis_d14(d["produtos"], d["reposicoes"], d["compras"], d["gt"], REF)
    assert (base["data_max_informacao"].dropna() < base.loc[base["data_max_informacao"].notna(), "data_origem"]).all()
    # altera, para cada produto, TUDO o que é posterior à sua origem (exceto o alvo, que é o que se quer prever)
    origem = base.set_index("produto_key")["data_origem"]
    comp = d["compras"].copy()
    rep = d["reposicoes"].copy()
    rep.loc[rep["semana"] + W > rep["produto_key"].map(origem), "unidades"] += 500
    comp.loc[comp["dia"] >= comp["produto_key"].map(origem) + 70 * D, "unidades"] += 500   # depois do alvo
    gt = d["gt"].copy()
    gt.loc[gt["semana"] >= pd.Timestamp("2019-06-03"), "indice_interesse"] = 0.0
    alterado = variaveis_d14(d["produtos"], rep, comp, gt, REF)
    cols = [c for c in base.columns if not c.startswith("gt_")]
    pd.testing.assert_frame_equal(base[cols], alterado[cols])
    # o GT alterado só pode mudar produtos cuja origem é posterior a 2019-06-10 (1.ª semana alterada já terminada)
    antes = base["data_origem"] < pd.Timestamp("2019-06-10")
    pd.testing.assert_frame_equal(base.loc[antes], alterado.loc[antes])


@integracao
def test_escala_do_gt_igual_a_de_uma_descarga_na_origem(dados_reais):
    """ADR-0021: com o GT real, as variáveis dos produtos com origem até t são as mesmas que se obteriam com uma
    descarga feita em t (só as semanas terminadas, normalizadas ao seu próprio máximo)."""
    d, t = dados_reais, pd.Timestamp("2019-01-07")
    base = variaveis_d14(d["produtos"], d["reposicoes"], d["compras"], d["gt"], REF)
    gt_t = d["gt"][d["gt"]["semana"] + W <= t].copy()
    maximo = gt_t.groupby("atributo_key")["indice_interesse"].transform("max")
    gt_t["indice_interesse"] = gt_t["indice_interesse"] * 100 / maximo.where(maximo > 0, 100)
    na_origem = variaveis_d14(d["produtos"], d["reposicoes"], d["compras"], gt_t, REF)
    ate_t = base["data_origem"] <= t
    cols = [c for c in base.columns if c.startswith("gt_")]
    assert ate_t.sum() > 500 and base.loc[ate_t, cols].notna().any().all()
    np.testing.assert_allclose(base.loc[ate_t, cols].to_numpy(dtype=float),
                               na_origem.loc[ate_t, cols].to_numpy(dtype=float), rtol=1e-9, atol=1e-9)


@integracao
def test_origem_movel_nao_usa_alvos_futuros(dados_reais):
    d = dados_reais
    var = variaveis_d14(d["produtos"], d["reposicoes"], d["compras"], d["gt"], REF)
    corte = pd.Timestamp("2019-04-01")
    base, _ = previsoes_por_corte(var, corte)
    v2 = var.copy()
    futuro = v2["data_fim_alvo"] >= corte                                     # alvos ainda não terminados no corte
    v2.loc[futuro & v2["alvo_d14_d84"].notna(), "alvo_d14_d84"] = 10_000
    alterado, _ = previsoes_por_corte(v2, corte)
    pd.testing.assert_series_equal(base["valor_previsto"], alterado["valor_previsto"])
    pd.testing.assert_series_equal(base["classe_alerta"], alterado["classe_alerta"])


# ====================================================================== 3. DW principal
@pytest.fixture(scope="module")
def ref_analise(dw):
    refs = dict(q(dw, "SELECT fonte, data_referencia FROM ctl.watermark WHERE fonte LIKE 'analise.%'"))
    assert refs.get("analise.tendencias") and refs.get("analise.deteccao"), \
        "Corra primeiro: python -m src.main_analise --etapa todas --data-referencia 2020-02-24"
    return refs["analise.tendencias"]


@integracao
def test_estrutura_da_fase5(dw):
    assert {"08_factos_analiticos.sql", "09_ml.sql"} <= {r[0] for r in q(dw, "SELECT nome FROM ctl.script_sql")}
    pk = dict(q(dw, """SELECT n.nspname || '.' || c.relname, pg_get_constraintdef(k.oid) FROM pg_constraint k
                       JOIN pg_class c ON c.oid = k.conrelid JOIN pg_namespace n ON n.oid = c.relnamespace
                       WHERE k.contype = 'p' AND (n.nspname = 'ml' OR c.relname IN ('fact_tendencia_atributo', 'fact_previsao'))"""))
    assert pk["dw.fact_tendencia_atributo"] == "PRIMARY KEY (atributo_key, data_key)"
    assert pk["dw.fact_previsao"] == "PRIMARY KEY (modelo_key, produto_key, atributo_key, data_origem_key, data_alvo_inicio_key)"
    assert pk["ml.painel_par_semana"] == "PRIMARY KEY (produto_key, loja_key, data_key)"
    assert set(pk) >= {"ml.variaveis_produto_d14", "ml.avaliacao_deteccao", "ml.sensibilidade_par_ativo"}
    assert um(dw, """SELECT count(*) FROM pg_constraint k JOIN pg_namespace n ON n.oid = k.connamespace
                     WHERE k.contype = 'f' AND NOT k.convalidated AND n.nspname IN ('dw', 'ml')""") == 0
    colunas = {r[0] for r in q(dw, "SELECT column_name FROM information_schema.columns WHERE table_schema = 'ml' "
                                   "AND table_name = 'variaveis_produto_d14'")}
    assert not {c for c in colunas if any(x in c for x in ("preco", "desconto", "release", "reportad"))}   # C1


@integracao
def test_painel_par_semana(dw, ref_analise):
    n, pares, ciclo_max, futuro = q(dw, """SELECT count(*), count(DISTINCT (produto_key, loja_key)), max(semana_ciclo),
                                              count(*) FILTER (WHERE d.data + 7 > :r)
                                       FROM ml.painel_par_semana p JOIN dw.dim_data d USING (data_key)""", r=ref_analise)[0]
    assert n > 4_000_000 and ciclo_max == 11 and futuro == 0
    # cada par começa na segunda-feira seguinte à 1.ª reposição e tem semanas consecutivas
    assert um(dw, """SELECT count(*) FROM (
                       SELECT p.produto_key, p.loja_key, min(d.data) inicio, max(d.data) fim, count(*) n, min(p.semana_ciclo) k0
                       FROM ml.painel_par_semana p JOIN dw.dim_data d USING (data_key) GROUP BY 1, 2) a
                     JOIN (SELECT f.produto_key, f.loja_key, min(d.data) prim FROM dw.fact_reposicao f
                           JOIN dw.dim_data d USING (data_key) GROUP BY 1, 2) r USING (produto_key, loja_key)
                     WHERE a.inicio <> r.prim + 7 OR a.k0 <> 0 OR a.fim - a.inicio <> 7 * (a.n - 1)""") == 0
    zeros, total = q(dw, "SELECT count(*) FILTER (WHERE unidades_fidelizadas = 0), sum(unidades_fidelizadas) FROM ml.painel_par_semana")[0]
    assert zeros > n / 2                                                      # o painel guarda os zeros
    # as unidades vêm SÓ dos talões (sem clientes anómalos) — reconciliação independente
    talões = um(dw, """SELECT sum(c.unidades_fidelizadas) FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key)
                       JOIN ml.painel_par_semana p ON p.produto_key = c.produto_key AND p.loja_key = c.loja_key
                       JOIN dw.dim_data dp ON dp.data_key = p.data_key AND dp.data = d.inicio_semana
                       WHERE NOT c.cliente_anomalo""")
    assert total == talões


@integracao
def test_fact_tendencia_atributo(dw, ref_analise):
    n, atributos, semanas = q(dw, "SELECT count(*), count(DISTINCT atributo_key), count(DISTINCT data_key) FROM dw.fact_tendencia_atributo")[0]
    assert atributos == 96 and n > 10_000
    assert um(dw, """SELECT count(*) FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key)
                     WHERE d.dia_semana_iso <> 1 OR d.data + 7 > :r""", r=ref_analise) == 0
    assert um(dw, """SELECT count(*) FROM dw.fact_tendencia_atributo
                     WHERE abs(intensidade - unidades_fidelizadas_ativas::float / nullif(pares_ativos, 0)) > 1e-12
                        OR cobertura_suficiente <> (pares_ativos >= 30)""") == 0
    # numerador = painel agregado por atributo (talões dos pares ativos), por tipo
    for tipo, coluna in (("categoria", "categoria_key"), ("cor", "cor_key"), ("tecido", "tecido_key")):
        assert um(dw, """SELECT sum(t.unidades_fidelizadas_ativas) FROM dw.fact_tendencia_atributo t
                          JOIN dw.dim_atributo a USING (atributo_key) WHERE a.tipo = :t""", t=tipo) == \
            um(dw, f"""SELECT sum(p.unidades_fidelizadas) FROM ml.painel_par_semana p JOIN dw.dim_produto pr USING (produto_key)
                       WHERE pr.{coluna} > 0""")
    alertas = dict(q(dw, "SELECT coalesce(alerta, 'sem_historico'), count(*) FROM dw.fact_tendencia_atributo GROUP BY 1"))
    assert alertas.get("normal", 0) > 10 * (alertas.get("queda_anomala", 0) + alertas.get("subida_anomala", 0))
    # o interesse de pesquisa é só descritivo: não existe depois de 2019-12-16 + 3 semanas de média
    assert um(dw, """SELECT count(*) FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key)
                     WHERE d.data > '2019-12-16' AND t.interesse_homologo_gt IS NOT NULL""") == 0


@integracao
def test_fact_previsao_nivel_produto(dw):
    linhas = q(dw, """SELECT m.codigo, m.nivel, count(*), count(DISTINCT f.produto_key), bool_and(f.atributo_key = -2),
                             bool_and(f.produto_key > 0), bool_and(f.horizonte_semanas = 10),
                             bool_and(f.medida = 'unidades_fidelizadas')
                      FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                      WHERE m.nivel = 'produto' GROUP BY 1, 2""")      # Fase 6: o facto passa a ter o nível atributo
    assert {r[0] for r in linhas} == CODIGOS and all(r[1] == "produto" for r in linhas)
    assert len({r[2] for r in linhas}) == 1 and all(r[2] == r[3] and all(r[4:]) for r in linhas)
    # datas: corte <= origem; alvo = [origem, origem + 69]; origem = lançamento + 14
    assert um(dw, """SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m ON m.modelo_key = f.modelo_key AND m.nivel = 'produto'
                     JOIN dw.dim_data o ON o.data_key = f.data_origem_key JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
                     JOIN dw.dim_data i ON i.data_key = f.data_alvo_inicio_key JOIN dw.dim_data e ON e.data_key = f.data_alvo_fim_key
                     JOIN dw.dim_produto p ON p.produto_key = f.produto_key
                     WHERE c.data > o.data OR i.data <> o.data OR e.data <> o.data + 69 OR o.data <> p.data_lancamento_ref + 14""") == 0
    # valor real = alvo das variáveis; NULL quando o alvo passa de 2020-02-23
    assert um(dw, """SELECT count(*) FROM dw.fact_previsao f JOIN ml.variaveis_produto_d14 v USING (produto_key)
                     WHERE f.valor_real IS DISTINCT FROM v.alvo_d14_d84::float""") == 0
    assert um(dw, """SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_data e ON e.data_key = f.data_alvo_fim_key
                     WHERE f.produto_key > 0 AND (f.valor_real IS NULL) <> (e.data >= '2020-02-24')""") == 0
    assert um(dw, "SELECT count(*) FROM dw.fact_previsao WHERE produto_key > 0 AND (valor_previsto < 0 OR classe_alerta IS NULL)") == 0


@integracao
def test_revalidacao_dos_resultados_exploratorios(dw):
    """A conclusão exploratória mantém-se com o lançamento pelas reposições; os números ficam registados."""
    med = {r[0]: r[1:] for r in q(dw, """SELECT modelo_codigo, avg(wape), avg(spearman), avg(prec_top10), count(*)
                                        FROM ml.avaliacao_deteccao WHERE variante = 'oficial' GROUP BY 1""")}
    assert set(med) == CODIGOS and all(v[3] == 4 for v in med.values())       # 4 cortes trimestrais de 2019
    m0, m2, m3, ing = med["P_M0"], med["P_M2_TALOES"], med["P_M3_TALOES_GT"], med["P_INGENUO_CAT"]
    assert m2[0] < m0[0] and m2[1] > m0[1] and m2[2] > m0[2]                  # talões D1–14 melhoram as 3 métricas
    assert m0[0] < ing[0] and m0[1] > ing[1]                                  # M0 melhor do que o ingénuo
    assert not (m3[0] < m2[0] and m3[1] > m2[1] and m3[2] > m2[2])            # o GT não melhora o M2 de forma consistente
    for codigo, (wape_e, sp_e, top_e) in EXPLORATORIO.items():                 # ordem de grandeza da análise exploratória
        assert abs(float(med[codigo][0]) - wape_e) < 0.06 and abs(float(med[codigo][1]) - sp_e) < 0.15


@integracao
def test_sensibilidade_lancamento_e_par_ativo(dw):
    var = dict(q(dw, "SELECT variante, count(*) FROM ml.avaliacao_deteccao GROUP BY 1"))
    # retroativo_2018 e referencia_2019 são da experiência de robustez (src/analise/experiencia_robustez.py)
    assert var == {"oficial": 20, "lancamento_mais_0": 20, "retroativo_2018": 4 * 7, "referencia_2019": 4 * 2}
    s = {(r[0], r[1]): r[2:] for r in q(dw, """SELECT desfasamento_dias, semanas_ativas, cobertura_unidades, celulas_cobertas,
                                              correlacao_com_base FROM ml.sensibilidade_par_ativo""")}
    assert len(s) == 9 and s[(7, 12)][2] == pytest.approx(1.0)
    assert 0.6 < s[(7, 12)][0] < 0.8                                           # ~30% das unidades fora das janelas
    assert all(v[2] > 0.8 for v in s.values())
    assert all(s[(d, 12)][2] > 0.95 for d in (0, 14))                         # robusto ao desfasamento com 12 semanas


@integracao
def test_experiencia_de_robustez_guardada(dw):
    """P-04 a P-06: intervalos e leituras da última execução de src.analise.experiencia_robustez, coerentes com as
    métricas da variante oficial (2019) e da retroativo_2018."""
    ic = pd.read_sql(text("SELECT * FROM ml.robustez_deteccao"), dw)
    assert len(ic) == 2 * (4 * 3 + 2) and set(ic["periodo"]) == {"2018", "2019"}
    assert (ic["replicas"] == 2000).all() and (ic["semente"] == 0).all() and (ic["n_cortes"] == 4).all()
    assert (ic["ic95_inf"] <= ic["ic95_sup"]).all()
    medias = pd.read_sql(text("""SELECT CASE variante WHEN 'retroativo_2018' THEN '2018' ELSE '2019' END AS periodo,
                                        modelo_codigo, avg(wape) AS wape, avg(spearman) AS spearman,
                                        avg(prec_top10) AS prec_top10
                                 FROM ml.avaliacao_deteccao WHERE variante <> 'lancamento_mais_0' GROUP BY 1, 2"""), dw)
    medias = medias.set_index(["periodo", "modelo_codigo"])
    for r in ic.itertuples():                       # a diferença guardada é a das médias dos cortes guardados
        assert r.diferenca == pytest.approx(medias.loc[(r.periodo, r.modelo_a), r.metrica]
                                            - medias.loc[(r.periodo, r.modelo_b), r.metrica], abs=1e-9)
    assert um(dw, "SELECT count(*) FROM ml.avaliacao_deteccao WHERE modelo_codigo = 'R_REGRA_D14' "
                  "AND (wape IS NOT NULL OR n_treino <> 0)") == 0
    leituras = dict(q(dw, "SELECT hipotese || ' ' || periodo || ' ' || left(regra, 30), resultado "
                          "FROM ml.robustez_leitura"))
    assert len(leituras) == 7 and all(leituras.values())


@integracao
def test_analise_recusa_referencias_invalidas(dw, ref_analise):
    antes = q(dw, "SELECT fonte, data_referencia, execucao_id FROM ctl.watermark ORDER BY 1")
    n_exec = um(dw, "SELECT count(*) FROM ctl.execucao")
    with pytest.raises(AnaliseRecusada, match="não pode recuar"):
        executar("tendencias", ref_analise - timedelta(days=7))
    with pytest.raises(AnaliseRecusada, match="ainda não estão carregadas"):
        executar("deteccao", ref_analise + timedelta(days=7))
    assert q(dw, "SELECT fonte, data_referencia, execucao_id FROM ctl.watermark ORDER BY 1") == antes
    assert um(dw, "SELECT count(*) FROM ctl.execucao") == n_exec


@integracao
def test_reexecucao_e_idempotente(dw, ref_analise):
    consulta = {
        "tend": "SELECT count(*), sum(hashtextextended(t::text, 0)::numeric) FROM (SELECT atributo_key, data_key, intensidade, "
                "momentum_14d, aceleracao_7d, zscore_anomalia, alerta, execucao_id FROM dw.fact_tendencia_atributo) t",
        "prev": "SELECT count(*), sum(hashtextextended(t::text, 0)::numeric) FROM (SELECT modelo_key, produto_key, valor_previsto, "
                "valor_real, classe_alerta, execucao_id FROM dw.fact_previsao) t",
        "painel": "SELECT count(*), sum(unidades_fidelizadas) FROM ml.painel_par_semana",
        "var": "SELECT count(*), sum(hashtextextended(v::text, 0)::numeric) FROM ml.variaveis_produto_d14 v",
        # avaliação dos alertas (D-03): regenerada em cada execução, tem de dar o mesmo conteúdo
        "antecedencia": "SELECT count(*), sum(hashtextextended((modelo_codigo, n_alertas, n_verdadeiros, prec_top10_modelo, "
                        "prec_top10_vendas_d14, antecedencia_equivalente_dias)::text, 0)::numeric) FROM ml.antecedencia_deteccao",
        "curva": "SELECT count(*), sum(hashtextextended((dias_espera, precisao_media)::text, 0)::numeric) "
                 "FROM ml.curva_espera_deteccao",
        "persistencia": "SELECT count(*), sum(hashtextextended((tipo, direcao, n_alertas, n_avaliaveis, n_persistentes, "
                        "taxa_base)::text, 0)::numeric) FROM ml.persistencia_alertas",
    }
    antes = {k: q(dw, s) for k, s in consulta.items()}
    r = executar("tendencias", ref_analise)
    d = executar("deteccao", ref_analise)
    assert r["facto"] == 0 and d["facto"] == 0
    assert {k: q(dw, s) for k, s in consulta.items()} == antes


# ====================================================================== 4. completo: março de 2020
@integracao
@pytest.mark.completo
def test_anomalia_sinaliza_marco_de_2020():
    """Base temporária carregada até 2020-04-27 (o DW principal fica a 2020-02-24)."""
    from src.main_etl import etapa_factos_internos, etapa_google_trends
    nome = "visuelle_dw_teste_f5_covid"
    admin = criar_engine(CFG.dw, isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text(f'DROP DATABASE IF EXISTS "{nome}" WITH (FORCE)'))
        c.execute(text(f'CREATE DATABASE "{nome}"'))
    cfg = dataclasses.replace(CFG, dw=dataclasses.replace(CFG.dw, nome=nome))
    e = None
    try:
        criar(cfg)
        ref = date(2020, 4, 27)
        etapa_factos_internos(ref, "inicial", cfg)
        etapa_google_trends(ref, "inicial", cfg, Path(tempfile.mkdtemp()))
        executar("tendencias", ref, cfg)
        e = criar_engine(cfg.dw)
        por_semana = {r[0]: r[1:] for r in q(e, """
            SELECT d.data, count(*) FILTER (WHERE t.alerta = 'queda_anomala'), count(t.alerta)
            FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key) JOIN dw.dim_atributo a USING (atributo_key)
            WHERE a.tipo IN ('categoria', 'cor') AND d.data BETWEEN '2020-03-09' AND '2020-03-30' GROUP BY 1""")}
        assert len(por_semana) == 4
        for semana, (quedas, avaliados) in por_semana.items():               # confinamento: maioria em queda anómala
            assert avaliados > 0 and quedas / avaliados >= 0.6, semana
        assert um(e, """SELECT count(*) FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key)
                        WHERE d.data BETWEEN '2020-03-09' AND '2020-03-30' AND t.alerta = 'subida_anomala'""") == 0
        # antes da crise (2019) os alertas são raros
        assert um(e, """SELECT avg((alerta <> 'normal')::int) FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key)
                        WHERE d.data BETWEEN '2019-01-01' AND '2019-12-31' AND alerta IS NOT NULL""") < 0.1
    finally:
        if e is not None:
            e.dispose()
        with admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{nome}" WITH (FORCE)'))
        admin.dispose()
