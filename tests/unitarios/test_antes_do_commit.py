"""Testes unitários da verificação antes de cada commit (D-08): regras puras, sem Git nem bases."""
from __future__ import annotations

import pytest

from src.utils.antes_do_commit import (
    LIMITE_BYTES,
    caminhos_pessoais,
    padrao_da_pasta_pessoal,
    pasta_pessoal_do_ambiente,
    precisa_de_testes,
    problemas,
    texto_preparado,
)

pytestmark = pytest.mark.unitario


def test_aceita_codigo_documentos_e_ficheiros_de_dados_permitidos():
    assert problemas([("src/main_etl.py", 30_000), ("docs/diario.md", 200_000),
                      ("docs/relatorio/figuras/fig7_3_dashboard1_tendencias.jpg", 1_450_000),
                      ("data/sources/README.md", 5_000), ("data/sources/manifesto_sha256.csv", 900),
                      ("data/landing/gtrends/.gitkeep", 0)]) == []


def test_recusa_ficheiros_grandes():
    erros = problemas([("docs/relatorio/montagem/relatorio.pdf", LIMITE_BYTES + 1), ("pequeno.txt", LIMITE_BYTES)])
    assert len(erros) == 1 and "relatorio.pdf" in erros[0] and "MB" in erros[0]


@pytest.mark.parametrize("caminho", ["data/raw/compra_cliente.csv", "data/landing/gtrends/vis2_gtrends_data_2026.csv",
                                     "visuelle2/visuelle2/sales.csv", "amazon_reviews_2023/Amazon_Fashion.jsonl.gz"])
def test_recusa_dados_brutos_mesmo_pequenos(caminho):
    assert problemas([(caminho, 10)]) == [f"{caminho}: caminho de dados (os dados brutos não entram no Git)"]


def test_testes_so_quando_ha_codigo_sql_ou_configuracao():
    assert precisa_de_testes(["docs/diario.md", "src/analise/avaliacao.py"])
    assert precisa_de_testes(["database/dw/15_vista_loja_semana.sql"]) and precisa_de_testes(["pytest.ini"])
    assert not precisa_de_testes(["docs/diario.md", "README.md"]) and not precisa_de_testes([])
    assert all(precisa_de_testes([c]) for c in ("requirements.lock", "requirements.txt", ".github/workflows/ci.yml",
                                                 "docker/docker-compose.yml", ".githooks/pre-commit"))
    # há testes unitários que leem o .env.example e o modelo do relatório (verificação final, D12-05)
    assert all(precisa_de_testes([c]) for c in (".env.example", "docs/relatorio/template.typ",
                                                 "docs/relatorio/cover.typ", "docs/relatorio/fonts/Carlito-Bold.ttf"))
    assert not precisa_de_testes(["docs/relatorio/capitulos/cap1.typ"])


@pytest.mark.parametrize("caminho", [".env", ".env.local", ".env.aulas", "docker/.env", "config/.env.prod"])
def test_recusa_o_env_e_as_variantes(caminho):
    assert problemas([(caminho, 300)]) == [
        f"{caminho}: ficheiro de configuração com segredos (só o .env.example entra no Git)"]


def test_aceita_o_env_example_e_nomes_parecidos():
    assert problemas([(".env.example", 3_000), ("docs/env.md", 100), ("src/ambiente.env.py", 100)]) == []


def test_testes_quando_muda_o_manifesto_dos_scripts_sql():
    # o teste do manifesto (ETL-09) tem de correr mesmo num commit que só mude o manifesto
    assert precisa_de_testes(["database/dw/manifesto_sha256.csv"])
    assert not precisa_de_testes(["database/dw/README.md"])


# Pasta pessoal de quem faz o commit (revisão de privacidade E21): o nome vem do ambiente e não do código. Aqui usa-se
# um nome de utilizador fictício.
NOME = "zeferino.exemplo"
RECUSA = ("docs/evidencia.txt: 1 ocorrência do caminho da pasta pessoal de quem faz o commit (a primeira na linha 2); "
          "troque o nome de utilizador por «<utilizador>», como em C:/Users/<utilizador>")


@pytest.mark.parametrize("linha", [
    r"C:\Users\zeferino.exemplo\wt\exp-1\.venv\Scripts\python.exe",
    "cd C:/Users/zeferino.exemplo/wt/exp-1",
    r'{"executavel": "C:\\Users\\zeferino.exemplo\\AppData\\Local\\Programs\\Python\\python.exe"}',
    "/home/zeferino.exemplo/projeto/.venv/bin/python",
    "/c/Users/zeferino.exemplo/OneDrive/doc.md",
    "c:/users/ZEFERINO.EXEMPLO/OneDrive/doc.md",
    r"D:\Perfis\zeferino.exemplo\notas.txt",
])
def test_recusa_o_caminho_da_pasta_pessoal(linha):
    padrao = padrao_da_pasta_pessoal([NOME], casa=r"D:\Perfis\zeferino.exemplo")
    assert caminhos_pessoais([("docs/evidencia.txt", f"primeira linha\n{linha}\n")], padrao) == [RECUSA]


@pytest.mark.parametrize("texto", [
    "cd C:/Users/<utilizador>/wt/exp-1", r"C:\Users\<utilizador>\AppData", "/home/<utilizador>/projeto",
    "C:/Users/outra.pessoa/projeto", "C:/Users/zeferino.exemplo2/projeto", "USERNAME=zeferino.exemplo",
    "/root/.cache/pip", "",
])
def test_aceita_o_marcador_e_outras_pastas(texto):
    padrao = padrao_da_pasta_pessoal([NOME, "", "  "], casa="/root")     # /root é curto de mais para contar
    assert caminhos_pessoais([("docs/evidencia.txt", texto)], padrao) == []


def test_conta_as_ocorrencias_sem_mostrar_o_nome():
    texto = "a\nC:/Users/zeferino.exemplo/x e C:/Users/zeferino.exemplo/y\n/home/zeferino.exemplo\n"
    [erro] = caminhos_pessoais([("a.csv", texto)], padrao_da_pasta_pessoal([NOME]))
    assert erro.startswith("a.csv: 3 ocorrências do caminho da pasta pessoal") and "(a primeira na linha 2)" in erro
    assert NOME not in erro


def test_sem_nome_nem_pasta_pessoal_nao_ha_verificacao():
    assert padrao_da_pasta_pessoal(["", None]) is None
    assert caminhos_pessoais([("a.txt", "C:/Users/zeferino.exemplo/x")], None) == []


def test_a_pasta_pessoal_vem_do_ambiente_de_quem_faz_o_commit(monkeypatch):
    for variavel in ("USERNAME", "USER"):
        monkeypatch.setenv(variavel, NOME)
    monkeypatch.setenv("USERPROFILE", rf"C:\Users\{NOME}")         # Path.home() no Windows
    monkeypatch.setenv("HOME", f"/home/{NOME}")                     # Path.home() no Linux e no macOS
    padrao = pasta_pessoal_do_ambiente()
    assert padrao.search(rf"C:\Users\{NOME}\x") and padrao.search(f"/home/{NOME}/x")
    assert not padrao.search("C:/Users/<utilizador>/x")
    # outro utilizador, outra pasta: o nome fictício deixa de ser recusado
    for variavel in ("USERNAME", "USER"):
        monkeypatch.setenv(variavel, "outra.pessoa")
    monkeypatch.setenv("USERPROFILE", r"C:\Users\outra.pessoa")
    monkeypatch.setenv("HOME", "/home/outra.pessoa")
    assert not pasta_pessoal_do_ambiente().search(f"C:/Users/{NOME}/x")


def test_texto_preparado_salta_binarios_e_le_utf16():
    assert texto_preparado("C:/Users/<utilizador>\n".encode()) == "C:/Users/<utilizador>\n"
    assert texto_preparado(b"\x89PNG\r\n\x1a\n\x00\x00") is None
    assert texto_preparado("Saída em UTF-16".encode("utf-16")) == "Saída em UTF-16"   # PowerShell 5.1 com >
