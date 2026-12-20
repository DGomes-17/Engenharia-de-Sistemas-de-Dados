// Gerado por docs/relatorio/anexos/gerar_anexo_i.py: não editar à mão (ADR-0022).
#let inventario = (data: "2026-12-19", commit: "fe2534d", init-vazios: 8, ficheiros-teste: 57, ficheiros-teste-unitarios: 31)
#let lista-codigo = ```csv
grupo,caminho,linhas,cartoes,funcao
sql,database/sources/origem_schema.sql,113,,esquema da base de origem (sistema operacional simulado): tabelas e chaves primárias
sql,database/sources/origem_indices.sql,42,,"chaves estrangeiras e índices da origem, aplicados depois da carga em massa"
sql,database/dw/01_esquemas.sql,22,,"esquemas (camadas) do DW: `raw`, `stg`, `dw`, `ml`, `ctl`"
sql,database/dw/02_ctl.sql,97,,"controlo de execuções, _watermarks_, quarentena e catálogo das regras de qualidade"
sql,database/dw/03_raw.sql,35,,aterragem (`raw`) das extrações para as dimensões
sql,database/dw/04_stg.sql,21,,preparação transitória (`stg`) das dimensões
sql,database/dw/05_dimensoes.sql,121,,as 5 dimensões e os membros especiais
sql,database/dw/06_factos_internos.sql,308,,"factos internos (talões, reposições, relatório de vendas), com `raw` e `stg`"
sql,database/dw/07_google_trends.sql,89,,"fonte externa Google Trends (`raw`, `stg`, facto, registo do ficheiro externo)"
sql,database/dw/08_factos_analiticos.sql,92,,"factos analíticos: `fact_tendencia_atributo`, `fact_previsao`"
sql,database/dw/09_ml.sql,91,,camada analítica `ml` (tabelas regeneráveis)
sql,database/dw/10_vistas.sql,99,,vista de avaliação dos modelos e tabela de comparação com IC
sql,database/dw/11_vistas_bi.sql,118,,vistas para os dashboards (acesso do Metabase)
sql,database/dw/12_reviews.sql,127,,"reviews (Fase 9): regras Q11–Q13, `raw`, `stg`, `fact_opiniao_atributo`, vista e `ml.comparacao_reviews`"
sql,database/dw/13_avaliacao_alertas.sql,60,,"avaliação dos alertas (D-03): antecedência, curva de espera e persistência"
sql,database/dw/14_metricas_smape_rmse.sql,114,,sMAPE e RMSE nas tabelas de avaliação e nas vistas (D-09)
sql,database/dw/15_vista_loja_semana.sql,70,,vista agregada loja × semana para o planeamento e a reposição (D-12)
sql,database/dw/16_robustez_e_correcoes.sql,95,,robustez da deteção precoce (`ml.robustez_*`) e comentários corrigidos (auditoria final)
sql,database/dw/17_comentario_google_trends.sql,14,,comentário corrigido da escala do Google Trends (verificação final)
sql,database/dw/18_operacao_monitorizacao_e_lojas.sql,174,,operação e monitorização (ADR-0025): vistas das execuções a rever (RO7) e da monitorização dos modelos (RM7); `dw.vw_loja_semana` com os produtos vendidos em alerta
consultas,database/queries/01_tendencias_atributo.sql,80,8,"1 --- tendências por categoria, cor e tecido (RSD1)"
consultas,database/queries/02_deteccao_precoce.sql,133,10,2 --- deteção precoce: produtos promissores (RSD2)
consultas,database/queries/03_previsoes_vs_observado.sql,66,6,3 --- previsões versus valores observados (RSD3)
consultas,database/queries/04_avaliacao_modelos.sql,86,6,4 --- avaliação e comparação dos modelos (RSD4)
consultas,database/queries/05_vendas_google_trends.sql,55,5,"5 --- vendas e interesse de pesquisa, comparação descritiva (RSD5)"
consultas,database/queries/06_qualidade_dados.sql,63,10,6 --- qualidade dos dados e quarentena (RSD6)
consultas,database/queries/07_lojas.sql,46,4,"7 --- planeamento e reposição por loja (RSD7, D-12)"
python,src/agendamento.py,243,,"agendamento semanal dos micro-lotes e aviso de execuções a rever (RO7, ADR-0025)"
python,src/analise/artefactos.py,212,,artefacto do modelo de deteção precoce treinado no corte operacional (RM9)
python,src/analise/avaliacao.py,79,,avaliação emparelhada e intervalos de confiança
python,src/analise/avaliacao_alertas.py,164,,antecedência da deteção e persistência dos alertas (D-03)
python,src/analise/catalogo_modelos.py,47,,catálogo dos modelos (fonte de `dim_modelo`)
python,src/analise/deteccao_precoce.py,242,,"modelos de deteção precoce, origem móvel e métricas"
python,src/analise/experiencia_atributo_2018.py,177,,"experiência isolada: previsão por atributo nas origens do 2.º semestre de 2018 (P-09, E24)"
python,src/analise/experiencia_descritivas.py,867,,"análises descritivas do M2 e das séries por atributo, só de leitura (P-14 a P-18, E52)"
python,src/analise/experiencia_empresa_d14.py,350,,"experiência isolada: o M2 contra a decisão revelada da empresa (P-10, E25)"
python,src/analise/experiencia_intervalos.py,342,,"experiência isolada: intervalos de previsão empíricos do M2, com cobertura medida (P-12, E34)"
python,src/analise/experiencia_limiares.py,534,,"experiência descritiva: curva de limiares dos alertas no produto e no atributo (P-11, E33)"
python,src/analise/experiencia_monitorizacao.py,465,,"experiência: monitorização retrospetiva da deriva dos modelos por atributo (P-08, RM7)"
python,src/analise/experiencia_reviews.py,128,,experiência isolada: valor preditivo das reviews (Fase 9)
python,src/analise/experiencia_robustez.py,376,,"experiência isolada de robustez da deteção (cortes de 2018, IC, leituras pré-registadas)"
python,src/analise/extracao.py,54,,leitura dos dados de entrada das análises
python,src/analise/indicadores.py,137,,indicadores de tendência por atributo e semana
python,src/analise/painel.py,169,,painel par × semana e agregados por atributo
python,src/analise/previsao.py,213,,previsão da procura por atributo
python,src/analise/variaveis.py,141,,variáveis de deteção precoce conhecidas em D+14
python,src/analise/viabilidade.py,113,,viabilidade em unidades contáveis: as contas do cap. 2 sobre os CSV do Anexo G
python,src/bootstrap/configurar_leitura_origem.py,102,,"papel só de leitura na origem relacional, idempotente (E51)"
python,src/bootstrap/configurar_metabase.py,97,,papel só de leitura e base de metadados do Metabase
python,src/bootstrap/configurar_mongo.py,64,,"utilizadores, coleções e índices do MongoDB das reviews (Fase 9)"
python,src/bootstrap/criar_dw.py,262,,criação ou atualização da estrutura do DW (recusa scripts já aplicados que mudaram)
python,src/bootstrap/importar_origem.py,356,,criação e povoamento da origem a partir dos 4 CSV internos
python,src/bootstrap/importar_reviews.py,234,,"carga das reviews no MongoDB, com manifesto e janela do Visuelle (Fase 9)"
python,src/config.py,210,,configuração central (`.env` e variáveis de ambiente)
python,src/etl/extratores/extract_gtrends.py,105,,"extração do Google Trends, com cópia datada"
python,src/etl/extratores/extract_origem.py,139,,extração da origem (só leitura)
python,src/etl/extratores/extract_raw.py,159,,"extração a partir da camada `raw` de um DW, para reprocessar sem a origem nem o MongoDB, com a lista de supressão (E50)"
python,src/etl/extratores/extract_reviews.py,139,,extração das reviews a partir do MongoDB (Fase 9)
python,src/etl/loaders/loader.py,270,,"carga no DW (`COPY`, inserção idempotente)"
python,src/etl/transforms/transform_compras.py,55,,transformação dos talões
python,src/etl/transforms/transform_dimensoes.py,123,,transformações das dimensões
python,src/etl/transforms/transform_gtrends.py,72,,transformação do Google Trends
python,src/etl/transforms/transform_relatorio.py,47,,transformação do relatório de vendas
python,src/etl/transforms/transform_reposicoes.py,52,,transformação das reposições
python,src/etl/transforms/transform_reviews.py,121,,"filtro de vestuário, correspondência de atributos e agregação das reviews (Fase 9)"
python,src/etl/transforms/validacoes.py,78,,regras de qualidade (catálogo `ctl.regra_qualidade`)
python,src/main_analise.py,294,,"orquestrador da análise: tendências, deteção, sensibilidade, previsão"
python,src/main_etl.py,658,,"orquestrador do ETL: etapas, modos, transações por fonte, retoma"
python,src/main_microlotes.py,337,,"micro-lotes semanais numa base de demonstração (Fase 10, D-02)"
python,src/metabase/__init__.py,63,,"configuração partilhada do Metabase, com os objetos que o papel só de leitura vê"
python,src/metabase/consultas.py,84,,leitura e execução das consultas fora do Metabase (testes)
python,src/metabase/dashboards.py,375,,especificação dos 7 dashboards e dos perfis (D-12)
python,src/metabase/provisionar.py,497,,provisionamento do Metabase pela API REST
python,src/reviews/__init__.py,93,,"configuração do MongoDB das reviews: ligação, utilizadores e janela (Fase 9)"
python,src/utils/antes_do_commit.py,156,,"verificação do _hook_ de pré-commit: tamanho, caminhos de dados, `.env`, caminho da pasta pessoal e testes unitários (D-08)"
python,src/utils/bd.py,34,,ligações às bases
python,src/utils/controlo.py,101,,controlo das execuções e _watermarks_
python,src/utils/copias.py,573,,"cópias de segurança lógicas das bases, com teste de restauro (RM8, ADR-0024)"
python,src/utils/eliminar_titular.py,322,,"eliminação de um titular por identificador, em todas as camadas que o guardam (RC8, parte técnica)"
python,src/utils/integridade.py,80,,integridade dos CSV (manifesto SHA-256)
python,src/utils/quarentena.py,73,,registo na quarentena
python,src/utils/relatorio.py,742,,"compilar, verificar e empacotar o relatório em Typst (ADR-0022)"
python,src/utils/relatorio_conversao.py,682,,conversão única do relatório de Markdown para Typst (ADR-0022)
python,src/utils/supressao.py,94,,"lista de supressão dos titulares eliminados, aplicada na reimportação e na extração (RC8)"
python,src/utils/verificar_fase4.py,178,,verificação só de leitura da Fase 4
python,src/utils/verificar_fase5.py,133,,verificação só de leitura da Fase 5
python,src/utils/verificar_fase6.py,117,,verificação só de leitura da Fase 6
python,src/utils/verificar_fase7.py,129,,verificação só de leitura da Fase 7
python,src/utils/verificar_fase9.py,315,,verificação só de leitura da Fase 9 e amostra para validação
python,src/utils/verificar_reprocessamento.py,313,,"reprocessamento a partir da `raw` numa base temporária, comparado com o DW (E50)"
```.text
