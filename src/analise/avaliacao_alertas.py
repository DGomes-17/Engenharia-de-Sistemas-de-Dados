"""Avaliação dos alertas (decisão D-03): antecedência da deteção por produto e persistência dos alertas por atributo.

Funções puras (sem acesso a bases), chamadas pelas etapas `deteccao` e `tendencias` de src/main_analise.py.

1. Antecedência da deteção precoce por produto (origens de 2019, alvo conhecido)
   O modelo decide na origem (lançamento + 14 dias) sobre as unidades dos 70 dias seguintes, e a sua qualidade
   mede-se pela precisão no top-10% (`deteccao_precoce.precisao_top`, média dos cortes). A alternativa sem modelo
   é esperar: ordenar os produtos pelas unidades vendidas desde o lançamento até à origem + k dias e marcar o
   top-10% dessa ordenação. Em k = 0 a regra só usa os talões D1–14, que o modelo também conhece; à medida que k
   cresce, junta vendas da própria janela e a precisão sobe até perto de 1. A curva de espera dá essa precisão
   para k = 0..69 (média dos cortes). A antecedência equivalente de um modelo é o menor k em que a regra sem
   modelo iguala a sua precisão: são os dias de vendas que o modelo poupa. É 0 quando a regra, já na origem,
   ordena tão bem como o modelo.
   Os alertas (`aceleracao_forte`, percentil 90 das previsões fora da dobra do treino) avaliam-se à parte: precisão =
   verdadeiros positivos / alertas e cobertura = verdadeiros positivos / produtos do top-10% real.

2. Persistência dos alertas por atributo (z-score robusto, |z| >= 3, src/analise/indicadores.py)
   Um alerta na semana s é persistente se a média do crescimento homólogo nas 4 semanas seguintes fica afastada
   da linha de base da semana s (mediana e MAD escalado das 52 semanas anteriores, a mesma do z-score) por pelo
   menos 1 MAD, no mesmo sentido do alerta. A taxa de base é a mesma medida nas semanas sem alerta, e lift =
   taxa de persistência / taxa de base. Só entram semanas cujas 4 seguintes já terminaram e têm valor.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.analise.deteccao_precoce import PERCENTIL_ALERTA, precisao_top
from src.analise.indicadores import JANELA_Z, MIN_Z
from src.analise.variaveis import DIAS_ALVO

ALERTA_PRODUTO = "aceleracao_forte"
TOLERANCIA = 1e-9
SEMANAS_PERSISTENCIA, LIMIAR_PERSISTENCIA = 4, 1.0
DIRECOES = {"subida_anomala": 1, "queda_anomala": -1}
COLUNAS_ANTECEDENCIA = ["modelo_codigo", "n_cortes", "n_top10", "n_alertas", "n_verdadeiros", "precisao_alertas",
                        "cobertura_alertas", "prec_top10_modelo", "prec_top10_vendas_d14", "antecedencia_equivalente_dias"]
COLUNAS_CURVA = ["dias_espera", "n_cortes", "precisao_media"]
COLUNAS_PERSISTENCIA = ["tipo", "direcao", "n_alertas", "n_avaliaveis", "n_persistentes", "taxa_persistencia",
                        "taxa_base", "lift"]


# ====================================================================== 1. antecedência (produto)
def acumulado_na_janela(var: pd.DataFrame, compras: pd.DataFrame) -> pd.DataFrame:
    """Unidades acumuladas desde a origem: uma linha por produto com alvo conhecido, colunas k = 1..70 (dias)."""
    p = var.loc[var["alvo_d14_d84"].notna(), ["produto_key", "data_origem"]]
    c = compras.groupby(["produto_key", "dia"], as_index=False)["unidades"].sum().merge(p, on="produto_key")
    c["k"] = (pd.to_datetime(c["dia"]) - pd.to_datetime(c["data_origem"])).dt.days
    c = c[(c["k"] >= 0) & (c["k"] < DIAS_ALVO)]
    diario = c.pivot_table(index="produto_key", columns="k", values="unidades", aggfunc="sum", fill_value=0)
    diario = diario.reindex(index=p["produto_key"].to_numpy(), columns=range(DIAS_ALVO), fill_value=0)
    acumulado = diario.cumsum(axis=1).astype("float64")
    acumulado.columns = range(1, DIAS_ALVO + 1)
    return acumulado


def curva_espera_por_corte(var: pd.DataFrame, prev: pd.DataFrame, compras: pd.DataFrame,
                           q: float = PERCENTIL_ALERTA) -> pd.DataFrame:
    """Precisão no top-10% da regra sem modelo, por corte e por dias de espera k = 0..69."""
    acumulado = acumulado_na_janela(var, compras)
    vendas_d14 = var.set_index("produto_key")[["tal_d1_7", "tal_d8_14"]].sum(axis=1).astype("float64")
    linhas = []
    for corte, g in prev[prev["valor_real"].notna()].groupby("data_corte"):
        y = g.drop_duplicates("produto_key").set_index("produto_key")["valor_real"]
        top = y >= y.quantile(q)
        base = vendas_d14.reindex(y.index).fillna(0.0)
        janela = acumulado.reindex(y.index, fill_value=0)
        for k in range(DIAS_ALVO):
            score = base + (janela[k] if k else 0.0)
            marcados = score >= score.quantile(q)
            linhas.append({"data_corte": corte, "dias_espera": k,
                           "precisao": float((marcados & top).sum() / marcados.sum())})
    return pd.DataFrame(linhas, columns=["data_corte", "dias_espera", "precisao"])


def curva_espera(por_corte: pd.DataFrame) -> pd.DataFrame:
    """Média dos cortes, por dias de espera."""
    c = por_corte.groupby("dias_espera")["precisao"].agg(["count", "mean"]).reset_index()
    return c.rename(columns={"count": "n_cortes", "mean": "precisao_media"})[COLUNAS_CURVA]


def resumo_antecedencia(prev: pd.DataFrame, curva: pd.DataFrame, q: float = PERCENTIL_ALERTA) -> pd.DataFrame:
    """Por modelo (origens de 2019 agregadas): alertas, precisão no top-10% e antecedência equivalente."""
    media = curva.set_index("dias_espera")["precisao_media"]
    linhas = []
    for modelo, g in prev[prev["valor_real"].notna()].groupby("modelo_codigo"):
        cortes = list(g.groupby("data_corte"))
        top = pd.concat([gc["valor_real"] >= gc["valor_real"].quantile(q) for _, gc in cortes])
        alerta = g["classe_alerta"].eq(ALERTA_PRODUTO)
        n_alertas, n_top = int(alerta.sum()), int(top.sum())
        vp = int((alerta & top.reindex(g.index)).sum())
        prec = float(np.mean([precisao_top(gc["valor_real"].to_numpy(), gc["valor_previsto"].to_numpy(), q)
                              for _, gc in cortes]))
        igualada = media.index[media >= prec - TOLERANCIA]
        linhas.append({
            "modelo_codigo": modelo, "n_cortes": len(cortes), "n_top10": n_top, "n_alertas": n_alertas,
            "n_verdadeiros": vp, "precisao_alertas": vp / n_alertas if n_alertas else np.nan,
            "cobertura_alertas": vp / n_top if n_top else np.nan, "prec_top10_modelo": prec,
            "prec_top10_vendas_d14": float(media.get(0, np.nan)),
            "antecedencia_equivalente_dias": int(igualada.min()) if len(igualada) else None})
    return pd.DataFrame(linhas, columns=COLUNAS_ANTECEDENCIA)


def avaliar_antecedencia(var: pd.DataFrame, prev: pd.DataFrame,
                         compras: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Curva de espera e resumo da antecedência. Sem previsões com alvo conhecido (data de referência anterior ao
    primeiro corte com teste), devolve as duas tabelas vazias, com as colunas."""
    if prev.empty or "valor_real" not in prev.columns or not prev["valor_real"].notna().any():
        return pd.DataFrame(columns=COLUNAS_CURVA), pd.DataFrame(columns=COLUNAS_ANTECEDENCIA)
    curva = curva_espera(curva_espera_por_corte(var, prev, compras))
    return curva, resumo_antecedencia(prev, curva)


# ====================================================================== 2. persistência (atributo)
def linha_de_base(r: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mediana e MAD escalado (1,4826) das 52 semanas anteriores, com a regra do z-score de indicadores.py."""
    med, mad = np.full(len(r), np.nan), np.full(len(r), np.nan)
    for i in range(len(r)):
        if np.isnan(r[i]):
            continue
        hist = r[max(0, i - JANELA_Z):i]
        hist = hist[~np.isnan(hist)]
        if len(hist) < MIN_Z:
            continue
        med[i] = np.median(hist)
        mad[i] = 1.4826 * np.median(np.abs(hist - med[i]))
    return med, mad


def persistencia_por_semana(ind: pd.DataFrame, semanas: int = SEMANAS_PERSISTENCIA) -> pd.DataFrame:
    """Por atributo x semana com z: alerta e desvio padronizado da média das `semanas` seguintes (z_futuro)."""
    partes = []
    for chave, s in ind.groupby("atributo_key"):
        s = s.set_index("semana").sort_index().asfreq("7D")
        g = s["crescimento_homologo"].to_numpy(dtype="float64")
        med, mad = linha_de_base(g)
        futuro = pd.Series(g).rolling(semanas).mean().shift(-semanas).to_numpy()   # média de g[s+1 .. s+semanas]
        with np.errstate(divide="ignore", invalid="ignore"):
            z_futuro = np.where(mad > 0, (futuro - med) / mad, np.nan)
        partes.append(pd.DataFrame({"atributo_key": chave, "semana": s.index, "alerta": s["alerta"].to_numpy(),
                                    "z_futuro": z_futuro}))
    out = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=["atributo_key", "semana", "alerta",
                                                                                     "z_futuro"])
    return out[out["alerta"].notna()]


def resumo_persistencia(por_semana: pd.DataFrame, tipos: pd.Series,
                        limiar: float = LIMIAR_PERSISTENCIA) -> pd.DataFrame:
    """Taxa de persistência dos alertas, taxa de base e lift, por tipo de atributo e no total."""
    d = por_semana.assign(tipo=por_semana["atributo_key"].map(tipos))
    linhas = []
    for tipo in ["categoria", "cor", "tecido", "todos"]:
        t = d if tipo == "todos" else d[d["tipo"] == tipo]
        normais = t[(t["alerta"] == "normal") & t["z_futuro"].notna()]
        for direcao, sinal in DIRECOES.items():
            alertas = t[t["alerta"] == direcao]
            avaliaveis = alertas[alertas["z_futuro"].notna()]
            persistentes = int((sinal * avaliaveis["z_futuro"] >= limiar).sum())
            taxa = persistentes / len(avaliaveis) if len(avaliaveis) else np.nan
            base = float((sinal * normais["z_futuro"] >= limiar).mean()) if len(normais) else np.nan
            linhas.append({"tipo": tipo, "direcao": direcao, "n_alertas": len(alertas), "n_avaliaveis": len(avaliaveis),
                           "n_persistentes": persistentes, "taxa_persistencia": taxa, "taxa_base": base,
                           "lift": taxa / base if base and not np.isnan(taxa) else np.nan})
    return pd.DataFrame(linhas, columns=COLUNAS_PERSISTENCIA)
