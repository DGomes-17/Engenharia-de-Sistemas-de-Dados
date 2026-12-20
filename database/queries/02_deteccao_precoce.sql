-- =====================================================================================
-- Dashboard 2 — Deteção precoce: produtos promissores (RSD2)
-- Fonte: dw.fact_previsao, NÍVEL PRODUTO (Fase 5): previsão das unidades dos talões de clientes fidelizados entre
-- D+14 e D+83 do lançamento, feita aos 14 dias de vida; alerta "aceleracao_forte" = previsão ≥ percentil 90 das
-- previsões fora da dobra do treino (limiar conhecido na origem, H-02). Coortes de 2019 (origem móvel trimestral); o dataset não tem
-- lançamentos depois de dezembro de 2019, por isso não há alertas "atuais".
-- Duas métricas distintas (auditoria da Fase 8, M1): precisão top-10% de ORDENAÇÃO (avaliação a posteriori, 0,506 no M2)
-- e precisão dos ALERTAS operacionais (limiar do treino, 33,1% no M2), com a % sinalizada e a cobertura.
-- Variáveis: {{modelo_produto}} (obrigatória), {{categoria}} (opcional), {{desde}}, {{ate}} (data de origem).
-- =====================================================================================

-- [p_produtos] Produtos avaliados
-- descrição: Produtos das coortes de 2019 com previsão do modelo escolhido.
SELECT count(*) AS "Produtos avaliados"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key JOIN dw.dim_data o ON o.data_key = f.data_origem_key
WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}}
  [[AND c.valor = {{categoria}}]] [[AND o.data >= {{desde}}]] [[AND o.data <= {{ate}}]];

-- [p_alertas] Produtos em alerta (aceleração forte)
-- descrição: Previsão ≥ percentil 90 das previsões fora da dobra do treino.
SELECT count(*) FILTER (WHERE f.classe_alerta = 'aceleracao_forte') AS "Produtos em alerta"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key JOIN dw.dim_data o ON o.data_key = f.data_origem_key
WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}}
  [[AND c.valor = {{categoria}}]] [[AND o.data >= {{desde}}]] [[AND o.data <= {{ate}}]];

-- [p_sinalizados] Produtos sinalizados
-- descrição: Percentagem dos produtos avaliados com alerta. O limiar vem do treino (percentil 90 das previsões fora da dobra do treino), por isso não marca exatamente 10%: as coortes de 2019 venderam mais do que o histórico.
SELECT round(100.0 * count(*) FILTER (WHERE f.classe_alerta = 'aceleracao_forte') / count(*), 1) AS "% sinalizados"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key JOIN dw.dim_data o ON o.data_key = f.data_origem_key
WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}}
  [[AND c.valor = {{categoria}}]] [[AND o.data >= {{desde}}]] [[AND o.data <= {{ate}}]];

-- [p_acerto_alertas] Precisão dos alertas
-- descrição: Dos produtos com alerta (limiar conhecido aos 14 dias), percentagem que ficou no top-10% das vendas reais (talões D+14 a D+83) da sua coorte. Ao acaso seria 10%. NÃO é a "precisão top-10% de ordenação" (0,506 no M2), que compara os 10% com maior previsão de cada coorte e só se calcula a posteriori.
WITH base AS (
    SELECT f.*, ct.data AS corte, c.valor AS categoria, o.data AS origem
    FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto p USING (produto_key)
    JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key
    JOIN dw.dim_data o ON o.data_key = f.data_origem_key JOIN dw.dim_data ct ON ct.data_key = f.data_corte_treino_key
    WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}} AND f.valor_real IS NOT NULL
), limiar AS (
    SELECT corte, percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_real) AS q90 FROM base GROUP BY corte
)
SELECT round(avg((b.valor_real >= l.q90)::int) * 100, 1) AS "Precisão dos alertas (%)"
FROM base b JOIN limiar l USING (corte)
WHERE b.classe_alerta = 'aceleracao_forte'
  [[AND b.categoria = {{categoria}}]] [[AND b.origem >= {{desde}}]] [[AND b.origem <= {{ate}}]];

-- [p_cobertura] Cobertura do top-10%
-- descrição: Dos produtos que ficaram no top-10% das vendas reais da sua coorte, percentagem que tinha recebido alerta aos 14 dias (recall).
WITH base AS (
    SELECT f.*, ct.data AS corte, c.valor AS categoria, o.data AS origem
    FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto p USING (produto_key)
    JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key
    JOIN dw.dim_data o ON o.data_key = f.data_origem_key JOIN dw.dim_data ct ON ct.data_key = f.data_corte_treino_key
    WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}} AND f.valor_real IS NOT NULL
), limiar AS (
    SELECT corte, percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_real) AS q90 FROM base GROUP BY corte
)
SELECT round(avg((b.classe_alerta = 'aceleracao_forte')::int) * 100, 1) AS "Cobertura do top-10% real (%)"
FROM base b JOIN limiar l USING (corte)
WHERE b.valor_real >= l.q90
  [[AND b.categoria = {{categoria}}]] [[AND b.origem >= {{desde}}]] [[AND b.origem <= {{ate}}]];

-- [p_por_corte] Alertas e ordenação por corte trimestral de 2019
-- descrição: Duas métricas diferentes, lado a lado. Ordenação: dos 10% com maior previsão em cada coorte, quantos ficaram no top-10% real (média = "Precisão top-10%" da Fase 5). Alertas: limiar do treino, conhecido aos 14 dias. Origens de 2019: não é validação independente.
WITH base AS (
    SELECT ct.data AS corte, f.valor_previsto, f.valor_real, f.classe_alerta = 'aceleracao_forte' AS alerta
    FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_data ct ON ct.data_key = f.data_corte_treino_key
    WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}} AND f.valor_real IS NOT NULL
), q AS (
    SELECT corte, percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_real) AS q_real,
           percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_previsto) AS q_prev FROM base GROUP BY corte
)
SELECT b.corte AS "Corte", count(*) AS "Produtos",
       round(100.0 * count(*) FILTER (WHERE alerta) / count(*), 1) AS "% sinalizados",
       round(100.0 * count(*) FILTER (WHERE alerta AND valor_real >= q_real) / nullif(count(*) FILTER (WHERE alerta), 0), 1) AS "Precisão dos alertas (%)",
       round(100.0 * count(*) FILTER (WHERE alerta AND valor_real >= q_real) / nullif(count(*) FILTER (WHERE valor_real >= q_real), 0), 1) AS "Cobertura do top-10% real (%)",
       round(100.0 * count(*) FILTER (WHERE valor_previsto >= q_prev AND valor_real >= q_real) / nullif(count(*) FILTER (WHERE valor_previsto >= q_prev), 0), 1) AS "Precisão top-10% de ordenação (%)"
FROM base b JOIN q USING (corte)
GROUP BY b.corte ORDER BY b.corte;

-- [p_metricas] Qualidade do modelo (média dos 4 cortes de 2019)
-- descrição: WAPE (erro absoluto ÷ vendas reais), correlação de Spearman e precisão top-10% de ORDENAÇÃO (dos 10% com maior previsão em cada coorte, quantos ficaram no top-10% real), de dw.vw_avaliacao_modelo. Não é a precisão dos alertas. Não depende dos filtros de categoria e data.
SELECT round(wape::numeric, 3) AS "WAPE", round(spearman::numeric, 3) AS "Spearman", round(prec_top10::numeric, 3) AS "Precisão top-10% (ordenação)",
       n AS "Produtos", n_cortes AS "Cortes", round(smape::numeric, 3) AS "sMAPE", round(rmse::numeric, 1) AS "RMSE (unid.)"
FROM dw.vw_avaliacao_modelo WHERE nivel = 'produto' AND modelo_codigo = {{modelo_produto}};

-- [p_alertas_categoria] Alertas por categoria
-- descrição: Produtos avaliados e produtos em alerta por categoria.
SELECT c.valor AS "Categoria", count(*) FILTER (WHERE f.classe_alerta = 'aceleracao_forte') AS "Em alerta",
       count(*) FILTER (WHERE f.classe_alerta <> 'aceleracao_forte') AS "Sem alerta"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key JOIN dw.dim_data o ON o.data_key = f.data_origem_key
WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}}
  [[AND c.valor = {{categoria}}]] [[AND o.data >= {{desde}}]] [[AND o.data <= {{ate}}]]
GROUP BY 1 ORDER BY 2 DESC, 1;

-- [p_lista] Produtos em alerta
-- descrição: Previsão e valor observado das unidades dos talões de clientes fidelizados entre D+14 e D+83. "Percentil (%)" = posição da previsão face às previsões fora da dobra do treino (≥ 90 = alerta). "Ficou no top-10% real?" usa a regra da precisão dos alertas (percentil 90 das vendas reais do corte); "por observar" = alvo ainda não terminado.
WITH limiar AS (
    SELECT f.data_corte_treino_key, percentile_cont(0.9) WITHIN GROUP (ORDER BY valor_real) AS q90
    FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key)
    WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}} AND f.valor_real IS NOT NULL
    GROUP BY f.data_corte_treino_key
)
SELECT pr.produto_id AS "Produto", c.valor AS "Categoria", co.valor AS "Cor", te.valor AS "Tecido", pr.estacao AS "Estação",
       pr.data_lancamento_ref AS "Lançamento (aprox.)", o.data AS "Data do alerta (D+14)",
       round(f.valor_previsto::numeric) AS "Previsto (unid.)", round((100 * f.percentil_previsto)::numeric, 1) AS "Percentil (%)",
       f.valor_real AS "Observado (unid.)",
       CASE WHEN f.valor_real IS NULL THEN 'por observar' WHEN f.valor_real >= l.q90 THEN 'Sim' ELSE 'Não' END
         AS "Ficou no top-10% real?"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto pr USING (produto_key)
JOIN dw.dim_atributo c ON c.atributo_key = pr.categoria_key JOIN dw.dim_atributo co ON co.atributo_key = pr.cor_key
JOIN dw.dim_atributo te ON te.atributo_key = pr.tecido_key JOIN dw.dim_data o ON o.data_key = f.data_origem_key
LEFT JOIN limiar l ON l.data_corte_treino_key = f.data_corte_treino_key
WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}} AND f.classe_alerta = 'aceleracao_forte'
  [[AND c.valor = {{categoria}}]] [[AND o.data >= {{desde}}]] [[AND o.data <= {{ate}}]]
ORDER BY f.valor_previsto DESC;

-- [p_previsto_vs_real] Vendas observadas: produtos em alerta vs restantes
-- descrição: Média das unidades observadas (talões D+14 a D+83) por mês de alerta. Confirma, a posteriori, se os alertas separam os produtos mais vendidos.
SELECT date_trunc('month', o.data)::date AS "Mês da origem",
       round(avg(f.valor_real) FILTER (WHERE f.classe_alerta = 'aceleracao_forte')) AS "Em alerta",
       round(avg(f.valor_real) FILTER (WHERE f.classe_alerta <> 'aceleracao_forte')) AS "Sem alerta"
FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo c ON c.atributo_key = p.categoria_key JOIN dw.dim_data o ON o.data_key = f.data_origem_key
WHERE m.nivel = 'produto' AND m.codigo = {{modelo_produto}} AND f.valor_real IS NOT NULL
  [[AND c.valor = {{categoria}}]] [[AND o.data >= {{desde}}]] [[AND o.data <= {{ate}}]]
GROUP BY 1 ORDER BY 1;
