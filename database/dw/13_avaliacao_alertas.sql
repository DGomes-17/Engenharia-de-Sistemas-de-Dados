-- =====================================================================================
-- visuelle_dw — Avaliação dos alertas (decisão D-03; Fase 5)
--
-- Três tabelas ml, regeneradas em cada execução pelas etapas de src/main_analise.py:
--   * ml.antecedencia_deteccao   etapa `deteccao`: alertas e antecedência equivalente da deteção precoce por
--                                produto (origens de 2019, alvo conhecido)
--   * ml.curva_espera_deteccao   etapa `deteccao`: precisão no top-10% de uma regra sem modelo que espera k dias
--   * ml.persistencia_alertas    etapa `tendencias`: persistência dos alertas por atributo (z-score robusto)
-- As definições estão em src/analise/avaliacao_alertas.py.
--
-- Aplicado por src/bootstrap/criar_dw.py (criação nova: depois de 01–12; DW existente: --atualizar).
-- =====================================================================================

CREATE TABLE ml.antecedencia_deteccao (
    modelo_codigo                  varchar(30)      PRIMARY KEY,
    n_cortes                       smallint         NOT NULL CHECK (n_cortes >= 0),
    n_top10                        integer          NOT NULL CHECK (n_top10 >= 0),
    n_alertas                      integer          NOT NULL CHECK (n_alertas >= 0),
    n_verdadeiros                  integer          NOT NULL CHECK (n_verdadeiros BETWEEN 0 AND n_alertas),
    precisao_alertas               double precision CHECK (precisao_alertas BETWEEN 0 AND 1),
    cobertura_alertas              double precision CHECK (cobertura_alertas BETWEEN 0 AND 1),
    prec_top10_modelo              double precision CHECK (prec_top10_modelo BETWEEN 0 AND 1),
    prec_top10_vendas_d14          double precision CHECK (prec_top10_vendas_d14 BETWEEN 0 AND 1),
    antecedencia_equivalente_dias  smallint         CHECK (antecedencia_equivalente_dias BETWEEN 0 AND 69),
    execucao_id                    bigint           NOT NULL REFERENCES ctl.execucao (execucao_id)
);
COMMENT ON TABLE ml.antecedencia_deteccao IS
  'Deteção precoce por produto, origens de 2019 agregadas, por modelo. Alertas (aceleracao_forte): precisão = '
  'verdadeiros positivos / alertas; cobertura = verdadeiros positivos / produtos do top-10% real. '
  'prec_top10_modelo = média dos cortes da precisão no top-10%. prec_top10_vendas_d14 = a mesma métrica para a '
  'regra sem modelo na origem (ordenar pelos talões D1–14). antecedencia_equivalente_dias = menor número de dias '
  'de vendas que a regra sem modelo tem de esperar para igualar o modelo (0 = a regra já iguala na origem)';

CREATE TABLE ml.curva_espera_deteccao (
    dias_espera     smallint         PRIMARY KEY CHECK (dias_espera BETWEEN 0 AND 69),
    n_cortes        smallint         NOT NULL CHECK (n_cortes >= 0),
    precisao_media  double precision CHECK (precisao_media BETWEEN 0 AND 1),
    execucao_id     bigint           NOT NULL REFERENCES ctl.execucao (execucao_id)
);
COMMENT ON TABLE ml.curva_espera_deteccao IS
  'Precisão no top-10% (média dos cortes de 2019) de uma regra sem modelo que ordena os produtos pelas unidades '
  'vendidas desde o lançamento até à origem + dias_espera. Em 0 só usa os talões D1–14';

CREATE TABLE ml.persistencia_alertas (
    tipo               varchar(10)      NOT NULL CHECK (tipo IN ('categoria', 'cor', 'tecido', 'todos')),
    direcao            varchar(14)      NOT NULL CHECK (direcao IN ('subida_anomala', 'queda_anomala')),
    n_alertas          integer          NOT NULL CHECK (n_alertas >= 0),
    n_avaliaveis       integer          NOT NULL CHECK (n_avaliaveis BETWEEN 0 AND n_alertas),
    n_persistentes     integer          NOT NULL CHECK (n_persistentes BETWEEN 0 AND n_avaliaveis),
    taxa_persistencia  double precision CHECK (taxa_persistencia BETWEEN 0 AND 1),
    taxa_base          double precision CHECK (taxa_base BETWEEN 0 AND 1),
    lift               double precision CHECK (lift >= 0),
    execucao_id        bigint           NOT NULL REFERENCES ctl.execucao (execucao_id),
    PRIMARY KEY (tipo, direcao)
);
COMMENT ON TABLE ml.persistencia_alertas IS
  'Alertas por atributo (|z| >= 3). Um alerta na semana s é persistente se a média do crescimento homólogo nas '
  '4 semanas seguintes fica a >= 1 MAD escalado da linha de base da semana s, no mesmo sentido. taxa_base = a '
  'mesma medida nas semanas sem alerta; lift = taxa_persistencia / taxa_base. Só semanas com as 4 seguintes '
  'terminadas (n_avaliaveis)';
