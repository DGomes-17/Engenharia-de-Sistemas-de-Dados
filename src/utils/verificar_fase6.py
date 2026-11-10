"""Verificação SÓ DE LEITURA do DW depois da Fase 6 (previsão por atributo e avaliação dos modelos).

Corre numa transação READ ONLY: não cria, altera nem apaga nada. Mostra também a comparação de cada modelo
com o sazonal ingénuo (ganho de MAE, IC 95%) por tipo de atributo e horizonte, nos dois períodos de origens.

Uso (a partir da raiz do projeto, com o ambiente virtual ativo):
    python -m src.utils.verificar_fase6

Termina com código 0 se todas as verificações passarem e 1 caso contrário.
"""
from __future__ import annotations

import sys

from sqlalchemy import text

from src.config import carregar_config
from src.utils.bd import criar_engine

resultados: list[tuple[bool, str, str]] = []
MODELOS = ["A_B0_CONST", "A_B0_PURO", "A_ETS", "A_GT", "A_MOMENTUM", "A_MOMENTUM_ACEL", "A_MOMENTUM_GT"]
NIVEL_ATRIBUTO = "m.nivel IN ('categoria', 'cor', 'tecido')"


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
            verificar("1. script 10 aplicado", "10_vistas.sql" in {r[0] for r in todos("SELECT nome FROM ctl.script_sql")}, True)
            refs = dict(todos("SELECT fonte, data_referencia::text FROM ctl.watermark WHERE fonte LIKE 'analise.%'"))
            verificar("1. previsão à mesma referência das tendências",
                      (refs.get("analise.previsao"), refs.get("analise.previsao") == refs.get("analise.tendencias")),
                      ("2020-02-24", True))
            if "analise.previsao" not in refs:
                print("Corra primeiro:  python -m src.main_analise --etapa previsao --data-referencia 2020-02-24")
                return relatorio()

            verificar("2. fact_previsao nível atributo: linhas", um(f"""
                SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) WHERE {NIVEL_ATRIBUTO}"""), 47_446)
            verificar("2. modelos por tipo de atributo", {r[0]: r[1] for r in todos(f"""
                SELECT m.nivel, count(DISTINCT m.codigo) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                WHERE {NIVEL_ATRIBUTO} GROUP BY 1""")}, {"categoria": 7, "cor": 7, "tecido": 7})
            verificar("2. termos com previsões (categoria, cor, tecido)", tuple(r[1] for r in todos(f"""
                SELECT m.nivel, count(DISTINCT f.atributo_key) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                WHERE {NIVEL_ATRIBUTO} GROUP BY 1 ORDER BY 1""")), (22, 10, 22))
            verificar("2. linhas incoerentes (produto, medida, tipo, datas, valor real)", um(f"""
                SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                JOIN dw.dim_atributo a ON a.atributo_key = f.atributo_key
                JOIN dw.dim_data o ON o.data_key = f.data_origem_key JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
                JOIN dw.dim_data i ON i.data_key = f.data_alvo_inicio_key JOIN dw.dim_data e ON e.data_key = f.data_alvo_fim_key
                WHERE {NIVEL_ATRIBUTO} AND (f.produto_key <> -2 OR f.medida <> 'log_intensidade' OR a.tipo <> m.nivel
                   OR i.data <> o.data + 7 * f.horizonte_semanas OR e.data <> i.data + 6 OR c.data > o.data
                   OR e.data >= DATE :r OR f.valor_real IS NULL)""", r=refs["analise.previsao"]), 0)
            verificar("2. valor real = log(intensidade + 0,05) da semana-alvo", um(f"""
                SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                LEFT JOIN dw.fact_tendencia_atributo t ON t.atributo_key = f.atributo_key AND t.data_key = f.data_alvo_inicio_key
                WHERE {NIVEL_ATRIBUTO} AND (t.intensidade IS NULL OR abs(f.valor_real - ln(t.intensidade + 0.05)) > 1e-9)"""), 0)
            verificar("2. nível produto inalterado (5 modelos x 1 887)", um("""
                SELECT count(*) FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
                WHERE m.nivel = 'produto' AND f.produto_key > 0 AND f.medida = 'unidades_fidelizadas'"""), 9_435)
            verificar("3. ml.comparacao_atributo: linhas (3 tipos x 3 h x 7 modelos x 2 períodos)",
                      um("SELECT count(*) FROM ml.comparacao_atributo"), 126)
            verificar("3. vista = métricas em Python (n, MAE, MASE, WAPE, viés, sMAPE, RMSE)", um("""
                SELECT count(*) FROM ml.comparacao_atributo c JOIN dw.vw_avaliacao_modelo v
                  ON v.nivel = c.tipo AND v.modelo_codigo = c.modelo_codigo AND v.horizonte = c.horizonte AND v.periodo = c.periodo
                WHERE v.n = c.n AND abs(v.mae - c.mae) < 1e-9 AND abs(v.mase - c.mase) < 1e-9
                  AND abs(v.wape - c.wape) < 1e-9 AND abs(v.vies - c.vies) < 1e-9
                  AND abs(v.smape - c.smape) < 1e-9 AND abs(v.rmse - c.rmse) < 1e-9"""), 126)
            verificar("3. vista, nível produto = ml.avaliacao_deteccao (oficial)", um("""
                SELECT count(*) FROM dw.vw_avaliacao_modelo v JOIN (
                  SELECT modelo_codigo, avg(wape) w, avg(spearman) s, avg(prec_top10) t, avg(smape) sm, avg(rmse) r
                  FROM ml.avaliacao_deteccao WHERE variante = 'oficial' GROUP BY 1) a USING (modelo_codigo)
                WHERE v.nivel = 'produto' AND abs(v.wape - a.w) < 1e-9 AND abs(v.spearman - a.s) < 1e-9
                  AND abs(v.prec_top10 - a.t) < 1e-9 AND abs(v.smape - a.sm) < 1e-9 AND abs(v.rmse - a.r) < 1e-6"""), 5)
            verificar("4. chaves estrangeiras por validar (dw, ml)", um("""
                SELECT count(*) FROM pg_constraint k JOIN pg_namespace n ON n.oid = k.connamespace
                WHERE k.contype = 'f' AND NOT k.convalidated AND n.nspname IN ('dw', 'ml')"""), 0)
            verificar("4. última execução da etapa previsao com sucesso", um("""
                SELECT estado FROM ctl.execucao WHERE processo = 'analise' AND etapa = 'previsao'
                ORDER BY execucao_id DESC LIMIT 1"""), "sucesso")

            print("Ganho de MAE face ao sazonal ingénuo puro, nas mesmas linhas (IC 95% bootstrap por blocos de origens).")
            print("ATENÇÃO: as origens de 2019 foram usadas na análise exploratória (não é validação independente).")
            for periodo in ("2019", "2019-12-23_a_2020-02"):
                print(f"\n  Período de origens {periodo}:")
                for tipo, codigo, h, n, ganho, inf, sup in todos("""
                        SELECT tipo, modelo_codigo, horizonte, n, ganho_vs_b0_puro, ic95_inf, ic95_sup FROM ml.comparacao_atributo
                        WHERE periodo = :p AND modelo_codigo <> 'A_B0_PURO' ORDER BY tipo, modelo_codigo, horizonte""", p=periodo):
                    ic = f"[{inf:+.3f}; {sup:+.3f}]" if inf is not None else "(sem IC)"
                    print(f"    {tipo:9s} {codigo:16s} h={h}  n={n:4d}  ganho {ganho:+.3f}  {ic}")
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
