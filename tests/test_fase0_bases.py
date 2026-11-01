"""Fase 0 — ligação Python às duas bases PostgreSQL (precisa de `docker compose up`)."""
import pytest
from sqlalchemy import text

from src.config import carregar_config
from src.utils.bd import criar_engine, verificar_ligacao

pytestmark = pytest.mark.integracao
CFG = carregar_config()
BASES = {"origem": CFG.origem, "dw": CFG.dw}


@pytest.mark.parametrize("nome", BASES)
def test_ligacao_e_base_correta(nome):
    base = BASES[nome]
    info = verificar_ligacao(base)
    assert info["base"] == base.nome
    assert "PostgreSQL 16" in info["versao"]
    assert info["fuso"] == "UTC"


# Esquemas com tabelas permitidos em cada base (atualizado em cada fase).
# Fase 1: a origem só tem o esquema `origem`. Fase 2: o DW só tem as camadas raw, stg, dw, ml e ctl.
ESQUEMAS_PERMITIDOS = {"origem": {"origem"}, "dw": {"raw", "stg", "dw", "ml", "ctl"}}


@pytest.mark.parametrize("nome", BASES)
def test_tabelas_so_nos_esquemas_previstos(nome):
    """Nenhuma tabela fora dos esquemas previstos (ex.: tabelas soltas em public)."""
    engine = criar_engine(BASES[nome])
    try:
        with engine.connect() as ligacao:
            esquemas = {r[0] for r in ligacao.execute(text(
                "SELECT DISTINCT table_schema FROM information_schema.tables "
                "WHERE table_schema NOT IN ('pg_catalog', 'information_schema')"
            ))}
    finally:
        engine.dispose()
    assert esquemas <= ESQUEMAS_PERMITIDOS[nome], f"Esquemas inesperados em {nome}: {esquemas}"


def test_origem_e_dw_sao_servidores_distintos():
    ids = {}
    for nome, base in BASES.items():
        engine = criar_engine(base)
        try:
            with engine.connect() as ligacao:
                ids[nome] = ligacao.execute(text("SELECT system_identifier FROM pg_control_system()")).scalar_one()
        finally:
            engine.dispose()
    assert ids["origem"] != ids["dw"]
