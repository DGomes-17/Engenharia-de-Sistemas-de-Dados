// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap8_construcao_validacao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Atualizado a 2026-12-11 para o sistema entregue e a execução final de 2026-12-10 (auditoria final, Bloco 4).
#import "../zaza.typ": *
// As contagens da secção «Marcadores» e a tabela de testes por fase leem a mesma recolha do pytest que o Anexo E
// (gerar_anexo_e.py): uma só fonte para as contagens.
#import "../anexos/E_dados.typ": recolha as recolha-pytest, lista-testes

= Construção, Validação, Documentação e Justificação das Ferramentas
<cap-8>
Este capítulo descreve como o sistema foi construído, com que ferramentas e porquê, como foi testado e validado e como está documentado. Não repete o desenho do sistema (Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-7>, supplement: none)).

O capítulo distingue três estados:

- #strong[implementado e validado:] existe no código e foi verificado por testes executados, com resultados registados;
- #strong[implementado, com validação parcial:] existe no código, mas parte da verificação não foi feita, ou foi feita só noutro ambiente;
- #strong[por validar:] previsto, mas ainda não executado. É o caso do uso por utilizadores reais (@sec-9-2).

== Construção por fases e estrutura do repositório
<sec-8-1>
=== Construção por fases
O sistema foi construído nas onze fases (0 a 10) da #ref(<tab-3-2>), cada uma com testes de aceitação próprios, contados por fase na #ref(<tab-8-5>), e documentada em `docs/faseN_*.md` (#ref(<tab-8-10>)). Uma fase só foi dada como concluída depois de os seus testes rápidos passarem no computador do grupo; os testes `completo` e `lento` só correram aí a partir de 10/12/2026 (@sec-8-4). As Fases 9 e 10 não estavam no plano inicial: saíram da auditoria inicial (@sec-8-5), porque todas as fontes integradas eram estruturadas e a velocidade dos 5 V só existia no texto. Depois delas, o sistema cresceu por decisões pontuais (#ref(<tab-3-decisoes>)) e pelas correções da auditoria final.

=== Registo das decisões
As séries de decisões e o mapa dos 25 ADR, com a alternativa principal rejeitada, quando foram comparadas as alternativas e a secção onde cada decisão se explica, estão na @sec-3-2 e na #ref(<tab-3-mapa-adr>). Cada ADR regista as opções consideradas (pelo menos duas e «não fazer»), o #emph[trade-off] que decidiu, as consequências e a validação. Os ADR-0001 a ADR-0018 e o ADR-0023 são retroativos: o registo da altura tinha a decisão e a justificação, mas não as alternativas, que foram reconstruídas depois da implementação (#ref(<sec-7-1>), #ref(<tab-9-retrospetiva>)); os outros foram decididos antes de implementar.

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa. O papel dessas ferramentas e o do grupo estão descritos na @sec-3-2.

=== Estrutura do repositório
O código, os scripts SQL, os testes e a documentação estão num repositório público no GitHub, #link("https://github.com/DGomes-17/Engenharia-de-Sistemas-de-Dados")[`github.com/DGomes-17/Engenharia-de-Sistemas-de-Dados`]. A versão descrita neste relatório é a da etiqueta `v1.0`. Os dados não fazem parte do repositório: os CSV do Visuelle 2.0 e os ficheiros das Amazon Reviews 2023 obtêm-se nas fontes oficiais (#ref(<anexo-h>)). O inventário dos ficheiros de código, com função e dimensão, está no #ref(<anexo-i>).

#figure(kind: table, caption: [Estrutura do repositório])[

#align(center)[#table(
    columns: (1fr, 2.2fr),
    align: (left,left,),
    table.header([Pasta], [Conteúdo],),
    table.hline(),
    [`docker/`], [`docker-compose.yml`: quatro serviços, dois PostgreSQL 16.15 (origem e DW), o Metabase e o MongoDB das reviews, com as portas ligadas só a `127.0.0.1`],
    [`database/sources/`], [esquema e índices da base de origem],
    [`database/dw/`], [18 ficheiros SQL numerados (`01_esquemas` a `18_operacao_monitorizacao_e_lojas`), aplicados por ordem],
    [`database/queries/`], [7 ficheiros SQL, um por dashboard (RSD1 a RSD7), com as 49 consultas dos 49 cartões do Metabase; o dashboard de demonstração dos micro-lotes reutiliza consultas destes ficheiros],
    [`src/`], [código por componente (preparação, ETL, análise, micro-lotes, operação, Metabase e verificação), descrito na #ref(<tab-3-5>); os ficheiros e a sua dimensão estão no #ref(<anexo-i>)],
    [`tests/`], [26 ficheiros de testes de aceitação e de integração (17 deles por fase) e 31 de testes unitários (`tests/unitarios/`)],
    [`.github/workflows/`, `.githooks/`], [integração contínua e #emph[hook] de pré-commit (ADR-0016)],
    [`notebooks/analise_exploratoria/`], [scripts e resultados da análise exploratória anterior à implementação],
    [`docs/`], [documentação por fase, ADR, propostas, diário, auditorias e este relatório, em Typst (@sec-8-7)],
    [`modelos/`], [fora do Git: os 5 modelos de produto do corte operacional, com metadados, SHA-256 e registo de versões (RM9)],
  )]

] <tab-8-1>
Os CSV originais do Visuelle 2.0 e os ficheiros das reviews ficam fora do repositório, em pastas próprias, e nunca são alterados. A sua integridade é verificada por manifestos SHA-256 (RC3).

== Justificação das ferramentas
<sec-8-2>
As ferramentas foram escolhidas na decisão D3, antes da implementação, com dois critérios: usar os componentes mínimos necessários e manter continuidade com as aulas práticas da UC. Na altura não foi feita uma comparação formal com alternativas. Essa comparação foi feita depois, nos ADR, e está resumida na @tab-8-alternativas. Cada linha indica o critério que pesou, entre cinco que alargam os dois da D3: continuidade com as PL01--PL04, com o ETL em Python («aulas»); caber num computador de 8 GB («8 GB»); ser reprodutível e testável como código («código»); não ter custo de licença («licença»); e ser adequado à forma dos dados («forma dos dados»). A coluna «O que decidiu» começa por esse critério. A exceção é a linha das reviews, decidida por um requisito do enunciado (entregável 5), e não por um destes critérios (ADR-0019). As linhas e a opção marcadas «acrescentada na revisão» foram reconstruídas depois de implementar. A @tab-8-2 dá as razões de cada escolha e o que a implementação confirmou.

#figure(kind: table, caption: [Ferramentas e justificação])[

#align(center)[#table(
    columns: (1fr, 0.9fr, 1.7fr, 1.2fr),
    align: (left,left,left,left,),
    table.header([Ferramenta], [Uso], [Justificação], [Limitação observada],),
    table.hline(),
    [#strong[PostgreSQL 16.15] (PostgreSQL Global Development Group, s.d.-b)], [base de origem e #emph[data warehouse], em dois servidores separados], [base relacional usada nas aulas práticas; suporta transações, chaves e `CHECK`, `INSERT … ON CONFLICT` (cargas idempotentes), bloqueios consultivos (uma carga de cada vez por fonte) e esquemas para separar as camadas; o volume (cerca de 2,6 GB no DW) cabe num único servidor], [o desempenho só foi observado com o volume do Visuelle 2.0; volumes muito maiores exigiriam reavaliar o desempenho e a arquitetura (por exemplo, particionamento ou réplicas de leitura), não necessariamente substituir a tecnologia (@cap-9)],
    [#strong[MongoDB 8.0] (MongoDB Inc., s.d.-a) e #strong[pymongo]], [documentos das reviews e dos produtos da Amazon (Fase 9)], [base documental: guarda cada registo JSON tal como chega, com campos variáveis e aninhados, e os índices e a agregação servem a extração; acrescenta um tipo de sistema de dados à arquitetura (entregável 5; ADR-0019)], [mais um serviço a gerir (cache limitada a 0,5 GB); sem transações com o DW, por isso a idempotência vem de um `_id` determinístico e de escritas por #emph[upsert]],
    [#strong[Python] com #strong[pandas] (McKinney, 2010), #strong[NumPy] (Harris et al., 2020) e #strong[SciPy] (Virtanen et al., 2020)], [ETL, indicadores e variáveis], [linguagem usada nas aulas e na análise exploratória; o pandas trata bem a passagem de formato largo para longo e as agregações semanais; versões exatas em `requirements.lock` (D-07)], [o tratamento é feito em memória; as reviews são extraídas em blocos de 13 semanas para limitar o pico de memória],
    [#strong[SQLAlchemy] e #strong[psycopg2]], [ligação às bases], [controlo explícito das transações (uma por fonte) e cópia em massa para a carga], [---],
    [#strong[scikit-learn] (Pedregosa et al., 2011)], [modelos de deteção precoce por produto], [implementação madura de #emph[gradient boosting] (`HistGradientBoostingRegressor`); `random_state` fixo para resultados reprodutíveis], [---],
    [#strong[NumPy] (mínimos quadrados)], [regressões com momentum da previsão por atributo], [modelos pequenos, com poucas variáveis, sem necessidade de uma biblioteca adicional], [---],
    [#strong[statsmodels] (Seabold & Perktold, 2010)], [alisamento exponencial (ETS)], [implementação de referência de modelos de séries temporais], [o ETS difere na 3.ª casa decimal entre máquinas, entre Windows e Linux e entre dois processadores com Windows (P-23; documentado; sem efeito nas conclusões)],
    [#strong[Metabase] (edição #emph[open source], v0.58.38; Metabase, s.d.-a)], [7 dashboards, um por RSD, e um de demonstração dos micro-lotes, com acesso por perfil], [usado no projeto de referência do ano anterior; liga-se diretamente ao PostgreSQL; tem uma API que permite criar os dashboards por código e controlar permissões], [algumas opções de visualização não tiveram efeito na v0.58 (gráficos de barras com «Outros», B4, contornado com barras verticais nas listas longas); os metadados ficam no servidor do DW, com cópias lógicas no mesmo disco (RM8, parcial)],
    [#strong[Docker Compose] (Docker Inc., s.d.-a)], [arranque das duas bases, do Metabase e do MongoDB], [configuração dos quatro serviços num só ficheiro, com portas próprias e sem nomes de contentor fixos (ADR-0015). As quatro imagens têm versão exata: Metabase `v0.58.38`, MongoDB `8.0.34` e PostgreSQL `postgres:16.15` (Debian 13), a versão em uso e validada nas duas bases], [exige Docker Desktop no Windows (condições de licença no @cap-2); a tag `16.15` fixa a versão do PostgreSQL, mas não os pacotes do Debian da imagem (o digest validado fica registado no `docker-compose.yml`)],
    [#strong[pytest] e #strong[ruff]], [testes e verificação estática], [marcadores para separar os testes por custo e por dependência (@sec-8-3); bases temporárias criadas e apagadas pelos testes; o `ruff` só com regras de erro (E4, E7, E9 e F), para apontar erros sem reescrever o código do grupo], [a bateria por omissão demora cerca de 46 min (957 testes, @tab-8-6)],
    [#strong[GitHub Actions] e #emph[hook] do Git], [integração contínua e verificação antes de cada commit], [correm sem os dados, que não estão no Git: a CI corre o `ruff`, a validação do Compose e os testes unitários, que incluem a comparação dos scripts SQL com o manifesto SHA-256 (ETL-09); o #emph[hook] recusa ficheiros grandes, caminhos de dados, o `.env` e o caminho da pasta pessoal de quem faz o commit, e corre os testes unitários (ADR-0016)], [o #emph[hook] só atua nos clones onde foi ativado; a CI não corre os testes de integração, e um defeito de integração passou por ela até à bateria final (@sec-8-4)],
    [#strong[Typst]], [este relatório, com o modelo do docente], [uma só fonte versionada, com numeração e remissões automáticas, que compila em segundos (ADR-0022)], [uma conversão inicial do Markdown; sintaxe nova para o grupo],
  )]

] <tab-8-2>
Têm referência as bibliotecas que fazem cálculos do relatório (pandas, NumPy, SciPy, scikit-learn e statsmodels) e os serviços (documentação oficial); as ferramentas de ligação, de teste e de escrita não, porque não fazem nenhum desses cálculos.

#figure(kind: table, caption: [Decisões sobre tecnologias: opções consideradas e #emph[trade-off]])[

#align(center)[#table(
    columns: (0.8fr, 1.3fr, 1.5fr, auto),
    align: (left,left,left,left,),
    table.header([Decisão], [Opções consideradas (a escolhida em primeiro)], [O que decidiu], [ADR],),
    table.hline(),
    [Separar o sistema operacional do DW], [dois PostgreSQL; um só PostgreSQL com ELT em SQL; CSV carregados diretamente no DW; não fazer (pandas ou DuckDB sobre os CSV)], [#strong[aulas:] uma extração incremental real, de uma origem para um destino, como nos laboratórios, e falhas isoladas, por mais disco e mais configuração], [0001],
    [Implementar o ETL (acrescentada na revisão)], [código Python com SQL versionado e testes pytest; ferramenta gráfica de ETL (Pentaho Data Integration ou Apache Hop); ELT em SQL com dbt], [#strong[aulas e código:] o ETL em Python das PL01--PL04, testado pelo pytest e pela CI como o resto do sistema. Uma ferramenta gráfica traz um ambiente Java e corre os fluxos no seu motor, fora do pytest. O dbt só transforma dados já carregados no destino: é a opção de um só PostgreSQL com ELT em SQL (linha anterior), ou pede outra ferramenta para extrair e carregar], [0018, 0001],
    [Onde guardar as reviews], [MongoDB; JSONB no PostgreSQL; ler os JSON Lines no ETL; não fazer], [#strong[entregável 5:] a variedade de sistemas de dados pesou mais do que o custo de mais um serviço; a forma dos documentos (campos variáveis) torna a escolha adequada, mas o JSONB era a opção mais simples e chegaria para este volume (#ref(<tab-5-criterios-mongodb>))], [0019],
    [Como mostrar a velocidade], [micro-lotes semanais com o ETL existente; #emph[streaming] e CDC (Redpanda e Debezium); broker MQTT, como na PL02 (acrescentada na revisão); não fazer], [#strong[código:] reutiliza o ETL testado e tem tempos medidos; aceita uma velocidade emulada, com lotes de uma semana. Com fontes históricas, o MQTT seria a opção B do ADR-0005 (#emph[replay] dos talões) com um broker: mais um serviço e um resultado que depende do relógio, mais difícil de testar], [0005, 0018],
    [Peças típicas de #emph[big data]], [não usar; lake de objetos (MinIO); Spark e um orquestrador (Airflow ou Prefect)], [#strong[8 GB:] duplicariam a aterragem e a camada `raw`, e são desproporcionadas para o volume num computador de 8 GB], [0018],
    [Visualização], [Metabase; Streamlit; Superset ou Power BI; pgAdmin 4], [#strong[código:] dashboards reprodutíveis por código e acessos por perfil, acima da leveza e da ferramenta das aulas, que fica para inspecionar as bases; o Power BI tem licença], [0012],
    [Modelos e bibliotecas de análise (acrescentada na revisão)], [#emph[gradient boosting] do scikit-learn por produto; ETS (statsmodels) e regressões (NumPy) por atributo; as alternativas de cada modelo, e as que não foram testadas, estão na #ref(<tab-7-decisoes>)], [#strong[código:] bibliotecas Python no ambiente do ETL, com versões no lock e semente fixa. O #emph[boosting] foi comparado depois (P-06) com duas referências sem ele, a log-linear e a regra sem modelo, nos mesmos cortes (#ref(<sec-7-robustez>))], [0010, 0011],
    [Ambiente], [lock de versões e portas próprias; intervalos de versões; contentor também para o Python], [#strong[código:] reprodutibilidade e convivência com os laboratórios da UC, por um lock mantido à mão], [0015],
    [Testes], [pirâmide (unitários, CI e #emph[hook] sobre os testes por fase); só testes de aceitação; só o #emph[hook] local; só verificações manuais], [#strong[código:] resposta em segundos e uma CI sem dados, sem perder os testes sobre os dados reais], [0016],
    [Relatório], [Typst com o modelo do docente; Markdown montado com pandoc; LaTeX], [#strong[código:] uma só fonte, versionada como o código, por uma conversão inicial], [0022],
    [Agendar a execução semanal e avisar as falhas (decidida a 14/12/2026)], [agendador do sistema operativo (Agendador de Tarefas do Windows ou cron), com aviso passivo; orquestrador (Airflow, Prefect ou Dagster); notificação ativa por e-mail ou por alerta do Metabase; só documentar; não fazer], [#strong[8 GB:] um orquestrador traria mais um serviço e outra base de metadados para um lote por semana, a disputar CPU e memória com o Metabase; a notificação ativa precisaria de um canal que o projeto não tem. Em troca, o aviso é passivo: um cartão no dashboard 6 e um código de saída], [0025, 0018],
    [Cópias de segurança (decidida a 14/12/2026)], [cópias lógicas por base (`pg_dump -Fc` e `mongodump`), com teste de restauro em bases temporárias; `pg_dumpall`\; cópia física com arquivo de WAL (pgBackRest); copiar os volumes do Docker; não fazer], [#strong[código:] o restauro testa-se automaticamente, sem tocar nas bases principais, e recupera o `metabase_app` sem reprovisionar; a cópia física com WAL é o padrão em produção, mas pede mais um serviço e configuração do servidor. Em troca, as cópias ficam no mesmo disco: protegem de erros lógicos, não de uma avaria], [0024],
  )]

] <tab-8-alternativas>
O que ficou de fora da arquitetura está também na #ref(<sec-3-4>). As duas últimas linhas (ADR-0024 e ADR-0025) foram decididas com as alternativas comparadas antes de implementar.

== Estratégia de testes
<sec-8-3>
=== Tipos de testes
#figure(kind: table, caption: [Tipos de testes e o que verificam])[

#align(center)[#table(
    columns: (auto, 0.8fr, 1.6fr),
    align: (left,left,left,),
    table.header([Tipo], [O que verifica], [Exemplos],),
    table.hline(),
    [Estrutura], [esquemas, chaves, restrições, permissões], [esquemas, tabelas e vistas esperados (hoje 50 tabelas e 11 vistas no DW); chaves estrangeiras validadas; papel do Metabase com `SELECT` só nos 17 objetos autorizados],
    [Reconciliação], [os dados não mudam entre camadas], [CSV = origem; origem = DW, com as diferenças explicadas pela quarentena; documentos do MongoDB = cópia das reviews na `raw`, semana a semana],
    [Qualidade], [regras Q01--Q13 e quarentena], [contagens de quarentena por regra; nenhuma linha apagada],
    [Comportamento do ETL], [idempotência, recusas, falhas e retoma], [repetir uma carga não altera os dados de negócio; uma falha não deixa nenhuma fonte parcialmente aplicada; uma interrupção fica registada como falha; a carga inicial interrompida pode ser retomada (I75)],
    [Anti-fuga (C1)], [nenhuma variável usa informação posterior à data de previsão], [perturbar com dados reais o período-alvo e confirmar que as variáveis não mudam (@sec-7-4); desde a auditoria final, comparar a escala do Google Trends com a de uma descarga feita na origem (@sec-9-fuga-gt)],
    [Resultados], [os números publicados são reproduzidos], [MAE do sazonal ingénuo; M2 melhor do que M0 nas três métricas; março de 2020 sinalizado como anomalia; os números escritos nos dashboards iguais aos do DW],
    [Dashboards], [consultas, cartões, textos e acessos], [todos os cartões com dados; avisos de validade presentes; cada perfil só vê os seus dashboards],
    [Micro-lotes], [velocidade sem fuga de informação], [os #emph[watermarks] avançam uma semana por lote; nenhum facto a partir da referência; o DW principal fica igual],
  )]

] <tab-8-3>
=== Atomicidade e idempotência
Os testes verificam as três propriedades descritas na @sec-6-7, com o mesmo âmbito: atomicidade por fonte, e não por etapa (I32), com a retoma só das fontes em falta (I75); idempotência dos dados de negócio, com os metadados técnicos de execução a mudar; e idempotência no MongoDB, por `_id` determinístico e #emph[upsert] (repetir a carga alterou 0 documentos e 0 linhas).

=== Onde correm os testes
Os testes que carregam ou alteram dados correm, em regra, em #strong[bases temporárias] no servidor do DW, criadas e apagadas pelos próprios testes. Não tocam no DW principal nem na base de origem do ambiente em que correm.

Há duas exceções:

- #strong[Os 5 testes de idempotência] (Fases 3, 4, 5, 6 e 9): repetem, sobre o DW principal do ambiente, a carga das fontes internas, a do Google Trends, a análise, a previsão e a carga das reviews, só para confirmar que nada muda nos dados de negócio.
- #strong[Os 2 testes `lento` da Fase 1] (`test_fase1_reimportacao`): apagam e recriam a base de origem do ambiente em que correm, para verificar que a reimportação produz exatamente o mesmo resultado e que uma falha a meio deixa a base como estava. São destrutivos; correram no computador do grupo a partir de 10/12/2026, a última vez a 19/12/2026, e a origem ficou igual.

Dos outros 5 testes `lento`, os 4 da Fase 10 correm os micro-lotes numa base temporária e verificam no fim que o DW principal ficou igual, e o da P-10 (Fase 5, desde 15/12/2026) só lê o DW principal, em transações só de leitura, durante cerca de 3 min.

=== Marcadores
#let testes-recolhidos = csv(bytes(lista-testes), row-type: dictionary)
#let com-marca(m) = t => m in t.marcadores.split(" ")
#let n-testes(f) = testes-recolhidos.filter(f).len()
#let por-omissao(t) = t.selecao == "rápida"
Os marcadores separam os testes pelo custo e pelo que precisam para correr, e o `--strict-markers` recusa os que não estão no `pytest.ini`. Dos #testes-recolhidos.len() testes recolhidos pelo pytest a #recolha-pytest.data.split("-").rev().join("/"), #n-testes(por-omissao) formam a bateria por omissão (`not lento and not completo`, o filtro do `pytest.ini`), que corre em cada fase e no fim e inclui os testes de Docker, do Metabase e do MongoDB; #n-testes(t => por-omissao(t) and com-marca("unitario")(t)) deles são `unitario`, sem bases nem serviços, e correm na CI e no #emph[hook] de pré-commit. Ficam de fora os #n-testes(com-marca("completo")) `completo`, que carregam todo o histórico em bases temporárias (equivalência entre carga incremental e carga única, reconciliação total e anomalia de março de 2020) ou, desde 15/12/2026, refazem a partir da `raw` do DW principal, só lida, a primeira extração das reviews (E50), e os #n-testes(com-marca("lento")) `lento`. Os outros marcadores dizem de que serviço ou dados o teste precisa; a contagem de cada um está na #ref(<tab-e-1>). A @tab-8-5 conta os testes de cada fase a partir da mesma recolha que a #ref(<tab-e-2>), sem cópias à mão; o critério de aceitação de cada fase está nessa tabela.

#let fases-dos-testes = (
  ("0", [Estrutura e ambiente]),
  ("1", [Base de origem]),
  ("2", [DW: esquemas, controlo e dimensões]),
  ("3", [ETL dos factos internos]),
  ("4", [Google Trends]),
  ("5", [Indicadores, deteção precoce e alertas]),
  ("6", [Previsão por atributo]),
  ("7", [Metabase]),
  ("9", [Reviews em MongoDB]),
  ("10", [Micro-lotes]),
)
#let do-relatorio(t) = t.ficheiro.contains("test_relatorio")
#let grupos-de-testes = (
  ..fases-dos-testes.map(((f, nome)) => ([#f --- #nome], t => t.fase == f)),
  ([Unitários transversais], t => t.fase == "unitários" and not do-relatorio(t)),
  ([Ferramentas do relatório], t => t.fase == "unitários" and do-relatorio(t)),
  ([Outros], t => t.fase != "unitários" and t.fase not in fases-dos-testes.map(((f, _)) => f)),
)
#let celula-ficheiros(ts) = {
  let fs = ts.map(t => t.ficheiro).dedup()
  let nomes = fs.map(f => f.split("/").last().trim(".py", at: end))
  if fs.all(f => f.starts-with("tests/unitarios/")) {
    let pasta = if nomes.all(n => n.starts-with("test_relatorio")) { "tests/unitarios/test_relatorio*" } else { "tests/unitarios/" }
    [#raw(pasta) (#fs.len())]
  } else if fs.len() > 2 {
    let prefixo = nomes.first().split("_").slice(0, 2).join("_")
    if nomes.all(n => n.starts-with(prefixo)) [#raw(prefixo + "_*") (#fs.len())] else [#fs.len() ficheiros por tema]
  } else {
    nomes.map(raw).join[, ]
  }
}
#let celula-dos-quais(ts) = {
  let n-unit = ts.filter(com-marca("unitario")).len()
  let partes = ()
  if n-unit == ts.len() { partes.push[todos unitários] } else if n-unit > 0 { partes.push[#n-unit unitários] }
  for m in ("lento", "completo") {
    let n = ts.filter(com-marca(m)).len()
    if n > 0 { partes.push[#n #raw(m)] }
  }
  if partes.len() == 0 [---] else { partes.join[; ] }
}
#figure(kind: table, caption: [Testes por fase (a #recolha-pytest.data.split("-").rev().join("/"))])[

#align(center)[#table(
    columns: (1fr, 1fr, auto, auto),
    align: (left,left,right,left,),
    table.header([Fase], [Ficheiros], [Testes], [Dos quais],),
    table.hline(),
    ..grupos-de-testes.map(((nome, pertence)) => {
      let ts = testes-recolhidos.filter(pertence)
      if ts.len() == 0 { () } else { (nome, celula-ficheiros(ts), [#ts.len()], celula-dos-quais(ts)) }
    }).flatten(),
    [#strong[Total]], [#testes-recolhidos.map(t => t.ficheiro).dedup().len() ficheiros], [#strong[#testes-recolhidos.len()]], [#testes-recolhidos.filter(com-marca("unitario")).len() unitários],
  )]

] <tab-8-5>
Além dos testes, as Fases 4 a 7 e 9 têm verificações só de leitura sobre o DW principal de cada ambiente (`verificar_fase4` a `verificar_fase7` e `verificar_fase9`).

=== Pirâmide de testes, integração contínua e #emph[hook] (decisão D-08)
Até 31/10/2026, quase todos os testes eram de aceitação por fase. Precisavam das bases e dos dados reais, que não estão no Git, e demoravam cerca de 20 minutos. Não serviam, por isso, para uma verificação antes de cada commit nem para uma CI. A decisão D-08 organizou a bateria em pirâmide (ADR-0016):

- #strong[Testes unitários:] marcados `unitario`, em `tests/unitarios/` e nas fases. Usam dados sintéticos e valores calculados à mão e não precisam das bases. Cobrem as transformações e as regras de qualidade, o calendário, os indicadores e as variáveis D+14 (incluindo as regras anti-fuga), as métricas, a avaliação dos alertas, os micro-lotes e as reviews. Cobrem também a escala do Google Trends, a deteção fora da dobra e a experiência de robustez, e verificam, sem DW, que nenhum script SQL aplicado mudou (ETL-09), comparando os ficheiros com um manifesto SHA-256 versionado (`database/dw/manifesto_sha256.csv`, exportado de `ctl.script_sql`), e os pressupostos da importação da origem, com dados sintéticos. São 712 (2 min 27 s a 19/12/2026).
- #strong[Integração contínua:] a CI do GitHub (`.github/workflows/ci.yml`) instala o `requirements.lock` e corre o `ruff`, a validação do Docker Compose (sem arrancar contentores) e os testes unitários, em cada #emph[pull request] e em cada #emph[push] para o `main`.
- #strong[#emph[Hook] de pré-commit do Git:] recusa ficheiros com mais de 5 MB, caminhos de dados e o `.env`, e corre os testes unitários quando o commit tem código, SQL, dependências ou configuração, ou só muda o manifesto dos scripts SQL. Só atua nos clones onde foi ativado e pode ser contornado; a barreira comum é a CI.
- #strong[Testes de integração e de aceitação por fase:] continuam a correr sobre as bases e os dados reais, à mão, porque os dados não estão no Git.

Na bateria final de 19/12/2026, `pytest -m unitario` deu 711 aprovados e 1 ignorado (precisa do pandoc, que só serviu a conversão inicial do relatório), em 2 min 27 s, e o #emph[hook] deu o mesmo depois da correção descrita na @sec-8-4; no commit da correção, a CI deu 708 aprovados e 4 ignorados, porque 3 testes precisam do Typst e da fonte Carlito, que a CI não tem. A evolução das contagens está na #ref(<tab-e-3>) e na @tab-8-6.

== Validação no computador do grupo
<sec-8-4>
Cada fase foi validada no computador do grupo (Windows, Docker Desktop, Python 3.14). Até 31/10/2026, as fases também correram no ambiente de desenvolvimento (Linux). Os resultados de cada fase e de cada ambiente, com as datas, estão na #ref(<tab-e-3>), tal como as execuções intermédias da bateria, a 09 e 10/11/2026, depois das Fases 9 e 10. A @tab-8-6 mostra as quatro execuções que fecham uma etapa: o fim das Fases 0 a 7, a execução final, a verificação final e a bateria final, antes da entrega.

#figure(kind: table, caption: [Bateria de testes no computador do grupo (31/10, 10/12, 11/12 e 19/12/2026)])[

#align(center)[#table(
    columns: (0.7fr, 2fr, 1.3fr),
    align: (left,left,left,),
    table.header([Data], [Resultado registado], [Observações],),
    table.hline(),
    [31/10/2026], [bateria rápida: #strong[201 aprovados, 0 ignorados, 0 falhados], 7 não selecionados (os `lento` e `completo`); 20 min 38 s], [fim das Fases 0 a 7, com Docker e Metabase ligados, depois da correção I75],
    [10/12/2026], [bateria por omissão: 390 aprovados em 48 min; `completo`: 5 aprovados em 22 min; `lento`: 6 aprovados em 8 min. Ao todo, 401 testes, todos a passar, 207 deles unitários. Verificadores: 30/30, 18/18, 13/13, 13/13 e 14/14 (Fases 4, 5, 6, 7 e 9); 7 dashboards e 47 cartões com dados], [na 1.ª execução, 389 aprovados e 1 falhado: o teste comparava a precisão dos alertas com 37,5% fixos. Passou a compará-la com o cálculo da D-03 e foi repetido com sucesso],
    [#strong[11/12/2026 (verificação final)]], [bateria por omissão: #strong[433 aprovados e 1 ignorado] em 30 min 19 s; `completo`: #strong[5 aprovados] em 16 min 45 s; `lento`: #strong[6 aprovados] em 6 min 04 s. Ao todo, #strong[445 testes: 444 aprovados e 1 ignorado], 249 deles unitários. Verificadores: 30/30, 18/18, 13/13, 13/13 e 14/14; 7 dashboards e 47 cartões com dados], [depois das correções da verificação final; o ignorado precisa do pandoc, que só serviu a conversão inicial do relatório],
    [#strong[19/12/2026 (bateria final)]], [1.ª passagem (commit `eec5b3f`): bateria por omissão com 948 aprovados, 4 falhados, 3 erros e 1 ignorado, em 46 min 29 s; `completo`: #strong[6 aprovados] em 18 min 05 s; `lento`: #strong[7 aprovados] em 8 min 49 s; `unitario`: 711 aprovados e 1 ignorado, em 2 min 27 s. 2.ª passagem da bateria por omissão, depois da correção (commit `fe2534d`): #strong[956 aprovados e 1 ignorado] em 46 min 27 s. Ao todo, #strong[970 testes: 969 aprovados e 1 ignorado], 712 deles unitários. Verificadores, na 1.ª passagem: 30/30, 18/18, 13/13, 13/13 e 14/14; 7 dashboards e 49 cartões com dados; `ruff` sem erros], [as 4 falhas e os 3 erros, todos em `tests/test_reprocessamento.py`, vinham de um defeito de integração, descrito a seguir; a correção só mudou o extrator da `raw` das fontes internas e os testes do reprocessamento, por isso os `completo` e os `lento` não foram repetidos; o ignorado é o mesmo de 11/12/2026],
  )]

] <tab-8-6>
A bateria rápida de 31/10/2026 é a que hoje se chama bateria por omissão; as linhas de 10/12/2026, 11/12/2026 e 19/12/2026 incluem também os testes `completo` e `lento`. Até 31/10/2026, estes só tinham corrido no ambiente de desenvolvimento, com o mesmo código e os mesmos CSV, mas não no computador do grupo; passaram num clone limpo em Windows na auditoria inicial (208/208) e no computador do grupo a 10/12/2026. O estado de cada grupo de testes por ambiente está na #ref(<tab-e-4>), seguida dos ignorados e do falhado do ambiente de desenvolvimento.

A bateria final de 19/12/2026 encontrou um defeito que os testes unitários e a CI não mostravam. O reprocessamento a partir da `raw` (E50) e a lista de supressão (RC8) foram desenvolvidos em separado e juntos por #emph[cherry-pick] a 15/12/2026. O RC8 passou a lista como 4.º argumento de `FonteInterna.extrair`, o extrator de cada fonte interna, e o extrator que lê da `raw` ficou com 3 argumentos e sem a lista. O teste unitário fixava a assinatura antiga e continuou a passar; só os testes de integração, que reprocessam em bases temporárias, falharam, e o `verificar_reprocessamento` parou com o mesmo erro. A correção (commit `fe2534d`), feita antes da entrega e sem mudar nenhum número publicado, dá ao extrator da `raw` o contrato do extrator da origem e aplica a lista de supressão aos talões, para que um titular eliminado não volte num reprocessamento. O teste unitário passou a exigir a assinatura de `FonteInterna.extrair` (falhava antes da correção e passa depois), e um teste de integração novo confirma que, com um cliente na lista, a origem e a `raw` dão as mesmas linhas, sem esse cliente. A lição é de processo: juntar ramos por #emph[cherry-pick] sem correr a bateria de integração deixou o defeito passar durante 4 dias, porque a CI e o #emph[hook] só correm os testes unitários. A correção está coberta pelos 21 testes do reprocessamento (7 unitários e 14 de integração), em bases temporárias pequenas, e pela comparação dos cinco factos com o DW principal (`verificar_reprocessamento` na escala completa, nos dois sentidos), que correu no mesmo dia, depois da correção: 5~398~331 linhas iguais, 0 diferenças.

=== Desempenho das consultas e tamanho por camada (P-20, 15/12/2026)
Até 15/12/2026 não tinha havido avaliação formal de desempenho: só o limite de 120 s por consulta e medições pontuais (RO5, #ref(<cap-4>)). A P-20 mediu, com o protocolo, as hipóteses e a regra de leitura registados antes (`docs/ideias.md`), as 47 consultas registadas dos dashboards, em SQL e pela API do Metabase, a frio e a quente; os planos das três mais lentas e da extração de talões; e o tamanho por camada. Só leu as bases (o resumo MD5 das tabelas de resultados ficou igual antes e depois); a única exceção foram os reinícios do contentor do DW, para as medições a frio. A @tab-8-desempenho resume as leituras, e o #ref(<anexo-h>) (H.6) tem o valor de cada consulta e os desvios. O principal desvio é o endereço: o cliente de medição pediu ao Metabase em `127.0.0.1`, e não no `localhost` do `.env`, com o qual cada pedido demorava mais cerca de 2,05 s (o IPv6 era recusado) e todos os cartões passariam de 1 s. Pela regra, a H1 ficaria igual, mas as classes mudariam; pelo `running_time` do Metabase, que não depende do cliente, as classes são as mesmas.

#figure(kind: table, caption: [Desempenho das consultas e tamanho por camada (P-20, 15/12/2026, num portátil)])[

#align(center)[#table(
    columns: (0.9fr, 1.7fr, 0.9fr),
    align: (left,left,left,),
    table.header([Medida], [Resultado], [Leitura pela regra registada],),
    table.hline(),
    [Classes dos 47 cartões (pela API, a quente, mediana de 5 execuções, relógio do cliente)], [42 respondem em 1 s ou menos, 5 em mais de 1 s e até 10 s, e 0 em mais de 10 s. Os 5 do meio são os 4 da `dw.vw_loja_semana` (3,8 a 5,1 s) e o do MASE (5,6 s)], [#strong[H1 confirmada]: todos os cartões respondem em 10 s ou menos],
    [A frio (1.ª execução depois de reiniciar o contentor do DW, sem controlar a cache do sistema operativo)], [razão entre o tempo a frio e a mediana a quente de 0,9 a 9,2 nas 47 consultas (mediana 2,3)], [publica-se, sem classificação],
    [Custo do Metabase (mediana pela API menos mediana em SQL, a quente)], [de −0,020 a 0,39 s nos 47 cartões (mediana 0,053 s)], [publica-se como custo do Metabase],
    [CTE da `dw.vw_loja_semana`], [o plano mostra `CTE Scan` em `reposicoes` e `taloes`], [materializadas],
    [Causa para o ADR-0020 (plano a quente da `l_tabela`)], [5~900 ms de execução, com o custo da instrumentação do `EXPLAIN (ANALYZE, BUFFERS)`\; o nó com o maior tempo exclusivo é «Incremental Sort», com 1~300 ms (22,4%)], [nota datada no ADR-0020],
    [Extração de talões na origem], [semanal: `Index Scan` em `ix_compra_data_hora`\; carga inicial: `Index Scan` na chave primária (`compra_cliente_pkey`), sem `Seq Scan`], [#strong[H2 refutada]],
    [Tamanho por camada], [DW de 2,6 GB, com 1~479 MB na `raw`\; os índices são 38,2% do DW; o DW ocupa 4,1 vezes a soma das entradas], [descritivo (#ref(<tab-1-3>))],
  )]

] <tab-8-desempenho>
Uma máquina, uma data e uma execução; os tempos são de ordem de grandeza, sem intervalos de confiança.

== Auditorias técnicas internas
<sec-8-5>
Houve três auditorias técnicas ao sistema, todas #strong[internas]: foram conduzidas no âmbito do próprio projeto, com apoio de IA, e não por uma entidade externa. As três foram só de leitura; as correções vieram depois, com aprovação.

=== Auditoria da Fase 8 (até 31/10/2026)
Depois da Fase 7, uma auditoria técnica global recalculou os resultados por um caminho de código separado do das fases, a partir dos CSV ou dos factos de base, com scripts só de leitura (`docs/auditoria/`\; relatório em `docs/auditoria_fase8.md`): a reconciliação CSV → origem → DW ficou completa, com os talões iguais linha a linha e as diferenças explicadas pela quarentena; os indicadores e as métricas foram recalculados com diferença 0 nos indicadores e ≤ 4,4 × 10#super[−16] nas métricas; a anti-fuga foi confirmada no código e nos dados; os dashboards ficaram iguais ao DW; e o DW do grupo ficou igual ao de desenvolvimento, exceto o ETS na 3.ª casa decimal (#ref(<tab-f-1>)). Não foi encontrado nenhum erro de dados nem de cálculo, mas 3 problemas de gravidade média e 7 de gravidade baixa, de apresentação, configuração ou documentação (os códigos M1--M3 e B1--B7 são achados, e não os modelos de deteção): os principais eram o dashboard 2, que confundia a precisão dos alertas com a de ordenação e não tinha a ressalva de validade de 2019, e a partilha pública do Metabase, que estava ativa. A decisão sobre cada um está na #ref(<tab-f-2>), e as correções aprovadas foram aplicadas e validadas no computador do grupo (#ref(<tab-e-3>), Fase 7).

A auditoria não cobriu a retoma de uma carga inicial interrompida a meio. Esse problema foi encontrado depois, na revisão do @cap-6, e corrigido com a decisão I75 e 3 testes novos.

=== Auditoria inicial (07--08/11/2026)
Auditou o único commit então existente no repositório (`2641f0f`) e reproduziu o sistema completo num clone limpo, em Windows (@sec-8-6). Deixou ao grupo as decisões D-01 a D-13 (`docs/ideias.md`): as aprovadas deram as Fases 9 e 10 e os primeiros ADR, e a lista está na #ref(<tab-3-decisoes>). A D-13 decidiu não replicar o protocolo de avaliação do artigo do Visuelle 2.0 (@sec-9-5).

=== Auditoria final (10/12/2026)
Auditou o `main` no commit `6ca6eef`, com 9 revisores, um por dimensão, e um verificador cético por dimensão, que reabriu cada evidência e tentou refutar o achado. Deu 184 achados, nenhum refutado (165 confirmados e 19 parciais): 0 críticos, 25 altos, 67 médios, 61 baixos e 31 cosméticos. O relatório está em `docs/auditoria/2026-12-10-auditoria-final.md`; os achados por dimensão e severidade estão na #ref(<tab-f-7>).

O tema mais frequente era este relatório, que ainda descrevia o sistema de 31/10/2026. Os achados que mais pesam são os de rigor metodológico, porque mudam números:

- a fuga de escala do Google Trends nas variáveis do produto (@sec-9-fuga-gt);
- a codificação dos atributos e o limiar do alerta calculados dentro da amostra (dívida H-02, @sec-9-2);
- a falta de uma referência simples e de um período independente para avaliar a deteção;
- falsos negativos no filtro de vestuário das reviews.

As correções destes quatro pontos foram #strong[pré-registadas] antes de correr (P-04 a P-07, em `docs/ideias.md`): o que se corrige, a ordem das execuções e a regra que decide como se lê cada resultado. A data do commit do pré-registo serve de prova. Assim, a leitura não se escolhe depois de ver os números, e os resultados desfavoráveis publicam-se como os outros (@sec-9-1).

A auditoria encontrou também defeitos pequenos no código, corrigidos com testes: por exemplo, execuções interrompidas que ficavam «em_curso», extrações da origem fora de uma transação só de leitura e um `criar_dw --atualizar` que não detetava um script SQL alterado depois de aplicado. A reexecução encontrou mais três, também corrigidos, entre eles o modelo operacional, que não era guardado (RM9; lista no #ref(<anexo-f>), F.4).

=== Verificação dos números finais por outro caminho de código (P-21, 14/12/2026)
O script `docs/auditoria/a8_numeros_finais.py`, só de leitura, recalculou em SQL e NumPy, sem importar `src.analise` nem treinar, com a regra de leitura registada antes (P-21): o alvo de cada produto é #strong[igual] ao do DW (0 diferenças, nulos incluídos), e o IC de 95 % de M2 − M0 na WAPE de 2019 tem #strong[reprodução exata] (−0,064 \[−0,097; −0,041\], |Δ| = 0). Esta verificação não é independente: usa as mesmas definições e foi escrita pelo grupo (F.5, #ref(<tab-f-11>)).

== Reprodutibilidade
<sec-8-6>
=== O que está implementado
O sistema pode ser recriado a partir de scripts, sem passos manuais na base de dados:

- #strong[bases:] `importar_origem` cria e povoa a origem a partir dos CSV; `criar_dw` cria o DW, e `criar_dw --atualizar` aplica ficheiros SQL novos sem apagar dados e recusa os que mudaram depois de aplicados (RM2);
- #strong[MongoDB:] `configurar_mongo` cria os papéis de leitura e de escrita, as coleções e os índices; `importar_reviews` carrega os documentos a partir dos ficheiros oficiais, depois de verificar o manifesto SHA-256;
- #strong[cargas e análise:] `main_etl` (etapas `dimensoes`, `factos_internos`, `google_trends` e `reviews`), `main_analise` e `main_microlotes`, por etapa e data de referência;
- #strong[dashboards como código:] consultas em `database/queries/`, especificação em `src/metabase/dashboards.py` e provisionamento idempotente por API (RM3);
- #strong[modelos determinísticos:] `random_state = 0`\; os modelos são retreinados em cada execução (RM6), e os 5 modelos de produto do corte operacional ficam guardados em `modelos/`, com SHA-256, commit, parâmetros e registo de versões; `python -m src.analise.artefactos` lista-os e confere-os (RM9);
- #strong[reprocessamento a partir da `raw`:] `verificar_reprocessamento` reconstrói os factos numa base temporária só a partir da `raw` do DW, com o código de carga do ETL, e compara-os com os do DW por chaves naturais, nos dois sentidos; com os dados reais, os 5~398~331 factos reconstruídos, sem a origem nem o MongoDB, são iguais aos do DW (0 diferenças, em 6 min 17 s), depois de corrigido o defeito de integração descrito na @sec-8-4, e a primeira extração das reviews dá as mesmas 6~433 linhas do facto;
- #strong[cópias de segurança:] `copias guardar` faz cópias lógicas da origem, do DW, do `metabase_app` e do MongoDB, com manifesto SHA-256, e `copias verificar` restaura-as em bases temporárias e compara-as com a impressão tirada no momento da cópia (RM8, parcial; ADR-0024). O teste usa bases sintéticas, e a execução sobre as quatro bases principais não foi feita. A recuperação continua a assentar na reconstrução a partir das fontes imutáveis e do código;
- #strong[ambiente:] `requirements.lock` com as versões exatas do ambiente validado (D-07), testado num ambiente virtual novo; imagens com versão exata nos quatro serviços (Metabase `v0.58.38`, MongoDB `8.0.34` e PostgreSQL `16.15`, desde 14/12/2026), verificada pelo `test_fase0_docker`.

A sequência completa de comandos está no `README.md` (secção «Utilização») e no #ref(<anexo-h>). Cada fase foi construída com estes comandos, e a auditoria da Fase 8 confirmou que o DW do grupo é igual ao de desenvolvimento.

=== Quatro reproduções a partir de bases vazias
A reprodução de ponta a ponta tem dois âmbitos: a #strong[cadeia de dados e análise] (origem, DW, ETL, indicadores, modelos e avaliação) e o #strong[sistema completo] (a cadeia mais o Metabase e os dashboards, recriados num Metabase isolado, com a sua própria base de metadados). Houve quatro reproduções, em datas e ambientes diferentes. As três primeiras estão na @tab-8-9, com as condições, os passos e as comparações no #ref(<anexo-f>); a quarta (P-23), noutra máquina, tem o detalhe no repositório.

- #strong[Cadeia de dados e análise (31/10/2026).] A sequência do README correu no ambiente de desenvolvimento (Linux), em bases temporárias novas, com o código de então (igual ao do computador do grupo, por SHA-256), os CSV originais e a referência 2020-02-24, e com um guarda que confirmava o servidor e a base antes de cada comando. Terminou sem erros, em cerca de 7 minutos; os verificadores deram 30/30, 18/18 e 13/13; a origem ficou igual à de referência, e o DW igual nas dimensões, nos factos, nas tabelas `ml` e nos incrementos da `raw` (25 das 39 tabelas de então; as 14 outras são técnicas ou de histórico). A equivalência com o DW do computador do grupo vem da auditoria da Fase 8 (@sec-8-5). Detalhe: F.2 (Tabelas #ref(<tab-f-3>, supplement: none) a #ref(<tab-f-5>, supplement: none)) e `docs/validacao_e2e.md`.
- #strong[Sistema completo, na auditoria inicial (07--08/11/2026).] A sequência do README correu num clone limpo, em Windows, numa stack Docker Compose isolada, com portas próprias, incluindo o Metabase: terminou sem erros em cerca de 24,5 minutos, as contagens e somas de negócio coincidiram com as da Fase 8, a bateria completa deu 208/208 testes (com os `completo` e os `lento`) e o `verificar_fase7` deu 12/12, com os 43 cartões de então a devolver dados. O sistema ainda não tinha o MongoDB nem os micro-lotes (secção 3 de `docs/auditoria/2026-11-08-auditoria-inicial.md`).
- #strong[Sistema final, de raiz (P-22, 15/12/2026).] No computador do grupo, a partir de um clone limpo, com um `.venv` novo e bases temporárias nos mesmos servidores, e com o critério de equivalência e a regra de leitura registados antes de clonar (`docs/ideias.md`). Foi a primeira reprodução do sistema final, com o MongoDB, as experiências das reviews e de robustez e as correções P-04 a P-07, mas sem o Metabase nem os micro-lotes. Todos os comandos terminaram com código 0, e os dos passos do README somaram cerca de 38 min; os verificadores deram 30/30, 18/18, 13/13 e 14/14; 41 das 42 tabelas que têm de ser iguais e as 2 coleções do MongoDB são iguais pelo critério; e as bases principais ficaram iguais antes e depois. Difere `ctl.script_sql`: 6 dos 18 SHA-256, só por fins de linha (LF no DW principal, onde esses 6 scripts foram aplicados com `--atualizar`, e CRLF no clone em Windows). Detalhe, desvios e evidência: F.6 (#ref(<tab-f-12>)), secção 7 de `docs/validacao_e2e.md` e `docs/auditoria/e2e-2026-12-15/`.
- #strong[Sistema final, noutra máquina, por um membro do grupo (P-23, 19/12/2026).] Seguindo o README do commit `e23624a`, de 15/12, com o critério e a regra de leitura registados antes de pedir a reprodução (`docs/ideias.md`). Quem reproduziu não participou na escrita do README nem nas execuções de referência, mas já tinha instalado uma versão anterior. A máquina (Windows 11, Intel Core i9-14900HX, 29,7 GB de RAM; 32 CPU e 14,5 GiB no Docker/WSL2) criou de raiz os contentores, os volumes e o MongoDB, o que a P-22 não testava; o Metabase e os micro-lotes ficaram de fora (âmbito opcional). O âmbito obrigatório (passos 1 a 8 e 10, os quatro verificadores, a bateria unitária e um script de contagem) levou cerca de 45 min de execução dos comandos e 2 h 25 min de relógio. O critério cumpriu-se nas quatro partes: verificadores 30/30, 18/18, 13/13 e 14/14; as 32 contagens do #ref(<anexo-a>) iguais; a bateria unitária sem falhas (587 aprovados e 2 ignorados, por faltarem o Typst e o pandoc); e as 7 leituras da robustez, as WAPE de 2019 do M2 e do M0 e o IC de M2 − M0 iguais. A impressão digital, descritiva, difere em 6 das 37 tabelas: as previsões dos 6 modelos ajustados ao nível do atributo (todos menos o sazonal ingénuo), as duas comparações desses modelos e três tabelas que não dependem delas (`ml.avaliacao_deteccao`, `ml.robustez_deteccao` e `ml.sensibilidade_par_ativo`), sem diferença à precisão impressa; as previsões dos 5 modelos de produto são iguais, e a causa não foi medida. Nos números que as saídas gravadas permitem comparar (os ganhos e os IC das 108 linhas da previsão por atributo e as médias impressas da deteção e da robustez), só a linha do ETS na categoria muda: 6 dos 9 números da sua linha na @tab-7-9 (e na #ref(<tab-g-3>)), em 1 ou 2 unidades na 3.ª casa decimal, sem mudar a leitura; o resto das Tabelas #ref(<tab-g-1>, supplement: none) a #ref(<tab-g-8>, supplement: none) (os valores por corte da deteção e as outras métricas) não se comparou. Pela regra de leitura registada, aplicada apesar do prazo (pela letra, seria «não feita»), a leitura é #strong[«reproduzida com desvios»]: com a saída redirecionada para um ficheiro, um comando do passo 8 falhou ao imprimir um carácter fora da página de código do Windows, depois de gravar os resultados, e o README não dizia como o evitar (corrigido depois). Os desvios ao registo, entre eles o prazo, estão na @sec-9-2 («Limitações da validação»). Detalhe e evidência: `docs/auditoria/reproducao-membro-2026-12-16/`.

#figure(kind: table, caption: [Âmbito da reprodução de ponta a ponta])[

#align(center)[#table(
    columns: (0.9fr, 1fr, 1fr, 1fr),
    align: (left,left,left,left,),
    table.header([Componente], [31/10/2026: Linux, bases temporárias], [07--08/11/2026: auditoria, Windows, clone limpo e stack Compose isolada], [15/12/2026: sistema final, de raiz (P-22), clone limpo e bases temporárias nos mesmos servidores],),
    table.hline(),
    [Base de origem (a partir dos CSV)], [#strong[sim], igual à origem de referência do ambiente de desenvolvimento], [#strong[sim], com os CSV verificados pelo manifesto], [#strong[sim]: as 9 tabelas iguais pelo critério registado],
    [DW: estrutura, dimensões, factos, quarentena, #emph[watermarks]], [#strong[sim], igual ao DW de referência do ambiente de desenvolvimento nos dados de negócio], [#strong[sim]: contagens e somas de negócio iguais às da Fase 8], [#strong[sim] nos dados de negócio: 32 de 33 tabelas iguais pelo critério; difere `ctl.script_sql` (SHA-256 de 6 scripts, só por fins de linha)],
    [Indicadores, modelos, previsões e avaliação], [#strong[sim], igual nos dados de negócio], [#strong[sim]\; o ETS difere na 3.ª casa decimal entre Windows e Linux, como já documentado], [#strong[sim]: as 11 tabelas `ml` e os factos analíticos iguais pelo critério, com o mesmo `pip freeze`],
    [MongoDB e reviews (Fase 9)], [#strong[não] (ainda não existiam)], [#strong[não] (ainda não existiam)], [#strong[sim]: `reviews` e `produtos` com o mesmo SHA-256],
    [Metabase e dashboards], [#strong[não]], [#strong[sim]: `verificar_fase7` 12/12 e 43 cartões com dados], [#strong[não] (fora, como registado)],
    [Arranque por Docker Compose], [#strong[não]: as bases temporárias foram criadas diretamente no PostgreSQL], [#strong[sim]], [#strong[não]: nenhum `docker compose` a partir do clone; bases criadas à mão],
    [Execução em Windows, num computador do grupo], [#strong[não]], [#strong[sim], incluindo os testes `completo` e `lento`], [#strong[sim], na mesma máquina e nos mesmos servidores (contentores)],
    [Leitura pela regra registada antes], [---], [---], [#strong[não equivalente]: difere só `ctl.script_sql` (ver abaixo)],
  )]

] <tab-8-9>
Com as duas primeiras reproduções, todo o sistema de então, incluindo a interface, foi recriado a partir dos scripts, e o requisito RM1 passa a #strong[implementado] (@cap-4). Na terceira, pela regra registada, a leitura é #strong[«não equivalente»], e a reprodução nem devia ter começado: a mesma diferença em `ctl.script_sql` já tinha feito falhar uma pré-condição (desvio declarado). A diferença está no registo dos scripts SQL aplicados, e não nos dados: nenhum número publicado vem dessa tabela, por isso nenhum muda, e não se mudou código, critério nem DW principal. A lista fechada das tabelas que podem diferir foi feita conhecendo as diferenças de 31/10, por isso não é uma previsão cega. As três da tabela foram feitas pelo próprio grupo, com apoio de IA. A de 15/12/2026, na mesma máquina e nos mesmos servidores (contentores), não testa a criação dos contentores e dos volumes nem o arranque do MongoDB, e a soma de `hashtext` por tabela é uma impressão digital, e não uma comparação linha a linha. A quarta (P-23) testa essa parte noutra máquina, mas foi feita por um membro do grupo, e não por alguém de fora do grupo.

=== Reexecução com as correções da auditoria final (10/12/2026)
Não é uma reprodução a partir de bases vazias: os mesmos scripts aplicaram as correções ao DW principal, depois de um instantâneo para comparar e voltar atrás, começando por uma execução só com a correção do Google Trends, para isolar o seu efeito (@sec-9-fuga-gt). Os verificadores deram 30/30, 18/18, 13/13, 13/13 e 14/14 (Fases 4, 5, 6, 7 e 9), e os 47 cartões de então devolveram dados. Os passos, as verificações e os tempos estão nas Tabelas #ref(<tab-f-9>, supplement: none) e #ref(<tab-f-10>, supplement: none) e na #ref(<tab-h-2>). Os números desta execução (@cap-7) substituem os antigos em todo o relatório.

== Documentação
<sec-8-7>
#figure(kind: table, caption: [Documentação do projeto])[

#align(center)[#table(
    columns: (1.1fr, 1.8fr, 0.8fr),
    align: (left,left,left,),
    table.header([Documento], [Conteúdo], [Público],),
    table.hline(),
    [`README.md`], [arquitetura, estrutura, comandos de instalação e de execução, testes e execuções presas], [quem instala e opera o sistema],
    [`docs/fase0_ambiente.md` a `docs/fase10_microlotes.md`], [desenho, decisões, testes, resultados e limitações de cada fase, com notas datadas quando os números mudaram], [engenharia e ciência de dados],
    [`docs/decisoes/`], [25 ADR, com opções, #emph[trade-off], consequências e validação; índice em `README.md`], [todo o grupo; base da justificação deste relatório],
    [`docs/decisoes.md`], [registo histórico: decisões D1--D10, cuidados C1--C3 e decisões de implementação I1--I75, com data e justificação], [todo o grupo],
    [`docs/ideias.md`], [propostas e pré-registos P-01 a P-23 e as decisões D-01 a D-13, com estado e resultado (#ref(<sec-3-2>))], [todo o grupo],
    [`docs/diario.md`], [registo de cada sessão de trabalho desde 07/11/2026: o que foi feito, decisões menores, testes e resultados], [acompanhamento],
    [`docs/rastreabilidade.md`], [exigência do enunciado → componente → evidência → secção do relatório → estado], [verificação],
    [`docs/glossario.md` e `docs/enquadramento_5v.md`], [termos do projeto; os 5 V, com o que é real e o que é emulado], [todo o grupo],
    [`docs/plano_implementacao.md`], [plano por fases e testes de aceitação], [planeamento],
    [`docs/registo_progresso.md`], [resultados de cada fase, por ambiente, com data, até 31/10/2026], [acompanhamento],
    [`docs/acompanhamento_projeto.xlsx`], [plano de fases, testes, decisões e ficheiros; não é atualizada desde 01/11/2026], [acompanhamento],
    [`docs/auditoria_fase8.md` e `docs/auditoria/`], [as três auditorias técnicas internas e os scripts de evidência], [verificação],
    [`docs/validacao_e2e.md` e `docs/auditoria/e2e/`], [validação de ponta a ponta da cadeia de dados e análise], [verificação],
    [`docs/relatorio/`], [este relatório, em Typst, compilado e verificado por `src/utils/relatorio.py` (ADR-0022)], [avaliação],
    [`notebooks/analise_exploratoria/README.md`], [testes exploratórios e resultados], [ciência de dados],
    [textos dos dashboards], [validade e limitações junto dos resultados (RC9), com os números verificados por um teste contra o DW], [utilizadores de negócio],
  )]

] <tab-8-10>
A documentação também foi corrigida quando se afastava do código. Por exemplo, a auditoria da Fase 8 marcou como substituída a proposta técnica inicial (B6) e corrigiu a descrição do momentum (B1, I72). Na auditoria final, 12 ADR aceites foram corrigidos no próprio texto, com uma «Emenda de 2026-12-10» no topo de cada um a dizer o que mudou. Os registos datados (as auditorias antigas, `docs/decisoes.md` e `docs/registo_progresso.md`) mantêm os números da altura.

== Síntese
<sec-8-8>
#figure(kind: table, caption: [Estado da construção e da validação])[

#align(center)[#table(
    columns: (1fr, 1.3fr),
    align: (left,left,),
    table.header([Aspeto], [Estado],),
    table.hline(),
    [Construção em onze fases (0 a 10), com testes de aceitação], [implementado e validado],
    [Bateria completa no computador do grupo (970 testes, 712 unitários)], [#strong[validada] na bateria final de 19/12/2026, incluindo os `completo` e os `lento`: 969 aprovados e 1 ignorado (falta o pandoc), depois de corrigido o defeito de integração que a 1.ª passagem encontrou (@sec-8-4)],
    [Testes unitários, CI e #emph[hook] de pré-commit (D-08)], [implementado; a 19/12/2026, a CI deu 708 aprovados e 4 ignorados; não corre os testes de integração],
    [Três auditorias técnicas internas e as correções aprovadas], [concluídas; as correções da auditoria final foram pré-registadas, aplicadas e reexecutadas],
    [Verificação dos números finais por outro caminho de código (P-21)], [alvo igual e IC de M2 − M0 com reprodução exata; não é independente (#ref(<tab-f-11>))],
    [Recriação por scripts e dashboards como código], [implementado],
    [Operação: modelos guardados, agendamento, aviso de falhas e cópias de segurança], [modelos de produto do corte operacional guardados e versionados (RM9, implementado); tarefa semanal e aviso passivo de falhas (RO7, parcial); cópias lógicas com teste de restauro em bases sintéticas (RM8, parcial)],
    [Reprocessamento a partir da `raw`], [implementado; os cinco factos do DW principal (5~398~331 linhas), reconstruídos só a partir da `raw`, iguais aos do DW, depois de corrigido um defeito de integração (@sec-8-4)],
    [Reprodução de ponta a ponta da cadeia de dados e análise, a partir de bases vazias], [#strong[validada] em Linux, no ambiente de desenvolvimento (31/10/2026), com o sistema de então, anterior ao MongoDB e aos micro-lotes: igual ao DW de referência desse ambiente nos dados de negócio],
    [Reprodução do sistema completo, com um Metabase isolado], [#strong[validada] na auditoria de 07--08/11/2026 (Windows, stack Compose isolada), também antes do MongoDB e dos micro-lotes; RM1 implementado],
    [Reprodução de raiz do sistema final, sem o Metabase, num clone limpo (P-22)], [#strong[não equivalente] pela regra registada (15/12/2026): difere só o SHA-256 de 6 scripts em `ctl.script_sql`, por fins de linha; nenhum número publicado muda (@sec-8-6)],
    [Reprodução noutra máquina, por um membro do grupo, seguindo o README (P-23)], [#strong[validada, com desvios] (19/12/2026): critério cumprido nas quatro partes; desvios na @sec-9-2],
    [Justificação das ferramentas, com as alternativas], [25 ADR aceites; as alternativas dos ADR-0001 a ADR-0018 e do ADR-0023 foram reconstruídas depois da implementação; mapa na #ref(<tab-3-mapa-adr>)],
    [Documentação por fase, decisões e registo], [implementado e mantido],
  )]

] <tab-8-11>
