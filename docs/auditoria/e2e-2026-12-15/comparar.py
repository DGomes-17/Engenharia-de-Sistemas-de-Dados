"""E23 (P-22): comparação, só de leitura, das bases principais com as temporárias, pelo critério registado.

Por tabela: contagem e soma de hashtext(row(colunas de negócio)::text), como em docs/auditoria/e2e/comparar.py:25.
A lista fechada das tabelas que podem diferir e a das colunas técnicas são as do registo (docs/ideias.md, P-22);
qualquer outra tabela tem de ser igual. As vistas não se comparam.

Uso: python comparar.py <.env do repositório principal> <saida.json>
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

from comum import colunas, gravar_json, ler_env, ligar_pg, tabelas

DATA = "20261215"
PARES = [("DW", "visuelle_dw", f"visuelle_dw_e2e_{DATA}"),
         ("ORIGEM", "visuelle_origem", f"visuelle_origem_e2e_{DATA}")]

# Podem diferir (17): publica-se a contagem dos dois lados; não entram no critério.
PODEM_DIFERIR = {
    "ctl.execucao", "ctl.erro", "ctl.quarentena_detecao",
    "raw.loja", "raw.produto", "raw.produto_marco", "raw.lancamento_produto_loja",
    "raw.reviews_amazon", "raw.produtos_amazon",
    "stg.compra_cliente", "stg.interesse_pesquisa", "stg.loja", "stg.opiniao_atributo", "stg.produto",
    "stg.produtos_amazon", "stg.relatorio_vendas", "stg.reposicao",
}
# Colunas técnicas (lista fechada): execucao_id em todas; as outras só nas tabelas indicadas.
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


def contar(cur, s: str, t: str) -> int:
    cur.execute(f'select count(*) from "{s}"."{t}"')
    return cur.fetchone()[0]


def soma(cur, s: str, t: str, cols: list[str]) -> tuple[int, int]:
    expr = "row(" + ", ".join(f'"{c}"' for c in cols) + ")::text"
    cur.execute(f'select count(*), coalesce(sum(hashtext({expr})::bigint), 0) from "{s}"."{t}"')
    n, h = cur.fetchone()
    return n, int(h)


def comparar_par(env, servidor: str, base_p: str, base_e: str) -> list[dict]:
    P, E = ligar_pg(env, servidor, base_p), ligar_pg(env, servidor, base_e)
    tp, te = set(tabelas(P)), set(tabelas(E))
    res = []
    for s, t in sorted(tp | te):
        nome = f"{s}.{t}"
        r = {"base": base_p, "tabela": nome}
        if nome in PODEM_DIFERIR:
            r.update(grupo="pode diferir",
                     linhas_principal=contar(P, s, t) if (s, t) in tp else None,
                     linhas_e2e=contar(E, s, t) if (s, t) in te else None)
            res.append(r)
            print(f"  (pode diferir) {nome:40s} {r['linhas_principal']!s:>10} {r['linhas_e2e']!s:>10}", flush=True)
            continue
        r["grupo"] = "tem de ser igual"
        if (s, t) not in tp or (s, t) not in te:
            r.update(igual=False, motivo="só existe na base " + ("principal" if (s, t) in tp else "temporária"))
            res.append(r)
            print(f"  DIFERE         {nome:40s} {r['motivo']}", flush=True)
            continue
        cp, ce = [c for c, _ in colunas(P, s, t)], [c for c, _ in colunas(E, s, t)]
        excl = TECNICAS_TODAS | TECNICAS.get(nome, set())
        neg = [c for c in cp if c not in excl]
        r["colunas_excluidas"] = [c for c in cp if c in excl]
        if set(cp) != set(ce):
            r.update(igual=False, motivo="colunas diferentes", so_principal=sorted(set(cp) - set(ce)),
                     so_e2e=sorted(set(ce) - set(cp)))
            res.append(r)
            print(f"  DIFERE         {nome:40s} colunas diferentes", flush=True)
            continue
        (n_p, h_p), (n_e, h_e) = soma(P, s, t, neg), soma(E, s, t, neg)
        r.update(linhas_principal=n_p, linhas_e2e=n_e, soma_hashtext_principal=h_p, soma_hashtext_e2e=h_e,
                 igual=(n_p, h_p) == (n_e, h_e))
        res.append(r)
        print(f"  {'IGUAL ' if r['igual'] else 'DIFERE'}         {nome:40s} {n_p:>10} {n_e:>10}", flush=True)
    return res


def main() -> int:
    env = ler_env(sys.argv[1])
    saida = {"inicio_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "tabelas": []}
    for servidor, bp, be in PARES:
        print(f"{bp} <-> {be}", flush=True)
        saida["tabelas"] += comparar_par(env, servidor, bp, be)
    obrig = [r for r in saida["tabelas"] if r["grupo"] == "tem de ser igual"]
    saida["resumo"] = {"tem_de_ser_iguais": len(obrig), "iguais": sum(r["igual"] for r in obrig),
                       "diferentes": [r["tabela"] for r in obrig if not r["igual"]],
                       "podem_diferir": sum(r["grupo"] == "pode diferir" for r in saida["tabelas"])}
    saida["fim_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    gravar_json(saida, sys.argv[2])
    print("resumo:", saida["resumo"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
