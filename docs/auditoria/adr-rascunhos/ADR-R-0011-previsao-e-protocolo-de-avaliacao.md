# ADR-R-0011 — Previsão por atributo e protocolo de avaliação (origem móvel, comparação emparelhada, bootstrap)

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA (a confirmar; registada em `docs/decisoes.md` como I59–I65)

## Contexto

O enunciado pede séries temporais para prever a procura de produtos ou categorias e avaliação com métricas apropriadas. As séries por atributo (categoria, cor, tecido) são contínuas mas curtas: cerca de 3 ciclos anuais.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Sazonal ingénuo (puro e com constante), Holt-Winters aditivo (sazonalidade 52) e regressões sobre o resíduo do ingénuo com momentum, aceleração e Google Trends; origens semanais desde 2019, reajuste mensal; MAE (log), MASE, WAPE e viés; IC por bootstrap em blocos** — *escolhida* | modelos explicáveis; comparação justa nas mesmas linhas; incerteza quantificada | sem sMAPE nem RMSE; MAE numa escala logarítmica difícil de ler; 2019 não independente |
| B. SARIMA / Prophet / LightGBM global | ferramentas conhecidas, mais flexíveis | poucas temporadas para SARIMA(52); mais parâmetros, mais risco de sobreajuste |
| C. Um só corte treino/teste | simples | uma só origem: resultados frágeis |
| Não fazer | — | não cumpre o enunciado |

## Decisão e trade-off

Opção A: rigor de comparação (mesmas linhas, intervalos de confiança, referência ingénua) acima de variedade de modelos. O resultado honesto: só o momentum dos talões bate o sazonal ingénuo a 1 semana (≈ +12% de MAE nas origens de 2019, não independentes); ETS e Google Trends não ganham a 4 e 8 semanas.

## Consequências

- **Mais fácil:** defender a avaliação; mostrar resultados negativos com o mesmo destaque.
- **Mais difícil:** explicar a escala logarítmica e converter as previsões em quantidades para o planeamento (achado C2b-04).
- **Dívida aceite:** sem sMAPE/RMSE (achado C1-08); período independente curto (dez/2019–fev/2020).

## Validação

`dw.vw_avaliacao_modelo` igual ao Python (teste da Fase 6); `ml.comparacao_atributo` (126 linhas reconciliadas pela auditoria); testes anti-fuga.

## Como explicar ao professor

Comparámos todos os modelos contra a referência mais difícil de bater em moda sazonal: «a mesma semana do ano anterior». Cada modelo é avaliado nas mesmas semanas e categorias que essa referência, e o ganho tem um intervalo de confiança. O único sinal que ajuda é o ritmo recente das vendas, e só a uma semana; os modelos mais sofisticados não ganharam com três anos de dados. Isso é uma conclusão útil: diz onde vale a pena investir.

## Perguntas prováveis do júri

- **P:** Porque não usaram Prophet ou SARIMA? — **R:** Com cerca de três ciclos anuais, SARIMA com período 52 é instável; o Holt-Winters representa a família e já perde para o ingénuo.
- **P:** Porque é que o MAE está em escala logarítmica? — **R:** Porque as intensidades variam muito entre atributos; o WAPE e o viés são reportados na escala original.
- **P:** O que é o MASE aqui? — **R:** O erro dividido pelo erro médio do sazonal ingénuo nas semanas anteriores à origem; abaixo de 1 é melhor do que a referência.

## Gatilhos de revisão

Mais dados (outro ano); decisão de acrescentar sMAPE/RMSE; uso das previsões no planeamento de reposições.

## Referências

`src/analise/previsao.py`; `src/analise/avaliacao.py`; `database/dw/10_vistas.sql`; `docs/decisoes.md` (I59–I65); Hyndman e Athanasopoulos (2021).
