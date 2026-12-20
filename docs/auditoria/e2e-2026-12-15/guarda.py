"""E23 (P-22): guarda antes de cada passo, ao estilo de docs/auditoria/e2e/guarda.sh.

Antes de correr o comando, confirma com o Python do clone: a raiz do projeto (o clone), o current_database() das duas
ligações PostgreSQL, a base do MongoDB e as portas. Para (código 90) se alguma não for a esperada.
Depois corre o comando com o Python do .venv do clone e regista o comando, o início, a duração, o código de saída, o
pico de memória do processo e o pico de memória dos contentores (docker stats), além do disco livre antes e depois.

Sem dependências novas: o pico de memória do processo lê-se de um Job Object do Windows (ctypes), que abrange o
lançador do .venv e o processo Python que ele cria. É memória comprometida (privada), não o conjunto de trabalho.

Uso: python guarda.py --passo 4 --nome importar_origem [--wsl] [--ping-mongo] -- -m src.bootstrap.importar_origem
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from ctypes import wintypes
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CLONE = Path.home() / "e2e" / "clone"
PYTHON = CLONE / ".venv" / "Scripts" / "python.exe"
DATA = "20261215"
ESPERADO = {
    "raiz": str(CLONE),
    "origem": {"base": f"visuelle_origem_e2e_{DATA}", "porta": 15434},
    "dw": {"base": f"visuelle_dw_e2e_{DATA}", "porta": 15433},
    "mongo": {"base": "reviews_amazon_e2e", "porta": 17017},
}
TP = AQUI.parents[3]  # pasta TP (ao lado do repositório): visuelle2 e amazon_reviews_2023
AMBIENTE = {
    "ORIGEM_DB": ESPERADO["origem"]["base"],
    "DW_DB": ESPERADO["dw"]["base"],
    "MONGO_DB": ESPERADO["mongo"]["base"],
    "DADOS_ORIGEM_DIR": str(TP / "visuelle2"),
    "DADOS_REVIEWS_DIR": str(TP / "amazon_reviews_2023"),
    "OMP_NUM_THREADS": "4",
    "PYTHONIOENCODING": "utf-8",
}
PRINCIPAIS = {"visuelle_origem", "visuelle_dw", "visuelle_dw_demo", "visuelle_dw_demo_inst", "visuelle_dw_antes",
              "metabase_app", "reviews_amazon"}

VERIFICACAO = r'''
import json, sys
from pathlib import Path
import psycopg2
from src.config import carregar_config, RAIZ_PROJETO
from src.reviews import config_reviews, cliente
esp = json.loads(sys.argv[1])
assert Path(RAIZ_PROJETO).resolve() == Path(esp["raiz"]).resolve(), "raiz do projeto inesperada"
cfg = carregar_config()
out = {}
for nome, b in (("origem", cfg.origem), ("dw", cfg.dw)):
    assert (b.nome, b.host, b.porta) == (esp[nome]["base"], "localhost", esp[nome]["porta"]), b.descricao()
    c = psycopg2.connect(host=b.host, port=b.porta, dbname=b.nome, user=b.utilizador, password=b.palavra_passe,
                         gssencmode="disable")
    with c.cursor() as cur:
        cur.execute("select current_database()")
        r = cur.fetchone()[0]
    c.close()
    assert r == esp[nome]["base"], r
    out[nome] = r
rv = config_reviews()
assert (rv.base, rv.host, rv.porta) == (esp["mongo"]["base"], "localhost", esp["mongo"]["porta"]), rv.base
out["mongo"] = rv.base
if esp.get("ping_mongo"):
    cli = cliente(rv, "root")
    cli.admin.command("ping")
    cli.close()
    out["mongo_ping"] = "ok"
out["raiz"] = "clone"
out["dados_origem_absoluto"] = Path(cfg.dados_origem_dir).is_absolute()
out["dados_reviews_absoluto"] = Path(rv.dados_dir).is_absolute()
print(json.dumps(out))
'''


def sanear(texto: str) -> str:
    """Tira o nome de utilizador do Windows dos caminhos (o registo não leva dados pessoais)."""
    nome = Path.home().name
    texto = re.sub(r"(?i)C:[\\/]+Users[\\/]+" + re.escape(nome), r"C:\\Users\\<utilizador>", texto)
    return texto.replace(nome, "<utilizador>")


# ---------- Job Object (pico de memória do processo e dos filhos) ----------
class IO_COUNTERS(ctypes.Structure):
    _fields_ = [(n, ctypes.c_ulonglong) for n in ("R", "W", "O", "RB", "WB", "OB")]


class BASIC(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]


class EXTENDED(ctypes.Structure):
    _fields_ = [("Basic", BASIC), ("Io", IO_COUNTERS), ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t)]


k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.CreateJobObjectW.restype = wintypes.HANDLE
k32.CreateJobObjectW.argtypes = [wintypes.LPVOID, wintypes.LPCWSTR]
k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
k32.QueryInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD,
                                          wintypes.LPVOID]
k32.CloseHandle.argtypes = [wintypes.HANDLE]
ntdll = ctypes.WinDLL("ntdll")
ntdll.NtResumeProcess.argtypes = [wintypes.HANDLE]


def pico_job(job) -> tuple[float, float]:
    info = EXTENDED()
    if not k32.QueryInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info), None):
        return float("nan"), float("nan")
    return info.PeakProcessMemoryUsed / 2**20, info.PeakJobMemoryUsed / 2**20


# ---------- docker stats (pico por contentor) ----------
UNIDADES = {"B": 1 / 2**20, "KiB": 1 / 1024, "MiB": 1, "GiB": 1024, "kB": 1e3 / 2**20, "MB": 1e6 / 2**20,
            "GB": 1e9 / 2**20}


def amostrar_docker(parar: threading.Event, picos: dict[str, float]) -> None:
    while not parar.is_set():
        try:
            r = subprocess.run(["docker", "stats", "--no-stream", "--format", "{{.Name}}|{{.MemUsage}}"],
                               capture_output=True, text=True, timeout=30)
            for linha in r.stdout.splitlines():
                nome, uso = linha.split("|", 1)
                m = re.match(r"\s*([\d.]+)\s*([A-Za-z]+)", uso)
                if m:
                    mib = float(m.group(1)) * UNIDADES.get(m.group(2), float("nan"))
                    picos[nome] = max(picos.get(nome, 0.0), mib)
        except Exception:  # noqa: BLE001 - a amostragem nunca interrompe o passo
            pass
        parar.wait(3)


def livre_gb() -> float:
    return round(shutil.disk_usage("C:/").free / 1e9, 2)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--passo", required=True)
    ap.add_argument("--nome", required=True)
    ap.add_argument("--wsl", action="store_true", help="liberta a cache do WSL antes do passo")
    ap.add_argument("--ping-mongo", action="store_true")
    ap.add_argument("comando", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.comando[1:] if a.comando[:1] == ["--"] else a.comando
    env = dict(os.environ)
    env.update(AMBIENTE)
    for k in ("ORIGEM_DB", "DW_DB", "MONGO_DB"):
        assert "_e2e" in env[k] and env[k] not in PRINCIPAIS, k
    saidas = AQUI / "saidas"
    saidas.mkdir(exist_ok=True)
    reg = {"passo": a.passo, "nome": a.nome, "comando": "python " + " ".join(cmd)}

    # 1. guarda
    esp = dict(ESPERADO, ping_mongo=a.ping_mongo)
    g = subprocess.run([str(PYTHON), "-c", VERIFICACAO, json.dumps(esp)], cwd=CLONE, env=env,
                       capture_output=True, text=True, encoding="utf-8")
    if g.returncode != 0:
        reg.update(guarda="FALHOU", guarda_erro=sanear(g.stderr.strip().splitlines()[-1] if g.stderr else "?"))
        escrever(reg)
        print("GUARDA FALHOU:", reg["guarda_erro"])
        return 90
    reg["guarda"] = json.loads(g.stdout.strip().splitlines()[-1])
    print("GUARDA OK:", reg["guarda"], flush=True)

    # 2. cache do WSL
    if a.wsl:
        w = subprocess.run(["wsl", "-d", "docker-desktop", "-u", "root", "sh", "-c",
                            "sync; echo 3 > /proc/sys/vm/drop_caches"], capture_output=True)
        reg["cache_wsl_libertada"] = w.returncode == 0

    # 3. comando, num Job Object
    reg["disco_livre_antes_gb"] = livre_gb()
    picos: dict[str, float] = {}
    parar = threading.Event()
    th = threading.Thread(target=amostrar_docker, args=(parar, picos), daemon=True)
    th.start()
    job = k32.CreateJobObjectW(None, None)
    bruto = Path(os.environ.get("TEMP", ".")) / f"e2e_{a.passo}_{a.nome}.txt"
    inicio = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    with open(bruto, "wb") as f:
        p = subprocess.Popen([str(PYTHON), *cmd], cwd=CLONE, env=env, stdout=f, stderr=subprocess.STDOUT,
                             creationflags=0x4)  # CREATE_SUSPENDED
        k32.AssignProcessToJobObject(job, int(p._handle))
        ntdll.NtResumeProcess(int(p._handle))
        rc = p.wait()
    dur = time.perf_counter() - t0
    parar.set()
    th.join(timeout=40)
    pp, pj = pico_job(job)
    k32.CloseHandle(job)
    texto = sanear(bruto.read_bytes().decode("utf-8", errors="replace"))
    ficheiro = saidas / f"{a.passo}_{a.nome}.txt"
    ficheiro.write_text(f"$ {reg['comando']}\n" + texto, encoding="utf-8", newline="\n")
    bruto.unlink(missing_ok=True)
    reg.update(inicio_utc=inicio.isoformat(timespec="seconds"), duracao_s=round(dur, 1), codigo_saida=rc,
               pico_memoria_processo_mib=round(pp), pico_memoria_job_mib=round(pj),
               pico_docker_mib={k: round(v) for k, v in sorted(picos.items())},
               disco_livre_depois_gb=livre_gb(), saida=f"saidas/{ficheiro.name}")
    escrever(reg)
    print(texto[-3000:])
    print(f"== passo {a.passo} {a.nome}: código {rc}, {dur:.1f} s, pico processo {pp:.0f} MiB, "
          f"docker {reg['pico_docker_mib']}, disco livre {reg['disco_livre_depois_gb']} GB")
    return rc


def escrever(reg: dict) -> None:
    with open(AQUI / "registo_guarda.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(reg, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    sys.exit(main())
