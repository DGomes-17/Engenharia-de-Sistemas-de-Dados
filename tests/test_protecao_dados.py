"""RC8 (parte técnica): lista de supressão, eliminação de um titular e papel só de leitura na origem (E51).

Só bases TEMPORÁRIAS, criadas e apagadas pelos próprios testes, com dados sintéticos (4 clientes, 3 produtos, 2 lojas;
6 reviews de 4 utilizadores):
  * origem `visuelle_origem_teste_eliminacao_*` (servidor da origem), povoada por `importar_origem` a partir de CSV
    sintéticos e de um manifesto próprio, como numa reimportação a partir da aterragem;
  * DW `visuelle_dw_teste_eliminacao_*` (servidor do DW), com a estrutura completa (`criar_dw`);
  * MongoDB `reviews_teste_eliminacao_*` (marcador `mongo`; salta se o serviço não estiver acessível);
  * papel `etl_leitura_teste_eliminacao_*` no servidor da origem (E51), apagado no fim.
Nunca tocam nas bases principais. Precisam de permissão CREATEDB (os utilizadores dos contentores são superutilizadores).
"""
from __future__ import annotations

import dataclasses
import gzip
import json
import uuid
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from src import main_etl

from src.bootstrap import configurar_leitura_origem, importar_origem
from src.bootstrap.configurar_mongo import preparar
from src.bootstrap.criar_dw import criar
from src.bootstrap.importar_reviews import importar as importar_reviews
from src.config import FICHEIROS_FONTE, carregar_config
from src.main_etl import etapa_dimensoes, etapa_factos_internos, etapa_reviews
from src.reviews import FICHEIRO_PRODUTOS, FICHEIRO_REVIEWS, FICHEIROS_REVIEWS, cliente, config_reviews, ms
from src.utils import eliminar_titular as el
from src.utils import supressao
from src.utils.bd import criar_engine
from src.utils.integridade import gerar_manifesto

pytestmark = pytest.mark.integracao
CFG = carregar_config()
CFG_REV = config_reviews()
PRINCIPAIS = {CFG.origem.nome, CFG.dw.nome, CFG_REV.base, "visuelle_origem", "visuelle_dw", "visuelle_dw_demo",
              "visuelle_dw_demo_inst", "visuelle_dw_antes", "metabase_app", "reviews_amazon"}
REF, REF2 = date(2017, 4, 3), date(2017, 4, 17)
TITULAR = 170903                     # está em CLIENTES_ANOMALOS: tem registo Q05 na quarentena
SEMANAS = [str(k) for k in range(12)]


def q(engine, sql, **p):
    with engine.connect() as c:
        return [tuple(r) for r in c.execute(text(sql), p)]


def um(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar_one()


# ====================================================================== origem sintética
TALOES = [  # customer, retail, external_code, data, qty
    (TITULAR, 1, 1001, "2017-01-03 10:00:00", 2),
    (TITULAR, 1, 1001, "2017-01-03 10:00:00", 2),        # duplicado exato: Q03 guarda a linha com o cliente_id
    (TITULAR, 2, 1002, "2017-02-14 11:00:00", 1),        # 1.ª compra do 1002 (sem reposições): marco do produto
    (5, 1, 1001, "2017-01-04 12:00:00", 1),
    (5, 2, 1002, "2017-02-15 12:00:00", 3),
    (7, 1, 1002, "2017-03-01 09:30:00", 1),
    (0, 2, 1001, "2017-03-02 09:30:00", 1),               # cliente desconhecido
    (7, 1, 1003, "2017-03-05 10:00:00", 1),               # produto só nos talões, sem atributos (como os 222 reais)
    (TITULAR, 2, 1002, "2017-04-11 11:00:00", 1),        # entre REF e REF2: chega na carga incremental
    (7, 2, 1001, "2017-04-12 09:30:00", 2),
]


def escrever_csv(pasta: Path) -> Path:
    """Os 5 ficheiros do Visuelle 2.0 com o formato real, em miniatura, e o respetivo manifesto SHA-256."""
    pares = [(1001, 1), (1001, 2), (1002, 1), (1002, 2)]
    atributos = {1001: ("long sleeve", "black", "cotton", "2017-01-02"), 1002: ("maxi", "white", "lace", "2017-01-09")}
    sales = pd.DataFrame([{"external_code": p, "retail": r, "season": "SS17", "category": atributos[p][0],
                           "color": atributos[p][1], "image_path": f"AI17/{p}.png", "fabric": atributos[p][2],
                           "release_date": atributos[p][3], "restock": 0,
                           **{s: max(0, 3 - int(s)) for s in SEMANAS}} for p, r in pares])
    sales.to_csv(pasta / "sales.csv")                                    # 1.ª coluna = índice sem nome
    pd.DataFrame([{"external_code": p, "retail": r, **{s: 0.1 for s in SEMANAS}, "price": 0.5} for p, r in pares]) \
        .to_csv(pasta / "price_discount_series.csv", index=False)
    pd.DataFrame({"external_code": [1001, 1001], "retail": [1, 2], "week": [2, 3], "year": [2017, 2017],
                  "qty": [5, 3]}).to_csv(pasta / "restocks.csv", index=False)
    pd.DataFrame(TALOES, columns=["customer", "retail", "external_code", "data", "qty"]) \
        .to_csv(pasta / "customer_data.csv", index=False)
    (pasta / "vis2_gtrends_data.csv").write_text("date,long sleeve\n2017-01-01,10\n", encoding="utf-8")
    manifesto = pasta / "manifesto.csv"
    gerar_manifesto(pasta, manifesto, FICHEIROS_FONTE)
    return manifesto


class Ambiente:
    """Origem e DW temporários, com a origem povoada a partir dos CSV sintéticos e uma lista de supressão própria."""

    def __init__(self, tmp_path: Path, sufixo: str):
        h = uuid.uuid4().hex[:6]
        self.nomes = {"origem": f"visuelle_origem_teste_eliminacao_{sufixo}_{h}",
                      "dw": f"visuelle_dw_teste_eliminacao_{sufixo}_{h}"}
        assert not set(self.nomes.values()) & PRINCIPAIS
        pasta = tmp_path / "dados"
        pasta.mkdir(parents=True)
        self.manifesto = escrever_csv(pasta)
        self.lista = tmp_path / "privado" / "supressao.csv"
        self.cfg = dataclasses.replace(CFG, origem=dataclasses.replace(CFG.origem, nome=self.nomes["origem"]),
                                       dw=dataclasses.replace(CFG.dw, nome=self.nomes["dw"]),
                                       dados_origem_dir=pasta, lista_supressao=self.lista,
                                       origem_leitura=None)        # o papel do .env não é tocado nos testes
        self._admin = {k: criar_engine(dataclasses.replace(getattr(CFG, k), nome="postgres"), isolation_level="AUTOCOMMIT")
                       for k in self.nomes}
        self.origem, self.dw = criar_engine(self.cfg.origem), criar_engine(self.cfg.dw)
        try:
            for k, nome in self.nomes.items():
                with self._admin[k].connect() as c:
                    c.execute(text(f'DROP DATABASE IF EXISTS "{nome}" WITH (FORCE)'))
                    c.execute(text(f'CREATE DATABASE "{nome}"'))
            criar(self.cfg)
            importar_origem.importar(self.cfg, manifesto=self.manifesto)
        except BaseException:
            self.apagar()            # a fixture só apaga os ambientes que chegaram a ser criados
            raise

    def apagar(self):
        self.origem.dispose()
        self.dw.dispose()
        for k, nome in self.nomes.items():
            with self._admin[k].connect() as c:
                c.execute(text(f'DROP DATABASE IF EXISTS "{nome}" WITH (FORCE)'))
            self._admin[k].dispose()


@pytest.fixture()
def ambiente(tmp_path):
    criados = []

    def criar_ambiente(sufixo: str) -> Ambiente:
        criados.append(Ambiente(tmp_path / sufixo, sufixo))
        return criados[-1]
    yield criar_ambiente
    for a in criados:
        a.apagar()


QUARENTENA_CLIENTE = ("fonte = 'origem.compra_cliente' AND (registo->>'cliente_id' = :t "
                      "OR (regra = 'Q05' AND chave_origem = :t))")


def contar_cliente(a: Ambiente, cliente_id: int) -> dict[str, int]:
    """Linhas do titular em cada camada (origem, raw, stg, facto e quarentena)."""
    contagens = {t: um(a.origem, f"SELECT count(*) FROM {t} WHERE cliente_id = :c", c=cliente_id)
                 for t in ("origem.compra_cliente", "origem.cliente")}
    for t in ("raw.compra_cliente", "stg.compra_cliente", "dw.fact_compra"):
        contagens[t] = um(a.dw, f"SELECT count(*) FROM {t} WHERE cliente_id = :c", c=cliente_id)
    contagens["ctl.quarentena"] = um(a.dw, f"SELECT count(*) FROM ctl.quarentena WHERE {QUARENTENA_CLIENTE}",
                                     t=str(cliente_id))
    contagens["ctl.quarentena_detecao"] = um(a.dw, "SELECT count(*) FROM ctl.quarentena_detecao WHERE quarentena_id IN "
                                                   f"(SELECT quarentena_id FROM ctl.quarentena WHERE {QUARENTENA_CLIENTE})",
                                             t=str(cliente_id))
    return contagens


# ====================================================================== reviews sintéticas
A, B = date(2019, 3, 4), date(2019, 3, 11)
REF_REVIEWS = date(2019, 3, 25)


def _review(u, pa, dia, nota):
    return {"rating": nota, "title": "t", "text": "texto", "images": [], "asin": pa + "-v", "parent_asin": pa,
            "user_id": u, "timestamp": ms(dia) + 12 * 3600 * 1000, "helpful_vote": 0, "verified_purchase": False}


REVIEWS = [
    _review("u1", "P1", A + timedelta(days=1), 5),
    _review("u6", "P1", B + timedelta(days=1), 1),
    _review("u6", "P1", B + timedelta(days=1), 1),         # linha repetida: Q11
    _review("u6", "P2", A + timedelta(days=2), 7),         # nota fora de 1..5: Q13
    _review("u6", "P4", A + timedelta(days=3), 3),         # produto sem metadados: Q12
    _review("u66", "P1", B + timedelta(days=2), 5),        # prefixo parecido com o do titular
    _review("u_6", "P2", A + timedelta(days=2), 4),        # «_» seria um curinga num LIKE sem escape
]
PRODUTOS = [
    {"parent_asin": "P1", "title": "Women's Long Sleeve Lace Maxi Dress Black", "categories": [], "features": [],
     "details": {}},
    {"parent_asin": "P2", "title": "Men's Cotton T-Shirt White", "categories": [], "features": [], "details": {}},
]


def escrever_reviews(pasta: Path) -> Path:
    pasta.mkdir(parents=True, exist_ok=True)
    for nome, linhas in ((FICHEIRO_REVIEWS, REVIEWS), (FICHEIRO_PRODUTOS, PRODUTOS)):
        with gzip.open(pasta / nome, "wt", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in linhas)
    manifesto = pasta / "manifesto_reviews.csv"
    gerar_manifesto(pasta, manifesto, FICHEIROS_REVIEWS)
    return manifesto


@pytest.fixture()
def mongo_temp():
    try:
        ligacao = cliente(CFG_REV, "root", timeout_ms=3000)
        ligacao.admin.command("ping")
    except Exception as erro:                                  # noqa: BLE001 — qualquer falha de ligação
        pytest.skip(f"MongoDB inacessível: {erro}")
    criadas = []

    def criar_base(sufixo: str):
        nome = f"reviews_teste_eliminacao_{sufixo}_{uuid.uuid4().hex[:6]}"
        assert nome not in PRINCIPAIS
        criadas.append(nome)
        preparar(ligacao[nome])
        return ligacao[nome]
    yield criar_base
    for nome in criadas:
        ligacao.drop_database(nome)
    ligacao.close()


def contar_utilizador(a: Ambiente, db, user_id: str) -> dict[str, int]:
    prefixo = user_id + "|"
    cond = "fonte = 'mongo.reviews_amazon' AND starts_with(chave_origem, :p)"
    return {
        "mongo.reviews": db.reviews.count_documents({"user_id": user_id}),
        "raw.reviews_amazon": um(a.dw, "SELECT count(*) FROM raw.reviews_amazon WHERE starts_with(review_id, :p)",
                                 p=prefixo),
        "ctl.quarentena": um(a.dw, f"SELECT count(*) FROM ctl.quarentena WHERE {cond}", p=prefixo),
        "ctl.quarentena_detecao": um(a.dw, "SELECT count(*) FROM ctl.quarentena_detecao WHERE quarentena_id IN "
                                           f"(SELECT quarentena_id FROM ctl.quarentena WHERE {cond})", p=prefixo),
    }


# ====================================================================== 1. lista de supressão
def test_reimportacao_da_origem_nao_traz_de_volta_um_titular_suprimido(ambiente):
    a = ambiente("reimp")
    antes = q(a.origem, "SELECT linha_id, cliente_id, quantidade FROM origem.compra_cliente ORDER BY linha_id")
    assert sum(1 for _, c, _ in antes if c == TITULAR) == 4
    supressao.registar(a.lista, "cliente_id", TITULAR)
    importar_origem.importar(a.cfg, recriar=True, manifesto=a.manifesto)
    depois = q(a.origem, "SELECT linha_id, cliente_id, quantidade FROM origem.compra_cliente ORDER BY linha_id")
    assert depois == [linha for linha in antes if linha[1] != TITULAR]      # as outras linhas mantêm o linha_id
    assert contar_cliente(a, TITULAR)["origem.cliente"] == 0


def test_extracao_ignora_o_titular_suprimido_mesmo_que_a_origem_ainda_o_tenha(ambiente):
    a = ambiente("extr")
    supressao.registar(a.lista, "cliente_id", TITULAR)
    etapa_factos_internos(REF, "inicial", a.cfg)
    etapa_factos_internos(REF2, "incremental", a.cfg)
    contagens = contar_cliente(a, TITULAR)
    assert contagens.pop("origem.compra_cliente") == 4 and contagens.pop("origem.cliente") == 1
    assert contagens == dict.fromkeys(contagens, 0)
    assert um(a.dw, "SELECT count(*) FROM dw.fact_compra") == 6                # as linhas dos outros clientes
    # sem o titular, a 1.ª compra do produto 1002 é a do cliente 5, um dia depois
    assert um(a.dw, "SELECT data_lancamento_ref FROM dw.dim_produto WHERE produto_id = 1002") == date(2017, 2, 15)


@pytest.mark.mongo
def test_reviews_do_utilizador_suprimido_nao_voltam_ao_mongo_nem_ao_dw(ambiente, mongo_temp, tmp_path):
    a = ambiente("rev")
    etapa_dimensoes(REF, a.cfg)
    pasta = tmp_path / "reviews"
    manifesto = escrever_reviews(pasta)
    db = mongo_temp("extr")
    importar_reviews(CFG_REV, db=db, pasta=pasta, manifesto=manifesto, supressao=supressao.ListaSupressao())
    assert db.reviews.count_documents({"user_id": "u6"}) == 3
    supressao.registar(a.lista, "user_id", "u6")
    r = etapa_reviews(REF_REVIEWS, "inicial", a.cfg, CFG_REV, db, manifesto)          # extração com a lista
    assert r["reviews"] == 3
    contagens = contar_utilizador(a, db, "u6")
    assert contagens.pop("mongo.reviews") == 3 and contagens == dict.fromkeys(contagens, 0)
    assert {u for (u,) in q(a.dw, "SELECT split_part(review_id, '|', 1) FROM raw.reviews_amazon")} == {"u1", "u66", "u_6"}

    nova = mongo_temp("reimp")                                                          # reimportação com a lista
    c = importar_reviews(CFG_REV, db=nova, pasta=pasta, manifesto=manifesto,
                         supressao=supressao.ler(a.lista))
    assert nova.reviews.count_documents({"user_id": "u6"}) == 0 and nova.reviews.count_documents({}) == 3
    assert c["suprimidas"] == 4 and c["unicas"] == c["na_janela"] - c.get("linhas_repetidas", 0)   # Q11 era só do u6


# ====================================================================== 2. eliminação de um titular
def impressao(a: Ambiente) -> dict:
    """Conteúdo das tabelas que o comando pode tocar (contagem e soma dos hashes das linhas)."""
    tabelas = {"origem": ("origem.compra_cliente", "origem.cliente"),
               "dw": ("raw.compra_cliente", "stg.compra_cliente", "dw.fact_compra", "ctl.quarentena",
                      "ctl.quarentena_detecao", "ctl.execucao", "ctl.erro", "raw.reviews_amazon")}
    motores = {"origem": a.origem, "dw": a.dw}
    return {t: q(motores[k], f"SELECT count(*), coalesce(sum(hashtext(x::text)), 0) FROM {t} x")[0]
            for k, nomes in tabelas.items() for t in nomes}


def test_simular_nao_muda_nada_e_executar_apaga_o_cliente_de_todas_as_camadas(ambiente, capsys):
    a = ambiente("cli")
    etapa_factos_internos(REF, "inicial", a.cfg)
    etapa_factos_internos(REF2, "incremental", a.cfg)          # a stg fica com o último incremento
    antes = contar_cliente(a, TITULAR)
    assert antes == {"origem.compra_cliente": 4, "origem.cliente": 1, "raw.compra_cliente": 4,
                     "stg.compra_cliente": 1, "dw.fact_compra": 3, "ctl.quarentena": 2, "ctl.quarentena_detecao": 3}
    estado = impressao(a)
    unidades_outros = um(a.dw, "SELECT sum(unidades_fidelizadas) FROM dw.fact_compra WHERE cliente_id <> :c", c=TITULAR)
    titular = el.Titular.de("cliente_id", TITULAR)

    simulado = el.eliminar(titular, a.cfg.dw, origem=a.cfg.origem, lista=a.lista)
    assert not simulado.executado and simulado.linhas == antes
    assert impressao(a) == estado and not a.lista.exists()
    # a linha de comandos, sem --executar, também só simula (e não repete o identificador no ecrã)
    assert el.main(["--cliente-id", str(TITULAR), "--base", a.nomes["dw"], "--origem", a.nomes["origem"]]) == 0
    ecra = capsys.readouterr().out
    assert "SIMULAÇÃO" in ecra and "dw.fact_compra" in ecra and "CLIENTES_ANOMALOS" in ecra
    assert str(TITULAR) not in ecra and impressao(a) == estado

    r = el.eliminar(titular, a.cfg.dw, origem=a.cfg.origem, lista=a.lista, executar=True)
    assert r.executado and r.lista_nova is True and r.linhas == antes
    assert contar_cliente(a, TITULAR) == dict.fromkeys(antes, 0)
    assert um(a.dw, "SELECT count(*) FROM dw.fact_compra") == 6
    assert um(a.dw, "SELECT sum(unidades_fidelizadas) FROM dw.fact_compra") == unidades_outros
    assert supressao.ler(a.lista).clientes == {TITULAR}
    assert q(a.dw, "SELECT estado FROM ctl.execucao WHERE etapa = 'eliminar_titular'") == [("sucesso",)]
    assert um(a.dw, "SELECT count(*) FROM ctl.execucao WHERE concat(parametros::text, mensagem) LIKE :p",
              p=f"%{TITULAR}%") == 0
    assert um(a.dw, "SELECT count(*) FROM ctl.erro") == 0

    de_novo = el.eliminar(titular, a.cfg.dw, origem=a.cfg.origem, lista=a.lista, executar=True)
    assert de_novo.lista_nova is False and set(de_novo.linhas.values()) == {0}          # idempotente

    # recarga completa a partir da aterragem imutável: reimportar a origem e recriar o DW
    importar_origem.importar(a.cfg, recriar=True, manifesto=a.manifesto)
    criar(a.cfg, recriar=True)
    etapa_factos_internos(REF2, "inicial", a.cfg)
    assert contar_cliente(a, TITULAR) == dict.fromkeys(antes, 0)
    assert um(a.dw, "SELECT count(*) FROM dw.fact_compra") == 6


@pytest.mark.mongo
def test_simular_e_executar_apagam_o_utilizador_do_mongo_e_do_dw(ambiente, mongo_temp, tmp_path):
    a = ambiente("user")
    etapa_dimensoes(REF, a.cfg)
    pasta = tmp_path / "reviews"
    manifesto = escrever_reviews(pasta)
    db = mongo_temp("user")
    importar_reviews(CFG_REV, db=db, pasta=pasta, manifesto=manifesto, supressao=supressao.ListaSupressao())
    etapa_reviews(REF_REVIEWS, "inicial", a.cfg, CFG_REV, db, manifesto)
    antes = contar_utilizador(a, db, "u6")
    assert antes == {"mongo.reviews": 3, "raw.reviews_amazon": 3, "ctl.quarentena": 3, "ctl.quarentena_detecao": 3}
    outros = (db.reviews.count_documents({"user_id": {"$ne": "u6"}}),
              um(a.dw, "SELECT count(*) FROM raw.reviews_amazon WHERE NOT starts_with(review_id, 'u6|')"))
    assert outros == (3, 3)
    estado = (impressao(a), db.reviews.count_documents({}))
    titular = el.Titular.de("user_id", "u6")

    simulado = el.eliminar(titular, a.cfg.dw, mongo_db=db, lista=a.lista)
    assert simulado.linhas == antes and (impressao(a), db.reviews.count_documents({})) == estado

    r = el.eliminar(titular, a.cfg.dw, mongo_db=db, lista=a.lista, executar=True)
    assert r.linhas == antes and contar_utilizador(a, db, "u6") == dict.fromkeys(antes, 0)
    assert (db.reviews.count_documents({}), um(a.dw, "SELECT count(*) FROM raw.reviews_amazon")) == outros
    assert supressao.ler(a.lista).utilizadores == {"u6"}
    assert any("fact_opiniao_atributo" in x for x in r.agregados)

    importar_reviews(CFG_REV, db=db, pasta=pasta, manifesto=manifesto, supressao=supressao.ler(a.lista))
    assert db.reviews.count_documents({"user_id": "u6"}) == 0                         # não volta na recarga
    assert set(el.eliminar(titular, a.cfg.dw, mongo_db=db, lista=a.lista, executar=True).linhas.values()) == {0}


# ====================================================================== 3. papel só de leitura na origem (E51)
@pytest.fixture()
def papel_temporario():
    """Papel de teste no servidor da origem (os papéis são do servidor, não da base). Pedir ANTES de `ambiente`,
    para a base temporária, onde o papel tem privilégios, ser apagada primeiro."""
    nome, palavra_passe = f"etl_leitura_teste_eliminacao_{uuid.uuid4().hex[:6]}", uuid.uuid4().hex
    yield nome, palavra_passe
    admin = criar_engine(dataclasses.replace(CFG.origem, nome="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text(f'DROP ROLE IF EXISTS "{nome}"'))
    admin.dispose()


def test_papel_so_de_leitura_le_a_origem_mas_nao_a_altera(papel_temporario, ambiente, monkeypatch):
    nome, palavra_passe = papel_temporario
    a = ambiente("papel")
    with pytest.raises(configurar_leitura_origem.PapelRecusado):
        configurar_leitura_origem.configurar(a.cfg.origem, a.cfg.origem.utilizador, "x")
    assert configurar_leitura_origem.configurar(a.cfg.origem, nome, palavra_passe)["papel"] == "criado"
    r = configurar_leitura_origem.configurar(a.cfg.origem, nome, palavra_passe)                # idempotente
    assert r == {"papel": "atualizado", "tabelas": "9"}

    leitor = criar_engine(dataclasses.replace(a.cfg.origem, utilizador=nome, palavra_passe=palavra_passe))
    try:
        assert um(leitor, "SELECT count(*) FROM origem.compra_cliente") == len(TALOES)
        with leitor.connect() as c, pytest.raises(DBAPIError, match="read-only transaction"):
            c.execute(text("INSERT INTO origem.loja (loja_id) VALUES (999)"))
        for sql, objeto in (("INSERT INTO origem.loja (loja_id) VALUES (999)", "table loja"),
                            ("DELETE FROM origem.compra_cliente", "table compra_cliente"),
                            ("TRUNCATE origem.cliente", "table cliente"),
                            ("CREATE TABLE origem.intrusa (x int)", "schema origem"),
                            ("CREATE TABLE public.intrusa (x int)", "schema public")):
            with leitor.connect() as c:
                c.exec_driver_sql("SET TRANSACTION READ WRITE")       # mesmo que um erro desligue o modo só de leitura
                with pytest.raises(DBAPIError, match=f"permission denied for {objeto}"):
                    c.execute(text(sql))
    finally:
        leitor.dispose()

    usados = []
    original = main_etl.criar_engine
    monkeypatch.setattr(main_etl, "criar_engine", lambda base, **k: usados.append(base.utilizador) or original(base, **k))
    cfg = dataclasses.replace(a.cfg, origem_leitura=(nome, palavra_passe))
    etapa_factos_internos(REF, "inicial", cfg)
    importar_origem.importar(cfg, recriar=True, manifesto=a.manifesto)     # DROP SCHEMA ... CASCADE leva os GRANT
    etapa_factos_internos(REF2, "incremental", cfg)                      # e o fim da importação volta a dá-los
    assert um(a.dw, "SELECT count(*) FROM dw.fact_compra") == len(TALOES) - 1          # menos o duplicado (Q03)
    assert nome in usados and a.cfg.origem.utilizador not in usados
