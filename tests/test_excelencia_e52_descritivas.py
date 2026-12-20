"""Análises descritivas E52 (P-14 a P-18) com o DW principal, só de leitura.

A ligação da experiência abre em modo só de leitura (uma escrita falha), o resumo MD5 das 8 tabelas das regras comuns
é estável entre duas leituras, e o emparelhamento da P-14 com o A_B0_PURO reproduz, somado por período, o ganho de
`ml.comparacao_atributo` (verificação registada). Não grava CSV nem escreve nas bases.
"""
from __future__ import annotations

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from src.analise import experiencia_descritivas as ed

pytestmark = pytest.mark.integracao


@pytest.fixture(scope="module")
def motor():
    eng = ed.ligar()
    yield eng
    eng.dispose()


def test_ligacao_so_de_leitura_recusa_escritas(motor):
    with motor.connect() as c:
        assert c.execute(text("SHOW default_transaction_read_only")).scalar() == "on"
        with pytest.raises(DBAPIError):
            c.execute(text("CREATE TEMP TABLE tmp_e52 (x integer)"))
        c.rollback()


def test_resumo_md5_e_estavel_e_cobre_as_8_tabelas(motor):
    with motor.connect() as c:
        a = ed.resumo_md5(c)
    with motor.connect() as c:
        b = ed.resumo_md5(c)
    assert a == b
    assert [t for t, _, _ in a] == list(ed.TABELAS_MD5)
    assert all(n > 0 for _, n, _ in a)


def test_p14_emparelhamento_reproduz_a_comparacao_publicada(motor):
    with motor.connect() as c:
        r = ed.parte_a(c)
    g = r["csv"]["E52a_ganho_por_origem.csv"]
    origens = g[g["modelo_codigo"] == "A_MOMENTUM"].groupby("horizonte")["origem"].nunique().to_dict()
    assert origens == {1: 58, 4: 55, 8: 51}
    assert set(g["modelo_codigo"]) == {"A_B0_CONST", "A_ETS", "A_GT", "A_MOMENTUM", "A_MOMENTUM_ACEL", "A_MOMENTUM_GT"}
