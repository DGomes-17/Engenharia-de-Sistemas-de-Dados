-- =====================================================================================
-- Dashboard 3 — Previsões versus valores observados (RSD3)
-- Fonte: dw.fact_previsao, com os dois níveis SEMPRE separados (C3):
--   * nível ATRIBUTO (Fase 6): intensidade semanal (unidades dos talões por par ativo) prevista a 1, 4 ou 8 semanas;
--     guardada como log(intensidade + 0,05) e aqui convertida para a escala da intensidade;
--   * nível PRODUTO (Fase 5): unidades dos talões de clientes fidelizados entre D+14 e D+83.
-- Variáveis: {{atributo}} ("tipo · valor", obrigatória), {{horizonte}} (1, 4 ou 8), {{modelo}} (A_*),
--            {{modelo_produto}} (P_*).
-- =====================================================================================

-- [v_serie] Intensidade observada vs prevista (semana-alvo)
-- descrição: Para cada semana-alvo: valor observado, previsão do modelo escolhido e sazonal ingénuo (mesma semana do ano anterior), ao horizonte escolhido. Origens de 2019-01-07 a 2020-02.
SELECT ad.data AS "Semana-alvo",
       round(greatest(exp(max(f.valor_real)) - 0.05, 0)::numeric, 3) AS "Observado",
       round(greatest(exp(max(f.valor_previsto) FILTER (WHERE m.codigo = {{modelo}})) - 0.05, 0)::numeric, 3) AS "Previsto (modelo)",
       round(greatest(exp(max(f.valor_previsto) FILTER (WHERE m.codigo = 'A_B0_PURO')) - 0.05, 0)::numeric, 3) AS "Sazonal ingénuo"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_atributo a USING (atributo_key)
JOIN dw.dim_data ad ON ad.data_key = f.data_alvo_inicio_key
WHERE m.nivel <> 'produto' AND a.tipo || ' · ' || a.valor = {{atributo}} AND f.horizonte_semanas = {{horizonte}}
  AND m.codigo IN ({{modelo}}, 'A_B0_PURO')
GROUP BY 1 ORDER BY 1;

-- [v_erro_modelo] MAE do modelo (escala log)
-- descrição: Erro absoluto médio de log(intensidade + 0,05), nas semanas em que o modelo escolhido tem previsão.
SELECT round(avg(abs(f.valor_previsto - f.valor_real))::numeric, 3) AS "MAE do modelo", count(*) AS "Semanas"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_atributo a USING (atributo_key)
WHERE m.nivel <> 'produto' AND m.codigo = {{modelo}} AND a.tipo || ' · ' || a.valor = {{atributo}}
  AND f.horizonte_semanas = {{horizonte}};

-- [v_erro_b0] MAE do sazonal ingénuo nas mesmas semanas
-- descrição: Referência: mesmo cálculo para o sazonal ingénuo, nas mesmas semanas-alvo do modelo escolhido.
SELECT round(avg(abs(b.valor_previsto - b.valor_real))::numeric, 3) AS "MAE do sazonal ingénuo"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_atributo a USING (atributo_key)
JOIN dw.fact_previsao b ON b.atributo_key = f.atributo_key AND b.data_origem_key = f.data_origem_key
     AND b.data_alvo_inicio_key = f.data_alvo_inicio_key
JOIN dw.dim_modelo mb ON mb.modelo_key = b.modelo_key AND mb.codigo = 'A_B0_PURO'
WHERE m.nivel <> 'produto' AND m.codigo = {{modelo}} AND a.tipo || ' · ' || a.valor = {{atributo}}
  AND f.horizonte_semanas = {{horizonte}};

-- [v_tabela] Detalhe das previsões por atributo
-- descrição: Origem (data da previsão), corte de treino e semana-alvo; valores na escala da intensidade.
SELECT o.data AS "Origem", ct.data AS "Corte de treino", ad.data AS "Semana-alvo", m.codigo AS "Modelo",
       round(greatest(exp(f.valor_previsto) - 0.05, 0)::numeric, 3) AS "Previsto",
       round(greatest(exp(f.valor_real) - 0.05, 0)::numeric, 3) AS "Observado",
       round(abs(f.valor_previsto - f.valor_real)::numeric, 3) AS "Erro absoluto (log)"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_atributo a USING (atributo_key)
JOIN dw.dim_data o ON o.data_key = f.data_origem_key JOIN dw.dim_data ct ON ct.data_key = f.data_corte_treino_key
JOIN dw.dim_data ad ON ad.data_key = f.data_alvo_inicio_key
WHERE m.nivel <> 'produto' AND m.codigo = {{modelo}} AND a.tipo || ' · ' || a.valor = {{atributo}}
  AND f.horizonte_semanas = {{horizonte}}
ORDER BY o.data DESC;

-- [v_produto_dispersao] Nível produto: previsto vs observado (unidades D+14 a D+83)
-- descrição: Um ponto por produto das coortes de 2019. Unidades dos talões de clientes fidelizados; não é comparável com o nível atributo.
SELECT round(f.valor_previsto::numeric) AS "Previsto (unid.)", f.valor_real AS "Observado (unid.)"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}} AND f.valor_real IS NOT NULL;

-- [v_produto_categoria] Nível produto: total previsto vs observado por categoria
-- descrição: Soma das unidades previstas e observadas (talões D+14 a D+83) dos produtos de cada categoria.
SELECT c.valor AS "Categoria", round(sum(f.valor_previsto)::numeric) AS "Previsto (unid.)",
       sum(f.valor_real) AS "Observado (unid.)"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key
WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}} AND f.valor_real IS NOT NULL
GROUP BY 1 ORDER BY 3 DESC;
