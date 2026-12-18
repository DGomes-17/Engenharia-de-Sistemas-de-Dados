"""P-19 (E26) — Escala medida: semana de pico dos talões e memória da carga inicial.

Protocolo: `docs/ideias.md`, registo P-19 (commit 8abf2e7). Decisões de interpretação, tomadas e registadas antes de
medir: `docs/auditoria/2026-12-14-excelencia/resultados_escala.md` (commit eb10ee4).

Cada passo corre num processo próprio, pelo subcomando `correr`: corre o módulo pedido com `runpy` (como `python -m`) e
lê, no fim, o pico de memória do próprio processo (`GetProcessMemoryInfo`, campo `PeakWorkingSetSize`). O `python.exe`
do `.venv` é um lançador, por isso o pico tem de ser lido dentro do interpretador. O `correr` só importa a
biblioteca-padrão antes do módulo.

O resto é o orquestrador: liberta a cache do WSL, confirma a base de teste com `SELECT current_database()`, recolhe o
`docker stats` em ciclo num fio, mede o tempo de relógio, lê `ctl.execucao` da base de teste e acrescenta um registo a
`invocacoes.jsonl`, de onde saem os CSV. Só escreve nas duas bases registadas (`visuelle_dw_teste_pico` e
`visuelle_dw_teste_carga`); o DW principal, a demonstração e o instantâneo só se leem.

Uso (raiz do projeto; um passo de cada vez, em primeiro plano):
    python docs/auditoria/escala-2026-12-18/p19_escala.py maquina
    python docs/auditoria/escala-2026-12-18/p19_escala.py invariantes --momento antes
    python docs/auditoria/escala-2026-12-18/p19_escala.py ensaio
    python docs/auditoria/escala-2026-12-18/p19_escala.py criar --base visuelle_dw_teste_pico
    python docs/auditoria/escala-2026-12-18/p19_escala.py lote --parte i --referencia 2019-11-04
    python docs/auditoria/escala-2026-12-18/p19_escala.py lote --parte i-b --referencia 2019-12-02 --analise tendencias,deteccao
    python docs/auditoria/escala-2026-12-18/p19_escala.py contar-pico --parte i
    python docs/auditoria/escala-2026-12-18/p19_escala.py apagar --base visuelle_dw_teste_pico
    python docs/auditoria/escala-2026-12-18/p19_escala.py carga --referencia 2018-01-01 --etapa criar_dw
    python docs/auditoria/escala-2026-12-18/p19_escala.py incrementos --de 1 --ate 5
    python docs/auditoria/escala-2026-12-18/p19_escala.py contar-final
    python docs/auditoria/escala-2026-12-18/p19_escala.py ler
"""
from __future__ import annotations

import argparse
import csv
import ctypes
import json
import os
import re
import runpy
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
VENV_PY = RAIZ / ".venv" / "Scripts" / "python.exe"
REGISTOS = PASTA / "invocacoes.jsonl"
OPERACOES = PASTA / "operacoes.jsonl"
VERIFICACOES = PASTA / "verificacoes.jsonl"
INVARIANTES = PASTA / "invariantes.jsonl"
LOG = PASTA / "execucao_2026-12-18.txt"
MiB = 2 ** 20

# ---------------------------------------------------------------------------------------------- registo P-19
BASE_PICO = "visuelle_dw_teste_pico"
BASE_CARGA = "visuelle_dw_teste_carga"
BASES_TESTE = (BASE_PICO, BASE_CARGA)
INSTANTANEO = "visuelle_dw_demo_inst"
PROIBIDAS = ("visuelle_dw", "visuelle_dw_demo", "visuelle_dw_demo_inst", "visuelle_dw_antes", "visuelle_origem",
             "metabase_app", "postgres", "template0", "template1")
REF_INSTANTANEO = date(2019, 10, 28)
LOTES = tuple(date(2019, 11, 4) + timedelta(weeks=i) for i in range(5))          # 11-04, 11-11, 11-18, 11-25, 12-02
LOTE_PICO = date(2019, 12, 2)
SEMANA_PICO = (date(2019, 11, 25), date(2019, 12, 2))                               # [início, fim)
TALOES_PICO = 49_475
TALOES_TOTAL = 3_150_684
CARGAS = (date(2018, 1, 1), date(2018, 7, 2), date(2019, 1, 7), date(2019, 10, 7), date(2020, 2, 24))
CARGA_INCREMENTOS = date(2019, 1, 7)
CARGA_C = date(2020, 2, 24)                                                          # c do registo
INCREMENTOS = (date(2019, 2, 4), date(2019, 3, 4), date(2019, 4, 1), date(2019, 4, 29), date(2019, 5, 27),
               date(2019, 6, 24), date(2019, 7, 22), date(2019, 8, 19), date(2019, 9, 16), date(2019, 10, 14),
               date(2019, 11, 11), date(2019, 12, 9), date(2020, 1, 6), date(2020, 2, 3), date(2020, 2, 24))
REF_DETECAO_S = 177.8                      # lote de 2019-10-28, 10/12 (fase10_microlotes.md:107)
PRODUTOS_DIA14_REF = 71
LIMIAR_FIXO = 1.5
FATOR_PROPORCIONAL = 1.25
LIMIAR_R2 = 0.95
ALVOS_MB = (8192, 16384)                   # 8 GB e 16 GB, com 1 MB = 2^20 B
CONTENTORES = ("visuelle-postgres_dw-1", "visuelle-postgres_origem-1")
ROTULO_CONTENTOR = {"visuelle-postgres_dw-1": "dw", "visuelle-postgres_origem-1": "origem"}
ETAPAS_ETL = ("criar_dw", "factos_internos", "google_trends")


class BaseRecusada(RuntimeError):
    """O nome da base não é um dos dois registados, ou a ligação não está na base esperada (nada foi feito)."""


# ============================================================================================ funções puras
def verificar_nome_teste(nome: str) -> str:
    if nome not in BASES_TESTE or nome in PROIBIDAS:
        raise BaseRecusada(f"'{nome}' não é uma das bases registadas na P-19 ({', '.join(BASES_TESTE)}).")
    return nome


def confirmar_base(esperada: str, atual: str) -> None:
    verificar_nome_teste(esperada)
    if atual != esperada:
        raise BaseRecusada(f"a ligação está na base '{atual}', não na base de teste '{esperada}'.")


def sql_criar(nome: str) -> str:
    verificar_nome_teste(nome)
    if nome == BASE_PICO:
        return f'CREATE DATABASE "{nome}" TEMPLATE "{INSTANTANEO}" STRATEGY FILE_COPY'
    return f'CREATE DATABASE "{nome}"'


def sql_apagar(nome: str) -> str:
    return f'DROP DATABASE "{verificar_nome_teste(nome)}" WITH (FORCE)'


_UNIDADES = {"B": 1, "KiB": 2 ** 10, "MiB": 2 ** 20, "GiB": 2 ** 30, "TiB": 2 ** 40,
             "kB": 1e3, "KB": 1e3, "MB": 1e6, "GB": 1e9, "TB": 1e12}
_MEM = re.compile(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*([KMGT]?i?B|kB)\s*$")


def mem_mib(texto) -> float | None:
    """Primeiro termo de `MemUsage` do docker stats («62.7MiB / 15.42GiB»), em MiB."""
    if not texto:
        return None
    m = _MEM.match(str(texto).split("/")[0])
    if m is None or m.group(2) not in _UNIDADES:
        return None
    return float(m.group(1)) * _UNIDADES[m.group(2)] / MiB


def cpu_pct(texto) -> float | None:
    try:
        return float(str(texto).strip().rstrip("%"))
    except (TypeError, ValueError):
        return None


def resumo_docker(amostras: list[dict]) -> dict:
    """Por contentor: número de amostras, intervalo real entre amostras (mediana e máximo), memória e CPU (máximo e
    mediana)."""
    por: dict[str, list[dict]] = {}
    for a in amostras:
        por.setdefault(a["contentor"], []).append(a)
    resumo = {}
    for contentor, lista in por.items():
        lista = sorted(lista, key=lambda a: a["t"])
        intervalos = [b["t"] - a["t"] for a, b in zip(lista, lista[1:])]
        mem = [a["mem_mib"] for a in lista if a["mem_mib"] is not None]
        cpu = [a["cpu_pct"] for a in lista if a["cpu_pct"] is not None]
        resumo[contentor] = {
            "n": len(lista),
            "int_med_s": statistics.median(intervalos) if intervalos else None,
            "int_max_s": max(intervalos) if intervalos else None,
            "mem_max_mib": max(mem) if mem else None, "mem_med_mib": statistics.median(mem) if mem else None,
            "cpu_max": max(cpu) if cpu else None, "cpu_med": statistics.median(cpu) if cpu else None}
    return resumo


def codigo_saida(code) -> int:
    """Código de saída de um `SystemExit` (como o interpretador: None é 0, um inteiro é ele próprio, o resto é 1)."""
    if code is None:
        return 0
    if isinstance(code, int):
        return int(code)
    return 1


_LOTE = re.compile(r"=== Micro-lote: .*? — ([0-9]+(?:\.[0-9]+)?) s ===")
_DIA14 = re.compile(r"Deteção precoce: (\d+) produtos chegaram ao dia 14 nesta semana; (\d+) com alerta")
_ESQUEMA = re.compile(r"Esquema da base '[^']*' atualizado: (.+)")
_ESTADO = re.compile(r"data de referência atual (\d{4}-\d{2}-\d{2})")


def duracao_lote(texto: str) -> float | None:
    m = _LOTE.search(texto)
    return float(m.group(1)) if m else None


def produtos_dia14(texto: str) -> tuple[int, int] | None:
    m = _DIA14.search(texto)
    return (int(m.group(1)), int(m.group(2))) if m else None


def esquema_atualizado(texto: str) -> str | None:
    m = _ESQUEMA.search(texto)
    return m.group(1).strip() if m else None


def referencia_estado(texto: str) -> date | None:
    m = _ESTADO.search(texto)
    return date.fromisoformat(m.group(1)) if m else None


def razao(anteriores: list[float], pico: float) -> float:
    """Valor do lote de pico a dividir pela mediana dos lotes anteriores da mesma sessão."""
    return float(pico) / statistics.median([float(x) for x in anteriores])


def classificar_lote(r_linhas: float, r_tempo: float) -> tuple[str, str]:
    """Regra registada para o lote de pico: (rótulo, estado de H1)."""
    if r_tempo <= LIMIAR_FIXO:
        return "dominado por custos fixos", "refutada"
    if r_tempo <= FATOR_PROPORCIONAL * r_linhas:
        return "aproximadamente proporcional", "confirmada"
    return "mais do que proporcional", "refutada no sentido oposto"


def regressao(x: list[float], y: list[float]) -> tuple[float, float, float]:
    """Mínimos quadrados y = a + b·x: (a, b, R²). Com SQ_tot = 0 o ajuste é perfeito (R² = 1)."""
    n = len(x)
    if n != len(y) or n < 2:
        raise ValueError("a regressão precisa de pelo menos 2 pares (x, y)")
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((xi - mx) ** 2 for xi in x)
    if sxx == 0:
        raise ValueError("x constante: o declive não está definido")
    b = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sxx
    a = my - b * mx
    sq_tot = sum((yi - my) ** 2 for yi in y)
    sq_res = sum((yi - (a + b * xi)) ** 2 for xi, yi in zip(x, y))
    return a, b, (1.0 if sq_tot == 0 else 1 - sq_res / sq_tot)


def classificar_memoria(r2: float) -> tuple[str, str]:
    if r2 >= LIMIAR_R2:
        return "linear no intervalo medido", "confirmada"
    return "não linear no intervalo medido", "refutada"


def extrapolar(a: float, b: float, alvo: float) -> float | None:
    """x em que a reta a + b·x chega a `alvo`; None se o declive não for positivo."""
    if b <= 0:
        return None
    return (alvo - a) / b


def classificar_incremental(b: float, c: float) -> tuple[str, str]:
    if b > c:
        return "o declive da carga em massa é um limite inferior do incremental", "confirmada"
    return "o incremental não é mais caro por linha do que a carga em massa", "refutada"


# ---------------------------------------------------------------------------------------------- leitura
def _passo(reg: dict, processo: str, etapa: str) -> dict | None:
    return next((p for p in reg["passos"] if p["processo"] == processo and p["etapa"] == etapa), None)


def _ultimos(registos: list[dict]) -> dict[tuple[str, str, str], dict]:
    """O último registo de cada (parte, referência, etapa): uma repetição (desvio declarado) substitui a anterior."""
    return {(r["parte"], r["referencia"], r["etapa"]): r for r in registos}


def _soma_etl(reg: dict) -> float:
    return sum(float(p["linhas_lidas"] or 0) for p in reg["passos"] if p["processo"] == "etl")


def _leitura_lote(ultimos: dict, parte: str) -> dict | None:
    lotes = [ultimos.get((parte, d.isoformat(), "lote")) for d in LOTES]
    if any(r is None for r in lotes):
        return None
    fc = [_passo(r, "etl", "fact_compra") for r in lotes]
    if any(p is None for p in fc):
        return None
    lidas = [float(p["linhas_lidas"]) for p in fc]
    dur = [float(p["duracao_s"]) for p in fc]
    lote = [r.get("duracao_lote_s") for r in lotes]
    relogio = [float(r["relogio_s"]) for r in lotes]
    etl = [_soma_etl(r) for r in lotes]
    out = {"referencias": [d.isoformat() for d in LOTES], "lidas": lidas, "duracoes": dur, "lotes_s": lote,
           "relogios_s": relogio, "lidas_etl": etl,
           "lidas_pico": lidas[4], "lidas_med": statistics.median(lidas[:4]),
           "dur_pico": dur[4], "dur_med": statistics.median(dur[:4]),
           "r_linhas": razao(lidas[:4], lidas[4]), "r_tempo": razao(dur[:4], dur[4]),
           "r_linhas_etl": razao(etl[:4], etl[4]),
           "relogio_pico_s": relogio[4], "relogio_med_s": statistics.median(relogio[:4]),
           "r_relogio": razao(relogio[:4], relogio[4])}
    if all(v is not None for v in lote):
        out.update(lote_pico_s=float(lote[4]), lote_med_s=statistics.median(lote[:4]),
                   r_tempo_lote=razao(lote[:4], lote[4]))
    return out


def leitura(registos: list[dict], excluir=frozenset()) -> dict:
    """Aplica as regras registadas aos registos das invocações. As partes em `excluir` (verificação falhada) ficam de
    fora: o resultado dessa parte é None."""
    ultimos = _ultimos(registos)
    r: dict = {"lote_i": None, "lote_ib": None, "memoria": None, "incremental": None}
    if "i" not in excluir:
        lote = _leitura_lote(ultimos, "i")
        if lote is not None:
            lote["rotulo"], lote["h1"] = classificar_lote(lote["r_linhas"], lote["r_tempo"])
        r["lote_i"] = lote
    if "i-b" not in excluir:
        lote = _leitura_lote(ultimos, "i-b")
        if lote is not None:
            pico = ultimos[("i-b", LOTE_PICO.isoformat(), "lote")]
            det = _passo(pico, "analise", "deteccao")
            if det is not None:
                lote["deteccao_s"] = float(det["duracao_s"])
                lote["r_tempo_deteccao"] = float(det["duracao_s"]) / REF_DETECAO_S
            prod = pico.get("produtos_dia14")
            lote["produtos_dia14"] = tuple(prod) if prod else None
        r["lote_ib"] = lote
    if "ii" not in excluir:
        regs = [ultimos.get(("ii", d.isoformat(), "factos_internos")) for d in CARGAS]
        if all(g is not None and _passo(g, "etl", "fact_compra") for g in regs):
            x = [float(_passo(g, "etl", "fact_compra")["linhas_lidas"]) for g in regs]
            y = [float(g["pico_ws_b"]) / MiB for g in regs]
            a, b, r2 = regressao(x, y)
            rotulo, h2 = classificar_memoria(r2)
            r["memoria"] = {"referencias": [d.isoformat() for d in CARGAS], "pontos": list(zip(x, y)), "a_mb": a,
                            "b_mb_por_linha": b, "mb_por_milhao": b * 1e6, "r2": r2, "rotulo": rotulo, "h2": h2,
                            "volume_mb": ({alvo: extrapolar(a, b, alvo) for alvo in ALVOS_MB}
                                          if h2 == "confirmada" else {})}
    if "iii" not in excluir and "ii" not in excluir:
        regs = [ultimos.get(("iii", d.isoformat(), "factos_internos")) for d in INCREMENTOS]
        massa = ultimos.get(("ii", CARGA_C.isoformat(), "factos_internos"))
        if all(g is not None and _passo(g, "etl", "fact_compra") for g in regs) and massa is not None \
                and _passo(massa, "etl", "fact_compra"):
            pontos = [(float(_passo(g, "etl", "fact_compra")["linhas_lidas"]),
                       float(_passo(g, "etl", "fact_compra")["duracao_s"])) for g in regs]
            a, b, r2 = regressao([p[0] for p in pontos], [p[1] for p in pontos])
            pm = _passo(massa, "etl", "fact_compra")
            c = float(pm["duracao_s"]) / float(pm["linhas_lidas"]) * 1000
            rotulo, h3 = classificar_incremental(b * 1000, c)
            r["incremental"] = {"referencias": [d.isoformat() for d in INCREMENTOS], "pontos": pontos, "n": len(pontos),
                                "a_s": a, "b_s_por_mil": b * 1000, "r2": r2, "c_s_por_mil": c,
                                "massa_lidas": float(pm["linhas_lidas"]), "massa_dur_s": float(pm["duracao_s"]),
                                "rotulo": rotulo, "h3": h3}
    return r


# ---------------------------------------------------------------------------------------------- formatação e texto
def _milhares(inteiro: str) -> str:
    sinal, digitos = ("-", inteiro[1:]) if inteiro.startswith("-") else ("", inteiro)
    grupos = []
    while len(digitos) > 3:
        grupos.insert(0, digitos[-3:])
        digitos = digitos[:-3]
    return sinal + " ".join([digitos] + grupos) if digitos else sinal + " ".join(grupos)


def fmt_dec(x: float, casas: int = 1) -> str:
    texto = f"{x:.{casas}f}"
    inteiro, _, decimal = texto.partition(".")
    return _milhares(inteiro) + ("," + decimal if decimal else "")


def fmt_int(x: float) -> str:
    return _milhares(f"{round(x):d}")


NOTA_1439 = ("O pico novo não é comparável com os 1 439 MB de 08/11/2026: esse valor era uma soma amostrada (cerca de 10 s) do "
             "working set de vários processos `python`, lançadores incluídos, noutra stack; este é o pico de um só "
             "processo, lido do contador do sistema.")


def texto_publicar(r: dict) -> list[str]:
    """As frases a publicar (decisão 18), com um ramo por resultado de cada regra. Cada frase começa pelo destino."""
    t: list[str] = []
    li = r.get("lote_i")
    if li:
        t.append(f"[Tab. 1.4, ETL incremental (semana), «Carga hoje (medida)»; fase10] Semana de pico (2019-11-25 a "
                 f"2019-12-01, {fmt_int(li['lidas_pico'])} talões; P-19, {r['data']}): o `etl.fact_compra` demorou "
                 f"{fmt_dec(li['dur_pico'])} s, contra {fmt_dec(li['dur_med'])} s na mediana das 4 semanas anteriores "
                 f"({fmt_int(li['lidas_med'])} talões): r_tempo = {fmt_dec(li['r_tempo'], 2)} para r_linhas = "
                 f"{fmt_dec(li['r_linhas'], 2)}, {li['rotulo']} (H1 {li['h1']}).")
        if li["h1"] == "confirmada":
            t.append("[Tab. 1.4, ETL incremental, «Primeiro limite»] Na semana de pico, o tempo dos talões cresceu "
                     "aproximadamente na proporção das linhas, como previa a extração da janela inteira para memória.")
        elif li["h1"] == "refutada":
            t.append(f"[Tab. 1.4, ETL incremental, «Primeiro limite»] Na semana de pico, o tempo dos talões cresceu "
                     f"{fmt_dec(li['r_tempo'], 2)} vezes com {fmt_dec(li['r_linhas'], 2)} vezes as linhas: "
                     "dominado por custos fixos (H1 refutada).")
        else:
            t.append(f"[Tab. 1.4, ETL incremental, «Primeiro limite»] Na semana de pico, o tempo dos talões cresceu "
                     f"mais do que proporcionalmente às linhas (r_tempo = {fmt_dec(li['r_tempo'], 2)} > 1,25 · "
                     f"r_linhas = {fmt_dec(1.25 * li['r_linhas'], 2)}; H1 refutada no sentido oposto): é o primeiro "
                     "sinal de limite do ETL.")
        if li.get("lote_pico_s") is not None:
            t.append(f"[Anexo; fase10] O lote inteiro de 2019-12-02 (ETL e tendências) demorou "
                     f"{fmt_dec(li['lote_pico_s'])} s, {fmt_dec(li['r_tempo_lote'], 2)} vezes a mediana dos 4 "
                     f"anteriores ({fmt_dec(li['lote_med_s'])} s); sem classificação.")
    ib = r.get("lote_ib")
    if ib and ib.get("deteccao_s") is not None:
        prod = ib.get("produtos_dia14")
        extra = (f"; {prod[0]} produtos chegaram ao dia 14 nessa semana ({prod[1]} com alerta do M2), contra "
                 f"{PRODUTOS_DIA14_REF} a 2019-10-28") if prod else ""
        t.append(f"[Anexo; fase10] Deteção na semana de pico (P-19, {r['data']}): {fmt_dec(ib['deteccao_s'])} s, "
                 f"{fmt_dec(ib['r_tempo_deteccao'], 2)} vezes os 177,8 s do lote de 2019-10-28 (10/12/2026){extra}. "
                 "Sem classificação: o registo não fixa limiares para a deteção.")
    m = r.get("memoria")
    if m:
        (x0, y0), (x1, y1) = m["pontos"][0], m["pontos"][-1]
        t.append(f"[Tab. 1.4, carga inicial (factos internos), «Carga hoje (medida)»] Pico de memória do processo "
                 f"Python da carga inicial dos factos internos (P-19, {r['data']}; `PeakWorkingSetSize` do próprio "
                 f"processo, uma execução por referência): {fmt_int(y0)} MB com {fmt_int(x0)} linhas de talões lidas "
                 f"e {fmt_int(y1)} MB com {fmt_int(x1)}. " + NOTA_1439)
        if m["h2"] == "confirmada":
            frase = (f"[Tab. 1.4, carga inicial, «Primeiro limite»] Pico de memória {m['rotulo']} (R² = "
                     f"{fmt_dec(m['r2'], 3)}; H2 confirmada): {fmt_int(m['mb_por_milhao'])} MB por milhão de linhas, "
                     f"com {fmt_int(m['a_mb'])} MB na ordenada na origem.")
            partes = []
            for alvo, nome in zip(ALVOS_MB, ("8 GB", "16 GB")):
                v = m["volume_mb"].get(alvo)
                if v is not None:
                    partes.append(f"a {nome} com ≈ {fmt_dec(v / 1e6)} milhões de linhas de talões "
                                  f"({fmt_dec(v / TALOES_TOTAL)} vezes os {fmt_int(TALOES_TOTAL)} de hoje)")
            if partes:
                frase += " A reta chegaria " + " e ".join(partes) + " (extrapolação linear, não medida)."
            else:
                frase += " O declive não é positivo: a reta não chega a 8 GB nem a 16 GB."
            t.append(frase)
        else:
            t.append(f"[Tab. 1.4, carga inicial, «Primeiro limite»] Pico de memória {m['rotulo']} (R² = "
                     f"{fmt_dec(m['r2'], 3)}; H2 refutada): publica-se só a tabela das 5 referências, sem extrapolar.")
    inc = r.get("incremental")
    if inc:
        b, c = inc["b_s_por_mil"], inc["c_s_por_mil"]
        rotulo, h3 = classificar_incremental(b, c)
        t.append(f"[Tab. 1.4, ETL incremental, «Primeiro limite»; E16] Incrementos medidos (P-19, {r['data']}; "
                 f"{inc['n']} incrementos de 2019-02-04 a 2020-02-24, de 4 semanas e o último de 3): o "
                 f"`etl.fact_compra` custa {fmt_dec(b, 4)} s por mil linhas lidas, com {fmt_dec(inc['a_s'])} s fixos "
                 f"(ajuste linear); na carga em massa a 2020-02-24 custou {fmt_dec(c, 4)} s por mil linhas.")
        if h3 == "confirmada":
            t.append(f"[E16] Como {fmt_dec(b, 4)} > {fmt_dec(c, 4)}, {rotulo} (H3 confirmada): o texto do E16 "
                     "mantém-se, com os dois números.")
        else:
            t.append(f"[E16] Como {fmt_dec(b, 4)} ≤ {fmt_dec(c, 4)}, {rotulo} (H3 refutada): o E16 corrige-se "
                     "nesse ponto, e as estimativas a 10× e a 100× deixam de se apresentar como limite inferior.")
    t.append(f"[Todos] Uma máquina ({r['maquina']}), uma data ({r['data']}) e uma execução por passo: números de "
             "ordem de grandeza, sem intervalos de confiança. Durante a medição, outros processos compilaram o "
             "relatório de vez em quando (carga de CPU leve e intermitente).")
    return t


# ============================================================================================ processo filho
def memoria_processo() -> dict:
    """Contadores de memória do PRÓPRIO processo (psapi.GetProcessMemoryInfo), em bytes."""
    from ctypes import wintypes

    class PMC(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    if not psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    return {"pico_ws_b": int(pmc.PeakWorkingSetSize), "ws_b": int(pmc.WorkingSetSize),
            "pico_pagefile_b": int(pmc.PeakPagefileUsage), "pagefile_b": int(pmc.PagefileUsage)}


def correr(saida: str, alvo: list[str]) -> int:
    """Corre `python -m <módulo> <args>` neste processo e grava o pico de memória e o código de saída em `saida`."""
    t0 = time.perf_counter()
    if len(alvo) < 2 or alvo[0] != "-m":
        raise SystemExit("uso: correr --saida F.json -- -m <módulo> [args]")
    modulo, args = alvo[1], alvo[2:]
    os.chdir(RAIZ)
    if str(RAIZ) not in sys.path:
        sys.path.insert(0, str(RAIZ))
    sys.argv = [modulo, *args]
    codigo, erro = 0, None
    try:
        runpy.run_module(modulo, run_name="__main__", alter_sys=True)
    except SystemExit as e:
        codigo = codigo_saida(e.code)
    except BaseException:                       # noqa: BLE001 — regista e devolve 1, como o interpretador
        codigo, erro = 1, traceback.format_exc()
        print(erro, file=sys.stderr)
    interno = time.perf_counter() - t0
    sys.stdout.flush()
    dados = {"modulo": modulo, "args": args, "codigo": codigo, "erro": erro, "interno_s": interno,
             "pid_interpretador": os.getpid(), "executavel": sys.executable,
             "base_executable": getattr(sys, "_base_executable", None), **memoria_processo()}
    Path(saida).write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    return codigo


# ============================================================================================ orquestrador
def agora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def log(*partes) -> None:
    print(f"[{datetime.now(timezone.utc):%H:%M:%S}]", *partes, flush=True)


def _comando(args: list[str], timeout: int = 120) -> str:
    r = subprocess.run(args, capture_output=True, timeout=timeout)
    texto = (r.stdout or b"").decode("utf-8", errors="replace").strip()
    return texto if r.returncode == 0 else f"ERRO ({r.returncode}): {(r.stderr or b'').decode('utf-8', 'replace').strip()}"


def libertar_cache() -> str:
    r = subprocess.run(["wsl", "-d", "docker-desktop", "-u", "root", "sh", "-c", "sync; echo 3 > /proc/sys/vm/drop_caches"],
                       capture_output=True, timeout=180)
    return "ok" if r.returncode == 0 else f"erro {r.returncode}: {(r.stderr or b'').decode('utf-16-le', 'replace')[:200]}"


def typst_a_correr() -> bool:
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq typst.exe", "/NH", "/FO", "CSV"], capture_output=True, timeout=60)
    return "typst.exe" in (r.stdout or b"").decode("utf-8", errors="replace").lower()


def memoria_anfitriao() -> dict:
    from ctypes import wintypes

    class MS(ctypes.Structure):
        _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

    ms = MS()
    ms.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
    return {"carga_pct": int(ms.dwMemoryLoad), "disponivel_b": int(ms.ullAvailPhys), "total_b": int(ms.ullTotalPhys)}


class Amostrador(threading.Thread):
    """`docker stats --no-stream` em ciclo contínuo até `parar` (a chamada em curso termina e conta)."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.parar = threading.Event()
        self.amostras: list[dict] = []
        self.erros: list[str] = []

    def run(self) -> None:
        while not self.parar.is_set():
            inicio = time.time()
            try:
                r = subprocess.run(["docker", "stats", "--no-stream", "--format", "{{json .}}", *CONTENTORES],
                                   capture_output=True, timeout=60)
                fim = time.time()
                for linha in (r.stdout or b"").decode("utf-8", "replace").splitlines():
                    if not linha.strip():
                        continue
                    d = json.loads(linha)
                    self.amostras.append({"contentor": ROTULO_CONTENTOR.get(d.get("Name"), d.get("Name")), "t": fim,
                                          "t_inicio": inicio, "cpu_pct": cpu_pct(d.get("CPUPerc")),
                                          "mem_mib": mem_mib(d.get("MemUsage")), "cpu_bruto": d.get("CPUPerc"),
                                          "mem_bruto": d.get("MemUsage")})
            except Exception as erro:            # noqa: BLE001 — regista e continua
                self.erros.append(f"{type(erro).__name__}: {erro}")
                time.sleep(0.5)


def _ligar_raiz() -> None:
    if str(RAIZ) not in sys.path:
        sys.path.insert(0, str(RAIZ))


def config_base(base: str, por_env: bool):
    """Configuração do .env com o DW na base de teste: por DW_DB no ambiente (como os filhos de (ii) e (iii)) ou
    trocando o nome, como `main_microlotes.config_demo` (lotes)."""
    import dataclasses

    from src.config import carregar_config
    verificar_nome_teste(base)
    if por_env:
        antigo = os.environ.get("DW_DB")
        os.environ["DW_DB"] = base
        try:
            cfg = carregar_config()
        finally:
            if antigo is None:
                os.environ.pop("DW_DB", None)
            else:
                os.environ["DW_DB"] = antigo
    else:
        cfg = carregar_config()
        cfg = dataclasses.replace(cfg, dw=dataclasses.replace(cfg.dw, nome=base))
    if cfg.dw.nome != base:
        raise BaseRecusada(f"a configuração aponta para '{cfg.dw.nome}', não para '{base}'.")
    return cfg


def _engine(base_dados, so_leitura: bool = False, autocommit: bool = False):
    from sqlalchemy import create_engine
    kwargs = {"future": True, "pool_pre_ping": True}
    if so_leitura:
        kwargs["connect_args"] = {"options": "-c default_transaction_read_only=on"}
    if autocommit:
        kwargs["isolation_level"] = "AUTOCOMMIT"
    return create_engine(base_dados.url(), **kwargs)


def _consulta(base_dados, sql: str, params: dict | None = None, so_leitura: bool = False) -> list[tuple]:
    from sqlalchemy import text
    eng = _engine(base_dados, so_leitura=so_leitura)
    try:
        with eng.connect() as c:
            return [tuple(r) for r in c.execute(text(sql), params or {})]
    finally:
        eng.dispose()


def estado_base(cfg) -> dict:
    """current_database(), max(execucao_id) e referência atual da base de teste (tabelas podem ainda não existir)."""
    linhas = _consulta(cfg.dw, """
        SELECT current_database(), to_regclass('ctl.execucao') IS NOT NULL, to_regclass('ctl.watermark') IS NOT NULL""")
    atual, tem_exec, tem_wm = linhas[0]
    id0 = _consulta(cfg.dw, "SELECT coalesce(max(execucao_id), 0) FROM ctl.execucao")[0][0] if tem_exec else 0
    ref = None
    if tem_wm:
        r = _consulta(cfg.dw, "SELECT data_referencia FROM ctl.watermark WHERE fonte = 'origem.compra_cliente'")
        ref = r[0][0].isoformat() if r and r[0][0] else None
    return {"atual": atual, "id0": int(id0), "ref": ref}


def execucoes_desde(cfg, id0: int) -> list[dict]:
    if not _consulta(cfg.dw, "SELECT to_regclass('ctl.execucao') IS NOT NULL")[0][0]:
        return []
    colunas = ("execucao_id", "processo", "etapa", "modo", "data_referencia", "estado", "linhas_lidas",
               "linhas_carregadas", "linhas_quarentena", "duracao_s", "inicio", "fim")
    linhas = _consulta(cfg.dw, """
        SELECT execucao_id, processo, etapa, modo, data_referencia, estado, linhas_lidas, linhas_carregadas,
               linhas_quarentena, extract(epoch FROM fim - inicio)::float8, inicio, fim
        FROM ctl.execucao WHERE execucao_id > :i ORDER BY execucao_id""", {"i": id0})
    return [{k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in zip(colunas, linha)} for linha in linhas]


def _ler_jsonl(caminho: Path) -> list[dict]:
    if not caminho.exists():
        return []
    return [json.loads(linha) for linha in caminho.read_text(encoding="utf-8").splitlines() if linha.strip()]


def _acrescentar_jsonl(caminho: Path, dados: dict) -> None:
    with caminho.open("a", encoding="utf-8") as f:
        f.write(json.dumps(dados, ensure_ascii=False, default=str) + "\n")


def invocar(parte: str, referencia: date | None, etapa: str, base: str, modulo_args: list[str], por_env: bool,
            analise: str | None = None) -> dict:
    """Um passo: confirma a base, liberta a cache, corre o módulo num processo com o docker stats em ciclo, e regista."""
    cfg = config_base(base, por_env)
    antes = estado_base(cfg)
    confirmar_base(base, antes["atual"])
    existentes = {r["id"] for r in _ler_jsonl(REGISTOS)}
    ident = f"{parte}/{referencia.isoformat() if referencia else '-'}/{etapa}"
    if ident in existentes:
        k = 2
        while f"{ident}#{k}" in existentes:
            k += 1
        ident = f"{ident}#{k}"
    cache = libertar_cache()
    typst_ini = typst_a_correr()
    ram = memoria_anfitriao()
    fd, saida = tempfile.mkstemp(prefix="p19_", suffix=".json")
    os.close(fd)
    cmd = [str(VENV_PY), str(Path(__file__).resolve()), "correr", "--saida", saida, "--", "-m", *modulo_args]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if por_env:
        env["DW_DB"] = base
    else:
        env.pop("DW_DB", None)
    log(f"{ident}: base {antes['atual']} confirmada; referência antes {antes['ref']}; cache {cache}; "
        f"RAM disponível {ram['disponivel_b'] / 2 ** 30:.1f} GiB; typst {'sim' if typst_ini else 'não'}")
    amostrador = Amostrador()
    amostrador.start()
    inicio = agora()
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, cwd=str(RAIZ), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    pid_lancador = proc.pid
    bruto, _ = proc.communicate()
    relogio = time.perf_counter() - t0
    fim = agora()
    t_fim = time.time()
    amostrador.parar.set()
    amostrador.join(90)
    typst_fim = typst_a_correr()
    texto = bruto.decode("utf-8", errors="replace")
    try:
        filho = json.loads(Path(saida).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        filho = {}
    finally:
        Path(saida).unlink(missing_ok=True)
    passos = execucoes_desde(cfg, antes["id0"])
    depois = estado_base(cfg)
    amostras = [a for a in amostrador.amostras if a["t_inicio"] <= t_fim]
    reg = {"id": ident, "parte": parte, "referencia": referencia.isoformat() if referencia else None, "etapa": etapa,
           "analise": analise, "base": base, "base_atual": antes["atual"], "base_confirmada": antes["atual"] == base,
           "ref_antes": antes["ref"], "ref_depois": depois["ref"], "comando": ["python", "-m", *modulo_args],
           "dw_db_env": base if por_env else None, "inicio_utc": inicio, "fim_utc": fim, "relogio_s": relogio,
           "codigo": proc.returncode if not filho else filho.get("codigo"), "codigo_processo": proc.returncode,
           "interno_s": filho.get("interno_s"), "pid_lancador": pid_lancador,
           "pid_interpretador": filho.get("pid_interpretador"), "executavel": filho.get("executavel"),
           "base_executable": filho.get("base_executable"), "pico_ws_b": filho.get("pico_ws_b"),
           "ws_final_b": filho.get("ws_b"), "pico_pagefile_b": filho.get("pico_pagefile_b"),
           "erro_filho": filho.get("erro"), "cache_wsl": cache, "typst_inicio": typst_ini, "typst_fim": typst_fim,
           "ram_disponivel_b": ram["disponivel_b"], "ram_carga_pct": ram["carga_pct"],
           "duracao_lote_s": duracao_lote(texto), "produtos_dia14": produtos_dia14(texto),
           "esquema_atualizado": esquema_atualizado(texto), "passos": passos,
           "docker": resumo_docker(amostras), "docker_erros": amostrador.erros, "amostras": amostras}
    _acrescentar_jsonl(REGISTOS, reg)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"\n===== {ident} | {inicio} a {fim} UTC | relógio {relogio:.1f} s | código {reg['codigo']} | "
                f"{' '.join(reg['comando'])}\n{texto.rstrip()}\n")
    escrever_csvs()
    fc = next((p for p in passos if p["processo"] == "etl" and p["etapa"] == "fact_compra"), None)
    log(f"{ident}: código {reg['codigo']}; relógio {relogio:.1f} s; pico {(reg['pico_ws_b'] or 0) / MiB:.0f} MiB; "
        f"PID lançador {pid_lancador}, interpretador {reg['pid_interpretador']}; referência depois {depois['ref']}; "
        f"passos {[(p['etapa'], p['estado'], p['linhas_lidas'], round(p['duracao_s'] or 0, 1)) for p in passos]}"
        + (f"; fact_compra {fc['linhas_lidas']} linhas em {fc['duracao_s']:.1f} s" if fc else "")
        + f"; amostras docker {len(amostras)}")
    if reg["codigo"] != 0:
        print(texto[-3000:])
    return reg


# ---------------------------------------------------------------------------------------------- CSV
def _celula(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "t" if v else "f"
    if isinstance(v, float):
        return repr(v)
    if isinstance(v, (list, tuple, dict)):
        return json.dumps(v, ensure_ascii=False)
    return v


def escrever_csv(caminho: Path, linhas: list[dict]) -> None:
    colunas = list(dict.fromkeys(k for linha in linhas for k in linha))
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colunas, lineterminator="\n")
        w.writeheader()
        for linha in linhas:
            w.writerow({k: _celula(v) for k, v in linha.items()})


def _linha_invocacao(r: dict) -> dict:
    fc = next((p for p in r["passos"] if p["processo"] == "etl" and p["etapa"] == "fact_compra"), None)
    det = next((p for p in r["passos"] if p["processo"] == "analise" and p["etapa"] == "deteccao"), None)
    linha = {k: r.get(k) for k in ("id", "parte", "referencia", "etapa", "analise", "base", "base_atual",
                                   "base_confirmada", "dw_db_env", "ref_antes", "ref_depois", "inicio_utc", "fim_utc",
                                   "relogio_s", "interno_s", "codigo", "pid_lancador", "pid_interpretador",
                                   "executavel", "base_executable", "pico_ws_b")}
    linha["pico_ws_mib"] = r["pico_ws_b"] / MiB if r.get("pico_ws_b") else None
    linha.update({k: r.get(k) for k in ("ws_final_b", "pico_pagefile_b", "ram_disponivel_b", "ram_carga_pct",
                                         "cache_wsl", "typst_inicio", "typst_fim", "duracao_lote_s",
                                         "esquema_atualizado")})
    prod = r.get("produtos_dia14")
    linha["produtos_dia14"], linha["produtos_alerta"] = (prod[0], prod[1]) if prod else (None, None)
    linha.update({"fc_lidas": fc and fc["linhas_lidas"], "fc_carregadas": fc and fc["linhas_carregadas"],
                  "fc_quarentena": fc and fc["linhas_quarentena"], "fc_duracao_s": fc and fc["duracao_s"],
                  "deteccao_s": det and det["duracao_s"], "lidas_etl": _soma_etl(r), "n_passos": len(r["passos"]),
                  "passos_sucesso": sum(p["estado"] == "sucesso" for p in r["passos"])})
    for cont in ("dw", "origem"):
        resumo = r["docker"].get(cont, {})
        for k in ("n", "int_med_s", "int_max_s", "mem_max_mib", "mem_med_mib", "cpu_max", "cpu_med"):
            linha[f"{cont}_{k}"] = resumo.get(k)
    return linha


def escrever_csvs() -> None:
    registos = _ler_jsonl(REGISTOS)
    grupos = {"lotes.csv": ("i", "i-b"), "cargas_iniciais.csv": ("ii",), "incrementos.csv": ("iii",)}
    for nome, partes in grupos.items():
        linhas = [_linha_invocacao(r) for r in registos if r["parte"] in partes]
        if linhas:
            escrever_csv(PASTA / nome, linhas)
    passos = [{"id": r["id"], **p} for r in registos for p in r["passos"]]
    if passos:
        escrever_csv(PASTA / "passos.csv", passos)
    amostras = [{"id": r["id"], "contentor": a["contentor"],
                 "t_utc": datetime.fromtimestamp(a["t"], timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                 "t_epoch": a["t"], "t_inicio_chamada": a["t_inicio"], "cpu_pct": a["cpu_pct"],
                 "mem_mib": a["mem_mib"], "cpu_bruto": a["cpu_bruto"], "mem_bruto": a["mem_bruto"]}
                for r in registos for a in r["amostras"]]
    if amostras:
        escrever_csv(PASTA / "docker_stats.csv", amostras)
    for fonte, destino in ((OPERACOES, "operacoes.csv"), (VERIFICACOES, "contagens.csv"),
                           (INVARIANTES, "invariantes.csv")):
        linhas = _ler_jsonl(fonte)
        if linhas:
            escrever_csv(PASTA / destino, linhas)


# ---------------------------------------------------------------------------------------------- subcomandos
def _cfg_principal():
    from src.config import carregar_config
    return carregar_config()


def _manutencao(cfg):
    import dataclasses
    return dataclasses.replace(cfg.dw, nome="postgres")


def bases_existentes(cfg) -> list[str]:
    return [r[0] for r in _consulta(_manutencao(cfg), "SELECT datname FROM pg_database ORDER BY 1", so_leitura=True)]


def _admin(cfg, sql: str) -> float:
    from sqlalchemy import text
    eng = _engine(_manutencao(cfg), autocommit=True)
    t0 = time.perf_counter()
    try:
        with eng.connect() as c:
            if c.execute(text("SELECT current_database()")).scalar_one() != "postgres":
                raise BaseRecusada("a ligação de administração não está na base de manutenção 'postgres'.")
            c.execute(text(sql))
    finally:
        eng.dispose()
    return time.perf_counter() - t0


def cmd_criar(base: str) -> None:
    cfg = _cfg_principal()
    sql = sql_criar(base)
    if base in bases_existentes(cfg):
        raise BaseRecusada(f"'{base}' já existe: apague-a primeiro (subcomando apagar).")
    dur = _admin(cfg, sql)
    _acrescentar_jsonl(OPERACOES, {"momento_utc": agora(), "operacao": "criar", "base": base, "sql": sql,
                                   "duracao_s": dur, "bases_depois": bases_existentes(cfg)})
    escrever_csvs()
    log(f"criada {base} em {dur:.1f} s ({sql})")


def cmd_apagar(base: str) -> None:
    cfg = _cfg_principal()
    sql = sql_apagar(base)
    dur = _admin(cfg, sql)
    _acrescentar_jsonl(OPERACOES, {"momento_utc": agora(), "operacao": "apagar", "base": base, "sql": sql,
                                   "duracao_s": dur, "bases_depois": bases_existentes(cfg)})
    escrever_csvs()
    log(f"apagada {base} em {dur:.1f} s")


def cmd_lote(parte: str, ref: date, analise: str | None) -> None:
    if ref not in LOTES:
        raise SystemExit(f"{ref} não é um dos lotes registados: {[d.isoformat() for d in LOTES]}")
    cfg = config_base(BASE_PICO, por_env=False)
    atual = estado_base(cfg)["ref"]
    if atual != (ref - timedelta(weeks=1)).isoformat():
        raise SystemExit(f"a base está em {atual}; o lote de {ref} exige {ref - timedelta(weeks=1)}")
    args = ["src.main_microlotes", "--base", BASE_PICO, "--semanas", "1"] + (["--analise", analise] if analise else [])
    invocar(parte, ref, "lote", BASE_PICO, args, por_env=False, analise=analise or "tendencias (omissão)")


def _args_etl(etapa: str, modo: str, ref: date) -> list[str]:
    if etapa == "criar_dw":
        return ["src.bootstrap.criar_dw"]
    return ["src.main_etl", "--etapa", etapa, "--modo", modo, "--data-referencia", ref.isoformat()]


def cmd_carga(ref: date, etapa: str) -> None:
    if ref not in CARGAS:
        raise SystemExit(f"{ref} não é uma das referências registadas: {[d.isoformat() for d in CARGAS]}")
    invocar("ii", ref, etapa, BASE_CARGA, _args_etl(etapa, "inicial", ref), por_env=True)


def cmd_incrementos(de: int, ate: int) -> None:
    for ref in INCREMENTOS[de - 1:ate]:
        for etapa in ("factos_internos", "google_trends"):
            reg = invocar("iii", ref, etapa, BASE_CARGA, _args_etl(etapa, "incremental", ref), por_env=True)
            if reg["codigo"] != 0:
                raise SystemExit(f"{reg['id']} acabou com o código {reg['codigo']}: paragem")


def cmd_contar_pico(parte: str) -> None:
    cfg = config_base(BASE_PICO, por_env=False)
    sql = "SELECT count(*) FROM dw.fact_compra WHERE data_hora >= :a AND data_hora < :b"
    p = {"a": SEMANA_PICO[0], "b": SEMANA_PICO[1]}
    atual = _consulta(cfg.dw, "SELECT current_database()")[0][0]
    confirmar_base(BASE_PICO, atual)
    teste = _consulta(cfg.dw, sql, p, so_leitura=True)[0][0]
    principal = _consulta(_cfg_principal().dw, sql, p, so_leitura=True)[0][0]
    ref = estado_base(cfg)["ref"]
    _acrescentar_jsonl(VERIFICACOES, {"momento_utc": agora(), "verificacao": f"semana de pico ({parte})",
                                      "base": atual, "referencia_base": ref, "teste": teste, "principal": principal,
                                      "esperado": TALOES_PICO, "ok": teste == principal == TALOES_PICO})
    escrever_csvs()
    log(f"semana de pico ({parte}): base de teste {teste}, DW principal {principal}, esperado {TALOES_PICO}")


def cmd_contar_final() -> None:
    cfg = config_base(BASE_CARGA, por_env=True)
    atual = _consulta(cfg.dw, "SELECT current_database()")[0][0]
    confirmar_base(BASE_CARGA, atual)
    sql = "SELECT count(*) FROM dw.fact_compra"
    teste = _consulta(cfg.dw, sql, so_leitura=True)[0][0]
    principal = _consulta(_cfg_principal().dw, sql, so_leitura=True)[0][0]
    ref = estado_base(cfg)["ref"]
    _acrescentar_jsonl(VERIFICACOES, {"momento_utc": agora(), "verificacao": "fim dos incrementos (iii)",
                                      "base": atual, "referencia_base": ref, "teste": teste, "principal": principal,
                                      "esperado": TALOES_TOTAL,
                                      "ok": teste == principal == TALOES_TOTAL and ref == "2020-02-24"})
    escrever_csvs()
    log(f"fim de (iii): base de teste {teste}, DW principal {principal}, esperado {TALOES_TOTAL}; referência {ref}")


def _estado_demo() -> tuple[str | None, str]:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env.pop("DW_DB", None)
    r = subprocess.run([str(VENV_PY), "-m", "src.main_microlotes", "--estado"], cwd=str(RAIZ), env=env,
                       capture_output=True, timeout=300)
    texto = (r.stdout or b"").decode("utf-8", "replace")
    ref = referencia_estado(texto)
    return (ref.isoformat() if ref else None), texto


def cmd_invariantes(momento: str) -> None:
    cfg = _cfg_principal()
    if cfg.dw.nome != "visuelle_dw":
        raise SystemExit(f"o .env aponta para '{cfg.dw.nome}', não para o DW principal")
    ctl = _consulta(cfg.dw, "SELECT current_database(), count(*), max(execucao_id) FROM ctl.execucao", so_leitura=True)[0]
    tabelas = [t for (t,) in _consulta(cfg.dw, """
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'dw' AND table_name LIKE 'fact\\_%' AND table_type = 'BASE TABLE' ORDER BY 1""",
                                         so_leitura=True)]
    contagens = {t: _consulta(cfg.dw, f'SELECT count(*) FROM dw."{t}"', so_leitura=True)[0][0] for t in tabelas}
    ref_demo, texto = _estado_demo()
    dados = {"momento": momento, "momento_utc": agora(), "base": ctl[0], "ctl_execucao_n": ctl[1],
             "ctl_execucao_max_id": ctl[2], "factos": contagens, "demo_referencia": ref_demo,
             "bases": bases_existentes(cfg)}
    _acrescentar_jsonl(INVARIANTES, dados)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"\n===== invariantes ({momento}) | {dados['momento_utc']} UTC\n{json.dumps(dados, ensure_ascii=False)}\n"
                f"--- main_microlotes --estado (base de demonstração)\n{texto.rstrip()}\n")
    escrever_csvs()
    log(json.dumps(dados, ensure_ascii=False))


def cmd_maquina() -> None:
    ps = ("$c = Get-CimInstance Win32_Processor | Select-Object -First 1; $o = Get-CimInstance Win32_OperatingSystem; "
          "[pscustomobject]@{cpu=$c.Name; nucleos=$c.NumberOfCores; logicos=$c.NumberOfLogicalProcessors; "
          "so=$o.Caption; versao=$o.Version; build=$o.BuildNumber; ram_kb=$o.TotalVisibleMemorySize} | ConvertTo-Json")
    try:
        info = json.loads(_comando(["powershell", "-NoProfile", "-Command", ps]))
    except ValueError:
        info = {}
    linhas = [{"chave": k, "valor": v} for k, v in info.items()]
    linhas.append({"chave": "ram_gib", "valor": (info.get("ram_kb") or 0) / 2 ** 20})
    linhas.append({"chave": "docker_versao", "valor": _comando(
        ["docker", "version", "--format", "{{.Server.Platform.Name}}|{{.Server.Version}}|{{.Client.Version}}"])})
    info_docker = _comando(["docker", "info", "--format", "{{.NCPU}}|{{.MemTotal}}|{{.OperatingSystem}}|{{.KernelVersion}}"])
    linhas.append({"chave": "docker_info (NCPU|MemTotal|SO|kernel)", "valor": info_docker})
    partes = info_docker.split("|")
    if len(partes) > 1 and partes[1].isdigit():
        linhas.append({"chave": "vm_memoria_gib", "valor": int(partes[1]) / 2 ** 30})
    linhas.append({"chave": "contentores", "valor": " ; ".join(
        _comando(["docker", "ps", "--format", "{{.Names}}|{{.Image}}|{{.Status}}"]).splitlines())})
    cfg = _cfg_principal()
    for nome, base in (("dw", cfg.dw), ("origem", cfg.origem)):
        for s in ("server_version", "shared_buffers", "work_mem", "maintenance_work_mem", "effective_cache_size",
                  "max_parallel_workers_per_gather", "jit"):
            linhas.append({"chave": f"pg_{nome}_{s}",
                           "valor": _consulta(base, f"SELECT current_setting('{s}')", so_leitura=True)[0][0]})
    linhas.append({"chave": "python", "valor": sys.version.split()[0]})
    linhas.append({"chave": "commit", "valor": _comando(["git", "-C", str(RAIZ), "rev-parse", "HEAD"])})
    linhas.append({"chave": "momento_utc", "valor": agora()})
    escrever_csv(PASTA / "maquina.csv", linhas)
    for linha in linhas:
        print(f"{linha['chave']}: {linha['valor']}")


def cmd_ensaio() -> None:
    """Canalização: `correr` com o --estado da demonstração (só leitura) e o docker stats; nada se grava aqui."""
    fd, saida = tempfile.mkstemp(prefix="p19_ensaio_", suffix=".json")
    os.close(fd)
    amostrador = Amostrador()
    amostrador.start()
    t0 = time.perf_counter()
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env.pop("DW_DB", None)
    proc = subprocess.Popen([str(VENV_PY), str(Path(__file__).resolve()), "correr", "--saida", saida, "--", "-m",
                             "src.main_microlotes", "--estado"], cwd=str(RAIZ), env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    bruto, _ = proc.communicate()
    relogio = time.perf_counter() - t0
    time.sleep(3)                       # deixa o ciclo do docker stats dar pelo menos uma volta completa
    amostrador.parar.set()
    amostrador.join(90)
    filho = json.loads(Path(saida).read_text(encoding="utf-8"))
    Path(saida).unlink(missing_ok=True)
    texto = bruto.decode("utf-8", "replace")
    print(texto)
    print(json.dumps({**filho, "pid_lancador": proc.pid, "relogio_s": relogio,
                      "referencia_demo": str(referencia_estado(texto)),
                      "docker": resumo_docker(amostrador.amostras), "docker_erros": amostrador.erros,
                      "typst": typst_a_correr(), "ram": memoria_anfitriao()}, ensure_ascii=False, indent=1))


# ---------------------------------------------------------------------------------------------- leitura final
def verificacoes(registos: list[dict], contagens: list[dict], invariantes: list[dict]) -> list[dict]:
    """As verificações do registo e as acrescentadas (decisão 15): uma linha por verificação, com as partes que
    invalida se falhar."""
    v = []
    ult = _ultimos(registos)

    def add(nome, ok, partes, detalhe):
        v.append({"verificacao": nome, "ok": bool(ok), "invalida": ",".join(partes), "detalhe": detalhe})

    for parte in ("i", "i-b"):
        pico = ult.get((parte, LOTE_PICO.isoformat(), "lote"))
        fc = pico and _passo(pico, "etl", "fact_compra")
        add(f"({parte}) lote de 2019-12-02 lê {TALOES_PICO} linhas no etl.fact_compra, 0 em quarentena",
            fc and fc["linhas_lidas"] == TALOES_PICO and (fc["linhas_quarentena"] or 0) == 0, [parte],
            f"lidas {fc and fc['linhas_lidas']}, quarentena {fc and fc['linhas_quarentena']}")
        cont = [c for c in contagens if c["verificacao"] == f"semana de pico ({parte})"]
        add(f"({parte}) a base de teste fica com {TALOES_PICO} talões na semana de 2019-11-25, como o DW principal",
            cont and cont[-1]["ok"], [parte], f"{cont[-1] if cont else 'sem contagem'}")
        for d in LOTES:
            r = ult.get((parte, d.isoformat(), "lote"))
            add(f"({parte}) lote {d}: a referência avança de {d - timedelta(weeks=1)} para {d}",
                r and r["ref_antes"] == (d - timedelta(weeks=1)).isoformat() and r["ref_depois"] == d.isoformat(),
                [parte], f"{r and r['ref_antes']} -> {r and r['ref_depois']}")
    falhas = [(r["id"], p["etapa"], p["estado"]) for r in registos for p in r["passos"] if p["estado"] != "sucesso"]
    falhas += [(r["id"], "processo", f"código {r['codigo']}") for r in registos if r["codigo"] != 0]
    partes_falha = sorted({i.split("/")[0] for i, _, _ in falhas})
    add("todas as execuções acabam em «sucesso» e todos os processos com código 0", not falhas, partes_falha,
        f"{len(falhas)} falhas: {falhas}" if falhas else
        f"{sum(len(r['passos']) for r in registos)} execuções, {len(registos)} processos")
    sem_passos = [r["id"] for r in registos if not r["passos"] and r["etapa"] != "criar_dw"]
    add("cada processo (exceto criar_dw) regista pelo menos uma execução em ctl.execucao", not sem_passos,
        sorted({i.split("/")[0] for i in sem_passos}), f"{sem_passos}")
    nao_conf = [r["id"] for r in registos if not r["base_confirmada"]]
    add("antes de cada passo, a base ligada é a de teste (current_database())", not nao_conf,
        sorted({i.split("/")[0] for i in nao_conf}), f"{len(registos) - len(nao_conf)} de {len(registos)} confirmadas")
    antes = next((i for i in invariantes if i["momento"] == "antes"), None)
    depois = next((i for i in reversed(invariantes) if i["momento"] == "depois"), None)
    todas = ["i", "i-b", "ii", "iii"]
    chaves = ("ctl_execucao_n", "ctl_execucao_max_id", "factos")
    add("o DW principal fica igual (ctl.execucao: count e max(execucao_id); contagens das dw.fact_*)",
        antes and depois and all(antes[k] == depois[k] for k in chaves), todas,
        f"antes {[antes and antes[k] for k in chaves]}; depois {[depois and depois[k] for k in chaves]}")
    add("o --estado da base de demonstração mostra 2019-10-28 antes e depois",
        antes and depois and antes["demo_referencia"] == depois["demo_referencia"] == REF_INSTANTANEO.isoformat(),
        todas, f"antes {antes and antes['demo_referencia']}, depois {depois and depois['demo_referencia']}")
    add("no fim, nenhuma das bases criadas pela medição está em pg_database",
        depois and not (set(BASES_TESTE) & set(depois["bases"])), todas, f"{depois and depois['bases']}")
    fim = [c for c in contagens if c["verificacao"] == "fim dos incrementos (iii)"]
    add(f"(iii) no fim, a base tem {TALOES_TOTAL} linhas em dw.fact_compra, como o DW principal, e referência "
        "2020-02-24", fim and fim[-1]["ok"], ["iii"], f"{fim[-1] if fim else 'sem contagem'}")
    return v


def cmd_ler() -> None:
    registos = _ler_jsonl(REGISTOS)
    v = verificacoes(registos, _ler_jsonl(VERIFICACOES), _ler_jsonl(INVARIANTES))
    escrever_csv(PASTA / "verificacoes.csv", v)
    excluir = frozenset(p for linha in v if not linha["ok"] for p in linha["invalida"].split(",") if p)
    r = leitura(registos, excluir)
    with (PASTA / "maquina.csv").open(encoding="utf-8") as f:
        maq = {linha["chave"]: linha["valor"] for linha in csv.DictReader(f)}
    cpu = re.sub(r"\s+", " ", re.sub(r"\((R|TM)\)", "", maq.get("cpu", "")).split(" CPU @")[0]).strip()
    docker = maq.get("docker_versao", "").split("|")[0].replace("Docker Desktop", "").split("(")[0].strip()
    r["data"] = "2026-12-18"
    r["maquina"] = (f"portátil com {cpu}, {fmt_dec(float(maq.get('ram_gib', 0)))} GB de RAM, Windows 11 e Docker "
                    f"Desktop {docker}, com {fmt_dec(float(maq.get('vm_memoria_gib', 0)))} GiB para a VM")
    r["excluir"] = sorted(excluir)
    (PASTA / "leitura.json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str) + "\n",
                                        encoding="utf-8")
    for linha in v:
        print(("OK    " if linha["ok"] else "FALHA ") + f"{linha['verificacao']} — {linha['detalhe']}")
    print()
    for frase in texto_publicar(r):
        print(frase)
        print()


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["correr"]:                       # processo filho: só a biblioteca-padrão antes do módulo
        sep = argv.index("--")
        saida = argv[argv.index("--saida") + 1]
        return correr(saida, argv[sep + 1:])
    _ligar_raiz()
    p = argparse.ArgumentParser(description="P-19 (E26): escala medida (orquestrador).")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("maquina")
    s = sub.add_parser("invariantes")
    s.add_argument("--momento", choices=("antes", "depois"), required=True)
    sub.add_parser("ensaio")
    for nome in ("criar", "apagar"):
        s = sub.add_parser(nome)
        s.add_argument("--base", required=True)
    s = sub.add_parser("lote")
    s.add_argument("--parte", choices=("i", "i-b"), required=True)
    s.add_argument("--referencia", type=date.fromisoformat, required=True)
    s.add_argument("--analise", default=None)
    s = sub.add_parser("carga")
    s.add_argument("--referencia", type=date.fromisoformat, required=True)
    s.add_argument("--etapa", choices=ETAPAS_ETL, required=True)
    s = sub.add_parser("incrementos")
    s.add_argument("--de", type=int, required=True)
    s.add_argument("--ate", type=int, required=True)
    s = sub.add_parser("contar-pico")
    s.add_argument("--parte", choices=("i", "i-b"), required=True)
    sub.add_parser("contar-final")
    sub.add_parser("ler")
    a = p.parse_args(argv)
    acoes = {"maquina": cmd_maquina, "ensaio": cmd_ensaio, "contar-final": cmd_contar_final, "ler": cmd_ler}
    if a.cmd in acoes:
        acoes[a.cmd]()
    elif a.cmd == "invariantes":
        cmd_invariantes(a.momento)
    elif a.cmd == "criar":
        cmd_criar(a.base)
    elif a.cmd == "apagar":
        cmd_apagar(a.base)
    elif a.cmd == "lote":
        cmd_lote(a.parte, a.referencia, a.analise)
    elif a.cmd == "carga":
        cmd_carga(a.referencia, a.etapa)
    elif a.cmd == "incrementos":
        cmd_incrementos(a.de, a.ate)
    elif a.cmd == "contar-pico":
        cmd_contar_pico(a.parte)
    return 0


if __name__ == "__main__":
    sys.exit(main())
