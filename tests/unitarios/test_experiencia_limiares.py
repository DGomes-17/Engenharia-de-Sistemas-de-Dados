"""Experiência descritiva P-11 (E33): curva de limiares dos alertas, com dados sintéticos.

Verifica as três provas pedidas no pré-registo (docs/ideias.md, P-11): o número de alertas não cresce com L; um caso
construído em que o percentil e o quantil divergem junto ao P90; e L = 3 dá a classificação de indicadores.py. Verifica
também que a linha «P90 oficial» e a curva do atributo em L = 3 reproduzem as funções publicadas, a cobertura semanal,
os quase-alertas, as regras de leitura fixadas e o formato dos CSV.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.analise import deteccao_precoce, indicadores
from src.analise import experiencia_limiares as el
from src.analise.avaliacao_alertas import persistencia_por_semana, resumo_antecedencia, resumo_persistencia
from src.analise.indicadores import _zscore_robusto, calcular_indicadores

pytestmark = pytest.mark.unitario
SEMANAS = pd.date_range("2017-01-02", periods=130, freq="7D")
DIARIO_VAZIO = pd.DataFrame({"atributo_key": pd.Series(dtype="int64"), "dia": pd.Series(dtype="datetime64[ns]"),
                             "unidades": pd.Series(dtype="float64")})
GT_VAZIO = pd.DataFrame({"atributo_key": pd.Series(dtype="int64"), "semana": pd.Series(dtype="datetime64[ns]"),
                         "indice_interesse": pd.Series(dtype="float64")})


# ====================================================================== atributo: classificação
def _semanal() -> pd.DataFrame:
    """Dois atributos, 130 semanas, com picos e quedas de vários tamanhos depois da semana 78 (z já definido)."""
    rng = np.random.default_rng(7)
    partes = []
    for chave in (1, 2):
        unidades = 80 + rng.integers(-10, 11, len(SEMANAS))
        for semana, valor in ((85, 400), (90, 130), (95, 0), (100, 115), (104, 45), (110, 300), (118, 20)):
            unidades[semana + chave] = valor
        partes.append(pd.DataFrame({"atributo_key": chave, "semana": SEMANAS, "pares_ativos": 40, "unidades": unidades}))
    return pd.concat(partes, ignore_index=True)


def _indicadores() -> pd.DataFrame:
    return calcular_indicadores(_semanal(), DIARIO_VAZIO, GT_VAZIO, SEMANAS[-1] + pd.Timedelta(weeks=1))


def _iguais(a: pd.Series, b: pd.Series) -> bool:
    a, b = pd.Series(a, dtype=object).reset_index(drop=True), pd.Series(b, dtype=object).reset_index(drop=True)
    return bool(((a == b) | (a.isna() & b.isna())).all())


def test_l3_da_a_classificacao_de_indicadores():
    ind = _indicadores()
    assert {"subida_anomala", "queda_anomala", "normal"} <= set(ind["alerta"].dropna())
    assert _iguais(el.classificar_z(ind["zscore_anomalia"], 3.0), ind["alerta"])
    assert el.classificar_z(ind["zscore_anomalia"], 3.0).isna().sum() == ind["zscore_anomalia"].isna().sum()


@pytest.mark.parametrize("limiar", el.LIMIARES_Z)
def test_classificacao_e_a_regra_de_indicadores_com_l_no_lugar_de_3(monkeypatch, limiar):
    monkeypatch.setattr(indicadores, "LIMIAR_Z", limiar)
    ind = _indicadores()
    assert _iguais(el.classificar_z(ind["zscore_anomalia"], limiar), ind["alerta"])


def test_classificacao_nos_limites():
    z = pd.Series([np.nan, -3.5, -3.0, -2.9999, 0.0, 2.9999, 3.0, 3.5])
    assert list(el.classificar_z(z, 3.0).iloc[1:]) == ["queda_anomala", "queda_anomala", "normal", "normal", "normal",
                                                        "subida_anomala", "subida_anomala"]
    assert pd.isna(el.classificar_z(z, 3.0).iloc[0])


def test_quase_alertas_nos_limites():
    z = pd.Series([np.nan, -3.2, -3.0, -2.5, -2.0, -1.99, 0.0, 1.99, 2.0, 2.99, 3.0, 4.0])
    q = el.classificar_quase_alerta(z, 2.0, 3.0)
    esperado = [None, None, None, "queda_anomala", "queda_anomala", "normal", "normal", "normal", "subida_anomala",
                "subida_anomala", None, None]
    assert _iguais(q, pd.Series(esperado, dtype=object))


# ====================================================================== atributo: curva e quase-alertas
def _ind_sintetico() -> tuple[pd.DataFrame, pd.Series]:
    """Três atributos (um por tipo) com crescimento em passeio aleatório e o z da regra de indicadores.py."""
    rng = np.random.default_rng(11)
    partes = []
    for chave in (1, 2, 3):
        g = pd.Series(np.cumsum(rng.normal(0, 0.3, len(SEMANAS))) * 0.3 + rng.normal(0, 0.2, len(SEMANAS)),
                      index=SEMANAS)
        g.iloc[:10] = np.nan
        z = _zscore_robusto(g)
        partes.append(pd.DataFrame({"atributo_key": chave, "semana": SEMANAS, "crescimento_homologo": g.to_numpy(),
                                    "zscore_anomalia": z.to_numpy()}))
    ind = pd.concat(partes, ignore_index=True)
    ind["alerta"] = el.classificar_z(ind["zscore_anomalia"], 3.0)
    return ind, pd.Series({1: "categoria", 2: "cor", 3: "tecido"})


def test_numero_de_alertas_nao_cresce_com_l():
    ind, tipos = _ind_sintetico()
    curva = el.curva_atributo(ind, tipos)
    assert sorted(curva["limiar_z"].unique()) == list(el.LIMIARES_Z)
    for (_, _), g in curva.groupby(["tipo", "direcao"]):
        n = g.sort_values("limiar_z")["n_alertas"].to_numpy()
        assert (np.diff(n) <= 0).all()
    total = curva[curva["tipo"] == "todos"].groupby("limiar_z")["n_alertas"].sum().sort_index().to_numpy()
    assert total[0] > total[-1]                       # a grelha mexe mesmo no número de alertas


def test_curva_em_l3_reproduz_as_funcoes_publicadas():
    ind, tipos = _ind_sintetico()
    curva = el.curva_atributo(ind, tipos)
    l3 = curva[curva["limiar_z"] == 3.0].reset_index(drop=True)
    publicada = resumo_persistencia(persistencia_por_semana(ind), tipos)
    pd.testing.assert_frame_equal(l3[publicada.columns], publicada, check_dtype=False)


def test_quase_alertas_excluem_z_altos_mas_mantem_a_serie():
    ind, tipos = _ind_sintetico()
    q = el.quase_alertas(ind, tipos)
    assert (q["grupo"] == "quase_alerta").all() and q["cobertura_semanal"].isna().all()
    z = ind["zscore_anomalia"]
    n_sub = int(((z >= 2) & (z < 3)).sum())
    assert q.set_index(["tipo", "direcao"]).loc[("todos", "subida_anomala"), "n_alertas"] == n_sub
    # as semanas com |z| >= 3 saem da comparação, mas o seu crescimento continua na linha de base dos outros
    rotulos = ind.assign(alerta=el.classificar_quase_alerta(z, 2.0, 3.0))
    esperado = resumo_persistencia(persistencia_por_semana(rotulos), tipos)
    pd.testing.assert_frame_equal(q[esperado.columns].reset_index(drop=True), esperado, check_dtype=False)


def test_cobertura_semanal():
    por_semana = pd.DataFrame({
        "atributo_key": 1, "semana": pd.date_range("2019-01-07", periods=7, freq="7D"),
        "alerta": ["subida_anomala", "subida_anomala", "normal", "normal", "queda_anomala", "queda_anomala", "normal"],
        "z_futuro": [1.5, 0.5, 1.2, -1.5, -2.0, 1.1, np.nan]})
    cob = el.cobertura_semanal(por_semana, pd.Series({1: "cor"})).set_index(["tipo", "direcao"])
    assert cob.loc[("todos", "subida_anomala"), "n_semanas_alvo"] == 3        # 1,5; 1,2; 1,1
    assert cob.loc[("todos", "subida_anomala"), "cobertura_semanal"] == pytest.approx(1 / 3)
    assert cob.loc[("todos", "queda_anomala"), "n_semanas_alvo"] == 2         # -1,5; -2,0
    assert cob.loc[("todos", "queda_anomala"), "cobertura_semanal"] == pytest.approx(1 / 2)
    assert cob.loc[("cor", "subida_anomala"), "n_semanas_alvo"] == 3
    assert cob.loc[("categoria", "subida_anomala"), "n_semanas_alvo"] == 0
    assert np.isnan(cob.loc[("categoria", "subida_anomala"), "cobertura_semanal"])


def test_cobertura_semanal_conta_o_desvio_de_exatamente_1_mad():
    """O alvo é um desvio >= 1 MAD (como a persistência em resumo_persistencia): z_futuro = ±1 entra no denominador."""
    por_semana = pd.DataFrame({
        "atributo_key": 1, "semana": pd.date_range("2019-01-07", periods=4, freq="7D"),
        "alerta": ["subida_anomala", "normal", "queda_anomala", "normal"], "z_futuro": [1.0, 0.99, -1.0, -0.99]})
    cob = el.cobertura_semanal(por_semana, pd.Series({1: "cor"})).set_index(["tipo", "direcao"])
    for direcao in ("subida_anomala", "queda_anomala"):
        assert cob.loc[("todos", direcao), "n_semanas_alvo"] == 1
        assert cob.loc[("todos", direcao), "cobertura_semanal"] == 1.0


# ====================================================================== produto
def _previsoes(semente: int = 5) -> pd.DataFrame:
    """Dois cortes, dois modelos, 60 e 40 produtos; percentil e classe como em deteccao_precoce (referência sintética)."""
    rng = np.random.default_rng(semente)
    partes = []
    for corte, n in ((pd.Timestamp("2019-01-01"), 60), (pd.Timestamp("2019-04-01"), 40)):
        real = rng.gamma(2.0, 30.0, n)
        for modelo, ruido in (("P_M0", 1.0), ("P_M2_TALOES", 0.3)):
            prev = real * np.exp(rng.normal(0, ruido, n))
            referencia = real.mean() * np.exp(rng.normal(0, 1.0, 200))
            limiar = float(np.quantile(referencia, deteccao_precoce.PERCENTIL_ALERTA))
            partes.append(pd.DataFrame({
                "modelo_codigo": modelo, "produto_key": np.arange(n), "data_corte": corte, "valor_previsto": prev,
                "valor_real": real, "percentil_previsto": deteccao_precoce._percentil(referencia, prev),
                "classe_alerta": np.where(prev >= limiar, "aceleracao_forte", "sem_alerta")}))
    return pd.concat(partes, ignore_index=True)


def test_linha_p90_oficial_reproduz_resumo_antecedencia():
    prev = _previsoes()
    curva = el.curva_produto(prev)
    oficial = curva[curva["regra"] == "classe_alerta"].set_index("modelo_codigo")
    publicada = resumo_antecedencia(prev, pd.DataFrame({"dias_espera": [0], "precisao_media": [0.0]})) \
        .set_index("modelo_codigo")
    for col in ("n_cortes", "n_top10", "n_alertas", "n_verdadeiros", "precisao_alertas", "cobertura_alertas"):
        assert oficial[col].to_dict() == pytest.approx(publicada[col].to_dict()), col


def test_curva_produto_conta_e_agrega_os_cortes():
    prev = _previsoes()
    curva = el.curva_produto(prev)
    assert len(curva) == 2 * (len(el.LIMIARES_PRODUTO) + 1)
    linha = curva[(curva["modelo_codigo"] == "P_M2_TALOES") & (curva["regra"] == "percentil_previsto")
                  & (curva["limiar"] == 0.85)].iloc[0]
    g = prev[prev["modelo_codigo"] == "P_M2_TALOES"]
    top = g.groupby("data_corte")["valor_real"].transform(lambda s: s >= s.quantile(0.9))
    alerta = g["percentil_previsto"] >= 0.85
    assert linha["n_produtos"] == 100 and linha["n_top10"] == int(top.sum())
    assert linha["n_alertas"] == int(alerta.sum()) and linha["n_verdadeiros"] == int((alerta & top).sum())
    assert linha["precisao_alertas"] == pytest.approx((alerta & top).sum() / alerta.sum())
    assert linha["cobertura_alertas"] == pytest.approx((alerta & top).sum() / top.sum())
    assert linha["prop_marcados"] == pytest.approx(alerta.mean())
    por_corte = alerta.groupby(g["data_corte"]).mean()
    assert linha["prop_marcados_min_corte"] == pytest.approx(por_corte.min())
    assert linha["prop_marcados_max_corte"] == pytest.approx(por_corte.max())
    # o alvo fica fixo: o top-10% real não depende do limiar
    assert curva.groupby("modelo_codigo")["n_top10"].nunique().eq(1).all()
    # mais limiar, menos (ou os mesmos) alertas
    for _, gm in curva[curva["regra"] == "percentil_previsto"].groupby("modelo_codigo"):
        assert (np.diff(gm.sort_values("limiar")["n_alertas"].to_numpy()) <= 0).all()


def test_minimo_e_maximo_por_corte_da_precisao_e_da_cobertura():
    """O mínimo e o máximo por corte (decisão 1) da precisão (vp ÷ alertas do corte) e da cobertura (vp ÷ top-10 % do
    corte), em todos os limiares e modelos."""
    prev = _previsoes()
    p = el.com_alvo(prev)
    curva = el.curva_produto(prev)
    for linha in curva[curva["regra"] == "percentil_previsto"].itertuples():
        g = p[p["modelo_codigo"] == linha.modelo_codigo]
        alerta = g["percentil_previsto"] >= linha.limiar
        vp = (alerta & g["top10"]).groupby(g["data_corte"]).sum()
        precisao = (vp / alerta.groupby(g["data_corte"]).sum().replace(0, np.nan)).dropna()
        cobertura = vp / g["top10"].groupby(g["data_corte"]).sum()
        assert linha.precisao_min_corte == pytest.approx(precisao.min(), nan_ok=True)   # sem alertas: indefinida
        assert linha.precisao_max_corte == pytest.approx(precisao.max(), nan_ok=True)
        assert linha.cobertura_min_corte == pytest.approx(cobertura.min())
        assert linha.cobertura_max_corte == pytest.approx(cobertura.max())
    # os cortes diferem em pelo menos uma linha, para o teste distinguir o mínimo do máximo
    assert (curva["precisao_min_corte"] < curva["precisao_max_corte"]).any()
    assert (curva["cobertura_min_corte"] < curva["cobertura_max_corte"]).any()


def test_alvo_inclui_os_empates_no_quantil_como_resumo_antecedencia():
    """valor_real com empates no quantil 0,9 (8 zeros e dois 5: o quantil é 5): os dois produtos com 5 são top-10 %,
    como em avaliacao_alertas.resumo_antecedencia (valor_real >= quantil)."""
    prev = pd.DataFrame({"modelo_codigo": "P_M2_TALOES", "produto_key": np.arange(10),
                         "data_corte": pd.Timestamp("2019-01-01"), "valor_previsto": np.arange(10.0),
                         "valor_real": [0.0] * 8 + [5.0, 5.0], "percentil_previsto": np.arange(1, 11) / 10,
                         "classe_alerta": ["sem_alerta"] * 9 + ["aceleracao_forte"]})
    assert int(el.com_alvo(prev)["top10"].sum()) == 2
    curva = el.curva_produto(prev)
    oficial = resumo_antecedencia(prev, pd.DataFrame({"dias_espera": [0], "precisao_media": [0.0]}))
    assert el.diferencas_antecedencia(curva, oficial) == []
    assert curva["n_top10"].eq(2).all()


def test_produtos_sem_alvo_ficam_de_fora():
    prev = _previsoes()
    prev.loc[prev.index[:3], "valor_real"] = np.nan
    curva = el.curva_produto(prev)
    assert curva[curva["modelo_codigo"] == "P_M0"]["n_produtos"].eq(97).all()


def test_percentil_e_quantil_divergem_junto_ao_p90():
    """Referência 1..10: o quantil 0,9 com interpolação linear é 9,1. Uma previsão de 9,05 tem percentil
    searchsorted(right)/10 = 0,9 (alerta pela curva em P = 0,90), mas fica abaixo de 9,1 (sem alerta oficial)."""
    referencia = np.arange(1.0, 11.0)
    previsto = np.array([9.05, 9.5, 2.0])
    percentil = deteccao_precoce._percentil(referencia, previsto)
    limiar = float(np.quantile(referencia, deteccao_precoce.PERCENTIL_ALERTA))
    classe = np.where(previsto >= limiar, "aceleracao_forte", "sem_alerta")
    assert percentil[0] == 0.9 and classe[0] == "sem_alerta"
    prev = pd.DataFrame({"modelo_codigo": "P_M2_TALOES", "produto_key": [1, 2, 3],
                         "data_corte": pd.Timestamp("2019-01-01"), "valor_previsto": previsto,
                         "valor_real": [10.0, 50.0, 1.0], "percentil_previsto": percentil, "classe_alerta": classe})
    div = el.divergencias_p90(prev).iloc[0]
    assert (div["n_produtos"], div["n_percentil_p90"], div["n_classe_oficial"], div["n_diferem"]) == (3, 2, 1, 1)
    curva = el.curva_produto(prev).set_index(["regra", "limiar"])
    assert curva.loc[("percentil_previsto", 0.9), "n_alertas"] == 2
    assert curva.loc[("classe_alerta", 0.9), "n_alertas"] == 1
    assert curva.loc[("classe_alerta", 0.9), "n_diferem_percentil_p90"] == 1


def test_grelhas_do_registo():
    assert el.LIMIARES_PRODUTO == (0.8, 0.81, 0.82, 0.83, 0.84, 0.85, 0.86, 0.87, 0.88, 0.89, 0.9, 0.91, 0.92, 0.93,
                                   0.94, 0.95)
    assert el.LIMIARES_Z == (2.0, 2.25, 2.5, 2.75, 3.0, 3.25, 3.5)
    assert el.QUASE_ALERTA == (2.0, 3.0)
    assert el.CATALOGO == ("P_INGENUO_CAT", "P_M0", "P_M1_GT", "P_M2_TALOES", "P_M3_TALOES_GT")
    assert list(el.CORTES) == list(deteccao_precoce.CORTES_AVALIACAO)


# ====================================================================== verificações antes de ler
def test_diferencas_persistencia_deteta_uma_linha_alterada():
    ind, tipos = _ind_sintetico()
    tabela = pd.concat([el.curva_atributo(ind, tipos), el.quase_alertas(ind, tipos)], ignore_index=True)
    oficial = resumo_persistencia(persistencia_por_semana(ind), tipos)
    assert el.diferencas_persistencia(tabela, oficial) == []
    mudada = oficial.copy()
    mudada.loc[7, "n_alertas"] += 1
    assert len(el.diferencas_persistencia(tabela, mudada)) == 1
    assert len(el.diferencas_persistencia(tabela, oficial.iloc[:7])) == 1


def test_diferencas_antecedencia_deteta_um_modelo_alterado():
    prev = _previsoes()
    curva = el.curva_produto(prev)
    oficial = resumo_antecedencia(prev, pd.DataFrame({"dias_espera": [0], "precisao_media": [0.0]}))
    assert el.diferencas_antecedencia(curva, oficial) == []
    mudada = oficial.copy()
    mudada.loc[0, "precisao_alertas"] += 0.01
    assert el.diferencas_antecedencia(curva, mudada) == [mudada.loc[0, "modelo_codigo"]]


# ====================================================================== regras de leitura fixadas
def _linhas_produto(prec, cob, marc) -> pd.DataFrame:
    return pd.DataFrame({"modelo_codigo": "P_M2_TALOES", "regra": "percentil_previsto", "limiar": [0.8, 0.9, 0.95],
                         "precisao_alertas": prec, "cobertura_alertas": cob, "prop_marcados": marc})


def test_frase_do_produto_usa_os_extremos_da_grelha():
    t = _linhas_produto([0.281, 0.33, 0.4049], [0.80, 0.67, 0.4512], [0.2851, 0.2, 0.1123])
    assert el.frase_produto(t) == ("Entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 28,1 % a 40,5 %, "
                                   "a cobertura de 80,0 % a 45,1 %, e os produtos marcados de 28,5 % a 11,2 %.")


def _curva_lifts(lifts_sub, lifts_desc) -> pd.DataFrame:
    linhas = []
    for limiar, ls, ld in zip(el.LIMIARES_Z, lifts_sub, lifts_desc):
        for direcao, lift in (("subida_anomala", ls), ("queda_anomala", ld)):
            linhas.append({"grupo": "curva", "limiar_z": limiar, "tipo": "todos", "direcao": direcao, "lift": lift,
                           "taxa_persistencia": 0.5})
    return pd.DataFrame(linhas)


def test_leitura_a1_mantem_se_em_toda_a_grelha():
    resultado, frase = el.leitura_a1(_curva_lifts([2.1] * 7, [3.0] * 7))
    assert resultado == "mantém-se"
    assert frase.startswith("A frase «os alertas persistem mais do que a taxa de base» mantém-se em toda a grelha")


def test_leitura_a1_aceita_lift_de_exatamente_2():
    """A condição registada é «lift ≥ 2»: um lift igual a 2 não é falha."""
    resultado, _ = el.leitura_a1(_curva_lifts([2.0] + [2.5] * 6, [3.0] * 7))
    assert resultado == "mantém-se"


def test_leitura_a1_diz_onde_falha():
    resultado, frase = el.leitura_a1(_curva_lifts([1.9, 2.2, 2.2, 2.2, 2.2, 2.2, np.nan], [3.0] * 7))
    assert resultado == "falha em parte da grelha"
    assert "L = 2,00 (subida, lift 1,90)" in frase and "L = 3,50 (subida, sem lift calculável)" in frase
    assert "queda" not in frase.split("falha em")[1]


def _a2(taxa_sub_alerta, taxa_desc_alerta, taxa_sub_quase, taxa_desc_quase) -> pd.DataFrame:
    linhas = []
    for grupo, limiar, ts, td in (("curva", 3.0, taxa_sub_alerta, taxa_desc_alerta),
                                  ("quase_alerta", 2.0, taxa_sub_quase, taxa_desc_quase)):
        for direcao, taxa in (("subida_anomala", ts), ("queda_anomala", td)):
            linhas.append({"grupo": grupo, "limiar_z": limiar, "tipo": "todos", "direcao": direcao,
                           "taxa_persistencia": taxa, "lift": 2.0})
    return pd.DataFrame(linhas)


def test_leitura_a2_nos_dois_sentidos_num_so_e_em_nenhum():
    resultado, frase = el.leitura_a2(_a2(0.5, 0.7, 0.3, 0.4))
    assert resultado == "nos dois sentidos"
    assert frase.startswith("Um alerta com |z| ≥ 3 persiste mais do que um quase-alerta")
    resultado, frase = el.leitura_a2(_a2(0.5, 0.3, 0.3, 0.4))
    assert resultado == "só na subida" and "só na subida" in frase
    resultado, frase = el.leitura_a2(_a2(0.2, 0.7, 0.3, 0.4))
    assert resultado == "só na queda" and "só na queda" in frase
    resultado, frase = el.leitura_a2(_a2(0.3, 0.4, 0.3, 0.4))           # empate não é «maior»
    assert resultado == "em nenhum sentido"
    assert frase.startswith("Com estes dados, um alerta com |z| ≥ 3 não persiste mais do que um quase-alerta")


# ====================================================================== só leitura e formato dos CSV
def test_consultas_md5_sao_so_select_e_cobrem_as_8_tabelas():
    consultas = el.consultas_md5()
    assert [t for t, _ in consultas] == list(el.TABELAS_MD5) and len(consultas) == 8
    for _, sql in consultas:
        assert sql.lstrip().upper().startswith("SELECT")
        assert not any(p in sql.upper() for p in ("INSERT", "UPDATE", "DELETE", "CREATE", "DROP", "TRUNCATE"))


def test_md5_global_depende_de_cada_tabela():
    a = pd.DataFrame({"tabela": ["x", "y"], "linhas": [1, 2], "md5": ["a" * 32, "b" * 32]})
    b = a.assign(md5=["a" * 32, "c" * 32])
    assert el.md5_global(a) == el.md5_global(a.copy()) and el.md5_global(a) != el.md5_global(b)


def test_formato_dos_valores_como_no_psql():
    assert el.formatar_valor(0.56) == "0.56"
    assert el.formatar_valor(4.136140350877193) == "4.136140350877193"
    assert el.formatar_valor(2.0) == "2" and el.formatar_valor(1.0) == "1"
    assert el.formatar_valor(np.int64(190)) == "190" and el.formatar_valor(np.float64(0.1)) == "0.1"
    assert el.formatar_valor(np.nan) == "" and el.formatar_valor(None) == ""
    assert el.formatar_valor("todos") == "todos"


def test_escrever_csv_com_lf_e_cabecalho(tmp_path):
    df = pd.DataFrame({"tipo": ["cor", "todos"], "n": [13, 77], "taxa": [0.15384615384615385, np.nan],
                       "limiar": [2.25, 3.0]})
    caminho = tmp_path / "x.csv"
    el.escrever_csv(df, caminho)
    assert caminho.read_bytes() == b"tipo,n,taxa,limiar\ncor,13,0.15384615384615385,2.25\ntodos,77,,3\n"
