"""RO7 (ADR-0025): agendamento semanal dos micro-lotes e aviso de execuções falhadas.

Mostra (por omissão) ou regista a tarefa que corre um micro-lote por semana na base de demonstração:
  * Windows: Register-ScheduledTask com um gatilho semanal e a pasta de trabalho na raiz do projeto (o
    «python -m src...» precisa dela; o schtasks /TR não a define);
  * Linux: uma linha no crontab do utilizador, marcada com o nome da tarefa para a poder substituir ou remover.

O aviso de falhas é passivo, em três sítios: o código de saída do micro-lote (0 sucesso, 2 recusado, 1 erro), que o
Agendador do Windows guarda e que a linha do cron escreve no registo; o cartão «Aviso: execuções a rever» do dashboard 6 (dw.vw_execucoes_falhadas);
e `--verificar`, que sai com o código 3 quando há execuções a rever, para um monitor externo. Não há e-mail: o projeto
não tem servidor de correio. Com o DW ou o Docker parados nada chega a ctl.execucao, por isso o aviso dessa falha tem
de vir de fora da base (o código de saída do micro-lote, ou o 1 de `--verificar`).

Uso (a partir da raiz do projeto):
    python -m src.agendamento                         # mostra o comando desta plataforma, sem registar nada
    python -m src.agendamento --plataforma linux      # mostra a linha do cron
    python -m src.agendamento --registar              # regista a tarefa (segunda-feira às 06:00)
    python -m src.agendamento --remover               # apaga a tarefa
    python -m src.agendamento --verificar             # 0 = nada a rever; 3 = há execuções a rever; 1 = DW inacessível
"""
from __future__ import annotations

import argparse
import base64
import dataclasses
import os
import shlex
import subprocess
import sys
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from src.config import RAIZ_PROJETO
from src.main_microlotes import BASE_DEMO, PREFIXOS_DEMO

NOME_TAREFA = "ZAZA-microlote-semanal"
DESCRICAO = "ZAZA: um micro-lote semanal na base de demonstração (ADR-0025)"
DIA_WINDOWS, HORA = "Monday", "06:00"
CRON_QUANDO = "0 6 * * 1"                    # segunda-feira às 06:00, depois do fecho da semana de domingo
REGISTO_CRON = "zaza_microlotes.log"         # na raiz do projeto; *.log fica fora do Git
CODIGO_A_REVER = 3                           # distinto de 1 (erro) e 2 (recusado), os códigos dos outros comandos


class AgendamentoRecusado(RuntimeError):
    """Pedido incompatível (nada foi registado nem removido)."""


# ====================================================================== comandos (funções puras)
def plataforma_atual() -> str:
    return "windows" if os.name == "nt" else "linux"


def argumentos_microlote(base: str) -> str:
    return f"-m src.main_microlotes --semanas 1 --base {base}"


def _ps(texto: str) -> str:
    return "'" + str(texto).replace("'", "''") + "'"


def comando_windows(raiz: Path | str, base: str = BASE_DEMO) -> str:
    raiz = str(raiz).rstrip("\\/")
    python = raiz + "\\.venv\\Scripts\\python.exe"
    acao = (f"New-ScheduledTaskAction -Execute {_ps(python)} -Argument {_ps(argumentos_microlote(base))} "
            f"-WorkingDirectory {_ps(raiz)}")
    gatilho = f"New-ScheduledTaskTrigger -Weekly -DaysOfWeek {DIA_WINDOWS} -At {_ps(HORA)}"
    # -Force substitui uma tarefa com o mesmo nome, como a linha do cron (registar duas vezes não é erro)
    return (f"Register-ScheduledTask -TaskName {_ps(NOME_TAREFA)} -Description {_ps(DESCRICAO)} "
            f"-Trigger ({gatilho}) -Action ({acao}) -Force")


def comando_remover_windows() -> str:
    # sem a tarefa, o Unregister falha e o PowerShell sai com 1; remover o que não existe não é erro (como no cron)
    return (f"if (Get-ScheduledTask -TaskName {_ps(NOME_TAREFA)} -ErrorAction SilentlyContinue) "
            f"{{ Unregister-ScheduledTask -TaskName {_ps(NOME_TAREFA)} -Confirm:$false }}")


def linha_cron(raiz: Path | str, base: str = BASE_DEMO) -> str:
    raiz = str(raiz).rstrip("/")
    # o cron não guarda o código de saída: fica no registo, a seguir à saída do micro-lote
    comando = (f"cd {shlex.quote(raiz)} && {shlex.quote(raiz + '/.venv/bin/python')} {argumentos_microlote(base)} "
               f'>> {REGISTO_CRON} 2>&1; c=$?; echo "$(date) código de saída $c" >> {REGISTO_CRON}')
    comando = comando.replace("%", "\\%")
    return f"{CRON_QUANDO} {comando} # {NOME_TAREFA}"


def crontab_com_linha(atual: str, linha: str | None) -> str:
    """O crontab `atual` sem a linha da tarefa e, se `linha` não for None, com ela no fim."""
    linhas = [x for x in atual.splitlines() if NOME_TAREFA not in x]
    if linha is not None:
        linhas.append(linha)
    return "\n".join(linhas) + "\n" if linhas else ""


def codigo_verificacao(a_rever: list) -> int:
    return CODIGO_A_REVER if a_rever else 0


def validar_base(base: str) -> str:
    if not base.startswith(PREFIXOS_DEMO):
        raise AgendamentoRecusado(f"'{base}' não é uma base de demonstração: a tarefa só avança bases cujo nome "
                                  f"começa por {' ou '.join(PREFIXOS_DEMO)} (o DW principal já está no fim do período).")
    if base.endswith("_inst"):                 # o prefixo da demonstração também apanha o instantâneo do README
        raise AgendamentoRecusado(f"'{base}' é o instantâneo da demonstração, que serve para a repor (README): uma "
                                  "tarefa agendada alterava-o.")
    return base


# ====================================================================== efeitos (registar, remover, verificar)
def _powershell(comando: str) -> int:
    codificado = base64.b64encode(comando.encode("utf-16-le")).decode("ascii")
    return subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", codificado],
                          check=False).returncode


class CrontabIlegivel(RuntimeError):
    """O `crontab -l` falhou por outra razão que não a falta de crontab."""


def _crontab_atual() -> str:
    r = subprocess.run(["crontab", "-l"], capture_output=True, text=True, check=False)
    if r.returncode == 0:
        return r.stdout
    # sem crontab anterior o cron também devolve 1; noutra falha, escrever um crontab novo apagava as outras linhas
    if "no crontab" in (r.stderr or "").lower():
        return ""
    raise CrontabIlegivel((r.stderr or "").strip() or f"código {r.returncode}")


def _escrever_crontab(conteudo: str) -> int:
    return subprocess.run(["crontab", "-"], input=conteudo, text=True, check=False).returncode


def ler_execucoes_a_rever(base: str) -> list[dict]:
    from src.config import carregar_config
    from src.utils.bd import criar_engine
    cfg = carregar_config()
    engine = criar_engine(dataclasses.replace(cfg.dw, nome=base), connect_args={"connect_timeout": 10})
    try:
        return execucoes_a_rever(engine)
    finally:
        engine.dispose()


def execucoes_a_rever(engine) -> list[dict]:
    with engine.connect() as c:
        return [dict(r._mapping) for r in c.execute(text("""
            SELECT execucao_id, processo, etapa, situacao, inicio, horas, tipo_erro
            FROM dw.vw_execucoes_falhadas WHERE por_resolver ORDER BY inicio"""))]


def verificar(base: str) -> int:
    try:
        a_rever = ler_execucoes_a_rever(base)
    except OperationalError as erro:
        print(f"ERRO: a base '{base}' não respondeu ({type(erro).__name__}). Com o DW parado nada fica registado: "
              "este código de saída é o aviso que vem de fora da base.")
        return 1
    except SQLAlchemyError as erro:
        print(f"ERRO: não foi possível ler dw.vw_execucoes_falhadas em '{base}' ({type(erro).__name__}). Se a vista "
              "não existe, aplique o script 18 a essa base: python -m src.bootstrap.criar_dw --atualizar, com "
              f"DW_DB={base} no ambiente (numa base de demonstração, o próximo micro-lote também o aplica).")
        return 1
    if not a_rever:
        print(f"Nada a rever em '{base}': sem falhas por resolver nem execuções presas em curso. Uma execução que "
              "não chegou a escrever no DW (por exemplo, com o Docker parado à hora da tarefa) não aparece aqui: veja "
              f"o último resultado no Agendador do Windows ou o fim de {REGISTO_CRON}.")
        return 0
    print(f"{len(a_rever)} execução(ões) a rever em '{base}' (dw.vw_execucoes_falhadas):")
    for r in a_rever:
        print(f"  {r['execucao_id']:>6} {r['processo'] + '.' + r['etapa']:34s} {r['situacao']:15s} "
              f"início {str(r['inicio'])[:16]}  {r['horas']} h  {r['tipo_erro'] or ''}")
    print("Detalhe em ctl.erro (utilizador dw); para fechar uma execução presa, ver «Execuções presas» no README.")
    return codigo_verificacao(a_rever)


def _imprimir(plataforma: str, base: str) -> None:
    if plataforma == "windows":
        print("PowerShell (5.1 ou 7, módulo ScheduledTasks):\n")
        print(comando_windows(RAIZ_PROJETO, base))
        print("\nPara a remover:\n\n" + comando_remover_windows())
        print("\nPor omissão, a tarefa só corre com o utilizador com sessão iniciada e com o Docker Desktop ativo. "
              "O resultado fica em «Último resultado da execução» (0 sucesso, 2 recusado, 1 erro).")
    else:
        print("Linha do crontab (crontab -e):\n")
        print(linha_cron(RAIZ_PROJETO, base))
        print(f"\nA saída e os erros ficam em {REGISTO_CRON}, na raiz do projeto.")
    print("\nA tarefa não foi registada. Para a registar: python -m src.agendamento --registar. Depois de "
          "2020-02-24, cada micro-lote é recusado (código 2): remova a tarefa com --remover.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Agendamento semanal dos micro-lotes e aviso de falhas (RO7, ADR-0025).")
    acao = parser.add_mutually_exclusive_group()
    acao.add_argument("--imprimir", action="store_true", help="mostra o comando sem o registar (omissão)")
    acao.add_argument("--registar", action="store_true", help="regista a tarefa semanal nesta máquina")
    acao.add_argument("--remover", action="store_true", help="apaga a tarefa semanal desta máquina")
    acao.add_argument("--verificar", action="store_true",
                      help=f"lê dw.vw_execucoes_falhadas: 0 = nada a rever, {CODIGO_A_REVER} = há execuções a rever, "
                           "1 = DW inacessível")
    parser.add_argument("--plataforma", choices=("windows", "linux"), default=None,
                        help="plataforma do comando mostrado (omissão: a desta máquina)")
    parser.add_argument("--base", default=BASE_DEMO, help=f"base de demonstração a avançar (omissão: {BASE_DEMO})")
    args = parser.parse_args(argv)
    if args.verificar:
        return verificar(args.base)            # só lê: aceita também o DW principal
    plataforma = args.plataforma or plataforma_atual()
    try:
        validar_base(args.base)
        if not (args.registar or args.remover):
            _imprimir(plataforma, args.base)
            return 0
        if plataforma != plataforma_atual():
            raise AgendamentoRecusado(f"só se regista ou remove na própria plataforma ({plataforma_atual()}).")
    except AgendamentoRecusado as erro:
        print(f"AGENDAMENTO RECUSADO: {erro}")
        return 2
    feito = "registada" if args.registar else "removida"
    try:
        if plataforma == "windows":
            codigo = _powershell(comando_windows(RAIZ_PROJETO, args.base) if args.registar else comando_remover_windows())
        else:
            linha = linha_cron(RAIZ_PROJETO, args.base) if args.registar else None
            codigo = _escrever_crontab(crontab_com_linha(_crontab_atual(), linha))
    except FileNotFoundError:
        programa = "powershell.exe" if plataforma == "windows" else "crontab"
        print(f"ERRO: '{programa}' não foi encontrado nesta máquina: a tarefa '{NOME_TAREFA}' não foi {feito}.")
        return 1
    except CrontabIlegivel as erro:
        print(f"ERRO: o crontab -l falhou ({erro}): a tarefa '{NOME_TAREFA}' não foi {feito}, e o crontab ficou "
              "como estava.")
        return 1
    if codigo != 0:
        print(f"ERRO: a tarefa '{NOME_TAREFA}' não foi {feito} (código {codigo}).")
        return 1
    print(f"Tarefa '{NOME_TAREFA}' registada." if args.registar else f"A tarefa '{NOME_TAREFA}' já não está registada.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
