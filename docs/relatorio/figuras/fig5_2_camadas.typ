// Figura 5.2: sistemas de dados e camadas do data warehouse (estado de 2026-12-10).
// Substitui fig5_2_camadas.mmd/.png, que não tinham o MongoDB nem as reviews.
#import "fig5_comum.typ": *
#show: pagina-figura

#desenho(150, 108, {
  // ---------------------------------------------------------------- fontes
  grupo(0, 0, 31, 104, [Ficheiros de origem])
  caixa(2, 8, 27, 24, [*4 CSV internos* do Visuelle 2.0 \ talões · relatório · descontos · reposições \ _estruturados_])
  caixa(2, 41, 27, 18, [*Google Trends* \ `vis2_gtrends_data.csv` \ _externo, estruturado_])
  novo(2, 68, 27, 26, [*Reviews da Amazon* \ `Amazon_Fashion` e metadados (JSON Lines) \ _externas, semiestruturadas_])
  rotulo(15.5, 99, 27, [verificados por manifestos SHA-256], tam: 5.4pt, fill: fundo-grupo)

  // ---------------------------------------------------------------- sistemas antes do DW
  caixa(38, 8, 32, 24, [*`visuelle_origem`* \ PostgreSQL 16 · sistema operacional simulado \ esquema `origem`: 8 tabelas + `importacao` \ _carregada uma vez (bootstrap)_])
  caixa(38, 41, 32, 18, [*`data/landing/gtrends/`* \ cópia datada, uma por conteúdo (`SHA-256` no nome)])
  novo(38, 68, 32, 26, [*MongoDB 8.0* · base `reviews_amazon` \ coleções `reviews`, `produtos` e `cargas` \ documentos tal como chegam \ _carregada por `importar_reviews`_])
  seta((29, 20), (38, 20))
  seta((29, 50), (38, 50))
  seta((29, 81), (38, 81), cor: borda-novo)

  // ---------------------------------------------------------------- visuelle_dw
  grupo(78, 0, 72, 90, [`visuelle_dw` (PostgreSQL 16) · 2,6 GB])
  caixa(81, 9, 31, 24, [*`raw`* · aterragem \ incrementos de cada execução (`execucao_id`); GT com o −1; projeção das reviews \ 11 tabelas · 1,4 GB])
  caixa(116, 9, 31, 24, [*`stg`* · preparação \ dados limpos e tipados, no grão do facto; `UNLOGGED`, transitória \ 8 tabelas])
  caixa(116, 41, 31, 22, [*`dw`* · apresentação \ modelo dimensional \ 5 dimensões · 7 factos · 11 vistas])
  caixa(81, 41, 31, 22, [*`ml`* · analítica \ painel par × semana, variáveis e avaliação; regenerável \ 11 tabelas])
  caixa(81, 70, 31, 16, [*`ctl`* · controlo \ execuções · watermarks · erros · quarentena (Q01–Q13) \ 8 tabelas], fill: rgb("f3f3f3"))
  seta((112, 21), (116, 21))
  seta((131.5, 33), (131.5, 41))
  seta((116, 47), (112, 47))
  seta((112, 57), (116, 57))
  rotulo(131.5, 75.5, 30, [os factos e as vistas \ que o Metabase lê], tam: 5.2pt, fill: fundo-grupo)

  // ---------------------------------------------------------------- ETL (só leitura nas origens)
  seta((70, 20), (81, 20))
  rotulo(75.5, 16.6, 9, [ETL], tam: 5.6pt, fill: none)
  seta((70, 50), (75, 50), ponta: false)
  seta((70, 81), (75, 81), cor: borda-novo, ponta: false)
  seta((75, 81), (75, 50), cor: borda-novo, ponta: false)
  seta((75, 50), (75, 28), (81, 28))

  // ---------------------------------------------------------------- consumo
  caixa(116, 95, 31, 13, [*Metabase* \ só leitura: 17 objetos de `dw`], fill: rgb("f3eefa"), stroke: 0.6pt + rgb("7b68a6"))
  seta((131.5, 63), (131.5, 71.5), ponta: false)
  seta((131.5, 79.5), (131.5, 95))
  caixa(81, 95, 31, 13, [*`metabase_app`* \ metadados do Metabase: cartões, dashboards e contas \ _outra base no mesmo servidor_], fill: rgb("f3eefa"), stroke: 0.6pt + rgb("7b68a6"))
  seta((116, 101.5), (112, 101.5))
})
