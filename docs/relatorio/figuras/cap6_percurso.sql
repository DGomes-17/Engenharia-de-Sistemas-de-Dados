-- Consultas (só de leitura) que dão a Tabela «Percurso de dois talões, do CSV ao cartão e à quarentena» do
-- Capítulo 6 (secção 6.1, «Percurso dos dados pelas camadas», <tab-6-percurso>). Corridas a 2026-12-15 sobre o DW
-- principal da execução final de 2026-12-10 (referência 2020-02-24):
--   docker exec -i visuelle-postgres_dw-1 psql -U dw -d visuelle_dw -x < docs/relatorio/figuras/cap6_percurso.sql
-- Nenhuma consulta devolve o cliente_id (na quarentena, o registo sai sem essa chave).
--
-- É uma ilustração, não uma prova: a prova da integração é a reconciliação em totais (secção 6.8, <sec-6-8>).
--
-- Regra de escolha, escrita antes de ver as linhas (para o talão não ser escolhido a dedo):
--   talão A = o primeiro talão (por data e hora, depois linha_id), sem cliente anómalo, do produto 3929 (o acerto do
--             Capítulo 1, <tab-1-6>) no 8.º dia desde o lançamento, o 1.º dia da 2.ª semana, que alimenta tal_d8_14;
--   talão B = o único talão rejeitado pela Q03 (duplicado exato), linha_id 2502313.
--
-- Os dois primeiros passos ficam fora do DW e não são consultas a este ficheiro:
--   CSV:    a linha n.º linha_id + 1 de customer_data.csv (a 1.ª é o cabeçalho; DADOS_ORIGEM_DIR do .env), sem a
--           1.ª coluna (cliente):  sed -n '1840940p;1910912p;2502314p' ../visuelle2/customer_data.csv | cut -d, -f2-
--   Origem: na base visuelle_origem (postgres_origem), também só de leitura:
--           SELECT linha_id, loja_id, produto_id, data_hora, quantidade
--           FROM origem.compra_cliente WHERE linha_id IN (1840939, 1910911, 2502313) ORDER BY linha_id;
--
-- Resultado (2026-12-15):
--   CSV e origem: 1840939 = loja 3, produto 3929, 2019-03-04 10:24:18, 1 unidade; 1910911 e 2502313 = loja 8,
--     produto 3848, 2019-07-19 19:15:45, 1 unidade (iguais em todas as colunas, cliente incluído).
--   raw: as três linhas, execucao_id 3 (fact_compra, carga inicial, referência 2020-02-24).
--   stg: 0 linhas hoje (transitória); a execução 3 registou lidas 3 150 685, stg 3 150 684, q_Q03 = 1.
--   facto: 1840939 com data_key 20190304, produto_key 3929, loja_key 4, 1 unidade, indicadores falsos; 1910911 no
--     facto (loja_key 9); 2502313 ausente.
--   painel: par 3929 x loja_key 4, semana 2019-03-04, semana_ciclo 1 (2.ª semana ativa), 2 unidades.
--   tendência (semana 2019-03-04): printed shirt 813 unidades / 746 pares = 1,090; black 6 321 / 12 633 = 0,500;
--     cotton 1 081 / 1 950 = 0,554 (iguais à recontagem a partir do painel).
--   variáveis D14: lançamento 2019-02-25, origem 2019-03-11, informação até 2019-03-10; tal_d1_7 95, tal_d8_14 137
--     (igual à recontagem), 69 lojas com venda; alvo dos dias 14 a 83 (até 2019-05-19) = 1 966.
--   previsão: P_M2_TALOES, origem 2019-03-11, 762,7 unidades, percentil 0,974, aceleracao_forte, valor_real 1 966,
--     execução 98.
--   cartão «Produtos em alerta» (dashboard 2): 3929, previsto 763, percentil 97,4%, observado 1 966.
--   quarentena: Q03, origem.compra_cliente -> dw.fact_compra, chave 2502313, duplicado_de 1910911, execução 3,
--     por resolver; cartão «Quarentena por regra de qualidade» (dashboard 6): Q03 com 1 problema.

-- 0. Aplicação da regra de escolha do talão A (tem de dar o linha_id 1840939).
SELECT f.linha_id, f.data_hora, l.loja_id, f.unidades_fidelizadas, v.data_lancamento + 7 AS dia_8
FROM dw.fact_compra f
JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_loja l USING (loja_key)
JOIN ml.variaveis_produto_d14 v USING (produto_key)
WHERE p.produto_id = 3929 AND NOT f.cliente_anomalo AND f.data_hora::date = v.data_lancamento + 7
ORDER BY f.data_hora, f.linha_id
LIMIT 1;

-- 1. raw: o incremento extraído, sem alterações (talão A, talão B e a 1.ª ocorrência de B).
SELECT execucao_id, linha_id, loja_id, produto_id, data_hora, quantidade
FROM raw.compra_cliente
WHERE linha_id IN (1840939, 1910911, 2502313)
ORDER BY linha_id;

-- 2. stg é transitória (vazia depois das cargas); a passagem fica no registo da execução que carregou o talão.
SELECT (SELECT count(*) FROM stg.compra_cliente) AS linhas_stg_hoje,
       e.execucao_id, e.etapa, e.modo, e.data_referencia, e.linhas_lidas, e.linhas_carregadas,
       e.linhas_quarentena, e.mensagem
FROM ctl.execucao e
WHERE e.execucao_id = (SELECT min(execucao_id) FROM raw.compra_cliente WHERE linha_id = 1840939);

-- 3. dw.fact_compra: chaves substitutas obtidas por junção com as dimensões; 2502313 não aparece.
SELECT f.linha_id, f.data_key, f.produto_key, p.produto_id, f.loja_key, l.loja_id, f.data_hora,
       f.unidades_fidelizadas, f.cliente_anomalo, f.cliente_desconhecido, f.fora_periodo, f.execucao_id
FROM dw.fact_compra f
JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_loja l USING (loja_key)
WHERE f.linha_id IN (1840939, 1910911, 2502313)
ORDER BY f.linha_id;

-- 4. ml.painel_par_semana: a semana ativa do par (produto x loja) que contém o talão A.
SELECT ps.produto_key, ps.loja_key, s.data AS semana, ps.semana_ciclo, ps.unidades_fidelizadas
FROM dw.fact_compra f
JOIN dw.dim_data d ON d.data_key = f.data_key
JOIN dw.dim_data s ON s.data = d.inicio_semana
JOIN ml.painel_par_semana ps
  ON ps.produto_key = f.produto_key AND ps.loja_key = f.loja_key AND ps.data_key = s.data_key
WHERE f.linha_id = 1840939;

-- 5. dw.fact_tendencia_atributo: a semana do talão A nos três atributos do produto, com a recontagem a partir do
--    painel (unidades e pares ativos têm de coincidir com os guardados).
SELECT a.tipo, a.valor, s.data AS semana, t.pares_ativos, t.unidades_fidelizadas_ativas,
       round(t.intensidade::numeric, 3) AS intensidade, t.cobertura_suficiente, t.alerta, t.execucao_id,
       (SELECT count(*) FROM ml.painel_par_semana pp JOIN dw.dim_produto q USING (produto_key)
        WHERE pp.data_key = t.data_key AND t.atributo_key IN (q.categoria_key, q.cor_key, q.tecido_key))
         AS pares_recontados,
       (SELECT sum(pp.unidades_fidelizadas) FROM ml.painel_par_semana pp JOIN dw.dim_produto q USING (produto_key)
        WHERE pp.data_key = t.data_key AND t.atributo_key IN (q.categoria_key, q.cor_key, q.tecido_key))
         AS unidades_recontadas
FROM dw.fact_compra f
JOIN dw.dim_produto p USING (produto_key)
JOIN dw.dim_data d ON d.data_key = f.data_key
JOIN dw.dim_data s ON s.data = d.inicio_semana
JOIN dw.fact_tendencia_atributo t
  ON t.data_key = s.data_key AND t.atributo_key IN (p.categoria_key, p.cor_key, p.tecido_key)
JOIN dw.dim_atributo a ON a.atributo_key = t.atributo_key
WHERE f.linha_id = 1840939
ORDER BY a.tipo;

-- 6. ml.variaveis_produto_d14: o talão A cai em [lançamento + 7, origem), logo em tal_d8_14, e não no alvo
--    [origem, origem + 70). tal_d8_14_recontado soma os talões sem clientes anómalos dessa janela.
SELECT v.produto_key, v.data_lancamento, v.data_origem, v.data_max_informacao, v.tal_d1_7, v.tal_d8_14,
       (SELECT sum(c.unidades_fidelizadas) FROM dw.fact_compra c
        WHERE c.produto_key = v.produto_key AND NOT c.cliente_anomalo
          AND c.data_hora >= v.data_lancamento + 7 AND c.data_hora < v.data_origem) AS tal_d8_14_recontado,
       v.lojas_com_venda, v.lojas_abastecidas, v.stock_inicial, round(v.aceleracao::numeric, 3) AS aceleracao,
       v.data_fim_alvo, v.alvo_d14_d84
FROM ml.variaveis_produto_d14 v
WHERE v.produto_key = (SELECT produto_key FROM dw.fact_compra WHERE linha_id = 1840939);

-- 7. dw.fact_previsao: a previsão do M2 ao dia 14 para o produto do talão A.
SELECT m.codigo, dor.data AS origem, dfa.data AS fim_alvo, f.horizonte_semanas,
       round(f.valor_previsto::numeric, 1) AS previsto, round(f.percentil_previsto::numeric, 3) AS percentil,
       f.classe_alerta, f.valor_real, f.execucao_id
FROM dw.fact_previsao f
JOIN dw.dim_modelo m USING (modelo_key)
JOIN dw.dim_data dor ON dor.data_key = f.data_origem_key
JOIN dw.dim_data dfa ON dfa.data_key = f.data_alvo_fim_key
WHERE m.codigo = 'P_M2_TALOES'
  AND f.produto_key = (SELECT produto_key FROM dw.fact_compra WHERE linha_id = 1840939);

-- 8. Cartão «Produtos em alerta» do dashboard 2: a consulta [p_lista] de database/queries/02_deteccao_precoce.sql,
--    com {{modelo_produto}} = 'P_M2_TALOES' (o valor por omissão) e sem os filtros opcionais; só a linha do 3929.
SELECT * FROM (
  SELECT pr.produto_id AS "Produto", c.valor AS "Categoria", co.valor AS "Cor", te.valor AS "Tecido",
         pr.estacao AS "Estação", pr.data_lancamento_ref AS "Lançamento (aprox.)", o.data AS "Data do alerta (D+14)",
         round(f.valor_previsto::numeric) AS "Previsto (unid.)",
         round((100 * f.percentil_previsto)::numeric, 1) AS "Percentil (%)", f.valor_real AS "Observado (unid.)"
  FROM dw.fact_previsao f JOIN dw.dim_modelo m USING (modelo_key) JOIN dw.dim_produto pr USING (produto_key)
  JOIN dw.dim_atributo c ON c.atributo_key = pr.categoria_key JOIN dw.dim_atributo co ON co.atributo_key = pr.cor_key
  JOIN dw.dim_atributo te ON te.atributo_key = pr.tecido_key JOIN dw.dim_data o ON o.data_key = f.data_origem_key
  WHERE m.nivel = 'produto' AND m.codigo = 'P_M2_TALOES' AND f.classe_alerta = 'aceleracao_forte'
) cartao
WHERE "Produto" = 3929;

-- 9. ctl.quarentena: o talão B, com o registo original sem o cliente_id.
SELECT quarentena_id, execucao_id, regra, fonte, tabela_destino, chave_origem,
       registo - 'cliente_id' AS registo_sem_cliente, resolvido
FROM ctl.quarentena
WHERE regra = 'Q03';

-- 10. Cartão «Quarentena por regra de qualidade» do dashboard 6 ([q_quarentena] de
--     database/queries/06_qualidade_dados.sql): a linha da Q03.
SELECT regra AS "Regra", descricao AS "Descrição", acao AS "Ação", fonte AS "Fonte", tabela_destino AS "Destino",
       problemas AS "Problemas"
FROM dw.vw_qualidade_quarentena
WHERE regra = 'Q03';
