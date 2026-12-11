// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap4_requisitos.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Levantamento de Requisitos e Perfis de Utilização
<cap-4>
Este capítulo apresenta:

- o plano de levantamento de requisitos, para o sistema e para cada processo (4.1);
- o método efetivamente seguido neste trabalho (4.2);
- os perfis de utilização (4.3);
- os requisitos de suporte à decisão, RSD (4.4);
- os requisitos operacionais (RO), de controlo (RC) e de manutenção (RM) (4.5);
- os requisitos por processo (4.6);
- as matrizes perfil × processo e perfil × requisito (4.7);
- as áreas operacionais da empresa (4.8);
- a rastreabilidade entre requisitos, implementação e testes (4.9).

== Plano de levantamento de requisitos
<sec-4-1>
O enunciado pede um plano de levantamento de requisitos para o sistema e para cada processo de manipulação de dados. Esta secção descreve esse plano tal como seria executado na empresa, com acesso às pessoas de cada perfil de utilização (4.3). O plano segue o ciclo de vida de um sistema de #emph[data warehouse] e #emph[business intelligence] descrito por Kimball e Ross (2013): os requisitos partem das decisões de negócio de cada perfil e só depois se traduzem em fontes, processos, indicadores e dashboards. A #ref(<sec-4-2>) explica como o plano foi executado neste trabalho, sem acesso à empresa.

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
#strong[Ligação ao resto do capítulo.] Os artefactos do plano correspondem às secções seguintes: as necessidades por perfil, à #ref(<tab-4-3>)\; o documento de requisitos, às Tabelas #ref(<tab-4-4>, supplement: none) a #ref(<tab-4-8>, supplement: none)\; as matrizes, às Tabelas #ref(<tab-4-9>, supplement: none) e #ref(<tab-4-10>, supplement: none)\; a matriz de rastreabilidade, à #ref(<sec-4-9>). Os critérios de aceitação são verificados pelos testes de cada fase do projeto (#ref(<cap-8>)).

#strong[Riscos do levantamento e mitigação:]

- pedidos que os dados não suportam (por exemplo, margens ou vendas totais): identificados na etapa 1 e classificados como Won\'t, com a razão;
- perfis com pouca disponibilidade: sessões curtas e validação dos protótipos à distância;
- requisitos que só aparecem com os primeiros resultados: tratados na etapa 6, com avaliação do impacto.

== Método efetivamente seguido
<sec-4-2>
Neste trabalho não houve acesso à empresa. O plano da #ref(<sec-4-1>) foi, por isso, executado através de análise documental e dos dados, e as etapas que dependem de pessoas foram substituídas assim:

- #strong[Preparação e análise documental (etapa 1):] feita, com as cinco fontes descritas a seguir.
- #strong[Entrevistas por perfil (etapa 2):] substituídas pela análise exploratória dos dados e pela proposta de perfis plausíveis para uma retalhista de moda (4.3).
- #strong[Consolidação e priorização (etapa 3):] requisitos formalizados e prioridades MoSCoW atribuídas pelo grupo na redação deste capítulo.
- #strong[Prototipagem e validação (etapa 4):] dashboards construídos na Fase 7 e verificados por testes automáticos; não houve validação por utilizadores reais.
- #strong[Formalização (etapa 5):] capítulo aprovado pelo grupo a 31/10/2026.
- #strong[Gestão de alterações (etapa 6):] decisões registadas em `docs/decisoes.md` e, a partir de 09/11/2026, em ADR (`docs/decisoes/`).

=== Fontes do levantamento
#strong[Não houve entrevistas nem contacto com a Nuna Lie.] Os requisitos foram levantados por #strong[análise documental e dos dados], a partir de cinco fontes:

+ #strong[Enunciado do trabalho:] define o objetivo (deteção precoce de tendências e previsão da procura) e os elementos obrigatórios.
+ #strong[Conteúdo do Visuelle 2.0:] determina que decisões podem ser apoiadas com os dados existentes e quais não podem. Por exemplo, não há preços absolutos, custos nem atributos das lojas.
+ #strong[Análise exploratória] (`notebooks/analise_exploratoria/`): mostrou que sinais têm valor (talões das primeiras semanas, momentum) e quais não têm. Não mostraram valor o Google Trends e os dados meteorológicos incluídos no Visuelle 2.0. A meteorologia foi testada só nessa análise (`teste3_meteorologia.py`\; decisão D10) e não entra no sistema.
+ #strong[Materiais das aulas (PL01--PL04; Universidade do Minho, 2026b):] mapeamentos, validações, watermarks, quarentena e BPMN.
+ #strong[Projeto de referência NextByte (2025/26):] estrutura dos requisitos (RSD, RO, RC, RM) e um dashboard por requisito.

Os perfis e os requisitos são, portanto, #strong[propostos para o cenário académico]. Representam necessidades plausíveis de uma retalhista de moda, não necessidades confirmadas pela empresa.

=== Momento em que foram definidos
#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Elemento], [Quando foi definido], [Documento],),
    table.hline(),
    [Perfis de utilização], [proposta técnica, 30/10/2026], [`docs/proposta_tecnica.md`],
    [RSD1--RSD6], [Fase 7, 31/10/2026, ao construir os dashboards], [`docs/fase7_metabase.md` §6],
    [RSD7, e o RO8 completo], [decisão D-12 da auditoria, 10/11/2026], [`docs/decisoes/ADR-0020-vista-loja-e-perfis-metabase.md`],
    [Regras de qualidade (Q01--Q10) e anti-fuga (C1)], [plano e Fases 2--5, 30--31/10/2026], [`docs/decisoes.md`, documentação de cada fase],
    [RO, RC e RM], [#strong[formalizados na redação deste capítulo] (31/10/2026), a partir das regras e decisões já implementadas], [este capítulo],
    [Prioridades MoSCoW], [atribuídas na redação deste capítulo], [este capítulo],
  )]

Os RO, RC e RM descrevem, em grande parte, propriedades que o sistema já tinha quando foram escritos. Não são apresentados como requisitos levantados antes da implementação. Cada um indica se está #strong[implementado], #strong[parcialmente implementado] ou se é apenas uma #strong[proposta para um sistema em produção].

#strong[Prioridades MoSCoW:]

- #strong[Must:] indispensável para cumprir o enunciado ou para os resultados serem fiáveis.
- #strong[Should:] importante, mas o sistema funciona sem ele.
- #strong[Could:] desejável num sistema em produção.
- #strong[Won\'t (nesta versão):] fora do âmbito, por decisão ou por falta de dados.

== Perfis de utilização
<sec-4-3>
Os sete perfis seguintes são #strong[propostos para o cenário]. No projeto, os perfis técnicos foram desempenhados pelo grupo, com apoio de IA (3.2). Os perfis de negócio não têm utilizadores reais.

#figure(kind: table, caption: [Perfis de utilização])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Perfil], [Objetivo], [Decisões apoiadas], [Informação de que precisa], [Acesso proposto],),
    table.hline(),
    [#strong[Direção]], [acompanhar a procura agregada e decidir a adoção do sistema], [prioridades de coleção; confiança nos modelos], [tendências por atributo; qualidade dos modelos], [dashboards 1 e 4, só leitura],
    [#strong[Gestor de categoria]], [perceber que categorias, cores e tecidos sobem ou descem; avaliar produtos recém-lançados], [reforçar ou retirar atributos e produtos], [intensidade, crescimento, alertas de anomalia; alertas de produto aos 14 dias], [dashboards 1 e 2, só leitura],
    [#strong[Planeamento e reposição]], [antecipar a procura de curto prazo], [quantidades e momento das reposições], [previsões a 1, 4 e 8 semanas; alertas de aceleração], [dashboards 2 e 3, só leitura],
    [#strong[Marketing e CRM]], [relacionar procura dos clientes fidelizados e interesse de pesquisa], [campanhas e comunicação por atributo], [séries de procura e de Google Trends (descritivas)], [dashboard 5, só leitura],
    [#strong[Engenheiro de dados]], [manter as cargas corretas e completas], [repetir ou corrigir cargas; tratar a quarentena], [execuções, watermarks, quarentena, reconciliação], [bases de dados e dashboard 6],
    [#strong[Cientista de dados]], [desenvolver, avaliar e manter os modelos], [escolher modelos; decidir retreinos], [métricas, comparações emparelhadas, previsões vs real], [esquema `ml`, dashboards 3 e 4],
    [#strong[Analista de BI]], [manter os dashboards e apoiar os utilizadores de negócio], [alterar consultas e textos], [vistas do DW; consultas SQL versionadas], [administração do Metabase e `database/queries/`],
  )]

] <tab-4-3>
No Metabase, o acesso de cada perfil segue a #ref(<tab-4-10>), como utilizador principal ou secundário (decisão D-12). Por isso é um pouco mais largo do que a coluna «Acesso proposto»: por exemplo, o planeamento vê também os dashboards 1 e 7.

== Requisitos de suporte à decisão (RSD)
<sec-4-4>
Cada RSD corresponde a um dashboard (#ref(<cap-7>), 7.7). Os RSD1 a RSD6 foram definidos a 31/10/2026, na Fase 7, e o RSD7 a 10/11/2026 (decisão D-12).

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
    [RSD5], [Comparar a procura com o interesse de pesquisa, de forma descritiva], [marketing e CRM], [Should], [integra a fonte de natureza distinta; a utilidade preditiva não foi demonstrada], [implementado (dashboard 5), só descritivo],
    [RSD6], [Confiar nos dados: qualidade, cargas e limitações], [engenheiro de dados, analista de BI], [Should], [sem confiança nos dados, os restantes requisitos perdem valor], [implementado (dashboard 6)],
    [RSD7], [Planear a reposição por loja e semana: vendas dos talões, reposições e produtos em alerta ativos na loja], [planeamento e reposição], [Should], [a reposição é decidida loja a loja; acrescentado a 10/11/2026 (decisão D-12)], [implementado (dashboard 7, `dw.vw_loja_semana`, sem identificadores de clientes)],
  )]

] <tab-4-4>
#strong[Fora do âmbito (Won\'t nesta versão):]

- requisitos financeiros (margem, valor das vendas em euros, custo de ruturas): o dataset não tem preços absolutos nem custos;
- requisitos por região ou por tipo de loja: as lojas só têm código, sem localização nem tipo. A análise por loja individual passou a RSD7;
- requisitos sobre imagens de produto (D9).

== Requisitos operacionais, de controlo e de manutenção
<sec-4-5>
As colunas \"Estado\" e \"Evidência\" ligam cada requisito ao que existe no repositório. A #ref(<sec-4-9>) resume esta rastreabilidade.

#figure(kind: table, caption: [Requisitos operacionais (RO)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([ID], [Requisito], [Prioridade], [Estado], [Evidência],),
    table.hline(),
    [RO1], [Carregar os dados de forma incremental, por data de referência], [Must], [implementado; execução manual], [`main_etl.py --modo incremental`\; testes de equivalência (#ref(<cap-6>, supplement: [Cap.]))],
    [RO2], [Permitir repetir e retomar cargas sem duplicar dados], [Must], [implementado], [idempotência por `ON CONFLICT`\; retoma da carga inicial (I75); testes de idempotência e retoma],
    [RO3], [O ETL não escreve no sistema de origem], [Must], [implementado], [extração em transação só de leitura; teste \"origem intacta\". A restrição aplica-se ao ETL: a importação inicial (#emph[bootstrap]) escreve necessariamente em `visuelle_origem`, uma única vez],
    [RO4], [Executar a análise depois da carga, à mesma data de referência, e recusar datas inconsistentes], [Must], [implementado], [`main_analise.py`\; testes de recusas (Fases 5 e 6)],
    [RO5], [Disponibilizar os dashboards com os dados do DW à data de referência], [Should], [implementado], [os 43 cartões executam no Metabase do grupo e devolvem dados. #strong[Não houve avaliação formal de desempenho:] existe apenas um limite de 120 s por consulta, como salvaguarda, e uma otimização pontual (o cartão dos talões passou de cerca de 10 s para 0,4 s)],
    [RO6], [Correr num único computador, com os serviços acessíveis só localmente], [Must], [implementado], [Docker Compose; portas em `127.0.0.1` (I74)],
    [RO7], [Agendar as cargas e as análises semanais e notificar falhas], [Could], [#strong[não implementado] (proposta para produção)], [---],
    [RO8], [Dar a cada utilizador de negócio uma conta própria, com acesso só aos seus dashboards], [Should], [#strong[implementado] (D-12, 10/11/2026): um grupo e uma conta de demonstração por perfil; cada grupo só lê as coleções dos seus dashboards (#ref(<tab-4-10>)); os outros dashboards são recusados], [`provisionar.py` (`utilizadores_demo()`, `seguranca()`); `tests/test_fase7_metabase.py` (`test_cada_perfil_ve_so_os_seus_dashboards`); `verificar_fase7`],
  )]

] <tab-4-5>
#figure(kind: table, caption: [Requisitos de controlo (RC)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([ID], [Requisito], [Prioridade], [Estado], [Evidência],),
    table.hline(),
    [RC1], [Aplicar regras de qualidade às fontes e registar cada problema, sem apagar dados], [Must], [implementado], [regras Q01--Q10; quarentena com identidade estável (#ref(<cap-6>, supplement: [Cap.]))],
    [RC2], [Não usar informação futura em indicadores, variáveis e modelos], [Must], [implementado], [regra C1; testes de perturbação com dados reais (#ref(<cap-7>, supplement: [Cap.]))],
    [RC3], [Verificar a integridade das fontes], [Must], [implementado], [manifesto SHA-256; cópia de aterragem do Google Trends],
    [RC4], [Reconciliar o DW com a origem], [Must], [implementado], [testes de reconciliação; auditoria da Fase 8],
    [RC5], [Registar execuções, erros e watermarks], [Must], [implementado], [esquema `ctl`],
    [RC6], [Dar ao Metabase só o acesso necessário], [Must], [implementado], [papel `metabase_leitura` (14 objetos); 13 acessos recusados nos testes; partilha pública desligada],
    [RC7], [Nunca somar talões e relatório; nunca misturar níveis produto e atributo], [Must], [implementado], [medidas com nomes distintos; testes sobre vistas e consultas],
    [RC8], [Proteger os dados dos clientes], [Must], [#strong[parcial]], [O dataset não tem identificadores diretos (nome, contacto, morada). Mas o identificador de cliente é persistente: liga todas as compras do mesmo cliente e pode continuar a constituir dado pessoal (#ref(<cap-5>)). #strong[Implementado:] o identificador não é enriquecido com outros dados, e as linhas de talão não estão acessíveis no Metabase. #strong[Não implementado] (proposta para produção): base legal e finalidade documentadas, política de retenção, tratamento de pedidos de acesso e eliminação. O sistema não é apresentado como conforme com o RGPD],
    [RC9], [Mostrar a validade e as limitações junto dos resultados], [Should], [implementado], [textos dos dashboards 2 a 6; teste dos avisos obrigatórios],
  )]

] <tab-4-6>
#figure(kind: table, caption: [Requisitos de manutenção (RM)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([ID], [Requisito], [Prioridade], [Estado], [Evidência],),
    table.hline(),
    [RM1], [Recriar o sistema a partir dos scripts], [Must], [implementado], [criação por scripts (`criar_dw`, `importar_origem`, `configurar_metabase`, `provisionar`); cadeia de dados e análise reproduzida a partir de bases vazias (ambiente de desenvolvimento, 31/10/2026); sistema completo, incluindo o Metabase, recriado num clone limpo em Windows, numa stack Docker Compose isolada (auditoria de 07--08/11/2026; #ref(<cap-8>))],
    [RM2], [Evoluir o esquema do DW sem o recriar], [Should], [implementado], [`criar_dw --atualizar`\; registo em `ctl.script_sql`\; teste de atualização],
    [RM3], [Manter os dashboards como código], [Should], [implementado], [`database/queries/`, `src/metabase/`\; provisionamento idempotente],
    [RM4], [Ter testes de aceitação automáticos para cada fase], [Must], [implementado], [201 testes aprovados no computador do grupo; `verificar_faseN`],
    [RM5], [Documentar o sistema e as decisões], [Must], [implementado], [`docs/faseN_*.md`\; `decisoes.md` (D, C, I)],
    [RM6], [Treinar os modelos de forma determinística e identificar a configuração usada em cada previsão], [Should], [implementado], [`random_state = 0`\; os modelos são retreinados em cada execução; catálogo `dim_modelo` (código, versão da configuração, variáveis, alvo); cada previsão liga ao modelo e à execução],
    [RM7], [Monitorizar o desempenho dos modelos ao longo do tempo e decidir retreinos], [Could], [#strong[não implementado] (proposta para produção)], [---],
    [RM8], [Ter cópias de segurança e separar os metadados do Metabase num servidor próprio], [Could], [#strong[não implementado] (proposta para produção)], [limitação registada na Fase 7],
    [RM9], [Guardar e versionar os modelos treinados (artefactos)], [Could], [#strong[não implementado] (proposta para produção)], [os modelos não são persistidos; a pasta `modelos/` está reservada (README)],
  )]

] <tab-4-7>
== Requisitos por processo
<sec-4-6>
O enunciado pede requisitos para cada processo de manipulação de dados. A #ref(<tab-4-8>) agrupa os requisitos pelos processos apresentados no #ref(<cap-3>) (3.5). O plano de levantamento de cada processo está na #ref(<tab-4-2>).

#figure(kind: table, caption: [Requisitos por processo])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Processo], [Requisitos], [Exemplo do que é exigido],),
    table.hline(),
    [Angariação], [RC3, RM1], [fontes verificadas por SHA-256; importação reprodutível por script],
    [Integração], [RO1, RO2, RO3, RC4, RC5], [carga incremental, repetível e retomável; origem só lida pelo ETL; execuções registadas],
    [Transformação], [RC1, RC7, RM2], [regras de qualidade com quarentena; fontes e níveis nunca misturados],
    [Análise], [RSD2, RSD3, RSD4, RO4, RC2, RM6, RM7, RM9], [modelos sem informação futura, reprodutíveis e avaliados de forma comparável],
    [Visualização], [RSD1--RSD7, RO5, RO8, RC6, RC9, RM3], [um dashboard por requisito; acesso só de leitura, por perfil; avisos de validade],
  )]

] <tab-4-8>
== Matrizes de perfis
<sec-4-7>
#figure(kind: table, caption: [Matriz perfil × processo])[

Legenda: #strong[R], responsável (executa e mantém); #strong[U], utiliza os resultados; #strong[C], colabora (dá informação ou valida).

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Perfil], [Angariação], [Integração], [Transformação], [Análise], [Visualização],),
    table.hline(),
    [Direção], [], [], [], [], [U],
    [Gestor de categoria], [], [], [], [C], [U],
    [Planeamento e reposição], [], [], [], [C], [U],
    [Marketing e CRM], [], [], [], [], [U],
    [Engenheiro de dados], [R], [R], [R], [C], [C],
    [Cientista de dados], [], [], [C], [R], [C],
    [Analista de BI], [], [], [C], [U], [R],
  )]

] <tab-4-9>
Na análise, a colaboração dos perfis de negócio é #strong[proposta]: num sistema real, a validação dos alertas e das previsões pelos gestores permitiria afinar os limiares. Neste projeto não houve essa validação.

#figure(kind: table, caption: [Matriz perfil × requisito de suporte à decisão])[

Legenda: #strong[●], utilizador principal; #strong[○], utilizador secundário.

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

] <tab-4-10>
Desde a D-12 (10/11/2026), esta matriz define também o acesso no Metabase: cada perfil tem um grupo e uma conta de demonstração, que só leem os dashboards marcados na sua linha (● ou ○). A regra está em `src/metabase/dashboards.py` (`PERFIS`) e é testada entrando com cada conta.

== Áreas operacionais
<sec-4-8>
O enunciado pede que se avalie o que cada área operacional envolve em recursos, serviços e informação, e como se integra no sistema. As áreas foram #strong[inferidas a partir dos dados disponíveis]:

- os talões de clientes com cartão indicam a existência de um programa de fidelização;
- as reposições semanais por loja indicam um processo de logística e reposição;
- os códigos de 129 lojas indicam uma rede de lojas físicas.

Os recursos indicados são #strong[estimativas qualitativas de um cenário plausível], não dados da empresa. A coluna \"Integração\" distingue o que o sistema já fornece do que seria necessário acrescentar.

#figure(kind: table, caption: [Áreas operacionais])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Área], [Recursos (físicos e humanos)], [Serviços], [Informação], [Integração no sistema],),
    table.hline(),
    [Coleção e gestão de categoria], [equipa de compras e de gestão de categoria; catálogo de produtos], [definição do sortido por estação; decisão sobre reforço ou retirada de produtos], [atributos dos produtos (categoria, cor, tecido, estação); procura por atributo; alertas de produto], [#strong[existe:] `dim_produto`, `dim_atributo`, dashboards 1 e 2. #strong[Falta:] preços e margens],
    [Logística e reposição], [armazém, transporte, equipa de planeamento], [reposição semanal das lojas], [reposições por produto, loja e semana; previsões; alertas], [#strong[existe:] `fact_reposicao`, previsões (dashboards 2 e 3). #strong[Falta:] stock em loja e em armazém, prazos de fornecedores],
    [Rede de lojas], [129 lojas e as suas equipas], [venda ao cliente; registo das compras com cartão], [talões por loja; reposições por loja], [#strong[existe:] `dim_loja` (só o código), talões e reposições por loja. #strong[Falta:] localização, tipo e dimensão das lojas; vendas sem cartão],
    [Marketing e CRM], [equipa de marketing; programa de fidelização], [campanhas; gestão de clientes fidelizados], [procura dos clientes fidelizados; interesse de pesquisa (Google Trends)], [#strong[existe:] dashboard 5 (descritivo). #strong[Falta:] dados de campanhas e de comunicação; a utilidade preditiva do Google Trends não foi demonstrada],
    [Direção], [administração], [definição da estratégia; aprovação de investimentos], [indicadores agregados; qualidade dos modelos], [#strong[existe:] dashboards 1 e 4. #strong[Falta:] indicadores financeiros],
    [Sistemas de informação e dados], [servidor ou computador com Docker; equipa de dados (engenharia, ciência de dados, BI)], [operação das cargas, da análise e dos dashboards], [fontes, controlo de execuções, quarentena], [#strong[existe:] todo o sistema descrito nos Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-7>, supplement: none) e o dashboard 6. #strong[Proposto:] agendamento, monitorização dos modelos, cópias de segurança (RO7, RM7, RM8)],
  )]

] <tab-4-11>
Em todas as áreas, a informação de vendas vem dos talões de clientes fidelizados ou do relatório de vendas, que é um subconjunto selecionado. Nenhuma fonte representa o total de vendas da empresa (#ref(<cap-5>)).

== Rastreabilidade
<sec-4-9>
A #ref(<tab-4-12>) resume o estado dos 33 requisitos, já com o RSD7 e o RO8 da D-12 (10/11/2026). O detalhe de cada um, com a evidência, está nas Tabelas #ref(<tab-4-4>, supplement: none) a #ref(<tab-4-7>, supplement: none).

#figure(kind: table, caption: [Estado dos requisitos])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Tipo], [Total], [Implementados], [Parciais], [Não implementados (propostas para produção)],),
    table.hline(),
    [RSD], [7], [7], [0], [0],
    [RO], [8], [7], [0], [1 (RO7)],
    [RC], [9], [8], [1 (RC8)], [0],
    [RM], [9], [6], [0], [3 (RM7, RM8, RM9)],
    [#strong[Total]], [#strong[33]], [#strong[28]], [#strong[1]], [#strong[4]],
  )]

] <tab-4-12>
Todos os requisitos #strong[Must] estão implementados, exceto um, que está parcial:

- #strong[RC8:] a política de retenção e os pedidos de eliminação ficam como proposta para produção.

Os requisitos não implementados têm todos prioridade Could e fazem sentido apenas num sistema em produção.

#figure(kind: table, caption: [Ligação entre os RSD, a implementação e os testes])[

O Metabase só lê objetos do esquema `dw` (papel `metabase_leitura`). A coluna \"Origem dos cálculos\" indica onde os resultados são produzidos, e a coluna \"Publicação no Metabase\" indica o que o dashboard lê.

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([RSD], [Dashboard], [Origem dos cálculos], [Publicação no Metabase], [Testes],),
    table.hline(),
    [RSD1], [1 (8 cartões)], [`src/analise/indicadores.py`], [`dw.fact_tendencia_atributo`], [consistência com o DW (77 subidas, 115 quedas); recálculo independente dos indicadores],
    [RSD2], [2 (10 cartões)], [`src/analise/deteccao_precoce.py` (tabelas de trabalho em `ml`)], [`dw.fact_previsao` (nível produto), `dw.vw_avaliacao_modelo`], [1 887 produtos; métricas iguais a `ml.avaliacao_deteccao`\; precisão dos alertas ≠ precisão de ordenação],
    [RSD3], [3 (6 cartões)], [`src/analise/previsao.py` e `deteccao_precoce.py`], [`dw.fact_previsao` (níveis atributo e produto, em consultas separadas)], [valor observado = intensidade do DW; níveis nunca misturados],
    [RSD4], [4 (5 cartões)], [`src/analise/avaliacao.py` → `ml.comparacao_atributo` (IC por #emph[bootstrap])], [`dw.vw_comparacao_modelos` (vista sobre `ml.comparacao_atributo`, com rótulos de validade), `dw.vw_avaliacao_modelo`], [tabela publicada igual à comparação da Fase 6; vista de avaliação igual ao Python],
    [RSD5], [5 (5 cartões)], [ETL (#ref(<cap-6>)) e `indicadores.py`], [`dw.fact_interesse_pesquisa`, `dw.fact_tendencia_atributo`, `dw.vw_taloes_semanais_atributo`, `dw.vw_relatorio_semanal_atributo`], [talões e relatório iguais aos factos e em consultas separadas; aviso de utilidade não demonstrada],
    [RSD6], [6 (9 cartões)], [controlo do ETL e da análise (`ctl`)], [`dw.vw_qualidade_quarentena`, `dw.vw_qualidade_cargas`, `dw.vw_qualidade_watermark` (agregados sobre `ctl`)], [quarentena, cargas e watermarks iguais ao controlo],
  )]

] <tab-4-13>
As vistas sobre `ml` e `ctl` leem estes esquemas com os privilégios do seu dono e devolvem só agregados. O papel `metabase_leitura` não tem acesso direto a `ml` nem a `ctl`.
