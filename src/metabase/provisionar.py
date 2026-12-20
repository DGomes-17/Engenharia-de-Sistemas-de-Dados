"""Fase 7 — cria (ou atualiza) no Metabase a ligação ao DW, as perguntas e os 7 dashboards, pela API REST.

Idempotente: pode correr-se várias vezes; os cartões e dashboards com o mesmo nome na coleção do projeto são
atualizados (não duplicados). Lê o SQL de database/queries/ e a disposição de src/metabase/dashboards.py.
D-12: cada dashboard fica numa coleção própria, com os seus cartões; há um grupo e um utilizador de demonstração
por perfil (dashboards.PERFIS), e cada grupo só lê as coleções dos seus dashboards.

Pré-requisitos: DW atualizado (criar_dw --atualizar), python -m src.bootstrap.configurar_metabase e o serviço
`metabase` do Docker Compose a correr (http://localhost:13000 por omissão; porta METABASE_PORT do .env).

Uso (a partir da raiz do projeto):
    python -m src.metabase.provisionar              # configura e cria/atualiza os dashboards
    python -m src.metabase.provisionar --verificar  # só verifica: executa todos os cartões no Metabase
    python -m src.metabase.provisionar --demo       # Fase 10 (D-02): ligação à base de demonstração e a
                                                    # dashboard dos micro-lotes, numa coleção só do administrador
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
import uuid

from sqlalchemy import text

from src.metabase import ConfigMetabase, config_metabase
from src.metabase.consultas import Consulta, ler_consultas
from src.metabase.dashboards import (BASE_DEMO_METABASE, BASE_METABASE, COLECAO, COLECAO_ANTIGA, COLECAO_DEMO,
                                     DASHBOARD_DEMO, DASHBOARDS, FILTROS, NOME_SITE, PERFIS, PREFIXO_GRUPO, TIPOS)
from src.utils.bd import criar_engine

SUBCOLECAO = "Perguntas dos dashboards (SQL)"
DESCRICAO_COLECAO = "Projeto ESD 2026/27 — ZAZA, com os dados do Visuelle 2.0 (Nuna Lie)"
HOST_DW_NO_DOCKER = "postgres_dw"     # nome do serviço na rede do Docker Compose


class ErroMetabase(RuntimeError):
    pass


class Api:
    def __init__(self, url: str):
        self.url, self.sessao = url.rstrip("/"), None

    def pedido(self, metodo: str, caminho: str, corpo=None, esperar_json=True, timeout=180):
        dados = None if corpo is None else json.dumps(corpo).encode("utf-8")
        req = urllib.request.Request(self.url + caminho, data=dados, method=metodo)
        req.add_header("Content-Type", "application/json")
        if self.sessao:
            req.add_header("X-Metabase-Session", self.sessao)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                bruto = r.read().decode("utf-8")
        except urllib.error.HTTPError as erro:
            raise ErroMetabase(f"{metodo} {caminho} -> HTTP {erro.code}: {erro.read().decode('utf-8', 'replace')[:800]}") from None
        if not esperar_json or not bruto:
            return bruto
        return json.loads(bruto)

    get = lambda self, c: self.pedido("GET", c)
    post = lambda self, c, b=None: self.pedido("POST", c, b if b is not None else {})
    put = lambda self, c, b: self.pedido("PUT", c, b)


# ============================================================================================ ligação
def esperar(api: Api, limite_s: int = 600) -> None:
    inicio = time.time()
    while True:
        try:
            if api.pedido("GET", "/api/health").get("status") == "ok":
                return
        except (OSError, ErroMetabase, ValueError):
            pass
        if time.time() - inicio > limite_s:
            raise ErroMetabase(f"O Metabase não respondeu em {api.url} ao fim de {limite_s} s "
                               "(docker compose ... up -d metabase; o 1.º arranque demora 1–3 min).")
        time.sleep(5)


def autenticar(api: Api, mb: ConfigMetabase) -> str:
    """Faz a configuração inicial (1.ª vez) ou inicia sessão com o administrador do .env."""
    propriedades = api.get("/api/session/properties")
    if not propriedades.get("has-user-setup"):
        r = api.post("/api/setup", {
            "token": propriedades["setup-token"],
            "user": {"first_name": "Administrador", "last_name": "ZAZA", "email": mb.admin_email,
                     "password": mb.admin_password, "site_name": NOME_SITE},
            "prefs": {"site_name": NOME_SITE, "site_locale": "pt_BR", "allow_tracking": False},
        })
        api.sessao = r["id"]
        return "configuração inicial feita (administrador criado)"
    api.sessao = api.post("/api/session", {"username": mb.admin_email, "password": mb.admin_password})["id"]
    return "sessão iniciada"


def base_dados(api: Api, mb: ConfigMetabase, nome: str = BASE_METABASE) -> int:
    """Liga o Metabase ao DW (`mb.dw.nome`) com o utilizador SÓ DE LEITURA e só ao esquema dw."""
    detalhes = {"host": HOST_DW_NO_DOCKER, "port": 5432, "dbname": mb.dw.nome, "user": mb.leitura.utilizador,
                "password": mb.leitura.palavra_passe, "ssl": False, "tunnel-enabled": False, "advanced-options": False,
                "schema-filters-type": "inclusion", "schema-filters-patterns": "dw"}
    bases = api.get("/api/database")
    bases = bases.get("data", bases) if isinstance(bases, dict) else bases
    existente = next((b for b in bases if b["name"] == nome), None)
    if existente:
        api.put(f"/api/database/{existente['id']}", {"details": detalhes, "engine": "postgres", "name": nome})
        return existente["id"]
    return api.post("/api/database", {"engine": "postgres", "name": nome, "details": detalhes,
                                      "is_full_sync": True, "auto_run_queries": True})["id"]


def colecao(api: Api, nome: str, pai: int | None = None) -> int:
    for c in api.get("/api/collection"):
        if c.get("name") == nome and not c.get("archived") and (pai is None or c.get("location", "").rstrip("/").endswith(f"/{pai}")):
            return c["id"]
    corpo = {"name": nome, "description": DESCRICAO_COLECAO}
    if pai is not None:
        corpo["parent_id"] = pai
    return api.post("/api/collection", corpo)["id"]


def _colecao_existente(api: Api, nome: str, pai: int | None = None) -> int | None:
    for c in api.get("/api/collection"):
        if c.get("name") == nome and not c.get("archived") and (pai is None or c.get("location", "").rstrip("/").endswith(f"/{pai}")):
            return c["id"]
    return None


def renomear_colecao_antiga(api: Api, antigo: str = COLECAO_ANTIGA, novo: str = COLECAO) -> str | None:
    """D-04 (ADR-0017): a coleção do projeto passou de «Nuna Lie» a «ZAZA». Muda o nome à coleção que já existe,
    para não duplicar os dashboards. Uma coleção nova ainda vazia (por exemplo, de um provisionamento interrompido)
    é arquivada primeiro; se as duas tiverem conteúdo, para, porque não se sabe qual é a certa."""
    velha = _colecao_existente(api, antigo)
    if velha is None:
        return None
    nova = _colecao_existente(api, novo)
    if nova is not None:
        if _descendentes(api, nova) or any(_itens(api, nova, m) for m in ("card", "dashboard")):
            raise ErroMetabase(f"Existem as coleções «{antigo}» e «{novo}», as duas com conteúdo: resolver à mão.")
        api.put(f"/api/collection/{nova}", {"archived": True})
    api.put(f"/api/collection/{velha}", {"name": novo, "description": DESCRICAO_COLECAO})
    return f"coleção «{antigo}» passou a «{novo}»"


def administrador_zaza(api: Api) -> None:
    """D-04: o apelido do administrador (as instâncias criadas antes da D-04 tinham «Nuna Lie»)."""
    eu = api.get("/api/user/current")
    if eu.get("last_name") != "ZAZA":
        api.put(f"/api/user/{eu['id']}", {"last_name": "ZAZA"})


def _descendentes(api: Api, raiz: int) -> list[int]:
    return [c["id"] for c in api.get("/api/collection") if isinstance(c.get("id"), int) and not c.get("archived")
            and (c.get("location") or "").startswith(f"/{raiz}/")]


def _itens(api: Api, colecao_id: int, modelo: str) -> dict[str, int]:
    r = api.get(f"/api/collection/{colecao_id}/items?models={modelo}")
    itens = r.get("data", r) if isinstance(r, dict) else r
    return {i["name"]: i["id"] for i in itens}


def _itens_em(api: Api, colecoes: list[int], modelo: str) -> dict[str, int]:
    itens: dict[str, int] = {}
    for c in colecoes:
        itens.update(_itens(api, c, modelo))
    return itens


# ============================================================================================ valores dos filtros
CONSULTAS_FILTROS = {
    "atributos": "SELECT tipo || ' · ' || valor FROM dw.dim_atributo WHERE atributo_key > 0 ORDER BY tipo, valor",
    "atributos_previstos": """SELECT DISTINCT a.tipo || ' · ' || a.valor, a.tipo, a.valor FROM dw.fact_previsao f
                              JOIN dw.dim_atributo a USING (atributo_key) WHERE f.produto_key = -2 ORDER BY 2, 3""",
    "atributos_gt": """SELECT tipo || ' · ' || valor FROM dw.dim_atributo WHERE atributo_key > 0
                       AND tem_serie_gt ORDER BY tipo, valor""",
    "categorias": "SELECT valor FROM dw.dim_atributo WHERE tipo = 'categoria' AND atributo_key > 0 ORDER BY valor",
    "lojas": "SELECT DISTINCT loja_id FROM dw.vw_loja_semana ORDER BY 1",                        # D-12
}


def valores_filtros(mb: ConfigMetabase, dashboards: list[dict] = DASHBOARDS) -> dict[str, list]:
    """Listas fechadas dos filtros que estes dashboards usam, lidas do DW com o utilizador só de leitura."""
    precisas = {FILTROS[k]["valores"] for d in dashboards for k in d["filtros"]
                if isinstance(FILTROS[k].get("valores"), str)}
    engine = criar_engine(mb.leitura)
    try:
        with engine.connect() as c:
            return {k: [r[0] for r in c.execute(text(CONSULTAS_FILTROS[k]))] for k in sorted(precisas)}
    finally:
        engine.dispose()


# ============================================================================================ cartões e dashboards
def _parametro(chave: str, listas: dict) -> dict:
    f = FILTROS[chave]
    tipo, seccao = TIPOS[f["tipo"]]
    p = {"id": f"p_{chave}", "name": f["nome"], "slug": chave, "type": tipo, "sectionId": seccao}
    if "omissao" in f:
        p["default"] = [f["omissao"]] if f["tipo"] != "date" else f["omissao"]
        p["required"] = True
    valores = f.get("valores")
    if valores is not None:
        lista = listas[valores] if isinstance(valores, str) else valores
        p["values_source_type"] = "static-list"
        p["values_source_config"] = {"values": [[v] for v in lista]}
        p["values_query_type"] = "list"
    return p


def _etiquetas(consulta: Consulta, filtros_dashboard: list[str]) -> dict:
    """Template tags do cartão; o valor por omissão vem do filtro do dashboard ligado à mesma variável."""
    por_variavel = {FILTROS[k].get("variavel", k): FILTROS[k] for k in filtros_dashboard}
    tags = {}
    for v in consulta.variaveis:
        f = por_variavel.get(v) or FILTROS.get(v)
        if f is None:
            raise ErroMetabase(f"Cartão {consulta.chave}: variável {{{{{v}}}}} sem filtro definido")
        tag = {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"visuelle/{consulta.chave}/{v}")), "name": v,
               "display-name": f["nome"], "type": f["tipo"], "required": v in consulta.obrigatorias}
        if "omissao" in f:
            tag["default"] = f["omissao"]
        elif tag["required"]:
            raise ErroMetabase(f"Cartão {consulta.chave}: variável obrigatória {{{{{v}}}}} sem valor por omissão")
        tags[v] = tag
    return tags


def _texto(conteudo: str) -> dict:
    return {"virtual_card": {"name": None, "display": "text", "visualization_settings": {}, "dataset_query": {},
                             "archived": False}, "text": conteudo}


def provisionar(api: Api, mb: ConfigMetabase, base_id: int) -> list[dict]:
    """Os 7 dashboards, cada um numa coleção própria com os seus cartões, dentro da coleção do projeto (D-12):
    é o que permite dar a cada perfil só os seus dashboards. Os cartões e dashboards criados antes, na coleção do
    projeto ou na subcoleção única de perguntas, são encontrados pelo nome e mudados de coleção (não duplicados)."""
    mudanca = renomear_colecao_antiga(api)
    if mudanca:
        print(f"  {mudanca}")
    raiz = colecao(api, COLECAO)
    antiga = _colecao_existente(api, SUBCOLECAO, raiz)          # até à D-12, todos os cartões estavam aqui
    destino = {d["requisito"]: colecao(api, d["nome"], raiz) for d in DASHBOARDS}
    procurar = [raiz, *destino.values()] + ([antiga] if antiga else [])
    resumo = _dashboards(api, valores_filtros(mb), base_id, DASHBOARDS,
                         lambda d: (destino[d["requisito"]], destino[d["requisito"]]), procurar)
    if antiga and not _itens_em(api, [antiga], "card"):
        api.put(f"/api/collection/{antiga}", {"archived": True})      # ficou vazia; arquivar é reversível
    preferencias(api, resumo[0]["id"])
    administrador_zaza(api)
    utilizadores_demo(api, mb)
    seguranca(api)
    return resumo


def provisionar_demo(api: Api, mb_demo: ConfigMetabase, base_id: int) -> list[dict]:
    """Fase 10 (D-02): a dashboard dos micro-lotes, ligada à base de demonstração, numa coleção à parte."""
    raiz = colecao(api, COLECAO_DEMO)
    sub = colecao(api, SUBCOLECAO, raiz)
    resumo = _dashboards(api, valores_filtros(mb_demo, [DASHBOARD_DEMO]), base_id, [DASHBOARD_DEMO],
                         lambda d: (raiz, sub), [raiz, sub])
    seguranca(api)
    return resumo


def _dashboards(api: Api, listas: dict, base_id: int, dashboards: list[dict], destino, procurar: list[int]) -> list[dict]:
    """Cria ou atualiza os cartões e os dashboards. `destino(d)` dá (coleção do dashboard, coleção dos cartões);
    os existentes procuram-se pelo nome nas coleções de `procurar`."""
    consultas = ler_consultas()
    cartoes_existentes = _itens_em(api, procurar, "card")
    dashboards_existentes = _itens_em(api, procurar, "dashboard")
    resumo = []
    for d in dashboards:
        col_dashboard, col_cartoes = destino(d)
        numero = d["nome"].split(" ")[0]
        parametros = [_parametro(k, listas) for k in d["filtros"]]
        dashcards = []
        for i, c in enumerate(d["cartoes"]):
            posicao = {k: c[k] for k in ("row", "col", "size_x", "size_y")}
            if "texto" in c:
                dashcards.append({"id": -(i + 1), "card_id": None, **posicao, "parameter_mappings": [],
                                  "visualization_settings": _texto(c["texto"])})
                continue
            q = consultas[c["chave"]]
            nome = f"{numero} · {q.titulo}"
            corpo = {"name": nome, "description": q.descricao, "collection_id": col_cartoes, "display": c["vis"]["display"],
                     "visualization_settings": c["vis"]["visualization_settings"],
                     "dataset_query": {"type": "native", "database": base_id,
                                       "native": {"query": q.sql, "template-tags": _etiquetas(q, d["filtros"])}}}
            if nome in cartoes_existentes:
                card_id = cartoes_existentes[nome]
                api.put(f"/api/card/{card_id}", corpo)
            else:
                card_id = api.post("/api/card", corpo)["id"]
            ligacoes = []
            for k in c["filtros"]:
                variavel = FILTROS[k].get("variavel", k)
                if variavel not in q.variaveis:
                    raise ErroMetabase(f"{c['chave']}: filtro {k} sem variável {{{{{variavel}}}}} no SQL")
                ligacoes.append({"parameter_id": f"p_{k}", "card_id": card_id,
                                 "target": ["variable", ["template-tag", variavel]]})
            dashcards.append({"id": -(i + 1), "card_id": card_id, **posicao, "parameter_mappings": ligacoes,
                              "visualization_settings": {"card.title": q.titulo}})   # título sem o prefixo "N · "
        corpo = {"name": d["nome"], "description": f"{d['requisito']} — {d['descricao']}", "collection_id": col_dashboard,
                 "parameters": parametros}
        if d["nome"] in dashboards_existentes:
            dash_id = dashboards_existentes[d["nome"]]
        else:
            dash_id = api.post("/api/dashboard", corpo)["id"]
        api.put(f"/api/dashboard/{dash_id}", {**corpo, "width": "full", "dashcards": dashcards, "tabs": []})
        resumo.append({"id": dash_id, "nome": d["nome"], "cartoes": sum("chave" in c for c in d["cartoes"]),
                       "filtros": len(parametros)})
    cartoes = {f"{d['nome'].split(' ')[0]} · {consultas[c['chave']].titulo}" for d in dashboards for c in d["cartoes"]
               if "chave" in c}
    for item in arquivar_obsoletos(api, procurar, cartoes, {d["nome"] for d in dashboards}):
        print(f"  arquivado (saiu da especificação): {item}")
    return resumo


def arquivar_obsoletos(api: Api, colecoes: list[int], cartoes: set[str], dashboards: set[str]) -> list[str]:
    """Arquiva os cartões e os dashboards das coleções do projeto que já não estão na especificação (achado MB-15):
    sem isto, um cartão que mudou de título ficava duplicado. Arquivar é reversível no Metabase."""
    arquivados = []
    for modelo, caminho, validos in (("card", "card", cartoes), ("dashboard", "dashboard", dashboards)):
        for nome, item_id in _itens_em(api, colecoes, modelo).items():
            if nome not in validos:
                api.put(f"/api/{caminho}/{item_id}", {"archived": True})
                arquivados.append(f"{modelo} «{nome}»")
    return arquivados


def _lista(r):
    return r.get("data", r) if isinstance(r, dict) else r


def utilizadores_demo(api: Api, mb: ConfigMetabase) -> dict[str, int]:
    """D-12: um grupo («Perfil · …») e um utilizador de demonstração por perfil, com a palavra-passe
    METABASE_DEMO_PASSWORD. Idempotente: atualiza os que existem. Devolve {perfil: id do grupo}."""
    lista = api.get("/api/permissions/group")
    grupos = {g["name"]: g["id"] for g in lista}
    # o grupo de todos os utilizadores tem de constar da lista: sem ele, o Metabase lê um pedido para o retirar
    todos = next(g["id"] for g in lista if g.get("magic_group_type") == "all-internal-users")
    existentes = {u["email"].lower(): u for u in _lista(api.get("/api/user?include_deactivated=true"))}
    ids = {}
    for p in PERFIS:
        nome = PREFIXO_GRUPO + p["nome"]
        gid = grupos.get(nome) or api.post("/api/permissions/group", {"name": nome})["id"]
        ids[p["nome"]] = gid
        corpo = {"first_name": p["nome"], "last_name": "(demonstração)", "email": p["email"],
                 "user_group_memberships": [{"id": todos}, {"id": gid}]}
        u = existentes.get(p["email"].lower())
        if u is None:
            api.post("/api/user", {**corpo, "password": mb.demo_password})
            continue
        if not u.get("is_active", True):
            api.put(f"/api/user/{u['id']}/reactivate", {})
        api.put(f"/api/user/{u['id']}", corpo)
        api.put(f"/api/user/{u['id']}/password", {"password": mb.demo_password})
    return ids


def _acesso_por_grupo(api: Api) -> dict[int, set[str]]:
    """Para cada grupo de perfil, as coleções (ids como texto, como no grafo) dos dashboards do perfil."""
    raiz = _colecao_existente(api, COLECAO)
    if raiz is None:
        return {}
    filhas = {c["name"]: str(c["id"]) for c in api.get("/api/collection")
              if isinstance(c.get("id"), int) and not c.get("archived") and (c.get("location") or "") == f"/{raiz}/"}
    grupos = {g["name"]: g["id"] for g in api.get("/api/permissions/group")}
    acesso = {}
    for p in PERFIS:
        gid = grupos.get(PREFIXO_GRUPO + p["nome"])
        if gid is not None:
            acesso[gid] = {filhas[d["nome"]] for d in DASHBOARDS if d["requisito"] in p["requisitos"] and d["nome"] in filhas}
    return acesso


def seguranca(api: Api) -> None:
    """Auditoria da Fase 8 (M2, B2): sem partilha pública; os grupos que não são de administradores só veem
    os dashboards e as perguntas (sem SQL nativo, sem editor de consultas, sem descargas, coleções só de leitura).
    D-12: cada grupo de perfil lê só as coleções dos seus dashboards; os outros grupos (incluindo «All Users», porque
    as permissões se somam) não leem nenhuma. A coleção da demonstração (Fase 10) fica só para o administrador."""
    api.put("/api/setting/enable-public-sharing", {"value": False})
    grupos = api.get("/api/permissions/group")
    admin = next((g["id"] for g in grupos if g.get("magic_group_type") == "admin" or g.get("name") == "Administrators"), 2)
    outros = [g["id"] for g in grupos if g["id"] != admin]
    # Os grafos só devolvem os grupos que já têm permissões: constroem-se a partir das listas completas, para os
    # grupos novos (perfis) também ficarem definidos.
    bases = [b["id"] for b in _lista(api.get("/api/database"))]
    grafo = api.get("/api/permissions/graph")
    dados = {str(g): {str(b): {"view-data": "unrestricted", "create-queries": "no", "download": {"schemas": "none"}}
                      for b in bases} for g in outros}
    api.put("/api/permissions/graph", {"revision": grafo["revision"], "groups": dados})
    todas = [c for c in api.get("/api/collection") if isinstance(c.get("id"), int)]
    pessoais = {c["id"] for c in todas if c.get("personal_owner_id") is not None}
    partilhadas = ["root"] + [str(c["id"]) for c in todas if c["id"] not in pessoais
                              and not any(f"/{p}/" in (c.get("location") or "") for p in pessoais)]
    acesso = _acesso_por_grupo(api)
    colecoes = api.get("/api/collection/graph")
    leitura = {str(g): {c: ("read" if c in acesso.get(g, set()) else "none") for c in partilhadas} for g in outros}
    api.put("/api/collection/graph", {"revision": colecoes["revision"], "groups": leitura})


def preferencias(api: Api, dashboard_inicial: int) -> None:
    """Números e datas à portuguesa (1.887; 0,41; 15 abril 2019), o dashboard 1 como página inicial e o nome do
    site (D-04)."""
    for chave, valor in (("custom-formatting", {"type/Number": {"number_separators": ",."},
                                                "type/Temporal": {"date_style": "D MMMM, YYYY"}}),
                         ("custom-homepage", True), ("custom-homepage-dashboard", dashboard_inicial),
                         ("site-name", NOME_SITE)):
        try:
            api.put(f"/api/setting/{chave}", {"value": valor})
        except ErroMetabase as erro:          # preferência de apresentação: não impede os dashboards
            print(f"  aviso: preferência {chave} não aplicada ({erro})")


# ============================================================================================ verificação
def verificar(api: Api, nome_colecao: str = COLECAO) -> list[tuple[str, str, int | None, str]]:
    """Executa, no Metabase, cada cartão de cada dashboard da coleção (e das subcoleções) com os filtros por omissão."""
    raiz = _colecao_existente(api, nome_colecao)          # só leitura: não cria a coleção
    if raiz is None:
        raise ErroMetabase(f"A coleção «{nome_colecao}» não existe: correr python -m src.metabase.provisionar")
    resultados = []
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
            r = api.post(f"/api/dashboard/{dash_id}/dashcard/{dc['id']}/card/{dc['card_id']}/query",
                         {"parameters": valores})
            estado = r.get("status", "?")
            linhas = r.get("row_count")
            erro = r.get("error", "")
            resultados.append((nome, dc["card"]["name"], linhas, estado if not erro else f"{estado}: {str(erro)[:200]}"))
    return resultados


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Provisionamento dos dashboards do Metabase (Fase 7).")
    parser.add_argument("--verificar", action="store_true", help="só executa os cartões e mostra o resultado")
    parser.add_argument("--demo", action="store_true",
                        help="Fase 10: ligação à base de demonstração dos micro-lotes e a dashboard da demonstração")
    args = parser.parse_args(argv)
    mb = config_metabase()
    api = Api(mb.url)
    try:
        print(f"Metabase em {mb.url} ...", flush=True)
        esperar(api)
        print(f"  {autenticar(api, mb)} ({mb.admin_email})")
        nome_colecao = COLECAO
        if args.demo:
            from src.config import carregar_config
            from src.main_microlotes import BASE_DEMO, base_existe, config_demo
            cfg = carregar_config()
            if not base_existe(cfg, BASE_DEMO):
                print(f"ERRO: a base '{BASE_DEMO}' não existe: corra primeiro python -m src.main_microlotes --preparar")
                return 1
            mb_demo = config_metabase(config_demo(cfg))
            nome_colecao = COLECAO_DEMO
            if not args.verificar:
                base_id = base_dados(api, mb_demo, BASE_DEMO_METABASE)
                print(f"  ligação '{BASE_DEMO_METABASE}' (id {base_id}): base {mb_demo.dw.nome}, utilizador "
                      f"{mb_demo.leitura.utilizador}")
                for r in provisionar_demo(api, mb_demo, base_id):
                    print(f"  dashboard {r['id']:3d}  {r['nome']:60s} {r['cartoes']:2d} cartões, {r['filtros']} filtros")
        elif not args.verificar:
            base_id = base_dados(api, mb)
            print(f"  ligação '{BASE_METABASE}' (id {base_id}): utilizador {mb.leitura.utilizador}, só o esquema dw")
            for r in provisionar(api, mb, base_id):
                print(f"  dashboard {r['id']:3d}  {r['nome']:60s} {r['cartoes']:2d} cartões, {r['filtros']} filtros")
        falhas = 0
        for dash, cartao, linhas, estado in verificar(api, nome_colecao):
            ok = estado == "completed" and (linhas or 0) > 0
            falhas += not ok
            print(f"  {'OK   ' if ok else 'FALHA'} {dash[:45]:45s} {cartao[:60]:60s} {linhas!s:>6} linhas  {'' if ok else estado}")
        print(f"\n{'Todos os cartões devolveram dados.' if not falhas else f'{falhas} cartões com falha ou sem dados.'}")
        print(f"Abrir: {mb.url}  (utilizador {mb.admin_email})")
        if not args.demo:
            print("Utilizadores de demonstração por perfil (palavra-passe METABASE_DEMO_PASSWORD do .env):")
            for p in PERFIS:
                print(f"  {p['email']:30s} {p['nome']:25s} {', '.join(p['requisitos'])}")
        return 1 if falhas else 0
    except ErroMetabase as erro:
        print(f"ERRO: {erro}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
