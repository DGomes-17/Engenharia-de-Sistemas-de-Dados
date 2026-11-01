-- =====================================================================================
-- visuelle_dw — Fase 5: camada analítica `ml` (tabelas de trabalho REGENERÁVEIS)
--
-- Reconstruídas por src/main_analise.py a partir do esquema dw, à data de referência da análise.
-- Não são consultadas pelo Metabase (que lê só o esquema dw). Não toca na origem.
-- =====================================================================================

-- ---------------------------------------------------------- painel par x semana (definição B, C2)
CREATE TABLE ml.painel_par_semana (
    produto_key            integer  NOT NULL REFERENCES dw.dim_produto (produto_key),
    loja_key               integer  NOT NULL REFERENCES dw.dim_loja (loja_key),
    data_key               integer  NOT NULL REFERENCES dw.dim_data (data_key),
    semana_ciclo           smallint NOT NULL CHECK (semana_ciclo >= 0),
    unidades_fidelizadas   integer  NOT NULL CHECK (unidades_fidelizadas >= 0),
    PRIMARY KEY (produto_key, loja_key, data_key)
);
COMMENT ON TABLE ml.painel_par_semana IS
  'Pares produto x loja nas semanas ativas, COM ZEROS: 12 semanas a partir da segunda-feira seguinte à 1.ª '
  'reposição (C2). Unidades = talões de clientes fidelizados (sem clientes anómalos). Só semanas já terminadas '
  'na data de referência. Base do denominador (pares ativos) dos indicadores por atributo';
CREATE INDEX ix_painel_data ON ml.painel_par_semana (data_key);

-- ---------------------------------------------------------- variáveis D+14 por produto
CREATE TABLE ml.variaveis_produto_d14 (
    produto_key            integer          PRIMARY KEY REFERENCES dw.dim_produto (produto_key),
    data_lancamento        date             NOT NULL,
    origem_lancamento      varchar(20)      NOT NULL CHECK (origem_lancamento IN ('reposicao', 'primeira_compra')),
    data_origem            date             NOT NULL,
    categoria_key          integer          NOT NULL,
    cor_key                integer          NOT NULL,
    tecido_key             integer          NOT NULL,
    mes                    smallint         NOT NULL,
    lojas_abastecidas      integer          NOT NULL,
    stock_inicial          integer          NOT NULL,
    tal_d1_7               integer          NOT NULL,
    tal_d8_14              integer          NOT NULL,
    lojas_com_venda        integer          NOT NULL,
    aceleracao             double precision NOT NULL,
    tal_por_loja           double precision NOT NULL,
    venda_sobre_stock      double precision NOT NULL,
    gt_categoria_nivel     double precision,
    gt_categoria_homologo  double precision,
    gt_cor_nivel           double precision,
    gt_cor_homologo        double precision,
    gt_tecido_nivel        double precision,
    gt_tecido_homologo     double precision,
    data_max_informacao    timestamp,
    data_fim_alvo          date             NOT NULL,
    alvo_d14_d84           integer,
    CHECK (data_origem = data_lancamento + 14),
    CHECK (data_fim_alvo = data_origem + 69),
    CHECK (data_max_informacao IS NULL OR data_max_informacao < data_origem)
);
COMMENT ON TABLE ml.variaveis_produto_d14 IS
  'Variáveis de cada produto conhecidas em D+14 (origem = lançamento + 14 dias) e alvo (unidades fidelizadas '
  'de D+14 a D+83, todas as lojas). Sem preço, release_date nem pertença ao relatório de vendas (C1)';
COMMENT ON COLUMN ml.variaveis_produto_d14.data_max_informacao IS
  'Instante mais recente de qualquer dado usado nas variáveis (talões, fim da semana de reposição ou do Google Trends); tem de ser < data_origem';
COMMENT ON COLUMN ml.variaveis_produto_d14.alvo_d14_d84 IS 'NULL se o período-alvo ainda não terminou ou passa de 2020-02-23 (fora do período de análise)';

-- ---------------------------------------------------------- resultados das análises (para o relatório)
CREATE TABLE ml.avaliacao_deteccao (
    variante       varchar(30)      NOT NULL,
    modelo_codigo  varchar(30)      NOT NULL,
    data_corte     date             NOT NULL,
    n_treino       integer          NOT NULL,
    n_teste        integer          NOT NULL,
    wape           double precision,
    spearman       double precision,
    prec_top10     double precision,
    execucao_id    bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (variante, modelo_codigo, data_corte)
);
COMMENT ON TABLE ml.avaliacao_deteccao IS
  'Métricas da deteção precoce por corte da origem móvel (só produtos com alvo conhecido). Variante "oficial" = '
  'lançamento à 1.ª reposição + 7 dias (é a que alimenta fact_previsao); "lancamento_mais_0" = sensibilidade C2';

CREATE TABLE ml.sensibilidade_par_ativo (
    desfasamento_dias     smallint         NOT NULL,
    semanas_ativas        smallint         NOT NULL,
    cobertura_unidades    double precision NOT NULL,
    celulas_cobertas      integer          NOT NULL,
    correlacao_com_base   double precision,
    mae_sazonal_2019      double precision,
    execucao_id           bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (desfasamento_dias, semanas_ativas)
);
COMMENT ON TABLE ml.sensibilidade_par_ativo IS
  'Sensibilidade da definição de par ativo (C2): desfasamento 0/7/14 dias x 8/12/16 semanas. Cobertura = '
  'unidades dos talões dentro das janelas / total; correlação do log da intensidade (atributo x semana) com a '
  'definição base (7 dias, 12 semanas); MAE do sazonal ingénuo a 1 semana em 2019 (categorias)';
