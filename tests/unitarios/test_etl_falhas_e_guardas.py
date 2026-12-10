"""Correções do ETL da auditoria final, sem bases de dados: execução interrompida marcada como falha (ETL-05),
leituras da origem só de leitura (ETL-03), data de referência das dimensões (ETL-07), scripts SQL alterados
depois de aplicados (ETL-09)."""
from __future__ import annotations

import hashlib
from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

from src import main_etl
from src.bootstrap import criar_dw
from src.etl.extratores import extract_origem as ext
from src.utils import controlo

pytestmark = pytest.mark.unitario


# ====================================================================== ETL-05
@pytest.fixture()
def registo(monkeypatch):
    chamadas = []
    monkeypatch.setattr(controlo, "registar_erro", lambda e, i, etapa, erro: chamadas.append(("erro", i, etapa, erro)))
    monkeypatch.setattr(controlo, "terminar_execucao",
                        lambda e, i, estado, **k: chamadas.append(("fim", i, estado, k.get("mensagem"))))
    return chamadas


def test_interrupcao_marca_a_execucao_como_falha(registo):
    erro = KeyboardInterrupt()
    controlo.registar_falha(object(), 5, "dimensoes", erro)
    assert registo == [("erro", 5, "dimensoes", erro), ("fim", 5, "falha", "interrompida (KeyboardInterrupt)")]


def test_erro_comum_guarda_a_mensagem(registo):
    controlo.registar_falha(object(), 6, "factos", ValueError("x" * 600))
    assert registo[-1] == ("fim", 6, "falha", "x" * 500)


def test_falha_do_registo_nao_esconde_o_erro_original(monkeypatch, capsys):
    def falha(*_):
        raise ConnectionError("DW indisponível")
    monkeypatch.setattr(controlo, "registar_erro", falha)
    controlo.registar_falha(object(), 7, "dimensoes", RuntimeError("original"))      # não lança
    assert "execução 7" in capsys.readouterr().err


class _Engine:
    def __init__(self):
        self.libertado = False

    def dispose(self):
        self.libertado = True


def test_etapa_interrompida_regista_falha_e_volta_a_lancar(monkeypatch):
    engines, chamadas = [], []
    monkeypatch.setattr(main_etl, "criar_engine", lambda _: engines.append(_Engine()) or engines[-1])
    monkeypatch.setattr(main_etl, "verificar_referencia_dimensoes", lambda *a, **k: None)
    monkeypatch.setattr(controlo, "iniciar_execucao", lambda *a, **k: 11)
    monkeypatch.setattr(controlo, "registar_falha", lambda e, i, etapa, erro: chamadas.append((i, etapa, type(erro))))
    monkeypatch.setattr(controlo, "terminar_execucao", lambda *a, **k: chamadas.append("sucesso"))

    def interromper(_):
        raise KeyboardInterrupt
    monkeypatch.setattr(ext, "extrair_produtos", interromper)
    with pytest.raises(KeyboardInterrupt):
        main_etl.etapa_dimensoes(date(2020, 2, 24), SimpleNamespace(origem=None, dw=None))
    assert chamadas == [(11, "dimensoes", KeyboardInterrupt)]           # nunca «sucesso»
    assert all(e.libertado for e in engines) and len(engines) == 2


# ====================================================================== ETL-07
@pytest.mark.parametrize("ultima, ref, avanco, aceite", [
    (None, date(2019, 5, 6), False, True),                      # sem factos: qualquer data
    (date(2020, 2, 24), date(2020, 2, 24), False, True),        # a mesma data dos factos
    (date(2020, 2, 24), date(2019, 5, 6), False, False),        # anterior: recusada
    (date(2020, 2, 24), date(2019, 5, 6), True, False),         # anterior, mesmo dentro dos factos
    (date(2019, 5, 6), date(2019, 5, 13), False, False),        # posterior, sozinha: recusada
    (date(2019, 5, 6), date(2019, 5, 13), True, True),          # posterior, com os factos a seguir (micro-lotes)
])
def test_referencia_das_dimensoes(ultima, ref, avanco, aceite):
    assert main_etl.referencia_aceite(ultima, ref, avanco) is aceite


# ====================================================================== ETL-03
class _Ligacao:
    def __init__(self, registo):
        self.registo = registo

    def exec_driver_sql(self, sql):
        self.registo.append(sql)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class _Origem:
    def __init__(self):
        self.registo = []

    def connect(self):
        return _Ligacao(self.registo)


@pytest.mark.parametrize("extrair, colunas", [
    (ext.extrair_produtos, ["produto_id"]),
    (ext.extrair_lojas, ["loja_id"]),
    (lambda o: ext.extrair_marcos_produto(o, date(2019, 1, 7)), ["produto_id", "primeira_reposicao", "primeira_compra"]),
])
def test_extracoes_das_dimensoes_so_de_leitura(monkeypatch, extrair, colunas):
    origem = _Origem()

    def ler(sql, ligacao, params=None):
        ligacao.registo.append("SELECT")
        return pd.DataFrame(columns=colunas)
    monkeypatch.setattr(ext.pd, "read_sql", ler)
    extrair(origem)
    assert origem.registo == ["SET TRANSACTION READ ONLY", "SELECT"]


# ====================================================================== ETL-09
def test_scripts_alterados_ignora_os_fins_de_linha(tmp_path):
    lf = b"CREATE TABLE a (x int);\nCOMMENT ON TABLE a IS 'a';\n"
    (tmp_path / "01.sql").write_bytes(lf.replace(b"\n", b"\r\n"))              # checkout em Windows
    (tmp_path / "02.sql").write_bytes(lf)
    sha_lf = hashlib.sha256(lf).hexdigest()
    registados = {"01.sql": sha_lf, "02.sql": hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}
    assert criar_dw.scripts_alterados(registados, tmp_path, ("01.sql", "02.sql", "03.sql")) == []
    (tmp_path / "02.sql").write_bytes(lf + b"ALTER TABLE a ADD COLUMN y int;\n")
    assert criar_dw.scripts_alterados(registados, tmp_path, ("01.sql", "02.sql")) == ["02.sql"]


def test_scripts_do_repositorio_iguais_aos_registados_por_eles_proprios():
    assert criar_dw.scripts_alterados({n: criar_dw.sha256_sql(n) for n in criar_dw.FICHEIROS_SQL}) == []


def test_aceitar_alterados_so_com_atualizar():
    with pytest.raises(SystemExit):
        criar_dw.main(["--aceitar-alterados"])
