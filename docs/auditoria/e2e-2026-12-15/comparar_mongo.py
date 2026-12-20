"""E23 (P-22): comparação, só de leitura, da base MongoDB principal com a temporária.

Por coleção: contagem e SHA-256 dos documentos em JSON canónico (chaves ordenadas), por ordem de _id.
`reviews` e `produtos` têm de ser iguais; `cargas` pode diferir (um documento por carga, com a hora).
Não se imprime nenhum _id (as chaves das reviews levam o user_id).

Uso: python comparar_mongo.py <.env do repositório principal> <.env do clone> <saida.json>
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

from comum import gravar_json, impressao_colecao, ler_env, ligar_mongo

PRINCIPAL, TEMPORARIA = "reviews_amazon", "reviews_amazon_e2e"
TEM_DE_SER_IGUAIS = ("reviews", "produtos")
PODE_DIFERIR = ("cargas",)


def main() -> int:
    env_p, env_e = ler_env(sys.argv[1]), ler_env(sys.argv[2])
    cp, dp = ligar_mongo(env_p, PRINCIPAL)
    ce, de = ligar_mongo(env_e, TEMPORARIA)
    assert dp.name == PRINCIPAL and de.name == TEMPORARIA
    saida = {"inicio_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "colecoes": []}
    nomes = sorted(set(dp.list_collection_names()) | set(de.list_collection_names()))
    for nome in nomes:
        r = {"colecao": nome}
        if nome in PODE_DIFERIR:
            r.update(grupo="pode diferir", docs_principal=dp[nome].count_documents({}),
                     docs_e2e=de[nome].count_documents({}))
        else:
            (n_p, h_p), (n_e, h_e) = impressao_colecao(dp, nome), impressao_colecao(de, nome)
            r.update(grupo="tem de ser igual", docs_principal=n_p, docs_e2e=n_e, sha256_principal=h_p,
                     sha256_e2e=h_e, igual=(n_p, h_p) == (n_e, h_e))
        saida["colecoes"].append(r)
        print(r["grupo"], nome, r["docs_principal"], r["docs_e2e"], r.get("igual", ""), flush=True)
    faltam = [n for n in TEM_DE_SER_IGUAIS if n not in nomes]
    saida["resumo"] = {"tem_de_ser_iguais": len(TEM_DE_SER_IGUAIS),
                       "iguais": sum(1 for r in saida["colecoes"] if r.get("igual")),
                       "em_falta": faltam}
    saida["fim_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cp.close()
    ce.close()
    gravar_json(saida, sys.argv[3])
    print("resumo:", saida["resumo"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
