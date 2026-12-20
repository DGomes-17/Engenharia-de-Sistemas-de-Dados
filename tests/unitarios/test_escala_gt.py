"""Escala do Google Trends sem informação futura (ADR-0021), com dados sintéticos.

O Google Trends normaliza cada termo a 100 no máximo da janela descarregada. Os CSV do Visuelle foram descarregados
uma vez, com a janela toda: a escala de cada termo é uma constante fixada por essa janela (nem sempre com o máximo em
100), por isso o valor de uma semana antiga depende de semanas futuras. O oráculo
destes testes é a descarga feita na origem: a série até à última semana terminada, normalizada ao seu próprio máximo.
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import pytest

from src.analise import previsao
from src.analise.variaveis import fator_escala_gt, variaveis_d14

pytestmark = pytest.mark.unitario
T = pd.Timestamp
COLUNAS_GT = [f"gt_{p}_{v}" for p in ("categoria", "cor", "tecido") for v in ("nivel", "homologo")]
SEMANAS = pd.date_range("2016-01-04", "2019-12-30", freq="7D")
SEMANA_GT = T("2019-01-21")             # última semana terminada antes da origem do produto (2019-01-28)

PRODUTOS = pd.DataFrame({"produto_key": [1], "categoria_key": [10], "cor_key": [20], "tecido_key": [30],
                         "primeira_reposicao": [T("2019-01-07")], "primeira_compra": [pd.NaT]})
REPOSICOES = pd.DataFrame({"produto_key": 1, "loja_key": [10], "semana": [T("2019-01-07")], "unidades": [5]})
COMPRAS = pd.DataFrame({"produto_key": 1, "loja_key": [10], "dia": [T("2019-01-15")], "unidades": [2]})
REF = date(2019, 4, 8)


def _brutos() -> dict[int, pd.Series]:
    """Interesse bruto por termo, com o pico de cada termo em 2019 (depois da origem)."""
    rng = np.random.default_rng(5)
    brutos = {}
    for chave in (10, 20, 30):
        s = pd.Series(rng.uniform(10, 60, len(SEMANAS)), index=SEMANAS)
        s[T("2019-06-03")] = 200.0
        brutos[chave] = s
    return brutos


def _tabela(series: dict[int, pd.Series]) -> pd.DataFrame:
    return pd.concat([pd.DataFrame({"atributo_key": k, "semana": s.index, "indice_interesse": s.to_numpy()})
                      for k, s in series.items()], ignore_index=True)


def _janela_toda(brutos):
    return _tabela({k: s * 100 / s.max() for k, s in brutos.items()})


def _descarga_na_origem(brutos):
    return _tabela({k: s[:SEMANA_GT] * 100 / s[:SEMANA_GT].max() for k, s in brutos.items()})


def _gt(gt: pd.DataFrame) -> pd.Series:
    return variaveis_d14(PRODUTOS, REPOSICOES, COMPRAS, gt, REF).iloc[0][COLUNAS_GT].astype("float64")


def test_fator_usa_so_o_maximo_ate_a_semana():
    assert fator_escala_gt(pd.Series([10.0, 50, 20, 100, 40])).tolist() == [10.0, 2.0, 2.0, 1.0, 1.0]


def test_fator_com_zeros_e_lacunas():
    assert fator_escala_gt(pd.Series([0.0, 0, 0])).tolist() == [1.0, 1.0, 1.0]
    assert fator_escala_gt(pd.Series([np.nan, 0.0, 25, np.nan, 50])).tolist() == [1.0, 1.0, 4.0, 4.0, 2.0]


def test_variaveis_iguais_as_da_descarga_na_origem():
    brutos = _brutos()
    janela_toda, na_origem = _gt(_janela_toda(brutos)), _gt(_descarga_na_origem(brutos))
    assert janela_toda.notna().all()
    np.testing.assert_allclose(janela_toda.to_numpy(), na_origem.to_numpy(), rtol=1e-12)


def test_variaveis_nao_dependem_de_semanas_futuras():
    brutos = _brutos()
    base = _gt(_janela_toda(brutos))
    for s in brutos.values():
        s[T("2019-03-04"):] *= 7.0                      # muda o máximo e os valores depois da origem
    np.testing.assert_allclose(base.to_numpy(), _gt(_janela_toda(brutos)).to_numpy(), rtol=1e-12)


def test_variaveis_invariantes_a_escala_constante_por_termo():
    gt = _janela_toda(_brutos())
    base = _gt(gt)
    escalado = gt.assign(indice_interesse=gt["indice_interesse"] * gt["atributo_key"].map({10: 0.3, 20: 2.0, 30: 11.0}))
    np.testing.assert_allclose(base.to_numpy(), _gt(escalado).to_numpy(), rtol=1e-12)


def test_termo_sem_interesse_da_variaveis_nulas_e_nao_infinitas():
    gt = _janela_toda(_brutos())
    gt.loc[gt["atributo_key"] == 20, "indice_interesse"] = 0.0
    v = _gt(gt)
    assert v["gt_cor_nivel"] == 0 and v["gt_cor_homologo"] == 0 and np.isfinite(v.to_numpy()).all()


def test_previsao_por_atributo_invariante_a_escala_do_gt_por_termo():
    """A Fase 6 padroniza o sinal por termo: uma escala constante por termo não muda nenhuma previsão."""
    rng = np.random.default_rng(11)
    linhas = []
    for chave in (1, 2, 3):
        n = len(SEMANAS)
        linhas.append(pd.DataFrame({
            "atributo_key": chave, "tipo": "categoria", "semana": SEMANAS,
            "intensidade": np.exp(rng.normal(0, 0.3, n)) * (1 + 0.5 * np.sin(np.arange(n) * 2 * np.pi / 52)),
            "momentum_14d": rng.normal(0, 1, n), "aceleracao_7d": rng.normal(0, 1, n),
            "interesse_homologo_gt": rng.normal(0, 5, n)}))
    tend = pd.concat(linhas, ignore_index=True)
    escalada = tend.assign(interesse_homologo_gt=tend["interesse_homologo_gt"] * tend["atributo_key"].map({1: 0.2, 2: 3.0, 3: 40.0}))

    def prever(t):
        m = previsao.series(t)["categoria"]
        termos = previsao.selecionar_termos(m)
        d = previsao._regressoes(previsao.tabela_origens(m, termos, 4))
        return d[d["modelo_codigo"].isin(previsao.COM_GT)].sort_values(["modelo_codigo", "atributo_key", "origem"])

    base, outra = prever(tend), prever(escalada)
    assert len(base) > 100
    np.testing.assert_allclose(base["previsto"].to_numpy(), outra["previsto"].to_numpy(), rtol=1e-9)
