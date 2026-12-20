// Regras próprias do relatório da ZAZA (ADR-0022).
// O template.typ e o cover.typ do modelo do docente ficam intactos: tudo o que acrescentamos está aqui.
// Uso em main.typ, depois da capa: #show: zaza
#import "template.typ": attachment

// Prefixo da numeração de tabelas e figuras: none nos capítulos (número do capítulo), uma letra nos anexos.
#let prefixo = state("zaza-prefixo", none)

// Verdadeiro enquanto se escrevem o índice e as listas: as legendas mostram só o título.
#let nas-listas = state("zaza-nas-listas", false)

// Legenda com título e texto complementar: no corpo aparecem os dois; nas listas, só o título.
// Quando o complemento é uma frase, chama-se com legenda(sep: [. ])[título][frase] (o ponto não vai para o título:
// as listas de figuras e de tabelas ficariam com entradas acabadas em ponto).
#let legenda(titulo, resto, sep: [ ]) = context if nas-listas.get() { titulo } else { [#titulo#sep#resto] }

// Nota entre a legenda e a tabela («Legenda: …»): fica presa à tabela, como a legenda (nunca sozinha no fim da página).
#let nota(corpo) = block(sticky: true, width: 100%, corpo)

// Cabeçalho em duas linhas (grupos na 1.ª, métricas em subcolunas na 2.ª, por exemplo WAPE, Spearman e top-10%):
// as duas linhas ficam sombreadas e a negrito, como o cabeçalho simples. Uso: #show: cabecalho-duplo antes da tabela.
#let cabecalho-duplo(corpo) = {
  set table(fill: (_, y) => if y < 2 { rgb("e3e8f0") })
  show table.cell.where(y: 1): set text(weight: "bold")
  corpo
}

// Caixa de leitura (por exemplo, «Como ler os números» no cap. 7): contorno e fundo claros, inteira numa só página.
#let caixa(corpo) = block(
  width: 100%, breakable: false, inset: 8pt, radius: 2pt,
  fill: rgb("f3f5f9"), stroke: 0.5pt + rgb("9aa3b2"),
  corpo,
)

// Vírgula decimal no modo matemático: em $0,05$ a vírgula é pontuação e sai «0, 05»; $#dec("0,05")$ sai «0,05».
#let dec(numero) = numero.split(",").join(math.class("normal", ","))

// Separador horizontal (o pandoc escreve #horizontalrule para «---» no Markdown).
#let horizontalrule = align(center, line(length: 40%, stroke: 0.5pt + gray))

// Início de um anexo: página nova, letra do anexo e contadores de tabelas e figuras a zero.
#let inicio-anexo(letra, quebra: true) = {
  if quebra { pagebreak(weak: true) }
  counter(figure.where(kind: "attachment")).update(letra.to-unicode() - "A".to-unicode())
  prefixo.update(letra)
  counter(figure.where(kind: table)).update(0)
  counter(figure.where(kind: image)).update(0)
  counter(math.equation).update(0)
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

// Equações em bloco: «(7.3)» nos capítulos, «(G.1)» nos anexos.
#let numerar-equacao(n) = "(" + numerar-figura(n) + ")"

#let zaza(corpo) = {
  // Títulos: a numeração «1.» é a do template; só os níveis 1 e 2 têm número, e o índice mostra esses dois níveis.
  // Nas remissões, «Capítulo 4» e «secção 4.1» (o Typst tira o ponto final da numeração).
  show heading.where(level: 1): set heading(supplement: [Capítulo])
  show heading.where(level: 2): set heading(supplement: [secção])
  show heading.where(level: 3): set heading(numbering: none)
  show heading.where(level: 4): set heading(numbering: none)
  show heading.where(level: 5): set heading(numbering: none)
  set outline(depth: 2)

  // Tabelas, figuras e equações numeradas por capítulo («Tabela 4.3», «(7.2)») ou por anexo («Tabela G.3»).
  // Nas remissões, as equações aparecem como «eq. (7.2)».
  show heading.where(level: 1): it => {
    counter(figure.where(kind: table)).update(0)
    counter(figure.where(kind: image)).update(0)
    counter(math.equation).update(0)
    it
  }
  set figure(numbering: numerar-figura)
  set math.equation(numbering: numerar-equacao, supplement: [eq.])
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
  // Código em linha: fundo cinzento como no modelo, mas sem a caixa indivisível (box) do template.typ, que nas células
  // estreitas punha o texto seguinte ao lado da 1.ª linha do código. Nomes longos (dw.vw_taloes_semanais_atributo)
  // quebram depois de «_», «.» e «/», e a pontuação que se segue fica junto do fim do código.
  show raw.where(block: false): it => highlight(
    fill: luma(240), top-edge: "ascender", bottom-edge: "descender", extent: 1.5pt, radius: 2pt,
    text(font: "DejaVu Sans Mono", size: 0.8em, it.text.replace(regex("[_./]"), m => m.text + "\u{200B}")),
  )
  // Os anexos são figuras do modelo (kind: "attachment"): o texto alinha à esquerda, não ao centro como nas figuras,
  // e as tabelas longas continuam na página seguinte (com o cabeçalho repetido) em vez de deixarem meia página vazia.
  show figure.where(kind: "attachment"): set align(left)
  show figure.where(kind: "attachment"): set block(breakable: true)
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
  // Uma linha de tabela nunca se parte entre páginas (a continuação ficava sozinha no topo da página seguinte).
  set table.cell(breakable: false)
  show table: set par(justify: false)
  show table.cell.where(y: 0): set text(weight: "bold")

  corpo
}
