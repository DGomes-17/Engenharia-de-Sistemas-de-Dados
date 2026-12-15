"""Experiência P-08 (RM7, C01): monitorização retrospetiva da deriva dos modelos por atributo.

Pré-registo: docs/ideias.md, «P-08 — Monitorização retrospetiva da deriva dos modelos por atributo»; decisões de
interpretação fixadas antes de calcular as frações em docs/auditoria/2026-12-14-excelencia/resultados_monitorizacao.md
(commit d1e9ab8, anterior a este código).

Lê a vista dw.vw_monitorizacao_modelo (script 18), que aplica a regra do registo: em cada série tipo x modelo x
horizonte do nível atributo, a janela que termina na origem o_k junta as 4 origens o_{k-3} … o_k; o MAE da janela é a
soma dos erros de todas as linhas a dividir pelo número de linhas, para o modelo e para o A_B0_PURO nas mesmas linhas;
`deriva` = MAE do modelo >= MAE do A_B0_PURO, em precisão dupla e sem margem. Este script não recalcula a marca:
  * junta a cada janela o grupo fixado no registo (A: as 13 séries em que o modelo bate o sazonal ingénuo em 2019 com o
    IC de 95 % do ganho acima de 0; B: as outras 41);
  * verifica as contagens do desenho (2 724 janelas, 2 538 / 102 / 84 por período, 611 e 29 no grupo A, 1 927 e 55 no
    grupo B, janelas do período seguinte por série) antes de ler;
  * conta as janelas assinaladas (a = grupo A em 2019; s = grupo A no período seguinte), aplica a regra de leitura em
    aritmética inteira e escreve o texto fixado; o grupo B é só descritivo;
  * descreve, para cada série do grupo A, o primeiro alerta depois de 2019-12-16 (contando as janelas de transição);
  * grava G_monitorizacao_janelas.csv (as 2 724 janelas, precisão total) e G_monitorizacao_resumo.csv.

Só leitura: lê o DW com SELECT em transações READ ONLY, não regista execuções em ctl e não escreve em nenhuma base.
Antes e depois do cálculo regista um resumo MD5 (por SELECT) das 8 tabelas das regras comuns, de dw.dim_modelo, de
dw.dim_data e da própria vista; se os dois diferirem, ou se as verificações falharem, não grava os CSV.

Uso (a partir da raiz do projeto, com a stack a correr):
    python -m src.analise.experiencia_monitorizacao               # calcula, verifica e grava os 2 CSV do Anexo G
    python -m src.analise.experiencia_monitorizacao --so-md5      # só o resumo MD5
    python -m src.analise.experiencia_monitorizacao --sem-gravar  # calcula e verifica, sem gravar
"""
from __future__ import annotations

import argparse
import itertools
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection

from src.analise import experiencia_limiares as el
from src.config import RAIZ_PROJETO, carregar_config
from src.utils.bd import criar_engine

# ---------------------------------------------------------------------- desenho registado (P-08)
TIPOS = ("categoria", "cor", "tecido")
HORIZONTES = (1, 4, 8)
REFERENCIA = "A_B0_PURO"
MODELOS = ("A_B0_CONST", "A_ETS", "A_GT", "A_MOMENTUM", "A_MOMENTUM_ACEL", "A_MOMENTUM_GT")
MODELOS_GT = ("A_GT", "A_MOMENTUM_GT")
P2019, PTRANSICAO, PSEGUINTE = "2019", "transição", "2019-12-23_a_2020-02"
PERIODOS = (P2019, PTRANSICAO, PSEGUINTE)
DEPOIS_DA_FRONTEIRA = (PTRANSICAO, PSEGUINTE)

_MOMENTUM = ("A_MOMENTUM", "A_MOMENTUM_ACEL", "A_MOMENTUM_GT")
GRUPO_A: frozenset[tuple[str, str, int]] = frozenset(
    {("categoria", m, h) for m in _MOMENTUM for h in HORIZONTES}
    | {("cor", m, 1) for m in _MOMENTUM}
    | {("tecido", "A_MOMENTUM_ACEL", 1)})

JANELAS_POR_PERIODO = {P2019: 2538, PTRANSICAO: 102, PSEGUINTE: 84}
JANELAS_TOTAL = 2724
SERIES_TOTAL = 54
JANELAS_GRUPO = {("A", P2019): 611, ("A", PSEGUINTE): 29, ("B", P2019): 1927, ("B", PSEGUINTE): 55}
SERIES_GRUPO = {"A": 13, "B": 41}
SEGUINTE_POR_HORIZONTE = {1: 5, 4: 2, 8: 0}          # modelos sem GT; os modelos com GT não têm nenhuma
LIMITE_EMPATE = 1e-12

TABELAS_MD5 = el.TABELAS_MD5 + ("dw.dim_modelo", "dw.dim_data", "dw.vw_monitorizacao_modelo")
SAIDA = RAIZ_PROJETO / "docs" / "relatorio" / "anexos" / "repositorio"
CSV_JANELAS, CSV_RESUMO = "G_monitorizacao_janelas.csv", "G_monitorizacao_resumo.csv"
SERIE = ["tipo", "modelo_codigo", "horizonte"]
COLUNAS_VISTA = ["tipo", "modelo_codigo", "modelo_nome", "horizonte", "origem_inicial", "origem_final", "data_alerta",
                 "n_origens", "n", "mae", "mae_b0_puro", "ganho_vs_b0_puro", "deriva", "periodo", "execucao_id"]
COLUNAS_JANELAS = ["grupo", *COLUNAS_VISTA]
COLUNAS_RESUMO = ["nivel", "grupo", "periodo", "tipo", "modelo_codigo", "horizonte", "janelas", "janelas_assinaladas",
                  "fracao_assinaladas", "fracao_registada", "primeiro_alerta"]
COLUNAS_PRIMEIROS = ["tipo", "modelo_codigo", "horizonte", "janelas_depois", "assinaladas_depois", "primeiro_alerta",
                     "periodo_primeiro", "origem_final_primeiro"]


# ====================================================================== grupos e verificações
def grupo(tipo: str, modelo: str, horizonte: int) -> str:
    """Grupo fixado no registo: A para as 13 séries da lista, B para as outras."""
    return "A" if (tipo, modelo, int(horizonte)) in GRUPO_A else "B"


def com_grupo(vista: pd.DataFrame) -> pd.DataFrame:
    """As janelas da vista com a coluna `grupo` à frente, ordenadas por tipo, modelo, horizonte e origem final."""
    v = vista.sort_values(["tipo", "modelo_codigo", "horizonte", "origem_final"], kind="mergesort").reset_index(drop=True)
    v.insert(0, "grupo", [grupo(t, m, h) for t, m, h in zip(v["tipo"], v["modelo_codigo"], v["horizonte"])])
    return v[COLUNAS_JANELAS]


def _series(j: pd.DataFrame) -> set[tuple[str, str, int]]:
    return {(t, m, int(h)) for t, m, h in j[SERIE].drop_duplicates().itertuples(index=False, name=None)}


def verificar(janelas: pd.DataFrame) -> list[str]:
    """Verificações do desenho, antes de ler (lista vazia = passam)."""
    falhas = []
    j = janelas
    if len(j) != JANELAS_TOTAL:
        falhas.append(f"{len(j)} janelas (o desenho dá {JANELAS_TOTAL})")
    por_periodo = j.groupby("periodo").size().to_dict()
    if por_periodo != JANELAS_POR_PERIODO:
        falhas.append(f"janelas por período {por_periodo} (o desenho dá {JANELAS_POR_PERIODO})")
    esperadas = set(itertools.product(TIPOS, MODELOS, HORIZONTES))
    series = _series(j)
    if series != esperadas:
        falhas.append(f"séries a mais {sorted(series - esperadas)}, em falta {sorted(esperadas - series)}")
    if len(series) != SERIES_TOTAL:
        falhas.append(f"{len(series)} séries (o desenho dá {SERIES_TOTAL})")
    if not (j["n_origens"] == 4).all():
        falhas.append(f"{int((j['n_origens'] != 4).sum())} janelas sem 4 origens")
    por_grupo = {g: len({s for s in series if grupo(*s) == g}) for g in SERIES_GRUPO}
    if por_grupo != SERIES_GRUPO or {s for s in series if grupo(*s) == "A"} != set(GRUPO_A):
        falhas.append(f"séries por grupo {por_grupo} (o registo dá {SERIES_GRUPO})")
    for (g, p), n in JANELAS_GRUPO.items():
        obtido = int(((j["grupo"] == g) & (j["periodo"] == p)).sum())
        if obtido != n:
            falhas.append(f"grupo {g}, {p}: {obtido} janelas (o registo dá {n})")
    seguinte = j[j["periodo"] == PSEGUINTE].groupby(SERIE).size()
    for tipo, modelo, h in sorted(esperadas):
        esperado = 0 if modelo in MODELOS_GT else SEGUINTE_POR_HORIZONTE[h]
        obtido = int(seguinte.get((tipo, modelo, h), 0))
        if obtido != esperado:
            falhas.append(f"{tipo} {modelo} h={h}: {obtido} janelas do período seguinte (o desenho dá {esperado})")
    return falhas


# ====================================================================== contagem e regra de leitura
def contar(janelas: pd.DataFrame, nome_grupo: str, periodo: str) -> tuple[int, int]:
    """(janelas assinaladas, janelas) do grupo no período, com a marca `deriva` da vista."""
    sel = janelas[(janelas["grupo"] == nome_grupo) & (janelas["periodo"] == periodo)]
    return int(sel["deriva"].astype(bool).sum()), len(sel)


def h1_confirmada(k: int, n: int) -> bool:
    """H1: a = k/n <= 0,25, em aritmética inteira (4k <= n)."""
    return 4 * k <= n


def h2_confirmada(k: int, n: int) -> bool:
    """H2: s = k/n >= 0,50, em aritmética inteira (2k >= n)."""
    return 2 * k >= n


def num(n: int) -> str:
    """Inteiro com o espaço como separador dos milhares (1 927)."""
    return f"{int(n):,}".replace(",", " ")


def pct(k: int, n: int) -> str:
    """Percentagem com uma casa decimal e vírgula (24,9 %)."""
    return f"{100 * k / n:.1f}".replace(".", ",") + " %"


def leitura(k_a: int, n_a: int, k_s: int, n_s: int) -> tuple[str, str]:
    """Regra de leitura da P-08 e o texto fixado antes de calcular (resultados_monitorizacao.md, ponto 5)."""
    h1, h2 = h1_confirmada(k_a, n_a), h2_confirmada(k_s, n_s)
    ruidosa = (f"Regra ruidosa com janelas de 4 origens: nas 13 séries em que o modelo bate a referência no agregado "
               f"de 2019, a regra assinala {num(k_a)} de {num(n_a)} janelas de 2019 ({pct(k_a, n_a)}), mais de 1 em "
               "cada 4, num período em que estes modelos batem a referência no agregado; em produção daria alarmes a "
               "mais. Fica como limitação e proposta para produção; a janela não se muda aqui.")
    pouco = (f"Regra pouco sensível: no período de 2019-12-23 a 2020-02, em que o agregado já era desfavorável, ficam "
             f"assinaladas {num(k_s)} de {num(n_s)} janelas do grupo A ({pct(k_s, n_s)}), menos de metade.")
    if h1 and h2:
        return "mecanismo", (
            "Com a regra fixa da P-08 (janelas de 4 origens; alerta quando o MAE do modelo é maior ou igual ao do "
            "sazonal ingénuo nas mesmas linhas), o mecanismo comporta-se como descrito: nas 13 séries em que o modelo "
            f"bate a referência no agregado de 2019, ficam assinaladas {num(k_a)} de {num(n_a)} janelas de 2019 "
            f"({pct(k_a, n_a)}), e no período de 2019-12-23 a 2020-02 ficam assinaladas {num(k_s)} de {num(n_s)} "
            f"({pct(k_s, n_s)}); não é validação, porque o resultado agregado desse período já era conhecido (o "
            "momentum foi pior do que o sazonal ingénuo a 1 e a 4 semanas nos três tipos) e são "
            f"{num(n_s)} janelas sobrepostas.")
    if not h1 and h2:
        return "ruidosa", (
            f"{ruidosa} No período de 2019-12-23 a 2020-02 ficam assinaladas {num(k_s)} de {num(n_s)} janelas "
            f"({pct(k_s, n_s)}); o resultado agregado desse período já era conhecido, por isso este número mostra o "
            "mecanismo e não valida a regra.")
    if h1 and not h2:
        return "pouco_sensivel", (
            f"{pouco} Em 2019 ficam assinaladas {num(k_a)} de {num(n_a)} janelas do grupo A ({pct(k_a, n_a)}), dentro "
            "do limite de 1 em cada 4; as origens de 2019 serviram para escolher os modelos, por isso esta taxa é "
            "otimista.")
    return "ruidosa_e_pouco_sensivel", f"{ruidosa} {pouco}"


SABIDO = ("Nada disto é prova nova: as linhas são as da avaliação publicada, as origens de 2019 serviram para escolher "
          "os sinais, a referência e os modelos (a taxa de 2019 é, por isso, otimista), e o resultado agregado do "
          "período seguinte já era conhecido.")
ALCANCE = ("A monitorização é retrospetiva, sobre as previsões guardadas, e não diz se a rutura de março de 2020 seria "
           "assinalada: as previsões guardadas acabam nas semanas-alvo de fevereiro de 2020.")


def texto_publicar(janelas: pd.DataFrame) -> tuple[str, str]:
    """Código da leitura e o texto completo: leitura, o que já se sabia, grupo B (só descritivo) e alcance."""
    k_a, n_a = contar(janelas, "A", P2019)
    k_s, n_s = contar(janelas, "A", PSEGUINTE)
    k_b, n_b = contar(janelas, "B", P2019)
    k_bs, n_bs = contar(janelas, "B", PSEGUINTE)
    codigo, frase = leitura(k_a, n_a, k_s, n_s)
    grupo_b = (f"Nas outras 41 séries (grupo B), em que o modelo já não batia a referência no agregado de 2019, ficam "
               f"assinaladas {num(k_b)} de {num(n_b)} janelas de 2019 ({pct(k_b, n_b)}) e {num(k_bs)} de {num(n_bs)} "
               f"do período seguinte ({pct(k_bs, n_bs)}); aí, um alerta quer dizer que o modelo não bate a referência, "
               "e não deriva.")
    return codigo, " ".join([frase, SABIDO, grupo_b, ALCANCE])


# ====================================================================== resumo, primeiro alerta e empates
def _primeiro(sel: pd.DataFrame):
    marcadas = sel[sel["deriva"].astype(bool)].sort_values("origem_final", kind="mergesort")
    return marcadas.iloc[0] if len(marcadas) else None


def resumo(janelas: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por grupo x período x série (as 162, com as de 0 janelas) e uma por grupo e período (6)."""
    linhas = []
    series = sorted(itertools.product(TIPOS, MODELOS, HORIZONTES), key=lambda s: (grupo(*s), s))
    for g in ("A", "B"):
        for p in PERIODOS:
            for tipo, modelo, h in (s for s in series if grupo(*s) == g):
                sel = janelas[(janelas["tipo"] == tipo) & (janelas["modelo_codigo"] == modelo)
                              & (janelas["horizonte"] == h) & (janelas["periodo"] == p)]
                k, n = int(sel["deriva"].astype(bool).sum()), len(sel)
                primeiro = _primeiro(sel)
                linhas.append(dict(nivel="serie", grupo=g, periodo=p, tipo=tipo, modelo_codigo=modelo, horizonte=h,
                                   janelas=n, janelas_assinaladas=k, fracao_assinaladas=k / n if n else np.nan,
                                   fracao_registada=None,
                                   primeiro_alerta=primeiro["data_alerta"] if primeiro is not None else pd.NaT))
    registada = {("A", P2019): "a", ("A", PSEGUINTE): "s"}
    for g in ("A", "B"):
        for p in PERIODOS:
            k, n = contar(janelas, g, p)
            linhas.append(dict(nivel="grupo", grupo=g, periodo=p, tipo=None, modelo_codigo=None, horizonte=pd.NA,
                               janelas=n, janelas_assinaladas=k, fracao_assinaladas=k / n if n else np.nan,
                               fracao_registada=registada.get((g, p)), primeiro_alerta=pd.NaT))
    r = pd.DataFrame(linhas, columns=COLUNAS_RESUMO)
    for col in ("horizonte", "janelas", "janelas_assinaladas"):
        r[col] = r[col].astype("Int64")
    r["fracao_assinaladas"] = r["fracao_assinaladas"].astype("float64")
    r["primeiro_alerta"] = pd.to_datetime(r["primeiro_alerta"])
    return r


def primeiros_alertas(janelas: pd.DataFrame) -> pd.DataFrame:
    """Para cada série do grupo A: janelas e assinaladas com a origem final depois de 2019-12-16 (transição e período
    seguinte) e a data_alerta da primeira assinalada. Só descrição."""
    linhas = []
    for tipo, modelo, h in sorted(GRUPO_A):
        depois = janelas[(janelas["tipo"] == tipo) & (janelas["modelo_codigo"] == modelo) & (janelas["horizonte"] == h)
                         & janelas["periodo"].isin(DEPOIS_DA_FRONTEIRA)]
        primeiro = _primeiro(depois)
        linhas.append(dict(tipo=tipo, modelo_codigo=modelo, horizonte=h, janelas_depois=len(depois),
                           assinaladas_depois=int(depois["deriva"].astype(bool).sum()),
                           primeiro_alerta=primeiro["data_alerta"] if primeiro is not None else pd.NaT,
                           periodo_primeiro=primeiro["periodo"] if primeiro is not None else None,
                           origem_final_primeiro=primeiro["origem_final"] if primeiro is not None else pd.NaT))
    p = pd.DataFrame(linhas, columns=COLUNAS_PRIMEIROS)
    for col in ("primeiro_alerta", "origem_final_primeiro"):
        p[col] = pd.to_datetime(p[col])
    return p


def empates(janelas: pd.DataFrame, limite: float = LIMITE_EMPATE) -> pd.DataFrame:
    """Janelas com |mae − mae_b0_puro| <= limite, por grupo e período (os 6, com zeros)."""
    perto = (janelas["mae"].astype("float64") - janelas["mae_b0_puro"].astype("float64")).abs() <= limite
    linhas = [dict(grupo=g, periodo=p, janelas=int(((janelas["grupo"] == g) & (janelas["periodo"] == p)).sum()),
                   empates=int((perto & (janelas["grupo"] == g) & (janelas["periodo"] == p)).sum()))
              for g in ("A", "B") for p in PERIODOS]
    return pd.DataFrame(linhas, columns=["grupo", "periodo", "janelas", "empates"])


def grupo_a_na_comparacao(comparacao: pd.DataFrame) -> set[tuple[str, str, int]]:
    """Só informação: as séries que ml.comparacao_atributo dá hoje com ic95_inf > 0 em 2019 (os grupos não mudam)."""
    c = comparacao[(comparacao["periodo"] == P2019) & (comparacao["modelo_codigo"] != REFERENCIA)]
    c = c[pd.to_numeric(c["ic95_inf"], errors="coerce").astype("float64") > 0]
    return {(t, m, int(h)) for t, m, h in c[["tipo", "modelo_codigo", "horizonte"]].itertuples(index=False, name=None)}


# ====================================================================== cálculo completo (sem bases)
def calcular(vista: pd.DataFrame, comparacao: pd.DataFrame) -> dict:
    janelas = com_grupo(vista)
    falhas = verificar(janelas)
    atual = grupo_a_na_comparacao(comparacao)
    execucoes = janelas["execucao_id"].value_counts(dropna=False).sort_index()
    r = {"janelas": janelas, "falhas": falhas, "verificacoes_ok": not falhas, "empates": empates(janelas),
         "grupo_a_comparacao": atual, "grupo_a_comparacao_igual": atual == set(GRUPO_A),
         "execucoes_janelas": {("NULL" if pd.isna(k) else int(k)): int(v) for k, v in execucoes.items()},
         "leitura": None}
    if r["verificacoes_ok"]:
        r["k_a"], r["n_a"] = contar(janelas, "A", P2019)
        r["k_s"], r["n_s"] = contar(janelas, "A", PSEGUINTE)
        r["h1"], r["h2"] = h1_confirmada(r["k_a"], r["n_a"]), h2_confirmada(r["k_s"], r["n_s"])
        r["resumo"] = resumo(janelas)
        r["primeiros"] = primeiros_alertas(janelas)
        r["leitura"] = texto_publicar(janelas)
    return r


def gravar_csv(r: dict, pasta: Path) -> list[Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    caminhos = []
    for nome, df in ((CSV_JANELAS, r["janelas"]), (CSV_RESUMO, r["resumo"])):
        el.escrever_csv(df, pasta / nome)
        caminhos.append(pasta / nome)
    return caminhos


# ====================================================================== base de dados (só SELECT)
def _so_leitura(c: Connection) -> dict:
    c.execute(text("SET TRANSACTION READ ONLY"))
    linha = c.execute(text("SELECT current_database() AS base, current_setting('transaction_read_only') AS ro, "
                           "now() AS agora")).one()
    if linha.ro != "on":
        raise RuntimeError("a transação não está em modo só de leitura")
    return {"base": linha.base, "agora": linha.agora}


def resumo_md5(c: Connection) -> pd.DataFrame:
    linhas = []
    for tabela, sql in el.consultas_md5(TABELAS_MD5):
        r = c.execute(text(sql)).one()
        linhas.append({"tabela": tabela, "linhas": int(r.linhas), "md5": r.md5})
    return pd.DataFrame(linhas, columns=["tabela", "linhas", "md5"])


def ler_md5(engine) -> tuple[pd.DataFrame, dict]:
    with engine.connect() as c:
        estado = _so_leitura(c)
        r = resumo_md5(c)
        c.rollback()
    return r, estado


def ler_vista(c: Connection) -> pd.DataFrame:
    v = pd.read_sql(text(f"SELECT {', '.join(COLUNAS_VISTA)} FROM dw.vw_monitorizacao_modelo "
                         "ORDER BY tipo, modelo_codigo, horizonte, origem_final"), c)
    for col in ("origem_inicial", "origem_final", "data_alerta"):
        v[col] = pd.to_datetime(v[col])
    for col in ("mae", "mae_b0_puro", "ganho_vs_b0_puro"):
        v[col] = v[col].astype("float64")
    for col in ("horizonte", "n_origens", "n"):
        v[col] = v[col].astype("int64")
    v["deriva"] = v["deriva"].astype(bool)
    v["execucao_id"] = v["execucao_id"].astype("Int64")
    return v


def ler_comparacao(c: Connection) -> pd.DataFrame:
    return pd.read_sql(text("SELECT tipo, modelo_codigo, horizonte, periodo, ic95_inf, execucao_id "
                            "FROM ml.comparacao_atributo ORDER BY tipo, modelo_codigo, horizonte, periodo"), c)


def executar(saida: Path = SAIDA, gravar: bool = True) -> dict:
    t0 = time.perf_counter()
    engine = criar_engine(carregar_config().dw)
    try:
        md5_antes, estado_antes = ler_md5(engine)
        with engine.connect() as c:
            estado = _so_leitura(c)
            vista = ler_vista(c)
            comparacao = ler_comparacao(c)
            c.rollback()
        r = calcular(vista, comparacao)
        md5_depois, estado_depois = ler_md5(engine)
    finally:
        engine.dispose()
    r.update(md5_antes=md5_antes, md5_depois=md5_depois, md5_global_antes=el.md5_global(md5_antes),
             md5_global_depois=el.md5_global(md5_depois), base=estado["base"], hora_leitura=estado["agora"],
             hora_md5_antes=estado_antes["agora"], hora_md5_depois=estado_depois["agora"],
             execucoes_comparacao=sorted(int(x) for x in comparacao["execucao_id"].unique()))
    r["md5_ok"] = md5_antes.equals(md5_depois)
    r["gravado"] = gravar_csv(r, saida) if gravar and r["md5_ok"] and r["verificacoes_ok"] else []
    r["segundos"] = time.perf_counter() - t0
    return r


# ====================================================================== saída em Markdown (para o ficheiro de resultados)
def _fmt(v) -> str:
    if v is None or v is pd.NA or v is pd.NaT or (isinstance(v, float) and math.isnan(v)):
        return "—"
    return el.formatar_valor(v)


def tabela_md(df: pd.DataFrame) -> str:
    linhas = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    linhas += ["| " + " | ".join(_fmt(v) for v in row) + " |" for row in df.itertuples(index=False, name=None)]
    return "\n".join(linhas)


def relatorio(r: dict) -> str:
    md5 = r["md5_antes"].merge(r["md5_depois"], on="tabela", suffixes=("_antes", "_depois"))
    partes = [f"Base: {r['base']}; leitura da vista às {r['hora_leitura']} (hora do servidor); MD5 antes às "
              f"{r['hora_md5_antes']}, depois às {r['hora_md5_depois']}.",
              "## Resumo MD5 (antes e depois do cálculo)", tabela_md(md5),
              f"Global antes: `{r['md5_global_antes']}`; depois: `{r['md5_global_depois']}`; "
              f"coincidem: {'sim' if r['md5_ok'] else 'NÃO'}.",
              "## Verificações antes de ler",
              "- falhas: " + ("nenhuma" if not r["falhas"] else "; ".join(r["falhas"])),
              f"- execucao_id das janelas: {r['execucoes_janelas']}",
              f"- execucao_id de ml.comparacao_atributo: {r['execucoes_comparacao']}",
              f"- ml.comparacao_atributo dá hoje as mesmas 13 séries do grupo A (ic95_inf > 0 em 2019): "
              f"{'sim' if r['grupo_a_comparacao_igual'] else 'NÃO'} "
              f"(a mais: {sorted(r['grupo_a_comparacao'] - set(GRUPO_A))}; "
              f"em falta: {sorted(set(GRUPO_A) - r['grupo_a_comparacao'])})",
              "## Empates numéricos (|mae − mae_b0_puro| <= 1e-12)", tabela_md(r["empates"])]
    if r["verificacoes_ok"]:
        res = r["resumo"]
        partes += ["## Grupos x período", tabela_md(res[res["nivel"] == "grupo"].drop(columns=["nivel", "tipo",
                                                                                              "modelo_codigo",
                                                                                              "horizonte",
                                                                                              "primeiro_alerta"])),
                   "## Regra de leitura",
                   f"- a = {r['k_a']}/{r['n_a']} = {r['k_a'] / r['n_a']!r}; H1 (4k <= n): "
                   f"{'confirmada' if r['h1'] else 'refutada'}",
                   f"- s = {r['k_s']}/{r['n_s']} = {r['k_s'] / r['n_s']!r}; H2 (2k >= n): "
                   f"{'confirmada' if r['h2'] else 'refutada'}",
                   f"- leitura: {r['leitura'][0]}", "", r["leitura"][1],
                   "## Primeiro alerta depois de 2019-12-16 (grupo A; só descrição)", tabela_md(r["primeiros"]),
                   "## Séries do grupo A", tabela_md(res[(res["nivel"] == "serie") & (res["grupo"] == "A")]
                                                    .drop(columns=["nivel", "fracao_registada"])),
                   "## Séries do grupo B", tabela_md(res[(res["nivel"] == "serie") & (res["grupo"] == "B")]
                                                    .drop(columns=["nivel", "fracao_registada"]))]
    else:
        partes.append("## Regra de leitura: não aplicada (as verificações antes de ler falharam)")
    partes.append(f"Ficheiros gravados: {', '.join(str(x) for x in r['gravado']) or 'nenhum'}. "
                  f"Tempo: {r['segundos']:.1f} s.")
    return "\n\n".join(partes) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Experiência P-08: monitorização retrospetiva por atributo "
                                                 "(só leitura).")
    parser.add_argument("--saida", type=Path, default=SAIDA, help="pasta dos 2 CSV (por omissão, a do Anexo G)")
    parser.add_argument("--so-md5", action="store_true", help="só o resumo MD5 das tabelas e da vista")
    parser.add_argument("--sem-gravar", action="store_true", help="calcula e verifica, mas não grava os CSV")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.so_md5:
        engine = criar_engine(carregar_config().dw)
        try:
            r, estado = ler_md5(engine)
        finally:
            engine.dispose()
        print(f"Base: {estado['base']}; {estado['agora']} (hora do servidor)\n")
        print(tabela_md(r))
        print(f"\nGlobal: `{el.md5_global(r)}`")
        return 0
    r = executar(args.saida, gravar=not args.sem_gravar)
    print(relatorio(r))
    if not r["md5_ok"]:
        print("ERRO: o resumo MD5 mudou durante a execução; os CSV não foram gravados.")
        return 3
    if not r["verificacoes_ok"]:
        print("ERRO: as verificações antes de ler falharam; os CSV não foram gravados e a regra não se aplica.")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
