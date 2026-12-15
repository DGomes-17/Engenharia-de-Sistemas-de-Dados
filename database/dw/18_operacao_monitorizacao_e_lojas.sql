-- =====================================================================================================================
-- 18 — Operação e monitorização (ADR-0025)
--
-- 1. dw.vw_execucoes_falhadas (RO7): execuções que pedem atenção, a partir de ctl.execucao e ctl.erro. Alimenta o
--    cartão de aviso do dashboard 6 e o código de saída de `python -m src.agendamento --verificar`.
-- 2. dw.vw_monitorizacao_modelo (RM7, só retrospetiva; regra da P-08 em docs/ideias.md): por tipo × modelo ×
--    horizonte do nível atributo, cada janela de 4 origens consecutivas com alvo observado, com o MAE do modelo e o
--    do sazonal ingénuo nas mesmas linhas. O cartão do dashboard 4 mostra a última janela de cada série. Não cria
--    tabela nem reexecuta a análise.
-- 3. dw.vw_loja_semana ganha a coluna produtos_vendidos_em_alerta (dashboard 7: «% dos produtos vendidos em
--    alerta»). O script 15 já está aplicado e não se edita (ETL-09): a vista é redefinida aqui, com as colunas
--    antigas na mesma ordem e a nova no fim.
--
-- As vistas correm com os privilégios do dono (dw); o Metabase lê-as com metabase_leitura (src/metabase/
-- OBJETOS_LEITURA). Aplicado por src/bootstrap/criar_dw.py (criação nova ou --atualizar). Não altera dados.
-- =====================================================================================================================

-- ---------------------------------------------------------- 1. RO7: execuções falhadas ou presas
-- Limiar de 2 h para «presa em curso»: o mesmo do procedimento «Execuções presas» do README. A etapa mais longa
-- medida (deteção na preparação dos micro-lotes, 504 s) fica muito abaixo, por isso uma execução em curso há mais
-- de 2 h já não está a correr: o processo morreu sem conseguir escrever no DW.
CREATE VIEW dw.vw_execucoes_falhadas AS
WITH ultimo_sucesso AS (
    SELECT processo, etapa, max(execucao_id) AS execucao_id
    FROM ctl.execucao WHERE estado = 'sucesso' GROUP BY 1, 2
),
ultimo_erro AS (
    SELECT DISTINCT ON (execucao_id) execucao_id, tipo
    FROM ctl.erro ORDER BY execucao_id, erro_id DESC
)
SELECT e.execucao_id, e.processo, e.etapa, e.modo, e.data_referencia, e.inicio, e.fim,
       CASE WHEN e.estado = 'falha' THEN 'falha' ELSE 'presa em curso' END::varchar(14) AS situacao,
       round(extract(epoch FROM coalesce(e.fim, now()) - e.inicio)::numeric / 3600, 1) AS horas,
       r.tipo AS tipo_erro,
       (e.estado = 'em_curso' OR s.execucao_id IS NULL OR s.execucao_id < e.execucao_id) AS por_resolver
FROM ctl.execucao e
LEFT JOIN ultimo_sucesso s ON s.processo = e.processo AND s.etapa = e.etapa
LEFT JOIN ultimo_erro r ON r.execucao_id = e.execucao_id
WHERE e.estado = 'falha'
   OR (e.estado = 'em_curso' AND e.inicio < now() - interval '2 hours');

COMMENT ON VIEW dw.vw_execucoes_falhadas IS
  'Execuções do ETL e da análise que pedem atenção (RO7): estado falha, ou em_curso há mais de 2 h (presa: o '
  'processo morreu sem escrever no DW). por_resolver = presa, ou falha sem sucesso posterior da mesma etapa. Só o '
  'tipo do erro, sem mensagem, parâmetros nem traceback (ficam em ctl.erro). Aviso passivo: com o DW parado nada '
  'chega aqui';
COMMENT ON COLUMN dw.vw_execucoes_falhadas.horas IS 'Duração até ao fim, ou até agora se ainda está em_curso';

-- ---------------------------------------------------------- 2. RM7: monitorização retrospetiva dos modelos
-- Regra da P-08, fixa e sem parâmetros livres: a janela que termina na origem o_k junta as origens o_k-3 a o_k da
-- série (as 3 primeiras origens não fecham janela); o MAE é a soma dos erros de todas as linhas das 4 origens a
-- dividir pelo número de linhas, e não a média dos MAE por origem. «deriva» quer dizer só que o modelo deixou de
-- bater o sazonal ingénuo na janela; não é um teste estatístico nem compara o modelo com o seu desempenho anterior.
-- O período usa a fronteira da avaliação publicada (origem <= 2019-12-16 é «2019», como no script 10).
CREATE VIEW dw.vw_monitorizacao_modelo AS
WITH pares AS (
    SELECT m.nivel AS tipo, m.codigo AS modelo_codigo, m.nome AS modelo_nome, f.horizonte_semanas AS horizonte,
           o.data AS origem, fa.data AS alvo_fim, f.execucao_id,
           abs(f.valor_previsto - f.valor_real) AS erro, abs(b.valor_previsto - b.valor_real) AS erro_b0
    FROM dw.fact_previsao f
    JOIN dw.dim_modelo m ON m.modelo_key = f.modelo_key AND m.nivel <> 'produto' AND m.versao = 1
                        AND m.codigo <> 'A_B0_PURO'
    JOIN dw.fact_previsao b ON b.atributo_key = f.atributo_key AND b.data_origem_key = f.data_origem_key
                           AND b.data_alvo_inicio_key = f.data_alvo_inicio_key
                           AND b.horizonte_semanas = f.horizonte_semanas
    JOIN dw.dim_modelo mb ON mb.modelo_key = b.modelo_key AND mb.codigo = 'A_B0_PURO' AND mb.nivel = m.nivel
                         AND mb.versao = 1
    JOIN dw.dim_data o ON o.data_key = f.data_origem_key
    JOIN dw.dim_data fa ON fa.data_key = f.data_alvo_fim_key
    WHERE f.valor_real IS NOT NULL AND b.valor_real IS NOT NULL
),
por_origem AS (
    SELECT tipo, modelo_codigo, min(modelo_nome) AS modelo_nome, horizonte, origem, max(alvo_fim) AS alvo_fim,
           sum(erro) AS soma_erro, sum(erro_b0) AS soma_erro_b0, count(*) AS linhas,
           min(execucao_id) AS execucao_min, max(execucao_id) AS execucao_max
    FROM pares
    GROUP BY tipo, modelo_codigo, horizonte, origem
),
janelas AS (
    SELECT p.*, count(*) OVER w AS n_origens, min(origem) OVER w AS origem_inicial,
           sum(linhas) OVER w AS n, sum(soma_erro) OVER w AS soma_janela, sum(soma_erro_b0) OVER w AS soma_janela_b0,
           min(execucao_min) OVER w AS janela_execucao_min, max(execucao_max) OVER w AS janela_execucao_max
    FROM por_origem p
    WINDOW w AS (PARTITION BY tipo, modelo_codigo, horizonte ORDER BY origem ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)
),
mae AS (
    SELECT j.*, soma_janela / n AS mae_modelo, soma_janela_b0 / n AS mae_referencia
    FROM janelas j WHERE n_origens = 4
)
SELECT tipo, modelo_codigo, modelo_nome, horizonte, origem_inicial, origem AS origem_final,
       alvo_fim + 1 AS data_alerta, n_origens::integer AS n_origens, n::integer AS n,
       mae_modelo AS mae, mae_referencia AS mae_b0_puro, 1 - mae_modelo / nullif(mae_referencia, 0) AS ganho_vs_b0_puro,
       mae_modelo >= mae_referencia AS deriva,
       CASE WHEN origem <= DATE '2019-12-16' THEN '2019'
            WHEN origem_inicial > DATE '2019-12-16' THEN '2019-12-23_a_2020-02'
            ELSE 'transição' END::varchar(25) AS periodo,
       CASE WHEN janela_execucao_min = janela_execucao_max THEN janela_execucao_min END AS execucao_id
FROM mae;

COMMENT ON VIEW dw.vw_monitorizacao_modelo IS
  'Monitorização RETROSPETIVA do nível atributo (RM7, ADR-0025, regra da P-08): por tipo x modelo x horizonte, uma '
  'linha por janela de 4 origens consecutivas com alvo observado (só janelas completas). MAE (escala log) = soma dos '
  'erros das linhas da janela / número de linhas, para o modelo e para o sazonal ingénuo (A_B0_PURO) nas mesmas '
  'linhas (atributo, origem, semana-alvo). deriva = MAE do modelo >= MAE da referência, sem margem. Não é um teste '
  'estatístico nem compara o modelo com o seu desempenho anterior. Não há previsões prospetivas: o nível atributo só '
  'guarda previsões com o alvo já observado';
COMMENT ON COLUMN dw.vw_monitorizacao_modelo.data_alerta IS
  'Dia seguinte ao fim da semana-alvo da última origem: a 1.ª data em que o alerta podia ser dado';
COMMENT ON COLUMN dw.vw_monitorizacao_modelo.periodo IS
  '2019 (as 4 origens até 2019-12-16), 2019-12-23_a_2020-02 (as 4 depois) ou transição (misturam os dois)';
COMMENT ON COLUMN dw.vw_monitorizacao_modelo.execucao_id IS
  'Execução das linhas da janela; NULL se a janela juntar linhas de mais do que uma execução';

-- ---------------------------------------------------------- 3. dashboard 7: produtos vendidos em alerta
-- Igual à vista do script 15, com a origem de cada atividade marcada (venda ou reposição) para contar à parte os
-- produtos em alerta que a loja vendeu.
CREATE OR REPLACE VIEW dw.vw_loja_semana AS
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
    SELECT c.loja_key, d.inicio_semana AS semana, c.produto_key, true AS vendido
    FROM dw.fact_compra c JOIN dw.dim_data d USING (data_key)
    WHERE NOT c.cliente_anomalo AND NOT c.fora_periodo AND c.produto_key IN (SELECT produto_key FROM alerta)
    UNION
    SELECT r.loja_key, d.data, r.produto_key, false
    FROM dw.fact_reposicao r JOIN dw.dim_data d USING (data_key)
    WHERE NOT r.fora_periodo AND r.produto_key IN (SELECT produto_key FROM alerta)
),
em_alerta AS (
    SELECT a.loja_key, a.semana, count(DISTINCT a.produto_key)::integer AS produtos,
           (count(DISTINCT a.produto_key) FILTER (WHERE a.vendido))::integer AS vendidos
    FROM atividade a JOIN alerta l ON l.produto_key = a.produto_key AND a.semana >= l.inicio AND a.semana <= l.fim
    GROUP BY 1, 2
)
SELECT l.loja_id, s.semana,
       coalesce(t.unidades, 0) AS unidades_vendidas, coalesce(t.linhas, 0) AS linhas_taloes,
       coalesce(t.produtos, 0) AS produtos_vendidos,
       coalesce(r.unidades, 0) AS unidades_repostas, coalesce(r.produtos, 0) AS produtos_repostos,
       coalesce(e.produtos, 0) AS produtos_em_alerta,
       coalesce(e.vendidos, 0) AS produtos_vendidos_em_alerta
FROM (SELECT loja_key, semana FROM taloes UNION SELECT loja_key, semana FROM reposicoes) s
JOIN dw.dim_loja l ON l.loja_key = s.loja_key
LEFT JOIN taloes t ON t.loja_key = s.loja_key AND t.semana = s.semana
LEFT JOIN reposicoes r ON r.loja_key = s.loja_key AND r.semana = s.semana
LEFT JOIN em_alerta e ON e.loja_key = s.loja_key AND e.semana = s.semana
WHERE s.loja_key > 0;

COMMENT ON VIEW dw.vw_loja_semana IS
  'Loja x semana (segunda-feira) para o planeamento e a reposição (D-12, RSD7): unidades dos TALÕES de clientes '
  'fidelizados (sem anómalos nem fora do período), reposições e produtos com alerta do M2 ativos na loja (vendidos '
  'ou repostos, entre a origem e o fim do alvo do alerta). Sem identificadores de cliente. Não é o total de vendas. '
  'Redefinida no script 18 (produtos_vendidos_em_alerta)';
COMMENT ON COLUMN dw.vw_loja_semana.produtos_vendidos_em_alerta IS
  'Dos produtos_em_alerta, os que a loja vendeu nos talões dessa semana (os outros só foram repostos)';
