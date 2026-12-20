"""P-08 (RM7, ADR-0025): dw.vw_monitorizacao_modelo no DW PRINCIPAL, só leitura.

Verificações fixadas no pré-registo (docs/ideias.md, P-08, «Implementação e verificação»). Precisam do script 18
aplicado ao DW (python -m src.bootstrap.criar_dw --atualizar); até lá, os dois primeiros testes falham:
  * a vista é igual a um recálculo em pandas a partir de dw.fact_previsao (diferença ≤ 1e-9);
  * há 2 538 janelas de 2019, 102 de transição e 84 do período seguinte;
  * as somas por origem do recálculo, juntas por período, dão o mae e o mae_b0_puro de ml.comparacao_atributo
    (≤ 1e-9): o recálculo emparelha as linhas como a avaliação publicada.
Os testes comparam a vista com o recálculo e não calculam as frações de janelas assinaladas (a leitura segue a regra da
P-08 e publica-se à parte). Cada consulta corre numa transação só de leitura.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from src.config import carregar_config
from src.utils.bd import criar_engine

pytestmark = pytest.mark.integracao
CFG = carregar_config()
FRONTEIRA = pd.Timestamp("2019-12-16")                    # última origem do período «2019» (script 10)
SERIE = ["tipo", "codigo", "horizonte"]


def ler(engine, sql: str) -> pd.DataFrame:
    with engine.connect() as c:
        c.execute(text("SET TRANSACTION READ ONLY"))
        r = c.execute(text(sql))
        return pd.DataFrame(r.all(), columns=list(r.keys()))


@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(CFG.dw)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def por_origem(dw) -> pd.DataFrame:
    """Soma dos erros do modelo e do sazonal ingénuo nas mesmas linhas (atributo, origem, semana-alvo), por origem."""
    d = ler(dw, """
        SELECT m.nivel AS tipo, m.codigo, f.horizonte_semanas AS horizonte, o.data AS origem, f.atributo_key,
               f.data_alvo_inicio_key AS alvo, abs(f.valor_previsto - f.valor_real) AS erro
        FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
        JOIN dw.dim_data o ON o.data_key = f.data_origem_key
        WHERE m.nivel <> 'produto' AND f.valor_real IS NOT NULL""")
    d["origem"] = pd.to_datetime(d["origem"])
    linha = ["tipo", "horizonte", "atributo_key", "origem", "alvo"]
    pares = d[d["codigo"] != "A_B0_PURO"].merge(d[d["codigo"] == "A_B0_PURO"][linha + ["erro"]], on=linha,
                                                suffixes=("", "_b0"))
    return (pares.groupby(SERIE + ["origem"])
            .agg(soma=("erro", "sum"), soma_b0=("erro_b0", "sum"), n=("erro", "size")).reset_index())


@pytest.fixture(scope="module")
def vista(dw) -> pd.DataFrame:
    with dw.connect() as c:
        if c.execute(text("SELECT to_regclass('dw.vw_monitorizacao_modelo')")).scalar() is None:
            pytest.fail(f"dw.vw_monitorizacao_modelo não existe em '{CFG.dw.nome}': aplique o script 18 com "
                        "python -m src.bootstrap.criar_dw --atualizar.")
    v = ler(dw, """SELECT tipo, modelo_codigo AS codigo, horizonte, origem_inicial, origem_final, n_origens, n, mae,
                          mae_b0_puro, deriva, periodo FROM dw.vw_monitorizacao_modelo""")
    v[["origem_inicial", "origem_final"]] = v[["origem_inicial", "origem_final"]].apply(pd.to_datetime)
    return v


def _janelas(por_origem: pd.DataFrame) -> pd.DataFrame:
    """Regra da P-08: em cada série, a janela que termina na origem k junta as origens k-3 a k (só janelas completas);
    MAE = soma dos erros de todas as linhas da janela ÷ número de linhas."""
    linhas = []
    for (tipo, codigo, h), s in por_origem.sort_values("origem").groupby(SERIE):
        for k in range(3, len(s)):
            j = s.iloc[k - 3:k + 1]
            inicial, final, n = j["origem"].iloc[0], j["origem"].iloc[-1], int(j["n"].sum())
            linhas.append(dict(tipo=tipo, codigo=codigo, horizonte=h, origem_inicial=inicial, origem_final=final, n=n,
                               mae=j["soma"].sum() / n, mae_b0_puro=j["soma_b0"].sum() / n,
                               periodo="2019" if final <= FRONTEIRA else
                               "2019-12-23_a_2020-02" if inicial > FRONTEIRA else "transição"))
    return pd.DataFrame(linhas)


def test_vista_igual_ao_recalculo_em_pandas(vista, por_origem):
    esperado = _janelas(por_origem)
    m = vista.merge(esperado, on=SERIE + ["origem_final"], how="outer", suffixes=("", "_py"), indicator=True)
    assert (m["_merge"] == "both").all(), m.loc[m["_merge"] != "both", SERIE + ["origem_final", "_merge"]].head()
    assert set(m["n_origens"]) == {4}
    for col in ("origem_inicial", "n", "periodo"):
        assert (m[col] == m[f"{col}_py"]).all(), col
    for col in ("mae", "mae_b0_puro"):
        assert np.allclose(m[col].astype(float), m[f"{col}_py"], atol=1e-9, rtol=0), col
    # a marca só se compara fora dos empates numéricos (a ordem das somas difere entre o SQL e o pandas)
    claro = (m["mae_py"] - m["mae_b0_puro_py"]).abs() > 1e-12
    assert (m.loc[claro, "deriva"] == (m.loc[claro, "mae_py"] >= m.loc[claro, "mae_b0_puro_py"])).all()


def test_contagens_de_janelas_por_periodo(vista):
    assert vista.groupby("periodo").size().to_dict() == {"2019": 2538, "transição": 102, "2019-12-23_a_2020-02": 84}
    assert vista.groupby(SERIE).ngroups == 54                  # 6 modelos x 3 tipos x 3 horizontes


def test_somas_por_origem_dao_a_comparacao_publicada(dw, por_origem):
    p = por_origem.assign(periodo=np.where(por_origem["origem"] <= FRONTEIRA, "2019", "2019-12-23_a_2020-02"))
    agregado = p.groupby(SERIE + ["periodo"]).agg(soma=("soma", "sum"), soma_b0=("soma_b0", "sum"),
                                                  n=("n", "sum")).reset_index()
    publicado = ler(dw, """SELECT tipo, modelo_codigo AS codigo, horizonte, periodo, n, mae, mae_b0_puro
                           FROM ml.comparacao_atributo WHERE modelo_codigo <> 'A_B0_PURO'""")
    m = publicado.merge(agregado, on=SERIE + ["periodo"], how="outer", indicator=True)
    assert (m["_merge"] == "both").all() and len(m) == 108     # 54 séries x 2 períodos
    assert (m["n_x"] == m["n_y"]).all()
    assert np.allclose(m["mae"], m["soma"] / m["n_y"], atol=1e-9, rtol=0)
    assert np.allclose(m["mae_b0_puro"], m["soma_b0"] / m["n_y"], atol=1e-9, rtol=0)
