"""Fase 1 — base de origem `visuelle_origem` (precisa da importação já feita).

Os valores esperados são de dois tipos:
  * constantes documentadas (contagens e problemas conhecidos, ver docs/fase1_origem.md);
  * valores recalculados diretamente dos CSV originais neste teste (somas por coluna),
    para provar que a passagem de largo a longo não perde nem inventa dados.
"""
from decimal import Decimal

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from src.bootstrap.importar_origem import ImportacaoJaExiste, importar
from src.config import carregar_config
from src.utils.bd import criar_engine
from src.utils.integridade import ler_manifesto, verificar

pytestmark = pytest.mark.integracao
CFG = carregar_config()
SEMANAS = [str(k) for k in range(12)]

CONTAGENS = {
    "loja": 129,
    "produto": 5_577,
    "cliente": 665_285,
    "compra_cliente": 3_184_162,
    "lancamento_produto_loja": 106_850,
    "venda_semanal_relatorio": 1_282_200,
    "desconto_semanal": 1_282_200,
    "reposicao": 949_766,
}


@pytest.fixture(scope="module")
def bd():
    engine = criar_engine(CFG.origem)
    with engine.connect() as ligacao:
        yield lambda sql, **p: ligacao.execute(text(sql), p)
    engine.dispose()


def um(bd, sql, **p):
    return bd(sql, **p).scalar_one()


def soma_exata(serie: pd.Series) -> Decimal:
    """Soma exata da representação decimal de cada valor (ignora NaN).

    Compara com sum(x::text::numeric) no PostgreSQL (o cast direto float8::numeric arredonda a 15 algarismos): ambas são exatas e independentes da ordem,
    ao contrário de somar double precision (a agregação paralela muda a ordem e a 12.ª casa decimal).
    """
    return sum((Decimal(repr(float(v))) for v in serie.dropna()), Decimal(0))


@pytest.fixture(scope="module")
def csv():
    p = CFG.caminho_fonte
    return {"sales": pd.read_csv(p("sales.csv"), index_col=0),
            "precos": pd.read_csv(p("price_discount_series.csv")),
            "reposicoes": pd.read_csv(p("restocks.csv")),
            "taloes": pd.read_csv(p("customer_data.csv"), usecols=["customer", "retail", "external_code", "qty"])}


# ------------------------------------------------------------------ estrutura
def test_existem_as_oito_tabelas_de_negocio_e_o_registo(bd):
    tabelas = {r[0] for r in bd("SELECT table_name FROM information_schema.tables WHERE table_schema = 'origem'")}
    assert tabelas == set(CONTAGENS) | {"importacao"}


def test_todas_as_tabelas_tem_chave_primaria(bd):
    sem_pk = bd("""SELECT t.table_name FROM information_schema.tables t
                   WHERE t.table_schema = 'origem' AND NOT EXISTS (
                     SELECT 1 FROM information_schema.table_constraints c
                     WHERE c.table_schema = t.table_schema AND c.table_name = t.table_name
                       AND c.constraint_type = 'PRIMARY KEY')""").all()
    assert sem_pk == []


def test_chaves_estrangeiras_previstas(bd):
    fks = {r[0] for r in bd("""SELECT conname FROM pg_constraint c JOIN pg_namespace n ON n.oid = c.connamespace
                               WHERE n.nspname = 'origem' AND c.contype = 'f' AND c.convalidated""")}
    assert fks == {"fk_compra_cliente", "fk_compra_loja", "fk_compra_produto",
                   "fk_lancamento_produto", "fk_lancamento_loja", "fk_venda_lancamento",
                   "fk_desconto_lancamento", "fk_reposicao_produto", "fk_reposicao_loja"}


def test_indices_para_extracao_incremental(bd):
    indices = {r[0] for r in bd("SELECT indexname FROM pg_indexes WHERE schemaname = 'origem'")}
    for esperado in ("ix_compra_data_hora", "ix_venda_semana_inicio", "ix_desconto_semana_inicio",
                     "ix_reposicao_semana_inicio", "ix_compra_produto_data", "ix_reposicao_produto_loja"):
        assert esperado in indices


# ------------------------------------------------------------------ contagens
@pytest.mark.parametrize("tabela,esperado", CONTAGENS.items())
def test_contagem_de_linhas(bd, tabela, esperado):
    assert um(bd, f"SELECT count(*) FROM origem.{tabela}") == esperado


def test_produtos_com_e_sem_atributos(bd):
    assert um(bd, "SELECT count(*) FROM origem.produto WHERE atributos_conhecidos") == 5_355
    assert um(bd, "SELECT count(*) FROM origem.produto WHERE NOT atributos_conhecidos") == 222
    assert um(bd, "SELECT count(*) FROM origem.produto WHERE NOT atributos_conhecidos AND categoria IS NOT NULL") == 0


# ------------------------------------------------------------------ quantidades (comparadas com os CSV)
def test_unidades_do_relatorio_por_semana_do_ciclo(bd, csv):
    bd_somas = dict(bd("SELECT semana_ciclo, sum(unidades) FROM origem.venda_semanal_relatorio GROUP BY 1").all())
    for k in range(12):
        assert bd_somas[k] == int(csv["sales"][str(k)].sum()), f"semana {k}"
    assert sum(bd_somas.values()) == 1_599_100


def test_descontos_por_semana_do_ciclo(bd, csv):
    bd_somas = dict(bd("SELECT semana_ciclo, sum(desconto::text::numeric) FROM origem.desconto_semanal GROUP BY 1").all())
    for k in range(12):
        assert bd_somas[k] == soma_exata(csv["precos"][str(k)]), f"semana {k}"


def test_precos_e_total_reposto_reportado(bd, csv):
    assert um(bd, "SELECT sum(preco_normalizado::text::numeric) FROM origem.lancamento_produto_loja") == \
        soma_exata(csv["precos"]["price"])
    assert um(bd, "SELECT sum(total_reposto_reportado) FROM origem.lancamento_produto_loja") == \
        int(csv["sales"]["restock"].sum())


def test_quantidades_de_reposicoes_e_taloes(bd, csv):
    assert um(bd, "SELECT sum(quantidade) FROM origem.reposicao") == int(csv["reposicoes"]["qty"].sum()) == 4_943_230
    assert um(bd, "SELECT sum(quantidade) FROM origem.compra_cliente") == int(csv["taloes"]["qty"].sum()) == 3_232_399


def test_valores_de_um_par_conhecido_coincidem_com_o_csv(bd, csv):
    """Par (produto 5, loja 36): as 12 semanas na base são as 12 colunas do CSV, pela mesma ordem."""
    linha = csv["sales"].query("external_code == 5 and retail == 36").iloc[0]
    na_bd = [r[0] for r in bd("SELECT unidades FROM origem.venda_semanal_relatorio "
                              "WHERE produto_id = 5 AND loja_id = 36 ORDER BY semana_ciclo")]
    assert na_bd == [int(linha[k]) for k in SEMANAS]


# ------------------------------------------------------------------ datas e transformações estruturais
def test_semana_inicio_do_relatorio_e_lancamento_mais_7k(bd):
    for tabela in ("venda_semanal_relatorio", "desconto_semanal"):
        assert um(bd, f"""SELECT count(*) FROM origem.{tabela} v JOIN origem.lancamento_produto_loja l
                          USING (produto_id, loja_id)
                          WHERE v.semana_inicio <> l.data_lancamento + 7 * v.semana_ciclo""") == 0


def test_semana_inicio_das_reposicoes_corresponde_a_semana_iso(bd):
    assert um(bd, """SELECT count(*) FROM origem.reposicao
                     WHERE extract(isodow FROM semana_inicio) <> 1
                        OR to_char(semana_inicio, 'IYYY')::int <> ano_iso
                        OR to_char(semana_inicio, 'IW')::int <> semana_iso""") == 0


def test_datas_dos_taloes(bd):
    minimo, maximo = bd("SELECT min(data_hora), max(data_hora) FROM origem.compra_cliente").one()
    assert str(minimo) == "2016-12-01 17:58:46" and str(maximo) == "2021-06-24 11:10:42"


def test_identificadores_de_linha_seguem_a_ordem_do_csv(bd):
    assert bd("SELECT min(linha_id), max(linha_id) FROM origem.compra_cliente").one() == (1, 3_184_162)
    assert bd("SELECT min(reposicao_id), max(reposicao_id) FROM origem.reposicao").one() == (1, 949_766)
    primeira = bd("SELECT cliente_id, loja_id, produto_id, data_hora::text, quantidade "
                  "FROM origem.compra_cliente WHERE linha_id = 1").one()
    assert tuple(primeira) == (1, 0, 940, "2017-06-10 12:41:57", 1)


# ------------------------------------------------------------------ problemas de qualidade PRESERVADOS
def test_unidades_negativas_preservadas(bd):
    assert um(bd, "SELECT count(*) FROM origem.venda_semanal_relatorio WHERE unidades < 0") == 3_386
    semanas = {r[0] for r in bd("SELECT DISTINCT semana_ciclo FROM origem.venda_semanal_relatorio WHERE unidades < 0")}
    assert semanas == {4, 5, 9, 10}


def test_desconto_em_falta_preservado_como_nulo(bd):
    assert bd("SELECT produto_id, loja_id, semana_ciclo FROM origem.desconto_semanal "
              "WHERE desconto IS NULL").all() == [(4613, 102, 0)]


def test_duplicado_exato_nos_taloes_preservado(bd):
    assert um(bd, """SELECT count(*) FROM (SELECT 1 FROM origem.compra_cliente
                     GROUP BY cliente_id, loja_id, produto_id, data_hora, quantidade HAVING count(*) > 1) x""") == 1


def test_chave_duplicada_nas_reposicoes_preservada(bd):
    assert bd("""SELECT produto_id, loja_id, ano_iso, semana_iso, count(*) FROM origem.reposicao
                 GROUP BY 1, 2, 3, 4 HAVING count(*) > 1""").all() == [(3848, 19, 2019, 27, 2)]


def test_clientes_anomalos_e_cliente_zero_preservados(bd):
    anomalos = dict(bd("""SELECT cliente_id, count(*) FROM origem.compra_cliente
                          WHERE cliente_id IN (170903, 171118, 171119) GROUP BY 1""").all())
    assert anomalos == {170903: 34_346, 171118: 12_367, 171119: 9_196}
    assert um(bd, "SELECT count(*) FROM origem.cliente WHERE cliente_id = 0") == 1


def test_datas_fora_do_periodo_de_analise_preservadas(bd):
    assert um(bd, "SELECT count(*) FROM origem.reposicao WHERE ano_iso >= 2021") == 5_238
    assert um(bd, "SELECT count(*) FROM origem.compra_cliente WHERE data_hora >= '2020-03-01'") > 0


def test_cobertura_parcial_do_relatorio_preservada(bd):
    """sales.csv é um subconjunto: a maioria dos pares abastecidos não está no relatório."""
    pares_repostos = um(bd, "SELECT count(*) FROM (SELECT DISTINCT produto_id, loja_id FROM origem.reposicao) x")
    no_relatorio = um(bd, """SELECT count(*) FROM (SELECT DISTINCT r.produto_id, r.loja_id FROM origem.reposicao r
                             JOIN origem.lancamento_produto_loja l USING (produto_id, loja_id)) x""")
    assert pares_repostos == 379_562 and no_relatorio == 106_839


# ------------------------------------------------------------------ integridade referencial
@pytest.mark.parametrize("sql", [
    pytest.param("SELECT count(*) FROM origem.compra_cliente c LEFT JOIN origem.cliente x USING (cliente_id) "
                 "WHERE x.cliente_id IS NULL", id="compra->cliente"),
    pytest.param("SELECT count(*) FROM origem.compra_cliente c LEFT JOIN origem.produto x USING (produto_id) "
                 "WHERE x.produto_id IS NULL", id="compra->produto"),
    pytest.param("SELECT count(*) FROM origem.compra_cliente c LEFT JOIN origem.loja x USING (loja_id) "
                 "WHERE x.loja_id IS NULL", id="compra->loja"),
    pytest.param("SELECT count(*) FROM origem.reposicao r LEFT JOIN origem.produto x USING (produto_id) "
                 "WHERE x.produto_id IS NULL", id="reposicao->produto"),
    pytest.param("SELECT count(*) FROM origem.venda_semanal_relatorio v LEFT JOIN origem.lancamento_produto_loja l "
                 "USING (produto_id, loja_id) WHERE l.produto_id IS NULL", id="venda->lancamento"),
    pytest.param("SELECT count(*) FROM origem.desconto_semanal v LEFT JOIN origem.lancamento_produto_loja l "
                 "USING (produto_id, loja_id) WHERE l.produto_id IS NULL", id="desconto->lancamento"),
])
def test_sem_registos_orfaos(bd, sql):
    assert um(bd, sql) == 0


def test_cada_par_do_relatorio_tem_12_semanas_de_vendas_e_de_descontos(bd):
    for tabela in ("venda_semanal_relatorio", "desconto_semanal"):
        assert um(bd, f"""SELECT count(*) FROM (SELECT produto_id, loja_id FROM origem.{tabela}
                          GROUP BY 1, 2 HAVING count(*) <> 12) x""") == 0


# ------------------------------------------------------------------ integridade dos CSV e rastreabilidade
def test_registo_da_importacao_usa_os_hashes_do_manifesto(bd):
    manifesto = ler_manifesto()
    registos = dict(bd("SELECT ficheiro, sha256 FROM origem.importacao").all())
    assert set(registos) == {"sales.csv", "customer_data.csv", "price_discount_series.csv", "restocks.csv"}
    for ficheiro, h in registos.items():
        assert h == manifesto[ficheiro][1]


def test_csv_originais_continuam_intactos():
    assert verificar(CFG.dados_origem_dir) == []


# ------------------------------------------------------------------ repetição controlada
def test_reimportacao_sem_recriar_e_recusada_sem_alterar_dados(bd):
    antes = um(bd, "SELECT count(*) FROM origem.compra_cliente")
    with pytest.raises(ImportacaoJaExiste):
        importar(CFG, recriar=False)
    assert um(bd, "SELECT count(*) FROM origem.compra_cliente") == antes
