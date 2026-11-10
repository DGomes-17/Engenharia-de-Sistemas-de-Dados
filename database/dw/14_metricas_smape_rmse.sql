-- =====================================================================================
-- visuelle_dw — decisão D-09 (ADR-0011): sMAPE e RMSE na avaliação dos modelos
--
-- As duas métricas ficam na escala ORIGINAL, como o WAPE e o viés: unidades fidelizadas D+14..D+83 no nível
-- produto e intensidade (exp(ŷ) − 0,05, truncada em 0) no nível atributo. O MAE e o MASE do nível atributo
-- continuam na escala log(intensidade + 0,05).
--   sMAPE = média de 2|ŷ − y| / (|y| + |ŷ|), entre 0 e 2; um termo com y = ŷ = 0 vale 0 (previsão exata)
--   RMSE  = raiz da média de (ŷ − y)², nas unidades da série; só se compara entre modelos nas mesmas linhas
-- Calculadas em Python (src/analise/deteccao_precoce.py: smape, rmse) e aqui em SQL; os testes da Fase 6
-- confirmam que as duas dão o mesmo.
--
-- Este ficheiro acrescenta colunas às tabelas ml (criadas em 09, 10 e 12) e REDEFINE as vistas
-- dw.vw_avaliacao_modelo (10_vistas.sql) e dw.vw_comparacao_modelos (11_vistas_bi.sql), com as colunas novas
-- no fim: CREATE OR REPLACE VIEW só admite acrescentar colunas, e os cartões do Metabase leem por posição.
-- Aplicado por src/bootstrap/criar_dw.py (criação nova ou --atualizar). Não toca na origem.
-- =====================================================================================

ALTER TABLE ml.avaliacao_deteccao
    ADD COLUMN IF NOT EXISTS smape double precision,
    ADD COLUMN IF NOT EXISTS rmse  double precision;
ALTER TABLE ml.comparacao_atributo
    ADD COLUMN IF NOT EXISTS smape double precision,
    ADD COLUMN IF NOT EXISTS rmse  double precision;
ALTER TABLE ml.comparacao_reviews
    ADD COLUMN IF NOT EXISTS smape double precision,
    ADD COLUMN IF NOT EXISTS rmse  double precision;

COMMENT ON COLUMN ml.avaliacao_deteccao.smape IS 'sMAPE (0 a 2) nas unidades fidelizadas D+14..D+83 (D-09)';
COMMENT ON COLUMN ml.avaliacao_deteccao.rmse IS 'RMSE em unidades fidelizadas D+14..D+83 (D-09)';
COMMENT ON COLUMN ml.comparacao_atributo.smape IS 'sMAPE (0 a 2) na escala da intensidade (D-09)';
COMMENT ON COLUMN ml.comparacao_atributo.rmse IS 'RMSE na escala da intensidade; comparar só nas mesmas linhas (D-09)';

CREATE OR REPLACE VIEW dw.vw_avaliacao_modelo AS
WITH base AS (
    SELECT m.codigo, m.nivel, f.horizonte_semanas AS horizonte, f.atributo_key, f.produto_key,
           o.data AS data_origem, c.data AS data_corte, f.valor_previsto, f.valor_real
    FROM dw.fact_previsao f
    JOIN dw.dim_modelo m ON m.modelo_key = f.modelo_key
    JOIN dw.dim_data o ON o.data_key = f.data_origem_key
    JOIN dw.dim_data c ON c.data_key = f.data_corte_treino_key
    WHERE f.valor_real IS NOT NULL
),
-- ------------------------------------------------------------- nível produto (por corte)
prod AS (
    SELECT b.*,
           -- postos médios (empates como no scipy.stats.spearmanr)
           rank() OVER (PARTITION BY codigo, data_corte ORDER BY valor_real)
             + (count(*) OVER (PARTITION BY codigo, data_corte, valor_real) - 1) / 2.0 AS posto_real,
           rank() OVER (PARTITION BY codigo, data_corte ORDER BY valor_previsto)
             + (count(*) OVER (PARTITION BY codigo, data_corte, valor_previsto) - 1) / 2.0 AS posto_previsto
    FROM base b WHERE nivel = 'produto'
),
quantis AS (
    SELECT codigo, data_corte,
           percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_real) AS q_real,
           percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_previsto) AS q_previsto
    FROM prod GROUP BY 1, 2
),
prod_corte AS (
    SELECT p.codigo, p.horizonte, p.data_corte, count(*) AS n,
           sum(abs(p.valor_previsto - p.valor_real)) / sum(p.valor_real) AS wape,
           (sum(p.valor_previsto) - sum(p.valor_real)) / sum(p.valor_real) AS vies,
           corr(p.posto_previsto, p.posto_real) AS spearman,
           count(*) FILTER (WHERE p.valor_real >= q.q_real AND p.valor_previsto >= q.q_previsto)::float
             / nullif(count(*) FILTER (WHERE p.valor_previsto >= q.q_previsto), 0) AS prec_top10,
           avg(CASE WHEN abs(p.valor_real) + abs(p.valor_previsto) = 0 THEN 0
                    ELSE 2 * abs(p.valor_previsto - p.valor_real) / (abs(p.valor_real) + abs(p.valor_previsto)) END) AS smape,
           sqrt(avg((p.valor_previsto - p.valor_real) ^ 2)) AS rmse
    FROM prod p JOIN quantis q USING (codigo, data_corte)
    GROUP BY 1, 2, 3
),
-- ------------------------------------------------------------- nível atributo
atr AS (
    SELECT b.*,
           CASE WHEN b.data_origem <= DATE '2019-12-16' THEN '2019' ELSE '2019-12-23_a_2020-02' END AS periodo,
           greatest(exp(b.valor_previsto) - 0.05, 0) AS intens_prev,
           greatest(exp(b.valor_real) - 0.05, 0) AS intens_real,
           (SELECT avg(abs(t.crescimento_homologo)) FROM dw.fact_tendencia_atributo t
            JOIN dw.dim_data d ON d.data_key = t.data_key
            WHERE t.atributo_key = b.atributo_key AND d.data + 7 <= b.data_origem) AS escala_mase
    FROM base b WHERE nivel <> 'produto'
)
SELECT 'produto'::varchar(10) AS nivel, codigo AS modelo_codigo, horizonte, '2019'::varchar(25) AS periodo,
       sum(n)::integer AS n, count(*)::integer AS n_cortes, NULL::float AS mae, NULL::float AS mase,
       avg(wape) AS wape, avg(vies) AS vies, avg(spearman) AS spearman, avg(prec_top10) AS prec_top10,
       avg(smape) AS smape, avg(rmse) AS rmse
FROM prod_corte GROUP BY codigo, horizonte
UNION ALL
SELECT nivel, codigo, horizonte, periodo, count(*)::integer, count(DISTINCT data_origem)::integer,
       avg(abs(valor_previsto - valor_real)), avg(abs(valor_previsto - valor_real) / nullif(escala_mase, 0)),
       sum(abs(intens_prev - intens_real)) / sum(intens_real), (sum(intens_prev) - sum(intens_real)) / sum(intens_real),
       NULL, NULL,
       avg(CASE WHEN intens_real + intens_prev = 0 THEN 0
                ELSE 2 * abs(intens_prev - intens_real) / (intens_real + intens_prev) END),
       sqrt(avg((intens_prev - intens_real) ^ 2))
FROM atr GROUP BY nivel, codigo, horizonte, periodo;

COMMENT ON VIEW dw.vw_avaliacao_modelo IS
  'Avaliação dos modelos por nível (C3). Produto: média dos cortes trimestrais de 2019 (WAPE, viés, Spearman, '
  'top-10%, sMAPE e RMSE em unidades). Categoria/cor/tecido: por horizonte e período de origens (MAE e MASE na '
  'escala log; WAPE, viés, sMAPE e RMSE na escala da intensidade); n_cortes = nº de origens. As comparações entre '
  'modelos com amostras diferentes (ETS e variantes com Google Trends só onde aplicáveis) devem usar '
  'ml.comparacao_atributo (emparelhada). sMAPE e RMSE: decisão D-09 (14_metricas_smape_rmse.sql)';

CREATE OR REPLACE VIEW dw.vw_comparacao_modelos AS
SELECT c.tipo, c.horizonte, c.modelo_codigo, m.nome AS modelo_nome, c.periodo,
       CASE c.periodo WHEN '2019' THEN 'Origens de 2019 — usadas na análise exploratória (NÃO é validação independente)'
                      ELSE 'Origens 2019-12-23 a 2020-02 — fora da análise exploratória (amostra pequena)' END AS validade,
       c.n, c.n_origens, c.mae, c.mae_b0_puro, c.ganho_vs_b0_puro, c.ganho_vs_b0_const, c.ic95_inf, c.ic95_sup,
       (c.ic95_inf IS NOT NULL AND c.ic95_inf > 0) AS melhor_que_b0_com_ic,
       (c.ic95_sup IS NOT NULL AND c.ic95_sup < 0) AS pior_que_b0_com_ic,
       c.mase, c.wape, c.vies, m.usa_gt, c.smape, c.rmse
FROM ml.comparacao_atributo c
JOIN dw.dim_modelo m ON m.codigo = c.modelo_codigo AND m.nivel = c.tipo AND m.versao = 1;
