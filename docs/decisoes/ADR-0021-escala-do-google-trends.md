# ADR-0021 — Escala do Google Trends sem informação futura nas variáveis do produto

**Estado:** Aceite a 2026-12-10 pelo grupo (plano da auditoria final; pré-registo P-04 em `docs/ideias.md`) · **Decisores:** o grupo · **Completa:** o ADR-0004 e o ADR-0009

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
- **Execução «só GT» (2026-12-10), só com esta correção:**
  - o P_M0, o P_M2_TALOES e o P_INGENUO_CAT ficaram iguais bit a bit à versão anterior (previsões, percentis e classes dos 1 887 produtos);
  - a previsão por atributo também: 126 comparações, diferença máxima 0;
  - mudaram as 1 887 previsões do P_M1_GT e do P_M3_TALOES_GT (a classe de alerta mudou em 168 e 66 produtos).

| Modelo (médias dos 4 cortes de 2019) | WAPE antes → só GT → final | Spearman | top-10 % |
|---|---|---|---|
| P_M1_GT | 0,466 → 0,460 → 0,472 | 0,550 → 0,556 → 0,550 | 0,355 → 0,363 → 0,363 |
| P_M3_TALOES_GT | 0,417 → 0,430 → 0,431 | 0,654 → 0,649 → 0,647 | 0,504 → 0,459 → 0,481 |

  A escala com o futuro favorecia o M3. A coluna «final» junta a H-02 (ADR-0010).
- **Leitura pré-registada (P-04), com o IC da P-06 na execução final:** **sem ganho consistente** do Google Trends no produto. O M1 só bate o M0 na WAPE (−0,018 [IC 95 %: −0,036; −0,002]; Spearman −0,002 [−0,025; +0,017]; top-10 % −0,023 [−0,101; +0,032]), 1 de 3 métricas; o M3 não bate o M2 em nenhuma (WAPE +0,005 [−0,009; +0,019]).

## Como explicar ao professor

O Google Trends dá cada termo numa escala de 0 a 100, em que 100 é o máximo da janela pedida. Como os dados foram descarregados de uma vez até dezembro de 2019, um valor de 2017 já trazia a informação de que o pico do termo seria em 2019: era uma fuga de informação pela escala, que a auditoria final encontrou. Corrigimo-la reescalando, em cada origem, cada termo ao máximo das semanas já terminadas, o que equivale a uma descarga feita nesse dia. A previsão por atributo não muda, porque já padronizava cada termo; os modelos do produto com Google Trends foram reavaliados, e os números novos substituem os antigos. A conclusão não mudou: o Google Trends não melhora a deteção de forma consistente.

## Perguntas prováveis do júri

- **P:** Porque é que os testes anti-fuga não apanharam isto? — **R:** Porque alteravam valores futuros e mantinham os passados. A fuga estava nos valores passados, que já vinham normalizados com o futuro. O teste novo compara com uma descarga simulada na origem.
- **P:** Porque não descarregaram de novo os dados? — **R:** O Google Trends não devolve hoje a mesma série que devolvia em 2019: a amostragem muda e não há pedidos retroativos. O reescalamento é exato em relação a uma descarga com início fixo, exceto no arredondamento.
- **P:** Os resultados da previsão por atributo também tinham fuga? — **R:** Não: o sinal era padronizado por termo com dados anteriores a 2019, e uma escala constante por termo cancela-se. Há um teste que o prova.
- **P:** E o índice que aparece no dashboard? — **R:** É a cópia fiel da fonte, para análise descritiva; os modelos do produto usam a escala reescalada.
- **P:** Quanto mudaram os resultados? — **R:** Só no M1 e no M3. O M3 piorou (WAPE 0,417 → 0,430, top-10 % 0,504 → 0,459), porque a escala com o futuro o favorecia. O M0, o M2, o ingénuo e a previsão por atributo ficaram iguais bit a bit. A conclusão mantém-se: com o IC, o Google Trends não dá ganho consistente.
- **P:** O GTM-Transformer, dos autores do Visuelle, tem ganho com o Google Trends. A vossa escala é a mesma? — **R:** Partilha a propriedade essencial: a escala só usa semanas anteriores à previsão. A construção é outra: o GTM consulta, por produto, as 52 semanas até ao lançamento, normaliza nessa janela e faz a média de 10 descargas (Skenderi et al., 2024); aqui reescala-se uma só descarga ao máximo de todas as semanas terminadas desde 2015-10-05. Não dizemos que reproduz o GTM. O ganho do GTM (1,5 pontos de WAPE a 6 semanas, numa só partição e sem IC) é num cenário sem vendas, o do nosso M1 contra o M0, onde também só a WAPE melhora (cap. 7, secção do Google Trends).

## Gatilhos de revisão

Uma nova descarga do Google Trends (janela ou termos diferentes); usar o índice descritivo num modelo; uma fonte externa com outra normalização.

## Referências

Achado ML-02 e desenho do reescalamento em `docs/auditoria/2026-12-10-auditoria-final.md`; P-04 em `docs/ideias.md`; `src/analise/variaveis.py` (`fator_escala_gt`, `_gt_por_semana`); `src/analise/previsao.py:91-94`; ADR-0004; ADR-0009.

Skenderi, G., Joppi, C., Denitto, M., & Cristani, M. (2024). Well googled is half done: Multimodal forecasting of new fashion product sales with image-based Google Trends. *Journal of Forecasting*, *43*(6), 1982–1997. https://doi.org/10.1002/for.3104
