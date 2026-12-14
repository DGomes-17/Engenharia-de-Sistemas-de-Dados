"""Testes unitários da verificação antes de cada commit (D-08): regras puras, sem Git nem bases."""
from __future__ import annotations

import pytest

from src.utils.antes_do_commit import LIMITE_BYTES, precisa_de_testes, problemas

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
