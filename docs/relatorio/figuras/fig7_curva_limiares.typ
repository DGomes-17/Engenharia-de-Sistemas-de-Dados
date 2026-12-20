// Figura do Cap. 7 (secção 7.6, P-11): curva de limiares dos alertas do M2 nos 4 cortes de 2019.
// Typst nativo, incluído no capítulo com #figure(include …), com a largura útil da página (15 cm).
// Lê ../anexos/repositorio/G_curva_limiares_produto.csv, gravado por `python -m src.analise.experiencia_limiares`
// (só leitura do DW; registo P-11 em docs/ideias.md), e usa só as 16 linhas `percentil_previsto` do P_M2_TALOES:
// precisão = verdadeiros ÷ alertas, cobertura = verdadeiros ÷ top-10% real, marcados = alertas ÷ produtos com alvo.
// O tracejado marca o limiar oficial (P = 0,90), igual à linha `classe_alerta` no M2.

#let linhas = (csv("../anexos/repositorio/G_curva_limiares_produto.csv", row-type: dictionary)
  .filter(r => r.modelo_codigo == "P_M2_TALOES" and r.regra == "percentil_previsto")
  .map(r => (float(r.limiar), float(r.precisao_alertas), float(r.cobertura_alertas), float(r.prop_marcados))))

#let tinta = luma(30)
#let tinta2 = rgb("4a4943")
#let grelha = rgb("e6e5e0")
#let eixo = rgb("b7b6ad")
#let series = (
  (1, "Precisão dos alertas", rgb("2a78d6")),
  (2, "Cobertura do top-10% real", rgb("1baf7a")),
  (3, "Produtos marcados", rgb("eb6834")),
)

#let x0 = 1.3cm
#let topo = 0.75cm
#let W = 15cm - x0 - 0.3cm
#let H = 5cm
#let (pmin, pmax) = (0.80, 0.95)
#let (ymin, ymax) = (0, 90)
#let px(p) = x0 + W * (p - pmin) / (pmax - pmin)
#let py(v) = topo + H * (ymax - v) / (ymax - ymin)
#let em(x, y, corpo) = place(top + left, dx: x, dy: y, corpo)
#let fmt(v, d) = {
  let s = str(calc.round(v, digits: d))
  let p = s.split(".")
  let dec = if p.len() > 1 { p.at(1) } else { "" }
  while dec.len() < d { dec += "0" }
  if d == 0 { p.at(0) } else { p.at(0) + "," + dec }
}

#box(width: 15cm, height: topo + H + 0.95cm, {
  set text(size: 8pt, fill: tinta, hyphenate: false)
  set par(justify: false)
  em(x0, 0cm, box(width: W, align(center, {
    for (i, (_, nome, cor)) in series.enumerate() {
      if i > 0 { h(0.6cm) }
      box(width: 0.6cm, height: 0.3cm, baseline: 0.05cm, place(left + horizon, line(length: 0.6cm, stroke: 1.6pt + cor)))
      h(0.12cm)
      nome
    }
  })))
  em(0cm, topo, box(width: 0.45cm, height: H, align(center + horizon,
    rotate(-90deg, reflow: true, text(fill: tinta2)[% (4 cortes de 2019)]))))
  for v in range(ymin, ymax + 1, step: 10) {
    em(0cm, 0cm, line(start: (x0, py(v)), end: (x0 + W, py(v)), stroke: 0.5pt + grelha))
    em(0.45cm, py(v) - 0.17cm, box(width: x0 - 0.6cm, align(right, text(fill: tinta2, str(v)))))
  }
  em(0cm, 0cm, line(start: (x0, topo), end: (x0, topo + H), stroke: 0.6pt + eixo))
  em(0cm, 0cm, line(start: (x0, topo + H), end: (x0 + W, topo + H), stroke: 0.6pt + eixo))
  for p in (0.80, 0.85, 0.90, 0.95) {
    em(px(p) - 0.6cm, topo + H + 0.1cm, box(width: 1.2cm, align(center, text(fill: tinta2, fmt(p, 2)))))
  }
  em(x0, topo + H + 0.5cm, box(width: W, align(center, text(fill: tinta2)[Limiar _P_ do percentil previsto (alerta se o percentil ≥ _P_)])))
  em(0cm, 0cm, line(start: (px(0.90), topo), end: (px(0.90), topo + H),
    stroke: (paint: tinta2, thickness: 0.7pt, dash: (3pt, 2pt))))
  em(px(0.90) + 0.08cm, topo + 0.05cm, text(fill: tinta2)[oficial (_P_ = 0,90)])
  for (k, _, cor) in series {
    let pts = linhas.map(r => (px(r.at(0)), py(r.at(k) * 100)))
    em(0cm, 0cm, curve(stroke: 1.6pt + cor, curve.move(pts.at(0)), ..pts.slice(1).map(q => curve.line(q))))
    for q in pts {
      em(q.at(0) - 0.06cm, q.at(1) - 0.06cm, circle(radius: 0.06cm, fill: cor, stroke: 0.6pt + white))
    }
  }
})
