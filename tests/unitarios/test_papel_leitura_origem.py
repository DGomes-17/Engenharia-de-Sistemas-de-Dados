"""E51: papel só de leitura na origem relacional (ORIGEM_LEITURA_*), sem bases de dados.

O ETL passa a ler a origem com um papel que só tem SELECT; sem as variáveis, lê com o utilizador da origem e avisa
(recurso que mantém o que já foi verificado). Os verificadores continuam com o dono.
"""
from __future__ import annotations

import dataclasses
from datetime import date
from types import SimpleNamespace

import pytest
from dotenv import dotenv_values

from src import config, main_etl
from src.bootstrap import configurar_leitura_origem as papel
from src.bootstrap import importar_origem
from src.config import RAIZ_PROJETO, ConfigError, base_leitura_origem, carregar_config

pytestmark = pytest.mark.unitario

BASE = {
    "ORIGEM_DB": "visuelle_origem", "ORIGEM_USER": "origem", "ORIGEM_PASSWORD": "origem",
    "ORIGEM_HOST": "localhost", "ORIGEM_PORT": "5434",
    "DW_DB": "visuelle_dw", "DW_USER": "dw", "DW_PASSWORD": "dw",
    "DW_HOST": "localhost", "DW_PORT": "5433",
    "DADOS_ORIGEM_DIR": "../visuelle2",
}
LEITURA = {"ORIGEM_LEITURA_USER": "etl_leitura", "ORIGEM_LEITURA_PASSWORD": "segredo"}


def test_variaveis_de_leitura_sao_opcionais_e_validadas():
    assert carregar_config(BASE).origem_leitura is None
    assert carregar_config({**BASE, "ORIGEM_LEITURA_USER": " "}).origem_leitura is None
    assert carregar_config({**BASE, **LEITURA}).origem_leitura == ("etl_leitura", "segredo")
    with pytest.raises(ConfigError, match="ORIGEM_LEITURA_PASSWORD"):
        carregar_config({**BASE, "ORIGEM_LEITURA_USER": "etl_leitura"})
    with pytest.raises(ConfigError, match="diferente de ORIGEM_USER"):
        carregar_config({**BASE, **LEITURA, "ORIGEM_LEITURA_USER": "origem"})


def test_etl_le_com_o_papel_e_segue_a_base_da_configuracao():
    cfg = carregar_config({**BASE, **LEITURA})
    leitura = base_leitura_origem(cfg)
    assert (leitura.utilizador, leitura.palavra_passe) == ("etl_leitura", "segredo")
    assert (leitura.nome, leitura.host, leitura.porta) == (cfg.origem.nome, cfg.origem.host, cfg.origem.porta)
    temporaria = dataclasses.replace(cfg, origem=dataclasses.replace(cfg.origem, nome="visuelle_origem_teste_x"))
    assert base_leitura_origem(temporaria).nome == "visuelle_origem_teste_x"     # nunca a base principal por engano


def test_sem_papel_le_com_o_utilizador_da_origem_e_avisa_uma_vez(monkeypatch, capsys):
    monkeypatch.setattr(config, "_AVISADAS", set())
    cfg = carregar_config(BASE)
    assert base_leitura_origem(cfg) is cfg.origem
    assert base_leitura_origem(cfg) is cfg.origem
    erro = capsys.readouterr().err
    assert erro.count("AVISO (origem)") == 1 and "ORIGEM_LEITURA_USER" in erro


def test_env_example_declara_o_papel_de_leitura():
    exemplo = dotenv_values(RAIZ_PROJETO / ".env.example")
    assert exemplo["ORIGEM_LEITURA_USER"] == "etl_leitura" and exemplo["ORIGEM_LEITURA_PASSWORD"]
    assert exemplo["ORIGEM_LEITURA_USER"] != exemplo["ORIGEM_USER"]


@pytest.mark.parametrize("nome, superutilizador, recusa", [
    ("origem", None, "dono"),                  # o dono da origem não pode perder os privilégios
    ("postgres", True, "superutilizador"),     # um papel existente com privilégios não é rebaixado
    ("etl_leitura", False, None),              # já existe: atualiza
    ("etl_leitura", None, None),               # não existe: cria
])
def test_motivos_para_recusar_o_papel(nome, superutilizador, recusa):
    motivo = papel.motivo_recusa(nome, "origem", superutilizador)
    assert (motivo is None) if recusa is None else (recusa in motivo)


class _Engine:
    def dispose(self):
        pass


def _espiar_motores(monkeypatch):
    usadas = []

    def criar(base, **_):
        usadas.append(base)
        return _Engine()
    monkeypatch.setattr(main_etl, "criar_engine", criar)
    monkeypatch.setattr(main_etl, "base_leitura_origem", lambda cfg: "PAPEL_DE_LEITURA")
    return usadas


def test_extracoes_do_etl_usam_o_papel_de_leitura(monkeypatch):
    usadas = _espiar_motores(monkeypatch)
    cfg = SimpleNamespace(origem="DONO", dw="DW")

    def recusar(*_a, **_k):
        raise main_etl.CargaRecusada("paragem do teste")
    monkeypatch.setattr(main_etl, "verificar_referencia_dimensoes", recusar)
    with pytest.raises(main_etl.CargaRecusada):
        main_etl.etapa_dimensoes(date(2020, 2, 24), cfg)
    monkeypatch.setattr(main_etl.controlo, "iniciar_execucao", recusar)
    with pytest.raises(main_etl.CargaRecusada):
        main_etl.carregar_fonte(main_etl.FONTES_INTERNAS[0], "inicial", date(2020, 2, 24), cfg)
    assert usadas == ["PAPEL_DE_LEITURA", "DW", "PAPEL_DE_LEITURA", "DW"] and "DONO" not in usadas


def test_importar_origem_volta_a_dar_os_grant_no_fim(monkeypatch, capsys):
    chamadas = []
    monkeypatch.setattr(papel, "configurar", lambda base, u, p: chamadas.append((base.nome, u, p))
                        or {"papel": "atualizado", "tabelas": "9"})
    importar_origem.configurar_papel_leitura(carregar_config({**BASE, **LEITURA}))
    assert chamadas == [("visuelle_origem", "etl_leitura", "segredo")]
    assert importar_origem.configurar_papel_leitura(carregar_config(BASE)) is None and len(chamadas) == 1
    assert "ORIGEM_LEITURA_USER" in capsys.readouterr().out
