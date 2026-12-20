# ADR-0001 — Dois servidores PostgreSQL (origem e DW) sem ligação direta

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D1, D3 e I15)

> **Emenda de 2026-12-15 (programa de excelência; E51):** em «Mais fácil», a extração lia a origem numa transação só de leitura, mas com o utilizador que criou a base. Passa a ler com o papel `etl_leitura` (`ORIGEM_LEITURA_USER`), que só tem `SELECT` no esquema `origem`, transações só de leitura por omissão e nenhum privilégio de escrita nem de criação. Um `INSERT`, `DELETE`, `TRUNCATE` ou `CREATE` dá «permission denied», mesmo que a sessão desligue o modo só de leitura (teste numa base temporária, `tests/test_protecao_dados.py`; `tests/unitarios/test_papel_leitura_origem.py`). O papel é criado ou atualizado por `python -m src.bootstrap.configurar_leitura_origem` (idempotente) e no fim de cada `importar_origem`, porque os privilégios pertencem ao esquema, que a importação recria. Sem as variáveis `ORIGEM_LEITURA_*` no `.env`, o ETL lê com `ORIGEM_USER` e avisa. Os verificadores e o comando de eliminação continuam a usar o dono. O papel é do servidor e não da base: o `default_transaction_read_only` vale em todas as bases do servidor da origem. **Estado a 2026-12-15:** na origem principal, o papel ainda não existe e o `.env` ainda não tem as variáveis, por isso o ETL do sistema académico continua a ler com o dono (e avisa). Para o ativar, por esta ordem: pôr `ORIGEM_LEITURA_*` no `.env`, correr `configurar_leitura_origem` e repetir a bateria rápida, o `verificar_fase4` e um micro-lote. Só então a frase do ADR-0019 «o ETL lê com um utilizador só de leitura, como na origem relacional» passa a ser exata.

## Contexto

Os dados chegam como CSV do Visuelle 2.0. O enunciado pede uma arquitetura em camadas com ingestão, transformação, limpeza e preparação, e o grupo quis aplicar as técnicas dos laboratórios (extração com watermark, quarentena, transações por carga). Para isso era preciso um «sistema operacional» de onde extrair e um sistema analítico separado.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Dois servidores PostgreSQL** (origem que simula o sistema transacional + DW), ETL em Python entre eles — *escolhida* | separação OLTP/OLAP realista; extração incremental demonstrável; falhas isoladas; segue o padrão dos laboratórios | dois contentores, duas portas; dados duplicados (origem 863 MB + DW 2,6 GB a 2026-12-10; o DW tinha 1,8 GB na auditoria de 2026-11-08, antes das reviews) |
| B. Um só PostgreSQL com esquemas `origem` e `dw`, transformações em SQL (ELT) | mais simples e rápido; menos memória | mistura sistema operacional e analítico; a extração deixa de ser um passo real |
| C. Carregar os CSV diretamente no DW | mínimo esforço | não há extração incremental nem watermark para mostrar; perde a narrativa do sistema operacional |
| Não fazer (análise direta sobre CSV com pandas/DuckDB) | zero infraestrutura | não cumpre a arquitetura em camadas pedida |

## Decisão e trade-off

Opção A. O que decidiu foi poder demonstrar, com realismo, a extração de um sistema operacional para um sistema analítico, aceitando mais espaço em disco e mais configuração.

## Consequências

- **Mais fácil:** demonstrar a extração por janela `]watermark, referência[` com `COPY … TO STDOUT` numa transação só de leitura; testar que origem e DW são servidores distintos.
- **Mais difícil:** arranque e reprodução (duas bases, ≈ 4 min de importação nesta máquina); uso de disco.
- **Dívida aceite:** a origem é uma importação estática (bootstrap) e não um sistema vivo; não há CDC (ver ADR-0005).

## Validação

`tests/test_fase0_bases.py::test_origem_e_dw_sao_servidores_distintos` (passou na auditoria); reconciliação origem↔DW da Fase 8 reproduzida pela auditoria (68 grandezas iguais, secção 3.5 do relatório da auditoria).

## Como explicar ao professor

Numa empresa real, as lojas escrevem num sistema transacional e a análise corre noutro sistema, para não interferir com a operação. Reproduzimos isso com duas bases PostgreSQL: a de origem faz de sistema operacional da ZAZA e o DW só recebe dados através do nosso ETL. Assim conseguimos mostrar a extração incremental, a quarentena e o controlo de execuções que vimos nas aulas. O preço é mais espaço em disco e um contentor a mais, aceitável num protótipo.

## Perguntas prováveis do júri

- **P:** Porque não uma única base com dois esquemas? — **R:** Porque queríamos separação de responsabilidades e de falhas e uma extração verdadeira; com um só servidor, o ETL podia ser substituído por `INSERT … SELECT` e deixava de haver nada para demonstrar.
- **P:** A base de origem é um sistema real? — **R:** Não. É uma simulação: os CSV são importados uma vez (bootstrap) e tratados como se fossem o sistema das lojas. Está declarado no relatório.
- **P:** Quanto custa esta separação? — **R:** Cerca de 3,5 GB em disco a 2026-12-10 (origem 863 MB e DW 2,6 GB; 2,7 GB na auditoria de 2026-11-08, antes das reviews e da robustez) e uns 4 minutos de importação (214 s, medidos na auditoria).

## Gatilhos de revisão

Máquina de demonstração com pouco disco ou memória; adoção de uma fonte com CDC real (Debezium); mudança para processamento em ficheiros (DuckDB/Parquet).

## Referências

`docs/decisoes.md` (D1, D3, I15); `docker/docker-compose.yml`; `src/etl/extratores/extract_origem.py:67-84`; `tests/test_fase0_bases.py`.
