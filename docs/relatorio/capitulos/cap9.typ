// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap9_analise_critica.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Atualizado a 2026-12-11 para o sistema entregue e a execução final de 2026-12-10 (auditoria final, Bloco 4).
#import "../zaza.typ": *

= Análise Crítica e Propostas de Melhoria
<cap-9>
Este capítulo avalia o que o sistema conseguiu e o que não conseguiu, e porquê. Não resume as funcionalidades, que estão descritas nos Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-8>, supplement: none).

Começa pelos resultados (@sec-9-1) e pelos pressupostos de que dependem (@sec-9-pressupostos). Depois, as limitações (@sec-9-2) distinguem-se em quatro tipos:

- #strong[dos dados:] o que o Visuelle 2.0 e as outras fontes não contêm ou contêm de forma parcial;
- #strong[metodológicas:] escolhas de definição e de avaliação que condicionam a leitura dos resultados;
- #strong[técnicas:] propriedades da implementação;
- #strong[funcionalidades não implementadas:] o que um sistema em produção teria e o protótipo não tem.

As limitações das reviews e as da própria validação ficam à parte. A @sec-9-fuga-gt descreve uma fuga de informação que só a auditoria final encontrou, e como foi corrigida.

Salvo onde a @tab-9-3 diz «feito», as melhorias propostas (@sec-9-4) #strong[não foram implementadas nem testadas]. São hipóteses de trabalho, não resultados. A @tab-9-retrospetiva revê as práticas do projeto e diz o que o grupo mudaria, como juízo e não como resultado.

== Resultados: o que funciona e o que não funciona
<sec-9-1>
Os números são os da execução final de 10/12/2026, com as correções da auditoria final (@sec-8-5). O detalhe está no @cap-7.

=== Resultados positivos
- #strong[Os talões dos primeiros 14 dias melhoram a deteção precoce por produto.] O M2 melhora o modelo sem talões (M0), que já usa a distribuição decidida pela empresa até ao dia 14, nas três métricas, em média dos 4 cortes de 2019: WAPE 0,490 → 0,426; Spearman 0,55 → 0,65; precisão no top-10% 0,39 → 0,51. Na WAPE, ganha nos 4 cortes, e o intervalo de confiança (IC) de 95% da diferença exclui o 0 (−0,064 \[−0,097; −0,041\]). Em 4 cortes de 2018, nunca usados para escolher o desenho, a vantagem repete-se em média nas três métricas, com o IC a excluir o 0 (WAPE −0,075 \[−0,102; −0,046\]); na WAPE, o M2 é melhor em 3 dos 4 cortes, e no Spearman e no top-10% nos 4. É o resultado mais consistente do trabalho.
- #strong[O momentum dos talões melhora o sazonal ingénuo a 1 semana] em 2019, nos três tipos de atributo (categoria +12%, cor +6%, tecido +5%, com o intervalo do tecido a tocar o 0).
- #strong[O indicador de anomalia reage a uma rutura real.] Em março de 2020, numa base temporária, sinalizou queda anómala em 8 de 8 cores na semana do confinamento. É um só evento, e extremo (#emph[z] médio das cores de −9,9, @sec-7-1): mostra que o indicador reage a uma rutura forte, mas não mede a sua sensibilidade a mudanças menores.
- #strong[A cadeia de dados é fiável.] A reconciliação CSV → origem → DW, o recálculo dos indicadores e das métricas com scripts independentes da lógica de implementação (auditoria da Fase 8, a1--a6, sobre o sistema de 31/10/2026) e a reprodução de ponta a ponta da cadeia de dados e análise deram resultados iguais (@cap-8). No sistema final, a vista de avaliação recalcula as métricas a partir de `fact_previsao`, com diferença ≤ 10#super[−9] face ao Python, e um cartão recalcula do mesmo facto a precisão dos alertas, igual à do Python até ao arredondamento (bateria de 11/12/2026). Na execução final, os verificadores só de leitura deram 30/30, 18/18, 13/13, 13/13 e 14/14 (Fases 4, 5, 6, 7 e 9).

=== Resultados negativos ou fracos
- #strong[O Google Trends não ajudou.] Na previsão por atributo, piorou o sazonal ingénuo em 8 de 9 casos (@sec-7-6). No produto, com a escala corrigida (@sec-9-fuga-gt), o modelo com Google Trends (M1) só bate o M0 na WAPE (−0,018 \[−0,036; −0,002\]), 1 de 3 métricas, e o M3 não bate o M2 em nenhuma. Pela regra registada antes de correr (P-04), não há ganho consistente.
- #strong[As reviews da Amazon não melhoram a previsão.] Sozinho, o seu sinal fica pior do que o sazonal ingénuo nas 9 combinações de tipo e horizonte. Junto ao momentum, melhora o MAE em 0 das 9, comparado na mesma amostra, também depois de corrigidos os falsos negativos do filtro (P-07). As reviews ficam como informação descritiva.
- #strong[A H2 foi refutada.] Nos 4 cortes de 2018, ordenar os produtos pelos talões dos primeiros 14 dias, sem modelo, pôs mais produtos no top-10% real do que o M2: 0,506 contra 0,456 (−0,051 \[−0,117; +0,022\]), sem o M2 à frente em nenhum dos 4 cortes. Em 2019, o M2 fica à frente (+0,059 \[−0,022; +0,143\]), também sem significância. A vantagem no top-10% depende do período, por isso os 14 dias de antecedência equivalente do M2, medidos em 2019, não são uma propriedade estável do modelo. Mesmo em 2019 são uma estimativa pontual (na prática, 11 a 14 dias): como a regra é o #emph[k] = 0 da curva de espera, com a mesma média dos 4 cortes, o IC acima põe em 0 dias o limite inferior de um IC de 95% da antecedência (#ref(<sec-7-antecedencia>)). Nos dois anos mantém-se a vantagem do M2 a ordenar o sortido todo (Spearman face à regra +0,067 em 2018 e +0,089 em 2019, com o IC a excluir o 0).
- #strong[O ETS não melhorou o sazonal ingénuo a 4 e 8 semanas:] as estimativas são negativas em todos os tipos, mas os intervalos incluem o 0, e só se aplica a parte dos termos (@sec-7-3).
- #strong[O sazonal ingénuo com constante nunca melhorou o puro:] o nível estimado num ano não se transfere para o seguinte.
- #strong[A previsão a 8 semanas não acrescenta valor claro.] Fora da categoria, nenhum modelo supera de forma clara o sazonal ingénuo a esse horizonte.
- #strong[Os alertas operacionais acertam pouco em termos absolutos.] A precisão dos alertas de aceleração do M2 foi de 33,1%, contra 10% ao acaso: é um sinal útil para priorizar, mas dois em cada três produtos sinalizados não ficaram no top-10% real. O limiar vem das previsões fora da dobra do treino, e as coortes de 2019 venderam mais do que o histórico. Por isso, o alerta marcou entre 11,5% e 30,0% dos produtos de cada corte (388 de 1~887, 20,6%), em vez de 10%. O limiar não está calibrado para mudanças de nível.

=== O resultado que mais condiciona as conclusões
Os ganhos de 2019 #strong[não são uma validação independente]. Os sinais (momentum, aceleração), a janela D+14, a referência e o conjunto de modelos foram escolhidos na análise exploratória com essas mesmas origens. A janela D+14 foi escolhida depois de se ver, nos mesmos cortes, que 7 dias não davam ganho.

Os 4 cortes de 2018 são uma #strong[validação independente parcial]. A experiência foi registada antes de correr (P-06), e esses cortes nunca serviram para escolher sinais, janela ou modelos. Mas não são dados novos: são coortes anteriores às de 2019, do mesmo retalhista, e os produtos de 2018 já entravam no treino dos cortes de 2019 usados na análise exploratória. Testam se a escolha se transfere para outras coortes, não se se mantém no futuro. Deram uma resposta dividida: a vantagem do M2 sobre o M0 confirmou-se (H1); a vantagem sobre a regra sem modelo, no top-10%, não (H2).

O único período posterior à análise exploratória (origens de 2019-12-23 a 2020-02) foi #strong[desfavorável] à previsão por atributo: o momentum foi pior do que o sazonal ingénuo a 1 e 4 semanas nos três tipos (por exemplo, −0,077 na categoria e −0,211 no tecido a 1 semana). Esse período é curto (8 origens a 1 semana; 1 a 8 semanas) e inclui o Natal e os saldos, semanas atípicas. Por isso não refuta o resultado de 2019, mas também não o confirma.

A conclusão honesta é esta: #strong[os talões recentes têm informação útil sobre a procura de curto prazo, e a vantagem do M2 sobre o M0 repete-se noutras coortes; mas o sistema não demonstra que essa vantagem se mantém em dados novos, e para escolher só os 10% de topo uma regra simples faz quase o mesmo.]

== Pressupostos explícitos
<sec-9-pressupostos>
Os resultados dependem de pressupostos que os dados não deixam verificar por completo. Estavam espalhados pelos capítulos e pelos ADR; a @tab-9-pressupostos junta-os, com o que se fez para os verificar e o que muda se falharem. Um pressuposto não verificado não é um erro, mas limita o alcance das conclusões, e quem usar o sistema tem de o saber.

#figure(kind: table, caption: [Pressupostos, verificação e efeito se falharem])[

#align(center)[#table(
    columns: (1.2fr, 0.9fr, 1.3fr, 1.1fr),
    align: (left,left,left,left,),
    table.header([Pressuposto], [Onde se usa], [Como foi verificado], [Efeito se falhar],),
    table.hline(),
    [Os talões dos clientes fidelizados medem a tendência da procura da ZAZA (ADR-0007)], [indicadores, alvo da deteção, previsão por atributo], [nos pares e semanas comparáveis, valem 82,6% das unidades do relatório de vendas (@tab-9-1); o comportamento dos outros clientes não é observável], [as tendências medem só o segmento fidelizado; por isso nunca se reportam totais da empresa],
    [O lançamento de um produto é a 1.ª reposição + 7 dias, e um par fica ativo 12 semanas (ADR-0008)], [janela D+14, alvo de D+14 a D+83, denominador das intensidades], [coincide com o `release_date` em 30% dos produtos e a ±7 dias em 90%; a variante +0 dias foi avaliada como sensibilidade; a intensidade é robusta a outras definições de par ativo (correlação ≥ 0,84)], [a janela D+14 desloca-se e, com ela, as variáveis da deteção],
    [Uma semana ativa sem talões é procura zero, não rotura], [painel (guardado com zeros) e intensidades], [não é verificável diretamente: o Visuelle 2.0 tem reposições, mas não níveis de stock; uma aproximação (reposições acumuladas menos vendas) só é completa no subconjunto do relatório, porque os talões cobrem só os fidelizados, e não foi usada], [uma rotura conta como falta de procura, e a procura de produtos com pouco stock fica subestimada],
    [O alvo da deteção, as unidades dos dias 14 a 83, mede a procura do produto], [alvo da deteção, alertas e antecedência], [não foi verificado: o alvo inclui o efeito das reposições que a empresa fez depois do dia 14, que nenhuma variável conhece (4~192 unidades no produto 3929 e 1 no 5116, @tab-1-6); os dados não separam a procura da oferta], [o alerta prevê as vendas dada a reposição habitual da empresa, não a procura intrínseca, e parte do valor dos talões pode vir de a empresa repor mais o que vendeu mais (não medido); em produção, o próprio alerta influenciaria a reposição e mudaria a relação aprendida],
    [O índice do Google Trends é comparável no tempo dentro de cada termo (ADR-0004)], [variáveis do produto (M1 e M3), previsão por atributo, dashboard 5], [as variáveis do produto usam a escala de uma descarga feita na origem (ADR-0021, @sec-9-fuga-gt); a região e a data de recolha são desconhecidas], [as variações podem refletir a amostragem do Google, e não o interesse dos clientes],
    [As reviews da Amazon medem a opinião online sobre o atributo, ligada ao catálogo só por categoria, cor e tecido (ADR-0019)], [facto das reviews e experiência da Fase 9], [precisão de 96% numa amostra de 100 correspondências, marcada antes da recarga de 10/12; usam-se como sinal relativo, nunca em totais], [o resultado nulo pode vir do ruído da ligação, e não da falta de relação entre opinião e compra],
    [Os dados da Nuna Lie, do Visuelle 2.0, representam a ZAZA (ADR-0017)], [todo o caso], [não se aplica: é a premissa do caso idealizado], [as conclusões valem para um retalhista de moda com este perfil, não para qualquer um],
    [O que vale nos cortes de avaliação vale nas semanas seguintes], [todos os modelos, treinados no passado], [2018 confirma a vantagem do M2 sobre o M0; de dezembro de 2019 a fevereiro de 2020, a previsão por atributo piorou], [numa rutura, como a de março de 2020, os modelos erram, e não há monitorização que o assinale (RM7)],
    [As decisões de reposição da ZAZA são semanais], [grão semanal do DW e lote mínimo dos micro-lotes], [não foi verificado com a empresa: é um pressuposto do caso], [com decisões diárias, a latência de uma semana não chega, e seria preciso CDC],
  )]

] <tab-9-pressupostos>
== Limitações
<sec-9-2>
=== Limitações dos dados
<sec-9-2-1>
#figure(kind: table, caption: [Limitações dos dados])[

#align(center)[#table(
    columns: (0.8fr, 2fr),
    align: (left,left,),
    table.header([Limitação], [Efeito nos resultados],),
    table.hline(),
    [#strong[Os talões cobrem só clientes fidelizados]], [as tendências medem a procura dos clientes com cartão e não o total da empresa. Nas mesmas semanas e nos mesmos 106~850 pares produto × loja do relatório de vendas, as unidades dos talões, sem os 3 clientes anómalos (Q05), correspondem a #strong[82,6%] das unidades válidas reportadas (1~323~817 em 1~602~091), como no @cap-5. Com esses clientes, o valor seria 84,4%. É uma razão entre duas fontes parciais em pares e semanas comparáveis; #strong[não] é a cobertura das vendas totais da empresa pelos talões, que é desconhecida. Se o comportamento destes clientes diferir dos restantes, as tendências podem estar enviesadas, e não há forma de o verificar com estes dados],
    [#strong[O relatório de vendas é um subconjunto selecionado]], [cobre cerca de 28% dos pares abastecidos, e a seleção pode depender do próprio desempenho. Por isso, não entra nos modelos (C1), e o preço e a data de lançamento oficial (`release_date`), que só existem para esses pares, também não. Esta regra protege contra a fuga de informação, mas custou desempenho ao M0: na versão de 31/10/2026, a WAPE passou de 0,449 na análise exploratória para 0,482, sobretudo por já não usar o preço; a correção H-02 levou-a depois a 0,490 (@sec-7-2)],
    [#strong[Sem preços absolutos nem custos]], [não é possível medir o valor económico das previsões (@cap-2)],
    [#strong[Lojas só com código e uma localidade anónima]], [o Visuelle 2.0 liga 99 das 110 lojas do relatório de vendas a 61 localidades com código anónimo, usadas na análise exploratória só para a meteorologia (D10); as 19 lojas que só aparecem nos talões (129 no total) não têm localidade. Não há nomes, região nem tipo de loja, por isso não há análise por região ou tipo de loja],
    [#strong[Pouco histórico]], [só 2019 tem um ano anterior completo; o #emph[z]-score só existe a partir de junho de 2018; o ETS exige 104 semanas contíguas],
    [#strong[Sem lançamentos depois de dezembro de 2019]], [a deteção precoce não tem coortes novas para avaliar, nem alertas atuais: o corte operacional de 2020 fica vazio. Os talões continuam até 2021, mas colapsam a partir de março de 2020, com a pandemia, e o DW fica a 2020-02-24 (I58): não há um período normal posterior a 2019],
    [#strong[Google Trends relativo, de região e data de recolha desconhecidas, até 2019-12-16]], [é um índice por termo (0--100), não um volume; alguns termos são ambíguos; não há dados para 2020. Cada termo vem normalizado ao máximo de toda a janela de recolha, o que trazia informação futura para as variáveis do produto, entretanto corrigida (@sec-9-fuga-gt)],
    [#strong[Reviews de outro retalhista e de outro mercado]], [são de clientes da Amazon dos EUA, em inglês, e não da ZAZA: medem a opinião online sobre o atributo, não as vendas],
    [#strong[Imagens fora e texto das reviews não analisado]], [as imagens dos produtos ficaram fora (D-01b, fechada como «não fazer»); o texto das reviews fica no MongoDB, mas não é analisado; a correspondência por termos usa o texto dos produtos, sem análise de sentimento (ADR-0003); a meteorologia foi testada na análise exploratória sem ganho (D10)],
  )]

] <tab-9-1>
=== Limitações metodológicas
<sec-9-2-2>
#strong[Avaliação não independente.] Já discutida na @sec-9-1. É a limitação metodológica principal. Os intervalos de confiança por #emph[bootstrap] em blocos da previsão por atributo também são aproximados: não captam toda a dependência entre termos do mesmo tipo. Na deteção, os IC das diferenças entre modelos vêm de um #emph[bootstrap] por conglomerado (a semana de lançamento), mas com 4 cortes por ano a contagem de «cortes a favor» é grosseira. Só as leituras pré-registadas (P-04 a P-07, H1 e H2) são confirmatórias; os outros IC são descritivos e não têm correção para comparações múltiplas (@sec-7-5).

#strong[Codificação dos atributos e limiar do alerta dentro da amostra (H-02), corrigidos a 10/12/2026.] Cada produto do treino recebia a média do alvo da sua categoria, cor e tecido calculada também com o seu próprio alvo, e o limiar P90 do alerta saía de previsões dentro da amostra, que são otimistas. O problema do limiar estava identificado desde a auditoria inicial (dívida H-02); o da codificação foi a auditoria final que o encontrou (ML-10). A correção parte o treino em 5 dobras, com semente fixa: a codificação de cada produto vem das outras dobras, e o limiar sai de previsões de modelos que não viram esse produto, como se fosse novo. A suavização para a média global foi rejeitada, porque reduz o viés mas não o elimina; um conjunto de validação separado no tempo também, porque tiraria ao treino os produtos mais recentes, que são os mais informativos. As métricas desceram: no M2, WAPE 0,412 → 0,426 e top-10% 0,530 → 0,506; a precisão dos alertas passou de 37,5% para 33,1% e a antecedência equivalente de 17 para 14 dias. Sabe-se que a descida vem da H-02 porque a execução só com a correção do Google Trends deu o M0 e o M2 iguais bit a bit aos de antes. Os números de antes eram otimistas. Aceitar números piores é a escolha do ADR-0009: a validade dos resultados acima do desempenho aparente. A conclusão principal manteve-se pela regra registada antes (P-05).

#strong[Par ativo aproximado (C2, I51).] Um par produto × loja é considerado ativo durante 12 semanas a partir da 1.ª reposição + 7 dias. Esta janela é o denominador das intensidades e cobre só cerca de 70% das unidades dos talões. O resto corresponde a vendas tardias ou a pares nunca repostos. A intensidade mostrou-se robusta a definições alternativas (correlação com a base ≥ 0,84), mas continua a ser uma aproximação, não uma medida observada.

#strong[Data de lançamento aproximada (I52).] O lançamento de cada produto é estimado como a 1.ª reposição + 7 dias, a primeira data em que o lançamento é observável na informação semanal. Ao nível do produto, a regra coincide com o `release_date` do relatório em só 30% dos casos (+0 dias coincide em 55%), embora as duas regras fiquem parecidas a ±7 dias (90% e 86%). A variante +0 foi avaliada nos mesmos cortes de 2019, como sensibilidade, e não serviu para decidir. Um erro de uma semana no lançamento desloca a janela D+14 e, com ela, as variáveis da deteção precoce.

#strong[Momentum com numerador e denominador de universos diferentes (I72).] O numerador soma os talões de #strong[todos] os pares do atributo; o denominador conta só os pares #strong[ativos]. Quando há muitas vendas fora da janela ativa (por exemplo, em saldos de fim de estação), o momentum pode subir sem que a procura por par ativo tenha subido. A definição foi mantida por ser a da análise exploratória e estar verificada, mas é uma fragilidade. Pode ajudar a explicar o mau resultado no período de Natal e saldos (origens de 2019-12-23 a 2020-02): sem lançamentos depois de dezembro de 2019 (@tab-9-1), os pares ativos de janeiro e fevereiro de 2020 ficam abaixo dos dos mesmos meses de 2019, sobretudo em fevereiro, e a parte dos talões fora da janela ativa deverá crescer. É uma hipótese formulada depois de ver o resultado, e não foi testada: testá-la nesse período, já visto, seria escolher pelo teste (@tab-9-3, proposta 5).

#strong[Horizontes de previsão.] Na convenção usada (I60), a origem #emph[t] é uma segunda-feira, a última semana observada começa em #emph[t] − 7 e #emph[h] = 1 é a semana que começa em #emph[t] + 7. #strong[A semana em curso não é prevista.] Para um planeador, o horizonte útil mais curto é, por isso, de 1 a 2 semanas. O ganho do momentum concentra-se nesse horizonte e desaparece a 4 semanas na cor e no tecido, o que limita o seu uso a decisões de reposição de muito curto prazo.

#strong[A previsão por atributo só avalia o passado.] Só se geram previsões cujo alvo já foi observado: o ciclo das origens termina na primeira origem cuja semana-alvo ainda não foi observada. Por isso, o sistema não guarda a previsão da próxima semana ao nível do atributo; o sinal operacional é o indicador da última semana, como o momentum do dashboard 1. No produto, a deteção já guarda as previsões com o alvo por observar.

#strong[Escala da avaliação.] O MAE é calculado em log(intensidade + 0,05), ou seja, mede diferenças na escala logarítmica. Para erros pequenos, essas diferenças aproximam diferenças proporcionais, mas não correspondem diretamente a um erro percentual, e a constante 0,05 altera a relação quando a intensidade é baixa. A WAPE e o viés na escala da intensidade vêm de uma previsão mediana retransformada, sem correção de viés. Na deteção precoce passa-se o mesmo: o modelo aprende log1p(unidades), e o expm1 da previsão aproxima a mediana, não a média, e só se o erro em log for simétrico; a WAPE, o viés, o sMAPE e o RMSE em unidades herdam esta retransformação, sem correção de viés. O viés médio da deteção é negativo (−1% a −6% nos modelos), mas muda de sinal entre cortes, com o nível de cada coorte (#ref(<tab-7-5>)).

#strong[Previsões pontuais.] O sistema não produz intervalos de previsão, só IC das métricas, e o planeamento não sabe quanto pode errar num produto ou numa semana (@sec-7-8). Um intervalo pediria, por exemplo, quantis dos erros fora da dobra ou uma regressão quantílica.

#strong[Google Trends: um resultado negativo, com as causas por separar.] O efeito nulo confirma a análise exploratória, incluindo os testes placebo, e manteve-se com a escala corrigida. As causas possíveis não foram separadas: índice relativo, região e data de recolha desconhecidas, termos ambíguos, ou simplesmente ausência de relação entre pesquisa e compra neste retalhista. O resultado é compatível com a literatura sobre os mesmos dados: o ganho publicado, o do GTM-Transformer (Skenderi et al., 2024), é num cenário sem vendas observadas, e aqui o único ganho, na WAPE, também apareceu sem vendas (M1 contra M0); com 14 dias de talões, o índice não acrescenta nada (@sec-7-6). Choi e Varian (2012) mostram o Google Trends a «prever o presente» de indicadores agregados. Uma interpretação, não testada, é que o índice ajuda quando falta a informação do presente, e na deteção aos 14 dias essa informação já está nos talões. A integração cumpriu o requisito de uma fonte de natureza distinta; o seu valor analítico não foi demonstrado.

#strong[Resultados não comparáveis com os do artigo do Visuelle 2.0.] O protocolo, a fonte, o grão e a divisão de teste são outros (@sec-9-5).

=== Limitações técnicas
<sec-9-2-3>
- #strong[Carga incremental simulada e velocidade emulada.] A carga incremental funciona por data de referência e #emph[watermarks] sobre ficheiros históricos. Não lê alterações de um sistema vivo e não trata apagamentos nem correções retroativas na origem. Não há CDC (@cap-6). A velocidade é mostrada com micro-lotes semanais numa base de demonstração, sem #emph[streaming] (ADR-0005): a 10/12/2026, um lote com as tendências demorou cerca de 52 s e um com a deteção 232 s. A latência é de minutos por semana de negócio, não de segundos.
- #strong[Escala não medida acima do volume atual.] O sistema só correu com o volume do Visuelle 2.0. O ETL dos factos internos passa a janela inteira pela memória (pico de 1~439 MB na carga inicial, a 08/11/2026), e a análise reconstrói o painel e relê todo o histórico em cada lote, porque não é incremental. A 10×, estes são os primeiros limites, segundo estimativas lineares, não medidas. As mitigações estão descritas e não implementadas, exceto a carga inicial a uma data antiga seguida de incrementos, que já é possível e está testada (@tab-1-4).
- #strong[Um único computador e palavras-passe de exemplo.] Os quatro serviços (dois PostgreSQL, Metabase e MongoDB) correm na mesma máquina, com as portas ligadas só ao próprio computador. O sistema avisa quando as palavras-passe do Metabase ou do MongoDB são as de exemplo, e a chave de cifra das credenciais do Metabase é opcional e vem vazia por omissão. A execução local limita a exposição, mas estas credenciais não são uma prática de segurança adequada para produção e teriam de ser revistas antes de qualquer disponibilização a terceiros.
- #strong[Metadados do Metabase no servidor do DW.] Uma falha nesse servidor afeta os dados e a configuração dos dashboards ao mesmo tempo (RM8).
- #strong[Só o modelo operacional fica guardado.] Desde 10/12/2026, o M2 do corte operacional fica em `modelos/`, com o limiar, a codificação e um SHA-256 (RM9). Os outros modelos são retreinados em cada execução. São determinísticos, mas não há artefactos versionados para auditar uma previsão antiga com o modelo exato que a produziu.
- #strong[Diferença numérica entre plataformas.] O ETS difere na 3.ª casa decimal entre Windows e Linux. Não muda conclusões, mas mostra que a reprodução bit a bit depende da plataforma.
- #strong[Versão do PostgreSQL não fixada por inteiro.] A imagem `postgres:16` fixa só a versão principal; a versão em uso e validada é a 16.15, e um `docker pull` pode trazer outra 16.x.
- #strong[Testes demorados.] Na verificação final (11/12/2026), a bateria por omissão demorou 30 min e os testes `completo` e `lento` mais 23 min; a 10/12/2026, 48 e 30 min. Desde a D-08, a bateria unitária corre em cerca de um minuto, na CI e no #emph[hook] de pré-commit, mas cobre só as funções puras: uma regressão na integração só aparece quando alguém corre a bateria completa, à mão.
- #strong[Limitação cosmética conhecida] do Metabase v0.58: as barras horizontais juntam em «Outros» as linhas que não cabem no cartão (B4, auditoria da Fase 8). Foi contornada a 11/12/2026, com barras verticais nas listas longas (@sec-7-7).

=== Funcionalidades não implementadas
<sec-9-2-4>
Os requisitos não implementados têm todos prioridade Could e só fazem sentido em produção (@cap-4):

- #strong[agendamento] das cargas e das análises semanais, com notificação de falhas (RO7);
- #strong[monitorização] do desempenho dos modelos e decisão de retreinos (RM7);
- #strong[cópias de segurança] e servidor próprio para os metadados do Metabase (RM8).

Parcialmente implementado:

- #strong[proteção de dados (RC8):] base jurídica, retenção e direitos dos titulares não tratados (@cap-2); há uma proposta concreta para a retenção e os pedidos de eliminação (P-03, @sec-9-4);
- #strong[versionamento dos modelos (RM9):] só o modelo operacional do M2 fica guardado.

As contas por utilizador de negócio (RO8) deixaram de ser parciais com a decisão D-12 (10/11/2026). Cada perfil tem um grupo e uma conta de demonstração, que só leem os seus dashboards. Continuam a ser contas de demonstração, com uma palavra-passe comum de desenvolvimento, e não contas reais com autenticação da organização.

=== Limitações das reviews
As reviews do Amazon Reviews 2023 (McAuley Lab, s.d.; Hou et al., 2024) são a fonte semiestruturada do sistema (Fase 9). O seu resultado foi negativo (@sec-9-1), e quatro limitações condicionam a leitura desse resultado:

- #strong[Ligação só por atributo.] As reviews não falam dos produtos da ZAZA: ligam-se ao catálogo pela categoria, pela cor e pelo tecido, a partir do texto em inglês de um #emph[marketplace] dos EUA (@tab-9-pressupostos).
- #strong[Falsos negativos do filtro, corrigidos em parte.] Títulos como «Dress with Belt», «Boot Cut Jeans» ou «Scarf Neck Blouse» eram excluídos por uma palavra de acessório, e «long-sleeve», com hífen, não correspondia ao termo «long sleeve». A correção (P-07) recuperou 9~379 correspondências (+1,6%), e o facto passou de 6~402 para 6~433 linhas. Os filtros continuam a ser listas fixas, em inglês: 21 dos 88 termos não aparecem nas reviews de vestuário, e no tecido só 2 séries têm volume suficiente. Não se mediu quantos falsos negativos restam.
- #strong[Unidade da amostra.] A precisão de 96% \[90,2%; 98,4%\] é medida em correspondências produto × termo, não em reviews. Mede só os falsos positivos, não as correspondências que faltam, e não resolve as variantes: um anúncio pode juntar várias cores, e uma review contada numa cor pode ser de outra variante.
- #strong[Etiquetagem.] A amostra teve validação manual ou assistida: o grupo marcou 23 itens, e um modelo de linguagem marcou os outros 77, com uma justificação por item. Os dois conjuntos não se sobrepõem, por isso não há medida de concordância entre eles. Os 4 erros encontrados estão todos nos itens marcados pelo modelo.

A experiência de valor preditivo usa só as origens de 2019, que, como na previsão por atributo, não são independentes da análise exploratória.

=== Limitações da validação
<sec-9-2-5>
- #strong[Validação de ponta a ponta feita dentro do projeto.] O sistema foi reproduzido duas vezes a partir de bases vazias:

  - a cadeia de dados e análise, em Linux, a 31/10;
  - o sistema completo, com Docker Compose e o Metabase, num clone limpo em Windows, na auditoria de 07--08/11.

  A 10/12, as correções foram reexecutadas sobre o DW principal, com os mesmos scripts. Tudo foi feito pelo próprio projeto, com apoio de IA, e não noutra máquina por outra pessoa.

- #strong[Testes destrutivos e completos.] Os 5 `completo` usam sempre bases temporárias. Os 2 `lento` da Fase 1 recriam a origem do ambiente: correram no ambiente de desenvolvimento, na auditoria inicial e, a 10/12/2026, no computador do grupo, onde a origem ficou igual.

- #strong[Cobertura de código não medida.] Os testes exercitam o código sobre os dados reais, mas a cobertura não foi medida; ficou como dívida (ADR-0016).

- #strong[Auditorias internas.] As três auditorias técnicas foram feitas no próprio projeto, com apoio de IA, e não por uma entidade externa.

- #strong[Pré-registo interno.] As regras de leitura das correções (P-04 a P-07) foram registadas antes de correr, num commit datado do próprio repositório, e não num registo público externo. O pré-registo separa as leituras confirmatórias das exploratórias e pode fazer-se com dados já existentes, desde que se diga o que já se sabia (Nosek et al., 2018). Aqui, os dados de 2019 já tinham sido vistos na análise exploratória, por isso este registo vale menos do que um registo público anterior aos dados.

- #strong[Sem utilizadores reais.] Os dashboards nunca foram usados por quem toma decisões. A sua utilidade, a clareza dos avisos e a carga de trabalho criada pelos alertas não foram avaliadas. Dos dados só se estima o número de alertas por semana (@sec-2-5); o tempo de revisão de cada um não foi medido.

== A fuga de escala do Google Trends: encontrada e corrigida
<sec-9-fuga-gt>
Esta fuga de informação do futuro passou pela auditoria da Fase 8 e pela auditoria inicial, que concluiu que não havia fugas. Só a auditoria final a viu (achado ML-02, de severidade média). Fica descrita por inteiro, porque mostra o limite dos testes anti-fuga que o sistema tinha.

=== O que era
O Google Trends devolve cada termo normalizado a 100 no máximo da janela pedida. No CSV do Visuelle 2.0, cada termo vem normalizado ao máximo de toda a janela de recolha: 220 semanas, de 2015-10-05 a 2019-12-16, e 96 termos. Por isso, o valor de uma semana de 2017 depende do máximo do termo, que pode estar em 2019. É uma fuga no sentido de Kaufman et al. (2012): o valor usa informação que não estaria disponível no momento da previsão. A auditoria mediu o efeito no próprio CSV:

- em 24 termos, o valor 100 cai depois de 2019-01-07; contando os 13 termos que nunca chegam a 100, são 28 os termos com o máximo em 2019;
- nesses termos, o máximo até 2018 vale entre 41% e 99% do máximo global;
- em 62,5% das células termo × semana de 2016-11-21 a 2018-12-31, uma descarga feita nessa semana teria dado outra escala.

É uma normalização com dados de todo o período, que as regras anti-fuga do ADR-0009 proíbem. Os testes de perturbação não a apanharam, porque alteram os valores futuros sem renormalizar os passados, e a fuga estava nos valores passados.

#strong[Onde pesava.] Nas 6 variáveis do Google Trends do produto, usadas pelo M1 e pelo M3: o modelo de #emph[boosting] usa os valores dos 96 termos, por isso a escala de cada termo conta. Na previsão por atributo não pesava, porque o sinal era padronizado por termo com o desvio-padrão das origens anteriores a 2019, e uma escala constante por termo não muda nenhuma previsão.

=== Como se corrigiu
Em cada origem, as variáveis do produto passaram a multiplicar o índice por 100 / máximo do termo nas semanas já terminadas (ADR-0021). As variáveis são lineares no índice, por isso o resultado é exatamente o de uma descarga feita na origem, exceto no arredondamento a inteiros e na amostragem do Google. A alternativa de descarregar de novo o Google Trends para cada origem foi rejeitada: o Google não devolve hoje a série que devolvia em 2019. Retirar o Google Trends dos modelos também, porque apagava uma das perguntas do trabalho. O DW continua a ser uma cópia fiel da fonte, e o dashboard 5 mostra a escala original. Testes novos comparam as variáveis com as de uma descarga simulada na origem; antes da correção, 3 de 7 testes unitários falhavam.

=== Como se mediu
Antes da execução final, correu uma execução só com esta correção, num commit próprio, para isolar o seu efeito. Os modelos que não usam o Google Trends tinham de dar resultados iguais, e deram (@tab-9-fuga-gt).

#figure(kind: table, caption: [Execução só com a correção do Google Trends: médias dos 4 cortes de 2019])[

#align(center)[#table(
    columns: (auto, auto, 1fr, 1fr, 1fr),
    align: (left,left,left,left,left,),
    table.header([Modelo], [Usa o GT], [WAPE: antes → só GT], [Spearman: antes → só GT], [Top-10%: antes → só GT],),
    table.hline(),
    [Ingénuo da categoria], [não], [0,602 → igual], [0,191 → igual], [0,182 → igual],
    [M0], [não], [0,482 → igual], [0,564 → igual], [0,394 → igual],
    [M2], [não], [0,412 → igual], [0,657 → igual], [0,530 → igual],
    [M1], [sim], [0,466 → 0,460], [0,550 → 0,556], [0,355 → 0,363],
    [M3], [sim], [0,417 → 0,430], [0,654 → 0,649], [0,504 → 0,459],
  )]

] <tab-9-fuga-gt>
- O M0, o M2 e o ingénuo deram previsões, percentis e classes de alerta iguais bit a bit, nos 1~887 produtos.
- A previsão por atributo também: 126 comparações, com diferença máxima 0. É a invariância prevista, agora confirmada nos dados.
- Mudaram as 1~887 previsões do M1 e do M3, e a classe de alerta mudou em 168 e em 66 produtos.

=== Efeito
A escala com o futuro favorecia o M3, sobretudo no top-10% (0,504 → 0,459). Pela regra registada antes de correr (P-04), a conclusão não mudou: o Google Trends não dá um ganho consistente no produto. Na execução final, com todas as correções, o M1 só bate o M0 na WAPE e o M3 não bate o M2 em nenhuma métrica (@sec-9-1).

A lição é sobre o método. Um teste anti-fuga que só perturba o futuro não apanha uma fuga que já vem embutida nos dados de origem. O teste útil compara com a informação tal como existia na data da previsão.

== Do protótipo a uma implementação empresarial
<sec-9-3>
#figure(kind: table, caption: [Protótipo académico e implementação empresarial])[

#align(center)[#table(
    columns: (auto, 1fr, 1.2fr),
    align: (left,left,left,),
    table.header([Aspeto], [Protótipo], [Implementação empresarial (proposta, não testada)],),
    table.hline(),
    [Fontes], [ficheiros históricos, carga simulada; reviews de outro mercado, ligadas por atributo], [ligação ao sistema de vendas, com CDC (por exemplo, auditoria por #emph[trigger], como na PL04) ou extração incremental pelo sistema de origem; opiniões dos próprios clientes da loja online, ligadas ao produto],
    [Vendas], [só talões de clientes fidelizados], [vendas totais por loja, com os fidelizados como segmento],
    [Frequência], [execução por data de referência; micro-lotes semanais numa base de demonstração], [carga diária ou semanal agendada, com alertas de falha],
    [Modelos], [retreinados em cada execução, com o M2 operacional guardado; avaliados em 2019 e em 2018], [avaliação contínua em dados novos, monitorização da deriva e retreino decidido por regra],
    [Alertas], [limiar fixo, das previsões fora da dobra do treino], [limiar recalibrado periodicamente, comparado com a regra sem modelo e avaliado com os gestores],
    [Infraestrutura], [um computador, quatro serviços, palavras-passe de exemplo], [servidores separados, gestão de credenciais, cópias de segurança, ambiente de testes],
    [Escala], [volume do Visuelle 2.0 num computador; carga inicial em memória e análise que relê todo o histórico em cada lote], [servidor dimensionado pelo caminho de escala (@tab-1-4): carga inicial seguida de incrementos, variáveis D1–14 agregadas no DW, painel incremental e conservação da `raw` com partições (P-03); processamento distribuído só quando o conjunto de trabalho, já agregado no motor, não couber num nó],
    [Utilizadores], [contas de demonstração por perfil; nenhum utilizador real], [perfis com acessos distintos e formação; piloto com semanas de lançamento alternadas, com e sem o sistema (@sec-2-5)],
    [Proteção de dados], [controlos técnicos de acesso; proposta de retenção (P-03)], [base jurídica, retenção e direitos dos titulares documentados],
  )]

] <tab-9-2>
A diferença mais importante não é técnica. O protótipo nunca foi avaliado com decisões reais. Uma implementação empresarial teria de medir se as reposições decididas com o sistema são melhores do que as decididas sem ele, o que exige um período de teste com decisões reais. A @sec-2-5 propõe um piloto com uma métrica sem preços, a fração das unidades repostas que vai para os produtos do top-10%; passar o efeito a dinheiro exigiria ainda custos e margens.

== Ações corretivas e propostas de melhoria
<sec-9-4>
=== Ações corretivas já feitas
Durante o projeto, várias falhas foram encontradas e corrigidas antes da entrega:

- #strong[auditoria da Fase 8] (os códigos são achados dessa auditoria, não modelos): apresentação das duas métricas de precisão (M1), partilha pública do Metabase desligada (M2), ressalva de validade no dashboard 2 (M3), grupos sem SQL nativo (B2), portas só em `127.0.0.1` (B3), descrição do momentum corrigida sem alterar cálculos (B1, I72) e documentação desatualizada assinalada (B5, B6);
- #strong[carga inicial retomável (I75):] encontrada na revisão do @cap-6\; a auditoria não a tinha coberto;
- #strong[fugas de informação da análise exploratória corrigidas na implementação:] Google Trends só com semanas terminadas (I54) e termos avaliados escolhidos sem informação futura (I61);
- #strong[auditoria inicial (07--08/11/2026):] a fonte semiestruturada, com as reviews no MongoDB (D-01a, Fase 9); a velocidade em micro-lotes (D-02, Fase 10); a antecedência e a persistência dos alertas (D-03); a ZAZA na interface (D-04); o ambiente com lock de versões e portas próprias (D-07); os testes unitários, a CI e o #emph[hook] (D-08); o sMAPE e o RMSE (D-09); a vista por loja e os perfis no Metabase (D-12); e os ADR de todas as decisões estruturais;
- #strong[auditoria final (10/12/2026):] a fuga de escala do Google Trends (@sec-9-fuga-gt); a codificação e o limiar fora da dobra (H-02, @sec-9-2); a robustez com os cortes de 2018, IC e duas referências sem #emph[boosting] (P-06); os falsos negativos das reviews (P-07); o modelo operacional guardado (RM9); e defeitos do código, como execuções interrompidas que ficavam «em_curso».

Estas correções mostram que a revisão funcionou também como verificação do sistema. Também mostram que nenhuma auditoria foi exaustiva: a fuga de escala do Google Trends passou por duas antes de ser encontrada.

=== Melhorias propostas
As propostas abaixo estão ordenadas por prioridade, combinando a #strong[utilidade] (quanto mudam a confiança nos resultados ou o valor do sistema) e a #strong[viabilidade] (esforço e dependência de dados ou de terceiros).

#figure(kind: table, caption: [Melhorias propostas, por prioridade])[

#align(center)[#table(
    columns: (auto, 1.3fr, 0.8fr, 0.9fr, 1.4fr),
    align: (left,left,left,left,left,),
    table.header([\#], [Melhoria], [Utilidade], [Viabilidade], [Observação],),
    table.hline(),
    [1], [#strong[Validação independente] dos modelos em dados não usados na análise exploratória], [alta: é a lacuna principal], [média: o dataset não tem um ano normal posterior a 2019], [#strong[feito em parte]: os 4 cortes de 2018, com IC (P-06), são uma validação independente parcial. Os talões vão até 2021, mas 2020--2021 é um período de pandemia (@tab-9-1): serve para estudar a reação a uma rutura, o que já se fez com o indicador de anomalia (@sec-9-1), e não para validar os modelos],
    [2], [#strong[Recriar o Metabase num ambiente isolado] e completar a validação de ponta a ponta, incluindo Docker Compose e o computador do grupo], [média], [alta: os scripts de provisionamento já existem], [#strong[feito] na auditoria de 07--08/11/2026 (@cap-8): o RM1 passou a implementado],
    [3], [#strong[Monitorização dos modelos] (RM7): comparar previsões com valores reais a cada semana e assinalar deriva], [alta em produção], [alta: as previsões e os valores reais já estão em `fact_previsao` (no atributo, só as retrospetivas)], [base para decidir retreinos],
    [4], [#strong[Recalibrar o limiar dos alertas] quando o nível das vendas muda, e compará-lo sempre com a regra sem modelo], [média], [alta], [o limiar já sai de previsões fora da dobra (H-02), mas o alerta marcou entre 11,5% e 30,0% dos produtos de cada corte de 2019; em 2018, a regra sem modelo ficou à frente no top-10%],
    [5], [#strong[Testar um momentum por par ativo] (numerador e denominador do mesmo universo)], [média], [baixa: só as origens de 2018 ficam por usar, com pouco treino], [não é uma hipótese nova: uma variante do mesmo universo foi vista na análise exploratória, nas origens de 2019 (melhor do que o momentum a 1 semana; em geral, pior a 4 e 8). Testá-la de novo nessas origens, ou nas de 2019-12-23 a 2020-02, seria escolher pelo teste],
    [6], [#strong[Agendamento e notificação de falhas] (RO7)], [alta em produção], [alta], [uma tarefa agendada ou um orquestrador simples],
    [7], [#strong[Guardar e versionar os modelos] (RM9) e #strong[cópias de segurança] (RM8)], [média], [alta], [#strong[feito em parte]: o M2 operacional já fica guardado, com SHA-256; falta versionar os outros e as cópias de segurança],
    [8], [#strong[CDC sobre o sistema real]], [alta em produção], [baixa no projeto: não há sistema vivo], [padrão já praticado nas aulas (PL04)],
    [9], [#strong[Medidas de proteção de dados] (RC8, Must parcial)], [#strong[obrigatória] antes de produção], [média: depende de avaliação jurídica], [base jurídica, retenção, direitos dos titulares; condição prévia, não opcional; para a retenção e os pedidos de eliminação há uma proposta concreta (P-03, ver abaixo)],
    [10], [#strong[Outra fonte externa] (por exemplo, Google Trends recolhido por região e período conhecidos)], [incerta: o Google Trends e as reviews deram resultado nulo], [baixa a média], [só se justificaria com uma hipótese mais específica],
    [11], [#strong[Imagens dos produtos] como fonte não estruturada], [incerta], [baixa no prazo do projeto], [fechada como «não fazer» no projeto (D-01b); o artigo do Visuelle 2.0 propõe este uso, mas não foi estudado aqui],
  )]

] <tab-9-3>
As propostas 1 a 5 aumentam a confiança nos resultados. As 6 a 9 são condições para produção. As 10 e 11 são exploratórias.

#strong[A proteção de dados não é uma melhoria opcional.] O RC8 é um requisito Must, hoje parcial (@cap-4). A sua posição na tabela reflete só a ordem de trabalho dentro do projeto académico. Para uma adoção em produção, a avaliação jurídica, a determinação e documentação da base jurídica e as medidas de proteção de dados (retenção, direitos dos titulares, controlo de acessos) são #strong[condições prévias obrigatórias], a cumprir antes de qualquer tratamento de dados reais de clientes (@cap-2).

#strong[Proposta de retenção e de eliminação (P-03).] A camada `raw` guarda uma cópia de cada extração, sem prazo. A 11/12/2026 ocupava 1~479 MB dos 2~619 MB do DW (56%), porque a recarga das reviews de 10/12/2026 lhe acrescentou uma segunda extração, e duas das maiores tabelas têm identificadores pseudónimos de pessoas: o cliente nos talões e o utilizador da Amazon nas reviews. A proposta é manter nos incrementos da `raw` só as últimas 13 semanas, as 12 de vida de cada série mais uma de margem, e seguir um procedimento escrito para apagar um cliente da origem, do DW (incluindo a `stg`, que guarda o último incremento até à carga seguinte) e da lista dos clientes anómalos. A janela, sozinha, não limita a conservação do identificador do cliente, que `dw.fact_compra` guarda sem prazo. Numa reconstrução a partir dos ficheiros, como a deste projeto (RM1), reimportar a aterragem, que é imutável, traria de volta um titular apagado; numa origem em produção, que é um sistema vivo, o titular já não estaria lá. Não foi implementada. Aplicada ao sistema académico, mudaria o que os testes e os verificadores reconciliam, que hoje é o histórico completo, e os números publicados; um procedimento de eliminação testado só numa base temporária não teria esse efeito, mas não coube no prazo do projeto. Os prazos de conservação são uma decisão da organização e da sua base jurídica, que o projeto não avalia.

=== Revisão retrospetiva
As ações corretivas responderam a falhas concretas. Esta revisão pergunta outra coisa: que práticas o grupo mudaria num projeto semelhante, à luz do que este relatório mostra (@tab-9-retrospetiva). As duas primeiras colunas descrevem factos, com a remissão para a evidência. A terceira é o juízo do grupo, não um resultado: não se testou o que mudaria se estas práticas fossem seguidas desde o início.

#figure(kind: table, caption: [Revisão retrospetiva: prática, evidência e o que o grupo mudaria])[

#align(center)[#table(
    columns: (0.8fr, 1.6fr, 1.2fr),
    align: (left,left,left,),
    table.header([Prática ou decisão], [O que a evidência mostrou], [O que o grupo mudaria],),
    table.hline(),
    [Registo das decisões (ADR)], [os ADR-0001 a ADR-0018 e o ADR-0023 foram escritos depois de as decisões estarem tomadas; o registo da altura tinha a decisão e a justificação, mas não as alternativas, que foram reconstruídas depois (@sec-8-1, @sec-8-2)], [escrever o ADR, com as alternativas comparadas, no momento da decisão, como se fez nos ADR-0019 e ADR-0020, decididos antes de implementar],
    [Exploração e avaliação nas mesmas origens], [os sinais, a janela D+14 e os modelos foram escolhidos com as origens de 2019 usadas na avaliação, e a janela depois de se ver que 7 dias não davam ganho; a validação com os cortes de 2018 só veio com a auditoria final (@sec-9-1, @sec-7-robustez)], [antes de explorar, reservar os cortes da avaliação final e registar a regra de leitura, como se fez no fim com a P-06],
    [Testes anti-fuga por perturbação], [alteram os valores futuros e não apanharam a fuga de escala do Google Trends, que já vinha nos dados de origem e passou por duas auditorias (@sec-9-fuga-gt)], [comparar, desde o início, cada variável com a que se obteria só com a informação disponível na data da previsão, como fazem os testes do ADR-0021],
    [Dívida metodológica conhecida], [o limiar do alerta saía de previsões dentro da amostra; a dívida (H-02) estava identificada desde a auditoria inicial, de 07--08/11, e só foi corrigida a 10/12; a correção, que juntou a codificação dos atributos (ML-10), baixou a precisão dos alertas de 37,5% para 33,1% (@sec-9-2)], [corrigir uma dívida que afeta os resultados antes de tirar conclusões deles, mesmo que os piore],
    [Reprodução e auditorias dentro do projeto], [as duas reproduções a partir de bases vazias, de 31/10 e de 07--08/11, foram feitas pelo próprio projeto e antes do MongoDB e dos micro-lotes; a reexecução de 10/12 usou o DW principal; as três auditorias foram feitas com IA, a pedido do grupo, e nenhuma por uma entidade externa (@sec-9-2, @sec-8-6, @sec-3-2)], [repetir a reprodução de raiz depois de cada fase que muda a arquitetura e pedir uma reprodução e uma revisão a alguém de fora do projeto, noutra máquina],
    [Números do relatório escritos à mão], [a folha dos testes e o inventário do repositório, mantidos à mão e parados a 31/10, ficaram desatualizados com as Fases 9 e 10 (Anexos #ref(<anexo-e>, supplement: none) e #ref(<anexo-i>, supplement: none)); a verificação final de 11/12 ainda encontrou no @cap-8 contagens de testes que já não batiam com a recolha do pytest (achados D06-03 e D06-04)], [gerar do código ou de consultas guardadas, desde o início, os números que mudam com o sistema, como se passou a fazer nos Anexos #ref(<anexo-e>, supplement: none), #ref(<anexo-g>, supplement: none) e #ref(<anexo-i>, supplement: none) e na #ref(<tab-8-5>)],
    [Relatório de vendas fora dos modelos (C1)], [custou desempenho ao M0: na versão de 31/10, a WAPE passou de 0,449 na análise exploratória para 0,482, sobretudo por perder o preço (@tab-9-1)], [nada: o relatório é um subconjunto selecionado, e usá-lo arriscava uma fuga de informação; a validade continua acima do desempenho aparente (ADR-0009)],
  )]

] <tab-9-retrospetiva>
Em cinco das seis práticas com mudança, o que o grupo mudaria acabou por ser feito no projeto, mas tarde, a partir das auditorias: o problema foi sobretudo o momento. A exceção é a verificação de fora do projeto: a reprodução não se repetiu depois das Fases 9 e 10, e nem ela nem as auditorias foram feitas por alguém de fora; a reprodução por outra pessoa fica entre o que falta para produção (@cap-10).

== Comparação com trabalhos de referência
<sec-9-5>
=== Projeto de referência do ano anterior
O material disponível do projeto de referência do ano anterior (Grupo de trabalho NextByte, s.d.), relatório e repositório, foi analisado no início do trabalho (notas de 30/10/2026). As observações da @tab-9-4 vêm dessas notas e referem-se #strong[apenas aos ficheiros e às secções inspecionados]. Não são uma avaliação de todo o projeto.

#figure(kind: table, caption: [Observações sobre o material inspecionado do projeto de referência e resposta deste trabalho])[

#align(center)[#table(
    columns: (1.2fr, 1.2fr, 0.9fr),
    align: (left,left,left,),
    table.header([Observação no material inspecionado], [Resposta neste trabalho], [Limite da resposta],),
    table.hline(),
    [Diferenças entre relatório e código em pontos concretos: o relatório indica VADER/NRClex e o código usa TextBlob; a tabela de histórico da dimensão Cliente (SCD tipo 4) está no esquema, mas não é povoada], [cada capítulo foi revisto contra o código e as bases; três auditorias internas encontraram e corrigiram descrições imprecisas (por exemplo, I72)], [a verificação foi feita no próprio projeto, não por terceiros],
    [O relatório descreve zonas de estágio, conciliação, uma tabela de controlo de execução e execução paralela; no código inspecionado, o tratamento é feito em memória e de forma sequencial], [esquema `ctl`, camadas `raw`/`stg`, quarentena, #emph[watermarks] e reconciliação implementados e testados], [o ETL dos factos internos também transforma em memória (@tab-1-4)],
    [Repositório inspecionado não reproduzível: `popular.sql` é um #emph[placeholder], o extrator procura um ficheiro inexistente, o CSV incluído tem só 3 linhas com dados, e faltam o esquema do DW e os dados de origem das #emph[reviews]], [criação por scripts e dashboards como código; o sistema foi reproduzido a partir de bases vazias, incluindo o Metabase num ambiente isolado; as reviews deste trabalho vêm dos ficheiros oficiais, com manifesto SHA-256], [as reproduções foram feitas pelo próprio projeto, não por terceiros],
    [Exceções ignoradas sem registo nos filtros do código inspecionado], [falhas registadas em `ctl.erro`, incluindo as interrupções; recusas explícitas de estados inconsistentes], [---],
  )]

] <tab-9-4>
O projeto de referência tinha um âmbito diferente (análise descritiva e de sentimento), por isso a comparação vale só para a engenharia do sistema, não para os resultados.

=== Resultados publicados do Visuelle 2.0 (decisão D-13)
O artigo do Visuelle 2.0 (Skenderi et al., 2022) publica resultados de previsão das vendas de produtos novos com um protocolo próprio, o SO-fore. No SO-fore 2-10, por exemplo, observam-se 2 semanas de vendas de cada produto e preveem-se as 10 seguintes, sobre as séries produto × loja do relatório de vendas e com as partições de treino e de teste dos autores (os ficheiros `stfore`). A deteção precoce deste trabalho tem uma estrutura parecida (14 dias observados e 70 previstos), mas os números não são comparáveis:

- #strong[fonte:] aqui, o alvo são os talões dos clientes fidelizados; o relatório de vendas fica fora dos modelos, porque é um subconjunto selecionado (C1);
- #strong[grão:] aqui, o alvo é o produto em todas as lojas, e não a série produto × loja; a previsão por atributo é outra tarefa, sem equivalente no artigo;
- #strong[divisão:] aqui, cortes trimestrais de 2019, com o lançamento estimado pela 1.ª reposição + 7 dias; no artigo, as partições fixas dos autores;
- #strong[informação:] aqui não entram o preço nem o `release_date`, que só existem para o subconjunto do relatório (C1).

Uma WAPE calculada sobre outra fonte, outro grão e outros produtos de teste mede outra coisa. Pô-la ao lado da do artigo sugeria uma comparação que não existe.

A decisão D-13 foi #strong[não replicar] o protocolo. Replicá-lo exigiria importar as partições `stfore`, que ficaram fora do sistema (D8), e usar o relatório de vendas como alvo, contra a regra C1. Seria uma experiência de referência à parte, com essa ressalva escrita. O grupo preferiu dar esse tempo à correção dos seus próprios resultados (@sec-8-5) e à defesa. Fica uma pergunta em aberto: a que distância está o M2 dos modelos do artigo, no mesmo protocolo. O mesmo cuidado vale para o GTM-Transformer (Skenderi et al., 2024), do mesmo grupo de autores, que o artigo do Visuelle 2.0 cita como prova da utilidade do Google Trends: só a direção do efeito se compara com este trabalho, pelas razões da D-13 (@sec-7-6).
