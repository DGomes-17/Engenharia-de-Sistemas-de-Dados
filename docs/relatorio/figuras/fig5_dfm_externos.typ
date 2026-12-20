// Esquemas de factos no DFM (Golfarelli et al., 1998) dos dois factos de fontes externas: INTERESSE DE PESQUISA
// (Google Trends) e OPINIÃO ONLINE (reviews da Amazon). Descrevem o DW tal como está.
#import "fig5_dfm_comum.typ": *

// Desenho importado pelo cap5.typ; compilado sozinho, este ficheiro dá o SVG.
#let figura = desenho(150, 56, deslocar(0, 3, {
  // ================================================================ (a) INTERESSE DE PESQUISA
  let f = (x: 55, y: 4, w: 36, nome: [INTERESSE DE PESQUISA], medidas: ([índice de interesse],))
  let S = (38, ynome(f))
  let A = (110, ynome(f))
  arco((esq(f), ynome(f)), S)
  arco((dir(f), ynome(f)), A)
  // índice relativo a cada termo: não se agrega entre atributos; entre semanas só AVG, MIN e MAX
  agreg(lado-med(f, 0, lado: "e"), (S.at(0), my(f, 0)), S)
  ops((esq(f) + S.at(0)) / 2, my(f, 0) - 0.55, [AVG, MIN, MAX], ancora: bottom + center)
  agreg(lado-med(f, 0, lado: "d"), (A.at(0), my(f, 0)), A)
  hier-semana(S)
  hier-atributo(A)
  caixa-facto(f)

  // ================================================================ (b) OPINIÃO ONLINE
  let y0 = 23
  let f = (x: 55, y: y0 + 4, w: 36, nome: [OPINIÃO ONLINE], medidas: (
    [n.º de reviews], [soma das notas], [n.º de reviews positivas], [n.º de reviews verificadas],
    [n.º de produtos], [reviews de vestuário da semana]))
  let S = (38, ynome(f))
  let A = (110, ynome(f))
  arco((esq(f), ynome(f)), S)
  arco((dir(f), ynome(f)), A)
  // as cinco contagens não se agregam entre atributos (relação muitos-para-muitos review–atributo)
  chave(f, 0, 4, lado: "d")
  let pc = ponta(f, 0, 4, lado: "d")
  agreg(pc, (A.at(0), pc.at(1)), A)
  juncao(A.at(0), pc.at(1))
  // o denominador da quota repete-se em todos os atributos da semana: AVG, MIN ou MAX devolvem-no
  agreg(lado-med(f, 5, lado: "d"), (A.at(0), my(f, 5)), (A.at(0), pc.at(1)))
  ops((dir(f) + A.at(0)) / 2, my(f, 5) - 0.55, [AVG, MIN, MAX], ancora: bottom + center)
  // n.º de produtos (contagem distinta) também não se agrega entre semanas
  agreg(lado-med(f, 4, lado: "e"), (S.at(0), my(f, 4)), S)
  hier-semana(S)
  hier-atributo(A)
  caixa-facto(f)
}))

#show: pagina-dfm
#figura
