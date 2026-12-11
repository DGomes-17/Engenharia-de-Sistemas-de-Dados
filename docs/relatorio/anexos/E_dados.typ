// Gerado por docs/relatorio/anexos/gerar_anexo_e.py: não editar à mão (ADR-0022).
// Recolha do pytest (--collect-only -m ""), sem executar os testes. O mesmo CSV está em
// anexos/repositorio/E_lista_testes.csv; aqui fica num bloco de texto para chegar ao compilador.
#let recolha = (data: "2026-12-11", commit: "4fddc27", testes: 445, funcoes: 353)
// Marcadores registados no pytest.ini (nome, descrição).
#let marcadores = (
  ("integracao", "precisa das bases PostgreSQL a correr (docker compose up)"),
  ("docker", "precisa do Docker e dos contentores do projeto"),
  ("dados", "precisa do .env local e dos ficheiros de dados reais (CSV do Visuelle 2.0, fora do Git)"),
  ("lento", "DESTRUTIVO para a origem (Fase 1: apaga e recria visuelle_origem) ou demorado (Fase 10); só com -m lento"),
  ("completo", "carrega o histórico completo em bases temporárias (equivalência e reconciliação total; vários minutos)"),
  ("metabase", "precisa do serviço Metabase a correr e provisionado (salta se não estiver acessível)"),
  ("mongo", "precisa do serviço MongoDB das reviews a correr (salta se não estiver acessível)"),
  ("unitario", "função pura, sem bases de dados nem serviços (dados sintéticos)"),
)
#let lista-testes = ```csv
fase,ficheiro,funcao,teste,marcadores,selecao,descricao
0,tests/test_fase0_bases.py,test_ligacao_e_base_correta,test_ligacao_e_base_correta[origem],integracao,rápida,ligacao e base correta
0,tests/test_fase0_bases.py,test_ligacao_e_base_correta,test_ligacao_e_base_correta[dw],integracao,rápida,ligacao e base correta
0,tests/test_fase0_bases.py,test_tabelas_so_nos_esquemas_previstos,test_tabelas_so_nos_esquemas_previstos[origem],integracao,rápida,Nenhuma tabela fora dos esquemas previstos (ex.: tabelas soltas em public).
0,tests/test_fase0_bases.py,test_tabelas_so_nos_esquemas_previstos,test_tabelas_so_nos_esquemas_previstos[dw],integracao,rápida,Nenhuma tabela fora dos esquemas previstos (ex.: tabelas soltas em public).
0,tests/test_fase0_bases.py,test_origem_e_dw_sao_servidores_distintos,test_origem_e_dw_sao_servidores_distintos,integracao,rápida,origem e dw sao servidores distintos
0,tests/test_fase0_config.py,test_config_completa_constroi_urls,test_config_completa_constroi_urls,unitario,rápida,config completa constroi urls
0,tests/test_fase0_config.py,test_pasta_relativa_resolvida_a_partir_da_raiz,test_pasta_relativa_resolvida_a_partir_da_raiz,unitario,rápida,pasta relativa resolvida a partir da raiz
0,tests/test_fase0_config.py,test_variavel_em_falta_da_mensagem_clara,test_variavel_em_falta_da_mensagem_clara[ORIGEM_PASSWORD],unitario,rápida,variavel em falta da mensagem clara
0,tests/test_fase0_config.py,test_variavel_em_falta_da_mensagem_clara,test_variavel_em_falta_da_mensagem_clara[DW_PORT],unitario,rápida,variavel em falta da mensagem clara
0,tests/test_fase0_config.py,test_variavel_em_falta_da_mensagem_clara,test_variavel_em_falta_da_mensagem_clara[DADOS_ORIGEM_DIR],unitario,rápida,variavel em falta da mensagem clara
0,tests/test_fase0_config.py,test_variavel_vazia_conta_como_em_falta,test_variavel_vazia_conta_como_em_falta,unitario,rápida,variavel vazia conta como em falta
0,tests/test_fase0_config.py,test_porta_invalida,test_porta_invalida[abc],unitario,rápida,porta invalida
0,tests/test_fase0_config.py,test_porta_invalida,test_porta_invalida[0],unitario,rápida,porta invalida
0,tests/test_fase0_config.py,test_porta_invalida,test_porta_invalida[70000],unitario,rápida,porta invalida
0,tests/test_fase0_config.py,test_origem_e_dw_nao_podem_partilhar_porta,test_origem_e_dw_nao_podem_partilhar_porta,unitario,rápida,origem e dw nao podem partilhar porta
0,tests/test_fase0_config.py,test_palavra_passe_com_caracteres_especiais_e_escapada,test_palavra_passe_com_caracteres_especiais_e_escapada,unitario,rápida,palavra passe com caracteres especiais e escapada
0,tests/test_fase0_config.py,test_ficheiro_env_existe_e_e_valido,test_ficheiro_env_existe_e_e_valido,dados,rápida,ficheiro env existe e e valido
0,tests/test_fase0_config.py,test_pasta_de_dados_contem_os_cinco_csv,test_pasta_de_dados_contem_os_cinco_csv,dados,rápida,pasta de dados contem os cinco csv
0,tests/test_fase0_config.py,test_pasta_inexistente_da_erro_claro,test_pasta_inexistente_da_erro_claro,unitario,rápida,pasta inexistente da erro claro
0,tests/test_fase0_config.py,test_estrutura_de_pastas_da_fase0,test_estrutura_de_pastas_da_fase0,unitario,rápida,estrutura de pastas da fase0
0,tests/test_fase0_docker.py,test_compose_e_valido_e_define_os_dois_servicos,test_compose_e_valido_e_define_os_dois_servicos,docker,rápida,compose e valido e define os dois servicos
0,tests/test_fase0_docker.py,test_servicos_estao_healthy,test_servicos_estao_healthy,docker,rápida,servicos estao healthy
0,tests/test_fase0_integridade.py,test_manifesto_existe_e_cobre_os_cinco_csv,test_manifesto_existe_e_cobre_os_cinco_csv,unitario,rápida,manifesto existe e cobre os cinco csv
0,tests/test_fase0_integridade.py,test_csv_originais_coincidem_com_o_manifesto,test_csv_originais_coincidem_com_o_manifesto,dados,rápida,csv originais coincidem com o manifesto
10,tests/test_fase10_microlotes.py,test_calendario_avanca_uma_semana_por_lote,test_calendario_avanca_uma_semana_por_lote,unitario,rápida,calendario avanca uma semana por lote
10,tests/test_fase10_microlotes.py,test_calendario_recusa_zero_semanas_e_o_fim_do_periodo,test_calendario_recusa_zero_semanas_e_o_fim_do_periodo[atual0-0],unitario,rápida,calendario recusa zero semanas e o fim do periodo
10,tests/test_fase10_microlotes.py,test_calendario_recusa_zero_semanas_e_o_fim_do_periodo,test_calendario_recusa_zero_semanas_e_o_fim_do_periodo[atual1-2],unitario,rápida,calendario recusa zero semanas e o fim do periodo
10,tests/test_fase10_microlotes.py,test_referencias_aceites,test_referencias_aceites[ref0-True],unitario,rápida,referencias aceites
10,tests/test_fase10_microlotes.py,test_referencias_aceites,test_referencias_aceites[ref1-True],unitario,rápida,referencias aceites
10,tests/test_fase10_microlotes.py,test_referencias_aceites,test_referencias_aceites[ref2-True],unitario,rápida,referencias aceites
10,tests/test_fase10_microlotes.py,test_referencias_aceites,test_referencias_aceites[ref3-False],unitario,rápida,referencias aceites
10,tests/test_fase10_microlotes.py,test_referencias_aceites,test_referencias_aceites[ref4-False],unitario,rápida,referencias aceites
10,tests/test_fase10_microlotes.py,test_referencias_aceites,test_referencias_aceites[ref5-False],unitario,rápida,referencias aceites
10,tests/test_fase10_microlotes.py,test_etapas_de_analise_na_ordem_da_analise,test_etapas_de_analise_na_ordem_da_analise,unitario,rápida,etapas de analise na ordem da analise
10,tests/test_fase10_microlotes.py,test_so_corre_numa_base_de_demonstracao,test_so_corre_numa_base_de_demonstracao,unitario,rápida,so corre numa base de demonstracao
10,tests/test_fase10_microlotes.py,test_dashboard_da_demonstracao_reutiliza_consultas_e_fica_fora_dos_seis,test_dashboard_da_demonstracao_reutiliza_consultas_e_fica_fora_dos_seis,unitario,rápida,dashboard da demonstracao reutiliza consultas e fica fora dos seis
10,tests/test_fase10_microlotes.py,test_watermarks_avancam_uma_semana_por_lote_sem_passar_a_referencia,test_watermarks_avancam_uma_semana_por_lote_sem_passar_a_referencia,integracao lento,lento,watermarks avancam uma semana por lote sem passar a referencia
10,tests/test_fase10_microlotes.py,test_cada_passo_de_cada_lote_com_sucesso,test_cada_passo_de_cada_lote_com_sucesso,integracao lento,lento,cada passo de cada lote com sucesso
10,tests/test_fase10_microlotes.py,test_repetir_o_ultimo_lote_nao_muda_os_factos,test_repetir_o_ultimo_lote_nao_muda_os_factos,integracao lento,lento,repetir o ultimo lote nao muda os factos
10,tests/test_fase10_microlotes.py,test_dw_principal_fica_igual,test_dw_principal_fica_igual,integracao lento,lento,dw principal fica igual
1,tests/test_fase1_origem.py,test_existem_as_oito_tabelas_de_negocio_e_o_registo,test_existem_as_oito_tabelas_de_negocio_e_o_registo,integracao,rápida,existem as oito tabelas de negocio e o registo
1,tests/test_fase1_origem.py,test_todas_as_tabelas_tem_chave_primaria,test_todas_as_tabelas_tem_chave_primaria,integracao,rápida,todas as tabelas tem chave primaria
1,tests/test_fase1_origem.py,test_chaves_estrangeiras_previstas,test_chaves_estrangeiras_previstas,integracao,rápida,chaves estrangeiras previstas
1,tests/test_fase1_origem.py,test_indices_para_extracao_incremental,test_indices_para_extracao_incremental,integracao,rápida,indices para extracao incremental
1,tests/test_fase1_origem.py,test_contagem_de_linhas,test_contagem_de_linhas[loja-129],integracao,rápida,contagem de linhas
1,tests/test_fase1_origem.py,test_contagem_de_linhas,test_contagem_de_linhas[produto-5577],integracao,rápida,contagem de linhas
1,tests/test_fase1_origem.py,test_contagem_de_linhas,test_contagem_de_linhas[cliente-665285],integracao,rápida,contagem de linhas
1,tests/test_fase1_origem.py,test_contagem_de_linhas,test_contagem_de_linhas[compra_cliente-3184162],integracao,rápida,contagem de linhas
1,tests/test_fase1_origem.py,test_contagem_de_linhas,test_contagem_de_linhas[lancamento_produto_loja-106850],integracao,rápida,contagem de linhas
1,tests/test_fase1_origem.py,test_contagem_de_linhas,test_contagem_de_linhas[venda_semanal_relatorio-1282200],integracao,rápida,contagem de linhas
1,tests/test_fase1_origem.py,test_contagem_de_linhas,test_contagem_de_linhas[desconto_semanal-1282200],integracao,rápida,contagem de linhas
1,tests/test_fase1_origem.py,test_contagem_de_linhas,test_contagem_de_linhas[reposicao-949766],integracao,rápida,contagem de linhas
1,tests/test_fase1_origem.py,test_produtos_com_e_sem_atributos,test_produtos_com_e_sem_atributos,integracao,rápida,produtos com e sem atributos
1,tests/test_fase1_origem.py,test_unidades_do_relatorio_por_semana_do_ciclo,test_unidades_do_relatorio_por_semana_do_ciclo,integracao,rápida,unidades do relatorio por semana do ciclo
1,tests/test_fase1_origem.py,test_descontos_por_semana_do_ciclo,test_descontos_por_semana_do_ciclo,integracao,rápida,descontos por semana do ciclo
1,tests/test_fase1_origem.py,test_precos_e_total_reposto_reportado,test_precos_e_total_reposto_reportado,integracao,rápida,precos e total reposto reportado
1,tests/test_fase1_origem.py,test_quantidades_de_reposicoes_e_taloes,test_quantidades_de_reposicoes_e_taloes,integracao,rápida,quantidades de reposicoes e taloes
1,tests/test_fase1_origem.py,test_valores_de_um_par_conhecido_coincidem_com_o_csv,test_valores_de_um_par_conhecido_coincidem_com_o_csv,integracao,rápida,"Par (produto 5, loja 36): as 12 semanas na base são as 12 colunas do CSV, pela mesma ordem."
1,tests/test_fase1_origem.py,test_semana_inicio_do_relatorio_e_lancamento_mais_7k,test_semana_inicio_do_relatorio_e_lancamento_mais_7k,integracao,rápida,semana inicio do relatorio e lancamento mais 7k
1,tests/test_fase1_origem.py,test_semana_inicio_das_reposicoes_corresponde_a_semana_iso,test_semana_inicio_das_reposicoes_corresponde_a_semana_iso,integracao,rápida,semana inicio das reposicoes corresponde a semana iso
1,tests/test_fase1_origem.py,test_datas_dos_taloes,test_datas_dos_taloes,integracao,rápida,datas dos taloes
1,tests/test_fase1_origem.py,test_identificadores_de_linha_seguem_a_ordem_do_csv,test_identificadores_de_linha_seguem_a_ordem_do_csv,integracao,rápida,identificadores de linha seguem a ordem do csv
1,tests/test_fase1_origem.py,test_unidades_negativas_preservadas,test_unidades_negativas_preservadas,integracao,rápida,unidades negativas preservadas
1,tests/test_fase1_origem.py,test_desconto_em_falta_preservado_como_nulo,test_desconto_em_falta_preservado_como_nulo,integracao,rápida,desconto em falta preservado como nulo
1,tests/test_fase1_origem.py,test_duplicado_exato_nos_taloes_preservado,test_duplicado_exato_nos_taloes_preservado,integracao,rápida,duplicado exato nos taloes preservado
1,tests/test_fase1_origem.py,test_chave_duplicada_nas_reposicoes_preservada,test_chave_duplicada_nas_reposicoes_preservada,integracao,rápida,chave duplicada nas reposicoes preservada
1,tests/test_fase1_origem.py,test_clientes_anomalos_e_cliente_zero_preservados,test_clientes_anomalos_e_cliente_zero_preservados,integracao,rápida,clientes anomalos e cliente zero preservados
1,tests/test_fase1_origem.py,test_datas_fora_do_periodo_de_analise_preservadas,test_datas_fora_do_periodo_de_analise_preservadas,integracao,rápida,datas fora do periodo de analise preservadas
1,tests/test_fase1_origem.py,test_cobertura_parcial_do_relatorio_preservada,test_cobertura_parcial_do_relatorio_preservada,integracao,rápida,sales.csv é um subconjunto: a maioria dos pares abastecidos não está no relatório.
1,tests/test_fase1_origem.py,test_sem_registos_orfaos,test_sem_registos_orfaos[compra->cliente],integracao,rápida,sem registos orfaos
1,tests/test_fase1_origem.py,test_sem_registos_orfaos,test_sem_registos_orfaos[compra->produto],integracao,rápida,sem registos orfaos
1,tests/test_fase1_origem.py,test_sem_registos_orfaos,test_sem_registos_orfaos[compra->loja],integracao,rápida,sem registos orfaos
1,tests/test_fase1_origem.py,test_sem_registos_orfaos,test_sem_registos_orfaos[reposicao->produto],integracao,rápida,sem registos orfaos
1,tests/test_fase1_origem.py,test_sem_registos_orfaos,test_sem_registos_orfaos[venda->lancamento],integracao,rápida,sem registos orfaos
1,tests/test_fase1_origem.py,test_sem_registos_orfaos,test_sem_registos_orfaos[desconto->lancamento],integracao,rápida,sem registos orfaos
1,tests/test_fase1_origem.py,test_cada_par_do_relatorio_tem_12_semanas_de_vendas_e_de_descontos,test_cada_par_do_relatorio_tem_12_semanas_de_vendas_e_de_descontos,integracao,rápida,cada par do relatorio tem 12 semanas de vendas e de descontos
1,tests/test_fase1_origem.py,test_registo_da_importacao_usa_os_hashes_do_manifesto,test_registo_da_importacao_usa_os_hashes_do_manifesto,integracao,rápida,registo da importacao usa os hashes do manifesto
1,tests/test_fase1_origem.py,test_csv_originais_continuam_intactos,test_csv_originais_continuam_intactos,integracao,rápida,csv originais continuam intactos
1,tests/test_fase1_origem.py,test_reimportacao_sem_recriar_e_recusada_sem_alterar_dados,test_reimportacao_sem_recriar_e_recusada_sem_alterar_dados,integracao,rápida,reimportacao sem recriar e recusada sem alterar dados
1,tests/test_fase1_reimportacao.py,test_recriar_produz_exatamente_o_mesmo_resultado,test_recriar_produz_exatamente_o_mesmo_resultado,integracao lento,lento,recriar produz exatamente o mesmo resultado
1,tests/test_fase1_reimportacao.py,test_falha_a_meio_deixa_a_base_como_estava,test_falha_a_meio_deixa_a_base_como_estava,integracao lento,lento,falha a meio deixa a base como estava
2,tests/test_fase2_dw.py,test_os_cinco_esquemas_existem_e_estao_documentados,test_os_cinco_esquemas_existem_e_estao_documentados,integracao,rápida,os cinco esquemas existem e estao documentados
2,tests/test_fase2_dw.py,test_dw_separado_da_origem,test_dw_separado_da_origem,integracao,rápida,dw separado da origem
2,tests/test_fase2_dw.py,test_origem_nao_foi_alterada,test_origem_nao_foi_alterada,integracao,rápida,origem nao foi alterada
2,tests/test_fase2_dw.py,test_tabelas_de_controlo,test_tabelas_de_controlo,integracao,rápida,tabelas de controlo
2,tests/test_fase2_dw.py,test_tabelas_raw_e_stg_das_dimensoes,test_tabelas_raw_e_stg_das_dimensoes,integracao,rápida,tabelas raw e stg das dimensoes
2,tests/test_fase2_dw.py,test_as_cinco_dimensoes_e_so_os_factos_implementados,test_as_cinco_dimensoes_e_so_os_factos_implementados,integracao,rápida,Fase 2: 5 dimensões. Fase 3: + 3 factos internos. Fase 4: + fact_interesse_pesquisa. Fase 5: + 2 factos analíticos e as tabelas ml (o plano prevê 6 factos no total). Fase 9: + fact_opiniao_atributo (ADR-0019). D-12: + a vista vw_loja_semana. Mais nenhum.
2,tests/test_fase2_dw.py,test_todas_as_tabelas_do_dw_tem_chave_primaria,test_todas_as_tabelas_do_dw_tem_chave_primaria,integracao,rápida,todas as tabelas do dw tem chave primaria
2,tests/test_fase2_dw.py,test_chaves_estrangeiras,test_chaves_estrangeiras,integracao,rápida,chaves estrangeiras
2,tests/test_fase2_dw.py,test_indices_das_dimensoes,test_indices_das_dimensoes,integracao,rápida,indices das dimensoes
2,tests/test_fase2_dw.py,test_dim_data_continua_e_com_o_intervalo_previsto,test_dim_data_continua_e_com_o_intervalo_previsto,integracao,rápida,dim data continua e com o intervalo previsto
2,tests/test_fase2_dw.py,test_dim_data_atributos_coerentes_com_o_calendario,test_dim_data_atributos_coerentes_com_o_calendario,integracao,rápida,dim data atributos coerentes com o calendario
2,tests/test_fase2_dw.py,test_feriados_e_saldos,test_feriados_e_saldos,integracao,rápida,feriados e saldos
2,tests/test_fase2_dw.py,test_periodo_extraordinario_so_no_confinamento,test_periodo_extraordinario_so_no_confinamento,integracao,rápida,periodo extraordinario so no confinamento
2,tests/test_fase2_dw.py,test_dim_atributo_valores_e_membros,test_dim_atributo_valores_e_membros,integracao,rápida,dim atributo valores e membros
2,tests/test_fase2_dw.py,test_todos_os_termos_do_google_trends_tem_correspondencia,test_todos_os_termos_do_google_trends_tem_correspondencia,integracao,rápida,Só lê o cabeçalho do CSV do Google Trends (os valores entram na Fase 4).
2,tests/test_fase2_dw.py,test_termos_ambiguos_e_campos_gt_so_preenchidos_pela_fase4,test_termos_ambiguos_e_campos_gt_so_preenchidos_pela_fase4,integracao,rápida,"Fase 2: os campos do Google Trends ficam vazios. Desde a Fase 4: só os preenche a etapa google_trends, e só para atributos com semanas carregadas em fact_interesse_pesquisa (a etapa dimensoes não lhes toca)."
2,tests/test_fase2_dw.py,test_dim_produto_contagens_e_membros,test_dim_produto_contagens_e_membros,integracao,rápida,dim produto contagens e membros
2,tests/test_fase2_dw.py,test_atributos_ligados_ao_papel_certo,test_atributos_ligados_ao_papel_certo,integracao,rápida,atributos ligados ao papel certo
2,tests/test_fase2_dw.py,test_atributos_iguais_aos_da_origem,test_atributos_iguais_aos_da_origem,integracao,rápida,atributos iguais aos da origem
2,tests/test_fase2_dw.py,test_estacao_decomposta,test_estacao_decomposta,integracao,rápida,estacao decomposta
2,tests/test_fase2_dw.py,test_data_de_lancamento_a_data_de_referencia,test_data_de_lancamento_a_data_de_referencia,integracao,rápida,data de lancamento a data de referencia
2,tests/test_fase2_dw.py,test_dim_produto_so_tem_colunas_permitidas,test_dim_produto_so_tem_colunas_permitidas,integracao,rápida,"Sem preço, totais, nº de lojas ou qualquer agregado sobre o histórico (regra C1)."
2,tests/test_fase2_dw.py,test_dim_loja_sem_atributos_derivados,test_dim_loja_sem_atributos_derivados,integracao,rápida,dim loja sem atributos derivados
2,tests/test_fase2_dw.py,test_marcos_so_usam_eventos_anteriores_a_data_de_referencia,test_marcos_so_usam_eventos_anteriores_a_data_de_referencia,integracao,rápida,marcos so usam eventos anteriores a data de referencia
2,tests/test_fase2_dw.py,test_lancamento_calculado_nunca_e_posterior_a_referencia,test_lancamento_calculado_nunca_e_posterior_a_referencia,integracao,rápida,lancamento calculado nunca e posterior a referencia
2,tests/test_fase2_dw.py,test_dim_loja_igual_a_origem,test_dim_loja_igual_a_origem,integracao,rápida,dim loja igual a origem
2,tests/test_fase2_dw.py,test_dim_modelo_distingue_produto_de_atributo,test_dim_modelo_distingue_produto_de_atributo,integracao,rápida,dim modelo distingue produto de atributo
2,tests/test_fase2_dw.py,test_execucao_das_dimensoes_registada,test_execucao_das_dimensoes_registada,integracao,rápida,execucao das dimensoes registada
2,tests/test_fase2_dw.py,test_quarentena_dos_produtos_sem_atributos,test_quarentena_dos_produtos_sem_atributos,integracao,rápida,"Fase 3: a última execução deteta os 222 produtos (histórico em ctl.quarentena_detecao) e cada produto tem um único registo em ctl.quarentena, por mais execuções que haja (identidade estável)."
2,tests/test_fase2_dw.py,test_regras_de_qualidade_catalogadas,test_regras_de_qualidade_catalogadas,integracao,rápida,regras de qualidade catalogadas
2,tests/test_fase2_dw.py,test_dimensoes_nao_criam_watermarks,test_dimensoes_nao_criam_watermarks,integracao,rápida,"Fase 2: a etapa das dimensões não usa watermarks. Só existem os das 3 fontes internas (Fase 3), do Google Trends (Fase 4), da análise (Fases 5 e 6) e das reviews da Amazon (Fase 9)."
2,tests/test_fase2_dw.py,test_watermark_e_quarentena_seguem_a_transacao_e_nao_recuam,test_watermark_e_quarentena_seguem_a_transacao_e_nao_recuam,integracao,rápida,watermark e quarentena seguem a transacao e nao recuam
2,tests/test_fase2_dw.py,test_criar_dw_recusa_sem_recriar,test_criar_dw_recusa_sem_recriar,integracao,rápida,criar dw recusa sem recriar
2,tests/test_fase2_dw.py,test_recarregar_dimensoes_mantem_chaves_e_contagens,test_recarregar_dimensoes_mantem_chaves_e_contagens,integracao,rápida,recarregar dimensoes mantem chaves e contagens
3,tests/test_fase3_factos.py,test_ficheiro_06_registado,test_ficheiro_06_registado,integracao,rápida,ficheiro 06 registado
3,tests/test_fase3_factos.py,test_tabelas_da_fase3,test_tabelas_da_fase3,integracao,rápida,tabelas da fase3
3,tests/test_fase3_factos.py,test_chaves_e_indices_dos_factos,test_chaves_e_indices_dos_factos,integracao,rápida,chaves e indices dos factos
3,tests/test_fase3_factos.py,test_medidas_com_nomes_distintos_e_nunca_somadas,test_medidas_com_nomes_distintos_e_nunca_somadas,integracao,rápida,Talões e relatório sobrepõem-se (~84%): medidas com nomes distintos e nenhum objeto que as some.
3,tests/test_fase3_factos.py,test_factos_carregados_e_watermarks,test_factos_carregados_e_watermarks,integracao,rápida,factos carregados e watermarks
3,tests/test_fase3_factos.py,test_nenhuma_informacao_posterior_a_data_de_referencia,test_nenhuma_informacao_posterior_a_data_de_referencia,integracao,rápida,nenhuma informacao posterior a data de referencia
3,tests/test_fase3_factos.py,test_reconciliacao_com_a_origem,test_reconciliacao_com_a_origem,integracao,rápida,reconciliacao com a origem
3,tests/test_fase3_factos.py,test_indicadores_e_quarentena_na_data_de_referencia,test_indicadores_e_quarentena_na_data_de_referencia,integracao,rápida,indicadores e quarentena na data de referencia
3,tests/test_fase3_factos.py,test_quarentena_com_identidade_estavel,test_quarentena_com_identidade_estavel,integracao,rápida,quarentena com identidade estavel
3,tests/test_fase3_factos.py,test_raw_guarda_so_incrementos,test_raw_guarda_so_incrementos,integracao,rápida,raw guarda so incrementos
3,tests/test_fase3_factos.py,test_execucoes_registadas,test_execucoes_registadas,integracao,rápida,execucoes registadas
3,tests/test_fase3_factos.py,test_origem_continua_intacta,test_origem_continua_intacta,integracao,rápida,origem continua intacta
3,tests/test_fase3_factos.py,test_reexecucao_a_mesma_data_e_idempotente,test_reexecucao_a_mesma_data_e_idempotente,integracao,rápida,Repetir a carga incremental com a mesma data de referência não altera nem duplica nada.
3,tests/test_fase3_factos.py,test_carga_completa_reconcilia_com_a_origem,test_carga_completa_reconcilia_com_a_origem,completo integracao,completo,carga completa reconcilia com a origem
3,tests/test_fase3_factos.py,test_carga_completa_quarentena_e_indicadores,test_carga_completa_quarentena_e_indicadores,completo integracao,completo,carga completa quarentena e indicadores
3,tests/test_fase3_factos.py,test_nenhum_passo_incremental_carrega_informacao_futura,test_nenhum_passo_incremental_carrega_informacao_futura,completo integracao,completo,nenhum passo incremental carrega informacao futura
3,tests/test_fase3_factos.py,test_equivalencia_incremental_vs_carga_unica,test_equivalencia_incremental_vs_carga_unica,completo integracao,completo,"Inicial + N incrementais até REF_FINAL = uma única carga até REF_FINAL (factos, watermarks, quarentena, raw)."
3,tests/test_fase3_factos.py,test_equivalencia_incremental_vs_carga_unica_periodo_curto,test_equivalencia_incremental_vs_carga_unica_periodo_curto,integracao,rápida,equivalencia incremental vs carga unica periodo curto
3,tests/test_fase3_factos.py,test_modos_recusados_nao_alteram_nada,test_modos_recusados_nao_alteram_nada,integracao,rápida,modos recusados nao alteram nada
3,tests/test_fase3_factos.py,test_falha_simulada_nao_deixa_factos_nem_watermark,test_falha_simulada_nao_deixa_factos_nem_watermark,integracao,rápida,falha simulada nao deixa factos nem watermark
3,tests/test_fase3_factos.py,test_retoma_da_carga_inicial_interrompida,test_retoma_da_carga_inicial_interrompida,integracao,rápida,"Falha na 2.ª fonte durante a carga inicial; repetir --modo inicial à mesma data completa a etapa, sem reprocessar a fonte já concluída, e o resultado é igual ao de uma carga inicial sem falhas."
3,tests/test_fase3_factos.py,test_retoma_recusa_estados_inconsistentes,test_retoma_recusa_estados_inconsistentes,integracao,rápida,retoma recusa estados inconsistentes
3,tests/test_fase3_factos.py,test_retoma_de_carga_incremental_interrompida,test_retoma_de_carga_incremental_interrompida,integracao,rápida,"Falha na 2.ª fonte numa carga incremental; repetir --modo incremental completa a etapa (comportamento anterior, mantido) e o resultado é igual ao de uma carga única à mesma data."
3,tests/test_fase3_factos.py,test_atualizar_dw_da_fase2_consolida_quarentena,test_atualizar_dw_da_fase2_consolida_quarentena,integracao,rápida,"Migração do DW da Fase 2 (--atualizar): aplica só o 06, preserva o histórico e remove repetições."
4,tests/test_fase4_google_trends.py,test_largo_para_longo_preserva_valores,test_largo_para_longo_preserva_valores,unitario,rápida,largo para longo preserva valores
4,tests/test_fase4_google_trends.py,test_largo_para_longo_recusa_estrutura_invalida,test_largo_para_longo_recusa_estrutura_invalida[largo0-segundas-feiras],unitario,rápida,largo para longo recusa estrutura invalida
4,tests/test_fase4_google_trends.py,test_largo_para_longo_recusa_estrutura_invalida,test_largo_para_longo_recusa_estrutura_invalida[largo1-repetidas],unitario,rápida,largo para longo recusa estrutura invalida
4,tests/test_fase4_google_trends.py,test_largo_para_longo_recusa_estrutura_invalida,test_largo_para_longo_recusa_estrutura_invalida[largo2-coluna 'date'],unitario,rápida,largo para longo recusa estrutura invalida
4,tests/test_fase4_google_trends.py,test_janela_so_semanas_terminadas_e_posteriores_ao_watermark,test_janela_so_semanas_terminadas_e_posteriores_ao_watermark,unitario,rápida,janela so semanas terminadas e posteriores ao watermark
4,tests/test_fase4_google_trends.py,test_valores_invalidos_ficam_nulos_e_zero_mantem_se,test_valores_invalidos_ficam_nulos_e_zero_mantem_se,unitario,rápida,valores invalidos ficam nulos e zero mantem se
4,tests/test_fase4_google_trends.py,test_qualidade_das_series,test_qualidade_das_series,unitario,rápida,qualidade das series
4,tests/test_fase4_google_trends.py,test_estrutura_da_fase4,test_estrutura_da_fase4,integracao,rápida,estrutura da fase4
4,tests/test_fase4_google_trends.py,test_contagens_e_grao,test_contagens_e_grao,integracao,rápida,contagens e grao
4,tests/test_fase4_google_trends.py,test_cada_termo_corresponde_a_um_atributo,test_cada_termo_corresponde_a_um_atributo,integracao,rápida,cada termo corresponde a um atributo
4,tests/test_fase4_google_trends.py,test_reconciliacao_valor_a_valor_com_o_csv,test_reconciliacao_valor_a_valor_com_o_csv,integracao,rápida,reconciliacao valor a valor com o csv
4,tests/test_fase4_google_trends.py,test_nulos_distintos_de_zeros,test_nulos_distintos_de_zeros,integracao,rápida,nulos distintos de zeros
4,tests/test_fase4_google_trends.py,test_raw_preserva_os_valores_originais,test_raw_preserva_os_valores_originais,integracao,rápida,raw preserva os valores originais
4,tests/test_fase4_google_trends.py,test_qualidade_das_series_em_dim_atributo,test_qualidade_das_series_em_dim_atributo,integracao,rápida,qualidade das series em dim atributo
4,tests/test_fase4_google_trends.py,test_quarentena_sem_duplicacoes,test_quarentena_sem_duplicacoes,integracao,rápida,quarentena sem duplicacoes
4,tests/test_fase4_google_trends.py,test_nenhuma_informacao_posterior_a_data_de_referencia,test_nenhuma_informacao_posterior_a_data_de_referencia,integracao,rápida,nenhuma informacao posterior a data de referencia
4,tests/test_fase4_google_trends.py,test_csv_original_intacto_e_copia_de_landing,test_csv_original_intacto_e_copia_de_landing,integracao,rápida,csv original intacto e copia de landing
4,tests/test_fase4_google_trends.py,test_reexecucao_a_mesma_data_e_idempotente,test_reexecucao_a_mesma_data_e_idempotente,integracao,rápida,reexecucao a mesma data e idempotente
4,tests/test_fase4_google_trends.py,test_disponibilidade_semana_a_semana,test_disponibilidade_semana_a_semana,integracao,rápida,disponibilidade semana a semana
4,tests/test_fase4_google_trends.py,test_equivalencia_incremental_vs_carga_unica,test_equivalencia_incremental_vs_carga_unica,integracao,rápida,equivalencia incremental vs carga unica
4,tests/test_fase4_google_trends.py,test_modos_recusados_nao_alteram_nada,test_modos_recusados_nao_alteram_nada,integracao,rápida,modos recusados nao alteram nada
4,tests/test_fase4_google_trends.py,test_falha_simulada_nao_deixa_facto_nem_watermark,test_falha_simulada_nao_deixa_facto_nem_watermark,integracao,rápida,falha simulada nao deixa facto nem watermark
4,tests/test_fase4_google_trends.py,test_ficheiro_diferente_do_manifesto_e_recusado,test_ficheiro_diferente_do_manifesto_e_recusado,integracao,rápida,"Um CSV alterado (numa CÓPIA, nunca no original) não é carregado."
5,tests/test_fase5_alertas.py,test_acumulado_so_conta_a_janela_de_70_dias,test_acumulado_so_conta_a_janela_de_70_dias,unitario,rápida,acumulado so conta a janela de 70 dias
5,tests/test_fase5_alertas.py,test_curva_de_espera_da_regra_sem_modelo,test_curva_de_espera_da_regra_sem_modelo,unitario,rápida,"Com 20 produtos, a regra marca os ~2 com mais unidades desde o lançamento. O 119 entra ao 8.º dia de espera (empatado com dois lentos: 1/3) e passa à frente ao 9.º (1/2); o 120 só entra ao 55.º (1)."
5,tests/test_fase5_alertas.py,test_alertas_e_antecedencia_equivalente,test_alertas_e_antecedencia_equivalente,unitario,rápida,alertas e antecedencia equivalente
5,tests/test_fase5_alertas.py,test_linha_de_base_e_a_mesma_do_zscore,test_linha_de_base_e_a_mesma_do_zscore,unitario,rápida,linha de base e a mesma do zscore
5,tests/test_fase5_alertas.py,test_persistencia_distingue_um_degrau_de_um_pico,test_persistencia_distingue_um_degrau_de_um_pico,unitario,rápida,persistencia distingue um degrau de um pico
5,tests/test_fase5_alertas.py,test_antecedencia_no_dw_bate_com_os_alertas_do_facto,test_antecedencia_no_dw_bate_com_os_alertas_do_facto,integracao,rápida,antecedencia no dw bate com os alertas do facto
5,tests/test_fase5_alertas.py,test_persistencia_no_dw_bate_com_os_alertas_do_facto,test_persistencia_no_dw_bate_com_os_alertas_do_facto,integracao,rápida,persistencia no dw bate com os alertas do facto
5,tests/test_fase5_analise.py,test_intensidade_e_crescimento_homologo,test_intensidade_e_crescimento_homologo,unitario,rápida,intensidade e crescimento homologo
5,tests/test_fase5_analise.py,test_sem_cobertura_nao_ha_intensidade,test_sem_cobertura_nao_ha_intensidade,unitario,rápida,sem cobertura nao ha intensidade
5,tests/test_fase5_analise.py,test_zscore_robusto_sinaliza_queda_e_exige_historico,test_zscore_robusto_sinaliza_queda_e_exige_historico,unitario,rápida,zscore robusto sinaliza queda e exige historico
5,tests/test_fase5_analise.py,test_indicadores_nao_usam_informacao_posterior_sintetico,test_indicadores_nao_usam_informacao_posterior_sintetico,unitario,rápida,indicadores nao usam informacao posterior sintetico
5,tests/test_fase5_analise.py,test_variaveis_d14_janelas_e_disponibilidade,test_variaveis_d14_janelas_e_disponibilidade,unitario,rápida,variaveis d14 janelas e disponibilidade
5,tests/test_fase5_analise.py,test_alvo_nunca_passa_do_fim_do_periodo_de_analise,test_alvo_nunca_passa_do_fim_do_periodo_de_analise,unitario,rápida,alvo nunca passa do fim do periodo de analise
5,tests/test_fase5_analise.py,test_indicadores_reais_nao_mudam_com_dados_posteriores,test_indicadores_reais_nao_mudam_com_dados_posteriores,integracao,rápida,indicadores reais nao mudam com dados posteriores
5,tests/test_fase5_analise.py,test_variaveis_reais_nao_usam_dados_da_origem_em_diante,test_variaveis_reais_nao_usam_dados_da_origem_em_diante,integracao,rápida,variaveis reais nao usam dados da origem em diante
5,tests/test_fase5_analise.py,test_escala_do_gt_igual_a_de_uma_descarga_na_origem,test_escala_do_gt_igual_a_de_uma_descarga_na_origem,integracao,rápida,"ADR-0021: com o GT real, as variáveis dos produtos com origem até t são as mesmas que se obteriam com uma descarga feita em t (só as semanas terminadas, normalizadas ao seu próprio máximo)."
5,tests/test_fase5_analise.py,test_origem_movel_nao_usa_alvos_futuros,test_origem_movel_nao_usa_alvos_futuros,integracao,rápida,origem movel nao usa alvos futuros
5,tests/test_fase5_analise.py,test_estrutura_da_fase5,test_estrutura_da_fase5,integracao,rápida,estrutura da fase5
5,tests/test_fase5_analise.py,test_painel_par_semana,test_painel_par_semana,integracao,rápida,painel par semana
5,tests/test_fase5_analise.py,test_fact_tendencia_atributo,test_fact_tendencia_atributo,integracao,rápida,fact tendencia atributo
5,tests/test_fase5_analise.py,test_fact_previsao_nivel_produto,test_fact_previsao_nivel_produto,integracao,rápida,fact previsao nivel produto
5,tests/test_fase5_analise.py,test_revalidacao_dos_resultados_exploratorios,test_revalidacao_dos_resultados_exploratorios,integracao,rápida,A conclusão exploratória mantém-se com o lançamento pelas reposições; os números ficam registados.
5,tests/test_fase5_analise.py,test_sensibilidade_lancamento_e_par_ativo,test_sensibilidade_lancamento_e_par_ativo,integracao,rápida,sensibilidade lancamento e par ativo
5,tests/test_fase5_analise.py,test_experiencia_de_robustez_guardada,test_experiencia_de_robustez_guardada,integracao,rápida,"P-04 a P-06: intervalos e leituras da última execução de src.analise.experiencia_robustez, coerentes com as métricas da variante oficial (2019) e da retroativo_2018."
5,tests/test_fase5_analise.py,test_analise_recusa_referencias_invalidas,test_analise_recusa_referencias_invalidas,integracao,rápida,analise recusa referencias invalidas
5,tests/test_fase5_analise.py,test_reexecucao_e_idempotente,test_reexecucao_e_idempotente,integracao,rápida,reexecucao e idempotente
5,tests/test_fase5_analise.py,test_anomalia_sinaliza_marco_de_2020,test_anomalia_sinaliza_marco_de_2020,completo integracao,completo,Base temporária carregada até 2020-04-27 (o DW principal fica a 2020-02-24).
6,tests/test_fase6_previsao.py,test_sazonal_ingenuo_reproduz_a_analise_exploratoria,test_sazonal_ingenuo_reproduz_a_analise_exploratoria,integracao,rápida,"Com a regra de seleção da análise exploratória (cobertura em TODO o período), o B0 calculado a partir do DW reproduz o MAE exploratório. Categoria e cor: mesmas linhas e MAE igual a 1e-4. Tecido: a seleção exploratória incluía um conjunto de termos ligeiramente diferente (n 978 vs 952 em h=1); MAE igual a 1e-3."
6,tests/test_fase6_previsao.py,test_selecao_de_termos_so_usa_semanas_anteriores_ao_teste,test_selecao_de_termos_so_usa_semanas_anteriores_ao_teste,integracao,rápida,selecao de termos so usa semanas anteriores ao teste
6,tests/test_fase6_previsao.py,test_sinais_sao_os_da_semana_anterior_a_origem,test_sinais_sao_os_da_semana_anterior_a_origem,integracao,rápida,sinais sao os da semana anterior a origem
6,tests/test_fase6_previsao.py,test_previsoes_nao_usam_informacao_posterior,test_previsoes_nao_usam_informacao_posterior,integracao,rápida,"Altera TUDO o que é das semanas >= t (intensidade, momentum, aceleração, GT): as previsões com origem <= t não mudam (as semanas >= t só terminam depois de t). As de origens posteriores mudam."
6,tests/test_fase6_previsao.py,test_regressoes_so_treinam_com_alvos_terminados_no_corte,test_regressoes_so_treinam_com_alvos_terminados_no_corte,integracao,rápida,Mudar os valores reais (y) de alvos ainda não terminados no corte não muda as previsões desse mês.
6,tests/test_fase6_previsao.py,test_ets_so_usa_semanas_terminadas,test_ets_so_usa_semanas_terminadas,integracao,rápida,ets so usa semanas terminadas
6,tests/test_fase6_previsao.py,test_estrutura_da_fase6,test_estrutura_da_fase6,integracao,rápida,estrutura da fase6
6,tests/test_fase6_previsao.py,test_fact_previsao_nivel_atributo,test_fact_previsao_nivel_atributo,integracao,rápida,fact previsao nivel atributo
6,tests/test_fase6_previsao.py,test_vista_de_avaliacao_igual_as_metricas_python,test_vista_de_avaliacao_igual_as_metricas_python,integracao,rápida,vista de avaliacao igual as metricas python
6,tests/test_fase6_previsao.py,test_comparacao_emparelhada,test_comparacao_emparelhada,integracao,rápida,comparacao emparelhada
6,tests/test_fase6_previsao.py,test_previsao_recusa_referencias_invalidas,test_previsao_recusa_referencias_invalidas,integracao,rápida,previsao recusa referencias invalidas
6,tests/test_fase6_previsao.py,test_reexecucao_da_previsao_e_idempotente,test_reexecucao_da_previsao_e_idempotente,integracao,rápida,reexecucao da previsao e idempotente
7,tests/test_fase7_metabase.py,test_todas_as_consultas_estao_num_dashboard_e_vice_versa,test_todas_as_consultas_estao_num_dashboard_e_vice_versa,unitario,rápida,todas as consultas estao num dashboard e vice versa
7,tests/test_fase7_metabase.py,test_perfis_cobrem_os_dashboards_sem_repetir_contas,test_perfis_cobrem_os_dashboards_sem_repetir_contas,unitario,rápida,D-12: cada perfil tem uma conta própria e só requisitos que existem; cada dashboard tem pelo menos um perfil.
7,tests/test_fase7_metabase.py,test_filtros_ligados_as_variaveis_e_com_valor_por_omissao,test_filtros_ligados_as_variaveis_e_com_valor_por_omissao,unitario,rápida,filtros ligados as variaveis e com valor por omissao
7,tests/test_fase7_metabase.py,test_grelha_sem_sobreposicoes,test_grelha_sem_sobreposicoes,unitario,rápida,grelha sem sobreposicoes
7,tests/test_fase7_metabase.py,test_consultas_so_leem_objetos_permitidos_e_fora_do_ambito,test_consultas_so_leem_objetos_permitidos_e_fora_do_ambito,unitario,rápida,consultas so leem objetos permitidos e fora do ambito
7,tests/test_fase7_metabase.py,test_taloes_e_relatorio_nunca_na_mesma_consulta,test_taloes_e_relatorio_nunca_na_mesma_consulta,unitario,rápida,taloes e relatorio nunca na mesma consulta
7,tests/test_fase7_metabase.py,test_niveis_de_previsao_nunca_misturados,test_niveis_de_previsao_nunca_misturados,unitario,rápida,Toda a consulta a fact_previsao filtra o nível (produto ou atributo).
7,tests/test_fase7_metabase.py,test_textos_explicam_fontes_validade_e_google_trends,test_textos_explicam_fontes_validade_e_google_trends,unitario,rápida,textos explicam fontes validade e google trends
7,tests/test_fase7_metabase.py,test_papel_so_de_leitura,test_papel_so_de_leitura,integracao,rápida,papel so de leitura
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[SELECT count(*) FROM dw.fact_compra],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[SELECT count(*) FROM dw.fact_relatorio_vendas],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[SELECT count(*) FROM dw.dim_loja],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[SELECT count(*) FROM ctl.quarentena],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[SELECT count(*) FROM ctl.execucao],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[SELECT count(*) FROM raw.compra_cliente],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[SELECT count(*) FROM ml.painel_par_semana],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[sql7],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[UPDATE dw.fact_previsao SET valor_previsto = 0],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[DELETE FROM dw.fact_tendencia_atributo],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[CREATE TABLE dw.teste_metabase (i int)],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[CREATE TABLE public.teste_metabase (i int)],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve,test_utilizador_do_metabase_nao_le_tecnico_nem_escreve[CREATE VIEW dw.teste_metabase AS SELECT 1],integracao,rápida,utilizador do metabase nao le tecnico nem escreve
7,tests/test_fase7_metabase.py,test_todas_as_consultas_devolvem_dados_com_os_filtros,test_todas_as_consultas_devolvem_dados_com_os_filtros,integracao,rápida,"Cada consulta com as combinações relevantes dos filtros (tipo, horizonte, período, modelos)."
7,tests/test_fase7_metabase.py,test_filtros_opcionais_restringem,test_filtros_opcionais_restringem,integracao,rápida,filtros opcionais restringem
7,tests/test_fase7_metabase.py,test_barras_horizontais_so_com_listas_curtas,test_barras_horizontais_so_com_listas_curtas,integracao,rápida,"No Metabase 0.58, as barras horizontais (display ""row"") juntam em «Outros» as linhas que não cabem na altura do cartão, mesmo com `graph.max_categories_enabled` desligado; com uma série por horizonte, a barra «Outros» soma valores de modelos diferentes. Por isso, só listas curtas (no máximo as 13 regras de qualidade) usam barras horizontais; as listas longas usam barras verticais."
7,tests/test_fase7_metabase.py,test_tendencias_iguais_ao_dw,test_tendencias_iguais_ao_dw,integracao,rápida,tendencias iguais ao dw
7,tests/test_fase7_metabase.py,test_detecao_igual_ao_dw,test_detecao_igual_ao_dw,integracao,rápida,detecao igual ao dw
7,tests/test_fase7_metabase.py,test_precisao_dos_alertas_distinta_da_precisao_de_ordenacao,test_precisao_dos_alertas_distinta_da_precisao_de_ordenacao,integracao,rápida,Auditoria da Fase 8 (M1): as duas métricas aparecem separadas e cada uma é igual à sua definição.
7,tests/test_fase7_metabase.py,test_textos_dos_dashboards_citam_os_numeros_do_dw,test_textos_dos_dashboards_citam_os_numeros_do_dw,integracao,rápida,"Os textos fixos dos dashboards 2 e 4 citam números da análise; depois de uma reexecução têm de mudar com ela (P-05: na v0.9 ficaram 37,5 % e 0,412 quando o DW já dizia 33,1 % e 0,426)."
7,tests/test_fase7_metabase.py,test_previsoes_por_atributo_iguais_ao_dw,test_previsoes_por_atributo_iguais_ao_dw,integracao,rápida,previsoes por atributo iguais ao dw
7,tests/test_fase7_metabase.py,test_avaliacao_igual_a_comparacao_da_fase6,test_avaliacao_igual_a_comparacao_da_fase6,integracao,rápida,avaliacao igual a comparacao da fase6
7,tests/test_fase7_metabase.py,test_taloes_e_relatorio_separados_e_iguais_aos_factos,test_taloes_e_relatorio_separados_e_iguais_aos_factos,integracao,rápida,taloes e relatorio separados e iguais aos factos
7,tests/test_fase7_metabase.py,test_vista_loja_semana_reconcilia_com_os_factos,test_vista_loja_semana_reconcilia_com_os_factos,integracao,rápida,"D-12: uma linha por loja e semana, as mesmas somas dos factos, nenhuma coluna de cliente; os produtos em alerta são produtos com atividade na loja (vendidos ou repostos)."
7,tests/test_fase7_metabase.py,test_qualidade_igual_ao_controlo,test_qualidade_igual_ao_controlo,integracao,rápida,qualidade igual ao controlo
7,tests/test_fase7_metabase.py,test_metabase_ligado_ao_dw_so_de_leitura,test_metabase_ligado_ao_dw_so_de_leitura,metabase,rápida,metabase ligado ao dw so de leitura
7,tests/test_fase7_metabase.py,test_sete_dashboards_criados_e_todos_os_cartoes_com_dados,test_sete_dashboards_criados_e_todos_os_cartoes_com_dados,metabase,rápida,sete dashboards criados e todos os cartoes com dados
7,tests/test_fase7_metabase.py,test_cada_perfil_ve_so_os_seus_dashboards,test_cada_perfil_ve_so_os_seus_dashboards,metabase,rápida,"D-12: cada utilizador de demonstração entra, vê só os dashboards do seu perfil (matriz perfil × RSD, secção 4.7) e corre os cartões deles; um dashboard de fora do perfil é recusado."
9,tests/test_fase9_reviews.py,test_leitura_janela_repetidas_e_produtos,test_leitura_janela_repetidas_e_produtos,unitario,rápida,leitura janela repetidas e produtos
9,tests/test_fase9_reviews.py,test_pressupostos_falham_a_leitura,test_pressupostos_falham_a_leitura[linhas0-JSON inv\xe1lido],unitario,rápida,pressupostos falham a leitura
9,tests/test_fase9_reviews.py,test_pressupostos_falham_a_leitura,test_pressupostos_falham_a_leitura[linhas1-rating],unitario,rápida,pressupostos falham a leitura
9,tests/test_fase9_reviews.py,test_pressupostos_falham_a_leitura,test_pressupostos_falham_a_leitura[linhas2-timestamp],unitario,rápida,pressupostos falham a leitura
9,tests/test_fase9_reviews.py,test_pressupostos_falham_a_leitura,test_pressupostos_falham_a_leitura[linhas3-conte\xfado diferente],unitario,rápida,pressupostos falham a leitura
9,tests/test_fase9_reviews.py,test_filtro_de_vestuario,test_filtro_de_vestuario,unitario,rápida,filtro de vestuario
9,tests/test_fase9_reviews.py,test_termos_com_limites_de_palavra_e_mais_longos_primeiro,test_termos_com_limites_de_palavra_e_mais_longos_primeiro,unitario,rápida,termos com limites de palavra e mais longos primeiro
9,tests/test_fase9_reviews.py,test_semana_em_utc_comeca_a_segunda_feira,test_semana_em_utc_comeca_a_segunda_feira,unitario,rápida,semana em utc comeca a segunda feira
9,tests/test_fase9_reviews.py,test_janela_de_extracao,test_janela_de_extracao,unitario,rápida,janela de extracao
9,tests/test_fase9_reviews.py,test_blocos_de_semanas_contiguos_e_sem_repartir_semanas,test_blocos_de_semanas_contiguos_e_sem_repartir_semanas,unitario,rápida,blocos de semanas contiguos e sem repartir semanas
9,tests/test_fase9_reviews.py,test_agregacao_ao_grao_e_regras_de_qualidade,test_agregacao_ao_grao_e_regras_de_qualidade,unitario,rápida,agregacao ao grao e regras de qualidade
9,tests/test_fase9_reviews.py,test_conteudo_do_produto_nao_depende_da_ordem_das_chaves,test_conteudo_do_produto_nao_depende_da_ordem_das_chaves,unitario,rápida,conteudo do produto nao depende da ordem das chaves
9,tests/test_fase9_reviews.py,test_sinal_das_reviews_so_usa_semanas_terminadas,test_sinal_das_reviews_so_usa_semanas_terminadas,unitario,rápida,sinal das reviews so usa semanas terminadas
9,tests/test_fase9_reviews.py,test_amostra_de_validacao_realca_o_termo_com_limites_de_palavra,test_amostra_de_validacao_realca_o_termo_com_limites_de_palavra,unitario,rápida,amostra de validacao realca o termo com limites de palavra
9,tests/test_fase9_reviews.py,test_amostra_formatada_le_se_e_a_precisao_usa_o_ic_de_wilson,test_amostra_formatada_le_se_e_a_precisao_usa_o_ic_de_wilson,unitario,rápida,amostra formatada le se e a precisao usa o ic de wilson
9,tests/test_fase9_reviews.py,test_carga_no_mongo_e_idempotente,test_carga_no_mongo_e_idempotente,integracao mongo,rápida,carga no mongo e idempotente
9,tests/test_fase9_reviews.py,test_ficheiro_diferente_do_manifesto_nao_carrega_nada,test_ficheiro_diferente_do_manifesto_nao_carrega_nada,integracao mongo,rápida,ficheiro diferente do manifesto nao carrega nada
9,tests/test_fase9_reviews.py,test_equivalencia_incremental_vs_carga_unica,test_equivalencia_incremental_vs_carga_unica,integracao mongo,rápida,A carga única corre em blocos de 1 semana e as incrementais nos blocos por omissão: o resultado é o mesmo.
9,tests/test_fase9_reviews.py,test_reexecucao_modos_recusados_e_falha_simulada,test_reexecucao_modos_recusados_e_falha_simulada,integracao mongo,rápida,reexecucao modos recusados e falha simulada
9,tests/test_fase9_reviews.py,test_mongo_coincide_com_a_ultima_carga,test_mongo_coincide_com_a_ultima_carga,integracao mongo,rápida,mongo coincide com a ultima carga
9,tests/test_fase9_reviews.py,test_raw_reconcilia_com_o_mongo_semana_a_semana,test_raw_reconcilia_com_o_mongo_semana_a_semana,integracao mongo,rápida,raw reconcilia com o mongo semana a semana
9,tests/test_fase9_reviews.py,test_grao_semanas_e_ausencia_de_futuro,test_grao_semanas_e_ausencia_de_futuro,integracao mongo,rápida,grao semanas e ausencia de futuro
9,tests/test_fase9_reviews.py,test_q11_igual_as_reviews_repetidas_no_mongo,test_q11_igual_as_reviews_repetidas_no_mongo,integracao mongo,rápida,q11 igual as reviews repetidas no mongo
9,tests/test_fase9_reviews.py,test_reexecucao_a_mesma_data_e_idempotente,test_reexecucao_a_mesma_data_e_idempotente,integracao mongo,rápida,reexecucao a mesma data e idempotente
9,tests/test_fase9_reviews.py,test_experiencia_reproduz_a_fase6_e_e_deterministica,test_experiencia_reproduz_a_fase6_e_e_deterministica,integracao mongo,rápida,experiencia reproduz a fase6 e e deterministica
unitários,tests/unitarios/test_antes_do_commit.py,test_aceita_codigo_documentos_e_ficheiros_de_dados_permitidos,test_aceita_codigo_documentos_e_ficheiros_de_dados_permitidos,unitario,rápida,aceita codigo documentos e ficheiros de dados permitidos
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_ficheiros_grandes,test_recusa_ficheiros_grandes,unitario,rápida,recusa ficheiros grandes
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_dados_brutos_mesmo_pequenos,test_recusa_dados_brutos_mesmo_pequenos[data/raw/compra_cliente.csv],unitario,rápida,recusa dados brutos mesmo pequenos
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_dados_brutos_mesmo_pequenos,test_recusa_dados_brutos_mesmo_pequenos[data/landing/gtrends/vis2_gtrends_data_2026.csv],unitario,rápida,recusa dados brutos mesmo pequenos
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_dados_brutos_mesmo_pequenos,test_recusa_dados_brutos_mesmo_pequenos[visuelle2/visuelle2/sales.csv],unitario,rápida,recusa dados brutos mesmo pequenos
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_dados_brutos_mesmo_pequenos,test_recusa_dados_brutos_mesmo_pequenos[amazon_reviews_2023/Amazon_Fashion.jsonl.gz],unitario,rápida,recusa dados brutos mesmo pequenos
unitários,tests/unitarios/test_antes_do_commit.py,test_testes_so_quando_ha_codigo_sql_ou_configuracao,test_testes_so_quando_ha_codigo_sql_ou_configuracao,unitario,rápida,testes so quando ha codigo sql ou configuracao
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_o_env_e_as_variantes,test_recusa_o_env_e_as_variantes[.env],unitario,rápida,recusa o env e as variantes
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_o_env_e_as_variantes,test_recusa_o_env_e_as_variantes[.env.local],unitario,rápida,recusa o env e as variantes
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_o_env_e_as_variantes,test_recusa_o_env_e_as_variantes[.env.aulas],unitario,rápida,recusa o env e as variantes
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_o_env_e_as_variantes,test_recusa_o_env_e_as_variantes[docker/.env],unitario,rápida,recusa o env e as variantes
unitários,tests/unitarios/test_antes_do_commit.py,test_recusa_o_env_e_as_variantes,test_recusa_o_env_e_as_variantes[config/.env.prod],unitario,rápida,recusa o env e as variantes
unitários,tests/unitarios/test_antes_do_commit.py,test_aceita_o_env_example_e_nomes_parecidos,test_aceita_o_env_example_e_nomes_parecidos,unitario,rápida,aceita o env example e nomes parecidos
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_dobras_deterministas_e_equilibradas,test_dobras_deterministas_e_equilibradas,unitario,rápida,dobras deterministas e equilibradas
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_codificacao_do_treino_nao_usa_o_proprio_alvo,test_codificacao_do_treino_nao_usa_o_proprio_alvo,unitario,rápida,codificacao do treino nao usa o proprio alvo
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_limiar_sai_de_previsoes_fora_da_dobra,test_limiar_sai_de_previsoes_fora_da_dobra,unitario,rápida,limiar sai de previsoes fora da dobra
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_previsoes_deterministas_e_sem_alertas_iguais,test_previsoes_deterministas_e_sem_alertas_iguais,unitario,rápida,previsoes deterministas e sem alertas iguais
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_treino_minimo_nao_falha,test_treino_minimo_nao_falha[1],unitario,rápida,treino minimo nao falha
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_treino_minimo_nao_falha,test_treino_minimo_nao_falha[2],unitario,rápida,treino minimo nao falha
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_treino_minimo_nao_falha,test_treino_minimo_nao_falha[3],unitario,rápida,treino minimo nao falha
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_sem_produtos_de_teste_a_avaliacao_devolve_tabelas_vazias,test_sem_produtos_de_teste_a_avaliacao_devolve_tabelas_vazias,unitario,rápida,sem produtos de teste a avaliacao devolve tabelas vazias
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_artefacto_guardado_reproduz_as_previsoes,test_artefacto_guardado_reproduz_as_previsoes,unitario,rápida,artefacto guardado reproduz as previsoes
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_sem_lancamentos_depois_do_corte_o_modelo_operacional_fica_guardado,test_sem_lancamentos_depois_do_corte_o_modelo_operacional_fica_guardado,unitario,rápida,"O caso real: o Visuelle 2.0 acaba em dezembro de 2019, e o corte operacional (2020-01-01) não tem produtos."
unitários,tests/unitarios/test_deteccao_fora_da_dobra.py,test_artefacto_alterado_e_recusado,test_artefacto_alterado_e_recusado,unitario,rápida,artefacto alterado e recusado
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_feriados_moveis_e_fixos,test_feriados_moveis_e_fixos,unitario,rápida,feriados moveis e fixos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_periodo_de_saldos,test_periodo_de_saldos[dia0-nenhum],unitario,rápida,periodo de saldos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_periodo_de_saldos,test_periodo_de_saldos[dia1-inverno],unitario,rápida,periodo de saldos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_periodo_de_saldos,test_periodo_de_saldos[dia2-inverno],unitario,rápida,periodo de saldos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_periodo_de_saldos,test_periodo_de_saldos[dia3-nenhum],unitario,rápida,periodo de saldos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_periodo_de_saldos,test_periodo_de_saldos[dia4-verao],unitario,rápida,periodo de saldos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_periodo_de_saldos,test_periodo_de_saldos[dia5-verao],unitario,rápida,periodo de saldos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_periodo_de_saldos,test_periodo_de_saldos[dia6-nenhum],unitario,rápida,periodo de saldos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_calendario_semana_iso_chaves_e_feriados,test_calendario_semana_iso_chaves_e_feriados,unitario,rápida,calendario semana iso chaves e feriados
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_data_de_lancamento_pela_reposicao_ou_pela_compra,test_data_de_lancamento_pela_reposicao_ou_pela_compra,unitario,rápida,data de lancamento pela reposicao ou pela compra
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_atributos_so_dos_produtos_conhecidos_e_termos_ambiguos,test_atributos_so_dos_produtos_conhecidos_e_termos_ambiguos,unitario,rápida,atributos so dos produtos conhecidos e termos ambiguos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_motivo_dos_valores_invalidos,test_motivo_dos_valores_invalidos,unitario,rápida,motivo dos valores invalidos
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_zero_e_um_valor_real_e_invalidos_ficam_nulos_com_um_registo_por_termo,test_zero_e_um_valor_real_e_invalidos_ficam_nulos_com_um_registo_por_termo,unitario,rápida,zero e um valor real e invalidos ficam nulos com um registo por termo
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_qualidade_das_series,test_qualidade_das_series[valores0-esparsa],unitario,rápida,qualidade das series
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_qualidade_das_series,test_qualidade_das_series[valores1-valida],unitario,rápida,qualidade das series
unitários,tests/unitarios/test_dimensoes_e_google_trends.py,test_qualidade_das_series,test_qualidade_das_series[valores2-em_falta],unitario,rápida,qualidade das series
unitários,tests/unitarios/test_escala_gt.py,test_fator_usa_so_o_maximo_ate_a_semana,test_fator_usa_so_o_maximo_ate_a_semana,unitario,rápida,fator usa so o maximo ate a semana
unitários,tests/unitarios/test_escala_gt.py,test_fator_com_zeros_e_lacunas,test_fator_com_zeros_e_lacunas,unitario,rápida,fator com zeros e lacunas
unitários,tests/unitarios/test_escala_gt.py,test_variaveis_iguais_as_da_descarga_na_origem,test_variaveis_iguais_as_da_descarga_na_origem,unitario,rápida,variaveis iguais as da descarga na origem
unitários,tests/unitarios/test_escala_gt.py,test_variaveis_nao_dependem_de_semanas_futuras,test_variaveis_nao_dependem_de_semanas_futuras,unitario,rápida,variaveis nao dependem de semanas futuras
unitários,tests/unitarios/test_escala_gt.py,test_variaveis_invariantes_a_escala_constante_por_termo,test_variaveis_invariantes_a_escala_constante_por_termo,unitario,rápida,variaveis invariantes a escala constante por termo
unitários,tests/unitarios/test_escala_gt.py,test_termo_sem_interesse_da_variaveis_nulas_e_nao_infinitas,test_termo_sem_interesse_da_variaveis_nulas_e_nao_infinitas,unitario,rápida,termo sem interesse da variaveis nulas e nao infinitas
unitários,tests/unitarios/test_escala_gt.py,test_previsao_por_atributo_invariante_a_escala_do_gt_por_termo,test_previsao_por_atributo_invariante_a_escala_do_gt_por_termo,unitario,rápida,A Fase 6 padroniza o sinal por termo: uma escala constante por termo não muda nenhuma previsão.
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_interrupcao_marca_a_execucao_como_falha,test_interrupcao_marca_a_execucao_como_falha,unitario,rápida,interrupcao marca a execucao como falha
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_erro_comum_guarda_a_mensagem,test_erro_comum_guarda_a_mensagem,unitario,rápida,erro comum guarda a mensagem
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_falha_do_registo_nao_esconde_o_erro_original,test_falha_do_registo_nao_esconde_o_erro_original,unitario,rápida,falha do registo nao esconde o erro original
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_etapa_interrompida_regista_falha_e_volta_a_lancar,test_etapa_interrompida_regista_falha_e_volta_a_lancar,unitario,rápida,etapa interrompida regista falha e volta a lancar
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_interrupcao_depois_do_commit_nao_marca_falha,test_interrupcao_depois_do_commit_nao_marca_falha,unitario,rápida,"Verificação final (D12-02): o registo do COMMIT e o resumo correm já fora do try; uma interrupção aí deixa a execução por fechar (o README diz como), em vez de marcar «falha» uma carga confirmada."
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_referencia_das_dimensoes,test_referencia_das_dimensoes[None-ref0-False-True],unitario,rápida,referencia das dimensoes
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_referencia_das_dimensoes,test_referencia_das_dimensoes[ultima1-ref1-False-True],unitario,rápida,referencia das dimensoes
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_referencia_das_dimensoes,test_referencia_das_dimensoes[ultima2-ref2-False-False],unitario,rápida,referencia das dimensoes
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_referencia_das_dimensoes,test_referencia_das_dimensoes[ultima3-ref3-True-False],unitario,rápida,referencia das dimensoes
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_referencia_das_dimensoes,test_referencia_das_dimensoes[ultima4-ref4-False-False],unitario,rápida,referencia das dimensoes
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_referencia_das_dimensoes,test_referencia_das_dimensoes[ultima5-ref5-True-True],unitario,rápida,referencia das dimensoes
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_extracoes_das_dimensoes_so_de_leitura,test_extracoes_das_dimensoes_so_de_leitura[extrair_produtos-colunas0],unitario,rápida,extracoes das dimensoes so de leitura
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_extracoes_das_dimensoes_so_de_leitura,test_extracoes_das_dimensoes_so_de_leitura[extrair_lojas-colunas1],unitario,rápida,extracoes das dimensoes so de leitura
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_extracoes_das_dimensoes_so_de_leitura,test_extracoes_das_dimensoes_so_de_leitura[<lambda>-colunas2],unitario,rápida,extracoes das dimensoes so de leitura
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_scripts_alterados_ignora_os_fins_de_linha,test_scripts_alterados_ignora_os_fins_de_linha,unitario,rápida,scripts alterados ignora os fins de linha
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_ficheiros_sql_do_repositorio_existem_e_coincidem_consigo_proprios,test_ficheiros_sql_do_repositorio_existem_e_coincidem_consigo_proprios,unitario,rápida,ficheiros sql do repositorio existem e coincidem consigo proprios
unitários,tests/unitarios/test_etl_falhas_e_guardas.py,test_aceitar_alterados_so_com_atualizar,test_aceitar_alterados_so_com_atualizar,unitario,rápida,aceitar alterados so com atualizar
unitários,tests/unitarios/test_experiencia_robustez.py,test_referencia_loglinear_recupera_a_relacao_do_treino,test_referencia_loglinear_recupera_a_relacao_do_treino,unitario,rápida,referencia loglinear recupera a relacao do treino
unitários,tests/unitarios/test_experiencia_robustez.py,test_referencia_loglinear_sem_variacao_nos_taloes_preve_a_media,test_referencia_loglinear_sem_variacao_nos_taloes_preve_a_media,unitario,rápida,referencia loglinear sem variacao nos taloes preve a media
unitários,tests/unitarios/test_experiencia_robustez.py,test_semana_de_lancamento_e_a_segunda_feira,test_semana_de_lancamento_e_a_segunda_feira,unitario,rápida,semana de lancamento e a segunda feira
unitários,tests/unitarios/test_experiencia_robustez.py,test_previsoes_e_metricas_dos_cortes_de_2018_e_iguais_a_avaliacao_em_2019,test_previsoes_e_metricas_dos_cortes_de_2018_e_iguais_a_avaliacao_em_2019,unitario,rápida,previsoes e metricas dos cortes de 2018 e iguais a avaliacao em 2019
unitários,tests/unitarios/test_experiencia_robustez.py,test_bootstrap_emparelhado_modelos_iguais_tem_diferenca_e_ic_nulos,test_bootstrap_emparelhado_modelos_iguais_tem_diferenca_e_ic_nulos,unitario,rápida,bootstrap emparelhado modelos iguais tem diferenca e ic nulos
unitários,tests/unitarios/test_experiencia_robustez.py,test_bootstrap_modelo_exato_melhor_com_ic_a_excluir_zero,test_bootstrap_modelo_exato_melhor_com_ic_a_excluir_zero,unitario,rápida,bootstrap modelo exato melhor com ic a excluir zero
unitários,tests/unitarios/test_experiencia_robustez.py,test_bootstrap_deterministico_com_a_semente,test_bootstrap_deterministico_com_a_semente,unitario,rápida,bootstrap deterministico com a semente
unitários,tests/unitarios/test_experiencia_robustez.py,test_sem_previsoes_nao_ha_intervalos,test_sem_previsoes_nao_ha_intervalos,unitario,rápida,sem previsoes nao ha intervalos
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_p05,test_leitura_p05[-0.05--0.08--0.01-4-mant\xe9m-se],unitario,rápida,leitura p05
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_p05,"test_leitura_p05[-0.05--0.09-0.01-3-melhora em m\xe9dia, sem signific\xe2ncia]",unitario,rápida,leitura p05
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_p05,"test_leitura_p05[-0.05--0.08--0.01-2-n\xe3o cumpre a regra: IC exclui 0, mas menos de 3 cortes]",unitario,rápida,leitura p05
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_p05,test_leitura_p05[0.02--0.01-0.05-1-sai do relat\xf3rio],unitario,rápida,leitura p05
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_p04_conta_as_metricas_a_favor_do_gt,test_leitura_p04_conta_as_metricas_a_favor_do_gt,unitario,rápida,leitura p04 conta as metricas a favor do gt
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_h1,test_leitura_h1[linha0-confirmada],unitario,rápida,leitura h1
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_h1,test_leitura_h1[linha1-n\xe3o confirmada com signific\xe2ncia],unitario,rápida,leitura h1
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_h1,test_leitura_h1[linha2-n\xe3o confirmada (condi\xe7\xe3o dos cortes falha)],unitario,rápida,leitura h1
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_h1,test_leitura_h1[linha3-refutada],unitario,rápida,leitura h1
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_h2,test_leitura_h2[0.08-0.02-0.13-confirmada],unitario,rápida,leitura h2
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_h2,test_leitura_h2[0.03--0.02-0.08-n\xe3o confirmada com signific\xe2ncia],unitario,rápida,leitura h2
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_h2,test_leitura_h2[-0.02--0.06-0.03-refutada],unitario,rápida,leitura h2
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_h2,test_leitura_h2[0.0--0.03-0.03-refutada],unitario,rápida,leitura h2
unitários,tests/unitarios/test_experiencia_robustez.py,test_leitura_loglinear_por_periodo,test_leitura_loglinear_por_periodo,unitario,rápida,leitura loglinear por periodo
unitários,tests/unitarios/test_indicadores_e_variaveis.py,test_intensidade_crescimento_homologo_e_alertas_robustos,test_intensidade_crescimento_homologo_e_alertas_robustos,unitario,rápida,intensidade crescimento homologo e alertas robustos
unitários,tests/unitarios/test_indicadores_e_variaveis.py,test_sem_pares_ativos_suficientes_nao_ha_intensidade,test_sem_pares_ativos_suficientes_nao_ha_intensidade,unitario,rápida,sem pares ativos suficientes nao ha intensidade
unitários,tests/unitarios/test_indicadores_e_variaveis.py,test_indicadores_nao_usam_semanas_posteriores_a_referencia,test_indicadores_nao_usam_semanas_posteriores_a_referencia,unitario,rápida,indicadores nao usam semanas posteriores a referencia
unitários,tests/unitarios/test_indicadores_e_variaveis.py,test_sem_dados_devolve_tabela_vazia_com_as_colunas,test_sem_dados_devolve_tabela_vazia_com_as_colunas,unitario,rápida,sem dados devolve tabela vazia com as colunas
unitários,tests/unitarios/test_indicadores_e_variaveis.py,test_lancamento_pela_reposicao_ou_pela_compra,test_lancamento_pela_reposicao_ou_pela_compra,unitario,rápida,lancamento pela reposicao ou pela compra
unitários,tests/unitarios/test_indicadores_e_variaveis.py,test_variaveis_dos_primeiros_14_dias_e_alvo,test_variaveis_dos_primeiros_14_dias_e_alvo,unitario,rápida,variaveis dos primeiros 14 dias e alvo
unitários,tests/unitarios/test_indicadores_e_variaveis.py,test_variaveis_sem_alvo_antes_de_o_periodo_terminar_e_iguais_na_origem,test_variaveis_sem_alvo_antes_de_o_periodo_terminar_e_iguais_na_origem,unitario,rápida,variaveis sem alvo antes de o periodo terminar e iguais na origem
unitários,tests/unitarios/test_metabase_nomes.py,test_nomes_da_zaza_na_interface,test_nomes_da_zaza_na_interface,unitario,rápida,nomes da zaza na interface
unitários,tests/unitarios/test_metabase_nomes.py,test_muda_o_nome_da_colecao_antiga_sem_criar_outra,test_muda_o_nome_da_colecao_antiga_sem_criar_outra,unitario,rápida,muda o nome da colecao antiga sem criar outra
unitários,tests/unitarios/test_metabase_nomes.py,test_sem_colecao_antiga_nao_faz_nada,test_sem_colecao_antiga_nao_faz_nada,unitario,rápida,sem colecao antiga nao faz nada
unitários,tests/unitarios/test_metabase_nomes.py,test_colecao_nova_vazia_e_arquivada_antes_de_mudar_o_nome,test_colecao_nova_vazia_e_arquivada_antes_de_mudar_o_nome,unitario,rápida,colecao nova vazia e arquivada antes de mudar o nome
unitários,tests/unitarios/test_metabase_nomes.py,test_duas_colecoes_com_conteudo_param_sem_mudar_nada,test_duas_colecoes_com_conteudo_param_sem_mudar_nada,unitario,rápida,duas colecoes com conteudo param sem mudar nada
unitários,tests/unitarios/test_metabase_nomes.py,test_apelido_do_administrador,test_apelido_do_administrador,unitario,rápida,apelido do administrador
unitários,tests/unitarios/test_metabase_nomes.py,test_arquiva_so_os_cartoes_e_dashboards_que_sairam_da_especificacao,test_arquiva_so_os_cartoes_e_dashboards_que_sairam_da_especificacao,unitario,rápida,MB-15: um cartão que mudou de título deixava o antigo na coleção; agora é arquivado (reversível).
unitários,tests/unitarios/test_metricas.py,test_smape_com_valores_calculados_a_mao,test_smape_com_valores_calculados_a_mao,unitario,rápida,smape com valores calculados a mao
unitários,tests/unitarios/test_metricas.py,test_smape_entre_0_e_2,test_smape_entre_0_e_2,unitario,rápida,smape entre 0 e 2
unitários,tests/unitarios/test_metricas.py,test_smape_de_uma_serie_toda_a_zeros_e_zero,test_smape_de_uma_serie_toda_a_zeros_e_zero,unitario,rápida,smape de uma serie toda a zeros e zero
unitários,tests/unitarios/test_metricas.py,test_smape_e_simetrico,test_smape_e_simetrico,unitario,rápida,smape e simetrico
unitários,tests/unitarios/test_metricas.py,test_rmse_com_valores_calculados_a_mao,test_rmse_com_valores_calculados_a_mao,unitario,rápida,rmse com valores calculados a mao
unitários,tests/unitarios/test_metricas.py,test_rmse_pesa_mais_um_erro_grande_isolado_do_que_o_mae,test_rmse_pesa_mais_um_erro_grande_isolado_do_que_o_mae,unitario,rápida,rmse pesa mais um erro grande isolado do que o mae
unitários,tests/unitarios/test_metricas.py,test_wape_e_precisao_top,test_wape_e_precisao_top,unitario,rápida,wape e precisao top
unitários,tests/unitarios/test_metricas.py,test_metricas_inclui_smape_e_rmse_na_escala_da_intensidade,test_metricas_inclui_smape_e_rmse_na_escala_da_intensidade,unitario,rápida,metricas inclui smape e rmse na escala da intensidade
unitários,tests/unitarios/test_metricas.py,test_metricas_deterministicas_com_semente_fixa,test_metricas_deterministicas_com_semente_fixa,unitario,rápida,metricas deterministicas com semente fixa
unitários,tests/unitarios/test_palavras_passe_de_exemplo.py,test_palavras_passe_de_exemplo_detetadas_uma_vez,test_palavras_passe_de_exemplo_detetadas_uma_vez,unitario,rápida,palavras passe de exemplo detetadas uma vez
unitários,tests/unitarios/test_palavras_passe_de_exemplo.py,test_chave_de_cifra_do_metabase_vem_do_env_e_e_opcional,test_chave_de_cifra_do_metabase_vem_do_env_e_e_opcional,unitario,rápida,"O Compose passa METABASE_ENCRYPTION_KEY ao Metabase, vazia por omissão; o .env.example declara-a vazia."
unitários,tests/unitarios/test_relatorio.py,test_crc32,test_crc32,unitario,rápida,crc32
unitários,tests/unitarios/test_relatorio.py,test_o_modelo_do_grupo_no_repositorio_e_o_do_projeto_web,test_o_modelo_do_grupo_no_repositorio_e_o_do_projeto_web,unitario,rápida,`template.typ` e `cover.typ` nunca se alteram: as regras próprias vivem em `zaza.typ`.
unitários,tests/unitarios/test_relatorio.py,test_png_substituto_e_valido_e_tem_a_marca,test_png_substituto_e_valido_e_tem_a_marca,unitario,rápida,png substituto e valido e tem a marca
unitários,tests/unitarios/test_relatorio.py,test_binarios_em_falta,test_binarios_em_falta,unitario,rápida,binarios em falta
unitários,tests/unitarios/test_relatorio.py,test_avisos_por_resolver_so_perdoa_a_calibri_do_modelo,test_avisos_por_resolver_so_perdoa_a_calibri_do_modelo,unitario,rápida,avisos por resolver so perdoa a calibri do modelo
unitários,tests/unitarios/test_relatorio.py,test_comparar_web_confere_o_logotipo,test_comparar_web_confere_o_logotipo,unitario,rápida,comparar web confere o logotipo
unitários,tests/unitarios/test_relatorio.py,test_preparar_fonte_usa_uma_copia_com_o_substituto_so_se_faltar_o_logotipo,test_preparar_fonte_usa_uma_copia_com_o_substituto_so_se_faltar_o_logotipo,unitario,rápida,preparar fonte usa uma copia com o substituto so se faltar o logotipo
unitários,tests/unitarios/test_relatorio.py,test_paginas_pdf,test_paginas_pdf,unitario,rápida,paginas pdf
unitários,tests/unitarios/test_relatorio.py,test_remissoes_por_ligar_ignora_codigo_comentarios_e_outros_documentos,test_remissoes_por_ligar_ignora_codigo_comentarios_e_outros_documentos,unitario,rápida,remissoes por ligar ignora codigo comentarios e outros documentos
unitários,tests/unitarios/test_relatorio.py,test_palavras_proibidas,test_palavras_proibidas,unitario,rápida,palavras proibidas
unitários,tests/unitarios/test_relatorio.py,test_citacoes_entre_parenteses_e_narrativas,test_citacoes_entre_parenteses_e_narrativas,unitario,rápida,citacoes entre parenteses e narrativas
unitários,tests/unitarios/test_relatorio.py,test_citacoes_face_a_lista_de_referencias,test_citacoes_face_a_lista_de_referencias,unitario,rápida,citacoes face a lista de referencias
unitários,tests/unitarios/test_relatorio.py,test_carateres_com_glifo_na_fonte,test_carateres_com_glifo_na_fonte[4],unitario,rápida,carateres com glifo na fonte
unitários,tests/unitarios/test_relatorio.py,test_carateres_com_glifo_na_fonte,test_carateres_com_glifo_na_fonte[12],unitario,rápida,carateres com glifo na fonte
unitários,tests/unitarios/test_relatorio.py,test_fonte_sem_cmap_falha,test_fonte_sem_cmap_falha,unitario,rápida,fonte sem cmap falha
unitários,tests/unitarios/test_relatorio.py,test_carlito_tem_os_carateres_mais_usados_se_estiver_presente,test_carlito_tem_os_carateres_mais_usados_se_estiver_presente,unitario,rápida,carlito tem os carateres mais usados se estiver presente
unitários,tests/unitarios/test_relatorio.py,test_carateres_usados_ignora_o_codigo,test_carateres_usados_ignora_o_codigo,unitario,rápida,carateres usados ignora o codigo
unitários,tests/unitarios/test_relatorio.py,test_empacotar_recusa_sem_binarios_e_nunca_leva_o_substituto,test_empacotar_recusa_sem_binarios_e_nunca_leva_o_substituto,unitario,rápida,empacotar recusa sem binarios e nunca leva o substituto
unitários,tests/unitarios/test_relatorio.py,test_compilar_documento_minimo_com_o_logotipo_substituto,test_compilar_documento_minimo_com_o_logotipo_substituto,unitario,rápida,compilar documento minimo com o logotipo substituto
unitários,tests/unitarios/test_relatorio_conversao.py,test_rotulos,test_rotulos,unitario,rápida,rotulos
unitários,tests/unitarios/test_relatorio_conversao.py,test_limpar_estado_tira_so_a_nota_a_seguir_ao_titulo,test_limpar_estado_tira_so_a_nota_a_seguir_ao_titulo,unitario,rápida,limpar estado tira so a nota a seguir ao titulo
unitários,tests/unitarios/test_relatorio_conversao.py,test_tirar_referencias_do_capitulo,test_tirar_referencias_do_capitulo,unitario,rápida,tirar referencias do capitulo
unitários,tests/unitarios/test_relatorio_conversao.py,test_bibliografia_acaba_no_primeiro_separador_e_abstract_e_obrigatorio,test_bibliografia_acaba_no_primeiro_separador_e_abstract_e_obrigatorio,unitario,rápida,bibliografia acaba no primeiro separador e abstract e obrigatorio
unitários,tests/unitarios/test_relatorio_conversao.py,test_titulos_de_capitulo_validam_a_numeracao_e_criam_rotulos,test_titulos_de_capitulo_validam_a_numeracao_e_criam_rotulos,unitario,rápida,titulos de capitulo validam a numeracao e criam rotulos
unitários,tests/unitarios/test_relatorio_conversao.py,test_titulo_do_anexo_passa_a_legenda_e_os_outros_descem_um_nivel,test_titulo_do_anexo_passa_a_legenda_e_os_outros_descem_um_nivel,unitario,rápida,titulo do anexo passa a legenda e os outros descem um nivel
unitários,tests/unitarios/test_relatorio_conversao.py,test_titulos_sem_numero_fora_dos_capitulos,test_titulos_sem_numero_fora_dos_capitulos,unitario,rápida,titulos sem numero fora dos capitulos
unitários,tests/unitarios/test_relatorio_conversao.py,test_ler_legenda,test_ler_legenda,unitario,rápida,ler legenda
unitários,tests/unitarios/test_relatorio_conversao.py,test_legenda_de_tabela_envolve_a_tabela_e_aceita_paragrafos_de_legenda_pelo_meio,test_legenda_de_tabela_envolve_a_tabela_e_aceita_paragrafos_de_legenda_pelo_meio,unitario,rápida,legenda de tabela envolve a tabela e aceita paragrafos de legenda pelo meio
unitários,tests/unitarios/test_relatorio_conversao.py,test_legendas_fora_de_ordem_ou_sem_tabela_falham,test_legendas_fora_de_ordem_ou_sem_tabela_falham,unitario,rápida,legendas fora de ordem ou sem tabela falham
unitários,tests/unitarios/test_relatorio_conversao.py,test_legenda_de_figura_le_o_caminho_e_dimensiona_a_imagem,test_legenda_de_figura_le_o_caminho_e_dimensiona_a_imagem,unitario,rápida,legenda de figura le o caminho e dimensiona a imagem
unitários,tests/unitarios/test_relatorio_conversao.py,test_dimensao_da_imagem,test_dimensao_da_imagem,unitario,rápida,dimensao da imagem
unitários,tests/unitarios/test_relatorio_conversao.py,test_remissao_simples_com_pontuacao,test_remissao_simples_com_pontuacao,unitario,rápida,remissao simples com pontuacao
unitários,tests/unitarios/test_relatorio_conversao.py,test_remissoes_no_plural_ligam_cada_numero_sem_a_palavra,test_remissoes_no_plural_ligam_cada_numero_sem_a_palavra,unitario,rápida,remissoes no plural ligam cada numero sem a palavra
unitários,tests/unitarios/test_relatorio_conversao.py,test_suplementos_proprios_e_titulos_sem_numeracao_do_typst,test_suplementos_proprios_e_titulos_sem_numeracao_do_typst,unitario,rápida,suplementos proprios e titulos sem numeracao do typst
unitários,tests/unitarios/test_relatorio_conversao.py,test_ponto_e_virgula_quando_o_typst_leria_o_seguinte_como_argumento,test_ponto_e_virgula_quando_o_typst_leria_o_seguinte_como_argumento,unitario,rápida,ponto e virgula quando o typst leria o seguinte como argumento
unitários,tests/unitarios/test_relatorio_conversao.py,test_remissao_sem_destino_fica_em_texto_e_e_registada,test_remissao_sem_destino_fica_em_texto_e_e_registada,unitario,rápida,remissao sem destino fica em texto e e registada
unitários,tests/unitarios/test_relatorio_conversao.py,test_numero_que_nao_e_remissao_fica_como_esta,test_numero_que_nao_e_remissao_fica_como_esta,unitario,rápida,numero que nao e remissao fica como esta
unitários,tests/unitarios/test_relatorio_conversao.py,test_mapear_nao_entra_no_codigo_nem_nas_ligacoes,test_mapear_nao_entra_no_codigo_nem_nas_ligacoes,unitario,rápida,mapear nao entra no codigo nem nas ligacoes
unitários,tests/unitarios/test_relatorio_conversao.py,test_indices_e_expoentes_unicode_passam_a_sub_e_super,test_indices_e_expoentes_unicode_passam_a_sub_e_super,unitario,rápida,indices e expoentes unicode passam a sub e super
unitários,tests/unitarios/test_relatorio_conversao.py,test_desembrulhar_tabelas_e_alinhar_a_esquerda,test_desembrulhar_tabelas_e_alinhar_a_esquerda,unitario,rápida,desembrulhar tabelas e alinhar a esquerda
unitários,tests/unitarios/test_relatorio_conversao.py,test_capitulo_pequeno_de_ponta_a_ponta,test_capitulo_pequeno_de_ponta_a_ponta,unitario,rápida,capitulo pequeno de ponta a ponta
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[Womens Wrap Midi Dress with Belt],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[Women's Shirt Dress With a Belt],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[Mens Boot Cut Jeans],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[Bootcut Yoga Pants],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[Women Paper Bag Waist Shorts],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[Paper-Bag Trousers],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[Scarf Neck Blouse],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[Bra Friendly Tank Top],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario,test_vestuario_com_palavra_de_acessorio_numa_expressao_de_vestuario[O-Ring Zip Hoodie],unitario,rápida,vestuario com palavra de acessorio numa expressao de vestuario
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Shirt Stays for Men],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Leather Belt],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Ankle Boots],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Dress Shoes],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Tote Bag],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Silk Scarf],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Lace Bra],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Dress Belt with Buckle],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[Ring Pop],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_acessorios_continuam_excluidos,test_acessorios_continuam_excluidos[None],unitario,rápida,acessorios continuam excluidos
unitários,tests/unitarios/test_reviews_falsos_negativos.py,test_hifen_entre_palavras_conta_como_espaco_sem_partir_t_shirt,test_hifen_entre_palavras_conta_como_espaco_sem_partir_t_shirt,unitario,rápida,hifen entre palavras conta como espaco sem partir t shirt
unitários,tests/unitarios/test_transformacoes.py,test_segunda_feira_da_semana_iso,test_segunda_feira_da_semana_iso,unitario,rápida,segunda feira da semana iso
unitários,tests/unitarios/test_transformacoes.py,test_agregado_por_semana_e_caso_vazio,test_agregado_por_semana_e_caso_vazio,unitario,rápida,agregado por semana e caso vazio
unitários,tests/unitarios/test_transformacoes.py,test_compras_duplicado_exato_fica_a_primeira_linha,test_compras_duplicado_exato_fica_a_primeira_linha,unitario,rápida,compras duplicado exato fica a primeira linha
unitários,tests/unitarios/test_transformacoes.py,test_compras_indicadores_cliente_anomalo_desconhecido_e_fora_do_periodo,test_compras_indicadores_cliente_anomalo_desconhecido_e_fora_do_periodo,unitario,rápida,compras indicadores cliente anomalo desconhecido e fora do periodo
unitários,tests/unitarios/test_transformacoes.py,test_compras_incremento_vazio,test_compras_incremento_vazio,unitario,rápida,compras incremento vazio
unitários,tests/unitarios/test_transformacoes.py,test_reposicoes_chave_repetida_soma_as_quantidades,test_reposicoes_chave_repetida_soma_as_quantidades,unitario,rápida,reposicoes chave repetida soma as quantidades
unitários,tests/unitarios/test_transformacoes.py,test_reposicoes_semana_incoerente_e_recusada,test_reposicoes_semana_incoerente_e_recusada,unitario,rápida,reposicoes semana incoerente e recusada
unitários,tests/unitarios/test_transformacoes.py,test_reposicoes_fora_do_periodo,test_reposicoes_fora_do_periodo,unitario,rápida,reposicoes fora do periodo
unitários,tests/unitarios/test_transformacoes.py,test_relatorio_negativos_e_descontos_invalidos,test_relatorio_negativos_e_descontos_invalidos,unitario,rápida,relatorio negativos e descontos invalidos
unitários,tests/unitarios/test_transformacoes.py,test_relatorio_sem_desconto_correspondente_e_recusado,test_relatorio_sem_desconto_correspondente_e_recusado,unitario,rápida,relatorio sem desconto correspondente e recusado
```.text
