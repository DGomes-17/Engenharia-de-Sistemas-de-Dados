#import "cover.typ": cover
#import "template.typ": *
#import "zaza.typ": *

#show: project

// Autores por ordem alfabética
#cover(title: [Deteção Precoce de Tendências e \ Previsão da Procura na _ZAZA_], authors: (
  (name: "Diogo Borges", number: "PG64174"),
  (name: "Diogo Gomes", number: "PG63946"),
  (name: "Hugo Martins", number: "PG64175"),
  (name: "Sérgio Carvalho", number: "PG63711"),
  (name: "Tiago Mendes", number: "PG64031")),
  "Dezembro, 2026")

// Regras próprias do relatório (zaza.typ, ADR-0022): depois da capa, para não mexer nela.
#show: zaza



#set page(numbering: "i", number-align: center)
#counter(page).update(1)

#heading(numbering: none, outlined: false)[Resumo]
// --- Palavras-chave ---
#let keywords = (
  "Deteção Precoce de Tendências",
  "Previsão da Procura",
  [_Data Warehouse_],
  "Modelação Dimensional",
  "ETL",
  "MongoDB",
  "Moda Rápida",
  "Séries Temporais",
)

O presente relatório documenta a conceção, a implementação e a avaliação de um sistema de dados para a deteção precoce de tendências e a previsão da procura na _ZAZA_, uma retalhista de moda rápida. O projeto surge da necessidade de antecipar quais os produtos e os atributos de moda (categoria, cor e tecido) que vão ter procura forte, para apoiar as decisões de compra, reposição e marketing.

O sistema integra fontes heterogéneas numa arquitetura em camadas: uma base de dados relacional que simula o sistema operacional da empresa, com vendas, clientes, descontos e reposições; séries de tendências de pesquisa online, em ficheiros estruturados; e opiniões de clientes sobre produtos de moda, em documentos JSON semiestruturados guardados numa base documental MongoDB. Um processo de extração, transformação e carga em Python povoa um _data warehouse_ dimensional em PostgreSQL, modelado segundo a abordagem de Kimball. O processo tem carga incremental por data de referência, regras de qualidade com quarentena e regras que impedem os modelos de usar informação futura. Micro-lotes semanais demonstram a atualização regular do sistema. A camada analítica calcula indicadores de tendência, deteta situações extraordinárias, identifica precocemente os produtos com procura forte e prevê a procura por categoria, cor e tecido. Os resultados são apresentados em sete dashboards no Metabase, com acesso só de leitura e contas por perfil de utilização.

As compras dos clientes fidelizados nos primeiros 14 dias de venda melhoram a deteção dos produtos com procura forte (o WAPE desce de 0,482 para 0,412). O _momentum_ recente melhora a previsão a uma semana. As pesquisas online e as opiniões de clientes não melhoraram a previsão. Estes ganhos ainda não foram confirmados num período de avaliação independente.

O sistema foi validado com 308 testes automáticos e por uma auditoria que o reproduziu de raiz num ambiente isolado. O desenvolvimento recorreu de forma substancial a inteligência artificial generativa, como se declara no Capítulo 3.

#v(1em)
*Área de Aplicação:* Engenharia de Dados, _Business Intelligence_ e Previsão da Procura no Retalho.

*Palavras-Chave:* #keywords.join(", ").

#include "capitulos/abstract.typ"


#show outline: it => {
    show heading: set text(size: 18pt)
    it
}

#{
  show outline.entry.where(level: 1): it => {
    v(5pt)
    strong(it)
  }

  outline(
    title: [Índice],
   // indent: true,
  )
}


#v(-0.4em)
#outline(
  title: none,
  target: figure.where(kind: "attachment"),
  indent: n => 1em,
)

#outline(
  title: [Lista de Figuras],
  target: figure.where(kind: image),
)

#outline(
  title: [Lista de Tabelas],
  target: figure.where(kind: table),
)

#let caixa(titulo, corpo) = rect(width: 100%, inset: 5pt, radius: 3pt, stroke: 0.6pt)[
  #align(center)[#text(weight: "bold", size: 8.5pt)[#titulo]]
  #v(-2pt)
  #text(size: 7.5pt)[#corpo]
]
#include "capitulos/siglas.typ"

// Make the page counter reset to 1
#set page(numbering: "1", number-align: center)
#counter(page).update(1)

// Capítulos, referências e anexos (convertidos do Markdown, ADR-0022)
#include "capitulos/cap1.typ"
#include "capitulos/cap2.typ"
#include "capitulos/cap3.typ"
#include "capitulos/cap4.typ"
#include "capitulos/cap5.typ"
#include "capitulos/cap6.typ"
#include "capitulos/cap7.typ"
#include "capitulos/cap8.typ"
#include "capitulos/cap9.typ"
#include "capitulos/cap10.typ"
#include "capitulos/referencias.typ"
#include "anexos/indice.typ"
#include "anexos/A.typ"
#include "anexos/B.typ"
#include "anexos/C.typ"
#include "anexos/D.typ"
#include "anexos/E.typ"
#include "anexos/F.typ"
#include "anexos/G.typ"
#include "anexos/H.typ"
#include "anexos/I.typ"
