"""Auditoria da Fase 8 — script SÓ DE LEITURA (evidência de docs/auditoria_fase8.md).
Uso: python docs/auditoria/a2_origem_dw.py (a partir da raiz, com o ambiente virtual ativo)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import pandas as pd
from sqlalchemy import text
from src.config import carregar_config
from src.utils.bd import criar_engine
CFG = carregar_config()
o=criar_engine(CFG.origem)
w=criar_engine(CFG.dw)
def v(e,s): 
    with e.connect() as c: return c.execute(text(s)).one()
R=[]
def chk(n,a,b): R.append((a==b,n,a,b))
REF="'2020-02-24'"
# talões
a=v(o,f"select count(*), sum(quantidade) from origem.compra_cliente where data_hora < {REF}")
dup=v(o,f"""select coalesce(sum(n-1),0), coalesce(sum((n-1)*q),0) from (select count(*) n, max(quantidade) q from origem.compra_cliente where data_hora < {REF}
          group by cliente_id, loja_id, produto_id, data_hora, quantidade having count(*)>1) x""")
b=v(w,"select count(*), sum(unidades_fidelizadas), count(*) filter (where fora_periodo), count(*) filter (where cliente_anomalo), sum(unidades_fidelizadas) filter (where cliente_anomalo), count(*) filter (where cliente_desconhecido) from dw.fact_compra")
q3=v(w,"select count(*) from ctl.quarentena where regra='Q03'")
print("talões origem <ref:",a,"duplicados exatos (linhas extra, unid.):",dup,"DW:",b,"Q03 problemas:",q3)
chk("talões: DW = origem<ref − duplicados exatos (linhas)", a[0]-dup[0], b[0]); chk("talões: unidades", a[1]-dup[1], b[1])
chk("talões: nenhuma linha >= ref", 0, v(w,f"select count(*) from dw.fact_compra where data_hora >= {REF}")[0])
chk("talões: nenhum duplicado exato no DW", 0, v(w,"select count(*)-count(distinct (cliente_id,loja_key,produto_key,data_hora,unidades_fidelizadas)) from dw.fact_compra")[0])
# relatório
a=v(o,f"select count(*), sum(unidades), sum(greatest(unidades,0)), count(*) filter (where unidades<0) from origem.venda_semanal_relatorio where semana_inicio + 7 <= {REF}")
b=v(w,"select count(*), sum(unidades_reportadas), sum(unidades_reportadas_validas), count(*) filter (where unidades_negativas), count(*) filter (where desconto_em_falta) from dw.fact_relatorio_vendas")
print("relatório origem:",a,"DW:",b); chk("relatório: linhas", a[0], b[0]); chk("relatório: unidades", a[1], b[1]); chk("relatório: unidades válidas", a[2], b[2]); chk("relatório: negativos", a[3], b[3])
a=v(o,f"select count(*) from origem.desconto_semanal d where semana_inicio+7 <= {REF} and desconto is null"); chk("relatório: descontos em falta", a[0], b[4])
# reposições
a=v(o,f"select count(*), sum(quantidade), count(distinct (produto_id,loja_id,semana_inicio)) from origem.reposicao where semana_inicio + 7 <= {REF}")
b=v(w,"select count(*), sum(unidades_repostas), sum(n_linhas_origem), count(*) filter (where chave_duplicada) from dw.fact_reposicao")
print("reposições origem:",a,"DW:",b); chk("reposições: chaves", a[2], b[0]); chk("reposições: unidades", a[1], b[1]); chk("reposições: linhas de origem", a[0], b[2])
# dimensões
chk("produtos", v(o,"select count(*) from origem.produto")[0], v(w,"select count(*) from dw.dim_produto where produto_key>0")[0])
chk("lojas", v(o,"select count(*) from origem.loja")[0], v(w,"select count(*) from dw.dim_loja where loja_key>0")[0])
print(pd.read_sql(text("select regra, fonte, count(*) from ctl.quarentena group by 1,2 order by 1"), w).to_string())
print(pd.read_sql(text("select fonte, ultima_data_negocio, data_referencia from ctl.watermark order by 1"), w).to_string())
for ok,n,x,y in R: print("OK   " if ok else "FALHA", n, "|", x, "|", y)
