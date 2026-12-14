"""Operação e monitorização (ADR-0025): as vistas do script 18 numa base TEMPORÁRIA com dados sintéticos.

A base `visuelle_dw_teste_operacao_vistas` é criada no servidor do DW com o esquema completo (01–18, `criar()` de
src/bootstrap/criar_dw.py), recebe dados sintéticos pequenos e é apagada no fim. Nunca toca no DW principal, na
base de demonstração nem na origem. Verifica:
  * dw.vw_execucoes_falhadas (RO7): falhas sem sucesso posterior e execuções presas «em curso» há mais de 2 h;
  * dw.vw_monitorizacao_modelos (RM7): igual a um recálculo em pandas (últimas 4 origens com alvo observado,
    nas mesmas linhas do sazonal ingénuo) e a marca «deriva» só com a janela completa;
  * dw.vw_loja_semana: a coluna nova produtos_vendidos_em_alerta (dashboard 7).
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
ORIGENS = [date(2019, 9, 2) + timedelta(weeks=k) for k in range(8)]       # 8 segundas-feiras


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
            ex = _execucoes(c)
            b.detalhe = _previsoes_atributo(c, ex)
            _lojas_e_produtos(c, ex)
        yield b
    finally:
        b.apagar()


# ====================================================================== esquema
def test_script_18_aplicado_com_as_vistas_novas(base):
    assert FICHEIROS_SQL[-1] == SCRIPT_18
    assert SCRIPT_18 in {r[0] for r in q(base.engine, "SELECT nome FROM ctl.script_sql")}
    vistas = {r[0] for r in q(base.engine, "SELECT viewname FROM pg_views WHERE schemaname = 'dw'")}
    assert {"vw_execucoes_falhadas", "vw_monitorizacao_modelos", "vw_loja_semana"} <= vistas
    comentarios = dict(q(base.engine, """SELECT c.relname, obj_description(c.oid) FROM pg_class c
                                         JOIN pg_namespace n ON n.oid = c.relnamespace
                                         WHERE n.nspname = 'dw' AND c.relname IN ('vw_execucoes_falhadas',
                                                                                 'vw_monitorizacao_modelos')"""))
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
    modelos = pd.DataFrame(q(engine, "SELECT modelo_key, codigo, nivel FROM dw.dim_modelo"),
                           columns=["modelo_key", "codigo", "tipo"])
    d = detalhe.merge(modelos, on="modelo_key").dropna(subset=["real"])
    d["origem"] = pd.to_datetime(d["origem"])
    d["erro"] = (d["previsto"] - d["real"]).abs()
    b0 = d[d["codigo"] == "A_B0_PURO"][["atributo_key", "origem", "alvo", "horizonte", "erro"]]
    pares = d[d["codigo"] != "A_B0_PURO"].merge(b0, on=["atributo_key", "origem", "alvo", "horizonte"],
                                                suffixes=("", "_b0"))
    pares["recencia"] = pares.groupby(["tipo", "codigo", "horizonte"])["origem"].rank(method="dense", ascending=False)
    janela = pares[pares["recencia"] <= 4]
    r = janela.groupby(["tipo", "codigo", "horizonte"]).agg(
        mae=("erro", "mean"), mae_b0=("erro_b0", "mean"), n=("erro", "size"), n_origens=("origem", "nunique"),
        primeira=("origem", "min"), ultima=("origem", "max")).reset_index()
    r["ganho"] = 1 - r["mae"] / r["mae_b0"]
    r["deriva"] = [None if n < 4 else bool(m >= b) for n, m, b in zip(r["n_origens"], r["mae"], r["mae_b0"])]
    return r


def test_monitorizacao_igual_ao_recalculo_em_pandas(base):
    vista = pd.DataFrame(q(base.engine, """
        SELECT tipo, modelo_codigo AS codigo, horizonte, mae, mae_b0_puro AS mae_b0, n, n_origens,
               primeira_origem AS primeira, ultima_origem AS ultima, ganho_vs_b0_puro AS ganho, deriva, sinal
        FROM dw.vw_monitorizacao_modelos"""))
    vista[["primeira", "ultima"]] = vista[["primeira", "ultima"]].apply(pd.to_datetime)
    esperado = _recalculo(base.detalhe, base.engine)
    assert len(vista) == len(esperado) == 8              # 2 tipos x (A_MOMENTUM em h 1 e 4 + A_GT em h 1 e 4)
    m = vista.merge(esperado, on=["tipo", "codigo", "horizonte"], suffixes=("", "_py"))
    assert len(m) == len(esperado)
    for col in ("mae", "mae_b0", "ganho"):
        assert np.allclose(m[col].astype(float), m[f"{col}_py"].astype(float), atol=1e-9, rtol=0), col
    for col in ("n", "n_origens", "primeira", "ultima"):
        assert (m[col] == m[f"{col}_py"]).all(), col
    assert [None if pd.isna(x) else bool(x) for x in m["deriva"]] == list(m["deriva_py"])
    assert "A_B0_PURO" not in set(vista["codigo"])


def test_monitorizacao_marca_deriva_so_com_a_janela_completa(base):
    linhas = {(r.tipo, r.modelo_codigo, r.horizonte): r for r in q(base.engine, """
        SELECT tipo, modelo_codigo, horizonte, deriva, sinal, n_origens, ultima_origem
        FROM dw.vw_monitorizacao_modelos""")}
    melhora = linhas[("categoria", "A_MOMENTUM", 1)]
    assert (melhora.deriva, melhora.sinal, melhora.ultima_origem) == (False, "bate a referência", ORIGENS[-1])
    assert (linhas[("categoria", "A_MOMENTUM", 4)].deriva, linhas[("categoria", "A_MOMENTUM", 4)].sinal) == (True, "deriva")
    piora = linhas[("cor", "A_MOMENTUM", 1)]
    assert (piora.deriva, piora.ultima_origem) == (True, ORIGENS[-2])       # a última origem não tem referência
    incompleta = linhas[("categoria", "A_GT", 1)]
    assert (incompleta.deriva, incompleta.sinal, incompleta.n_origens) == (None, "janela incompleta", 3)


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
