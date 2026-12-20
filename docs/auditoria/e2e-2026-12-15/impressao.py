"""E23 (P-22): impressão digital das bases principais, só de leitura.

PostgreSQL (visuelle_origem, visuelle_dw e visuelle_dw_demo_inst): por tabela, contagem e soma de hashtext da linha
inteira. MongoDB (reviews_amazon): por coleção, contagem e SHA-256 dos documentos em JSON canónico, por _id.
O metabase_app fica de fora (o Metabase escreve nela sozinho).

Uso: python impressao.py <.env do repositório principal> <saida.json>
"""
from __future__ import annotations

import sys
import time
from datetime import datetime, timezone

from comum import gravar_json, impressao_colecao, ler_env, ligar_mongo, ligar_pg, tabelas

ALVOS = [("ORIGEM", "visuelle_origem"), ("DW", "visuelle_dw"), ("DW", "visuelle_dw_demo_inst")]


def main() -> int:
    env = ler_env(sys.argv[1])
    saida = {"inicio_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "postgres": {}, "mongo": {}}
    for servidor, base in ALVOS:
        t0 = time.perf_counter()
        cur = ligar_pg(env, servidor, base)
        res = {}
        for s, t in tabelas(cur):
            cur.execute(f'select count(*), coalesce(sum(hashtext(x::text)::bigint), 0) from "{s}"."{t}" x')
            n, h = cur.fetchone()
            res[f"{s}.{t}"] = [n, int(h)]
        cur.connection.close()
        saida["postgres"][base] = res
        print(f"{base}: {len(res)} tabelas ({time.perf_counter() - t0:.0f} s)", flush=True)
    t0 = time.perf_counter()
    cli, db = ligar_mongo(env, "reviews_amazon")
    for nome in sorted(db.list_collection_names()):
        n, h = impressao_colecao(db, nome)
        saida["mongo"][nome] = [n, h]
    cli.close()
    print(f"reviews_amazon: {len(saida['mongo'])} coleções ({time.perf_counter() - t0:.0f} s)", flush=True)
    saida["fim_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    gravar_json(saida, sys.argv[2])
    return 0


if __name__ == "__main__":
    sys.exit(main())
