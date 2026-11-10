"""Integridade dos CSV originais (decisão D5: os originais nunca são alterados).

O manifesto `data/sources/manifesto_sha256.csv` guarda o tamanho e o SHA-256 de cada CSV,
calculados antes de qualquer processamento. A verificação é repetida pelos testes de cada fase.
As reviews da Amazon (Fase 9) usam as mesmas funções com outro manifesto e outra lista de ficheiros
(`data/sources/manifesto_reviews_sha256.csv`, verificado por `src.bootstrap.importar_reviews`).

Uso:
    python -m src.utils.integridade verificar   # compara os CSV com o manifesto
    python -m src.utils.integridade gerar       # (re)cria o manifesto — só na preparação inicial
"""
from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

from src.config import FICHEIROS_FONTE, RAIZ_PROJETO, carregar_config, verificar_ficheiros_fonte

MANIFESTO = RAIZ_PROJETO / "data" / "sources" / "manifesto_sha256.csv"


def sha256(caminho: Path, bloco: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        while dados := f.read(bloco):
            h.update(dados)
    return h.hexdigest()


def ler_manifesto(manifesto: Path = MANIFESTO) -> dict[str, tuple[int, str]]:
    with manifesto.open(encoding="utf-8", newline="") as f:
        return {linha["ficheiro"]: (int(linha["bytes"]), linha["sha256"]) for linha in csv.DictReader(f)}


def gerar_manifesto(pasta: Path, manifesto: Path = MANIFESTO, ficheiros: tuple[str, ...] = FICHEIROS_FONTE) -> None:
    manifesto.parent.mkdir(parents=True, exist_ok=True)
    with manifesto.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ficheiro", "bytes", "sha256"])
        for nome in ficheiros:
            caminho = pasta / nome
            w.writerow([nome, caminho.stat().st_size, sha256(caminho)])


def verificar(pasta: Path, manifesto: Path = MANIFESTO, ficheiros: tuple[str, ...] = FICHEIROS_FONTE) -> list[str]:
    """Devolve a lista de diferenças (vazia se todos os ficheiros estiverem intactos)."""
    esperado = ler_manifesto(manifesto)
    problemas = []
    for nome in ficheiros:
        caminho = pasta / nome
        if nome not in esperado:
            problemas.append(f"{nome}: não consta do manifesto")
        elif not caminho.is_file():
            problemas.append(f"{nome}: ficheiro em falta")
        else:
            tamanho, hash_esperado = esperado[nome]
            if caminho.stat().st_size != tamanho:
                problemas.append(f"{nome}: tamanho {caminho.stat().st_size} ≠ {tamanho}")
            elif sha256(caminho) != hash_esperado:
                problemas.append(f"{nome}: SHA-256 diferente do manifesto")
    return problemas


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else "verificar"
    cfg = carregar_config()
    verificar_ficheiros_fonte(cfg)
    if acao == "gerar":
        if MANIFESTO.exists():
            sys.exit(f"O manifesto já existe ({MANIFESTO}). Apague-o manualmente se quiser regenerá-lo.")
        gerar_manifesto(cfg.dados_origem_dir)
        print(f"Manifesto criado: {MANIFESTO}")
    else:
        erros = verificar(cfg.dados_origem_dir)
        if erros:
            print("CSV ALTERADOS OU EM FALTA:\n  " + "\n  ".join(erros))
            sys.exit(1)
        print(f"OK — os {len(FICHEIROS_FONTE)} CSV coincidem com o manifesto.")
