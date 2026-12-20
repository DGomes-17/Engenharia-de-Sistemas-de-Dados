-- Consultas (só de leitura) que dão os números do viés da deteção precoce no Capítulo 7: a coluna «Viés» da Tabela
-- «Deteção precoce: médias dos 4 cortes de 2019» (<tab-7-5>, os mesmos valores do cartão «Deteção precoce (nível
-- produto)» do dashboard 4, <fig-7-6>) e os dois pontos que a seguem. Corridas a 2026-12-15 sobre o DW da execução
-- final de 2026-12-10 (referência 2020-02-24):
--   docker exec -i visuelle-postgres_dw-1 psql -U dw -d visuelle_dw -F'|' -A < docs/relatorio/figuras/cap7_vies_deteccao.sql
--
-- 1. Viés por modelo, média dos 4 cortes de 2019 (vista dw.vw_avaliacao_modelo, nível produto; 1 885 produtos com
--    valor real). viés = (Σŷ − Σy) / Σy em cada corte. Resultado: ingénuo −0,443; M0 −0,014; M1 −0,057; M2 −0,044;
--    M3 −0,058.
SELECT modelo_codigo, n, n_cortes, vies, wape, spearman, prec_top10
FROM dw.vw_avaliacao_modelo
WHERE nivel = 'produto'
ORDER BY modelo_codigo;

-- 2. Viés por corte (a média dos 4 dá o valor da consulta 1). No M2: +0,180 em janeiro, −0,150 em abril, −0,196 em
--    julho e −0,009 em outubro.
SELECT m.codigo AS modelo_codigo, c.data AS data_corte, count(*) AS n,
       (sum(f.valor_previsto) - sum(f.valor_real)) / sum(f.valor_real) AS vies
FROM dw.fact_previsao f
JOIN dw.dim_modelo m USING (modelo_key)
JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
WHERE m.nivel = 'produto' AND f.valor_real IS NOT NULL
GROUP BY m.codigo, c.data
ORDER BY m.codigo, c.data;

-- 3. Nível das coortes de teste de 2019 face ao treino (medida descritiva, feita nesta revisão; não é um modelo do
--    sistema). Treino e teste como em src/analise/deteccao_precoce.py (treino_e_teste): treino = alvo conhecido e
--    data_fim_alvo < corte; teste = lançados em [corte, corte + 3 meses), aqui só os com alvo conhecido. Para cada
--    produto de teste, duas previsões a partir do treino da mesma categoria (média global se a categoria não tem
--    produtos no treino, como em _codificar):
--      media_unidades = média aritmética das unidades;
--      ingenuo        = expm1(média de log1p(unidades)), que é o P_INGENUO_CAT (a consulta 4 confirma-o).
--    O viés da media_unidades mede a diferença de nível da coorte dentro da categoria: +0,109 em janeiro (a coorte
--    vendeu menos do que o treino), −0,382, −0,182 e −0,227 nos outros cortes (vendeu mais). Na linha «media_4_cortes»:
--    viés −0,170 e WAPE 0,538 com a media_unidades; viés −0,443 e WAPE 0,602 com o ingénuo.
WITH cortes(data_corte) AS (
  VALUES (date '2019-01-01'), (date '2019-04-01'), (date '2019-07-01'), (date '2019-10-01')
), treino AS (
  SELECT c.data_corte, v.categoria_key, v.alvo_d14_d84::float8 AS y
  FROM cortes c
  JOIN ml.variaveis_produto_d14 v ON v.alvo_d14_d84 IS NOT NULL AND v.data_fim_alvo < c.data_corte
), global AS (
  SELECT data_corte, count(*) AS n_treino, avg(ln(1 + y)) AS media_log, avg(y) AS media_unid
  FROM treino GROUP BY data_corte
), por_categoria AS (
  SELECT data_corte, categoria_key, avg(ln(1 + y)) AS media_log, avg(y) AS media_unid
  FROM treino GROUP BY data_corte, categoria_key
), teste AS (
  SELECT c.data_corte, v.produto_key, v.categoria_key, v.alvo_d14_d84::float8 AS y
  FROM cortes c
  JOIN ml.variaveis_produto_d14 v
    ON v.data_lancamento >= c.data_corte AND v.data_lancamento < c.data_corte + interval '3 months'
   AND v.alvo_d14_d84 IS NOT NULL
), previsoes AS (
  SELECT t.data_corte, t.produto_key, t.y, g.n_treino,
         coalesce(k.media_unid, g.media_unid) AS prev_media_unidades,
         exp(coalesce(k.media_log, g.media_log)) - 1 AS prev_ingenuo
  FROM teste t
  JOIN global g USING (data_corte)
  LEFT JOIN por_categoria k USING (data_corte, categoria_key)
), por_corte AS (
  SELECT data_corte::text AS corte, n_treino, count(*) AS n_teste,
         (sum(prev_media_unidades) - sum(y)) / sum(y) AS vies_media_unidades,
         sum(abs(prev_media_unidades - y)) / sum(y) AS wape_media_unidades,
         (sum(prev_ingenuo) - sum(y)) / sum(y) AS vies_ingenuo,
         sum(abs(prev_ingenuo - y)) / sum(y) AS wape_ingenuo
  FROM previsoes GROUP BY data_corte, n_treino
)
SELECT * FROM por_corte
UNION ALL
SELECT 'media_4_cortes', NULL, sum(n_teste), avg(vies_media_unidades), avg(wape_media_unidades), avg(vies_ingenuo),
       avg(wape_ingenuo)
FROM por_corte
ORDER BY 1;

-- 4. Verificação: o ingenuo da consulta 3 é o P_INGENUO_CAT de dw.fact_previsao (diferença máxima em unidades).
WITH cortes(data_corte) AS (
  VALUES (date '2019-01-01'), (date '2019-04-01'), (date '2019-07-01'), (date '2019-10-01')
), treino AS (
  SELECT c.data_corte, v.categoria_key, ln(1 + v.alvo_d14_d84::float8) AS ly
  FROM cortes c
  JOIN ml.variaveis_produto_d14 v ON v.alvo_d14_d84 IS NOT NULL AND v.data_fim_alvo < c.data_corte
), global AS (
  SELECT data_corte, avg(ly) AS media_log FROM treino GROUP BY data_corte
), por_categoria AS (
  SELECT data_corte, categoria_key, avg(ly) AS media_log FROM treino GROUP BY data_corte, categoria_key
), oficial AS (
  SELECT f.produto_key, c.data AS data_corte, f.valor_previsto
  FROM dw.fact_previsao f
  JOIN dw.dim_modelo m USING (modelo_key)
  JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
  WHERE m.codigo = 'P_INGENUO_CAT' AND f.valor_real IS NOT NULL
)
SELECT count(*) AS n, max(abs(o.valor_previsto - (exp(coalesce(k.media_log, g.media_log)) - 1))) AS dif_maxima
FROM oficial o
JOIN ml.variaveis_produto_d14 v USING (produto_key)
JOIN global g USING (data_corte)
LEFT JOIN por_categoria k ON k.data_corte = o.data_corte AND k.categoria_key = v.categoria_key;
