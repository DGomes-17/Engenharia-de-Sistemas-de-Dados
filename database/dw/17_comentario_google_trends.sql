-- =====================================================================================================================
-- 17 — Correção do comentário do Google Trends (verificação final de 11/12/2026, achado D12-01)
-- O script 16 descrevia o índice como «100 = máximo de toda a janela de recolha» em cada termo. Nos dados, 13 dos
-- 93 termos com valores nunca chegam a 100 (o máximo fica entre 27 e 98). O 16 já está aplicado e não se edita
-- (achado ETL-09): a correção vem neste script. Só muda o comentário; os dados e os modelos não mudam (a escala de
-- cada termo é uma constante, e os modelos reescalam-na em cada origem, ADR-0021).
-- =====================================================================================================================

COMMENT ON TABLE dw.fact_interesse_pesquisa IS
  'Interesse de pesquisa no Google Trends (grão: atributo x semana; data_key = segunda-feira de início da semana). '
  'Índice RELATIVO 0–100 tal como distribuído no Visuelle 2.0: a escala de cada termo é uma constante fixada pela '
  'janela de recolha, que inclui semanas futuras face a uma origem (em 80 dos 93 termos com dados o máximo é 100; '
  'nos outros 13 fica entre 27 e 98). Cópia fiel, para consulta. Os modelos de produto reescalam-no em cada origem '
  'só com semanas já terminadas (ADR-0021). Não é comparável entre termos nem é uma medida de procura';
