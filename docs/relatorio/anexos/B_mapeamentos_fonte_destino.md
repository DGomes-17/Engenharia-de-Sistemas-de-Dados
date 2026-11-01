# Anexo B — Mapeamentos fonte-destino (matriz)

Esta matriz resume o percurso de cada fonte pelas camadas do sistema. **Não substitui** os mapeamentos ao nível da coluna, que estão nas Tabelas 6.5 a 6.9 do Capítulo 6 e não são repetidos aqui. As regras de qualidade estão no Anexo C.

Contagens de linhas à data de referência **2020-02-24**, lidas no DW de referência do ambiente de desenvolvimento. A origem contém todo o histórico dos ficheiros. As camadas `raw` e `dw` só contêm o que estava disponível até à data de referência.

**Tabela B.1 — Percurso de cada fonte**

| Fonte (ficheiro) | Origem (`visuelle_origem`) | `raw` | `stg` | Destino (`dw`) | Grão do destino | Regras | Coluna a coluna |
|---|---|---|---|---|---|---|---|
| `customer_data.csv` | `compra_cliente` (3 184 162); `cliente` (665 285) | `compra_cliente` (3 150 685) | `compra_cliente` | `fact_compra` (3 150 684) | linha de talão | Q03, Q05, Q06, Q08 | Tabela 6.5 |
| `sales.csv` + `price_discount_series.csv` | `venda_semanal_relatorio` (1 282 200); `desconto_semanal` (1 282 200); `lancamento_produto_loja` (106 850) | `venda_semanal_relatorio` (1 280 416); `desconto_semanal` (1 280 416); `lancamento_produto_loja` (106 850) | `relatorio_vendas` | `fact_relatorio_vendas` (1 280 416) | produto × loja × semana do ciclo | Q01, Q02, Q08 | Tabela 6.6 |
| `restocks.csv` | `reposicao` (949 766) | `reposicao` (939 679) | `reposicao` | `fact_reposicao` (939 678) | produto × loja × semana ISO | Q04, Q06, Q08 | Tabela 6.7 |
| `sales.csv` (atributos) e os 4 ficheiros internos (identificadores) | `produto` (5 577); `loja` (129) | `produto`, `produto_marco`, `loja` (só versões novas ou alteradas, I31) | `produto`, `loja` | `dim_produto` (5 577 + 2 membros especiais); `dim_loja` (129); `dim_atributo` (96 + 2) | produto; loja; valor de atributo | Q07 | Tabela 6.8 |
| `vis2_gtrends_data.csv` (lido diretamente, com cópia datada em `data/landing/gtrends/`) | — (fonte externa, não passa pela origem) | `gtrends_interesse` (21 120) | `interesse_pesquisa` | `fact_interesse_pesquisa` (21 120); `dim_atributo.tem_serie_gt` e `qualidade_gt` | atributo × semana | Q09, Q10 | Tabela 6.9 |

**Outras dimensões, que não vêm das fontes:**
- `dim_data`: calendário gerado pelo ETL (2 922 dias, de 2015 a 2022);
- `dim_modelo`: catálogo dos modelos (26), definido no código da análise.

**Camada analítica**, gerada a partir dos factos do `dw`, sem nova extração das fontes (Capítulo 7):
- `ml.painel_par_semana` e `ml.variaveis_produto_d14`;
- `dw.fact_tendencia_atributo` (13 685) e `dw.fact_previsao` (56 881);
- `ml.avaliacao_deteccao` (40), `ml.comparacao_atributo` (126) e `ml.sensibilidade_par_ativo` (9).

**Diferenças de contagem entre a origem e o DW:**
- A origem guarda todo o histórico. A carga só extrai o que existe até à data de referência: semanas terminadas antes de 2020-02-24 e talões anteriores a essa data.
- As diferenças restantes estão na quarentena (Anexo C):
  - talões: uma linha duplicada rejeitada (Q03);
  - reposições: uma chave repetida somada (Q04).
