"""Variáveis de deteção precoce por produto, conhecidas em D+14 — Fase 5.

Função pura `variaveis_d14` (sem acesso a bases). Para cada produto:
  lançamento  = segunda-feira da 1.ª reposição + `desfasamento` dias (base 7; sem reposições: dia da
                1.ª compra) — a mesma regra de dim_produto.data_lancamento_ref (I22, C2)
  origem      = lançamento + 14 dias (momento em que a previsão é feita)
  alvo        = unidades fidelizadas em [origem, origem + 70 dias), todas as lojas; NULL se o período
                ainda não terminou na data de referência ou passa de 2020-02-23 (fim do período de análise)

Só se usa informação anterior à origem (C1):
  talões com dia < origem; semanas de reposição terminadas (semana + 7 <= origem); semanas do Google
  Trends terminadas (semana + 7 <= origem). `data_max_informacao` guarda o dia mais recente usado.
  A escala do Google Trends também: cada termo vem numa escala fixada pela janela toda (uma constante por termo,
  com o máximo em 100 em 80 dos 93 termos com dados), por isso as variáveis são reescaladas ao máximo das semanas
  já terminadas, como numa descarga feita na origem (ADR-0021).
Sem preço, release_date nem pertença ao relatório de vendas (dependem da seleção de sales.csv).
O relatório de vendas não é usado: todas as unidades vêm dos talões de clientes fidelizados.
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

DESFASAMENTO_BASE = 7
DIAS_ORIGEM, DIAS_ALVO = 14, 70
FIM_ANALISE = pd.Timestamp("2020-02-24")      # alvo só até 2020-02-23 (quebra COVID — Q06)
MIN_SEMANAS_GT = 60
D, W = pd.Timedelta(days=1), pd.Timedelta(weeks=1)
PAPEIS = {"categoria": "categoria_key", "cor": "cor_key", "tecido": "tecido_key"}

COLUNAS = ["produto_key", "data_lancamento", "origem_lancamento", "data_origem", "categoria_key", "cor_key",
           "tecido_key", "mes", "lojas_abastecidas", "stock_inicial", "tal_d1_7", "tal_d8_14", "lojas_com_venda",
           "aceleracao", "tal_por_loja", "venda_sobre_stock", "gt_categoria_nivel", "gt_categoria_homologo",
           "gt_cor_nivel", "gt_cor_homologo", "gt_tecido_nivel", "gt_tecido_homologo", "data_max_informacao",
           "data_fim_alvo", "alvo_d14_d84"]


def lancamentos(produtos: pd.DataFrame, desfasamento: int = DESFASAMENTO_BASE) -> pd.DataFrame:
    """produtos: produto_key, primeira_reposicao (segunda-feira; NaT se não houver), primeira_compra (NaT)."""
    p = produtos.copy()
    por_reposicao = p["primeira_reposicao"].notna()
    p["data_lancamento"] = (p["primeira_reposicao"] + pd.Timedelta(days=desfasamento)).where(
        por_reposicao, p["primeira_compra"].dt.normalize())
    p["origem_lancamento"] = np.where(por_reposicao, "reposicao", "primeira_compra")
    return p[p["data_lancamento"].notna()]


def fator_escala_gt(indice: pd.Series) -> pd.Series:
    """100 / máximo do índice até cada semana (inclusive), ou 1 se esse máximo for 0 ou não existir (ADR-0021).

    O Google Trends normaliza cada termo a 100 no máximo da janela descarregada. Multiplicar a semana s por este
    fator dá o valor que uma descarga feita depois de s, só com as semanas até s, teria devolvido."""
    maximo = indice.expanding(min_periods=1).max()
    return (100.0 / maximo).where(maximo > 0, 1.0)


def _gt_por_semana(gt: pd.DataFrame) -> pd.DataFrame:
    """Para cada atributo e semana s: nível (4 semanas vs 52) e variação homóloga, com dados até s.

    Os dois são lineares no índice, por isso multiplicá-los pelo fator de s (escala da descarga em s) dá o mesmo
    que recalculá-los sobre a série normalizada só com as semanas até s (ADR-0021)."""
    linhas = []
    for chave, g in gt.groupby("atributo_key"):
        g = g.set_index("semana")["indice_interesse"].sort_index()
        g = g.reindex(pd.date_range(g.index.min(), g.index.max(), freq="7D"))
        fator = fator_escala_gt(g)
        m4 = g.rolling(4, min_periods=1).mean()
        m52 = g.rolling(52, min_periods=1).mean()
        ok = (np.arange(len(g)) + 1 >= MIN_SEMANAS_GT) & g.rolling(4, min_periods=1).count().gt(0).to_numpy()
        linhas.append(pd.DataFrame({"atributo_key": chave, "semana_gt": g.index,
                                    "nivel": ((m4 - m52) * fator).where(ok).to_numpy(),
                                    "homologo": ((m4 - m4.shift(52)) * fator).where(ok).to_numpy()}))
    return pd.concat(linhas, ignore_index=True) if linhas else \
        pd.DataFrame(columns=["atributo_key", "semana_gt", "nivel", "homologo"])


def variaveis_d14(produtos: pd.DataFrame, reposicoes: pd.DataFrame, compras: pd.DataFrame, gt: pd.DataFrame,
                  ref: date, desfasamento: int = DESFASAMENTO_BASE) -> pd.DataFrame:
    """Uma linha por produto com origem <= ref.

    produtos:   produto_key, categoria_key, cor_key, tecido_key, primeira_reposicao, primeira_compra
    reposicoes: produto_key, loja_key, semana, unidades           (semanas terminadas antes de ref)
    compras:    produto_key, loja_key, dia, unidades              (sem clientes anómalos, dia < ref)
    gt:         atributo_key, semana, indice_interesse            (semanas terminadas antes de ref)
    """
    ref_ts = pd.Timestamp(ref)
    p = lancamentos(produtos, desfasamento)
    p["data_origem"] = p["data_lancamento"] + DIAS_ORIGEM * D
    p = p[p["data_origem"] <= ref_ts].copy()
    p["mes"] = p["data_lancamento"].dt.month
    p["fim_alvo_exclusivo"] = p["data_origem"] + DIAS_ALVO * D
    base = p[["produto_key", "data_lancamento", "data_origem", "fim_alvo_exclusivo"]]

    # ---- distribuição conhecida na origem: semanas de reposição já terminadas
    r = reposicoes.merge(base, on="produto_key")
    r = r[r["semana"] + W <= r["data_origem"]]
    dist = r.groupby("produto_key").agg(lojas_abastecidas=("loja_key", "nunique"), stock_inicial=("unidades", "sum"),
                                        ultima_reposicao=("semana", "max"))
    dist["ultima_reposicao"] = dist["ultima_reposicao"] + 6 * D        # último dia da semana usada

    # ---- talões dos primeiros 14 dias [lançamento, origem)
    c = compras.merge(base, on="produto_key")
    c14 = c[(c["dia"] >= c["data_lancamento"]) & (c["dia"] < c["data_origem"])]
    sem2 = c14["dia"] >= c14["data_lancamento"] + 7 * D
    tal = pd.DataFrame({
        "tal_d1_7": c14[~sem2].groupby("produto_key")["unidades"].sum(),
        "tal_d8_14": c14[sem2].groupby("produto_key")["unidades"].sum(),
        "lojas_com_venda": c14.groupby("produto_key")["loja_key"].nunique(),
        "ultimo_talao": c14.groupby("produto_key")["dia"].max()})

    # ---- alvo [origem, origem + 70): só se o período terminou na referência e antes de FIM_ANALISE
    ca = c[(c["dia"] >= c["data_origem"]) & (c["dia"] < c["fim_alvo_exclusivo"])]
    alvo = ca.groupby("produto_key")["unidades"].sum().rename("alvo_d14_d84")

    p = p.join(dist, on="produto_key").join(tal, on="produto_key").join(alvo, on="produto_key")
    for col in ("lojas_abastecidas", "stock_inicial", "tal_d1_7", "tal_d8_14", "lojas_com_venda"):
        p[col] = p[col].fillna(0).astype("int64")
    conhecido = p["fim_alvo_exclusivo"] <= min(ref_ts, FIM_ANALISE)
    p["alvo_d14_d84"] = p["alvo_d14_d84"].fillna(0).where(conhecido).astype("Int64")
    total = p["tal_d1_7"] + p["tal_d8_14"]
    p["aceleracao"] = np.log1p(p["tal_d8_14"]) - np.log1p(p["tal_d1_7"])
    p["tal_por_loja"] = total / p["lojas_abastecidas"].clip(lower=1)
    p["venda_sobre_stock"] = total / p["stock_inicial"].clip(lower=1)

    # ---- Google Trends dos 3 atributos: última semana terminada antes da origem
    gts = _gt_por_semana(gt)
    p["semana_gt"] = (p["data_origem"] - W).dt.to_period("W-SUN").dt.start_time     # s com s + 7 <= origem
    ultimo_gt = pd.Series(pd.NaT, index=p.index, dtype="datetime64[ns]")
    for papel, coluna in PAPEIS.items():
        m = p[[coluna, "semana_gt"]].merge(gts, left_on=[coluna, "semana_gt"], right_on=["atributo_key", "semana_gt"],
                                           how="left")
        p[f"gt_{papel}_nivel"] = m["nivel"].to_numpy()
        p[f"gt_{papel}_homologo"] = m["homologo"].to_numpy()
        usado = m["nivel"].notna().to_numpy() | m["homologo"].notna().to_numpy()
        ultimo_gt = ultimo_gt.where(~usado, (p["semana_gt"] + 6 * D).astype("datetime64[ns]"))

    p["data_max_informacao"] = pd.concat([p["ultima_reposicao"], p["ultimo_talao"], ultimo_gt], axis=1).max(axis=1)
    p["data_fim_alvo"] = p["fim_alvo_exclusivo"] - D
    return p[COLUNAS].sort_values("produto_key").reset_index(drop=True)
