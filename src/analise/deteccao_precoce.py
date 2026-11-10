"""Deteção precoce por produto (D+14): modelos, origem móvel e métricas — Fase 5.

Modelos do catálogo (src/analise/catalogo_modelos.py, nível produto):
  P_INGENUO_CAT   média de log1p(alvo) da categoria no treino
  P_M0            HistGradientBoosting: atributos (codificação pela média, só treino), mês, lojas abastecidas,
                  stock reposto antes da origem
  P_M1_GT         P_M0 + Google Trends dos 3 atributos (nível e variação homóloga; semanas já terminadas)
  P_M2_TALOES     P_M0 + talões D1–7 e D8–14, lojas com venda, aceleração, venda por loja, venda sobre stock
  P_M3_TALOES_GT  P_M2 + variáveis do P_M1
Mesma configuração da análise exploratória (teste 2a): alvo log1p, max_iter=300, learning_rate=0.05,
random_state=0 — resultados determinísticos (reexecutar dá as mesmas previsões).

Origem móvel (C1): para cada corte T, treino = produtos cujo alvo terminou ANTES de T; teste = produtos
lançados em [T, T + 3 meses) com origem <= data de referência. A codificação dos atributos e o limiar do
alerta usam só o treino. Cortes de avaliação: trimestres de 2019 (como na análise exploratória); corte
operacional 2020-01-01 (produtos de 2020, alvo ainda desconhecido).

Métricas (só produtos com alvo conhecido): WAPE, sMAPE, RMSE (unidades), correlação de Spearman e precisão no
top-10% (D-09: sMAPE e RMSE, ADR-0011).
Alerta: classe 'aceleracao_forte' se a previsão >= percentil 90 das previsões do treino (conhecido na origem).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor

CORTES_AVALIACAO = pd.to_datetime(["2019-01-01", "2019-04-01", "2019-07-01", "2019-10-01"])
CORTE_OPERACIONAL = pd.Timestamp("2020-01-01")
MIN_TESTE = 50
BASE = ["lojas_abastecidas", "stock_inicial", "mes", "te_categoria", "te_cor", "te_tecido"]
GT = [f"gt_{a}_{k}" for a in ("categoria", "cor", "tecido") for k in ("nivel", "homologo")]
TAL = ["tal_d1_7", "tal_d8_14", "lojas_com_venda", "aceleracao", "tal_por_loja", "venda_sobre_stock"]
MODELOS = {"P_M0": BASE, "P_M1_GT": BASE + GT, "P_M2_TALOES": BASE + TAL, "P_M3_TALOES_GT": BASE + TAL + GT}
INGENUO = "P_INGENUO_CAT"
PERCENTIL_ALERTA = 0.9


def wape(y, yh) -> float:
    return float(np.abs(y - yh).sum() / y.sum())


def smape(y, yh) -> float:
    """Média de 2|ŷ − y| / (|y| + |ŷ|), entre 0 e 2. Um termo com y = ŷ = 0 vale 0 (previsão exata)."""
    y, yh = np.asarray(y, dtype="float64"), np.asarray(yh, dtype="float64")
    soma = np.abs(y) + np.abs(yh)
    termo = np.divide(2 * np.abs(yh - y), soma, out=np.zeros_like(soma), where=soma > 0)
    return float(termo.mean())


def rmse(y, yh) -> float:
    """Raiz do erro quadrático médio, nas unidades da série (pesa mais os erros grandes do que o MAE)."""
    y, yh = np.asarray(y, dtype="float64"), np.asarray(yh, dtype="float64")
    return float(np.sqrt(np.mean((yh - y) ** 2)))


def precisao_top(y, yh, q: float = 0.9) -> float:
    real, prev = y >= np.quantile(y, q), yh >= np.quantile(yh, q)
    return float((real & prev).sum() / prev.sum())


def _codificar(treino: pd.DataFrame, outros: list[pd.DataFrame]) -> None:
    """Codificação dos atributos pela média de log1p(alvo) do TREINO (in place)."""
    y = np.log1p(treino["alvo_d14_d84"].astype("float64"))
    for papel in ("categoria", "cor", "tecido"):
        media = y.groupby(treino[f"{papel}_key"]).mean()
        for df in [treino] + outros:
            df[f"te_{papel}"] = df[f"{papel}_key"].map(media).fillna(y.mean())


def _percentil(referencia: np.ndarray, valores: np.ndarray) -> np.ndarray:
    ordenada = np.sort(referencia)
    return np.searchsorted(ordenada, valores, side="right") / len(ordenada)


def previsoes_por_corte(var: pd.DataFrame, corte: pd.Timestamp) -> tuple[pd.DataFrame, dict]:
    """Treina os modelos no corte e prevê a coorte [corte, corte + 3 meses). Devolve (previsões, info)."""
    treino = var[var["alvo_d14_d84"].notna() & (var["data_fim_alvo"] < corte)].copy()
    teste = var[(var["data_lancamento"] >= corte) & (var["data_lancamento"] < corte + pd.DateOffset(months=3))].copy()
    if treino.empty or teste.empty:
        return pd.DataFrame(), {"n_treino": len(treino), "n_teste": len(teste)}
    _codificar(treino, [teste])
    ytr = np.log1p(treino["alvo_d14_d84"].astype("float64"))
    saida = []
    for codigo, cols in MODELOS.items():
        mdl = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0)
        mdl.fit(treino[cols], ytr)
        prev_treino = np.expm1(mdl.predict(treino[cols])).clip(min=0)
        prev = np.expm1(mdl.predict(teste[cols])).clip(min=0)
        saida.append((codigo, prev_treino, prev))
    saida.append((INGENUO, np.expm1(treino["te_categoria"].to_numpy()), np.expm1(teste["te_categoria"].to_numpy())))
    linhas = []
    for codigo, prev_treino, prev in saida:
        limiar = np.quantile(prev_treino, PERCENTIL_ALERTA)
        linhas.append(pd.DataFrame({
            "modelo_codigo": codigo, "produto_key": teste["produto_key"].to_numpy(), "data_corte": corte,
            "data_origem": teste["data_origem"].to_numpy(), "data_fim_alvo": teste["data_fim_alvo"].to_numpy(),
            "valor_previsto": prev, "valor_real": teste["alvo_d14_d84"].astype("float64").to_numpy(),
            "percentil_previsto": _percentil(prev_treino, prev),
            "classe_alerta": np.where(prev >= limiar, "aceleracao_forte", "sem_alerta")}))
    return pd.concat(linhas, ignore_index=True), {"n_treino": len(treino), "n_teste": len(teste)}


def avaliar(var: pd.DataFrame, cortes=CORTES_AVALIACAO, operacional: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Previsões de todos os cortes e métricas por modelo x corte (só cortes de avaliação, alvo conhecido)."""
    previsoes, metricas = [], []
    todos = list(cortes) + ([CORTE_OPERACIONAL] if operacional else [])
    for corte in todos:
        prev, info = previsoes_por_corte(var, corte)
        if prev.empty:
            continue
        previsoes.append(prev)
        if corte == CORTE_OPERACIONAL and operacional:
            continue
        for codigo, g in prev.groupby("modelo_codigo"):
            g = g[g["valor_real"].notna()]
            if len(g) < MIN_TESTE:
                continue
            y, yh = g["valor_real"].to_numpy(), g["valor_previsto"].to_numpy()
            metricas.append({"modelo_codigo": codigo, "data_corte": corte.date(), "n_treino": info["n_treino"],
                             "n_teste": len(g), "wape": wape(y, yh), "spearman": float(spearmanr(y, yh)[0]),
                             "prec_top10": precisao_top(y, yh), "smape": smape(y, yh), "rmse": rmse(y, yh)})
    prev = pd.concat(previsoes, ignore_index=True) if previsoes else pd.DataFrame()
    return prev, pd.DataFrame(metricas)
