# ADR-0023 — Indicadores de tendência: crescimento homólogo em log e alerta por *z*-score robusto (|z| ≥ 3)

**Estado:** Aceite (retroativo) a 2026-12-15 pelo grupo · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I50, a 31/10/2026; ver também I58 e I72) · **Completa:** o ADR-0008 (denominador: par ativo) e o ADR-0009 (regras anti-fuga)

> **Registo retroativo.** A decisão foi tomada a 31/10/2026 e o registo histórico só tem a justificação «definições da análise exploratória e da proposta §7.B» (I50). Na altura não se compararam alternativas: a proposta técnica (§7.B) admitia o *z*-score robusto do resíduo face ao sazonal ingénuo **ou** o resíduo de uma decomposição STL, sem escolher por escrito entre os dois. As outras opções abaixo foram **reconstruídas a 2026-12-15**, no programa de excelência, e nenhuma foi implementada nem testada. O que este ADR acrescenta é a explicação da escolha, não uma comparação feita na altura.

> **Emenda de 2026-12-15 (programa de excelência; P-11, resultado descritivo):** a curva de limiares pré-registada (`docs/ideias.md`, P-11; `docs/auditoria/2026-12-14-excelencia/resultados_limiares.md`; CSV `G_curva_limiares_atributo.csv`) correu a 2026-12-15 e reproduz, com L = 3, as 8 linhas de `ml.persistencia_alertas`. Pelas frases fixadas antes de correr: «A frase «os alertas persistem mais do que a taxa de base» mantém-se em toda a grelha (L de 2,00 a 3,50, nos dois sentidos, todos os tipos; *lift* mínimo 3,50). Os 14 *lifts* não são independentes: os limiares vizinhos partilham semanas, e não há IC.» e «Um alerta com |*z*| ≥ 3 persiste mais do que um quase-alerta (subida: 46,7 % contra 41,2 %; queda: 72,0 % contra 58,6 %). Os *lifts* (3,72 contra 3,36 na subida; 4,00 contra 3,58 na queda) não decidem, porque as taxas de base são diferentes (|*z*| < 3 e |*z*| < 2). Em parte, a diferença vem da construção: a persistência mede-se face à mesma linha de base do *z*, e as séries têm inércia. Por isso, a frase não mostra que o limiar 3 seja melhor do que outro.» Por tipo, só descritivo: na subida das cores, o *lift* fica abaixo de 2 a partir de L = 2,50 (0,66 a 1,25, com 11 a 19 semanas avaliáveis). O limiar 3 não muda, e as alternativas da tabela de opções continuam não testadas como decisão.

## Contexto

O enunciado pede métricas de tendência com três componentes: crescimento, aceleração da procura e deteção de situações extraordinárias. O sistema calcula-as por atributo (categoria, cor, tecido) × semana em `dw.fact_tendencia_atributo` (`src/analise/indicadores.py`).

Restrições que pesam na escolha:
- **Sazonalidade forte.** Em moda, a procura de um atributo sobe e desce com a estação; uma subida em março pode ser só a estação.
- **Sortido variável.** As vendas dependem de quantos produtos estão em loja; o ADR-0008 resolve-o com a intensidade por par ativo, que este ADR usa.
- **Pouco histórico.** A intensidade existe de 2016-12-05 a 2020-02-17, pouco mais de três anos de semanas por atributo.
- **Anti-fuga (ADR-0009).** A linha da semana *s* só pode usar o que se sabia no fim dessa semana, e não pode mudar quando chegam semanas novas.
- **Explicabilidade.** O gestor tem de perceber porque uma semana ficou em alerta.

O ADR-0008 só trata do denominador, e o ADR-0010 (opção C) só refere a deteção de anomalias como alternativa à deteção por produto. Faltava o registo da decisão sobre os indicadores e os seus parâmetros.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Crescimento homólogo em log, log((*i*ₛ + 0,05) / (*i*ₛ₋₅₂ + 0,05)), e *z*-score robusto desse crescimento: (*g*ₛ − mediana) / (1,4826 × MAD) das 52 semanas anteriores (mínimo 26), com alerta se \|z\| ≥ 3** — *escolhida* | retira a sazonalidade anual sem modelo: é o resíduo do sazonal ingénuo, a mesma referência da previsão por atributo; só usa semanas anteriores, por isso cada linha não muda quando chegam semanas novas; a mediana e o MAD não são arrastados pelos picos que se quer detetar; um só parâmetro de decisão (o limiar); fácil de explicar e de recalcular | herda o ruído da semana do ano anterior (um pico há 52 semanas aparece agora como queda); as semanas com datas móveis (Páscoa, saldos) ficam desalinhadas; precisa de um ano e meio de histórico antes do primeiro alerta; o limiar 3 é uma convenção, sem curva medida |
| B. Crescimento semana a semana (*y*ₛ − *y*ₛ₋₁) | reage logo; precisa só de duas semanas | mistura a sazonalidade com a tendência: a entrada de cada estação pareceria uma tendência; é mais ruidoso |
| C. Resíduo de uma decomposição sazonal STL, com *z*-score sobre o resíduo | separa tendência, sazonalidade e resíduo, e a sazonalidade pode mudar devagar; estava na proposta técnica como alternativa | o ajuste à série inteira usa semanas futuras; para não as usar, teria de ser reajustada todas as semanas só com o passado, e o resíduo de uma semana mudaria a cada reajuste; mais parâmetros (janelas sazonal e de tendência); mais difícil de explicar e de testar |
| D. *z*-score clássico (média e desvio-padrão das 52 semanas anteriores) | o mais conhecido; leitura direta sob normalidade | a média e o desvio-padrão são arrastados pelos picos que estão na janela: um pico alarga o desvio-padrão durante um ano e pode esconder os seguintes (é o argumento de Leys et al., 2013) |
| E. Cartas de controlo CUSUM ou EWMA sobre o crescimento | acumulam desvios pequenos e persistentes, que um limiar semana a semana não apanha | mais parâmetros (valor de referência e limite de decisão, ou fator de alisamento), que teriam de ser afinados; o estado acumulado tem de ser reiniciado depois de cada alarme; mais difícil de explicar ao gestor |
| F. Isolation Forest (ou outro detetor de anomalias por aprendizagem automática) | não supõe nenhuma distribuição; pode juntar vários indicadores | pontuação sem unidade nem limiar natural; não diz se é subida ou queda sem uma regra extra; teria de ser reajustado todas as semanas para não usar o futuro; difícil de explicar; já rejeitado no ADR-0010 (opção C) |
| Não fazer (só crescimento e aceleração, sem deteção de situações extraordinárias) | menos código e nenhum alerta a rever | falha um requisito literal do enunciado; a quebra de março de 2020 passaria sem sinal |

### Parâmetros da opção A

A tabela separa porque cada valor é razoável de como foi fixado. Nenhum foi comparado com alternativas.

| Parâmetro | Valor | Porque é razoável | Como foi fixado |
|---|---|---|---|
| Escala | log(*i* + ε) | a diferença de logs mede o crescimento relativo: uma subida relativa igual pesa o mesmo num atributo pequeno e num grande | análise exploratória (`notebooks/analise_exploratoria/comum_b.py`, `intensidade_b`) |
| ε | 0,05 | evita log(0) nas semanas sem vendas e limita o peso dessas semanas (log 0,05 ≈ −3,0) | análise exploratória; não comparado com outros valores |
| Mínimo de pares ativos | 30 | a intensidade não fica dependente de poucos produtos | análise exploratória (`min_ativos=30`); `src/analise/painel.py` (`MIN_PARES`) |
| Constante do MAD | 1,4826 | torna o MAD consistente com o desvio-padrão sob normalidade (Leys et al., 2013), por isso o *z* lê-se na escala de um *z* clássico | definição habitual do MAD (é o valor por omissão que o artigo indica) |
| Janela da linha de base | 52 semanas anteriores | um ciclo anual de resíduos; não inclui a própria semana, por isso um pico não alarga a sua própria escala | implementação (I50) |
| Mínimo de resíduos | 26 | meio ciclo: o *z* pode começar meio ano mais cedo (2018-06-04), com a escala estimada por pelo menos 26 valores | implementação (I50) |
| Limiar | \|z\| ≥ 3 | adota o critério de Leys et al. (2013), mediana ± *k* MAD, com um *k* mais exigente do que os 2,5 que os autores sugerem por omissão; no artigo, 3 aparece como «muito conservador» e 2,5 como «moderadamente conservador». Menos alertas a rever, em troca de menos sensibilidade | implementação (I50); não comparado com outros limiares antes de ser fixado |

O artigo de Leys et al. (2013) trata valores atípicos numa amostra; aqui o critério aplica-se aos resíduos de uma série, com a linha de base das semanas anteriores. Por isso se diz que o sistema «adota o critério», e não que o segue.

## Decisão e trade-off

Opção A. **Trade-off:** simplicidade, anti-fuga por construção e explicabilidade acima da sensibilidade a derivas lentas (opção E) e de uma sazonalidade que se ajusta (opção C). O alerta assinala semanas raras face ao último ano do mesmo atributo; não estima a probabilidade de um falso alarme, porque a distribuição dos resíduos não foi modelada.

A aceleração a 7 dias (`aceleracao_7d`) é o momentum a 7 dias menos o da semana anterior. O momentum a 7 dias é log(talões dos últimos 7 dias ÷ pares ativos dessa semana + 0,05), menos o mesmo valor 364 dias antes. Não confundir com `aceleracao_forte`, a classe do alerta por produto (ADR-0010), que é um limiar sobre a previsão aos 14 dias e não usa este indicador.

## Consequências

- **Mais fácil:**
  - cada linha calcula-se só com as semanas anteriores, e a carga incremental não muda as linhas já publicadas;
  - o crescimento homólogo é o resíduo do sazonal ingénuo, a referência da previsão por atributo (ADR-0011): o capítulo 7 usa uma só linha de base;
  - a persistência dos alertas mede-se face à mesma linha de base do *z* (`src/analise/avaliacao_alertas.py`).
- **Mais difícil:**
  - explicar o «efeito eco»: um pico no ano anterior dá um crescimento negativo agora;
  - os alertas só começam em 2018-06-11;
  - ler o limiar: 3 é uma convenção de exigência, não uma probabilidade de falso alarme.
- **Dívida aceite:**
  - os parâmetros foram fixados sem comparação de alternativas;
  - o numerador do momentum inclui os talões de todos os pares do atributo (I72; ADR-0008);
  - as subidas das cores quase não persistem (*lift* 1,2), por isso valem pouco como alerta.

## Validação

- **Anti-fuga:** `tests/test_fase5_analise.py::test_indicadores_nao_usam_informacao_posterior_sintetico` (sintético) e `::test_indicadores_reais_nao_mudam_com_dados_posteriores` (dados reais): alterar os dados a partir do fim da semana *s* não muda a linha da semana *s*.
- **Comportamento do *z*:** `::test_zscore_robusto_sinaliza_queda_e_exige_historico` (uma queda construída dá `queda_anomala`; sem histórico suficiente, o *z* fica nulo).
- **Persistência (D-03):** um alerta é 3,7 (subidas) a 4,0 (quedas) vezes mais provável do que uma semana sem alerta de ser seguido por 4 semanas desviadas no mesmo sentido (`ml.persistencia_alertas`; relatório, secção «Antecedência e persistência dos alertas»). Os alertas não são ruído.
- **Rutura real (I58):** numa base temporária carregada até 2020-04-27, na semana do confinamento em Itália (2020-03-09), as 8 cores avaliadas e 8 de 13 categorias ficaram em queda anómala, com *z* médio das cores de −9,9, e não houve nenhuma subida (`::test_anomalia_sinaliza_marco_de_2020`, teste `completo`).
- **O que isto não valida:** a persistência e março de 2020 mostram que os alertas assinalam mudanças reais, não que estes parâmetros são os melhores. A curva de limiares pré-registada a 2026-12-14 (P-11, `docs/ideias.md`) é descritiva e não muda o limiar (ADR-0009).

## Como explicar ao professor

Para medir o crescimento comparamos cada semana com a mesma semana do ano anterior, em log: assim a estação não passa por tendência e o crescimento é relativo, comparável entre atributos grandes e pequenos. Para as situações extraordinárias perguntamos se esse crescimento é raro face às 52 semanas anteriores do mesmo atributo, medindo a distância com a mediana e o MAD, que não são arrastados pelos picos que queremos detetar. O limiar 3 adota o critério de Leys et al. (2013) com um valor mais exigente do que os 2,5 que eles sugerem, para ter menos alertas a rever. Os valores vieram da análise exploratória e da implementação, sem comparação de alternativas; as alternativas deste ADR foram reconstruídas depois, e dizemo-lo. Validámos o resultado, não a escolha: os alertas persistem 3,7 a 4 vezes mais do que a taxa de base e o indicador reage à quebra de março de 2020.

## Perguntas prováveis do júri

- **P:** Porque um *z*-score robusto e não média e desvio-padrão? — **R:** Porque a média e o desvio-padrão são arrastados pelos próprios picos: um pico na janela alarga o desvio-padrão durante um ano e esconde os seguintes. A mediana e o MAD resistem a isso; a constante 1,4826 põe o MAD na escala do desvio-padrão sob normalidade (Leys et al., 2013).
- **P:** Porquê 3 e não 2,5? — **R:** Leys et al. (2013) sugerem 2,5 por omissão e apresentam 3 como «muito conservador». Preferimos menos alertas a rever, em troca de alguma sensibilidade. O valor foi fixado na implementação e não comparado com outros antes; a curva de limiares (P-11) é descritiva e foi registada antes de correr.
- **P:** Há alertas em 5,1% das semanas. Não é demais para um limiar de 3? — **R:** O limiar não é uma probabilidade de falso alarme: não modelámos a distribuição dos resíduos, por isso não comparamos os 5,1% com nenhuma taxa teórica. Medimos antes se os alertas persistem, e persistem 3,7 a 4 vezes mais do que a taxa de base.
- **P:** Porque não STL? — **R:** Ajustada à série inteira, usaria semanas futuras; para o evitar, teria de ser reajustada todas as semanas, e o resíduo de uma semana mudaria a cada reajuste. O crescimento homólogo dá a mesma ideia (o que sobra depois da estação) sem parâmetros e sem mudar o passado. Não foi testada.
- **P:** E aprendizagem automática, como o Isolation Forest? — **R:** Dá uma pontuação sem unidade nem limiar natural, não distingue subida de queda e é difícil de explicar a um gestor. Não foi testado; o ADR-0010 já o tinha posto de lado.
- **P:** O homólogo não confunde um pico do ano passado com uma queda agora? — **R:** Pode confundir: é o «efeito eco», que aceitamos em troca de não precisar de modelo. A persistência ajuda a separar: uma queda só por eco não se mantém nas 4 semanas seguintes. *(É uma consequência do desenho; não foi medida à parte.)*
- **P:** Estas alternativas foram mesmo consideradas na altura? — **R:** Só a STL estava escrita, na proposta técnica, e sem comparação. As outras foram reconstruídas em dezembro de 2026, como as dos ADR-0001 a ADR-0018. O relatório di-lo.
- **P:** Qual a diferença entre «aceleração» e «aceleração forte»? — **R:** A aceleração a 7 dias é um indicador do atributo (variação do momentum de uma semana para a outra). A «aceleração forte» é a classe do alerta por produto: previsão aos 14 dias acima do percentil 90 das previsões fora da dobra do treino.

## Gatilhos de revisão

- Uma função de custo dos alertas (custo de rever um alerta falso contra o de perder uma rutura): só com ela se pode escolher um limiar.
- Mais anos de dados ou um calendário de datas móveis (Páscoa, saldos): tornaria a STL ou um ajuste de calendário mais úteis.
- Um pedido do negócio para detetar derivas lentas: CUSUM ou EWMA (opção E).
- Uma mudança no denominador (ADR-0008) ou na fonte das unidades (ADR-0007).
- Dados de um período novo, posterior a fevereiro de 2020, onde o limiar se possa avaliar sem os dados já vistos.

## Referências

`src/analise/indicadores.py` (`EPS`, `LIMIAR_Z`, `JANELA_Z`, `MIN_Z`, `_zscore_robusto`, `_taxas`, `calcular_indicadores`); `src/analise/painel.py` (`MIN_PARES`); `notebooks/analise_exploratoria/comum_b.py` (`intensidade_b`); `docs/proposta_tecnica.md` §7.B; `docs/decisoes.md` (I50, I58, I72); `src/analise/avaliacao_alertas.py` (persistência); `docs/ideias.md` (P-11).

Leys, C., Ley, C., Klein, O., Bernard, P., & Licata, L. (2013). Detecting outliers: Do not use standard deviation around the mean, use absolute deviation around the median. *Journal of Experimental Social Psychology*, *49*(4), 764–766. https://doi.org/10.1016/j.jesp.2013.03.013
