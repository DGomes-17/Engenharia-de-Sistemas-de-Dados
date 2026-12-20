"""Testes unitários da D-04 no Metabase (ADR-0017), com uma API falsa: a coleção do projeto passa de «Nuna Lie» a
«ZAZA» sem duplicar os dashboards, e o administrador passa a ter o apelido «ZAZA». Não precisam do Metabase."""
from __future__ import annotations

import pytest

from src.metabase import POR_OMISSAO
from src.metabase.dashboards import COLECAO, COLECAO_ANTIGA, NOME_SITE
from src.metabase.provisionar import (DESCRICAO_COLECAO, ErroMetabase, administrador_zaza, arquivar_obsoletos,
                                      renomear_colecao_antiga)

pytestmark = pytest.mark.unitario


class ApiFalsa:
    """Responde aos GET que as funções usam e regista os PUT."""

    def __init__(self, colecoes: list[dict], itens: dict[int, list[dict]] | None = None, apelido: str = "Nuna Lie"):
        self.colecoes = colecoes
        self.itens = itens or {}
        self.utilizador = {"id": 1, "first_name": "Administrador", "last_name": apelido}
        self.puts: list[tuple[str, dict]] = []

    def get(self, caminho: str):
        if caminho == "/api/collection":
            return self.colecoes
        if caminho == "/api/user/current":
            return self.utilizador
        if caminho.startswith("/api/collection/") and "/items?models=" in caminho:
            colecao_id, modelo = int(caminho.split("/")[3]), caminho.split("models=")[1]
            return {"data": [i for i in self.itens.get(colecao_id, []) if i["model"] == modelo]}
        raise AssertionError(f"GET inesperado: {caminho}")

    def put(self, caminho: str, corpo: dict):
        self.puts.append((caminho, corpo))


def _colecao(colecao_id: int, nome: str, local: str = "/") -> dict:
    return {"id": colecao_id, "name": nome, "location": local, "archived": False}


def test_nomes_da_zaza_na_interface():
    assert COLECAO.startswith("ZAZA") and NOME_SITE.startswith("ZAZA") and "Nuna Lie" in COLECAO_ANTIGA
    assert POR_OMISSAO["METABASE_ADMIN_EMAIL"] == "admin@zaza.local"
    assert "Nuna" not in POR_OMISSAO["METABASE_ADMIN_PASSWORD"]


def test_muda_o_nome_da_colecao_antiga_sem_criar_outra():
    api = ApiFalsa([_colecao(5, COLECAO_ANTIGA), _colecao(6, "1 · Tendências", "/5/")])
    assert renomear_colecao_antiga(api) is not None
    assert api.puts == [("/api/collection/5", {"name": COLECAO, "description": DESCRICAO_COLECAO})]


def test_sem_colecao_antiga_nao_faz_nada():
    api = ApiFalsa([_colecao(7, COLECAO)])
    assert renomear_colecao_antiga(api) is None and api.puts == []


def test_colecao_nova_vazia_e_arquivada_antes_de_mudar_o_nome():
    api = ApiFalsa([_colecao(5, COLECAO_ANTIGA), _colecao(7, COLECAO)])
    renomear_colecao_antiga(api)
    assert api.puts == [("/api/collection/7", {"archived": True}),
                        ("/api/collection/5", {"name": COLECAO, "description": DESCRICAO_COLECAO})]


def test_duas_colecoes_com_conteudo_param_sem_mudar_nada():
    api = ApiFalsa([_colecao(5, COLECAO_ANTIGA), _colecao(7, COLECAO)],
                   itens={7: [{"model": "dashboard", "name": "1 · Tendências", "id": 30}]})
    with pytest.raises(ErroMetabase, match="as duas com conteúdo"):
        renomear_colecao_antiga(api)
    assert api.puts == []


def test_apelido_do_administrador():
    antigo, novo = ApiFalsa([]), ApiFalsa([], apelido="ZAZA")
    administrador_zaza(antigo)
    administrador_zaza(novo)
    assert antigo.puts == [("/api/user/1", {"last_name": "ZAZA"})] and novo.puts == []


def test_arquiva_so_os_cartoes_e_dashboards_que_sairam_da_especificacao():
    """MB-15: um cartão que mudou de título deixava o antigo na coleção; agora é arquivado (reversível)."""
    api = ApiFalsa([], itens={
        8: [{"model": "card", "name": "1 · Intensidade", "id": 81}, {"model": "card", "name": "1 · Título antigo", "id": 82},
            {"model": "dashboard", "name": "1 · Tendências", "id": 83}],
        9: [{"model": "dashboard", "name": "9 · Dashboard retirado", "id": 91}]})
    arquivados = arquivar_obsoletos(api, [8, 9], {"1 · Intensidade"}, {"1 · Tendências"})
    assert api.puts == [("/api/card/82", {"archived": True}), ("/api/dashboard/91", {"archived": True})]
    assert arquivados == ["card «1 · Título antigo»", "dashboard «9 · Dashboard retirado»"]
    api.puts.clear()
    assert arquivar_obsoletos(api, [8], {"1 · Intensidade", "1 · Título antigo"}, {"1 · Tendências"}) == []
    assert api.puts == []
