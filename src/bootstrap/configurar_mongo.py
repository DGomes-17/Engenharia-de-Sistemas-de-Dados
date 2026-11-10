"""Fase 9 — prepara o MongoDB das reviews (ADR-0019): utilizadores, coleções e índices. Idempotente.

Corre com o administrador criado pelo contentor no 1.º arranque (MONGO_ROOT_*) e cria ou atualiza:
  * `reviews_carga`   — readWrite na base das reviews (só o carregador escreve);
  * `reviews_leitura` — read na mesma base (ETL e verificador, como o RO3 na origem relacional);
  * coleções `reviews`, `produtos` e `cargas`; índices em reviews.timestamp e reviews.parent_asin.

Uso (a partir da raiz do projeto, com o serviço mongo_reviews a correr):
    python -m src.bootstrap.configurar_mongo
"""
from __future__ import annotations

import sys

from src.reviews import ConfigReviews, cliente, config_reviews

COLECOES = ("reviews", "produtos", "cargas")
INDICES = {"reviews": (("timestamp", "ix_timestamp"), ("parent_asin", "ix_parent_asin"))}


def _utilizador(db, nome: str, palavra_passe: str, papel: str) -> str:
    papeis = [{"role": papel, "db": db.name}]
    if db.command("usersInfo", nome)["users"]:
        db.command("updateUser", nome, pwd=palavra_passe, roles=papeis)
        return "atualizado"
    db.command("createUser", nome, pwd=palavra_passe, roles=papeis)
    return "criado"


def preparar(db) -> dict[str, str]:
    """Coleções e índices (também usado pelos testes numa base temporária). Não apaga nada."""
    estado = {}
    existentes = set(db.list_collection_names())
    for nome in COLECOES:
        if nome not in existentes:
            db.create_collection(nome)
        estado[f"colecao.{nome}"] = "existente" if nome in existentes else "criada"
    for colecao, indices in INDICES.items():
        for campo, nome in indices:
            db[colecao].create_index(campo, name=nome)
            estado[f"indice.{colecao}.{campo}"] = nome
    return estado


def configurar(cfg: ConfigReviews | None = None) -> dict[str, str]:
    cfg = cfg or config_reviews()
    with cliente(cfg, "root") as c:
        db = c[cfg.base]
        estado = {cfg.escrita[0]: _utilizador(db, *cfg.escrita, "readWrite"),
                  cfg.leitura[0]: _utilizador(db, *cfg.leitura, "read")}
        estado.update(preparar(db))
    return estado


def main() -> int:
    cfg = config_reviews()
    print(f"MongoDB {cfg.host}:{cfg.porta}, base {cfg.base}")
    for nome, valor in configurar(cfg).items():
        print(f"  {nome:35s} {valor}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
