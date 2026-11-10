"""Fase 6 — Previsão da procura por atributo (categoria, cor, tecido) a 1, 4 e 8 semanas.

Grupos:
1. Funções com DADOS REAIS lidos do DW (só leitura): reprodução do sazonal ingénuo da análise exploratória,
   anti-fuga (alterar tudo o que é posterior a um instante não muda as previsões feitas antes dele; o ETS
   só usa semanas terminadas; as regressões só treinam com alvos já terminados no corte).
2. DW principal depois de `python -m src.main_analise --etapa previsao --data-referencia 2020-02-24`:
   estrutura, linhas do facto (nível atributo, sem misturar com o nível produto), vista de avaliação igual
   às métricas calculadas em Python, recusas e reexecução idempotente.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from src.analise.previsao import (FIM_TESTE_EXPLORATORIO, INICIO_TESTE, MODELOS, ets_por_origem, prever, series,
                                  selecionar_termos, tabela_origens)
from src.config import carregar_config
from src.main_analise import AnaliseRecusada, executar
from src.utils.bd import criar_engine

pytestmark = pytest.mark.integracao
CFG = carregar_config()
REF = date(2020, 2, 24)
W = pd.Timedelta(weeks=1)
# MAE do sazonal ingénuo puro na análise exploratória (teste 4, definição B, origens de 2019), por tipo e h
EXPLORATORIO_B0 = {"categoria": {1: (935, 0.43681), 4: (935, 0.43330), 8: (936, 0.43852)},
                   "cor": {1: (468, 0.28451), 4: (468, 0.28361), 8: (467, 0.28870)},
                   "tecido": {1: (952, 0.42284), 4: (950, 0.42356), 8: (940, 0.42692)}}
SQL_TENDENCIA = """SELECT t.atributo_key, a.tipo, d.data AS semana, t.intensidade, t.momentum_14d, t.aceleracao_7d,
                          t.interesse_homologo_gt
                   FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key)
                   JOIN dw.dim_data d USING (data_key) WHERE d.data + 7 <= :ref"""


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
def tendencia(dw):
    with dw.connect() as c:
        t = pd.read_sql(text(SQL_TENDENCIA), c, params={"ref": REF})
    t["semana"] = pd.to_datetime(t["semana"])
    return t


# ====================================================================== 1. funções (dados reais, só leitura)
def test_sazonal_ingenuo_reproduz_a_analise_exploratoria(tendencia):
    """Com a regra de seleção da análise exploratória (cobertura em TODO o período), o B0 calculado a partir do
    DW reproduz o MAE exploratório. Categoria e cor: mesmas linhas e MAE igual a 1e-4. Tecido: a seleção
    exploratória incluía um conjunto de termos ligeiramente diferente (n 978 vs 952 em h=1); MAE igual a 1e-3."""
    for tipo, m in series(tendencia).items():
        termos = [k for k in m["y"].columns if m["y"][k].notna().mean() > 0.5 and m["g1"][k].notna().any()]
        for h, (n_exp, mae_exp) in EXPLORATORIO_B0[tipo].items():
            d = tabela_origens(m, termos, h)
            d = d[(d["origem"] >= INICIO_TESTE) & (d["origem"] <= FIM_TESTE_EXPLORATORIO)]
            mae = (d["y"] - d["y_naive"]).abs().mean()
            if tipo == "tecido":
                assert abs(mae - mae_exp) < 1e-3 and abs(len(d) - n_exp) < 40
            else:
                assert len(d) == n_exp and mae == pytest.approx(mae_exp, abs=1e-4)


def test_selecao_de_termos_so_usa_semanas_anteriores_ao_teste(tendencia):
    base = {tipo: selecionar_termos(m) for tipo, m in series(tendencia).items()}
    t2 = tendencia.copy()
    depois = t2["semana"] >= INICIO_TESTE
    t2.loc[depois, "intensidade"] = np.nan                                    # apaga todo o período de teste
    t2.loc[depois, "interesse_homologo_gt"] = np.nan
    assert {tipo: selecionar_termos(m) for tipo, m in series(t2).items()} == base
    # tecido: 23 selecionados, mas "plisse" não tem nenhum par (y, y[-52]) em 2019 -> 22 com previsões
    assert {k: len(v) for k, v in base.items()} == {"categoria": 22, "cor": 10, "tecido": 23}


def test_sinais_sao_os_da_semana_anterior_a_origem(tendencia):
    m = series(tendencia)["categoria"]
    termos = selecionar_termos(m)
    d = tabela_origens(m, termos, 4)
    r = d[d["origem"] == pd.Timestamp("2019-05-06")].set_index("atributo_key")
    linha = tendencia[tendencia["semana"] == pd.Timestamp("2019-04-29")].set_index("atributo_key")
    assert (r["alvo"] == pd.Timestamp("2019-06-03")).all()
    pd.testing.assert_series_equal(r["s2"], linha.loc[r.index, "momentum_14d"], check_names=False)
    assert np.allclose(r["y_naive"], np.log(tendencia.set_index(["semana", "atributo_key"]).loc[
        [(pd.Timestamp("2018-06-04"), k) for k in r.index], "intensidade"].to_numpy() + 0.05))


def test_previsoes_nao_usam_informacao_posterior(tendencia):
    """Altera TUDO o que é das semanas >= t (intensidade, momentum, aceleração, GT): as previsões com origem <= t
    não mudam (as semanas >= t só terminam depois de t). As de origens posteriores mudam."""
    t = pd.Timestamp("2019-06-03")
    base = prever(tendencia, com_ets=False)
    t2 = tendencia.copy()
    f = t2["semana"] >= t
    t2.loc[f, "intensidade"] = t2.loc[f, "intensidade"] * 3 + 1
    t2.loc[f, ["momentum_14d", "aceleracao_7d"]] = 5.0
    t2.loc[f, "interesse_homologo_gt"] = 50.0
    alterado = prever(t2, com_ets=False)
    chave = ["tipo", "modelo_codigo", "horizonte", "atributo_key", "origem"]
    a = base[base["origem"] <= t].set_index(chave).sort_index()
    b = alterado[alterado["origem"] <= t].set_index(chave).sort_index()
    assert len(a) > 10_000
    pd.testing.assert_series_equal(a["previsto"], b["previsto"])
    j = base[base["origem"] > t].merge(alterado[alterado["origem"] > t], on=chave)
    assert len(j) > 10_000 and not np.allclose(j["previsto_x"], j["previsto_y"])       # o resto mudou de facto


def test_regressoes_so_treinam_com_alvos_terminados_no_corte(tendencia):
    """Mudar os valores reais (y) de alvos ainda não terminados no corte não muda as previsões desse mês."""
    m = series(tendencia)["cor"]
    from src.analise.previsao import _regressoes
    d = tabela_origens(m, selecionar_termos(m), 8)
    base = _regressoes(d)
    corte = pd.Timestamp("2019-09-02")                                        # 1.ª origem de setembro
    d2 = d.copy()
    d2.loc[d2["alvo"] >= corte, "y"] += 3.0
    alt = _regressoes(d2)
    sel = lambda p: p[(p["corte"] == corte)].sort_values(["modelo_codigo", "atributo_key", "origem"])["previsto"]
    assert len(sel(base)) > 100
    assert np.allclose(sel(base).to_numpy(), sel(alt).to_numpy())
    assert (base["corte"] <= base["origem"]).all()


def test_ets_so_usa_semanas_terminadas(tendencia):
    m = series(tendencia)["cor"]
    termos = selecionar_termos(m)[:2]
    origens = [pd.Timestamp("2019-03-04"), pd.Timestamp("2019-10-07")]
    base = ets_por_origem(m, termos, origens)
    m2 = {k: v.copy() for k, v in m.items()}
    m2["y"].loc[pd.Timestamp("2019-03-04"):] += 2.0                          # semanas que começam na 1.ª origem ou depois
    alt = ets_por_origem(m2, termos, origens)
    assert base.keys() == alt.keys() and len(base) >= 2
    for (k, t), v in base.items():
        if t == origens[0]:
            assert np.allclose(v, alt[(k, t)])
        else:
            assert not np.allclose(v, alt[(k, t)])


# ====================================================================== 2. DW principal
@pytest.fixture(scope="module")
def ref_previsao(dw):
    ref = um(dw, "SELECT max(data_referencia) FROM ctl.watermark WHERE fonte = 'analise.previsao'")
    assert ref, "Corra primeiro: python -m src.main_analise --etapa previsao --data-referencia 2020-02-24"
    return ref


def test_estrutura_da_fase6(dw):
    assert "10_vistas.sql" in {r[0] for r in q(dw, "SELECT nome FROM ctl.script_sql")}
    assert um(dw, "SELECT count(*) FROM information_schema.views WHERE table_schema = 'dw' "
                  "AND table_name = 'vw_avaliacao_modelo'") == 1
    assert um(dw, "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = 'ml.comparacao_atributo'::regclass "
                  "AND contype = 'p'") == "PRIMARY KEY (tipo, horizonte, modelo_codigo, periodo)"
    # nenhuma tabela nova no esquema dw: as previsões usam o facto existente (o 7.º facto é o das reviews, Fase 9)
    assert um(dw, "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'dw' AND table_type = 'BASE TABLE' "
                  "AND table_name LIKE 'fact%' AND table_name <> 'fact_opiniao_atributo'") == 6


def test_fact_previsao_nivel_atributo(dw, ref_previsao):
    linhas = q(dw, """SELECT m.nivel, m.codigo, count(*), bool_and(f.produto_key = -2), bool_and(f.atributo_key > 0),
                             bool_and(f.medida = 'log_intensidade'), bool_and(f.valor_real IS NOT NULL),
                             bool_and(a.tipo = m.nivel)
                      FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                      JOIN dw.dim_atributo a USING (atributo_key) WHERE m.nivel <> 'produto' GROUP BY 1, 2""")
    assert {(r[0], r[1]) for r in linhas} == {(t, c) for t in ("categoria", "cor", "tecido") for c in MODELOS}
    assert all(all(r[3:]) for r in linhas)
    assert sum(r[2] for r in linhas) == 47_446
    # o nível produto não foi tocado (C3)
    assert um(dw, """SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                     WHERE m.nivel = 'produto' AND (f.produto_key <= 0 OR f.medida <> 'unidades_fidelizadas')""") == 0
    # datas: alvo = origem + 7h, semana completa, corte <= origem, alvo terminado antes da referência
    assert um(dw, """SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                     JOIN dw.dim_data o ON o.data_key = f.data_origem_key JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
                     JOIN dw.dim_data i ON i.data_key = f.data_alvo_inicio_key JOIN dw.dim_data e ON e.data_key = f.data_alvo_fim_key
                     WHERE m.nivel <> 'produto' AND (i.data <> o.data + 7 * f.horizonte_semanas OR e.data <> i.data + 6
                        OR c.data > o.data OR e.data >= :r OR f.horizonte_semanas NOT IN (1, 4, 8)
                        OR o.data < '2019-01-07' OR o.dia_semana_iso <> 1)""", r=ref_previsao) == 0
    # valor real = log(intensidade + 0,05) da semana-alvo em fact_tendencia_atributo
    assert um(dw, """SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                     JOIN dw.fact_tendencia_atributo t ON t.atributo_key = f.atributo_key AND t.data_key = f.data_alvo_inicio_key
                     WHERE m.nivel <> 'produto' AND abs(f.valor_real - ln(t.intensidade + 0.05)) > 1e-9""") == 0
    # sem índice do Google Trends na origem (depois de 2019-12-16) os modelos com GT não preveem
    assert um(dw, """SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                     JOIN dw.dim_data o ON o.data_key = f.data_origem_key
                     WHERE m.codigo IN ('A_GT', 'A_MOMENTUM_GT') AND o.data > '2019-12-23'""") == 0


def test_vista_de_avaliacao_igual_as_metricas_python(dw):
    # D-09: inclui o sMAPE e o RMSE (escala da intensidade no nível atributo; unidades no nível produto)
    v = pd.DataFrame(q(dw, """SELECT nivel, modelo_codigo, horizonte, periodo, n, mae, mase, wape, vies, smape, rmse
                             FROM dw.vw_avaliacao_modelo WHERE nivel <> 'produto'"""),
                     columns=["tipo", "modelo_codigo", "horizonte", "periodo", "n", "mae", "mase", "wape", "vies",
                              "smape", "rmse"])
    m = pd.DataFrame(q(dw, "SELECT tipo, modelo_codigo, horizonte, periodo, n, mae, mase, wape, vies, smape, rmse "
                           "FROM ml.comparacao_atributo"), columns=v.columns)
    j = v.merge(m, on=["tipo", "modelo_codigo", "horizonte", "periodo"], validate="1:1")
    assert len(j) == len(v) == len(m) == 3 * 3 * len(MODELOS) * 2
    assert (j["n_x"] == j["n_y"]).all()
    for c in ("mae", "mase", "wape", "vies", "smape", "rmse"):
        assert np.allclose(j[c + "_x"], j[c + "_y"], atol=1e-9), c
    assert j["smape_y"].between(0, 2).all() and (j["rmse_y"] >= 0).all()
    # nível produto: a vista reproduz ml.avaliacao_deteccao (variante oficial, média dos 4 cortes)
    p = {r[0]: r[1:] for r in q(dw, "SELECT modelo_codigo, wape, vies, spearman, prec_top10, n_cortes, smape, rmse "
                                    "FROM dw.vw_avaliacao_modelo WHERE nivel = 'produto'")}
    a = {r[0]: r[1:] for r in q(dw, "SELECT modelo_codigo, avg(wape), avg(spearman), avg(prec_top10), avg(smape), avg(rmse) "
                                    "FROM ml.avaliacao_deteccao WHERE variante = 'oficial' GROUP BY 1")}
    assert p.keys() == a.keys() and len(p) == 5
    for k in p:
        assert p[k][4] == 4
        assert p[k][0] == pytest.approx(a[k][0], abs=1e-9) and p[k][2] == pytest.approx(a[k][1], abs=1e-9)
        assert p[k][3] == pytest.approx(a[k][2], abs=1e-9)
        assert p[k][5] == pytest.approx(a[k][3], abs=1e-9) and p[k][6] == pytest.approx(a[k][4], rel=1e-9)


def test_comparacao_emparelhada(dw):
    linhas = q(dw, """SELECT tipo, horizonte, modelo_codigo, periodo, ganho_vs_b0_puro, ic95_inf, ic95_sup, mae, mae_b0_puro
                      FROM ml.comparacao_atributo""")
    for tipo, h, codigo, periodo, ganho, inf, sup, mae, mae0 in linhas:
        assert ganho == pytest.approx(1 - mae / mae0)
        if codigo == "A_B0_PURO":
            assert ganho == 0
        elif inf is not None:
            assert inf <= sup
    # o B0 é a referência emparelhada: o seu MAE é o mesmo que o da vista para o modelo A_B0_PURO
    assert um(dw, """SELECT count(*) FROM ml.comparacao_atributo c JOIN dw.vw_avaliacao_modelo v
                     ON v.nivel = c.tipo AND v.modelo_codigo = c.modelo_codigo AND v.horizonte = c.horizonte AND v.periodo = c.periodo
                     WHERE c.modelo_codigo = 'A_B0_PURO' AND abs(c.mae_b0_puro - v.mae) > 1e-12""") == 0


def test_previsao_recusa_referencias_invalidas(dw, ref_previsao):
    antes = q(dw, "SELECT fonte, data_referencia, execucao_id FROM ctl.watermark ORDER BY 1")
    n_exec = um(dw, "SELECT count(*) FROM ctl.execucao")
    with pytest.raises(AnaliseRecusada, match="não pode recuar"):
        executar("previsao", ref_previsao - timedelta(days=7))
    with pytest.raises(AnaliseRecusada):
        executar("previsao", ref_previsao + timedelta(days=7))           # fontes ainda não carregadas
    assert q(dw, "SELECT fonte, data_referencia, execucao_id FROM ctl.watermark ORDER BY 1") == antes
    assert um(dw, "SELECT count(*) FROM ctl.execucao") == n_exec


def test_reexecucao_da_previsao_e_idempotente(dw, ref_previsao):
    consulta = ("SELECT count(*), sum(hashtextextended(t::text, 0)::numeric) FROM (SELECT modelo_key, atributo_key, "
                "data_origem_key, data_alvo_inicio_key, valor_previsto, valor_real, execucao_id FROM dw.fact_previsao) t")
    antes = q(dw, consulta)
    r = executar("previsao", ref_previsao)
    assert r["facto"] == 0 and r["previsoes"] == 47_446
    assert q(dw, consulta) == antes
