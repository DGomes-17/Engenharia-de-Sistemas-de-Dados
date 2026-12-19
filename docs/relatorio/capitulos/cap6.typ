// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap6_integracao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Atualizado a 2026-12-11 com a etapa das reviews (Fase 9) e os números da execução final de 2026-12-10 (Bloco 4).
#import "../zaza.typ": *

= Sistema de Integração de Dados
<cap-6>
Este capítulo descreve o processo que leva os dados das fontes ao #emph[data warehouse] (DW) apresentado no #ref(<cap-5>):

- a arquitetura do ETL e o seu funcionamento (#ref(<sec-6-1>));
- a carga incremental simulada e a sua diferença em relação a um CDC real (#ref(<sec-6-2>));
- os mapeamentos fonte-destino (#ref(<sec-6-3>));
- os níveis de validação, as regras de qualidade e a quarentena (#ref(<sec-6-4>));
- a integração das fontes externas: o Google Trends (#ref(<sec-6-5>)) e as reviews da Amazon, do MongoDB para o DW (#ref(<sec-6-reviews>));
- os fluxos de cada carga em BPMN 2.0 (#ref(<sec-6-6>));
- a idempotência, as transações e o tratamento de falhas (#ref(<sec-6-7>));
- a reconciliação entre as fontes e o DW (#ref(<sec-6-8>)).

Cada mecanismo é apresentado com o requisito que o justifica (#ref(<cap-4>)) e, quando houve escolha, com as alternativas rejeitadas, tiradas dos registos de decisão (ADR, em `docs/decisoes/`).

Tudo o que aqui se descreve corresponde ao código do repositório (`src/main_etl.py`, `src/etl/`, `src/utils/`) e foi verificado pelos testes de aceitação e pelas auditorias técnicas. O código completo não é reproduzido. Os ficheiros são indicados para consulta e os pormenores ficam nos anexos.

== Arquitetura do ETL
<sec-6-1>
=== Componentes
O ETL é um programa em Python (pandas, SQLAlchemy, psycopg2 e pymongo) organizado pelas três fases clássicas, mais duas componentes transversais de controlo e de qualidade (#ref(<fig-6-1>), #ref(<tab-6-1>)). Segue a estrutura usada nas aulas práticas (PL03 e PL04) e no projeto NextByte: extratores, transformações e carregadores separados, com um orquestrador único.

#figure(image("../figuras/fig6_1_arquitetura_etl.svg", width: 100%), placement: auto, caption: legenda(sep: [. ])[Arquitetura do ETL][As setas contínuas representam o fluxo dos dados e as tracejadas o registo de problemas e de execuções. A verde, a etapa das reviews (Fase 9).]) <fig-6-1>

#figure(kind: table, caption: [Componentes do ETL])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Componente], [Ficheiro], [Responsabilidade],),
    table.hline(),
    [Orquestração], [`src/main_etl.py`], [Interface de linha de comandos; quatro etapas (`dimensoes`, `factos_internos`, `google_trends`, `reviews`); validação do modo de carga; uma transação por fonte],
    [Extração (fontes internas)], [`src/etl/extratores/extract_origem.py`], [Lê `visuelle_origem` por janela temporal, em transações só de leitura; os factos com `COPY … TO STDOUT`],
    [Extração (Google Trends)], [`src/etl/extratores/extract_gtrends.py`], [Lê o CSV do Google Trends, verifica a integridade (SHA-256), faz a cópia de aterragem e converte de largo para longo],
    [Extração (reviews)], [`src/etl/extratores/extract_reviews.py`], [Confirma que a última carga do MongoDB veio dos ficheiros do manifesto; lê com o utilizador só de leitura, por #emph[pipeline] de agregação e em blocos de 13 semanas, só os campos usados],
    [Transformação], [`src/etl/transforms/transform_*.py`, `validacoes.py`], [Funções puras sobre #emph[DataFrames], sem acesso a bases de dados: conversão de grão, chaves de data, correspondência de termos e regras de qualidade Q01--Q06 e Q09--Q13 (a Q07 é selecionada no orquestrador e a Q08 detetada na carga)],
    [Carga], [`src/etl/loaders/loader.py`], [`COPY` para `raw` e `stg`\; inserção idempotente nos factos; deteção de registos sem dimensão (Q08)],
    [Controlo], [`src/utils/controlo.py`], [Execuções (`ctl.execucao`), erros (`ctl.erro`) e watermarks (`ctl.watermark`) (RC5)],
    [Quarentena], [`src/utils/quarentena.py`], [Registo dos problemas de qualidade com identidade estável e histórico de deteções (RC1)],
  )]

] <tab-6-1>
Duas escolhas de arquitetura merecem destaque:

+ #strong[As transformações não acedem a bases de dados.] Recebem #emph[DataFrames] e devolvem o conteúdo para `stg` e a lista de problemas encontrados. Isto permite testá-las isoladamente (testes de funções puras) e deixa a escrita no DW fora das transformações: carregador, orquestrador, controlo e quarentena, dentro da transação da fonte.
+ #strong[O ETL só lê as fontes (RO3).] Cada extração da origem abre uma transação `SET TRANSACTION READ ONLY`, e o MongoDB é lido com o utilizador `reviews_leitura`, que só tem permissão de leitura. A origem, o MongoDB e o DW são servidores diferentes (#ref(<sec-5-3>)), e a transferência é feita pelo programa, sem ligações diretas entre bases (`dblink` ou `postgres_fdw`). Na origem relacional, o código já suporta um papel só com `SELECT` (`etl_leitura`, E51), usado quando as variáveis `ORIGEM_LEITURA_*` estão definidas e testado numa base temporária. Na instalação do grupo, a 15/12/2026, o papel ainda não tinha sido criado: o ETL liga-se com o utilizador que criou a base, e a proteção é a transação só de leitura.

A arquitetura usa o mínimo de tecnologias que resolve o problema com o volume do projeto (ADR-0018). Um orquestrador (Airflow, Prefect) e o Spark foram rejeitados por serem desproporcionados para cerca de 3 milhões de linhas e pesados numa máquina de 8 GB. Só o ETL das reviews corre em blocos (de 13 semanas), o que baixou o pico de memória do processo de 2,7 GB para 0,6 GB. O dos factos internos passa a janela inteira pela memória: é o primeiro limite de uma carga inicial com mais volume (#ref(<tab-1-4>)).

=== Etapas e ordem de execução
O ETL é invocado por etapa, sempre com uma data de referência:

#[
// Letra mais pequena só neste bloco: cada comando cabe numa linha, sem partir «--data-referencia».
#show raw.where(block: true): set text(size: 6.5pt)
```
python -m src.main_etl --etapa dimensoes        --data-referencia AAAA-MM-DD
python -m src.main_etl --etapa factos_internos  --modo inicial|incremental --data-referencia AAAA-MM-DD
python -m src.main_etl --etapa google_trends    --modo inicial|incremental --data-referencia AAAA-MM-DD
python -m src.main_etl --etapa reviews          --modo inicial|incremental --data-referencia AAAA-MM-DD
```
]

- #strong[`dimensoes`] carrega as cinco dimensões numa única transação.
- #strong[`factos_internos`] começa por uma verificação prévia do modo, só de leitura. Depois corre a etapa `dimensoes` à mesma data de referência, para que os produtos novos e as datas de lançamento conhecidas a essa data existam antes dos factos. Por fim carrega as três fontes internas por esta ordem, cada uma na sua transação: talões, reposições e relatório de vendas.
- #strong[`google_trends`] é independente das fontes internas e pode correr antes ou depois delas. Só exige que `dim_atributo` já tenha os termos de pesquisa.
- #strong[`reviews`] também é independente das fontes internas. Exige os termos de `dim_atributo` e uma carga do MongoDB feita a partir dos ficheiros do manifesto (#ref(<sec-6-reviews>)).

A etapa `dimensoes` não tem modo, mas não pode correr com qualquer data. As datas de lançamento de referência dependem da data de referência (#ref(<sec-5-6>)). Correr as dimensões com uma data anterior à dos factos poria a `NULL` a data de lançamento de produtos que já têm factos. Por isso, sozinha, a etapa só aceita a data de referência da última carga dos factos internos; dentro de `factos_internos`, que carrega os factos a seguir, aceita também uma posterior; sem factos carregados, aceita qualquer data. Uma data diferente é recusada sem escrita.

=== Percurso dos dados pelas camadas
Para cada fonte, os dados percorrem as camadas do DW descritas no #ref(<cap-5>) (#ref(<tab-5-3>)):

+ #strong[`raw`]: o incremento extraído, sem alterações, com o identificador da execução. Os dados mestre (produtos, lojas, marcos dos produtos, pares do relatório) só são gravados quando a chave é nova ou algum valor mudou desde a última versão (decisão I31). Nas reviews, `raw.reviews_amazon` guarda a projeção extraída em cada execução e `raw.produtos_amazon` os metadados dos produtos, uma linha por conteúdo.
+ #strong[`stg`]: o resultado da transformação, já no grão do facto. As tabelas são `UNLOGGED` e esvaziadas (`TRUNCATE`) no início de cada carga, porque são transitórias.
+ #strong[`dw`]: o facto, obtido por junção de `stg` com as dimensões (chaves substitutas). Os registos sem correspondência numa dimensão ficam de fora da junção e são enviados para a quarentena (Q08).
+ #strong[`ctl`]: em paralelo, a execução, o watermark, os erros e a quarentena.

#strong[Um registo de ponta a ponta.] A #ref(<tab-6-percurso>) segue dois talões reais desde o CSV até ao que o utilizador vê no Metabase. O primeiro é do produto 3929, o acerto do #ref(<cap-1>) (#ref(<tab-1-6>)). Foi escolhido por uma regra fixada antes de ver as linhas: o primeiro talão do 8.º dia desde o lançamento, que abre a 2.ª semana, aquela em que o produto acelerou. O segundo é o único duplicado exato da fonte (Q03, #ref(<tab-6-10>)). As consultas, só de leitura e sem `cliente_id`, estão em `docs/relatorio/figuras/cap6_percurso.sql`. A tabela ilustra o percurso, mas não o prova: a prova está nos totais da reconciliação (#ref(<sec-6-8>)).

#figure(kind: table, caption: [Percurso de dois talões, do CSV ao cartão do Metabase e à quarentena])[

#align(center)[#table(
    columns: (0.9fr, 1.8fr, 1.3fr),
    align: (left,left,left,),
    table.header([Passo], [Talão 1840939 (produto 3929)], [Talão 2502313 (duplicado exato)],),
    table.hline(),
    [CSV: \ `customer_data.csv`], [linha 1840940, porque a 1.ª é o cabeçalho: loja 3, produto 3929, 2019-03-04 10:24:18, 1 unidade], [linha 2502314: loja 8, produto 3848, 2019-07-19 19:15:45, 1 unidade; igual em todas as colunas, cliente incluído, à linha 1910912],
    [Origem: \ `origem.compra_cliente`], [`linha_id` 1840939 e os mesmos valores: a fonte não tem chave natural, e o identificador é o número da linha de dados], [`linha_id` 2502313: a origem replica o ficheiro, com a cópia],
    [`raw.compra_cliente`], [a mesma linha, com `execucao_id` 3 (carga inicial, referência 2020-02-24)], [também na execução 3: a `raw` guarda o extraído sem alterações],
    [`stg.compra_cliente`], [passa com `cliente_anomalo`, `cliente_desconhecido` e `fora_periodo` falsos. A tabela é esvaziada em cada carga: a passagem vê-se no registo da execução 3 (3~150~685 linhas lidas, 3~150~684 em `stg`)], [rejeitado pela Q03 na transformação, antes da `stg`: fica a 1.ª ocorrência, a 1910911],
    [`dw.fact_compra` ou \ `ctl.quarentena`], [facto: `data_key` 20190304, `produto_key` 3929, `loja_key` 4 (a loja 3), 1 unidade, `execucao_id` 3], [quarentena: regra Q03, chave 2502313, `duplicado_de` 1910911, registo original em JSON, por resolver. A linha 1910911 está no facto],
    [`ml.painel_par_semana`], [par 3929 × loja 3, semana de 2019-03-04 (2.ª semana ativa do par): 2 unidades], table.cell(rowspan: 4)[não chega ao facto, por isso não entra no painel, nas tendências, nas variáveis nem nas previsões],
    [`dw.fact_tendencia_atributo`], [semana de 2019-03-04; o talão soma 1 unidade a cada atributo do produto: #emph[printed shirt], 813 unidades em 746 pares ativos (intensidade 1,090); #emph[black], 6~321 em 12~633 (0,500); #emph[cotton], 1~081 em 1~950 (0,554)],
    [`ml.variaveis_produto_d14`], [lançamento a 2019-02-25 e origem a 2019-03-11: conta em `tal_d8_14` = 137 (2.ª semana de vida, de 2019-03-04 a 2019-03-10), e não no alvo, que começa na origem (1~966 unidades de D+14 a D+83)],
    [`dw.fact_previsao`], [M2 (`P_M2_TALOES`) na origem: 762,7 unidades, percentil 0,974 → `aceleracao_forte`\; `valor_real` = 1~966],
    [Cartão do Metabase], [dashboard 2, «Produtos em alerta»: 3929, previsto 763, percentil 97,4%, observado 1~966], [dashboard 6, «Quarentena por regra de qualidade»: Q03, 1 problema],
  )]

] <tab-6-percurso>
A tabela mostra o que os totais não mostram. O `linha_id` atravessa as camadas, da linha do CSV ao facto, e o `execucao_id` liga o facto à carga que o escreveu (linhagem). O mesmo talão entra nas variáveis do dia 14 e fica fora do alvo, como exige a regra anti-fuga C1 (#ref(<sec-7-4>)). E o registo rejeitado não desaparece: fica na `raw` e na quarentena, com o registo original, mas não chega a nenhum indicador.

== Carga incremental simulada
<sec-6-2>
=== Porque é simulada
As fontes do Visuelle 2.0 são ficheiros históricos fechados: não há um sistema em funcionamento a gerar novos registos. Para reproduzir o funcionamento periódico de um ETL (RO1), cada execução recebe uma #strong[data de referência], que simula o dia em que a carga corre. Só entra no DW o que já estaria disponível nesse dia (decisão D6; RC2). A data de referência de trabalho é #strong[2020-02-24], o fim do período de análise.

O ETL guarda, por fonte, um #strong[watermark] em `ctl.watermark`: a maior data de negócio já carregada e a data de referência da última carga. Cada carga extrai apenas a janela `]watermark, referência[` (#ref(<tab-6-2>)).

#figure(kind: table, caption: [Disponibilidade temporal e janela incremental])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Fonte], [Disponível na referência `ref` quando], [Janela incremental], [Watermark guardado],),
    table.hline(),
    [Talões (`compra_cliente`)], [`data_hora < ref`], [`data_hora > watermark`], [maior `data_hora` carregada],
    [Reposições (`reposicao`)], [`semana_inicio + 7 ≤ ref` (semana terminada)], [`semana_inicio > watermark`], [maior `semana_inicio`],
    [Relatório e descontos], [`semana_inicio + 7 ≤ ref`], [`semana_inicio > watermark`], [maior `semana_inicio`],
    [Google Trends], [`semana + 7 ≤ ref`], [`semana > watermark`], [maior semana],
    [Reviews (MongoDB)], [`semana + 7 ≤ ref`, com a semana na segunda-feira UTC do `timestamp`], [`semana > watermark`, extraída em blocos de 13 semanas], [última semana terminada processada],
  )]

] <tab-6-2>
As fontes semanais só ficam disponíveis quando a semana termina. Uma referência a meio da semana carrega os talões até à véspera, mas não a semana corrente das fontes semanais. Como a data de referência nunca pode recuar (é recusado), todas as linhas com data igual ou anterior ao watermark já estavam disponíveis na carga anterior. Nos testes de equivalência, a janela não perdeu nem repetiu linhas (#ref(<sec-6-8>)).

#strong[Âmbito da restrição temporal.] A regra de disponibilidade aplica-se aos #strong[factos] e ao seu registo em `raw` e no watermark: nenhuma linha de facto com data posterior à data de referência é carregada, e isto é verificado nos testes e na auditoria (#ref(<sec-6-8>)). Não se aplica da mesma forma a todo o DW:

- #strong[`dim_data`] é um calendário gerado de 2015 a 2022, que inclui datas posteriores à referência. Contém atributos conhecidos antecipadamente (dia da semana, semana ISO, feriados, saldos) e a marcação do confinamento de 2020, posterior ao período de análise. Nenhum destes atributos é usado como variável pelos modelos (`src/analise`).
- #strong[`dim_produto`, `dim_loja` e `dim_atributo`] têm todos os produtos, lojas e atributos da origem, porque o catálogo é estático. Um produto ainda não lançado à data de referência já existe na dimensão, mas sem factos associados.
- #strong[`data_lancamento_ref`] é a exceção dentro das dimensões: só usa a primeira reposição ou a primeira compra conhecida à data de referência, e fica a `NULL` se o primeiro evento ainda não aconteceu. Cada carga sobrescreve-a (SCD tipo 1), e as versões ficam em `raw.produto_marco` (#ref(<tab-5-scd>)).

Que os modelos não usam informação futura não decorre apenas da carga. Decorre da regra anti-fuga C1: em cada origem de previsão, as variáveis e os modelos só usam informação disponível nessa data. Essa regra é descrita e verificada no #ref(<cap-7>).

=== Modos de carga
O modo é indicado explicitamente e validado antes de qualquer escrita (#ref(<tab-6-3>)).

#figure(kind: table, caption: [Modos de carga])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Modo], [Aceite quando], [Recusado quando],),
    table.hline(),
    [`inicial`], [nenhuma fonte da etapa tem watermark e os factos estão vazios], [já existe uma carga («use `--modo incremental`»)],
    [`incremental`], [todas as fontes da etapa têm watermark e a referência é igual ou posterior à última], [não existe carga inicial, ou a referência recua],
    [`inicial`, como retoma], [uma carga inicial anterior foi interrompida: as fontes concluídas têm watermark à #strong[mesma] data de referência e as restantes estão vazias e sem watermark], [as três fontes já estão concluídas; uma fonte tem dados sem watermark; uma fonte foi carregada com outra data de referência],
  )]

] <tab-6-3>
A retoma da carga inicial (decisão I75) é descrita na #ref(<sec-6-7>).

Uma carga recusada não escreve nada, nem sequer em `ctl.execucao`, e o processo termina com o código 2. Isto distingue uma recusa (proteção, sem efeitos) de uma falha (erro durante a carga, registado; #ref(<sec-6-7>)). A exceção é o ficheiro do Google Trends diferente do manifesto: a execução fica registada como falha (`ctl.execucao` e `ctl.erro`), mas o processo também termina com o código 2 (#ref(<tab-6-14>)).

=== Diferença em relação a um CDC real
A carga incremental implementada #strong[não é captura de alterações (CDC)]. Um CDC deteta inserções, atualizações e eliminações no sistema de origem. Aqui, as fontes são históricas e só crescem: não há alterações nem eliminações para capturar. A #ref(<tab-6-4>) compara as duas abordagens.

#figure(kind: table, caption: [Carga incremental simulada vs CDC])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Aspeto], [Implementado (carga por data de negócio)], [CDC (alternativa de produção, PL04)],),
    table.hline(),
    [O que deteta], [linhas novas, pela data de negócio], [inserções, atualizações e eliminações],
    [Mecanismo], [consulta por janela `]watermark, ref[`], [#emph[trigger] de auditoria numa tabela de alterações, ou leitura do registo de transações (#emph[logical decoding])],
    [Alterações na origem], [não tratadas: as fontes não as têm], [propagadas ao DW],
    [Registos atrasados], [não tratados: uma linha com data ≤ watermark inserida mais tarde não seria lida], [capturados pela ordem de #emph[commit]],
    [Impacto na origem], [só leitura], [exige #emph[triggers] ou configuração do servidor de origem],
    [Adequação a este projeto], [adequada a fontes históricas e reprodutível em qualquer data], [sem alterações para capturar; obrigaria a alterar `visuelle_origem`],
  )]

] <tab-6-4>
As alternativas registadas no ADR-0005 eram três:

- reinserir os talões na origem ao longo do tempo (#emph[replay]) e correr o ETL a cada N segundos: o resultado dependeria do relógio e os testes seriam mais difíceis;
- Kafka ou Redpanda com Debezium: velocidade real, mas dois a três serviços novos e mais memória;
- CDC por #emph[trigger] de auditoria na origem (PL04): mais simples, mas continua sem fluxo contínuo; a origem, importada de ficheiros históricos, não tem alterações para capturar, e o #emph[trigger] muda o esquema do sistema de origem.

A carga por data de referência foi escolhida por ser determinística, testável e idempotente.

Num sistema em produção, seria de esperar que existissem registos corrigidos ou anulados. Nesse cenário, a solução indicada seria um CDC baseado no registo de transações, mantendo a mesma lógica de carga idempotente e de watermark no destino. Esta limitação é retomada na análise crítica (#ref(<cap-9>)).

A carga incremental foi exercitada semana a semana nos micro-lotes (#ref(<sec-7-microlotes>)): numa semana de negócio, o ETL lê 62 a 67 mil linhas nas fontes de factos e demora 13 a 14 s, uma latência que chega à decisão semanal sem CDC.

== Mapeamentos fonte-destino
<sec-6-3>
As tabelas seguintes descrevem, para cada fonte, a correspondência entre os campos de origem e os campos do DW, com a transformação aplicada. As chaves substitutas (`*_key`) são sempre obtidas por junção com a dimensão através da chave natural. A coluna `execucao_id`, presente em todos os factos, liga cada linha à execução que a carregou (linhagem) e não é repetida nas tabelas. O mapeamento das reviews está na #ref(<sec-6-reviews>). O #ref(<anexo-b>) resume o percurso de cada fonte pelas camadas, com as contagens à data de referência. As tabelas citam a regra de qualidade aplicada a cada campo. O que se valida antes da transformação, e o que acontece a um dado inválido em cada nível, está na #ref(<tab-6-validacoes>).

#figure(kind: table, caption: legenda[Talões: `origem.compra_cliente` → `dw.fact_compra`][\(grão: linha de talão)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Origem], [Destino], [Transformação],),
    table.hline(),
    [`linha_id`], [`linha_id` (PK, dimensão degenerada)], [sem alteração; os duplicados exatos são rejeitados (Q03)],
    [`cliente_id`], [`cliente_id` (dimensão degenerada)], [sem alteração; é um identificador pseudonimizado (#ref(<cap-5>)) e não é enriquecido com dados pessoais],
    [`cliente_id`], [`cliente_anomalo`], [verdadeiro para os três clientes com volume anómalo, identificados por uma lista fechada no código (I37; Q05)],
    [`cliente_id`], [`cliente_desconhecido`], [verdadeiro para o cliente 0],
    [`produto_id`], [`produto_key`], [junção com `dim_produto`],
    [`loja_id`], [`loja_key`], [junção com `dim_loja`],
    [`data_hora`], [`data_hora`, `data_key`], [`data_key` = data do talão no formato AAAAMMDD],
    [`data_hora`], [`fora_periodo`], [verdadeiro se a data for igual ou posterior a 2020-02-24 (Q06)],
    [`quantidade`], [`unidades_fidelizadas`], [sem alteração],
  )]

] <tab-6-5>
#figure(kind: table, caption: legenda[Relatório de vendas: `origem.venda_semanal_relatorio` + `desconto_semanal` + `lancamento_produto_loja` → `dw.fact_relatorio_vendas`][\(grão: produto × loja × semana do ciclo)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Origem], [Destino], [Transformação],),
    table.hline(),
    [`produto_id`, `loja_id`], [`produto_key`, `loja_key`], [junção com as dimensões],
    [`semana_ciclo`], [`semana_ciclo` (PK)], [sem alteração (0 a 11)],
    [`semana_inicio`], [`data_key`], [início da semana, no formato AAAAMMDD],
    [`unidades`], [`unidades_reportadas`], [sem alteração: valor líquido, pode ser negativo],
    [`unidades`], [`unidades_reportadas_validas`], [`max(0, unidades)` (Q01)],
    [`unidades`], [`unidades_negativas`], [verdadeiro se `unidades < 0` (Q01)],
    [`desconto_semanal.desconto`], [`desconto`], [junção pela mesma chave; `NULL` se em falta ou fora de \[0, 1) (Q02)],
    [`desconto_semanal.desconto`], [`desconto_em_falta`], [indicador de Q02],
    [`lancamento_produto_loja.preco_normalizado`], [`preco_normalizado`], [sem alteração; #strong[só descritivo] (C1)],
    [`lancamento_produto_loja.data_lancamento`, `total_reposto_reportado`], [---], [#strong[não extraídos] (regra anti-fuga C1)],
  )]

] <tab-6-6>
A junção entre vendas e descontos é completa (#emph[outer join]). Se uma semana existir numa tabela e não na outra, a transformação falha em vez de produzir uma linha incompleta, porque as duas tabelas vêm do mesmo subconjunto de pares e têm de coincidir.

#figure(kind: table, caption: legenda[Reposições: `origem.reposicao` → `dw.fact_reposicao`][\(grão: produto × loja × semana ISO)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Origem], [Destino], [Transformação],),
    table.hline(),
    [`produto_id`, `loja_id`], [`produto_key`, `loja_key`], [junção com as dimensões],
    [`ano_iso`, `semana_iso`, `semana_inicio`], [`data_key`], [segunda-feira da semana ISO; a transformação verifica que `semana_inicio` coincide com (`ano_iso`, `semana_iso`) e falha se não coincidir],
    [`quantidade`], [`unidades_repostas`], [soma no grão (Q04)],
    [`reposicao_id`], [`n_linhas_origem`], [número de linhas de origem agregadas],
    [---], [`chave_duplicada`], [verdadeiro se `n_linhas_origem > 1` (Q04)],
    [`semana_inicio`], [`fora_periodo`], [verdadeiro se a semana começar em 2020-02-24 ou depois (Q06)],
  )]

] <tab-6-7>
#figure(kind: table, caption: [Dimensões: `origem.produto`, `origem.loja` e marcos dos produtos → `dw.dim_*`])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Origem], [Destino], [Transformação],),
    table.hline(),
    [`produto.produto_id`], [`dim_produto.produto_id` (chave natural)], [chave substituta `produto_key` gerada uma vez e mantida (SCD tipo 1)],
    [`produto.estacao`], [`estacao`, `tipo_estacao`, `ano_estacao`], [decomposição do código (por exemplo, SS19 → SS, 2019)],
    [`produto.categoria`, `cor`, `tecido`], [`categoria_key`, `cor_key`, `tecido_key`], [junção com `dim_atributo`\; produtos sem atributos → membros especiais −1 (Q07)],
    [`produto.atributos_conhecidos`], [`atributos_conhecidos`], [sem alteração],
    [1.ª reposição e 1.ª compra conhecidas à data], [`data_lancamento_ref`, `origem_data_lancamento`], [1.ª reposição + 7 dias; se não houver reposição, data da 1.ª compra (C2)],
    [`produto.caminho_imagem`], [---], [não carregado (D9)],
    [valores distintos de categoria, cor e tecido], [`dim_atributo` (`tipo`, `valor`, `termo_pesquisa`, `termo_ambiguo`)], [um membro por valor; termo de pesquisa correspondente; 8 termos ambíguos sinalizados],
    [`loja.loja_id`], [`dim_loja.loja_id`], [chave substituta gerada e mantida],
    [--- (calendário gerado)], [`dim_data`], [2015-01-01 a 2022-12-31: dia, semana ISO, mês, feriados italianos, saldos, período COVID-19],
    [--- (catálogo do projeto)], [`dim_modelo`], [catálogo dos modelos de previsão (#ref(<cap-7>))],
  )]

] <tab-6-8>
À data de referência, 5~346 produtos têm a data de lançamento definida pela primeira reposição e 231 pela primeira compra.

#figure(kind: table, caption: legenda[Google Trends: `vis2_gtrends_data.csv` → `dw.fact_interesse_pesquisa`][\(grão: atributo × semana)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Origem], [Destino], [Transformação],),
    table.hline(),
    [coluna `date`], [`data_key`], [segunda-feira de início da semana; a extração recusa datas que não sejam segundas-feiras e semanas repetidas],
    [nome de cada uma das 96 colunas de termos], [`atributo_key`], [conversão de largo para longo; junção com `dim_atributo.termo_pesquisa`],
    [valor da célula], [`indice_interesse`], [sem alteração se estiver em \[0, 100\]; −1, vazio ou fora do intervalo → `NULL` (Q09); #strong[0 mantém-se]],
    [valor da célula], [`valor_em_falta`], [indicador de Q09],
    [série completa já carregada], [`dim_atributo.tem_serie_gt`, `qualidade_gt`], [`em_falta` / `esparsa` (\> 50% de zeros, Q10) / `valida`],
  )]

] <tab-6-9>
== Qualidade de dados e quarentena
<sec-6-4>
=== Níveis de validação
Um dado inválido pode ser apanhado em quatro níveis, cada um com a sua ação (#ref(<tab-6-validacoes>)). Só o último usa a quarentena: é o das regras Q01 a Q13, descritas a seguir.

#figure(kind: table, caption: [Validações por nível e ação perante dados inválidos])[

#align(center)[#table(
    columns: (0.9fr, 1.6fr, 1.1fr, 0.8fr, 1.5fr),
    align: (left,left,left,left,left,),
    table.header([Nível], [O que se verifica], [Onde], [Ação], [O que fica escrito],),
    table.hline(),
    [(i) Pressupostos estruturais], [CSV internos: colunas, chaves, atributos, semanas e datas (#ref(<sec-5-2>)). Reviews: JSON válido, campos obrigatórios com o tipo esperado, a mesma chave nunca com conteúdo diferente, um registo por produto. Google Trends: coluna `date`, termos sem repetição, semanas únicas às segundas-feiras, valores numéricos], [importação da origem (`validar_pressupostos`); carga no MongoDB; extração do Google Trends], [aborta o lote], [origem: nada, porque as verificações correm antes da transação única. MongoDB: os documentos já escritos ficam, e só uma carga completa fica registada em `cargas`. Google Trends: nada carregado; execução marcada `falha` em `ctl.execucao`, com o erro em `ctl.erro`],
    [(ii) Integridade do ficheiro], [SHA-256 e tamanho iguais aos do manifesto], [CSV internos, antes da importação; ficheiros das reviews, antes da carga no MongoDB; CSV do Google Trends, em cada carga do ETL], [aborta antes de ler os dados], [importações: nada. Google Trends: nada carregado nem copiado, mas a falha fica registada em `ctl.execucao` e `ctl.erro` (código 2)],
    [(iii) Verificações prévias do ETL], [modo coerente com o watermark e data de referência que não recua (#ref(<tab-6-3>)); etapa `dimensoes` com a data dos factos; `dim_atributo` com termos; carga do MongoDB vinda dos ficheiros do manifesto e MongoDB acessível], [início de cada etapa, só com leituras], [recusa a carga], [nada, nem em `ctl.execucao`\; código 2 (#ref(<tab-6-13>))],
    [(iv) Regras por registo (Q01--Q13)], [problemas conhecidos das fontes, cada um com um código no catálogo (#ref(<tab-6-10>))], [transformações e junção com as dimensões, dentro da transação da fonte], [sinaliza, corrige ou rejeita o registo; o resto do lote segue], [o problema em `ctl.quarentena`, na mesma transação do facto],
  )]

] <tab-6-validacoes>
A regra que separa os níveis cabe numa frase: #strong[aborta-se quando o lote deixa de ser de confiança; usa-se a quarentena quando o problema é local e conhecido.] Um ficheiro com outra estrutura ou outro #emph[hash], ou um pedido incoerente com o estado do DW, põe em causa todas as linhas, e carregar só uma parte delas deixaria o DW num estado que não corresponde a nenhum estado da fonte. Uma unidade negativa ou um desconto em falta só afeta o seu registo, tem uma regra no catálogo e não torna suspeito o resto do lote. Os dados reais têm 14~631 destes problemas (#ref(<tab-6-10>)): abortar por eles impediria todas as cargas. A alternativa de pôr também em quarentena as linhas com um tipo inválido não foi seguida. Num ficheiro estático, que cumpre os pressupostos por inteiro, um tipo inválido indicaria que o formato mudou, e a quarentena esconderia essa mudança atrás de linhas soltas. Esta justificação foi reconstruída na revisão de 12/2026; o comportamento descrito é o que o código já tinha.

Fora dos quatro níveis ficam as incoerências detetadas durante uma transformação, por exemplo uma semana de vendas sem a semana de desconto correspondente (#ref(<tab-6-6>)). Seguem o caminho das falhas: #emph[rollback] da fonte e erro em `ctl.erro` (#ref(<tab-6-13>)).

=== Regras
As regras de qualidade foram definidas a partir da análise exploratória e estão registadas num catálogo no DW (`ctl.regra_qualidade`). Respondem ao RC1: cada problema é tratado por uma regra conhecida e fica registado. Cada regra tem uma de três ações:

- #strong[sinalizar]: a linha entra no facto com um indicador;
- #strong[corrigir]: a linha entra corrigida de forma determinística;
- #strong[rejeitar]: a linha não entra no facto.

Em todos os casos, o problema fica registado na quarentena. Nenhum dado é apagado nem alterado na origem.

As alternativas do ADR-0013 eram uma biblioteca de contratos declarativos (Great Expectations, pandera), que traria uma dependência nova e uma curva de aprendizagem, e limpar os dados em silêncio, que perderia a evidência e a explicação de cada correção.

O #ref(<anexo-c>) reproduz o texto exato do catálogo `ctl.regra_qualidade` e as contagens por regra.

#figure(kind: table, caption: [Regras de qualidade e resultados à data de referência 2020-02-24])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Regra], [Fonte], [Problema], [Ação], [Tratamento], [Problemas na quarentena],),
    table.hline(),
    [Q01], [relatório], [unidades semanais negativas (origem não confirmável; possivelmente devoluções ou acertos)], [sinalizar], [mantém o valor líquido; `unidades_reportadas_validas` = 0], [3~381 semanas],
    [Q02], [descontos], [desconto em falta ou fora de \[0, 1)], [sinalizar], [`NULL` + indicador], [1],
    [Q03], [talões], [linha duplicada exata], [rejeitar], [fica a primeira ocorrência], [1 (`linha_id` 2502313)],
    [Q04], [reposições], [chave produto × loja × semana repetida], [corrigir], [soma das quantidades (1 + 8 = 9)], [1],
    [Q05], [talões], [clientes com volume anómalo], [sinalizar], [indicador `cliente_anomalo` (55~909 linhas)], [3 clientes],
    [Q06], [talões, reposições], [data posterior ao período de análise], [sinalizar], [indicador `fora_periodo`], [0 (ainda não disponíveis à data)],
    [Q07], [produtos], [produto sem atributos], [sinalizar], [membros especiais −1 em `dim_atributo`], [222 produtos],
    [Q08], [todas], [chave sem correspondência nas dimensões], [rejeitar], [fica fora do facto (junção)], [0],
    [Q09], [Google Trends], [série indisponível (−1)], [sinalizar], [`NULL` + `valor_em_falta`], [3 termos (660 semanas)],
    [Q10], [Google Trends], [série esparsa (\> 50% de zeros)], [sinalizar], [`qualidade_gt = esparsa`], [6 termos],
    [Q11], [reviews], [review repetida no ficheiro (linha idêntica)], [sinalizar], [contada uma vez; o MongoDB guarda o número de cópias (`_ocorrencias`)], [11~013 reviews],
    [Q12], [reviews], [review sem metadados do produto], [rejeitar], [fica fora do facto], [0],
    [Q13], [reviews], [nota fora de 1 a 5], [rejeitar], [fica fora do facto], [0],
  )]

] <tab-6-10>
No total, a quarentena tem 14~631 problemas à data de referência, 11~013 dos quais da Q11.

Algumas notas sobre as regras:

- #strong[Q01:] com a série completa (até 2022-03-07) são 3~386 semanas. As 5 restantes pertencem a semanas que ainda não tinham terminado em 2020-02-24.
- #strong[Q06:] com a carga completa, abrange 33~477 linhas de talão e 10~087 linhas de reposição. Estas linhas ficam no DW, sinalizadas, e são excluídas dos modelos.
- #strong[Q03:] o duplicado é detetado dentro da janela extraída. Duas linhas exatamente iguais têm a mesma `data_hora` e, por isso, caem na mesma janela.
- #strong[Q05:] a lista de três clientes é fixa e testável: os testes confirmam que o indicador e a quarentena coincidem com ela. Foi obtida na análise exploratória sobre todo o período e aplica-se da mesma forma ao treino e ao teste. Um limiar de volume calculado nos dados também dependeria de dados futuros, e a lista tem a vantagem de ser explícita e testada (I37). Em troca, um cliente anómalo novo não seria detetado.
- #strong[Q10:] o limiar de 50% de zeros é uma convenção descritiva, não um limiar estimado nem testado. `qualidade_gt` é calculada com todas as semanas já carregadas e, por isso, é uma variável proibida nos modelos (I23; #ref(<tab-7-11>)).
- #strong[Q11:] as 11~013 reviews correspondem a 12~825 linhas repetidas nos ficheiros. Contar cada review uma vez evita inflacionar a opinião de um atributo por uma repetição técnica.
- #strong[Q12 e Q13] têm 0 casos nos dados reais. Existem para que a carga não dependa dessa sorte.

=== Dimensões de qualidade
Batini et al. (2009) mostram que não há acordo sobre o conjunto de dimensões de qualidade nem sobre o significado exato de cada uma, mas que a exatidão, a completude, a consistência e a atualidade (#emph[timeliness]) são o núcleo comum à maioria dos autores. A sua tabela de métricas acrescenta, entre outras, a unicidade (número de duplicados) e a quantidade apropriada de dados. A #ref(<tab-6-dimensoes>) liga cada regra a uma só dimensão, para mostrar o que as regras cobrem e o que fica de fora. A classificação foi feita na revisão de 12/2026 e fica só no relatório: o catálogo na base não muda (ETL-09).

#figure(kind: table, caption: [Dimensão de qualidade de cada regra])[

#align(center)[#table(
    columns: (1fr, 1.3fr, 0.7fr, 2fr),
    align: (left,left,left,left,),
    table.header([Dimensão], [Em Batini et al. (2009)], [Regras], [Como se aplica aqui],),
    table.hline(),
    [Validade de domínio], [exatidão sintática], [Q01, Q13], [o valor está fora do conjunto admissível: unidades semanais negativas; nota fora de 1 a 5],
    [Validade temporal], [exatidão sintática, com o período de análise como domínio das datas], [Q06], [a data é posterior ao período de análise],
    [Plausibilidade], [consistência: regra semântica sobre o mundo real], [Q05], [cada linha é válida, mas o volume do cliente é incompatível com uma pessoa],
    [Completude], [completude], [Q02, Q07, Q09], [falta um valor ou uma descrição: o desconto (um valor fora de \[0, 1) é tratado como em falta), os atributos do produto, a série do termo (−1)],
    [Unicidade], [unicidade], [Q03, Q04, Q11], [o mesmo registo, ou a mesma chave, aparece mais de uma vez],
    [Integridade referencial], [consistência: restrição entre relações], [Q08, Q12], [uma referência sem correspondência: chave sem membro na dimensão; review sem documento em `produtos`],
    [Quantidade apropriada], [quantidade apropriada de dados], [Q10], [a série existe, mas mais de metade das semanas vale 0, o que deixa pouco sinal para o uso],
  )]

] <tab-6-dimensoes>
Quatro classificações pedem uma justificação:

- #strong[Q12] podia contar como completude, porque falta a descrição do produto. Fica na integridade referencial porque se deteta como a Q08, por uma junção sem correspondência (o `$lookup` da review à coleção `produtos`), e porque a completude da própria review já é verificada na importação (campos obrigatórios com o tipo esperado).
- #strong[Q06] não é uma regra de atualidade: não diz se os dados estão atrasados, diz que uma data está fora do período que a análise usa. A atualidade (#emph[currency] e #emph[timeliness], em Batini et al., 2009) lê-se nos watermarks, que dão, por fonte, a última data de negócio carregada e a data de referência da carga (`ctl.watermark`, no dashboard 6: #ref(<fig-7-8>)).
- #strong[Q05] é plausibilidade, e não exatidão semântica: esta compararia cada valor com o valor real, e não há valor real com que comparar.
- #strong[Q10] não é completude: os zeros são valores, e a ausência de valor é a Q09 (#ref(<tab-6-11>)).

#strong[O que não se mede.] A exatidão semântica não se mede em nenhuma fonte: saber se um valor coincide com o que se passou nas lojas pediria uma fonte de referência independente. A comparação entre talões e relatório (#ref(<sec-5-1>)) mede a coerência entre duas fontes, não a exatidão de nenhuma delas. Também não se procuram duplicados aproximados: Q03 e Q11 só apanham linhas exatamente iguais, e duas linhas que descrevam a mesma compra com valores diferentes passariam (encontrá-las seria #emph[record linkage]). Por fim, não se mede a completude face ao mundo real: não se sabe que vendas, reposições ou reviews ficaram fora dos ficheiros.

=== Quarentena com identidade estável
Na Fase 2, a quarentena guardava um registo por problema e por execução. Os 222 produtos sem atributos repetiam-se em cada carga. Na Fase 3 a estrutura foi revista (decisão I29) e passou a ter duas tabelas:

- #strong[`ctl.quarentena`]: um registo por #strong[\(regra, fonte, chave)], imposto por um índice único. Guarda o registo original da primeira deteção, a execução que o detetou primeiro e a última execução que o voltou a ver. Guarda também o estado de resolução.
- #strong[`ctl.quarentena_detecao`]: uma linha por problema e por execução que o detetou, com o detalhe dessa deteção.

Quando uma regra afeta muitas linhas (Q05, Q06), o indicador fica em cada linha do facto e a quarentena guarda um registo agregado, por cliente ou por semana. Assim, a quarentena fica legível, e cada problema pode ser acompanhado ao longo das cargas sem duplicações.

A Q07 é reavaliada em cada carga das dimensões, e a etapa `factos_internos` corre sempre as dimensões. Por isso, cada execução acrescenta 222 deteções ao histórico, uma por produto sem atributos, mesmo sem dados novos. Os problemas em `ctl.quarentena` continuam a ser 222. A 2026-12-11, o histórico tinha 7~548 deteções da Q07, em 34 execuções.

== Integração da fonte externa: Google Trends
<sec-6-5>
O ficheiro `vis2_gtrends_data.csv` é uma das duas fontes externas. Distingue-se das fontes internas pela origem (fornecedor externo), pelo canal (ficheiro e não base de dados), pelo grão (termo × semana) e pela semântica (índice relativo de 0 a 100, normalizado por série). Não se distingue pela estrutura: também é estruturado. A fonte semiestruturada são as reviews (#ref(<sec-6-reviews>)).

As alternativas do ADR-0004 eram recolher séries novas e usar a Wikipedia Pageviews. A recolha com o pytrends dependia de uma biblioteca arquivada e instável, e a exportação manual não é reprodutível. A Wikipedia seria outra fonte a integrar, sem ligação aos termos já preparados. O ficheiro do dataset é reprodutível e já está ligado aos atributos.

O ficheiro é lido diretamente pelo ETL e não passa por `visuelle_origem`. Por isso, a integração tem controlos próprios, que nas fontes internas a base de origem já oferece (#ref(<tab-6-11>)).

#figure(kind: table, caption: [Controlos da integração do Google Trends])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Controlo], [Implementação], [Objetivo],),
    table.hline(),
    [Integridade], [SHA-256 dos bytes lidos comparado com o manifesto do projeto; se for diferente, a carga falha e nada é carregado nem copiado], [confirmar que o ficheiro é o esperado (RC3)],
    [Leitura única], [o ficheiro é lido uma vez para memória; o #emph[hash] e a conversão usam os mesmos bytes], [evitar que o ficheiro mude entre a verificação e a leitura],
    [Aterragem datada], [cópia `data/landing/gtrends/vis2_gtrends_data_<AAAAMMDD>_<sha16>.csv`, criada só se esse conteúdo ainda não tiver cópia], [guardar o conteúdo recebido; o original nunca é alterado (I41)],
    [Registo do ficheiro], [`ctl.ficheiro_externo`: uma linha por conteúdo (SHA-256, tamanho, semanas, termos, datas, caminho da cópia, execução)], [rastreabilidade (RC5)],
    [Valor original preservado], [`raw.gtrends_interesse` guarda o valor como no CSV, incluindo −1], [linhagem (RC4); permite reprocessar sem a origem (E50)],
    [Ausência ≠ zero], [−1 → `NULL` (Q09); 0 mantém-se como interesse residual], [não confundir falta de dado com interesse nulo],
    [Qualidade das séries], [`qualidade_gt` e Q10 recalculados só quando chegam semanas novas], [descrever as séries com a informação disponível à data],
  )]

] <tab-6-11>
A cópia de aterragem é feita #strong[antes] da transação do DW. Se a carga falhar depois disso, a cópia fica no disco sem registo em `ctl.ficheiro_externo`. Isto não tem efeitos práticos: a cópia é idêntica ao conteúdo verificado e só existe uma por conteúdo. Na repetição da carga, a cópia é reutilizada e registada.

À data de referência, o facto tem 21~120 linhas (220 semanas × 96 termos): 660 valores em falta, que correspondem a 3 termos sem série, e 1~243 zeros. Todos os valores coincidem com o CSV, linha a linha (#ref(<sec-6-8>)). O ficheiro termina em 2019-12-16. Depois dessa data, o índice está indisponível.

#strong[Escala do índice (ADR-0021).] Cada termo vem normalizado ao máximo da janela descarregada, de 2015 a 2019. Para uma origem de previsão em 2017, esse máximo pode estar no futuro. O facto guarda o índice tal como veio, porque assim reconcilia valor a valor com a fonte. A reescala ao máximo das semanas já terminadas faz-se só nas variáveis dos modelos do produto, em cada origem (#ref(<cap-7>)).

A integração #strong[não afirma que o índice antecipa a procura]. O índice é relativo a cada série: não é comparável entre termos nem é uma medida de vendas. A sua utilidade foi avaliada na #ref(<sec-7-6>), e o resultado é discutido na #ref(<sec-9-2>): o ganho preditivo não foi demonstrado.

== Integração das reviews: do MongoDB para o DW
<sec-6-reviews>
As reviews da Amazon são a fonte semiestruturada do projeto (#ref(<sec-5-1>)). A integração tem dois passos separados, com responsabilidades diferentes (#ref(<fig-6-5>)):

+ #strong[Carga no MongoDB] (`src/bootstrap/importar_reviews.py`). É um processo de arranque, como a importação da origem relacional, e não faz parte do ETL. Verifica os ficheiros contra o manifesto, filtra a janela de 31/10/2016 a 23/02/2020 e guarda os documentos tal como chegam (#ref(<sec-5-mongodb>)).
+ #strong[Etapa `reviews` do ETL.] Extrai do MongoDB só os campos de que precisa, aplica as regras de qualidade, procura os termos dos atributos no texto dos produtos e carrega o facto `dw.fact_opiniao_atributo`.

Separar os dois passos permite repetir o ETL sem reler os cerca de 517 MB de ficheiros comprimidos (292 MB de reviews e 224 MB de metadados dos produtos). O MongoDB guarda os documentos completos, e o DW só guarda o que a análise usa.

=== Passos da etapa
+ #strong[Verificações prévias, só de leitura.] O modo pedido tem de ser coerente com o watermark, `dim_atributo` tem de ter termos e a última carga do MongoDB tem de ter vindo dos ficheiros do manifesto (RC3). Se alguma falhar, ou se o MongoDB estiver inacessível, a carga é recusada sem escrita, nem em `ctl.execucao`, com o código 2.
+ #strong[Janela.] Só entram as semanas terminadas na data de referência e posteriores ao watermark, a mesma regra das outras fontes semanais (RO1, RC2). A semana é a segunda-feira da semana UTC do `timestamp` da review.
+ #strong[Blocos de 13 semanas.] A janela é extraída por blocos alinhados às segundas-feiras, para limitar a memória. Nenhuma semana fica repartida entre blocos, por isso o grão não muda. Os blocos baixaram o pico de memória do processo de 2,7 GB para 0,6 GB, uma diferença importante em máquinas de 8 GB (RO6).
+ #strong[Extração.] Em cada bloco, um #emph[pipeline] de agregação filtra as reviews das semanas, junta-lhes os produtos (`$lookup` na coleção `produtos`) e projeta só os campos usados. Essa projeção é o contrato entre o MongoDB e o DW.
+ #strong[Filtro de vestuário,] pelo título do produto. Uma lista de peças (#emph[dress], #emph[blouse], #emph[jeans]…) inclui o produto, e uma lista de exclusões (calçado, joalharia, malas, roupa interior, fatos de banho…) retira-o. A categoria Amazon_Fashion mistura vestuário com acessórios, e só o vestuário é comparável com o catálogo da ZAZA.
+ #strong[Correspondência de termos.] Os 88 termos não ambíguos de `dim_atributo` são procurados no título, nas características e nos detalhes do produto (as categorias também são lidas, mas vêm sempre vazias: #ref(<sec-5-mongodb>)), com limites de palavra (#emph[lace] não apanha #emph[necklace]). Os termos mais longos são procurados primeiro, para que #emph[long sleeve] não conte também como #emph[long]. Os 8 termos ambíguos ficam de fora. No Google Trends não são excluídos: ficam só sinalizados em `dim_atributo.termo_ambiguo`, carregados no facto e usados nos modelos.
+ #strong[Uma só transação no DW.] Um bloqueio consultivo da fonte, `raw`, `stg`, quarentena (Q11--Q13 e Q08), facto e watermark são escritos na mesma transação, como nas outras fontes. Como o MongoDB e o PostgreSQL não partilham transações, a extração é só de leitura e a consistência entre os dois apoia-se na idempotência das duas cargas.

#figure(kind: table, caption: legenda[Reviews: MongoDB `reviews_amazon` → `dw.fact_opiniao_atributo`][\(grão: atributo × semana, só as combinações com reviews)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Origem (MongoDB)], [Destino], [Transformação],),
    table.hline(),
    [`reviews.timestamp` (milissegundos, UTC)], [`data_key`], [segunda-feira da semana UTC, no formato AAAAMMDD],
    [`produtos.title`, `features`, `details` (e `categories`, sempre vazia)], [`atributo_key`], [filtro de vestuário pelo título; pesquisa dos termos não ambíguos com limites de palavra; junção com `dim_atributo.termo_pesquisa`],
    [`reviews._id` (`user_id|parent_asin|timestamp`)], [`n_reviews`], [contagem por atributo e semana; uma review repetida conta uma vez (Q11). A chave, com o `user_id`, fica na `raw` e não chega ao facto (RC8)],
    [`reviews.parent_asin`], [`n_produtos`], [produtos distintos com reviews nessa semana],
    [`reviews.rating`], [`soma_notas`, `n_positivas`], [soma das notas; contagem das notas 4 e 5; nota fora de 1 a 5 → rejeitada (Q13)],
    [`reviews.verified_purchase`], [`n_verificadas`], [contagem das compras verificadas],
    [reviews de vestuário da semana], [`n_reviews_vestuario_semana`], [denominador da quota, calculada na vista `vw_opiniao_atributo`],
    [review sem documento em `produtos`], [---], [rejeitada (Q12)],
    [`reviews.text`, `title`, `images`], [---], [#strong[não extraídos]: o texto da review não é analisado],
  )]

] <tab-6-reviews>
=== Recarga de 2026-12-10
A auditoria final encontrou falsos negativos no filtro e na correspondência. Títulos como «Dress with Belt» ou «Boot Cut Jeans» eram excluídos por uma palavra de acessório, e «long-sleeve», com hífen, não correspondia ao termo #emph[long sleeve]. A correção acrescentou exceções às exclusões e tratou o hífen entre letras como um espaço, sem partir #emph[t-shirt], com testes unitários para esses títulos.

O facto e o watermark das reviews foram limpos, e a carga inicial correu de novo (317 s). O resultado:

- reviews de vestuário nas 173 semanas: 460~218 → 465~957;
- correspondências review × termo: 596~458 → 605~837 (+9~379, +1,6%);
- linhas do facto: 6~402 → 6~433, com os mesmos 67 termos e as mesmas 173 semanas;
- maiores ganhos: #emph[long sleeve] (+1~397), #emph[maxi] (+1~367) e #emph[black] (+1~130); só o #emph[nylon] perde (−28);
- a Q11 não muda (11~013).

A regra de leitura foi registada antes da recarga (proposta P-07): as reviews passariam a melhorar a previsão se, juntas ao #emph[momentum], melhorassem o erro em pelo menos 5 das 9 combinações tipo de atributo × horizonte. Melhoraram em 0 das 9. A conclusão negativa mantém-se e é apresentada na #ref(<sec-7-reviews>).

A recarga deixou na `raw` uma segunda extração das reviews, com outro `execucao_id` (cerca de 300 MB; a tabela passou de 269 MB para 569 MB), para não apagar histórico.

=== Validação
- `verificar_fase9`, só de leitura, passou 14/14 na execução final: os ficheiros coincidem com o manifesto, o MongoDB coincide com o registo da última carga, o número de reviews distintas na `raw` coincide com o do MongoDB, e a Q11 coincide com as reviews repetidas no MongoDB. A igualdade semana a semana é verificada pelo teste de integração `test_raw_reconcilia_com_o_mongo_semana_a_semana`.
- A recontagem a partir dos ficheiros originais, sem passar pelo MongoDB nem pela extração do ETL, coincide com o facto nas 109 combinações termo × semana de 3 semanas sorteadas com semente fixa. Esta recontagem usa as mesmas regras de filtro e de correspondência, por isso não mede a sua validade.
- A validade da correspondência foi medida à parte, numa amostra de 100 correspondências produto × termo, sorteada e marcada a 10/11/2026, antes da recarga: precisão de 96% (IC 95% de Wilson: 90,2% a 98,4%; Wilson, 1927). O grupo marcou 23 itens e um modelo de linguagem marcou os outros 77. A amostra mede só os falsos positivos. Os falsos negativos encontrados na auditoria foram corrigidos pela recarga acima, mas a sua taxa não foi medida, e a amostra não foi refeita com o filtro corrigido: as correspondências acrescentadas pela recarga (+9~379 review × termo) não foram avaliadas.

== Fluxos de cada carga (BPMN 2.0)
<sec-6-6>
As Figuras #ref(<fig-6-2>, supplement: none) a #ref(<fig-6-5>, supplement: none) descrevem as cargas em #strong[BPMN 2.0] (Object Management Group, 2014). Cada diagrama é um ficheiro `.bpmn` (XML normalizado pela OMG), que pode ser aberto e editado no bpmn.io ou no Camunda Modeler. As imagens foram produzidas com o renderizador de referência bpmn-js, e não desenhadas à mão. Os diagramas foram construídos a partir do código de `src/main_etl.py` e, na importação das reviews, de `src/bootstrap/importar_reviews.py`, passo a passo, e refletem o comportamento final, incluindo a retoma da carga inicial (I75). Os quatro ficheiros, e o do ciclo semanal proposto (#ref(<fig-4-ciclo-semanal>)), foram validados: XML bem formado, leitura sem avisos pelo bpmn-moddle (o modelo BPMN do bpmn.io) e 0 problemas nas regras recomendadas do bpmnlint (fluxos sem pontas soltas e elementos com nome).

#figure(kind: table, caption: [Elementos BPMN usados])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Elemento BPMN], [Uso nos diagramas],),
    table.hline(),
    [#emph[Pool] e raias (#emph[lanes])], [o processo ETL de cada etapa; raia do orquestrador e raia da carga; nas reviews, um #emph[pool] por processo (importação e ETL); no ciclo semanal, uma raia por perfil],
    [Evento de início e evento de fim], [pedido de carga; carga concluída ou recusada],
    [Evento de início temporizador (relógio)], [segunda-feira, depois do fecho da semana (ciclo semanal)],
    [#emph[Gateway] exclusivo], [modo compatível? SHA-256 igual ao manifesto? chegaram semanas novas? dúvidas sobre o modelo?],
    [#emph[Gateway] paralelo (+)], [as revisões dos perfis, em paralelo, no ciclo semanal],
    [Subprocesso de transação (contorno duplo)], [a transação no DW: tudo o que está dentro é confirmado ou desfeito em conjunto],
    [Subprocesso simples], [a escrita no MongoDB em lotes, sem transação: um erro não desfaz o que já foi escrito],
    [Subprocesso multi-instância sequencial (marcador ≡)], [uma instância por fonte interna, por ordem: talões, reposições, relatório; nas reviews, uma por bloco de 13 semanas],
    [Atividade de chamada (#emph[call activity], contorno grosso)], [a carga das dimensões, chamada no início de `factos_internos` (#ref(<fig-6-4>))],
    [Evento intermédio de erro na fronteira + evento de fim de erro], [exceção dentro da transação → registo da falha → fim com erro; pressuposto que falha na importação das reviews],
    [#emph[Data store] e #emph[data object]], [`visuelle_origem` (só leitura), `visuelle_dw`, `ctl`, MongoDB, ficheiros CSV e JSON Lines, cópia de aterragem e registo das decisões (proposto)],
    [Anotações], [regras próprias de cada fonte e efeitos do #emph[rollback]],
  )]

] <tab-6-12>
As três fontes internas seguem exatamente a mesma sequência de passos no código (a mesma função `carregar_fonte`). Por isso, são representadas num único processo multi-instância, com as diferenças identificadas numa anotação, em vez de três diagramas quase iguais. As dimensões e o Google Trends têm fluxos diferentes e têm diagramas próprios. As reviews têm dois processos, que correm em momentos diferentes: a importação para o MongoDB, de arranque e fora do ETL, e a etapa `reviews` (#ref(<sec-6-reviews>)). Por isso, a #ref(<fig-6-5>) tem dois #emph[pools], que não trocam mensagens: a etapa só lê o que a importação escreveu no MongoDB.

#figure(image("../figuras/fig6_2_bpmn_fonte_interna.png", width: 100%), caption: legenda(sep: [. ])[Carga das fontes internas: talões, reposições e relatório][O orquestrador verifica o modo para as três fontes; se for incompatível, a carga termina sem escrita. Caso contrário, chama a carga das dimensões e executa o subprocesso multi-instância, uma vez por fonte. Ampliada no #ref(<anexo-d>).]) <fig-6-2>
Em cada instância:

- a execução é registada numa transação própria (`ctl`);
- a transação no DW executa os oito passos, do bloqueio ao avanço do watermark;
- um erro desfaz a transação, regista a falha e interrompe a etapa.

A anotação identifica as diferenças entre fontes:

- talões: Q03, Q05, Q06 e cliente 0;
- reposições: semana ISO, Q04 e Q06;
- relatório: junção de vendas, descontos e preço, Q01 e Q02.

#figure(image("../figuras/fig6_3_bpmn_google_trends.png", width: 100%), caption: legenda(sep: [. ])[Carga do Google Trends][Fora da transação: leitura única do ficheiro, verificação do SHA-256 (com fim de erro se não coincidir), cópia de aterragem e conversão de largo para longo. Dentro da transação: registo do ficheiro, janela, Q09, quarentena, facto e, só se chegaram semanas novas, recálculo da qualidade das séries e Q10. Ampliada no #ref(<anexo-d>).]) <fig-6-3>

#figure(image("../figuras/fig6_4_bpmn_dimensoes.png", width: 100%), caption: legenda(sep: [. ])[Carga das dimensões][Extração dos produtos, lojas e marcos de lançamento disponíveis à data, transformação (incluindo o calendário e o catálogo de modelos), versões novas em `raw`, `stg`, as cinco dimensões e Q07, numa só transação. Ampliada no #ref(<anexo-d>).]) <fig-6-4>

#figure(image("../figuras/fig6_5_bpmn_reviews.png", width: 100%), caption: legenda(sep: [. ])[Integração das reviews: importação no MongoDB e etapa `reviews` do ETL][Em cima, a importação de arranque: ficheiros conferidos com o manifesto e escrita em lotes, sem transação (se um pressuposto falhar, a carga para e o que já foi escrito fica). Em baixo, a etapa do ETL: verificações prévias sem escrita e, numa só transação no DW, a janela, um subprocesso multi-instância por bloco de 13 semanas, a Q08, o facto e o watermark. Ampliada no #ref(<anexo-d>).]) <fig-6-5>

O #ref(<anexo-d>) reproduz as Figuras #ref(<fig-6-2>, supplement: none) a #ref(<fig-6-5>, supplement: none) e a #ref(<fig-4-ciclo-semanal>) em página inteira.

#strong[Opções de modelação.] A base de dados não é representada como participante (#emph[pool]) separado, porque não troca mensagens com o ETL: é acedida como #emph[data store]. Na #ref(<fig-6-5>), o MongoDB é o mesmo #emph[data store] nos dois #emph[pools], e é por ele que a importação e a etapa se ligam. A arquitetura técnica (módulos e camadas) está na #ref(<fig-6-1>), que não é BPMN.

== Idempotência, transações e tratamento de falhas
<sec-6-7>
=== Idempotência
Correr a mesma carga duas vezes à mesma data de referência deixa #strong[os dados de negócio iguais]: factos, dimensões (chaves e atributos), `raw`, watermarks e problemas em quarentena. É o que o RO2 pede: repetir ou retomar uma carga sem duplicar dados. Trata-se de idempotência lógica. Alguns #strong[metadados técnicos] mudam necessariamente, porque cada execução fica registada: há uma linha nova em `ctl.execucao`, a coluna `atualizado_em` de `dim_produto` recebe a data da nova escrita e o histórico de deteções recebe as da Q07. Quatro mecanismos produzem este comportamento:

- #strong[Factos:] `INSERT … ON CONFLICT (chave de grão) DO UPDATE … WHERE (medidas) IS DISTINCT FROM (novas medidas)`. Uma linha já existente só é reescrita se algum valor mudar, e a linhagem (`execucao_id`) só é atualizada nesse caso.
- #strong[Dimensões:] `INSERT … ON CONFLICT (chave natural) DO UPDATE`, com chaves substitutas estáveis (SCD tipo 1). Aqui a escrita não é condicional: uma reexecução reescreve os mesmos valores. As chaves e os atributos ficam iguais; só muda a coluna técnica `atualizado_em`.
- #strong[`raw`:] como a janela começa no watermark, uma reexecução não extrai linhas novas, e os dados mestre só são gravados quando mudam (I31).
- #strong[Quarentena:] a identidade (regra, fonte, chave) impede duplicações em `ctl.quarentena`. Uma reexecução sem dados novos não cria problemas novos. A exceção é o histórico: a Q07 é reavaliada em cada carga das dimensões e acrescenta uma deteção por produto a `ctl.quarentena_detecao` (#ref(<sec-6-4>)).

O MongoDB tem a sua própria idempotência: as chaves dos documentos são determinísticas e, numa base já carregada, a escrita usa #emph[upsert] com `$setOnInsert`. Repetir a carga não insere nem altera nenhum documento: a segunda carga terminou com 0 inseridos e 0 alterados (6,6 min).

Três testes de idempotência da integração correm o ETL no DW principal, à mesma data de referência: fontes internas, Google Trends e reviews. Confirmam que factos, `raw`, watermarks, quarentena e linhagem dos factos ficam iguais, com 0 linhas de factos inseridas ou alteradas. Não comparam `ctl.execucao` nem `atualizado_em`, que mudam por definição. O das fontes internas exclui a Q07 da comparação da quarentena, pela razão acima. Um quarto teste repete a carga no MongoDB numa base temporária.

=== Transações e watermark
Cada fonte é carregada numa #strong[única transação] no DW, que inclui `raw`, `stg`, quarentena, facto e watermark. O watermark é lido com `FOR UPDATE` e avançado na mesma transação. Por isso, #strong[só avança se os dados tiverem sido escritos], e nunca recua. Um bloqueio consultivo por fonte (`pg_advisory_xact_lock`) impede duas cargas simultâneas da mesma fonte.

O registo da execução (`ctl.execucao`) é feito numa #strong[transação separada]. Assim, a execução fica registada com o estado `falha` mesmo quando a transação da carga é desfeita (RC5). O estado `sucesso` só é escrito depois do #emph[commit] da carga, por isso uma carga confirmada nunca fica marcada como falha. Uma interrupção pelo utilizador (Ctrl+C) também fica registada como falha.

=== Recusas e falhas
A #ref(<tab-6-13>) resume o comportamento em cada situação.

#figure(kind: table, caption: [Comportamento perante recusas e falhas])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Situação], [Comportamento], [Estado do DW depois], [Recuperação],),
    table.hline(),
    [Modo incompatível (2.ª carga inicial, incremental sem inicial) ou referência a recuar], [carga recusada antes de qualquer escrita; código de saída 2], [inalterado; nem `ctl.execucao` regista], [corrigir o comando],
    [Etapa `dimensoes` com uma data de referência diferente da dos factos internos], [recusada antes de qualquer escrita; código de saída 2], [inalterado], [usar a data dos factos, ou avançar com `factos_internos`],
    [Reviews: carga do MongoDB que não veio dos ficheiros do manifesto, MongoDB inacessível ou `dim_atributo` sem termos], [recusada antes de qualquer escrita; código de saída 2], [inalterado; nem `ctl.execucao` regista], [repetir a carga no MongoDB, ligar o serviço ou carregar as dimensões],
    [Erro durante a carga de uma fonte (por exemplo, base indisponível ou incoerência detetada numa transformação)], [#emph[rollback] de `raw`, `stg`, quarentena, facto e watermark; execução marcada `falha`\; erro em `ctl.erro`], [a fonte fica como estava antes da carga], [repetir o mesmo comando: carrega o mesmo lote],
    [Erro numa fonte, numa carga #strong[incremental], depois de outras já carregadas], [as fontes anteriores ficam confirmadas; a fonte em erro é desfeita; as seguintes não são processadas], [coerente por fonte, com datas de referência diferentes entre fontes], [repetir a etapa em modo `incremental` à mesma data: as fontes já carregadas não recebem dados novos e as restantes completam-se (verificado)],
    [Erro numa fonte, numa carga #strong[inicial], depois de outras já carregadas], [igual à linha anterior], [algumas fontes têm watermark e outras não], [repetir a etapa em modo `inicial` à mesma data: as fontes concluídas são ignoradas e as restantes são carregadas (I75, ver abaixo)],
    [Ficheiro do Google Trends alterado (SHA-256 diferente do manifesto)], [a carga para antes da transação do DW: execução marcada `falha` e erro em `ctl.erro`\; nada carregado nem copiado; código de saída 2], [inalterado, exceto o registo da execução], [repor o ficheiro correto ou rever o manifesto],
  )]

] <tab-6-13>
A atomicidade é, portanto, #strong[por fonte, e não por etapa]. Esta escolha (I32) segue a PL04 (Universidade do Minho, 2026b): cada fonte tem o seu watermark e pode ser recuperada de forma independente. A desvantagem é que, depois de uma falha a meio da etapa, as fontes podem ficar temporariamente em datas de referência diferentes até à repetição. Isso fica visível em `ctl.watermark`.

O teste de falha simulada provoca um erro depois de o facto ter sido escrito, numa carga incremental de uma só fonte. Confirma o #emph[rollback], o registo da falha e que a repetição carrega o mesmo lote. As reviews têm um teste equivalente: uma falha simulada depois do facto não deixa nada escrito.

=== Retoma de uma carga inicial interrompida
Na revisão deste capítulo verificou-se que, na versão inicial do ETL, uma carga inicial interrompida a meio não tinha recuperação. A validação do modo exigia que as três fontes estivessem no mesmo estado. Com uma falha nas reposições (a 2.ª fonte), os talões ficavam carregados e as outras duas fontes vazias. A partir daí, o modo `inicial` era recusado porque os talões já tinham carga, e o modo `incremental` também, porque as reposições ainda não tinham. A falha foi reproduzida numa base temporária. Não afetava o DW principal, porque as três fontes estavam carregadas e nenhuma execução tinha terminado em falha.

A correção (I75) alterou apenas a validação do modo e o ciclo que percorre as fontes em `src/main_etl.py`. A transação por fonte, os watermarks e a carga de cada fonte não mudaram. Repetir o comando `--modo inicial` com a mesma data de referência tem agora este comportamento:

- as fontes que já concluíram a carga inicial a essa data são #strong[ignoradas]: não são reprocessadas e o facto, a linhagem, `raw` e o watermark não mudam;
- as fontes sem watermark e com o facto vazio são carregadas normalmente, cada uma na sua transação.

Continuam a ser recusadas, sem qualquer escrita:

- uma nova carga inicial sobre uma etapa já concluída;
- uma fonte com dados no facto e sem watermark;
- uma fonte carregada com outra data de referência.

Uma carga inicial nova, sem nenhuma fonte carregada, funciona como antes.

#figure(kind: table, caption: legenda[Testes da recuperação de cargas interrompidas][\(bases temporárias, ambiente de desenvolvimento)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Teste], [Cenário], [Resultado],),
    table.hline(),
    [Retoma da carga inicial], [falha nas reposições durante a carga inicial a 2017-04-03; `incremental` recusado; repetição em modo `inicial`], [etapa concluída; talões não reprocessados (facto, linhagem, `raw`, watermark, execuções e deteções iguais); resultado igual ao de uma carga inicial sem falhas (linhas, unidades, chaves, indicadores, watermarks, `raw`, quarentena); nada futuro; nova carga inicial recusada],
    [Estados inconsistentes], [retoma com outra data (mais tarde e mais cedo); fonte com dados sem watermark; factos sem nenhum watermark; modo desconhecido], [todos recusados; DW sem alterações],
    [Retoma de uma carga incremental], [falha nas reposições numa carga incremental; repetição em modo `incremental`], [igual a uma carga única à mesma data; nada futuro],
  )]

] <tab-6-14>
O teste de falha simulada já existente (erro depois de escrito o facto, numa só fonte) continua a confirmar o #emph[rollback], o registo da falha e a repetição do mesmo lote.

=== Desempenho da carga inicial
Na carga inicial, o carregador retira as chaves estrangeiras e os índices secundários do facto e recria-os no fim da mesma transação (`carga_em_massa`, I34). Se algo falhar, o #emph[rollback] repõe também a estrutura. No ambiente de desenvolvimento, a carga inicial das fontes internas passou de cerca de 4,5 min para 1 min 40 s. Uma carga incremental semanal demora poucos segundos. A carga inicial das reviews, nas 173 semanas, demorou 317 s na recarga de 2026-12-10.

== Reconciliação origem → DW
<sec-6-8>
A correção da integração foi verificada em três níveis, que respondem ao RC4 (reconciliar o DW com as fontes) e ao RM4 (testes de aceitação): testes de aceitação de cada fase, testes de equivalência incremental e uma auditoria técnica interna (Fase 8), com scripts de reconciliação próprios que só usam a configuração e a ligação às bases e não reutilizam o código do ETL (`docs/auditoria/a1` a `a3`). A #ref(<tab-6-percurso>) ilustra o percurso com dois registos; esta secção prova-o em totais.

=== Reconciliação à data de referência
#figure(kind: table, caption: [Reconciliação origem → DW à data de referência 2020-02-24])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Fonte], [Origem disponível à data], [DW], [Diferença explicada],),
    table.hline(),
    [Talões: linhas / unidades], [3~150~685 / 3~198~408], [3~150~684 / 3~198~407], [1 duplicado exato rejeitado (Q03)],
    [Talões, linha a linha (produto, loja, cliente, data e hora, unidades, `data_key`)], [---], [0 diferenças; 0 linhas só no DW], [---],
    [Relatório: linhas / unidades / válidas / negativas], [1~280~416 / 1~598~651 / 1~602~091 / 3~381], [iguais], [---],
    [Descontos e preços], [valores da origem], [iguais, valor a valor], [1 desconto em falta (Q02)],
    [Reposições: linhas / chaves / unidades], [939~679 / --- / 4~906~496], [--- / 939~678 / 4~906~496], [2 linhas somadas numa chave (Q04)],
    [Produtos / lojas], [5~577 / 129], [5~577 / 129], [222 sem atributos (Q07)],
    [Google Trends: valores], [21~120 (660 = −1; 1~243 zeros)], [21~120 (660 `NULL`\; 1~243 zeros)], [−1 → `NULL` (Q09)],
    [Reviews: MongoDB → `raw` → facto], [1~276~674 reviews na janela (173 semanas)], [`raw` igual ao MongoDB, semana a semana; facto igual à recontagem dos ficheiros em 3 semanas (109 combinações)], [11~013 reviews repetidas contadas uma vez (Q11)],
  )]

] <tab-6-15>
#strong[Nas verificações feitas não ficaram perdas nem duplicações por explicar.] Todas as diferenças encontradas correspondem a uma regra de qualidade documentada.

A auditoria confirmou também a etapa anterior, CSV → `visuelle_origem`: o SHA-256 dos cinco ficheiros coincide com o manifesto, e as contagens, somas e chaves coincidem com os CSV (por exemplo, 3~184~162 linhas e 3~232~399 unidades nos talões, com 0 diferenças por produto × loja × dia). Foi ainda verificado que nenhum facto posterior à data de referência entrou no DW (0 talões com data ≥ 2020-02-24; 0 semanas com `semana + 7 > ref`) e que nenhuma execução do ETL terminou em falha. A única falha registada no DW do grupo é uma execução da análise de sensibilidade, interrompida por falta de memória a 09/11/2026 e repetida depois com sucesso.

=== Equivalência incremental
Uma carga incremental só está correta se produzir o mesmo resultado que uma carga única. A #ref(<tab-6-16>) resume os testes que o verificam.

#figure(kind: table, caption: [Testes de equivalência e reconciliação total])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Teste], [Cenário], [Resultado],),
    table.hline(),
    [Equivalência, fontes internas (rápido)], [inicial + 10 incrementais, incluindo uma referência a meio da semana = carga única até 2017-06-05], [igual; nada futuro em cada passo],
    [Equivalência, Google Trends], [inicial + 13 incrementais (incluindo 2019-12-22 e 2019-12-23) = carga única a 2020-02-24], [igual],
    [Equivalência, reviews], [inicial + 3 incrementais (blocos de 13 semanas) = carga única em blocos de 1 semana; a mesma carga em blocos de 1 e de 13 semanas], [igual],
    [Equivalência completa (`completo`)], [inicial + 18 incrementais até 2022-03-07, passando por 2020-02-24 = carga única até 2022-03-07], [igual],
    [Reconciliação total (`completo`)], [carga única até 2022-03-07 comparada com toda a origem], [talões 3~232~399 − 1 unidades; reposições 4~943~230; relatório 1~599~100; Q01 = 3~386; Q05 = 55~909 linhas; Q06 = 33~477 talões e 10~087 linhas de reposição],
  )]

] <tab-6-16>
Os testes que fazem cargas novas, provocam falhas, testam recusas ou comparam cargas incrementais com cargas únicas correm em bases temporárias, criadas e apagadas pelos próprios testes: no servidor do DW e, para as reviews, no MongoDB. Nenhum teste da integração escreve na origem. Os 2 testes `lento` da Fase 1 apagam e recriam a origem do ambiente em que correm; dos outros 5 testes `lento`, os 4 dos micro-lotes usam uma base temporária, e o da P-10 só lê o DW principal. Na integração, as exceções às bases temporárias são os três testes de idempotência (#ref(<sec-6-7>)): repetem a carga das fontes internas, do Google Trends e das reviews no DW principal, à mesma data de referência. Confirmam que os dados de negócio não mudam e deixam apenas metadados técnicos: novas linhas em `ctl.execucao`, a data de `dim_produto.atualizado_em` e as deteções da Q07.

Resultados dos testes:

- #strong[Antes do Metabase.] No computador do grupo, com o Metabase ainda parado, a bateria rápida das Fases 0 a 7 terminou com 195 aprovados e 2 ignorados (os do Metabase).
- #strong[Depois da correção I75.] A bateria rápida foi repetida no ambiente de desenvolvimento: 198 testes aprovados (os 195 anteriores e os 3 novos) e 2 ignorados; a única falha foi o teste dos contentores Docker, que não existem nesse ambiente. Os testes `completo` voltaram a passar (5/5). No computador do grupo, com o Docker e o Metabase ligados, a bateria rápida completa terminou com 201 testes aprovados, nenhum ignorado e nenhuma falha, incluindo os três testes de retoma.
- #strong[Execução final (2026-12-10).] Os 401 testes passaram: 390 na bateria por omissão, 5 `completo` (cerca de 22 min) e 6 `lento` (8 min). Na bateria por omissão, a primeira execução teve uma falha num teste com um valor antigo fixo; o teste foi corrigido e repetido. Os verificadores só de leitura das fases 4 e 9, as que tocam a integração das fontes externas, passaram 30/30 e 14/14. Na verificação final de 2026-12-11, 444 dos 445 testes passaram (1 ignorado, por faltar o pandoc) e os mesmos verificadores voltaram a dar 30/30 e 14/14. Na bateria final de 2026-12-19, 969 dos 970 testes passaram (1 ignorado, pelo mesmo motivo), depois de corrigido um defeito de integração entre o reprocessamento a partir da `raw` e a lista de supressão, que a 1.ª passagem encontrou; os mesmos verificadores, corridos nessa passagem, deram 30/30 e 14/14. Os números completos estão no #ref(<cap-8>).

=== Limitações da integração
- A carga incremental é simulada: não trata alterações, eliminações nem registos atrasados na origem (#ref(<sec-6-2>)).
- A atomicidade é por fonte e não por etapa (#ref(<sec-6-7>)). Depois de uma falha a meio da etapa, as fontes ficam temporariamente em estados diferentes, até a etapa ser repetida no mesmo modo e à mesma data.
- A heterogeneidade está nas quatro dimensões descritas no #ref(<cap-5>), e também na forma: há uma fonte semiestruturada, as reviews. O texto livre só é usado através da pesquisa de termos no texto dos produtos; o texto das reviews não é analisado.
- As reviews ligam-se ao catálogo só por atributo, um pressuposto documentado (ADR-0019). Não há transações entre o MongoDB e o PostgreSQL: a consistência entre os dois assenta na idempotência das duas cargas e na verificação `verificar_fase9`.
- A camada `raw` guarda uma cópia de cada incremento (1,4 GB, metade do DW). É um custo de armazenamento aceite em troca da linhagem e do reprocessamento sem a origem nem o MongoDB, testado em bases temporárias (I31; E50, emenda de 2026-12-15 ao ADR-0002). A recarga das reviews de 2026-12-10 voltou ao MongoDB, mas a primeira extração, lida da `raw`, dá as mesmas 6~433 linhas; a comparação dos cinco factos com o DW principal ficou por fazer (a 19/12/2026 parou num defeito de integração, entretanto corrigido, e não foi repetida, por falta de espaço em disco; #ref(<sec-8-4>)). Um prazo de conservação fica como proposta (P-03).
- Na origem relacional, o ETL lê em transações só de leitura, mas com o utilizador que criou a base. O papel só de leitura `etl_leitura` já existe no código e nos testes (E51), mas ainda não foi ativado na origem principal (#ref(<sec-6-1>)).
- O ficheiro do Google Trends tem uma única versão, por isso a integração de versões sucessivas do ficheiro (novo conteúdo com novo SHA-256) não foi exercitada com dados reais. Os testes cobrem apenas a recusa de um ficheiro alterado.
