// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap5_sistemas_de_dados.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Atualizado a 2026-12-11 para o sistema entregue e a execução final de 2026-12-10 (Bloco 4).
#import "../zaza.typ": *
#import "../figuras/fig5_dfm_internos.typ": figura as dfm-internos
#import "../figuras/fig5_dfm_externos.typ": figura as dfm-externos
#import "../figuras/fig5_dfm_analiticos.typ": figura as dfm-analiticos

= Sistemas de Dados
<cap-5>
Este capítulo caracteriza os sistemas de dados que suportam a integração, a visualização e a análise:

- as fontes, a sua heterogeneidade e a sua classificação pelo modelo de dados (#ref(<sec-5-1>));
- o sistema operacional simulado `visuelle_origem` (#ref(<sec-5-2>));
- a base documental das reviews, em MongoDB (#ref(<sec-5-mongodb>));
- a separação entre estes sistemas e o #emph[data warehouse] (#ref(<sec-5-3>));
- a organização do #emph[data warehouse] em camadas (#ref(<sec-5-4>));
- o seu modelo dimensional, com o esquema conceptual em DFM e o esquema lógico em estrela (#ref(<sec-5-5>, supplement: [secções]) a #ref(<sec-5-7>, supplement: none)).

O capítulo termina com as decisões de modelação, cada uma com o requisito que a justifica e as alternativas rejeitadas, e com a forma como a correção do modelo foi verificada (#ref(<sec-5-8>) e #ref(<sec-5-9>)). As alternativas completas estão nos registos de decisão de arquitetura (ADR, em `docs/decisoes/`), citados pelo número.

O processo de integração que povoa estes sistemas é descrito no #ref(<cap-6>). Os indicadores e modelos analíticos, que usam as tabelas aqui apresentadas, são descritos no #ref(<cap-7>).

#strong[Os sistemas de dados do projeto.] A #ref(<tab-5-sistemas>) resume os seis sistemas de dados: para cada um, o tipo e o modelo de dados, a carga de trabalho que serve, os processos da #ref(<tab-3-6>) que o usam, os requisitos (#ref(<cap-4>)) e os ADR. Os serviços e as portas estão na #ref(<tab-3-4>), e os volumes na #ref(<tab-5-1>), na #ref(<tab-5-mongodb>) e na #ref(<tab-5-3>), e o tamanho de cada base na #ref(<tab-1-3>). A base de metadados do Metabase e a pasta dos modelos não guardam dados de negócio, por isso não têm secção neste capítulo: ficam descritas na tabela, e o seu uso no #ref(<cap-7>) (#ref(<sec-7-7>) e #ref(<sec-7-2>)).

#figure(kind: table, caption: [Sistemas de dados do projeto: tipo, carga de trabalho, processos, requisitos e ADR])[

#align(center)[#table(
    columns: (1.05fr, 1.25fr, 1.75fr, 1fr, 0.95fr, 0.7fr),
    align: (left,left,left,left,left,left,),
    table.header([Sistema (serviço)], [Tipo e modelo de dados], [Carga de trabalho], [Processos], [Requisitos], [ADR],),
    table.hline(),
    [Ficheiros de origem e aterragem do Google Trends (pasta externa e `data/landing/gtrends/`; sem serviço)], [ficheiros imutáveis (CSV e JSON Lines comprimido), sem restrições: a estrutura e os tipos validam-se na leitura], [só leitura: o SHA-256 é comparado com o manifesto antes de cada leitura. O ETL escreve uma cópia datada do Google Trends por conteúdo, que não é relida: é o registo do que foi recebido], [angariação; integração (Google Trends)], [RC3], [0004, 0014, 0018],
    [`visuelle_origem` (`postgres_origem`)], [relacional (PostgreSQL 16), na 3.ª forma normal, só com restrições estruturais (#ref(<sec-5-2>))], [faz de OLTP, mas sem escritas transacionais: é escrita uma vez, numa só transação, pela importação inicial; depois, só o ETL a lê, em transações só de leitura e até à data de referência], [angariação; integração (extração)], [RO1, RO3, RC3, RC4], [0001, 0005],
    [`reviews_amazon` (`mongo_reviews`)], [documental (MongoDB 8.0): documentos JSON tal como chegam, em 3 coleções; esquema na leitura (#ref(<sec-5-mongodb>))], [escrita em lote pela importação inicial, que se pode repetir sem duplicar; depois, o ETL lê-a semana a semana, com um índice e o #emph[pipeline] de agregação, e com um utilizador só de leitura], [angariação; integração (extração)], [RO2, RO3, RO10, RC3, RC4], [0018, 0019],
    [`visuelle_dw` (`postgres_dw`) e `visuelle_dw_demo`, com o mesmo esquema], [relacional (PostgreSQL 16), em 5 camadas (#ref(<tab-5-3>)); modelo dimensional em estrela na camada `dw` (#ref(<sec-5-5>))], [analítica: cargas em lote por data de referência (ETL e publicação dos resultados da análise) e leituras agregadas pela análise e pelo Metabase, este só em objetos da camada `dw` (RC6). A base de demonstração é criada pelos mesmos scripts e recebe os micro-lotes semanais, sem as reviews], [integração; transformação; análise; visualização], [RSD1--RSD7; RO1, RO2, RO4, RO5, RO9; RC1, RC2, RC4--RC7; RM2], [0001, 0002, 0005, 0006, 0013],
    [`metabase_app` (base no `postgres_dw`, usada pelo serviço `metabase`)], [relacional (PostgreSQL 16), com o esquema do próprio Metabase: cartões, dashboards, utilizadores, grupos e permissões], [transacional: só o Metabase lhe acede. `provisionar.py` cria os cartões, os dashboards e as contas pela API do Metabase, não por SQL; o ETL e a análise não lhe tocam], [visualização], [RO8, RM3; RM8 (parcial)], [0012, 0020, 0024],
    [`modelos/` (pasta do projeto, fora do Git; sem serviço)], [ficheiros: os 5 modelos de produto do corte operacional serializados (joblib), com metadados em JSON (SHA-256, commit, parâmetros), e o registo de versões `registo.jsonl`], [escrita pela etapa de deteção, um ficheiro por base, modelo e data de referência, substituído se a etapa se repetir. `python -m src.analise.artefactos` lista-os e confere o SHA-256\; os testes carregam-nos, recusam-nos se o SHA-256 não coincidir e pontuam produtos sem retreinar], [análise], [RM9, RC8], [0010],
  )]

] <tab-5-sistemas>
#strong[Porquê estes sistemas.] Cada um serve uma carga de trabalho diferente. O critério do ADR-0018 é que cada tecnologia entra só onde os dados a exigem. Por isso ficou de fora um #emph[lake] de objetos para a aterragem (opção E): duplicaria a pasta externa com manifesto e a camada `raw`, que já fazem esse papel. No MongoDB, decidiu a variedade de sistemas pedida pelo entregável 5, e não a forma dos documentos, que o JSONB também guardaria (#ref(<sec-5-mongodb>)). Duas escolhas trocam isolamento por simplicidade. A `metabase_app` fica no servidor do DW para não acrescentar um serviço (decisão I67); em produção, iria para um servidor próprio (RM8, parcial; ADR-0024; #ref(<tab-4-7>)). A base de demonstração também fica nesse servidor, mas é uma base separada, e `main_microlotes.py` recusa o nome da base principal (RO9).

== Fontes de dados e heterogeneidade
<sec-5-1>
=== Origem e natureza das fontes
O sistema usa sete ficheiros de duas origens públicas:

- #strong[cinco ficheiros do Visuelle 2.0] (Skenderi et al., 2022), com dados reais da retalhista italiana de moda Nuna Lie. Neste trabalho, esses dados fazem de dados da ZAZA, a empresa idealizada do caso (#ref(<cap-1>)). Não houve contacto com a Nuna Lie: os processos e os perfis de utilização descritos ao longo do relatório são inferidos a partir dos dados;
- #strong[dois ficheiros do Amazon Reviews 2023], categoria Amazon_Fashion (Hou et al., 2024): as reviews de clientes da Amazon e os metadados dos produtos revistos.

Os restantes ficheiros do Visuelle 2.0 ficaram fora do âmbito: as imagens dos produtos (D9; decisão D-01b, fechada como «não fazer») e as partições de treino e teste do #emph[benchmark] publicado (`stfore_train.csv`, `stfore_test.csv`\; D8), que derivam do subconjunto selecionado.

Quatro ficheiros do Visuelle 2.0 representam o sistema operacional da ZAZA (talões de clientes fidelizados, relatório de vendas, preços e descontos, reposições). Os outros três são fontes externas, de natureza distinta, como pede o enunciado: o interesse de pesquisa no Google Trends, que é estruturado, e as reviews da Amazon com os metadados dos produtos, que são semiestruturados (#ref(<tab-5-1>)).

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
    [Não estruturado], [sem campos; o significado tem de ser extraído], [texto livre das reviews e dos produtos da Amazon. O texto dos produtos é processado por pesquisa de termos (#ref(<sec-6-reviews>)); o das reviews fica guardado mas não é analisado: das reviews só se agregam a nota e as contagens, e só a quota foi testada como sinal (#ref(<sec-7-reviews>)). As imagens dos produtos não foram integradas],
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
  - #strong[O Google Trends] é um índice relativo de 0 a 100 em cada termo. Não é comparável entre termos, tem o valor −1 para ausência de série e termina em 16/12/2019. A escala de cada termo é fixada sobre toda a janela descarregada (2015 a 2019; em 80 dos 93 termos com dados, o máximo é 100), por isso o valor de uma semana de 2017 já depende do máximo do termo, que pode estar em 2019. O #emph[data warehouse] guarda o índice tal como veio, e só as variáveis do produto que o usam são reescaladas, em cada origem de previsão, ao máximo das semanas já terminadas (ADR-0021; #ref(<cap-7>)).
  - #strong[As reviews] são de clientes da Amazon, não da ZAZA: medem a opinião online sobre um atributo (categoria, cor ou tecido), não a procura da empresa. A ligação ao catálogo faz-se só por atributo, através do texto do produto. É um #strong[pressuposto documentado] (ADR-0019), e as reviews usam-se como sinal relativo (variação no tempo), nunca em totais.

#strong[Sobreposição entre talões e relatório.] As duas fontes de vendas medem fenómenos sobrepostos, mas diferentes. Nas mesmas semanas e pares do relatório, as unidades dos talões, sem os três clientes anómalos (Q05), correspondem a #strong[82,6%] das unidades reportadas válidas (1~323~817 em 1~602~091, valor calculado no #emph[data warehouse]\; 84,4% com todos os talões). Por isso, o modelo de dados nunca as soma (#ref(<sec-5-7>)).

#strong[Integridade das fontes (RC3).] Os ficheiros originais são #strong[preservados sem alterações] e lidos a partir da sua pasta (D5). Antes de cada leitura, o SHA-256 de cada ficheiro é comparado com um manifesto: `data/sources/manifesto_sha256.csv` para o Visuelle 2.0 e `data/sources/manifesto_reviews_sha256.csv` para as reviews. Se não coincidir, a leitura é recusada. O processo de integração só aceita uma carga do MongoDB cujos SHA-256 coincidam com o manifesto.

Os ficheiros não são duplicados no projeto, com #strong[uma exceção controlada]: a cópia datada do Google Trends na zona de aterragem (`data/landing/gtrends/`, I41; #ref(<tab-6-11>)). Essa cópia é criada pelo processo de integração e tem o #emph[hash] no nome. Só existe uma por conteúdo e serve de registo do que foi efetivamente recebido da fonte externa. O original nunca é modificado. As reviews não precisam desta cópia: o MongoDB guarda os documentos tal como chegaram e faz de zona de aterragem, e a `raw` só guarda a projeção extraída (#ref(<sec-5-mongodb>)).

== Sistema operacional simulado: `visuelle_origem`
<sec-5-2>
=== Papel no cenário
Para reproduzir o cenário de uma empresa com um sistema transacional, os quatro ficheiros internos foram importados para uma base relacional PostgreSQL 16, `visuelle_origem`, no esquema `origem` (D1). A importação é um processo de arranque (#emph[bootstrap]) e não faz parte do processo de integração (#ref(<cap-6>)).

A importação muda apenas a #strong[forma] dos dados, nunca o conteúdo:

- converte as colunas semanais para formato longo;
- calcula a segunda-feira de cada semana;
- converte tipos.

#strong[Pressupostos da importação.] Antes de escrever, a importação confirma que os quatro CSV coincidem com o manifesto SHA-256 e que têm a estrutura de que a conversão depende (`validar_pressupostos`): as colunas esperadas; cada par produto × loja uma só vez, e os mesmos pares nas vendas e nos descontos; o mesmo produto com os mesmos atributos em todas as lojas; as 12 semanas com valores inteiros e sem falhas; datas e semanas ISO válidas. Se um pressuposto falhar, a importação aborta sem escrever nada, porque estas verificações correm antes da transação única. As chaves estrangeiras são validadas dentro da transação, e uma referência em falta anula a importação inteira. Os pressupostos não são regras de qualidade: um ficheiro que não os cumpre não é o ficheiro esperado, e nenhuma das suas linhas é de confiança. Os problemas conhecidos, como as unidades negativas, cumprem os pressupostos e ficam na origem, para o processo de integração os tratar (nível (i) da #ref(<tab-6-validacoes>)).

Os problemas de qualidade das fontes são #strong[preservados], para que o processo de integração os detete e trate, tal como na base «suja» da aula PL04: unidades negativas no relatório, um desconto em falta, um talão duplicado, uma chave de reposição repetida e clientes com volumes anómalos (Q01 a Q05, #ref(<tab-6-10>)).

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

A correspondência entre os ficheiros e a origem (#emph[hashes], contagens, somas, datas e chaves estrangeiras) foi verificada na auditoria da Fase 8 (#ref(<sec-6-8>)).

== Base documental das reviews: MongoDB
<sec-5-mongodb>
=== Porque é uma fonte semiestruturada
Cada linha dos ficheiros da Amazon é um documento JSON que traz o seu próprio esquema. O perfil dos 826~108 documentos de produto do ficheiro de metadados mostra onde está a variabilidade (`docs/auditoria/2026-12-14-excelencia/e08_perfil_meta_amazon.py`, saída de 15/12/2026):

- o nível de topo é fixo: os 14 campos aparecem em todos os documentos, mas vários vêm quase sempre vazios (`description`, `videos` e `price` só estão preenchidos em 6% a 7%);
- `details` é um dicionário com 544 chaves distintas: só 2 aparecem em pelo menos metade dos produtos, e 530 em menos de 1%. O material, por exemplo, aparece em 2,7% de todos os produtos do ficheiro e em 0,7% dos produtos de vestuário com reviews na janela (estudo de viabilidade de 08/11/2026);
- `features` é uma lista de comprimento variável, vazia em 43,9% dos produtos; `categories` existe em todos, mas vem sempre vazia;
- o título, as características e o texto da review são texto livre.

Achatar `details` numa tabela à entrada obrigaria a escolher já as colunas: centenas de colunas quase vazias, uma tabela entidade-atributo-valor ou a perda das chaves raras. Por isso, os documentos guardam-se tal como chegam, e o esquema define-se só na leitura. A população do perfil é o ficheiro inteiro, de todos os anos, e não os 448~080 produtos da coleção do MongoDB, que guarda só os que têm reviews na janela. O perfil foi medido depois da decisão: mostra que a escolha é adequada à forma dos dados, mas não foi o que a decidiu (secção seguinte).

=== Porque MongoDB
A escolha está registada no ADR-0019 e responde a três necessidades:

+ guardar os documentos sem os achatar, com os campos aninhados e as listas consultáveis;
+ servir a extração com índices (por produto e por data) e com o #emph[pipeline] de agregação, que filtra, junta as reviews aos produtos e projeta só os campos necessários;
+ acrescentar à arquitetura um tipo de sistema de dados adequado a documentos, como pede o entregável 5.

As alternativas foram o JSONB no PostgreSQL do DW, a opção mais simples de operar, sem serviço novo, mas que deixaria a arquitetura com um só tipo de base de dados, e a leitura direta dos ficheiros JSON Lines no ETL, em que os documentos nunca ficariam num sistema consultável e cada execução releria cerca de 517 MB comprimidos; não fazer deixaria os semiestruturados em falta face ao enunciado. O custo de mais um serviço foi limitado por desenho (#ref(<tab-5-mongodb>)): cache de 0,5 GB, porta só local (RO6), versão fixa e carga idempotente; a escalabilidade horizontal do MongoDB fica descrita, não demonstrada (um só nó, sem réplicas). A #ref(<tab-5-criterios-mongodb>) compara as três opções do ADR-0019 critério a critério.

#figure(kind: table, caption: [Onde guardar as reviews: as três opções técnicas, critério a critério])[

#align(center)[#table(
    columns: (1fr, 1.3fr, 1.3fr, 1.3fr),
    align: (left,left,left,left,),
    table.header([Critério], [MongoDB (escolhida)], [JSONB no PostgreSQL do DW], [Leitura direta dos ficheiros no ETL],),
    table.hline(),
    [Forma dos documentos], [guarda-os tal como chegam; esquema na leitura], [também os guarda tal como chegam: empata], [não os guarda: o ETL projeta os campos e descarta o resto],
    [Acesso pelo ETL (semana, junção ao produto)], [índices e #emph[pipeline] de agregação], [índices e SQL, na mesma base do DW], [relê os dois ficheiros (517 MB comprimidos) em cada execução],
    [Consulta #emph[ad hoc] aos documentos], [sim (segunda linguagem de consulta)], [sim, em SQL], [não],
    [Transações com o DW], [não partilha: a consistência vem da idempotência das duas cargas], [carga e transformação na mesma transação], [não há estado intermédio],
    [Custo de operação], [mais um serviço: memória, arranque, credenciais, versão; a CI precisa do contentor], [nenhum serviço novo], [nenhum serviço novo],
    [Escala no cenário (1~276~674 reviews)], [chega; a escala horizontal fica descrita, não demonstrada], [chega], [chega, com uma passagem completa por execução],
    [Entregável 5 (tipos de sistemas de dados)], [acrescenta um sistema documental], [um só tipo de base de dados], [nenhum sistema para os documentos],
  )]

] <tab-5-criterios-mongodb>
A leitura da tabela é a do ADR-0019: na forma dos dados, o JSONB empata, e nos custos ganha. O MongoDB só ganha no entregável 5. Em produção, o que justificaria a escolha por si só seriam várias fontes de opinião, com esquemas diferentes e em crescimento contínuo, o que este projeto não tem.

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

== Separação entre os sistemas operacionais e o #emph[#text(hyphenate: false)[data warehouse]]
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

#figure(image("../figuras/fig5_2_camadas.svg", width: 92%), caption: legenda(sep: [. ])[Sistemas de dados e camadas do #emph[data warehouse]][A verde, a fonte semiestruturada e a base documental acrescentadas na Fase 9. As setas entre `ml` e `dw` representam a leitura dos factos pela análise e a publicação dos indicadores e das previsões. O `ctl` regista as execuções de todas as camadas. A `metabase_app`, outra base do mesmo servidor, guarda os metadados do Metabase. Tamanhos medidos a 2026-12-11.]) <fig-5-2>

#figure(kind: table, caption: [Camadas de `visuelle_dw` (2026-12-11)])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Camada], [Função], [Conteúdo implementado], [Persistência],),
    table.hline(),
    [`raw` (aterragem)], [Cópia fiel do que foi extraído em cada execução, com `execucao_id`\; os dados mestre só ganham uma linha quando mudam (I31)], [11 tabelas: incrementos de talões, relatório, descontos e reposições; versões de produto, loja, marcos de lançamento e pares produto × loja do relatório (lançamentos); Google Trends em formato longo (com o −1 original); projeção das reviews extraídas e metadados dos produtos da Amazon, uma linha por conteúdo], [persistente (1,4 GB; cresce a cada execução)],
    [`stg` (preparação)], [Dados limpos, tipados e validados antes da carga], [8 tabelas (produto, loja, compras, relatório, reposições, interesse de pesquisa, produtos da Amazon, opinião por atributo)], [transitória, `UNLOGGED` (I16)],
    [`dw` (apresentação)], [Modelo dimensional consultado pelas análises e pelos dashboards], [5 dimensões, 7 factos, 11 vistas], [persistente],
    [`ml` (analítica)], [Estruturas derivadas e regeneráveis usadas pelos modelos e pela avaliação], [11 tabelas: `painel_par_semana` (4~521~954 linhas), `variaveis_produto_d14` (5~577), avaliação da deteção, antecedência, curva de espera e persistência dos alertas, comparações por atributo e com as reviews, sensibilidade do par ativo e robustez], [regenerável],
    [`ctl` (controlo)], [Metadados operacionais do processo], [8 tabelas: `execucao`, `watermark`, `erro`, `regra_qualidade` (Q01--Q13), `quarentena`, `quarentena_detecao`, `ficheiro_externo`, `script_sql`], [persistente],
  )]

] <tab-5-3>
#strong[Porquê guardar cada incremento na `raw`.] Permite reconciliar o DW com o que foi extraído (RC4) e reprocessar sem voltar à origem: `verificar_reprocessamento` reconstrói os factos numa base temporária só a partir da `raw`, com o código de carga do ETL, e compara-os com os do DW por chaves naturais (E50; emenda ao ADR-0002; resultado na #ref(<sec-8-6>)). O custo é o crescimento: a `raw` passou de cerca de 680 MB, antes das reviews, para 1,4 GB, metade do DW; a recarga das reviews de 2026-12-10 acrescentou uma segunda extração (cerca de 300 MB; a tabela passou de 269 MB para 569 MB), mantida para não apagar histórico. O prazo de conservação de 13 semanas continua proposto (P-03); o procedimento de eliminação de um titular está feito e testado em bases temporárias, e falta a base jurídica (RC8, parcial).

#strong[Critério de separação entre `dw` e `ml`:]

- #strong[`dw`] guarda o que é publicado e consultado: os factos, os indicadores e as previsões.
- #strong[`ml`] guarda o que é intermédio e se pode reconstruir a partir de `dw`: o painel par × semana, as variáveis dos modelos e as tabelas de avaliação e de robustez.

#strong[Correspondência com a arquitetura medalhão.] As camadas não usam os nomes #emph[bronze], #emph[silver] e #emph[gold], mas correspondem-lhes pela função que a documentação da Databricks dá a cada uma (Databricks, s.d.):

- #strong[#emph[bronze]] (dados tal como chegaram, sem validação): os ficheiros originais, a `raw` e o MongoDB;
- #strong[#emph[silver]] (dados limpos e validados): a `stg`, com uma diferença: é transitória e guarda só o último incremento;
- #strong[#emph[gold]] (dados modelados para a análise e os dashboards): o `dw`, em modelo dimensional;
- #strong[fora do esquema]: a `ml`, com estruturas intermédias da análise, regeneráveis a partir do `dw`, e a `ctl`, com os metadados do processo.

A diferença está na tecnologia. Um #emph[lakehouse] guarda as camadas em ficheiros abertos (Parquet) num armazenamento de objetos barato, com uma camada de metadados transacional por cima, para servir o BI e os motores de ML sobre os mesmos ficheiros. Responde aos problemas da arquitetura em dois níveis, #emph[data lake] mais DW, e adequa-se sobretudo à nuvem, com armazenamento e computação separados (Armbrust et al., 2021). O sistema não tem nenhum dos dois: não há #emph[data lake], e tudo corre num só computador, sem nuvem. Os dados cabem num só PostgreSQL, e as restrições do SGBD (chaves, `CHECK`, integridade referencial) fazem parte da validação do modelo. O ADR-0002 rejeitou por isso um medalhão em ficheiros Parquet com DuckDB (opção B): duas tecnologias e menos restrições. A comparação com o #emph[lakehouse] de Armbrust et al. (2021) foi reconstruída para este relatório. Os autores trabalham na Databricks, e a página citada é documentação do fornecedor: servem para definir os termos, não como avaliação independente.

#strong[Acesso do Metabase (RC6).] O Metabase acede apenas a `dw` e só a 17 objetos (I68; ADR-0025): quatro dimensões, três factos e as dez vistas dos dashboards. Ficam de fora os factos ao nível do talão, do relatório, da reposição e das reviews, a dimensão loja e a vista das reviews. As camadas `raw`, `stg`, `ml` e `ctl` não são visíveis para os utilizadores dos dashboards.

#strong[Evolução do esquema (RM2).] A estrutura é criada por 18 scripts SQL numerados (`database/dw/01` a `18`), aplicados por ordem por `src/bootstrap/criar_dw.py`. Num DW existente, `criar_dw --atualizar` aplica só os scripts novos e regista em `ctl.script_sql` o nome e o SHA-256 de cada um. Se um script já aplicado tiver mudado, a atualização é recusada: um script aplicado não volta a correr, e uma alteração aceite em silêncio deixaria o DW diferente do repositório sem aviso. As correções vão para um script novo: o 16, por exemplo, corrige comentários de scripts já aplicados.

== Modelação dimensional
<sec-5-5>
O modelo dimensional do esquema `dw` tem dois níveis. O #strong[esquema conceptual] descreve cada facto no #emph[Dimensional Fact Model] (DFM) de Golfarelli et al. (1998), a notação usada nas aulas, sem depender da tecnologia. O #strong[esquema lógico] é a estrela implementada no PostgreSQL, desenhada nos quatro passos da metodologia de Kimball (Kimball & Ross, 2013). Os quatro passos vêm primeiro, porque fixam os factos e o grão de que os dois esquemas partem.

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

#block(sticky: true)[#strong[\3. Dimensões.]]

- #strong[Dimensões conformadas], partilhadas por todos os factos que as usam: data, produto, atributo, loja e modelo.
- #strong[Membros especiais] em vez de chaves nulas (I20):
  - −1 «desconhecido», para os 222 produtos sem atributos;
  - −2 «não aplicável», nas previsões em que não há produto ou atributo.

#strong[\4. Factos e medidas.] As medidas têm nomes inequívocos, que identificam a fonte (I35). Os indicadores de qualidade ficam no facto como sinalizadores, em vez de os registos serem eliminados (#ref(<cap-6>)).

=== Esquema conceptual: o #emph[Dimensional Fact Model]
#strong[Porquê.] A estrela da #ref(<fig-5-3>) mostra tabelas, chaves e colunas, mas não mostra que agregações têm sentido nem que atributos determinam quais. O DFM fica um nível acima: um esquema de factos por facto (8 esquemas para as 7 tabelas de factos, como se explica no Método), independente do modelo lógico, relacional ou multidimensional (Golfarelli et al., 1998, §6). Mostra o que a estrela esconde: as hierarquias, a aditividade de cada medida em cada dimensão, os atributos opcionais e os que só descrevem. Os esquemas foram desenhados a 20/12/2026, a partir do DW implementado. São, por isso, uma reconstrução: documentam o modelo tal como está, não guiaram o seu desenho e não mudam nenhuma tabela nem nenhum resultado.

#strong[Notação.] Nesta subsecção e na seguinte, «§» e «Def.» remetem sempre para secções e definições do artigo, e não para secções deste relatório. A notação segue a Fig. 1 do artigo, o esquema SALE (Golfarelli et al., 1998, §3):

- o #strong[facto] é uma caixa com o nome, em maiúsculas, e as medidas;
- os #strong[atributos dimensionais] são círculos. Os que estão ligados ao facto são as #strong[dimensões], e o seu conjunto, o padrão dimensional, define o grão;
- as #strong[hierarquias] são quase-árvores de arcos «-para-um» (Def. 1 e Def. 2): em regra, árvores, mas dois caminhos podem convergir no mesmo atributo. Cada arco liga um atributo a outro, mais grosso, que ele determina;
- um #strong[atributo não dimensional] é uma linha terminal só com o nome, sem círculo: descreve, mas não serve para agregar;
- um #strong[arco opcional] leva um traço perpendicular: o atributo de chegada pode ter um valor nulo;
- quando dois caminhos chegam ao mesmo atributo, a seta marca o atributo de chegada (#strong[convergência]);
- a #strong[aditividade] só se marca nas exceções. Uma medida que não se soma numa dimensão liga-se a ela por uma linha tracejada, com os operadores permitidos (por exemplo, AVG, MIN e MAX) ou sem rótulo, se nenhum servir. Uma medida que se soma, mas também admite outros operadores, liga-se à dimensão por uma linha tracejada com «+» seguido desses operadores.

#strong[Método.] Os esquemas seguem os passos do §5 do artigo, a partir do esquema operacional (#ref(<fig-5-1>)):

+ #strong[Factos.] São as relações atualizadas com frequência: `compra_cliente`, `venda_semanal_relatorio` (com `desconto_semanal`, que tem a mesma chave) e `reposicao`. As fontes externas não passam pela origem, e os resultados analíticos não têm fonte operacional: nesses factos, parte-se do esquema lógico de onde vêm, as tabelas da `raw` e as do próprio `dw`, como o artigo admite quando é a única documentação disponível (§1 e §5.2). `fact_previsao` dá dois esquemas, PREVISÃO DE PRODUTO e PREVISÃO DE ATRIBUTO, porque no DFM cada medida tem uma só definição (Def. 2), e `valor_previsto` mede unidades num nível e um logaritmo no outro. São, por isso, 8 esquemas de factos para as 7 tabelas.
+ #strong[Árvore de atributos] (§5.2). A raiz é o facto; os filhos são os atributos da relação e, seguindo cada chave estrangeira, os da relação referenciada. Em COMPRA, a raiz tem a data e hora, a quantidade e as chaves para `cliente`, `loja` e `produto`. Só `produto` tem atributos: estação, categoria, cor, tecido, caminho da imagem e `atributos_conhecidos`.
+ #strong[Podas e enxertos] (§5.3). Podam-se a linhagem (`execucao_id`), as chaves técnicas, o caminho da imagem (D9) e os atributos redundantes: `atributos_conhecidos`, que repete o valor nulo dos arcos opcionais do produto, os sinalizadores que repetem o nulo de uma medida ou de um arco (`cliente_desconhecido`, `desconto_em_falta`, `valor_em_falta`) e os que derivam de uma medida (`unidades_negativas`, `chave_duplicada`, `cobertura_suficiente`). Enxertam-se os vértices que só interessam pelos filhos, como o par «lançamento» do relatório, a linha da origem nas reposições e, nas reviews, a review individual e o dia.
+ #strong[Dimensões] (§5.4): os filhos da raiz escolhidos para agregar. Cada padrão dimensional identifica uma linha do facto, com o grão da #ref(<tab-5-6>).
+ #strong[Medidas] (§5.5): cada uma é definida por uma expressão sobre a fonte, num glossário. Por exemplo, as unidades repostas são `SUM(quantidade)` de `origem.reposicao` por produto, loja e semana.
+ #strong[Hierarquias] (§5.6): a árvore já as sugere, e acrescentam-se os níveis e os atributos que o DW calcula e a origem não tem: os da `dim_data` (por exemplo, a semana, o mês e o trimestre), a data de lançamento do produto e a sua origem, o «anómalo» do cliente (Q05) e o período de análise (Q06). Os atributos que só descrevem passam a não dimensionais.

#strong[Hierarquias partilhadas.] Cada dimensão conformada usa os mesmos vértices, arcos e nomes em todos os esquemas, mas cada esquema desenha só a parte da hierarquia de que o seu grão e a análise precisam. Por isso, a data de origem da PREVISÃO DE PRODUTO fica só com os ramos da semana e do mês, e a data e a semana de corte do treino e a semana-alvo das previsões ficam sem hierarquia. As hierarquias completas são estas:

- #strong[Data.] Da data saem dois ramos que não convergem: data → semana, que tem dois filhos, o ano ISO e o n.º da semana; e data → mês → trimestre → ano. Uma semana ISO pode cruzar dois meses (43 das 220 semanas do Google Trends), por isso não há arco semana → mês. O ano ISO e o ano civil ficam em vértices distintos, como as duas «city» da Fig. 1 do artigo, porque têm semânticas diferentes: a semana que começa a 30/12/2019 pertence ao ano ISO de 2020. A data tem ainda o dia da semana (→ fim de semana), os saldos e, com arco opcional, o nome do feriado (`nome_feriado`, nulo nos outros dias) e o período extraordinário. Em COMPRA e REPOSIÇÃO, a semana tem ainda o período de análise (Q06), que só estes dois factos guardam. O mês e o trimestre são concretos (por exemplo, 2019-03) e calculam-se com as colunas do ano, do mês e do trimestre da `dim_data`. Os factos semanais usam só a semana, o ano ISO e o n.º da semana (e o período de análise, nas reposições): é a contração da hierarquia diária a esses vértices (Def. 6). Como as contrações aos atributos comuns são iguais, os factos semanais são estritamente compatíveis com COMPRA (Def. 7) e podem sobrepor-se pela semana. É também a regra da #ref(<tab-5-desvios>), que no esquema lógico fica por escrito e no DFM fica desenhada.
- #strong[Produto.] produto → estação → tipo de estação e ano da estação; produto → categoria, cor e tecido. Os quatro arcos dimensionais são opcionais: os 222 produtos sem atributos têm a estação nula e o membro −1 nos outros três. A data de lançamento e a sua origem são atributos não dimensionais, também com arco opcional: a DDL admite-as nulas enquanto o primeiro evento do produto (reposição ou compra) não ocorreu à data de referência da carga; na execução final, os 5~577 produtos têm data.
- #strong[Atributo.] atributo → tipo de atributo. O termo de pesquisa, o termo ambíguo e a qualidade da série do Google Trends são atributos não dimensionais.
- #strong[Loja.] Só o vértice, sem hierarquia: as fontes não trazem atributos de loja (#ref(<tab-5-5>)).
- #strong[Modelo.] modelo → código → família, uso do Google Trends e uso dos talões. O nome e as variáveis são atributos não dimensionais. Na PREVISÃO DE ATRIBUTO, o modelo tem ainda o arco para o tipo de atributo (o seu nível).

A #ref(<fig-5-dfm-internos>) tem os esquemas dos três processos internos.

#figure(dfm-internos, kind: image, placement: auto, caption: legenda(sep: [. ])[Esquemas de factos em DFM dos processos internos: COMPRA, RELATÓRIO DE VENDAS e REPOSIÇÃO][Notação de Golfarelli et al. (1998), comum às três figuras: a caixa é o facto, com as medidas; os círculos são atributos dimensionais, e os ligados à caixa são as dimensões; uma linha terminal sem círculo, com o nome, é um atributo não dimensional; o traço perpendicular marca um arco opcional; a linha tracejada liga uma medida a uma dimensão em que não se soma, com os operadores permitidos. Duas convenções de desenho não vêm do artigo e só evitam multiplicar linhas: as linhas tracejadas podem partilhar troços, com um ponto em cada junção, e uma chaveta junto à caixa agrupa as medidas com as mesmas exceções. A semana do RELATÓRIO DE VENDAS é determinada pelo par produto × loja e pela semana do ciclo, uma dependência entre dimensões que a notação não representa. A coluna de cada medida e de cada atributo está no #ref(<anexo-a>).]) <fig-5-dfm-internos>

- #strong[COMPRA.] O padrão dimensional é o instante, o produto, a loja e o cliente. É o instante, e não a data, que identifica a linha de talão: 3~150~684 combinações distintas para 3~150~684 linhas, contra 3~132~200 com a data. Esta unicidade vem da remoção das cópias exatas (Q03) e não é uma restrição declarada. A data é o nível seguinte do instante e dá a hierarquia completa. O cliente é uma dimensão com arco opcional, cujo valor nulo é o cliente 0 (desconhecido), e tem um filho, «anómalo» (Q05), constante por cliente; no esquema lógico, é uma dimensão degenerada (#ref(<tab-5-4>)), e os dois sinalizadores ficam no facto. O período de análise (`fora_periodo`, Q06) é filho da semana, porque o limite, 24/02/2020, é uma segunda-feira. A linha do talão é um atributo não dimensional do facto. As unidades somam-se em todas as dimensões, por isso não há linha tracejada, e uma instância em falta é uma compra que não houve (suposição zero, §3.1).
- #strong[RELATÓRIO DE VENDAS.] O par «lançamento» (produto × loja) foi enxertado: o produto e a loja passam a dimensões, conformadas com as de COMPRA e REPOSIÇÃO. As outras dimensões são a semana e a semana do ciclo (0 a 11), que dá a curva do ciclo de vida. O preço normalizado é um atributo não dimensional: pertence ao par (era filho do vértice «lançamento», enxertado, e é constante em cada par produto × loja) e não serve para agregar; a #ref(<tab-a-aditividade>) lista-o junto das medidas por estar na tabela de factos. O desconto é uma fração e não se soma em nenhuma dimensão: as quatro linhas tracejadas levam AVG, MIN e MAX, calculados sobre as instâncias primárias e sem o desconto em falta. As unidades reportadas somam-se, mas, fora dos pares do relatório e nas semanas que ainda não tinham terminado, a falta de uma instância não é uma venda zero (suposição nula, §3.1).
- #strong[REPOSIÇÃO.] O número da linha da origem foi enxertado, por isso cada instância resume as linhas com o mesmo produto, loja e semana: uma ou duas (Q04). O número de linhas de origem é a contagem dessas linhas, definida por `COUNT(*)`, como o «no. of customers» do glossário do artigo (§5.5). As unidades repostas são entregas da semana, e não um nível de stock, por isso somam-se também no tempo: no §3.3, o exemplo de medida que não se soma no tempo é o nível, como o inventário.

A #ref(<fig-5-dfm-externos>) tem as duas fontes externas, ambas ao grão atributo × semana.

#figure(dfm-externos, kind: image, placement: auto, caption: legenda(sep: [. ])[Esquemas de factos em DFM das fontes externas: INTERESSE DE PESQUISA e OPINIÃO ONLINE][Notação como na #ref(<fig-5-dfm-internos>). Uma linha tracejada sem rótulo indica que a medida não se agrega nessa dimensão com nenhum operador. As taxas da opinião online (nota média, percentagens e quota) não são medidas do facto: calculam-se na vista `dw.vw_opiniao_atributo`, a partir das medidas da caixa.]) <fig-5-dfm-externos>

- #strong[INTERESSE DE PESQUISA.] O termo do Google Trends identifica a série na fonte e está em relação 1:1 com o atributo. Uma relação 1:1 é um caso particular de muitos-para-um, nos dois sentidos (§5.3), por isso pode ler-se a partir do atributo: o atributo, conformado com os outros factos, passa a dimensão, e o termo, que o segue numa relação 1:1, fica como seu atributo não dimensional, uma das duas soluções que o §5.3 dá para estes atributos (a outra é enxertá-lo). O índice é relativo a cada termo, numa escala própria fixada pela janela de recolha (em 80 dos 93 termos com dados o máximo é 100; nos outros 13 fica entre 27 e 98): não se agrega entre atributos com nenhum operador (linha sem rótulo) e, entre semanas do mesmo termo, só se resume com AVG, MIN e MAX, que os modelos usam (médias de 4 e de 52 semanas e o máximo da reescala). O facto é denso, com uma instância por atributo e semana (96 × 220): o índice em falta é nulo, e não zero.
- #strong[OPINIÃO ONLINE.] Um produto da Amazon pode conter vários termos, por isso a relação entre reviews e atributos é muitos-para-muitos: 46,5% das 373~159 reviews de vestuário com algum termo correspondem a dois ou mais. Uma relação destas não entra numa árvore de atributos (§5.2). O facto define-se, por isso, sobre a menção (review × termo), que o ETL calcula em memória antes de agregar (605~837 menções), e a review e o dia são enxertados. As contagens não se agregam entre atributos com nenhum operador: é o caso do «no. of customers» por produto, no §3.3. Somam-se entre semanas, com a suposição zero: uma semana sem linha tem zero reviews. O número de produtos, uma contagem distinta, não se agrega em nenhuma das duas dimensões. O denominador da quota repete-se em todas as linhas da semana: entre atributos toma-se o valor da semana (AVG, MIN e MAX dão o mesmo), e só depois se soma entre semanas, todas as do período. Este denominador é a exceção ao §5.5: não resume as menções da célula, mas todas as reviews de vestuário da semana, incluindo as que não mencionam nenhum termo (465~957 nas semanas do facto, contra as 373~159 com algum termo). É uma medida de outro facto, as reviews de vestuário por semana, guardada aqui para calcular a quota; por isso não segue a suposição zero: uma semana sem linha do atributo tem zero reviews do atributo, mas não zero reviews de vestuário.

A #ref(<fig-5-dfm-analiticos>) tem os resultados da análise, com os dois esquemas de previsão.

#figure(dfm-analiticos, kind: image, placement: auto, caption: legenda(sep: [. ])[Esquemas de factos em DFM dos resultados analíticos: TENDÊNCIA, PREVISÃO DE PRODUTO e PREVISÃO DE ATRIBUTO][Notação como na #ref(<fig-5-dfm-internos>) e na #ref(<fig-5-dfm-externos>)\; «+AVG» marca uma medida que se soma e também admite a média, e a seta marca a convergência em «tipo de atributo». Os dois esquemas de previsão vêm da mesma tabela, `fact_previsao` (#ref(<tab-5-desvios>)). A notação não representa estas restrições: na TENDÊNCIA, os pares ativos e as unidades somam-se entre atributos só dentro do mesmo tipo; na PREVISÃO DE PRODUTO, o produto determina a data de origem e a de corte, e o par modelo × produto, a classe de alerta; na PREVISÃO DE ATRIBUTO, a semana-alvo é a semana de origem mais 7 × horizonte, e a semana de corte depende do modelo e da semana de origem.]) <fig-5-dfm-analiticos>

- #strong[TENDÊNCIA.] A data, sempre uma segunda-feira, foi enxertada, e a semana passou a dimensão, como nos outros factos semanais. O alerta é uma terceira dimensão, definida por intervalos do z-score, como o §5.4 admite, com arco opcional: é nulo sem histórico ou sem cobertura. Os pares ativos são um nível, como o inventário do artigo: entre semanas, só AVG, MIN e MAX. A intensidade é um quociente e só admite MIN e MAX, porque a intensidade agregada se recalcula como soma das unidades ÷ soma dos pares. O crescimento homólogo, o #emph[momentum], a aceleração e o resíduo sazonal (igual ao crescimento em todas as linhas) admitem AVG, MIN e MAX; o z-score não se agrega e conta-se por valor do alerta; o interesse homólogo no Google Trends, como o índice de onde vem, não se agrega entre atributos. Os pares e as unidades somam-se entre atributos só dentro do mesmo tipo, porque cada produto tem uma categoria, uma cor e um tecido: a notação de 1998 não tem símbolo para esta restrição, que fica na legenda e na #ref(<tab-a-aditividade>).
- #strong[PREVISÃO DE PRODUTO.] As dimensões são o modelo, o produto, a data de origem, a data de corte do treino e a classe de alerta. O início do alvo é igual à origem em todas as linhas e foi fundido com ela; o fim do alvo é um atributo não dimensional da origem. A data de origem (D+14 do lançamento recalculado) nem sempre é uma segunda-feira, por isso mantém a hierarquia diária, com a semana e o mês. Os cinco modelos preveem o mesmo alvo do mesmo produto: o valor previsto não se agrega entre modelos (linha sem rótulo), e o valor real, que se repete em todos os modelos do produto, admite AVG, MIN e MAX. Entre produtos, o valor real e o valor previsto somam-se e também admitem a média («+AVG»). O percentil previsto é uma posição numa distribuição e não se agrega em nenhuma das cinco dimensões: as linhas sem rótulo para a data de origem, a data de corte e a classe de alerta partilham um troço.
- #strong[PREVISÃO DE ATRIBUTO.] Tem seis dimensões: modelo, atributo, semana de origem, semana-alvo, semana de corte do treino e horizonte. O tipo de atributo é alcançado por dois caminhos, o nível do modelo e o tipo do atributo, com o mesmo valor em todas as linhas: é a única convergência dos oito esquemas, marcada com a seta. Na Fig. 1 do artigo, os caminhos convergem dentro de uma hierarquia; aqui partem de duas dimensões, o que a definição do esquema como quase-árvore também admite (Def. 1 e Def. 2). Os valores são logaritmos da intensidade: não se somam em nenhuma dimensão, e AVG, MIN e MAX são resumos descritivos; entre modelos, o valor previsto não se agrega.

#strong[O que o DFM tornou explícito.] O DFM deu forma gráfica a três regras que o esquema lógico só tinha por escrito. Os dois grãos de `fact_previsao` são dois esquemas de factos. A regra dos factos semanais (#ref(<tab-5-desvios>)) é a contração da hierarquia da data à semana. E as restrições de agregação da #ref(<tab-a-aditividade>) passam a estar no próprio esquema, com a causa à vista: as relações muitos-para-muitos das reviews com os termos e do produto com os seus três atributos (categoria, cor e tecido), as medidas de nível e os quocientes. Duas restrições ficam fora da notação de 1998 e vão para as legendas: as dependências entre dimensões, como a da semana-alvo, e a soma só dentro do mesmo tipo de atributo.

=== Do esquema conceptual ao esquema lógico
Pela tradução habitual de um esquema multidimensional num esquema em estrela (Golfarelli et al., 1998, §2), cada esquema de factos dá uma tabela de factos da estrela (#ref(<fig-5-3>)), exceto os dois de previsão, que partilham uma (último ponto da lista):

- cada medida dá uma coluna, e o padrão dimensional dá a chave da tabela de factos, sem as dimensões determinadas por outras: a semana do RELATÓRIO DE VENDAS, o alerta da TENDÊNCIA e, nas previsões, a data e a semana de corte do treino, a classe de alerta e o horizonte. Em `fact_previsao`, a chave inclui ainda a dimensão que não se aplica, com o membro −2, e, no nível do produto, o início do alvo, que o DFM fundiu com a origem. A exceção é `fact_compra`, cuja chave é a linha do talão, o atributo não dimensional que identifica cada instância;
- cada dimensão conformada (a data, nos seus papéis e na semana dos factos semanais, o produto, o atributo, a loja e o modelo) dá uma tabela de dimensão, com chave substituta (`produto_key`, `atributo_key`, `loja_key`, `modelo_key`; na `dim_data`, a data no formato AAAAMMDD). As outras dimensões ficam no facto, como dimensões degeneradas ou sinalizadores: o instante (`data_hora`), o cliente (`cliente_id`, com o filho «anómalo» em `cliente_anomalo`), a semana do ciclo, o horizonte, o alerta e a classe de alerta. O período de análise também fica no facto (`fora_periodo`), e não na `dim_data`;
- cada hierarquia fica desnormalizada numa só tabela: a semana, o ano ISO, o mês, o trimestre e os saldos são colunas da `dim_data`, e a estação, o seu tipo e o seu ano são colunas da `dim_produto`. A exceção é o #emph[outrigger]: a categoria, a cor e o tecido de um produto são linhas da `dim_atributo`, a mesma tabela da dimensão atributo (#ref(<sec-5-6>));
- o valor nulo de um arco opcional é o membro −1 (categoria, cor e tecido), NULL (por exemplo, a estação, o nome do feriado e o alerta) ou um sinalizador (`cliente_desconhecido`);
- os factos semanais apontam para a segunda-feira da `dim_data` diária (I19). No DFM, a hierarquia está contraída à semana; no esquema lógico, as colunas do dia continuam acessíveis, e só a regra da #ref(<tab-5-desvios>) as afasta;
- os dois esquemas de previsão ficam numa só tabela, `fact_previsao`, com o membro −2 na chave que não se aplica. É o desvio deliberado da #ref(<tab-5-desvios>), e o DFM mostra porque é um desvio.

#strong[Esquemas compatíveis e matriz de barramento.] Dois esquemas de factos são compatíveis quando partilham atributos dimensionais com a mesma semântica. Só esses atributos servem para comparar medidas dos dois factos numa consulta #emph[drill-across] (Golfarelli et al., 1998, §4). Na estrela, são as dimensões conformadas, e a matriz de barramento (#ref(<tab-5-4>)) mostra que factos partilham cada uma. O DW usa duas destas comparações: COMPRA e REPOSIÇÃO por loja e semana, na `vw_loja_semana`, e INTERESSE DE PESQUISA e TENDÊNCIA por atributo e semana, no cartão `g_comparacao`. A PREVISÃO DE ATRIBUTO lê o valor real da TENDÊNCIA, pelo atributo e pela semana. COMPRA e RELATÓRIO DE VENDAS também são compatíveis (produto, loja e semana), mas as suas medidas nunca se combinam (#ref(<sec-5-7>)): a compatibilidade diz que a comparação é possível, não que faz sentido. Na matriz, a `dim_atributo` aparece «via produto» nos factos internos: no DFM, a categoria, a cor e o tecido de um produto e o atributo dos factos agregados são vértices diferentes, e não um atributo comum (Def. 5); os dois grupos de factos ligam-se no esquema lógico, pela mesma tabela.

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
    [`dim_produto`], [5~577 + 2], [`produto_key`], [estação (tipo e ano); categoria, cor e tecido; `atributos_conhecidos`\; data de lançamento de referência e a sua origem], [SCD tipo 1; a data de lançamento muda com a data de referência (#ref(<tab-5-scd>)). #strong[Sem preço nem agregados de vendas] (I21)],
    [`dim_atributo`], [96 + 2], [`atributo_key`], [27 categorias, 10 cores, 59 tecidos; termo de pesquisa (correspondência 1:1 com o Google Trends); termo ambíguo (8); série disponível (93); qualidade da série], [Também é a tabela de correspondência atributo → termo (padrão da PL04), usada no Google Trends e na pesquisa de termos no texto dos produtos da Amazon],
    [`dim_loja`], [129], [`loja_key`], [identificador], [As fontes não trazem atributos de loja (região, tipo)],
    [`dim_modelo`], [26], [`modelo_key`], [código, nível (produto, categoria, cor, tecido), família (ingénuo, ETS, regressão, #emph[gradient boosting]), alvo, variáveis, uso de Google Trends e de talões], [Catálogo único, definido em código (I24): 5 modelos ao nível do produto e 7 por cada tipo de atributo],
  )]

] <tab-5-5>
=== Particularidades das dimensões
#strong[A data de lançamento é uma aproximação.] O ficheiro do relatório tem uma data de lançamento (`release_date`), mas só para os pares do subconjunto selecionado. Por isso, essa data não entra no DW (regra C1, #ref(<cap-7>)). Em vez dela usa-se `data_lancamento_ref`:

- é a primeira reposição observada + 7 dias, para 5~346 produtos; para os 231 sem reposições, que incluem os 222 sem atributos, é a primeira compra;
- calcula-se apenas com dados anteriores à data de referência (I22, I52, RC2).

#strong[Política de alteração por dimensão.] Quando um atributo muda, a dimensão pode sobrescrever o valor (SCD tipo 1) ou guardar uma linha por versão, com datas de validade (tipo 2) (Kimball & Ross, 2013). A escolha faz-se por atributo, conforme o que a mudança significa na ZAZA (#ref(<tab-5-scd>)). As linhas da `dim_loja` e do termo de pesquisa são desenho para produção e não estão implementadas.

#figure(kind: table, caption: [Política de alteração por dimensão (SCD)])[

#align(center)[#table(
    columns: (1.2fr, 1.3fr, 1.9fr, 1.1fr),
    align: (left,left,left,left,),
    table.header([Dimensão ou atributo], [Muda na ZAZA?], [Tipo e porquê], [Onde fica o histórico],),
    table.hline(),
    [`dim_produto`: estação, categoria, cor e tecido], [só por correção do catálogo], [tipo 1: a mudança corrige um erro, e as tendências devem usar a classificação corrigida em todo o histórico], [versões da origem em `raw.produto` (I31)],
    [`dim_produto`: `data_lancamento_ref` e `origem_data_lancamento`], [sim, com a data de referência: NULL até ao primeiro evento; passa de `primeira_compra` a `reposicao` quando termina a semana da primeira reposição], [tipo 1, sobrescrita em cada carga (`src/etl/loaders/loader.py:59-65`): a dimensão mostra o valor da última data de referência], [`raw.produto_marco`, uma linha por mudança (I31)],
    [`dim_loja`: região e formato], [sim, numa remodelação ou mudança de formato; as fontes não trazem estes atributos], [tipo 2 (desenho, não implementado): as vendas passadas ficam com o formato da época], [---],
    [`dim_atributo`: termo de pesquisa], [raramente: outro termo para o mesmo atributo], [tipo 2 (desenho, não implementado): outro termo é outra série do Google Trends, logo um membro novo; obriga a mudar `UNIQUE (tipo, valor)` e o índice único do termo], [---],
    [`dim_modelo`], [sim, quando uma configuração é corrigida], [a coluna `versao` e `UNIQUE (codigo, nivel, versao)` preveem versões, mas hoje todas as linhas têm `versao = 1`: as correções (por exemplo, o alvo, ML-07, e o limiar dos alertas, H-02) foram aplicadas por uma nova execução, que reescreve o catálogo e as previsões que mudam], [Git e ADR (por exemplo, a emenda ao ADR-0010)],
  )]

] <tab-5-scd>

#strong[Porque a data de lançamento não é tipo 2.] O tipo 2 guardaria a data conhecida em cada carga, mas nenhum consumidor a pede. Os modelos precisam da data conhecida em cada origem de previsão e não leem esta coluna: recalculam-na a partir dos factos, com a mesma regra e só com informação anterior à data de referência (`src/analise/extracao.py:23-32` e `src/analise/variaveis.py:40-47`). O cartão da deteção precoce mostra o valor da última carga (`database/queries/02_deteccao_precoce.sql:105`). O tipo 2 traria o custo sem o uso: cada versão teria uma chave substituta própria, e os factos e o painel em `ml` teriam de escolher a versão certa em cada junção. O custo aceite do tipo 1 é que a data conhecida numa carga passada só se reconstrói a partir da `raw.produto_marco`. Esta comparação é reconstruída: na implementação, o tipo 1 foi escolhido para os atributos do catálogo, e a data de lançamento não foi tratada à parte. Como as versões do produto já estão na `raw`, um tipo 2 poderia ser construído a partir dela sem voltar à origem, mas isso não foi implementado nem testado.

#strong[A dimensão atributo desempenha três papéis.] `dim_produto` referencia `dim_atributo` três vezes: categoria, cor e tecido. Isto é um #emph[outrigger], um pequeno floco de neve deliberado. A mesma dimensão é também usada diretamente pelos factos agregados por atributo (interesse de pesquisa, opinião online, tendência e previsão). Assim, «categoria · #emph[long dress]» tem o mesmo significado em todos os factos, e as reviews e o Google Trends ligam-se ao catálogo pelos mesmos termos.

#strong[Anotações só descritivas.] `periodo_extraordinario` (por exemplo, o confinamento de março de 2020) e `qualidade_gt` são anotações calculadas #emph[a posteriori] ou sobre a série completa. São só descritivas e nunca são usadas como variáveis de modelos (I23).

#strong[O cliente não tem dimensão própria.] As fontes não têm atributos de cliente, apenas um identificador. Uma dimensão com 665 mil linhas sem atributos nada acrescentaria. O identificador fica no facto como dimensão degenerada.

#strong[Privacidade (RC8).] Esse identificador é um #strong[pseudónimo] e não uma anonimização completa: permite ligar todas as compras do mesmo cliente. Por isso:

- `fact_compra` não está acessível ao Metabase;
- os dashboards mostram apenas agregados.

O mesmo vale para o `user_id` da Amazon, que faz parte da chave das reviews no MongoDB e em `raw.reviews_amazon`. O facto das reviews não o guarda, porque agrega por atributo e semana. As implicações legais são discutidas no #ref(<cap-2>).

== Os factos
<sec-5-7>
A coluna «Tipo» da #ref(<tab-5-6>) segue o critério de Kimball e Ross (2013), que distingue os factos pelo que representa cada linha:

- #strong[transacional]: uma linha por acontecimento, e nenhuma quando nada acontece (a falta de linha é um zero);
- #strong[instantâneo periódico]: uma linha por entidade e período, mesmo quando a atividade é nula;
- #strong[instantâneo acumulado]: uma linha por instância de um processo com marcos, com uma data por marco, atualizada à medida que os marcos ocorrem.

Duas classificações não são imediatas. `fact_opiniao_atributo` é transacional agregado à semana: só tem linha quando o atributo teve reviews nessa semana, e a falta de linha significa quota 0, como a trata a experiência das reviews (`src/analise/experiencia_reviews.py:47-53`). `fact_previsao` comporta-se como instantâneo acumulado: cada previsão tem quatro papéis de data, e `valor_real` fica NULL até o período-alvo terminar; uma execução posterior preenche-o e reescreve só as linhas que mudaram (I36).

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
    [`fact_opiniao_atributo`], [transacional agregado à semana], [atributo × semana, só as combinações com reviews], [`n_reviews`, `n_produtos`, `soma_notas`, `n_positivas`, `n_verificadas`, `n_reviews_vestuario_semana` (aditivas entre semanas, exceto `n_produtos`)], [taxas na vista `vw_opiniao_atributo`], [6~433],
    [`fact_tendencia_atributo`], [derivado (instantâneo periódico)], [atributo × semana], [pares ativos, unidades nos pares ativos, intensidade, crescimento homólogo, #emph[momentum], aceleração, #emph[z]-score], [`cobertura_suficiente`, `alerta`\; `interesse_homologo_gt` (descritivo)], [13~685],
    [`fact_previsao`], [derivado; comporta-se como instantâneo acumulado], [modelo × (produto #strong[ou] atributo) × data de origem × início do alvo], [`valor_previsto`, `valor_real`, `percentil_previsto`], [`classe_alerta`, `horizonte_semanas`, `medida`\; datas de corte do treino e de fim do alvo], [9~435 (produto) + 47~446 (atributo)],
  )]

] <tab-5-6>
Todos os factos guardam o `execucao_id` da carga que escreveu cada linha. Isto dá linhagem até ao registo de `ctl.execucao` (RC5), e uma linha só é reescrita quando algum valor muda (I36).

A #ref(<tab-a-aditividade>), no #ref(<anexo-a>), diz para cada medida se é aditiva, semiaditiva ou não aditiva e como se agrega sem erro: por exemplo, a intensidade recalcula-se a partir das unidades e dos pares ativos, e não pela média das intensidades. Os esquemas em DFM (#ref(<fig-5-dfm-internos>, supplement: [Figuras]) a #ref(<fig-5-dfm-analiticos>, supplement: none)) mostram as mesmas restrições no desenho.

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

=== Opinião online: contagens no facto e taxas na vista
`fact_opiniao_atributo` guarda só #strong[contagens e somas], sem taxas: contagens de reviews, de produtos, de notas positivas (4 ou 5 estrelas) e de compras verificadas, a soma das notas e o total de reviews de vestuário da semana, que é o denominador da quota. Somam-se entre semanas (exceto `n_produtos`), mas não entre atributos: uma review pode corresponder a vários termos, e o denominador repete-se em todos os atributos da semana (#ref(<tab-a-aditividade>) e #ref(<fig-5-dfm-externos>)). O comentário SQL da tabela, transcrito no #ref(<anexo-a>), chama-lhes «aditivas» no sentido destas somas entre semanas. A nota média, as percentagens e a quota (reviews do atributo ÷ reviews de vestuário da semana) são calculadas na vista `dw.vw_opiniao_atributo`.

O porquê: uma agregação por mês ou por período tem de somar as medidas e só depois dividir. Se as taxas estivessem no facto, como previa o desenho inicial do ADR-0019, a agregação faria médias de médias. Como o facto só tem linhas nas semanas com reviews do atributo, o denominador de um período soma-se sobre todas as semanas do período, e não só sobre as linhas do atributo. A quota normaliza o crescimento da própria plataforma, que não tem nada a ver com a procura da ZAZA. `n_produtos` é a única medida não aditiva entre semanas, porque o mesmo produto pode ter reviews em várias.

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

Guardar os dois níveis no mesmo facto é um #strong[desvio deliberado] à regra de um só grão por facto (Kimball & Ross, 2013): `fact_previsao` tem dois grãos, e `valor_previsto` está em duas unidades, indicadas pela `medida`. A alternativa, dois factos de previsão, daria um grão inequívoco, mas duplicaria a lógica de avaliação e os dashboards, e os dois registariam o mesmo processo: comparar o previsto com o observado, com os mesmos papéis de data e o mesmo catálogo de modelos (ADR-0006). O risco aceite é somar ou comparar os dois níveis por engano. A restrição `CHECK` e os três testes que o controlam estão na #ref(<tab-5-desvios>). As métricas são calculadas, por nível, pela mesma vista, `vw_avaliacao_modelo`.

=== Vistas
O esquema `dw` contém onze vistas, sem tabelas de agregados redundantes:

- #strong[`vw_avaliacao_modelo`:] métricas de avaliação por nível.
- #strong[Nove vistas para os dashboards:]
  - talões e relatório semanais por atributo, em #strong[vistas separadas]\;
  - comparação de modelos com o rótulo de validade;
  - qualidade dos dados agregada (quarentena, cargas e watermarks, em três vistas);
  - `vw_loja_semana`: talões, reposições e produtos em alerta por loja e semana, para o planeamento da reposição (RSD7; ADR-0020). Junta talões e reposições, mas nunca o relatório, e não tem identificadores de clientes. Não é materializada (ADR-0020; #ref(<sec-7-7>)).
  - `vw_execucoes_falhadas` e `vw_monitorizacao_modelo`, do script 18 (ADR-0025): as execuções falhadas ou presas, para o aviso passivo de falhas (RO7), e as janelas de origens com o erro do modelo e a deriva, para a monitorização retrospetiva (RM7).
- #strong[`vw_opiniao_atributo`:] taxas da opinião online, fora do Metabase.

As vistas de qualidade leem o esquema `ctl` com os privilégios do dono e devolvem apenas contagens. Assim, o utilizador dos dashboards não acede aos registos de quarentena (RC6).

== Principais decisões de modelação
<sec-5-8>
A #ref(<tab-5-7>) resume as decisões de modelação, com o requisito que justifica cada uma (#ref(<cap-4>)) e as alternativas rejeitadas, tiradas dos ADR. Os identificadores D, C e I remetem para o registo histórico das decisões da implementação. Uma decisão marcada «reconstruída» não foi comparada na altura: a alternativa foi analisada depois, para este relatório. A #ref(<tab-5-desvios>) junta os dois desvios deliberados ao modelo de Kimball e os controlos que os acompanham.

#figure(kind: table, caption: [Decisões de modelação: porquê, alternativas rejeitadas e registo])[

#align(center)[#table(
    columns: (1.25fr, 1.35fr, 1.7fr, 0.75fr),
    align: (left,left,left,left,),
    table.header([Decisão], [Porquê (requisito)], [Alternativas rejeitadas], [Registo],),
    table.hline(),
    [Sistema operacional simulado numa base relacional própria, separada do DW e sem ligação direta], [reproduz o cenário OLTP → DW; a análise não afeta a origem; integração explícita (RO3)], [um só PostgreSQL com transformações em SQL (ELT): mistura os dois sistemas; CSV diretamente no DW: sem extração incremental], [ADR-0001; D1, I15],
    [Reviews em MongoDB, entre os ficheiros e o DW], [variedade de sistemas pedida pelo entregável 5, que decidiu; a forma dos documentos (esquema variável) torna a escolha adequada (#ref(<tab-5-criterios-mongodb>))], [JSONB no PostgreSQL: mais simples e chegaria, mas um só tipo de base; JSON Lines lidos pelo ETL: documentos não consultáveis], [ADR-0019],
    [Origem com os problemas de qualidade preservados], [o tratamento pertence à integração e fica rastreado em quarentena (RC1)], [limpar à entrada, em silêncio: perde-se a evidência], [ADR-0013; I13],
    [Cinco camadas num só PostgreSQL, persistentes ou transitórias conforme a função], [rastreabilidade (RC4, RC5) e reprocessamento a partir da `raw`, testado em bases temporárias (E50); separação entre dados publicados e intermédios], [medalhão em ficheiros Parquet com DuckDB: duas tecnologias e menos restrições; Data Vault: complexidade desproporcionada], [ADR-0002; I16, I31],
    [Modelo dimensional carregado diretamente a partir da `stg`, sem armazém normalizado intermédio], [as dimensões conformadas já integram os factos (#ref(<tab-5-4>)); uma só área de análise, a procura], [Inmon: armazém empresarial em 3FN com #emph[data marts] dependentes (Kimball & Ross, 2013, pp. 28--29); mais uma camada a manter e a reconciliar, quase igual à origem, que já está em 3FN], [ADR-0002 (nota de 2026-12-14); reconstruída],
    [Compras ao nível da linha de talão], [preserva o detalhe e a reconciliação linha a linha (RC4)], [agregar a semana × produto × loja: perde a linha e a linhagem], [ADR-0006; D8],
    [Uma única dimensão de tempo diária; factos semanais na segunda-feira], [as semanas ISO ficam na própria `dim_data`], [uma `dim_semana` separada (desenho inicial): grão exato, mas uma segunda dimensão de tempo a conformar (#ref(<tab-5-desvios>))], [I19],
    [Membros −1/−2 em vez de chaves nulas, só onde necessários], [integridade referencial completa; valores inválidos noutras dimensões vão para quarentena], [chaves nulas nos factos], [ADR-0006; I20],
    [Dimensões sem preço, agregados, `release_date` ou pertença ao relatório], [dependem do subconjunto selecionado ou de dados futuros (RC2)], [---], [ADR-0009; I21, I22],
    [SCD tipo 1 em todas as dimensões, com as versões do produto na `raw` (#ref(<tab-5-scd>))], [a dimensão mostra o estado da última carga; os modelos recalculam a data de lançamento a partir dos factos (RC2)], [tipo 2 na `dim_produto`: versões que nenhum consumidor pede e uma versão a escolher em cada junção], [ADR-0002; I31; reconstruída],
    [Talões e relatório em factos separados, com medidas de nomes distintos], [fontes sobrepostas e com cobertura diferente: nunca se somam (RC7)], [usar o relatório nos modelos: fuga pela seleção; combinar as duas: dupla contagem], [ADR-0007; I35],
    [Previsões por produto e por atributo num único facto, com o nível explícito], [mesmo processo analítico; métricas sempre separadas por nível (RC7)], [dois factos de previsão: avaliação e dashboards duplicados], [ADR-0006; C3, I59],
    [Reviews num facto atributo × semana, só com contagens e somas, e taxas na vista], [ligação só por atributo; agregações corretas por período], [taxas no facto (desenho inicial): médias de médias ao agregar], [ADR-0019],
    [Índice do Google Trends guardado na escala da fonte; reescala só nas variáveis do produto], [o DW reconcilia valor a valor com a fonte (RC4); as variáveis não usam a escala futura (RC2)], [descarregar de novo para cada origem: impossível de forma retroativa e reprodutível; retirar o GT dos modelos do produto: apagava a pergunta], [ADR-0021],
    [Painel par × semana e variáveis dos modelos em `ml`, e não em `dw`], [estruturas intermédias e regeneráveis; os factos publicados ficam em `dw`], [---], [I49],
    [Linhagem por `execucao_id` em todos os factos], [cada linha é rastreável até à carga que a produziu (RC5)], [---], [I36],
    [Metabase com acesso só a 17 objetos de `dw`], [acesso mínimo; sem linhas de talão nem identificadores de clientes (RC6, RC8)], [---], [ADR-0012; I68],
  )]

] <tab-5-7>
#figure(kind: table, caption: legenda[Desvios deliberados ao modelo de Kimball: risco aceite e controlo][(o porquê e a alternativa rejeitada de cada desvio estão na #ref(<tab-5-7>)).])[

#align(center)[#table(
    columns: (1.2fr, 1.4fr, 2fr),
    align: (left,left,left,),
    table.header([Desvio], [Risco aceite], [Controlo],),
    table.hline(),
    [`fact_previsao` com dois grãos (produto ou atributo) e `valor_previsto` em duas unidades], [somar ou comparar os dois níveis por engano], [`CHECK` em `database/dw/08_factos_analiticos.sql:75`\; `test_niveis_de_previsao_nunca_misturados`\; `test_fact_previsao_nivel_produto` e `test_fact_previsao_nivel_atributo`\; métricas sempre por nível],
    [`dim_data` diária referenciada por factos semanais, na segunda-feira (I19)], [agregar um facto semanal por um atributo do dia ou do calendário civil (dia da semana, feriado, mês, trimestre), que descreve a segunda-feira e não a semana], [regra: os factos semanais agregam-se só por `ano_iso`, `semana_iso` ou `inicio_semana`. Não há teste automático; uma verificação só de leitura confirma que nenhuma consulta publicada usa esses atributos (`database/queries/` e vistas do `dw`; `docs/auditoria/2026-12-14-excelencia/e06_modelacao_dimensional.py`)],
  )]

] <tab-5-desvios>
#strong[Diferenças face ao desenho inicial.] A proposta inicial previa 10 factos e uma dimensão de semana. No plano de implementação, as estruturas intermédias passaram para `ml`, os alertas foram integrados em `fact_previsao` e a avaliação tornou-se uma vista (#ref(<sec-3-2>)).

== Verificação do modelo
<sec-5-9>
A correção dos sistemas de dados foi verificada de quatro formas:

#strong[\1. Testes de aceitação por fase] (RM4). Verificam a estrutura (chaves primárias e estrangeiras, índices, camadas), as contagens e as quantidades face à origem, os membros especiais, a ausência de colunas proibidas nas dimensões e a separação entre as bases.

#strong[\2. Reconciliação ficheiros → origem → DW] na auditoria técnica global (Fase 8), com scripts que não reutilizam o código do ETL: os talões coincidem #strong[linha a linha] (3~150~684 linhas, 0 diferenças), e as restantes diferenças são as das regras de qualidade (#ref(<tab-6-15>), #ref(<sec-6-8>)).

#strong[\3. Verificação das reviews] (`verificar_fase9`, 14/14), do MongoDB à `raw` e ao facto (#ref(<sec-6-reviews>)).

#strong[\4. Comparação entre ambientes:] o DW do computador do grupo é igual ao do ambiente de desenvolvimento nas contagens e somas (#ref(<sec-8-5>)).

#strong[Escalabilidade.] O volume cabe num único computador. O caminho de escala, com a carga medida hoje e o primeiro limite de cada componente, incluindo o DW e a `raw`, está na #ref(<tab-1-4>). A partição horizontal do MongoDB (#emph[sharding]) só se justificaria quando o conjunto de trabalho deixasse de caber num nó; o modelo dimensional e as regras de qualidade não mudariam.

O dicionário de dados completo fica no #ref(<anexo-a>).
