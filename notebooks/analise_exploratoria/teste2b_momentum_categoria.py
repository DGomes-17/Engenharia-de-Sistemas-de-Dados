"""Teste 2b — O momentum recente antecipa a intensidade de vendas das semanas seguintes?
Compara, no mesmo esquema de previsão, sinais internos (talões, vendas) e externos (Google Trends).

Painel atributo x semana (segunda-feira) com y = log(unidades / pares ativos) de sales.csv.
Origem t = segunda-feira; só se usa informação com data < t:
  - talões até domingo t-1; Google Trends até à semana que começou em t-7;
  - y observado até à semana que começou em t-7.
Alvo: y na semana t+7h (h = 1, 4, 8 semanas à frente).
Modelos (ŷ = y[t+h-52] + a + b*sinal; a, b estimados por OLS só com pares origem/alvo
 cujo alvo já era conhecido na origem de teste — janela expansiva, reajuste mensal):
  B0  sazonal ingénuo: ŷ = y[t+h-52]
  S1  + crescimento homólogo das vendas semanais (últimas 2 semanas de sales.csv)
  S2  + momentum dos talões diários (últimos 14 dias vs mesmos 14 dias do ano anterior)
  S3  + aceleração dos talões (momentum 7 dias - momentum 7 dias anteriores) e momentum 14 dias
  G1  + Google Trends (média 4 semanas vs mesmas 4 semanas do ano anterior, padronizado)
  S2G + talões + Google Trends
Teste: origens de 2019-01-07 a 2019-12-16 (menos h). Métrica: MAE de y e ganho vs B0,
com intervalo de confiança por bootstrap em blocos de 4 semanas de origens.
Uso: python -I teste2b_momentum_categoria.py <pasta_dataset> <pasta_saida>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
from comum import carregar_vendas_longas, carregar_talões, carregar_gtrends, intensidade_semanal

pasta, saida = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(7)
s, p, longo = carregar_vendas_longas(pasta)
c = carregar_talões(pasta)
g = carregar_gtrends(pasta)
W = pd.Timedelta(weeks=1)
D = pd.Timedelta(days=1)


def painel_tipo(atributo):
    pan = intensidade_semanal(longo, atributo, min_ativos=30)
    Y = pan.pivot(index="semana", columns="termo", values="y")
    A = longo.groupby([atributo, "semana"]).size().unstack(0)  # pares ativos por semana
    idx = pd.date_range("2016-11-28", "2020-03-16", freq="7D")
    Y, A = Y.reindex(idx), A.reindex(idx)
    # talões diários por atributo
    at = s.drop_duplicates("external_code").set_index("external_code")[atributo]
    cd = c.assign(termo=c["external_code"].map(at)).dropna(subset=["termo"])
    cd["dia"] = cd["data"].dt.normalize()
    T = cd.groupby(["dia", "termo"]).qty.sum().unstack().reindex(
        pd.date_range("2016-11-28", "2020-02-23", freq="D")).fillna(0)
    return Y, A, T


def soma_janela(T, fim, dias):
    """Soma de talões em [fim - dias, fim) — estritamente antes de 'fim'."""
    return T.loc[fim - dias * D: fim - D].sum()


def ativos_janela(A, fim, dias):
    sem = A.loc[fim - dias * D: fim - D]
    return sem.mean() if len(sem) else A.loc[:fim - D].iloc[-1]


def sinais(Y, A, T, termos, t):
    out = {}
    # S1: crescimento homólogo das últimas 2 semanas observadas em sales.csv
    rec = Y.loc[t - 2 * W: t - W, termos].mean()
    ant = Y.loc[t - 54 * W: t - 53 * W, termos].mean()
    out["s1"] = rec - ant
    # S2/S3: talões (unidades por par ativo), últimos 14 / 7 dias vs ano anterior (364 dias)
    def taxa(fim, dias):
        u = soma_janela(T, fim, dias)[termos]
        a = A.loc[fim - dias * D - W: fim - D, termos].mean()
        return np.log(u / a.clip(lower=1) + 0.05)
    out["s2"] = taxa(t, 14) - taxa(t - 364 * D, 14)
    m7 = taxa(t, 7) - taxa(t - 364 * D, 7)
    m7a = taxa(t - 7 * D, 7) - taxa(t - 371 * D, 7)
    out["s3"] = m7 - m7a
    # G1: Google Trends, linhas com data <= t-7 (semana já terminada)
    gg = g.loc[: t - W, [x for x in termos if x in g.columns]]
    if len(gg) >= 56:
        out["g1"] = (gg.iloc[-4:].mean() - gg.iloc[-56:-52].mean()).reindex(termos)
    else:
        out["g1"] = pd.Series(np.nan, index=termos)
    return pd.DataFrame(out)


MODELOS = {"B0 sazonal ingénuo": [], "S1 +vendas semanais (homólogo)": ["s1"],
           "S2 +talões 14 dias": ["s2"], "S3 +talões 14d +aceleração": ["s2", "s3"],
           "G1 +Google Trends": ["g1"], "S2G talões + Google Trends": ["s2", "g1"]}


def construir(atributo, h):
    Y, A, T = painel_tipo(atributo)
    termos = [t for t in Y.columns if Y[t].notna().mean() > 0.5 and t in g.columns and g[t].notna().all()]
    linhas = []
    for t in pd.date_range("2017-12-04", "2020-02-17", freq="7D"):
        alvo_sem = t + h * W
        if alvo_sem > pd.Timestamp("2020-02-17"):
            break
        sg = sinais(Y, A, T, termos, t)
        sg["termo"] = sg.index
        sg["origem"] = t
        sg["alvo_sem"] = alvo_sem
        sg["y"] = Y.loc[alvo_sem, termos].values
        sg["y_naive"] = Y.loc[alvo_sem - 52 * W, termos].values
        linhas.append(sg)
    d = pd.concat(linhas, ignore_index=True).replace([np.inf, -np.inf], np.nan)
    d = d.dropna(subset=["y", "y_naive"])
    # padronizar sinais por termo usando só o período de treino inicial (< 2019)
    for col in ["s1", "s2", "s3", "g1"]:
        sd = d[d["origem"] < "2019-01-01"].groupby("termo")[col].std()
        d[col] = d[col] / d["termo"].map(sd)
    return d


def avaliar(d, h):
    teste = d[(d["origem"] >= "2019-01-07") & (d["origem"] <= "2019-12-16")]
    preds = {m: pd.Series(np.nan, index=teste.index) for m in MODELOS}
    for mes, bloco in teste.groupby(teste["origem"].dt.to_period("M")):
        t0 = bloco["origem"].min()
        treino = d[d["alvo_sem"] < t0]  # alvos já observados na origem
        for nome, cols in MODELOS.items():
            tr = treino.dropna(subset=cols)
            X = np.column_stack([np.ones(len(tr))] + [tr[c] for c in cols])
            coef = np.linalg.lstsq(X, tr["y"] - tr["y_naive"], rcond=None)[0]
            b = bloco.copy()
            Xb = np.column_stack([np.ones(len(b))] + [b[c].fillna(0) for c in cols])
            preds[nome].loc[b.index] = b["y_naive"] + Xb @ coef
    res = []
    erro0 = (teste["y"] - preds["B0 sazonal ingénuo"]).abs()
    blocos = (teste["origem"] - teste["origem"].min()).dt.days // 28
    ub = blocos.unique()
    for nome in MODELOS:
        erro = (teste["y"] - preds[nome]).abs()
        dif = (erro0 - erro)
        boots = []
        for _ in range(500):
            esc = rng.choice(ub, len(ub))
            idx = np.concatenate([np.where(blocos == b_)[0] for b_ in esc])
            boots.append(dif.iloc[idx].mean() / erro0.iloc[idx].mean())
        res.append(dict(h=h, modelo=nome, MAE=erro.mean(), ganho_vs_B0=dif.mean() / erro0.mean(),
                        ic95_inf=np.percentile(boots, 2.5), ic95_sup=np.percentile(boots, 97.5),
                        n=len(teste)))
    return res


todos = []
for atributo in ["category", "color", "fabric"]:
    for h in [1, 4, 8]:
        d = construir(atributo, h)
        r = avaliar(d, h)
        for x in r:
            x["tipo"] = atributo
        todos += r
        print(atributo, h, "feito", flush=True)

res = pd.DataFrame(todos)[["tipo", "h", "modelo", "MAE", "ganho_vs_B0", "ic95_inf", "ic95_sup", "n"]]
res.to_csv(f"{saida}/teste2b_resultados.csv", index=False)
pd.set_option("display.width", 200)
print(res.round(3).to_string(index=False))
