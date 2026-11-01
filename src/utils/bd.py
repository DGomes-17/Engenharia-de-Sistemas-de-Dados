"""Ligações às bases de dados (origem e Data Warehouse)."""
from __future__ import annotations

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from src.config import BaseDados


def criar_engine(base: BaseDados, **kwargs) -> Engine:
    """Engine SQLAlchemy com verificação da ligação antes de cada utilização."""
    return create_engine(base.url(), pool_pre_ping=True, future=True, **kwargs)


def verificar_ligacao(base: BaseDados) -> dict[str, str]:
    """Liga-se à base e devolve a versão do servidor, a base atual e o fuso horário."""
    engine = criar_engine(base, connect_args={"connect_timeout": 5})
    try:
        with engine.connect() as ligacao:
            linha = ligacao.execute(text(
                "SELECT version(), current_database(), current_setting('TimeZone')"
            )).one()
        return {"versao": linha[0], "base": linha[1], "fuso": linha[2]}
    finally:
        engine.dispose()


if __name__ == "__main__":
    from src.config import carregar_config

    cfg = carregar_config()
    for nome, base in (("origem", cfg.origem), ("dw", cfg.dw)):
        info = verificar_ligacao(base)
        print(f"{nome:7s} {base.descricao():40s} -> {info['base']} | {info['versao'].split(',')[0]} | TZ={info['fuso']}")
