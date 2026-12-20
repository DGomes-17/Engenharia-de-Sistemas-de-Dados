"""Experiência isolada de robustez da deteção precoce por produto (pré-registo P-04 a P-06; emenda ao ADR-0010).

Avalia os modelos do catálogo em 4 cortes de 2018 nunca usados (variante `retroativo_2018` em
ml.avaliacao_deteccao) e acrescenta duas referências fora do catálogo, nos cortes de 2018 e de 2019:
  R_LOGLINEAR_D14   log1p(alvo) = a + b · log1p(talões D1–14), ajustada só no treino de cada corte
  R_REGRA_D14       regra sem modelo: ordenar pelos talões D1–14 (k = 0 da curva de espera, D-03). Não está nas
                    unidades do alvo, por isso só tem Spearman e precisão no top-10%
As referências dos cortes de 2019 ficam na variante `referencia_2019` (a variante `oficial` é a da etapa deteccao).

Diferenças entre modelos (média dos cortes de a − média dos cortes de b), com IC de 95% por bootstrap por
conglomerado: em cada corte sorteiam-se, com reposição, as semanas de lançamento da coorte de teste; o mesmo sorteio
serve a todos os modelos (comparação emparelhada); método dos percentis, 2 000 réplicas, semente 0. Resultado em
ml.robustez_deteccao; as leituras pré-registadas (docs/ideias.md, P-04 a P-06) ficam em ml.robustez_leitura.

Não altera dim_modelo, fact_previsao, os alertas nem os dashboards. Usa ml.variaveis_produto_d14 e confirma que as
métricas recalculadas de 2019 são iguais às da variante oficial (as duas tabelas vêm da mesma execução).

Uso (a partir da raiz do projeto, depois da etapa deteccao da análise):
    python -m src.analise.experiencia_robustez --data-referencia 2020-02-24
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import date

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.analise.deteccao_precoce import (CORTES_AVALIACAO, INGENUO, MIN_TESTE, MODELOS, metricas,
                                          precisao_top, previsoes_por_corte, treino_e_teste, wape)
from src.config import Config, carregar_config
from src.etl.loaders import loader
from src.utils import controlo
from src.utils.bd import criar_engine

CORTES_2018 = pd.to_datetime(["2018-01-01", "2018-04-01", "2018-07-01", "2018-10-01"])
PERIODOS = {"2018": CORTES_2018, "2019": CORTES_AVALIACAO}
VARIANTES = {"2018": "retroativo_2018", "2019": "referencia_2019"}
LOGLINEAR, REGRA = "R_LOGLINEAR_D14", "R_REGRA_D14"
CATALOGO = [*MODELOS, INGENUO]
M0, M1, M2, M3 = "P_M0", "P_M1_GT", "P_M2_TALOES", "P_M3_TALOES_GT"
COMPARACOES = [(M2, M0), (M1, M0), (M3, M2), (M2, REGRA), (M2, LOGLINEAR)]
METRICAS = ("wape", "spearman", "prec_top10")
MAIOR_E_MELHOR = {"wape": False, "spearman": True, "prec_top10": True}
SO_ORDENACAO = {REGRA}                           # sem WAPE, sMAPE nem RMSE
REPLICAS, SEMENTE, ALFA = 2000, 0, 0.05
TOLERANCIA = 1e-9
COLUNAS_IC = ["periodo", "modelo_a", "modelo_b", "metrica", "n_cortes", "n_teste", "media_a", "media_b", "diferenca",
              "ic95_inf", "ic95_sup", "cortes_a_melhor", "replicas", "semente"]
COLUNAS_LEITURA = ["hipotese", "periodo", "regra", "resultado", "detalhe"]


# ====================================================================== previsões (funções puras)
def vendas_d14(df: pd.DataFrame) -> np.ndarray:
    return df[["tal_d1_7", "tal_d8_14"]].sum(axis=1).astype("float64").to_numpy()


def referencia_loglinear(treino: pd.DataFrame, teste: pd.DataFrame) -> np.ndarray:
    """Regressão de log1p(alvo) em log1p(talões D1–14), ajustada no treino; previsão em unidades (>= 0)."""
    x, y = np.log1p(vendas_d14(treino)), np.log1p(treino["alvo_d14_d84"].astype("float64").to_numpy())
    if len(x) < 2 or np.ptp(x) == 0:
        return np.full(len(teste), float(np.expm1(y.mean())))
    b, a = np.polyfit(x, y, 1)
    return np.expm1(a + b * np.log1p(vendas_d14(teste))).clip(min=0)


def semana_de_lancamento(datas: pd.Series) -> pd.Series:
    d = pd.to_datetime(datas).dt.normalize()
    return d - pd.to_timedelta(d.dt.day_of_week, unit="D")


def previsoes(var: pd.DataFrame, cortes) -> pd.DataFrame:
    """Previsões dos modelos do catálogo e das duas referências, só para produtos com alvo conhecido, com a semana de
    lançamento (o conglomerado do bootstrap). Uma linha por modelo x corte x produto."""
    lancamento = var.set_index("produto_key")["data_lancamento"]
    partes = []
    for corte in cortes:
        prev, _ = previsoes_por_corte(var, corte, com_alertas=False)
        if prev.empty:
            continue
        treino, teste = treino_e_teste(var, corte)
        base = {"produto_key": teste["produto_key"].to_numpy(), "data_corte": corte,
                "valor_real": teste["alvo_d14_d84"].astype("float64").to_numpy()}
        partes += [prev[["modelo_codigo", "produto_key", "data_corte", "valor_previsto", "valor_real"]],
                   pd.DataFrame({"modelo_codigo": LOGLINEAR, **base, "valor_previsto": referencia_loglinear(treino, teste)}),
                   pd.DataFrame({"modelo_codigo": REGRA, **base, "valor_previsto": vendas_d14(teste)})]
    if not partes:
        return pd.DataFrame(columns=["modelo_codigo", "produto_key", "data_corte", "valor_previsto", "valor_real",
                                     "semana_lancamento"])
    p = pd.concat(partes, ignore_index=True)
    p = p[p["valor_real"].notna()].copy()
    p["semana_lancamento"] = semana_de_lancamento(p["produto_key"].map(lancamento)).to_numpy()
    return p


def metricas_por_corte(prev: pd.DataFrame, n_treino: dict) -> pd.DataFrame:
    """Métricas por modelo x corte (como avaliar: cortes com pelo menos MIN_TESTE produtos com alvo)."""
    linhas = []
    for (codigo, corte), g in prev.groupby(["modelo_codigo", "data_corte"], sort=True):
        if len(g) < MIN_TESTE:
            continue
        m = metricas(g["valor_real"].to_numpy(), g["valor_previsto"].to_numpy())
        if codigo in SO_ORDENACAO:
            m.update(wape=None, smape=None, rmse=None)
        linhas.append({"modelo_codigo": codigo, "data_corte": pd.Timestamp(corte).date(),
                       "n_treino": 0 if codigo == REGRA else n_treino.get(pd.Timestamp(corte), 0), "n_teste": len(g), **m})
    return pd.DataFrame(linhas, columns=["modelo_codigo", "data_corte", "n_treino", "n_teste", "wape", "spearman",
                                         "prec_top10", "smape", "rmse"])


# ====================================================================== bootstrap por conglomerado
def _metrica(nome: str, y: np.ndarray, yh: np.ndarray) -> float:
    if nome == "wape":
        return wape(y, yh)
    if nome == "spearman":
        return float(spearmanr(y, yh)[0])
    return precisao_top(y, yh)


def _por_corte(prev: pd.DataFrame, modelos: list[str]) -> list[dict]:
    """Por corte: alvo, previsões alinhadas por produto e as linhas de cada semana de lançamento."""
    dados = []
    for corte, g in prev.groupby("data_corte", sort=True):
        largo = g.pivot_table(index="produto_key", columns="modelo_codigo", values="valor_previsto", aggfunc="first")
        info = g.drop_duplicates("produto_key").set_index("produto_key").loc[largo.index]
        if len(largo) < MIN_TESTE or any(m not in largo.columns for m in modelos):
            continue
        grupos = pd.factorize(info["semana_lancamento"])[0]
        dados.append({"corte": corte, "y": info["valor_real"].to_numpy(dtype="float64"),
                      "yh": {m: largo[m].to_numpy(dtype="float64") for m in modelos},
                      "linhas": [np.flatnonzero(grupos == k) for k in range(grupos.max() + 1)]})
    return dados


def _tabela(dados: list[dict], modelos: list[str], indices=None, so_ordenacao=SO_ORDENACAO) -> np.ndarray:
    """Métricas [corte, modelo, métrica]; `indices` (uma lista de linhas por corte) aplica um sorteio. Os modelos de
    `so_ordenacao` ficam sem WAPE."""
    t = np.full((len(dados), len(modelos), len(METRICAS)), np.nan)
    for j, d in enumerate(dados):
        idx = slice(None) if indices is None else indices[j]
        y = d["y"][idx]
        for i, m in enumerate(modelos):
            yh = d["yh"][m][idx]
            for k, nome in enumerate(METRICAS):
                if not (nome == "wape" and m in so_ordenacao):
                    t[j, i, k] = _metrica(nome, y, yh)
    return t


def bootstrap(dados: list[dict], modelos: list[str], replicas: int = REPLICAS, semente: int = SEMENTE,
              so_ordenacao=SO_ORDENACAO) -> np.ndarray:
    """Métricas de cada réplica [réplica, corte, modelo, métrica]: em cada corte, as semanas de lançamento são
    sorteadas com reposição; o mesmo sorteio serve a todos os modelos."""
    rng = np.random.default_rng(semente)
    out = np.empty((replicas, len(dados), len(modelos), len(METRICAS)))
    for r in range(replicas):
        indices = [np.concatenate([d["linhas"][g] for g in rng.integers(0, len(d["linhas"]), len(d["linhas"]))])
                   for d in dados]
        out[r] = _tabela(dados, modelos, indices, so_ordenacao)
    return out


def intervalos(prev: pd.DataFrame, periodo: str, replicas: int = REPLICAS, semente: int = SEMENTE,
               comparacoes=COMPARACOES, so_ordenacao=SO_ORDENACAO) -> pd.DataFrame:
    """Diferença média a − b e IC 95% para cada comparação e métrica, num período.

    `comparacoes` e `so_ordenacao` (modelos sem WAPE) têm por omissão os valores da P-06; a P-10 alarga-os à
    referência `R_EMPRESA_D14` (src/analise/experiencia_empresa_d14.py). O sorteio depende só das semanas de
    lançamento de cada corte, por isso as comparações da P-06 não mudam quando se acrescentam outras."""
    modelos = sorted({m for par in comparacoes for m in par})
    dados = _por_corte(prev, modelos)
    if not dados:
        return pd.DataFrame(columns=COLUNAS_IC)
    pontual = _tabela(dados, modelos, so_ordenacao=so_ordenacao)
    reps = bootstrap(dados, modelos, replicas, semente, so_ordenacao)
    n_teste = int(sum(len(d["y"]) for d in dados))
    linhas = []
    for a, b in comparacoes:
        ia, ib = modelos.index(a), modelos.index(b)
        for k, nome in enumerate(METRICAS):
            if nome == "wape" and (a in so_ordenacao or b in so_ordenacao):
                continue
            por_corte_a, por_corte_b = pontual[:, ia, k], pontual[:, ib, k]
            dif = np.nanmean(reps[:, :, ia, k], axis=1) - np.nanmean(reps[:, :, ib, k], axis=1)
            inf, sup = np.nanquantile(dif, [ALFA / 2, 1 - ALFA / 2])
            melhor = por_corte_a > por_corte_b if MAIOR_E_MELHOR[nome] else por_corte_a < por_corte_b
            linhas.append({"periodo": periodo, "modelo_a": a, "modelo_b": b, "metrica": nome, "n_cortes": len(dados),
                           "n_teste": n_teste, "media_a": float(np.mean(por_corte_a)),
                           "media_b": float(np.mean(por_corte_b)),
                           "diferenca": float(np.mean(por_corte_a) - np.mean(por_corte_b)),
                           "ic95_inf": float(inf), "ic95_sup": float(sup), "cortes_a_melhor": int(melhor.sum()),
                           "replicas": replicas, "semente": semente})
    return pd.DataFrame(linhas, columns=COLUNAS_IC)


# ====================================================================== leituras pré-registadas (docs/ideias.md)
def _linha(ic: pd.DataFrame, periodo: str, a: str, b: str, metrica: str) -> pd.Series | None:
    s = ic[(ic["periodo"] == periodo) & (ic["modelo_a"] == a) & (ic["modelo_b"] == b) & (ic["metrica"] == metrica)]
    return None if s.empty else s.iloc[0]


def a_favor(linha: pd.Series) -> bool:
    """O IC exclui 0 a favor do modelo a."""
    return bool(linha["ic95_sup"] < 0) if not MAIOR_E_MELHOR[linha["metrica"]] else bool(linha["ic95_inf"] > 0)


def no_sentido(linha: pd.Series) -> bool:
    return bool(linha["diferenca"] < 0) if not MAIOR_E_MELHOR[linha["metrica"]] else bool(linha["diferenca"] > 0)


def _texto(linha: pd.Series) -> str:
    return (f"{linha['metrica']}: {linha['modelo_a']} − {linha['modelo_b']} = {linha['diferenca']:+.4f} "
            f"[IC 95% {linha['ic95_inf']:+.4f}; {linha['ic95_sup']:+.4f}]; melhor em "
            f"{linha['cortes_a_melhor']} de {linha['n_cortes']} cortes")


def _hipotese(linha: pd.Series, condicao_cortes: bool = True) -> str:
    """«confirmada», «não confirmada com significância» (sentido esperado, IC inclui 0) ou «refutada» (P-06).
    Com o sentido esperado e o IC a excluir 0, mas sem a condição dos cortes, fica «não confirmada»."""
    if not no_sentido(linha):
        return "refutada"
    if not a_favor(linha):
        return "não confirmada com significância"
    return "confirmada" if condicao_cortes else "não confirmada (condição dos cortes falha)"


def leituras(ic: pd.DataFrame) -> pd.DataFrame:
    """Aplica as regras de leitura P-04, P-05 e P-06 aos intervalos."""
    linhas = []

    def junta(hipotese, periodo, regra, resultado, detalhe):
        linhas.append({"hipotese": hipotese, "periodo": periodo, "regra": regra, "resultado": resultado,
                       "detalhe": detalhe})

    w = _linha(ic, "2019", M2, M0, "wape")
    if w is not None:
        cortes, sig = w["cortes_a_melhor"] >= 3, a_favor(w)
        resultado = ("mantém-se" if cortes and sig else "melhora em média, sem significância" if cortes
                     else "não cumpre a regra: IC exclui 0, mas menos de 3 cortes" if sig else "sai do relatório")
        junta("P-05", "2019", "WAPE do M2 < M0 em >= 3 de 4 cortes E IC de M2 − M0 exclui 0", resultado, _texto(w))
    for a, b in ((M1, M0), (M3, M2)):
        ls = [x for x in (_linha(ic, "2019", a, b, m) for m in METRICAS) if x is not None]
        if ls:
            n = sum(a_favor(x) for x in ls)
            junta("P-04", "2019", f"GT ajuda se o IC de {a} − {b} excluir 0 a favor em >= 2 de 3 métricas",
                  "ajuda" if n >= 2 else "sem ganho consistente", f"{n} de {len(ls)} métricas; " +
                  " | ".join(_texto(x) for x in ls))
    w = _linha(ic, "2018", M2, M0, "wape")
    if w is not None:
        junta("H1", "2018", "WAPE do M2 < M0 em >= 3 de 4 cortes de 2018 (com o IC de M2 − M0)",
              _hipotese(w, w["cortes_a_melhor"] >= 3), _texto(w))
    t = _linha(ic, "2018", M2, REGRA, "prec_top10")
    if t is not None:
        junta("H2", "2018", "top-10% do M2 > regra sem modelo (k = 0), média dos cortes, IC exclui 0", _hipotese(t),
              _texto(t))
    for periodo in ("2018", "2019"):
        r = _linha(ic, periodo, M2, LOGLINEAR, "wape")
        if r is not None:
            junta("P-06 log-linear", periodo, "M2 bate a referência log-linear se WAPE menor em >= 3 de 4 cortes",
                  "bate" if r["cortes_a_melhor"] >= 3 else "não bate", _texto(r))
    return pd.DataFrame(linhas, columns=COLUNAS_LEITURA)


# ====================================================================== base de dados
def ler_variaveis(c: Connection) -> pd.DataFrame:
    var = pd.read_sql(text("SELECT * FROM ml.variaveis_produto_d14 ORDER BY produto_key"), c)
    for col in ("data_lancamento", "data_origem", "data_fim_alvo"):
        var[col] = pd.to_datetime(var[col])
    var["alvo_d14_d84"] = var["alvo_d14_d84"].astype("float64")
    return var


def diferencas_da_oficial(recalculadas: pd.DataFrame, oficial: pd.DataFrame) -> list[str]:
    """Modelo x corte do catálogo em que as métricas recalculadas de 2019 diferem das da variante oficial (ou faltam
    de um dos lados)."""
    chave = ["modelo_codigo", "data_corte"]
    novo = recalculadas[recalculadas["modelo_codigo"].isin(CATALOGO)][chave + list(METRICAS)].copy()
    oficial = oficial[chave + list(METRICAS)].copy()
    for df in (novo, oficial):
        df["data_corte"] = pd.to_datetime(df["data_corte"])
    m = novo.merge(oficial, on=chave, how="outer", suffixes=("", "_oficial"), indicator=True)
    diferente = m["_merge"] != "both"
    for k in METRICAS:
        diferente |= ~np.isclose(m[k].astype("float64"), m[f"{k}_oficial"].astype("float64"), rtol=0,
                                 atol=TOLERANCIA, equal_nan=True)
    return [f"{r.modelo_codigo} {r.data_corte.date()}" for r in m[diferente].itertuples()]


def calcular(var: pd.DataFrame, replicas: int = REPLICAS) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(métricas por variante x modelo x corte, intervalos, leituras) dos dois períodos. As métricas de 2019 incluem
    os modelos do catálogo, para a comparação com a variante oficial; não se guardam (ver `a_guardar`)."""
    met, ics = [], []
    for periodo, cortes in PERIODOS.items():
        prev = previsoes(var, cortes)
        n_treino = {corte: len(treino_e_teste(var, corte)[0]) for corte in cortes}
        met.append(metricas_por_corte(prev, n_treino).assign(variante=VARIANTES[periodo]))
        ics.append(intervalos(prev, periodo, replicas))
    ic = pd.concat(ics, ignore_index=True)
    return pd.concat(met, ignore_index=True), ic, leituras(ic)


def a_guardar(met: pd.DataFrame) -> pd.DataFrame:
    """Os modelos do catálogo nos cortes de 2019 já estão na variante oficial: só se guardam as referências."""
    return met[~((met["variante"] == VARIANTES["2019"]) & met["modelo_codigo"].isin(CATALOGO))]


def executar(ref: date, cfg: Config | None = None, replicas: int = REPLICAS) -> dict[str, pd.DataFrame]:
    t0 = time.perf_counter()
    cfg = cfg or carregar_config()
    dw = criar_engine(cfg.dw)
    execucao_id = controlo.iniciar_execucao(dw, "analise", "experiencia_robustez", "completo", ref,
                                            {"data_referencia": ref.isoformat(), "replicas": replicas,
                                             "semente": SEMENTE})
    try:
        with dw.begin() as c:
            var = ler_variaveis(c)
            if var.empty:
                raise RuntimeError("ml.variaveis_produto_d14 vazio: corra primeiro a etapa deteccao")
            todas, ic, leit = calcular(var, replicas)
            oficial = pd.read_sql(text("SELECT modelo_codigo, data_corte, wape, spearman, prec_top10 "
                                       "FROM ml.avaliacao_deteccao WHERE variante = 'oficial'"), c)
            if oficial.empty:
                raise RuntimeError("ml.avaliacao_deteccao sem a variante oficial: corra primeiro a etapa deteccao")
            diferentes = diferencas_da_oficial(todas[todas["variante"] == VARIANTES["2019"]], oficial)
            if diferentes:
                raise RuntimeError("ml.variaveis_produto_d14 e a variante oficial de ml.avaliacao_deteccao não vêm da "
                                   f"mesma execução (diferem em {', '.join(diferentes[:5])}): corra de novo a etapa "
                                   "deteccao")
            met = a_guardar(todas)
            c.execute(text("DELETE FROM ml.avaliacao_deteccao WHERE variante = ANY(:v)"),
                      {"v": list(VARIANTES.values())})
            loader.copiar(c, "ml.avaliacao_deteccao", met.assign(execucao_id=execucao_id)[
                ["variante", "modelo_codigo", "data_corte", "n_treino", "n_teste", "wape", "spearman", "prec_top10",
                 "smape", "rmse", "execucao_id"]])
            c.execute(text("DELETE FROM ml.robustez_deteccao"))
            loader.copiar(c, "ml.robustez_deteccao", ic.assign(execucao_id=execucao_id))
            c.execute(text("DELETE FROM ml.robustez_leitura"))
            loader.copiar(c, "ml.robustez_leitura", leit.assign(execucao_id=execucao_id))
    except BaseException as erro:              # também as interrupções (ETL-05)
        controlo.registar_falha(dw, execucao_id, "experiencia_robustez", erro)
        raise
    else:
        controlo.terminar_execucao(dw, execucao_id, "sucesso", linhas_carregadas=len(met) + len(ic) + len(leit),
                                   mensagem=f"{len(met)} métricas, {len(ic)} intervalos e {len(leit)} leituras em "
                                            f"{time.perf_counter() - t0:.0f} s")
        return {"metricas": met, "intervalos": ic, "leituras": leit}
    finally:
        dw.dispose()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Experiência: robustez da deteção precoce (cortes de 2018, "
                                                 "referências e IC; P-04 a P-06).")
    parser.add_argument("--data-referencia", type=date.fromisoformat, default=date(2020, 2, 24))
    parser.add_argument("--replicas", type=int, default=REPLICAS)
    args = parser.parse_args(argv)
    r = executar(args.data_referencia, replicas=args.replicas)
    with pd.option_context("display.width", 200, "display.max_colwidth", 120):
        print("Métricas médias dos cortes por período e modelo:")
        m = r["metricas"].groupby(["variante", "modelo_codigo"])[["wape", "spearman", "prec_top10"]].mean()
        print(m.round(3).to_string())
        print("\nDiferenças a − b (média dos cortes) e IC 95%:")
        print(r["intervalos"][["periodo", "modelo_a", "modelo_b", "metrica", "diferenca", "ic95_inf", "ic95_sup",
                               "cortes_a_melhor"]].round(4).to_string(index=False))
        print("\nLeituras pré-registadas:")
        print(r["leituras"][["hipotese", "periodo", "resultado"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
