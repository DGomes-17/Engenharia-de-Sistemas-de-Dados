"""RO7 (ADR-0025): o comando que mostra ou regista a tarefa semanal dos micro-lotes e o aviso de falhas.

Funções puras e main() com o subprocess e a leitura do DW substituídos: nenhum teste regista uma tarefa no
Agendador do Windows nem mexe no crontab, e nenhum precisa de bases de dados.
"""
from __future__ import annotations

import base64
import subprocess

import pytest
from sqlalchemy.exc import OperationalError

from src import agendamento as ag
from src.config import RAIZ_PROJETO
from src.main_microlotes import BASE_DEMO

pytestmark = pytest.mark.unitario
RAIZ_WINDOWS = r"C:\Users\zaza\OneDrive - UTAD\1ºANO\O'Neil\Engenharia-de-Sistemas-de-Dados"
RAIZ_LINUX = "/home/zaza/1ºANO 100%/Engenharia de Sistemas"


def _proibido(*_a, **_k):
    raise AssertionError("o subprocess não devia ser chamado")


# ====================================================================== comandos (funções puras)
def test_comando_windows_semanal_com_pasta_de_trabalho_e_aspas():
    cmd = ag.comando_windows(RAIZ_WINDOWS, BASE_DEMO)
    raiz = RAIZ_WINDOWS.replace("'", "''")                                   # aspas simples do PowerShell
    assert cmd.startswith(f"Register-ScheduledTask -TaskName '{ag.NOME_TAREFA}'")
    assert "New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At '06:00'" in cmd
    assert f"-Execute '{raiz}\\.venv\\Scripts\\python.exe'" in cmd
    assert f"-Argument '-m src.main_microlotes --semanas 1 --base {BASE_DEMO}'" in cmd
    assert f"-WorkingDirectory '{raiz}'" in cmd                              # o «-m src» precisa da raiz


def test_linha_cron_semanal_com_aspas_percentagem_escapada_e_marca():
    linha = ag.linha_cron(RAIZ_LINUX, BASE_DEMO)
    assert linha.startswith("0 6 * * 1 cd ")
    assert linha.endswith(f"# {ag.NOME_TAREFA}")
    assert f"-m src.main_microlotes --semanas 1 --base {BASE_DEMO} >> zaza_microlotes.log 2>&1" in linha
    assert "'/home/zaza/1ºANO 100\\%/Engenharia de Sistemas'" in linha       # espaços entre aspas
    assert all(linha[i - 1] == "\\" for i, x in enumerate(linha) if x == "%")  # no cron, % sem \ é fim de linha
    assert "/.venv/bin/python" in linha


def test_crontab_substitui_a_linha_da_tarefa_sem_tocar_nas_outras():
    atual = f"MAILTO=eng@zaza.local\n0 1 * * * outro comando\n0 6 * * 1 velho # {ag.NOME_TAREFA}\n"
    nova = ag.linha_cron(RAIZ_LINUX, BASE_DEMO)
    uma_vez = ag.crontab_com_linha(atual, nova)
    assert uma_vez.splitlines() == ["MAILTO=eng@zaza.local", "0 1 * * * outro comando", nova]
    assert ag.crontab_com_linha(uma_vez, nova) == uma_vez                    # idempotente
    assert ag.crontab_com_linha(uma_vez, None).splitlines() == ["MAILTO=eng@zaza.local", "0 1 * * * outro comando"]
    assert ag.crontab_com_linha("", None) == ""


def test_codigo_da_verificacao():
    assert ag.codigo_verificacao([]) == 0
    assert ag.codigo_verificacao([{"processo": "etl", "etapa": "dimensoes"}]) == ag.CODIGO_A_REVER == 3


# ====================================================================== main(): imprimir, registar e remover
def test_por_omissao_so_imprime(monkeypatch, capsys):
    monkeypatch.setattr(subprocess, "run", _proibido)
    assert ag.main(["--plataforma", "windows"]) == 0
    saida = capsys.readouterr().out
    assert "Register-ScheduledTask" in saida and "não foi registada" in saida
    assert ag.main(["--imprimir", "--plataforma", "linux"]) == 0
    assert ag.linha_cron(RAIZ_PROJETO, BASE_DEMO) in capsys.readouterr().out


def test_base_principal_recusada(monkeypatch, capsys):
    monkeypatch.setattr(subprocess, "run", _proibido)
    assert ag.main(["--base", "visuelle_dw"]) == 2
    assert "demonstração" in capsys.readouterr().out


def test_registar_no_windows_usa_powershell_codificado(monkeypatch):
    chamadas = []
    monkeypatch.setattr(ag, "plataforma_atual", lambda: "windows")
    monkeypatch.setattr(subprocess, "run", lambda args, **k: chamadas.append(args) or subprocess.CompletedProcess(args, 0))
    assert ag.main(["--registar"]) == 0
    (args,) = chamadas
    assert args[0] == "powershell.exe" and "-NonInteractive" in args and args[-2] == "-EncodedCommand"
    assert base64.b64decode(args[-1]).decode("utf-16-le") == ag.comando_windows(RAIZ_PROJETO, BASE_DEMO)


def test_registar_no_linux_acrescenta_ao_crontab(monkeypatch):
    escrito = {}

    def correr(args, **k):
        if args == ["crontab", "-l"]:
            return subprocess.CompletedProcess(args, 0, stdout="0 1 * * * outro\n", stderr="")
        escrito["texto"] = k["input"]
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")
    monkeypatch.setattr(ag, "plataforma_atual", lambda: "linux")
    monkeypatch.setattr(subprocess, "run", correr)
    assert ag.main(["--registar"]) == 0
    assert escrito["texto"].splitlines() == ["0 1 * * * outro", ag.linha_cron(RAIZ_PROJETO, BASE_DEMO)]


def test_registar_no_linux_sem_crontab_anterior(monkeypatch):
    escrito = {}

    def correr(args, **k):
        if args == ["crontab", "-l"]:
            return subprocess.CompletedProcess(args, 1, stdout="", stderr="no crontab for zaza\n")
        escrito["texto"] = k["input"]
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")
    monkeypatch.setattr(ag, "plataforma_atual", lambda: "linux")
    monkeypatch.setattr(subprocess, "run", correr)
    assert ag.main(["--registar"]) == 0
    assert escrito["texto"].splitlines() == [ag.linha_cron(RAIZ_PROJETO, BASE_DEMO)]


def test_registar_para_outra_plataforma_recusa(monkeypatch):
    monkeypatch.setattr(ag, "plataforma_atual", lambda: "windows")
    monkeypatch.setattr(subprocess, "run", _proibido)
    assert ag.main(["--registar", "--plataforma", "linux"]) == 2


def test_remover_no_windows_e_no_linux(monkeypatch):
    chamadas = []
    monkeypatch.setattr(ag, "plataforma_atual", lambda: "windows")
    monkeypatch.setattr(subprocess, "run", lambda args, **k: chamadas.append(args) or subprocess.CompletedProcess(args, 0))
    assert ag.main(["--remover"]) == 0
    assert base64.b64decode(chamadas[0][-1]).decode("utf-16-le") == ag.comando_remover_windows()
    assert ag.NOME_TAREFA in ag.comando_remover_windows() and "-Confirm:$false" in ag.comando_remover_windows()

    escrito = {}

    def correr(args, **k):
        if args == ["crontab", "-l"]:
            return subprocess.CompletedProcess(args, 0, stdout=f"0 1 * * * outro\n0 6 * * 1 x # {ag.NOME_TAREFA}\n")
        escrito["texto"] = k["input"]
        return subprocess.CompletedProcess(args, 0)
    monkeypatch.setattr(ag, "plataforma_atual", lambda: "linux")
    monkeypatch.setattr(subprocess, "run", correr)
    assert ag.main(["--remover"]) == 0
    assert escrito["texto"] == "0 1 * * * outro\n"


# ====================================================================== main(): verificar (aviso de falhas)
def test_verificar_sai_com_codigo_3_quando_ha_execucoes_a_rever(monkeypatch, capsys):
    linhas = [{"execucao_id": 7, "processo": "analise", "etapa": "previsao", "situacao": "falha",
               "inicio": "2026-12-14 06:00", "horas": 0.1, "tipo_erro": "ValueError"}]
    monkeypatch.setattr(ag, "ler_execucoes_a_rever", lambda base: linhas)
    assert ag.main(["--verificar"]) == 3
    saida = capsys.readouterr().out
    assert "analise.previsao" in saida and "ValueError" in saida
    monkeypatch.setattr(ag, "ler_execucoes_a_rever", lambda base: [])
    assert ag.main(["--verificar", "--base", "visuelle_dw"]) == 0             # ler o DW principal é permitido


def test_verificar_com_o_dw_parado_sai_com_codigo_1(monkeypatch, capsys):
    def parado(base):
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))
    monkeypatch.setattr(ag, "ler_execucoes_a_rever", parado)
    assert ag.main(["--verificar"]) == 1
    assert "fora da base" in capsys.readouterr().out
