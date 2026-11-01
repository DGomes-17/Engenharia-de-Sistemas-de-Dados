# Lista completa dos testes de aceitação (material do repositório)

Exportada da folha "Testes" de `docs/acompanhamento_projeto.xlsx` (31/10/2026). Tem uma linha por função de teste: 194 funções. O pytest recolhe 208 testes, porque algumas funções são parametrizadas (Fase 0: 11 funções → 15 testes; Fase 4: 21 → 23; Fase 7: 20 → 32). As colunas de resultado reproduzem a folha. "Opcional (completo)" e "Não executado (destrutivo)" significam que o teste **não foi executado** no computador do grupo.

| Fase | Ficheiro | Teste | O que verifica | Ambiente de desenvolvimento | Computador do grupo |
|---|---|---|---|---|---|
|  | test_fase0_config.py | test_config_completa_constroi_urls | URLs SQLAlchemy das duas bases a partir da configuração | Passou | Passou |
|  | test_fase0_config.py | test_pasta_relativa_resolvida_a_partir_da_raiz | DADOS_ORIGEM_DIR relativo resolvido a partir da raiz do projeto | Passou | Passou |
|  | test_fase0_config.py | test_variavel_em_falta_da_mensagem_clara[ORIGEM_PASSWORD] | Erro claro quando falta a variável | Passou | Passou |
|  | test_fase0_config.py | test_variavel_em_falta_da_mensagem_clara[DW_PORT] | Erro claro quando falta a variável | Passou | Passou |
|  | test_fase0_config.py | test_variavel_em_falta_da_mensagem_clara[DADOS_ORIGEM_DIR] | Erro claro quando falta a variável | Passou | Passou |
|  | test_fase0_config.py | test_variavel_vazia_conta_como_em_falta | Valor só com espaços é tratado como em falta | Passou | Passou |
|  | test_fase0_config.py | test_porta_invalida[abc] | Porta não numérica rejeitada | Passou | Passou |
|  | test_fase0_config.py | test_porta_invalida[0] | Porta fora do intervalo rejeitada | Passou | Passou |
|  | test_fase0_config.py | test_porta_invalida[70000] | Porta fora do intervalo rejeitada | Passou | Passou |
|  | test_fase0_config.py | test_origem_e_dw_nao_podem_partilhar_porta | Origem e DW não podem ter o mesmo host e porta | Passou | Passou |
|  | test_fase0_config.py | test_palavra_passe_com_caracteres_especiais_e_escapada | Caracteres especiais na palavra-passe não estragam o URL | Passou | Passou |
|  | test_fase0_config.py | test_ficheiro_env_existe_e_e_valido | .env existe e é válido | Passou | Passou |
|  | test_fase0_config.py | test_pasta_de_dados_contem_os_cinco_csv | Os 5 CSV usados estão na pasta de dados | Passou | Passou |
|  | test_fase0_config.py | test_pasta_inexistente_da_erro_claro | Pasta de dados inexistente dá erro claro | Passou | Passou |
|  | test_fase0_config.py | test_estrutura_de_pastas_da_fase0 | Todas as pastas do plano existem | Passou | Passou |
|  | test_fase0_integridade.py | test_manifesto_existe_e_cobre_os_cinco_csv | Manifesto SHA-256 cobre os 5 CSV | Passou | Passou |
|  | test_fase0_integridade.py | test_csv_originais_coincidem_com_o_manifesto | CSV originais intactos (tamanho e SHA-256) | Passou | Passou |
|  | test_fase0_bases.py | test_ligacao_e_base_correta[origem] | Ligação, base visuelle_origem, PostgreSQL 16, UTC | Passou | Passou |
|  | test_fase0_bases.py | test_ligacao_e_base_correta[dw] | Ligação, base visuelle_dw, PostgreSQL 16, UTC | Passou | Passou |
|  | test_fase0_bases.py | test_tabelas_so_nos_esquemas_previstos[origem] | Só há tabelas no esquema origem (substitui 'origem sem tabelas', que passou na Fase 0) | Passou | Passou |
|  | test_fase0_bases.py | test_tabelas_so_nos_esquemas_previstos[dw] | DW só com tabelas nas camadas raw/stg/dw/ml/ctl (atualizado na Fase 2) | Passou | Passou |
|  | test_fase0_bases.py | test_origem_e_dw_sao_servidores_distintos | Origem e DW são servidores PostgreSQL distintos | Passou | Passou |
|  | test_fase0_docker.py | test_compose_e_valido_e_define_os_dois_servicos | docker compose config válido; 2 serviços postgres:16 com healthcheck | Passou | Passou |
|  | test_fase0_docker.py | test_servicos_estao_healthy | Contentores visuelle_origem e visuelle_dw healthy | Não executável (sem acesso ao Docker Hub) | Passou |
| 1 | test_fase1_origem.py | test_existem_as_oito_tabelas_de_negocio_e_o_registo | 8 tabelas + origem.importacao | Passou | Passou |
| 1 | test_fase1_origem.py | test_todas_as_tabelas_tem_chave_primaria | Todas as tabelas têm PK | Passou | Passou |
| 1 | test_fase1_origem.py | test_chaves_estrangeiras_previstas | As 9 FK existem e estão validadas | Passou | Passou |
| 1 | test_fase1_origem.py | test_indices_para_extracao_incremental | Índices por data de negócio e por produto/loja | Passou | Passou |
| 1 | test_fase1_origem.py | test_contagem_de_linhas[loja-129] | loja: 129 linhas | Passou | Passou |
| 1 | test_fase1_origem.py | test_contagem_de_linhas[produto-5577] | produto: 5 577 linhas | Passou | Passou |
| 1 | test_fase1_origem.py | test_contagem_de_linhas[cliente-665285] | cliente: 665 285 linhas | Passou | Passou |
| 1 | test_fase1_origem.py | test_contagem_de_linhas[compra_cliente-3184162] | compra_cliente: 3 184 162 linhas | Passou | Passou |
| 1 | test_fase1_origem.py | test_contagem_de_linhas[lancamento_produto_loja-106850] | lancamento_produto_loja: 106 850 linhas | Passou | Passou |
| 1 | test_fase1_origem.py | test_contagem_de_linhas[venda_semanal_relatorio-1282200] | venda_semanal_relatorio: 1 282 200 linhas | Passou | Passou |
| 1 | test_fase1_origem.py | test_contagem_de_linhas[desconto_semanal-1282200] | desconto_semanal: 1 282 200 linhas | Passou | Passou |
| 1 | test_fase1_origem.py | test_contagem_de_linhas[reposicao-949766] | reposicao: 949 766 linhas | Passou | Passou |
| 1 | test_fase1_origem.py | test_produtos_com_e_sem_atributos | 5 355 com atributos, 222 sem | Passou | Passou |
| 1 | test_fase1_origem.py | test_unidades_do_relatorio_por_semana_do_ciclo | Soma por semana = CSV; total 1 599 100 | Passou | Passou |
| 1 | test_fase1_origem.py | test_descontos_por_semana_do_ciclo | Soma exata por semana = CSV | Passou | Passou |
| 1 | test_fase1_origem.py | test_precos_e_total_reposto_reportado | Soma exata dos preços e do restock = CSV | Passou | Passou |
| 1 | test_fase1_origem.py | test_quantidades_de_reposicoes_e_taloes | 4 943 230 repostas; 3 232 399 compradas | Passou | Passou |
| 1 | test_fase1_origem.py | test_valores_de_um_par_conhecido_coincidem_com_o_csv | Par 5/36: 12 semanas iguais ao CSV | Passou | Passou |
| 1 | test_fase1_origem.py | test_semana_inicio_do_relatorio_e_lancamento_mais_7k | semana_inicio = lançamento + 7k | Passou | Passou |
| 1 | test_fase1_origem.py | test_semana_inicio_das_reposicoes_corresponde_a_semana_iso | Segunda-feira da semana ISO correta | Passou | Passou |
| 1 | test_fase1_origem.py | test_datas_dos_taloes | Talões de 2016-12-01 a 2021-06-24 | Passou | Passou |
| 1 | test_fase1_origem.py | test_identificadores_de_linha_seguem_a_ordem_do_csv | linha_id/reposicao_id = nº da linha do CSV | Passou | Passou |
| 1 | test_fase1_origem.py | test_unidades_negativas_preservadas | 3 386 negativos, semanas 4, 5, 9, 10 | Passou | Passou |
| 1 | test_fase1_origem.py | test_desconto_em_falta_preservado_como_nulo | 1 NULL (4613/102/semana 0) | Passou | Passou |
| 1 | test_fase1_origem.py | test_duplicado_exato_nos_taloes_preservado | 1 grupo duplicado | Passou | Passou |
| 1 | test_fase1_origem.py | test_chave_duplicada_nas_reposicoes_preservada | 3848/19/2019-W27 duplicado | Passou | Passou |
| 1 | test_fase1_origem.py | test_clientes_anomalos_e_cliente_zero_preservados | 3 clientes anómalos e cliente 0 | Passou | Passou |
| 1 | test_fase1_origem.py | test_datas_fora_do_periodo_de_analise_preservadas | 5 238 reposições ≥ 2021; talões pós-COVID | Passou | Passou |
| 1 | test_fase1_origem.py | test_cobertura_parcial_do_relatorio_preservada | 106 839 de 379 562 pares no relatório | Passou | Passou |
| 1 | test_fase1_origem.py | test_sem_registos_orfaos[compra->cliente] | Sem órfãos: compra->cliente | Passou | Passou |
| 1 | test_fase1_origem.py | test_sem_registos_orfaos[compra->produto] | Sem órfãos: compra->produto | Passou | Passou |
| 1 | test_fase1_origem.py | test_sem_registos_orfaos[compra->loja] | Sem órfãos: compra->loja | Passou | Passou |
| 1 | test_fase1_origem.py | test_sem_registos_orfaos[reposicao->produto] | Sem órfãos: reposicao->produto | Passou | Passou |
| 1 | test_fase1_origem.py | test_sem_registos_orfaos[venda->lancamento] | Sem órfãos: venda->lancamento | Passou | Passou |
| 1 | test_fase1_origem.py | test_sem_registos_orfaos[desconto->lancamento] | Sem órfãos: desconto->lancamento | Passou | Passou |
| 1 | test_fase1_origem.py | test_cada_par_do_relatorio_tem_12_semanas_de_vendas_e_de_descontos | 12 semanas por par | Passou | Passou |
| 1 | test_fase1_origem.py | test_registo_da_importacao_usa_os_hashes_do_manifesto | origem.importacao = manifesto SHA-256 | Passou | Passou |
| 1 | test_fase1_origem.py | test_csv_originais_continuam_intactos | CSV intactos após a importação | Passou | Passou |
| 1 | test_fase1_origem.py | test_reimportacao_sem_recriar_e_recusada_sem_alterar_dados | Reimportar sem --recriar é recusado | Passou | Passou |
| 1 | test_fase1_reimportacao.py | test_recriar_produz_exatamente_o_mesmo_resultado | --recriar dá resultado idêntico (lento) | Passou | Não executado (destrutivo) |
| 1 | test_fase1_reimportacao.py | test_falha_a_meio_deixa_a_base_como_estava | Falha simulada -> rollback completo (lento) | Passou | Não executado (destrutivo) |
| 2 | test_fase2_dw.py | test_os_cinco_esquemas_existem_e_estao_documentados | Esquemas raw, stg, dw, ml, ctl com descrição | Passou | Passou |
| 2 | test_fase2_dw.py | test_dw_separado_da_origem | DW noutra base, sem esquema origem, sem dblink/postgres_fdw | Passou | Passou |
| 2 | test_fase2_dw.py | test_origem_nao_foi_alterada | Contagens da origem inalteradas; só o esquema origem | Passou | Passou |
| 2 | test_fase2_dw.py | test_tabelas_de_controlo | 5 tabelas de controlo + quarentena_detecao e script_sql (Fase 3) (adaptado na Fase 4) | Passou | Passou |
| 2 | test_fase2_dw.py | test_tabelas_raw_e_stg_das_dimensoes | raw (3 + 5 da Fase 3) e stg (2 + 3), todas UNLOGGED (adaptado na Fase 4) | Passou | Passou |
| 2 | test_fase2_dw.py | test_as_cinco_dimensoes_e_so_os_factos_implementados | 5 dimensões + factos das Fases 3–5; ml = 4 tabelas da Fase 5 (adaptado nas Fases 3, 4 e 5) | Passou | Passou |
| 2 | test_fase2_dw.py | test_todas_as_tabelas_do_dw_tem_chave_primaria | PK em todas as tabelas | Passou | Passou |
| 2 | test_fase2_dw.py | test_chaves_estrangeiras | 3 FK de papéis em dim_produto; FK de controlo e raw | Passou | Passou |
| 2 | test_fase2_dw.py | test_indices_das_dimensoes | Índices das dimensões | Passou | Passou |
| 2 | test_fase2_dw.py | test_dim_data_continua_e_com_o_intervalo_previsto | 2 922 dias contínuos 2015–2022 | Passou | Passou |
| 2 | test_fase2_dw.py | test_dim_data_atributos_coerentes_com_o_calendario | Chave, semana/ano ISO, segunda-feira, trimestre | Passou | Passou |
| 2 | test_fase2_dw.py | test_feriados_e_saldos | 12 feriados/ano; Páscoa; datas de saldos | Passou | Passou |
| 2 | test_fase2_dw.py | test_periodo_extraordinario_so_no_confinamento | Só 09/03–17/05/2020 | Passou | Passou |
| 2 | test_fase2_dw.py | test_dim_atributo_valores_e_membros | 27/10/59 + membros -1/-2 | Passou | Passou |
| 2 | test_fase2_dw.py | test_todos_os_termos_do_google_trends_tem_correspondencia | 96 termos do GT = valores da dimensão | Passou | Passou |
| 2 | test_fase2_dw.py | test_termos_ambiguos_e_campos_gt_so_preenchidos_pela_fase4 | 8 ambíguos; campos GT só para atributos com semanas no facto; dimensoes não os altera (adaptado na Fase 4) | Passou | Passou |
| 2 | test_fase2_dw.py | test_dim_produto_contagens_e_membros | 5 577 produtos + membros | Passou | Passou |
| 2 | test_fase2_dw.py | test_atributos_ligados_ao_papel_certo | Papéis corretos; 5 355 com atributos; 222 com -1 | Passou | Passou |
| 2 | test_fase2_dw.py | test_atributos_iguais_aos_da_origem | Atributos iguais aos da origem | Passou | Passou |
| 2 | test_fase2_dw.py | test_estacao_decomposta | Estação = tipo + ano | Passou | Passou |
| 2 | test_fase2_dw.py | test_data_de_lancamento_a_data_de_referencia | 5 346 por reposição, 231 por 1.ª compra; < referência | Passou | Passou |
| 2 | test_fase2_dw.py | test_dim_produto_so_tem_colunas_permitidas | Sem preço nem agregados (anti-fuga) | Passou | Passou |
| 2 | test_fase2_dw.py | test_dim_loja_sem_atributos_derivados | Sem marcas dependentes da seleção (anti-fuga) | Passou | Passou |
| 2 | test_fase2_dw.py | test_marcos_so_usam_eventos_anteriores_a_data_de_referencia | Marcos à data 2018-01-01 sem eventos futuros | Passou | Passou |
| 2 | test_fase2_dw.py | test_lancamento_calculado_nunca_e_posterior_a_referencia | Lançamento ≤ referência em 2017, 2018, 2019 | Passou | Passou |
| 2 | test_fase2_dw.py | test_dim_loja_igual_a_origem | 129 lojas iguais à origem | Passou | Passou |
| 2 | test_fase2_dw.py | test_dim_modelo_distingue_produto_de_atributo | 5 produto + 7×3 atributo; GT coerente | Passou | Passou |
| 2 | test_fase2_dw.py | test_execucao_das_dimensoes_registada | Execução 'sucesso' com data de referência; 0 erros da etapa dimensoes (adaptado na Fase 3) | Passou | Passou |
| 2 | test_fase2_dw.py | test_quarentena_dos_produtos_sem_atributos | 222 deteções Q07 na última execução; 222 problemas únicos (adaptado na Fase 3) | Passou | Passou |
| 2 | test_fase2_dw.py | test_regras_de_qualidade_catalogadas | Regras Q01–Q10 | Passou | Passou |
| 2 | test_fase2_dw.py | test_dimensoes_nao_criam_watermarks | Só watermarks das 3 fontes internas; a etapa dimensoes não os altera (adaptado na Fase 3) (adaptado na Fase 4) (watermarks analise.* aceites na Fase 5) | Passou | Passou |
| 2 | test_fase2_dw.py | test_watermark_e_quarentena_seguem_a_transacao_e_nao_recuam | Rollback anula watermark/quarentena; sem recuo | Passou | Passou |
| 2 | test_fase2_dw.py | test_criar_dw_recusa_sem_recriar | criar_dw recusa sem --recriar | Passou | Passou |
| 2 | test_fase2_dw.py | test_recarregar_dimensoes_mantem_chaves_e_contagens | Recarga mantém chaves e contagens | Passou | Passou |
| 3 | test_fase3_factos.py | test_ficheiro_06_registado | 06_factos_internos.sql registado em ctl.script_sql | Passou | Passou |
| 3 | test_fase3_factos.py | test_tabelas_da_fase3 | raw/stg/factos/ctl da Fase 3; stg UNLOGGED | Passou | Passou |
| 3 | test_fase3_factos.py | test_chaves_e_indices_dos_factos | PK de grão, FK para data/produto/loja/execução, índices, índice único da quarentena (adaptado na Fase 4) | Passou | Passou |
| 3 | test_fase3_factos.py | test_medidas_com_nomes_distintos_e_nunca_somadas | unidades_fidelizadas vs unidades_reportadas; sem vistas que as somem | Passou | Passou |
| 3 | test_fase3_factos.py | test_factos_carregados_e_watermarks | Factos com dados; watermark = maior data carregada (adaptado na Fase 4) | Passou | Passou |
| 3 | test_fase3_factos.py | test_nenhuma_informacao_posterior_a_data_de_referencia | Nada futuro em factos, raw e watermark | Passou | Passou |
| 3 | test_fase3_factos.py | test_reconciliacao_com_a_origem | Linhas, unidades, descontos e preços iguais à origem disponível (− duplicado) | Passou | Passou |
| 3 | test_fase3_factos.py | test_indicadores_e_quarentena_na_data_de_referencia | Q01–Q06, Q08; Q04 = 9; duplicado fora do facto; clientes anómalos | Passou | Passou |
| 3 | test_fase3_factos.py | test_quarentena_com_identidade_estavel | 1 registo por (regra, fonte, chave); histórico Q07 = 222 × execuções | Passou | Passou |
| 3 | test_fase3_factos.py | test_raw_guarda_so_incrementos | raw sem repetições; dados estáticos sem versões iguais | Passou | Passou |
| 3 | test_fase3_factos.py | test_execucoes_registadas | Execuções inicial/incremental registadas; nenhuma em curso | Passou | Passou |
| 3 | test_fase3_factos.py | test_origem_continua_intacta | Contagens e somas da origem inalteradas | Passou | Passou |
| 3 | test_fase3_factos.py | test_reexecucao_a_mesma_data_e_idempotente | Repetir a carga não altera nem duplica nada (idempotência) | Passou | Passou |
| 3 | test_fase3_factos.py | test_equivalencia_incremental_vs_carga_unica_periodo_curto | Inicial + 10 incrementais = carga única até 2017-06-05 | Passou | Passou |
| 3 | test_fase3_factos.py | test_modos_recusados_nao_alteram_nada | Incremental sem inicial, 2.ª inicial e referência a recuar recusados | Passou | Passou |
| 3 | test_fase3_factos.py | test_falha_simulada_nao_deixa_factos_nem_watermark | Falha após o facto: rollback total; watermark não avança; lote repetido | Passou | Passou |
| 3 | test_fase3_factos.py | test_atualizar_dw_da_fase2_consolida_quarentena | --atualizar aplica 06–09; quarentena consolidada (adaptado nas Fases 4 e 5) | Passou | Passou |
| 3 | test_fase3_factos.py | test_carga_completa_reconcilia_com_a_origem | Histórico completo: 3 232 399 − 1; 4 943 230; 1 599 100 (completo) | Passou | Opcional (completo) |
| 3 | test_fase3_factos.py | test_carga_completa_quarentena_e_indicadores | Q01 = 3 386; Q05 = 55 909 linhas; Q06 por semana (completo) | Passou | Opcional (completo) |
| 3 | test_fase3_factos.py | test_nenhum_passo_incremental_carrega_informacao_futura | 19 cargas sucessivas sem informação futura (completo) | Passou | Opcional (completo) |
| 3 | test_fase3_factos.py | test_equivalencia_incremental_vs_carga_unica | Inicial + 18 incrementais = carga única até 2022-03-07 (completo) | Passou | Opcional (completo) |
| 4 | test_fase4_google_trends.py | test_largo_para_longo_preserva_valores | 96 colunas → termo × semana sem alterar valores | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_largo_para_longo_recusa_estrutura_invalida[3 casos] | Recusa datas que não são segunda-feira, semanas repetidas, falta da coluna date | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_janela_so_semanas_terminadas_e_posteriores_ao_watermark | Semana só disponível quando termina (semana+7 ≤ ref); depois do watermark | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_valores_invalidos_ficam_nulos_e_zero_mantem_se | −1/vazio/fora [0,100] → NULL + Q09; 0 mantém-se | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_qualidade_das_series | em_falta / esparsa (> 50% zeros) / valida | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_estrutura_da_fase4 | 07 registado; tabelas; PK, FK, índices; stg UNLOGGED | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_contagens_e_grao | 21 120 = 220 × 96; 27/10/59 atributos; semanas contínuas às segundas | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_cada_termo_corresponde_a_um_atributo | Cada termo do CSV liga a um atributo (220 semanas cada) | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_reconciliacao_valor_a_valor_com_o_csv | Facto = CSV valor a valor; soma exata | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_nulos_distintos_de_zeros | 660 nulos (3 termos × 220); 1 243 zeros iguais ao CSV | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_raw_preserva_os_valores_originais | raw = CSV (−1 preservado), sem repetições | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_qualidade_das_series_em_dim_atributo | 3 em falta, 6 esparsas, 87 válidas | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_quarentena_sem_duplicacoes | Q09 = 3, Q10 = 6, Q08 = 0; sem problemas repetidos | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_nenhuma_informacao_posterior_a_data_de_referencia | Facto, raw e watermark ≤ referência | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_csv_original_intacto_e_copia_de_landing | CSV = manifesto; uma cópia de landing com o mesmo SHA-256 | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_reexecucao_a_mesma_data_e_idempotente | Repetir não altera nada nem cria cópia nova; 2.ª inicial recusada | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_disponibilidade_semana_a_semana | Domingo → nada; segunda → 96; meio da semana → nada novo | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_equivalencia_incremental_vs_carga_unica | Inicial + 13 incrementais = carga única a 2020-02-24 | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_modos_recusados_nao_alteram_nada | Sem dimensões, sem inicial, 2.ª inicial, referência a recuar | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_falha_simulada_nao_deixa_facto_nem_watermark | Rollback total; watermark não avança; lote repetido | Passou | Passou |
| 4 | test_fase4_google_trends.py | test_ficheiro_diferente_do_manifesto_e_recusado | Cópia alterada recusada; nada carregado; original intacto | Passou | Passou |
| 5 | test_fase5_analise.py | test_intensidade_e_crescimento_homologo | Intensidade = unidades/pares; crescimento homólogo em log | Passou | Passou |
| 5 | test_fase5_analise.py | test_sem_cobertura_nao_ha_intensidade | < 30 pares ativos: sem indicadores | Passou | Passou |
| 5 | test_fase5_analise.py | test_zscore_robusto_sinaliza_queda_e_exige_historico | Queda forte → queda_anomala; sem histórico → NULL | Passou | Passou |
| 5 | test_fase5_analise.py | test_indicadores_nao_usam_informacao_posterior_sintetico | Alterar dados a partir de t não muda linhas anteriores | Passou | Passou |
| 5 | test_fase5_analise.py | test_variaveis_d14_janelas_e_disponibilidade | Janelas D1–7/D8–14, reposições e GT terminados, alvo | Passou | Passou |
| 5 | test_fase5_analise.py | test_alvo_nunca_passa_do_fim_do_periodo_de_analise | Alvo NULL se passa de 2020-02-23 | Passou | Passou |
| 5 | test_fase5_analise.py | test_indicadores_reais_nao_mudam_com_dados_posteriores | Anti-fuga com dados reais (indicadores) | Passou | Passou |
| 5 | test_fase5_analise.py | test_variaveis_reais_nao_usam_dados_da_origem_em_diante | Anti-fuga com dados reais (variáveis D+14) | Passou | Passou |
| 5 | test_fase5_analise.py | test_origem_movel_nao_usa_alvos_futuros | Mudar alvos futuros não muda previsões nem alertas | Passou | Passou |
| 5 | test_fase5_analise.py | test_estrutura_da_fase5 | 08/09 aplicados; PK/FK; sem colunas proibidas (C1) | Passou | Passou |
| 5 | test_fase5_analise.py | test_painel_par_semana | 4,5 M linhas; semanas consecutivas; zeros; unidades = talões | Passou | Passou |
| 5 | test_fase5_analise.py | test_fact_tendencia_atributo | 96 atributos; intensidade correta; numerador = painel; GT só descritivo | Passou | Passou |
| 5 | test_fase5_analise.py | test_fact_previsao_nivel_produto | 5 modelos × 1 887 produtos; datas; valor real | Passou | Passou |
| 5 | test_fase5_analise.py | test_revalidacao_dos_resultados_exploratorios | M2 melhor que M0 nas 3 métricas; GT não melhora; ordem de grandeza do exploratório | Passou | Passou |
| 5 | test_fase5_analise.py | test_sensibilidade_lancamento_e_par_ativo | +0 vs +7; 9 definições de par ativo; robustez | Passou | Passou |
| 5 | test_fase5_analise.py | test_analise_recusa_referencias_invalidas | Referência a recuar ou fontes não carregadas: recusado sem alterar nada | Passou | Passou |
| 5 | test_fase5_analise.py | test_reexecucao_e_idempotente | Repetir tendências e deteção: 0 alterações | Passou | Passou |
| 5 | test_fase5_analise.py | test_anomalia_sinaliza_marco_de_2020 | Março 2020 = queda anómala (base temporária; completo) | Passou | Opcional (completo) |
| 6 | test_fase6_previsao.py | test_sazonal_ingenuo_reproduz_a_analise_exploratoria | B0 calculado do DW = MAE exploratório (categoria e cor exatos; tecido < 0,001) | Passou | Passou |
| 6 | test_fase6_previsao.py | test_selecao_de_termos_so_usa_semanas_anteriores_ao_teste | Apagar o período de teste não muda os termos (22/10/23) | Passou | Passou |
| 6 | test_fase6_previsao.py | test_sinais_sao_os_da_semana_anterior_a_origem | Sinais da semana t − 7; B0 = y[t+h−52] | Passou | Passou |
| 6 | test_fase6_previsao.py | test_previsoes_nao_usam_informacao_posterior | Anti-fuga com dados reais: alterar semanas ≥ t não muda previsões com origem ≤ t | Passou | Passou |
| 6 | test_fase6_previsao.py | test_regressoes_so_treinam_com_alvos_terminados_no_corte | Mudar alvos não terminados no corte não muda as previsões do mês | Passou | Passou |
| 6 | test_fase6_previsao.py | test_ets_so_usa_semanas_terminadas | ETS ajustado só com semanas anteriores à origem | Passou | Passou |
| 6 | test_fase6_previsao.py | test_estrutura_da_fase6 | Script 10, vista, PK de ml.comparacao_atributo; nenhum facto novo | Passou | Passou |
| 6 | test_fase6_previsao.py | test_fact_previsao_nivel_atributo | 47 446 linhas; produto −2; datas; valor real = log(intensidade+0,05); GT só se disponível; nível produto intacto | Passou | Passou |
| 6 | test_fase6_previsao.py | test_vista_de_avaliacao_igual_as_metricas_python | Vista = Python (10⁻⁹); nível produto = ml.avaliacao_deteccao | Passou | Passou |
| 6 | test_fase6_previsao.py | test_comparacao_emparelhada | Ganho = 1 − MAE/MAE B0 nas mesmas linhas; IC coerentes | Passou | Passou |
| 6 | test_fase6_previsao.py | test_previsao_recusa_referencias_invalidas | Referência a recuar ou fontes não carregadas: nada muda | Passou | Passou |
| 6 | test_fase6_previsao.py | test_reexecucao_da_previsao_e_idempotente | Repetir a previsão: 0 linhas alteradas | Passou | Passou |
| 7 | test_fase7_metabase.py | test_todas_as_consultas_estao_num_dashboard_e_vice_versa | 40 consultas, 6 dashboards RSD1–RSD6 | Passou | Passou |
| 7 | test_fase7_metabase.py | test_filtros_ligados_as_variaveis_e_com_valor_por_omissao | Filtros ↔ variáveis; horizonte 1/4/8 | Passou | Passou |
| 7 | test_fase7_metabase.py | test_grelha_sem_sobreposicoes | Disposição na grelha de 24 colunas | Passou | Passou |
| 7 | test_fase7_metabase.py | test_consultas_so_leem_objetos_permitidos_e_fora_do_ambito | Sem preços/lojas/imagens; só os 14 objetos | Passou | Passou |
| 7 | test_fase7_metabase.py | test_taloes_e_relatorio_nunca_na_mesma_consulta | Fontes nunca juntas | Passou | Passou |
| 7 | test_fase7_metabase.py | test_niveis_de_previsao_nunca_misturados | Produto vs atributo sempre filtrado | Passou | Passou |
| 7 | test_fase7_metabase.py | test_textos_explicam_fontes_validade_e_google_trends | Avisos obrigatórios nos textos | Passou | Passou |
| 7 | test_fase7_metabase.py | test_papel_so_de_leitura | Atributos e privilégios do metabase_leitura | Passou | Passou |
| 7 | test_fase7_metabase.py | test_utilizador_do_metabase_nao_le_tecnico_nem_escreve (13 casos) | 13 tentativas de leitura técnica/escrita recusadas | Passou | Passou |
| 7 | test_fase7_metabase.py | test_todas_as_consultas_devolvem_dados_com_os_filtros | 40 consultas × combinações de filtros | Passou | Passou |
| 7 | test_fase7_metabase.py | test_filtros_opcionais_restringem | Atributo, datas e categoria filtram | Passou | Passou |
| 7 | test_fase7_metabase.py | test_tendencias_iguais_ao_dw | 77 subidas, 115 quedas, ranking | Passou | Passou |
| 7 | test_fase7_metabase.py | test_detecao_igual_ao_dw | 1 887 produtos, alertas, métricas | Passou | Passou |
| 7 | test_fase7_metabase.py | test_previsoes_por_atributo_iguais_ao_dw | Observado = intensidade do DW | Passou | Passou |
| 7 | test_fase7_metabase.py | test_avaliacao_igual_a_comparacao_da_fase6 | Tabela = ml.comparacao_atributo | Passou | Passou |
| 7 | test_fase7_metabase.py | test_taloes_e_relatorio_separados_e_iguais_aos_factos | Vistas = factos, por tipo e atributo | Passou | Passou |
| 7 | test_fase7_metabase.py | test_qualidade_igual_ao_controlo | Quarentena, cargas, watermarks = ctl | Passou | Passou |
| 7 | test_fase7_metabase.py | test_metabase_ligado_ao_dw_so_de_leitura | Ligação metabase_leitura, esquema dw; DELETE falha | Não executável (sem acesso ao Docker Hub) | Passou |
| 7 | test_fase7_metabase.py | test_seis_dashboards_criados_e_todos_os_cartoes_com_dados | 6 dashboards, 43 cartões executados com dados | Não executável (sem acesso ao Docker Hub) | Passou |
| 7 | test_fase7_metabase.py | test_precisao_dos_alertas_distinta_da_precisao_de_ordenacao | Alertas 37,5% ≠ ordenação 53%; 17,7% sinalizados; cobertura 65,8% (auditoria M1) | Passou | Passou |
| 3 | test_fase3_factos.py | test_retoma_da_carga_inicial_interrompida | I75: falha na 2.ª fonte na carga inicial; incremental recusado; repetir inicial completa a etapa sem reprocessar a fonte concluída; igual a carga inicial sem falhas; 2.ª inicial recusada | Passou | Passou |
| 3 | test_fase3_factos.py | test_retoma_recusa_estados_inconsistentes | I75: retoma com outra data, dados sem watermark, factos sem watermark e modo desconhecido recusados sem alterar nada | Passou | Passou |
| 3 | test_fase3_factos.py | test_retoma_de_carga_incremental_interrompida | Falha na 2.ª fonte numa carga incremental; repetir incremental = carga única | Passou | Passou |
