"""P-23 (C14): contagens, leituras e impressão digital do DW, SÓ DE LEITURA, para a reprodução por um membro do grupo.

Pré-registo: docs/ideias.md, «P-23 — Reprodução noutra máquina, por um membro do grupo, seguindo só o README (C14)».
Lê a origem e o DW indicados no .env (src.config.carregar_config; ligações por src.utils.bd.criar_engine) e imprime
e grava em JSON (contar_<AAAAMMDD>.json, nesta pasta; data UTC):
  a) as 32 contagens do critério (origem, dw e ml);
  b) as 7 leituras de ml.robustez_leitura;
  c) as WAPE médias do M0 e do M2 em 2019 e o IC 95 % de M2 − M0 (ml.robustez_deteccao, período 2019, métrica wape),
     com a média por corte de ml.avaliacao_deteccao (variante oficial) como verificação cruzada;
  d) a impressão digital das tabelas de negócio (esquemas origem, dw e ml e as 5 tabelas raw de incrementos):
     contagem e soma de hashtext(row(colunas de negócio)::text), sem as colunas técnicas da P-22 (E23), como em
     docs/auditoria/e2e-2026-12-15/comparar.py; em dw.fact_previsao, ml.comparacao_atributo e ml.comparacao_reviews,
     também por modelo. É descritiva: «igual» ou «difere» face à execução de 15/12/2026 contra o DW principal
     (contar_20261215.json, nesta pasta), se esse ficheiro existir;
  e) a aplicação automática dos critérios 2 (contagens) e 4 (grandezas de referência), com «cumpre» ou «não cumpre»
     por item. Os critérios 1 (verificadores) e 3 (pytest -m unitario) correm-se à parte (registo.md, secção C).

Sessões só de leitura: default_transaction_read_only = on, uma transação REPEATABLE READ READ ONLY por base, com
extra_float_digits = 1, TimeZone = 'UTC' e DateStyle = 'ISO, YMD' (as definições da P-22, para que cada valor tenha o
mesmo texto em qualquer máquina). Não escreve em nenhuma base. Só grava o JSON nesta pasta, sem substituir um
ficheiro que já exista. O JSON não tem valores de cliente_id nem de user_id: só contagens, somas de hashtext, códigos
de modelo e as leituras. Também não tem caminhos absolutos, nomes de utilizador nem o nome da máquina.

Uso (a partir da raiz do repositório, com o .venv ativo e as bases a correr):
    python docs/auditoria/reproducao-membro-2026-12-16/contar.py
Código de saída: 0 = os critérios 2 e 4 cumprem-se; 1 = algum item não se cumpre; 2 = erro de configuração ou de
ligação.
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parents[2]
sys.path.insert(0, str(RAIZ))

from sqlalchemy import text  # noqa: E402

from src.config import ConfigError, base_leitura_origem, carregar_config  # noqa: E402
from src.utils.bd import criar_engine  # noqa: E402

PASTA_REL = PASTA.relative_to(RAIZ).as_posix()
REFERENCIA = PASTA / "contar_20261215.json"   # execução de 15/12/2026 contra o DW principal (visuelle_dw)
OPCOES_SESSAO = ("-c default_transaction_read_only=on -c extra_float_digits=1 "
                 "-c TimeZone=UTC -c DateStyle=ISO,YMD")

# ---------------------------------------------------------------- critério 2: as 32 contagens (Anexo A, 11/12/2026)
CONTAGENS = {
    "origem": {"cliente": 665_285, "compra_cliente": 3_184_162, "desconto_semanal": 1_282_200, "importacao": 4,
               "lancamento_produto_loja": 106_850, "loja": 129, "produto": 5_577, "reposicao": 949_766,
               "venda_semanal_relatorio": 1_282_200},
    "dw": {"dim_atributo": 98, "dim_data": 2_922, "dim_loja": 129, "dim_modelo": 26, "dim_produto": 5_579,
           "fact_compra": 3_150_684, "fact_interesse_pesquisa": 21_120, "fact_opiniao_atributo": 6_433,
           "fact_previsao": 56_881, "fact_relatorio_vendas": 1_280_416, "fact_reposicao": 939_678,
           "fact_tendencia_atributo": 13_685},
    "ml": {"antecedencia_deteccao": 5, "avaliacao_deteccao": 76, "comparacao_atributo": 126,
           "comparacao_reviews": 108, "curva_espera_deteccao": 70, "painel_par_semana": 4_521_954,
           "persistencia_alertas": 8, "robustez_deteccao": 28, "robustez_leitura": 7,
           "sensibilidade_par_ativo": 9, "variaveis_produto_d14": 5_577},
}

# ---------------------------------------------------------------- critério 4: grandezas de referência
LEITURAS = [("H1", "2018", "confirmada"), ("H2", "2018", "refutada"),
            ("P-04", "2019", "sem ganho consistente"), ("P-04", "2019", "sem ganho consistente"),
            ("P-05", "2019", "mantém-se"),
            ("P-06 log-linear", "2018", "bate"), ("P-06 log-linear", "2019", "bate")]
M0, M2 = "P_M0", "P_M2_TALOES"
WAPE_M2, WAPE_M0, IC_M2_M0 = "0.426", "0.490", ("-0.097", "-0.041")   # arredondados à 3.ª casa decimal

# ---------------------------------------------------------------- impressão digital (critério da P-22, E23)
RAW_INCREMENTOS = ("compra_cliente", "desconto_semanal", "gtrends_interesse", "reposicao", "venda_semanal_relatorio")
TECNICAS_TODAS = {"execucao_id"}
TECNICAS = {
    "ctl.quarentena": {"ultima_execucao_id", "quarentena_id", "criado_em", "ultima_detecao_em"},
    "dw.dim_loja": {"atualizado_em"},
    "dw.dim_produto": {"atualizado_em"},
    "ctl.watermark": {"atualizado_em"},
    "ctl.ficheiro_externo": {"recebido_em", "copia_landing"},
    "ctl.script_sql": {"aplicado_em", "modo"},
    "origem.importacao": {"importado_em"},
}
# Tabelas com impressão digital também por modelo: tabela -> (FROM com o alias f, expressão do modelo)
POR_MODELO = {
    "dw.fact_previsao": ('dw.fact_previsao f join dw.dim_modelo m on m.modelo_key = f.modelo_key',
                         "m.codigo || ' (' || m.nivel || ')'"),
    "ml.comparacao_atributo": ("ml.comparacao_atributo f", "f.modelo_codigo"),
    "ml.comparacao_reviews": ("ml.comparacao_reviews f", "f.modelo_codigo"),
}


# ====================================================================== ligações (só de leitura)
def abrir(base):
    """Engine e ligação numa transação REPEATABLE READ READ ONLY; confirma a base e o modo só de leitura."""
    engine = criar_engine(base, connect_args={"options": OPCOES_SESSAO, "gssencmode": "disable",
                                              "connect_timeout": 10})
    con = engine.connect().execution_options(isolation_level="REPEATABLE READ", postgresql_readonly=True)
    bd, so_leitura, versao = con.execute(text(
        "select current_database(), current_setting('transaction_read_only'), current_setting('server_version')"
    )).one()
    if bd != base.nome or so_leitura != "on":
        con.close()
        engine.dispose()
        raise RuntimeError(f"ligação inesperada: base {bd}, transaction_read_only = {so_leitura}")
    return engine, con, {"base": bd, "postgresql": versao}


def fechar(engine, con) -> None:
    con.rollback()
    con.close()
    engine.dispose()


def existe(con, nome: str) -> bool:
    return con.execute(text("select to_regclass(:n) is not null"), {"n": nome}).scalar()


def tabelas(con, esquemas: tuple[str, ...]) -> list[str]:
    linhas = con.execute(text(
        "select table_schema || '.' || table_name from information_schema.tables "
        "where table_type = 'BASE TABLE' and table_schema = any(:e) order by 1"), {"e": list(esquemas)})
    return [r[0] for r in linhas]


def colunas(con, nome: str) -> list[str]:
    s, t = nome.split(".")
    return list(con.execute(text(
        "select column_name from information_schema.columns where table_schema = :s and table_name = :t "
        "order by ordinal_position"), {"s": s, "t": t}).scalars())


def contar(con, nome: str) -> int | None:
    if not existe(con, nome):
        return None
    s, t = nome.split(".")
    return con.execute(text(f'select count(*) from "{s}"."{t}"')).scalar()


# ====================================================================== a) e b) e c)
def contagens(con, esquema: str) -> dict[str, dict]:
    res = {}
    for tabela, esperado in CONTAGENS[esquema].items():
        obtido = contar(con, f"{esquema}.{tabela}")
        res[f"{esquema}.{tabela}"] = {"esperado": esperado, "obtido": obtido,
                                      "resultado": "cumpre" if obtido == esperado else "não cumpre"}
    return res


def leituras(con) -> tuple[list[dict], list[dict]]:
    """Devolve as linhas de ml.robustez_leitura e os itens do critério (um por leitura esperada, mais as a mais)."""
    if not existe(con, "ml.robustez_leitura"):
        return [], [{"item": f"{h} {p}", "esperado": r, "obtido": None, "resultado": "não cumpre"}
                    for h, p, r in LEITURAS]
    linhas = [dict(r._mapping) for r in con.execute(text(
        "select hipotese, periodo, regra, resultado, detalhe from ml.robustez_leitura order by 1, 2, 3"))]
    obtidas, esperadas = defaultdict(list), defaultdict(list)
    for r in linhas:
        obtidas[(r["hipotese"], r["periodo"])].append(r["resultado"])
    for h, p, r in LEITURAS:
        esperadas[(h, p)].append(r)
    itens = []
    for chave, lista in esperadas.items():
        for i, esperado in enumerate(lista):
            obtido = obtidas[chave][i] if i < len(obtidas[chave]) else None
            rotulo = f"{chave[0]} {chave[1]}" + (f" (linha {i + 1} de {len(lista)})" if len(lista) > 1 else "")
            itens.append({"item": rotulo, "esperado": esperado, "obtido": obtido,
                          "resultado": "cumpre" if obtido == esperado else "não cumpre"})
    for chave, lista in obtidas.items():
        for obtido in lista[len(esperadas.get(chave, [])):]:
            itens.append({"item": f"{chave[0]} {chave[1]} (linha a mais)", "esperado": None, "obtido": obtido,
                          "resultado": "não cumpre"})
    return linhas, itens


def wape(con) -> tuple[dict, list[dict]]:
    """WAPE médias de 2019 (M2 e M0) e IC 95 % de M2 − M0, de ml.robustez_deteccao; média de avaliacao_deteccao ao lado."""
    r = None
    if existe(con, "ml.robustez_deteccao"):
        r = con.execute(text(
            "select media_a, media_b, diferenca, ic95_inf, ic95_sup, n_cortes, n_teste, cortes_a_melhor, replicas, "
            "semente from ml.robustez_deteccao where periodo = '2019' and modelo_a = :m2 and modelo_b = :m0 "
            "and metrica = 'wape'"), {"m2": M2, "m0": M0}).mappings().first()
    cruzada = {}
    if existe(con, "ml.avaliacao_deteccao"):
        for modelo, n, media, n_teste in con.execute(text(
                "select modelo_codigo, count(*), avg(wape), sum(n_teste) from ml.avaliacao_deteccao "
                "where variante = 'oficial' and extract(year from data_corte) = 2019 and modelo_codigo in (:m0, :m2) "
                "group by 1 order by 1"), {"m0": M0, "m2": M2}):
            cruzada[modelo] = {"cortes": n, "wape_media": media, "n_teste": int(n_teste)}
    valores = dict(r) if r else None
    if valores:
        for modelo, coluna in ((M2, "media_a"), (M0, "media_b")):
            if modelo in cruzada:
                cruzada[modelo]["coincide_com_robustez_deteccao"] = abs(cruzada[modelo]["wape_media"]
                                                                         - valores[coluna]) < 1e-12

    def a3(x):
        return None if x is None else f"{x:.3f}"

    obtido_m2 = a3(valores["media_a"]) if valores else None
    obtido_m0 = a3(valores["media_b"]) if valores else None
    obtido_ic = (a3(valores["ic95_inf"]), a3(valores["ic95_sup"])) if valores else None
    itens = [
        {"item": "WAPE média do M2 (P_M2_TALOES) em 2019", "esperado": WAPE_M2, "obtido": obtido_m2,
         "resultado": "cumpre" if obtido_m2 == WAPE_M2 else "não cumpre"},
        {"item": "WAPE média do M0 (P_M0) em 2019", "esperado": WAPE_M0, "obtido": obtido_m0,
         "resultado": "cumpre" if obtido_m0 == WAPE_M0 else "não cumpre"},
        {"item": "IC 95% de M2 - M0 (WAPE, 2019)", "esperado": list(IC_M2_M0),
         "obtido": list(obtido_ic) if obtido_ic else None,
         "resultado": "cumpre" if obtido_ic == IC_M2_M0 else "não cumpre"},
    ]
    return {"fonte": "ml.robustez_deteccao (periodo 2019, modelo_a P_M2_TALOES, modelo_b P_M0, metrica wape)",
            "valores": valores, "verificacao_cruzada_avaliacao_deteccao": cruzada}, itens


# ====================================================================== d) impressão digital
def soma_hashtext(con, origem_sql: str, cols: list[str], grupo: str | None = None):
    expr = "row(" + ", ".join(f'f."{c}"' for c in cols) + ")::text"
    if grupo is None:
        n, h = con.execute(text(f"select count(*), coalesce(sum(hashtext({expr})::bigint), 0) "
                                f"from {origem_sql}")).one()
        return [n, int(h)]
    return {g: [n, int(h)] for g, n, h in sorted(con.execute(text(
        f"select {grupo}, count(*), coalesce(sum(hashtext({expr})::bigint), 0) from {origem_sql} group by 1")))}


def impressao(con, nomes: list[str]) -> dict[str, dict]:
    res = {}
    for nome in nomes:
        if not existe(con, nome):
            res[nome] = {"em_falta": True}
            continue
        s, t = nome.split(".")
        todas = colunas(con, nome)
        excl = TECNICAS_TODAS | TECNICAS.get(nome, set())
        neg = [c for c in todas if c not in excl]
        n, h = soma_hashtext(con, f'"{s}"."{t}" f', neg)
        r = {"linhas": n, "soma_hashtext": h, "colunas": neg, "colunas_excluidas": [c for c in todas if c in excl]}
        if nome in POR_MODELO:
            origem_sql, grupo = POR_MODELO[nome]
            r["por_modelo"] = {g: {"linhas": v[0], "soma_hashtext": v[1]}
                               for g, v in soma_hashtext(con, origem_sql, neg, grupo).items()}
        res[nome] = r
    return res


def comparar_com_referencia(atual: dict[str, dict], saida: Path) -> dict:
    """Por tabela (e por modelo): «igual» ou «difere» face à execução de referência contra o DW principal."""
    if not REFERENCIA.exists() or REFERENCIA.resolve() == saida.resolve():
        return {"referencia": None, "nota": "sem referência: a comparação fica por fazer"}
    ref = json.loads(REFERENCIA.read_text(encoding="utf-8")).get("impressao_digital", {})

    def comparar(a, b):
        if b is None:
            return "sem referência"
        if a.get("em_falta"):
            return "difere (tabela em falta)"
        if b.get("colunas") is not None and a.get("colunas") != b.get("colunas"):
            return "difere (colunas)"
        return "igual" if (a["linhas"], a["soma_hashtext"]) == (b["linhas"], b["soma_hashtext"]) else "difere"

    tabelas_res, modelos_res = {}, {}
    for nome, a in sorted(atual.items()):
        tabelas_res[nome] = comparar(a, ref.get(nome))
        if "por_modelo" in a:
            ref_mod = (ref.get(nome) or {}).get("por_modelo", {})
            chaves = sorted(set(a["por_modelo"]) | set(ref_mod))
            modelos_res[nome] = {k: ("difere (modelo em falta)" if k not in a["por_modelo"] else
                                     comparar(a["por_modelo"][k], ref_mod.get(k))) for k in chaves}
    so_ref = sorted(set(ref) - set(atual))
    return {"referencia": REFERENCIA.name, "tabelas": tabelas_res, "por_modelo": modelos_res,
            "so_na_referencia": so_ref,
            "resumo": {"iguais": sum(v == "igual" for v in tabelas_res.values()),
                       "diferentes": [k for k, v in tabelas_res.items() if v.startswith("difere")]
                       + [f"{k} (só na referência)" for k in so_ref],
                       "sem_referencia": [k for k, v in tabelas_res.items() if v == "sem referência"]}}


# ====================================================================== ambiente (sem dados pessoais)
def git(*args: str) -> str | None:
    try:
        r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.rstrip() if r.returncode == 0 else None


def ambiente() -> dict:
    estado = git("status", "--porcelain", "--untracked-files=no")
    alterados = None
    if estado is not None:
        alterados = sorted(linha[3:] for linha in estado.splitlines() if not linha[3:].startswith(PASTA_REL))
    return {"commit": git("rev-parse", "HEAD"), "ramo": git("rev-parse", "--abbrev-ref", "HEAD"),
            "ficheiros_versionados_alterados_fora_desta_pasta": alterados,
            "python": platform.python_version(), "sistema": platform.platform()}


def ficheiro_saida(inicio: datetime) -> Path:
    caminho = PASTA / f"contar_{inicio:%Y%m%d}.json"
    return caminho if not caminho.exists() else PASTA / f"contar_{inicio:%Y%m%d_%H%M%S}.json"


def resumo_itens(itens) -> dict:
    cumpridos = sum(i["resultado"] == "cumpre" for i in itens)
    return {"resultado": "cumpre" if cumpridos == len(itens) else "não cumpre", "cumpridos": cumpridos,
            "total": len(itens), "itens": itens}


# ====================================================================== principal
def main() -> int:
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    sys.stdout.reconfigure(errors="replace")
    inicio = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    try:
        cfg = carregar_config()
    except ConfigError as erro:
        print(f"ERRO de configuração: {erro}")
        return 2
    saida = {"registo": "P-23 (C14), docs/ideias.md", "inicio_utc": inicio.isoformat(timespec="seconds"),
             "ambiente": ambiente(), "bases": {}}
    print(f"P-23 (C14) | contar.py | início {saida['inicio_utc']} | commit {saida['ambiente']['commit']}")

    try:
        eng_o, con_o, info_o = abrir(base_leitura_origem(cfg))
        eng_d, con_d, info_d = abrir(cfg.dw)
    except Exception as erro:  # ligação recusada, base inexistente, palavra-passe errada
        print(f"ERRO de ligação: {type(erro).__name__}: {str(erro).splitlines()[0] if str(erro) else ''}")
        return 2
    saida["bases"] = {"origem": info_o, "dw": info_d}
    print(f"origem: {info_o['base']} (PostgreSQL {info_o['postgresql']}) | dw: {info_d['base']} "
          f"(PostgreSQL {info_d['postgresql']}) | sessões só de leitura")

    try:
        # a) contagens
        cont = {**contagens(con_o, "origem"), **contagens(con_d, "dw"), **contagens(con_d, "ml")}
        saida["contagens"] = cont
        print("\na) As 32 contagens do critério (esperado = Anexo A, 11/12/2026)")
        for nome, r in cont.items():
            print(f"   {nome:34s} {r['obtido']!s:>10} (esperado {r['esperado']:>9})  {r['resultado']}")

        # b) leituras
        linhas, itens_leituras = leituras(con_d)
        saida["leituras_robustez"] = linhas
        print(f"\nb) As 7 leituras de ml.robustez_leitura ({len(linhas)} linhas)")
        for i in itens_leituras:
            print(f"   {i['item']:34s} {i['obtido']!s:24s} (esperado {i['esperado']!s})  {i['resultado']}")

        # c) WAPE e IC
        w, itens_wape = wape(con_d)
        saida["wape_2019"] = w
        print(f"\nc) WAPE médias de 2019 e IC 95% de M2 - M0 ({w['fonte']})")
        for i in itens_wape:
            print(f"   {i['item']:40s} {i['obtido']!s:22s} (esperado {i['esperado']!s})  {i['resultado']}")
        for modelo, v in w["verificacao_cruzada_avaliacao_deteccao"].items():
            print(f"   verificação cruzada: ml.avaliacao_deteccao (oficial, 2019), {modelo}: média de {v['cortes']} "
                  f"cortes = {v['wape_media']:.6f}; coincide: {v.get('coincide_com_robustez_deteccao')}")

        # d) impressão digital
        t1 = time.perf_counter()
        nomes_o = tabelas(con_o, ("origem",))
        nomes_d = tabelas(con_d, ("dw", "ml")) + [f"raw.{t}" for t in RAW_INCREMENTOS]
        imp = {**impressao(con_o, nomes_o), **impressao(con_d, nomes_d)}
        saida["impressao_digital"] = imp
    finally:
        fechar(eng_o, con_o)
        fechar(eng_d, con_d)

    caminho = ficheiro_saida(inicio)
    comp = comparar_com_referencia(imp, caminho)
    saida["impressao_digital_comparacao"] = comp
    print(f"\nd) Impressão digital das tabelas de negócio: {len(imp)} tabelas ({time.perf_counter() - t1:.0f} s); "
          f"descritiva, face a {comp['referencia'] or '(sem referência)'}")
    for nome, r in imp.items():
        estado = comp.get("tabelas", {}).get(nome, "")
        if r.get("em_falta"):
            print(f"   {nome:34s} EM FALTA  {estado}")
            continue
        print(f"   {nome:34s} {r['linhas']:>10} {r['soma_hashtext']:>22}  {estado}")
        for modelo, v in r.get("por_modelo", {}).items():
            estado_m = comp.get("por_modelo", {}).get(nome, {}).get(modelo, "")
            print(f"      {modelo:31s} {v['linhas']:>10} {v['soma_hashtext']:>22}  {estado_m}")
    if comp.get("referencia"):
        print(f"   resumo: {comp['resumo']['iguais']} iguais; diferentes: {comp['resumo']['diferentes'] or 'nenhuma'}"
              f"; sem referência: {comp['resumo']['sem_referencia'] or 'nenhuma'}")

    # e) critérios
    c2 = resumo_itens([{"item": k, **v} for k, v in cont.items()])
    c4 = resumo_itens(itens_leituras + itens_wape)
    saida["criterios"] = {
        "1_verificadores": {"resultado": "à parte",
                            "nota": "verificar_fase4 30/30, verificar_fase5 18/18, verificar_fase6 13/13 e "
                                    "verificar_fase9 14/14 (registo.md, secção C)"},
        "2_contagens": c2,
        "3_testes_unitarios": {"resultado": "à parte", "nota": "pytest -m unitario sem falhas (registo.md, secção C)"},
        "4_grandezas_de_referencia": c4,
    }
    saida["fim_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    saida["duracao_s"] = round(time.perf_counter() - t0, 1)
    caminho.write_text(json.dumps(saida, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8",
                       newline="\n")

    print("\ne) Critérios que dependem só da base")
    print("   1. Verificadores: à parte (registo.md, secção C)")
    print(f"   2. Contagens: {c2['resultado']} ({c2['cumpridos']} de {c2['total']})")
    print("   3. Testes unitários: à parte (registo.md, secção C)")
    print(f"   4. Grandezas de referência: {c4['resultado']} ({c4['cumpridos']} de {c4['total']}: 7 leituras, "
          f"2 WAPE e o IC)")
    print(f"\nGravado: {caminho.relative_to(RAIZ).as_posix()} ({saida['duracao_s']:.0f} s no total)")
    return 0 if c2["resultado"] == c4["resultado"] == "cumpre" else 1


if __name__ == "__main__":
    sys.exit(main())
