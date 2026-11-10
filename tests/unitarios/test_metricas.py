"""Testes unitários das métricas de avaliação (D-09; pasta da bateria unitária da D-08).

Funções puras, com dados sintéticos e valores calculados à mão. Não precisam das bases nem do .env.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.analise.avaliacao import _intensidade, metricas
from src.analise.deteccao_precoce import precisao_top, rmse, smape, wape
from src.analise.previsao import EPS

pytestmark = pytest.mark.unitario


# ====================================================================== sMAPE
def test_smape_com_valores_calculados_a_mao():
    # termos: |1−1| → 0; 2·|1−2| / (2+1) = 2/3; y = ŷ = 0 → 0 (previsão exata, por convenção)
    assert smape([1, 2, 0], [1, 1, 0]) == pytest.approx((0 + 2 / 3 + 0) / 3)


def test_smape_entre_0_e_2():
    assert smape([0, 0], [3, 5]) == pytest.approx(2.0)          # real a zero e previsão positiva: máximo
    assert smape([4, 4], [4, 4]) == 0.0
    rng = np.random.default_rng(0)
    y, yh = rng.uniform(0, 10, 200), rng.uniform(0, 10, 200)
    assert 0 <= smape(y, yh) <= 2


def test_smape_de_uma_serie_toda_a_zeros_e_zero():
    assert smape(np.zeros(5), np.zeros(5)) == 0.0


def test_smape_e_simetrico():
    y, yh = np.array([1.0, 5.0, 2.0]), np.array([3.0, 4.0, 2.5])
    assert smape(y, yh) == pytest.approx(smape(yh, y))


# ====================================================================== RMSE
def test_rmse_com_valores_calculados_a_mao():
    assert rmse([1, 2, 3], [1, 2, 7]) == pytest.approx(np.sqrt(16 / 3))
    assert rmse([2, 2], [2, 2]) == 0.0


def test_rmse_pesa_mais_um_erro_grande_isolado_do_que_o_mae():
    y = np.zeros(10)
    disperso, isolado = np.full(10, 1.0), np.r_[np.zeros(9), 10.0]
    mae = lambda a, b: float(np.abs(a - b).mean())          # noqa: E731
    assert mae(y, disperso) == mae(y, isolado) == 1.0          # o MAE não distingue
    assert rmse(y, isolado) == pytest.approx(np.sqrt(10)) and rmse(y, disperso) == 1.0


# ====================================================================== WAPE e precisão no top-10%
def test_wape_e_precisao_top():
    assert wape(np.array([10.0, 0.0]), np.array([8.0, 1.0])) == pytest.approx(0.3)
    y = np.arange(1.0, 11.0)
    assert precisao_top(y, y) == 1.0                           # ordena igual: o top previsto é o real
    assert precisao_top(y, y[::-1]) == 0.0                     # ordena ao contrário


# ====================================================================== metricas() (nível atributo)
def _previsoes() -> pd.DataFrame:
    """2 atributos x 6 origens semanais, 3 modelos; y e previsões na escala log(intensidade + EPS)."""
    rng = np.random.default_rng(1)
    linhas = []
    origens = pd.date_range("2019-01-07", periods=6, freq="7D")
    for a in (1, 2):
        for o in origens:
            y = np.log(rng.uniform(1, 5) + EPS)
            for codigo, desvio in (("A_B0_PURO", 0.4), ("A_B0_CONST", 0.3), ("A_MOMENTUM", 0.1)):
                linhas.append({"tipo": "categoria", "horizonte": 1, "periodo": "2019", "atributo_key": a, "origem": o,
                               "modelo_codigo": codigo, "y": y, "previsto": y + rng.normal(0, desvio)})
    return pd.DataFrame(linhas)


def _escalas(prev: pd.DataFrame) -> pd.DataFrame:
    semanas = (prev["origem"] - pd.Timedelta(weeks=1)).drop_duplicates()
    return pd.DataFrame([{"atributo_key": a, "semana": s, "escala": 0.5} for a in (1, 2) for s in semanas])


def test_metricas_inclui_smape_e_rmse_na_escala_da_intensidade():
    prev = _previsoes()
    m = metricas(prev, _escalas(prev)).set_index("modelo_codigo")
    for codigo, g in prev.groupby("modelo_codigo"):
        real, previsto = _intensidade(g["y"].to_numpy()), _intensidade(g["previsto"].to_numpy())
        assert m.loc[codigo, "smape"] == pytest.approx(smape(real, previsto))
        assert m.loc[codigo, "rmse"] == pytest.approx(rmse(real, previsto))
        assert m.loc[codigo, "mae"] == pytest.approx((g["previsto"] - g["y"]).abs().mean())   # MAE continua em log
    assert m.loc["A_B0_PURO", "ganho_vs_b0_puro"] == pytest.approx(0.0)


def test_metricas_deterministicas_com_semente_fixa():
    prev = _previsoes()
    a, b = metricas(prev, _escalas(prev)), metricas(prev, _escalas(prev))
    pd.testing.assert_frame_equal(a, b)                        # o IC por bootstrap repete-se igual
    assert a["ic95_inf"].notna().all() and (a["ic95_inf"] <= a["ic95_sup"]).all()
