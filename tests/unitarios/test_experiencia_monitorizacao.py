"""Experiência P-08 (RM7): monitorização retrospetiva da deriva por atributo, com uma vista SINTÉTICA.

A vista sintética tem as séries e as origens do desenho registado (docs/ideias.md, P-08): 6 modelos x 3 tipos x 3
horizontes, origens semanais desde 2019-01-07, até 2020-02-10 a 1 semana, 2020-01-20 a 4 semanas e 2019-12-23 a 8
semanas (os modelos com GT só até 2019-12-23). Verifica os grupos fixos, as verificações antes de ler, a contagem das
janelas assinaladas a partir da marca da vista, a regra de leitura em aritmética inteira e o texto fixado em
docs/auditoria/2026-12-14-excelencia/resultados_monitorizacao.md, o resumo, o primeiro alerta depois de 2019-12-16, os
empates numéricos e o formato dos CSV. Sem bases de dados.
"""
from __future__ import annotations

import csv

import numpy as np
import pandas as pd
import pytest

from src.analise import experiencia_limiares as el
from src.analise import experiencia_monitorizacao as em

pytestmark = pytest.mark.unitario
FRONTEIRA = pd.Timestamp("2019-12-16")
MOMENTUM = ("A_MOMENTUM", "A_MOMENTUM_ACEL", "A_MOMENTUM_GT")


def _origens(modelo: str, h: int) -> pd.DatetimeIndex:
    fim = "2019-12-23" if modelo in em.MODELOS_GT else {1: "2020-02-10", 4: "2020-01-20", 8: "2019-12-23"}[h]
    return pd.date_range("2019-01-07", fim, freq="7D")


def vista_sintetica(marca=lambda tipo, modelo, h, final: False, mae=None) -> pd.DataFrame:
    """Uma linha por janela completa, com as colunas da vista. `marca` decide a deriva; o MAE da referência é 0,5 e o do
    modelo fica acima (com marca) ou abaixo (sem marca), salvo se `mae` der outro valor."""
    linhas = []
    for tipo in em.TIPOS:
        for modelo in em.MODELOS:
            for h in em.HORIZONTES:
                o = _origens(modelo, h)
                for k in range(3, len(o)):
                    inicial, final = o[k - 3], o[k]
                    deriva = bool(marca(tipo, modelo, h, final))
                    m = mae(tipo, modelo, h, final) if mae else (0.6 if deriva else 0.4)
                    periodo = ("2019" if final <= FRONTEIRA else
                               "2019-12-23_a_2020-02" if inicial > FRONTEIRA else "transição")
                    linhas.append(dict(tipo=tipo, modelo_codigo=modelo, modelo_nome=f"Nome de {modelo}", horizonte=h,
                                       origem_inicial=inicial, origem_final=final,
                                       data_alerta=final + pd.Timedelta(days=7 * h + 7), n_origens=4, n=40 + k,
                                       mae=m, mae_b0_puro=0.5, ganho_vs_b0_puro=1 - m / 0.5, deriva=deriva,
                                       periodo=periodo, execucao_id=11))
    return pd.DataFrame(linhas)


def _janelas(**kw) -> pd.DataFrame:
    return em.com_grupo(vista_sintetica(**kw))


# ====================================================================== grupos e verificações
def test_grupo_a_e_a_lista_registada():
    assert len(em.GRUPO_A) == 13
    assert {s for s in em.GRUPO_A if s[0] == "categoria"} == {("categoria", m, h) for m in MOMENTUM for h in (1, 4, 8)}
    assert {s for s in em.GRUPO_A if s[0] == "cor"} == {("cor", m, 1) for m in MOMENTUM}
    assert {s for s in em.GRUPO_A if s[0] == "tecido"} == {("tecido", "A_MOMENTUM_ACEL", 1)}
    assert em.grupo("categoria", "A_MOMENTUM_GT", 8) == "A"
    assert em.grupo("cor", "A_MOMENTUM", 4) == "B"
    assert em.grupo("tecido", "A_MOMENTUM", 1) == "B"


def test_vista_com_o_desenho_registado_passa_as_verificacoes():
    j = _janelas()
    assert list(j.columns) == em.COLUNAS_JANELAS
    assert len(j) == 2724
    assert em.verificar(j) == []
    series = j.drop_duplicates(["grupo", "tipo", "modelo_codigo", "horizonte"])
    assert series.groupby("grupo").size().to_dict() == {"A": 13, "B": 41}
    ordem = j[["tipo", "modelo_codigo", "horizonte", "origem_final"]]
    assert ordem.equals(ordem.sort_values(["tipo", "modelo_codigo", "horizonte", "origem_final"]))


def _sem_uma_janela_de_2019(v):
    return v.drop(index=v.index[v["periodo"] == "2019"][0])


def _com_tres_origens(v):
    v = v.copy()
    v.loc[v.index[0], "n_origens"] = 3
    return v


def _com_a_referencia(v):
    extra = v.iloc[[0]].assign(modelo_codigo="A_B0_PURO")
    return pd.concat([v.drop(index=v.index[0]), extra], ignore_index=True)


def _grupo_a_sem_uma_janela_seguinte(v):
    i = v.index[(v["tipo"] == "tecido") & (v["modelo_codigo"] == "A_MOMENTUM_ACEL") & (v["horizonte"] == 1)
                & (v["periodo"] == "2019-12-23_a_2020-02")][0]
    j = v.index[(v["tipo"] == "tecido") & (v["modelo_codigo"] == "A_MOMENTUM") & (v["horizonte"] == 1)
                & (v["periodo"] == "transição")][0]
    v = v.copy()
    v.loc[i, "periodo"] = "transição"               # uma janela do grupo A passa a transição e uma do grupo B
    v.loc[j, "periodo"] = "2019-12-23_a_2020-02"     # passa ao período seguinte: os totais por período não mudam
    return v


def _seguinte_num_modelo_gt(v):
    v = v.copy()
    a = v.index[(v["modelo_codigo"] == "A_GT") & (v["periodo"] == "transição")][0]
    b = v.index[(v["modelo_codigo"] == "A_ETS") & (v["horizonte"] == 1) & (v["periodo"] == "2019-12-23_a_2020-02")][0]
    v.loc[a, "periodo"], v.loc[b, "periodo"] = "2019-12-23_a_2020-02", "transição"
    return v


@pytest.mark.parametrize("estrago", [_sem_uma_janela_de_2019, _com_tres_origens, _com_a_referencia,
                                     _grupo_a_sem_uma_janela_seguinte, _seguinte_num_modelo_gt])
def test_verificacoes_falham_quando_o_desenho_nao_se_cumpre(estrago):
    assert em.verificar(em.com_grupo(estrago(vista_sintetica()))) != []


# ====================================================================== contagem e regra de leitura
def _marca_conhecida(tipo, modelo, h, final):
    """Assinala as janelas de 2019 com origem final em janeiro e todas as do período seguinte a 1 semana do momentum."""
    return final.month == 1 and final.year == 2019 or (modelo == "A_MOMENTUM" and h == 1 and final > FRONTEIRA)


def test_contar_usa_a_marca_da_vista_e_nao_o_mae():
    j = _janelas(marca=_marca_conhecida)
    j.loc[j.index[0], "deriva"] = not j.loc[j.index[0], "deriva"]       # a marca manda, mesmo contra o MAE
    for g in ("A", "B"):
        for p in em.PERIODOS:
            sel = j[(j["grupo"] == g) & (j["periodo"] == p)]
            assert em.contar(j, g, p) == (int(sel["deriva"].sum()), len(sel))
    assert em.contar(j, "A", "2019")[1] == 611 and em.contar(j, "A", "2019-12-23_a_2020-02")[1] == 29


def test_regra_em_aritmetica_inteira_nos_limites():
    assert em.h1_confirmada(152, 611) and not em.h1_confirmada(153, 611)
    assert em.h1_confirmada(2, 8) and not em.h1_confirmada(3, 8)          # 0,25 exato conta como confirmada
    assert em.h2_confirmada(15, 29) and not em.h2_confirmada(14, 29)
    assert em.h2_confirmada(5, 10) and not em.h2_confirmada(4, 10)        # 0,50 exato conta como confirmada


def test_numeros_e_percentagens():
    assert em.num(611) == "611" and em.num(1927) == "1 927" and em.num(2724) == "2 724"
    assert em.pct(152, 611) == "24,9 %" and em.pct(15, 29) == "51,7 %" and em.pct(0, 29) == "0,0 %"


@pytest.mark.parametrize("k_a,k_s,codigo", [(152, 15, "mecanismo"), (153, 15, "ruidosa"), (152, 14, "pouco_sensivel"),
                                            (153, 14, "ruidosa_e_pouco_sensivel")])
def test_leitura_mecanica(k_a, k_s, codigo):
    c, texto = em.leitura(k_a, 611, k_s, 29)
    assert c == codigo
    mecanismo, ruidosa, pouco = ("o mecanismo comporta-se como descrito" in texto,
                                 "Regra ruidosa com janelas de 4 origens" in texto, "Regra pouco sensível" in texto)
    assert (mecanismo, ruidosa, pouco) == {"mecanismo": (True, False, False), "ruidosa": (False, True, False),
                                           "pouco_sensivel": (False, False, True),
                                           "ruidosa_e_pouco_sensivel": (False, True, True)}[codigo]
    assert f"{k_a} de 611 janelas" in texto and f"{k_s} de 29" in texto
    if codigo == "mecanismo":
        # o registo pede, na MESMA frase do resultado, que não é validação: nada de ponto final antes da ressalva
        frase = texto[texto.index("o mecanismo comporta-se como descrito"):]
        frase = frase[:frase.index(". ") if ". " in frase else len(frase)]
        assert "não é validação" in frase and "29 janelas sobrepostas" in frase
        assert texto.count(". ") == 0 and texto.endswith("29 janelas sobrepostas.")
    if codigo == "ruidosa":
        assert texto.startswith("Regra ruidosa") and "mostra o mecanismo e não valida a regra" in texto
        assert "a janela não se muda aqui" in texto
    if codigo == "pouco_sensivel":
        assert texto.startswith("Regra pouco sensível") and "esta taxa é otimista" in texto
    if codigo == "ruidosa_e_pouco_sensivel":
        assert texto.index("Regra ruidosa") < texto.index("Regra pouco sensível")
        assert "não valida a regra" not in texto and "esta taxa é otimista" not in texto


def test_texto_publicado_declara_o_que_ja_se_sabia_e_evita_palavras_proibidas():
    j = _janelas(marca=_marca_conhecida)
    codigo, texto = em.texto_publicar(j)
    k_a, _ = em.contar(j, "A", "2019")
    k_s, _ = em.contar(j, "A", "2019-12-23_a_2020-02")
    assert codigo == em.leitura(k_a, 611, k_s, 29)[0]
    assert texto.startswith(em.leitura(k_a, 611, k_s, 29)[1])
    assert "Nada disto é prova nova" in texto and "já era conhecido" in texto
    k_b, n_b = em.contar(j, "B", "2019")
    assert f"{em.num(k_b)} de {em.num(n_b)} janelas de 2019" in texto and "e não deriva" in texto
    assert "rutura de março de 2020" in texto
    for palavra in ("independente", "garantir", "assegurar", "deteção", "detecção"):
        assert palavra not in texto.lower()


# ====================================================================== resumo, primeiro alerta e empates
def test_resumo_por_serie_e_por_grupo():
    j = _janelas(marca=_marca_conhecida)
    r = em.resumo(j)
    assert list(r.columns) == em.COLUNAS_RESUMO
    s, g = r[r["nivel"] == "serie"], r[r["nivel"] == "grupo"]
    assert len(s) == 162 and len(g) == 6
    assert s["janelas"].sum() == 2724 and s["janelas_assinaladas"].sum() == int(j["deriva"].sum())
    vazias = s[s["janelas"] == 0]
    assert len(vazias) == 30 and (vazias["periodo"] == "2019-12-23_a_2020-02").all()
    assert vazias["fracao_assinaladas"].isna().all() and vazias["primeiro_alerta"].isna().all()
    gi = g.set_index(["grupo", "periodo"])
    assert gi["janelas"].to_dict() == {("A", "2019"): 611, ("A", "transição"): 27, ("A", "2019-12-23_a_2020-02"): 29,
                                       ("B", "2019"): 1927, ("B", "transição"): 75, ("B", "2019-12-23_a_2020-02"): 55}
    for (nome, periodo), linha in gi.iterrows():
        k, n = em.contar(j, nome, periodo)
        assert linha["janelas_assinaladas"] == k and linha["fracao_assinaladas"] == k / n
    assert gi["fracao_registada"].fillna("").to_dict() == {
        ("A", "2019"): "a", ("A", "transição"): "", ("A", "2019-12-23_a_2020-02"): "s",
        ("B", "2019"): "", ("B", "transição"): "", ("B", "2019-12-23_a_2020-02"): ""}
    assert g[["tipo", "modelo_codigo", "horizonte", "primeiro_alerta"]].isna().all().all()
    c = s.set_index(["periodo", "tipo", "modelo_codigo", "horizonte"])
    linha = c.loc[("2019-12-23_a_2020-02", "categoria", "A_MOMENTUM", 1)]
    assert linha["grupo"] == "A" and linha["janelas"] == 5 and linha["janelas_assinaladas"] == 5
    assert linha["primeiro_alerta"] == pd.Timestamp("2020-01-27")         # 1.ª janela seguinte: 2020-01-13 + 14 dias
    assert pd.isna(c.loc[("2019", "categoria", "A_MOMENTUM", 1), "fracao_registada"])


def test_primeiro_alerta_depois_da_fronteira_conta_as_de_transicao():
    def marca(tipo, modelo, h, final):
        if (tipo, modelo, h) == ("categoria", "A_MOMENTUM", 1):          # 2.ª de transição e uma do período seguinte
            return final in (pd.Timestamp("2019-12-30"), pd.Timestamp("2020-02-03"))
        if (tipo, modelo, h) == ("cor", "A_MOMENTUM", 1):                # só a 3.ª do período seguinte
            return final == pd.Timestamp("2020-01-27")
        return final <= FRONTEIRA                                         # as de 2019 não contam
    p = em.primeiros_alertas(_janelas(marca=marca)).set_index(["tipo", "modelo_codigo", "horizonte"])
    assert len(p) == 13 and set(p.index) == set(em.GRUPO_A)
    a = p.loc[("categoria", "A_MOMENTUM", 1)]
    assert a["primeiro_alerta"] == pd.Timestamp("2019-12-30") + pd.Timedelta(days=14)
    assert a["periodo_primeiro"] == "transição" and a["janelas_depois"] == 8 and a["assinaladas_depois"] == 2
    b = p.loc[("cor", "A_MOMENTUM", 1)]
    assert b["primeiro_alerta"] == pd.Timestamp("2020-01-27") + pd.Timedelta(days=14)
    assert b["periodo_primeiro"] == "2019-12-23_a_2020-02" and b["assinaladas_depois"] == 1
    c = p.loc[("categoria", "A_MOMENTUM_GT", 8)]
    assert pd.isna(c["primeiro_alerta"]) and pd.isna(c["periodo_primeiro"])
    assert c["janelas_depois"] == 1 and c["assinaladas_depois"] == 0


def test_empates_numericos_por_grupo_e_periodo():
    alvo = ("cor", "A_ETS", 4, pd.Timestamp("2019-03-04"))
    j = _janelas(mae=lambda tipo, modelo, h, final: 0.5 + 1e-13 if (tipo, modelo, h, final) == alvo else 0.4)
    e = em.empates(j)
    assert e["empates"].sum() == 1
    assert e.set_index(["grupo", "periodo"]).loc[("B", "2019"), "empates"] == 1
    assert em.empates(_janelas())["empates"].sum() == 0


def test_grupo_a_na_comparacao_le_o_limite_inferior_do_ic_em_2019():
    linhas = [dict(tipo=t, modelo_codigo=m, horizonte=h, periodo=p,
                   ic95_inf=0.01 if (t, m, h) in em.GRUPO_A and p == "2019" else -0.01)
              for t in em.TIPOS for m in (*em.MODELOS, em.REFERENCIA) for h in em.HORIZONTES
              for p in ("2019", "2019-12-23_a_2020-02")]
    comparacao = pd.DataFrame(linhas)
    assert em.grupo_a_na_comparacao(comparacao) == set(em.GRUPO_A)
    comparacao.loc[(comparacao["tipo"] == "cor") & (comparacao["modelo_codigo"] == "A_ETS")
                   & (comparacao["periodo"] == "2019"), "ic95_inf"] = 0.2
    assert len(em.grupo_a_na_comparacao(comparacao)) == 16


# ====================================================================== cálculo completo e CSV
def test_calcular_so_aplica_a_regra_com_as_verificacoes_a_passar():
    comparacao = pd.DataFrame(columns=["tipo", "modelo_codigo", "horizonte", "periodo", "ic95_inf"])
    r = em.calcular(vista_sintetica(marca=_marca_conhecida), comparacao)
    assert r["verificacoes_ok"] and r["falhas"] == []
    assert r["leitura"] == em.texto_publicar(r["janelas"])
    assert (r["k_a"], r["n_a"], r["k_s"], r["n_s"]) == (*em.contar(r["janelas"], "A", "2019"),
                                                        *em.contar(r["janelas"], "A", "2019-12-23_a_2020-02"))
    mau = em.calcular(_sem_uma_janela_de_2019(vista_sintetica()), comparacao)
    assert not mau["verificacoes_ok"] and mau["falhas"] and mau.get("leitura") is None


def test_csv_em_precisao_total_e_no_formato_dos_g(tmp_path):
    comparacao = pd.DataFrame(columns=["tipo", "modelo_codigo", "horizonte", "periodo", "ic95_inf"])
    r = em.calcular(vista_sintetica(marca=_marca_conhecida,
                                    mae=lambda t, m, h, f: 1 / 3 + h / 7 + f.day_of_year / 1e7), comparacao)
    caminhos = em.gravar_csv(r, tmp_path)
    assert [c.name for c in caminhos] == [em.CSV_JANELAS, em.CSV_RESUMO]
    bruto = (tmp_path / em.CSV_JANELAS).read_bytes()
    assert b"\r\n" not in bruto
    with open(tmp_path / em.CSV_JANELAS, encoding="utf-8", newline="") as f:
        linhas = list(csv.reader(f))
    assert linhas[0] == em.COLUNAS_JANELAS and len(linhas) == 2725
    lido = pd.read_csv(tmp_path / em.CSV_JANELAS)
    assert np.array_equal(lido["mae"].to_numpy(), r["janelas"]["mae"].to_numpy())          # igual, não aproximado
    assert np.array_equal(lido["ganho_vs_b0_puro"].to_numpy(), r["janelas"]["ganho_vs_b0_puro"].to_numpy())
    assert set(lido["deriva"]) == {"t", "f"}
    assert lido["origem_final"].iloc[0] == "2019-01-28" and lido["data_alerta"].iloc[0] == "2019-02-11"
    resumo = pd.read_csv(tmp_path / em.CSV_RESUMO, keep_default_na=False)
    assert list(resumo.columns) == em.COLUNAS_RESUMO and len(resumo) == 168
    assert (tmp_path / em.CSV_RESUMO).read_text(encoding="utf-8") == \
        _texto_csv(r["resumo"])


def _texto_csv(df: pd.DataFrame) -> str:
    linhas = [",".join(df.columns)]
    for linha in df.itertuples(index=False, name=None):
        celulas = [el.formatar_valor(v) for v in linha]
        linhas.append(",".join(f'"{c}"' if "," in c else c for c in celulas))
    return "\n".join(linhas) + "\n"


def test_md5_inclui_as_tabelas_das_regras_comuns_e_a_vista():
    assert set(el.TABELAS_MD5) <= set(em.TABELAS_MD5)
    assert {"dw.dim_modelo", "dw.dim_data", "dw.vw_monitorizacao_modelo"} <= set(em.TABELAS_MD5)
