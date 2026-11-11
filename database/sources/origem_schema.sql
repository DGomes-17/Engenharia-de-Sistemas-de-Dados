-- =====================================================================================
-- visuelle_origem — esquema da base de dados de ORIGEM (sistema operacional simulado)
-- ZAZA (dados da Nuna Lie, Visuelle 2.0) — ESD 2026/27 — Fase 1
--
-- Princípio: a origem reflete FIELMENTE as fontes. Os problemas de qualidade (valores
-- negativos, valores em falta, duplicados, clientes anómalos, datas fora do período) são
-- preservados para serem tratados pelo ETL (Fase 3). Só há restrições ESTRUTURAIS.
--
-- Este ficheiro cria as tabelas e as chaves primárias. As chaves estrangeiras e os índices
-- estão em origem_indices.sql e são aplicados DEPOIS da carga em massa (COPY), o que é mais
-- rápido e valida toda a integridade referencial de uma só vez.
-- Executado por src/bootstrap/importar_origem.py dentro de uma única transação.
-- =====================================================================================

CREATE SCHEMA IF NOT EXISTS origem;
COMMENT ON SCHEMA origem IS 'Sistema operacional simulado da ZAZA (dados da Nuna Lie: 4 CSV internos do Visuelle 2.0)';

-- ------------------------------------------------------------------ dimensões operacionais
CREATE TABLE origem.loja (
    loja_id     integer PRIMARY KEY
);
COMMENT ON TABLE origem.loja IS 'Lojas: união dos identificadores retail de sales, customer_data, price_discount_series e restocks';

CREATE TABLE origem.produto (
    produto_id            integer PRIMARY KEY,
    estacao               varchar(4),
    categoria             varchar(40),
    cor                   varchar(20),
    tecido                varchar(40),
    caminho_imagem        varchar(100),
    atributos_conhecidos  boolean NOT NULL
);
COMMENT ON TABLE origem.produto IS 'Produtos (external_code). Atributos vêm de sales.csv; produtos que só aparecem noutros ficheiros ficam com atributos_conhecidos = false';
COMMENT ON COLUMN origem.produto.caminho_imagem IS 'image_path de sales.csv, guardado só como metadado (decisão D9: imagens não são usadas)';

CREATE TABLE origem.cliente (
    cliente_id  integer PRIMARY KEY
);
COMMENT ON TABLE origem.cliente IS 'Clientes com cartão de fidelização (ids anonimizados de customer_data.csv; inclui o id 0)';

-- ------------------------------------------------------------------ talões (customer_data.csv)
CREATE TABLE origem.compra_cliente (
    linha_id    bigint PRIMARY KEY,
    cliente_id  integer   NOT NULL,
    loja_id     integer   NOT NULL,
    produto_id  integer   NOT NULL,
    data_hora   timestamp NOT NULL,
    quantidade  integer   NOT NULL
);
COMMENT ON TABLE origem.compra_cliente IS 'Linhas de talão de clientes fidelizados (customer_data.csv). Não é o total de vendas da empresa';
COMMENT ON COLUMN origem.compra_cliente.linha_id IS 'Número da linha de dados no CSV (1 = primeira linha após o cabeçalho): rastreável e determinístico. A fonte tem duplicados exatos, por isso não há chave natural';

-- ------------------------------------------------------------------ relatório de vendas (sales.csv + price_discount_series.csv)
CREATE TABLE origem.lancamento_produto_loja (
    produto_id               integer NOT NULL,
    loja_id                  integer NOT NULL,
    data_lancamento          date    NOT NULL,
    preco_normalizado        double precision,
    total_reposto_reportado  integer NOT NULL,
    indice_origem            integer NOT NULL UNIQUE,
    PRIMARY KEY (produto_id, loja_id)
);
COMMENT ON TABLE origem.lancamento_produto_loja IS 'Pares produto x loja do relatório de vendas (sales.csv). SUBCONJUNTO SELECIONADO (~28% dos pares abastecidos), não o histórico completo';
COMMENT ON COLUMN origem.lancamento_produto_loja.data_lancamento IS 'release_date de sales.csv (só existe para o subconjunto; não usar como variável de modelos — decisão C1)';
COMMENT ON COLUMN origem.lancamento_produto_loja.preco_normalizado IS 'price de price_discount_series.csv (normalizado pelo fornecedor do dataset; não está em euros)';
COMMENT ON COLUMN origem.lancamento_produto_loja.total_reposto_reportado IS 'Coluna restock de sales.csv (= soma das reposições do par em restocks.csv)';
COMMENT ON COLUMN origem.lancamento_produto_loja.indice_origem IS 'Coluna de índice sem nome de sales.csv (rastreabilidade)';

CREATE TABLE origem.venda_semanal_relatorio (
    produto_id    integer  NOT NULL,
    loja_id       integer  NOT NULL,
    semana_ciclo  smallint NOT NULL CHECK (semana_ciclo BETWEEN 0 AND 11),
    semana_inicio date     NOT NULL,
    unidades      integer  NOT NULL,
    PRIMARY KEY (produto_id, loja_id, semana_ciclo)
);
COMMENT ON TABLE origem.venda_semanal_relatorio IS 'sales.csv em formato longo: colunas 0..11 -> uma linha por semana do ciclo. Unidades negativas preservadas';
COMMENT ON COLUMN origem.venda_semanal_relatorio.semana_inicio IS 'data_lancamento + 7 x semana_ciclo (segunda-feira)';

CREATE TABLE origem.desconto_semanal (
    produto_id    integer  NOT NULL,
    loja_id       integer  NOT NULL,
    semana_ciclo  smallint NOT NULL CHECK (semana_ciclo BETWEEN 0 AND 11),
    semana_inicio date     NOT NULL,
    desconto      double precision,
    PRIMARY KEY (produto_id, loja_id, semana_ciclo)
);
COMMENT ON TABLE origem.desconto_semanal IS 'price_discount_series.csv em formato longo. Desconto em fração (0 a 1); o NaN da fonte é guardado como NULL';

-- ------------------------------------------------------------------ reposições (restocks.csv)
CREATE TABLE origem.reposicao (
    reposicao_id  bigint   PRIMARY KEY,
    produto_id    integer  NOT NULL,
    loja_id       integer  NOT NULL,
    ano_iso       smallint NOT NULL,
    semana_iso    smallint NOT NULL CHECK (semana_iso BETWEEN 1 AND 53),
    semana_inicio date     NOT NULL,
    quantidade    integer  NOT NULL
);
COMMENT ON TABLE origem.reposicao IS 'Reposições semanais de todos os pares abastecidos (restocks.csv). Chave duplicada e datas de 2021-2022 preservadas';
COMMENT ON COLUMN origem.reposicao.reposicao_id IS 'Número da linha de dados no CSV (a fonte tem uma chave produto/loja/ano/semana duplicada)';
COMMENT ON COLUMN origem.reposicao.semana_inicio IS 'Segunda-feira da semana ISO (ano_iso, semana_iso)';

-- ------------------------------------------------------------------ controlo da importação
CREATE TABLE origem.importacao (
    ficheiro          varchar(40) PRIMARY KEY,
    sha256            char(64)    NOT NULL,
    bytes             bigint      NOT NULL,
    linhas_csv        integer     NOT NULL,
    tabelas_destino   text        NOT NULL,
    importado_em      timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE origem.importacao IS 'Registo da importação: que ficheiro (e com que SHA-256) deu origem aos dados. Não é uma tabela de negócio';
