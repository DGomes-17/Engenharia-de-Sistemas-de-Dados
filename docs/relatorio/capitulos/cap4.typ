// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap4_requisitos.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *
// Código em linha: o hífen que abre uma opção («-m», «--registar») não fica sozinho no fim da linha.
#show raw.where(block: false): it => { show regex("(^|\s)--?\w"): m => m.text.replace("-", "-\u{2060}"); it }

= Levantamento de Requisitos e Perfis de Utilização
<cap-4>
Este capítulo apresenta:

- o plano de levantamento de requisitos, para o sistema e para cada processo (4.1);
- o método efetivamente seguido e a ligação às técnicas das aulas práticas (4.2);
- os perfis de utilização (4.3);
- os requisitos de suporte à decisão, RSD (4.4);
- os requisitos operacionais (RO), de controlo (RC) e de manutenção (RM) (4.5);
- os requisitos por processo (4.6);
- as matrizes perfil × processo e perfil × requisito (4.7);
- as áreas operacionais da ZAZA (4.8);
- a integração do sistema no sistema de informação da ZAZA (4.9);
- a rastreabilidade entre requisitos, implementação e testes (4.10).

== Plano de levantamento de requisitos
<sec-4-1>
O enunciado pede um plano de levantamento de requisitos para o sistema e para cada processo de manipulação de dados. Esta secção descreve esse plano tal como seria executado na ZAZA, com acesso às pessoas de cada perfil de utilização (4.3). O plano segue o ciclo de vida de um sistema de #emph[data warehouse] e #emph[business intelligence] descrito por Kimball e Ross (2013): os requisitos partem das decisões de negócio de cada perfil e só depois se traduzem em fontes, processos, indicadores e dashboards. A #ref(<sec-4-2>) explica como o plano foi executado neste trabalho, sem acesso a uma empresa real.

=== Plano para o sistema
O plano tem seis etapas. As cinco primeiras ocupam cerca de oito semanas, antes da construção; a última acompanha o projeto até ao fim.

#figure(kind: table, caption: [Plano de levantamento de requisitos do sistema])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Etapa], [Objetivo], [Técnica], [Participantes], [Artefactos], [Calendário indicativo],),
    table.hline(),
    [1. Preparação e análise documental], [conhecer o negócio e as fontes antes de falar com as pessoas], [análise de documentos (estrutura da organização, relatórios de vendas, procedimentos de reposição e de campanhas); exploração de amostras das fontes], [equipa do projeto; engenheiro e cientista de dados], [inventário das fontes (formato, volume, qualidade); glossário inicial; guiões das entrevistas], [semanas 1--2],
    [2. Entrevistas por perfil], [identificar as decisões de cada perfil, a informação de que precisa, a frequência e a antecedência], [entrevistas semiestruturadas de 45--60 minutos, com uma ou duas pessoas por perfil e um guião comum], [os sete perfis da #ref(<tab-4-3>)], [notas validadas pelos entrevistados; necessidades por perfil], [semanas 2--4],
    [3. Consolidação e priorização], [transformar as necessidades em requisitos (RSD, RO, RC, RM) e priorizá-los], [#emph[workshop] de priorização MoSCoW, que cruza o valor para o negócio com a viabilidade com os dados disponíveis], [direção; um representante de cada perfil de negócio; engenheiro e cientista de dados], [documento de requisitos (versão 1), com identificador, prioridade e critério de aceitação; matrizes perfil × processo e perfil × requisito], [semana 5],
    [4. Prototipagem e validação], [confirmar, antes de construir, que os indicadores respondem às decisões], [protótipos dos dashboards com dados reais, um por RSD, revistos em sessões curtas com cada perfil], [perfis de negócio; analista de BI], [protótipos aceites; requisitos corrigidos], [semanas 6--7],
    [5. Formalização e aprovação], [fixar a base de trabalho], [revisão do documento de requisitos e aprovação pela direção], [direção; responsável do projeto], [documento de requisitos aprovado (linha de base); matriz de rastreabilidade inicial (requisito → componente → teste)], [semana 8],
    [6. Gestão de alterações], [manter os requisitos atualizados durante o projeto], [pedidos de alteração registados, com avaliação do impacto e aprovação; revisão em cada entrega], [responsável do projeto; perfis afetados], [registo de alterações; rastreabilidade atualizada], [contínua],
  )]

] <tab-4-1>
=== Plano por processo
Os processos são os da #ref(<tab-3-6>) (#ref(<cap-3>)). Para cada um, o plano indica onde se procuram os requisitos, com que técnica e com quem, que perguntas têm de ter resposta e como se sabe que o levantamento está completo.

#figure(kind: table, caption: [Plano de levantamento de requisitos por processo])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Processo], [Fontes de requisitos e técnicas], [Perfis envolvidos], [Perguntas-chave], [Artefacto], [Critério de aceitação],),
    table.hline(),
    [Angariação], [sistemas de origem (vendas, fidelização, reposições) e fontes externas; contratos e condições de uso; inventário e análise de amostras; entrevistas com os responsáveis de cada sistema], [engenheiro de dados; responsáveis dos sistemas de origem; responsável pela proteção de dados], [que fontes existem, com que formato, volume e frequência? São estruturadas, semiestruturadas ou não estruturadas? Que dados pessoais contêm e com que base legal? Que condições de uso têm as fontes externas?], [catálogo de fontes (dono, formato, tipo, volume, frequência, condições de uso)], [cada fonte com dono e condições de uso registados e uma amostra analisada],
    [Integração], [estrutura dos sistemas de origem; calendário de fecho das semanas; necessidades de atualização de cada perfil; entrevistas técnicas e reunião com o planeamento], [engenheiro de dados; planeamento e reposição; responsáveis dos sistemas de origem], [com que frequência e atraso os dados têm de estar disponíveis? Como se identificam as linhas novas ou alteradas? O que acontece quando uma carga falha?], [acordo de integração por fonte (chaves, frequência, regra incremental, tratamento de falhas)], [acordo aceite por fonte; testes de reconciliação e de repetição da carga definidos],
    [Transformação], [regras de negócio conhecidas pelos utilizadores; definições dos indicadores; #emph[workshops] com exemplos de dados reais e casos-limite (unidades negativas, duplicados, devoluções)], [engenheiro de dados; gestor de categoria; cientista de dados; analista de BI], [o que é um valor inválido para o negócio e como se trata? Como se definem semana, lançamento e produto ativo? Que medidas nunca se podem somar?], [catálogo de regras de qualidade e de transformação; glossário de indicadores], [cada regra com exemplo, ação (corrigir, rejeitar ou pôr em quarentena) e teste],
    [Análise], [decisões a apoiar, horizontes e custo dos erros; entrevistas com os perfis de negócio; revisão de casos passados com os gestores; sessão de desenho da avaliação com o cientista de dados], [gestor de categoria; planeamento e reposição; cientista de dados; direção], [que decisão muda com uma previsão ou um alerta, e com que antecedência? Que erro é aceitável? Quantos alertas por semana se conseguem tratar?], [especificação de cada modelo (alvo, horizonte, métrica, referência a bater, limiar de alerta)], [métrica e referência acordadas antes de treinar; validação temporal sem informação futura],
    [Visualização], [rotinas de consulta de cada perfil; permissões; protótipos testados com tarefas reais e observação dos utilizadores], [todos os perfis de negócio; analista de BI], [que pergunta responde cada dashboard? Com que frequência é consultado? Quem pode ver o quê?], [protótipo aceite por RSD; matriz de acessos], [cada RSD com um dashboard aceite pelo perfil principal e acessos definidos],
  )]

] <tab-4-2>
#strong[Ligação ao resto do capítulo.] Os artefactos do plano correspondem às secções seguintes: as necessidades por perfil, à #ref(<tab-4-3>), com a frequência e a antecedência de cada decisão nos cenários da #ref(<tab-1-5>)\; o documento de requisitos, às Tabelas #ref(<tab-4-4>, supplement: none) a #ref(<tab-4-8>, supplement: none)\; as matrizes, às Tabelas #ref(<tab-4-9>, supplement: none) e #ref(<tab-4-10>, supplement: none)\; o catálogo de fontes, às Tabelas #ref(<tab-5-1>, supplement: none) e #ref(<tab-5-classificacao>, supplement: none), com as condições de uso na #ref(<sec-2-4>)\; os acordos de integração (carga incremental, idempotência e tratamento de falhas), às secções #ref(<sec-6-2>, supplement: none) e #ref(<sec-6-7>, supplement: none)\; o sistema dono de cada fonte no cenário e os modos e as frequências dos fluxos, à #ref(<tab-4-fluxos-si>)\; a matriz de rastreabilidade, à #ref(<sec-4-9>). Os critérios de aceitação são verificados pelos testes de cada fase do projeto (#ref(<cap-8>)). Os dos RSD foram escritos depois, a partir desses testes, e estão na #ref(<tab-4-13>). A pergunta «quantos alertas por semana se conseguem tratar?» não pôde ser feita a utilizadores reais: a #ref(<sec-2-5>) estima a carga de alertas do protótipo e propõe um piloto que lhe responderia, sem requisito novo.

#strong[Riscos do levantamento e mitigação:]

- pedidos que os dados não suportam (por exemplo, margens ou vendas totais): identificados na etapa 1 e classificados como Won\'t, com a razão;
- perfis com pouca disponibilidade: sessões curtas e validação dos protótipos à distância;
- requisitos que só aparecem com os primeiros resultados: tratados na etapa 6, com avaliação do impacto.

== Método efetivamente seguido
<sec-4-2>
Neste trabalho não houve acesso a uma empresa. O plano da #ref(<sec-4-1>) foi, por isso, executado através de análise documental e dos dados, e as etapas que dependem de pessoas foram substituídas assim:

- #strong[Preparação e análise documental (etapa 1):] feita, com as cinco fontes descritas a seguir.
- #strong[Entrevistas por perfil (etapa 2):] substituídas pela análise exploratória dos dados e pela proposta de perfis plausíveis para uma retalhista de moda como a ZAZA (4.3).
- #strong[Consolidação e priorização (etapa 3):] requisitos formalizados e prioridades MoSCoW atribuídas pelo grupo na redação deste capítulo.
- #strong[Prototipagem e validação (etapa 4):] dashboards construídos na Fase 7 e verificados por testes automáticos; não houve validação por utilizadores reais.
- #strong[Formalização (etapa 5):] capítulo aprovado pelo grupo a 31/10/2026.
- #strong[Gestão de alterações (etapa 6):] decisões registadas em `docs/decisoes.md` e, a partir de 09/11/2026, em ADR (`docs/decisoes/`). As duas auditorias (#ref(<sec-3-2>)) funcionaram como revisões dos requisitos. A inicial acrescentou o RSD7 e completou o RO8 (D-12), e as decisões D-01a e D-02 trouxeram as Fases 9 e 10. A final levou à implementação do RM9 e à formalização dos RO9 e RO10.

=== Fontes do levantamento
#strong[Não houve entrevistas nem contacto com a Nuna Lie.] Os requisitos foram levantados por #strong[análise documental e dos dados], a partir de cinco fontes:

+ #strong[Enunciado do trabalho:] define o objetivo (deteção precoce de tendências e previsão da procura) e os elementos obrigatórios.
+ #strong[Conteúdo do Visuelle 2.0:] determina que decisões podem ser apoiadas com os dados existentes e quais não podem. Por exemplo, não há preços absolutos, custos nem atributos das lojas.
+ #strong[Análise exploratória] (`notebooks/analise_exploratoria/`): mostrou que sinais têm valor (talões das primeiras semanas, momentum) e quais não têm. Não mostraram valor o Google Trends e os dados meteorológicos incluídos no Visuelle 2.0. A meteorologia foi testada só nessa análise (`teste3_meteorologia.py`\; decisão D10) e não entra no sistema.
+ #strong[Materiais das aulas (PL01--PL04; Universidade do Minho, 2026b):] mapeamentos, validações, watermarks, quarentena e BPMN.
+ #strong[Projeto de referência NextByte (2025/26):] estrutura dos requisitos (RSD, RO, RC, RM) e um dashboard por requisito.

Os perfis e os requisitos são, portanto, #strong[propostos para o cenário académico]. Representam necessidades plausíveis de uma retalhista de moda, não necessidades confirmadas pela Nuna Lie.

=== Momento em que foram definidos
#figure(kind: table, caption: [Momento em que foram definidos os perfis, os requisitos e as regras])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Elemento], [Quando foi definido], [Documento],),
    table.hline(),
    [Perfis de utilização], [proposta técnica, 30/10/2026], [`docs/proposta_tecnica.md`],
    [RSD1--RSD6], [Fase 7, 31/10/2026, ao construir os dashboards], [`docs/fase7_metabase.md` §6],
    [RSD7, e o RO8 completo], [decisão D-12 da auditoria inicial, 10/11/2026], [`docs/decisoes/ADR-0020-vista-loja-e-perfis-metabase.md`],
    [Regras de qualidade (Q01--Q10) e anti-fuga (C1)], [plano e Fases 2--5, 30--31/10/2026], [`docs/decisoes.md`, documentação de cada fase],
    [Regras de qualidade das reviews (Q11--Q13)], [Fase 9, 09/11/2026], [`database/dw/12_reviews.sql`, `docs/fase9_reviews.md`],
    [RO1--RO8, RC1--RC9 e RM1--RM9], [#strong[formalizados na redação deste capítulo] (31/10/2026), a partir das regras e decisões já implementadas], [este capítulo],
    [RO9 e RO10], [#strong[formalizados a 11/12/2026], na revisão deste capítulo, a partir das decisões D-02 e D-01a, já implementadas], [este capítulo; ADR-0005 e ADR-0019],
    [Prioridades MoSCoW], [atribuídas na redação deste capítulo (31/10/2026; RO9 e RO10 a 11/12/2026)], [este capítulo],
    [Critérios de aceitação dos RSD; critério de frescura do RO1 e do RO9; aprovações (A) na matriz perfil × processo], [#strong[formalizados a 15/12/2026], a partir dos testes que já existiam e dos tempos medidos a 10/12/2026; as aprovações são uma proposta para o cenário], [este capítulo (Tabelas #ref(<tab-4-5>, supplement: none), #ref(<tab-4-9>, supplement: none) e #ref(<tab-4-13>, supplement: none))],
    [Estados do RO7, do RC8, do RM7, do RM8 e do RM9], [#strong[revistos a 14--15/12/2026], depois do código do programa de excelência; os requisitos não mudaram], [este capítulo; ADR-0024 e ADR-0025],
  )]

] <tab-4-momento>
Os RO, RC e RM descrevem, em grande parte, propriedades que o sistema já tinha quando foram escritos. Não são apresentados como requisitos levantados antes da implementação. Cada um indica se está #strong[implementado] ou #strong[parcialmente implementado]\; nos parciais, a coluna «Evidência» diz o que falta. Até 11/12/2026, três requisitos (RO7, RM7 e RM8) eram apenas propostas para um sistema em produção; a 14/12/2026 passaram a parciais (#ref(<sec-4-9>)).

#strong[Prioridades MoSCoW:]

- #strong[Must:] indispensável para cumprir o enunciado ou para os resultados serem fiáveis.
- #strong[Should:] importante, mas o sistema funciona sem ele.
- #strong[Could:] desejável num sistema em produção.
- #strong[Won\'t (nesta versão):] fora do âmbito, por decisão ou por falta de dados.

=== Técnicas das aulas práticas no projeto
O sistema segue a metodologia e as ferramentas das aulas práticas. Fora delas, cada ferramenta só entrou com um ADR. A #ref(<tab-4-tecnicas-aulas>) liga cada técnica à sua origem na unidade curricular e ao sítio do relatório onde é usada. Serve também para mostrar o que ficou de fora de propósito, como o CDC e o #emph[streaming] por MQTT. A coluna «Exercício» indica o exercício das fichas da PL01 e da PL02, as que o grupo guardou; nas técnicas da PL03 e da PL04, a origem segue a tabela «Metodologias das aulas aplicadas» do plano de 30/10/2026 (`docs/plano_implementacao.md`).

#figure(kind: table, caption: [Técnicas das aulas práticas e onde entram no projeto])[

#align(center)[#table(
    columns: (1fr, 1.15fr, 0.8fr, 1.6fr, 0.6fr),
    align: (left,left,left,left,left,),
    table.header([Técnica ou ferramenta], [Origem na unidade curricular], [Exercício], [Uso no projeto], [Detalhe],),
    table.hline(),
    [Docker e Docker Compose], [base das aulas práticas], [pré-requisito da PL01 e da PL02], [quatro serviços num projeto Compose próprio, com portas fora das dos laboratórios (D-07, ADR-0015)], [#ref(<sec-3-4>)],
    [PostgreSQL], [base das aulas práticas], [---], [origem simulada e DW, em dois servidores PostgreSQL 16 (ADR-0001)], [#ref(<cap-5>, supplement: [Cap.])],
    [pgAdmin 4], [base das aulas práticas], [---], [inspeção das bases com o pgAdmin desktop; fica fora do sistema entregue (D-05, ADR-0012)], [#ref(<cap-8>, supplement: [Cap.])],
    [Modelação relacional], [PL05 (Universidade do Minho, s.d.)], [---], [modelo relacional da origem simulada], [#ref(<cap-5>, supplement: [Cap.])],
    [Modelação dimensional], [Kimball e Ross (2013)], [---], [DW em estrela, com 5 dimensões e 7 factos e o grão de cada facto definido (ADR-0002, ADR-0006)], [#ref(<cap-5>, supplement: [Cap.])],
    [ETL e mapeamento fonte-destino (STM)], [STM: PL01 (Universidade do Minho, 2026b), que remete para Johnson (s.d.); ETL em Python: PL01 a PL04], [PL01 2.1, 3.1 (STM) e 4; PL02 2.1 e 3.1], [ETL em Python, com extratores, transformações e carregadores separados e um STM por facto; fontes, processos e destinos na #ref(<tab-3-6>)], [#ref(<cap-6>, supplement: [Cap.])],
    [Classificação dos fluxos: lote ou fluxo contínuo, #emph[pull] ou #emph[push]], [PL02], [PL02 1.2], [os fluxos que alimentam o DW são lotes semanais por #emph[pull]\; a velocidade é emulada com micro-lotes (ADR-0005)], [#ref(<tab-4-fluxos-si>)],
    [Idempotência e repetição das cargas], [PL03], [---], [`ON CONFLICT` no DW e `_id` determinístico no MongoDB; testes de repetição (RO2)], [#ref(<cap-6>, supplement: [Cap.])],
    [Validações e quarentena dos dados inválidos], [PL01 e PL02], [PL01 3.2; PL02 2.3 e 2.4], [quatro níveis: os pressupostos e a integridade dos ficheiros abortam o lote, as verificações prévias recusam a carga e as regras Q01--Q13 põem os registos inválidos em quarentena sem parar a carga (RC1)], [#ref(<tab-6-validacoes>)],
    [#emph[Watermarks]], [PL04], [---], [um #emph[watermark] por fonte, guardado no destino na mesma transação da carga (RC5)], [#ref(<cap-6>, supplement: [Cap.])],
    [CDC], [PL04], [---], [não usado: a origem é estática e a janela por data de referência chega; fica como alternativa para produção (ADR-0005)], [#ref(<cap-6>, supplement: [Cap.])],
    [#emph[Streaming] por #emph[push] com MQTT], [PL02 (gerador de telemetria que publica num broker MQTT)], [contexto da PL02; 2.2], [não usado: as fontes são históricas e não há produtor de mensagens; o fluxo contínuo foi avaliado nas opções B (#emph[replay] dos talões) e C (Kafka ou Redpanda) do ADR-0005], [#ref(<tab-8-alternativas>)],
    [BPMN], [PL02], [PL02 2.5], [processos do ETL e importação das reviews para o MongoDB (de arranque, fora do ETL) modelados em BPMN; o ciclo semanal de decisão (proposto) estende a mesma técnica a um processo de negócio], [#ref(<cap-6>, supplement: [Cap.]); #ref(<fig-4-ciclo-semanal>)],
    [Dados semiestruturados e NoSQL], [JSON na PL01], [PL01 1.1; PL02 1.1], [reviews em JSON Lines guardadas numa base documental MongoDB (ADR-0019); o tipo de cada fonte está na #ref(<tab-5-classificacao>)], [#ref(<cap-5>, supplement: [Cap.])],
    [Visualização (Metabase)], [projeto de referência NextByte (Grupo de trabalho NextByte, s.d.); nas aulas, consultas no pgAdmin], [---], [7 dashboards publicados por código, um por RSD, só de leitura (ADR-0012)], [#ref(<cap-7>, supplement: [Cap.])],
    [Aprendizagem máquina], [entregável 7 do enunciado], [---], [deteção precoce por produto e previsão por atributo, com validação temporal sem informação futura (ADR-0010, ADR-0011)], [#ref(<cap-7>, supplement: [Cap.])],
  )]

] <tab-4-tecnicas-aulas>
== Perfis de utilização
<sec-4-3>
Os sete perfis seguintes são #strong[propostos para o cenário]. No projeto, os perfis técnicos foram desempenhados pelo grupo, com apoio de IA (3.2). Os perfis de negócio não têm utilizadores reais. A frequência e a antecedência de cada decisão, que a etapa 2 do plano levantaria por perfil, estão nos cenários da #ref(<tab-1-5>).

#figure(kind: table, caption: [Perfis de utilização])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Perfil], [Objetivo], [Decisões apoiadas], [Informação de que precisa], [Acesso proposto],),
    table.hline(),
    [#strong[Direção]], [acompanhar a procura agregada e decidir a adoção do sistema], [prioridades de coleção; confiança nos modelos], [tendências por atributo; qualidade dos modelos], [dashboards 1 e 4, só leitura],
    [#strong[Gestor de categoria]], [perceber que categorias, cores e tecidos sobem ou descem; avaliar produtos recém-lançados], [reforçar ou retirar atributos e produtos], [intensidade, crescimento, alertas de anomalia; alertas de produto aos 14 dias], [dashboards 1 e 2, só leitura],
    [#strong[Planeamento e reposição]], [antecipar a procura de curto prazo, também loja a loja], [quantidades e momento das reposições], [previsões a 1, 4 e 8 semanas; alertas de aceleração; vendas, reposições e produtos em alerta por loja e semana], [dashboards 2, 3 e 7, só leitura],
    [#strong[Marketing e CRM]], [relacionar procura dos clientes fidelizados e interesse de pesquisa], [campanhas e comunicação por atributo], [séries de procura e de Google Trends (descritivas)], [dashboard 5, só leitura],
    [#strong[Engenheiro de dados]], [manter as cargas corretas e completas], [repetir ou corrigir cargas; tratar a quarentena], [execuções, watermarks, quarentena, reconciliação], [bases de dados e dashboard 6],
    [#strong[Cientista de dados]], [desenvolver, avaliar e manter os modelos], [escolher modelos; decidir retreinos], [métricas, comparações emparelhadas, previsões vs real], [esquema `ml`, dashboards 3 e 4],
    [#strong[Analista de BI]], [manter os dashboards e apoiar os utilizadores de negócio], [alterar consultas e textos], [vistas do DW; consultas SQL versionadas], [dashboards 1 a 7, só leitura; manutenção por código (`database/queries/`)],
  )]

] <tab-4-3>
No Metabase, o acesso de cada perfil segue a #ref(<tab-4-10>), como utilizador principal ou secundário (decisão D-12). Por isso é um pouco mais largo do que a coluna «Acesso proposto»: por exemplo, o planeamento vê também o dashboard 1. As contas de demonstração de todos os perfis são só de leitura: nenhuma cria nem altera consultas. O analista de BI mantém os dashboards por código: as consultas estão em `database/queries/`, e o `provisionar.py` publica-as com a conta de administrador (RM3). Assim, cada alteração fica no Git e é testada. O engenheiro e o cientista de dados acedem às bases e ao esquema `ml` fora do Metabase, com as credenciais do `.env` ou o pgAdmin.

== Requisitos de suporte à decisão (RSD)
<sec-4-4>
Cada RSD corresponde a um dashboard (#ref(<sec-7-7>)). Os RSD1 a RSD6 foram definidos a 31/10/2026, na Fase 7, e o RSD7 a 10/11/2026 (decisão D-12).

#figure(kind: table, caption: [Requisitos de suporte à decisão])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([ID], [Requisito], [Agente de decisão], [Prioridade], [Justificação], [Estado],),
    table.hline(),
    [RSD1], [Acompanhar a procura por categoria, cor e tecido e detetar subidas ou quedas anómalas], [direção, gestor de categoria], [Must], [objetivo central do enunciado: tendências, crescimento, aceleração e situações extraordinárias], [implementado (dashboard 1)],
    [RSD2], [Identificar aos 14 dias de vida os produtos com procura promissora], [gestor de categoria, planeamento], [Must], [deteção precoce pedida pelo enunciado; o sinal útil é o dos talões das primeiras semanas], [implementado (dashboard 2); sem alertas atuais, porque não há lançamentos depois de 12/2019],
    [RSD3], [Comparar previsões com valores observados, por atributo e por produto], [planeamento, cientista de dados], [Must], [previsão da procura pedida pelo enunciado; o utilizador precisa de ver o erro], [implementado (dashboard 3)],
    [RSD4], [Escolher modelos com base numa avaliação comparável e com a validade indicada], [cientista de dados, direção], [Must], [avaliação com métricas apropriadas pedida pelo enunciado], [implementado (dashboard 4)],
    [RSD5], [Comparar a procura com o interesse de pesquisa, de forma descritiva], [marketing e CRM], [Should], [mostra uma das fontes de natureza distinta, o Google Trends; a utilidade preditiva não foi demonstrada], [implementado (dashboard 5), só descritivo],
    [RSD6], [Confiar nos dados: qualidade, cargas e limitações], [engenheiro de dados, analista de BI], [Should], [sem confiança nos dados, os restantes requisitos perdem valor], [implementado (dashboard 6)],
    [RSD7], [Planear a reposição por loja e semana: vendas dos talões, reposições e produtos em alerta ativos na loja], [planeamento e reposição], [Should], [a reposição é decidida loja a loja; acrescentado a 10/11/2026 (decisão D-12)], [implementado (dashboard 7, `dw.vw_loja_semana`, sem identificadores de clientes)],
  )]

] <tab-4-4>
#strong[Fora do âmbito (Won\'t nesta versão):]

- requisitos financeiros (margem, valor das vendas em euros, custo de ruturas): o dataset não tem preços absolutos nem custos;
- requisitos por região ou por tipo de loja: o Visuelle 2.0 não tem região nem tipo de loja. Liga 99 das 110 lojas do relatório de vendas e das reposições a 61 localidades com código anónimo; as 19 lojas que só aparecem nos talões (129 no total) não têm localidade. Essa ligação não foi integrada no DW (ADR-0003, ADR-0006): só serviu para a meteorologia, testada na análise exploratória sem ganho (`teste3_meteorologia.py`\; D10). A análise por loja individual passou a RSD7;
- requisitos sobre imagens de produto (D9 e D-01b);
- requisitos sobre a loja online: o Visuelle 2.0 não tem dados dela (#ref(<sec-4-integracao-si>));
- um dashboard das opiniões das reviews: as reviews não melhoraram a previsão (P-07), e um cartão num dashboard de decisão sugeria um uso que elas não têm. Ficam no DW, na vista `dw.vw_opiniao_atributo`, para consulta (ADR-0019). A integração fica coberta pelo RO10.

== Requisitos operacionais, de controlo e de manutenção
<sec-4-5>
As colunas «Estado» e «Evidência» ligam cada requisito ao que existe no repositório. A #ref(<sec-4-9>) resume esta rastreabilidade. A pergunta da Integração na #ref(<tab-4-2>), «com que frequência e atraso os dados têm de estar disponíveis?», tem resposta no critério de frescura do RO1 (frequência) e do RO9 (atraso). Esses critérios foram escritos a 15/12/2026, com testes e tempos que já existiam, e não são requisitos novos: a contagem da #ref(<tab-4-12>) não muda.

#figure(kind: table, caption: [Requisitos operacionais (RO)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([ID], [Requisito], [Prioridade], [Estado], [Evidência],),
    table.hline(),
    [RO1], [Carregar os dados de forma incremental, por data de referência], [Must], [implementado; execução manual no DW principal (a tarefa semanal do RO7 só corre na base de demonstração)], [`main_etl.py --modo incremental`\; testes de equivalência, também na etapa das reviews (#ref(<cap-6>, supplement: [Cap.])). #strong[Critério de frescura:] um lote por semana, depois de a semana fechar; cada carga traz os dados até à data de referência (das fontes semanais, só as semanas terminadas), e nada depois dela (`test_watermarks_avancam_uma_semana_por_lote_sem_passar_a_referencia`, `test_nenhuma_informacao_posterior_a_data_de_referencia`)],
    [RO2], [Permitir repetir e retomar cargas sem duplicar dados], [Must], [implementado], [idempotência por `ON CONFLICT` no DW e por `_id` determinístico no MongoDB; retoma da carga inicial (I75); testes de idempotência e retoma],
    [RO3], [O ETL não escreve nos sistemas de origem], [Must], [implementado], [extração em transação só de leitura; teste «origem intacta»\; no MongoDB, o ETL usa o utilizador `reviews_leitura`, só com permissão de leitura. Na origem relacional, desde 15/12/2026, o ETL lê com o papel `etl_leitura`, só com `SELECT`, quando as variáveis `ORIGEM_LEITURA_*` estão definidas (testado em bases temporárias: `test_papel_so_de_leitura_le_a_origem_mas_nao_a_altera`); no computador do grupo, a 15/12/2026, o papel ainda não estava configurado, e a barreira continua a ser a transação. A restrição aplica-se ao ETL: as importações iniciais (#emph[bootstrap]) escrevem necessariamente em `visuelle_origem` e no MongoDB, antes de qualquer carga],
    [RO4], [Executar a análise depois da carga, à mesma data de referência, e recusar datas inconsistentes], [Must], [implementado], [`main_analise.py`\; testes de recusas (Fases 5 e 6)],
    [RO5], [Disponibilizar os dashboards com os dados do DW à data de referência], [Should], [implementado], [os 49 cartões executam no Metabase do grupo e devolvem dados (15/12/2026 e de novo a 19/12/2026). #strong[P-20 (desempenho):] Desempenho medido a 2026-12-15, num portátil (Intel Core i7-1065G7, 4 núcleos e 8 processadores lógicos, 31,6 GB de RAM, Windows 11, Docker Desktop 4.73.1 com 15,4 GiB para a VM): dos 47 cartões registados dos dashboards, a quente e pela API do Metabase (mediana de 5 execuções, relógio do cliente), 42 respondem em 1 s ou menos, 5 em mais de 1 s e até 10 s, e 0 em mais de 10 s (limites de tempo de resposta de Nielsen, 1993). São tempos de ordem de grandeza, de uma máquina e de uma data, e não se comparam entre máquinas. H1 confirmada: todos os cartões respondem em 10 s ou menos. Os 5 acima de 1 s são os 4 da `dw.vw_loja_semana` e o do MASE. O cliente pediu ao Metabase em `127.0.0.1`, e não no `localhost` do `.env`, que somaria cerca de 2 s a cada pedido (desvio declarado; pelo `running_time` do Metabase, as classes são as mesmas). Pormenor no #ref(<anexo-h>) (H.7). Antes desta medição, havia só um limite de 120 s por consulta, como salvaguarda, e três medições pontuais: na auditoria inicial (08/11/2026), com o sistema de então, o SQL dos 43 cartões demorou entre 12 e 72 ms na mediana e entre 23 e 251 ms no percentil 95; o cartão dos talões passou de cerca de 10 s para 0,4 s; e a `dw.vw_loja_semana` respondia em 5 a 7 s, por isso não foi materializada (ADR-0020)],
    [RO6], [Correr num único computador, com os serviços acessíveis só localmente], [Must], [implementado], [Docker Compose; portas em `127.0.0.1` (I74)],
    [RO7], [Agendar as cargas e as análises semanais e notificar falhas], [Could], [#strong[parcial] (14/12/2026): agendamento pelo sistema operativo e aviso de falhas passivo, sem notificação], [`python -m src.agendamento` mostra, sem registar, a tarefa semanal (um micro-lote na base de demonstração, à segunda-feira às 06:00, porque o DW principal já está no fim do período) e só a regista com `--registar`, no Agendador de Tarefas do Windows ou no cron, sem orquestrador (ADR-0025). O aviso de falhas fica em três sítios: o código de saída do micro-lote, o cartão «Aviso: execuções a rever» do dashboard 6 (`dw.vw_execucoes_falhadas`) e o código de saída de `python -m src.agendamento --verificar`\; `tests/unitarios/test_agendamento.py`, `tests/test_operacao_monitorizacao.py`. #strong[Fica parcial porque] o requisito pede que as falhas sejam notificadas, e o aviso é passivo: sem e-mail nem mensagem, alguém tem de abrir o dashboard ou correr o comando. O registo real da tarefa no Agendador e no cron não foi ensaiado: só o comando foi validado pelo analisador do PowerShell, e a linha do cron num `sh`, com outro comando no lugar do micro-lote],
    [RO8], [Dar a cada utilizador de negócio uma conta própria, com acesso só aos seus dashboards], [Should], [#strong[implementado] (D-12, 10/11/2026): um grupo e uma conta de demonstração por perfil; cada grupo só lê as coleções dos seus dashboards (#ref(<tab-4-10>)); os outros dashboards são recusados], [`provisionar.py` (`utilizadores_demo()`, `seguranca()`); `tests/test_fase7_metabase.py` (`test_cada_perfil_ve_so_os_seus_dashboards`); `verificar_fase7`],
    [RO9], [Processar uma semana de negócio por micro-lote, com o mesmo ETL e a mesma análise, em minutos e sem mexer no DW principal], [Should], [#strong[implementado] (D-02, Fase 10). A velocidade é emulada: são lotes semanais, não um fluxo contínuo], [`main_microlotes.py`, na base `visuelle_dw_demo`\; `tests/test_fase10_microlotes.py` (16 testes, entre eles `test_dw_principal_fica_igual`). #strong[Critério de frescura:] um micro-lote leva uma semana de negócio da origem aos indicadores em minutos; na execução final, cerca de 52 s por lote com as tendências e 232 s com a deteção. O tempo foi medido, mas nenhum teste lhe impõe um limite: `test_cada_passo_de_cada_lote_com_sucesso` só exige que cada passo termine com sucesso],
    [RO10], [Integrar as opiniões de clientes (reviews da Amazon) numa base documental e no DW, ligadas aos produtos só por atributo], [Should], [#strong[implementado] (D-01a, Fase 9), fora dos dashboards], [`importar_reviews.py` e etapa `reviews` do ETL; `tests/test_fase9_reviews.py` (25 testes, entre eles `test_carga_no_mongo_e_idempotente` e `test_equivalencia_incremental_vs_carga_unica`); `verificar_fase9` 14/14],
  )]

] <tab-4-5>
#figure(kind: table, caption: [Requisitos de controlo (RC)])[
// A linha RC8 ocupa quase uma página: aqui pode continuar na página seguinte, para não deixar meia página em branco.
#set table.cell(breakable: true)

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([ID], [Requisito], [Prioridade], [Estado], [Evidência],),
    table.hline(),
    [RC1], [Aplicar regras de qualidade às fontes e registar cada problema, sem apagar dados], [Must], [implementado], [regras Q01--Q13 (Q11--Q13 nas reviews); quarentena com identidade estável (#ref(<cap-6>, supplement: [Cap.]))],
    [RC2], [Não usar informação futura em indicadores, variáveis e modelos], [Must], [implementado], [regra C1; testes de perturbação com dados reais; escala do Google Trends só com semanas terminadas (ADR-0021) (#ref(<cap-7>, supplement: [Cap.]))],
    [RC3], [Verificar a integridade das fontes], [Must], [implementado], [manifestos SHA-256 dos CSV e dos ficheiros das reviews (`test_ficheiro_diferente_do_manifesto_nao_carrega_nada`); cópia de aterragem do Google Trends],
    [RC4], [Reconciliar o DW com a origem], [Must], [implementado], [testes de reconciliação, também da `raw` com o MongoDB; auditoria da Fase 8],
    [RC5], [Registar execuções, erros e watermarks], [Must], [implementado], [esquema `ctl`],
    [RC6], [Dar ao Metabase só o acesso necessário], [Must], [implementado], [papel `metabase_leitura`: só `SELECT` em 17 objetos de `dw`\; 13 acessos recusados nos testes; partilha pública desligada],
    [RC7], [Nunca somar talões e relatório; nunca misturar níveis produto e atributo], [Must], [implementado], [medidas com nomes distintos; testes sobre vistas e consultas],
    [RC8], [Proteger os dados dos clientes], [Must], [#strong[parcial]: o procedimento técnico de eliminação está feito; a base jurídica, por fazer], [Nenhuma fonte tem identificadores diretos (nome, contacto, morada). Mas há dois identificadores pseudónimos persistentes: o de cliente do Visuelle 2.0, que liga todas as compras do mesmo cliente, e o `user_id` da Amazon, dentro do `review_id` (o `_id` no MongoDB). Ambos podem continuar a constituir dados pessoais (#ref(<cap-5>)). #strong[Implementado:] os identificadores não são enriquecidos com outros dados; nem as linhas de talão nem as reviews estão acessíveis no Metabase; os modelos guardados (RM9) não têm dados de clientes. #strong[Implementado e testado só em bases temporárias] (15/12/2026): `python -m src.utils.eliminar_titular` apaga um titular, pelo identificador de cliente ou pelo `user_id`, da origem, da `raw`, da `stg`, de `dw.fact_compra`, da quarentena e do MongoDB. Por omissão só simula, e recusa as bases principais sem uma opção explícita. Regista o titular numa lista de supressão, fora do Git, que a reimportação da origem e das reviews e a extração do ETL aplicam, para que não volte numa recarga (`tests/test_protecao_dados.py`). Não foi aplicado ao sistema académico, porque mudaria os números publicados, e não recalcula os agregados: só os lista. #strong[Por fazer:] a janela de retenção de 13 semanas nos incrementos da `raw` (as 12 semanas de vida de cada série, mais uma de margem; proposta P-03) e a base jurídica, a finalidade e os prazos de conservação, que são decisões da organização. O sistema não é apresentado como conforme com o RGPD],
    [RC9], [Mostrar a validade e as limitações junto dos resultados], [Should], [implementado], [textos dos dashboards 2 a 7; teste dos avisos obrigatórios],
  )]

] <tab-4-6>
#figure(kind: table, caption: [Requisitos de manutenção (RM)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([ID], [Requisito], [Prioridade], [Estado], [Evidência],),
    table.hline(),
    [RM1], [Recriar o sistema a partir dos scripts], [Must], [implementado], [criação por scripts (`criar_dw`, `importar_origem`, `importar_reviews`, `configurar_metabase`, `provisionar`); cadeia de dados e análise reproduzida a partir de bases vazias (ambiente de desenvolvimento, 31/10/2026); sistema completo, incluindo o Metabase, recriado num clone limpo em Windows, numa stack Docker Compose isolada (auditoria de 07--08/11/2026; #ref(<cap-8>)); DW e base de demonstração reexecutados com o código final (10/12/2026)],
    [RM2], [Evoluir o esquema do DW sem o recriar], [Should], [implementado], [`criar_dw --atualizar`\; registo em `ctl.script_sql`\; teste de atualização; usado na reexecução de 10/12/2026 (script 16)],
    [RM3], [Manter os dashboards como código], [Should], [implementado], [`database/queries/`, `src/metabase/`\; provisionamento idempotente],
    [RM4], [Ter testes de aceitação automáticos para cada fase], [Must], [implementado], [970 testes, 712 deles unitários; 969 aprovados e 1 ignorado na bateria final (19/12/2026), depois de corrigido um defeito de integração que a 1.ª passagem encontrou (#ref(<sec-8-4>)); a 11/12/2026, 444 de 445; `verificar_faseN`\; CI com os testes unitários em cada PR],
    [RM5], [Documentar o sistema e as decisões], [Must], [implementado], [`docs/faseN_*.md`\; `decisoes.md` (D, C, I); 25 ADR em `docs/decisoes/`\; `docs/diario.md`\; propostas em `docs/ideias.md`],
    [RM6], [Treinar os modelos de forma determinística e identificar a configuração usada em cada previsão], [Should], [implementado], [`random_state = 0`\; os modelos são retreinados em cada execução; catálogo `dim_modelo` (código, variáveis, alvo); cada previsão liga ao modelo e à execução. A coluna `versao` vale 1 em todas as linhas: as correções de configuração foram aplicadas por reexecução, com o histórico no Git e nos ADR (#ref(<tab-5-scd>))],
    [RM7], [Monitorizar o desempenho dos modelos ao longo do tempo e decidir retreinos], [Could], [#strong[parcial] (14/12/2026): monitorização retrospetiva], [`dw.vw_monitorizacao_modelo` segue a regra pré-registada na P-08: em cada tipo × modelo × horizonte do nível atributo, janelas de 4 origens consecutivas, com «deriva» quando o MAE do modelo é maior ou igual ao do sazonal ingénuo nas mesmas linhas; cartão «Monitorização» no dashboard 4 (ADR-0025); `tests/test_operacao_monitorizacao.py`. Com essa regra, o mecanismo comporta-se como descrito (nas 13 séries em que o modelo bate a referência no agregado de 2019, ficam assinaladas 100 de 611 janelas de 2019 (16,4 %) e 17 de 29 do período de 2019-12-23 a 2020-02 (58,6 %)); não é validação, porque o resultado agregado desse período já era conhecido e são 29 janelas sobrepostas (#ref(<anexo-g>)). #strong[Falta:] guardar previsões prospetivas sem as reescrever e uma regra de revisão validada. A vista só lê as previsões já avaliadas: o nível atributo só guarda previsões com o alvo observado, e mudá-lo obrigaria a reexecutar a análise e a mudar os números publicados],
    [RM8], [Ter cópias de segurança e separar os metadados do Metabase num servidor próprio], [Could], [#strong[parcial] (14/12/2026): cópias de segurança com teste de restauro, sem servidor próprio], [`python -m src.utils.copias`: cópias lógicas por base (`pg_dump -Fc` da origem, do DW e do `metabase_app`\; `mongodump` das reviews), com manifesto SHA-256 e teste de restauro em bases temporárias (ADR-0024); `tests/test_copias_restauro.py`, sobre bases sintéticas criadas pelo teste. Ficam no mesmo disco, sem agendamento nem cifra, e a execução sobre as quatro bases principais estava por fazer a 15/12/2026. O servidor próprio para os metadados do Metabase fica de fora: no mesmo computador, não separa a falha. Os dois instantâneos da reexecução (`visuelle_dw_antes` e `visuelle_dw_demo_inst`) continuam a não ser cópias de segurança: estão no mesmo servidor do DW e servem para comparar antes e depois],
    [RM9], [Guardar e versionar os modelos treinados (artefactos)], [Could], [#strong[implementado] para os modelos de produto do corte operacional (14/12/2026)], [`src/analise/artefactos.py`: os 4 HistGradientBoosting e o ingénuo do corte operacional ficam em `modelos/` (fora do Git), com o SHA-256, o commit, os parâmetros, o SHA-256 do treino e a distribuição fora da dobra; cada gravação entra no registo de versões (`modelos/registo.jsonl`), e `python -m src.analise.artefactos` lista e confere os artefactos; um produto novo é pontuado sem retreinar (`test_artefactos_dos_cinco_modelos_reproduzem_previsoes_percentis_e_classes`, `test_registo_de_versoes_e_listar_recusa_artefactos_alterados`, `test_artefacto_alterado_e_recusado`). Não se guardam os modelos dos cortes de avaliação nem os da previsão por atributo, que são retreinados em cada execução (RM6). Repetir a mesma base e data substitui o ficheiro: o registo guarda os metadados da versão substituída, não o modelo],
  )]

] <tab-4-7>
== Requisitos por processo
<sec-4-6>
O enunciado pede requisitos para cada processo de manipulação de dados. A #ref(<tab-4-8>) agrupa os requisitos pelos processos apresentados no #ref(<cap-3>) (3.5). Os requisitos que não pertencem a um só processo ficam na linha «Transversal». O plano de levantamento de cada processo está na #ref(<tab-4-2>).

#figure(kind: table, caption: [Requisitos por processo])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Processo], [Requisitos], [Exemplo do que é exigido],),
    table.hline(),
    [Angariação], [RC3, RM1, RO10], [fontes verificadas por SHA-256; importação reprodutível por script; reviews numa base documental],
    [Integração], [RO1, RO2, RO3, RO9, RO10, RC4, RC5], [carga incremental, repetível e retomável; origens só lidas pelo ETL; micro-lotes semanais; execuções registadas],
    [Transformação], [RC1, RC7, RM2], [regras de qualidade com quarentena; fontes e níveis nunca misturados],
    [Análise], [RSD2, RSD3, RSD4, RO4, RC2, RM6, RM7, RM9], [modelos sem informação futura, reprodutíveis, guardados, avaliados de forma comparável e monitorizados (só retrospetivamente)],
    [Visualização], [RSD1--RSD7, RO5, RO8, RC6, RC9, RM3], [um dashboard por requisito; acesso só de leitura, por perfil; avisos de validade],
    [Transversal], [RO6, RO7, RC8, RM4, RM5, RM8], [um só computador, acessível só localmente; proteção dos dados dos clientes; testes e documentação; agendamento com aviso passivo e cópias de segurança com teste de restauro, ambos parciais],
  )]

] <tab-4-8>
== Matrizes de perfis
<sec-4-7>
A matriz perfil × processo descreve os papéis na operação de cada processo do sistema. A participação dos perfis no levantamento dos requisitos é outra coisa e está na #ref(<tab-4-2>).

#block(breakable: false)[#figure(kind: table, caption: [Matriz perfil × processo])[

#nota[Legenda: #strong[R], responsável (executa e mantém); #strong[U], utiliza os resultados; #strong[C], colabora (dá informação ou valida); #strong[A], aprova e responde pela decisão. As duas últimas colunas são de governação e são uma proposta para o cenário (15/12/2026); só elas têm «A», um por coluna.]

#align(center)[#table(
    columns: (1.1fr, 1fr, 0.95fr, 1.3fr, 0.8fr, 1.15fr, 1.15fr, 1.15fr),
    align: (left,left,left,left,left,left,left,left,),
    table.header([Perfil], [Angariação], [Integração], [Transformação], [Análise], [Visualização], [Revisão semanal dos alertas de produto], [Mudança de modelo ou de limiar],),
    table.hline(),
    [Direção], [], [], [], [], [U], [], [A],
    [Gestor de categoria], [], [], [], [C], [U], [R], [C],
    [Planeamento e reposição], [], [], [], [C], [U], [A], [C],
    [Marketing e CRM], [], [], [], [], [U], [], [],
    [Engenheiro de dados], [R], [R], [R], [C], [C], [C], [],
    [Cientista de dados], [], [], [C], [R], [C], [C], [R],
    [Analista de BI], [], [], [C], [U], [R], [], [R],
  )]

] <tab-4-9>]
Na análise, a colaboração dos perfis de negócio é #strong[proposta]: num sistema real, a validação dos alertas e das previsões pelos gestores permitiria afinar os limiares. Neste projeto não houve essa validação.

#strong[Governação (proposta).] As cinco colunas dos processos não dizem quem aprova as decisões que mudam o que os utilizadores recebem. As duas colunas de governação respondem a isso para as duas decisões com mais efeito nos perfis de negócio:

- #strong[Revisão semanal dos alertas de produto:] o gestor de categoria revê a lista, e o planeamento aprova a ação, porque é ele que reforça a reposição (S1 na #ref(<tab-1-5>)). Antes, o engenheiro de dados confirma que as cargas da semana correram (S5), e o cientista de dados esclarece as dúvidas sobre o modelo.
- #strong[Mudança de modelo ou de limiar:] o cientista de dados propõe e executa, o analista de BI atualiza os textos dos dashboards que citam as métricas (`test_textos_dos_dashboards_citam_os_numeros_do_dw`), e a direção aprova, depois de ouvir os gestores. A aprovação fica na direção porque o limiar fixa quantos alertas os gestores têm de rever por semana (#ref(<sec-2-5>)). O retreino com a mesma configuração não precisa de aprovação: os modelos já são retreinados em cada execução (RM6).

Uma matriz RACI completa, com um «A» também nos processos de dados, foi posta de parte: cada «A» seria atribuído pelo grupo sem dados que o apoiassem, e a matriz já associa os perfis aos processos, que é o que o enunciado pede. Três partes interessadas do plano não são perfis nem têm conta no Metabase: o responsável do projeto, os responsáveis dos sistemas de origem e o responsável pela proteção de dados. Entram no levantamento (Tabelas #ref(<tab-4-1>, supplement: none) e #ref(<tab-4-2>, supplement: none)), mas não usam os dashboards nem operam os processos, por isso ficam fora das duas matrizes.

#block(breakable: false)[#figure(kind: table, caption: [Matriz perfil × requisito de suporte à decisão])[

#nota[Legenda: #strong[●], utilizador principal; #strong[○], utilizador secundário.]

#align(center)[#table(
    columns: 8,
    align: (left,left,left,left,left,left,left,left,),
    table.header([Perfil], [RSD1], [RSD2], [RSD3], [RSD4], [RSD5], [RSD6], [RSD7],),
    table.hline(),
    [Direção], [●], [], [], [○], [], [], [],
    [Gestor de categoria], [●], [●], [○], [], [○], [], [○],
    [Planeamento e reposição], [○], [●], [●], [], [], [], [●],
    [Marketing e CRM], [○], [], [], [], [●], [], [],
    [Engenheiro de dados], [], [], [], [], [], [●], [],
    [Cientista de dados], [], [○], [●], [●], [○], [○], [],
    [Analista de BI], [○], [○], [○], [○], [○], [●], [○],
  )]

] <tab-4-10>]
Desde a D-12 (10/11/2026), esta matriz define também o acesso no Metabase: cada perfil tem um grupo e uma conta de demonstração, que só leem os dashboards marcados na sua linha (● ou ○). A regra está em `src/metabase/dashboards.py` (`PERFIS`) e é testada entrando com cada conta.

== Áreas operacionais
<sec-4-8>
O enunciado pede que se avalie o que cada área operacional envolve em recursos, serviços e informação, e como se integra no sistema. As áreas foram #strong[inferidas a partir dos dados disponíveis]:

- os talões de clientes com cartão indicam a existência de um programa de fidelização;
- as reposições semanais por loja indicam um processo de logística e reposição;
- os códigos de 129 lojas indicam uma rede de lojas físicas.

A loja online vem do cenário da ZAZA (ADR-0017), não dos dados. Os recursos indicados são #strong[estimativas qualitativas de um cenário plausível], não dados da empresa. A coluna «Integração» distingue o que o sistema já fornece do que seria necessário acrescentar.

#figure(kind: table, caption: [Áreas operacionais])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Área], [Recursos (físicos e humanos)], [Serviços], [Informação], [Integração no sistema],),
    table.hline(),
    [Coleção e gestão de categoria], [equipa de compras e de gestão de categoria; catálogo de produtos], [definição do sortido por estação; decisão sobre reforço ou retirada de produtos], [atributos dos produtos (categoria, cor, tecido, estação); procura por atributo; alertas de produto], [#strong[existe:] `dim_produto`, `dim_atributo`, dashboards 1 e 2. #strong[Falta:] preços e margens],
    [Logística e reposição], [armazém, transporte, equipa de planeamento], [reposição semanal das lojas], [reposições por produto, loja e semana; previsões; alertas], [#strong[existe:] `fact_reposicao`, previsões e alertas (dashboards 2 e 3); vendas, reposições e produtos em alerta por loja e semana (`dw.vw_loja_semana`, dashboard 7). #strong[Falta:] stock em loja e em armazém, prazos de fornecedores; envio dos alertas ao planeamento (proposto)],
    [Rede de lojas], [129 lojas e as suas equipas], [venda ao cliente; registo das compras com cartão], [talões por loja; reposições por loja], [#strong[existe:] `dim_loja` (só o código), talões e reposições por loja, vista por loja e semana (dashboard 7). #strong[Falta:] localização (o Visuelle 2.0 só tem uma localidade com código anónimo, não integrada), tipo e dimensão das lojas; vendas sem cartão],
    [Loja online], [plataforma de comércio eletrónico; equipa digital], [venda e devoluções online], [encomendas, devoluções e visitas online], [#strong[falta:] o Visuelle 2.0 não tem dados da loja online. Fica fora do âmbito desta versão (Won\'t)],
    [Marketing e CRM], [equipa de marketing; programa de fidelização], [campanhas; gestão de clientes fidelizados], [procura dos clientes fidelizados; interesse de pesquisa (Google Trends); opinião online por atributo (reviews)], [#strong[existe:] dashboard 5 (descritivo); opiniões das reviews por atributo no DW, sem dashboard (RO10). #strong[Falta:] dados de campanhas e de comunicação; a utilidade preditiva do Google Trends e das reviews não foi demonstrada],
    [Direção], [administração], [definição da estratégia; aprovação de investimentos], [indicadores agregados; qualidade dos modelos], [#strong[existe:] dashboards 1 e 4. #strong[Falta:] indicadores financeiros],
    [Sistemas de informação e dados], [servidor ou computador com Docker; equipa de dados (engenharia, ciência de dados, BI)], [operação das cargas, da análise e dos dashboards], [fontes, controlo de execuções, quarentena], [#strong[existe:] todo o sistema descrito nos Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-7>, supplement: none), o dashboard 6 e os micro-lotes; em parte, o agendamento com aviso passivo de falhas, a monitorização retrospetiva dos modelos e as cópias de segurança no mesmo disco (RO7, RM7, RM8). #strong[Falta:] a notificação ativa das falhas, as previsões prospetivas para monitorizar, as cópias fora do computador e um servidor próprio para os metadados do Metabase],
  )]

] <tab-4-11>
Em todas as áreas, a informação de vendas vem dos talões de clientes fidelizados ou do relatório de vendas, que é um subconjunto selecionado. Nenhuma fonte representa o total de vendas da empresa (#ref(<cap-5>)).

== Integração no sistema de informação da ZAZA
<sec-4-integracao-si>
O enunciado pede também a integração do sistema no sistema de informação (SI) da organização, ao lado das áreas operacionais (#ref(<sec-4-8>)). A #ref(<fig-4-si-zaza>) situa o sistema de dados entre os sistemas operacionais da ZAZA e os perfis que o usam. Cada sistema da ZAZA tem um de três estados: dados reais, papel simulado com os dados reais da Nuna Lie, ou em falta. Os fluxos de retorno para o planeamento e para o CRM são só propostos.

#figure(include "../figuras/fig4_1_si_zaza.typ", kind: image, placement: auto, caption: [O sistema de dados no sistema de informação da ZAZA: sistemas reais, simulados e em falta]) <fig-4-si-zaza>

Três pontos explicam a figura:

- #strong[Uma só origem para quatro sistemas.] Num SI real, as vendas, a fidelização, o catálogo e as reposições viriam de sistemas diferentes. No projeto, a `visuelle_origem` faz o papel dos quatro, porque o Visuelle 2.0 chega como um só conjunto de ficheiros (#ref(<cap-5>)). O ETL lê-a como leria cada sistema: só para leitura e por data de referência (RO1, RO3).
- #strong[Sistemas em falta.] A loja online e o stock, com os prazos dos fornecedores, fazem parte do cenário, mas não há dados deles. Ficam fora do âmbito desta versão, e a #ref(<tab-4-11>) mostra o que a ZAZA perde com isso.
- #strong[Fluxos de retorno.] O sistema só lê os sistemas da ZAZA. Num sistema em produção, os alertas e as previsões voltariam ao planeamento das reposições, e os atributos em alta ao CRM. Esses fluxos são propostos, não implementados.

#strong[As dimensões conformadas como ponto de integração.] No SI, a integração faz-se pelas chaves naturais que os sistemas da ZAZA partilham: `external_code` identifica o produto nos quatro ficheiros internos, e `retail` identifica a loja. No DW, passam a `dim_produto` e `dim_loja`, partilhadas pelos factos que as usam (#ref(<tab-5-4>)). O cliente fidelizado é a exceção deliberada: fica como identificador pseudonimizado no facto, sem dimensão, e não chega aos dashboards (RC8). Um sistema novo integra-se com um facto novo sobre as mesmas dimensões, sem mudar os existentes. Duas extensões que o barramento já acomoda, não implementadas:

- stock por produto × loja × semana (instantâneo periódico), com `dim_produto`, `dim_loja` e `dim_data`, quando houver dados do sistema de stock;
- encomendas da loja online (transacional), com `dim_produto` e `dim_data` e, por exemplo, um membro de loja para o canal online.

A #ref(<tab-4-fluxos-si>) classifica cada fluxo pelo modo (lote ou fluxo contínuo; #emph[pull] ou #emph[push]) e pela frequência, como nas aulas práticas (Universidade do Minho, 2026b). Todos os fluxos implementados que alimentam o DW são lotes semanais por #emph[pull] do ETL; as importações iniciais são cargas únicas, e a consulta dos dashboards é interativa. A razão é que as decisões que o sistema apoia são semanais, e a velocidade é emulada com micro-lotes (ADR-0005).

#figure(kind: table, caption: [Fluxos entre os sistemas da ZAZA e o sistema de dados])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Sistema], [Estado no projeto], [Dados], [Fluxo (modo e frequência)],),
    table.hline(),
    [Pontos de venda das lojas], [simulado em `visuelle_origem`], [relatório de vendas por produto, loja e semana], [lote semanal, por #emph[pull] do ETL, à data de referência],
    [Programa de fidelização (CRM)], [simulado em `visuelle_origem`], [clientes com cartão e os seus talões], [idem],
    [ERP comercial], [simulado em `visuelle_origem`], [produtos, atributos, preços normalizados e descontos], [idem],
    [Logística e armazém], [simulado em `visuelle_origem`], [reposições por produto, loja e semana], [idem],
    [Google Trends], [real (fonte externa)], [interesse de pesquisa semanal por termo], [lote semanal, por #emph[pull] de um CSV, com cópia datada],
    [Amazon Reviews 2023], [real (fonte externa)], [reviews e metadados dos produtos], [carga inicial no MongoDB; depois, lote semanal por #emph[pull] do ETL],
    [Loja online], [em falta], [encomendas e devoluções online], [fora do âmbito],
    [Stock e fornecedores], [em falta], [stock em loja e em armazém; prazos de entrega], [fora do âmbito],
    [Planeamento e CRM (retorno)], [proposto], [alertas, previsões e atributos em alta], [lote semanal, por #emph[push], depois da análise; não implementado],
    [Metabase → perfis], [implementado], [7 dashboards, um grupo por perfil], [consulta interativa, por #emph[pull] do utilizador],
  )]

] <tab-4-fluxos-si>
=== Ciclo semanal de decisão (proposto)
A #ref(<fig-4-ciclo-semanal>) desenha em BPMN 2.0 o ciclo semanal da #ref(<sec-2-3>), com uma raia por perfil, e mostra onde a informação do sistema entra nas decisões dos cenários da #ref(<tab-1-5>). É um processo #strong[proposto], não observado: os perfis de negócio não têm utilizadores reais. Da raia do sistema de dados, o ETL, a análise e os dashboards estão implementados; a tarefa semanal é só para a base de demonstração, o seu registo real no agendador não foi ensaiado, e o aviso de falhas é passivo (RO7, parcial). Nas outras raias, o engenheiro de dados confirma as cargas antes de os outros perfis decidirem (S5). O gestor de categoria revê as anomalias por atributo (S2) e a lista de produtos em alerta, e o cientista de dados só entra se houver dúvidas sobre o modelo. O planeamento aprova o reforço da reposição (S1) e ajusta as quantidades por categoria (S3), e o marketing usa o dashboard 5 só como contexto (S4). A direção e o analista de BI ficam fora do ciclo semanal: entram na mudança de modelo ou de limiar (#ref(<tab-4-9>)). O registo das decisões sobre os alertas fica fora do sistema, como no piloto da #ref(<sec-2-5>). Nas aulas (PL02 2.5), o BPMN modela a ingestão, como na #ref(<sec-6-6>); aqui, a mesma técnica é estendida a um processo de negócio.

#figure(image("../figuras/fig4_2_bpmn_ciclo_semanal.png", width: 100%), caption: legenda(sep: [. ])[Ciclo semanal de decisão da ZAZA (proposto)][Uma raia por perfil que intervém na semana. O ciclo começa à segunda-feira, depois do fecho da semana; o engenheiro de dados confirma as cargas, e as revisões dos perfis correm em paralelo. Ampliada no #ref(<anexo-d>).]) <fig-4-ciclo-semanal>
== Rastreabilidade
<sec-4-9>
A #ref(<tab-4-12>) resume o estado dos 35 requisitos. São os 33 que existiam a 10/11/2026, já com o RSD7 e o RO8 da D-12, mais os RO9 e RO10, formalizados a 11/12/2026 para as Fases 10 e 9. O detalhe de cada um, com a evidência, está nas Tabelas #ref(<tab-4-4>, supplement: none) a #ref(<tab-4-7>, supplement: none). Os estados são os de 15/12/2026. A 11/12/2026 eram 30 implementados, 2 parciais (RC8 e RM9) e 3 não implementados (RO7, RM7 e RM8). Os requisitos não mudaram: mudou o código, com o RM9 completo para o corte operacional (14/12/2026), as cópias de segurança (ADR-0024), o agendamento, o aviso de falhas e a monitorização (ADR-0025) e o procedimento de eliminação do RC8.

#block(breakable: false)[#figure(kind: table, caption: [Estado dos requisitos (15/12/2026)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Tipo], [Total], [Implementados], [Parciais], [Não implementados],),
    table.hline(),
    [RSD], [7], [7], [0], [0],
    [RO], [10], [9], [1 (RO7)], [0],
    [RC], [9], [8], [1 (RC8)], [0],
    [RM], [9], [7], [2 (RM7, RM8)], [0],
    [#strong[Total]], [#strong[35]], [#strong[31]], [#strong[4]], [#strong[0]],
  )]

] <tab-4-12>]
Todos os requisitos #strong[Must] estão implementados, exceto um, que está parcial:

- #strong[RC8:] o procedimento de eliminação de um titular e a lista de supressão estão feitos e testados em bases temporárias, mas não foram aplicados ao sistema académico. A janela de retenção continua proposta (P-03), e a base jurídica, a finalidade e os prazos de conservação são decisões da organização, por tomar.

Os outros três requisitos parciais têm prioridade Could:

- #strong[RO7:] a tarefa semanal regista-se no agendador do sistema operativo, e as falhas ficam visíveis num cartão e num código de saída; falta a notificação ativa, e o registo real da tarefa não foi ensaiado;
- #strong[RM7:] a monitorização é só retrospetiva, sobre as previsões já avaliadas; faltam previsões prospetivas guardadas sem reescrita e uma regra de revisão validada;
- #strong[RM8:] há cópias lógicas com teste de restauro, no mesmo disco; falta o servidor próprio para os metadados do Metabase, e a execução sobre as bases principais estava por fazer a 15/12/2026.

O #strong[RM9] passou a implementado com o âmbito escrito na #ref(<tab-4-7>): os 5 modelos de produto do corte operacional ficam guardados e versionados; os dos cortes de avaliação e os da previsão por atributo são retreinados em cada execução (limitações técnicas, #ref(<sec-9-2>)).

Nenhum requisito ficou por implementar. Até 11/12/2026, os requisitos em falta eram justificados por fazerem sentido «apenas num sistema em produção». Esse argumento deixou de se aplicar ao que foi feito, e o que falta nos parciais tem três razões diferentes:

- #strong[infraestrutura] que um protótipo num só computador não tem: um canal de correio ou de mensagens para notificar (RO7), um segundo servidor para os metadados e um suporte fora do computador para as cópias (RM8);
- #strong[números publicados:] as previsões prospetivas (RM7) obrigariam a mudar a previsão por atributo e a reexecutar a análise, o que muda os números publicados (ADR-0025); sem dados posteriores a fevereiro de 2020, seriam ainda uma simulação;
- #strong[decisões da organização:] a base jurídica, a finalidade e os prazos de conservação (RC8).

#figure(kind: table, caption: [Ligação entre os RSD, a implementação e os testes])[

#nota[O Metabase só lê objetos do esquema `dw` (papel `metabase_leitura`). A coluna «Origem dos cálculos» indica onde os resultados são produzidos, e a coluna «Publicação no Metabase» indica o que o dashboard lê. Os critérios de aceitação foram escritos a posteriori, a 15/12/2026, a partir dos testes que já existiam: cada um diz que condição verifica o teste indicado. #strong[Aceitação pelo utilizador: não realizada], porque os perfis de negócio não têm utilizadores reais (#ref(<sec-4-2>)). Em todos os RSD, os 49 cartões executam e devolvem dados (`test_sete_dashboards_criados_e_todos_os_cartoes_com_dados`).]

#align(center)[#table(
    columns: (auto, 0.75fr, 1.25fr, 1.35fr, 2fr),
    align: (left,left,left,left,left,),
    table.header([RSD], [Dashboard], [Origem dos cálculos], [Publicação no Metabase], [Critério de aceitação (teste)],),
    table.hline(),
    [RSD1], [1 (8 cartões)], [`src/analise/indicadores.py`], [`dw.fact_tendencia_atributo`], [as subidas e quedas anómalas e o ranking do dashboard são iguais aos do DW (77 subidas, 115 quedas), e a intensidade é igual às unidades dos pares ativos a dividir pelos pares ativos (`test_tendencias_iguais_ao_dw`, `test_fact_tendencia_atributo`)],
    [RSD2], [2 (10 cartões)], [`src/analise/deteccao_precoce.py` (tabelas de trabalho em `ml`)], [`dw.fact_previsao` (nível produto), `dw.vw_avaliacao_modelo`], [o dashboard mostra os 1~887 produtos e as métricas de `ml.avaliacao_deteccao`\; a precisão dos alertas aparece separada da precisão de ordenação, cada uma igual à sua definição (`test_detecao_igual_ao_dw`, `test_precisao_dos_alertas_distinta_da_precisao_de_ordenacao`)],
    [RSD3], [3 (6 cartões)], [`src/analise/previsao.py` e `deteccao_precoce.py`], [`dw.fact_previsao` (níveis atributo e produto, em consultas separadas)], [o valor observado é a intensidade do DW, e nenhuma consulta mistura os níveis atributo e produto (`test_previsoes_por_atributo_iguais_ao_dw`, `test_niveis_de_previsao_nunca_misturados`)],
    [RSD4], [4 (5 cartões)], [`src/analise/avaliacao.py` → `ml.comparacao_atributo` (IC por #emph[bootstrap])], [`dw.vw_comparacao_modelos` (vista sobre `ml.comparacao_atributo`, com rótulos de validade), `dw.vw_avaliacao_modelo`], [a tabela publicada é igual à comparação da Fase 6, e a vista de avaliação é igual às métricas calculadas em Python (`test_avaliacao_igual_a_comparacao_da_fase6`, `test_vista_de_avaliacao_igual_as_metricas_python`)],
    [RSD5], [5 (5 cartões)], [ETL (#ref(<cap-6>)) e `indicadores.py`], [`dw.fact_interesse_pesquisa`, `dw.fact_tendencia_atributo`, `dw.vw_taloes_semanais_atributo`, `dw.vw_relatorio_semanal_atributo`], [talões e relatório iguais aos factos e nunca na mesma consulta; o texto do dashboard avisa que a utilidade do Google Trends não foi demonstrada (`test_taloes_e_relatorio_separados_e_iguais_aos_factos`, `test_taloes_e_relatorio_nunca_na_mesma_consulta`, `test_textos_explicam_fontes_validade_e_google_trends`)],
    [RSD6], [6 (9 cartões)], [controlo do ETL e da análise (`ctl`)], [`dw.vw_qualidade_quarentena`, `dw.vw_qualidade_cargas`, `dw.vw_qualidade_watermark` (agregados sobre `ctl`)], [quarentena, cargas e watermarks iguais ao controlo, sem nenhum watermark depois da data de referência (`test_qualidade_igual_ao_controlo`)],
    [RSD7], [7 (4 cartões)], [`database/dw/15_vista_loja_semana.sql`: agrega `dw.fact_compra` e `dw.fact_reposicao` por loja e semana, com os produtos em alerta do M2 (`dw.fact_previsao`)], [`dw.vw_loja_semana` (sem identificadores de clientes)], [uma linha por loja e semana, com as somas dos factos e sem colunas de clientes; cada perfil vê só os seus dashboards (`test_vista_loja_semana_reconcilia_com_os_factos`, `test_cada_perfil_ve_so_os_seus_dashboards`)],
  )]

] <tab-4-13>
As vistas publicadas leem as tabelas de que dependem com os privilégios do seu dono e devolvem só agregados: as de qualidade e a das execuções falhadas leem o `ctl`, a de comparação lê o `ml`, e a `dw.vw_loja_semana` lê `dw.fact_compra`, `dw.fact_reposicao` e `dw.dim_loja`. O papel `metabase_leitura` só tem `SELECT` nos 17 objetos publicados, e não nessas tabelas (RC6).
