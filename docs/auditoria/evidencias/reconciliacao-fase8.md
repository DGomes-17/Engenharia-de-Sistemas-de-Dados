# Reconciliação com os números da Fase 8 do repositório

Fonte da auditoria: impressão digital só de leitura (papel `auditoria_ro`) das bases isoladas `zaza_auditoria`, depois do pipeline do README à data de referência 2020-02-24.

## A. `docs/auditoria/e2e/resumo_somas.txt` (secção `visuelle_dw` do ambiente de desenvolvimento do repositório)

| grandeza | auditoria | repositório (Fase 8) | resultado | nota |
|---|---|---|---|---|
| fact_compra linhas | 3150684 | 3150684 | igual |  |
| fact_compra Σ unidades_fidelizadas | 3198407 | 3198407 | igual |  |
| fact_reposicao linhas | 939678 | 939678 | igual |  |
| fact_reposicao Σ unidades_repostas | 4906496 | 4906496 | igual |  |
| fact_relatorio_vendas linhas | 1280416 | 1280416 | igual |  |
| fact_relatorio_vendas Σ unidades_reportadas_validas | 1602091 | 1602091 | igual |  |
| fact_interesse_pesquisa linhas | 21120 | 21120 | igual |  |
| fact_interesse_pesquisa Σ indice_interesse | 1050882.6 | 1050882.6 | igual |  |
| fact_interesse_pesquisa nulos | 660 | 660 | igual |  |
| fact_tendencia_atributo linhas | 13685 | 13685 | igual |  |
| fact_tendencia_atributo Σ intensidade | 4655.180359 | 4655.180359 | igual |  |
| fact_tendencia_atributo alertas | 192 | 192 | igual |  |
| fact_previsao linhas | 56881 | 56881 | igual |  |
| fact_previsao Σ valor_previsto | 2789928.772 | 2789928.773 | DIFERE | ETS pode diferir na 3.ª casa entre plataformas (I1) |
| fact_previsao alertas aceleracao_forte | 1993 | 1993 | igual |  |
| ml.avaliacao_deteccao linhas | 40 | 40 | igual |  |
| ml.avaliacao_deteccao Σ wape | 18.472641627 | 18.472641627 | igual |  |
| ml.avaliacao_deteccao Σ spearman | 20.315873533 | 20.315873533 | igual |  |
| ml.comparacao_atributo linhas | 126 | 126 | igual |  |
| ml.comparacao_atributo somas (auditoria: todas as colunas double) | mae=50.343102553; mae_b0_puro=50.065538362; ganho_vs_b0_puro=-1.336066396; ganho_vs_b0_const=0.149091881; ic95_inf=-6.82085848; ic95_sup=1.821658236; mase=136.314834622; wape=59.615278027; vies=23.363699775 | 50.343073032 ganho=-1.336018176 | DIFERE | comparar a soma 50.343073032 e o ganho -1.336018176 com as colunas correspondentes |
| ctl.quarentena linhas | 3618 | 3618 | igual |  |
| ctl.quarentena regras | Q01,Q02,Q03,Q04,Q05,Q07,Q09,Q10 | Q01,Q02,Q03,Q04,Q05,Q07,Q09,Q10 | igual |  |
| ctl.watermark | analise.deteccao=2019-12-23 00:00:00@2020-02-24; analise.previsao=2020-02-10 00:00:00@2020-02-24; analise.sensibilidade=None@2020-02-24; analise.tendencias=2020-02-17 00:00:00@2020-02-24; gtrends.vis2_gtrends_data=2019-12-16 00:00:00@2020-02-24; origem.compra_cliente=2020-02-23 21:15:42@2020-02-24; origem.reposicao=2020-02-17 00:00:00@2020-02-24; origem.venda_semanal_relatorio=2020-02-17 00:00:00@2020-02-24 | analise.deteccao=2019-12-23 00:00:00@2020-02-24; analise.previsao=2020-02-10 00:00:00@2020-02-24; analise.tendencias=2020-02-17 00:00:00@2020-02-24; gtrends.vis2_gtrends_data=2019-12-16 00:00:00@2020-02-24; origem.compra_cliente=2020-02-23 21:15:42@2020-02-24; origem.reposicao=2020-02-17 00:00:00@2020-02-24; origem.venda_semanal_relatorio=2020-02-17 00:00:00@2020-02-24 | DIFERE |  |

## B. Linhas por tabela do DW vs `comparacao_dw.json` (linhas_b = execução de ponta a ponta do repositório em bases temporárias; linhas_a = DW de desenvolvimento)

| tabela | auditoria | e2e (linhas_b) | dev (linhas_a) | auditoria = e2e? |
|---|---|---|---|---|
| ctl.erro | 0 | 0 | 4 | igual |
| ctl.execucao | 10 | 10 | 135 | igual |
| ctl.ficheiro_externo | 1 | 1 | 1 | igual |
| ctl.quarentena | 3618 | 3618 | 3618 | igual |
| ctl.quarentena_detecao | 3840 | 3840 | 17665 | igual |
| ctl.regra_qualidade | 10 | 10 | 10 | igual |
| ctl.script_sql | 11 | 11 | 11 | igual |
| ctl.watermark | 8 | 8 | 8 | igual |
| dw.dim_atributo | 98 | 98 | 98 | igual |
| dw.dim_data | 2922 | 2922 | 2922 | igual |
| dw.dim_loja | 129 | 129 | 129 | igual |
| dw.dim_modelo | 26 | 26 | 26 | igual |
| dw.dim_produto | 5579 | 5579 | 5579 | igual |
| dw.fact_compra | 3150684 | 3150684 | 3150684 | igual |
| dw.fact_interesse_pesquisa | 21120 | 21120 | 21120 | igual |
| dw.fact_previsao | 56881 | 56881 | 56881 | igual |
| dw.fact_relatorio_vendas | 1280416 | 1280416 | 1280416 | igual |
| dw.fact_reposicao | 939678 | 939678 | 939678 | igual |
| dw.fact_tendencia_atributo | 13685 | 13685 | 13685 | igual |
| ml.avaliacao_deteccao | 40 | 40 | 40 | igual |
| ml.comparacao_atributo | 126 | 126 | 126 | igual |
| ml.painel_par_semana | 4521954 | 4521954 | 4521954 | igual |
| ml.sensibilidade_par_ativo | 9 | 9 | 9 | igual |
| ml.variaveis_produto_d14 | 5577 | 5577 | 5577 | igual |
| raw.compra_cliente | 3150685 | 3150685 | 3150685 | igual |
| raw.desconto_semanal | 1280416 | 1280416 | 1280416 | igual |
| raw.gtrends_interesse | 21120 | 21120 | 21120 | igual |
| raw.lancamento_produto_loja | 106850 | 106850 | 106850 | igual |
| raw.loja | 129 | 129 | 258 | igual |
| raw.produto | 5577 | 5577 | 11154 | igual |
| raw.produto_marco | 5577 | 5577 | 11154 | igual |
| raw.reposicao | 939679 | 939679 | 939679 | igual |
| raw.venda_semanal_relatorio | 1280416 | 1280416 | 1280416 | igual |
| stg.compra_cliente | 3150684 | 3150684 | 0 | igual |
| stg.interesse_pesquisa | 21120 | 21120 | 0 | igual |
| stg.loja | 129 | 129 | 0 | igual |
| stg.produto | 5577 | 5577 | 0 | igual |
| stg.relatorio_vendas | 1280416 | 1280416 | 0 | igual |
| stg.reposicao | 939678 | 939678 | 0 | igual |

## C. Linhas por tabela da origem vs `comparacao_origem.json`

| tabela | auditoria | repositório | resultado |
|---|---|---|---|
| origem.cliente | 665285 | 665285 | igual |
| origem.compra_cliente | 3184162 | 3184162 | igual |
| origem.desconto_semanal | 1282200 | 1282200 | igual |
| origem.importacao | 4 | 4 | igual |
| origem.lancamento_produto_loja | 106850 | 106850 | igual |
| origem.loja | 129 | 129 | igual |
| origem.produto | 5577 | 5577 | igual |
| origem.reposicao | 949766 | 949766 | igual |
| origem.venda_semanal_relatorio | 1282200 | 1282200 | igual |
