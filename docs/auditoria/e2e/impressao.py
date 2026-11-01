"""Impressão digital só de leitura de uma base: por tabela, nº de linhas e soma de hashtext(linha)."""
import sys, json, psycopg2
host, port, db, user, pw, out = sys.argv[1:7]
c = psycopg2.connect(host=host, port=port, dbname=db, user=user, password=pw)
c.set_session(readonly=True, autocommit=True)
cur = c.cursor()
cur.execute("select current_database(), inet_server_port()")
print("ligado a", cur.fetchone())
cur.execute("""select table_schema, table_name from information_schema.tables
 where table_type='BASE TABLE' and table_schema not in ('pg_catalog','information_schema') order by 1,2""")
res = {}
for s, t in cur.fetchall():
    cur.execute(f'select count(*), coalesce(sum(hashtext(x::text)::bigint),0) from "{s}"."{t}" x')
    n, h = cur.fetchone(); res[f"{s}.{t}"] = [n, int(h)]
json.dump(res, open(out, "w"), indent=0)
print(len(res), "tabelas")
