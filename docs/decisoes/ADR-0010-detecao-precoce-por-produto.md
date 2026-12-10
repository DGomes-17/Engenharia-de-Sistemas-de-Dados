# ADR-0010 — Deteção precoce por produto aos 14 dias (HistGradientBoosting) e alerta pelo percentil 90 do treino

**Estado:** Aceite a 2026-11-10 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08, completado com a decisão D-03) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I53, I55, I56, I73); a medição da D-03 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-10 (D-03):** A auditoria deixou duas perguntas em aberto: quanto tempo a deteção poupa e se os alertas acertam. A D-03 mediu as duas (`docs/fase5_analise.md` §7.5); os resultados estão em «Validação» e nas respostas do júri.

> **Emenda de 2026-12-10 (auditoria final; P-05 em `docs/ideias.md`), aceite por Diogo Borges.** A dívida H-02 e o achado ML-10 foram corrigidos no código (`src/analise/deteccao_precoce.py`):
> - **Codificação dos atributos fora da dobra.** O treino é partido em 5 dobras, com semente fixa. Cada produto do treino recebe a média de log1p(alvo) das outras dobras; antes recebia a média de todo o treino, que incluía o seu próprio alvo. O teste continua a receber a média de todo o treino.
> - **Limiar P90 e percentil do alerta tirados de previsões fora da dobra.** Cada produto do treino é previsto por modelos treinados sem a sua dobra, com a codificação refeita nessas dobras: é a previsão que teria como produto novo. Antes, saíam das previsões dentro da amostra, que são otimistas.
> - **RM9.** O P_M2_TALOES do corte operacional fica guardado em `modelos/` (joblib, fora do Git), com o limiar, a codificação e um JSON de metadados com o SHA-256 (`src/analise/artefactos.py`). O artefacto não tem dados de clientes.
> - **Alternativas rejeitadas:**
>   - suavização para a média global: reduz o viés mas não o elimina;
>   - um conjunto de validação separado no tempo: tira ao treino os produtos mais recentes, que são os mais informativos.
> - **Custo:** 5 treinos extra por modelo e por corte. A variante «lançamento + 0 dias» só calcula métricas, por isso não os faz.
> - **Testes:** `tests/unitarios/test_deteccao_fora_da_dobra.py`, com 10 testes:
>   - o próprio alvo não muda a codificação do produto (o código anterior falhava este teste);
>   - mudar os alvos de uma dobra não muda as previsões fora da dobra dessa dobra;
>   - as previsões são determinísticas;
>   - o artefacto guardado reproduz as previsões.
>
> Os números desta página são os da versão anterior. Os novos substituem-nos depois da reexecução, segundo a regra de leitura pré-registada na P-05.

> **Emenda de 2026-12-10 (auditoria final; ML-04, P-06):** a resposta do júri sobre o HistGradientBoosting dizia que «a regressão linear foi a referência implícita pelo M0», mas o M0 também é um HistGradientBoosting e não havia regressão linear no código; foi corrigida. A P-06 (`docs/ideias.md`) acrescenta, numa experiência isolada (`src/analise/experiencia_robustez.py`, tabelas `ml.robustez_deteccao` e `ml.robustez_leitura`), os 4 cortes de 2018 (variante `retroativo_2018`), a referência log-linear R_LOGLINEAR_D14 e IC de 95 % por bootstrap por conglomerado (semana de lançamento), com as regras de leitura pré-registadas. Os números entram depois da execução final.

## Contexto

O entregável 7 pede modelos de aprendizagem máquina para a deteção precoce de tendências de aquisição. No Visuelle cada produto vende cerca de 12 semanas; a análise exploratória mostrou que as vendas dos primeiros 14 dias melhoram muito a previsão do resto do ciclo, e que o Google Trends não ajuda.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Regressão HistGradientBoosting aos 14 dias do lançamento (alvo: unidades dos dias 14–83), alerta «aceleração forte» se a previsão ≥ percentil 90 das previsões do treino** — *escolhida* | sinal real e forte (talões D1–14); conhecido na data do alerta; avaliado com origem móvel | é sucesso de produto, não «tendência emergente» de atributo; antecedência fixa por desenho; limiar calculado dentro da amostra |
| B. Classificador «atributo emergente nas próximas 4–8 semanas» (rótulo por limiar de crescimento) | corresponde à leitura literal de «tendência» | rótulo arbitrário; poucas séries; sem certeza de bater o sazonal ingénuo |
| C. Só deteção de anomalias (z-score, Isolation Forest) | simples | deteta o extraordinário, não antecipa |
| Não fazer | — | não cumpre o entregável 7 |

## Decisão e trade-off

Opção A: um sinal preditivo comprovado (WAPE 0,482 → 0,412 do M0 para o M2) acima da leitura literal de «tendência». O limiar do alerta é conhecido na origem, ao contrário de um top-10% da coorte. Ao nível do atributo, o sistema mantém a deteção de subidas e quedas anómalas pelo *z*-score, que a D-03 também avaliou.

## Consequências

- **Mais fácil:**
  - alertas acionáveis por produto aos 14 dias;
  - avaliação clara: WAPE, Spearman, precisão no top-10%, precisão e cobertura dos alertas, e a antecedência equivalente medida pela D-03.
- **Mais difícil:** a taxa de alertas varia por corte (11–28%).
- **Dívida aceite:**
  - o limiar é calculado sobre as previsões do treino (achado H-02);
  - a antecedência é uma média dos 4 cortes de 2019, que não são independentes, e não tem intervalo de confiança;
  - as subidas das cores quase não persistem (*lift* 1,2), por isso valem pouco como alerta.

## Validação

- **Avaliação dos modelos:** 4 cortes trimestrais de 2019, com treino só com alvos terminados (`ml.avaliacao_deteccao`, dashboard 2, testes da Fase 5).
- **Antecedência equivalente** (D-03, `ml.antecedencia_deteccao` e `ml.curva_espera_deteccao`): são os dias de vendas que uma regra sem modelo (ordenar pelas vendas desde o lançamento) tem de esperar para igualar a precisão no top-10% do modelo. Com os talões D1–14, essa regra tem 0,447.

| Modelo | Precisão no top-10% | Antecedência equivalente | Precisão dos alertas | Cobertura dos alertas |
|---|---|---|---|---|
| P_M2_TALOES | 0,530 | **17 dias** | 37,5% | 65,8% |
| P_M3_TALOES_GT | 0,504 | 11 dias | 36,7% | 66,8% |
| P_M0, P_M1_GT e ingénuo | 0,394; 0,355; 0,182 | 0 | 22,9%; 22,5%; 16,1% | 59,5%; 53,2%; 31,1% |

- **Persistência dos alertas por atributo** (D-03, `ml.persistencia_alertas`):
  - 72% das quedas e 47% das subidas mantêm-se nas 4 semanas seguintes;
  - nas semanas sem alerta, as taxas são de 18% e 12,5%, o que dá um *lift* de 4,0 e 3,7;
  - a exceção são as subidas das cores, com *lift* 1,2.
- **Testes:**
  - `tests/test_fase5_alertas.py` (7 testes, 5 unitários com cenários calculados à mão);
  - a reexecução idempotente da Fase 5, que compara também as tabelas novas;
  - `verificar_fase5` 18/18.

## Como explicar ao professor

Num retalhista de moda rápida, a decisão crítica é reforçar ou não um produto logo no início da sua vida. O nosso modelo olha para as primeiras duas semanas de vendas, para a distribuição pelas lojas e para os atributos, e prevê quanto o produto vai vender nas dez semanas seguintes. Se a previsão está entre as 10% mais altas do histórico, emite um alerta. Os alertas acertam em cerca de 37% dos casos e apanham dois terços dos produtos que acabam no topo, contra 10% ao acaso. Medimos também o tempo que isto poupa: ao dia 14, o modelo ordena os produtos tão bem como quem esperasse mais 17 dias de vendas.

## Perguntas prováveis do júri

- **P:** Isto é deteção de tendências ou previsão de vendas? — **R:** É deteção precoce ao nível do produto: identificar, aos 14 dias, os produtos que vão acelerar. Ao nível do atributo, o sistema deteta subidas e quedas anómalas, e esses alertas mantêm-se 3,7 a 4 vezes mais do que a taxa de base.
- **P:** Com quanta antecedência? — **R:** O alerta sai ao dia 14 e refere-se aos dias 14 a 83. Face à alternativa sem modelo, o M2 poupa 17 dias: ao dia 14 acerta tanto como esperar até ao dia 31 e ordenar os produtos pelas vendas.
- **P:** Então o modelo não serve sem os talões? — **R:** Exato. O M0 e o M1, sem os talões D1–14, ficam abaixo de ordenar por esses talões. O valor vem dos talões, combinados com os atributos e o abastecimento.
- **P:** Porque HistGradientBoosting? — **R:** Lida com variáveis heterogéneas e não lineares sem pré-processamento pesado, corre em CPU em segundos e foi o modelo da análise exploratória. O M0 é a referência sem talões. Com os talões D1–14 há duas referências simples: a regra sem modelo da D-03 em *k* = 0, que ordena os produtos por esses talões (precisão no top-10 % de 0,447), e, desde a auditoria final, a referência log-linear R_LOGLINEAR_D14, log1p(alvo) = *a* + *b* · log1p(talões D1–14), ajustada no treino de cada corte, que também dá WAPE (`src/analise/experiencia_robustez.py`). Antes disso não houve regressão linear.

## Gatilhos de revisão

- Um novo período de avaliação independente (os cortes de 2019 não o são). Os 4 cortes de 2018 da P-06 são o primeiro: os resultados entram depois da execução final.
- Um pedido do docente para a leitura literal de «tendência» por atributo (opção B).

## Referências

`src/analise/deteccao_precoce.py`; `src/analise/variaveis.py`; `src/analise/avaliacao_alertas.py`; `database/dw/13_avaliacao_alertas.sql`; `docs/fase5_analise.md` §7.4–7.5; `docs/decisoes.md` (I53, I55, I56, I73); `docs/auditoria_fase8.md` §2.8.
