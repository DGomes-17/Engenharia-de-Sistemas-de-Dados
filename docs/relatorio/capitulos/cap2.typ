// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap2_viabilidade.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Revisto a 2026-12-11 com o sistema entregue e a execução final de 2026-12-10 (auditoria final, Bloco 4).
#import "../zaza.typ": *

= Análise de Viabilidade
<cap-2>
Este capítulo avalia se o sistema proposto é viável nas dimensões técnica, económica, organizacional e legal, e distingue os ganhos esperados dos ganhos demonstrados.

A avaliação distingue sempre duas situações:

- #strong[Protótipo académico:] o sistema implementado neste trabalho, que corre num único computador, sobre dados históricos públicos, sem utilizadores reais.
- #strong[Implementação em produção:] a hipotética adoção do sistema pela ZAZA. As condições indicadas para esse cenário são propostas do grupo.

A ZAZA é uma empresa idealizada, e a Nuna Lie, de onde vêm os dados, não foi contactada (#ref(<sec-1-2>)). Nenhuma conclusão deste capítulo foi validada por uma empresa real.

== Viabilidade técnica
<sec-2-1>
=== Tecnologias
O protótipo usa apenas software de código aberto ou de utilização gratuita no contexto do trabalho. A justificação técnica de cada escolha está no #ref(<cap-8>).

#figure(kind: table, caption: [Tecnologias utilizadas e respetivas licenças])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Componente], [Versão], [Papel], [Licença],),
    table.hline(),
    [PostgreSQL], [16], [base de origem e #emph[data warehouse]], [PostgreSQL License (permissiva)],
    [MongoDB (Community Server)], [8.0.34], [base documental das reviews], [Server Side Public License (SSPL)],
    [Metabase (edição #emph[open source])], [v0.58.38], [dashboards], [AGPL],
    [Docker / Docker Compose], [---], [contentores das bases e do Metabase], [Docker Desktop: gratuito para uso pessoal, educação e pequenas empresas],
    [Python], [3 (desenvolvimento em 3.14)], [ETL, indicadores e modelos], [PSF License],
    [pandas, NumPy, SciPy, scikit-learn, statsmodels, joblib, python-dotenv], [ver `requirements.txt`], [tratamento de dados, modelos e artefacto do modelo], [BSD-3-Clause],
    [pymongo], [idem], [ligação ao MongoDB], [Apache-2.0],
    [SQLAlchemy, pytest, ruff], [idem], [acesso às bases; testes; verificação estática do código], [MIT],
    [psycopg2], [idem], [ligação ao PostgreSQL], [LGPL (com exceções)],
  )]

] <tab-2-1>
As licenças das bibliotecas Python foram lidas dos metadados dos pacotes instalados no ambiente de desenvolvimento. As do PostgreSQL, do MongoDB, do Metabase e do Docker Desktop vêm das páginas oficiais (Docker Inc., s.d.-b; Metabase, s.d.-b; MongoDB Inc., s.d.-b; PostgreSQL Global Development Group, s.d.-a). A SSPL não pede pagamento. Impõe obrigações próprias a quem disponibilize o MongoDB como serviço a terceiros (cláusula 13 da licença), o que não seria o caso de um uso interno pela ZAZA.

=== Infraestrutura e volume
O sistema completo corre num #strong[único computador] com Docker, em quatro serviços: duas instâncias de PostgreSQL (origem e DW), o MongoDB das reviews e o Metabase (ADR-0001, ADR-0019). As portas estão ligadas só ao próprio computador (`127.0.0.1`).

O volume de dados é compatível com esta infraestrutura (#ref(<sec-1-5v>)):

- `visuelle_origem`: 9 tabelas, cerca de 863 MB;
- `visuelle_dw`: 50 tabelas e 9 vistas, cerca de 2,6 GB, dos quais 1,4 GB na camada `raw`; o maior facto tem cerca de 3,15 milhões de linhas;
- MongoDB: 1~276~674 reviews e os metadados de 448~080 produtos, com 890 MB em disco (09/11/2026);
- base de demonstração dos micro-lotes (`visuelle_dw_demo`), quando existe: cerca de 1,6 GB.

Tempos medidos no projeto, cada um numa só máquina:

- carga inicial dos factos internos: cerca de 1 min 40 s (#ref(<cap-6>));
- carga das reviews do MongoDB para o DW: 317 s (10/12/2026). Em blocos de 13 semanas, o pico de memória do processo fica em 0,6 GB, contra 2,7 GB numa extração única (09/11/2026);
- análise completa (tendências, deteção, sensibilidade e previsão): 470 s (10/12/2026);
- um micro-lote de uma semana de negócio: cerca de 52 s com as tendências e 232 s com a deteção (#ref(<sec-1-5v>));
- testes: a duração de cada bateria, na execução final de 10/12/2026 e na verificação final de 11/12/2026, está na #ref(<tab-8-6>).

Estes números indicam que o volume do Visuelle 2.0 não exige infraestrutura distribuída. Numa máquina de 8 GB, como as de parte do grupo, a carga das reviews cabe com pouca folga, se as etapas correrem uma de cada vez. Os números não medem o desempenho com o volume total de vendas de uma retalhista, porque os talões cobrem só os clientes fidelizados. A #ref(<tab-1-4>) dá estimativas lineares a 10× e a 100×, rotuladas como tal, e o primeiro limite de cada componente.

=== Disponibilidade dos dados
#figure(kind: table, caption: [Necessidades de informação e disponibilidade nos dados])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Necessidade], [Disponível?], [Consequência para o sistema],),
    table.hline(),
    [Vendas totais da empresa], [#strong[não]: os talões cobrem só clientes com cartão; o relatório de vendas é um subconjunto de pares produto × loja], [as duas fontes são tratadas como medidas distintas e nunca somadas (RC7)],
    [Preços e custos absolutos], [#strong[não]: preços normalizados; não há custos], [sem análise financeira rigorosa (#ref(<sec-2-2>))],
    [Atributos das lojas (região, tipo)], [#strong[não]: só uma localidade com código anónimo, para 99 das 110 lojas do relatório de vendas e nenhuma das 19 que só aparecem nos talões (#ref(<tab-9-1>))], [sem comparações por região ou tipo de loja; o dashboard 7 identifica cada loja só pelo código],
    [Atributos dos produtos], [parcial: dos 5~577 produtos dos ficheiros, 222 só aparecem nos talões e não têm atributos; restam 5~355, o mesmo número do artigo (#ref(<sec-1-2>))], [produtos sem atributos ficam fora das análises por atributo],
    [Interesse de pesquisa], [sim, mas só 96 séries do Google Trends, até 16/12/2019, relativas (0 a 100) e entregues como ficheiro], [integrado como fonte distinta; sem ganho consistente na deteção nem na previsão (#ref(<cap-7>))],
    [Opinião online], [sim, mas de outro mercado: 1~276~674 reviews da Amazon (EUA), sem chaves comuns com o catálogo], [ligação só por atributo (pressuposto documentado); sem valor preditivo; fora dos dashboards (#ref(<cap-7>))],
    [Dados recentes], [não: o histórico útil termina em fevereiro de 2020], [a carga incremental é simulada sobre datas de referência, e a velocidade é emulada em micro-lotes (#ref(<sec-1-5v>))],
  )]

] <tab-2-2>
=== O que falta para produção
O protótipo demonstra a viabilidade técnica da cadeia completa: fontes relacionais e documentais, integração, #emph[data warehouse], modelos, dashboards por perfil e micro-lotes semanais. Também foi recriado do zero, a partir dos scripts e incluindo o Metabase, num ambiente isolado (#ref(<cap-8>)). Não demonstra a operação contínua. Para produção faltariam, pelo menos (#ref(<cap-4>)):

- #strong[ligação a sistemas reais:] a carga incremental é simulada sobre ficheiros históricos e não usa captura de alterações (CDC); os micro-lotes avançam uma data de referência, não leem um fluxo;
- #strong[agendamento e notificação de falhas] (RO7);
- #strong[monitorização do desempenho dos modelos e decisão de retreinos] (RM7);
- #strong[cópias de segurança e servidor próprio para os metadados do Metabase] (RM8);
- #strong[um registo de versões dos modelos:] desde 10/12/2026, o M2 do corte operacional fica guardado em `modelos/`, com metadados e SHA-256 (RM9), mas nada acompanha as versões ao longo dos retreinos;
- #strong[retenção da `raw` e pedidos de eliminação] (proposta P-03, RC8; #ref(<sec-2-4>)).

#strong[Conclusão:] tecnicamente viável como protótipo, com quatro serviços num só computador. Em produção, é plausível com a mesma pilha tecnológica, mas depende dos pontos acima e de fontes reais da empresa.

== Viabilidade económica
<sec-2-2>
=== Limites desta análise
Não é possível fazer uma análise custo-benefício quantitativa com os dados disponíveis:

- os preços estão normalizados e não há custos de produtos, de ruturas ou de excesso de stock (#ref(<sec-1-2>));
- a ZAZA é idealizada, por isso não há custos reais de infraestrutura, de pessoal ou de processo a analisar.

Por isso, esta secção identifica as #strong[categorias] de custo e de benefício, sem atribuir valores monetários.

=== Custos
#figure(kind: table, caption: [Categorias de custo])[

#align(center)[#table(
    columns: (0.8fr, 0.9fr, 1.2fr, 1.4fr),
    align: (left,left,left,left,),
    table.header([Categoria], [Protótipo], [Protótipo (medido)], [Produção (hipotética)],),
    table.hline(),
    [Licenças de software], [sem custo de licença (#ref(<tab-2-1>))], [nenhuma licença paga], [a confirmar: as condições gratuitas do Docker Desktop dependem da dimensão da empresa; a edição comercial do Metabase é paga, se as funcionalidades da edição livre não chegarem; o MongoDB continua sem custo de licença num uso interno],
    [Infraestrutura], [um computador do grupo], [4 serviços; em disco, 863 MB na origem, 2,6 GB no DW e 890 MB no MongoDB; pico de memória de 1,4 GB na carga inicial dos factos internos e de 0,6 GB na das reviews em blocos (#ref(<sec-2-1>), #ref(<tab-1-4>))], [servidor ou serviço na nuvem, cópias de segurança e um ambiente de testes separado],
    [Integração com sistemas reais], [não aplicável], [---], [extração das bases da empresa e de fontes externas atualizadas],
    [Pessoas], [esforço do grupo, com apoio de IA (#ref(<cap-3>))], [não medido: as horas de trabalho não foram registadas], [engenharia de dados, ciência de dados e BI (#ref(<sec-2-3>))],
    [Manutenção], [operação semanal emulada em micro-lotes (#ref(<sec-1-5v>))], [por semana de negócio, cerca de 52 s com as tendências e 232 s com a deteção; análise completa em 470 s; bateria de testes por omissão em 30 min 19 s], [operação semanal das cargas, monitorização e retreino dos modelos, evolução dos dashboards],
    [Conformidade legal], [não aplicável], [---], [trabalho jurídico e de proteção de dados (#ref(<sec-2-4>))],
  )]

] <tab-2-3>
Nenhum destes custos foi estimado em dinheiro. Do protótipo, mediram-se só grandezas físicas (coluna «Protótipo (medido)»): o tempo de máquina da operação semanal é de minutos, e o disco e a memória cabem num computador. As horas das pessoas não foram registadas. Por isso, é plausível que, em produção, a parte mais importante do custo não venha das licenças nem das máquinas, mas do trabalho das pessoas: integração com os sistemas reais, manutenção e revisão dos alertas (#ref(<sec-2-5>)). Trata-se de uma apreciação qualitativa do grupo, não de uma medição.

=== Benefícios
Os benefícios esperados (#ref(<sec-2-5>)) são operacionais: reposições mais bem dirigidas, deteção mais cedo de produtos e atributos com procura forte ou fraca. Os cenários da #ref(<sec-1-cenarios>) mostram onde apareceriam. O ganho medido na deteção precoce (#ref(<tab-2-5>)) tem uma referência que convém nomear: o M0 já usa a distribuição decidida pela empresa até ao dia 14 (as lojas abastecidas e as unidades repostas), e o M2 acrescenta-lhe as vendas dos talões dos dias 1 a 14 (#ref(<sec-7-2>)). O seu ganho mede, por isso, o valor desse sinal face à distribuição já decidida, e não face a tudo o que a empresa sabia ao dia 14: nas lojas, a empresa via também as vendas aos clientes sem cartão, que os modelos não veem (#ref(<tab-2-2>)). O valor económico dos benefícios depende de grandezas que os dados não contêm, como margens e custos de rutura e de excesso de stock. Para os quantificar, a empresa teria de fornecer esses dados e de comparar decisões tomadas com e sem o sistema durante um período de teste. No fim da #ref(<sec-2-5>), a subsecção «Compensa?» dá a resposta possível sem eles, em grandezas contáveis, e propõe esse teste.

#strong[Conclusão:] o custo de software do protótipo é nulo e a pilha escolhida não obriga a licenças pagas. A viabilidade económica em produção não pode ser demonstrada com os dados disponíveis.

== Viabilidade organizacional
<sec-2-3>
=== Perfis
Os sete perfis de utilização propostos estão descritos no #ref(<cap-4>) (#ref(<tab-4-3>)). Do ponto de vista da viabilidade, dividem-se em dois grupos:

- #strong[Perfis técnicos] (engenheiro de dados, cientista de dados, analista de BI): necessários para operar e manter o sistema. No projeto foram desempenhados pelo grupo.
- #strong[Perfis de negócio] (direção, gestor de categoria, planeamento e reposição, marketing e CRM): usam os dashboards só em leitura. No projeto não há utilizadores reais; cada perfil tem uma conta de demonstração que só vê os seus dashboards (#ref(<cap-7>)).

=== Mudanças de processo propostas
A adoção do sistema implicaria um ciclo semanal:

+ carga das vendas da semana terminada (um micro-lote mostra que demora cerca de 1 min com as tendências e cerca de 4 min com a deteção, 232 s);
+ atualização dos indicadores, alertas e previsões;
+ revisão dos alertas pelo gestor de categoria e pelo planeamento;
+ decisão humana sobre reposições e destaques.

O passo 3 é essencial. A precisão dos alertas de aceleração foi de 33,1%, com uma cobertura de 67,4% (#ref(<cap-7>)): dois em cada três produtos sinalizados não acabaram no top-10% real. A #ref(<sec-1-cenarios>) segue um acerto e um falso positivo de ponta a ponta. Os alertas servem para priorizar a atenção, não para decidir automaticamente. A carga de revisão que criam, em alertas por semana, está na #ref(<sec-2-5>).

=== Riscos organizacionais
- #strong[Confiança nos resultados:] os ganhos foram medidos em origens de 2019, que orientaram o desenho. Nos cortes de 2018, nunca usados, o M2 voltou a ter um erro menor do que o M0, mas a regra sem modelo ficou à frente no top-10% (#ref(<cap-7>)). Uma adoção prudente começaria por um piloto, com semanas de lançamento alternadas com e sem o sistema (#ref(<sec-2-5>)).
- #strong[Interpretação das medidas:] talões, relatório de vendas, Google Trends e reviews medem coisas diferentes. Os dashboards mostram textos de validade (RC9), mas os utilizadores precisariam de formação.
- #strong[Dependência de competências técnicas:] a operação exige conhecimentos de SQL, Python, MongoDB e modelação, que a empresa teria de ter ou contratar.

#strong[Conclusão:] os perfis e o processo propostos são coerentes com o sistema construído. A viabilidade organizacional real não foi avaliada: as necessidades, os perfis e os processos foram inferidos dos dados e do enunciado, sem validação por uma empresa real.

== Viabilidade legal e ética
<sec-2-4>
Esta secção identifica as questões legais relevantes e o que o protótipo faz em relação a cada uma. #strong[Não é um parecer jurídico.] O sistema #strong[não é apresentado como conforme com o RGPD].

=== Natureza dos dados de pessoas
#strong[Os clientes dos talões.] Os talões contêm, por linha, um identificador de cliente, a loja, o produto e a data e hora da compra. Não contêm nome, contacto ou morada.

Skenderi et al. (2022) descrevem a identidade dos clientes como anonimizada. O projeto adota uma posição mais prudente e trata o identificador como #strong[pseudonimizado], não como anónimo:

- O RGPD (Regulamento (UE) 2016/679, 2016) define #strong[pseudonimização] como o tratamento de dados pessoais de forma que deixem de poder ser atribuídos a um titular específico sem recorrer a informações suplementares, mantidas separadamente (artigo 4.º, n.º 5).
- O considerando 26 indica que os dados pseudonimizados que possam ser atribuídos a uma pessoa com recurso a informações suplementares devem ser considerados informação sobre uma pessoa singular identificável. Só os dados verdadeiramente anónimos ficam fora do regulamento.
- O identificador é #strong[persistente]: liga todas as compras do mesmo cliente, com loja, data e hora. Não é possível verificar, a partir dos materiais disponíveis, se a empresa ou os autores conservam a correspondência com o cartão de fidelização.

Por isso, o tratamento dos talões deve ser considerado, por prudência, um tratamento de dados pessoais (artigo 4.º, n.º 1).

#strong[Os autores das reviews.] Cada review da Amazon traz o identificador do utilizador na Amazon (`user_id`). Também é persistente: liga todas as reviews da mesma pessoa, com o produto e a data. O texto e a data de uma review pública podem permitir encontrá-la na loja de origem. Por isso, o projeto aplica-lhe o mesmo critério: é um dado pseudonimizado de terceiros, não um dado anónimo. Os autores são clientes de uma loja dos EUA, mas o responsável pelo tratamento está estabelecido na União Europeia (o projeto decorre numa universidade portuguesa), o que basta para aplicar o RGPD, independentemente do local onde os dados são tratados (artigo 3.º, n.º 1). O `user_id` fica:

- no MongoDB, dentro da chave de cada review (`_id` = `user_id|parent_asin|timestamp`), que torna a carga idempotente (ADR-0019);
- na camada `raw` do DW, dentro do `review_id` de `raw.reviews_amazon`, uma vez por extração: hoje há duas, com 2~553~348 linhas (569 MB, 11/12/2026);
- nos 11~013 registos de quarentena das reviews repetidas (regra Q11).

O `user_id` não chega ao esquema `dw` nem ao Metabase: o facto das reviews tem uma linha por atributo e semana, só com contagens e somas de notas. A análise não o usa.

=== Controlos implementados e propostos
#figure(kind: table, caption: [Questões de proteção de dados e estado no protótipo])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Questão (RGPD)], [Implementado no protótipo], [Proposto para produção],),
    table.hline(),
    [Minimização dos dados (art. 5.º, n.º 1, al. c))], [o identificador de cliente não é enriquecido com outros dados; o cliente não tem dimensão própria (#ref(<cap-5>)); das reviews, o DW só recebe agregados por atributo e semana], [rever se os identificadores são necessários depois da agregação e da carga],
    [Proteção de dados desde a conceção e por defeito (art. 25.º)], [o papel `metabase_leitura` só tem `SELECT` em 15 objetos autorizados de `dw` (dimensões de data, atributo, produto e modelo; factos analíticos de tendência, previsão e interesse de pesquisa; vistas de avaliação, de BI e de qualidade; a vista agregada por loja e semana); não acede às linhas individuais de talão (`fact_compra`), aos identificadores de cliente nem às reviews; os dashboards mostram só agregados], [---],
    [Segurança do tratamento (art. 32.º)], [portas ligadas só ao próprio computador; papel de leitura no Metabase; partilha pública desligada; no MongoDB, um utilizador de carga e um só de leitura], [gestão de credenciais, cifra, controlo de acessos por perfil, registo de acessos],
    [Licitude e limitação das finalidades (art. 5.º e 6.º)], [#strong[não determinado:] a base jurídica do tratamento não foi determinada nem documentada no projeto. A disponibilização pública dos dados e a finalidade académica não dispensam, por si, uma base jurídica para o tratamento de dados eventualmente pessoais], [determinar e documentar a base jurídica e a finalidade],
    [Limitação da conservação (art. 5.º, n.º 1, al. e))], [#strong[não implementado:] a `raw` guarda cada extração sem prazo], [janela de retenção nos incrementos da `raw` (proposta P-03): 13 semanas por omissão, as 12 semanas de vida de cada série mais uma de margem],
    [Direitos dos titulares (art. 15.º a 17.º)], [#strong[não implementado]], [procedimento da P-03: apagar pelo `cliente_id` na `raw`, na `stg`, em `fact_compra` e na quarentena, e recalcular os agregados na execução seguinte; para as reviews, apagar pelo `user_id` no MongoDB, na `raw` e na quarentena (Q11)],
  )]

] <tab-2-4>
Isto corresponde ao estado #strong[parcial] do requisito RC8 (#ref(<cap-4>)). A P-03 é uma proposta documentada, não implementada: aplicada ao sistema académico, mudaria o que os testes reconciliam e os números publicados; testada só numa base temporária, não mudaria, mas não coube no prazo do projeto (#ref(<sec-9-4>)). Os prazos de conservação dependem de uma base jurídica que o projeto não avalia.

O sistema não toma decisões sobre pessoas. Os alertas e as previsões incidem sobre produtos e atributos, não sobre clientes nem autores de reviews, e não há perfis de pessoas individuais.

=== Licença e condições de acesso aos dados
- #strong[Visuelle 2.0:] o artigo de Skenderi et al. (2022) indica a página de distribuição do conjunto de dados, mas não indica uma licença nem termos de utilização. A página oficial do conjunto de dados (Humatics Lab, s.d.) disponibiliza os dados mediante um formulário e pede a citação do artigo, mas não apresenta uma licença explícita. Os ficheiros usados no projeto foram obtidos através desse formulário oficial, e não de espelhos não oficiais (`data/sources/README.md`). O grupo não conseguiu verificar eventuais condições indicadas no próprio formulário. Por isso, não se afirma que os dados tenham uma licença aberta. O projeto usa os dados apenas para fins académicos, cita o artigo e não altera os ficheiros originais. Uma reutilização fora deste contexto, ou uma redistribuição, exigiria confirmar os termos com os autores.
- #strong[Amazon Reviews 2023:] os dois ficheiros da categoria Amazon_Fashion foram descarregados a 08/11/2026 do endereço oficial do McAuley Lab (UC San Diego), com manifesto SHA-256 (`data/sources/README.md`). A página do conjunto de dados não declara uma licença: tem só um aviso de direitos de autor e indica o artigo a citar (McAuley Lab, s.d.; Hou et al., 2024). O projeto assume a citação como condição de uso (ADR-0019): uso académico, ficheiros fora do Git e nenhuma redistribuição. Uma reutilização fora deste contexto exigiria confirmar os termos com os autores.
- #strong[Google Trends:] as séries vêm do próprio Visuelle 2.0. Não foram obtidas através de uma API nem recolhidas pelo projeto. Segundo a documentação do Google (Google, s.d.), os valores são calculados sobre uma amostra das pesquisas e normalizados numa escala de 0 a 100, relativa ao período e à região. São, por isso, índices relativos, não volumes de pesquisa. Em produção, a recolha regular destes dados teria de respeitar os termos de utilização do Google, que não foram analisados neste trabalho.

=== Questões éticas
- #strong[Transparência dos resultados:] os dashboards mostram a validade e as limitações ao lado dos resultados (RC9). O relatório distingue resultados demonstrados, exploratórios e hipotéticos, e publica os negativos.
- #strong[Risco de confiança excessiva:] a precisão dos alertas e a falta de validação independente são mostradas, para evitar que os modelos sejam usados como se fossem certos.
- #strong[Opinião de terceiros:] as reviews são opiniões de consumidores de outro mercado. Usam-se só agregadas por atributo e semana; o texto não é analisado nem mostrado nos dashboards.
- #strong[Utilização de IA generativa:] declarada na #ref(<sec-3-2>).

#strong[Conclusão:] o protótipo tem medidas técnicas que limitam o acesso e a exposição dos dados individuais: não há identificadores diretos, as linhas de talão, os identificadores de cliente e as reviews não estão acessíveis ao Metabase, e os dashboards mostram só agregados. A avaliação de conformidade jurídica ficou, no entanto, incompleta: a base jurídica não foi determinada, a retenção e os pedidos de eliminação têm só uma proposta (P-03), e os termos de utilização dos dados não foram confirmados com os autores. Estas questões teriam de ser resolvidas antes de qualquer utilização em produção.

== Ganhos esperados e ganhos demonstrados
<sec-2-5>
Os ganhos operacionais esperados resultam dos requisitos de suporte à decisão (#ref(<cap-4>)). Só alguns foram medidos, e apenas sobre dados históricos. Os números são os da execução final de 10/12/2026 (#ref(<cap-7>)).

#figure(kind: table, caption: [Ganhos esperados e evidência disponível])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Ganho esperado (RSD)], [Evidência no protótipo], [Estado],),
    table.hline(),
    [Identificar cedo os produtos com procura forte (RSD2)], [M2 com talões dos primeiros 14 dias, nos 4 cortes de 2019: WAPE 0,490 → 0,426 face ao M0, que já usa a distribuição decidida pela empresa até ao dia 14 (#ref(<sec-2-2>)); precisão no top-10% 0,386 → 0,506; alertas com precisão de 33,1% e cobertura de 67,4%; vale 14 dias de vendas face à regra sem modelo (estimativa pontual; #ref(<sec-7-antecedencia>)). Nos 4 cortes de 2018: o M2 volta a bater o M0 na WAPE, em média (melhor em 3 de 4), mas a regra sem modelo fica à frente no top-10%], [#strong[medido]\; 2019 não é validação independente; 2018 confirma o ganho face ao M0; face à regra, só no Spearman, não no top-10%],
    [Prever a procura de curto prazo por atributo (RSD3)], [momentum dos talões melhora o sazonal ingénuo a 1 semana (categoria +12%, cor +6%, tecido +5%; no tecido o intervalo toca o 0)], [#strong[medido], só nas origens de 2019; a 4 e 8 semanas só se mantém na categoria; nas origens de 23/12/2019 a fevereiro de 2020, sem ganho],
    [Detetar subidas e quedas anómalas por atributo (RSD1)], [192 alertas em 3~775 semanas de atributo (5,1%); persistem 3,7 a 4 vezes mais do que a taxa de base; março de 2020 sinalizado como queda anómala (um só evento, extremo)], [#strong[medido] como persistência; a utilidade dos alertas para decisões não foi avaliada],
    [Usar o interesse de pesquisa para antecipar a procura (RSD5)], [sem ganho consistente na deteção nem na previsão, também depois de corrigida a escala do Google Trends], [#strong[não demonstrado]: o Google Trends fica só descritivo],
    [Usar a opinião online para antecipar a procura (decisão D-01a)], [juntas ao momentum, as reviews melhoram o MAE em 0 das 9 combinações de atributo e horizonte], [#strong[não demonstrado]: as reviews ficam fora dos dashboards],
    [Planear a reposição por loja (RSD7)], [dashboard 7: talões, reposições e produtos em alerta por loja e semana], [#strong[implementado] como funcionalidade; o efeito nas decisões não foi medido],
    [Escolher modelos com base em evidência (RSD4) e confiar nos dados (RSD6)], [avaliação emparelhada com intervalos de confiança, por conglomerado nos cortes de 2018 e 2019; 13 regras de qualidade, reconciliação e controlo de execuções], [#strong[implementado] como funcionalidade; o efeito nas decisões não foi medido],
    [Reduzir ruturas e excesso de stock; melhorar margens], [nenhuma: não há custos nem preços absolutos, nem decisões tomadas com o sistema], [#strong[hipotético]],
  )]

] <tab-2-5>
Os ganhos medidos são ganhos de #strong[exatidão estatística] sobre dados históricos. Não são ganhos operacionais nem financeiros demonstrados. Passar de uns aos outros exigiria um teste com decisões reais da empresa.

=== Compensa? Opções, ganhos contáveis e piloto
Sem preços nem custos, a pergunta «compensa?» não tem resposta em dinheiro (#ref(<sec-2-2>)). Esta subsecção dá a resposta possível em grandezas contáveis: produtos, alertas e tempo de máquina. As contas estão em `src/analise/viabilidade.py`, que lê os CSV do #ref(<anexo-g>), e um teste unitário confere-as.

#strong[Três opções.] A ZAZA poderia escolher entre:

- #strong[A, sem sistema:] o processo atual. Não tem custos novos, mas o seu desempenho não se pode medir com estes dados, que não têm as decisões da empresa nem as suas vendas totais (#ref(<tab-2-2>)).
- #strong[B, sistema de dados com a regra:] o DW, os dashboards e a ordenação dos produtos novos pelos talões dos dias 1 a 14, sem modelos. Um micro-lote semanal com as tendências demorou cerca de 52 s.
- #strong[C, sistema completo com o M2:] a opção B com a deteção precoce e os seus alertas. O micro-lote com a deteção demorou 232 s, e o modelo tem de ser retreinado, guardado e acompanhado (RM7, RM9).

Em tempo de máquina, B e C custam minutos por semana (#ref(<tab-2-3>)). A diferença que pesa está nas pessoas: C precisa de competências de ciência de dados para manter os modelos (#ref(<sec-2-3>)), e as duas opções precisam de tempo para rever o que sinalizam.

#strong[Ganhos, sempre com o contrafactual nomeado.] A #ref(<tab-2-opcoes>) traduz em produtos as métricas da #ref(<tab-2-5>). O M0 não é uma opção: é a referência que isola o valor dos talões, porque já usa a distribuição decidida pela empresa até ao dia 14 (#ref(<sec-2-2>)). A diferença entre C e A não foi medida. B e C só se comparam no top-10% e no Spearman, porque a regra não tem limiar de alerta e, por isso, não tem precisão de alertas medida.

#figure(kind: table, caption: legenda(sep: [. ])[Ganhos do M2 em produtos, com o contrafactual nomeado][Acertos no top-10%: precisão × tamanho da lista, em cada corte (`G_avaliacao_deteccao.csv`, #ref(<anexo-g>)); IC da diferença de precisão (#ref(<tab-g-9>)). A regra tem empates, e os seus acertos contam-se em listas do tamanho das do M2.])[

#align(center)[#table(
    columns: (1fr, 1fr, 1.4fr, 1.4fr),
    align: (left,left,left,left,),
    table.header([Contrafactual], [Medida], [Cortes de 2019 (não independentes)], [Cortes de 2018 (nunca usados)],),
    table.hline(),
    [M0, sem talões], [alertas com valor real; falsos positivos; acertos], [387 contra 601 (−214); 259 contra 479 (−220); 128 contra 122 (+6)], [não medido: os alertas só foram avaliados em 2019 (#ref(<tab-g-11>))],
    [M0, sem talões], [acertos no top-10%; diferença de precisão e IC 95%], [98 contra 73, em 190 (+25); +0,120 \[+0,020; +0,203\]], [81 contra 55, em 179 (+26); +0,152 \[+0,083; +0,223\]],
    [Regra sem modelo (opção B)], [acertos no top-10%; diferença de precisão e IC 95%], [98 contra 88 (+10); +0,059 \[−0,022; +0,143\]], [81 contra cerca de 90 (cerca de −9); −0,051 \[−0,117; +0,022\]],
    [Regra sem modelo (opção B)], [Spearman: diferença e IC 95%], [+0,089 \[+0,041; +0,147\]], [+0,067 \[+0,032; +0,091\]],
    [Processo atual (opção A)], [---], [não medido: os dados não têm as decisões da empresa], [não medido],
  )]

] <tab-2-opcoes>
- #strong[Face ao M0, menos alertas para mais acertos.] O M2 acerta em mais 6 produtos com menos 214 alertas, ou seja, com menos 220 falsos positivos para rever. Os dois modelos marcam quantidades diferentes (601 contra 387 alertas), por isso a comparação com listas do mesmo tamanho é a do top-10%: o M2 põe lá mais 25 produtos em 2019 e mais 26 em 2018, com o IC a excluir o 0 nos dois anos.
- #strong[Face à regra, sem vantagem estável no top-10%:] +10 produtos em 2019 e cerca de −9 em 2018, com o IC a incluir o 0 nos dois anos. Só no Spearman, que mede a ordenação do sortido todo, o M2 fica à frente nos dois anos com o IC a excluir o 0. Se a decisão for só escolher os 10% de topo, B faz quase o mesmo que C, com menos manutenção (#ref(<sec-7-robustez>)). C justifica-se se forem usadas a ordenação de todos os produtos novos ou a quantidade prevista, por exemplo para repartir a reposição, o que não foi testado.

#strong[Carga de revisão.] Em 2019, o M2 emitiu 388 alertas (387 com valor real conhecido, os da #ref(<tab-2-opcoes>)), cerca de 7,5 por semana do ano (÷ 52), e o indicador por atributo emitiu 121, cerca de 2,3 por semana (#ref(<sec-7-1>)). A média esconde a variação: o alerta marcou entre 11,5% e 30% dos produtos de cada corte (#ref(<sec-7-5>)), e na semana de 28/10/2019 houve 14 alertas em 71 produtos (#ref(<sec-7-microlotes>)). Com tempos médios de revisão #emph[t]#sub[p] por alerta de produto e #emph[t]#sub[a] por alerta de atributo, a revisão ocupa cerca de 7,5 · #emph[t]#sub[p] + 2,3 · #emph[t]#sub[a] por semana. Esses tempos não foram medidos, por isso ficam como parâmetros.

#strong[Quando compensa agir sobre um alerta (ilustração).] Seja #emph[r] a razão entre o ganho líquido de agir sobre um alerta certo e a perda de agir sobre um alerta errado (rever, reforçar a reposição e ficar com stock a mais). Em média, agir compensa se #emph[p] · ganho > (1 − #emph[p]) · perda, isto é, se #emph[r] > (1 − #emph[p])/#emph[p], a razão entre falsos positivos e acertos. Com as precisões de 2019, o limiar é de cerca de 2,0 no M2 (259 ÷ 128) e de 3,9 no M0 (479 ÷ 122): com o M2, um acerto tem de valer pelo menos o dobro de um engano; com o M0, quase o quádruplo. A conta assume ganho e perda iguais em todos os produtos, deixa os produtos do top-10% sem alerta como estariam na opção A e usa a precisão de 2019, que não é independente. Mostra de que grandezas depende a resposta, mas não a dá: o ganho e a perda teriam de vir da empresa.

#strong[Plano de piloto (proposta, não testada).] Só decisões reais respondem à pergunta. O desenho proposto é este:

- #strong[Unidade:] a semana de lançamento, alternando semanas com e sem alertas visíveis. É a unidade do #emph[bootstrap] por conglomerado (#ref(<sec-7-robustez>)), porque os produtos da mesma semana partilham a estação e o abastecimento. Alternativas rejeitadas: comparar antes e depois, que confunde o efeito do sistema com o da estação; dividir as lojas, porque os mesmos produtos e a mesma equipa de planeamento servem todas; e dividir os produtos da mesma semana, porque quem decide veria os alertas de uns ao decidir sobre os outros.
- #strong[Ameaças:] a equipa é a mesma nos dois braços e pode levar o que aprende com os alertas para as semanas sem sistema, o que esbate a diferença; o stock e a capacidade de reposição são partilhados pelos produtos à venda ao mesmo tempo, e reforçar os que têm alerta pode atrasar os outros, o que a exagera. Além disso, a reposição muda o próprio top-10% (#ref(<tab-9-pressupostos>)). Por isso, a métrica principal acompanha-se das unidades vendidas nos talões por unidade reposta, que desceriam se o sistema desviasse stock para produtos sem procura.
- #strong[Métrica, sem preços:] a fração das unidades repostas entre D+14 e D+28 que vai para os produtos que acabam no top-10% das unidades de D+14 a D+83. Mede se a reposição que se segue ao alerta vai para os produtos certos, e calcula-se com os factos que o DW já tem (`fact_reposicao` e `fact_compra`), 83 dias depois de cada lançamento.
- #strong[Duração:] a necessária para que o IC 95% da diferença entre braços fique mais estreito do que a diferença mínima que justificaria a adoção, até 52 semanas, que cobrem as duas estações. Como referência, os lançamentos de um ano inteiro (os 1~885 produtos com alvo conhecido dos cortes de 2019) deram, para a precisão no top-10% do M2 face ao M0, um IC de +0,020 a +0,203. Cada braço do piloto teria cerca de metade dos produtos, e o IC seria mais largo.
- #strong[B contra C em dados novos:] nas semanas com sistema, a regra calcula-se sem ser mostrada, e a comparação da #ref(<tab-2-opcoes>) repete-se em coortes que nenhuma escolha do desenho viu. É a validação independente que falta (#ref(<sec-9-1>)).
- #strong[Dados que faltam:] o registo de cada alerta revisto, da decisão tomada e do tempo gasto; o stock em loja e em armazém; as vendas aos clientes sem cartão; e, para passar a dinheiro, o ganho e a perda por alerta.
- #strong[Critério de adoção fixado antes de começar,] como nos pré-registos P-04 a P-07 (#ref(<tab-7-leituras>)). Por exemplo: adotar C se a fração das semanas com sistema for maior, com o IC a excluir o 0, e se a carga de revisão observada couber no tempo da equipa; preferir B se o M2 não superar a regra nas coortes do piloto.
- #strong[Sem requisito novo:] o piloto usa os alertas do RSD2, os dashboards 2 e 7 e os factos que já existem (#ref(<cap-4>)); o registo das decisões fica fora do sistema enquanto o piloto durar.

#strong[Resposta.] Com estes dados, não se sabe se compensa. Sabe-se que, face ao M0, o M2 acerta em mais produtos com menos 214 alertas; que, face à regra, mais simples de manter, a vantagem no top-10% não é estável; e que a resposta depende dos tempos de revisão e da razão #emph[r], que só a empresa pode medir, num piloto como este.

== Síntese
<sec-2-6>
#figure(kind: table, caption: [Síntese da viabilidade])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Dimensão], [Protótipo académico], [Condição para produção],),
    table.hline(),
    [Técnica], [viável e demonstrada: cadeia completa com quatro serviços, micro-lotes semanais medidos, 444 testes aprovados], [ligação a fontes reais; agendamento, monitorização, cópias de segurança e registo de versões dos modelos (RO7, RM7, RM8, RM9)],
    [Económica], [custo de licenças nulo], [dados de custos e margens; teste com decisões reais],
    [Organizacional], [perfis e processos propostos, coerentes com o sistema; contas de demonstração por perfil], [validação com a empresa; formação; piloto com semanas alternadas],
    [Legal e ética], [medidas técnicas de limitação de acesso implementadas; identificadores pseudonimizados de clientes e de autores de reviews fora do Metabase; avaliação jurídica incompleta; RC8 parcial], [base jurídica; retenção e pedidos de eliminação (P-03); termos de utilização dos dados],
    [Ganhos], [ganhos de exatidão medidos em 2019, não independentes; em 2018, o M2 bate o M0, mas não a regra sem modelo no top-10%], [validação em dados novos e medição do efeito nas decisões],
  )]

] <tab-2-6>
O protótipo é viável como demonstração académica. A adoção em produção por uma empresa como a ZAZA é plausível, mas não está demonstrada: depende de condições que este trabalho identifica e não pode verificar.
