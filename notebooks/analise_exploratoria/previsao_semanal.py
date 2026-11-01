"""Esquema comum de previsão semanal por atributo (usado nos testes 3 e 4).

Origem t (segunda-feira). Informação permitida: dados com data < t (talões até domingo t-1,
Google Trends e vendas semanais até à semana que começou em t-7).
Alvo: y (log intensidade) na semana t + 7h.
Referências:
  B0 puro      ŷ = y[t+h-52]                       (sazonal ingénuo verdadeiro, sem parâmetros)
  B0 + const.  ŷ = y[t+h-52] + a                   (a = desvio médio no treino)
Modelos com sinais: ŷ = y[t+h-52] + a + b·sinais, OLS em janela expansiva com alvos já
observados na origem (reajuste mensal). Ganhos reportados face a B0 puro E a B0 + const.,
com IC 95% por bootstrap em blocos de 4 semanas de origens.
"""
import numpy as np
import pandas as pd

W = pd.Timedelta(weeks=1)
D = pd.Timedelta(days=1)


def sinais_base(Y, A, T, g, termos, t):
    out = {}
    out["s1"] = Y.loc[t - 2 * W: t - W, termos].mean() - Y.loc[t - 54 * W: t - 53 * W, termos].mean()

    def taxa(fim, dias):
        u = T.loc[fim - dias * D: fim - D, termos].sum()
        a = A.loc[fim - dias * D - W: fim - D, termos].mean()
        return np.log(u / a.clip(lower=1) + 0.05)
    out["s2"] = taxa(t, 14) - taxa(t - 364 * D, 14)
    out["s3"] = (taxa(t, 7) - taxa(t - 364 * D, 7)) - (taxa(t - 7 * D, 7) - taxa(t - 371 * D, 7))
    gg = g.loc[: t - W, [x for x in termos if x in g.columns]]
    out["g1"] = (gg.iloc[-4:].mean() - gg.iloc[-56:-52].mean()).reindex(termos) if len(gg) >= 56 \
        else pd.Series(np.nan, index=termos)
    return pd.DataFrame(out)


def construir(Y, A, T, g, termos, h, extra=None, inicio="2017-12-04", fim="2020-02-17"):
    """extra: função (t, alvo_sem, termos) -> DataFrame de sinais adicionais indexado por termo."""
    linhas = []
    for t in pd.date_range(inicio, fim, freq="7D"):
        alvo = t + h * W
        if alvo > pd.Timestamp(fim):
            break
        sg = sinais_base(Y, A, T, g, termos, t)
        if extra is not None:
            sg = sg.join(extra(t, alvo, termos))
        sg["termo"], sg["origem"], sg["alvo_sem"] = sg.index, t, alvo
        sg["y"] = Y.loc[alvo, termos].values
        sg["y_naive"] = Y.loc[alvo - 52 * W, termos].values
        linhas.append(sg)
    d = pd.concat(linhas, ignore_index=True).replace([np.inf, -np.inf], np.nan)
    d = d.dropna(subset=["y", "y_naive"])
    cols = [c for c in d.columns if c not in ("termo", "origem", "alvo_sem", "y", "y_naive")]
    for col in cols:  # padronização por termo com o período inicial (< 2019)
        sd = d[d["origem"] < "2019-01-01"].groupby("termo")[col].std()
        d[col] = d[col] / d["termo"].map(sd).replace(0, np.nan)
    return d


def avaliar(d, h, modelos, rng, teste_ini="2019-01-07", teste_fim="2019-12-16"):
    teste = d[(d["origem"] >= teste_ini) & (d["origem"] <= teste_fim)]
    preds = {"B0 puro": teste["y_naive"]}
    for nome in modelos:
        preds[nome] = pd.Series(np.nan, index=teste.index)
    for _, bloco in teste.groupby(teste["origem"].dt.to_period("M")):
        t0 = bloco["origem"].min()
        treino = d[d["alvo_sem"] < t0]
        for nome, cols in modelos.items():
            tr = treino.dropna(subset=cols)
            X = np.column_stack([np.ones(len(tr))] + [tr[c] for c in cols])
            coef = np.linalg.lstsq(X, tr["y"] - tr["y_naive"], rcond=None)[0]
            Xb = np.column_stack([np.ones(len(bloco))] + [bloco[c].fillna(0) for c in cols])
            preds[nome].loc[bloco.index] = bloco["y_naive"] + Xb @ coef
    blocos = ((teste["origem"] - teste["origem"].min()).dt.days // 28).values
    ub = np.unique(blocos)
    pos = {b: np.where(blocos == b)[0] for b in ub}
    e_puro = (teste["y"] - preds["B0 puro"]).abs().values
    e_const = (teste["y"] - preds["B0 + const."]).abs().values if "B0 + const." in preds else e_puro
    res = []
    for nome, p in preds.items():
        e = (teste["y"] - p).abs().values
        bp, bc = [], []
        for _ in range(400):
            idx = np.concatenate([pos[b] for b in rng.choice(ub, len(ub))])
            bp.append(1 - e[idx].mean() / e_puro[idx].mean())
            bc.append(1 - e[idx].mean() / e_const[idx].mean())
        res.append(dict(h=h, modelo=nome, MAE=e.mean(),
                        ganho_vs_puro=1 - e.mean() / e_puro.mean(),
                        ic_puro=f"[{np.percentile(bp, 2.5):.3f}, {np.percentile(bp, 97.5):.3f}]",
                        ganho_vs_const=1 - e.mean() / e_const.mean(),
                        ic_const=f"[{np.percentile(bc, 2.5):.3f}, {np.percentile(bc, 97.5):.3f}]",
                        n=len(teste)))
    return res


def matrizes(longo_painel, longo, atributo, s, c, ini="2016-11-28"):
    """Y (log intensidade), A (pares ativos) semanais e T (talões diários) por termo."""
    Y = longo_painel.pivot(index="semana", columns="termo", values="y")
    A = longo.groupby([atributo, "semana"]).size().unstack(0)
    idx = pd.date_range(ini, "2020-03-16", freq="7D")
    Y, A = Y.reindex(idx), A.reindex(idx)
    at = s.drop_duplicates("external_code").set_index("external_code")[atributo]
    cd = c.assign(termo=c["external_code"].map(at)).dropna(subset=["termo"])
    cd["dia"] = cd["data"].dt.normalize()
    T = cd.groupby(["dia", "termo"]).qty.sum().unstack().reindex(
        pd.date_range(ini, "2020-02-23", freq="D")).fillna(0)
    return Y, A, T
