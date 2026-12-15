-- =====================================================================================
-- Dashboard 4 — Avaliação e comparação dos modelos (RSD4)
-- Fontes: dw.vw_comparacao_modelos (Fase 6, nível atributo: comparação emparelhada com o sazonal ingénuo e IC 95%)
--         e dw.vw_avaliacao_modelo (nível produto, Fase 5; nível atributo, Fase 6); dw.vw_monitorizacao_modelo
--         (RM7, ADR-0025 e P-08: janelas de 4 origens face ao sazonal ingénuo, sem o filtro de período).
-- Validade: as origens de 2019 foram usadas na análise exploratória (não é validação independente); o período
-- 2019-12-23 a 2020-02 ficou fora dela, mas tem poucas origens.
-- Variáveis: {{tipo}} (obrigatória), {{periodo}} (obrigatória: '2019' ou '2019-12-23_a_2020-02'), {{horizonte}} (opcional).
-- =====================================================================================

-- [a_ganho_grafico] Ganho de MAE face ao sazonal ingénuo, por modelo e horizonte
-- descrição: 1 − MAE do modelo ÷ MAE do sazonal ingénuo nas mesmas semanas e atributos. Positivo = melhor do que a referência. A cor é a conclusão da tabela abaixo: só há melhoria ou piora quando o IC 95% exclui o zero.
SELECT modelo_nome || ' · ' || horizonte::text || ' sem.' AS "Modelo e horizonte",
       CASE WHEN melhor_que_b0_com_ic THEN 'melhor (IC > 0)'
            WHEN pior_que_b0_com_ic THEN 'pior (IC < 0)'
            WHEN ic95_inf IS NULL THEN 'sem IC (amostra mínima)'
            ELSE 'sem diferença clara' END AS "Conclusão",
       round(ganho_vs_b0_puro::numeric, 3) AS "Ganho vs sazonal ingénuo"
FROM dw.vw_comparacao_modelos
WHERE tipo = {{tipo}} AND periodo = {{periodo}} AND modelo_codigo <> 'A_B0_PURO' [[AND horizonte = {{horizonte}}]]
ORDER BY modelo_nome, horizonte;

-- [a_tabela] Comparação emparelhada com intervalo de confiança
-- descrição: IC 95% por bootstrap em blocos de 4 semanas de origens. "Conclusão" só afirma melhoria ou piora quando o IC exclui o zero. MASE < 1 = melhor do que o erro histórico do sazonal ingénuo; WAPE, viés, sMAPE (0 a 2) e RMSE na escala da intensidade (o RMSE só se compara entre modelos da mesma linha de tipo e horizonte).
SELECT horizonte AS "Horizonte (sem.)", modelo_nome AS "Modelo", n AS "Previsões", n_origens AS "Origens",
       round(mae::numeric, 3) AS "MAE (log)", round(mae_b0_puro::numeric, 3) AS "MAE sazonal ingénuo",
       round(ganho_vs_b0_puro::numeric, 3) AS "Ganho", round(ic95_inf::numeric, 3) AS "IC 95% inf.",
       round(ic95_sup::numeric, 3) AS "IC 95% sup.",
       CASE WHEN modelo_codigo = 'A_B0_PURO' THEN 'referência'
            WHEN melhor_que_b0_com_ic THEN 'melhor (IC > 0)'
            WHEN pior_que_b0_com_ic THEN 'pior (IC < 0)'
            WHEN ic95_inf IS NULL THEN 'sem IC (amostra mínima)'
            ELSE 'sem diferença clara' END AS "Conclusão",
       round(mase::numeric, 2) AS "MASE", round(wape::numeric, 3) AS "WAPE", round(vies::numeric, 3) AS "Viés",
       CASE WHEN usa_gt THEN 'sim' ELSE 'não' END AS "Usa Google Trends", validade AS "Validade",
       round(smape::numeric, 3) AS "sMAPE", round(rmse::numeric, 3) AS "RMSE"
FROM dw.vw_comparacao_modelos
WHERE tipo = {{tipo}} AND periodo = {{periodo}} [[AND horizonte = {{horizonte}}]]
ORDER BY horizonte, ganho_vs_b0_puro DESC;

-- [a_resumo_validade] Resumo por período de avaliação
-- descrição: Quantas comparações (tipo × horizonte × modelo, sem a referência) ficam melhores ou piores do que o sazonal ingénuo com IC que exclui o zero, em cada período.
SELECT validade AS "Período de origens", count(*) AS "Comparações",
       count(*) FILTER (WHERE melhor_que_b0_com_ic) AS "Melhor (IC > 0)",
       count(*) FILTER (WHERE pior_que_b0_com_ic) AS "Pior (IC < 0)",
       count(*) FILTER (WHERE ic95_inf IS NULL) AS "Sem IC"
FROM dw.vw_comparacao_modelos WHERE modelo_codigo <> 'A_B0_PURO'
GROUP BY validade ORDER BY 1 DESC;

-- [a_produto] Deteção precoce (nível produto): métricas por modelo
-- descrição: Médias dos 4 cortes trimestrais de 2019 (dw.vw_avaliacao_modelo). Unidades dos talões D+14 a D+83; métricas não comparáveis com o nível atributo. sMAPE entre 0 e 2; RMSE em unidades.
SELECT modelo_codigo AS "Modelo", round(wape::numeric, 3) AS "WAPE", round(vies::numeric, 3) AS "Viés",
       round(spearman::numeric, 3) AS "Spearman", round(prec_top10::numeric, 3) AS "Precisão top-10%",
       n AS "Produtos", n_cortes AS "Cortes", round(smape::numeric, 3) AS "sMAPE", round(rmse::numeric, 1) AS "RMSE (unid.)"
FROM dw.vw_avaliacao_modelo WHERE nivel = 'produto'
ORDER BY wape;

-- [a_monitorizacao] Monitorização: última janela de 4 origens face ao sazonal ingénuo
-- descrição: RM7, só retrospetiva (dw.vw_monitorizacao_modelo, regra pré-registada na P-08): para cada modelo e horizonte, a última janela de 4 origens consecutivas com alvo observado, com o MAE do modelo e o do sazonal ingénuo nas mesmas linhas. "deriva (batia em 2019)" = o modelo, que batia a referência nas origens de 2019 com IC 95% > 0, deixou de a bater na janela (MAE ≥ ao do sazonal ingénuo); "não bate (sem ganho claro em 2019)" = a mesma marca numa série em que o modelo já não tinha ganho claro em 2019, por isso não é deriva. Não é um teste estatístico nem compara o modelo com o seu desempenho anterior. Os modelos com Google Trends acabam em 2019-12-23. Não depende do filtro de período.
SELECT "Modelo", "Horizonte (sem.)", "1.ª origem da janela", "Última origem", "Período da janela", "Previsões",
       "MAE (log)", "MAE sazonal ingénuo", "Ganho", "Sinal"
FROM (
    SELECT DISTINCT ON (v.modelo_codigo, v.horizonte)
           v.modelo_nome AS "Modelo", v.horizonte AS "Horizonte (sem.)", v.origem_inicial AS "1.ª origem da janela",
           v.origem_final AS "Última origem", v.periodo AS "Período da janela", v.n AS "Previsões",
           round(v.mae::numeric, 3) AS "MAE (log)", round(v.mae_b0_puro::numeric, 3) AS "MAE sazonal ingénuo",
           round(v.ganho_vs_b0_puro::numeric, 3) AS "Ganho",
           CASE WHEN NOT v.deriva THEN 'bate a referência'
                WHEN c.melhor_que_b0_com_ic THEN 'deriva (batia em 2019)'
                WHEN c.melhor_que_b0_com_ic IS NOT NULL THEN 'não bate (sem ganho claro em 2019)'
                ELSE 'não bate a referência' END AS "Sinal",
           v.ganho_vs_b0_puro AS ordem
    FROM dw.vw_monitorizacao_modelo v
    LEFT JOIN dw.vw_comparacao_modelos c ON c.tipo = v.tipo AND c.modelo_codigo = v.modelo_codigo
                                        AND c.horizonte = v.horizonte AND c.periodo = '2019'
    WHERE v.tipo = {{tipo}} [[AND v.horizonte = {{horizonte}}]]
    ORDER BY v.modelo_codigo, v.horizonte, v.origem_final DESC
) ultima_janela
ORDER BY "Horizonte (sem.)", ordem;

-- [a_mase] MASE por modelo e horizonte (nível atributo)
-- descrição: Média de |erro| ÷ erro histórico do sazonal ingénuo antes de cada origem (dw.vw_avaliacao_modelo). Abaixo de 1 = melhor do que essa referência. Atenção: o ETS e os modelos com Google Trends só cobrem parte das semanas.
SELECT m.nome AS "Modelo", v.horizonte::text || ' sem.' AS "Horizonte", round(v.mase::numeric, 3) AS "MASE"
FROM dw.vw_avaliacao_modelo v JOIN dw.dim_modelo m ON m.codigo = v.modelo_codigo AND m.nivel = v.nivel AND m.versao = 1
WHERE v.nivel = {{tipo}} AND v.periodo = {{periodo}} [[AND v.horizonte = {{horizonte}}]]
ORDER BY 1, v.horizonte;
