// Regras próprias do relatório da ZAZA (ADR-0022).
// O template.typ e o cover.typ do modelo do grupo ficam intactos: tudo o que acrescentamos está aqui.
// Uso em main.typ, depois da capa: #show: zaza
#import "template.typ": attachment

// Prefixo da numeração de tabelas e figuras: none nos capítulos (número do capítulo), uma letra nos anexos.
#let prefixo = state("zaza-prefixo", none)

// Verdadeiro enquanto se escrevem o índice e as listas: as legendas mostram só o título.
#let nas-listas = state("zaza-nas-listas", false)

// Legenda com título e texto complementar: no corpo aparecem os dois; nas listas, só o título.
#let legenda(titulo, resto) = context if nas-listas.get() { titulo } else { [#titulo #resto] }

// Separador horizontal (o pandoc escreve #horizontalrule para «---» no Markdown).
#let horizontalrule = align(center, line(length: 40%, stroke: 0.5pt + gray))

// Início de um anexo: página nova, letra do anexo e contadores de tabelas e figuras a zero.
#let inicio-anexo(letra, quebra: true) = {
  if quebra { pagebreak(weak: true) }
  counter(figure.where(kind: "attachment")).update(letra.to-unicode() - "A".to-unicode())
  prefixo.update(letra)
  counter(figure.where(kind: table)).update(0)
  counter(figure.where(kind: image)).update(0)
}

// Anexo em paisagem (tabelas largas e diagramas), com o texto das tabelas mais pequeno.
#let paisagem(corpo) = page(flipped: true, {
  show table: set text(size: 7.6pt)
  corpo
})

#let numerar-figura(n) = {
  let p = prefixo.get()
  if p == none { numbering("1.1", counter(heading).get().first(), n) } else { p + "." + str(n) }
}

#let zaza(corpo) = {
  // Títulos: a numeração «1.» é a do template; só os níveis 1 e 2 têm número, e o índice mostra esses dois níveis.
  // Nas remissões, «Capítulo 4» e «secção 4.1» (o Typst tira o ponto final da numeração).
  show heading.where(level: 1): set heading(supplement: [Capítulo])
  show heading.where(level: 2): set heading(supplement: [secção])
  show heading.where(level: 3): set heading(numbering: none)
  show heading.where(level: 4): set heading(numbering: none)
  show heading.where(level: 5): set heading(numbering: none)
  set outline(depth: 2)

  // Tabelas e figuras numeradas por capítulo («Tabela 4.3») ou por anexo («Tabela G.3»).
  show heading.where(level: 1): it => {
    counter(figure.where(kind: table)).update(0)
    counter(figure.where(kind: image)).update(0)
    it
  }
  set figure(numbering: numerar-figura)
  set figure.caption(separator: [ — ])
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.where(kind: table): set block(breakable: true)
  // Notas entre a legenda e a tabela alinham à esquerda; a legenda fica centrada e a tabela já vem em align(center).
  // A legenda é «sticky»: nunca fica sozinha no fundo de uma página, separada da tabela.
  show figure.where(kind: table): it => {
    set align(left)
    show figure.caption: c => block(sticky: true, width: 100%, align(center, c))
    it
  }
  // Nomes longos em código (dw.vw_taloes_semanais_atributo) quebram depois de «_», «.» e «/» em vez de saírem da célula.
  show raw.where(block: false): it => {
    show regex("[_./]"): c => c + sym.zws
    it
  }
  // Os anexos são figuras do modelo (kind: "attachment"): o texto alinha à esquerda, não ao centro como nas figuras.
  show figure.where(kind: "attachment"): set align(left)
  show outline: it => {
    nas-listas.update(true)
    it
    nas-listas.update(false)
  }

  // Tabelas: texto mais pequeno, sem justificação, linhas finas e cabeçalho sombreado (como a montagem antiga).
  set table(
    stroke: 0.5pt + rgb("9aa3b2"),
    inset: (x: 4pt, y: 2.5pt),
    align: left + top,
    fill: (_, y) => if y == 0 { rgb("e3e8f0") },
  )
  show table: set text(size: 8.6pt)
  show table: set par(justify: false)
  show table.cell.where(y: 0): set text(weight: "bold")

  corpo
}
