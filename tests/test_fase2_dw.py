"""Fase 2 — Data Warehouse: esquemas, controlo e dimensões.

Pré-requisitos: `python -m src.bootstrap.criar_dw` e
`python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24`.

Adaptações na Fase 3 (documentadas em docs/fase3_factos.md, secção "Testes das fases anteriores"):
os testes continuam a verificar o que a Fase 2 implementou, mas passam a aceitar as tabelas que a
Fase 3 acrescenta (raw/stg/factos, ctl.quarentena_detecao, ctl.script_sql), os watermarks das três
fontes internas e a quarentena com identidade estável (um registo por problema + histórico de deteções).

Adaptações na Fase 4 (docs/fase4_google_trends.md, secção "Testes das fases anteriores"): passam a aceitar
ctl.ficheiro_externo, raw.gtrends_interesse, stg.interesse_pesquisa, dw.fact_interesse_pesquisa e o watermark
do Google Trends; tem_serie_gt/qualidade_gt deixam de estar vazios e passam a ser verificados contra o facto.

Adaptações na Fase 5 (docs/fase5_analise.md, "Testes das fases anteriores"): o esquema dw passa a ter também
fact_tendencia_atributo e fact_previsao; o esquema ml (vazio até à Fase 4) passa a ter as 4 tabelas regeneráveis
da análise; os watermarks permitidos incluem os das etapas de análise.

Adaptações na Fase 6 (docs/fase6_previsao.md, "Testes das fases anteriores"): dw passa a ter a vista
vw_avaliacao_modelo e ml a tabela comparacao_atributo; acresce o watermark analise.previsao.

Adaptação na Fase 7 (docs/fase7_metabase.md): dw passa a ter as 6 vistas de 11_vistas_bi.sql (sem tabelas novas).

Adaptação do ADR-0025 (18_operacao_monitorizacao_e_lojas.sql): dw passa a ter as vistas vw_execucoes_falhadas (RO7)
e vw_monitorizacao_modelos (RM7). Falha num DW onde o 18 ainda não foi aplicado (criar_dw --atualizar).
"""
from datetime import date, timedelta

import pandas as pd
import pytest
from sqlalchemy import text

from src.bootstrap.criar_dw import EstruturaJaExiste, criar
from src.config import carregar_config
from src.etl.extratores.extract_origem import extrair_marcos_produto
from src.etl.transforms.transform_dimensoes import TERMOS_AMBIGUOS, transformar_produtos
from src.main_etl import DATA_REFERENCIA_PADRAO, etapa_dimensoes
from src.utils import controlo, quarentena
from src.utils.bd import criar_engine

pytestmark = pytest.mark.integracao
CFG = carregar_config()


@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(CFG.dw)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def origem():
    engine = criar_engine(CFG.origem)
    yield engine
    engine.dispose()


def q(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).all()


def um(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar_one()


# ================================================================== estrutura e separação
def test_os_cinco_esquemas_existem_e_estao_documentados(dw):
    esquemas = dict(q(dw, "SELECT nspname, obj_description(oid) FROM pg_namespace "
                          "WHERE nspname IN ('raw','stg','dw','ml','ctl')"))
    assert set(esquemas) == {"raw", "stg", "dw", "ml", "ctl"}
    assert all(esquemas.values())


def test_dw_separado_da_origem(dw):
    assert um(dw, "SELECT current_database()") == CFG.dw.nome != CFG.origem.nome
    assert um(dw, "SELECT count(*) FROM pg_namespace WHERE nspname = 'origem'") == 0
    assert um(dw, "SELECT count(*) FROM pg_extension WHERE extname IN ('dblink', 'postgres_fdw')") == 0


def test_origem_nao_foi_alterada(origem):
    contagens = dict(q(origem, """SELECT 'compra', count(*) FROM origem.compra_cliente UNION ALL
                                  SELECT 'reposicao', count(*) FROM origem.reposicao UNION ALL
                                  SELECT 'produto', count(*) FROM origem.produto UNION ALL
                                  SELECT 'loja', count(*) FROM origem.loja"""))
    assert contagens == {"compra": 3_184_162, "reposicao": 949_766, "produto": 5_577, "loja": 129}
    esquemas = {r[0] for r in q(origem, "SELECT DISTINCT table_schema FROM information_schema.tables "
                                        "WHERE table_schema NOT IN ('pg_catalog','information_schema')")}
    assert esquemas == {"origem"}


def _tabelas(dw, esquema):
    return {r[0] for r in q(dw, "SELECT table_name FROM information_schema.tables WHERE table_schema = :e", e=esquema)}


# Tabelas acrescentadas pela Fase 3 (06_factos_internos.sql e registo de scripts do criar_dw)
CTL_FASE3 = {"quarentena_detecao", "script_sql"}
RAW_FASE3 = {"compra_cliente", "reposicao", "venda_semanal_relatorio", "desconto_semanal", "lancamento_produto_loja"}
STG_FASE3 = {"compra_cliente", "reposicao", "relatorio_vendas"}
FACTOS_FASE3 = {"fact_compra", "fact_reposicao", "fact_relatorio_vendas"}
# Tabelas acrescentadas pela Fase 4 (07_google_trends.sql)
CTL_FASE4, RAW_FASE4, STG_FASE4, FACTOS_FASE4 = ({"ficheiro_externo"}, {"gtrends_interesse"},
                                                 {"interesse_pesquisa"}, {"fact_interesse_pesquisa"})
# Tabelas acrescentadas pela Fase 5 (08_factos_analiticos.sql, 09_ml.sql)
FACTOS_FASE5 = {"fact_tendencia_atributo", "fact_previsao"}
ML_FASE5 = {"painel_par_semana", "variaveis_produto_d14", "avaliacao_deteccao", "sensibilidade_par_ativo"}
# Acrescentados pela Fase 6 (10_vistas.sql): a vista de avaliação (information_schema.tables inclui vistas) e a
# tabela regenerável da comparação emparelhada
DW_FASE6, ML_FASE6 = {"vw_avaliacao_modelo"}, {"comparacao_atributo"}
# Acrescentadas pela Fase 7 (11_vistas_bi.sql): vistas para o Metabase (nenhuma tabela nova)
DW_FASE7 = {"vw_taloes_semanais_atributo", "vw_relatorio_semanal_atributo", "vw_comparacao_modelos",
            "vw_qualidade_quarentena", "vw_qualidade_cargas", "vw_qualidade_watermark"}
# Acrescentadas pela Fase 9 (12_reviews.sql, ADR-0019): reviews da Amazon e o facto atributo × semana
RAW_FASE9, STG_FASE9 = {"reviews_amazon", "produtos_amazon"}, {"produtos_amazon", "opiniao_atributo"}
DW_FASE9, ML_FASE9 = {"fact_opiniao_atributo", "vw_opiniao_atributo"}, {"comparacao_reviews"}
# Acrescentadas pela decisão D-03 (13_avaliacao_alertas.sql): avaliação dos alertas, regenerada pela análise
ML_D03 = {"antecedencia_deteccao", "curva_espera_deteccao", "persistencia_alertas"}
# Acrescentada pela decisão D-12 (15_vista_loja_semana.sql): vista loja x semana para o dashboard 7 (a D-09, com o
# 14, só acrescentou colunas)
DW_D12 = {"vw_loja_semana"}
# Acrescentadas pela auditoria final (16_robustez_e_correcoes.sql): experiência de robustez da deteção (P-06)
ML_ROBUSTEZ = {"robustez_deteccao", "robustez_leitura"}
# Acrescentadas pelo ADR-0025 (18_operacao_monitorizacao_e_lojas.sql): aviso de falhas (RO7) e monitorização (RM7);
# o 18 redefine também vw_loja_semana, que já estava no conjunto
DW_OPERACAO = {"vw_execucoes_falhadas", "vw_monitorizacao_modelos"}


def test_tabelas_de_controlo(dw):
    assert _tabelas(dw, "ctl") == {"execucao", "watermark", "erro", "regra_qualidade", "quarentena"} | CTL_FASE3 | CTL_FASE4


def test_tabelas_raw_e_stg_das_dimensoes(dw):
    assert _tabelas(dw, "raw") == {"produto", "loja", "produto_marco"} | RAW_FASE3 | RAW_FASE4 | RAW_FASE9
    assert _tabelas(dw, "stg") == {"produto", "loja"} | STG_FASE3 | STG_FASE4 | STG_FASE9
    nao_registadas = {r[0] for r in q(dw, "SELECT relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                                          "WHERE n.nspname = 'stg' AND c.relkind = 'r' AND c.relpersistence = 'u'")}
    assert nao_registadas == {"produto", "loja"} | STG_FASE3 | STG_FASE4 | STG_FASE9   # stg continua toda UNLOGGED


def test_as_cinco_dimensoes_e_so_os_factos_implementados(dw):
    """Fase 2: 5 dimensões. Fase 3: + 3 factos internos. Fase 4: + fact_interesse_pesquisa. Fase 5: + 2 factos
    analíticos e as tabelas ml (o plano prevê 6 factos no total). Fase 9: + fact_opiniao_atributo (ADR-0019).
    D-12: + a vista vw_loja_semana. ADR-0025: + 2 vistas de operação. Mais nenhum."""
    assert _tabelas(dw, "dw") == {"dim_data", "dim_produto", "dim_loja", "dim_atributo", "dim_modelo"} \
        | FACTOS_FASE3 | FACTOS_FASE4 | FACTOS_FASE5 | DW_FASE6 | DW_FASE7 | DW_FASE9 | DW_D12 | DW_OPERACAO
    assert _tabelas(dw, "ml") == ML_FASE5 | ML_FASE6 | ML_FASE9 | ML_D03 | ML_ROBUSTEZ


def test_todas_as_tabelas_do_dw_tem_chave_primaria(dw):
    sem_pk = q(dw, """SELECT t.table_schema || '.' || t.table_name FROM information_schema.tables t
                      WHERE t.table_schema IN ('raw','stg','dw','ctl') AND t.table_type = 'BASE TABLE'   -- Fase 6: vistas não têm PK
                        AND NOT EXISTS (
                        SELECT 1 FROM information_schema.table_constraints c
                        WHERE c.table_schema = t.table_schema AND c.table_name = t.table_name
                          AND c.constraint_type = 'PRIMARY KEY')""")
    assert sem_pk == []


def test_chaves_estrangeiras(dw):
    # nomes sempre qualificados (o utilizador 'dw' tem o esquema 'dw' no search_path por omissão)
    fks = {(r[0], r[1]) for r in q(dw, """
        SELECT n1.nspname || '.' || c1.relname, n2.nspname || '.' || c2.relname
        FROM pg_constraint k
        JOIN pg_class c1 ON c1.oid = k.conrelid  JOIN pg_namespace n1 ON n1.oid = c1.relnamespace
        JOIN pg_class c2 ON c2.oid = k.confrelid JOIN pg_namespace n2 ON n2.oid = c2.relnamespace
        WHERE k.contype = 'f' AND n1.nspname IN ('raw','dw','ctl') AND k.convalidated""")}
    assert {("dw.dim_produto", "dw.dim_atributo")} <= fks
    assert len([f for f in fks if f[0] == "dw.dim_produto"]) == 1  # 3 FK (papéis) para a mesma tabela
    assert um(dw, "SELECT count(*) FROM pg_constraint WHERE conrelid = 'dw.dim_produto'::regclass AND contype = 'f'") == 3
    for tabela in ("ctl.watermark", "ctl.erro", "ctl.quarentena", "raw.produto", "raw.loja", "raw.produto_marco"):
        assert (tabela, "ctl.execucao") in fks, tabela
    assert ("ctl.quarentena", "ctl.regra_qualidade") in fks


def test_indices_das_dimensoes(dw):
    indices = {r[0] for r in q(dw, "SELECT indexname FROM pg_indexes WHERE schemaname = 'dw'")}
    for esperado in ("ix_dim_data_inicio_semana", "ix_dim_produto_categoria", "ix_dim_produto_cor",
                     "ix_dim_produto_tecido", "ix_dim_produto_lancamento"):
        assert esperado in indices


# ================================================================== dim_data
def test_dim_data_continua_e_com_o_intervalo_previsto(dw):
    n, minimo, maximo = q(dw, "SELECT count(*), min(data), max(data) FROM dw.dim_data")[0]
    assert (minimo, maximo) == (date(2015, 1, 1), date(2022, 12, 31))
    assert n == (maximo - minimo).days + 1 == 2_922


def test_dim_data_atributos_coerentes_com_o_calendario(dw):
    with dw.connect() as c:
        df = pd.read_sql(text("SELECT data, data_key, semana_iso, ano_iso, dia_semana_iso, inicio_semana, "
                              "inicio_semana_key, trimestre FROM dw.dim_data"), c)
    df["data"] = pd.to_datetime(df["data"])
    iso = df["data"].dt.isocalendar()
    assert (df["data_key"] == df["data"].dt.strftime("%Y%m%d").astype(int)).all()
    assert (df["semana_iso"] == iso["week"]).all() and (df["ano_iso"] == iso["year"]).all()
    assert (df["dia_semana_iso"] == iso["day"]).all()
    assert (pd.to_datetime(df["inicio_semana"]) == df["data"] - pd.to_timedelta(df["data"].dt.day_of_week, unit="D")).all()
    assert (df["inicio_semana_key"] == pd.to_datetime(df["inicio_semana"]).dt.strftime("%Y%m%d").astype(int)).all()
    assert (df["trimestre"] == df["data"].dt.quarter).all()


def test_feriados_e_saldos(dw):
    por_ano = dict(q(dw, "SELECT ano, count(*) FROM dw.dim_data WHERE feriado_nacional GROUP BY ano"))
    assert set(por_ano.values()) == {12}
    assert um(dw, "SELECT nome_feriado FROM dw.dim_data WHERE data = '2019-04-22'") == "Lunedì dell'Angelo"
    saldos = dict(q(dw, "SELECT data, periodo_saldos FROM dw.dim_data WHERE data IN "
                        "('2019-01-04','2019-01-10','2019-07-05','2019-07-06','2019-09-01')"))
    assert saldos == {date(2019, 1, 4): "nenhum", date(2019, 1, 10): "inverno", date(2019, 7, 5): "nenhum",
                      date(2019, 7, 6): "verao", date(2019, 9, 1): "nenhum"}


def test_periodo_extraordinario_so_no_confinamento(dw):
    assert q(dw, "SELECT min(data), max(data), count(*) FROM dw.dim_data WHERE periodo_extraordinario IS NOT NULL") == \
        [(date(2020, 3, 9), date(2020, 5, 17), 70)]


# ================================================================== dim_atributo
def test_dim_atributo_valores_e_membros(dw):
    por_tipo = dict(q(dw, "SELECT tipo, count(*) FROM dw.dim_atributo GROUP BY tipo"))
    assert por_tipo == {"categoria": 27, "cor": 10, "tecido": 59, "desconhecido": 1, "nao_aplicavel": 1}
    assert dict(q(dw, "SELECT atributo_key, tipo FROM dw.dim_atributo WHERE atributo_key < 0")) == \
        {-1: "desconhecido", -2: "nao_aplicavel"}


def test_todos_os_termos_do_google_trends_tem_correspondencia(dw):
    """Só lê o cabeçalho do CSV do Google Trends (os valores entram na Fase 4)."""
    termos = set(pd.read_csv(CFG.caminho_fonte("vis2_gtrends_data.csv"), nrows=0).columns) - {"date"}
    valores = {r[0] for r in q(dw, "SELECT termo_pesquisa FROM dw.dim_atributo WHERE atributo_key > 0")}
    assert len(termos) == 96 and termos == valores


def test_termos_ambiguos_e_campos_gt_so_preenchidos_pela_fase4(dw):
    """Fase 2: os campos do Google Trends ficam vazios. Desde a Fase 4: só os preenche a etapa google_trends,
    e só para atributos com semanas carregadas em fact_interesse_pesquisa (a etapa dimensoes não lhes toca)."""
    ambiguos = {r[0] for r in q(dw, "SELECT valor FROM dw.dim_atributo WHERE termo_ambiguo")}
    assert ambiguos == TERMOS_AMBIGUOS
    assert um(dw, """SELECT count(*) FROM dw.dim_atributo a WHERE (a.tem_serie_gt IS NOT NULL OR a.qualidade_gt IS NOT NULL)
                     AND NOT EXISTS (SELECT 1 FROM dw.fact_interesse_pesquisa f WHERE f.atributo_key = a.atributo_key)""") == 0
    antes = q(dw, "SELECT atributo_key, tem_serie_gt, qualidade_gt FROM dw.dim_atributo ORDER BY 1")
    etapa_dimensoes(DATA_REFERENCIA_PADRAO)
    assert q(dw, "SELECT atributo_key, tem_serie_gt, qualidade_gt FROM dw.dim_atributo ORDER BY 1") == antes


# ================================================================== dim_produto
def test_dim_produto_contagens_e_membros(dw):
    assert um(dw, "SELECT count(*) FROM dw.dim_produto WHERE produto_key > 0") == 5_577
    assert q(dw, "SELECT produto_key, categoria_key, cor_key, tecido_key FROM dw.dim_produto "
                 "WHERE produto_key < 0 ORDER BY 1") == [(-2, -2, -2, -2), (-1, -1, -1, -1)]


def test_atributos_ligados_ao_papel_certo(dw):
    erradas = um(dw, """SELECT count(*) FROM dw.dim_produto p
                        JOIN dw.dim_atributo ca ON ca.atributo_key = p.categoria_key
                        JOIN dw.dim_atributo co ON co.atributo_key = p.cor_key
                        JOIN dw.dim_atributo te ON te.atributo_key = p.tecido_key
                        WHERE p.atributos_conhecidos AND (ca.tipo <> 'categoria' OR co.tipo <> 'cor' OR te.tipo <> 'tecido')""")
    assert erradas == 0
    assert um(dw, "SELECT count(*) FROM dw.dim_produto WHERE atributos_conhecidos") == 5_355
    assert um(dw, "SELECT count(*) FROM dw.dim_produto WHERE produto_key > 0 AND NOT atributos_conhecidos "
                  "AND categoria_key = -1 AND cor_key = -1 AND tecido_key = -1") == 222


def test_atributos_iguais_aos_da_origem(dw, origem):
    with origem.connect() as c:
        o = pd.read_sql(text("SELECT produto_id, estacao, categoria, cor, tecido FROM origem.produto "
                             "WHERE atributos_conhecidos"), c)
    with dw.connect() as c:
        d = pd.read_sql(text("""SELECT p.produto_id, p.estacao, ca.valor categoria, co.valor cor, te.valor tecido
                                FROM dw.dim_produto p JOIN dw.dim_atributo ca ON ca.atributo_key = p.categoria_key
                                JOIN dw.dim_atributo co ON co.atributo_key = p.cor_key
                                JOIN dw.dim_atributo te ON te.atributo_key = p.tecido_key
                                WHERE p.atributos_conhecidos"""), c)
    pd.testing.assert_frame_equal(o.sort_values("produto_id").reset_index(drop=True),
                                  d.sort_values("produto_id").reset_index(drop=True))


def test_estacao_decomposta(dw):
    assert um(dw, "SELECT count(*) FROM dw.dim_produto WHERE atributos_conhecidos AND "
                  "(tipo_estacao || right(ano_estacao::text, 2)) <> estacao") == 0
    assert {r[0] for r in q(dw, "SELECT DISTINCT tipo_estacao FROM dw.dim_produto WHERE tipo_estacao IS NOT NULL")} == {"SS", "AW"}


def test_data_de_lancamento_a_data_de_referencia(dw):
    origens = dict(q(dw, "SELECT origem_data_lancamento, count(*) FROM dw.dim_produto WHERE produto_key > 0 GROUP BY 1"))
    assert origens == {"reposicao": 5_346, "primeira_compra": 231}
    assert um(dw, "SELECT max(data_lancamento_ref) FROM dw.dim_produto") < DATA_REFERENCIA_PADRAO


# ================================================================== anti-fuga de informação
def test_dim_produto_so_tem_colunas_permitidas(dw):
    """Sem preço, totais, nº de lojas ou qualquer agregado sobre o histórico (regra C1)."""
    colunas = {r[0] for r in q(dw, "SELECT column_name FROM information_schema.columns "
                                   "WHERE table_schema = 'dw' AND table_name = 'dim_produto'")}
    assert colunas == {"produto_key", "produto_id", "estacao", "tipo_estacao", "ano_estacao", "categoria_key",
                       "cor_key", "tecido_key", "atributos_conhecidos", "data_lancamento_ref",
                       "origem_data_lancamento", "atualizado_em"}


def test_dim_loja_sem_atributos_derivados(dw):
    colunas = {r[0] for r in q(dw, "SELECT column_name FROM information_schema.columns "
                                   "WHERE table_schema = 'dw' AND table_name = 'dim_loja'")}
    assert colunas == {"loja_key", "loja_id", "atualizado_em"}


def test_marcos_so_usam_eventos_anteriores_a_data_de_referencia(origem):
    ref = date(2018, 1, 1)
    marcos = extrair_marcos_produto(origem, ref)
    assert (marcos["primeira_reposicao"].dropna() + timedelta(days=7) <= pd.Timestamp(ref)).all()
    assert (marcos["primeira_compra"].dropna() < pd.Timestamp(ref)).all()
    sem_evento = (marcos["primeira_reposicao"].isna() & marcos["primeira_compra"].isna()).sum()
    assert sem_evento > 2_000  # produtos das estações seguintes ainda não existiam em 2018-01-01


def test_lancamento_calculado_nunca_e_posterior_a_referencia(origem):
    from src.etl.extratores.extract_origem import extrair_produtos
    for ref in (date(2017, 6, 1), date(2018, 1, 1), date(2019, 6, 1)):
        p = transformar_produtos(extrair_produtos(origem), extrair_marcos_produto(origem, ref))
        assert (p["data_lancamento_ref"].dropna() <= pd.Timestamp(ref)).all(), ref
        assert p.loc[p["data_lancamento_ref"].isna(), "origem_data_lancamento"].isna().all()


# ================================================================== dim_loja e dim_modelo
def test_dim_loja_igual_a_origem(dw, origem):
    assert {r[0] for r in q(dw, "SELECT loja_id FROM dw.dim_loja")} == {r[0] for r in q(origem, "SELECT loja_id FROM origem.loja")}
    assert um(dw, "SELECT count(*) FROM dw.dim_loja") == 129


def test_dim_modelo_distingue_produto_de_atributo(dw):
    por_nivel = dict(q(dw, "SELECT nivel, count(*) FROM dw.dim_modelo GROUP BY nivel"))
    assert por_nivel == {"produto": 5, "categoria": 7, "cor": 7, "tecido": 7}
    assert um(dw, "SELECT count(DISTINCT codigo) FROM dw.dim_modelo WHERE nivel = 'produto'") == 5
    assert um(dw, "SELECT count(*) FROM dw.dim_modelo WHERE nivel = 'produto' AND codigo NOT LIKE 'P\\_%'") == 0
    assert um(dw, "SELECT count(*) FROM dw.dim_modelo WHERE nivel <> 'produto' AND codigo NOT LIKE 'A\\_%'") == 0
    assert um(dw, "SELECT count(*) FROM dw.dim_modelo WHERE usa_gt <> (codigo LIKE '%GT%')") == 0


# ================================================================== controlo e quarentena
def test_execucao_das_dimensoes_registada(dw):
    linhas = q(dw, "SELECT estado, modo, data_referencia, linhas_quarentena FROM ctl.execucao "
                   "WHERE etapa = 'dimensoes' ORDER BY execucao_id")
    assert linhas and all(l[0] == "sucesso" and l[1] == "completo" for l in linhas)
    assert linhas[-1][2] == DATA_REFERENCIA_PADRAO and linhas[-1][3] == 222
    # Fase 3: os erros contados são os da etapa das dimensões (os das cargas de factos têm testes próprios)
    assert um(dw, "SELECT count(*) FROM ctl.erro r JOIN ctl.execucao e USING (execucao_id) "
                  "WHERE e.etapa = 'dimensoes'") == 0


def test_quarentena_dos_produtos_sem_atributos(dw):
    """Fase 3: a última execução deteta os 222 produtos (histórico em ctl.quarentena_detecao) e cada
    produto tem um único registo em ctl.quarentena, por mais execuções que haja (identidade estável)."""
    ultima = um(dw, "SELECT max(execucao_id) FROM ctl.execucao WHERE etapa = 'dimensoes'")
    assert q(dw, "SELECT q.regra, count(*) FROM ctl.quarentena_detecao d JOIN ctl.quarentena q USING (quarentena_id) "
                 "WHERE d.execucao_id = :e GROUP BY q.regra", e=ultima) == [("Q07", 222)]
    assert q(dw, "SELECT count(*), count(DISTINCT chave_origem) FROM ctl.quarentena WHERE regra = 'Q07'") == [(222, 222)]
    assert um(dw, "SELECT count(*) FROM ctl.quarentena WHERE regra = 'Q07' AND ultima_execucao_id = :e", e=ultima) == 222


def test_regras_de_qualidade_catalogadas(dw):
    # Q01–Q10 até à Fase 7; Q11–Q13 das reviews da Amazon (Fase 9, 12_reviews.sql)
    assert {r[0] for r in q(dw, "SELECT codigo FROM ctl.regra_qualidade")} == {f"Q{i:02d}" for i in range(1, 14)}


def test_dimensoes_nao_criam_watermarks(dw):
    """Fase 2: a etapa das dimensões não usa watermarks. Só existem os das 3 fontes internas (Fase 3), do Google Trends
    (Fase 4), da análise (Fases 5 e 6) e das reviews da Amazon (Fase 9)."""
    assert {r[0] for r in q(dw, "SELECT fonte FROM ctl.watermark")} <= {
        "origem.compra_cliente", "origem.reposicao", "origem.venda_semanal_relatorio", "gtrends.vis2_gtrends_data",
        "analise.tendencias", "analise.deteccao", "analise.sensibilidade",   # Fase 5
        "analise.previsao",                                                   # Fase 6
        "mongo.reviews_amazon"}                                               # Fase 9
    antes = q(dw, "SELECT fonte, ultima_data_negocio, data_referencia, execucao_id FROM ctl.watermark ORDER BY 1")
    etapa_dimensoes(DATA_REFERENCIA_PADRAO)
    assert q(dw, "SELECT fonte, ultima_data_negocio, data_referencia, execucao_id FROM ctl.watermark ORDER BY 1") == antes


def test_watermark_e_quarentena_seguem_a_transacao_e_nao_recuam(dw):
    with dw.connect() as c:
        tx = c.begin()
        eid = c.execute(text("INSERT INTO ctl.execucao (processo, etapa, modo) VALUES ('teste','teste','incremental') "
                             "RETURNING execucao_id")).scalar_one()
        controlo.atualizar_watermark(c, "teste", pd.Timestamp("2019-05-01").to_pydatetime(), eid)
        controlo.atualizar_watermark(c, "teste", pd.Timestamp("2019-01-01").to_pydatetime(), eid)  # não recua
        assert controlo.ler_watermark(c, "teste") == pd.Timestamp("2019-05-01").to_pydatetime()
        quarentena.enviar(c, eid, "Q08", "teste", "teste", pd.DataFrame({"id": [1, 2]}), ["id"])
        tx.rollback()
    assert um(dw, "SELECT count(*) FROM ctl.watermark WHERE fonte = 'teste'") == 0
    assert um(dw, "SELECT count(*) FROM ctl.execucao WHERE processo = 'teste'") == 0


# ================================================================== repetição controlada
def test_criar_dw_recusa_sem_recriar(dw):
    antes = um(dw, "SELECT count(*) FROM dw.dim_produto")
    with pytest.raises(EstruturaJaExiste):
        criar(CFG, recriar=False)
    assert um(dw, "SELECT count(*) FROM dw.dim_produto") == antes


def test_recarregar_dimensoes_mantem_chaves_e_contagens(dw):
    consulta = ("SELECT 'p' || produto_id, produto_key FROM dw.dim_produto UNION ALL "
                "SELECT tipo || ':' || valor, atributo_key FROM dw.dim_atributo UNION ALL "
                "SELECT 'l' || loja_id, loja_key FROM dw.dim_loja UNION ALL "
                "SELECT codigo || ':' || nivel, modelo_key FROM dw.dim_modelo")
    antes = dict(q(dw, consulta))
    n_data = um(dw, "SELECT count(*) FROM dw.dim_data")
    etapa_dimensoes(DATA_REFERENCIA_PADRAO)
    assert dict(q(dw, consulta)) == antes
    assert um(dw, "SELECT count(*) FROM dw.dim_data") == n_data
