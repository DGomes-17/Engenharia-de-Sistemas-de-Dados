"""Aviso quando as palavras-passe do Metabase ou do MongoDB são as de exemplo do .env.example (MB-16)."""
from __future__ import annotations

import pytest

from src import config
from src.metabase import POR_OMISSAO as OMISSAO_METABASE
from src.reviews import POR_OMISSAO as OMISSAO_MONGO

pytestmark = pytest.mark.unitario


def test_palavras_passe_de_exemplo_detetadas_uma_vez(monkeypatch, capsys):
    monkeypatch.setattr(config, "_AVISADAS", set())
    valores = {**OMISSAO_METABASE, "METABASE_APP_PASSWORD": "outra"}
    chaves = config.palavras_passe_de_exemplo(valores, OMISSAO_METABASE)
    assert "METABASE_APP_PASSWORD" not in chaves and "METABASE_ADMIN_PASSWORD" in chaves
    assert all(k.endswith("_PASSWORD") for k in chaves)
    config.avisar_palavras_passe_de_exemplo("Metabase", chaves)
    config.avisar_palavras_passe_de_exemplo("Metabase", chaves)
    assert capsys.readouterr().err.count("AVISO (Metabase)") == 1
    assert config.palavras_passe_de_exemplo({k: "x" for k in OMISSAO_MONGO}, OMISSAO_MONGO) == []
