"""Programa de excelência (14/12/2026), item E06 — script SÓ DE LEITURA: provas da modelação dimensional explícita.

Fonte das afirmações qualitativas do cap. 5 (tipo de facto, desvios deliberados) e da tabela de aditividade do Anexo A:
  1. nenhuma consulta publicada (cartões em database/queries/*.sql e vistas do esquema dw, lidas de pg_views) usa os
     atributos do dia ou do calendário civil de dw.dim_data, nem agrega datas de factos semanais ao mês (o único
     date_trunc ao mês, no cartão p_previsto_vs_real de 02_deteccao_precoce.sql, aplica-se à data de origem das
     previsões por produto, que é a data em que cada previsão é feita, e não à semana de um facto semanal);
  2. os testes citados no cap. 5 existem;
  3. tipo de facto: fact_opiniao_atributo não tem linhas com n_reviews = 0 (transacional: a falta de linha é o zero);
     fact_interesse_pesquisa e fact_tendencia_atributo têm linhas com atividade nula ou valor em falta (instantâneos
     periódicos); fact_previsao tem linhas com valor_real NULL, preenchidas por execuções posteriores (instantâneo
     acumulado);
  4. aditividade: intensidade = unidades_fidelizadas_ativas / pares_ativos; a soma de pares_ativos numa semana é igual
     nos três tipos de atributo; no nível produto há uma previsão por modelo e produto.
Não escreve em nenhum ficheiro nem em nenhuma base. O relatório não cita estas contagens, só o sentido.

Uso (a partir da raiz, com o ambiente virtual ativo e o DW a correr):
    python docs/auditoria/2026-12-14-excelencia/e06_modelacao_dimensional.py
"""
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))

from sqlalchemy import text  # noqa: E402

from src.config import carregar_config  # noqa: E402
from src.utils.bd import criar_engine  # noqa: E402

ATRIBUTOS_DO_DIA = ("dia_semana_iso", "nome_dia", "fim_de_semana", "dia_mes", "mes", "nome_mes", "trimestre", "ano",
                    "dia_ano", "feriado_nacional", "nome_feriado", "periodo_saldos", "periodo_extraordinario")
PADRAO = re.compile(r"\b(?:\w+\.)?(" + "|".join(ATRIBUTOS_DO_DIA) + r")\b")
TESTES = {"test_niveis_de_previsao_nunca_misturados": "tests/test_fase7_metabase.py",
          "test_fact_previsao_nivel_atributo": "tests/test_fase6_previsao.py"}


def sem_comentarios(sql: str) -> str:
    return "\n".join(linha.split("--", 1)[0] for linha in sql.splitlines())


cfg = carregar_config()
with criar_engine(cfg.dw).connect() as c:
    vistas = dict(c.execute(text("SELECT viewname, definition FROM pg_views WHERE schemaname = 'dw'")).all())
    consultas = {p.name: sem_comentarios(p.read_text(encoding="utf-8"))
                 for p in sorted((RAIZ / "database" / "queries").glob("*.sql"))}
    print("1. Atributos do dia/calendário de dim_data em consultas publicadas e vistas do dw:")
    usos = [(nome, m.group(0)) for nome, sql in {**consultas, **vistas}.items() for m in PADRAO.finditer(sql)]
    print("   nenhum" if not usos else "\n".join(f"   {n}: {u}" for n, u in usos))
    meses = [(n, m.group(0)) for n, sql in {**consultas, **vistas}.items()
             for m in re.finditer(r"date_trunc\('month',[^)]*\)", sql)]
    print("   date_trunc ao mês (verificar que a data não é de um facto semanal):",
          "nenhum" if not meses else "; ".join(f"{n}: {u}" for n, u in meses))

    print("2. Testes citados:")
    for teste, ficheiro in TESTES.items():
        existe = f"def {teste}(" in (RAIZ / ficheiro).read_text(encoding="utf-8")
        print(f"   {teste} em {ficheiro}: {'existe' if existe else 'NÃO EXISTE'}")

    print("3. Tipo de facto:")
    for descricao, consulta in (
        ("fact_opiniao_atributo, linhas com n_reviews = 0",
         "SELECT count(*) FROM dw.fact_opiniao_atributo WHERE n_reviews = 0"),
        ("fact_interesse_pesquisa, linhas / (atributos x semanas)",
         "SELECT count(*) || ' / ' || count(DISTINCT atributo_key) * count(DISTINCT data_key) "
         "FROM dw.fact_interesse_pesquisa"),
        ("fact_interesse_pesquisa, linhas com valor_em_falta",
         "SELECT count(*) FROM dw.fact_interesse_pesquisa WHERE valor_em_falta"),
        ("fact_tendencia_atributo, linhas com pares_ativos = 0",
         "SELECT count(*) FROM dw.fact_tendencia_atributo WHERE pares_ativos = 0"),
        ("fact_previsao, linhas com valor_real NULL",
         "SELECT count(*) FROM dw.fact_previsao WHERE valor_real IS NULL"),
    ):
        print(f"   {descricao}: {c.execute(text(consulta)).scalar()}")

    print("4. Aditividade:")
    for descricao, consulta in (
        ("max |intensidade - unidades/pares|",
         "SELECT max(abs(intensidade - unidades_fidelizadas_ativas::float / pares_ativos)) "
         "FROM dw.fact_tendencia_atributo WHERE intensidade IS NOT NULL"),
        ("semanas em que a soma de pares_ativos difere entre tipos",
         "SELECT count(*) FROM (SELECT data_key FROM (SELECT t.data_key, a.tipo, sum(t.pares_ativos) AS s "
         "FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key) GROUP BY 1, 2) x "
         "GROUP BY data_key HAVING count(DISTINCT s) > 1 OR count(*) <> 3) y"),
        ("nível produto: linhas - pares (modelo, produto) distintos",
         "SELECT count(*) - count(DISTINCT (modelo_key, produto_key)) FROM dw.fact_previsao f "
         "JOIN dw.dim_modelo m USING (modelo_key) WHERE m.nivel = 'produto'"),
    ):
        print(f"   {descricao}: {c.execute(text(consulta)).scalar()}")
    c.rollback()
