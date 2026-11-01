-- =====================================================================================
-- visuelle_dw — Fase 4: fonte externa Google Trends (vis2_gtrends_data.csv)
--
-- Fonte de natureza distinta (fornecedor externo, ficheiro, grão termo x semana, índice relativo
-- 0–100 normalizado por série). É lida DIRETAMENTE pelo ETL em Python a partir do CSV original
-- (verificado contra o manifesto SHA-256), com uma cópia datada em data/landing/gtrends/.
-- Não passa por visuelle_origem.
--
-- Aplicado por src/bootstrap/criar_dw.py (criação nova: depois de 01–06; DW existente: --atualizar).
-- Não toca em visuelle_origem.
-- =====================================================================================

-- ---------------------------------------------------------- ctl: ficheiros externos recebidos
CREATE TABLE ctl.ficheiro_externo (
    sha256           char(64)     PRIMARY KEY,
    fonte            varchar(60)  NOT NULL,
    nome_original    varchar(100) NOT NULL,
    bytes            bigint       NOT NULL,
    semanas          integer      NOT NULL,
    termos           integer      NOT NULL,
    primeira_semana  date,
    ultima_semana    date,
    copia_landing    varchar(200) NOT NULL,
    execucao_id      bigint       NOT NULL REFERENCES ctl.execucao (execucao_id),
    recebido_em      timestamptz  NOT NULL DEFAULT now()
);
COMMENT ON TABLE ctl.ficheiro_externo IS
  'Versões dos ficheiros externos lidos pelo ETL (uma linha por conteúdo distinto, identificado pelo SHA-256), '
  'com a cópia datada em data/landing. Um ficheiro igual não volta a ser copiado';
COMMENT ON COLUMN ctl.ficheiro_externo.copia_landing IS 'Caminho da cópia datada, relativo à raiz do projeto';

-- Q09 passa a cobrir também valores fora de [0, 100] ou vazios (validação prevista; 0 casos no ficheiro atual)
UPDATE ctl.regra_qualidade
SET tratamento = 'Índice NULL com indicador valor_em_falta (-1, vazio ou fora de [0, 100]); um registo por termo; qualidade_gt = em_falta se a série não tiver nenhum valor'
WHERE codigo = 'Q09';
UPDATE ctl.regra_qualidade
SET tratamento = 'qualidade_gt = esparsa (> 50% de zeros nas semanas já carregadas); um registo por termo; só descritivo'
WHERE codigo = 'Q10';

-- ---------------------------------------------------------- dim_atributo: um termo por atributo
CREATE UNIQUE INDEX ux_dim_atributo_termo ON dw.dim_atributo (termo_pesquisa) WHERE termo_pesquisa IS NOT NULL;
COMMENT ON COLUMN dw.dim_atributo.tem_serie_gt IS
  'Preenchido pela etapa google_trends: o termo tem pelo menos um valor válido nas semanas já carregadas';
COMMENT ON COLUMN dw.dim_atributo.qualidade_gt IS
  'SÓ DESCRITIVO: valida / esparsa (> 50% de zeros) / em_falta (sem valores), calculada sobre as semanas já '
  'carregadas (à data de referência da última carga). Os modelos têm de avaliar a qualidade à data da previsão';

-- ---------------------------------------------------------- raw: incremento extraído (formato longo)
CREATE TABLE raw.gtrends_interesse (
    execucao_id     bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    ficheiro_sha256 char(64)         NOT NULL REFERENCES ctl.ficheiro_externo (sha256),
    semana          date             NOT NULL,
    termo           varchar(60)      NOT NULL,
    valor           double precision,
    PRIMARY KEY (execucao_id, semana, termo)
);
COMMENT ON TABLE raw.gtrends_interesse IS
  'Incremento do Google Trends extraído em cada execução: uma linha por termo x semana, valor tal como no CSV '
  '(-1 preservado). A passagem de largo (96 colunas) a longo é estrutural e não altera nenhum valor';

-- ---------------------------------------------------------- stg (transitória)
CREATE UNLOGGED TABLE stg.interesse_pesquisa (
    termo              varchar(60)      NOT NULL,
    semana             date             NOT NULL,
    indice_interesse   double precision,
    valor_em_falta     boolean          NOT NULL,
    PRIMARY KEY (termo, semana)
);

-- ---------------------------------------------------------- facto
CREATE TABLE dw.fact_interesse_pesquisa (
    atributo_key      integer          NOT NULL REFERENCES dw.dim_atributo (atributo_key),
    data_key          integer          NOT NULL REFERENCES dw.dim_data (data_key),
    indice_interesse  double precision,
    valor_em_falta    boolean          NOT NULL,
    execucao_id       bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (atributo_key, data_key),
    CHECK (atributo_key > 0),
    CHECK (valor_em_falta = (indice_interesse IS NULL)),
    CHECK (indice_interesse IS NULL OR (indice_interesse >= 0 AND indice_interesse <= 100))
);
COMMENT ON TABLE dw.fact_interesse_pesquisa IS
  'Interesse de pesquisa no Google Trends (grão: atributo x semana; data_key = segunda-feira de início da semana). '
  'Índice RELATIVO 0–100 normalizado por série: não é comparável entre termos nem é uma medida de procura. '
  'Hipótese testada na análise exploratória sem valor preditivo demonstrado';
COMMENT ON COLUMN dw.fact_interesse_pesquisa.indice_interesse IS
  'Índice 0–100 (0 = interesse residual, um valor real). NULL = dado indisponível (Q09), nunca confundir com 0';
COMMENT ON COLUMN dw.fact_interesse_pesquisa.valor_em_falta IS 'Q09: valor -1 (série indisponível), vazio ou fora de [0, 100] no CSV';
CREATE INDEX ix_fact_interesse_data ON dw.fact_interesse_pesquisa (data_key);
