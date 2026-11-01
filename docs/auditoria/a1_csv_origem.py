"""Auditoria da Fase 8 — script SÓ DE LEITURA (evidência de docs/auditoria_fase8.md).
Uso: python docs/auditoria/a1_csv_origem.py (a partir da raiz, com o ambiente virtual ativo)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import pandas as pd, numpy as np, datetime as dt
from sqlalchemy import text
from src.config import carregar_config
from src.utils.bd import criar_engine
CFG = carregar_config()
D=str(CFG.dados_origem_dir) + "/"
e=criar_engine(CFG.origem)
q=lambda s: pd.read_sql(text(s), e)
R=[]
def chk(nome, csv, db):
    ok = (csv==db) if not isinstance(csv,float) else abs(csv-db)<1e-6*max(1,abs(csv))
    R.append((ok,nome,csv,db))
cd=pd.read_csv(D+"customer_data.csv", parse_dates=["data"])
o=q("select count(*) n, sum(quantidade) u, count(distinct cliente_id) c, count(distinct produto_id) p, count(distinct loja_id) l, min(data_hora) mi, max(data_hora) ma from origem.compra_cliente").iloc[0]
chk("talões: linhas", len(cd), o.n); chk("talões: unidades", int(cd.qty.sum()), int(o.u)); chk("talões: clientes", cd.customer.nunique(), o.c)
chk("talões: produtos", cd.external_code.nunique(), o.p); chk("talões: lojas", cd.retail.nunique(), o.l)
chk("talões: data mín", cd.data.min(), o.mi); chk("talões: data máx", cd.data.max(), o.ma)
a=cd.groupby(["external_code","retail",cd.data.dt.date]).qty.agg(["sum","count"]).reset_index()
b=q("select produto_id external_code, loja_id retail, data_hora::date data, sum(quantidade) s, count(*) c from origem.compra_cliente group by 1,2,3")
a.columns=["external_code","retail","data","sum","count"]; a["data"]=pd.to_datetime(a["data"]); b["data"]=pd.to_datetime(b["data"])
m=a.merge(b,on=["external_code","retail","data"],how="outer")
chk("talões: produto×loja×dia idênticos (diferenças)", 0, int(((m["sum"]!=m["s"])|(m["count"]!=m["c"])).sum()))
s=pd.read_csv(D+"sales.csv")
o=q("select count(*) n from origem.lancamento_produto_loja").iloc[0]; chk("relatório: pares", len(s), o.n)
sem=[str(i) for i in range(12)]
v=q("select semana_ciclo, sum(unidades) u, count(*) n, sum(case when unidades<0 then 1 else 0 end) neg from origem.venda_semanal_relatorio group by 1 order by 1")
chk("relatório: unidades por semana do ciclo", [int(s[c].sum()) for c in sem], [int(x) for x in v.u]); chk("relatório: linhas", 12*len(s), int(v.n.sum()))
chk("relatório: valores negativos", int((s[sem]<0).sum().sum()), int(v.neg.sum()))
chk("relatório: valores não inteiros", 0, int((s[sem]%1!=0).sum().sum()))
l=q("select produto_id, loja_id, data_lancamento, preco_normalizado, total_reposto_reportado, indice_origem from origem.lancamento_produto_loja")
mm=s.merge(l,left_on=["external_code","retail"],right_on=["produto_id","loja_id"])
chk("relatório: release_date = data_lancamento", len(s), int((pd.to_datetime(mm.release_date).dt.date==mm.data_lancamento).sum()))
chk("relatório: restock = total_reposto_reportado", len(s), int((mm.restock==mm.total_reposto_reportado).sum()))
chk("relatório: semana_inicio = release + 7k", 0, int(q("""select count(*) from origem.venda_semanal_relatorio v join origem.lancamento_produto_loja l using(produto_id,loja_id)
     where v.semana_inicio <> l.data_lancamento + 7*v.semana_ciclo""").iloc[0,0]))
p=pd.read_csv(D+"price_discount_series.csv")
mp=p.merge(l,left_on=["external_code","retail"],right_on=["produto_id","loja_id"])
chk("preço: pares = pares do relatório", len(p), len(mp))
chk("preço = preco_normalizado (dif. máx.)", 0.0, float((mp.price-mp.preco_normalizado).abs().max()))
d=q("select count(*) n, count(desconto) nn, sum(desconto) s from origem.desconto_semanal").iloc[0]
chk("descontos: linhas", 12*len(p), int(d.n)); chk("descontos: não nulos", int(p[sem].notna().sum().sum()), int(d.nn))
chk("descontos: soma", float(p[sem].sum().sum()), float(d.s))
r=pd.read_csv(D+"restocks.csv")
o=q("select count(*) n, sum(quantidade) u, count(distinct (produto_id,loja_id)) pares from origem.reposicao").iloc[0]
chk("reposições: linhas", len(r), o.n); chk("reposições: unidades", int(r.qty.sum()), int(o.u))
chk("reposições: pares", len(r.groupby(["external_code","retail"])), int(o.pares))
chk("reposições: chaves (produto,loja,ano,semana) repetidas", int(r.duplicated(["external_code","retail","year","week"]).sum()),
    int(q("select count(*)-count(distinct (produto_id,loja_id,ano_iso,semana_iso)) from origem.reposicao").iloc[0,0]))
chk("reposições: semana_inicio = segunda-feira ISO", 0, int(q("""select count(*) from origem.reposicao
     where semana_inicio <> to_date(ano_iso::text||'-'||lpad(semana_iso::text,2,'0')||'-1','IYYY-IW-ID')""").iloc[0,0]))
prods=set(cd.external_code)|set(s.external_code)|set(p.external_code)|set(r.external_code)
chk("produtos: união dos ficheiros", len(prods), int(q("select count(*) from origem.produto").iloc[0,0]))
chk("produtos com atributos = produtos do relatório", s.external_code.nunique(), int(q("select count(*) from origem.produto where atributos_conhecidos").iloc[0,0]))
attr=s.drop_duplicates("external_code")[["external_code","season","category","color","fabric"]]
pp=q("select produto_id, estacao, categoria, cor, tecido from origem.produto where atributos_conhecidos").merge(attr,left_on="produto_id",right_on="external_code")
chk("produtos: atributos iguais ao CSV", len(attr), int(((pp.estacao==pp.season)&(pp.categoria==pp.category)&(pp.cor==pp.color)&(pp.tecido==pp.fabric)).sum()))
chk("produtos: atributos consistentes no sales.csv (1 por produto)", len(attr), len(s.drop_duplicates(["external_code","season","category","color","fabric"])))
lojas=set(cd.retail)|set(s.retail)|set(p.retail)|set(r.retail)
chk("lojas: união", len(lojas), int(q("select count(*) from origem.loja").iloc[0,0]))
chk("clientes", cd.customer.nunique(), int(q("select count(*) from origem.cliente").iloc[0,0]))
g=pd.read_csv(D+"vis2_gtrends_data.csv"); chk("GT: semanas × termos (CSV)", (220,96), (len(g), g.shape[1]-1))
imp=q("select ficheiro, sha256, bytes, linhas_csv from origem.importacao order by 1"); print(imp.to_string())
for ok,n,a_,b_ in R: print(("OK   " if ok else "FALHA"), n, "| CSV:", a_, "| origem:", b_)
