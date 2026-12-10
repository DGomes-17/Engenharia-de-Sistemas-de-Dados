# ADR-0021 — Escala do Google Trends sem informação futura nas variáveis do produto

**Estado:** Aceite a 2026-12-10 por Diogo Borges (plano da auditoria final; pré-registo P-04 em `docs/ideias.md`) · **Decisores:** Diogo Borges · **Completa:** o ADR-0004 e o ADR-0009

## Contexto

O Google Trends devolve cada termo normalizado a 100 no máximo da janela pedida. O CSV do Visuelle 2.0 (`vis2_gtrends_data.csv`) foi descarregado uma só vez, com a janela toda: 220 semanas, de 2015-10-05 a 2019-12-16, e 96 termos. Por isso, o valor de uma semana de 2017 depende do máximo do termo, que pode estar em 2019.

A auditoria final (achado ML-02) mediu o efeito no CSV:
- 80 termos chegam a 100; em 24 deles o 100 cai depois de 2019-01-07. Contando os 13 termos que nunca chegam a 100, são 28 os termos com o máximo em 2019.
- Nesses termos, o máximo até 2018 vale entre 41 % e 99 % do máximo global (paillettes: 41 %).
- Em 62,5 % das células termo × semana de 2016-11-21 a 2018-12-31, a escala de uma descarga feita nessa semana seria diferente da do CSV.

É uma normalização global, que o ADR-0009 lista como fuga a evitar. Os testes de perturbação não a apanharam, porque alteram valores futuros sem renormalizar os passados.

Onde pesa:
- **Variáveis do produto** (`gt_*_nivel` e `gt_*_homologo`, nos modelos P_M1_GT e P_M3_TALOES_GT): o HistGradientBoosting usa os valores absolutos dos 96 termos juntos, por isso a escala de cada termo conta.
- **Previsão por atributo** (A_GT e A_MOMENTUM_GT, Fase 6): não pesa. O sinal é padronizado por termo com o desvio-padrão das origens anteriores a 2019 (`src/analise/previsao.py:91-94`), e uma escala constante por termo não muda nenhuma previsão. Os números da Fase 6 são os mesmos que uma descarga feita em cada origem daria.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Reescalar as variáveis do produto, por origem, ao máximo das semanas já terminadas: f = 100 / máximo do termo até `semana_gt`** — *escolhida* | igual a uma descarga feita na origem (só as semanas terminadas, normalizadas ao seu máximo); o DW fica cópia fiel da fonte; pouco código; testável com um oráculo | não emula o arredondamento do Google nem a amostragem; o índice do DW e do dashboard 5 continua na escala da versão entregue |
| B. Descarregar de novo o Google Trends para cada origem | escala real de cada data | impossível de forma retroativa e reprodutível: a amostragem do Google muda entre pedidos, há limites de pedidos e a janela de 2015–2019 já não volta a ser a mesma |
| C. Padronizar cada termo com estatísticas do treino de cada corte (como na Fase 6) | sem fuga para o teste | a escala passa a depender do corte e não da origem do produto; para os produtos do próprio treino continua a usar semanas posteriores |
| D. Retirar o Google Trends dos modelos do produto | simples | apaga a pergunta «o Google Trends ajuda?», que é um dos resultados do trabalho |
| Não fazer (só declarar a limitação) | sem reexecução | o relatório afirma que não há fuga, e esta existe |

## Decisão e trade-off

Opção A, aplicada em `variaveis._gt_por_semana` com `fator_escala_gt` (`src/analise/variaveis.py`). As variáveis são lineares no índice (médias móveis e diferenças), por isso multiplicar a variável da semana s pelo fator de s dá exatamente o mesmo que recalculá-la sobre a série normalizada só até s.

- **Casos-limite:** sem nenhum valor até s, as variáveis ficam nulas, como antes; se o máximo até s for 0, o fator é 1 e as variáveis são 0.
- **O que não muda:**
  - o DW (`dw.fact_interesse_pesquisa`) e o `interesse_homologo_gt` de `dw.fact_tendencia_atributo` mantêm a escala da fonte, que a reconciliação valor a valor da Fase 4 verifica;
  - a previsão por atributo (Fase 6), pela invariância acima.

**Trade-off:** a correção é exata em relação ao oráculo, barata e verificável. Em troca, aceitamos que o arredondamento a inteiros e a amostragem do Google não são emulados (o erro de arredondamento é de no máximo 0,5 × f pontos, com f ≤ 4,76).

## Consequências

- **Mais fácil:** afirmar que as variáveis do produto só usam o que se sabia na origem, incluindo a escala; responder à pergunta do júri sobre a normalização do Google Trends.
- **Mudam os resultados do P_M1_GT e do P_M3_TALOES_GT.** O P_M0, o P_M2_TALOES e o P_INGENUO_CAT têm de ficar iguais: é a verificação da execução «só GT» (P-04). A leitura dos resultados segue a regra pré-registada na P-04.
- **Mais difícil:** quem ler o índice no dashboard 5 vê a escala da versão entregue, diferente da usada pelos modelos do produto; o comentário da coluna explica a diferença.
- **Dívida aceite:** o arredondamento e a amostragem do Google não são emulados; a escala do índice descritivo fica a da janela toda.

## Validação

- `tests/unitarios/test_escala_gt.py` (7 testes, na CI):
  - casos-limite do fator;
  - igualdade com o oráculo da descarga na origem;
  - nenhuma variável muda quando se alteram as semanas posteriores à origem, incluindo o máximo;
  - invariância a uma escala constante por termo;
  - termo só com zeros;
  - invariância da previsão por atributo a uma escala do sinal por termo.

  Antes da correção, os 3 testes do oráculo, das semanas posteriores e da escala constante falhavam (3 failed, 4 passed); depois, passam todos.
- `tests/test_fase5_analise.py::test_escala_do_gt_igual_a_de_uma_descarga_na_origem` (integração, dados reais): para os produtos com origem até 2019-01-07, as variáveis com o GT do DW são iguais às de uma descarga feita a 2019-01-07.
- Execução «só GT» (Bloco 2): o P_M0, o P_M2_TALOES e o P_INGENUO_CAT ficam iguais aos da versão anterior.

## Como explicar ao professor

O Google Trends dá cada termo numa escala de 0 a 100, em que 100 é o máximo da janela pedida. Como os dados foram descarregados de uma vez até dezembro de 2019, um valor de 2017 já trazia a informação de que o pico do termo seria em 2019: era uma fuga de informação pela escala, que a auditoria final encontrou. Corrigimo-la reescalando, em cada origem, cada termo ao máximo das semanas já terminadas, o que equivale a uma descarga feita nesse dia. A previsão por atributo não muda, porque já padronizava cada termo; os modelos do produto com Google Trends foram reavaliados, e os números novos substituem os antigos.

## Perguntas prováveis do júri

- **P:** Porque é que os testes anti-fuga não apanharam isto? — **R:** Porque alteravam valores futuros e mantinham os passados. A fuga estava nos valores passados, que já vinham normalizados com o futuro. O teste novo compara com uma descarga simulada na origem.
- **P:** Porque não descarregaram de novo os dados? — **R:** O Google Trends não devolve hoje a mesma série que devolvia em 2019: a amostragem muda e não há pedidos retroativos. O reescalamento é exato em relação a uma descarga com início fixo, exceto no arredondamento.
- **P:** Os resultados da previsão por atributo também tinham fuga? — **R:** Não: o sinal era padronizado por termo com dados anteriores a 2019, e uma escala constante por termo cancela-se. Há um teste que o prova.
- **P:** E o índice que aparece no dashboard? — **R:** É a cópia fiel da fonte, para análise descritiva; os modelos do produto usam a escala reescalada.

## Gatilhos de revisão

Uma nova descarga do Google Trends (janela ou termos diferentes); usar o índice descritivo num modelo; uma fonte externa com outra normalização.

## Referências

Achado ML-02 e desenho do reescalamento em `docs/auditoria/2026-12-10-auditoria-final.md`; P-04 em `docs/ideias.md`; `src/analise/variaveis.py` (`fator_escala_gt`, `_gt_por_semana`); `src/analise/previsao.py:91-94`; ADR-0004; ADR-0009.
