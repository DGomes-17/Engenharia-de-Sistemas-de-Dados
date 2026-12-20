// Figura 1.1: talões por semana dos dois casos de 2019 (acerto 3929 e falso positivo 5116).
// Typst nativo, incluído no capítulo com #figure(include …). Valores da tabela «Talões e reposições por semana»
// (<tab-1-7>), que vêm de docs/relatorio/figuras/cap1-2_casos_alerta.sql (DW da execução final de 2026-12-10).
// Só os talões: as reposições (até 905 unidades) ficam na tabela, porque um eixo duplo enganaria.
// Largura = largura útil da página (15 cm); texto a 8–9 pt; a mesma escala nos dois painéis.

#let casos = (
  ("Acerto: produto 3929", (95, 137, 184, 168, 151, 146, 226, 176, 245, 210, 278, 182)),
  ("Falso positivo: produto 5116", (191, 116, 40, 29, 15, 6, 3, 3, 4, 5, 5, 9)),
)
#let tinta = luma(30)
#let tinta2 = rgb("4a4943")
#let grelha = rgb("e6e5e0")
#let eixo = rgb("b7b6ad")
#let cor-visto = rgb("2a78d6")
#let cor-alvo = rgb("9cc3ee")
#let fundo-alvo = rgb("f3f5f9")

#let x0 = 1.1cm
#let folga = 0.5cm
#let largura = (15cm - x0 - folga - 0.05cm) / 2
#let topo = 1.05cm
#let H = 4.2cm
#let ymax = 300
#let py(v) = topo + H * (ymax - v) / ymax
#let em(x, y, corpo) = place(top + left, dx: x, dy: y, corpo)

#box(width: 15cm, height: topo + H + 1.45cm, {
  set text(size: 8pt, fill: tinta, hyphenate: false)
  set par(justify: false)
  em(0cm, topo, box(width: 0.4cm, height: H, align(center + horizon,
    rotate(-90deg, reflow: true, text(fill: tinta2)[Talões por semana]))))
  for v in (0, 100, 200, 300) {
    em(0.4cm, py(v) - 0.17cm, box(width: x0 - 0.55cm, align(right, text(fill: tinta2, str(v)))))
  }
  for (n, (titulo, taloes)) in casos.enumerate() {
    let xa = x0 + n * (largura + folga)
    let slot = largura / 12
    em(xa, -0.05cm, box(width: largura, align(center, text(size: 9pt, weight: "bold", titulo))))
    // faixa do alvo (semanas 3 a 12) e grelha
    em(xa + 2 * slot, topo, rect(width: 10 * slot, height: H, fill: fundo-alvo, stroke: none))
    for v in (100, 200, 300) {
      em(0cm, 0cm, line(start: (xa, py(v)), end: (xa + largura, py(v)), stroke: 0.5pt + grelha))
    }
    for (i, t) in taloes.enumerate() {
      let cor = if i < 2 { cor-visto } else { cor-alvo }
      em(xa + i * slot + slot * 0.15, py(t), rect(width: slot * 0.7, height: H * t / ymax, fill: cor, stroke: none))
      em(xa + i * slot, py(t) - 0.38cm, box(width: slot, align(center, text(fill: tinta2, str(t)))))
      em(xa + i * slot, topo + H + 0.1cm, box(width: slot, align(center, text(fill: tinta2, str(i + 1)))))
    }
    // dia 14: fim do que o modelo vê, previsão do M2 e alerta
    em(0cm, 0cm, line(start: (xa + 2 * slot, topo - 0.15cm), end: (xa + 2 * slot, topo + H),
      stroke: (paint: tinta, thickness: 0.9pt, dash: "dashed")))
    em(xa + 2 * slot + 0.08cm, topo - 0.4cm, text(fill: tinta)[dia 14: alerta do M2])
    em(0cm, 0cm, line(start: (xa, topo + H), end: (xa + largura, topo + H), stroke: 0.6pt + eixo))
    em(0cm, 0cm, line(start: (xa, topo), end: (xa, topo + H), stroke: 0.6pt + eixo))
    em(xa, topo + H + 0.5cm, box(width: largura, align(center, text(fill: tinta2)[Semana desde o lançamento])))
  }
  // legenda comum
  let quadrado(cor) = box(baseline: 0.02cm, rect(width: 0.24cm, height: 0.24cm, fill: cor, stroke: none))
  em(x0, topo + H + 1.0cm, box(width: 15cm - x0, align(center, text(fill: tinta)[
    #quadrado(cor-visto) semanas 1 e 2: o que o modelo vê #h(0.6cm)
    #quadrado(cor-alvo) semanas 3 a 12: o alvo])))
})
