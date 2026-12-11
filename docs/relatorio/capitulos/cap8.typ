// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap8_construcao_validacao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Construção, Validação, Documentação e Justificação das Ferramentas
<cap-8>
Este capítulo descreve como o sistema foi construído, com que ferramentas e porquê, como foi testado e validado e como está documentado. Não repete o desenho do sistema (Capítulos #ref(<cap-5>, supplement: none) a #ref(<cap-7>, supplement: none)).

O capítulo distingue três estados:

- #strong[implementado e validado:] existe no código e foi verificado por testes executados, com resultados registados;
- #strong[implementado, com validação parcial:] existe no código, mas parte da verificação ainda não foi executada no computador do grupo;
- #strong[por validar:] previsto, mas ainda não executado. É o caso da recriação do Metabase e dos dashboards num ambiente isolado (8.6).

== Construção por fases e estrutura do repositório
<sec-8-1>
=== Construção por fases
O sistema foi construído em oito fases (0 a 7), cada uma com testes de aceitação próprios. Uma fase só foi dada como concluída depois de os seus testes passarem no computador do grupo e de o grupo a aprovar. A Fase 8 (auditoria, documentação e relatório) está em curso. O planeamento e o cronograma estão no #ref(<cap-3>).

As decisões tomadas durante a construção ficaram registadas em `docs/decisoes.md`:

- 10 decisões de arquitetura (D1--D10), aprovadas antes da implementação;
- 3 cuidados metodológicos (C1--C3), entre eles as regras contra a fuga de informação (C1);
- 75 decisões de implementação (I1--I75), datadas e justificadas.

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa. O papel dessas ferramentas e o do grupo estão descritos no #ref(<cap-3>) (3.2).

=== Estrutura do repositório
O inventário dos ficheiros de código, com função e dimensão, está no #ref(<anexo-i>).

#figure(kind: table, caption: [Estrutura do repositório])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Pasta], [Conteúdo],),
    table.hline(),
    [`docker/`], [`docker-compose.yml`: dois PostgreSQL 16 (origem e DW) e o Metabase],
    [`database/sources/`], [esquema e índices da base de origem],
    [`database/dw/`], [11 ficheiros SQL numerados (`01_esquemas` a `11_vistas_bi`), aplicados por ordem],
    [`database/queries/`], [6 ficheiros SQL, um por dashboard (RSD), com as 43 consultas que dão origem aos 43 cartões do Metabase],
    [`src/bootstrap/`], [criação da origem, do DW e da configuração do Metabase],
    [`src/etl/`], [extratores, transformações, validações de qualidade e carregador],
    [`src/analise/`], [painel, indicadores, variáveis, deteção precoce, previsão e avaliação],
    [`src/metabase/`], [especificação dos 7 dashboards (cartões, filtros, textos) e dos perfis, e provisionamento por API],
    [`src/utils/`], [ligação às bases, controlo de execuções, quarentena, integridade dos CSV e verificações só de leitura (`verificar_fase4` a `verificar_fase7`)],
    [`src/main_etl.py`, `src/main_analise.py`], [pontos de entrada do ETL e da análise, por etapa e data de referência],
    [`tests/`], [12 ficheiros de testes de aceitação, por fase],
    [`notebooks/analise_exploratoria/`], [scripts e resultados da análise exploratória anterior à implementação],
    [`docs/`], [documentação por fase, decisões, registo de progresso, auditoria e relatório],
    [`modelos/`], [reservada; os modelos são retreinados em cada execução e não são guardados (RM9)],
  )]

] <tab-8-1>
Os CSV originais ficam fora do repositório, numa pasta própria, e nunca são alterados. A sua integridade é verificada por um manifesto SHA-256 (RC3).

== Justificação das ferramentas
<sec-8-2>
As ferramentas foram escolhidas na decisão D3, antes da implementação, com dois critérios: usar os componentes mínimos necessários e manter continuidade com as aulas práticas da UC. Não foi feita uma comparação formal com alternativas. As justificações abaixo são as razões dessa escolha e o que a implementação confirmou.

#figure(kind: table, caption: [Ferramentas e justificação])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Ferramenta], [Uso], [Justificação], [Limitação observada],),
    table.hline(),
    [#strong[PostgreSQL 16] (PostgreSQL Global Development Group, s.d.-b)], [base de origem e #emph[data warehouse], em dois servidores separados], [base relacional usada nas aulas práticas; suporta transações, chaves e `CHECK`, `INSERT … ON CONFLICT` (cargas idempotentes), bloqueios consultivos (uma carga de cada vez por fonte) e esquemas para separar as camadas; o volume (cerca de 1,8 GB no DW) cabe num único servidor], [o desempenho só foi observado com o volume do Visuelle 2.0; volumes muito maiores exigiriam reavaliar o desempenho e a arquitetura (por exemplo, particionamento ou réplicas de leitura), não necessariamente substituir a tecnologia (#ref(<cap-9>))],
    [#strong[Python] com #strong[pandas] (McKinney, 2010), #strong[NumPy] e #strong[SciPy]], [ETL, indicadores e variáveis], [linguagem usada nas aulas e na análise exploratória; o pandas trata bem a passagem de formato largo para longo e as agregações semanais], [o tratamento é feito em memória; adequado ao volume atual],
    [#strong[SQLAlchemy] e #strong[psycopg2]], [ligação às bases], [controlo explícito das transações (uma por fonte) e cópia em massa para a carga], [---],
    [#strong[scikit-learn] (Pedregosa et al., 2011)], [modelos de deteção precoce por produto (`HistGradientBoostingRegressor`)], [implementação madura de #emph[gradient boosting]\; `random_state` fixo para resultados reprodutíveis], [---],
    [#strong[NumPy] (mínimos quadrados)], [regressões com momentum da previsão por atributo], [modelos pequenos, com poucas variáveis, sem necessidade de uma biblioteca adicional], [---],
    [#strong[statsmodels] (Seabold & Perktold, 2010)], [alisamento exponencial (ETS)], [implementação de referência de modelos de séries temporais], [o ETS difere na 3.ª casa decimal entre Windows e Linux (documentado; sem efeito nas conclusões)],
    [#strong[Metabase] (edição #emph[open source], v0.58.38; Metabase, s.d.-a)], [7 dashboards, um por RSD, com acesso por perfil], [usado no projeto de referência do ano anterior; liga-se diretamente ao PostgreSQL; tem uma API que permite criar os dashboards por código e controlar permissões], [algumas opções de visualização não tiveram efeito na v0.58 (gráficos de barras com \"Outros\", B4); os metadados ficam no servidor do DW (RM8)],
    [#strong[Docker Compose] (Docker Inc., s.d.-a)], [arranque das duas bases e do Metabase no computador do grupo], [versões fixas das imagens e configuração num só ficheiro (I4). O computador do grupo (Windows, Docker Desktop) e o ambiente de desenvolvimento (Linux) são ambientes distintos, com o mesmo código, as mesmas versões principais (PostgreSQL 16, Python 3.14) e configurações comparáveis], [exige Docker Desktop no Windows (condições de licença no #ref(<cap-2>))],
    [#strong[pytest]], [testes de aceitação], [marcadores para separar testes rápidos, lentos, completos, de Docker e de Metabase (8.3); bases temporárias criadas e apagadas pelos testes], [a bateria rápida demora cerca de 20 minutos no computador do grupo],
  )]

] <tab-8-2>
Foram excluídos de propósito (D3): bases não relacionais, processamento distribuído, filas de mensagens e orquestradores dedicados. Nenhuma das fontes o exigia. O agendamento fica como proposta para produção (RO7).

== Estratégia de testes
<sec-8-3>
=== Tipos de testes
#figure(kind: table, caption: [Tipos de testes e o que verificam])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Tipo], [O que verifica], [Exemplos],),
    table.hline(),
    [Estrutura], [esquemas, chaves, restrições, permissões], [39 tabelas e 7 vistas no DW; chaves estrangeiras validadas; papel do Metabase com `SELECT` só nos 14 objetos autorizados],
    [Reconciliação], [os dados não mudam entre camadas], [CSV = origem; origem = DW, com as diferenças explicadas pela quarentena],
    [Qualidade], [regras Q01--Q10 e quarentena], [contagens de quarentena por regra; nenhuma linha apagada],
    [Comportamento do ETL], [idempotência, recusas, falhas e retoma], [repetir uma carga não altera os dados de negócio; uma falha não deixa nenhuma fonte parcialmente aplicada; a carga inicial interrompida pode ser retomada (I75)],
    [Anti-fuga (C1)], [nenhuma variável usa informação posterior à data de previsão], [perturbar com dados reais o período-alvo e confirmar que as variáveis não mudam (#ref(<cap-7>))],
    [Resultados], [os números publicados são reproduzidos], [MAE do sazonal ingénuo; M2 melhor do que M0 nas três métricas; março de 2020 sinalizado como anomalia],
    [Dashboards], [consultas, cartões e textos obrigatórios], [todos os cartões com dados; avisos de validade presentes; acessos indevidos recusados],
  )]

] <tab-8-3>
=== Atomicidade e idempotência
Os testes verificam duas propriedades com âmbitos precisos:

- #strong[Atomicidade por fonte, não por etapa.] Cada fonte da etapa `factos_internos` (talões, reposições, relatório) é carregada numa transação própria, que inclui `raw`, `stg`, o facto, a quarentena e o #emph[watermark] (I32). Se a 2.ª fonte falhar, a 1.ª já pode estar confirmada, mas a fonte que falhou fica exatamente como estava: nenhuma transação de uma fonte fica parcialmente aplicada. A retoma (I75) carrega só as fontes em falta.
- #strong[Idempotência dos dados de negócio.] Repetir uma carga com a mesma data de referência não altera as dimensões, os factos nem a quarentena. Os metadados técnicos de execução podem mudar: cada execução fica registada no esquema `ctl` com a sua data e o seu resumo.

=== Onde correm os testes
Os testes que carregam ou alteram dados correm, em regra, em #strong[bases temporárias] no servidor do DW, criadas e apagadas pelos próprios testes. Não tocam no DW principal nem na base de origem do ambiente em que correm.

Há duas exceções:

- #strong[Os 4 testes de idempotência] (Fases 3, 4, 5 e 6): repetem, sobre o DW principal do ambiente, a carga das fontes internas, a do Google Trends, a análise e a previsão, só para confirmar que nada muda nos dados de negócio.
- #strong[Os 2 testes `lento`] (`test_fase1_reimportacao`): apagam e recriam a base de origem do ambiente em que correm, para verificar que a reimportação produz exatamente o mesmo resultado e que uma falha a meio deixa a base como estava. Por serem destrutivos, #strong[não foram executados no computador do grupo]\; só correram no ambiente de desenvolvimento.

=== Marcadores
#figure(kind: table, caption: [Grupos de testes (208 no total)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Grupo], [Nº], [Quando corre],),
    table.hline(),
    [Rápidos (`not lento and not completo`)], [201], [em cada fase e no fim; incluem os testes de Docker e de Metabase],
    [`completo`], [5], [carga de todo o histórico em bases temporárias: equivalência entre carga incremental e carga única, reconciliação total (4) e anomalia de março de 2020 (1); vários minutos],
    [`lento`], [2], [apagam e recriam a base de origem; destrutivos],
  )]

] <tab-8-4>
#figure(kind: table, caption: [Testes por fase])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Fase], [Ficheiros], [Testes],),
    table.hline(),
    [0 --- Estrutura e ambiente], [`test_fase0_*` (4)], [24],
    [1 --- Base de origem], [`test_fase1_origem`, `test_fase1_reimportacao`], [41 (2 lentos)],
    [2 --- DW: esquemas, controlo e dimensões], [`test_fase2_dw`], [34],
    [3 --- ETL dos factos internos], [`test_fase3_factos`], [24 (4 `completo`)],
    [4 --- Google Trends], [`test_fase4_google_trends`], [23],
    [5 --- Indicadores e deteção precoce], [`test_fase5_analise`], [18 (1 `completo`)],
    [6 --- Previsão por atributo], [`test_fase6_previsao`], [12],
    [7 --- Metabase], [`test_fase7_metabase`], [32],
  )]

] <tab-8-5>
Além dos testes, as Fases 4 a 7 têm verificações só de leitura sobre o DW principal de cada ambiente (`verificar_fase4` a `verificar_fase7`).

=== Pirâmide de testes, integração contínua e #emph[hook] (decisão D-08, 10/11/2026)
As Tabelas #ref(<tab-8-4>, supplement: none) e #ref(<tab-8-5>, supplement: none) contam os testes das Fases 0 a 7, a 31/10/2026. A bateria passou depois a 308 testes, com as Fases 9 e 10 e as decisões D-03, D-09, D-12 e D-08. Organiza-se em pirâmide (ADR-0016):

- #strong[Testes unitários:] 101, marcados `unitario`, em `tests/unitarios/` e nas fases. Usam dados sintéticos e valores calculados à mão, não precisam das bases e correm em ≈ 8 s. Cobrem as transformações e as regras de qualidade, o calendário, os indicadores e as variáveis D+14 (incluindo as regras anti-fuga), as métricas e a avaliação dos alertas.
- #strong[Integração contínua:] a CI do GitHub (`.github/workflows/ci.yml`) instala o `requirements.lock`, corre a verificação estática (`ruff`) e os testes unitários em cada #emph[pull request].
- #strong[#emph[Hook] de pré-commit do Git:] recusa ficheiros com mais de 5 MB e dados brutos, e corre os testes unitários antes de cada commit com código.
- #strong[Testes de integração e de aceitação por fase:] continuam a correr sobre as bases e os dados reais, à mão, porque os dados não estão no Git.

== Validação no computador do grupo
<sec-8-4>
Cada fase foi validada no computador do grupo (Windows, Docker Desktop, Python 3.14), além do ambiente de desenvolvimento. O #ref(<anexo-e>) resume os testes e os resultados por fase e por ambiente.

#figure(kind: table, caption: [Validação por fase no computador do grupo])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Fase], [Resultado registado], [Observações],),
    table.hline(),
    [0], [24/24], [---],
    [1], [63 testes aprovados (24 da Fase 0 + 39 da Fase 1)], [os 2 testes lentos não foram executados, por opção, para não recriar a origem],
    [2], [97 aprovados], [idem],
    [3], [114 aprovados], [testes `completo` não executados neste computador],
    [4], [`verificar_fase4` 30/30; 137 aprovados], [---],
    [5], [`verificar_fase5` 18/18; 154 aprovados], [---],
    [6], [`verificar_fase6` 13/13; 166 aprovados], [---],
    [7], [43 cartões com dados; `verificar_fase7` 12/12; 32 testes da Fase 7 aprovados], [depois das correções da auditoria],
    [Final (31/10/2026)], [bateria rápida: #strong[201 aprovados, 0 ignorados, 0 falhados], 7 não selecionados (os `lento` e `completo`); 20 min 38 s], [com Docker e Metabase ligados, depois da correção I75],
  )]

] <tab-8-6>
Os números de cada fase são cumulativos: a bateria de cada fase inclui as anteriores.

#figure(kind: table, caption: [Estado da validação por grupo de testes])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Grupo], [Ambiente de desenvolvimento], [Computador do grupo],),
    table.hline(),
    [Rápidos (201)], [aprovados (exceto o teste dos contentores, que não existem nesse ambiente)], [#strong[201 aprovados]],
    [`completo` (5)], [#strong[5 aprovados] (9 min 27 s, depois da correção I75)], [não executados],
    [`lento` (2)], [aprovados], [não executados, por opção],
  )]

] <tab-8-7>
Os testes `completo` e `lento` estão, por isso, validados só no ambiente de desenvolvimento. Este ambiente usa o mesmo código e os mesmos CSV (verificados por SHA-256), mas não é o computador do grupo.

== Auditoria técnica interna
<sec-8-5>
Depois da Fase 7, foi feita uma auditoria técnica global ao sistema. É uma auditoria #strong[interna]: foi conduzida no âmbito do próprio projeto, com apoio de IA, e não por uma entidade externa. Os scripts de evidência são só de leitura e estão em `docs/auditoria/`\; o relatório está em `docs/auditoria_fase8.md`.

A auditoria recalculou os resultados de forma independente do código das fases, a partir dos CSV ou dos factos de base. As evidências essenciais da auditoria e da validação de ponta a ponta estão no #ref(<anexo-f>):

#figure(kind: table, caption: [Resultados da auditoria])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Verificação], [Resultado],),
    table.hline(),
    [CSV → origem], [reconciliação completa],
    [Origem → DW], [talões iguais linha a linha; diferenças explicadas pela quarentena],
    [Indicadores], [recalculados, diferença 0],
    [Métricas de previsão e de deteção], [recalculadas, diferença ≤ 10#super[−15]],
    [Anti-fuga], [confirmado no código e nos dados],
    [Dashboards], [iguais ao DW],
    [DW do grupo vs DW de desenvolvimento], [iguais, exceto o ETS na 3.ª casa decimal],
  )]

] <tab-8-8>
Não foi encontrado nenhum erro de dados nem de cálculo. Foram encontrados 3 problemas de gravidade média e 7 de gravidade baixa, todos de apresentação, configuração ou documentação. Os principais:

- #strong[M1:] o dashboard 2 não distinguia a precisão dos alertas (37,5%) da precisão de ordenação (0,53);
- #strong[M2:] a partilha pública do Metabase estava ativa;
- #strong[M3:] faltava a ressalva de validade de 2019 no dashboard 2.

O grupo aprovou as correções de M1--M3, B1--B3, B5 e B6, que foram aplicadas e validadas no computador do grupo (#ref(<tab-8-6>), Fase 7). B4 (cosmético) e B7 ficaram como estavam.

A auditoria não cobriu a retoma de uma carga inicial interrompida a meio. Esse problema foi encontrado depois, na revisão do #ref(<cap-6>), e corrigido com a decisão I75 e 3 testes novos.

== Reprodutibilidade
<sec-8-6>
=== O que está implementado
O sistema pode ser recriado a partir de scripts, sem passos manuais na base de dados:

- #strong[bases:] `importar_origem` cria e povoa a origem a partir dos CSV; `criar_dw` cria o DW e `criar_dw --atualizar` aplica ficheiros SQL novos sem apagar dados (RM2);
- #strong[cargas e análise:] `main_etl` e `main_analise`, por etapa e data de referência;
- #strong[dashboards como código:] consultas em `database/queries/`, especificação em `src/metabase/dashboards.py` e provisionamento idempotente por API (RM3);
- #strong[modelos determinísticos:] `random_state = 0`\; os modelos são retreinados em cada execução (RM6);
- #strong[ambiente:] imagens com versão fixa no Docker Compose e dependências em `requirements.txt`.

A sequência completa de comandos está no `README.md` (secção \"Utilização\") e no #ref(<anexo-h>). A 01/11/2026, a secção \"Utilização\" do README foi corrigida (alteração só documental): o Metabase passou a arrancar depois de `configurar_metabase`, e os testes destrutivos ficaram separados da verificação normal. Cada fase foi construída com estes comandos, e a auditoria confirmou que o DW do grupo é igual ao de desenvolvimento.

=== Dois âmbitos de reprodução
A reprodução de ponta a ponta tem dois âmbitos diferentes:

- #strong[Cadeia de dados e análise:] origem, DW, ETL, indicadores, modelos e avaliação, a partir de bases vazias.
- #strong[Sistema completo:] a cadeia anterior mais o Metabase e os dashboards, recriados num Metabase isolado, com a sua própria base de metadados.

Só o primeiro âmbito foi validado (#ref(<tab-8-9>)).

=== Validação da cadeia de dados e análise (31/10/2026)
Com autorização do grupo, a sequência do README foi executada a partir de bases vazias, com a versão final do código, os CSV originais e a referência 2020-02-24. Detalhes e evidência: `docs/validacao_e2e.md` e `docs/auditoria/e2e/`.

#strong[Condições.] A execução foi feita no ambiente de desenvolvimento (Linux), sem ligação às bases do computador do grupo:

- foram usadas bases temporárias novas, com nomes próprios: `visuelle_origem_e2e_20261031` e `visuelle_dw_e2e_20261031`\;
- antes de cada comando, um guarda confirmou o servidor, a porta e `current_database()` de todas as ligações;
- o código usado é igual ao do computador do grupo (SHA-256 dos 65 ficheiros de código, SQL e configuração);
- os CSV coincidem com o manifesto;
- as bases principais do ambiente (`visuelle_origem`, `visuelle_dw`, `metabase_app`) tinham a mesma impressão digital antes e depois.

#strong[Execução.] Todos os passos terminaram sem erros, em cerca de 7 minutos. As verificações só de leitura deram 30/30 (Fase 4), 18/18 (Fase 5) e 13/13 (Fase 6).

#strong[Comparação, só de leitura, com o DW de referência do ambiente de desenvolvimento] (`visuelle_dw`, construído fase a fase nesse ambiente). Esta execução não foi comparada diretamente com o DW do computador do grupo. A equivalência entre o DW de desenvolvimento e o do grupo vem de verificações anteriores: a auditoria da Fase 8 comparou contagens e somas através do Metabase do grupo (8.5).

- #strong[origem:] as 9 tabelas são iguais em contagens e conteúdo;
- #strong[DW:] 25 das 39 tabelas são iguais em contagens e conteúdo, incluindo as chaves: as 5 dimensões, os 6 factos, as 5 tabelas de `ml`, 6 tabelas de `raw` com os incrementos extraídos e 3 de controlo (#emph[watermarks], regras de qualidade e registo do ficheiro externo). A quarentena tem o mesmo conteúdo; só o identificador interno difere. As contagens, somas, indicadores, métricas e previsões coincidem;
- #strong[ETS:] as previsões são iguais, porque as duas bases foram calculadas em Linux. A diferença na 3.ª casa decimal entre Windows e Linux, já documentada, não foi medida de novo;
- #strong[14 tabelas diferem, todas técnicas ou de histórico:] o registo de execuções e de deteções da quarentena (o DW de referência foi construído fase a fase, com reexecuções); 4 erros de desenvolvimento já corrigidos; a forma como os ficheiros SQL foram aplicados (`criar` ou `--atualizar`); cópias repetidas de dados mestre da Fase 2, anteriores a I31; e as tabelas transitórias `stg`, esvaziadas no início de cada carga.

#strong[Reprodução na auditoria inicial (07--08/11/2026).] A auditoria repetiu a sequência do README num clone limpo do repositório, em Windows, numa stack Docker Compose isolada (projeto `zaza_auditoria`, com portas próprias), incluindo o Metabase. Resultados:

- todos os passos terminaram sem erros, em cerca de 24,5 minutos;
- as contagens e somas de negócio coincidiram com as registadas na Fase 8;
- repetir a carga à mesma data não alterou os dados de negócio;
- a bateria completa deu 208/208 testes, incluindo os 5 `completo` e os 2 `lento`\;
- o Metabase, configurado e provisionado do zero, deu 12/12 em `verificar_fase7`, com os 43 cartões a devolver dados.

O detalhe está na secção 3 de `docs/auditoria/2026-11-08-auditoria-inicial.md`.

#figure(kind: table, caption: [Âmbito da reprodução de ponta a ponta])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Componente], [31/10/2026: Linux, bases temporárias], [07--08/11/2026: auditoria, Windows, clone limpo e stack Compose isolada],),
    table.hline(),
    [Base de origem (a partir dos CSV)], [#strong[sim], igual à origem de referência do ambiente de desenvolvimento], [#strong[sim], com os CSV verificados pelo manifesto],
    [DW: estrutura, dimensões, factos, quarentena, #emph[watermarks]], [#strong[sim], igual ao DW de referência do ambiente de desenvolvimento nos dados de negócio], [#strong[sim]: contagens e somas de negócio iguais às da Fase 8],
    [Indicadores, modelos, previsões e avaliação], [#strong[sim], igual nos dados de negócio], [#strong[sim]\; o ETS difere na 3.ª casa decimal entre Windows e Linux, como já documentado],
    [Metabase e dashboards], [#strong[não]], [#strong[sim]: `verificar_fase7` 12/12 e 43 cartões com dados],
    [Arranque por Docker Compose], [#strong[não]: as bases temporárias foram criadas diretamente no PostgreSQL], [#strong[sim]],
    [Execução em Windows, num computador do grupo], [#strong[não]], [#strong[sim], incluindo os testes `completo` e `lento`],
  )]

] <tab-8-9>
Com as duas reproduções, todo o sistema, incluindo a interface, foi recriado a partir dos scripts. O requisito RM1 passa a #strong[implementado] (#ref(<cap-4>)).

== Documentação
<sec-8-7>
#figure(kind: table, caption: [Documentação do projeto])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Documento], [Conteúdo], [Público],),
    table.hline(),
    [`README.md`], [arquitetura, estrutura, comandos de instalação e de execução], [quem instala e opera o sistema],
    [`docs/fase0_ambiente.md` a `docs/fase7_metabase.md`], [desenho, decisões, testes, resultados e limitações de cada fase], [engenharia e ciência de dados],
    [`docs/decisoes.md`], [decisões D1--D10, cuidados C1--C3 e decisões de implementação I1--I75, com data e justificação], [todo o grupo; base do relatório],
    [`docs/plano_implementacao.md`], [plano por fases e testes de aceitação], [planeamento],
    [`docs/registo_progresso.md`], [resultados de cada fase, por ambiente, com data], [acompanhamento],
    [`docs/acompanhamento_projeto.xlsx`], [plano de fases, testes, decisões e ficheiros], [acompanhamento],
    [`docs/auditoria_fase8.md` e `docs/auditoria/`], [auditoria técnica interna e scripts de evidência], [verificação],
    [`docs/validacao_e2e.md` e `docs/auditoria/e2e/`], [validação de ponta a ponta da cadeia de dados e análise], [verificação],
    [`notebooks/analise_exploratoria/README.md`], [testes exploratórios e resultados], [ciência de dados],
    [textos dos dashboards], [validade e limitações junto dos resultados (RC9)], [utilizadores de negócio],
  )]

] <tab-8-10>
A documentação também foi corrigida quando se afastava do código. Por exemplo, a auditoria marcou como substituída a proposta técnica inicial (B6) e corrigiu a descrição do momentum (B1, I72).

== Síntese
<sec-8-8>
#figure(kind: table, caption: [Estado da construção e da validação])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Aspeto], [Estado],),
    table.hline(),
    [Construção por fases, com testes de aceitação], [implementado e validado],
    [Bateria rápida (201 testes) no computador do grupo], [validada (31/10/2026)],
    [Testes `completo` e `lento`], [validados no ambiente de desenvolvimento e, na auditoria de 07--08/11/2026, em Windows, sobre bases isoladas],
    [Auditoria técnica interna e correções aprovadas], [concluída; correções validadas no computador do grupo],
    [Recriação por scripts e dashboards como código], [implementado],
    [Reprodução de ponta a ponta da cadeia de dados e análise, a partir de bases vazias, com a versão final do código], [#strong[validada] em Linux, no ambiente de desenvolvimento (31/10/2026): igual ao DW de referência desse ambiente nos dados de negócio; sem qualquer alteração ao sistema do computador do grupo],
    [Reprodução do sistema completo, com um Metabase isolado], [#strong[validada] na auditoria de 07--08/11/2026 (Windows, stack Compose isolada); RM1 implementado],
    [Documentação por fase, decisões e registo], [implementado e mantido],
  )]

] <tab-8-11>
