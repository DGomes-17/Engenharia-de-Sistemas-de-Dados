"""Experiência de robustez da deteção precoce (P-04 a P-06), com dados sintéticos: referências, bootstrap por
conglomerado emparelhado e regras de leitura pré-registadas."""
from __future__ import annotations

import inspect

import numpy as np
import pandas as pd
import pytest

from src.analise import deteccao_precoce
from src.analise import experiencia_robustez as er

pytestmark = pytest.mark.unitario


@pytest.fixture(autouse=True)
def _modelos_rapidos(monkeypatch):
    monkeypatch.setitem(deteccao_precoce.PARAMETROS_HGB, "max_iter", 25)


def _variaveis(n: int = 2400, semente: int = 1) -> pd.DataFrame:
    """Produtos lançados de 2017 a 2019 (cortes de 2018 e de 2019 com treino e teste); alvo log-linear nos talões."""
    rng = np.random.default_rng(semente)
    lanc = pd.Timestamp("2017-01-01") + pd.to_timedelta(rng.integers(0, 1095, n), unit="D")
    tal = rng.poisson(4, (n, 2))
    alvo = rng.poisson(np.expm1(0.5 + 0.9 * np.log1p(tal.sum(axis=1))))
    v = pd.DataFrame({
        "produto_key": np.arange(1, n + 1), "categoria_key": rng.integers(1, 6, n), "cor_key": rng.integers(10, 14, n),
        "tecido_key": rng.integers(20, 23, n), "data_lancamento": lanc, "data_origem": lanc + pd.Timedelta(days=14),
        "mes": lanc.month, "lojas_abastecidas": rng.integers(1, 30, n), "stock_inicial": rng.integers(5, 200, n),
        "tal_d1_7": tal[:, 0], "tal_d8_14": tal[:, 1], "lojas_com_venda": rng.integers(0, 10, n),
        "alvo_d14_d84": alvo.astype("float64")})
    v["data_fim_alvo"] = v["data_origem"] + pd.Timedelta(days=69)
    v.loc[v["data_fim_alvo"] > pd.Timestamp("2020-02-23"), "alvo_d14_d84"] = np.nan
    v["aceleracao"] = np.log1p(v["tal_d8_14"]) - np.log1p(v["tal_d1_7"])
    v["tal_por_loja"] = (v["tal_d1_7"] + v["tal_d8_14"]) / v["lojas_abastecidas"]
    v["venda_sobre_stock"] = (v["tal_d1_7"] + v["tal_d8_14"]) / v["stock_inicial"]
    for papel in ("categoria", "cor", "tecido"):
        v[f"gt_{papel}_nivel"] = rng.normal(0, 5, n)
        v[f"gt_{papel}_homologo"] = rng.normal(0, 5, n)
    return v


# ====================================================================== referências e previsões
def test_referencia_loglinear_recupera_a_relacao_do_treino():
    x = np.arange(0, 40)
    treino = pd.DataFrame({"tal_d1_7": x, "tal_d8_14": 0, "alvo_d14_d84": np.expm1(1.0 + 0.8 * np.log1p(x))})
    teste = pd.DataFrame({"tal_d1_7": [0, 5, 100], "tal_d8_14": [0, 5, 0]})
    np.testing.assert_allclose(er.referencia_loglinear(treino, teste),
                               np.expm1(1.0 + 0.8 * np.log1p([0, 10, 100])), rtol=1e-9)


def test_referencia_loglinear_sem_variacao_nos_taloes_preve_a_media():
    treino = pd.DataFrame({"tal_d1_7": [0, 0, 0], "tal_d8_14": [0, 0, 0], "alvo_d14_d84": [0.0, 3.0, 8.0]})
    previsto = er.referencia_loglinear(treino, pd.DataFrame({"tal_d1_7": [7], "tal_d8_14": [1]}))
    assert previsto == pytest.approx([np.expm1(np.log1p([0.0, 3.0, 8.0]).mean())])


def test_semana_de_lancamento_e_a_segunda_feira():
    s = er.semana_de_lancamento(pd.Series([pd.Timestamp("2018-01-01"), pd.Timestamp("2018-01-07"), pd.Timestamp("2018-01-08 15:00")]))
    assert list(s) == list(pd.to_datetime(["2018-01-01", "2018-01-01", "2018-01-08"]))


def test_previsoes_e_metricas_dos_cortes_de_2018_e_iguais_a_avaliacao_em_2019():
    var = _variaveis()
    prev = er.previsoes(var, er.CORTES_2018)
    assert prev["valor_real"].notna().all()
    produtos = {k: frozenset(g["produto_key"]) for k, g in prev.groupby(["data_corte", "modelo_codigo"])}
    cortes, modelos = {c for c, _ in produtos}, {m for _, m in produtos}
    assert len(cortes) == 4 and modelos == {*er.CATALOGO, er.LOGLINEAR, er.REGRA}
    assert all(len({produtos[(c, m)] for m in modelos}) == 1 for c in cortes)       # a mesma coorte em todos
    assert (prev["semana_lancamento"].dt.day_of_week == 0).all()
    regra = prev[prev["modelo_codigo"] == er.REGRA].merge(var, on="produto_key")
    assert (regra["valor_previsto"] == regra["tal_d1_7"] + regra["tal_d8_14"]).all()

    todas, ic, leit = er.calcular(var, replicas=20)
    _, oficial = deteccao_precoce.avaliar(var, operacional=False, com_alertas=False)
    assert er.diferencas_da_oficial(todas[todas["variante"] == "referencia_2019"], oficial) == []
    alterada = oficial.assign(wape=oficial["wape"] + np.where(oficial.index == 0, 1e-6, 0))
    assert len(er.diferencas_da_oficial(todas[todas["variante"] == "referencia_2019"], alterada)) == 1
    guardar = er.a_guardar(todas)
    assert set(guardar.loc[guardar["variante"] == "referencia_2019", "modelo_codigo"]) == {er.LOGLINEAR, er.REGRA}
    assert len(guardar[guardar["variante"] == "retroativo_2018"]) == 4 * 7
    regra = guardar[guardar["modelo_codigo"] == er.REGRA]
    assert regra[["wape", "smape", "rmse"]].isna().all().all() and (regra["n_treino"] == 0).all()
    assert set(ic["periodo"]) == {"2018", "2019"} and len(ic) == 2 * (4 * 3 + 2)
    assert set(leit["hipotese"]) == {"P-04", "P-05", "H1", "H2", "P-06 log-linear"}


# ====================================================================== bootstrap emparelhado
def _previsoes_sinteticas(semente: int = 3) -> pd.DataFrame:
    """4 cortes, 12 semanas de lançamento cada. M2 = alvo exato; M3 = M2; M0 e M1 com ruído; regra e log-linear."""
    rng = np.random.default_rng(semente)
    linhas = []
    for c, corte in enumerate(pd.to_datetime(["2018-01-01", "2018-04-01", "2018-07-01", "2018-10-01"])):
        n = 240
        semanas = corte + pd.to_timedelta(7 * rng.integers(0, 12, n), unit="D")
        y = rng.poisson(20, n).astype("float64") + 1
        modelos = {er.M2: y, er.M3: y.copy(), er.M0: y * rng.lognormal(0, 0.6, n), er.M1: y * rng.lognormal(0, 0.6, n),
                   er.REGRA: y / 5 + rng.normal(0, 2, n), er.LOGLINEAR: y * rng.lognormal(0, 0.3, n)}
        for m, yh in modelos.items():
            linhas.append(pd.DataFrame({"modelo_codigo": m, "produto_key": np.arange(n) + 1000 * c, "data_corte": corte,
                                        "valor_previsto": yh, "valor_real": y, "semana_lancamento": semanas}))
    return pd.concat(linhas, ignore_index=True)


def test_bootstrap_emparelhado_modelos_iguais_tem_diferenca_e_ic_nulos():
    ic = er.intervalos(_previsoes_sinteticas(), "2018", replicas=60)
    m3 = ic[(ic["modelo_a"] == er.M3) & (ic["modelo_b"] == er.M2)]
    assert len(m3) == 3 and (m3[["diferenca", "ic95_inf", "ic95_sup"]] == 0).all().all()
    assert (m3["cortes_a_melhor"] == 0).all()


def test_bootstrap_modelo_exato_melhor_com_ic_a_excluir_zero():
    ic = er.intervalos(_previsoes_sinteticas(), "2018", replicas=60)
    w = ic[(ic["modelo_a"] == er.M2) & (ic["modelo_b"] == er.M0) & (ic["metrica"] == "wape")].iloc[0]
    assert w["diferenca"] < 0 and w["ic95_sup"] < 0 and w["cortes_a_melhor"] == 4 and w["n_cortes"] == 4
    assert w["ic95_inf"] <= w["diferenca"] <= w["ic95_sup"]
    assert not ((ic["modelo_b"] == er.REGRA) & (ic["metrica"] == "wape")).any()    # a regra não tem WAPE


def test_bootstrap_deterministico_com_a_semente():
    prev = _previsoes_sinteticas()
    pd.testing.assert_frame_equal(er.intervalos(prev, "2018", replicas=30), er.intervalos(prev, "2018", replicas=30))
    assert not er.intervalos(prev, "2018", replicas=30, semente=1).equals(er.intervalos(prev, "2018", replicas=30))


def test_sem_previsoes_nao_ha_intervalos():
    assert er.intervalos(_previsoes_sinteticas().iloc[0:0], "2018").empty


# ====================================================================== regras de leitura
def _ic(periodo, a, b, metrica, diferenca, inf, sup, melhor, n=4):
    return {"periodo": periodo, "modelo_a": a, "modelo_b": b, "metrica": metrica, "n_cortes": n, "n_teste": 1000,
            "media_a": np.nan, "media_b": np.nan, "diferenca": diferenca, "ic95_inf": inf, "ic95_sup": sup,
            "cortes_a_melhor": melhor, "replicas": 2000, "semente": 0}


def _resultado(leit, hipotese, periodo, contem=""):
    s = leit[(leit["hipotese"] == hipotese) & (leit["periodo"] == periodo) & leit["regra"].str.contains(contem)]
    return s["resultado"].iloc[0]


@pytest.mark.parametrize("dif, inf, sup, melhor, esperado", [
    (-0.05, -0.08, -0.01, 4, "mantém-se"),
    (-0.05, -0.09, 0.01, 3, "melhora em média, sem significância"),
    (-0.05, -0.08, -0.01, 2, "não cumpre a regra: IC exclui 0, mas menos de 3 cortes"),
    (0.02, -0.01, 0.05, 1, "sai do relatório"),
])
def test_leitura_p05(dif, inf, sup, melhor, esperado):
    leit = er.leituras(pd.DataFrame([_ic("2019", er.M2, er.M0, "wape", dif, inf, sup, melhor)]))
    assert _resultado(leit, "P-05", "2019") == esperado


def test_leitura_p04_conta_as_metricas_a_favor_do_gt():
    ic = pd.DataFrame([_ic("2019", er.M1, er.M0, "wape", -0.03, -0.05, -0.01, 4),
                       _ic("2019", er.M1, er.M0, "spearman", 0.02, 0.01, 0.03, 4),
                       _ic("2019", er.M1, er.M0, "prec_top10", 0.01, -0.02, 0.04, 3),
                       _ic("2019", er.M3, er.M2, "wape", -0.01, -0.03, 0.01, 3),
                       _ic("2019", er.M3, er.M2, "spearman", -0.01, -0.02, 0.00, 1),
                       _ic("2019", er.M3, er.M2, "prec_top10", 0.03, 0.01, 0.05, 4)])
    leit = er.leituras(ic)
    assert _resultado(leit, "P-04", "2019", er.M1) == "ajuda"
    assert _resultado(leit, "P-04", "2019", er.M3) == "sem ganho consistente"


@pytest.mark.parametrize("linha, esperado", [
    (_ic("2018", er.M2, er.M0, "wape", -0.04, -0.07, -0.01, 3), "confirmada"),
    (_ic("2018", er.M2, er.M0, "wape", -0.04, -0.07, 0.01, 4), "não confirmada com significância"),
    (_ic("2018", er.M2, er.M0, "wape", -0.04, -0.07, -0.01, 2), "não confirmada (condição dos cortes falha)"),
    (_ic("2018", er.M2, er.M0, "wape", 0.01, -0.02, 0.04, 2), "refutada"),
])
def test_leitura_h1(linha, esperado):
    assert _resultado(er.leituras(pd.DataFrame([linha])), "H1", "2018") == esperado


@pytest.mark.parametrize("dif, inf, sup, esperado", [
    (0.08, 0.02, 0.13, "confirmada"), (0.03, -0.02, 0.08, "não confirmada com significância"),
    (-0.02, -0.06, 0.03, "refutada"), (0.0, -0.03, 0.03, "refutada")])
def test_leitura_h2(dif, inf, sup, esperado):
    leit = er.leituras(pd.DataFrame([_ic("2018", er.M2, er.REGRA, "prec_top10", dif, inf, sup, 3)]))
    assert _resultado(leit, "H2", "2018") == esperado


def test_leitura_loglinear_por_periodo():
    ic = pd.DataFrame([_ic("2018", er.M2, er.LOGLINEAR, "wape", -0.02, -0.04, 0.01, 3),
                       _ic("2019", er.M2, er.LOGLINEAR, "wape", -0.01, -0.03, 0.01, 2)])
    leit = er.leituras(ic)
    assert _resultado(leit, "P-06 log-linear", "2018") == "bate"
    assert _resultado(leit, "P-06 log-linear", "2019") == "não bate"


# ====================================================================== parâmetros da P-10 (valor atual por omissão)
# Valores de `intervalos(_previsoes_sinteticas(), "2018", replicas=30)` calculados com o código anterior aos
# parâmetros `comparacoes` e `so_ordenacao` (commit e722cf5): o comportamento por omissão não pode mudar.
ANTES_DOS_PARAMETROS = [
    ("P_M2_TALOES", "P_M0", "wape", -0.5436220765922704, -0.5654689412822677, -0.5156343230374643, 4),
    ("P_M2_TALOES", "P_M0", "spearman", 0.6602611317240991, 0.6208002940246835, 0.6939496137480992, 4),
    ("P_M2_TALOES", "P_M0", "prec_top10", 0.71875, 0.6609588675213675, 0.818246307134894, 4),
    ("P_M1_GT", "P_M0", "wape", 0.03840387395966416, -0.010849107147389571, 0.0784384820782707, 0),
    ("P_M1_GT", "P_M0", "spearman", -0.003220011946770629, -0.07882999462572857, 0.05700079295437586, 3),
    ("P_M1_GT", "P_M0", "prec_top10", 0.010416666666666685, -0.043314608549662896, 0.20107548972766362, 3),
    ("P_M3_TALOES_GT", "P_M2_TALOES", "wape", 0.0, 0.0, 0.0, 0),
    ("P_M3_TALOES_GT", "P_M2_TALOES", "spearman", 0.0, 0.0, 0.0, 0),
    ("P_M3_TALOES_GT", "P_M2_TALOES", "prec_top10", 0.0, 0.0, 0.0, 0),
    ("P_M2_TALOES", "R_REGRA_D14", "spearman", 0.5575732073384214, 0.5413138812823997, 0.6101182688840945, 4),
    ("P_M2_TALOES", "R_REGRA_D14", "prec_top10", 0.625, 0.562681349648741, 0.7055492724867725, 4),
    ("P_M2_TALOES", "R_LOGLINEAR_D14", "wape", -0.2454045657358232, -0.25323140077204953, -0.23581438626742157, 4),
    ("P_M2_TALOES", "R_LOGLINEAR_D14", "spearman", 0.41562195194835416, 0.38999950485595136, 0.44685641401174575, 4),
    ("P_M2_TALOES", "R_LOGLINEAR_D14", "prec_top10", 0.5416666666666667, 0.46833284559643257, 0.6479190589000371, 4),
]


def test_intervalos_por_omissao_iguais_aos_de_antes_dos_parametros():
    ic = er.intervalos(_previsoes_sinteticas(), "2018", replicas=30)
    assert list(zip(ic["modelo_a"], ic["modelo_b"], ic["metrica"])) == [v[:3] for v in ANTES_DOS_PARAMETROS]
    np.testing.assert_allclose(ic[["diferenca", "ic95_inf", "ic95_sup"]].to_numpy(dtype="float64"),
                               [v[3:6] for v in ANTES_DOS_PARAMETROS], rtol=0, atol=1e-12)
    assert list(ic["cortes_a_melhor"]) == [v[6] for v in ANTES_DOS_PARAMETROS]


def test_parametros_da_p10_tem_o_valor_atual_por_omissao():
    p = inspect.signature(er.intervalos).parameters
    assert p["comparacoes"].default is er.COMPARACOES and p["so_ordenacao"].default is er.SO_ORDENACAO
    prev = _previsoes_sinteticas()
    pd.testing.assert_frame_equal(er.intervalos(prev, "2018", replicas=30),
                                  er.intervalos(prev, "2018", replicas=30, comparacoes=er.COMPARACOES,
                                                so_ordenacao=er.SO_ORDENACAO))


def _com_modelo_extra(prev: pd.DataFrame, codigo: str = "R_EXTRA") -> pd.DataFrame:
    """Acrescenta um modelo só de ordenação com valor para todos os produtos (a coorte não muda)."""
    extra = prev[prev["modelo_codigo"] == er.REGRA].assign(modelo_codigo=codigo)
    extra["valor_previsto"] = extra["valor_real"] * 2 + extra["produto_key"] % 7
    return pd.concat([prev, extra], ignore_index=True)


def test_comparacoes_alargadas_mantem_as_linhas_anteriores_e_o_sorteio():
    prev = _previsoes_sinteticas()
    base = er.intervalos(prev, "2018", replicas=30)
    ic = er.intervalos(_com_modelo_extra(prev), "2018", replicas=30, comparacoes=[*er.COMPARACOES, (er.M2, "R_EXTRA")],
                       so_ordenacao={er.REGRA, "R_EXTRA"})
    pd.testing.assert_frame_equal(ic.iloc[:len(base)].reset_index(drop=True), base)     # diferença 0
    novas = ic.iloc[len(base):]
    assert list(zip(novas["modelo_b"], novas["metrica"])) == [("R_EXTRA", "spearman"), ("R_EXTRA", "prec_top10")]


def test_modelo_so_de_ordenacao_nao_tem_wape_calculada():
    prev = _com_modelo_extra(_previsoes_sinteticas())
    dados = er._por_corte(prev, [er.M2, "R_EXTRA"])
    t = er._tabela(dados, [er.M2, "R_EXTRA"], so_ordenacao={"R_EXTRA"})
    k = er.METRICAS.index("wape")
    assert np.isnan(t[:, 1, k]).all() and not np.isnan(t[:, 0, k]).any()
    reps = er.bootstrap(dados, [er.M2, "R_EXTRA"], replicas=3, so_ordenacao={"R_EXTRA"})
    assert np.isnan(reps[:, :, 1, k]).all() and not np.isnan(reps[:, :, 0, k]).any()
