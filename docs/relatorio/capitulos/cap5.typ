// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap5_sistemas_de_dados.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Sistemas de Dados
<cap-5>
Este capítulo caracteriza os sistemas de dados que suportam a integração, a visualização e a análise:

- as fontes e a sua heterogeneidade (5.1);
- o sistema operacional simulado `visuelle_origem` (5.2);
- a separação entre esse sistema e o #emph[data warehouse] (5.3);
- a organização do #emph[data warehouse] em camadas (5.4);
- o seu modelo dimensional (5.5 a 5.7).

O capítulo termina com as decisões de modelação mais relevantes e a forma como a correção do modelo foi verificada (5.8 e 5.9).

O processo de integração que povoa estes sistemas é descrito no #ref(<cap-6>). Os indicadores e modelos analíticos, que usam as tabelas aqui apresentadas, são descritos no #ref(<cap-7>).

== Fontes de dados e heterogeneidade
<sec-5-1>
=== Origem e natureza das fontes
O sistema usa #strong[cinco ficheiros selecionados do Visuelle 2.0], um conjunto de dados público com dados reais da retalhista italiana de moda Nuna Lie. Os restantes ficheiros do conjunto ficaram fora do âmbito do projeto: as imagens dos produtos (D9) e as partições de treino e teste do #emph[benchmark] publicado (`stfore_train.csv`, `stfore_test.csv`\; D8), que derivam do subconjunto selecionado. Neste trabalho, a empresa é o caso de estudo de um #strong[cenário académico]: não houve contacto com a empresa. Os processos e os perfis de utilização descritos ao longo do relatório são inferidos a partir dos dados disponíveis.

Quatro ficheiros representam o sistema operacional da empresa:

- talões de clientes fidelizados;
- relatório de vendas;
- preços e descontos;
- reposições.

O quinto, com o interesse de pesquisa no Google Trends, faz o papel da fonte externa de natureza distinta exigida pelo enunciado.

#figure(kind: table, caption: [Fontes de dados])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Ficheiro], [Papel no cenário], [Grão original], [Formato], [Volume], [Período],),
    table.hline(),
    [`customer_data.csv`], [Talões de clientes com cartão de fidelização], [linha de talão (cliente, loja, produto, data e hora)], [longo], [3 184 162 linhas; 3 232 399 unidades; 665 285 clientes], [01/12/2016 -- 24/06/2021],
    [`sales.csv`], [Relatório de vendas das 12 semanas após o lançamento], [par produto × loja, 12 colunas semanais], [largo], [106 850 pares (1 282 200 semanas)], [lançamentos de 28/11/2016 a 30/12/2019],
    [`price_discount_series.csv`], [Preço normalizado e desconto semanal dos mesmos pares], [par produto × loja, 12 colunas semanais], [largo], [106 850 pares], [idem],
    [`restocks.csv`], [Reposições semanais de todos os pares abastecidos], [produto × loja × semana ISO], [longo], [949 766 linhas; 4 943 230 unidades; 379 562 pares], [28/11/2016 -- 14/02/2022],
    [`vis2_gtrends_data.csv`], [Interesse de pesquisa (fonte externa)], [semana × termo, 96 colunas de termos], [largo], [220 semanas × 96 termos], [05/10/2015 -- 16/12/2019],
  )]

] <tab-5-1>
Todos os ficheiros são #strong[estruturados]. A heterogeneidade não está no formato, mas em quatro outras dimensões, que condicionam o modelo:

+ #strong[Origem e canal:]
  - quatro ficheiros são dados internos de sistemas transacionais e de reporte;
  - o Google Trends é um índice externo, publicado por um terceiro e com outra semântica.
+ #strong[Grão:]
  - linha de talão com data e hora (talões);
  - semana do ciclo de vida de um par (relatório, descontos);
  - semana ISO (reposições);
  - semana × termo de pesquisa (Google Trends).
+ #strong[Forma:] três ficheiros estão em formato largo (12 semanas, ou 96 termos, em colunas) e dois em formato longo.
+ #strong[Semântica e cobertura] (a diferença mais relevante para a análise):
  - #strong[Os talões] registam só as compras de clientes com cartão. Não são o total de vendas da empresa.
  - #strong[O relatório de vendas] abrange apenas 106 850 dos cerca de 379 mil pares produto × loja abastecidos (cerca de 28%). É um #strong[subconjunto selecionado]: a seleção pode depender do próprio desempenho de vendas.
  - #strong[Os preços] são normalizados (sem unidade monetária) e só existem para esse subconjunto.
  - #strong[O Google Trends] é um índice relativo de 0 a 100 em cada termo. Não é comparável entre termos, tem o valor −1 para ausência de série e termina em 16/12/2019.

#strong[Sobreposição entre talões e relatório.] As duas fontes de vendas medem fenómenos sobrepostos, mas diferentes. Nas mesmas semanas e pares do relatório, as unidades dos talões correspondem a #strong[82,6%] das unidades reportadas (1 323 817 em 1 602 091, valor calculado no #emph[data warehouse]). Por isso, o modelo de dados nunca as soma (#ref(<sec-5-7>)).

Não existem fontes semiestruturadas nem não estruturadas. Esta limitação é discutida no #ref(<cap-9>).

#strong[Integridade das fontes.] Os ficheiros originais são #strong[preservados sem alterações] e lidos a partir da sua pasta (D5). Antes de cada leitura, o SHA-256 de cada ficheiro é comparado com um manifesto (`data/sources/manifesto_sha256.csv`); se não coincidir, a leitura é recusada.

Os ficheiros não são duplicados no projeto, com #strong[uma exceção controlada]: a cópia datada do Google Trends na zona de aterragem (`data/landing/gtrends/`, I41). Essa cópia é criada pelo processo de integração e tem o #emph[hash] no nome. Só existe uma por conteúdo e serve de registo do que foi efetivamente recebido da fonte externa. O original nunca é modificado.

Na auditoria da Fase 8 confirmou-se que os cinco #emph[hashes] são iguais no ambiente de desenvolvimento e no computador do grupo.

== Sistema operacional simulado: `visuelle_origem`
<sec-5-2>
=== Papel no cenário
Para reproduzir o cenário de uma empresa com um sistema transacional, os quatro ficheiros internos foram importados para uma base relacional PostgreSQL 16, `visuelle_origem`, no esquema `origem` (D1). A importação é um processo de arranque (#emph[bootstrap]) e não faz parte do processo de integração (#ref(<cap-6>)).

A importação muda apenas a #strong[forma] dos dados, nunca o conteúdo:

- converte as colunas semanais para formato longo;
- calcula a segunda-feira de cada semana;
- converte tipos.

Os problemas de qualidade das fontes são #strong[preservados], para que o processo de integração os detete e trate, tal como na base \"suja\" da aula PL04. Alguns exemplos:

- unidades negativas no relatório;
- um desconto em falta;
- um talão duplicado;
- uma chave de reposição repetida;
- clientes com volumes anómalos.

#figure(image("../figuras/fig5_1_modelo_origem.png", width: 100%), caption: legenda[Modelo relacional de `visuelle_origem`][Mostra as 8 tabelas de negócio e as 9 chaves estrangeiras. A tabela de controlo `importacao` não tem relações e foi omitida.]) <fig-5-1>

#figure(kind: table, caption: [Tabelas da origem])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Tabela], [Chave primária], [Chaves estrangeiras], [Linhas], [Fonte],),
    table.hline(),
    [`loja`], [`loja_id`], [---], [129], [união dos 4 ficheiros],
    [`produto`], [`produto_id`], [---], [5 577 (5 355 com atributos)], [`sales.csv` + identificadores dos restantes ficheiros],
    [`cliente`], [`cliente_id`], [---], [665 285], [`customer_data.csv`],
    [`compra_cliente`], [`linha_id`], [cliente, loja, produto], [3 184 162], [`customer_data.csv`],
    [`lancamento_produto_loja`], [\(`produto_id`, `loja_id`)], [produto, loja], [106 850], [`sales.csv` + preço],
    [`venda_semanal_relatorio`], [\(`produto_id`, `loja_id`, `semana_ciclo`)], [lançamento], [1 282 200], [`sales.csv`, colunas 0--11],
    [`desconto_semanal`], [\(`produto_id`, `loja_id`, `semana_ciclo`)], [lançamento], [1 282 200], [`price_discount_series.csv`],
    [`reposicao`], [`reposicao_id`], [produto, loja], [949 766], [`restocks.csv`],
    [`importacao` (controlo)], [`ficheiro`], [---], [4], [SHA-256, tamanho e número de linhas de cada ficheiro],
  )]

] <tab-5-2>
=== Escolhas de modelação
O modelo está na terceira forma normal e reflete a estrutura das fontes:

- #strong[Relatório e descontos dependem do lançamento.] Ambos dependem do lançamento do par produto × loja (chave estrangeira composta). Existem apenas para os pares do relatório, e cada par tem exatamente 12 semanas.
- #strong[Talões e reposições ligam-se diretamente.] Referenciam `produto` e `loja`, e não o lançamento, porque cobrem pares que não constam do relatório.
- #strong[Chaves das linhas.] Os talões e as reposições não têm chave natural: existem duplicados exatos. A chave é o número da linha no ficheiro (I6), o que é determinístico e rastreável até à fonte.
- #strong[Restrições só estruturais] (I13): por exemplo, `semana_ciclo` entre 0 e 11 e `semana_iso` entre 1 e 53. As regras de negócio, como unidades não negativas, pertencem ao processo de integração. A origem tem de aceitar os dados tal como vêm.
- #strong[Rastreabilidade:] `origem.importacao` regista o #emph[hash] e o número de linhas de cada ficheiro importado (I11).

#strong[Correspondência verificada (auditoria da Fase 8):]

- as contagens, somas e datas da origem são iguais às dos ficheiros em todas as tabelas;
- os talões coincidem por produto × loja × dia (0 diferenças);
- as 9 chaves estrangeiras estão validadas.

== Separação entre o sistema operacional e o #emph[data warehouse]
<sec-5-3>
O #emph[data warehouse] `visuelle_dw` corre num #strong[segundo servidor PostgreSQL], independente da origem (portas por omissão 15434 e 15433, contentores Docker distintos). Não existe ligação direta entre as bases (`dblink`, `postgres_fdw`). O DW só recebe dados através do processo de integração em Python, que lê a origem em modo de leitura (I15).

Esta separação:

- reproduz a distinção entre sistemas OLTP e sistemas analíticos;
- impede que a análise afete o sistema operacional;
- obriga a que todas as transformações sejam explícitas e rastreáveis.

O Google Trends não passa pela origem: é lido diretamente pelo processo de integração, como uma fonte externa (D2).

== Arquitetura em camadas do #emph[data warehouse]
<sec-5-4>
O DW está organizado em cinco esquemas, cada um com uma responsabilidade (#ref(<fig-5-2>), #ref(<tab-5-3>)).

#figure(image("../figuras/fig5_2_camadas.png", width: 100%), caption: [Camadas do #emph[data warehouse] e fluxos entre elas]) <fig-5-2>

#figure(kind: table, caption: [Camadas de `visuelle_dw`])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Camada], [Função], [Conteúdo implementado], [Persistência],),
    table.hline(),
    [`raw` (aterragem)], [Cópia fiel do que foi extraído em cada execução, com `execucao_id`\; os dados mestre só ganham uma linha quando mudam (I31)], [9 tabelas: incrementos de talões, relatório, descontos, reposições e lançamentos; versões de produto, loja e marcos de lançamento; Google Trends em formato longo (com o −1 original)], [persistente (cerca de 680 MB)],
    [`stg` (preparação)], [Dados limpos, tipados e validados antes da carga], [6 tabelas (produto, loja, compras, relatório, reposições, interesse de pesquisa)], [transitória, `UNLOGGED` (I16)],
    [`dw` (apresentação)], [Modelo dimensional consultado pelas análises e pelos #emph[dashboards]], [5 dimensões, 6 factos, 7 vistas], [persistente],
    [`ml` (analítica)], [Estruturas derivadas e regeneráveis usadas pelos modelos], [`painel_par_semana` (4 521 954 linhas), `variaveis_produto_d14` (5 577), `avaliacao_deteccao` (40), `comparacao_atributo` (126), `sensibilidade_par_ativo` (9)], [regenerável],
    [`ctl` (controlo)], [Metadados operacionais do processo], [`execucao`, `watermark`, `erro`, `regra_qualidade` (Q01--Q10), `quarentena`, `quarentena_detecao`, `ficheiro_externo`, `script_sql`], [persistente],
  )]

] <tab-5-3>
A cópia do Google Trends é ainda guardada na zona de aterragem em ficheiro, `data/landing/gtrends/`, com a data e o #emph[hash] no nome (I41).

#strong[Critério de separação entre `dw` e `ml`:]

- #strong[`dw`] guarda o que é publicado e consultado: os factos, os indicadores e as previsões.
- #strong[`ml`] guarda o que é intermédio e se pode reconstruir a partir de `dw`: o painel par × semana, as variáveis dos modelos e as tabelas de avaliação.

O Metabase acede apenas a `dw` e só a 14 objetos (I68). As camadas `raw`, `stg`, `ml` e `ctl` não são visíveis para os utilizadores dos #emph[dashboards].

== Modelação dimensional
<sec-5-5>
O esquema `dw` segue a metodologia de modelação dimensional de Kimball nos seus quatro passos (Kimball & Ross, 2013).

#strong[\1. Processos.] É preciso distinguir dois tipos de processos, porque os factos que deles resultam têm natureza diferente:

- #strong[Processos representados pelas fontes], que geram eventos ou medições observadas:

  - a compra por clientes fidelizados;
  - as vendas reportadas no ciclo de lançamento;
  - a reposição de stock, que são processos operacionais da empresa;
  - o interesse de pesquisa online, uma medição externa.

  Dão origem a `fact_compra`, `fact_relatorio_vendas`, `fact_reposicao` e `fact_interesse_pesquisa`.

- #strong[Processos analíticos do próprio sistema]:

  - o cálculo de indicadores de tendência;
  - a produção e avaliação de previsões.

  Não são transações da Nuna Lie: são #strong[resultados derivados], calculados a partir dos factos observados (#ref(<cap-7>)). Ficam em `fact_tendencia_atributo` e `fact_previsao`, dentro do mesmo modelo dimensional, para poderem ser consultados com as mesmas dimensões e ligados à execução que os produziu.

#strong[\2. Grão.] O grão de cada facto é o mais fino que a fonte permite, salvo quando a granularidade é a do próprio processo analítico (#ref(<tab-5-6>)). As compras ficam ao nível da linha de talão (D8).

#strong[\3. Dimensões.]

- #strong[Dimensões conformadas], partilhadas por todos os factos que as usam: data, produto, atributo, loja e modelo.
- #strong[Membros especiais] em vez de chaves nulas (I20):
  - −1 \"desconhecido\", para os 222 produtos sem atributos;
  - −2 \"não aplicável\", nas previsões em que não há produto ou atributo.

#strong[\4. Factos e medidas.] As medidas têm nomes inequívocos, que identificam a fonte (I35). Os indicadores de qualidade ficam no facto como sinalizadores, em vez de os registos serem eliminados (#ref(<cap-6>)).

#figure(image("../figuras/fig5_3_modelo_dimensional.png", width: 100%), caption: legenda[Modelo dimensional de `visuelle_dw` (5 dimensões e 6 factos)][Representa as 23 chaves estrangeiras entre tabelas do esquema `dw`:]) <fig-5-3>

- os quatro papéis de `dim_data` em `fact_previsao` aparecem numa só ligação;
- as 6 ligações dos factos a `ctl.execucao` (linhagem) estão omitidas;
- cada tabela mostra apenas as colunas principais (a lista completa está no #ref(<anexo-a>)).

#figure(kind: table, caption: [Matriz de barramento (dimensões × factos)])[

#align(center)[#table(
    columns: 7,
    align: (left,left,left,left,left,left,left,),
    table.header([Facto], [`dim_data`], [`dim_produto`], [`dim_atributo`], [`dim_loja`], [`dim_modelo`], [Dimensões degeneradas],),
    table.hline(),
    [`fact_compra`], [● (dia)], [●], [\(via produto)], [●], [---], [`linha_id`, `cliente_id`],
    [`fact_relatorio_vendas`], [● (semana)], [●], [\(via produto)], [●], [---], [`semana_ciclo`],
    [`fact_reposicao`], [● (semana)], [●], [\(via produto)], [●], [---], [---],
    [`fact_interesse_pesquisa`], [● (semana)], [---], [●], [---], [---], [---],
    [`fact_tendencia_atributo`], [● (semana)], [---], [●], [---], [---], [---],
    [`fact_previsao`], [● (4 papéis)], [●], [●], [---], [●], [`horizonte_semanas`, `medida`],
  )]

] <tab-5-4>
== As dimensões
<sec-5-6>
#figure(kind: table, caption: [Dimensões])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Dimensão], [Linhas], [Chave], [Conteúdo], [Observações],),
    table.hline(),
    [`dim_data`], [2 922], [`data_key` (AAAAMMDD)], [dia de 2015-01-01 a 2022-12-31; semana e ano ISO; segunda-feira da semana; mês, trimestre; 96 feriados nacionais (12 por ano); saldos; período extraordinário], [Uma só dimensão de tempo. Os factos semanais referenciam a segunda-feira (I19). O intervalo cobre o Google Trends (2015) e as reposições até 2022],
    [`dim_produto`], [5 577 + 2], [`produto_key`], [estação (tipo e ano); categoria, cor e tecido; `atributos_conhecidos`\; data de lançamento de referência e a sua origem], [SCD tipo 1 (atributos estáticos). #strong[Sem preço nem agregados de vendas] (I21)],
    [`dim_atributo`], [96 + 2], [`atributo_key`], [27 categorias, 10 cores, 59 tecidos; termo de pesquisa (correspondência 1:1 com o Google Trends); termo ambíguo (8); série disponível (93); qualidade da série], [Também é a tabela de correspondência atributo → termo (padrão da PL04)],
    [`dim_loja`], [129], [`loja_key`], [identificador], [As fontes não trazem atributos de loja (região, tipo)],
    [`dim_modelo`], [26], [`modelo_key`], [código, nível (produto, categoria, cor, tecido), família (ingénuo, ETS, regressão, #emph[gradient boosting]), alvo, variáveis, uso de Google Trends e de talões], [Catálogo único, definido em código (I24): 5 modelos ao nível do produto e 7 por cada tipo de atributo],
  )]

] <tab-5-5>
=== Particularidades das dimensões
#strong[A data de lançamento é uma aproximação.] O ficheiro do relatório tem uma data de lançamento (`release_date`), mas só para os pares do subconjunto selecionado. Por isso, essa data não entra no DW (regra C1, #ref(<cap-7>)). Em vez dela usa-se `data_lancamento_ref`:

- é a primeira reposição observada + 7 dias, para 5 346 produtos; para os 231 sem reposições, que incluem os 222 sem atributos, é a primeira compra;
- calcula-se apenas com dados anteriores à data de referência (I22, I52).

#strong[A dimensão atributo desempenha três papéis.] `dim_produto` referencia `dim_atributo` três vezes: categoria, cor e tecido. Isto é um #emph[outrigger], um pequeno floco de neve deliberado. A mesma dimensão é também usada diretamente pelos factos agregados por atributo (interesse de pesquisa, tendência, previsão), o que assegura que \"categoria · #emph[long dress]\" tem o mesmo significado em todos os factos.

#strong[Anotações só descritivas.] `periodo_extraordinario` (por exemplo, o confinamento de março de 2020) e `qualidade_gt` são anotações calculadas #emph[a posteriori] ou sobre a série completa. São só descritivas e nunca são usadas como variáveis de modelos (I23).

#strong[O cliente não tem dimensão própria.] As fontes não têm atributos de cliente, apenas um identificador. Uma dimensão com 665 mil linhas sem atributos nada acrescentaria. O identificador fica no facto como dimensão degenerada.

#strong[Privacidade.] Esse identificador é um #strong[pseudónimo] e não uma anonimização completa: permite ligar todas as compras do mesmo cliente. Por isso:

- `fact_compra` não está acessível ao Metabase;
- os #emph[dashboards] mostram apenas agregados.

As implicações legais são discutidas no #ref(<cap-2>).

== Os factos
<sec-5-7>
#figure(kind: table, caption: [Factos: tipo, grão e medidas])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Facto], [Tipo (Kimball)], [Grão], [Medidas principais], [Sinalizadores e outros], [Linhas (ref. 2020-02-24)],),
    table.hline(),
    [`fact_compra`], [transacional], [linha de talão], [`unidades_fidelizadas`], [`cliente_anomalo`, `cliente_desconhecido`, `fora_periodo`\; `data_hora`], [3 150 684],
    [`fact_relatorio_vendas`], [instantâneo periódico], [par produto × loja × semana do ciclo (0--11)], [`unidades_reportadas`, `unidades_reportadas_validas` (negativos a 0)], [`unidades_negativas`, `desconto`, `desconto_em_falta`, `preco_normalizado`], [1 280 416],
    [`fact_reposicao`], [transacional agregado à semana], [produto × loja × semana ISO], [`unidades_repostas`], [`n_linhas_origem`, `chave_duplicada`, `fora_periodo`], [939 678],
    [`fact_interesse_pesquisa`], [instantâneo periódico], [atributo × semana], [`indice_interesse` (0--100, relativo)], [`valor_em_falta` (−1 da fonte)], [21 120],
    [`fact_tendencia_atributo`], [derivado (instantâneo periódico)], [atributo × semana], [pares ativos, unidades nos pares ativos, intensidade, crescimento homólogo, #emph[momentum], aceleração, #emph[z]-score], [`cobertura_suficiente`, `alerta`\; `interesse_homologo_gt` (descritivo)], [13 685],
    [`fact_previsao`], [derivado], [modelo × (produto #strong[ou] atributo) × data de origem × início do alvo], [`valor_previsto`, `valor_real`, `percentil_previsto`], [`classe_alerta`, `horizonte_semanas`, `medida`\; datas de corte do treino e de fim do alvo], [9 435 (produto) + 47 446 (atributo)],
  )]

] <tab-5-6>
Todos os factos guardam o `execucao_id` da carga que escreveu cada linha. Isto dá linhagem até ao registo de `ctl.execucao`, e uma linha só é reescrita quando algum valor muda (I36).

=== Talões e relatório de vendas: duas fontes que nunca se somam
As duas fontes de vendas ficam em #strong[factos separados, com medidas de nomes distintos]:

- `unidades_fidelizadas` em `fact_compra`\;
- `unidades_reportadas` e `unidades_reportadas_validas` em `fact_relatorio_vendas`.

Não existe uma medida genérica \"unidades\", nem nenhuma vista que combine as duas (I35). Um teste automático verifica que nenhuma vista do esquema `dw` lê as duas tabelas ou as duas medidas em simultâneo.

Esta separação justifica-se por três razões:

+ as fontes sobrepõem-se (#ref(<sec-5-1>)), pelo que somá-las contaria vendas em duplicado;
+ o relatório é um subconjunto selecionado, possivelmente em função das vendas;
+ os talões têm uma cobertura #strong[mais ampla] do que o relatório: todos os pares e todo o período, e não apenas as 12 semanas dos pares selecionados. No entanto, representam #strong[apenas os clientes fidelizados] e não a totalidade das vendas da empresa.

Por isso, #strong[todos os indicadores e modelos usam apenas os talões] (#ref(<cap-7>)). O relatório fica disponível para fins descritivos e de reconciliação.

O preço normalizado e o desconto ficam em `fact_relatorio_vendas`, porque só existem para esse subconjunto. Não constam de `dim_produto` e não são usados como variáveis (I21, I53).

=== Previsões por produto e por atributo no mesmo facto
`fact_previsao` guarda os dois níveis de previsão do sistema (C3):

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Nível], [Chaves], [Medida], [Horizonte],),
    table.hline(),
    [Produto (deteção precoce)], [`atributo_key = −2`], [`unidades_fidelizadas` entre o 14.º e o 83.º dia], [10 semanas],
    [Categoria, cor ou tecido], [`produto_key = −2`], [`log_intensidade` da semana-alvo], [1, 4 ou 8 semanas],
  )]

Uma restrição `CHECK` garante que exatamente uma das duas chaves é \"não aplicável\". `dim_modelo.nivel` identifica o nível, e as vistas de avaliação nunca misturam os dois níveis.

`dim_data` desempenha quatro papéis neste facto: data de origem, corte do treino, início do alvo e fim do alvo. Assim, a disponibilidade da informação em cada previsão fica explícita no próprio facto.

A alternativa, dois factos de previsão, foi rejeitada. Ambos registam o mesmo processo (comparar previsto com observado), e as métricas são calculadas pela mesma vista, `vw_avaliacao_modelo`.

=== Vistas
O esquema `dw` contém sete vistas, sem tabelas de agregados redundantes:

- #strong[`vw_avaliacao_modelo`:] métricas de avaliação por nível.
- #strong[Seis vistas para os #emph[dashboards]:]
  - talões e relatório semanais por atributo, em #strong[vistas separadas]\;
  - comparação de modelos com o rótulo de validade;
  - qualidade dos dados agregada.

As vistas de qualidade leem o esquema `ctl` com os privilégios do dono e devolvem apenas contagens. Assim, o utilizador dos #emph[dashboards] não acede aos registos de quarentena.

== Principais decisões de modelação
<sec-5-8>
#figure(kind: table, caption: [Decisões de modelação e justificação])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Decisão], [Justificação], [Ref.],),
    table.hline(),
    [Sistema operacional simulado numa base relacional própria, separada do DW], [Reproduz o cenário OLTP → DW; a análise não afeta a origem; integração explícita], [D1, I15],
    [Origem com os problemas de qualidade preservados], [O tratamento pertence ao processo de integração e fica rastreado em quarentena], [I13],
    [Cinco camadas (`raw`, `stg`, `dw`, `ml`, `ctl`) persistentes ou transitórias conforme a função], [Rastreabilidade, reprocessamento e separação entre dados publicados e intermédios], [I16, I31],
    [Compras ao nível da linha de talão], [Preserva o detalhe e permite qualquer agregação posterior], [D8],
    [Uma única dimensão de tempo diária; factos semanais na segunda-feira], [Evita uma `dim_semana` redundante; as semanas ISO estão na própria `dim_data`], [I19],
    [Membros −1/−2 em vez de chaves nulas, só onde necessários], [Integridade referencial completa; valores inválidos noutras dimensões vão para quarentena], [I20],
    [Dimensões sem preço, agregados, `release_date` ou pertença ao relatório], [Estes atributos dependem do subconjunto selecionado ou de dados futuros (regra C1)], [I21, I22],
    [Talões e relatório em factos separados, com medidas de nomes distintos], [Fontes sobrepostas e com cobertura diferente: nunca se somam], [I35],
    [Previsões por produto e por atributo num único facto, com o nível explícito], [Mesmo processo analítico; métricas sempre separadas por nível], [C3, I59],
    [Painel par × semana e variáveis dos modelos em `ml`, e não em `dw`], [Estruturas intermédias e regeneráveis; os factos publicados ficam em `dw`], [I49],
    [Linhagem por `execucao_id` em todos os factos], [Cada linha é rastreável até à carga que a produziu], [I36],
  )]

] <tab-5-7>
#strong[Diferenças face ao desenho inicial.] A proposta inicial previa 10 factos e uma dimensão de semana. No plano de implementação, as estruturas intermédias passaram para `ml`, os alertas foram integrados em `fact_previsao` e a avaliação tornou-se uma vista. Só o modelo implementado é descrito neste relatório.

== Verificação do modelo
<sec-5-9>
A correção dos sistemas de dados foi verificada de três formas:

#strong[\1. Testes de aceitação por fase.] Verificam a estrutura (chaves primárias e estrangeiras, índices, camadas), as contagens e as quantidades face à origem, os membros especiais, a ausência de colunas proibidas nas dimensões e a separação entre as bases.

#strong[\2. Auditoria técnica global (Fase 8), com reconciliação independente da implementação:]

- Os ficheiros coincidem com a origem.
- A origem coincide com o DW. Os talões coincidem #strong[linha a linha] (3 150 684 linhas, 0 diferenças).
- A única diferença é um talão duplicado rejeitado, e as restantes estão explicadas pelas regras de qualidade.
- Todas as tabelas têm chave primária e não há chaves estrangeiras por validar.

#strong[\3. Comparação entre ambientes.] Comparou-se o DW do computador do grupo com o do ambiente de desenvolvimento, através de contagens e somas obtidas pelo Metabase. São iguais.

#strong[Volumes finais (referência 2020-02-24):]

- `visuelle_origem`: 9 tabelas, 863 MB.
- `visuelle_dw`: 39 tabelas e 7 vistas, 1,8 GB. O maior facto é `fact_compra`, com 3,15 M linhas.

O dicionário de dados completo fica no #ref(<anexo-a>).
