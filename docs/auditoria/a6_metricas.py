"""Auditoria da Fase 8 — script SÓ DE LEITURA (evidência de docs/auditoria_fase8.md).
Uso: python docs/auditoria/a6_metricas.py (a partir da raiz, com o ambiente virtual ativo)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import pandas as pd, numpy as np
from scipy.stats import spearmanr
from sqlalchemy import text
from src.config import carregar_config
from src.utils.bd import criar_engine
CFG = carregar_config()
w=criar_engine(CFG.dw)
q=lambda s: pd.read_sql(text(s), w)
# nível produto
f=q("""select m.codigo, c.data corte, f.valor_previsto yh, f.valor_real y from dw.fact_previsao f join dw.dim_modelo m using(modelo_key)
 join dw.dim_data c on c.data_key=f.data_corte_treino_key where m.nivel='produto' and f.valor_real is not null""")
r=[]
for (cod,c),g in f.groupby(["codigo","corte"]):
    r.append(dict(modelo_codigo=cod, data_corte=c, wape=np.abs(g.y-g.yh).sum()/g.y.sum(), sp=spearmanr(g.y,g.yh)[0]))
r=pd.DataFrame(r); a=q("select modelo_codigo, data_corte, wape, spearman from ml.avaliacao_deteccao where variante='oficial'")
r["data_corte"]=pd.to_datetime(r.data_corte); a["data_corte"]=pd.to_datetime(a.data_corte)
m=r.merge(a,on=["modelo_codigo","data_corte"]); print("produto: cortes", len(m), "dif máx WAPE", (m.wape_x-m.wape_y).abs().max(), "Spearman", (m.sp-m.spearman).abs().max())
# nível atributo: B0 = y da mesma semana 52 semanas antes; y = log(intensidade+0,05)
p=q("""select a.tipo, m.codigo, f.atributo_key, f.horizonte_semanas h, o.data origem, al.data alvo, f.valor_previsto, f.valor_real
 from dw.fact_previsao f join dw.dim_modelo m using(modelo_key) join dw.dim_atributo a using(atributo_key)
 join dw.dim_data o on o.data_key=f.data_origem_key join dw.dim_data al on al.data_key=f.data_alvo_inicio_key where m.nivel<>'produto'""")
t=q("select t.atributo_key, d.data semana, ln(t.intensidade+0.05) y from dw.fact_tendencia_atributo t join dw.dim_data d using(data_key)")
p["alvo"]=pd.to_datetime(p.alvo); p["origem"]=pd.to_datetime(p.origem); t["semana"]=pd.to_datetime(t.semana)
b0=p[p.codigo=="A_B0_PURO"].copy(); b0["s52"]=b0.alvo-pd.Timedelta(weeks=52)
b0=b0.merge(t.rename(columns={"semana":"s52","y":"y52"}),on=["atributo_key","s52"],how="left")
print("B0 = y[alvo−52] (dif máx):", (b0.valor_previsto-b0.y52).abs().max(), " semana −52 anterior à origem:", bool((b0.s52<b0.origem).all()))
# MAE / ganho / IC: recalcular para categoria h=1 2019
from numpy.random import default_rng
c=q("select * from ml.comparacao_atributo"); 
p["periodo"]=np.where(p.origem<=pd.Timestamp("2019-12-16"),"2019","2019-12-23_a_2020-02"); p["e"]=(p.valor_previsto-p.valor_real).abs()
k=["tipo","h","periodo","atributo_key","origem"]
pb=p[p.codigo=="A_B0_PURO"].set_index(k).e.rename("e0")
pp=p.join(pb,on=k)
g=pp.groupby(["tipo","h","periodo","codigo"]).agg(mae=("e","mean"),mae0=("e0","mean"),n=("e","size")).reset_index()
g["ganho"]=1-g.mae/g.mae0
mm=g.merge(c,left_on=["tipo","h","periodo","codigo"],right_on=["tipo","horizonte","periodo","modelo_codigo"])
print("atributo: comparações", len(mm), "dif máx MAE", (mm.mae_x-mm.mae_y).abs().max(), "ganho", (mm.ganho-mm.ganho_vs_b0_puro).abs().max(), "n", int((mm.n_x!=mm.n_y).sum()))
# IC: bootstrap independente (blocos de 28 dias de origens, 2000 réplicas, semente diferente)
rng=default_rng(123)
x=pp[(pp.tipo=="categoria")&(pp.h==1)&(pp.periodo=="2019")&(pp.codigo=="A_MOMENTUM")]
bl=((x.origem-x.origem.min()).dt.days//28).to_numpy(); ub=np.unique(bl); pos={u:np.flatnonzero(bl==u) for u in ub}
e,e0=x.e.to_numpy(),x.e0.to_numpy(); gs=[]
for _ in range(2000):
    idx=np.concatenate([pos[u] for u in rng.choice(ub,len(ub))]); gs.append(1-e[idx].mean()/e0[idx].mean())
print("IC momentum categoria h=1 (2000 réplicas, outra semente):", np.round(np.percentile(gs,[2.5,97.5]),3), "| DW:", c[(c.tipo=="categoria")&(c.horizonte==1)&(c.periodo=="2019")&(c.modelo_codigo=="A_MOMENTUM")][["ic95_inf","ic95_sup"]].round(3).values)
# blocos no período 2020
for h in (1,4,8):
    x=pp[(pp.periodo!="2019")&(pp.h==h)]; print("período 2020, h",h,": origens", x.origem.nunique(), "blocos de 28 dias", ((x.origem-x.origem.min()).dt.days//28).nunique())
# corte das regressões
p2=q("""select m.codigo, o.data origem, ct.data corte from dw.fact_previsao f join dw.dim_modelo m using(modelo_key) join dw.dim_data o on o.data_key=f.data_origem_key
 join dw.dim_data ct on ct.data_key=f.data_corte_treino_key where m.nivel<>'produto' and m.codigo not in ('A_B0_PURO','A_ETS')""")
p2["origem"]=pd.to_datetime(p2.origem); p2["corte"]=pd.to_datetime(p2.corte)
print("regressões: corte = 1.ª origem do mês e <= origem:", bool(((p2.corte<=p2.origem)&(p2.corte.dt.month==p2.origem.dt.month)&(p2.corte.dt.day<=7)).all()))
