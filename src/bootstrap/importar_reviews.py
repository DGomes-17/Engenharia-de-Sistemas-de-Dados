"""Fase 9 — carga das reviews da Amazon no MongoDB (processo de angariação; ADR-0019).

Lê em streaming os dois ficheiros oficiais do Amazon Reviews 2023 (Amazon_Fashion, JSON Lines comprimidos),
verifica-os contra o manifesto SHA-256 e carrega só a janela do Visuelle 2.0 ([2016-10-31, 2020-02-24),
segundas-feiras, UTC):
  * coleção `reviews`:  uma review por documento, _id = "user_id|parent_asin|timestamp" (chave natural);
  * coleção `produtos`: só os produtos com reviews na janela, _id = parent_asin;
  * coleção `cargas`:   um documento por execução, com as contagens e os SHA-256 dos ficheiros.
Os documentos ficam tal como chegam (esquema na leitura), mais o _id e, nas reviews repetidas, `_ocorrencias`.

Idempotente: a 1.ª carga (coleções vazias) insere em lote, com os índices secundários criados no fim; as
seguintes escrevem por upsert com $setOnInsert, e repetir a carga não insere nem altera nenhum documento.
Pressupostos (0 casos medidos a 2026-11-09): JSON válido; campos obrigatórios com o tipo esperado; nenhuma
chave repetida com conteúdo diferente; um só registo por produto nos metadados. Se um falhar, a carga para;
o que já foi escrito é válido e uma nova carga completa-o. Linhas idênticas repetidas ficam uma vez, com
`_ocorrencias` = nº de linhas no ficheiro (regra Q11, registada pelo ETL). As reviews dos utilizadores da lista de
supressão (RC8; `src.utils.supressao`) não são carregadas, para não voltarem numa nova carga a partir dos ficheiros.

Uso (a partir da raiz do projeto, depois de `python -m src.bootstrap.configurar_mongo`):
    python -m src.bootstrap.importar_reviews
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from src.bootstrap.configurar_mongo import preparar
from src.reviews import (FICHEIRO_PRODUTOS, FICHEIRO_REVIEWS, FICHEIROS_REVIEWS, JANELA_FIM, JANELA_INICIO,
                         MANIFESTO_REVIEWS, ConfigReviews, cliente, config_reviews, ms)
from src.config import lista_supressao_configurada
from src.utils import integridade
from src.utils.supressao import ListaSupressao
from src.utils.supressao import ler as ler_supressao

LOTE = 5000
TIPOS_REVIEW = {"user_id": str, "parent_asin": str, "timestamp": int, "rating": (int, float)}


class PressupostoFalhou(RuntimeError):
    """Um pressuposto sobre os ficheiros não se verifica: a carga para."""


class FicheiroAlterado(RuntimeError):
    """Os ficheiros não coincidem com o manifesto SHA-256: nada é carregado."""


def chave_review(r: dict) -> str:
    return f"{r['user_id']}|{r['parent_asin']}|{r['timestamp']}"


def _resumo(texto: str) -> bytes:
    return hashlib.blake2b(texto.encode("utf-8"), digest_size=16).digest()


def _registos(caminho: Path) -> Iterator[tuple[int, str, dict]]:
    with gzip.open(caminho, "rt", encoding="utf-8") as f:
        for n, linha in enumerate(f, 1):
            linha = linha.rstrip("\r\n")
            try:
                registo = json.loads(linha)
            except json.JSONDecodeError as erro:
                raise PressupostoFalhou(f"{caminho.name}, linha {n}: JSON inválido ({erro.msg})") from None
            if not isinstance(registo, dict):
                raise PressupostoFalhou(f"{caminho.name}, linha {n}: o registo não é um objeto JSON")
            yield n, linha, registo


@dataclass
class LeituraReviews:
    """Reviews da janela, sem repetidas, por ordem do ficheiro; as contagens enchem-se durante a leitura."""
    caminho: Path
    inicio_ms: int = ms(JANELA_INICIO)
    fim_ms: int = ms(JANELA_FIM)
    contagens: Counter = field(default_factory=Counter)
    repetidas: dict[str, int] = field(default_factory=dict)      # chave -> nº de linhas no ficheiro
    produtos: set[str] = field(default_factory=set)
    excluir: frozenset[str] = frozenset()                        # user_id da lista de supressão

    def __iter__(self) -> Iterator[tuple[str, dict]]:
        vistos: dict[bytes, bytes] = {}                         # resumo da chave -> resumo do conteúdo
        for n, linha, r in _registos(self.caminho):
            self.contagens["lidas"] += 1
            for campo, tipo in TIPOS_REVIEW.items():
                valor = r.get(campo)
                if not isinstance(valor, tipo) or isinstance(valor, bool) or valor == "":
                    raise PressupostoFalhou(f"{self.caminho.name}, linha {n}: campo {campo} em falta ou com "
                                            f"tipo inesperado ({valor!r})")
            if not self.inicio_ms <= r["timestamp"] < self.fim_ms:
                self.contagens["fora_da_janela"] += 1
                continue
            if r["user_id"] in self.excluir:            # contadas à parte: únicas = na janela - repetidas
                self.contagens["suprimidas"] += 1
                continue
            self.contagens["na_janela"] += 1
            chave = chave_review(r)
            hk, hc = _resumo(chave), _resumo(linha)
            anterior = vistos.get(hk)
            if anterior is not None:
                if anterior != hc:
                    raise PressupostoFalhou(f"{self.caminho.name}, linha {n}: chave {chave} repetida com "
                                            "conteúdo diferente")
                self.repetidas[chave] = self.repetidas.get(chave, 1) + 1
                self.contagens["linhas_repetidas"] += 1
                continue
            vistos[hk] = hc
            self.produtos.add(r["parent_asin"])
            self.contagens["unicas"] += 1
            yield chave, r


@dataclass
class LeituraProdutos:
    """Metadados dos produtos com reviews na janela (um registo por produto)."""
    caminho: Path
    produtos: set[str]
    contagens: Counter = field(default_factory=Counter)

    def __iter__(self) -> Iterator[tuple[str, dict]]:
        vistos: set[str] = set()
        for n, _, p in _registos(self.caminho):
            self.contagens["produtos_lidos"] += 1
            pa = p.get("parent_asin")
            if not isinstance(pa, str) or not pa:
                raise PressupostoFalhou(f"{self.caminho.name}, linha {n}: parent_asin em falta")
            if pa not in self.produtos:
                continue
            if pa in vistos:
                raise PressupostoFalhou(f"{self.caminho.name}, linha {n}: produto {pa} repetido nos metadados")
            vistos.add(pa)
            yield pa, p
        self.contagens["produtos_na_janela"] = len(vistos)
        self.contagens["produtos_sem_metadados"] = len(self.produtos - vistos)


def _escrever(colecao, ops: list, c: Counter, prefixo: str) -> None:
    if not ops:
        return
    res = colecao.bulk_write(ops, ordered=False)
    c[f"{prefixo}_inseridos"] += res.upserted_count + res.inserted_count
    c[f"{prefixo}_ja_existentes"] += res.matched_count
    c[f"{prefixo}_modificados"] += res.modified_count
    ops.clear()


def _carregar(colecao, registos, c: Counter, prefixo: str, lote: int, inserir: bool) -> None:
    """`inserir`: coleção vazia (1.ª carga) -> InsertOne, sem pesquisa prévia; senão upsert com $setOnInsert."""
    from pymongo import InsertOne, UpdateOne

    ops: list = []
    for _id, doc in registos:
        ops.append(InsertOne({"_id": _id, **doc}) if inserir
                   else UpdateOne({"_id": _id}, {"$setOnInsert": doc}, upsert=True))
        if len(ops) >= lote:
            _escrever(colecao, ops, c, prefixo)
    _escrever(colecao, ops, c, prefixo)


def importar(cfg: ConfigReviews | None = None, db=None, pasta: Path | None = None,
             manifesto: Path = MANIFESTO_REVIEWS, lote: int = LOTE, supressao: ListaSupressao | None = None) -> dict:
    """Verifica os ficheiros e carrega reviews e produtos. `db` e `pasta` permitem aos testes usar uma base
    e ficheiros temporários; `supressao`, uma lista que não a configurada em SUPRESSAO_FICHEIRO. Devolve as
    contagens da carga (também guardadas na coleção `cargas`)."""
    from pymongo import UpdateOne

    t0 = time.perf_counter()
    cfg = cfg or config_reviews()
    pasta = Path(pasta or cfg.dados_dir)
    problemas = integridade.verificar(pasta, manifesto, FICHEIROS_REVIEWS)
    if problemas:
        raise FicheiroAlterado("ficheiros diferentes do manifesto (nada foi carregado): " + "; ".join(problemas))
    esperado = integridade.ler_manifesto(manifesto)
    sha = {nome: esperado[nome][1] for nome in FICHEIROS_REVIEWS}
    if supressao is None:
        supressao = ler_supressao(lista_supressao_configurada())
    ligacao = None
    if db is None:
        ligacao = cliente(cfg, "escrita")
        db = ligacao[cfg.base]
    try:
        c: Counter = Counter()
        # 1.ª carga (coleções vazias): inserção em lote e índices secundários só no fim (padrão da Fase 1);
        # nas seguintes, upsert. Se a 1.ª carga parar a meio, a seguinte completa-a por upsert.
        inicial = db.reviews.find_one({}, {"_id": 1}) is None and db.produtos.find_one({}, {"_id": 1}) is None
        if inicial:
            for nome in db.reviews.index_information():
                if nome != "_id_":
                    db.reviews.drop_index(nome)
        c["carga_inicial"] = int(inicial)
        reviews = LeituraReviews(pasta / FICHEIRO_REVIEWS, excluir=supressao.utilizadores)
        _carregar(db.reviews, reviews, c, "reviews", lote, inserir=inicial)
        c.update(reviews.contagens)
        # nº total de linhas de cada review repetida: valor determinístico, repetir a carga não altera nada
        ops = [UpdateOne({"_id": k}, {"$set": {"_ocorrencias": n}}) for k, n in reviews.repetidas.items()]
        for i in range(0, len(ops), lote):
            _escrever(db.reviews, ops[i:i + lote], c, "ocorrencias")
        c["reviews_repetidas"] = len(reviews.repetidas)
        produtos = LeituraProdutos(pasta / FICHEIRO_PRODUTOS, reviews.produtos)
        _carregar(db.produtos, produtos, c, "produtos", lote, inserir=inicial)
        c.update(produtos.contagens)
        preparar(db)                     # (re)cria os índices secundários; idempotente
        segundos = round(time.perf_counter() - t0, 1)
        contagens = {k: int(v) for k, v in sorted(c.items())}
        db.cargas.insert_one({"janela_inicio": JANELA_INICIO.isoformat(), "janela_fim": JANELA_FIM.isoformat(),
                              "sha256": sha, "contagens": contagens, "segundos": segundos,
                              "terminada_em": datetime.now(timezone.utc)})
        return contagens | {"segundos": segundos}
    finally:
        if ligacao is not None:
            ligacao.close()


def main() -> int:
    cfg = config_reviews()
    print(f"Ficheiros em {cfg.dados_dir}; MongoDB {cfg.host}:{cfg.porta}, base {cfg.base}")
    try:
        resumo = importar(cfg)
    except (FicheiroAlterado, PressupostoFalhou) as erro:
        print(f"CARGA RECUSADA: {erro}")
        return 2
    for nome, valor in resumo.items():
        print(f"  {nome:30s} {valor:>12,}" if isinstance(valor, int) else f"  {nome:30s} {valor:>12}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
