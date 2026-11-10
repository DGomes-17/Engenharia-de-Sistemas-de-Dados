"""Avaliação dos alertas (decisão D-03): antecedência da deteção por produto e persistência dos alertas por atributo.

1. Funções puras (marcador `unitario`), com cenários construídos à mão:
   - curva de espera da regra sem modelo e antecedência equivalente de dois modelos;
   - precisão e cobertura dos alertas;
   - vendas fora da janela de 70 dias não contam;
   - a linha de base da persistência é a mesma do z-score;
   - um degrau persiste, um pico isolado não.
2. DW principal (marcador `integracao`), depois de
       python -m src.bootstrap.criar_dw --atualizar
       python -m src.main_analise --etapa todas --data-referencia 2020-02-24
   as tabelas ml.antecedencia_deteccao e ml.persistencia_alertas batem com os alertas guardados nos factos.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from src.analise.avaliacao_alertas import (acumulado_na_janela, curva_espera, curva_espera_por_corte, linha_de_base,
                                           persistencia_por_semana, resumo_antecedencia, resumo_persistencia)
from src.analise.deteccao_precoce import MODELOS
from src.analise.indicadores import _zscore_robusto
from src.config import carregar_config
from src.utils.bd import criar_engine

unitario, integracao = pytest.mark.unitario, pytest.mark.integracao
D = pd.Timedelta(days=1)


# ====================================================================== 1. funções puras
def _cenario_antecedencia():
    """Corte 2019-04-01, 20 produtos com origem a 2019-04-15; o top-10% real é {119, 120}.
    - 101..118: talões D1–14 de 5 a 22, depois 1 unidade nos dias ímpares da janela (35).
    - 119: talões D1–14 = 1, depois 3 unidades por dia (210).
    - 120: talões D1–14 = 1, nada até ao dia 50 e depois 10 unidades por dia (200).
    M_BOM ordena 119 e 120 no topo (precisão 1). M_FRACO repete a ordem dos talões D1–14 (precisão 0)."""
    corte, origem = pd.Timestamp("2019-04-01"), pd.Timestamp("2019-04-15")
    vendas = {p: [(k, 1) for k in range(1, 70, 2)] for p in range(101, 119)}
    vendas[119] = [(k, 3) for k in range(70)]
    vendas[120] = [(k, 10) for k in range(50, 70)]
    d14 = {**{p: p - 96 for p in range(101, 119)}, 119: 1, 120: 1}
    var = pd.DataFrame([(p, origem, origem + 69 * D, sum(u for _, u in v), d14[p] // 2, d14[p] - d14[p] // 2)
                        for p, v in vendas.items()],
                       columns=["produto_key", "data_origem", "data_fim_alvo", "alvo_d14_d84", "tal_d1_7", "tal_d8_14"])
    compras = [(p, origem + k * D, u) for p, v in vendas.items() for k, u in v]
    compras += [(119, origem - D, 50), (119, origem + 70 * D, 50)]             # fora da janela: não contam
    compras = pd.DataFrame(compras, columns=["produto_key", "dia", "unidades"]).assign(loja_key=1)
    y = var.set_index("produto_key")["alvo_d14_d84"]
    previsto = {"M_BOM": lambda p: 1000.0 if p in (119, 120) else float(p), "M_FRACO": lambda p: float(d14[p])}
    alertas = {"M_BOM": {101, 119, 120}, "M_FRACO": {101}}
    prev = pd.DataFrame([(m, p, corte, float(y[p]), previsto[m](p), "aceleracao_forte" if p in alertas[m] else "sem_alerta")
                         for m in previsto for p in vendas],
                        columns=["modelo_codigo", "produto_key", "data_corte", "valor_real", "valor_previsto",
                                 "classe_alerta"])
    return var, prev, compras


@unitario
def test_acumulado_so_conta_a_janela_de_70_dias():
    var, _, compras = _cenario_antecedencia()
    a = acumulado_na_janela(var, compras)
    assert list(a.columns) == list(range(1, 71))
    assert a.loc[119, 70] == 210 and a.loc[119, 1] == 3          # os 50 antes e depois da janela ficam de fora
    assert a.loc[120, 50] == 0 and a.loc[120, 51] == 10 and a.loc[120, 70] == 200
    assert (a[70] == var.set_index("produto_key")["alvo_d14_d84"].reindex(a.index)).all()


@unitario
def test_curva_de_espera_da_regra_sem_modelo():
    """Com 20 produtos, a regra marca os ~2 com mais unidades desde o lançamento. O 119 entra ao 8.º dia de espera
    (empatado com dois lentos: 1/3) e passa à frente ao 9.º (1/2); o 120 só entra ao 55.º (1)."""
    var, prev, compras = _cenario_antecedencia()
    por_corte = curva_espera_por_corte(var, prev, compras).set_index("dias_espera")["precisao"]
    assert len(por_corte) == 70 and por_corte[0] == 0
    assert por_corte[8] == pytest.approx(1 / 3) and por_corte[9] == 0.5 and por_corte[54] == 0.5 and por_corte[55] == 1
    curva = curva_espera(por_corte.reset_index().assign(data_corte=pd.Timestamp("2019-04-01")))
    assert list(curva.columns) == ["dias_espera", "n_cortes", "precisao_media"] and (curva["n_cortes"] == 1).all()


@unitario
def test_alertas_e_antecedencia_equivalente():
    var, prev, compras = _cenario_antecedencia()
    curva = curva_espera(curva_espera_por_corte(var, prev, compras))
    r = resumo_antecedencia(prev, curva).set_index("modelo_codigo")
    bom, fraco = r.loc["M_BOM"], r.loc["M_FRACO"]
    assert (bom["n_cortes"], bom["n_top10"], bom["n_alertas"], bom["n_verdadeiros"]) == (1, 2, 3, 2)
    assert bom["precisao_alertas"] == pytest.approx(2 / 3) and bom["cobertura_alertas"] == 1
    assert bom["prec_top10_modelo"] == 1 and bom["prec_top10_vendas_d14"] == 0
    assert bom["antecedencia_equivalente_dias"] == 55          # a regra só ordena tão bem ao fim de 55 dias de vendas
    assert (fraco["n_alertas"], fraco["n_verdadeiros"], fraco["precisao_alertas"], fraco["cobertura_alertas"]) == (1, 0, 0, 0)
    assert fraco["antecedencia_equivalente_dias"] == 0         # ordenar pelos talões D1–14 já iguala o modelo


@unitario
def test_linha_de_base_e_a_mesma_do_zscore():
    g = 0.05 * np.random.default_rng(11).standard_normal(120)
    g[[5, 40, 41]] = np.nan
    med, mad = linha_de_base(g)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(mad > 0, (g - med) / mad, np.nan)
    np.testing.assert_allclose(z, _zscore_robusto(pd.Series(g)).to_numpy(), equal_nan=True)


@unitario
def test_persistencia_distingue_um_degrau_de_um_pico():
    n = 90
    g = 0.02 * np.random.default_rng(7).standard_normal(n)              # ruído: o MAD não é 0
    g[60] += 1.0                                                         # pico isolado
    g[75:] += 1.0                                                        # degrau que se mantém
    semanas = pd.date_range("2017-01-02", periods=n, freq="7D")
    z = _zscore_robusto(pd.Series(g)).to_numpy()
    alerta = np.where(np.isnan(z), None, np.where(z >= 3, "subida_anomala", np.where(z <= -3, "queda_anomala", "normal")))
    ind = pd.DataFrame({"atributo_key": 7, "semana": semanas, "crescimento_homologo": g, "alerta": alerta})
    ps = persistencia_por_semana(ind).set_index("semana")
    assert ps.loc[semanas[60], "alerta"] == "subida_anomala" and ps.loc[semanas[60], "z_futuro"] < 1
    assert ps.loc[semanas[75], "alerta"] == "subida_anomala" and ps.loc[semanas[75], "z_futuro"] >= 1
    assert ps.loc[semanas[-4:], "z_futuro"].isna().all()                # as 4 semanas seguintes ainda não existem
    r = resumo_persistencia(ps.reset_index(), pd.Series({7: "cor"})).set_index(["tipo", "direcao"])
    sub = r.loc[("cor", "subida_anomala")]
    assert sub["n_alertas"] == (alerta == "subida_anomala").sum()
    assert sub["n_avaliaveis"] == sub["n_alertas"] - 4
    assert 1 <= sub["n_persistentes"] < sub["n_avaliaveis"]             # o degrau persiste, o pico não
    assert sub["lift"] == pytest.approx(sub["taxa_persistencia"] / sub["taxa_base"])
    assert r.loc[("todos", "subida_anomala"), "n_alertas"] == sub["n_alertas"]
    assert r.loc[("categoria", "subida_anomala"), "n_alertas"] == 0
    assert np.isnan(r.loc[("categoria", "subida_anomala"), "taxa_persistencia"])


# ====================================================================== 2. DW principal
@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(carregar_config().dw)
    yield engine
    engine.dispose()


def _df(engine, sql: str) -> pd.DataFrame:
    with engine.connect() as c:
        return pd.read_sql(text(sql), c)


@integracao
def test_antecedencia_no_dw_bate_com_os_alertas_do_facto(dw):
    ant = _df(dw, "SELECT * FROM ml.antecedencia_deteccao").set_index("modelo_codigo")
    assert set(ant.index) == {"P_INGENUO_CAT"} | set(MODELOS), "corra a etapa deteccao depois de criar_dw --atualizar"
    alertas = _df(dw, """
        SELECT m.codigo AS modelo_codigo, count(*) FILTER (WHERE f.classe_alerta = 'aceleracao_forte') AS n
        FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
        JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
        WHERE m.nivel = 'produto' AND f.valor_real IS NOT NULL AND extract(year FROM c.data) = 2019
        GROUP BY 1""").set_index("modelo_codigo")["n"]
    assert ant["n_alertas"].to_dict() == alertas.to_dict()
    assert (ant["n_cortes"] == 4).all() and ant["n_top10"].nunique() == 1       # a mesma coorte em todos os modelos
    prec = _df(dw, """SELECT modelo_codigo, avg(prec_top10) AS p FROM ml.avaliacao_deteccao
                      WHERE variante = 'oficial' GROUP BY 1""").set_index("modelo_codigo")["p"]
    assert ant["prec_top10_modelo"].to_numpy() == pytest.approx(prec.reindex(ant.index).to_numpy())
    curva = _df(dw, "SELECT * FROM ml.curva_espera_deteccao ORDER BY dias_espera")
    assert list(curva["dias_espera"]) == list(range(70)) and (curva["n_cortes"] == 4).all()
    assert (ant["prec_top10_vendas_d14"] == curva["precisao_media"].iloc[0]).all()
    assert ant["antecedencia_equivalente_dias"].between(0, 69).all()


@integracao
def test_persistencia_no_dw_bate_com_os_alertas_do_facto(dw):
    per = _df(dw, "SELECT * FROM ml.persistencia_alertas").set_index(["tipo", "direcao"])
    assert len(per) == 8, "corra a etapa tendencias depois de criar_dw --atualizar"
    contagem = _df(dw, """SELECT alerta, count(*) AS n FROM dw.fact_tendencia_atributo
                          WHERE alerta IN ('subida_anomala', 'queda_anomala') GROUP BY 1""").set_index("alerta")["n"]
    for direcao, n in contagem.items():
        assert per.loc[("todos", direcao), "n_alertas"] == n
        assert per.xs(direcao, level="direcao").drop("todos")["n_alertas"].sum() == n
    assert (per["n_persistentes"] <= per["n_avaliaveis"]).all()
