# Análise exploratória — Visuelle 2.0 (ESD 2026/27)

Scripts de análise (só leem o dataset; não o alteram). Requer Python 3.11+, pandas, numpy,
scipy, scikit-learn e statsmodels. Tempo total: cerca de 6 minutos.

```
python -I teste1_gtrends_normalizado.py      <pasta_visuelle2> resultados
python -I teste2a_produto_vendas_iniciais.py <pasta_visuelle2> resultados 14            # alvo sales.csv
python -I teste2a_produto_vendas_iniciais.py <pasta_visuelle2> resultados 7
python -I teste2a_produto_vendas_iniciais.py <pasta_visuelle2> resultados 14 taloes     # alvo: talões, todas as lojas
python -I teste2a_produto_vendas_iniciais.py <pasta_visuelle2> resultados 14 sales meteo
python -I teste2a_produto_vendas_iniciais.py <pasta_visuelle2> resultados 14 taloes meteo
python -I teste2b_momentum_categoria.py      <pasta_visuelle2> resultados
python -I teste3_meteorologia.py             <pasta_visuelle2> resultados
python -I teste4_robustez.py                 <pasta_visuelle2> resultados
```

| Ficheiro | Conteúdo |
|---|---|
| `comum.py` | Leitura e limpeza mínima; definição A de pares ativos (pares de sales.csv) |
| `comum_b.py` | Definição B de pares ativos (todos os pares abastecidos em restocks.csv, numerador = talões); leitura segura de `shop_weather_pairs.pt` (sem torch); anomalias meteorológicas |
| `previsao_semanal.py` | Esquema de previsão semanal por atributo, com B0 puro, B0 + constante, janela expansiva e bootstrap em blocos |
| `teste1_*` | Google Trends vs intensidade de vendas (definição A) |
| `teste2a_*` | Vendas dos primeiros 7/14 dias vs resto do ciclo de vida (por produto); variantes com alvo nos talões e com meteorologia observada/oráculo |
| `teste2b_*` | Momentum semanal (versão original, só B0 + constante) |
| `teste3_*` | Meteorologia: lojas (desempenho relativo) e atributos (observada vs oráculo) |
| `teste4_*` | Robustez: teste 1 com definição B; teste 2b com B0 puro nas definições A e B |
