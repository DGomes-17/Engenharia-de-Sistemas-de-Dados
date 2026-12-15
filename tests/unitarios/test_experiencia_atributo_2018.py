"""Experiência da previsão por atributo nas origens do 2.º semestre de 2018 (E24), com dados sintéticos.

Só as origens de 2018-07-02 a 2018-12-31 entram nas previsões e nas métricas; as semanas depois do último alvo não
mudam nada; a regra de leitura da H3 (P-09 em docs/ideias.md) dá as três classes por tipo, as três leituras e o
qualificador; a saída é um só CSV.
"""
from __future__ import annotations

import inspect
import re
from datetime import date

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


FAVOR_SIG, FAVOR, CONTRA = "a favor com significância", "a favor sem significância", "contra"


def _met(ganhos: dict[str, tuple[float, float | None, float]]) -> pd.DataFrame:
    """Métricas mínimas: por tipo, (ganho face ao B0 puro, limite inferior do IC, ganho face ao B0 com constante) do
    A_MOMENTUM a 1 semana e o viés do A_B0_PURO, mais linhas que a regra tem de ignorar."""
    linhas = []
    for i, (t, (g, inf, gc)) in enumerate(ganhos.items()):
        linhas.append({"tipo": t, "horizonte": 1, "modelo_codigo": "A_MOMENTUM", "periodo": ex.ROTULO, "n": 100,
                       "n_origens": 27, "n_blocos": 7, "ganho_vs_b0_puro": g, "ganho_vs_b0_const": gc,
                       "ic95_inf": inf, "ic95_sup": None if inf is None else g + 0.05, "vies": 0.9})
        linhas.append({"tipo": t, "horizonte": 1, "modelo_codigo": "A_B0_PURO", "periodo": ex.ROTULO, "n": 100,
                       "n_origens": 27, "n_blocos": 7, "ganho_vs_b0_puro": 0.0, "ganho_vs_b0_const": -0.1,
                       "ic95_inf": 0.0, "ic95_sup": 0.0, "vies": 0.01 * (i + 1)})
    for t in ("categoria", "cor", "tecido"):
        for h, codigo in ((4, "A_MOMENTUM"), (1, "A_GT")):
            linhas.append({"tipo": t, "horizonte": h, "modelo_codigo": codigo, "periodo": ex.ROTULO, "n": 100,
                           "n_origens": 27, "n_blocos": 7, "ganho_vs_b0_puro": 0.5, "ganho_vs_b0_const": 0.5,
                           "ic95_inf": 0.4, "ic95_sup": 0.6, "vies": 0.9})
    return pd.DataFrame(linhas)


@pytest.mark.parametrize("ganhos, esperado, classes", [
    ({"categoria": (0.10, 0.02, 0.05), "cor": (0.05, 0.01, 0.02), "tecido": (-0.02, -0.06, -0.03)},
     "confirmada", [FAVOR_SIG, FAVOR_SIG, CONTRA]),
    ({"categoria": (0.10, 0.02, 0.05), "cor": (0.05, 0.0, 0.02), "tecido": (-0.02, -0.06, -0.03)},
     "não confirmada com significância", [FAVOR_SIG, FAVOR, CONTRA]),
    ({"categoria": (0.10, 0.02, 0.05), "cor": (0.05, None, 0.02), "tecido": (-0.02, -0.06, -0.03)},
     "não confirmada com significância", [FAVOR_SIG, FAVOR, CONTRA]),
    ({"categoria": (0.10, 0.02, 0.05), "cor": (-0.01, -0.04, -0.03), "tecido": (-0.02, -0.06, -0.03)},
     "refutada", [FAVOR_SIG, CONTRA, CONTRA]),
    ({"categoria": (0.10, 0.02, 0.05), "cor": (0.0, -0.03, -0.01)},
     "refutada", [FAVOR_SIG, CONTRA, "sem previsões"]),
])
def test_leitura_h3(ganhos, esperado, classes):
    resultado, tab = ex.leitura_h3(_met(ganhos))
    assert resultado == esperado
    assert list(tab.columns) == ex.COLUNAS_LEITURA and tab["tipo"].tolist() == list(ex.TIPOS)
    assert tab["classe"].tolist() == classes
    linha = tab.set_index("tipo").loc["categoria"]
    assert (linha["ganho_vs_b0_puro"], linha["ic95_inf"], linha["n_blocos"]) == (0.10, 0.02, 7)
    assert linha["vies_b0_puro"] == 0.01                       # o viés do B0 publica-se ao lado


def test_qualificador_so_nos_tipos_a_favor_sem_ganho_face_a_constante():
    """Tipo a favor com ganho face ao B0 com constante <= 0: parte do ganho pode vir de uma mudança de nível."""
    ganhos = {"categoria": (0.10, 0.02, 0.0), "cor": (0.05, -0.01, -0.02), "tecido": (-0.02, -0.06, -0.03)}
    _, tab = ex.leitura_h3(_met(ganhos))
    assert tab["qualificador_nivel"].tolist() == [True, True, False]
    ganhos["categoria"] = (0.10, 0.02, 0.01)
    assert ex.leitura_h3(_met(ganhos))[1]["qualificador_nivel"].tolist() == [False, True, False]


def test_saida_e_um_so_csv_com_precisao_total(met, tmp_path):
    # pasta por nome: com uma assinatura diferente, a chamada falha em vez de gravar na pasta do Anexo G
    caminho = ex.gravar(met, pasta=tmp_path)
    assert caminho.name == "G_previsao_atributo_2018s2.csv"
    assert [p.name for p in tmp_path.iterdir()] == [caminho.name]
    lido = pd.read_csv(caminho)
    assert list(lido.columns) == ex.COLUNAS_METRICAS and len(lido) == len(met)
    for c in ("mae", "ganho_vs_b0_puro", "ic95_inf", "rmse"):
        assert np.array_equal(lido[c].to_numpy(dtype=float), met[c].to_numpy(dtype=float)), c
    assert b"\r\n" not in caminho.read_bytes()


def test_recusa_referencia_que_nao_cobre_o_ultimo_alvo():
    """Antes de 2019-03-04 a semana do último alvo fica de fora da leitura, e as últimas origens a 4 e 8 semanas
    faltariam sem erro; recusa-se antes de tocar no DW (por isso a ligação pode ser None)."""
    with pytest.raises(SystemExit, match="2019-03-04"):
        ex.ler_tendencia(None, date(2019, 3, 3))


def test_modulo_nao_escreve_nas_bases():
    fonte = inspect.getsource(ex)
    assert not re.search(r"\b(INSERT|UPDATE|DELETE|CREATE|DROP|TRUNCATE|ALTER|COPY|GRANT)\b", fonte)
    assert "loader" not in fonte and "controlo" not in fonte and "SET TRANSACTION READ ONLY" in fonte
