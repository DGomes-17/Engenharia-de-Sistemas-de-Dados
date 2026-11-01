# 4. Levantamento de Requisitos e Perfis de Utilização

> **Aprovado pelo grupo** (31/10/2026). A numeração das figuras e tabelas é provisória até chegar o modelo do docente.

Este capítulo apresenta:
- o método de levantamento (4.1);
- os perfis de utilização (4.2);
- os requisitos de suporte à decisão, RSD (4.3);
- os requisitos operacionais (RO), de controlo (RC) e de manutenção (RM) (4.4);
- os requisitos por processo (4.5);
- as matrizes perfil × processo e perfil × requisito (4.6);
- as áreas operacionais da empresa (4.7);
- a rastreabilidade entre requisitos, implementação e testes (4.8).

## 4.1 Método de levantamento

### Fontes do levantamento

**Não houve entrevistas nem contacto com a Nuna Lie.** Os requisitos foram levantados por **análise documental e dos dados**, a partir de cinco fontes:
1. **Enunciado do trabalho:** define o objetivo (deteção precoce de tendências e previsão da procura) e os elementos obrigatórios.
2. **Conteúdo do Visuelle 2.0:** determina que decisões podem ser apoiadas com os dados existentes e quais não podem. Por exemplo, não há preços absolutos, custos nem atributos das lojas.
3. **Análise exploratória** (`notebooks/analise_exploratoria/`): mostrou que sinais têm valor (talões das primeiras semanas, momentum) e quais não têm. Não mostraram valor o Google Trends e os dados meteorológicos incluídos no Visuelle 2.0. A meteorologia foi testada só nessa análise (`teste3_meteorologia.py`; decisão D10) e não entra no sistema.
4. **Materiais das aulas (PL01–PL04; Universidade do Minho, 2026b):** mapeamentos, validações, watermarks, quarentena e BPMN.
5. **Projeto de referência NextByte (2025/26):** estrutura dos requisitos (RSD, RO, RC, RM) e um dashboard por requisito.

Os perfis e os requisitos são, portanto, **propostos para o cenário académico**. Representam necessidades plausíveis de uma retalhista de moda, não necessidades confirmadas pela empresa.

### Momento em que foram definidos

| Elemento | Quando foi definido | Documento |
|---|---|---|
| Perfis de utilização | proposta técnica, 30/10/2026 | `docs/proposta_tecnica.md` |
| RSD1–RSD6 | Fase 7, 31/10/2026, ao construir os dashboards | `docs/fase7_metabase.md` §6 |
| Regras de qualidade (Q01–Q10) e anti-fuga (C1) | plano e Fases 2–5, 30–31/10/2026 | `docs/decisoes.md`, documentação de cada fase |
| RO, RC e RM | **formalizados na redação deste capítulo** (31/10/2026), a partir das regras e decisões já implementadas | este capítulo |
| Prioridades MoSCoW | atribuídas na redação deste capítulo | este capítulo |

Os RO, RC e RM descrevem, em grande parte, propriedades que o sistema já tinha quando foram escritos. Não são apresentados como requisitos levantados antes da implementação. Cada um indica se está **implementado**, **parcialmente implementado** ou se é apenas uma **proposta para um sistema em produção**.

**Prioridades MoSCoW:**
- **Must:** indispensável para cumprir o enunciado ou para os resultados serem fiáveis.
- **Should:** importante, mas o sistema funciona sem ele.
- **Could:** desejável num sistema em produção.
- **Won't (nesta versão):** fora do âmbito, por decisão ou por falta de dados.

## 4.2 Perfis de utilização

Os sete perfis seguintes são **propostos para o cenário**. No projeto, os perfis técnicos foram desempenhados pelo grupo, com apoio de IA (3.2). Os perfis de negócio não têm utilizadores reais.

**Tabela 4.1 — Perfis de utilização**

| Perfil | Objetivo | Decisões apoiadas | Informação de que precisa | Acesso proposto |
|---|---|---|---|---|
| **Direção** | acompanhar a procura agregada e decidir a adoção do sistema | prioridades de coleção; confiança nos modelos | tendências por atributo; qualidade dos modelos | dashboards 1 e 4, só leitura |
| **Gestor de categoria** | perceber que categorias, cores e tecidos sobem ou descem; avaliar produtos recém-lançados | reforçar ou retirar atributos e produtos | intensidade, crescimento, alertas de anomalia; alertas de produto aos 14 dias | dashboards 1 e 2, só leitura |
| **Planeamento e reposição** | antecipar a procura de curto prazo | quantidades e momento das reposições | previsões a 1, 4 e 8 semanas; alertas de aceleração | dashboards 2 e 3, só leitura |
| **Marketing e CRM** | relacionar procura dos clientes fidelizados e interesse de pesquisa | campanhas e comunicação por atributo | séries de procura e de Google Trends (descritivas) | dashboard 5, só leitura |
| **Engenheiro de dados** | garantir cargas corretas e completas | repetir ou corrigir cargas; tratar a quarentena | execuções, watermarks, quarentena, reconciliação | bases de dados e dashboard 6 |
| **Cientista de dados** | desenvolver, avaliar e manter os modelos | escolher modelos; decidir retreinos | métricas, comparações emparelhadas, previsões vs real | esquema `ml`, dashboards 3 e 4 |
| **Analista de BI** | manter os dashboards e apoiar os utilizadores de negócio | alterar consultas e textos | vistas do DW; consultas SQL versionadas | administração do Metabase e `database/queries/` |

## 4.3 Requisitos de suporte à decisão (RSD)

Cada RSD corresponde a um dashboard (Capítulo 7, 7.7). Todos foram definidos a 31/10/2026, na Fase 7.

**Tabela 4.2 — Requisitos de suporte à decisão**

| ID | Requisito | Agente de decisão | Prioridade | Justificação | Estado |
|---|---|---|---|---|---|
| RSD1 | Acompanhar a procura por categoria, cor e tecido e detetar subidas ou quedas anómalas | direção, gestor de categoria | Must | objetivo central do enunciado: tendências, crescimento, aceleração e situações extraordinárias | implementado (dashboard 1) |
| RSD2 | Identificar aos 14 dias de vida os produtos com procura promissora | gestor de categoria, planeamento | Must | deteção precoce pedida pelo enunciado; o sinal útil é o dos talões das primeiras semanas | implementado (dashboard 2); sem alertas atuais, porque não há lançamentos depois de 12/2019 |
| RSD3 | Comparar previsões com valores observados, por atributo e por produto | planeamento, cientista de dados | Must | previsão da procura pedida pelo enunciado; o utilizador precisa de ver o erro | implementado (dashboard 3) |
| RSD4 | Escolher modelos com base numa avaliação comparável e com a validade indicada | cientista de dados, direção | Must | avaliação com métricas apropriadas pedida pelo enunciado | implementado (dashboard 4) |
| RSD5 | Comparar a procura com o interesse de pesquisa, de forma descritiva | marketing e CRM | Should | integra a fonte de natureza distinta; a utilidade preditiva não foi demonstrada | implementado (dashboard 5), só descritivo |
| RSD6 | Confiar nos dados: qualidade, cargas e limitações | engenheiro de dados, analista de BI | Should | sem confiança nos dados, os restantes requisitos perdem valor | implementado (dashboard 6) |

**Fora do âmbito (Won't nesta versão):**
- requisitos financeiros (margem, valor das vendas em euros, custo de ruturas): o dataset não tem preços absolutos nem custos;
- requisitos por loja ou região: as lojas não têm atributos;
- requisitos sobre imagens de produto (D9).

## 4.4 Requisitos operacionais, de controlo e de manutenção

As colunas "Estado" e "Evidência" ligam cada requisito ao que existe no repositório. A secção 4.8 resume esta rastreabilidade.

**Tabela 4.3 — Requisitos operacionais (RO)**

| ID | Requisito | Prioridade | Estado | Evidência |
|---|---|---|---|---|
| RO1 | Carregar os dados de forma incremental, por data de referência | Must | implementado; execução manual | `main_etl.py --modo incremental`; testes de equivalência (Cap. 6) |
| RO2 | Permitir repetir e retomar cargas sem duplicar dados | Must | implementado | idempotência por `ON CONFLICT`; retoma da carga inicial (I75); testes de idempotência e retoma |
| RO3 | O ETL não escreve no sistema de origem | Must | implementado | extração em transação só de leitura; teste "origem intacta". A restrição aplica-se ao ETL: a importação inicial (*bootstrap*) escreve necessariamente em `visuelle_origem`, uma única vez |
| RO4 | Executar a análise depois da carga, à mesma data de referência, e recusar datas inconsistentes | Must | implementado | `main_analise.py`; testes de recusas (Fases 5 e 6) |
| RO5 | Disponibilizar os dashboards com os dados do DW à data de referência | Should | implementado | os 43 cartões executam no Metabase do grupo e devolvem dados. **Não houve avaliação formal de desempenho:** existe apenas um limite de 120 s por consulta, como salvaguarda, e uma otimização pontual (o cartão dos talões passou de cerca de 10 s para 0,4 s) |
| RO6 | Correr num único computador, com os serviços acessíveis só localmente | Must | implementado | Docker Compose; portas em `127.0.0.1` (I74) |
| RO7 | Agendar as cargas e as análises semanais e notificar falhas | Could | **não implementado** (proposta para produção) | — |
| RO8 | Dar a cada utilizador de negócio uma conta própria, com acesso só aos seus dashboards | Should | **parcial**: grupos não administradores configurados só para ver; não foram criadas contas de utilizadores | `provisionar.py` (`seguranca()`); `verificar_fase7` |

**Tabela 4.4 — Requisitos de controlo (RC)**

| ID | Requisito | Prioridade | Estado | Evidência |
|---|---|---|---|---|
| RC1 | Aplicar regras de qualidade às fontes e registar cada problema, sem apagar dados | Must | implementado | regras Q01–Q10; quarentena com identidade estável (Cap. 6) |
| RC2 | Não usar informação futura em indicadores, variáveis e modelos | Must | implementado | regra C1; testes de perturbação com dados reais (Cap. 7) |
| RC3 | Verificar a integridade das fontes | Must | implementado | manifesto SHA-256; cópia de aterragem do Google Trends |
| RC4 | Reconciliar o DW com a origem | Must | implementado | testes de reconciliação; auditoria da Fase 8 |
| RC5 | Registar execuções, erros e watermarks | Must | implementado | esquema `ctl` |
| RC6 | Dar ao Metabase só o acesso necessário | Must | implementado | papel `metabase_leitura` (14 objetos); 13 acessos recusados nos testes; partilha pública desligada |
| RC7 | Nunca somar talões e relatório; nunca misturar níveis produto e atributo | Must | implementado | medidas com nomes distintos; testes sobre vistas e consultas |
| RC8 | Proteger os dados dos clientes | Must | **parcial** | O dataset não tem identificadores diretos (nome, contacto, morada). Mas o identificador de cliente é persistente: liga todas as compras do mesmo cliente e pode continuar a constituir dado pessoal (Capítulo 5). **Implementado:** o identificador não é enriquecido com outros dados, e as linhas de talão não estão acessíveis no Metabase. **Não implementado** (proposta para produção): base legal e finalidade documentadas, política de retenção, tratamento de pedidos de acesso e eliminação. O sistema não é apresentado como conforme com o RGPD |
| RC9 | Mostrar a validade e as limitações junto dos resultados | Should | implementado | textos dos dashboards 2 a 6; teste dos avisos obrigatórios |

**Tabela 4.5 — Requisitos de manutenção (RM)**

| ID | Requisito | Prioridade | Estado | Evidência |
|---|---|---|---|---|
| RM1 | Recriar o sistema a partir dos scripts | Must | **parcial** | criação por scripts (`criar_dw`, `importar_origem`, `provisionar`); cadeia de dados e análise reproduzida de ponta a ponta a partir de bases vazias, igual ao DW principal nos dados de negócio (ambiente de desenvolvimento, 31/10/2026; Capítulo 8). Falta recriar o Metabase num ambiente isolado |
| RM2 | Evoluir o esquema do DW sem o recriar | Should | implementado | `criar_dw --atualizar`; registo em `ctl.script_sql`; teste de atualização |
| RM3 | Manter os dashboards como código | Should | implementado | `database/queries/`, `src/metabase/`; provisionamento idempotente |
| RM4 | Ter testes de aceitação automáticos para cada fase | Must | implementado | 201 testes aprovados no computador do grupo; `verificar_faseN` |
| RM5 | Documentar o sistema e as decisões | Must | implementado | `docs/faseN_*.md`; `decisoes.md` (D, C, I) |
| RM6 | Treinar os modelos de forma determinística e identificar a configuração usada em cada previsão | Should | implementado | `random_state = 0`; os modelos são retreinados em cada execução; catálogo `dim_modelo` (código, versão da configuração, variáveis, alvo); cada previsão liga ao modelo e à execução |
| RM7 | Monitorizar o desempenho dos modelos ao longo do tempo e decidir retreinos | Could | **não implementado** (proposta para produção) | — |
| RM8 | Ter cópias de segurança e separar os metadados do Metabase num servidor próprio | Could | **não implementado** (proposta para produção) | limitação registada na Fase 7 |
| RM9 | Guardar e versionar os modelos treinados (artefactos) | Could | **não implementado** (proposta para produção) | os modelos não são persistidos; a pasta `modelos/` está reservada (README) |

## 4.5 Requisitos por processo

O enunciado pede requisitos para cada processo de manipulação de dados. A Tabela 4.6 agrupa os requisitos pelos processos apresentados no Capítulo 3 (3.5).

**Tabela 4.6 — Requisitos por processo**

| Processo | Requisitos | Exemplo do que é exigido |
|---|---|---|
| Angariação | RC3, RM1 | fontes verificadas por SHA-256; importação reprodutível por script |
| Integração | RO1, RO2, RO3, RC4, RC5 | carga incremental, repetível e retomável; origem só lida pelo ETL; execuções registadas |
| Transformação | RC1, RC7, RM2 | regras de qualidade com quarentena; fontes e níveis nunca misturados |
| Análise | RSD2, RSD3, RSD4, RO4, RC2, RM6, RM7, RM9 | modelos sem informação futura, reprodutíveis e avaliados de forma comparável |
| Visualização | RSD1–RSD6, RO5, RO8, RC6, RC9, RM3 | um dashboard por requisito; acesso só de leitura; avisos de validade |

## 4.6 Matrizes de perfis

**Tabela 4.7 — Matriz perfil × processo**

Legenda: **R**, responsável (executa e mantém); **U**, utiliza os resultados; **C**, colabora (dá informação ou valida).

| Perfil | Angariação | Integração | Transformação | Análise | Visualização |
|---|---|---|---|---|---|
| Direção | | | | | U |
| Gestor de categoria | | | | C | U |
| Planeamento e reposição | | | | C | U |
| Marketing e CRM | | | | | U |
| Engenheiro de dados | R | R | R | C | C |
| Cientista de dados | | | C | R | C |
| Analista de BI | | | C | U | R |

Na análise, a colaboração dos perfis de negócio é **proposta**: num sistema real, a validação dos alertas e das previsões pelos gestores permitiria afinar os limiares. Neste projeto não houve essa validação.

**Tabela 4.8 — Matriz perfil × requisito de suporte à decisão**

Legenda: **●**, utilizador principal; **○**, utilizador secundário.

| Perfil | RSD1 | RSD2 | RSD3 | RSD4 | RSD5 | RSD6 |
|---|---|---|---|---|---|---|
| Direção | ● | | | ○ | | |
| Gestor de categoria | ● | ● | ○ | | ○ | |
| Planeamento e reposição | ○ | ● | ● | | | |
| Marketing e CRM | ○ | | | | ● | |
| Engenheiro de dados | | | | | | ● |
| Cientista de dados | | ○ | ● | ● | ○ | ○ |
| Analista de BI | ○ | ○ | ○ | ○ | ○ | ● |

## 4.7 Áreas operacionais

O enunciado pede que se avalie o que cada área operacional envolve em recursos, serviços e informação, e como se integra no sistema. As áreas foram **inferidas a partir dos dados disponíveis**:
- os talões de clientes com cartão indicam a existência de um programa de fidelização;
- as reposições semanais por loja indicam um processo de logística e reposição;
- os códigos de 129 lojas indicam uma rede de lojas físicas.

Os recursos indicados são **estimativas qualitativas de um cenário plausível**, não dados da empresa. A coluna "Integração" distingue o que o sistema já fornece do que seria necessário acrescentar.

**Tabela 4.9 — Áreas operacionais**

| Área | Recursos (físicos e humanos) | Serviços | Informação | Integração no sistema |
|---|---|---|---|---|
| Coleção e gestão de categoria | equipa de compras e de gestão de categoria; catálogo de produtos | definição do sortido por estação; decisão sobre reforço ou retirada de produtos | atributos dos produtos (categoria, cor, tecido, estação); procura por atributo; alertas de produto | **existe:** `dim_produto`, `dim_atributo`, dashboards 1 e 2. **Falta:** preços e margens |
| Logística e reposição | armazém, transporte, equipa de planeamento | reposição semanal das lojas | reposições por produto, loja e semana; previsões; alertas | **existe:** `fact_reposicao`, previsões (dashboards 2 e 3). **Falta:** stock em loja e em armazém, prazos de fornecedores |
| Rede de lojas | 129 lojas e as suas equipas | venda ao cliente; registo das compras com cartão | talões por loja; reposições por loja | **existe:** `dim_loja` (só o código), talões e reposições por loja. **Falta:** localização, tipo e dimensão das lojas; vendas sem cartão |
| Marketing e CRM | equipa de marketing; programa de fidelização | campanhas; gestão de clientes fidelizados | procura dos clientes fidelizados; interesse de pesquisa (Google Trends) | **existe:** dashboard 5 (descritivo). **Falta:** dados de campanhas e de comunicação; a utilidade preditiva do Google Trends não foi demonstrada |
| Direção | administração | definição da estratégia; aprovação de investimentos | indicadores agregados; qualidade dos modelos | **existe:** dashboards 1 e 4. **Falta:** indicadores financeiros |
| Sistemas de informação e dados | servidor ou computador com Docker; equipa de dados (engenharia, ciência de dados, BI) | operação das cargas, da análise e dos dashboards | fontes, controlo de execuções, quarentena | **existe:** todo o sistema descrito nos Capítulos 5 a 7 e o dashboard 6. **Proposto:** agendamento, monitorização dos modelos, cópias de segurança (RO7, RM7, RM8) |

Em todas as áreas, a informação de vendas vem dos talões de clientes fidelizados ou do relatório de vendas, que é um subconjunto selecionado. Nenhuma fonte representa o total de vendas da empresa (Capítulo 5).

## 4.8 Rastreabilidade

A Tabela 4.10 resume o estado dos 32 requisitos. O detalhe de cada um, com a evidência, está nas Tabelas 4.2 a 4.5.

**Tabela 4.10 — Estado dos requisitos**

| Tipo | Total | Implementados | Parciais | Não implementados (propostas para produção) |
|---|---|---|---|---|
| RSD | 6 | 6 | 0 | 0 |
| RO | 8 | 6 | 1 (RO8) | 1 (RO7) |
| RC | 9 | 8 | 1 (RC8) | 0 |
| RM | 9 | 5 | 1 (RM1) | 3 (RM7, RM8, RM9) |
| **Total** | **32** | **25** | **3** | **4** |

Todos os requisitos **Must** estão implementados, exceto dois, que estão parciais:
- **RC8:** a política de retenção e os pedidos de eliminação ficam como proposta para produção.
- **RM1:** a cadeia de dados e análise foi reproduzida de ponta a ponta a partir de bases vazias (Capítulo 8). Falta recriar o Metabase e os dashboards num ambiente isolado.

Os requisitos não implementados têm todos prioridade Could e fazem sentido apenas num sistema em produção.

**Tabela 4.11 — Ligação entre os RSD, a implementação e os testes**

O Metabase só lê objetos do esquema `dw` (papel `metabase_leitura`). A coluna "Origem dos cálculos" indica onde os resultados são produzidos, e a coluna "Publicação no Metabase" indica o que o dashboard lê.

| RSD | Dashboard | Origem dos cálculos | Publicação no Metabase | Testes |
|---|---|---|---|---|
| RSD1 | 1 (8 cartões) | `src/analise/indicadores.py` | `dw.fact_tendencia_atributo` | consistência com o DW (77 subidas, 115 quedas); recálculo independente dos indicadores |
| RSD2 | 2 (10 cartões) | `src/analise/deteccao_precoce.py` (tabelas de trabalho em `ml`) | `dw.fact_previsao` (nível produto), `dw.vw_avaliacao_modelo` | 1 887 produtos; métricas iguais a `ml.avaliacao_deteccao`; precisão dos alertas ≠ precisão de ordenação |
| RSD3 | 3 (6 cartões) | `src/analise/previsao.py` e `deteccao_precoce.py` | `dw.fact_previsao` (níveis atributo e produto, em consultas separadas) | valor observado = intensidade do DW; níveis nunca misturados |
| RSD4 | 4 (5 cartões) | `src/analise/avaliacao.py` → `ml.comparacao_atributo` (IC por *bootstrap*) | `dw.vw_comparacao_modelos` (vista sobre `ml.comparacao_atributo`, com rótulos de validade), `dw.vw_avaliacao_modelo` | tabela publicada igual à comparação da Fase 6; vista de avaliação igual ao Python |
| RSD5 | 5 (5 cartões) | ETL (Capítulo 6) e `indicadores.py` | `dw.fact_interesse_pesquisa`, `dw.fact_tendencia_atributo`, `dw.vw_taloes_semanais_atributo`, `dw.vw_relatorio_semanal_atributo` | talões e relatório iguais aos factos e em consultas separadas; aviso de utilidade não demonstrada |
| RSD6 | 6 (9 cartões) | controlo do ETL e da análise (`ctl`) | `dw.vw_qualidade_quarentena`, `dw.vw_qualidade_cargas`, `dw.vw_qualidade_watermark` (agregados sobre `ctl`) | quarentena, cargas e watermarks iguais ao controlo |

As vistas sobre `ml` e `ctl` leem estes esquemas com os privilégios do seu dono e devolvem só agregados. O papel `metabase_leitura` não tem acesso direto a `ml` nem a `ctl`.

---

### Fontes utilizadas neste capítulo

- Enunciado do trabalho prático 2026/27 (pontos 4 e áreas operacionais);
- `docs/proposta_tecnica.md` (perfis), `docs/fase7_metabase.md` §4–§9 (RSD, segurança, testes);
- `docs/decisoes.md` (D1–D10, C1–C3, I1–I75), `docs/plano_implementacao.md`;
- `docs/fase3_factos.md`, `fase4_google_trends.md`, `fase5_analise.md`, `fase6_previsao.md` (regras e testes);
- `docs/auditoria_fase8.md`;
- `src/metabase/provisionar.py`, `docker/docker-compose.yml`, `database/queries/`.
