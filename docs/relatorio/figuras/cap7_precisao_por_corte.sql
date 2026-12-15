-- Consultas (só de leitura) da linha «Por corte de 2019» da Tabela «Duas métricas de precisão do M2» (<tab-7-15>), no
-- Capítulo 7. Corridas a 2026-12-15 sobre o DW da execução final de 2026-12-10 (referência 2020-02-24):
--   docker exec -i visuelle-postgres_dw-1 psql -U dw -d visuelle_dw -F'|' -A < docs/relatorio/figuras/cap7_precisao_por_corte.sql
--
-- 1. Precisão no top-10% (ordenação) do M2 por corte, variante oficial (a mesma da Tabela G.1).
--    Resultado: 0,463 (2019-01-01), 0,585 (2019-04-01), 0,592 (2019-07-01), 0,382 (2019-10-01); média 0,506.
SELECT data_corte, n_teste, prec_top10
FROM ml.avaliacao_deteccao
WHERE variante = 'oficial' AND modelo_codigo = 'P_M2_TALOES'
ORDER BY data_corte;

-- 2. Precisão dos alertas do M2 por corte: alertas aceleracao_forte com valor real cujo valor real fica no top-10% real
--    do corte (valor real >= quantil 0,9 com interpolação linear, como em avaliacao_alertas.resumo_antecedencia).
--    Resultado: 35/113 = 0,310; 45/157 = 0,287; 30/56 = 0,536; 18/61 = 0,295; no total 128 de 387 (33,1%).
WITH p AS (
    SELECT f.data_corte_treino_key AS corte, f.valor_real AS y, f.classe_alerta AS alerta
    FROM dw.fact_previsao f
    JOIN dw.dim_modelo m USING (modelo_key)
    WHERE m.codigo = 'P_M2_TALOES' AND f.valor_real IS NOT NULL
), q AS (
    SELECT corte, percentile_cont(0.9) WITHIN GROUP (ORDER BY y) AS q90 FROM p GROUP BY corte
)
SELECT p.corte, count(*) AS n,
       count(*) FILTER (WHERE alerta = 'aceleracao_forte') AS alertas,
       count(*) FILTER (WHERE alerta = 'aceleracao_forte' AND y >= q90) AS verdadeiros,
       round((count(*) FILTER (WHERE alerta = 'aceleracao_forte' AND y >= q90))::numeric
             / count(*) FILTER (WHERE alerta = 'aceleracao_forte'), 3) AS precisao_alertas
FROM p JOIN q USING (corte)
GROUP BY p.corte
ORDER BY p.corte;
