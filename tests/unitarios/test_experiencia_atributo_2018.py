"""Experiência da previsão por atributo nas origens do 2.º semestre de 2018 (E24), com dados sintéticos.

Só as origens de 2018-07-02 a 2018-12-31 entram nas previsões e nas métricas; as semanas depois do último alvo não
mudam nada; a regra de leitura da H3 dá as três leituras; a saída é só em CSV.
"""
from __future__ import annotations

import inspect
import re

import numpy as np
import pandas as pd
import pytest

from src.analise import experiencia_atributo_2018 as ex
from src.analise.avaliacao import escala_mase, metricas
from src.analise.previsao import prever

pytestmark = pytest.mark.unitario
T = pd.Timestamp
SEMANAS = pd.date_range("2016-01-04", "2019-04-01", freq="7D")    # passa o último alvo (2019-02-25)
CHAVE = ["tipo", "horizonte", "periodo", "modelo_codigo"]


def _tendencia(semente: int = 8) -> pd.DataFrame:
    """Dois tipos chegam: o custo do prever cresce com os tipos, e a regra da H3 testa-se com métricas feitas à mão."""
    rng = np.random.default_rng(semente)
    n, linhas = len(SEMANAS), []
    for tipo, termos in (("categoria", (1, 2, 3)), ("cor", (4, 5))):
        for k in termos:
            momentum = rng.normal(0, 1, n)
            sazonal = 1 + 0.5 * np.sin(np.arange(n) * 2 * np.pi / 52 + k)
            linhas.append(pd.DataFrame({
                "atributo_key": k, "tipo": tipo, "semana": SEMANAS,
                "intensidade": np.exp(rng.normal(0, 0.2, n) + 0.3 * np.roll(momentum, 2)) * sazonal,
                "momentum_14d": momentum, "aceleracao_7d": rng.normal(0, 1, n),
                "interesse_homologo_gt": rng.normal(0, 5, n)}))
    return pd.concat(linhas, ignore_index=True)


@pytest.fixture(scope="module")
def tend() -> pd.DataFrame:
    return _tendencia()


@pytest.fixture(scope="module")
def prev(tend) -> pd.DataFrame:
    return ex.previsoes_2018(tend)


@pytest.fixture(scope="module")
def met(tend) -> pd.DataFrame:
    return ex.comparar(tend)


def test_periodo_da_experiencia():
    assert (ex.INICIO_TESTE_2018, ex.FIM_TESTE_2018) == (T("2018-07-02"), T("2018-12-31"))
    assert ex.ULTIMO_ALVO == T("2019-02-25")                    # alvo a 8 semanas da última origem
    assert ex.ROTULO == "2018-07-02_a_2018-12-31"


def test_previsoes_so_das_origens_de_2018_e_sem_ets(prev):
    p = prev
    assert p["origem"].between(ex.INICIO_TESTE_2018, ex.FIM_TESTE_2018).all()
    assert set(p["periodo"]) == {ex.ROTULO} and "A_ETS" not in set(p["modelo_codigo"])
    assert set(p["horizonte"]) == {1, 4, 8} and set(p["tipo"]) == {"categoria", "cor"}
    assert (p.groupby(["tipo", "modelo_codigo", "horizonte"])["origem"].nunique() == 27).all()


def test_semanas_depois_do_ultimo_alvo_nao_mudam_as_previsoes(tend, prev, met):
    """O corte dos dados em ULTIMO_ALVO não muda o protocolo: as previsões são as do prever com os dados todos."""
    todos = prever(tend, com_ets=False, inicio_teste=ex.INICIO_TESTE_2018, periodos=ex.PERIODOS_2018)
    todos = todos[todos["periodo"] == ex.ROTULO].reset_index(drop=True)
    pd.testing.assert_frame_equal(prev, todos, check_exact=True)
    t2 = tend.copy()
    t2.loc[t2["semana"] > ex.ULTIMO_ALVO, ["intensidade", "momentum_14d"]] = 99.0
    pd.testing.assert_frame_equal(ex.comparar(t2), met, check_exact=True)


def test_metricas_so_com_as_previsoes_de_2018(tend, prev, met):
    assert list(met.columns) == ex.COLUNAS_METRICAS
    assert set(met["periodo"]) == {ex.ROTULO} and len(met) == 2 * 3 * 6           # tipos x horizontes x modelos
    so_2018 = metricas(prev, escala_mase(tend))
    j = met.merge(so_2018, on=CHAVE, validate="1:1")
    for c in ("n", "mae", "ganho_vs_b0_puro", "ic95_inf", "ic95_sup", "mase", "wape"):
        assert np.array_equal(j[c + "_x"].to_numpy(dtype=float), j[c + "_y"].to_numpy(dtype=float)), c
    h1 = met[met["horizonte"] == 1]
    assert (h1["n_origens"] == 27).all() and (h1["n_blocos"] == 7).all()     # 27 origens em blocos de 28 dias


def _met(ganhos: dict[str, tuple[float, float | None]]) -> pd.DataFrame:
    """Métricas mínimas: A_MOMENTUM a 1 semana por tipo, mais linhas que a regra tem de ignorar."""
    linhas = [{"tipo": t, "horizonte": 1, "modelo_codigo": "A_MOMENTUM", "periodo": ex.ROTULO, "n": 100,
               "n_origens": 27, "n_blocos": 7, "ganho_vs_b0_puro": g, "ic95_inf": inf,
               "ic95_sup": None if inf is None else g + 0.05} for t, (g, inf) in ganhos.items()]
    for t in ("categoria", "cor", "tecido"):
        linhas.append({"tipo": t, "horizonte": 4, "modelo_codigo": "A_MOMENTUM", "periodo": ex.ROTULO, "n": 100,
                       "n_origens": 24, "n_blocos": 6, "ganho_vs_b0_puro": 0.5, "ic95_inf": 0.4, "ic95_sup": 0.6})
        linhas.append({"tipo": t, "horizonte": 1, "modelo_codigo": "A_GT", "periodo": ex.ROTULO, "n": 100,
                       "n_origens": 27, "n_blocos": 7, "ganho_vs_b0_puro": 0.5, "ic95_inf": 0.4, "ic95_sup": 0.6})
    return pd.DataFrame(linhas)


@pytest.mark.parametrize("ganhos, esperado", [
    ({"categoria": (0.10, 0.02), "cor": (0.05, 0.01), "tecido": (-0.02, -0.06)}, "confirmada"),
    ({"categoria": (0.10, 0.02), "cor": (0.05, -0.01), "tecido": (-0.02, -0.06)}, "não confirmada com significância"),
    ({"categoria": (0.10, 0.02), "cor": (0.05, None), "tecido": (-0.02, -0.06)}, "não confirmada com significância"),
    ({"categoria": (0.10, 0.02), "cor": (-0.01, -0.04), "tecido": (-0.02, -0.06)}, "refutada"),
    ({"categoria": (0.10, 0.02), "cor": (0.0, -0.03)}, "refutada"),
])
def test_leitura_h3(ganhos, esperado):
    leitura = ex.leitura_h3(_met(ganhos))
    assert list(leitura.columns) == ex.COLUNAS_LEITURA and len(leitura) == 1
    r = leitura.iloc[0]
    assert (r["hipotese"], r["periodo"], r["resultado"]) == ("H3", ex.ROTULO, esperado)
    assert "categoria: ganho +0.1000" in r["detalhe"]
    assert ("tecido: sem previsões" in r["detalhe"]) == ("tecido" not in ganhos)


def test_saida_so_em_csv_com_precisao_total(met, tmp_path):
    leitura = ex.leitura_h3(met)
    caminhos = ex.gravar(met, leitura, tmp_path)
    assert [c.name for c in caminhos] == ["G_previsao_atributo_2018.csv", "G_previsao_atributo_2018_leitura.csv"]
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(c.name for c in caminhos)
    lido = pd.read_csv(caminhos[0])
    assert list(lido.columns) == ex.COLUNAS_METRICAS and len(lido) == len(met)
    for c in ("mae", "ganho_vs_b0_puro", "ic95_inf", "rmse"):
        assert np.array_equal(lido[c].to_numpy(dtype=float), met[c].to_numpy(dtype=float)), c
    assert pd.read_csv(caminhos[1])["resultado"].tolist() == leitura["resultado"].tolist()
    assert b"\r\n" not in caminhos[0].read_bytes()


def test_modulo_nao_escreve_nas_bases():
    fonte = inspect.getsource(ex)
    assert not re.search(r"\b(INSERT|UPDATE|DELETE|CREATE|DROP|TRUNCATE|ALTER|COPY|GRANT)\b", fonte)
    assert "loader" not in fonte and "controlo" not in fonte and "SET TRANSACTION READ ONLY" in fonte
