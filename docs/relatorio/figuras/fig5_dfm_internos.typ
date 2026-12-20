// Esquemas de factos no DFM (Golfarelli et al., 1998) dos três factos internos: COMPRA, RELATÓRIO DE VENDAS
// e REPOSIÇÃO. Descrevem o DW tal como está depois de todos os scripts de database/dw.
#import "fig5_dfm_comum.typ": *

// Desenho importado pelo cap5.typ; compilado sozinho, este ficheiro dá o SVG.
#let figura = desenho(150, 170, deslocar(-6, 0, {
  // ================================================================ (a) COMPRA
  let y0 = 6
  let f = (x: 87, y: y0 + 27, w: 26, nome: [COMPRA], medidas: ([unidades fidelizadas],))
  let yc = (topo(f) + base(f)) / 2
  let P = (cx(f), y0 + 15)
  let I = (75, yc)
  let D = (63, yc)
  let M = (52.5, yc)
  let T = (41.5, yc)
  let A = (30.5, yc)
  let S = (55, yc - 9)
  let AI = (48.5, yc - 18.5)
  let NS = (44, yc - 12.5)
  let PA = (58, yc - 19.5)
  let DS = (54, yc + 8)
  let FS = (46, yc + 13)
  let FE = (59, yc + 10.5)
  let SA = (68, yc + 10.5)
  let PE = (72, yc + 8)
  let L = (126, yc)
  let C = (106, yc + 12)
  let AN = (115, yc + 16)

  arco((cx(f), topo(f)), P)
  arco((esq(f), yc), I)
  arco(I, D)
  arco(D, M)
  arco(M, T)
  arco(T, A)
  arco(D, S)
  arco(S, AI)
  arco(S, NS)
  arco(S, PA)
  arco(D, DS)
  arco(DS, FS)
  arco(D, FE, opcional: true)
  arco(D, SA)
  arco(D, PE, opcional: true)
  arco((dir(f), yc), L)
  arco((C.at(0), base(f)), C, opcional: true)
  arco(C, AN)
  naodim((dir(f), base(f) - 1.2), (118, yc + 8.5), [linha])

  hier-produto(P)
  no(..I, [instante], lado: "c")
  no(..D, [data], lado: "cd")
  no(..M, [mês], lado: "b")
  no(..T, [trimestre], lado: "b")
  no(..A, [ano], lado: "b")
  no(..S, [semana], lado: "be")
  no(..AI, [ano ISO], lado: "e")
  no(..NS, [n.º da semana], lado: "e")
  no(..PA, [período de análise], lado: "c")
  no(..DS, [dia da semana], lado: "e")
  no(..FS, [fim de semana], lado: "e")
  no(..FE, [nome do \ feriado], lado: "b")
  no(..SA, [saldos], lado: "b")
  no(..PE, [período extraordinário], lado: "d")
  no(..L, [loja], lado: "c")
  no(..C, [cliente], lado: "e")
  no(..AN, [anómalo], lado: "d")
  caixa-facto(f)

  // ================================================================ (b) RELATÓRIO DE VENDAS
  let y0 = 63
  let f = (x: 83, y: y0 + 27, w: 34, nome: [RELATÓRIO DE VENDAS],
    medidas: ([unidades reportadas], [unidades reportadas válidas], [desconto]))
  let P = (cx(f), y0 + 15)
  let S = (66, ynome(f))
  let AI = (55.5, ynome(f) - 4.5)
  let NS = (55.5, ynome(f) + 4.5)
  let yd = my(f, 2)
  let je = (S.at(0), yd)
  let jd = (dir(f) + 18, yd)
  let SC = (S.at(0), y0 + 50)
  let L = (125, y0 + 50)

  arco((cx(f), topo(f)), P)
  arco((esq(f), ynome(f)), S)
  arco(S, AI)
  arco(S, NS)
  arco((esq(f) + 4, base(f)), SC)
  arco((dir(f) - 4, base(f)), L)
  naodim((esq(f) + 2, topo(f)), (esq(f) - 4, y0 + 22.5), [preço normalizado], lado: "e")
  // desconto: não se soma em nenhuma das quatro dimensões; AVG, MIN e MAX em todas
  agreg(lado-med(f, 2, lado: "d"), jd, (jd.at(0), P.at(1)), P)
  agreg(jd, (jd.at(0), L.at(1)), L)
  juncao(..jd)
  ops((dir(f) + jd.at(0)) / 2, yd - 0.55, [AVG, MIN, MAX], ancora: bottom + center)
  agreg(lado-med(f, 2, lado: "e"), je, S)
  agreg(je, SC)
  juncao(..je)
  ops((esq(f) + je.at(0)) / 2, yd - 0.55, [AVG, MIN, MAX], ancora: bottom + center)

  hier-produto(P)
  no(..S, [semana], lado: "cd")
  no(..AI, [ano ISO], lado: "e")
  no(..NS, [n.º da semana], lado: "e")
  no(..SC, [semana do ciclo], lado: "b")
  no(..L, [loja], lado: "b")
  caixa-facto(f)

  // ================================================================ (c) REPOSIÇÃO
  let y0 = 125
  let f = (x: 85, y: y0 + 27, w: 30, nome: [REPOSIÇÃO],
    medidas: ([unidades repostas], [n.º de linhas de origem]))
  let yc = (topo(f) + base(f)) / 2
  let P = (cx(f), y0 + 15)
  let S = (71, yc)
  let AI = (60.5, yc - 5)
  let NS = (60.5, yc + 5)
  let PA = (71, yc + 10)
  let L = (127, yc)

  arco((cx(f), topo(f)), P)
  arco((esq(f), yc), S)
  arco(S, AI)
  arco(S, NS)
  arco(S, PA)
  arco((dir(f), yc), L)

  hier-produto(P)
  no(..S, [semana], lado: "cd")
  no(..AI, [ano ISO], lado: "e")
  no(..NS, [n.º da semana], lado: "e")
  no(..PA, [período de análise], lado: "d")
  no(..L, [loja], lado: "c")
  caixa-facto(f)
}))

#show: pagina-dfm
#figura
