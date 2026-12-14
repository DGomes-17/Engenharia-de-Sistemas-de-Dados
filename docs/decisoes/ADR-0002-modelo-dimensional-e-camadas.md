# ADR-0002 — Modelo dimensional e camadas raw/stg/dw/ml/ctl num só PostgreSQL

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I5, I16, I19, I20, I26, I28)

> **Nota de 2026-11-10 (Fase 9):** As reviews da Amazon (Fase 9, ADR-0019) ficam numa base documental (MongoDB), fora do DW. No DW entram pelas mesmas camadas: `raw.reviews_amazon` e `raw.produtos_amazon`, `stg.opiniao_atributo`, `dw.fact_opiniao_atributo` e a vista `dw.vw_opiniao_atributo`. O DW continua a ser um só PostgreSQL.

## Contexto

O enunciado pede camadas e processos de ingestão, transformação, limpeza e preparação. A arquitetura de referência do CLAUDE.md fala em landing/bronze → silver → gold. O grupo precisava de um modelo que servisse simultaneamente a análise (métricas, modelos) e os dashboards.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Esquemas `raw` (cópia dos incrementos), `stg` (UNLOGGED, transitório), `dw` (estrela Kimball), `ml` (tabelas analíticas), `ctl` (controlo)** — *escolhida* | uma só tecnologia; integridade referencial; SQL direto no Metabase; testes simples | os nomes não coincidem com bronze/silver/gold; `raw` duplica a origem e guarda cada incremento (≈ 679 MB na auditoria de 2026-11-08; ≈ 1,4 GB a 2026-12-10, com as reviews; prazo de conservação proposto na P-03 de `docs/ideias.md`) |
| B. Medalhão em ficheiros (Parquet) com DuckDB e só a camada gold no PostgreSQL | perto da arquitetura de referência; barato em disco; escala melhor | duas tecnologias; menos restrições; mais código de integração |
| C. Data Vault | histórico e auditabilidade fortes | complexidade desproporcionada para 6 semanas e um dataset estático |
| Não fazer (análise sobre a origem) | nada a construir | não há camadas nem modelo analítico |

## Decisão e trade-off

Opção A: integridade, simplicidade operacional e familiaridade com SQL pesaram mais do que a aproximação literal à arquitetura medalhão.

## Consequências

- **Mais fácil:** restrições (PK no grão, FK, CHECK); membros especiais −1/−2; consultas do Metabase; testes de reconciliação por SQL.
- **Mais difícil:** explicar a correspondência com bronze/silver/gold; crescimento da `raw` sem retenção definida.
- **Dívida aceite:** não há zona de aterragem para os CSV internos (lidos de uma pasta externa, imutável e verificada por SHA-256); só o Google Trends tem cópia datada em `data/landing/gtrends/`.

## Validação

DDL versionado (`database/dw/01–11` na auditoria; `01–16` a 2026-12-10), registo de scripts aplicados (`ctl.script_sql`, I33), testes da Fase 2 (34 passaram na auditoria) e reconciliação da Fase 8 reproduzida.

## Como explicar ao professor

As camadas existem, só têm outros nomes: `raw` é a nossa camada bruta (guarda o que foi extraído em cada execução, com a linhagem), `stg` é a zona de limpeza e validação, `dw` é o modelo em estrela que alimenta os dashboards, e `ml` guarda as tabelas analíticas que os modelos usam. A camada `ctl` regista execuções, watermarks e problemas de qualidade. Escolhemos ter tudo no PostgreSQL para ter integridade referencial e uma só tecnologia para manter.

## Perguntas prováveis do júri

- **P:** Onde está o data lake? — **R:** Não há lake de objetos: os ficheiros originais ficam numa pasta imutável, verificada por SHA-256, e a `raw` guarda cada incremento extraído. Para este volume (≈ 155 MB de CSV) um lake não acrescentava valor; com mais volume passaríamos a Parquet.
- **P:** Porque é que a `stg` é UNLOGGED? — **R:** É transitória: cada carga começa por `TRUNCATE` (até à carga seguinte, guarda o último incremento) e os dados poderiam ser regenerados a partir da `raw`, embora esse reprocessamento não esteja implementado (o ETL extrai sempre da origem, e a recarga das reviews de 2026-12-10 voltou ao MongoDB); não precisa de durabilidade.
- **P:** Que tipo de SCD usaram? — **R:** Tipo 1, porque os atributos de produto e loja são estáticos no dataset; não há mudanças a historizar.

## Gatilhos de revisão

Volume 10× maior; necessidade de reprocessar histórico a partir de ficheiros; adoção de uma fonte semiestruturada.

## Referências

`database/dw/01_esquemas.sql`–`11_vistas_bi.sql`; `docs/decisoes.md` (I5, I16, I19, I20, I28, I31, I33); `docs/relatorio/capitulos/cap5.typ`.
