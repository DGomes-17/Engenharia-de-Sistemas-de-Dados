"""Análises descritivas E52 (pré-registo P-14 a P-18), com dados sintéticos: ganho por origem, permutação agrupada,
ACF52, grelha e curva de aprendizagem, segmentos. Nenhum teste lê as bases."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.analise import deteccao_precoce
from src.analise import experiencia_descritivas as ed

pytestmark = pytest.mark.unitario


@pytest.fixture(autouse=True)
def _modelos_rapidos(monkeypatch):
    monkeypatch.setitem(deteccao_precoce.PARAMETROS_HGB, "max_iter", 25)


def _variaveis(n: int = 900, semente: int = 3) -> pd.DataFrame:
    """Produtos lançados em 2018 e 2019, com as colunas de ml.variaveis_produto_d14 que os modelos usam."""
    rng = np.random.default_rng(semente)
    lanc = pd.Timestamp("2017-06-01") + pd.to_timedelta(rng.integers(0, 900, n), unit="D")
    tal = rng.poisson(4, (n, 2))
    alvo = rng.poisson(np.expm1(0.5 + 0.9 * np.log1p(tal.sum(axis=1))))
    v = pd.DataFrame({
        "produto_key": np.arange(1, n + 1), "categoria_key": rng.integers(1, 8, n), "cor_key": rng.integers(10, 14, n),
        "tecido_key": rng.integers(20, 23, n), "data_lancamento": lanc, "data_origem": lanc + pd.Timedelta(days=14),
        "mes": lanc.month, "lojas_abastecidas": rng.integers(1, 30, n), "stock_inicial": rng.integers(5, 200, n),
        "tal_d1_7": tal[:, 0], "tal_d8_14": tal[:, 1], "lojas_com_venda": rng.integers(0, 10, n),
        "alvo_d14_d84": alvo.astype("float64")})
    v["data_fim_alvo"] = v["data_origem"] + pd.Timedelta(days=69)
    v["aceleracao"] = np.log1p(v["tal_d8_14"]) - np.log1p(v["tal_d1_7"])
    v["tal_por_loja"] = (v["tal_d1_7"] + v["tal_d8_14"]) / v["lojas_abastecidas"]
    v["venda_sobre_stock"] = (v["tal_d1_7"] + v["tal_d8_14"]) / v["stock_inicial"]
    for papel in ("categoria", "cor", "tecido"):
        v[f"gt_{papel}_nivel"] = rng.normal(0, 5, n)
        v[f"gt_{papel}_homologo"] = rng.normal(0, 5, n)
    return v


# ====================================================================== comum
def test_md5_global_e_deterministico_e_sensivel_a_cada_tabela():
    a = [("dw.x", 3, "aa"), ("ml.y", 0, "bb")]
    assert ed.md5_global(a) == ed.md5_global(list(a))
    assert ed.md5_global(a) != ed.md5_global([("dw.x", 3, "aa"), ("ml.y", 1, "bb")])
    assert ed.md5_global(a) != ed.md5_global([("dw.x", 3, "ab"), ("ml.y", 0, "bb")])
    assert len(ed.md5_global(a)) == 32


def test_periodo_separa_em_2019_12_16():
    p = ed.periodo_da_origem(pd.Series(pd.to_datetime(["2019-01-07", "2019-12-16", "2019-12-23", "2020-02-10"])))
    assert list(p) == ["2019", "2019", "2019-12-23_a_2020-02", "2019-12-23_a_2020-02"]


def test_csv_com_precisao_total_e_formato_dos_anexos(tmp_path):
    caminho = tmp_path / "x.csv"
    ed.escrever_csv(pd.DataFrame({"a": [0.1 + 0.2, np.nan], "b": pd.array([1, None], dtype="Int64"),
                                  "c": pd.to_datetime(["2019-01-07", "2019-01-14"]).date}), caminho)
    texto = caminho.read_bytes().decode("utf-8")
    assert texto == "a,b,c\n0.30000000000000004,1,2019-01-07\n,,2019-01-14\n"


# ====================================================================== P-14 (E52-a)
def _previsoes_atributo() -> pd.DataFrame:
    """Um termo, 6 origens, h = 1: B0 com erro 1 em todas; o modelo com erros 0,5, 2, 0,5, 0,5, 3 e 0,5."""
    origens = pd.date_range("2019-11-18", periods=6, freq="7D")
    erros = [0.5, 2.0, 0.5, 0.5, 3.0, 0.5]
    linhas = []
    for o, e in zip(origens, erros):
        base = {"tipo": "cor", "atributo_key": 7, "horizonte": 1, "origem": o, "alvo": o + pd.Timedelta(weeks=1),
                "valor_real": 1.0}
        linhas += [base | {"modelo_codigo": "A_B0_PURO", "valor_previsto": 2.0},
                   base | {"modelo_codigo": "A_MOMENTUM", "valor_previsto": 1.0 + e}]
    return pd.DataFrame(linhas)


def test_emparelhar_junta_o_erro_do_b0_na_mesma_linha():
    pares = ed.emparelhar(_previsoes_atributo())
    assert set(pares["modelo_codigo"]) == {"A_MOMENTUM"}
    assert pares["erro"].tolist() == [0.5, 2.0, 0.5, 0.5, 3.0, 0.5]
    assert (pares["erro_b0"] == 1.0).all()


def test_emparelhar_recusa_linha_sem_o_b0():
    p = _previsoes_atributo()
    p = p.drop(p[(p["modelo_codigo"] == "A_B0_PURO")].index[0])
    with pytest.raises(RuntimeError):
        ed.emparelhar(p)


def test_ganho_por_origem_e_movel_e_razao_de_somas():
    g = ed.ganho_por_origem(ed.emparelhar(_previsoes_atributo()))
    assert g["n"].tolist() == [1] * 6
    np.testing.assert_allclose(g["ganho"], [0.5, -1.0, 0.5, 0.5, -2.0, 0.5])
    assert g["ganho_movel_4"].iloc[:3].isna().all()               # as 3 primeiras origens não fecham janela
    assert g["ganho_movel_4"].iloc[3] == pytest.approx(1 - 3.5 / 4)   # origens 1 a 4: Σe = 3,5 e Σe0 = 4
    assert g["ganho_movel_4"].iloc[4] == pytest.approx(1 - 6.0 / 4)
    assert g["ganho_movel_4"].iloc[5] == pytest.approx(1 - 4.5 / 4)
    assert g["periodo"].tolist() == ["2019"] * 5 + ["2019-12-23_a_2020-02"]
    assert g["periodo_janela"].iloc[3:].tolist() == ["2019", "2019", "transição"]


def test_ganho_movel_nao_e_a_media_dos_ganhos():
    p = _previsoes_atributo()
    extra = p[p["origem"] == p["origem"].min()].copy()
    extra["atributo_key"] = 8
    extra.loc[extra["modelo_codigo"] == "A_B0_PURO", "valor_previsto"] = 11.0     # erro do B0 = 10 na 1.ª origem
    extra.loc[extra["modelo_codigo"] == "A_MOMENTUM", "valor_previsto"] = 1.0     # erro do modelo = 0
    g = ed.ganho_por_origem(ed.emparelhar(pd.concat([p, extra], ignore_index=True)))
    assert g["n"].iloc[0] == 2
    assert g["ganho"].iloc[0] == pytest.approx(1 - 0.5 / 11)
    assert g["ganho_movel_4"].iloc[3] == pytest.approx(1 - 3.5 / 14)   # a média dos 4 ganhos daria outro valor
    assert g["ganho_movel_4"].iloc[3] != pytest.approx(g["ganho"].iloc[:4].mean())


def test_contagem_a_favor_so_conta_ganho_estritamente_positivo():
    g = ed.ganho_por_origem(ed.emparelhar(_previsoes_atributo()))
    g.loc[0, "ganho"] = 0.0
    c = ed.contagem_a_favor(g, "A_MOMENTUM")
    c = c.set_index("periodo")
    assert (c.loc["2019", "a_favor"], c.loc["2019", "origens"]) == (2, 5)
    assert (c.loc["2019-12-23_a_2020-02", "a_favor"], c.loc["2019-12-23_a_2020-02", "origens"]) == (1, 1)


def test_agregado_por_periodo_reproduz_o_ganho_publicado():
    g = ed.ganho_por_origem(ed.emparelhar(_previsoes_atributo()))
    comp = pd.DataFrame({"tipo": ["cor", "cor"], "horizonte": [1, 1], "modelo_codigo": ["A_MOMENTUM"] * 2,
                         "periodo": ["2019", "2019-12-23_a_2020-02"], "n": [5, 1], "n_origens": [5, 1],
                         "ganho_vs_b0_puro": [1 - 6.5 / 5, 0.5]})
    d = ed.verificar_agregado(g, comp)
    assert d["dif_ganho"].abs().max() < 1e-12 and (d["dif_n"] == 0).all()


# ====================================================================== P-15 e P-17: modelos e permutação
def test_ajustar_modelos_e_igual_ao_ajuste_oficial():
    var = _variaveis()
    corte = pd.Timestamp("2019-04-01")
    treino, teste = deteccao_precoce.treino_e_teste(var, corte)
    oficial, _ = deteccao_precoce._ajustar(treino.copy(), [teste.copy()])
    replica, ajustados = ed.ajustar_modelos(treino.copy(), [teste.copy()])
    for codigo in (ed.M0, ed.M2):
        np.testing.assert_array_equal(replica[codigo][0], oficial[codigo][0])
    assert set(ajustados) == {ed.M0, ed.M2}


def test_ajustar_modelos_passa_os_hiperparametros():
    var = _variaveis()
    treino, teste = deteccao_precoce.treino_e_teste(var, pd.Timestamp("2019-04-01"))
    _, aj = ed.ajustar_modelos(treino.copy(), [teste.copy()], {"max_iter": 7, "learning_rate": 0.1,
                                                              "random_state": 0, "min_samples_leaf": 40})
    p = aj[ed.M2].get_params()
    assert (p["max_iter"], p["learning_rate"], p["min_samples_leaf"]) == (7, 0.1, 40)


def test_permutacoes_vem_de_um_gerador_novo_com_semente_0():
    a, b = ed.permutacoes(50), ed.permutacoes(50)
    assert len(a) == 20 and all(np.array_equal(x, y) for x, y in zip(a, b))
    rng = np.random.default_rng(0)
    assert all(np.array_equal(x, rng.permutation(50)) for x in a)
    assert all(sorted(x) == list(range(50)) for x in a)


class _ModeloFalso:
    """Prevê log1p(alvo) = a − b + 0,1·e (e, se existir, fica fora dos grupos permutados); ignora as outras colunas."""
    def predict(self, X):
        return (X["a"] - X["b"] + 0.1 * X.get("e", 0)).to_numpy(dtype="float64")


def test_importancia_permuta_o_grupo_inteiro_com_a_mesma_permutacao():
    rng = np.random.default_rng(1)
    X = pd.DataFrame({"a": rng.normal(3, 1, 80), "c": rng.normal(0, 1, 80), "e": rng.normal(0, 1, 80)})
    X["b"] = X["a"] - 2.0                                        # a − b constante: o grupo {a, b} tem dependência interna
    y = np.expm1(2.0 + 0.1 * X["e"].to_numpy()) + rng.normal(0, 0.1, 80)
    grupos = {"ab": ["a", "b"], "so_a": ["a"], "c": ["c"]}
    r = ed.importancia(_ModeloFalso(), ["a", "b", "c", "e"], X, y, grupos, ed.permutacoes(80))
    r = r.set_index("grupo")
    assert r.loc["ab", "dwape_media"] == pytest.approx(0, abs=1e-12)     # mesma permutação nas duas colunas
    assert r.loc["ab", "dspearman_media"] == pytest.approx(0, abs=1e-12)
    assert r.loc["c", "dwape_media"] == pytest.approx(0, abs=1e-12)      # coluna não usada
    assert r.loc["so_a", "dwape_media"] > 0
    assert r.loc["so_a", "dwape_min"] <= r.loc["so_a", "dwape_media"] <= r.loc["so_a", "dwape_max"]
    assert r.loc["so_a", "permutacoes"] == 20


def test_importancia_mede_dwape_com_expm1_e_corte_em_0():
    X = pd.DataFrame({"a": [0.0, 0.0, 5.0, 5.0], "b": [3.0, 3.0, 0.0, 0.0]})   # previsões log: −3, −3, 5, 5
    y = np.array([0.0, 0.0, np.expm1(5.0), np.expm1(5.0)])
    perms = [np.array([2, 3, 0, 1])]
    r = ed.importancia(_ModeloFalso(), ["a", "b"], X, y, {"a": ["a"]}, perms).iloc[0]
    assert r["wape_original"] == pytest.approx(0)                          # expm1(−3) cortado em 0
    assert r["dwape_media"] > 0
    # Spearman: original perfeito; com a permutação, a − b passa a 5 − 3, 5 − 3, 0, 0 → ordem invertida
    assert r["spearman_original"] == pytest.approx(1.0)
    assert r["dspearman_media"] == pytest.approx(2.0)


def test_resumo_anual_e_a_media_dos_cortes_e_a_frase_compara_os_maximos():
    linhas = []
    for corte, (t, a) in zip(["2018-01-01", "2018-04-01"], [(0.30, 0.01), (0.10, 0.03)]):
        for grupo, dw, ds in (("taloes", t, 0.2), ("atributos", a, 0.4)):
            linhas.append({"periodo": "2018", "data_corte": pd.Timestamp(corte).date(), "modelo_codigo": ed.M2,
                           "grupo": grupo, "n_teste": 10, "permutacoes": 20, "semente": 0, "wape_original": 0.4,
                           "spearman_original": 0.6, "dwape_media": dw, "dwape_min": dw, "dwape_max": dw,
                           "dspearman_media": ds, "dspearman_min": ds, "dspearman_max": ds})
    anual = ed.resumo_anual_permutacao(pd.DataFrame(linhas))
    t = anual[anual["grupo"] == "taloes"].iloc[0]
    assert t["dwape_media"] == pytest.approx(0.2) and t["n_cortes"] == 2 and pd.isna(t["data_corte"])
    frases = ed.frases_p15(anual)
    assert frases["2018"]["maior_dwape"] == "taloes"
    assert frases["2018"]["maior_dspearman"] == "atributos"
    assert frases["2018"]["igual"] is False


# ====================================================================== P-16 (E52-c)
def test_medidas_atributo_com_sazonalidade_perfeita():
    semanas = pd.date_range("2016-12-05", "2018-12-31", freq="7D")
    assert len(semanas) == 109
    base = 1.0 + np.sin(2 * np.pi * np.arange(109) / 52) ** 2
    s = pd.Series(base, index=semanas)
    s.iloc[[3, 60]] = np.nan                                      # semanas sem intensidade
    s.iloc[10] = 0.0
    m = ed.medidas_atributo(s)
    assert m["semanas"] == 109 and m["semanas_com_intensidade"] == 107
    assert m["pct_com_intensidade"] == pytest.approx(107 / 109)
    assert m["semanas_intensidade_zero"] == 1 and m["pct_intensidade_zero"] == pytest.approx(1 / 107)
    assert m["pares_acf52"] == 57 - 2                             # o par (t, t − 52) perde-se se faltar um dos dois
    assert m["acf52"] < 1                                         # a semana com 0 quebra a periodicidade exata


def test_acf52_e_pearson_em_log_e_exige_26_pares():
    semanas = pd.date_range("2016-12-05", "2018-12-31", freq="7D")
    rng = np.random.default_rng(0)
    ciclo = rng.uniform(0.5, 3, 52)
    s = pd.Series(np.resize(ciclo, 109), index=semanas)
    assert ed.medidas_atributo(s)["acf52"] == pytest.approx(1.0)
    y = np.log(s + 0.05)
    s2 = pd.Series(rng.uniform(0.1, 3, 109), index=semanas)
    y2 = np.log(s2 + 0.05)
    esperado = np.corrcoef(y2.iloc[52:], y2.iloc[:57])[0, 1]
    assert ed.medidas_atributo(s2)["acf52"] == pytest.approx(esperado)
    assert y.notna().all()
    com_26 = s2.copy()
    com_26.iloc[:31] = np.nan                                    # pares com t − 52 nas semanas 31 a 56: 26 pares
    assert ed.medidas_atributo(com_26)["pares_acf52"] == 26 and not np.isnan(ed.medidas_atributo(com_26)["acf52"])
    com_25 = s2.copy()
    com_25.iloc[:32] = np.nan                                    # 25 pares: a ACF52 não se calcula
    m = ed.medidas_atributo(com_25)
    assert m["pares_acf52"] == 25 and np.isnan(m["acf52"])


def test_classe_de_sazonalidade_nas_fronteiras():
    assert ed.classe_sazonalidade(0.5) == "sazonalidade anual forte"
    assert ed.classe_sazonalidade(0.4999) == "moderada"
    assert ed.classe_sazonalidade(0.2) == "moderada"
    assert ed.classe_sazonalidade(0.1999) == "fraca"


def test_resumo_por_tipo_da_n_mediana_e_iiq_e_conta_os_excluidos():
    d = pd.DataFrame({"tipo": ["cor"] * 5, "populacao_a": [1, 1, 1, 1, 0], "pct_com_intensidade": [1.0] * 5,
                      "pct_intensidade_zero": [0.0] * 5, "acf52": [0.1, 0.2, 0.3, np.nan, 0.9]})
    r = ed.resumo_por_tipo(d)
    a = r[(r["populacao"] == "A") & (r["medida"] == "acf52")].iloc[0]
    assert (a["n"], a["n_excluidos"]) == (3, 1)
    assert a["mediana"] == pytest.approx(0.2)
    assert a["iiq"] == pytest.approx(np.quantile([0.1, 0.2, 0.3], 0.75) - np.quantile([0.1, 0.2, 0.3], 0.25))
    b = r[(r["populacao"] == "B") & (r["medida"] == "acf52")].iloc[0]
    assert (b["n"], b["n_excluidos"]) == (4, 1)


# ====================================================================== P-17 (E52-d)
def test_grelha_tem_11_configuracoes_com_a_oficial():
    c = ed.configuracoes()
    assert len(c) == 11 and len({nome for nome, _ in c}) == 11
    oficiais = [p for nome, p in c if nome == ed.OFICIAL]
    assert oficiais == [{"max_iter": 300, "learning_rate": 0.05, "random_state": 0}]   # a de deteccao_precoce.py:47
    assert sum("min_samples_leaf" in p for _, p in c) == 2
    assert all(p["random_state"] == 0 for _, p in c)
    assert {(p["learning_rate"], p["max_iter"]) for _, p in c if "min_samples_leaf" not in p} == \
        {(lr, it) for lr in (0.025, 0.05, 0.1) for it in (150, 300, 600)}


def test_tamanho_e_subamostra():
    assert ed.tamanho_subamostra(3286, 0.25) == 822               # 821,5 arredonda para cima
    assert ed.tamanho_subamostra(4789, 0.50) == 2395              # 2 394,5 arredonda para cima
    assert ed.tamanho_subamostra(4312, 0.75) == 3234
    i = ed.subamostra(100, 30, 2)
    assert len(i) == 30 and len(set(i)) == 30 and list(i) == sorted(i)
    assert np.array_equal(i, ed.subamostra(100, 30, 2)) and not np.array_equal(i, ed.subamostra(100, 30, 3))
    assert np.array_equal(i, np.sort(np.random.default_rng(2).choice(100, 30, replace=False)))


def _resumo_d1(cortes_2019, cortes_2018, dif_h2) -> pd.DataFrame:
    linhas = []
    for (nome, _), c19, c18, d in zip(ed.configuracoes(), cortes_2019, cortes_2018, dif_h2):
        linhas += [{"configuracao": nome, "periodo": "2019", "cortes_m2_melhor_wape": c19,
                    "dif_prec_top10_m2_regra": 0.0, "cortes_m2_melhor_prec_top10_regra": 2},
                   {"configuracao": nome, "periodo": "2018", "cortes_m2_melhor_wape": c18,
                    "dif_prec_top10_m2_regra": d, "cortes_m2_melhor_prec_top10_regra": 1}]
    return pd.DataFrame(linhas)


def _sensibilidade_sintetica() -> pd.DataFrame:
    """Linhas como as de parte_d: a regra sem configuração (nula) e o M0 e o M2 em cada configuração e corte."""
    rng = np.random.default_rng(4)
    linhas = []
    for periodo, cortes in ed.PERIODOS.items():
        for corte in cortes:
            linhas.append({"configuracao": None, "periodo": periodo, "data_corte": corte.date(),
                           "modelo_codigo": ed.REGRA, "n_treino": 0, "n_teste": 100, "wape": np.nan,
                           "spearman": rng.uniform(), "prec_top10": rng.uniform()})
            for nome, _ in ed.configuracoes():
                for codigo in (ed.M0, ed.M2):
                    linhas.append({"configuracao": nome, "periodo": periodo, "data_corte": corte.date(),
                                   "modelo_codigo": codigo, "n_treino": 500, "n_teste": 100, "wape": rng.uniform(),
                                   "spearman": rng.uniform(), "prec_top10": rng.uniform()})
    return pd.DataFrame(linhas)


def test_parametros_da_configuracao_com_a_regra_sem_configuracao():
    """A regra não tem configuração: com o pandas 3, o nulo da coluna de texto é NaN, e não None."""
    sens = ed.acrescentar_parametros(_sensibilidade_sintetica())
    regra = sens[sens["modelo_codigo"] == ed.REGRA]
    assert regra["configuracao"].isna().all() and regra["learning_rate"].isna().all()
    assert regra["max_iter"].isna().all() and regra["min_samples_leaf"].isna().all()
    of = sens[sens["configuracao"] == ed.OFICIAL].iloc[0]
    assert (of["learning_rate"], of["max_iter"], of["min_samples_leaf"]) == (0.05, 300, 20)
    msl = sens[sens["configuracao"] == f"{ed.OFICIAL}_msl40"].iloc[0]
    assert msl["min_samples_leaf"] == 40
    assert list(sens.columns[:4]) == ["configuracao", "learning_rate", "max_iter", "min_samples_leaf"]
    resumo = ed.resumo_sensibilidade(sens)
    assert len(resumo) == 22 and set(resumo["n_cortes"]) == {4}
    assert set(ed.leitura_robustez(resumo)) == {"P-05", "H1"} and isinstance(ed.leitura_h2(resumo), str)


def test_leitura_da_robustez_a_configuracao():
    todos = ed.leitura_robustez(_resumo_d1([4] * 11, [3] * 11, [-0.1] * 11))
    assert todos["P-05"].startswith("robusta à configuração") and todos["H1"].startswith("robusta à configuração")
    falha = ed.leitura_robustez(_resumo_d1([4] * 10 + [2], [3] * 11, [-0.1] * 11))
    nome_falha = ed.configuracoes()[-1][0]
    assert falha["P-05"].startswith("não robusta") and nome_falha in falha["P-05"]
    assert falha["H1"].startswith("robusta")


def test_leitura_da_h2_nas_configuracoes():
    assert ed.leitura_h2(_resumo_d1([4] * 11, [3] * 11, [-0.1] * 10 + [0.0])) == \
        "a H2 fica refutada em todas as configurações"
    texto = ed.leitura_h2(_resumo_d1([4] * 11, [3] * 11, [-0.1] * 10 + [0.02]))
    assert ed.configuracoes()[-1][0] in texto and "não muda" in texto


def test_leitura_do_tamanho_do_treino():
    assert ed.leitura_tamanho(0.40, 0.446646) == "o tamanho do treino, sozinho, é compatível com a H2 refutada em 2018"
    assert ed.leitura_tamanho(0.446646, 0.446646) == "o tamanho do treino, sozinho, não explica a H2"
    assert ed.leitura_tamanho(0.50, 0.446646) == "o tamanho do treino, sozinho, não explica a H2"


# ====================================================================== P-18 (E52-e)
def test_tercis_dentro_do_corte():
    yh = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0])
    q1, q2 = np.quantile(yh, [1 / 3, 2 / 3])
    t = ed.tercis(yh)
    assert list(t) == ["T1" if v <= q1 else "T2" if v <= q2 else "T3" for v in yh]
    assert list(ed.tercis(np.array([5.0, 5.0, 5.0]))) == ["T1"] * 3        # empates no limiar ficam no tercil de baixo


def test_categoria_rara_conta_o_treino_do_corte():
    treino = pd.DataFrame({"categoria_key": [1] * 20 + [2] * 19})
    teste = pd.DataFrame({"categoria_key": [1, 2, 3]})
    assert list(ed.categoria_rara(treino, teste)) == [False, True, True]


def test_metricas_de_segmento_wape_e_vies():
    y, yh = np.array([10.0, 0.0, 30.0]), np.array([12.0, 3.0, 20.0])
    m = ed.wape_e_vies(y, yh)
    assert m["wape"] == pytest.approx((2 + 3 + 10) / 40)
    assert m["vies"] == pytest.approx((35 - 40) / 40)


def test_segmentos_juntam_os_cortes_e_so_categorias_com_30():
    rng = np.random.default_rng(0)
    n = 100
    d = pd.DataFrame({"periodo": "2019", "data_corte": np.repeat(pd.to_datetime(["2019-01-01", "2019-04-01"]), 50),
                      "categoria": ["A"] * 40 + ["B"] * 10 + ["A"] * 25 + ["C"] * 25,
                      "tercil": rng.choice(["T1", "T2", "T3"], n), "rara": rng.choice([True, False], n),
                      "valor_real": rng.uniform(1, 50, n), "P_M2_TALOES": rng.uniform(1, 50, n),
                      "P_M0": rng.uniform(1, 50, n), "R_REGRA_D14": rng.uniform(1, 50, n)})
    s = ed.metricas_por_segmento(d)
    s1 = s[s["segmentacao"] == "S1"]
    assert set(s1["segmento"]) == {"A"}                           # B tem 10 e C tem 25 produtos no ano
    a = s1[s1["modelo_codigo"] == ed.M2].iloc[0]
    sel = d[d["categoria"] == "A"]
    assert a["n"] == 65 and a["soma_real"] == pytest.approx(sel["valor_real"].sum())
    assert a["wape"] == pytest.approx(np.abs(sel["P_M2_TALOES"] - sel["valor_real"]).sum() / sel["valor_real"].sum())
    regra = s1[s1["modelo_codigo"] == ed.REGRA].iloc[0]
    assert pd.isna(regra["wape"]) and pd.isna(regra["vies"]) and not pd.isna(regra["spearman"])
    assert set(s[s["segmentacao"] == "S3"]["segmento"]) == {"rara", "não rara"}
    assert s[(s["segmentacao"] == "S2") & (s["modelo_codigo"] == ed.M0)]["n"].sum() == n


def test_s1_inclui_a_categoria_com_30_produtos_e_exclui_a_com_29():
    """Fronteira do S1 (P-18): «≥ 30 produtos de teste no ano», com os produtos repartidos por dois cortes."""
    rng = np.random.default_rng(1)
    n = 59
    d = pd.DataFrame({"periodo": "2018", "data_corte": np.repeat(pd.to_datetime(["2018-01-01", "2018-04-01"]), [30, 29]),
                      "categoria": ["A"] * 15 + ["B"] * 15 + ["A"] * 15 + ["B"] * 14,
                      "tercil": rng.choice(["T1", "T2", "T3"], n), "rara": rng.choice([True, False], n),
                      "valor_real": rng.uniform(1, 50, n), "P_M2_TALOES": rng.uniform(1, 50, n),
                      "P_M0": rng.uniform(1, 50, n), "R_REGRA_D14": rng.uniform(1, 50, n)})
    s1 = ed.metricas_por_segmento(d).query("segmentacao == 'S1'")
    assert set(s1["segmento"]) == {"A"}                           # A tem 30 produtos no ano e B tem 29
    assert set(s1["n"]) == {30}


def test_ganho_por_termo_conta_os_termos_a_favor():
    p = _previsoes_atributo()
    p2 = p.copy()
    p2["atributo_key"] = 9
    p2.loc[p2["modelo_codigo"] == "A_MOMENTUM", "valor_previsto"] = 1.5      # erro 0,5 em todas: ganho 0,5
    pares = ed.emparelhar(pd.concat([p, p2], ignore_index=True))
    t = ed.ganho_por_termo(pares)
    assert len(t) == 2
    um = t.set_index("atributo_key").loc[7]
    assert um["n"] == 5 and um["ganho"] == pytest.approx(1 - 6.5 / 5)      # só o período «2019»
    assert t.set_index("atributo_key").loc[9, "ganho"] == pytest.approx(0.5)


# ====================================================================== partes completas, sem bases
def _ler_sql_falso(respostas: dict[str, pd.DataFrame]):
    def ler(sql, c):
        for chave, df in respostas.items():
            if chave in str(sql):
                return df.copy()
        raise AssertionError(f"consulta inesperada: {sql}")
    return ler


def _sem_bases(monkeypatch, var: pd.DataFrame) -> None:
    """Leituras do DW trocadas por dados sintéticos; a comparação com a execução oficial (que só tem sentido com os
    dados reais) fica de fora."""
    monkeypatch.setattr(ed, "ler_variaveis", lambda c: var.copy())
    monkeypatch.setattr(ed, "ler_previsoes_produto", lambda c: pd.DataFrame(
        columns=["modelo_codigo", "produto_key", "data_corte", "valor_previsto"]))
    monkeypatch.setattr(ed, "ler_avaliacao", lambda c: pd.DataFrame(
        columns=["variante", "modelo_codigo", "data_corte", "n_treino", "n_teste", "wape", "spearman", "prec_top10"]))
    monkeypatch.setattr(ed, "_comparar_com_oficial", lambda *a: ["(sem bases)"])


def test_parte_d_corre_de_ponta_a_ponta_com_dados_sinteticos(monkeypatch):
    var = _variaveis(1200)
    _sem_bases(monkeypatch, var)
    tamanhos = {c19: len(deteccao_precoce.treino_e_teste(var, c18)[0])
                for c19, c18 in zip(ed.CORTES_AVALIACAO, ed.CORTES_2018)}
    monkeypatch.setattr(ed, "TAMANHOS_2018", tamanhos)
    monkeypatch.setattr(ed, "SEMENTES_CURVA", range(2))
    oficial = dict(deteccao_precoce.PARAMETROS_HGB)
    monkeypatch.setattr(ed, "configuracoes", lambda: [
        (ed.OFICIAL, oficial), ("lr0.1_it10", {"max_iter": 10, "learning_rate": 0.1, "random_state": 0}),
        (f"{ed.OFICIAL}_msl40", oficial | {"min_samples_leaf": 40})])
    monkeypatch.setattr(ed.pd, "read_sql", _ler_sql_falso(
        {"prec_top10_vendas_d14": pd.DataFrame({"prec_top10_vendas_d14": [0.4]})}))
    r = ed.parte_d(object())
    assert set(r["csv"]) == {"E52d_sensibilidade.csv", "E52d_sensibilidade_resumo.csv", "E52d_curva_aprendizagem.csv"}
    sens = r["csv"]["E52d_sensibilidade.csv"]
    assert len(sens) == 8 * (1 + 3 * 2)
    curva = r["csv"]["E52d_curva_aprendizagem.csv"]
    assert len(curva) == 4 * (1 + 4 * 2) and set(curva["modelo_codigo"]) == {ed.M2}
    assert len(r["leitura"]) == 4 and len(r["csv"]["E52d_sensibilidade_resumo.csv"]) == 6


def test_parte_e_corre_de_ponta_a_ponta_com_dados_sinteticos(monkeypatch):
    var = _variaveis(1200)
    _sem_bases(monkeypatch, var)
    vies = {}
    for codigo in (ed.M0, ed.M2):
        v = []
        for corte in ed.CORTES_AVALIACAO:
            _, teste, prev, _ = ed._corte(var.copy(), corte)
            v.append(ed.wape_e_vies(teste["alvo_d14_d84"], prev[codigo])["vies"])
        vies[codigo] = float(np.mean(v))
    atributos = pd.DataFrame({"atributo_key": list(range(1, 8)) + [7], "tipo": ["categoria"] * 7 + ["cor"],
                              "valor": [f"cat{k}" for k in range(1, 8)] + ["laranja"]}).drop_duplicates("atributo_key")
    monkeypatch.setattr(ed, "ler_atributos", lambda c: atributos)
    monkeypatch.setattr(ed, "ler_previsoes_atributo", lambda c: _previsoes_atributo())
    monkeypatch.setattr(ed.pd, "read_sql", _ler_sql_falso({"vw_avaliacao_modelo": pd.DataFrame(
        {"modelo_codigo": list(vies), "vies": list(vies.values()), "wape": [0.0, 0.0]})}))
    r = ed.parte_e(object())
    assert set(r["csv"]) == {"E52e_erros_segmento.csv", "E52e_ganho_por_termo.csv"}
    seg = r["csv"]["E52e_erros_segmento.csv"]
    assert set(seg["segmentacao"]) <= {"S1", "S2", "S3"} and {"S2", "S3"} <= set(seg["segmentacao"])
    assert r["csv"]["E52e_ganho_por_termo.csv"]["n"].tolist() == [5]
