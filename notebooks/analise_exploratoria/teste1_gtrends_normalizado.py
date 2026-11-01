"""Teste 1 — Google Trends vs vendas normalizadas por produtos ativos.

Para cada atributo (categoria, cor, tecido) e semana t:
  intensidade = unidades vendidas / pares produto x loja ativos (ver comum.py)
Controlo da sazonalidade: diferença face a t-52 (por atributo) + efeitos fixos de semana
  (absorvem choques comuns: saldos, Natal, calendário).
Controlo do sortido: normalização por ativos + variação da idade média (semanas desde
  o lançamento) e do desconto médio dos pares ativos.
Regressão por desfasamento L = 0..8 semanas (GT em t-L explica vendas em t):
  d_y[a,t] = b * d_GT[a,t-L] + c1 * d_idade + c2 * d_desconto + FE_semana + erro
Erros-padrão agrupados por atributo + teste placebo (GT de outro atributo, 300 permutações).
Uso: python -I teste1_gtrends_normalizado.py <pasta_dataset> <pasta_saida>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from comum import carregar_vendas_longas, carregar_gtrends, intensidade_semanal, yoy

pasta, saida = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(42)
_, _, longo = carregar_vendas_longas(pasta)
g = carregar_gtrends(pasta)
LAGS = range(0, 9)


def gt_yoy(termo, L):
    s = g[termo]
    d = s.shift(L) - s.shift(52 + L)
    return d / d.std()


def desmediar(df, cols, grupo="semana"):
    return df[cols] - df.groupby(grupo)[cols].transform("mean")


def estimar(painel, gt_map, L, ycol, controlos):
    d = painel.copy()
    d["x"] = [gt_map[t].get(w, np.nan) for t, w in zip(d["termo"], d["semana"])]
    d = d.dropna(subset=["x", ycol] + controlos)
    if d["termo"].nunique() < 5:
        return np.nan, np.nan, 0
    cols = [ycol, "x"] + controlos
    dm = desmediar(d, cols)
    X = sm.add_constant(dm[["x"] + controlos])
    r = sm.OLS(dm[ycol], X).fit(cov_type="cluster", cov_kwds={"groups": d["termo"].astype("category").cat.codes})
    return r.params["x"], r.tvalues["x"], len(d)


linhas = []
for atributo in ["category", "color", "fabric"]:
    pan = intensidade_semanal(longo, atributo)
    pan = yoy(pan, ["y", "log_unid", "idade", "desconto"])
    termos = [t for t in pan["termo"].unique() if t in g.columns and g[t].notna().all()]
    pan = pan[pan["termo"].isin(termos)]
    for L in LAGS:
        mapa = {t: gt_yoy(t, L).to_dict() for t in termos}
        # (A) vendas normalizadas + controlos (teste novo)
        bA, tA, nA = estimar(pan, mapa, L, "d_y", ["d_idade", "d_desconto"])
        # (B) unidades brutas, sem controlos (equivalente ao teste anterior)
        bB, tB, nB = estimar(pan, mapa, L, "d_log_unid", [])
        # placebo: GT de outro atributo do mesmo tipo
        plac = []
        for _ in range(300):
            perm = rng.permutation(termos)
            while np.any(perm == np.array(termos)):
                perm = rng.permutation(termos)
            mp = {t: mapa[p] for t, p in zip(termos, perm)}
            plac.append(estimar(pan, mp, L, "d_y", ["d_idade", "d_desconto"])[0])
        plac = np.array(plac)
        linhas.append(dict(tipo=atributo, lag=L, termos=len(termos), n=nA,
                           beta_norm=bA, t_norm=tA, p_placebo=np.mean(np.abs(plac) >= abs(bA)),
                           beta_bruto=bB, t_bruto=tB))
        print(linhas[-1], flush=True)

res = pd.DataFrame(linhas)
res.to_csv(f"{saida}/teste1_resultados.csv", index=False)
pd.set_option("display.width", 200)
print(res.round(3).to_string(index=False))
