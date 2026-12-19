// Convertido de docs/relatorio/anexos/B_mapeamentos_fonte_destino.md (ADR-0022) e atualizado a 11/12/2026 com as
// reviews (Fase 9) e as contagens da execução final de 2026-12-10 (achado ETL-02). Edita-se aqui.
#import "../zaza.typ": *

#inicio-anexo("B")
#attachment(caption: [Mapeamentos fonte-destino], numbering: "A")[

A #ref(<tab-b-1>) resume o percurso de cada fonte pelas camadas do sistema. #strong[Não substitui] os mapeamentos ao nível da coluna das fontes internas e do Google Trends, que estão nas Tabelas #ref(<tab-6-5>, supplement: none) a #ref(<tab-6-9>, supplement: none) do #ref(<cap-6>) e não são repetidos aqui. As reviews da Amazon, a fonte semiestruturada, têm o mapeamento campo a campo neste anexo (B.2), porque o caminho delas é diferente: passam por uma base documental antes do DW. As regras de qualidade estão no #ref(<anexo-c>), e o comportamento perante dados inválidos, por nível, na #ref(<tab-6-validacoes>).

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
    [Amazon Reviews 2023, categoria `Amazon_Fashion` (2 ficheiros JSONL)], [MongoDB: `reviews` (1~276~674); `produtos` (448~080)], [`reviews_amazon` (2~553~348, duas extrações); `produtos_amazon` (448~080)], [`produtos_amazon`, `opiniao_atributo`], [`fact_opiniao_atributo` (6~433)], [atributo × semana], [Q08, Q11 a Q13], [#ref(<tab-b-2>)],
  )]

] <tab-b-1>
#strong[Outras dimensões, que não vêm das fontes:]

- `dim_data`: calendário gerado pelo ETL (2~922 dias, de 2015 a 2022);
- `dim_modelo`: catálogo dos modelos (26), definido no código da análise.

#strong[Camada analítica], gerada a partir dos factos do `dw`, sem nova extração das fontes (#ref(<cap-7>)):

- `ml.painel_par_semana` (4~521~954) e `ml.variaveis_produto_d14` (5~577);
- `dw.fact_tendencia_atributo` (13~685) e `dw.fact_previsao` (56~881);
- avaliação: `ml.avaliacao_deteccao` (76), `ml.comparacao_atributo` (126), `ml.sensibilidade_par_ativo` (9), `ml.antecedencia_deteccao` (5), `ml.curva_espera_deteccao` (70) e `ml.persistencia_alertas` (8);
- experiências isoladas, que não alimentam `fact_previsao`: `ml.comparacao_reviews` (108), `ml.robustez_deteccao` (28) e `ml.robustez_leitura` (7).

#strong[Diferenças de contagem entre a origem e o DW:]

- A origem guarda todo o histórico. A carga só extrai o que existe até à data de referência: semanas terminadas antes de 2020-02-24 e talões anteriores a essa data.
- As diferenças restantes estão na quarentena (#ref(<anexo-c>)):
  - talões: uma linha duplicada rejeitada (Q03);
  - reposições: uma chave repetida somada (Q04).
- Na `raw.reviews_amazon`, as reviews aparecem duas vezes porque a carga das reviews correu de novo a 2026-12-10 (correção P-07, B.2). A `raw` guarda o que cada execução extraiu, com o `execucao_id`, e a segunda extração não apagou a primeira. Os metadados de produto ficam uma vez por conteúdo, por isso não duplicaram.

=== B.2 Reviews da Amazon: do MongoDB ao DW
<sec-b-2>
As reviews da categoria Amazon_Fashion (Hou et al., 2024) são documentos JSON com campos variáveis e aninhados. O `importar_reviews` carrega-os no MongoDB só na janela \[31/10/2016, 24/02/2020) e só depois de conferir o SHA-256 dos dois ficheiros com o manifesto. A etapa `reviews` do ETL lê o MongoDB com um utilizador só de leitura e extrai uma projeção, por pipeline de agregação, em blocos de 13 semanas. Essa projeção é o contrato entre o MongoDB e o DW: só os campos da #ref(<tab-b-2>) saem da base documental (ADR-0019).

#strong[Pressuposto documentado:] a ligação ao catálogo da ZAZA faz-se só por atributo (categoria, cor e tecido), porque os produtos da Amazon não são os da ZAZA. As reviews medem a opinião online sobre o atributo, nunca a procura da ZAZA.

#figure(kind: table, caption: [Campos das reviews: do MongoDB ao facto `dw.fact_opiniao_atributo`])[

#align(center)[#table(
    columns: (1fr, 1.15fr, 1.45fr, 1fr),
    align: (left,left,left,left,),
    table.header([Campo no MongoDB], [Coluna na `raw`], [Transformação (`transform_reviews.py`)], [Destino no DW],),
    table.hline(),
    [`reviews._id` = `user_id|parent_asin|timestamp`], [`reviews_amazon.review_id`], [chave de cada review na quarentena (Q11--Q13); não passa ao DW, que só guarda agregados], [--- (o `user_id` pseudonimizado fica no MongoDB e na `raw`)],
    [`reviews.parent_asin`], [`reviews_amazon.parent_asin`], [liga a review aos metadados do produto; produtos distintos por termo e semana], [`n_produtos`],
    [`reviews.timestamp` (ms, UTC)], [`reviews_amazon.data_hora`], [segunda-feira (UTC) da semana; só semanas terminadas na data de referência e depois do #emph[watermark]], [`data_key`],
    [`reviews.rating`], [`reviews_amazon.nota`], [Q13 rejeita notas fora de 1 a 5; soma das notas; positiva = 4 ou 5 estrelas], [`soma_notas`, `n_positivas`],
    [`reviews.verified_purchase`], [`reviews_amazon.compra_verificada`], [contagem das compras verificadas], [`n_verificadas`],
    [`reviews._ocorrencias`], [`reviews_amazon.ocorrencias`], [Q11 sinaliza as reviews com mais de uma cópia; cada review conta uma vez], [`n_reviews`],
    [`produtos.title`], [`produtos_amazon.titulo`], [filtro de vestuário e procura dos termos], [reviews que entram; `n_reviews_vestuario_semana`],
    [`categories`, `features` e `details` de `produtos`], [`categorias`, `caracteristicas` e `detalhes` (JSON) de `produtos_amazon`], [procura dos termos dos atributos; `categories` vem sempre vazia, por isso só `features` e `details` contribuem], [`atributo_key`],
    [produto sem documento em `produtos`], [`tem_metadados` falso em `produtos_amazon`], [Q12 rejeita a review], [---],
  )]

] <tab-b-2>
#block(sticky: true)[#strong[Regras de correspondência, iguais para os três tipos de atributo:]]

- #strong[Texto do produto:] título, características e detalhes (chave e valor), em minúsculas; as categorias também são lidas, mas vêm sempre vazias. As chaves estruturadas de `details` são raras: Material aparece em 0,7% dos produtos de vestuário com reviews na janela (estudo de viabilidade de 08/11/2026) e em 2,7% de todos os produtos do ficheiro (#ref(<sec-5-mongodb>)). Por isso, a correspondência usa o texto e não um campo próprio.
- #strong[Filtro de vestuário,] pelo título: uma lista de peças (#emph[dress], #emph[blouse], #emph[jeans]…) e uma lista de exclusões (calçado, joalharia, malas, roupa interior, fatos de banho…). O campo `main_category` não serve, porque tem um só valor.
- #strong[Termos:] os 88 termos não ambíguos de `dw.dim_atributo`, com limites de palavra (#emph[lace] não apanha #emph[necklace]). Os mais longos são procurados primeiro, para #emph[long sleeve] não contar também como #emph[long]. Um produto pode ter vários termos. Os 8 termos ambíguos ficam de fora. No Google Trends não são excluídos: ficam só sinalizados em `dim_atributo.termo_ambiguo`, carregados no facto e usados nos modelos.
- #strong[Correção de 2026-12-10 (P-07, achado MB-11):] as expressões de vestuário com uma palavra de acessório (#emph[with belt], #emph[boot cut], #emph[paper bag], #emph[scarf neck], #emph[o-ring], #emph[bra friendly]) deixaram de excluir o produto. O hífen entre duas palavras de duas ou mais letras passou a contar como espaço (#emph[long-sleeve] → #emph[long sleeve]), sem partir #emph[t-shirt]. A carga correu de novo: as reviews de vestuário passaram de 460~218 para 465~957, as correspondências review × termo de 596~458 para 605~837 (+1,6%) e as linhas do facto de 6~402 para 6~433. A Q11 e a conclusão da experiência não mudaram (#ref(<cap-7>)).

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
