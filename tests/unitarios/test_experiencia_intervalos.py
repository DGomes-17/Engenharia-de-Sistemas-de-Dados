"""Intervalos de previsão empíricos do M2 (pré-registo P-12, parte A), com dados sintéticos: resíduos fora da dobra,
limites, cobertura, *interval score*, anti-fuga, verificações contra o DW e regra de leitura registada."""
from __future__ import annotations

from fractions import Fraction

import numpy as np
import pandas as pd
import pytest

from src.analise import deteccao_precoce
from src.analise import experiencia_intervalos as ei

pytestmark = pytest.mark.unitario


@pytest.fixture(autouse=True)
def _modelos_rapidos(monkeypatch):
    """Menos iterações do que na análise (300): as propriedades testadas não dependem do número de árvores."""
    monkeypatch.setitem(deteccao_precoce.PARAMETROS_HGB, "max_iter", 25)


def _variaveis(n: int = 2400, semente: int = 7) -> pd.DataFrame:
    """Produtos lançados de 2017 a 2019, i.i.d. no tempo: o alvo depende dos talões, com ruído log-normal."""
    rng = np.random.default_rng(semente)
    lanc = pd.Timestamp("2017-01-01") + pd.to_timedelta(rng.integers(0, 1095, n), unit="D")
    tal = rng.poisson(4, (n, 2))
    alvo = np.exp(0.5 + 0.9 * np.log1p(tal.sum(axis=1)) + rng.normal(0, 0.5, n))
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


# ====================================================================== funções puras
def test_desenho_registado():
    assert ei.MODELO == "P_M2_TALOES"
    assert list(ei.PERIODOS) == ["2018", "2019"]
    assert list(ei.PERIODOS["2018"]) == list(pd.to_datetime(["2018-01-01", "2018-04-01", "2018-07-01", "2018-10-01"]))
    assert list(ei.PERIODOS["2019"]) == list(pd.to_datetime(["2019-01-01", "2019-04-01", "2019-07-01", "2019-10-01"]))
    assert ei.NIVEIS == (0.80, 0.95)
    assert ei.BANDAS == {0.80: (Fraction(3, 4), Fraction(17, 20)), 0.95: (Fraction(37, 40), Fraction(39, 40))}


def test_residuos_na_escala_log1p():
    y, yh = np.array([0.0, 9.0, 99.0]), np.array([0.0, 4.0, 9.0])
    np.testing.assert_allclose(ei.residuos(y, yh), [0.0, np.log(10 / 5), np.log(100 / 10)], rtol=1e-12)


def test_quantis_com_interpolacao_linear():
    r = np.arange(11, dtype="float64")
    assert ei.quantis(r, 0.80) == pytest.approx((1.0, 9.0))
    assert ei.quantis(r, 0.95) == pytest.approx((0.25, 9.75))
    rng = np.random.default_rng(0)
    r = rng.normal(size=101)
    assert ei.quantis(r, 0.80) == (float(np.quantile(r, 0.10)), float(np.quantile(r, 0.90)))


def test_limites_cortam_em_zero_so_em_baixo():
    l, u = ei.limites(np.array([0.0, 9.0]), -1.0, 0.5)
    np.testing.assert_allclose(l, [0.0, np.expm1(np.log(10) - 1.0)], rtol=1e-12)
    np.testing.assert_allclose(u, [np.expm1(0.5), np.expm1(np.log(10) + 0.5)], rtol=1e-12)
    assert (l >= 0).all()


def test_interval_score_da_formula_de_gneiting_e_raftery():
    l, u = np.array([2.0, 2.0, 2.0]), np.array([6.0, 6.0, 6.0])
    y = np.array([4.0, 1.0, 9.0])
    # dentro: largura 4; abaixo: 4 + (2/0,2)·1 = 14; acima: 4 + (2/0,2)·3 = 34
    np.testing.assert_allclose(ei.interval_score(y, l, u, 0.20), [4.0, 14.0, 34.0])
    np.testing.assert_allclose(ei.interval_score(y, l, u, 0.05), [4.0, 44.0, 124.0])


def test_avaliar_intervalo_conta_os_extremos_como_cobertos():
    l, u = np.array([2.0, 2.0, 2.0, 2.0, 2.0]), np.array([6.0, 6.0, 6.0, 6.0, 6.0])
    y = np.array([2.0, 6.0, 4.0, 1.0, 9.0])
    m = ei.avaliar_intervalo(y, l, u, 0.80)
    assert m["n"] == 5 and m["falhas_acima"] == 1 and m["falhas_abaixo"] == 1
    assert m["cobertura"] == pytest.approx(3 / 5)
    assert m["largura_media"] == pytest.approx(4.0)
    assert m["media_real"] == pytest.approx(22 / 5)
    assert m["interval_score"] == pytest.approx((4 + 4 + 4 + 14 + 34) / 5)
    assert m["interval_score_relativo"] == pytest.approx(((4 + 4 + 4 + 14 + 34) / 5) / (22 / 5))


def test_cobertura_perto_da_nominal_com_ruido_iid_conhecido():
    """Com resíduos i.i.d. de distribuição conhecida, o intervalo dos quantis cobre perto do nominal."""
    rng = np.random.default_rng(3)
    r = rng.normal(0, 0.6, 20_000)
    yh = rng.uniform(50, 500, 20_000)
    y = np.expm1(np.log1p(yh) + rng.normal(0, 0.6, 20_000))
    for nivel, tol in ((0.80, 0.012), (0.95, 0.007)):
        l, u = ei.limites(yh, *ei.quantis(r, nivel))
        assert ei.avaliar_intervalo(y, l, u, nivel)["cobertura"] == pytest.approx(nivel, abs=tol)


# ====================================================================== experiência (dados sintéticos)
def test_intervalos_do_corte_usam_os_residuos_fora_da_dobra_do_treino():
    var = _variaveis()
    corte = pd.Timestamp("2019-04-01")
    linhas, detalhe, info = ei.intervalos_do_corte(var, corte)
    treino, teste = deteccao_precoce.treino_e_teste(var, corte)
    oof = deteccao_precoce.previsoes_fora_da_dobra(treino)[ei.MODELO]
    r = ei.residuos(treino["alvo_d14_d84"].to_numpy(), oof)
    assert info["n_treino"] == len(treino) and len(detalhe) == len(teste)
    assert info["limiar_p90"] == float(np.quantile(oof, 0.9))
    prev, _ = deteccao_precoce.previsoes_por_corte(var, corte, com_alertas=False)
    m2 = prev[prev["modelo_codigo"] == ei.MODELO]
    np.testing.assert_array_equal(detalhe["valor_previsto"].to_numpy(), m2["valor_previsto"].to_numpy())
    np.testing.assert_array_equal(detalhe["produto_key"].to_numpy(), m2["produto_key"].to_numpy())
    assert [x["nivel"] for x in linhas] == [0.80, 0.95]
    for x in linhas:
        assert (x["q_inf"], x["q_sup"]) == ei.quantis(r, x["nivel"])
        assert x["fator_inf"] == pytest.approx(np.exp(x["q_inf"])) and x["fator_sup"] == pytest.approx(np.exp(x["q_sup"]))
        assert x["n"] == int(teste["alvo_d14_d84"].notna().sum()) and x["n_treino"] == len(treino)
        assert x["periodo"] == "2019" and x["data_corte"] == corte.date()


def test_cobertura_perto_da_nominal_no_pipeline_com_dados_iid():
    """Sem deriva entre o treino e as coortes seguintes, a cobertura média fica perto da nominal."""
    tabela, _ = ei.calcular(_variaveis())
    assert len(tabela) == 2 * 4 * 2
    for nivel, tol in ((0.80, 0.06), (0.95, 0.04)):
        media = tabela[tabela["nivel"] == nivel]["cobertura"].mean()
        assert media == pytest.approx(nivel, abs=tol)


def test_mudar_os_alvos_do_teste_nao_muda_os_intervalos():
    """Anti-fuga: os limites só dependem do treino e das variáveis do teste conhecidas na origem."""
    var = _variaveis()
    corte = pd.Timestamp("2018-07-01")
    linhas, detalhe, _ = ei.intervalos_do_corte(var, corte)
    _, teste = deteccao_precoce.treino_e_teste(var, corte)
    alterado = var.copy()
    no_teste = alterado["produto_key"].isin(teste["produto_key"])
    alterado.loc[no_teste, "alvo_d14_d84"] = alterado.loc[no_teste, "alvo_d14_d84"] * 10 + 3
    linhas2, detalhe2, _ = ei.intervalos_do_corte(alterado, corte)
    for col in ("valor_previsto", "l_80", "u_80", "l_95", "u_95"):
        np.testing.assert_array_equal(detalhe[col].to_numpy(), detalhe2[col].to_numpy())
    assert [(x["q_inf"], x["q_sup"]) for x in linhas] == [(x["q_inf"], x["q_sup"]) for x in linhas2]
    assert linhas[0]["cobertura"] != linhas2[0]["cobertura"]


# ====================================================================== verificações antes de ler
def _oficial(prev: pd.DataFrame) -> pd.DataFrame:
    return prev[["produto_key", "data_corte", "valor_previsto"]].assign(
        classe_alerta=np.where(prev["valor_previsto"] >= 5.0, "aceleracao_forte", "sem_alerta"))


def test_verificacao_das_previsoes_e_das_classes_de_2019():
    prev = pd.DataFrame({"produto_key": [1, 2, 3, 4], "data_corte": pd.to_datetime(["2019-01-01"] * 2 + ["2019-04-01"] * 2),
                         "valor_previsto": [1.0, 7.0, 5.0, 4.999]})
    limiares = {pd.Timestamp("2019-01-01"): 5.0, pd.Timestamp("2019-04-01"): 5.0}
    oficial = _oficial(prev)
    v = ei.verificar_2019(prev, limiares, oficial)
    assert v == {"produtos": 4, "em_falta": 0, "diferenca_maxima": 0.0, "classes_diferentes": 0, "ok": True}
    alterado = oficial.assign(valor_previsto=oficial["valor_previsto"] + [0, 0, 1e-6, 0])
    v = ei.verificar_2019(prev, limiares, alterado)
    assert not v["ok"] and v["diferenca_maxima"] == pytest.approx(1e-6)
    v = ei.verificar_2019(prev, {**limiares, pd.Timestamp("2019-04-01"): 4.99}, oficial)
    assert not v["ok"] and v["classes_diferentes"] == 1
    v = ei.verificar_2019(prev, limiares, oficial.iloc[1:])
    assert not v["ok"] and v["em_falta"] == 1


def test_verificacao_das_metricas_de_2018():
    rng = np.random.default_rng(1)
    prev = pd.DataFrame({"data_corte": pd.Timestamp("2018-01-01"), "valor_real": rng.uniform(1, 50, 80),
                         "valor_previsto": rng.uniform(1, 50, 80)})
    m = deteccao_precoce.metricas(prev["valor_real"].to_numpy(), prev["valor_previsto"].to_numpy())
    oficial = pd.DataFrame([{"data_corte": pd.Timestamp("2018-01-01").date(), "n_teste": 80, **m}])
    assert ei.verificar_2018(prev, oficial) == []
    assert ei.verificar_2018(prev, oficial.assign(rmse=oficial["rmse"] + 1e-6)) == ["2018-01-01 rmse"]
    assert ei.verificar_2018(prev, oficial.assign(n_teste=79)) == ["2018-01-01 n_teste"]


def test_resumos_md5_comparam_tabela_a_tabela():
    antes = pd.DataFrame({"tabela": ["a", "b"], "linhas": [1, 2], "md5": ["x", "y"]})
    assert ei.resumos_iguais(antes, antes.copy())
    assert not ei.resumos_iguais(antes, antes.assign(md5=["x", "z"]))
    assert not ei.resumos_iguais(antes, antes.iloc[:1])
    assert ei.TABELAS_MD5 == ("dw.fact_previsao", "dw.fact_tendencia_atributo", "ml.avaliacao_deteccao",
                              "ml.antecedencia_deteccao", "ml.persistencia_alertas", "ml.comparacao_atributo",
                              "ml.robustez_deteccao", "ml.robustez_leitura")


# ====================================================================== regra de leitura (parte A)
def _tabela(periodo: str, nivel: float, cobertos: list[int], acima: list[int], abaixo: list[int], n: int = 100):
    return pd.DataFrame({"periodo": periodo, "nivel": nivel, "n": n,
                         "cobertura": [c / n for c in cobertos], "falhas_acima": acima, "falhas_abaixo": abaixo})


@pytest.mark.parametrize("cobertos, acima, abaixo, classe, frase", [
    ([80, 78, 82, 79], [10, 11, 9, 10], [10, 11, 9, 11], "calibrado", "calibrado"),
    ([75, 75, 75, 75], [13, 12, 13, 12], [12, 13, 12, 13], "calibrado", "calibrado"),
    ([85, 85, 85, 85], [8, 7, 8, 7], [7, 8, 7, 8], "calibrado", "calibrado"),
    ([86, 90, 88, 85], [7, 5, 6, 7], [7, 5, 6, 8], "cobre mais", "cobre mais do que o nominal (intervalo conservador)"),
    # média 74,75 %: cobre menos; falhas acima 69 de 101 (>= 2/3)
    ([74, 75, 75, 75], [18, 17, 17, 17], [8, 8, 8, 8], "cobre menos",
     "cobre menos, sobretudo por vendas acima do intervalo, no sentido da deriva de nível já documentada"),
    # falhas acima 32 de 101 (<= 1/3)
    ([74, 75, 75, 75], [8, 8, 8, 8], [18, 17, 17, 17], "cobre menos",
     "cobre menos, sobretudo por vendas abaixo do intervalo: a deriva de nível não explica a falta de cobertura"),
    ([60, 60, 60, 60], [20, 20, 20, 20], [20, 20, 20, 20], "cobre menos",
     "cobre menos, sem assimetria clara: a ligação à deriva não se sustenta"),
])
def test_leitura_do_intervalo_de_80(cobertos, acima, abaixo, classe, frase):
    leit = ei.leitura(_tabela("2019", 0.80, cobertos, acima, abaixo))
    assert len(leit) == 1
    r = leit.iloc[0]
    assert r["classe"] == classe and r["frase"] == frase
    assert r["cortes_na_banda"] == sum(75 <= c <= 85 for c in cobertos)
    assert r["cobertura_media"] == pytest.approx(np.mean(cobertos) / 100)
    assert r["falhas_acima"] == sum(acima) and r["falhas_total"] == sum(acima) + sum(abaixo)


def test_leitura_limites_de_um_terco_e_dois_tercos_sao_exatos():
    # 2/3 exatos -> acima; 1/3 exato -> abaixo; logo ao lado -> sem assimetria
    assert ei.frase_cobre_menos(20, 30).startswith("cobre menos, sobretudo por vendas acima")
    assert ei.frase_cobre_menos(10, 30).startswith("cobre menos, sobretudo por vendas abaixo")
    assert ei.frase_cobre_menos(19, 30).startswith("cobre menos, sem assimetria")
    assert ei.frase_cobre_menos(11, 30).startswith("cobre menos, sem assimetria")


def test_leitura_do_intervalo_de_95_usa_a_banda_propria():
    leit = ei.leitura(_tabela("2018", 0.95, [925, 975, 950, 930], [30, 10, 25, 30], [45, 15, 25, 40], n=1000))
    r = leit.iloc[0]
    assert r["classe"] == "calibrado" and r["cortes_na_banda"] == 4
    leit = ei.leitura(_tabela("2018", 0.95, [924, 924, 924, 924], [60, 60, 60, 60], [16, 16, 16, 16], n=1000))
    assert leit.iloc[0]["classe"] == "cobre menos" and leit.iloc[0]["cortes_na_banda"] == 0
    assert leit.iloc[0]["frase"].startswith("cobre menos, sobretudo por vendas acima")


def test_leitura_por_periodo_e_nivel_e_com_texto_a_publicar():
    t = pd.concat([_tabela(p, nv, [80, 80, 80, 80], [10] * 4, [10] * 4) for p in ("2018", "2019") for nv in (0.80, 0.95)])
    leit = ei.leitura(t)
    assert list(zip(leit["periodo"], leit["nivel"])) == [("2018", 0.80), ("2018", 0.95), ("2019", 0.80), ("2019", 0.95)]
    assert list(leit["classe"]) == ["calibrado", "cobre menos", "calibrado", "cobre menos"]
    texto = leit.iloc[0]["texto"]
    assert texto.startswith("2018, intervalo de 80 %: calibrado") and "80,0 %" in texto and "4 de 4 cortes" in texto


# ====================================================================== CSV
def test_csv_com_precisao_total_e_formato_dos_g(tmp_path):
    t = pd.DataFrame({"periodo": ["2018"], "data_corte": [pd.Timestamp("2018-01-01").date()], "nivel": [0.8],
                      "n": [3], "cobertura": [2 / 3], "largura_media": [0.1 + 0.2]})
    caminho = tmp_path / "G_x.csv"
    ei.escrever_csv(t, caminho)
    bruto = caminho.read_bytes()
    assert b"\r\n" not in bruto
    assert bruto.decode("utf-8") == ("periodo,data_corte,nivel,n,cobertura,largura_media\n"
                                     f"2018,2018-01-01,0.8,3,{2 / 3!r},{0.1 + 0.2!r}\n")
