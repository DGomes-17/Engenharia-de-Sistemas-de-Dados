"""Fase 0 — os CSV originais estão intactos (comparação com o manifesto SHA-256)."""
import pytest

from src.config import FICHEIROS_FONTE, carregar_config
from src.utils.integridade import MANIFESTO, ler_manifesto, verificar


@pytest.mark.unitario
def test_manifesto_existe_e_cobre_os_cinco_csv():
    assert MANIFESTO.exists(), f"Falta o manifesto: {MANIFESTO}"
    assert set(ler_manifesto()) == set(FICHEIROS_FONTE)


@pytest.mark.dados
def test_csv_originais_coincidem_com_o_manifesto():
    erros = verificar(carregar_config().dados_origem_dir)
    assert not erros, "CSV alterados ou em falta: " + "; ".join(erros)
