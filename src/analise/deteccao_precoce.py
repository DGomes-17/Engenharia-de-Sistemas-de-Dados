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
operacional 2020-01-01 (produtos de 2020, alvo ainda desconhecido). Os modelos do corte operacional são treinados
mesmo sem lançamentos depois do corte (o caso do Visuelle 2.0, que acaba em dezembro de 2019): são os que preveriam
os lançamentos seguintes e os que o RM9 guarda.

Fora da dobra (H-02, emenda ao ADR-0010): o treino é partido em 5 dobras com semente fixa. Cada produto do treino
recebe a codificação calculada nas outras dobras, para não aprender com o próprio alvo; o teste recebe a de todo o
treino. O limiar e o percentil do alerta saem de previsões fora da dobra do treino: modelos treinados (com a
codificação refeita) sem a dobra de cada produto, como se esse produto fosse novo.

Métricas (só produtos com alvo conhecido): WAPE, sMAPE, RMSE (unidades), correlação de Spearman e precisão no
top-10% (D-09: sMAPE e RMSE, ADR-0011).
Alerta: classe 'aceleracao_forte' se a previsão >= percentil 90 das previsões fora da dobra do treino (conhecido
na origem).
"""
from __future__ import annotations

import hashlib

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
COLUNAS_TREINO = {**MODELOS, INGENUO: ["categoria_key"]}   # o ingénuo só aprende a média do alvo por categoria
PERCENTIL_ALERTA = 0.9
K_DOBRAS, SEMENTE_DOBRAS = 5, 0                 # H-02: codificação e limiar fora da dobra
PARAMETROS_HGB = {"max_iter": 300, "learning_rate": 0.05, "random_state": 0}
COLUNAS_PREVISAO = ["modelo_codigo", "produto_key", "data_corte", "data_origem", "data_fim_alvo", "valor_previsto",
                    "valor_real", "percentil_previsto", "classe_alerta"]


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


def metricas(y, yh) -> dict[str, float]:
    """As cinco métricas de um modelo num corte (só produtos com alvo conhecido)."""
    return {"wape": wape(y, yh), "spearman": float(spearmanr(y, yh)[0]), "prec_top10": precisao_top(y, yh),
            "smape": smape(y, yh), "rmse": rmse(y, yh)}


def treino_e_teste(var: pd.DataFrame, corte: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Treino = produtos cujo alvo terminou antes do corte; teste = produtos lançados em [corte, corte + 3 meses)."""
    treino = var[var["alvo_d14_d84"].notna() & (var["data_fim_alvo"] < corte)].copy()
    teste = var[(var["data_lancamento"] >= corte) & (var["data_lancamento"] < corte + pd.DateOffset(months=3))].copy()
    return treino, teste


def _dobras(n: int) -> np.ndarray:
    """Dobra de cada linha do treino (0 a K − 1): partição aleatória com semente fixa (H-02). Uma só dobra se n < 2."""
    k = min(K_DOBRAS, n)
    if k < 2:
        return np.zeros(n, dtype=int)
    return np.random.default_rng(SEMENTE_DOBRAS).permutation(np.arange(n) % k)


def _codificar(treino: pd.DataFrame, outros: list[pd.DataFrame]) -> dict:
    """Codificação dos atributos pela média de log1p(alvo) do treino (in place). Devolve as médias aplicadas a `outros`.

    `outros` recebe a média de todo o treino. No treino, cada linha recebe a média das outras dobras (H-02): com a
    média de todo o treino, a variável de cada produto conteria o seu próprio alvo."""
    y = np.log1p(treino["alvo_d14_d84"].astype("float64")).to_numpy()
    dobras = _dobras(len(treino))
    codificacao = {"media_global": float(y.mean())}
    for papel in ("categoria", "cor", "tecido"):
        chave = treino[f"{papel}_key"].to_numpy()
        media = pd.Series(y).groupby(chave).mean()
        codificacao[papel] = media
        for df in outros:
            df[f"te_{papel}"] = df[f"{papel}_key"].map(media).fillna(y.mean())
        te = media.reindex(chave).to_numpy(copy=True)              # uma só dobra: média de todo o treino
        if len(np.unique(dobras)) > 1:
            for d in np.unique(dobras):
                fora = dobras != d
                m = pd.Series(y[fora]).groupby(chave[fora]).mean()
                te[~fora] = pd.Series(chave[~fora]).map(m).fillna(y[fora].mean()).to_numpy()
        treino[f"te_{papel}"] = te
    return codificacao


def _ajustar(treino: pd.DataFrame, alvos: list[pd.DataFrame]) -> tuple[dict[str, list[np.ndarray]], dict]:
    """Codifica os atributos, treina os modelos em `treino` e prevê cada tabela de `alvos` (unidades).

    Devolve (previsões por modelo, uma por tabela de `alvos`; modelos treinados e codificação)."""
    codificacao = _codificar(treino, alvos)
    ytr = np.log1p(treino["alvo_d14_d84"].astype("float64"))
    previsoes, modelos = {}, {}
    for codigo, cols in MODELOS.items():
        mdl = HistGradientBoostingRegressor(**PARAMETROS_HGB).fit(treino[cols], ytr)
        previsoes[codigo] = [np.expm1(mdl.predict(a[cols])).clip(min=0) for a in alvos]
        modelos[codigo] = mdl
    previsoes[INGENUO] = [np.expm1(a["te_categoria"].to_numpy()) for a in alvos]
    return previsoes, {"modelos": modelos, "codificacao": codificacao}


def previsoes_fora_da_dobra(treino: pd.DataFrame) -> dict[str, np.ndarray]:
    """Previsão de cada produto do treino por modelos treinados sem a sua dobra, com a codificação refeita nessas
    dobras: a referência do limiar P90 e do percentil (H-02). Com menos de 2 produtos, previsões dentro da amostra."""
    dobras = _dobras(len(treino))
    if len(np.unique(dobras)) < 2:
        prev, _ = _ajustar(treino.copy(), [treino.copy()])
        return {codigo: p[0] for codigo, p in prev.items()}
    referencia: dict[str, np.ndarray] = {}
    for d in np.unique(dobras):
        dentro = dobras == d
        prev, _ = _ajustar(treino[~dentro].copy(), [treino[dentro].copy()])
        for codigo, (p,) in prev.items():
            referencia.setdefault(codigo, np.empty(len(treino)))[dentro] = p
    return referencia


def impressao_treino(treino: pd.DataFrame, colunas: list[str]) -> str:
    """SHA-256 da matriz de treino (as colunas e o alvo, pela ordem das linhas): liga um artefacto aos dados (RM9)."""
    colunas = [*colunas, "alvo_d14_d84"]
    h = hashlib.sha256("|".join(colunas).encode("utf-8"))
    h.update(pd.util.hash_pandas_object(treino[colunas], index=False).to_numpy().tobytes())
    return h.hexdigest()


def _impressoes(treino: pd.DataFrame) -> dict[str, str]:
    return {codigo: impressao_treino(treino, cols) for codigo, cols in COLUNAS_TREINO.items()}


def _percentil(referencia: np.ndarray, valores: np.ndarray) -> np.ndarray:
    ordenada = np.sort(referencia)
    return np.searchsorted(ordenada, valores, side="right") / len(ordenada)


def previsoes_por_corte(var: pd.DataFrame, corte: pd.Timestamp, com_alertas: bool = True) -> tuple[pd.DataFrame, dict]:
    """Treina os modelos no corte e prevê a coorte [corte, corte + 3 meses). Devolve (previsões, info).

    Sem alertas (`com_alertas=False`), não calcula as previsões fora da dobra: o percentil e a classe ficam nulos e as
    previsões e as métricas não mudam."""
    treino, teste = treino_e_teste(var, corte)
    if treino.empty or teste.empty:
        return pd.DataFrame(columns=COLUNAS_PREVISAO), {"n_treino": len(treino), "n_teste": len(teste)}
    previsoes, ajuste = _ajustar(treino, [teste])
    referencia = previsoes_fora_da_dobra(treino) if com_alertas else {}
    linhas, limiares = [], {}
    for codigo, (prev,) in previsoes.items():
        if com_alertas:
            limiares[codigo] = float(np.quantile(referencia[codigo], PERCENTIL_ALERTA))
            percentil = _percentil(referencia[codigo], prev)
            classe = np.where(prev >= limiares[codigo], "aceleracao_forte", "sem_alerta")
        else:
            percentil, classe = np.full(len(prev), np.nan), None
        linhas.append(pd.DataFrame({
            "modelo_codigo": codigo, "produto_key": teste["produto_key"].to_numpy(), "data_corte": corte,
            "data_origem": teste["data_origem"].to_numpy(), "data_fim_alvo": teste["data_fim_alvo"].to_numpy(),
            "valor_previsto": prev, "valor_real": teste["alvo_d14_d84"].astype("float64").to_numpy(),
            "percentil_previsto": percentil, "classe_alerta": classe}))
    info = {"n_treino": len(treino), "n_teste": len(teste), "limiares": limiares, "fora_da_dobra": referencia,
            "sha256_treino": _impressoes(treino), **ajuste}
    return pd.concat(linhas, ignore_index=True), info


def ajuste_sem_teste(var: pd.DataFrame, corte: pd.Timestamp) -> dict:
    """Modelos, codificação e limiares do corte quando ainda não há lançamentos a prever (RM9).

    Treina com todo o treino do corte, como `previsoes_por_corte`, e tira os limiares das previsões fora da dobra
    (H-02). Devolve {} se o treino estiver vazio."""
    treino, _ = treino_e_teste(var, corte)
    if treino.empty:
        return {}
    _, ajuste = _ajustar(treino, [])
    referencia = previsoes_fora_da_dobra(treino)
    limiares = {codigo: float(np.quantile(p, PERCENTIL_ALERTA)) for codigo, p in referencia.items()}
    return {"n_treino": len(treino), "n_teste": 0, "limiares": limiares, "fora_da_dobra": referencia,
            "sha256_treino": _impressoes(treino), **ajuste}


def avaliar(var: pd.DataFrame, cortes=CORTES_AVALIACAO, operacional: bool = True, com_alertas: bool = True,
            ajustes: dict | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Previsões de todos os cortes e métricas por modelo x corte (só cortes de avaliação, alvo conhecido).

    Se `ajustes` for um dicionário, guarda nele a informação de cada corte (modelos treinados, codificação, limiares,
    previsões fora da dobra e SHA-256 da matriz de treino), para os artefactos do RM9."""
    previsoes, linhas = [], []
    todos = list(cortes) + ([CORTE_OPERACIONAL] if operacional else [])
    for corte in todos:
        prev, info = previsoes_por_corte(var, corte, com_alertas)
        if prev.empty:
            if ajustes is not None and operacional and com_alertas and corte == CORTE_OPERACIONAL:
                info = ajuste_sem_teste(var, corte)      # sem lançamentos depois do corte, o modelo fica guardado
                if info:
                    ajustes[corte] = info
            continue
        if ajustes is not None:
            ajustes[corte] = info
        previsoes.append(prev)
        if corte == CORTE_OPERACIONAL and operacional:
            continue
        for codigo, g in prev.groupby("modelo_codigo"):
            g = g[g["valor_real"].notna()]
            if len(g) < MIN_TESTE:
                continue
            linhas.append({"modelo_codigo": codigo, "data_corte": corte.date(), "n_treino": info["n_treino"],
                           "n_teste": len(g), **metricas(g["valor_real"].to_numpy(), g["valor_previsto"].to_numpy())})
    prev = pd.concat(previsoes, ignore_index=True) if previsoes else pd.DataFrame(columns=COLUNAS_PREVISAO)
    return prev, pd.DataFrame(linhas)
