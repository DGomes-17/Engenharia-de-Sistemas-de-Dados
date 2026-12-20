"""Início do teste da previsão por atributo como parâmetro (E24), com dados sintéticos.

O início do teste decide a seleção dos termos, a padronização dos sinais, as origens avaliadas e o rótulo do período.
Por omissão fica o valor da Fase 6 (2019-01-07); a regressão bit a bit com dw.fact_previsao está em
tests/test_fase6_inicio_teste.py. Aqui: a chamada sem parâmetros é igual à explícita, o parâmetro só desloca o
período, e o que pertence ao teste (semanas a partir do início) não entra na seleção nem nos desvios-padrão.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.analise import previsao

pytestmark = pytest.mark.unitario
T = pd.Timestamp
W = pd.Timedelta(weeks=1)
FIM_LONGO, FIM_CURTO = T("2020-01-06"), T("2019-03-25")     # o longo chega ao 2.º período da Fase 6
INICIO_2018, FIM_2018 = T("2018-07-02"), T("2018-12-31")
PERIODOS_2018 = ((FIM_2018, "2018-07-02_a_2018-12-31"), (None, "depois"))
# termo 9: cobertura desde a 71.ª semana; 46% das semanas antes de 2018-07-02 e 55% das anteriores a 2019-01-07
TARDIO, INICIO_TARDIO = 9, 70


def _tendencia(fim: pd.Timestamp = FIM_CURTO, com_tardio: bool = False, semente: int = 3) -> pd.DataFrame:
    """Um só tipo (o custo do prever cresce com os tipos e as origens; a lógica é a mesma em todos)."""
    rng = np.random.default_rng(semente)
    semanas = pd.date_range("2016-01-04", fim, freq="7D")
    n, linhas = len(semanas), []
    for k in (1, 2, 3) + ((TARDIO,) if com_tardio else ()):
        sazonal = 1 + 0.5 * np.sin(np.arange(n) * 2 * np.pi / 52 + k)
        d = pd.DataFrame({"atributo_key": k, "tipo": "categoria", "semana": semanas,
                          "intensidade": np.exp(rng.normal(0, 0.3, n)) * sazonal,
                          "momentum_14d": rng.normal(0, 1 + k / 4, n), "aceleracao_7d": rng.normal(0, 1, n),
                          "interesse_homologo_gt": rng.normal(0, 5, n)})
        linhas.append(d.iloc[INICIO_TARDIO:] if k == TARDIO else d)
    return pd.concat(linhas, ignore_index=True)


def _alterar_valores_desde(t: pd.DataFrame, inicio: pd.Timestamp) -> pd.DataFrame:
    """Muda todos os valores das semanas >= início, sem criar nem apagar semanas."""
    t2 = t.copy()
    f = t2["semana"] >= inicio
    t2.loc[f, "intensidade"] = t2.loc[f, "intensidade"] * 3 + 1
    t2.loc[f, ["momentum_14d", "aceleracao_7d"]] = 5.0
    t2.loc[f, "interesse_homologo_gt"] = 50.0
    return t2


def _desvios(m: dict[str, pd.DataFrame], inicio: pd.Timestamp | None) -> pd.DataFrame:
    """Desvio-padrão usado na padronização, por termo e sinal, recuperado de s / s_z na tabela das origens."""
    kw = {} if inicio is None else {"inicio_teste": inicio}
    termos = previsao.selecionar_termos(m, **kw)
    d = previsao.tabela_origens(m, termos, 4, **kw)
    return pd.DataFrame({s: (d[s] / d[s + "_z"]).groupby(d["atributo_key"]).median() for s in ("s2", "s3", "g1")})


@pytest.fixture(scope="module")
def longa() -> pd.DataFrame:
    return _tendencia(FIM_LONGO)


@pytest.fixture(scope="module")
def base(longa) -> pd.DataFrame:
    return previsao.prever(longa, com_ets=False)


@pytest.fixture(scope="module")
def p2018(longa) -> pd.DataFrame:
    return previsao.prever(longa, com_ets=False, inicio_teste=INICIO_2018, periodos=PERIODOS_2018)


def test_valores_por_omissao_sao_os_da_fase6():
    assert previsao.INICIO_TESTE == T("2019-01-07")
    assert previsao.PERIODOS == ((T("2019-12-16"), "2019"), (None, "2019-12-23_a_2020-02"))


def test_chamada_sem_parametros_igual_a_explicita(longa, base):
    explicita = previsao.prever(longa, com_ets=False, inicio_teste=T("2019-01-07"),
                                periodos=((T("2019-12-16"), "2019"), (None, "2019-12-23_a_2020-02")))
    pd.testing.assert_frame_equal(base, explicita, check_exact=True)
    assert base["origem"].min() == previsao.INICIO_TESTE
    assert set(base["periodo"]) == {"2019", "2019-12-23_a_2020-02"}


def test_rotulos_dos_periodos():
    origens = pd.Series(pd.to_datetime(["2018-07-02", "2018-12-31", "2019-01-07", "2019-12-16", "2019-12-23"]))
    assert list(previsao.rotular_periodos(origens)) == ["2019", "2019", "2019", "2019", "2019-12-23_a_2020-02"]
    assert list(previsao.rotular_periodos(origens, PERIODOS_2018)) == [
        "2018-07-02_a_2018-12-31", "2018-07-02_a_2018-12-31", "depois", "depois", "depois"]


def test_inicio_desloca_as_origens_e_o_rotulo(p2018):
    p = p2018
    assert (p.groupby(["tipo", "modelo_codigo", "horizonte"])["origem"].min() == INICIO_2018).all()
    assert set(p.loc[p["origem"] <= FIM_2018, "periodo"]) == {"2018-07-02_a_2018-12-31"}
    assert set(p.loc[p["origem"] > FIM_2018, "periodo"]) == {"depois"}
    # 27 origens semanais no 2.º semestre de 2018, em todos os modelos e horizontes
    assert (p[p["origem"] <= FIM_2018].groupby(["tipo", "modelo_codigo", "horizonte"])["origem"].nunique() == 27).all()
    assert (p["corte"] >= INICIO_2018).all() and (p["corte"] <= p["origem"]).all()


def test_inicio_nao_muda_o_resto(base, p2018):
    """Mesmos modelos, horizontes, colunas e convenção de datas; nas origens comuns, o sazonal ingénuo, o valor real
    e o corte (1.ª origem do mês) são iguais."""
    p = p2018
    assert list(p.columns) == list(base.columns)
    assert set(p["modelo_codigo"]) == set(base["modelo_codigo"]) and set(p["horizonte"]) == set(base["horizonte"])
    assert (p["alvo"] == p["origem"] + p["horizonte"] * W).all()
    chave = ["tipo", "modelo_codigo", "horizonte", "atributo_key", "origem"]
    j = base.merge(p, on=chave, validate="1:1")
    assert len(j) == len(base)
    for c in ("y", "y_naive", "corte", "alvo"):
        pd.testing.assert_series_equal(j[c + "_x"], j[c + "_y"], check_names=False)
    b0 = j[j["modelo_codigo"] == "A_B0_PURO"]
    pd.testing.assert_series_equal(b0["previsto_x"], b0["previsto_y"], check_names=False)


def test_regressoes_do_2018_so_treinam_com_alvos_terminados_no_corte():
    m = previsao.series(_tendencia())["categoria"]
    d = previsao.tabela_origens(m, previsao.selecionar_termos(m, INICIO_2018), 8, INICIO_2018)
    base = previsao._regressoes(d, inicio_teste=INICIO_2018)
    corte = T("2018-10-01")
    d2 = d.copy()
    d2.loc[d2["alvo"] >= corte, "y"] += 3.0
    alt = previsao._regressoes(d2, inicio_teste=INICIO_2018)
    sel = lambda p: p[p["corte"] == corte].sort_values(["modelo_codigo", "atributo_key", "origem"])["previsto"]
    assert len(sel(base)) > 20 and np.allclose(sel(base).to_numpy(), sel(alt).to_numpy())


def test_ets_usa_as_origens_desde_o_inicio(monkeypatch):
    origens_pedidas = []

    def ets_falso(m, termos, origens):
        origens_pedidas.append(origens[0])
        return {(k, o): np.arange(1.0, 10.0) for k in termos for o in origens}

    monkeypatch.setattr(previsao, "ets_por_origem", ets_falso)
    p = previsao.prever(_tendencia(), com_ets=True, inicio_teste=INICIO_2018, periodos=PERIODOS_2018)
    e = p[p["modelo_codigo"] == "A_ETS"]
    assert origens_pedidas and set(origens_pedidas) == {INICIO_2018}
    assert e["origem"].min() == INICIO_2018
    assert (e["previsto"] == e["horizonte"] + 1).all()          # alvo h = passo h + 1 desde a última semana observada


# ====================================================================== recusas
@pytest.mark.parametrize("inicio", [T("2018-07-01"), "2018-07-04", previsao.INICIO_ORIGENS, T("2017-06-05")])
def test_inicio_fora_das_origens_e_recusado(inicio):
    """Um início que não é uma origem semanal depois da 1.ª deixaria o ETS sem previsões (as chaves da cache não
    coincidiriam com as origens) ou as regressões sem treino nem padronização: recusa-se antes de calcular."""
    with pytest.raises(ValueError, match="inicio_teste"):
        previsao.prever(_tendencia(), com_ets=False, inicio_teste=inicio, periodos=PERIODOS_2018)


def test_inicio_como_data_igual_ao_timestamp():
    t = _tendencia()
    pd.testing.assert_frame_equal(
        previsao.prever(t, com_ets=False, inicio_teste=INICIO_2018.date(), periodos=PERIODOS_2018),
        previsao.prever(t, com_ets=False, inicio_teste=INICIO_2018, periodos=PERIODOS_2018), check_exact=True)


@pytest.mark.parametrize("periodos", [((FIM_2018, "a"), (T("2019-06-24"), "b")),
                                      ((T("2019-06-24"), "a"), (FIM_2018, "b"), (None, "c")),
                                      ((None, "a"), (None, "b"))])
def test_periodos_mal_formados_sao_recusados(periodos):
    """O último período fica sem limite e os outros vêm por ordem; de outro modo, o rótulo sairia trocado sem erro."""
    with pytest.raises(ValueError, match="periodos"):
        previsao.prever(_tendencia(), com_ets=False, inicio_teste=INICIO_2018, periodos=periodos)


# ====================================================================== anti-fuga
def test_selecao_nao_usa_semanas_desde_o_inicio():
    """Apagar ou mudar as semanas desde 2018-07-02 não muda os termos escolhidos com esse início. Com o início por
    omissão (2019-01-07) muda: o termo tardio só passa os 50% de cobertura com o 2.º semestre de 2018."""
    t = _tendencia(com_tardio=True)
    apagado = _alterar_valores_desde(t, INICIO_2018)
    f = apagado["semana"] >= INICIO_2018
    apagado.loc[f, ["intensidade", "interesse_homologo_gt"]] = np.nan
    for t2 in (_alterar_valores_desde(t, INICIO_2018), apagado):
        for tipo, m in previsao.series(t).items():
            m2 = previsao.series(t2)[tipo]
            assert previsao.selecionar_termos(m2, INICIO_2018) == previsao.selecionar_termos(m, INICIO_2018)
    cat, cat_apagado = previsao.series(t)["categoria"], previsao.series(apagado)["categoria"]
    assert TARDIO not in previsao.selecionar_termos(cat, INICIO_2018)
    assert TARDIO in previsao.selecionar_termos(cat) and TARDIO not in previsao.selecionar_termos(cat_apagado)


def test_padronizacao_nao_usa_semanas_desde_o_inicio():
    """Mudar os valores das semanas desde 2018-07-02 não muda os desvios-padrão com esse início; com o início por
    omissão mudam, porque as origens do 2.º semestre de 2018 entram na padronização."""
    t = _tendencia()
    t2 = _alterar_valores_desde(t, INICIO_2018)
    for tipo, m in previsao.series(t).items():
        m2 = previsao.series(t2)[tipo]
        base, alt = _desvios(m, INICIO_2018), _desvios(m2, INICIO_2018)
        assert base.notna().all().all() and base.shape == alt.shape
        np.testing.assert_allclose(base.to_numpy(), alt.to_numpy(), rtol=1e-12, atol=0)
        assert not np.allclose(_desvios(m, None).to_numpy(), _desvios(m2, None).to_numpy())
