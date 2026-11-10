"""Avaliação das previsões por atributo — Fase 6.

Métricas por tipo x horizonte x modelo x período (calculadas só sobre previsões com valor real):
  MAE               média de |ŷ - y| na escala log(intensidade + 0,05) (a da análise exploratória)
  ganho vs B0 puro  1 - MAE / MAE do sazonal ingénuo puro NAS MESMAS LINHAS (comparação emparelhada),
                    com IC 95% por bootstrap em blocos de 4 semanas de origens (400 réplicas, semente fixa)
  ganho vs B0 const idem face ao sazonal ingénuo com constante
  MASE              média de |ŷ - y| / escala; escala = média de |y_s - y_s-52| das semanas terminadas antes
                    da origem (erro do sazonal ingénuo dentro da amostra; mesma definição da vista SQL)
  WAPE, viés        na escala da intensidade (exp(ŷ) - 0,05, truncada em 0): soma |erro| / soma real e
                    (soma previsto - soma real) / soma real
  sMAPE, RMSE       (D-09, ADR-0011) também na escala da intensidade: média de 2|ŷ - y| / (|y| + |ŷ|), com 0
                    quando y = ŷ = 0, e raiz do erro quadrático médio. Sem IC (como o MASE e o WAPE); não usam
                    sorteios, por isso os IC do ganho não mudam
Os períodos são reportados em separado: "2019" (as origens da análise exploratória) e
"2019-12-23_a_2020-02" (origens posteriores, não usadas na análise exploratória; amostra pequena).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.analise.deteccao_precoce import rmse, smape
from src.analise.previsao import EPS

REPLICAS, BLOCO_DIAS, SEMENTE = 400, 28, 7


def escala_mase(tendencia: pd.DataFrame) -> pd.DataFrame:
    """Para cada atributo e semana s: média de |y - y[-52]| das semanas <= s (acumulada)."""
    t = tendencia.sort_values(["atributo_key", "semana"])
    linhas = []
    for k, g in t.groupby("atributo_key"):
        s = np.log(g.set_index("semana")["intensidade"] + EPS)
        s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="7D"))
        erro = (s - s.shift(52)).abs()
        media = erro.expanding().mean().where(erro.expanding().count() > 0)
        linhas.append(pd.DataFrame({"atributo_key": k, "semana": media.index, "escala": media.to_numpy()}))
    return pd.concat(linhas, ignore_index=True)


def _intensidade(y):
    return np.clip(np.exp(y) - EPS, 0, None)


def metricas(prev: pd.DataFrame, escalas: pd.DataFrame) -> pd.DataFrame:
    p = prev.dropna(subset=["y", "previsto"]).copy()
    p["erro"] = (p["previsto"] - p["y"]).abs()
    # escala do MASE: semanas terminadas antes da origem (última semana observada = origem - 7)
    p["semana_escala"] = p["origem"] - pd.Timedelta(weeks=1)
    p = p.merge(escalas.rename(columns={"semana": "semana_escala"}), on=["atributo_key", "semana_escala"], how="left")
    chave = ["tipo", "horizonte", "periodo", "atributo_key", "origem"]
    b0 = p[p["modelo_codigo"] == "A_B0_PURO"].set_index(chave)["erro"].rename("erro_b0")
    bc = p[p["modelo_codigo"] == "A_B0_CONST"].set_index(chave)["erro"].rename("erro_b0c")
    p = p.join(b0, on=chave).join(bc, on=chave)
    rng = np.random.default_rng(SEMENTE)
    linhas = []
    for (tipo, h, periodo, codigo), g in p.groupby(["tipo", "horizonte", "periodo", "modelo_codigo"]):
        e, e0, ec = g["erro"].to_numpy(), g["erro_b0"].to_numpy(), g["erro_b0c"].to_numpy()
        blocos = ((g["origem"] - g["origem"].min()).dt.days // BLOCO_DIAS).to_numpy()
        ub = np.unique(blocos)
        pos = {b: np.flatnonzero(blocos == b) for b in ub}
        ganhos = []
        if len(ub) > 1:
            for _ in range(REPLICAS):
                idx = np.concatenate([pos[b] for b in rng.choice(ub, len(ub))])
                ganhos.append(1 - e[idx].mean() / e0[idx].mean())
        real, previsto = _intensidade(g["y"].to_numpy()), _intensidade(g["previsto"].to_numpy())
        linhas.append({
            "tipo": tipo, "horizonte": h, "modelo_codigo": codigo, "periodo": periodo, "n": len(g),
            "n_origens": g["origem"].nunique(), "mae": e.mean(), "mae_b0_puro": e0.mean(),
            "ganho_vs_b0_puro": 1 - e.mean() / e0.mean(), "ganho_vs_b0_const": 1 - e.mean() / ec.mean(),
            "ic95_inf": np.percentile(ganhos, 2.5) if ganhos else None,
            "ic95_sup": np.percentile(ganhos, 97.5) if ganhos else None,
            "mase": float((g["erro"] / g["escala"]).mean()),
            "wape": float(np.abs(previsto - real).sum() / real.sum()),
            "vies": float((previsto.sum() - real.sum()) / real.sum()),
            "smape": smape(real, previsto), "rmse": rmse(real, previsto)})
    return pd.DataFrame(linhas)
