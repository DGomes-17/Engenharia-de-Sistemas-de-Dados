"""Orquestrador da análise (Fase 5): indicadores de tendência e deteção precoce.

Etapas (cada uma numa ÚNICA transação; registo em ctl.execucao com processo = 'analise'):
  * tendencias     ml.painel_par_semana (par x semana, com zeros) -> dw.fact_tendencia_atributo
                   + persistência dos alertas por atributo em ml.persistencia_alertas (D-03)
  * deteccao       ml.variaveis_produto_d14 -> modelos M0–M3 e ingénuo (origem móvel) -> dw.fact_previsao
                   (nível produto) + métricas em ml.avaliacao_deteccao (variante oficial e lançamento + 0 dias)
                   + alertas e antecedência equivalente em ml.antecedencia_deteccao e ml.curva_espera_deteccao (D-03)
                   + os 4 HistGradientBoosting e o ingénuo do corte operacional em modelos/ (joblib, metadados e
                   registo de versões, RM9)
  * sensibilidade  ml.sensibilidade_par_ativo (definição de par ativo: 0/7/14 dias x 8/12/16 semanas)
  * previsao       (Fase 6) previsões por categoria/cor/tecido a 1, 4 e 8 semanas -> dw.fact_previsao (nível
                   atributo) + comparação emparelhada com o sazonal ingénuo em ml.comparacao_atributo;
                   exige a etapa tendencias à mesma data de referência
  * todas          tendencias + deteccao + sensibilidade + previsao

Controlo (padrão da Fase 3):
  * a data de referência da análise não pode ser posterior à das cargas (todas as fontes têm de estar
    carregadas até ela) nem anterior à da última análise (watermark 'analise.<etapa>');
  * repetir com a mesma data de referência não altera nada (modelos determinísticos; escrita só do que muda);
  * as tabelas ml são regeneradas; os factos são atualizados com INSERT ... ON CONFLICT.

Uso (a partir da raiz do projeto):
    python -m src.main_analise --etapa todas --data-referencia 2020-02-24
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import date

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.analise import artefactos, extracao, painel
from src.analise.avaliacao import escala_mase, metricas
from src.analise.avaliacao_alertas import avaliar_antecedencia, persistencia_por_semana, resumo_persistencia
from src.analise.deteccao_precoce import CORTE_OPERACIONAL, avaliar
from src.analise.previsao import prever
from src.analise.indicadores import calcular_indicadores
from src.analise.variaveis import variaveis_d14
from src.config import Config, carregar_config
from src.etl.loaders import loader
from src.utils import controlo
from src.utils.bd import criar_engine

DATA_REFERENCIA_PADRAO = date(2020, 2, 24)
FONTES_NECESSARIAS = ("origem.compra_cliente", "origem.reposicao", "origem.venda_semanal_relatorio",
                      "gtrends.vis2_gtrends_data")
HORIZONTE_PRODUTO = 10          # semanas: D+14 a D+83


class AnaliseRecusada(RuntimeError):
    """A data de referência não é compatível com o estado do DW (nada foi alterado)."""


def _log(msg: str, t0: float) -> None:
    print(f"[{time.perf_counter() - t0:6.1f}s] {msg}", flush=True)


def _verificar(c: Connection, etapa: str, ref: date) -> None:
    estados = {r[0]: r[1] for r in c.execute(text(
        "SELECT fonte, data_referencia FROM ctl.watermark WHERE fonte = ANY(:f)"), {"f": list(FONTES_NECESSARIAS)})}
    em_falta = [f for f in FONTES_NECESSARIAS if estados.get(f) is None or estados[f] < ref]
    if em_falta:
        raise AnaliseRecusada(f"As fontes {em_falta} ainda não estão carregadas até {ref}: corra primeiro o ETL "
                              "(factos_internos e google_trends) com essa data de referência.")
    anterior = c.execute(text("SELECT data_referencia FROM ctl.watermark WHERE fonte = :f"),
                         {"f": f"analise.{etapa}"}).scalar_one_or_none()
    if anterior is not None and ref < anterior:
        raise AnaliseRecusada(f"analise.{etapa}: a data de referência não pode recuar ({ref} < {anterior}).")
    if etapa == "previsao":                    # a previsão lê fact_tendencia_atributo: tem de estar à mesma data
        tend = c.execute(text("SELECT data_referencia FROM ctl.watermark WHERE fonte = 'analise.tendencias'")).scalar_one_or_none()
        if tend is None or tend < ref:
            raise AnaliseRecusada(f"Corra primeiro a etapa tendencias com a data de referência {ref}.")


def _executar(etapa: str, ref: date, cfg: Config, corpo) -> dict:
    """Envolve uma etapa: verificação prévia, ctl.execucao, transação única, watermark, erros."""
    t0 = time.perf_counter()
    dw = criar_engine(cfg.dw)
    try:
        with dw.connect() as c:
            _verificar(c, etapa, ref)
        execucao_id = controlo.iniciar_execucao(dw, "analise", etapa, "completo", ref,
                                                {"data_referencia": ref.isoformat()})
        try:
            with dw.begin() as c:
                c.execute(text("SELECT pg_advisory_xact_lock(hashtext(:f))"), {"f": f"analise.{etapa}"})
                _verificar(c, etapa, ref)
                resumo, ultima = corpo(c, execucao_id, t0)
                controlo.atualizar_watermark(c, f"analise.{etapa}", ultima, execucao_id, ref)
        except BaseException as erro:          # também as interrupções (ETL-05)
            controlo.registar_falha(dw, execucao_id, etapa, erro)
            raise
        else:                                  # depois do COMMIT: um erro aqui não marca 'falha' o que foi confirmado
            controlo.terminar_execucao(dw, execucao_id, "sucesso", linhas_carregadas=resumo.get("facto"),
                                       mensagem=str(resumo))
            _log(f"{etapa}: concluída (COMMIT)", t0)
            return resumo
    finally:
        dw.dispose()


def _upsert(c: Connection, tabela: str, chave: list[str], colunas: list[str], select: str) -> int:
    atualiza = ", ".join(f"{x} = EXCLUDED.{x}" for x in colunas + ["execucao_id"])
    diferente = f"({', '.join(f'{tabela}.{x}' for x in colunas)}) IS DISTINCT FROM ({', '.join(f'EXCLUDED.{x}' for x in colunas)})"
    return c.execute(text(f"""INSERT INTO {tabela} ({', '.join(chave + colunas + ['execucao_id'])}) {select}
                              ON CONFLICT ({', '.join(chave)}) DO UPDATE SET {atualiza} WHERE {diferente}""")).rowcount


# ====================================================================== tendências
COLUNAS_TENDENCIA = ["pares_ativos", "unidades_fidelizadas_ativas", "cobertura_suficiente", "intensidade",
                     "crescimento_homologo", "momentum_14d", "aceleracao_7d", "residuo_sazonal", "zscore_anomalia",
                     "alerta", "interesse_homologo_gt"]


def _tendencias(ref: date):
    def corpo(c: Connection, execucao_id: int, t0: float):
        c.execute(text("TRUNCATE ml.painel_par_semana"))         # vazia: a carga em massa recria PK, FK e índices no fim
        with loader.carga_em_massa(c, "ml.painel_par_semana", 1, incluir_pk=True):
            n_painel = painel.construir_painel(c, ref)
        _log(f"ml.painel_par_semana: {n_painel:,d} linhas (par x semana ativa, com zeros)", t0)
        ind = calcular_indicadores(painel.semanal_por_atributo(c, ref), painel.diario_por_atributo(c, ref),
                                   extracao.google_trends(c, ref), ref)
        c.execute(text("CREATE TEMP TABLE tmp_tendencia (atributo_key integer, semana date, pares_ativos integer, "
                       "unidades_fidelizadas_ativas integer, cobertura_suficiente boolean, intensidade double precision, "
                       "crescimento_homologo double precision, momentum_14d double precision, aceleracao_7d double precision, "
                       "residuo_sazonal double precision, zscore_anomalia double precision, alerta varchar(14), "
                       "interesse_homologo_gt double precision) ON COMMIT DROP"))
        loader.copiar(c, "tmp_tendencia", ind)
        n = _upsert(c, "dw.fact_tendencia_atributo", ["atributo_key", "data_key"], COLUNAS_TENDENCIA,
                    f"SELECT t.atributo_key, d.data_key, {', '.join('t.' + x for x in COLUNAS_TENDENCIA)}, {execucao_id} "
                    "FROM tmp_tendencia t JOIN dw.dim_data d ON d.data = t.semana")
        alertas = ind["alerta"].value_counts().to_dict()
        _log(f"dw.fact_tendencia_atributo: {len(ind):,d} linhas calculadas, {n:,d} inseridas/alteradas; alertas {alertas}", t0)
        tipos = pd.read_sql(text("SELECT atributo_key, tipo FROM dw.dim_atributo"), c).set_index("atributo_key")["tipo"]
        persistencia = resumo_persistencia(persistencia_por_semana(ind), tipos)
        c.execute(text("DELETE FROM ml.persistencia_alertas"))
        loader.copiar(c, "ml.persistencia_alertas", persistencia.assign(execucao_id=execucao_id))
        print("Persistência dos alertas por atributo (4 semanas seguintes):")
        print(persistencia.round(3).to_string(index=False))
        resumo = {"painel": n_painel, "linhas": len(ind), "facto": n,
                  **{f"alerta_{k}": int(v) for k, v in alertas.items()}}
        return resumo, ind["semana"].max().to_pydatetime() if len(ind) else None
    return corpo


# ====================================================================== deteção precoce
def _deteccao(ref: date):
    def corpo(c: Connection, execucao_id: int, t0: float):
        prods, repo = extracao.produtos(c, ref), extracao.reposicoes(c, ref)
        comp, gtr = extracao.compras_diarias(c, ref), extracao.google_trends(c, ref)
        var = variaveis_d14(prods, repo, comp, gtr, ref)
        c.execute(text("TRUNCATE ml.variaveis_produto_d14"))
        loader.copiar(c, "ml.variaveis_produto_d14", var)
        _log(f"ml.variaveis_produto_d14: {len(var):,d} produtos ({int(var['alvo_d14_d84'].notna().sum()):,d} com alvo conhecido)", t0)

        ajustes: dict = {}
        prev, met = avaliar(var, ajustes=ajustes)
        # a variante do lançamento só serve para as métricas: sem alertas, não precisa das previsões fora da dobra
        _, met0 = avaliar(variaveis_d14(prods, repo, comp, gtr, ref, desfasamento=0), operacional=False,
                          com_alertas=False)
        c.execute(text("DELETE FROM ml.avaliacao_deteccao WHERE variante IN ('oficial', 'lancamento_mais_0')"))   # as outras são da experiência de robustez
        metricas = pd.concat([met.assign(variante="oficial"), met0.assign(variante="lancamento_mais_0")],
                             ignore_index=True)
        if len(metricas):
            loader.copiar(c, "ml.avaliacao_deteccao", metricas.assign(execucao_id=execucao_id)[
                ["variante", "modelo_codigo", "data_corte", "n_treino", "n_teste", "wape", "spearman", "prec_top10",
                 "smape", "rmse", "execucao_id"]])

        n = 0
        if len(prev):
            c.execute(text("CREATE TEMP TABLE tmp_previsao (modelo_codigo varchar(30), produto_key integer, "
                           "data_corte date, data_origem date, data_fim_alvo date, valor_previsto double precision, "
                           "valor_real double precision, percentil_previsto double precision, classe_alerta varchar(20)) "
                           "ON COMMIT DROP"))
            loader.copiar(c, "tmp_previsao", prev[["modelo_codigo", "produto_key", "data_corte", "data_origem",
                                                   "data_fim_alvo", "valor_previsto", "valor_real",
                                                   "percentil_previsto", "classe_alerta"]])
            n = _upsert(c, "dw.fact_previsao",
                        ["modelo_key", "produto_key", "atributo_key", "data_origem_key", "data_alvo_inicio_key"],
                        ["data_corte_treino_key", "data_alvo_fim_key", "horizonte_semanas", "medida", "valor_previsto",
                         "valor_real", "percentil_previsto", "classe_alerta"],
                        f"""SELECT m.modelo_key, t.produto_key, -2, o.data_key, o.data_key, ct.data_key, fa.data_key,
                                   {HORIZONTE_PRODUTO}, 'unidades_fidelizadas', t.valor_previsto, t.valor_real,
                                   t.percentil_previsto, t.classe_alerta, {execucao_id}
                            FROM tmp_previsao t
                            JOIN dw.dim_modelo m ON m.codigo = t.modelo_codigo AND m.nivel = 'produto' AND m.versao = 1
                            JOIN dw.dim_data o  ON o.data = t.data_origem
                            JOIN dw.dim_data ct ON ct.data = t.data_corte
                            JOIN dw.dim_data fa ON fa.data = t.data_fim_alvo""")
        _log(f"dw.fact_previsao (nível produto): {len(prev):,d} previsões, {n:,d} inseridas/alteradas", t0)
        if len(met):
            print(met.groupby("modelo_codigo")[["wape", "spearman", "prec_top10"]].mean().round(3).to_string())
        curva, antecedencia = avaliar_antecedencia(var, prev, comp)
        c.execute(text("DELETE FROM ml.antecedencia_deteccao"))
        c.execute(text("DELETE FROM ml.curva_espera_deteccao"))
        loader.copiar(c, "ml.antecedencia_deteccao", antecedencia.assign(execucao_id=execucao_id))
        loader.copiar(c, "ml.curva_espera_deteccao", curva.assign(execucao_id=execucao_id))
        if len(antecedencia):
            print("Alertas e antecedência equivalente (dias de vendas que a regra sem modelo espera para igualar o modelo):")
            print(antecedencia.round(3).to_string(index=False))
        resumo = {"variaveis": len(var), "previsoes": len(prev), "facto": n, "metricas": len(metricas),
                  "antecedencia": len(antecedencia)}
        if CORTE_OPERACIONAL in ajustes:          # RM9: os modelos do corte operacional ficam guardados, fora do Git
            caminhos = artefactos.guardar_corte(ajustes[CORTE_OPERACIONAL], CORTE_OPERACIONAL, c.engine.url.database,
                                                ref, execucao_id)
            resumo["artefactos"] = [caminho.name for caminho in caminhos]
            _log(f"{len(caminhos)} modelos do corte operacional guardados em modelos/ "
                 f"(registo de versões em modelos/{artefactos.REGISTO})", t0)
        return resumo, var["data_origem"].max().to_pydatetime() if len(var) else None
    return corpo


# ====================================================================== sensibilidade do par ativo
def _sensibilidade(ref: date):
    def corpo(c: Connection, execucao_id: int, t0: float):
        s = painel.sensibilidade(c, ref)
        c.execute(text("DELETE FROM ml.sensibilidade_par_ativo"))
        loader.copiar(c, "ml.sensibilidade_par_ativo", s.assign(execucao_id=execucao_id))
        print(s.round(3).to_string(index=False))
        return {"configuracoes": len(s)}, None
    return corpo


# ====================================================================== previsão por atributo (Fase 6)
def _previsao(ref: date):
    def corpo(c: Connection, execucao_id: int, t0: float):
        tend = pd.read_sql(text("""
            SELECT t.atributo_key, a.tipo, d.data AS semana, t.intensidade, t.momentum_14d, t.aceleracao_7d,
                   t.interesse_homologo_gt
            FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key)
            JOIN dw.dim_data d USING (data_key) WHERE d.data + 7 <= :ref"""), c, params={"ref": ref})
        tend["semana"] = pd.to_datetime(tend["semana"])
        prev = prever(tend)
        _log(f"previsões por atributo: {len(prev):,d} (termo x origem x horizonte x modelo)", t0)
        met = metricas(prev, escala_mase(tend))
        c.execute(text("DELETE FROM ml.comparacao_atributo"))
        loader.copiar(c, "ml.comparacao_atributo", met.assign(execucao_id=execucao_id))
        c.execute(text("CREATE TEMP TABLE tmp_prev_atr (tipo varchar(10), modelo_codigo varchar(30), atributo_key integer, "
                       "horizonte smallint, origem date, corte date, alvo date, valor_previsto double precision, "
                       "valor_real double precision) ON COMMIT DROP"))
        loader.copiar(c, "tmp_prev_atr", prev.rename(columns={"previsto": "valor_previsto", "y": "valor_real"})[
            ["tipo", "modelo_codigo", "atributo_key", "horizonte", "origem", "corte", "alvo", "valor_previsto", "valor_real"]])
        n = _upsert(c, "dw.fact_previsao",
                    ["modelo_key", "produto_key", "atributo_key", "data_origem_key", "data_alvo_inicio_key"],
                    ["data_corte_treino_key", "data_alvo_fim_key", "horizonte_semanas", "medida", "valor_previsto",
                     "valor_real", "percentil_previsto", "classe_alerta"],
                    f"""SELECT m.modelo_key, -2, t.atributo_key, o.data_key, a.data_key, ct.data_key, fa.data_key,
                               t.horizonte, 'log_intensidade', t.valor_previsto, t.valor_real, NULL::float, NULL, {execucao_id}
                        FROM tmp_prev_atr t
                        JOIN dw.dim_modelo m ON m.codigo = t.modelo_codigo AND m.nivel = t.tipo AND m.versao = 1
                        JOIN dw.dim_data o  ON o.data = t.origem
                        JOIN dw.dim_data ct ON ct.data = t.corte
                        JOIN dw.dim_data a  ON a.data = t.alvo
                        JOIN dw.dim_data fa ON fa.data = t.alvo + 6""")
        _log(f"dw.fact_previsao (nível atributo): {n:,d} inseridas/alteradas", t0)
        m19 = met[met["periodo"] == "2019"].pivot_table(index=["tipo", "modelo_codigo"], columns="horizonte",
                                                         values="ganho_vs_b0_puro")
        print("Ganho de MAE face ao sazonal ingénuo puro (origens de 2019):")
        print(m19.round(3).to_string())
        return {"previsoes": len(prev), "facto": n, "comparacoes": len(met)}, prev["origem"].max().to_pydatetime()
    return corpo


ETAPAS = {"tendencias": _tendencias, "deteccao": _deteccao, "sensibilidade": _sensibilidade, "previsao": _previsao}


def executar(etapa: str, ref: date, cfg: Config | None = None) -> dict:
    cfg = cfg or carregar_config()
    if etapa == "todas":
        return {e: executar(e, ref, cfg) for e in ETAPAS}
    return _executar(etapa, ref, cfg, ETAPAS[etapa](ref))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Análise do projeto Visuelle (Fase 5: tendências e deteção precoce; Fase 6: previsão por atributo).")
    parser.add_argument("--etapa", choices=sorted(ETAPAS) + ["todas"], required=True)
    parser.add_argument("--data-referencia", type=date.fromisoformat, default=DATA_REFERENCIA_PADRAO)
    args = parser.parse_args(argv)
    try:
        resumo = executar(args.etapa, args.data_referencia)
    except AnaliseRecusada as erro:
        print(f"ANÁLISE RECUSADA: {erro}")
        return 2
    print("\nResumo:", resumo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
