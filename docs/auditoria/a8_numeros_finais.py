"""P-21 (E31, `a8`) — verificação SÓ DE LEITURA dos números finais, por um caminho de código separado.

Pré-registo: docs/ideias.md, «P-21 — Recálculo do alvo e do bootstrap no sistema final» (commit 8abf2e7/e722cf5,
anterior a este script). Volta a obter, sem importar `src.analise` e sem voltar a treinar:
  A  o alvo de cada produto (unidades fidelizadas de D+14 a D+83), em SQL, de dw.fact_compra e dw.dim_produto,
     e compara-o com dw.fact_previsao (valor_real), com ml.variaveis_produto_d14 (alvo_d14_d84) e as datas de
     lançamento;
  B  o IC de 95 % da diferença M2 − M0 na WAPE de 2019 (bootstrap por conglomerado, semente 0, 2 000 réplicas), a
     partir das previsões guardadas em dw.fact_previsao, e compara-o com ml.robustez_deteccao;
  C  a variação de Monte Carlo dos limites desse IC (sementes 1 a 20, 2 000 réplicas cada; descritiva);
  D  a coerência das 28 linhas de ml.robustez_deteccao com as métricas por corte de ml.avaliacao_deteccao.
Antes de ler, regista a contagem e a soma de hashtext das 8 tabelas que lê (estado lido). Todas as leituras correm
numa só transação REPEATABLE READ READ ONLY, numa sessão com default_transaction_read_only = on. Não escreve em
nenhuma base e não entra na bateria de testes (o `--autoteste` só usa dados sintéticos).

Importa só `src.config` e `src.utils.bd` do projeto. Corre no ambiente do requirements.lock (NumPy 2.5.4, a versão
da execução de 10/12: a sequência do gerador pode mudar de uma versão para outra).

Saídas (docs/auditoria/evidencias/): a8_verificacao.csv (uma linha por número verificado: valor no DW, valor
recalculado e diferença máxima), a8_estado_lido.csv, a8_sementes.csv e a8_alvo_discrepancias.csv (a lista pedida
pela regra de leitura A; só o cabeçalho se não houver discrepâncias).

Uso (a partir da raiz do repositório, com o ambiente virtual ativo e o DW a correr):
    python docs/auditoria/a8_numeros_finais.py
    python docs/auditoria/a8_numeros_finais.py --autoteste
"""
from __future__ import annotations

import argparse
import csv
import math
import pathlib
import sys
import time
from datetime import date, timedelta

import numpy as np
from sqlalchemy import text

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from src.config import carregar_config  # noqa: E402
from src.utils.bd import criar_engine  # noqa: E402

EVIDENCIAS = RAIZ / "docs" / "auditoria" / "evidencias"
BASE_ESPERADA = "visuelle_dw"

# ---------------------------------------------------------------- definições registadas (P-21)
DESFASAMENTO_DIAS = 14          # origem = data_lancamento_ref + 14 dias
JANELA_DIAS = 70                # alvo: [origem, origem + 70 dias)
FIM_PERIODO = date(2020, 2, 24)  # alvo nulo se origem + 70 dias > 2020-02-24
M0, M2 = "P_M0", "P_M2_TALOES"
CATALOGO = ("P_INGENUO_CAT", "P_M0", "P_M1_GT", "P_M2_TALOES", "P_M3_TALOES_GT")
REPLICAS, SEMENTE, ALFA = 2000, 0, 0.05
SEMENTES_MC = tuple(range(1, 21))
TOLERANCIA = 1e-9
MAIOR_E_MELHOR = {"wape": False, "spearman": True, "prec_top10": True}
TABELAS_LIDAS = ("dw.fact_previsao", "dw.fact_compra", "dw.dim_produto", "dw.dim_modelo", "dw.dim_data",
                 "ml.variaveis_produto_d14", "ml.avaliacao_deteccao", "ml.robustez_deteccao")


# ====================================================================== funções puras (testadas no --autoteste)
def segunda_feira(d: date) -> date:
    """Segunda-feira da semana de `d`."""
    return d - timedelta(days=d.weekday())


def numerar_por_primeira_ocorrencia(chaves) -> np.ndarray:
    """Número de grupo de cada elemento, pela ordem da primeira ocorrência (não pela ordem das chaves)."""
    vistos: dict = {}
    return np.array([vistos.setdefault(c, len(vistos)) for c in chaves], dtype=np.int64)


def linhas_por_grupo(grupos) -> list[np.ndarray]:
    """Para cada grupo 0..G−1, as posições dos seus elementos, por ordem crescente."""
    listas: list[list[int]] = [[] for _ in range(int(max(grupos)) + 1)]
    for posicao, g in enumerate(grupos):
        listas[int(g)].append(posicao)
    return [np.array(lista, dtype=np.intp) for lista in listas]


def wape(y: np.ndarray, yh: np.ndarray) -> float:
    """Σ|y − ŷ| / Σy, em float64."""
    return float(np.sum(np.abs(y - yh)) / np.sum(y))


def estimativa_pontual(cortes: list[dict]) -> dict:
    """WAPE por corte do M0 e do M2, diferença das médias (M2 − M0) e número de cortes em que o M2 é melhor."""
    w0 = [wape(c["y"], c["yh"][M0]) for c in cortes]
    w2 = [wape(c["y"], c["yh"][M2]) for c in cortes]
    return {"n_cortes": len(cortes), "n_teste": int(sum(len(c["y"]) for c in cortes)), "wape_m0": w0, "wape_m2": w2,
            "media_m0": float(np.mean(w0)), "media_m2": float(np.mean(w2)),
            "diferenca": float(np.mean(w2) - np.mean(w0)), "cortes_a_melhor": contar_melhores(w2, w0, "wape")}


def bootstrap_diferencas(cortes: list[dict], replicas: int, semente: int) -> np.ndarray:
    """Diferença M2 − M0 da média das WAPE por corte, em cada réplica. Um só gerador; em cada réplica e, dentro dela,
    em cada corte (pela ordem da lista), sorteiam-se G grupos de 0..G−1 com reposição; as linhas da réplica são as
    dos grupos sorteados, concatenadas por essa ordem."""
    gerador = np.random.default_rng(semente)
    w0 = np.empty((replicas, len(cortes)))
    w2 = np.empty((replicas, len(cortes)))
    for r in range(replicas):
        for j, c in enumerate(cortes):
            n_grupos = len(c["linhas"])
            sorteio = gerador.integers(0, n_grupos, n_grupos)
            idx = np.concatenate([c["linhas"][g] for g in sorteio])
            y = c["y"][idx]
            w0[r, j] = wape(y, c["yh"][M0][idx])
            w2[r, j] = wape(y, c["yh"][M2][idx])
    return np.nanmean(w2, axis=1) - np.nanmean(w0, axis=1)


def intervalo(diferencas: np.ndarray) -> tuple[float, float]:
    """Percentis 2,5 e 97,5 (np.nanquantile, método por omissão)."""
    inf, sup = np.nanquantile(diferencas, [ALFA / 2, 1 - ALFA / 2])
    return float(inf), float(sup)


def _nulo(x) -> bool:
    return x is None or (isinstance(x, float) and math.isnan(x))


def delta(a, b) -> float:
    """|a − b|; 0 se os dois forem nulos (None ou NaN); infinito se só um for nulo."""
    if _nulo(a) and _nulo(b):
        return 0.0
    if _nulo(a) or _nulo(b):
        return math.inf
    return abs(float(a) - float(b))


def contar_melhores(por_corte_a, por_corte_b, metrica: str) -> int:
    """Número de cortes em que a é estritamente melhor do que b (WAPE menor; Spearman e precisão maiores)."""
    if MAIOR_E_MELHOR[metrica]:
        return int(sum(a > b for a, b in zip(por_corte_a, por_corte_b)))
    return int(sum(a < b for a, b in zip(por_corte_a, por_corte_b)))


def variante_de(periodo: str, modelo: str) -> str:
    """Variante de ml.avaliacao_deteccao que guarda as métricas por corte de `modelo` no `periodo`."""
    if periodo == "2018":
        return "retroativo_2018"
    return "oficial" if modelo in CATALOGO else "referencia_2019"


def leitura_a(n_diferentes: int, n: int) -> str:
    return "igual" if n_diferentes == 0 else f"discrepância em {n_diferentes} de {n} linhas"


def leitura_b(deltas_reais: list[float], inteiros_iguais: bool) -> str:
    maior = max(deltas_reais)
    if inteiros_iguais and maior == 0:
        return "reprodução exata"
    if inteiros_iguais and 0 < maior <= TOLERANCIA:
        return "reprodução à tolerância numérica"
    return "discrepância"


def leitura_c(limites_superiores: list[float]) -> str:
    k = sum(not (s < 0) for s in limites_superiores)
    return "IC estável à semente" if k == 0 else f"depende da semente em {k} de {len(limites_superiores)}"


def leitura_d(n_incoerentes: int) -> str:
    return "coerente" if n_incoerentes == 0 else f"incoerente em {n_incoerentes} linhas"


# ====================================================================== autoteste (dados sintéticos, sem bases)
def autoteste() -> int:
    falhas = []

    def verificar(nome, condicao):
        try:
            ok = bool(condicao())
        except Exception as erro:  # noqa: BLE001 — um teste que rebenta conta como falha
            ok, nome = False, f"{nome} ({type(erro).__name__}: {erro})"
        print(("ok    " if ok else "FALHA ") + nome)
        if not ok:
            falhas.append(nome)

    verificar("segunda_feira: domingo 2019-01-06 -> 2018-12-31",
              lambda: segunda_feira(date(2019, 1, 6)) == date(2018, 12, 31))
    verificar("segunda_feira: uma segunda-feira fica igual",
              lambda: segunda_feira(date(2019, 4, 1)) == date(2019, 4, 1))
    verificar("numeração pela primeira ocorrência, não pela ordem das datas",
              lambda: numerar_por_primeira_ocorrencia([date(2019, 3, 4), date(2019, 1, 7), date(2019, 3, 4),
                                                       date(2019, 2, 4)]).tolist() == [0, 1, 0, 2])
    verificar("linhas por grupo, por ordem crescente",
              lambda: [g.tolist() for g in linhas_por_grupo(np.array([0, 1, 0, 2, 1]))] == [[0, 2], [1, 4], [3]])
    verificar("wape([1, 2, 3], [2, 2, 1]) = 3/6",
              lambda: wape(np.array([1.0, 2.0, 3.0]), np.array([2.0, 2.0, 1.0])) == 0.5)

    # dois cortes sintéticos: o primeiro com 3 grupos, o segundo com 2
    c1 = {"y": np.array([10.0, 2.0, 5.0, 7.0]), "yh": {M0: np.array([8.0, 1.0, 5.0, 9.0]),
                                                      M2: np.array([10.0, 0.5, 4.0, 7.0])},
          "linhas": [np.array([0, 3]), np.array([1]), np.array([2])]}
    c2 = {"y": np.array([3.0, 4.0, 6.0]), "yh": {M0: np.array([1.0, 4.0, 9.0]), M2: np.array([3.0, 5.0, 6.0])},
          "linhas": [np.array([1]), np.array([0, 2])]}
    cortes = [c1, c2]

    def esperado_bootstrap(semente, replicas):
        """Cálculo direto, réplica a réplica, para comparar com bootstrap_diferencas."""
        rng = np.random.default_rng(semente)
        saida = []
        for _ in range(replicas):
            w = {M0: [], M2: []}
            for c in cortes:
                g = len(c["linhas"])
                idx = np.concatenate([c["linhas"][k] for k in rng.integers(0, g, g)])
                for m in (M0, M2):
                    w[m].append(np.abs(c["y"][idx] - c["yh"][m][idx]).sum() / c["y"][idx].sum())
            saida.append(np.nanmean(np.array(w[M2])) - np.nanmean(np.array(w[M0])))
        return np.array(saida)

    verificar("bootstrap: um só gerador, réplica a réplica e corte a corte, pela ordem da lista",
              lambda: np.array_equal(bootstrap_diferencas(cortes, 50, 7), esperado_bootstrap(7, 50)))
    verificar("bootstrap: a ordem dos cortes conta (inverter os cortes muda o sorteio)",
              lambda: not np.array_equal(bootstrap_diferencas(cortes[::-1], 50, 7), esperado_bootstrap(7, 50)))
    verificar("bootstrap: devolve uma diferença por réplica",
              lambda: bootstrap_diferencas(cortes, 13, 0).shape == (13,))

    def teste_pontual():
        p = estimativa_pontual(cortes)
        w0 = [wape(c["y"], c["yh"][M0]) for c in cortes]
        w2 = [wape(c["y"], c["yh"][M2]) for c in cortes]
        return (p["n_cortes"] == 2 and p["n_teste"] == 7 and p["wape_m0"] == w0 and p["wape_m2"] == w2
                and p["diferenca"] == float(np.mean(w2) - np.mean(w0))
                and p["cortes_a_melhor"] == sum(a < b for a, b in zip(w2, w0)))
    verificar("estimativa pontual: média das WAPE por corte do M2 menos a do M0 e cortes com WAPE do M2 menor",
              teste_pontual)
    verificar("intervalo: np.nanquantile a 2,5 % e 97,5 %",
              lambda: intervalo(np.arange(101.0)) == (2.5, 97.5))
    verificar("delta: nulo contra nulo = 0", lambda: delta(None, float("nan")) == 0.0)
    verificar("delta: nulo contra 0 é diferença infinita", lambda: delta(None, 0) == math.inf)
    verificar("delta: inteiro contra real igual = 0", lambda: delta(3, 3.0) == 0.0)
    verificar("delta: valor absoluto", lambda: delta(2.0, 2.5) == 0.5)
    verificar("cortes melhores: na WAPE conta o menor (estrito)",
              lambda: contar_melhores([0.4, 0.5, 0.6], [0.5, 0.5, 0.5], "wape") == 1)
    verificar("cortes melhores: no Spearman conta o maior (estrito)",
              lambda: contar_melhores([0.4, 0.5, 0.6], [0.5, 0.5, 0.5], "spearman") == 1
              and contar_melhores([0.4, 0.7, 0.6], [0.5, 0.5, 0.5], "prec_top10") == 2)
    verificar("variante: 2018 -> retroativo_2018; 2019 -> oficial (catálogo) ou referencia_2019",
              lambda: (variante_de("2018", "R_REGRA_D14"), variante_de("2018", M0), variante_de("2019", M2),
                       variante_de("2019", "R_LOGLINEAR_D14"))
              == ("retroativo_2018", "retroativo_2018", "oficial", "referencia_2019"))
    verificar("leitura A", lambda: leitura_a(0, 9435) == "igual"
              and leitura_a(3, 9435) == "discrepância em 3 de 9435 linhas")
    verificar("leitura B", lambda: leitura_b([0.0, 0.0, 0.0], True) == "reprodução exata"
              and leitura_b([0.0, 1e-12, 0.0], True) == "reprodução à tolerância numérica"
              and leitura_b([0.0, 1e-9, 0.0], True) == "reprodução à tolerância numérica"
              and leitura_b([0.0, 2e-9, 0.0], True) == "discrepância"
              and leitura_b([0.0, 0.0, 0.0], False) == "discrepância"
              and leitura_b([0.0, math.inf, 0.0], True) == "discrepância")
    verificar("leitura C", lambda: leitura_c([-0.01] * 20) == "IC estável à semente"
              and leitura_c([-0.01] * 18 + [0.0, 0.01]) == "depende da semente em 2 de 20")
    verificar("leitura D", lambda: leitura_d(0) == "coerente" and leitura_d(2) == "incoerente em 2 linhas")

    print(f"\n{len(falhas)} falha(s)" if falhas else "\ntodos os testes passaram")
    return 1 if falhas else 0


# ====================================================================== leitura do DW (só SELECT)
SQL_SESSAO = """SELECT current_database(), current_setting('default_transaction_read_only'),
                       current_setting('transaction_read_only'), current_setting('transaction_isolation'),
                       version(), now()"""
SQL_ESTADO = "SELECT count(*), coalesce(sum(hashtext(x::text)::bigint), 0) FROM {tabela} x"

# A — alvo em SQL: soma das unidades fidelizadas de clientes não anómalos com data_hora em [origem, origem + 70 dias),
# origem = data_lancamento_ref + 14 dias; 0 sem compras; nulo se origem + 70 dias > 2020-02-24. Como no código, não se
# filtram fora_periodo nem cliente_desconhecido.
SQL_ALVO = """
SELECT p.produto_key, p.data_lancamento_ref AS lancamento,
       CASE WHEN p.data_lancamento_ref + :desfasamento + :janela > :fim THEN NULL
            ELSE coalesce(s.unidades, 0) END AS alvo
FROM dw.dim_produto p
LEFT JOIN LATERAL (
    SELECT sum(c.unidades_fidelizadas) AS unidades
    FROM dw.fact_compra c
    WHERE c.produto_key = p.produto_key
      AND NOT c.cliente_anomalo
      AND c.data_hora >= p.data_lancamento_ref + :desfasamento
      AND c.data_hora <  p.data_lancamento_ref + :desfasamento + :janela
) s ON true
WHERE p.data_lancamento_ref IS NOT NULL
ORDER BY p.produto_key
"""
SQL_PREVISAO = """
SELECT m.codigo AS modelo, f.produto_key, dc.data AS data_corte, f.valor_previsto, f.valor_real,
       p.data_lancamento_ref
FROM dw.fact_previsao f
JOIN dw.dim_modelo m ON m.modelo_key = f.modelo_key
JOIN dw.dim_data dc ON dc.data_key = f.data_corte_treino_key
JOIN dw.dim_produto p ON p.produto_key = f.produto_key
WHERE m.nivel = 'produto'
ORDER BY dc.data, f.produto_key, m.codigo
"""
SQL_VARIAVEIS = "SELECT produto_key, data_lancamento, alvo_d14_d84 FROM ml.variaveis_produto_d14 ORDER BY produto_key"
SQL_AVALIACAO = """SELECT variante, modelo_codigo, data_corte, wape, spearman, prec_top10 FROM ml.avaliacao_deteccao
                   WHERE variante IN ('retroativo_2018', 'oficial', 'referencia_2019')
                   ORDER BY variante, modelo_codigo, data_corte"""
SQL_ROBUSTEZ = """SELECT periodo, modelo_a, modelo_b, metrica, n_cortes, n_teste, media_a, media_b, diferenca,
                         ic95_inf, ic95_sup, cortes_a_melhor, replicas, semente
                  FROM ml.robustez_deteccao ORDER BY periodo, modelo_a, modelo_b, metrica"""

COLUNAS_VERIFICACAO = ["parte", "numero", "chave", "n", "valor_dw", "valor_recalculado", "diferenca_max",
                       "n_diferentes"]
COLUNAS_DISCREPANCIAS = ["comparacao", "chave", "valor_dw", "valor_recalculado"]
AUSENTE = "ausente"


def _formatar(v) -> str:
    """Como nos G_*.csv (saída do PostgreSQL): reais com a representação mais curta exata, inteiros sem ponto."""
    if v is None:
        return ""
    if isinstance(v, (bool, np.bool_)):
        return "t" if v else "f"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        v = float(v)
        if math.isnan(v):
            return "NaN"
        if math.isinf(v):
            return "Infinity" if v > 0 else "-Infinity"
        return str(int(v)) if v.is_integer() and abs(v) < 1e15 else repr(v)
    if isinstance(v, date):
        return v.isoformat()
    return str(v)


def gravar_csv(nome: str, colunas: list[str], linhas: list[dict]) -> pathlib.Path:
    caminho = EVIDENCIAS / nome
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        escritor = csv.writer(f, lineterminator="\n")
        escritor.writerow(colunas)
        for linha in linhas:
            escritor.writerow([_formatar(linha.get(c)) for c in colunas])
    return caminho


def _soma(valores) -> float | int:
    return sum(v for v in valores if not _nulo(v) and v != AUSENTE)


def comparar_valores(nome: str, pares: list[tuple], verificacao: list[dict], discrepancias: list[dict]) -> str:
    """Parte A, valores inteiros: pares (chave, valor no DW, valor recalculado ou AUSENTE). Tolerância 0, nulos
    incluídos; um produto sem recálculo conta como discrepância."""
    diferentes, maior = [], 0.0
    for chave, dw, rec in pares:
        d = math.inf if rec == AUSENTE else delta(dw, rec)
        maior = max(maior, d)
        if d != 0:
            diferentes.append({"comparacao": nome, "chave": chave, "valor_dw": dw, "valor_recalculado": rec})
    verificacao.append({"parte": "A", "numero": nome, "chave": "soma dos valores não nulos", "n": len(pares),
                        "valor_dw": _soma(p[1] for p in pares), "valor_recalculado": _soma(p[2] for p in pares),
                        "diferenca_max": maior, "n_diferentes": len(diferentes)})
    verificacao.append({"parte": "A", "numero": nome, "chave": "valores nulos", "n": len(pares),
                        "valor_dw": sum(_nulo(p[1]) for p in pares),
                        "valor_recalculado": sum(_nulo(p[2]) for p in pares),
                        "diferenca_max": None, "n_diferentes": None})
    discrepancias.extend(diferentes)
    return leitura_a(len(diferentes), len(pares))


def comparar_datas(nome: str, pares: list[tuple], verificacao: list[dict], discrepancias: list[dict]) -> str:
    """Parte A, datas: diferença em dias; uma data em falta conta como discrepância."""
    diferentes, maior = [], 0.0
    for chave, dw, rec in pares:
        d = math.inf if (dw is None or rec is None or rec == AUSENTE) else float(abs((dw - rec).days))
        maior = max(maior, d)
        if d != 0:
            diferentes.append({"comparacao": nome, "chave": chave, "valor_dw": dw, "valor_recalculado": rec})
    verificacao.append({"parte": "A", "numero": nome, "chave": "diferença em dias", "n": len(pares),
                        "valor_dw": None, "valor_recalculado": None, "diferenca_max": maior,
                        "n_diferentes": len(diferentes)})
    discrepancias.extend(diferentes)
    return leitura_a(len(diferentes), len(pares))


def main() -> int:
    if np.__version__ != "2.5.4":
        raise SystemExit(f"o registo pede o NumPy 2.5.4 do requirements.lock; este ambiente tem {np.__version__}")
    t0 = time.perf_counter()
    engine = criar_engine(carregar_config().dw, connect_args={"options": "-c default_transaction_read_only=on"})
    try:
        with engine.connect() as c:
            c.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"))
            base, ro_sessao, ro_transacao, isolamento, versao, agora = c.execute(text(SQL_SESSAO)).one()
            if base != BASE_ESPERADA or ro_sessao != "on" or ro_transacao != "on":
                raise SystemExit(f"sessão recusada: base={base}, default_transaction_read_only={ro_sessao}, "
                                 f"transaction_read_only={ro_transacao}")
            estado = []
            for tabela in TABELAS_LIDAS:
                n, soma = c.execute(text(SQL_ESTADO.format(tabela=tabela))).one()
                estado.append({"tabela": tabela, "linhas": int(n), "soma_hashtext": int(soma)})
            alvo = c.execute(text(SQL_ALVO), {"desfasamento": DESFASAMENTO_DIAS, "janela": JANELA_DIAS,
                                              "fim": FIM_PERIODO}).all()
            previsoes = c.execute(text(SQL_PREVISAO)).all()
            variaveis = c.execute(text(SQL_VARIAVEIS)).all()
            avaliacao = c.execute(text(SQL_AVALIACAO)).all()
            robustez = c.execute(text(SQL_ROBUSTEZ)).all()
            c.rollback()
    finally:
        engine.dispose()
    t_leitura = time.perf_counter() - t0
    print(f"sessão: base={base}, default_transaction_read_only={ro_sessao}, transaction_read_only={ro_transacao}, "
          f"isolamento={isolamento}, hora do servidor={agora}")
    print(f"servidor: {versao.split(',')[0]} | Python {sys.version.split()[0]} | NumPy {np.__version__}")
    print("\n1. Estado lido (contagem e soma de hashtext da linha inteira):")
    for e in estado:
        print(f"   {e['tabela']:28s} {e['linhas']:>10d} {e['soma_hashtext']:>22d}")

    verificacao: list[dict] = []
    discrepancias: list[dict] = []

    # ------------------------------------------------------------------ A — alvo e datas
    recalculo = {r.produto_key: (r.lancamento, None if r.alvo is None else int(r.alvo)) for r in alvo}

    def alvo_de(produto):
        return recalculo[produto][1] if produto in recalculo else AUSENTE

    def lancamento_de(produto):
        return recalculo[produto][0] if produto in recalculo else AUSENTE

    leituras_a = {}
    nome = "valor_real de dw.fact_previsao (nível produto) = alvo recalculado"
    leituras_a[nome] = comparar_valores(
        nome, [(f"{r.modelo}|{r.data_corte}|{r.produto_key}", r.valor_real, alvo_de(r.produto_key))
               for r in previsoes], verificacao, discrepancias)

    por_produto: dict[tuple, list] = {}
    for r in previsoes:
        por_produto.setdefault((r.data_corte, r.produto_key), []).append((r.modelo, r.valor_real))
    inconsistentes, maior, modelos_por_produto = [], 0.0, {}
    for (corte, produto), valores in por_produto.items():
        modelos_por_produto[len(valores)] = modelos_por_produto.get(len(valores), 0) + 1
        d = max(delta(v, valores[0][1]) for _, v in valores)
        maior = max(maior, d)
        if d != 0:
            inconsistentes.append({"comparacao": "valor_real igual nos modelos do produto",
                                   "chave": f"{corte}|{produto}", "valor_dw": str(valores), "valor_recalculado": None})
    nome = "valor_real igual nos modelos do produto (dw.fact_previsao)"
    verificacao.append({"parte": "A", "numero": nome, "chave": "produtos (corte, produto)", "n": len(por_produto),
                        "valor_dw": None, "valor_recalculado": None, "diferenca_max": maior,
                        "n_diferentes": len(inconsistentes)})
    discrepancias.extend(inconsistentes)
    leituras_a[nome] = leitura_a(len(inconsistentes), len(por_produto))

    nome = "alvo_d14_d84 de ml.variaveis_produto_d14 = alvo recalculado"
    leituras_a[nome] = comparar_valores(
        nome, [(str(r.produto_key), r.alvo_d14_d84, alvo_de(r.produto_key)) for r in variaveis],
        verificacao, discrepancias)
    nome = "data_lancamento de ml.variaveis_produto_d14 = dw.dim_produto.data_lancamento_ref"
    leituras_a[nome] = comparar_datas(
        nome, [(str(r.produto_key), r.data_lancamento, lancamento_de(r.produto_key)) for r in variaveis],
        verificacao, discrepancias)
    leitura_global_a = ("igual" if all(v == "igual" for v in leituras_a.values())
                        else "; ".join(f"{k}: {v}" for k, v in leituras_a.items() if v != "igual"))
    print(f"\n2. A — alvo e datas: {len(recalculo)} produtos com data_lancamento_ref; "
          f"modelos por produto em dw.fact_previsao: {dict(sorted(modelos_por_produto.items()))}")
    for nome, leitura in leituras_a.items():
        print(f"   {nome}: {leitura}")
    print(f"   leitura A (global): {leitura_global_a}")
    for d in discrepancias[:50]:
        print(f"     {d}")

    # ------------------------------------------------------------------ B — IC de M2 − M0 na WAPE de 2019
    t1 = time.perf_counter()
    blocos: dict = {}
    for r in previsoes:
        if r.modelo in (M0, M2) and r.valor_real is not None:
            if r.data_lancamento_ref is None:
                raise SystemExit(f"produto {r.produto_key} sem data_lancamento_ref: o conglomerado não se define")
            entrada = blocos.setdefault(r.data_corte, {}).setdefault(r.produto_key, {"lanc": r.data_lancamento_ref})
            entrada[r.modelo] = (float(r.valor_previsto), float(r.valor_real))
    cortes, sem_par, alvo_diferente = [], 0, 0
    for corte in sorted(blocos):
        produtos = blocos[corte]
        chaves = [k for k in sorted(produtos) if M0 in produtos[k] and M2 in produtos[k]]
        sem_par += len(produtos) - len(chaves)
        alvo_diferente += sum(produtos[k][M0][1] != produtos[k][M2][1] for k in chaves)
        grupos = numerar_por_primeira_ocorrencia([segunda_feira(produtos[k]["lanc"]) for k in chaves])
        cortes.append({"corte": corte,
                       "y": np.array([produtos[k][M0][1] for k in chaves], dtype=np.float64),
                       "yh": {m: np.array([produtos[k][m][0] for k in chaves], dtype=np.float64) for m in (M0, M2)},
                       "linhas": linhas_por_grupo(grupos)})
    pontual = estimativa_pontual(cortes)
    inf0, sup0 = intervalo(bootstrap_diferencas(cortes, REPLICAS, SEMENTE))
    t_b = time.perf_counter() - t1
    linha_dw = [r for r in robustez if (r.periodo, r.modelo_a, r.modelo_b, r.metrica) == ("2019", M2, M0, "wape")]
    if len(linha_dw) != 1:
        raise SystemExit("ml.robustez_deteccao não tem uma e uma só linha (2019, P_M2_TALOES, P_M0, wape)")
    dw = linha_dw[0]
    chave_b = f"2019 {M2} − {M0} wape (semente {SEMENTE}, {REPLICAS} réplicas)"
    reais_b = [("diferenca", dw.diferenca, pontual["diferenca"]), ("ic95_inf", dw.ic95_inf, inf0),
               ("ic95_sup", dw.ic95_sup, sup0)]
    inteiros_b = [("n_cortes", dw.n_cortes, pontual["n_cortes"]), ("n_teste", dw.n_teste, pontual["n_teste"]),
                  ("cortes_a_melhor", dw.cortes_a_melhor, pontual["cortes_a_melhor"])]
    for numero, v_dw, v_rec in reais_b + inteiros_b:
        d = delta(v_dw, v_rec)
        verificacao.append({"parte": "B", "numero": numero, "chave": chave_b, "n": 1, "valor_dw": v_dw,
                            "valor_recalculado": v_rec, "diferenca_max": d, "n_diferentes": int(d != 0)})
    leitura_resultado_b = leitura_b([delta(a, b) for _, a, b in reais_b], all(a == b for _, a, b in inteiros_b))
    print(f"\n3. B — IC de M2 − M0 na WAPE de 2019 ({len(cortes)} cortes; produtos sem par M0/M2: {sem_par}; "
          f"valor_real diferente entre M0 e M2: {alvo_diferente})")
    for c_ in cortes:
        print(f"   corte {c_['corte']}: {len(c_['y'])} produtos, {len(c_['linhas'])} semanas de lançamento")
    print(f"   WAPE por corte M0: {pontual['wape_m0']}")
    print(f"   WAPE por corte M2: {pontual['wape_m2']}")
    print(f"   ml.robustez_deteccao: replicas={dw.replicas}, semente={dw.semente}")
    for numero, v_dw, v_rec in reais_b + inteiros_b:
        print(f"   {numero:16s} DW={v_dw!r:>24}  recalculado={v_rec!r:>24}  |Δ|={delta(v_dw, v_rec)!r}")
    print(f"   leitura B: {leitura_resultado_b}")

    # ------------------------------------------------------------------ C — variação de Monte Carlo
    t2 = time.perf_counter()
    sementes = []
    for s in SEMENTES_MC:
        inf_s, sup_s = intervalo(bootstrap_diferencas(cortes, REPLICAS, s))
        sementes.append({"semente": s, "replicas": REPLICAS, "ic95_inf": inf_s, "ic95_sup": sup_s})
    t_c = time.perf_counter() - t2
    infs, sups = [s["ic95_inf"] for s in sementes], [s["ic95_sup"] for s in sementes]
    leitura_resultado_c = leitura_c(sups)
    print(f"\n4. C — sementes {SEMENTES_MC[0]} a {SEMENTES_MC[-1]}, {REPLICAS} réplicas cada:")
    for s in sementes:
        print(f"   semente {s['semente']:2d}: [{s['ic95_inf']!r}; {s['ic95_sup']!r}]")
    print(f"   ic95_inf: mínimo {min(infs)!r}, máximo {max(infs)!r}")
    print(f"   ic95_sup: mínimo {min(sups)!r}, máximo {max(sups)!r}")
    print(f"   leitura C: {leitura_resultado_c}")

    # ------------------------------------------------------------------ D — coerência de ml.robustez_deteccao
    metricas_por_corte: dict[tuple, dict] = {}
    for r in avaliacao:
        metricas_por_corte.setdefault((r.variante, r.modelo_codigo), {})[r.data_corte] = r
    incoerentes = []
    for r in robustez:
        ca = metricas_por_corte.get((variante_de(r.periodo, r.modelo_a), r.modelo_a), {})
        cb = metricas_por_corte.get((variante_de(r.periodo, r.modelo_b), r.modelo_b), {})
        comuns = sorted(set(ca) & set(cb))

        def valores(cortes_modelo):
            return np.array([math.nan if getattr(cortes_modelo[k], r.metrica) is None
                             else getattr(cortes_modelo[k], r.metrica) for k in comuns], dtype=np.float64)

        va, vb = valores(ca), valores(cb)
        media_a = float(np.mean(va)) if comuns else None
        media_b = float(np.mean(vb)) if comuns else None
        dif_guardada = (None if _nulo(r.media_a) or _nulo(r.media_b) else r.media_a - r.media_b)
        chave = f"{r.periodo} {r.modelo_a} − {r.modelo_b} {r.metrica}"
        reais = [("media_a", r.media_a, media_a), ("media_b", r.media_b, media_b),
                 ("diferenca = media_a − media_b", r.diferenca, dif_guardada)]
        inteiros = [("n_cortes", r.n_cortes, len(comuns)),
                    ("cortes_a_melhor", r.cortes_a_melhor, contar_melhores(va, vb, r.metrica))]
        for numero, v_dw, v_rec in reais + inteiros:
            d = delta(v_dw, v_rec)
            verificacao.append({"parte": "D", "numero": numero, "chave": chave, "n": len(comuns), "valor_dw": v_dw,
                                "valor_recalculado": v_rec, "diferenca_max": d, "n_diferentes": int(d != 0)})
        if not (all(delta(a, b) <= TOLERANCIA for _, a, b in reais) and all(a == b for _, a, b in inteiros)):
            incoerentes.append(chave)
    leitura_resultado_d = leitura_d(len(incoerentes))
    maior_d = max(v["diferenca_max"] for v in verificacao if v["parte"] == "D")
    print(f"\n5. D — {len(robustez)} linhas de ml.robustez_deteccao; maior |Δ| (reais e inteiros): {maior_d!r}")
    for chave in incoerentes:
        print(f"   incoerente: {chave}")
    print(f"   leitura D: {leitura_resultado_d}")

    # ------------------------------------------------------------------ saídas
    EVIDENCIAS.mkdir(parents=True, exist_ok=True)
    saidas = [gravar_csv("a8_estado_lido.csv", ["tabela", "linhas", "soma_hashtext"], estado),
              gravar_csv("a8_verificacao.csv", COLUNAS_VERIFICACAO, verificacao),
              gravar_csv("a8_sementes.csv", ["semente", "replicas", "ic95_inf", "ic95_sup"], sementes),
              gravar_csv("a8_alvo_discrepancias.csv", COLUNAS_DISCREPANCIAS, discrepancias)]
    print("\nSaídas: " + ", ".join(str(s.relative_to(RAIZ)).replace("\\", "/") for s in saidas))
    print(f"Tempo: leitura {t_leitura:.1f} s; B {t_b:.1f} s; C {t_c:.1f} s; total {time.perf_counter() - t0:.1f} s")
    print(f"\nLEITURAS: A = {leitura_global_a} | B = {leitura_resultado_b} | C = {leitura_resultado_c} | "
          f"D = {leitura_resultado_d}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    analisador = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analisador.add_argument("--autoteste", action="store_true", help="testes das funções puras (dados sintéticos)")
    argumentos = analisador.parse_args()
    sys.exit(autoteste() if argumentos.autoteste else main())
