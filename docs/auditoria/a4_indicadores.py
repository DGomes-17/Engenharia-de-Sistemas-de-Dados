"""Auditoria da Fase 8 — script SÓ DE LEITURA (evidência de docs/auditoria_fase8.md).
Uso: python docs/auditoria/a4_indicadores.py (a partir da raiz, com o ambiente virtual ativo)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
"""Recalcula de forma independente (SQL direto sobre fact_compra/fact_reposicao, sem usar ml.painel nem o código da Fase 5)."""
import pandas as pd, numpy as np
from sqlalchemy import text
from src.config import carregar_config
from src.utils.bd import criar_engine
CFG = carregar_config()
w=criar_engine(CFG.dw)
REF="2020-02-24"
sql=f"""
WITH pr AS (SELECT produto_key, loja_key, min(d.data) p0 FROM dw.fact_reposicao f JOIN dw.dim_data d USING(data_key)
            WHERE d.data + 7 <= DATE '{REF}' GROUP BY 1,2),
ativo AS (SELECT produto_key, loja_key, p0 + 7 + 7*k AS semana FROM pr, generate_series(0,11) k WHERE p0 + 7 + 7*k + 7 <= DATE '{REF}'),
v AS (SELECT produto_key, loja_key, date_trunc('week', data_hora)::date semana, sum(unidades_fidelizadas) u
      FROM dw.fact_compra WHERE NOT cliente_anomalo AND data_hora < DATE '{REF}' GROUP BY 1,2,3),
pa AS (SELECT a.produto_key, a.loja_key, a.semana, coalesce(v.u,0) u FROM ativo a LEFT JOIN v USING (produto_key, loja_key, semana)),
attr AS (SELECT produto_key, unnest(array[categoria_key, cor_key, tecido_key]) atributo_key FROM dw.dim_produto)
SELECT t.atributo_key, pa.semana, count(*) pares, sum(u) unidades FROM pa JOIN attr t USING (produto_key)
WHERE t.atributo_key > 0 GROUP BY 1,2"""
ind=pd.read_sql(text(sql), w)
dw=pd.read_sql(text("""SELECT t.atributo_key, d.data semana, t.pares_ativos, t.unidades_fidelizadas_ativas, t.intensidade,
   t.crescimento_homologo, t.zscore_anomalia, t.alerta, t.momentum_14d FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING(data_key)"""), w)
ind["semana"]=pd.to_datetime(ind.semana); dw["semana"]=pd.to_datetime(dw.semana)
m=dw.merge(ind,on=["atributo_key","semana"],how="left")
print("linhas DW:",len(dw)," com pares>0 recalculadas:", m.pares.notna().sum())
mm=m[m.pares.notna()]
print("pares diferentes:", int((mm.pares!=mm.pares_ativos).sum()), " unidades diferentes:", int((mm.unidades!=mm.unidades_fidelizadas_ativas).sum()))
print("linhas do DW sem pares no recálculo (devem ter 0 pares):", int((m.pares.isna() & (m.pares_ativos>0)).sum()))
# intensidade, crescimento, z
res=[]
for k,g in m.sort_values("semana").groupby("atributo_key"):
    g=g.set_index("semana").reindex(pd.date_range(g.semana.min(), g.semana.max(), freq="7D"))
    p=g.pares.fillna(0); u=g.unidades.fillna(0)
    i=(u/p).where(p>=30); y=np.log(i+0.05); c=y-y.shift(52)
    z=pd.Series(np.nan,index=c.index)
    for j in range(len(c)):
        h=c.iloc[max(0,j-52):j].dropna()
        if len(h)>=26 and not np.isnan(c.iloc[j]):
            med=h.median(); mad=1.4826*(h-med).abs().median()
            if mad>0: z.iloc[j]=(c.iloc[j]-med)/mad
    res.append(pd.DataFrame({"atributo_key":k,"semana":c.index,"i2":i.values,"c2":c.values,"z2":z.values}))
r=pd.concat(res).merge(dw,on=["atributo_key","semana"])
def dif(a,b): 
    both=r[a].notna()&r[b].notna(); return int((r[a].isna()!=r[b].isna()).sum()), float((r.loc[both,a]-r.loc[both,b]).abs().max())
print("intensidade (nulos diferentes, dif máx):", dif("i2","intensidade"))
print("crescimento:", dif("c2","crescimento_homologo"))
print("z-score:", dif("z2","zscore_anomalia"))
al=np.where(r.z2>=3,"subida_anomala",np.where(r.z2<=-3,"queda_anomala","normal")); al=pd.Series(al).where(r.z2.notna().values)
print("alertas diferentes:", int((al.fillna("x").values!=r.alerta.fillna("x").values).sum()), "| subidas/quedas DW:", (r.alerta=="subida_anomala").sum(), (r.alerta=="queda_anomala").sum())
# momentum (amostra: 6 atributos), independente: talões de todos os pares em [t-14,t) / média de pares ativos das 2 semanas anteriores
d=pd.read_sql(text(f"""SELECT a.atributo_key, f.data_hora::date dia, sum(unidades_fidelizadas) u FROM dw.fact_compra f JOIN dw.dim_produto p USING(produto_key)
  JOIN dw.dim_atributo a ON a.atributo_key IN (p.categoria_key,p.cor_key,p.tecido_key) WHERE a.atributo_key>0 AND NOT cliente_anomalo AND data_hora < DATE '{REF}'
  AND a.atributo_key IN (SELECT atributo_key FROM dw.dim_atributo WHERE atributo_key>0 ORDER BY atributo_key LIMIT 96) GROUP BY 1,2"""), w)
d["dia"]=pd.to_datetime(d.dia)
inicio=d.dia.min(); errs=[]
for k,g in m.groupby("atributo_key"):
    s=d[d.atributo_key==k].set_index("dia").u.reindex(pd.date_range(inicio, pd.Timestamp(REF)-pd.Timedelta(days=1)), fill_value=0)
    pares=g.set_index("semana").pares.fillna(0)
    def taxa(f,n):
        if f-pd.Timedelta(days=n) < inicio or f-pd.Timedelta(days=1) > s.index[-1]: return np.nan
        tot=s.loc[f-pd.Timedelta(days=n): f-pd.Timedelta(days=1)].sum()
        pm=np.mean([pares.get(f-pd.Timedelta(days=7*q),0) for q in range(1,n//7+1)])
        return np.log(tot/pm+0.05) if pm>=30 else np.nan
    for _,row in g.dropna(subset=["momentum_14d"]).sample(min(15,g.momentum_14d.notna().sum()),random_state=1).iterrows():
        f=row.semana+pd.Timedelta(days=7)
        mm_=taxa(f,14)-taxa(f-pd.Timedelta(days=364),14)
        errs.append(abs(mm_-row.momentum_14d))
print("momentum (amostra", len(errs), "linhas): dif máx", np.nanmax(errs), "nulos", int(np.isnan(errs).sum()))
