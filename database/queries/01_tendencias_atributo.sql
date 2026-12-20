-- =====================================================================================
-- Dashboard 1 — Tendências por categoria, cor e tecido (RSD1)
-- Fonte: dw.fact_tendencia_atributo (Fase 5): só talões de clientes fidelizados, pares ativos (≥ 30 pares).
-- Variáveis do Metabase: {{tipo}} (obrigatória), {{atributo}} ("tipo · valor", opcional), {{desde}}, {{ate}}.
-- Formato: cada cartão começa por "-- [chave] Título"; "-- descrição:" é opcional. Lido por src/metabase.
-- =====================================================================================

-- [t_ultima_semana] Última semana com dados
-- descrição: Semana mais recente completa no DW (referência 2020-02-24). Não há dados posteriores.
SELECT max(d.data) AS "Última semana"
FROM dw.fact_tendencia_atributo t JOIN dw.dim_data d USING (data_key);

-- [t_atributos_cobertos] Atributos com cobertura na última semana
-- descrição: Atributos do tipo escolhido com pelo menos 30 pares ativos na última semana (intensidade calculável).
SELECT count(*) FILTER (WHERE t.cobertura_suficiente) AS "Atributos com cobertura", count(*) AS "Atributos com dados"
FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
WHERE a.tipo = {{tipo}}
  AND d.data = (SELECT max(d2.data) FROM dw.fact_tendencia_atributo t2 JOIN dw.dim_data d2 USING (data_key));

-- [t_alertas_subida] Subidas anómalas no período
-- descrição: Semanas × atributos com z-score robusto ≥ 3 (crescimento homólogo face às 52 semanas anteriores).
SELECT count(*) AS "Subidas anómalas"
FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
WHERE a.tipo = {{tipo}} AND t.alerta = 'subida_anomala'
  [[AND a.tipo || ' · ' || a.valor = {{atributo}}]] [[AND d.data >= {{desde}}]] [[AND d.data <= {{ate}}]];

-- [t_alertas_queda] Quedas anómalas no período
-- descrição: Semanas × atributos com z-score robusto ≤ −3.
SELECT count(*) AS "Quedas anómalas"
FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
WHERE a.tipo = {{tipo}} AND t.alerta = 'queda_anomala'
  [[AND a.tipo || ' · ' || a.valor = {{atributo}}]] [[AND d.data >= {{desde}}]] [[AND d.data <= {{ate}}]];

-- [t_intensidade] Intensidade semanal (unidades por par ativo)
-- descrição: Unidades dos talões de clientes fidelizados ÷ pares produto×loja ativos. Sem atributo escolhido, mostra os 6 atributos com mais unidades no período.
WITH base AS (
    SELECT a.tipo || ' · ' || a.valor AS atributo, d.data AS semana, t.intensidade, t.unidades_fidelizadas_ativas
    FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
    WHERE a.tipo = {{tipo}} [[AND d.data >= {{desde}}]] [[AND d.data <= {{ate}}]]
), ordem AS (
    SELECT atributo, row_number() OVER (ORDER BY sum(unidades_fidelizadas_ativas) DESC) AS posicao
    FROM base GROUP BY atributo
)
SELECT b.semana AS "Semana", b.atributo AS "Atributo", round(b.intensidade::numeric, 3) AS "Intensidade"
FROM base b JOIN ordem o USING (atributo)
WHERE b.intensidade IS NOT NULL AND (o.posicao <= 6 [[OR b.atributo = {{atributo}}]])
  [[AND b.atributo = {{atributo}}]]
ORDER BY 1, 2;

-- [t_crescimento] Crescimento homólogo e momentum (escala log)
-- descrição: Crescimento homólogo = log(intensidade + 0,05) face à mesma semana do ano anterior; momentum = log(talões dos últimos 14 dias de todos os pares do atributo ÷ média de pares ativos + 0,05) menos o mesmo valor um ano antes (o numerador inclui pares fora da janela ativa: limitação metodológica). Média do tipo, ou do atributo escolhido.
SELECT d.data AS "Semana",
       round(avg(t.crescimento_homologo)::numeric, 3) AS "Crescimento homólogo",
       round(avg(t.momentum_14d)::numeric, 3) AS "Momentum 14 dias"
FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
WHERE a.tipo = {{tipo}} AND t.crescimento_homologo IS NOT NULL
  [[AND a.tipo || ' · ' || a.valor = {{atributo}}]] [[AND d.data >= {{desde}}]] [[AND d.data <= {{ate}}]]
GROUP BY 1 ORDER BY 1;

-- [t_ranking] Atributos na última semana (ordenados pelo alerta)
-- descrição: Situação de cada atributo do tipo escolhido na semana mais recente. Primeiro os atributos em alerta (z-score robusto ≥ 3 ou ≤ −3), depois o maior |z| e depois o crescimento homólogo. Não ordena pelo momentum, que no fim da série pode ficar inflacionado (ver o texto acima).
SELECT a.valor AS "Atributo", t.pares_ativos AS "Pares ativos", t.unidades_fidelizadas_ativas AS "Unidades (talões)",
       round(t.intensidade::numeric, 3) AS "Intensidade", round(t.crescimento_homologo::numeric, 3) AS "Crescimento homólogo",
       round(t.momentum_14d::numeric, 3) AS "Momentum 14 dias", round(t.aceleracao_7d::numeric, 3) AS "Aceleração 7 dias",
       round(t.zscore_anomalia::numeric, 2) AS "Z-score", CASE t.alerta WHEN 'subida_anomala' THEN 'Subida anómala' WHEN 'queda_anomala' THEN 'Queda anómala' WHEN 'normal' THEN 'Normal' ELSE 'Sem histórico' END AS "Alerta"
FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
WHERE a.tipo = {{tipo}} AND t.cobertura_suficiente
  AND d.data = (SELECT max(d2.data) FROM dw.fact_tendencia_atributo t2 JOIN dw.dim_data d2 USING (data_key))
ORDER BY (t.alerta IN ('subida_anomala', 'queda_anomala')) DESC NULLS LAST, abs(t.zscore_anomalia) DESC NULLS LAST,
         t.crescimento_homologo DESC NULLS LAST;

-- [t_anomalias] Semanas com tendência anómala
-- descrição: Todas as semanas com subida ou queda anómala no período e tipo escolhidos (mais recentes primeiro).
SELECT d.data AS "Semana", a.valor AS "Atributo", CASE t.alerta WHEN 'subida_anomala' THEN 'Subida anómala' WHEN 'queda_anomala' THEN 'Queda anómala' WHEN 'normal' THEN 'Normal' ELSE 'Sem histórico' END AS "Alerta", round(t.zscore_anomalia::numeric, 2) AS "Z-score",
       round(t.intensidade::numeric, 3) AS "Intensidade", round(t.crescimento_homologo::numeric, 3) AS "Crescimento homólogo",
       t.pares_ativos AS "Pares ativos"
FROM dw.fact_tendencia_atributo t JOIN dw.dim_atributo a USING (atributo_key) JOIN dw.dim_data d USING (data_key)
WHERE a.tipo = {{tipo}} AND t.alerta IN ('subida_anomala', 'queda_anomala')
  [[AND a.tipo || ' · ' || a.valor = {{atributo}}]] [[AND d.data >= {{desde}}]] [[AND d.data <= {{ate}}]]
ORDER BY d.data DESC, abs(t.zscore_anomalia) DESC;
