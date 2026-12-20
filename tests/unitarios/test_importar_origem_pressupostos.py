"""Pressupostos estruturais da importação da origem (`importar_origem.validar_pressupostos`), com DataFrames
sintéticos: as fontes válidas passam e cada pressuposto partido aborta a importação com `PressupostoFalhou`, antes
de qualquer escrita na base. Cada caso parte um só pressuposto, para que retirar essa verificação o faça falhar."""
from __future__ import annotations

from types import SimpleNamespace

import pandas as pd
import pytest

from src.bootstrap.importar_origem import SEMANAS, PressupostoFalhou, ler_fontes, validar_pressupostos

pytestmark = pytest.mark.unitario

PARES = [(101, 1), (101, 2), (102, 1), (102, 2)]
ATRIBUTOS = {101: ("SS19", "long sleeve", "blue", "cotton", "AI2019/101.png"),
             102: ("AW19", "culottes", "black", "linen", "AI2019/102.png")}


def _fontes() -> dict[str, pd.DataFrame]:
    sales = pd.DataFrame({
        "indice_origem": range(len(PARES)),
        "external_code": [p for p, _ in PARES], "retail": [loja for _, loja in PARES],
        **{col: [ATRIBUTOS[p][i] for p, _ in PARES]
           for i, col in enumerate(["season", "category", "color", "fabric", "image_path"])},
        "release_date": ["2019-01-07", "2019-01-07", "2019-09-02", "2019-09-02"],
        "restock": [0, 1, 0, 0],
        **{s: [float(k), 0.0, 2.0, 1.0] for k, s in enumerate(SEMANAS)},
    })
    precos = pd.DataFrame({
        "external_code": [p for p, _ in PARES], "retail": [loja for _, loja in PARES],
        **{s: [0.0, 0.1, 0.2, 0.0] for s in SEMANAS},
        "price": [0.35, 0.35, 0.52, 0.52],
    })
    # semana 53 de 2020 existe (o ano ISO 2020 tem 53 semanas)
    reposicoes = pd.DataFrame({"external_code": [101, 102, 102], "retail": [2, 1, 2],
                               "week": [5, 53, 1], "year": [2019, 2020, 2020], "qty": [4, 2, 1]})
    taloes = pd.DataFrame({"customer": [7, 8], "retail": [1, 2], "external_code": [101, 102],
                           "data": ["2019-01-08 10:15:00", "2019-09-03 18:00:00"], "qty": [1, 2]})
    return {"sales": sales, "precos": precos, "reposicoes": reposicoes, "taloes": taloes}


def _mensagem(fontes) -> str:
    with pytest.raises(PressupostoFalhou) as erro:
        validar_pressupostos(fontes)
    return str(erro.value)


def test_fontes_validas_passam_sem_alterar_os_dados():
    fontes, originais = _fontes(), _fontes()
    assert validar_pressupostos(fontes) is None
    for nome, df in originais.items():
        pd.testing.assert_frame_equal(fontes[nome], df)


@pytest.mark.parametrize(("tabela", "coluna"), [("sales", "release_date"), ("sales", "11"), ("sales", "indice_origem"),
                                                ("precos", "price"), ("reposicoes", "week"), ("taloes", "data")])
def test_coluna_em_falta(tabela, coluna):
    fontes = _fontes()
    fontes[tabela] = fontes[tabela].drop(columns=coluna)
    assert _mensagem(fontes) == f"{tabela}: colunas em falta ['{coluna}']"


def _par_repetido(f):
    f["sales"] = pd.concat([f["sales"], f["sales"].iloc[[0]].assign(indice_origem=99)], ignore_index=True)


def _indice_repetido(f):
    f["sales"].loc[1, "indice_origem"] = 0


def _atributo_diferente_noutra_loja(f):
    f["sales"].loc[1, "color"] = "red"


def _semana_em_falta(f):
    f["sales"].loc[2, "7"] = float("nan")


def _semana_nao_inteira(f):
    f["sales"].loc[2, "7"] = 1.5


def _release_date_inexistente(f):
    f["sales"].loc[3, "release_date"] = "2019-02-30"


def _release_date_noutro_formato(f):
    f["sales"].loc[3, "release_date"] = "02/09/2019"


def _precos_par_repetido(f):
    f["precos"] = pd.concat([f["precos"], f["precos"].iloc[[0]]], ignore_index=True)


def _precos_par_de_outra_loja(f):
    f["precos"].loc[0, "retail"] = 9


def _talao_sem_hora(f):
    f["taloes"].loc[1, "data"] = "2019-09-03"


CASOS = [
    (_par_repetido, "sales.csv: pares produto x loja repetidos"),
    (_indice_repetido, "sales.csv: índice de origem repetido"),
    (_atributo_diferente_noutra_loja, "sales.csv: o mesmo produto tem atributos diferentes em lojas diferentes"),
    (_semana_em_falta, "sales.csv: semanas 0..11 com valores em falta ou não inteiros"),
    (_semana_nao_inteira, "sales.csv: semanas 0..11 com valores em falta ou não inteiros"),
    (_release_date_inexistente, "sales.csv: release_date inválida"),
    (_release_date_noutro_formato, "sales.csv: release_date inválida"),
    (_precos_par_repetido, "price_discount_series.csv: pares repetidos"),
    (_precos_par_de_outra_loja, "price_discount_series.csv: pares diferentes de sales.csv (1 a mais, 1 em falta)"),
    (_talao_sem_hora, "customer_data.csv: data inválida"),
]


@pytest.mark.parametrize(("partir", "esperado"), CASOS, ids=[partir.__name__.strip("_") for partir, _ in CASOS])
def test_cada_pressuposto_partido_aborta_com_a_sua_mensagem(partir, esperado):
    fontes = _fontes()
    partir(fontes)
    assert _mensagem(fontes) == esperado


def test_semana_iso_fora_de_1_a_53():
    fontes = _fontes()
    fontes["reposicoes"].loc[0, "week"] = 0
    assert _mensagem(fontes).startswith("restocks.csv: semana ISO fora de 1..53")


def test_semana_53_num_ano_iso_que_so_tem_52():
    fontes = _fontes()
    fontes["reposicoes"].loc[1, "year"] = 2019
    mensagem = _mensagem(fontes)
    assert mensagem.startswith("restocks.csv: semana ISO inexistente (") and "fora de 1..53" not in mensagem


def test_junta_as_falhas_de_varias_fontes_numa_so_mensagem():
    fontes = _fontes()
    _indice_repetido(fontes)
    _talao_sem_hora(fontes)
    assert _mensagem(fontes) == "sales.csv: índice de origem repetido; customer_data.csv: data inválida"


def _escrever_csv(pasta, fontes, indice_sem_nome=True):
    sales = fontes["sales"].set_index("indice_origem")
    sales.index.name = None if indice_sem_nome else "indice"
    sales.to_csv(pasta / "sales.csv")
    fontes["precos"].to_csv(pasta / "price_discount_series.csv", index=False)
    fontes["reposicoes"].to_csv(pasta / "restocks.csv", index=False)
    fontes["taloes"].to_csv(pasta / "customer_data.csv", index=False)
    return SimpleNamespace(caminho_fonte=lambda nome: pasta / nome)


def test_csv_sinteticos_lidos_e_validados(tmp_path):
    cfg = _escrever_csv(tmp_path, _fontes())
    fontes = ler_fontes(cfg)
    assert list(fontes["sales"]["indice_origem"]) == [0, 1, 2, 3]
    validar_pressupostos(fontes)


def test_sales_sem_a_coluna_de_indice_sem_nome(tmp_path):
    cfg = _escrever_csv(tmp_path, _fontes(), indice_sem_nome=False)
    with pytest.raises(PressupostoFalhou, match="esperava uma 1.ª coluna de índice sem nome, encontrei 'indice'"):
        ler_fontes(cfg)
