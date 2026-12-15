"""Experiência P-11 (curva de limiares) no DW principal (marcador `integracao`), só leitura.

Depois de
    python -m src.bootstrap.criar_dw --atualizar
    python -m src.main_analise --etapa todas --data-referencia 2020-02-24
confirma as verificações que o pré-registo pede antes de ler (docs/ideias.md, P-11): com L = 3 reproduzem-se as 8 linhas
de ml.persistencia_alertas; a linha «P90 oficial» reproduz ml.antecedencia_deteccao nos 5 modelos; os dados são os do
registo (1 885 de 1 887 produtos com alvo por modelo; 3 775 semanas com z em 57 atributos). Lê numa transação READ
ONLY e confirma que o resumo MD5 das 8 tabelas das regras comuns não muda. Não grava CSV.
"""
from __future__ import annotations

import pytest
from sqlalchemy import text

from src.analise import experiencia_limiares as el
from src.config import carregar_config
from src.utils.bd import criar_engine

pytestmark = pytest.mark.integracao


@pytest.fixture(scope="module")
def resultado():
    engine = criar_engine(carregar_config().dw)
    try:
        md5_antes = el._ler_md5(engine)
        with engine.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            ind, tipos = el.ler_tendencias(c)
            prev = el.ler_previsoes(c)
            pers, ant = el.ler_oficiais(c)
            c.rollback()
        r = el.calcular(ind, tipos, prev, pers, ant)
        r["md5_iguais"] = md5_antes.equals(el._ler_md5(engine))
        yield r
    finally:
        engine.dispose()


def test_dados_sao_os_do_registo(resultado):
    k = resultado["contagens"]
    assert k["modelos"] == sorted(el.CATALOGO), "corra a etapa deteccao depois de criar_dw --atualizar"
    assert k["cortes"] == ["2019-01-01", "2019-04-01", "2019-07-01", "2019-10-01"]
    assert set(k["produtos_por_modelo"].values()) == {1887}
    assert set(k["produtos_com_alvo_por_modelo"].values()) == {1885}
    assert (k["semanas_com_z"], k["atributos_com_z"]) == (3775, 57)


def test_l3_reproduz_ml_persistencia_alertas(resultado):
    assert resultado["verificacao_persistencia"].empty
    assert resultado["max_dif_persistencia"] <= el.TOLERANCIA_VERIFICACAO


def test_p90_oficial_reproduz_ml_antecedencia_deteccao(resultado):
    assert resultado["verificacao_antecedencia"].empty
    assert resultado["max_dif_antecedencia"] <= el.TOLERANCIA_VERIFICACAO


def test_grelhas_completas_e_alvo_fixo(resultado):
    prod, atr = resultado["produto"], resultado["atributo"]
    assert len(prod) == len(el.CATALOGO) * (len(el.LIMIARES_PRODUTO) + 1)
    assert prod["n_top10"].nunique() == 1 and (prod["n_cortes"] == 4).all()
    assert len(atr) == (len(el.LIMIARES_Z) + 1) * 8


def test_leitura_nao_escreve_no_dw(resultado):
    assert resultado["md5_iguais"]
