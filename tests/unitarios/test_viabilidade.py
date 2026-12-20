"""Testes da viabilidade em unidades contáveis (cap. 2, «Compensa?»; src/analise/viabilidade.py).

Leem os CSV versionados do Anexo G (`docs/relatorio/anexos/repositorio/`), sem bases nem .env, e conferem os números
publicados na subsecção.
"""
from __future__ import annotations

import numpy as np
import pytest

from src.analise.deteccao_precoce import precisao_top
from src.analise.viabilidade import (M0, M2, VARIANTES, acertos_top, alertas, carga_semanal, ganhos_alertas,
                                     ganhos_top10, ler, tamanho_lista_top)

pytestmark = pytest.mark.unitario


@pytest.fixture(scope="module")
def aval():
    return ler("G_avaliacao_deteccao.csv")


@pytest.fixture(scope="module")
def antecedencia():
    return ler("G_antecedencia_deteccao.csv")


def test_tamanho_da_lista_igual_ao_de_precisao_top_sem_empates():
    # 10 e os tamanhos das coortes de teste de 2018 e de 2019 (G.1)
    for n in (10, 338, 384, 431, 470, 481, 486, 524, 537):
        rng = np.random.default_rng(n)
        y, yh = rng.uniform(0, 100, n), rng.uniform(0, 100, n)
        acertos = (y >= np.quantile(y, 0.9)) & (yh >= np.quantile(yh, 0.9))
        assert (yh >= np.quantile(yh, 0.9)).sum() == tamanho_lista_top(n)
        assert precisao_top(y, yh) * tamanho_lista_top(n) == pytest.approx(acertos.sum())


def test_acertos_dos_modelos_sao_inteiros_em_todos_os_cortes(aval):
    # Confirma, nos dados, o tamanho da lista: precisão × tamanho dá um número inteiro de produtos.
    for variante, _ in VARIANTES.values():
        for modelo in (M0, M2):
            acertos = acertos_top(aval, variante, modelo)
            assert len(acertos) == 4
            assert np.allclose(acertos, acertos.round(), atol=1e-6)


def test_alertas_do_m2_face_ao_m0(antecedencia):
    assert ganhos_alertas(antecedencia) == {"alertas": -214, "falsos_positivos": -220, "acertos": 6}
    a = alertas(antecedencia)
    assert (a.at[M0, "alertas"], a.at[M2, "alertas"]) == (601, 387)


def test_limiar_por_alerta_e_falsos_positivos_sobre_acertos(antecedencia):
    a = alertas(antecedencia)
    assert a.at[M2, "limiar_r"] == pytest.approx((1 - a.at[M2, "precisao"]) / a.at[M2, "precisao"])
    assert round(a.at[M2, "limiar_r"], 1) == 2.0
    assert round(a.at[M0, "limiar_r"], 1) == 3.9


def test_acertos_no_top10_do_m2_face_ao_m0_e_a_regra(aval):
    top = ganhos_top10(aval, ler("G_robustez_deteccao.csv")).set_index(["periodo", "referencia"])
    assert top.loc[("2019", M0), ["lista", "acertos_m2", "acertos_ref", "diferenca"]].tolist() == [190, 98, 73, 25]
    assert top.loc[("2018", M0), ["lista", "acertos_m2", "acertos_ref", "diferenca"]].tolist() == [179, 81, 55, 26]
    assert top.loc[("2019", "R_REGRA_D14"), "diferenca"] == pytest.approx(10)
    assert round(top.loc[("2018", "R_REGRA_D14"), "diferenca"]) == -9
    # O IC é o da diferença de precisão (G.3): inclui o 0 face à regra nos dois anos e exclui-o face ao M0.
    regra = top.xs("R_REGRA_D14", level="referencia")
    assert ((regra["ic95_inf"] < 0) & (regra["ic95_sup"] > 0)).all()
    assert (top.xs(M0, level="referencia")["ic95_inf"] > 0).all()


def test_carga_semanal_de_revisao():
    carga = carga_semanal()
    assert round(carga["produto"], 1) == 7.5
    assert round(carga["atributo"], 1) == 2.3
