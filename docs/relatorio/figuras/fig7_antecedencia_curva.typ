// Figura do Cap. 7 (secção da antecedência, D-03): curva de espera da regra sem modelo e precisão dos modelos.
// Gráfico desenhado em Typst nativo a partir de dois CSV exportados do DW (execução final de 2026-12-10, só leitura):
//   fig7_curva_espera.csv  <- ml.curva_espera_deteccao  (precisão no top-10% da regra sem modelo por dias de espera)
//   fig7_antecedencia.csv  <- ml.antecedencia_deteccao  (precisão no top-10% de cada modelo e antecedência equivalente)
// Gera o PNG que o capítulo inclui (na raiz do repositório):
//   typst compile --root docs/relatorio/figuras --ppi 180 docs/relatorio/figuras/fig7_antecedencia_curva.typ docs/relatorio/figuras/fig7_antecedencia_curva.png

#set page(width: auto, height: auto, margin: 0.15cm, fill: white)
#set text(font: ("Calibri", "Carlito"), size: 8pt, lang: "pt", region: "PT")

#let curva-espera = (csv("fig7_curva_espera.csv", row-type: dictionary)
  .map(r => (int(r.dias_espera), float(r.precisao_media))))
#let modelos = (csv("fig7_antecedencia.csv", row-type: dictionary)
  .map(r => (r.modelo_codigo, (float(r.prec_top10_modelo), int(r.antecedencia_equivalente_dias))))
  .to-dict())

#let tinta = luma(30)
#let tinta2 = rgb("4a4943")
#let grelha = rgb("e6e5e0")
#let eixo = rgb("b7b6ad")
#let series = (
  ("P_M2_TALOES", "M2 (+ talões D1–14)", rgb("2a78d6")),
  ("P_M3_TALOES_GT", "M3 (+ talões + GT)", rgb("1baf7a")),
  ("P_M0", "M0 (só lançamento)", rgb("eb6834")),
)

#let fmt(v, d: 3) = {
  let s = str(calc.round(v, digits: d))
  let p = s.split(".")
  let dec = if p.len() > 1 { p.at(1) } else { "" }
  while dec.len() < d { dec += "0" }
  p.at(0) + "," + dec
}

// área do gráfico
#let W = 10.5cm
#let H = 5.4cm
#let kmax = 69
#let (ymin, ymax) = (0.3, 0.9)
#let px(k) = W * k / kmax
#let py(v) = H * (ymax - v) / (ymax - ymin)
#let em(x, y, corpo) = place(top + left, dx: x, dy: y, corpo)

#box(width: W + 5.3cm, height: H + 1.3cm, inset: (left: 1.0cm, top: 0.45cm), {
  // grelha e rótulos do eixo y
  for v in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9) {
    em(0cm, 0cm, line(start: (0cm, py(v)), end: (W, py(v)), stroke: 0.5pt + grelha))
    em(-0.75cm, py(v) - 0.17cm, box(width: 0.6cm, align(right, text(fill: tinta2, size: 7.5pt, fmt(v, d: 1)))))
  }
  // eixo x
  em(0cm, 0cm, line(start: (0cm, H), end: (W, H), stroke: 0.6pt + eixo))
  for k in range(0, 70, step: 7) {
    em(0cm, 0cm, line(start: (px(k), H), end: (px(k), H + 0.08cm), stroke: 0.6pt + eixo))
    em(px(k) - 0.3cm, H + 0.12cm, box(width: 0.6cm, align(center, text(fill: tinta2, size: 7.5pt, str(k)))))
  }
  em(0cm, H + 0.5cm, box(width: W, align(center, text(fill: tinta2,
    "Dias de espera depois da origem (lançamento + 14 dias)"))))
  em(-0.95cm, -0.42cm, text(fill: tinta2, "Precisão no top-10%"))

  // modelos: linha horizontal tracejada, rótulo à direita e marca no dia em que a regra os iguala
  for (codigo, nome, cor) in series {
    let (prec, dias) = modelos.at(codigo)
    em(0cm, 0cm, line(start: (0cm, py(prec)), end: (W, py(prec)),
      stroke: (paint: cor, thickness: 1.1pt, dash: (3pt, 2pt))))
    let dy = if codigo == "P_M3_TALOES_GT" { 0.04cm } else { -0.02cm }
    em(W + 0.12cm, py(prec) - 0.19cm + dy, text(size: 7.5pt, fill: tinta, [#nome: #fmt(prec)]))
    if dias > 0 {
      em(0cm, 0cm, line(start: (px(dias), py(prec)), end: (px(dias), H),
        stroke: (paint: cor, thickness: 0.7pt, dash: "dotted")))
      em(px(dias) - 0.09cm, py(prec) - 0.09cm, circle(radius: 0.09cm, fill: cor, stroke: 1pt + white))
      em(px(dias) + 0.06cm, H - 0.38cm, text(size: 7.5pt, fill: tinta, [#dias dias]))
    }
  }

  // regra sem modelo: precisão por dias de espera
  let pts = curva-espera.map(((k, p)) => (px(k), py(p)))
  em(0cm, 0cm, curve(stroke: 1.6pt + tinta, curve.move(pts.at(0)), ..pts.slice(1).map(p => curve.line(p))))

  // legenda
  em(0.2cm, 0.05cm, {
    box(baseline: -0.3em, line(length: 0.6cm, stroke: 1.6pt + tinta))
    h(0.15cm)
    text(size: 7.5pt, fill: tinta, "Regra sem modelo: esperar k dias e ordenar pelas vendas acumuladas")
    linebreak()
    box(baseline: -0.3em, line(length: 0.6cm, stroke: (paint: tinta2, thickness: 1.1pt, dash: (3pt, 2pt))))
    h(0.15cm)
    text(size: 7.5pt, fill: tinta, "Modelo na origem (média dos 4 cortes de 2019)")
  })
})
