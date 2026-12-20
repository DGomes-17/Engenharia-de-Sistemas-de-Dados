"""Operação e monitorização (ADR-0025): as vistas do script 18 numa base TEMPORÁRIA com dados sintéticos.

A base `visuelle_dw_teste_operacao_vistas` é criada no servidor do DW com o esquema completo (01–18, `criar()` de
src/bootstrap/criar_dw.py), recebe dados sintéticos pequenos e é apagada no fim. Nunca toca no DW principal, na
base de demonstração nem na origem. Verifica:
  * dw.vw_execucoes_falhadas (RO7): falhas sem sucesso posterior e execuções presas «em curso» há mais de 2 h;
  * dw.vw_monitorizacao_modelo (RM7, regra da P-08 em docs/ideias.md): igual a um recálculo em pandas (janelas de 4
    origens consecutivas com alvo observado, nas mesmas linhas do sazonal ingénuo), só janelas completas, com o
    período da janela e a data do alerta;
  * dw.vw_loja_semana: a coluna nova produtos_vendidos_em_alerta (dashboard 7);
  * as consultas dos dashboards (E28, E29 e os 2 cartões novos): todas correm no esquema 01–18, e as alteradas dão o
    resultado esperado nos dados sintéticos.
"""
from __future__ import annotations

import dataclasses
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from src.bootstrap.criar_dw import FICHEIROS_SQL, criar
from src.config import carregar_config
from src.etl.loaders.loader import carregar_dim_data
from src.etl.transforms.transform_dimensoes import gerar_calendario
from src.metabase.consultas import executar, ler_consultas
from src.utils.bd import criar_engine

pytestmark = pytest.mark.integracao
CFG = carregar_config()
NOME = "visuelle_dw_teste_operacao_vistas"
SCRIPT_18 = "18_operacao_monitorizacao_e_lojas.sql"


class DwTemporario:
    """Base temporária no servidor do DW com o esquema completo (padrão de tests/test_fase3_factos.py)."""

    def __init__(self, nome: str):
        assert nome.startswith("visuelle_dw_teste_operacao_") and nome not in (CFG.dw.nome, CFG.origem.nome)
        self.nome = nome
        self.cfg = dataclasses.replace(CFG, dw=dataclasses.replace(CFG.dw, nome=nome))
        self._admin = criar_engine(CFG.dw, isolation_level="AUTOCOMMIT")
        with self._admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{nome}" WITH (FORCE)'))
            c.execute(text(f'CREATE DATABASE "{nome}"'))
        criar(self.cfg)
        self.engine = criar_engine(self.cfg.dw)

    def apagar(self):
        self.engine.dispose()
        with self._admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{self.nome}" WITH (FORCE)'))
        self._admin.dispose()


def q(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).all()


def dk(d: date) -> int:
    return d.year * 10_000 + d.month * 100 + d.day


# ====================================================================== dados sintéticos
ATRIBUTOS = [(1, "categoria", "long dress"), (2, "categoria", "skirt"), (3, "cor", "blue"), (4, "tecido", "cotton")]
MODELOS = [("A_B0_PURO", "ingenuo"), ("A_MOMENTUM", "regressao"), ("A_GT", "regressao")]
# 8 segundas-feiras, de 2019-11-25 a 2020-01-13: atravessam a fronteira dos períodos da avaliação (2019-12-16)
ORIGENS = [date(2019, 11, 25) + timedelta(weeks=k) for k in range(8)]
FRONTEIRA = pd.Timestamp("2019-12-16")


def _execucoes(c) -> int:
    """Execuções sintéticas para a vista do RO7. Devolve o execucao_id usado como linhagem dos factos."""
    agora = datetime.now().astimezone()
    linhas = [  # processo, etapa, estado, início (horas atrás), fim (horas atrás ou None), tipo de erro
        ("teste", "sintetico", "sucesso", 50, 49.9, None),
        ("etl", "dimensoes", "falha", 40, 39.9, "OperationalError"),      # resolvida: sucesso depois
        ("etl", "dimensoes", "sucesso", 30, 29.9, None),
        ("analise", "previsao", "sucesso", 20, 19.9, None),
        ("analise", "previsao", "falha", 10, 9.9, "ValueError"),           # por resolver
        ("etl", "google_trends", "em_curso", 3, None, None),               # presa há 3 h
        ("etl", "factos_internos", "em_curso", 0.5, None, None),           # ainda dentro das 2 h
    ]
    ids = []
    for processo, etapa, estado, ini, fim, tipo in linhas:
        i = c.execute(text("""
            INSERT INTO ctl.execucao (processo, etapa, modo, estado, inicio, fim)
            VALUES (:p, :e, 'incremental', :s, :i, :f) RETURNING execucao_id"""),
            {"p": processo, "e": etapa, "s": estado, "i": agora - timedelta(hours=ini),
             "f": None if fim is None else agora - timedelta(hours=fim)}).scalar_one()
        ids.append(i)
        if tipo:
            c.execute(text("INSERT INTO ctl.erro (execucao_id, etapa, tipo, mensagem) VALUES (:i, :e, :t, 'sintético')"),
                      {"i": i, "e": etapa, "t": tipo})
    return ids[0]


def _previsoes_atributo(c, ex: int) -> pd.DataFrame:
    """Previsões por atributo com erros controlados. Devolve o detalhe usado no recálculo (tipo, modelo, h, origem)."""
    rng = np.random.default_rng(20261214)
    chave = {(codigo, nivel): k for k, codigo, nivel in c.execute(text(
        "SELECT modelo_key, codigo, nivel FROM dw.dim_modelo")).all()}
    linhas = []

    def erro_modelo(tipo, modelo, h, k_origem, e0):
        if modelo == "A_GT":
            return rng.uniform(0.3, 0.7) if k_origem < 3 else None              # só 3 origens: janela incompleta
        if tipo == "categoria" and h == 1:
            return (0.9 if k_origem < 4 else 0.2) + rng.uniform(-0.05, 0.05)    # melhora no fim: sem deriva
        if tipo == "categoria" and h == 4:
            return "igual"                                                      # empate: MAE igual = deriva
        return (0.2 if k_origem < 4 else 0.9) + rng.uniform(-0.05, 0.05)        # piora no fim: deriva

    for atributo_key, tipo, _ in ATRIBUTOS:
        if tipo == "tecido":
            continue
        for k_origem, origem in enumerate(ORIGENS):
            for h in (1, 4):
                alvo = origem + timedelta(weeks=h)
                real = rng.normal(0.0, 1.0)
                e0 = rng.uniform(0.4, 0.6)
                sem_b0 = tipo == "cor" and h == 1 and k_origem == 7               # linha sem referência: fica de fora
                previsoes = {} if sem_b0 else {"A_B0_PURO": real + e0 * rng.choice([-1, 1])}
                for modelo, _ in MODELOS[1:]:
                    e = erro_modelo(tipo, modelo, h, k_origem, e0)
                    if e == "igual":
                        previsoes[modelo] = previsoes["A_B0_PURO"]
                    elif e is not None:
                        previsoes[modelo] = real + e * rng.choice([-1, 1])
                for modelo, previsto in previsoes.items():
                    linhas.append(dict(modelo_key=chave[(modelo, tipo)], atributo_key=atributo_key, origem=origem,
                                       alvo=alvo, horizonte=h, previsto=previsto, real=real))
    # uma origem mais recente ainda sem alvo observado: não conta para as «últimas 4 origens com alvo observado»
    recente = ORIGENS[-1] + timedelta(weeks=1)
    for modelo in ("A_B0_PURO", "A_MOMENTUM"):
        linhas.append(dict(modelo_key=chave[(modelo, "categoria")], atributo_key=1, origem=recente,
                           alvo=recente + timedelta(weeks=1), horizonte=1, previsto=0.0, real=None))
    for x in linhas:
        c.execute(text("""
            INSERT INTO dw.fact_previsao (modelo_key, produto_key, atributo_key, data_origem_key, data_corte_treino_key,
                data_alvo_inicio_key, data_alvo_fim_key, horizonte_semanas, medida, valor_previsto, valor_real, execucao_id)
            VALUES (:m, -2, :a, :o, :o, :ai, :af, :h, 'log_intensidade', :p, :r, :ex)"""),
            {"m": x["modelo_key"], "a": x["atributo_key"], "o": dk(x["origem"]), "ai": dk(x["alvo"]),
             "af": dk(x["alvo"] + timedelta(days=6)), "h": x["horizonte"], "p": float(x["previsto"]),
             "r": None if x["real"] is None else float(x["real"]), "ex": ex})
    return pd.DataFrame(linhas)


def _lojas_e_produtos(c, ex: int) -> None:
    """Três lojas, três produtos e um alerta do M2 (produto 11, origem 2019-10-14, alvo até 2019-12-22)."""
    c.execute(text("INSERT INTO dw.dim_loja (loja_key, loja_id) VALUES (1, 101), (2, 102), (3, 103)"))
    for p in (11, 12, 13):
        c.execute(text("""INSERT INTO dw.dim_produto (produto_key, produto_id, categoria_key, cor_key, tecido_key,
                              atributos_conhecidos, data_lancamento_ref, origem_data_lancamento)
                          VALUES (:p, :p, 1, 3, 4, true, DATE '2019-09-30', 'reposicao')"""), {"p": p})
    m2 = c.execute(text("SELECT modelo_key FROM dw.dim_modelo WHERE codigo = 'P_M2_TALOES'")).scalar_one()
    for p, alerta in ((11, "aceleracao_forte"), (12, "sem_alerta")):
        c.execute(text("""
            INSERT INTO dw.fact_previsao (modelo_key, produto_key, atributo_key, data_origem_key, data_corte_treino_key,
                data_alvo_inicio_key, data_alvo_fim_key, horizonte_semanas, medida, valor_previsto, valor_real,
                percentil_previsto, classe_alerta, execucao_id)
            VALUES (:m, :p, -2, 20191014, 20191001, 20191014, 20191222, 10, 'unidades_fidelizadas', 100, 80, 0.5, :c, :ex)"""),
            {"m": m2, "p": p, "c": alerta, "ex": ex})
    semanas = [date(2019, 9, 30) + timedelta(weeks=k) for k in range(5)]       # a última é 2019-10-28
    compras = []                                                             # loja, semana, produto, unidades
    for s in semanas[:4]:
        compras += [(1, s, 13, 10), (2, s, 13, 10)]
        compras += [(3, s, 13, 5), (3, s, 11, 5)] if s == date(2019, 10, 7) else [(3, s, 13, 10)]
    compras += [(1, semanas[4], 11, 12), (1, semanas[4], 12, 8), (2, semanas[4], 13, 1), (3, semanas[4], 13, 15)]
    for i, (loja, semana, produto, unidades) in enumerate(compras, start=1):
        dia = semana + timedelta(days=1)
        c.execute(text("""
            INSERT INTO dw.fact_compra (linha_id, data_key, produto_key, loja_key, cliente_id, data_hora,
                unidades_fidelizadas, cliente_anomalo, cliente_desconhecido, fora_periodo, execucao_id)
            VALUES (:i, :d, :p, :l, 7, :h, :u, false, false, false, :ex)"""),
            {"i": i, "d": dk(dia), "p": produto, "l": loja, "h": datetime.combine(dia, datetime.min.time()),
             "u": unidades, "ex": ex})
    c.execute(text("""INSERT INTO dw.fact_reposicao (produto_key, loja_key, data_key, unidades_repostas, n_linhas_origem,
                          chave_duplicada, fora_periodo, execucao_id)
                      VALUES (11, 1, 20191104, 30, 1, false, false, :ex)"""), {"ex": ex})


TENDENCIAS = [  # atributo_key, valor, alerta, z-score, momentum, crescimento homólogo (semana de 2020-02-17)
    (10, "a_normal_momentum", "normal", 1.0, 0.9, 0.1),
    (11, "b_subida", "subida_anomala", 3.5, 0.1, 0.4),
    (12, "c_queda", "queda_anomala", -4.2, -0.3, -0.5),
    (13, "d_normal_z", "normal", 2.9, 0.0, 0.2),
    (14, "e_sem_historico", None, None, 0.5, None),
    (15, "f_normal_z_menos_1", "normal", -1.0, -0.1, 0.3),
]
ORDEM_RANKING = ["c_queda", "b_subida", "d_normal_z", "f_normal_z_menos_1", "a_normal_momentum", "e_sem_historico"]


def _tendencias(c, ex: int) -> None:
    for k, valor, alerta, z, momentum, crescimento in TENDENCIAS:
        c.execute(text("INSERT INTO dw.dim_atributo (atributo_key, tipo, valor) VALUES (:k, 'categoria', :v)"),
                  {"k": k, "v": valor})
        c.execute(text("""
            INSERT INTO dw.fact_tendencia_atributo (atributo_key, data_key, pares_ativos, unidades_fidelizadas_ativas,
                cobertura_suficiente, intensidade, crescimento_homologo, momentum_14d, aceleracao_7d, zscore_anomalia,
                alerta, execucao_id)
            VALUES (:k, 20200217, 40, 100, true, 2.5, :c, :m, 0, :z, :a, :ex)"""),
            {"k": k, "c": crescimento, "m": momentum, "z": z, "a": alerta, "ex": ex})


def _previsoes_produto(c, ex: int) -> pd.DataFrame:
    """Previsões do M2 em dois cortes para a lista de alertas (o 11 e o 12, do corte de outubro, já existem)."""
    m2 = c.execute(text("SELECT modelo_key FROM dw.dim_modelo WHERE codigo = 'P_M2_TALOES'")).scalar_one()
    linhas = []
    for p in range(21, 31):                                                  # corte de abril: reais 10..100
        linhas.append((p, date(2019, 4, 1), date(2019, 4, 15), 10.0 * (p - 20), p in (22, 28, 29, 30)))
    for p in range(31, 41):                                                  # corte de julho: reais 5..95
        linhas.append((p, date(2019, 7, 1), date(2019, 7, 15), 10.0 * (p - 30) - 5, p in (33, 39, 40)))
    linhas.append((41, date(2019, 7, 1), date(2019, 7, 15), None, True))     # alvo ainda por observar
    for p, corte, origem, real, alerta in linhas:
        c.execute(text("""INSERT INTO dw.dim_produto (produto_key, produto_id, categoria_key, cor_key, tecido_key,
                              atributos_conhecidos, data_lancamento_ref, origem_data_lancamento)
                          VALUES (:p, :p, 1, 3, 4, true, :l, 'reposicao')"""), {"p": p, "l": origem - timedelta(days=14)})
        c.execute(text("""
            INSERT INTO dw.fact_previsao (modelo_key, produto_key, atributo_key, data_origem_key, data_corte_treino_key,
                data_alvo_inicio_key, data_alvo_fim_key, horizonte_semanas, medida, valor_previsto, valor_real,
                percentil_previsto, classe_alerta, execucao_id)
            VALUES (:m, :p, -2, :o, :ct, :o, :af, 10, 'unidades_fidelizadas', :prev, :r, :pc, :c, :ex)"""),
            {"m": m2, "p": p, "o": dk(origem), "ct": dk(corte), "af": dk(origem + timedelta(days=69)),
             "prev": 50.0 + p, "r": real, "pc": 0.95 if alerta else 0.5,
             "c": "aceleracao_forte" if alerta else "sem_alerta", "ex": ex})
    return pd.DataFrame(linhas, columns=["produto", "corte", "origem", "real", "alerta"])


COMPARACAO_2019 = [  # tipo, horizonte, limite inferior do IC do ganho em 2019 (> 0 = grupo A da P-08)
    ("categoria", 1, 0.05), ("categoria", 4, 0.02), ("cor", 1, -0.01),          # cor a 4 semanas: sem linha
]


def _comparacao_2019(c, ex: int) -> None:
    """Linhas de ml.comparacao_atributo de 2019 para o A_MOMENTUM: dizem se a série batia a referência com IC."""
    for tipo, h, ic_inf in COMPARACAO_2019:
        c.execute(text("""
            INSERT INTO ml.comparacao_atributo (tipo, horizonte, modelo_codigo, periodo, n, n_origens, mae, mae_b0_puro,
                ganho_vs_b0_puro, ganho_vs_b0_const, ic95_inf, ic95_sup, execucao_id)
            VALUES (:t, :h, 'A_MOMENTUM', '2019', 40, 20, 0.4, 0.45, 0.1, 0.1, :i, 0.2, :ex)"""),
            {"t": tipo, "h": h, "i": ic_inf, "ex": ex})


@pytest.fixture(scope="module")
def base():
    b = DwTemporario(NOME)
    try:
        with b.engine.begin() as c:
            carregar_dim_data(c, gerar_calendario(date(2018, 1, 1), date(2020, 12, 31)))
            for k, tipo, valor in ATRIBUTOS:
                c.execute(text("INSERT INTO dw.dim_atributo (atributo_key, tipo, valor) VALUES (:k, :t, :v)"),
                          {"k": k, "t": tipo, "v": valor})
            for nivel in ("categoria", "cor", "tecido"):
                for codigo, familia in MODELOS:
                    c.execute(text("""INSERT INTO dw.dim_modelo (codigo, nivel, nome, familia, alvo, variaveis, usa_gt,
                                          usa_taloes) VALUES (:c, :n, :c, :f, 'log_intensidade', '-', :g, false)"""),
                              {"c": codigo, "n": nivel, "f": familia, "g": codigo == "A_GT"})
            c.execute(text("""INSERT INTO dw.dim_modelo (codigo, nivel, nome, familia, alvo, variaveis, usa_gt, usa_taloes)
                              VALUES ('P_M2_TALOES', 'produto', 'M2', 'gradient_boosting', 'unidades', '-', false, true)"""))
            ex = b.execucao = _execucoes(c)
            b.detalhe = _previsoes_atributo(c, ex)
            _lojas_e_produtos(c, ex)
            _tendencias(c, ex)
            b.produtos = _previsoes_produto(c, ex)
            _comparacao_2019(c, ex)
        yield b
    finally:
        b.apagar()


# ====================================================================== esquema
def test_script_18_aplicado_com_as_vistas_novas(base):
    assert FICHEIROS_SQL[-1] == SCRIPT_18
    assert SCRIPT_18 in {r[0] for r in q(base.engine, "SELECT nome FROM ctl.script_sql")}
    vistas = {r[0] for r in q(base.engine, "SELECT viewname FROM pg_views WHERE schemaname = 'dw'")}
    assert {"vw_execucoes_falhadas", "vw_monitorizacao_modelo", "vw_loja_semana"} <= vistas
    comentarios = dict(q(base.engine, """SELECT c.relname, obj_description(c.oid) FROM pg_class c
                                         JOIN pg_namespace n ON n.oid = c.relnamespace
                                         WHERE n.nspname = 'dw' AND c.relname IN ('vw_execucoes_falhadas',
                                                                                 'vw_monitorizacao_modelo')"""))
    assert all(comentarios.values()) and len(comentarios) == 2


# ====================================================================== RO7: execuções falhadas
def test_execucoes_falhadas_e_presas(base):
    linhas = {(r.processo, r.etapa): r for r in q(base.engine, """
        SELECT processo, etapa, situacao, por_resolver, tipo_erro, horas FROM dw.vw_execucoes_falhadas""")}
    assert set(linhas) == {("etl", "dimensoes"), ("analise", "previsao"), ("etl", "google_trends")}
    assert (linhas[("etl", "dimensoes")].situacao, linhas[("etl", "dimensoes")].por_resolver) == ("falha", False)
    assert (linhas[("analise", "previsao")].situacao, linhas[("analise", "previsao")].por_resolver) == ("falha", True)
    assert linhas[("analise", "previsao")].tipo_erro == "ValueError"
    presa = linhas[("etl", "google_trends")]
    assert (presa.situacao, presa.por_resolver) == ("presa em curso", True) and 2.9 <= float(presa.horas) <= 3.2
    colunas = {r[0] for r in q(base.engine, """SELECT column_name FROM information_schema.columns
                                               WHERE table_schema = 'dw' AND table_name = 'vw_execucoes_falhadas'""")}
    assert not colunas & {"mensagem", "parametros", "detalhe"}               # sem texto técnico para o Metabase


# ====================================================================== RM7: monitorização retrospetiva
def _recalculo(detalhe: pd.DataFrame, engine) -> pd.DataFrame:
    """Regra da P-08 calculada linha a linha, sem funções de janela: em cada série, cada janela de 4 origens
    consecutivas (as 3 primeiras não fecham janela); MAE = soma dos erros de todas as linhas ÷ número de linhas."""
    modelos = pd.DataFrame(q(engine, "SELECT modelo_key, codigo, nivel FROM dw.dim_modelo"),
                           columns=["modelo_key", "codigo", "tipo"])
    d = detalhe.merge(modelos, on="modelo_key").dropna(subset=["real"])
    d["origem"] = pd.to_datetime(d["origem"])
    d["erro"] = (d["previsto"] - d["real"]).abs()
    b0 = d[d["codigo"] == "A_B0_PURO"][["atributo_key", "origem", "alvo", "horizonte", "erro"]]
    pares = d[d["codigo"] != "A_B0_PURO"].merge(b0, on=["atributo_key", "origem", "alvo", "horizonte"],
                                                suffixes=("", "_b0"))
    janelas = []
    for (tipo, codigo, h), serie in pares.groupby(["tipo", "codigo", "horizonte"]):
        origens = sorted(set(serie["origem"]))
        for k in range(3, len(origens)):
            j = serie[serie["origem"].isin(origens[k - 3:k + 1])]
            mae, mae_b0 = j["erro"].sum() / len(j), j["erro_b0"].sum() / len(j)
            inicial, final = origens[k - 3], origens[k]
            periodo = ("2019" if final <= FRONTEIRA else "2019-12-23_a_2020-02" if inicial > FRONTEIRA
                       else "transição")
            janelas.append(dict(tipo=tipo, codigo=codigo, horizonte=h, inicial=inicial, final=final,
                                alerta=final + pd.Timedelta(days=7 * h + 7), n=len(j), mae=mae, mae_b0=mae_b0,
                                ganho=1 - mae / mae_b0, deriva=bool(mae >= mae_b0), periodo=periodo))
    return pd.DataFrame(janelas)


def test_monitorizacao_igual_ao_recalculo_em_pandas(base):
    vista = pd.DataFrame(q(base.engine, """
        SELECT tipo, modelo_codigo AS codigo, horizonte, origem_inicial AS inicial, origem_final AS final,
               data_alerta AS alerta, n_origens, n, mae, mae_b0_puro AS mae_b0, ganho_vs_b0_puro AS ganho, deriva,
               periodo, execucao_id
        FROM dw.vw_monitorizacao_modelo"""))
    vista[["inicial", "final", "alerta"]] = vista[["inicial", "final", "alerta"]].apply(pd.to_datetime)
    esperado = _recalculo(base.detalhe, base.engine)
    # categoria: 5 janelas a 1 e a 4 semanas; cor: 4 a 1 semana (a última origem não tem referência) e 5 a 4 semanas;
    # o A_GT, com 3 origens, não fecha nenhuma
    assert len(vista) == len(esperado) == 19
    assert set(vista["n_origens"]) == {4} and set(vista["codigo"]) == {"A_MOMENTUM"}
    m = vista.merge(esperado, on=["tipo", "codigo", "horizonte", "final"], suffixes=("", "_py"))
    assert len(m) == len(esperado)
    for col in ("mae", "mae_b0", "ganho"):
        assert np.allclose(m[col].astype(float), m[f"{col}_py"].astype(float), atol=1e-9, rtol=0), col
    for col in ("inicial", "alerta", "n", "deriva", "periodo"):
        assert (m[col] == m[f"{col}_py"]).all(), col
    assert set(vista["execucao_id"]) == {base.execucao}                       # linhagem das linhas da janela


def test_monitorizacao_so_janelas_completas_com_periodo_e_data_do_alerta(base):
    janelas = {}
    for r in q(base.engine, """SELECT tipo, modelo_codigo, horizonte, origem_final, deriva, periodo, data_alerta
                               FROM dw.vw_monitorizacao_modelo ORDER BY origem_final"""):
        janelas.setdefault((r.tipo, r.modelo_codigo, r.horizonte), []).append(r)
    melhora = janelas[("categoria", "A_MOMENTUM", 1)]
    assert [r.origem_final for r in melhora] == ORIGENS[3:]                   # as 3 primeiras não fecham janela
    assert [r.periodo for r in melhora] == ["2019", "transição", "transição", "transição", "2019-12-23_a_2020-02"]
    assert (melhora[0].deriva, melhora[-1].deriva) == (True, False)           # erro alto nas 4 primeiras, baixo depois
    assert melhora[-1].data_alerta == ORIGENS[-1] + timedelta(days=14)        # fim do alvo da última origem + 1 dia
    assert all(r.deriva for r in janelas[("categoria", "A_MOMENTUM", 4)])     # empate: MAE igual = deriva
    piora = janelas[("cor", "A_MOMENTUM", 1)]
    assert (piora[-1].origem_final, piora[-1].deriva) == (ORIGENS[-2], True)  # a última origem não tem referência
    assert ("categoria", "A_GT", 1) not in janelas                            # só 3 origens: nenhuma janela completa


# ====================================================================== dashboard 7: vendidos em alerta
def test_loja_semana_conta_os_produtos_vendidos_em_alerta(base):
    linhas = {(r.loja_id, r.semana): r for r in q(base.engine, """
        SELECT loja_id, semana, produtos_vendidos, produtos_repostos, produtos_em_alerta, produtos_vendidos_em_alerta
        FROM dw.vw_loja_semana""")}
    vendeu = linhas[(101, date(2019, 10, 28))]                                # vende o 11 (alerta) e o 12
    assert (vendeu.produtos_vendidos, vendeu.produtos_em_alerta, vendeu.produtos_vendidos_em_alerta) == (2, 1, 1)
    repos = linhas[(101, date(2019, 11, 4))]                                  # só repõe o 11
    assert (repos.produtos_vendidos, repos.produtos_repostos, repos.produtos_em_alerta,
            repos.produtos_vendidos_em_alerta) == (0, 1, 1, 0)
    antes = linhas[(103, date(2019, 10, 7))]                                  # vende o 11 antes da origem do alerta
    assert (antes.produtos_vendidos, antes.produtos_em_alerta, antes.produtos_vendidos_em_alerta) == (2, 0, 0)
    assert all(r.produtos_vendidos_em_alerta <= min(r.produtos_em_alerta, r.produtos_vendidos) for r in linhas.values())


def test_agendamento_verificar_le_as_execucoes_a_rever(base):
    """`python -m src.agendamento --verificar` lê a mesma vista: só as linhas por resolver, as mais antigas primeiro."""
    from src.agendamento import CODIGO_A_REVER, codigo_verificacao, execucoes_a_rever
    linhas = execucoes_a_rever(base.engine)
    assert [(r["processo"], r["etapa"], r["situacao"]) for r in linhas] == [
        ("analise", "previsao", "falha"), ("etl", "google_trends", "presa em curso")]
    assert codigo_verificacao(linhas) == CODIGO_A_REVER



# ====================================================================== consultas dos dashboards (E28, E29, ADR-0025)
OMISSAO = {"tipo": "categoria", "atributo": None, "desde": None, "ate": None, "categoria": None,
           "modelo_produto": "P_M2_TALOES", "horizonte": 1, "modelo": "A_MOMENTUM", "periodo": "2019",
           "loja": None, "semana": date(2019, 10, 28)}


def correr(base, chave, **valores):
    with base.engine.connect() as c:
        return executar(c, ler_consultas()[chave], {**OMISSAO, **valores})


def test_todas_as_consultas_correm_no_esquema_01_a_18(base):
    """Sintaxe e colunas de cada cartão contra o esquema completo (sem exigir linhas: os dados são sintéticos)."""
    erros = []
    for chave, consulta in ler_consultas().items():
        valores = {"atributo": "categoria · long dress"} if consulta.ficheiro.startswith(("03", "05")) else {}
        try:
            correr(base, chave, **valores)
        except Exception as erro:                       # noqa: BLE001 — junta todas as falhas numa só mensagem
            erros.append((chave, str(erro).splitlines()[0]))
    assert erros == [] and len(ler_consultas()) == 49


def test_ranking_ordenado_pelo_alerta_depois_z_depois_crescimento(base):
    colunas, linhas = correr(base, "t_ranking")
    assert [r[colunas.index("Atributo")] for r in linhas] == ORDEM_RANKING


def test_lista_de_alertas_diz_se_ficou_no_top10_real(base):
    colunas, linhas = correr(base, "p_lista")
    obtido = {r[colunas.index("Produto")]: r[colunas.index("Ficou no top-10% real?")] for r in linhas}
    d = base.produtos.dropna(subset=["real"])
    q90 = {corte: np.percentile(g["real"], 90) for corte, g in d.groupby("corte")}    # = percentile_cont
    esperado = {p: ("por observar" if pd.isna(r) else "Sim" if r >= q90[c] else "Não")
                for p, c, r, a in base.produtos[["produto", "corte", "real", "alerta"]].itertuples(index=False) if a}
    esperado[11] = "Sim"                                  # corte de outubro: reais 80 e 80, percentil 90 = 80
    assert obtido == esperado
    assert sorted(p for p, x in obtido.items() if x == "Sim") == [11, 30, 40]


def test_lojas_variacao_em_percentagem_por_valor_absoluto(base):
    colunas, linhas = correr(base, "l_variacao")
    assert [(r[0], float(r[colunas.index("Variação (%)")])) for r in linhas] == [(101, 100.0), (102, -90.0), (103, 50.0)]
    colunas, alertas = correr(base, "l_alertas")
    pct = {r[0]: r[colunas.index("% dos produtos vendidos em alerta")] for r in alertas}
    assert (float(pct[101]), float(pct[102]), float(pct[103])) == (50.0, 0.0, 0.0)
    colunas, tabela = correr(base, "l_tabela")                                # a semana escolhida e as 4 anteriores
    semanas = {r[colunas.index("Semana")] for r in tabela}
    assert semanas == {date(2019, 10, 28) - timedelta(weeks=k) for k in range(5)}
    _, uma_loja = correr(base, "l_tabela", loja=102)
    assert {r[0] for r in uma_loja} == {102}


def test_cartao_de_aviso_de_execucoes(base):
    colunas, linhas = correr(base, "q_execucoes_a_rever")
    (r,) = linhas
    assert r[colunas.index("Execuções a rever")] == 2 and r[colunas.index("Presas há mais de 2 h")] == 1
    assert r[colunas.index("Etapas afetadas")] == "analise.previsao, etl.google_trends"
    assert r[colunas.index("Última falha")] is not None


def test_cartao_de_monitorizacao(base):
    """O cartão mostra, para o tipo escolhido, a última janela completa de cada modelo × horizonte. Pela P-08, a marca
    só se lê como «deriva» nas séries em que o modelo batia a referência em 2019 com IC > 0 (grupo A); nas outras, quer
    dizer só que o modelo não bate a referência."""
    def ultima(tipo, horizonte=None):
        colunas, linhas = correr(base, "a_monitorizacao", tipo=tipo, horizonte=horizonte)
        return {(r[colunas.index("Modelo")], r[colunas.index("Horizonte (sem.)")]):
                (r[colunas.index("Última origem")], r[colunas.index("Período da janela")], r[colunas.index("Sinal")])
                for r in linhas}
    assert ultima("categoria") == {
        ("A_MOMENTUM", 1): (ORIGENS[-1], "2019-12-23_a_2020-02", "bate a referência"),
        ("A_MOMENTUM", 4): (ORIGENS[-1], "2019-12-23_a_2020-02", "deriva (batia em 2019)")}      # grupo A, empate
    assert ultima("cor") == {
        ("A_MOMENTUM", 1): (ORIGENS[-2], "transição", "não bate (sem ganho claro em 2019)"),             # grupo B
        ("A_MOMENTUM", 4): (ORIGENS[-1], "2019-12-23_a_2020-02", "não bate a referência")}       # sem comparação
    assert len(ultima("categoria", 4)) == 1
