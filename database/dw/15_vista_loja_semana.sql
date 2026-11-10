-- =====================================================================================
-- visuelle_dw — decisão D-12 (ADR-0020): vista agregada loja × semana para o planeamento e a reposição
--
-- Uma linha por loja e semana ISO (segunda-feira), sem nenhum identificador de cliente:
--   unidades_vendidas, linhas_taloes, produtos_vendidos   TALÕES de clientes fidelizados (fact_compra, sem
--                                                          clientes anómalos nem linhas fora do período, como em
--                                                          vw_taloes_semanais_atributo)
--   unidades_repostas, produtos_repostos                   REPOSIÇÕES (fact_reposicao, sem semanas fora do período)
--   produtos_em_alerta                                     produtos com alerta do M2 (P_M2_TALOES, aos 14 dias) que
--                                                          a loja vendeu ou repôs nessa semana, contados só nas
--                                                          semanas a que o alerta se refere: da origem (dia 14,
--                                                          conhecida nessa segunda-feira) até ao fim do alvo (dia 83)
-- Talões e reposições podem estar na mesma vista; o relatório de vendas nunca entra com os talões (I35).
-- Corre com os privilégios do dono (dw); o Metabase lê-a com metabase_leitura (src/metabase/OBJETOS_LEITURA).
-- Aplicado por src/bootstrap/criar_dw.py (criação nova ou --atualizar). Não altera dados.
-- =====================================================================================

CREATE VIEW dw.vw_loja_semana AS
WITH taloes AS (
    SELECT c.loja_key, d.inicio_semana AS semana, sum(c.unidades_fidelizadas)::bigint AS unidades,
           count(*)::bigint AS linhas, count(DISTINCT c.produto_key)::integer AS produtos
    FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key)
    WHERE NOT c.cliente_anomalo AND NOT c.fora_periodo
    GROUP BY 1, 2
),
reposicoes AS (
    SELECT r.loja_key, d.data AS semana, sum(r.unidades_repostas)::bigint AS unidades,
           count(DISTINCT r.produto_key)::integer AS produtos
    FROM dw.fact_reposicao r JOIN dw.dim_data d USING (data_key)
    WHERE NOT r.fora_periodo
    GROUP BY 1, 2
),
alerta AS (
    SELECT f.produto_key, o.data AS inicio, fa.data AS fim
    FROM dw.fact_previsao f
    JOIN dw.dim_modelo m ON m.modelo_key = f.modelo_key AND m.codigo = 'P_M2_TALOES' AND m.nivel = 'produto'
    JOIN dw.dim_data o ON o.data_key = f.data_origem_key
    JOIN dw.dim_data fa ON fa.data_key = f.data_alvo_fim_key
    WHERE f.produto_key > 0 AND f.classe_alerta = 'aceleracao_forte'
),
atividade AS (
    SELECT c.loja_key, d.inicio_semana AS semana, c.produto_key
    FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key)
    WHERE NOT c.cliente_anomalo AND NOT c.fora_periodo AND c.produto_key IN (SELECT produto_key FROM alerta)
    UNION
    SELECT r.loja_key, d.data, r.produto_key
    FROM dw.fact_reposicao r JOIN dw.dim_data d USING (data_key)
    WHERE NOT r.fora_periodo AND r.produto_key IN (SELECT produto_key FROM alerta)
),
em_alerta AS (
    SELECT a.loja_key, a.semana, count(DISTINCT a.produto_key)::integer AS produtos
    FROM atividade a JOIN alerta l ON l.produto_key = a.produto_key AND a.semana >= l.inicio AND a.semana <= l.fim
    GROUP BY 1, 2
)
SELECT l.loja_id, s.semana,
       coalesce(t.unidades, 0) AS unidades_vendidas, coalesce(t.linhas, 0) AS linhas_taloes,
       coalesce(t.produtos, 0) AS produtos_vendidos,
       coalesce(r.unidades, 0) AS unidades_repostas, coalesce(r.produtos, 0) AS produtos_repostos,
       coalesce(e.produtos, 0) AS produtos_em_alerta
FROM (SELECT loja_key, semana FROM taloes UNION SELECT loja_key, semana FROM reposicoes) s
JOIN dw.dim_loja l ON l.loja_key = s.loja_key
LEFT JOIN taloes t ON t.loja_key = s.loja_key AND t.semana = s.semana
LEFT JOIN reposicoes r ON r.loja_key = s.loja_key AND r.semana = s.semana
LEFT JOIN em_alerta e ON e.loja_key = s.loja_key AND e.semana = s.semana
WHERE s.loja_key > 0;

COMMENT ON VIEW dw.vw_loja_semana IS
  'Loja x semana (segunda-feira) para o planeamento e a reposição (D-12, RSD7): unidades dos TALÕES de clientes '
  'fidelizados (sem anómalos nem fora do período), reposições e produtos com alerta do M2 ativos na loja (vendidos '
  'ou repostos, entre a origem e o fim do alvo do alerta). Sem identificadores de cliente. Não é o total de vendas';
