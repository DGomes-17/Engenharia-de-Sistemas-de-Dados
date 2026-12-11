// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap6_integracao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Sistema de Integração de Dados
<cap-6>
Este capítulo descreve o processo que leva os dados das fontes ao #emph[data warehouse] (DW) apresentado no #ref(<cap-5>):

- a arquitetura do ETL e o seu funcionamento (6.1);
- a carga incremental simulada e a sua diferença em relação a um CDC real (6.2);
- os mapeamentos fonte-destino (6.3);
- as regras de qualidade e a quarentena (6.4);
- a integração da fonte externa Google Trends (6.5);
- os fluxos de cada carga em BPMN 2.0 (6.6);
- a idempotência, as transações e o tratamento de falhas (6.7);
- a reconciliação entre a origem e o DW (6.8).

Tudo o que aqui se descreve corresponde ao código do repositório (`src/main_etl.py`, `src/etl/`, `src/utils/`) e foi verificado pelos testes de aceitação e pela auditoria técnica (Fase 8). O código completo não é reproduzido. Os ficheiros são indicados para consulta e os pormenores ficam nos anexos.

== Arquitetura do ETL
<sec-6-1>
=== Componentes
O ETL é um programa em Python (pandas, SQLAlchemy e psycopg2) organizado pelas três fases clássicas, mais duas componentes transversais de controlo e de qualidade (#ref(<fig-6-1>), #ref(<tab-6-1>)). Segue a estrutura usada nas aulas práticas (PL03 e PL04) e no projeto NextByte: extratores, transformações e carregadores separados, com um orquestrador único.

#figure(image("../figuras/fig6_1_arquitetura_etl.png", width: 100%), caption: legenda[Arquitetura do ETL][As setas contínuas representam o fluxo dos dados e as tracejadas o registo de problemas e de execuções.]) <fig-6-1>

#figure(kind: table, caption: [Componentes do ETL])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Componente], [Ficheiro], [Responsabilidade],),
    table.hline(),
    [Orquestração], [`src/main_etl.py`], [Interface de linha de comandos; três etapas (`dimensoes`, `factos_internos`, `google_trends`); validação do modo de carga; uma transação por fonte],
    [Extração (fontes internas)], [`src/etl/extratores/extract_origem.py`], [Lê `visuelle_origem` por janela temporal, com `COPY … TO STDOUT` numa transação só de leitura],
    [Extração (fonte externa)], [`src/etl/extratores/extract_gtrends.py`], [Lê o CSV do Google Trends, verifica a integridade (SHA-256), faz a cópia de aterragem e converte de largo para longo],
    [Transformação], [`src/etl/transforms/transform_*.py`, `validacoes.py`], [Funções puras sobre #emph[DataFrames], sem acesso a bases de dados: conversão de grão, chaves de data e regras Q01--Q10],
    [Carga], [`src/etl/loaders/loader.py`], [`COPY` para `raw` e `stg`\; inserção idempotente nos factos; deteção de registos sem dimensão (Q08)],
    [Controlo], [`src/utils/controlo.py`], [Execuções (`ctl.execucao`), erros (`ctl.erro`) e watermarks (`ctl.watermark`)],
    [Quarentena], [`src/utils/quarentena.py`], [Registo dos problemas de qualidade com identidade estável e histórico de deteções],
  )]

] <tab-6-1>
Duas escolhas de arquitetura merecem destaque:

+ #strong[As transformações não acedem a bases de dados.] Recebem #emph[DataFrames] e devolvem o conteúdo para `stg` e a lista de problemas encontrados. Isto permite testá-las isoladamente (testes de funções puras) e concentra toda a escrita no DW no carregador, dentro da transação da fonte.
+ #strong[O ETL só lê a origem.] Cada extração abre uma transação `SET TRANSACTION READ ONLY`. A origem e o DW estão em servidores PostgreSQL diferentes (#ref(<cap-5>), 5.3), e a transferência entre os dois é feita pelo programa, sem ligações diretas entre bases (`dblink` ou `postgres_fdw`).

=== Etapas e ordem de execução
O ETL é invocado por etapa, sempre com uma data de referência:

```
python -m src.main_etl --etapa dimensoes        --data-referencia AAAA-MM-DD
python -m src.main_etl --etapa factos_internos  --modo inicial|incremental --data-referencia AAAA-MM-DD
python -m src.main_etl --etapa google_trends    --modo inicial|incremental --data-referencia AAAA-MM-DD
```

- #strong[`dimensoes`] carrega as cinco dimensões numa única transação.
- #strong[`factos_internos`] começa por uma verificação prévia do modo, só de leitura. Depois corre a etapa `dimensoes` à mesma data de referência, para que os produtos novos e as datas de lançamento conhecidas a essa data existam antes dos factos. Por fim carrega as três fontes internas por esta ordem, cada uma na sua transação: talões, reposições e relatório de vendas.
- #strong[`google_trends`] é independente das fontes internas e pode correr antes ou depois delas. Só exige que `dim_atributo` já tenha os termos de pesquisa.

A etapa `dimensoes` não tem modo. Por ser idempotente (6.7), pode correr em qualquer momento.

=== Percurso dos dados pelas camadas
Para cada fonte, os dados percorrem as camadas do DW descritas no #ref(<cap-5>) (#ref(<tab-5-3>)):

+ #strong[`raw`]: o incremento extraído, sem alterações, com o identificador da execução. Os dados estáticos (produtos, lojas, marcos dos produtos, pares do relatório) só são gravados quando a chave é nova ou algum valor mudou desde a última versão (decisão I31).
+ #strong[`stg`]: o resultado da transformação, já no grão do facto. As tabelas são `UNLOGGED` e esvaziadas (`TRUNCATE`) no início de cada carga, porque são transitórias.
+ #strong[`dw`]: o facto, obtido por junção de `stg` com as dimensões (chaves substitutas). Os registos sem correspondência numa dimensão ficam de fora da junção e são enviados para a quarentena (Q08).
+ #strong[`ctl`]: em paralelo, a execução, o watermark, os erros e a quarentena.

== Carga incremental simulada
<sec-6-2>
=== Porque é simulada
As fontes do Visuelle 2.0 são ficheiros históricos fechados: não há um sistema em funcionamento a gerar novos registos. Para reproduzir o funcionamento periódico de um ETL, cada execução recebe uma #strong[data de referência], que simula o dia em que a carga corre. Só entra no DW o que já estaria disponível nesse dia (decisão D6). A data de referência de trabalho é #strong[2020-02-24], o fim do período de análise.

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
  )]

] <tab-6-2>
As fontes semanais só ficam disponíveis quando a semana termina. Uma referência a meio da semana carrega os talões até à véspera, mas não a semana corrente das fontes semanais. Como a data de referência nunca pode recuar (é recusado), todas as linhas com data igual ou anterior ao watermark já estavam disponíveis na carga anterior. Nos testes de equivalência, a janela não perdeu nem repetiu linhas (6.8).

#strong[Âmbito da restrição temporal.] A regra de disponibilidade aplica-se aos #strong[factos] e ao seu registo em `raw` e no watermark: nenhuma linha de facto com data posterior à data de referência é carregada, e isto é verificado nos testes e na auditoria (6.8). Não se aplica da mesma forma a todo o DW:

- #strong[`dim_data`] é um calendário gerado de 2015 a 2022, que inclui datas posteriores à referência. Contém atributos conhecidos antecipadamente (dia da semana, semana ISO, feriados, saldos) e a marcação do confinamento de 2020, posterior ao período de análise. Nenhum destes atributos é usado como variável pelos modelos (`src/analise`).
- #strong[`dim_produto`, `dim_loja` e `dim_atributo`] têm todos os produtos, lojas e atributos da origem, porque o catálogo é estático. Um produto ainda não lançado à data de referência já existe na dimensão, mas sem factos associados.
- #strong[`data_lancamento_ref`] é a exceção dentro das dimensões: só usa a primeira reposição ou a primeira compra conhecida à data de referência, e fica a `NULL` se o primeiro evento ainda não aconteceu.

A garantia de que os modelos não usam informação futura não decorre apenas da carga. Decorre da regra anti-fuga C1: em cada origem de previsão, as variáveis e os modelos só usam informação disponível nessa data. Essa regra é descrita e verificada no #ref(<cap-7>).

=== Modos de carga
O modo é indicado explicitamente e validado antes de qualquer escrita (#ref(<tab-6-3>)).

#figure(kind: table, caption: [Modos de carga])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Modo], [Aceite quando], [Recusado quando],),
    table.hline(),
    [`inicial`], [nenhuma fonte da etapa tem watermark e os factos estão vazios], [já existe uma carga (\"use `--modo incremental`\")],
    [`incremental`], [todas as fontes da etapa têm watermark e a referência é igual ou posterior à última], [não existe carga inicial, ou a referência recua],
    [`inicial`, como retoma], [uma carga inicial anterior foi interrompida: as fontes concluídas têm watermark à #strong[mesma] data de referência e as restantes estão vazias e sem watermark], [as três fontes já estão concluídas; uma fonte tem dados sem watermark; uma fonte foi carregada com outra data de referência],
  )]

] <tab-6-3>
A retoma da carga inicial (decisão I75) é descrita em 6.7.

Uma carga recusada não escreve nada, nem sequer em `ctl.execucao`, e o processo termina com o código 2. Isto distingue uma recusa (proteção, sem efeitos) de uma falha (erro durante a carga, registado; 6.7).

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
Num sistema em produção, seria de esperar que existissem registos corrigidos ou anulados. Nesse cenário, a solução indicada seria um CDC baseado no registo de transações, mantendo a mesma lógica de carga idempotente e de watermark no destino. Esta limitação é retomada na análise crítica.

== Mapeamentos fonte-destino
<sec-6-3>
As tabelas seguintes descrevem, para cada fonte, a correspondência entre os campos de origem e os campos do DW, com a transformação aplicada. As chaves substitutas (`*_key`) são sempre obtidas por junção com a dimensão através da chave natural. A coluna `execucao_id`, presente em todos os factos, liga cada linha à execução que a carregou (linhagem) e não é repetida nas tabelas. O #ref(<anexo-b>) resume o percurso de cada fonte pelas camadas, com as contagens à data de referência.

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
À data de referência, 5 346 produtos têm a data de lançamento definida pela primeira reposição e 231 pela primeira compra.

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
=== Regras
As regras de qualidade foram definidas a partir da análise exploratória e estão registadas num catálogo no DW (`ctl.regra_qualidade`). Cada regra tem uma de três ações:

- #strong[sinalizar]: a linha entra no facto com um indicador;
- #strong[corrigir]: a linha entra corrigida de forma determinística;
- #strong[rejeitar]: a linha não entra no facto.

Em todos os casos, o problema fica registado na quarentena. Nenhum dado é apagado nem alterado na origem.

O #ref(<anexo-c>) reproduz o texto exato do catálogo `ctl.regra_qualidade` e as contagens por regra.

#figure(kind: table, caption: [Regras de qualidade e resultados à data de referência 2020-02-24])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Regra], [Fonte], [Problema], [Ação], [Tratamento], [Problemas na quarentena],),
    table.hline(),
    [Q01], [relatório], [unidades semanais negativas (origem não confirmável; possivelmente devoluções ou acertos)], [sinalizar], [mantém o valor líquido; `unidades_reportadas_validas` = 0], [3 381 semanas],
    [Q02], [descontos], [desconto em falta ou fora de \[0, 1)], [sinalizar], [`NULL` + indicador], [1],
    [Q03], [talões], [linha duplicada exata], [rejeitar], [fica a primeira ocorrência], [1 (`linha_id` 2502313)],
    [Q04], [reposições], [chave produto × loja × semana repetida], [corrigir], [soma das quantidades (1 + 8 = 9)], [1],
    [Q05], [talões], [clientes com volume anómalo], [sinalizar], [indicador `cliente_anomalo` (55 909 linhas)], [3 clientes],
    [Q06], [talões, reposições], [data posterior ao período de análise], [sinalizar], [indicador `fora_periodo`], [0 (ainda não disponíveis à data)],
    [Q07], [produtos], [produto sem atributos], [sinalizar], [membros especiais −1 em `dim_atributo`], [222 produtos],
    [Q08], [todas], [chave sem correspondência nas dimensões], [rejeitar], [fica fora do facto (junção)], [0],
    [Q09], [Google Trends], [série indisponível (−1)], [sinalizar], [`NULL` + `valor_em_falta`], [3 termos (660 semanas)],
    [Q10], [Google Trends], [série esparsa (\> 50% de zeros)], [sinalizar], [`qualidade_gt = esparsa`], [6 termos],
  )]

] <tab-6-10>
Algumas notas sobre as regras:

- #strong[Q01:] com a série completa (até 2022-03-07) são 3 386 semanas. As 5 restantes pertencem a semanas que ainda não tinham terminado em 2020-02-24.
- #strong[Q06:] com a carga completa, abrange 33 477 linhas de talão e 10 087 linhas de reposição. Estas linhas ficam no DW, sinalizadas, e são excluídas dos modelos.
- #strong[Q03:] o duplicado é detetado dentro da janela extraída. Duas linhas exatamente iguais têm a mesma `data_hora` e, por isso, caem na mesma janela.

=== Quarentena com identidade estável
Na Fase 2, a quarentena guardava um registo por problema e por execução. Os 222 produtos sem atributos repetiam-se em cada carga. Na Fase 3 a estrutura foi revista (decisão I29) e passou a ter duas tabelas:

- #strong[`ctl.quarentena`]: um registo por #strong[\(regra, fonte, chave)], garantido por um índice único. Guarda o registo original da primeira deteção, a execução que o detetou primeiro e a última execução que o voltou a ver. Guarda também o estado de resolução.
- #strong[`ctl.quarentena_detecao`]: uma linha por problema e por execução que o detetou, com o detalhe dessa deteção.

Quando uma regra afeta muitas linhas (Q05, Q06), o indicador fica em cada linha do facto e a quarentena guarda um registo agregado, por cliente ou por semana. Assim, a quarentena fica legível, e cada problema pode ser acompanhado ao longo das cargas sem duplicações.

== Integração da fonte externa: Google Trends
<sec-6-5>
O ficheiro `vis2_gtrends_data.csv` é a fonte de natureza distinta exigida pelo enunciado. Distingue-se das fontes internas pela origem (fornecedor externo), pelo canal (ficheiro e não base de dados), pelo grão (termo × semana) e pela semântica (índice relativo de 0 a 100, normalizado por série). Não se distingue pela estrutura: também é um ficheiro estruturado, o que é assumido na análise crítica.

O ficheiro é lido diretamente pelo ETL e não passa por `visuelle_origem`. Por isso, a integração tem controlos próprios, que substituem os que a base de origem garante às fontes internas (#ref(<tab-6-11>)).

#figure(kind: table, caption: [Controlos da integração do Google Trends])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Controlo], [Implementação], [Objetivo],),
    table.hline(),
    [Integridade], [SHA-256 dos bytes lidos comparado com o manifesto do projeto; se for diferente, a carga falha e nada é carregado nem copiado], [garantir que o ficheiro é o esperado],
    [Leitura única], [o ficheiro é lido uma vez para memória; o #emph[hash] e a conversão usam os mesmos bytes], [evitar que o ficheiro mude entre a verificação e a leitura],
    [Aterragem datada], [cópia `data/landing/gtrends/vis2_gtrends_data_<AAAAMMDD>_<sha16>.csv`, criada só se esse conteúdo ainda não tiver cópia], [guardar o conteúdo recebido; o original nunca é alterado (I41)],
    [Registo do ficheiro], [`ctl.ficheiro_externo`: uma linha por conteúdo (SHA-256, tamanho, semanas, termos, datas, caminho da cópia, execução)], [rastreabilidade],
    [Valor original preservado], [`raw.gtrends_interesse` guarda o valor como no CSV, incluindo −1], [linhagem e reprocessamento],
    [Ausência ≠ zero], [−1 → `NULL` (Q09); 0 mantém-se como interesse residual], [não confundir falta de dado com interesse nulo],
    [Qualidade das séries], [`qualidade_gt` e Q10 recalculados só quando chegam semanas novas], [descrever as séries com a informação disponível à data],
  )]

] <tab-6-11>
A cópia de aterragem é feita #strong[antes] da transação do DW. Se a carga falhar depois disso, a cópia fica no disco sem registo em `ctl.ficheiro_externo`. Isto não tem efeitos práticos: a cópia é idêntica ao conteúdo verificado e só existe uma por conteúdo. Na repetição da carga, a cópia é reutilizada e registada.

À data de referência, o facto tem 21 120 linhas (220 semanas × 96 termos): 660 valores em falta, que correspondem a 3 termos sem série, e 1 243 zeros. Todos os valores coincidem com o CSV, linha a linha (6.8). O ficheiro termina em 2019-12-16. Depois dessa data, o índice está indisponível.

A integração #strong[não afirma que o índice antecipa a procura]. O índice é relativo a cada série: não é comparável entre termos nem é uma medida de vendas. A sua utilidade foi avaliada nos Capítulos #ref(<cap-7>, supplement: none) e #ref(<cap-8>, supplement: none), e o ganho preditivo não foi demonstrado.

== Fluxos de cada carga (BPMN 2.0)
<sec-6-6>
As Figuras #ref(<fig-6-2>, supplement: none) a #ref(<fig-6-4>, supplement: none) descrevem as cargas em #strong[BPMN 2.0]. Cada diagrama é um ficheiro `.bpmn` (XML normalizado pela OMG), que pode ser aberto e editado no bpmn.io ou no Camunda Modeler. As imagens foram produzidas com o renderizador de referência bpmn-js, e não desenhadas à mão. Os diagramas foram construídos a partir do código de `src/main_etl.py`, passo a passo, e refletem o comportamento final, incluindo a retoma da carga inicial (I75). Os três ficheiros foram validados: XML bem formado, leitura sem avisos pelo bpmn-moddle (o modelo BPMN do bpmn.io) e 0 problemas nas regras recomendadas do bpmnlint (fluxos sem pontas soltas e elementos com nome).

#figure(kind: table, caption: [Elementos BPMN usados])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Elemento BPMN], [Uso nos diagramas],),
    table.hline(),
    [#emph[Pool] e raias (#emph[lanes])], [o processo ETL de cada etapa; raia do orquestrador e raia da carga],
    [Evento de início e evento de fim], [pedido de carga; carga concluída ou recusada],
    [#emph[Gateway] exclusivo], [modo compatível? SHA-256 igual ao manifesto? chegaram semanas novas?],
    [Subprocesso de transação (contorno duplo)], [a transação no DW: tudo o que está dentro é confirmado ou desfeito em conjunto],
    [Subprocesso multi-instância sequencial (marcador ≡)], [uma instância por fonte interna, por ordem: talões, reposições, relatório],
    [Atividade de chamada (#emph[call activity], contorno grosso)], [a carga das dimensões, chamada no início de `factos_internos` (Fig. 6.4)],
    [Evento intermédio de erro na fronteira + evento de fim de erro], [exceção dentro da transação → registo da falha → fim com erro],
    [#emph[Data store] e #emph[data object]], [`visuelle_origem` (só leitura), `visuelle_dw`, `ctl`, ficheiro CSV e cópia de aterragem],
    [Anotações], [regras próprias de cada fonte e efeitos do #emph[rollback]],
  )]

] <tab-6-12>
As três fontes internas seguem exatamente a mesma sequência de passos no código (a mesma função `carregar_fonte`). Por isso, são representadas num único processo multi-instância, com as diferenças identificadas numa anotação, em vez de três diagramas quase iguais. As dimensões e o Google Trends têm fluxos diferentes e têm diagramas próprios.

#figure(image("../figuras/fig6_2_bpmn_fonte_interna.png", width: 100%), caption: legenda[Carga das fontes internas: talões, reposições e relatório][O orquestrador verifica o modo para as três fontes; se for incompatível, a carga termina sem escrita. Caso contrário, chama a carga das dimensões e executa o subprocesso multi-instância, uma vez por fonte. Em cada instância:]) <fig-6-2>

- a execução é registada numa transação própria (`ctl`);
- a transação no DW executa os oito passos, do bloqueio ao avanço do watermark;
- um erro desfaz a transação, regista a falha e interrompe a etapa.

A anotação identifica as diferenças entre fontes:

- talões: Q03, Q05, Q06 e cliente 0;
- reposições: semana ISO, Q04 e Q06;
- relatório: junção de vendas, descontos e preço, Q01 e Q02.

#figure(image("../figuras/fig6_3_bpmn_google_trends.png", width: 100%), caption: legenda[Carga do Google Trends][Fora da transação: leitura única do ficheiro, verificação do SHA-256 (com fim de erro se não coincidir), cópia de aterragem e conversão de largo para longo. Dentro da transação: registo do ficheiro, janela, Q09, quarentena, facto e, só se chegaram semanas novas, recálculo da qualidade das séries e Q10.]) <fig-6-3>

#figure(image("../figuras/fig6_4_bpmn_dimensoes.png", width: 100%), caption: legenda[Carga das dimensões][Extração dos produtos, lojas e marcos de lançamento disponíveis à data, transformação (incluindo o calendário e o catálogo de modelos), versões novas em `raw`, `stg`, as cinco dimensões e Q07, numa só transação.]) <fig-6-4>

O #ref(<anexo-d>) reproduz as Figuras #ref(<fig-6-2>, supplement: none) a #ref(<fig-6-4>, supplement: none) em página inteira.

#strong[Opções de modelação.] A base de dados não é representada como participante (#emph[pool]) separado, porque não troca mensagens com o ETL: é acedida como #emph[data store]. A arquitetura técnica (módulos e camadas) está na #ref(<fig-6-1>), que não é BPMN.

== Idempotência, transações e tratamento de falhas
<sec-6-7>
=== Idempotência
Correr a mesma carga duas vezes à mesma data de referência deixa #strong[os dados de negócio iguais]: factos, dimensões (chaves e atributos), `raw`, watermarks e quarentena. Trata-se de idempotência lógica. Alguns #strong[metadados técnicos] mudam necessariamente, porque cada execução fica registada: há uma linha nova em `ctl.execucao` e a coluna `atualizado_em` de `dim_produto` recebe a data da nova escrita. Quatro mecanismos asseguram este comportamento:

- #strong[Factos:] `INSERT … ON CONFLICT (chave de grão) DO UPDATE … WHERE (medidas) IS DISTINCT FROM (novas medidas)`. Uma linha já existente só é reescrita se algum valor mudar, e a linhagem (`execucao_id`) só é atualizada nesse caso.
- #strong[Dimensões:] `INSERT … ON CONFLICT (chave natural) DO UPDATE`, com chaves substitutas estáveis (SCD tipo 1). Aqui a escrita não é condicional: uma reexecução reescreve os mesmos valores. As chaves e os atributos ficam iguais; só muda a coluna técnica `atualizado_em`.
- #strong[`raw`:] como a janela começa no watermark, uma reexecução não extrai linhas novas, e os dados estáticos só são gravados quando mudam (I31).
- #strong[Quarentena:] a identidade (regra, fonte, chave) impede duplicações. Uma reexecução sem dados novos não gera deteções.

Os testes de idempotência, um para as fontes internas e outro para o Google Trends, são os únicos da integração que correm o ETL no DW principal. Confirmam que factos, `raw`, watermarks, quarentena e linhagem dos factos ficam iguais, com 0 linhas de factos inseridas ou alteradas. Não comparam `ctl.execucao` nem `atualizado_em`, que mudam por definição.

=== Transações e watermark
Cada fonte é carregada numa #strong[única transação] no DW, que inclui `raw`, `stg`, quarentena, facto e watermark. O watermark é lido com `FOR UPDATE` e avançado na mesma transação. Por isso, #strong[só avança se os dados tiverem sido escritos], e nunca recua. Um bloqueio consultivo por fonte (`pg_advisory_xact_lock`) impede duas cargas simultâneas da mesma fonte.

O registo da execução (`ctl.execucao`) é feito numa #strong[transação separada]. Assim, a execução fica registada com o estado `falha` mesmo quando a transação da carga é desfeita.

=== Recusas e falhas
A #ref(<tab-6-13>) resume o comportamento em cada situação.

#figure(kind: table, caption: [Comportamento perante recusas e falhas])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Situação], [Comportamento], [Estado do DW depois], [Recuperação],),
    table.hline(),
    [Modo incompatível (2.ª carga inicial, incremental sem inicial) ou referência a recuar], [carga recusada antes de qualquer escrita; código de saída 2], [inalterado; nem `ctl.execucao` regista], [corrigir o comando],
    [Erro durante a carga de uma fonte (por exemplo, base indisponível ou incoerência detetada numa transformação)], [#emph[rollback] de `raw`, `stg`, quarentena, facto e watermark; execução marcada `falha`\; erro em `ctl.erro`], [a fonte fica como estava antes da carga], [repetir o mesmo comando: carrega o mesmo lote],
    [Erro numa fonte, numa carga #strong[incremental], depois de outras já carregadas], [as fontes anteriores ficam confirmadas; a fonte em erro é desfeita; as seguintes não são processadas], [coerente por fonte, com datas de referência diferentes entre fontes], [repetir a etapa em modo `incremental` à mesma data: as fontes já carregadas não recebem dados novos e as restantes completam-se (verificado)],
    [Erro numa fonte, numa carga #strong[inicial], depois de outras já carregadas], [igual à linha anterior], [algumas fontes têm watermark e outras não], [repetir a etapa em modo `inicial` à mesma data: as fontes concluídas são ignoradas e as restantes são carregadas (I75, ver abaixo)],
    [Ficheiro do Google Trends alterado (SHA-256 diferente do manifesto)], [a carga para antes da transação do DW: execução marcada `falha` e erro em `ctl.erro`\; nada carregado nem copiado; código de saída 2], [inalterado, exceto o registo da execução], [repor o ficheiro correto ou rever o manifesto],
  )]

] <tab-6-13>
A atomicidade é, portanto, #strong[por fonte, e não por etapa]. Esta escolha (I32) segue a PL04 (Universidade do Minho, 2026b): cada fonte tem o seu watermark e pode ser recuperada de forma independente. A desvantagem é que, depois de uma falha a meio da etapa, as fontes podem ficar temporariamente em datas de referência diferentes até à repetição. Isso fica visível em `ctl.watermark`.

O teste de falha simulada provoca um erro depois de o facto ter sido escrito, numa carga incremental de uma só fonte. Confirma o #emph[rollback], o registo da falha e que a repetição carrega o mesmo lote.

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
Na carga inicial, o carregador retira as chaves estrangeiras e os índices secundários do facto e recria-os no fim da mesma transação (`carga_em_massa`, I34). Se algo falhar, o #emph[rollback] repõe também a estrutura. No ambiente de desenvolvimento, a carga inicial das fontes internas passou de cerca de 4,5 min para 1 min 40 s. Uma carga incremental semanal demora poucos segundos.

== Reconciliação origem → DW
<sec-6-8>
A correção da integração foi verificada em três níveis: testes de aceitação de cada fase, testes de equivalência incremental e uma auditoria técnica interna (Fase 8), com scripts de reconciliação próprios que só usam a configuração e a ligação às bases e não reutilizam o código do ETL (`docs/auditoria/a1` a `a3`).

=== Reconciliação à data de referência
#figure(kind: table, caption: [Reconciliação origem → DW à data de referência 2020-02-24])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Fonte], [Origem disponível à data], [DW], [Diferença explicada],),
    table.hline(),
    [Talões: linhas / unidades], [3 150 685 / 3 198 408], [3 150 684 / 3 198 407], [1 duplicado exato rejeitado (Q03)],
    [Talões, linha a linha (produto, loja, cliente, data e hora, unidades, `data_key`)], [---], [0 diferenças; 0 linhas só no DW], [---],
    [Relatório: linhas / unidades / válidas / negativas], [1 280 416 / 1 598 651 / 1 602 091 / 3 381], [iguais], [---],
    [Descontos e preços], [valores da origem], [iguais, valor a valor], [1 desconto em falta (Q02)],
    [Reposições: linhas / chaves / unidades], [939 679 / --- / 4 906 496], [--- / 939 678 / 4 906 496], [2 linhas somadas numa chave (Q04)],
    [Produtos / lojas], [5 577 / 129], [5 577 / 129], [222 sem atributos (Q07)],
    [Google Trends: valores], [21 120 (660 = −1; 1 243 zeros)], [21 120 (660 `NULL`\; 1 243 zeros)], [−1 → `NULL` (Q09)],
  )]

] <tab-6-15>
#strong[Nas verificações feitas não ficaram perdas nem duplicações por explicar.] Todas as diferenças encontradas correspondem a uma regra de qualidade documentada.

A auditoria confirmou também a etapa anterior, CSV → `visuelle_origem`: o SHA-256 dos cinco ficheiros coincide com o manifesto, e as contagens, somas e chaves coincidem com os CSV (por exemplo, 3 184 162 linhas e 3 232 399 unidades nos talões, com 0 diferenças por produto × loja × dia). Foi ainda verificado que nenhum facto posterior à data de referência entrou no DW (0 talões com data ≥ 2020-02-24; 0 semanas com `semana + 7 > ref`) e que nenhuma execução do DW do grupo terminou em falha.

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
    [Equivalência completa (`completo`)], [inicial + 18 incrementais até 2022-03-07, passando por 2020-02-24 = carga única até 2022-03-07], [igual],
    [Reconciliação total (`completo`)], [carga única até 2022-03-07 comparada com toda a origem], [talões 3 232 399 − 1 unidades; reposições 4 943 230; relatório 1 599 100; Q01 = 3 386; Q05 = 55 909 linhas; Q06 = 33 477 talões e 10 087 linhas de reposição],
  )]

] <tab-6-16>
Os testes que fazem cargas novas, provocam falhas, testam recusas ou comparam cargas incrementais com cargas únicas correm em bases temporárias no servidor do DW, criadas e apagadas pelos próprios testes. Nenhum teste da integração escreve na origem. Só os 2 testes `lento` da Fase 1 apagam e recriam a origem do ambiente em que correm; não foram executados no computador do grupo (#ref(<cap-8>)). Na integração, as exceções às bases temporárias são os testes de idempotência (6.7): repetem a carga das fontes internas e do Google Trends no DW principal, à mesma data de referência. Confirmam que os dados de negócio não mudam e deixam apenas metadados técnicos: novas linhas em `ctl.execucao` e a data de `dim_produto.atualizado_em`. No computador do grupo:

- antes da instalação do Metabase, a bateria rápida de testes das Fases 0 a 6 terminou com 195 aprovados e 2 ignorados;
- na validação final da Fase 7, depois das correções da auditoria, `verificar_fase7` passou 12/12 verificações e os 32 testes específicos da Fase 7 foram aprovados.

Os testes `completo` foram executados no ambiente de desenvolvimento (5/5), por serem demorados.

Depois da correção I75, a bateria rápida foi repetida no ambiente de desenvolvimento: 198 testes aprovados (os 195 anteriores e os 3 novos) e 2 ignorados. A única falha é o teste dos contentores Docker, que não existem nesse ambiente. Os testes `completo` voltaram a passar (5/5). No computador do grupo, com o Docker e o Metabase ligados, a bateria rápida completa terminou com 201 testes aprovados, nenhum ignorado, nenhuma falha e 7 excluídos (os marcados `lento` e `completo`). Inclui os três testes de retoma.

=== Limitações da integração
- A carga incremental é simulada: não trata alterações, eliminações nem registos atrasados na origem (6.2).
- A atomicidade é por fonte e não por etapa (6.7). Depois de uma falha a meio da etapa, as fontes ficam temporariamente em estados diferentes, até a etapa ser repetida no mesmo modo e à mesma data.
- Todas as fontes são estruturadas. A heterogeneidade está na origem, no canal, no grão e na semântica, não no formato.
- A camada `raw` guarda uma cópia de cada incremento (cerca de 680 MB). É um custo de armazenamento aceite em troca da linhagem e da possibilidade de reprocessar (I31).
- O ficheiro do Google Trends tem uma única versão, por isso a integração de versões sucessivas do ficheiro (novo conteúdo com novo SHA-256) não foi exercitada com dados reais. Os testes cobrem apenas a recusa de um ficheiro alterado.
