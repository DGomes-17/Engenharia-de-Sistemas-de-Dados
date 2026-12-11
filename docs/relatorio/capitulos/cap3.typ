// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap3_planeamento.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Planeamento e Caracterização Global do Sistema
<cap-3>
Este capítulo apresenta:

- o cenário do projeto e os intervenientes considerados (3.1);
- a metodologia de desenvolvimento por fases e o registo das decisões (3.2);
- o cronograma previsto e o real, até à entrega (3.3);
- a arquitetura global e as tecnologias (3.4);
- os processos principais do sistema (3.5);
- os objetivos mensuráveis e o seu estado (3.6).

O pormenor técnico de cada componente está nos Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-7>, supplement: none). A justificação das ferramentas fica para o #ref(<cap-8>).

== Cenário e intervenientes
<sec-3-1>
=== Cenário
O trabalho é um #strong[projeto académico]. A empresa do cenário é a #strong[ZAZA], uma cadeia de moda #emph[fast fashion] idealizada pelo grupo, com lojas físicas e loja online (ADR-0017). Os dados são reais: vêm do Visuelle 2.0, um conjunto de dados público com as vendas da retalhista italiana Nuna Lie (Skenderi et al., 2022). A ZAZA dá nome ao cenário sem inventar dados: todos os números deste relatório saem dos dados da Nuna Lie. O nome próprio separa o que é cenário (perfis, requisitos e decisões) do que é dado real. Assim, não se atribui à Nuna Lie uma organização que não se conhece. Os identificadores técnicos mantêm o prefixo `visuelle`, porque descrevem a origem dos dados.

#strong[Não houve contacto com a Nuna Lie.] Os intervenientes, os perfis de utilização e os requisitos foram inferidos a partir dos dados, do enunciado e da análise exploratória. Descrevem um cenário plausível, não a organização real da empresa. A loja online faz parte do cenário, mas o Visuelle 2.0 não tem dados dela (#ref(<sec-4-integracao-si>)).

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
    [Direção da ZAZA], [patrocinador; decide a adoção do sistema e acompanha a procura agregada], [papel proposto],
    [Gestão de categoria], [acompanha tendências por atributo; avalia produtos recém-lançados], [papel proposto],
    [Planeamento e reposição], [usa as previsões e os alertas para decidir reposições, também loja a loja], [papel proposto],
    [Marketing e CRM], [consulta o interesse de pesquisa e a procura dos clientes fidelizados], [papel proposto],
    [Equipa de dados (engenharia de dados, ciência de dados, análise BI)], [constrói, opera e mantém o sistema], [papel proposto; no projeto, desempenhado pelo grupo],
    // NÚMERO DO GRUPO PENDENTE: acrescentar «Grupo n.º …» a esta linha quando o docente o indicar.
    [Equipa do projeto], [grupo de cinco estudantes do Mestrado em Inteligência Artificial (exceção ao número de membros autorizada pelo docente): Diogo Borges (PG64174), Diogo Gomes (PG63946), Hugo Martins (PG64175), Sérgio Carvalho (PG63711) e Tiago Mendes (PG64031)], [real],
    [Docente da unidade curricular], [define o enunciado e avalia o trabalho], [real],
    [Fornecedores de dados], [autores do Visuelle 2.0 (dados da Nuna Lie e séries do Google Trends); autores do Amazon Reviews 2023 (opiniões de clientes sobre moda; Hou et al., 2024)], [real; acesso só aos conjuntos públicos],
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

A proposta técnica foi depois simplificada no plano: 6 factos em vez de 10. O documento mantém um aviso de que foi substituído. A Fase 9 acrescentou o 7.º facto, o das opiniões por atributo (#ref(<cap-5>)). As ferramentas e as técnicas são as das aulas práticas; cada exceção tem um ADR (#ref(<tab-4-tecnicas-aulas>)).

=== Ciclo de cada fase
Cada fase seguiu o mesmo ciclo:

+ #strong[Âmbito e critérios definidos à partida:] objetivo, ficheiros e testes de aceitação, no plano (Fases 0 a 8) ou no ADR da decisão (Fases 9 e 10).
+ #strong[Implementação] e testes no ambiente de desenvolvimento (Linux, até 31/10/2026; depois, o computador Windows do grupo).
+ #strong[Validação no computador do grupo] (Windows, Docker Desktop), com os mesmos testes e um script de verificação só de leitura (`verificar_faseN`).
+ #strong[Aprovação] antes de avançar para a fase seguinte.
+ #strong[Registo:] decisões em `docs/decisoes.md` até 31/10/2026 e, a partir de 09/11/2026, em ADR (`docs/decisoes/`), com as decisões menores e o resumo de cada sessão em `docs/diario.md`\; documentação da fase (`docs/faseN_*.md`), registo de progresso e folha de acompanhamento (`acompanhamento_projeto.xlsx`).

=== Registo das decisões
As decisões ficaram em quatro séries, com prefixos diferentes. Esta separação permite seguir cada escolha até à sua justificação. Permite também distinguir o que foi decidido antes de ver os resultados do que foi decidido depois.

- #strong[D1--D10, C1--C3 e I1--I75] (`docs/decisoes.md`, até 31/10/2026): decisões iniciais, critérios transversais (como a regra anti-fuga, C1) e decisões de implementação. Ficam como registo histórico.
- #strong[D-01 a D-14] (auditoria inicial, aprovadas a 08/11/2026): respostas às lacunas que a auditoria encontrou (#ref(<tab-3-decisoes>)). Não se confundem com a série anterior: por exemplo, a D9 deixa as imagens de fora, e a D-09 acrescenta o sMAPE e o RMSE.
- #strong[ADR-0001 a ADR-0022] (`docs/decisoes/`, desde 09/11/2026): um registo por decisão estrutural, com as opções consideradas, o #emph[trade-off] que decidiu e as consequências. Os primeiros documentam, depois de tomadas, decisões das séries D, C e I, e remetem para elas. Os restantes registam decisões novas, saídas das duas auditorias.
- #strong[P-01 a P-07] (`docs/ideias.md`): propostas que esperam aprovação antes de serem implementadas. As P-04 a P-07 são o pré-registo das correções metodológicas da auditoria final. As regras de leitura foram fixadas antes da reexecução, e os resultados são apresentados como saíram, mesmo os desfavoráveis (#ref(<cap-7>)).

#figure(kind: table, caption: [Decisões da auditoria inicial (D-01 a D-14), aprovadas a 08/11/2026])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Decisão], [O que se decidiu], [Estado], [ADR],),
    table.hline(),
    [D-01a], [fonte semiestruturada: reviews da Amazon (moda), guardadas em MongoDB], [feita a 09--10/11 (Fase 9); correspondências por atributo com 96 % de precisão numa amostra], [ADR-0019, ADR-0003],
    [D-01b], [imagens do Visuelle 2.0 como fonte não estruturada], [fechada a 11/11: não fazer, porque o enunciado já está cumprido com fontes de três naturezas], [ADR-0003],
    [D-02], [velocidade em micro-lotes semanais com o ETL existente, sem Kafka], [feita a 10/11 (Fase 10)], [ADR-0005, ADR-0018],
    [D-03], [manter a deteção por produto, medir a antecedência e avaliar os alertas por atributo], [feita a 10/11], [ADR-0010],
    [D-04], [ZAZA na narrativa e na interface; identificadores técnicos mantidos], [feita a 11/11 na interface; no relatório, com este documento], [ADR-0017],
    [D-05], [manter o Metabase; pgAdmin desktop para inspeção das bases], [feita a 10/11], [ADR-0012],
    [D-06], [PDF e DOCX do relatório fora do Git, em #emph[releases]], [feita a 10/11], [ADR-0014],
    [D-07], [versões fixadas (`requirements.lock`), portas fora das dos laboratórios, sem nomes de contentor fixos], [feita a 10/11], [ADR-0015],
    [D-08], [testes unitários com dados sintéticos, CI e #emph[hook] de pré-commit], [feita a 10/11], [ADR-0016],
    [D-09], [acrescentar o sMAPE e o RMSE à avaliação da previsão], [feita a 10/11], [ADR-0011],
    [D-10], [confirmar a proveniência dos CSV (formulário oficial do HumaticsLab)], [confirmada a 09/11], [--- (`data/sources/README.md`)],
    [D-11], [ramos por tarefa, PR com lista de verificação, etiquetas `v0.9` e `v1.0`], [revista a 09/11 para um só responsável; em uso], [---],
    [D-12], [vista agregada loja × semana e acesso por perfil no Metabase (RSD7 e RO8)], [feita a 10/11], [ADR-0020],
    [D-13], [não replicar o protocolo de avaliação dos autores do Visuelle 2.0 e explicar porque não é comparável], [texto (#ref(<cap-9>))], [---],
    [D-14], [preparação da defesa: notas por componente, perguntas difíceis, roteiro da demonstração e ensaios cronometrados], [em curso; ensaios até 18/12], [---],
  )]

] <tab-3-decisoes>
=== Auditorias
A Fase 8 começou por uma #strong[auditoria técnica interna] do sistema completo (`docs/auditoria_fase8.md`). Os dados, os indicadores e as métricas foram recalculados e reconciliados com scripts próprios (`docs/auditoria/a1` a `a6`), que só usam a configuração e a ligação às bases e não reutilizam o código do ETL nem dos modelos. O script `a7`, acrescentado na revisão do #ref(<cap-7>), é diferente: testa por perturbação o próprio código das variáveis D+14. As correções aprovadas foram aplicadas antes de escrever o relatório.

Seguiram-se duas auditorias só de leitura, cada uma com um relatório próprio em `docs/auditoria/`:

- #strong[Auditoria inicial (07--08/11/2026):] reproduziu o sistema num clone limpo em Windows. Encontrou 73 achados, nenhum crítico, e deu origem às decisões D-01 a D-14.
- #strong[Auditoria final (10/12/2026):] reviu o código, os modelos e a documentação. Encontrou 184 achados, nenhum crítico, e deu origem às correções e ao pré-registo P-04 a P-07.

Nenhuma das três auditorias foi feita por uma entidade externa ao projeto: foram feitas com IA, a pedido do grupo. Por isso, servem de verificação sistemática, não de validação independente.

=== Fluxo de trabalho
A partir de 09/11/2026, o trabalho restante ficou a cargo de um só membro, Diogo Borges (`docs/ideias.md`). A D-11 e a D-14 foram revistas para esse caso. Cada tarefa passou a ter um ramo e um pedido de integração (PR) no GitHub, com uma lista de verificação: testes corridos com o resultado, ADR ou linha no diário e verificação da escrita. A integração contínua (CI) corre a verificação estática (`ruff`) e os testes unitários. Um #emph[hook] de pré-commit corre os mesmos testes e recusa dados brutos e ficheiros com mais de 5 MB (D-08, ADR-0016). Com um só responsável, o PR não tem revisão obrigatória por outra pessoa. A lista de verificação e a CI fazem esse papel só em parte.

=== Utilização de inteligência artificial
O projeto recorreu de forma #strong[substancial] a ferramentas de inteligência artificial generativa:

- #strong[Claude (Anthropic):] proposta de arquitetura e de plano, escrita do código do ETL, dos modelos e dos dashboards, escrita dos testes, execução das análises, das auditorias e da reexecução final, e redação da documentação e do relatório. O «ambiente de desenvolvimento» referido neste relatório é o ambiente de execução usado pelo Claude.
- #strong[ChatGPT (OpenAI):] revisão crítica de propostas e resultados e apoio à tomada de decisões.

O papel do grupo foi definir e acompanhar o âmbito, analisar as propostas, decidir (cada fase e cada decisão só avançou com aprovação explícita) e validar o sistema no seu próprio computador, onde correu as cargas, os testes e as verificações. A implementação não foi, portanto, inteiramente manual. Esta declaração descreve a utilização efetiva das ferramentas; a responsabilidade pelas decisões e pelo conteúdo entregue é do grupo.

#figure(kind: table, caption: [Fases do projeto: 0 a 8 no plano de 30/10/2026; 9 e 10 acrescentadas pela auditoria inicial])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Fase], [Objetivo], [Principal critério de aceitação (do plano ou do ADR)],),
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
    [9], [Fonte semiestruturada: reviews da Amazon em MongoDB e no DW (D-01a, ADR-0019)], [carga idempotente no MongoDB e no DW; manifesto SHA-256; precisão das correspondências medida numa amostra; `verificar_fase9` sem falhas],
    [10], [Velocidade emulada em micro-lotes semanais (D-02, ADR-0005)], [uma semana de negócio em minutos; #emph[watermarks] nunca além da referência; repetir um lote não muda nada; DW principal intacto],
  )]

] <tab-3-2>
== Cronograma
<sec-3-3>
=== Planeamento
O plano de 30/10/2026 fixou um prazo para cada uma das Fases 0 a 8 até à entrega, a 20/12/2026, cerca de 7 semanas (folha «Plano de fases» de `acompanhamento_projeto.xlsx`). Os prazos foram propostos com assistência de IA e aprovados pelo grupo. A análise do enunciado, a escolha do conjunto de dados e a análise exploratória (3.2) aconteceram antes dessa data, mas as datas exatas não ficaram registadas nos documentos do projeto. Por isso não aparecem no cronograma com datas. A proposta técnica está datada de 30/10/2026, o mesmo dia do plano. O plano de fases não foi refeito depois: as auditorias e as Fases 9 e 10 entraram como trabalho acrescentado, sem prazo no plano, e aparecem à parte na #ref(<fig-3-1>).

=== Execução
A execução das Fases 0 a 7 foi muito mais rápida do que o previsto. Ficaram concluídas e validadas no computador do grupo entre 30 e 31/10/2026, bastante antes dos prazos previstos (#ref(<fig-3-1>), #ref(<tab-3-3>)). Contribuíram para isso quatro fatores:

- a utilização intensiva de IA generativa na escrita do código, dos testes e da documentação (3.2);
- a análise exploratória e o desenho do modelo já estavam feitos antes do plano;
- o conjunto de dados é estático e de dimensão moderada;
- o âmbito foi simplificado no plano (por exemplo, menos factos, sem imagens e sem tecnologias desnecessárias).

O tempo ganho foi usado para auditar o sistema e fechar as lacunas encontradas. Depois de 31/10, o trabalho seguiu quatro momentos:

+ #strong[Auditoria inicial (07--08/11/2026):] encontrou lacunas sobretudo de enquadramento e de explicação, e o grupo aprovou as decisões D-01 a D-14 a 08/11.
+ #strong[Decisões da auditoria (09--11/11/2026):] Fases 9 e 10, vista por loja e perfis no Metabase (D-12), ambiente fixado, testes unitários com CI e os primeiros ADR. Entre 12/11 e 09/12 não houve alterações ao repositório.
+ #strong[Auditoria final e reexecução (10/12/2026):] as correções de código e as correções metodológicas pré-registadas (P-04 a P-07) foram aplicadas no mesmo dia. Depois, o DW e a base de demonstração foram reexecutados com o código final. Essa execução deu os números finais do sistema e dos modelos.
+ #strong[Relatório e defesa (desde 10/12/2026):] passagem do relatório para Typst, com o modelo do docente (ADR-0022), e preparação da apresentação.

#figure(image("../figuras/fig3_1_cronograma.png", width: 100%), caption: [Cronograma: prazos do plano, conclusão real das fases e trabalho acrescentado até à entrega (estado a 11/12/2026)]) <fig-3-1>

#figure(kind: table, caption: [Prazos previstos, datas reais de conclusão e validação])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Fase ou etapa], [Prazo previsto], [Conclusão real], [Validação no computador do grupo],),
    table.hline(),
    [0], [30/10/2026], [30/10/2026], [24/24 testes],
    [1], [05/11/2026], [30/10/2026], [63 passed],
    [2], [10/11/2026], [30/10/2026], [97 passed],
    [3], [19/11/2026], [31/10/2026], [114 passed],
    [4], [22/11/2026], [31/10/2026], [137 passed; `verificar_fase4` 30/30],
    [5], [02/12/2026], [31/10/2026], [154 passed; `verificar_fase5` 18/18],
    [6], [09/12/2026], [31/10/2026], [166 passed; `verificar_fase6` 13/13],
    [7], [14/12/2026], [31/10/2026], [32 testes da Fase 7; `verificar_fase7` 12/12 (depois das correções da auditoria da Fase 8)],
    [8], [20/12/2026], [em curso], [bateria rápida completa: 201 passed (31/10/2026)],
    [Auditoria inicial], [---], [08/11/2026], [208 de 208 testes num clone limpo; Metabase recriado com 12/12 verificações],
    [9], [---], [10/11/2026], [25 passed (`test_fase9_reviews.py`); `verificar_fase9` 14/14],
    [10], [---], [10/11/2026], [16 passed (`test_fase10_microlotes.py`); dashboard Micro-lotes com os 8 cartões com dados],
    [Auditoria final e reexecução], [---], [10/12/2026], [401 testes a passar (390 da bateria por omissão, 5 `completo` e 6 `lento`; 207 unitários); verificadores das Fases 4, 5, 6, 7 e 9: 30/30, 18/18, 13/13, 13/13 e 14/14],
    [Verificação final], [---], [11/12/2026], [445 testes: 444 aprovados e 1 ignorado (falta o pandoc), incluindo 5 `completo` e 6 `lento`; 249 unitários; os mesmos verificadores voltaram a passar],
  )]

] <tab-3-3>
Os números de testes são cumulativos: cada fase acrescentou os seus testes aos das anteriores. Os 44 testes que a verificação final tem a mais do que a execução de 10/12/2026 vêm das ferramentas do relatório (41, ADR-0022) e das correções da verificação final (3) e não mudam os números do sistema.

=== Calendário de fecho
O calendário de fecho foi aprovado a 10/12/2026, com o plano da auditoria final. As correções de código, a reexecução e a atualização da documentação estavam previstas para 10 a 13/12 e ficaram feitas a 10/12. O conteúdo do relatório em Typst, as lâminas e o plano B em vídeo ficaram feitos a 11/12, e a verificação final só de leitura, prevista para 18 e 19/12, foi antecipada para 11/12. Falta:

- 13/12: etiqueta `v0.9` do repositório;
- 14 a 18/12: ensaios cronometrados (D-14) e revisão do texto;
- 19/12: PDF final, etiqueta `v1.0` e #emph[release]\;
- 20/12: envio do relatório por e-mail ao docente.

A recriação do Metabase num ambiente isolado já foi feita. Na auditoria inicial (07--08/11/2026), o sistema completo, incluindo o Metabase, foi recriado num clone limpo em Windows, numa stack Docker Compose isolada, com 12/12 verificações (#ref(<cap-8>)). A cadeia de dados e análise já tinha sido reproduzida a partir de bases vazias a 31/10/2026.

== Arquitetura global e tecnologias
<sec-3-4>
A #ref(<fig-3-2>) mostra os componentes do sistema e os serviços de que dependem. Todo o sistema corre num único computador:

- as bases de dados (dois PostgreSQL e um MongoDB) e o Metabase correm em contentores Docker, com as portas publicadas apenas em `127.0.0.1`\;
- os processos de carga, análise e micro-lotes são programas em Python, executados a pedido.

#figure(include "../figuras/fig3_2_arquitetura_global.typ", kind: image, caption: [Arquitetura global: componentes, serviços e portas por omissão]) <fig-3-2>

#figure(kind: table, caption: [Serviços])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Serviço (Compose)], [Tecnologia], [Função], [Porta por omissão],),
    table.hline(),
    [`postgres_origem`], [PostgreSQL 16 (Docker)], [sistema operacional simulado: os 4 CSV internos em modelo relacional (#ref(<cap-5>)), na base `visuelle_origem`], [15434],
    [`postgres_dw`], [PostgreSQL 16 (Docker)], [#emph[data warehouse] em 5 camadas (base `visuelle_dw`), base de demonstração dos micro-lotes (`visuelle_dw_demo`) e base de metadados do Metabase (`metabase_app`)], [15433],
    [`mongo_reviews`], [MongoDB 8.0 (Docker)], [base documental das reviews da Amazon (`reviews_amazon`: coleções `reviews`, `produtos` e `cargas`); o ETL só a lê (ADR-0019)], [17017],
    [`metabase`], [Metabase v0.58.38 (Docker)], [dashboards; lê o DW com o papel `metabase_leitura`], [13000],
  )]

] <tab-3-4>
As portas ficam fora das dos laboratórios da UC e da gama dinâmica do Windows, e mudam-se no `.env`. Os contentores chamam-se `visuelle-<serviço>-1` (decisão D-07, ADR-0015). As reviews ficam num MongoDB. Um JSONB no PostgreSQL também as guardaria e seria mais simples de operar. Escolheu-se a base documental porque acrescenta à arquitetura um tipo de sistema de dados adequado a documentos, como pede o entregável 5, e esse ganho pesou mais do que o custo de mais um serviço. Esse custo ficou limitado: memória restrita e acesso só local (ADR-0019, #ref(<sec-5-mongodb>)).

#figure(kind: table, caption: [Componentes de software])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Componente], [Ficheiros], [Função],),
    table.hline(),
    [Preparação (#emph[bootstrap])], [`src/bootstrap/`], [importação única dos CSV para a origem e dos ficheiros das reviews para o MongoDB; criação e atualização do DW; papel e base do Metabase],
    [ETL], [`src/main_etl.py`, `src/etl/`], [carga das dimensões, dos factos internos, do Google Trends e das reviews (#ref(<cap-6>))],
    [Análise], [`src/main_analise.py`, `src/analise/`], [indicadores, deteção precoce, previsão e avaliação; modelo de deteção guardado em `modelos/` (`artefactos.py`); experiências das reviews e da robustez (#ref(<cap-7>))],
    [Micro-lotes], [`src/main_microlotes.py`], [uma semana de negócio por lote, com o mesmo ETL e a mesma análise, na base de demonstração (Fase 10)],
    [Dashboards como código], [`database/queries/`, `src/metabase/`], [47 consultas SQL em 7 ficheiros e a sua publicação pela API do Metabase],
    [Controlo e verificação], [`src/utils/`, `tests/`], [execuções, #emph[watermarks] e quarentena; testes de aceitação e verificações só de leitura],
  )]

] <tab-3-5>
#strong[Tecnologias:]

- #strong[Bases de dados:] PostgreSQL 16 (relacional) e MongoDB 8.0 (documental).
- #strong[Python:] pandas, NumPy e SciPy (transformação e cálculo), SQLAlchemy e psycopg2 (acesso ao PostgreSQL), pymongo (acesso ao MongoDB), scikit-learn e statsmodels (modelos), joblib (modelo guardado), python-dotenv (configuração), pytest (testes).
- #strong[Visualização:] Metabase v0.58.38.
- #strong[Execução:] Docker Compose.

Ficaram de fora, por não haver necessidade concreta:

- Spark, Kafka, um orquestrador e um #emph[lake] de objetos: o volume cabe num PostgreSQL num só computador, e a velocidade demonstra-se com micro-lotes (ADR-0018);
- as imagens dos produtos (D9, confirmada como «não fazer» na D-01b; ADR-0003) e a meteorologia (D10);
- a geração de dados sintéticos.

O MongoDB, que o plano de 30/10/2026 também deixava de fora, entrou com a D-01a, para guardar a fonte semiestruturada (ADR-0019).

A 11/12/2026, a base de origem ocupa cerca de 863 MB e o DW principal (`visuelle_dw`, à data de referência 2020-02-24) cerca de 2,6 GB. A base de demonstração ocupa 1,6 GB. O MongoDB guarda 1~276~674 reviews de 448~080 produtos.

== Processos principais
<sec-3-5>
O enunciado pede que o plano considere os processos de angariação, transformação, integração, visualização e análise de dados. No sistema, estes processos encadeiam-se como mostra a #ref(<fig-3-3>). O controlo das execuções e da qualidade é transversal a todos.

#figure(include "../figuras/fig3_3_processos.typ", kind: image, caption: [Processos principais do sistema]) <fig-3-3>

#figure(kind: table, caption: [Processos, componentes e execução])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Processo], [Entrada → saída], [Componente], [Execução no projeto], [Execução proposta num sistema em produção], [Detalhe],),
    table.hline(),
    [Angariação], [CSV do Visuelle 2.0 → `visuelle_origem`\; JSON Lines da Amazon → MongoDB; CSV do Google Trends → cópia datada], [importação inicial (`src/bootstrap/`); ETL (cópia do Google Trends)], [uma vez, com verificação SHA-256], [as fontes seriam os sistemas da ZAZA (#ref(<sec-4-integracao-si>))], [#ref(<cap-5>, supplement: [Cap.])],
    [Integração], [origem, MongoDB e CSV externo → `raw`], [`main_etl.py` (extração)], [a pedido, com data de referência simulada; em micro-lotes semanais na base de demonstração], [semanal, depois do fecho da semana], [#ref(<cap-6>, supplement: [Cap.])],
    [Transformação], [`raw` → `stg` → `dw`, com as regras Q01--Q13 e a quarentena], [`main_etl.py` (transformação e carga)], [na mesma execução], [idem], [#ref(<cap-6>, supplement: [Cap.])],
    [Análise], [factos do DW → `dw` e `ml`\; modelo de deteção → `modelos/`], [`main_analise.py`], [a pedido, depois do ETL, à mesma referência], [semanal, depois do ETL], [#ref(<cap-7>, supplement: [Cap.])],
    [Visualização], [`dw` → 7 dashboards], [Metabase + `provisionar.py`], [consulta interativa; um grupo por perfil], [idem], [#ref(<cap-7>, supplement: [Cap.])],
  )]

] <tab-3-6>
A coluna «proposta num sistema em produção» descreve um funcionamento que #strong[não foi implementado]. No projeto, as cargas e as análises são executadas manualmente, com uma data de referência que simula o dia da execução (#ref(<cap-6>)). Não há agendamento automático. Os micro-lotes da Fase 10 mostram como seria a execução semanal: cada lote avança uma semana de negócio, com o mesmo ETL e a mesma análise. Medem a latência de uma semana, mas não substituem um agendador (RO7).

== Objetivos mensuráveis
<sec-3-6>
Os critérios técnicos de sucesso vêm dos testes de aceitação definidos no plano de 30/10/2026 e nos ADR das Fases 9 e 10 (#ref(<tab-3-2>)). Os resultados dos modelos não foram fixados como metas no plano: são apresentados como resultados, com as respetivas limitações (#ref(<cap-7>)). Na auditoria final, as leituras das correções foram pré-registadas antes da reexecução (P-04 a P-07), e a tabela mostra-as como saíram.

#figure(kind: table, caption: [Objetivos mensuráveis e estado final (execução de 10/12/2026; testes de 11/12/2026)])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Objetivo], [Critério], [Resultado], [Estado],),
    table.hline(),
    [Origem fiel às fontes], [contagens, somas e SHA-256 iguais aos CSV], [iguais (auditoria da Fase 8)], [cumprido],
    [DW reconciliado com a origem], [só diferenças explicadas por regras de qualidade], [0 diferenças por explicar], [cumprido],
    [Carga incremental correta], [incremental = carga única; repetição sem alterações], [testes de equivalência e idempotência aprovados, também para as reviews], [cumprido],
    [Sem informação futura], [nenhum facto, variável ou previsão usa dados posteriores], [testes de perturbação aprovados; a escala do Google Trends passou a usar só semanas terminadas (P-04, ADR-0021)], [cumprido],
    [Deteção de situações extraordinárias], [o indicador de anomalia sinaliza março de 2020], [8 de 8 cores em queda anómala (base temporária)], [cumprido],
    [Revalidação da deteção precoce], [resultados exploratórios reproduzidos ou diferenças explicadas], [em 2019, WAPE do M2 de 0,426 contra 0,490 do M0, melhor nos 4 cortes; diferença −0,064, IC de 95 % \[−0,097; −0,041\] (P-05). Em 2018, H1 confirmada e H2 refutada: a regra sem modelo tem mais precisão no top-10 % do que o M2 (0,506 contra 0,456; P-06)], [cumprido em 2019, com avaliação não independente; H2 refutada em 2018],
    [Reprodução da referência de previsão], [sazonal ingénuo com o MAE exploratório], [igual (categoria e cor); diferença \< 0,001 (tecido)], [cumprido],
    [Fontes de natureza distinta], [vendas históricas e pelo menos uma fonte de natureza distinta], [Google Trends (CSV) e reviews da Amazon (JSON Lines, em MongoDB). Sem ganho consistente do Google Trends (P-04); as reviews melhoram 0 de 9 combinações (P-07)], [cumprido na integração; sem ganho preditivo],
    [Velocidade], [processar uma semana de negócio em minutos (D-02)], [lote de uma semana: cerca de 52 s com as tendências e 232 s com a deteção], [cumprido (velocidade emulada)],
    [Visualização], [um dashboard por requisito; todas as consultas com dados], [7 dashboards (o 7.º da D-12); 47 cartões com dados; acesso por perfil verificado com cada conta], [cumprido],
    [Validação no computador do grupo], [testes de todas as fases aprovados], [444 dos 445 testes aprovados e 1 ignorado (falta o pandoc), incluindo os 6 `lento` e os 5 `completo` (Windows, Docker Desktop; 11/12/2026)], [cumprido],
    [Reprodutibilidade de ponta a ponta], [recriar tudo a partir de bases vazias], [cadeia de dados e análise reproduzida a partir de bases vazias, igual ao DW de referência do ambiente de desenvolvimento nos dados de negócio (31/10/2026); sistema completo de então, incluindo o Metabase, recriado num clone limpo em Windows, numa stack Docker Compose isolada (auditoria de 07--08/11/2026)], [cumprido para o sistema de 08/11; as reproduções são anteriores ao MongoDB e aos micro-lotes (#ref(<cap-10>))],
    [Entrega], [relatório completo, no modelo Typst do grupo (ADR-0022)], [em curso (calendário em 3.3)], [por fazer (20/12/2026)],
  )]

] <tab-3-7>
Os ganhos para o negócio, como a redução de ruturas ou de excesso de stock, não podem ser medidos com este conjunto de dados: não há preços absolutos nem custos. São discutidos qualitativamente no #ref(<cap-2>).
