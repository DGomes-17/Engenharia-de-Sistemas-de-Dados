"""E23 (P-22): diagnóstico por linha das tabelas que diferem, só de leitura (passo 2 de «Se houver diferenças»).

Para cada tabela: as linhas que só existem numa das bases (pela chave primária ou, sem ela, pela linha inteira), as
linhas com a mesma chave e conteúdo diferente, as colunas onde diferem e, nas colunas double precision, a diferença
máxima absoluta e relativa. Usa as mesmas colunas de negócio da comparação (colunas técnicas excluídas).
Não se gravam chaves com dados pessoais (cliente_id, user_id, review_id): só contagens; as chaves de exemplo
gravam-se apenas em tabelas pequenas sem essas colunas.

Uso: python diagnostico.py <.env do repositório principal> <saida.json> <esquema.tabela> [...]
"""
from __future__ import annotations

import math
import sys
from collections import Counter

from comparar import DATA, TECNICAS, TECNICAS_TODAS
from comum import colunas, gravar_json, ler_env, ligar_pg

PESSOAIS = ("cliente", "user", "review_id")


def chave_primaria(cur, s: str, t: str) -> list[str]:
    cur.execute("""select a.attname from pg_index i
                   join pg_attribute a on a.attrelid = i.indrelid and a.attnum = any(i.indkey)
                   where i.indrelid = %s::regclass and i.indisprimary
                   order by array_position(i.indkey::int[], a.attnum::int)""", (f'"{s}"."{t}"',))
    return [c for (c,) in cur.fetchall()]


def ler(cur, s, t, chave, neg, dbl):
    sel = [f'"{c}"::text' for c in chave] + [f'hashtext("{c}"::text)' for c in neg] + [f'"{c}"' for c in dbl]
    cur.execute(f'select {", ".join(sel)} from "{s}"."{t}"')
    k, n = len(chave), len(neg)
    return {tuple(r[:k]): (r[k:k + n], r[k + n:]) for r in cur.fetchall()}


def diagnosticar(env, nome: str) -> dict:
    s, t = nome.split(".", 1)
    servidor, bp, be = (("ORIGEM", "visuelle_origem", f"visuelle_origem_e2e_{DATA}") if s == "origem"
                        else ("DW", "visuelle_dw", f"visuelle_dw_e2e_{DATA}"))
    P, E = ligar_pg(env, servidor, bp), ligar_pg(env, servidor, be)
    cols = colunas(P, s, t)
    excl = TECNICAS_TODAS | TECNICAS.get(nome, set())
    neg = [c for c, _ in cols if c not in excl]
    dbl = [c for c, tipo in cols if c not in excl and tipo == "double precision"]
    chave = [c for c in chave_primaria(P, s, t) if c not in excl]
    pessoal = any(p in c for c in neg for p in PESSOAIS)
    r = {"tabela": nome, "chave": chave or "(linha inteira)", "colunas_negocio": neg}
    if not chave:
        expr = "row(" + ", ".join(f'"{c}"' for c in neg) + ")::text"
        cp, ce = Counter(), Counter()
        for cur, cnt in ((P, cp), (E, ce)):
            cur.execute(f'select hashtext({expr}) from "{s}"."{t}"')
            cnt.update(h for (h,) in cur.fetchall())
        r.update(linhas_so_principal=sum((cp - ce).values()), linhas_so_e2e=sum((ce - cp).values()))
        return r
    a, b = ler(P, s, t, chave, neg, dbl), ler(E, s, t, chave, neg, dbl)
    so_p, so_e = sorted(set(a) - set(b)), sorted(set(b) - set(a))
    comuns = set(a) & set(b)
    mudadas = [k for k in comuns if a[k][0] != b[k][0]]
    por_coluna = Counter()
    for k in mudadas:
        for c, x, y in zip(neg, a[k][0], b[k][0]):
            if x != y:
                por_coluna[c] += 1
    difs = {}
    for i, c in enumerate(dbl):
        m_abs = m_rel = 0.0
        n_dif = 0
        for k in comuns:
            x, y = a[k][1][i], b[k][1][i]
            if x is None or y is None:
                if (x is None) != (y is None):
                    n_dif += 1
                    m_abs = math.inf
                continue
            if x != y:
                n_dif += 1
                d = abs(x - y)
                m_abs = max(m_abs, d)
                m_rel = max(m_rel, d / max(abs(x), abs(y)))
        difs[c] = {"linhas_diferentes": n_dif, "dif_max_absoluta": m_abs, "dif_max_relativa": m_rel}
    r.update(linhas_principal=len(a), linhas_e2e=len(b), linhas_so_principal=len(so_p), linhas_so_e2e=len(so_e),
             linhas_mesma_chave_conteudo_diferente=len(mudadas), colunas_com_diferencas=dict(por_coluna),
             double_precision=difs)
    if not pessoal and not any(p in c for c in chave for p in PESSOAIS):
        r.update(exemplos_so_principal=[list(k) for k in so_p[:20]], exemplos_so_e2e=[list(k) for k in so_e[:20]],
                 exemplos_conteudo_diferente=[list(k) for k in sorted(mudadas)[:20]])
    return r


def main() -> int:
    env = ler_env(sys.argv[1])
    res = []
    for nome in sys.argv[3:]:
        res.append(diagnosticar(env, nome))
        print({k: v for k, v in res[-1].items() if not k.startswith("exemplos") and k != "colunas_negocio"},
              flush=True)
    gravar_json(res, sys.argv[2])
    return 0


if __name__ == "__main__":
    sys.exit(main())
