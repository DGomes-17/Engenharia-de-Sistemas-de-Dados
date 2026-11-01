-- =====================================================================================
-- visuelle_dw — esquema raw (aterragem) — Fase 2: extrações para as dimensões
-- Cada linha guarda a execução que a extraiu (rastreabilidade). Sem transformações.
-- As tabelas raw dos factos são acrescentadas na Fase 3 (internos) e na Fase 4 (Google Trends).
-- =====================================================================================

CREATE TABLE raw.produto (
    execucao_id           bigint  NOT NULL REFERENCES ctl.execucao (execucao_id),
    produto_id            integer NOT NULL,
    estacao               varchar(4),
    categoria             varchar(40),
    cor                   varchar(20),
    tecido                varchar(40),
    atributos_conhecidos  boolean NOT NULL,
    PRIMARY KEY (execucao_id, produto_id)
);
COMMENT ON TABLE raw.produto IS 'Cópia de origem.produto por execução (caminho_imagem não é extraído — decisão D9)';

CREATE TABLE raw.loja (
    execucao_id  bigint  NOT NULL REFERENCES ctl.execucao (execucao_id),
    loja_id      integer NOT NULL,
    PRIMARY KEY (execucao_id, loja_id)
);
COMMENT ON TABLE raw.loja IS 'Cópia de origem.loja por execução';

CREATE TABLE raw.produto_marco (
    execucao_id         bigint  NOT NULL REFERENCES ctl.execucao (execucao_id),
    produto_id          integer NOT NULL,
    primeira_reposicao  date,
    primeira_compra     timestamp,
    PRIMARY KEY (execucao_id, produto_id)
);
COMMENT ON TABLE raw.produto_marco IS
  'Datas do PRIMEIRO evento de cada produto conhecidas na data de referência da execução '
  '(semana de reposição já terminada; talão anterior à data de referência). Base de data_lancamento_ref';
