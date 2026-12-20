"""Programa de excelência (14/12/2026) — script SÓ DE LEITURA: lojas e localidades do Visuelle 2.0.

Fonte dos números das lojas citados no relatório (cap. 1, 2, 4 e 9): quantas lojas o ficheiro
`shop_weather_pairs.pt` liga a uma localidade (código anónimo, usado só pela meteorologia na análise
exploratória, teste 3) e como essas lojas se relacionam com as do relatório de vendas, das reposições
e dos talões. Lê o `.pt` com o unpickler restrito de `notebooks/analise_exploratoria/comum_b.py`
(só tipos básicos; não precisa do torch). Não escreve em nenhum ficheiro nem em nenhuma base.

Uso (a partir da raiz, com o ambiente virtual ativo):
    python docs/auditoria/2026-12-14-excelencia/lojas_localidades.py
"""
import io
import pathlib
import sys
import zipfile

RAIZ = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "notebooks" / "analise_exploratoria"))

import pandas as pd  # noqa: E402

from comum_b import _Seguro  # noqa: E402
from src.config import carregar_config  # noqa: E402

cfg = carregar_config()
z = zipfile.ZipFile(cfg.caminho_fonte("shop_weather_pairs.pt"))
nome = [n for n in z.namelist() if n.endswith("data.pkl")][0]
mapa = pd.Series(_Seguro(io.BytesIO(z.read(nome))).load())          # loja -> localidade (ou None)
com_localidade = mapa.dropna()

lojas_relatorio = set(pd.read_csv(cfg.caminho_fonte("sales.csv"), usecols=["retail"])["retail"])
lojas_reposicoes = set(pd.read_csv(cfg.caminho_fonte("restocks.csv"), usecols=["retail"])["retail"])
lojas_taloes = set(pd.read_csv(cfg.caminho_fonte("customer_data.csv"), usecols=["retail"])["retail"])
lojas_mapa = set(mapa.index)

print(f"lojas no mapa loja -> localidade:              {len(lojas_mapa)}")
print(f"  com localidade:                              {len(com_localidade)}")
print(f"  sem localidade:                              {mapa.isna().sum()}")
print(f"localidades distintas (códigos anónimos):      {com_localidade.astype(int).nunique()}")
print(f"lojas do relatório de vendas (sales.csv):      {len(lojas_relatorio)}"
      f"  (iguais às do mapa: {lojas_relatorio == lojas_mapa})")
print(f"lojas das reposições (restocks.csv):           {len(lojas_reposicoes)}"
      f"  (iguais às do relatório: {lojas_reposicoes == lojas_relatorio})")
print(f"lojas dos talões (customer_data.csv):          {len(lojas_taloes)}")
print(f"  lojas dos talões fora do mapa:               {len(lojas_taloes - lojas_mapa)}")
print(f"  lojas dos talões com localidade:             {len(lojas_taloes & set(com_localidade.index))}")
