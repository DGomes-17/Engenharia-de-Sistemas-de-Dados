"""Gera os dados do Anexo E (testes) a partir da recolha do pytest (achados TST-06, MB-10, REL2-10 e RAST-07).

A lista de testes deixa de vir da folha «Testes» de `docs/acompanhamento_projeto.xlsx`, congelada a 31/10/2026 e sem
script que a regenerasse. Este script recolhe os testes como o pytest os vê (`--collect-only`, sem os executar e sem
ligar às bases), com os marcadores de cada um (os do módulo, os da classe e os da função) e a 1.ª frase da docstring.
Escreve dois ficheiros:

* `docs/relatorio/anexos/repositorio/E_lista_testes.csv`: uma linha por teste recolhido;
* `docs/relatorio/anexos/E_dados.typ`: o mesmo CSV num bloco de texto, a data, o commit e os marcadores do
  `pytest.ini`. O Anexo E lê-o com `csv()` e conta os testes por fase e por marcador; o PDF leva o CSV em anexo.

Porquê o CSV dentro de um `.typ`: `python -m src.utils.relatorio compilar` copia para a pasta de compilação só os
`.typ` e as imagens, e o zip para o typst.app só leva `.typ`; um `.csv` solto não chegava ao compilador.

Uso, na raiz do repositório e com o ambiente do projeto: `python docs/relatorio/anexos/gerar_anexo_e.py`.
Não precisa das bases nem do `.env` (o `tests/conftest.py` usa os valores do `.env.example` na recolha).
"""
from __future__ import annotations

import configparser
import csv
import inspect
import io
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[3]
ANEXOS = RAIZ / "docs" / "relatorio" / "anexos"
CSV_REPOSITORIO = ANEXOS / "repositorio" / "E_lista_testes.csv"
MODULO_TYPST = ANEXOS / "E_dados.typ"
COLUNAS = ("fase", "ficheiro", "funcao", "teste", "marcadores", "selecao", "descricao")
RE_FASE = re.compile(r"test_fase(\d+)_")


class Coletor:
    """Plugin do pytest: guarda os testes recolhidos e os marcadores registados no pytest.ini."""

    def __init__(self) -> None:
        self.itens = []
        self.marcadores: list[tuple[str, str]] = []

    def pytest_collection_finish(self, session) -> None:
        # Só os do pytest.ini: o getini("markers") junta-lhes os do próprio pytest (skip, parametrize, …).
        ini = configparser.ConfigParser()
        ini.read(RAIZ / "pytest.ini", encoding="utf-8")
        for linha in ini["pytest"]["markers"].strip().splitlines():
            nome, _, descricao = linha.partition(":")
            self.marcadores.append((nome.strip(), descricao.strip()))
        self.itens = list(session.items)


def fase_do_ficheiro(caminho: str) -> str:
    if "/unitarios/" in caminho:
        return "unitários"
    m = RE_FASE.search(caminho)
    return m.group(1) if m else "outros"


def descricao(doc: str | None, funcao: str) -> str:
    """O que o teste verifica: o 1.º parágrafo da docstring numa linha ou, sem docstring, o nome da função em
    palavras (os nomes são frases: `test_porta_invalida` → «porta invalida»)."""
    if doc:
        return " ".join(inspect.cleandoc(doc).split("\n\n")[0].split())
    return funcao.removeprefix("test_").replace("_", " ")


def recolher() -> tuple[list[dict], list[tuple[str, str]]]:
    coletor = Coletor()
    os.chdir(RAIZ)
    # -m "" anula o filtro por omissão do pytest.ini (not lento and not completo): recolhe todos os testes.
    saida = io.StringIO()
    stdout, sys.stdout = sys.stdout, saida
    try:
        codigo = pytest.main(["--collect-only", "-qq", "-p", "no:cacheprovider", "-m", "", "tests"],
                             plugins=[coletor])
    finally:
        sys.stdout = stdout
    if codigo != 0:
        print(saida.getvalue())
        raise SystemExit(f"a recolha do pytest falhou (código {codigo})")
    registados = {nome for nome, _ in coletor.marcadores}
    linhas = []
    for item in coletor.itens:
        caminho = Path(str(item.path)).resolve().relative_to(RAIZ).as_posix()
        marcadores = sorted({m.name for m in item.iter_markers()} & registados)
        selecao = "lento" if "lento" in marcadores else "completo" if "completo" in marcadores else "rápida"
        funcao = getattr(item, "originalname", item.name)
        linhas.append({
            "fase": fase_do_ficheiro(caminho),
            "ficheiro": caminho,
            "funcao": funcao,
            "teste": item.name,
            "marcadores": " ".join(marcadores),
            "selecao": selecao,
            "descricao": descricao(getattr(getattr(item, "function", None), "__doc__", None), funcao),
        })
    return linhas, coletor.marcadores


def texto_csv(linhas: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUNAS, lineterminator="\n")
    w.writeheader()
    w.writerows(linhas)
    return buf.getvalue()


def cadeia_typst(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def bloco_typst(texto: str) -> str:
    """Bloco de texto literal do Typst com uma cerca maior do que qualquer sequência de acentos graves do texto."""
    maior = max((len(m) for m in re.findall(r"`+", texto)), default=0)
    cerca = "`" * max(3, maior + 1)
    return f"{cerca}csv\n{texto.rstrip(chr(10))}\n{cerca}"


def commit_atual() -> str:
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True)
    return r.stdout.strip() or "desconhecido"


def main() -> int:
    linhas, marcadores = recolher()
    texto = texto_csv(linhas)
    CSV_REPOSITORIO.write_text(texto, encoding="utf-8", newline="\n")
    funcoes = len({(x["ficheiro"], x["funcao"]) for x in linhas})
    marcadores_typ = ",\n".join(f"  ({cadeia_typst(n)}, {cadeia_typst(d)})" for n, d in marcadores)
    modulo = (
        "// Gerado por docs/relatorio/anexos/gerar_anexo_e.py: não editar à mão (ADR-0022).\n"
        "// Recolha do pytest (--collect-only -m \"\"), sem executar os testes. O mesmo CSV está em\n"
        "// anexos/repositorio/E_lista_testes.csv; aqui fica num bloco de texto para chegar ao compilador.\n"
        f"#let recolha = (data: {cadeia_typst(date.today().isoformat())}, commit: {cadeia_typst(commit_atual())}, "
        f"testes: {len(linhas)}, funcoes: {funcoes})\n"
        f"// Marcadores registados no pytest.ini (nome, descrição).\n#let marcadores = (\n{marcadores_typ},\n)\n"
        f"#let lista-testes = {bloco_typst(texto)}.text\n"
    )
    MODULO_TYPST.write_text(modulo, encoding="utf-8", newline="\n")
    print(f"{len(linhas)} testes ({funcoes} funções) em {CSV_REPOSITORIO.relative_to(RAIZ).as_posix()} "
          f"e {MODULO_TYPST.relative_to(RAIZ).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
