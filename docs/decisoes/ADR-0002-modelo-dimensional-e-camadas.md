# ADR-0002 — Modelo dimensional e camadas raw/stg/dw/ml/ctl num só PostgreSQL

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I5, I16, I19, I20, I26, I28)

> **Nota de 2026-11-10 (Fase 9):** As reviews da Amazon (Fase 9, ADR-0019) ficam numa base documental (MongoDB), fora do DW. No DW entram pelas mesmas camadas: `raw.reviews_amazon` e `raw.produtos_amazon`, `stg.opiniao_atributo`, `dw.fact_opiniao_atributo` e a vista `dw.vw_opiniao_atributo`. O DW continua a ser um só PostgreSQL.

> **Nota de 2026-12-14 (programa de excelência, E06; análise reconstruída, não comparada na altura):** Correspondência com o medalhão, por função: ficheiros originais, `raw` e MongoDB = *bronze*; `stg` = *silver*, mas transitória; `dw` = *gold*; `ml` e `ctl` ficam fora. Um *lakehouse* (Armbrust et al., 2021) resolve os problemas de um *data lake* mais um DW e serve sobretudo a nuvem, com armazenamento e computação separados; o sistema não tem nenhum dos dois, e a opção B acima é a versão mais próxima dele. A arquitetura de Inmon (armazém em 3FN com *data marts* dependentes; Kimball & Ross, 2013, pp. 28–29) também não foi comparada na altura: acrescentaria uma camada quase igual à origem, que já está em 3FN, quando as dimensões conformadas já integram os factos. Texto no cap. 5 do relatório (secção das camadas e tabela das decisões de modelação).

> **Nota de 2026-12-14 (programa de excelência, E07):** A resposta sobre o tipo de SCD foi corrigida. Dizia que os atributos de produto e loja eram estáticos e que não havia mudanças a historizar, mas a `data_lancamento_ref` muda com a data de referência (cap. 6 do relatório). A política por dimensão está no cap. 5 do relatório. O comentário SQL de `dw.dim_produto` (script 05) continua a dizer «atributos estáticos», porque um script já aplicado não se altera; o Anexo A corrige-o.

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
- **P:** Que tipo de SCD usaram? — **R:** Tipo 1 em todas as dimensões, escolhido por atributo. Categoria, cor e tecido só mudam por correção, e as tendências devem usar a classificação corrigida. A `data_lancamento_ref` muda com a data de referência (NULL até ao primeiro evento; pode passar de `primeira_compra` a `reposicao`): cada carga sobrescreve-a, e as versões ficam em `raw.produto_marco`. Um tipo 2 guardaria a data conhecida em cada carga, que nenhum consumidor pede: os modelos recalculam-na a partir dos factos em cada execução. O tipo 2 fica como desenho para produção, não implementado, para a região e o formato da loja e para o termo de pesquisa. A `dim_modelo` tem a coluna `versao`, mas hoje vale sempre 1: as correções foram aplicadas por uma nova execução, com o histórico no Git e nos ADR. A comparação com o tipo 2 é reconstruída (cap. 5 do relatório, tabela da política de alteração por dimensão).

## Gatilhos de revisão

Volume 10× maior; necessidade de reprocessar histórico a partir de ficheiros; adoção de uma fonte semiestruturada.

## Referências

`database/dw/01_esquemas.sql`–`11_vistas_bi.sql`; `docs/decisoes.md` (I5, I16, I19, I20, I28, I31, I33); `docs/relatorio/capitulos/cap5.typ`.
