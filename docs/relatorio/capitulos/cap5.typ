// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap5_sistemas_de_dados.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Atualizado a 2026-12-11 para o sistema entregue e a execução final de 2026-12-10 (Bloco 4).
#import "../zaza.typ": *

= Sistemas de Dados
<cap-5>
Este capítulo caracteriza os sistemas de dados que suportam a integração, a visualização e a análise:

- as fontes, a sua heterogeneidade e a sua classificação pelo modelo de dados (#ref(<sec-5-1>));
- o sistema operacional simulado `visuelle_origem` (#ref(<sec-5-2>));
- a base documental das reviews, em MongoDB (#ref(<sec-5-mongodb>));
- a separação entre estes sistemas e o #emph[data warehouse] (#ref(<sec-5-3>));
- a organização do #emph[data warehouse] em camadas (#ref(<sec-5-4>));
- o seu modelo dimensional (#ref(<sec-5-5>, supplement: [secções]) a #ref(<sec-5-7>, supplement: none)).

O capítulo termina com as decisões de modelação, cada uma com o requisito que a justifica e as alternativas rejeitadas, e com a forma como a correção do modelo foi verificada (#ref(<sec-5-8>) e #ref(<sec-5-9>)). As alternativas completas estão nos registos de decisão de arquitetura (ADR, em `docs/decisoes/`), citados pelo número.

O processo de integração que povoa estes sistemas é descrito no #ref(<cap-6>). Os indicadores e modelos analíticos, que usam as tabelas aqui apresentadas, são descritos no #ref(<cap-7>).

== Fontes de dados e heterogeneidade
<sec-5-1>
=== Origem e natureza das fontes
O sistema usa sete ficheiros de duas origens públicas:

- #strong[cinco ficheiros do Visuelle 2.0] (Skenderi et al., 2022), com dados reais da retalhista italiana de moda Nuna Lie. Neste trabalho, esses dados fazem de dados da ZAZA, a empresa idealizada do caso (#ref(<cap-1>)). Não houve contacto com a Nuna Lie: os processos e os perfis de utilização descritos ao longo do relatório são inferidos a partir dos dados;
- #strong[dois ficheiros do Amazon Reviews 2023], categoria Amazon_Fashion (Hou et al., 2024): as reviews de clientes da Amazon e os metadados dos produtos revistos.

Os restantes ficheiros do Visuelle 2.0 ficaram fora do âmbito: as imagens dos produtos (D9; decisão D-01b, fechada como «não fazer») e as partições de treino e teste do #emph[benchmark] publicado (`stfore_train.csv`, `stfore_test.csv`\; D8), que derivam do subconjunto selecionado.

Quatro ficheiros do Visuelle 2.0 representam o sistema operacional da ZAZA:

- talões de clientes fidelizados;
- relatório de vendas;
- preços e descontos;
- reposições.

Os outros três são fontes externas, de natureza distinta, como pede o enunciado: o interesse de pesquisa no Google Trends, que é estruturado, e as reviews da Amazon com os metadados dos produtos, que são semiestruturados.

#figure(kind: table, caption: [Fontes de dados])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Ficheiro], [Papel no cenário], [Grão original], [Formato], [Volume], [Período],),
    table.hline(),
    [`customer_data.csv`], [Talões de clientes com cartão de fidelização], [linha de talão (cliente, loja, produto, data e hora)], [CSV longo], [3~184~162 linhas; 3~232~399 unidades; 665~285 clientes], [01/12/2016 -- 24/06/2021],
    [`sales.csv`], [Relatório de vendas das 12 semanas após o lançamento], [par produto × loja, 12 colunas semanais], [CSV largo], [106~850 pares (1~282~200 semanas)], [lançamentos de 28/11/2016 a 30/12/2019],
    [`price_discount_series.csv`], [Preço normalizado e desconto semanal dos mesmos pares], [par produto × loja, 12 colunas semanais], [CSV largo], [106~850 pares], [idem],
    [`restocks.csv`], [Reposições semanais de todos os pares abastecidos], [produto × loja × semana ISO], [CSV longo], [949~766 linhas; 4~943~230 unidades; 379~562 pares], [28/11/2016 -- 14/02/2022],
    [`vis2_gtrends_data.csv`], [Interesse de pesquisa (fonte externa)], [semana × termo, 96 colunas de termos], [CSV largo], [220 semanas × 96 termos], [05/10/2015 -- 16/12/2019],
    [`Amazon_Fashion.jsonl.gz` \ `meta_Amazon_Fashion.jsonl.gz`], [Opinião online de clientes sobre produtos de moda (fonte externa)], [review (utilizador × produto × instante); produto nos metadados], [JSON Lines (um documento por linha)], [2~500~939 reviews lidas; 1~276~674 na janela, de 448~080 produtos], [carregada só a janela de 31/10/2016 a 23/02/2020; o ficheiro cobre um período mais longo],
  )]

] <tab-5-1>
=== Classificação pelo modelo de dados
As fontes classificam-se pelo #strong[modelo de dados], e não pelo formato do ficheiro nem pela qualidade dos valores (proposta P-02, aprovada pelo grupo). Com este critério, o projeto tem fontes dos três tipos que o enunciado refere (#ref(<tab-5-classificacao>)).

#figure(kind: table, caption: [Classificação das fontes pelo modelo de dados])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Tipo], [Critério], [Fontes do projeto],),
    table.hline(),
    [Estruturado], [esquema fixo, definido à parte dos dados; todos os registos com os mesmos campos e valores simples; cabe diretamente em linhas e colunas], [os quatro CSV internos do Visuelle 2.0; o Google Trends],
    [Semiestruturado], [o esquema viaja com os dados: registos com campos diferentes ou opcionais, listas e objetos aninhados; esquema definido na leitura], [reviews e metadados de produto da Amazon (JSON Lines)],
    [Não estruturado], [sem campos; o significado tem de ser extraído], [texto livre das reviews e dos produtos da Amazon. O texto dos produtos é processado por pesquisa de termos (#ref(<sec-6-reviews>)); o das reviews fica guardado mas não é analisado. As imagens dos produtos não foram integradas],
  )]

] <tab-5-classificacao>
Duas ressalvas sustentam esta classificação:

- #strong[Variedade não é veracidade.] Valores impossíveis, como as unidades negativas ou os duplicados, são um problema de qualidade, tratado pelas regras Q01 a Q13 (#ref(<sec-6-4>)). Não mudam a forma dos dados.
- #strong[O CSV não impõe tipos.] Tudo é texto até ser lido, por isso os tipos validam-se na leitura: na importação para a origem (`validar_pressupostos`) e, no Google Trends, na extração do ETL. Um tipo inválido faz falhar a importação inteira, ou a carga do Google Trends; não há quarentena por tipo.

=== Heterogeneidade
Além da forma, a heterogeneidade está em quatro dimensões, que condicionam o modelo:

#block(breakable: false)[
+ #strong[Origem e canal:]
  - quatro ficheiros são dados internos de sistemas transacionais e de reporte;
  - o Google Trends é um índice externo, publicado por um terceiro e com outra semântica;
  - as reviews vêm de outro retalhista e de outro mercado (Estados Unidos) e chegam como documentos.
]
2. #strong[Grão:]
  - linha de talão com data e hora (talões);
  - semana do ciclo de vida de um par (relatório, descontos);
  - semana ISO (reposições);
  - semana × termo de pesquisa (Google Trends);
  - review individual, com data e hora em UTC (reviews).
+ #strong[Forma:] três ficheiros estão em formato largo (12 semanas, ou 96 termos, em colunas), dois em formato longo e dois em documentos JSON com campos variáveis e aninhados.
+ #strong[Semântica e cobertura] (a diferença mais relevante para a análise):
  - #strong[Os talões] registam só as compras de clientes com cartão. Não são o total de vendas da empresa.
  - #strong[O relatório de vendas] abrange apenas 106~850 dos cerca de 379 mil pares produto × loja abastecidos (cerca de 28%). É um #strong[subconjunto selecionado]: a seleção pode depender do próprio desempenho de vendas.
  - #strong[Os preços] são normalizados (sem unidade monetária) e só existem para esse subconjunto.
  - #strong[O Google Trends] é um índice relativo de 0 a 100 em cada termo. Não é comparável entre termos, tem o valor −1 para ausência de série e termina em 16/12/2019. Cada termo está normalizado ao máximo da janela descarregada (2015 a 2019), por isso o valor de uma semana de 2017 já depende do máximo do termo, que pode estar em 2019. O #emph[data warehouse] guarda o índice tal como veio, e só as variáveis do produto que o usam são reescaladas, em cada origem de previsão, ao máximo das semanas já terminadas (ADR-0021; #ref(<cap-7>)).
  - #strong[As reviews] são de clientes da Amazon, não da ZAZA: medem a opinião online sobre um atributo (categoria, cor ou tecido), não a procura da empresa. A ligação ao catálogo faz-se só por atributo, através do texto do produto. É um #strong[pressuposto documentado] (ADR-0019), e as reviews usam-se como sinal relativo (variação no tempo), nunca em totais.

#strong[Sobreposição entre talões e relatório.] As duas fontes de vendas medem fenómenos sobrepostos, mas diferentes. Nas mesmas semanas e pares do relatório, as unidades dos talões, sem os três clientes anómalos (Q05), correspondem a #strong[82,6%] das unidades reportadas válidas (1~323~817 em 1~602~091, valor calculado no #emph[data warehouse]\; 84,4% com todos os talões). Por isso, o modelo de dados nunca as soma (#ref(<sec-5-7>)).

#strong[Integridade das fontes (RC3).] Os ficheiros originais são #strong[preservados sem alterações] e lidos a partir da sua pasta (D5). Antes de cada leitura, o SHA-256 de cada ficheiro é comparado com um manifesto: `data/sources/manifesto_sha256.csv` para o Visuelle 2.0 e `data/sources/manifesto_reviews_sha256.csv` para as reviews. Se não coincidir, a leitura é recusada. O processo de integração só aceita uma carga do MongoDB cujos SHA-256 coincidam com o manifesto.

Os ficheiros não são duplicados no projeto, com #strong[uma exceção controlada]: a cópia datada do Google Trends na zona de aterragem (`data/landing/gtrends/`, I41). Essa cópia é criada pelo processo de integração e tem o #emph[hash] no nome. Só existe uma por conteúdo e serve de registo do que foi efetivamente recebido da fonte externa. O original nunca é modificado. As reviews não precisam desta cópia: o MongoDB guarda os documentos tal como chegaram (#ref(<sec-5-mongodb>)).

Na auditoria da Fase 8 confirmou-se que os cinco #emph[hashes] do Visuelle 2.0 são iguais no ambiente de desenvolvimento e no computador do grupo.

== Sistema operacional simulado: `visuelle_origem`
<sec-5-2>
=== Papel no cenário
Para reproduzir o cenário de uma empresa com um sistema transacional, os quatro ficheiros internos foram importados para uma base relacional PostgreSQL 16, `visuelle_origem`, no esquema `origem` (D1). A importação é um processo de arranque (#emph[bootstrap]) e não faz parte do processo de integração (#ref(<cap-6>)).

A importação muda apenas a #strong[forma] dos dados, nunca o conteúdo:

- converte as colunas semanais para formato longo;
- calcula a segunda-feira de cada semana;
- converte tipos.

Os problemas de qualidade das fontes são #strong[preservados], para que o processo de integração os detete e trate, tal como na base «suja» da aula PL04. Alguns exemplos:

- unidades negativas no relatório;
- um desconto em falta;
- um talão duplicado;
- uma chave de reposição repetida;
- clientes com volumes anómalos.

#figure(image("../figuras/fig5_1_modelo_origem.png", width: 100%), caption: legenda(sep: [. ])[Modelo relacional de `visuelle_origem`][Mostra as 8 tabelas de negócio e as 9 chaves estrangeiras. A tabela de controlo `importacao` não tem relações e foi omitida.]) <fig-5-1>

#figure(kind: table, caption: [Tabelas da origem])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Tabela], [Chave primária], [Chaves estrangeiras], [Linhas], [Fonte],),
    table.hline(),
    [`loja`], [`loja_id`], [---], [129], [união dos 4 ficheiros],
    [`produto`], [`produto_id`], [---], [5~577 (5~355 com atributos)], [`sales.csv` + identificadores dos restantes ficheiros],
    [`cliente`], [`cliente_id`], [---], [665~285], [`customer_data.csv`],
    [`compra_cliente`], [`linha_id`], [cliente, loja, produto], [3~184~162], [`customer_data.csv`],
    [`lancamento_produto_loja`], [\(`produto_id`, `loja_id`)], [produto, loja], [106~850], [`sales.csv` + preço],
    [`venda_semanal_relatorio`], [\(`produto_id`, `loja_id`, `semana_ciclo`)], [lançamento], [1~282~200], [`sales.csv`, colunas 0--11],
    [`desconto_semanal`], [\(`produto_id`, `loja_id`, `semana_ciclo`)], [lançamento], [1~282~200], [`price_discount_series.csv`],
    [`reposicao`], [`reposicao_id`], [produto, loja], [949~766], [`restocks.csv`],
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

== Base documental das reviews: MongoDB
<sec-5-mongodb>
=== Porque é uma fonte semiestruturada
Cada linha dos ficheiros da Amazon é um documento JSON que traz o seu próprio esquema. Os documentos de produto não têm todos os mesmos campos:

- `details` é um dicionário com chaves que mudam de produto para produto (o material, por exemplo, só aparece em 0,7% dos produtos de vestuário);
- `categories` e `features` são listas de comprimento variável;
- o título, as características e o texto da review são texto livre.

Achatar estes documentos numa tabela à entrada obrigaria a escolher já as colunas e a perder o resto. Por isso, guardam-se numa base documental, que aceita cada registo tal como chega e define o esquema só na leitura.

=== Porque MongoDB
A escolha está registada no ADR-0019 e responde a três necessidades:

+ guardar os documentos sem os achatar, com os campos aninhados e as listas consultáveis;
+ servir a extração com índices (por produto e por data) e com o #emph[pipeline] de agregação, que filtra, junta as reviews aos produtos e projeta só os campos necessários;
+ acrescentar à arquitetura um tipo de sistema de dados adequado a documentos, como pede o entregável 5.

As alternativas foram:

- #strong[JSONB no PostgreSQL do DW:] era a opção mais simples de operar e funcionaria para este volume, sem serviço novo e com uma só linguagem de consulta. Foi rejeitada porque a arquitetura continuaria com um só tipo de base de dados. A diversidade de sistemas pedida pelo entregável 5 pesou mais do que o custo de mais um serviço.
- #strong[Ler os ficheiros JSON Lines diretamente no ETL:] os documentos nunca ficariam num sistema consultável, e cada execução teria de reler os dois ficheiros, cerca de 517 MB comprimidos.
- #strong[Não fazer:] os semiestruturados ficariam em falta face ao enunciado.

O custo de mais um serviço foi limitado por desenho (#ref(<tab-5-mongodb>)): cache de 0,5 GB, porta só local (RO6), versão fixa e carga idempotente. A esta escala, o PostgreSQL também chegaria; a escolha é sobre o tipo de sistema adequado à forma dos dados, e a escalabilidade horizontal do MongoDB fica descrita, não demonstrada (um só nó, sem réplicas).

#figure(kind: table, caption: [Desenho da base documental `reviews_amazon`])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Aspeto], [Decisão e porquê],),
    table.hline(),
    [Coleções], [`reviews`, uma review por documento; `produtos`, um produto por documento, só os que têm reviews na janela; `cargas`, um documento por carga, com as contagens, os SHA-256 dos ficheiros e a duração],
    [Chaves], [`_id` determinístico: `user_id|parent_asin|timestamp` nas reviews e `parent_asin` nos produtos. Uma linha repetida no ficheiro fica uma vez, com `_ocorrencias` = número de cópias (regra Q11). Repetir a carga não duplica nada (RO2)],
    [Índices], [`timestamp` e `parent_asin` na coleção `reviews`: a extração filtra por semanas com o índice `timestamp` e junta as reviews aos produtos pelo `_id` da coleção `produtos`\; o índice `parent_asin` serve consultas por produto e não é usado pela extração do ETL],
    [Carga (#emph[bootstrap])], [`src/bootstrap/importar_reviews.py`: verifica o manifesto; para se um pressuposto falhar (JSON inválido, campo obrigatório em falta, chave repetida com conteúdo diferente; 0 casos medidos); filtra a janela antes de carregar; insere em lote numa base vazia e só depois cria os índices; nas cargas seguintes, escreve com #emph[upsert] e `$setOnInsert`, sem alterar o que já existe],
    [Janela], [31/10/2016 a 23/02/2020, 173 semanas completas em UTC, alinhadas às segundas-feiras: só este período é comparável com as vendas],
    [Acesso], [`reviews_carga` (escrita), usado só pelo carregador; `reviews_leitura` (só leitura), usado pelo ETL e pelo verificador (RO3)],
    [Serviço], [imagem `mongo:8.0.34`; cache do WiredTiger limitada a 0,5 GB; porta 17017 publicada só em `127.0.0.1` (RO6); volume próprio; credenciais no `.env` (o Compose e o código têm valores de exemplo por omissão, só para desenvolvimento local, e o sistema avisa quando estão em uso)],
    [Volume], [1~276~674 reviews e 448~080 produtos; 890 MB em disco (medido a 09/11/2026)],
  )]

] <tab-5-mongodb>
O #emph[data warehouse] continua relacional. O ETL extrai do MongoDB só a projeção de que precisa e carrega um facto atributo × semana (#ref(<sec-6-reviews>)). O Metabase não lê o MongoDB. Como não há transações entre o MongoDB e o PostgreSQL, a consistência entre os dois apoia-se na idempotência das duas cargas: repeti-las dá o mesmo resultado.

== Separação entre os sistemas operacionais e o #emph[data warehouse]
<sec-5-3>
O #emph[data warehouse] `visuelle_dw` corre num #strong[servidor PostgreSQL próprio], independente da origem e do MongoDB (portas por omissão 15433 para o DW, 15434 para a origem e 17017 para o MongoDB, em contentores Docker distintos). Não existe ligação direta entre as bases (`dblink`, `postgres_fdw`). O DW só recebe dados através do processo de integração em Python, que lê a origem em transações só de leitura e o MongoDB com um utilizador só de leitura (I15, RO3).

Esta separação:

- reproduz a distinção entre sistemas OLTP e sistemas analíticos;
- impede que a análise afete os sistemas operacionais;
- obriga a que todas as transformações sejam explícitas e rastreáveis.

As alternativas registadas no ADR-0001 eram um só PostgreSQL com os esquemas `origem` e `dw` e as transformações em SQL (ELT), mais simples e com menos memória, e carregar os CSV diretamente no DW. A primeira mistura o sistema operacional com o analítico, e a extração deixa de ser um passo real; a segunda não tem extração incremental nem watermark para mostrar. Aceitou-se mais espaço em disco e mais configuração para poder demonstrar a extração de um sistema operacional para um sistema analítico.

O Google Trends não passa pela origem: é lido diretamente pelo processo de integração, como uma fonte externa (D2). As reviews passam pelo MongoDB, que guarda os documentos completos (#ref(<sec-5-mongodb>)).

== Arquitetura em camadas do #emph[data warehouse]
<sec-5-4>
O DW está organizado em cinco esquemas, cada um com uma responsabilidade (#ref(<fig-5-2>), #ref(<tab-5-3>)).

#figure(image("../figuras/fig5_2_camadas.svg", width: 100%), caption: legenda(sep: [. ])[Sistemas de dados e camadas do #emph[data warehouse]][A verde, a fonte semiestruturada e a base documental acrescentadas na Fase 9. As setas entre `ml` e `dw` representam a leitura dos factos pela análise e a publicação dos indicadores e das previsões. O `ctl` regista as execuções de todas as camadas. Tamanhos medidos a 2026-12-11.]) <fig-5-2>

#figure(kind: table, caption: [Camadas de `visuelle_dw` (2026-12-11)])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Camada], [Função], [Conteúdo implementado], [Persistência],),
    table.hline(),
    [`raw` (aterragem)], [Cópia fiel do que foi extraído em cada execução, com `execucao_id`\; os dados mestre só ganham uma linha quando mudam (I31)], [11 tabelas: incrementos de talões, relatório, descontos e reposições; versões de produto, loja, marcos de lançamento e pares produto × loja do relatório (lançamentos); Google Trends em formato longo (com o −1 original); projeção das reviews extraídas e metadados dos produtos da Amazon, uma linha por conteúdo], [persistente (1,4 GB; cresce a cada execução)],
    [`stg` (preparação)], [Dados limpos, tipados e validados antes da carga], [8 tabelas (produto, loja, compras, relatório, reposições, interesse de pesquisa, produtos da Amazon, opinião por atributo)], [transitória, `UNLOGGED` (I16)],
    [`dw` (apresentação)], [Modelo dimensional consultado pelas análises e pelos dashboards], [5 dimensões, 7 factos, 9 vistas], [persistente],
    [`ml` (analítica)], [Estruturas derivadas e regeneráveis usadas pelos modelos e pela avaliação], [11 tabelas: `painel_par_semana` (4~521~954 linhas), `variaveis_produto_d14` (5~577), avaliação da deteção, antecedência, curva de espera e persistência dos alertas, comparações por atributo e com as reviews, sensibilidade do par ativo e robustez], [regenerável],
    [`ctl` (controlo)], [Metadados operacionais do processo], [8 tabelas: `execucao`, `watermark`, `erro`, `regra_qualidade` (Q01--Q13), `quarentena`, `quarentena_detecao`, `ficheiro_externo`, `script_sql`], [persistente],
  )]

] <tab-5-3>
A cópia do Google Trends é ainda guardada na zona de aterragem em ficheiro, `data/landing/gtrends/`, com a data e o #emph[hash] no nome (I41). Para as reviews, o MongoDB faz de zona de aterragem: guarda os documentos completos, e a `raw` só guarda a projeção extraída.

#strong[Porquê guardar cada incremento na `raw`.] Permite reconciliar o DW com o que foi extraído (RC4) e, em princípio, reprocessar sem voltar à origem; esse reprocessamento não está implementado: o ETL extrai sempre da origem, e a recarga das reviews voltou ao MongoDB. O custo é o crescimento: a `raw` passou de cerca de 680 MB, antes das reviews, para 1,4 GB, metade do DW. A recarga das reviews de 2026-12-10 acrescentou uma segunda extração (cerca de 300 MB; a tabela passou de 269 MB para 569 MB), mantida para não apagar histórico. Um prazo de conservação de 13 semanas e o tratamento dos pedidos de eliminação ficam como proposta para produção (P-03, RC8).

#strong[Critério de separação entre `dw` e `ml`:]

- #strong[`dw`] guarda o que é publicado e consultado: os factos, os indicadores e as previsões.
- #strong[`ml`] guarda o que é intermédio e se pode reconstruir a partir de `dw`: o painel par × semana, as variáveis dos modelos e as tabelas de avaliação e de robustez.

#strong[Acesso do Metabase (RC6).] O Metabase acede apenas a `dw` e só a 15 objetos (I68): quatro dimensões, três factos e as oito vistas dos dashboards. Ficam de fora os factos ao nível do talão, do relatório, da reposição e das reviews, a dimensão loja e a vista das reviews. As camadas `raw`, `stg`, `ml` e `ctl` não são visíveis para os utilizadores dos dashboards.

#strong[Evolução do esquema (RM2).] A estrutura é criada por 17 scripts SQL numerados (`database/dw/01` a `17`), aplicados por ordem por `src/bootstrap/criar_dw.py`. Num DW existente, `criar_dw --atualizar` aplica só os scripts novos e regista em `ctl.script_sql` o nome e o SHA-256 de cada um. Se um script já aplicado tiver mudado, a atualização é recusada: um script aplicado não volta a correr, e uma alteração aceite em silêncio deixaria o DW diferente do repositório sem aviso. As correções vão para um script novo: o 16, por exemplo, corrige comentários de scripts já aplicados.

== Modelação dimensional
<sec-5-5>
O esquema `dw` segue a metodologia de modelação dimensional de Kimball nos seus quatro passos (Kimball & Ross, 2013).

#strong[\1. Processos.] É preciso distinguir dois tipos de processos, porque os factos que deles resultam têm natureza diferente:

- #strong[Processos representados pelas fontes], que geram eventos ou medições observadas:

  - a compra por clientes fidelizados;
  - as vendas reportadas no ciclo de lançamento;
  - a reposição de stock, que são processos operacionais da empresa;
  - o interesse de pesquisa online e a opinião online sobre os atributos, que são medições externas.

  Dão origem a `fact_compra`, `fact_relatorio_vendas`, `fact_reposicao`, `fact_interesse_pesquisa` e `fact_opiniao_atributo`.

- #strong[Processos analíticos do próprio sistema]:

  - o cálculo de indicadores de tendência;
  - a produção e avaliação de previsões.

  Não são transações da ZAZA: são #strong[resultados derivados], calculados a partir dos factos observados (#ref(<cap-7>)). Ficam em `fact_tendencia_atributo` e `fact_previsao`, dentro do mesmo modelo dimensional, para poderem ser consultados com as mesmas dimensões e ligados à execução que os produziu.

#strong[\2. Grão.] O grão de cada facto é o mais fino que a fonte permite, salvo quando a granularidade é a do próprio processo analítico (#ref(<tab-5-6>)). As compras ficam ao nível da linha de talão (D8). As reviews são a exceção deliberada: ficam ao nível atributo × semana, porque só se ligam ao catálogo por atributo, e a review individual fica no MongoDB.

#strong[\3. Dimensões.]

- #strong[Dimensões conformadas], partilhadas por todos os factos que as usam: data, produto, atributo, loja e modelo.
- #strong[Membros especiais] em vez de chaves nulas (I20):
  - −1 «desconhecido», para os 222 produtos sem atributos;
  - −2 «não aplicável», nas previsões em que não há produto ou atributo.

#strong[\4. Factos e medidas.] As medidas têm nomes inequívocos, que identificam a fonte (I35). Os indicadores de qualidade ficam no facto como sinalizadores, em vez de os registos serem eliminados (#ref(<cap-6>)).

#figure(image("../figuras/fig5_3_modelo_dimensional.svg", width: 100%), placement: auto, caption: legenda(sep: [. ])[Modelo dimensional de `visuelle_dw` (5 dimensões e 7 factos)][Representa as 25 chaves estrangeiras entre tabelas do esquema `dw`. Cada chave liga-se à dimensão por um barramento, e os pontos marcam as ligações. Os quatro papéis de `dim_data` em `fact_previsao` aparecem numa só ligação; as 7 ligações dos factos a `ctl.execucao` (linhagem) estão omitidas. A verde, o facto das reviews (Fase 9). Cada tabela mostra apenas as colunas principais; a lista completa está no #ref(<anexo-a>).]) <fig-5-3>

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
    [`fact_opiniao_atributo`], [● (semana)], [---], [●], [---], [---], [---],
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
    [`dim_data`], [2~922], [`data_key` (AAAAMMDD)], [dia de 2015-01-01 a 2022-12-31; semana e ano ISO; segunda-feira da semana; mês, trimestre; 96 feriados nacionais (12 por ano); saldos; período extraordinário], [Uma só dimensão de tempo. Os factos semanais referenciam a segunda-feira (I19). O intervalo cobre o Google Trends, desde 2015, e as reposições até 2022],
    [`dim_produto`], [5~577 + 2], [`produto_key`], [estação (tipo e ano); categoria, cor e tecido; `atributos_conhecidos`\; data de lançamento de referência e a sua origem], [SCD tipo 1 (atributos estáticos). #strong[Sem preço nem agregados de vendas] (I21)],
    [`dim_atributo`], [96 + 2], [`atributo_key`], [27 categorias, 10 cores, 59 tecidos; termo de pesquisa (correspondência 1:1 com o Google Trends); termo ambíguo (8); série disponível (93); qualidade da série], [Também é a tabela de correspondência atributo → termo (padrão da PL04), usada no Google Trends e na pesquisa de termos no texto dos produtos da Amazon],
    [`dim_loja`], [129], [`loja_key`], [identificador], [As fontes não trazem atributos de loja (região, tipo)],
    [`dim_modelo`], [26], [`modelo_key`], [código, nível (produto, categoria, cor, tecido), família (ingénuo, ETS, regressão, #emph[gradient boosting]), alvo, variáveis, uso de Google Trends e de talões], [Catálogo único, definido em código (I24): 5 modelos ao nível do produto e 7 por cada tipo de atributo],
  )]

] <tab-5-5>
=== Particularidades das dimensões
#strong[A data de lançamento é uma aproximação.] O ficheiro do relatório tem uma data de lançamento (`release_date`), mas só para os pares do subconjunto selecionado. Por isso, essa data não entra no DW (regra C1, #ref(<cap-7>)). Em vez dela usa-se `data_lancamento_ref`:

- é a primeira reposição observada + 7 dias, para 5~346 produtos; para os 231 sem reposições, que incluem os 222 sem atributos, é a primeira compra;
- calcula-se apenas com dados anteriores à data de referência (I22, I52, RC2).

#strong[A dimensão atributo desempenha três papéis.] `dim_produto` referencia `dim_atributo` três vezes: categoria, cor e tecido. Isto é um #emph[outrigger], um pequeno floco de neve deliberado. A mesma dimensão é também usada diretamente pelos factos agregados por atributo (interesse de pesquisa, opinião online, tendência e previsão). Assim, «categoria · #emph[long dress]» tem o mesmo significado em todos os factos, e as reviews e o Google Trends ligam-se ao catálogo pelos mesmos termos.

#strong[Anotações só descritivas.] `periodo_extraordinario` (por exemplo, o confinamento de março de 2020) e `qualidade_gt` são anotações calculadas #emph[a posteriori] ou sobre a série completa. São só descritivas e nunca são usadas como variáveis de modelos (I23).

#strong[O cliente não tem dimensão própria.] As fontes não têm atributos de cliente, apenas um identificador. Uma dimensão com 665 mil linhas sem atributos nada acrescentaria. O identificador fica no facto como dimensão degenerada.

#strong[Privacidade (RC8).] Esse identificador é um #strong[pseudónimo] e não uma anonimização completa: permite ligar todas as compras do mesmo cliente. Por isso:

- `fact_compra` não está acessível ao Metabase;
- os dashboards mostram apenas agregados.

O mesmo vale para o `user_id` da Amazon, que faz parte da chave das reviews no MongoDB e em `raw.reviews_amazon`. O facto das reviews não o guarda, porque agrega por atributo e semana. As implicações legais são discutidas no #ref(<cap-2>).

== Os factos
<sec-5-7>
#figure(kind: table, caption: [Factos: tipo, grão e medidas])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Facto], [Tipo (Kimball)], [Grão], [Medidas principais], [Sinalizadores e outros], [Linhas (ref. 2020-02-24)],),
    table.hline(),
    [`fact_compra`], [transacional], [linha de talão], [`unidades_fidelizadas`], [`cliente_anomalo`, `cliente_desconhecido`, `fora_periodo`\; `data_hora`], [3~150~684],
    [`fact_relatorio_vendas`], [instantâneo periódico], [par produto × loja × semana do ciclo (0--11)], [`unidades_reportadas`, `unidades_reportadas_validas` (negativos a 0)], [`unidades_negativas`, `desconto`, `desconto_em_falta`, `preco_normalizado`], [1~280~416],
    [`fact_reposicao`], [transacional agregado à semana], [produto × loja × semana ISO], [`unidades_repostas`], [`n_linhas_origem`, `chave_duplicada`, `fora_periodo`], [939~678],
    [`fact_interesse_pesquisa`], [instantâneo periódico], [atributo × semana], [`indice_interesse` (0--100, relativo, na escala da fonte)], [`valor_em_falta` (−1 da fonte)], [21~120],
    [`fact_opiniao_atributo`], [instantâneo periódico], [atributo × semana, só as combinações com reviews], [`n_reviews`, `n_produtos`, `soma_notas`, `n_positivas`, `n_verificadas`, `n_reviews_vestuario_semana` (aditivas; `n_produtos` não entre semanas)], [taxas na vista `vw_opiniao_atributo`], [6~433],
    [`fact_tendencia_atributo`], [derivado (instantâneo periódico)], [atributo × semana], [pares ativos, unidades nos pares ativos, intensidade, crescimento homólogo, #emph[momentum], aceleração, #emph[z]-score], [`cobertura_suficiente`, `alerta`\; `interesse_homologo_gt` (descritivo)], [13~685],
    [`fact_previsao`], [derivado], [modelo × (produto #strong[ou] atributo) × data de origem × início do alvo], [`valor_previsto`, `valor_real`, `percentil_previsto`], [`classe_alerta`, `horizonte_semanas`, `medida`\; datas de corte do treino e de fim do alvo], [9~435 (produto) + 47~446 (atributo)],
  )]

] <tab-5-6>
Todos os factos guardam o `execucao_id` da carga que escreveu cada linha. Isto dá linhagem até ao registo de `ctl.execucao` (RC5), e uma linha só é reescrita quando algum valor muda (I36).

=== Talões e relatório de vendas: duas fontes que nunca se somam
As duas fontes de vendas ficam em #strong[factos separados, com medidas de nomes distintos]:

- `unidades_fidelizadas` em `fact_compra`\;
- `unidades_reportadas` e `unidades_reportadas_validas` em `fact_relatorio_vendas`.

Não existe uma medida genérica «unidades», nem nenhuma vista que combine as duas (I35, RC7). Um teste automático verifica que nenhuma vista do esquema `dw` lê as duas tabelas ou as duas medidas em simultâneo.

Esta separação justifica-se por três razões:

+ as fontes sobrepõem-se (#ref(<sec-5-1>)), pelo que somá-las contaria vendas em duplicado;
+ o relatório é um subconjunto selecionado, possivelmente em função das vendas;
+ os talões têm uma cobertura #strong[mais ampla] do que o relatório: todos os pares e todo o período, e não apenas as 12 semanas dos pares selecionados. No entanto, representam #strong[apenas os clientes fidelizados] e não a totalidade das vendas da empresa.

Por isso, #strong[todos os indicadores e modelos usam apenas os talões] (#ref(<cap-7>)). O relatório fica disponível para fins descritivos e de reconciliação. As alternativas do ADR-0007 eram usar o relatório, como o #emph[benchmark] do artigo, e combinar as duas medidas: a primeira traria a fuga de informação pela seleção, e a segunda contaria em duplicado.

O preço normalizado e o desconto ficam em `fact_relatorio_vendas`, porque só existem para esse subconjunto. Não constam de `dim_produto` e não são usados como variáveis (I21, I53).

=== Opinião online: medidas aditivas e taxas na vista
`fact_opiniao_atributo` guarda só medidas #strong[aditivas]: contagens de reviews, de produtos, de notas positivas (4 ou 5 estrelas) e de compras verificadas, a soma das notas e o total de reviews de vestuário da semana, que é o denominador da quota. A nota média, as percentagens e a quota (reviews do atributo ÷ reviews de vestuário da semana) são calculadas na vista `dw.vw_opiniao_atributo`.

O porquê: uma agregação por mês ou por período tem de somar as medidas e só depois dividir. Se as taxas estivessem no facto, como previa o desenho inicial do ADR-0019, a agregação faria médias de médias. A quota normaliza o crescimento da própria plataforma, que não tem nada a ver com a procura da ZAZA. `n_produtos` é a única medida não aditiva entre semanas, porque o mesmo produto pode ter reviews em várias.

À data de referência, o facto tem 6~433 linhas: 67 dos 88 termos não ambíguos, ao longo das 173 semanas da janela, com 605~837 correspondências review × termo. As reviews não entram nos dashboards: o seu valor preditivo foi testado e não se confirmou (#ref(<cap-7>)), e um cartão no dashboard de decisão sugeriria um uso que não têm.

=== Previsões por produto e por atributo no mesmo facto
`fact_previsao` guarda os dois níveis de previsão do sistema (C3), resumidos na #ref(<tab-5-niveis-previsao>).

#figure(kind: table, caption: [Níveis de previsão em `fact_previsao`])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Nível], [Chaves], [Medida], [Horizonte],),
    table.hline(),
    [Produto (deteção precoce)], [`atributo_key = −2`], [`unidades_fidelizadas` entre o 14.º e o 83.º dia], [10 semanas],
    [Categoria, cor ou tecido], [`produto_key = −2`], [`log_intensidade` da semana-alvo], [1, 4 ou 8 semanas],
  )]

] <tab-5-niveis-previsao>

Uma restrição `CHECK` obriga a que exatamente uma das duas chaves seja «não aplicável». `dim_modelo.nivel` identifica o nível, e as vistas de avaliação nunca misturam os dois níveis (RC7).

`dim_data` desempenha quatro papéis neste facto: data de origem, corte do treino, início do alvo e fim do alvo. Assim, a disponibilidade da informação em cada previsão fica explícita no próprio facto.

A alternativa, dois factos de previsão, foi rejeitada (ADR-0006). Daria um grão de previsão inequívoco, mas duplicaria a lógica de avaliação e os dashboards, e ambos registariam o mesmo processo (comparar previsto com observado). As métricas são calculadas pela mesma vista, `vw_avaliacao_modelo`.

=== Vistas
O esquema `dw` contém nove vistas, sem tabelas de agregados redundantes:

- #strong[`vw_avaliacao_modelo`:] métricas de avaliação por nível.
- #strong[Sete vistas para os dashboards:]
  - talões e relatório semanais por atributo, em #strong[vistas separadas]\;
  - comparação de modelos com o rótulo de validade;
  - qualidade dos dados agregada (quarentena, cargas e watermarks, em três vistas);
  - `vw_loja_semana`: talões, reposições e produtos em alerta por loja e semana, para o planeamento da reposição (RSD7; ADR-0020). Junta talões e reposições, mas nunca o relatório, e não tem identificadores de clientes. Não é materializada, porque cada consulta demora 5 a 7 s.
- #strong[`vw_opiniao_atributo`:] taxas da opinião online, fora do Metabase.

As vistas de qualidade leem o esquema `ctl` com os privilégios do dono e devolvem apenas contagens. Assim, o utilizador dos dashboards não acede aos registos de quarentena (RC6).

== Principais decisões de modelação
<sec-5-8>
A #ref(<tab-5-7>) resume as decisões de modelação, com o requisito que justifica cada uma (#ref(<cap-4>)) e as alternativas rejeitadas, tiradas dos ADR. Os identificadores D, C e I remetem para o registo histórico das decisões da implementação.

#figure(kind: table, caption: [Decisões de modelação: porquê, alternativas rejeitadas e registo])[

#align(center)[#table(
    columns: (1.25fr, 1.35fr, 1.7fr, 0.75fr),
    align: (left,left,left,left,),
    table.header([Decisão], [Porquê (requisito)], [Alternativas rejeitadas], [Registo],),
    table.hline(),
    [Sistema operacional simulado numa base relacional própria, separada do DW e sem ligação direta], [reproduz o cenário OLTP → DW; a análise não afeta a origem; integração explícita (RO3)], [um só PostgreSQL com transformações em SQL (ELT): mistura os dois sistemas; CSV diretamente no DW: sem extração incremental], [ADR-0001; D1, I15],
    [Reviews em MongoDB, entre os ficheiros e o DW], [documentos com esquema variável num sistema documental; variedade de sistemas (entregável 5)], [JSONB no PostgreSQL: mais simples, mas um só tipo de base; JSON Lines lidos pelo ETL: documentos não consultáveis], [ADR-0019],
    [Origem com os problemas de qualidade preservados], [o tratamento pertence à integração e fica rastreado em quarentena (RC1)], [limpar à entrada, em silêncio: perde-se a evidência], [ADR-0013; I13],
    [Cinco camadas num só PostgreSQL, persistentes ou transitórias conforme a função], [rastreabilidade (RC4, RC5) e reprocessamento possível, não implementado; separação entre dados publicados e intermédios], [medalhão em ficheiros Parquet com DuckDB: duas tecnologias e menos restrições; Data Vault: complexidade desproporcionada], [ADR-0002; I16, I31],
    [Compras ao nível da linha de talão], [preserva o detalhe e a reconciliação linha a linha (RC4)], [agregar a semana × produto × loja: perde a linha e a linhagem], [ADR-0006; D8],
    [Uma única dimensão de tempo diária; factos semanais na segunda-feira], [as semanas ISO ficam na própria `dim_data`], [uma `dim_semana` separada (desenho inicial): redundante], [I19],
    [Membros −1/−2 em vez de chaves nulas, só onde necessários], [integridade referencial completa; valores inválidos noutras dimensões vão para quarentena], [chaves nulas nos factos], [ADR-0006; I20],
    [Dimensões sem preço, agregados, `release_date` ou pertença ao relatório], [dependem do subconjunto selecionado ou de dados futuros (RC2)], [---], [ADR-0009; I21, I22],
    [Talões e relatório em factos separados, com medidas de nomes distintos], [fontes sobrepostas e com cobertura diferente: nunca se somam (RC7)], [usar o relatório nos modelos: fuga pela seleção; combinar as duas: dupla contagem], [ADR-0007; I35],
    [Previsões por produto e por atributo num único facto, com o nível explícito], [mesmo processo analítico; métricas sempre separadas por nível (RC7)], [dois factos de previsão: avaliação e dashboards duplicados], [ADR-0006; C3, I59],
    [Reviews num facto atributo × semana, com medidas aditivas e taxas na vista], [ligação só por atributo; agregações corretas por período], [taxas no facto (desenho inicial): médias de médias ao agregar], [ADR-0019],
    [Índice do Google Trends guardado na escala da fonte; reescala só nas variáveis do produto], [o DW reconcilia valor a valor com a fonte (RC4); as variáveis não usam a escala futura (RC2)], [descarregar de novo para cada origem: impossível de forma retroativa e reprodutível; retirar o GT dos modelos do produto: apagava a pergunta], [ADR-0021],
    [Painel par × semana e variáveis dos modelos em `ml`, e não em `dw`], [estruturas intermédias e regeneráveis; os factos publicados ficam em `dw`], [---], [I49],
    [Linhagem por `execucao_id` em todos os factos], [cada linha é rastreável até à carga que a produziu (RC5)], [---], [I36],
    [Metabase com acesso só a 15 objetos de `dw`], [acesso mínimo; sem linhas de talão nem identificadores de clientes (RC6, RC8)], [---], [ADR-0012; I68],
  )]

] <tab-5-7>
#strong[Diferenças face ao desenho inicial.] A proposta inicial previa 10 factos e uma dimensão de semana. No plano de implementação, as estruturas intermédias passaram para `ml`, os alertas foram integrados em `fact_previsao` e a avaliação tornou-se uma vista. A Fase 9 acrescentou a base documental e o facto da opinião online. Só o modelo implementado é descrito neste relatório.

== Verificação do modelo
<sec-5-9>
A correção dos sistemas de dados foi verificada de quatro formas:

#strong[\1. Testes de aceitação por fase] (RM4). Verificam a estrutura (chaves primárias e estrangeiras, índices, camadas), as contagens e as quantidades face à origem, os membros especiais, a ausência de colunas proibidas nas dimensões e a separação entre as bases.

#strong[\2. Auditoria técnica global (Fase 8), com reconciliação independente da implementação:]

- Os ficheiros coincidem com a origem.
- A origem coincide com o DW. Os talões coincidem #strong[linha a linha] (3~150~684 linhas, 0 diferenças).
- A única diferença é um talão duplicado rejeitado, e as restantes estão explicadas pelas regras de qualidade.
- Todas as tabelas têm chave primária e não há chaves estrangeiras por validar.

#strong[\3. Verificação das reviews (Fase 9).] `verificar_fase9` passou 14/14 na execução final. Confirma que o MongoDB coincide com o registo da última carga e que o número de reviews distintas na `raw` coincide com o do MongoDB; a igualdade semana a semana é verificada pelo teste de integração `test_raw_reconcilia_com_o_mongo_semana_a_semana`. Também reconta o facto a partir dos ficheiros originais, sem passar pelo MongoDB nem pela extração do ETL, em 3 semanas sorteadas com semente fixa: as 109 combinações termo × semana coincidem.

#strong[\4. Comparação entre ambientes.] Comparou-se o DW do computador do grupo com o do ambiente de desenvolvimento, através de contagens e somas obtidas pelo Metabase. São iguais.

#strong[Volumes finais (referência 2020-02-24, medidos a 2026-12-11):]

- `visuelle_origem`: 9 tabelas, 863 MB.
- MongoDB `reviews_amazon`: 1~276~674 reviews e 448~080 produtos, 890 MB em disco.
- `visuelle_dw`: 50 tabelas e 9 vistas, 2,6 GB, dos quais 1,4 GB na `raw`. O maior facto é `fact_compra`, com 3,15 M linhas.

#strong[Escalabilidade.] O volume cabe num único computador, e a escala superior fica descrita, não demonstrada (#ref(<cap-1>)), e as limitações são discutidas no #ref(<cap-9>). Nos sistemas de dados, o primeiro passo a 10 vezes o volume seria particionar por mês `fact_compra` e a `raw` e aplicar o prazo de conservação da P-03 à `raw`. A 100 vezes, o MongoDB passaria a vários nós e o processamento a um motor distribuído. O modelo dimensional e as regras de qualidade não mudariam.

O dicionário de dados completo fica no #ref(<anexo-a>).
