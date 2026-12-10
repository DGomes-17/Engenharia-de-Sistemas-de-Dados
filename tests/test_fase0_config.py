"""Fase 0 — testes da configuração (não precisam das bases de dados)."""
from pathlib import Path

import pytest

from src.config import (FICHEIRO_ENV, FICHEIROS_FONTE, RAIZ_PROJETO, ConfigError,
                        carregar_config, verificar_ficheiros_fonte)

BASE = {
    "ORIGEM_DB": "visuelle_origem", "ORIGEM_USER": "origem", "ORIGEM_PASSWORD": "origem",
    "ORIGEM_HOST": "localhost", "ORIGEM_PORT": "5434",
    "DW_DB": "visuelle_dw", "DW_USER": "dw", "DW_PASSWORD": "dw",
    "DW_HOST": "localhost", "DW_PORT": "5433",
    "DADOS_ORIGEM_DIR": "../visuelle2",
}


@pytest.mark.unitario
def test_config_completa_constroi_urls():
    cfg = carregar_config(BASE)
    assert cfg.origem.porta == 5434 and cfg.dw.porta == 5433
    assert cfg.origem.url().drivername == "postgresql+psycopg2"
    assert cfg.origem.url().database == "visuelle_origem"
    assert cfg.dw.url().database == "visuelle_dw"


@pytest.mark.unitario
def test_pasta_relativa_resolvida_a_partir_da_raiz():
    cfg = carregar_config(BASE)
    assert cfg.dados_origem_dir == (RAIZ_PROJETO / "../visuelle2").resolve()


@pytest.mark.unitario
@pytest.mark.parametrize("variavel", ["ORIGEM_PASSWORD", "DW_PORT", "DADOS_ORIGEM_DIR"])
def test_variavel_em_falta_da_mensagem_clara(variavel):
    env = {k: v for k, v in BASE.items() if k != variavel}
    with pytest.raises(ConfigError) as erro:
        carregar_config(env)
    assert variavel in str(erro.value)
    assert ".env.example" in str(erro.value)


@pytest.mark.unitario
def test_variavel_vazia_conta_como_em_falta():
    with pytest.raises(ConfigError, match="ORIGEM_USER"):
        carregar_config({**BASE, "ORIGEM_USER": "  "})


@pytest.mark.unitario
@pytest.mark.parametrize("valor", ["abc", "0", "70000"])
def test_porta_invalida(valor):
    with pytest.raises(ConfigError, match="ORIGEM_PORT"):
        carregar_config({**BASE, "ORIGEM_PORT": valor})


@pytest.mark.unitario
def test_origem_e_dw_nao_podem_partilhar_porta():
    with pytest.raises(ConfigError, match="mesmo host e porta"):
        carregar_config({**BASE, "DW_PORT": "5434"})


@pytest.mark.unitario
def test_palavra_passe_com_caracteres_especiais_e_escapada():
    cfg = carregar_config({**BASE, "ORIGEM_PASSWORD": "p@ss:w/rd"})
    url = cfg.origem.url()
    assert url.password == "p@ss:w/rd"
    assert url.host == "localhost"  # o '@' da palavra-passe não confunde o host
    assert "p%40ss%3Aw%2Frd" in url.render_as_string(hide_password=False)


@pytest.mark.dados
def test_ficheiro_env_existe_e_e_valido():
    assert FICHEIRO_ENV.exists(), "Falta o .env na raiz: copie .env.example para .env"
    carregar_config()


@pytest.mark.dados
def test_pasta_de_dados_contem_os_cinco_csv():
    caminhos = verificar_ficheiros_fonte(carregar_config())
    assert [p.name for p in caminhos] == list(FICHEIROS_FONTE)


@pytest.mark.unitario
def test_pasta_inexistente_da_erro_claro(tmp_path: Path):
    cfg = carregar_config({**BASE, "DADOS_ORIGEM_DIR": str(tmp_path / "nao_existe")})
    with pytest.raises(ConfigError, match="não existe"):
        verificar_ficheiros_fonte(cfg)


@pytest.mark.unitario
def test_estrutura_de_pastas_da_fase0():
    pastas = ["data/sources", "data/landing/gtrends", "database/sources", "database/dw",
              "database/queries", "docker", "docs/relatorio", "docs/diagramas", "notebooks",
              "src/bootstrap", "src/etl/extratores", "src/etl/transforms", "src/etl/loaders",
              "src/analise", "src/utils", "modelos", "tests"]
    em_falta = [p for p in pastas if not (RAIZ_PROJETO / p).is_dir()]
    assert not em_falta, f"Pastas em falta: {em_falta}"
