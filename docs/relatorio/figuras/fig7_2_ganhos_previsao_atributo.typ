// Figura 7.2: ganho de MAE dos modelos por atributo face ao sazonal ingénuo, com IC de 95% (origens de 2019).
// Typst nativo, incluído no capítulo com #figure(include …): substitui o PNG do gerar_fig7_2.py (matplotlib, que não
// estava nas dependências), cujo texto ficava a cerca de 5 pt no PDF.
// Lê ganhos_previsao_atributo.csv, exportado de ml.comparacao_atributo (período de 2019), sem cabeçalho:
// tipo, horizonte, modelo, ganho, IC inferior, IC superior (ganho = 1 − MAE do modelo ÷ MAE do sazonal ingénuo).
// Largura = largura útil da página (15 cm), por isso o texto fica no PDF com o tamanho indicado aqui (8 a 9 pt).
// Os três painéis têm a mesma escala; as ressalvas estão na legenda da figura, no cap. 7.

#let dados = (csv("ganhos_previsao_atributo.csv")
  .map(r => ((r.at(0), r.at(1), r.at(2)).join("|"), (float(r.at(3)), float(r.at(4)), float(r.at(5)))))
  .to-dict())

#let tinta = luma(30)
#let tinta2 = rgb("4a4943")
#let grelha = rgb("e6e5e0")
#let eixo = rgb("b7b6ad")
#let modelos = (
  ("A_MOMENTUM", "Momentum dos talões", rgb("2a78d6"), "circulo"),
  ("A_GT", "Google Trends", rgb("eb6834"), "quadrado"),
  ("A_ETS", "ETS", rgb("1baf7a"), "triangulo"),
)
#let tipos = (("categoria", "Categoria"), ("cor", "Cor"), ("tecido", "Tecido"))
#let horizontes = (("1", "1 semana"), ("4", "4 semanas"), ("8", "8 semanas"))

// geometria (cm): coluna do eixo y, três painéis com a mesma escala, de −55% a +25%
#let x0 = 1.35cm
#let folga = 0.35cm
#let largura = (15cm - x0 - 2 * folga - 0.05cm) / 3
#let topo = 1.15cm
#let H = 6.4cm
#let (ymin, ymax) = (-55, 25)
#let py(v) = topo + H * (ymax - v) / (ymax - ymin)
#let em(x, y, corpo) = place(top + left, dx: x, dy: y, corpo)

#let marca(tipo, cor) = if tipo == "circulo" {
  circle(radius: 0.085cm, fill: cor, stroke: 0.8pt + white)
} else if tipo == "quadrado" {
  rect(width: 0.17cm, height: 0.17cm, fill: cor, stroke: 0.8pt + white)
} else {
  polygon(fill: cor, stroke: 0.8pt + white, (0cm, 0.19cm), (0.1cm, 0cm), (0.2cm, 0.19cm))
}
#let meia(tipo) = if tipo == "triangulo" { 0.1cm } else { 0.085cm }

#let fmt(v) = if v < 0 { "−" + str(-v) } else { str(v) }

#box(width: 15cm, height: topo + H + 0.65cm, {
  set text(size: 8pt, fill: tinta, hyphenate: false)
  set par(justify: false)
  // legenda das séries
  em(x0, 0cm, box(width: 15cm - x0, align(center, {
    for (i, (_, nome, cor, tipo)) in modelos.enumerate() {
      if i > 0 { h(0.6cm) }
      box(width: 0.7cm, height: 0.3cm, baseline: 0.05cm, {
        place(left + horizon, line(length: 0.7cm, stroke: 1.6pt + cor))
        place(center + horizon, marca(tipo, cor))
      })
      h(0.12cm)
      nome
    }
  })))
  // título do eixo y e rótulos das marcas (comuns aos três painéis)
  em(0cm, topo, box(width: 0.45cm, height: H, align(center + horizon,
    rotate(-90deg, reflow: true, text(fill: tinta2)[Ganho de MAE face ao sazonal ingénuo (%)]))))
  for v in range(-50, 21, step: 10) {
    em(0.45cm, py(v) - 0.17cm, box(width: x0 - 0.6cm, align(right, text(fill: tinta2, fmt(v)))))
  }
  for (n, (tipo, nome)) in tipos.enumerate() {
    let xa = x0 + n * (largura + folga)
    let slot = largura / 3
    em(xa, topo - 0.5cm, box(width: largura, align(center, text(size: 9pt, weight: "bold", nome))))
    // grelha horizontal, separadores dos horizontes e linha do zero
    for v in range(-50, 21, step: 10) {
      em(0cm, 0cm, line(start: (xa, py(v)), end: (xa + largura, py(v)), stroke: 0.5pt + grelha))
    }
    for i in (1, 2) {
      em(0cm, 0cm, line(start: (xa + i * slot, topo), end: (xa + i * slot, topo + H), stroke: 0.5pt + grelha))
    }
    em(0cm, 0cm, line(start: (xa, py(0)), end: (xa + largura, py(0)), stroke: 0.9pt + luma(100)))
    em(0cm, 0cm, line(start: (xa, topo), end: (xa, topo + H), stroke: 0.6pt + eixo))
    em(0cm, 0cm, line(start: (xa, topo + H), end: (xa + largura, topo + H), stroke: 0.6pt + eixo))
    for (i, (hz, rot)) in horizontes.enumerate() {
      let xc = xa + slot * (i + 0.5)
      em(xc - slot / 2, topo + H + 0.12cm, box(width: slot, align(center, text(fill: tinta2, rot))))
      for (k, (m, _, cor, forma)) in modelos.enumerate() {
        let (g, lo, hi) = dados.at((tipo, hz, m).join("|"))
        let x = xc + (k - 1) * 0.36cm
        em(0cm, 0cm, line(start: (x, py(hi * 100)), end: (x, py(lo * 100)),
          stroke: (paint: cor, thickness: 1.7pt, cap: "round")))
        em(x - meia(forma), py(g * 100) - meia(forma), marca(forma, cor))
      }
    }
  }
})
