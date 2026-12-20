// Primitivas de desenho em Typst nativo para as figuras dos capítulos 3 e 4 (sem pacotes nem downloads).
// Coordenadas em centímetros, a partir do canto superior esquerdo da tela. Usado por fig3_2, fig3_3 e fig4_1.

#let tinta = rgb("1f2937")
#let cinza = rgb("6b7280")
#let traco = rgb("374151")

#let cores = (
  ficheiro: rgb("fde7cf"),   // ficheiros e fontes de dados
  python: rgb("dbeafe"),     // programas Python
  docker: rgb("d1fae5"),     // contentores Docker Compose
  pessoas: rgb("eef0f3"),    // perfis e utilizadores
  real: rgb("d1fae5"),       // dados reais
  simulado: rgb("dbeafe"),   // papel simulado com dados reais
  sistema: rgb("fef3c7"),    // componentes do sistema de dados
  controlo: rgb("fff7d6"),   // controlo transversal
)

// Tela de desenho com tamanho fixo; tudo o que está dentro é posicionado com place().
// O código (nomes de ficheiros, bases e serviços) sai em letra monoespaçada simples, sem a caixa cinzenta do modelo.
#let tela(largura, altura, corpo) = block(width: largura * 1cm, height: altura * 1cm, breakable: false, {
  show raw: it => text(font: "DejaVu Sans Mono", size: 1.0em, it.text)
  corpo
})

// Caixa com texto centrado. `tracejado` desenha o contorno a tracejado (componente em falta ou proposto).
#let caixa(x, y, w, h, corpo, fundo: white, tracejado: false, cor-texto: tinta, tam: 6.6pt, raio: 2.5pt) = place(
  top + left, dx: x * 1cm, dy: y * 1cm,
  rect(
    width: w * 1cm, height: h * 1cm, fill: fundo, radius: raio, inset: (x: 2.5pt, y: 1.5pt),
    stroke: (paint: if tracejado { cinza } else { traco }, thickness: 0.6pt, dash: if tracejado { "dashed" } else { none }),
    align(center + horizon, {
      set par(justify: false, leading: 0.42em, spacing: 0.6em)
      set text(size: tam, fill: cor-texto, hyphenate: false)
      corpo
    }),
  ),
)

// Texto solto, centrado na largura dada (títulos de colunas e rótulos).
#let texto(x, y, w, corpo, tam: 6.4pt, cor: cinza, peso: "regular", fundo: none) = place(
  top + left, dx: x * 1cm, dy: y * 1cm,
  box(width: w * 1cm, align(center, box(fill: fundo, inset: (x: 1.5pt, y: 0.8pt), {
    set par(justify: false, leading: 0.4em, spacing: 0.5em)
    set text(size: tam, fill: cor, weight: peso, hyphenate: false)
    corpo
  }))),
)

// Ponta de seta em (px, py), a apontar na direção (ux, uy) (vetor unitário).
#let _ponta(px, py, ux, uy, cor) = {
  let l = 0.17
  let w = 0.065
  place(top + left, polygon(fill: cor, stroke: none,
    (px * 1cm, py * 1cm),
    ((px - l * ux + w * uy) * 1cm, (py - l * uy - w * ux) * 1cm),
    ((px - l * ux - w * uy) * 1cm, (py - l * uy + w * ux) * 1cm)))
}

// Seta de (x1, y1) para (x2, y2). `duas`: pontas nos dois extremos; `tracejada`: fluxo proposto ou de controlo.
#let seta(x1, y1, x2, y2, cor: traco, tracejada: false, duas: false, ponta: true, espessura: 0.65pt) = {
  let dx = x2 - x1
  let dy = y2 - y1
  let n = calc.sqrt(dx * dx + dy * dy)
  let ux = dx / n
  let uy = dy / n
  let recuo = if ponta { 0.15 } else { 0 }
  let (sx, sy) = if duas { (x1 + 0.15 * ux, y1 + 0.15 * uy) } else { (x1, y1) }
  place(top + left, line(start: (sx * 1cm, sy * 1cm), end: ((x2 - recuo * ux) * 1cm, (y2 - recuo * uy) * 1cm),
    stroke: (paint: cor, thickness: espessura, dash: if tracejada { "dashed" } else { none })))
  if ponta { _ponta(x2, y2, ux, uy, cor) }
  if duas { _ponta(x1, y1, -ux, -uy, cor) }
}

// Linha sem ponta (barramentos e ligações de controlo).
#let linha(x1, y1, x2, y2, cor: traco, tracejada: false, espessura: 0.65pt) = seta(
  x1, y1, x2, y2, cor: cor, tracejada: tracejada, ponta: false, espessura: espessura)

// Entrada de legenda: amostra de cor e texto.
#let item-legenda(x, y, fundo, corpo, tracejado: false, tam: 6.2pt) = {
  place(top + left, dx: x * 1cm, dy: y * 1cm, rect(width: 0.45cm, height: 0.28cm, fill: fundo, radius: 1pt,
    stroke: (paint: if tracejado { cinza } else { traco }, thickness: 0.5pt, dash: if tracejado { "dashed" } else { none })))
  place(top + left, dx: (x + 0.6) * 1cm, dy: (y - 0.02) * 1cm, text(size: tam, fill: tinta, corpo))
}
