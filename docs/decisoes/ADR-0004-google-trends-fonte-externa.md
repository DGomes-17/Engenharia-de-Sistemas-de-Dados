# ADR-0004 — Google Trends como fonte externa estruturada, descritiva e sem valor preditivo demonstrado

**Estado:** Aceite a 2026-11-10 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D2, I40–I48, I54, I61)

## Contexto

A fonte adicional de natureza distinta exigida pelo enunciado tinha de existir com o mínimo de risco. O Visuelle 2.0 inclui `vis2_gtrends_data.csv` (220 semanas × 96 termos, de 2015-10-05 a 2019-12-16), já associado a categoria, cor e tecido. A API oficial do Google Trends tem acesso condicionado.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Ler o CSV do dataset diretamente pelo ETL, com verificação SHA-256, cópia datada na aterragem e tratamento de −1 como em falta** — *escolhida* | reprodutível; sem dependência de API; já ligado aos atributos | termina em 2019-12-16; índice relativo por termo |
| B. Recolher séries novas (pytrends/exportação manual) | período e geografia controlados | pytrends arquivado e instável; exportação manual não reprodutível |
| C. Wikipedia Pageviews como sinal alternativo | API aberta | outra fonte a integrar; ligação por termo a construir |
| Não fazer (sem fonte externa) | — | não cumpre o mínimo do enunciado |

## Decisão e trade-off

Opção A: reprodutibilidade e baixo risco acima de cobertura temporal. O índice é tratado como **descritivo**: nos testes exploratórios e na avaliação da Fase 6 não melhorou as previsões, e o relatório di-lo.

## Consequências

- **Mais fácil:** carga recusada se o ficheiro mudar; reconciliação valor a valor; dashboard 5 descritivo.
- **Mais difícil:** sem dados depois de 2019-12-16 (os modelos com GT não preveem nesse período); termos ambíguos e séries esparsas a sinalizar (Q09, Q10).
- **Dívida aceite:** a geografia das pesquisas não é documentada pelo dataset.

## Validação

Testes da Fase 4 (23 passaram na auditoria); comparação emparelhada dos modelos com GT na Fase 6 (sem ganho).

## Como explicar ao professor

Usámos as séries do Google Trends que vêm com o próprio dataset, porque já estão ligadas aos atributos dos produtos e não dependem de uma API instável. O ETL verifica que o ficheiro não mudou, guarda uma cópia datada e trata o −1 como valor em falta. Testámos se o interesse de pesquisa ajuda a prever a procura e a resposta foi não; apresentamos isso como resultado, não como falha. A fonte cumpre o requisito de fonte de natureza distinta.

## Perguntas prováveis do júri

- **P:** Se o Google Trends não ajuda, porque está no sistema? — **R:** Porque o enunciado pede uma fonte de natureza distinta e porque testar a hipótese «o interesse online antecipa a procura» é parte do trabalho; o resultado negativo é informativo.
- **P:** Os índices são comparáveis entre termos? — **R:** Não, cada série está normalizada ao seu próprio máximo; usamos variações homólogas por termo.
- **P:** O que acontece depois de dezembro de 2019? — **R:** Não há índice; os modelos que dependem dele não fazem previsão nessas origens.

## Gatilhos de revisão

Acesso à API oficial; necessidade de séries depois de 2019; nova fonte de interesse online.

## Referências

`docs/decisoes.md` (D2, I40–I48, I54, I61); `src/etl/extratores/extract_gtrends.py`; `src/etl/transforms/transform_gtrends.py`; `database/dw/07_google_trends.sql`; Google (s.d.).
