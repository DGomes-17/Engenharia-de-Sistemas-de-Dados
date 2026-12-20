"""Fase 4 — Google Trends: fonte externa lida pelo ETL, fact_interesse_pesquisa.

Três grupos:

1. Funções puras (sem bases): largo -> longo, janela de disponibilidade, -1/vazio/fora de [0, 100] -> NULL,
   0 mantém-se, classificação das séries.
2. DW principal (`visuelle_dw`), depois de
       python -m src.bootstrap.criar_dw --atualizar
       python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24
   Verificações só de leitura (contagens, reconciliação valor a valor com o CSV, nulos vs zeros,
   integridade, quarentena, ausência de informação futura) e uma reexecução idempotente.
3. Bases TEMPORÁRIAS no servidor do DW (criadas e apagadas pelos testes; nunca tocam no DW principal
   nem na origem): disponibilidade semana a semana, equivalência incremental vs carga única, modos
   recusados, falha simulada e ficheiro alterado. As cópias de landing destes testes vão para uma pasta
   temporária do pytest.
"""
from __future__ import annotations

import dataclasses
import shutil
from datetime import date, timedelta
from decimal import Decimal

import pandas as pd
import pytest
from sqlalchemy import text

from src.bootstrap.criar_dw import criar
from src.config import FICHEIRO_EXTERNO_GTRENDS, carregar_config
from src.etl.extratores import extract_gtrends as gt
from src.etl.transforms.transform_gtrends import qualidade_series, transformar_interesse
from src.main_etl import FONTE_GT, CargaRecusada, etapa_dimensoes, etapa_google_trends
from src.utils.bd import criar_engine
from src.utils.integridade import ler_manifesto, sha256
CFG = carregar_config()
FONTE = FONTE_GT.nome
SEMANAS, TERMOS = 220, 96
PRIMEIRA, ULTIMA = date(2015, 10, 5), date(2019, 12, 16)
TERMOS_EM_FALTA = {"polyviscous", "muslin cotton or silk", "fluid polyviscous"}
TERMOS_ESPARSOS = {"gitana skirt", "dainetto", "chambree", "viscose twill", "milano stitch", "shiny jersey"}


def q(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).all()


def um(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar_one()


@pytest.fixture(scope="module")
def csv_longo():
    """O CSV original em formato longo, lido diretamente (independente do ETL)."""
    largo = pd.read_csv(CFG.caminho_fonte(FICHEIRO_EXTERNO_GTRENDS))
    longo = largo.melt(id_vars="date", var_name="termo", value_name="valor")
    longo["semana"] = pd.to_datetime(longo["date"]).dt.date
    return longo[["semana", "termo", "valor"]]


# ====================================================================== 1. funções puras
@pytest.mark.unitario
def test_largo_para_longo_preserva_valores():
    largo = pd.DataFrame({"date": ["2016-01-04", "2016-01-11"], "a": ["0", "-1"], "b": ["54.5", "100"]})
    longo = gt.largo_para_longo(largo)
    assert len(longo) == 4 and set(longo["termo"]) == {"a", "b"}
    assert sorted(longo["valor"].tolist()) == [-1.0, 0.0, 54.5, 100.0]


@pytest.mark.parametrize("largo, erro", [
    (pd.DataFrame({"date": ["2016-01-05"], "a": ["1"]}), "segundas-feiras"),          # terça-feira
    (pd.DataFrame({"date": ["2016-01-04", "2016-01-04"], "a": ["1", "2"]}), "repetidas"),
    (pd.DataFrame({"semana": ["2016-01-04"], "a": ["1"]}), "coluna 'date'"),
])
@pytest.mark.unitario
def test_largo_para_longo_recusa_estrutura_invalida(largo, erro):
    with pytest.raises(ValueError, match=erro):
        gt.largo_para_longo(largo)


@pytest.mark.unitario
def test_janela_so_semanas_terminadas_e_posteriores_ao_watermark():
    longo = pd.DataFrame({"semana": pd.to_datetime(["2016-01-04", "2016-01-11", "2016-01-18"]),
                          "termo": "a", "valor": 1.0})
    datas = lambda ref, wm=None: [d.date().isoformat() for d in gt.janela(longo, ref, wm)["semana"]]
    assert datas(date(2016, 1, 10)) == []                                  # a semana de 04/01 termina a 10/01
    assert datas(date(2016, 1, 11)) == ["2016-01-04"]
    assert datas(date(2016, 1, 17)) == ["2016-01-04"]                      # a meio da semana seguinte
    assert datas(date(2016, 1, 25)) == ["2016-01-04", "2016-01-11", "2016-01-18"]
    assert datas(date(2016, 1, 25), pd.Timestamp("2016-01-11").to_pydatetime()) == ["2016-01-18"]


@pytest.mark.unitario
def test_valores_invalidos_ficam_nulos_e_zero_mantem_se():
    longo = pd.DataFrame({"semana": pd.to_datetime(["2016-01-04"] * 6),
                          "termo": ["a", "b", "c", "d", "e", "f"],
                          "valor": [0.0, -1.0, float("nan"), 150.0, 100.0, -3.0]})
    r = transformar_interesse(longo)
    stg = r.stg.set_index("termo")
    assert stg.loc["a", "indice_interesse"] == 0 and not stg.loc["a", "valor_em_falta"]       # zero é um valor
    assert stg.loc["e", "indice_interesse"] == 100 and not stg.loc["e", "valor_em_falta"]
    assert stg.loc[["b", "c", "d", "f"], "valor_em_falta"].all()
    assert stg.loc[["b", "c", "d", "f"], "indice_interesse"].isna().all()
    q09 = r.problemas[0]
    assert q09.regra == "Q09" and sorted(q09.registos["termo"]) == ["b", "c", "d", "f"]
    motivos = {t: d["motivos"] for t, d in zip(q09.registos["termo"], q09.registos["detalhe"])}
    assert motivos == {"b": {"indisponivel_-1": 1}, "c": {"vazio": 1}, "d": {"fora_intervalo": 1},
                       "f": {"fora_intervalo": 1}}


@pytest.mark.unitario
def test_qualidade_das_series():
    serie = pd.DataFrame({"termo": ["vazia"] * 4 + ["metade"] * 4 + ["esparsa"] * 4 + ["boa"] * 4,
                          "indice_interesse": [None] * 4 + [0, 0, 5, 7] + [0, 0, 0, 9] + [1, 2, 0, 4]})
    q = qualidade_series(serie).set_index("termo")
    assert q.loc["vazia", "qualidade_gt"] == "em_falta" and not q.loc["vazia", "tem_serie_gt"]
    assert q.loc["metade", "qualidade_gt"] == "valida"          # exatamente 50% não é esparsa (> 50%)
    assert q.loc["esparsa", "qualidade_gt"] == "esparsa"
    assert q.loc["boa", "qualidade_gt"] == "valida"


# ====================================================================== 2. DW principal
@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(CFG.dw)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def ref_gt(dw):
    ref = um(dw, "SELECT data_referencia FROM ctl.watermark WHERE fonte = :f", f=FONTE)
    assert ref is not None, "Corra primeiro: python -m src.main_etl --etapa google_trends --modo inicial"
    return ref


integracao = pytest.mark.integracao                 # grupos 2 e 3 (o 1 é unitario)


@integracao
def test_estrutura_da_fase4(dw):
    assert "07_google_trends.sql" in {r[0] for r in q(dw, "SELECT nome FROM ctl.script_sql")}
    tabelas = {r[0] for r in q(dw, "SELECT table_schema || '.' || table_name FROM information_schema.tables "
                                   "WHERE table_schema IN ('raw','stg','dw','ctl')")}
    assert {"ctl.ficheiro_externo", "raw.gtrends_interesse", "stg.interesse_pesquisa",
            "dw.fact_interesse_pesquisa"} <= tabelas
    assert q(dw, """SELECT pg_get_constraintdef(oid) FROM pg_constraint
                    WHERE conrelid = 'dw.fact_interesse_pesquisa'::regclass AND contype = 'p'""") == \
        [("PRIMARY KEY (atributo_key, data_key)",)]
    fks = {r[0] for r in q(dw, """SELECT n.nspname || '.' || c.relname FROM pg_constraint k
                                  JOIN pg_class c ON c.oid = k.confrelid JOIN pg_namespace n ON n.oid = c.relnamespace
                                  WHERE k.conrelid = 'dw.fact_interesse_pesquisa'::regclass AND k.contype = 'f'
                                    AND k.convalidated""")}
    assert fks == {"dw.dim_atributo", "dw.dim_data", "ctl.execucao"}
    assert um(dw, "SELECT relpersistence FROM pg_class WHERE oid = 'stg.interesse_pesquisa'::regclass") == "u"
    assert um(dw, "SELECT count(*) FROM pg_indexes WHERE indexname IN ('ux_dim_atributo_termo', 'ix_fact_interesse_data')") == 2


@integracao
def test_contagens_e_grao(dw, ref_gt):
    assert ref_gt >= ULTIMA + timedelta(days=7), "o teste espera a série completa carregada"
    n, atributos, semanas = q(dw, "SELECT count(*), count(DISTINCT atributo_key), count(DISTINCT data_key) "
                                  "FROM dw.fact_interesse_pesquisa")[0]
    assert (n, atributos, semanas) == (SEMANAS * TERMOS, TERMOS, SEMANAS) == (21_120, 96, 220)
    por_tipo = dict(q(dw, """SELECT a.tipo, count(DISTINCT f.atributo_key) FROM dw.fact_interesse_pesquisa f
                             JOIN dw.dim_atributo a USING (atributo_key) GROUP BY a.tipo"""))
    assert por_tipo == {"categoria": 27, "cor": 10, "tecido": 59}
    datas = q(dw, """SELECT min(d.data), max(d.data), bool_and(d.dia_semana_iso = 1), bool_and(d.data = d.inicio_semana)
                     FROM dw.fact_interesse_pesquisa f JOIN dw.dim_data d USING (data_key)""")[0]
    assert datas == (PRIMEIRA, ULTIMA, True, True)
    assert (ULTIMA - PRIMEIRA).days // 7 + 1 == SEMANAS                       # semanas contínuas


@integracao
def test_cada_termo_corresponde_a_um_atributo(dw, csv_longo):
    termos_csv = set(csv_longo["termo"])
    ligados = dict(q(dw, """SELECT a.termo_pesquisa, count(*) FROM dw.fact_interesse_pesquisa f
                            JOIN dw.dim_atributo a USING (atributo_key) GROUP BY 1"""))
    assert set(ligados) == termos_csv and set(ligados.values()) == {SEMANAS}
    assert um(dw, "SELECT count(*) FROM dw.fact_interesse_pesquisa WHERE atributo_key <= 0") == 0


@integracao
def test_reconciliacao_valor_a_valor_com_o_csv(dw, csv_longo):
    with dw.connect() as c:
        f = pd.read_sql(text("""SELECT a.termo_pesquisa AS termo, d.data AS semana, f.indice_interesse, f.valor_em_falta
                                FROM dw.fact_interesse_pesquisa f JOIN dw.dim_atributo a USING (atributo_key)
                                JOIN dw.dim_data d USING (data_key)"""), c)
    m = csv_longo.merge(f, on=["semana", "termo"], how="outer", indicator=True, validate="one_to_one")
    assert (m["_merge"] == "both").all()
    em_falta = m["valor"] == -1
    assert (m["valor_em_falta"] == em_falta).all()
    assert (m.loc[~em_falta, "indice_interesse"] == m.loc[~em_falta, "valor"]).all()   # igualdade exata
    assert m.loc[em_falta, "indice_interesse"].isna().all()
    soma_csv = sum((Decimal(repr(float(v))) for v in m.loc[~em_falta, "valor"]), Decimal(0))
    assert um(dw, "SELECT sum(indice_interesse::text::numeric) FROM dw.fact_interesse_pesquisa") == soma_csv


@integracao
def test_nulos_distintos_de_zeros(dw, csv_longo):
    nulos = q(dw, """SELECT a.termo_pesquisa, count(*) FROM dw.fact_interesse_pesquisa f
                     JOIN dw.dim_atributo a USING (atributo_key) WHERE f.indice_interesse IS NULL GROUP BY 1""")
    assert dict(nulos) == {t: SEMANAS for t in TERMOS_EM_FALTA}                 # 3 x 220 = 660
    assert sum(n for _, n in nulos) == 660 == int((csv_longo["valor"] == -1).sum())
    zeros = um(dw, "SELECT count(*) FROM dw.fact_interesse_pesquisa WHERE indice_interesse = 0")
    assert zeros == int((csv_longo["valor"] == 0).sum()) == 1_243
    assert um(dw, "SELECT count(*) FROM dw.fact_interesse_pesquisa WHERE valor_em_falta <> (indice_interesse IS NULL)") == 0


@integracao
def test_raw_preserva_os_valores_originais(dw, csv_longo):
    with dw.connect() as c:
        r = pd.read_sql(text("SELECT semana, termo, valor FROM raw.gtrends_interesse"), c)
    assert len(r) == SEMANAS * TERMOS and not r.duplicated(["semana", "termo"]).any()   # cada valor extraído uma vez
    m = csv_longo.merge(r, on=["semana", "termo"], suffixes=("_csv", "_raw"), validate="one_to_one")
    assert len(m) == len(csv_longo) and (m["valor_csv"] == m["valor_raw"]).all()       # -1 preservado em raw


@integracao
def test_qualidade_das_series_em_dim_atributo(dw):
    qual = {r[0]: set(r[1]) for r in q(dw, "SELECT qualidade_gt, array_agg(termo_pesquisa) FROM dw.dim_atributo "
                                           "WHERE atributo_key > 0 GROUP BY 1")}
    assert qual["em_falta"] == TERMOS_EM_FALTA and qual["esparsa"] == TERMOS_ESPARSOS and len(qual["valida"]) == 87
    assert {r[0] for r in q(dw, "SELECT termo_pesquisa FROM dw.dim_atributo WHERE atributo_key > 0 AND NOT tem_serie_gt")} \
        == TERMOS_EM_FALTA
    assert um(dw, "SELECT count(*) FROM dw.dim_atributo WHERE atributo_key < 0 AND qualidade_gt IS NOT NULL") == 0


@integracao
def test_quarentena_sem_duplicacoes(dw):
    por_regra = {r[0]: {x for x in r[1]} for r in q(dw, """SELECT regra, array_agg(chave_origem) FROM ctl.quarentena
                                                          WHERE fonte = :f GROUP BY regra""", f=FONTE)}
    assert por_regra == {"Q09": TERMOS_EM_FALTA, "Q10": TERMOS_ESPARSOS}            # sem Q08: todos os termos ligam
    assert um(dw, "SELECT count(*) FROM (SELECT 1 FROM ctl.quarentena GROUP BY regra, fonte, chave_origem "
                  "HAVING count(*) > 1) x") == 0
    detalhes = [r[0] for r in q(dw, """SELECT d.detalhe FROM ctl.quarentena_detecao d JOIN ctl.quarentena q
                                      USING (quarentena_id) WHERE q.regra = 'Q09' AND q.fonte = :f""", f=FONTE)]
    assert detalhes and all(d["motivos"] == {"indisponivel_-1": d["semanas"]} for d in detalhes)
    assert sum(d["semanas"] for d in detalhes) == 660


@integracao
def test_nenhuma_informacao_posterior_a_data_de_referencia(dw, ref_gt):
    assert um(dw, """SELECT count(*) FROM dw.fact_interesse_pesquisa f JOIN dw.dim_data d USING (data_key)
                     WHERE d.data + 7 > :r""", r=ref_gt) == 0
    assert um(dw, "SELECT count(*) FROM raw.gtrends_interesse WHERE semana + 7 > :r", r=ref_gt) == 0
    wm = q(dw, "SELECT ultima_data_negocio, data_referencia FROM ctl.watermark WHERE fonte = :f", f=FONTE)[0]
    assert wm[0].date() == um(dw, "SELECT max(d.data) FROM dw.fact_interesse_pesquisa JOIN dw.dim_data d USING (data_key)")
    assert wm[0].date() + timedelta(days=7) <= wm[1] == ref_gt


@integracao
def test_csv_original_intacto_e_copia_de_landing(dw):
    caminho = CFG.caminho_fonte(FICHEIRO_EXTERNO_GTRENDS)
    tamanho, sha_manifesto = ler_manifesto()[FICHEIRO_EXTERNO_GTRENDS]
    assert sha256(caminho) == sha_manifesto and caminho.stat().st_size == tamanho
    registo = q(dw, "SELECT sha256, semanas, termos, primeira_semana, ultima_semana, copia_landing FROM ctl.ficheiro_externo "
                    "WHERE fonte = :f", f=FONTE)
    assert len(registo) == 1 and registo[0][:5] == (sha_manifesto, SEMANAS, TERMOS, PRIMEIRA, ULTIMA)
    copia = gt.RAIZ_PROJETO / registo[0][5]
    assert copia.is_file() and sha256(copia) == sha_manifesto
    assert len(list(gt.PASTA_LANDING.glob(f"*_{sha_manifesto[:16]}.csv"))) == 1             # uma cópia por conteúdo


@integracao
def test_reexecucao_a_mesma_data_e_idempotente(dw, ref_gt):
    consulta = {
        "facto": "SELECT count(*), sum(indice_interesse::text::numeric), sum(execucao_id::numeric) FROM dw.fact_interesse_pesquisa",
        "raw": "SELECT count(*) FROM raw.gtrends_interesse",
        "wm": "SELECT ultima_data_negocio, data_referencia FROM ctl.watermark WHERE fonte = 'gtrends.vis2_gtrends_data'",
        "qual": "SELECT string_agg(termo_pesquisa || ':' || qualidade_gt, ',' ORDER BY termo_pesquisa) FROM dw.dim_atributo",
        "quar": "SELECT count(*) FROM ctl.quarentena",
        "det": "SELECT count(*) FROM ctl.quarentena_detecao",
        "fich": "SELECT count(*) FROM ctl.ficheiro_externo",
    }
    antes = {k: q(dw, s) for k, s in consulta.items()}
    copias = sorted(gt.PASTA_LANDING.glob("*.csv"))
    resumo = etapa_google_trends(ref_gt, "incremental")
    assert resumo["lidas"] == resumo["facto"] == resumo["raw"] == resumo["quarentena"] == 0
    assert resumo["copia_landing_nova"] == 0 and sorted(gt.PASTA_LANDING.glob("*.csv")) == copias
    assert {k: q(dw, s) for k, s in consulta.items()} == antes
    with pytest.raises(CargaRecusada):
        etapa_google_trends(ref_gt, "inicial")


# ====================================================================== 3. bases temporárias
class DwTemporario:
    def __init__(self, nome: str):
        assert nome.startswith("visuelle_dw_teste_f4_")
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


@pytest.fixture()
def temporario(request):
    bases = []

    def criar_base(sufixo: str, com_dimensoes: bool = True) -> DwTemporario:
        base = DwTemporario(f"visuelle_dw_teste_f4_{sufixo}")
        bases.append(base)
        if com_dimensoes:
            etapa_dimensoes(date(2020, 2, 24), base.cfg)
        return base
    yield criar_base
    for b in bases:
        b.apagar()


def estado(engine) -> dict:
    return {
        "facto": q(engine, """SELECT a.termo_pesquisa, d.data, f.indice_interesse, f.valor_em_falta
                              FROM dw.fact_interesse_pesquisa f JOIN dw.dim_atributo a USING (atributo_key)
                              JOIN dw.dim_data d USING (data_key) ORDER BY 1, 2"""),
        "raw": q(engine, "SELECT semana, termo, valor FROM raw.gtrends_interesse ORDER BY 1, 2"),
        "wm": q(engine, "SELECT fonte, ultima_data_negocio, data_referencia FROM ctl.watermark"),
        "qual": q(engine, "SELECT termo_pesquisa, tem_serie_gt, qualidade_gt FROM dw.dim_atributo ORDER BY 1"),
        "q09": q(engine, "SELECT chave_origem FROM ctl.quarentena WHERE regra = 'Q09' ORDER BY 1"),
    }


def futuro(engine, ref) -> int:
    return (um(engine, """SELECT count(*) FROM dw.fact_interesse_pesquisa f JOIN dw.dim_data d USING (data_key)
                          WHERE d.data + 7 > :r""", r=ref)
            + um(engine, "SELECT count(*) FROM raw.gtrends_interesse WHERE semana + 7 > :r", r=ref))


@integracao
def test_disponibilidade_semana_a_semana(temporario, tmp_path):
    base = temporario("disponibilidade")
    e, cfg = base.engine, base.cfg
    r = etapa_google_trends(date(2015, 10, 11), "inicial", cfg, tmp_path)            # domingo: 1.ª semana por terminar
    assert r["facto"] == 0 and q(e, "SELECT ultima_data_negocio, data_referencia FROM ctl.watermark") == \
        [(None, date(2015, 10, 11))]
    r = etapa_google_trends(date(2015, 10, 12), "incremental", cfg, tmp_path)         # a 1.ª semana terminou
    assert r["facto"] == TERMOS and r["q_Q09"] == 3
    r = etapa_google_trends(date(2015, 10, 15), "incremental", cfg, tmp_path)         # a meio da semana seguinte
    assert r["facto"] == 0 and r["quarentena"] == 0
    r = etapa_google_trends(date(2015, 10, 19), "incremental", cfg, tmp_path)
    assert r["facto"] == TERMOS
    assert um(e, "SELECT count(*) FROM dw.fact_interesse_pesquisa") == 2 * TERMOS
    assert futuro(e, date(2015, 10, 19)) == 0
    # a qualidade é a das semanas já carregadas (só descritiva): com 2 semanas não é a da série completa
    assert um(e, "SELECT count(*) FROM dw.dim_atributo WHERE qualidade_gt = 'em_falta'") == 3
    # os mesmos problemas Q09 detetados em 2 execuções ficam 1 vez, com 2 deteções cada
    assert q(e, """SELECT count(*), count(DISTINCT d.execucao_id) FROM ctl.quarentena q JOIN ctl.quarentena_detecao d
                   USING (quarentena_id) WHERE q.regra = 'Q09'""") == [(6, 2)]
    assert um(e, "SELECT count(*) FROM ctl.quarentena WHERE regra = 'Q09'") == 3
    assert len(list(tmp_path.glob("*.csv"))) == 1                                   # uma só cópia de landing


SEQUENCIA = ([date(2015, 10, 10), date(2015, 10, 12), date(2015, 10, 14)]
             + [date(2015, 10, 19) + timedelta(weeks=k) for k in range(6)]
             + [date(2016, 6, 1), date(2017, 6, 5), date(2019, 12, 22), date(2019, 12, 23), date(2020, 2, 24)])


@integracao
def test_equivalencia_incremental_vs_carga_unica(temporario, tmp_path):
    unica, incremental = temporario("unica"), temporario("incremental")
    etapa_google_trends(SEQUENCIA[-1], "inicial", unica.cfg, tmp_path)
    for i, ref in enumerate(SEQUENCIA):
        etapa_google_trends(ref, "inicial" if i == 0 else "incremental", incremental.cfg, tmp_path)
        assert futuro(incremental.engine, ref) == 0, ref
    a, b = estado(incremental.engine), estado(unica.engine)
    assert a == b
    assert len(a["facto"]) == SEMANAS * TERMOS
    # a 2019-12-22 a última semana (16/12) ainda não tinha terminado; entra a 2019-12-23
    execs = dict(q(incremental.engine, """SELECT data_referencia, linhas_carregadas FROM ctl.execucao
                                          WHERE etapa = 'fact_interesse_pesquisa' AND estado = 'sucesso'"""))
    assert execs[date(2019, 12, 23)] == TERMOS and execs[date(2020, 2, 24)] == 0
    # Q10 é avaliado com as semanas já carregadas: a carga incremental pode ter sinalizado termos que a série
    # completa já não considera esparsos (histórico), mas nunca deixa de sinalizar os da série completa
    q10 = lambda eng: {r[0] for r in q(eng, "SELECT chave_origem FROM ctl.quarentena WHERE regra = 'Q10'")}
    assert q10(unica.engine) == TERMOS_ESPARSOS <= q10(incremental.engine)


@integracao
def test_modos_recusados_nao_alteram_nada(temporario, tmp_path):
    sem_dims = temporario("sem_dimensoes", com_dimensoes=False)
    with pytest.raises(CargaRecusada, match="dimensoes"):
        etapa_google_trends(date(2016, 1, 4), "inicial", sem_dims.cfg, tmp_path)
    assert um(sem_dims.engine, "SELECT count(*) FROM ctl.execucao") == 0
    base = temporario("modos")
    e, cfg = base.engine, base.cfg
    with pytest.raises(CargaRecusada):
        etapa_google_trends(date(2016, 1, 4), "incremental", cfg, tmp_path)           # sem carga inicial
    etapa_google_trends(date(2016, 1, 4), "inicial", cfg, tmp_path)
    antes = (estado(e), um(e, "SELECT count(*) FROM ctl.execucao"))
    with pytest.raises(CargaRecusada):
        etapa_google_trends(date(2016, 2, 1), "inicial", cfg, tmp_path)               # segunda inicial
    with pytest.raises(CargaRecusada):
        etapa_google_trends(date(2015, 12, 1), "incremental", cfg, tmp_path)          # referência a recuar
    assert (estado(e), um(e, "SELECT count(*) FROM ctl.execucao")) == antes


@integracao
def test_falha_simulada_nao_deixa_facto_nem_watermark(temporario, tmp_path):
    base = temporario("falha")
    e, cfg = base.engine, base.cfg
    etapa_google_trends(date(2016, 1, 4), "inicial", cfg, tmp_path)
    antes = (estado(e), um(e, "SELECT count(*) FROM ctl.quarentena_detecao"))

    def falhar(conn):
        assert conn.execute(text("SELECT count(*) FROM dw.fact_interesse_pesquisa")).scalar_one() > len(antes[0]["facto"])
        raise RuntimeError("falha simulada depois da carga do facto")

    with pytest.raises(RuntimeError, match="falha simulada"):
        etapa_google_trends(date(2016, 3, 7), "incremental", cfg, tmp_path, apos_carga=falhar)
    assert (estado(e), um(e, "SELECT count(*) FROM ctl.quarentena_detecao")) == antes
    assert q(e, "SELECT estado FROM ctl.execucao ORDER BY execucao_id DESC LIMIT 1") == [("falha",)]
    assert um(e, "SELECT count(*) FROM ctl.erro") == 1
    etapa_google_trends(date(2016, 3, 7), "incremental", cfg, tmp_path)               # repete o mesmo lote
    assert um(e, "SELECT max(d.data) FROM dw.fact_interesse_pesquisa JOIN dw.dim_data d USING (data_key)") == date(2016, 2, 29)
    assert futuro(e, date(2016, 3, 7)) == 0


@integracao
def test_ficheiro_diferente_do_manifesto_e_recusado(temporario, tmp_path):
    """Um CSV alterado (numa CÓPIA, nunca no original) não é carregado."""
    pasta = tmp_path / "fontes"
    pasta.mkdir()
    alterado = pasta / FICHEIRO_EXTERNO_GTRENDS
    shutil.copyfile(CFG.caminho_fonte(FICHEIRO_EXTERNO_GTRENDS), alterado)
    conteudo = alterado.read_bytes()
    alterado.write_bytes(conteudo.replace(b",100,", b",99,", 1))
    assert alterado.read_bytes() != conteudo
    base = temporario("alterado")
    cfg = dataclasses.replace(base.cfg, dados_origem_dir=pasta)
    with pytest.raises(gt.FicheiroAlterado):
        etapa_google_trends(date(2020, 2, 24), "inicial", cfg, tmp_path / "landing")
    e = base.engine
    assert um(e, "SELECT count(*) FROM dw.fact_interesse_pesquisa") == 0
    assert um(e, "SELECT count(*) FROM ctl.watermark") == 0
    assert um(e, "SELECT count(*) FROM ctl.ficheiro_externo") == 0
    assert q(e, "SELECT estado FROM ctl.execucao WHERE etapa = 'fact_interesse_pesquisa'") == [("falha",)]
    assert not (tmp_path / "landing").exists() or not list((tmp_path / "landing").glob("*.csv"))
    tamanho, sha_manifesto = ler_manifesto()[FICHEIRO_EXTERNO_GTRENDS]
    assert sha256(CFG.caminho_fonte(FICHEIRO_EXTERNO_GTRENDS)) == sha_manifesto       # original intacto
