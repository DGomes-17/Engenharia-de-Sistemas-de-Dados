"""Reprocessamento a partir da camada raw, sem voltar à origem nem ao MongoDB (E50).

Testes:
  * unitários: as reviews e os produtos lidos da raw voltam à forma que o extrator do MongoDB devolve, e a
    transformação dá o mesmo resultado; projeção dos factos por chaves naturais; resumo da comparação;
  * integração, em bases TEMPORÁRIAS `visuelle_dw_teste_reprocessamento_*` no servidor do DW (criadas e apagadas
    pelos próprios testes; nunca escrevem no DW principal nem na origem). A configuração da origem aponta para uma
    porta onde não há nada: qualquer ligação à origem durante o reprocessamento faria o teste falhar;
  * `completo`: a primeira extração das reviews do DW principal (só lido), com a regra atual (P-07), reproduz o facto.
"""
from __future__ import annotations

import dataclasses
from datetime import date

import pandas as pd
import pytest
from sqlalchemy import text

from src.bootstrap.criar_dw import criar
from src.config import carregar_config
from src.main_etl import etapa_dimensoes
from src.utils.bd import criar_engine

CFG = carregar_config()
PREFIXO = "visuelle_dw_teste_reprocessamento_"
ORIGEM_INALCANCAVEL = dataclasses.replace(CFG.origem, host="127.0.0.1", porta=1)
integracao = pytest.mark.integracao


def q(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).all()


class DwTemporario:
    """Base temporária no servidor do DW com a estrutura completa (padrão de tests/test_fase3_factos.py)."""

    def __init__(self, sufixo: str):
        self.nome = PREFIXO + sufixo
        assert self.nome not in (CFG.dw.nome, CFG.origem.nome)
        self.cfg = dataclasses.replace(CFG, dw=dataclasses.replace(CFG.dw, nome=self.nome))
        self._admin = criar_engine(CFG.dw, isolation_level="AUTOCOMMIT")
        with self._admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{self.nome}" WITH (FORCE)'))
            c.execute(text(f'CREATE DATABASE "{self.nome}"'))
        criar(self.cfg)
        self.engine = criar_engine(self.cfg.dw)

    def apagar(self):
        self.engine.dispose()
        with self._admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{self.nome}" WITH (FORCE)'))
        self._admin.dispose()


# ====================================================================== dimensões com outro extrator
@integracao
def test_dimensoes_com_os_dados_mestre_de_outro_extrator():
    """etapa_dimensoes com `extrair_mestre`: carrega as dimensões sem ler a origem, que nem é alcançável."""
    produtos = pd.DataFrame({"produto_id": [1, 2], "estacao": ["SS17", "AW17"], "categoria": ["long sleeve", "maxi"],
                             "cor": ["black", "red"], "tecido": ["cotton", "linen"],
                             "atributos_conhecidos": [True, True]})
    lojas = pd.DataFrame({"loja_id": [10, 11]})
    marcos = pd.DataFrame({"produto_id": [1, 2],
                           "primeira_reposicao": pd.to_datetime(["2017-03-06", None]),
                           "primeira_compra": pd.to_datetime(["2017-03-07 10:00:00", "2017-03-20 09:30:00"])})
    pedidos = []

    def extrair(engine, ref):
        pedidos.append(ref)
        return produtos, lojas, marcos

    base = DwTemporario("dimensoes")
    try:
        cfg = dataclasses.replace(base.cfg, origem=ORIGEM_INALCANCAVEL)
        resumo = etapa_dimensoes(date(2017, 4, 3), cfg, extrair_mestre=extrair)
        assert pedidos == [date(2017, 4, 3)]
        assert resumo["dim_produto"] == 2 and resumo["dim_loja"] == 2
        assert q(base.engine, """SELECT p.produto_id, c.valor, p.data_lancamento_ref, p.origem_data_lancamento
                                 FROM dw.dim_produto p JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key
                                 WHERE p.produto_id > 0 ORDER BY 1""") == [
            (1, "long sleeve", date(2017, 3, 13), "reposicao"), (2, "maxi", date(2017, 3, 20), "primeira_compra")]
        assert q(base.engine, "SELECT loja_id FROM dw.dim_loja WHERE loja_id > 0 ORDER BY 1") == [(10,), (11,)]
        assert q(base.engine, "SELECT count(*) FROM raw.produto") == [(2,)]
    finally:
        base.apagar()
