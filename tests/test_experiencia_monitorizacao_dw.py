"""Experiência P-08 (monitorização retrospetiva por atributo) no DW principal (marcador `integracao`), só leitura.

Depois de aplicar o script 18 (python -m src.bootstrap.criar_dw --atualizar) e de correr a experiência
(python -m src.analise.experiencia_monitorizacao), confirma que:
  * as verificações do registo passam com os dados reais (docs/ideias.md, P-08: 2 724 janelas, 2 538 / 102 / 84 por
    período, 54 séries, 611 e 29 janelas do grupo A, 1 927 e 55 do grupo B, janelas do período seguinte por série);
  * o resumo MD5 das tabelas e da vista não muda durante a leitura;
  * os dois CSV publicados no Anexo G são iguais aos que o mesmo cálculo dá agora (fins de linha normalizados, porque
    o Git pode convertê-los no checkout).
Repete o cálculo sem gravar nada no repositório nem na base. Os testes da vista contra o recálculo em pandas estão em
tests/test_operacao_monitorizacao_dw.py.
"""
from __future__ import annotations

import pytest

from src.analise import experiencia_monitorizacao as em
from src.config import carregar_config

pytestmark = pytest.mark.integracao
CSV = (em.CSV_JANELAS, em.CSV_RESUMO)


def _texto(caminho) -> str:
    return caminho.read_bytes().decode("utf-8").replace("\r\n", "\n")


def test_csv_publicados_existem():
    for nome in CSV:
        assert (em.SAIDA / nome).is_file(), f"falta {nome}: corra python -m src.analise.experiencia_monitorizacao"


@pytest.fixture(scope="module")
def resultado(tmp_path_factory):
    return em.executar(tmp_path_factory.mktemp("p08"), gravar=True)


def test_verificacoes_do_registo_e_md5(resultado):
    assert resultado["base"] == carregar_config().dw.nome
    assert resultado["verificacoes_ok"], resultado["falhas"]
    assert resultado["md5_ok"]
    assert resultado["leitura"] is not None


def test_csv_publicados_iguais_ao_recalculo(resultado):
    assert [c.name for c in resultado["gravado"]] == list(CSV)
    for novo in resultado["gravado"]:
        assert _texto(novo) == _texto(em.SAIDA / novo.name), novo.name
