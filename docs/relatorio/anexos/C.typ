// Convertido de docs/relatorio/anexos/C_regras_qualidade.md (ADR-0022) e atualizado a 11/12/2026 com Q11–Q13
// (Fase 9) e as contagens da execução final de 2026-12-10 (achados ETL-02, REL2-18 e MB-02). Edita-se aqui.
#import "../zaza.typ": *

#inicio-anexo("C")
#attachment(caption: [Regras de qualidade e quarentena], numbering: "A")[

A #ref(<tab-6-10>) do #ref(<cap-6>) resume as regras e os resultados. A #ref(<tab-6-dimensoes>) liga cada regra a uma dimensão de qualidade, e a #ref(<tab-6-validacoes>) mostra as validações que não são regras do catálogo (pressupostos, integridade dos ficheiros e verificações prévias do ETL). Este anexo dá o #strong[texto exato do catálogo] guardado na base (`ctl.regra_qualidade`), onde cada regra está implementada e as #strong[contagens por regra]. Tudo foi lido no DW do grupo a 11/12/2026, com consultas só de leitura, depois da execução final de 2026-12-10 (referência 2020-02-24).

O catálogo vive na base, e não só no código, por duas razões. A quarentena (`ctl.quarentena`) guarda o código da regra em cada problema, e a chave estrangeira para `ctl.regra_qualidade` recusa um código que não esteja no catálogo. A vista `dw.vw_qualidade_quarentena` junta o texto do catálogo às contagens, para o dashboard de qualidade.

=== C.1 Catálogo das regras (`ctl.regra_qualidade`)
<sec-c-1>
#figure(kind: table, caption: [Catálogo Q01--Q13, tal como está na base])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Código], [Fonte], [Ação], [Descrição], [Tratamento],),
    table.hline(),
    [Q01], [venda\_semanal\_relatorio], [sinalizar], [Unidades negativas no relatório de vendas], [Mantém unidades líquidas; unidades válidas = 0; indicador unidades\_negativas],
    [Q02], [desconto\_semanal], [sinalizar], [Desconto em falta], [Desconto NULL com indicador desconto\_em\_falta (também se estiver fora de \[0, 1))],
    [Q03], [compra\_cliente], [rejeitar], [Linha de talão duplicada (todas as colunas iguais)], [Mantém a primeira ocorrência; as restantes vão para quarentena],
    [Q04], [reposicao], [corrigir], [Chave produto/loja/semana repetida nas reposições], [Soma as quantidades no grão produto x loja x semana; regista na quarentena],
    [Q05], [compra\_cliente], [sinalizar], [Cliente anómalo (volume incompatível com uma pessoa)], [Mantém as linhas com indicador cliente\_anomalo; excluído das métricas],
    [Q06], [compra\_cliente, reposicao], [sinalizar], [Data fora do período de análise (\>= 2020-02-24)], [Mantém com indicador fora\_periodo; excluído dos modelos],
    [Q07], [produto], [sinalizar], [Produto sem atributos (categoria/cor/tecido)], [Liga aos membros «desconhecido» de dim\_atributo; excluído das análises por atributo],
    [Q08], [todas], [rejeitar], [Chave estrangeira inexistente no DW], [Registo vai para quarentena; não é carregado],
    [Q09], [gtrends], [sinalizar], [Série do Google Trends em falta (valor -1)], [Índice NULL com indicador valor\_em\_falta (-1, vazio ou fora de \[0, 100\]); um registo por termo; qualidade\_gt = em\_falta se a série não tiver nenhum valor],
    [Q10], [gtrends], [sinalizar], [Série do Google Trends esparsa (\> 50% de zeros)], [qualidade\_gt = esparsa (\> 50% de zeros nas semanas já carregadas); um registo por termo; só descritivo],
    [Q11], [reviews\_amazon], [sinalizar], [Review repetida no ficheiro (linha idêntica)], [Guardada uma vez no MongoDB (\_ocorrencias = n) e contada uma vez no facto; um registo por review],
    [Q12], [reviews\_amazon], [rejeitar], [Review sem metadados do produto], [Não entra no facto (sem título não há filtro de vestuário nem atributos); um registo por review],
    [Q13], [reviews\_amazon], [rejeitar], [Nota fora de {1, 2, 3, 4, 5}], [Não entra no facto; um registo por review],
  )]

] <tab-c-1>
#block(breakable: false)[
#strong[Onde está cada regra.]

- Q01 e Q02: `src/etl/transforms/transform_relatorio.py`\; Q03, Q05 e Q06: `transform_compras.py`\; Q04 e Q06: `transform_reposicoes.py`.
- Q07, Q08 e Q10: `src/main_etl.py`, nas etapas das dimensões, da carga dos factos e do Google Trends. Q09: `transform_gtrends.py`.
- Q11 a Q13: `src/etl/transforms/transform_reviews.py`, com o catálogo inserido por `database/dw/12_reviews.sql` (Fase 9, #ref(<cap-6>)).
]

#strong[Q01.] O texto do tratamento foi corrigido a 2026-12-10 pelo script `16_robustez_e_correcoes.sql`: citava um indicador que não existe (`valor_negativo`), e o indicador do facto chama-se `unidades_negativas` (achado ETL-12). A correção foi feita num script novo porque um script SQL já aplicado não muda (ETL-09).

#strong[Q05.] Os três clientes com volume anómalo estão identificados por uma lista fechada no código (`src/etl/transforms/validacoes.py`, decisão I37). Os identificadores não são reproduzidos neste relatório.

#strong[Q11 a Q13.] As três regras da fonte semiestruturada seguem a mesma ideia das outras: um problema conhecido da fonte tem um código, uma ação e um registo por caso. Uma review repetida (Q11) não se perde, porque o MongoDB a guarda uma vez com o número de cópias, e o facto conta-a uma vez. Q12 e Q13 têm 0 casos nos dados reais. Existem para a carga não depender dessa sorte, se o ficheiro mudar.

=== C.2 Resultados à data de referência 2020-02-24
<sec-c-2>
#figure(kind: table, caption: [Problemas na quarentena (`ctl.quarentena`) e linhas sinalizadas nos factos])[

#align(center)[#table(
    columns: 5,
    align: (left,left,right,right,left,),
    table.header([Regra], [Fonte → destino], [Problemas na quarentena], [Por resolver], [Linhas sinalizadas no destino],),
    table.hline(),
    [Q01], [`origem.venda_semanal_relatorio` → `dw.fact_relatorio_vendas`], [3~381], [3~381], [3~381 linhas com `unidades_negativas`],
    [Q02], [`origem.desconto_semanal` → `dw.fact_relatorio_vendas`], [1], [1], [1 linha com `desconto_em_falta`],
    [Q03], [`origem.compra_cliente` → `dw.fact_compra`], [1], [1], [--- (linha rejeitada)],
    [Q04], [`origem.reposicao` → `dw.fact_reposicao`], [1], [1], [1 linha com `chave_duplicada`],
    [Q05], [`origem.compra_cliente` → `dw.fact_compra`], [3 (um registo por cliente)], [3], [55~909 linhas com `cliente_anomalo`],
    [Q06], [`origem.compra_cliente`, `origem.reposicao`], [0], [0], [0 (as datas a partir de 2020-02-24 ainda não estão carregadas)],
    [Q07], [`origem.produto` → `dw.dim_produto`], [222], [222], [222 produtos com `atributos_conhecidos` falso (mais os 2 membros especiais)],
    [Q08], [todas], [0], [0], [---],
    [Q09], [`gtrends.vis2_gtrends_data` → `dw.fact_interesse_pesquisa`], [3 (um registo por termo)], [3], [660 valores com `valor_em_falta`],
    [Q10], [`gtrends.vis2_gtrends_data` → `dw.dim_atributo`], [6 (um registo por termo)], [6], [---],
    [Q11], [`mongo.reviews_amazon` → `dw.fact_opiniao_atributo`], [11~013 (um registo por review)], [11~013], [--- (contada uma vez no facto)],
    [Q12], [`mongo.reviews_amazon` → `dw.fact_opiniao_atributo`], [0], [0], [---],
    [Q13], [`mongo.reviews_amazon` → `dw.fact_opiniao_atributo`], [0], [0], [---],
    [#strong[Total]], [], [#strong[14~631]], [#strong[14~631]], [],
  )]

] <tab-c-2>
#block(breakable: false)[
#strong[Notas:]

- O total coincide com as 14~631 linhas de `ctl.quarentena`. Até à Fase 9 eram 3~618. A diferença são as 11~013 reviews repetidas (Q11).
- «Por resolver» conta os problemas que não foram marcados como resolvidos. O ETL não marca problemas como resolvidos, por isso os dois valores coincidem (auditoria da Fase 8, B7).
- A quarentena guarda cada problema uma vez. Cada nova deteção do mesmo problema vai para `ctl.quarentena_detecao` (32~970 linhas a 11/12/2026). Por isso, repetir uma carga não duplica a quarentena.
- O talão com identificador de cliente desconhecido (código 0) aparece em 1 linha de `fact_compra`, com `cliente_desconhecido`. Não é uma regra de quarentena.
- Com o histórico completo dos ficheiros (testes `completo`), as contagens são outras, por exemplo Q01 = 3~386: os 5 negativos a mais são de semanas que ainda não tinham terminado a 2020-02-24 (#ref(<cap-6>), #ref(<tab-6-16>)).
]

] <anexo-c>
