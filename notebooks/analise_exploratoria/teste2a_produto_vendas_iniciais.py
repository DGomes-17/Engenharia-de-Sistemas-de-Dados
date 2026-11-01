"""Teste 2a — As vendas dos primeiros dias (talões) antecipam o resto do ciclo de vida?

Unidade: produto. Lançamento = primeiro release_date do produto (em qualquer loja).
Corte de informação: origem = lançamento + 14 dias. Só se usam dados com data < origem.
Alvo: unidades em sales.csv em semanas que começam em >= origem (todas as lojas),
  i.e. o "resto" do ciclo de vida, totalmente posterior aos indicadores.
Modelos (HistGradientBoosting sobre log1p(alvo)):
  M0 lançamento: categoria/cor/tecido (codificação pela média do treino), preço mediano,
     lojas abastecidas e stock reposto antes da origem (restocks.csv), mês de lançamento.
  M1 M0 + Google Trends dos 3 atributos (nível vs média das 52 semanas anteriores e
     variação face ao ano anterior), calculados com dados < origem.
  M2 M0 + talões dos dias [lançamento, +7) e [+7, +14): unidades, lojas com venda,
     aceleração (semana 2 vs semana 1), unidades por loja já lançada.
  M3 M2 + Google Trends.
Validação temporal (origem móvel): para cada origem T (trimestres de 2019), teste = produtos
lançados em [T, T+3 meses); treino = produtos cujo alvo terminou totalmente antes de T.
Métricas: WAPE, correlação de Spearman, precisão no top-10% (identificar os produtos de maior venda).
Uso: python -I teste2a_produto_vendas_iniciais.py <pasta_dataset> <pasta_saida> [dias=14] [alvo=sales|taloes] [meteo]
  (com dias=7 só existe a 1.ª semana de talões; o alvo começa em lançamento + 7 dias)
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from comum import carregar_vendas_longas, carregar_talões, carregar_gtrends

pasta, saida = sys.argv[1], sys.argv[2]
s, p, longo = carregar_vendas_longas(pasta)
c = carregar_talões(pasta)
g = carregar_gtrends(pasta)
DIAS = int(sys.argv[3]) if len(sys.argv) > 3 else 14
# ALVO: "sales" = unidades de sales.csv (subconjunto de pares selecionados);
#       "taloes" = unidades dos talões em TODAS as lojas, nos 70 dias seguintes à origem.
ALVO = sys.argv[4] if len(sys.argv) > 4 else "sales"
METEO = len(sys.argv) > 5 and sys.argv[5] == "meteo"

# --- produto: lançamento e atributos (conhecidos no lançamento) ---
# ATENÇÃO (fuga de informação detetada): sales.csv só inclui um subconjunto SELECIONADO de pares
# produto x loja (os de maior stock/reposição; todos com venda > 0). Contar lojas em sales.csv
# revela o futuro. A distribuição conhecida no lançamento vem de restocks.csv.
prod = s.groupby("external_code").agg(
    lanc=("release_date", "min"), category=("category", "first"), color=("color", "first"),
    fabric=("fabric", "first")).reset_index()
pp = p.groupby("external_code").agg(preco=("price", "median")).reset_index()
prod = prod.merge(pp, on="external_code")
prod["mes"] = prod["lanc"].dt.month
prod["origem"] = prod["lanc"] + pd.Timedelta(days=DIAS)

r = pd.read_csv(f"{pasta}/restocks.csv")
r["sem"] = pd.to_datetime(r["year"].astype(str) + "-W" + r["week"].astype(str).str.zfill(2) + "-1",
                          format="%G-W%V-%u")
r = r.merge(prod[["external_code", "origem"]], on="external_code")
r = r[r["sem"] + pd.Timedelta(days=7) <= r["origem"]]  # semana de reposição terminada antes da origem
dist = r.groupby("external_code").agg(lojas_abastecidas=("retail", "nunique"),
                                      stock_inicial=("qty", "sum"))
prod = prod.join(dist, on="external_code")
prod[["lojas_abastecidas", "stock_inicial"]] = prod[["lojas_abastecidas", "stock_inicial"]].fillna(0)

# --- alvo: unidades em semanas que começam >= origem; fim do alvo ---
if ALVO == "sales":
    lo = longo.merge(prod[["external_code", "origem"]], on="external_code")
    alvo = lo[lo["semana"] >= lo["origem"]].groupby("external_code").agg(
        alvo=("unid", lambda x: x.clip(lower=0).sum()), fim_alvo=("semana", "max")).reset_index()
    prod = prod.merge(alvo, on="external_code")
    prod["fim_alvo"] = prod["fim_alvo"] + pd.Timedelta(days=7)
else:
    ca = c.merge(prod[["external_code", "origem"]], on="external_code")
    ca = ca[(ca["data"] >= ca["origem"]) & (ca["data"] < ca["origem"] + pd.Timedelta(days=70))]
    prod = prod.join(ca.groupby("external_code").qty.sum().rename("alvo"), on="external_code")
    prod["alvo"] = prod["alvo"].fillna(0)
    prod["fim_alvo"] = prod["origem"] + pd.Timedelta(days=70)
    prod = prod[prod["fim_alvo"] <= pd.Timestamp("2020-02-24")]

# --- talões nos primeiros 14 dias (estritamente antes da origem) ---
cc = c.merge(prod[["external_code", "lanc", "origem"]], on="external_code")
cc = cc[(cc["data"] >= cc["lanc"]) & (cc["data"] < cc["origem"])]
cc["sem2"] = cc["data"] >= cc["lanc"] + pd.Timedelta(days=7)
t1 = cc[~cc["sem2"]].groupby("external_code").qty.sum().rename("tal_d1_7")
t2 = cc[cc["sem2"]].groupby("external_code").qty.sum().rename("tal_d8_14")
lj = cc.groupby("external_code").retail.nunique().rename("lojas_com_venda")
prod = prod.join(t1, on="external_code").join(t2, on="external_code").join(lj, on="external_code")
prod[["tal_d1_7", "tal_d8_14", "lojas_com_venda"]] = prod[["tal_d1_7", "tal_d8_14", "lojas_com_venda"]].fillna(0)
prod["tal_total"] = prod["tal_d1_7"] + prod["tal_d8_14"]
prod["acel"] = np.log1p(prod["tal_d8_14"]) - np.log1p(prod["tal_d1_7"])
prod["tal_por_loja"] = prod["tal_total"] / prod["lojas_abastecidas"].clip(lower=1)
prod["sell_through"] = prod["tal_total"] / prod["stock_inicial"].clip(lower=1)


# --- Google Trends conhecido antes da origem ---
def gt_feats(termo, origem):
    if termo not in g.columns:
        return np.nan, np.nan
    serie = g[termo]
    hist = serie[serie.index < origem]
    if len(hist) < 60 or hist.iloc[-4:].isna().all():
        return np.nan, np.nan
    nivel = hist.iloc[-4:].mean() - hist.iloc[-52:].mean()
    yoy = hist.iloc[-4:].mean() - hist.iloc[-56:-52].mean()
    return nivel, yoy


for a in ["category", "color", "fabric"]:
    v = [gt_feats(t, o) for t, o in zip(prod[a], prod["origem"])]
    prod[f"gt_{a}_nivel"] = [x[0] for x in v]
    prod[f"gt_{a}_yoy"] = [x[1] for x in v]

BASE = ["preco", "lojas_abastecidas", "stock_inicial", "mes", "te_category", "te_color", "te_fabric"]
GT = [f"gt_{a}_{k}" for a in ["category", "color", "fabric"] for k in ["nivel", "yoy"]]
TAL = ["tal_d1_7", "tal_d8_14", "lojas_com_venda", "acel", "tal_por_loja", "sell_through"]
MODELOS = {"M0 lançamento": BASE, "M1 +Google Trends": BASE + GT,
           f"M2 +talões {DIAS} dias": BASE + TAL, "M3 +talões +GT": BASE + TAL + GT}

if METEO:
    # Anomalias meteorológicas nas lojas abastecidas antes da origem (ponderadas pelo stock).
    #  - observada: janela [lançamento, origem) — conhecida na origem;
    #  - oráculo: janela [origem, origem+70d) — tempo REAL futuro, indisponível na decisão
    #    (limite superior do que uma previsão meteorológica perfeita poderia acrescentar).
    from comum_b import mapa_loja_localidade, meteo_anomalias
    mapa = mapa_loja_localidade(pasta)
    w = meteo_anomalias(pasta)
    dias = pd.date_range("2016-01-01", "2019-12-31", freq="D")
    VARS = ["an_tmed", "an_tmax", "an_hum"]
    cum = {}
    for v in VARS:
        piv = w.pivot(index="date", columns="locality", values=v).reindex(dias)
        cum[v] = (piv.fillna(0).cumsum(), piv.notna().cumsum())
    pesos = r.assign(loc=r["retail"].map(mapa)).dropna(subset=["loc"])
    pesos = pesos.groupby(["external_code", "loc"]).qty.sum().rename("peso").reset_index()
    pesos = pesos.merge(prod[["external_code", "lanc", "origem"]], on="external_code")

    def media_janela(v, locs, ini, fim):
        cs, cn = cum[v]
        ini = ini.clip(dias[0], dias[-1] + pd.Timedelta(days=1))
        fim = fim.clip(dias[0], dias[-1] + pd.Timedelta(days=1))
        i0 = (ini - dias[0]).dt.days.values - 1
        i1 = (fim - dias[0]).dt.days.values - 1
        col = cs.columns.get_indexer(locs.astype(int))
        S = np.where(i1 >= 0, cs.values[i1.clip(0), col], 0) - np.where(i0 >= 0, cs.values[i0.clip(0), col], 0)
        N = np.where(i1 >= 0, cn.values[i1.clip(0), col], 0) - np.where(i0 >= 0, cn.values[i0.clip(0), col], 0)
        return np.where(N > 0, S / np.maximum(N, 1), np.nan)

    for v in VARS:
        pesos[f"obs_{v}"] = media_janela(v, pesos["loc"], pesos["lanc"], pesos["origem"])
        pesos[f"fut_{v}"] = media_janela(v, pesos["loc"], pesos["origem"], pesos["origem"] + pd.Timedelta(days=70))
    for pref in ["obs", "fut"]:
        for v in VARS:
            col = f"{pref}_{v}"
            ok = pesos.dropna(subset=[col])
            m = (ok[col] * ok["peso"]).groupby(ok["external_code"]).sum() / ok.groupby("external_code")["peso"].sum()
            prod[col] = prod["external_code"].map(m)
    # interação com a estação do produto (calor ajuda SS e prejudica AW, e vice-versa)
    prod["ss"] = prod["external_code"].map(s.drop_duplicates("external_code").set_index("external_code")["season"]).str.startswith("SS").astype(int)
    for pref in ["obs", "fut"]:
        prod[f"{pref}_tmed_x_ss"] = prod[f"{pref}_an_tmed"] * (2 * prod["ss"] - 1)
    OBS = [f"obs_{v}" for v in VARS] + ["obs_tmed_x_ss"]
    FUT = [f"fut_{v}" for v in VARS] + ["fut_tmed_x_ss"]
    MODELOS = {"M0 lançamento": BASE, "M0 +meteo observada": BASE + OBS,
               "M0 +meteo oráculo (futura)": BASE + FUT,
               f"M2 +talões {DIAS} dias": BASE + TAL, "M2 +meteo observada": BASE + TAL + OBS,
               "M2 +meteo oráculo (futura)": BASE + TAL + FUT}
    print("cobertura meteo observada:", round(prod["obs_an_tmed"].notna().mean(), 3),
          "| oráculo:", round(prod["fut_an_tmed"].notna().mean(), 3))


def wape(y, yh):
    return np.abs(y - yh).sum() / y.sum()


def top_prec(y, yh, q=0.9):
    real = y >= np.quantile(y, q)
    prev = yh >= np.quantile(yh, q)
    return (real & prev).sum() / prev.sum()


linhas = []
for T in pd.to_datetime(["2019-01-01", "2019-04-01", "2019-07-01", "2019-10-01"]):
    tr = prod[prod["fim_alvo"] <= T].copy()
    te = prod[(prod["lanc"] >= T) & (prod["lanc"] < T + pd.DateOffset(months=3))].copy()
    if len(te) < 50:
        continue
    for a in ["category", "color", "fabric"]:  # codificação pela média, só com treino
        m = np.log1p(tr["alvo"]).groupby(tr[a]).mean()
        tr[f"te_{a}"] = tr[a].map(m)
        te[f"te_{a}"] = te[a].map(m).fillna(np.log1p(tr["alvo"]).mean())
    ytr, yte = np.log1p(tr["alvo"]), te["alvo"].values
    for nome, cols in MODELOS.items():
        mdl = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0)
        mdl.fit(tr[cols], ytr)
        yh = np.expm1(mdl.predict(te[cols])).clip(min=0)
        linhas.append(dict(origem=T.date(), n_treino=len(tr), n_teste=len(te), modelo=nome,
                           WAPE=wape(yte, yh), spearman=spearmanr(yte, yh)[0],
                           prec_top10=top_prec(yte, yh)))
    # referência ingénua: total do produto = média da categoria no treino
    yh = np.expm1(te["te_category"]).values
    linhas.append(dict(origem=T.date(), n_treino=len(tr), n_teste=len(te), modelo="Ingénuo (média categoria)",
                       WAPE=wape(yte, yh), spearman=spearmanr(yte, yh)[0], prec_top10=top_prec(yte, yh)))

res = pd.DataFrame(linhas)
sufixo = f"{DIAS}dias" + ("" if ALVO == "sales" else "_alvo_taloes") + ("_meteo" if METEO else "")
res.to_csv(f"{saida}/teste2a_resultados_{sufixo}.csv", index=False)
pd.set_option("display.width", 200)
print(res.round(3).to_string(index=False))
print("\nMédia por modelo:")
print(res.groupby("modelo")[["WAPE", "spearman", "prec_top10"]].mean().round(3).sort_values("WAPE"))
print("\nCobertura: produtos com talões nos 14 dias:", round((prod["tal_total"] > 0).mean(), 3),
      "| alvo mediano:", prod["alvo"].median())
