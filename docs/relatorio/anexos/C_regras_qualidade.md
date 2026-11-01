# Anexo C — Regras de qualidade e quarentena

A Tabela 6.10 do Capítulo 6 resume as regras e os resultados. Este anexo dá o **texto exato do catálogo** guardado na base (`ctl.regra_qualidade`) e as **contagens por regra**. Tudo foi lido, só por leitura, no DW de referência do ambiente de desenvolvimento.

## C.1 Catálogo das regras (`ctl.regra_qualidade`)

**Tabela C.1 — Catálogo Q01–Q10, tal como está na base**

| Código | Fonte | Ação | Descrição | Tratamento |
|---|---|---|---|---|
| Q01 | venda_semanal_relatorio | sinalizar | Unidades negativas no relatório de vendas | Mantém unidades líquidas; unidades válidas = 0; indicador valor_negativo |
| Q02 | desconto_semanal | sinalizar | Desconto em falta | Desconto NULL com indicador desconto_em_falta (também se estiver fora de [0, 1)) |
| Q03 | compra_cliente | rejeitar | Linha de talão duplicada (todas as colunas iguais) | Mantém a primeira ocorrência; as restantes vão para quarentena |
| Q04 | reposicao | corrigir | Chave produto/loja/semana repetida nas reposições | Soma as quantidades no grão produto x loja x semana; regista na quarentena |
| Q05 | compra_cliente | sinalizar | Cliente anómalo (volume incompatível com uma pessoa) | Mantém as linhas com indicador cliente_anomalo; excluído das métricas |
| Q06 | compra_cliente, reposicao | sinalizar | Data fora do período de análise (>= 2020-02-24) | Mantém com indicador fora_periodo; excluído dos modelos |
| Q07 | produto | sinalizar | Produto sem atributos (categoria/cor/tecido) | Liga aos membros "desconhecido" de dim_atributo; excluído das análises por atributo |
| Q08 | todas | rejeitar | Chave estrangeira inexistente no DW | Registo vai para quarentena; não é carregado |
| Q09 | gtrends | sinalizar | Série do Google Trends em falta (valor -1) | Índice NULL com indicador valor_em_falta (-1, vazio ou fora de [0, 100]); um registo por termo; qualidade_gt = em_falta se a série não tiver nenhum valor |
| Q10 | gtrends | sinalizar | Série do Google Trends esparsa (> 50% de zeros) | qualidade_gt = esparsa (> 50% de zeros nas semanas já carregadas); um registo por termo; só descritivo |

**Q05.** Os três clientes com volume anómalo estão identificados por uma lista fechada no código (`src/etl/transforms/validacoes.py`, decisão I37). Os identificadores não são reproduzidos neste relatório.

## C.2 Resultados à data de referência 2020-02-24

**Tabela C.2 — Problemas na quarentena (`ctl.quarentena`) e linhas sinalizadas nos factos**

| Regra | Fonte → destino | Problemas na quarentena | Por resolver | Linhas sinalizadas no facto |
|---|---|---|---|---|
| Q01 | `origem.venda_semanal_relatorio` → `dw.fact_relatorio_vendas` | 3 381 | 3 381 | — |
| Q02 | `origem.desconto_semanal` → `dw.fact_relatorio_vendas` | 1 | 1 | — |
| Q03 | `origem.compra_cliente` → `dw.fact_compra` | 1 | 1 | — (linha rejeitada) |
| Q04 | `origem.reposicao` → `dw.fact_reposicao` | 1 | 1 | 1 linha com `chave_duplicada` |
| Q05 | `origem.compra_cliente` → `dw.fact_compra` | 3 (um registo por cliente) | 3 | 55 909 linhas com `cliente_anomalo` |
| Q06 | `origem.compra_cliente`, `origem.reposicao` | 0 | 0 | 0 (as datas a partir de 2020-02-24 ainda não estão carregadas) |
| Q07 | `origem.produto` → `dw.dim_produto` | 222 | 222 | — |
| Q08 | todas | 0 | 0 | — |
| Q09 | `gtrends.vis2_gtrends_data` → `dw.fact_interesse_pesquisa` | 3 (um registo por termo) | 3 | 660 valores com `valor_em_falta` |
| Q10 | `gtrends.vis2_gtrends_data` → `dw.dim_atributo` | 6 (um registo por termo) | 6 | — |
| **Total** | | **3 618** | **3 618** | |

**Notas:**
- "Por resolver" conta os problemas que não foram marcados como resolvidos. O ETL não marca problemas como resolvidos, por isso os dois valores coincidem (auditoria da Fase 8, B7).
- O talão com identificador de cliente desconhecido (código 0) aparece em 1 linha de `fact_compra`, com `cliente_desconhecido`. Não é uma regra de quarentena.
- Com o histórico completo dos ficheiros (testes `completo`), as contagens são outras, por exemplo Q01 = 3 386 (Capítulo 6, Tabela 6.16).
