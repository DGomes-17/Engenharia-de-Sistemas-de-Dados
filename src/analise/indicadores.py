"""Indicadores de tendência por atributo (categoria, cor, tecido) x semana — Fase 5.

Função pura `calcular_indicadores` (sem acesso a bases). Para a linha da semana s (segunda-feira), só
usa informação disponível no FIM dessa semana (instante t = s + 7 dias): talões com dia < t, pares ativos
de semanas <= s, Google Trends de semanas <= s. É isto que os testes anti-fuga verificam (alterar dados a
partir de t não muda a linha da semana s).

Definições (seguem a análise exploratória, testes 2b/4, e a proposta técnica §7.B):
  intensidade      i_s = unidades nos pares ativos / pares ativos       (só com >= 30 pares ativos)
  crescimento      g_s = log(i_s + 0,05) - log(i_{s-52} + 0,05)        (homólogo; = resíduo do sazonal ingénuo)
  momentum_14d     taxa(t, 14) - taxa(t - 364, 14), com taxa(f, d) = log(talões em [f-d, f) / pares ativos médios + 0,05)
                   ATENÇÃO (auditoria da Fase 8, B1): o numerador são os talões de TODOS os pares do atributo
                   (diario_por_atributo), incluindo pares fora da janela ativa; o denominador são só os pares
                   ativos. É a definição do teste exploratório 2b, mantida; limitação metodológica documentada.
  aceleracao_7d    [taxa(t,7) - taxa(t-364,7)] - [taxa(t-7,7) - taxa(t-371,7)]
  zscore_anomalia  (g_s - mediana) / (1,4826 x MAD) dos resíduos das 52 semanas ANTERIORES (>= 26 valores)
  alerta           |z| >= 3 -> subida_anomala / queda_anomala; caso contrário normal
  interesse_homologo_gt (só descritivo) média das últimas 4 semanas do índice - mesmas 4 semanas do ano anterior
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

from src.analise.painel import MIN_PARES

EPS = 0.05
LIMIAR_Z = 3.0
JANELA_Z, MIN_Z = 52, 26
W = pd.Timedelta(weeks=1)

COLUNAS = ["atributo_key", "semana", "pares_ativos", "unidades_fidelizadas_ativas", "cobertura_suficiente",
           "intensidade", "crescimento_homologo", "momentum_14d", "aceleracao_7d", "residuo_sazonal",
           "zscore_anomalia", "alerta", "interesse_homologo_gt"]


def _zscore_robusto(r: pd.Series) -> pd.Series:
    """z_t com mediana e MAD das 52 semanas anteriores (exclui a própria semana)."""
    z = pd.Series(np.nan, index=r.index)
    valores = r.to_numpy()
    for i in range(len(valores)):
        if np.isnan(valores[i]):
            continue
        hist = valores[max(0, i - JANELA_Z):i]
        hist = hist[~np.isnan(hist)]
        if len(hist) < MIN_Z:
            continue
        med = np.median(hist)
        mad = 1.4826 * np.median(np.abs(hist - med))
        if mad > 0:
            z.iloc[i] = (valores[i] - med) / mad
    return z


def _taxas(dias: pd.Series, pares: pd.Series, fins: pd.DatetimeIndex, n_dias: int) -> np.ndarray:
    """log(talões em [f - n, f) / pares ativos médios nessas semanas + EPS) para cada f em `fins`.

    `dias`: unidades diárias (índice diário contínuo, zeros incluídos); `pares`: pares ativos por semana
    (segundas-feiras). Os fins são segundas-feiras, por isso a janela cobre exatamente n/7 semanas.
    Janelas fora dos dados disponíveis, ou com menos de MIN_PARES pares em média, dão NaN.
    """
    inicio, fim_dados = dias.index[0], dias.index[-1]
    cum = np.concatenate([[0.0], dias.to_numpy().cumsum()])         # cum[i] = soma dos i primeiros dias
    a = ((fins - pd.Timedelta(days=n_dias)) - inicio).days.to_numpy()
    b = ((fins - pd.Timedelta(days=1)) - inicio).days.to_numpy()
    valido = (a >= 0) & (b <= (fim_dados - inicio).days)
    soma = np.where(valido, cum[np.clip(b + 1, 0, len(cum) - 1)] - cum[np.clip(a, 0, len(cum) - 1)], np.nan)
    p = np.zeros(len(fins))
    for k in range(1, n_dias // 7 + 1):                              # semanas f-7, f-14, ...
        p = p + pares.reindex(fins - pd.Timedelta(days=7 * k), fill_value=0).to_numpy(dtype=float)  # sem pares = 0
    p = p / (n_dias // 7)
    ok = valido & np.isfinite(p) & (p >= MIN_PARES)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(ok, np.log(soma / np.where(ok, p, 1.0) + EPS), np.nan)


def calcular_indicadores(semanal: pd.DataFrame, diario: pd.DataFrame, gt: pd.DataFrame, ref: date) -> pd.DataFrame:
    """Uma linha por atributo x semana (semanas já terminadas em `ref`).

    semanal: atributo_key, semana, pares_ativos, unidades   (painel agregado)
    diario:  atributo_key, dia, unidades                     (talões de todos os pares)
    gt:      atributo_key, semana, indice_interesse          (NULL = indisponível)
    """
    ref_ts = pd.Timestamp(ref)
    semanal = semanal[semanal["semana"] + W <= ref_ts]
    diario = diario[diario["dia"] < ref_ts]
    gt = gt[gt["semana"] + W <= ref_ts]
    inicio_taloes = diario["dia"].min() if len(diario) else None      # 1.º dia com talões (todas as séries)
    linhas = []
    for chave, s in semanal.groupby("atributo_key"):
        s = s.set_index("semana").sort_index()
        idx = pd.date_range(s.index.min(), s.index.max(), freq="7D")
        pares = s["pares_ativos"].reindex(idx, fill_value=0)
        unid = s["unidades"].reindex(idx, fill_value=0)
        cobertura = pares >= MIN_PARES
        intens = (unid / pares).where(cobertura)
        y = np.log(intens + EPS)
        cresc = y - y.shift(52)
        z = _zscore_robusto(cresc)
        alerta = pd.Series(np.where(z >= LIMIAR_Z, "subida_anomala",
                                    np.where(z <= -LIMIAR_Z, "queda_anomala", "normal")), index=idx).where(z.notna())

        # momentum e aceleração a partir dos talões diários (fim da janela = fim da semana s)
        d = diario[diario["atributo_key"] == chave].set_index("dia")["unidades"]
        if inicio_taloes is not None:
            dias = d.reindex(pd.date_range(inicio_taloes, ref_ts - pd.Timedelta(days=1)), fill_value=0).astype(float)
            fins = idx + W
            um_ano, ano_semana = pd.Timedelta(days=364), pd.Timedelta(days=371)
            m14 = _taxas(dias, pares, fins, 14) - _taxas(dias, pares, fins - um_ano, 14)
            m7 = _taxas(dias, pares, fins, 7) - _taxas(dias, pares, fins - um_ano, 7)
            m7_ant = _taxas(dias, pares, fins - W, 7) - _taxas(dias, pares, fins - ano_semana, 7)
            acel = m7 - m7_ant
        else:
            m14 = acel = np.full(len(idx), np.nan)

        # Google Trends (só descritivo): últimas 4 semanas vs as mesmas 4 semanas do ano anterior
        g = gt[gt["atributo_key"] == chave].set_index("semana")["indice_interesse"]
        if len(g):
            g = g.reindex(pd.date_range(g.index.min(), max(g.index.max(), idx.max()), freq="7D"))
            media4 = g.rolling(4, min_periods=4).mean()
            gt_hom = (media4 - media4.shift(52)).reindex(idx)
        else:
            gt_hom = pd.Series(np.nan, index=idx)

        linhas.append(pd.DataFrame({
            "atributo_key": chave, "semana": idx, "pares_ativos": pares.to_numpy(),
            "unidades_fidelizadas_ativas": unid.to_numpy(), "cobertura_suficiente": cobertura.to_numpy(),
            "intensidade": intens.to_numpy(), "crescimento_homologo": cresc.to_numpy(),
            "momentum_14d": m14, "aceleracao_7d": acel, "residuo_sazonal": cresc.to_numpy(),
            "zscore_anomalia": z.to_numpy(), "alerta": alerta.to_numpy(), "interesse_homologo_gt": gt_hom.to_numpy()}))
    if not linhas:
        return pd.DataFrame(columns=COLUNAS)
    out = pd.concat(linhas, ignore_index=True)[COLUNAS]
    out[["pares_ativos", "unidades_fidelizadas_ativas"]] = out[["pares_ativos", "unidades_fidelizadas_ativas"]].astype("int64")
    return out
