# Impressões digitais só de leitura (papel `auditoria_ro`)

Método: por tabela, número de linhas e soma de `hashtext(row(colunas de negócio)::text)`, excluindo as mesmas colunas técnicas que `docs/auditoria/e2e/comparar.py` do repositório (`execucao_id`, datas de registo, …). «Antes» = depois do pipeline do README; «depois» = depois da 2.ª execução de `dimensoes`, `factos_internos --modo incremental`, `google_trends --modo incremental` e `main_analise --etapa todas`, à mesma data de referência 2020-02-24.

## Resumo (antes)

| grandeza | valor |
|---|---|
| fact_compra | [3150684, 3198407] |
| fact_reposicao | [939678, 4906496] |
| fact_relatorio_vendas | [1280416, 1602091, 1598651] |
| fact_interesse_pesquisa | [21120, 1050882.6000000015, 660] |
| fact_tendencia_atributo | [13685, 4655.180358874233, 192, 77, 115] |
| fact_previsao | [56881, 2789928.7717791107, 1993, 9435] |
| ml.avaliacao_deteccao | [40, 18.472641626726833, 20.3158735332285] |
| ml.comparacao_atributo | {'linhas': 126, 'mae': 50.34310255298741, 'mae_b0_puro': 50.06553836166723, 'ganho_vs_b0_puro': -1.3360663956238625, 'ganho_vs_b0_const': 0.14909188103697346, 'ic95_inf': -6.820858480253442, 'ic95_sup': 1.8216582364678109, 'mase': 136.31483462224892, 'wape': 59.61527802657388, 'vies': 23.36369977463 |
| ctl.watermark | [['analise.deteccao', '2019-12-23 00:00:00', '2020-02-24'], ['analise.previsao', '2020-02-10 00:00:00', '2020-02-24'], ['analise.sensibilidade', None, '2020-02-24'], ['analise.tendencias', '2020-02-17 00:00:00', '2020-02-24'], ['gtrends.vis2_gtrends_data', '2019-12-16 00:00:00', '2020-02-24'], ['ori |
| ctl.quarentena | [3618, 'Q01,Q02,Q03,Q04,Q05,Q07,Q09,Q10'] |
| ctl.quarentena_por_regra | [['Q01', 3381], ['Q02', 1], ['Q03', 1], ['Q04', 1], ['Q05', 3], ['Q07', 222], ['Q09', 3], ['Q10', 6]] |
| ctl.quarentena_detecao | [3840] |
| ctl.execucao | [10, 10, 0] |
| ctl.erro | [0] |
| stg_linhas | [['compra_cliente', 3150684], ['interesse_pesquisa', 21120], ['loja', 129], ['produto', 5577], ['relatorio_vendas', 1280416], ['reposicao', 939678]] |
| dims | [['dim_produto', 5579], ['dim_loja', 129], ['dim_atributo', 98], ['dim_data', 2922], ['dim_modelo', 26]] |

## Estado dos factos internos por chaves naturais (consultas de `tests/test_fase3_factos.py::estado_factos`)

| facto | antes | depois | igual |
|---|---|---|---|
| fact_compra | [3150684, '505329109079368601077', 3198407] | [3150684, '505329109079368601077', 3198407] | sim |
| fact_reposicao | [939678, '-114738433531299933490', 4906496] | [939678, '-114738433531299933490', 4906496] | sim |
| fact_relatorio_vendas | [1280416, '-5532495565157374812592', 1598651] | [1280416, '-5532495565157374812592', 1598651] | sim |

## Por tabela: antes → depois

| tabela | linhas antes | linhas depois | conteúdo de negócio igual | colunas excluídas |
|---|---|---|---|---|
| dw:ctl.erro | 0 | 0 | sim | execucao_id, ocorrido_em |
| dw:ctl.execucao | 10 | 20 | não | execucao_id, inicio, fim |
| dw:ctl.ficheiro_externo | 1 | 1 | sim | copia_landing, execucao_id, recebido_em |
| dw:ctl.quarentena | 3618 | 3618 | sim | execucao_id, criado_em, ultima_execucao_id, ultima_detecao_em |
| dw:ctl.quarentena_detecao | 3840 | 4284 | não | execucao_id, detetado_em |
| dw:ctl.regra_qualidade | 10 | 10 | sim |  |
| dw:ctl.script_sql | 11 | 11 | sim | aplicado_em |
| dw:ctl.watermark | 8 | 8 | sim | execucao_id, atualizado_em |
| dw:dw.dim_atributo | 98 | 98 | sim |  |
| dw:dw.dim_data | 2922 | 2922 | sim |  |
| dw:dw.dim_loja | 129 | 129 | sim | atualizado_em |
| dw:dw.dim_modelo | 26 | 26 | sim |  |
| dw:dw.dim_produto | 5579 | 5579 | sim | atualizado_em |
| dw:dw.fact_compra | 3150684 | 3150684 | sim | execucao_id |
| dw:dw.fact_interesse_pesquisa | 21120 | 21120 | sim | execucao_id |
| dw:dw.fact_previsao | 56881 | 56881 | sim | execucao_id |
| dw:dw.fact_relatorio_vendas | 1280416 | 1280416 | sim | execucao_id |
| dw:dw.fact_reposicao | 939678 | 939678 | sim | execucao_id |
| dw:dw.fact_tendencia_atributo | 13685 | 13685 | sim | execucao_id |
| dw:ml.avaliacao_deteccao | 40 | 40 | sim | execucao_id |
| dw:ml.comparacao_atributo | 126 | 126 | sim | execucao_id |
| dw:ml.painel_par_semana | 4521954 | 4521954 | sim |  |
| dw:ml.sensibilidade_par_ativo | 9 | 9 | sim | execucao_id |
| dw:ml.variaveis_produto_d14 | 5577 | 5577 | sim |  |
| dw:raw.compra_cliente | 3150685 | 3150685 | sim | execucao_id |
| dw:raw.desconto_semanal | 1280416 | 1280416 | sim | execucao_id |
| dw:raw.gtrends_interesse | 21120 | 21120 | sim | execucao_id |
| dw:raw.lancamento_produto_loja | 106850 | 106850 | sim | execucao_id |
| dw:raw.loja | 129 | 129 | sim | execucao_id |
| dw:raw.produto | 5577 | 5577 | sim | execucao_id |
| dw:raw.produto_marco | 5577 | 5577 | sim | execucao_id |
| dw:raw.reposicao | 939679 | 939679 | sim | execucao_id |
| dw:raw.venda_semanal_relatorio | 1280416 | 1280416 | sim | execucao_id |
| dw:stg.compra_cliente | 3150684 | 0 | não |  |
| dw:stg.interesse_pesquisa | 21120 | 0 | não |  |
| dw:stg.loja | 129 | 129 | sim |  |
| dw:stg.produto | 5577 | 5577 | sim |  |
| dw:stg.relatorio_vendas | 1280416 | 0 | não |  |
| dw:stg.reposicao | 939678 | 0 | não |  |
| origem:origem.cliente | 665285 | 665285 | sim |  |
| origem:origem.compra_cliente | 3184162 | 3184162 | sim |  |
| origem:origem.desconto_semanal | 1282200 | 1282200 | sim |  |
| origem:origem.importacao | 4 | 4 | sim | importado_em |
| origem:origem.lancamento_produto_loja | 106850 | 106850 | sim |  |
| origem:origem.loja | 129 | 129 | sim |  |
| origem:origem.produto | 5577 | 5577 | sim |  |
| origem:origem.reposicao | 949766 | 949766 | sim |  |
| origem:origem.venda_semanal_relatorio | 1282200 | 1282200 | sim |  |

Diferenças esperadas por desenho: `ctl.execucao` (novas execuções com 0 linhas carregadas), `ctl.quarentena_detecao` (uma deteção por problema e por execução), `stg.*` (transitório; truncado em cada carga). Os factos `dw.*`, `raw.*`, `ctl.quarentena`, `ctl.watermark` e as tabelas `ml.*` são iguais nas colunas de negócio.
