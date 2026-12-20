"""Verificação SÓ DE LEITURA do DW depois da Fase 5 (indicadores de tendência e deteção precoce).

Corre numa transação READ ONLY: não cria, altera nem apaga nada. Mostra também os resultados da
revalidação (métricas médias dos 4 cortes de 2019) e da análise de sensibilidade.

Uso (a partir da raiz do projeto, com o ambiente virtual ativo):
    python -m src.utils.verificar_fase5

Termina com código 0 se todas as verificações passarem e 1 caso contrário.
"""
from __future__ import annotations

import sys

from sqlalchemy import text

from src.config import carregar_config
from src.utils.bd import criar_engine

resultados: list[tuple[bool, str, str]] = []
MODELOS = ["P_INGENUO_CAT", "P_M0", "P_M1_GT", "P_M2_TALOES", "P_M3_TALOES_GT"]


def verificar(nome: str, obtido, esperado) -> None:
    ok = obtido == esperado
    resultados.append((ok, nome, f"{obtido}" if ok else f"obtido {obtido!r}, esperado {esperado!r}"))


def main() -> int:
    cfg = carregar_config()
    dw = criar_engine(cfg.dw)
    try:
        with dw.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            um = lambda sql, **p: c.execute(text(sql), p).scalar_one()
            todos = lambda sql, **p: c.execute(text(sql), p).all()
            print(f"Base: {um('SELECT current_database()')} em {cfg.dw.host}:{cfg.dw.porta}\n")
            aplicados = {r[0] for r in todos("SELECT nome FROM ctl.script_sql")}
            verificar("1. scripts 08 e 09 aplicados", {"08_factos_analiticos.sql", "09_ml.sql"} <= aplicados, True)
            refs = dict(todos("SELECT fonte, data_referencia::text FROM ctl.watermark WHERE fonte LIKE 'analise.%'"))
            # subconjunto: a Fase 6 acrescenta analise.previsao
            verificar("1. análises executadas (watermarks)",
                      {"analise.deteccao", "analise.sensibilidade", "analise.tendencias"} <= set(refs), True)
            if not refs:
                print("Corra primeiro:  python -m src.main_analise --etapa todas --data-referencia 2020-02-24")
                return relatorio()
            ref = refs.get("analise.tendencias")

            # ---- painel
            n, futuro, ciclo = todos("""SELECT count(*), count(*) FILTER (WHERE d.data + 7 > CAST(:r AS date)),
                                              max(semana_ciclo) FROM ml.painel_par_semana p JOIN dw.dim_data d USING (data_key)""",
                                     r=ref)[0]
            verificar("2. ml.painel_par_semana: linhas (par x semana ativa, com zeros)", n, 4_521_954)
            verificar("2. painel: semanas futuras / semana do ciclo máxima", (futuro, ciclo), (0, 11))
            verificar("2. painel: unidades = talões dos pares ativos (sem clientes anómalos)",
                      um("SELECT sum(unidades_fidelizadas) FROM ml.painel_par_semana"),
                      um("""SELECT sum(c.unidades_fidelizadas) FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key)
                            JOIN ml.painel_par_semana p ON p.produto_key = c.produto_key AND p.loja_key = c.loja_key
                            JOIN dw.dim_data dp ON dp.data_key = p.data_key AND dp.data = d.inicio_semana
                            WHERE NOT c.cliente_anomalo"""))

            # ---- fact_tendencia_atributo
            verificar("3. fact_tendencia_atributo: linhas, atributos",
                      tuple(todos("SELECT count(*), count(DISTINCT atributo_key) FROM dw.fact_tendencia_atributo")[0]),
                      (13_685, 96))
            verificar("3. tendência: intensidade = unidades / pares (com >= 30 pares)", um("""
                SELECT count(*) FROM dw.fact_tendencia_atributo
                WHERE abs(intensidade - unidades_fidelizadas_ativas::float / nullif(pares_ativos, 0)) > 1e-12
                   OR cobertura_suficiente <> (pares_ativos >= 30)"""), 0)
            verificar("3. tendência: nada posterior à data de referência", um("""
                SELECT count(*) FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key)
                WHERE d.data + 7 > CAST(:r AS date)""", r=ref), 0)
            verificar("3. tendência: alertas (normal, queda, subida)", tuple(todos("""
                SELECT count(*) FILTER (WHERE alerta = 'normal'), count(*) FILTER (WHERE alerta = 'queda_anomala'),
                       count(*) FILTER (WHERE alerta = 'subida_anomala') FROM dw.fact_tendencia_atributo""")[0]),
                      (3_583, 115, 77))

            # ---- deteção precoce
            verificar("4. ml.variaveis_produto_d14: produtos, com alvo conhecido", tuple(todos(
                "SELECT count(*), count(alvo_d14_d84) FROM ml.variaveis_produto_d14")[0]), (5_577, 5_575))
            verificar("4. variáveis: data máxima usada < origem", um(
                "SELECT count(*) FROM ml.variaveis_produto_d14 WHERE data_max_informacao >= data_origem"), 0)
            verificar("4. fact_previsao: previsões por modelo (nível produto)", dict(todos("""
                SELECT m.codigo, count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                WHERE m.nivel = 'produto' AND f.atributo_key = -2 GROUP BY 1""")), {m: 1_887 for m in MODELOS})
            verificar("4. fact_previsao: órfãos ou datas incoerentes", um("""
                SELECT count(*) FROM dw.fact_previsao f
                JOIN dw.dim_data o ON o.data_key = f.data_origem_key JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
                JOIN dw.dim_modelo m ON m.modelo_key = f.modelo_key AND m.nivel = 'produto'
                LEFT JOIN dw.dim_produto p ON p.produto_key = f.produto_key
                WHERE p.produto_key IS NULL OR c.data > o.data OR o.data <> p.data_lancamento_ref + 14"""), 0)
            verificar("4. chaves estrangeiras por validar (dw, ml)", um("""
                SELECT count(*) FROM pg_constraint k JOIN pg_namespace n ON n.oid = k.connamespace
                WHERE k.contype = 'f' AND NOT k.convalidated AND n.nspname IN ('dw', 'ml')"""), 0)

            med = {r[0]: r[1:] for r in todos("""SELECT modelo_codigo, avg(wape), avg(spearman), avg(prec_top10)
                                                FROM ml.avaliacao_deteccao WHERE variante = 'oficial' GROUP BY 1""")}
            m0, m2 = med.get("P_M0"), med.get("P_M2_TALOES")
            verificar("5. revalidação: M2 (talões D1–14) melhor do que M0 nas 3 métricas",
                      bool(m0 and m2 and m2[0] < m0[0] and m2[1] > m0[1] and m2[2] > m0[2]), True)
            verificar("5. sensibilidade: 9 definições de par ativo",
                      um("SELECT count(*) FROM ml.sensibilidade_par_ativo"), 9)
            verificar("execuções da análise presas 'em_curso'", um(
                "SELECT count(*) FROM ctl.execucao WHERE processo = 'analise' AND estado = 'em_curso'"), 0)
            verificar("última execução de cada etapa da análise com sucesso", dict(todos("""
                SELECT DISTINCT ON (etapa) etapa, estado FROM ctl.execucao WHERE processo = 'analise'
                  AND etapa IN ('tendencias', 'deteccao', 'sensibilidade')
                ORDER BY etapa, execucao_id DESC""")), {"deteccao": "sucesso", "sensibilidade": "sucesso", "tendencias": "sucesso"})

            print("Revalidação (médias dos 4 cortes trimestrais de 2019; exploratório: M0 0,449/0,45/0,40, M2 0,396/0,64/0,47):")
            # só as variantes da etapa deteccao: as da experiência de robustez têm a regra sem modelo, sem WAPE
            for variante, codigo, w, s, t in todos("""SELECT variante, modelo_codigo, avg(wape), avg(spearman), avg(prec_top10)
                                                    FROM ml.avaliacao_deteccao
                                                    WHERE variante IN ('oficial', 'lancamento_mais_0')
                                                    GROUP BY 1, 2 ORDER BY 1 DESC, 2"""):
                print(f"  {variante:18s} {codigo:16s} WAPE {w:.3f}  Spearman {s:.3f}  top-10% {t:.3f}")
            print()
    finally:
        dw.dispose()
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
