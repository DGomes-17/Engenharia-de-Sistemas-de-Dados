-- =====================================================================================
-- Dashboard 6 — Qualidade dos dados e quarentena (RSD6)
-- Fontes: vistas dw.vw_qualidade_* (agregadas, sem registos nem chaves de origem) e dw.dim_atributo.
-- O utilizador do Metabase não lê ctl diretamente. Sem variáveis.
-- =====================================================================================

-- [q_por_resolver] Problemas de qualidade registados
-- descrição: Problemas distintos em quarentena (regra × fonte × chave de origem), todos tratados pelo ETL de forma automática (rejeitados, corrigidos ou sinalizados, conforme a regra).
SELECT sum(problemas) AS "Problemas registados", count(DISTINCT regra) AS "Regras com problemas"
FROM dw.vw_qualidade_quarentena;

-- [q_referencia] Data de referência do DW
-- descrição: Todas as fontes foram carregadas até esta data (exclusiva); o DW não tem dados posteriores.
SELECT min(data_referencia) AS "Data de referência" FROM dw.vw_qualidade_watermark WHERE fonte NOT LIKE 'analise.%';

-- [q_falhas] Execuções com falha (histórico)
-- descrição: Execuções do ETL e da análise que falharam (com rollback total; nenhuma deixou dados parciais).
SELECT sum(falhas) AS "Execuções com falha", sum(execucoes) AS "Execuções" FROM dw.vw_qualidade_cargas;

-- [q_quarentena] Quarentena por regra de qualidade
-- descrição: Regra, ação do ETL e número de problemas.
SELECT regra AS "Regra", descricao AS "Descrição", acao AS "Ação", fonte AS "Fonte", tabela_destino AS "Destino",
       problemas AS "Problemas", primeira_detecao::date AS "1.ª deteção", ultima_detecao::date AS "Última deteção"
FROM dw.vw_qualidade_quarentena ORDER BY problemas DESC;

-- [q_quarentena_grafico] Problemas por regra
-- descrição: Número de problemas por regra (escala logarítmica recomendada: Q01 domina).
SELECT regra || ' — ' || descricao AS "Regra", problemas AS "Problemas"
FROM dw.vw_qualidade_quarentena ORDER BY problemas DESC;

-- [q_cargas] Estado das cargas e análises
-- descrição: Última execução de cada etapa do ETL e da análise.
SELECT processo AS "Processo", etapa AS "Etapa", modo AS "Modo", estado_ultima_execucao AS "Estado",
       data_referencia AS "Data de referência", fim AS "Concluída em", duracao_s AS "Duração (s)",
       linhas_carregadas AS "Linhas carregadas", linhas_quarentena AS "Linhas em quarentena",
       execucoes AS "Execuções", falhas AS "Falhas"
FROM dw.vw_qualidade_cargas ORDER BY processo DESC, etapa;

-- [q_watermark] Watermarks por fonte
-- descrição: Última data de negócio carregada de cada fonte e etapa de análise.
SELECT fonte AS "Fonte / etapa", ultima_data_negocio AS "Última data de negócio", data_referencia AS "Data de referência"
FROM dw.vw_qualidade_watermark ORDER BY 1;

-- [q_gt] Qualidade das séries do Google Trends
-- descrição: Termos de pesquisa por tipo de atributo e qualidade da série (anotação descritiva, nunca usada como variável).
SELECT tipo AS "Tipo", coalesce(qualidade_gt, 'sem termo') AS "Qualidade", count(*) AS "Atributos"
FROM dw.dim_atributo WHERE atributo_key > 0 GROUP BY 1, 2 ORDER BY 1, 2;

-- [q_produtos] Cobertura dos produtos
-- descrição: Produtos com atributos conhecidos e origem da data de lançamento aproximada (1.ª reposição + 7 dias, ou 1.ª compra).
SELECT CASE WHEN atributos_conhecidos THEN 'com atributos' ELSE 'sem atributos (Q07)' END AS "Atributos",
       coalesce(origem_data_lancamento, 'sem lançamento') AS "Origem da data de lançamento", count(*) AS "Produtos"
FROM dw.dim_produto WHERE produto_key > 0 GROUP BY 1, 2 ORDER BY 1, 2;
