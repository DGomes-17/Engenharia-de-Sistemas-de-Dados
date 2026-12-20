"""Deteção precoce: codificação e limiar fora da dobra (H-02), artefacto do modelo (RM9) e avaliação sem previsões
(ML-09), com dados sintéticos."""
from __future__ import annotations

import json
import os
import re
import subprocess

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


# ====================================================================== RM9: todos os modelos do corte operacional
REF = pd.Timestamp("2020-02-24").date()


def _com_lancamentos_em_2020(v: pd.DataFrame) -> pd.DataFrame:
    """Os lançamentos de 2019 passam para 2020: o corte operacional fica com produtos a prever."""
    v = v.copy()
    v.loc[v["data_lancamento"] >= pd.Timestamp("2019-01-01"), "data_lancamento"] += pd.Timedelta(days=365)
    v["data_origem"] = v["data_lancamento"] + pd.Timedelta(days=14)
    v["data_fim_alvo"] = v["data_origem"] + pd.Timedelta(days=69)
    return v


def _sem_repositorio_git(monkeypatch, pasta):
    """Tira as variáveis GIT_* do ambiente (o hook de pré-commit define o GIT_DIR) e impede a procura acima de `pasta`."""
    for chave in [k for k in os.environ if k.startswith("GIT_")]:
        monkeypatch.delenv(chave)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(pasta.parent))


def test_artefactos_dos_cinco_modelos_reproduzem_previsoes_percentis_e_classes(tmp_path, monkeypatch):
    v = _com_lancamentos_em_2020(_variaveis())
    ajustes: dict = {}
    prev, _ = avaliar(v, cortes=[], ajustes=ajustes)
    caminhos = artefactos.guardar_corte(ajustes[CORTE_OPERACIONAL], CORTE_OPERACIONAL, "base_teste", REF, 7,
                                        pasta=tmp_path)
    assert [c.name for c in caminhos] == [f"base_teste_{m}_ref20200224.joblib" for m in artefactos.MODELOS_GUARDADOS]
    assert set(artefactos.MODELOS_GUARDADOS) == set(prev["modelo_codigo"])
    assert sorted(tmp_path.glob("*.joblib")) == sorted(caminhos)                 # nada das dobras nem de outros cortes

    def recusa(*args, **kwargs):
        raise AssertionError("pontuar um produto não pode treinar nada")
    monkeypatch.setattr(deteccao_precoce.HistGradientBoostingRegressor, "fit", recusa)
    monkeypatch.setattr(deteccao_precoce, "_ajustar", recusa)
    for caminho in caminhos:
        artefacto = artefactos.carregar(caminho)
        esperado = prev[prev["modelo_codigo"] == artefacto["codigo"]]
        teste = v.set_index("produto_key").loc[esperado["produto_key"]].reset_index()
        r = artefactos.prever(artefacto, teste)
        np.testing.assert_array_equal(r["valor_previsto"].to_numpy(), esperado["valor_previsto"].to_numpy())
        np.testing.assert_array_equal(r["percentil_previsto"].to_numpy(), esperado["percentil_previsto"].to_numpy())
        assert (r["classe_alerta"].to_numpy() == esperado["classe_alerta"].to_numpy()).all()


def test_o_ingenuo_pontua_sem_modelo_e_com_a_media_global_para_categorias_novas(tmp_path):
    v = _com_lancamentos_em_2020(_variaveis())
    ajustes: dict = {}
    avaliar(v, cortes=[], ajustes=ajustes)
    info = ajustes[CORTE_OPERACIONAL]
    caminho = artefactos.guardar(artefactos.construir(info, CORTE_OPERACIONAL, deteccao_precoce.INGENUO),
                                 "base_teste", REF, 7, pasta=tmp_path)
    artefacto = artefactos.carregar(caminho)
    assert artefacto["modelo"] is None and artefacto["colunas"] == ["te_categoria"]
    novos = v.head(3).assign(categoria_key=[2, 3, 99])                          # a categoria 99 não existe no treino
    r = artefactos.prever(artefacto, novos)
    media = info["codificacao"]["categoria"]
    esperado = np.expm1([media[2], media[3], info["codificacao"]["media_global"]])
    np.testing.assert_array_equal(r["valor_previsto"].to_numpy(), esperado)


def test_metadados_ligam_o_artefacto_ao_commit_aos_parametros_e_ao_treino(tmp_path):
    v = _com_lancamentos_em_2020(_variaveis())
    ajustes: dict = {}
    avaliar(v, cortes=[], ajustes=ajustes)
    info = ajustes[CORTE_OPERACIONAL]
    caminhos = artefactos.guardar_corte(info, CORTE_OPERACIONAL, "base_teste", REF, 7, pasta=tmp_path)
    comuns = {"k_dobras": deteccao_precoce.K_DOBRAS, "semente_dobras": deteccao_precoce.SEMENTE_DOBRAS,
              "percentil_alerta": deteccao_precoce.PERCENTIL_ALERTA}
    for caminho in caminhos:
        meta = json.loads(caminho.with_suffix(".json").read_text(encoding="utf-8"))
        assert meta["commit"] is None or re.fullmatch(r"[0-9a-f]{40}", meta["commit"])
        assert (meta["commit"] is None) == (meta["alteracoes_por_gravar"] is None)
        assert re.fullmatch(r"[0-9a-f]{64}", meta["sha256_treino"])
        assert meta["fora_da_dobra"]["n"] == info["n_treino"] and re.fullmatch(r"[0-9a-f]{64}",
                                                                               meta["fora_da_dobra"]["sha256"])
        artefacto = artefactos.carregar(caminho)
        if meta["codigo"] == deteccao_precoce.INGENUO:
            assert meta["parametros"] == comuns
        else:
            assert meta["parametros"] == {**deteccao_precoce.PARAMETROS_HGB, **comuns}
            params = artefacto["modelo"].get_params()
            assert {k: params[k] for k in deteccao_precoce.PARAMETROS_HGB} == deteccao_precoce.PARAMETROS_HGB
    impressoes = info["sha256_treino"]
    assert set(impressoes) == set(artefactos.MODELOS_GUARDADOS) and len(set(impressoes.values())) == 5
    outros: dict = {}
    avaliar(v, cortes=[], ajustes=outros)
    assert outros[CORTE_OPERACIONAL]["sha256_treino"] == impressoes                 # estável entre execuções
    # retreinar com os mesmos dados dá o mesmo ficheiro: no registo, repetir a etapa não parece uma versão nova
    outra = artefactos.guardar_corte(outros[CORTE_OPERACIONAL], CORTE_OPERACIONAL, "base_teste", REF, 8,
                                     pasta=tmp_path / "outra")
    assert [artefactos._sha256(c) for c in outra] == [artefactos._sha256(c) for c in caminhos]
    mudado = v.copy()
    mudado.loc[mudado["data_fim_alvo"] < CORTE_OPERACIONAL, "alvo_d14_d84"] += 1.0
    avaliar(mudado, cortes=[], ajustes=outros)
    assert all(outros[CORTE_OPERACIONAL]["sha256_treino"][m] != impressoes[m] for m in impressoes)


def test_estado_do_git_com_alteracoes_por_gravar_e_fora_de_um_repositorio(tmp_path, monkeypatch):
    _sem_repositorio_git(monkeypatch, tmp_path)
    assert artefactos.estado_git(tmp_path) == {"commit": None, "alteracoes_por_gravar": None}

    def git_falso(saida_status):
        def run(args, **kwargs):
            saida = "a" * 40 + "\n" if "rev-parse" in args else saida_status
            return subprocess.CompletedProcess(args, 0, stdout=saida, stderr="")
        return run
    monkeypatch.setattr(artefactos.subprocess, "run", git_falso(" M src/analise/artefactos.py\n"))
    assert artefactos.estado_git(tmp_path) == {"commit": "a" * 40, "alteracoes_por_gravar": True}
    monkeypatch.setattr(artefactos.subprocess, "run", git_falso(""))
    assert artefactos.estado_git(tmp_path) == {"commit": "a" * 40, "alteracoes_por_gravar": False}

    def sem_git(args, **kwargs):
        raise FileNotFoundError("git")
    monkeypatch.setattr(artefactos.subprocess, "run", sem_git)
    assert artefactos.estado_git(tmp_path) == {"commit": None, "alteracoes_por_gravar": None}


def test_estado_do_git_le_nomes_de_ficheiro_em_utf8(tmp_path, monkeypatch):
    """Com core.quotepath=false, o git escreve os nomes em UTF-8; lidos com a página de código do Windows (cp1252),
    o byte 0x81 de «Á» não existe e a etapa deteccao falhava por causa de um metadado."""
    _sem_repositorio_git(monkeypatch, tmp_path)
    vazio = tmp_path / "gitconfig"
    vazio.write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(vazio))          # sem a configuração de quem corre os testes
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    repo = tmp_path / "repo"

    def git(*args):
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=teste", "-c", "user.email=teste@exemplo.pt", *args],
                       check=True, capture_output=True)
    repo.mkdir()
    git("init", "-q")
    git("config", "core.quotepath", "false")
    git("commit", "-q", "--allow-empty", "-m", "inicial")
    (repo / "Árvore.txt").write_text("por gravar", encoding="utf-8")
    estado = artefactos.estado_git(repo)
    assert re.fullmatch(r"[0-9a-f]{40}", estado["commit"]) and estado["alteracoes_por_gravar"] is True


def test_registo_de_versoes_e_listar_recusa_artefactos_alterados(tmp_path):
    v = _com_lancamentos_em_2020(_variaveis())
    ajustes: dict = {}
    avaliar(v, cortes=[], ajustes=ajustes)
    info = ajustes[CORTE_OPERACIONAL]
    for ref, execucao in ((REF, 7), (REF, 8), (pd.Timestamp("2020-03-02").date(), 9)):
        artefactos.guardar_corte(info, CORTE_OPERACIONAL, "base_teste", ref, execucao, pasta=tmp_path)
    atuais = artefactos.listar(tmp_path)
    assert len(atuais) == 10 and set(atuais["execucao_id"]) == {8, 9}             # a mesma data substitui o ficheiro
    historico = artefactos.historico(tmp_path)
    assert len(historico) == 15 and list(historico["execucao_id"]) == [7] * 5 + [8] * 5 + [9] * 5
    assert set(atuais["sha256"]) <= set(historico["sha256"])

    alterado = tmp_path / f"base_teste_P_M0_ref{REF:%Y%m%d}.joblib"
    alterado.write_bytes(alterado.read_bytes() + b"\0")
    with pytest.raises(artefactos.ArtefactoInvalido, match="P_M0"):
        artefactos.listar(tmp_path)
    with pytest.raises(artefactos.ArtefactoInvalido):
        artefactos.carregar(alterado)
    alterado.unlink()
    alterado.with_suffix(".json").unlink()
    assert len(artefactos.listar(tmp_path)) == 9
    (tmp_path / f"base_teste_P_M1_GT_ref{REF:%Y%m%d}.json").unlink()                 # joblib sem metadados
    with pytest.raises(artefactos.ArtefactoInvalido, match="P_M1_GT"):
        artefactos.listar(tmp_path)


def test_guardar_os_modelos_nao_muda_as_tabelas_ml_nem_o_fact_previsao(tmp_path):
    """O treino é o mesmo: guardar só lê os modelos, a codificação, os limiares e as previsões fora da dobra que a
    avaliação já calcula, depois de as previsões estarem feitas. As tabelas ml (avaliacao_deteccao,
    antecedencia_deteccao, curva_espera_deteccao) e o dw.fact_previsao saem só de `prev` e `met`."""
    v = _com_lancamentos_em_2020(_variaveis(500))
    cortes = [pd.Timestamp("2018-10-01")]
    prev_sem, met_sem = avaliar(v, cortes=cortes)
    ajustes: dict = {}
    prev, met = avaliar(v, cortes=cortes, ajustes=ajustes)
    artefactos.guardar_corte(ajustes[CORTE_OPERACIONAL], CORTE_OPERACIONAL, "base_teste", REF, 7, pasta=tmp_path)
    assert not met.empty and set(prev["data_corte"]) == {cortes[0], CORTE_OPERACIONAL}
    pd.testing.assert_frame_equal(prev, prev_sem)
    pd.testing.assert_frame_equal(met, met_sem)


def test_comando_lista_os_artefactos_e_recusa_os_alterados(tmp_path, capsys):
    v = _com_lancamentos_em_2020(_variaveis())
    ajustes: dict = {}
    avaliar(v, cortes=[], ajustes=ajustes)
    assert artefactos.main(["--pasta", str(tmp_path)]) == 0 and "Sem artefactos" in capsys.readouterr().out
    caminhos = artefactos.guardar_corte(ajustes[CORTE_OPERACIONAL], CORTE_OPERACIONAL, "base_teste", REF, 7,
                                        pasta=tmp_path)
    assert artefactos.main(["--pasta", str(tmp_path)]) == 0
    saida = capsys.readouterr().out
    assert all(m in saida for m in artefactos.MODELOS_GUARDADOS) and "5 artefactos" in saida
    caminhos[0].write_bytes(b"outro")
    assert artefactos.main(["--pasta", str(tmp_path)]) == 1 and "RECUSADO" in capsys.readouterr().out


def test_comando_recusa_metadados_e_registo_ilegiveis_com_mensagem_clara(tmp_path, capsys):
    """Um JSON ou uma linha do registo cortados a meio (gravação interrompida) dão RECUSADO e o nome do ficheiro,
    e não um erro do json."""
    minimo = {"codigo": "P_M0", "colunas": [], "limiar_alerta": None, "data_corte": "2020-01-01", "n_treino": 0}
    sem_git = {"commit": None, "alteracoes_por_gravar": None}
    artefactos.guardar(minimo, "base_teste", REF, 7, pasta=tmp_path, git=sem_git)
    with (tmp_path / artefactos.REGISTO).open("a", encoding="utf-8") as registo:
        registo.write('{"codigo": "P_M0", "sha2')
    with pytest.raises(artefactos.ArtefactoInvalido, match="registo.jsonl"):
        artefactos.historico(tmp_path)
    assert artefactos.main(["--pasta", str(tmp_path)]) == 1
    assert "RECUSADO" in (saida := capsys.readouterr().out) and "registo.jsonl" in saida

    meta = tmp_path / f"base_teste_P_M0_ref{REF:%Y%m%d}.json"
    meta.write_text(meta.read_text(encoding="utf-8")[:40], encoding="utf-8")
    with pytest.raises(artefactos.ArtefactoInvalido, match=meta.name):
        artefactos.listar(tmp_path)
    with pytest.raises(artefactos.ArtefactoInvalido, match=meta.name):
        artefactos.carregar(meta.with_suffix(".joblib"))
    assert artefactos.main(["--pasta", str(tmp_path)]) == 1
    assert "RECUSADO" in (saida := capsys.readouterr().out) and meta.name in saida


def test_sem_lancamentos_depois_do_corte_os_cinco_artefactos_reproduzem_o_percentil(tmp_path):
    """O caso do DW principal (o Visuelle 2.0 acaba em 2019): o corte operacional não tem produtos, o ajuste vem de
    `ajuste_sem_teste`, e os 5 artefactos levam na mesma a distribuição fora da dobra e o SHA-256 do treino."""
    v = _variaveis()
    ajustes: dict = {}
    avaliar(v, cortes=[], ajustes=ajustes)
    info = ajustes[CORTE_OPERACIONAL]
    assert info["n_teste"] == 0
    caminhos = artefactos.guardar_corte(info, CORTE_OPERACIONAL, "base_teste", REF, 7, pasta=tmp_path)
    for caminho in caminhos:
        artefacto = artefactos.carregar(caminho)
        codigo = artefacto["codigo"]
        meta = json.loads(caminho.with_suffix(".json").read_text(encoding="utf-8"))
        assert meta["sha256_treino"] == info["sha256_treino"][codigo]
        assert meta["fora_da_dobra"]["n"] == info["n_treino"]
        r = artefactos.prever(artefacto, v.head(20))
        esperado = deteccao_precoce._percentil(info["fora_da_dobra"][codigo], r["valor_previsto"].to_numpy())
        np.testing.assert_array_equal(r["percentil_previsto"].to_numpy(), esperado)
        assert r["percentil_previsto"].between(0, 1).all()
