"""P-10 (E25), com os dados reais do DW principal, só por SELECT (transações só de leitura).

1. Resumo MD5 das tabelas de resultados: duas leituras seguidas dão o mesmo resumo (rápido).
2. `lento` (cerca de 3 minutos: modelos dos 8 cortes e 2 000 réplicas do bootstrap): com as comparações alargadas à
   `R_EMPRESA_D14`, as 28 linhas de ml.robustez_deteccao recalculadas ficam iguais (diferença 0), e as métricas de
   2019 dos modelos do catálogo são iguais às da variante oficial de ml.avaliacao_deteccao. São as duas
   verificações que o pré-registo pede antes de ler o resultado; o teste não olha para as linhas novas.
"""
from __future__ import annotations

import pytest

from src.analise import experiencia_empresa_d14 as ed
from src.analise import experiencia_robustez as er
from src.config import carregar_config
from src.utils.bd import criar_engine

integracao, lento = pytest.mark.integracao, pytest.mark.lento


@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(carregar_config().dw)
    yield engine
    engine.dispose()


@integracao
def test_resumo_md5_estavel_e_completo(dw):
    with ed.leitura_so(dw) as c:
        antes = ed.resumo_md5(c)
    with ed.leitura_so(dw) as c:
        depois = ed.resumo_md5(c)
    assert list(antes["tabela"]) == list(ed.TABELAS_MD5) and (antes["linhas"] > 0).all()
    assert ed.md5_diferentes(antes, depois) == []
    assert antes.loc[antes["tabela"] == "ml.robustez_deteccao", "linhas"].item() == 28


@integracao
@lento
def test_comparacoes_alargadas_reproduzem_a_p06_e_a_variante_oficial(dw):
    with ed.leitura_so(dw) as c:
        var, guardado, oficial = er.ler_variaveis(c), ed.ler_robustez(c), ed.ler_oficial(c)
    r = ed.calcular(var)
    assert len(guardado) == 28
    assert ed.diferencas_robustez(r["intervalos"], guardado) == []
    assert er.diferencas_da_oficial(r["metricas_catalogo_2019"], oficial) == []
