"""Fase 9 — reviews da Amazon em MongoDB (ADR-0019): carregador, etapa `reviews` do ETL e fact_opiniao_atributo.

Três grupos:

1. Funções puras (marcador `unitario`, sem bases): leitura dos ficheiros (janela, repetidas, pressupostos),
   filtro de vestuário, correspondência de termos com limites de palavra, semana em UTC, agregação ao grão,
   regras Q11–Q13, janela de extração, amostra para validação manual ou assistida (formato, leitura das marcas e precisão).
2. MongoDB e DW TEMPORÁRIOS (marcadores `integracao` e `mongo`; criados e apagados pelos testes) com ficheiros
   sintéticos: carga idempotente, manifesto, equivalência incremental vs carga única, modos recusados, falha
   simulada, ausência de informação futura.
3. Stack principal (marcadores `integracao` e `mongo`), depois de
       python -m src.bootstrap.configurar_mongo
       python -m src.bootstrap.importar_reviews
       python -m src.bootstrap.criar_dw --atualizar
       python -m src.main_etl --etapa reviews --modo inicial --data-referencia 2020-02-24
   Verificações só de leitura (contagens, reconciliação semana a semana entre o MongoDB e o raw, grão, Q11)
   e uma reexecução idempotente.
Os testes com MongoDB saltam se o serviço não estiver acessível.
"""
from __future__ import annotations

import dataclasses
import gzip
import json
import uuid
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text
from statsmodels.stats.proportion import proportion_confint

from src.analise.experiencia_reviews import COLUNA, comparar, dados, sinal_reviews

from src.bootstrap.configurar_mongo import preparar
from src.bootstrap.criar_dw import criar
from src.bootstrap.importar_reviews import (FicheiroAlterado, LeituraProdutos, LeituraReviews, PressupostoFalhou,
                                            importar)
from src.config import carregar_config
from src.etl.extratores import extract_reviews as ext
from src.etl.transforms.transform_reviews import (e_vestuario, padrao_termos, semana, texto_produto,
                                                  transformar_reviews)
from src.main_etl import FONTE_REVIEWS, CargaRecusada, etapa_dimensoes, etapa_reviews
from src.reviews import (FICHEIRO_PRODUTOS, FICHEIRO_REVIEWS, FICHEIROS_REVIEWS, JANELA_FIM, cliente, config_reviews,
                         ms)
from src.utils.bd import criar_engine
from src.utils.integridade import gerar_manifesto
from src.utils.verificar_fase9 import PERGUNTA, contexto, formatar_amostra, ler_marcas, precisao, realcar

CFG = carregar_config()
CFG_REV = config_reviews()
unitario = pytest.mark.unitario


def integracao_mongo(f):
    return pytest.mark.integracao(pytest.mark.mongo(f))


def q(engine, sql, **p):
    with engine.connect() as c:
        return [tuple(r) for r in c.execute(text(sql), p)]


def um(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar_one()


# ====================================================================== dados sintéticos
A, B, C = date(2019, 3, 4), date(2019, 3, 11), date(2019, 3, 18)          # três segundas-feiras


def ts(dia: date, horas: float = 12) -> int:
    return ms(dia) + int(horas * 3600 * 1000)


def review(u, pa, t, nota, verificada=False):
    return {"rating": nota, "title": "t", "text": "texto livre", "images": [], "asin": pa + "-v", "parent_asin": pa,
            "user_id": u, "timestamp": t, "helpful_vote": 0, "verified_purchase": verificada}


REVIEWS = [
    review("u1", "P1", ts(A + timedelta(days=1)), 5, True),
    review("u2", "P1", ts(A + timedelta(days=7)) - 12 * 3600 * 1000 - 1, 4.0),     # domingo 23:59:59.999 UTC
    review("u3", "P2", ts(A + timedelta(days=2)), 2),
    review("u4", "P3", ts(A + timedelta(days=2)), 5),                               # meias: não é vestuário
    review("u5", "P4", ts(A + timedelta(days=3)), 3),                               # sem metadados (Q12)
    review("u6", "P1", ts(B + timedelta(days=1)), 1),
    review("u6", "P1", ts(B + timedelta(days=1)), 1),                               # linha repetida (Q11)
    review("u7", "P7", ts(B + timedelta(days=2)), 6),                               # nota fora (Q13)
    review("u8", "P2", ts(C + timedelta(days=1)), 4),
    review("u9", "P7", ts(C + timedelta(days=2)), 5, True),
    review("u10", "P1", ts(date(2015, 1, 1)), 5),                                   # fora da janela
    review("u11", "P5", ts(C + timedelta(days=1)), 3),                              # sapatos: não é vestuário
]
PRODUTOS = [
    {"parent_asin": "P1", "title": "Women's Long Sleeve Lace Maxi Dress Black", "categories": [],
     "features": ["Soft fabric"], "details": {"Department": "Womens"}},
    {"parent_asin": "P2", "title": "Men's Cotton T-Shirt Short Sleeves", "categories": ["Clothing"], "features": [],
     "details": {"Color": "White"}},
    {"parent_asin": "P3", "title": "Lace Ankle Socks Black", "categories": [], "features": [], "details": {}},
    {"parent_asin": "P5", "title": "Black Leather Dress Shoes", "categories": [], "features": [], "details": {}},
    {"parent_asin": "P7", "title": "Linen Shorts", "categories": [], "features": [],
     "details": {"Material": "100% Linen", "Capacity 10.3 Ounces": "x"}},                # chave com ponto
    {"parent_asin": "PX", "title": "Cotton Dress", "categories": [], "features": [], "details": {}},  # sem reviews
]
TERMOS = ["black", "cotton", "lace", "linen", "long sleeve", "maxi", "short sleeves", "shorts", "white"]


def escrever_gz(caminho, linhas):
    with gzip.open(caminho, "wt", encoding="utf-8") as f:
        for linha in linhas:
            f.write((linha if isinstance(linha, str) else json.dumps(linha)) + "\n")


@pytest.fixture()
def ficheiros(tmp_path):
    """Pasta com os dois ficheiros sintéticos e o respetivo manifesto."""
    escrever_gz(tmp_path / FICHEIRO_REVIEWS, REVIEWS)
    escrever_gz(tmp_path / FICHEIRO_PRODUTOS, PRODUTOS)
    manifesto = tmp_path / "manifesto.csv"
    gerar_manifesto(tmp_path, manifesto, FICHEIROS_REVIEWS)
    return tmp_path, manifesto


# ====================================================================== 1. funções puras
@unitario
def test_leitura_janela_repetidas_e_produtos(ficheiros):
    pasta, _ = ficheiros
    leitura = LeituraReviews(pasta / FICHEIRO_REVIEWS)
    chaves = [k for k, _ in leitura]
    assert len(chaves) == len(set(chaves)) == 10
    assert dict(leitura.contagens) == {"lidas": 12, "fora_da_janela": 1, "na_janela": 11, "linhas_repetidas": 1,
                                       "unicas": 10}
    assert leitura.repetidas == {f"u6|P1|{ts(B + timedelta(days=1))}": 2}
    assert leitura.produtos == {"P1", "P2", "P3", "P4", "P5", "P7"}
    produtos = LeituraProdutos(pasta / FICHEIRO_PRODUTOS, leitura.produtos)
    assert sorted(pa for pa, _ in produtos) == ["P1", "P2", "P3", "P5", "P7"]
    assert produtos.contagens["produtos_sem_metadados"] == 1 and produtos.contagens["produtos_lidos"] == 6


@unitario
@pytest.mark.parametrize("linhas, erro", [
    (["{nao e json"], "JSON inválido"),
    ([review("u1", "P1", ts(A), True)], "rating"),                                 # booleano não é nota
    ([{**review("u1", "P1", ts(A), 5), "timestamp": "2019-03-04"}], "timestamp"),
    ([review("u1", "P1", ts(A), 5), review("u1", "P1", ts(A), 4)], "conteúdo diferente"),
])
def test_pressupostos_falham_a_leitura(tmp_path, linhas, erro):
    escrever_gz(tmp_path / "r.jsonl.gz", linhas)
    with pytest.raises(PressupostoFalhou, match=erro):
        list(LeituraReviews(tmp_path / "r.jsonl.gz"))


@unitario
def test_filtro_de_vestuario():
    assert e_vestuario("Women's Maxi Dress") and e_vestuario("Men's Cotton T-Shirt")
    assert not e_vestuario("Black Leather Dress Shoes") and not e_vestuario("Lace Ankle Socks")
    assert not e_vestuario("Necklace") and not e_vestuario(None)


@unitario
def test_termos_com_limites_de_palavra_e_mais_longos_primeiro():
    padrao = padrao_termos(["lace", "long sleeve", "long", "shorts"])
    assert set(padrao.findall("long sleeve lace dress")) == {"long sleeve", "lace"}
    assert padrao.findall("necklace and palace") == []
    assert set(padrao.findall("denim shorts")) == {"shorts"} and padrao.findall("short") == []
    texto = texto_produto("Linen Top", ["Clothing"], ["breathable"], {"Material": "Lace", "Color": "Black"})
    assert texto == "linen top clothing breathable material lace color black"


@unitario
def test_semana_em_utc_comeca_a_segunda_feira():
    s = semana(pd.Series([ts(A, 0), ts(A + timedelta(days=7)) - 12 * 3600 * 1000 - 1, ts(B, 0)]))
    assert list(s.dt.date) == [A, A, B]


@unitario
def test_janela_de_extracao():
    assert ext.janela(date(2019, 3, 11), None) == (None, B)                         # segunda: semana A terminada
    assert ext.janela(date(2019, 3, 13), datetime(2019, 3, 4)) == (B, B)             # a meio da semana: nada novo
    assert ext.janela(date(2019, 3, 25), datetime(2019, 3, 4)) == (B, date(2019, 3, 25))


@unitario
def test_blocos_de_semanas_contiguos_e_sem_repartir_semanas():
    partes = ext.blocos(None, JANELA_FIM)                       # janela completa: 173 semanas = 13 × 13 + 4
    assert len(partes) == 14 and partes[0] == (None, date(2017, 1, 30)) and partes[-1] == (date(2020, 1, 27), JANELA_FIM)
    assert all(fim == inicio for (_, fim), (inicio, _) in zip(partes, partes[1:]))
    assert all(d.weekday() == 0 for parte in partes for d in parte if d is not None)
    assert ext.blocos(B, B) == [(B, B)]                                             # janela vazia
    assert ext.blocos(B, date(2019, 4, 1), semanas=1) == [(B, C), (C, date(2019, 3, 25)),
                                                           (date(2019, 3, 25), date(2019, 4, 1))]


def _frames(pasta):
    leitura = LeituraReviews(pasta / FICHEIRO_REVIEWS)
    docs = [{"_id": k, **d} for k, d in leitura]
    for d in docs:
        d["_ocorrencias"] = leitura.repetidas.get(d["_id"], 1)
    reviews = pd.DataFrame({"review_id": [d["_id"] for d in docs], "parent_asin": [d["parent_asin"] for d in docs],
                            "timestamp": [d["timestamp"] for d in docs], "nota": [d["rating"] for d in docs],
                            "compra_verificada": [d["verified_purchase"] for d in docs],
                            "ocorrencias": [d["_ocorrencias"] for d in docs]})
    meta = {p["parent_asin"]: p for p in PRODUTOS}
    produtos = pd.DataFrame([{"parent_asin": pa, "tem_metadados": pa in meta, "titulo": meta.get(pa, {}).get("title"),
                              "categorias": meta.get(pa, {}).get("categories"),
                              "caracteristicas": meta.get(pa, {}).get("features"),
                              "detalhes": meta.get(pa, {}).get("details")} for pa in sorted(leitura.produtos)])
    return reviews, produtos


@unitario
def test_agregacao_ao_grao_e_regras_de_qualidade(ficheiros):
    reviews, produtos = _frames(ficheiros[0])
    r = transformar_reviews(reviews, produtos, TERMOS)
    assert r.contagens() == {"Q11": 1, "Q12": 1, "Q13": 1}
    stg = r.stg.set_index(["termo", "semana"])
    a = pd.Timestamp(A)
    assert tuple(stg.loc[("maxi", a), ["n_reviews", "n_produtos", "soma_notas", "n_positivas", "n_verificadas",
                                         "n_reviews_vestuario_semana"]]) == (2, 1, 9, 2, 1, 3)
    assert tuple(stg.loc[("cotton", a), ["n_reviews", "soma_notas", "n_positivas"]]) == (1, 2, 0)
    assert tuple(stg.loc[("maxi", pd.Timestamp(B)), ["n_reviews", "soma_notas", "n_reviews_vestuario_semana"]]) == (1, 1, 1)
    assert tuple(stg.loc[("linen", pd.Timestamp(C)), ["n_reviews", "n_verificadas", "n_reviews_vestuario_semana"]]) == (1, 1, 2)
    assert len(r.stg) == 16                                    # 7 (semana A) + 4 (B) + 5 (C)
    assert stg.loc[("lace", a), "n_reviews"] == 2              # as meias de renda (P3) não são vestuário
    assert (r.stg["n_reviews"] <= r.stg["n_reviews_vestuario_semana"]).all()


@unitario
def test_conteudo_do_produto_nao_depende_da_ordem_das_chaves():
    p = pd.DataFrame([{"parent_asin": "P", "tem_metadados": True, "titulo": "T", "categorias": ["a"],
                       "caracteristicas": [], "detalhes": {"x": 1, "y": 2}}])
    q_ = p.assign(detalhes=[{"y": 2, "x": 1}])
    assert ext.produtos_para_raw(p, 1)["conteudo_sha256"].iloc[0] == ext.produtos_para_raw(q_, 1)["conteudo_sha256"].iloc[0]


@unitario
def test_sinal_das_reviews_so_usa_semanas_terminadas():
    semanas = pd.date_range("2017-01-02", periods=70, freq="7D")
    base = pd.DataFrame({"atributo_key": 1, "semana": semanas, "quota": np.linspace(0.01, 0.08, 70)})
    s1 = sinal_reviews(base)
    perturbado = base.assign(quota=np.where(base["semana"] > semanas[60], 0.9, base["quota"]))
    s2 = sinal_reviews(perturbado)
    ate = s1["semana"] <= semanas[60]
    pd.testing.assert_series_equal(s1.loc[ate, COLUNA], s2.loc[ate, COLUNA])      # o futuro não muda o passado
    assert s1[COLUNA].iloc[:55].isna().all() and s1[COLUNA].iloc[55:].notna().all()  # 4 + 52 semanas de histórico
    sem_semana = sinal_reviews(base.drop(index=60))                              # semana sem reviews: quota 0
    assert sem_semana.loc[sem_semana["semana"] == semanas[61], COLUNA].iloc[0] < s1.loc[s1["semana"] == semanas[61], COLUNA].iloc[0]


@unitario
def test_amostra_de_validacao_realca_o_termo_com_limites_de_palavra():
    assert realcar("Black Lace Dress", "lace") == "Black **Lace** Dress"
    assert realcar("Pearl Necklace", "lace") == "Pearl Necklace"                  # como no ETL: só palavras inteiras
    excerto = contexto("x" * 100 + " material 100% cotton " + "y" * 100, "cotton", margem=20)
    assert excerto.startswith("…") and excerto.endswith("…") and "**cotton**" in excerto
    assert contexto("sem o termo", "cotton") == "" and contexto("cotton top", "cotton") == "**cotton** top"


@unitario
def test_amostra_formatada_le_se_e_a_precisao_usa_o_ic_de_wilson():
    escolhidos = [("P2", "cotton", "tecido", "detalhes", {"title": "Basic Tee", "details": {"Material": "100% Cotton"}}),
                  ("P1", "black", "cor", "título", {"title": "Women's  Black\nMidi Dress"}),
                  ("P3", "dress", "categoria", "título", {"title": "Slim Dress Pants"})]
    texto = formatar_amostra(escolhidos, 1234, 3)
    assert "1 234" in texto and "- Título: Women's **Black** Midi Dress" in texto
    assert "- Contexto (detalhes): material 100% **cotton**" in texto
    assert ler_marcas(texto) == [("categoria", ""), ("cor", ""), ("tecido", "")]  # por tipo, termo e produto
    respostas = iter(["n", "Sim", "?"])
    marcado = "\n".join(f"{PERGUNTA} {next(respostas)}" if linha.startswith(PERGUNTA) else linha
                        for linha in texto.splitlines())
    assert ler_marcas(marcado) == [("categoria", "n"), ("cor", "s"), ("tecido", "?")]

    r = precisao([("cor", "s"), ("cor", "s"), ("cor", "n"), ("tecido", "?"), ("tecido", ""), ("tecido", "x")])
    assert {k: r["total"][k] for k in ("s", "n", "?", "por marcar")} == {"s": 2, "n": 1, "?": 1, "por marcar": 2}
    assert r["total"]["precisao"] == pytest.approx(2 / 3)
    assert r["cor"]["ic95"] == pytest.approx(proportion_confint(2, 3, alpha=0.05, method="wilson"))
    assert r["tecido"]["precisao"] is None and r["tecido"]["ic95"] is None


# ====================================================================== 2. MongoDB e DW temporários
@pytest.fixture()
def mongo_temp():
    try:
        ligacao = cliente(CFG_REV, "root", timeout_ms=3000)
        ligacao.admin.command("ping")
    except Exception as erro:                                  # noqa: BLE001 — qualquer falha de ligação
        pytest.skip(f"MongoDB inacessível: {erro}")
    criadas = []

    def criar_base(sufixo: str, preparada: bool = True):
        nome = f"reviews_teste_{sufixo}_{uuid.uuid4().hex[:6]}"
        criadas.append(nome)
        db = ligacao[nome]
        if preparada:
            preparar(db)
        return db
    yield criar_base
    for nome in criadas:                                       # só as bases que este teste criou
        ligacao.drop_database(nome)
    ligacao.close()


class DwTemporario:
    def __init__(self, nome: str):
        assert nome.startswith("visuelle_dw_teste_f9_")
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
def temporario():
    bases = []

    def criar_base(sufixo: str, com_dimensoes: bool = True) -> DwTemporario:
        base = DwTemporario(f"visuelle_dw_teste_f9_{sufixo}")
        bases.append(base)
        if com_dimensoes:
            etapa_dimensoes(date(2020, 2, 24), base.cfg)
        return base
    yield criar_base
    for b in bases:
        b.apagar()


def estado(engine) -> dict:
    return {
        "facto": q(engine, """SELECT a.termo_pesquisa, d.data, f.n_reviews, f.n_produtos, f.soma_notas, f.n_positivas,
                                     f.n_verificadas, f.n_reviews_vestuario_semana
                              FROM dw.fact_opiniao_atributo f JOIN dw.dim_atributo a USING (atributo_key)
                              JOIN dw.dim_data d USING (data_key) ORDER BY 1, 2"""),
        "raw": q(engine, "SELECT review_id, data_hora, nota, ocorrencias FROM raw.reviews_amazon ORDER BY 1"),
        "produtos": q(engine, "SELECT parent_asin, conteudo_sha256, tem_metadados FROM raw.produtos_amazon ORDER BY 1"),
        "wm": q(engine, "SELECT ultima_data_negocio FROM ctl.watermark WHERE fonte = :f", f=FONTE_REVIEWS.nome),
        "quar": q(engine, "SELECT regra, chave_origem FROM ctl.quarentena ORDER BY 1, 2"),
    }


def futuro(engine, ref: date) -> int:
    segunda = ref - timedelta(days=ref.weekday())
    return (um(engine, """SELECT count(*) FROM dw.fact_opiniao_atributo f JOIN dw.dim_data d USING (data_key)
                          WHERE d.data + 7 > :r""", r=ref)
            + um(engine, "SELECT count(*) FROM raw.reviews_amazon WHERE data_hora >= :s", s=segunda))


def carregar_mongo(mongo_temp, ficheiros, sufixo="m"):
    pasta, manifesto = ficheiros
    db = mongo_temp(sufixo)
    importar(CFG_REV, db=db, pasta=pasta, manifesto=manifesto)
    return db, manifesto


@integracao_mongo
def test_carga_no_mongo_e_idempotente(mongo_temp, ficheiros):
    pasta, manifesto = ficheiros
    db = mongo_temp("idempotente")
    r1 = importar(CFG_REV, db=db, pasta=pasta, manifesto=manifesto)
    assert (r1["carga_inicial"], r1["reviews_inseridos"], r1["reviews_repetidas"], r1["produtos_inseridos"],
            r1["produtos_sem_metadados"], r1["fora_da_janela"]) == (1, 10, 1, 5, 1, 1)
    assert db.reviews.count_documents({}) == 10 and db.produtos.count_documents({}) == 5
    assert db.reviews.find_one({"_ocorrencias": {"$gt": 1}})["_ocorrencias"] == 2
    assert db.produtos.find_one({"_id": "P7"})["details"]["Capacity 10.3 Ounces"] == "x"
    assert {"ix_timestamp", "ix_parent_asin"} <= set(db.reviews.index_information())
    r2 = importar(CFG_REV, db=db, pasta=pasta, manifesto=manifesto)
    assert r2["carga_inicial"] == 0
    assert (r2["reviews_inseridos"], r2["reviews_modificados"], r2["ocorrencias_modificados"],
            r2["produtos_inseridos"], r2["produtos_modificados"]) == (0, 0, 0, 0, 0)
    assert db.cargas.count_documents({}) == 2


@integracao_mongo
def test_ficheiro_diferente_do_manifesto_nao_carrega_nada(mongo_temp, ficheiros):
    pasta, manifesto = ficheiros
    escrever_gz(pasta / FICHEIRO_REVIEWS, REVIEWS[:3])                     # conteúdo diferente do manifesto
    db = mongo_temp("alterado")
    with pytest.raises(FicheiroAlterado):
        importar(CFG_REV, db=db, pasta=pasta, manifesto=manifesto)
    assert db.reviews.count_documents({}) == 0 and db.cargas.count_documents({}) == 0


SEQUENCIA = [date(2019, 3, 11), date(2019, 3, 13), date(2019, 3, 25), date(2019, 4, 1)]


@integracao_mongo
def test_equivalencia_incremental_vs_carga_unica(mongo_temp, ficheiros, temporario, monkeypatch):
    """A carga única corre em blocos de 1 semana e as incrementais nos blocos por omissão: o resultado é o mesmo."""
    db, manifesto = carregar_mongo(mongo_temp, ficheiros)
    unica, incremental = temporario("unica"), temporario("incremental")
    with monkeypatch.context() as m:
        m.setattr(ext, "SEMANAS_POR_BLOCO", 1)
        r = etapa_reviews(SEQUENCIA[-1], "inicial", unica.cfg, CFG_REV, db, manifesto)
    assert (r["reviews"], r["facto"], r["q_Q11"], r["q_Q12"], r["q_Q13"]) == (10, 16, 1, 1, 1)
    for i, ref in enumerate(SEQUENCIA):
        etapa_reviews(ref, "inicial" if i == 0 else "incremental", incremental.cfg, CFG_REV, db, manifesto)
        assert futuro(incremental.engine, ref) == 0, ref
    assert estado(incremental.engine) == estado(unica.engine)
    assert estado(unica.engine)["wm"] == [(datetime(2019, 3, 25),)]
    execs = q(incremental.engine, """SELECT data_referencia, linhas_lidas, linhas_carregadas FROM ctl.execucao
                                     WHERE etapa = 'fact_opiniao_atributo' AND estado = 'sucesso' ORDER BY 1""")
    assert execs == [(SEQUENCIA[0], 5, 7), (SEQUENCIA[1], 0, 0), (SEQUENCIA[2], 5, 9), (SEQUENCIA[3], 0, 0)]


@integracao_mongo
def test_reexecucao_modos_recusados_e_falha_simulada(mongo_temp, ficheiros, temporario):
    db, manifesto = carregar_mongo(mongo_temp, ficheiros)
    sem_dims = temporario("sem_dimensoes", com_dimensoes=False)
    with pytest.raises(CargaRecusada, match="dimensoes"):
        etapa_reviews(B, "inicial", sem_dims.cfg, CFG_REV, db, manifesto)
    base = temporario("modos")
    e = base.engine
    with pytest.raises(CargaRecusada, match="importar_reviews"):                     # MongoDB sem carga
        etapa_reviews(B, "inicial", base.cfg, CFG_REV, mongo_temp("vazia"), manifesto)
    with pytest.raises(CargaRecusada):
        etapa_reviews(B, "incremental", base.cfg, CFG_REV, db, manifesto)            # sem carga inicial
    etapa_reviews(B, "inicial", base.cfg, CFG_REV, db, manifesto)
    antes = (estado(e), um(e, "SELECT count(*) FROM ctl.quarentena_detecao"))
    r = etapa_reviews(B, "incremental", base.cfg, CFG_REV, db, manifesto)            # repetir à mesma data
    assert r["reviews"] == r["facto"] == r["raw"] == r["quarentena"] == 0
    assert (estado(e), um(e, "SELECT count(*) FROM ctl.quarentena_detecao")) == antes
    with pytest.raises(CargaRecusada):
        etapa_reviews(C, "inicial", base.cfg, CFG_REV, db, manifesto)                # segunda inicial
    with pytest.raises(CargaRecusada):
        etapa_reviews(A, "incremental", base.cfg, CFG_REV, db, manifesto)            # referência a recuar

    def falhar(conn):
        assert conn.execute(text("SELECT count(*) FROM dw.fact_opiniao_atributo")).scalar_one() > len(antes[0]["facto"])
        raise RuntimeError("falha simulada depois da carga do facto")

    with pytest.raises(RuntimeError, match="falha simulada"):
        etapa_reviews(date(2019, 3, 25), "incremental", base.cfg, CFG_REV, db, manifesto, apos_carga=falhar)
    assert (estado(e), um(e, "SELECT count(*) FROM ctl.quarentena_detecao")) == antes
    assert q(e, "SELECT estado FROM ctl.execucao ORDER BY execucao_id DESC LIMIT 1") == [("falha",)]
    etapa_reviews(date(2019, 3, 25), "incremental", base.cfg, CFG_REV, db, manifesto)  # repete o mesmo lote
    assert len(estado(e)["facto"]) == 16 and futuro(e, date(2019, 3, 25)) == 0


# ====================================================================== 3. stack principal (dados reais)
@pytest.fixture(scope="module")
def principal():
    try:
        ligacao = cliente(CFG_REV, "leitura", timeout_ms=3000)
        ligacao.admin.command("ping")
    except Exception as erro:                                  # noqa: BLE001
        pytest.skip(f"MongoDB inacessível: {erro}")
    dw = criar_engine(CFG.dw)
    linhas = q(dw, "SELECT data_referencia FROM ctl.watermark WHERE fonte = :f", f=FONTE_REVIEWS.nome)
    assert linhas, "Corra primeiro: python -m src.main_etl --etapa reviews --modo inicial --data-referencia 2020-02-24"
    ref = linhas[0][0]
    yield dw, ligacao[CFG_REV.base], ref
    dw.dispose()
    ligacao.close()


@integracao_mongo
def test_mongo_coincide_com_a_ultima_carga(principal):
    _, db, _ = principal
    carga = ext.ultima_carga(db)["contagens"]
    assert db.reviews.count_documents({}) == carga["unicas"] == carga["na_janela"] - carga["linhas_repetidas"]
    assert db.produtos.count_documents({}) == carga["produtos_na_janela"]
    assert {"ix_timestamp", "ix_parent_asin"} <= set(db.reviews.index_information())


@integracao_mongo
def test_raw_reconcilia_com_o_mongo_semana_a_semana(principal):
    dw, db, ref = principal
    fim = ref - timedelta(days=ref.weekday())
    mongo = {d["_id"].date(): d["n"] for d in db.reviews.aggregate([
        {"$match": {"timestamp": {"$lt": ms(fim)}}},
        {"$group": {"_id": {"$dateTrunc": {"date": {"$toDate": "$timestamp"}, "unit": "week", "startOfWeek": "monday"}},
                    "n": {"$sum": 1}}}])}
    raw = dict(q(dw, """SELECT date_trunc('week', data_hora)::date, count(DISTINCT review_id) FROM raw.reviews_amazon
                        GROUP BY 1"""))
    assert raw == mongo and len(mongo) == 173


@integracao_mongo
def test_grao_semanas_e_ausencia_de_futuro(principal):
    dw, _, ref = principal
    assert um(dw, """SELECT count(*) FROM dw.fact_opiniao_atributo f JOIN dw.dim_data d USING (data_key)
                     WHERE extract(isodow FROM d.data) <> 1 OR d.data + 7 > :r""", r=ref) == 0
    assert um(dw, "SELECT count(DISTINCT data_key) FROM dw.fact_opiniao_atributo") == 173
    assert um(dw, """SELECT count(*) FROM dw.vw_opiniao_atributo
                     WHERE quota NOT BETWEEN 0 AND 1 OR pct_positivas NOT BETWEEN 0 AND 100""") == 0


@integracao_mongo
def test_q11_igual_as_reviews_repetidas_no_mongo(principal):
    dw, db, _ = principal
    assert um(dw, "SELECT count(*) FROM ctl.quarentena WHERE regra = 'Q11'") == \
        db.reviews.count_documents({"_ocorrencias": {"$gt": 1}})


@integracao_mongo
def test_reexecucao_a_mesma_data_e_idempotente(principal):
    dw, _, ref = principal
    consulta = {"facto": "SELECT count(*), sum(n_reviews), sum(soma_notas) FROM dw.fact_opiniao_atributo",
                "raw": "SELECT count(*) FROM raw.reviews_amazon",
                "quar": "SELECT count(*) FROM ctl.quarentena WHERE fonte = 'mongo.reviews_amazon'",
                "wm": "SELECT ultima_data_negocio, data_referencia FROM ctl.watermark WHERE fonte = 'mongo.reviews_amazon'"}
    antes = {k: q(dw, s) for k, s in consulta.items()}
    resumo = etapa_reviews(ref, "incremental")
    assert resumo["reviews"] == resumo["facto"] == resumo["raw"] == resumo["quarentena"] == 0
    assert {k: q(dw, s) for k, s in consulta.items()} == antes
    with pytest.raises(CargaRecusada):
        etapa_reviews(ref, "inicial")


@integracao_mongo
def test_experiencia_reproduz_a_fase6_e_e_deterministica(principal):
    dw, _, ref = principal
    colunas = "tipo, horizonte, periodo, n, round(mae::numeric, 10), round(ganho_vs_b0_puro::numeric, 10)"
    exp = q(dw, f"SELECT {colunas} FROM ml.comparacao_reviews WHERE modelo_codigo = 'A_MOMENTUM' ORDER BY 1, 2, 3")
    assert exp, "Corra primeiro: python -m src.analise.experiencia_reviews --data-referencia 2020-02-24"
    assert exp == q(dw, f"SELECT {colunas} FROM ml.comparacao_atributo WHERE modelo_codigo = 'A_MOMENTUM' ORDER BY 1, 2, 3")
    assert {r[0] for r in q(dw, "SELECT DISTINCT modelo_codigo FROM ml.comparacao_reviews")} == \
        {"A_B0_PURO", "A_B0_CONST", "A_MOMENTUM", "A_REV", "A_MOMENTUM_REV", "A_MOMENTUM_AMOSTRA_REV"}
    n = dict(q(dw, "SELECT modelo_codigo, sum(n) FROM ml.comparacao_reviews WHERE periodo = '2019' GROUP BY 1"))
    assert n["A_MOMENTUM_AMOSTRA_REV"] == n["A_MOMENTUM_REV"] < n["A_MOMENTUM"]                # mesma amostra
    with dw.connect() as c:
        tend, _ = dados(c, ref)
    chave = ["tipo", "horizonte", "periodo", "modelo_codigo"]
    nova = comparar(tend).sort_values(chave, ignore_index=True)
    guardada = pd.read_sql(text(f"SELECT {', '.join(nova.columns)} FROM ml.comparacao_reviews"), dw) \
        .sort_values(chave, ignore_index=True)
    pd.testing.assert_frame_equal(nova, guardada, check_dtype=False, atol=1e-12)
