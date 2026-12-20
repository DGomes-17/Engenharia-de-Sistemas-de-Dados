// Primitivas de desenho das Figuras 5.2, 5.6 (fig5_3_modelo_dimensional) e 6.1, em Typst nativo (sem pacotes).
// Coordenadas em milímetros, a partir do canto superior esquerdo do desenho.
//
// Cada figura compila-se sozinha para SVG, e o capítulo usa o SVG, porque a compilação com o logótipo substituto
// só copia imagens da pasta figuras, não ficheiros .typ. Depois de mudar uma figura, a partir da raiz do projeto:
//   typst compile --root docs/relatorio docs/relatorio/figuras/<figura>.typ docs/relatorio/figuras/<figura>.svg

// Página do tamanho exato do desenho, com a letra do relatório (usa-se com `#show: pagina-figura`).
#let pagina-figura(corpo) = {
  set page(width: auto, height: auto, margin: 0pt)
  set text(font: ("Calibri", "Carlito"), lang: "pt", region: "PT", size: 10pt)
  corpo
}

#let borda = rgb("5b6b8c")
#let fundo = rgb("eef2f8")
#let fundo-grupo = rgb("fbf8e6")
#let borda-grupo = rgb("c9bf7a")
// O que a Fase 9 acrescentou (MongoDB e reviews) fica a verde.
#let fundo-novo = rgb("e3f2e5")
#let borda-novo = rgb("4f8a5b")
#let cab-facto = rgb("dbe6f5")
#let cab-dim = rgb("fbe7cf")
#let tinta = rgb("2b2b2b")

// Área de desenho com largura e altura fixas.
#let desenho(largura, altura, corpo) = box(width: largura * 1mm, height: altura * 1mm, corpo)

#let caixa(x, y, w, h, corpo, fill: fundo, stroke: 0.6pt + borda, tam: 6.4pt, alinhar: center + horizon) = place(
  top + left, dx: x * 1mm, dy: y * 1mm,
  block(width: w * 1mm, height: h * 1mm, fill: fill, stroke: stroke, radius: 1.5pt, inset: 2.2pt,
    align(alinhar, text(size: tam, fill: tinta, par(leading: 0.42em, justify: false, corpo)))))

#let novo(x, y, w, h, corpo, tam: 6.4pt) = caixa(x, y, w, h, corpo, fill: fundo-novo, stroke: 0.7pt + borda-novo, tam: tam)

// Moldura de um sistema ou grupo de componentes, com o título em cima.
#let grupo(x, y, w, h, titulo, fill: fundo-grupo, stroke: 0.5pt + borda-grupo) = place(
  top + left, dx: x * 1mm, dy: y * 1mm,
  block(width: w * 1mm, height: h * 1mm, fill: fill, stroke: stroke, radius: 2pt, inset: (x: 3pt, y: 2.4pt),
    align(top + center, text(size: 7pt, weight: "bold", fill: tinta, titulo))))

// Texto solto, centrado em (x, y), com fundo branco para se ler por cima das linhas.
#let rotulo(x, y, w, corpo, tam: 5.6pt, fill: white) = place(
  top + left, dx: (x - w / 2) * 1mm, dy: (y - 1.6) * 1mm,
  box(width: w * 1mm, fill: fill, inset: (x: 0.6pt, y: 0.8pt),
    align(center, text(size: tam, fill: tinta, par(leading: 0.35em, corpo)))))

// Linha quebrada pelos pontos dados, com ponta de seta no último (ponta: false para uma linha simples).
#let seta(..pontos, cor: tinta, espessura: 0.55pt, tracejado: false, ponta: true) = {
  let p = pontos.pos()
  let traco = (paint: cor, thickness: espessura, dash: if tracejado { "dashed" } else { none })
  for i in range(p.len() - 1) {
    let (x1, y1) = p.at(i)
    let (x2, y2) = p.at(i + 1)
    place(top + left, line(start: (x1 * 1mm, y1 * 1mm), end: (x2 * 1mm, y2 * 1mm), stroke: traco))
  }
  if ponta {
    let (x1, y1) = p.at(p.len() - 2)
    let (x2, y2) = p.at(p.len() - 1)
    let a = calc.atan2(x2 - x1, y2 - y1)
    let (c, s) = (calc.cos(a), calc.sin(a))
    let (l, m) = (1.7, 0.65)
    place(top + left, polygon(fill: cor, stroke: none,
      (x2 * 1mm, y2 * 1mm),
      ((x2 - l * c + m * s) * 1mm, (y2 - l * s - m * c) * 1mm),
      ((x2 - l * c - m * s) * 1mm, (y2 - l * s + m * c) * 1mm)))
  }
}

#let ponto(x, y, cor: tinta) = place(top + left, dx: (x - 0.55) * 1mm, dy: (y - 0.55) * 1mm,
  circle(radius: 0.55mm, fill: cor, stroke: none))

// Várias ligações para o mesmo destino por um barramento vertical em x = bx: cada origem (x, y) liga-se ao
// barramento na horizontal (com um ponto na junção) e o barramento liga-se ao destino (dx, dy) com uma seta.
#let barramento(bx, origens, destino, cor: tinta) = {
  let (dx, dy) = destino
  let ys = origens.map(o => o.at(1)) + (dy,)
  for (x, y) in origens {
    seta((x, y), (bx, y), cor: cor, ponta: false)
    ponto(bx, y, cor: cor)
  }
  seta((bx, calc.min(..ys)), (bx, calc.max(..ys)), cor: cor, ponta: false)
  seta((bx, dy), (dx, dy), cor: cor)
}

// Tabela de um modelo relacional: nome no cabeçalho e uma linha por coluna (nome, marca como «PK» ou «FK»).
#let alt-cab = 4.4
#let alt-linha = 2.65
#let altura-tabela(n) = alt-cab + alt-linha * n
// Centro vertical (em mm) da linha i (a contar de 0) de uma tabela desenhada em y.
#let linha-y(y, i) = y + alt-cab + alt-linha * (i + 0.5)

#let tabela(x, y, w, nome, colunas, cabecalho: cab-facto, stroke: 0.6pt + borda) = place(
  top + left, dx: x * 1mm, dy: y * 1mm,
  block(width: w * 1mm, height: altura-tabela(colunas.len()) * 1mm, stroke: stroke, radius: 1pt, clip: true,
    fill: white,
    stack(dir: ttb,
      block(width: 100%, height: alt-cab * 1mm, fill: cabecalho, inset: (x: 2pt),
        align(center + horizon, text(size: 6.3pt, weight: "bold", fill: tinta, nome))),
      ..colunas.map(((col, marca)) => block(width: 100%, height: alt-linha * 1mm, inset: (x: 2pt),
        align(horizon, grid(columns: (1fr, auto),
          text(size: 5.7pt, fill: tinta, col),
          text(size: 5.2pt, fill: rgb("6a6a6a"), marca))))))))
