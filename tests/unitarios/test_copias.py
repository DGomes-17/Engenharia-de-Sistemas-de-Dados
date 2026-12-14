"""Cópias de segurança e teste de restauro (RM8, ADR-0024): regras puras, sem Docker nem bases.

Destino recusado dentro do repositório, de outro repositório Git ou do OneDrive; comandos montados para
`docker compose exec -T` (pg_dump -Fc por base, nunca pg_dumpall; mongodump --archive --gzip); instantâneos sempre
de fora; lista branca das bases temporárias que o `verificar` pode apagar; manifesto com SHA-256 (um ficheiro
alterado é recusado antes de qualquer restauro) e comparação das impressões.
"""
from __future__ import annotations

import json
import os
import subprocess

import pytest
from pymongo.errors import ServerSelectionTimeoutError
from sqlalchemy.exc import OperationalError

from src.config import RAIZ_PROJETO, carregar_config
from src.utils import copias
from src.utils.copias import Alvo, CopiaFalhou, CopiaRecusada

pytestmark = pytest.mark.unitario

ENV = {"ORIGEM_DB": "visuelle_origem", "ORIGEM_USER": "origem", "ORIGEM_PASSWORD": "x", "ORIGEM_HOST": "localhost",
       "ORIGEM_PORT": "15434", "DW_DB": "visuelle_dw", "DW_USER": "dw", "DW_PASSWORD": "y", "DW_HOST": "localhost",
       "DW_PORT": "15433", "DADOS_ORIGEM_DIR": "../visuelle2"}
DW = Alvo("postgresql", "postgres_dw", "visuelle_dw", "dw")
MONGO = Alvo("mongodb", "mongo_reviews", "reviews_amazon")


# ---------------------------------------------------------------------- destino
def test_destino_dentro_do_repositorio_e_recusado():
    for destino in (RAIZ_PROJETO, RAIZ_PROJETO / "copias", RAIZ_PROJETO / "data" / "copias"):
        with pytest.raises(CopiaRecusada, match="repositório"):
            copias.validar_destino(destino, ambiente={})
    if os.name == "nt":                       # no Windows os caminhos não distinguem maiúsculas
        with pytest.raises(CopiaRecusada, match="repositório"):
            copias.validar_destino(str(RAIZ_PROJETO).upper() + "\\copias", ambiente={})


def test_destino_dentro_de_outro_repositorio_git_e_recusado(tmp_path):
    (tmp_path / "repo" / ".git").mkdir(parents=True)
    (tmp_path / "worktree").mkdir()
    (tmp_path / "worktree" / ".git").write_text("gitdir: ../repo/.git/worktrees/x\n", encoding="utf-8")
    for destino in (tmp_path / "repo" / "sub", tmp_path / "worktree" / "copias"):
        with pytest.raises(CopiaRecusada, match="Git"):
            copias.validar_destino(destino, raiz=tmp_path / "outro", ambiente={})


def test_destino_no_onedrive_e_recusado(tmp_path):
    with pytest.raises(CopiaRecusada, match="OneDrive"):
        copias.validar_destino(tmp_path / "sinc" / "copias", raiz=tmp_path / "repo",
                               ambiente={"OneDriveCommercial": str(tmp_path / "sinc")})
    # pelo nome da pasta, mesmo sem a variável de ambiente (ex.: «OneDrive - UTAD»)
    with pytest.raises(CopiaRecusada, match="OneDrive"):
        copias.validar_destino(tmp_path / "OneDrive - UTAD" / "copias", raiz=tmp_path / "repo", ambiente={})


def test_destino_obrigatorio_e_destino_valido(tmp_path):
    with pytest.raises(SystemExit) as saida:
        copias.main(["guardar"])
    assert saida.value.code == 2
    for vazio in (None, "", "   "):
        with pytest.raises(CopiaRecusada, match="obrigatório"):
            copias.validar_destino(vazio, ambiente={})
    ficheiro = tmp_path / "um_ficheiro"
    ficheiro.write_text("x", encoding="utf-8")
    with pytest.raises(CopiaRecusada, match="não é uma pasta"):
        copias.validar_destino(ficheiro, raiz=tmp_path / "repo", ambiente={})
    assert copias.validar_destino(tmp_path / "copias", raiz=tmp_path / "repo", ambiente={}) == \
        (tmp_path / "copias").resolve()


# ---------------------------------------------------------------------- alvos e comandos
def test_alvos_por_omissao_sao_as_quatro_bases_e_nunca_os_instantaneos():
    alvos = copias.alvos_por_omissao(carregar_config(env=ENV), "metabase_app", "reviews_amazon")
    assert [(a.motor, a.servico, a.base, a.utilizador) for a in alvos] == [
        ("postgresql", "postgres_origem", "visuelle_origem", "origem"),
        ("postgresql", "postgres_dw", "visuelle_dw", "dw"),
        ("postgresql", "postgres_dw", "metabase_app", "dw"),
        ("mongodb", "mongo_reviews", "reviews_amazon", ""),
    ]
    assert not {a.base for a in alvos} & set(copias.INSTANTANEOS)
    assert set(copias.INSTANTANEOS) == {"visuelle_dw_antes", "visuelle_dw_demo", "visuelle_dw_demo_inst"}
    assert len({a.ficheiro for a in alvos}) == 4
    origem = copias._servidor(carregar_config(env=ENV), "postgres_origem", "postgres")
    assert (origem.porta, origem.utilizador, origem.nome) == (15434, "origem", "postgres")


def test_comandos_de_copia_usam_o_contentor_e_uma_base_de_cada_vez():
    compose = copias.comando_compose()
    assert compose[:2] == ["docker", "compose"] and str(RAIZ_PROJETO / "docker" / "docker-compose.yml") in compose
    pg = copias.comando_pg_dump(DW, "00000003-0000001B-1", compose)
    assert pg[:len(compose)] == compose
    assert pg[len(compose):] == ["exec", "-T", "postgres_dw", "pg_dump", "-U", "dw", "-d", "visuelle_dw", "-Fc",
                                 "--snapshot=00000003-0000001B-1"]
    mongo = copias.comando_mongodump(MONGO, compose)
    assert mongo[len(compose):len(compose) + 3] == ["exec", "-T", "mongo_reviews"]
    texto = " ".join(mongo)
    assert all(p in texto for p in ("mongodump", "--archive", "--gzip", "--db")) and mongo[-1] == "reviews_amazon"
    # a palavra-passe fica no ambiente do contentor, não na linha de comandos do anfitrião
    assert "MONGO_INITDB_ROOT_PASSWORD" in texto and "reviews_admin" not in texto
    assert not any("pg_dumpall" in parte for parte in pg + mongo)


def test_comandos_de_restauro_vao_para_a_base_temporaria():
    compose = copias.comando_compose()
    pg = copias.comando_pg_restore(DW, "visuelle_dw_teste_copias_ab12cd34", compose)
    assert pg[len(compose):] == ["exec", "-T", "postgres_dw", "pg_restore", "-U", "dw",
                                 "-d", "visuelle_dw_teste_copias_ab12cd34", "--no-owner", "--no-privileges",
                                 "--exit-on-error"]
    mongo = copias.comando_mongorestore(MONGO, "reviews_teste_copias_ab12cd34", compose)
    assert "mongorestore" in " ".join(mongo) and "--stopOnError" in " ".join(mongo)
    assert mongo[-2:] == ["reviews_amazon", "reviews_teste_copias_ab12cd34"]
    with pytest.raises(CopiaRecusada):
        copias.comando_pg_restore(DW, "visuelle_dw", compose)
    with pytest.raises(CopiaRecusada):
        copias.comando_mongorestore(MONGO, "reviews_amazon", compose)


def test_lista_branca_das_bases_temporarias():
    assert copias.nome_temporario(DW).startswith("visuelle_dw_teste_copias_")
    assert copias.nome_temporario(Alvo("postgresql", "postgres_origem", "visuelle_origem", "origem")) \
        .startswith("visuelle_origem_teste_copias_")
    assert copias.nome_temporario(MONGO).startswith("reviews_teste_copias_")
    assert copias.nome_temporario(DW) != copias.nome_temporario(DW)
    for nome in (copias.nome_temporario(DW), "visuelle_origem_teste_copias_x1", "reviews_teste_copias_fonte_9f"):
        assert copias.validar_temporaria(nome) == nome
    for nome in ("visuelle_dw", "visuelle_origem", "metabase_app", "reviews_amazon", "visuelle_dw_demo",
                 "visuelle_dw_demo_inst", "visuelle_dw_antes", "visuelle_dw_teste_f9_x", "visuelle_dw_teste_copias_",
                 'visuelle_dw_teste_copias_x"; DROP DATABASE visuelle_dw; --', "Visuelle_dw_teste_copias_x",
                 "reviews_teste_x", "postgres", "template1"):
        with pytest.raises(CopiaRecusada):
            copias.validar_temporaria(nome)


# ---------------------------------------------------------------------- manifesto
def _copia_falsa(pasta, conteudo=b"PGDMP dados sinteticos"):
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / DW.ficheiro).write_bytes(conteudo)
    entrada = {"motor": DW.motor, "servico": DW.servico, "base": DW.base, "ficheiro": DW.ficheiro,
               **copias.descrever_ficheiro(pasta / DW.ficheiro), "impressao": {"dw.t": {"linhas": 2, "hash": "7"}}}
    copias.escrever_manifesto(pasta, {"formato": copias.FORMATO, "criado_em": "2026-12-14T10:00:00Z",
                                      "copias": [entrada]})
    return entrada


def test_manifesto_ida_e_volta_e_ficheiro_alterado_recusado(tmp_path, monkeypatch):
    entrada = _copia_falsa(tmp_path)
    assert entrada["bytes"] == len(b"PGDMP dados sinteticos") and len(entrada["sha256"]) == 64
    manifesto = copias.ler_manifesto(tmp_path)
    assert manifesto["copias"][0]["sha256"] == entrada["sha256"]
    assert copias.conferir_ficheiros(tmp_path, manifesto) == []

    conteudo = bytearray((tmp_path / DW.ficheiro).read_bytes())
    conteudo[-1] ^= 0x01                      # o mesmo tamanho, outro conteúdo
    (tmp_path / DW.ficheiro).write_bytes(bytes(conteudo))
    problemas = copias.conferir_ficheiros(tmp_path, manifesto)
    assert len(problemas) == 1 and "SHA-256" in problemas[0]

    def nao_restaurar(*args, **kwargs):
        raise AssertionError("o verificar não pode restaurar uma cópia que não confere com o manifesto")
    monkeypatch.setattr(copias, "_verificar_entrada", nao_restaurar)
    with pytest.raises(CopiaRecusada, match="SHA-256"):
        copias.verificar(tmp_path, executar=nao_restaurar)

    (tmp_path / DW.ficheiro).unlink()
    assert "em falta" in copias.conferir_ficheiros(tmp_path, manifesto)[0]


def test_manifesto_em_falta_de_outro_formato_ou_com_caminhos_recusado(tmp_path):
    with pytest.raises(CopiaRecusada, match="manifesto"):
        copias.ler_manifesto(tmp_path)
    _copia_falsa(tmp_path)
    caminho = tmp_path / copias.MANIFESTO
    original = json.loads(caminho.read_text(encoding="utf-8"))
    alteracoes = ({"formato": 99}, {"copias": []},
                  {"copias": [{**original["copias"][0], "ficheiro": "../fora.dump"}]},
                  {"copias": [{**original["copias"][0], "servico": "outro_servico"}]},
                  {"copias": [{**original["copias"][0], "sha256": "abc"}]})
    for alteracao in alteracoes:
        caminho.write_text(json.dumps({**original, **alteracao}), encoding="utf-8")
        with pytest.raises(CopiaRecusada):
            copias.ler_manifesto(tmp_path)


def test_comparar_impressoes():
    esperado = {"dw.a": {"linhas": 3, "hash": "10"}, "dw.b": {"linhas": 0, "hash": "0"}}
    assert copias.comparar(esperado, json.loads(json.dumps(esperado))) == []
    obtido = {"dw.a": {"linhas": 3, "hash": "11"}, "dw.c": {"linhas": 1, "hash": "5"}}
    diferencas = copias.comparar(esperado, obtido)
    assert len(diferencas) == 3
    assert any(d.startswith("dw.a:") for d in diferencas) and any(d.startswith("dw.b:") for d in diferencas)
    assert any(d.startswith("dw.c:") for d in diferencas)


# ---------------------------------------------------------------------- guardar
def test_guardar_recusa_antes_de_tocar_nas_bases(tmp_path):
    def nada(*args, **kwargs):
        raise AssertionError("não devia correr nenhum comando")
    with pytest.raises(CopiaRecusada, match="repositório"):
        copias.guardar(RAIZ_PROJETO / "copias", alvos=[DW], executar=nada, ambiente={})
    assert not (RAIZ_PROJETO / "copias").exists()
    for base in copias.INSTANTANEOS:
        with pytest.raises(CopiaRecusada, match="instantâneo"):
            copias.guardar(tmp_path, alvos=[Alvo("postgresql", "postgres_dw", base, "dw")], executar=nada,
                           raiz=tmp_path / "repo", ambiente={})
    assert list(tmp_path.iterdir()) == []


def test_guardar_apaga_a_copia_incompleta_se_um_comando_falhar(tmp_path):
    def falha(cmd, **kwargs):
        if kwargs.get("stdout") not in (None, subprocess.PIPE):
            kwargs["stdout"].write(b"meio dump")
        return subprocess.CompletedProcess(cmd, 1, stdout=b"", stderr=b"erro simulado")
    with pytest.raises(CopiaFalhou, match="erro simulado"):
        copias.guardar(tmp_path, alvos=[MONGO], executar=falha, raiz=tmp_path / "repo", ambiente={})
    assert list(tmp_path.iterdir()) == []


def test_imagens_dos_servicos_a_partir_do_docker_compose():
    ps = ('{"Name":"visuelle-postgres_dw-1","Service":"postgres_dw","Image":"postgres:16"}\n'
          '{"Name":"visuelle-mongo_reviews-1","Service":"mongo_reviews","Image":"mongo:8.0.34"}\n')
    images = json.dumps([{"ContainerName": "visuelle-postgres_dw-1", "ID": "sha256:f9a7", "Repository": "postgres",
                          "Tag": "16"}])
    assert copias.ler_imagens(ps, images) == {
        "postgres_dw": {"imagem": "postgres:16", "imagem_id": "sha256:f9a7"},
        "mongo_reviews": {"imagem": "mongo:8.0.34", "imagem_id": None},
    }
    assert copias.ler_imagens("", "") == {}


# ---------------------------------------------------------------------- limpeza e códigos de saída
def test_guardar_recusa_lista_vazia_e_nao_apaga_uma_copia_com_o_mesmo_nome(tmp_path, monkeypatch):
    def nada(*args, **kwargs):
        raise AssertionError("não devia correr nenhum comando")
    with pytest.raises(CopiaRecusada, match="nenhuma base"):
        copias.guardar(tmp_path, alvos=[], executar=nada, raiz=tmp_path / "repo", ambiente={})
    assert list(tmp_path.iterdir()) == []
    # duas cópias no mesmo segundo dão o mesmo nome: a segunda é recusada e a primeira fica intacta
    monkeypatch.setattr(copias, "_agora", lambda: "2026-12-14T10:15:00Z")
    anterior = tmp_path / "zaza_copia_20261214T101500Z"
    anterior.mkdir()
    (anterior / copias.MANIFESTO).write_text("{}", encoding="utf-8")
    with pytest.raises(CopiaRecusada, match="já existe"):
        copias.guardar(tmp_path, alvos=[MONGO], executar=nada, raiz=tmp_path / "repo", ambiente={})
    assert (anterior / copias.MANIFESTO).read_text(encoding="utf-8") == "{}"


def _falha_no_restauro(cmd, **kwargs):
    return subprocess.CompletedProcess(cmd, 1, stdout=b"", stderr=b"restauro: erro simulado")


def test_verificar_apaga_a_base_temporaria_postgresql_mesmo_se_o_restauro_falhar(tmp_path, monkeypatch):
    _copia_falsa(tmp_path)
    criadas, apagadas = [], []
    monkeypatch.setattr(copias, "_criar_pg", lambda servidor, nome: criadas.append(nome))
    monkeypatch.setattr(copias, "_apagar_pg", lambda servidor, nome: apagadas.append(nome))
    with pytest.raises(CopiaFalhou, match="erro simulado"):
        copias.verificar(tmp_path, cfg=carregar_config(env=ENV), executar=_falha_no_restauro)
    assert len(criadas) == 1 and apagadas == criadas
    assert criadas[0].startswith("visuelle_dw_teste_copias_")


def test_verificar_apaga_a_base_temporaria_mongodb_mesmo_se_o_restauro_falhar(tmp_path, monkeypatch):
    (tmp_path / MONGO.ficheiro).write_bytes(b"arquivo sintetico")
    entrada = {"motor": MONGO.motor, "servico": MONGO.servico, "base": MONGO.base, "ficheiro": MONGO.ficheiro,
               **copias.descrever_ficheiro(tmp_path / MONGO.ficheiro),
               "impressao": {"reviews": {"documentos": 1, "md5": "a"}}}
    copias.escrever_manifesto(tmp_path, {"formato": copias.FORMATO, "copias": [entrada]})
    apagadas = []

    class ClienteFalso:
        def __enter__(self):
            return self

        def __exit__(self, *excecao):
            return False

        def drop_database(self, nome):
            apagadas.append(nome)

        def __getitem__(self, nome):
            raise AssertionError("não devia ler a base depois de um restauro falhado")

    monkeypatch.setattr(copias, "_cliente_mongo", ClienteFalso)
    with pytest.raises(CopiaFalhou, match="erro simulado"):
        copias.verificar(tmp_path, executar=_falha_no_restauro)
    assert len(apagadas) == 1 and apagadas[0].startswith("reviews_teste_copias_")


@pytest.mark.parametrize("erro", [OperationalError("SELECT 1", {}, Exception("ligação recusada")),
                                  ServerSelectionTimeoutError("localhost:27018: ligação recusada"),
                                  FileNotFoundError(2, "docker não encontrado")],
                         ids=["postgresql", "mongodb", "docker"])
def test_main_sai_com_2_se_uma_base_ou_o_docker_falharem(tmp_path, monkeypatch, capsys, erro):
    # O código 1 quer dizer «o restauro difere do manifesto»: uma ligação falhada não pode sair com ele.
    def falhar(*args, **kwargs):
        raise erro
    monkeypatch.setattr(copias, "verificar", falhar)
    assert copias.main(["verificar", "--origem", str(tmp_path)]) == 2
    assert "ERRO" in capsys.readouterr().err


def test_main_sai_com_0_se_tudo_conferir_e_com_1_se_houver_diferencas(tmp_path, monkeypatch):
    resultado = {"base": "visuelle_dw", "servico": "postgres_dw", "temporaria": "x", "segundos": 0, "objetos": 1}
    monkeypatch.setattr(copias, "verificar", lambda *args, **kwargs: [{**resultado, "diferencas": []}])
    assert copias.main(["verificar", "--origem", str(tmp_path)]) == 0
    monkeypatch.setattr(copias, "verificar", lambda *args, **kwargs: [{**resultado, "diferencas": ["dw.t: ..."]}])
    assert copias.main(["verificar", "--origem", str(tmp_path)]) == 1
