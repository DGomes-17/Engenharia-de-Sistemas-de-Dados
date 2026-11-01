-- =====================================================================================
-- visuelle_dw — esquema stg (preparação, transitória) — Fase 2: dimensões
-- Tabelas UNLOGGED: são esvaziadas e reconstruídas em cada execução; o histórico fica em raw e dw.
-- =====================================================================================

CREATE UNLOGGED TABLE stg.produto (
    produto_id              integer PRIMARY KEY,
    estacao                 varchar(4),
    tipo_estacao            varchar(2),
    ano_estacao             smallint,
    categoria               varchar(40),
    cor                     varchar(20),
    tecido                  varchar(40),
    atributos_conhecidos    boolean NOT NULL,
    data_lancamento_ref     date,
    origem_data_lancamento  varchar(20)
);

CREATE UNLOGGED TABLE stg.loja (
    loja_id  integer PRIMARY KEY
);
