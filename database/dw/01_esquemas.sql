-- =====================================================================================
-- visuelle_dw — esquemas (camadas) do Data Warehouse — Fase 2
--
-- A base visuelle_dw é um servidor PostgreSQL SEPARADO da origem (visuelle_origem).
-- Não há ligações diretas entre bases (sem dblink nem postgres_fdw): os dados só chegam
-- ao DW através do ETL em Python, que lê a origem e escreve aqui.
-- =====================================================================================

CREATE SCHEMA raw;
COMMENT ON SCHEMA raw IS 'Aterragem: cópia fiel de cada extração (com execucao_id), sem transformações';

CREATE SCHEMA stg;
COMMENT ON SCHEMA stg IS 'Preparação (transitória): dados tipados, limpos e validados; esvaziada e reconstruída em cada execução';

CREATE SCHEMA dw;
COMMENT ON SCHEMA dw IS 'Data Warehouse dimensional (Kimball): dimensões e factos consultados pelo Metabase';

CREATE SCHEMA ml;
COMMENT ON SCHEMA ml IS 'Camada analítica: painel par x semana, variáveis "à data" e conjuntos de treino (regeneráveis)';

CREATE SCHEMA ctl;
COMMENT ON SCHEMA ctl IS 'Controlo: execuções, watermarks, erros, regras de qualidade e quarentena';
