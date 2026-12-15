# ADR-0011 — Previsão por atributo e protocolo de avaliação (origem móvel, comparação emparelhada, bootstrap; MAE, MASE, WAPE, sMAPE e RMSE)

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08, completado com a decisão D-09) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I59–I65); a D-09 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-10 (D-09):** A avaliação passou a incluir o sMAPE e o RMSE, nos dois níveis (`database/dw/14_metricas_smape_rmse.sql`). As métricas que já existiam não mudaram. Os resultados estão em «Validação».

> **Emenda de 2026-12-10 (auditoria final; LING-14):** as duas obras citadas passam a ter a entrada completa em APA 7 nas «Referências»; Hyndman e Athanasopoulos (2021) não tinha entrada em lado nenhum.

> **Emenda de 2026-12-15 (programa de excelência, E02):** o relatório junta as decisões de modelação numa tabela (cap. 7, §7.5, «Decisões de modelação»). Pormenores que este ADR não dizia, confirmados no código:
> - **Opção B não testada.** SARIMA, Prophet e LightGBM global nunca correram nos dados. As razões da tabela de opções (e o «instável» da resposta do júri) são razões dadas antes de qualquer resultado; se algum mudaria a conclusão, não se sabe.
> - **ETS só sem tendência.** `ExponentialSmoothing(seasonal="add", seasonal_periods=52)`, sem componente de tendência; a versão com tendência não foi testada.
> - **Forma das regressões.** Partem do sazonal ingénuo e só estimam a correção, ŷ = B0 + a + b · sinal, por mínimos quadrados sobre y − B0, com 2 ou 3 coeficientes nos modelos com sinal (1 no sazonal ingénuo com constante), comuns aos termos do tipo em cada horizonte, reestimados todos os meses (`_regressoes`).
> - **Diebold–Mariano não calculado.** O *bootstrap* emparelhado responde a uma pergunta semelhante à do teste de Diebold e Mariano (1995), mas não à mesma: dá um IC do ganho relativo, reamostrando blocos de 4 semanas de origens com todos os termos juntos; o teste verifica se a diferença média das perdas de duas previsões é zero, com uma variância assintótica.
> - **Comparações múltiplas.** Só as leituras pré-registadas (P-04 a P-07, H1 e H2) são confirmatórias. Os 27 IC da Tabela 7.10 do relatório são descritivos: sob a hipótese nula global, cerca de 1,4 excluiriam o 0 por acaso; 12 excluem-no, mas não são independentes (`docs/auditoria/2026-12-14-excelencia/e02_multiplicidade.sql`).
> - **Previsões pontuais.** Cada previsão é um só valor, sem intervalo de previsão; os IC são das métricas, não das previsões.

> **Emenda de 2026-12-15 (programa de excelência, E14):** fontes para três escolhas do protocolo, sem mudança de método nem de números.
> - **Origem móvel com reajuste** (o ETS em cada origem, as regressões no início de cada mês)**:** mais fiável do que uma só origem fixa (Tashman, 2000).
> - **WAPE:** é a razão entre o erro absoluto médio e o valor real médio, que serve com valores reais nulos ou perto de zero, ao contrário do MAPE (Kolassa & Schütz, 2007).
> - **Bootstrap em blocos:** blocos fixos de 28 dias de origens, sem sobreposição, sorteados com reposição (`avaliacao.metricas`, `BLOCO_DIAS = 28`); é o bootstrap em blocos para dados dependentes (Davison & Hinkley, 1997, cap. 8), não o de blocos móveis sobrepostos.

> **Emenda de 2026-12-15 (programa de excelência; E24, código da P-09):** o início do teste passa a parâmetro de `previsao.prever` (`inicio_teste`, por omissão 2019-01-07; o rótulo vem de `periodos`). Decide a seleção dos termos, a padronização, as origens avaliadas e o rótulo do período. Nada mais muda: as origens começam em 2017-12-04, o reajuste é mensal e o treino usa só alvos terminados no corte. Com os valores por omissão, as previsões e as métricas oficiais ficam iguais bit a bit (`tests/test_fase6_inicio_teste.py`: as 47 446 previsões por atributo de `dw.fact_previsao` e as 126 linhas de `ml.comparacao_atributo`; o A_ETS só na máquina que gerou o DW), e o `verificar_fase6` dá 13/13. `prever` recusa um início do teste que não seja uma origem semanal posterior a 2017-12-04 e períodos fora de ordem. A avaliação retroativa das origens de 2018-07-02 a 2018-12-31, sem ETS, é a P-09 (`src/analise/experiencia_atributo_2018.py`), cujo resultado está na emenda seguinte.

> **Emenda de 2026-12-15 (programa de excelência; P-09, resultado): a H3 foi refutada.** Pela regra registada antes de correr (`docs/ideias.md`, P-09; `docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md`), o texto a publicar é este: «Repetimos o protocolo da Fase 6 com o início do teste em 2018-07-02, sem ETS, e avaliámos as 27 origens de 2018-07-02 a 2018-12-31: um período nunca usado como teste nem na escolha dos sinais. O período não é virgem: foi treino e padronização das previsões de 2019, as suas intensidades são o sazonal ingénuo dos alvos de 2019, entrou nas regressões explicativas do Google Trends e na persistência dos alertas por atributo, e os cortes de 2018 já tinham sido usados ao nível do produto. Antes de correr, já se sabia que, com o mesmo critério, o momentum a 1 semana bate o sazonal ingénuo com o IC de 95 % acima de 0 em 2 dos 3 tipos nas origens de 2019 (categoria +0,121 [0,065; 0,171]; cor +0,060 [0,026; 0,089]; tecido +0,052 [−0,002; 0,099]), e que o ganho é negativo nos três tipos nas 8 origens de 2019-12-23 a 2020-02. No 2.º semestre de 2018, o ganho de MAE do momentum face ao sazonal ingénuo, nas mesmas linhas, é de +0,034 [−0,039; 0,083] na categoria, −0,059 [−0,186; 0,030] na cor e −0,014 [−0,089; 0,048] no tecido (IC por *bootstrap* em blocos de 28 dias; com 7 blocos, o IC é aproximado). Só a categoria tem ganho positivo, e sem significância: a hipótese é **refutada**. O ganho do momentum a 1 semana medido em 2019 não se repete neste período anterior, e fica demonstrado só nas origens que orientaram o desenho. No período, o viés do sazonal ingénuo a 1 semana é de +0,072 na categoria, −0,064 na cor e +0,026 no tecido. Este resultado não é uma validação independente. Os horizontes de 4 e 8 semanas, os outros modelos e as outras métricas ficam no Anexo G (`G_previsao_atributo_2018s2.csv`), como descritivos. Os resultados da Fase 6 e das P-04 a P-07 não mudam.»
> - **O que muda na leitura deste ADR:** os resultados de 2019 em «Validação» e a frase «o único sinal que ajuda é o ritmo recente das vendas, e só a uma semana» (em «Como explicar ao professor») leem-se assim: o momentum dos talões teve ganho a 1 semana nas origens de 2019, que orientaram o desenho; o ganho não se repete no 2.º semestre de 2018 nem nas origens de dez/2019 a fev/2020. Os números de 2019 não mudam e não se apagam; o que muda é o alcance: é um resultado dessas origens, não uma propriedade demonstrada do momentum.
> - **Desvio declarado, sem efeito:** o script corta a leitura em 2019-02-25 antes de chamar `prever`; o desenho literal, sem corte, deu as mesmas 22 218 previsões de 2018, bit a bit, e o mesmo CSV.
> - **Limitação herdada da Fase 6:** a amostra da padronização depende de o alvo existir, e não do seu valor, nas semanas desde 2018-07-02 (a 1 semana, tira 2 linhas na categoria e 4 no tecido); o teste anti-fuga muda valores, não a falta deles, por isso não a apanha. O efeito nas métricas não foi medido.
> - **Descritivos do mesmo protocolo (P-14 e P-16, `resultados_descritivas.md`):** nas origens de 2019, «em *x* de *n* origens, o `A_MOMENTUM` erra menos do que o sazonal ingénuo» dá, a 1 semana, 42 de 50 na categoria, 39 de 50 na cor e 35 de 50 no tecido, e, de 2019-12-23 a 2020-02, 5 de 8, 4 de 8 e 2 de 8 (as médias por período já estavam publicadas; só a série por origem é nova). Na população A, a autocorrelação a 52 semanas mediana dá «sazonalidade anual moderada» nos três tipos (categoria 0,333, cor 0,268, tecido 0,375); está ligada por construção ao erro do sazonal ingénuo e não é uma prova à parte de que ele é a referência certa.
> - **Gatilho exercido em parte:** «mais dados (outro ano)» foi exercido com um período anterior, já usado no treino; um ano posterior continua a não existir no dataset.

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

Davison, A. C., & Hinkley, D. V. (1997). *Bootstrap methods and their application*. Cambridge University Press. https://doi.org/10.1017/CBO9780511802843

Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, *13*(3), 253–263. https://doi.org/10.1080/07350015.1995.10524599

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3.ª ed.). OTexts. https://otexts.com/fpp3/

Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting*, *22*(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001

Kolassa, S., & Schütz, W. (2007). Advantages of the MAD/Mean ratio over the MAPE. *Foresight: The International Journal of Applied Forecasting*, (6), 40–43. https://ideas.repec.org/a/for/ijafaa/y2007i6p40-43.html

Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting*, *16*(4), 437–450. https://doi.org/10.1016/S0169-2070(00)00065-0
