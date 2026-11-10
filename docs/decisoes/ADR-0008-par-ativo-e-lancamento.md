# ADR-0008 — Par ativo e data de lançamento: 1.ª reposição + 7 dias, janela de 12 semanas

**Estado:** Aceite a 2026-11-10 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como C2, I22, I51, I52)

## Contexto

As métricas de tendência têm de ser normalizadas pelo sortido: uma subida de vendas pode ser só a empresa ter lançado mais produtos em mais lojas. Para isso é preciso saber, em cada semana, quantos pares produto × loja estavam «ativos». O `release_date` só existe para os pares do relatório (subconjunto selecionado) e não pode ser usado (ADR-0007).

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Par ativo 12 semanas a partir da 1.ª reposição + 7 dias; lançamento do produto = 1.ª reposição + 7 dias (sem reposições, 1.ª compra)** — *escolhida* | conhecido na data da decisão; mesma regra para par e produto; definida antes dos resultados | é uma aproximação (no produto, +0 dias coincide mais vezes com o `release_date`) |
| B. Usar o `release_date` | coincide com o dataset | só existe para o subconjunto selecionado: fuga |
| C. Par ativo enquanto houver stock | mais fiel à operação | o stock em loja não existe no dataset |
| Não fazer (vendas totais por atributo) | simples | confunde decisões de compra com procura |

## Decisão e trade-off

Opção A: disponibilidade da informação na data de decisão e consistência acima de exatidão face ao `release_date`.

## Consequências

- **Mais fácil:** intensidade (unidades por par ativo) comparável no tempo; regra única de «início de vida».
- **Mais difícil:** explicar que ≈ 30% das unidades ficam fora das janelas ativas (só no denominador).
- **Dívida aceite:** o numerador do momentum usa talões de todos os pares do atributo (I72), uma limitação documentada.

## Validação

Análise de sensibilidade (desfasamento 0/7/14 dias × 8/12/16 semanas; correlação com a base ≥ 0,84) na tabela `ml.sensibilidade_par_ativo`; testes anti-fuga do painel.

## Como explicar ao professor

Para não confundir «a empresa lançou mais vestidos» com «os clientes querem mais vestidos», dividimos as vendas pelo número de pares produto-loja que estavam à venda nessa semana. Um par começa a contar uma semana depois da primeira reposição, porque só aí sabemos que o produto chegou à loja, e conta durante 12 semanas, o ciclo de vida do dataset. Testámos outras definições e as séries mudam pouco.

## Perguntas prováveis do júri

- **P:** Porque 7 dias e 12 semanas? — **R:** 7 dias porque a reposição semanal só é conhecida quando a semana termina; 12 semanas porque é o ciclo do dataset; a sensibilidade mostra robustez.
- **P:** E as vendas fora da janela? — **R:** Ficam guardadas no DW; só não entram no denominador da intensidade.
- **P:** Isto é sell-through? — **R:** Não; é intensidade por par ativo. O sell-through (vendas sobre stock reposto) existe como variável da deteção por produto.

## Gatilhos de revisão

Dados de stock em loja; nova definição do ciclo de vida.

## Referências

`src/analise/painel.py:3-15,29-53,116-169`; `src/analise/variaveis.py:37-44`; `docs/decisoes.md` (C2, I22, I51, I52, I72).
