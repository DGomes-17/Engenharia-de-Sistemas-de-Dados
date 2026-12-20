"""Configuração central do projeto.

Lê as variáveis do ficheiro `.env` na raiz do projeto (o mesmo usado pelo Docker Compose).
Variáveis já definidas no ambiente têm prioridade sobre o `.env`.

Uso:
    from src.config import carregar_config
    cfg = carregar_config()
    cfg.origem.url()   # URL SQLAlchemy da base de origem
    base_leitura_origem(cfg)   # utilizador com que o ETL lê a origem (papel só de leitura, E51)

Verificação rápida:  python -m src.config
"""
from __future__ import annotations

import dataclasses
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from dotenv import dotenv_values
from sqlalchemy.engine import URL

RAIZ_PROJETO = Path(__file__).resolve().parents[1]
FICHEIRO_ENV = RAIZ_PROJETO / ".env"

# CSV do Visuelle 2.0 usados no projeto (decisões D1 e D2 em docs/decisoes.md).
FICHEIROS_INTERNOS = (
    "sales.csv",
    "customer_data.csv",
    "price_discount_series.csv",
    "restocks.csv",
)
FICHEIRO_EXTERNO_GTRENDS = "vis2_gtrends_data.csv"
FICHEIROS_FONTE = FICHEIROS_INTERNOS + (FICHEIRO_EXTERNO_GTRENDS,)

VARIAVEIS_OBRIGATORIAS = (
    "ORIGEM_DB", "ORIGEM_USER", "ORIGEM_PASSWORD", "ORIGEM_HOST", "ORIGEM_PORT",
    "DW_DB", "DW_USER", "DW_PASSWORD", "DW_HOST", "DW_PORT",
    "DADOS_ORIGEM_DIR",
)
# Opcionais: sem elas, aplicam-se os valores por omissão abaixo.
VARIAVEIS_OPCIONAIS = ("SUPRESSAO_FICHEIRO", "ORIGEM_LEITURA_USER", "ORIGEM_LEITURA_PASSWORD")
# Lista de supressão dos titulares eliminados (RC8): dentro de data/, que o .gitignore deixa fora do Git.
LISTA_SUPRESSAO_PADRAO = "data/privado/supressao_titulares.csv"


class ConfigError(RuntimeError):
    """Erro de configuração com mensagem orientada para o utilizador."""


@dataclass(frozen=True)
class BaseDados:
    nome: str
    utilizador: str
    palavra_passe: str
    host: str
    porta: int

    def url(self) -> URL:
        """URL SQLAlchemy (driver psycopg2); trata caracteres especiais na palavra-passe."""
        return URL.create(
            "postgresql+psycopg2",
            username=self.utilizador,
            password=self.palavra_passe,
            host=self.host,
            port=self.porta,
            database=self.nome,
        )

    def descricao(self) -> str:
        return f"{self.utilizador}@{self.host}:{self.porta}/{self.nome}"


@dataclass(frozen=True)
class Config:
    origem: BaseDados
    dw: BaseDados
    dados_origem_dir: Path
    lista_supressao: Path = RAIZ_PROJETO / LISTA_SUPRESSAO_PADRAO
    # (utilizador, palavra-passe) do papel só de leitura do ETL na origem (E51); None = lê com o utilizador da origem
    origem_leitura: tuple[str, str] | None = None

    def caminho_fonte(self, nome_ficheiro: str) -> Path:
        return self.dados_origem_dir / nome_ficheiro


def _ler_variaveis(env: Mapping[str, str] | None, ficheiro_env: Path) -> dict[str, str]:
    if env is not None:
        return dict(env)
    valores = {k: v for k, v in dotenv_values(ficheiro_env).items() if v is not None} \
        if ficheiro_env.exists() else {}
    valores.update({k: os.environ[k] for k in VARIAVEIS_OBRIGATORIAS + VARIAVEIS_OPCIONAIS if k in os.environ})
    return valores


def _caminho_projeto(valor: str) -> Path:
    """Caminho absoluto; os relativos contam a partir da raiz do projeto."""
    caminho = Path(valor).expanduser()
    return caminho if caminho.is_absolute() else (RAIZ_PROJETO / caminho).resolve()


def _credenciais_leitura(v: Mapping[str, str], dono: str) -> tuple[str, str] | None:
    utilizador = str(v.get("ORIGEM_LEITURA_USER") or "").strip()
    if not utilizador:
        return None
    palavra_passe = str(v.get("ORIGEM_LEITURA_PASSWORD") or "")
    if not palavra_passe:
        raise ConfigError("ORIGEM_LEITURA_USER está definido sem ORIGEM_LEITURA_PASSWORD (ver .env.example).")
    if utilizador == dono:
        raise ConfigError("ORIGEM_LEITURA_USER tem de ser diferente de ORIGEM_USER: é o papel só de leitura do ETL, "
                          "não o dono da origem.")
    return utilizador, palavra_passe


def lista_supressao_configurada(ficheiro_env: Path = FICHEIRO_ENV) -> Path:
    """Caminho da lista de supressão para quem não recebe a Config (ex.: importar_reviews)."""
    valor = os.environ.get("SUPRESSAO_FICHEIRO")
    if not valor and ficheiro_env.exists():
        valor = dotenv_values(ficheiro_env).get("SUPRESSAO_FICHEIRO")
    return _caminho_projeto((valor or "").strip() or LISTA_SUPRESSAO_PADRAO)


def _porta(nome: str, valor: str) -> int:
    try:
        porta = int(valor)
    except ValueError as erro:
        raise ConfigError(f"{nome} deve ser um número inteiro (valor atual: '{valor}').") from erro
    if not 1 <= porta <= 65535:
        raise ConfigError(f"{nome} deve estar entre 1 e 65535 (valor atual: {porta}).")
    return porta


def carregar_config(env: Mapping[str, str] | None = None,
                    ficheiro_env: Path = FICHEIRO_ENV) -> Config:
    """Constrói a configuração. `env` permite injetar valores (usado nos testes)."""
    v = _ler_variaveis(env, ficheiro_env)
    em_falta = [nome for nome in VARIAVEIS_OBRIGATORIAS if not str(v.get(nome, "")).strip()]
    if em_falta:
        origem = "no dicionário fornecido" if env is not None else f"em {ficheiro_env} ou no ambiente"
        raise ConfigError(
            "Configuração incompleta. Variáveis em falta " + origem + ": "
            + ", ".join(em_falta)
            + ". Copie .env.example para .env e preencha os valores."
        )

    origem_db = BaseDados(v["ORIGEM_DB"], v["ORIGEM_USER"], v["ORIGEM_PASSWORD"],
                          v["ORIGEM_HOST"], _porta("ORIGEM_PORT", v["ORIGEM_PORT"]))
    dw_db = BaseDados(v["DW_DB"], v["DW_USER"], v["DW_PASSWORD"],
                      v["DW_HOST"], _porta("DW_PORT", v["DW_PORT"]))
    if (origem_db.host, origem_db.porta) == (dw_db.host, dw_db.porta):
        raise ConfigError("A origem e o Data Warehouse não podem usar o mesmo host e porta.")

    lista = _caminho_projeto(str(v.get("SUPRESSAO_FICHEIRO") or "").strip() or LISTA_SUPRESSAO_PADRAO)
    return Config(origem=origem_db, dw=dw_db, dados_origem_dir=_caminho_projeto(v["DADOS_ORIGEM_DIR"]),
                  lista_supressao=lista, origem_leitura=_credenciais_leitura(v, origem_db.utilizador))


def base_leitura_origem(cfg: Config) -> BaseDados:
    """Utilizador com que o ETL lê a origem: o papel só de leitura (E51), se configurado; senão, o utilizador da
    origem, com um aviso por processo. Segue sempre a base e o servidor de `cfg.origem` (bases temporárias)."""
    credenciais = getattr(cfg, "origem_leitura", None)      # SimpleNamespace nos testes unitários do ETL
    if credenciais is None:
        if "ORIGEM_LEITURA_USER" not in _AVISADAS:
            _AVISADAS.add("ORIGEM_LEITURA_USER")
            print("AVISO (origem): ORIGEM_LEITURA_USER não está definido no .env; o ETL lê a origem com ORIGEM_USER, "
                  "que a pode alterar. Para ler só com SELECT, defina ORIGEM_LEITURA_USER e ORIGEM_LEITURA_PASSWORD "
                  "(ver .env.example) e corra python -m src.bootstrap.configurar_leitura_origem.", file=sys.stderr)
        return cfg.origem
    return dataclasses.replace(cfg.origem, utilizador=credenciais[0], palavra_passe=credenciais[1])


def palavras_passe_de_exemplo(valores: Mapping[str, str], por_omissao: Mapping[str, str]) -> list[str]:
    """Variáveis *_PASSWORD cujo valor efetivo é o de exemplo (o de omissão, igual ao do .env.example) (achado MB-16)."""
    return [k for k in por_omissao if k.endswith("_PASSWORD") and valores.get(k) == por_omissao[k]]


_AVISADAS: set[str] = set()


def avisar_palavras_passe_de_exemplo(servico: str, chaves: list[str]) -> None:
    """Avisa uma vez por processo: servem para o ambiente local e académico, não para produção."""
    novas = [k for k in chaves if k not in _AVISADAS]
    if novas:
        _AVISADAS.update(novas)
        print(f"AVISO ({servico}): {', '.join(novas)} com o valor de exemplo do .env.example. Serve para o ambiente "
              "local; noutro ambiente, mude-os no .env.", file=sys.stderr)


def verificar_ficheiros_fonte(cfg: Config) -> list[Path]:
    """Confirma que a pasta de dados existe e contém os 5 CSV usados no projeto."""
    if not cfg.dados_origem_dir.is_dir():
        raise ConfigError(f"DADOS_ORIGEM_DIR não existe ou não é uma pasta: {cfg.dados_origem_dir}")
    em_falta = [f for f in FICHEIROS_FONTE if not cfg.caminho_fonte(f).is_file()]
    if em_falta:
        raise ConfigError(f"Ficheiros em falta em {cfg.dados_origem_dir}: {', '.join(em_falta)}")
    return [cfg.caminho_fonte(f) for f in FICHEIROS_FONTE]


if __name__ == "__main__":
    cfg = carregar_config()
    print("Origem:          ", cfg.origem.descricao())
    print("Origem (ETL lê): ", base_leitura_origem(cfg).descricao())
    print("Data Warehouse:  ", cfg.dw.descricao())
    print("Pasta dos dados: ", cfg.dados_origem_dir)
    print("Lista de supressão:", cfg.lista_supressao, "(existe)" if cfg.lista_supressao.exists() else "(ainda não existe)")
    for caminho in verificar_ficheiros_fonte(cfg):
        print(f"  ok  {caminho.name:28s} {caminho.stat().st_size:>12,d} bytes")
