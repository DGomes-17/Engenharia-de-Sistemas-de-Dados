// Figura 5.6 (era a 5.3 antes dos esquemas DFM, Figuras 5.3 a 5.5): modelo dimensional de visuelle_dw (5 dimensões e 7 factos; estado de 2026-12-10).
// Substitui fig5_3_modelo_dimensional.mmd/.png, que não tinham dw.fact_opiniao_atributo.
// Colunas: só as chaves e as medidas principais (o dicionário completo está no Anexo A).
#import "fig5_comum.typ": *
#show: pagina-figura

// Dimensões ao centro; à esquerda os factos de produto × loja, à direita as previsões e os factos por atributo.
// Cada chave estrangeira liga-se à dimensão por um barramento vertical; os pontos marcam as ligações.
#let xd = 56
#let wd = 38
#let xe = 0
#let xr = 110
#let wf = 40

#let modelo = (y: 0, cols: (("modelo_key", "PK"), ("codigo", ""), ("nivel", "produto ou tipo de atributo"), ("familia", "")))
#let produto = (y: 21, cols: (("produto_key", "PK"), ("produto_id", "chave natural"), ("estacao", ""),
  ("categoria_key", "FK"), ("cor_key", "FK"), ("tecido_key", "FK"), ("data_lancamento_ref", "aprox.")))
#let atributo = (y: 52, cols: (("atributo_key", "PK; −1, −2"), ("tipo", "categoria, cor, tecido"), ("valor", ""),
  ("termo_pesquisa", "GT e reviews"), ("termo_ambiguo", ""), ("qualidade_gt", "")))
#let data = (y: 80, cols: (("data_key", "PK, AAAAMMDD"), ("data", ""), ("inicio_semana", "segunda-feira"),
  ("semana_iso", ""), ("feriado_nacional", ""), ("periodo_saldos", "")))
#let loja = (y: 108, cols: (("loja_key", "PK"), ("loja_id", "chave natural")))

#let compra = (y: 14, cols: (("linha_id", "PK"), ("data_key", "FK"), ("produto_key", "FK"), ("loja_key", "FK"),
  ("cliente_id", "degenerada"), ("unidades_fidelizadas", ""), ("cliente_anomalo", "")))
#let relatorio = (y: 44, cols: (("produto_key", "PK, FK"), ("loja_key", "PK, FK"), ("semana_ciclo", "PK"),
  ("data_key", "FK"), ("unidades_reportadas", ""), ("unidades_reportadas_validas", ""), ("desconto", "")))
#let reposicao = (y: 76, cols: (("produto_key", "PK, FK"), ("loja_key", "PK, FK"), ("data_key", "PK, FK"),
  ("unidades_repostas", ""), ("chave_duplicada", "")))

#let previsao = (y: 0, cols: (("modelo_key", "PK, FK"), ("produto_key", "PK, FK; −2"), ("atributo_key", "PK, FK; −2"),
  ("data_origem_key", "PK, FK"), ("data_alvo_inicio_key", "PK, FK"), ("data_corte_treino_key", "FK"),
  ("data_alvo_fim_key", "FK"), ("valor_previsto", ""), ("valor_real", "")))
#let tendencia = (y: 34, cols: (("atributo_key", "PK, FK"), ("data_key", "PK, FK"), ("pares_ativos", ""),
  ("intensidade", ""), ("momentum_14d", ""), ("zscore_anomalia", ""), ("alerta", "")))
#let interesse = (y: 62, cols: (("atributo_key", "PK, FK"), ("data_key", "PK, FK"), ("indice_interesse", "0–100"),
  ("valor_em_falta", "−1 da fonte")))
#let opiniao = (y: 82, cols: (("atributo_key", "PK, FK"), ("data_key", "PK, FK"), ("n_reviews", ""),
  ("n_produtos", ""), ("soma_notas", ""), ("n_positivas", ""), ("n_verificadas", "")))

#let fim(t) = t.y + altura-tabela(t.cols.len())
#let esq(t, i) = (xe + wf, linha-y(t.y, i))
#let dir(t, i) = (xr, linha-y(t.y, i))

#desenho(150, 118, {
  // ---------------------------------------------------------------- ligações (antes das tabelas)
  // factos produto × loja → produto, data e loja
  barramento(52, (esq(compra, 2), esq(relatorio, 0), esq(reposicao, 0)), (xd, produto.y + 11))
  barramento(48, (esq(compra, 1), esq(relatorio, 3), esq(reposicao, 2)), (xd, data.y + 12))
  barramento(44, (esq(compra, 3), esq(relatorio, 1), esq(reposicao, 1)), (xd, loja.y + 5))
  // previsões → modelo e produto (uma ligação cada)
  seta(dir(previsao, 0), (xd + wd, linha-y(previsao.y, 0)))
  ponto(..dir(previsao, 0))
  seta(dir(previsao, 1), (96, linha-y(previsao.y, 1)), (96, produto.y + 11), (xd + wd, produto.y + 11))
  ponto(..dir(previsao, 1))
  // previsões e factos por atributo → atributo e data (os 4 papéis de dim_data em fact_previsao numa só ligação)
  // (o verde, do facto das reviews, desenha-se primeiro: o troço comum fica a preto)
  barramento(102, (dir(opiniao, 0),), (xd + wd, atributo.y + 9), cor: borda-novo)
  barramento(99, (dir(opiniao, 1),), (xd + wd, data.y + 15), cor: borda-novo)
  barramento(102, (dir(previsao, 2), dir(tendencia, 0), dir(interesse, 0)), (xd + wd, atributo.y + 9))
  barramento(99, (dir(previsao, 3), dir(tendencia, 1), dir(interesse, 1)), (xd + wd, data.y + 15))
  // outrigger: o produto referencia o atributo três vezes
  seta((xd + wd / 2, fim(produto)), (xd + wd / 2, atributo.y))
  rotulo(xd + wd / 2, (fim(produto) + atributo.y) / 2, 32, [3 papéis: categoria, cor, tecido], tam: 5.2pt)

  // ---------------------------------------------------------------- tabelas
  tabela(xd, modelo.y, wd, "dim_modelo", modelo.cols, cabecalho: cab-dim)
  tabela(xd, produto.y, wd, "dim_produto", produto.cols, cabecalho: cab-dim)
  tabela(xd, atributo.y, wd, "dim_atributo", atributo.cols, cabecalho: cab-dim)
  tabela(xd, data.y, wd, "dim_data", data.cols, cabecalho: cab-dim)
  tabela(xd, loja.y, wd, "dim_loja", loja.cols, cabecalho: cab-dim)

  tabela(xe, compra.y, wf, "fact_compra", compra.cols)
  tabela(xe, relatorio.y, wf, "fact_relatorio_vendas", relatorio.cols)
  tabela(xe, reposicao.y, wf, "fact_reposicao", reposicao.cols)

  tabela(xr, previsao.y, wf, "fact_previsao", previsao.cols)
  tabela(xr, tendencia.y, wf, "fact_tendencia_atributo", tendencia.cols)
  tabela(xr, interesse.y, wf, "fact_interesse_pesquisa", interesse.cols)
  tabela(xr, opiniao.y, wf, "fact_opiniao_atributo", opiniao.cols, cabecalho: fundo-novo, stroke: 0.7pt + borda-novo)
})
