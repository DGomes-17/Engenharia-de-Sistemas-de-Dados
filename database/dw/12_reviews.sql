-- =====================================================================================
-- visuelle_dw — Fase 9: fonte semiestruturada — reviews da Amazon (Amazon Reviews 2023, Amazon_Fashion)
--
-- Os documentos JSON (reviews e metadados de produto) ficam no MongoDB (ADR-0019), carregados por
-- src/bootstrap/importar_reviews.py. A etapa `reviews` do ETL extrai deles uma projeção por pipeline de
-- agregação e carrega aqui, numa só transação: raw -> stg -> facto + quarentena + watermark.
-- Grão do facto: atributo x semana (segunda-feira). A ligação ao catálogo é SÓ por atributo (pressuposto
-- documentado): as reviews medem a opinião online sobre o atributo, não a procura dos clientes.
--
-- Aplicado por src/bootstrap/criar_dw.py (criação nova: depois de 01–11; DW existente: --atualizar).
-- =====================================================================================

-- ---------------------------------------------------------- ctl: regras de qualidade da nova fonte
INSERT INTO ctl.regra_qualidade (codigo, descricao, fonte, acao, tratamento) VALUES
 ('Q11', 'Review repetida no ficheiro (linha idêntica)', 'reviews_amazon', 'sinalizar',
         'Guardada uma vez no MongoDB (_ocorrencias = n) e contada uma vez no facto; um registo por review'),
 ('Q12', 'Review sem metadados do produto', 'reviews_amazon', 'rejeitar',
         'Não entra no facto (sem título não há filtro de vestuário nem atributos); um registo por review'),
 ('Q13', 'Nota fora de {1, 2, 3, 4, 5}', 'reviews_amazon', 'rejeitar',
         'Não entra no facto; um registo por review');

-- ---------------------------------------------------------- raw: projeção extraída do MongoDB
CREATE TABLE raw.reviews_amazon (
    execucao_id        bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    review_id          text             NOT NULL,
    parent_asin        text             NOT NULL,
    data_hora          timestamp        NOT NULL,
    nota               double precision,
    compra_verificada  boolean,
    ocorrencias        smallint         NOT NULL CHECK (ocorrencias >= 1),
    PRIMARY KEY (execucao_id, review_id)
);
COMMENT ON TABLE raw.reviews_amazon IS
  'Reviews extraídas do MongoDB em cada execução (projeção: só os campos usados). review_id = _id no MongoDB '
  '(user_id|parent_asin|timestamp); data_hora em UTC; ocorrencias > 1 = linha repetida no ficheiro (Q11)';

CREATE TABLE raw.produtos_amazon (
    parent_asin      text      NOT NULL,
    conteudo_sha256  char(64)  NOT NULL,
    execucao_id      bigint    NOT NULL REFERENCES ctl.execucao (execucao_id),
    tem_metadados    boolean   NOT NULL,
    titulo           text,
    categorias       jsonb,
    caracteristicas  jsonb,
    detalhes         jsonb,
    PRIMARY KEY (parent_asin, conteudo_sha256)
);
COMMENT ON TABLE raw.produtos_amazon IS
  'Metadados dos produtos extraídos do MongoDB (título, categorias, características e detalhes, tal como estão '
  'nos documentos). Uma linha por conteúdo distinto (como ctl.ficheiro_externo): execucao_id = 1.ª extração. '
  'detalhes é semiestruturado: as chaves mudam de produto para produto';

-- ---------------------------------------------------------- stg (transitórias)
CREATE UNLOGGED TABLE stg.produtos_amazon (
    parent_asin      text      NOT NULL PRIMARY KEY,
    conteudo_sha256  char(64)  NOT NULL,
    execucao_id      bigint    NOT NULL,
    tem_metadados    boolean   NOT NULL,
    titulo           text,
    categorias       jsonb,
    caracteristicas  jsonb,
    detalhes         jsonb
);

CREATE UNLOGGED TABLE stg.opiniao_atributo (
    termo                       varchar(40) NOT NULL,
    semana                      date        NOT NULL,
    n_reviews                   integer     NOT NULL,
    n_produtos                  integer     NOT NULL,
    soma_notas                  integer     NOT NULL,
    n_positivas                 integer     NOT NULL,
    n_verificadas               integer     NOT NULL,
    n_reviews_vestuario_semana  integer     NOT NULL,
    PRIMARY KEY (termo, semana)
);

-- ---------------------------------------------------------- facto
CREATE TABLE dw.fact_opiniao_atributo (
    atributo_key                integer NOT NULL REFERENCES dw.dim_atributo (atributo_key),
    data_key                    integer NOT NULL REFERENCES dw.dim_data (data_key),
    n_reviews                   integer NOT NULL CHECK (n_reviews > 0),
    n_produtos                  integer NOT NULL,
    soma_notas                  integer NOT NULL,
    n_positivas                 integer NOT NULL,
    n_verificadas               integer NOT NULL,
    n_reviews_vestuario_semana  integer NOT NULL,
    execucao_id                 bigint  NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (atributo_key, data_key),
    CHECK (atributo_key > 0),
    CHECK (n_produtos BETWEEN 1 AND n_reviews),
    CHECK (soma_notas BETWEEN n_reviews AND 5 * n_reviews),
    CHECK (n_positivas BETWEEN 0 AND n_reviews),
    CHECK (n_verificadas BETWEEN 0 AND n_reviews),
    CHECK (n_reviews_vestuario_semana >= n_reviews)
);
COMMENT ON TABLE dw.fact_opiniao_atributo IS
  'Opinião online por atributo e semana (reviews da Amazon de produtos de VESTUÁRIO cujo texto menciona o termo '
  'do atributo; data_key = segunda-feira). Medidas aditivas; as taxas estão em dw.vw_opiniao_atributo. '
  'Sinal relativo (variação no tempo, quota): NÃO é procura da ZAZA nem é comparável em totais';
COMMENT ON COLUMN dw.fact_opiniao_atributo.n_produtos IS 'Produtos distintos com reviews nessa semana (não aditivo entre semanas)';
COMMENT ON COLUMN dw.fact_opiniao_atributo.n_positivas IS 'Reviews com 4 ou 5 estrelas';
COMMENT ON COLUMN dw.fact_opiniao_atributo.n_reviews_vestuario_semana IS
  'Denominador da quota: todas as reviews de vestuário dessa semana (igual em todos os atributos da semana)';
CREATE INDEX ix_fact_opiniao_data ON dw.fact_opiniao_atributo (data_key);

CREATE VIEW dw.vw_opiniao_atributo AS
SELECT f.atributo_key, a.tipo, a.valor, a.termo_pesquisa, d.data AS semana, f.n_reviews, f.n_produtos,
       round(f.soma_notas::numeric / f.n_reviews, 3)          AS nota_media,
       round(100.0 * f.n_positivas / f.n_reviews, 1)          AS pct_positivas,
       round(100.0 * f.n_verificadas / f.n_reviews, 1)        AS pct_verificadas,
       f.n_reviews_vestuario_semana,
       round(f.n_reviews::numeric / f.n_reviews_vestuario_semana, 6) AS quota
FROM dw.fact_opiniao_atributo f
JOIN dw.dim_atributo a USING (atributo_key)
JOIN dw.dim_data d USING (data_key);
COMMENT ON VIEW dw.vw_opiniao_atributo IS
  'Taxas da opinião online por atributo e semana; quota = reviews do atributo / reviews de vestuário da semana '
  '(normaliza o crescimento da própria plataforma)';

-- ---------------------------------------------------------- ml: experiência de valor preditivo (Fase 9)
CREATE TABLE ml.comparacao_reviews (LIKE ml.comparacao_atributo INCLUDING ALL);
ALTER TABLE ml.comparacao_reviews
  ADD CONSTRAINT comparacao_reviews_execucao_fk FOREIGN KEY (execucao_id) REFERENCES ctl.execucao (execucao_id);
COMMENT ON TABLE ml.comparacao_reviews IS
  'Experiência isolada (src/analise/experiencia_reviews.py): ganho de MAE face ao sazonal ingénuo dos modelos com '
  'o sinal das reviews, emparelhado e com IC 95% por bootstrap em blocos, como ml.comparacao_atributo. '
  'Não alimenta dim_modelo nem fact_previsao';
