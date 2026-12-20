"""Verificação SÓ DE LEITURA da Fase 7 (Metabase e dashboards).

1. DW (transação READ ONLY com o utilizador do DW): scripts 11 e 18 aplicados, vistas, papel só de leitura e privilégios.
2. Consultas dos dashboards executadas com o utilizador do Metabase (`metabase_leitura`) e os filtros por omissão.
3. Metabase (se estiver a correr): ligação ao DW, os 7 dashboards e execução de todos os cartões no próprio Metabase;
   cada perfil (D-12) vê só os seus dashboards.

Uso (a partir da raiz do projeto, com o ambiente virtual ativo):
    python -m src.utils.verificar_fase7

Termina com código 0 se todas as verificações passarem e 1 caso contrário.
"""
from __future__ import annotations

import sys

from sqlalchemy import text

from src.config import carregar_config
from src.metabase import OBJETOS_LEITURA, config_metabase
from src.metabase.consultas import executar, ler_consultas
from src.metabase.dashboards import BASE_METABASE, DASHBOARDS, FILTROS
from src.utils.bd import criar_engine

resultados: list[tuple[bool, str, str]] = []


def verificar(nome: str, obtido, esperado) -> None:
    ok = obtido == esperado
    resultados.append((ok, nome, f"{obtido}" if ok else f"obtido {obtido!r}, esperado {esperado!r}"))


def main() -> int:
    cfg = carregar_config()
    mb = config_metabase(cfg)
    dw, leitura = criar_engine(cfg.dw), criar_engine(mb.leitura)
    try:
        with dw.connect() as c:
            c.execute(text("SET TRANSACTION READ ONLY"))
            um = lambda sql, **p: c.execute(text(sql), p).scalar_one()
            print(f"Base: {um('SELECT current_database()')} em {cfg.dw.host}:{cfg.dw.porta}\n")
            aplicados = {r[0] for r in c.execute(text("SELECT nome FROM ctl.script_sql"))}
            verificar("1. scripts 11 e 18 aplicados (ADR-0025)",
                      {"11_vistas_bi.sql", "18_operacao_monitorizacao_e_lojas.sql"} <= aplicados, True)
            verificar("1. vistas do esquema dw (Fases 6 e 7, D-12 e ADR-0025; a da Fase 9 não conta)", um(
                "SELECT count(*) FROM pg_views WHERE schemaname = 'dw' AND viewname <> 'vw_opiniao_atributo'"), 10)
            verificar("1. papel só de leitura (sem super, createdb, createrole; leitura por omissão)", um("""
                SELECT NOT rolsuper AND NOT rolcreatedb AND NOT rolcreaterole AND rolcanlogin
                       AND 'default_transaction_read_only=on' = ANY(rolconfig) FROM pg_roles WHERE rolname = :r""",
                r=mb.leitura.utilizador), True)
            permitidos = {r[0] for r in c.execute(text("""
                SELECT n.nspname || '.' || k.relname FROM pg_class k JOIN pg_namespace n ON n.oid = k.relnamespace
                WHERE n.nspname IN ('dw', 'raw', 'stg', 'ml', 'ctl', 'public') AND k.relkind IN ('r', 'v', 'm', 'p')
                  AND has_table_privilege(:r, k.oid, 'SELECT')"""), {"r": mb.leitura.utilizador})}
            verificar(f"1. SELECT só nos {len(OBJETOS_LEITURA)} objetos analíticos do esquema dw",
                      permitidos == {f"dw.{o}" for o in OBJETOS_LEITURA}, True)
            verificar("1. privilégios de escrita do papel só de leitura", um("""
                SELECT count(*) FROM pg_class k JOIN pg_namespace n ON n.oid = k.relnamespace
                WHERE n.nspname IN ('dw', 'raw', 'stg', 'ml', 'ctl') AND k.relkind IN ('r', 'p')
                  AND (has_table_privilege(:r, k.oid, 'INSERT') OR has_table_privilege(:r, k.oid, 'UPDATE')
                       OR has_table_privilege(:r, k.oid, 'DELETE'))""", r=mb.leitura.utilizador), 0)
            verificar("1. base de metadados do Metabase existe", um("SELECT count(*) FROM pg_database WHERE datname = :b", b=mb.app_db), 1)

        consultas = ler_consultas()
        vazias = []
        with leitura.connect() as c:
            for d in DASHBOARDS:                     # cada cartão com os filtros por omissão do SEU dashboard
                valores = {FILTROS[k].get("variavel", k): FILTROS[k].get("omissao") for k in d["filtros"]}
                for cartao in (x for x in d["cartoes"] if "chave" in x):
                    q = consultas[cartao["chave"]]
                    if not executar(c, q, {**{v: None for v in q.variaveis}, **valores})[1]:
                        vazias.append(q.chave)
        verificar(f"2. consultas dos dashboards com dados (utilizador {mb.leitura.utilizador})", (len(consultas), vazias), (49, []))
    finally:
        dw.dispose()
        leitura.dispose()

    from src.metabase.provisionar import Api, ErroMetabase, autenticar, verificar as verificar_cartoes
    api = Api(mb.url)
    try:
        api.pedido("GET", "/api/health", timeout=5)
        autenticar(api, mb)
    except (OSError, ErroMetabase, ValueError):
        print(f"Metabase não acessível em {mb.url}: verificações 3 não executadas.\n")
        return relatorio()
    bases = api.get("/api/database")
    bases = bases.get("data", bases) if isinstance(bases, dict) else bases
    base = next((b for b in bases if b["name"] == BASE_METABASE), None)
    verificar("3. Metabase ligado ao DW com o utilizador só de leitura",
              base and api.get(f"/api/database/{base['id']}")["details"].get("user"), mb.leitura.utilizador)
    cartoes = verificar_cartoes(api)
    verificar("3. dashboards no Metabase", sorted({r[0] for r in cartoes}), sorted(d["nome"] for d in DASHBOARDS))
    verificar("3. cartões executados no Metabase com dados", (len(cartoes), [r[1] for r in cartoes if r[3] != "completed" or not r[2]]),
              (49, []))
    from src.metabase.dashboards import PERFIS
    nomes = {d["requisito"]: d["nome"] for d in DASHBOARDS}
    erradas = []
    for p in PERFIS:                              # D-12: cada utilizador de demonstração vê só os seus dashboards
        sessao = Api(mb.url)
        try:
            sessao.sessao = sessao.post("/api/session", {"username": p["email"], "password": mb.demo_password})["id"]
            r = sessao.get("/api/search?models=dashboard")
            vistos = {i["name"] for i in (r.get("data", r) if isinstance(r, dict) else r)}
        except ErroMetabase:
            vistos = None
        if vistos != {nomes[k] for k in p["requisitos"]}:
            erradas.append(p["nome"])
    verificar(f"3. perfis: cada um dos {len(PERFIS)} utilizadores de demonstração vê só os seus dashboards", erradas, [])
    props = api.get("/api/session/properties")
    verificar("3. partilha pública desativada", props.get("enable-public-sharing"), False)
    admin = next(g["id"] for g in api.get("/api/permissions/group") if g.get("magic_group_type") == "admin")
    verificar("3. grupos sem administração: sem SQL nativo nem descargas", all(
        p.get("create-queries", "no") == "no" and "download" not in p
        for gid, bases in api.get("/api/permissions/graph")["groups"].items() if int(gid) != admin for p in bases.values()), True)
    print(f"Abrir: {mb.url}\n")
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
