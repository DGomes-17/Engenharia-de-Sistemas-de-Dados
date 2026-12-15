"""P-20 (E27) — desempenho das consultas dos dashboards e tamanho por camada. Script SÓ DE LEITURA.

Executa o protocolo registado em docs/ideias.md (P-20, commit 8abf2e7), com as decisões de interpretação fixadas em
docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md antes de qualquer medição (commit 07fd9ed):
  (0) máquina, configuração, definições do Metabase e resumo MD5 antes;
  (1) as 47 consultas registadas (database/queries/01_*.sql a 07_*.sql, sem a_monitorizacao e q_execucoes_a_rever)
      em SQL, com o papel metabase_leitura: a frio (depois de `docker restart visuelle-postgres_dw-1`, um reinício por
      consulta) e 5 vezes a quente; depois, com o mesmo protocolo, os 2 cartões novos, como acréscimo descritivo;
  (2) EXPLAIN (ANALYZE, BUFFERS), a frio e a quente, das 3 consultas mais lentas a quente (e da l_serie, se nenhuma
      ler a dw.vw_loja_semana) e da extração de talões na origem (janela semanal do lote de pico e carga inicial);
  (3) cada cartão da coleção principal pela API do Metabase: 1 aquecimento e 5 execuções a quente;
  (4) tamanhos: bases, esquemas e tabelas do DW, origem, MongoDB, bytes das entradas e fatores de amplificação;
  (5) resumo MD5 depois e ctl.execucao.
A única escrita fora da pasta de saída são os reinícios do contentor do DW (exceção prevista no registo) e o que o
próprio Metabase grava na sua base (sessão e registo das execuções). Não liberta a cache do sistema operativo.

Uso (a partir da raiz do repositório, com o .venv e a stack Docker a correr; sem outras cargas na máquina):
    python docs/auditoria/desempenho-2026-12-15/p20_desempenho.py              # a execução que conta
    python docs/auditoria/desempenho-2026-12-15/p20_desempenho.py --ensaio --saida <pasta temporária>
    python docs/auditoria/desempenho-2026-12-15/p20_desempenho.py --so-md5     # só o resumo MD5
    python docs/auditoria/desempenho-2026-12-15/p20_desempenho.py --reler-planos   # revisão: relê os planos guardados
As funções puras têm testes em tests/unitarios/test_p20_desempenho.py (dados sintéticos, sem bases).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

PASTA = Path(__file__).resolve().parent
CONTENTOR_DW = "visuelle-postgres_dw-1"
ACRESCIMO = ("q_execucoes_a_rever", "a_monitorizacao")          # os 2 cartões que o registo não contava
REGISTADAS_POR_FICHEIRO = {"01_tendencias_atributo.sql": 8, "02_deteccao_precoce.sql": 10,
                           "03_previsoes_vs_observado.sql": 6, "04_avaliacao_modelos.sql": 5,
                           "05_vendas_google_trends.sql": 5, "06_qualidade_dados.sql": 9, "07_lojas.sql": 4}
N_REGISTADAS = 47
EXECUCOES_QUENTE = 5
LIMITE_1, LIMITE_2 = 1.0, 10.0                                   # Nielsen (1993): 1 s e 10 s
CLASSES = ("ate_1s", "1_a_10s", "mais_10s", "falha")
VISTA_LOJA = "vw_loja_semana"
PRIMEIRA_07 = "l_serie"
CTES_VISTA = ("taloes", "reposicoes")
TABELAS_MD5 = ("dw.fact_previsao", "dw.fact_tendencia_atributo", "ml.avaliacao_deteccao", "ml.antecedencia_deteccao",
               "ml.persistencia_alertas", "ml.comparacao_atributo", "ml.robustez_deteccao", "ml.robustez_leitura",
               "ctl.execucao")
ENTRADA_CSV_B = 154_452_661                                      # data/sources/manifesto_sha256.csv
ENTRADA_REVIEWS_B = 516_724_563                                  # data/sources/manifesto_reviews_sha256.csv
RAW_REVIEWS = ("reviews_amazon", "produtos_amazon")
RAW_COPIAS = ("loja", "produto", "produto_marco", "lancamento_produto_loja", "reviews_amazon", "produtos_amazon")
ESQUEMAS_TEXTO = ("raw", "dw", "ml", "ctl", "stg")
BASES_DW = ("visuelle_dw", "visuelle_dw_demo", "metabase_app")
BASE_ORIGEM = "visuelle_origem"
RESIDUO_MAX = 0.005
WM_ANTES = date(2019, 11, 25)                                    # watermark semanal: maior data_hora antes disto
REF_SEMANAL = date(2019, 12, 2)
REF_INICIAL = date(2020, 2, 24)
SETTINGS_PG = ("server_version", "shared_buffers", "work_mem", "jit", "max_parallel_workers_per_gather",
               "parallel_leader_participation", "effective_cache_size", "random_page_cost", "statement_timeout")
SETTINGS_METABASE = ("enable-query-caching", "enable-preemptive-caching?", "enable-cache-granular-controls?",
                     "query-caching-max-kb", "query-caching-max-ttl", "unaggregated-query-row-limit",
                     "aggregated-query-row-limit")
MiB = 2 ** 20
GiB = 2 ** 30


# ============================================================================================ funções puras
def separar_registadas(consultas: dict) -> tuple[list[str], list[str]]:
    """As 47 chaves registadas, pela ordem dos ficheiros, e as 2 do acréscimo. Confere a contagem por ficheiro."""
    registadas = [k for k in consultas if k not in ACRESCIMO]
    acrescimo = [k for k in consultas if k in ACRESCIMO]
    por_ficheiro: dict[str, int] = {}
    for k in registadas:
        por_ficheiro[consultas[k].ficheiro] = por_ficheiro.get(consultas[k].ficheiro, 0) + 1
    diferentes = {f: (por_ficheiro.get(f, 0), n) for f, n in REGISTADAS_POR_FICHEIRO.items() if por_ficheiro.get(f, 0) != n}
    diferentes |= {f: (n, 0) for f, n in por_ficheiro.items() if f not in REGISTADAS_POR_FICHEIRO}
    if diferentes or len(registadas) != N_REGISTADAS or len(acrescimo) != len(ACRESCIMO):
        raise ValueError(f"contagem diferente do registo (ficheiro: (hoje, registo)): {diferentes}; "
                         f"{len(registadas)} registadas, {len(acrescimo)} do acréscimo")
    return registadas, acrescimo


def valores_cartao(variaveis: list[str], filtros_dashboard: list[str], filtros: dict) -> dict:
    """Valor de cada variável do cartão, pela regra de provisionar._etiquetas: o filtro do dashboard ligado à mesma
    variável, ou FILTROS[variavel]; o valor por omissão (datas como datetime.date) ou None."""
    por_variavel = {filtros[k].get("variavel", k): filtros[k] for k in filtros_dashboard}
    valores = {}
    for v in variaveis:
        f = por_variavel.get(v) or filtros.get(v)
        if f is None:
            raise KeyError(f"variável {{{{{v}}}}} sem filtro definido")
        valor = f.get("omissao")
        if valor is not None and f["tipo"] == "date" and isinstance(valor, str):
            valor = date.fromisoformat(valor)
        valores[v] = valor
    return valores


def cartoes_por_chave(dashboards: list[dict]) -> dict[str, tuple[str, list[str]]]:
    """{chave: (nome do dashboard, filtros do dashboard)} para cada cartão com SQL."""
    return {c["chave"]: (d["nome"], list(d["filtros"])) for d in dashboards for c in d["cartoes"] if "chave" in c}


def estatisticas(tempos: list) -> dict:
    """Mediana, mínimo e máximo dos tempos sem falha (None); n = quantos contam."""
    validos = [t for t in tempos if t is not None]
    if not validos:
        return {"n": 0, "mediana": None, "minimo": None, "maximo": None}
    return {"n": len(validos), "mediana": statistics.median(validos), "minimo": min(validos), "maximo": max(validos)}


def classe(mediana_s) -> str:
    """Classe de Nielsen: até 1 s; mais de 1 s e até 10 s; mais de 10 s; 'falha' sem mediana."""
    if mediana_s is None:
        return "falha"
    if mediana_s <= LIMITE_1:
        return "ate_1s"
    return "1_a_10s" if mediana_s <= LIMITE_2 else "mais_10s"


def contar_classes(classes: list[str]) -> dict[str, int]:
    return {c: sum(x == c for x in classes) for c in CLASSES}


def escolher_planos(medianas: dict, sqls: dict) -> list[str]:
    """As 3 chaves com maior mediana a quente (empates pela ordem do dicionário, que é a dos ficheiros) e a l_serie
    se nenhuma das 3 ler a dw.vw_loja_semana. Só entram as chaves de `medianas` (as registadas)."""
    ordem = list(medianas)
    candidatas = [k for k in ordem if medianas[k] is not None]
    tres = sorted(candidatas, key=lambda k: (-medianas[k], ordem.index(k)))[:3]
    if not any(VISTA_LOJA in sqls[k] for k in tres):
        tres.append(PRIMEIRA_07)
    return tres


@dataclass
class No:
    indice: int
    nome: str
    indent: int
    pai: int | None
    relacao: str | None
    fim_ms: float
    loops: int
    nunca: bool
    workers: int | None = None
    filhos: list[int] = field(default_factory=list)


_NO = re.compile(r"^(?P<ind>\s*)(?P<seta>->\s+)?(?P<nome>\S.*?)\s+\(cost=[^)]*\)\s+"
                 r"\((?:actual time=(?P<ini>[\d.]+)\.\.(?P<fim>[\d.]+) rows=(?P<rows>\d+) loops=(?P<loops>\d+)"
                 r"|(?P<nunca>never executed))\)\s*$")
_CABECALHO = re.compile(r"^\s*(?P<cab>CTE \S+|InitPlan \d+.*|SubPlan \d+.*)\s*$")
_WORKERS = re.compile(r"^\s*Workers Launched: (\d+)\s*$")


def ler_plano(linhas: list[str]) -> list[No]:
    """Nós de um plano EXPLAIN ANALYZE em texto, com o pai, a relação (CTE, InitPlan, SubPlan) e os Workers Launched."""
    nos: list[No] = []
    pilha: list[int] = []
    pendente, coluna_pendente = None, None
    for linha in linhas:
        m = _NO.match(linha)
        if m:
            indent = len(m["ind"]) if m["seta"] else -1
            # Correção da revisão: depois de um cabeçalho (CTE, InitPlan, SubPlan), o pai é o nó a que o cabeçalho
            # pertence. Os SubPlan vêm depois dos filhos, com o nó 2 colunas à direita deles: sem isto, o último filho
            # ficava como pai (plano da a_mase).
            limite = coluna_pendente if pendente is not None else indent
            while pilha and nos[pilha[-1]].indent >= limite:
                pilha.pop()
            pai = pilha[-1] if pilha else None
            no = No(len(nos), m["nome"].strip(), indent, pai, pendente, float(m["fim"] or 0.0),
                    int(m["loops"] or 0), bool(m["nunca"]))
            pendente, coluna_pendente = None, None
            if pai is not None:
                nos[pai].filhos.append(no.indice)
            nos.append(no)
            pilha.append(no.indice)
            continue
        c = _CABECALHO.match(linha)
        if c and nos:
            pendente, coluna_pendente = c["cab"].strip(), len(linha) - len(linha.lstrip())
            continue
        w = _WORKERS.match(linha)
        if w and nos:
            nos[-1].workers = int(w[1])
    return nos


def _processos(nos: list[No], i: int) -> int:
    """Processos que correm o nó: (Workers Launched + 1) do Gather mais próximo acima dele, ou 1."""
    pai = nos[i].pai
    while pai is not None:
        if nos[pai].nome in ("Gather", "Gather Merge"):
            return (nos[pai].workers or 0) + 1
        pai = nos[pai].pai
    return 1


def tempos_exclusivos(nos: list[No]) -> list[float]:
    """Tempo exclusivo de cada nó (ms), pela definição do ponto 7 das decisões."""
    inclusivo = [0.0 if n.nunca else n.fim_ms * n.loops / _processos(nos, n.indice) for n in nos]
    exclusivo = list(inclusivo)
    for n in nos:
        if n.pai is not None and not (n.relacao or "").startswith("CTE "):
            exclusivo[n.pai] -= inclusivo[n.indice]
    for n in nos:
        if (n.relacao or "").startswith("CTE "):
            nome_cte, restante = n.relacao[4:], inclusivo[n.indice]
            for s in nos:
                m = re.match(r"CTE Scan on (\S+)", s.nome)
                if restante > 0 and m and m[1] == nome_cte:
                    parte = min(restante, inclusivo[s.indice])
                    exclusivo[s.indice] -= parte
                    restante -= parte
    return [max(0.0, x) for x in exclusivo]


def no_mais_exclusivo(linhas: list[str]) -> tuple[str, float]:
    nos = ler_plano(linhas)
    excl = tempos_exclusivos(nos)
    i = max(range(len(nos)), key=lambda j: (excl[j], -j))
    return nos[i].nome, excl[i]


def tempo_execucao(linhas: list[str]) -> float | None:
    for linha in linhas:
        m = re.match(r"^\s*Execution Time: ([\d.]+) ms", linha)
        if m:
            return float(m[1])
    return None


def tempo_jit(linhas: list[str]) -> float | None:
    for linha in linhas:
        m = re.match(r"^\s*Timing:.*\bTotal ([\d.]+) ms", linha)
        if m:
            return float(m[1])
    return None


def cte_materializadas(linhas: list[str]) -> list[str]:
    """CTE da vista (taloes, reposicoes) que aparecem como nó `CTE Scan on ...`."""
    vistas = set()
    for n in ler_plano(linhas):
        m = re.match(r"CTE Scan on (\S+)", n.nome)
        if m and m[1] in CTES_VISTA:
            vistas.add(m[1])
    return sorted(vistas)


_INDICE = re.compile(r"^(Index Scan( Backward)? using ix_compra_data_hora\b|Bitmap Index Scan on ix_compra_data_hora\b)")
_SEQ = re.compile(r"\bSeq Scan on compra_cliente\b")


def usa_indice_data_hora(linhas: list[str]) -> str | None:
    return next((n.nome for n in ler_plano(linhas) if _INDICE.match(n.nome)), None)


def le_tabela_inteira(linhas: list[str]) -> str | None:
    return next((n.nome for n in ler_plano(linhas) if _SEQ.search(n.nome)), None)


def nos_compra_cliente(linhas: list[str]) -> list[str]:
    return [n.nome for n in ler_plano(linhas) if "compra_cliente" in n.nome or "ix_compra_" in n.nome]


def reler_planos(pasta: Path, chaves: list[str]) -> dict:
    """Revisão: volta a ler os planos guardados (`planos/<chave>_{frio,quente}.txt`), sem bases, com o código atual.
    Para cada plano, o nó com o maior tempo exclusivo, as CTE da vista com `CTE Scan` e os 3 maiores tempos exclusivos.
    """
    saida = {}
    for chave in chaves:
        for rotulo in ("frio", "quente"):
            linhas = (pasta / f"{chave}_{rotulo}.txt").read_text(encoding="utf-8").splitlines()
            nos = ler_plano(linhas)
            excl = tempos_exclusivos(nos)
            ordem = sorted(range(len(nos)), key=lambda j: (-excl[j], j))[:3]
            nome, x = no_mais_exclusivo(linhas)
            saida[f"{chave}_{rotulo}"] = {"execucao_ms": tempo_execucao(linhas), "no_mais_exclusivo": nome,
                                          "exclusivo_ms": x, "cte_scan": cte_materializadas(linhas),
                                          "tres_maiores": [[nos[j].nome, excl[j]] for j in ordem]}
    return saida


def leitura_h2(semanal: list[list[str]], inicial: list[list[str]]) -> dict:
    indice = [usa_indice_data_hora(p) for p in semanal]
    seq = [le_tabela_inteira(p) for p in inicial]
    usa, le = all(indice), all(seq)
    return {"h2": "confirmada" if usa and le else "refutada", "semanal_usa_indice": usa, "inicial_le_tabela": le,
            "no_indice": indice[0] if usa else None, "no_seq": seq[0] if le else None,
            "nos_semanal": nos_compra_cliente(semanal[0]), "nos_inicial": nos_compra_cliente(inicial[0]),
            "formas_iguais": (len({tuple(nos_compra_cliente(p)) for p in semanal}) == 1
                              and len({tuple(nos_compra_cliente(p)) for p in inicial}) == 1)}


def validar_linhas(n_sql, n_api, truncado) -> bool:
    if not isinstance(n_sql, int) or not isinstance(n_api, int):
        return False
    if truncado:
        return n_api == truncado and n_sql > truncado
    return n_api == n_sql


def residuo(soma: int, total: int) -> tuple[int, float, bool]:
    r = total - soma
    return r, r / total, abs(r) <= RESIDUO_MAX * total


def fatores(raw_csv_b: int, raw_reviews_b: int, dw_b: int, origem_b: int, mongo_b: int) -> dict[str, float]:
    return {"raw_csv": raw_csv_b / ENTRADA_CSV_B, "raw_reviews": raw_reviews_b / ENTRADA_REVIEWS_B,
            "dw": dw_b / (ENTRADA_CSV_B + ENTRADA_REVIEWS_B), "origem": origem_b / ENTRADA_CSV_B,
            "mongo": mongo_b / ENTRADA_REVIEWS_B}


def sql_do_cartao(dataset_query: dict) -> str | None:
    """SQL nativo de um cartão do Metabase (formato antigo `native.query` ou MBQL 5 com `stages`)."""
    nativo = dataset_query.get("native")
    if isinstance(nativo, dict) and isinstance(nativo.get("query"), str):
        return nativo["query"]
    for etapa in dataset_query.get("stages") or []:
        if isinstance(etapa.get("native"), str):
            return etapa["native"]
    return None


def chave_do_cartao(nome: str, titulos: dict[str, str]) -> str:
    """'N · título' -> chave, com {título: chave}."""
    return titulos[nome.split(" · ", 1)[1]]


def _milhares(inteiro: str) -> str:
    sinal, digitos = ("-", inteiro[1:]) if inteiro.startswith("-") else ("", inteiro)
    grupos = []
    while len(digitos) > 3:
        grupos.insert(0, digitos[-3:])
        digitos = digitos[:-3]
    return sinal + " ".join([digitos] + grupos) if digitos else sinal + " ".join(grupos)


def fmt_dec(x: float, casas: int = 1) -> str:
    texto = f"{x:.{casas}f}"
    inteiro, _, decimal = texto.partition(".")
    return _milhares(inteiro) + ("," + decimal if decimal else "")


def fmt_int(x: float) -> str:
    return _milhares(f"{round(x):d}")


def fmt_sig(x: float, algarismos: int = 2) -> str:
    if x == 0:
        return "0"
    casas = algarismos - 1 - math.floor(math.log10(abs(x)))
    v = round(x, casas)
    if v != 0:
        casas = algarismos - 1 - math.floor(math.log10(abs(v)))
        v = round(x, casas)
    return fmt_dec(v, casas) if casas > 0 else fmt_int(v)


def resumo_md5(linhas: list[str]) -> str:
    return hashlib.md5("\n".join(linhas).encode("utf-8")).hexdigest()


def _lista_pt(itens: list[str]) -> str:
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


def _mb(b: float) -> str:
    return fmt_int(b / MiB)


def texto_publicar(r: dict) -> list[str]:
    """As frases fixadas no ponto 11 das decisões, preenchidas com os números de `r`."""
    c = r["classes"]
    sem_resposta = f"; {c['falha']} sem resposta" if c.get("falha") else ""
    t = [f"Desempenho medido a {r['data']}, num portátil ({r['cpu']}, {r['nucleos']} núcleos e {r['logicos']} "
         f"processadores lógicos, {fmt_dec(r['ram_gb'])} GB de RAM, Windows 11, Docker Desktop {r['docker_versao']} "
         f"com {fmt_dec(r['vm_gib'])} GiB para a VM): dos 47 cartões registados dos dashboards, a quente e pela API do "
         f"Metabase (mediana de 5 execuções, relógio do cliente), {c['ate_1s']} respondem em 1 s ou menos, "
         f"{c['1_a_10s']} em mais de 1 s e até 10 s, e {c['mais_10s']} em mais de 10 s{sem_resposta} (limites de "
         "tempo de resposta de Nielsen, 1993). São tempos de ordem de grandeza, de uma máquina e de uma data, e não se "
         "comparam entre máquinas."]
    acima = [f"{d} · {titulo} ({'falha' if m is None else fmt_sig(m) + ' s'})" for d, titulo, m in r["cartoes_acima"]]
    if r["h1"] == "confirmada" and not acima:
        t.append("H1 confirmada: todos os cartões respondem em 10 s ou menos.")
    else:
        t.append(f"H1 refutada: {_lista_pt(acima)} ficam acima de 10 s e entram no cap. 8 como limitação.")
        t.append(f"Limitação medida (P-20, {r['data']}): {_lista_pt(acima)} demoram mais de 10 s a quente pela API do "
                 "Metabase. Não se reescreveu a vista nem se retiraram índices.")
    rf, ad = r["razoes_frio"], r["api_menos_sql"]
    t.append("A frio (primeira execução depois de reiniciar o contentor do DW, sem controlar a cache do sistema "
             f"operativo), a razão entre o tempo a frio e a mediana a quente vai de {fmt_dec(min(rf))} a "
             f"{fmt_dec(max(rf))} nas 47 consultas (mediana {fmt_dec(statistics.median(rf))}); o valor de cada "
             "consulta está no Anexo H.")
    t.append("O custo do Metabase (mediana pela API menos mediana em SQL, a quente) vai de "
             f"{fmt_sig(min(ad))} a {fmt_sig(max(ad))} s nos 47 cartões (mediana {fmt_sig(statistics.median(ad))} s); "
             "o valor de cada cartão está no Anexo H.")
    cte = [f"`{x}`" for x in r["cte_materializadas"]]
    if cte:
        varias = len(cte) > 1
        t.append(f"Na `dw.vw_loja_semana`, {'as' if varias else 'a'} CTE {_lista_pt(cte)} "
                 f"{'ficam materializadas' if varias else 'fica materializada'}: o plano mostra `CTE Scan` em "
                 f"{_lista_pt(cte)}.")
    else:
        t.append("Na `dw.vw_loja_semana`, o plano não mostra `CTE Scan` em `taloes` nem em `reposicoes`: as CTE ficam "
                 "integradas no plano.")
    a = r["adr"]
    if a:
        t.append(f"Nota de {r['data']} (P-20): medido a quente com `EXPLAIN (ANALYZE, BUFFERS)`, a consulta "
                 f"`{a['chave']}` («{a['titulo']}») executa em {fmt_sig(a['t_ms'])} ms. O nó com o maior tempo "
                 f"exclusivo é «{a['no']}», com {fmt_sig(a['x_ms'])} ms ({fmt_dec(100 * a['x_ms'] / a['t_ms'])} % do "
                 "tempo de execução).")
    h = r["h2"]
    if h["h2"] == "confirmada":
        t.append("A extração semanal de talões (janela do lote de pico, referência 2019-12-02) usa o índice "
                 f"`ix_compra_data_hora` («{h['no_indice']}»), e a da carga inicial (referência 2020-02-24) lê a "
                 f"tabela inteira («{h['no_seq']}»). H2 confirmada.")
    else:
        falhas = []
        if h["semanal_usa_indice"]:
            t.append("A extração semanal de talões (janela do lote de pico, referência 2019-12-02) usa o índice "
                     f"`ix_compra_data_hora` («{h['no_indice']}»).")
        else:
            falhas.append("o plano da extração semanal não mostra `Index Scan` nem `Bitmap Index Scan` em "
                          "`ix_compra_data_hora`")
        if h["inicial_le_tabela"]:
            t.append(f"A extração da carga inicial (referência 2020-02-24) lê a tabela inteira («{h['no_seq']}»).")
        else:
            falhas.append("o plano da carga inicial não mostra `Seq Scan` em `compra_cliente`")
        t.append(f"H2 refutada: {' e '.join(falhas)}. Plano obtido: semanal: {'; '.join(h['nos_semanal'])}; "
                 f"inicial: {'; '.join(h['nos_inicial'])}.")
    z, e = r["tamanhos"], r["tamanhos"]["esquemas_b"]
    t.append(f"Volumes medidos a {r['data']}: DW {fmt_dec(z['dw_b'] / GiB)} GB ({_mb(e.get('raw', 0))} MB na `raw`, "
             f"{_mb(e.get('dw', 0))} MB na `dw`, {_mb(e.get('ml', 0))} MB na `ml`, {_mb(e.get('ctl', 0))} MB na `ctl` e "
             f"{_mb(e.get('stg', 0))} MB na `stg`); base de demonstração {fmt_dec(z['demo_b'] / GiB)} GB; base da "
             f"aplicação do Metabase {_mb(z['app_b'])} MB; origem {_mb(z['origem_b'])} MB; MongoDB com "
             f"{_mb(z['mongo_storage_b'] + z['mongo_index_b'])} MB em disco ({_mb(z['mongo_storage_b'])} MB de dados "
             f"comprimidos e {_mb(z['mongo_index_b'])} MB de índices).")
    f = r["fatores"]
    t.append(f"Fator de amplificação face às entradas: a `raw` dos CSV ocupa {fmt_dec(f['raw_csv'])} vezes os 154,5 MB "
             f"dos CSV; a `raw` das reviews ocupa {fmt_dec(f['raw_reviews'])} vezes os 516,7 MB dos JSONL comprimidos "
             "com gzip (um fator que não se compara com o dos CSV, porque a entrada vem comprimida); o DW inteiro "
             f"ocupa {fmt_dec(f['dw'])} vezes a soma das duas entradas (671,2 MB); a origem, {fmt_dec(f['origem'])} "
             f"vezes os CSV; e o MongoDB (dados e índices em disco), {fmt_dec(f['mongo'])} vezes os JSONL comprimidos.")
    d = r["decomposicao"]
    t.append(f"Decomposição medida: os índices ocupam {_mb(d['indices_b'])} MB do DW ({fmt_dec(100 * d['indices_fracao'])} "
             f"%); a `ml.painel_par_semana` ocupa {_mb(d['painel_b'])} MB; as 6 tabelas `raw` de cópias por execução "
             f"têm {fmt_int(d['linhas'])} linhas, de {d['execucoes']} execuções, das quais {fmt_int(d['ultima'])} da "
             "última execução de cada tabela.")
    t.append("Uma máquina, uma data e uma execução; os tempos são de ordem de grandeza, sem intervalos de confiança.")
    return t


# ============================================================================================ escrita
def escrever_csv(caminho: Path, linhas: list[dict]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    colunas = list(dict.fromkeys(k for linha in linhas for k in linha))
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colunas, lineterminator="\n")
        w.writeheader()
        for linha in linhas:
            w.writerow({k: _celula(v) for k, v in linha.items()})


def _celula(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "t" if v else "f"
    if isinstance(v, float):
        return repr(v)
    return v


def escrever_json(caminho: Path, dados) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def agora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def log(*partes) -> None:
    print(f"[{datetime.now(timezone.utc):%H:%M:%S}]", *partes, flush=True)


# ============================================================================================ ambiente
def _comando(args: list[str], timeout: int = 120) -> str:
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return (r.stdout or "").strip() if r.returncode == 0 else f"ERRO ({r.returncode}): {(r.stderr or '').strip()}"


def maquina() -> dict:
    ps = ("$c = Get-CimInstance Win32_Processor | Select-Object -First 1; $o = Get-CimInstance Win32_OperatingSystem; "
          "[pscustomobject]@{cpu=$c.Name; nucleos=$c.NumberOfCores; logicos=$c.NumberOfLogicalProcessors; "
          "so=$o.Caption; versao=$o.Version; build=$o.BuildNumber; ram_kb=$o.TotalVisibleMemorySize} | ConvertTo-Json")
    bruto = _comando(["powershell", "-NoProfile", "-Command", ps])
    try:
        info = json.loads(bruto)
    except ValueError:
        info = {"erro": bruto}
    info["docker_version"] = _comando(["docker", "version", "--format",
                                       "{{.Server.Platform.Name}}|{{.Server.Version}}|{{.Client.Version}}"])
    info["docker_info"] = _comando(["docker", "info", "--format",
                                    "{{.NCPU}}|{{.MemTotal}}|{{.OperatingSystem}}|{{.KernelVersion}}"])
    info["contentores"] = _comando(["docker", "ps", "--format", "{{.Names}}|{{.Image}}|{{.Status}}"]).splitlines()
    info["python"] = sys.version.split()[0]
    return info


def resumo_maquina(info: dict) -> dict:
    cpu = re.sub(r"\((R|TM)\)", "", str(info.get("cpu", ""))).split(" CPU @")[0]
    plataforma = str(info.get("docker_version", "")).split("|")[0]
    partes = str(info.get("docker_info", "")).split("|")
    return {"cpu": re.sub(r"\s+", " ", cpu).strip(), "nucleos": info.get("nucleos"), "logicos": info.get("logicos"),
            "ram_gb": (info.get("ram_kb") or 0) / 2 ** 20,
            "docker_versao": plataforma.replace("Docker Desktop", "").split("(")[0].strip(),
            "vm_gib": int(partes[1]) / GiB if len(partes) > 1 and partes[1].isdigit() else None}


def estado_saude(contentor: str = CONTENTOR_DW) -> str:
    return _comando(["docker", "inspect", "-f", "{{.State.Health.Status}}", contentor], timeout=30)


def reiniciar_dw(limite_s: float = 180.0) -> float:
    """`docker restart visuelle-postgres_dw-1` e espera pelo estado «healthy». Devolve os segundos."""
    t0 = time.perf_counter()
    r = subprocess.run(["docker", "restart", CONTENTOR_DW], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"docker restart falhou: {r.stderr.strip()}")
    while time.perf_counter() - t0 < limite_s:
        if estado_saude() == "healthy":
            return time.perf_counter() - t0
        time.sleep(0.5)
    raise RuntimeError(f"o contentor {CONTENTOR_DW} não voltou a «healthy» em {limite_s:.0f} s")


def ligar(engine, limite_s: float = 60.0):
    t0 = time.perf_counter()
    while True:
        try:
            return engine.connect()
        except Exception:                                          # noqa: BLE001 — o servidor ainda a arrancar
            if time.perf_counter() - t0 > limite_s:
                raise
            time.sleep(0.5)


def engine_leitura(mb):
    from sqlalchemy.pool import NullPool

    from src.utils.bd import criar_engine
    return criar_engine(mb.leitura, poolclass=NullPool)


def engine_dono(base, nome: str | None = None):
    import dataclasses

    from sqlalchemy.pool import NullPool

    from src.utils.bd import criar_engine
    if nome:
        base = dataclasses.replace(base, nome=nome)
    return criar_engine(base, poolclass=NullPool, connect_args={"options": "-c default_transaction_read_only=on"})


# ============================================================================================ fase 0 e 5
def latencia_health(url_metabase: str) -> dict:
    """Diagnóstico do endereço (ponto 12 das decisões): 3 GET /api/health com `localhost` e com `127.0.0.1`."""
    saida = {}
    for host in ("localhost", "127.0.0.1"):
        url = re.sub(r"//[^:/]+", f"//{host}", url_metabase, count=1) + "/api/health"
        tempos = []
        for _ in range(3):
            t0 = time.perf_counter()
            with urllib.request.urlopen(url, timeout=60) as r:
                r.read()
            tempos.append(time.perf_counter() - t0)
        saida[host] = tempos
    return saida


def endereco_ipv4(url_metabase: str) -> str:
    """O URL do .env com `localhost` trocado por `127.0.0.1` (o endereço onde o Docker publica a porta)."""
    return url_metabase.replace("//localhost:", "//127.0.0.1:", 1)


def configuracao_pg(cfg, mb) -> dict:
    from sqlalchemy import text
    saida = {}
    for rotulo, base in (("dw", cfg.dw), ("origem", cfg.origem)):
        e = engine_dono(base)
        with e.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            saida[rotulo] = {s: c.execute(text(f"SHOW {s}")).scalar() for s in SETTINGS_PG}
            if rotulo == "dw":
                saida[rotulo]["papel_leitura"] = c.execute(text(
                    "SELECT rolconfig FROM pg_roles WHERE rolname = :r"), {"r": mb.leitura.utilizador}).scalar()
            saida[rotulo]["papeis_utilizador"] = c.execute(text(
                "SELECT string_agg(rolname, ',' ORDER BY rolname) FROM pg_roles WHERE rolname !~ '^pg_'")).scalar()
            c.rollback()
        e.dispose()
    return saida


def md5_tabelas(cfg) -> dict:
    from sqlalchemy import text
    e = engine_dono(cfg.dw)
    with e.connect() as c:
        c.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"))
        base, ro, instante = c.execute(text(
            "SELECT current_database(), current_setting('transaction_read_only'), now()")).one()
        if base != "visuelle_dw" or ro != "on":
            raise RuntimeError(f"MD5: base {base}, transaction_read_only={ro}")
        linhas = []
        for t in TABELAS_MD5:
            n, h = c.execute(text(f"SELECT count(*), md5(coalesce(string_agg(x::text, E'\\n' ORDER BY x::text), '')) "
                                  f"FROM {t} x")).one()
            linhas.append(f"{t}\t{n}\t{h}")
        max_execucao = c.execute(text("SELECT max(execucao_id) FROM ctl.execucao")).scalar()
        c.rollback()
    e.dispose()
    eo = engine_dono(cfg.origem)
    with eo.connect() as c:
        c.execute(text("SET TRANSACTION READ ONLY"))
        n_origem = c.execute(text("SELECT count(*) FROM origem.compra_cliente")).scalar()
        c.rollback()
    eo.dispose()
    return {"instante_servidor": str(instante), "linhas": linhas, "global": resumo_md5(linhas),
            "max_execucao_id": max_execucao, "origem_compra_cliente": n_origem}


def definicoes_metabase(api) -> dict:
    todas = {s.get("key"): s.get("value") for s in api.get("/api/setting")}
    saida = {k: todas.get(k) for k in SETTINGS_METABASE}
    try:
        saida["api_cache_root"] = api.get("/api/cache?model=root")
    except Exception as erro:                                       # noqa: BLE001
        saida["api_cache_root"] = f"erro: {erro}"
    saida["versao"] = api.get("/api/session/properties").get("version")
    return saida


# ============================================================================================ fase 1: SQL
def medir_sql(consultas: dict, chaves: list[str], grupo: str, valores: dict, mb) -> list[dict]:
    from src.metabase.consultas import executar
    linhas = []
    for chave in chaves:
        q = consultas[chave]
        linha = {"chave": chave, "ficheiro": q.ficheiro, "titulo": q.titulo, "grupo": grupo,
                 "le_vw_loja_semana": VISTA_LOJA in q.sql, "valores": json.dumps(valores[chave], default=str,
                                                                                  ensure_ascii=False)}
        linha["reinicio_s"] = reiniciar_dw()
        e = engine_leitura(mb)
        tempos, n_linhas, erros = [], [], []
        try:
            with ligar(e) as c:
                for _ in range(1 + EXECUCOES_QUENTE):
                    t0 = time.perf_counter()
                    try:
                        _, resultado = executar(c, q, valores[chave])
                        tempos.append(time.perf_counter() - t0)
                        n_linhas.append(len(resultado))
                    except Exception as erro:                       # noqa: BLE001 — inclui o limite de 120 s
                        tempos.append(None)
                        erros.append(f"{time.perf_counter() - t0:.1f} s: {str(erro).splitlines()[0][:200]}")
                        c.rollback()
                c.rollback()
        finally:
            e.dispose()
        linha["frio_s"] = tempos[0]
        for i, t in enumerate(tempos[1:], start=1):
            linha[f"quente_{i}_s"] = t
        est = estatisticas(tempos[1:])
        linha.update({"quente_n": est["n"], "quente_mediana_s": est["mediana"], "quente_min_s": est["minimo"],
                      "quente_max_s": est["maximo"]})
        linha["razao_frio_quente"] = (tempos[0] / est["mediana"]) if tempos[0] and est["mediana"] else None
        linha["linhas"] = n_linhas[0] if n_linhas and len(set(n_linhas)) == 1 else (
            "/".join(map(str, n_linhas)) or None)
        linha["erro"] = " | ".join(erros) or None
        log(f"SQL {grupo:9s} {chave:24s} reinício {linha['reinicio_s']:5.1f} s  frio {_s(tempos[0])}  "
            f"quente med {_s(est['mediana'])}  linhas {linha['linhas']}{'  ERRO' if erros else ''}")
        linhas.append(linha)
    return linhas


def _s(x) -> str:
    return "  falha " if x is None else f"{x:7.3f} s"


# ============================================================================================ fase 2: planos
def explain(c, sql: str, parametros: dict) -> list[str]:
    from sqlalchemy import text
    return [r[0] for r in c.execute(text("EXPLAIN (ANALYZE, BUFFERS) " + sql), parametros)]


def planos_dw(consultas: dict, chaves: list[str], valores: dict, mb, pasta: Path) -> dict:
    from src.metabase.consultas import renderizar
    saida = {}
    for chave in chaves:
        sql, parametros = renderizar(consultas[chave].sql, valores[chave])
        reinicio = reiniciar_dw()
        e = engine_leitura(mb)
        try:
            with ligar(e) as c:
                frio = explain(c, sql, parametros)
                quente = explain(c, sql, parametros)
                c.rollback()
        finally:
            e.dispose()
        cabecalho = [f"-- P-20, {agora()}, papel {mb.leitura.utilizador}, base {mb.leitura.nome}",
                     f"-- consulta {chave} ({consultas[chave].ficheiro}): {consultas[chave].titulo}",
                     f"-- valores: {json.dumps(valores[chave], default=str, ensure_ascii=False)}",
                     f"-- reinício do DW antes do plano a frio: {reinicio:.1f} s", "-- SQL:"]
        cabecalho += [f"--   {x}" for x in sql.splitlines()] + [""]
        for rotulo, linhas in (("frio", frio), ("quente", quente)):
            (pasta / f"{chave}_{rotulo}.txt").write_text("\n".join(cabecalho + linhas) + "\n", encoding="utf-8")
        nome, excl = no_mais_exclusivo(quente)
        saida[chave] = {"frio_execucao_ms": tempo_execucao(frio), "quente_execucao_ms": tempo_execucao(quente),
                        "frio_jit_ms": tempo_jit(frio), "quente_jit_ms": tempo_jit(quente),
                        "quente_no_mais_exclusivo": nome, "quente_exclusivo_ms": excl,
                        "cte_scan_frio": cte_materializadas(frio), "cte_scan_quente": cte_materializadas(quente),
                        "le_vw_loja_semana": VISTA_LOJA in consultas[chave].sql}
        log(f"plano {chave}: execução frio {saida[chave]['frio_execucao_ms']} ms, quente "
            f"{saida[chave]['quente_execucao_ms']} ms; nó mais exclusivo «{nome}» {excl:.1f} ms")
    return saida


def sql_extracao(ref: date, watermark) -> tuple[str, dict]:
    """O SQL e os parâmetros que a própria extrair_compras passaria a _copiar_para_dataframe (sem executar)."""
    from src.config import carregar_config
    from src.etl.extratores import extract_origem as eo
    from src.utils import supressao
    capturado = {}
    original = eo._copiar_para_dataframe
    eo._copiar_para_dataframe = lambda origem, sql, params, datas, reais=(): capturado.update(sql=sql, params=params)
    try:
        eo.extrair_compras(None, ref, watermark, supressao.da_config(carregar_config()).clientes)
    finally:
        eo._copiar_para_dataframe = original
    return capturado["sql"], capturado["params"]


def planos_extracao(cfg, pasta: Path | None, so_watermark: bool = False) -> dict:
    from src.utils.bd import criar_engine
    e = criar_engine(cfg.origem)
    ligacao = e.raw_connection()
    saida = {}
    try:
        cur = ligacao.cursor()
        cur.execute("SET TRANSACTION READ ONLY")
        cur.execute("SELECT current_setting('transaction_read_only'), current_user, current_database()")
        saida["transacao"] = list(cur.fetchone())
        cur.execute("SELECT max(data_hora) FROM origem.compra_cliente WHERE data_hora < %s", (WM_ANTES,))
        wm = cur.fetchone()[0]
        saida["watermark_semanal"] = str(wm)
        if not so_watermark:
            for janela, ref, marca in (("semanal", REF_SEMANAL, wm), ("inicial", REF_INICIAL, None)):
                sql, params = sql_extracao(ref, marca)
                consulta = cur.mogrify(sql, params).decode()
                saida[f"{janela}_sql"] = consulta
                for i in (1, 2):
                    cur.execute("EXPLAIN (ANALYZE, BUFFERS) " + consulta)
                    linhas = [r[0] for r in cur.fetchall()]
                    cab = [f"-- P-20, {agora()}, utilizador {saida['transacao'][1]}, base {saida['transacao'][2]}, "
                           f"transaction_read_only={saida['transacao'][0]}",
                           f"-- extração de talões, janela {janela}, referência {ref}, watermark {marca}; "
                           f"{i}.ª execução (sem reinício da origem)", f"-- SQL: {consulta}", ""]
                    (pasta / f"extracao_{janela}_{i}.txt").write_text("\n".join(cab + linhas) + "\n", encoding="utf-8")
                    saida[f"{janela}_{i}"] = linhas
        ligacao.rollback()
    finally:
        ligacao.close()
        e.dispose()
    return saida


# ============================================================================================ fase 3: API
def pedido_cronometrado(url: str, sessao: str, caminho: str, corpo: dict, timeout: int = 300) -> tuple[float, dict]:
    req = urllib.request.Request(url + caminho, data=json.dumps(corpo).encode("utf-8"), method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("X-Metabase-Session", sessao)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            bruto = r.read()
        t = time.perf_counter() - t0
    except urllib.error.HTTPError as erro:
        t = time.perf_counter() - t0
        return t, {"status": f"HTTP {erro.code}", "error": erro.read().decode("utf-8", "replace")[:300]}
    return t, json.loads(bruto.decode("utf-8"))


def cartoes_metabase(api, consultas: dict) -> list[dict]:
    """Cartões da coleção principal, pela ordem de provisionar.verificar, com os parâmetros por omissão."""
    from src.metabase.dashboards import COLECAO
    from src.metabase.provisionar import _colecao_existente, _descendentes, _itens_em
    raiz = _colecao_existente(api, COLECAO)
    if raiz is None:
        raise RuntimeError(f"a coleção «{COLECAO}» não existe no Metabase")
    titulos = {q.titulo: k for k, q in consultas.items()}
    cartoes = []
    for nome, dash_id in sorted(_itens_em(api, [raiz, *_descendentes(api, raiz)], "dashboard").items()):
        d = api.get(f"/api/dashboard/{dash_id}")
        parametros = {p["id"]: p for p in d.get("parameters", [])}
        for dc in d.get("dashcards", d.get("ordered_cards", [])):
            if not dc.get("card_id"):
                continue
            valores = []
            for m in dc.get("parameter_mappings", []):
                p = parametros[m["parameter_id"]]
                if p.get("default") is not None:
                    valores.append({"id": p["id"], "type": p["type"], "target": m["target"], "value": p["default"]})
            chave = chave_do_cartao(dc["card"]["name"], titulos)
            sql_mb = sql_do_cartao(dc["card"].get("dataset_query") or {})
            cartoes.append({"dashboard": nome, "dashboard_id": dash_id, "dashcard_id": dc["id"],
                            "card_id": dc["card_id"], "cartao": dc["card"]["name"], "chave": chave,
                            "parametros": valores,
                            "sql_metabase_igual": None if sql_mb is None else sql_mb.strip() == consultas[chave].sql.strip()})
    return cartoes


def religar_metabase(api, mb, limite_s: float = 300.0) -> dict:
    """Depois dos reinícios do DW, o Metabase perde as ligações à sua base (metabase_app, no mesmo servidor) e ao DW,
    e o primeiro pedido falha. Repete pedidos até 10 sucessos seguidos na base da aplicação e 20 `SELECT 1` seguidos
    no DW pela API. Não é medição: só repõe as ligações antes da fase 3."""
    from src.metabase.dashboards import BASE_METABASE
    from src.metabase.provisionar import ErroMetabase, autenticar, esperar
    t0, falhas_app, falhas_dw, seguidos = time.perf_counter(), 0, 0, 0
    while seguidos < 10:
        if time.perf_counter() - t0 > limite_s:
            raise RuntimeError("o Metabase não voltou a responder à base da aplicação")
        try:
            if seguidos == 0:
                esperar(api)
                autenticar(api, mb)
            api.get("/api/user/current")
            seguidos += 1
        except (ErroMetabase, OSError, ValueError):
            falhas_app, seguidos = falhas_app + 1, 0
            time.sleep(2)
    bases = api.get("/api/database")
    bases = bases.get("data", bases) if isinstance(bases, dict) else bases
    base_id = next(b["id"] for b in bases if b["name"] == BASE_METABASE)
    seguidos = 0
    while seguidos < 20:
        if time.perf_counter() - t0 > limite_s:
            raise RuntimeError("o Metabase não voltou a ligar ao DW")
        try:
            r = api.post("/api/dataset", {"database": base_id, "type": "native", "native": {"query": "SELECT 1"}})
            ok = r.get("status") == "completed"
        except (ErroMetabase, OSError, ValueError):
            ok = False
        if ok:
            seguidos += 1
        else:
            falhas_dw, seguidos = falhas_dw + 1, 0
            time.sleep(1)
    return {"falhas_app": falhas_app, "falhas_dw": falhas_dw, "segundos": time.perf_counter() - t0}


def medir_api(api, cartoes: list[dict]) -> list[dict]:
    linhas = []
    for c in cartoes:
        caminho = f"/api/dashboard/{c['dashboard_id']}/dashcard/{c['dashcard_id']}/card/{c['card_id']}/query"
        relogios, running, estados, n_linhas, truncados, cached, erros = [], [], [], [], [], [], []
        for i in range(1 + EXECUCOES_QUENTE):
            t, r = pedido_cronometrado(api.url, api.sessao, caminho, {"parameters": c["parametros"]})
            estado = r.get("status")
            if i == 0:
                aquecimento = (t, estado)
                continue
            ok = estado == "completed"
            relogios.append(t if ok else None)
            running.append(r.get("running_time") if ok else None)
            estados.append(estado)
            n_linhas.append(r.get("row_count"))
            truncados.append((r.get("data") or {}).get("rows_truncated"))
            cached.append(r.get("cached"))
            if not ok:
                erros.append(str(r.get("error", ""))[:200])
        est, est_rt = estatisticas(relogios), estatisticas(running)
        linha = {k: c[k] for k in ("dashboard", "dashboard_id", "dashcard_id", "card_id", "cartao", "chave",
                                   "sql_metabase_igual")}
        linha["parametros"] = json.dumps([p["value"] for p in c["parametros"]], ensure_ascii=False)
        linha.update({"aquecimento_s": aquecimento[0], "aquecimento_estado": aquecimento[1]})
        for i, (t, rt) in enumerate(zip(relogios, running), start=1):
            linha[f"relogio_{i}_s"] = t
            linha[f"running_{i}_ms"] = rt
        linha.update({"relogio_n": est["n"], "relogio_mediana_s": est["mediana"], "relogio_min_s": est["minimo"],
                      "relogio_max_s": est["maximo"], "running_mediana_ms": est_rt["mediana"],
                      "estados": "/".join(sorted(set(map(str, estados)))),
                      "linhas_api": n_linhas[0] if len(set(n_linhas)) == 1 else "/".join(map(str, n_linhas)),
                      "rows_truncated": truncados[0] if len(set(map(str, truncados))) == 1 else "/".join(map(str, truncados)),
                      "cached": "/".join(sorted(set(map(str, cached)))), "erro": " | ".join(erros) or None})
        log(f"API {c['chave']:24s} relógio med {_s(est['mediana'])}  running med {est_rt['mediana']} ms  "
            f"linhas {linha['linhas_api']}  {linha['estados']}")
        linhas.append(linha)
    return linhas


# ============================================================================================ fase 4: tamanhos
def tamanhos(cfg) -> dict:
    from sqlalchemy import text

    from src.reviews import cliente, config_reviews
    saida = {"bases": {}}
    e = engine_dono(cfg.dw)
    with e.connect() as c:
        c.execute(text("SET TRANSACTION READ ONLY"))
        for b in BASES_DW:
            saida["bases"][b] = c.execute(text("SELECT pg_database_size(:b)"), {"b": b}).scalar()
        saida["tabelas"] = [dict(r._mapping) for r in c.execute(text(
            """SELECT n.nspname AS esquema, c.relname AS tabela, c.relkind AS tipo,
                      pg_total_relation_size(c.oid) AS total_b, pg_table_size(c.oid) AS dados_toast_b,
                      pg_indexes_size(c.oid) AS indices_b
               FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
               WHERE c.relkind IN ('r', 'm', 'p') AND NOT c.relisshared
               ORDER BY 1, 2"""))]
        saida["raw_execucoes"] = []
        for t in sorted({x["tabela"] for x in saida["tabelas"] if x["esquema"] == "raw"}):
            for execucao, n in c.execute(text(f"SELECT execucao_id, count(*) FROM raw.{t} GROUP BY 1 ORDER BY 1")):
                saida["raw_execucoes"].append({"tabela": f"raw.{t}", "execucao_id": execucao, "linhas": n,
                                               "copias_por_execucao": t in RAW_COPIAS})
        c.rollback()
    e.dispose()
    eo = engine_dono(cfg.origem)
    with eo.connect() as c:
        c.execute(text("SET TRANSACTION READ ONLY"))
        saida["bases"][BASE_ORIGEM] = c.execute(text("SELECT pg_database_size(:b)"), {"b": BASE_ORIGEM}).scalar()
        c.rollback()
    eo.dispose()
    cr = config_reviews()
    m = cliente(cr, "leitura")
    try:
        stats = m[cr.base].command({"dbStats": 1, "scale": 1})
    finally:
        m.close()
    saida["mongo"] = {k: stats.get(k) for k in ("db", "collections", "objects", "dataSize", "storageSize",
                                                 "indexSize", "totalSize", "scaleFactor")}
    saida["entradas"] = entradas(cfg, cr)
    return saida


def entradas(cfg, cr) -> list[dict]:
    linhas = []
    for manifesto, pasta, fonte in ((RAIZ / "data/sources/manifesto_sha256.csv", cfg.dados_origem_dir, "csv"),
                                    (RAIZ / "data/sources/manifesto_reviews_sha256.csv", cr.dados_dir, "reviews")):
        with manifesto.open(encoding="utf-8", newline="") as f:
            for x in csv.DictReader(f):
                caminho = Path(pasta) / x["ficheiro"]
                disco = caminho.stat().st_size if caminho.is_file() else None
                linhas.append({"fonte": fonte, "ficheiro": x["ficheiro"], "bytes_manifesto": int(x["bytes"]),
                               "bytes_disco": disco, "igual": disco == int(x["bytes"])})
    return linhas


def agregar_tamanhos(t: dict) -> dict:
    esquemas: dict[str, dict] = {}
    for x in t["tabelas"]:
        e = esquemas.setdefault(x["esquema"], {"total_b": 0, "dados_toast_b": 0, "indices_b": 0, "relacoes": 0})
        for k in ("total_b", "dados_toast_b", "indices_b"):
            e[k] += x[k]
        e["relacoes"] += 1
    soma = sum(e["total_b"] for e in esquemas.values())
    dw_b = t["bases"]["visuelle_dw"]
    res, frac, ok = residuo(soma, dw_b)
    raw = [x for x in t["tabelas"] if x["esquema"] == "raw"]
    raw_reviews = sum(x["total_b"] for x in raw if x["tabela"] in RAW_REVIEWS)
    raw_csv = sum(x["total_b"] for x in raw if x["tabela"] not in RAW_REVIEWS)
    mongo_b = (t["mongo"]["storageSize"] or 0) + (t["mongo"]["indexSize"] or 0)
    f = fatores(raw_csv, raw_reviews, dw_b, t["bases"][BASE_ORIGEM], mongo_b)
    copias = [x for x in t["raw_execucoes"] if x["copias_por_execucao"]]
    ultima = {}
    for x in copias:
        ultima[x["tabela"]] = max(ultima.get(x["tabela"], -1), x["execucao_id"] if x["execucao_id"] is not None else -1)
    indices_b = sum(e["indices_b"] for e in esquemas.values())
    painel = next((x["total_b"] for x in t["tabelas"] if (x["esquema"], x["tabela"]) == ("ml", "painel_par_semana")), 0)
    entradas_ok = (sum(x["bytes_manifesto"] for x in t["entradas"] if x["fonte"] == "csv") == ENTRADA_CSV_B
                   and sum(x["bytes_manifesto"] for x in t["entradas"] if x["fonte"] == "reviews") == ENTRADA_REVIEWS_B)
    return {"esquemas": esquemas, "soma_esquemas_b": soma, "residuo_b": res, "residuo_fracao": frac, "residuo_ok": ok,
            "raw_csv_b": raw_csv, "raw_reviews_b": raw_reviews, "mongo_disco_b": mongo_b, "fatores": f,
            "indices_b": indices_b, "indices_fracao": indices_b / dw_b, "painel_b": painel,
            "copias_linhas": sum(x["linhas"] for x in copias),
            "copias_execucoes": len({x["execucao_id"] for x in copias}),
            "copias_ultima": sum(x["linhas"] for x in copias if x["execucao_id"] == ultima[x["tabela"]]),
            "entradas_manifestos_ok": entradas_ok,
            "entradas_disco_ok": all(x["igual"] for x in t["entradas"])}


# ============================================================================================ orquestração
def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="P-20 (E27): desempenho das consultas e tamanho por camada (só leitura).")
    p.add_argument("--ensaio", action="store_true", help="ensaio de canalização: só os 2 cartões do acréscimo")
    p.add_argument("--saida", type=Path, default=PASTA, help="pasta das evidências (o ensaio exige outra pasta)")
    p.add_argument("--so-md5", action="store_true", help="só o resumo MD5 (antes ou depois, à parte)")
    p.add_argument("--reler-planos", action="store_true",
                   help="revisão: volta a ler os planos guardados com o código atual, sem bases, e escreve "
                        "revisao_planos.json")
    args = p.parse_args(argv)
    if args.reler_planos:
        escolhidos = json.loads((args.saida / "resumo.json").read_text(encoding="utf-8"))["planos_escolhidos"]
        relidos = {"commit_resumo": "c1c1481", "instante": agora(), "planos": reler_planos(args.saida / "planos",
                                                                                            escolhidos)}
        escrever_json(args.saida / "revisao_planos.json", relidos)
        for k, v in relidos["planos"].items():
            print(f"{k}: «{v['no_mais_exclusivo']}» {v['exclusivo_ms']:.1f} ms de {v['execucao_ms']} ms; "
                  f"CTE Scan {v['cte_scan']}")
        return 0

    from src.config import carregar_config
    from src.metabase import config_metabase
    from src.metabase.consultas import ler_consultas
    from src.metabase.dashboards import DASHBOARDS, FILTROS
    from src.metabase.provisionar import Api, autenticar, esperar

    cfg = carregar_config()
    mb = config_metabase(cfg)
    if args.so_md5:
        m = md5_tabelas(cfg)
        print(f"# {m['instante_servidor']} (hora do servidor)\n" + "\n".join(m["linhas"]))
        print(f"resumo global: {m['global']}; max(execucao_id) = {m['max_execucao_id']}; "
              f"origem.compra_cliente = {m['origem_compra_cliente']}")
        return 0
    if args.ensaio and args.saida.resolve() == PASTA:
        print("ERRO: o ensaio escreve noutra pasta (--saida), para não se confundir com as evidências publicadas.")
        return 2
    saida = args.saida
    (saida / "planos").mkdir(parents=True, exist_ok=True)
    resumo = {"inicio": agora(), "ensaio": args.ensaio, "comando": " ".join(sys.argv)}
    t_inicio = time.perf_counter()

    # (0) -------------------------------------------------------------------------------------------------------
    log("fase 0: máquina, configuração, Metabase e MD5 antes")
    info = maquina()
    resumo["maquina"] = info
    resumo["maquina_resumo"] = resumo_maquina(info)
    resumo["configuracao_pg"] = configuracao_pg(cfg, mb)
    resumo["latencia_health"] = latencia_health(mb.url)
    api = Api(endereco_ipv4(mb.url))
    resumo["url_api"] = api.url
    esperar(api)
    autenticar(api, mb)
    resumo["metabase"] = definicoes_metabase(api)
    resumo["md5_antes"] = md5_tabelas(cfg)
    log(f"MD5 antes: {resumo['md5_antes']['global']} (max execucao_id {resumo['md5_antes']['max_execucao_id']})")
    escrever_json(saida / "maquina.json", {k: resumo[k] for k in ("maquina", "maquina_resumo", "configuracao_pg",
                                                                  "metabase", "latencia_health", "url_api")})

    consultas = ler_consultas()
    registadas, acrescimo = separar_registadas(consultas)
    por_chave = cartoes_por_chave(DASHBOARDS)
    valores = {k: valores_cartao(consultas[k].variaveis, por_chave[k][1], FILTROS) for k in consultas}

    # (1) -------------------------------------------------------------------------------------------------------
    log(f"fase 1: SQL a frio e a quente ({0 if args.ensaio else len(registadas)} registadas, {len(acrescimo)} do "
        "acréscimo)")
    tempos_sql = [] if args.ensaio else medir_sql(consultas, registadas, "registada", valores, mb)
    tempos_sql += medir_sql(consultas, acrescimo, "acrescimo", valores, mb)
    escrever_csv(saida / "tempos_sql.csv", [{"ordem": i, **x} for i, x in enumerate(tempos_sql, start=1)])

    # (2) -------------------------------------------------------------------------------------------------------
    medianas = {x["chave"]: x["quente_mediana_s"] for x in tempos_sql if x["grupo"] == "registada"}
    escolhidas = [acrescimo[0]] if args.ensaio else escolher_planos(medianas, {k: consultas[k].sql for k in consultas})
    log(f"fase 2: planos de {escolhidas} e da extração de talões")
    resumo["planos_escolhidos"] = escolhidas
    resumo["planos"] = planos_dw(consultas, escolhidas, valores, mb, saida / "planos")
    extracao = planos_extracao(cfg, saida / "planos", so_watermark=args.ensaio)
    resumo["extracao"] = {k: v for k, v in extracao.items() if not k.endswith(("_1", "_2"))}
    if not args.ensaio:
        resumo["extracao"]["h2"] = leitura_h2([extracao["semanal_1"], extracao["semanal_2"]],
                                              [extracao["inicial_1"], extracao["inicial_2"]])
        resumo["extracao"]["nos_compra_cliente"] = {k: nos_compra_cliente(extracao[k]) for k in
                                                    ("semanal_1", "semanal_2", "inicial_1", "inicial_2")}
        resumo["extracao"]["execucao_ms"] = {k: tempo_execucao(extracao[k]) for k in
                                             ("semanal_1", "semanal_2", "inicial_1", "inicial_2")}

    # (3) -------------------------------------------------------------------------------------------------------
    log("fase 3: API do Metabase")
    resumo["religacao_metabase"] = religar_metabase(api, mb)
    log(f"religação do Metabase depois dos reinícios: {resumo['religacao_metabase']}")
    cartoes = cartoes_metabase(api, consultas)
    resumo["cartoes_metabase"] = len(cartoes)
    if args.ensaio:
        cartoes = [c for c in cartoes if c["chave"] in ACRESCIMO]
    else:
        cartoes = ([c for c in cartoes if c["chave"] not in ACRESCIMO] + [c for c in cartoes if c["chave"] in ACRESCIMO])
    tempos_api = medir_api(api, cartoes)
    sql_por_chave = {x["chave"]: x for x in tempos_sql}
    for linha in tempos_api:
        s = sql_por_chave.get(linha["chave"], {})
        linha["grupo"] = "acrescimo" if linha["chave"] in ACRESCIMO else "registada"
        linha["linhas_sql"] = s.get("linhas")
        linha["validacao_linhas"] = validar_linhas(s.get("linhas"), linha["linhas_api"], linha["rows_truncated"])
        linha["sql_quente_mediana_s"] = s.get("quente_mediana_s")
        linha["api_menos_sql_s"] = (linha["relogio_mediana_s"] - s["quente_mediana_s"]
                                    if linha["relogio_mediana_s"] is not None and s.get("quente_mediana_s") is not None
                                    else None)
        linha["classe"] = classe(linha["relogio_mediana_s"])
        rt = linha["running_mediana_ms"]
        linha["classe_running_time"] = classe(None if rt is None else rt / 1000)
    escrever_csv(saida / "tempos_api.csv", [{"ordem": i, **x} for i, x in enumerate(tempos_api, start=1)])

    # (4) -------------------------------------------------------------------------------------------------------
    log("fase 4: tamanhos")
    t = tamanhos(cfg)
    agregado = agregar_tamanhos(t)
    resumo["tamanhos"] = {"bases": t["bases"], "mongo": t["mongo"], **agregado}
    escrever_csv(saida / "tamanhos_bases.csv", [{"base": k, "bytes": v} for k, v in t["bases"].items()])
    escrever_csv(saida / "tamanhos_esquemas.csv", [{"esquema": k, **v} for k, v in sorted(agregado["esquemas"].items())])
    escrever_csv(saida / "tamanhos_tabelas.csv", t["tabelas"])
    escrever_csv(saida / "raw_execucoes.csv", t["raw_execucoes"])
    escrever_csv(saida / "entradas.csv", t["entradas"])
    escrever_json(saida / "mongo_dbstats.json", t["mongo"])

    # (5) -------------------------------------------------------------------------------------------------------
    resumo["md5_depois"] = md5_tabelas(cfg)
    resumo["md5_iguais"] = (resumo["md5_antes"]["global"] == resumo["md5_depois"]["global"]
                            and resumo["md5_antes"]["max_execucao_id"] == resumo["md5_depois"]["max_execucao_id"]
                            and resumo["md5_antes"]["origem_compra_cliente"] == resumo["md5_depois"]["origem_compra_cliente"])
    log(f"MD5 depois: {resumo['md5_depois']['global']}; iguais: {resumo['md5_iguais']}")

    # leitura -----------------------------------------------------------------------------------------------------
    if not args.ensaio:
        resumo["leitura"] = leitura(resumo, tempos_sql, tempos_api, consultas)
        resumo["textos"] = texto_publicar(resumo["leitura"])
    resumo["fim"] = agora()
    resumo["duracao_s"] = time.perf_counter() - t_inicio
    escrever_json(saida / "resumo.json", resumo)
    log(f"fim ({resumo['duracao_s'] / 60:.1f} min); evidências em {saida}")
    for frase in resumo.get("textos", []):
        print("\n" + frase)
    return 0


def leitura(resumo: dict, tempos_sql: list[dict], tempos_api: list[dict], consultas: dict) -> dict:
    """Junta os números que a regra de leitura e o texto a publicar usam (só os 47 registados entram)."""
    api_reg = [x for x in tempos_api if x["grupo"] == "registada"]
    sql_reg = [x for x in tempos_sql if x["grupo"] == "registada"]
    classes = contar_classes([x["classe"] for x in api_reg])
    acima = [(x["dashboard"], consultas[x["chave"]].titulo, x["relogio_mediana_s"]) for x in api_reg
             if x["classe"] in ("mais_10s", "falha")]
    vista = [k for k in resumo["planos_escolhidos"] if resumo["planos"][k]["le_vw_loja_semana"]]
    medianas = {x["chave"]: x["quente_mediana_s"] for x in sql_reg}
    adr = None
    if vista:
        k = sorted(vista, key=lambda c: (-(medianas.get(c) or 0), list(medianas).index(c)))[0]
        pl = resumo["planos"][k]
        adr = {"chave": k, "titulo": consultas[k].titulo, "t_ms": pl["quente_execucao_ms"],
               "no": pl["quente_no_mais_exclusivo"], "x_ms": pl["quente_exclusivo_ms"]}
    cte = sorted({c for k in vista for c in resumo["planos"][k]["cte_scan_frio"] + resumo["planos"][k]["cte_scan_quente"]})
    mr = resumo["maquina_resumo"]
    tam = resumo["tamanhos"]
    return {"data": resumo["inicio"][:10], **mr,
            "n_registadas_api": len(api_reg), "n_registadas_sql": len(sql_reg),
            "classes": classes, "classes_running_time": contar_classes([x["classe_running_time"] for x in api_reg]),
            "cartoes_acima": acima, "h1": "confirmada" if not acima and len(api_reg) == N_REGISTADAS else "refutada",
            "razoes_frio": [x["razao_frio_quente"] for x in sql_reg if x["razao_frio_quente"] is not None],
            "api_menos_sql": [x["api_menos_sql_s"] for x in api_reg if x["api_menos_sql_s"] is not None],
            "validacao_linhas_falhas": [x["chave"] for x in api_reg if not x["validacao_linhas"]],
            "sql_metabase_diferente": [x["chave"] for x in tempos_api if x["sql_metabase_igual"] is False],
            "planos_vista": vista, "cte_materializadas": cte, "adr": adr, "h2": resumo["extracao"].get("h2"),
            "tamanhos": {"dw_b": tam["bases"]["visuelle_dw"], "demo_b": tam["bases"]["visuelle_dw_demo"],
                         "app_b": tam["bases"]["metabase_app"], "origem_b": tam["bases"][BASE_ORIGEM],
                         "esquemas_b": {k: v["total_b"] for k, v in tam["esquemas"].items()},
                         "mongo_storage_b": tam["mongo"]["storageSize"], "mongo_index_b": tam["mongo"]["indexSize"]},
            "fatores": tam["fatores"],
            "decomposicao": {"indices_b": tam["indices_b"], "indices_fracao": tam["indices_fracao"],
                             "painel_b": tam["painel_b"], "linhas": tam["copias_linhas"],
                             "execucoes": tam["copias_execucoes"], "ultima": tam["copias_ultima"]}}


if __name__ == "__main__":
    sys.exit(main())
