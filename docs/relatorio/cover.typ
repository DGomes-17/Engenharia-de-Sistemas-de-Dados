#let blue = rgb("365F91")
#let gray = rgb("808080")
#let light_gray = rgb("A6A6A6")

#let cover(title: "", authors: [], string_date) = {
  // Autores: nome em negrito e número por baixo, numa só linha
  let render_authors = grid(columns: authors.len(),
                            column-gutter: 18pt,
                            ..authors.map(it => [
                              #text(size: 10pt, weight: "bold", it.name) \
                              #text(size: 10pt, it.number)
                            ])
                           )

  // 1.ª página: universidade, UC, título e data (como no modelo)
  {
    set page(paper: "a4", margin: (x: 0cm,y: 0cm))

    rect(fill: blue,height: 100%, width:23.3%)

    place(bottom + left,dx: 59pt,dy:-40pt, {
      text(weight:"bold", size: 120pt, fill: white, [E])
      text(weight:"bold", size: 120pt, fill: blue, [SD])
    })

    {
      set place(top+left, dx: 200pt)
      place(dy: 120pt, image("images/uminho.png", height: 8%))
      place(dy: 200pt, {
        text(size: 10pt, weight: "bold", fill: gray, [Universidade do Minho\ ])
        text(size: 9pt, fill: gray, [Escola de Engenharia\ Mestrado em Inteligência Artificial\ ])
      })
      place(dy: 300pt, {
        text(size: 20pt, fill: blue, weight: "bold", [Unidade Curricular de \ Engenharia de Sistemas  de Dados\ ])
        text(size: 10pt, [Ano Letivo de 2026/2027])
      })
      // Título com largura limitada, para mudar de linha em vez de sair da página
      place(dy: 520pt, block(width: 330pt, text(size: 20pt, weight: "bold", hyphenate: false, title)))

      place(dy: 640pt, text(size: 12pt, string_date))
    }
  }

  // 2.ª página: quadro de receção, título, autores e data
  {
    align(
      top+right,
      table(
        columns: 2 * (115pt, ),
        align: top + left,
        rows: (20pt, 20pt, 20pt, 40pt),
        stroke: (dash: "densely-dotted", thickness: 0.75pt),
        [Data da Receção], [],
        [Responsável], [],
        [Avaliação], [],
        [Observações], [],
      )
    )

    align(bottom + left, {
      text(size: 18pt, weight: "bold", hyphenate: false, title)
      v(30pt)
      render_authors
      v(20pt)
      set text(size: 12pt)
      string_date
    })
  }

}
