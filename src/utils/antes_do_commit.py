"""Verificação antes de cada commit (decisão D-08, ADR-0016), chamada pelo hook .githooks/pre-commit.

1. Recusa ficheiros com mais de 5 MB: os maiores ficheiros versionados são figuras de ~1,4 MB, e os binários do
   relatório saíram do Git (D-06).
2. Recusa caminhos de dados, mesmo forçados com `git add -f`: `data/` (exceto os README, os manifestos e os
   `.gitkeep`), `visuelle2/` e `amazon_reviews_2023/`. Os dados brutos nunca entram no Git (CLAUDE.md §6).
3. Recusa o `.env` e as suas variantes (`.env.*`, exceto `.env.example`), em qualquer pasta: têm palavras-passe
   (CLAUDE.md §5; achado TST-02).
4. Corre os testes unitários (`pytest -m unitario`) quando o commit tem código, SQL, dependências ou configuração
   (dos testes, da CI, do Docker e o `.env.example`), o manifesto dos scripts SQL (ETL-09) ou o modelo do relatório
   (`template.typ`, `cover.typ`, fontes), que os testes também leem.

O hook só corre nos clones onde foi ativado e pode ser contornado com --no-verify: a barreira comum é a CI.

Ativar uma vez por clone:  git config core.hooksPath .githooks
Uso direto (sem commit):    python -m src.utils.antes_do_commit
"""
from __future__ import annotations

import subprocess
import sys
from fnmatch import fnmatch
from pathlib import PurePosixPath

LIMITE_BYTES = 5 * 1024 * 1024
DADOS_PERMITIDOS = ("data/*README.md", "data/*/README.md", "data/sources/manifesto_*", "*/.gitkeep")
PASTAS_DE_DADOS = ("data/", "visuelle2/", "amazon_reviews_2023/")
EXTENSOES_COM_TESTES = (".py", ".sql", ".ini", ".toml", ".lock", ".txt", ".yml", ".yaml", ".ttf")
NOMES_COM_TESTES = {"pre-commit", ".env.example", "template.typ", "cover.typ"}
CAMINHOS_COM_TESTES = {"database/dw/manifesto_sha256.csv"}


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


def precisa_de_testes(caminhos: list[str]) -> bool:
    return any(c.endswith(EXTENSOES_COM_TESTES) or PurePosixPath(c).name in NOMES_COM_TESTES
               or PurePosixPath(c).as_posix() in CAMINHOS_COM_TESTES for c in caminhos)


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True, encoding="utf-8").stdout


def ficheiros_do_commit() -> list[tuple[str, int]]:
    nomes = [n for n in _git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").split("\0") if n]
    return [(n, int(_git("cat-file", "-s", f":{n}").strip())) for n in nomes]


def main() -> int:
    ficheiros = ficheiros_do_commit()
    erros = problemas(ficheiros)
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
