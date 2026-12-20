-- Consulta (só de leitura) que dá o exemplo trabalhado dos indicadores de tendência no Capítulo 7 (secção 7.1,
-- «Exemplo: uma linha de dw.fact_tendencia_atributo», eq. (7.1) a (7.7)). Corrida a 2026-12-15 sobre o DW da execução
-- final de 2026-12-10 (referência 2020-02-24):
--   docker exec -i visuelle-postgres_dw-1 psql -U dw -d visuelle_dw -x < docs/relatorio/figuras/cap7_exemplo_indicadores.sql
--
-- Regra de escolha, escrita neste ficheiro antes de correr a consulta (para o exemplo não ser escolhido a dedo):
--   atributo = a categoria com mais unidades dos talões dos pares ativos, somadas em todas as semanas do DW (é a
--              ordem que o cartão «Intensidade semanal» do dashboard 1 usa para escolher as séries por omissão);
--   semana   = a última semana com alerta dessa categoria (alerta <> 'normal'); se não houver nenhuma, a última
--              semana com z-score.
--
-- A consulta lê a linha guardada no facto e recalcula, só com SQL, o crescimento homólogo (eq. 7.2) e o z-score
-- robusto (eq. 7.6): mediana e MAD dos resíduos das 52 semanas anteriores (sem a própria semana), com pelo menos 26
-- valores, como em src/analise/indicadores.py (_zscore_robusto). As colunas *_recalculado têm de coincidir com as
-- guardadas (diferença da ordem de 1e-15).
--
-- Resultado (2026-12-15): categoria long sleeve (427 473 unidades), semana 2020-01-27, 2 730 unidades em 6 675 pares
-- ativos; intensidade 0,409 (0,248 na mesma semana de 2019); crescimento homólogo 0,431 (exp(g) - 1 = +53,9%; sem o
-- epsilon, a intensidade subiu 64,7%); 52 semanas de base, mediana -0,028, MAD 0,098, MAD escalado 0,145; z = 3,17
-- (subida_anomala), igual ao recalculado; momentum a 14 dias 0,404 e aceleração 0,475. A última semana da série é
-- 2020-02-17: das 4 semanas seguintes ao alerta, a de 2020-02-24 ainda não terminou à data de referência, por isso
-- este alerta não entra na persistência (src/analise/avaliacao_alertas.py, persistencia_por_semana: só contam as
-- semanas cujas 4 seguintes já terminaram).
WITH cat AS (
  SELECT t.atributo_key, a.valor, sum(t.unidades_fidelizadas_ativas) AS unidades_total
  FROM dw.fact_tendencia_atributo t
  JOIN dw.dim_atributo a USING (atributo_key)
  WHERE a.tipo = 'categoria'
  GROUP BY t.atributo_key, a.valor
  ORDER BY unidades_total DESC
  LIMIT 1
), serie AS (
  SELECT t.*, d.data AS semana
  FROM dw.fact_tendencia_atributo t
  JOIN dw.dim_data d USING (data_key)
  WHERE t.atributo_key = (SELECT atributo_key FROM cat)
), escolhida AS (
  SELECT coalesce((SELECT max(semana) FROM serie WHERE alerta IN ('subida_anomala', 'queda_anomala')),
                  (SELECT max(semana) FROM serie WHERE zscore_anomalia IS NOT NULL)) AS semana
), hist AS (
  SELECT h.crescimento_homologo AS g
  FROM serie h, escolhida e
  WHERE h.semana BETWEEN e.semana - 364 AND e.semana - 7
    AND h.crescimento_homologo IS NOT NULL
), med AS (
  SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY g) AS mediana, count(*) AS n_semanas_base FROM hist
), mad AS (
  SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY abs(h.g - m.mediana)) AS mad FROM hist h, med m
)
SELECT c.valor AS categoria, c.unidades_total, s.semana, s.pares_ativos, s.unidades_fidelizadas_ativas,
       s.intensidade, a.intensidade AS intensidade_52_semanas_antes,
       s.crescimento_homologo,
       ln(s.intensidade + 0.05) - ln(a.intensidade + 0.05) AS crescimento_recalculado,
       exp(s.crescimento_homologo) - 1 AS crescimento_em_percentagem,
       s.intensidade / a.intensidade - 1 AS subida_da_intensidade_sem_epsilon,
       m.n_semanas_base, m.mediana, d.mad, 1.4826 * d.mad AS mad_escalado,
       s.zscore_anomalia,
       (s.crescimento_homologo - m.mediana) / (1.4826 * d.mad) AS zscore_recalculado,
       s.alerta, s.momentum_14d, s.aceleracao_7d,
       (SELECT max(semana) FROM serie) AS ultima_semana_da_serie
FROM cat c, escolhida e, med m, mad d, serie s
LEFT JOIN serie a ON a.semana = s.semana - 364
WHERE s.semana = e.semana;
