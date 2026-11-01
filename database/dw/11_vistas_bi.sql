-- =====================================================================================
-- visuelle_dw — Fase 7: vistas para os dashboards (Metabase)
--
-- O utilizador só de leitura do Metabase (metabase_leitura, src/bootstrap/configurar_metabase.py) NÃO tem
-- acesso aos factos ao nível da linha de talão, a raw/stg/ml nem a ctl. Estas vistas dão-lhe só o necessário,
-- já agregado e sem dados técnicos (sem registos em jsonb, chaves de origem, parâmetros nem mensagens):
--   vw_taloes_semanais_atributo     unidades dos TALÕES de clientes fidelizados por atributo e semana
--   vw_relatorio_semanal_atributo   unidades do RELATÓRIO de vendas por atributo e semana (vista separada:
--                                   as duas fontes nunca se somam nem se juntam numa vista — I35)
--   vw_comparacao_modelos           ml.comparacao_atributo com rótulos de validade (exploratória / fora)
--   vw_qualidade_quarentena         quarentena agregada por regra, fonte e destino
--   vw_qualidade_cargas             estado das cargas e análises (watermark + última execução)
-- As vistas correm com os privilégios do dono (dw): não é preciso dar acesso às tabelas de base.
-- Aplicado por src/bootstrap/criar_dw.py (criação nova ou --atualizar). Não altera dados.
-- =====================================================================================

-- ------------------------------------------------------------- talões (clientes fidelizados)
-- Sem agregação prévia de todos os talões: um filtro por atributo (ex.: no Metabase) chega a cada ramo do UNION
-- e só se agregam os produtos desse atributo.
CREATE VIEW dw.vw_taloes_semanais_atributo AS
SELECT a.tipo, a.valor AS atributo, a.atributo_key, d.inicio_semana AS semana,
       sum(c.unidades_fidelizadas)::bigint AS unidades_fidelizadas
FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo a ON a.atributo_key = p.categoria_key AND a.atributo_key > 0
WHERE NOT c.cliente_anomalo AND NOT c.fora_periodo
GROUP BY 1, 2, 3, 4
UNION ALL
SELECT a.tipo, a.valor, a.atributo_key, d.inicio_semana, sum(c.unidades_fidelizadas)::bigint
FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo a ON a.atributo_key = p.cor_key AND a.atributo_key > 0
WHERE NOT c.cliente_anomalo AND NOT c.fora_periodo
GROUP BY 1, 2, 3, 4
UNION ALL
SELECT a.tipo, a.valor, a.atributo_key, d.inicio_semana, sum(c.unidades_fidelizadas)::bigint
FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo a ON a.atributo_key = p.tecido_key AND a.atributo_key > 0
WHERE NOT c.cliente_anomalo AND NOT c.fora_periodo
GROUP BY 1, 2, 3, 4;

COMMENT ON VIEW dw.vw_taloes_semanais_atributo IS
  'Unidades dos TALÕES de clientes fidelizados (fact_compra, sem clientes anómalos nem linhas fora do período) por '
  'atributo e semana (segunda-feira). Não é o total de vendas da empresa. Nunca somar com vw_relatorio_semanal_atributo';

-- ------------------------------------------------------------- relatório de vendas (subconjunto selecionado)
CREATE VIEW dw.vw_relatorio_semanal_atributo AS
SELECT a.tipo, a.valor AS atributo, a.atributo_key, d.inicio_semana AS semana,
       sum(r.unidades_reportadas_validas)::bigint AS unidades_reportadas_validas, count(*)::bigint AS pares_reportados
FROM dw.fact_relatorio_vendas r JOIN dw.dim_data d USING (data_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo a ON a.atributo_key = p.categoria_key AND a.atributo_key > 0
GROUP BY 1, 2, 3, 4
UNION ALL
SELECT a.tipo, a.valor, a.atributo_key, d.inicio_semana, sum(r.unidades_reportadas_validas)::bigint, count(*)::bigint
FROM dw.fact_relatorio_vendas r JOIN dw.dim_data d USING (data_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo a ON a.atributo_key = p.cor_key AND a.atributo_key > 0
GROUP BY 1, 2, 3, 4
UNION ALL
SELECT a.tipo, a.valor, a.atributo_key, d.inicio_semana, sum(r.unidades_reportadas_validas)::bigint, count(*)::bigint
FROM dw.fact_relatorio_vendas r JOIN dw.dim_data d USING (data_key) JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_atributo a ON a.atributo_key = p.tecido_key AND a.atributo_key > 0
GROUP BY 1, 2, 3, 4;

COMMENT ON VIEW dw.vw_relatorio_semanal_atributo IS
  'Unidades do RELATÓRIO de vendas (fact_relatorio_vendas, negativos a 0) por atributo e semana; pares_reportados = '
  'linhas par produto x loja x semana. Cobre só os pares selecionados para o relatório (12 semanas após o '
  'lançamento). Nunca somar com vw_taloes_semanais_atributo';

-- ------------------------------------------------------------- comparação dos modelos por atributo
CREATE VIEW dw.vw_comparacao_modelos AS
SELECT c.tipo, c.horizonte, c.modelo_codigo, m.nome AS modelo_nome, c.periodo,
       CASE c.periodo WHEN '2019' THEN 'Origens de 2019 — usadas na análise exploratória (NÃO é validação independente)'
                      ELSE 'Origens 2019-12-23 a 2020-02 — fora da análise exploratória (amostra pequena)' END AS validade,
       c.n, c.n_origens, c.mae, c.mae_b0_puro, c.ganho_vs_b0_puro, c.ganho_vs_b0_const, c.ic95_inf, c.ic95_sup,
       (c.ic95_inf IS NOT NULL AND c.ic95_inf > 0) AS melhor_que_b0_com_ic,
       (c.ic95_sup IS NOT NULL AND c.ic95_sup < 0) AS pior_que_b0_com_ic,
       c.mase, c.wape, c.vies, m.usa_gt
FROM ml.comparacao_atributo c
JOIN dw.dim_modelo m ON m.codigo = c.modelo_codigo AND m.nivel = c.tipo AND m.versao = 1;

COMMENT ON VIEW dw.vw_comparacao_modelos IS
  'Comparação emparelhada de cada modelo com o sazonal ingénuo (ml.comparacao_atributo, Fase 6), com rótulos de '
  'validade. O IC 95% é por bootstrap; no período 2019-12-23 a 2020-02 tem 1–2 blocos e não tem significado';

-- ------------------------------------------------------------- qualidade: quarentena agregada
CREATE VIEW dw.vw_qualidade_quarentena AS
SELECT q.regra, r.descricao, r.acao, q.fonte, q.tabela_destino,
       count(*) AS problemas, count(*) FILTER (WHERE NOT q.resolvido) AS por_resolver,
       min(q.criado_em) AS primeira_detecao, max(q.ultima_detecao_em) AS ultima_detecao
FROM ctl.quarentena q JOIN ctl.regra_qualidade r ON r.codigo = q.regra
GROUP BY 1, 2, 3, 4, 5;

COMMENT ON VIEW dw.vw_qualidade_quarentena IS
  'Quarentena agregada por regra, fonte e destino (um problema = regra x fonte x chave de origem). Sem os registos '
  'originais nem as chaves (ficam em ctl, sem acesso para o Metabase)';

-- ------------------------------------------------------------- qualidade: cargas e análises
CREATE VIEW dw.vw_qualidade_cargas AS
WITH ultima AS (
    SELECT DISTINCT ON (processo, etapa) processo, etapa, modo, estado, data_referencia, inicio, fim,
           linhas_lidas, linhas_carregadas, linhas_quarentena
    FROM ctl.execucao ORDER BY processo, etapa, execucao_id DESC
)
SELECT u.processo, u.etapa, u.modo, u.estado AS estado_ultima_execucao, u.data_referencia,
       u.inicio, u.fim, round(extract(epoch FROM u.fim - u.inicio)::numeric, 1) AS duracao_s,
       u.linhas_lidas, u.linhas_carregadas, u.linhas_quarentena,
       (SELECT count(*) FROM ctl.execucao e WHERE e.processo = u.processo AND e.etapa = u.etapa) AS execucoes,
       (SELECT count(*) FROM ctl.execucao e WHERE e.processo = u.processo AND e.etapa = u.etapa
          AND e.estado = 'falha') AS falhas
FROM ultima u;

COMMENT ON VIEW dw.vw_qualidade_cargas IS
  'Última execução de cada processo/etapa (ETL e análise), com contagens de execuções e falhas. Sem parâmetros nem '
  'mensagens de erro';

CREATE VIEW dw.vw_qualidade_watermark AS
SELECT fonte, ultima_data_negocio, data_referencia, atualizado_em FROM ctl.watermark;

COMMENT ON VIEW dw.vw_qualidade_watermark IS
  'Até onde cada fonte e cada etapa de análise foi carregada (data de referência; nunca recua)';
