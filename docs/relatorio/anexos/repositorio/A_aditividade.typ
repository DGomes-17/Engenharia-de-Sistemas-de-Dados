// Secção curada do Anexo A (aditividade das medidas): não vem dos catálogos, por isso edita-se aqui.
// gerar_anexo_a.py só a inclui no fim do A.typ. Provas: docs/auditoria/2026-12-14-excelencia/e06_modelacao_dimensional.py.
=== A.4 Aditividade e agregação permitida
<sec-a-4>
Classificação de Kimball e Ross (2013). Uma medida é #strong[aditiva] quando se soma em todas as dimensões do facto, #strong[semiaditiva] quando se soma só em algumas e #strong[não aditiva] quando não se soma em nenhuma; neste caso, agrega-se a partir das suas componentes ou não se agrega. A tabela cobre todas as medidas da #ref(<tab-5-6>), mais `desconto`, `preco_normalizado` e `n_linhas_origem`. Os sinalizadores booleanos contam-se.

#figure(kind: table, caption: [Aditividade e agregação permitida das medidas dos factos])[

#align(center)[#table(
    columns: (0.95fr, 1.5fr, 0.8fr, 3.6fr),
    align: (left,left,left,left,),
    table.header([Facto], [Medida], [Aditividade], [Agregação permitida e restrições],),
    table.hline(),
    [`fact_compra`], [`unidades_fidelizadas`], [aditiva], [soma em qualquer dimensão (dia, produto, loja, cliente). Os indicadores e os modelos excluem `cliente_anomalo`. Nunca se soma com as unidades do relatório (RC7)],
    [`fact_relatorio_vendas`], [`unidades_reportadas`, `unidades_reportadas_validas`], [aditivas], [soma por produto, loja e semana, dentro do relatório. Nunca se soma com `unidades_fidelizadas` (RC7)],
    [`fact_relatorio_vendas`], [`desconto`], [não aditiva], [fração de 0 a 1: não se soma; uma média só é descritiva e exclui `desconto_em_falta`],
    [`fact_relatorio_vendas`], [`preco_normalizado`], [não aditiva], [preço sem unidade monetária: não se soma e não entra nas variáveis dos modelos (I21, I53)],
    [`fact_reposicao`], [`unidades_repostas`], [aditiva], [soma em qualquer dimensão (produto, loja, semana)],
    [`fact_reposicao`], [`n_linhas_origem`], [aditiva], [linhas da origem com a mesma chave (mais de uma = `chave_duplicada`); a soma dá as linhas da origem agregadas],
    [`fact_interesse_pesquisa`], [`indice_interesse`], [não aditiva], [índice de 0 a 100 relativo a cada termo, na escala da fonte: não se soma nem se compara entre termos; a média de semanas do mesmo termo só é descritiva. NULL quando `valor_em_falta`],
    [`fact_opiniao_atributo`], [`n_reviews`, `soma_notas`, `n_positivas`, `n_verificadas`], [semiaditivas], [somam-se entre semanas do mesmo atributo. Entre atributos, a soma conta correspondências review × termo, e não reviews, porque uma review pode corresponder a vários termos. As taxas calculam-se depois de somar (soma ÷ soma), nunca como média das taxas semanais (#ref(<sec-5-7>))],
    [`fact_opiniao_atributo`], [`n_reviews_vestuario_semana`], [semiaditiva], [o mesmo valor em todas as linhas da semana: entra uma vez por semana, nunca somado entre atributos. Ao agregar semanas, soma-se sobre todas as semanas do período, e não só sobre as linhas do atributo: o facto é transacional, e uma semana sem linha tem quota 0],
    [`fact_opiniao_atributo`], [`n_produtos`], [não aditiva], [contagem distinta: não se soma entre semanas nem entre atributos],
    [`fact_tendencia_atributo`], [`pares_ativos`], [semiaditiva], [soma entre atributos do mesmo tipo, na mesma semana (cada produto tem uma categoria, uma cor e um tecido). Não se soma entre semanas, porque é um nível e não um fluxo, nem entre tipos],
    [`fact_tendencia_atributo`], [`unidades_fidelizadas_ativas`], [semiaditiva], [soma entre semanas e entre atributos do mesmo tipo; nunca entre tipos (cada unidade conta na categoria, na cor e no tecido do produto)],
    [`fact_tendencia_atributo`], [`intensidade`], [não aditiva], [rácio: agrega-se como soma de `unidades_fidelizadas_ativas` ÷ soma de `pares_ativos`, e não pela média das intensidades],
    [`fact_tendencia_atributo`], [`crescimento_homologo`, `residuo_sazonal`, `momentum_14d`, `aceleracao_7d`], [não aditivas], [diferenças de logaritmos: não se somam. A média por tipo no cartão `t_crescimento` é aceitável porque o cartão a apresenta como média: é um resumo descritivo, não o crescimento do tipo],
    [`fact_tendencia_atributo`], [`zscore_anomalia`], [não aditiva], [não se agrega; conta-se o número de semanas em cada classe de `alerta`],
    [`fact_tendencia_atributo`], [`interesse_homologo_gt`], [não aditiva], [diferença de índices do mesmo termo: não se soma nem se compara entre termos; só descritiva],
    [`fact_previsao`], [`valor_previsto`, `valor_real` (nível produto, `unidades_fidelizadas`)], [aditivas entre produtos], [somam-se entre produtos do mesmo modelo, que tem uma previsão por produto (cartão `v_produto_categoria`); nunca entre modelos, que preveem o mesmo valor, nem entre níveis],
    [`fact_previsao`], [`valor_previsto`, `valor_real` (nível atributo, `log_intensidade`)], [não aditivas], [logaritmos: não se somam. Os erros agregam-se por nível em `vw_avaliacao_modelo`],
    [`fact_previsao`], [`percentil_previsto`], [não aditiva], [posição numa distribuição: não se agrega],
  )]

] <tab-a-aditividade>
