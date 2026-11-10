-- =====================================================================================
-- Dashboard 7 — Planeamento e reposição por loja (RSD7, decisão D-12)
-- Fonte: dw.vw_loja_semana (loja x semana, agregada, sem identificadores de cliente).
-- Os talões são compras de clientes fidelizados: não são o total de vendas da loja.
-- Variáveis: {{loja}} (opcional), {{desde}} e {{ate}} (opcionais), {{semana}} (obrigatória, segunda-feira).
-- =====================================================================================

-- [l_serie] Vendas e reposições por semana
-- descrição: Unidades dos talões de clientes fidelizados e unidades repostas, por semana; sem loja escolhida, soma de todas as lojas.
SELECT semana AS "Semana", sum(unidades_vendidas) AS "Unidades vendidas (talões)", sum(unidades_repostas) AS "Unidades repostas"
FROM dw.vw_loja_semana
WHERE 1 = 1 [[AND loja_id = {{loja}}]] [[AND semana >= {{desde}}]] [[AND semana <= {{ate}}]]
GROUP BY 1 ORDER BY 1;

-- [l_alertas] Lojas com mais produtos em alerta na semana
-- descrição: Produtos com alerta do M2 (aos 14 dias) que a loja vendeu ou repôs nessa semana, dentro do período a que o alerta se refere.
SELECT loja_id AS "Loja", produtos_em_alerta AS "Produtos em alerta", produtos_vendidos AS "Produtos vendidos",
       unidades_vendidas AS "Unidades vendidas (talões)", unidades_repostas AS "Unidades repostas"
FROM dw.vw_loja_semana
WHERE semana = CAST({{semana}} AS date)
ORDER BY produtos_em_alerta DESC, loja_id
LIMIT 25;

-- [l_variacao] Lojas com maior variação das vendas na semana
-- descrição: Unidades da semana face à média das 4 semanas anteriores da mesma loja (lojas com venda nas 4 semanas).
SELECT loja_id AS "Loja", unidades_vendidas AS "Unidades na semana", round(media_4s, 1) AS "Média das 4 semanas anteriores",
       round((unidades_vendidas - media_4s) / nullif(media_4s, 0), 3) AS "Variação"
FROM (SELECT loja_id, semana, unidades_vendidas,
             avg(unidades_vendidas) OVER (PARTITION BY loja_id ORDER BY semana ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING) AS media_4s,
             count(*) OVER (PARTITION BY loja_id ORDER BY semana ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING) AS semanas_antes
      FROM dw.vw_loja_semana
      WHERE semana BETWEEN CAST({{semana}} AS date) - 28 AND CAST({{semana}} AS date)) x
WHERE semana = CAST({{semana}} AS date) AND semanas_antes = 4
ORDER BY "Variação" DESC NULLS LAST, loja_id
LIMIT 25;

-- [l_tabela] Loja × semana
-- descrição: Uma linha por loja e semana; os talões e as reposições nunca se somam entre si nem com o relatório de vendas.
SELECT loja_id AS "Loja", semana AS "Semana", unidades_vendidas AS "Unidades vendidas (talões)", linhas_taloes AS "Linhas de talão",
       produtos_vendidos AS "Produtos vendidos", unidades_repostas AS "Unidades repostas", produtos_repostos AS "Produtos repostos",
       produtos_em_alerta AS "Produtos em alerta"
FROM dw.vw_loja_semana
WHERE 1 = 1 [[AND loja_id = {{loja}}]] [[AND semana >= {{desde}}]] [[AND semana <= {{ate}}]]
ORDER BY semana DESC, loja_id
LIMIT 2000;
