"""P-20 (E27): funções puras do script de desempenho e tamanhos, com dados SINTÉTICOS e sem bases.

O script está em docs/auditoria/desempenho-2026-12-15/p20_desempenho.py (o registo põe lá o script e as evidências) e
carrega-se pelo caminho. Verifica a separação das 47 consultas registadas e das 2 do acréscimo, os valores por omissão
dos filtros (regra de provisionar._etiquetas), as estatísticas e as classes de Nielsen, a escolha dos planos, a leitura
dos planos em texto e o tempo exclusivo (com CTE, InitPlan, SubPlan e Gather), as condições mecânicas de CTE Scan e de
H2, a validação cruzada das linhas, o resíduo dos tamanhos, os fatores, a formatação e o texto fixado em
docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md (ponto 11).
"""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from datetime import date

import pytest

from src.config import RAIZ_PROJETO
from src.metabase.consultas import Consulta, ler_consultas
from src.metabase.dashboards import DASHBOARDS, FILTROS

pytestmark = pytest.mark.unitario

_CAMINHO = RAIZ_PROJETO / "docs" / "auditoria" / "desempenho-2026-12-15" / "p20_desempenho.py"
_spec = importlib.util.spec_from_file_location("p20_desempenho", _CAMINHO)
p20 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = p20          # os dataclass do script precisam do módulo registado
_spec.loader.exec_module(p20)

# Plano sintético: CTE materializada, lida por dois CTE Scan; Gather com 2 workers; InitPlan; SubPlan nunca executado.
PLANO = """Sort  (cost=1.00..2.00 rows=10 width=8) (actual time=100.000..100.500 rows=10 loops=1)
  Sort Key: s.semana
  Sort Method: quicksort  Memory: 25kB
  Buffers: shared hit=10
  CTE taloes
    ->  HashAggregate  (cost=1.00..2.00 rows=10 width=8) (actual time=60.000..70.000 rows=10 loops=1)
          Group Key: c.loja_key
          ->  Gather  (cost=1.00..2.00 rows=10 width=8) (actual time=1.000..50.000 rows=1000 loops=1)
                Workers Planned: 2
                Workers Launched: 2
                ->  Parallel Seq Scan on fact_compra c  (cost=0.00..1.00 rows=10 width=8) (actual time=0.100..40.000 rows=333 loops=3)
                      Filter: (NOT cliente_anomalo)
  InitPlan 1 (returns $1)
    ->  Result  (cost=0.00..0.01 rows=1 width=4) (actual time=0.010..0.020 rows=1 loops=1)
  ->  Hash Join  (cost=1.00..2.00 rows=10 width=8) (actual time=75.000..99.000 rows=10 loops=1)
        Hash Cond: (t.loja_key = t2.loja_key)
        ->  CTE Scan on taloes t  (cost=0.00..0.20 rows=10 width=8) (actual time=60.100..72.000 rows=10 loops=1)
        ->  Hash  (cost=1.00..1.00 rows=10 width=8) (actual time=2.000..2.000 rows=10 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 9kB
              ->  CTE Scan on taloes t2  (cost=0.00..0.20 rows=10 width=8) (actual time=0.010..1.500 rows=10 loops=1)
                    Filter: (SubPlan 2)
                    SubPlan 2
                      ->  Index Scan using ix_x on dim_loja l  (cost=0.10..0.20 rows=1 width=4) (never executed)
Planning:
  Buffers: shared hit=5
Planning Time: 0.500 ms
JIT:
  Functions: 10
  Options: Inlining false, Optimization false, Expressions true, Deforming true
  Timing: Generation 1.000 ms (Deform 0.200 ms), Inlining 0.000 ms, Optimization 0.500 ms, Emission 5.000 ms, Total 6.500 ms
Execution Time: 107.000 ms""".splitlines()

SEMANAL_INDICE = """Sort  (cost=1.00..2.00 rows=10 width=8) (actual time=50.000..55.000 rows=49475 loops=1)
  Sort Key: linha_id
  ->  Index Scan using ix_compra_data_hora on compra_cliente  (cost=0.43..1.00 rows=10 width=8) (actual time=0.020..30.000 rows=49475 loops=1)
        Index Cond: ((data_hora < '2019-12-02'::date) AND (data_hora > '2019-11-24 21:00:00'::timestamp without time zone))
Planning Time: 0.100 ms
Execution Time: 56.000 ms""".splitlines()

SEMANAL_BITMAP = """Sort  (cost=1.00..2.00 rows=10 width=8) (actual time=50.000..55.000 rows=49475 loops=1)
  Sort Key: linha_id
  ->  Bitmap Heap Scan on compra_cliente  (cost=1.00..2.00 rows=10 width=8) (actual time=5.000..40.000 rows=49475 loops=1)
        Recheck Cond: (data_hora < '2019-12-02'::date)
        ->  Bitmap Index Scan on ix_compra_data_hora  (cost=0.00..1.00 rows=10 width=0) (actual time=4.000..4.000 rows=49475 loops=1)
Execution Time: 56.000 ms""".splitlines()

INICIAL_SEQ = """Gather Merge  (cost=1.00..2.00 rows=10 width=8) (actual time=900.000..2000.000 rows=3150684 loops=1)
  Workers Planned: 2
  Workers Launched: 2
  ->  Sort  (cost=1.00..2.00 rows=10 width=8) (actual time=800.000..1000.000 rows=1050228 loops=3)
        Sort Key: linha_id
        ->  Parallel Seq Scan on compra_cliente  (cost=0.00..1.00 rows=10 width=8) (actual time=0.010..300.000 rows=1050228 loops=3)
              Filter: (data_hora < '2020-02-24'::date)
Execution Time: 2100.000 ms""".splitlines()

INICIAL_PKEY = """Index Scan using compra_cliente_pkey on compra_cliente  (cost=0.43..1.00 rows=10 width=8) (actual time=0.020..1500.000 rows=3150684 loops=1)
  Filter: (data_hora < '2020-02-24'::date)
Execution Time: 1600.000 ms""".splitlines()


# ====================================================================== consultas e filtros
def test_separa_as_47_registadas_e_as_2_do_acrescimo_pela_ordem_dos_ficheiros():
    consultas = ler_consultas()
    registadas, acrescimo = p20.separar_registadas(consultas)
    assert len(registadas) == 47 and acrescimo == ["a_monitorizacao", "q_execucoes_a_rever"]
    assert registadas[0] == "t_ultima_semana" and registadas[-1] == "l_tabela"
    assert registadas == [k for k in consultas if k not in acrescimo]
    assert set(registadas).isdisjoint(acrescimo)


def test_separar_recusa_contagem_por_ficheiro_diferente_do_registo():
    consultas = {k: q for k, q in ler_consultas().items() if k != "l_tabela"}
    with pytest.raises(ValueError, match="07_lojas.sql"):
        p20.separar_registadas(consultas)
    extra = dict(ler_consultas())
    extra["l_extra"] = Consulta("l_extra", "Extra", "", "SELECT 1", "07_lojas.sql")
    with pytest.raises(ValueError):
        p20.separar_registadas(extra)


def test_valores_por_omissao_seguem_a_regra_das_etiquetas():
    por_chave = p20.cartoes_por_chave(DASHBOARDS)
    assert len(por_chave) == 49
    consultas = ler_consultas()

    def valores(k):
        return p20.valores_cartao(consultas[k].variaveis, por_chave[k][1], FILTROS)

    # dashboard 4: horizonte_opcional sem valor por omissão -> o bloco opcional sai
    assert valores("a_tabela") == {"tipo": "categoria", "periodo": "2019", "horizonte": None}
    # dashboard 3: horizonte com omissão 1; atributo pelo filtro atributo_previsto
    assert valores("v_serie") == {"atributo": "categoria · long dress", "horizonte": 1, "modelo": "A_MOMENTUM"}
    # dashboard 7: a semana passa como datetime.date; loja sem valor
    assert valores("l_tabela") == {"semana": date(2019, 10, 28), "loja": None}
    assert valores("t_intensidade") == {"tipo": "categoria", "atributo": None, "desde": None, "ate": None}
    assert valores("q_referencia") == {}
    assert por_chave["l_tabela"][0].startswith("7 · ")


def test_valores_cartao_recusa_variavel_sem_filtro():
    with pytest.raises(KeyError):
        p20.valores_cartao(["inexistente"], [], FILTROS)


# ====================================================================== estatísticas e classes
def test_estatisticas_ignoram_falhas():
    assert p20.estatisticas([1.0, 2.0, 3.0, None, 5.0]) == {"n": 4, "mediana": 2.5, "minimo": 1.0, "maximo": 5.0}
    assert p20.estatisticas([None, None]) == {"n": 0, "mediana": None, "minimo": None, "maximo": None}


@pytest.mark.parametrize("mediana, esperado", [(0.2, "ate_1s"), (1.0, "ate_1s"), (1.0000001, "1_a_10s"),
                                               (10.0, "1_a_10s"), (10.01, "mais_10s"), (None, "falha")])
def test_classes_de_nielsen_com_os_limites_incluidos_em_baixo(mediana, esperado):
    assert p20.classe(mediana) == esperado


def test_contar_classes_tem_sempre_as_quatro():
    assert p20.contar_classes(["ate_1s", "ate_1s", "mais_10s"]) == {"ate_1s": 2, "1_a_10s": 0, "mais_10s": 1,
                                                                    "falha": 0}


# ====================================================================== escolha dos planos
def test_escolher_planos_tres_maiores_com_empates_pela_ordem_e_l_serie():
    medianas = {"a": 0.5, "b": 2.0, "c": 2.0, "d": 1.0, "l_serie": 0.1, "e": None}
    sqls = {k: "SELECT 1" for k in medianas} | {"l_serie": "SELECT * FROM dw.vw_loja_semana"}
    assert p20.escolher_planos(medianas, sqls) == ["b", "c", "d", "l_serie"]
    sqls["c"] = "SELECT * FROM dw.vw_loja_semana WHERE 1 = 1"
    assert p20.escolher_planos(medianas, sqls) == ["b", "c", "d"]


# ====================================================================== planos
def test_ler_plano_encontra_pais_relacoes_e_workers():
    nos = p20.ler_plano(PLANO)
    assert [n.nome for n in nos] == ["Sort", "HashAggregate", "Gather", "Parallel Seq Scan on fact_compra c", "Result",
                                     "Hash Join", "CTE Scan on taloes t", "Hash", "CTE Scan on taloes t2",
                                     "Index Scan using ix_x on dim_loja l"]
    assert [n.pai for n in nos] == [None, 0, 1, 2, 0, 0, 5, 5, 7, 8]
    assert nos[1].relacao == "CTE taloes" and nos[4].relacao.startswith("InitPlan 1")
    assert nos[9].relacao == "SubPlan 2" and nos[9].nunca and nos[5].relacao is None
    assert nos[2].workers == 2 and nos[3].loops == 3 and nos[3].fim_ms == 40.0


def test_tempo_exclusivo_com_cte_gather_initplan_e_subplan():
    excl = p20.tempos_exclusivos(p20.ler_plano(PLANO))
    esperado = [100.5 - 0.02 - 99.0, 20.0, 10.0, 40.0, 0.02, 25.0, 2.0, 0.5, 1.5, 0.0]
    assert excl == pytest.approx(esperado)
    assert p20.no_mais_exclusivo(PLANO) == ("Parallel Seq Scan on fact_compra c", pytest.approx(40.0))


def test_subplan_depois_dos_filhos_pertence_ao_no_do_cabecalho():
    """Revisão: o PostgreSQL escreve os SubPlan DEPOIS dos filhos, e o nó do SubPlan fica 2 colunas mais à direita do
    que os filhos. O pai é o nó a que o cabeçalho pertence (aqui o GroupAggregate), não o último filho (o Sort). É a
    forma do plano da a_mase (planos/a_mase_quente.txt: SubPlan 3 do GroupAggregate, com 18 550 ciclos)."""
    plano = """GroupAggregate  (cost=1.00..2.00 rows=42 width=8) (actual time=400.000..7174.313 rows=42 loops=1)
  Group Key: b.codigo
  ->  Sort  (cost=1.00..2.00 rows=10 width=8) (actual time=79.057..84.501 rows=18550 loops=1)
        Sort Key: b.codigo
        ->  CTE Scan on base b  (cost=0.00..1.00 rows=10 width=8) (actual time=1.469..59.637 rows=18550 loops=1)
  SubPlan 3
    ->  Aggregate  (cost=1.00..2.00 rows=1 width=8) (actual time=0.378..0.378 rows=1 loops=18550)
          ->  Seq Scan on dim_data d  (cost=0.00..1.00 rows=974 width=4) (actual time=0.001..0.211 rows=1647 loops=18550)
Execution Time: 7225.388 ms""".splitlines()
    nos = p20.ler_plano(plano)
    assert [n.pai for n in nos] == [None, 0, 1, 0, 3]
    assert nos[3].relacao == "SubPlan 3"
    excl = p20.tempos_exclusivos(nos)
    assert excl == pytest.approx([7174.313 - 84.501 - 0.378 * 18550, 84.501 - 59.637, 59.637,
                                  (0.378 - 0.211) * 18550, 0.211 * 18550])
    assert p20.no_mais_exclusivo(plano) == ("Seq Scan on dim_data d", pytest.approx(0.211 * 18550))


def test_tempo_exclusivo_sem_workers_lancados_e_negativos_a_zero():
    plano = """Gather  (cost=1.00..2.00 rows=10 width=8) (actual time=1.000..10.000 rows=10 loops=1)
  Workers Planned: 2
  Workers Launched: 0
  ->  Parallel Seq Scan on t  (cost=0.00..1.00 rows=10 width=8) (actual time=0.100..12.000 rows=10 loops=1)
Execution Time: 10.500 ms""".splitlines()
    assert p20.tempos_exclusivos(p20.ler_plano(plano)) == pytest.approx([0.0, 12.0])


def test_tempos_de_execucao_e_jit():
    assert p20.tempo_execucao(PLANO) == 107.0 and p20.tempo_jit(PLANO) == 6.5
    assert p20.tempo_jit(SEMANAL_INDICE) is None and p20.tempo_execucao(SEMANAL_INDICE) == 56.0


def test_cte_materializada_so_com_cte_scan_em_taloes_ou_reposicoes():
    assert p20.cte_materializadas(PLANO) == ["taloes"]
    outro = [x.replace("taloes", "alerta") for x in PLANO]
    assert p20.cte_materializadas(outro) == []
    assert p20.cte_materializadas(SEMANAL_INDICE) == []


def test_condicoes_da_extracao():
    assert p20.usa_indice_data_hora(SEMANAL_INDICE) == "Index Scan using ix_compra_data_hora on compra_cliente"
    assert p20.usa_indice_data_hora(SEMANAL_BITMAP) == "Bitmap Index Scan on ix_compra_data_hora"
    assert p20.usa_indice_data_hora(INICIAL_SEQ) is None
    assert p20.le_tabela_inteira(INICIAL_SEQ) == "Parallel Seq Scan on compra_cliente"
    assert p20.le_tabela_inteira(INICIAL_PKEY) is None
    assert p20.nos_compra_cliente(SEMANAL_BITMAP) == ["Bitmap Heap Scan on compra_cliente",
                                                      "Bitmap Index Scan on ix_compra_data_hora"]


def test_leitura_h2_exige_as_duas_condicoes_nas_duas_execucoes():
    h2 = p20.leitura_h2([SEMANAL_INDICE, SEMANAL_INDICE], [INICIAL_SEQ, INICIAL_SEQ])
    assert h2["h2"] == "confirmada" and h2["semanal_usa_indice"] and h2["inicial_le_tabela"]
    assert h2["no_indice"] == "Index Scan using ix_compra_data_hora on compra_cliente"
    assert h2["no_seq"] == "Parallel Seq Scan on compra_cliente"
    h2 = p20.leitura_h2([SEMANAL_INDICE, SEMANAL_INDICE], [INICIAL_SEQ, INICIAL_PKEY])
    assert h2["h2"] == "refutada" and h2["semanal_usa_indice"] and not h2["inicial_le_tabela"]
    h2 = p20.leitura_h2([INICIAL_SEQ, INICIAL_SEQ], [INICIAL_PKEY, INICIAL_PKEY])
    assert h2["h2"] == "refutada" and not h2["semanal_usa_indice"] and not h2["inicial_le_tabela"]
    assert h2["nos_inicial"] == ["Index Scan using compra_cliente_pkey on compra_cliente"]


# ====================================================================== linhas, tamanhos e cartões
@pytest.mark.parametrize("n_sql, n_api, truncado, ok", [(10, 10, None, True), (3000, 2000, 2000, True),
                                                        (3000, 2000, None, False), (10, 9, None, False),
                                                        (2000, 2000, 2000, False), (None, 5, None, False)])
def test_validacao_cruzada_das_linhas(n_sql, n_api, truncado, ok):
    assert p20.validar_linhas(n_sql, n_api, truncado) is ok


def test_residuo_ate_meio_por_cento():
    assert p20.residuo(995, 1000) == (5, 0.005, True)
    assert p20.residuo(994, 1000) == (6, 0.006, False)
    assert p20.residuo(1004, 1000) == (-4, -0.004, True)


def test_fatores_de_amplificacao():
    f = p20.fatores(raw_csv_b=154_452_661 * 2, raw_reviews_b=516_724_563, dw_b=671_177_224 * 3,
                    origem_b=154_452_661 * 5, mongo_b=516_724_563 // 2)
    assert f == pytest.approx({"raw_csv": 2.0, "raw_reviews": 1.0, "dw": 3.0, "origem": 5.0, "mongo": 0.5}, rel=1e-6)


def test_sql_do_cartao_e_chave():
    assert p20.sql_do_cartao({"native": {"query": "SELECT 1"}}) == "SELECT 1"
    assert p20.sql_do_cartao({"stages": [{"lib/type": "mbql.stage/native", "native": "SELECT 2"}]}) == "SELECT 2"
    assert p20.sql_do_cartao({}) is None
    assert p20.chave_do_cartao("7 · Loja × semana", {"Loja × semana": "l_tabela"}) == "l_tabela"
    with pytest.raises(KeyError):
        p20.chave_do_cartao("7 · Outra", {"Loja × semana": "l_tabela"})


# ====================================================================== formatação e MD5
@pytest.mark.parametrize("x, texto", [(0.01234, "0,012"), (5.67, "5,7"), (12.3, "12"), (1234.0, "1 200"),
                                      (0.0, "0"), (-0.456, "-0,46"), (0.0999, "0,10"), (9.96, "10")])
def test_fmt_sig(x, texto):
    assert p20.fmt_sig(x) == texto


def test_fmt_dec_e_int():
    assert p20.fmt_dec(3.456) == "3,5" and p20.fmt_dec(12345.6) == "12 345,6" and p20.fmt_dec(0.04) == "0,0"
    assert p20.fmt_int(1234567) == "1 234 567" and p20.fmt_int(863.4) == "863" and p20.fmt_int(999.6) == "1 000"


def test_resumo_md5():
    linhas = ["dw.a\t1\tabc", "ml.b\t2\tdef"]
    assert p20.resumo_md5(linhas) == hashlib.md5("dw.a\t1\tabc\nml.b\t2\tdef".encode()).hexdigest()


# ====================================================================== texto a publicar
def _r(**mudar):
    r = {"data": "2026-12-15", "cpu": "Intel Core i7-1065G7", "nucleos": 4, "logicos": 8, "ram_gb": 31.6,
         "docker_versao": "4.73.1", "vm_gib": 15.42,
         "classes": {"ate_1s": 40, "1_a_10s": 7, "mais_10s": 0, "falha": 0}, "cartoes_acima": [], "h1": "confirmada",
         "razoes_frio": [1.5, 3.0, 12.25], "api_menos_sql": [0.05, 0.1, 0.4],
         "cte_materializadas": ["reposicoes", "taloes"],
         "adr": {"chave": "l_serie", "titulo": "Vendas e reposições por semana", "t_ms": 5432.1,
                 "no": "Seq Scan on fact_compra c", "x_ms": 1234.5},
         "h2": {"h2": "confirmada", "semanal_usa_indice": True, "inicial_le_tabela": True,
                "no_indice": "Index Scan using ix_compra_data_hora on compra_cliente",
                "no_seq": "Parallel Seq Scan on compra_cliente", "nos_semanal": [], "nos_inicial": []},
         "tamanhos": {"dw_b": 2_747_000_000, "demo_b": 1_640_000_000, "app_b": 30 * 2 ** 20, "origem_b": 863 * 2 ** 20,
                      "esquemas_b": {"raw": 1479 * 2 ** 20, "dw": 721 * 2 ** 20, "ml": 393 * 2 ** 20,
                                     "ctl": 17 * 2 ** 20, "stg": 1 * 2 ** 20, "pg_catalog": 8 * 2 ** 20},
                      "mongo_storage_b": 639 * 2 ** 20, "mongo_index_b": 251 * 2 ** 20},
         "fatores": {"raw_csv": 3.04, "raw_reviews": 1.6, "dw": 4.1, "origem": 5.86, "mongo": 1.81},
         "decomposicao": {"indices_b": 700 * 2 ** 20, "indices_fracao": 0.267, "painel_b": 150 * 2 ** 20,
                          "linhas": 1_234_567, "execucoes": 12, "ultima": 400_000}}
    r.update(mudar)
    return r


def test_texto_h1_confirmada_cte_materializada_e_h2_confirmada():
    t = p20.texto_publicar(_r())
    junto = "\n".join(t)
    assert t[0].startswith("Desempenho medido a 2026-12-15, num portátil (Intel Core i7-1065G7, 4 núcleos e 8 "
                           "processadores lógicos, 31,6 GB de RAM, Windows 11, Docker Desktop 4.73.1 com 15,4 GiB")
    assert "dos 47 cartões registados dos dashboards" in t[0]
    assert "40 respondem em 1 s ou menos, 7 em mais de 1 s e até 10 s, e 0 em mais de 10 s" in t[0]
    assert "H1 confirmada: todos os cartões respondem em 10 s ou menos." in junto
    assert "Limitação medida" not in junto
    assert "vai de 1,5 a 12,2 nas 47 consultas (mediana 3,0)" in junto
    assert "vai de 0,050 a 0,40 s nos 47 cartões (mediana 0,10 s)" in junto
    assert ("Na `dw.vw_loja_semana`, as CTE `reposicoes` e `taloes` ficam materializadas: o plano mostra `CTE Scan` "
            "em `reposicoes` e `taloes`.") in junto
    assert ("a consulta `l_serie` («Vendas e reposições por semana») executa em 5 400 ms. O nó com o maior tempo "
            "exclusivo é «Seq Scan on fact_compra c», com 1 200 ms (22,7 % do tempo de execução).") in junto
    assert ("usa o índice `ix_compra_data_hora` («Index Scan using ix_compra_data_hora on compra_cliente»), e a da "
            "carga inicial (referência 2020-02-24) lê a tabela inteira («Parallel Seq Scan on compra_cliente»). "
            "H2 confirmada.") in junto
    assert "DW 2,6 GB (1 479 MB na `raw`, 721 MB na `dw`, 393 MB na `ml`, 17 MB na `ctl` e 1 MB na `stg`)" in junto
    assert "MongoDB com 890 MB em disco (639 MB de dados comprimidos e 251 MB de índices)" in junto
    assert "a `raw` dos CSV ocupa 3,0 vezes os 154,5 MB dos CSV" in junto
    assert "o MongoDB (dados e índices em disco), 1,8 vezes os JSONL comprimidos" in junto
    assert ("os índices ocupam 700 MB do DW (26,7 %); a `ml.painel_par_semana` ocupa 150 MB; as 6 tabelas `raw` de "
            "cópias por execução têm 1 234 567 linhas, de 12 execuções, das quais 400 000 da última execução de cada "
            "tabela.") in junto
    assert t[-1] == ("Uma máquina, uma data e uma execução; os tempos são de ordem de grandeza, sem intervalos de "
                     "confiança.")


def test_texto_h1_refutada_cte_integrada_e_h2_refutada():
    acima = [("7 · Planeamento e reposição por loja", "Loja × semana", 12.34)]
    h2 = {"h2": "refutada", "semanal_usa_indice": True, "inicial_le_tabela": False,
          "no_indice": "Bitmap Index Scan on ix_compra_data_hora", "no_seq": None,
          "nos_semanal": ["Bitmap Heap Scan on compra_cliente", "Bitmap Index Scan on ix_compra_data_hora"],
          "nos_inicial": ["Index Scan using compra_cliente_pkey on compra_cliente"]}
    t = p20.texto_publicar(_r(classes={"ate_1s": 40, "1_a_10s": 6, "mais_10s": 1, "falha": 0}, cartoes_acima=acima,
                              h1="refutada", cte_materializadas=[], h2=h2))
    junto = "\n".join(t)
    assert ("H1 refutada: 7 · Planeamento e reposição por loja · Loja × semana (12 s) ficam acima de 10 s e entram no "
            "cap. 8 como limitação.") in junto
    assert ("Limitação medida (P-20, 2026-12-15): 7 · Planeamento e reposição por loja · Loja × semana (12 s) "
            "demoram mais de 10 s a quente pela API do Metabase. Não se reescreveu a vista nem se retiraram "
            "índices.") in junto
    assert ("Na `dw.vw_loja_semana`, o plano não mostra `CTE Scan` em `taloes` nem em `reposicoes`: as CTE ficam "
            "integradas no plano.") in junto
    assert ("A extração semanal de talões (janela do lote de pico, referência 2019-12-02) usa o índice "
            "`ix_compra_data_hora` («Bitmap Index Scan on ix_compra_data_hora»).") in junto
    assert ("H2 refutada: o plano da carga inicial não mostra `Seq Scan` em `compra_cliente`. Plano obtido: "
            "semanal: Bitmap Heap Scan on compra_cliente; Bitmap Index Scan on ix_compra_data_hora; inicial: Index "
            "Scan using compra_cliente_pkey on compra_cliente.") in junto
    assert "H2 confirmada" not in junto and "H1 confirmada" not in junto


def test_texto_falha_conta_como_acima_de_10_s():
    acima = [("6 · Qualidade", "Cobertura", None)]
    t = p20.texto_publicar(_r(classes={"ate_1s": 46, "1_a_10s": 0, "mais_10s": 0, "falha": 1}, cartoes_acima=acima,
                              h1="refutada"))
    assert any("6 · Qualidade · Cobertura (falha)" in x for x in t)
    assert "e 0 em mais de 10 s" in t[0] and "1 sem resposta" in t[0]


def test_endereco_ipv4_so_troca_localhost():
    assert p20.endereco_ipv4("http://localhost:13000") == "http://127.0.0.1:13000"
    assert p20.endereco_ipv4("http://10.0.0.5:13000") == "http://10.0.0.5:13000"
