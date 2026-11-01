"""Definição alternativa (B) de pares ativos e leitura da meteorologia.

Motivação: sales.csv contém só 106 839 dos 379 562 pares produto x loja abastecidos
(restocks.csv) e cerca de metade das unidades vendidas nos talões. 93,6% dos pares ausentes
de sales.csv TÊM vendas nos talões — sales.csv é um subconjunto selecionado (pares com mais
stock e reposições), não "os pares que venderam".

Definição B: um par está ATIVO nas 12 semanas que começam na segunda-feira seguinte à sua
primeira reposição (nos pares de sales.csv, release_date = 1.ª reposição + 7 dias na mediana).
Numerador: unidades dos talões desse par nessa semana (todas as lojas e pares abastecidos).
"""
import io
import pickle
import zipfile
import numpy as np
import pandas as pd
from comum import carregar_talões


def semana_iso(df):
    return pd.to_datetime(df["year"].astype(str) + "-W" + df["week"].astype(str).str.zfill(2) + "-1",
                          format="%G-W%V-%u")


def pares_restocks(pasta):
    r = pd.read_csv(f"{pasta}/restocks.csv")
    r["sem"] = semana_iso(r)
    pr = r.groupby(["external_code", "retail"]).agg(prim=("sem", "min"), stock=("qty", "sum")).reset_index()
    pr["inicio"] = pr["prim"] + pd.Timedelta(days=7)
    return pr


def painel_b(pasta, s, c=None):
    """Longo par x semana ativa (k=0..11) com unidades dos talões. Devolve (longo, cobertura)."""
    pr = pares_restocks(pasta)
    attr = s.drop_duplicates("external_code").set_index("external_code")[["category", "color", "fabric"]]
    pr = pr.join(attr, on="external_code", how="inner")
    if c is None:
        c = carregar_talões(pasta)
    c = c.copy()
    c["semana"] = c["data"].dt.normalize() - pd.to_timedelta(c["data"].dt.dayofweek, unit="D")
    cw = c.groupby(["external_code", "retail", "semana"]).qty.sum().rename("unid").reset_index()
    ks = pd.DataFrame({"k": range(12)})
    longo = pr.merge(ks, how="cross")
    longo["semana"] = longo["inicio"] + pd.to_timedelta(longo["k"] * 7, unit="D")
    longo = longo.merge(cw, on=["external_code", "retail", "semana"], how="left")
    longo["unid"] = longo["unid"].fillna(0)
    longo = longo[longo["semana"] < pd.Timestamp("2020-02-24")]
    cobertura = longo["unid"].sum() / cw["unid"].sum()
    return longo, cobertura


def intensidade_b(longo, atributo, min_ativos=30):
    a = longo.groupby([atributo, "semana"]).agg(unid=("unid", "sum"), ativos=("unid", "size"),
                                                 idade=("k", "mean")).reset_index()
    a = a[a["ativos"] >= min_ativos].copy()
    a["intens"] = a["unid"] / a["ativos"]
    a["y"] = np.log(a["intens"] + 0.05)
    a["log_unid"] = np.log(a["unid"] + 1)
    return a.rename(columns={atributo: "termo"})


# ---------------- Meteorologia ----------------
class _Seguro(pickle.Unpickler):
    """Só permite tipos básicos — evita executar código arbitrário do ficheiro .pt."""
    def find_class(self, modulo, nome):
        if modulo == "builtins":
            return super().find_class(modulo, nome)
        raise pickle.UnpicklingError(f"bloqueado: {modulo}.{nome}")


def mapa_loja_localidade(pasta):
    z = zipfile.ZipFile(f"{pasta}/shop_weather_pairs.pt")
    nome = [n for n in z.namelist() if n.endswith("data.pkl")][0]
    m = pd.Series(_Seguro(io.BytesIO(z.read(nome))).load())
    return m.dropna().astype(int)  # 11 lojas sem localidade


def meteo_anomalias(pasta):
    """Diário por localidade com anomalias face à normal climatológica.

    Normal = média da mesma localidade e semana do ano nos OUTROS anos (proxy das normais
    climatológicas, que são públicas antes do período; não revela o tempo real do período).
    Variáveis: temperatura média/máxima, humidade, vento. Chuva e pressão média são sempre 0
    no ficheiro e são descartadas.
    """
    w = pd.read_csv(f"{pasta}/vis2_weather_data.csv")
    w["date"] = pd.to_datetime(w["date"], dayfirst=True)
    w = w.rename(columns={"avg temp °C": "tmed", "max temp °C": "tmax", "humidity %": "hum",
                          "avg wind km/h": "vento"})[["locality", "date", "tmed", "tmax", "hum", "vento"]]
    w.loc[w["hum"] == 0, "hum"] = np.nan
    w["ano"] = w["date"].dt.year
    w["sdoa"] = w["date"].dt.isocalendar().week.astype(int).clip(upper=52)
    vars_ = ["tmed", "tmax", "hum", "vento"]
    soma = w.groupby(["locality", "sdoa"])[vars_].transform("sum")
    n = w.groupby(["locality", "sdoa"])[vars_].transform("count")
    soma_ano = w.groupby(["locality", "sdoa", "ano"])[vars_].transform("sum")
    n_ano = w.groupby(["locality", "sdoa", "ano"])[vars_].transform("count")
    normal = (soma - soma_ano) / (n - n_ano)
    for v in vars_:
        w[f"an_{v}"] = w[v] - normal[v]
    return w
