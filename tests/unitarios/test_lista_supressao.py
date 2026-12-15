"""RC8: lista de supressão dos titulares eliminados, aplicada na reimportação e na extração (sem bases de dados).

A aterragem é imutável (D5) e as cargas são idempotentes: sem esta lista, reimportar a origem ou as reviews traria de
volta um titular já eliminado (correção do verificador do C05).
"""
from __future__ import annotations

import gzip
import json
import subprocess
from datetime import date, timedelta

import pandas as pd
import pytest

from src import main_etl
from src.bootstrap import importar_origem
from src.bootstrap.importar_reviews import LeituraReviews
from src.config import RAIZ_PROJETO, carregar_config
from src.etl.extratores import extract_origem as ext
from src.etl.extratores import extract_reviews as ext_rev
from src.reviews import ms
from src.utils import supressao

pytestmark = pytest.mark.unitario

BASE = {
    "ORIGEM_DB": "visuelle_origem", "ORIGEM_USER": "origem", "ORIGEM_PASSWORD": "origem",
    "ORIGEM_HOST": "localhost", "ORIGEM_PORT": "5434",
    "DW_DB": "visuelle_dw", "DW_USER": "dw", "DW_PASSWORD": "dw",
    "DW_HOST": "localhost", "DW_PORT": "5433",
    "DADOS_ORIGEM_DIR": "../visuelle2",
}
TITULAR = 170903


# ====================================================================== o ficheiro
def test_lista_inexistente_ou_nao_configurada_esta_vazia(tmp_path):
    for caminho in (tmp_path / "nao_existe.csv", None):
        lista = supressao.ler(caminho)
        assert lista.vazia and lista.clientes == frozenset() and lista.utilizadores == frozenset()


def test_registar_e_idempotente_e_guarda_so_tipo_identificador_e_data(tmp_path):
    caminho = tmp_path / "privado" / "supressao.csv"
    assert supressao.registar(caminho, "cliente_id", TITULAR) is True
    assert supressao.registar(caminho, "cliente_id", str(TITULAR)) is False
    assert supressao.registar(caminho, "user_id", "AGX_1%") is True
    lista = supressao.ler(caminho)
    assert lista.clientes == frozenset({TITULAR}) and lista.utilizadores == frozenset({"AGX_1%"})
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    assert linhas[0] == "tipo,identificador,registado_em" and len(linhas) == 3
    assert linhas[1].startswith(f"cliente_id,{TITULAR},20")


@pytest.mark.parametrize("tipo, valor", [
    ("cliente_id", 0),            # o 0 é o cliente desconhecido, partilhado por muitas linhas
    ("cliente_id", -3), ("cliente_id", "abc"),
    ("user_id", ""), ("user_id", "a|b"),          # «|» separa os campos da chave das reviews
    ("email", "x@y.pt"),
])
def test_identificadores_invalidos_recusados_sem_escrever(tmp_path, tipo, valor):
    with pytest.raises(ValueError):
        supressao.registar(tmp_path / "s.csv", tipo, valor)
    assert not (tmp_path / "s.csv").exists()


def test_caminho_da_lista_e_configuravel_e_fica_fora_do_git():
    padrao = carregar_config(BASE).lista_supressao
    assert padrao.resolve() == (RAIZ_PROJETO / "data" / "privado" / "supressao_titulares.csv").resolve()
    outro = carregar_config({**BASE, "SUPRESSAO_FICHEIRO": "outra/lista.csv"}).lista_supressao
    assert outro.resolve() == (RAIZ_PROJETO / "outra" / "lista.csv").resolve()
    ignorado = subprocess.run(["git", "check-ignore", "-q", "data/privado/supressao_titulares.csv"],
                              cwd=RAIZ_PROJETO, check=False)
    assert ignorado.returncode == 0


# ====================================================================== reimportação
def test_reimportacao_da_origem_tira_o_titular_sem_renumerar_as_linhas():
    tabelas = {
        "compra_cliente": pd.DataFrame({"linha_id": [1, 2, 3, 4], "cliente_id": [5, TITULAR, 7, TITULAR],
                                        "quantidade": [1, 2, 3, 4]}),
        "cliente": pd.DataFrame({"cliente_id": [5, 7, TITULAR]}),
        "loja": pd.DataFrame({"loja_id": [1]}),
    }
    novas, suprimidas = importar_origem.aplicar_supressao(tabelas, frozenset({TITULAR}))
    assert suprimidas == 2
    assert novas["compra_cliente"]["linha_id"].tolist() == [1, 3]          # linha_id = linha do CSV
    assert novas["cliente"]["cliente_id"].tolist() == [5, 7]
    assert novas["loja"] is tabelas["loja"]
    iguais, nenhuma = importar_origem.aplicar_supressao(tabelas, frozenset())
    assert nenhuma == 0 and iguais["compra_cliente"] is tabelas["compra_cliente"]


def _review(u, pa, dia, nota=5):
    return {"rating": nota, "title": "t", "text": "x", "parent_asin": pa, "user_id": u,
            "timestamp": ms(dia) + 12 * 3600 * 1000, "verified_purchase": False}


def test_carga_das_reviews_ignora_os_utilizadores_suprimidos(tmp_path):
    a = date(2019, 3, 4)
    linhas = [_review("u1", "P1", a), _review("u6", "P1", a + timedelta(days=1)),
              _review("u6", "P1", a + timedelta(days=1)), _review("u6", "P9", a + timedelta(days=2)),
              _review("u66", "P1", a + timedelta(days=3))]
    caminho = tmp_path / "reviews.jsonl.gz"
    with gzip.open(caminho, "wt", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in linhas)
    leitura = LeituraReviews(caminho, excluir=frozenset({"u6"}))
    chaves = [k for k, _ in leitura]
    assert [k.split("|")[0] for k in chaves] == ["u1", "u66"]
    c = leitura.contagens
    assert c["suprimidas"] == 3
    assert c["unicas"] == c["na_janela"] - c["linhas_repetidas"]           # identidade do verificar_fase9
    assert leitura.produtos == {"P1"}                                     # P9 só tinha reviews do titular


# ====================================================================== extração do ETL
def test_extracao_das_reviews_filtra_os_utilizadores_suprimidos():
    fim = date(2019, 3, 11)
    assert ext_rev._filtro(None, fim) == {"timestamp": {"$lt": ms(fim)}}
    assert ext_rev._filtro(None, fim, frozenset({"u6", "a"}))["user_id"] == {"$nin": ["a", "u6"]}


def test_extracao_dos_taloes_exclui_os_clientes_suprimidos(monkeypatch):
    pedidos = []
    monkeypatch.setattr(ext, "_copiar_para_dataframe", lambda o, sql, params, *a, **k: pedidos.append((sql, params)))
    ext.extrair_compras(None, date(2017, 4, 3), None)
    ext.extrair_compras(None, date(2017, 4, 3), None, frozenset({TITULAR}))
    (sem, p_sem), (com, p_com) = pedidos
    assert "excluir" not in sem and "excluir" not in p_sem
    assert "NOT (cliente_id = ANY(%(excluir)s))" in com and p_com["excluir"] == [TITULAR]


def test_marcos_dos_produtos_ignoram_as_compras_suprimidas(monkeypatch):
    pedidos = []

    def ler(origem, sql, params=None):
        pedidos.append((sql, params))
        return pd.DataFrame(columns=["produto_id", "primeira_reposicao", "primeira_compra"])
    monkeypatch.setattr(ext, "_ler", ler)
    ext.extrair_marcos_produto(None, date(2017, 4, 3))
    ext.extrair_marcos_produto(None, date(2017, 4, 3), frozenset({TITULAR}))
    (sem, p_sem), (com, p_com) = pedidos
    assert "excluir" not in sem and "excluir" not in p_sem
    assert "NOT (cliente_id = ANY(:excluir))" in com and p_com["excluir"] == [TITULAR]


def test_etl_passa_a_lista_aos_extratores_dos_taloes(monkeypatch):
    recebidos = []
    monkeypatch.setattr(ext, "extrair_compras", lambda o, ref, wm, excluir=frozenset(): recebidos.append(excluir))
    lista = supressao.ListaSupressao(clientes=frozenset({TITULAR}))
    main_etl._extrair_compras(None, date(2017, 4, 3), None, lista)
    assert recebidos == [frozenset({TITULAR})]
    assert supressao.da_config(object()).vazia                       # configuração sem lista = lista vazia


def test_lista_editada_a_mao_com_bom_e_lida_e_uma_linha_invalida_para_sem_mostrar_o_valor(tmp_path):
    caminho = tmp_path / "s.csv"
    caminho.write_text(f"tipo,identificador,registado_em\ncliente_id,{TITULAR},2026-12-15\n", encoding="utf-8-sig")
    assert supressao.ler(caminho).clientes == frozenset({TITULAR})          # com BOM, como o «CSV UTF-8» do Excel
    assert supressao.registar(caminho, "cliente_id", TITULAR) is False
    caminho.write_text("tipo,identificador,registado_em\ncliente_id,17O903,2026-12-15\n", encoding="utf-8")
    with pytest.raises(ValueError, match="linha 2") as erro:                 # o ETL para, e não ignora a lista
        supressao.ler(caminho)
    assert "17O903" not in str(erro.value)                                   # o ctl.erro guarda a mensagem
    caminho.write_text("tipo,identificador,registado_em\nuser_id\n", encoding="utf-8")
    with pytest.raises(ValueError, match="linha 2"):                         # linha sem o identificador
        supressao.ler(caminho)
