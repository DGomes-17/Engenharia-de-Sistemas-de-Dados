// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap1_introducao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Revisto a 2026-12-11 com o sistema entregue e a execução final de 2026-12-10 (auditoria final, Bloco 4).
// Revisto a 2026-12-15 com as experiências pré-registadas P-09, P-11 e P-12 (docs/auditoria/2026-12-14-excelencia/resultados_*.md) e o RO7, RM7, RM8 (ADR-0024, ADR-0025).
#import "../zaza.typ": *
// Código em linha: o hífen que abre uma opção («-m», «--registar») não fica sozinho no fim da linha.
#show raw.where(block: false): it => { show regex("(^|\s)--?\w"): m => m.text.replace("-", "-\u{2060}"); it }

= Introdução
<cap-1>
== Contexto
<sec-1-1>
No retalho de moda de ciclo rápido (#emph[fast fashion]), as coleções renovam-se várias vezes por estação. Grande parte dos produtos à venda é nova e não tem histórico de vendas próprio. As decisões sobre quanto repor, que produtos reforçar e que atributos (categorias, cores, tecidos) privilegiar têm de ser tomadas cedo, com pouca informação. Um erro traduz-se em ruturas ou em excesso de stock. Skenderi et al. (2022) descrevem este problema como a previsão da procura de produtos novos a partir de uma observação curta do início das vendas.

Neste contexto, dois tipos de informação podem ajudar:

- #strong[Sinais precoces internos:] as primeiras semanas de vendas de um produto, ou a evolução recente da procura de um atributo.
- #strong[Sinais externos:] o interesse de pesquisa na Internet ou a opinião dos consumidores em lojas online, que poderiam antecipar a procura.

Este trabalho constrói um sistema de dados que integra as duas fontes e avalia, com dados reais, se esses sinais ajudam de facto a detetar tendências e a prever a procura.

=== Trabalho relacionado e posição do grupo
Três linhas de trabalho tocam as decisões centrais deste projeto. Em cada uma, diz-se o que a literatura faz e, no fim, a posição do grupo.

#strong[Decidir com as primeiras vendas.] Reagir às primeiras vendas de um produto de moda é uma ideia conhecida. Fisher e Raman (1996) modelam a resposta rápida (#emph[quick response]): com prazos de produção curtos, parte da produção da estação só se decide depois de observar as primeiras vendas. Numa empresa de vestuário de esqui, a resposta otimizada aumentou o lucro face à resposta informal que a empresa usava. #emph[Posição do grupo:] a deteção precoce segue a mesma ideia, mas apoia a revisão e a reposição, não a produção (cenário S1, #ref(<tab-1-5>)). A janela de 14 dias não vem deste artigo: foi escolhida na análise exploratória (#ref(<sec-1-3>)).

#strong[Modelos multimodais.] Na previsão de produtos novos de moda, os autores do Visuelle 2.0 juntam imagens, texto e séries externas. O conjunto de dados inclui as imagens dos produtos para esse fim (Skenderi et al., 2022), e o GTM-Transformer prevê as vendas de produtos ainda sem vendas a partir da imagem, dos atributos textuais e do Google Trends (Skenderi et al., 2024). #emph[Posição do grupo:] os modelos usam só dados tabulares (talões, atributos e índices), correm em CPU e são comparados com uma regra simples sobre os mesmos talões (#ref(<sec-7-robustez>)). As imagens ficaram fora (D-01b), porque as fontes de três naturezas já cobriam a variedade pedida (#ref(<tab-3-decisoes>), #ref(<tab-9-3>)). Os resultados também não se comparam com os dos autores, porque o protocolo é outro (#ref(<sec-9-5>)).

#strong[Sinais externos.] Usar o interesse de pesquisa para estimar a procura tem uma referência clássica em Choi e Varian (2012), que o usam para «prever o presente» de indicadores agregados. Na moda, os dois trabalhos que o artigo do Visuelle 2.0 cita como prova são uma previsão da própria série de pesquisa (Silva et al., 2019) e o GTM-Transformer (#ref(<sec-7-6>)). #emph[Posição do grupo:] o Google Trends e as reviews entraram como hipóteses a testar, com as regras de leitura registadas antes da execução final (P-04 e P-07, #ref(<tab-7-leituras>)), e não como sinais assumidos.

== A ZAZA e os dados da Nuna Lie (Visuelle 2.0)
<sec-1-2>
=== A empresa idealizada
O enunciado pede uma empresa a idealizar. A nossa é a #strong[ZAZA]: uma cadeia de moda #emph[fast fashion], com lojas físicas e loja online, que precisa de detetar cedo o que vai vender. A ZAZA não existe. Para a alimentar com dados realistas, o sistema usa vendas reais de outra empresa (ADR-0017):

- a #strong[Nuna Lie], uma retalhista italiana de #emph[fast fashion], é a origem real dos dados;
- o #strong[Visuelle 2.0] é o conjunto de dados que os publica (Skenderi et al., 2022).

A separação tem duas razões. Cumpre o enunciado, que pede uma empresa idealizada. E evita apresentar uma marca real como o nosso caso: a Nuna Lie não foi contactada, e os seus dados são usados como dados de investigação, com citação (#ref(<sec-2-4>)). As necessidades, os perfis e os requisitos da ZAZA foram inferidos dos dados e do enunciado, sem validação por uma empresa (#ref(<cap-4>)). Os nomes técnicos das bases (`visuelle_*`) mantêm o nome do conjunto de dados, porque descrevem a origem dos dados.

Os dados só têm lojas físicas. A loja online faz parte do cenário da ZAZA, mas não tem dados no sistema e fica fora do âmbito (#ref(<sec-1-5>)).

=== Os dados
O #strong[Visuelle 2.0] foi publicado por Skenderi et al. (2022) como referência (#emph[benchmark]) para a previsão de vendas de produtos de moda. Contém dados reais da Nuna Lie das estações de 2017 a 2019:

- vendas semanais;
- reposições;
- preços e descontos normalizados;
- compras de clientes com cartão de fidelização;
- séries do Google Trends para os atributos dos produtos;
- imagens dos produtos;
- dados meteorológicos.

O artigo propõe, entre outras, uma tarefa de previsão das vendas de um produto novo a partir das suas primeiras semanas. A deteção precoce deste trabalho (#ref(<cap-7>)) segue a mesma ideia, mas com fontes e regras de disponibilidade próprias.

Do Visuelle 2.0, o sistema usa #strong[cinco ficheiros] (#ref(<tab-5-1>), #ref(<cap-5>)):

- quatro representam o sistema operacional da ZAZA: talões de clientes fidelizados, relatório de vendas, preços e descontos, reposições;
- o quinto, com as séries do Google Trends, é a primeira fonte externa. Faz parte do próprio Visuelle 2.0: as séries não foram obtidas pelo projeto através de uma API nem recolhidas em tempo real.

A estes junta-se uma #strong[segunda fonte externa, de outra natureza]: as reviews e os metadados de produtos de moda do Amazon Reviews 2023, categoria Amazon_Fashion (Hou et al., 2024). São documentos JSON Lines, com campos aninhados que mudam de produto para produto, guardados em MongoDB (ADR-0019). Vêm de outro mercado (os EUA) e não têm chaves comuns com o catálogo. Por isso, ligam-se aos produtos da ZAZA só por atributo (categoria, cor e tecido), um pressuposto documentado. Entraram com a decisão D-01a da auditoria de 08/11/2026, para cobrir a diversidade estrutural que o enunciado pede (#ref(<sec-1-5v>)).

Ficaram fora do sistema:

- as imagens (D9; a decisão D-01b, que as propunha como fonte não estruturada, foi fechada como «não fazer»);
- os ficheiros de treino e teste do #emph[benchmark]\;
- os dados meteorológicos. Foram testados na análise exploratória sem ganho e não foram integrados (D10).

#strong[Ordem de grandeza dos dados.] O artigo descreve 5~355 produtos, 110 lojas e seis estações, de 2017 a 2019 (Skenderi et al., 2022). As contagens feitas pelo projeto nos ficheiros utilizados (#ref(<cap-5>)) são:

- 5~577 produtos e 129 lojas;
- cerca de 3,2 milhões de linhas de talão, de dezembro de 2016 a junho de 2021;
- cerca de 950 mil reposições semanais;
- 106~850 pares produto × loja no relatório de vendas;
- 96 séries semanais do Google Trends, de outubro de 2015 a dezembro de 2019;
- 1~276~674 reviews da Amazon, de 448~080 produtos, na janela do Visuelle (31/10/2016 a 23/02/2020).

Nos ficheiros, os números do artigo coincidem com os do relatório de vendas: 110 lojas e 5~355 produtos com atributos. As 129 lojas e os 5~577 produtos resultam da união com os talões, que incluem mais 19 lojas e 222 produtos sem atributos.

Há duas características dos dados que condicionam todo o trabalho:

+ #strong[Nenhuma fonte representa o total de vendas.] Os talões cobrem só os clientes com cartão. O relatório de vendas é um subconjunto selecionado de pares produto × loja.
+ #strong[Não há valores monetários absolutos.] Os preços estão normalizados, por isso os dados não permitem calcular com rigor receitas, margens ou benefícios financeiros.

=== Porquê este caso
Antes de escolher, o grupo comparou quatro conjuntos de dados públicos com o Visuelle 2.0 (outubro de 2026). A comparação usou a descrição publicada de cada conjunto, sem descarregar nenhum deles; as datas de consulta nas referências são as desta revisão (dezembro de 2026). Os critérios saíram do enunciado e do problema:

+ retalho especializado;
+ procura observada por produto e por loja, com stock e reposições, para normalizar as tendências pelo sortido;
+ produtos novos com ciclo de vida curto, onde a deteção precoce faz sentido;
+ uma fonte externa já ligada aos produtos;
+ dados reais, num período sem o efeito da pandemia de COVID-19, e acesso por um canal oficial.

#figure(kind: table, caption: [Alternativas avaliadas para o caso])[

#align(center)[#table(
    columns: (auto, 1fr, 1fr),
    align: (left,left,left,),
    table.header([Conjunto de dados], [Domínio e conteúdo], [Porque não serve, ou porque serve],),
    table.hline(),
    [REES46 (cosmética e multicategoria)], [eventos de navegação e compra de lojas online (Kechinov, 2019, 2020)], [sem lojas físicas, stock nem reposições; sem fonte externa associada; cobre poucos meses],
    [Olist], [encomendas de um #emph[marketplace] brasileiro, com avaliações dos clientes (Olist & Sionek, 2018)], [não é um retalhista especializado (muitos vendedores e categorias); sem stock nem reposições],
    [H&M], [transações de clientes de uma cadeia de moda, com artigos e clientes (H&M Group, 2022)], [sem lojas, stock, descontos nem fonte externa; o período inclui a pandemia],
    [M5], [vendas diárias da Walmart, uma cadeia generalista dos EUA (Makridakis et al., 2022)], [retalho generalista; sem compras por cliente nem lançamentos com ciclo de vida curto],
    [#strong[Visuelle 2.0] (escolhido)], [vendas reais de uma cadeia de moda especializada: talões de clientes fidelizados, relatório de vendas, reposições, descontos e Google Trends por atributo], [cumpre os cinco critérios; em contrapartida, volume moderado, preços normalizados e licença não declarada],
  )]

] <tab-1-2>
O Visuelle 2.0 é o único que cumpre os cinco critérios. O preço da escolha é conhecido e fica declarado: o volume é moderado (#ref(<sec-1-5v>)), os preços estão normalizados e a página do conjunto de dados não declara uma licença (#ref(<sec-2-4>)). O grupo rejeitou também gerar comentários sintéticos de clientes: qualquer antecedência encontrada seria a que lá fosse posta (D10).

== Motivação e problema
<sec-1-3>
O problema proposto tem duas partes:

+ #strong[Deteção precoce de tendências.] Identificar cedo que produtos e que atributos estão a ganhar ou a perder procura, incluindo situações fora do normal.
+ #strong[Previsão da procura.] Prever a procura de curto prazo por atributo (a 1, 4 e 8 semanas) e o resto do ciclo de vida de cada produto a partir das suas primeiras semanas.

Para isso, é preciso integrar fontes heterogéneas:

- #strong[na estrutura:] tabelas com esquema fixo, séries temporais e documentos JSON com esquema variável;
- #strong[na origem:] sistema interno, fornecedor de dados de pesquisa e #emph[marketplace] de outro mercado;
- #strong[no canal:] base de dados relacional, ficheiro e base documental;
- #strong[no grão:] linha de talão, semana do ciclo de vida, semana ISO, termo × semana, review individual;
- #strong[na semântica:] unidades vendidas, unidades repostas, índice relativo de pesquisa, nota e texto de opinião.

Também é preciso impedir que algum modelo use informação que ainda não existia no momento da previsão.

#strong[A análise exploratória deu motivação concreta ao desenho.] Feita antes da implementação (`notebooks/analise_exploratoria/`), mostrou que:

- os talões dos primeiros 14 dias melhoram a previsão do resto do ciclo de vida de um produto;
- o momentum recente dos talões melhora uma previsão sazonal ingénua a curto prazo;
- o Google Trends não mostrou efeito, nem nos testes placebo nem como variável de previsão.

Estes resultados exploratórios, obtidos sobretudo com dados de 2019, orientaram escolhas do desenho. Por isso, a avaliação dos modelos nesse mesmo período não é uma validação independente (#ref(<cap-7>)). O sistema foi desenhado para verificar estes resultados de forma reprodutível, sem informação futura. Para reduzir este risco, a deteção foi avaliada também em quatro cortes de 2018 nunca usados no desenho, com hipóteses registadas antes da execução (#ref(<cap-7>)). A previsão por atributo foi avaliada, da mesma forma, no 2.º semestre de 2018, um período nunca usado como teste, mas que foi treino das previsões de 2019 (P-09): aí, o ganho do momentum não se repetiu (#ref(<sec-7-3>)). O Google Trends e, mais tarde, as reviews entraram como hipóteses a testar, não como sinais assumidos.

== Enquadramento de big data: os 5 V
<sec-1-5v>
O enunciado situa o caso num cenário de #emph[big data], com «grandes volumes» e «diversidade e volatilidade» dos dados (Universidade do Minho, 2026a). As dimensões vêm da literatura sobre #emph[big data]: aos três V iniciais (volume, variedade e velocidade) juntaram-se depois outras, como a veracidade, a variabilidade e o valor (Gandomi & Haider, 2015). Os mesmos autores notam que o tamanho é a primeira dimensão lembrada e, por vezes, a única. Este trabalho usa cinco: os três iniciais, a veracidade e o valor. O volume do Visuelle 2.0 é real, mas moderado: cabe num computador. O enquadramento não o esconde e assenta noutros três V:

- #strong[variedade:] dados estruturados, semiestruturados e séries externas, em dois sistemas de base de dados;
- #strong[veracidade:] regras de qualidade e quarentena;
- #strong[valor:] medido com os mesmos cuidados que os modelos, incluindo os resultados negativos.

A #strong[velocidade] é emulada e medida em micro-lotes semanais (decisão D-02). A #ref(<tab-1-3>) separa, para cada V, o que é real do que é emulado ou fica fora. Os números são os da execução final de 10/12/2026, salvo indicação.

#figure(kind: table, caption: [Os 5 V: o que é real e o que é emulado ou fica fora])[

#align(center)[#table(
    columns: (auto, 1.6fr, 1fr),
    align: (left,left,left,),
    table.header([V], [O que é real], [O que é emulado ou fica fora],),
    table.hline(),
    [#strong[Volume]], [#strong[Origem:] 863 MB, com 3~184~162 linhas de talões, 949~766 reposições, 1~282~200 linhas do relatório de vendas e outras tantas de descontos; 5~577 produtos, 129 lojas e 665~285 clientes. #strong[DW:] 2,6 GB, dos quais 1,4 GB na camada `raw`. #strong[Reviews:] 1~276~674, de 448~080 produtos, no MongoDB (890 MB em disco, medido a 09/11/2026). #strong[Google Trends:] 220 semanas × 96 termos. #strong[P-20:] volumes medidos a 2026-12-15: DW 2,6 GB (1~479 MB na `raw`, 721 MB na `dw`, 393 MB na `ml`, 17 MB na `ctl` e 0,8 MB na `stg`); base de demonstração 1,5 GB; base da aplicação do Metabase 24 MB; origem 863 MB; MongoDB com 890 MB em disco (639 MB de dados comprimidos e 251 MB de índices). Os fatores face às entradas estão a seguir à tabela.], [Não são #emph[terabytes]. O crescimento a 10× e a 100× fica estimado a partir das medições atuais, não demonstrado (#ref(<tab-1-4>)).],
    [#strong[Velocidade]], [#strong[Incrementos reais:] cada carga traz só a janela entre o #emph[watermark] e a data de referência. #strong[Micro-lote de uma semana de negócio:] lê 62 a 67 mil linhas nas fontes de factos (cerca de 23 mil de talões). O ETL demora 13 a 14 s; com as tendências, cerca de 52 s; com a deteção precoce, 232 s.], [#strong[O fluxo é emulado:] a data de referência avança semana a semana, numa base de demonstração separada; não há #emph[streaming] nem captura de alterações (CDC). O CDC com Debezium e Kafka fica descrito como evolução para produção.],
    [#strong[Variedade]], [#strong[Estruturados:] quatro CSV internos com esquema fixo. #strong[Série temporal externa:] o Google Trends, num CSV largo convertido para longo. #strong[Semiestruturados:] as reviews em JSON Lines, com campos aninhados e variáveis. #strong[Não estruturado:] o texto livre dos produtos da Amazon, tratado por pesquisa de termos. #strong[Dois modelos de dados:] relacional (PostgreSQL) e documental (MongoDB).], [O texto das reviews fica guardado no MongoDB, mas não é analisado (nem sentimento, nem modelos de linguagem). A nota é agregada no facto, mas só a quota de reviews foi testada como sinal: junta ao momentum, melhora o MAE em 0 das 9 combinações (#ref(<sec-7-reviews>)). Isto não prova que o texto seja inútil: ficou fora do âmbito, como dívida aceite (ADR-0003). As imagens do Visuelle ficaram fora (D-01b).],
    [#strong[Veracidade]], [#strong[Quarentena:] 13 regras de qualidade (Q01 a Q13), com 14~631 registos. Os maiores grupos são 11~013 reviews repetidas (Q11), 3~381 unidades negativas no relatório (Q01) e 222 produtos sem atributos (Q07). #strong[Clientes anómalos:] 3, por lista fechada. #strong[Ligação das reviews por atributo:] 96% de precisão, IC de 95% [90,2; 98,4], numa amostra de 100, marcada a 10/11/2026, antes da recarga de 10/12. #strong[Regras anti-fuga:] a base de demonstração, só com dados até 28/10/2019, reproduz exatamente as 71 previsões do M2 dessa semana feitas no DW principal.], [A ligação por atributo é um pressuposto. As reviews medem a opinião online, não a procura dos clientes da ZAZA.],
    [#strong[Valor]], [#strong[Deteção precoce:] ao dia 14, nos cortes de 2019, o M2 ordena os produtos como a regra sem modelo depois de mais 14 dias de vendas (estimativa pontual; #ref(<sec-7-antecedencia>)). Os alertas acertam no top-10% em 33,1% dos casos, contra 10% ao acaso. #strong[Previsão:] a 1 semana, nas origens de 2019, que orientaram o desenho, o momentum dos talões melhora o MAE da categoria em 12% face ao sazonal ingénuo. #strong[Alertas por atributo:] persistem 3,7 a 4 vezes mais do que a taxa de base.], [#strong[Resultados negativos, com o mesmo destaque:] o Google Trends e as reviews não melhoram a previsão. O ganho do momentum a 1 semana não se repete no 2.º semestre de 2018 (P-09, 15/12/2026) nem de dezembro de 2019 a fevereiro de 2020. Nos cortes de 2018, nunca usados no desenho, a regra sem modelo fica à frente do M2 no top-10%. #strong[Sem efeito no negócio medido:] não há margens nem decisões tomadas com o sistema.],
  )]

] <tab-1-3>
#strong[Volume face às entradas (P-20, 15/12/2026).] Fator de amplificação face às entradas: a `raw` dos CSV ocupa 4,6 vezes os 154,5 MB dos CSV; a `raw` das reviews ocupa 1,6 vezes os 516,7 MB dos JSONL comprimidos com gzip (um fator que não se compara com o dos CSV, porque a entrada vem comprimida); o DW inteiro ocupa 4,1 vezes a soma das duas entradas (671,2 MB); a origem, 5,9 vezes os CSV; e o MongoDB (dados e índices em disco), 1,8 vezes os JSONL comprimidos. Decomposição medida: os índices ocupam 1~000 MB do DW (38,2%); a `ml.painel_par_semana` ocupa 391 MB; as 6 tabelas `raw` de cópias por execução têm 3~119~561 linhas, de 4 execuções, das quais 1~842~887 da última execução de cada tabela. Nos volumes da #ref(<tab-1-3>), 1 MB = 2#super[20] B; as entradas (154,5 e 516,7 MB) estão em MB decimais (10#super[6] B), como nos manifestos, e os fatores dividem bytes por bytes. Os volumes por camada já eram conhecidos (DW de 10/12, esquemas vistos a 14/12 no registo e MongoDB da Fase 9) e repetem-se; os fatores e a decomposição são novos. Uma máquina, uma data e uma execução; pormenor no #ref(<anexo-h>) (H.7).

#strong[Porquê emular a velocidade e não montar um fluxo.] As decisões de reposição da ZAZA são semanais (#ref(<sec-1-cenarios>)). Um micro-lote por semana de negócio dá a latência de que essas decisões precisam, com o mesmo ETL incremental, numa base separada (`visuelle_dw_demo`) que nunca toca no DW principal. Um fluxo com Kafka e Debezium traria dois a três serviços novos e mais memória, sem mudar nenhuma decisão (ADR-0005). A medição tem um limite: foi feita numa só máquina (Windows 11, 31,6 GB de RAM), com outros programas abertos.

#strong[Porquê um segundo sistema de base de dados.] As reviews são documentos com esquema variável, e o ETL leva para o DW só um facto agregado por atributo e semana. Um JSONB no PostgreSQL também os guardaria, chegaria para este volume e seria mais simples de operar. Escolheu-se o MongoDB porque o entregável 5 pede os tipos de sistemas de dados adequados a cada fonte, e essa diversidade pesou mais do que o custo de mais um serviço (ADR-0019). A forma dos documentos torna a escolha adequada, e a escalabilidade horizontal fica descrita, não demonstrada (#ref(<sec-5-mongodb>)).

#strong[Classificação das fontes.] As fontes classificam-se pelo modelo de dados, não pelo formato do ficheiro nem pela qualidade dos valores (proposta P-02). Valores impossíveis, como unidades negativas, são um problema de veracidade, tratado pelas regras de qualidade; não mudam a natureza da fonte (#ref(<cap-5>)).

=== Escalabilidade
O sistema não foi posto à prova com mais volume do que o do Visuelle 2.0. Com estes dados, a P-19 (18/12/2026) mediu a semana com mais talões, a memória da carga inicial a 5 datas de referência e o custo dos incrementos (#ref(<anexo-h>), H.8). A #ref(<tab-1-4>) parte do que foi medido com o volume atual e diz, para cada componente, o que cresce, onde aparece o primeiro limite, como se mitiga e quando agir. A 10× (cerca de 30 milhões de linhas de talões) e a 100×, os valores são estimativas lineares, não medições.

#figure(kind: table, caption: legenda[Caminho de escala: carga medida hoje e primeiro limite de cada componente][(«≈»: estimativa linear, não medida; cálculos e contagens em `docs/auditoria/2026-12-14-excelencia/e16_escala.py`, com a saída de 15/12/2026; medições de escala da P-19, de 18/12/2026, no #ref(<anexo-h>), H.8).])[

#align(center)[#table(
    columns: (1.2fr, 1.9fr, 0.75fr, 1.1fr, 1.2fr, 0.95fr, 0.9fr),
    align: (left,left,left,left,left,left,left,),
    table.header([Componente], [Carga hoje (medida)], [O que cresce], [Primeiro limite], [Mitigação], [Já existe?], [Gatilho],),
    table.hline(),
    [Carga inicial (factos internos)], [pico de 1~596 MB num só processo Python com os 3~150~685 talões lidos a 2020-02-24, e de 451 a 1~596 MB nas 5 referências medidas, linear nas linhas (R² = 0,9999; 477 MB por milhão de linhas; P-19, 18/12/2026, `PeakWorkingSetSize` do próprio processo). Não é comparável com os 1~439 MB de 08/11/2026, uma soma amostrada de vários processos noutra stack. A janela inteira passa por um #emph[buffer] e um #emph[DataFrame], e o carregador copia-a outra vez], [toda a janela, de uma vez], [a reta chegaria a 8 GB com ≈ 17 milhões de linhas de talões (5,4×) e a 16 GB com ≈ 34 milhões (10,8×) (extrapolação linear, não medida)], [carga inicial a uma referência antiga e depois incrementos (por exemplo, mensais), sem código novo], [sim: equivalência à carga única testada (#ref(<sec-6-8>)); é o que fazem os micro-lotes; na P-19, 15 incrementos a partir de 2019-01-07 (de 4 semanas e o último de 3) chegaram aos mesmos 3~150~684 talões], [uma carga inicial maior do que a de hoje],
    [ETL incremental (semana)], [13 a 14 s para 62 a 67 mil linhas (10/12/2026, #ref(<tab-7-microlotes>)); ≈ 3 s fixos por fonte (ajuste linear). Na semana de pico (49~475 talões, 2,2 vezes a mediana das 4 anteriores; P-19, 18/12/2026), o passo dos talões demorou 8,2 s, contra 5,0 s (r#sub[tempo] = 1,64): aproximadamente proporcional (H1 confirmada; 1,20 na repetição)], [as linhas da semana], [nenhum próximo: ≈ 28 s a 10× e ≈ 2,8 min a 100×, um limite inferior (declive da carga inicial, feita sem índices secundários nem chaves estrangeiras); nos incrementos de 4 semanas da P-19, o passo dos talões custa 0,065 s por mil linhas, contra 0,030 s na carga em massa (H3 confirmada)], [a 100×, extrair por blocos, como nas reviews], [`COPY` e uma transação por fonte; blocos só nas reviews (pico de 2,7 para 0,6 GB)], [latência pedida abaixo da semana (ADR-0018)],
    [Análise (por lote)], [tendências em 24 s, deteção em 178 s (#ref(<tab-7-microlotes>)); cada execução reconstrói o painel, e a deteção lê para o pandas o grão produto × loja × dia: 4~521~954 e 2~743~737 linhas no DW principal], [todo o histórico, não só a semana], [o primeiro a pesar: a 10×, ≈ 45 M linhas de painel e ≈ 27 M lidas pela deteção, em cada lote], [agregar no DW as variáveis D1–14 (uma linha por produto); painel incremental], [em parte: o painel e os agregados por atributo já são calculados em SQL], [o lote deixar de terminar antes dos dashboards de segunda-feira (#ref(<sec-1-cenarios>))],
    [Armazenamento (DW e `raw`)], [DW de 2,6 GB, 1,4 GB dos quais na `raw` (10/12/2026); 100 a 140 B por linha de talão (P-03)], [as linhas; na `raw`, cada execução], [a 10×, ≈ 26 GB de DW e ≈ 8 GB de origem: pede um servidor; a `raw` é o ponto fraco], [conservação da `raw` por 13 semanas (P-03), com partição mensal para apagar partições inteiras; não acelera a análise, que lê todo o histórico], [não: a P-03 é proposta; não há partições], [a `raw` passar de metade do DW (já acontece) ou a passagem a produção],
    [Processamento distribuído], [um só nó; num lote, a maior leitura para o Python é a da deteção], [o conjunto de trabalho de cada consulta], [a 100×, ≈ 260 GB de DW (≈ 33 a 44 GB por cópia dos talões): ainda num servidor], [por esta ordem: agregar no motor; armazenamento colunar; só depois distribuir (por exemplo, Spark)], [não], [o conjunto de trabalho, já agregado no motor, exceder um nó (por exemplo, a navegação da loja online: #ref(<fig-4-si-zaza>))],
  )]

] <tab-1-4>
A 10×, os primeiros limites são a carga inicial, que passa toda a janela pela memória, e a análise, que relê todo o histórico em cada lote; o ETL semanal chega, e o armazenamento também, num servidor. A `raw` é o ponto fraco do armazenamento: ocupa 1,4 GB dos 2,6 GB do DW e cresce a cada execução, porque guarda uma cópia fiel de cada extração (P-03, #ref(<sec-2-4>)). A 100×, nenhum componente pede processamento distribuído antes de esgotar a agregação no motor e o armazenamento colunar. O modelo dimensional, as regras de qualidade e a idempotência das cargas não mudam, e a chegada contínua (CDC) é uma questão de velocidade, não de volume (#ref(<tab-1-3>)).

== Cenários aplicacionais da ZAZA
<sec-1-cenarios>
Os cenários seguem o ciclo semanal proposto para a ZAZA (#ref(<sec-2-3>)). À segunda-feira, depois do lote da semana terminada, cada perfil abre os seus dashboards (#ref(<cap-4>), #ref(<cap-7>)). Por exemplo, no lote de 28/10/2019 da demonstração, 71 produtos chegaram ao dia 14 e 14 ficaram em alerta; por atributo, #emph[miniskirt] e #emph[frise] tiveram queda anómala e #emph[satin cotton] subida anómala. A #ref(<tab-1-5>) mostra cinco cenários: quem decide, com que sinal, onde, que ação e com que antecedência.

#figure(kind: table, caption: [Cenários de decisão da ZAZA])[

#align(center)[#table(
    columns: (auto, 0.9fr, 1.2fr, 0.8fr, 1.1fr, 1fr),
    align: (left,left,left,left,left,left,),
    table.header([], [Quem decide], [Sinal], [Dashboard], [Ação], [Antecedência],),
    table.hline(),
    [S1], [planeamento e reposição, com o gestor de categoria], [alerta de aceleração forte do M2 (`P_M2_TALOES`): previsão aos 14 dias acima do percentil 90], [2 (deteção precoce); 7 (por loja)], [reforçar a reposição dos produtos em alerta, depois de rever a lista], [decide ao dia 14 sobre os dias 14 a 83; vale 14 dias de vendas face a esperar],
    [S2], [gestor de categoria], [subida ou queda anómala de uma categoria, cor ou tecido (z-score robusto)], [1 (tendências)], [rever o sortido e as encomendas do atributo; procurar a causa], [na semana seguinte à anomalia],
    [S3], [planeamento e reposição], [previsão a 1 semana da intensidade por atributo (momentum dos talões)], [3 (previsões)], [ajustar as quantidades da reposição semanal por categoria], [1 semana (a 4 e 8 semanas, só na categoria); ganho medido só nas origens de 2019],
    [S4], [marketing e CRM], [talões, relatório de vendas e Google Trends lado a lado], [5 (Google Trends)], [dar contexto às campanhas; não decide quantidades], [nenhuma demonstrada],
    [S5], [engenheiro de dados], [quarentena (Q01 a Q13), estado das cargas, #emph[watermarks] e execuções falhadas por rever], [6 (qualidade)], [corrigir ou reprocessar antes de os outros perfis decidirem], [no mesmo dia, antes da revisão semanal],
  )]

] <tab-1-5>
Cada cenário apoia-se em métricas medidas e tem limites que o utilizador precisa de conhecer (números da execução final, #ref(<cap-7>)):

- #strong[S1.] Nos quatro cortes de 2019, houve 387 alertas avaliáveis e 128 acertaram no top-10% real: precisão de 33,1%, contra 10% ao acaso. Os alertas apanharam 128 dos 190 produtos do top-10% (cobertura de 67,4%, cerca de 2/3). A antecedência equivalente é de 14 dias pelo critério estrito: ao dia 14, o M2 ordena os produtos tão bem como a regra sem modelo (ordenar pelos talões desde o lançamento) ao dia 28. É uma estimativa pontual: na prática, 11 a 14 dias, e o limite inferior de um IC de 95% é 0 dias, porque o IC da diferença M2 − regra no top-10% de 2019 inclui o 0 (#ref(<sec-7-antecedencia>)). #strong[Limites:] dois em cada três alertas são falsos positivos, por isso o alerta prioriza a atenção e não decide sozinho. Nos cortes de 2018, a regra sem modelo fica à frente do M2 no top-10%, por isso a antecedência de 2019 não se repete. E os talões só veem os clientes fidelizados. A quantidade prevista pelo M2 é pontual. Com um intervalo empírico de 80% pelos resíduos fora da dobra (P-12, 15/12/2026), a cobertura média é de 79,8% nos cortes de 2018 (calibrado) e de 74,5% nos de 2019, onde cobre menos do que o nominal, sem assimetria clara (41,7% das falhas acima do intervalo): a ligação à deriva de nível (as coortes de 2019 venderam mais do que o histórico) não se sustenta. O registo já esperava a falta de cobertura em 2019, e os 8 cortes já tinham servido às métricas pontuais. O intervalo não chega aos dashboards.
- #strong[S2.] Houve 192 alertas em 3~775 semanas de atributo avaliadas (5,1%): 77 subidas e 115 quedas. Nas 4 semanas seguintes, o desvio mantém-se com uma frequência 3,7 vezes (subidas) e 4,0 vezes (quedas) maior do que nas semanas sem alerta. Com outros limiares, de |#emph[z]| ≥ 2,00 a |#emph[z]| ≥ 3,50 (P-11, 15/12/2026), a frase «os alertas persistem mais do que a taxa de base» mantém-se nos dois sentidos, em todos os tipos juntos (#emph[lift] mínimo de 3,50); os 14 #emph[lifts] partilham semanas e não têm IC, e a curva descreve dados já vistos: não escolhe um limiar, e o de 3 fica como está. #strong[Limites:] na cor, as subidas quase não persistem (1,2 vezes a taxa de base, com 13 alertas avaliáveis). A utilidade dos alertas para decisões não foi medida.
- #strong[S3.] Nas origens de 2019, a 1 semana, o momentum melhora o MAE face ao sazonal ingénuo em 12,1% na categoria, IC de 95% [6,5; 17,1], 6,0% na cor e 5,2% no tecido, onde o intervalo toca o zero. #strong[Limites:] as origens de 2019 orientaram o desenho, e o ganho não se repete fora delas. No 2.º semestre de 2018 (27 origens; P-09, 15/12/2026), um período nunca usado como teste, mas que serviu de treino às previsões de 2019, o ganho é de +3,4% na categoria, IC de 95% [−3,9; 8,3], −5,9% na cor e −1,4% no tecido. Pela regra registada antes de correr, a hipótese foi #strong[refutada]: o ganho fica demonstrado só nas origens que orientaram o desenho. Quando a regra foi registada, os resultados de 2019 e os de dezembro de 2019 a fevereiro de 2020 já eram conhecidos; o resultado de 2018 também não é uma validação independente. Nas origens de 23/12/2019 a fevereiro de 2020, poucas e nunca usadas antes, o momentum fica atrás do sazonal ingénuo (categoria a 1 semana: −7,7%, com o intervalo a incluir o zero). A previsão é de intensidade (unidades por par ativo), não de unidades, e é pontual: a parte da P-12 sobre os intervalos por atributo não foi executada.
- #strong[S4.] O Google Trends não dá ganho consistente na deteção nem na previsão. As reviews, juntas ao momentum, melhoram o MAE em 0 das 9 combinações de atributo e horizonte. #strong[Limites:] por isso, o dashboard 5 é só descritivo, e as reviews ficam fora dos dashboards (#ref(<cap-7>)).
- #strong[S5.] As 13 regras puseram 14~631 registos em quarentena, sem parar as cargas. Um micro-lote de uma semana entra em cerca de 52 s com as tendências. `python -m src.agendamento` mostra e, com `--registar`, regista no agendador do sistema operativo a tarefa que corre um micro-lote por semana na base de demonstração. As falhas ficam visíveis de forma passiva: no código de saída do micro-lote, na vista `dw.vw_execucoes_falhadas`, no cartão «Aviso: execuções a rever» do dashboard 6 e no código de saída de `--verificar` (ADR-0025). #strong[Limites:] ninguém é avisado ativamente, porque não há e-mail nem mensagem: a falha só se vê se alguém abrir o dashboard ou ler o código de saída. Por isso, o RO7 fica parcial (#ref(<cap-4>)). O registo real da tarefa no agendador ainda não foi exercitado, e, com o DW ou o Docker parados, a falha não chega à vista.

=== Um acerto e um falso positivo, de ponta a ponta
// Números das duas tabelas seguintes: docs/relatorio/figuras/cap1-2_casos_alerta.sql, sobre o DW da execução final.
Para mostrar o que significa uma precisão de 33,1%, seguem-se dois produtos de 2019 com alerta no cenário S1: um que acertou e um falso positivo. Os dois foram escolhidos por serem casos claros e com o mesmo ponto de partida: um arranque forte, alerta do M2 e nenhum alerta do M0. A #ref(<tab-1-6>) resume-os, com os dados do DW (`dw.fact_previsao`, `dw.dim_produto` e `ml.variaveis_produto_d14`). A #ref(<fig-1-1>) mostra os talões semana a semana, e a #ref(<tab-1-7>), os talões e as reposições. As consultas estão em `docs/relatorio/figuras/cap1-2_casos_alerta.sql`.

#figure(kind: table, caption: [Um acerto e um falso positivo do alerta do M2 em 2019])[

#align(center)[#table(
    columns: (auto, 1fr, 1fr),
    align: (left,left,left,),
    table.header([], [Acerto: produto 3929], [Falso positivo: produto 5116],),
    table.hline(),
    [Atributos], [#emph[printed shirt], #emph[black], #emph[cotton]], [#emph[long sleeve], #emph[blue], #emph[light jeans]],
    [Lançamento e coorte], [25/02/2019; coorte do corte de 01/01/2019 (537 produtos)], [29/04/2019; coorte do corte de 01/04/2019 (524 produtos)],
    [Distribuição até ao dia 14], [93 lojas; 661 unidades repostas], [92 lojas; 710 unidades repostas],
    [Talões nos dias 1 a 14], [95 + 137 = 232 (8.º da coorte)], [191 + 116 = 307 (22.º da coorte)],
    [Previsão do M2 ao dia 14], [11/03/2019: 762,7 unidades para os dias 14 a 83; percentil 0,974 → #strong[alerta]], [13/05/2019: 758,0 unidades; percentil 0,976 → #strong[alerta]],
    [Previsão do M0 (com a distribuição, sem talões)], [360,0 unidades; sem alerta], [390,0 unidades; sem alerta],
    [Reposições depois do dia 14], [4~192 unidades, em 9 das 10 semanas], [1 unidade, na 10.ª semana],
    [Observado nos dias 14 a 83], [1~966 unidades: #strong[1.º de 537]], [119 unidades: #strong[494.º de 524]],
    [Limiar do top-10% da coorte], [530,2 unidades], [948,7 unidades],
  )]

] <tab-1-6>
#figure(kind: table, caption: [Talões e reposições por semana desde o lançamento (semana 1 = dias 1 a 7; o alvo são as semanas 3 a 12)])[

#align(center)[#table(
    columns: 14,
    align: (left,right,right,right,right,right,right,right,right,right,right,right,right,right,),
    table.header([Semana], [antes], [1], [2], [3], [4], [5], [6], [7], [8], [9], [10], [11], [12],),
    table.hline(),
    [3929: talões], [0], [95], [137], [184], [168], [151], [146], [226], [176], [245], [210], [278], [182],
    [3929: reposições], [564], [97], [0], [639], [220], [0], [465], [187], [804], [196], [905], [166], [610],
    [5116: talões], [0], [191], [116], [40], [29], [15], [6], [3], [3], [4], [5], [5], [9],
    [5116: reposições], [643], [67], [0], [0], [0], [0], [0], [0], [0], [0], [1], [0], [0],
  )]

] <tab-1-7>
#figure(include "../figuras/fig1_1_casos_alerta.typ", kind: image, caption: legenda(sep: [. ])[Talões por semana dos dois casos de 2019][Talões (unidades) por semana desde o lançamento (semana 1 = dias 1 a 7), com a mesma escala nos dois painéis. As semanas 1 e 2 são o que o modelo vê; as semanas 3 a 12 (faixa sombreada) são o alvo. Os dois produtos foram escolhidos por serem casos claros com o mesmo ponto de partida: arranque forte, alerta do M2 e nenhum alerta do M0. O alerta vem da previsão do M2 ao dia 14 (acima do percentil 90 das previsões fora da dobra do treino), não dos talões em bruto. As reposições estão na #ref(<tab-1-7>).]) <fig-1-1>

Como se leem os números:

- #strong[O percentil] compara a previsão com as previsões feitas, fora da dobra, para os produtos do treino. O alerta dispara a partir de 0,90. A #strong[posição na coorte] ordena as unidades observadas entre os produtos lançados no mesmo trimestre. O top-10% começa no percentil 90 dessas unidades.
- #strong[O acerto.] O produto 3929 já acelerava na 2.ª semana (137 unidades, contra 95). O M2 pô-lo acima de 97,4% das previsões de referência e alertou ao dia 14. O M0, que conhece a informação de lançamento e a distribuição decidida até ao dia 14, mas não os talões, previa 360 unidades e não alertava. A empresa continuou a repor quase todas as semanas, e o produto acabou em 1.º da coorte. O M2 subestimou a quantidade (762,7 contra 1~966), mas acertou na ordem, que é o que o alerta precisa.
- #strong[O falso positivo.] O produto 5116 teve um arranque mais forte (307 unidades em 14 dias), mas a 2.ª semana já vendeu menos do que a 1.ª. O volume dos 14 dias pô-lo acima do limiar, e o alerta disparou. Depois, as vendas caíram para menos de 10 unidades por semana, e a empresa não voltou a repor. O produto acabou em 494.º de 524.
- #strong[O que o falso positivo ensina.] Ao dia 14, o único aviso era a 2.ª semana mais fraca do que a 1.ª. Nas semanas seguintes, a queda vê-se lote a lote. Por isso, o alerta abre uma revisão semanal e não uma encomenda automática: é aí que um alerta destes deve ser travado. Os dados não separam a falta de procura de uma rutura: os talões só veem os clientes fidelizados, e não se sabe quantas unidades ficaram nas lojas.
- #strong[O que vale a regra sem modelo.] Nos dois casos, ordenar pelos talões dos primeiros 14 dias daria a mesma decisão: os dois produtos estavam no top-10% da coorte nos talões. O M2 acerta e erra com a regra simples. Face ao M0, ganha o acerto e perde no falso positivo. É coerente com os resultados globais: o M2 bate o M0 com folga e ordena o sortido todo melhor do que a regra (Spearman, com o intervalo de confiança a excluir o zero nos dois anos); para escolher o top-10%, a vantagem sobre a regra não é clara (em 2019, o intervalo de confiança inclui o zero; em 2018, a regra fica à frente) (#ref(<cap-7>)).

== Objetivos
<sec-1-4>
#strong[Objetivo geral.] Conceber, implementar e avaliar um sistema de dados que integre fontes heterogéneas da ZAZA e fontes externas, e que apoie a deteção precoce de tendências e a previsão da procura, com resultados verificáveis e limitações declaradas.

#strong[Objetivos específicos:]

#figure(kind: table, caption: [Objetivos específicos])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([ID], [Objetivo], [Capítulo],),
    table.hline(),
    [O1], [Modelar um sistema operacional simulado a partir dos ficheiros internos, sem os alterar], [5],
    [O2], [Construir um #emph[data warehouse] dimensional em camadas, que separe sem ambiguidade fontes e níveis de análise], [5],
    [O3], [Implementar um processo de integração com carga incremental simulada, regras de qualidade e controlo de execuções], [6],
    [O4], [Integrar o Google Trends como fonte de natureza distinta, preservando a diferença entre ausência de dado e valor zero (o −1 do ficheiro passa a `NULL`\; o 0 continua a ser um valor válido)], [6],
    [O5], [Calcular indicadores de tendência (intensidade, crescimento, momentum, aceleração) e detetar situações extraordinárias], [7],
    [O6], [Desenvolver e avaliar modelos de deteção precoce por produto e de previsão por atributo, com regras explícitas contra a fuga de informação], [7],
    [O7], [Disponibilizar a informação em dashboards ligados a requisitos de suporte à decisão, com acesso só de leitura e por perfil], [7],
    [O8], [Validar o sistema com testes de aceitação por fase e documentar as decisões e as limitações], [3, 8, 9],
    [O9], [Integrar uma fonte semiestruturada (reviews da Amazon em MongoDB), ligada por atributo, e medir se acrescenta valor à previsão], [5, 6, 7],
    [O10], [Emular a velocidade em micro-lotes semanais e medir o tempo de cada lote], [6, 7],
  )]

] <tab-1-1>
Os objetivos O9 e O10 entraram com as decisões D-01a e D-02 da auditoria de 08/11/2026. Os critérios mensuráveis dos objetivos e o seu estado estão na #ref(<tab-3-7>), com os mesmos ID.

== Âmbito
<sec-1-5>
#strong[Incluído:]

- os cinco ficheiros do Visuelle 2.0 referidos na #ref(<sec-1-2>)\;
- as reviews e os metadados de produtos do Amazon Reviews 2023 (Amazon_Fashion), só na janela do Visuelle, ligados ao catálogo por atributo;
- fontes de três naturezas, classificadas pelo modelo de dados: estruturadas (os CSV, incluindo o Google Trends), semiestruturadas (os documentos JSON das reviews) e não estruturadas (o texto livre dos produtos da Amazon, tratado só por pesquisa de termos);
- o período até à data de referência #strong[24 de fevereiro de 2020], antes do efeito da pandemia de COVID-19. Os dados de março de 2020 foram usados só num teste separado do indicador de anomalias (#ref(<cap-7>));
- a velocidade emulada em micro-lotes semanais, numa base de demonstração separada (#ref(<sec-1-5v>)).

#strong[Excluído:]

- #strong[valores em euros, margens e custos:] os preços estão normalizados e não há custos;
- #strong[a loja online da ZAZA:] os dados só têm lojas físicas;
- #strong[comparações por região ou tipo de loja:] as lojas não têm região nem tipo; parte delas tem só uma localidade com código anónimo, não integrada (#ref(<tab-9-1>)). O dashboard 7 mostra cada loja, mas não as agrupa;
- #strong[imagens e meteorologia] (D9 e D10);
- #strong[análise do texto das reviews] (sentimento ou modelos de linguagem): o texto fica guardado, mas não é analisado;
- #strong[carga em tempo real e captura de alterações (CDC):] a carga incremental é simulada sobre dados históricos (#ref(<cap-6>)), e a velocidade é emulada;
- #strong[a operação contínua em produção:] o agendamento, a monitorização dos modelos e as cópias de segurança existem só na forma que cabe num computador e ficam parciais (#ref(<cap-4>)). Há uma tarefa semanal com aviso passivo de falhas, sem notificação ativa (RO7, ADR-0025); uma monitorização retrospetiva sobre as previsões por atributo guardadas, sem previsões prospetivas imutáveis (RM7, ADR-0025); e cópias lógicas manuais por base, com teste de restauro, testadas só em bases sintéticas, no mesmo disco e sem servidor próprio para os metadados do Metabase (RM8, ADR-0024).

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa. Essa utilização e o papel do grupo estão descritos na #ref(<sec-3-2>).

== Estrutura do relatório
<sec-1-6>
O relatório segue os pontos do enunciado (Universidade do Minho, 2026a):

- #strong[#ref(<cap-2>):] viabilidade técnica, económica, organizacional e legal, e ganhos esperados.
- #strong[#ref(<cap-3>):] planeamento, metodologia, cronograma, arquitetura global e processos.
- #strong[#ref(<cap-4>):] levantamento de requisitos, perfis de utilização e áreas operacionais.
- #strong[#ref(<cap-5>):] sistemas de dados: fontes, base de origem, base documental e #emph[data warehouse].
- #strong[#ref(<cap-6>):] sistema de integração de dados.
- #strong[#ref(<cap-7>):] sistema de visualização e análise, com os modelos e a sua avaliação.
- #strong[#ref(<cap-8>):] construção, validação e justificação das ferramentas.
- #strong[#ref(<cap-9>):] análise crítica e propostas de melhoria.
- #strong[#ref(<cap-10>):] conclusão.

Seguem-se as referências e dez anexos:

- A: dicionário de dados;
- B: mapeamentos fonte-destino;
- C: regras de qualidade;
- D: diagramas BPMN;
- E: testes de aceitação;
- F: auditoria e validação de ponta a ponta;
- G: resultados completos;
- H: guia de instalação;
- I: inventário de scripts e consultas;
- J: topo de cada dashboard do Metabase, ampliado.
