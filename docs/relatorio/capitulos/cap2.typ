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
- testes: na verificação final de 11/12/2026, 444 dos 445 testes passaram; 1 ficou ignorado, porque o pandoc não está instalado neste computador. A bateria por omissão (434 testes) demorou 30 min 19 s, os 6 testes `lento` 6 min 04 s e os 5 `completo` 16 min 45 s; a 10/12/2026, com 401 testes, demoraram 48 min, 8 min e 22 min (#ref(<cap-8>)).

Estes números indicam que o volume do Visuelle 2.0 não exige infraestrutura distribuída. Numa máquina de 8 GB, como as de parte do grupo, a carga das reviews cabe com pouca folga, se as etapas correrem uma de cada vez. Os números não permitem extrapolar o desempenho para o volume total de vendas de uma retalhista, porque os talões cobrem só os clientes fidelizados. A evolução para mais volume está descrita na #ref(<tab-1-4>).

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
    columns: 3,
    align: (left,left,left,),
    table.header([Categoria], [Protótipo], [Produção (hipotética)],),
    table.hline(),
    [Licenças de software], [sem custo de licença (#ref(<tab-2-1>))], [a confirmar: as condições gratuitas do Docker Desktop dependem da dimensão da empresa; a edição comercial do Metabase é paga, se as funcionalidades da edição livre não chegarem; o MongoDB continua sem custo de licença num uso interno],
    [Infraestrutura], [um computador do grupo], [servidor ou serviço na nuvem, cópias de segurança e um ambiente de testes separado],
    [Integração com sistemas reais], [não aplicável], [extração das bases da empresa e de fontes externas atualizadas],
    [Pessoas], [esforço do grupo, com apoio de IA (#ref(<cap-3>))], [engenharia de dados, ciência de dados e BI (#ref(<sec-2-3>))],
    [Manutenção], [não aplicável], [operação semanal das cargas, monitorização e retreino dos modelos, evolução dos dashboards],
    [Conformidade legal], [não aplicável], [trabalho jurídico e de proteção de dados (#ref(<sec-2-4>))],
  )]

] <tab-2-3>
É plausível que, em produção, a parte mais importante do custo não venha das licenças de software, mas do trabalho de integração com os sistemas reais e de manutenção. Trata-se de uma apreciação qualitativa do grupo: nenhum destes custos foi estimado nem medido.

=== Benefícios
Os benefícios esperados (#ref(<sec-2-5>)) são operacionais: reposições mais bem dirigidas, deteção mais cedo de produtos e atributos com procura forte ou fraca. Os cenários da #ref(<sec-1-cenarios>) mostram onde apareceriam. O seu valor económico depende de grandezas que os dados não contêm, como margens e custos de rutura e de excesso de stock. Para os quantificar, a empresa teria de fornecer esses dados e de comparar decisões tomadas com e sem o sistema durante um período de teste.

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

O passo 3 é essencial. A precisão dos alertas de aceleração foi de 33,1%, com uma cobertura de 67,4% (#ref(<cap-7>)): dois em cada três produtos sinalizados não acabaram no top-10% real. A #ref(<sec-1-cenarios>) segue um acerto e um falso positivo de ponta a ponta. Os alertas servem para priorizar a atenção, não para decidir automaticamente.

=== Riscos organizacionais
- #strong[Confiança nos resultados:] os ganhos foram medidos em origens de 2019, que orientaram o desenho. Nos cortes de 2018, nunca usados, o M2 voltou a ter um erro menor do que o M0, mas a regra sem modelo ficou à frente no top-10% (#ref(<cap-7>)). Uma adoção prudente começaria por um período em paralelo com o processo atual.
- #strong[Interpretação das medidas:] talões, relatório de vendas, Google Trends e reviews medem coisas diferentes. Os dashboards mostram textos de validade (RC9), mas os utilizadores precisariam de formação.
- #strong[Dependência de competências técnicas:] a operação exige conhecimentos de SQL, Python, MongoDB e modelação, que a empresa teria de ter ou contratar.

#strong[Conclusão:] os perfis e o processo propostos são coerentes com o sistema construído. A viabilidade organizacional real não foi avaliada: as necessidades, os perfis e os processos foram inferidos dos dados e do enunciado, sem validação por uma empresa real.

== Viabilidade legal e ética
<sec-2-4>
Esta secção identifica as questões legais relevantes e o que o protótipo faz em relação a cada uma. #strong[Não é um parecer jurídico.] O sistema #strong[não é apresentado como conforme com o RGPD].

=== Natureza dos dados de pessoas
#strong[Os clientes dos talões.] Os talões contêm, por linha, um identificador de cliente, a loja, o produto e a data e hora da compra. Não contêm nome, contacto ou morada.

Skenderi et al. (2022) descrevem a identidade dos clientes como anonimizada. O projeto adota uma posição mais prudente e trata o identificador como #strong[pseudonimizado], não como anónimo:

- O RGPD (Regulamento (UE) 2016/679) define #strong[pseudonimização] como o tratamento de dados pessoais de forma que deixem de poder ser atribuídos a um titular específico sem recorrer a informações suplementares, mantidas separadamente (artigo 4.º, n.º 5).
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
    [Identificar cedo os produtos com procura forte (RSD2)], [M2 com talões dos primeiros 14 dias, nos 4 cortes de 2019: WAPE 0,490 → 0,426 face ao M0; precisão no top-10% 0,386 → 0,506; alertas com precisão de 33,1% e cobertura de 67,4%; vale 14 dias de vendas face à regra sem modelo. Nos 4 cortes de 2018: o M2 volta a bater o M0 na WAPE, em média (melhor em 3 de 4), mas a regra sem modelo fica à frente no top-10%], [#strong[medido]\; 2019 não é validação independente; 2018 confirma o ganho face ao M0; face à regra, só no Spearman, não no top-10%],
    [Prever a procura de curto prazo por atributo (RSD3)], [momentum dos talões melhora o sazonal ingénuo a 1 semana (categoria +12%, cor +6%, tecido +5%; no tecido o intervalo toca o 0)], [#strong[medido], só nas origens de 2019; a 4 e 8 semanas só se mantém na categoria; nas origens de 23/12/2019 a fevereiro de 2020, sem ganho],
    [Detetar subidas e quedas anómalas por atributo (RSD1)], [192 alertas em 3~775 semanas de atributo (5,1%); persistem 3,7 a 4 vezes mais do que a taxa de base; março de 2020 sinalizado como queda anómala], [#strong[medido] como persistência; a utilidade dos alertas para decisões não foi avaliada],
    [Usar o interesse de pesquisa para antecipar a procura (RSD5)], [sem ganho consistente na deteção nem na previsão, também depois de corrigida a escala do Google Trends], [#strong[não demonstrado]: o Google Trends fica só descritivo],
    [Usar a opinião online para antecipar a procura (decisão D-01a)], [juntas ao momentum, as reviews melhoram o MAE em 0 das 9 combinações de atributo e horizonte], [#strong[não demonstrado]: as reviews ficam fora dos dashboards],
    [Planear a reposição por loja (RSD7)], [dashboard 7: talões, reposições e produtos em alerta por loja e semana], [#strong[implementado] como funcionalidade; o efeito nas decisões não foi medido],
    [Escolher modelos com base em evidência (RSD4) e confiar nos dados (RSD6)], [avaliação emparelhada com intervalos de confiança, por conglomerado nos cortes de 2018 e 2019; 13 regras de qualidade, reconciliação e controlo de execuções], [#strong[implementado] como funcionalidade; o efeito nas decisões não foi medido],
    [Reduzir ruturas e excesso de stock; melhorar margens], [nenhuma: não há custos nem preços absolutos, nem decisões tomadas com o sistema], [#strong[hipotético]],
  )]

] <tab-2-5>
Os ganhos medidos são ganhos de #strong[exatidão estatística] sobre dados históricos. Não são ganhos operacionais nem financeiros demonstrados. Passar de uns aos outros exigiria um teste com decisões reais da empresa.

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
    [Organizacional], [perfis e processos propostos, coerentes com o sistema; contas de demonstração por perfil], [validação com a empresa; formação; período em paralelo],
    [Legal e ética], [medidas técnicas de limitação de acesso implementadas; identificadores pseudonimizados de clientes e de autores de reviews fora do Metabase; avaliação jurídica incompleta; RC8 parcial], [base jurídica; retenção e pedidos de eliminação (P-03); termos de utilização dos dados],
    [Ganhos], [ganhos de exatidão medidos em 2019, não independentes; em 2018, o M2 bate o M0, mas não a regra sem modelo no top-10%], [validação em dados novos e medição do efeito nas decisões],
  )]

] <tab-2-6>
O protótipo é viável como demonstração académica. A adoção em produção por uma empresa como a ZAZA é plausível, mas não está demonstrada: depende de condições que este trabalho identifica e não pode verificar.
