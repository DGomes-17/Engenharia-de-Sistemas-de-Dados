-- Consultas (só de leitura) que dão os números das Tabelas «Um acerto e um falso positivo» e «Talões e reposições
-- por semana» do Capítulo 1 (secção de cenários, <sec-1-cenarios>). Corridas a 2026-12-11 sobre o DW da execução final
-- de 2026-12-10 (referência 2020-02-24):
--   docker exec -i visuelle-postgres_dw-1 psql -U dw -d visuelle_dw -F'|' -A < docs/relatorio/figuras/cap1-2_casos_alerta.sql
--
-- 1. Produtos com alerta do P_M2_TALOES nos cortes de 2019, com a posição na coorte (produtos do mesmo corte com valor
--    observado) e o limiar do top-10% (percentil 90 das unidades observadas, interpolação linear, como o
--    pandas.quantile de src/analise/avaliacao_alertas.py). Verdadeiro positivo: valor_real >= p90 (128 de 387).
WITH m2 AS (
  SELECT f.produto_key, dc.data AS corte, dor.data AS origem, f.valor_previsto, f.valor_real,
         f.percentil_previsto, f.classe_alerta
  FROM dw.fact_previsao f
  JOIN dw.dim_modelo m USING (modelo_key)
  JOIN dw.dim_data dc ON dc.data_key = f.data_corte_treino_key
  JOIN dw.dim_data dor ON dor.data_key = f.data_origem_key
  WHERE m.codigo = 'P_M2_TALOES' AND f.valor_real IS NOT NULL
), m0 AS (
  SELECT f.produto_key, f.valor_previsto AS prev_m0, f.classe_alerta AS classe_m0
  FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
  WHERE m.codigo = 'P_M0' AND f.valor_real IS NOT NULL
), coorte AS (
  SELECT corte, count(*) AS n, percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_real) AS p90_real
  FROM m2 GROUP BY corte
), base AS (
  SELECT m2.*, c.n, c.p90_real, m0.prev_m0, m0.classe_m0,
         v.tal_d1_7, v.tal_d8_14, v.lojas_abastecidas, v.stock_inicial, v.data_lancamento,
         rank() OVER (PARTITION BY m2.corte ORDER BY m2.valor_real DESC) AS pos_real,
         rank() OVER (PARTITION BY m2.corte ORDER BY v.tal_d1_7 + v.tal_d8_14 DESC) AS pos_taloes,
         p.produto_id, ac.valor AS categoria, aco.valor AS cor, at.valor AS tecido
  FROM m2 JOIN coorte c USING (corte) LEFT JOIN m0 USING (produto_key)
  JOIN ml.variaveis_produto_d14 v USING (produto_key)
  JOIN dw.dim_produto p USING (produto_key)
  LEFT JOIN dw.dim_atributo ac ON ac.atributo_key = p.categoria_key
  LEFT JOIN dw.dim_atributo aco ON aco.atributo_key = p.cor_key
  LEFT JOIN dw.dim_atributo at ON at.atributo_key = p.tecido_key
)
SELECT produto_id, corte, data_lancamento, origem, categoria, cor, tecido, lojas_abastecidas, stock_inicial,
       tal_d1_7, tal_d8_14, pos_taloes, round(valor_previsto::numeric, 1) AS previsto_m2,
       round(percentil_previsto::numeric, 3) AS percentil, round(prev_m0::numeric, 1) AS previsto_m0, classe_m0,
       valor_real, pos_real, n AS n_coorte, round(p90_real::numeric, 1) AS limiar_top10,
       valor_real >= p90_real AS verdadeiro_positivo
FROM base
WHERE classe_alerta = 'aceleracao_forte'
ORDER BY corte, pos_real;

-- 2. Talões (sem clientes anómalos) e reposições por semana desde o lançamento dos dois casos escolhidos.
--    sem = 0 é a semana 1 do relatório (dias 1 a 7); sem 2 a 11 são o alvo (dias 14 a 83); sem = -1 é a semana antes.
WITH p AS (
  SELECT v.produto_key, v.data_lancamento::date AS lanc, v.data_origem::date AS orig
  FROM ml.variaveis_produto_d14 v
  WHERE v.produto_key IN (SELECT produto_key FROM dw.dim_produto WHERE produto_id IN (3929, 5116))
), c AS (
  SELECT p.produto_key, floor((d.data - p.lanc) / 7)::int AS sem, sum(f.unidades_fidelizadas) AS u
  FROM dw.fact_compra f JOIN dw.dim_data d USING (data_key) JOIN p USING (produto_key)
  WHERE NOT f.cliente_anomalo AND d.data >= p.lanc AND d.data < p.orig + 70
  GROUP BY 1, 2
), r AS (
  SELECT p.produto_key, floor((d.data - p.lanc) / 7)::int AS sem, sum(f.unidades_repostas) AS rep
  FROM dw.fact_reposicao f JOIN dw.dim_data d USING (data_key) JOIN p USING (produto_key)
  WHERE d.data >= p.lanc - 14 AND d.data < p.orig + 70
  GROUP BY 1, 2
)
SELECT pr.produto_id, s.sem, coalesce(c.u, 0) AS taloes, coalesce(r.rep, 0) AS repostas
FROM p JOIN dw.dim_produto pr USING (produto_key)
CROSS JOIN generate_series(-1, 11) AS s(sem)
LEFT JOIN c ON c.produto_key = p.produto_key AND c.sem = s.sem
LEFT JOIN r ON r.produto_key = p.produto_key AND r.sem = s.sem
ORDER BY 1, 2;
