"""Transformações das dimensões (Fase 2).

Todas as funções são puras (recebem DataFrames, devolvem DataFrames) e não usam informação
posterior à data de referência: o calendário é conhecido antecipadamente, os atributos de
produto são dados mestre e a data de lançamento é a do primeiro evento já ocorrido.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

INICIO_CALENDARIO = date(2015, 1, 1)
FIM_CALENDARIO = date(2022, 12, 31)

# Curadoria manual, a priori (não depende dos dados): termos que em inglês se pesquisam
# sobretudo por outros motivos que não o tecido/atributo de moda.
TERMOS_AMBIGUOS = {"goose", "nice", "cloth", "technical", "fluid", "mutton", "scottish", "hron"}

NOMES_DIA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
NOMES_MES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
             "setembro", "outubro", "novembro", "dezembro"]
# Anotação ex-post, só descritiva (ver dim_data.periodo_extraordinario).
PERIODOS_EXTRAORDINARIOS = [(date(2020, 3, 9), date(2020, 5, 17), "COVID-19: confinamento nacional")]


def _pascoa(ano: int) -> date:
    """Domingo de Páscoa (algoritmo de Meeus/Jones/Butcher, calendário gregoriano)."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    mes = (h + l_ - 7 * m + 114) // 31
    dia = (h + l_ - 7 * m + 114) % 31 + 1
    return date(ano, mes, dia)


def feriados_italia(ano: int) -> dict[date, str]:
    fixos = {(1, 1): "Capodanno", (1, 6): "Epifania", (4, 25): "Festa della Liberazione",
             (5, 1): "Festa del Lavoro", (6, 2): "Festa della Repubblica", (8, 15): "Ferragosto",
             (11, 1): "Ognissanti", (12, 8): "Immacolata Concezione", (12, 25): "Natale",
             (12, 26): "Santo Stefano"}
    feriados = {date(ano, m, d): nome for (m, d), nome in fixos.items()}
    pascoa = _pascoa(ano)
    feriados[pascoa] = "Pasqua"
    feriados[pascoa + timedelta(days=1)] = "Lunedì dell'Angelo"
    return feriados


def periodo_saldos(d: date) -> str:
    """Calendário aproximado dos saldos em Itália (conhecido antecipadamente)."""
    if (d.month == 1 and d.day >= 5) or d.month == 2:
        return "inverno"
    primeiro_sabado_julho = date(d.year, 7, 1) + timedelta(days=(5 - date(d.year, 7, 1).weekday()) % 7)
    if primeiro_sabado_julho <= d <= date(d.year, 8, 31):
        return "verao"
    return "nenhum"


def gerar_calendario(inicio: date = INICIO_CALENDARIO, fim: date = FIM_CALENDARIO) -> pd.DataFrame:
    dias = pd.date_range(inicio, fim, freq="D")
    feriados: dict[date, str] = {}
    for ano in range(inicio.year, fim.year + 1):
        feriados.update(feriados_italia(ano))
    linhas = []
    for ts in dias:
        d = ts.date()
        iso = d.isocalendar()
        segunda = d - timedelta(days=d.weekday())
        extra = next((nome for a, b, nome in PERIODOS_EXTRAORDINARIOS if a <= d <= b), None)
        linhas.append({
            "data_key": d.year * 10000 + d.month * 100 + d.day,
            "data": d,
            "dia_semana_iso": iso.weekday,
            "nome_dia": NOMES_DIA[d.weekday()],
            "fim_de_semana": d.weekday() >= 5,
            "semana_iso": iso.week,
            "ano_iso": iso.year,
            "inicio_semana": segunda,
            "inicio_semana_key": segunda.year * 10000 + segunda.month * 100 + segunda.day,
            "dia_mes": d.day,
            "mes": d.month,
            "nome_mes": NOMES_MES[d.month - 1],
            "trimestre": (d.month - 1) // 3 + 1,
            "ano": d.year,
            "dia_ano": d.timetuple().tm_yday,
            "feriado_nacional": d in feriados,
            "nome_feriado": feriados.get(d),
            "periodo_saldos": periodo_saldos(d),
            "periodo_extraordinario": extra,
        })
    return pd.DataFrame(linhas)


def transformar_produtos(produtos: pd.DataFrame, marcos: pd.DataFrame) -> pd.DataFrame:
    """Prepara stg.produto. data_lancamento_ref = 1.ª reposição + 7 dias; senão 1.ª compra (C2)."""
    p = produtos.merge(marcos, on="produto_id", how="left", validate="one_to_one")
    p["tipo_estacao"] = p["estacao"].str[:2]
    p["ano_estacao"] = pd.to_numeric("20" + p["estacao"].str[2:4], errors="coerce").astype("Int16")
    por_reposicao = p["primeira_reposicao"] + pd.Timedelta(days=7)
    por_compra = p["primeira_compra"].dt.normalize()
    p["data_lancamento_ref"] = por_reposicao.where(p["primeira_reposicao"].notna(), por_compra)
    p["origem_data_lancamento"] = pd.Series(
        ["reposicao" if pd.notna(r) else ("primeira_compra" if pd.notna(c) else None)
         for r, c in zip(p["primeira_reposicao"], p["primeira_compra"])], index=p.index, dtype="object")
    return p[["produto_id", "estacao", "tipo_estacao", "ano_estacao", "categoria", "cor", "tecido",
              "atributos_conhecidos", "data_lancamento_ref", "origem_data_lancamento"]]


def transformar_atributos(stg_produto: pd.DataFrame) -> pd.DataFrame:
    """Valores distintos de categoria, cor e tecido (produtos com atributos conhecidos)."""
    partes = []
    for tipo, coluna in (("categoria", "categoria"), ("cor", "cor"), ("tecido", "tecido")):
        valores = sorted(stg_produto.loc[stg_produto["atributos_conhecidos"], coluna].dropna().unique())
        partes.append(pd.DataFrame({"tipo": tipo, "valor": valores}))
    a = pd.concat(partes, ignore_index=True)
    a["termo_pesquisa"] = a["valor"]          # os termos do Google Trends são os próprios valores
    a["termo_ambiguo"] = a["valor"].isin(TERMOS_AMBIGUOS)
    return a
