"""Experiência isolada: intervalos de previsão empíricos do M2, com cobertura medida (pré-registo P-12, parte A; E34).

Desenho fixado em docs/ideias.md (P-12) antes de correr:
  * modelo P_M2_TALOES na configuração oficial (deteccao_precoce.py); cortes de 2018 (experiencia_robustez.py) e de
    2019 (deteccao_precoce.py); variáveis de ml.variaveis_produto_d14, lidas como na experiência de robustez;
  * em cada corte: previsão pontual ŷ de `previsoes_por_corte(var, corte, com_alertas=False)` e previsões fora da
    dobra do treino de `previsoes_fora_da_dobra(treino)` (K = 5, semente 0);
  * resíduos r = log1p(y) − log1p(ŷ fora da dobra), um por produto do treino;
  * intervalo de nível 1 − α: [máx(0; expm1(log1p(ŷ) + q(α/2))); expm1(log1p(ŷ) + q(1 − α/2))], com
    q = np.quantile(r, ·) (interpolação linear); 80 % (quantis 0,10 e 0,90) e 95 % (0,025 e 0,975); um par de quantis
    por corte, com todo o treino;
  * métricas só sobre os produtos de teste com alvo: cobertura (l ≤ y ≤ u), falhas acima (y > u) e abaixo (y < l),
    largura média, fatores e^q e *interval score* médio (Gneiting & Raftery, 2007), em unidades e dividido pela média
    de y do corte.

Nome: «intervalo empírico pelos resíduos fora da dobra». Não é a predição conformal por divisão nem o CV+, e não tem a
cobertura mínima que esses métodos provam em amostra finita: sem permutabilidade entre o treino e as coortes
seguintes, não se espera cobertura nominal, e é isso que se mede.

Só leitura: a ligação ao DW é aberta com `default_transaction_read_only=on`, as consultas são SELECT, e não se
regista nenhuma execução em ctl.execucao. Grava um CSV (G_intervalos_previsao.csv, Anexo G) e imprime o resumo MD5 das
tabelas de resultados antes e depois, as verificações registadas e a leitura. A parte B (atributo) é opcional no
registo e não é executada aqui.

Uso (a partir da raiz do projeto, com o DW a correr):
    python -m src.analise.experiencia_intervalos
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.analise.deteccao_precoce import (CORTES_AVALIACAO, PERCENTIL_ALERTA, metricas, previsoes_fora_da_dobra,
                                          previsoes_por_corte, treino_e_teste)
from src.analise.experiencia_robustez import CORTES_2018, ler_variaveis
from src.config import RAIZ_PROJETO, carregar_config
from src.utils.bd import criar_engine

MODELO = "P_M2_TALOES"
PERIODOS = {"2018": CORTES_2018, "2019": CORTES_AVALIACAO}
NIVEIS = (0.80, 0.95)
QUANTIS = {0.80: (0.10, 0.90), 0.95: (0.025, 0.975)}
ALFAS = {0.80: 0.20, 0.95: 0.05}
BANDAS = {0.80: (Fraction(3, 4), Fraction(17, 20)), 0.95: (Fraction(37, 40), Fraction(39, 40))}
TOLERANCIA = 1e-9
METRICAS_2018 = ("wape", "spearman", "prec_top10", "smape", "rmse")
TABELAS_MD5 = ("dw.fact_previsao", "dw.fact_tendencia_atributo", "ml.avaliacao_deteccao", "ml.antecedencia_deteccao",
               "ml.persistencia_alertas", "ml.comparacao_atributo", "ml.robustez_deteccao", "ml.robustez_leitura")
SAIDA = RAIZ_PROJETO / "docs" / "relatorio" / "anexos" / "repositorio" / "G_intervalos_previsao.csv"
COLUNAS = ["periodo", "data_corte", "nivel", "n_treino", "n", "q_inf", "q_sup", "fator_inf", "fator_sup", "cobertura",
           "falhas_acima", "falhas_abaixo", "largura_media", "media_real", "interval_score", "interval_score_relativo"]
FRASE_ACIMA = "cobre menos, sobretudo por vendas acima do intervalo, no sentido da deriva de nível já documentada"
FRASE_ABAIXO = ("cobre menos, sobretudo por vendas abaixo do intervalo: a deriva de nível não explica a falta de "
                "cobertura")
FRASE_SEM_ASSIMETRIA = "cobre menos, sem assimetria clara: a ligação à deriva não se sustenta"
NOMES_CLASSE = {"calibrado": "calibrado", "cobre menos": "cobre menos do que o nominal",
                "cobre mais": "cobre mais do que o nominal (intervalo conservador)"}


# ====================================================================== intervalos (funções puras)
def residuos(y, yh_fora) -> np.ndarray:
    """r = log1p(y) − log1p(ŷ fora da dobra), um por produto do treino."""
    return np.log1p(np.asarray(y, dtype="float64")) - np.log1p(np.asarray(yh_fora, dtype="float64"))


def quantis(r, nivel: float) -> tuple[float, float]:
    """Quantis α/2 e 1 − α/2 dos resíduos (np.quantile, interpolação linear, a predefinição)."""
    inf, sup = QUANTIS[nivel]
    return float(np.quantile(r, inf)), float(np.quantile(r, sup))


def limites(yh, q_inf: float, q_sup: float) -> tuple[np.ndarray, np.ndarray]:
    """[máx(0; expm1(log1p(ŷ) + q_inf)); expm1(log1p(ŷ) + q_sup)], em unidades."""
    base = np.log1p(np.asarray(yh, dtype="float64"))
    return np.maximum(0.0, np.expm1(base + q_inf)), np.expm1(base + q_sup)


def interval_score(y, l, u, alfa: float) -> np.ndarray:
    """IS = (u − l) + (2/α)(l − y)·1{y < l} + (2/α)(y − u)·1{y > u} (Gneiting & Raftery, 2007), por observação."""
    y, l, u = (np.asarray(a, dtype="float64") for a in (y, l, u))
    return (u - l) + (2 / alfa) * (l - y) * (y < l) + (2 / alfa) * (y - u) * (y > u)


def avaliar_intervalo(y, l, u, nivel: float) -> dict:
    """Cobertura, falhas, largura e *interval score* de um intervalo (só produtos com alvo)."""
    y, l, u = (np.asarray(a, dtype="float64") for a in (y, l, u))
    score = interval_score(y, l, u, ALFAS[nivel])
    media = float(y.mean())
    return {"n": int(len(y)), "cobertura": float(np.mean((l <= y) & (y <= u))), "falhas_acima": int((y > u).sum()),
            "falhas_abaixo": int((y < l).sum()), "largura_media": float(np.mean(u - l)), "media_real": media,
            "interval_score": float(score.mean()), "interval_score_relativo": float(score.mean() / media)}


# ====================================================================== experiência
def intervalos_do_corte(var: pd.DataFrame, corte: pd.Timestamp) -> tuple[list[dict], pd.DataFrame, dict]:
    """Intervalos do M2 num corte. Devolve (uma linha de métricas por nível, previsões e limites por produto do teste,
    info com o tamanho do treino e o limiar P90 das previsões fora da dobra)."""
    treino, teste = treino_e_teste(var, corte)
    prev, _ = previsoes_por_corte(var, corte, com_alertas=False)
    m2 = prev[prev["modelo_codigo"] == MODELO].reset_index(drop=True)
    if treino.empty or m2.empty:
        raise ValueError(f"corte {corte.date()} sem treino ou sem teste: o desenho registado precisa dos 8 cortes")
    fora = previsoes_fora_da_dobra(treino)[MODELO]
    r = residuos(treino["alvo_d14_d84"].to_numpy(), fora)
    yh, y = m2["valor_previsto"].to_numpy(dtype="float64"), m2["valor_real"].to_numpy(dtype="float64")
    detalhe = pd.DataFrame({"produto_key": m2["produto_key"].to_numpy(), "data_corte": corte, "valor_previsto": yh,
                            "valor_real": y})
    com_alvo = ~np.isnan(y)
    linhas = []
    for nivel in NIVEIS:
        q_inf, q_sup = quantis(r, nivel)
        l, u = limites(yh, q_inf, q_sup)
        detalhe[f"l_{round(nivel * 100)}"], detalhe[f"u_{round(nivel * 100)}"] = l, u
        linhas.append({"periodo": str(corte.year), "data_corte": corte.date(), "nivel": nivel, "n_treino": len(treino),
                       "q_inf": q_inf, "q_sup": q_sup, "fator_inf": float(np.exp(q_inf)),
                       "fator_sup": float(np.exp(q_sup)),
                       **avaliar_intervalo(y[com_alvo], l[com_alvo], u[com_alvo], nivel)})
    info = {"n_treino": len(treino), "n_teste": len(teste), "limiar_p90": float(np.quantile(fora, PERCENTIL_ALERTA))}
    return linhas, detalhe, info


def calcular(var: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Tabela por período × corte × nível (colunas de COLUNAS) e, para as verificações, as previsões por produto e o
    limiar P90 de cada corte."""
    linhas, detalhes, limiares = [], [], {}
    for periodo, cortes in PERIODOS.items():
        for corte in cortes:
            ls, detalhe, info = intervalos_do_corte(var, corte)
            linhas += ls
            detalhes.append(detalhe.assign(periodo=periodo))
            limiares[pd.Timestamp(corte)] = info["limiar_p90"]
    return pd.DataFrame(linhas)[COLUNAS], {"previsoes": pd.concat(detalhes, ignore_index=True), "limiares": limiares}


# ====================================================================== verificações antes de ler (registadas)
def verificar_2019(prev: pd.DataFrame, limiares: dict, oficial: pd.DataFrame) -> dict:
    """ŷ do M2 de 2019 igual a dw.fact_previsao (diferença máxima ≤ 1e-9) e classe ŷ ≥ np.quantile(fora da dobra, 0,9)
    igual a classe_alerta, em todos os produtos."""
    p = prev[["produto_key", "data_corte", "valor_previsto"]].copy()
    p["data_corte"] = pd.to_datetime(p["data_corte"])
    limiar = p["data_corte"].map(limiares).to_numpy(dtype="float64")
    p["classe"] = np.where(p["valor_previsto"].to_numpy(dtype="float64") >= limiar, "aceleracao_forte", "sem_alerta")
    o = oficial[["produto_key", "data_corte", "valor_previsto", "classe_alerta"]].copy()
    o["data_corte"] = pd.to_datetime(o["data_corte"])
    m = p.merge(o, on=["produto_key", "data_corte"], how="outer", suffixes=("", "_oficial"), indicator=True)
    ambos = (m["_merge"] == "both").to_numpy()
    dif = (float(np.max(np.abs(m.loc[ambos, "valor_previsto"].to_numpy(dtype="float64")
                               - m.loc[ambos, "valor_previsto_oficial"].to_numpy(dtype="float64"))))
           if ambos.any() else float("nan"))
    classes = int((m.loc[ambos, "classe"] != m.loc[ambos, "classe_alerta"]).sum())
    em_falta = int((~ambos).sum())
    return {"produtos": int(len(p)), "em_falta": em_falta, "diferenca_maxima": dif, "classes_diferentes": classes,
            "ok": bool(em_falta == 0 and dif <= TOLERANCIA and classes == 0)}


def verificar_2018(prev: pd.DataFrame, oficial: pd.DataFrame) -> list[str]:
    """Cortes × métricas em que as métricas do M2 recalculadas em 2018 diferem de ml.avaliacao_deteccao, variante
    retroativo_2018 (ou faltam de um dos lados). `prev`: só produtos com alvo."""
    o = oficial.copy()
    o["data_corte"] = pd.to_datetime(o["data_corte"])
    o = o.set_index("data_corte")
    diferencas = []
    cortes = sorted(set(pd.to_datetime(prev["data_corte"])) | set(o.index))
    for corte in cortes:
        g = prev[pd.to_datetime(prev["data_corte"]) == corte]
        if g.empty or corte not in o.index:
            diferencas.append(f"{corte.date()} em falta")
            continue
        ref = o.loc[corte]
        if int(ref["n_teste"]) != len(g):
            diferencas.append(f"{corte.date()} n_teste")
        m = metricas(g["valor_real"].to_numpy(dtype="float64"), g["valor_previsto"].to_numpy(dtype="float64"))
        for k in METRICAS_2018:
            if not np.isclose(m[k], float(ref[k]), rtol=0, atol=TOLERANCIA):
                diferencas.append(f"{corte.date()} {k}")
    return diferencas


# ====================================================================== regra de leitura (parte A)
def classificar(media: Fraction, banda: tuple[Fraction, Fraction]) -> str:
    inf, sup = banda
    return "calibrado" if inf <= media <= sup else "cobre menos" if media < inf else "cobre mais"


def frase_cobre_menos(acima: int, total: int) -> str:
    """Ligação à deriva, com as falhas dos 4 cortes juntas: ≥ 2/3 acima, ≤ 1/3 acima, ou entre os dois (exato)."""
    if 3 * acima >= 2 * total:
        return FRASE_ACIMA
    if 3 * acima <= total:
        return FRASE_ABAIXO
    return FRASE_SEM_ASSIMETRIA


def _pct(x: float, casas: int = 1) -> str:
    return f"{100 * x:.{casas}f}".replace(".", ",") + " %"


def _banda(nivel: float) -> str:
    return "[" + "; ".join(_pct(float(b), 0 if (b * 100).denominator == 1 else 1) for b in BANDAS[nivel]) + "]"


def leitura(tabela: pd.DataFrame) -> pd.DataFrame:
    """Aplica a regra registada a cada período × nível, à média das coberturas dos cortes (aritmética exata)."""
    linhas = []
    for (periodo, nivel), g in tabela.groupby(["periodo", "nivel"], sort=True):
        coberturas = [Fraction(int(n) - int(a) - int(b), int(n))
                      for n, a, b in zip(g["n"], g["falhas_acima"], g["falhas_abaixo"])]
        media = sum(coberturas, Fraction(0)) / len(coberturas)
        inf, sup = BANDAS[nivel]
        na_banda = sum(inf <= c <= sup for c in coberturas)
        classe = classificar(media, BANDAS[nivel])
        acima, abaixo = int(g["falhas_acima"].sum()), int(g["falhas_abaixo"].sum())
        frase = frase_cobre_menos(acima, acima + abaixo) if classe == "cobre menos" else NOMES_CLASSE[classe]
        secundaria = " (leitura secundária)" if nivel == 0.95 else ""
        texto = (f"{periodo}, intervalo de {round(nivel * 100)} %{secundaria}: {NOMES_CLASSE[classe]} (cobertura média "
                 f"de {_pct(float(media))}; {na_banda} de {len(coberturas)} cortes em {_banda(nivel)}).")
        if classe == "cobre menos":
            texto += (f" Falhas dos {len(coberturas)} cortes juntas: {acima} acima e {abaixo} abaixo do intervalo "
                      f"({_pct(acima / (acima + abaixo))} acima): {frase}.")
        linhas.append({"periodo": periodo, "nivel": nivel, "n_cortes": len(coberturas),
                       "cobertura_media": float(media), "cortes_na_banda": int(na_banda), "classe": classe,
                       "falhas_acima": acima, "falhas_abaixo": abaixo, "falhas_total": acima + abaixo,
                       "fracao_acima": acima / (acima + abaixo) if acima + abaixo else float("nan"),
                       "frase": frase, "texto": texto})
    return pd.DataFrame(linhas)


# ====================================================================== base de dados (só leitura) e saída
def resumo_md5(c: Connection) -> pd.DataFrame:
    """Resumo por SELECT das tabelas de resultados (regras comuns às P-11, P-12 e P-14 a P-18): número de linhas e
    MD5 das linhas em texto, ordenadas."""
    linhas = []
    for tabela in TABELAS_MD5:
        n, md5 = c.execute(text(f"SELECT count(*), md5(coalesce(string_agg(t::text, E'\\n' ORDER BY t::text), '')) "
                                f"FROM {tabela} t")).one()
        linhas.append({"tabela": tabela, "linhas": int(n), "md5": md5})
    return pd.DataFrame(linhas)


def md5_global(resumo: pd.DataFrame) -> str:
    return hashlib.md5("".join(f"{r.tabela};{r.linhas};{r.md5}\n" for r in resumo.itertuples()).encode()).hexdigest()


def resumos_iguais(antes: pd.DataFrame, depois: pd.DataFrame) -> bool:
    return antes.reset_index(drop=True).equals(depois.reset_index(drop=True))


def ler_previsoes_oficiais(c: Connection) -> pd.DataFrame:
    return pd.read_sql(text("""
        SELECT f.produto_key, d.data AS data_corte, f.valor_previsto, f.classe_alerta
        FROM dw.fact_previsao f
        JOIN dw.dim_modelo m ON m.modelo_key = f.modelo_key
        JOIN dw.dim_data d ON d.data_key = f.data_corte_treino_key
        WHERE m.codigo = :modelo AND m.nivel = 'produto' AND f.atributo_key = -2
        ORDER BY d.data, f.produto_key"""), c, params={"modelo": MODELO})


def ler_metricas_2018(c: Connection) -> pd.DataFrame:
    return pd.read_sql(text("SELECT data_corte, n_teste, wape, spearman, prec_top10, smape, rmse "
                            "FROM ml.avaliacao_deteccao WHERE variante = 'retroativo_2018' AND modelo_codigo = :modelo "
                            "ORDER BY data_corte"), c, params={"modelo": MODELO})


def escrever_csv(tabela: pd.DataFrame, caminho: Path) -> None:
    """Como os G_*.csv: vírgula, cabeçalho, fim de linha LF, precisão total (a representação mais curta e exata)."""
    tabela.to_csv(caminho, index=False, lineterminator="\n", encoding="utf-8")


def executar(saida: Path = SAIDA) -> dict:
    t0 = time.perf_counter()
    cfg = carregar_config()
    dw = criar_engine(cfg.dw, connect_args={"options": "-c default_transaction_read_only=on"})
    try:
        with dw.connect() as c:
            antes = resumo_md5(c)
            var = ler_variaveis(c)
            oficial_2019 = ler_previsoes_oficiais(c)
            oficial_2018 = ler_metricas_2018(c)
        if var.empty or oficial_2019.empty or oficial_2018.empty:
            raise RuntimeError("faltam ml.variaveis_produto_d14, as previsões do M2 em dw.fact_previsao ou a variante "
                               "retroativo_2018: corra primeiro a análise e a experiência de robustez")
        tabela, extra = calcular(var)
        prev = extra["previsoes"]
        v2019 = verificar_2019(prev[prev["periodo"] == "2019"], extra["limiares"],
                               oficial_2019[pd.to_datetime(oficial_2019["data_corte"]).isin(PERIODOS["2019"])])
        v2018 = verificar_2018(prev[(prev["periodo"] == "2018") & prev["valor_real"].notna()], oficial_2018)
        with dw.connect() as c:
            depois = resumo_md5(c)
    finally:
        dw.dispose()
    verificacoes_ok = v2019["ok"] and not v2018 and len(oficial_2019) == v2019["produtos"]
    if verificacoes_ok:
        escrever_csv(tabela, saida)
    return {"antes": antes, "depois": depois, "v2019": v2019, "v2018": v2018, "n_oficial_2019": len(oficial_2019),
            "verificacoes_ok": verificacoes_ok, "tabela": tabela if verificacoes_ok else None,
            "leitura": leitura(tabela) if verificacoes_ok else None, "segundos": time.perf_counter() - t0}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Experiência P-12 (parte A): intervalos de previsão empíricos do M2, "
                                                 "com cobertura medida. Só leitura.")
    parser.add_argument("--saida", type=Path, default=SAIDA)
    args = parser.parse_args(argv)
    r = executar(args.saida)
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 400):
        for nome in ("antes", "depois"):
            print(f"Resumo MD5 {nome} (global {md5_global(r[nome])}):")
            print(r[nome].to_string(index=False))
        print(f"Resumos MD5 antes e depois iguais: {resumos_iguais(r['antes'], r['depois'])}")
        print(f"\nVerificação 2019 (ŷ e classe_alerta do M2 contra dw.fact_previsao; {r['n_oficial_2019']} linhas "
              f"oficiais): {r['v2019']}")
        print(f"Verificação 2018 (métricas do M2 contra retroativo_2018): "
              f"{'iguais' if not r['v2018'] else 'DIFERENTES: ' + ', '.join(r['v2018'])}")
        if not r["verificacoes_ok"]:
            print("\nVerificações registadas falharam: os resultados não se leem nem se gravam.")
            return 1
        print(f"\nCSV gravado em {Path(args.saida).resolve()}")
        print("\nIntervalos por corte e nível:")
        print(r["tabela"].to_string(index=False))
        print("\nLeitura registada (parte A):")
        print(r["leitura"].drop(columns=["texto"]).to_string(index=False))
        for t in r["leitura"]["texto"]:
            print(f"  {t}")
        resumo = r["tabela"].groupby(["periodo", "nivel"])[["cobertura", "largura_media", "interval_score",
                                                             "interval_score_relativo", "fator_inf", "fator_sup"]].mean()
        print("\nMédias dos 4 cortes (descritivo):")
        print(resumo.to_string())
    print(f"\nTempo de execução: {r['segundos']:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
