"""Verificação só de leitura (revisão do Capítulo 7, 31/10/2026): alterar os talões DENTRO do período-alvo
D+14..D+83 muda o alvo e não muda nenhuma variável D+14. Correr a partir da raiz do repositório."""
import sys; sys.path.insert(0, ".")
import pandas as pd
from tests.test_fase5_analise import REF, D
from src.analise import extracao, painel
from src.analise.variaveis import variaveis_d14
from src.config import carregar_config
from src.utils.bd import criar_engine
e = criar_engine(carregar_config().dw)
with e.connect() as c:
    gt, prod, rep, comp = extracao.google_trends(c, REF), extracao.produtos(c, REF), extracao.reposicoes(c, REF), extracao.compras_diarias(c, REF)
base = variaveis_d14(prod, rep, comp, gt, REF)
origem = base.set_index("produto_key")["data_origem"]
o = comp["produto_key"].map(origem)
janela = (comp["dia"] >= o) & (comp["dia"] < o + 70 * D)          # compras DENTRO do período-alvo
c2 = comp.copy(); c2.loc[janela, "unidades"] += 500
alt = variaveis_d14(prod, rep, c2, gt, REF)
alvo = "alvo_d14_d84"
outras = [c for c in base.columns if c != alvo]
pd.testing.assert_frame_equal(base[outras], alt[outras])
mud = (base[alvo] != alt[alvo]) & base[alvo].notna()
print("linhas de compras alteradas dentro do alvo:", int(janela.sum()))
print("variáveis (todas as colunas exceto o alvo): iguais")
print("produtos com alvo conhecido:", int(base[alvo].notna().sum()), "| alvo alterado:", int(mud.sum()))
print("data_max_informacao < origem em todos:", bool((base["data_max_informacao"].dropna() < base.loc[base["data_max_informacao"].notna(),"data_origem"]).all()))
