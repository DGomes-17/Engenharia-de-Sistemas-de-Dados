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
  [_Big Data_],
  [_Data Warehouse_],
  "Modelação Dimensional",
  "ETL",
  "MongoDB",
  "Moda Rápida",
  "Séries Temporais",
)

O presente relatório documenta a conceção, a implementação e a avaliação de um sistema de dados para a deteção precoce de tendências e a previsão da procura na _ZAZA_, uma retalhista de moda rápida idealizada que usa os dados reais da cadeia italiana Nuna Lie (conjunto Visuelle 2.0). O objetivo é antecipar que produtos e que atributos de moda (categoria, cor e tecido) vão ter procura forte, para apoiar as decisões de compra, reposição e marketing. O cenário enquadra-se nos 5 V do _big data_: a variedade e a veracidade são reais; o volume é real, mas moderado, e cabe num computador; a velocidade é emulada com micro-lotes semanais.

O sistema integra fontes estruturadas, semiestruturadas e externas. Uma base relacional em PostgreSQL simula o sistema operacional da empresa, com talões, relatório de vendas, descontos e reposições. As séries do Google Trends medem o interesse de pesquisa online. Cerca de 1,28 milhões de opiniões de clientes da Amazon sobre produtos de moda, em documentos JSON, ficam numa base documental MongoDB. Um processo de extração, transformação e carga em Python, incremental por data de referência, com regras de qualidade, quarentena e regras contra o uso de informação futura, povoa um _data warehouse_ em estrela, modelado segundo a abordagem de Kimball. A camada analítica calcula indicadores de crescimento, aceleração e situações extraordinárias, identifica ao 14.º dia de venda os produtos com procura forte e prevê a procura por atributo a 1, 4 e 8 semanas. Os resultados chegam aos utilizadores em sete dashboards no Metabase, só de leitura e com uma conta por perfil de utilização; um oitavo dashboard acompanha os micro-lotes numa base de demonstração separada. Os quatro serviços correm em Docker Compose, num só computador.

Na execução final, as compras dos clientes fidelizados nos primeiros 14 dias melhoram a deteção dos produtos com procura forte: face a um modelo que só conhece a informação de lançamento e a distribuição decidida até ao dia 14, a WAPE desce de 0,490 para 0,426 nos cortes de 2019, e a vantagem repete-se, em média, nos quatro cortes de 2018 que não serviram para escolher o desenho (de 0,509 para 0,434). Nas origens de 2019, que orientaram o desenho, o _momentum_ recente melhora a previsão a uma semana; o ganho não se repete no 2.º semestre de 2018 (a hipótese, registada antes de correr, foi refutada) nem de dezembro de 2019 a fevereiro de 2020. Os resultados negativos são apresentados com o mesmo destaque: o Google Trends não trouxe um ganho consistente e as opiniões de clientes não melhoraram a previsão; em 2018, para escolher os 10% de produtos de topo, o modelo não superou uma regra simples sem modelo (precisão de 0,456 contra 0,506; a hipótese H2 foi refutada); e, nos cortes de 2019, só um em cada três alertas acertou no top-10% (33,1%, contra 10% ao acaso). Os ganhos de 2019 não são uma validação independente, e os de 2018 só o são em parte.

O sistema foi validado com 969 dos 970 testes automáticos aprovados (19/12/2026; o outro ficou ignorado), verificadores só de leitura por fase e reproduções a partir dos scripts, uma delas com o Metabase, num ambiente isolado; as reproduções são do sistema de 31/10 e de 07--08/11/2026, anterior ao MongoDB e aos micro-lotes. O grupo reproduziu de raiz o sistema final a 15/12/2026, na mesma máquina («não equivalente» pela regra registada antes, só pelos fins de linha no registo dos scripts SQL aplicados, com as tabelas de negócio iguais), e um membro do grupo reproduziu-o a 19/12/2026 noutra máquina, seguindo o README (critério cumprido, com desvios). O desenvolvimento recorreu de forma substancial a inteligência artificial generativa, como se declara no #ref(<cap-3>).

#v(1em)
*Área de Aplicação:* Engenharia de Dados, _Business Intelligence_ e Previsão da Procura no Retalho.

*Palavras-Chave:* #keywords.join(", ").

#include "capitulos/abstract.typ"
#include "capitulos/conformidade.typ"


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
#include "anexos/J.typ"
