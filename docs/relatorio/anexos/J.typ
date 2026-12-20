// Anexo J — topo de cada dashboard do Metabase, ampliado em página horizontal (E30, 19/12/2026).
// As imagens são as das Figuras do cap. 7 (fig7_3 a fig7_9), recortadas pelas linhas de corte de
// capturas_dashboards.json: o PDF guarda cada imagem uma só vez, por isso o anexo não aumenta o tamanho do PDF.
#import "../zaza.typ": *

#let capturas = json("../figuras/capturas_dashboards.json").figuras
// Largura útil da página horizontal: 29,7 cm menos as margens de 3 cm.
#let largura-util = 23.7cm
// Topo do dashboard: até à última linha de corte (entre filas de cartões) a 1 000 px ou menos, à largura útil, ou mais
// estreito se a altura dada o pedir.
#let topo(nome, altura-max) = {
  let f = capturas.at(nome)
  let corte = f.cortes.filter(y => y <= 1000).last()
  let largura = calc.min(largura-util, altura-max * f.largura / corte)
  // A imagem leva a largura e a altura explícitas: só com a largura, o Typst ajustá-la-ia à altura do bloco
  // (fit: "cover") e mostraria o meio da captura, não o topo.
  align(center, block(clip: true, width: largura, height: largura * corte / f.largura,
    image("../figuras/" + nome + ".jpg", width: largura, height: largura * f.altura / f.largura)))
}

#inicio-anexo("J")
#paisagem[
#attachment(caption: [Dashboards do Metabase: o topo de cada um, ampliado], numbering: "A")[

Este anexo repete, em página horizontal, o topo de cada dashboard das Figuras #ref(<fig-7-3>, supplement: none) a #ref(<fig-7-9>, supplement: none) (#ref(<sec-7-7>)): o título, os filtros, os textos «Para que serve» e «Como usar», os avisos e os indicadores do topo. A imagem é a da figura, cortada entre duas filas de cartões, e não há numeração nova de figuras. A esta escala (21 a 23,7 cm de largura), o texto corrido fica com 6 a 7 pt e lê-se sem ampliar; o resto de cada dashboard está na figura do capítulo.

#block(breakable: false)[
=== J.1 --- Dashboard 1: tendências por categoria, cor e tecido (topo da #ref(<fig-7-3>))
#topo("fig7_3_dashboard1_tendencias", 12.6cm)
]

#block(breakable: false)[
=== J.2 --- Dashboard 2: deteção precoce e alertas (topo da #ref(<fig-7-4>))
#topo("fig7_4_dashboard2_deteccao", 14.5cm)
]

#block(breakable: false)[
=== J.3 --- Dashboard 3: previsões e valores observados (topo da #ref(<fig-7-5>))
#topo("fig7_5_dashboard3_previsoes", 14.5cm)
]

#block(breakable: false)[
=== J.4 --- Dashboard 4: avaliação e comparação dos modelos (topo da #ref(<fig-7-6>))
#topo("fig7_6_dashboard4_avaliacao", 14.5cm)
]

#block(breakable: false)[
=== J.5 --- Dashboard 5: procura e Google Trends (topo da #ref(<fig-7-7>))
#topo("fig7_7_dashboard5_google_trends", 14.5cm)
]

#block(breakable: false)[
=== J.6 --- Dashboard 6: qualidade dos dados e quarentena (topo da #ref(<fig-7-8>))
#topo("fig7_8_dashboard6_qualidade", 14.5cm)
]

#block(breakable: false)[
=== J.7 --- Dashboard 7: planeamento e reposição por loja (topo da #ref(<fig-7-9>))
#topo("fig7_9_dashboard7_loja", 14.5cm)
]
] <anexo-j>
]
