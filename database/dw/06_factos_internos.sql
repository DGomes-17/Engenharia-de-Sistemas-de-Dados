-- =====================================================================================
-- visuelle_dw — Fase 3: factos internos (talões, reposições, relatório de vendas)
--
-- Numeração dos ficheiros a partir desta fase (decisão I28):
--   06 factos internos · 07 Google Trends · 08 factos analíticos · 09 ml · 10 vistas
--
-- Este ficheiro é aplicado:
--   * numa criação nova do DW (python -m src.bootstrap.criar_dw), a seguir a 01–05;
--   * num DW já existente da Fase 2 (python -m src.bootstrap.criar_dw --atualizar),
--     numa única transação, sem apagar nem recriar as dimensões.
-- Não toca em visuelle_origem (servidor separado).
--
-- Conteúdo:
--   1. ctl: quarentena com identidade estável (regra, fonte, chave) + histórico de deteções
--      (decisão I29); watermark com a data de referência da carga (I30)
--   2. raw: índices de versão das extrações das dimensões (só se guardam versões novas — I31)
--      e tabelas de aterragem dos incrementos das fontes internas
--   3. stg: preparação transitória (UNLOGGED) das três cargas
--   4. dw: fact_compra, fact_reposicao, fact_relatorio_vendas
-- =====================================================================================

-- =====================================================================================
-- 1. ctl
-- =====================================================================================

-- ---------------------------------------------------------- quarentena: identidade estável
-- Antes (Fase 2): um registo por execução — o mesmo problema repetia-se em cada execução
-- (ex.: os 222 produtos sem atributos, Q07). Agora: um registo por PROBLEMA, identificado por
-- (regra, fonte, chave_origem); cada execução que o volta a detetar fica em ctl.quarentena_detecao.
ALTER TABLE ctl.quarentena
    ADD COLUMN ultima_execucao_id bigint REFERENCES ctl.execucao (execucao_id),
    ADD COLUMN ultima_detecao_em  timestamptz;

COMMENT ON COLUMN ctl.quarentena.execucao_id IS 'Execução que detetou o problema PELA PRIMEIRA VEZ';
COMMENT ON COLUMN ctl.quarentena.registo IS 'Registo original tal como foi detetado pela primeira vez (JSON)';
COMMENT ON COLUMN ctl.quarentena.criado_em IS 'Data da primeira deteção';
COMMENT ON COLUMN ctl.quarentena.ultima_execucao_id IS 'Última execução que voltou a detetar o problema';
COMMENT ON COLUMN ctl.quarentena.ultima_detecao_em IS 'Data da última deteção';

CREATE TABLE ctl.quarentena_detecao (
    quarentena_id  bigint      NOT NULL REFERENCES ctl.quarentena (quarentena_id),
    execucao_id    bigint      NOT NULL REFERENCES ctl.execucao (execucao_id),
    detetado_em    timestamptz NOT NULL DEFAULT now(),
    detalhe        jsonb,
    PRIMARY KEY (quarentena_id, execucao_id)
);
COMMENT ON TABLE ctl.quarentena_detecao IS
  'Histórico das validações: uma linha por (problema, execução que o detetou). '
  'O registo original fica uma única vez em ctl.quarentena';
COMMENT ON COLUMN ctl.quarentena_detecao.detalhe IS
  'Contexto desta deteção (ex.: linhas e unidades do incremento, nos problemas agregados Q05/Q06); NULL quando igual ao registo';
CREATE INDEX ix_quarentena_detecao_execucao ON ctl.quarentena_detecao (execucao_id);

-- Migração dos registos da Fase 2 (num DW novo estas instruções não afetam nenhuma linha):
-- cada grupo (regra, fonte, chave) fica com o registo MAIS ANTIGO; todas as execuções que o
-- detetaram passam para o histórico; os registos repetidos são então removidos.
CREATE TEMP TABLE tmp_quarentena_grupo ON COMMIT DROP AS
SELECT quarentena_id,
       min(quarentena_id) OVER (PARTITION BY regra, fonte, chave_origem) AS manter
FROM ctl.quarentena;

INSERT INTO ctl.quarentena_detecao (quarentena_id, execucao_id, detetado_em)
SELECT g.manter, q.execucao_id, min(q.criado_em)
FROM ctl.quarentena q JOIN tmp_quarentena_grupo g USING (quarentena_id)
GROUP BY g.manter, q.execucao_id;

UPDATE ctl.quarentena q
SET ultima_execucao_id = u.ultima_execucao_id,
    ultima_detecao_em  = u.ultima_detecao_em,
    resolvido  = u.resolvido,
    resolucao  = coalesce(q.resolucao, u.resolucao)
FROM (SELECT g.manter,
             max(q2.execucao_id)     AS ultima_execucao_id,
             max(q2.criado_em)       AS ultima_detecao_em,
             bool_or(q2.resolvido)   AS resolvido,
             max(q2.resolucao)       AS resolucao
      FROM ctl.quarentena q2 JOIN tmp_quarentena_grupo g USING (quarentena_id)
      GROUP BY g.manter) u
WHERE q.quarentena_id = u.manter;

DELETE FROM ctl.quarentena q
USING tmp_quarentena_grupo g
WHERE g.quarentena_id = q.quarentena_id AND g.manter <> q.quarentena_id;

ALTER TABLE ctl.quarentena
    ALTER COLUMN ultima_execucao_id SET NOT NULL,
    ALTER COLUMN ultima_detecao_em  SET NOT NULL;
CREATE UNIQUE INDEX ux_quarentena_problema ON ctl.quarentena (regra, fonte, chave_origem);

-- ---------------------------------------------------------- watermark: data de referência
-- ultima_data_negocio = maior data de negócio já carregada (NULL se a fonte ainda não tinha dados
-- na data de referência da carga inicial); data_referencia = data de referência da última carga.
ALTER TABLE ctl.watermark
    ALTER COLUMN ultima_data_negocio DROP NOT NULL,
    ADD COLUMN data_referencia date;
COMMENT ON COLUMN ctl.watermark.ultima_data_negocio IS
  'Maior data de negócio já carregada (talões: data_hora; fontes semanais: semana_inicio). NULL = ainda sem dados';
COMMENT ON COLUMN ctl.watermark.data_referencia IS
  'Data de referência simulada da última carga bem-sucedida (nunca recua)';

-- Q02 cobre também um desconto fora de [0, 1) (validação prevista no plano; 0 casos na origem atual)
UPDATE ctl.regra_qualidade
SET tratamento = 'Desconto NULL com indicador desconto_em_falta (também se estiver fora de [0, 1))'
WHERE codigo = 'Q02';

-- =====================================================================================
-- 2. raw
-- =====================================================================================

-- Extrações das dimensões: a partir da Fase 3 só se grava uma linha quando o registo é novo ou
-- mudou desde a última versão guardada (decisão I31). Estes índices servem essa comparação.
CREATE INDEX ix_raw_produto_versao       ON raw.produto (produto_id, execucao_id);
CREATE INDEX ix_raw_loja_versao          ON raw.loja (loja_id, execucao_id);
CREATE INDEX ix_raw_produto_marco_versao ON raw.produto_marco (produto_id, execucao_id);
COMMENT ON TABLE raw.produto IS 'Versões de origem.produto: uma linha só quando o produto é novo ou mudou (caminho_imagem não é extraído — D9)';
COMMENT ON TABLE raw.loja IS 'Versões de origem.loja: uma linha só quando a loja é nova';
COMMENT ON TABLE raw.produto_marco IS
  'Versões das datas do PRIMEIRO evento de cada produto à data de referência (só quando mudam). Base de data_lancamento_ref';

-- Incrementos das fontes internas: cada execução guarda só o que extraiu (janela entre o watermark
-- e a data de referência). Cópia fiel da origem, sem transformações.
CREATE TABLE raw.compra_cliente (
    execucao_id  bigint    NOT NULL REFERENCES ctl.execucao (execucao_id),
    linha_id     bigint    NOT NULL,
    cliente_id   integer   NOT NULL,
    loja_id      integer   NOT NULL,
    produto_id   integer   NOT NULL,
    data_hora    timestamp NOT NULL,
    quantidade   integer   NOT NULL,
    PRIMARY KEY (execucao_id, linha_id)
);
COMMENT ON TABLE raw.compra_cliente IS 'Incremento de origem.compra_cliente extraído em cada execução (data_hora entre o watermark e a data de referência)';

CREATE TABLE raw.reposicao (
    execucao_id    bigint   NOT NULL REFERENCES ctl.execucao (execucao_id),
    reposicao_id   bigint   NOT NULL,
    produto_id     integer  NOT NULL,
    loja_id        integer  NOT NULL,
    ano_iso        smallint NOT NULL,
    semana_iso     smallint NOT NULL,
    semana_inicio  date     NOT NULL,
    quantidade     integer  NOT NULL,
    PRIMARY KEY (execucao_id, reposicao_id)
);
COMMENT ON TABLE raw.reposicao IS 'Incremento de origem.reposicao (semanas terminadas entre o watermark e a data de referência)';

CREATE TABLE raw.venda_semanal_relatorio (
    execucao_id    bigint   NOT NULL REFERENCES ctl.execucao (execucao_id),
    produto_id     integer  NOT NULL,
    loja_id        integer  NOT NULL,
    semana_ciclo   smallint NOT NULL,
    semana_inicio  date     NOT NULL,
    unidades       integer  NOT NULL,
    PRIMARY KEY (execucao_id, produto_id, loja_id, semana_ciclo)
);
COMMENT ON TABLE raw.venda_semanal_relatorio IS 'Incremento de origem.venda_semanal_relatorio (semanas terminadas)';

CREATE TABLE raw.desconto_semanal (
    execucao_id    bigint   NOT NULL REFERENCES ctl.execucao (execucao_id),
    produto_id     integer  NOT NULL,
    loja_id        integer  NOT NULL,
    semana_ciclo   smallint NOT NULL,
    semana_inicio  date     NOT NULL,
    desconto       double precision,
    PRIMARY KEY (execucao_id, produto_id, loja_id, semana_ciclo)
);
COMMENT ON TABLE raw.desconto_semanal IS 'Incremento de origem.desconto_semanal (mesma janela do relatório de vendas)';

CREATE TABLE raw.lancamento_produto_loja (
    execucao_id        bigint  NOT NULL REFERENCES ctl.execucao (execucao_id),
    produto_id         integer NOT NULL,
    loja_id            integer NOT NULL,
    preco_normalizado  double precision,
    PRIMARY KEY (execucao_id, produto_id, loja_id)
);
COMMENT ON TABLE raw.lancamento_produto_loja IS
  'Preço normalizado dos pares do relatório, guardado só quando o par aparece pela primeira vez (ou o preço muda). '
  'release_date e total_reposto_reportado NÃO são extraídos (regra C1)';
CREATE INDEX ix_raw_lancamento_versao ON raw.lancamento_produto_loja (produto_id, loja_id, execucao_id);

-- =====================================================================================
-- 3. stg (transitória, UNLOGGED: esvaziada no início de cada carga)
-- =====================================================================================
CREATE UNLOGGED TABLE stg.compra_cliente (
    linha_id              bigint    PRIMARY KEY,
    cliente_id            integer   NOT NULL,
    loja_id               integer   NOT NULL,
    produto_id            integer   NOT NULL,
    data_hora             timestamp NOT NULL,
    quantidade            integer   NOT NULL,
    cliente_anomalo       boolean   NOT NULL,
    cliente_desconhecido  boolean   NOT NULL,
    fora_periodo          boolean   NOT NULL
);

CREATE UNLOGGED TABLE stg.reposicao (
    produto_id        integer  NOT NULL,
    loja_id           integer  NOT NULL,
    semana_inicio     date     NOT NULL,
    quantidade        integer  NOT NULL,
    n_linhas_origem   smallint NOT NULL,
    chave_duplicada   boolean  NOT NULL,
    fora_periodo      boolean  NOT NULL,
    PRIMARY KEY (produto_id, loja_id, semana_inicio)
);

CREATE UNLOGGED TABLE stg.relatorio_vendas (
    produto_id         integer  NOT NULL,
    loja_id            integer  NOT NULL,
    semana_ciclo       smallint NOT NULL,
    semana_inicio      date     NOT NULL,
    unidades           integer  NOT NULL,
    unidades_validas   integer  NOT NULL,
    unidades_negativas boolean  NOT NULL,
    desconto           double precision,
    desconto_em_falta  boolean  NOT NULL,
    preco_normalizado  double precision,
    PRIMARY KEY (produto_id, loja_id, semana_ciclo)
);

-- =====================================================================================
-- 4. dw — factos internos
--
-- REGRA DE NÃO DUPLICAÇÃO ENTRE FONTES: fact_compra (talões de clientes fidelizados) e
-- fact_relatorio_vendas (relatório de vendas do subconjunto sales.csv) sobrepõem-se (~84% das
-- unidades nos pares comuns). As medidas têm nomes distintos (unidades_fidelizadas vs
-- unidades_reportadas) e NUNCA se somam. Nenhum facto representa o total de vendas da empresa.
-- =====================================================================================

-- ---------------------------------------------------------- fact_compra (transação)
CREATE TABLE dw.fact_compra (
    linha_id              bigint    PRIMARY KEY,
    data_key              integer   NOT NULL REFERENCES dw.dim_data (data_key),
    produto_key           integer   NOT NULL REFERENCES dw.dim_produto (produto_key),
    loja_key              integer   NOT NULL REFERENCES dw.dim_loja (loja_key),
    cliente_id            integer   NOT NULL,
    data_hora             timestamp NOT NULL,
    unidades_fidelizadas  integer   NOT NULL,
    cliente_anomalo       boolean   NOT NULL,
    cliente_desconhecido  boolean   NOT NULL,
    fora_periodo          boolean   NOT NULL,
    execucao_id           bigint    NOT NULL REFERENCES ctl.execucao (execucao_id)
);
COMMENT ON TABLE dw.fact_compra IS
  'Linhas de talão de clientes fidelizados (grão: 1 linha de talão). NÃO é o total de vendas e nunca se soma a fact_relatorio_vendas';
COMMENT ON COLUMN dw.fact_compra.linha_id IS 'Dimensão degenerada: nº da linha em customer_data.csv (origem.compra_cliente.linha_id)';
COMMENT ON COLUMN dw.fact_compra.cliente_id IS 'Dimensão degenerada: cliente fidelizado anonimizado (0 = desconhecido)';
COMMENT ON COLUMN dw.fact_compra.unidades_fidelizadas IS 'Quantidade comprada na linha de talão (cliente fidelizado)';
COMMENT ON COLUMN dw.fact_compra.cliente_anomalo IS 'Q05: cliente com volume incompatível com uma pessoa; excluir das métricas';
COMMENT ON COLUMN dw.fact_compra.cliente_desconhecido IS 'Cliente 0 (identificador desconhecido)';
COMMENT ON COLUMN dw.fact_compra.fora_periodo IS 'Q06: data_hora a partir de 2020-02-24 (fora do período de análise; excluir dos modelos)';
COMMENT ON COLUMN dw.fact_compra.execucao_id IS 'Linhagem: execução que carregou (ou corrigiu) a linha';
CREATE INDEX ix_fact_compra_data    ON dw.fact_compra (data_key);
CREATE INDEX ix_fact_compra_produto ON dw.fact_compra (produto_key, data_hora);
CREATE INDEX ix_fact_compra_loja    ON dw.fact_compra (loja_key);

-- ---------------------------------------------------------- fact_reposicao (transação semanal)
CREATE TABLE dw.fact_reposicao (
    produto_key       integer  NOT NULL REFERENCES dw.dim_produto (produto_key),
    loja_key          integer  NOT NULL REFERENCES dw.dim_loja (loja_key),
    data_key          integer  NOT NULL REFERENCES dw.dim_data (data_key),
    unidades_repostas integer  NOT NULL,
    n_linhas_origem   smallint NOT NULL CHECK (n_linhas_origem >= 1),
    chave_duplicada   boolean  NOT NULL,
    fora_periodo      boolean  NOT NULL,
    execucao_id       bigint   NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (produto_key, loja_key, data_key),
    CHECK (chave_duplicada = (n_linhas_origem > 1))
);
COMMENT ON TABLE dw.fact_reposicao IS 'Reposições (grão: produto x loja x semana ISO; data_key = segunda-feira da semana)';
COMMENT ON COLUMN dw.fact_reposicao.unidades_repostas IS 'Soma das quantidades repostas na semana (Q04: chave duplicada somada)';
COMMENT ON COLUMN dw.fact_reposicao.chave_duplicada IS 'Q04: a origem tinha mais de uma linha para esta chave';
COMMENT ON COLUMN dw.fact_reposicao.fora_periodo IS 'Q06: semana a começar a partir de 2020-02-24';
CREATE INDEX ix_fact_reposicao_data ON dw.fact_reposicao (data_key);
CREATE INDEX ix_fact_reposicao_loja ON dw.fact_reposicao (loja_key);

-- ---------------------------------------------------------- fact_relatorio_vendas (snapshot periódico)
CREATE TABLE dw.fact_relatorio_vendas (
    produto_key                  integer  NOT NULL REFERENCES dw.dim_produto (produto_key),
    loja_key                     integer  NOT NULL REFERENCES dw.dim_loja (loja_key),
    semana_ciclo                 smallint NOT NULL CHECK (semana_ciclo BETWEEN 0 AND 11),
    data_key                     integer  NOT NULL REFERENCES dw.dim_data (data_key),
    unidades_reportadas          integer  NOT NULL,
    unidades_reportadas_validas  integer  NOT NULL CHECK (unidades_reportadas_validas >= 0),
    unidades_negativas           boolean  NOT NULL,
    desconto                     double precision,
    desconto_em_falta            boolean  NOT NULL,
    preco_normalizado            double precision,
    execucao_id                  bigint   NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (produto_key, loja_key, semana_ciclo),
    CHECK (unidades_reportadas_validas = greatest(unidades_reportadas, 0)),
    CHECK (unidades_negativas = (unidades_reportadas < 0)),
    CHECK (desconto_em_falta = (desconto IS NULL)),
    CHECK (desconto IS NULL OR (desconto >= 0 AND desconto < 1))
);
COMMENT ON TABLE dw.fact_relatorio_vendas IS
  'Relatório de vendas das 12 semanas após o lançamento (grão: produto x loja x semana do ciclo). '
  'SUBCONJUNTO SELECIONADO (sales.csv): depende do resultado, não usar a pertença como variável (C1). '
  'Nunca se soma a fact_compra';
COMMENT ON COLUMN dw.fact_relatorio_vendas.data_key IS 'Segunda-feira de início da semana do ciclo';
COMMENT ON COLUMN dw.fact_relatorio_vendas.unidades_reportadas IS 'Unidades líquidas reportadas (podem ser negativas — Q01)';
COMMENT ON COLUMN dw.fact_relatorio_vendas.unidades_reportadas_validas IS 'max(0, unidades_reportadas)';
COMMENT ON COLUMN dw.fact_relatorio_vendas.unidades_negativas IS 'Q01: unidades líquidas negativas na origem';
COMMENT ON COLUMN dw.fact_relatorio_vendas.desconto IS 'Fração de desconto [0, 1); só existe para este subconjunto — nunca usar como variável de modelo (C1)';
COMMENT ON COLUMN dw.fact_relatorio_vendas.desconto_em_falta IS 'Q02: desconto em falta (ou fora de [0, 1)) na origem';
COMMENT ON COLUMN dw.fact_relatorio_vendas.preco_normalizado IS 'SÓ DESCRITIVO: preço normalizado do par; nunca usar como variável de modelo (C1)';
CREATE INDEX ix_fact_relatorio_data ON dw.fact_relatorio_vendas (data_key);
CREATE INDEX ix_fact_relatorio_loja ON dw.fact_relatorio_vendas (loja_key);
