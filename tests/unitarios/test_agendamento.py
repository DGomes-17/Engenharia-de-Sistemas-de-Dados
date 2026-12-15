"""RO7 (ADR-0025): o comando que mostra ou regista a tarefa semanal dos micro-lotes e o aviso de falhas.

Funções puras e main() com o subprocess e a leitura do DW substituídos: nenhum teste regista uma tarefa no
Agendador do Windows nem mexe no crontab, e nenhum precisa de bases de dados.
"""
from __future__ import annotations

import base64
import os
import subprocess

import pytest
from sqlalchemy.exc import OperationalError, ProgrammingError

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


def test_linha_cron_escreve_o_codigo_de_saida_no_registo():
    """O cron não guarda o código de saída do comando: a linha escreve-o no registo, a seguir à saída do micro-lote."""
    linha = ag.linha_cron(RAIZ_LINUX, BASE_DEMO)
    assert '>> zaza_microlotes.log 2>&1; c=$?; echo "$(date) código de saída $c" >> zaza_microlotes.log #' in linha


def test_registar_e_remover_no_windows_sao_idempotentes():
    """Como no cron: registar de novo substitui a tarefa, e remover uma tarefa que não existe não é um erro."""
    assert ag.comando_windows(RAIZ_WINDOWS, BASE_DEMO).endswith(" -Force")
    remover = ag.comando_remover_windows()
    assert remover.startswith(f"if (Get-ScheduledTask -TaskName '{ag.NOME_TAREFA}' -ErrorAction SilentlyContinue) ")
    assert f"Unregister-ScheduledTask -TaskName '{ag.NOME_TAREFA}' -Confirm:$false" in remover


@pytest.mark.skipif(os.name != "nt", reason="o analisador do PowerShell só existe no Windows")
def test_comandos_windows_sem_erros_de_sintaxe_no_powershell():
    """Só o analisador (Parser.ParseInput): nada é executado nem registado no Agendador."""
    for comando in (ag.comando_windows(RAIZ_WINDOWS, BASE_DEMO), ag.comando_remover_windows()):
        literal = comando.replace("'", "''")
        script = (f"$e = $null; [void][System.Management.Automation.Language.Parser]::ParseInput('{literal}', "
                  "[ref]$null, [ref]$e); $e.Count")
        r = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand",
                            base64.b64encode(script.encode("utf-16-le")).decode("ascii")],
                           capture_output=True, text=True, check=False)
        assert (r.returncode, r.stdout.strip()) == (0, "0"), (comando, r.stdout, r.stderr[-300:])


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


def test_crontab_ilegivel_nao_e_substituido(monkeypatch, capsys):
    """Se o `crontab -l` falhar por outra razão que não a falta de crontab, escrever um crontab novo apagava as
    linhas do utilizador: nada se escreve e o comando sai com 1."""
    def correr(args, **k):
        if args == ["crontab", "-l"]:
            return subprocess.CompletedProcess(args, 1, stdout="", stderr="crontab: Permission denied\n")
        raise AssertionError("o crontab não devia ser escrito")
    monkeypatch.setattr(ag, "plataforma_atual", lambda: "linux")
    monkeypatch.setattr(subprocess, "run", correr)
    for acao in ("--registar", "--remover"):
        assert ag.main([acao]) == 1
        saida = capsys.readouterr().out
        assert "crontab -l" in saida and "Permission denied" in saida and "não foi" in saida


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


def test_remover_diz_que_a_tarefa_ja_nao_esta_registada(monkeypatch, capsys):
    monkeypatch.setattr(ag, "plataforma_atual", lambda: "windows")
    monkeypatch.setattr(subprocess, "run", lambda args, **k: subprocess.CompletedProcess(args, 0))
    assert ag.main(["--remover"]) == 0
    assert f"A tarefa '{ag.NOME_TAREFA}' já não está registada." in capsys.readouterr().out


def test_verificar_sem_nada_a_rever_diz_o_que_nao_ve(monkeypatch, capsys):
    """Uma execução que não chegou a escrever no DW (Docker parado à hora da tarefa) não fica na vista."""
    monkeypatch.setattr(ag, "ler_execucoes_a_rever", lambda base: [])
    assert ag.main(["--verificar"]) == 0
    assert "não chegou a escrever no DW" in capsys.readouterr().out


def test_verificar_com_o_dw_parado_sai_com_codigo_1(monkeypatch, capsys):
    def parado(base):
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))
    monkeypatch.setattr(ag, "ler_execucoes_a_rever", parado)
    assert ag.main(["--verificar"]) == 1
    assert "fora da base" in capsys.readouterr().out


# ====================================================================== revisão: recusas e erros claros
def test_instantaneo_da_demonstracao_recusado(monkeypatch, capsys):
    """O instantâneo (visuelle_dw_demo_inst, README) serve para repor a demonstração: uma tarefa não o pode avançar."""
    monkeypatch.setattr(subprocess, "run", _proibido)
    assert ag.main(["--registar", "--base", f"{BASE_DEMO}_inst"]) == 2
    assert "instantâneo" in capsys.readouterr().out


@pytest.mark.parametrize("plataforma, programa", [("linux", "crontab"), ("windows", "powershell.exe")])
def test_sem_o_agendador_na_maquina_sai_com_erro_claro(monkeypatch, capsys, plataforma, programa):
    """Sem o crontab (por exemplo, num WSL sem cron) ou sem o PowerShell: uma linha de erro, não um traceback."""
    def sem_programa(args, **k):
        raise FileNotFoundError(2, "programa inexistente")
    monkeypatch.setattr(ag, "plataforma_atual", lambda: plataforma)
    monkeypatch.setattr(subprocess, "run", sem_programa)
    for acao in ("--registar", "--remover"):
        assert ag.main([acao]) == 1
        assert f"'{programa}' não foi encontrado" in capsys.readouterr().out


def test_verificar_sem_a_vista_diz_como_aplicar_o_18_a_essa_base(monkeypatch, capsys):
    """O criar_dw --atualizar só atualiza a base do DW_DB: na base de demonstração, a vista chega com o micro-lote."""
    def sem_vista(base):
        raise ProgrammingError("SELECT", {}, Exception('relation "dw.vw_execucoes_falhadas" does not exist'))
    monkeypatch.setattr(ag, "ler_execucoes_a_rever", sem_vista)
    assert ag.main(["--verificar"]) == 1
    saida = capsys.readouterr().out
    assert f"DW_DB={BASE_DEMO}" in saida and "micro-lote" in saida
