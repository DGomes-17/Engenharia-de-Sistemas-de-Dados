// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap3_planeamento.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *
// Código em linha: o hífen que abre uma opção («-m», «--registar») não fica sozinho no fim da linha.
#show raw.where(block: false): it => { show regex("(^|\s)--?\w"): m => m.text.replace("-", "-\u{2060}"); it }

= Planeamento e Caracterização Global do Sistema
<cap-3>
Este capítulo apresenta:

- o cenário do projeto e os intervenientes considerados (3.1);
- a metodologia de desenvolvimento por fases e o registo das decisões (3.2);
- o cronograma previsto e o real, até à entrega, e os riscos do projeto (3.3);
- a arquitetura global e as tecnologias (3.4);
- os processos principais do sistema (3.5);
- os objetivos mensuráveis e o seu estado (3.6).

O pormenor técnico de cada componente está nos Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-7>, supplement: none). A justificação das ferramentas fica para o #ref(<cap-8>).

== Cenário e intervenientes
<sec-3-1>
=== Cenário
O trabalho é um #strong[projeto académico]. A empresa do cenário é a #strong[ZAZA], uma cadeia de moda #emph[fast fashion] idealizada pelo grupo, com lojas físicas e loja online (ADR-0017). Os dados são reais: vêm do Visuelle 2.0, um conjunto de dados público com as vendas da retalhista italiana Nuna Lie (Skenderi et al., 2022). A ZAZA dá nome ao cenário sem inventar dados: todos os números deste relatório saem dos dados da Nuna Lie. O nome próprio separa o que é cenário (perfis, requisitos e decisões) do que é dado real. Assim, não se atribui à Nuna Lie uma organização que não se conhece. Os identificadores técnicos mantêm o prefixo `visuelle`, porque descrevem a origem dos dados.

#strong[Não houve contacto com a Nuna Lie.] Os intervenientes, os perfis de utilização e os requisitos foram inferidos a partir dos dados, do enunciado e da análise exploratória. Descrevem um cenário plausível, não a organização real da empresa. A loja online faz parte do cenário, mas o Visuelle 2.0 não tem dados dela (#ref(<sec-4-integracao-si>)).

O problema, nas suas duas partes (deteção precoce de tendências e previsão da procura), está descrito na #ref(<sec-1-3>).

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
As decisões ficaram em quatro séries, com prefixos diferentes, guardadas em três registos. Esta separação permite seguir cada escolha até à sua justificação. Permite também distinguir o que foi decidido antes de ver os resultados do que foi decidido depois.

- #strong[D1--D10, C1--C3 e I1--I75] (`docs/decisoes.md`, até 31/10/2026): decisões iniciais, critérios transversais (como a regra anti-fuga, C1) e decisões de implementação. Ficam como registo histórico.
- #strong[D-01 a D-14] (`docs/ideias.md`; auditoria inicial, aprovadas a 08/11/2026): respostas às lacunas que a auditoria encontrou (#ref(<tab-3-decisoes>)). Não se confundem com a série anterior: por exemplo, a D9 deixa as imagens de fora, e a D-09 acrescenta o sMAPE e o RMSE.
- #strong[ADR-0001 a ADR-0025] (`docs/decisoes/`, desde 09/11/2026): um registo por decisão estrutural, com as opções consideradas, o #emph[trade-off] que decidiu e as consequências. Os ADR-0001 a ADR-0018 documentam, depois de tomadas, decisões das séries D, C e I, e remetem para elas; o ADR-0023 (15/12/2026) também é retroativo. Os ADR-0019 a ADR-0022 registam decisões novas, saídas das duas auditorias, e o ADR-0024 e o ADR-0025 (14/12/2026), decisões do programa de excelência.
- #strong[P-01 a P-07] (`docs/ideias.md`): propostas que esperam aprovação antes de serem implementadas. As P-04 a P-07 são o pré-registo das correções metodológicas da auditoria final. As regras de leitura foram fixadas antes da reexecução, e os resultados são apresentados como saíram, mesmo os desfavoráveis (#ref(<cap-7>)). As P-08 a P-23 (a partir de 14/12/2026) registam do mesmo modo, antes de correr, as experiências e as verificações do programa de excelência; a P-13 foi retirada antes do registo.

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
    [D-11], [ramos por tarefa, PR com lista de verificação, etiquetas `v0.9` e `v1.0`], [revista a 09/11 (PR com lista de verificação); em uso], [---],
    [D-12], [vista agregada loja × semana e acesso por perfil no Metabase (RSD7 e RO8)], [feita a 10/11], [ADR-0020],
    [D-13], [não replicar o protocolo de avaliação dos autores do Visuelle 2.0 e explicar porque não é comparável], [texto (#ref(<cap-9>))], [---],
    [D-14], [preparação da defesa: notas por componente, perguntas difíceis, roteiro da demonstração e ensaios cronometrados], [em curso; ensaios até 18/12], [---],
  )]

] <tab-3-decisoes>
#strong[Mapa das decisões estruturais.] A #ref(<tab-3-mapa-adr>) dá uma linha por ADR, agrupada por área: a decisão, a alternativa principal rejeitada, quando foram comparadas as alternativas e onde a decisão se explica. O #emph[trade-off] não se repete aqui: está no ADR e na secção indicada. Na coluna «Alternativas», «depois» quer dizer que a decisão foi tomada durante a implementação e que as alternativas foram reconstruídas mais tarde, nos rascunhos retroativos da auditoria inicial ou na revisão de 12/2026 (#ref(<sec-8-2>)). Quando uma decisão da auditoria inicial (#ref(<tab-3-decisoes>)) completou o ADR, as opções dessa decisão foram comparadas antes de a implementar, e a linha indica-a. «Na altura» quer dizer que as alternativas foram comparadas antes de decidir.

#figure(kind: table, caption: [Mapa das decisões estruturais (ADR-0001 a ADR-0025), por área])[

#align(center)[#table(
    columns: (auto, 1.55fr, 1.25fr, 0.95fr, 0.85fr),
    align: (left,left,left,left,left,),
    table.header([ADR], [Decisão], [Alternativa principal rejeitada], [Alternativas], [Onde se explica],),
    table.hline(),
    table.cell(colspan: 5)[#strong[Arquitetura e tecnologias]],
    [0001], [dois servidores PostgreSQL, a origem simulada e o DW, sem ligação direta], [um só PostgreSQL, com ELT em SQL], [depois], [#ref(<sec-5-3>), #ref(<tab-8-alternativas>)],
    [0018], [componentes mínimos, MongoDB para os documentos e micro-lotes com o ETL existente], [um #emph[lake] de objetos, o Spark, o Kafka e um orquestrador], [depois; a D-01a e a D-02, na altura], [#ref(<sec-8-2>)],
    [0019], [reviews da Amazon em MongoDB, entre os ficheiros e o DW], [JSONB no PostgreSQL do DW], [na altura], [#ref(<sec-5-mongodb>)],
    [0012], [Metabase, com dashboards provisionados por código e um papel só de leitura], [Streamlit; Superset ou Power BI], [depois; o pgAdmin, na D-05], [#ref(<sec-7-7>), #ref(<tab-8-alternativas>)],
    table.cell(colspan: 5)[#strong[Fontes e cenário]],
    [0017], [a ZAZA na narrativa e na interface; identificadores técnicos `visuelle_*` mantidos], [renomeação total (bases, contentores, SQL e testes)], [depois; a D-04, na altura], [#ref(<sec-1-2>), #ref(<sec-3-1>)],
    [0003], [fontes internas e Google Trends (estruturadas) e reviews da Amazon (semiestruturadas); sem imagens nem meteorologia], [imagens dos produtos (D-01b)], [depois; a D-01a e a D-01b, na altura], [#ref(<sec-5-1>)],
    [0004], [Google Trends lido do CSV do dataset, com SHA-256 e cópia datada], [recolher séries novas (pytrends ou exportação manual)], [depois], [#ref(<sec-6-5>)],
    [0007], [talões dos clientes fidelizados como medida da procura; relatório de vendas fora dos modelos], [usar o relatório de vendas, como o artigo do Visuelle 2.0], [depois], [#ref(<sec-5-7>)],
    [0014], [dados fora do Git, verificados por manifestos SHA-256; binários do relatório em #emph[releases]], [dados no Git LFS, que os redistribuiria], [depois; a D-06, na altura], [#ref(<sec-2-4>), #ref(<sec-8-1>)],
    table.cell(colspan: 5)[#strong[Integração e qualidade]],
    [0005], [carga incremental por data de referência e #emph[watermark]\; velocidade em micro-lotes semanais], [#emph[streaming] com CDC (Kafka ou Redpanda e Debezium)], [depois; a D-02, na altura], [#ref(<sec-6-2>), #ref(<sec-7-microlotes>)],
    [0013], [catálogo de regras de qualidade, com quarentena e sem apagar dados], [contratos declarativos (Great Expectations ou pandera)], [depois], [#ref(<sec-6-4>)],
    table.cell(colspan: 5)[#strong[Modelação dimensional]],
    [0002], [cinco camadas num só PostgreSQL (`raw`, `stg`, `dw`, `ml` e `ctl`) e estrela de Kimball], [medalhão em ficheiros Parquet, com DuckDB], [depois], [#ref(<sec-5-4>), #ref(<tab-5-7>)],
    [0006], [um facto por grão natural; um só facto de previsões, com dois níveis], [agregar tudo à semana × produto × loja], [depois], [#ref(<sec-5-7>)],
    [0020], [vista agregada loja × semana e acesso por perfil, com uma coleção por dashboard], [filtragem por linha, só nas edições pagas do Metabase], [na altura (D-12)], [#ref(<sec-4-7>), #ref(<sec-7-7>)],
    table.cell(colspan: 5)[#strong[Análise e modelos]],
    [0008], [lançamento na 1.ª reposição + 7 dias; par ativo durante 12 semanas], [usar o `release_date`, que só existe no subconjunto selecionado], [depois], [#ref(<sec-7-1>)],
    [0023], [crescimento homólogo em log e #emph[z]-score robusto, com alerta se |#emph[z]| ≥ 3], [resíduo de uma decomposição STL; #emph[z]-score clássico], [depois; nenhuma testada], [#ref(<sec-7-1>)],
    [0009], [regra anti-fuga (C1) em todas as camadas, com testes de perturbação], [divisão treino/teste sem regras de disponibilidade], [depois], [#ref(<sec-7-4>)],
    [0021], [escala do Google Trends reconstituída em cada origem, só com as semanas terminadas], [descarregar de novo o Google Trends em cada origem], [na altura (P-04)], [#ref(<sec-9-fuga-gt>)],
    [0010], [regressão por produto aos 14 dias; alerta pelo percentil 90 das previsões fora da dobra], [classificador de «atributo emergente»], [depois; a D-03, na altura], [#ref(<sec-7-2>), #ref(<tab-7-decisoes>)],
    [0011], [sazonal ingénuo, ETS e regressões com momentum; origem móvel e comparação emparelhada, com #emph[bootstrap]], [SARIMA, Prophet ou LightGBM global], [depois; a D-09, na altura], [#ref(<sec-7-3>), #ref(<sec-7-5>)],
    table.cell(colspan: 5)[#strong[Ambiente, testes, operação e documentação]],
    [0015], [lock de versões, portas próprias e sem nomes de contentor fixos], [intervalos de versões, o estado inicial], [depois; a D-07, na altura], [#ref(<sec-3-4>), #ref(<tab-8-alternativas>)],
    [0016], [pirâmide de testes: unitários, CI e #emph[hook] sobre os testes por fase], [só testes de aceitação por fase, o estado inicial], [depois; a D-08, na altura], [#ref(<sec-8-3>)],
    [0024], [cópias lógicas por base, com teste de restauro em bases temporárias], [cópia física com arquivo de WAL (pgBackRest)], [na altura], [#ref(<tab-4-7>), #ref(<tab-8-alternativas>)],
    [0025], [tarefa semanal no agendador do sistema operativo, aviso passivo de falhas e monitorização retrospetiva], [orquestrador (Airflow, Prefect ou Dagster)], [na altura], [#ref(<tab-4-5>), #ref(<tab-8-alternativas>)],
    [0022], [relatório em Typst, com o modelo do docente intacto], [manter o Markdown, montado com pandoc], [na altura], [#ref(<sec-8-7>)],
  )]

] <tab-3-mapa-adr>
=== Auditorias
O sistema passou por três auditorias técnicas internas, só de leitura, cada uma com um relatório próprio:

- #strong[Auditoria da Fase 8 (até 31/10/2026):] recalculou e reconciliou os dados, os indicadores e as métricas com scripts próprios, que não reutilizam o código do ETL nem dos modelos; as correções aprovadas foram aplicadas antes de escrever o relatório.
- #strong[Auditoria inicial (07--08/11/2026):] reproduziu o sistema num clone limpo em Windows. Encontrou 73 achados, nenhum crítico, e deu origem às decisões D-01 a D-14.
- #strong[Auditoria final (10/12/2026):] reviu o código, os modelos e a documentação. Encontrou 184 achados, nenhum crítico, e deu origem às correções e ao pré-registo P-04 a P-07.

Nenhuma foi feita por uma entidade externa ao projeto: foram feitas com IA, a pedido do grupo. Por isso, servem de verificação sistemática, não de validação independente. Os métodos e os resultados estão na #ref(<sec-8-5>) e no #ref(<anexo-f>).

=== Fluxo de trabalho
A partir de 09/11/2026, com a revisão da D-11 e da D-14 (`docs/ideias.md`), cada tarefa passou a ter um ramo e um pedido de integração (PR) no GitHub, com uma lista de verificação: testes corridos com o resultado, ADR ou linha no diário e verificação da escrita. A integração contínua (CI) corre a verificação estática (`ruff`) e os testes unitários. Um #emph[hook] de pré-commit corre os mesmos testes e recusa dados brutos e ficheiros com mais de 5 MB (D-08, ADR-0016). O PR não tem revisão obrigatória por um segundo revisor: a lista de verificação e a CI fazem esse papel só em parte.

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
O plano de 30/10/2026 fixou um prazo para cada uma das Fases 0 a 8 até à entrega, a 20/12/2026, cerca de 7 semanas (folha «Plano de fases» de `acompanhamento_projeto.xlsx`). Os prazos foram propostos com assistência de IA e aprovados pelo grupo. A análise do enunciado, a escolha do conjunto de dados e a análise exploratória (3.2) aconteceram antes dessa data, mas as datas exatas não ficaram registadas nos documentos do projeto. Por isso não aparecem no cronograma com datas. A proposta técnica está datada de 30/10/2026, o mesmo dia do plano. O plano de fases não foi refeito depois: as auditorias, as Fases 9 e 10 e o programa de excelência entraram como trabalho acrescentado, sem prazo no plano, e aparecem à parte na #ref(<fig-3-1>).

=== Execução
A execução das Fases 0 a 7 foi muito mais rápida do que o previsto. Ficaram concluídas e validadas no computador do grupo entre 30 e 31/10/2026, bastante antes dos prazos previstos (#ref(<fig-3-1>), #ref(<tab-3-3>)). Contribuíram para isso quatro fatores:

- a utilização intensiva de IA generativa na escrita do código, dos testes e da documentação (3.2);
- a análise exploratória e o desenho do modelo já estavam feitos antes do plano;
- o conjunto de dados é estático e de dimensão moderada;
- o âmbito foi simplificado no plano (por exemplo, menos factos, sem imagens e sem tecnologias desnecessárias).

O tempo ganho foi usado para auditar o sistema e fechar as lacunas encontradas. Depois de 31/10, o trabalho seguiu cinco momentos:

+ #strong[Auditoria inicial (07--08/11/2026):] encontrou lacunas sobretudo de enquadramento e de explicação, e o grupo aprovou as decisões D-01 a D-14 a 08/11.
+ #strong[Decisões da auditoria (09--11/11/2026):] Fases 9 e 10, vista por loja e perfis no Metabase (D-12), ambiente fixado, testes unitários com CI e os primeiros ADR. Entre 12/11 e 09/12 não houve alterações ao repositório.
+ #strong[Auditoria final e reexecução (10/12/2026):] as correções de código e as correções metodológicas pré-registadas (P-04 a P-07) foram aplicadas no mesmo dia. Depois, o DW e a base de demonstração foram reexecutados com o código final. Essa execução deu os números finais do sistema e dos modelos.
+ #strong[Relatório e defesa (desde 10/12/2026):] passagem do relatório para Typst, com o modelo do docente (ADR-0022), e preparação da apresentação.
+ #strong[Programa de excelência (14 a 19/12/2026):] aprovado pelo grupo a 14/12: código de produção (RM7 a RM9, RO7, RC8 e reprocessamento a partir da `raw`), experiências pré-registadas (P-08 a P-23, sem a P-13, retirada antes do registo), explicação das decisões no relatório e revisões céticas e de publicação. Terminou com a bateria final de 19/12/2026, cuja 1.ª passagem encontrou um defeito de integração, corrigido antes da entrega (#ref(<tab-e-3>)). O código ficou congelado nesse dia.

#figure(image("../figuras/fig3_1_cronograma.png", width: 100%), caption: [Cronograma: prazos do plano, conclusão real das fases e trabalho acrescentado até à entrega (estado a 19/12/2026)]) <fig-3-1>

#figure(kind: table, caption: [Prazos previstos e datas reais de conclusão])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Fase ou etapa], [Prazo previsto], [Conclusão real],),
    table.hline(),
    [0], [30/10/2026], [30/10/2026],
    [1], [05/11/2026], [30/10/2026],
    [2], [10/11/2026], [30/10/2026],
    [3], [19/11/2026], [31/10/2026],
    [4], [22/11/2026], [31/10/2026],
    [5], [02/12/2026], [31/10/2026],
    [6], [09/12/2026], [31/10/2026],
    [7], [14/12/2026], [31/10/2026],
    [8], [20/12/2026], [em curso],
    [Auditoria inicial], [---], [08/11/2026],
    [9], [---], [10/11/2026],
    [10], [---], [10/11/2026],
    [Auditoria final e reexecução], [---], [10/12/2026],
    [Verificação final], [---], [11/12/2026],
    [Programa de excelência], [---], [19/12/2026 (código congelado)],
    [Bateria final], [---], [19/12/2026],
  )]

] <tab-3-3>
A validação de cada fase no computador do grupo, com os resultados datados, está na #ref(<tab-e-3>). As execuções da bateria de testes no fim das Fases 0 a 7, na execução final e na verificação final estão na #ref(<tab-8-6>)\; a reprodução da auditoria inicial, na #ref(<sec-8-6>).

=== Calendário de fecho
O calendário de fecho foi aprovado a 10/12/2026, com o plano da auditoria final. As correções de código, a reexecução e a atualização da documentação estavam previstas para 10 a 13/12 e ficaram feitas a 10/12. O conteúdo do relatório em Typst, as lâminas e o plano B em vídeo ficaram feitos a 11/12, e a verificação final só de leitura, prevista para 18 e 19/12, foi antecipada para 11/12. A 14/12, o grupo aprovou o programa de excelência (14 a 19/12), e a revisão do texto, prevista para 14 a 18/12, passou a fazer-se dentro dele, com revisões céticas de cada parte e uma revisão de publicação a 19/12. Os ensaios cronometrados (D-14) estavam previstos para 14 a 18/12. O código ficou congelado a 19/12, com a bateria final desse dia: 969 dos 970 testes aprovados e 1 ignorado, depois de corrigido o defeito de integração que a 1.ª passagem encontrou (#ref(<tab-e-3>)). A 19/12/2026, faltam:

- o PDF final, as etiquetas `v0.9` e `v1.0` do repositório (previstas para 13 e 19/12) e a #emph[release]\;
- 20/12: entrega do relatório por e-mail ao docente (prevista).

A recriação do sistema completo, incluindo o Metabase, num ambiente isolado já foi feita na auditoria inicial (07--08/11/2026), depois da reprodução da cadeia de dados e análise a partir de bases vazias, a 31/10/2026 (#ref(<sec-8-6>)).

=== Riscos do projeto
O plano de 30/10/2026 não tinha registo de riscos, e a proposta técnica também não. O primeiro registo é o da auditoria inicial, de 08/11/2026 (secção 12 de `docs/auditoria/2026-11-08-auditoria-inicial.md`): treze riscos, R1 a R13, com probabilidade, impacto, sinais de alerta e mitigação. A #ref(<tab-3-riscos>) resume esse registo e acrescenta o que aconteceu e onde está a evidência. Estas duas colunas foram reconstruídas a 15/12/2026, a partir dos documentos do projeto; o R7 e o R8 foram atualizados a 19/12/2026. As linhas N1 e N2 são riscos que o registo não incluiu e que se manifestaram na auditoria final, a 10/12/2026.

#figure(kind: table, caption: [Riscos do projeto: registo da auditoria inicial (08/11/2026) e o que aconteceu (estado a 15/12/2026; R7 e R8 a 19/12/2026)])[

#align(center)[#table(
    columns: (auto, 1.1fr, 1fr, 1.6fr, 0.9fr),
    align: (left,left,left,left,left,),
    table.header([N.º], [Risco (probabilidade a 08/11)], [Mitigação prevista], [O que aconteceu], [Evidência],),
    table.hline(),
    [R1], [a defesa oral falha em perguntas sobre um componente ou uma decisão (alta)], [notas por componente, os ADR como guião e ensaios], [notas por componente, perguntas difíceis e roteiro da demonstração em `docs/apresentacao/` (D-14); ensaios cronometrados em curso, até 18/12], [D-14 (#ref(<tab-3-decisoes>)); calendário de fecho],
    [R2], [o docente considera insuficiente a variedade de fontes, só estruturadas (média)], [acrescentar uma fonte de outra natureza (D-01)], [entraram as reviews da Amazon (JSON Lines), guardadas em MongoDB e integradas no DW na Fase 9 (09--10/11); as imagens ficaram de fora (D-01b)], [ADR-0019, ADR-0003; #ref(<sec-5-mongodb>)],
    [R3], [enquadramento de big data e dos 5 V fraco (alta)], [secção dos 5 V, com o real e o emulado, e escalabilidade com medições], [secção feita, com o real e o emulado de cada V; a escala a 10× e a 100× ficou estimada a partir das medições atuais, não medida], [#ref(<sec-1-5v>)\; #ref(<tab-1-4>)],
    [R4], [entregável 4 sem plano de levantamento de requisitos (alta)], [escrever o plano por processo: técnicas, participantes e calendário], [plano do sistema e de cada processo escrito a 09/11], [#ref(<sec-4-1>)],
    [R5], [o modelo do relatório do docente chega tarde (média)], [estrutura neutra já pronta; consolidação em DOCX a 16/12], [materializou-se: o modelo chegou a 10/12 (`docs/diario.md`); o relatório passou para Typst a 10--11/12, com o modelo intacto, e a consolidação em DOCX deixou de ser precisa], [ADR-0022; #ref(<sec-3-3>)],
    [R6], [proveniência dos dados não comprovada (baixa a média)], [confirmar o canal de obtenção (D-10)], [confirmada a 09/11: formulário oficial do Humatics Lab; as condições do próprio formulário não foram verificadas], [D-10 (#ref(<tab-3-decisoes>)); `data/sources/README.md`; #ref(<sec-2-4>)],
    [R7], [as adições técnicas atrasam o projeto e partem o que funciona (média)], [PR pequenos, testes antes da integração e CI], [sem atraso: as Fases 9 e 10 ficaram feitas a 10/11; os micro-lotes correm numa base própria, com o DW principal intacto; a bateria completa passou a 08/11 (208 de 208), a 10/12 (401) e a 11/12 (444 de 445, 1 ignorado); a 19/12, a 1.ª passagem da bateria final encontrou um defeito de integração entre o reprocessamento a partir da `raw` e a lista de supressão, juntos a 15/12, corrigido antes da entrega: 969 de 970, 1 ignorado], [ADR-0016; #ref(<tab-3-3>)\; #ref(<tab-8-6>)\; #ref(<sec-8-6>)\; #ref(<tab-e-3>)],
    [R8], [máquina da demonstração lenta ou com portas ocupadas pelos laboratórios (média)], [portas fora das dos laboratórios (D-07); plano B com capturas], [portas por omissão 15433, 15434, 17017 e 13000, configuráveis no `.env` (D-07); plano B em vídeo, gravado a 11/12 e de novo a 19/12, com os dashboards de 15/12, e resposta a cada falha prevista (porta ocupada incluída) no roteiro da demonstração], [ADR-0015; #ref(<tab-3-4>)\; `docs/apresentacao/roteiro-demo.md`],
    [R9], [alterações ao repositório sem fluxo de revisão (média)], [ramos por tarefa e proteção do `main`], [desde 09/11, ramo e PR por tarefa, com lista de verificação, CI e #emph[hook]\; sem revisão obrigatória por um segundo revisor, papel que a lista e a CI fazem só em parte; o `main` ficou sem proteção (verificado a 09/11)], [«Fluxo de trabalho» (#ref(<sec-3-2>)); D-11 em `docs/ideias.md`],
    [R10], [o relatório descreve algo que o código não faz (baixa)], [`docs/rastreabilidade.md` com a evidência de cada requisito; revisão do relatório contra o código], [a rastreabilidade foi mantida; a auditoria final (10/12) e a verificação final (11/12) confrontaram o texto com o código e os dados, e deram origem a correções; ambas foram feitas com IA, não por uma entidade externa], [#ref(<sec-4-9>)\; #ref(<anexo-f>)\; `docs/auditoria/`],
    [R11], [a renomeação para ZAZA introduz regressões (baixa)], [renomear só a narrativa e a interface (D-04)], [feita a 11/11 na interface e depois no relatório; os identificadores técnicos mantêm o prefixo `visuelle`\; a bateria de 10/12 passou], [ADR-0017; #ref(<sec-3-1>)],
    [R12], [falta de memória ou interrupções em execuções longas, já observadas na auditoria (média)], [correr as baterias por ficheiro; não lançar duas execuções pesadas ao mesmo tempo], [a medida com efeito medido foi outra: o ETL das reviews passou a ler em blocos de 13 semanas, e o pico de memória do processo desceu de 2,7 GB para 0,6 GB (09/11); a análise continua em memória e, a 10×, teria de agregar na base], [#ref(<tab-1-4>)],
    [R13], [a explicação das decisões não mostra alternativas nem #emph[trade-off] (alta)], [aprovar os ADR retroativos e passá-los para os capítulos; perguntas do júri sobre cada ADR nos ensaios], [materializou-se em parte: os ADR retroativos, com as opções e o #emph[trade-off], foram aprovados a 10--11/11, mas a auditoria final ainda encontrou os Capítulos #ref(<cap-5>, supplement: none) e #ref(<cap-6>, supplement: none) sem citar nenhum ADR; as decisões passaram depois para tabelas de alternativas nos capítulos], [«Registo das decisões» (#ref(<sec-3-2>)); #ref(<tab-3-mapa-adr>), #ref(<tab-5-7>), #ref(<tab-7-decisoes>), #ref(<tab-8-alternativas>)],
    [N1], [fuga de escala do Google Trends nas variáveis do produto: cada termo vinha normalizado ao máximo de toda a janela], [--- (fora do registo; a auditoria inicial não encontrou fugas)], [encontrada pela auditoria final (ML-02) e corrigida a 10/12: a escala passou a usar só as semanas terminadas; a regra de leitura foi registada antes de reexecutar (P-04)], [#ref(<sec-9-fuga-gt>)\; ADR-0021; `test_escala_gt.py`],
    [N2], [otimismo dentro da amostra na deteção: o limiar do alerta (achado H-02 da auditoria inicial, que o registo de riscos não incluiu) e a codificação dos atributos (ML-10, auditoria final)], [--- (o H-02 ficou como dívida conhecida)], [corrigido a 10/12 com previsões fora da dobra; a precisão dos alertas desceu de 37,5% para 33,1%; a regra de leitura foi registada antes (P-05); fica o risco de algumas escolhas terem sido feitas a olhar para o período de avaliação], [#ref(<sec-9-2>)\; #ref(<sec-7-5>)\; `test_deteccao_fora_da_dobra.py`],
  )]

] <tab-3-riscos>
Dos treze riscos do registo, materializaram-se o R5 e, em parte, o R13; nos outros, a mitigação foi aplicada no todo ou em parte, e o que ficou por fazer ou por verificar está na mesma linha. Os dois riscos com efeito nos resultados, N1 e N2, não estavam no registo: foram encontrados por auditorias, não previstos, e corrigidos antes de tirar conclusões dos números (#ref(<cap-9>)).

== Arquitetura global e tecnologias
<sec-3-4>
As quatro decisões que dão forma a esta arquitetura estão nas linhas dos ADR-0001 (dois servidores PostgreSQL), ADR-0002 (camadas num só PostgreSQL), ADR-0018 (componentes mínimos) e ADR-0019 (MongoDB para as reviews) da #ref(<tab-3-mapa-adr>). A #ref(<fig-3-2>) mostra os componentes do sistema e os serviços de que dependem. Todo o sistema corre num único computador:

- as bases de dados (dois PostgreSQL e um MongoDB) e o Metabase correm em contentores Docker, com as portas publicadas apenas em `127.0.0.1`\;
- os processos de carga, análise e micro-lotes são programas em Python, executados a pedido; na base de demonstração, o micro-lote pode também correr numa tarefa semanal do agendador do sistema operativo (ADR-0025).

#figure(include "../figuras/fig3_2_arquitetura_global.typ", kind: image, caption: [Arquitetura global: componentes, serviços e portas por omissão]) <fig-3-2>

#figure(kind: table, caption: [Serviços])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Serviço (Compose)], [Tecnologia], [Função], [Porta por omissão],),
    table.hline(),
    [`postgres_origem`], [PostgreSQL 16.15 (Docker)], [sistema operacional simulado: os 4 CSV internos em modelo relacional (#ref(<cap-5>)), na base `visuelle_origem`], [15434],
    [`postgres_dw`], [PostgreSQL 16.15 (Docker)], [#emph[data warehouse] em 5 camadas (base `visuelle_dw`), base de demonstração dos micro-lotes (`visuelle_dw_demo`) e base de metadados do Metabase (`metabase_app`)], [15433],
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
    [Análise], [`src/main_analise.py`, `src/analise/`], [indicadores, deteção precoce, previsão e avaliação; os 5 modelos de deteção do corte operacional guardados em `modelos/`, com registo de versões (`artefactos.py`); experiências das reviews e da robustez (#ref(<cap-7>))],
    [Micro-lotes], [`src/main_microlotes.py`], [uma semana de negócio por lote, com o mesmo ETL e a mesma análise, na base de demonstração (Fase 10)],
    [Operação], [`src/agendamento.py`, `src/utils/`], [tarefa semanal no agendador do sistema operativo e aviso passivo de falhas (RO7); cópias de segurança com teste de restauro (RM8); eliminação de um titular (RC8); reprocessamento a partir da `raw`, verificado numa base temporária],
    [Dashboards como código], [`database/queries/`, `src/metabase/`], [49 consultas SQL em 7 ficheiros e a sua publicação pela API do Metabase],
    [Controlo e verificação], [`src/utils/`, `tests/`], [execuções, #emph[watermarks] e quarentena; testes de aceitação e verificações só de leitura],
  )]

] <tab-3-5>
#strong[Tecnologias:]

- #strong[Bases de dados:] PostgreSQL 16.15 (relacional) e MongoDB 8.0 (documental).
- #strong[Python:] pandas, NumPy e SciPy (transformação e cálculo), SQLAlchemy e psycopg2 (acesso ao PostgreSQL), pymongo (acesso ao MongoDB), scikit-learn e statsmodels (modelos), joblib (modelos guardados), python-dotenv (configuração), pytest (testes).
- #strong[Visualização:] Metabase v0.58.38.
- #strong[Execução:] Docker Compose.

Ficaram de fora, por não haver necessidade concreta:

- Spark, Kafka, um orquestrador e um #emph[lake] de objetos: o volume cabe num PostgreSQL num só computador, e a velocidade demonstra-se com micro-lotes (ADR-0018); a tarefa semanal usa o agendador do sistema operativo (ADR-0025);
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
    [Análise], [factos do DW → `dw` e `ml`\; modelos de deteção do corte operacional → `modelos/`], [`main_analise.py`], [a pedido, depois do ETL, à mesma referência], [semanal, depois do ETL], [#ref(<cap-7>, supplement: [Cap.])],
    [Visualização], [`dw` → 7 dashboards], [Metabase + `provisionar.py`], [consulta interativa; um grupo por perfil], [idem], [#ref(<cap-7>, supplement: [Cap.])],
  )]

] <tab-3-6>
A coluna «proposta num sistema em produção» descreve um funcionamento que #strong[não foi implementado] no DW principal. No projeto, as cargas e as análises do DW principal foram executadas manualmente, com uma data de referência que simula o dia da execução (#ref(<cap-6>)). Os micro-lotes da Fase 10 mostram como seria a execução semanal: cada lote avança uma semana de negócio, com o mesmo ETL e a mesma análise, e mede a latência de uma semana. Desde 14/12/2026, `python -m src.agendamento` mostra e, com `--registar`, regista uma tarefa semanal que corre um micro-lote na base de demonstração, no Agendador de Tarefas do Windows ou no cron; o DW principal fica de fora, porque já está no fim do período. As falhas ficam visíveis num cartão do dashboard 6 e no código de saída, sem notificação ativa, e o registo real da tarefa não foi ensaiado: por isso o RO7 é parcial (ADR-0025; #ref(<tab-4-5>)).

== Objetivos mensuráveis
<sec-3-6>
Os critérios técnicos de sucesso vêm dos testes de aceitação definidos no plano de 30/10/2026 e nos ADR das Fases 9 e 10 (#ref(<tab-3-2>)). Os resultados dos modelos não foram fixados como metas no plano: são apresentados como resultados, com as respetivas limitações (#ref(<cap-7>)). Na auditoria final, as leituras das correções foram pré-registadas antes da reexecução (P-04 a P-07), e a tabela mostra-as como saíram.

A coluna «ID» liga cada linha aos objetivos da #ref(<tab-1-1>)\; uma linha pode servir mais do que um objetivo. A coluna «Origem do critério» diz onde o critério foi fixado: a fase ou a secção do plano, o ADR ou o pré-registo. A entrega do relatório é um marco do projeto, não um objetivo, e acompanha-se no calendário de fecho (#ref(<sec-3-3>)).

#figure(kind: table, caption: [Objetivos mensuráveis e estado final (execução de 10/12/2026; testes de 19/12/2026)])[

#align(center)[#table(
    columns: (0.5fr, 1.05fr, 1.05fr, 0.95fr, 1.9fr, 1fr),
    align: (left,left,left,left,left,left,),
    table.header([ID], [Objetivo], [Critério], [Origem do critério], [Resultado], [Estado],),
    table.hline(),
    [O1], [Origem fiel às fontes], [contagens, somas e SHA-256 iguais aos CSV], [plano, Fase 1], [iguais (auditoria da Fase 8)], [cumprido],
    [O2, O3], [DW reconciliado com a origem], [só diferenças explicadas por regras de qualidade], [plano, Fase 3], [0 diferenças por explicar], [cumprido],
    [O3, O9], [Carga incremental correta], [incremental = carga única; repetição sem alterações], [plano, Fase 3; ADR-0019 (reviews)], [testes de equivalência e idempotência aprovados, também para as reviews], [cumprido],
    [O3, O5, O6], [Sem informação futura], [nenhum facto, variável ou previsão usa dados posteriores], [plano, Fases 3, 5 e 6], [testes de perturbação aprovados; a escala do Google Trends passou a usar só semanas terminadas (P-04, ADR-0021)], [cumprido],
    [O4], [Ausência de dado distinta de zero], [660 nulos distintos dos zeros (os −1 de 3 termos × 220 semanas)], [plano, Fase 4], [660 `NULL` e 1~243 zeros, iguais ao CSV linha a linha (#ref(<tab-6-15>))], [cumprido],
    [O4, O9], [Fontes de natureza distinta], [vendas históricas e pelo menos uma fonte de natureza distinta], [plano, «Cumprimento do enunciado»; ADR-0019; ganho preditivo: P-04 e P-07], [Google Trends (CSV) e reviews da Amazon (JSON Lines, em MongoDB). Sem ganho consistente do Google Trends (P-04); as reviews melhoram 0 de 9 combinações (P-07)], [cumprido na integração; sem ganho preditivo],
    [O5], [Deteção de situações extraordinárias], [o indicador de anomalia sinaliza março de 2020], [plano, Fase 5], [8 de 8 cores em queda anómala (base temporária)], [cumprido],
    [O6], [Revalidação da deteção precoce], [resultados exploratórios reproduzidos ou diferenças explicadas], [plano, Fase 5; leituras P-05 e P-06], [em 2019, WAPE do M2 de 0,426 contra 0,490 do M0, melhor nos 4 cortes; diferença −0,064, IC de 95 % \[−0,097; −0,041\] (P-05). Em 2018, H1 confirmada e H2 refutada: a regra sem modelo tem mais precisão no top-10 % do que o M2 (0,506 contra 0,456; P-06)], [cumprido em 2019, com avaliação não independente; H2 refutada em 2018],
    [O6], [Reprodução da referência de previsão], [sazonal ingénuo com o MAE exploratório], [plano, Fase 6], [igual (categoria e cor); diferença \< 0,001 (tecido)], [cumprido],
    [O7], [Visualização], [um dashboard por requisito; todas as consultas com dados], [plano, Fase 7; ADR-0020 (perfis)], [7 dashboards (o 7.º da D-12); 47 cartões com dados a 10/12/2026 e 49 desde 15/12/2026 (ADR-0025); acesso por perfil verificado com cada conta], [cumprido],
    [O8], [Validação no computador do grupo], [testes de todas as fases aprovados], [plano, testes de aceitação de cada fase], [969 dos 970 testes aprovados e 1 ignorado (falta o pandoc), incluindo os 7 `lento` e os 6 `completo` (Windows 11, Docker Desktop; bateria final de 19/12/2026, depois de corrigido o defeito de integração que a 1.ª passagem encontrou)], [cumprido],
    [O8], [Reprodutibilidade de ponta a ponta], [recriar tudo a partir de bases vazias], [plano, Fase 8], [cadeia de dados e análise igual nos dados de negócio (31/10/2026); sistema completo de então, com o Metabase, recriado num clone limpo (07--08/11/2026); sistema final, sem o Metabase, reproduzido de raiz num clone limpo (P-22, 15/12/2026): 41 de 42 tabelas e 2 de 2 coleções MongoDB iguais pelo critério registado; difere o SHA-256 de 6 scripts em `ctl.script_sql`, só por fins de linha (#ref(<tab-8-9>)); sistema final do commit de 15/12, noutra máquina, por um membro do grupo, seguindo o README (P-23, 19/12/2026, depois do prazo registado): critério cumprido nas quatro partes], [cumprido para o sistema de 08/11; no sistema final, #strong[não equivalente] pela regra registada, só pelo registo dos scripts SQL aplicados, e, noutra máquina, #strong[reproduzido com desvios] (P-23) (#ref(<sec-8-6>), #ref(<cap-10>))],
    [O10], [Velocidade], [processar uma semana de negócio em minutos], [D-02; ADR-0005], [lote de uma semana: cerca de 52 s com as tendências e 232 s com a deteção], [cumprido (velocidade emulada)],
  )]

] <tab-3-7>
Os ganhos para o negócio, como a redução de ruturas ou de excesso de stock, não podem ser medidos com este conjunto de dados: não há preços absolutos nem custos. São discutidos qualitativamente no #ref(<cap-2>).
