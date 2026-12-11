// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap9_analise_critica.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Análise Crítica e Propostas de Melhoria
<cap-9>
Este capítulo avalia o que o sistema conseguiu e o que não conseguiu, e porquê. Não resume as funcionalidades, que estão descritas nos Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-8>, supplement: none).

Distinguem-se quatro tipos de limitação:

- #strong[dos dados:] o que o Visuelle 2.0 não contém ou contém de forma parcial;
- #strong[metodológicas:] escolhas de definição e de avaliação que condicionam a leitura dos resultados;
- #strong[técnicas:] propriedades da implementação;
- #strong[funcionalidades não implementadas:] o que um sistema em produção teria e o protótipo não tem.

As melhorias propostas em 9.4 #strong[não foram implementadas nem testadas]. São hipóteses de trabalho, não resultados.

== Resultados: o que funciona e o que não funciona
<sec-9-1>
=== Resultados positivos
- #strong[Os talões dos primeiros 14 dias melhoram a deteção precoce por produto.] O M2 melhora o modelo só com informação de lançamento (M0) nas três métricas e nos 4 cortes de 2019: WAPE 0,482 → 0,412; Spearman 0,56 → 0,66; precisão no top-10% 0,39 → 0,53 (#ref(<cap-7>)). É o resultado mais consistente do trabalho.
- #strong[O momentum dos talões melhora o sazonal ingénuo a 1 semana] em 2019, nos três tipos de atributo (categoria +12%, cor +6%, tecido +5%, com o intervalo do tecido a tocar o 0).
- #strong[O indicador de anomalia reage a uma rutura real.] Em março de 2020, numa base temporária, sinalizou queda anómala em 8 de 8 cores na semana do confinamento.
- #strong[A cadeia de dados é fiável.] A reconciliação CSV → origem → DW, o recálculo dos indicadores e das métricas com scripts independentes da lógica de implementação (auditoria interna, a1--a6) e a reprodução de ponta a ponta da cadeia de dados e análise deram resultados iguais (#ref(<cap-8>)).

=== Resultados negativos ou fracos
- #strong[O Google Trends não ajudou.] Não melhorou a deteção nem a previsão de forma consistente; na previsão por atributo, piorou o sazonal ingénuo em 8 de 9 casos (9.2.2).
- #strong[O ETS foi pior do que o sazonal ingénuo a 4 e 8 semanas] em todos os tipos, e só se aplica a parte dos termos (ver #ref(<cap-7>)).
- #strong[O sazonal ingénuo com constante nunca melhorou o puro:] o nível estimado num ano não se transfere para o seguinte.
- #strong[A previsão a 8 semanas não acrescenta valor claro.] Fora da categoria, nenhum modelo supera de forma clara o sazonal ingénuo a esse horizonte.
- #strong[Os alertas operacionais acertam pouco em termos absolutos.] A precisão dos alertas de aceleração do M2 foi de 37,5%, contra 10% ao acaso: é um sinal útil para priorizar, mas quase dois em cada três produtos sinalizados não ficaram no top-10% real. O limiar vem das previsões do treino, e as coortes de 2019 venderam mais do que o histórico. Por isso, o alerta marcou entre 11% e 28% dos produtos de cada corte, em vez de 10%. O limiar não está calibrado para mudanças de nível.

=== O resultado que mais condiciona as conclusões
Os ganhos de 2019 #strong[não são uma validação independente]. Os sinais (momentum, aceleração), a janela D+14, a referência e o conjunto de modelos foram escolhidos na análise exploratória com essas mesmas origens. A janela D+14 foi escolhida depois de se ver, nos mesmos cortes, que 7 dias não davam ganho.

O único período fora da análise exploratória (origens de 2019-12-23 a 2020-02) foi #strong[desfavorável]: o momentum foi pior do que o sazonal ingénuo a 1 e 4 semanas nos três tipos (por exemplo, −0,077 na categoria e −0,211 no tecido a 1 semana). Esse período é curto (8 origens a 1 semana; 1 a 8 semanas) e inclui o Natal e os saldos, semanas atípicas. Por isso não refuta o resultado de 2019, mas também não o confirma.

A conclusão honesta é esta: #strong[o sistema mostra que os talões recentes têm informação útil sobre a procura de curto prazo, mas não demonstra que essa vantagem se mantém em dados novos.]

== Limitações
<sec-9-2>
=== 9.2.1 Limitações dos dados
<sec-9-2-1>
#figure(kind: table, caption: [Limitações dos dados])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Limitação], [Efeito nos resultados],),
    table.hline(),
    [#strong[Os talões cobrem só clientes fidelizados]], [as tendências medem a procura dos clientes com cartão e não o total da empresa. Nas mesmas semanas e nos mesmos 106 850 pares produto × loja do relatório de vendas, as unidades dos talões, sem os 3 clientes anómalos (Q05), correspondem a #strong[82,6%] das unidades válidas reportadas (1 323 817 em 1 602 091), como no #ref(<cap-5>). Com esses clientes, o valor seria 84,4%. É uma razão entre duas fontes parciais em pares e semanas comparáveis; #strong[não] é a cobertura das vendas totais da empresa pelos talões, que é desconhecida. Se o comportamento destes clientes diferir dos restantes, as tendências podem estar enviesadas, e não há forma de o verificar com estes dados],
    [#strong[O relatório de vendas é um subconjunto selecionado]], [cobre cerca de 28% dos pares abastecidos, e a seleção pode depender do próprio desempenho. Por isso, não entra nos modelos (C1), e o preço e a data de lançamento oficial (`release_date`), que só existem para esses pares, também não. Esta regra protege contra a fuga de informação, mas custou desempenho ao M0 (WAPE 0,449 → 0,482 face à análise exploratória)],
    [#strong[Sem preços absolutos nem custos]], [não é possível medir o valor económico das previsões (#ref(<cap-2>))],
    [#strong[Lojas sem atributos]], [não há análise por região ou tipo de loja],
    [#strong[Pouco histórico]], [só 2019 tem um ano anterior completo; o #emph[z]-score só existe a partir de junho de 2018; o ETS exige 104 semanas contíguas],
    [#strong[Sem lançamentos depois de dezembro de 2019]], [a deteção precoce não tem coortes novas para avaliar, nem alertas atuais],
    [#strong[Google Trends relativo, de região e data de recolha desconhecidas, até 2019-12-16]], [é um índice por termo (0--100), não um volume; alguns termos são ambíguos; não há dados para 2020],
    [#strong[Só dados estruturados]], [imagens e dados não estruturados ficaram fora (D9); a meteorologia foi testada na análise exploratória sem ganho (D10)],
  )]

] <tab-9-1>
=== 9.2.2 Limitações metodológicas
<sec-9-2-2>
#strong[Avaliação não independente.] Já discutida em 9.1. É a limitação metodológica principal. Os intervalos de confiança por #emph[bootstrap] em blocos também são aproximados: não captam toda a dependência entre termos do mesmo tipo.

#strong[Par ativo aproximado (C2, I51).] Um par produto × loja é considerado ativo durante 12 semanas a partir da 1.ª reposição + 7 dias. Esta janela é o denominador das intensidades e cobre só cerca de 70% das unidades dos talões. O resto corresponde a vendas tardias ou a pares nunca repostos. A intensidade mostrou-se robusta a definições alternativas (correlação com a base ≥ 0,84), mas continua a ser uma aproximação, não uma medida observada.

#strong[Data de lançamento aproximada (I52).] O lançamento de cada produto é estimado como a 1.ª reposição + 7 dias, a primeira data em que o lançamento é observável na informação semanal. Ao nível do produto, a regra coincide com o `release_date` do relatório em só 30% dos casos (+0 dias coincide em 55%), embora as duas regras fiquem parecidas a ±7 dias (90% e 86%). A variante +0 foi avaliada nos mesmos cortes de 2019, como sensibilidade, e não serviu para decidir. Um erro de uma semana no lançamento desloca a janela D+14 e, com ela, as variáveis da deteção precoce.

#strong[Momentum com numerador e denominador de universos diferentes (I72).] O numerador soma os talões de #strong[todos] os pares do atributo; o denominador conta só os pares #strong[ativos]. Quando há muitas vendas fora da janela ativa (por exemplo, em saldos de fim de estação), o momentum pode subir sem que a procura por par ativo tenha subido. A definição foi mantida por ser a da análise exploratória e estar verificada, mas é uma fragilidade. Pode ajudar a explicar o mau resultado no período de Natal e saldos, embora isso não tenha sido testado.

#strong[Horizontes de previsão.] Na convenção usada (I60), a origem #emph[t] é uma segunda-feira, a última semana observada começa em #emph[t] − 7 e #emph[h] = 1 é a semana que começa em #emph[t] + 7. #strong[A semana em curso não é prevista.] Para um planeador, o horizonte útil mais curto é, por isso, de 1 a 2 semanas. O ganho do momentum concentra-se nesse horizonte e desaparece a 4 semanas na cor e no tecido, o que limita o seu uso a decisões de reposição de muito curto prazo.

#strong[Escala da avaliação.] O MAE é calculado em log(intensidade + 0,05), ou seja, mede diferenças na escala logarítmica. Para erros pequenos, essas diferenças aproximam diferenças proporcionais, mas não correspondem diretamente a um erro percentual, e a constante 0,05 altera a relação quando a intensidade é baixa. O WAPE e o viés na escala da intensidade vêm de uma previsão mediana retransformada, sem correção de viés.

#strong[Google Trends: um resultado negativo que não se consegue explicar.] O efeito nulo confirma a análise exploratória, incluindo os testes placebo. Mas não foi possível separar as causas possíveis: índice relativo, região e data de recolha desconhecidas, termos ambíguos, ou simplesmente ausência de relação entre pesquisa e compra neste retalhista. A integração cumpriu o requisito de uma fonte de natureza distinta; o seu valor analítico não foi demonstrado.

=== 9.2.3 Limitações técnicas
<sec-9-2-3>
- #strong[Carga incremental simulada.] A carga incremental funciona por data de referência e #emph[watermarks] sobre ficheiros históricos. Não lê alterações de um sistema vivo e não trata apagamentos nem correções retroativas na origem. Não há CDC (#ref(<cap-6>)).
- #strong[Um único computador e credenciais predefinidas.] As duas bases e o Metabase correm na mesma máquina, com as portas ligadas só ao próprio computador. A execução local limita a exposição, mas as credenciais predefinidas não são uma prática de segurança adequada para produção e teriam de ser revistas antes de qualquer disponibilização a terceiros.
- #strong[Metadados do Metabase no servidor do DW.] Uma falha nesse servidor afeta os dados e a configuração dos dashboards ao mesmo tempo (RM8).
- #strong[Modelos não guardados.] Os modelos são retreinados em cada execução. São determinísticos, mas não há artefactos versionados para auditar uma previsão antiga com o modelo exato que a produziu (RM9).
- #strong[Diferença numérica entre plataformas.] O ETS difere na 3.ª casa decimal entre Windows e Linux. Não muda conclusões, mas mostra que a reprodução bit a bit depende da plataforma.
- #strong[Testes demorados.] A bateria rápida demora cerca de 20 minutos no computador do grupo, o que desincentiva a sua execução frequente.
- #strong[Limitações cosméticas conhecidas] do Metabase v0.58 (gráficos de barras com \"Outros\", B4).

=== 9.2.4 Funcionalidades não implementadas
<sec-9-2-4>
Os requisitos não implementados têm todos prioridade Could e só fazem sentido em produção (#ref(<cap-4>)):

- #strong[agendamento] das cargas e das análises semanais, com notificação de falhas (RO7);
- #strong[monitorização] do desempenho dos modelos e decisão de retreinos (RM7);
- #strong[cópias de segurança] e servidor próprio para os metadados do Metabase (RM8);
- #strong[versionamento] dos modelos treinados (RM9).

Parcialmente implementado:

- #strong[proteção de dados (RC8):] base jurídica, retenção e direitos dos titulares não tratados (#ref(<cap-2>)).

As contas por utilizador de negócio (RO8) deixaram de ser parciais com a decisão D-12 (10/11/2026). Cada perfil tem um grupo e uma conta de demonstração, que só leem os seus dashboards. Continuam a ser contas de demonstração, com uma palavra-passe comum de desenvolvimento, e não contas reais com autenticação da organização.

=== 9.2.5 Limitações da validação
<sec-9-2-5>
- #strong[Validação de ponta a ponta feita dentro do projeto.] O sistema foi reproduzido duas vezes a partir de bases vazias:

  - a cadeia de dados e análise, em Linux, a 31/10;
  - o sistema completo, com Docker Compose e o Metabase, num clone limpo em Windows, na auditoria de 07--08/11.

  As duas reproduções foram feitas pelo próprio projeto, com apoio de IA, e não noutra máquina por outra pessoa.

- #strong[Testes destrutivos e completos só em bases isoladas.] Os 2 testes `lento` e os 5 `completo` correram no ambiente de desenvolvimento e na auditoria, nunca sobre as bases principais do grupo, por desenho.

- #strong[Auditoria interna.] A auditoria técnica foi feita no próprio projeto, com apoio de IA, e não por uma entidade externa.

- #strong[Sem utilizadores reais.] Os dashboards nunca foram usados por quem toma decisões. A sua utilidade, a clareza dos avisos e a carga de trabalho criada pelos alertas não foram avaliadas.

== Do protótipo a uma implementação empresarial
<sec-9-3>
#figure(kind: table, caption: [Protótipo académico e implementação empresarial])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Aspeto], [Protótipo], [Implementação empresarial (proposta, não testada)],),
    table.hline(),
    [Fontes], [ficheiros históricos, carga simulada], [ligação ao sistema de vendas, com CDC (por exemplo, auditoria por #emph[trigger], como na PL04) ou extração incremental pelo sistema de origem],
    [Vendas], [só talões de clientes fidelizados], [vendas totais por loja, com os fidelizados como segmento],
    [Frequência], [execução manual por data de referência], [carga diária ou semanal agendada, com alertas de falha],
    [Modelos], [retreinados em cada execução; avaliados em 2019], [avaliação contínua em dados novos, monitorização da deriva e retreino decidido por regra],
    [Alertas], [limiar fixo pelo treino], [limiar recalibrado periodicamente e avaliado com os gestores],
    [Infraestrutura], [um computador, credenciais predefinidas], [servidores separados, gestão de credenciais, cópias de segurança, ambiente de testes],
    [Utilizadores], [nenhum], [perfis com acessos distintos e formação; período em paralelo com o processo atual],
    [Proteção de dados], [controlos técnicos de acesso], [base jurídica, retenção e direitos dos titulares documentados],
  )]

] <tab-9-2>
A diferença mais importante não é técnica. O protótipo nunca foi avaliado com decisões reais. Uma implementação empresarial teria de medir se as reposições decididas com o sistema são melhores do que as decididas sem ele, o que exige custos, margens e um período de teste (#ref(<cap-2>)).

== Ações corretivas e propostas de melhoria
<sec-9-4>
=== Ações corretivas já feitas
Durante o projeto, várias falhas foram encontradas e corrigidas antes da entrega:

- #strong[auditoria da Fase 8:] apresentação das duas métricas de precisão (M1), partilha pública do Metabase desligada (M2), ressalva de validade no dashboard 2 (M3), grupos sem SQL nativo (B2), portas só em `127.0.0.1` (B3), descrição do momentum corrigida sem alterar cálculos (B1, I72) e documentação desatualizada assinalada (B5, B6);
- #strong[carga inicial retomável (I75):] encontrada na revisão do #ref(<cap-6>)\; a auditoria não a tinha coberto;
- #strong[fugas de informação da análise exploratória corrigidas na implementação:] Google Trends só com semanas terminadas (I54) e termos avaliados escolhidos sem informação futura (I61).

Estas correções mostram que a revisão dos capítulos funcionou também como verificação do sistema. Também mostram que a auditoria não foi exaustiva.

=== Melhorias propostas
As propostas abaixo estão ordenadas por prioridade, combinando a #strong[utilidade] (quanto mudam a confiança nos resultados ou o valor do sistema) e a #strong[viabilidade] (esforço e dependência de dados ou de terceiros). Nenhuma foi implementada nem testada.

#figure(kind: table, caption: [Melhorias propostas, por prioridade])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([\#], [Melhoria], [Utilidade], [Viabilidade], [Observação],),
    table.hline(),
    [1], [#strong[Validação independente] dos modelos em dados não usados na análise exploratória], [alta: é a lacuna principal], [média: o dataset não tem um ano normal posterior a 2019], [os talões vão até 2021, mas 2020--2021 é um período de pandemia; poderia servir como teste de robustez, não como validação em condições normais],
    [2], [#strong[Recriar o Metabase num ambiente isolado] e completar a validação de ponta a ponta, incluindo Docker Compose e o computador do grupo], [média], [alta: os scripts de provisionamento já existem], [#strong[feito] na auditoria de 07--08/11/2026 (#ref(<cap-8>)): o RM1 passou a implementado],
    [3], [#strong[Monitorização dos modelos] (RM7): comparar previsões com valores reais a cada semana e assinalar deriva], [alta em produção], [alta: as previsões e os valores reais já estão em `fact_previsao`], [base para decidir retreinos],
    [4], [#strong[Recalibrar o limiar dos alertas] quando o nível das vendas muda], [média], [alta], [atacaria a sobre-sinalização observada em 2019],
    [5], [#strong[Testar um momentum por par ativo] (numerador e denominador do mesmo universo)], [média], [alta], [é uma hipótese nova; teria de ser avaliada em dados independentes, para não repetir a escolha pelo teste],
    [6], [#strong[Agendamento e notificação de falhas] (RO7)], [alta em produção], [alta], [uma tarefa agendada ou um orquestrador simples],
    [7], [#strong[Guardar e versionar os modelos] (RM9) e #strong[cópias de segurança] (RM8)], [média], [alta], [rastreabilidade e recuperação],
    [8], [#strong[CDC sobre o sistema real]], [alta em produção], [baixa no projeto: não há sistema vivo], [padrão já praticado nas aulas (PL04)],
    [9], [#strong[Medidas de proteção de dados] (RC8, Must parcial)], [#strong[obrigatória] antes de produção], [média: depende de avaliação jurídica], [base jurídica, retenção, direitos dos titulares; condição prévia, não opcional (ver abaixo)],
    [10], [#strong[Outra fonte externa] (por exemplo, Google Trends recolhido por região e período conhecidos)], [incerta: o resultado atual foi nulo], [baixa a média], [só se justificaria com uma hipótese mais específica],
    [11], [#strong[Imagens dos produtos] como fonte não estruturada], [incerta], [baixa no prazo do projeto], [o artigo do Visuelle 2.0 propõe este uso, mas não foi estudado aqui],
  )]

] <tab-9-3>
As propostas 1 a 5 aumentam a confiança nos resultados. As 6 a 9 são condições para produção. As 10 e 11 são exploratórias.

#strong[A proteção de dados não é uma melhoria opcional.] O RC8 é um requisito Must, hoje parcial (#ref(<cap-4>)). A sua posição na tabela reflete só a ordem de trabalho dentro do projeto académico. Para uma adoção em produção, a avaliação jurídica, a determinação e documentação da base jurídica e as medidas de proteção de dados (retenção, direitos dos titulares, controlo de acessos) são #strong[condições prévias obrigatórias], a cumprir antes de qualquer tratamento de dados reais de clientes (#ref(<cap-2>)).

== Comparação com o projeto de referência do ano anterior
<sec-9-5>
O material disponível do projeto de referência do ano anterior (Grupo de trabalho NextByte, s.d.), relatório e repositório, foi analisado no início do trabalho (notas de 30/10/2026). As observações da #ref(<tab-9-4>) vêm dessas notas e referem-se #strong[apenas aos ficheiros e às secções inspecionados]. Não são uma avaliação de todo o projeto.

#figure(kind: table, caption: [Observações sobre o material inspecionado do projeto de referência e resposta deste trabalho])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Observação no material inspecionado], [Resposta neste trabalho], [Limite da resposta],),
    table.hline(),
    [Diferenças entre relatório e código em pontos concretos: o relatório indica VADER/NRClex e o código usa TextBlob; a tabela de histórico da dimensão Cliente (SCD tipo 4) está no esquema, mas não é povoada], [cada capítulo foi revisto contra o código e as bases; a auditoria e a revisão encontraram e corrigiram descrições imprecisas (por exemplo, I72)], [a verificação foi feita no próprio projeto, não por terceiros],
    [O relatório descreve zonas de estágio, conciliação, uma tabela de controlo de execução e execução paralela; no código inspecionado, o tratamento é feito em memória e de forma sequencial], [esquema `ctl`, camadas `raw`/`stg`, quarentena, #emph[watermarks] e reconciliação implementados e testados], [---],
    [Repositório inspecionado não reproduzível: `popular.sql` é um #emph[placeholder], o extrator procura um ficheiro inexistente, o CSV incluído tem só 3 linhas com dados, e faltam o esquema do DW e os dados de origem das #emph[reviews]], [criação por scripts, dashboards como código; cadeia de dados e análise reproduzida a partir de bases vazias], [o Metabase não foi recriado num ambiente isolado],
    [Exceções ignoradas sem registo nos filtros do código inspecionado], [falhas registadas em `ctl.erro`\; recusas explícitas de estados inconsistentes], [---],
  )]

] <tab-9-4>
O projeto de referência tinha um âmbito diferente (análise descritiva e de sentimento), por isso a comparação vale só para a engenharia do sistema, não para os resultados.
