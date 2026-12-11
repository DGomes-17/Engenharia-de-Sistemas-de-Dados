// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap3_planeamento.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Planeamento e Caracterização Global do Sistema
<cap-3>
Este capítulo apresenta:

- o cenário do projeto e os intervenientes considerados (3.1);
- a metodologia de desenvolvimento por fases (3.2);
- o cronograma previsto e o real (3.3);
- a arquitetura global e as tecnologias (3.4);
- os processos principais do sistema (3.5);
- os objetivos mensuráveis e o seu estado (3.6).

O pormenor técnico de cada componente está nos Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-7>, supplement: none). A justificação das ferramentas fica para o #ref(<cap-8>).

== Cenário e intervenientes
<sec-3-1>
=== Cenário
O trabalho é um #strong[projeto académico] que usa como caso de estudo a Nuna Lie, retalhista italiana de moda #emph[fast fashion]. Os dados vêm do Visuelle 2.0, um conjunto de dados público publicado com dados reais da empresa. #strong[Não houve contacto com a Nuna Lie.] Os intervenientes, os perfis de utilização e os requisitos foram inferidos a partir dos dados, do enunciado e da análise exploratória. Descrevem um cenário plausível, não a organização real da empresa.

O problema proposto tem duas partes:

+ #strong[Detetar cedo] os produtos e os atributos (categoria, cor, tecido) cuja procura está a acelerar.
+ #strong[Prever a procura] a curto prazo, para apoiar decisões de reposição e de sortido.

=== Intervenientes
#figure(kind: table, caption: [Intervenientes considerados no cenário])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Interveniente], [Papel no cenário], [Natureza],),
    table.hline(),
    [Direção da empresa], [patrocinador; decide a adoção do sistema e acompanha a procura agregada], [papel proposto],
    [Gestão de categoria], [acompanha tendências por atributo; avalia produtos recém-lançados], [papel proposto],
    [Planeamento e reposição], [usa as previsões e os alertas para decidir reposições], [papel proposto],
    [Marketing e CRM], [consulta o interesse de pesquisa e a procura dos clientes fidelizados], [papel proposto],
    [Equipa de dados (engenharia de dados, ciência de dados, análise BI)], [constrói, opera e mantém o sistema], [papel proposto; no projeto, desempenhado pelo grupo],
    [Equipa do projeto], [grupo de estudantes do MIA: \[nomes dos membros a inserir\]], [real],
    [Docente da unidade curricular], [define o enunciado, o modelo do relatório e avalia], [real],
    [Fornecedores de dados], [autores do Visuelle 2.0 (dados da empresa e séries do Google Trends)], [real; acesso só ao conjunto público],
  )]

] <tab-3-1>
Os perfis de utilização, com as necessidades de informação de cada um, são caracterizados no #ref(<cap-4>).

== Metodologia de desenvolvimento
<sec-3-2>
O desenvolvimento seguiu uma abordagem #strong[incremental por fases]. O plano foi aprovado a 30/10/2026 (`docs/plano_implementacao.md`), depois de quatro atividades de preparação:

- análise do enunciado (Universidade do Minho, 2026a), dos materiais das aulas práticas (Universidade do Minho, 2026b; Universidade do Minho, s.d.) e do projeto de referência NextByte (Grupo de trabalho NextByte, s.d.);
- escolha do conjunto de dados, entre várias alternativas;
- análise exploratória (`notebooks/analise_exploratoria/`);
- proposta técnica inicial (`docs/proposta_tecnica.md`).

A proposta técnica foi depois simplificada no plano: 6 factos em vez de 10. O documento mantém um aviso de que foi substituído.

=== Ciclo de cada fase
Cada fase seguiu o mesmo ciclo:

+ #strong[Âmbito e critérios definidos no plano:] objetivo, ficheiros e testes de aceitação.
+ #strong[Implementação] e testes no ambiente de desenvolvimento (Linux).
+ #strong[Validação no computador do grupo] (Windows, Docker Desktop), com os mesmos testes e um script de verificação só de leitura (`verificar_faseN`).
+ #strong[Aprovação pelo grupo] antes de avançar para a fase seguinte.
+ #strong[Registo:] decisões em `docs/decisoes.md`, documentação da fase (`docs/faseN_*.md`), registo de progresso e folha de acompanhamento (`acompanhamento_projeto.xlsx`).

As decisões ficaram numeradas: D1--D10 (iniciais), C1--C3 (critérios transversais, como a regra anti-fuga) e I1--I75 (implementação). Isto permite rastrear cada escolha até à sua justificação. A Fase 8 começou por uma #strong[auditoria técnica interna] do sistema completo (`docs/auditoria_fase8.md`). Os dados, os indicadores e as métricas foram recalculados e reconciliados com scripts próprios (`docs/auditoria/a1` a `a6`), que só usam a configuração e a ligação às bases e não reutilizam o código do ETL nem dos modelos. O script `a7`, acrescentado na revisão do #ref(<cap-7>), é diferente: testa por perturbação o próprio código das variáveis D+14. A auditoria não foi feita por uma entidade externa ao projeto. As correções aprovadas foram aplicadas antes de escrever o relatório.

=== Utilização de inteligência artificial
O projeto recorreu de forma #strong[substancial] a ferramentas de inteligência artificial generativa:

- #strong[Claude (Anthropic):] proposta de arquitetura e de plano, escrita do código do ETL, dos modelos e dos dashboards, escrita dos testes, execução das análises e da auditoria, e redação da documentação e do relatório. O \"ambiente de desenvolvimento\" referido neste relatório é o ambiente de execução usado pelo Claude.
- #strong[ChatGPT (OpenAI):] revisão crítica de propostas e resultados e apoio à tomada de decisões.

O papel do grupo foi definir e acompanhar o âmbito, analisar as propostas, decidir (cada fase só avançou com aprovação explícita) e validar o sistema no seu próprio computador, onde correu as cargas, os testes e as verificações. A implementação não foi, portanto, inteiramente manual. A responsabilidade pelas decisões e pelo conteúdo entregue é do grupo. A forma final desta declaração seguirá as regras da unidade curricular e as orientações do docente.

#figure(kind: table, caption: [Fases do projeto])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Fase], [Objetivo], [Principal critério de aceitação (definido no plano)],),
    table.hline(),
    [0], [Repositório, Docker Compose com 2 PostgreSQL, configuração], [serviços saudáveis; configuração inválida recusada; CSV intactos],
    [1], [Base de origem `visuelle_origem` a partir dos 4 CSV internos], [contagens e somas iguais aos CSV; problemas de qualidade preservados; SHA-256 inalterado],
    [2], [DW: esquemas, controlo e dimensões], [96 atributos com correspondência no Google Trends; chaves únicas; membros especiais],
    [3], [ETL dos factos internos com carga incremental simulada], [incremental = carga única; idempotência; nada posterior à referência; reconciliação],
    [4], [Integração do Google Trends], [220 × 96 valores; 660 nulos distintos dos zeros; nenhuma semana por terminar],
    [5], [Indicadores de tendência e deteção precoce], [anti-fuga com dados reais; revalidação dos resultados exploratórios; anomalia em março de 2020],
    [6], [Previsão por atributo e avaliação], [sazonal ingénuo reproduz o MAE exploratório; anti-fuga; métricas por nível],
    [7], [Metabase e dashboards], [todas as consultas devolvem dados; um dashboard por requisito],
    [8], [Auditoria, documentação e relatório], [auditoria aprovada; relatório completo; validação de ponta a ponta a partir de bases vazias],
  )]

] <tab-3-2>
== Cronograma
<sec-3-3>
=== Planeamento
O plano de 30/10/2026 fixou um prazo para cada fase até à entrega, a 20/12/2026, cerca de 7 semanas (folha \"Plano de fases\" de `acompanhamento_projeto.xlsx`). Os prazos foram propostos com assistência de IA e aprovados pelo grupo. As atividades de preparação (3.2) aconteceram antes dessa data, mas as datas exatas não ficaram registadas nos documentos do projeto. Por isso não aparecem no cronograma com datas.

=== Execução
A execução foi muito mais rápida do que o previsto. As Fases 0 a 7 ficaram concluídas e validadas no computador do grupo entre 30 e 31/10/2026, bastante antes dos prazos previstos (#ref(<fig-3-1>), #ref(<tab-3-3>)). Contribuíram para isso quatro fatores:

- a utilização intensiva de IA generativa na escrita do código, dos testes e da documentação (3.2);
- a análise exploratória e o desenho do modelo já estavam feitos antes do plano;
- o conjunto de dados é estático e de dimensão moderada;
- o âmbito foi simplificado no plano (por exemplo, menos factos, sem imagens e sem tecnologias desnecessárias).

#figure(image("../figuras/fig3_1_cronograma.png", width: 100%), caption: [Cronograma: prazos previstos e conclusão real das fases]) <fig-3-1>

#figure(kind: table, caption: [Prazos previstos e datas reais de conclusão])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Fase], [Prazo previsto], [Conclusão real], [Validação no computador do grupo],),
    table.hline(),
    [0], [30/10/2026], [30/10/2026], [24/24 testes],
    [1], [05/11/2026], [30/10/2026], [63 passed],
    [2], [10/11/2026], [30/10/2026], [97 passed],
    [3], [19/11/2026], [31/10/2026], [114 passed],
    [4], [22/11/2026], [31/10/2026], [137 passed; `verificar_fase4` 30/30],
    [5], [02/12/2026], [31/10/2026], [154 passed; `verificar_fase5` 18/18],
    [6], [09/12/2026], [31/10/2026], [166 passed; `verificar_fase6` 13/13],
    [7], [14/12/2026], [31/10/2026], [32 testes da Fase 7; `verificar_fase7` 12/12],
    [8], [20/12/2026], [em curso], [bateria rápida completa: 201 passed (31/10/2026)],
  )]

] <tab-3-3>
Os números de testes são cumulativos: cada fase acrescentou os seus testes aos das anteriores.

=== Trabalho por concluir (Fase 8)
Para a entrega de 20/12/2026 falta:

- preparar a bibliografia consolidada, os anexos e a montagem do relatório. Os Capítulos #ref(<cap-1>, supplement: none) a #ref(<cap-10>, supplement: none) estão escritos e aprovados pelo grupo (31/10/2026);
- formatar o relatório segundo o modelo do docente, quando estiver disponível.

A recriação do Metabase num ambiente isolado não foi feita. Fica como limitação conhecida da validação de ponta a ponta (Capítulos #ref(<cap-8>, supplement: none) e #ref(<cap-9>, supplement: none)), não como tarefa obrigatória antes da entrega. A cadeia de dados e análise já foi reproduzida a partir de bases vazias a 31/10/2026.

As datas destas tarefas serão definidas pelo grupo.

== Arquitetura global e tecnologias
<sec-3-4>
A #ref(<fig-3-2>) mostra os componentes do sistema e os serviços de que dependem. Todo o sistema corre num único computador:

- as bases de dados e o Metabase correm em contentores Docker, com as portas publicadas apenas em `127.0.0.1`\;
- os processos de carga e análise são programas em Python, executados a pedido.

#figure(image("../figuras/fig3_2_arquitetura_global.png", width: 100%), caption: [Arquitetura global: componentes e serviços]) <fig-3-2>

#figure(kind: table, caption: [Serviços])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Serviço (Compose)], [Tecnologia], [Função], [Porta por omissão],),
    table.hline(),
    [`postgres_origem`], [PostgreSQL 16 (Docker)], [sistema operacional simulado: os 4 CSV internos em modelo relacional (#ref(<cap-5>)), na base `visuelle_origem`], [15434],
    [`postgres_dw`], [PostgreSQL 16 (Docker)], [#emph[data warehouse] em 5 camadas (base `visuelle_dw`) e base de metadados do Metabase (`metabase_app`)], [15433],
    [`metabase`], [Metabase v0.58.38 (Docker)], [dashboards; lê o DW com o papel `metabase_leitura`], [13000],
  )]

] <tab-3-4>
As portas ficam fora das dos laboratórios da UC e da gama dinâmica do Windows, e mudam-se no `.env`. Os contentores chamam-se `visuelle-<serviço>-1` (decisão D-07, ADR-0015).

#figure(kind: table, caption: [Componentes de software])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Componente], [Ficheiros], [Função],),
    table.hline(),
    [Preparação (#emph[bootstrap])], [`src/bootstrap/`], [importação única dos CSV para a origem; criação e atualização do DW; papel e base do Metabase],
    [ETL], [`src/main_etl.py`, `src/etl/`], [carga das dimensões, dos factos internos e do Google Trends (#ref(<cap-6>))],
    [Análise], [`src/main_analise.py`, `src/analise/`], [indicadores, deteção precoce, previsão e avaliação (#ref(<cap-7>))],
    [Dashboards como código], [`database/queries/`, `src/metabase/`], [43 consultas SQL e a sua publicação pela API do Metabase],
    [Controlo e verificação], [`src/utils/`, `tests/`], [execuções, watermarks e quarentena; testes de aceitação e verificações só de leitura],
  )]

] <tab-3-5>
#strong[Tecnologias:]

- #strong[Bases de dados:] PostgreSQL 16.
- #strong[Python:] pandas, NumPy e SciPy (transformação e cálculo), SQLAlchemy e psycopg2 (acesso às bases), scikit-learn e statsmodels (modelos), python-dotenv (configuração), pytest (testes).
- #strong[Visualização:] Metabase v0.58.38.
- #strong[Execução:] Docker Compose.

Ficaram de fora, por não haver necessidade concreta: MongoDB, Spark, Kafka, processamento de imagens e geração de dados sintéticos (decisões fixadas no plano de 30/10/2026; D9 e D10 em `decisoes.md`).

À data de referência 2020-02-24, a base de origem ocupa cerca de 863 MB e o DW cerca de 1,8 GB.

== Processos principais
<sec-3-5>
O enunciado pede que o plano considere os processos de angariação, transformação, integração, visualização e análise de dados. No sistema, estes processos encadeiam-se como mostra a #ref(<fig-3-3>). O controlo das execuções e da qualidade é transversal a todos.

#figure(image("../figuras/fig3_3_processos.png", width: 100%), caption: [Processos principais do sistema]) <fig-3-3>

#figure(kind: table, caption: [Processos, componentes e execução])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Processo], [Entrada → saída], [Componente], [Execução no projeto], [Execução proposta num sistema em produção], [Detalhe],),
    table.hline(),
    [Angariação], [CSV do Visuelle 2.0 → `visuelle_origem`], [`importar_origem.py`], [uma vez, com verificação SHA-256], [as fontes seriam os sistemas da empresa], [#ref(<cap-5>, supplement: [Cap.])],
    [Integração], [origem e CSV externo → `raw`], [`main_etl.py` (extração)], [a pedido, com data de referência simulada], [semanal, depois do fecho da semana], [#ref(<cap-6>, supplement: [Cap.])],
    [Transformação], [`raw` → `stg` → `dw`], [`main_etl.py` (transformação e carga)], [na mesma execução], [idem], [#ref(<cap-6>, supplement: [Cap.])],
    [Análise], [factos do DW → `dw` e `ml`], [`main_analise.py`], [a pedido, depois do ETL, à mesma referência], [semanal, depois do ETL], [#ref(<cap-7>, supplement: [Cap.])],
    [Visualização], [`dw` → dashboards], [Metabase + `provisionar.py`], [consulta interativa], [idem], [#ref(<cap-7>, supplement: [Cap.])],
  )]

] <tab-3-6>
A coluna \"proposta num sistema em produção\" descreve um funcionamento que #strong[não foi implementado]. No projeto, as cargas e as análises são executadas manualmente, com uma data de referência que simula o dia da execução (#ref(<cap-6>)). Não há agendamento automático.

== Objetivos mensuráveis
<sec-3-6>
Os critérios técnicos de sucesso vêm dos testes de aceitação definidos no plano de 30/10/2026 (#ref(<tab-3-2>)). Os resultados dos modelos não foram fixados como metas no plano: são apresentados como resultados, com as respetivas limitações (#ref(<cap-7>)).

#figure(kind: table, caption: [Objetivos mensuráveis e estado a 31/10/2026])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Objetivo], [Critério], [Resultado], [Estado],),
    table.hline(),
    [Origem fiel às fontes], [contagens, somas e SHA-256 iguais aos CSV], [iguais (auditoria da Fase 8)], [cumprido],
    [DW reconciliado com a origem], [só diferenças explicadas por regras de qualidade], [0 diferenças por explicar], [cumprido],
    [Carga incremental correta], [incremental = carga única; repetição sem alterações], [testes de equivalência e idempotência aprovados], [cumprido],
    [Sem informação futura], [nenhum facto, variável ou previsão usa dados posteriores], [testes de perturbação aprovados], [cumprido],
    [Deteção de situações extraordinárias], [o indicador de anomalia sinaliza março de 2020], [8 de 8 cores em queda anómala (base temporária)], [cumprido],
    [Revalidação da deteção precoce], [resultados exploratórios reproduzidos ou diferenças explicadas], [M2 melhor do que M0 nos 4 cortes de 2019], [cumprido, com avaliação não independente],
    [Reprodução da referência de previsão], [sazonal ingénuo com o MAE exploratório], [igual (categoria e cor); diferença \< 0,001 (tecido)], [cumprido],
    [Visualização], [um dashboard por requisito; todas as consultas com dados], [7 dashboards (o 7.º da D-12); 47 cartões com dados; acesso por perfil], [cumprido],
    [Validação no computador do grupo], [testes de todas as fases aprovados], [bateria rápida de todas as fases: 201 passed, 0 falhas. Os 2 testes `lento` e os 5 `completo` só correram no ambiente de desenvolvimento], [cumprido (bateria rápida)],
    [Reprodutibilidade de ponta a ponta], [recriar tudo a partir de bases vazias], [cadeia de dados e análise reproduzida a partir de bases vazias, igual ao DW principal nos dados de negócio (ambiente de desenvolvimento, 31/10/2026); sistema completo, incluindo o Metabase, recriado num clone limpo em Windows, numa stack Docker Compose isolada (auditoria de 07--08/11/2026)], [cumprido],
    [Entrega], [relatório completo no modelo do docente], [---], [por fazer (20/12/2026)],
  )]

] <tab-3-7>
Os ganhos para o negócio, como a redução de ruturas ou de excesso de stock, não podem ser medidos com este conjunto de dados: não há preços absolutos nem custos. São discutidos qualitativamente no #ref(<cap-2>).
