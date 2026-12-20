// Primitivas dos esquemas de factos no Dimensional Fact Model (DFM) de Golfarelli, Maio e Rizzi (1998),
// em Typst nativo (sem pacotes), para as figuras fig5_dfm_internos, fig5_dfm_externos e fig5_dfm_analiticos.
// Segue a notação da Fig. 1 do artigo (esquema SALE), a preto e branco:
//   - facto: caixa com o nome (em maiúsculas) e, por baixo de uma linha, as medidas;
//   - atributo dimensional: círculo vazio com o nome ao lado; dimensão = círculo ligado ao facto;
//   - arco -to-one: linha contínua; arco opcional: traço perpendicular a meio do arco;
//   - atributo não dimensional: linha terminal, sem círculo, com o nome sublinhado pela própria linha;
//   - convergência: seta no atributo onde chegam dois caminhos;
//   - exceção de aditividade: linha tracejada da medida à dimensão, com os operadores permitidos
//     (sem rótulo: a medida não se agrega nessa dimensão; «+» e operadores: soma-se e admite também esses).
// Duas convenções de desenho que o artigo não tem, para não multiplicar linhas (explicadas na legenda):
//   - uma chaveta junto à caixa agrupa medidas consecutivas com as mesmas exceções, e a linha sai da chaveta;
//   - linhas tracejadas podem partilhar o troço final até à dimensão; um ponto marca cada junção.
// Coordenadas em milímetros, a partir do canto superior esquerdo do desenho.
//
// Cada figura define o desenho em `figura`, que o cap5.typ importa e inclui em Typst nativo: o texto fica texto
// (pesquisável) e o PDF não cresce, ao contrário de um SVG, em que cada letra é um traçado (com os três SVG, o
// relatório passava dos 15 MB). Compilada sozinha, a figura dá o SVG, para pré-visualização e apresentação:
//   typst compile --root docs/relatorio --font-path docs/relatorio/fonts
//     docs/relatorio/figuras/<figura>.typ docs/relatorio/figuras/<figura>.svg

// Tamanho da letra e parágrafo do desenho; aplicam-se dentro do relatório e na compilação isolada.
// A família da letra vem do template.typ no relatório (Calibri ou, sem ela, Carlito, com as mesmas métricas).
#let estilo-dfm(corpo) = {
  set text(lang: "pt", region: "PT", size: 6.3pt, fill: black)
  set par(leading: 0.3em, justify: false)
  corpo
}

// Página do tamanho do desenho e a Carlito, só para a compilação isolada (SVG). Só a Carlito, e não a lista do
// template.typ: o cap5.typ importa este módulo, e um nome de letra que falte dá um aviso do Typst na compilação
// com as fontes do modelo, que não têm a Calibri.
#let pagina-dfm(corpo) = {
  set page(width: auto, height: auto, margin: 0pt)
  set text(font: "Carlito")
  corpo
}

#let tinta = black
#let espessura = 0.5pt
#let raio = 0.8 // raio dos círculos (mm)
#let t-nome = 6.3pt // atributos e medidas
#let t-facto = 7pt // nome do facto
#let t-op = 6.3pt // operadores de agregação (o mesmo tamanho dos nomes)
#let tracejado = (1.5pt, 1pt)

// Área de desenho com largura e altura fixas, com a letra do desenho.
#let desenho(largura, altura, corpo) = estilo-dfm(
  block(width: largura * 1mm, height: altura * 1mm, breakable: false, corpo))

// Desloca um bloco de desenho (para centrar um esquema sem mudar as suas coordenadas).
#let deslocar(dx, dy, corpo) = place(top + left, dx: dx * 1mm, dy: dy * 1mm,
  box(width: 300mm, height: 300mm, corpo))

#let _seg(a, b, dash: none, esp: espessura) = place(top + left, line(
  start: (a.at(0) * 1mm, a.at(1) * 1mm), end: (b.at(0) * 1mm, b.at(1) * 1mm),
  stroke: (paint: tinta, thickness: esp, dash: dash)))

// Conteúdo ancorado num ponto: `ancora` (alinhamento 2D) diz que ponto do conteúdo fica em (x, y).
// As linhas de um rótulo com várias linhas alinham-se pelo mesmo lado.
#let em(x, y, ancora, corpo) = context {
  let s = measure(corpo)
  let hx = if ancora.x == left { 0 } else if ancora.x == right { 1 } else { 0.5 }
  let vy = if ancora.y == top { 0 } else if ancora.y == bottom { 1 } else { 0.5 }
  place(top + left, dx: x * 1mm - hx * s.width, dy: y * 1mm - vy * s.height,
    box(width: s.width, height: s.height, align(ancora.x, corpo)))
}

// ---------------------------------------------------------------- atributos dimensionais
// Círculo em (x, y) com o nome do lado indicado: "d" direita, "e" esquerda, "c" cima, "b" baixo,
// "cd", "ce", "bd", "be" nas diagonais. dx e dy deslocam só o nome.
#let no(x, y, nome, lado: "d", dx: 0, dy: 0) = {
  place(top + left, dx: (x - raio) * 1mm, dy: (y - raio) * 1mm,
    circle(radius: raio * 1mm, fill: white, stroke: espessura + tinta))
  let g = raio + 0.5
  let t = text(size: t-nome, nome)
  let (x, y) = (x + dx, y + dy)
  if lado == "d" { em(x + g, y, left + horizon, t) }
  else if lado == "e" { em(x - g, y, right + horizon, t) }
  else if lado == "c" { em(x, y - g - 0.35, bottom + center, t) }
  else if lado == "b" { em(x, y + g, top + center, t) }
  else if lado == "cd" { em(x + 0.45, y - raio - 0.35, bottom + left, t) }
  else if lado == "ce" { em(x - 0.45, y - raio - 0.35, bottom + right, t) }
  else if lado == "bd" { em(x + 0.45, y + raio + 0.3, top + left, t) }
  else if lado == "be" { em(x - 0.45, y + raio + 0.3, top + right, t) }
}

// ---------------------------------------------------------------- arcos
// Arco -to-one de a para b (centros dos círculos, ou um ponto da caixa do facto).
// opcional: traço perpendicular na fração t do arco; seta: ponta em b, encostada ao círculo (convergência).
#let arco(a, b, opcional: false, t: 0.5, seta: false) = {
  let (x1, y1) = a
  let (x2, y2) = b
  let (vx, vy) = (x2 - x1, y2 - y1)
  let l = calc.sqrt(vx * vx + vy * vy)
  let (ux, uy) = (vx / l, vy / l)
  if seta {
    let (tx, ty) = (x2 - ux * raio, y2 - uy * raio)
    let (c, m) = (1.7, 0.6)
    let (bx, by) = (tx - ux * c, ty - uy * c)
    _seg(a, (bx + ux * 0.3, by + uy * 0.3))
    place(top + left, polygon(fill: tinta, stroke: none,
      (tx * 1mm, ty * 1mm),
      ((bx - uy * m) * 1mm, (by + ux * m) * 1mm),
      ((bx + uy * m) * 1mm, (by - ux * m) * 1mm)))
  } else {
    _seg(a, b)
  }
  if opcional {
    let (mx, my) = (x1 + vx * t, y1 + vy * t)
    let h = 0.95
    _seg((mx - uy * h, my + ux * h), (mx + uy * h, my - ux * h))
  }
}

// Atributo não dimensional: linha de a até p e, a partir de p, o traço que sublinha o nome
// (lado "d": o nome fica à direita de p; "e": à esquerda).
#let naodim(a, p, nome, lado: "d", opcional: false, t: 0.5) = {
  arco(a, p, opcional: opcional, t: t)
  context {
    let c = text(size: t-nome, nome)
    let w = measure(c).width / 1mm + 0.5
    let (x, y) = p
    if lado == "d" {
      _seg((x, y), (x + w, y))
      em(x + 0.25, y - 0.6, bottom + left, c)
    } else {
      _seg((x - w, y), (x, y))
      em(x - 0.25, y - 0.6, bottom + right, c)
    }
  }
}

// ---------------------------------------------------------------- facto
// f = (x, y, w, nome, medidas): caixa com o canto superior esquerdo em (x, y) e largura w.
#let hc = 4.9 // altura da faixa do nome
#let hr = 2.85 // altura de cada medida
#let folga = 1.1
#let alt-facto(f) = hc + hr * f.medidas.len() + folga
// Centro vertical da medida i (a contar de 0).
#let my(f, i) = f.y + hc + folga / 2 + hr * (i + 0.5)
#let esq(f) = f.x
#let dir(f) = f.x + f.w
#let topo(f) = f.y
#let base(f) = f.y + alt-facto(f)
#let cx(f) = f.x + f.w / 2
#let ynome(f) = f.y + hc / 2

#let caixa-facto(f) = {
  place(top + left, dx: f.x * 1mm, dy: f.y * 1mm,
    rect(width: f.w * 1mm, height: alt-facto(f) * 1mm, fill: white, stroke: espessura + tinta))
  _seg((f.x, f.y + hc), (f.x + f.w, f.y + hc))
  em(cx(f), ynome(f), center + horizon, text(size: t-facto, f.nome))
  for (i, m) in f.medidas.enumerate() {
    em(f.x + 1.4, my(f, i), left + horizon, text(size: t-nome, m))
  }
}

// ---------------------------------------------------------------- aditividade
// Linha tracejada pelos pontos dados (da medida até à dimensão).
#let agreg(..pontos) = {
  let p = pontos.pos()
  for i in range(p.len() - 1) { _seg(p.at(i), p.at(i + 1), dash: tracejado) }
}

// Operadores de agregação, ancorados em (x, y).
#let ops(x, y, corpo, ancora: bottom + left) = em(x, y, ancora, text(size: t-op, corpo))

// Junção de linhas tracejadas.
#let juncao(x, y) = place(top + left, dx: (x - 0.42) * 1mm, dy: (y - 0.42) * 1mm,
  circle(radius: 0.42mm, fill: tinta, stroke: none))

// Chaveta que agrupa as medidas i0 a i1 (inclusive) do facto f, do lado "d" ou "e" da caixa.
#let prof-chave = 0.75
#let chave(f, i0, i1, lado: "d") = {
  let s = if lado == "d" { 1 } else { -1 }
  let x = if lado == "d" { dir(f) + 0.45 } else { esq(f) - 0.45 }
  let y1 = my(f, i0) - hr * 0.42
  let y2 = my(f, i1) + hr * 0.42
  let ym = (y1 + y2) / 2
  let d = prof-chave
  let pt(px, py) = (px * 1mm, py * 1mm)
  place(top + left, curve(stroke: 0.45pt + tinta,
    curve.move(pt(x, y1)),
    curve.quad(pt(x + s * d, y1), pt(x + s * d, y1 + d)),
    curve.line(pt(x + s * d, ym - d)),
    curve.quad(pt(x + s * d, ym), pt(x + 2 * s * d, ym)),
    curve.quad(pt(x + s * d, ym), pt(x + s * d, ym + d)),
    curve.line(pt(x + s * d, y2 - d)),
    curve.quad(pt(x + s * d, y2), pt(x, y2)),
  ))
}
// Ponta da chaveta (onde começa a linha tracejada).
#let ponta(f, i0, i1, lado: "d") = {
  let ym = (my(f, i0) + my(f, i1)) / 2
  if lado == "d" { (dir(f) + 0.45 + 2 * prof-chave, ym) } else { (esq(f) - 0.45 - 2 * prof-chave, ym) }
}
// Ponto da caixa à altura da medida i (onde começa a linha de uma só medida).
#let lado-med(f, i, lado: "d") = if lado == "d" { (dir(f), my(f, i)) } else { (esq(f), my(f, i)) }

// ================================================================ hierarquias partilhadas
// Hierarquia do produto, igual nos quatro esquemas que a usam, com o produto em p.
// Os arcos para estação, categoria, cor e tecido e para os dois não dimensionais são opcionais.
#let hier-produto(p) = {
  let (x, y) = p
  let est = (x - 9, y - 9)
  let tipo = (x - 19, y - 12)
  let ano = (x - 13, y - 16.5)
  let cat = (x - 1, y - 13.5)
  let cor = (x + 6, y - 13.5)
  let tec = (x + 12, y - 9)
  arco(p, est, opcional: true)
  arco(est, tipo)
  arco(est, ano)
  arco(p, cat, opcional: true)
  arco(p, cor, opcional: true)
  arco(p, tec, opcional: true)
  naodim(p, (x - 10, y - 3.2), [data de lançamento], lado: "e", opcional: true)
  naodim(p, (x - 10, y + 2.6), [origem da data de lançamento], lado: "e", opcional: true)
  no(..est, [estação], lado: "be", dy: 0.1)
  no(..tipo, [tipo de estação], lado: "e")
  no(..ano, [ano da estação], lado: "e")
  no(..cat, [categoria], lado: "c")
  no(..cor, [cor], lado: "c")
  no(..tec, [tecido], lado: "d")
  no(..p, [produto], lado: "bd")
}

// Hierarquia do atributo, igual nos quatro esquemas que a usam, com o atributo em a:
// tipo de atributo e três atributos não dimensionais. com-tipo: false quando o tipo de atributo é desenhado
// à parte (vértice de convergência na PREVISÃO DE ATRIBUTO).
#let hier-atributo(a, rotulo: "ce", com-tipo: true) = {
  let (x, y) = a
  let tipo = (x + 10, y - 5.5)
  if com-tipo { arco(a, tipo) }
  naodim(a, (x + 6.5, y + 0.4), [termo de pesquisa])
  naodim(a, (x + 6.5, y + 4.6), [termo ambíguo])
  naodim(a, (x + 6.5, y + 8.8), [qualidade da série GT])
  if com-tipo { no(..tipo, [tipo de atributo], lado: "d") }
  no(..a, [atributo], lado: rotulo)
}

// Semana com a hierarquia partilhada dos factos semanais (ano ISO e n.º da semana), à esquerda de s.
#let hier-semana(s, rotulo: "cd") = {
  let (x, y) = s
  let ai = (x - 10.5, y - 4.5)
  let ns = (x - 10.5, y + 4.5)
  arco(s, ai)
  arco(s, ns)
  no(..ai, [ano ISO], lado: "e")
  no(..ns, [n.º da semana], lado: "e")
  no(..s, [semana], lado: rotulo)
}

// Hierarquia do modelo, igual nos dois esquemas de previsão, à esquerda do modelo em m:
// código, com família, uso do Google Trends e uso dos talões, e dois atributos não dimensionais.
#let hier-modelo(m, rotulo: "b") = {
  let (x, y) = m
  let cod = (x - 9.5, y)
  let fam = (x - 20, y - 5)
  let gt = (x - 21.5, y + 0.5)
  let tal = (x - 19.5, y + 6)
  arco(m, cod)
  arco(cod, fam)
  arco(cod, gt)
  arco(cod, tal)
  naodim(cod, (x - 11.5, y - 8), [nome do modelo], lado: "e")
  naodim(cod, (x - 11.5, y - 11.8), [variáveis], lado: "e")
  no(..fam, [família], lado: "e")
  no(..gt, [usa Google Trends], lado: "e")
  no(..tal, [usa talões], lado: "e")
  no(..cod, [código], lado: "bd")
  no(..m, [modelo], lado: rotulo)
}

