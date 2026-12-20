// Figura do Cap. 7 (secção 7.3, P-14): ganho de MAE do A_MOMENTUM face ao sazonal ingénuo puro, origem a origem.
// Typst nativo, incluído no capítulo com #figure(include …), com a largura útil da página (15 cm): é a figura
// docs/auditoria/2026-12-14-excelencia/E52a_ganho_por_origem.typ, redimensionada para o texto ficar legível no PDF.
// Lê fig7_ganho_por_origem.csv: as 492 linhas do A_MOMENTUM de E52a_ganho_por_origem.csv (gravado por
// `python -m src.analise.experiencia_descritivas --parte a`, só leitura de dw.fact_previsao), com as colunas tipo,
// horizonte, origem, período, n, ganho e ganho móvel de 4 origens, sem mudar nenhum valor.
// 9 painéis (3 tipos × 3 horizontes): pontos = ganho por origem (1 − Σe/Σe0 nos termos emparelhados); linha = ganho
// móvel das 4 origens que terminam na origem (razão de somas); referência em 0; tracejado = separação entre as origens
// de 2019 (até 2019-12-16) e as de 2019-12-23 a 2020-02. O eixo y é comum aos 9 painéis.

#let data(s) = {
  let p = s.split("-").map(int)
  datetime(year: p.at(0), month: p.at(1), day: p.at(2))
}
#let pontos = csv("fig7_ganho_por_origem.csv", row-type: dictionary).map(r => (
  tipo: r.tipo, h: int(r.horizonte), dia: data(r.origem),
  ganho: float(r.ganho), movel: if r.ganho_movel_4 == "" { none } else { float(r.ganho_movel_4) },
  periodo: r.periodo,
))

#let d0 = data("2019-01-07")
#let d1 = data("2020-02-10")
#let fronteira = data("2019-12-19")             // entre 2019-12-16 e 2019-12-23
#let valores = pontos.map(p => p.ganho) + pontos.filter(p => p.movel != none).map(p => p.movel)
#let ymin = calc.floor(calc.min(..valores, 0) * 4) / 4
#let ymax = calc.ceil(calc.max(..valores, 0) * 4) / 4

#let tinta = luma(30)
#let tinta2 = rgb("4a4943")
#let grelha = rgb("e6e5e0")
#let eixo = rgb("b7b6ad")
#let cor-2019 = rgb("2a78d6")
#let cor-2020 = rgb("eb6834")

#let W = 3.95cm
#let H = 2.6cm
#let px(d) = W * (d - d0).days() / (d1 - d0).days()
#let py(v) = H * (ymax - v) / (ymax - ymin)
#let em(x, y, corpo) = place(top + left, dx: x, dy: y, corpo)
#let fmt(v) = str(v).replace(".", ",").replace("-", "−")
#let marcas-y = range(int(ymin * 4), int(ymax * 4) + 1).map(k => k / 4).filter(v => calc.rem(int(v * 4), 2) == 0)

#let painel(tipo, h) = box(width: W + 0.98cm, height: H + 0.95cm, inset: (left: 0.85cm, top: 0.4cm), {
  for v in marcas-y {
    em(0cm, 0cm, line(start: (0cm, py(v)), end: (W, py(v)), stroke: 0.4pt + grelha))
    em(-0.8cm, py(v) - 0.16cm, box(width: 0.7cm, align(right, text(fill: tinta2, size: 7pt, fmt(v)))))
  }
  em(0cm, 0cm, line(start: (0cm, py(0)), end: (W, py(0)), stroke: 0.8pt + tinta2))
  em(0cm, 0cm, line(start: (px(fronteira), 0cm), end: (px(fronteira), H),
    stroke: (paint: tinta2, thickness: 0.6pt, dash: (2pt, 1.5pt))))
  em(0cm, 0cm, line(start: (0cm, H), end: (W, H), stroke: 0.5pt + eixo))
  for (rot, d) in (("jan 2019", data("2019-01-07")), ("jul", data("2019-07-01")), ("jan 2020", data("2020-01-06"))) {
    em(px(d) - 0.6cm, H + 0.06cm, box(width: 1.2cm, align(center, text(fill: tinta2, size: 7pt, rot))))
  }
  let ps = pontos.filter(p => p.tipo == tipo and p.h == h)
  let mov = ps.filter(p => p.movel != none).map(p => (px(p.dia), py(p.movel)))
  if mov.len() > 1 {
    em(0cm, 0cm, curve(stroke: 1.1pt + tinta, curve.move(mov.at(0)), ..mov.slice(1).map(q => curve.line(q))))
  }
  for p in ps {
    let cor = if p.periodo == "2019" { cor-2019 } else { cor-2020 }
    em(px(p.dia) - 0.045cm, py(p.ganho) - 0.045cm, circle(radius: 0.045cm, fill: cor, stroke: none))
  }
  em(0cm, -0.38cm, text(fill: tinta, size: 8pt, weight: "bold", [#tipo, _h_ = #h]))
})

#box(width: 15cm, {
  set text(size: 7.5pt, fill: tinta, hyphenate: false)
  set par(justify: false)
  grid(columns: 3, column-gutter: 0.1cm, row-gutter: 0.05cm,
    ..("categoria", "cor", "tecido").map(t => (1, 4, 8).map(h => painel(t, h))).flatten())
  v(0.1cm)
  align(center, {
    box(baseline: -0.25em, circle(radius: 0.05cm, fill: cor-2019, stroke: none)); h(0.1cm)
    [ganho por origem, origens de 2019]; h(0.4cm)
    box(baseline: -0.25em, circle(radius: 0.05cm, fill: cor-2020, stroke: none)); h(0.1cm)
    [origens de 2019-12-23 a 2020-02-10]; h(0.4cm)
    box(baseline: -0.3em, line(length: 0.5cm, stroke: 1.1pt + tinta)); h(0.1cm)
    [ganho móvel de 4 origens]
  })
})
