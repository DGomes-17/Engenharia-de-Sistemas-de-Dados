"""Fase 9 — experiência isolada: as reviews da Amazon melhoram a previsão da procura por atributo? (ADR-0019)

Sinal r1 = variação homóloga da quota de reviews do atributo (n_reviews / n_reviews_vestuario_semana), com a
mesma construção de interesse_homologo_gt: média das últimas 4 semanas menos as mesmas 4 semanas do ano anterior.
A quota normaliza o crescimento da própria plataforma. Só usa semanas terminadas: a linha da semana s usa
reviews de semanas <= s (terminadas em s + 7), e a previsão na origem t usa a linha da semana t - 7 (regra C1).

Modelos (mesmos termos, origens e horizontes da Fase 6; sem previsão quando falta o sinal, como no Google Trends):
  A_MOMENTUM      referência da Fase 6 (sazonal ingénuo + momentum dos talões)
  A_REV           ŷ = y[t+h-52] + a + b·r1
  A_MOMENTUM_REV  ŷ = y[t+h-52] + a + b·momentum_14d + c·r1
  A_MOMENTUM_AMOSTRA_REV  o A_MOMENTUM só nas linhas em que o A_MOMENTUM_REV tem previsão (mesma amostra)
Comparação emparelhada com o sazonal ingénuo puro (avaliacao.metricas: bootstrap em blocos, semente fixa).
Resultado em ml.comparacao_reviews. Não altera dim_modelo, fact_previsao nem ml.comparacao_atributo: as reviews
só entram nos modelos de produção se houver ganho e com uma decisão nova.

Uso (a partir da raiz do projeto, depois da etapa reviews do ETL e da análise da Fase 6):
    python -m src.analise.experiencia_reviews --data-referencia 2020-02-24
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import date

import pandas as pd
from sqlalchemy import text

from src.analise.avaliacao import escala_mase, metricas
from src.analise.previsao import prever
from src.config import Config, carregar_config
from src.etl.loaders import loader
from src.utils import controlo
from src.utils.bd import criar_engine

SINAIS_REVIEWS = {"A_MOMENTUM": ["s2"], "A_REV": ["r1"], "A_MOMENTUM_REV": ["s2", "r1"]}
OBRIGATORIOS_REVIEWS = {"A_REV": "r1", "A_MOMENTUM_REV": "r1"}
COLUNA = "opiniao_homologa_rev"
CHAVE = ["tipo", "horizonte", "periodo", "atributo_key", "origem"]
MESMA_AMOSTRA = "A_MOMENTUM_AMOSTRA_REV"


def sinal_reviews(opiniao: pd.DataFrame) -> pd.DataFrame:
    """opiniao: atributo_key, semana, quota (semanas terminadas) -> atributo_key, semana, opiniao_homologa_rev.

    Semana sem reviews do atributo = quota 0 (é um valor observado: houve reviews de vestuário nessa semana)."""
    if opiniao.empty:
        return pd.DataFrame(columns=["atributo_key", "semana", COLUNA])
    idx = pd.date_range(opiniao["semana"].min(), opiniao["semana"].max(), freq="7D")
    linhas = []
    for chave, g in opiniao.groupby("atributo_key"):
        quota = g.set_index("semana")["quota"].reindex(idx, fill_value=0.0)
        media4 = quota.rolling(4, min_periods=4).mean()
        linhas.append(pd.DataFrame({"atributo_key": chave, "semana": idx,
                                    COLUNA: (media4 - media4.shift(52)).to_numpy()}))
    return pd.concat(linhas, ignore_index=True)


def dados(c, ref: date) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Painel da Fase 5 (mesma consulta da previsão) com o sinal das reviews acrescentado."""
    tend = pd.read_sql(text("""
        SELECT t.atributo_key, a.tipo, d.data AS semana, t.intensidade, t.momentum_14d, t.aceleracao_7d,
               t.interesse_homologo_gt
        FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key)
        JOIN dw.dim_data d USING (data_key) WHERE d.data + 7 <= :ref"""), c, params={"ref": ref})
    opiniao = pd.read_sql(text("""
        SELECT f.atributo_key, d.data AS semana, f.n_reviews::float / f.n_reviews_vestuario_semana AS quota
        FROM dw.fact_opiniao_atributo f JOIN dw.dim_data d USING (data_key) WHERE d.data + 7 <= :ref"""),
        c, params={"ref": ref})
    for df in (tend, opiniao):
        df["semana"] = pd.to_datetime(df["semana"])
    sinal = sinal_reviews(opiniao)
    return tend.merge(sinal, on=["atributo_key", "semana"], how="left"), opiniao


def comparar(tend: pd.DataFrame) -> pd.DataFrame:
    prev = prever(tend, com_ets=False, sinais=SINAIS_REVIEWS, obrigatorios=OBRIGATORIOS_REVIEWS,
                  extra={"r1": COLUNA})
    # sem sinal não há previsão: para comparar o A_MOMENTUM_REV com o A_MOMENTUM, avalia-se este nas mesmas linhas
    com_sinal = prev.loc[(prev["modelo_codigo"] == "A_MOMENTUM_REV") & prev["previsto"].notna(), CHAVE]
    mesma = prev[prev["modelo_codigo"] == "A_MOMENTUM"].merge(com_sinal, on=CHAVE)
    prev = pd.concat([prev, mesma.assign(modelo_codigo=MESMA_AMOSTRA)], ignore_index=True)
    return metricas(prev, escala_mase(tend))


def executar(ref: date, cfg: Config | None = None) -> pd.DataFrame:
    t0 = time.perf_counter()
    cfg = cfg or carregar_config()
    dw = criar_engine(cfg.dw)
    execucao_id = controlo.iniciar_execucao(dw, "analise", "experiencia_reviews", "completo", ref,
                                            {"data_referencia": ref.isoformat()})
    try:
        with dw.begin() as c:
            tend, opiniao = dados(c, ref)
            if opiniao.empty:
                raise RuntimeError("dw.fact_opiniao_atributo vazio: corra primeiro a etapa reviews do ETL")
            met = comparar(tend)
            c.execute(text("DELETE FROM ml.comparacao_reviews"))
            loader.copiar(c, "ml.comparacao_reviews", met.assign(execucao_id=execucao_id))
        controlo.terminar_execucao(dw, execucao_id, "sucesso", linhas_carregadas=len(met),
                                   mensagem=f"{len(met)} comparações em {time.perf_counter() - t0:.0f} s")
        return met
    except Exception as erro:
        controlo.registar_erro(dw, execucao_id, "experiencia_reviews", erro)
        controlo.terminar_execucao(dw, execucao_id, "falha", mensagem=str(erro)[:500])
        raise
    finally:
        dw.dispose()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Experiência: valor preditivo das reviews da Amazon (Fase 9).")
    parser.add_argument("--data-referencia", type=date.fromisoformat, default=date(2020, 2, 24))
    args = parser.parse_args(argv)
    met = executar(args.data_referencia)
    m19 = met[met["periodo"] == "2019"]
    tabela = m19.assign(ganho=[f"{g:+.3f} [{i:+.3f}; {s:+.3f}]" if pd.notna(i) else f"{g:+.3f}"
                               for g, i, s in zip(m19["ganho_vs_b0_puro"], m19["ic95_inf"], m19["ic95_sup"])])
    print("Ganho de MAE face ao sazonal ingénuo puro, origens de 2019 (IC 95%):")
    print(tabela.pivot_table(index=["tipo", "modelo_codigo"], columns="horizonte", values="ganho",
                             aggfunc="first").to_string())
    print("\nLinhas comparadas (n) por modelo:", m19.groupby("modelo_codigo")["n"].sum().to_dict())
    return 0


if __name__ == "__main__":
    sys.exit(main())
