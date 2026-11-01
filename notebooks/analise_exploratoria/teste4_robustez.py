"""Teste 4 — Robustez dos testes 1 e 2b a duas questões metodológicas.

(1) Referência: B0 com constante ajustada vs sazonal ingénuo VERDADEIRO (B0 puro).
(2) Definição de pares ativos:
    A = pares de sales.csv (subconjunto selecionado, ~28% dos pares abastecidos),
        numerador = vendas de sales.csv;
    B = todos os pares abastecidos (restocks.csv), 12 semanas desde a 1.ª reposição + 7 dias,
        numerador = talões (comum_b.py).
Repete: teste 1 (Google Trends, regressão em diferenças homólogas com efeitos fixos de semana,
controlo de idade; placebo com 150 permutações) e teste 2b (h = 1, 4, 8) nas duas definições.
Uso: python -I teste4_robustez.py <pasta_dataset> <pasta_saida>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from comum import carregar_vendas_longas, carregar_talões, carregar_gtrends, intensidade_semanal, yoy
from comum_b import painel_b, intensidade_b
from previsao_semanal import construir, avaliar, matrizes

pasta, saida = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(3)
s, _, longoA = carregar_vendas_longas(pasta)
c = carregar_talões(pasta)
g = carregar_gtrends(pasta)
longoB, cob = painel_b(pasta, s, c)
print(f"Definição A: {len(longoA):,} pares-semana; definição B: {len(longoB):,} pares-semana "
      f"({cob:.1%} das unidades dos talões dentro das janelas ativas)", flush=True)

# ---------- (2) Teste 1 com a definição B ----------
def gt_yoy(termo, L):
    x = g[termo]
    d = x.shift(L) - x.shift(52 + L)
    return (d / d.std()).to_dict()


def beta(pan, mapa, ycol, controlos):
    d = pan.copy()
    d["x"] = [mapa[t].get(w, np.nan) for t, w in zip(d["termo"], d["semana"])]
    d = d.dropna(subset=["x", ycol] + controlos)
    cols = [ycol, "x"] + controlos
    dm = d[cols] - d.groupby("semana")[cols].transform("mean")
    r = sm.OLS(dm[ycol], sm.add_constant(dm[["x"] + controlos])).fit(
        cov_type="cluster", cov_kwds={"groups": d["termo"].astype("category").cat.codes})
    return r.params["x"], r.tvalues["x"]


t1 = []
for atributo in ["category", "color", "fabric"]:
    pan = yoy(intensidade_b(longoB, atributo), ["y", "idade"])
    termos = [t for t in pan["termo"].unique() if t in g.columns and g[t].notna().all()]
    pan = pan[pan["termo"].isin(termos)]
    for L in [0, 2, 4, 6, 8]:
        mapa = {t: gt_yoy(t, L) for t in termos}
        b, tv = beta(pan, mapa, "d_y", ["d_idade"])
        plac = []
        for _ in range(150):
            perm = rng.permutation(termos)
            while np.any(perm == np.array(termos)):
                perm = rng.permutation(termos)
            plac.append(beta(pan, {t: mapa[p_] for t, p_ in zip(termos, perm)}, "d_y", ["d_idade"])[0])
        t1.append(dict(tipo=atributo, lag=L, beta=b, t=tv, p_placebo=np.mean(np.abs(plac) >= abs(b))))
t1 = pd.DataFrame(t1)
t1.to_csv(f"{saida}/teste4_teste1_defB.csv", index=False)
print("\nTeste 1 com definição B (efeito de +1 dp no GT homólogo sobre log intensidade):")
print(t1.round(3).to_string(index=False), flush=True)

# ---------- (1)+(2) Teste 2b com B0 puro, nas duas definições ----------
MOD = {"B0 + const.": [], "S1 vendas semanais": ["s1"], "S2 talões 14 dias": ["s2"],
       "S3 talões + aceleração": ["s2", "s3"], "G1 Google Trends": ["g1"], "S2 + G1": ["s2", "g1"]}
todos = []
for defin, longo, f_int in [("A sales.csv", longoA, intensidade_semanal), ("B restocks+talões", longoB, intensidade_b)]:
    for atributo in ["category", "color", "fabric"]:
        pan = f_int(longo, atributo)
        Y, A, T = matrizes(pan, longo, atributo, s, c)
        termos = [t for t in Y.columns if Y[t].notna().mean() > 0.5 and t in g.columns and g[t].notna().all()]
        for h in [1, 4, 8]:
            d = construir(Y, A, T, g, termos, h)
            for x in avaliar(d, h, MOD, rng):
                x.update(definicao=defin, tipo=atributo)
                todos.append(x)
        print(defin, atributo, "feito", flush=True)
res = pd.DataFrame(todos)
res.to_csv(f"{saida}/teste4_teste2b_defA_defB.csv", index=False)
pd.set_option("display.width", 220)
print(res[["definicao", "tipo", "h", "modelo", "MAE", "ganho_vs_puro", "ic_puro", "ganho_vs_const"]]
      .round(3).to_string(index=False))
