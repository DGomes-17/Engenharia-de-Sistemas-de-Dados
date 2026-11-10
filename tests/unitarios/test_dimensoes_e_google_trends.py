"""Testes unitários das dimensões (calendário, feriados, saldos, produtos, atributos) e do Google Trends."""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from src.etl.transforms.transform_dimensoes import (feriados_italia, gerar_calendario, periodo_saldos,
                                                    transformar_atributos, transformar_produtos)
from src.etl.transforms.transform_gtrends import motivo_invalido, qualidade_series, transformar_interesse

pytestmark = pytest.mark.unitario
T = pd.Timestamp


# ====================================================================== calendário
def test_feriados_moveis_e_fixos():
    f = feriados_italia(2019)
    assert f[date(2019, 4, 21)] == "Pasqua" and f[date(2019, 4, 22)] == "Lunedì dell'Angelo"
    assert f[date(2019, 12, 8)] == "Immacolata Concezione" and len(f) == 12
    assert date(2020, 4, 12) in feriados_italia(2020)                     # Páscoa de 2020


@pytest.mark.parametrize("dia, esperado", [
    (date(2019, 1, 4), "nenhum"), (date(2019, 1, 5), "inverno"), (date(2019, 2, 28), "inverno"),
    (date(2019, 7, 5), "nenhum"), (date(2019, 7, 6), "verao"),            # 1.º sábado de julho de 2019
    (date(2019, 8, 31), "verao"), (date(2019, 9, 1), "nenhum"),
])
def test_periodo_de_saldos(dia, esperado):
    assert periodo_saldos(dia) == esperado


def test_calendario_semana_iso_chaves_e_feriados():
    c = gerar_calendario(date(2019, 12, 30), date(2020, 1, 5))
    assert len(c) == 7 and set(c["inicio_semana"]) == {date(2019, 12, 30)}
    assert set(c["ano_iso"]) == {2020} and set(c["semana_iso"]) == {1}   # 30/12/2019 já é da semana 1 de 2020
    assert c["data_key"].iloc[0] == 20191230 and c["inicio_semana_key"].iloc[-1] == 20191230
    assert c["fim_de_semana"].sum() == 2
    assert c.loc[c["data"] == date(2020, 1, 1), "nome_feriado"].item() == "Capodanno"


# ====================================================================== produtos e atributos
def test_data_de_lancamento_pela_reposicao_ou_pela_compra():
    produtos = pd.DataFrame({"produto_id": [1, 2, 3], "estacao": ["SS19", "AW18", "SS20"],
                             "categoria": ["a", "b", None], "cor": ["x", "y", None], "tecido": ["t", "u", None],
                             "atributos_conhecidos": [True, True, False]})
    marcos = pd.DataFrame({"produto_id": [1, 2, 3],
                           "primeira_reposicao": [T("2019-01-07"), pd.NaT, pd.NaT],
                           "primeira_compra": [T("2019-01-20 15:00"), T("2018-09-03 10:00"), pd.NaT]})
    p = transformar_produtos(produtos, marcos).set_index("produto_id")
    assert p.loc[1, "data_lancamento_ref"] == T("2019-01-14") and p.loc[1, "origem_data_lancamento"] == "reposicao"
    assert p.loc[2, "data_lancamento_ref"] == T("2018-09-03") and p.loc[2, "origem_data_lancamento"] == "primeira_compra"
    assert pd.isna(p.loc[3, "data_lancamento_ref"]) and p.loc[3, "origem_data_lancamento"] is None
    assert p.loc[1, "tipo_estacao"] == "SS" and p.loc[2, "ano_estacao"] == 2018


def test_atributos_so_dos_produtos_conhecidos_e_termos_ambiguos():
    stg = pd.DataFrame({"categoria": ["dress", "dress", "coat"], "cor": ["blue", "red", "x"],
                        "tecido": ["cotton", "goose", "lana"], "atributos_conhecidos": [True, True, False]})
    a = transformar_atributos(stg)
    assert set(map(tuple, a[["tipo", "valor"]].to_numpy())) == {
        ("categoria", "dress"), ("cor", "blue"), ("cor", "red"), ("tecido", "cotton"), ("tecido", "goose")}
    assert a.set_index("valor").loc["goose", "termo_ambiguo"] and (a["termo_pesquisa"] == a["valor"]).all()


# ====================================================================== Google Trends
def test_motivo_dos_valores_invalidos():
    m = motivo_invalido(pd.Series([0, 50, 100, -1, None, 101, -5], dtype="float64"))
    assert m.iloc[:3].isna().all()                                        # 0, 50 e 100 são válidos (motivo nulo)
    assert list(m.iloc[3:]) == ["indisponivel_-1", "vazio", "fora_intervalo", "fora_intervalo"]


def test_zero_e_um_valor_real_e_invalidos_ficam_nulos_com_um_registo_por_termo():   # Q09
    longo = pd.DataFrame({"termo": ["a", "a", "a", "b"],
                          "semana": pd.to_datetime(["2019-01-07", "2019-01-14", "2019-01-21", "2019-01-07"]),
                          "valor": [0.0, -1.0, 150.0, 30.0]})
    r = transformar_interesse(longo)
    s = r.stg.set_index(["termo", "semana"])
    assert s.loc[("a", T("2019-01-07")), "indice_interesse"] == 0 and not s.loc[("a", T("2019-01-07")), "valor_em_falta"]
    assert s["valor_em_falta"].sum() == 2 and s["indice_interesse"].isna().sum() == 2
    q09 = r.problemas[0].registos
    assert list(q09["termo"]) == ["a"] and q09.iloc[0]["detalhe"]["motivos"] == {"fora_intervalo": 1, "indisponivel_-1": 1}


@pytest.mark.parametrize("valores, qualidade", [([0, 0, 1], "esparsa"), ([0, 1, 2, 0], "valida"),
                                                ([None, None], "em_falta")])
def test_qualidade_das_series(valores, qualidade):                        # Q10: mais de 50 % de zeros
    q = qualidade_series(pd.DataFrame({"termo": "t", "indice_interesse": pd.Series(valores, dtype="float64")}))
    assert q.iloc[0]["qualidade_gt"] == qualidade
