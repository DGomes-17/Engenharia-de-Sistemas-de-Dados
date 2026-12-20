"""Verificação SÓ DE LEITURA da Fase 9 (reviews da Amazon em MongoDB, ADR-0019).

Lê o DW numa transação READ ONLY e o MongoDB com o utilizador só de leitura; não altera nada. Reconcilia o facto
com os ficheiros originais, lidos de forma independente do MongoDB e do ETL, em 3 semanas sorteadas (semente fixa).

Uso (a partir da raiz do projeto, com o ambiente virtual ativo):
    python -m src.utils.verificar_fase9                 # verificações (≈ 2 min: relê os ficheiros originais)
    python -m src.utils.verificar_fase9 --amostra 100   # + amostra de correspondências para validação (manual ou assistida)
    python -m src.utils.verificar_fase9 --precisao      # precisão da amostra já marcada (não liga às bases)

Termina com código 0 se todas as verificações passarem e 1 caso contrário (com --precisao: 1 se faltar o ficheiro
ou houver itens por marcar).
"""
from __future__ import annotations

import argparse
import gzip
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy import text
from statsmodels.stats.proportion import proportion_confint

from src.config import RAIZ_PROJETO, carregar_config
from src.etl.extratores.extract_reviews import ultima_carga
from src.etl.transforms.transform_reviews import NOTAS_VALIDAS, e_vestuario, padrao_termos, texto_produto
from src.reviews import (FICHEIRO_PRODUTOS, FICHEIRO_REVIEWS, FICHEIROS_REVIEWS, JANELA_FIM, JANELA_INICIO,
                         MANIFESTO_REVIEWS, cliente, config_reviews, ms)
from src.utils.bd import criar_engine
from src.utils.integridade import verificar as verificar_manifesto

FONTE = "mongo.reviews_amazon"
SEMANAS = (JANELA_FIM - JANELA_INICIO).days // 7                     # 173
SEMENTE = 20261109
VIABILIDADE = {"categoria": 7, "cor": 7, "tecido": 2}                  # séries robustas no estudo de 2026-11-08
AMOSTRA = RAIZ_PROJETO / "docs" / "fase9_amostra_correspondencias.md"   # fora do Git: tem títulos da Amazon
MARCAS = ("s", "n", "?")
PERGUNTA = "Correto (s/n/?):"

resultados: list[tuple[bool, str, str]] = []


def verificar(nome: str, obtido, esperado) -> None:
    ok = obtido == esperado
    resultados.append((ok, nome, f"{obtido}" if ok else f"obtido {obtido!r}, esperado {esperado!r}"))


def recontar_dos_ficheiros(pasta, semanas: list[date], termos: list[str]) -> dict:
    """Recontagem independente (ficheiros -> contagens), só para as semanas pedidas."""
    janelas = [(ms(s), ms(s + timedelta(days=7)), s) for s in semanas]
    linhas, reviews = set(), []
    with gzip.open(pasta / FICHEIRO_REVIEWS, "rt", encoding="utf-8") as f:
        for linha in f:
            r = json.loads(linha)
            semana = next((s for i, fim, s in janelas if i <= r["timestamp"] < fim), None)
            if semana is not None and linha not in linhas:             # linhas idênticas contam uma vez (Q11)
                linhas.add(linha)
                reviews.append((r["parent_asin"], r["rating"], semana))
    precisos = {pa for pa, _, _ in reviews}
    produtos = {}
    with gzip.open(pasta / FICHEIRO_PRODUTOS, "rt", encoding="utf-8") as f:
        for linha in f:
            p = json.loads(linha)
            if p["parent_asin"] in precisos:
                produtos[p["parent_asin"]] = p
    padrao = padrao_termos(termos)
    contagem, total = Counter(), Counter()
    for pa, nota, semana in reviews:
        p = produtos.get(pa)
        if p is None or nota not in NOTAS_VALIDAS or not e_vestuario(p.get("title")):
            continue
        total[semana] += 1
        texto = texto_produto(p.get("title"), p.get("categories"), p.get("features"), p.get("details"))
        for termo in set(padrao.findall(texto)):
            contagem[(termo, semana)] += 1
    return {k: (n, total[k[1]]) for k, n in contagem.items()}


def partes_produto(p) -> dict[str, str]:
    return {"título": texto_produto(p.get("title"), None, None, None),
            "categorias": texto_produto(None, p.get("categories"), None, None),
            "características": texto_produto(None, None, p.get("features"), None),
            "detalhes": texto_produto(None, None, None, p.get("details"))}


def realcar(texto: str, termo: str) -> str:
    """Põe o termo a negrito onde aparece como palavra inteira, sem distinguir maiúsculas (como no ETL)."""
    return re.sub(rf"\b({re.escape(termo)})\b", r"**\1**", texto, flags=re.IGNORECASE)


def contexto(texto: str, termo: str, margem: int = 60) -> str:
    """Excerto à volta da 1.ª ocorrência do termo, com o termo a negrito ('' se não aparecer)."""
    m = re.search(rf"\b{re.escape(termo)}\b", texto, flags=re.IGNORECASE)
    if m is None:
        return ""
    i, f = max(0, m.start() - margem), min(len(texto), m.end() + margem)
    return ("…" if i > 0 else "") + realcar(" ".join(texto[i:f].split()), termo) + ("…" if f < len(texto) else "")


def formatar_amostra(escolhidos: list[tuple], n_candidatos: int, n: int) -> str:
    """escolhidos: (parent_asin, termo, tipo, onde, documento do produto). Ordena por tipo, termo e produto."""
    total = f"{n_candidatos:,}".replace(",", " ")
    linhas = [
        "# Fase 9 — amostra para validação (manual ou assistida) das correspondências produto × atributo", "",
        f"Gerada por `python -m src.utils.verificar_fase9 --amostra {n}` (semente {SEMENTE}): {len(escolhidos)} "
        f"correspondências sorteadas entre {total} de produtos de vestuário. Ficheiro local, fora do Git, porque tem "
        "títulos de produtos da Amazon.", "",
        "## Porquê", "",
        "O ETL liga cada review às categorias, cores e tecidos cujo termo aparece no texto do produto (título, "
        "categorias, características e detalhes). A recontagem do `verificar_fase9` confirma as contagens, mas não que "
        "cada ligação está certa: «dress pants» contém «dress» e não é um vestido. Esta amostra estima a precisão da "
        "ligação.", "",
        "## Como marcar", "",
        f"Em cada item, escreve uma letra a seguir a «{PERGUNTA}», com base no texto mostrado.", "",
        "- **s**: o termo descreve o produto: a peça ou o corte (`dress` num vestido, `long sleeve` numa peça de manga "
        "comprida), uma cor em que o produto existe (basta uma, ex.: «3 Black / 2 White») ou um tecido da composição.",
        "- **n**: o termo aparece, mas não descreve o produto: tem outro sentido (`dress pants`, «Black Friday», nomes "
        "de equipas ou de marcas) ou refere-se a outra peça ou a um acessório.",
        "- **?**: o texto não chega para decidir; fica fora da conta.", "",
        "No fim, `python -m src.utils.verificar_fase9 --precisao` dá a precisão, s ÷ (s + n), com o intervalo de "
        "confiança de 95 % (Wilson), no total e por tipo.", ""]
    for i, (pa, termo, tipo, onde, p) in enumerate(sorted(escolhidos, key=lambda x: (x[2], x[1], x[0])), 1):
        linhas += [f"### {i}. `{termo}` · {tipo} · {pa}", "",
                   f"- Título: {realcar(' '.join((p.get('title') or '').split()), termo)}",
                   f"- Encontrado em: {onde}"]
        if "título" not in onde:
            campo = onde.split(", ")[0]
            texto = (partes_produto(p).get(campo) or
                     texto_produto(p.get("title"), p.get("categories"), p.get("features"), p.get("details")))
            linhas.append(f"- Contexto ({campo}): {contexto(texto, termo)}")
        linhas += ["", f"{PERGUNTA} ", ""]
    return "\n".join(linhas)


def escrever_amostra(db, tipos: dict[str, str], n: int, destino: Path = AMOSTRA) -> int:
    """tipos: termo (minúsculas) -> tipo do atributo. Mesma lista de candidatos e semente: mesma amostra."""
    padrao = padrao_termos(tipos)
    campos = {"title": 1, "categories": 1, "features": 1, "details": 1}
    candidatos = []
    for p in db.produtos.find({}, campos).sort("_id", 1):
        if not e_vestuario(p.get("title")):
            continue
        por_parte = {onde: set(padrao.findall(txt)) for onde, txt in partes_produto(p).items()}
        texto = texto_produto(p.get("title"), p.get("categories"), p.get("features"), p.get("details"))
        for termo in sorted(set(padrao.findall(texto))):
            onde = ", ".join(o for o, achados in por_parte.items() if termo in achados) or "fronteira entre campos"
            candidatos.append((p["_id"], termo, onde))
    amostra = random.Random(SEMENTE).sample(candidatos, min(n, len(candidatos)))
    produtos = {p["_id"]: p for p in db.produtos.find({"_id": {"$in": sorted({pa for pa, _, _ in amostra})}}, campos)}
    escolhidos = [(pa, termo, tipos[termo], onde, produtos[pa]) for pa, termo, onde in amostra]
    destino.write_text(formatar_amostra(escolhidos, len(candidatos), n) + "\n", encoding="utf-8")
    return len(amostra)


def ler_marcas(texto: str) -> list[tuple[str, str]]:
    """(tipo, 1.ª letra da resposta) de cada item; '' se ainda não foi marcado."""
    marcas, tipo = [], ""
    for linha in texto.splitlines():
        if linha.startswith("### "):
            tipo = linha.split(" · ")[1].strip()
        elif linha.startswith(PERGUNTA):
            marcas.append((tipo, linha[len(PERGUNTA):].strip().lower()[:1]))
    return marcas


def precisao(marcas: list[tuple[str, str]]) -> dict[str, dict]:
    """Por tipo e no total: s, n, ?, por marcar, precisão s/(s+n) e IC de 95 % de Wilson (None sem itens julgados)."""
    grupos: dict[str, Counter] = defaultdict(Counter)
    for tipo, marca in marcas:
        chave = marca if marca in MARCAS else "por marcar"
        grupos["total"][chave] += 1
        grupos[tipo][chave] += 1
    resultado = {}
    for nome, c in grupos.items():
        julgados = c["s"] + c["n"]
        resultado[nome] = {**{k: c[k] for k in (*MARCAS, "por marcar")},
                           "precisao": c["s"] / julgados if julgados else None,
                           "ic95": tuple(proportion_confint(c["s"], julgados, alpha=0.05, method="wilson"))
                           if julgados else None}
    return resultado


def imprimir_precisao(caminho: Path = AMOSTRA) -> int:
    if not caminho.exists():
        print(f"{caminho.name} não existe: gera-o com --amostra 100")
        return 1
    marcas = ler_marcas(caminho.read_text(encoding="utf-8"))
    if not marcas:
        print(f"{caminho.name} não tem itens no formato esperado: gera-o de novo com --amostra 100")
        return 1
    pct = lambda x: f"{100 * x:.1f}".replace(".", ",") + " %"
    r = precisao(marcas)
    print(f"{caminho.name}: {len(marcas)} itens")
    for nome in ["total", *sorted(k for k in r if k != "total")]:
        x = r[nome]
        p = ("sem itens julgados" if x["precisao"] is None else
             f"precisão {pct(x['precisao'])} [IC 95 %: {pct(x['ic95'][0])}; {pct(x['ic95'][1])}]")
        print(f"  {nome:<10} s={x['s']:<3} n={x['n']:<3} ?={x['?']:<3} por marcar={x['por marcar']:<3} {p}")
    falta = r["total"]["por marcar"]
    if falta:
        print(f"Faltam {falta} itens por marcar (ou com resposta que não é s, n ou ?).")
    return 1 if falta else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verificação só de leitura da Fase 9 (reviews em MongoDB).")
    parser.add_argument("--amostra", type=int, default=0, help="escreve N correspondências para validação (manual ou assistida)")
    parser.add_argument("--precisao", action="store_true",
                        help="calcula a precisão a partir da amostra já marcada (não liga às bases)")
    args = parser.parse_args(argv)
    if args.precisao:
        return imprimir_precisao()
    if args.amostra and AMOSTRA.exists() and any(m in MARCAS for _, m in ler_marcas(AMOSTRA.read_text(encoding="utf-8"))):
        print(f"{AMOSTRA.name} já tem marcas e está fora do Git: muda-lhe o nome antes de gerar outra amostra")
        return 1
    cfg, cr = carregar_config(), config_reviews()
    dw = criar_engine(cfg.dw)
    try:
        with cliente(cr, "leitura") as ligacao, dw.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            um = lambda sql, **p: c.execute(text(sql), p).scalar_one()
            todos = lambda sql, **p: c.execute(text(sql), p).all()
            db = ligacao[cr.base]
            print(f"DW {um('SELECT current_database()')} em {cfg.dw.host}:{cfg.dw.porta}; "
                  f"MongoDB {cr.host}:{cr.porta}/{cr.base}\n")

            # ---- 1. ficheiros, carga no MongoDB e índices
            verificar("1. ficheiros iguais ao manifesto (SHA-256)",
                      verificar_manifesto(cr.dados_dir, MANIFESTO_REVIEWS, FICHEIROS_REVIEWS), [])
            carga = ultima_carga(db)["contagens"]
            verificar("1. reviews no MongoDB = únicas da última carga", db.reviews.count_documents({}), carga["unicas"])
            verificar("1. únicas = na janela - linhas repetidas", carga["unicas"],
                      carga["na_janela"] - carga["linhas_repetidas"])
            verificar("1. produtos no MongoDB = produtos com reviews e metadados", db.produtos.count_documents({}),
                      carga["produtos_na_janela"])
            limites = list(db.reviews.aggregate([{"$group": {"_id": None, "min": {"$min": "$timestamp"},
                                                             "max": {"$max": "$timestamp"}}}]))[0]
            verificar("1. timestamps dentro da janela [2016-10-31, 2020-02-24)",
                      ms(JANELA_INICIO) <= limites["min"] and limites["max"] < ms(JANELA_FIM), True)
            verificar("1. índices timestamp e parent_asin",
                      {"ix_timestamp", "ix_parent_asin"} <= set(db.reviews.index_information()), True)

            # ---- 2. DW: estrutura, grão e ausência de informação futura
            verificar("2. 12_reviews.sql aplicado", um("SELECT count(*) FROM ctl.script_sql WHERE nome = '12_reviews.sql'"), 1)
            ref = um("SELECT data_referencia FROM ctl.watermark WHERE fonte = :f", f=FONTE)
            verificar("2. semanas no facto e semanas que não começam à segunda-feira",
                      tuple(todos("""SELECT count(DISTINCT d.data), count(*) FILTER (WHERE extract(isodow FROM d.data) <> 1)
                                     FROM dw.fact_opiniao_atributo f JOIN dw.dim_data d USING (data_key)""")[0]), (SEMANAS, 0))
            verificar("2. nenhuma semana posterior à data de referência",
                      um("""SELECT count(*) FROM dw.fact_opiniao_atributo f JOIN dw.dim_data d USING (data_key)
                            WHERE d.data + 7 > :r""", r=ref), 0)
            verificar("2. raw = reviews do MongoDB (review_id distintos)",
                      um("SELECT count(DISTINCT review_id) FROM raw.reviews_amazon"), carga["unicas"])
            verificar("2. produtos no raw = produtos com reviews (com e sem metadados)",
                      um("SELECT count(DISTINCT parent_asin) FROM raw.produtos_amazon"),
                      carga["produtos_na_janela"] + carga["produtos_sem_metadados"])

            # ---- 3. qualidade
            verificar("3. Q11 = reviews repetidas no MongoDB", um("SELECT count(*) FROM ctl.quarentena WHERE regra = 'Q11'"),
                      db.reviews.count_documents({"_ocorrencias": {"$gt": 1}}))
            verificar("3. produtos sem metadados, Q12 e Q13 (0 casos medidos a 2026-11-09)",
                      (carga["produtos_sem_metadados"], *(um(f"SELECT count(*) FROM ctl.quarentena WHERE regra = '{r}'")
                                                           for r in ("Q12", "Q13"))), (0, 0, 0))

            # ---- 4. reconciliação independente com os ficheiros, em 3 semanas sorteadas
            atributos = todos("""SELECT termo_pesquisa, tipo FROM dw.dim_atributo WHERE termo_pesquisa IS NOT NULL
                                 AND NOT termo_ambiguo AND atributo_key > 0""")
            termos = [t for t, _ in atributos]
            semanas_dw = [d for (d,) in todos("""SELECT DISTINCT d.data FROM dw.fact_opiniao_atributo f
                                                 JOIN dw.dim_data d USING (data_key) ORDER BY 1""")]
            sorteadas = sorted(random.Random(SEMENTE).sample(semanas_dw, 3))
            print(f"A reler os ficheiros originais para as semanas {', '.join(map(str, sorteadas))} ...")
            esperado = recontar_dos_ficheiros(cr.dados_dir, sorteadas, termos)
            facto = {(t, d): (n, v) for t, d, n, v in todos("""
                SELECT a.termo_pesquisa, d.data, f.n_reviews, f.n_reviews_vestuario_semana
                FROM dw.fact_opiniao_atributo f JOIN dw.dim_atributo a USING (atributo_key)
                JOIN dw.dim_data d USING (data_key) WHERE d.data = ANY(:s)""", s=sorteadas)}
            diferentes = sorted(set(esperado) ^ set(facto) | {k for k in esperado if facto.get(k) != esperado[k]})
            verificar(f"4. facto = recontagem a partir dos ficheiros ({len(esperado)} termo x semana)",
                      diferentes[:5], [])

            # ---- 5. séries com volume suficiente (informativo: comparação com o estudo de viabilidade)
            robustas = dict(todos(f"""
                SELECT a.tipo, count(*) FROM (SELECT atributo_key FROM dw.fact_opiniao_atributo WHERE n_reviews >= 30
                                              GROUP BY 1 HAVING count(*) > {SEMANAS} / 2.0) x
                JOIN dw.dim_atributo a USING (atributo_key) GROUP BY 1"""))
            print(f"Séries atributo x semana com >= 30 reviews em mais de metade das semanas: {robustas} "
                  f"(estudo de viabilidade: {VIABILIDADE})")
            if args.amostra:
                tipos: dict[str, set[str]] = defaultdict(set)
                for t, tipo in atributos:
                    tipos[t.strip().lower()].add(tipo)
                n = escrever_amostra(db, {t: "/".join(sorted(v)) for t, v in tipos.items()}, args.amostra)
                print(f"Amostra de {n} correspondências escrita em {AMOSTRA.relative_to(RAIZ_PROJETO)}")
    finally:
        dw.dispose()
    return relatorio()


def relatorio() -> int:
    largura = max(len(n) for _, n, _ in resultados)
    for ok, nome, detalhe in resultados:
        print(f"  {'OK   ' if ok else 'FALHA'}  {nome:<{largura}}  {detalhe}")
    falhas = sum(not ok for ok, _, _ in resultados)
    print(f"\n{len(resultados) - falhas}/{len(resultados)} verificações OK" + (f", {falhas} FALHAS" if falhas else ""))
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
