# ADR-0005 — Carga incremental simulada por data de referência e watermark, com micro-lotes semanais para a velocidade, em vez de CDC ou streaming

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08, completado com a decisão D-02) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D6, I17, I30, I32, I75); a D-02 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-10 (D-02):** A velocidade passou a ser demonstrada em micro-lotes semanais (`src/main_microlotes.py`, `docs/fase10_microlotes.md`). Usam o mesmo ETL, numa base de demonstração separada. Os tempos medidos estão em «Validação».

> **Emenda de 2026-12-10 (auditoria final; LING-20):** «corretude» (forma do português do Brasil) passa a «correção».

> **Emenda de 2026-12-19 (programa de excelência; tempos dos micro-lotes):** os tempos de «Validação» são os de 2026-11-10 e ficam como registo. A 2026-12-10, com as mesmas linhas, um lote com as tendências demorou cerca de 52 s, com o ETL em 13 a 14 s, e um lote com a deteção 232 s (`docs/fase10_microlotes.md`; relatório, cap. 10 e Anexo H, H.5). A resposta do júri sobre a velocidade passa a usar estes valores. Os tempos dependem da máquina e da memória livre: na gravação do plano B de 2026-12-19, com pouca memória livre, o lote com as tendências levou 137 s de relógio (`docs/apresentacao/roteiro-demo.md`).

## Contexto

Os dados são históricos e não mudam. Os laboratórios da UC mostraram *streaming* (PL02, MQTT) e CDC sobre PostgreSQL (PL04). O enunciado pede um cenário de big data, e a velocidade é um dos 5 V. As decisões que o sistema apoia (reforçar ou repor um produto, ler uma tendência) são semanais.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Incremental simulado: `--data-referencia` + *watermark* por fonte, janela `]watermark, ref[`, uma transação por fonte; para a velocidade, micro-lotes de uma semana de negócio numa base de demonstração** — *escolhida* | determinístico e testável; idempotente; reconstrói qualquer estado passado; a latência de um lote é medida; sem serviços novos | não há fluxo contínuo; não é CDC |
| B. *Replay* dos talões para a origem, com inserção progressiva, e ETL a cada N segundos | aproxima-se do tempo quase real | altera a importação da origem; o resultado depende do relógio, o que torna os testes mais difíceis |
| C. Kafka ou Redpanda com Debezium (CDC) da origem para a `raw` | velocidade real; alinhado com os laboratórios | 2 a 3 serviços novos e mais memória numa máquina de 8–16 GB; 1–2 semanas de trabalho perto da entrega |
| D. CDC por *trigger* de auditoria na origem (PL04) | mais simples do que o Debezium; mostra CDC | continua sem fluxo contínuo; altera a origem |
| Não fazer (carga total única) | o mais simples | não mostra incrementalidade, *watermark* nem velocidade |

## Decisão e trade-off

Opção A. A correção verificável pesou mais do que o realismo da velocidade:
- carregar aos bocados dá o mesmo que carregar de uma vez;
- nunca entram dados do futuro.

Os micro-lotes mostram o sistema a atualizar-se e medem a latência, sem pôr esse rigor em risco. O CDC fica descrito como evolução para produção (`docs/fase10_microlotes.md` §7). O modelo de dados não muda com ele.

## Consequências

- **Mais fácil:**
  - os testes de idempotência e de não carregar o futuro;
  - a recuperação de falhas (I75) e a reconstrução a qualquer data;
  - a demonstração ao vivo: uma semana de negócio entra em minuto e meio.
- **Mais difícil:** responder a perguntas sobre latência ao segundo; o sistema não a tem.
- **Dívida aceite:**
  - não há fluxo contínuo;
  - cada lote relê as dimensões completas e o CSV do Google Trends inteiro, cerca de 5 s;
  - a análise não é incremental: a deteção, a sensibilidade e a previsão demoram minutos e ficam fora dos lotes por omissão.

## Validação

- **Testes da Fase 3:**
  - a 2.ª execução à mesma data não altera nenhum dado de negócio (42 tabelas iguais, na auditoria);
  - `test_equivalencia_incremental_vs_carga_unica`;
  - `test_nenhum_passo_incremental_carrega_informacao_futura`.
- **Micro-lotes** (D-02, `tests/test_fase10_microlotes.py`):
  - os *watermarks* avançam uma semana por lote e nunca passam a data de referência;
  - repetir um lote não muda os factos;
  - o DW principal fica igual.
- **Tempos medidos a 2026-11-10:**
  - um lote com as tendências demorou 92–94 s, dos quais 17–28 s de ETL, para cerca de 23 mil linhas de talões e 62–67 mil linhas lidas nas fontes de factos;
  - um lote com a deteção demorou 182 s.
- **Sem dados do futuro:** com dados só até 2019-10-28, a base de demonstração deu as mesmas previsões e os mesmos 14 alertas que o DW principal, para os 71 produtos que chegaram ao dia 14 nessa semana.

## Como explicar ao professor

Os nossos dados são históricos, por isso simulámos a passagem do tempo. Cada carga recebe uma data de referência e só traz o que já existia nesse dia, a partir do ponto onde a carga anterior parou (o *watermark*). Tudo o que pertence a uma fonte é gravado numa só transação, por isso uma falha não deixa dados a meio. Para mostrar a velocidade, corremos o mesmo ETL em micro-lotes de uma semana numa base de demonstração: cada lote extrai só a semana nova, recalcula as tendências e demora cerca de minuto e meio. Um fluxo contínuo, com CDC, é a evolução para produção e não muda o modelo de dados.

## Perguntas prováveis do júri

- **P:** Isto é CDC? — **R:** Não. É extração incremental por data de negócio. Um CDC leria o *log* de alterações da base; descrevemos como o faríamos com o Debezium.
- **P:** Então onde está a velocidade? — **R:** É emulada e medida. Em micro-lotes de uma semana, o ETL demora 13 a 14 s, e o lote completo com as tendências cerca de 52 s (medição de 2026-12-10; a 2026-11-10 tinham sido 17 a 28 s e cerca de 93 s). Mostramos um lote ao vivo e a dashboard a mudar.
- **P:** Porque não Kafka? — **R:**
  - são 2 a 3 serviços novos e mais memória numa máquina de 8–16 GB;
  - as decisões que apoiamos são semanais, por isso um fluxo ao segundo não muda nenhuma decisão;
  - fica descrito como evolução.
- **P:** Correr duas vezes muda alguma coisa? — **R:** Não nos dados de negócio. Só ficam registos técnicos de execução, e há um teste que repete um lote.
- **P:** E se a carga falhar a meio? — **R:** A transação da fonte é anulada, o *watermark* não avança e a carga pode repetir-se (I32, I75).

## Gatilhos de revisão

- Uma indicação do docente sobre a velocidade.
- Uma fonte com eventos contínuos, por exemplo os cliques da loja online.
- Decisões com cadência diária ou inferior.

## Referências

`docs/decisoes.md` (D6, I17, I30, I32, I75); `src/main_etl.py`; `src/utils/controlo.py`; `src/main_microlotes.py`; `tests/test_fase3_factos.py`; `tests/test_fase10_microlotes.py`; `docs/fase10_microlotes.md`; `docs/enquadramento_5v.md`.
