"""Fase 6 / E24 (P-09) — início do teste parametrizado, com dados reais lidos do DW principal em só leitura.

Com os valores por omissão passados explicitamente (início do teste em 2019-01-07 e os dois períodos da Fase 6),
`prever` reproduz as 47 446 previsões por atributo de dw.fact_previsao: bit a bit no B0 e nas regressões em qualquer
máquina; o A_ETS só na máquina que gerou o DW, porque a otimização do statsmodels difere na 3.ª casa decimal entre
Linux e Windows (docs/fase6_previsao.md). `avaliacao.metricas` reproduz ml.comparacao_atributo (com o A_ETS, nas
mesmas condições). Anti-fuga com o início de 2018-07-02: mudar as semanas desde esse início não muda os termos nem os
desvios-padrão da padronização. Não se calcula nenhuma previsão nem métrica de 2018. Tudo corre numa transação READ
ONLY. Demora cerca de 5 minutos, porque o ETS é reajustado em cada origem.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from src.analise.avaliacao import escala_mase, metricas
from src.analise.previsao import prever, selecionar_termos, series, tabela_origens
from src.config import carregar_config
from src.utils.bd import criar_engine

pytestmark = pytest.mark.integracao
CFG = carregar_config()
OMISSAO = {"inicio_teste": pd.Timestamp("2019-01-07"),
           "periodos": ((pd.Timestamp("2019-12-16"), "2019"), (None, "2019-12-23_a_2020-02"))}
INICIO_2018 = pd.Timestamp("2018-07-02")
SQL_TENDENCIA = """SELECT t.atributo_key, a.tipo, d.data AS semana, t.intensidade, t.momentum_14d, t.aceleracao_7d,
                          t.interesse_homologo_gt
                   FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key)
                   JOIN dw.dim_data d USING (data_key) WHERE d.data + 7 <= :ref"""
SQL_FACTO = """SELECT m.nivel AS tipo, m.codigo AS modelo_codigo, f.atributo_key, f.horizonte_semanas AS horizonte,
                      o.data AS origem, c.data AS corte, a.data AS alvo, f.valor_previsto, f.valor_real
               FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
               JOIN dw.dim_data o ON o.data_key = f.data_origem_key
               JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
               JOIN dw.dim_data a ON a.data_key = f.data_alvo_inicio_key
               WHERE m.nivel <> 'produto'"""
CHAVE = ["tipo", "modelo_codigo", "atributo_key", "horizonte", "origem"]
COLUNAS_METRICAS = ["n", "n_origens", "mae", "mae_b0_puro", "ganho_vs_b0_puro", "ganho_vs_b0_const", "ic95_inf",
                    "ic95_sup", "mase", "wape", "vies", "smape", "rmse"]


def _bits(s: pd.Series) -> np.ndarray:
    return s.to_numpy(dtype="float64").view(np.uint64)


@pytest.fixture(scope="module")
def dw_lido():
    engine = criar_engine(CFG.dw)
    try:
        with engine.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            assert c.execute(text("SHOW transaction_read_only")).scalar_one() == "on"
            ref = c.execute(text("SELECT data_referencia FROM ctl.watermark WHERE fonte = 'analise.previsao'")).scalar_one()
            tend = pd.read_sql(text(SQL_TENDENCIA), c, params={"ref": ref})
            facto = pd.read_sql(text(SQL_FACTO), c)
            comparacao = pd.read_sql(text("SELECT * FROM ml.comparacao_atributo"), c)
    finally:
        engine.dispose()
    tend["semana"] = pd.to_datetime(tend["semana"])
    for col in ("origem", "corte", "alvo"):
        facto[col] = pd.to_datetime(facto[col])
    return tend, facto, comparacao


@pytest.fixture(scope="module")
def previsoes(dw_lido):
    return prever(dw_lido[0], **OMISSAO)


@pytest.fixture(scope="module")
def juntas(dw_lido, previsoes):
    _, facto, _ = dw_lido
    return previsoes.merge(facto, on=CHAVE, how="outer", validate="1:1", indicator=True)


def test_omissao_reproduz_fact_previsao_bit_a_bit(dw_lido, juntas):
    """As mesmas 47 446 linhas, datas e valores reais; previsões iguais bit a bit no B0 e nas regressões."""
    j = juntas
    assert len(dw_lido[1]) == 47_446 and len(j) == 47_446
    assert (j["_merge"] == "both").all(), j["_merge"].value_counts().to_dict()
    assert (j["corte_x"] == j["corte_y"]).all() and (j["alvo_x"] == j["alvo_y"]).all()
    assert np.array_equal(_bits(j["y"]), _bits(j["valor_real"]))
    sem_ets = j[j["modelo_codigo"] != "A_ETS"]
    assert len(sem_ets) > 40_000
    assert np.array_equal(_bits(sem_ets["previsto"]), _bits(sem_ets["valor_previsto"]))


def test_omissao_reproduz_o_ets_na_maquina_que_gerou_o_dw(juntas):
    ets = juntas[juntas["modelo_codigo"] == "A_ETS"]
    assert len(ets) > 0
    assert np.array_equal(_bits(ets["previsto"]), _bits(ets["valor_previsto"])), (
        "A_ETS diferente: o DW foi gerado noutra plataforma? (o statsmodels difere na 3.ª casa decimal)")


def test_omissao_reproduz_comparacao_atributo(dw_lido, previsoes):
    """Os rótulos dos períodos e as métricas (com o IC do bootstrap) saem iguais aos da execução oficial."""
    tend, _, comparacao = dw_lido
    met = metricas(previsoes, escala_mase(tend))
    j = met.merge(comparacao, on=["tipo", "horizonte", "modelo_codigo", "periodo"], how="outer", validate="1:1",
                  indicator=True)
    assert (j["_merge"] == "both").all() and len(j) == len(comparacao) == 126
    for c in COLUNAS_METRICAS:
        assert np.array_equal(j[c + "_x"].to_numpy(dtype="float64"), j[c + "_y"].to_numpy(dtype="float64"),
                              equal_nan=True), c


def _desvios(m: dict[str, pd.DataFrame], termos: list[int]) -> pd.DataFrame:
    """Desvio-padrão da padronização por termo e sinal, recuperado de s / s_z (só origens anteriores a 2018-07-02)."""
    d = tabela_origens(m, termos, 1, INICIO_2018)
    d = d[d["origem"] < INICIO_2018]
    return pd.DataFrame({s: (d[s] / d[s + "_z"]).groupby(d["atributo_key"]).median() for s in ("s2", "s3", "g1")})


def test_inicio_2018_nao_usa_semanas_desde_o_inicio(dw_lido):
    """Como test_selecao_de_termos_so_usa_semanas_anteriores_ao_teste (Fase 6), com o início de 2018-07-02: mudar a
    intensidade, o momentum, a aceleração e o GT de todas as semanas desde esse início não muda os termos nem os
    desvios-padrão."""
    tend = dw_lido[0]
    t2 = tend.copy()
    depois = t2["semana"] >= INICIO_2018
    t2.loc[depois, "intensidade"] = t2.loc[depois, "intensidade"] * 3 + 1
    t2.loc[depois, ["momentum_14d", "aceleracao_7d"]] = 5.0
    t2.loc[depois, "interesse_homologo_gt"] = 50.0
    base, alterada = series(tend), series(t2)
    for tipo, m in base.items():
        termos = selecionar_termos(m, INICIO_2018)
        assert termos and selecionar_termos(alterada[tipo], INICIO_2018) == termos, tipo
        a, b = _desvios(m, termos), _desvios(alterada[tipo], termos)
        assert a.shape == b.shape and a.notna().any().all(), tipo
        np.testing.assert_allclose(a.to_numpy(), b.to_numpy(), rtol=1e-12, atol=0, equal_nan=True)
