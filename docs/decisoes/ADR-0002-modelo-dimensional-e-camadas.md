# ADR-0002 — Modelo dimensional e camadas raw/stg/dw/ml/ctl num só PostgreSQL

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I5, I16, I19, I20, I26, I28)

> **Nota de 2026-11-10 (Fase 9):** As reviews da Amazon (Fase 9, ADR-0019) ficam numa base documental (MongoDB), fora do DW. No DW entram pelas mesmas camadas: `raw.reviews_amazon` e `raw.produtos_amazon`, `stg.opiniao_atributo`, `dw.fact_opiniao_atributo` e a vista `dw.vw_opiniao_atributo`. O DW continua a ser um só PostgreSQL.

> **Nota de 2026-12-14 (programa de excelência, E06; análise reconstruída, não comparada na altura):** Correspondência com o medalhão, por função: ficheiros originais, `raw` e MongoDB = *bronze*; `stg` = *silver*, mas transitória; `dw` = *gold*; `ml` e `ctl` ficam fora. Um *lakehouse* (Armbrust et al., 2021) resolve os problemas de um *data lake* mais um DW e serve sobretudo a nuvem, com armazenamento e computação separados; o sistema não tem nenhum dos dois, e a opção B acima é a versão mais próxima dele. A arquitetura de Inmon (armazém em 3FN com *data marts* dependentes; Kimball & Ross, 2013, pp. 28–29) também não foi comparada na altura: acrescentaria uma camada quase igual à origem, que já está em 3FN, quando as dimensões conformadas já integram os factos. Texto no cap. 5 do relatório (secção das camadas e tabela das decisões de modelação).

> **Nota de 2026-12-14 (programa de excelência, E07):** A resposta sobre o tipo de SCD foi corrigida. Dizia que os atributos de produto e loja eram estáticos e que não havia mudanças a historizar, mas a `data_lancamento_ref` muda com a data de referência (cap. 6 do relatório). A política por dimensão está no cap. 5 do relatório. O comentário SQL de `dw.dim_produto` (script 05) continua a dizer «atributos estáticos», porque um script já aplicado não se altera; o Anexo A corrige-o.

> **Emenda de 2026-12-15 (programa de excelência, E50; reprocessamento a partir da `raw`):** o reprocessamento sem voltar à origem, que justifica guardar cada incremento na `raw`, passa de possível a implementado e testado. `src/etl/extratores/extract_raw.py` devolve, a partir da `raw` de um DW, o mesmo que os extratores da origem e do MongoDB: mesmas colunas, tipos e ordem, e a mesma janela ]watermark, referência[. De cada chave conta a última cópia e, nos dados versionados, a última versão. Liga-se ao `carregar_fonte` e à `etapa_dimensoes` do ETL sem mudar nada a jusante. `python -m src.utils.verificar_reprocessamento` reconstrói os factos numa base temporária e compara-os com os do DW por chaves naturais, com EXCEPT nos dois sentidos; não abre a origem nem o MongoDB (nos testes, a origem é inalcançável), e o DW só é lido. Validação: `tests/test_reprocessamento.py`, com 21 testes em bases temporárias. Os três factos internos, o Google Trends e as reviews de DW temporários carregados pelo ETL reprocessam-se iguais, e a comparação deteta uma linha alterada e uma apagada. Sobre a `raw` do DW principal, a primeira extração das reviews (`execucao_id` 12, anterior à recarga de 2026-12-10), com a regra da P-07, dá as mesmas 6 433 linhas do facto: a recarga não precisava de voltar ao MongoDB. A recuperação de linhas da Q08 não se conta como ganho, porque a Q08 tem 0 casos no DW. A comparação dos cinco factos com o DW principal não foi corrida (cria uma base temporária de 1,5 a 2 GB e carrega 3,15 M de talões num só DataFrame); só as 6 433 linhas das reviews estão demonstradas. A resposta sobre a `stg` UNLOGGED («os dados podem ser regenerados a partir da `raw`») passa a ter comando e testes. As camadas não mudam. Limites escritos no extrator: a `raw` não regista ausências, e um conteúdo A→B→A em `raw.produtos_amazon` seria lido como B (não ocorrem nos dados atuais). Uma retenção como a da P-03 deixaria de permitir este reprocessamento nas semanas apagadas, e esse custo entra no trade-off dessa proposta.

> **Nota de 2026-12-20 (passo conceptual em DFM, técnica das aulas; P-24 de `docs/ideias.md`):** o relatório passa a ter o esquema conceptual de cada facto no *Dimensional Fact Model* (Golfarelli, Maio & Rizzi, 1998), a notação usada nas aulas. São 8 esquemas de factos para as 7 tabelas, porque `fact_previsao` tem dois grãos e, no DFM, cada medida tem uma só definição (Def. 2): PREVISÃO DE PRODUTO e PREVISÃO DE ATRIBUTO. Os esquemas foram desenhados depois da implementação, a partir do DW tal como está, com o método do §5 do artigo (factos, árvore de atributos, podas e enxertos, dimensões, medidas, hierarquias); são uma reconstrução e **não mudam o modelo lógico**, nenhuma tabela nem nenhum resultado. Dão forma gráfica a três regras que já existiam por escrito: os dois grãos de `fact_previsao` (desvio do ADR-0006), a regra dos factos semanais (I19: a hierarquia da data contraída à semana, ao ano ISO e ao n.º da semana) e as restrições de agregação do Anexo A.4 (linhas tracejadas com os operadores permitidos). A notação de 1998 não representa as dependências entre dimensões (por exemplo, semana-alvo = semana de origem + 7 × horizonte) nem a soma só dentro do mesmo tipo de atributo; ficam nas legendas. Texto no cap. 5 do relatório (subsecções «Esquema conceptual: o Dimensional Fact Model» e «Do esquema conceptual ao esquema lógico»); figuras em `docs/relatorio/figuras/fig5_dfm_*.typ`.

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
- **P:** Nas aulas usou-se a notação de Golfarelli (DFM). Onde está? — **R:** No cap. 5 do relatório, como passo conceptual: um esquema de factos por grão (8 para as 7 tabelas). Foi desenhado depois da implementação, a partir do DW, e di-lo; não muda o modelo lógico. O que acrescenta à estrela é o que ela não mostra: as hierarquias, os arcos opcionais e, por medida e dimensão, os operadores de agregação permitidos. Mostra também porque é que `fact_previsao` é um desvio: no DFM, os dois grãos são dois factos (nota de 2026-12-20).

## Gatilhos de revisão

Volume 10× maior; necessidade de reprocessar histórico a partir de ficheiros; adoção de uma fonte semiestruturada.

## Referências

`database/dw/01_esquemas.sql`–`11_vistas_bi.sql`; `docs/decisoes.md` (I5, I16, I19, I20, I28, I31, I33); `docs/relatorio/capitulos/cap5.typ`; Golfarelli, M., Maio, D., & Rizzi, S. (1998). The Dimensional Fact Model: A conceptual model for data warehouses. *International Journal of Cooperative Information Systems*, *7*(2–3), 215–247. https://doi.org/10.1142/S0218843098000118
