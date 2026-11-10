"""Testes unitários dos indicadores de tendência e das variáveis da deteção precoce (D+14), com dados sintéticos.

Verificam as definições e as regras anti-fuga: nada do que acontece depois da data de referência (indicadores)
ou da origem do produto (variáveis) muda o resultado.
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import pytest

from src.analise.indicadores import calcular_indicadores
from src.analise.painel import MIN_PARES
from src.analise.variaveis import lancamentos, variaveis_d14

pytestmark = pytest.mark.unitario
T = pd.Timestamp
SEMANAS = pd.date_range("2017-01-02", periods=100, freq="7D")
DIARIO_VAZIO = pd.DataFrame({"atributo_key": pd.Series(dtype="int64"), "dia": pd.Series(dtype="datetime64[ns]"),
                             "unidades": pd.Series(dtype="float64")})
GT_VAZIO = pd.DataFrame({"atributo_key": pd.Series(dtype="int64"), "semana": pd.Series(dtype="datetime64[ns]"),
                         "indice_interesse": pd.Series(dtype="float64")})


# ====================================================================== indicadores
def _semanal(pico: int | None = None, queda: int | None = None, pares: int = 40) -> pd.DataFrame:
    rng = np.random.default_rng(3)
    unidades = 80 + rng.integers(-8, 9, len(SEMANAS))
    if pico is not None:
        unidades[pico] = 400
    if queda is not None:
        unidades[queda] = 0
    return pd.DataFrame({"atributo_key": 1, "semana": SEMANAS, "pares_ativos": pares, "unidades": unidades})


def test_intensidade_crescimento_homologo_e_alertas_robustos():
    out = calcular_indicadores(_semanal(pico=85, queda=92), DIARIO_VAZIO, GT_VAZIO, SEMANAS[-1] + pd.Timedelta(weeks=1))
    s = out.set_index("semana")
    assert s.loc[SEMANAS[0], "intensidade"] == pytest.approx(s.loc[SEMANAS[0], "unidades_fidelizadas_ativas"] / 40)
    assert s["crescimento_homologo"].iloc[:52].isna().all() and s["crescimento_homologo"].iloc[52:].notna().all()
    assert s["zscore_anomalia"].iloc[:78].isna().all()          # z precisa de >= 26 crescimentos anteriores
    assert s.loc[SEMANAS[85], "alerta"] == "subida_anomala" and s.loc[SEMANAS[92], "alerta"] == "queda_anomala"
    assert (s["alerta"].iloc[78:] == "normal").mean() >= 0.85
    assert s["momentum_14d"].isna().all() and s["interesse_homologo_gt"].isna().all()   # sem talões diários nem GT


def test_sem_pares_ativos_suficientes_nao_ha_intensidade():
    out = calcular_indicadores(_semanal(pares=MIN_PARES - 1), DIARIO_VAZIO, GT_VAZIO, date(2019, 1, 1))
    assert not out["cobertura_suficiente"].any() and out["intensidade"].isna().all() and out["alerta"].isna().all()


def test_indicadores_nao_usam_semanas_posteriores_a_referencia():
    ref = SEMANAS[90]                                            # semanas terminadas: até SEMANAS[89]
    base = calcular_indicadores(_semanal(), DIARIO_VAZIO, GT_VAZIO, ref)
    perturbado = _semanal()
    perturbado.loc[perturbado["semana"] >= ref - pd.Timedelta(weeks=1) + pd.Timedelta(days=1), "unidades"] = 10_000
    mudado = calcular_indicadores(perturbado, DIARIO_VAZIO, GT_VAZIO, ref)
    assert base["semana"].max() == SEMANAS[89]
    pd.testing.assert_frame_equal(base, mudado)


def test_sem_dados_devolve_tabela_vazia_com_as_colunas():
    vazio = pd.DataFrame({"atributo_key": pd.Series(dtype="int64"), "semana": pd.Series(dtype="datetime64[ns]"),
                          "pares_ativos": pd.Series(dtype="int64"), "unidades": pd.Series(dtype="int64")})
    out = calcular_indicadores(vazio, DIARIO_VAZIO, GT_VAZIO, date(2019, 1, 1))
    assert out.empty and "zscore_anomalia" in out.columns


# ====================================================================== variáveis D+14
PRODUTOS = pd.DataFrame({"produto_key": [1], "categoria_key": [10], "cor_key": [20], "tecido_key": [30],
                         "primeira_reposicao": [T("2019-01-07")], "primeira_compra": [pd.NaT]})
# lançamento = 1.ª reposição + 7 dias = 2019-01-14; origem = dia 14 = 2019-01-28; fim do alvo (exclusivo) = 2019-04-08
REPOSICOES = pd.DataFrame({"produto_key": 1, "loja_key": [10, 11, 12],
                           "semana": pd.to_datetime(["2019-01-07", "2019-01-14", "2019-01-28"]), "unidades": [5, 3, 100]})
COMPRAS = pd.DataFrame({"produto_key": 1, "loja_key": [10, 11, 10, 10, 10],
                        "dia": pd.to_datetime(["2019-01-14", "2019-01-22", "2019-01-28", "2019-03-01", "2019-04-08"]),
                        "unidades": [2, 3, 10, 4, 50]})
# uma só semana de Google Trends: menos de 60 semanas, por isso as variáveis do GT ficam nulas
GT_CURTO = pd.DataFrame({"atributo_key": [10], "semana": [T("2018-01-01")], "indice_interesse": [50.0]})


def test_lancamento_pela_reposicao_ou_pela_compra():
    p = pd.DataFrame({"produto_key": [1, 2, 3], "primeira_reposicao": [T("2019-01-07"), pd.NaT, pd.NaT],
                      "primeira_compra": [pd.NaT, T("2019-02-02 12:00"), pd.NaT]})
    lanc = lancamentos(p).set_index("produto_key")
    assert lanc.loc[1, "data_lancamento"] == T("2019-01-14") and lanc.loc[2, "data_lancamento"] == T("2019-02-02")
    assert list(lanc["origem_lancamento"]) == ["reposicao", "primeira_compra"] and 3 not in lanc.index
    assert lancamentos(p, desfasamento=0).loc[0, "data_lancamento"] == T("2019-01-07")


def test_variaveis_dos_primeiros_14_dias_e_alvo():
    v = variaveis_d14(PRODUTOS, REPOSICOES, COMPRAS, GT_CURTO, date(2019, 4, 8)).iloc[0]
    assert v["data_origem"] == T("2019-01-28") and v["data_fim_alvo"] == T("2019-04-07")
    assert (v["lojas_abastecidas"], v["stock_inicial"]) == (2, 8)          # a semana de 28/01 ainda não terminou
    assert (v["tal_d1_7"], v["tal_d8_14"], v["lojas_com_venda"]) == (2, 3, 2)
    assert v["alvo_d14_d84"] == 14                                          # [origem, origem + 70): 10 + 4
    assert v["aceleracao"] == pytest.approx(np.log1p(3) - np.log1p(2)) and v["tal_por_loja"] == pytest.approx(2.5)
    assert v["data_max_informacao"] < v["data_origem"]                      # nada posterior à origem


def test_variaveis_sem_alvo_antes_de_o_periodo_terminar_e_iguais_na_origem():
    ref = date(2019, 3, 1)
    antes = variaveis_d14(PRODUTOS, REPOSICOES, COMPRAS[COMPRAS["dia"] < T(ref)], GT_CURTO, ref).iloc[0]
    assert pd.isna(antes["alvo_d14_d84"])
    depois = variaveis_d14(PRODUTOS, REPOSICOES, COMPRAS, GT_CURTO, date(2019, 4, 8)).iloc[0]
    for c in ("tal_d1_7", "tal_d8_14", "lojas_com_venda", "lojas_abastecidas", "stock_inicial", "aceleracao"):
        assert antes[c] == depois[c], c
    assert variaveis_d14(PRODUTOS, REPOSICOES, COMPRAS, GT_CURTO, date(2019, 1, 27)).empty   # antes da origem
