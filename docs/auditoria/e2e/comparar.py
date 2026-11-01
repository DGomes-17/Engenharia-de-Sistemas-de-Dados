"""Compara (só leitura) duas bases: por tabela, nº de linhas e soma de hashtext das colunas de negócio.
Exclui colunas técnicas de execução (ids de execução, datas de registo, nome da cópia de aterragem)."""
import sys, re, json, psycopg2
port, db_a, db_b, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
TEC = re.compile(r"^(execucao_id|ultima_execucao_id|atualizado_em|criado_em|ultima_detecao_em|detetado_em|ocorrido_em|recebido_em|aplicado_em|copia_landing|importado_em|inicio|fim)$")
def ligar(db):
    c = psycopg2.connect(host="localhost", port=port, dbname=db, user="postgres"); c.set_session(readonly=True, autocommit=True); return c.cursor()
A, B = ligar(db_a), ligar(db_b)
for cur, db in [(A, db_a), (B, db_b)]:
    cur.execute("select current_database(), inet_server_port(), current_setting('transaction_read_only')"); r = cur.fetchone()
    assert r[0] == db, r; print("ligado (só leitura):", r)
q = """select table_schema, table_name from information_schema.tables where table_type='BASE TABLE'
       and table_schema not in ('pg_catalog','information_schema') order by 1,2"""
A.execute(q); ta = A.fetchall(); B.execute(q); tb = B.fetchall()
print("tabelas só numa base:", sorted(set(ta) ^ set(tb)))
res = []
for s, t in ta:
    if (s, t) not in tb: continue
    A.execute("select column_name from information_schema.columns where table_schema=%s and table_name=%s order by ordinal_position", (s, t))
    cols = [c for (c,) in A.fetchall()]
    neg = [c for c in cols if not TEC.match(c)]
    expr = "row(" + ",".join(f'"{c}"' for c in neg) + ")::text"
    vals = []
    for cur in (A, B):
        cur.execute(f'select count(*), coalesce(sum(hashtext({expr})::bigint),0) from "{s}"."{t}"'); vals.append(cur.fetchone())
    ok = vals[0] == vals[1]
    res.append(dict(tabela=f"{s}.{t}", linhas_a=vals[0][0], linhas_b=vals[1][0], linhas_iguais=vals[0][0]==vals[1][0], conteudo_igual=ok,
                    excluidas=[c for c in cols if TEC.match(c)]))
    print(f"{'IGUAL ' if ok else 'DIFERE'} {s}.{t:32s} {vals[0][0]:>10} {vals[1][0]:>10}  excl={res[-1]['excluidas']}")
json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
