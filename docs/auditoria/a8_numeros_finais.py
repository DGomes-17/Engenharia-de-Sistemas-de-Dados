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
    raise NotImplementedError


def numerar_por_primeira_ocorrencia(chaves) -> np.ndarray:
    """Número de grupo de cada elemento, pela ordem da primeira ocorrência (não pela ordem das chaves)."""
    raise NotImplementedError


def linhas_por_grupo(grupos) -> list[np.ndarray]:
    """Para cada grupo 0..G−1, as posições dos seus elementos, por ordem crescente."""
    raise NotImplementedError


def wape(y: np.ndarray, yh: np.ndarray) -> float:
    """Σ|y − ŷ| / Σy, em float64."""
    raise NotImplementedError


def estimativa_pontual(cortes: list[dict]) -> dict:
    """WAPE por corte do M0 e do M2, diferença das médias (M2 − M0) e número de cortes em que o M2 é melhor."""
    raise NotImplementedError


def bootstrap_diferencas(cortes: list[dict], replicas: int, semente: int) -> np.ndarray:
    """Diferença M2 − M0 da média das WAPE por corte, em cada réplica. Um só gerador; em cada réplica e, dentro dela,
    em cada corte (pela ordem da lista), sorteiam-se G grupos de 0..G−1 com reposição; as linhas da réplica são as
    dos grupos sorteados, concatenadas por essa ordem."""
    raise NotImplementedError


def intervalo(diferencas: np.ndarray) -> tuple[float, float]:
    """Percentis 2,5 e 97,5 (np.nanquantile, método por omissão)."""
    raise NotImplementedError


def delta(a, b) -> float:
    """|a − b|; 0 se os dois forem nulos (None ou NaN); infinito se só um for nulo."""
    raise NotImplementedError


def contar_melhores(por_corte_a, por_corte_b, metrica: str) -> int:
    """Número de cortes em que a é estritamente melhor do que b (WAPE menor; Spearman e precisão maiores)."""
    raise NotImplementedError


def variante_de(periodo: str, modelo: str) -> str:
    """Variante de ml.avaliacao_deteccao que guarda as métricas por corte de `modelo` no `periodo`."""
    raise NotImplementedError


def leitura_a(n_diferentes: int, n: int) -> str:
    raise NotImplementedError


def leitura_b(deltas_reais: list[float], inteiros_iguais: bool) -> str:
    raise NotImplementedError


def leitura_c(limites_superiores: list[float]) -> str:
    raise NotImplementedError


def leitura_d(n_incoerentes: int) -> str:
    raise NotImplementedError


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
    c1 = {"y": np.array([10.0, 0.0, 5.0, 7.0]), "yh": {M0: np.array([8.0, 1.0, 5.0, 9.0]),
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
def main() -> int:
    raise NotImplementedError


if __name__ == "__main__":
    analisador = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analisador.add_argument("--autoteste", action="store_true", help="testes das funções puras (dados sintéticos)")
    argumentos = analisador.parse_args()
    sys.exit(autoteste() if argumentos.autoteste else main())
