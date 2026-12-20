# ADR-0009 — Regras anti-fuga de informação como regra de desenho testada

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como C1, D7, I21, I23, I54, I61, I62)

> **Emenda de 2026-12-10 (auditoria final; DOC-10, ML-06):** as referências ao código citavam números de linha que mudaram com a D-09 e com a auditoria final; passam a citar as funções. A H-02 (ADR-0010) estendeu a regra a dentro do treino: a codificação dos atributos e o limiar do alerta saem de dobras que não contêm o próprio produto. A escala do Google Trends também passou a usar só as semanas terminadas (ADR-0021).

> **Emenda de 2026-12-15 (programa de excelência, E14):** o «Contexto» passa a citar a definição de fuga de Kaufman et al. (2012); sem mudança de regras nem de testes.

## Contexto

Indicadores e modelos são avaliados com origem móvel. Qualquer informação posterior à origem (dados futuros, estatísticas do período de teste, normalizações globais, seleção dependente do resultado) torna os resultados otimistas e inválidos. Kaufman et al. (2012) definem fuga de informação como o uso de informação sobre o alvo que não estaria legitimamente disponível para o modelo; em previsão, o caso mais comum é usar dados posteriores ao momento da previsão. Propõem evitá-la marcando cada dado com o que é preciso para decidir se pode ser usado: nas variáveis D+14, essa marca é a `data_max_informacao`, com o `CHECK` < origem. Contam também como fuga as decisões de desenho tomadas a olhar para os dados de avaliação, que é a dívida aceite abaixo (2019 não é independente).

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Regra explícita (C1) aplicada em todas as camadas + testes automáticos: data máxima usada < origem; perturbar dados posteriores não muda as variáveis** — *escolhida* | resultados defensáveis; verificável por qualquer pessoa | mais código e testes; algumas variáveis úteis ficam proibidas (preço, `release_date`) |
| B. Divisão treino/teste simples sem regras de disponibilidade | rápido | fuga silenciosa (ex.: Google Trends da semana ainda a decorrer, corrigido em I54) |
| C. Confiar na revisão manual | sem custo | não escala nem prova nada |
| Não fazer | — | resultados inválidos |

## Decisão e trade-off

Opção A: validade dos resultados acima de desempenho aparente (o M0 piora de WAPE 0,449 para 0,482 sem o preço, I53, e isso foi aceite).

## Consequências

- **Mais fácil:** responder «como sabem que não há fuga?» com testes; reconhecer limites (2019 usado para escolhas, I65).
- **Mais difícil:** algumas variáveis ficam de fora; o código tem de respeitar a disponibilidade em cada consulta.
- **Dívida aceite:** a avaliação de 2019 não é independente (escolhas feitas com as mesmas origens), declarado.

## Validação

`CHECK` em `ml.variaveis_produto_d14` (data máxima < origem); testes de perturbação das Fases 5 e 6 (passaram na auditoria); auditoria da Fase 8 (§2.6).

## Como explicar ao professor

Sempre que o sistema faz uma previsão numa data, só pode usar o que se sabia nessa data. Isto aplica-se aos dados, mas também às médias, aos limiares e às escalas usadas para padronizar, que calculamos só com o período de treino. Temos testes que alteram os dados do futuro e verificam que nenhuma variável muda. Também dizemos o que não conseguimos evitar: os modelos foram escolhidos com dados de 2019, por isso 2019 não é uma validação independente.

## Perguntas prováveis do júri

- **P:** Como provam que não há fuga? — **R:** Pelos testes de perturbação e pela restrição na base: as variáveis não mudam quando mudamos os dados posteriores à origem.
- **P:** Porque tiraram o preço? — **R:** Porque o preço só existe para o subconjunto selecionado do relatório; usá-lo seria usar informação dependente do resultado.
- **P:** A avaliação de 2019 é independente? — **R:** Não, e dizemo-lo; só o período de dezembro de 2019 a fevereiro de 2020 não foi usado nas escolhas, e a amostra é pequena.

## Gatilhos de revisão

Novas variáveis ou fontes; novo período de avaliação.

## Referências

`docs/decisoes.md` (C1, D7, I21, I53, I54, I61, I62, I65); `src/analise/variaveis.py` (docstring e `variaveis_d14`); `src/analise/previsao.py` (docstring e `tabela_origens`: padronização só com o período de treino); `src/analise/deteccao_precoce.py` (`treino_e_teste`, `_codificar`, `previsoes_fora_da_dobra` e `previsoes_por_corte`); `tests/test_fase5_analise.py`; `tests/test_fase6_previsao.py`.

Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, *6*(4), Artigo 15. https://doi.org/10.1145/2382577.2382579
