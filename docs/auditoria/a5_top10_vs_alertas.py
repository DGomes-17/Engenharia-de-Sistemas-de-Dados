"""Auditoria da Fase 8 — script SÓ DE LEITURA (evidência de docs/auditoria_fase8.md).
Uso: python docs/auditoria/a5_top10_vs_alertas.py (a partir da raiz, com o ambiente virtual ativo)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import pandas as pd, numpy as np
from sqlalchemy import text
from src.config import carregar_config
from src.utils.bd import criar_engine
CFG = carregar_config()
w=criar_engine(CFG.dw)
f=pd.read_sql(text("""select m.codigo, c.data corte, f.valor_previsto yh, f.valor_real y, f.classe_alerta, f.percentil_previsto
 from dw.fact_previsao f join dw.dim_modelo m using(modelo_key) join dw.dim_data c on c.data_key=f.data_corte_treino_key where m.nivel='produto'"""), w)
for cod in ["P_M2_TALOES","P_M0"]:
    g0=f[(f.codigo==cod)]
    print("==",cod, "linhas", len(g0), "com real", g0.y.notna().sum())
    rows=[]
    for corte,g in g0[g0.y.notna()].groupby("corte"):
        qr=np.quantile(g.y,0.9); qp=np.quantile(g.yh,0.9)
        top_real=g.y>=qr; top_prev=g.yh>=qp; al=g.classe_alerta=="aceleracao_forte"
        rows.append(dict(corte=corte, n=len(g), n_top_prev=int(top_prev.sum()), prec_top10=(top_real&top_prev).sum()/top_prev.sum(),
            n_alertas=int(al.sum()), pct_alertas=al.mean(), prec_alertas=(top_real&al).sum()/al.sum(), acertos_alertas=int((top_real&al).sum()),
            recall_alertas=(top_real&al).sum()/top_real.sum()))
    r=pd.DataFrame(rows); print(r.round(3).to_string())
    print("média prec_top10 (Fase 5):", round(r.prec_top10.mean(),4), "| alertas: total", r.n_alertas.sum(), " precisão agregada:", round(r.acertos_alertas.sum()/r.n_alertas.sum(),4), " média por corte:", round(r.prec_alertas.mean(),4))
print(pd.read_sql(text("select modelo_codigo, avg(prec_top10) from ml.avaliacao_deteccao where variante='oficial' group by 1"), w))
