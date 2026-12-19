// Convertido de docs/relatorio/anexos/C_regras_qualidade.md (ADR-0022) e atualizado a 11/12/2026 com Q11–Q13
// (Fase 9) e as contagens da execução final de 2026-12-10 (achados ETL-02, REL2-18 e MB-02). Edita-se aqui.
#import "../zaza.typ": *

#inicio-anexo("C")
#attachment(caption: [Regras de qualidade e quarentena], numbering: "A")[

A #ref(<tab-6-10>) do #ref(<cap-6>) resume as regras e os resultados. A #ref(<tab-6-dimensoes>) liga cada regra a uma dimensão de qualidade, e a #ref(<tab-6-validacoes>) mostra as validações que não são regras do catálogo (pressupostos, integridade dos ficheiros e verificações prévias do ETL). Este anexo dá o #strong[texto exato do catálogo] guardado na base (`ctl.regra_qualidade`) e onde cada regra está implementada; as contagens por regra estão na #ref(<tab-6-10>). Tudo foi lido no DW do grupo a 11/12/2026, com consultas só de leitura, depois da execução final de 2026-12-10 (referência 2020-02-24).

O catálogo vive na base, e não só no código, por duas razões. A quarentena (`ctl.quarentena`) guarda o código da regra em cada problema, e a chave estrangeira para `ctl.regra_qualidade` recusa um código que não esteja no catálogo. A vista `dw.vw_qualidade_quarentena` junta o texto do catálogo às contagens, para o dashboard de qualidade.

=== Catálogo das regras (`ctl.regra_qualidade`)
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

#strong[Contagens.] Os problemas por regra à data de referência 2020-02-24 estão na #ref(<tab-6-10>): 14~631 ao todo, que coincidem com as linhas de `ctl.quarentena`. O ETL não marca problemas como resolvidos, por isso todos contam como «por resolver». O talão com identificador de cliente desconhecido (código 0) aparece em 1 linha de `fact_compra`, com `cliente_desconhecido`; não é uma regra de quarentena.

] <anexo-c>
