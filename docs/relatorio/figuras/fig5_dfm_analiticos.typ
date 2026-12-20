// Esquemas de factos no DFM (Golfarelli et al., 1998) dos factos analíticos: TENDÊNCIA (fact_tendencia_atributo)
// e as duas previsões guardadas em fact_previsao, um esquema por grão: PREVISÃO DE PRODUTO e PREVISÃO DE ATRIBUTO.
// Descrevem o DW tal como está.
#import "fig5_dfm_comum.typ": *

// Desenho importado pelo cap5.typ; compilado sozinho, este ficheiro dá o SVG.
#let figura = desenho(150, 190, {
  // ================================================================ (a) TENDÊNCIA
  // Ordem das medidas escolhida para que as que têm as mesmas exceções fiquem seguidas.
  let f = (x: 51, y: 10, w: 43, nome: [TENDÊNCIA], medidas: (
    [unidades nos pares ativos], [pares ativos], [intensidade], [crescimento homólogo],
    [momentum a 14 dias], [aceleração a 7 dias], [resíduo sazonal],
    [interesse homólogo no Google Trends], [z-score de anomalia]))
  let S = (esq(f) - 24, ynome(f) - 3)
  let AL = (S.at(0), base(f) + 7)
  let A = (dir(f) + 24, ynome(f))
  arco((esq(f), ynome(f)), S)
  arco((esq(f) + 4, base(f)), AL, opcional: true)
  arco((dir(f), ynome(f)), A)
  // semana: pares ativos é um nível (AVG, MIN, MAX); só esta medida vai só à semana
  agreg(lado-med(f, 1, lado: "e"), (esq(f) - 17.5, my(f, 1)), S)
  ops(esq(f) - 8.75, my(f, 1) - 0.55, [AVG, MIN, MAX], ancora: bottom + center)
  // semana e alerta: as mesmas exceções; as linhas partilham o troço vertical entre as duas dimensões
  let xs = S.at(0)
  agreg(lado-med(f, 2, lado: "e"), (xs, my(f, 2)))
  ops((esq(f) + xs) / 2, my(f, 2) + 0.6, [MIN, MAX], ancora: top + center)
  chave(f, 3, 7, lado: "e")
  let pe = ponta(f, 3, 7, lado: "e")
  agreg(pe, (xs, pe.at(1)))
  ops((pe.at(0) + xs) / 2, pe.at(1) - 0.55, [AVG, MIN, MAX], ancora: bottom + center)
  agreg(lado-med(f, 8, lado: "e"), (xs, my(f, 8)))
  agreg(S, AL)
  juncao(xs, my(f, 2))
  juncao(xs, pe.at(1))
  juncao(xs, my(f, 8))
  // atributo
  let xa = A.at(0)
  agreg(lado-med(f, 2, lado: "d"), (xa, my(f, 2)))
  ops((dir(f) + xa) / 2, my(f, 2) - 0.55, [MIN, MAX], ancora: bottom + center)
  chave(f, 3, 6, lado: "d")
  let pd = ponta(f, 3, 6, lado: "d")
  agreg(pd, (xa, pd.at(1)))
  ops((pd.at(0) + xa) / 2, pd.at(1) - 0.55, [AVG, MIN, MAX], ancora: bottom + center)
  chave(f, 7, 8, lado: "d")
  let pd2 = ponta(f, 7, 8, lado: "d")
  agreg(pd2, (xa, pd2.at(1)), A)
  juncao(xa, my(f, 2))
  juncao(xa, pd.at(1))

  hier-semana(S, rotulo: "cd")
  hier-atributo(A)
  no(..AL, [alerta], lado: "e")
  caixa-facto(f)

  // ================================================================ (b) PREVISÃO DE PRODUTO
  // Ordem das medidas escolhida para que as que têm as mesmas exceções fiquem seguidas.
  let y0 = 57
  let f = (x: 64, y: y0 + 32, w: 30, nome: [PREVISÃO DE PRODUTO],
    medidas: ([valor real], [valor previsto], [percentil previsto]))
  let P = (cx(f), y0 + 16)
  let M = (esq(f) - 19, ynome(f))
  let yr = base(f) + 9
  let DO = (esq(f) - 14, yr)
  let DC = (esq(f) + 4, yr)
  let CA = (esq(f) + 20, yr)
  let W = (DO.at(0) - 8, yr + 10.5)
  let AI = (W.at(0) - 10.5, W.at(1) - 2.5)
  let NS = (W.at(0) - 10.5, W.at(1) + 3.5)
  let MS = (DO.at(0) - 10.5, yr)
  let TR = (MS.at(0) - 10.5, yr)
  let AN = (TR.at(0) - 10.5, yr)
  arco((cx(f), topo(f)), P)
  arco((esq(f), ynome(f)), M)
  arco((esq(f) + 3, base(f)), DO)
  arco((esq(f) + 9, base(f)), DC)
  arco((esq(f) + 22, base(f)), CA)
  arco(DO, W)
  arco(W, AI)
  arco(W, NS)
  arco(DO, MS)
  arco(MS, TR)
  arco(TR, AN)
  naodim(DO, (DO.at(0) - 4, DO.at(1) - 5.5), [fim do alvo], lado: "e")
  // modelo: o valor real repete-se em todos os modelos do produto (AVG, MIN, MAX); o previsto e o percentil
  // não se agregam entre modelos
  let xm = M.at(0)
  agreg(lado-med(f, 0, lado: "e"), (xm, my(f, 0)), M)
  ops((esq(f) + xm) / 2, my(f, 0) - 0.55, [AVG, MIN, MAX], ancora: bottom + center)
  chave(f, 1, 2, lado: "e")
  let pe = ponta(f, 1, 2, lado: "e")
  agreg(pe, (xm, pe.at(1)), (xm, my(f, 0)))
  juncao(xm, my(f, 0))
  // produto: o real e o previsto somam-se e também admitem a média (+AVG); o percentil não se agrega
  let xp = dir(f) + 13
  chave(f, 0, 1, lado: "d")
  let pd = ponta(f, 0, 1, lado: "d")
  agreg(pd, (xp, pd.at(1)), (xp, P.at(1)), P)
  ops((pd.at(0) + xp) / 2, pd.at(1) - 0.55, [+AVG], ancora: bottom + center)
  agreg(lado-med(f, 2, lado: "d"), (xp, my(f, 2)), (xp, pd.at(1)))
  juncao(xp, pd.at(1))
  // o percentil também não se agrega na data de origem, na data de corte nem na classe de alerta (linha comum)
  let xd = dir(f) + 5
  let yb = yr + 8
  agreg((xd, my(f, 2)), (xd, yb), (DO.at(0), yb), DO)
  for d in (DC, CA) { agreg((d.at(0), yb), d) }
  juncao(xd, my(f, 2))
  for d in (DC, CA) { juncao(d.at(0), yb) }

  hier-produto(P)
  hier-modelo(M, rotulo: "ce")
  no(..DC, [data de corte \ do treino], lado: "bd")
  no(..CA, [classe de alerta], lado: "bd")
  no(..DO, [data de origem], lado: "bd")
  no(..W, [semana], lado: "bd")
  no(..AI, [ano ISO], lado: "e")
  no(..NS, [n.º da semana], lado: "e")
  no(..MS, [mês], lado: "b")
  no(..TR, [trimestre], lado: "b")
  no(..AN, [ano], lado: "b")
  caixa-facto(f)

  // ================================================================ (c) PREVISÃO DE ATRIBUTO
  let y0 = 133
  let f = (x: 58, y: y0 + 22, w: 34, nome: [PREVISÃO DE ATRIBUTO], medidas: ([valor previsto], [valor real]))
  let T = (cx(f), y0 + 6)
  let M = (esq(f) - 17, y0 + 15)
  let A = (dir(f) + 26, y0 + 15)
  let yd = base(f) + 12
  let yb = yd + 7.5
  let O = (cx(f) - 30, yd)
  let CO = (cx(f) - 10, yd)
  let H = (cx(f) + 10, yd)
  let AV = (cx(f) + 27, yd)
  let OA = (O.at(0) - 10.5, yd - 4)
  let ON = (O.at(0) - 10.5, yd + 4)
  arco((esq(f) + 3, topo(f)), M)
  arco((dir(f) - 3, topo(f)), A)
  arco(M, T, seta: true)
  arco(A, T, seta: true)
  arco((cx(f) - 12, base(f)), O)
  arco((cx(f) - 4, base(f)), CO)
  arco((cx(f) + 4, base(f)), H)
  arco((cx(f) + 12, base(f)), AV)
  arco(O, OA)
  arco(O, ON)
  naodim(AV, (AV.at(0) + 2.5, yd - 4), [fim do alvo])
  // modelo: o previsto não se agrega entre modelos; o valor real repete-se em todos (AVG, MIN, MAX)
  let xm = M.at(0)
  agreg(lado-med(f, 0, lado: "e"), (xm, my(f, 0)))
  agreg(lado-med(f, 1, lado: "e"), (xm, my(f, 1)), M)
  ops((esq(f) + xm) / 2, my(f, 1) + 0.6, [AVG, MIN, MAX], ancora: top + center)
  juncao(xm, my(f, 0))
  // as duas medidas são logaritmos: AVG, MIN e MAX nas outras cinco dimensões (linhas com troços comuns)
  chave(f, 0, 1, lado: "d")
  let pc = ponta(f, 0, 1, lado: "d")
  let xa = A.at(0)
  agreg(pc, (xa, pc.at(1)), A)
  ops((pc.at(0) + xa) / 2, pc.at(1) - 0.55, [AVG, MIN, MAX], ancora: bottom + center)
  agreg((xa, pc.at(1)), (xa, yb), (O.at(0), yb))
  for d in (O, CO, H, AV) { agreg((d.at(0), yb), d) }
  juncao(xa, pc.at(1))
  for d in (CO, H, AV) { juncao(d.at(0), yb) }

  hier-modelo(M, rotulo: "ce")
  hier-atributo(A, rotulo: "c", com-tipo: false)
  no(..T, [tipo de atributo], lado: "c")
  no(..O, [semana de origem], lado: "bd")
  no(..OA, [ano ISO], lado: "e")
  no(..ON, [n.º da semana], lado: "e")
  no(..CO, [semana de corte \ do treino], lado: "bd")
  no(..H, [horizonte], lado: "bd")
  no(..AV, [semana-alvo], lado: "bd")
  caixa-facto(f)
})

#show: pagina-dfm
#figura
