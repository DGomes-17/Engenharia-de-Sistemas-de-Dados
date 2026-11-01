"""Regras de qualidade aplicadas pelo ETL dos factos internos (catálogo ctl.regra_qualidade).

Cada transformação devolve, além dos dados para stg, uma lista de `Problema`: o código da regra,
os registos afetados e as colunas que formam a chave estável na quarentena (decisão I29).

| Regra | Fonte                   | Ação      | Tratamento no ETL                                              |
|-------|-------------------------|-----------|----------------------------------------------------------------|
| Q01   | venda_semanal_relatorio | sinalizar | unidades líquidas mantidas; unidades válidas = max(0, u)       |
| Q02   | desconto_semanal        | sinalizar | desconto NULL (em falta ou fora de [0, 1)) + indicador        |
| Q03   | compra_cliente          | rejeitar  | duplicado exato: fica a 1.ª linha; as restantes não entram     |
| Q04   | reposicao               | corrigir  | chave produto/loja/semana repetida: quantidades somadas       |
| Q05   | compra_cliente          | sinalizar | cliente anómalo: indicador; um registo por cliente            |
| Q06   | compra_cliente, reposicao | sinalizar | data >= 2020-02-24: indicador; um registo por semana          |
| Q08   | todas                   | rejeitar  | chave sem correspondência numa dimensão: não entra (main_etl)  |

Q05 e Q06 afetam dezenas de milhares de linhas: o indicador fica em cada linha do facto e a
quarentena guarda um registo agregado (por cliente / por semana), com o detalhe de cada deteção.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

import pandas as pd

# Início do período fora de análise (quebra COVID; os modelos usam dados até 2020-02-23) — Q06
INICIO_FORA_PERIODO = pd.Timestamp(date(2020, 2, 24))

# Q05 — clientes com volume incompatível com uma pessoa (identificados na análise exploratória;
# lista fechada e documentada em docs/decisoes.md e docs/fase3_factos.md)
CLIENTES_ANOMALOS = frozenset({170903, 171118, 171119})

# Cliente 0: identificador desconhecido (mantém-se, com indicador)
CLIENTE_DESCONHECIDO = 0

# Intervalo válido do desconto (fração)
DESCONTO_MIN, DESCONTO_MAX_EXCLUSIVO = 0.0, 1.0


@dataclass
class Problema:
    regra: str
    registos: pd.DataFrame
    colunas_chave: list[str]
    coluna_detalhe: str | None = None


@dataclass
class ResultadoTransformacao:
    stg: pd.DataFrame
    problemas: list[Problema] = field(default_factory=list)

    def contagens(self) -> dict[str, int]:
        return {p.regra: len(p.registos) for p in self.problemas if not p.registos.empty}


def segunda_feira(datas: pd.Series) -> pd.Series:
    """Segunda-feira da semana ISO de cada data."""
    normalizadas = datas.dt.normalize()
    return normalizadas - pd.to_timedelta(normalizadas.dt.day_of_week, unit="D")


def agregado_por_semana(df: pd.DataFrame, coluna_data: str, coluna_qtd: str) -> pd.DataFrame:
    """Um registo por semana (segunda-feira) com linhas, unidades e intervalo de datas — usado em Q06."""
    if df.empty:
        return pd.DataFrame(columns=["semana_inicio", "linhas", "unidades", "primeira", "ultima", "detalhe"])
    g = df.assign(semana_inicio=segunda_feira(df[coluna_data])).groupby("semana_inicio")
    resumo = pd.DataFrame({
        "linhas": g.size(),
        "unidades": g[coluna_qtd].sum(),
        "primeira": g[coluna_data].min(),
        "ultima": g[coluna_data].max(),
    }).reset_index()
    resumo["semana_inicio"] = resumo["semana_inicio"].dt.strftime("%Y-%m-%d")
    resumo["primeira"] = resumo["primeira"].astype(str)
    resumo["ultima"] = resumo["ultima"].astype(str)
    resumo["detalhe"] = resumo[["linhas", "unidades", "primeira", "ultima"]].to_dict("records")
    return resumo
