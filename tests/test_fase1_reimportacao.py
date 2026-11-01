"""Fase 1 — reimportação controlada com --recriar (teste lento, ~1 minuto).

Verifica que reimportar dá exatamente o mesmo resultado (sem duplicar) e que uma falha
a meio deixa a base como estava (transação única).
Executar: python -m pytest -m lento
"""
import pandas as pd
import pytest
from sqlalchemy import text

from src.bootstrap import importar_origem
from src.config import carregar_config
from src.utils.bd import criar_engine

pytestmark = [pytest.mark.integracao, pytest.mark.lento]
CFG = carregar_config()

IMPRESSAO = """
SELECT (SELECT count(*) FROM origem.compra_cliente), (SELECT sum(quantidade) FROM origem.compra_cliente),
       (SELECT count(*) FROM origem.venda_semanal_relatorio), (SELECT sum(unidades) FROM origem.venda_semanal_relatorio),
       (SELECT count(*) FROM origem.desconto_semanal), (SELECT sum(desconto::text::numeric) FROM origem.desconto_semanal),
       (SELECT count(*) FROM origem.reposicao), (SELECT sum(quantidade) FROM origem.reposicao),
       (SELECT sum(preco_normalizado::text::numeric) FROM origem.lancamento_produto_loja),
       (SELECT count(*) FROM origem.produto), (SELECT count(*) FROM origem.loja), (SELECT count(*) FROM origem.cliente)
"""


def impressao():
    engine = criar_engine(CFG.origem)
    try:
        with engine.connect() as c:
            return tuple(c.execute(text(IMPRESSAO)).one())
    finally:
        engine.dispose()


def test_recriar_produz_exatamente_o_mesmo_resultado():
    antes = impressao()
    importar_origem.importar(CFG, recriar=True)
    assert impressao() == antes


def test_falha_a_meio_deixa_a_base_como_estava(monkeypatch):
    antes = impressao()
    original = importar_origem.copiar

    def copiar_com_falha(cursor, tabela, df):
        if tabela == "compra_cliente":
            raise RuntimeError("falha simulada a meio da carga")
        original(cursor, tabela, df)

    monkeypatch.setattr(importar_origem, "copiar", copiar_com_falha)
    with pytest.raises(RuntimeError, match="falha simulada"):
        importar_origem.importar(CFG, recriar=True)
    assert impressao() == antes
