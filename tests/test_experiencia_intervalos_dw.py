"""P-12 (parte A): o CSV publicado dos intervalos de previsão do M2 é coerente com o DW principal (só leitura).

Precisa do DW a correr e do CSV gerado por `python -m src.analise.experiencia_intervalos`."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from src.analise import experiencia_intervalos as ei
from src.config import carregar_config
from src.utils.bd import criar_engine

pytestmark = pytest.mark.integracao


@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(carregar_config().dw, connect_args={"options": "-c default_transaction_read_only=on"})
    yield engine
    engine.dispose()


def test_resumo_md5_das_tabelas_de_resultados(dw):
    with dw.connect() as c:
        resumo = ei.resumo_md5(c)
        assert ei.resumos_iguais(resumo, ei.resumo_md5(c))
    assert tuple(resumo["tabela"]) == ei.TABELAS_MD5
    assert (resumo["linhas"] > 0).all() and resumo["md5"].str.fullmatch(r"[0-9a-f]{32}").all()


def test_csv_dos_intervalos_coerente_com_o_dw(dw):
    t = pd.read_csv(ei.SAIDA, dtype={"periodo": str})
    assert list(t.columns) == ei.COLUNAS and len(t) == 2 * 4 * 2
    assert set(zip(t["periodo"], t["nivel"])) == {(p, n) for p in ("2018", "2019") for n in ei.NIVEIS}
    with dw.connect() as c:
        n_teste = pd.read_sql(text("SELECT data_corte, n_teste, n_treino FROM ml.avaliacao_deteccao "
                                   "WHERE modelo_codigo = 'P_M2_TALOES' AND variante IN ('oficial', 'retroativo_2018')"),
                              c)
    n_teste["data_corte"] = n_teste["data_corte"].astype(str)
    m = t.merge(n_teste, on="data_corte", how="left")
    assert (m["n"] == m["n_teste"]).all() and (m["n_treino_x"] == m["n_treino_y"]).all()
    assert ((t["cobertura"] >= 0) & (t["cobertura"] <= 1)).all()
    np.testing.assert_allclose(t["cobertura"], 1 - (t["falhas_acima"] + t["falhas_abaixo"]) / t["n"], rtol=0, atol=1e-12)
    np.testing.assert_allclose(t["fator_inf"], np.exp(t["q_inf"]), rtol=1e-12)
    largo = t.pivot_table(index="data_corte", columns="nivel", values=["q_inf", "q_sup", "cobertura"])
    assert (largo[("q_inf", 0.95)] <= largo[("q_inf", 0.80)]).all()      # o de 95 % contém o de 80 %
    assert (largo[("q_sup", 0.95)] >= largo[("q_sup", 0.80)]).all()
    assert (largo[("cobertura", 0.95)] >= largo[("cobertura", 0.80)]).all()
