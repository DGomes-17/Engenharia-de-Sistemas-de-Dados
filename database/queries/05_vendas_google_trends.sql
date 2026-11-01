-- =====================================================================================
-- Dashboard 5 — Vendas e interesse de pesquisa (Google Trends) — comparação DESCRITIVA (RSD5)
-- O Google Trends NÃO demonstrou utilidade preditiva (análise exploratória; Fase 5: M1/M3; Fase 6: A_GT,
-- A_MOMENTUM_GT). É um índice relativo 0–100 por termo, não comparável entre termos, até 2019-12-16.
-- Talões (clientes fidelizados) e relatório de vendas (subconjunto selecionado) aparecem SEPARADOS e nunca somados.
-- Variáveis: {{atributo}} ("tipo · valor", obrigatória), {{desde}}, {{ate}}.
-- =====================================================================================

-- [g_comparacao] Intensidade dos talões e interesse de pesquisa (eixos separados)
-- descrição: Intensidade = unidades dos talões por par ativo (fact_tendencia_atributo); índice do Google Trends (0–100, relativo ao próprio termo). Descritivo: a correlação visual não implica capacidade de previsão.
SELECT d.data AS "Semana", round(t.intensidade::numeric, 3) AS "Intensidade (talões)",
       g.indice_interesse AS "Índice Google Trends"
FROM dw.dim_atributo a
JOIN dw.fact_interesse_pesquisa g ON g.atributo_key = a.atributo_key
JOIN dw.dim_data d ON d.data_key = g.data_key
LEFT JOIN dw.fact_tendencia_atributo t ON t.atributo_key = a.atributo_key AND t.data_key = g.data_key
WHERE a.tipo || ' · ' || a.valor = {{atributo}} AND d.data >= DATE '2016-12-05'
  [[AND d.data >= {{desde}}]] [[AND d.data <= {{ate}}]]
ORDER BY 1;

-- [g_taloes] Talões de clientes fidelizados: unidades por semana
-- descrição: Todas as compras registadas com cartão de cliente (sem os 3 clientes anómalos). Não é o total de vendas da empresa.
SELECT semana AS "Semana", unidades_fidelizadas AS "Unidades (talões)"
FROM dw.vw_taloes_semanais_atributo
WHERE tipo = split_part({{atributo}}, ' · ', 1) AND atributo = split_part({{atributo}}, ' · ', 2)   -- filtro que chega aos índices
  [[AND semana >= {{desde}}]] [[AND semana <= {{ate}}]]
ORDER BY 1;

-- [g_relatorio] Relatório de vendas: unidades por semana
-- descrição: Relatório das 12 semanas após o lançamento, só para os pares produto×loja selecionados (negativos a 0). Fonte diferente dos talões: não somar.
SELECT semana AS "Semana", unidades_reportadas_validas AS "Unidades (relatório)", pares_reportados AS "Pares reportados"
FROM dw.vw_relatorio_semanal_atributo
WHERE tipo = split_part({{atributo}}, ' · ', 1) AND atributo = split_part({{atributo}}, ' · ', 2)   -- filtro que chega aos índices
  [[AND semana >= {{desde}}]] [[AND semana <= {{ate}}]]
ORDER BY 1;

-- [g_correlacao] Correlação descritiva no período (não preditiva)
-- descrição: Correlação de Pearson, na mesma semana, entre a intensidade dos talões e o índice do Google Trends. Mede só associação contemporânea; não é uma avaliação preditiva.
SELECT round(corr(t.intensidade, g.indice_interesse)::numeric, 2) AS "Correlação (mesma semana)", count(*) AS "Semanas"
FROM dw.dim_atributo a
JOIN dw.fact_interesse_pesquisa g ON g.atributo_key = a.atributo_key
JOIN dw.fact_tendencia_atributo t ON t.atributo_key = a.atributo_key AND t.data_key = g.data_key
JOIN dw.dim_data d ON d.data_key = g.data_key
WHERE a.tipo || ' · ' || a.valor = {{atributo}} AND t.intensidade IS NOT NULL AND g.indice_interesse IS NOT NULL
  [[AND d.data >= {{desde}}]] [[AND d.data <= {{ate}}]];

-- [g_termo] Termo de pesquisa e qualidade da série
-- descrição: Termo usado no Google Trends, qualidade da série (válida, esparsa com > 50% de zeros, ou em falta) e semanas disponíveis.
SELECT a.termo_pesquisa AS "Termo de pesquisa", coalesce(a.qualidade_gt, 'sem série') AS "Qualidade da série",
       count(g.indice_interesse) AS "Semanas com índice", count(*) FILTER (WHERE g.valor_em_falta) AS "Semanas em falta",
       min(d.data) AS "Primeira semana", max(d.data) AS "Última semana"
FROM dw.dim_atributo a LEFT JOIN dw.fact_interesse_pesquisa g ON g.atributo_key = a.atributo_key
LEFT JOIN dw.dim_data d ON d.data_key = g.data_key
WHERE a.tipo || ' · ' || a.valor = {{atributo}}
GROUP BY 1, 2;
