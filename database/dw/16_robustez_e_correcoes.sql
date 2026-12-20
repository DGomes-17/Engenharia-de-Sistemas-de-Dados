-- =====================================================================================
-- visuelle_dw — auditoria final (2026-12-10): robustez da deteção precoce e correções de documentação
--
-- 1. Duas tabelas ml, regeneradas por src/analise/experiencia_robustez.py (pré-registo P-04 a P-06 em
--    docs/ideias.md; emenda ao ADR-0010): os IC das diferenças entre modelos e as leituras pré-registadas.
--    As métricas por corte da experiência ficam em ml.avaliacao_deteccao, nas variantes retroativo_2018 e
--    referencia_2019.
-- 2. Comentários corrigidos sem reaplicar os scripts já aplicados (ETL-09: um script aplicado não muda):
--    escala do Google Trends (ADR-0021), H-02 (limiar fora da dobra), período-alvo D+14 a D+83 (ML-07) e o texto da
--    regra Q01 (ETL-12).
--
-- Aplicado por src/bootstrap/criar_dw.py (criação nova: depois de 01–15; DW existente: --atualizar).
-- =====================================================================================

-- ---------------------------------------------------------- 1. robustez da deteção precoce
CREATE TABLE ml.robustez_deteccao (
    periodo          varchar(4)       NOT NULL CHECK (periodo IN ('2018', '2019')),
    modelo_a         varchar(30)      NOT NULL,
    modelo_b         varchar(30)      NOT NULL,
    metrica          varchar(12)      NOT NULL CHECK (metrica IN ('wape', 'spearman', 'prec_top10')),
    n_cortes         smallint         NOT NULL CHECK (n_cortes > 0),
    n_teste          integer          NOT NULL CHECK (n_teste > 0),
    media_a          double precision,
    media_b          double precision,
    diferenca        double precision,
    ic95_inf         double precision,
    ic95_sup         double precision,
    cortes_a_melhor  smallint         NOT NULL CHECK (cortes_a_melhor BETWEEN 0 AND n_cortes),
    replicas         integer          NOT NULL CHECK (replicas > 0),
    semente          integer          NOT NULL,
    execucao_id      bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (periodo, modelo_a, modelo_b, metrica),
    CHECK (modelo_a <> modelo_b),
    CHECK (ic95_inf IS NULL OR ic95_sup IS NULL OR ic95_inf <= ic95_sup)
);
COMMENT ON TABLE ml.robustez_deteccao IS
  'Experiência isolada (src/analise/experiencia_robustez.py): diferença entre dois modelos de deteção precoce (média '
  'dos cortes de a menos a de b) e IC 95% por bootstrap por conglomerado (semanas de lançamento sorteadas com '
  'reposição dentro de cada corte, o mesmo sorteio para todos os modelos; percentis). Período 2018: cortes '
  '2018-01-01/04-01/07-01/10-01, nunca usados antes; 2019: os cortes oficiais. Não alimenta fact_previsao';
COMMENT ON COLUMN ml.robustez_deteccao.diferenca IS
  'media_a − media_b. Na WAPE, negativa = a melhor; no Spearman e na precisão no top-10%, positiva = a melhor';
COMMENT ON COLUMN ml.robustez_deteccao.cortes_a_melhor IS 'Número de cortes em que o modelo a é melhor do que o b';

CREATE TABLE ml.robustez_leitura (
    hipotese     varchar(20)  NOT NULL,
    periodo      varchar(4)   NOT NULL CHECK (periodo IN ('2018', '2019')),
    regra        text         NOT NULL,
    resultado    text         NOT NULL,
    detalhe      text         NOT NULL,
    execucao_id  bigint       NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (hipotese, periodo, regra)
);
COMMENT ON TABLE ml.robustez_leitura IS
  'Regras de leitura pré-registadas (docs/ideias.md, P-04 a P-06) aplicadas a ml.robustez_deteccao pelo código: '
  'o texto do relatório sai daqui, seja qual for o resultado';

COMMENT ON TABLE ml.avaliacao_deteccao IS
  'Métricas da deteção precoce por corte da origem móvel (só produtos com alvo conhecido). Variante "oficial" = '
  'lançamento à 1.ª reposição + 7 dias (é a que alimenta fact_previsao); "lancamento_mais_0" = sensibilidade C2 '
  '(etapa deteccao). Experiência de robustez: "retroativo_2018" = os modelos em 4 cortes de 2018 e as referências '
  'R_LOGLINEAR_D14 e R_REGRA_D14; "referencia_2019" = as duas referências nos cortes oficiais. R_REGRA_D14 ordena '
  'pelos talões D1–14 (não está nas unidades do alvo: sem WAPE, sMAPE nem RMSE)';

-- ---------------------------------------------------------- 2. comentários corrigidos
-- Google Trends (ADR-0021): o DW guarda o índice tal como foi distribuído; os modelos reescalam-no em cada origem.
COMMENT ON TABLE dw.fact_interesse_pesquisa IS
  'Interesse de pesquisa no Google Trends (grão: atributo x semana; data_key = segunda-feira de início da semana). '
  'Índice RELATIVO 0–100 normalizado por série NA ESCALA DA VERSÃO DISTRIBUÍDA do Visuelle 2.0 (100 = máximo de '
  'toda a janela de recolha, incluindo semanas futuras face a uma origem): cópia fiel, para consulta. Os modelos '
  'de produto reescalam-no em cada origem só com semanas já terminadas (ADR-0021). Não é comparável entre termos '
  'nem é uma medida de procura';
COMMENT ON COLUMN ml.variaveis_produto_d14.gt_categoria_nivel IS
  'Média de 4 semanas menos média de 52 semanas do termo, reescalada na origem: 100 / máximo do termo nas semanas '
  'já terminadas (ADR-0021). O mesmo para as outras 5 colunas gt_*';

-- H-02 (emenda ao ADR-0010): o limiar e o percentil saem de previsões fora da dobra do treino.
COMMENT ON COLUMN dw.fact_previsao.percentil_previsto IS
  'Posição da previsão na distribuição das previsões fora da dobra do treino (5 dobras, semente fixa; conhecida '
  'na origem)';
COMMENT ON COLUMN dw.fact_previsao.classe_alerta IS
  'aceleracao_forte = previsão >= percentil 90 das previsões fora da dobra do treino (H-02)';

-- ML-07: o período-alvo do produto é D+14 a D+83, inclusive (70 dias, 10 semanas).
COMMENT ON TABLE dw.fact_previsao IS
  'Previsões e alertas (grão: modelo x entidade x origem x período-alvo). Nível produto (Fase 5): unidades '
  'fidelizadas de D+14 a D+83 (inclusive), previstas em D+14; nível categoria/cor/tecido (Fase 6). As métricas são '
  'sempre calculadas por nível (C3)';
COMMENT ON COLUMN dw.fact_previsao.horizonte_semanas IS
  'Produto: 10 (D+14 a D+83, inclusive). Atributo: 1, 4 ou 8 semanas depois da origem';

-- ETL-12: o indicador da regra Q01 chama-se unidades_negativas (06_factos_internos.sql).
UPDATE ctl.regra_qualidade
   SET tratamento = 'Mantém unidades líquidas; unidades válidas = 0; indicador unidades_negativas'
 WHERE codigo = 'Q01';
