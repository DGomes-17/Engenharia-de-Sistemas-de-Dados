// Figura do Cap. 7 (secção da robustez, P-06): diferenças entre modelos com IC de 95%, por métrica e por período.
// Gráfico desenhado em Typst nativo a partir de fig7_robustez_deteccao.csv, exportado de ml.robustez_deteccao
// (execução final de 2026-12-10, só leitura): diferença a − b da média dos 4 cortes, IC de 95% por bootstrap por
// conglomerado (semana de lançamento), 2 000 réplicas, semente 0.
// Gera o PNG que o capítulo inclui (na raiz do repositório):
//   typst compile --root docs/relatorio/figuras --ppi 180 docs/relatorio/figuras/fig7_robustez_ic.typ docs/relatorio/figuras/fig7_robustez_ic.png

#set page(width: auto, height: auto, margin: 0.15cm, fill: white)
#set text(font: ("Calibri", "Carlito"), size: 8pt, lang: "pt", region: "PT")

#let dados = (csv("fig7_robustez_deteccao.csv", row-type: dictionary)
  .map(r => ((r.periodo, r.modelo_a, r.modelo_b, r.metrica).join("|"),
             (float(r.diferenca), float(r.ic95_inf), float(r.ic95_sup))))
  .to-dict())

#let tinta = luma(30)
#let tinta2 = rgb("4a4943")
#let grelha = rgb("e6e5e0")
#let periodos = (
  ("2018", "Cortes de 2018 (nunca usados)", rgb("2a78d6"), "circulo"),
  ("2019", "Cortes de 2019 (os da análise exploratória)", rgb("eb6834"), "quadrado"),
)
// (modelo a, modelo b, rótulo). A log-linear e a regra ordenam da mesma forma (a log-linear é monótona nos talões):
// no Spearman e no top-10% mostra-se só a regra; na WAPE só a log-linear (a regra não está nas unidades do alvo).
#let linhas = (
  ("P_M2_TALOES", "P_M0", [M2 − M0 (P-05; H1 em 2018)]),
  ("P_M1_GT", "P_M0", [M1 − M0 (P-04)]),
  ("P_M3_TALOES_GT", "P_M2_TALOES", [M3 − M2 (P-04)]),
  ("P_M2_TALOES", "R_REGRA_D14", [M2 − regra sem modelo (H2 em 2018)]),
  ("P_M2_TALOES", "R_LOGLINEAR_D14", [M2 − log-linear]),
)
// (métrica, título, sentido, eixo mínimo, eixo máximo, marcas)
#let paineis = (
  ("wape", "WAPE", "← melhor para a", -0.115, 0.035, (-0.10, -0.05, 0.0)),
  ("spearman", "Spearman", "melhor para a →", -0.04, 0.195, (0.0, 0.05, 0.10, 0.15)),
  ("prec_top10", "Precisão no top-10%", "melhor para a →", -0.135, 0.24, (-0.10, 0.0, 0.10, 0.20)),
)
#let omitir = ("wape|R_REGRA_D14", "spearman|R_LOGLINEAR_D14", "prec_top10|R_LOGLINEAR_D14")

#let fmt(v) = {
  if calc.abs(v) < 1e-9 { return "0" }
  let s = str(calc.round(calc.abs(v), digits: 2))
  let p = s.split(".")
  let dec = if p.len() > 1 { p.at(1) } else { "" }
  while dec.len() < 2 { dec += "0" }
  (if v < 0 { "−" } else { "+" }) + p.at(0) + "," + dec
}

#let rotulos = 4.6cm
#let largura = 3.25cm
#let folga = 0.3cm
#let alt-linha = 0.72cm
#let topo = 1.35cm
#let H = alt-linha * linhas.len()
#let em(x, y, corpo) = place(top + left, dx: x, dy: y, corpo)

#let marca(tipo, cor) = if tipo == "circulo" {
  circle(radius: 0.075cm, fill: cor, stroke: 0.8pt + white)
} else {
  rect(width: 0.15cm, height: 0.15cm, fill: cor, stroke: 0.8pt + white)
}

#box(width: rotulos + 3 * largura + 2 * folga + 0.2cm, height: topo + H + 0.95cm, {
  // legenda
  em(rotulos, 0cm, {
    for (i, (_, nome, cor, tipo)) in periodos.enumerate() {
      if i > 0 { h(0.5cm) }
      box(baseline: -0.15em, stack(dir: ltr, spacing: 0.08cm,
        box(baseline: -0.5em, line(length: 0.25cm, stroke: 1.6pt + cor)), marca(tipo, cor),
        box(baseline: -0.5em, line(length: 0.25cm, stroke: 1.6pt + cor))))
      h(0.12cm)
      text(size: 7.8pt, fill: tinta, nome)
    }
  })
  // rótulos das linhas
  for (j, (_, _, rot)) in linhas.enumerate() {
    em(0cm, topo + alt-linha * j, box(width: rotulos - 0.2cm, height: alt-linha,
      align(right + horizon, text(size: 7.8pt, fill: tinta2, rot))))
  }
  for (n, (metrica, titulo, sentido, xmin, xmax, marcas)) in paineis.enumerate() {
    let x0 = rotulos + n * (largura + folga)
    let px(v) = x0 + largura * (v - xmin) / (xmax - xmin)
    em(x0, 0.5cm, box(width: largura, align(center, text(size: 8pt, fill: tinta,
      [#strong(titulo) \ #text(size: 7.3pt, fill: tinta2, sentido)]))))
    for v in marcas {
      em(0cm, 0cm, line(start: (px(v), topo), end: (px(v), topo + H), stroke: 0.5pt + grelha))
      em(px(v) - 0.5cm, topo + H + 0.1cm, box(width: 1cm, align(center, text(size: 7.2pt, fill: tinta2, fmt(v)))))
    }
    em(0cm, 0cm, line(start: (px(0.0), topo), end: (px(0.0), topo + H), stroke: 0.9pt + luma(100)))
    em(0cm, 0cm, line(start: (x0, topo + H), end: (x0 + largura, topo + H), stroke: 0.6pt + rgb("b7b6ad")))
    for (j, (a, b, _)) in linhas.enumerate() {
      if omitir.contains(metrica + "|" + b) { continue }
      for (k, (periodo, _, cor, tipo)) in periodos.enumerate() {
        let chave = (periodo, a, b, metrica).join("|")
        if chave not in dados { continue }
        let (d, lo, hi) = dados.at(chave)
        let y = topo + alt-linha * j + alt-linha / 2 + (if k == 0 { -0.12cm } else { 0.12cm })
        em(0cm, 0cm, line(start: (px(lo), y), end: (px(hi), y), stroke: (paint: cor, thickness: 1.6pt, cap: "round")))
        em(px(d) - 0.075cm, y - 0.075cm, marca(tipo, cor))
      }
    }
  }
  em(rotulos, topo + H + 0.5cm, box(width: 3 * largura + 2 * folga, align(center, text(size: 7.3pt, fill: tinta2,
    "Diferença a − b da média dos 4 cortes; barra: IC de 95% (bootstrap por conglomerado, 2 000 réplicas, semente 0)"))))
})
