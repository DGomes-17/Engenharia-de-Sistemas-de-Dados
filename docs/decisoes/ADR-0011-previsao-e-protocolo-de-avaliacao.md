# ADR-0011 — Previsão por atributo e protocolo de avaliação (origem móvel, comparação emparelhada, bootstrap; MAE, MASE, WAPE, sMAPE e RMSE)

**Estado:** Aceite a 2026-11-10 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08, completado com a decisão D-09) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I59–I65); a D-09 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-10 (D-09):** A avaliação passou a incluir o sMAPE e o RMSE, nos dois níveis (`database/dw/14_metricas_smape_rmse.sql`). As métricas que já existiam não mudaram. Os resultados estão em «Validação».

> **Emenda de 2026-12-10 (auditoria final; LING-14):** as duas obras citadas passam a ter a entrada completa em APA 7 nas «Referências»; Hyndman e Athanasopoulos (2021) não tinha entrada em lado nenhum.

## Contexto

O enunciado pede séries temporais para prever a procura de produtos ou categorias e avaliação com métricas apropriadas. As séries por atributo (categoria, cor, tecido) são contínuas mas curtas: cerca de 3 ciclos anuais. O `CLAUDE.md` §7 lista cinco métricas para a previsão: MAE, RMSE, WAPE, sMAPE e MASE. Até à D-09 faltavam duas (achado C1-08).

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Sazonal ingénuo (puro e com constante), Holt-Winters aditivo (sazonalidade 52) e regressões sobre o resíduo do ingénuo com momentum, aceleração e Google Trends; origens semanais desde 2019, reajuste mensal; MAE (log), MASE, WAPE, viés, sMAPE e RMSE; IC por bootstrap em blocos para o ganho emparelhado** — *escolhida* | modelos explicáveis; comparação justa nas mesmas linhas; incerteza quantificada; cada métrica responde a uma pergunta diferente | MAE numa escala logarítmica difícil de ler; 2019 não independente; sMAPE e RMSE sem IC |
| B. SARIMA / Prophet / LightGBM global | ferramentas conhecidas, mais flexíveis | poucas temporadas para SARIMA(52); mais parâmetros, mais risco de sobreajuste |
| C. Um só corte treino/teste | simples | uma só origem: resultados frágeis |
| D. Só as métricas iniciais, justificando a ausência do sMAPE e do RMSE | sem trabalho | deixa sem resposta a pergunta sobre os erros grandes (RMSE) e sobre o erro relativo limitado (sMAPE) |
| Não fazer | — | não cumpre o enunciado |

## Decisão e trade-off

Opção A: rigor de comparação (mesmas linhas, intervalos de confiança, referência ingénua) acima de variedade de modelos. O resultado honesto: só o momentum dos talões bate o sazonal ingénuo a 1 semana (≈ +12% de MAE nas origens de 2019, não independentes); ETS e Google Trends não ganham a 4 e 8 semanas.

**Porquê cada métrica:**

| Métrica | O que mede |
|---|---|
| MAE (escala log) | o erro relativo típico, comparável entre atributos de tamanhos muito diferentes |
| MASE | o erro face ao sazonal ingénuo dentro da amostra (abaixo de 1, melhor) |
| WAPE e viés | o erro e a tendência a prever a mais ou a menos, pesados pelo volume |
| sMAPE (D-09) | o erro relativo simétrico, limitado entre 0 e 2 |
| RMSE (D-09) | o peso dos erros grandes, os que causam roturas ou excesso de stock |

Ficam na escala original (intensidade no nível atributo, unidades no nível produto), como o WAPE. Um termo do sMAPE com y = ŷ = 0 vale 0. Não têm intervalo de confiança, como o MASE e o WAPE: só o ganho emparelhado tem *bootstrap*. Por não usarem sorteios, os IC atuais não mudam.

## Consequências

- **Mais fácil:**
  - defender a avaliação, porque as cinco métricas do protocolo de referência estão calculadas;
  - mostrar resultados negativos com o mesmo destaque;
  - responder «e os erros grandes?» com o RMSE.
- **Mais difícil:**
  - explicar a escala logarítmica e converter as previsões em quantidades para o planeamento (achado C2b-04);
  - explicar que o RMSE não se compara entre atributos nem entre modelos com amostras diferentes.
- **Dívida aceite:**
  - o período independente é curto (dez/2019–fev/2020);
  - o sMAPE e o RMSE não têm IC;
  - o ETS e os modelos com Google Trends só cobrem parte das linhas, por isso comparam-se pelo ganho emparelhado, não pela vista.

## Validação

- **Vista igual ao Python:**
  - `dw.vw_avaliacao_modelo` dá os mesmos valores (diferença ≤ 10⁻⁹) para o MAE, o MASE, o WAPE, o viés, o sMAPE e o RMSE (`tests/test_fase6_previsao.py`, `verificar_fase6`);
  - no nível produto, a vista é igual a `ml.avaliacao_deteccao`.
- **Nada do que existia mudou:** as 274 linhas de `ml.comparacao_atributo`, `ml.avaliacao_deteccao` e `ml.comparacao_reviews` ficaram iguais nas colunas antigas, incluindo os IC.
- **Testes unitários:** 9, em `tests/unitarios/test_metricas.py`, com valores calculados à mão, a regra 0/0, uma série toda a zeros e um erro grande isolado.
- **Resultados (origens de 2019), momentum vs sazonal ingénuo nas mesmas linhas, como ganho relativo:**

| Tipo | Horizonte | MAE | sMAPE | RMSE |
|---|---|---|---|---|
| categoria | 1 | +12,1% | +10,2% | +9,8% |
| categoria | 4 / 8 | +5,5% / +3,1% | +4,4% / +2,5% | +6,5% / +5,4% |
| cor | 1 | +6,0% | +4,0% | +5,3% |
| cor | 4 / 8 | +0,7% / −0,2% | +0,4% / −0,1% | +0,1% / −1,8% |
| tecido | 1 | +5,2% | +4,1% | **−1,6%** |
| tecido | 4 / 8 | −0,6% / −1,9% | −0,6% / −1,6% | −4,3% / −3,7% |

  O sMAPE confirma o MAE em todos os casos. O RMSE também, exceto no tecido a 1 semana. Aí o momentum melhora o erro típico mas aumenta alguns erros grandes, o que bate com o IC do ganho de MAE a tocar no zero.

- **Nível produto (média dos 4 cortes de 2019; execução final de 2026-12-10, com a H-02 e a escala do Google Trends corrigida):**

| Modelo | WAPE | sMAPE | RMSE (unidades) |
|---|---|---|---|
| P_M2_TALOES | 0,426 | 0,493 | 242,8 |
| P_M3_TALOES_GT | 0,431 | 0,499 | 247,7 |
| P_M1_GT | 0,472 | 0,523 | 274,1 |
| P_M0 | 0,490 | 0,535 | 270,9 |
| P_INGENUO_CAT | 0,602 | 0,693 | 346,6 |

  A ordem é a do WAPE. A exceção é o par M0 e M1, que o RMSE inverte por pouco (270,9 contra 274,1 unidades). Antes das correções da auditoria final: M2 0,412 / 0,487 / 236,8; M3 0,417 / 0,487 / 243,7; M1 0,466 / 0,521 / 272,8; M0 0,482 / 0,527 / 268,6 (ADR-0010 e ADR-0021).

## Como explicar ao professor

Comparámos todos os modelos contra a referência mais difícil de bater em moda sazonal: «a mesma semana do ano anterior». Cada modelo é avaliado nas mesmas semanas e categorias que essa referência, e o ganho tem um intervalo de confiança. Usamos as cinco métricas habituais, cada uma para uma pergunta. O MAE e o sMAPE medem o erro relativo típico; o WAPE e o viés pesam pelo volume; o RMSE mede os erros grandes; o MASE compara com a referência ingénua. O único sinal que ajuda é o ritmo recente das vendas, e só a uma semana; os modelos mais sofisticados não ganharam com três anos de dados.

## Perguntas prováveis do júri

- **P:** Porque não usaram Prophet ou SARIMA? — **R:** Com cerca de três ciclos anuais, SARIMA com período 52 é instável; o Holt-Winters representa a família e já perde para o ingénuo.
- **P:** Porque é que o MAE está em escala logarítmica? — **R:** As intensidades variam muito entre atributos. O WAPE, o viés, o sMAPE e o RMSE são reportados na escala original.
- **P:** O que é o MASE aqui? — **R:** O erro dividido pelo erro médio do sazonal ingénuo nas semanas anteriores à origem; abaixo de 1 é melhor do que a referência.
- **P:** Porque é que o sMAPE e o RMSE às vezes discordam? — **R:** O sMAPE olha para o erro relativo típico e o RMSE para os erros grandes. No tecido a 1 semana, o momentum melhora o primeiro e piora o segundo: acerta mais vezes, mas falha por mais em algumas semanas.
- **P:** O sMAPE não é instável com zeros? — **R:** É, quando o real e a previsão são ambos zero. Por convenção, esse termo vale 0 (previsão exata). As intensidades com menos de 30 pares ativos ficam de fora, e os zeros são raros no nível atributo.

## Gatilhos de revisão

- Mais dados (outro ano).
- O uso das previsões no planeamento de reposições, que pediria métricas em unidades e custos.
- Um pedido para IC também no sMAPE e no RMSE.

## Referências

`src/analise/previsao.py`; `src/analise/avaliacao.py`; `src/analise/deteccao_precoce.py` (`smape`, `rmse`); `database/dw/10_vistas.sql`; `database/dw/14_metricas_smape_rmse.sql`; `tests/unitarios/test_metricas.py`; `docs/decisoes.md` (I59–I65).

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3.ª ed.). OTexts. https://otexts.com/fpp3/

Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting*, *22*(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001
