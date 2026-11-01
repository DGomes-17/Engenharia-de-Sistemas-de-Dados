"""Auditoria da Fase 8 — script SÓ DE LEITURA (evidência de docs/auditoria_fase8.md).
Uso: python docs/auditoria/a3_linha_a_linha.py (a partir da raiz, com o ambiente virtual ativo)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import pandas as pd
from sqlalchemy import text
from src.config import carregar_config
from src.utils.bd import criar_engine
CFG = carregar_config()
o=criar_engine(CFG.origem)
w=criar_engine(CFG.dw)
d=pd.read_sql(text("""select f.linha_id, p.produto_id, l.loja_id, f.cliente_id, f.data_hora, f.unidades_fidelizadas, f.data_key, dd.data
  from dw.fact_compra f join dw.dim_produto p using(produto_key) join dw.dim_loja l using(loja_key) join dw.dim_data dd using(data_key)"""), w)
s=pd.read_sql(text("select linha_id, produto_id, loja_id, cliente_id, data_hora, quantidade from origem.compra_cliente where data_hora < '2020-02-24'"), o)
m=d.merge(s,on="linha_id",how="outer",suffixes=("_dw","_o"),indicator=True)
print(m["_merge"].value_counts().to_dict())
b=m[m._merge=="both"]
print("diferenças de campos:", int(((b.produto_id_dw!=b.produto_id_o)|(b.loja_id_dw!=b.loja_id_o)|(b.cliente_id_dw!=b.cliente_id_o)|(b.data_hora_dw!=b.data_hora_o)|(b.unidades_fidelizadas!=b.quantidade)).sum()))
print("data_key ≠ data da compra:", int((pd.to_datetime(b.data)!=b.data_hora_dw.dt.normalize()).sum()))
print("linha só na origem:", m[m._merge=="right_only"][["linha_id","cliente_id_o","produto_id_o","data_hora_o"]].to_dict("records"))
print(pd.read_sql(text("select cliente_id, count(*), sum(unidades_fidelizadas) from dw.fact_compra where cliente_anomalo or cliente_desconhecido group by 1"), w))
