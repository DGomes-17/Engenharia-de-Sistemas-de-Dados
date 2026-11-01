-- =====================================================================================
-- visuelle_dw — esquema ctl: controlo das execuções e qualidade dos dados — Fase 2
-- Padrões das aulas: watermark guardado NO DESTINO e atualizado na MESMA transação da carga
-- (PL04); registos inválidos não param o pipeline e vão para quarentena (NextByte, PL02).
-- =====================================================================================

-- ------------------------------------------------------------------ execuções
CREATE TABLE ctl.execucao (
    execucao_id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    processo           varchar(40) NOT NULL,
    etapa              varchar(40) NOT NULL,
    modo               varchar(20) NOT NULL CHECK (modo IN ('inicial', 'incremental', 'completo')),
    data_referencia    date,
    inicio             timestamptz NOT NULL DEFAULT now(),
    fim                timestamptz,
    estado             varchar(12) NOT NULL DEFAULT 'em_curso'
                       CHECK (estado IN ('em_curso', 'sucesso', 'falha')),
    linhas_lidas       bigint,
    linhas_carregadas  bigint,
    linhas_quarentena  bigint,
    mensagem           text,
    parametros         jsonb,
    CHECK (fim IS NULL OR fim >= inicio),
    CHECK (estado = 'em_curso' OR fim IS NOT NULL)
);
COMMENT ON TABLE ctl.execucao IS 'Uma linha por execução de uma etapa do ETL ou da análise';
COMMENT ON COLUMN ctl.execucao.data_referencia IS 'Data de referência simulada: só entram dados com data de negócio anterior a esta data';
CREATE INDEX ix_execucao_processo_inicio ON ctl.execucao (processo, etapa, inicio);

-- ------------------------------------------------------------------ watermarks
CREATE TABLE ctl.watermark (
    fonte                varchar(60) PRIMARY KEY,
    ultima_data_negocio  timestamp   NOT NULL,
    execucao_id          bigint      NOT NULL REFERENCES ctl.execucao (execucao_id),
    atualizado_em        timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE ctl.watermark IS 'Última data de negócio carregada por fonte (carga incremental simulada; NÃO é CDC)';

-- ------------------------------------------------------------------ erros técnicos
CREATE TABLE ctl.erro (
    erro_id      bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    execucao_id  bigint      NOT NULL REFERENCES ctl.execucao (execucao_id),
    etapa        varchar(60) NOT NULL,
    tipo         varchar(80) NOT NULL,
    mensagem     text        NOT NULL,
    detalhe      jsonb,
    ocorrido_em  timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE ctl.erro IS 'Erros técnicos (ligações, exceções); erros de DADOS vão para ctl.quarentena';
CREATE INDEX ix_erro_execucao ON ctl.erro (execucao_id);

-- ------------------------------------------------------------------ regras de qualidade
CREATE TABLE ctl.regra_qualidade (
    codigo      varchar(6)  PRIMARY KEY,
    descricao   text        NOT NULL,
    fonte       varchar(40) NOT NULL,
    acao        varchar(10) NOT NULL CHECK (acao IN ('rejeitar', 'sinalizar', 'corrigir')),
    tratamento  text        NOT NULL
);
COMMENT ON TABLE ctl.regra_qualidade IS 'Catálogo das regras de qualidade aplicadas pelo ETL (problemas conhecidos das fontes)';

INSERT INTO ctl.regra_qualidade (codigo, descricao, fonte, acao, tratamento) VALUES
 ('Q01', 'Unidades negativas no relatório de vendas', 'venda_semanal_relatorio', 'sinalizar',
         'Mantém unidades líquidas; unidades válidas = 0; indicador valor_negativo'),
 ('Q02', 'Desconto em falta', 'desconto_semanal', 'sinalizar', 'Desconto NULL com indicador'),
 ('Q03', 'Linha de talão duplicada (todas as colunas iguais)', 'compra_cliente', 'rejeitar',
         'Mantém a primeira ocorrência; as restantes vão para quarentena'),
 ('Q04', 'Chave produto/loja/semana repetida nas reposições', 'reposicao', 'corrigir',
         'Soma as quantidades no grão produto x loja x semana; regista na quarentena'),
 ('Q05', 'Cliente anómalo (volume incompatível com uma pessoa)', 'compra_cliente', 'sinalizar',
         'Mantém as linhas com indicador cliente_anomalo; excluído das métricas'),
 ('Q06', 'Data fora do período de análise (>= 2020-02-24)', 'compra_cliente, reposicao', 'sinalizar',
         'Mantém com indicador fora_periodo; excluído dos modelos'),
 ('Q07', 'Produto sem atributos (categoria/cor/tecido)', 'produto', 'sinalizar',
         'Liga aos membros "desconhecido" de dim_atributo; excluído das análises por atributo'),
 ('Q08', 'Chave estrangeira inexistente no DW', 'todas', 'rejeitar',
         'Registo vai para quarentena; não é carregado'),
 ('Q09', 'Série do Google Trends em falta (valor -1)', 'gtrends', 'sinalizar', 'Índice NULL; qualidade_gt = em_falta'),
 ('Q10', 'Série do Google Trends esparsa (> 50% de zeros)', 'gtrends', 'sinalizar', 'qualidade_gt = esparsa');

-- ------------------------------------------------------------------ quarentena
CREATE TABLE ctl.quarentena (
    quarentena_id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    execucao_id     bigint      NOT NULL REFERENCES ctl.execucao (execucao_id),
    regra           varchar(6)  NOT NULL REFERENCES ctl.regra_qualidade (codigo),
    fonte           varchar(60) NOT NULL,
    tabela_destino  varchar(60) NOT NULL,
    chave_origem    text        NOT NULL,
    registo         jsonb       NOT NULL,
    criado_em       timestamptz NOT NULL DEFAULT now(),
    resolvido       boolean     NOT NULL DEFAULT false,
    resolucao       text,
    CHECK (NOT resolvido OR resolucao IS NOT NULL)
);
COMMENT ON TABLE ctl.quarentena IS 'Registos rejeitados ou sinalizados, com o registo original em JSON para revisão';
CREATE INDEX ix_quarentena_execucao ON ctl.quarentena (execucao_id);
CREATE INDEX ix_quarentena_regra ON ctl.quarentena (regra) WHERE NOT resolvido;
