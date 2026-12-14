"""Reprocessamento a partir da camada raw, sem voltar à origem nem ao MongoDB (E50).

Testes:
  * unitários: as reviews e os produtos lidos da raw voltam à forma que o extrator do MongoDB devolve, e a
    transformação dá o mesmo resultado; projeção dos factos por chaves naturais; resumo da comparação;
  * integração, em bases TEMPORÁRIAS `visuelle_dw_teste_reprocessamento_*` no servidor do DW (criadas e apagadas
    pelos próprios testes; nunca escrevem no DW principal nem na origem). A configuração da origem aponta para uma
    porta onde não há nada: qualquer ligação à origem durante o reprocessamento faria o teste falhar;
  * `completo`: a primeira extração das reviews do DW principal (só lido), com a regra atual (P-07), reproduz o facto.
"""
from __future__ import annotations

import dataclasses
import inspect
import json
from datetime import date, datetime

import pandas as pd
import pytest
from sqlalchemy import text

from src.bootstrap.criar_dw import criar
from src.config import carregar_config
from src.etl.extratores import extract_raw
from src.etl.extratores import extract_reviews as ext_rev
from src.etl.loaders import loader
from src.etl.transforms.transform_reviews import transformar_reviews
from src.main_etl import FONTES_INTERNAS, _extrair_mestre, etapa_dimensoes, etapa_factos_internos
from src.utils import controlo
from src.utils.bd import criar_engine

CFG = carregar_config()
PREFIXO = "visuelle_dw_teste_reprocessamento_"
ORIGEM_INALCANCAVEL = dataclasses.replace(CFG.origem, host="127.0.0.1", porta=1)
integracao = pytest.mark.integracao
TERMOS = ["black", "cotton", "long sleeve", "maxi", "red"]


def q(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).all()


# ====================================================================== reviews sintéticas (forma do MongoDB)
def _review(user: str, asin: str, quando: str, nota: float, verificada: bool | None = True,
            ocorrencias: int = 1) -> dict:
    ts = (pd.Timestamp(quando) - pd.Timestamp(0)) // pd.Timedelta(milliseconds=1)
    return {"review_id": f"{user}|{asin}|{ts}", "parent_asin": asin, "timestamp": ts, "nota": nota,
            "compra_verificada": verificada, "ocorrencias": ocorrencias}


def reviews_sinteticas(*extra: dict) -> pd.DataFrame:
    """Como extract_reviews.extrair_reviews: um caso de cada regra (Q11, Q12, Q13), um acessório e o último
    instante de uma semana (com milissegundos)."""
    linhas = [_review("u1", "A1", "2017-03-06 10:00:00.250", 5.0),
              _review("u2", "A1", "2017-03-12 23:59:59.900", 4.0, verificada=None),
              _review("u3", "A2", "2017-03-13 00:00:00.100", 2.0, verificada=False),
              _review("u4", "A2", "2017-03-15 08:00:00", 5.0, ocorrencias=2),
              _review("u5", "A3", "2017-03-15 09:00:00", 5.0),
              _review("u6", "A4", "2017-03-16 10:00:00", 3.0),
              _review("u7", "A1", "2017-03-17 11:00:00", 6.0), *extra]
    return pd.DataFrame(linhas).sort_values("review_id", ignore_index=True)


def produtos_sinteticos(caracteristicas_a2: tuple[str, ...] = ("Soft",)) -> pd.DataFrame:
    """Como extract_reviews.extrair_produtos. Os títulos usam as exceções da P-07 («with belt», hífen entre palavras);
    as chaves de `detalhes` não estão por ordem alfabética (o jsonb guarda-as por outra ordem)."""
    return pd.DataFrame([
        {"parent_asin": "A1", "tem_metadados": True, "titulo": "Women Black Maxi Dress with Belt",
         "categorias": ["Clothing", "Women"], "caracteristicas": ["Polyester"],
         "detalhes": {"Style": "Casual", "Department": "Womens"}},
        {"parent_asin": "A2", "tem_metadados": True, "titulo": "Long-Sleeve Top", "categorias": [],
         "caracteristicas": list(caracteristicas_a2), "detalhes": {"Material": "Cotton", "Color": "Red"}},
        {"parent_asin": "A3", "tem_metadados": True, "titulo": "Leather Belt", "categorias": ["Accessories"],
         "caracteristicas": None, "detalhes": None},
        {"parent_asin": "A4", "tem_metadados": False, "titulo": None, "categorias": None, "caracteristicas": None,
         "detalhes": None},
    ])


def ao_segundo(reviews: pd.DataFrame) -> pd.DataFrame:
    """O que volta da raw: loader.copiar grava a data_hora ao segundo (o review_id guarda os milissegundos)."""
    return reviews.assign(timestamp=reviews["timestamp"] // 1000 * 1000)


def inserir_extracao_reviews(c, reviews: pd.DataFrame, produtos: pd.DataFrame, execucao_id: int) -> None:
    """O que a etapa reviews escreve na raw numa extração (main_etl.etapa_reviews)."""
    loader.copiar(c, "raw.reviews_amazon", ext_rev.reviews_para_raw(reviews, execucao_id))
    c.execute(text("TRUNCATE stg.produtos_amazon"))
    loader.copiar(c, "stg.produtos_amazon", ext_rev.produtos_para_raw(produtos, execucao_id))
    c.execute(text("""INSERT INTO raw.produtos_amazon (parent_asin, conteudo_sha256, execucao_id, tem_metadados, titulo,
                                                       categorias, caracteristicas, detalhes)
                      SELECT parent_asin, conteudo_sha256, execucao_id, tem_metadados, titulo, categorias,
                             caracteristicas, detalhes
                      FROM stg.produtos_amazon ON CONFLICT DO NOTHING"""))


# ====================================================================== unitários
@pytest.mark.unitario
def test_extrator_da_raw_cobre_cada_fonte_interna():
    for fonte in FONTES_INTERNAS:
        nomes = {n for n, _ in fonte.raw} | {n for n, _, _ in fonte.raw_versionado}
        assert set(extract_raw.EXTRATORES_POR_FONTE[fonte.nome]) == nomes, fonte.nome
        assert list(inspect.signature(extract_raw.extrator(fonte.nome)).parameters) == ["raw", "ref", "watermark"]


@pytest.mark.unitario
def test_reviews_lidas_da_raw_voltam_a_forma_do_mongo():
    reviews = reviews_sinteticas()
    pd.testing.assert_frame_equal(extract_raw.reviews_da_raw(ext_rev.reviews_para_raw(reviews, 7)), reviews)
    vazio = extract_raw.reviews_da_raw(ext_rev.reviews_para_raw(reviews.iloc[:0], 7))
    assert vazio.empty and list(vazio.columns) == ext_rev.COLUNAS_REVIEWS


@pytest.mark.unitario
def test_transformacao_das_reviews_igual_a_partir_da_raw():
    """A raw tem tudo o que a transformação usa: o resultado é o mesmo que a partir do MongoDB, mesmo com a data_hora
    ao segundo e o JSON dos produtos convertido de volta (como o psycopg2 devolve o jsonb)."""
    reviews, produtos = reviews_sinteticas(), produtos_sinteticos()
    esperado = transformar_reviews(reviews, produtos, TERMOS)
    raw_reviews = ext_rev.reviews_para_raw(reviews, 7)
    raw_reviews["data_hora"] = raw_reviews["data_hora"].dt.floor("s")
    raw_produtos = ext_rev.produtos_para_raw(produtos, 7)
    for coluna in ("categorias", "caracteristicas", "detalhes"):
        raw_produtos[coluna] = [None if pd.isna(v) else json.loads(v) for v in raw_produtos[coluna]]
    obtido = transformar_reviews(extract_raw.reviews_da_raw(raw_reviews), extract_raw.produtos_da_raw(raw_produtos),
                                 TERMOS)
    pd.testing.assert_frame_equal(obtido.stg, esperado.stg)
    assert obtido.contagens() == esperado.contagens() == {"Q11": 1, "Q12": 1, "Q13": 1}
    assert set(esperado.stg["termo"]) == {"black", "cotton", "long sleeve", "maxi", "red"}


class DwTemporario:
    """Base temporária no servidor do DW com a estrutura completa (padrão de tests/test_fase3_factos.py)."""

    def __init__(self, sufixo: str):
        self.nome = PREFIXO + sufixo
        assert self.nome not in (CFG.dw.nome, CFG.origem.nome)
        self.cfg = dataclasses.replace(CFG, dw=dataclasses.replace(CFG.dw, nome=self.nome))
        self._admin = criar_engine(CFG.dw, isolation_level="AUTOCOMMIT")
        with self._admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{self.nome}" WITH (FORCE)'))
            c.execute(text(f'CREATE DATABASE "{self.nome}"'))
        criar(self.cfg)
        self.engine = criar_engine(self.cfg.dw)

    def apagar(self):
        self.engine.dispose()
        with self._admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{self.nome}" WITH (FORCE)'))
        self._admin.dispose()


# ====================================================================== dimensões com outro extrator
@integracao
def test_dimensoes_com_os_dados_mestre_de_outro_extrator():
    """etapa_dimensoes com `extrair_mestre`: carrega as dimensões sem ler a origem, que nem é alcançável."""
    produtos = pd.DataFrame({"produto_id": [1, 2], "estacao": ["SS17", "AW17"], "categoria": ["long sleeve", "maxi"],
                             "cor": ["black", "red"], "tecido": ["cotton", "linen"],
                             "atributos_conhecidos": [True, True]})
    lojas = pd.DataFrame({"loja_id": [10, 11]})
    marcos = pd.DataFrame({"produto_id": [1, 2],
                           "primeira_reposicao": pd.to_datetime(["2017-03-06", None]),
                           "primeira_compra": pd.to_datetime(["2017-03-07 10:00:00", "2017-03-20 09:30:00"])})
    pedidos = []

    def extrair(engine, ref):
        pedidos.append(ref)
        return produtos, lojas, marcos

    base = DwTemporario("dimensoes")
    try:
        cfg = dataclasses.replace(base.cfg, origem=ORIGEM_INALCANCAVEL)
        resumo = etapa_dimensoes(date(2017, 4, 3), cfg, extrair_mestre=extrair)
        assert pedidos == [date(2017, 4, 3)]
        assert resumo["dim_produto"] == 2 and resumo["dim_loja"] == 2
        assert q(base.engine, """SELECT p.produto_id, c.valor, p.data_lancamento_ref, p.origem_data_lancamento
                                 FROM dw.dim_produto p JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key
                                 WHERE p.produto_id > 0 ORDER BY 1""") == [
            (1, "long sleeve", date(2017, 3, 13), "reposicao"), (2, "maxi", date(2017, 3, 20), "primeira_compra")]
        assert q(base.engine, "SELECT loja_id FROM dw.dim_loja WHERE loja_id > 0 ORDER BY 1") == [(10,), (11,)]
        assert q(base.engine, "SELECT count(*) FROM raw.produto") == [(2,)]
    finally:
        base.apagar()


# ====================================================================== extrator da raw
REF_FONTE = date(2017, 4, 3)
SEQUENCIA = [date(2017, 3, 6), date(2017, 3, 13), date(2017, 3, 20), REF_FONTE]   # inicial + 3 incrementais


@pytest.fixture(scope="module")
def origem():
    engine = criar_engine(CFG.origem)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def fonte_interna():
    """DW temporário carregado pelo ETL a partir da origem (só lida), com várias execuções na raw."""
    base = DwTemporario("fonte")
    try:
        for i, ref in enumerate(SEQUENCIA):
            etapa_factos_internos(ref, "inicial" if i == 0 else "incremental", base.cfg)
        yield base
    finally:
        base.apagar()


@integracao
@pytest.mark.parametrize("ref, watermark", [(REF_FONTE, None), (REF_FONTE, datetime(2017, 3, 19, 12)),
                                            (date(2017, 3, 20), None)])
def test_extracao_da_raw_igual_a_da_origem(fonte_interna, origem, ref, watermark):
    """Mesmas colunas, tipos, linhas e ordem que os extratores da origem, para qualquer janela já extraída."""
    for fonte in FONTES_INTERNAS:
        da_origem = fonte.extrair(origem, ref, watermark)
        da_raw = extract_raw.extrator(fonte.nome)(fonte_interna.engine, ref, watermark)
        assert set(da_raw) == set(da_origem)
        for nome, df in da_origem.items():
            pd.testing.assert_frame_equal(da_raw[nome], df, obj=f"{fonte.nome}.{nome}")
    assert len(da_origem["vendas"]) > 0


@integracao
def test_dados_mestre_da_raw_iguais_aos_da_origem(fonte_interna, origem):
    for da_raw, da_origem in zip(extract_raw.extrair_mestre(fonte_interna.engine, REF_FONTE),
                                 _extrair_mestre(origem, REF_FONTE)):
        pd.testing.assert_frame_equal(da_raw, da_origem)


@integracao
def test_reviews_da_raw_ultima_copia_e_ate_execucao():
    """Duas extrações das reviews, como na recarga de 2026-12-10: a 2.ª repete as reviews da 1.ª, muda uma, traz uma
    nova e muda o conteúdo de um produto. Por omissão lê-se a última cópia; com `ate_execucao`, o que existia então."""
    base = DwTemporario("reviews_raw")
    try:
        nova = _review("u8", "A2", "2017-03-21 12:00:00.500", 4.0)
        r1, p1 = reviews_sinteticas(), produtos_sinteticos()
        r2 = reviews_sinteticas(nova)
        r2.loc[r2["review_id"].str.startswith("u3|"), "compra_verificada"] = True
        p2 = produtos_sinteticos(caracteristicas_a2=("Soft", "Long sleeve"))
        e1, e2 = (controlo.iniciar_execucao(base.engine, "etl", "fact_opiniao_atributo", "inicial", date(2020, 2, 24))
                  for _ in range(2))
        with base.engine.begin() as c:
            inserir_extracao_reviews(c, r1, p1, e1)
            inserir_extracao_reviews(c, r2, p2, e2)
        fim = date(2017, 3, 27)

        pd.testing.assert_frame_equal(extract_raw.extrair_reviews(base.engine, None, fim), ao_segundo(r2))
        pd.testing.assert_frame_equal(extract_raw.extrair_reviews(base.engine, None, fim, ate_execucao=e1),
                                      ao_segundo(r1))
        semana = extract_raw.extrair_reviews(base.engine, date(2017, 3, 13), date(2017, 3, 20))
        assert set(semana["review_id"].str[:2]) == {"u3", "u4", "u5", "u6", "u7"}
        assert extract_raw.extrair_reviews(base.engine, date(2017, 3, 6), date(2017, 3, 13))["review_id"].str[:2] \
            .tolist() == ["u1", "u2"]                                   # 23:59:59 de domingo fica na sua semana

        for ate, esperado in ((None, p2), (e1, p1)):
            obtido = extract_raw.extrair_produtos_amazon(base.engine, None, fim, ate_execucao=ate)
            assert obtido.columns.tolist() == ext_rev.COLUNAS_PRODUTOS
            assert obtido.to_dict("records") == esperado.to_dict("records")
            reviews = r2 if ate is None else r1
            pd.testing.assert_frame_equal(
                transformar_reviews(extract_raw.extrair_reviews(base.engine, None, fim, ate), obtido, TERMOS).stg,
                transformar_reviews(reviews, esperado, TERMOS).stg)
        assert extract_raw.extrair_produtos_amazon(base.engine, date(2017, 3, 20), fim)["parent_asin"].tolist() == ["A2"]
    finally:
        base.apagar()
