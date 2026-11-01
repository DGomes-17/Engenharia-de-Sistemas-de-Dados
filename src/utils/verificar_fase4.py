"""Verificação SÓ DE LEITURA do estado do Data Warehouse depois da Fase 4 (Google Trends).

Corre numa transação READ ONLY: não cria, altera nem apaga nada no DW nem na origem.
Compara o DW com o CSV original (lido de forma independente do ETL) e com a origem.

Uso (a partir da raiz do projeto, com o ambiente virtual ativo):
    python -m src.utils.verificar_fase4

Termina com código 0 se todas as verificações passarem e 1 caso contrário.
"""
from __future__ import annotations

import sys
from decimal import Decimal

import pandas as pd
from sqlalchemy import text

from src.config import FICHEIRO_EXTERNO_GTRENDS, RAIZ_PROJETO, carregar_config
from src.utils.bd import criar_engine
from src.utils.integridade import ler_manifesto, sha256

FONTE_GT = "gtrends.vis2_gtrends_data"
SCRIPTS = [f"{n:02d}_{s}.sql" for n, s in ((1, "esquemas"), (2, "ctl"), (3, "raw"), (4, "stg"), (5, "dimensoes"),
                                           (6, "factos_internos"), (7, "google_trends"))]
EM_FALTA = {"polyviscous", "muslin cotton or silk", "fluid polyviscous"}
ESPARSOS = {"gitana skirt", "dainetto", "chambree", "viscose twill", "milano stitch", "shiny jersey"}

resultados: list[tuple[bool, str, str]] = []


def verificar(nome: str, obtido, esperado) -> None:
    ok = obtido == esperado
    resultados.append((ok, nome, f"{obtido}" if ok else f"obtido {obtido!r}, esperado {esperado!r}"))


def main() -> int:
    cfg = carregar_config()
    dw, origem = criar_engine(cfg.dw), criar_engine(cfg.origem)
    csv_caminho = cfg.caminho_fonte(FICHEIRO_EXTERNO_GTRENDS)
    try:
        with dw.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            um = lambda sql, **p: c.execute(text(sql), p).scalar_one()
            todos = lambda sql, **p: c.execute(text(sql), p).all()

            print(f"Base: {um('SELECT current_database()')} em {cfg.dw.host}:{cfg.dw.porta}\n")
            aplicados = [r[0] for r in todos("SELECT nome FROM ctl.script_sql ORDER BY nome")] \
                if um("SELECT to_regclass('ctl.script_sql') IS NOT NULL") else []
            verificar("1. scripts SQL aplicados (01–07)", [s for s in SCRIPTS if s in aplicados], SCRIPTS)
            if "07_google_trends.sql" not in aplicados:
                print("O 07 ainda não foi aplicado. Corra:  python -m src.bootstrap.criar_dw --atualizar")
                return relatorio()
            if not um("SELECT count(*) FROM ctl.watermark WHERE fonte = :f", f=FONTE_GT):
                print("O Google Trends ainda não foi carregado. Corra:\n"
                      "  python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24")

            # ---- 2/3. facto
            verificar("2. fact_interesse_pesquisa: linhas, atributos, semanas",
                      tuple(todos("SELECT count(*), count(DISTINCT atributo_key), count(DISTINCT data_key) "
                                  "FROM dw.fact_interesse_pesquisa")[0]), (21_120, 96, 220))
            verificar("2. atributos por tipo",
                      dict(todos("""SELECT a.tipo, count(DISTINCT f.atributo_key) FROM dw.fact_interesse_pesquisa f
                                    JOIN dw.dim_atributo a USING (atributo_key) GROUP BY 1 ORDER BY 1""")),
                      {"categoria": 27, "cor": 10, "tecido": 59})
            verificar("2. semanas: 1.ª, última, todas segundas-feiras",
                      tuple(todos("""SELECT min(d.data)::text, max(d.data)::text, bool_and(d.dia_semana_iso = 1)
                                     FROM dw.fact_interesse_pesquisa f JOIN dw.dim_data d USING (data_key)""")[0]),
                      ("2015-10-05", "2019-12-16", True))
            verificar("3. valores indisponíveis (NULL)", um("SELECT count(*) FROM dw.fact_interesse_pesquisa WHERE indice_interesse IS NULL"), 660)
            verificar("3. termos com NULL (3 x 220)",
                      dict(todos("""SELECT a.termo_pesquisa, count(*) FROM dw.fact_interesse_pesquisa f
                                    JOIN dw.dim_atributo a USING (atributo_key) WHERE f.indice_interesse IS NULL GROUP BY 1""")),
                      {t: 220 for t in EM_FALTA})
            verificar("3. zeros (valor real, não NULL)", um("SELECT count(*) FROM dw.fact_interesse_pesquisa WHERE indice_interesse = 0"), 1_243)
            verificar("3. valor_em_falta coerente com NULL",
                      um("SELECT count(*) FROM dw.fact_interesse_pesquisa WHERE valor_em_falta <> (indice_interesse IS NULL)"), 0)
            verificar("3. soma exata dos índices", um("SELECT sum(indice_interesse::text::numeric) FROM dw.fact_interesse_pesquisa"),
                      Decimal("1050882.6"))

            # ---- 3. reconciliação valor a valor com o CSV original
            largo = pd.read_csv(csv_caminho)
            csv = largo.melt(id_vars="date", var_name="termo", value_name="valor")
            csv["semana"] = pd.to_datetime(csv["date"]).dt.date
            dw_df = pd.DataFrame(todos("""SELECT a.termo_pesquisa, d.data, f.indice_interesse FROM dw.fact_interesse_pesquisa f
                                          JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)"""),
                                 columns=["termo", "semana", "indice"])
            m = csv.merge(dw_df, on=["termo", "semana"], how="outer", indicator=True)
            esperado = m["valor"].where(m["valor"] != -1)
            iguais = (m["_merge"] == "both") & ((m["indice"] == esperado) | (m["indice"].isna() & esperado.isna()))
            verificar("3. reconciliação valor a valor com o CSV (valores diferentes)", int((~iguais).sum()), 0)

            # ---- 3/4. integridade referencial
            verificar("4. órfãos (atributo, data, execução) no facto", tuple(todos("""
                SELECT count(*) FILTER (WHERE a.atributo_key IS NULL), count(*) FILTER (WHERE d.data_key IS NULL),
                       count(*) FILTER (WHERE e.execucao_id IS NULL)
                FROM dw.fact_interesse_pesquisa f LEFT JOIN dw.dim_atributo a USING (atributo_key)
                LEFT JOIN dw.dim_data d USING (data_key) LEFT JOIN ctl.execucao e USING (execucao_id)""")[0]), (0, 0, 0))
            verificar("4. chaves estrangeiras validadas no facto",
                      um("""SELECT count(*) FROM pg_constraint WHERE conrelid = 'dw.fact_interesse_pesquisa'::regclass
                            AND contype = 'f' AND convalidated"""), 3)
            verificar("4. chaves estrangeiras por validar no DW",
                      um("""SELECT count(*) FROM pg_constraint k JOIN pg_namespace n ON n.oid = k.connamespace
                            WHERE k.contype = 'f' AND NOT k.convalidated AND n.nspname IN ('raw','stg','dw','ctl')"""), 0)

            # ---- 4. raw
            verificar("4. raw.gtrends_interesse: linhas, repetidas, -1 preservados", tuple(todos("""
                SELECT count(*), count(*) - count(DISTINCT (semana, termo)), count(*) FILTER (WHERE valor = -1)
                FROM raw.gtrends_interesse""")[0]), (21_120, 0, 660))
            sha_manifesto = ler_manifesto()[FICHEIRO_EXTERNO_GTRENDS][1]
            verificar("4. ficheiro registado (SHA-256 = manifesto)",
                      [r[0] for r in todos("SELECT sha256 FROM ctl.ficheiro_externo WHERE fonte = :f", f=FONTE_GT)], [sha_manifesto])
            verificar("4. raw ligado ao ficheiro registado",
                      um("SELECT count(*) FROM raw.gtrends_interesse WHERE ficheiro_sha256 <> :s", s=sha_manifesto), 0)

            # ---- 4. watermarks
            wm = {r[0]: (r[1], r[2]) for r in todos("SELECT fonte, ultima_data_negocio::date::text, data_referencia::text FROM ctl.watermark")}
            fontes_carga = ["gtrends.vis2_gtrends_data", "origem.compra_cliente", "origem.reposicao",
                            "origem.venda_semanal_relatorio"]
            verificar("4. watermarks (fontes)", [f for f in sorted(wm) if f in fontes_carga], fontes_carga)
            verificar("4. watermark do Google Trends", wm.get(FONTE_GT, (None, None))[0], "2019-12-16")
            verificar("4. nada posterior à data de referência (facto e raw)", um("""
                SELECT (SELECT count(*) FROM dw.fact_interesse_pesquisa f JOIN dw.dim_data d USING (data_key)
                        WHERE d.data + 7 > w.data_referencia)
                     + (SELECT count(*) FROM raw.gtrends_interesse WHERE semana + 7 > w.data_referencia)
                FROM ctl.watermark w WHERE w.fonte = :f""", f=FONTE_GT), 0)

            # ---- 4. quarentena e qualidade
            quar = {r[0]: set(r[1]) for r in todos("SELECT regra, array_agg(chave_origem) FROM ctl.quarentena "
                                                   "WHERE fonte = :f GROUP BY regra", f=FONTE_GT)}
            verificar("4. quarentena GT: Q09 (em falta)", quar.get("Q09"), EM_FALTA)
            verificar("4. quarentena GT: Q10 (esparsas)", quar.get("Q10"), ESPARSOS)
            verificar("4. quarentena GT: Q08 (sem dimensão)", quar.get("Q08", set()), set())
            verificar("4. quarentena sem problemas repetidos",
                      um("SELECT count(*) FROM (SELECT 1 FROM ctl.quarentena GROUP BY regra, fonte, chave_origem HAVING count(*) > 1) x"), 0)
            verificar("4. dim_atributo.qualidade_gt",
                      dict(todos("SELECT qualidade_gt, count(*) FROM dw.dim_atributo WHERE atributo_key > 0 GROUP BY 1")),
                      {"valida": 87, "esparsa": 6, "em_falta": 3})

            # ---- execuções e fases anteriores (só leitura)
            verificar("execuções presas 'em_curso'", um("SELECT count(*) FROM ctl.execucao WHERE estado = 'em_curso'"), 0)
            verificar("última execução do Google Trends com sucesso",
                      um("""SELECT estado FROM ctl.execucao WHERE etapa = 'fact_interesse_pesquisa'
                            ORDER BY execucao_id DESC LIMIT 1"""), "sucesso")
            falhas = todos("SELECT etapa, count(*) FROM ctl.execucao WHERE estado = 'falha' GROUP BY 1 ORDER BY 1")
            if falhas:   # informativo: uma falha anterior não deixa dados (rollback), mas fica registada
                print("Execuções com falha registadas (informação; nenhuma deixou dados): " + str(dict(falhas)))
            factos = {t: um(f"SELECT count(*) FROM dw.{t}") for t in ("fact_compra", "fact_reposicao", "fact_relatorio_vendas")}
            verificar("factos internos da Fase 3 preservados", factos,
                      {"fact_compra": 3_150_684, "fact_reposicao": 939_678, "fact_relatorio_vendas": 1_280_416})

        with origem.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            verificar("origem intacta (talões, reposições, relatório)", tuple(c.execute(text("""
                SELECT (SELECT count(*) FROM origem.compra_cliente), (SELECT count(*) FROM origem.reposicao),
                       (SELECT count(*) FROM origem.venda_semanal_relatorio)""")).one()), (3_184_162, 949_766, 1_282_200))
    finally:
        dw.dispose()
        origem.dispose()

    # ---- ficheiros
    verificar("CSV original = manifesto (SHA-256)", sha256(csv_caminho), sha_manifesto)
    copias = sorted((RAIZ_PROJETO / "data" / "landing" / "gtrends").glob(f"*_{sha_manifesto[:16]}.csv"))
    verificar("cópia de landing (1, mesmo SHA-256)", [sha256(p) for p in copias], [sha_manifesto])
    return relatorio()


def relatorio() -> int:
    largura = max(len(n) for _, n, _ in resultados)
    for ok, nome, detalhe in resultados:
        print(f"  {'OK   ' if ok else 'FALHA'}  {nome:<{largura}}  {detalhe}")
    falhas = sum(not ok for ok, _, _ in resultados)
    print(f"\n{len(resultados) - falhas}/{len(resultados)} verificações OK" + (f", {falhas} FALHAS" if falhas else ""))
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
