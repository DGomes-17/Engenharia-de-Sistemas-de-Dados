# ADR-R-0010 — Deteção precoce por produto aos 14 dias (HistGradientBoosting) e alerta pelo percentil 90 do treino

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08; **a completar com a decisão D-03** da secção 9) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA (a confirmar; registada em `docs/decisoes.md` como I53, I55, I56, I73)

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

Opção A: um sinal preditivo comprovado (WAPE 0,482 → 0,412 do M0 para o M2) acima da leitura literal de «tendência». O limiar do alerta é conhecido na origem, ao contrário de um top-10% da coorte.

## Consequências

- **Mais fácil:** alertas acionáveis por produto aos 14 dias; avaliação clara (WAPE, Spearman, precisão top-10%, precisão 37,5% e cobertura 65,8% dos alertas).
- **Mais difícil:** responder «quanto tempo antes?»; a taxa de alertas varia por corte (11–28%).
- **Dívida aceite:** sem métrica de antecedência; z-score por atributo sem avaliação (achado H-01); limiar sobre previsões do treino (achado H-02).

## Validação

4 cortes trimestrais de 2019 com treino só com alvos terminados; `ml.avaliacao_deteccao`; dashboard 2; testes da Fase 5.

## Como explicar ao professor

Num retalhista de moda rápida, a decisão crítica é reforçar ou não um produto logo no início da sua vida. O nosso modelo olha para as primeiras duas semanas de vendas, para a distribuição pelas lojas e para os atributos, e prevê quanto o produto vai vender nas dez semanas seguintes. Se a previsão está entre as 10% mais altas do histórico, emite um alerta. Os alertas acertam em cerca de 37% dos casos e apanham dois terços dos produtos que acabam no topo, contra 10% ao acaso.

## Perguntas prováveis do júri

- **P:** Isto é deteção de tendências ou previsão de vendas? — **R:** É deteção precoce ao nível do produto: identificar, aos 14 dias, os produtos que vão acelerar. Ao nível do atributo, o sistema deteta subidas e quedas anómalas.
- **P:** Com quanta antecedência? — **R:** O alerta sai ao dia 14 e refere-se aos dias 14 a 83; [completar com a métrica de antecedência, se for medida].
- **P:** Porque HistGradientBoosting? — **R:** Lida com variáveis heterogéneas e não lineares sem pré-processamento pesado, corre em CPU em segundos e foi o modelo da análise exploratória; a regressão linear foi a referência implícita pelo M0.

## Gatilhos de revisão

Decisão D-03 (métrica de antecedência ou classificador por atributo); novo período de avaliação independente.

## Referências

`src/analise/deteccao_precoce.py`; `src/analise/variaveis.py`; `docs/decisoes.md` (I53, I55, I56, I73); `docs/auditoria_fase8.md` §2.8.
