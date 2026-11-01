-- =====================================================================================
-- visuelle_origem — chaves estrangeiras e índices (Fase 1)
-- Aplicado DEPOIS da carga em massa, na mesma transação: se alguma referência falhar,
-- toda a importação é anulada (rollback) e a base fica como estava.
-- =====================================================================================

-- ------------------------------------------------------------------ chaves estrangeiras
ALTER TABLE origem.compra_cliente
    ADD CONSTRAINT fk_compra_cliente   FOREIGN KEY (cliente_id) REFERENCES origem.cliente (cliente_id),
    ADD CONSTRAINT fk_compra_loja      FOREIGN KEY (loja_id)    REFERENCES origem.loja (loja_id),
    ADD CONSTRAINT fk_compra_produto   FOREIGN KEY (produto_id) REFERENCES origem.produto (produto_id);

ALTER TABLE origem.lancamento_produto_loja
    ADD CONSTRAINT fk_lancamento_produto FOREIGN KEY (produto_id) REFERENCES origem.produto (produto_id),
    ADD CONSTRAINT fk_lancamento_loja    FOREIGN KEY (loja_id)    REFERENCES origem.loja (loja_id);

ALTER TABLE origem.venda_semanal_relatorio
    ADD CONSTRAINT fk_venda_lancamento FOREIGN KEY (produto_id, loja_id)
        REFERENCES origem.lancamento_produto_loja (produto_id, loja_id);

ALTER TABLE origem.desconto_semanal
    ADD CONSTRAINT fk_desconto_lancamento FOREIGN KEY (produto_id, loja_id)
        REFERENCES origem.lancamento_produto_loja (produto_id, loja_id);

-- reposicao liga diretamente a produto e loja: 72% dos pares abastecidos não estão no relatório
ALTER TABLE origem.reposicao
    ADD CONSTRAINT fk_reposicao_produto FOREIGN KEY (produto_id) REFERENCES origem.produto (produto_id),
    ADD CONSTRAINT fk_reposicao_loja    FOREIGN KEY (loja_id)    REFERENCES origem.loja (loja_id);

-- ------------------------------------------------------------------ índices
-- Extração incremental por data de negócio (Fase 3: watermark + data de referência)
CREATE INDEX ix_compra_data_hora          ON origem.compra_cliente (data_hora);
CREATE INDEX ix_venda_semana_inicio       ON origem.venda_semanal_relatorio (semana_inicio);
CREATE INDEX ix_desconto_semana_inicio    ON origem.desconto_semanal (semana_inicio);
CREATE INDEX ix_reposicao_semana_inicio   ON origem.reposicao (semana_inicio);

-- Junções e consultas por produto/loja/cliente
CREATE INDEX ix_compra_produto_data       ON origem.compra_cliente (produto_id, data_hora);
CREATE INDEX ix_compra_loja               ON origem.compra_cliente (loja_id);
CREATE INDEX ix_compra_cliente            ON origem.compra_cliente (cliente_id);
CREATE INDEX ix_reposicao_produto_loja    ON origem.reposicao (produto_id, loja_id);
CREATE INDEX ix_lancamento_loja           ON origem.lancamento_produto_loja (loja_id);
