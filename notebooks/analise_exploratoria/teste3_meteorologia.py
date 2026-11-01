"""Teste 3 — A meteorologia acrescenta informação à previsão ou à deteção precoce?

Disponibilidade temporal (o ponto crítico):
  * observada   — tempo dos 7 dias ANTES da origem: disponível na decisão.
  * oráculo     — tempo REAL da semana-alvo: nunca disponível na decisão; serve de limite
                  superior do valor de uma previsão meteorológica perfeita.
  * previsão realista — o dataset não tem previsões meteorológicas. Para horizontes >= 2 semanas
                  a melhor previsão disponível é a normal climatológica (anomalia esperada = 0),
                  que é exatamente o modelo sem meteorologia. Para h = 1, uma previsão a 1-7 dias
                  fica entre "observada" e "oráculo".
Anomalia = valor - normal da mesma localidade e semana do ano nos outros anos (comum_b.py).
Painel com a definição B de pares ativos (restocks + talões, cobre todas as lojas).

3a) Lojas: desempenho RELATIVO da loja na semana (y_loja - média nacional da semana, o que
    remove sazonalidade e choques nacionais) vs anomalia LOCAL de temperatura (desvio face à
    anomalia nacional), com efeitos fixos de loja e interação com a quota de produtos SS.
    Regressão explicativa (erros agrupados por loja) + previsão fora da amostra em 2019.
3b) Atributos (categoria/cor/tecido): esquema da previsao_semanal.py com e sem meteorologia
    nacional (observada e oráculo), interagida com a quota SS do atributo (calculada < 2019).
Uso: python -I teste3_meteorologia.py <pasta_dataset> <pasta_saida>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from comum import carregar_vendas_longas, carregar_talões, carregar_gtrends
from comum_b import painel_b, intensidade_b, mapa_loja_localidade, meteo_anomalias
from previsao_semanal import construir, avaliar, matrizes

pasta, saida = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(11)
s, _, _ = carregar_vendas_longas(pasta)
c = carregar_talões(pasta)
g = carregar_gtrends(pasta)
longo, cob = painel_b(pasta, s, c)
print(f"Definição B: pares ativos cobrem {cob:.1%} das unidades dos talões", flush=True)
mapa = mapa_loja_localidade(pasta)
w = meteo_anomalias(pasta)
w["semana"] = w["date"] - pd.to_timedelta(w["date"].dt.dayofweek, unit="D")
wsem = w.groupby(["locality", "semana"])[["an_tmed", "an_hum"]].mean().reset_index()
ss = s.drop_duplicates("external_code").set_index("external_code")["season"].str.startswith("SS").astype(int)
longo["ss"] = longo["external_code"].map(ss)

# ---------------- 3a) lojas ----------------
lj = longo.groupby(["retail", "semana"]).agg(unid=("unid", "sum"), ativos=("unid", "size"),
                                             ss=("ss", "mean")).reset_index()
lj = lj[(lj["ativos"] >= 30) & (lj["semana"] < "2019-12-30")]
lj["y"] = np.log(lj["unid"] / lj["ativos"] + 0.05)
lj["loc"] = lj["retail"].map(mapa)
lj = lj.dropna(subset=["loc"]).merge(wsem, left_on=["loc", "semana"], right_on=["locality", "semana"], how="left")
lj = lj.dropna(subset=["an_tmed"])
lj["rel"] = lj["y"] - lj.groupby("semana")["y"].transform("mean")
lj["t_loc"] = lj["an_tmed"] - lj.groupby("semana")["an_tmed"].transform("mean")   # anomalia local
lj["h_loc"] = lj["an_hum"] - lj.groupby("semana")["an_hum"].transform("mean")
lj["t_loc_x_ss"] = lj["t_loc"] * (lj["ss"] - lj["ss"].mean())
lj = lj.sort_values(["retail", "semana"])
lj["t_loc_ant"] = lj.groupby("retail")["t_loc"].shift(1)  # semana anterior: disponível na decisão
lj["rel_ant"] = lj.groupby("retail")["rel"].shift(1)

dm = lj.copy()
cols = ["rel", "t_loc", "h_loc", "t_loc_x_ss"]
dm[cols] = dm[cols] - dm.groupby("retail")[cols].transform("mean")  # efeito fixo de loja
dm = dm.dropna(subset=cols)
r = sm.OLS(dm["rel"], dm[["t_loc", "h_loc", "t_loc_x_ss"]]).fit(
    cov_type="cluster", cov_kwds={"groups": dm["retail"]})
print("\n3a) Regressão explicativa (loja x semana, efeitos fixos de loja e de semana):")
print(r.summary2().tables[1].round(4).to_string())
print(f"Desvio-padrão da anomalia local de temperatura: {lj['t_loc'].std():.2f} °C | R² dentro: {r.rsquared:.4f}")

tr, te = lj[lj["semana"] < "2019-01-01"].copy(), lj[lj["semana"] >= "2019-01-01"].copy()
media_loja = tr.groupby("retail")["rel"].mean()
res3a = []
for nome, xs in {"Média da loja (sem meteo)": [], "+ meteo semana anterior (disponível)": ["t_loc_ant"],
                 "+ meteo da semana-alvo (oráculo)": ["t_loc", "h_loc", "t_loc_x_ss"],
                 "+ desempenho relativo da semana anterior": ["rel_ant"]}.items():
    a, b = tr.dropna(subset=xs).copy(), te.copy()
    a["res"] = a["rel"] - a["retail"].map(media_loja)
    if xs:
        coef = np.linalg.lstsq(a[xs].values, a["res"].values, rcond=None)[0]
        pred = b["retail"].map(media_loja) + b[xs].fillna(0).values @ coef
    else:
        pred = b["retail"].map(media_loja)
    res3a.append(dict(modelo=nome, MAE=(b["rel"] - pred).abs().mean()))
res3a = pd.DataFrame(res3a)
res3a["ganho_vs_media"] = 1 - res3a["MAE"] / res3a["MAE"].iloc[0]
print("\n3a) Previsão fora da amostra (2019) do desempenho relativo da loja:")
print(res3a.round(4).to_string(index=False))
res3a.to_csv(f"{saida}/teste3a_lojas.csv", index=False)

# ---------------- 3b) atributos ----------------
# série nacional de anomalia ponderada pelos pares ativos de cada localidade na semana
pesos = longo.assign(loc=longo["retail"].map(mapa)).dropna(subset=["loc"]).groupby(["semana", "loc"]).size().rename("p").reset_index()
nac = pesos.merge(wsem, left_on=["loc", "semana"], right_on=["locality", "semana"]).dropna(subset=["an_tmed"])
nac = (nac["an_tmed"] * nac["p"]).groupby(nac["semana"]).sum() / nac.groupby("semana")["p"].sum()
nac = nac.reindex(pd.date_range("2016-11-28", "2020-03-16", freq="7D"))
W = pd.Timedelta(weeks=1)

todos = []
for atributo in ["category", "color", "fabric"]:
    pan = intensidade_b(longo, atributo)
    Y, A, T = matrizes(pan, longo, atributo, s, c)
    termos = [t for t in Y.columns if Y[t].notna().mean() > 0.5 and t in g.columns and g[t].notna().all()]
    quota_ss = longo[longo["semana"] < "2019-01-01"].groupby(atributo)["ss"].mean()
    sinal_ss = (2 * quota_ss - 1).reindex(termos)

    def extra(t, alvo, termos_):
        obs, orac = nac.get(t - W, np.nan), nac.get(alvo, np.nan)
        return pd.DataFrame({"w_obs": obs * sinal_ss, "w_orac": orac * sinal_ss,
                             "w_obs_n": obs, "w_orac_n": orac}, index=termos_)
    for h in [1, 4, 8]:
        d = construir(Y, A, T, g, termos, h, extra=extra, fim="2019-12-30")
        modelos = {"B0 + const.": [], "W obs (semana anterior)": ["w_obs", "w_obs_n"],
                   "W oráculo (semana-alvo)": ["w_orac", "w_orac_n"],
                   "S2 talões 14 dias": ["s2"], "S2 + W obs": ["s2", "w_obs", "w_obs_n"],
                   "S2 + W oráculo": ["s2", "w_orac", "w_orac_n"]}
        for x in avaliar(d, h, modelos, rng, teste_fim="2019-12-02"):
            x["tipo"] = atributo
            todos.append(x)
        print(atributo, h, "feito", flush=True)
res = pd.DataFrame(todos)
res.to_csv(f"{saida}/teste3b_atributos.csv", index=False)
pd.set_option("display.width", 220)
print(res[["tipo", "h", "modelo", "MAE", "ganho_vs_puro", "ic_puro", "ganho_vs_const", "ic_const"]].round(3).to_string(index=False))
