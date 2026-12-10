"""Deteção precoce: codificação e limiar fora da dobra (H-02), artefacto do modelo (RM9) e avaliação sem previsões
(ML-09), com dados sintéticos."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from src.analise import artefactos, deteccao_precoce
from src.analise.avaliacao_alertas import COLUNAS_ANTECEDENCIA, COLUNAS_CURVA, avaliar_antecedencia
from src.analise.deteccao_precoce import (COLUNAS_PREVISAO, CORTE_OPERACIONAL, _codificar, _dobras, avaliar,
                                          previsoes_fora_da_dobra, previsoes_por_corte)

pytestmark = pytest.mark.unitario
CORTE = pd.Timestamp("2019-04-01")


@pytest.fixture(autouse=True)
def _modelos_rapidos(monkeypatch):
    """Menos iterações do que na análise (300): as propriedades testadas não dependem do número de árvores."""
    monkeypatch.setitem(deteccao_precoce.PARAMETROS_HGB, "max_iter", 25)


def _variaveis(n: int = 260, semente: int = 4) -> pd.DataFrame:
    """Produtos lançados de 2018-01 a 2019-06, com o alvo a depender dos talões e da categoria."""
    rng = np.random.default_rng(semente)
    lanc = pd.Timestamp("2018-01-01") + pd.to_timedelta(rng.integers(0, 540, n), unit="D")
    cat = rng.integers(1, 6, n)
    tal = rng.poisson(4, (n, 2))
    alvo = rng.poisson(3 + 2 * tal.sum(axis=1) + 4 * (cat == 2))
    v = pd.DataFrame({
        "produto_key": np.arange(1, n + 1), "categoria_key": cat, "cor_key": rng.integers(10, 14, n),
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
    return v.sort_values("produto_key").reset_index(drop=True)


def _treino(v: pd.DataFrame) -> pd.DataFrame:
    return v[v["alvo_d14_d84"].notna() & (v["data_fim_alvo"] < CORTE)].reset_index(drop=True)


# ====================================================================== H-02
def test_dobras_deterministas_e_equilibradas():
    d = _dobras(23)
    assert (d == _dobras(23)).all() and sorted(np.bincount(d)) == [4, 4, 5, 5, 5]
    assert (_dobras(1) == 0).all() and len(np.unique(_dobras(3))) == 3


def test_codificacao_do_treino_nao_usa_o_proprio_alvo():
    treino = _treino(_variaveis())
    teste = treino.head(5).copy()
    _codificar(base := treino.copy(), [t1 := teste.copy()])
    mudado = treino.copy()
    mudado.loc[0, "alvo_d14_d84"] = 10_000.0
    _codificar(mudado, [t2 := teste.copy()])
    for papel in ("categoria", "cor", "tecido"):
        assert mudado.loc[0, f"te_{papel}"] == base.loc[0, f"te_{papel}"]            # o próprio alvo não entra
        assert not np.allclose(t1[f"te_{papel}"], t2[f"te_{papel}"])                  # o teste usa todo o treino
        assert (mudado[f"te_{papel}"] != base[f"te_{papel}"]).any()                     # as outras dobras sim


def test_limiar_sai_de_previsoes_fora_da_dobra():
    treino = _treino(_variaveis())
    dobras = _dobras(len(treino))
    base = previsoes_fora_da_dobra(treino)
    mudado = treino.copy()
    mudado.loc[dobras == 0, "alvo_d14_d84"] *= 50                                         # muda os alvos da dobra 0
    outra = previsoes_fora_da_dobra(mudado)
    for codigo, p in base.items():
        assert len(p) == len(treino) and np.isfinite(p).all()
        np.testing.assert_array_equal(p[dobras == 0], outra[codigo][dobras == 0])
        assert not np.array_equal(p[dobras != 0], outra[codigo][dobras != 0])


def test_previsoes_deterministas_e_sem_alertas_iguais():
    v = _variaveis()
    a, info = previsoes_por_corte(v, CORTE)
    b, _ = previsoes_por_corte(v, CORTE)
    pd.testing.assert_frame_equal(a, b)
    assert set(a["classe_alerta"]) <= {"aceleracao_forte", "sem_alerta"} and a["percentil_previsto"].between(0, 1).all()
    assert set(info["limiares"]) == set(a["modelo_codigo"])
    sem, _ = previsoes_por_corte(v, CORTE, com_alertas=False)
    np.testing.assert_array_equal(a["valor_previsto"].to_numpy(), sem["valor_previsto"].to_numpy())
    assert sem["classe_alerta"].isna().all() and sem["percentil_previsto"].isna().all()


@pytest.mark.parametrize("n", [1, 2, 3])
def test_treino_minimo_nao_falha(n):
    v = _variaveis()
    treino = _treino(v).head(n)
    teste = v[(v["data_lancamento"] >= CORTE) & (v["data_lancamento"] < CORTE + pd.DateOffset(months=3))]
    prev, info = previsoes_por_corte(pd.concat([treino, teste]), CORTE)
    assert info["n_treino"] == n and len(prev) == 5 * len(teste)


# ====================================================================== ML-09
def test_sem_produtos_de_teste_a_avaliacao_devolve_tabelas_vazias():
    v = _variaveis()
    prev, met = avaliar(v[v["data_lancamento"] < pd.Timestamp("2018-06-01")], cortes=[pd.Timestamp("2018-03-01")],
                        operacional=False)
    assert prev.empty and list(prev.columns) == COLUNAS_PREVISAO and met.empty
    compras = pd.DataFrame({"produto_key": [1], "dia": [pd.Timestamp("2018-02-01")], "unidades": [1]})
    curva, antecedencia = avaliar_antecedencia(v, prev, compras)
    assert curva.empty and list(curva.columns) == COLUNAS_CURVA
    assert antecedencia.empty and list(antecedencia.columns) == COLUNAS_ANTECEDENCIA


# ====================================================================== RM9
def test_artefacto_guardado_reproduz_as_previsoes(tmp_path):
    v = _variaveis()
    v.loc[v["data_lancamento"] >= pd.Timestamp("2019-01-01"), "data_lancamento"] += pd.Timedelta(days=365)
    v["data_origem"] = v["data_lancamento"] + pd.Timedelta(days=14)
    v["data_fim_alvo"] = v["data_origem"] + pd.Timedelta(days=69)
    ajustes: dict = {}
    prev, _ = avaliar(v, cortes=[], ajustes=ajustes)
    assert CORTE_OPERACIONAL in ajustes
    caminho = artefactos.guardar(artefactos.construir(ajustes[CORTE_OPERACIONAL], CORTE_OPERACIONAL),
                                 "base_teste", pd.Timestamp("2020-02-24").date(), 7, pasta=tmp_path)
    meta = json.loads(caminho.with_suffix(".json").read_text(encoding="utf-8"))
    assert meta["codigo"] == "P_M2_TALOES" and meta["execucao_id"] == 7 and len(meta["sha256"]) == 64
    artefacto = artefactos.carregar(caminho)
    m2 = prev[prev["modelo_codigo"] == "P_M2_TALOES"]
    teste = v.set_index("produto_key").loc[m2["produto_key"]].reset_index()
    r = artefactos.prever(artefacto, teste)
    np.testing.assert_allclose(r["valor_previsto"].to_numpy(), m2["valor_previsto"].to_numpy(), rtol=1e-12)
    assert (r["classe_alerta"].to_numpy() == m2["classe_alerta"].to_numpy()).all()


def test_sem_lancamentos_depois_do_corte_o_modelo_operacional_fica_guardado(tmp_path):
    """O caso real: o Visuelle 2.0 acaba em dezembro de 2019, e o corte operacional (2020-01-01) não tem produtos."""
    v = _variaveis()
    assert (v["data_lancamento"] < CORTE_OPERACIONAL).all()
    ajustes: dict = {}
    prev, met = avaliar(v, cortes=[CORTE], ajustes=ajustes)
    prev_sem, met_sem = avaliar(v, cortes=[CORTE])
    pd.testing.assert_frame_equal(prev, prev_sem)                       # guardar o modelo não muda a avaliação
    pd.testing.assert_frame_equal(met, met_sem)
    info = ajustes[CORTE_OPERACIONAL]
    assert info["n_teste"] == 0 and info["n_treino"] == int((v["data_fim_alvo"] < CORTE_OPERACIONAL).sum())
    assert set(info["limiares"]) == set(deteccao_precoce.MODELOS) | {deteccao_precoce.INGENUO}
    caminho = artefactos.guardar(artefactos.construir(info, CORTE_OPERACIONAL), "base_teste",
                                 pd.Timestamp("2020-02-24").date(), 7, pasta=tmp_path)
    r = artefactos.prever(artefactos.carregar(caminho), v.head(20))
    assert np.isfinite(r["valor_previsto"]).all() and set(r["classe_alerta"]) <= {"aceleracao_forte", "sem_alerta"}


def test_artefacto_alterado_e_recusado(tmp_path):
    caminho = tmp_path / "x.joblib"
    caminho.write_bytes(b"conteudo")
    caminho.with_suffix(".json").write_text(json.dumps({"sha256": "0" * 64}), encoding="utf-8")
    with pytest.raises(artefactos.ArtefactoInvalido):
        artefactos.carregar(caminho)
    caminho.with_suffix(".json").unlink()
    with pytest.raises(artefactos.ArtefactoInvalido):
        artefactos.carregar(caminho)
