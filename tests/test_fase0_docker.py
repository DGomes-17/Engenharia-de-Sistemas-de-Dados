"""Fase 0 — Docker Compose válido e serviços saudáveis.

Adaptação na Fase 7 (docs/fase7_metabase.md, "Testes das fases anteriores"): o compose passa a ter também o
serviço `metabase` (imagem fixa); as duas bases continuam a ser PostgreSQL 16 com healthcheck.
Desde 14/12/2026 (auditorias C2c-07 e ETL-08), as duas bases fixam a versão menor validada, `postgres:16.15`.
"""
import json
import shutil
import subprocess

import pytest

from src.config import RAIZ_PROJETO

pytestmark = pytest.mark.docker
COMPOSE = ["docker", "compose", "--env-file", str(RAIZ_PROJETO / ".env"),
           "-f", str(RAIZ_PROJETO / "docker" / "docker-compose.yml")]


def _docker(*args, timeout=60):
    return subprocess.run(COMPOSE + list(args), capture_output=True, text=True, timeout=timeout)


@pytest.fixture(scope="module", autouse=True)
def docker_disponivel():
    if shutil.which("docker") is None:
        pytest.skip("Docker não está instalado nesta máquina")


def test_compose_e_valido_e_define_os_dois_servicos():
    r = _docker("config", "--format", "json")
    assert r.returncode == 0, r.stderr
    cfg = json.loads(r.stdout)
    # metabase: Fase 7; mongo_reviews: Fase 9 (ADR-0019)
    assert set(cfg["services"]) == {"postgres_origem", "postgres_dw", "metabase", "mongo_reviews"}
    imagens = {"metabase": "metabase/metabase:v0.58.38", "mongo_reviews": "mongo:8.0.34"}
    for nome, servico in cfg["services"].items():
        assert servico["image"] == imagens.get(nome, "postgres:16.15")
        assert "healthcheck" in servico


def test_servicos_estao_healthy():
    r = _docker("ps", "--format", "json")
    assert r.returncode == 0, r.stderr
    linhas = [json.loads(x) for x in r.stdout.splitlines() if x.strip()]
    estado = {x["Service"]: x.get("Health", "") for x in linhas}
    assert estado.get("postgres_origem") == "healthy", f"Estado atual: {estado}"
    assert estado.get("postgres_dw") == "healthy", f"Estado atual: {estado}"
