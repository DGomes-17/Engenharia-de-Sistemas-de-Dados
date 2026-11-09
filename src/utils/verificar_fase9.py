"""Verificação SÓ DE LEITURA da Fase 9 (reviews da Amazon em MongoDB, ADR-0019).

Lê o DW numa transação READ ONLY e o MongoDB com o utilizador só de leitura; não altera nada. Reconcilia o facto
com os ficheiros originais, lidos de forma independente do MongoDB e do ETL, em 3 semanas sorteadas (semente fixa).

Uso (a partir da raiz do projeto, com o ambiente virtual ativo):
    python -m src.utils.verificar_fase9                 # verificações (≈ 2 min: relê os ficheiros originais)
    python -m src.utils.verificar_fase9 --amostra 100   # + amostra de correspondências para validação manual

Termina com código 0 se todas as verificações passarem e 1 caso contrário.
"""
from __future__ import annotations

import argparse
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta

from sqlalchemy import text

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
AMOSTRA = RAIZ_PROJETO / "docs" / "fase9_amostra_correspondencias.md"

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


def escrever_amostra(db, termos: list[str], n: int) -> int:
    padrao = padrao_termos(termos)
    candidatos = []
    for p in db.produtos.find({}, {"title": 1, "categories": 1, "features": 1, "details": 1}).sort("_id", 1):
        if not e_vestuario(p.get("title")):
            continue
        partes = {"título": texto_produto(p.get("title"), None, None, None),
                  "categorias": texto_produto(None, p.get("categories"), None, None),
                  "características": texto_produto(None, None, p.get("features"), None),
                  "detalhes": texto_produto(None, None, None, p.get("details"))}
        por_parte = {onde: set(padrao.findall(txt)) for onde, txt in partes.items()}
        texto = texto_produto(p.get("title"), p.get("categories"), p.get("features"), p.get("details"))
        for termo in sorted(set(padrao.findall(texto))):
            onde = ", ".join(o for o, achados in por_parte.items() if termo in achados) or "fronteira entre campos"
            candidatos.append((p["_id"], (p.get("title") or "")[:90].replace("|", "/"), termo, onde))
    amostra = random.Random(SEMENTE).sample(candidatos, min(n, len(candidatos)))
    linhas = ["# Fase 9 — amostra de correspondências produto × atributo para validação manual", "",
              f"Gerada por `python -m src.utils.verificar_fase9 --amostra {n}` (semente {SEMENTE}), entre "
              f"{len(candidatos):,} correspondências de produtos de vestuário. Marcar a última coluna com «s» se o "
              "termo descreve mesmo o produto (atributo certo) e «n» caso contrário; a precisão estimada é a "
              "proporção de «s».", "",
              "| # | parent_asin | título | termo | onde | correto? |", "|---|---|---|---|---|---|"]
    linhas += [f"| {i} | {pa} | {titulo} | {termo} | {onde} |  |" for i, (pa, titulo, termo, onde) in
               enumerate(sorted(amostra, key=lambda x: (x[2], x[0])), 1)]
    AMOSTRA.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return len(amostra)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verificação só de leitura da Fase 9 (reviews em MongoDB).")
    parser.add_argument("--amostra", type=int, default=0, help="escreve N correspondências para validação manual")
    args = parser.parse_args(argv)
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
            termos = [t for (t,) in todos("""SELECT termo_pesquisa FROM dw.dim_atributo WHERE termo_pesquisa IS NOT NULL
                                             AND NOT termo_ambiguo AND atributo_key > 0""")]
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
                n = escrever_amostra(db, termos, args.amostra)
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
