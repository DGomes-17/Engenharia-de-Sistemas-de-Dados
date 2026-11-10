# ADR-R-0005 — Carga incremental simulada por data de referência e watermark, em vez de CDC ou streaming

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08; **a rever pelo grupo**, ver decisão D-02 da secção 9) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA (a confirmar; registada em `docs/decisoes.md` como D6, I17, I30, I32, I75)

## Contexto

Os dados são históricos e não mudam. Os laboratórios da UC mostraram streaming (PL02, MQTT) e CDC sobre PostgreSQL (PL04). O enquadramento em big data inclui a velocidade.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Incremental simulado: `--data-referencia` + watermark por fonte, janela `]watermark, ref[`, uma transação por fonte** — *escolhida* | determinístico e testável; idempotente; permite reconstruir qualquer estado passado | não há velocidade real; não é CDC |
| B. Replay das compras em streaming (Kafka/Redpanda) para a origem + CDC com Debezium para a `raw` | cobre a velocidade; alinhado com os laboratórios | 2–3 serviços novos; memória; 1–2 semanas de trabalho; testes mais difíceis |
| C. CDC por trigger de auditoria na origem (PL04) | mais simples do que Debezium; mostra CDC | continua sem fluxo contínuo; altera a origem |
| Não fazer (carga total única) | o mais simples | não mostra incrementalidade nem watermark |

## Decisão e trade-off

Opção A: corretude verificável (equivalência incremental = carga única, sem dados futuros) acima de realismo de velocidade. O CDC ficou como alternativa de produção.

## Consequências

- **Mais fácil:** testes de idempotência e de não carregar o futuro; recuperação de falhas (I75); reconstrução a qualquer data.
- **Mais difícil:** justificar a velocidade nos 5 V.
- **Dívida aceite:** sem fluxo contínuo nem latência medida.

## Validação

Na auditoria: 2.ª execução à mesma data sem alterações de negócio (42 tabelas iguais); `test_equivalencia_incremental_vs_carga_unica` e `test_nenhum_passo_incremental_carrega_informacao_futura` passaram.

## Como explicar ao professor

Os nossos dados são históricos, por isso simulámos a passagem do tempo: cada carga recebe uma data de referência e só traz o que já existia nesse dia, a partir do ponto onde a carga anterior parou (o watermark). Tudo o que pertence a uma fonte é gravado numa só transação, por isso uma falha não deixa dados a meio. Provámos que carregar aos bocados dá exatamente o mesmo que carregar tudo de uma vez. Não implementámos streaming nem CDC; [completar com a decisão D-02].

## Perguntas prováveis do júri

- **P:** Isto é CDC? — **R:** Não. É extração incremental por data de negócio. Um CDC leria o log de alterações da base; descrevemos como o faríamos com Debezium.
- **P:** Correr duas vezes muda alguma coisa? — **R:** Não nos dados de negócio: só ficam registos técnicos de execução; verificado na auditoria.
- **P:** E se a carga falhar a meio? — **R:** A transação da fonte é anulada, o watermark não avança e a carga pode repetir-se (I32, I75).

## Gatilhos de revisão

Decisão do grupo sobre a componente de velocidade; indicação do docente.

## Referências

`docs/decisoes.md` (D6, I17, I30, I32, I75); `src/main_etl.py:10-13,188-215,237-240,285-288`; `src/utils/controlo.py`; `tests/test_fase3_factos.py`.
