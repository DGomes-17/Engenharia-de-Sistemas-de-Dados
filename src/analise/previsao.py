"""Previsão da procura por atributo (categoria, cor, tecido) — Fase 6.

Alvo: y = log(intensidade + 0,05) na semana que começa h semanas depois da origem (h = 1, 4, 8), com
intensidade = unidades dos talões de clientes fidelizados / pares ativos (dw.fact_tendencia_atributo).
Convenção (igual à análise exploratória, testes 2b/4): origem t = segunda-feira; a última semana observada
é a que começou em t - 7; o alvo é a semana que começa em t + 7h.

Informação permitida na origem t (C1): y de semanas terminadas (<= t - 7) e os sinais da linha da semana
t - 7 em fact_tendencia_atributo, que só usam dados anteriores a t (testado na Fase 5).

Modelos do catálogo (dim_modelo, níveis categoria/cor/tecido):
  A_B0_PURO        ŷ = y[t+h-52]                                   (sazonal ingénuo, sem parâmetros)
  A_B0_CONST       ŷ = y[t+h-52] + a
  A_ETS            Holt-Winters aditivo (sazonalidade 52) sobre a própria série; só se aplicável (§ETS)
  A_MOMENTUM       ŷ = y[t+h-52] + a + b·momentum_14d
  A_MOMENTUM_ACEL  + c·aceleracao_7d
  A_GT             ŷ = y[t+h-52] + a + b·interesse_homologo_gt
  A_MOMENTUM_GT    momentum_14d + interesse_homologo_gt
Regressões: OLS em janela expansiva, reajustadas no início de cada mês (corte) só com pares origem/alvo
cujo alvo já terminou no corte; sinais padronizados por termo com o desvio-padrão das origens anteriores ao
início do teste.
Sinais em falta no teste valem 0 (como na análise exploratória), exceto o Google Trends: sem índice
disponível na origem (depois de 2019-12-16) os modelos com GT não fazem previsão.

Amostra (decidida a priori, sem dados do período de teste): termos com intensidade em mais de 50% das
semanas ANTERIORES ao início do teste e com série do Google Trends disponível antes dele (os mesmos termos
para todos os modelos, para a comparação ser justa).

Início do teste (`inicio_teste`): decide a seleção dos termos, a padronização, as origens avaliadas e, com
`periodos`, o rótulo do período. Por omissão, 2019-01-07 (origens de 2019, como na análise exploratória); a
experiência das origens de 2018 (E24) usa outro valor sem mudar mais nada.

ETS: aplicável a um termo numa origem se as últimas >= 104 semanas observadas forem contíguas (sem
lacunas de cobertura). Reajustado em cada origem (corte = origem), inicialização 'estimated' (predefinição
do statsmodels). NOTA DE VALIDADE: a inicialização foi comparada com a 'heuristic' nos dados de 2019 antes
de ser fixada; ambas ficam piores do que o sazonal ingénuo, pelo que a conclusão não depende da escolha.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

W = pd.Timedelta(weeks=1)
HORIZONTES = (1, 4, 8)
EPS = 0.05
INICIO_ORIGENS = pd.Timestamp("2017-12-04")      # 1.ª origem com y[t+h-52] disponível para todos os h
INICIO_TESTE = pd.Timestamp("2019-01-07")        # avaliação: origens de 2019 (como na análise exploratória)
FIM_TESTE_EXPLORATORIO = pd.Timestamp("2019-12-16")
# rótulo de cada origem de teste: (última origem do período, rótulo), por ordem; o último período não tem limite
PERIODOS = ((FIM_TESTE_EXPLORATORIO, "2019"), (None, "2019-12-23_a_2020-02"))
MIN_ETS = 104
SINAIS = {"A_MOMENTUM": ["s2"], "A_MOMENTUM_ACEL": ["s2", "s3"], "A_GT": ["g1"], "A_MOMENTUM_GT": ["s2", "g1"]}
COM_GT = {"A_GT", "A_MOMENTUM_GT"}
MODELOS = ["A_B0_PURO", "A_B0_CONST", "A_ETS"] + list(SINAIS)
COLUNAS_SINAIS = {"s2": "momentum_14d", "s3": "aceleracao_7d", "g1": "interesse_homologo_gt"}
# sinal sem o qual o modelo não faz previsão (sem índice na origem, como o Google Trends depois de 2019-12-16)
OBRIGATORIOS = {codigo: "g1" for codigo in COM_GT}


def series(tendencia: pd.DataFrame, extra: dict[str, str] | None = None) -> dict[str, dict[str, pd.DataFrame]]:
    """Por tipo de atributo: matrizes semana x termo de y, momentum, aceleração e GT (índice contínuo).

    `extra` acrescenta sinais {nome: coluna de `tendencia`} (ex.: a experiência das reviews da Fase 9)."""
    t = tendencia.copy()
    t["y"] = np.log(t["intensidade"] + EPS)
    colunas = COLUNAS_SINAIS | (extra or {})
    out = {}
    for tipo, g in t.groupby("tipo"):
        idx = pd.date_range(g["semana"].min(), g["semana"].max(), freq="7D")
        piv = lambda col: g.pivot(index="semana", columns="atributo_key", values=col).reindex(idx)
        out[tipo] = {"y": piv("y"), **{nome: piv(coluna) for nome, coluna in colunas.items()}}
    return out


def selecionar_termos(m: dict[str, pd.DataFrame], inicio_teste: pd.Timestamp = INICIO_TESTE) -> list[int]:
    """Termos com cobertura > 50% e GT disponível, avaliados SÓ com semanas anteriores ao início do teste."""
    y = m["y"].loc[:inicio_teste - W]
    g = m["g1"].loc[:inicio_teste - W]
    return [k for k in y.columns if y[k].notna().mean() > 0.5 and g[k].notna().any()]


def tabela_origens(m: dict[str, pd.DataFrame], termos: list[int], h: int,
                   inicio_teste: pd.Timestamp = INICIO_TESTE) -> pd.DataFrame:
    """Uma linha por termo x origem: alvo, y real, sazonal ingénuo e sinais (linha da semana t - 7)."""
    y, ultimo = m["y"], m["y"].index.max()
    sinais = [s for s in m if s != "y"]
    linhas = []
    for t in pd.date_range(INICIO_ORIGENS, ultimo, freq="7D"):
        alvo = t + h * W
        if alvo > ultimo:
            break
        linhas.append(pd.DataFrame({
            "atributo_key": termos, "origem": t, "alvo": alvo,
            "y": y.loc[alvo, termos].to_numpy(), "y_naive": y.reindex([alvo - 52 * W])[termos].to_numpy()[0],
            **{s: m[s].reindex([t - W])[termos].to_numpy()[0] for s in sinais}}))
    d = pd.concat(linhas, ignore_index=True).dropna(subset=["y", "y_naive"])
    treino_inicial = d["origem"] < inicio_teste                    # padronização só com o período de treino
    for s in sinais:
        sd = d[treino_inicial].groupby("atributo_key")[s].std()
        d[s + "_z"] = d[s] / d["atributo_key"].map(sd).replace(0, np.nan)
    return d.reset_index(drop=True)


def _regressoes(d: pd.DataFrame, sinais: dict[str, list[str]] = SINAIS,
                obrigatorios: dict[str, str] = OBRIGATORIOS, inicio_teste: pd.Timestamp = INICIO_TESTE) -> pd.DataFrame:
    """Previsões dos modelos de regressão e do B0 (puro e com constante), reajuste mensal."""
    teste = d[d["origem"] >= inicio_teste]
    saida = [teste.assign(modelo_codigo="A_B0_PURO", previsto=teste["y_naive"], corte=teste["origem"])]
    for _, bloco in teste.groupby(teste["origem"].dt.to_period("M")):
        corte = bloco["origem"].min()
        treino = d[d["alvo"] < corte]                              # alvo já terminado no corte
        modelos = {"A_B0_CONST": []} | {k: [c + "_z" for c in v] for k, v in sinais.items()}
        for codigo, cols in modelos.items():
            tr = treino.dropna(subset=cols)
            X = np.column_stack([np.ones(len(tr))] + [tr[c] for c in cols])
            coef = np.linalg.lstsq(X, tr["y"] - tr["y_naive"], rcond=None)[0]
            b = bloco
            if codigo in obrigatorios:
                b = bloco[bloco[obrigatorios[codigo]].notna()]     # sem o sinal na origem: sem previsão
            Xb = np.column_stack([np.ones(len(b))] + [b[c].fillna(0) for c in cols])
            saida.append(b.assign(modelo_codigo=codigo, previsto=b["y_naive"] + Xb @ coef, corte=corte))
    return pd.concat(saida, ignore_index=True)


def _contigua(serie: pd.Series) -> pd.Series:
    """Último troço sem lacunas de uma série (vazio se o último valor estiver em falta)."""
    if serie.empty or pd.isna(serie.iloc[-1]):
        return serie.iloc[0:0]
    falta = serie.isna().to_numpy()
    inicio = len(serie) - np.argmax(falta[::-1]) if falta.any() else 0
    return serie.iloc[inicio:]


def ets_por_origem(m: dict[str, pd.DataFrame], termos: list[int], origens) -> dict[tuple[int, pd.Timestamp], np.ndarray]:
    """Previsões ETS (9 semanas à frente da última observada) por termo x origem; só onde aplicável.

    Holt-Winters aditivo, sazonalidade 52, sem tendência, inicialização 'estimated' (predefinição do
    statsmodels), parâmetros otimizados em CADA origem com as semanas terminadas antes dela.
    """
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    y, saida = m["y"], {}
    for k in termos:
        for t in origens:
            hist = _contigua(y[k].loc[:t - W])
            if len(hist) < MIN_ETS:
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                r = ExponentialSmoothing(hist.to_numpy(), seasonal="add", seasonal_periods=52,
                                         initialization_method="estimated").fit()
            saida[(k, t)] = r.forecast(9)
    return saida


def _ets(d: pd.DataFrame, cache: dict, inicio_teste: pd.Timestamp = INICIO_TESTE) -> pd.DataFrame:
    teste = d[d["origem"] >= inicio_teste]
    chaves = list(zip(teste["atributo_key"], teste["origem"]))
    ok = np.array([c in cache for c in chaves], dtype=bool)
    t = teste[ok]
    passos = ((t["alvo"] - (t["origem"] - W)) // W).astype(int).to_numpy()      # alvo h -> h + 1 passos
    prev = [cache[c][p - 1] for c, p in zip([c for c, v in zip(chaves, ok) if v], passos)]
    return t.assign(modelo_codigo="A_ETS", previsto=prev, corte=t["origem"])     # ETS reajustado em cada origem


def _validar_teste(inicio_teste, periodos) -> pd.Timestamp:
    """O início do teste como Timestamp, se for uma origem semanal depois da 1.ª; os períodos, por ordem e com o
    último sem limite. Fora da grelha, as chaves do ETS não coincidiriam com as origens e o modelo ficaria sem
    previsões sem nenhum erro."""
    inicio = pd.Timestamp(inicio_teste)
    if inicio <= INICIO_ORIGENS or (inicio - INICIO_ORIGENS) % W != pd.Timedelta(0):
        raise ValueError(f"inicio_teste = {inicio:%Y-%m-%d}: tem de ser uma origem semanal (segunda-feira, a um "
                         f"múltiplo de 7 dias de {INICIO_ORIGENS:%Y-%m-%d}) depois da 1.ª origem.")
    limites = [fim for fim, _ in periodos[:-1]]
    if periodos[-1][0] is not None or None in limites or limites != sorted(limites):
        raise ValueError("periodos: os limites vêm por ordem crescente e só o último período fica sem limite (None).")
    return inicio


def rotular_periodos(origem: pd.Series, periodos=PERIODOS) -> np.ndarray:
    """Rótulo de cada origem: o do primeiro período que a inclui (origem <= última origem do período)."""
    *com_limite, (_, ultimo) = periodos
    rotulo = np.full(len(origem), ultimo)
    for fim, nome in reversed(com_limite):
        rotulo = np.where(origem <= fim, nome, rotulo)
    return rotulo


def prever(tendencia: pd.DataFrame, com_ets: bool = True, sinais: dict[str, list[str]] = SINAIS,
           obrigatorios: dict[str, str] = OBRIGATORIOS, extra: dict[str, str] | None = None,
           inicio_teste: pd.Timestamp = INICIO_TESTE, periodos=PERIODOS) -> pd.DataFrame:
    """Previsões de todos os modelos, tipos e horizontes (origens de teste: de `inicio_teste` em diante).

    Por omissão, os modelos de produção da Fase 6. `sinais`, `obrigatorios` e `extra` permitem experiências
    com outros sinais (Fase 9, reviews) sem alterar esses modelos; `inicio_teste` e `periodos`, com outro
    período de teste (E24, origens de 2018)."""
    inicio_teste = _validar_teste(inicio_teste, periodos)
    saida = []
    for tipo, m in series(tendencia, extra).items():
        termos = selecionar_termos(m, inicio_teste)
        origens = pd.date_range(inicio_teste, m["y"].index.max(), freq="7D")
        cache = ets_por_origem(m, termos, origens) if com_ets else {}
        for h in HORIZONTES:
            d = tabela_origens(m, termos, h, inicio_teste)
            partes = [_regressoes(d, sinais, obrigatorios, inicio_teste)]
            partes += [_ets(d, cache, inicio_teste)] if com_ets else []
            p = pd.concat(partes, ignore_index=True)
            saida.append(p.assign(tipo=tipo, horizonte=h))
    p = pd.concat(saida, ignore_index=True)
    p["periodo"] = rotular_periodos(p["origem"], periodos)
    return p[["tipo", "atributo_key", "modelo_codigo", "horizonte", "origem", "corte", "alvo", "y", "y_naive",
              "previsto", "periodo"]]
