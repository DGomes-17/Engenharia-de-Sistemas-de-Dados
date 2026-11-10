"""Testes unitários das transformações do ETL dos factos internos (regras Q01–Q06), com dados sintéticos."""
from __future__ import annotations

import pandas as pd
import pytest

from src.etl.transforms.transform_compras import transformar_compras
from src.etl.transforms.transform_relatorio import transformar_relatorio
from src.etl.transforms.transform_reposicoes import transformar_reposicoes
from src.etl.transforms.validacoes import CLIENTES_ANOMALOS, agregado_por_semana, segunda_feira

pytestmark = pytest.mark.unitario
T = pd.Timestamp


# ====================================================================== validações comuns
def test_segunda_feira_da_semana_iso():
    datas = pd.Series(pd.to_datetime(["2019-10-28 10:00", "2019-11-03 23:59", "2019-11-04 00:00"]))  # seg, dom, seg
    assert list(segunda_feira(datas)) == [T("2019-10-28"), T("2019-10-28"), T("2019-11-04")]


def test_agregado_por_semana_e_caso_vazio():
    vazio = agregado_por_semana(pd.DataFrame({"d": pd.Series(dtype="datetime64[ns]"), "q": pd.Series(dtype="int64")}),
                                "d", "q")
    assert vazio.empty and "detalhe" in vazio.columns
    df = pd.DataFrame({"d": pd.to_datetime(["2020-02-24", "2020-02-26", "2020-03-02"]), "q": [1, 2, 5]})
    r = agregado_por_semana(df, "d", "q")
    assert list(r["semana_inicio"]) == ["2020-02-24", "2020-03-02"]
    assert list(r["linhas"]) == [2, 1] and list(r["unidades"]) == [3, 5]
    assert r.iloc[0]["detalhe"]["linhas"] == 2


# ====================================================================== talões (compra_cliente)
def _compras(linhas) -> pd.DataFrame:
    df = pd.DataFrame(linhas, columns=["linha_id", "cliente_id", "loja_id", "produto_id", "data_hora", "quantidade"])
    return df.astype({"linha_id": "int64", "cliente_id": "int64", "data_hora": "datetime64[ns]"})


def test_compras_duplicado_exato_fica_a_primeira_linha():                 # Q03
    hora = T("2019-05-01 10:00")
    r = transformar_compras(_compras([(2, 7, 1, 100, hora, 1), (1, 7, 1, 100, hora, 1), (3, 8, 1, 100, hora, 1)]))
    assert list(r.stg["linha_id"]) == [1, 3]
    q03 = next(p for p in r.problemas if p.regra == "Q03").registos
    assert list(q03["linha_id"]) == [2] and list(q03["duplicado_de"]) == [1]


def test_compras_indicadores_cliente_anomalo_desconhecido_e_fora_do_periodo():  # Q05, Q06
    anomalo = sorted(CLIENTES_ANOMALOS)[0]
    r = transformar_compras(_compras([(1, anomalo, 1, 100, T("2019-05-01"), 2), (2, anomalo, 1, 101, T("2019-05-02"), 3),
                                      (3, 0, 2, 100, T("2019-05-03"), 1), (4, 9, 2, 100, T("2020-02-24 08:00"), 4)]))
    s = r.stg.set_index("linha_id")
    assert s.loc[1, "cliente_anomalo"] and not s.loc[3, "cliente_anomalo"]
    assert s.loc[3, "cliente_desconhecido"] and s.loc[4, "fora_periodo"] and not s.loc[1, "fora_periodo"]
    assert r.contagens() == {"Q05": 1, "Q06": 1}                           # um registo por cliente e por semana
    q05 = next(p for p in r.problemas if p.regra == "Q05").registos.iloc[0]
    assert q05["linhas"] == 2 and q05["unidades"] == 5


def test_compras_incremento_vazio():
    r = transformar_compras(_compras([]))
    assert r.stg.empty and r.contagens() == {}


# ====================================================================== reposições
def _reposicoes(linhas) -> pd.DataFrame:
    return pd.DataFrame(linhas, columns=["reposicao_id", "produto_id", "loja_id", "semana_inicio", "ano_iso",
                                         "semana_iso", "quantidade"])


def test_reposicoes_chave_repetida_soma_as_quantidades():                 # Q04
    r = transformar_reposicoes(_reposicoes([(1, 100, 1, T("2019-10-28"), 2019, 44, 5),
                                            (2, 100, 1, T("2019-10-28"), 2019, 44, 3),
                                            (3, 101, 1, T("2019-10-28"), 2019, 44, 2)]))
    s = r.stg.set_index(["produto_id", "loja_id"])
    assert s.loc[(100, 1), "quantidade"] == 8 and s.loc[(100, 1), "n_linhas_origem"] == 2
    assert s.loc[(100, 1), "chave_duplicada"] and not s.loc[(101, 1), "chave_duplicada"]
    q04 = next(p for p in r.problemas if p.regra == "Q04").registos.iloc[0]
    assert q04["ano_semana_iso"] == "2019-W44" and q04["quantidade_somada"] == 8


def test_reposicoes_semana_incoerente_e_recusada():
    with pytest.raises(ValueError, match="incoerente"):
        transformar_reposicoes(_reposicoes([(1, 100, 1, T("2019-10-29"), 2019, 44, 5)]))   # terça-feira


def test_reposicoes_fora_do_periodo():                                     # Q06
    r = transformar_reposicoes(_reposicoes([(1, 100, 1, T("2020-02-24"), 2020, 9, 5)]))
    assert r.stg["fora_periodo"].all() and r.contagens() == {"Q06": 1}


# ====================================================================== relatório de vendas
def _relatorio(unidades, descontos):
    chave = {"produto_id": [100, 100], "loja_id": [1, 1], "semana_ciclo": [0, 1]}
    semanas = [T("2019-10-28"), T("2019-11-04")]
    vendas = pd.DataFrame({**chave, "semana_inicio": semanas, "unidades": unidades})
    descontos = pd.DataFrame({**chave, "semana_inicio": semanas, "desconto": descontos})
    precos = pd.DataFrame({"produto_id": [100], "loja_id": [1], "preco_normalizado": [0.4]})
    return vendas, descontos, precos


def test_relatorio_negativos_e_descontos_invalidos():                     # Q01, Q02
    r = transformar_relatorio(*_relatorio([-2, 5], [None, 1.2]))
    s = r.stg.set_index("semana_ciclo")
    assert s.loc[0, "unidades"] == -2 and s.loc[0, "unidades_validas"] == 0 and s.loc[0, "unidades_negativas"]
    assert s.loc[1, "unidades_validas"] == 5 and pd.isna(s.loc[1, "desconto"]) and s.loc[1, "desconto_em_falta"]
    q02 = next(p for p in r.problemas if p.regra == "Q02").registos
    assert sorted(q02["motivo"]) == ["em_falta", "fora_intervalo"]
    assert r.contagens() == {"Q01": 1, "Q02": 2}
    assert (r.stg["preco_normalizado"] == 0.4).all()


def test_relatorio_sem_desconto_correspondente_e_recusado():
    vendas, descontos, precos = _relatorio([1, 2], [0.1, 0.2])
    with pytest.raises(ValueError, match="sem desconto"):
        transformar_relatorio(vendas, descontos.iloc[:1], precos)
