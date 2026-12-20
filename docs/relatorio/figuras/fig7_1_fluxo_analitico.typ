// Figura 7.1 — fluxo analítico (Cap. 7). Desenho em Typst nativo, sem pacotes (ADR-0022).
// Substitui o fig7_1_fluxo_analitico.mmd (31/10/2026: «6 dashboards», sem MongoDB, reviews nem micro-lotes).
// Gera o PNG que o capítulo inclui (na raiz do repositório):
//   typst compile --root docs/relatorio/figuras --ppi 300 docs/relatorio/figuras/fig7_1_fluxo_analitico.typ docs/relatorio/figuras/fig7_1_fluxo_analitico.png
// O PNG é o artefacto versionado que o capítulo inclui (300 ppi desde 15/12/2026; antes, 190 ppi).
// Não se usa SVG porque acrescentava cerca de 1 MB ao PDF (medido com o PNG de 190 ppi, de menos de 300 KB; o de 300 ppi
// tem cerca de 520 KB).

#set page(width: 15.2cm, height: auto, margin: 0.1cm)
#set text(font: ("Calibri", "Carlito"), size: 7pt, lang: "pt", region: "PT")
#set par(justify: false, leading: 0.32em, spacing: 0.32em)

// ------------------------------------------------------------------ cores
#let tinta = luma(25)
#let cor-fonte = (fundo: rgb("f6f1e1"), traco: rgb("a8925a"))
#let cor-etapa = (fundo: white, traco: luma(60))
#let cor-dw = (fundo: rgb("e7eef8"), traco: rgb("3f6fae"))
#let cor-ml = (fundo: rgb("f1f1ee"), traco: rgb("8b8a84"))
#let cor-bi = (fundo: rgb("e5f2e9"), traco: rgb("3d8b5a"))
#let cor-seta = luma(70)

// ------------------------------------------------------------------ elementos
#let caixa(x, y, w, h, corpo, cor: cor-etapa, tracejado: false) = place(top + left, dx: x, dy: y, rect(
  width: w, height: h, radius: 2pt, inset: (x: 3pt, y: 2pt), fill: cor.fundo,
  stroke: (paint: cor.traco, thickness: 0.6pt, dash: if tracejado { "dashed" } else { "solid" }),
  align(center + horizon, corpo)))

#let titulo(s) = text(weight: "bold", size: 7.3pt, s)
#let fonte(s) = text(weight: "bold", size: 7pt, s)
#let nome(s) = text(size: 6.6pt, s)
#let dw(s) = text(size: 6.6pt, fill: cor-dw.traco, weight: "bold", s)
#let ml(s) = text(size: 6.6pt, fill: luma(80), s)
#let nota(s) = text(size: 6.4pt, style: "italic", fill: luma(70), s)

// Seta horizontal para a direita, de x1 a x2 à altura y.
#let seta(x1, x2, y, tracejado: false) = {
  place(top + left, line(start: (x1, y), end: (x2 - 0.13cm, y),
    stroke: (paint: cor-seta, thickness: 0.7pt, dash: if tracejado { "dashed" } else { "solid" })))
  place(top + left, polygon(fill: cor-seta, stroke: none,
    (x2, y), (x2 - 0.16cm, y - 0.065cm), (x2 - 0.16cm, y + 0.065cm)))
}
#let traco(p1, p2) = place(top + left, line(start: p1, end: p2, stroke: (paint: cor-seta, thickness: 0.7pt)))

#let cabecalho(x, w, s) = place(top + left, dx: x, dy: 0cm, box(width: w, height: 0.5cm,
  align(center + bottom, text(weight: "bold", size: 7.4pt, fill: luma(40), s))))

// ------------------------------------------------------------------ geometria (cm)
#let xa = 0cm;     #let wa = 3.0cm       // fontes
#let xbus = 3.28cm
#let xb = 3.55cm;  #let wb = 3.7cm       // etapas
#let xc = 7.7cm;   #let wc = 3.75cm      // resultados
#let xd = 11.9cm;  #let wd = 3.1cm       // consumo
// linhas: (y, altura) de cada etapa
#let r1 = (0.65cm, 1.45cm); #let r2 = (2.3cm, 1.85cm); #let r3 = (4.35cm, 0.75cm)
#let r4 = (5.3cm, 1.25cm);  #let r5 = (7.2cm, 0.95cm); #let r6 = (8.35cm, 0.95cm)
#let meio(r) = r.at(0) + r.at(1) / 2

#box(width: 15cm, height: 11.05cm, {
  cabecalho(xa, wa, "Factos do DW (Cap. 6)")
  cabecalho(xb, wb, "Etapas de src/main_analise.py")
  cabecalho(xc, wc, "Resultados (dw e ml)")
  cabecalho(xd, wd, "Consumo")

  // ---------------------------------------------------------------- fontes
  caixa(xa, 0.65cm, wa, 1.1cm, cor: cor-fonte, [#fonte("fact_compra") \ #nome("talões de clientes fidelizados, sem os clientes anómalos")])
  caixa(xa, 1.95cm, wa, 0.95cm, cor: cor-fonte, [#fonte("fact_reposicao") \ #nome("1.ª reposição → par ativo; lojas abastecidas")])
  caixa(xa, 3.1cm, wa, 0.95cm, cor: cor-fonte, [#fonte("fact_interesse_pesquisa") \ #nome("Google Trends (CSV)")])
  caixa(xa, 4.25cm, wa, 0.8cm, cor: cor-fonte, [#fonte("Dimensões") \ #nome("produto, atributo, data, modelo")])
  caixa(xa, r6.at(0), wa, r6.at(1), cor: cor-fonte, [#fonte("fact_opiniao_atributo") \ #nome("reviews da Amazon: MongoDB → ETL")])

  // barramento: as quatro fontes alimentam as quatro etapas
  for y in (1.2cm, 2.425cm, 3.575cm, 4.65cm) { traco((wa, y), (xbus, y)) }
  traco((xbus, 1.2cm), (xbus, meio(r4)))
  for r in (r1, r2, r3, r4) { seta(xbus, xb, meio(r)) }
  seta(wa, xb, meio(r6))

  // ---------------------------------------------------------------- etapas
  caixa(xb, r1.at(0), wb, r1.at(1), [#titulo("tendencias") \ #nome("painel par × semana; intensidade, crescimento homólogo, momentum, aceleração, z-score robusto; persistência dos alertas (D-03); Google Trends só descritivo")])
  caixa(xb, r2.at(0), wb, r2.at(1), [#titulo("deteccao") \ #nome("variáveis aos 14 dias; ingénuo e M0–M3 (HistGradientBoosting), origem móvel; codificação e limiar fora da dobra (H-02); antecedência equivalente (D-03); Google Trends reescalado só no M1 e M3")])
  caixa(xb, r3.at(0), wb, r3.at(1), [#titulo("sensibilidade") \ #nome("par ativo e lançamento + 0 dias")])
  caixa(xb, r4.at(0), wb, r4.at(1), [#titulo("previsao") \ #nome("sazonal ingénuo, momentum, Google Trends, ETS; h = 1, 4 e 8 semanas; lê os indicadores")])
  place(top + left, dx: xb, dy: 6.72cm, box(width: wc + (xc - xb), text(size: 6.6pt, style: "italic", fill: luma(60),
    "Experiências isoladas: não mudam os factos, os alertas nem os dashboards")))
  caixa(xb, r5.at(0), wb, r5.at(1), tracejado: true, [#titulo("experiencia_robustez") \ #nome("cortes de 2018, referências log-linear e regra, IC por bootstrap (P-06)")])
  caixa(xb, r6.at(0), wb, r6.at(1), tracejado: true, [#titulo("experiencia_reviews") \ #nome("sinal das reviews na previsão por atributo (P-07)")])

  for r in (r1, r2, r3, r4, r5, r6) { seta(xb + wb, xc, meio(r)) }

  // ---------------------------------------------------------------- resultados
  caixa(xc, r1.at(0), wc, r1.at(1), cor: cor-dw, [#dw("dw.fact_tendencia_atributo") \ #ml("ml.painel_par_semana · ml.persistencia_alertas")])
  caixa(xc, r2.at(0), wc, r2.at(1), cor: cor-dw, [#dw("dw.fact_previsao (nível produto)") \ #ml("ml.variaveis_produto_d14 · ml.avaliacao_deteccao · ml.antecedencia_deteccao · ml.curva_espera_deteccao") \ #ml("modelos/: 5 modelos do corte operacional (RM9)")])
  caixa(xc, r3.at(0), wc, r3.at(1), cor: cor-ml, [#ml("ml.sensibilidade_par_ativo")])
  caixa(xc, r4.at(0), wc, r4.at(1), cor: cor-dw, [#dw("dw.fact_previsao (nível atributo)") \ #dw("dw.vw_avaliacao_modelo") \ #ml("ml.comparacao_atributo (IC)")])
  caixa(xc, r5.at(0), wc, r5.at(1), cor: cor-ml, tracejado: true, [#ml("ml.robustez_deteccao · ml.robustez_leitura · ml.avaliacao_deteccao (2018)")])
  caixa(xc, r6.at(0), wc, r6.at(1), cor: cor-ml, tracejado: true, [#ml("ml.comparacao_reviews")])

  for r in (r1, r2, r4) { seta(xc + wc, xd, meio(r)) }

  // ---------------------------------------------------------------- consumo
  caixa(xd, r1.at(0), wd, r4.at(0) + r4.at(1) - r1.at(0), cor: cor-bi, [
    #titulo("Metabase") \ \
    #nome("7 dashboards, um por requisito (RSD1–RSD7), com 49 cartões") \ \
    #nome("papel metabase_leitura: SELECT só em 17 objetos do esquema dw") \ \
    #nome("uma coleção e um grupo por perfil (D-12)")])
  caixa(xd, r5.at(0), wd, r6.at(0) + r6.at(1) - r5.at(0), cor: (fundo: white, traco: luma(120)), tracejado: true,
    nota("O Metabase não lê o esquema ml diretamente: os IC de ml.comparacao_atributo chegam-lhe pela vista dw.vw_comparacao_modelos (dashboard 4). As outras tabelas ml e as experiências estão só no relatório."))

  // ---------------------------------------------------------------- faixas
  caixa(0cm, 9.55cm, 15cm, 0.66cm, cor: (fundo: rgb("fbf7ee"), traco: cor-fonte.traco),
    nome("Micro-lotes (Fase 10): o ETL incremental e as etapas tendencias e deteccao correm semana a semana numa base separada (visuelle_dw_demo), lida pelo dashboard Micro-lotes (8 cartões); o DW principal não é tocado."))
  caixa(0cm, 10.35cm, 15cm, 0.66cm, cor: (fundo: luma(248), traco: luma(140)),
    nome("Controlo, como no ETL: cada etapa corre numa transação, fica em ctl.execucao e guarda o watermark analise.<etapa>; é recusada se as fontes não chegarem à data de referência."))
})
