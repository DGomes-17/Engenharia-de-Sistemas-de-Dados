"""Reprocessamento a partir da camada raw, sem voltar à origem nem ao MongoDB (E50).

Testes:
  * unitários: as reviews e os produtos lidos da raw voltam à forma que o extrator do MongoDB devolve, e a
    transformação dá o mesmo resultado; projeção dos factos por chaves naturais; resumo da comparação; recusas
    antes de qualquer ligação (destino sem o prefixo ou igual à base da raw, nenhum facto, primeira extração sem
    reviews);
  * integração, em bases TEMPORÁRIAS `visuelle_dw_teste_reprocessamento_*` no servidor do DW (criadas e apagadas
    pelos próprios testes, também quando a criação falha; nunca escrevem no DW principal nem na origem). A
    configuração da origem aponta para uma porta onde não há nada, e no reprocessamento a «origem» do ETL passa a ser
    o DW lido, que não tem o esquema origem: um extrator da origem esquecido faria o teste falhar;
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
from src.main_etl import (FONTE_REVIEWS, FONTES_INTERNAS, _extrair_mestre, etapa_dimensoes, etapa_factos_internos,
                          etapa_google_trends)
from src.utils import controlo
from src.utils import verificar_reprocessamento as vr
from src.utils.bd import criar_engine
from src.utils.supressao import ListaSupressao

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
        # o mesmo contrato que o extrator da origem que substitui (FonteInterna.extrair), incluindo a lista de
        # supressão do RC8; uma assinatura diferente só falharia nos testes de integração (bateria de 19/12/2026)
        assert (len(inspect.signature(extract_raw.extrator(fonte.nome)).parameters)
                == len(inspect.signature(fonte.extrair).parameters)), fonte.nome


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


@pytest.mark.unitario
def test_projecao_dos_factos_por_chaves_naturais():
    assert vr.projecao_natural("dw.fact_reposicao", ["produto_key", "loja_key", "data_key", "unidades_repostas"]) == (
        "SELECT p.produto_id, l.loja_id, f.data_key, f.unidades_repostas FROM dw.fact_reposicao f "
        "JOIN dw.dim_produto p ON p.produto_key = f.produto_key JOIN dw.dim_loja l ON l.loja_key = f.loja_key")
    assert vr.projecao_natural("dw.fact_opiniao_atributo", ["atributo_key", "data_key", "n_reviews"]) == (
        "SELECT a.tipo, a.valor, f.data_key, f.n_reviews FROM dw.fact_opiniao_atributo f "
        "JOIN dw.dim_atributo a ON a.atributo_key = f.atributo_key")
    with pytest.raises(ValueError, match="modelo_key"):
        vr.projecao_natural("dw.fact_previsao", ["modelo_key", "data_key"])


@pytest.mark.unitario
def test_resumo_da_comparacao():
    igual = vr.Comparacao("fact_opiniao_atributo", n_dw=6433, n_reprocessado=6433, so_no_dw=0, so_no_reprocessado=0)
    assert igual.ok and igual.iguais == 6433 and igual.diferentes == 0
    assert "iguais     6 433 | diferentes 0 (só no DW 0; só no reprocessado 0)" in igual.linha()
    diferente = vr.Comparacao("fact_compra", n_dw=10, n_reprocessado=11, so_no_dw=1, so_no_reprocessado=2)
    assert not diferente.ok and diferente.iguais == 9 and diferente.diferentes == 3
    so_a_mais = vr.Comparacao("fact_compra", n_dw=10, n_reprocessado=11, so_no_dw=0, so_no_reprocessado=1)
    assert not so_a_mais.ok and so_a_mais.iguais == 10


def _nao_chamar(*args, **kwargs):
    raise AssertionError("não devia chegar às bases")


@pytest.mark.unitario
def test_base_temporaria_so_com_o_prefixo_e_diferente_da_raw():
    """Recusas antes de qualquer ligação: o destino é recriado com DROP DATABASE, por isso nunca pode ser uma base
    principal nem a base de onde se lê a raw."""
    for nome in (CFG.dw.nome, CFG.origem.nome, "visuelle_dw_demo"):
        with pytest.raises(ValueError, match=PREFIXO):
            vr.reprocessar(CFG, ["fact_compra"], destino=nome)
        with pytest.raises(ValueError, match=PREFIXO):
            vr.apagar_base_temporaria(dataclasses.replace(CFG.dw, nome=nome))
    with pytest.raises(ValueError, match="fontes desconhecidas"):
        vr.reprocessar(CFG, ["fact_previsao"])
    with pytest.raises(ValueError, match="nenhum facto"):
        vr.reprocessar(CFG, [], base_raw=PREFIXO + "inexistente", destino=PREFIXO + "nenhum")
    with pytest.raises(ValueError, match="de onde se lê a raw"):
        vr.reprocessar(CFG, ["fact_compra"], base_raw=PREFIXO + "mesma", destino=PREFIXO + "mesma")


@pytest.mark.unitario
def test_primeira_extracao_recusada_sem_reviews(monkeypatch, capsys):
    """--reviews-primeira-extracao sem fact_opiniao_atributo nas fontes, ou sem reviews na raw, termina com uma
    mensagem em vez de reprocessar outra coisa."""
    monkeypatch.setattr(vr, "carregar_config", _nao_chamar)
    with pytest.raises(SystemExit) as erro:
        vr.main(["--fontes", "fact_compra", "--reviews-primeira-extracao"])
    assert erro.value.code == 2 and "fact_opiniao_atributo" in capsys.readouterr().err

    monkeypatch.setattr(vr, "carregar_config", lambda: CFG)
    monkeypatch.setattr(vr, "primeira_extracao_reviews", lambda engine: None)
    monkeypatch.setattr(vr, "reprocessar", _nao_chamar)
    with pytest.raises(SystemExit) as erro:
        vr.main(["--base-raw", PREFIXO + "vazia", "--fontes", "fact_opiniao_atributo", "--reviews-primeira-extracao"])
    assert erro.value.code == 2 and "não tem reviews" in capsys.readouterr().err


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
        da_origem = fonte.extrair(origem, ref, watermark, ListaSupressao())
        da_raw = extract_raw.extrator(fonte.nome)(fonte_interna.engine, ref, watermark, ListaSupressao())
        assert set(da_raw) == set(da_origem)
        for nome, df in da_origem.items():
            pd.testing.assert_frame_equal(da_raw[nome], df, obj=f"{fonte.nome}.{nome}")
    assert len(da_origem["vendas"]) > 0


@integracao
def test_extracao_da_raw_aplica_a_lista_de_supressao(fonte_interna, origem):
    """Um titular na lista de supressão (RC8) não volta num reprocessamento: a raw exclui-o como a origem."""
    compras = next(f for f in FONTES_INTERNAS if f.nome == "origem.compra_cliente")
    todas = compras.extrair(origem, REF_FONTE, None, ListaSupressao())["compras"]
    cliente = int(todas["cliente_id"].mode().iloc[0])
    lista = ListaSupressao(clientes=frozenset({cliente}))
    da_origem = compras.extrair(origem, REF_FONTE, None, lista)["compras"]
    da_raw = extract_raw.extrator(compras.nome)(fonte_interna.engine, REF_FONTE, None, lista)["compras"]
    pd.testing.assert_frame_equal(da_raw, da_origem)
    assert cliente not in set(da_raw["cliente_id"])
    assert len(da_raw) == len(todas) - int((todas["cliente_id"] == cliente).sum()) > 0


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


# ====================================================================== reprocessamento verificado contra o DW
SEM_ORIGEM = dataclasses.replace(CFG, origem=ORIGEM_INALCANCAVEL)
INTERNOS = list(vr.FACTOS_INTERNOS)


def apagar(sufixo: str) -> None:
    vr.apagar_base_temporaria(dataclasses.replace(CFG.dw, nome=PREFIXO + sufixo))


def dimensoes_naturais(engine) -> list:
    return q(engine, """SELECT p.produto_id, p.estacao, p.tipo_estacao, p.ano_estacao, ca.valor, co.valor, te.valor,
                               p.atributos_conhecidos, p.data_lancamento_ref, p.origem_data_lancamento
                        FROM dw.dim_produto p JOIN dw.dim_atributo ca ON ca.atributo_key = p.categoria_key
                        JOIN dw.dim_atributo co ON co.atributo_key = p.cor_key
                        JOIN dw.dim_atributo te ON te.atributo_key = p.tecido_key ORDER BY 1""")


@pytest.fixture(scope="module")
def reprocessado(fonte_interna):
    """As três fontes internas reprocessadas a partir da raw de `fonte_interna`, com a origem inalcançável."""
    destino = PREFIXO + "destino"
    comparacoes = vr.reprocessar(SEM_ORIGEM, INTERNOS, base_raw=fonte_interna.nome, destino=destino, manter=True)
    engine = criar_engine(dataclasses.replace(CFG.dw, nome=destino))
    try:
        yield comparacoes, engine
    finally:
        engine.dispose()
        apagar("destino")


@integracao
def test_base_temporaria_apagada_se_a_criacao_falhar(monkeypatch):
    """Uma falha ao criar a estrutura da base temporária não a deixa no servidor."""
    def falhar(cfg):
        raise RuntimeError("falha simulada ao criar a estrutura")

    monkeypatch.setattr(vr, "_referencias", lambda raw: {f.nome: REF_FONTE for f in FONTES_INTERNAS})
    monkeypatch.setattr(vr, "criar", falhar)
    servidor = criar_engine(CFG.dw)
    try:
        with pytest.raises(RuntimeError, match="falha simulada"):
            vr.reprocessar(SEM_ORIGEM, ["fact_compra"], base_raw=PREFIXO + "sem_raw", destino=PREFIXO + "falha")
        assert q(servidor, "SELECT count(*) FROM pg_database WHERE datname = :d", d=PREFIXO + "falha") == [(0,)]
    finally:
        servidor.dispose()
        apagar("falha")


@integracao
def test_fontes_internas_reprocessadas_sem_a_origem_iguais_ao_dw(reprocessado, fonte_interna):
    comparacoes, _ = reprocessado
    assert [c.facto for c in comparacoes] == INTERNOS
    for c in comparacoes:
        n = q(fonte_interna.engine, f"SELECT count(*) FROM dw.{c.facto}")[0][0]
        assert c.ok and c.iguais == c.n_dw == c.n_reprocessado == n > 0, c.linha()


@integracao
def test_dimensoes_watermarks_e_quarentena_reprocessados(reprocessado, fonte_interna):
    _, destino = reprocessado
    assert dimensoes_naturais(destino) == dimensoes_naturais(fonte_interna.engine)
    watermarks = "SELECT fonte, ultima_data_negocio, data_referencia FROM ctl.watermark ORDER BY 1"
    assert q(destino, watermarks) == q(fonte_interna.engine, watermarks)
    quarentena = "SELECT DISTINCT regra, fonte, tabela_destino, chave_origem FROM ctl.quarentena ORDER BY 1, 2, 3, 4"
    assert q(destino, quarentena) == q(fonte_interna.engine, quarentena)
    assert q(destino, "SELECT DISTINCT processo FROM ctl.execucao") == [("etl",)]


@integracao
def test_comparacao_encontra_as_diferencas(reprocessado, fonte_interna):
    _, destino = reprocessado
    with destino.begin() as c:
        c.execute(text("""UPDATE dw.fact_reposicao SET unidades_repostas = unidades_repostas + 1
                          WHERE (produto_key, loja_key, data_key) IN
                                (SELECT produto_key, loja_key, data_key FROM dw.fact_reposicao ORDER BY 1, 2, 3 LIMIT 1)"""))
        c.execute(text("""DELETE FROM dw.fact_reposicao WHERE (produto_key, loja_key, data_key) IN
                          (SELECT produto_key, loja_key, data_key FROM dw.fact_reposicao ORDER BY 1 DESC, 2, 3 LIMIT 1)"""))
    c = vr.comparar(fonte_interna.engine, destino, "fact_reposicao")
    assert (c.so_no_dw, c.so_no_reprocessado, c.n_dw - c.n_reprocessado) == (2, 1, 1) and not c.ok


COLUNAS_RAW = {"raw.compra_cliente": "linha_id, cliente_id, loja_id, produto_id, data_hora, quantidade",
               "raw.reposicao": "reposicao_id, produto_id, loja_id, ano_iso, semana_iso, semana_inicio, quantidade"}


@integracao
def test_ultima_copia_quando_a_raw_repete_chaves(fonte_interna):
    """Uma nova cópia das últimas extrações (talões e reposições) com um talão alterado: nada é contado duas vezes e
    vale a cópia mais recente."""
    raw = fonte_interna.engine
    e = controlo.iniciar_execucao(raw, "etl", "teste_copia", "incremental", REF_FONTE)
    try:
        with raw.begin() as c:
            for tabela, colunas in COLUNAS_RAW.items():
                c.execute(text(f"""INSERT INTO {tabela} (execucao_id, {colunas}) SELECT :e, {colunas} FROM {tabela}
                                   WHERE execucao_id = (SELECT max(execucao_id) FROM {tabela})"""), {"e": e})
            linha = c.execute(text("SELECT min(linha_id) FROM raw.compra_cliente WHERE execucao_id = :e"), {"e": e}).scalar_one()
            c.execute(text("UPDATE raw.compra_cliente SET quantidade = quantidade + 1 WHERE execucao_id = :e AND linha_id = :l"),
                      {"e": e, "l": linha})
        comparacoes = vr.reprocessar(SEM_ORIGEM, ["fact_compra", "fact_reposicao"], base_raw=fonte_interna.nome,
                                     destino=PREFIXO + "copias")
        assert [(c.facto, c.so_no_dw, c.so_no_reprocessado, c.n_dw == c.n_reprocessado) for c in comparacoes] == [
            ("fact_compra", 1, 1, True), ("fact_reposicao", 0, 0, True)]
    finally:
        with raw.begin() as c:
            for tabela in COLUNAS_RAW:
                c.execute(text(f"DELETE FROM {tabela} WHERE execucao_id = :e"), {"e": e})
            c.execute(text("DELETE FROM ctl.execucao WHERE execucao_id = :e"), {"e": e})
        apagar("copias")


@integracao
@pytest.mark.dados
def test_google_trends_reprocessado_pela_linha_de_comandos(tmp_path, capsys):
    """Duas cargas do Google Trends (inicial e incremental) num DW temporário; o comando reprocessa-o e apaga a base."""
    fonte = DwTemporario("fonte_gt")
    try:
        etapa_dimensoes(date(2020, 2, 24), fonte.cfg)
        etapa_google_trends(date(2016, 1, 4), "inicial", fonte.cfg, tmp_path)
        etapa_google_trends(date(2016, 3, 7), "incremental", fonte.cfg, tmp_path)
        assert vr.main(["--base-raw", fonte.nome, "--destino", PREFIXO + "gt", "--fontes", "fact_interesse_pesquisa"]) == 0
        saida = capsys.readouterr().out
        n = q(fonte.engine, "SELECT count(*) FROM dw.fact_interesse_pesquisa")[0][0]
        assert n > 0 and f"iguais {n:>9,d}".replace(",", " ") + " | diferentes 0" in saida
        assert q(fonte.engine, "SELECT count(*) FROM pg_database WHERE datname = :d", d=PREFIXO + "gt") == [(0,)]
    finally:
        fonte.apagar()
        apagar("gt")


def carregar_reviews_como_o_etl(engine, reviews, produtos, execucao_id: int, ref: date) -> None:
    """Raw, stg, facto e watermark de uma carga inicial das reviews, como a etapa reviews (o facto começa vazio, como na
    recarga de 2026-12-10), sem passar pelo MongoDB."""
    with engine.begin() as c:
        termos = [t for (t,) in c.execute(text(vr.SQL_TERMOS_REVIEWS))]
        inserir_extracao_reviews(c, reviews, produtos, execucao_id)
        c.execute(text("TRUNCATE stg.opiniao_atributo"))
        c.execute(text("DELETE FROM dw.fact_opiniao_atributo"))
        c.execute(text("DELETE FROM ctl.watermark WHERE fonte = :f"), {"f": FONTE_REVIEWS.nome})
        loader.copiar(c, "stg.opiniao_atributo", transformar_reviews(reviews, produtos, termos).stg)
        loader.carregar_facto(c, FONTE_REVIEWS.facto, execucao_id)
        controlo.atualizar_watermark(c, FONTE_REVIEWS.nome, datetime(2020, 2, 17), execucao_id, ref)


@integracao
def test_reviews_reprocessadas_da_primeira_ou_da_ultima_extracao():
    fonte = DwTemporario("fonte_reviews")
    try:
        etapa_dimensoes(date(2020, 2, 24), fonte.cfg)
        r1, p1 = reviews_sinteticas(), produtos_sinteticos()
        r2 = reviews_sinteticas(_review("u8", "A2", "2017-03-21 12:00:00.500", 4.0))
        e1, e2 = (controlo.iniciar_execucao(fonte.engine, "etl", "fact_opiniao_atributo", "inicial", date(2020, 2, 24))
                  for _ in range(2))
        carregar_reviews_como_o_etl(fonte.engine, r1, p1, e1, date(2020, 2, 24))
        carregar_reviews_como_o_etl(fonte.engine, r2, p1, e2, date(2020, 2, 24))
        n = q(fonte.engine, "SELECT count(*) FROM dw.fact_opiniao_atributo")[0][0]

        [ultima] = vr.reprocessar(SEM_ORIGEM, ["fact_opiniao_atributo"], base_raw=fonte.nome, destino=PREFIXO + "rev")
        assert ultima.ok and ultima.iguais == n > 0, ultima.linha()

        assert vr.primeira_extracao_reviews(fonte.engine) == e1
        [primeira] = vr.reprocessar(SEM_ORIGEM, ["fact_opiniao_atributo"], base_raw=fonte.nome, destino=PREFIXO + "rev",
                                    reviews_ate_execucao=e1, manter=True)
        assert not primeira.ok and primeira.so_no_dw > 0
        destino = criar_engine(dataclasses.replace(CFG.dw, nome=PREFIXO + "rev"))
        try:
            termos = [t for (t,) in q(destino, vr.SQL_TERMOS_REVIEWS)]
            esperado = transformar_reviews(r1, p1, termos).stg
            obtido = q(destino, """SELECT a.termo_pesquisa, d.data, f.n_reviews, f.n_produtos, f.soma_notas, f.n_positivas,
                                          f.n_verificadas, f.n_reviews_vestuario_semana
                                   FROM dw.fact_opiniao_atributo f JOIN dw.dim_atributo a USING (atributo_key)
                                   JOIN dw.dim_data d USING (data_key) ORDER BY 1, 2""")
            assert obtido == [(t, s.date(), *map(int, resto)) for t, s, *resto in esperado.itertuples(index=False)]
        finally:
            destino.dispose()
    finally:
        fonte.apagar()
        apagar("rev")


@pytest.mark.completo
def test_primeira_extracao_das_reviews_reproduz_o_facto_do_dw_principal():
    """Demonstração da P-07: a primeira extração das reviews, guardada na raw do DW principal (só lido) antes da recarga
    de 2026-12-10, com a regra atual, dá o mesmo facto que a recarga obteve indo de novo ao MongoDB."""
    dw = criar_engine(CFG.dw)
    try:
        primeira = vr.primeira_extracao_reviews(dw)
    finally:
        dw.dispose()
    try:
        [c] = vr.reprocessar(SEM_ORIGEM, ["fact_opiniao_atributo"], destino=PREFIXO + "p07",
                             reviews_ate_execucao=primeira)
        assert c.ok and c.iguais == c.n_dw > 0, c.linha()
    finally:
        apagar("p07")
