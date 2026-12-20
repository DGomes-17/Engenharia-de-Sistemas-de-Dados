// Figura 6.1: arquitetura do ETL (estado de 2026-12-10, com a etapa reviews).
// Substitui fig6_1_arquitetura_etl.mmd/.png, que tinham só três etapas e nenhuma ligação ao MongoDB.
#import "fig5_comum.typ": *
#show: pagina-figura

#let cinza = rgb("f3f3f3")

#desenho(150, 114, {
  // ---------------------------------------------------------------- orquestração
  caixa(0, 0, 150, 11, [*Orquestração* · `src/main_etl.py` · etapas `dimensoes`, `factos_internos` (talões, reposições, relatório), `google_trends` e #text(fill: borda-novo)[`reviews`] · validação do modo antes de escrever · Q07 (produtos sem atributos) · uma transação por fonte], tam: 6.4pt)

  // ---------------------------------------------------------------- fontes
  caixa(0, 21, 24, 20, [*`visuelle_origem`* \ PostgreSQL \ (só leitura)], fill: cinza)
  caixa(0, 49, 24, 14, [*`vis2_gtrends_data.csv`* \ Google Trends], fill: cinza)
  novo(0, 70, 24, 20, [*MongoDB* \ `reviews_amazon` \ (utilizador só de leitura)])

  // ---------------------------------------------------------------- extração
  grupo(27, 14, 34, 79, [Extração · `extratores/`], fill: white, stroke: 0.4pt + borda-grupo)
  caixa(29, 21, 30, 20, [`extract_origem.py` \ dados mestre e incrementos por janela; `COPY … TO STDOUT`; transação só de leitura])
  caixa(29, 49, 30, 14, [`extract_gtrends.py` \ SHA-256, cópia datada, largo → longo])
  novo(29, 70, 30, 20, [`extract_reviews.py` \ carga do MongoDB igual ao manifesto; agregação por blocos de 13 semanas])
  seta((24, 31), (29, 31))
  seta((24, 56), (29, 56))
  seta((24, 80), (29, 80), cor: borda-novo)

  // ---------------------------------------------------------------- transformação
  grupo(64, 14, 39, 79, [Transformação · `transforms/`], fill: white, stroke: 0.4pt + borda-grupo)
  let ts = (
    (21, [`transform_dimensoes`], false),
    (31, [`transform_compras` · Q03 Q05 Q06], false),
    (41, [`transform_reposicoes` · Q04 Q06], false),
    (51, [`transform_relatorio` · Q01 Q02], false),
    (61, [`transform_gtrends` · Q09 (Q10)], false),
    (76, [`transform_reviews` · Q11–Q13], true),
  )
  for (y, corpo, n) in ts {
    if n { novo(66, y, 35, 8, corpo, tam: 6pt) } else { caixa(66, y, 35, 8, corpo, tam: 6pt) }
  }
  // extract_origem → 4 transformações (barramento); gtrends e reviews → a sua
  seta((59, 31), (62.5, 31), ponta: false)
  seta((62.5, 25), (62.5, 55), ponta: false)
  for y in (25, 35, 45, 55) { seta((62.5, y), (66, y)) }
  seta((59, 56), (63.5, 56), (63.5, 65), (66, 65))
  seta((59, 80), (66, 80), cor: borda-novo)

  // ---------------------------------------------------------------- carga e destino
  caixa(108, 21, 42, 33, [*Carga* · `loaders/loader.py` \ `COPY` para `raw` e `stg` \ `INSERT … ON CONFLICT … DO UPDATE` \ só quando algum valor mudou \ Q08: sem dimensão, fora do facto \ carga inicial: índices recriados no fim])
  for y in (25, 35, 45, 55, 65) { seta((101, y), (104.5, y), ponta: false) }
  seta((101, 80), (104.5, 80), cor: borda-novo, ponta: false)
  seta((104.5, 25), (104.5, 80), ponta: false)
  seta((104.5, 37.5), (108, 37.5))
  caixa(108, 62, 42, 24, [*`visuelle_dw`* \ `raw` · `stg` · `dw` · `ctl` \ tudo numa só transação por fonte: `raw`, `stg`, quarentena, facto e watermark], fill: cinza)
  seta((129, 54), (129, 62))

  // ---------------------------------------------------------------- controlo (transversal)
  caixa(27, 99, 34, 13, [`src/utils/controlo.py` \ início, fim e falha de cada execução; watermark], fill: cinza)
  caixa(66, 99, 35, 13, [`src/utils/quarentena.py` \ identidade estável + histórico de deteções], fill: cinza)
  seta((83.5, 93), (83.5, 99), tracejado: true)
  rotulo(90.5, 96, 13, [problemas], tam: 5.2pt, fill: none)
  seta((61, 105.5), (66, 105.5), tracejado: true, ponta: false)
  seta((101, 105.5), (129, 105.5), (129, 86), tracejado: true)
  rotulo(116, 102.5, 20, [registos em `ctl`], tam: 5.2pt, fill: none)
})
