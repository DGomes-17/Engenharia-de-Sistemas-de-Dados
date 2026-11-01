-- =====================================================================================
-- visuelle_dw — Fase 5: factos analíticos (derivados), publicados para o Metabase
--
--   fact_tendencia_atributo  atributo x semana: intensidade, crescimento, momentum, aceleração,
--                            anomalia (z-score robusto) e interesse de pesquisa (só descritivo)
--   fact_previsao            modelo x entidade x origem x período-alvo. Nesta fase: alertas e
--                            previsões por PRODUTO (deteção precoce, D+14). A Fase 6 acrescenta as
--                            previsões por categoria/cor/tecido na mesma tabela (decisão C3).
--
-- Fonte: SÓ talões de clientes fidelizados (dw.fact_compra, sem clientes anómalos) e reposições
-- (pares ativos). fact_relatorio_vendas NUNCA é usado nem somado aqui.
-- Aplicado por src/bootstrap/criar_dw.py (criação nova ou --atualizar). Não toca na origem.
-- =====================================================================================

-- ---------------------------------------------------------- fact_tendencia_atributo
CREATE TABLE dw.fact_tendencia_atributo (
    atributo_key                 integer          NOT NULL REFERENCES dw.dim_atributo (atributo_key),
    data_key                     integer          NOT NULL REFERENCES dw.dim_data (data_key),
    pares_ativos                 integer          NOT NULL CHECK (pares_ativos >= 0),
    unidades_fidelizadas_ativas  integer          NOT NULL CHECK (unidades_fidelizadas_ativas >= 0),
    cobertura_suficiente         boolean          NOT NULL,
    intensidade                  double precision,
    crescimento_homologo         double precision,
    momentum_14d                 double precision,
    aceleracao_7d                double precision,
    residuo_sazonal              double precision,
    zscore_anomalia              double precision,
    alerta                       varchar(14)      CHECK (alerta IN ('normal', 'subida_anomala', 'queda_anomala')),
    interesse_homologo_gt        double precision,
    execucao_id                  bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (atributo_key, data_key),
    CHECK (atributo_key > 0),
    CHECK (cobertura_suficiente = (intensidade IS NOT NULL)),
    CHECK (alerta IS NULL OR zscore_anomalia IS NOT NULL)
);
COMMENT ON TABLE dw.fact_tendencia_atributo IS
  'Indicadores semanais por categoria/cor/tecido (grão: atributo x semana; data_key = segunda-feira). '
  'Calculados SÓ com talões de clientes fidelizados (sem clientes anómalos) e pares ativos. Cada linha usa '
  'apenas informação disponível no fim da sua semana (anti-fuga, C1)';
COMMENT ON COLUMN dw.fact_tendencia_atributo.pares_ativos IS
  'Pares produto x loja ativos na semana (12 semanas a partir da segunda-feira seguinte à 1.ª reposição — C2)';
COMMENT ON COLUMN dw.fact_tendencia_atributo.unidades_fidelizadas_ativas IS 'Unidades dos talões nos pares ativos (numerador da intensidade)';
COMMENT ON COLUMN dw.fact_tendencia_atributo.cobertura_suficiente IS 'Pelo menos 30 pares ativos; sem cobertura os indicadores ficam NULL';
COMMENT ON COLUMN dw.fact_tendencia_atributo.intensidade IS 'Unidades fidelizadas por par ativo (mede a procura sem o efeito do sortido)';
COMMENT ON COLUMN dw.fact_tendencia_atributo.crescimento_homologo IS 'Crescimento face à mesma semana do ano anterior: log((i_t + 0,05) / (i_t-52 + 0,05))';
COMMENT ON COLUMN dw.fact_tendencia_atributo.momentum_14d IS
  'Talões dos últimos 14 dias por par ativo face aos mesmos 14 dias do ano anterior (diferença de logaritmos)';
COMMENT ON COLUMN dw.fact_tendencia_atributo.aceleracao_7d IS 'Momentum a 7 dias menos o momentum a 7 dias da semana anterior';
COMMENT ON COLUMN dw.fact_tendencia_atributo.residuo_sazonal IS 'Igual a crescimento_homologo: resíduo face ao sazonal ingénuo (mesma semana do ano anterior)';
COMMENT ON COLUMN dw.fact_tendencia_atributo.zscore_anomalia IS
  'Z-score robusto do resíduo: (r_t - mediana) / (1,4826 x MAD) das 52 semanas ANTERIORES (mínimo 26)';
COMMENT ON COLUMN dw.fact_tendencia_atributo.alerta IS 'Situação extraordinária: |z| >= 3 (subida_anomala / queda_anomala); NULL sem histórico suficiente';
COMMENT ON COLUMN dw.fact_tendencia_atributo.interesse_homologo_gt IS
  'SÓ DESCRITIVO: média do índice do Google Trends nas últimas 4 semanas menos as mesmas 4 semanas do ano anterior. '
  'Sem valor preditivo demonstrado (análise exploratória); NULL depois de 2019-12-16 ou se a série não existir';
CREATE INDEX ix_fact_tendencia_data ON dw.fact_tendencia_atributo (data_key);

-- ---------------------------------------------------------- fact_previsao
CREATE TABLE dw.fact_previsao (
    modelo_key              integer          NOT NULL REFERENCES dw.dim_modelo (modelo_key),
    produto_key             integer          NOT NULL REFERENCES dw.dim_produto (produto_key),
    atributo_key            integer          NOT NULL REFERENCES dw.dim_atributo (atributo_key),
    data_origem_key         integer          NOT NULL REFERENCES dw.dim_data (data_key),
    data_corte_treino_key   integer          NOT NULL REFERENCES dw.dim_data (data_key),
    data_alvo_inicio_key    integer          NOT NULL REFERENCES dw.dim_data (data_key),
    data_alvo_fim_key       integer          NOT NULL REFERENCES dw.dim_data (data_key),
    horizonte_semanas       smallint         NOT NULL CHECK (horizonte_semanas > 0),
    medida                  varchar(30)      NOT NULL CHECK (medida IN ('unidades_fidelizadas', 'log_intensidade')),
    valor_previsto          double precision NOT NULL,
    valor_real              double precision,
    percentil_previsto      double precision CHECK (percentil_previsto BETWEEN 0 AND 1),
    classe_alerta           varchar(20)      CHECK (classe_alerta IN ('aceleracao_forte', 'sem_alerta')),
    execucao_id             bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (modelo_key, produto_key, atributo_key, data_origem_key, data_alvo_inicio_key),
    CHECK ((produto_key = -2) <> (atributo_key = -2)),          -- produto OU atributo (membro "não aplicável")
    CHECK (data_corte_treino_key <= data_origem_key),
    CHECK (data_alvo_inicio_key >= data_origem_key),
    CHECK (data_alvo_fim_key >= data_alvo_inicio_key)
);
COMMENT ON TABLE dw.fact_previsao IS
  'Previsões e alertas (grão: modelo x entidade x origem x período-alvo). Nível produto (Fase 5): unidades '
  'fidelizadas entre D+14 e D+84, previstas em D+14; nível categoria/cor/tecido (Fase 6). As métricas são '
  'sempre calculadas por nível (C3)';
COMMENT ON COLUMN dw.fact_previsao.data_origem_key IS 'Data em que a previsão é feita (produto: lançamento + 14 dias); só se usa informação anterior';
COMMENT ON COLUMN dw.fact_previsao.data_corte_treino_key IS 'Corte da origem móvel: o modelo foi treinado só com exemplos cujo alvo terminou antes desta data';
COMMENT ON COLUMN dw.fact_previsao.data_alvo_fim_key IS 'Último dia do período-alvo (inclusive)';
COMMENT ON COLUMN dw.fact_previsao.valor_real IS 'Valor observado; NULL enquanto o período-alvo não terminou (ou se cai depois de 2020-02-23, fora do período de análise)';
COMMENT ON COLUMN dw.fact_previsao.percentil_previsto IS 'Posição da previsão na distribuição das previsões do conjunto de treino (conhecida na origem)';
COMMENT ON COLUMN dw.fact_previsao.classe_alerta IS 'aceleracao_forte = previsão acima do percentil 90 das previsões do treino';
CREATE INDEX ix_fact_previsao_origem ON dw.fact_previsao (data_origem_key);
CREATE INDEX ix_fact_previsao_produto ON dw.fact_previsao (produto_key) WHERE produto_key > 0;
CREATE INDEX ix_fact_previsao_atributo ON dw.fact_previsao (atributo_key) WHERE atributo_key > 0;
