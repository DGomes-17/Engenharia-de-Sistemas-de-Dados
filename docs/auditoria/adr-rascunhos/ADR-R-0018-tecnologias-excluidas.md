# ADR-R-0018 — Tecnologias excluídas: NoSQL, lake de objetos, Spark, Kafka e orquestrador dedicado

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08; **depende das decisões D-01 e D-02** da secção 9) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA (a confirmar; registada em `docs/decisoes.md` como D3 e no cap. 3, linha 159)

> **Nota de 2026-11-09:** o NoSQL deixou de estar excluído. O ADR-0019 (Aceite) introduz o MongoDB para os documentos das reviews da Amazon (Fase 9). Lake, Spark, Kafka e orquestrador continuam excluídos (D-02: velocidade em micro-lotes com o ETL existente). Este rascunho tem de ser atualizado antes de ser aceite.

## Contexto

As propostas iniciais previam MinIO, MongoDB, Redpanda/Kafka, Debezium, Spark e Airflow/Prefect. O volume real é pequeno (≈ 155 MB de CSV, 3,2 M linhas de talões) e as máquinas do grupo têm 8–16 GB de RAM.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Componentes mínimos: dois PostgreSQL, Python, Metabase** — *escolhida* | cabe num portátil; tudo testado; menos peças para explicar | pouca diversidade de sistemas de dados (entregável 5); sem velocidade |
| B. Acrescentar NoSQL (MongoDB ou JSONB) para uma fonte semiestruturada | variedade de sistemas justificada | só faz sentido se houver dados semiestruturados (decisão D-01) |
| C. Acrescentar streaming/CDC (Redpanda + Debezium) | velocidade demonstrável; laboratórios | memória e tempo; risco perto da entrega |
| D. Spark / orquestrador (Airflow, Prefect) | escala e agendamento | desproporcionado para o volume; pesado em 8 GB |
| Não fazer (nada a decidir) | — | — |

## Decisão e trade-off

Opção A: simplicidade, explicabilidade e cabimento em portáteis acima de diversidade tecnológica. As opções B e C ficam condicionadas às decisões do grupo sobre variedade e velocidade.

## Consequências

- **Mais fácil:** reprodução num clone limpo (verificada); explicação de todas as peças.
- **Mais difícil:** responder «que tipos de sistemas de dados usaram?» com mais do que relacional + BI.
- **Dívida aceite:** sem lake nem NoSQL; sem agendamento.

## Validação

Execução completa pela auditoria com memória máxima de 1,4 GB em Python e ≈ 4,6 GB nos contentores (com o Metabase).

## Como explicar ao professor

Escolhemos o mínimo de tecnologias que resolve o problema com o volume que temos, porque cada peça a mais é uma peça a configurar, testar e explicar. Sabemos onde entrariam as outras: um armazenamento de documentos se tivermos reviews ou posts em JSON, e um fluxo de eventos com CDC se quisermos mostrar velocidade. [Completar com as decisões D-01 e D-02.]

## Perguntas prováveis do júri

- **P:** Isto é big data? — **R:** O volume real é moderado; o enquadramento nos 5 V tem de dizer o que é real e o que é emulado, e como o sistema escalaria (achados C1-01 e D-01).
- **P:** Porque não Spark? — **R:** Porque 3,2 M linhas cabem em memória num portátil; Spark acrescentaria custo sem benefício.
- **P:** E um orquestrador? — **R:** As etapas são encadeadas por linha de comandos com registo em `ctl.execucao`; um agendador é a proposta para produção.

## Gatilhos de revisão

Decisões D-01 e D-02; volume 10× maior.

## Referências

`docs/decisoes.md` (D3); `docs/relatorio/cap3_planeamento.md:159`; `docker/docker-compose.yml`.
