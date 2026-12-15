"""Cópias de segurança lógicas das bases do projeto, com teste de restauro (RM8, ADR-0024).

Uso (a partir da raiz do projeto, com a stack a correr):
    python -m src.utils.copias guardar --destino D:/copias_zaza
    python -m src.utils.copias verificar --origem D:/copias_zaza/zaza_copia_20261214T101500Z
    (--base NOME, repetível, limita a uma ou mais bases: os passos pesados correm um de cada vez)

`guardar` cria uma pasta nova `zaza_copia_<data UTC>` dentro do destino com:
  * pg_dump -Fc de visuelle_origem, visuelle_dw e metabase_app, uma base de cada vez. Nunca pg_dumpall: os
    instantâneos visuelle_dw_antes, visuelle_dw_demo e visuelle_dw_demo_inst (~5,5 GB) ficam de fora, e os papéis
    também (guardariam os hashes das palavras-passe; recriam-se com os scripts de bootstrap);
  * mongodump --archive --gzip de reviews_amazon;
  * manifesto.json com o SHA-256, o tamanho e a duração de cada ficheiro, a data, o commit, as versões do servidor e
    da ferramenta, a imagem e a impressão de cada base.
As ferramentas correm dentro dos contentores (docker compose exec -T), porque o Windows não as tem. O destino é
obrigatório e é recusado dentro do repositório, de outro repositório Git ou do OneDrive: os dumps têm os
identificadores pseudónimos dos clientes e não podem ir para o Git nem para a nuvem.

`verificar` confere primeiro o SHA-256 e o tamanho de cada ficheiro e, se algum não conferir, não restaura nada.
Depois restaura cada cópia numa base temporária (visuelle_dw_teste_copias_*, visuelle_origem_teste_copias_* ou
reviews_teste_copias_*), compara a impressão com a do manifesto e apaga a base temporária, mesmo em caso de erro.

Impressão: por tabela, o número de linhas e a soma de hashtextextended do texto de cada linha (PostgreSQL); por
coleção, o countDocuments e o md5 do dbHash (MongoDB). No PostgreSQL tira-se no mesmo instantâneo transacional do
pg_dump (--snapshot): compara-se o restauro com a base tal como estava no momento da cópia, sem precisar da base
original, que num desastre já não existe. O mongodump não tem esse instantâneo num servidor isolado; serve porque
a base das reviews só muda quando se reimportam os ficheiros originais.

Códigos de saída: 0 tudo certo; 1 o restauro difere do manifesto; 2 pedido recusado, comando falhado ou base
inacessível.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Mapping

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.config import RAIZ_PROJETO, BaseDados, Config, ConfigError, carregar_config
from src.utils.bd import criar_engine
from src.utils.integridade import sha256

MANIFESTO = "manifesto.json"
FORMATO = 1
PREFIXO_PASTA = "zaza_copia_"
INSTANTANEOS = ("visuelle_dw_antes", "visuelle_dw_demo", "visuelle_dw_demo_inst")
MOTORES = {"postgres_origem": "postgresql", "postgres_dw": "postgresql", "mongo_reviews": "mongodb"}
PREFIXOS_TEMPORARIOS = {
    "postgres_origem": "visuelle_origem_teste_copias_",
    "postgres_dw": "visuelle_dw_teste_copias_",
    "mongo_reviews": "reviews_teste_copias_",
}
# As únicas bases que o verificar cria e apaga; o nome entra no SQL, por isso só minúsculas, dígitos e _.
_TEMPORARIA = re.compile("(" + "|".join(map(re.escape, PREFIXOS_TEMPORARIOS.values())) + r")[a-z0-9_]{1,30}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
VARIAVEIS_ONEDRIVE = ("OneDrive", "OneDriveCommercial", "OneDriveConsumer")

# O texto de cada linha depende destas definições da sessão; fixam-se para a impressão não mudar com o servidor onde
# se restaura.
DEFINICOES_SESSAO = ("SET LOCAL TimeZone = 'UTC'", "SET LOCAL DateStyle = 'ISO, YMD'",
                     "SET LOCAL IntervalStyle = 'postgres'", "SET LOCAL extra_float_digits = 1",
                     "SET LOCAL bytea_output = 'hex'")
SQL_TABELAS = """
    SELECT format('%I.%I', n.nspname, c.relname)
    FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE c.relkind = 'r' AND n.nspname <> 'information_schema' AND NOT starts_with(n.nspname, 'pg_')
    ORDER BY 1"""

# A palavra-passe do administrador do MongoDB vem do ambiente do contentor, para não aparecer na linha de comandos do
# anfitrião nem nas mensagens de erro.
_AUTENTICACAO_MONGO = ('--username "$MONGO_INITDB_ROOT_USERNAME" --password "$MONGO_INITDB_ROOT_PASSWORD" '
                       '--authenticationDatabase admin')

Executar = Callable[..., subprocess.CompletedProcess]


class CopiaRecusada(RuntimeError):
    """Pedido recusado antes de escrever ou de restaurar o que quer que seja."""


class CopiaFalhou(RuntimeError):
    """Um comando de cópia ou de restauro terminou com erro."""


@dataclass(frozen=True)
class Alvo:
    motor: str             # "postgresql" ou "mongodb"
    servico: str           # serviço do docker-compose.yml
    base: str
    utilizador: str = ""   # PostgreSQL: papel da ligação local dentro do contentor

    @property
    def ficheiro(self) -> str:
        return f"{self.servico}__{self.base}" + (".dump" if self.motor == "postgresql" else ".archive.gz")


# ---------------------------------------------------------------------- regras puras
def comando_compose(raiz: Path = RAIZ_PROJETO) -> list[str]:
    return ["docker", "compose", "--env-file", str(raiz / ".env"), "-f", str(raiz / "docker" / "docker-compose.yml")]


def alvos_por_omissao(cfg: Config, app_db: str, mongo_db: str) -> list[Alvo]:
    """As quatro bases a copiar: origem, DW, metadados do Metabase e reviews (nunca os instantâneos)."""
    return [Alvo("postgresql", "postgres_origem", cfg.origem.nome, cfg.origem.utilizador),
            Alvo("postgresql", "postgres_dw", cfg.dw.nome, cfg.dw.utilizador),
            Alvo("postgresql", "postgres_dw", app_db, cfg.dw.utilizador),
            Alvo("mongodb", "mongo_reviews", mongo_db)]


def _servidor(cfg: Config, servico: str, base: str) -> BaseDados:
    """Credenciais do anfitrião para o servidor PostgreSQL do serviço, na base pedida."""
    servidor = {"postgres_origem": cfg.origem, "postgres_dw": cfg.dw}[servico]
    return dataclasses.replace(servidor, nome=base)


def _dentro(caminho: Path, pasta: Path) -> bool:
    c, p = os.path.normcase(str(caminho)), os.path.normcase(str(pasta))
    return c == p or c.startswith(p.rstrip("\\/") + os.sep)


def validar_destino(destino, raiz: Path = RAIZ_PROJETO, ambiente: Mapping[str, str] | None = None) -> Path:
    """Pasta absoluta do destino, ou CopiaRecusada se for vazio, no repositório, noutro repositório Git ou no OneDrive."""
    if destino is None or not str(destino).strip():
        raise CopiaRecusada("O destino é obrigatório (--destino PASTA, fora do repositório e do OneDrive).")
    caminho = Path(str(destino).strip()).expanduser().resolve()
    if _dentro(caminho, Path(raiz).resolve()):
        raise CopiaRecusada(f"{caminho} fica dentro do repositório: os dumps não podem entrar no Git.")
    for pasta in (caminho, *caminho.parents):
        if (pasta / ".git").exists():
            raise CopiaRecusada(f"{caminho} fica dentro de um repositório Git ({pasta}): os dumps não podem entrar "
                                "no Git.")
    ambiente = os.environ if ambiente is None else ambiente
    sincronizadas = [Path(ambiente[v]).resolve() for v in VARIAVEIS_ONEDRIVE if ambiente.get(v)]
    if any(_dentro(caminho, p) for p in sincronizadas) or any("onedrive" in p.casefold() for p in caminho.parts):
        raise CopiaRecusada(f"{caminho} fica no OneDrive: os dumps têm identificadores pseudónimos e não vão para a "
                            "nuvem.")
    if caminho.exists() and not caminho.is_dir():
        raise CopiaRecusada(f"{caminho} existe e não é uma pasta.")
    return caminho


def nome_temporario(alvo: Alvo) -> str:
    return f"{PREFIXOS_TEMPORARIOS[alvo.servico]}{uuid.uuid4().hex[:12]}"


def validar_temporaria(nome: str) -> str:
    if not isinstance(nome, str) or not _TEMPORARIA.fullmatch(nome):
        raise CopiaRecusada(f"'{nome}' não é uma base temporária do verificar (prefixos "
                            f"{', '.join(PREFIXOS_TEMPORARIOS.values())}): não se cria nem se apaga.")
    return nome


def comando_pg_dump(alvo: Alvo, instantaneo: str, compose: list[str]) -> list[str]:
    return [*compose, "exec", "-T", alvo.servico, "pg_dump", "-U", alvo.utilizador, "-d", alvo.base, "-Fc",
            f"--snapshot={instantaneo}"]


def comando_pg_restore(alvo: Alvo, temporaria: str, compose: list[str]) -> list[str]:
    # --no-owner e --no-privileges: a base de restauro fica só do superutilizador e não depende dos papéis.
    return [*compose, "exec", "-T", alvo.servico, "pg_restore", "-U", alvo.utilizador,
            "-d", validar_temporaria(temporaria), "--no-owner", "--no-privileges", "--exit-on-error"]


def comando_mongodump(alvo: Alvo, compose: list[str]) -> list[str]:
    return [*compose, "exec", "-T", alvo.servico, "sh", "-c",
            f'exec mongodump --quiet --archive --gzip --db "$1" {_AUTENTICACAO_MONGO}', "mongodump", alvo.base]


def comando_mongorestore(alvo: Alvo, temporaria: str, compose: list[str]) -> list[str]:
    return [*compose, "exec", "-T", alvo.servico, "sh", "-c",
            'exec mongorestore --quiet --archive --gzip --stopOnError --nsInclude "$1.*" --nsFrom "$1.*" '
            f'--nsTo "$2.*" {_AUTENTICACAO_MONGO}', "mongorestore", alvo.base, validar_temporaria(temporaria)]


def descrever_ficheiro(caminho: Path) -> dict:
    return {"bytes": caminho.stat().st_size, "sha256": sha256(caminho)}


def escrever_manifesto(pasta: Path, manifesto: dict) -> Path:
    caminho = Path(pasta) / MANIFESTO
    caminho.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return caminho


def _problema_da_entrada(e) -> str | None:
    if not isinstance(e, dict):
        return "entrada que não é um objeto"
    ficheiro = e.get("ficheiro")
    if not isinstance(ficheiro, str) or not ficheiro or ficheiro.startswith(".") or Path(ficheiro).name != ficheiro:
        return f"nome de ficheiro inválido: {ficheiro!r}"
    if MOTORES.get(e.get("servico")) != e.get("motor"):
        return f"{ficheiro}: serviço ou motor desconhecido ({e.get('servico')!r}, {e.get('motor')!r})"
    if not isinstance(e.get("base"), str) or not e["base"]:
        return f"{ficheiro}: base em falta"
    if not isinstance(e.get("bytes"), int) or not _SHA256.fullmatch(str(e.get("sha256", ""))):
        return f"{ficheiro}: tamanho ou SHA-256 inválidos"
    if not isinstance(e.get("impressao"), dict):
        return f"{ficheiro}: impressão em falta"
    return None


def ler_manifesto(pasta: Path) -> dict:
    caminho = Path(pasta) / MANIFESTO
    if not caminho.is_file():
        raise CopiaRecusada(f"Não há {MANIFESTO} em {pasta}: não é uma cópia completa feita por `guardar`.")
    try:
        manifesto = json.loads(caminho.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as erro:
        raise CopiaRecusada(f"{caminho} não é um JSON válido: {erro}") from erro
    if not isinstance(manifesto, dict) or manifesto.get("formato") != FORMATO:
        raise CopiaRecusada(f"{caminho}: formato desconhecido (este código lê o formato {FORMATO}).")
    if not isinstance(manifesto.get("copias"), list) or not manifesto["copias"]:
        raise CopiaRecusada(f"{caminho}: não tem cópias.")
    for entrada in manifesto["copias"]:
        if problema := _problema_da_entrada(entrada):
            raise CopiaRecusada(f"{caminho}: {problema}")
    return manifesto


def conferir_ficheiros(pasta: Path, manifesto: dict) -> list[str]:
    """Diferenças entre os ficheiros da pasta e o manifesto (tamanho e SHA-256); vazia se tudo conferir."""
    problemas = []
    for e in manifesto["copias"]:
        caminho = Path(pasta) / e["ficheiro"]
        if not caminho.is_file():
            problemas.append(f"{e['ficheiro']}: ficheiro em falta")
        elif caminho.stat().st_size != e["bytes"]:
            problemas.append(f"{e['ficheiro']}: tamanho {caminho.stat().st_size} ≠ {e['bytes']} do manifesto")
        elif sha256(caminho) != e["sha256"]:
            problemas.append(f"{e['ficheiro']}: SHA-256 diferente do manifesto")
    return problemas


def comparar(esperado: Mapping[str, dict], obtido: Mapping[str, dict]) -> list[str]:
    """Diferenças por tabela ou coleção entre a impressão do manifesto e a da base restaurada."""
    diferencas = []
    for nome in sorted(set(esperado) | set(obtido)):
        if nome not in obtido:
            diferencas.append(f"{nome}: falta na base restaurada")
        elif nome not in esperado:
            diferencas.append(f"{nome}: não consta do manifesto")
        elif dict(esperado[nome]) != dict(obtido[nome]):
            diferencas.append(f"{nome}: manifesto {dict(esperado[nome])}, restaurada {dict(obtido[nome])}")
    return diferencas


def _json_ou_linhas(saida: str) -> list[dict]:
    saida = (saida or "").strip()
    if not saida:
        return []
    try:
        dados = json.loads(saida)
    except json.JSONDecodeError:                 # o docker compose ps escreve um objeto JSON por linha
        dados = [json.loads(linha) for linha in saida.splitlines() if linha.strip()]
    return dados if isinstance(dados, list) else [dados]


def ler_imagens(saida_ps: str, saida_images: str) -> dict[str, dict]:
    """Imagem e identificador da imagem de cada serviço, a partir de `docker compose ps` e `images` em JSON."""
    ids = {x.get("ContainerName"): x.get("ID") for x in _json_ou_linhas(saida_images)}
    return {x["Service"]: {"imagem": x.get("Image"), "imagem_id": ids.get(x.get("Name"))}
            for x in _json_ou_linhas(saida_ps) if x.get("Service")}


def _tamanho(n: int) -> str:
    for unidade, fator in (("GB", 1 << 30), ("MB", 1 << 20), ("kB", 1 << 10)):
        if n >= fator:
            return f"{n / fator:.1f} {unidade}".replace(".", ",")
    return f"{n} B"


def _agora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------- comandos e bases
def _texto(saida) -> str:
    return saida.decode("utf-8", "replace") if isinstance(saida, bytes) else (saida or "")


def _correr(executar: Executar, cmd: list[str], descricao: str, **kwargs) -> float:
    inicio = time.perf_counter()
    r = executar(cmd, stderr=subprocess.PIPE, **kwargs)
    if r.returncode != 0:
        raise CopiaFalhou(f"{descricao} terminou com o código {r.returncode}: "
                          f"{_texto(r.stderr).strip()[-2000:] or '(sem mensagem)'}")
    return time.perf_counter() - inicio


def _saida(executar: Executar, cmd: list[str]) -> str | None:
    """Saída de um comando auxiliar (versões, imagens, commit), ou None se falhar: não impede a cópia."""
    try:
        r = executar(cmd, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return _texto(r.stdout).strip() if r.returncode == 0 else None


def imagens_dos_servicos(compose: list[str], executar: Executar) -> dict[str, dict]:
    ps = _saida(executar, [*compose, "ps", "--format", "json"])
    try:
        return ler_imagens(ps or "", _saida(executar, [*compose, "images", "--format", "json"]) or "")
    except (json.JSONDecodeError, AttributeError, TypeError):
        return {}


def _versao_ferramenta(compose: list[str], servico: str, ferramenta: str, executar: Executar) -> str | None:
    saida = _saida(executar, [*compose, "exec", "-T", servico, ferramenta, "--version"])
    return saida.splitlines()[0].strip() if saida else None


def impressao_pg(ligacao) -> dict[str, dict]:
    for definicao in DEFINICOES_SESSAO:
        ligacao.execute(text(definicao))
    impressao = {}
    for (tabela,) in ligacao.execute(text(SQL_TABELAS)).all():
        linhas, soma = ligacao.execute(text(
            "SELECT count(*), coalesce(sum(hashtextextended(linha_copia::text, 0)::numeric), 0)::text "
            f"FROM {tabela} AS linha_copia")).one()
        impressao[tabela] = {"linhas": linhas, "hash": soma}
    return impressao


def impressao_mongo(db) -> dict[str, dict]:
    hashes = db.command("dbHash").get("collections", {})
    return {nome: {"documentos": db[nome].count_documents({}), "md5": hashes.get(nome)}
            for nome in sorted(db.list_collection_names(filter={"type": "collection"}))
            if not nome.startswith("system.")}


def _base_postgres(servidor: BaseDados, sql: str) -> None:
    engine = criar_engine(servidor, isolation_level="AUTOCOMMIT")
    try:
        with engine.connect() as c:
            c.execute(text(sql))
    finally:
        engine.dispose()


def _criar_pg(servidor: BaseDados, nome: str) -> None:
    # template0: a base de restauro começa vazia, sem o que alguém tenha acrescentado ao template1.
    _base_postgres(servidor, f'CREATE DATABASE "{validar_temporaria(nome)}" TEMPLATE template0')


def _apagar_pg(servidor: BaseDados, nome: str) -> None:
    _base_postgres(servidor, f'DROP DATABASE IF EXISTS "{validar_temporaria(nome)}" WITH (FORCE)')


def _base_metabase(cfg: Config) -> str:
    from src.metabase import config_metabase
    return config_metabase(cfg).app_db


def _cfg_reviews():
    from src.reviews import config_reviews
    return config_reviews()


def _cliente_mongo():
    from src.reviews import cliente
    return cliente(_cfg_reviews(), "root")


# ---------------------------------------------------------------------- guardar
def _guardar_pg(alvo: Alvo, pasta: Path, compose: list[str], cfg: Config, executar: Executar) -> dict:
    ficheiro = pasta / alvo.ficheiro
    engine = criar_engine(_servidor(cfg, alvo.servico, alvo.base))
    try:
        with engine.connect() as c:
            c.execution_options(isolation_level="REPEATABLE READ", postgresql_readonly=True)
            instantaneo = c.execute(text("SELECT pg_export_snapshot()")).scalar_one()
            with ficheiro.open("wb") as saida:
                segundos = _correr(executar, comando_pg_dump(alvo, instantaneo, compose),
                                   f"pg_dump de {alvo.base}", stdout=saida)
            inicio = time.perf_counter()
            impressao = impressao_pg(c)
            segundos_impressao = time.perf_counter() - inicio
            versao = c.execute(text("SHOW server_version")).scalar_one()
            c.rollback()
    finally:
        engine.dispose()
    return {"motor": alvo.motor, "servico": alvo.servico, "base": alvo.base, "ficheiro": alvo.ficheiro,
            **descrever_ficheiro(ficheiro), "segundos": round(segundos, 1),
            "segundos_impressao": round(segundos_impressao, 1), "versao_servidor": versao,
            "versao_ferramenta": _versao_ferramenta(compose, alvo.servico, "pg_dump", executar),
            "impressao": impressao}


def _guardar_mongo(alvo: Alvo, pasta: Path, compose: list[str], executar: Executar) -> dict:
    ficheiro = pasta / alvo.ficheiro
    with ficheiro.open("wb") as saida:
        segundos = _correr(executar, comando_mongodump(alvo, compose), f"mongodump de {alvo.base}", stdout=saida)
    inicio = time.perf_counter()
    with _cliente_mongo() as ligacao:
        impressao = impressao_mongo(ligacao[alvo.base])
        versao = ligacao.server_info()["version"]
    if not impressao:
        raise CopiaFalhou(f"A base MongoDB '{alvo.base}' não tem coleções: o nome está certo?")
    return {"motor": alvo.motor, "servico": alvo.servico, "base": alvo.base, "ficheiro": alvo.ficheiro,
            **descrever_ficheiro(ficheiro), "segundos": round(segundos, 1),
            "segundos_impressao": round(time.perf_counter() - inicio, 1), "versao_servidor": versao,
            "versao_ferramenta": _versao_ferramenta(compose, alvo.servico, "mongodump", executar),
            "impressao": impressao}


def guardar(destino, alvos: list[Alvo] | None = None, *, cfg: Config | None = None, raiz: Path = RAIZ_PROJETO,
            ambiente: Mapping[str, str] | None = None, executar: Executar = subprocess.run) -> Path:
    """Copia as bases para uma pasta nova dentro do destino e devolve-a; o manifesto escreve-se no fim."""
    pasta_destino = validar_destino(destino, raiz, ambiente)
    if alvos is None:
        cfg = cfg or carregar_config()
        alvos = alvos_por_omissao(cfg, _base_metabase(cfg), _cfg_reviews().base)
    if not alvos:
        raise CopiaRecusada("Não há nenhuma base a copiar.")
    for alvo in alvos:
        if alvo.base in INSTANTANEOS:
            raise CopiaRecusada(f"'{alvo.base}' é um instantâneo no servidor do DW, não uma base a copiar.")
        if MOTORES.get(alvo.servico) != alvo.motor:
            raise CopiaRecusada(f"Serviço ou motor desconhecido: {alvo.servico} / {alvo.motor}.")
    criada_em = _agora()
    pasta = pasta_destino / f"{PREFIXO_PASTA}{criada_em.replace('-', '').replace(':', '')}"
    try:
        pasta.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        raise CopiaRecusada(f"{pasta} já existe (outra cópia no mesmo segundo): repita daqui a um segundo.") from None
    try:
        compose = comando_compose(raiz)
        imagens = imagens_dos_servicos(compose, executar)
        entradas = []
        for alvo in alvos:
            print(f"A guardar {alvo.base} ({alvo.servico})...", flush=True)
            if alvo.motor == "postgresql":
                cfg = cfg or carregar_config()
                entrada = _guardar_pg(alvo, pasta, compose, cfg, executar)
            else:
                entrada = _guardar_mongo(alvo, pasta, compose, executar)
            entrada.update(imagens.get(alvo.servico, {"imagem": None, "imagem_id": None}))
            entradas.append(entrada)
            print(f"  {entrada['ficheiro']}: {_tamanho(entrada['bytes'])}; cópia em {entrada['segundos']:.0f} s, "
                  f"impressão de {len(entrada['impressao'])} tabelas ou coleções em "
                  f"{entrada['segundos_impressao']:.0f} s", flush=True)
        escrever_manifesto(pasta, {"formato": FORMATO, "criado_em": criada_em, "concluido_em": _agora(),
                                   "commit": _saida(executar, ["git", "-C", str(raiz), "rev-parse", "HEAD"]),
                                   "copias": entradas})
    except BaseException:
        # Uma cópia incompleta não serve para restaurar e tem dados pseudónimos: não fica no disco.
        shutil.rmtree(pasta, ignore_errors=True)
        raise
    return pasta


# ---------------------------------------------------------------------- verificar
def _verificar_entrada(pasta: Path, entrada: dict, compose: list[str], cfg: Config | None,
                       executar: Executar) -> dict:
    alvo = Alvo(entrada["motor"], entrada["servico"], entrada["base"])
    temporaria = validar_temporaria(nome_temporario(alvo))
    inicio = time.perf_counter()
    with (pasta / entrada["ficheiro"]).open("rb") as dump:
        if alvo.motor == "postgresql":
            servidor = _servidor(cfg or carregar_config(), alvo.servico, "postgres")
            alvo = dataclasses.replace(alvo, utilizador=servidor.utilizador)
            _criar_pg(servidor, temporaria)
            try:
                _correr(executar, comando_pg_restore(alvo, temporaria, compose), f"pg_restore de {alvo.base}",
                        stdin=dump, stdout=subprocess.PIPE)
                engine = criar_engine(dataclasses.replace(servidor, nome=temporaria))
                try:
                    with engine.connect() as c:
                        obtido = impressao_pg(c)
                        c.rollback()
                finally:
                    engine.dispose()
            finally:
                _apagar_pg(servidor, temporaria)
        else:
            with _cliente_mongo() as ligacao:
                try:
                    _correr(executar, comando_mongorestore(alvo, temporaria, compose),
                            f"mongorestore de {alvo.base}", stdin=dump, stdout=subprocess.PIPE)
                    obtido = impressao_mongo(ligacao[temporaria])
                finally:
                    ligacao.drop_database(validar_temporaria(temporaria))
    return {"base": alvo.base, "servico": alvo.servico, "temporaria": temporaria,
            "segundos": round(time.perf_counter() - inicio, 1), "objetos": len(obtido),
            "diferencas": comparar(entrada["impressao"], obtido)}


def verificar(origem, *, bases: list[str] | None = None, cfg: Config | None = None, raiz: Path = RAIZ_PROJETO,
              executar: Executar = subprocess.run) -> list[dict]:
    """Confere os ficheiros, restaura cada cópia numa base temporária, compara com o manifesto e apaga-a."""
    pasta = Path(origem).expanduser().resolve()
    manifesto = ler_manifesto(pasta)
    if bases:
        em_falta = sorted(set(bases) - {e["base"] for e in manifesto["copias"]})
        if em_falta:
            raise CopiaRecusada(f"Bases que não estão nesta cópia: {', '.join(em_falta)}.")
        manifesto = {**manifesto, "copias": [e for e in manifesto["copias"] if e["base"] in bases]}
    problemas = conferir_ficheiros(pasta, manifesto)
    if problemas:
        raise CopiaRecusada("A cópia não confere com o manifesto; nada foi restaurado:\n  " + "\n  ".join(problemas))
    compose = comando_compose(raiz)
    resultados = []
    for entrada in manifesto["copias"]:
        print(f"A restaurar {entrada['base']} ({entrada['servico']}) numa base temporária...", flush=True)
        resultado = _verificar_entrada(pasta, entrada, compose, cfg, executar)
        resultados.append(resultado)
        estado = "igual ao manifesto" if not resultado["diferencas"] else \
            f"{len(resultado['diferencas'])} diferença(s)"
        print(f"  {resultado['temporaria']}: {resultado['objetos']} tabelas ou coleções, {estado} "
              f"({resultado['segundos']:.0f} s); base temporária apagada", flush=True)
        for diferenca in resultado["diferencas"]:
            print(f"    {diferenca}", flush=True)
    return resultados


def main(argv: list[str] | None = None) -> int:
    from pymongo.errors import PyMongoError

    parser = argparse.ArgumentParser(description="Cópias de segurança lógicas das bases do projeto e teste de "
                                                 "restauro (RM8, ADR-0024).")
    comandos = parser.add_subparsers(dest="comando", required=True)
    p_guardar = comandos.add_parser("guardar", help="pg_dump e mongodump para uma pasta nova, com manifesto")
    p_guardar.add_argument("--destino", required=True, help="pasta fora do repositório e do OneDrive")
    p_guardar.add_argument("--base", action="append", help="só esta base (repetível); por omissão, as quatro")
    p_verificar = comandos.add_parser("verificar", help="restaura em bases temporárias, compara e apaga-as")
    p_verificar.add_argument("--origem", required=True, help="pasta zaza_copia_* criada por guardar")
    p_verificar.add_argument("--base", action="append", help="só esta base (repetível)")
    args = parser.parse_args(argv)
    try:
        if args.comando == "guardar":
            validar_destino(args.destino)
            cfg = carregar_config()
            alvos = alvos_por_omissao(cfg, _base_metabase(cfg), _cfg_reviews().base)
            if args.base:
                desconhecidas = sorted(set(args.base) - {a.base for a in alvos})
                if desconhecidas:
                    raise CopiaRecusada(f"Só se copiam {', '.join(a.base for a in alvos)} (pedidas: "
                                        f"{', '.join(desconhecidas)}).")
                alvos = [a for a in alvos if a.base in args.base]
            pasta = guardar(args.destino, alvos, cfg=cfg)
            print(f"Cópia completa em {pasta}\nPara a verificar: python -m src.utils.copias verificar "
                  f'--origem "{pasta}"')
            return 0
        resultados = verificar(args.origem, bases=args.base)
        if any(r["diferencas"] for r in resultados):
            print("ERRO: há bases restauradas diferentes do manifesto.", file=sys.stderr)
            return 1
        print(f"Restauro verificado: {len(resultados)} base(s) iguais ao manifesto.")
        return 0
    except (CopiaRecusada, CopiaFalhou, ConfigError) as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 2
    except (SQLAlchemyError, PyMongoError, OSError) as erro:
        # Sem isto, uma base ou o Docker inacessíveis sairiam com 1, que quer dizer «o restauro difere do manifesto».
        print(f"ERRO: {type(erro).__name__}: {erro}\nA stack está a correr (docker compose ps)?", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
