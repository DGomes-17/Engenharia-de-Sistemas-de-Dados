-- =====================================================================================
-- visuelle_dw — Fase 6: vista de avaliação dos modelos (sobre dw.fact_previsao, sem duplicar dados)
--                        e tabela ml com os intervalos de confiança (bootstrap), que o SQL não calcula
--
-- Métricas SEMPRE separadas por nível (C3):
--   produto   (unidades fidelizadas D+14..D+83): WAPE, viés, Spearman e precisão no top-10%, por corte
--             trimestral e depois média dos cortes (como na Fase 5 e na análise exploratória)
--   categoria/cor/tecido (log(intensidade + 0,05) da semana-alvo): MAE (escala log), MASE, WAPE e viés
--             (escala da intensidade), agregados por horizonte e período de origens
-- Aplicado por src/bootstrap/criar_dw.py (criação nova ou --atualizar). Não toca na origem.
-- =====================================================================================

CREATE VIEW dw.vw_avaliacao_modelo AS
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
             / nullif(count(*) FILTER (WHERE p.valor_previsto >= q.q_previsto), 0) AS prec_top10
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
       avg(wape) AS wape, avg(vies) AS vies, avg(spearman) AS spearman, avg(prec_top10) AS prec_top10
FROM prod_corte GROUP BY codigo, horizonte
UNION ALL
SELECT nivel, codigo, horizonte, periodo, count(*)::integer, count(DISTINCT data_origem)::integer,
       avg(abs(valor_previsto - valor_real)), avg(abs(valor_previsto - valor_real) / nullif(escala_mase, 0)),
       sum(abs(intens_prev - intens_real)) / sum(intens_real), (sum(intens_prev) - sum(intens_real)) / sum(intens_real),
       NULL, NULL
FROM atr GROUP BY nivel, codigo, horizonte, periodo;

COMMENT ON VIEW dw.vw_avaliacao_modelo IS
  'Avaliação dos modelos por nível (C3). Produto: média dos cortes trimestrais de 2019 (WAPE, viés, Spearman, '
  'top-10%). Categoria/cor/tecido: por horizonte e período de origens (MAE e MASE na escala log; WAPE e viés na '
  'escala da intensidade); n_cortes = nº de origens. As comparações entre modelos com amostras diferentes '
  '(ETS e variantes com Google Trends só onde aplicáveis) devem usar ml.comparacao_atributo (emparelhada)';

-- ------------------------------------------------------------- comparação emparelhada (bootstrap)
CREATE TABLE ml.comparacao_atributo (
    tipo               varchar(10)      NOT NULL CHECK (tipo IN ('categoria', 'cor', 'tecido')),
    horizonte          smallint         NOT NULL,
    modelo_codigo      varchar(30)      NOT NULL,
    periodo            varchar(25)      NOT NULL,
    n                  integer          NOT NULL,
    n_origens          integer          NOT NULL,
    mae                double precision NOT NULL,
    mae_b0_puro        double precision NOT NULL,
    ganho_vs_b0_puro   double precision NOT NULL,
    ganho_vs_b0_const  double precision NOT NULL,
    ic95_inf           double precision,
    ic95_sup           double precision,
    mase               double precision,
    wape               double precision,
    vies               double precision,
    execucao_id        bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (tipo, horizonte, modelo_codigo, periodo)
);
COMMENT ON TABLE ml.comparacao_atributo IS
  'Comparação EMPARELHADA de cada modelo com o sazonal ingénuo nas mesmas linhas (termo x origem), com IC 95% '
  'por bootstrap em blocos de 4 semanas de origens. Regenerável (etapa previsao de main_analise)';
