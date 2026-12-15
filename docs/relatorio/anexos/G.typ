// Anexo G — resultados completos. As tabelas leem os CSV exportados do DW (G_dados.typ, gerado por gerar_anexo_g.py)
// com csv() e arredondam-nos aqui; nenhum número é escrito à mão (REL2-07).
#import "../zaza.typ": *
#import "G_dados.typ": exportacao, csvs

#let ler(nome) = csv(bytes(csvs.at(nome)), row-type: dictionary)
#let data-pt(iso) = iso.split("-").rev().join("/")

// Regra de arredondamento do relatório: vírgula decimal, sinal de menos tipográfico e o sinal mantido quando um valor
// negativo arredonda para zero («−0,000», como na formatação do Python). Célula vazia (IC sem réplicas) → «---».
#let num(s, casas: 3) = {
  if s == "" { return [---] }
  let x = float(s)
  let k = str(int(calc.round(calc.abs(x) * calc.pow(10, casas))))
  if casas > 0 {
    while k.len() <= casas { k = "0" + k }
    k = k.slice(0, k.len() - casas) + "," + k.slice(k.len() - casas)
  }
  if x < 0 { "−" + k } else { k }
}
// Texto gerado pelo código (ml.robustez_leitura): vírgula decimal e sinal de menos, sem mexer no resto.
#let texto-pt(s) = s.replace(regex("(\d)\.(\d)"), m => m.captures.at(0) + "," + m.captures.at(1)).replace(
  regex("-(\d)"), m => "−" + m.captures.at(0))
#let metrica-pt = (wape: "WAPE", spearman: "Spearman", prec_top10: "Precisão top-10%")

#let tabela-deteccao(variante) = {
  let linhas = ler("G_avaliacao_deteccao.csv").filter(r => r.variante == variante)
  align(center, table(
    columns: 9,
    align: (left, left) + (right,) * 7,
    table.header([Corte], [Modelo], [Treino], [Teste], [WAPE], [Spearman], [Precisão top-10%], [sMAPE], [RMSE]),
    table.hline(),
    ..linhas.map(r => (r.data_corte, raw(r.modelo_codigo), r.n_treino, r.n_teste, num(r.wape), num(r.spearman),
      num(r.prec_top10), num(r.smape), num(r.rmse, casas: 1))).flatten(),
  ))
}

#let tabela-comparacao(ficheiro, periodo, tipo) = {
  let linhas = ler(ficheiro).filter(r => r.periodo == periodo and r.tipo == tipo)
  align(center, table(
    columns: 15,
    align: (left,) + (right,) * 14,
    table.header([Modelo], [h], [n], [Origens], [MAE], [MAE B0], [Ganho vs B0], [Ganho vs B0 c/ const.],
      [IC 95% inf.], [IC 95% sup.], [MASE], [WAPE], [Viés], [sMAPE], [RMSE]),
    table.hline(),
    ..linhas.map(r => (raw(r.modelo_codigo), r.horizonte, r.n, r.n_origens, num(r.mae), num(r.mae_b0_puro),
      num(r.ganho_vs_b0_puro), num(r.ganho_vs_b0_const), num(r.ic95_inf), num(r.ic95_sup), num(r.mase),
      num(r.wape), num(r.vies), num(r.smape), num(r.rmse))).flatten(),
  ))
}

#let nota-amostra = [#emph[IC sem valor inferencial: 1 ou 2 blocos de] bootstrap #emph[\(ver a ressalva no início).]]

#inicio-anexo("G", quebra: false)
#paisagem[
#attachment(caption: [Resultados completos], numbering: "A")[

Resultados das tabelas de avaliação do esquema `ml`, exportados só por leitura do DW principal do grupo (#raw(exportacao.base), referência 2020-02-24) a #data-pt(exportacao.data), depois da execução final de 10/12/2026. Cada tabela sai de um CSV com todas as linhas e precisão total, que vai anexado a este PDF e está no repositório (`anexos/repositorio/G_*.csv`). As tabelas arredondam a 3 casas decimais; o RMSE da deteção precoce, em unidades, a 1 casa. Não há dados individuais de clientes: os resultados são agregados por produto, atributo, corte ou origem.
#for (nome, texto) in csvs.pairs().filter(((n, _)) => n.starts-with("G_")) {
  pdf.attach(nome, bytes(texto), mime-type: "text/csv", description: "Resultados completos exportados do DW, precisão total")
}

#let execucoes = ler("execucoes.csv")
#let por-tabela(t) = execucoes.filter(e => e.tabela == t).map(e => e.execucao_id + " (" + e.etapa + ")").join(", ")
#align(center)[#table(
    columns: 5,
    align: (left, left, right, left, left),
    table.header([CSV], [Tabela de origem], [Linhas], [Execução em `ctl.execucao`], [Onde está]),
    table.hline(),
    [`G_avaliacao_deteccao.csv`], [`ml.avaliacao_deteccao`], [#ler("G_avaliacao_deteccao.csv").len()], [#por-tabela("ml.avaliacao_deteccao")], [variantes `oficial` e `lancamento_mais_0`: Tabelas #ref(<tab-g-1>, supplement: none) e #ref(<tab-g-2>, supplement: none). As da robustez (`retroativo_2018` e `referencia_2019`, por corte) ficam só no CSV: o resumo está na #ref(<tab-g-9>)],
    [`G_comparacao_atributo.csv`], [`ml.comparacao_atributo`], [#ler("G_comparacao_atributo.csv").len()], [#por-tabela("ml.comparacao_atributo")], [todas: Tabelas #ref(<tab-g-3>, supplement: none) a #ref(<tab-g-8>, supplement: none)],
    [`G_robustez_deteccao.csv`], [`ml.robustez_deteccao`], [#ler("G_robustez_deteccao.csv").len()], [#por-tabela("ml.robustez_deteccao")], [todas: #ref(<tab-g-9>)],
    [`G_robustez_leitura.csv`], [`ml.robustez_leitura`], [#ler("G_robustez_leitura.csv").len()], [#por-tabela("ml.robustez_leitura")], [todas: #ref(<tab-g-10>)],
    [`G_antecedencia_deteccao.csv`], [`ml.antecedencia_deteccao`], [#ler("G_antecedencia_deteccao.csv").len()], [#por-tabela("ml.antecedencia_deteccao")], [todas: #ref(<tab-g-11>)],
    [`G_curva_espera_deteccao.csv`], [`ml.curva_espera_deteccao`], [#ler("G_curva_espera_deteccao.csv").len()], [#por-tabela("ml.curva_espera_deteccao")], [todas: #ref(<tab-g-12>)],
    [`G_persistencia_alertas.csv`], [`ml.persistencia_alertas`], [#ler("G_persistencia_alertas.csv").len()], [#por-tabela("ml.persistencia_alertas")], [todas: #ref(<tab-g-13>)],
    [`G_comparacao_reviews.csv`], [`ml.comparacao_reviews`], [#ler("G_comparacao_reviews.csv").len()], [#por-tabela("ml.comparacao_reviews")], [origens de 2019: Tabelas #ref(<tab-g-14>, supplement: none) a #ref(<tab-g-16>, supplement: none). As de 2019-12-23 a 2020-02 ficam só no CSV (amostra pequena, como nas Tabelas #ref(<tab-g-6>, supplement: none) a #ref(<tab-g-8>, supplement: none))],
  )]

As execuções 112 a 114 são da própria bateria de testes de 10/12/2026: os testes de idempotência repetem a análise no DW principal e confirmam que os resultados de negócio não mudam (#ref(<anexo-e>)). O script `docs/relatorio/anexos/gerar_anexo_g.py` repete a exportação (só `SELECT`, com `\copy … TO STDOUT WITH CSV HEADER`); usa o utilizador do DW porque o papel só de leitura do Metabase não vê o esquema `ml`. Os acertos em produtos da #ref(<tab-2-opcoes>) saem destes CSV (G.1, G.3 e G.4, incluindo as variantes que ficam só no CSV) por `src/analise/viabilidade.py`, e `tests/unitarios/test_viabilidade.py` confere-os.

#strong[Métricas.] A WAPE, o viés, o sMAPE e o RMSE estão na escala original: unidades fidelizadas de D+14 a D+83 na deteção precoce, intensidade por par ativo na previsão por atributo. O viés da deteção precoce não está nas Tabelas #ref(<tab-g-1>, supplement: none) e #ref(<tab-g-2>, supplement: none), porque `ml.avaliacao_deteccao` não o guarda: a média dos 4 cortes de 2019 vem da vista `dw.vw_avaliacao_modelo` (#ref(<tab-7-5>)). O MAE e o MASE da previsão por atributo estão na escala log. O sMAPE vai de 0 a 2, e um termo com valor real e previsto iguais a 0 vale 0. O RMSE só se compara entre modelos nas mesmas linhas (D-09, ADR-0011).

#strong[Validade (#ref(<cap-7>)):] as origens e os cortes de 2019 foram usados na análise exploratória e #strong[não são validação independente]. Os 4 cortes de 2018 da experiência de robustez (G.3) nunca tinham sido usados.

#strong[Ressalva sobre o período posterior.] No período 2019-12-23 a 2020-02 (Tabelas #ref(<tab-g-6>, supplement: none) a #ref(<tab-g-8>, supplement: none)) há só 8 origens a 1 semana, 5 a 4 semanas e 1 a 8 semanas, isto é, 1 ou 2 blocos de #emph[bootstrap]. #strong[Os intervalos de confiança destas tabelas não permitem conclusões inferenciais fiáveis.] São apresentados só para que os resultados fiquem completos.

=== G.1 Deteção precoce por produto (`ml.avaliacao_deteccao`)
<sec-g-1>
Métricas por corte trimestral da origem móvel. A variante `oficial` (lançamento = 1.ª reposição + 7 dias) é a que alimenta `fact_previsao`\; `lancamento_mais_0` é a sensibilidade C2. Os modelos estão descritos no #ref(<cap-7>) (#ref(<sec-7-2>) e #ref(<tab-7-5>)).

#figure(kind: table, caption: [Deteção precoce, variante oficial])[
#tabela-deteccao("oficial")
] <tab-g-1>
#figure(kind: table, caption: [Deteção precoce, variante de sensibilidade lancamento\_mais\_0])[
#tabela-deteccao("lancamento_mais_0")
] <tab-g-2>
=== G.2 Previsão por atributo (`ml.comparacao_atributo`)
<sec-g-2>
Comparação emparelhada de cada modelo com o sazonal ingénuo nas mesmas linhas. Ganho = 1 − MAE ÷ MAE do sazonal ingénuo (puro ou com constante); IC 95% por #emph[bootstrap] em blocos de 4 semanas (400 réplicas). A comparação está dividida por período e tipo de atributo.

#figure(kind: table, caption: [Categoria, origens de 2019 (não independentes)])[
#tabela-comparacao("G_comparacao_atributo.csv", "2019", "categoria")
] <tab-g-3>
#figure(kind: table, caption: [Cor, origens de 2019 (não independentes)])[
#tabela-comparacao("G_comparacao_atributo.csv", "2019", "cor")
] <tab-g-4>
#figure(kind: table, caption: [Tecido, origens de 2019 (não independentes)])[
#tabela-comparacao("G_comparacao_atributo.csv", "2019", "tecido")
] <tab-g-5>
#figure(kind: table, caption: [Categoria, origens de 2019-12-23 a 2020-02 (amostra pequena)])[
#tabela-comparacao("G_comparacao_atributo.csv", "2019-12-23_a_2020-02", "categoria")
] <tab-g-6>
#nota-amostra

#figure(kind: table, caption: [Cor, origens de 2019-12-23 a 2020-02 (amostra pequena)])[
#tabela-comparacao("G_comparacao_atributo.csv", "2019-12-23_a_2020-02", "cor")
] <tab-g-7>
#nota-amostra

#figure(kind: table, caption: [Tecido, origens de 2019-12-23 a 2020-02 (amostra pequena)])[
#tabela-comparacao("G_comparacao_atributo.csv", "2019-12-23_a_2020-02", "tecido")
] <tab-g-8>
#nota-amostra

=== G.3 Robustez da deteção precoce (`ml.robustez_deteccao`, `ml.robustez_leitura`)
<sec-g-3>
Experiência isolada do pré-registo P-04 a P-06 (`src/analise/experiencia_robustez.py`). Compara dois modelos de deteção pela média dos 4 cortes: em 2018, cortes nunca usados; em 2019, os cortes oficiais. O IC 95% vem de um #emph[bootstrap] por conglomerado: as semanas de lançamento são sorteadas com reposição dentro de cada corte, com o mesmo sorteio para todos os modelos. A diferença é a − b: na WAPE, negativa favorece a; no Spearman e na precisão no top-10%, positiva favorece a.

#let robustez = ler("G_robustez_deteccao.csv")
#figure(kind: table, caption: [Robustez: diferenças entre modelos e IC 95%])[

#nota[#robustez.first().replicas réplicas, semente #robustez.first().semente, em todas as linhas.]

#align(center)[#table(
    columns: 12,
    align: (left, left, left, left) + (right,) * 8,
    table.header([Período], [Modelo a], [Modelo b], [Métrica], [Cortes], [Produtos de teste], [Média a], [Média b],
      [a − b], [IC 95% inf.], [IC 95% sup.], [Cortes com a melhor]),
    table.hline(),
    ..robustez.map(r => (r.periodo, raw(r.modelo_a), raw(r.modelo_b), metrica-pt.at(r.metrica), r.n_cortes, r.n_teste,
      num(r.media_a), num(r.media_b), num(r.diferenca), num(r.ic95_inf), num(r.ic95_sup), r.cortes_a_melhor)).flatten(),
  )]

] <tab-g-9>
#figure(kind: table, caption: [Robustez: regras de leitura pré-registadas e resultado])[

#nota[Texto escrito pelo código a partir da #ref(<tab-g-9>) (diferenças com 4 casas), seja qual for o resultado. É daqui que saem as leituras do #ref(<cap-7>).]

#align(center)[#table(
    columns: (auto, auto, 1.3fr, auto, 2fr),
    align: left,
    table.header([Hipótese], [Período], [Regra pré-registada], [Resultado], [Evidência]),
    table.hline(),
    ..ler("G_robustez_leitura.csv").map(r => (r.hipotese, r.periodo, r.regra, strong(r.resultado),
      r.detalhe.split(" | ").map(texto-pt).join(linebreak()))).flatten(),
  )]

] <tab-g-10>
=== G.4 Avaliação dos alertas (D-03)
<sec-g-4>
Os alertas `aceleracao_forte` da deteção precoce, nos cortes de 2019 e com o alvo conhecido. A precisão é a fração dos alertas que acertam no top-10% real; a cobertura é a fração do top-10% real que recebe alerta. A antecedência equivalente é o menor número de dias de vendas que a regra sem modelo (ordenar pelos talões desde o lançamento) tem de esperar para igualar a precisão no top-10% do modelo; 0 quer dizer que a regra já o iguala na origem.

#figure(kind: table, caption: [Alertas e antecedência equivalente da deteção precoce])[

#align(center)[#table(
    columns: 10,
    align: (left,) + (right,) * 9,
    table.header([Modelo], [Cortes], [Produtos no top-10%], [Alertas], [Alertas certos], [Precisão dos alertas],
      [Cobertura], [Precisão top-10% do modelo], [Precisão top-10% da regra D1–14], [Antecedência equivalente (dias)]),
    table.hline(),
    ..ler("G_antecedencia_deteccao.csv").map(r => (raw(r.modelo_codigo), r.n_cortes, r.n_top10, r.n_alertas,
      r.n_verdadeiros, num(r.precisao_alertas), num(r.cobertura_alertas), num(r.prec_top10_modelo),
      num(r.prec_top10_vendas_d14), r.antecedencia_equivalente_dias)).flatten(),
  )]

] <tab-g-11>
#let curva = ler("G_curva_espera_deteccao.csv")
#let grupos = 7
#let por-grupo = calc.ceil(curva.len() / grupos)
#figure(kind: table, caption: [Curva de espera da regra sem modelo])[

#nota[Precisão no top-10% (média dos #curva.first().n_cortes cortes de 2019) de uma regra que ordena os produtos pelas unidades vendidas desde o lançamento até à origem + _k_ dias. Em _k_ = 0 só usa os talões de D1 a D14.]

#align(center)[#table(
    columns: grupos * 2,
    align: right,
    table.header(..range(grupos).map(g => ([_k_ (dias)], [Precisão])).flatten()),
    table.hline(),
    ..range(por-grupo).map(i => range(grupos).map(g => {
      let j = g * por-grupo + i
      if j < curva.len() { (curva.at(j).dias_espera, num(curva.at(j).precisao_media)) } else { ([], []) }
    }).flatten()).flatten(),
  )]

] <tab-g-12>
#let direcao-pt = (subida_anomala: "subida anómala", queda_anomala: "queda anómala")
#figure(kind: table, caption: [Persistência dos alertas por atributo])[

#nota[Um alerta (|_z_| ≥ 3) na semana _s_ é persistente se a média do crescimento homólogo nas 4 semanas seguintes fica a pelo menos 1 MAD escalado da linha de base, no mesmo sentido. A taxa base é a mesma medida nas semanas sem alerta, e o _lift_ é a razão entre as duas. Só contam as semanas com as 4 seguintes já terminadas (avaliáveis).]

#align(center)[#table(
    columns: 8,
    align: (left, left) + (right,) * 6,
    table.header([Tipo], [Direção], [Alertas], [Avaliáveis], [Persistentes], [Taxa de persistência], [Taxa base], [_Lift_]),
    table.hline(),
    ..ler("G_persistencia_alertas.csv").map(r => (r.tipo, direcao-pt.at(r.direcao), r.n_alertas, r.n_avaliaveis,
      r.n_persistentes, num(r.taxa_persistencia), num(r.taxa_base), num(r.lift, casas: 2))).flatten(),
  )]

] <tab-g-13>
=== G.5 Valor preditivo das reviews (`ml.comparacao_reviews`)
<sec-g-5>
Experiência isolada da Fase 9 (P-07), construída como a previsão por atributo (G.2): os mesmos termos, origens e horizontes da previsão por atributo. O sinal das reviews é a variação homóloga, em 4 semanas, da quota de reviews do atributo. `A_MOMENTUM_AMOSTRA_REV` é o `A_MOMENTUM` só nas linhas onde o `A_MOMENTUM_REV` tem previsão: é com ele que o `A_MOMENTUM_REV` se compara, na mesma amostra. O resultado é negativo: o sinal das reviews não melhorou a previsão (#ref(<cap-7>)).

#figure(kind: table, caption: [Reviews, categoria, origens de 2019 (não independentes)])[
#tabela-comparacao("G_comparacao_reviews.csv", "2019", "categoria")
] <tab-g-14>
#figure(kind: table, caption: [Reviews, cor, origens de 2019 (não independentes)])[
#tabela-comparacao("G_comparacao_reviews.csv", "2019", "cor")
] <tab-g-15>
#figure(kind: table, caption: [Reviews, tecido, origens de 2019 (não independentes)])[
#tabela-comparacao("G_comparacao_reviews.csv", "2019", "tecido")
] <tab-g-16>

#strong[Códigos dos modelos por atributo] (catálogo `dim_modelo`\; #ref(<cap-7>), #ref(<tab-7-8>)):

- `A_B0_CONST`: Sazonal ingénuo com constante
- `A_B0_PURO`: Sazonal ingénuo puro
- `A_ETS`: ETS / Holt-Winters
- `A_GT`: Regressão com Google Trends
- `A_MOMENTUM`: Regressão com momentum dos talões
- `A_MOMENTUM_ACEL`: Regressão com momentum e aceleração
- `A_MOMENTUM_GT`: Regressão com momentum e Google Trends

#strong[Modelos da experiência das reviews] (fora do `dim_modelo`: não alimentam `fact_previsao`):

- `A_REV`: sazonal ingénuo + sinal das reviews
- `A_MOMENTUM_REV`: sazonal ingénuo + momentum dos talões + sinal das reviews
- `A_MOMENTUM_AMOSTRA_REV`: `A_MOMENTUM` nas mesmas linhas do `A_MOMENTUM_REV`

#strong[Códigos dos modelos por produto:]

- `P_INGENUO_CAT`: Média da categoria (ingénuo)
- `P_M0`: M0 --- informação de lançamento
- `P_M1_GT`: M1 --- lançamento + Google Trends
- `P_M2_TALOES`: M2 --- lançamento + talões dos primeiros 14 dias
- `P_M3_TALOES_GT`: M3 --- talões + Google Trends
- `R_LOGLINEAR_D14`: referência log-linear, log1p(alvo) = _a_ + _b_ · log1p(talões D1–14), ajustada no treino de cada corte (só na robustez)
- `R_REGRA_D14`: regra sem modelo que ordena pelos talões D1–14; não está nas unidades do alvo, por isso não tem WAPE, sMAPE nem RMSE (só na robustez)

] <anexo-g>
]
