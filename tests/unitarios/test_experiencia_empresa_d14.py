"""Experiência P-10 (E25): o M2 contra a decisão revelada da empresa (ordenar pelo stock até D+14), com dados
sintéticos. Referência, verificações anteriores à leitura, regra de leitura pré-registada, CSV e resumo MD5."""
from __future__ import annotations

import io

import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr

from src.analise import deteccao_precoce
from src.analise import experiencia_empresa_d14 as ed
from src.analise import experiencia_robustez as er

pytestmark = pytest.mark.unitario


@pytest.fixture(autouse=True)
def _modelos_rapidos(monkeypatch):
    monkeypatch.setitem(deteccao_precoce.PARAMETROS_HGB, "max_iter", 25)


def _variaveis(n: int = 2400, semente: int = 1) -> pd.DataFrame:
    """Produtos lançados de 2017 a 2019 (cortes de 2018 e de 2019 com treino e teste); o alvo depende dos talões e
    do stock."""
    rng = np.random.default_rng(semente)
    lanc = pd.Timestamp("2017-01-01") + pd.to_timedelta(rng.integers(0, 1095, n), unit="D")
    tal = rng.poisson(4, (n, 2))
    stock = rng.integers(5, 200, n)
    alvo = rng.poisson(np.expm1(0.3 + 0.6 * np.log1p(tal.sum(axis=1)) + 0.2 * np.log1p(stock)))
    v = pd.DataFrame({
        "produto_key": np.arange(1, n + 1), "categoria_key": rng.integers(1, 6, n), "cor_key": rng.integers(10, 14, n),
        "tecido_key": rng.integers(20, 23, n), "data_lancamento": lanc, "data_origem": lanc + pd.Timedelta(days=14),
        "mes": lanc.month, "lojas_abastecidas": rng.integers(1, 30, n), "stock_inicial": stock,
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


@pytest.fixture(scope="module")
def var() -> pd.DataFrame:
    return _variaveis()


# ====================================================================== referência e previsões
def test_desenho_registado():
    assert ed.EMPRESA == "R_EMPRESA_D14"
    assert ed.COMPARACOES_EMPRESA == [(er.M2, ed.EMPRESA), (er.M0, ed.EMPRESA)]
    assert ed.COMPARACOES_ALARGADAS[:len(er.COMPARACOES)] == er.COMPARACOES
    assert ed.COMPARACOES_ALARGADAS[len(er.COMPARACOES):] == ed.COMPARACOES_EMPRESA
    assert ed.SO_ORDENACAO_ALARGADA == {er.REGRA, ed.EMPRESA}
    assert ed.METRICAS_EMPRESA == ("spearman", "prec_top10")
    assert (er.REPLICAS, er.SEMENTE, er.ALFA) == (2000, 0, 0.05)
    assert list(ed.PERIODOS) == ["2018", "2019"]
    assert list(ed.PERIODOS["2018"]) == list(er.CORTES_2018)
    assert list(ed.PERIODOS["2019"]) == list(deteccao_precoce.CORTES_AVALIACAO)


def test_referencia_e_o_stock_de_cada_produto_de_teste_com_alvo(var):
    prev = ed.previsoes_empresa(var, er.CORTES_2018)
    assert set(prev["modelo_codigo"]) == {ed.EMPRESA} and prev["valor_real"].notna().all()
    junto = prev.merge(var, on="produto_key")
    assert (junto["valor_previsto"] == junto["stock_inicial"]).all()
    assert (junto["valor_real"] == junto["alvo_d14_d84"]).all()
    for corte, g in prev.groupby("data_corte"):
        _, teste = deteccao_precoce.treino_e_teste(var, corte)
        assert set(g["produto_key"]) == set(teste.loc[teste["alvo_d14_d84"].notna(), "produto_key"])
    assert (prev["semana_lancamento"].dt.day_of_week == 0).all()


def test_previsoes_juntam_a_referencia_com_a_mesma_coorte_e_conglomerados(var):
    prev = ed.previsoes(var, er.CORTES_2018)
    base = er.previsoes(var, er.CORTES_2018)
    pd.testing.assert_frame_equal(prev.iloc[:len(base)].reset_index(drop=True), base.reset_index(drop=True))
    emp = prev[prev["modelo_codigo"] == ed.EMPRESA].set_index(["data_corte", "produto_key"]).sort_index()
    regra = prev[prev["modelo_codigo"] == er.REGRA].set_index(["data_corte", "produto_key"]).sort_index()
    assert emp.index.equals(regra.index)
    assert (emp["semana_lancamento"] == regra["semana_lancamento"]).all()
    assert (emp["valor_real"] == regra["valor_real"]).all()


def test_metricas_da_referencia_so_de_ordenacao(var):
    prev = ed.previsoes(var, er.CORTES_2018)
    m = ed.metricas_empresa(prev)
    assert list(m.columns) == ["data_corte", "n_teste", "spearman", "prec_top10"] and len(m) == 4
    for r in m.itertuples():
        g = prev[(prev["modelo_codigo"] == ed.EMPRESA) & (prev["data_corte"] == pd.Timestamp(r.data_corte))]
        assert r.n_teste == len(g)
        assert r.spearman == pytest.approx(spearmanr(g["valor_real"], g["valor_previsto"])[0], abs=1e-12)
        assert r.prec_top10 == pytest.approx(
            deteccao_precoce.precisao_top(g["valor_real"].to_numpy(), g["valor_previsto"].to_numpy()), abs=1e-12)


def test_cortes_com_menos_de_min_teste_ficam_de_fora():
    prev = pd.DataFrame({"modelo_codigo": ed.EMPRESA, "produto_key": np.arange(10),
                         "data_corte": pd.Timestamp("2018-01-01"), "valor_previsto": np.arange(10.0),
                         "valor_real": np.arange(10.0), "semana_lancamento": pd.Timestamp("2018-01-01")})
    assert ed.metricas_empresa(prev).empty


# ====================================================================== cálculo e verificações antes da leitura
def _oficial(todas: pd.DataFrame) -> pd.DataFrame:
    """O papel da variante oficial de ml.avaliacao_deteccao: os modelos do catálogo nos cortes de 2019."""
    return todas[(todas["variante"] == "referencia_2019") & todas["modelo_codigo"].isin(er.CATALOGO)]


@pytest.fixture(scope="module")
def resultado(var):
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(deteccao_precoce.PARAMETROS_HGB, "max_iter", 25)
        return ed.calcular(var, replicas=20), er.calcular(var, replicas=20)


def test_calcular_alarga_as_comparacoes_sem_mudar_as_da_p06(resultado):
    r, (todas, ic_p06, _) = resultado
    ic = r["intervalos"]
    assert ed.diferencas_robustez(ic, ic_p06) == []                       # diferença 0 nas 28 linhas da P-06
    novas = ic[ic["modelo_b"] == ed.EMPRESA]
    assert len(novas) == 2 * 2 * 2 and set(novas["metrica"]) == {"spearman", "prec_top10"}   # sem WAPE
    assert set(zip(novas["modelo_a"], novas["periodo"])) == {(a, p) for a in (er.M2, er.M0) for p in ("2018", "2019")}
    assert len(ic) == len(ic_p06) + len(novas)
    assert er.diferencas_da_oficial(r["metricas_catalogo_2019"], _oficial(todas)) == []
    emp = r["metricas_empresa"]
    assert list(emp["periodo"]) == ["2018"] * 4 + ["2019"] * 4
    for p in ("2018", "2019"):            # a média dos cortes guardada no IC é a das métricas por corte
        for metrica in ed.METRICAS_EMPRESA:
            linha = ic[(ic["periodo"] == p) & (ic["modelo_a"] == er.M2) & (ic["modelo_b"] == ed.EMPRESA)
                       & (ic["metrica"] == metrica)].iloc[0]
            assert linha["media_b"] == pytest.approx(emp.loc[emp["periodo"] == p, metrica].mean(), abs=1e-12)


def test_diferencas_robustez_exige_diferenca_zero(resultado):
    r, (_, ic_p06, _) = resultado
    alterado = ic_p06.copy()
    alterado.loc[3, "ic95_inf"] = np.nextafter(alterado.loc[3, "ic95_inf"], np.inf)    # 1 ulp
    assert len(ed.diferencas_robustez(r["intervalos"], alterado)) == 1
    assert len(ed.diferencas_robustez(r["intervalos"], ic_p06.iloc[1:])) == 1          # linha em falta
    alterado = ic_p06.copy()
    alterado.loc[0, "cortes_a_melhor"] += 1
    assert len(ed.diferencas_robustez(r["intervalos"], alterado)) == 1


def test_verificar_para_antes_da_leitura(resultado):
    r, (todas, ic_p06, _) = resultado
    oficial = _oficial(todas)
    ed.verificar(r, ic_p06, oficial)                                       # não levanta
    alterado = ic_p06.assign(diferenca=ic_p06["diferenca"] + np.where(ic_p06.index == 0, 1e-15, 0))
    with pytest.raises(RuntimeError, match="ml.robustez_deteccao"):
        ed.verificar(r, alterado, oficial)
    with pytest.raises(RuntimeError, match="variante oficial"):
        ed.verificar(r, ic_p06, oficial.assign(wape=oficial["wape"] + 1e-6))


# ====================================================================== regra de leitura (P-06, sem condição de cortes)
def _ic(periodo, metrica, diferenca, inf, sup, melhor=2, a=er.M2):
    return {"periodo": periodo, "modelo_a": a, "modelo_b": ed.EMPRESA, "metrica": metrica, "n_cortes": 4,
            "n_teste": 1000, "media_a": 0.5, "media_b": 0.5 - diferenca, "diferenca": diferenca, "ic95_inf": inf,
            "ic95_sup": sup, "cortes_a_melhor": melhor, "replicas": 2000, "semente": 0}


@pytest.mark.parametrize("dif, inf, sup, melhor, esperado", [
    (0.05, 0.01, 0.09, 4, "confirmada"),
    (0.05, 0.01, 0.09, 1, "confirmada"),                       # sem condição de cortes
    (0.05, -0.01, 0.09, 4, "não confirmada com significância"),
    (0.05, 0.0, 0.09, 4, "não confirmada com significância"),  # o IC tem de excluir 0
    (0.0, -0.02, 0.02, 2, "refutada"),
    (-0.03, -0.06, -0.01, 0, "refutada"),
])
def test_celula(dif, inf, sup, melhor, esperado):
    assert ed.celula(pd.Series(_ic("2018", "spearman", dif, inf, sup, melhor))) == esperado


def _quatro(celulas: dict) -> pd.DataFrame:
    linhas = [_ic(p, m, *celulas[(p, m)]) for p in ("2018", "2019") for m in ("spearman", "prec_top10")]
    linhas += [_ic(p, m, -0.1, -0.2, -0.05, a=er.M0) for p in ("2018", "2019") for m in ("spearman", "prec_top10")]
    return pd.DataFrame(linhas)


def test_leitura_confirmada_so_com_as_quatro_celulas():
    todas = {(p, m): (0.1, 0.05, 0.15) for p in ("2018", "2019") for m in ("spearman", "prec_top10")}
    lt = ed.leitura(_quatro(todas))
    assert lt["hipotese"] == "confirmada" and list(lt["celulas"]["resultado"]) == ["confirmada"] * 4
    assert lt["texto"].startswith("O M2 ordena melhor do que a decisão revelada da empresa, nos dois anos e nas "
                                  "duas métricas")
    assert lt["limitacoes"] == []
    falha = {**todas, ("2019", "prec_top10"): (0.02, -0.01, 0.05)}
    lt = ed.leitura(_quatro(falha))
    assert lt["hipotese"] == "não confirmada"
    assert list(lt["celulas"]["resultado"]) == ["confirmada"] * 3 + ["não confirmada com significância"]


def test_leitura_nao_confirmada_diz_celula_a_celula_onde_nao_se_distingue_e_onde_fica_atras():
    celulas = {("2018", "spearman"): (0.1, 0.05, 0.15), ("2018", "prec_top10"): (0.02, -0.01, 0.05),
               ("2019", "spearman"): (-0.03, -0.06, 0.01), ("2019", "prec_top10"): (0.0, -0.04, 0.04)}
    lt = ed.leitura(_quatro(celulas))
    assert lt["hipotese"] == "não confirmada"
    assert list(lt["celulas"]["resultado"]) == ["confirmada", "não confirmada com significância", "refutada",
                                                "refutada"]
    t = lt["texto"]
    assert "2018, Spearman: o M2 ordena melhor do que a decisão revelada" in t
    assert "2018, precisão no top-10 %: o M2 não se distingue da decisão revelada" in t
    assert "2019, Spearman: o M2 fica atrás da decisão revelada" in t
    assert "2019, precisão no top-10 %: o M2 não fica à frente da decisão revelada (diferença nula" in t
    assert "+0,100 [IC 95 % +0,050; +0,150]" in t and "melhor em 2 de 4 cortes" in t
    assert lt["limitacoes"] == ["2019, Spearman", "2019, precisão no top-10 %"]


def test_leitura_descreve_o_m0_sem_regra():
    todas = {(p, m): (0.1, 0.05, 0.15) for p in ("2018", "2019") for m in ("spearman", "prec_top10")}
    lt = ed.leitura(_quatro(todas))
    d = lt["descritivo_m0"]
    assert len(d) == 4 and (d["modelo_a"] == er.M0).all() and "resultado" not in d.columns


# ====================================================================== CSV e resumo MD5
def test_tabela_csv_com_metricas_por_corte_e_diferencas(resultado):
    r, _ = resultado
    t = ed.tabela_csv(r["metricas_empresa"], r["intervalos"])
    assert list(t.columns) == ed.COLUNAS_CSV
    cortes, difs = t[t["tipo"] == "corte"], t[t["tipo"] == "diferenca"]
    assert len(cortes) == 8 * 2 and len(difs) == 2 * 2 * 2 and len(t) == len(cortes) + len(difs)
    assert list(t["tipo"]) == ["corte"] * 16 + ["diferenca"] * 8
    assert (cortes["modelo_a"] == ed.EMPRESA).all() and cortes["modelo_b"].isna().all()
    assert cortes[["diferenca", "ic95_inf", "ic95_sup", "media_a", "n_cortes", "replicas"]].isna().all().all()
    assert list(cortes["metrica"][:2]) == ["spearman", "prec_top10"]
    assert list(zip(difs["periodo"], difs["modelo_a"], difs["metrica"]))[:4] == [
        ("2018", er.M2, "spearman"), ("2018", er.M2, "prec_top10"), ("2018", er.M0, "spearman"),
        ("2018", er.M0, "prec_top10")]
    assert (difs["modelo_b"] == ed.EMPRESA).all() and difs["valor"].isna().all() and difs["data_corte"].isna().all()


def test_csv_no_formato_dos_g_csv(resultado, tmp_path):
    r, _ = resultado
    t = ed.tabela_csv(r["metricas_empresa"], r["intervalos"])
    caminho = tmp_path / "G_referencia_empresa_d14.csv"
    ed.escrever_csv(t, caminho)
    bruto = caminho.read_bytes()
    assert b"\r" not in bruto and bruto.endswith(b"\n")
    linhas = bruto.decode("utf-8").splitlines()
    assert linhas[0] == ",".join(ed.COLUNAS_CSV)
    corte = linhas[1].split(",")
    assert corte[:6] == ["corte", "2018", "2018-01-01", ed.EMPRESA, "", "spearman"]
    assert corte[6] == "" and corte[7].isdigit()                           # inteiros sem «.0», nulos vazios
    dif = linhas[17].split(",")
    assert dif[2] == "" and dif[6] == "4" and dif[-2:] == ["20", "0"]
    lido = pd.read_csv(io.BytesIO(bruto))                                  # precisão total (ida e volta exata)
    np.testing.assert_array_equal(lido["ic95_inf"].to_numpy(dtype="float64"),
                                  t["ic95_inf"].to_numpy(dtype="float64"))
    np.testing.assert_array_equal(lido["valor"].to_numpy(dtype="float64"), t["valor"].to_numpy(dtype="float64"))


def test_reais_escritos_como_no_psql(tmp_path):
    """O `\\copy … CSV` do PostgreSQL escreve um real inteiro sem «.0» (0, 1) e o resto com a representação mais
    curta que volta ao mesmo valor; os G_*.csv vêm daí."""
    reais = [0.0, 1.0, 0.5, 1e-05, np.nan, -0.0, 0.2084942084942085]
    t = pd.DataFrame({c: [None] * len(reais) for c in ed.COLUNAS_CSV}).assign(tipo="corte", valor=reais)
    caminho = tmp_path / "reais.csv"
    ed.escrever_csv(t, caminho)
    valores = [linha.split(",")[ed.COLUNAS_CSV.index("valor")]
               for linha in caminho.read_text(encoding="utf-8").splitlines()[1:]]
    assert valores == ["0", "1", "0.5", "1e-05", "", "-0", "0.2084942084942085"]


def test_consulta_md5_le_todas_as_linhas_por_ordem_fixa():
    q = ed.consulta_md5("ml.robustez_deteccao")
    assert q.lstrip().upper().startswith("SELECT") and "FROM ml.robustez_deteccao t" in q
    assert "md5(" in q and "ORDER BY t::text" in q and "count(*)" in q
    assert ed.TABELAS_MD5 == ("dw.fact_previsao", "dw.fact_tendencia_atributo", "ml.avaliacao_deteccao",
                              "ml.antecedencia_deteccao", "ml.persistencia_alertas", "ml.comparacao_atributo",
                              "ml.robustez_deteccao", "ml.robustez_leitura")
    with pytest.raises(ValueError):
        ed.consulta_md5("ml.robustez_deteccao; DROP TABLE x")


def test_md5_iguais_compara_tabela_a_tabela():
    antes = pd.DataFrame({"tabela": ["a", "b"], "linhas": [1, 2], "md5": ["x", "y"]})
    assert ed.md5_diferentes(antes, antes.copy()) == []
    assert ed.md5_diferentes(antes, antes.assign(md5=["x", "z"])) == ["b"]
    assert ed.md5_diferentes(antes, antes.assign(linhas=[0, 2])) == ["a"]
    assert ed.md5_global(antes) == ed.md5_global(antes.copy()) != ed.md5_global(antes.assign(md5=["x", "z"]))
