// Convertido de docs/relatorio/anexos/B_mapeamentos_fonte_destino.md (ADR-0022) e atualizado a 11/12/2026 com as
// reviews (Fase 9) e as contagens da execução final de 2026-12-10 (achado ETL-02). Edita-se aqui.
#import "../zaza.typ": *

#inicio-anexo("B")
#attachment(caption: [Mapeamentos fonte-destino], numbering: "A")[

A #ref(<tab-b-1>) resume o percurso de cada fonte pelas camadas do sistema. #strong[Não substitui] os mapeamentos ao nível da coluna, que estão no #ref(<cap-6>) e não são repetidos aqui: Tabelas #ref(<tab-6-5>, supplement: none) a #ref(<tab-6-9>, supplement: none) para as fontes internas e o Google Trends, e #ref(<tab-6-reviews>) para as reviews, que passam pela base documental antes do DW. As regras de qualidade estão no #ref(<anexo-c>), e o comportamento perante dados inválidos, por nível, na #ref(<tab-6-validacoes>).

=== B.1 Percurso de cada fonte
<sec-b-1>
Contagens de linhas lidas no DW do grupo a 11/12/2026, depois da execução final de 2026-12-10 (referência #strong[2020-02-24]). A origem contém todo o histórico dos ficheiros internos. O MongoDB contém só as reviews da janela do Visuelle 2.0 (31/10/2016 a 23/02/2020) e os produtos com reviews nessa janela. As camadas `raw` e `dw` só contêm o que estava disponível até à data de referência.

#figure(kind: table, caption: [Percurso de cada fonte])[

#align(center)[#table(
    columns: (1.4fr, 1.3fr, 1.3fr, 0.95fr, 1.3fr, 0.95fr, 0.7fr, 1fr),
    align: (left,left,left,left,left,left,left,left,),
    table.header([Fonte (ficheiro)], [Origem (`visuelle_origem` ou MongoDB)], [`raw`], [`stg`], [Destino (`dw`)], [Grão do destino], [Regras], [Coluna a coluna],),
    table.hline(),
    [`customer_data.csv`], [`compra_cliente` (3~184~162); `cliente` (665~285)], [`compra_cliente` (3~150~685)], [`compra_cliente`], [`fact_compra` (3~150~684)], [linha de talão], [Q03, Q05, Q06, Q08], [#ref(<tab-6-5>)],
    [`sales.csv` + `price_discount_series.csv`], [`venda_semanal_relatorio` (1~282~200); `desconto_semanal` (1~282~200); `lancamento_produto_loja` (106~850)], [`venda_semanal_relatorio` (1~280~416); `desconto_semanal` (1~280~416); `lancamento_produto_loja` (106~850)], [`relatorio_vendas`], [`fact_relatorio_vendas` (1~280~416)], [produto × loja × semana do ciclo], [Q01, Q02, Q08], [#ref(<tab-6-6>)],
    [`restocks.csv`], [`reposicao` (949~766)], [`reposicao` (939~679)], [`reposicao`], [`fact_reposicao` (939~678)], [produto × loja × semana ISO], [Q04, Q06, Q08], [#ref(<tab-6-7>)],
    [`sales.csv` (atributos) e os 4 ficheiros internos (identificadores)], [`produto` (5~577); `loja` (129)], [`produto`, `produto_marco`, `loja` (só versões novas ou alteradas, I31)], [`produto`, `loja`], [`dim_produto` (5~577 + 2 membros especiais); `dim_loja` (129); `dim_atributo` (96 + 2)], [produto; loja; valor de atributo], [Q07], [#ref(<tab-6-8>)],
    [`vis2_gtrends_data.csv` (lido diretamente, com cópia datada em `data/landing/gtrends/`)], [--- (fonte externa, não passa pela origem)], [`gtrends_interesse` (21~120)], [`interesse_pesquisa`], [`fact_interesse_pesquisa` (21~120); `dim_atributo.tem_serie_gt` e `qualidade_gt`], [atributo × semana], [Q08, Q09, Q10], [#ref(<tab-6-9>)],
    [Amazon Reviews 2023, categoria `Amazon_Fashion` (2 ficheiros JSONL)], [MongoDB: `reviews` (1~276~674); `produtos` (448~080)], [`reviews_amazon` (2~553~348, duas extrações); `produtos_amazon` (448~080)], [`produtos_amazon`, `opiniao_atributo`], [`fact_opiniao_atributo` (6~433)], [atributo × semana], [Q08, Q11 a Q13], [#ref(<tab-6-reviews>)],
  )]

] <tab-b-1>
As dimensões que não vêm das fontes (`dim_data` e `dim_modelo`) e a camada analítica (`ml`, `fact_tendencia_atributo` e `fact_previsao`), gerada a partir dos factos sem nova extração (#ref(<cap-7>)), estão no #ref(<anexo-a>) (A.2 e A.3), com as contagens e a indicação das experiências isoladas.

#strong[Diferenças de contagem.] A origem guarda todo o histórico, e a carga só extrai o que existe até à data de referência. Entre a `raw` e o DW, as únicas diferenças são a linha de talão duplicada rejeitada (Q03) e a chave de reposição somada (Q04), como na #ref(<tab-6-15>). Na `raw.reviews_amazon`, as reviews aparecem duas vezes porque a recarga de 2026-12-10 (#ref(<sec-6-reviews>)) não apagou a primeira extração: a `raw` guarda o que cada execução extraiu. Os metadados dos produtos, guardados uma vez por conteúdo, não duplicaram.

=== B.2 Reviews da Amazon: precisão da correspondência por tipo de atributo
<sec-b-2>
A extração das reviews do MongoDB (projeção por #emph[pipeline] de agregação, em blocos de 13 semanas; ADR-0019), o filtro de vestuário e a correspondência dos 88 termos não ambíguos estão na #ref(<sec-6-reviews>), com o mapeamento campo a campo na #ref(<tab-6-reviews>). Na `raw`, os campos das reviews ficam em `reviews_amazon` (`review_id`, `parent_asin`, `data_hora`, `nota`, `compra_verificada`, `ocorrencias`) e os dos produtos em `produtos_amazon` (`titulo`, `categorias`, `caracteristicas`, `detalhes`, `tem_metadados`). O filtro usa o título porque o campo `main_category` tem um só valor; na execução final, deixou passar 465~957 reviews de vestuário (460~218 antes da correção P-07). Os termos procuram-se no texto do produto, e não num campo estruturado, porque as chaves de `details`, como o material, são raras (#ref(<sec-5-mongodb>)). A ligação ao catálogo da ZAZA faz-se só por atributo, um pressuposto documentado (#ref(<tab-9-pressupostos>)). A #ref(<tab-b-3>) dá a precisão da correspondência por tipo de atributo.

#figure(kind: table, caption: [Correspondência por tipo de atributo (execução final de 2026-12-10)])[

#align(center)[#table(
    columns: 5,
    align: (left,right,right,right,left,),
    table.header([Tipo], [Termos no catálogo (ambíguos)], [Termos com reviews], [Correspondências review × termo], [Precisão na amostra de 100 (IC 95% de Wilson)],),
    table.hline(),
    [categoria], [27 (0)], [24], [210~464], [90,9% em 33 itens (76,4%--96,9%)],
    [cor], [10 (0)], [10], [293~209], [100% em 48 itens (92,6%--100%)],
    [tecido], [59 (8)], [33], [102~164], [94,7% em 19 itens (75,4%--99,1%)],
    [#strong[Total]], [96 (8)], [67], [605~837], [96,0% em 100 itens (90,2%--98,4%)],
  )]

] <tab-b-3>
Os intervalos são os de Wilson (1927), calculados com o `statsmodels` (`proportion_confint`, método `wilson`). A amostra de 100 correspondências foi sorteada com semente fixa e marcada a 10/11/2026, antes da correção P-07: 23 itens pelo grupo e 77 por um modelo de linguagem, com uma justificação por item (validação assistida). Mede os falsos positivos e não foi refeita: a P-07 tratou o problema contrário, os falsos negativos. Os 4 erros vêm de termos compostos (#emph[shirt dress] dentro de #emph[T-Shirt Dress], #emph[shorts] num macacão curto) e de umas meias de liga que passaram o filtro de vestuário.

] <anexo-b>
