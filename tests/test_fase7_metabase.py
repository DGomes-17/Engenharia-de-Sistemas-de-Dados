"""Fase 7 — Metabase e dashboards.

Grupos:
1. Especificação (sem bases): as consultas em database/queries/ e a disposição em src/metabase/dashboards.py são
   coerentes (todos os cartões existem, filtros ligados a variáveis, grelha sem sobreposições), não usam preços,
   lojas nem imagens, não leem tabelas operacionais ou técnicas e nunca juntam talões e relatório.
2. DW com o utilizador SÓ DE LEITURA `metabase_leitura` (depois de `criar_dw --atualizar` e
   `python -m src.bootstrap.configurar_metabase`): permissões mínimas, todas as consultas devolvem dados com as
   combinações dos filtros, e os números mostrados são iguais aos do DW (lidos com o utilizador do DW).
3. `metabase` — o serviço a correr e provisionado (`python -m src.metabase.provisionar`): os 7 dashboards existem,
   ligados ao DW com o utilizador só de leitura, e todos os cartões executam no Metabase e devolvem dados.
   Saltam (skip) se o Metabase não estiver acessível em METABASE_PORT.

ADR-0025 (E28, E29, RO7, RM7): 49 cartões (mais o aviso de execuções no 6 e a monitorização no 4). Os testes do grupo 2
precisam do script 18 aplicado ao DW (criar_dw --atualizar) e de configurar_metabase de novo (2 objetos de leitura
novos). As consultas novas e alteradas são testadas também com dados sintéticos em tests/test_operacao_monitorizacao.py.
"""
from __future__ import annotations

import itertools
import re
from datetime import date

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from src.config import carregar_config
from src.metabase import OBJETOS_LEITURA, config_metabase
from src.metabase.consultas import ler_consultas, executar
from src.metabase.dashboards import DASHBOARDS, FILTROS
from src.utils.bd import criar_engine

CFG = carregar_config()
MB = config_metabase(CFG)
CONSULTAS = ler_consultas()
MODELOS_ATRIBUTO = FILTROS["modelo"]["valores"]
MODELOS_PRODUTO = FILTROS["modelo_produto"]["valores"]
OMISSAO = {"tipo": "categoria", "atributo": None, "desde": None, "ate": None, "categoria": None,
           "modelo_produto": "P_M2_TALOES", "horizonte": 1, "modelo": "A_MOMENTUM", "periodo": "2019",
           "loja": None, "semana": date(2019, 10, 28)}                            # D-12 (dashboard 7)
MAX_LINHAS_BARRAS_HORIZONTAIS = 13


def _cartoes():
    return [(d, c) for d in DASHBOARDS for c in d["cartoes"] if "chave" in c]


# ====================================================================== 1. especificação
@pytest.mark.unitario
def test_todas_as_consultas_estao_num_dashboard_e_vice_versa():
    usadas = [c["chave"] for _, c in _cartoes()]
    # 40 + 3 da auditoria (M1) + 4 da D-12 + 2 do ADR-0025 (aviso de execuções no 6 e monitorização no 4)
    assert len(usadas) == len(set(usadas)) == len(CONSULTAS) == 49
    assert set(usadas) == set(CONSULTAS)
    assert [d["requisito"] for d in DASHBOARDS] == [f"RSD{i}" for i in range(1, 8)]


@pytest.mark.unitario
def test_perfis_cobrem_os_dashboards_sem_repetir_contas():
    """D-12: cada perfil tem uma conta própria e só requisitos que existem; cada dashboard tem pelo menos um perfil."""
    from src.metabase.dashboards import PERFIS
    requisitos = {d["requisito"] for d in DASHBOARDS}
    assert len({p["email"] for p in PERFIS}) == len({p["nome"] for p in PERFIS}) == len(PERFIS) == 7
    assert all(set(p["requisitos"]) <= requisitos and p["email"].endswith("@zaza.local") for p in PERFIS)
    assert set().union(*(set(p["requisitos"]) for p in PERFIS)) == requisitos
    planeamento = next(p for p in PERFIS if p["nome"] == "Planeamento e reposição")
    assert "RSD7" in planeamento["requisitos"]


@pytest.mark.unitario
def test_filtros_ligados_as_variaveis_e_com_valor_por_omissao():
    for d, c in _cartoes():
        q = CONSULTAS[c["chave"]]
        ligadas = {FILTROS[f].get("variavel", f) for f in c["filtros"]}
        assert set(c["filtros"]) <= set(d["filtros"]), c["chave"]
        assert ligadas == set(q.variaveis), (c["chave"], ligadas, q.variaveis)     # nenhuma variável fica solta
        for v in q.obrigatorias:                                                  # obrigatórias têm valor por omissão
            f = next(FILTROS[k] for k in d["filtros"] if FILTROS[k].get("variavel", k) == v)
            assert "omissao" in f, (c["chave"], v)
    assert FILTROS["horizonte"]["valores"] == [1, 4, 8]


@pytest.mark.unitario
def test_grelha_sem_sobreposicoes():
    for d in DASHBOARDS:
        ocupadas = set()
        for c in d["cartoes"]:
            assert 0 <= c["col"] and c["col"] + c["size_x"] <= 24, (d["nome"], c)
            celulas = {(r, k) for r in range(c["row"], c["row"] + c["size_y"]) for k in range(c["col"], c["col"] + c["size_x"])}
            assert not celulas & ocupadas, (d["nome"], c.get("chave"))
            ocupadas |= celulas


@pytest.mark.unitario
def test_consultas_so_leem_objetos_permitidos_e_fora_do_ambito():
    proibidos = ("preco", "price", "desconto", "euro", "dim_loja", "loja_key", "image", "latitude", "longitude",
                 "fact_compra", "fact_relatorio_vendas", "fact_reposicao", "ctl.", "raw.", "stg.", "ml.")
    for q in CONSULTAS.values():
        sql = q.sql.lower()
        assert not [p for p in proibidos if p in sql], (q.chave, [p for p in proibidos if p in sql])
        objetos = set(re.findall(r"\bdw\.([a-z_0-9]+)", sql))
        assert objetos <= set(OBJETOS_LEITURA), (q.chave, objetos - set(OBJETOS_LEITURA))


@pytest.mark.unitario
def test_taloes_e_relatorio_nunca_na_mesma_consulta():
    for q in CONSULTAS.values():
        assert not ("vw_taloes" in q.sql and "vw_relatorio" in q.sql), q.chave


@pytest.mark.unitario
def test_niveis_de_previsao_nunca_misturados():
    """Toda a consulta a fact_previsao filtra o nível (produto ou atributo)."""
    for q in CONSULTAS.values():
        if "fact_previsao" in q.sql:
            assert "m.nivel = 'produto'" in q.sql or "m.nivel <> 'produto'" in q.sql, q.chave
            assert not ("m.nivel = 'produto'" in q.sql and "m.nivel <> 'produto'" in q.sql), q.chave


@pytest.mark.unitario
def test_textos_explicam_fontes_validade_e_google_trends():
    textos = {d["requisito"]: " ".join(c["texto"] for c in d["cartoes"] if "texto" in c) for d in DASHBOARDS}
    assert "nunca se somam" in textos["RSD1"]
    assert "não foi demonstrada" in textos["RSD5"] and "DESCRITIVA" in textos["RSD5"]
    assert "não é validação independente" in textos["RSD4"] and "Exploratório vs DW" in textos["RSD4"]
    assert "Não é comparável" in textos["RSD3"] and "1, 4 ou 8 semanas" in textos["RSD3"]
    assert "Limitações dos dados" in textos["RSD6"] and "não há alertas atuais" in textos["RSD2"]
    assert "sem identificadores de clientes" in textos["RSD7"] and "nunca se somam" in textos["RSD7"]


def _textos():
    return {d["requisito"]: " ".join(c["texto"] for c in d["cartoes"] if "texto" in c) for d in DASHBOARDS}


def _cartao(chave, dashboards=DASHBOARDS):
    return next(c for d in dashboards for c in d["cartoes"] if c.get("chave") == chave)


@pytest.mark.unitario
def test_ranking_ordenado_pelo_alerta_tambem_na_demonstracao():
    """E28: a tabela da última semana começa pelos alertas, depois o maior |z| e depois o crescimento homólogo."""
    from src.metabase.dashboards import DASHBOARD_DEMO
    q = CONSULTAS["t_ranking"]
    assert q.titulo.endswith("(ordenados pelo alerta)")
    ordem = q.sql[q.sql.rindex("ORDER BY"):]
    assert ordem.index("t.alerta IN ('subida_anomala', 'queda_anomala')") < ordem.index("abs(t.zscore_anomalia)") \
        < ordem.index("t.crescimento_homologo") and "momentum" not in ordem
    assert _cartao("t_ranking", [DASHBOARD_DEMO])                               # a demonstração usa a mesma consulta


@pytest.mark.unitario
def test_tendencias_avisam_o_fim_da_serie():
    """E28: sem lançamentos depois de 12/2019, a intensidade desce e o momentum pode ficar inflacionado."""
    from src.metabase.dashboards import TEXTO_TENDENCIAS
    assert "Fim da série" in TEXTO_TENDENCIAS and "inflacionado" in TEXTO_TENDENCIAS
    assert "pares ativos" in TEXTO_TENDENCIAS and "crescimento homólogo" in TEXTO_TENDENCIAS


@pytest.mark.unitario
def test_cada_dashboard_diz_pergunta_acao_e_limite():
    """E29: um bloco «Como usar» por dashboard, com a ação escrita como «rever» (o sistema não decide sozinho)."""
    for requisito, texto in _textos().items():
        assert "**Como usar**" in texto and "*Pergunta:*" in texto and "*Limite:*" in texto, requisito
        assert "*Ação:* rever" in texto, requisito


@pytest.mark.unitario
def test_blocos_como_usar_com_numeros_ja_publicados():
    """E29: só números que o relatório já publica (cap. 1, cenários S1 a S5; cap. 6 e cap. 7)."""
    textos = _textos()
    for requisito, numeros in {"RSD1": ("3,7", "4,0", "1,2 vezes (2 de 13)"),
                               "RSD2": ("dois em cada três", "673 unidades", "contra 272"),
                               "RSD3": ("dashboard 4", "12,1%"),
                               "RSD4": ("12,1%", "[6,5; 17,1]", "−7,7%"),
                               "RSD5": ("8 dos 9 casos", "em 7"),
                               "RSD6": ("14 631", "13 regras", "python -m src.agendamento --verificar"),
                               "RSD7": ("33,1%", "unidades enviadas", "sem lançamentos")}.items():
        assert all(n in textos[requisito] for n in numeros), (requisito, [n for n in numeros if n not in textos[requisito]])


@pytest.mark.unitario
def test_lista_de_alertas_diz_se_ficou_no_top10_real():
    """E29: a mesma regra da precisão dos alertas (percentil 90 do valor real em cada corte, só com valor real)."""
    lista, acerto = CONSULTAS["p_lista"].sql, CONSULTAS["p_acerto_alertas"].sql
    assert '"Ficou no top-10% real?"' in lista and "'por observar'" in lista
    regra = "percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_real)"
    assert regra in lista and regra in acerto and "f.valor_real IS NOT NULL" in lista


@pytest.mark.unitario
def test_defeitos_visuais_corrigidos():
    """E29 (c) e (d): escala log real, títulos curtos com %, contagem visível, variação em % e por |variação|."""
    grafico = _cartao("q_quarentena_grafico")["vis"]
    assert grafico["display"] == "bar" and grafico["visualization_settings"]["graph.y_axis.scale"] == "log"
    assert "Q11 domina" in CONSULTAS["q_quarentena_grafico"].descricao
    assert CONSULTAS["q_produtos"].sql.startswith('SELECT count(*) AS "Produtos"')
    for chave in ("p_sinalizados", "p_acerto_alertas", "p_cobertura"):
        vis = _cartao(chave)["vis"]["visualization_settings"]
        assert len(CONSULTAS[chave].titulo) <= 22, chave
        assert [c.get("suffix") for c in vis["column_settings"].values()] == ["%"], chave
    ganho = _cartao("a_ganho_grafico")["vis"]["visualization_settings"]
    assert ganho["graph.dimensions"][1] == "Conclusão" and '"Conclusão"' in CONSULTAS["a_ganho_grafico"].sql
    variacao = CONSULTAS["l_variacao"].sql
    assert '"Variação (%)"' in variacao and "ORDER BY abs(" in variacao
    assert '"% dos produtos vendidos em alerta"' in CONSULTAS["l_alertas"].sql
    assert "semana" in _cartao("l_tabela")["filtros"]
    from src.metabase.dashboards import TEXTO_LOJAS
    assert "unidades enviadas" in TEXTO_LOJAS


@pytest.mark.unitario
def test_cartoes_de_operacao_e_monitorizacao():
    """ADR-0025: o aviso de execuções a rever no dashboard 6 (RO7) e a monitorização retrospetiva no 4 (RM7)."""
    onde = {c["chave"]: d["requisito"] for d, c in _cartoes()}
    assert onde["q_execucoes_a_rever"] == "RSD6" and onde["a_monitorizacao"] == "RSD4"
    assert "vw_execucoes_falhadas" in CONSULTAS["q_execucoes_a_rever"].sql
    assert "vw_monitorizacao_modelos" in CONSULTAS["a_monitorizacao"].sql
    assert {"vw_execucoes_falhadas", "vw_monitorizacao_modelos"} <= set(OBJETOS_LEITURA)
    assert "deriva" in CONSULTAS["a_monitorizacao"].descricao and "2 h" in CONSULTAS["q_execucoes_a_rever"].descricao


# ====================================================================== 2. DW com o utilizador só de leitura
@pytest.fixture(scope="module")
def leitura():
    engine = criar_engine(MB.leitura)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def dw():
    engine = criar_engine(CFG.dw)
    yield engine
    engine.dispose()


def um(engine, sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar_one()


def correr(engine, chave, **valores):
    with engine.connect() as c:
        return executar(c, CONSULTAS[chave], {**OMISSAO, **valores})


@pytest.mark.integracao
def test_papel_so_de_leitura(dw):
    linha = dict(zip(["super", "createdb", "createrole", "login", "bypassrls"], [*map(bool, (
        um(dw, f"SELECT rol{c} FROM pg_roles WHERE rolname = :r", r=MB.leitura.utilizador)
        for c in ("super", "createdb", "createrole", "canlogin", "bypassrls")))]))
    assert linha == {"super": False, "createdb": False, "createrole": False, "login": True, "bypassrls": False}
    cfg = um(dw, "SELECT array_to_string(rolconfig, ',') FROM pg_roles WHERE rolname = :r", r=MB.leitura.utilizador)
    assert "default_transaction_read_only=on" in cfg
    # SELECT só nos objetos previstos do esquema dw; nada nos outros esquemas
    permitidos = {r[0] for r in dw.connect().execute(text(
        """SELECT n.nspname || '.' || c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
           WHERE n.nspname IN ('dw', 'raw', 'stg', 'ml', 'ctl', 'public') AND c.relkind IN ('r', 'v', 'm', 'p')
             AND has_table_privilege(:r, c.oid, 'SELECT')"""), {"r": MB.leitura.utilizador})}
    assert permitidos == {f"dw.{o}" for o in OBJETOS_LEITURA}
    for privilegio in ("INSERT", "UPDATE", "DELETE", "TRUNCATE"):
        assert um(dw, f"""SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                          WHERE n.nspname IN ('dw', 'raw', 'stg', 'ml', 'ctl') AND c.relkind IN ('r', 'p')
                            AND has_table_privilege(:r, c.oid, '{privilegio}')""", r=MB.leitura.utilizador) == 0
    assert um(dw, "SELECT has_database_privilege(:r, :b, 'CONNECT')", r=MB.leitura.utilizador, b=MB.app_db) is False
    assert um(dw, "SELECT has_schema_privilege(:r, 'dw', 'CREATE')", r=MB.leitura.utilizador) is False


@pytest.mark.integracao
@pytest.mark.parametrize("sql", [
    "SELECT count(*) FROM dw.fact_compra", "SELECT count(*) FROM dw.fact_relatorio_vendas",
    "SELECT count(*) FROM dw.dim_loja", "SELECT count(*) FROM ctl.quarentena", "SELECT count(*) FROM ctl.execucao",
    "SELECT count(*) FROM raw.compra_cliente", "SELECT count(*) FROM ml.painel_par_semana",
    "INSERT INTO dw.dim_modelo (codigo, nivel, nome, familia, alvo, variaveis, usa_gt, usa_taloes) "
    "VALUES ('x', 'produto', 'x', 'ingenuo', 'x', 'x', false, false)",
    "UPDATE dw.fact_previsao SET valor_previsto = 0", "DELETE FROM dw.fact_tendencia_atributo",
    "CREATE TABLE dw.teste_metabase (i int)", "CREATE TABLE public.teste_metabase (i int)",
    "CREATE VIEW dw.teste_metabase AS SELECT 1",
])
def test_utilizador_do_metabase_nao_le_tecnico_nem_escreve(leitura, sql):
    with leitura.connect() as c:
        with pytest.raises(DBAPIError, match="permission denied|read-only transaction"):
            c.execute(text(sql))
        c.rollback()
        c.execute(text("SET TRANSACTION READ WRITE"))               # mesmo forçando escrita: privilégio negado
        if not sql.startswith("SELECT"):
            with pytest.raises(DBAPIError, match="permission denied"):
                c.execute(text(sql))
        c.rollback()


@pytest.mark.integracao
def test_todas_as_consultas_devolvem_dados_com_os_filtros(leitura):
    """Cada consulta com as combinações relevantes dos filtros (tipo, horizonte, período, modelos)."""
    atributos = {"categoria": "categoria · long dress", "cor": "cor · blue", "tecido": "tecido · cotton"}
    vazias = []
    for q in CONSULTAS.values():
        grelha = {"tipo": ["categoria", "cor", "tecido"] if "tipo" in q.variaveis else ["categoria"],
                  "horizonte": [1, 4, 8] if "horizonte" in q.variaveis else [1],
                  "periodo": ["2019", "2019-12-23_a_2020-02"] if "periodo" in q.variaveis else ["2019"],
                  "modelo": MODELOS_ATRIBUTO if "modelo" in q.variaveis else ["A_MOMENTUM"],
                  "modelo_produto": MODELOS_PRODUTO if "modelo_produto" in q.variaveis else ["P_M2_TALOES"]}
        for tipo, h, periodo, modelo, mp in itertools.product(*grelha.values()):
            valores = dict(tipo=tipo, horizonte=h, periodo=periodo, modelo=modelo, modelo_produto=mp)
            if q.ficheiro.startswith(("03", "05")):
                valores["atributo"] = atributos[tipo]
            _, linhas = correr(leitura, q.chave, **valores)
            if not linhas:
                vazias.append((q.chave, valores))
    assert vazias == []


@pytest.mark.integracao
def test_filtros_opcionais_restringem(leitura):
    _, todas = correr(leitura, "t_intensidade")
    _, uma = correr(leitura, "t_intensidade", atributo="categoria · long dress", desde=date(2019, 1, 1))
    assert {r[1] for r in uma} == {"categoria · long dress"} and min(r[0] for r in uma) >= date(2019, 1, 1)
    assert len({r[1] for r in todas}) == 6                                       # os 6 atributos com mais unidades
    _, cat = correr(leitura, "p_lista", categoria="long dress")
    assert cat and {r[1] for r in cat} == {"long dress"}


# ------------------------------------------------------------------ consistência com o DW
@pytest.mark.integracao
def test_barras_horizontais_so_com_listas_curtas(leitura):
    """No Metabase 0.58, as barras horizontais (display "row") juntam em «Outros» as linhas que não cabem na altura do
    cartão, mesmo com `graph.max_categories_enabled` desligado; com uma série por horizonte, a barra «Outros» soma
    valores de modelos diferentes. Por isso, só listas curtas (no máximo as 13 regras de qualidade) usam barras
    horizontais; as listas longas usam barras verticais."""
    longas = []
    for d, c in _cartoes():
        if c["vis"].get("display") != "row":
            continue
        _, linhas = correr(leitura, c["chave"])
        categorias = {linha[0] for linha in linhas}
        if len(categorias) > MAX_LINHAS_BARRAS_HORIZONTAIS:
            longas.append((d["nome"][:1], c["chave"], len(categorias)))
    assert longas == []


@pytest.mark.integracao
def test_tendencias_iguais_ao_dw(leitura, dw):
    total = {"subida_anomala": 0, "queda_anomala": 0}
    for tipo in ("categoria", "cor", "tecido"):
        total["subida_anomala"] += correr(leitura, "t_alertas_subida", tipo=tipo)[1][0][0]
        total["queda_anomala"] += correr(leitura, "t_alertas_queda", tipo=tipo)[1][0][0]
        _, ranking = correr(leitura, "t_ranking", tipo=tipo)
        assert len(ranking) == um(dw, """SELECT count(*) FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key)
                                         WHERE a.tipo = :t AND t.cobertura_suficiente AND t.data_key =
                                           (SELECT max(data_key) FROM dw.fact_tendencia_atributo)""", t=tipo)
    for alerta, n in total.items():
        assert n == um(dw, "SELECT count(*) FROM dw.fact_tendencia_atributo WHERE alerta = :a", a=alerta)
    assert correr(leitura, "t_ultima_semana")[1][0][0] == date(2020, 2, 17)


@pytest.mark.integracao
def test_detecao_igual_ao_dw(leitura, dw):
    for mp in MODELOS_PRODUTO:
        assert correr(leitura, "p_produtos", modelo_produto=mp)[1][0][0] == 1_887
        assert correr(leitura, "p_alertas", modelo_produto=mp)[1][0][0] == um(dw, """
            SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
            WHERE m.codigo = :m AND m.nivel = 'produto' AND f.classe_alerta = 'aceleracao_forte'""", m=mp)
        _, met = correr(leitura, "p_metricas", modelo_produto=mp)
        wape, sp, top = um(dw, """SELECT array[avg(wape), avg(spearman), avg(prec_top10)] FROM ml.avaliacao_deteccao
                                  WHERE variante = 'oficial' AND modelo_codigo = :m""", m=mp)
        assert [float(x) for x in met[0][:3]] == pytest.approx([wape, sp, top], abs=5e-4)
    _, lista = correr(leitura, "p_lista")
    assert len(lista) == correr(leitura, "p_alertas")[1][0][0]


@pytest.mark.integracao
def test_precisao_dos_alertas_distinta_da_precisao_de_ordenacao(leitura, dw):
    """Auditoria da Fase 8 (M1): as duas métricas aparecem separadas e cada uma é igual à sua definição."""
    colunas, cortes = correr(leitura, "p_por_corte")
    i = colunas.index("Precisão top-10% de ordenação (%)")
    fase5 = [float(r[0]) for r in dw.connect().execute(text(
        "SELECT prec_top10 FROM ml.avaliacao_deteccao WHERE variante = 'oficial' AND modelo_codigo = 'P_M2_TALOES' ORDER BY data_corte"))]
    assert [float(r[i]) for r in cortes] == pytest.approx([100 * x for x in fase5], abs=0.051)   # média 50,6
    # os valores de referência saem do cálculo em Python da D-03 (ml.antecedencia_deteccao) e do facto, não de
    # números fixos: mudam com a reexecução (H-02: 33,1 %, 388 de 1 887 e 128 de 190 a 2026-12-10)
    with dw.connect() as c:
        ant = c.execute(text("SELECT precisao_alertas, n_verdadeiros, n_top10 FROM ml.antecedencia_deteccao "
                             "WHERE modelo_codigo = 'P_M2_TALOES'")).one()
        alertas, total = c.execute(text("""
            SELECT count(*) FILTER (WHERE f.classe_alerta = 'aceleracao_forte'), count(*)
            FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
            WHERE m.codigo = 'P_M2_TALOES' AND m.nivel = 'produto'""")).one()
    acerto = float(correr(leitura, "p_acerto_alertas")[1][0][0])
    assert acerto == pytest.approx(100 * ant.precisao_alertas, abs=0.05)
    assert abs(acerto - 100 * sum(fase5) / len(fase5)) > 1                     # as duas precisões não se confundem
    assert float(correr(leitura, "p_sinalizados")[1][0][0]) == pytest.approx(100 * alertas / total, abs=0.05)
    assert float(correr(leitura, "p_cobertura")[1][0][0]) == pytest.approx(100 * ant.n_verdadeiros / ant.n_top10,
                                                                           abs=0.05)
    j = colunas.index("% sinalizados")
    assert all(float(r[j]) > 10 for r in cortes)                                  # o limiar do treino marca > 10%


def _pt(x: float, casas: int) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


@pytest.mark.integracao
def test_textos_dos_dashboards_citam_os_numeros_do_dw(dw):
    """Os textos fixos dos dashboards 2 e 4 citam números da análise; depois de uma reexecução têm de mudar com ela
    (P-05: na v0.9 ficaram 37,5 % e 0,412 quando o DW já dizia 33,1 % e 0,426)."""
    from src.metabase.dashboards import TEXTO_DETECAO, TEXTO_EXPLORATORIO
    with dw.connect() as c:
        precisao = c.execute(text("SELECT precisao_alertas FROM ml.antecedencia_deteccao "
                                  "WHERE modelo_codigo = 'P_M2_TALOES'")).scalar_one()
        medias = {m: (w, s, t) for m, w, s, t in c.execute(text(
            """SELECT modelo_codigo, avg(wape), avg(spearman), avg(prec_top10) FROM ml.avaliacao_deteccao
               WHERE variante = 'oficial' AND modelo_codigo IN ('P_M0', 'P_M2_TALOES') GROUP BY 1"""))}
        pct = [float(r[0]) for r in c.execute(text(
            """SELECT 100.0 * count(*) FILTER (WHERE f.classe_alerta = 'aceleracao_forte') / count(*)
               FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
               WHERE m.codigo = 'P_M2_TALOES' AND m.nivel = 'produto' GROUP BY f.data_corte_treino_key"""))]
    assert f"({_pt(100 * precisao, 1)}% no M2)" in TEXTO_DETECAO
    assert f"({_pt(medias['P_M2_TALOES'][2], 3)} no M2)" in TEXTO_DETECAO
    assert f"sinaliza {_pt(min(pct), 1).removesuffix(',0')}% a {_pt(max(pct), 1).removesuffix(',0')}%" in TEXTO_DETECAO
    for k, nome in enumerate(("Deteção M0 → M2 (WAPE)", "Spearman M0 → M2", "Top-10% M0 → M2")):
        linha = next(x for x in TEXTO_EXPLORATORIO.splitlines() if x.startswith(f"| {nome} |"))
        assert linha.endswith(f"| {_pt(medias['P_M0'][k], 3)} → **{_pt(medias['P_M2_TALOES'][k], 3)}** |"), linha


@pytest.mark.integracao
def test_previsoes_por_atributo_iguais_ao_dw(leitura, dw):
    _, serie = correr(leitura, "v_serie", atributo="categoria · long dress", horizonte=4, modelo="A_MOMENTUM")
    observado = dict(dw.connect().execute(text(
        """SELECT d.data, round(t.intensidade::numeric, 3) FROM dw.fact_tendencia_atributo t
           JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
           WHERE a.tipo = 'categoria' AND a.valor = 'long dress'""")).all())
    assert len(serie) > 40 and all(r[1] == observado[r[0]] for r in serie)       # observado = intensidade do DW
    b0 = correr(leitura, "v_erro_modelo", atributo="categoria · long dress", horizonte=4, modelo="A_B0_PURO")[1][0][0]
    assert b0 == correr(leitura, "v_erro_b0", atributo="categoria · long dress", horizonte=4, modelo="A_B0_PURO")[1][0][0]


@pytest.mark.integracao
def test_avaliacao_igual_a_comparacao_da_fase6(leitura, dw):
    for tipo, periodo in itertools.product(("categoria", "cor", "tecido"), ("2019", "2019-12-23_a_2020-02")):
        colunas, linhas = correr(leitura, "a_tabela", tipo=tipo, periodo=periodo, horizonte=None)   # sem filtro de h
        assert len(linhas) == 21                                                  # 7 modelos x 3 horizontes
        i = colunas.index("Ganho")
        esperado = sorted(round(float(r[0]), 3) for r in dw.connect().execute(text(
            "SELECT ganho_vs_b0_puro FROM ml.comparacao_atributo WHERE tipo = :t AND periodo = :p"), {"t": tipo, "p": periodo}))
        assert sorted(float(r[i]) for r in linhas) == esperado
    _, resumo = correr(leitura, "a_resumo_validade")
    assert {r[0].split(" — ")[0] for r in resumo} == {"Origens de 2019", "Origens 2019-12-23 a 2020-02"}
    assert sum(r[1] for r in resumo) == 108                                       # 3 tipos x 3 h x 6 modelos x 2 períodos


@pytest.mark.integracao
def test_taloes_e_relatorio_separados_e_iguais_aos_factos(leitura, dw):
    for tipo, coluna in (("categoria", "categoria_key"), ("cor", "cor_key"), ("tecido", "tecido_key")):
        taloes = um(dw, f"""SELECT sum(c.unidades_fidelizadas) FROM dw.fact_compra c JOIN dw.dim_produto p USING (produto_key)
                            WHERE NOT c.cliente_anomalo AND NOT c.fora_periodo AND p.{coluna} > 0""")
        assert um(leitura, "SELECT sum(unidades_fidelizadas) FROM dw.vw_taloes_semanais_atributo WHERE tipo = :t", t=tipo) == taloes
        relatorio = um(dw, f"""SELECT sum(r.unidades_reportadas_validas) FROM dw.fact_relatorio_vendas r
                               JOIN dw.dim_produto p USING (produto_key) WHERE p.{coluna} > 0""")
        assert um(leitura, "SELECT sum(unidades_reportadas_validas) FROM dw.vw_relatorio_semanal_atributo WHERE tipo = :t",
                  t=tipo) == relatorio
    _, t = correr(leitura, "g_taloes", atributo="cor · blue")
    assert sum(r[1] for r in t) == um(dw, """SELECT sum(c.unidades_fidelizadas) FROM dw.fact_compra c
        JOIN dw.dim_produto p USING (produto_key) JOIN dw.dim_atributo a ON a.atributo_key = p.cor_key
        WHERE a.valor = 'blue' AND NOT c.cliente_anomalo AND NOT c.fora_periodo""")
    _, r = correr(leitura, "g_relatorio", atributo="cor · blue")
    assert sum(x[1] for x in r) == um(dw, """SELECT sum(f.unidades_reportadas_validas) FROM dw.fact_relatorio_vendas f
        JOIN dw.dim_produto p USING (produto_key) JOIN dw.dim_atributo a ON a.atributo_key = p.cor_key WHERE a.valor = 'blue'""")


@pytest.mark.integracao
def test_vista_loja_semana_reconcilia_com_os_factos(leitura, dw):
    """D-12: uma linha por loja e semana, as mesmas somas dos factos, nenhuma coluna de cliente; os produtos em
    alerta são produtos com atividade na loja (vendidos ou repostos)."""
    colunas = {r[0] for r in dw.connect().execute(text(
        "SELECT column_name FROM information_schema.columns WHERE table_schema = 'dw' AND table_name = 'vw_loja_semana'"))}
    assert "loja_id" in colunas and not [c for c in colunas if "cliente" in c or c.endswith("_key")]
    with leitura.connect() as c:
        linhas, chaves, vendidas, repostas, incoerentes = c.execute(text("""
            SELECT count(*), count(DISTINCT (loja_id, semana)), sum(unidades_vendidas), sum(unidades_repostas),
                   count(*) FILTER (WHERE produtos_em_alerta > produtos_vendidos + produtos_repostos)
            FROM dw.vw_loja_semana""")).one()
    assert linhas == chaves and incoerentes == 0
    assert vendidas == um(dw, """SELECT sum(unidades_fidelizadas) FROM dw.fact_compra
                                 WHERE NOT cliente_anomalo AND NOT fora_periodo AND loja_key > 0""")
    assert repostas == um(dw, "SELECT sum(unidades_repostas) FROM dw.fact_reposicao WHERE NOT fora_periodo AND loja_key > 0")
    _, alertas = correr(leitura, "l_alertas")
    assert alertas and alertas[0][1] > 0                      # na semana por omissão há lojas com produtos em alerta


@pytest.mark.integracao
def test_qualidade_igual_ao_controlo(leitura, dw):
    assert correr(leitura, "q_por_resolver")[1][0][0] == um(dw, "SELECT count(*) FROM ctl.quarentena")
    assert correr(leitura, "q_referencia")[1][0][0] == date(2020, 2, 24)
    _, cargas = correr(leitura, "q_cargas")
    assert len(cargas) == um(dw, "SELECT count(DISTINCT (processo, etapa)) FROM ctl.execucao")
    _, wm = correr(leitura, "q_watermark")
    assert len(wm) == um(dw, "SELECT count(*) FROM ctl.watermark")
    assert max(r[2] for r in wm) == date(2020, 2, 24)                           # nada além da referência


@pytest.mark.integracao
def test_lista_de_alertas_marca_o_top10_como_a_precisao(leitura, dw):
    """E29: os «Sim» da lista de alertas do M2 são os verdadeiros positivos da precisão dos alertas (128 de 387)."""
    colunas, lista = correr(leitura, "p_lista")
    i = colunas.index("Ficou no top-10% real?")
    with dw.connect() as c:
        ant = c.execute(text("SELECT n_verdadeiros, precisao_alertas FROM ml.antecedencia_deteccao "
                             "WHERE modelo_codigo = 'P_M2_TALOES'")).one()
    sim = sum(r[i] == "Sim" for r in lista)
    assert sim == ant.n_verdadeiros
    assert sim / sum(r[i] in ("Sim", "Não") for r in lista) == pytest.approx(ant.precisao_alertas, abs=5e-4)


@pytest.mark.integracao
def test_ranking_comeca_pelo_alerta_ou_pelo_maior_z(leitura):
    """E28: a 1.ª linha tem alerta ou, se nenhum atributo tiver alerta, o maior |z|."""
    for tipo in ("categoria", "cor", "tecido"):
        colunas, linhas = correr(leitura, "t_ranking", tipo=tipo)
        a, z = colunas.index("Alerta"), colunas.index("Z-score")
        alertas = [r for r in linhas if r[a] in ("Subida anómala", "Queda anómala")]
        if alertas:
            assert linhas[0][a] in ("Subida anómala", "Queda anómala"), tipo
        else:
            assert abs(linhas[0][z]) == max(abs(r[z]) for r in linhas if r[z] is not None), tipo


@pytest.mark.integracao
def test_texto_da_detecao_cita_as_vendas_dos_alertas(dw):
    """E29: o bloco «Como usar» do dashboard 2 cita as vendas médias com e sem alerta (cap. 7: 673 contra 272)."""
    from src.metabase.dashboards import TEXTO_DETECAO
    com, sem = dw.connect().execute(text("""
        SELECT round(avg(f.valor_real) FILTER (WHERE f.classe_alerta = 'aceleracao_forte')),
               round(avg(f.valor_real) FILTER (WHERE f.classe_alerta <> 'aceleracao_forte'))
        FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
        WHERE m.codigo = 'P_M2_TALOES' AND m.nivel = 'produto' AND f.valor_real IS NOT NULL""")).one()
    assert f"{int(com)} unidades" in TEXTO_DETECAO and f"contra {int(sem)}" in TEXTO_DETECAO


@pytest.mark.integracao
def test_aviso_de_execucoes_e_monitorizacao_iguais_as_vistas(leitura, dw):
    """ADR-0025: o aviso conta as linhas por resolver da vista; a monitorização tem 6 modelos x 3 horizontes por tipo."""
    colunas, aviso = correr(leitura, "q_execucoes_a_rever")
    assert len(aviso) == 1
    assert aviso[0][colunas.index("Execuções a rever")] == um(
        dw, "SELECT count(*) FROM dw.vw_execucoes_falhadas WHERE por_resolver")
    for tipo in ("categoria", "cor", "tecido"):
        _, linhas = correr(leitura, "a_monitorizacao", tipo=tipo, horizonte=None)
        assert len(linhas) == 18, tipo


@pytest.mark.integracao
def test_vendidos_em_alerta_nunca_passam_dos_vendidos_nem_dos_em_alerta(leitura):
    """E29 (dashboard 7): a coluna nova da vista loja × semana é um subconjunto das duas contagens."""
    with leitura.connect() as c:
        incoerentes = c.execute(text("""
            SELECT count(*) FROM dw.vw_loja_semana
            WHERE produtos_vendidos_em_alerta > least(produtos_vendidos, produtos_em_alerta)""")).scalar_one()
    assert incoerentes == 0


# ====================================================================== 3. Metabase a correr
@pytest.fixture(scope="module")
def api():
    from src.metabase.provisionar import Api, ErroMetabase, autenticar
    a = Api(MB.url)
    try:
        assert a.pedido("GET", "/api/health", timeout=5).get("status") == "ok"
        autenticar(a, MB)
    except (OSError, ErroMetabase, AssertionError, ValueError) as erro:
        pytest.skip(f"Metabase não acessível em {MB.url} ({type(erro).__name__}); corra o provisionamento primeiro")
    return a


@pytest.mark.metabase
def test_metabase_ligado_ao_dw_so_de_leitura(api):
    from src.metabase.dashboards import BASE_METABASE
    bases = api.get("/api/database")
    bases = bases.get("data", bases) if isinstance(bases, dict) else bases
    base = next(b for b in bases if b["name"] == BASE_METABASE)
    detalhes = api.get(f"/api/database/{base['id']}")["details"]
    assert detalhes["user"] == MB.leitura.utilizador and detalhes["dbname"] == MB.dw.nome
    assert detalhes.get("schema-filters-patterns") == "dw"
    assert not any(b.get("is_sample") for b in bases)
    # auditoria da Fase 8: sem partilha pública; os grupos que não são de administradores não escrevem SQL
    assert api.get("/api/session/properties")["enable-public-sharing"] is False
    admin = next(g["id"] for g in api.get("/api/permissions/group") if g.get("magic_group_type") == "admin")
    for gid, bases in api.get("/api/permissions/graph")["groups"].items():
        if int(gid) != admin:
            assert all(p.get("create-queries", "no") == "no" and "download" not in p for p in bases.values()), gid
    for gid, cols in api.get("/api/collection/graph")["groups"].items():
        if int(gid) != admin:
            assert set(cols.values()) <= {"read", "none"}, gid
    # mesmo uma pergunta SQL escrita à mão no Metabase não consegue alterar o DW
    r = api.post("/api/dataset", {"database": base["id"], "type": "native",
                                  "native": {"query": "DELETE FROM dw.fact_previsao"}})
    assert r.get("status") == "failed" and re.search("permission denied|read-only", str(r.get("error")))


@pytest.mark.metabase
def test_sete_dashboards_criados_e_todos_os_cartoes_com_dados(api):
    from src.metabase.provisionar import verificar
    resultados = verificar(api)
    dashboards = {r[0] for r in resultados}
    assert dashboards == {d["nome"] for d in DASHBOARDS}
    assert len(resultados) == len(_cartoes()) == 49                              # ADR-0025: 47 + 2
    falhas = [r for r in resultados if r[3] != "completed" or not r[2]]
    assert falhas == []


@pytest.mark.metabase
def test_cada_perfil_ve_so_os_seus_dashboards(api):
    """D-12: cada utilizador de demonstração entra, vê só os dashboards do seu perfil (matriz perfil × RSD, secção 4.7) e corre os
    cartões deles; um dashboard de fora do perfil é recusado."""
    from src.metabase.dashboards import PERFIS
    from src.metabase.provisionar import Api, ErroMetabase
    ids = {i["name"]: i["id"] for i in _lista(api.get("/api/search?models=dashboard"))}
    nomes = {d["requisito"]: d["nome"] for d in DASHBOARDS}
    for p in PERFIS:
        u = Api(MB.url)
        u.sessao = u.post("/api/session", {"username": p["email"], "password": MB.demo_password})["id"]
        vistos = {i["name"] for i in _lista(u.get("/api/search?models=dashboard"))}
        assert vistos == {nomes[k] for k in p["requisitos"]}, p["nome"]
        d = u.get(f"/api/dashboard/{ids[nomes[p['requisitos'][0]]]}")
        dc = next(x for x in d.get("dashcards", []) if x.get("card_id"))           # filtros: os valores por omissão
        r = u.post(f"/api/dashboard/{d['id']}/dashcard/{dc['id']}/card/{dc['card_id']}/query", {"parameters": []})
        assert r.get("status") == "completed", (p["nome"], r.get("error"))
        for k in sorted(set(nomes) - set(p["requisitos"]))[:1]:
            with pytest.raises(ErroMetabase, match="403"):
                u.get(f"/api/dashboard/{ids[nomes[k]]}")


def _lista(r):
    return r.get("data", r) if isinstance(r, dict) else r
