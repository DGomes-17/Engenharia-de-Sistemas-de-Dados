"""Verificação antes de cada commit (decisão D-08, ADR-0016), chamada pelo hook .githooks/pre-commit.

1. Recusa ficheiros com mais de 5 MB: os maiores ficheiros versionados são figuras de ~1,4 MB, e os binários do
   relatório saíram do Git (D-06).
2. Recusa caminhos de dados, mesmo forçados com `git add -f`: `data/` (exceto os README, os manifestos e os
   `.gitkeep`), `visuelle2/` e `amazon_reviews_2023/`. Os dados brutos nunca entram no Git (CLAUDE.md §6).
3. Recusa o `.env` e as suas variantes (`.env.*`, exceto `.env.example`), em qualquer pasta: têm palavras-passe
   (CLAUDE.md §5; achado TST-02).
4. Recusa ficheiros de texto com o caminho da pasta pessoal de quem faz o commit (`C:/Users/<nome>`, com barras para
   a frente ou para trás, duplicadas como no JSON, `/home/<nome>` e a própria pasta pessoal). O nome lê-se do
   ambiente (USERNAME, USER e a pasta pessoal) e não está escrito no código. Troca-se por «<utilizador>», como no
   TST-21 (revisão de privacidade E21, 19/12/2026). Os binários (com um byte nulo) não se leem.
5. Corre os testes unitários (`pytest -m unitario`) quando o commit tem código, SQL, dependências ou configuração
   (dos testes, da CI, do Docker e o `.env.example`), o manifesto dos scripts SQL (ETL-09) ou o modelo do relatório
   (`template.typ`, `cover.typ`, fontes), que os testes também leem.

O hook só corre nos clones onde foi ativado e pode ser contornado com --no-verify: a barreira comum é a CI.

Ativar uma vez por clone:  git config core.hooksPath .githooks
Uso direto (sem commit):    python -m src.utils.antes_do_commit
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from collections.abc import Iterable
from fnmatch import fnmatch
from pathlib import Path, PurePosixPath

LIMITE_BYTES = 5 * 1024 * 1024
DADOS_PERMITIDOS = ("data/*README.md", "data/*/README.md", "data/sources/manifesto_*", "*/.gitkeep")
PASTAS_DE_DADOS = ("data/", "visuelle2/", "amazon_reviews_2023/")
EXTENSOES_COM_TESTES = (".py", ".sql", ".ini", ".toml", ".lock", ".txt", ".yml", ".yaml", ".ttf")
NOMES_COM_TESTES = {"pre-commit", ".env.example", "template.typ", "cover.typ"}
CAMINHOS_COM_TESTES = {"database/dw/manifesto_sha256.csv"}
SEPARADOR = r"[\\/]+"                    # / ou \, simples ou duplicado (JSON)


def problemas(ficheiros: list[tuple[str, int]]) -> list[str]:
    """Para cada (caminho, bytes) do commit, as razões para o recusar (lista vazia = pode seguir)."""
    erros = []
    for caminho, tamanho in ficheiros:
        caminho = PurePosixPath(caminho).as_posix()
        if tamanho > LIMITE_BYTES:
            erros.append(f"{caminho}: {tamanho / 1024 / 1024:.1f} MB (limite de {LIMITE_BYTES // 1024 // 1024} MB)")
        dados = caminho.startswith(PASTAS_DE_DADOS)
        if dados and not any(fnmatch(caminho, m) for m in DADOS_PERMITIDOS):
            erros.append(f"{caminho}: caminho de dados (os dados brutos não entram no Git)")
        if e_ficheiro_de_segredos(caminho):
            erros.append(f"{caminho}: ficheiro de configuração com segredos (só o .env.example entra no Git)")
    return erros


def e_ficheiro_de_segredos(caminho: str) -> bool:
    nome = PurePosixPath(caminho).name
    return (nome == ".env" or nome.startswith(".env.")) and nome != ".env.example"


def padrao_da_pasta_pessoal(nomes: Iterable[str | None], casa: str | None = None) -> re.Pattern | None:
    """Caminhos da pasta pessoal: <unidade>:/Users/<nome>, /home/<nome>, /Users/<nome> e a própria `casa`.

    Aceita qualquer separador e qualquer caixa. Uma `casa` com menos de duas pastas (ex.: /root) não conta, para não
    recusar caminhos de sistema. Devolve None se não houver nome nem pasta pessoal.
    """
    alternativas = [SEPARADOR + r"(?:Users|home)" + SEPARADOR + re.escape(n)
                    for n in sorted({n.strip() for n in nomes if n and n.strip()})]
    partes = [p for p in re.split(SEPARADOR, casa or "") if p]
    pastas = partes[1:] if partes and re.fullmatch(r"[A-Za-z]:", partes[0]) else partes
    if len(pastas) >= 2:
        inicio = SEPARADOR if casa[0] in "\\/" else r"(?<![\w.-])"
        alternativas.append(inicio + SEPARADOR.join(re.escape(p) for p in partes))
    return re.compile("(?:" + "|".join(alternativas) + r")(?![\w-])", re.IGNORECASE) if alternativas else None


def pasta_pessoal_do_ambiente() -> re.Pattern | None:
    """Padrão da pasta pessoal de quem faz o commit: o nome vem do ambiente (USERNAME, USER, Path.home())."""
    nomes = [os.environ.get("USERNAME"), os.environ.get("USER")]
    try:
        casa = Path.home()
    except RuntimeError:                    # sem pasta pessoal conhecida: ficam os nomes
        return padrao_da_pasta_pessoal(nomes)
    return padrao_da_pasta_pessoal(nomes + [casa.name], str(casa))


def caminhos_pessoais(textos: list[tuple[str, str]], padrao: re.Pattern | None) -> list[str]:
    """Para cada (caminho, texto) do commit, recusa o que tem o caminho da pasta pessoal (sem o mostrar)."""
    if padrao is None:
        return []
    erros = []
    for caminho, texto in textos:
        encontrados = list(padrao.finditer(texto))
        if encontrados:
            n = len(encontrados)
            linha = texto.count("\n", 0, encontrados[0].start()) + 1
            erros.append(f"{PurePosixPath(caminho).as_posix()}: {n} {'ocorrência' if n == 1 else 'ocorrências'} do "
                         f"caminho da pasta pessoal de quem faz o commit (a primeira na linha {linha}); troque o nome "
                         "de utilizador por «<utilizador>», como em C:/Users/<utilizador>")
    return erros


def texto_preparado(dados: bytes) -> str | None:
    """Texto de um ficheiro do commit; None se for binário (um byte nulo nos primeiros 8000, como no Git).

    Lê também o UTF-16 com BOM, que é o que o `>` do PowerShell 5.1 escreve.
    """
    if dados.startswith((b"\xff\xfe", b"\xfe\xff")):
        return dados.decode("utf-16", errors="replace")
    if b"\0" in dados[:8000]:
        return None
    return dados.decode("utf-8", errors="replace")


def precisa_de_testes(caminhos: list[str]) -> bool:
    return any(c.endswith(EXTENSOES_COM_TESTES) or PurePosixPath(c).name in NOMES_COM_TESTES
               or PurePosixPath(c).as_posix() in CAMINHOS_COM_TESTES for c in caminhos)


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True, encoding="utf-8").stdout


def ficheiros_do_commit() -> list[tuple[str, int]]:
    nomes = [n for n in _git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").split("\0") if n]
    return [(n, int(_git("cat-file", "-s", f":{n}").strip())) for n in nomes]


def _conteudo_preparado(nome: str) -> bytes:
    return subprocess.run(["git", "cat-file", "blob", f":{nome}"], capture_output=True, check=True).stdout


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")       # «<utilizador>» e acentos legíveis na consola
    ficheiros = ficheiros_do_commit()
    erros = problemas(ficheiros)
    padrao = pasta_pessoal_do_ambiente()
    if padrao is not None:
        textos = [(n, texto_preparado(_conteudo_preparado(n))) for n, tamanho in ficheiros if tamanho <= LIMITE_BYTES]
        erros += caminhos_pessoais([(n, texto) for n, texto in textos if texto is not None], padrao)
    if erros:
        print("COMMIT RECUSADO pelo hook de pré-commit (src/utils/antes_do_commit.py):")
        for e in erros:
            print(f"  - {e}")
        return 1
    if precisa_de_testes([n for n, _ in ficheiros]):
        print("Hook de pré-commit: testes unitários (pytest -m unitario)...", flush=True)
        r = subprocess.run([sys.executable, "-m", "pytest", "-m", "unitario", "-q", "-p", "no:cacheprovider"])
        if r.returncode != 0:
            print("COMMIT RECUSADO: há testes unitários a falhar.")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
