-- Programa de excelência (15/12/2026), item E02 — consulta SÓ DE LEITURA ao DW (visuelle_dw).
-- Fonte do parágrafo «Comparações múltiplas» do cap. 7 (§7.5, «Validade da avaliação»):
--   a Tabela 7.9 tem 27 IC de 95% (3 tipos × 3 horizontes × momentum, Google Trends e ETS, origens de 2019);
--   sob a hipótese nula global, esperar-se-ia que 0,05 × 27 ≈ 1,4 excluíssem o 0 por acaso;
--   na tabela, 12 dos 27 excluem o 0.
-- Correr: docker exec -i visuelle-postgres_dw-1 psql -U dw -d visuelle_dw -f - < docs/auditoria/2026-12-14-excelencia/e02_multiplicidade.sql
-- Resultado a 2026-12-15: n_ic = 27, excluem_0 = 12, esperado_h0 = 1.35.
SELECT count(*)                                              AS n_ic,
       count(*) FILTER (WHERE ic95_inf > 0 OR ic95_sup < 0)  AS excluem_0,
       round(0.05 * count(*), 2)                             AS esperado_h0
FROM ml.comparacao_atributo
WHERE periodo = '2019'
  AND modelo_codigo IN ('A_MOMENTUM', 'A_GT', 'A_ETS');
