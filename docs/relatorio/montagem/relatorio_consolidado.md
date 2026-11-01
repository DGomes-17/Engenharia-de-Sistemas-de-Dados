# Resumo {.unnumbered .sem-numero}

Este trabalho concebe, implementa e avalia um sistema de dados para a deteção precoce de tendências e a previsão da procura numa retalhista de moda rápida, a Nuna Lie. O caso é académico e assenta no conjunto de dados público Visuelle 2.0; a empresa não foi contactada.

**Sistema construído:**
- uma base de origem que simula o sistema operacional, a partir de quatro ficheiros internos;
- um *data warehouse* dimensional em camadas, alimentado por uma carga incremental simulada com regras de qualidade e quarentena;
- o Google Trends como fonte externa de natureza distinta;
- uma camada analítica com indicadores de tendência, deteção de anomalias, deteção precoce por produto e previsão por categoria, cor e tecido;
- seis dashboards no Metabase, com acesso só de leitura.

**Resultados:**
- As compras dos clientes fidelizados nos primeiros 14 dias melhoram a deteção dos produtos com procura forte (WAPE de 0,482 para 0,412).
- O momentum recente melhora a previsão a uma semana.
- O Google Trends e o ETS não acrescentaram valor.
- Estes ganhos foram medidos em origens de 2019 usadas na análise exploratória: **não são uma validação independente**. No único período posterior disponível, curto, o momentum foi desfavorável.

**Validação do sistema.** A cadeia de dados foi reconciliada e auditada internamente, e foi reproduzida de raiz a partir de bases vazias. O Metabase não foi recriado num ambiente isolado.

O desenvolvimento recorreu de forma substancial a IA generativa (Capítulo 3).

**Palavras-chave:** deteção precoce de tendências; previsão da procura; *data warehouse*; ETL; moda rápida; Visuelle 2.0; Google Trends.

# Abstract {.unnumbered .sem-numero}

This work designs, implements and evaluates a data system for early trend detection and demand forecasting at a fast-fashion retailer, Nuna Lie. It is an academic case based on the public Visuelle 2.0 dataset; the company was not contacted.

**The system:**
- a source database that simulates the operational system, built from four internal files;
- a layered dimensional data warehouse, fed by a simulated incremental load with quality rules and quarantine;
- Google Trends as an external source of a different nature;
- an analytical layer with trend indicators, anomaly detection, product-level early detection and forecasting by category, colour and fabric;
- six read-only Metabase dashboards.

**Results:**
- Loyalty-card purchases in a product's first 14 days consistently improve the detection of high-demand products (WAPE from 0.482 to 0.412).
- Recent momentum improves one-week-ahead forecasts.
- Google Trends and ETS added no value.
- These gains were measured on 2019 forecast origins also used in the exploratory analysis, so **they are not an independent validation**. In the only later period available, which is short, momentum performed worse than the seasonal naïve baseline.

**System validation.** The data pipeline was reconciled and internally audited, and it was rebuilt from empty databases. The Metabase instance was not recreated in an isolated environment.

Generative AI was used substantially during development (Chapter 3).

**Keywords:** early trend detection; demand forecasting; data warehouse; ETL; fast fashion; Visuelle 2.0; Google Trends.


# Índice {.unnumbered .sem-numero #indice}

ZZINDICEZZ

# Lista de figuras {.unnumbered .sem-numero}

ZZFIGURASZZ

# Lista de tabelas {.unnumbered .sem-numero}

ZZTABELASZZ


# Lista de siglas e códigos {.unnumbered .sem-numero}

| Sigla ou código | Significado |
|---|---|
| API | interface de programação de aplicações |
| B0 | sazonal ingénuo (referência de previsão) |
| BI | *business intelligence* |
| BPMN | *Business Process Model and Notation* |
| C1–C3 | cuidados metodológicos (Capítulo 3; C1 = regras anti-fuga) |
| CDC | captura de alterações de dados (*change data capture*) |
| CRM | gestão da relação com o cliente |
| CSV | ficheiro de valores separados por vírgulas |
| D1–D10 | decisões de arquitetura |
| DDL | linguagem de definição de dados (SQL) |
| DW | *data warehouse* |
| ETL | extração, transformação e carga |
| ETS | alisamento exponencial (Holt-Winters) |
| FK | chave estrangeira |
| GT | Google Trends (nos códigos dos modelos) |
| I1–I75 | decisões de implementação |
| IA | inteligência artificial |
| IC | intervalo de confiança |
| ISO | semana e ano segundo a norma ISO 8601 |
| M0–M3 | modelos de deteção precoce por produto |
| MAE | erro absoluto médio |
| MASE | erro absoluto médio escalado |
| OLS | mínimos quadrados ordinários |
| PK | chave primária |
| Q01–Q10 | regras de qualidade de dados |
| RC, RM, RO | requisitos de controlo, de manutenção e operacionais |
| RGPD | Regulamento Geral sobre a Proteção de Dados |
| RSD | requisito de suporte à decisão |
| SCD | dimensão de alteração lenta (*slowly changing dimension*) |
| SHA-256 | função de *hash* criptográfica usada para verificar a integridade dos ficheiros |
| SQL | linguagem de consulta estruturada |
| STM | mapeamento fonte-destino (*source-to-target mapping*) |
| UC | unidade curricular |
| UE | União Europeia |
| WAPE | erro percentual absoluto ponderado |


# 1. Introdução


## 1.1 Contexto

No retalho de moda de ciclo rápido (*fast fashion*), as coleções renovam-se várias vezes por estação. Grande parte dos produtos à venda é nova e não tem histórico de vendas próprio. As decisões sobre quanto repor, que produtos reforçar e que atributos (categorias, cores, tecidos) privilegiar têm de ser tomadas cedo, com pouca informação, e um erro traduz-se em ruturas ou em excesso de stock. Skenderi et al. (2022) descrevem este problema como a previsão da procura de produtos novos a partir de uma observação curta do início das vendas.

Neste contexto, dois tipos de informação podem ajudar:
- **Sinais precoces internos:** as primeiras semanas de vendas de um produto, ou a evolução recente da procura de um atributo.
- **Sinais externos:** por exemplo, o interesse de pesquisa na Internet, que poderia antecipar a procura.

Este trabalho constrói um sistema de dados que integra as duas fontes e avalia, com dados reais, se esses sinais ajudam de facto a detetar tendências e a prever a procura.

## 1.2 Caso de estudo: a Nuna Lie e o Visuelle 2.0

### A empresa

O caso de estudo é a **Nuna Lie**, que Skenderi et al. (2022) descrevem como uma retalhista italiana de *fast fashion*. A empresa não foi contactada: o trabalho é um **cenário académico** construído sobre um conjunto de dados público. As necessidades, os perfis e os requisitos descritos neste relatório foram inferidos a partir dos dados e do enunciado. Não foram confirmados pela empresa (Capítulo 4).

### O conjunto de dados

O **Visuelle 2.0** foi publicado por Skenderi et al. (2022) como referência (*benchmark*) para a previsão de vendas de produtos de moda. Contém dados reais da Nuna Lie das estações de 2017 a 2019:
- vendas semanais;
- reposições;
- preços e descontos normalizados;
- compras de clientes com cartão de fidelização;
- séries do Google Trends para os atributos dos produtos;
- imagens dos produtos;
- dados meteorológicos.

O artigo propõe, entre outras, uma tarefa de previsão das vendas de um produto novo a partir das suas primeiras semanas. A deteção precoce deste trabalho (Capítulo 7) segue a mesma ideia, mas com fontes e regras de disponibilidade próprias.

Este trabalho usa **cinco ficheiros** do conjunto (Tabela 5.1, Capítulo 5):
- quatro representam o sistema operacional da empresa: talões de clientes fidelizados, relatório de vendas, preços e descontos, reposições;
- o quinto, com as séries do Google Trends, faz o papel da fonte externa de natureza distinta. Este ficheiro faz parte do próprio Visuelle 2.0. As séries não foram obtidas pelo projeto através de uma API nem recolhidas em tempo real.

Ficaram fora do sistema:
- as imagens (D9);
- os ficheiros de treino e teste do *benchmark*;
- os dados meteorológicos. Foram testados na análise exploratória sem ganho e não foram integrados (D10).

**Ordem de grandeza dos dados.** O artigo descreve 5 355 produtos, 110 lojas e seis estações, de 2017 a 2019 (Skenderi et al., 2022). As contagens feitas pelo projeto nos ficheiros utilizados (Capítulo 5) são:
- 5 577 produtos e 129 lojas;
- cerca de 3,2 milhões de linhas de talão, de dezembro de 2016 a junho de 2021;
- cerca de 950 mil reposições semanais;
- 106 850 pares produto × loja no relatório de vendas;
- 96 séries semanais do Google Trends, de outubro de 2015 a dezembro de 2019.

Nos ficheiros, os números do artigo coincidem com os do relatório de vendas: 110 lojas e 5 355 produtos com atributos. As 129 lojas e os 5 577 produtos resultam da união com os talões, que incluem mais 19 lojas e 222 produtos sem atributos.

Há duas características dos dados que condicionam todo o trabalho:
1. **Nenhuma fonte representa o total de vendas.** Os talões cobrem só os clientes com cartão. O relatório de vendas é um subconjunto selecionado de pares produto × loja.
2. **Não há valores monetários absolutos.** Os preços estão normalizados, por isso os dados não permitem calcular com rigor receitas, margens ou benefícios financeiros.

## 1.3 Motivação e problema

O problema proposto tem duas partes:
1. **Deteção precoce de tendências.** Identificar cedo que produtos e que atributos estão a ganhar ou a perder procura, incluindo situações fora do normal.
2. **Previsão da procura.** Prever a procura de curto prazo por atributo (a 1, 4 e 8 semanas) e o resto do ciclo de vida de cada produto a partir das suas primeiras semanas.

Para isso, é preciso integrar fontes heterogéneas:
- **na origem:** sistema interno e fornecedor externo;
- **no canal:** base de dados e ficheiro;
- **no grão:** linha de talão, semana do ciclo de vida, semana ISO, termo × semana;
- **na semântica:** unidades vendidas, unidades repostas, índice relativo de pesquisa.

Também é preciso garantir que nenhum modelo usa informação que ainda não existia no momento da previsão.

**A análise exploratória deu motivação concreta ao desenho.** Feita antes da implementação (`notebooks/analise_exploratoria/`), mostrou que:
- os talões dos primeiros 14 dias melhoram a previsão do resto do ciclo de vida de um produto;
- o momentum recente dos talões melhora uma previsão sazonal ingénua a curto prazo;
- o Google Trends não mostrou efeito, nem nos testes placebo nem como variável de previsão.

Estes resultados exploratórios, obtidos sobretudo com dados de 2019, orientaram escolhas do desenho. Por isso, a avaliação dos modelos nesse mesmo período não é uma validação independente (Capítulo 7). O sistema foi desenhado para verificar estes resultados de forma reprodutível, sem informação futura. O Google Trends foi mantido como hipótese a testar, não como sinal assumido.

## 1.4 Objetivos

**Objetivo geral.** Conceber, implementar e avaliar um sistema de dados que integre fontes heterogéneas da Nuna Lie e uma fonte externa, e que apoie a deteção precoce de tendências e a previsão da procura, com resultados verificáveis e limitações declaradas.

**Objetivos específicos:**

**Tabela 1.1 — Objetivos específicos**

| ID | Objetivo | Capítulo |
|---|---|---|
| O1 | Modelar um sistema operacional simulado a partir dos ficheiros internos, sem os alterar | 5 |
| O2 | Construir um *data warehouse* dimensional em camadas, que separe sem ambiguidade fontes e níveis de análise | 5 |
| O3 | Implementar um processo de integração com carga incremental simulada, regras de qualidade e controlo de execuções | 6 |
| O4 | Integrar o Google Trends como fonte de natureza distinta, preservando a diferença entre ausência de dado e valor zero (o −1 do ficheiro passa a `NULL`; o 0 continua a ser um valor válido) | 6 |
| O5 | Calcular indicadores de tendência (intensidade, crescimento, momentum, aceleração) e detetar situações extraordinárias | 7 |
| O6 | Desenvolver e avaliar modelos de deteção precoce por produto e de previsão por atributo, com regras explícitas contra a fuga de informação | 7 |
| O7 | Disponibilizar a informação em dashboards ligados a requisitos de suporte à decisão, com acesso só de leitura | 7 |
| O8 | Validar o sistema com testes de aceitação por fase e documentar as decisões e as limitações | 3, 8, 9 |

Os critérios mensuráveis destes objetivos e o seu estado estão no Capítulo 3 (3.6).

## 1.5 Âmbito

**Incluído:**
- os cinco ficheiros referidos em 1.2;
- o período até à data de referência **24 de fevereiro de 2020**, antes do efeito da pandemia de COVID-19. Os dados de março de 2020 foram usados só num teste separado do indicador de anomalias (Capítulo 7);
- dados estruturados: o Google Trends cumpre o requisito de fonte de natureza distinta pela origem, pelo canal, pelo grão e pela semântica, não pelo formato.

**Excluído:**
- **valores em euros, margens e custos:** os preços estão normalizados e não há custos;
- **análises por loja ou região:** as lojas não têm atributos;
- **imagens, meteorologia e dados não estruturados;**
- **carga em tempo real e captura de alterações (CDC):** a carga incremental é simulada sobre dados históricos (Capítulo 6);
- **funcionamento em produção:** o agendamento, a monitorização dos modelos e as cópias de segurança ficam como propostas (Capítulo 4).

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa. Essa utilização e o papel do grupo estão descritos no Capítulo 3 (3.2).

## 1.6 Estrutura do relatório

O relatório segue os pontos do enunciado (Universidade do Minho, 2026a):
- **Capítulo 2:** viabilidade técnica, económica, organizacional e legal, e ganhos esperados.
- **Capítulo 3:** planeamento, metodologia, cronograma, arquitetura global e processos.
- **Capítulo 4:** levantamento de requisitos, perfis de utilização e áreas operacionais.
- **Capítulo 5:** sistemas de dados: fontes, base de origem e *data warehouse*.
- **Capítulo 6:** sistema de integração de dados.
- **Capítulo 7:** sistema de visualização e análise, com os modelos e a sua avaliação.
- **Capítulo 8:** construção, validação e justificação das ferramentas.
- **Capítulo 9:** análise crítica e propostas de melhoria.
- **Capítulo 10:** conclusão.

Seguem-se as referências e nove anexos:
- A: dicionário de dados;
- B: mapeamentos fonte-destino;
- C: regras de qualidade;
- D: diagramas BPMN;
- E: testes de aceitação;
- F: auditoria e validação de ponta a ponta;
- G: resultados completos;
- H: guia de instalação;
- I: inventário de scripts e consultas.



# 2. Análise de Viabilidade


Este capítulo avalia se o sistema proposto é viável nas dimensões técnica, económica, organizacional e legal, e distingue os ganhos esperados dos ganhos demonstrados.

A avaliação distingue sempre duas situações:
- **Protótipo académico:** o sistema implementado neste trabalho, que corre num único computador, sobre dados históricos públicos, sem utilizadores reais.
- **Implementação em produção:** a hipotética adoção pela Nuna Lie. Não foi estudada com a empresa. As condições indicadas para esse cenário são propostas do grupo.

A empresa não foi contactada (Capítulo 1). Nenhuma conclusão deste capítulo foi validada pela Nuna Lie.

## 2.1 Viabilidade técnica

### Tecnologias

O protótipo usa apenas software de código aberto ou de utilização gratuita no contexto do trabalho. A justificação técnica de cada escolha está no Capítulo 8.

**Tabela 2.1 — Tecnologias utilizadas e respetivas licenças**

| Componente | Versão | Papel | Licença |
|---|---|---|---|
| PostgreSQL | 16 | base de origem e *data warehouse* | PostgreSQL License (permissiva) |
| Metabase (edição *open source*) | v0.58.38 | dashboards | AGPL |
| Docker / Docker Compose | — | contentores das bases e do Metabase | Docker Desktop: gratuito para uso pessoal, educação e pequenas empresas |
| Python | 3 (desenvolvimento em 3.14) | ETL, indicadores e modelos | PSF License |
| pandas, NumPy, SciPy, scikit-learn, statsmodels, python-dotenv | ver `requirements.txt` | tratamento de dados e modelos | BSD-3-Clause |
| SQLAlchemy, pytest | idem | acesso às bases; testes | MIT |
| psycopg2 | idem | ligação ao PostgreSQL | LGPL (com exceções) |

As licenças das bibliotecas Python foram lidas dos metadados dos pacotes instalados no ambiente de desenvolvimento. As do PostgreSQL, do Metabase e do Docker Desktop vêm das páginas oficiais (PostgreSQL Global Development Group, s.d.-a; Metabase, s.d.-b; Docker Inc., s.d.-b).

### Infraestrutura e volume

O sistema completo corre num **único computador** com Docker: duas instâncias de PostgreSQL e o Metabase. As portas estão ligadas só ao próprio computador (`127.0.0.1`).

O volume de dados é compatível com esta infraestrutura:
- `visuelle_origem`: 9 tabelas, cerca de 863 MB;
- `visuelle_dw`: 39 tabelas e 7 vistas, cerca de 1,8 GB; o maior facto tem cerca de 3,15 milhões de linhas.

Tempos medidos no projeto:
- carga inicial dos factos internos: cerca de 1 min 40 s;
- bateria rápida de testes no computador do grupo: 201 testes aprovados em 20 min 38 s;
- testes com todo o histórico: entre 6 e 10 minutos, consoante a execução.

Estes números indicam que o volume do Visuelle 2.0 não exige infraestrutura distribuída. Não permitem extrapolar o desempenho para o volume total de vendas de uma retalhista, porque os talões cobrem só os clientes fidelizados.

### Disponibilidade dos dados

**Tabela 2.2 — Necessidades de informação e disponibilidade nos dados**

| Necessidade | Disponível? | Consequência para o sistema |
|---|---|---|
| Vendas totais da empresa | **não**: os talões cobrem só clientes com cartão; o relatório de vendas é um subconjunto de pares produto × loja | as duas fontes são tratadas como medidas distintas e nunca somadas (RC7) |
| Preços e custos absolutos | **não**: preços normalizados; não há custos | sem análise financeira rigorosa (2.2) |
| Atributos das lojas (região, tipo) | **não** | sem análise por loja ou região |
| Atributos dos produtos | parcial: os ficheiros utilizados têm 5 577 produtos, dos quais 222 (que só aparecem nos talões) não têm atributos; restam 5 355 com atributos. Esta contagem vem dos ficheiros e não se confunde com os 5 355 produtos referidos no artigo (Capítulo 1) | produtos sem atributos ficam fora das análises por atributo |
| Sinal externo | sim, mas só 96 séries do Google Trends, até 16/12/2019, relativas e entregues como ficheiro | integrado como fonte distinta; sem valor preditivo demonstrado (Capítulo 7) |
| Dados recentes | não: o histórico útil termina em fevereiro de 2020 | a carga incremental é simulada sobre datas de referência |

### O que falta para produção

O protótipo demonstra a viabilidade técnica da cadeia completa: fontes, integração, *data warehouse*, modelos e dashboards. Não demonstra a operação contínua. Para produção faltariam, pelo menos (Capítulo 4):
- **ligação a sistemas reais:** a carga incremental é simulada sobre ficheiros históricos e não usa captura de alterações (CDC);
- **agendamento e notificação de falhas** (RO7);
- **monitorização do desempenho dos modelos e decisão de retreinos** (RM7);
- **cópias de segurança e servidor próprio para os metadados do Metabase** (RM8);
- **versionamento dos modelos treinados** (RM9);
- **recriação do sistema completo num ambiente isolado, incluindo o Metabase** (RM1, parcial). A cadeia de dados e análise já foi reproduzida de ponta a ponta a partir de bases vazias, no ambiente de desenvolvimento (Capítulo 8).

**Conclusão:** tecnicamente viável como protótipo. Em produção, é plausível com a mesma pilha tecnológica, mas depende dos pontos acima e de fontes reais da empresa.

## 2.2 Viabilidade económica

### Limites desta análise

Não é possível fazer uma análise custo-benefício quantitativa com os dados disponíveis:
- os preços estão normalizados e não há custos de produtos, de ruturas ou de excesso de stock (Capítulo 1);
- a empresa não foi contactada, por isso não se conhecem os seus custos de infraestrutura, de pessoal ou de processo.

Por isso, esta secção identifica as **categorias** de custo e de benefício, sem atribuir valores monetários.

### Custos

**Tabela 2.3 — Categorias de custo**

| Categoria | Protótipo | Produção (hipotética) |
|---|---|---|
| Licenças de software | sem custo de licença (Tabela 2.1) | a confirmar: as condições gratuitas do Docker Desktop dependem da dimensão da empresa; a edição comercial do Metabase é paga, se as funcionalidades da edição livre não chegarem |
| Infraestrutura | um computador do grupo | servidor ou serviço na nuvem, cópias de segurança e um ambiente de testes separado |
| Integração com sistemas reais | não aplicável | extração das bases da empresa e de uma fonte externa atualizada |
| Pessoas | esforço do grupo, com apoio de IA (Capítulo 3) | engenharia de dados, ciência de dados e BI (2.3) |
| Manutenção | não aplicável | operação semanal das cargas, monitorização e retreino dos modelos, evolução dos dashboards |
| Conformidade legal | não aplicável | trabalho jurídico e de proteção de dados (2.4) |

É plausível que, em produção, a parte mais importante do custo não venha das licenças de software, mas do trabalho de integração com os sistemas reais e de manutenção. Trata-se de uma apreciação qualitativa do grupo: nenhum destes custos foi estimado nem medido.

### Benefícios

Os benefícios esperados (2.5) são operacionais: reposições mais bem dirigidas, deteção mais cedo de produtos e atributos com procura forte ou fraca. O seu valor económico depende de grandezas que os dados não contêm, como margens e custos de rutura e de excesso de stock. Para os quantificar, a empresa teria de fornecer esses dados e de comparar decisões tomadas com e sem o sistema durante um período de teste.

**Conclusão:** o custo de software do protótipo é nulo e a pilha escolhida não obriga a licenças pagas. A viabilidade económica em produção não pode ser demonstrada com os dados disponíveis.

## 2.3 Viabilidade organizacional

### Perfis

Os sete perfis de utilização propostos estão descritos no Capítulo 4 (Tabela 4.1). Do ponto de vista da viabilidade, dividem-se em dois grupos:
- **Perfis técnicos** (engenheiro de dados, cientista de dados, analista de BI): necessários para operar e manter o sistema. No projeto foram desempenhados pelo grupo.
- **Perfis de negócio** (direção, gestor de categoria, planeamento e reposição, marketing e CRM): usam os dashboards só em leitura. No projeto não há utilizadores reais.

### Mudanças de processo propostas

A adoção do sistema implicaria um ciclo semanal:
1. carga das vendas da semana terminada;
2. atualização dos indicadores, alertas e previsões;
3. revisão dos alertas pelo gestor de categoria e pelo planeamento;
4. decisão humana sobre reposições e destaques.

O passo 3 é essencial. A precisão dos alertas de aceleração foi de 37,5% (Capítulo 7): a maior parte dos produtos sinalizados não acabou no top-10% real. Os alertas servem para priorizar a atenção, não para decidir automaticamente.

### Riscos organizacionais

- **Confiança nos resultados:** os ganhos foram medidos em origens de 2019, que não são uma validação independente (Capítulo 7). Uma adoção prudente começaria por um período em paralelo com o processo atual.
- **Interpretação das medidas:** talões, relatório de vendas e Google Trends medem coisas diferentes. Os dashboards mostram textos de validade (RC9), mas os utilizadores precisariam de formação.
- **Dependência de competências técnicas:** a operação exige conhecimentos de SQL, Python e modelação, que a empresa teria de ter ou contratar.

**Conclusão:** os perfis e o processo propostos são coerentes com o sistema construído. A viabilidade organizacional real não foi avaliada: as necessidades, os perfis e os processos foram inferidos dos dados e do enunciado, sem validação com a Nuna Lie.

## 2.4 Viabilidade legal e ética

Esta secção identifica as questões legais relevantes e o que o protótipo faz em relação a cada uma. **Não é um parecer jurídico.** O sistema **não é apresentado como conforme com o RGPD**.

### Natureza dos dados de clientes

Os talões contêm, por linha, um identificador de cliente, a loja, o produto e a data e hora da compra. Não contêm nome, contacto ou morada.

Skenderi et al. (2022) descrevem a identidade dos clientes como anonimizada. O projeto adota uma posição mais prudente e trata o identificador como **pseudonimizado**, não como anónimo:
- O RGPD (Regulamento (UE) 2016/679) define **pseudonimização** como o tratamento de dados pessoais de forma que deixem de poder ser atribuídos a um titular específico sem recorrer a informações suplementares, mantidas separadamente (artigo 4.º, n.º 5).
- O considerando 26 indica que os dados pseudonimizados que possam ser atribuídos a uma pessoa com recurso a informações suplementares devem ser considerados informação sobre uma pessoa singular identificável. Só os dados verdadeiramente anónimos ficam fora do regulamento.
- O identificador é **persistente**: liga todas as compras do mesmo cliente, com loja, data e hora. Não é possível verificar, a partir dos materiais disponíveis, se a empresa ou os autores conservam a correspondência com o cartão de fidelização.

Por isso, o tratamento dos talões deve ser considerado, por prudência, um tratamento de dados pessoais (artigo 4.º, n.º 1).

### Controlos implementados e propostos

**Tabela 2.4 — Questões de proteção de dados e estado no protótipo**

| Questão (RGPD) | Implementado no protótipo | Proposto para produção |
|---|---|---|
| Minimização dos dados (art. 5.º, n.º 1, al. c)) | o identificador não é enriquecido com outros dados; o cliente não tem dimensão própria (Capítulo 5) | rever se o identificador é necessário depois da agregação |
| Proteção de dados desde a conceção e por defeito (art. 25.º) | o papel `metabase_leitura` só tem `SELECT` em 14 objetos autorizados de `dw` (dimensões de data, atributo, produto e modelo; factos analíticos de tendência, previsão e interesse de pesquisa; vistas de avaliação e de BI); não acede às linhas individuais de talão (`fact_compra`) nem aos identificadores de cliente; os dashboards mostram só agregados | — |
| Segurança do tratamento (art. 32.º) | portas ligadas só ao próprio computador; papel de leitura no Metabase; partilha pública desligada | gestão de credenciais, cifra, controlo de acessos por perfil, registo de acessos |
| Licitude e limitação das finalidades (art. 5.º e 6.º) | **não determinado:** a base jurídica do tratamento não foi determinada nem documentada no projeto. A disponibilização pública dos dados e a finalidade académica não dispensam, por si, uma base jurídica para o tratamento de dados eventualmente pessoais | determinar e documentar a base jurídica e a finalidade |
| Limitação da conservação (art. 5.º, n.º 1, al. e)) | **não implementado** | política de retenção |
| Direitos dos titulares (art. 15.º a 17.º) | **não implementado** | procedimento para pedidos de acesso e de apagamento |

Isto corresponde ao estado **parcial** do requisito RC8 (Capítulo 4).

O sistema não toma decisões sobre pessoas. Os alertas e as previsões incidem sobre produtos e atributos, não sobre clientes, e não há perfis de clientes individuais.

### Licença e condições de acesso aos dados

- **Visuelle 2.0:** o artigo de Skenderi et al. (2022) indica a página de distribuição do conjunto de dados, mas não indica uma licença nem termos de utilização. A página oficial do conjunto de dados (Humatics Lab, s.d.) disponibiliza os dados mediante um formulário e pede a citação do artigo, mas não apresenta uma licença explícita. O grupo não conseguiu verificar eventuais condições indicadas no próprio formulário. Por isso, não se afirma que os dados tenham uma licença aberta. O projeto usa os dados apenas para fins académicos, cita o artigo e não altera os ficheiros originais. Uma reutilização fora deste contexto, ou uma redistribuição, exigiria confirmar os termos com os autores.
- **Google Trends:** as séries vêm do próprio Visuelle 2.0. Não foram obtidas através de uma API nem recolhidas pelo projeto. Segundo a documentação do Google (Google, s.d.), os valores são calculados sobre uma amostra das pesquisas e normalizados numa escala de 0 a 100, relativa ao período e à região. São, por isso, índices relativos, não volumes de pesquisa. Em produção, a recolha regular destes dados teria de respeitar os termos de utilização do Google, que não foram analisados neste trabalho.

### Questões éticas

- **Transparência dos resultados:** os dashboards mostram a validade e as limitações ao lado dos resultados (RC9). O relatório distingue resultados demonstrados, exploratórios e hipotéticos.
- **Risco de confiança excessiva:** a precisão dos alertas e a falta de validação independente são mostradas, para evitar que os modelos sejam usados como se fossem certos.
- **Utilização de IA generativa:** declarada no Capítulo 3 (3.2).

**Conclusão:** o protótipo tem medidas técnicas que limitam o acesso e a exposição dos dados individuais: não há identificadores diretos, as linhas de talão e os identificadores de cliente não estão acessíveis ao Metabase e os dashboards mostram só agregados. A avaliação de conformidade jurídica ficou, no entanto, incompleta: a base jurídica não foi determinada, e a retenção, os direitos dos titulares e os termos de utilização dos dados não foram tratados. Estas questões teriam de ser resolvidas antes de qualquer utilização em produção.

## 2.5 Ganhos esperados e ganhos demonstrados

Os ganhos operacionais esperados resultam dos requisitos de suporte à decisão (Capítulo 4). Só alguns foram medidos, e apenas sobre dados históricos.

**Tabela 2.5 — Ganhos esperados e evidência disponível**

| Ganho esperado (RSD) | Evidência no protótipo | Estado |
|---|---|---|
| Identificar cedo os produtos com procura forte (RSD2) | M2 com talões dos primeiros 14 dias: WAPE 0,482 → 0,412 face ao M0; precisão no top-10% 0,39 → 0,53; alertas com precisão de 37,5% e cobertura de 65,8% | **medido**, em origens de 2019, que não são validação independente |
| Prever a procura de curto prazo por atributo (RSD3) | momentum dos talões melhora o sazonal ingénuo a 1 semana (categoria +12%, cor +6%, tecido +5%; no tecido o intervalo toca o 0) | **medido**, só nas origens de 2019; a 4 e 8 semanas só se mantém na categoria |
| Detetar subidas e quedas anómalas por atributo (RSD1) | 192 alertas em 3 775 semanas (5,1%); março de 2020 sinalizado como queda anómala | **descrito**: a utilidade dos alertas para decisões não foi avaliada |
| Usar o interesse de pesquisa para antecipar a procura (RSD5) | sem ganho consistente na deteção nem na previsão | **não demonstrado**: o Google Trends fica só descritivo |
| Escolher modelos com base em evidência (RSD4) e confiar nos dados (RSD6) | avaliação emparelhada com intervalos de confiança; regras de qualidade, reconciliação e controlo de execuções | **implementado** como funcionalidade; o efeito nas decisões não foi medido |
| Reduzir ruturas e excesso de stock; melhorar margens | nenhuma: não há custos nem preços absolutos, nem decisões reais | **hipotético** |

Os ganhos medidos são ganhos de **exatidão estatística** sobre dados históricos. Não são ganhos operacionais nem financeiros demonstrados. Passar de uns aos outros exigiria um teste com decisões reais da empresa.

## 2.6 Síntese

**Tabela 2.6 — Síntese da viabilidade**

| Dimensão | Protótipo académico | Condição para produção |
|---|---|---|
| Técnica | viável e demonstrada: cadeia completa a funcionar, 201 testes aprovados | ligação a fontes reais; agendamento, monitorização, cópias de segurança (RO7, RM7, RM8, RM9) |
| Económica | custo de licenças nulo | dados de custos e margens; teste com decisões reais |
| Organizacional | perfis e processos propostos, coerentes com o sistema | validação com a empresa; formação; período em paralelo |
| Legal e ética | medidas técnicas de limitação de acesso implementadas; avaliação jurídica incompleta; RC8 parcial | base jurídica, retenção, direitos dos titulares; termos de utilização dos dados |
| Ganhos | ganhos de exatidão medidos em 2019, não independentes | validação em dados novos e medição do efeito nas decisões |

O protótipo é viável como demonstração académica. A adoção em produção pela Nuna Lie é plausível, mas não está demonstrada: depende de condições que este trabalho identifica e não pode verificar.



# 3. Planeamento e Caracterização Global do Sistema


Este capítulo apresenta:
- o cenário do projeto e os intervenientes considerados (3.1);
- a metodologia de desenvolvimento por fases (3.2);
- o cronograma previsto e o real (3.3);
- a arquitetura global e as tecnologias (3.4);
- os processos principais do sistema (3.5);
- os objetivos mensuráveis e o seu estado (3.6).

O pormenor técnico de cada componente está nos Capítulos 5 a 7. A justificação das ferramentas fica para o Capítulo 8.

## 3.1 Cenário e intervenientes

### Cenário

O trabalho é um **projeto académico** que usa como caso de estudo a Nuna Lie, retalhista italiana de moda *fast fashion*. Os dados vêm do Visuelle 2.0, um conjunto de dados público publicado com dados reais da empresa. **Não houve contacto com a Nuna Lie.** Os intervenientes, os perfis de utilização e os requisitos foram inferidos a partir dos dados, do enunciado e da análise exploratória. Descrevem um cenário plausível, não a organização real da empresa.

O problema proposto tem duas partes:
1. **Detetar cedo** os produtos e os atributos (categoria, cor, tecido) cuja procura está a acelerar.
2. **Prever a procura** a curto prazo, para apoiar decisões de reposição e de sortido.

### Intervenientes

**Tabela 3.1 — Intervenientes considerados no cenário**

| Interveniente | Papel no cenário | Natureza |
|---|---|---|
| Direção da empresa | patrocinador; decide a adoção do sistema e acompanha a procura agregada | papel proposto |
| Gestão de categoria | acompanha tendências por atributo; avalia produtos recém-lançados | papel proposto |
| Planeamento e reposição | usa as previsões e os alertas para decidir reposições | papel proposto |
| Marketing e CRM | consulta o interesse de pesquisa e a procura dos clientes fidelizados | papel proposto |
| Equipa de dados (engenharia de dados, ciência de dados, análise BI) | constrói, opera e mantém o sistema | papel proposto; no projeto, desempenhado pelo grupo |
| Equipa do projeto | grupo de estudantes do MIA: [nomes dos membros a inserir] | real |
| Docente da unidade curricular | define o enunciado, o modelo do relatório e avalia | real |
| Fornecedores de dados | autores do Visuelle 2.0 (dados da empresa e séries do Google Trends) | real; acesso só ao conjunto público |

Os perfis de utilização, com as necessidades de informação de cada um, são caracterizados no Capítulo 4.

## 3.2 Metodologia de desenvolvimento

O desenvolvimento seguiu uma abordagem **incremental por fases**. O plano foi aprovado a 30/10/2026 (`docs/plano_implementacao.md`), depois de quatro atividades de preparação:
- análise do enunciado (Universidade do Minho, 2026a), dos materiais das aulas práticas (Universidade do Minho, 2026b; Universidade do Minho, s.d.) e do projeto de referência NextByte (Grupo de trabalho NextByte, s.d.);
- escolha do conjunto de dados, entre várias alternativas;
- análise exploratória (`notebooks/analise_exploratoria/`);
- proposta técnica inicial (`docs/proposta_tecnica.md`).

A proposta técnica foi depois simplificada no plano: 6 factos em vez de 10. O documento mantém um aviso de que foi substituído.

### Ciclo de cada fase

Cada fase seguiu o mesmo ciclo:
1. **Âmbito e critérios definidos no plano:** objetivo, ficheiros e testes de aceitação.
2. **Implementação** e testes no ambiente de desenvolvimento (Linux).
3. **Validação no computador do grupo** (Windows, Docker Desktop), com os mesmos testes e um script de verificação só de leitura (`verificar_faseN`).
4. **Aprovação pelo grupo** antes de avançar para a fase seguinte.
5. **Registo:** decisões em `docs/decisoes.md`, documentação da fase (`docs/faseN_*.md`), registo de progresso e folha de acompanhamento (`acompanhamento_projeto.xlsx`).

As decisões ficaram numeradas: D1–D10 (iniciais), C1–C3 (critérios transversais, como a regra anti-fuga) e I1–I75 (implementação). Isto permite rastrear cada escolha até à sua justificação. A Fase 8 começou por uma **auditoria técnica interna** do sistema completo (`docs/auditoria_fase8.md`). Os dados, os indicadores e as métricas foram recalculados e reconciliados com scripts próprios (`docs/auditoria/a1` a `a6`), que só usam a configuração e a ligação às bases e não reutilizam o código do ETL nem dos modelos. O script `a7`, acrescentado na revisão do Capítulo 7, é diferente: testa por perturbação o próprio código das variáveis D+14. A auditoria não foi feita por uma entidade externa ao projeto. As correções aprovadas foram aplicadas antes de escrever o relatório.

### Utilização de inteligência artificial

O projeto recorreu de forma **substancial** a ferramentas de inteligência artificial generativa:
- **Claude (Anthropic):** proposta de arquitetura e de plano, escrita do código do ETL, dos modelos e dos dashboards, escrita dos testes, execução das análises e da auditoria, e redação da documentação e do relatório. O "ambiente de desenvolvimento" referido neste relatório é o ambiente de execução usado pelo Claude.
- **ChatGPT (OpenAI):** revisão crítica de propostas e resultados e apoio à tomada de decisões.

O papel do grupo foi definir e acompanhar o âmbito, analisar as propostas, decidir (cada fase só avançou com aprovação explícita) e validar o sistema no seu próprio computador, onde correu as cargas, os testes e as verificações. A implementação não foi, portanto, inteiramente manual. A responsabilidade pelas decisões e pelo conteúdo entregue é do grupo. A forma final desta declaração seguirá as regras da unidade curricular e as orientações do docente.

**Tabela 3.2 — Fases do projeto**

| Fase | Objetivo | Principal critério de aceitação (definido no plano) |
|---|---|---|
| 0 | Repositório, Docker Compose com 2 PostgreSQL, configuração | serviços saudáveis; configuração inválida recusada; CSV intactos |
| 1 | Base de origem `visuelle_origem` a partir dos 4 CSV internos | contagens e somas iguais aos CSV; problemas de qualidade preservados; SHA-256 inalterado |
| 2 | DW: esquemas, controlo e dimensões | 96 atributos com correspondência no Google Trends; chaves únicas; membros especiais |
| 3 | ETL dos factos internos com carga incremental simulada | incremental = carga única; idempotência; nada posterior à referência; reconciliação |
| 4 | Integração do Google Trends | 220 × 96 valores; 660 nulos distintos dos zeros; nenhuma semana por terminar |
| 5 | Indicadores de tendência e deteção precoce | anti-fuga com dados reais; revalidação dos resultados exploratórios; anomalia em março de 2020 |
| 6 | Previsão por atributo e avaliação | sazonal ingénuo reproduz o MAE exploratório; anti-fuga; métricas por nível |
| 7 | Metabase e dashboards | todas as consultas devolvem dados; um dashboard por requisito |
| 8 | Auditoria, documentação e relatório | auditoria aprovada; relatório completo; validação de ponta a ponta a partir de bases vazias |

## 3.3 Cronograma

### Planeamento

O plano de 30/10/2026 fixou um prazo para cada fase até à entrega, a 20/12/2026, cerca de 7 semanas (folha "Plano de fases" de `acompanhamento_projeto.xlsx`). Os prazos foram propostos com assistência de IA e aprovados pelo grupo. As atividades de preparação (3.2) aconteceram antes dessa data, mas as datas exatas não ficaram registadas nos documentos do projeto. Por isso não aparecem no cronograma com datas.

### Execução

A execução foi muito mais rápida do que o previsto. As Fases 0 a 7 ficaram concluídas e validadas no computador do grupo entre 30 e 31/10/2026, bastante antes dos prazos previstos (Figura 3.1, Tabela 3.3). Contribuíram para isso quatro fatores:
- a utilização intensiva de IA generativa na escrita do código, dos testes e da documentação (3.2);
- a análise exploratória e o desenho do modelo já estavam feitos antes do plano;
- o conjunto de dados é estático e de dimensão moderada;
- o âmbito foi simplificado no plano (por exemplo, menos factos, sem imagens e sem tecnologias desnecessárias).


::: {.figura}
![](../figuras/fig3_1_cronograma.png)

**Figura 3.1 — Cronograma: prazos previstos e conclusão real das fases**
:::


**Tabela 3.3 — Prazos previstos e datas reais de conclusão**

| Fase | Prazo previsto | Conclusão real | Validação no computador do grupo |
|---|---|---|---|
| 0 | 30/10/2026 | 30/10/2026 | 24/24 testes |
| 1 | 05/11/2026 | 30/10/2026 | 63 passed |
| 2 | 10/11/2026 | 30/10/2026 | 97 passed |
| 3 | 19/11/2026 | 31/10/2026 | 114 passed |
| 4 | 22/11/2026 | 31/10/2026 | 137 passed; `verificar_fase4` 30/30 |
| 5 | 02/12/2026 | 31/10/2026 | 154 passed; `verificar_fase5` 18/18 |
| 6 | 09/12/2026 | 31/10/2026 | 166 passed; `verificar_fase6` 13/13 |
| 7 | 14/12/2026 | 31/10/2026 | 32 testes da Fase 7; `verificar_fase7` 12/12 |
| 8 | 20/12/2026 | em curso | bateria rápida completa: 201 passed (31/10/2026) |

Os números de testes são cumulativos: cada fase acrescentou os seus testes aos das anteriores.

### Trabalho por concluir (Fase 8)

Para a entrega de 20/12/2026 falta:
- preparar a bibliografia consolidada, os anexos e a montagem do relatório. Os Capítulos 1 a 10 estão escritos e aprovados pelo grupo (31/10/2026);
- formatar o relatório segundo o modelo do docente, quando estiver disponível.

A recriação do Metabase num ambiente isolado não foi feita. Fica como limitação conhecida da validação de ponta a ponta (Capítulos 8 e 9), não como tarefa obrigatória antes da entrega. A cadeia de dados e análise já foi reproduzida a partir de bases vazias a 31/10/2026.

As datas destas tarefas serão definidas pelo grupo.

## 3.4 Arquitetura global e tecnologias

A Figura 3.2 mostra os componentes do sistema e os serviços de que dependem. Todo o sistema corre num único computador:
- as bases de dados e o Metabase correm em contentores Docker, com as portas publicadas apenas em `127.0.0.1`;
- os processos de carga e análise são programas em Python, executados a pedido.


::: {.figura}
![](../figuras/fig3_2_arquitetura_global.png)

**Figura 3.2 — Arquitetura global: componentes e serviços**
:::


**Tabela 3.4 — Serviços**

| Serviço | Tecnologia | Função | Porta |
|---|---|---|---|
| `visuelle_origem` | PostgreSQL 16 (Docker) | sistema operacional simulado: os 4 CSV internos em modelo relacional (Capítulo 5) | 5434 |
| `visuelle_dw` | PostgreSQL 16 (Docker) | *data warehouse* em 5 camadas e base de metadados do Metabase (`metabase_app`) | 5433 |
| `visuelle_metabase` | Metabase v0.58.38 (Docker) | dashboards; lê o DW com o papel `metabase_leitura` | 3000 |

**Tabela 3.5 — Componentes de software**

| Componente | Ficheiros | Função |
|---|---|---|
| Preparação (*bootstrap*) | `src/bootstrap/` | importação única dos CSV para a origem; criação e atualização do DW; papel e base do Metabase |
| ETL | `src/main_etl.py`, `src/etl/` | carga das dimensões, dos factos internos e do Google Trends (Capítulo 6) |
| Análise | `src/main_analise.py`, `src/analise/` | indicadores, deteção precoce, previsão e avaliação (Capítulo 7) |
| Dashboards como código | `database/queries/`, `src/metabase/` | 43 consultas SQL e a sua publicação pela API do Metabase |
| Controlo e verificação | `src/utils/`, `tests/` | execuções, watermarks e quarentena; testes de aceitação e verificações só de leitura |

**Tecnologias:**
- **Bases de dados:** PostgreSQL 16.
- **Python:** pandas, NumPy e SciPy (transformação e cálculo), SQLAlchemy e psycopg2 (acesso às bases), scikit-learn e statsmodels (modelos), python-dotenv (configuração), pytest (testes).
- **Visualização:** Metabase v0.58.38.
- **Execução:** Docker Compose.

Ficaram de fora, por não haver necessidade concreta: MongoDB, Spark, Kafka, processamento de imagens e geração de dados sintéticos (decisões fixadas no plano de 30/10/2026; D9 e D10 em `decisoes.md`).

À data de referência 2020-02-24, a base de origem ocupa cerca de 863 MB e o DW cerca de 1,8 GB.

## 3.5 Processos principais

O enunciado pede que o plano considere os processos de angariação, transformação, integração, visualização e análise de dados. No sistema, estes processos encadeiam-se como mostra a Figura 3.3. O controlo das execuções e da qualidade é transversal a todos.


::: {.figura}
![](../figuras/fig3_3_processos.png)

**Figura 3.3 — Processos principais do sistema**
:::


**Tabela 3.6 — Processos, componentes e execução**

| Processo | Entrada → saída | Componente | Execução no projeto | Execução proposta num sistema em produção | Detalhe |
|---|---|---|---|---|---|
| Angariação | CSV do Visuelle 2.0 → `visuelle_origem` | `importar_origem.py` | uma vez, com verificação SHA-256 | as fontes seriam os sistemas da empresa | Cap. 5 |
| Integração | origem e CSV externo → `raw` | `main_etl.py` (extração) | a pedido, com data de referência simulada | semanal, depois do fecho da semana | Cap. 6 |
| Transformação | `raw` → `stg` → `dw` | `main_etl.py` (transformação e carga) | na mesma execução | idem | Cap. 6 |
| Análise | factos do DW → `dw` e `ml` | `main_analise.py` | a pedido, depois do ETL, à mesma referência | semanal, depois do ETL | Cap. 7 |
| Visualização | `dw` → dashboards | Metabase + `provisionar.py` | consulta interativa | idem | Cap. 7 |

A coluna "proposta num sistema em produção" descreve um funcionamento que **não foi implementado**. No projeto, as cargas e as análises são executadas manualmente, com uma data de referência que simula o dia da execução (Capítulo 6). Não há agendamento automático.

## 3.6 Objetivos mensuráveis

Os critérios técnicos de sucesso vêm dos testes de aceitação definidos no plano de 30/10/2026 (Tabela 3.2). Os resultados dos modelos não foram fixados como metas no plano: são apresentados como resultados, com as respetivas limitações (Capítulo 7).

**Tabela 3.7 — Objetivos mensuráveis e estado a 31/10/2026**

| Objetivo | Critério | Resultado | Estado |
|---|---|---|---|
| Origem fiel às fontes | contagens, somas e SHA-256 iguais aos CSV | iguais (auditoria da Fase 8) | cumprido |
| DW reconciliado com a origem | só diferenças explicadas por regras de qualidade | 0 diferenças por explicar | cumprido |
| Carga incremental correta | incremental = carga única; repetição sem alterações | testes de equivalência e idempotência aprovados | cumprido |
| Sem informação futura | nenhum facto, variável ou previsão usa dados posteriores | testes de perturbação aprovados | cumprido |
| Deteção de situações extraordinárias | o indicador de anomalia sinaliza março de 2020 | 8 de 8 cores em queda anómala (base temporária) | cumprido |
| Revalidação da deteção precoce | resultados exploratórios reproduzidos ou diferenças explicadas | M2 melhor do que M0 nos 4 cortes de 2019 | cumprido, com avaliação não independente |
| Reprodução da referência de previsão | sazonal ingénuo com o MAE exploratório | igual (categoria e cor); diferença < 0,001 (tecido) | cumprido |
| Visualização | um dashboard por requisito; todas as consultas com dados | 6 dashboards; 43 cartões com dados | cumprido |
| Validação no computador do grupo | testes de todas as fases aprovados | bateria rápida de todas as fases: 201 passed, 0 falhas. Os 2 testes `lento` e os 5 `completo` só correram no ambiente de desenvolvimento | cumprido (bateria rápida) |
| Reprodutibilidade de ponta a ponta | recriar tudo a partir de bases vazias | cadeia de dados e análise reproduzida a partir de bases vazias, igual ao DW principal nos dados de negócio (ambiente de desenvolvimento, 31/10/2026); Metabase não recriado num ambiente isolado | parcial |
| Entrega | relatório completo no modelo do docente | — | por fazer (20/12/2026) |

Os ganhos para o negócio, como a redução de ruturas ou de excesso de stock, não podem ser medidos com este conjunto de dados: não há preços absolutos nem custos. São discutidos qualitativamente no Capítulo 2.



# 4. Levantamento de Requisitos e Perfis de Utilização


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



# 5. Sistemas de Dados


Este capítulo caracteriza os sistemas de dados que suportam a integração, a visualização e a análise:
- as fontes e a sua heterogeneidade (5.1);
- o sistema operacional simulado `visuelle_origem` (5.2);
- a separação entre esse sistema e o *data warehouse* (5.3);
- a organização do *data warehouse* em camadas (5.4);
- o seu modelo dimensional (5.5 a 5.7).

O capítulo termina com as decisões de modelação mais relevantes e a forma como a correção do modelo foi verificada (5.8 e 5.9).

O processo de integração que povoa estes sistemas é descrito no Capítulo 6. Os indicadores e modelos analíticos, que usam as tabelas aqui apresentadas, são descritos no Capítulo 7.

## 5.1 Fontes de dados e heterogeneidade

### Origem e natureza das fontes

O sistema usa **cinco ficheiros selecionados do Visuelle 2.0**, um conjunto de dados público com dados reais da retalhista italiana de moda Nuna Lie. Os restantes ficheiros do conjunto ficaram fora do âmbito do projeto: as imagens dos produtos (D9) e as partições de treino e teste do *benchmark* publicado (`stfore_train.csv`, `stfore_test.csv`; D8), que derivam do subconjunto selecionado. Neste trabalho, a empresa é o caso de estudo de um **cenário académico**: não houve contacto com a empresa. Os processos e os perfis de utilização descritos ao longo do relatório são inferidos a partir dos dados disponíveis.

Quatro ficheiros representam o sistema operacional da empresa:
- talões de clientes fidelizados;
- relatório de vendas;
- preços e descontos;
- reposições.

O quinto, com o interesse de pesquisa no Google Trends, faz o papel da fonte externa de natureza distinta exigida pelo enunciado.

**Tabela 5.1 — Fontes de dados**

| Ficheiro | Papel no cenário | Grão original | Formato | Volume | Período |
|---|---|---|---|---|---|
| `customer_data.csv` | Talões de clientes com cartão de fidelização | linha de talão (cliente, loja, produto, data e hora) | longo | 3 184 162 linhas; 3 232 399 unidades; 665 285 clientes | 01/12/2016 – 24/06/2021 |
| `sales.csv` | Relatório de vendas das 12 semanas após o lançamento | par produto × loja, 12 colunas semanais | largo | 106 850 pares (1 282 200 semanas) | lançamentos de 28/11/2016 a 30/12/2019 |
| `price_discount_series.csv` | Preço normalizado e desconto semanal dos mesmos pares | par produto × loja, 12 colunas semanais | largo | 106 850 pares | idem |
| `restocks.csv` | Reposições semanais de todos os pares abastecidos | produto × loja × semana ISO | longo | 949 766 linhas; 4 943 230 unidades; 379 562 pares | 28/11/2016 – 14/02/2022 |
| `vis2_gtrends_data.csv` | Interesse de pesquisa (fonte externa) | semana × termo, 96 colunas de termos | largo | 220 semanas × 96 termos | 05/10/2015 – 16/12/2019 |

Todos os ficheiros são **estruturados**. A heterogeneidade não está no formato, mas em quatro outras dimensões, que condicionam o modelo:

1. **Origem e canal:**
   - quatro ficheiros são dados internos de sistemas transacionais e de reporte;
   - o Google Trends é um índice externo, publicado por um terceiro e com outra semântica.
2. **Grão:**
   - linha de talão com data e hora (talões);
   - semana do ciclo de vida de um par (relatório, descontos);
   - semana ISO (reposições);
   - semana × termo de pesquisa (Google Trends).
3. **Forma:** três ficheiros estão em formato largo (12 semanas, ou 96 termos, em colunas) e dois em formato longo.
4. **Semântica e cobertura** (a diferença mais relevante para a análise):
   - **Os talões** registam só as compras de clientes com cartão. Não são o total de vendas da empresa.
   - **O relatório de vendas** abrange apenas 106 850 dos cerca de 379 mil pares produto × loja abastecidos (cerca de 28%). É um **subconjunto selecionado**: a seleção pode depender do próprio desempenho de vendas.
   - **Os preços** são normalizados (sem unidade monetária) e só existem para esse subconjunto.
   - **O Google Trends** é um índice relativo de 0 a 100 em cada termo. Não é comparável entre termos, tem o valor −1 para ausência de série e termina em 16/12/2019.

**Sobreposição entre talões e relatório.** As duas fontes de vendas medem fenómenos sobrepostos, mas diferentes. Nas mesmas semanas e pares do relatório, as unidades dos talões correspondem a **82,6%** das unidades reportadas (1 323 817 em 1 602 091, valor calculado no *data warehouse*). Por isso, o modelo de dados nunca as soma (secção 5.7).

Não existem fontes semiestruturadas nem não estruturadas. Esta limitação é discutida no Capítulo 9.

**Integridade das fontes.** Os ficheiros originais são **preservados sem alterações** e lidos a partir da sua pasta (D5). Antes de cada leitura, o SHA-256 de cada ficheiro é comparado com um manifesto (`data/sources/manifesto_sha256.csv`); se não coincidir, a leitura é recusada.

Os ficheiros não são duplicados no projeto, com **uma exceção controlada**: a cópia datada do Google Trends na zona de aterragem (`data/landing/gtrends/`, I41). Essa cópia é criada pelo processo de integração e tem o *hash* no nome. Só existe uma por conteúdo e serve de registo do que foi efetivamente recebido da fonte externa. O original nunca é modificado.

Na auditoria da Fase 8 confirmou-se que os cinco *hashes* são iguais no ambiente de desenvolvimento e no computador do grupo.

## 5.2 Sistema operacional simulado: `visuelle_origem`

### Papel no cenário

Para reproduzir o cenário de uma empresa com um sistema transacional, os quatro ficheiros internos foram importados para uma base relacional PostgreSQL 16, `visuelle_origem`, no esquema `origem` (D1). A importação é um processo de arranque (*bootstrap*) e não faz parte do processo de integração (Capítulo 6).

A importação muda apenas a **forma** dos dados, nunca o conteúdo:
- converte as colunas semanais para formato longo;
- calcula a segunda-feira de cada semana;
- converte tipos.

Os problemas de qualidade das fontes são **preservados**, para que o processo de integração os detete e trate, tal como na base "suja" da aula PL04. Alguns exemplos:
- unidades negativas no relatório;
- um desconto em falta;
- um talão duplicado;
- uma chave de reposição repetida;
- clientes com volumes anómalos.


::: {.figura}
![](../figuras/fig5_1_modelo_origem.png)

**Figura 5.1 — Modelo relacional de `visuelle_origem`**. Mostra as 8 tabelas de negócio e as 9 chaves estrangeiras. A tabela de controlo `importacao` não tem relações e foi omitida.
:::


**Tabela 5.2 — Tabelas da origem**

| Tabela | Chave primária | Chaves estrangeiras | Linhas | Fonte |
|---|---|---|---|---|
| `loja` | `loja_id` | — | 129 | união dos 4 ficheiros |
| `produto` | `produto_id` | — | 5 577 (5 355 com atributos) | `sales.csv` + identificadores dos restantes ficheiros |
| `cliente` | `cliente_id` | — | 665 285 | `customer_data.csv` |
| `compra_cliente` | `linha_id` | cliente, loja, produto | 3 184 162 | `customer_data.csv` |
| `lancamento_produto_loja` | (`produto_id`, `loja_id`) | produto, loja | 106 850 | `sales.csv` + preço |
| `venda_semanal_relatorio` | (`produto_id`, `loja_id`, `semana_ciclo`) | lançamento | 1 282 200 | `sales.csv`, colunas 0–11 |
| `desconto_semanal` | (`produto_id`, `loja_id`, `semana_ciclo`) | lançamento | 1 282 200 | `price_discount_series.csv` |
| `reposicao` | `reposicao_id` | produto, loja | 949 766 | `restocks.csv` |
| `importacao` (controlo) | `ficheiro` | — | 4 | SHA-256, tamanho e número de linhas de cada ficheiro |

### Escolhas de modelação

O modelo está na terceira forma normal e reflete a estrutura das fontes:

- **Relatório e descontos dependem do lançamento.** Ambos dependem do lançamento do par produto × loja (chave estrangeira composta). Existem apenas para os pares do relatório, e cada par tem exatamente 12 semanas.
- **Talões e reposições ligam-se diretamente.** Referenciam `produto` e `loja`, e não o lançamento, porque cobrem pares que não constam do relatório.
- **Chaves das linhas.** Os talões e as reposições não têm chave natural: existem duplicados exatos. A chave é o número da linha no ficheiro (I6), o que é determinístico e rastreável até à fonte.
- **Restrições só estruturais** (I13): por exemplo, `semana_ciclo` entre 0 e 11 e `semana_iso` entre 1 e 53. As regras de negócio, como unidades não negativas, pertencem ao processo de integração. A origem tem de aceitar os dados tal como vêm.
- **Rastreabilidade:** `origem.importacao` regista o *hash* e o número de linhas de cada ficheiro importado (I11).

**Correspondência verificada (auditoria da Fase 8):**
- as contagens, somas e datas da origem são iguais às dos ficheiros em todas as tabelas;
- os talões coincidem por produto × loja × dia (0 diferenças);
- as 9 chaves estrangeiras estão validadas.

## 5.3 Separação entre o sistema operacional e o *data warehouse*

O *data warehouse* `visuelle_dw` corre num **segundo servidor PostgreSQL**, independente da origem (portas 5434 e 5433, contentores Docker distintos). Não existe ligação direta entre as bases (`dblink`, `postgres_fdw`). O DW só recebe dados através do processo de integração em Python, que lê a origem em modo de leitura (I15).

Esta separação:
- reproduz a distinção entre sistemas OLTP e sistemas analíticos;
- impede que a análise afete o sistema operacional;
- obriga a que todas as transformações sejam explícitas e rastreáveis.

O Google Trends não passa pela origem: é lido diretamente pelo processo de integração, como uma fonte externa (D2).

## 5.4 Arquitetura em camadas do *data warehouse*

O DW está organizado em cinco esquemas, cada um com uma responsabilidade (Figura 5.2, Tabela 5.3).


::: {.figura}
![](../figuras/fig5_2_camadas.png)

**Figura 5.2 — Camadas do *data warehouse* e fluxos entre elas**
:::


**Tabela 5.3 — Camadas de `visuelle_dw`**

| Camada | Função | Conteúdo implementado | Persistência |
|---|---|---|---|
| `raw` (aterragem) | Cópia fiel do que foi extraído em cada execução, com `execucao_id`; os dados mestre só ganham uma linha quando mudam (I31) | 9 tabelas: incrementos de talões, relatório, descontos, reposições e lançamentos; versões de produto, loja e marcos de lançamento; Google Trends em formato longo (com o −1 original) | persistente (cerca de 680 MB) |
| `stg` (preparação) | Dados limpos, tipados e validados antes da carga | 6 tabelas (produto, loja, compras, relatório, reposições, interesse de pesquisa) | transitória, `UNLOGGED` (I16) |
| `dw` (apresentação) | Modelo dimensional consultado pelas análises e pelos *dashboards* | 5 dimensões, 6 factos, 7 vistas | persistente |
| `ml` (analítica) | Estruturas derivadas e regeneráveis usadas pelos modelos | `painel_par_semana` (4 521 954 linhas), `variaveis_produto_d14` (5 577), `avaliacao_deteccao` (40), `comparacao_atributo` (126), `sensibilidade_par_ativo` (9) | regenerável |
| `ctl` (controlo) | Metadados operacionais do processo | `execucao`, `watermark`, `erro`, `regra_qualidade` (Q01–Q10), `quarentena`, `quarentena_detecao`, `ficheiro_externo`, `script_sql` | persistente |

A cópia do Google Trends é ainda guardada na zona de aterragem em ficheiro, `data/landing/gtrends/`, com a data e o *hash* no nome (I41).

**Critério de separação entre `dw` e `ml`:**
- **`dw`** guarda o que é publicado e consultado: os factos, os indicadores e as previsões.
- **`ml`** guarda o que é intermédio e se pode reconstruir a partir de `dw`: o painel par × semana, as variáveis dos modelos e as tabelas de avaliação.

O Metabase acede apenas a `dw` e só a 14 objetos (I68). As camadas `raw`, `stg`, `ml` e `ctl` não são visíveis para os utilizadores dos *dashboards*.

## 5.5 Modelação dimensional

O esquema `dw` segue a metodologia de modelação dimensional de Kimball nos seus quatro passos (Kimball & Ross, 2013).

**1. Processos.** É preciso distinguir dois tipos de processos, porque os factos que deles resultam têm natureza diferente:

- **Processos representados pelas fontes**, que geram eventos ou medições observadas:
  - a compra por clientes fidelizados;
  - as vendas reportadas no ciclo de lançamento;
  - a reposição de stock, que são processos operacionais da empresa;
  - o interesse de pesquisa online, uma medição externa.

  Dão origem a `fact_compra`, `fact_relatorio_vendas`, `fact_reposicao` e `fact_interesse_pesquisa`.
- **Processos analíticos do próprio sistema**:
  - o cálculo de indicadores de tendência;
  - a produção e avaliação de previsões.

  Não são transações da Nuna Lie: são **resultados derivados**, calculados a partir dos factos observados (Capítulo 7). Ficam em `fact_tendencia_atributo` e `fact_previsao`, dentro do mesmo modelo dimensional, para poderem ser consultados com as mesmas dimensões e ligados à execução que os produziu.

**2. Grão.** O grão de cada facto é o mais fino que a fonte permite, salvo quando a granularidade é a do próprio processo analítico (Tabela 5.6). As compras ficam ao nível da linha de talão (D8).

**3. Dimensões.**
- **Dimensões conformadas**, partilhadas por todos os factos que as usam: data, produto, atributo, loja e modelo.
- **Membros especiais** em vez de chaves nulas (I20):
  - −1 "desconhecido", para os 222 produtos sem atributos;
  - −2 "não aplicável", nas previsões em que não há produto ou atributo.

**4. Factos e medidas.** As medidas têm nomes inequívocos, que identificam a fonte (I35). Os indicadores de qualidade ficam no facto como sinalizadores, em vez de os registos serem eliminados (Capítulo 6).


::: {.figura}
![](../figuras/fig5_3_modelo_dimensional.png)

**Figura 5.3 — Modelo dimensional de `visuelle_dw` (5 dimensões e 6 factos)**. Representa as 23 chaves estrangeiras entre tabelas do esquema `dw`:
:::

- os quatro papéis de `dim_data` em `fact_previsao` aparecem numa só ligação;
- as 6 ligações dos factos a `ctl.execucao` (linhagem) estão omitidas;
- cada tabela mostra apenas as colunas principais (a lista completa está no Anexo A).

**Tabela 5.4 — Matriz de barramento (dimensões × factos)**

| Facto | `dim_data` | `dim_produto` | `dim_atributo` | `dim_loja` | `dim_modelo` | Dimensões degeneradas |
|---|---|---|---|---|---|---|
| `fact_compra` | ✓ (dia) | ✓ | (via produto) | ✓ | — | `linha_id`, `cliente_id` |
| `fact_relatorio_vendas` | ✓ (semana) | ✓ | (via produto) | ✓ | — | `semana_ciclo` |
| `fact_reposicao` | ✓ (semana) | ✓ | (via produto) | ✓ | — | — |
| `fact_interesse_pesquisa` | ✓ (semana) | — | ✓ | — | — | — |
| `fact_tendencia_atributo` | ✓ (semana) | — | ✓ | — | — | — |
| `fact_previsao` | ✓ (4 papéis) | ✓ | ✓ | — | ✓ | `horizonte_semanas`, `medida` |

## 5.6 As dimensões

**Tabela 5.5 — Dimensões**

| Dimensão | Linhas | Chave | Conteúdo | Observações |
|---|---|---|---|---|
| `dim_data` | 2 922 | `data_key` (AAAAMMDD) | dia de 2015-01-01 a 2022-12-31; semana e ano ISO; segunda-feira da semana; mês, trimestre; 96 feriados nacionais (12 por ano); saldos; período extraordinário | Uma só dimensão de tempo. Os factos semanais referenciam a segunda-feira (I19). O intervalo cobre o Google Trends (2015) e as reposições até 2022 |
| `dim_produto` | 5 577 + 2 | `produto_key` | estação (tipo e ano); categoria, cor e tecido; `atributos_conhecidos`; data de lançamento de referência e a sua origem | SCD tipo 1 (atributos estáticos). **Sem preço nem agregados de vendas** (I21) |
| `dim_atributo` | 96 + 2 | `atributo_key` | 27 categorias, 10 cores, 59 tecidos; termo de pesquisa (correspondência 1:1 com o Google Trends); termo ambíguo (8); série disponível (93); qualidade da série | Também é a tabela de correspondência atributo → termo (padrão da PL04) |
| `dim_loja` | 129 | `loja_key` | identificador | As fontes não trazem atributos de loja (região, tipo) |
| `dim_modelo` | 26 | `modelo_key` | código, nível (produto, categoria, cor, tecido), família (ingénuo, ETS, regressão, *gradient boosting*), alvo, variáveis, uso de Google Trends e de talões | Catálogo único, definido em código (I24): 5 modelos ao nível do produto e 7 por cada tipo de atributo |

### Particularidades das dimensões

**A data de lançamento é uma aproximação.** O ficheiro do relatório tem uma data de lançamento (`release_date`), mas só para os pares do subconjunto selecionado. Por isso, essa data não entra no DW (regra C1, Capítulo 7). Em vez dela usa-se `data_lancamento_ref`:
- é a primeira reposição observada + 7 dias, para 5 346 produtos; para os 231 sem reposições, que incluem os 222 sem atributos, é a primeira compra;
- calcula-se apenas com dados anteriores à data de referência (I22, I52).

**A dimensão atributo desempenha três papéis.** `dim_produto` referencia `dim_atributo` três vezes: categoria, cor e tecido. Isto é um *outrigger*, um pequeno floco de neve deliberado. A mesma dimensão é também usada diretamente pelos factos agregados por atributo (interesse de pesquisa, tendência, previsão), o que assegura que "categoria · *long dress*" tem o mesmo significado em todos os factos.

**Anotações só descritivas.** `periodo_extraordinario` (por exemplo, o confinamento de março de 2020) e `qualidade_gt` são anotações calculadas *a posteriori* ou sobre a série completa. São só descritivas e nunca são usadas como variáveis de modelos (I23).

**O cliente não tem dimensão própria.** As fontes não têm atributos de cliente, apenas um identificador. Uma dimensão com 665 mil linhas sem atributos nada acrescentaria. O identificador fica no facto como dimensão degenerada.

**Privacidade.** Esse identificador é um **pseudónimo** e não uma anonimização completa: permite ligar todas as compras do mesmo cliente. Por isso:
- `fact_compra` não está acessível ao Metabase;
- os *dashboards* mostram apenas agregados.

As implicações legais são discutidas no Capítulo 2.

## 5.7 Os factos

**Tabela 5.6 — Factos: tipo, grão e medidas**

| Facto | Tipo (Kimball) | Grão | Medidas principais | Sinalizadores e outros | Linhas (ref. 2020-02-24) |
|---|---|---|---|---|---|
| `fact_compra` | transacional | linha de talão | `unidades_fidelizadas` | `cliente_anomalo`, `cliente_desconhecido`, `fora_periodo`; `data_hora` | 3 150 684 |
| `fact_relatorio_vendas` | instantâneo periódico | par produto × loja × semana do ciclo (0–11) | `unidades_reportadas`, `unidades_reportadas_validas` (negativos a 0) | `unidades_negativas`, `desconto`, `desconto_em_falta`, `preco_normalizado` | 1 280 416 |
| `fact_reposicao` | transacional agregado à semana | produto × loja × semana ISO | `unidades_repostas` | `n_linhas_origem`, `chave_duplicada`, `fora_periodo` | 939 678 |
| `fact_interesse_pesquisa` | instantâneo periódico | atributo × semana | `indice_interesse` (0–100, relativo) | `valor_em_falta` (−1 da fonte) | 21 120 |
| `fact_tendencia_atributo` | derivado (instantâneo periódico) | atributo × semana | pares ativos, unidades nos pares ativos, intensidade, crescimento homólogo, *momentum*, aceleração, *z*-score | `cobertura_suficiente`, `alerta`; `interesse_homologo_gt` (descritivo) | 13 685 |
| `fact_previsao` | derivado | modelo × (produto **ou** atributo) × data de origem × início do alvo | `valor_previsto`, `valor_real`, `percentil_previsto` | `classe_alerta`, `horizonte_semanas`, `medida`; datas de corte do treino e de fim do alvo | 9 435 (produto) + 47 446 (atributo) |

Todos os factos guardam o `execucao_id` da carga que escreveu cada linha. Isto dá linhagem até ao registo de `ctl.execucao`, e uma linha só é reescrita quando algum valor muda (I36).

### Talões e relatório de vendas: duas fontes que nunca se somam

As duas fontes de vendas ficam em **factos separados, com medidas de nomes distintos**:
- `unidades_fidelizadas` em `fact_compra`;
- `unidades_reportadas` e `unidades_reportadas_validas` em `fact_relatorio_vendas`.

Não existe uma medida genérica "unidades", nem nenhuma vista que combine as duas (I35). Um teste automático verifica que nenhuma vista do esquema `dw` lê as duas tabelas ou as duas medidas em simultâneo.

Esta separação justifica-se por três razões:
1. as fontes sobrepõem-se (secção 5.1), pelo que somá-las contaria vendas em duplicado;
2. o relatório é um subconjunto selecionado, possivelmente em função das vendas;
3. os talões têm uma cobertura **mais ampla** do que o relatório: todos os pares e todo o período, e não apenas as 12 semanas dos pares selecionados. No entanto, representam **apenas os clientes fidelizados** e não a totalidade das vendas da empresa.

Por isso, **todos os indicadores e modelos usam apenas os talões** (Capítulo 7). O relatório fica disponível para fins descritivos e de reconciliação.

O preço normalizado e o desconto ficam em `fact_relatorio_vendas`, porque só existem para esse subconjunto. Não constam de `dim_produto` e não são usados como variáveis (I21, I53).

### Previsões por produto e por atributo no mesmo facto

`fact_previsao` guarda os dois níveis de previsão do sistema (C3):

| Nível | Chaves | Medida | Horizonte |
|---|---|---|---|
| Produto (deteção precoce) | `atributo_key = −2` | `unidades_fidelizadas` entre o 14.º e o 83.º dia | 10 semanas |
| Categoria, cor ou tecido | `produto_key = −2` | `log_intensidade` da semana-alvo | 1, 4 ou 8 semanas |

Uma restrição `CHECK` garante que exatamente uma das duas chaves é "não aplicável". `dim_modelo.nivel` identifica o nível, e as vistas de avaliação nunca misturam os dois níveis.

`dim_data` desempenha quatro papéis neste facto: data de origem, corte do treino, início do alvo e fim do alvo. Assim, a disponibilidade da informação em cada previsão fica explícita no próprio facto.

A alternativa, dois factos de previsão, foi rejeitada. Ambos registam o mesmo processo (comparar previsto com observado), e as métricas são calculadas pela mesma vista, `vw_avaliacao_modelo`.

### Vistas

O esquema `dw` contém sete vistas, sem tabelas de agregados redundantes:

- **`vw_avaliacao_modelo`:** métricas de avaliação por nível.
- **Seis vistas para os *dashboards*:**
  - talões e relatório semanais por atributo, em **vistas separadas**;
  - comparação de modelos com o rótulo de validade;
  - qualidade dos dados agregada.

As vistas de qualidade leem o esquema `ctl` com os privilégios do dono e devolvem apenas contagens. Assim, o utilizador dos *dashboards* não acede aos registos de quarentena.

## 5.8 Principais decisões de modelação

**Tabela 5.7 — Decisões de modelação e justificação**

| Decisão | Justificação | Ref. |
|---|---|---|
| Sistema operacional simulado numa base relacional própria, separada do DW | Reproduz o cenário OLTP → DW; a análise não afeta a origem; integração explícita | D1, I15 |
| Origem com os problemas de qualidade preservados | O tratamento pertence ao processo de integração e fica rastreado em quarentena | I13 |
| Cinco camadas (`raw`, `stg`, `dw`, `ml`, `ctl`) persistentes ou transitórias conforme a função | Rastreabilidade, reprocessamento e separação entre dados publicados e intermédios | I16, I31 |
| Compras ao nível da linha de talão | Preserva o detalhe e permite qualquer agregação posterior | D8 |
| Uma única dimensão de tempo diária; factos semanais na segunda-feira | Evita uma `dim_semana` redundante; as semanas ISO estão na própria `dim_data` | I19 |
| Membros −1/−2 em vez de chaves nulas, só onde necessários | Integridade referencial completa; valores inválidos noutras dimensões vão para quarentena | I20 |
| Dimensões sem preço, agregados, `release_date` ou pertença ao relatório | Estes atributos dependem do subconjunto selecionado ou de dados futuros (regra C1) | I21, I22 |
| Talões e relatório em factos separados, com medidas de nomes distintos | Fontes sobrepostas e com cobertura diferente: nunca se somam | I35 |
| Previsões por produto e por atributo num único facto, com o nível explícito | Mesmo processo analítico; métricas sempre separadas por nível | C3, I59 |
| Painel par × semana e variáveis dos modelos em `ml`, e não em `dw` | Estruturas intermédias e regeneráveis; os factos publicados ficam em `dw` | I49 |
| Linhagem por `execucao_id` em todos os factos | Cada linha é rastreável até à carga que a produziu | I36 |

**Diferenças face ao desenho inicial.** A proposta inicial previa 10 factos e uma dimensão de semana. No plano de implementação, as estruturas intermédias passaram para `ml`, os alertas foram integrados em `fact_previsao` e a avaliação tornou-se uma vista. Só o modelo implementado é descrito neste relatório.

## 5.9 Verificação do modelo

A correção dos sistemas de dados foi verificada de três formas:

**1. Testes de aceitação por fase.** Verificam a estrutura (chaves primárias e estrangeiras, índices, camadas), as contagens e as quantidades face à origem, os membros especiais, a ausência de colunas proibidas nas dimensões e a separação entre as bases.

**2. Auditoria técnica global (Fase 8), com reconciliação independente da implementação:**
- Os ficheiros coincidem com a origem.
- A origem coincide com o DW. Os talões coincidem **linha a linha** (3 150 684 linhas, 0 diferenças).
- A única diferença é um talão duplicado rejeitado, e as restantes estão explicadas pelas regras de qualidade.
- Todas as tabelas têm chave primária e não há chaves estrangeiras por validar.

**3. Comparação entre ambientes.** Comparou-se o DW do computador do grupo com o do ambiente de desenvolvimento, através de contagens e somas obtidas pelo Metabase. São iguais.

**Volumes finais (referência 2020-02-24):**
- `visuelle_origem`: 9 tabelas, 863 MB.
- `visuelle_dw`: 39 tabelas e 7 vistas, 1,8 GB. O maior facto é `fact_compra`, com 3,15 M linhas.

O dicionário de dados completo fica no Anexo A.



# 6. Sistema de Integração de Dados


Este capítulo descreve o processo que leva os dados das fontes ao *data warehouse* (DW) apresentado no Capítulo 5:
- a arquitetura do ETL e o seu funcionamento (6.1);
- a carga incremental simulada e a sua diferença em relação a um CDC real (6.2);
- os mapeamentos fonte-destino (6.3);
- as regras de qualidade e a quarentena (6.4);
- a integração da fonte externa Google Trends (6.5);
- os fluxos de cada carga em BPMN 2.0 (6.6);
- a idempotência, as transações e o tratamento de falhas (6.7);
- a reconciliação entre a origem e o DW (6.8).

Tudo o que aqui se descreve corresponde ao código do repositório (`src/main_etl.py`, `src/etl/`, `src/utils/`) e foi verificado pelos testes de aceitação e pela auditoria técnica (Fase 8). O código completo não é reproduzido. Os ficheiros são indicados para consulta e os pormenores ficam nos anexos.

## 6.1 Arquitetura do ETL

### Componentes

O ETL é um programa em Python (pandas, SQLAlchemy e psycopg2) organizado pelas três fases clássicas, mais duas componentes transversais de controlo e de qualidade (Figura 6.1, Tabela 6.1). Segue a estrutura usada nas aulas práticas (PL03 e PL04) e no projeto NextByte: extratores, transformações e carregadores separados, com um orquestrador único.


::: {.figura}
![](../figuras/fig6_1_arquitetura_etl.png)

**Figura 6.1 — Arquitetura do ETL**. As setas contínuas representam o fluxo dos dados e as tracejadas o registo de problemas e de execuções.
:::


**Tabela 6.1 — Componentes do ETL**

| Componente | Ficheiro | Responsabilidade |
|---|---|---|
| Orquestração | `src/main_etl.py` | Interface de linha de comandos; três etapas (`dimensoes`, `factos_internos`, `google_trends`); validação do modo de carga; uma transação por fonte |
| Extração (fontes internas) | `src/etl/extratores/extract_origem.py` | Lê `visuelle_origem` por janela temporal, com `COPY … TO STDOUT` numa transação só de leitura |
| Extração (fonte externa) | `src/etl/extratores/extract_gtrends.py` | Lê o CSV do Google Trends, verifica a integridade (SHA-256), faz a cópia de aterragem e converte de largo para longo |
| Transformação | `src/etl/transforms/transform_*.py`, `validacoes.py` | Funções puras sobre *DataFrames*, sem acesso a bases de dados: conversão de grão, chaves de data e regras Q01–Q10 |
| Carga | `src/etl/loaders/loader.py` | `COPY` para `raw` e `stg`; inserção idempotente nos factos; deteção de registos sem dimensão (Q08) |
| Controlo | `src/utils/controlo.py` | Execuções (`ctl.execucao`), erros (`ctl.erro`) e watermarks (`ctl.watermark`) |
| Quarentena | `src/utils/quarentena.py` | Registo dos problemas de qualidade com identidade estável e histórico de deteções |

Duas escolhas de arquitetura merecem destaque:

1. **As transformações não acedem a bases de dados.** Recebem *DataFrames* e devolvem o conteúdo para `stg` e a lista de problemas encontrados. Isto permite testá-las isoladamente (testes de funções puras) e concentra toda a escrita no DW no carregador, dentro da transação da fonte.
2. **O ETL só lê a origem.** Cada extração abre uma transação `SET TRANSACTION READ ONLY`. A origem e o DW estão em servidores PostgreSQL diferentes (Capítulo 5, 5.3), e a transferência entre os dois é feita pelo programa, sem ligações diretas entre bases (`dblink` ou `postgres_fdw`).

### Etapas e ordem de execução

O ETL é invocado por etapa, sempre com uma data de referência:

```
python -m src.main_etl --etapa dimensoes        --data-referencia AAAA-MM-DD
python -m src.main_etl --etapa factos_internos  --modo inicial|incremental --data-referencia AAAA-MM-DD
python -m src.main_etl --etapa google_trends    --modo inicial|incremental --data-referencia AAAA-MM-DD
```

- **`dimensoes`** carrega as cinco dimensões numa única transação.
- **`factos_internos`** começa por uma verificação prévia do modo, só de leitura. Depois corre a etapa `dimensoes` à mesma data de referência, para que os produtos novos e as datas de lançamento conhecidas a essa data existam antes dos factos. Por fim carrega as três fontes internas por esta ordem, cada uma na sua transação: talões, reposições e relatório de vendas.
- **`google_trends`** é independente das fontes internas e pode correr antes ou depois delas. Só exige que `dim_atributo` já tenha os termos de pesquisa.

A etapa `dimensoes` não tem modo. Por ser idempotente (6.7), pode correr em qualquer momento.

### Percurso dos dados pelas camadas

Para cada fonte, os dados percorrem as camadas do DW descritas no Capítulo 5 (Tabela 5.3):

1. **`raw`**: o incremento extraído, sem alterações, com o identificador da execução. Os dados estáticos (produtos, lojas, marcos dos produtos, pares do relatório) só são gravados quando a chave é nova ou algum valor mudou desde a última versão (decisão I31).
2. **`stg`**: o resultado da transformação, já no grão do facto. As tabelas são `UNLOGGED` e esvaziadas (`TRUNCATE`) no início de cada carga, porque são transitórias.
3. **`dw`**: o facto, obtido por junção de `stg` com as dimensões (chaves substitutas). Os registos sem correspondência numa dimensão ficam de fora da junção e são enviados para a quarentena (Q08).
4. **`ctl`**: em paralelo, a execução, o watermark, os erros e a quarentena.

## 6.2 Carga incremental simulada

### Porque é simulada

As fontes do Visuelle 2.0 são ficheiros históricos fechados: não há um sistema em funcionamento a gerar novos registos. Para reproduzir o funcionamento periódico de um ETL, cada execução recebe uma **data de referência**, que simula o dia em que a carga corre. Só entra no DW o que já estaria disponível nesse dia (decisão D6). A data de referência de trabalho é **2020-02-24**, o fim do período de análise.

O ETL guarda, por fonte, um **watermark** em `ctl.watermark`: a maior data de negócio já carregada e a data de referência da última carga. Cada carga extrai apenas a janela `]watermark, referência[` (Tabela 6.2).

**Tabela 6.2 — Disponibilidade temporal e janela incremental**

| Fonte | Disponível na referência `ref` quando | Janela incremental | Watermark guardado |
|---|---|---|---|
| Talões (`compra_cliente`) | `data_hora < ref` | `data_hora > watermark` | maior `data_hora` carregada |
| Reposições (`reposicao`) | `semana_inicio + 7 ≤ ref` (semana terminada) | `semana_inicio > watermark` | maior `semana_inicio` |
| Relatório e descontos | `semana_inicio + 7 ≤ ref` | `semana_inicio > watermark` | maior `semana_inicio` |
| Google Trends | `semana + 7 ≤ ref` | `semana > watermark` | maior semana |

As fontes semanais só ficam disponíveis quando a semana termina. Uma referência a meio da semana carrega os talões até à véspera, mas não a semana corrente das fontes semanais. Como a data de referência nunca pode recuar (é recusado), todas as linhas com data igual ou anterior ao watermark já estavam disponíveis na carga anterior. Nos testes de equivalência, a janela não perdeu nem repetiu linhas (6.8).

**Âmbito da restrição temporal.** A regra de disponibilidade aplica-se aos **factos** e ao seu registo em `raw` e no watermark: nenhuma linha de facto com data posterior à data de referência é carregada, e isto é verificado nos testes e na auditoria (6.8). Não se aplica da mesma forma a todo o DW:
- **`dim_data`** é um calendário gerado de 2015 a 2022, que inclui datas posteriores à referência. Contém atributos conhecidos antecipadamente (dia da semana, semana ISO, feriados, saldos) e a marcação do confinamento de 2020, posterior ao período de análise. Nenhum destes atributos é usado como variável pelos modelos (`src/analise`).
- **`dim_produto`, `dim_loja` e `dim_atributo`** têm todos os produtos, lojas e atributos da origem, porque o catálogo é estático. Um produto ainda não lançado à data de referência já existe na dimensão, mas sem factos associados.
- **`data_lancamento_ref`** é a exceção dentro das dimensões: só usa a primeira reposição ou a primeira compra conhecida à data de referência, e fica a `NULL` se o primeiro evento ainda não aconteceu.

A garantia de que os modelos não usam informação futura não decorre apenas da carga. Decorre da regra anti-fuga C1: em cada origem de previsão, as variáveis e os modelos só usam informação disponível nessa data. Essa regra é descrita e verificada no Capítulo 7.

### Modos de carga

O modo é indicado explicitamente e validado antes de qualquer escrita (Tabela 6.3).

**Tabela 6.3 — Modos de carga**

| Modo | Aceite quando | Recusado quando |
|---|---|---|
| `inicial` | nenhuma fonte da etapa tem watermark e os factos estão vazios | já existe uma carga ("use `--modo incremental`") |
| `incremental` | todas as fontes da etapa têm watermark e a referência é igual ou posterior à última | não existe carga inicial, ou a referência recua |
| `inicial`, como retoma | uma carga inicial anterior foi interrompida: as fontes concluídas têm watermark à **mesma** data de referência e as restantes estão vazias e sem watermark | as três fontes já estão concluídas; uma fonte tem dados sem watermark; uma fonte foi carregada com outra data de referência |

A retoma da carga inicial (decisão I75) é descrita em 6.7.

Uma carga recusada não escreve nada, nem sequer em `ctl.execucao`, e o processo termina com o código 2. Isto distingue uma recusa (proteção, sem efeitos) de uma falha (erro durante a carga, registado; 6.7).

### Diferença em relação a um CDC real

A carga incremental implementada **não é captura de alterações (CDC)**. Um CDC deteta inserções, atualizações e eliminações no sistema de origem. Aqui, as fontes são históricas e só crescem: não há alterações nem eliminações para capturar. A Tabela 6.4 compara as duas abordagens.

**Tabela 6.4 — Carga incremental simulada vs CDC**

| Aspeto | Implementado (carga por data de negócio) | CDC (alternativa de produção, PL04) |
|---|---|---|
| O que deteta | linhas novas, pela data de negócio | inserções, atualizações e eliminações |
| Mecanismo | consulta por janela `]watermark, ref[` | *trigger* de auditoria numa tabela de alterações, ou leitura do registo de transações (*logical decoding*) |
| Alterações na origem | não tratadas: as fontes não as têm | propagadas ao DW |
| Registos atrasados | não tratados: uma linha com data ≤ watermark inserida mais tarde não seria lida | capturados pela ordem de *commit* |
| Impacto na origem | só leitura | exige *triggers* ou configuração do servidor de origem |
| Adequação a este projeto | adequada a fontes históricas e reprodutível em qualquer data | sem alterações para capturar; obrigaria a alterar `visuelle_origem` |

Num sistema em produção, seria de esperar que existissem registos corrigidos ou anulados. Nesse cenário, a solução indicada seria um CDC baseado no registo de transações, mantendo a mesma lógica de carga idempotente e de watermark no destino. Esta limitação é retomada na análise crítica.

## 6.3 Mapeamentos fonte-destino

As tabelas seguintes descrevem, para cada fonte, a correspondência entre os campos de origem e os campos do DW, com a transformação aplicada. As chaves substitutas (`*_key`) são sempre obtidas por junção com a dimensão através da chave natural. A coluna `execucao_id`, presente em todos os factos, liga cada linha à execução que a carregou (linhagem) e não é repetida nas tabelas. O Anexo B resume o percurso de cada fonte pelas camadas, com as contagens à data de referência.

**Tabela 6.5 — Talões: `origem.compra_cliente` → `dw.fact_compra`** (grão: linha de talão)

| Origem | Destino | Transformação |
|---|---|---|
| `linha_id` | `linha_id` (PK, dimensão degenerada) | sem alteração; os duplicados exatos são rejeitados (Q03) |
| `cliente_id` | `cliente_id` (dimensão degenerada) | sem alteração; é um identificador pseudonimizado (Capítulo 5) e não é enriquecido com dados pessoais |
| `cliente_id` | `cliente_anomalo` | verdadeiro para os três clientes com volume anómalo, identificados por uma lista fechada no código (I37; Q05) |
| `cliente_id` | `cliente_desconhecido` | verdadeiro para o cliente 0 |
| `produto_id` | `produto_key` | junção com `dim_produto` |
| `loja_id` | `loja_key` | junção com `dim_loja` |
| `data_hora` | `data_hora`, `data_key` | `data_key` = data do talão no formato AAAAMMDD |
| `data_hora` | `fora_periodo` | verdadeiro se a data for igual ou posterior a 2020-02-24 (Q06) |
| `quantidade` | `unidades_fidelizadas` | sem alteração |

**Tabela 6.6 — Relatório de vendas: `origem.venda_semanal_relatorio` + `desconto_semanal` + `lancamento_produto_loja` → `dw.fact_relatorio_vendas`** (grão: produto × loja × semana do ciclo)

| Origem | Destino | Transformação |
|---|---|---|
| `produto_id`, `loja_id` | `produto_key`, `loja_key` | junção com as dimensões |
| `semana_ciclo` | `semana_ciclo` (PK) | sem alteração (0 a 11) |
| `semana_inicio` | `data_key` | início da semana, no formato AAAAMMDD |
| `unidades` | `unidades_reportadas` | sem alteração: valor líquido, pode ser negativo |
| `unidades` | `unidades_reportadas_validas` | `max(0, unidades)` (Q01) |
| `unidades` | `unidades_negativas` | verdadeiro se `unidades < 0` (Q01) |
| `desconto_semanal.desconto` | `desconto` | junção pela mesma chave; `NULL` se em falta ou fora de [0, 1) (Q02) |
| `desconto_semanal.desconto` | `desconto_em_falta` | indicador de Q02 |
| `lancamento_produto_loja.preco_normalizado` | `preco_normalizado` | sem alteração; **só descritivo** (C1) |
| `lancamento_produto_loja.data_lancamento`, `total_reposto_reportado` | — | **não extraídos** (regra anti-fuga C1) |

A junção entre vendas e descontos é completa (*outer join*). Se uma semana existir numa tabela e não na outra, a transformação falha em vez de produzir uma linha incompleta, porque as duas tabelas vêm do mesmo subconjunto de pares e têm de coincidir.

**Tabela 6.7 — Reposições: `origem.reposicao` → `dw.fact_reposicao`** (grão: produto × loja × semana ISO)

| Origem | Destino | Transformação |
|---|---|---|
| `produto_id`, `loja_id` | `produto_key`, `loja_key` | junção com as dimensões |
| `ano_iso`, `semana_iso`, `semana_inicio` | `data_key` | segunda-feira da semana ISO; a transformação verifica que `semana_inicio` coincide com (`ano_iso`, `semana_iso`) e falha se não coincidir |
| `quantidade` | `unidades_repostas` | soma no grão (Q04) |
| `reposicao_id` | `n_linhas_origem` | número de linhas de origem agregadas |
| — | `chave_duplicada` | verdadeiro se `n_linhas_origem > 1` (Q04) |
| `semana_inicio` | `fora_periodo` | verdadeiro se a semana começar em 2020-02-24 ou depois (Q06) |

**Tabela 6.8 — Dimensões: `origem.produto`, `origem.loja` e marcos dos produtos → `dw.dim_*`**

| Origem | Destino | Transformação |
|---|---|---|
| `produto.produto_id` | `dim_produto.produto_id` (chave natural) | chave substituta `produto_key` gerada uma vez e mantida (SCD tipo 1) |
| `produto.estacao` | `estacao`, `tipo_estacao`, `ano_estacao` | decomposição do código (por exemplo, SS19 → SS, 2019) |
| `produto.categoria`, `cor`, `tecido` | `categoria_key`, `cor_key`, `tecido_key` | junção com `dim_atributo`; produtos sem atributos → membros especiais −1 (Q07) |
| `produto.atributos_conhecidos` | `atributos_conhecidos` | sem alteração |
| 1.ª reposição e 1.ª compra conhecidas à data | `data_lancamento_ref`, `origem_data_lancamento` | 1.ª reposição + 7 dias; se não houver reposição, data da 1.ª compra (C2) |
| `produto.caminho_imagem` | — | não carregado (D9) |
| valores distintos de categoria, cor e tecido | `dim_atributo` (`tipo`, `valor`, `termo_pesquisa`, `termo_ambiguo`) | um membro por valor; termo de pesquisa correspondente; 8 termos ambíguos sinalizados |
| `loja.loja_id` | `dim_loja.loja_id` | chave substituta gerada e mantida |
| — (calendário gerado) | `dim_data` | 2015-01-01 a 2022-12-31: dia, semana ISO, mês, feriados italianos, saldos, período COVID-19 |
| — (catálogo do projeto) | `dim_modelo` | catálogo dos modelos de previsão (Capítulo 7) |

À data de referência, 5 346 produtos têm a data de lançamento definida pela primeira reposição e 231 pela primeira compra.

**Tabela 6.9 — Google Trends: `vis2_gtrends_data.csv` → `dw.fact_interesse_pesquisa`** (grão: atributo × semana)

| Origem | Destino | Transformação |
|---|---|---|
| coluna `date` | `data_key` | segunda-feira de início da semana; a extração recusa datas que não sejam segundas-feiras e semanas repetidas |
| nome de cada uma das 96 colunas de termos | `atributo_key` | conversão de largo para longo; junção com `dim_atributo.termo_pesquisa` |
| valor da célula | `indice_interesse` | sem alteração se estiver em [0, 100]; −1, vazio ou fora do intervalo → `NULL` (Q09); **0 mantém-se** |
| valor da célula | `valor_em_falta` | indicador de Q09 |
| série completa já carregada | `dim_atributo.tem_serie_gt`, `qualidade_gt` | `em_falta` / `esparsa` (> 50% de zeros, Q10) / `valida` |

## 6.4 Qualidade de dados e quarentena

### Regras

As regras de qualidade foram definidas a partir da análise exploratória e estão registadas num catálogo no DW (`ctl.regra_qualidade`). Cada regra tem uma de três ações:
- **sinalizar**: a linha entra no facto com um indicador;
- **corrigir**: a linha entra corrigida de forma determinística;
- **rejeitar**: a linha não entra no facto.

Em todos os casos, o problema fica registado na quarentena. Nenhum dado é apagado nem alterado na origem.

O Anexo C reproduz o texto exato do catálogo `ctl.regra_qualidade` e as contagens por regra.

**Tabela 6.10 — Regras de qualidade e resultados à data de referência 2020-02-24**

| Regra | Fonte | Problema | Ação | Tratamento | Problemas na quarentena |
|---|---|---|---|---|---|
| Q01 | relatório | unidades semanais negativas (origem não confirmável; possivelmente devoluções ou acertos) | sinalizar | mantém o valor líquido; `unidades_reportadas_validas` = 0 | 3 381 semanas |
| Q02 | descontos | desconto em falta ou fora de [0, 1) | sinalizar | `NULL` + indicador | 1 |
| Q03 | talões | linha duplicada exata | rejeitar | fica a primeira ocorrência | 1 (`linha_id` 2502313) |
| Q04 | reposições | chave produto × loja × semana repetida | corrigir | soma das quantidades (1 + 8 = 9) | 1 |
| Q05 | talões | clientes com volume anómalo | sinalizar | indicador `cliente_anomalo` (55 909 linhas) | 3 clientes |
| Q06 | talões, reposições | data posterior ao período de análise | sinalizar | indicador `fora_periodo` | 0 (ainda não disponíveis à data) |
| Q07 | produtos | produto sem atributos | sinalizar | membros especiais −1 em `dim_atributo` | 222 produtos |
| Q08 | todas | chave sem correspondência nas dimensões | rejeitar | fica fora do facto (junção) | 0 |
| Q09 | Google Trends | série indisponível (−1) | sinalizar | `NULL` + `valor_em_falta` | 3 termos (660 semanas) |
| Q10 | Google Trends | série esparsa (> 50% de zeros) | sinalizar | `qualidade_gt = esparsa` | 6 termos |

Algumas notas sobre as regras:
- **Q01:** com a série completa (até 2022-03-07) são 3 386 semanas. As 5 restantes pertencem a semanas que ainda não tinham terminado em 2020-02-24.
- **Q06:** com a carga completa, abrange 33 477 linhas de talão e 10 087 linhas de reposição. Estas linhas ficam no DW, sinalizadas, e são excluídas dos modelos.
- **Q03:** o duplicado é detetado dentro da janela extraída. Duas linhas exatamente iguais têm a mesma `data_hora` e, por isso, caem na mesma janela.

### Quarentena com identidade estável

Na Fase 2, a quarentena guardava um registo por problema e por execução. Os 222 produtos sem atributos repetiam-se em cada carga. Na Fase 3 a estrutura foi revista (decisão I29) e passou a ter duas tabelas:
- **`ctl.quarentena`**: um registo por **(regra, fonte, chave)**, garantido por um índice único. Guarda o registo original da primeira deteção, a execução que o detetou primeiro e a última execução que o voltou a ver. Guarda também o estado de resolução.
- **`ctl.quarentena_detecao`**: uma linha por problema e por execução que o detetou, com o detalhe dessa deteção.

Quando uma regra afeta muitas linhas (Q05, Q06), o indicador fica em cada linha do facto e a quarentena guarda um registo agregado, por cliente ou por semana. Assim, a quarentena fica legível, e cada problema pode ser acompanhado ao longo das cargas sem duplicações.

## 6.5 Integração da fonte externa: Google Trends

O ficheiro `vis2_gtrends_data.csv` é a fonte de natureza distinta exigida pelo enunciado. Distingue-se das fontes internas pela origem (fornecedor externo), pelo canal (ficheiro e não base de dados), pelo grão (termo × semana) e pela semântica (índice relativo de 0 a 100, normalizado por série). Não se distingue pela estrutura: também é um ficheiro estruturado, o que é assumido na análise crítica.

O ficheiro é lido diretamente pelo ETL e não passa por `visuelle_origem`. Por isso, a integração tem controlos próprios, que substituem os que a base de origem garante às fontes internas (Tabela 6.11).

**Tabela 6.11 — Controlos da integração do Google Trends**

| Controlo | Implementação | Objetivo |
|---|---|---|
| Integridade | SHA-256 dos bytes lidos comparado com o manifesto do projeto; se for diferente, a carga falha e nada é carregado nem copiado | garantir que o ficheiro é o esperado |
| Leitura única | o ficheiro é lido uma vez para memória; o *hash* e a conversão usam os mesmos bytes | evitar que o ficheiro mude entre a verificação e a leitura |
| Aterragem datada | cópia `data/landing/gtrends/vis2_gtrends_data_<AAAAMMDD>_<sha16>.csv`, criada só se esse conteúdo ainda não tiver cópia | guardar o conteúdo recebido; o original nunca é alterado (I41) |
| Registo do ficheiro | `ctl.ficheiro_externo`: uma linha por conteúdo (SHA-256, tamanho, semanas, termos, datas, caminho da cópia, execução) | rastreabilidade |
| Valor original preservado | `raw.gtrends_interesse` guarda o valor como no CSV, incluindo −1 | linhagem e reprocessamento |
| Ausência ≠ zero | −1 → `NULL` (Q09); 0 mantém-se como interesse residual | não confundir falta de dado com interesse nulo |
| Qualidade das séries | `qualidade_gt` e Q10 recalculados só quando chegam semanas novas | descrever as séries com a informação disponível à data |

A cópia de aterragem é feita **antes** da transação do DW. Se a carga falhar depois disso, a cópia fica no disco sem registo em `ctl.ficheiro_externo`. Isto não tem efeitos práticos: a cópia é idêntica ao conteúdo verificado e só existe uma por conteúdo. Na repetição da carga, a cópia é reutilizada e registada.

À data de referência, o facto tem 21 120 linhas (220 semanas × 96 termos): 660 valores em falta, que correspondem a 3 termos sem série, e 1 243 zeros. Todos os valores coincidem com o CSV, linha a linha (6.8). O ficheiro termina em 2019-12-16. Depois dessa data, o índice está indisponível.

A integração **não afirma que o índice antecipa a procura**. O índice é relativo a cada série: não é comparável entre termos nem é uma medida de vendas. A sua utilidade foi avaliada nos Capítulos 7 e 8, e o ganho preditivo não foi demonstrado.

## 6.6 Fluxos de cada carga (BPMN 2.0)

As Figuras 6.2 a 6.4 descrevem as cargas em **BPMN 2.0**. Cada diagrama é um ficheiro `.bpmn` (XML normalizado pela OMG), que pode ser aberto e editado no bpmn.io ou no Camunda Modeler. As imagens foram produzidas com o renderizador de referência bpmn-js, e não desenhadas à mão. Os diagramas foram construídos a partir do código de `src/main_etl.py`, passo a passo, e refletem o comportamento final, incluindo a retoma da carga inicial (I75). Os três ficheiros foram validados: XML bem formado, leitura sem avisos pelo bpmn-moddle (o modelo BPMN do bpmn.io) e 0 problemas nas regras recomendadas do bpmnlint (fluxos sem pontas soltas e elementos com nome).

**Tabela 6.12 — Elementos BPMN usados**

| Elemento BPMN | Uso nos diagramas |
|---|---|
| *Pool* e raias (*lanes*) | o processo ETL de cada etapa; raia do orquestrador e raia da carga |
| Evento de início e evento de fim | pedido de carga; carga concluída ou recusada |
| *Gateway* exclusivo | modo compatível? SHA-256 igual ao manifesto? chegaram semanas novas? |
| Subprocesso de transação (contorno duplo) | a transação no DW: tudo o que está dentro é confirmado ou desfeito em conjunto |
| Subprocesso multi-instância sequencial (marcador ≡) | uma instância por fonte interna, por ordem: talões, reposições, relatório |
| Atividade de chamada (*call activity*, contorno grosso) | a carga das dimensões, chamada no início de `factos_internos` (Fig. 6.4) |
| Evento intermédio de erro na fronteira + evento de fim de erro | exceção dentro da transação → registo da falha → fim com erro |
| *Data store* e *data object* | `visuelle_origem` (só leitura), `visuelle_dw`, `ctl`, ficheiro CSV e cópia de aterragem |
| Anotações | regras próprias de cada fonte e efeitos do *rollback* |

As três fontes internas seguem exatamente a mesma sequência de passos no código (a mesma função `carregar_fonte`). Por isso, são representadas num único processo multi-instância, com as diferenças identificadas numa anotação, em vez de três diagramas quase iguais. As dimensões e o Google Trends têm fluxos diferentes e têm diagramas próprios.


::: {.figura}
![](../figuras/fig6_2_bpmn_fonte_interna.png)

**Figura 6.2 — Carga das fontes internas: talões, reposições e relatório**. O orquestrador verifica o modo para as três fontes; se for incompatível, a carga termina sem escrita. Caso contrário, chama a carga das dimensões e executa o subprocesso multi-instância, uma vez por fonte. Em cada instância:
:::

- a execução é registada numa transação própria (`ctl`);
- a transação no DW executa os oito passos, do bloqueio ao avanço do watermark;
- um erro desfaz a transação, regista a falha e interrompe a etapa.

A anotação identifica as diferenças entre fontes:
- talões: Q03, Q05, Q06 e cliente 0;
- reposições: semana ISO, Q04 e Q06;
- relatório: junção de vendas, descontos e preço, Q01 e Q02.


::: {.figura}
![](../figuras/fig6_3_bpmn_google_trends.png)

**Figura 6.3 — Carga do Google Trends**. Fora da transação: leitura única do ficheiro, verificação do SHA-256 (com fim de erro se não coincidir), cópia de aterragem e conversão de largo para longo. Dentro da transação: registo do ficheiro, janela, Q09, quarentena, facto e, só se chegaram semanas novas, recálculo da qualidade das séries e Q10.
:::



::: {.figura}
![](../figuras/fig6_4_bpmn_dimensoes.png)

**Figura 6.4 — Carga das dimensões**. Extração dos produtos, lojas e marcos de lançamento disponíveis à data, transformação (incluindo o calendário e o catálogo de modelos), versões novas em `raw`, `stg`, as cinco dimensões e Q07, numa só transação.
:::


O Anexo D reproduz as Figuras 6.2 a 6.4 em página inteira.

**Opções de modelação.** A base de dados não é representada como participante (*pool*) separado, porque não troca mensagens com o ETL: é acedida como *data store*. A arquitetura técnica (módulos e camadas) está na Figura 6.1, que não é BPMN.

## 6.7 Idempotência, transações e tratamento de falhas

### Idempotência

Correr a mesma carga duas vezes à mesma data de referência deixa **os dados de negócio iguais**: factos, dimensões (chaves e atributos), `raw`, watermarks e quarentena. Trata-se de idempotência lógica. Alguns **metadados técnicos** mudam necessariamente, porque cada execução fica registada: há uma linha nova em `ctl.execucao` e a coluna `atualizado_em` de `dim_produto` recebe a data da nova escrita. Quatro mecanismos asseguram este comportamento:
- **Factos:** `INSERT … ON CONFLICT (chave de grão) DO UPDATE … WHERE (medidas) IS DISTINCT FROM (novas medidas)`. Uma linha já existente só é reescrita se algum valor mudar, e a linhagem (`execucao_id`) só é atualizada nesse caso.
- **Dimensões:** `INSERT … ON CONFLICT (chave natural) DO UPDATE`, com chaves substitutas estáveis (SCD tipo 1). Aqui a escrita não é condicional: uma reexecução reescreve os mesmos valores. As chaves e os atributos ficam iguais; só muda a coluna técnica `atualizado_em`.
- **`raw`:** como a janela começa no watermark, uma reexecução não extrai linhas novas, e os dados estáticos só são gravados quando mudam (I31).
- **Quarentena:** a identidade (regra, fonte, chave) impede duplicações. Uma reexecução sem dados novos não gera deteções.

Os testes de idempotência, um para as fontes internas e outro para o Google Trends, são os únicos da integração que correm o ETL no DW principal. Confirmam que factos, `raw`, watermarks, quarentena e linhagem dos factos ficam iguais, com 0 linhas de factos inseridas ou alteradas. Não comparam `ctl.execucao` nem `atualizado_em`, que mudam por definição.

### Transações e watermark

Cada fonte é carregada numa **única transação** no DW, que inclui `raw`, `stg`, quarentena, facto e watermark. O watermark é lido com `FOR UPDATE` e avançado na mesma transação. Por isso, **só avança se os dados tiverem sido escritos**, e nunca recua. Um bloqueio consultivo por fonte (`pg_advisory_xact_lock`) impede duas cargas simultâneas da mesma fonte.

O registo da execução (`ctl.execucao`) é feito numa **transação separada**. Assim, a execução fica registada com o estado `falha` mesmo quando a transação da carga é desfeita.

### Recusas e falhas

A Tabela 6.13 resume o comportamento em cada situação.

**Tabela 6.13 — Comportamento perante recusas e falhas**

| Situação | Comportamento | Estado do DW depois | Recuperação |
|---|---|---|---|
| Modo incompatível (2.ª carga inicial, incremental sem inicial) ou referência a recuar | carga recusada antes de qualquer escrita; código de saída 2 | inalterado; nem `ctl.execucao` regista | corrigir o comando |
| Erro durante a carga de uma fonte (por exemplo, base indisponível ou incoerência detetada numa transformação) | *rollback* de `raw`, `stg`, quarentena, facto e watermark; execução marcada `falha`; erro em `ctl.erro` | a fonte fica como estava antes da carga | repetir o mesmo comando: carrega o mesmo lote |
| Erro numa fonte, numa carga **incremental**, depois de outras já carregadas | as fontes anteriores ficam confirmadas; a fonte em erro é desfeita; as seguintes não são processadas | coerente por fonte, com datas de referência diferentes entre fontes | repetir a etapa em modo `incremental` à mesma data: as fontes já carregadas não recebem dados novos e as restantes completam-se (verificado) |
| Erro numa fonte, numa carga **inicial**, depois de outras já carregadas | igual à linha anterior | algumas fontes têm watermark e outras não | repetir a etapa em modo `inicial` à mesma data: as fontes concluídas são ignoradas e as restantes são carregadas (I75, ver abaixo) |
| Ficheiro do Google Trends alterado (SHA-256 diferente do manifesto) | a carga para antes da transação do DW: execução marcada `falha` e erro em `ctl.erro`; nada carregado nem copiado; código de saída 2 | inalterado, exceto o registo da execução | repor o ficheiro correto ou rever o manifesto |

A atomicidade é, portanto, **por fonte, e não por etapa**. Esta escolha (I32) segue a PL04 (Universidade do Minho, 2026b): cada fonte tem o seu watermark e pode ser recuperada de forma independente. A desvantagem é que, depois de uma falha a meio da etapa, as fontes podem ficar temporariamente em datas de referência diferentes até à repetição. Isso fica visível em `ctl.watermark`.

O teste de falha simulada provoca um erro depois de o facto ter sido escrito, numa carga incremental de uma só fonte. Confirma o *rollback*, o registo da falha e que a repetição carrega o mesmo lote.

### Retoma de uma carga inicial interrompida

Na revisão deste capítulo verificou-se que, na versão inicial do ETL, uma carga inicial interrompida a meio não tinha recuperação. A validação do modo exigia que as três fontes estivessem no mesmo estado. Com uma falha nas reposições (a 2.ª fonte), os talões ficavam carregados e as outras duas fontes vazias. A partir daí, o modo `inicial` era recusado porque os talões já tinham carga, e o modo `incremental` também, porque as reposições ainda não tinham. A falha foi reproduzida numa base temporária. Não afetava o DW principal, porque as três fontes estavam carregadas e nenhuma execução tinha terminado em falha.

A correção (I75) alterou apenas a validação do modo e o ciclo que percorre as fontes em `src/main_etl.py`. A transação por fonte, os watermarks e a carga de cada fonte não mudaram. Repetir o comando `--modo inicial` com a mesma data de referência tem agora este comportamento:
- as fontes que já concluíram a carga inicial a essa data são **ignoradas**: não são reprocessadas e o facto, a linhagem, `raw` e o watermark não mudam;
- as fontes sem watermark e com o facto vazio são carregadas normalmente, cada uma na sua transação.

Continuam a ser recusadas, sem qualquer escrita:
- uma nova carga inicial sobre uma etapa já concluída;
- uma fonte com dados no facto e sem watermark;
- uma fonte carregada com outra data de referência.

Uma carga inicial nova, sem nenhuma fonte carregada, funciona como antes.

**Tabela 6.14 — Testes da recuperação de cargas interrompidas** (bases temporárias, ambiente de desenvolvimento)

| Teste | Cenário | Resultado |
|---|---|---|
| Retoma da carga inicial | falha nas reposições durante a carga inicial a 2017-04-03; `incremental` recusado; repetição em modo `inicial` | etapa concluída; talões não reprocessados (facto, linhagem, `raw`, watermark, execuções e deteções iguais); resultado igual ao de uma carga inicial sem falhas (linhas, unidades, chaves, indicadores, watermarks, `raw`, quarentena); nada futuro; nova carga inicial recusada |
| Estados inconsistentes | retoma com outra data (mais tarde e mais cedo); fonte com dados sem watermark; factos sem nenhum watermark; modo desconhecido | todos recusados; DW sem alterações |
| Retoma de uma carga incremental | falha nas reposições numa carga incremental; repetição em modo `incremental` | igual a uma carga única à mesma data; nada futuro |

O teste de falha simulada já existente (erro depois de escrito o facto, numa só fonte) continua a confirmar o *rollback*, o registo da falha e a repetição do mesmo lote.

### Desempenho da carga inicial

Na carga inicial, o carregador retira as chaves estrangeiras e os índices secundários do facto e recria-os no fim da mesma transação (`carga_em_massa`, I34). Se algo falhar, o *rollback* repõe também a estrutura. No ambiente de desenvolvimento, a carga inicial das fontes internas passou de cerca de 4,5 min para 1 min 40 s. Uma carga incremental semanal demora poucos segundos.

## 6.8 Reconciliação origem → DW

A correção da integração foi verificada em três níveis: testes de aceitação de cada fase, testes de equivalência incremental e uma auditoria técnica interna (Fase 8), com scripts de reconciliação próprios que só usam a configuração e a ligação às bases e não reutilizam o código do ETL (`docs/auditoria/a1` a `a3`).

### Reconciliação à data de referência

**Tabela 6.15 — Reconciliação origem → DW à data de referência 2020-02-24**

| Fonte | Origem disponível à data | DW | Diferença explicada |
|---|---|---|---|
| Talões: linhas / unidades | 3 150 685 / 3 198 408 | 3 150 684 / 3 198 407 | 1 duplicado exato rejeitado (Q03) |
| Talões, linha a linha (produto, loja, cliente, data e hora, unidades, `data_key`) | — | 0 diferenças; 0 linhas só no DW | — |
| Relatório: linhas / unidades / válidas / negativas | 1 280 416 / 1 598 651 / 1 602 091 / 3 381 | iguais | — |
| Descontos e preços | valores da origem | iguais, valor a valor | 1 desconto em falta (Q02) |
| Reposições: linhas / chaves / unidades | 939 679 / — / 4 906 496 | — / 939 678 / 4 906 496 | 2 linhas somadas numa chave (Q04) |
| Produtos / lojas | 5 577 / 129 | 5 577 / 129 | 222 sem atributos (Q07) |
| Google Trends: valores | 21 120 (660 = −1; 1 243 zeros) | 21 120 (660 `NULL`; 1 243 zeros) | −1 → `NULL` (Q09) |

**Nas verificações feitas não ficaram perdas nem duplicações por explicar.** Todas as diferenças encontradas correspondem a uma regra de qualidade documentada.

A auditoria confirmou também a etapa anterior, CSV → `visuelle_origem`: o SHA-256 dos cinco ficheiros coincide com o manifesto, e as contagens, somas e chaves coincidem com os CSV (por exemplo, 3 184 162 linhas e 3 232 399 unidades nos talões, com 0 diferenças por produto × loja × dia). Foi ainda verificado que nenhum facto posterior à data de referência entrou no DW (0 talões com data ≥ 2020-02-24; 0 semanas com `semana + 7 > ref`) e que nenhuma execução do DW do grupo terminou em falha.

### Equivalência incremental

Uma carga incremental só está correta se produzir o mesmo resultado que uma carga única. A Tabela 6.16 resume os testes que o verificam.

**Tabela 6.16 — Testes de equivalência e reconciliação total**

| Teste | Cenário | Resultado |
|---|---|---|
| Equivalência, fontes internas (rápido) | inicial + 10 incrementais, incluindo uma referência a meio da semana = carga única até 2017-06-05 | igual; nada futuro em cada passo |
| Equivalência, Google Trends | inicial + 13 incrementais (incluindo 2019-12-22 e 2019-12-23) = carga única a 2020-02-24 | igual |
| Equivalência completa (`completo`) | inicial + 18 incrementais até 2022-03-07, passando por 2020-02-24 = carga única até 2022-03-07 | igual |
| Reconciliação total (`completo`) | carga única até 2022-03-07 comparada com toda a origem | talões 3 232 399 − 1 unidades; reposições 4 943 230; relatório 1 599 100; Q01 = 3 386; Q05 = 55 909 linhas; Q06 = 33 477 talões e 10 087 linhas de reposição |

Os testes que fazem cargas novas, provocam falhas, testam recusas ou comparam cargas incrementais com cargas únicas correm em bases temporárias no servidor do DW, criadas e apagadas pelos próprios testes. Nenhum teste da integração escreve na origem. Só os 2 testes `lento` da Fase 1 apagam e recriam a origem do ambiente em que correm; não foram executados no computador do grupo (Capítulo 8). Na integração, as exceções às bases temporárias são os testes de idempotência (6.7): repetem a carga das fontes internas e do Google Trends no DW principal, à mesma data de referência. Confirmam que os dados de negócio não mudam e deixam apenas metadados técnicos: novas linhas em `ctl.execucao` e a data de `dim_produto.atualizado_em`. No computador do grupo:
- antes da instalação do Metabase, a bateria rápida de testes das Fases 0 a 6 terminou com 195 aprovados e 2 ignorados;
- na validação final da Fase 7, depois das correções da auditoria, `verificar_fase7` passou 12/12 verificações e os 32 testes específicos da Fase 7 foram aprovados.

Os testes `completo` foram executados no ambiente de desenvolvimento (5/5), por serem demorados.

Depois da correção I75, a bateria rápida foi repetida no ambiente de desenvolvimento: 198 testes aprovados (os 195 anteriores e os 3 novos) e 2 ignorados. A única falha é o teste dos contentores Docker, que não existem nesse ambiente. Os testes `completo` voltaram a passar (5/5). No computador do grupo, com o Docker e o Metabase ligados, a bateria rápida completa terminou com 201 testes aprovados, nenhum ignorado, nenhuma falha e 7 excluídos (os marcados `lento` e `completo`). Inclui os três testes de retoma.

### Limitações da integração

- A carga incremental é simulada: não trata alterações, eliminações nem registos atrasados na origem (6.2).
- A atomicidade é por fonte e não por etapa (6.7). Depois de uma falha a meio da etapa, as fontes ficam temporariamente em estados diferentes, até a etapa ser repetida no mesmo modo e à mesma data.
- Todas as fontes são estruturadas. A heterogeneidade está na origem, no canal, no grão e na semântica, não no formato.
- A camada `raw` guarda uma cópia de cada incremento (cerca de 680 MB). É um custo de armazenamento aceite em troca da linhagem e da possibilidade de reprocessar (I31).
- O ficheiro do Google Trends tem uma única versão, por isso a integração de versões sucessivas do ficheiro (novo conteúdo com novo SHA-256) não foi exercitada com dados reais. Os testes cobrem apenas a recusa de um ficheiro alterado.



# 7. Sistema de Visualização e Análise de Dados


Este capítulo descreve como o sistema transforma os dados integrados no DW (Capítulos 5 e 6) em informação de apoio à decisão. Trata de três tarefas analíticas e da sua publicação:
- indicadores de tendência por categoria, cor e tecido (7.1);
- deteção precoce de produtos promissores aos 14 dias de vida (7.2);
- previsão da procura por categoria, cor e tecido a 1, 4 e 8 semanas (7.3).

Seguem-se a prevenção de fuga de informação (7.4), a avaliação dos modelos (7.5), o resultado da hipótese do Google Trends (7.6) e os seis dashboards do Metabase (7.7). A arquitetura analítica é apresentada antes, numa secção introdutória.

Todos os resultados vêm do DW à data de referência 2020-02-24 e do código em `src/analise/` e `src/metabase/`. Na auditoria interna da Fase 8, os indicadores e as métricas foram recalculados com scripts próprios (`a1`–`a6`), independentes da lógica de implementação das fases, mas escritos e executados pela mesma equipa, com apoio de IA. O script `a7` é uma verificação posterior, feita na revisão deste capítulo, que acrescenta um teste anti-fuga ao período-alvo (7.4). O código não é reproduzido: os ficheiros são indicados para consulta.

**Três avisos atravessam o capítulo:**
1. **As origens de 2019 não são validação independente.** Os sinais, a janela D+14 e o conjunto de modelos foram escolhidos na análise exploratória com essas mesmas origens. Os ganhos de 2019 mostram consistência com a análise exploratória, não desempenho garantido fora da amostra (7.5).
2. **A precisão de ordenação (0,53) e a precisão dos alertas (37,5%) são métricas diferentes**, calculadas sobre conjuntos diferentes (7.5).
3. **O Google Trends não demonstrou utilidade preditiva** e só é apresentado de forma descritiva (7.6).

## Arquitetura analítica

A Figura 7.1 mostra o fluxo. A análise lê apenas os factos do DW e escreve em dois sítios:
- **esquema `ml`**: tabelas de trabalho regeneráveis (painel, variáveis, tabelas de avaliação);
- **esquema `dw`**: os factos analíticos publicados, `fact_tendencia_atributo` e `fact_previsao`, que o Metabase lê.


::: {.figura}
![](../figuras/fig7_1_fluxo_analitico.png)

**Figura 7.1 — Fluxo analítico**
:::


A análise é orquestrada por `src/main_analise.py`, com as etapas `tendencias`, `deteccao`, `sensibilidade` e `previsao`. Segue o mesmo padrão de controlo do ETL:
- cada etapa corre numa transação e fica registada em `ctl.execucao`;
- o watermark `analise.<etapa>` guarda a data de referência;
- a etapa é recusada se as fontes não estiverem carregadas até essa data, se a referência recuar, ou, na previsão, se os indicadores não tiverem sido calculados à mesma data;
- os modelos são determinísticos (`random_state = 0`) e os factos só são reescritos quando um valor muda, por isso repetir uma etapa não altera os resultados.

**Fonte das unidades.** Todos os indicadores, variáveis e alvos usam apenas os **talões de clientes fidelizados** (`dw.fact_compra`), sem os três clientes anómalos (Q05). O relatório de vendas não é lido em nenhum passo analítico, porque cobre só um subconjunto selecionado de pares (C1) e as duas fontes nunca se somam (Capítulo 5). Por isso, os resultados descrevem a procura dos clientes com cartão de fidelização e não as vendas totais da empresa.

## 7.1 Indicadores de tendência por atributo

### Denominador: pares ativos

Somar talões por atributo misturaria a procura com o tamanho do sortido: uma cor com mais produtos em loja vende mais sem estar "em tendência". Para separar os dois efeitos, o sistema constrói um painel **par produto × loja × semana** (`ml.painel_par_semana`, 4 521 954 linhas à data de referência). Um par está **ativo** nas 12 semanas a partir da segunda-feira seguinte à sua 1.ª reposição (decisão I51). O painel guarda as unidades dos talões de cada semana ativa, incluindo as semanas sem vendas, e serve de denominador das intensidades.

Esta janela é uma aproximação. Cobre cerca de 70% das unidades dos talões; o restante corresponde a vendas tardias ou a pares nunca repostos, que continuam em `fact_compra`. A sensibilidade a outras definições (desfasamento de 0, 7 ou 14 dias; 8, 12 ou 16 semanas) foi testada: a correlação da intensidade com a definição base é sempre ≥ 0,84 e ≥ 0,95 com 12 semanas. A definição foi fixada antes deste teste e não foi escolhida por ele.

### Indicadores

O facto `dw.fact_tendencia_atributo` tem uma linha por **atributo × semana**. A linha da semana *s* só usa informação disponível no fim dessa semana (Tabela 7.1).

**Tabela 7.1 — Indicadores de tendência**

| Indicador | Definição | Requisito do enunciado |
|---|---|---|
| Intensidade | unidades dos talões dos pares ativos ÷ pares ativos; só calculada com ≥ 30 pares (cobertura suficiente) | nível de procura comparável ao longo do tempo |
| Crescimento homólogo | log((*iₛ* + 0,05) / (*iₛ₋₅₂* + 0,05)); é também o resíduo do sazonal ingénuo | crescimento |
| Momentum a 14 dias | log(talões dos últimos 14 dias ÷ média de pares ativos nessas 2 semanas + 0,05), menos o mesmo valor um ano antes | crescimento de curto prazo |
| Aceleração a 7 dias | momentum a 7 dias menos o da semana anterior | aceleração |
| *z*-score robusto | (resíduo − mediana) / (1,4826 × MAD) das 52 semanas anteriores (mínimo 26) | situações extraordinárias |
| Alerta | \|*z*\| ≥ 3 → queda ou subida anómala | situações extraordinárias |
| Interesse homólogo no Google Trends | média de 4 semanas do índice menos a do ano anterior | **só descritivo** (7.6) |

**Limitação do momentum (I72).** O numerador do momentum inclui os talões de **todos** os pares do atributo, também os que já saíram da janela ativa, enquanto o denominador só conta os pares ativos. Não é, portanto, uma intensidade "por par ativo" em sentido estrito. Esta é a definição da análise exploratória, que foi mantida para não alterar resultados já validados. Como a comparação é homóloga, o efeito anula-se em parte. A auditoria da Fase 8 (B1) corrigiu a descrição na documentação e no dashboard 1; os cálculos não mudaram.

### Resultados

**Tabela 7.2 — Indicadores à data de referência 2020-02-24**

| | Categorias | Cores | Tecidos | Total |
|---|---|---|---|---|
| Linhas (atributo × semana, 2016-12-05 a 2020-02-17) | 4 282 | 1 655 | 7 748 | 13 685 |
| Com intensidade (≥ 30 pares) | 3 576 | 1 603 | 5 064 | 10 243 |
| Alertas de queda / subida | 36 / 31 | 25 / 15 | 54 / 31 | 115 / 77 |

**Início das séries.** Cada indicador precisa de histórico, por isso as séries começam em datas diferentes:
- a intensidade existe desde 2016-12-05;
- o crescimento homólogo precisa da mesma semana do ano anterior e começa em 2017-12-04;
- o *z*-score precisa de pelo menos 26 resíduos anteriores e começa em **2018-06-04**;
- o primeiro alerta é de **2018-06-11**.

Há alertas em 192 das 3 775 semanas com *z*-score (5,1%): 53 de 1 116 em 2018 (4,7%), 121 de 2 357 em 2019 (5,1%) e 18 de 302 nas semanas de 2020 até fevereiro (6,0%). Estas percentagens descrevem o que foi observado. Não foram comparadas com uma taxa teórica, porque a distribuição dos resíduos não foi modelada.

**Situação extraordinária de referência.** Para verificar se o indicador reage a uma rutura real, carregou-se uma base temporária até 2020-04-27, que inclui o início da pandemia de COVID-19 em Itália. Na semana do confinamento (2020-03-09), as 8 cores avaliadas e 8 de 13 categorias ficaram em queda anómala, com *z* médio das cores de −9,9; não houve nenhum alerta de subida nesse período. Este teste não faz parte do DW principal, que se mantém a 2020-02-24 (I58).

## 7.2 Deteção precoce por produto (D+14)

### Problema e esquema

O objetivo é identificar, aos **14 dias de vida** de um produto, os que vão ter mais procura nas semanas seguintes.

**Tabela 7.3 — Esquema da deteção precoce**

| Elemento | Definição |
|---|---|
| Lançamento | 1.ª reposição + 7 dias (sem reposições: dia da 1.ª compra), igual a `dim_produto.data_lancamento_ref` (C2, I52) |
| Origem da previsão | lançamento + 14 dias |
| Alvo | unidades dos talões de D+14 a D+83 (70 dias, todas as lojas) |
| Variáveis | atributos; mês; lojas abastecidas e stock reposto; talões de D1–7 e D8–14; lojas com venda; aceleração; venda por loja e sobre o stock; Google Trends dos 3 atributos (só M1 e M3) |
| Controlo | `data_max_informacao` < origem, garantido por `CHECK` na tabela |
| Excluído (C1) | preço, `release_date`, descontos e pertença ao relatório de vendas, que só existem para o subconjunto selecionado |

**Tabela 7.4 — Modelos de deteção precoce** (HistGradientBoosting, alvo em `log1p`, 300 iterações, taxa 0,05)

| Código | Modelo | Variáveis |
|---|---|---|
| `P_INGENUO_CAT` | ingénuo | média da categoria |
| `P_M0` | M0 | só informação do lançamento |
| `P_M1_GT` | M1 | M0 + Google Trends |
| `P_M2_TALOES` | M2 | M0 + talões dos primeiros 14 dias |
| `P_M3_TALOES_GT` | M3 | M2 + Google Trends |

**Origem móvel.** Em cada corte trimestral de 2019 (janeiro, abril, julho e outubro):
- o treino usa só produtos cujo alvo já terminou antes do corte;
- o teste usa os produtos lançados nos três meses seguintes: 537, 524, 486 e 338 produtos com alvo conhecido, mais 2 lançados em dezembro de 2019 cujo alvo termina depois de 2020-02-23 (1 887 no total);
- a codificação dos atributos e o limiar do alerta usam apenas o treino.

### Resultados

**Tabela 7.5 — Deteção precoce: médias dos 4 cortes de 2019** (5 modelos × 1 887 produtos = 9 435 previsões em `dw.fact_previsao`)

| Modelo | WAPE ↓ | Spearman ↑ | Precisão top-10% (ordenação) ↑ |
|---|---|---|---|
| Ingénuo (média da categoria) | 0,602 | 0,191 | 0,182 |
| M0 — lançamento | 0,482 | 0,564 | 0,394 |
| M1 — + Google Trends | 0,466 | 0,550 | 0,355 |
| **M2 — + talões D1–14** | **0,412** | **0,657** | **0,530** |
| M3 — + talões + Google Trends | 0,417 | 0,654 | 0,504 |

- **Os talões dos primeiros 14 dias são o sinal útil.** O M2 melhora o M0 nas três métricas e em todos os 4 cortes: a WAPE desce 15% (0,482 → 0,412), a correlação de Spearman passa de 0,56 para 0,66 e a precisão no top-10% de 0,39 para 0,53.
- **O Google Trends não acrescenta de forma consistente:** o M1 melhora a WAPE do M0, mas piora a ordenação; o M3 é pior do que o M2 em média nas três métricas (7.6).
- Todos os modelos superam o ingénuo da categoria.

Face à análise exploratória, o M0 perdeu um pouco (WAPE 0,449 → 0,482), sobretudo por já não usar o preço, e o M2 ficou próximo (0,396 → 0,412). Mudaram a data de lançamento, o universo de produtos e a disponibilidade do Google Trends (só semanas terminadas), mas a conclusão manteve-se.

### Alertas

O sistema emite um alerta `aceleracao_forte` quando a previsão de um produto é pelo menos o **percentil 90 das previsões do treino**. Este limiar é conhecido no momento da previsão, ao contrário do top-10% da coorte de teste. No M2 houve 334 alertas (17,7% dos 1 887 produtos avaliados): esses produtos venderam em média 725 unidades no período-alvo, contra 275 nos restantes.

O dataset não tem lançamentos depois de dezembro de 2019. O corte de 2020-01-01 está implementado, mas fica vazio, por isso **não há alertas "atuais"** a mostrar.

## 7.3 Previsão da procura por categoria, cor e tecido

### Esquema

**Tabela 7.6 — Esquema da previsão por atributo**

| Elemento | Definição |
|---|---|
| Alvo | y = log(intensidade + 0,05) da semana-alvo |
| Origem *t* | segunda-feira; a última semana observada começou em *t* − 7 |
| Horizontes | *h* = 1, 4 e 8: a semana-alvo começa em *t* + 7*h* (ver a convenção abaixo) |
| Origens | todas as segundas-feiras de 2019-01-07 até à última com o alvo terminado antes de 2020-02-24 |
| Termos | os que têm intensidade em mais de 50% das semanas anteriores a 2019 e série do Google Trends antes de 2019: 22 categorias, 10 cores e 23 tecidos (22 com previsões) |
| Períodos reportados | **"2019"** (origens da análise exploratória) e **"2019-12-23 a 2020-02"** (posteriores, amostra pequena) |

A seleção de termos foi fixada antes do período de teste e é igual para todos os modelos. A análise exploratória aplicava a mesma regra a todo o período; foi corrigida para não usar informação futura.

**Convenção dos horizontes.** Na origem *t* (segunda-feira), a última semana observada é [*t* − 7, *t* − 1]. A semana em curso, [*t*, *t* + 6], **não é prevista**: o horizonte *h* = 1 corresponde à semana seguinte, [*t* + 7, *t* + 13]. Assim, *h* conta as semanas a partir da semana em curso, e a semana-alvo é a (*h* + 1)-ésima depois da última observada. É a convenção da análise exploratória (testes 2b e 4), que o DW reproduz exatamente (Fase 6, §8). O ETS segue a mesma convenção e prevê *h* + 1 passos à frente da última semana observada.

**Tabela 7.7 — Exemplo: origem 2019-06-03** (categoria *culottes*, sazonal ingénuo)

| *h* | Última semana observada | Semana-alvo | Distância entre inícios |
|---|---|---|---|
| 1 | 2019-05-27 a 06-02 | 2019-06-10 a 06-16 | 14 dias |
| 4 | 2019-05-27 a 06-02 | 2019-07-01 a 07-07 | 35 dias |
| 8 | 2019-05-27 a 06-02 | 2019-07-29 a 08-04 | 63 dias |

Esta convenção foi verificada em `dw.fact_previsao` (31/10/2026). Nas 47 446 previsões por atributo:
- a semana-alvo começa sempre exatamente 7*h* dias depois da origem;
- todas as origens são segundas-feiras;
- o valor real é sempre o log da intensidade dessa semana (0 diferenças).

Não há desfasamento face à definição. A diferença está só na leitura: «1 semana» significa a semana a seguir à semana em curso, e não a semana que começa na própria origem.

**Tabela 7.8 — Modelos de previsão por atributo**

| Código | Modelo | Treino |
|---|---|---|
| `A_B0_PURO` | sazonal ingénuo: ŷ = y[*t* + *h* − 52] | sem parâmetros (referência) |
| `A_B0_CONST` | sazonal ingénuo + constante | OLS de y − B0 |
| `A_MOMENTUM` | B0 + a + b · momentum a 14 dias | OLS |
| `A_MOMENTUM_ACEL` | + c · aceleração a 7 dias | OLS |
| `A_GT` | B0 + a + b · interesse homólogo no Google Trends | OLS |
| `A_MOMENTUM_GT` | momentum + Google Trends | OLS |
| `A_ETS` | Holt-Winters aditivo, sazonalidade 52, sem tendência | sobre a própria série, reajustado em cada origem |

**Pormenores dos modelos:**
- **Regressões:** treino em janela expansiva, reajustado no início de cada mês, só com pares origem-alvo cujo alvo já terminou. Os sinais são os da semana *t* − 7, padronizados com o desvio-padrão das origens anteriores a 2019.
- **Modelos com Google Trends:** não fazem previsão quando não há índice na origem (depois de 2019-12-16); o valor em falta não é imputado.
- **ETS:** só se aplica quando as últimas 104 semanas observadas são contíguas, o que acontece em cerca de metade das linhas de categoria e cor e em 30% das de tecido.

As previsões ficam em `dw.fact_previsao` ao nível atributo (`produto_key = −2`). É o mesmo facto das previsões por produto, mas os dois níveis nunca aparecem na mesma consulta (C3).

### Resultados

A comparação válida é **emparelhada**: cada modelo é comparado com o sazonal ingénuo nas mesmas linhas. O ganho é 1 − MAE do modelo ÷ MAE do sazonal ingénuo, com um intervalo de confiança a 95% obtido por *bootstrap* em blocos de 4 semanas de origens (400 réplicas). A Figura 7.2 e a Tabela 7.9 resumem os modelos principais.


::: {.figura}
![](../figuras/fig7_2_ganhos_previsao_atributo.png)

**Figura 7.2 — Ganho de MAE face ao sazonal ingénuo, origens de 2019**. Os horizontes seguem a convenção acima (*h* = 1 é a semana a seguir à semana em curso). Pontos: estimativa; barras: IC 95%. Acima de 0, o modelo é melhor do que o sazonal ingénuo.
:::


**Tabela 7.9 — Ganho de MAE face ao sazonal ingénuo, origens de 2019 (IC 95%)**

| Tipo | Modelo | h = 1 | h = 4 | h = 8 |
|---|---|---|---|---|
| Categoria | Momentum | **+0,121 [+0,065; +0,171]** | **+0,055 [+0,023; +0,089]** | **+0,031 [+0,005; +0,054]** |
| | Google Trends | −0,016 [−0,028; −0,005] | −0,018 [−0,028; −0,007] | +0,002 [−0,005; +0,010] |
| | ETS | +0,076 [−0,050; +0,183] | −0,097 [−0,211; +0,027] | −0,130 [−0,270; +0,020] |
| Cor | Momentum | **+0,060 [+0,026; +0,089]** | +0,007 [−0,014; +0,026] | −0,002 [−0,011; +0,009] |
| | Google Trends | −0,033 [−0,067; −0,009] | −0,050 [−0,078; −0,023] | −0,016 [−0,034; +0,003] |
| | ETS | +0,108 [−0,024; +0,204] | −0,039 [−0,186; +0,089] | −0,151 [−0,295; +0,004] |
| Tecido | Momentum | +0,052 [−0,002; +0,099] | −0,006 [−0,036; +0,022] | −0,019 [−0,034; −0,003] |
| | Google Trends | −0,041 [−0,074; −0,018] | −0,047 [−0,074; −0,022] | −0,034 [−0,057; −0,012] |
| | ETS | +0,111 [−0,042; +0,210] | −0,129 [−0,348; +0,051] | −0,218 [−0,521; +0,019] |

**Leitura dos resultados de 2019:**
1. **O momentum dos talões melhora o sazonal ingénuo a 1 semana** nos três tipos (categoria +12%, cor +6%, tecido +5%; no tecido o intervalo toca o 0). Na categoria, o ganho mantém-se, menor, a 4 e 8 semanas; na cor e no tecido desaparece a 4 semanas.
2. **A aceleração acrescenta pouco** ao momentum (no máximo 0,6 pontos), dentro do ruído.
3. **O ETS é pior a 4 e 8 semanas em todos os tipos.** A 1 semana a estimativa é positiva, mas os intervalos incluem o 0 e o modelo só se aplica a parte dos termos.
4. **O sazonal ingénuo com constante nunca melhora o puro:** a constante estimada no passado não se transfere para o ano seguinte.
5. **O Google Trends piora o sazonal ingénuo** (7.6).
6. **O erro relativo cresce com o horizonte.** A 8 semanas, fora da categoria, nenhum modelo supera de forma clara o sazonal ingénuo.

**Período posterior (2019-12-23 a 2020-02).** É o único período fora da análise exploratória: 8 origens a *h* = 1, 5 a *h* = 4 e 1 a *h* = 8, com semanas de Natal e saldos. Aqui o momentum é **pior** do que o sazonal ingénuo a 1 e 4 semanas nos três tipos (Tabela 7.10). A amostra é demasiado pequena para refutar o resultado de 2019, mas também não o confirma. Os intervalos de confiança deste período não têm significado (1 ou 2 blocos de *bootstrap*).

**Tabela 7.10 — Ganho de MAE do momentum face ao sazonal ingénuo, origens de 2019-12-23 a 2020-02**

| Tipo | h = 1 | h = 4 | h = 8 (1 origem) |
|---|---|---|---|
| Categoria | −0,077 | −0,080 | +0,119 |
| Cor | −0,093 | −0,073 | +0,022 |
| Tecido | −0,211 | −0,106 | −0,008 |

**Conclusão:** o ganho do momentum a curto prazo está demonstrado **apenas** nas origens de 2019, que não são uma validação independente.

## 7.4 Prevenção de fuga de informação

Um modelo de previsão só é útil se, no momento da previsão, usar apenas o que já era conhecido. A regra C1 aplica-se em todas as etapas (Tabela 7.11). Os testes de **perturbação com dados reais** alteram os dados posteriores a uma data e confirmam que nenhum indicador, variável ou previsão calculado nessa data muda. Os **valores reais** (alvos) podem mudar quando se alteram as vendas do período-alvo, e isso é legítimo: são precisamente o que se quer prever. O que os testes excluem é que uma variável ou uma previsão use essas vendas antes de estarem disponíveis.

**Tabela 7.11 — Regras anti-fuga e como foram testadas**

| Componente | Regra | Teste |
|---|---|---|
| Painel | só semanas terminadas (`semana + 7 ≤ ref`); talões anteriores à referência | nenhuma semana futura; semanas consecutivas desde a 1.ª reposição + 7 |
| Indicadores | a semana *s* usa talões < *s* + 7; pares e Google Trends de semanas ≤ *s*; *z*-score só com semanas anteriores | alterar as unidades semanais, os talões diários e o Google Trends a partir de 2019-01-07 não muda nenhuma das mais de 3 000 linhas de semanas terminadas até essa data; as linhas posteriores mudam |
| Variáveis D+14 | talões < origem; reposições e Google Trends de semanas terminadas antes da origem; `data_max_informacao` < origem (`CHECK`) | `data_max_informacao` < origem nos 5 577 produtos. Com dados reais, alterar as reposições de semanas ainda não terminadas na origem e os talões posteriores ao período-alvo não muda nenhuma variável nem o alvo. Verificação adicional (31/10/2026, só de leitura): alterar os talões **dentro** do período-alvo (1 479 072 linhas) muda o alvo de 5 463 produtos e não muda nenhuma variável |
| Modelos por produto | treino só com alvos terminados antes do corte; codificação e limiar só do treino | mudar o valor real dos produtos cujo alvo ainda não terminou no corte não muda nenhuma previsão nem nenhum alerta desse corte |
| Previsão por atributo | sinais da semana *t* − 7; B0 = valor da mesma semana um ano antes da semana-alvo; regressões só com alvos terminados; ETS só com semanas < *t* | alterar intensidade, momentum, aceleração e Google Trends das semanas a partir de 2019-06-03 não muda nenhum dos mais de 10 000 valores previstos com origem até essa data (os valores reais dessas semanas mudam, mas não entram na comparação); as previsões posteriores mudam. Mudar o valor real dos alvos ainda não terminados no corte não muda as previsões das regressões desse mês; mudar as semanas a partir da origem não muda a previsão do ETS nessa origem |
| Seleção de termos e padronização | só semanas anteriores a 2019 | apagar o período de teste não muda os termos selecionados |
| Variáveis proibidas | sem preço, `release_date`, descontos, pertença ao relatório nem `qualidade_gt` | colunas ausentes de `ml.variaveis_produto_d14` |

A auditoria da Fase 8 confirmou estas regras no código e nos dados. Por exemplo, verificou que a semana −52 usada pelo sazonal ingénuo é sempre anterior à origem.

Nos testes e na auditoria não foi encontrada fuga de informação nos dados nem nos modelos. O risco que fica é **metodológico**: algumas escolhas foram feitas a olhar para o mesmo período de avaliação (7.5, Tabela 7.14).

## 7.5 Avaliação dos modelos

Os resultados completos das tabelas `ml.avaliacao_deteccao` (40 linhas) e `ml.comparacao_atributo` (126 linhas) estão no Anexo G.

### Métricas

**Tabela 7.12 — Métricas de avaliação**

| Métrica | Definição | Nível |
|---|---|---|
| MAE | média de \|ŷ − y\|, na escala logarítmica (erro relativo) | atributo |
| Ganho face ao sazonal ingénuo | 1 − MAE / MAE do sazonal ingénuo **nas mesmas linhas**, com IC 95% por *bootstrap* em blocos | atributo |
| MASE (Hyndman & Koehler, 2006) | MAE ÷ erro médio do sazonal ingénuo nas semanas anteriores à origem; abaixo de 1, melhor do que o sazonal ingénuo dentro da amostra | atributo |
| WAPE | Σ\|ŷ − y\| / Σy, na escala das unidades ou da intensidade | produto e atributo |
| Viés | (Σŷ − Σy) / Σy | atributo |
| Spearman | correlação de ordens entre previsto e observado, por corte | produto |
| Precisão top-10% (ordenação) | dos 10% de produtos com maior previsão na coorte, fração que ficou nos 10% com mais vendas reais | produto |
| Precisão dos alertas | dos produtos com alerta (limiar do treino), fração que ficou no top-10% real | produto |

As métricas estão na vista `dw.vw_avaliacao_modelo`, calculada em SQL sobre `fact_previsao` e separada por nível. Um teste confirma que dá os mesmos valores que o Python (diferença ≤ 10⁻⁹). Os intervalos de confiança ficam em `ml.comparacao_atributo`, porque o *bootstrap* não se calcula em SQL. A auditoria recalculou as métricas de forma independente (diferença ≤ 4,4 × 10⁻¹⁶).

**Porquê a comparação emparelhada.** O ETS e os modelos com Google Trends só produzem previsões numa parte das linhas. Comparar os MAE da vista entre modelos misturaria amostras diferentes. Por isso, cada modelo é comparado com o sazonal ingénuo nas suas próprias linhas.

**Referência no sazonal ingénuo (B0).** No período de 2019 (Tabela 7.13), o MASE é inferior a 1 em todos os tipos: o sazonal ingénuo de 2019 errou menos do que o seu erro médio histórico. O viés positivo indica que, em média, a intensidade de 2019 foi mais baixa do que a de 2018 nas mesmas semanas.

**Tabela 7.13 — Sazonal ingénuo puro, origens de 2019 (h = 1 / 4 / 8)**

| Tipo | MAE (log) | MASE | WAPE | Viés |
|---|---|---|---|---|
| Categoria | 0,424 / 0,420 / 0,426 | 0,90 / 0,90 / 0,92 | 0,455 / 0,448 / 0,448 | +0,13 / +0,11 / +0,10 |
| Cor | 0,285 / 0,284 / 0,289 | 0,87 / 0,87 / 0,90 | 0,301 / 0,297 / 0,300 | +0,05 / +0,04 / +0,04 |
| Tecido | 0,418 / 0,420 / 0,425 | 0,96 / 0,98 / 0,99 | 0,418 / 0,420 / 0,424 | +0,08 / +0,09 / +0,09 |

### Validade da avaliação

**Tabela 7.14 — O que não é validação independente**

| Escolha | Como foi feita | Consequência |
|---|---|---|
| Sinais (momentum, aceleração), referência e conjunto de modelos | análise exploratória **com as mesmas origens de 2019** | os ganhos de 2019 são otimistas |
| Janela D+14 da deteção por produto | escolhida depois de ver, nos mesmos cortes, que 7 dias não davam ganho | as métricas por produto herdam esta limitação |
| Inicialização do ETS | comparada nos dados de 2019 antes de ser fixada | ambas as variantes perdem a 4 e 8 semanas, por isso a conclusão negativa não depende da escolha |
| Data de lançamento (+7 dias) | fixada por disponibilidade da informação; a alternativa +0 dias foi avaliada nos mesmos cortes, como sensibilidade | a escolha não se baseou no desempenho (I52) |
| Escala log, ε = 0,05, ≥ 30 pares, par ativo | definidos *a priori* | sem escolha pelo teste |

O dataset não tem um ano completo posterior a 2019 que permita uma validação independente. As únicas origens fora da análise exploratória (2019-12-23 a 2020-02) são poucas e foram desfavoráveis ao momentum. A deteção por produto tem só 4 cortes trimestrais e não tem intervalos de confiança.

### Precisão de ordenação (0,53) e precisão dos alertas (37,5%)

Os dois números aparecem lado a lado no dashboard 2 e medem coisas diferentes (auditoria da Fase 8, §2.8). Para o M2:

**Tabela 7.15 — Duas métricas de precisão do M2**

| | Precisão top-10% (ordenação): **0,530** | Precisão dos alertas: **37,5%** |
|---|---|---|
| Pergunta | Dos 10% de produtos com maior previsão **na coorte de teste**, quantos ficaram nos 10% com mais vendas reais? | Dos produtos **com alerta**, quantos ficaram nos 10% com mais vendas reais? |
| Produtos marcados | sempre 10% de cada coorte (190 no total) | previsão ≥ percentil 90 **das previsões do treino**: 334 alertas (333 com valor real), 17,7% dos produtos |
| Conhecido no momento da previsão? | **Não**: exige as previsões de toda a coorte (avaliação *a posteriori*) | **Sim**: é o alerta que pode ser emitido aos 14 dias |
| Agregação | média dos 4 cortes | proporção global dos alertas |
| Por corte | 0,444 / 0,642 / 0,592 / 0,441 | 0,386 / 0,315 / 0,574 / 0,320 |
| Para que serve | avaliar a capacidade do modelo de ordenar produtos | medir o desempenho do alerta operacional |

O alerta acerta menos porque o limiar vem do treino e as coortes de 2019 venderam mais do que o histórico. Por isso, marca entre 11% e 28% dos produtos de cada corte, em vez de 10%. Mais produtos marcados descem a precisão, mas sobem a cobertura: os alertas apanham **65,8%** dos produtos que ficaram no top-10% real (125 de 190). Ao acaso, a precisão seria de 10%. As duas métricas superam claramente esse valor, mas não são intercambiáveis. No relatório e nos dashboards, a precisão dos alertas aparece sempre ao lado da percentagem de produtos sinalizados e da cobertura.

## 7.6 Google Trends: hipótese testada e resultado negativo

**Hipótese.** O interesse de pesquisa por uma categoria, cor ou tecido antecipa a procura desse atributo.

**Como foi testada.** O Google Trends entrou como variável:
- na deteção precoce (M1 e M3), com o nível e a variação homóloga dos três atributos do produto, só de semanas terminadas;
- na previsão por atributo (`A_GT` e `A_MOMENTUM_GT`), com o interesse homólogo da semana *t* − 7.

As variantes foram avaliadas com as mesmas regras e nas mesmas linhas que os outros modelos.

**Resultado.**

**Tabela 7.16 — Efeito do Google Trends**

| Tarefa | Comparação | Resultado |
|---|---|---|
| Deteção precoce | M1 vs M0 | WAPE melhor (0,466 vs 0,482); Spearman e top-10% piores |
| Deteção precoce | M3 vs M2 | pior em média nas três métricas |
| Previsão por atributo | Google Trends vs sazonal ingénuo | pior em 8 dos 9 casos; em 7, o IC exclui o 0 |
| Previsão por atributo | momentum + Google Trends vs momentum | ganho máximo de 0,001; piora a cor a 4 e 8 semanas |

**Conclusão: o Google Trends não demonstrou utilidade preditiva** neste conjunto de dados, o que confirma a análise exploratória (testes placebo com efeito nulo). Há várias razões possíveis, que não foi possível separar:
- o índice é relativo a cada termo e não mede volume;
- a região e a data da recolha são desconhecidas;
- alguns termos são ambíguos;
- a série termina em 2019-12-16.

O índice mantém-se no sistema **só como informação descritiva**: o dashboard 5 mostra-o ao lado da procura, com a indicação explícita de que a utilidade preditiva não foi demonstrada.

## 7.7 Visualização: Metabase e dashboards

### Arquitetura e segurança

Os dashboards usam o Metabase v0.58.38, executado no mesmo Docker Compose que as bases de dados. Os metadados do próprio Metabase ficam na base `metabase_app`, no servidor do DW, e o Metabase lê o DW com o papel **`metabase_leitura`** (Tabela 7.17).

**Tabela 7.17 — Segurança do acesso do Metabase**

| Aspeto | Configuração |
|---|---|
| Papel | sem superutilizador, sem criação de bases nem papéis; sessão só de leitura; limite de 120 s por consulta |
| Acesso | `SELECT` em 14 objetos do esquema `dw`: 4 dimensões, 3 factos analíticos, `vw_avaliacao_modelo` e 6 vistas próprias |
| Sem acesso | linhas de talão (`fact_compra`), relatório e reposições ao nível do par, lojas, esquemas `raw`, `stg`, `ml` e `ctl` |
| Vistas para os dashboards (`11_vistas_bi.sql`) | totais semanais de talões e de relatório **em vistas separadas**; comparação de modelos com rótulo de validade; qualidade e cargas só agregadas |
| Aplicação (correções da auditoria) | partilha pública desligada; utilizadores que não são administradores só veem os dashboards (sem SQL nem descargas); portas publicadas só em `127.0.0.1` |

Os testes confirmam 13 tentativas recusadas (ler tabelas proibidas; `INSERT`, `UPDATE`, `DELETE` e `CREATE`), mesmo forçando uma transação de escrita.

**Dashboards como código.** As 43 consultas estão em `database/queries/01–06_*.sql` e a disposição em `src/metabase/dashboards.py`. O script `src/metabase/provisionar.py` cria ou atualiza os dashboards pela API do Metabase, de forma idempotente. Assim, os dashboards recriam-se num ambiente novo e podem ser testados fora do Metabase.

### Os seis dashboards

Há um dashboard por requisito de suporte à decisão (RSD), como no projeto NextByte. Os requisitos e os perfis são descritos no Capítulo 4.

**Tabela 7.18 — Dashboards**

| # | Requisito | Perfis principais | Conteúdo | Cartões |
|---|---|---|---|---|
| 1 | **RSD1** — acompanhar a procura por categoria, cor e tecido e detetar subidas ou quedas anómalas | direção, gestor de categoria | intensidade semanal, crescimento homólogo e momentum, situação de cada atributo, semanas anómalas | 8 |
| 2 | **RSD2** — identificar aos 14 dias os produtos promissores | gestor de categoria, planeamento e reposição | produtos avaliados e em alerta, % sinalizados, precisão dos alertas, cobertura, métricas de ordenação por corte, lista de alertas | 10 |
| 3 | **RSD3** — comparar previsões e valores observados | planeamento, cientista de dados | nível atributo (MAE do modelo e do sazonal ingénuo, séries por horizonte) e, em secção separada, nível produto | 6 |
| 4 | **RSD4** — escolher modelos com base na avaliação | cientista de dados, direção | ganhos com IC, MASE, tabela emparelhada com conclusão, métricas por produto, quadro "exploratório vs DW" | 5 |
| 5 | **RSD5** — comparar procura e interesse de pesquisa (**descritivo**) | marketing | qualidade da série, intensidade e Google Trends em eixos separados, talões e relatório em gráficos separados | 5 |
| 6 | **RSD6** — confiar nos dados | engenheiro de dados, analista BI | data de referência, quarentena por regra, qualidade das séries, cargas, watermarks, limitações dos dados | 9 |

Cada dashboard começa por um texto que explica para que serve e os avisos que lhe dizem respeito:
- dashboard 2: a avaliação de 2019 não é independente e não há alertas atuais;
- dashboard 3: os níveis produto e atributo não são comparáveis;
- dashboard 4: as origens de 2019 não são validação independente;
- dashboard 5: a utilidade preditiva do Google Trends não foi demonstrada;
- dashboard 6: o quadro de limitações dos dados.

Os dashboards não mostram valores em euros, preços, lojas, mapas nem imagens de produtos: o dataset não tem preços absolutos nem atributos de loja, e as imagens ficaram fora do âmbito (D9).

**Distinções sempre visíveis (Tabela 7.19).** Um teste verifica cada uma.

**Tabela 7.19 — Distinções garantidas nos dashboards**

| Distinção | Como aparece | Verificação |
|---|---|---|
| Talões vs relatório de vendas | vistas, cartões e gráficos separados | nenhuma consulta lê as duas fontes |
| Previsão por produto vs por atributo | filtros e secções diferentes | toda a consulta a `fact_previsao` filtra o nível |
| Horizontes 1, 4 e 8 semanas | filtro explícito e séries por horizonte | valores por omissão nos filtros obrigatórios |
| Resultados exploratórios vs validados no DW | quadro "exploratório vs DW" e coluna de validade | textos com os avisos obrigatórios |
| Precisão dos alertas vs precisão de ordenação | cartões com nomes distintos, % sinalizados e cobertura | cada uma igual à sua definição |

### Os dashboards no Metabase

As Figuras 7.3 a 7.8 mostram os seis dashboards no Metabase do grupo (31/10/2026), com o DW à data de referência 2020-02-24 e os filtros nos valores por omissão. Estão representados os 43 cartões (8 + 10 + 6 + 5 + 5 + 9). As tabelas longas mostram só as primeiras linhas, porque no Metabase têm deslocamento próprio.


::: {.figura}
![](../figuras/fig7_3_dashboard1_tendencias.png)

**Figura 7.3 — Dashboard 1: tendências por categoria, cor e tecido**. Filtro *Tipo* = categoria. Intensidade semanal dos 6 atributos com mais unidades, crescimento homólogo e momentum, situação de cada atributo na última semana e semanas com alerta.
:::



::: {.figura}
![](../figuras/fig7_4_dashboard2_deteccao.png)

**Figura 7.4 — Dashboard 2: deteção precoce e alertas**. Modelo M2. Mostra lado a lado a percentagem de produtos sinalizados (17,7%), a precisão dos alertas (37,5%) e a cobertura (65,8%), e a tabela por corte com a precisão de ordenação.
:::



::: {.figura}
![](../figuras/fig7_5_dashboard3_previsoes.png)

**Figura 7.5 — Dashboard 3: previsões e valores observados**. Nível atributo (categoria *long dress*, momentum, *h* = 1) e, em secção separada, nível produto (M2). Na tabela de detalhe, a semana-alvo começa 7 dias depois da origem, de acordo com a convenção da secção 7.3.
:::



::: {.figura}
![](../figuras/fig7_6_dashboard4_avaliacao.png)

**Figura 7.6 — Dashboard 4: avaliação e comparação dos modelos**. Categoria, origens de 2019. Inclui o aviso de validade, o quadro "exploratório vs DW", os ganhos com IC e as métricas da deteção por produto.
:::



::: {.figura}
![](../figuras/fig7_7_dashboard5_google_trends.png)

**Figura 7.7 — Dashboard 5: procura e Google Trends (descritivo)**. Categoria *long dress*. Aviso de que a utilidade preditiva não foi demonstrada; talões e relatório em gráficos separados.
:::



::: {.figura}
![](../figuras/fig7_8_dashboard6_qualidade.png)

**Figura 7.8 — Dashboard 6: qualidade dos dados e quarentena**. Data de referência, quarentena por regra, qualidade das séries do Google Trends, estado das cargas, watermarks e limitações dos dados.
:::


**Como foram obtidas.** O painel do browser da aplicação só captura cerca de 800 px de largura. Por isso, cada dashboard foi desenhado com 1 560 px de largura e capturado em partes de 780 × 1 100 px, à escala 1:1, que depois foram juntas. No gráfico de linhas do dashboard 3, a metade direita foi desenhada 8 px abaixo da esquerda; essa zona foi realinhada na junção. Não foi alterado nenhum valor.

Há duas limitações de apresentação visíveis nas capturas. Os gráficos de barras horizontais agrupam as últimas categorias em "Outros", um ponto cosmético já registado na auditoria (B4). O gráfico de intensidade e Google Trends do dashboard 5 usa dois eixos verticais, porque as duas séries têm escalas diferentes (unidades por par e índice de 0 a 100); o título indica-o.

### Verificação

- Os 43 cartões executam no Metabase do grupo e todos devolvem dados.
- `verificar_fase7` passou 12/12 verificações e os 32 testes da Fase 7 foram aprovados (31/10/2026).
- Os testes de consistência confirmam que os valores dos dashboards são iguais aos do DW: alertas (77 subidas, 115 quedas), produtos e métricas por modelo, tabela de avaliação, totais de talões e de relatório, quarentena, cargas e watermarks.
- Na auditoria, o DW do grupo, consultado através do Metabase, ficou igual ao de desenvolvimento. As únicas diferenças são as do ETS, na 3.ª casa decimal, por diferenças de otimização entre Windows e Linux.

## 7.8 Limitações da análise

- **Validação de 2019 não independente** e período posterior pequeno e desfavorável ao momentum (7.3, 7.5).
- **Só clientes fidelizados:** as tendências e previsões descrevem a procura dos clientes com cartão, não as vendas totais.
- **Par ativo e data de lançamento aproximados** (I51, I52), com sensibilidade testada.
- **Pouco histórico:** só 2019 tem um ano anterior completo; o *z*-score só existe a partir de junho de 2018; o ETS só se aplica a termos com 2 anos contíguos.
- **Intervalos de confiança aproximados:** o *bootstrap* por blocos não capta toda a dependência entre termos; a deteção por produto não tem intervalos.
- **Momentum** com numerador e denominador de universos diferentes (I72).
- **Sem alertas atuais:** não há lançamentos depois de dezembro de 2019, e o DW termina em 2020-02-24.
- **Google Trends** relativo, de origem incerta e terminado em 2019-12-16.



# 8. Construção, Validação, Documentação e Justificação das Ferramentas


Este capítulo descreve como o sistema foi construído, com que ferramentas e porquê, como foi testado e validado e como está documentado. Não repete o desenho do sistema (Capítulos 5 a 7).

O capítulo distingue três estados:
- **implementado e validado:** existe no código e foi verificado por testes executados, com resultados registados;
- **implementado, com validação parcial:** existe no código, mas parte da verificação ainda não foi executada no computador do grupo;
- **por validar:** previsto, mas ainda não executado. É o caso da recriação do Metabase e dos dashboards num ambiente isolado (8.6).

## 8.1 Construção por fases e estrutura do repositório

### Construção por fases

O sistema foi construído em oito fases (0 a 7), cada uma com testes de aceitação próprios. Uma fase só foi dada como concluída depois de os seus testes passarem no computador do grupo e de o grupo a aprovar. A Fase 8 (auditoria, documentação e relatório) está em curso. O planeamento e o cronograma estão no Capítulo 3.

As decisões tomadas durante a construção ficaram registadas em `docs/decisoes.md`:
- 10 decisões de arquitetura (D1–D10), aprovadas antes da implementação;
- 3 cuidados metodológicos (C1–C3), entre eles as regras contra a fuga de informação (C1);
- 75 decisões de implementação (I1–I75), datadas e justificadas.

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa. O papel dessas ferramentas e o do grupo estão descritos no Capítulo 3 (3.2).

### Estrutura do repositório

O inventário dos ficheiros de código, com função e dimensão, está no Anexo I.

**Tabela 8.1 — Estrutura do repositório**

| Pasta | Conteúdo |
|---|---|
| `docker/` | `docker-compose.yml`: dois PostgreSQL 16 (origem e DW) e o Metabase |
| `database/sources/` | esquema e índices da base de origem |
| `database/dw/` | 11 ficheiros SQL numerados (`01_esquemas` a `11_vistas_bi`), aplicados por ordem |
| `database/queries/` | 6 ficheiros SQL, um por dashboard (RSD), com as 43 consultas que dão origem aos 43 cartões do Metabase |
| `src/bootstrap/` | criação da origem, do DW e da configuração do Metabase |
| `src/etl/` | extratores, transformações, validações de qualidade e carregador |
| `src/analise/` | painel, indicadores, variáveis, deteção precoce, previsão e avaliação |
| `src/metabase/` | especificação dos 6 dashboards (cartões, filtros, textos) e provisionamento por API |
| `src/utils/` | ligação às bases, controlo de execuções, quarentena, integridade dos CSV e verificações só de leitura (`verificar_fase4` a `verificar_fase7`) |
| `src/main_etl.py`, `src/main_analise.py` | pontos de entrada do ETL e da análise, por etapa e data de referência |
| `tests/` | 12 ficheiros de testes de aceitação, por fase |
| `notebooks/analise_exploratoria/` | scripts e resultados da análise exploratória anterior à implementação |
| `docs/` | documentação por fase, decisões, registo de progresso, auditoria e relatório |
| `modelos/` | reservada; os modelos são retreinados em cada execução e não são guardados (RM9) |

Os CSV originais ficam fora do repositório, numa pasta própria, e nunca são alterados. A sua integridade é verificada por um manifesto SHA-256 (RC3).

## 8.2 Justificação das ferramentas

As ferramentas foram escolhidas na decisão D3, antes da implementação, com dois critérios: usar os componentes mínimos necessários e manter continuidade com as aulas práticas da UC. Não foi feita uma comparação formal com alternativas. As justificações abaixo são as razões dessa escolha e o que a implementação confirmou.

**Tabela 8.2 — Ferramentas e justificação**

| Ferramenta | Uso | Justificação | Limitação observada |
|---|---|---|---|
| **PostgreSQL 16** (PostgreSQL Global Development Group, s.d.-b) | base de origem e *data warehouse*, em dois servidores separados | base relacional usada nas aulas práticas; suporta transações, chaves e `CHECK`, `INSERT … ON CONFLICT` (cargas idempotentes), bloqueios consultivos (uma carga de cada vez por fonte) e esquemas para separar as camadas; o volume (cerca de 1,8 GB no DW) cabe num único servidor | o desempenho só foi observado com o volume do Visuelle 2.0; volumes muito maiores exigiriam reavaliar o desempenho e a arquitetura (por exemplo, particionamento ou réplicas de leitura), não necessariamente substituir a tecnologia (Capítulo 9) |
| **Python** com **pandas** (McKinney, 2010), **NumPy** e **SciPy** | ETL, indicadores e variáveis | linguagem usada nas aulas e na análise exploratória; o pandas trata bem a passagem de formato largo para longo e as agregações semanais | o tratamento é feito em memória; adequado ao volume atual |
| **SQLAlchemy** e **psycopg2** | ligação às bases | controlo explícito das transações (uma por fonte) e cópia em massa para a carga | — |
| **scikit-learn** (Pedregosa et al., 2011) | modelos de deteção precoce por produto (`HistGradientBoostingRegressor`) | implementação madura de *gradient boosting*; `random_state` fixo para resultados reprodutíveis | — |
| **NumPy** (mínimos quadrados) | regressões com momentum da previsão por atributo | modelos pequenos, com poucas variáveis, sem necessidade de uma biblioteca adicional | — |
| **statsmodels** (Seabold & Perktold, 2010) | alisamento exponencial (ETS) | implementação de referência de modelos de séries temporais | o ETS difere na 3.ª casa decimal entre Windows e Linux (documentado; sem efeito nas conclusões) |
| **Metabase** (edição *open source*, v0.58.38; Metabase, s.d.-a) | 6 dashboards, um por RSD | usado no projeto de referência do ano anterior; liga-se diretamente ao PostgreSQL; tem uma API que permite criar os dashboards por código e controlar permissões | algumas opções de visualização não tiveram efeito na v0.58 (gráficos de barras com "Outros", B4); os metadados ficam no servidor do DW (RM8) |
| **Docker Compose** (Docker Inc., s.d.-a) | arranque das duas bases e do Metabase no computador do grupo | versões fixas das imagens e configuração num só ficheiro (I4). O computador do grupo (Windows, Docker Desktop) e o ambiente de desenvolvimento (Linux) são ambientes distintos, com o mesmo código, as mesmas versões principais (PostgreSQL 16, Python 3.14) e configurações comparáveis | exige Docker Desktop no Windows (condições de licença no Capítulo 2) |
| **pytest** | testes de aceitação | marcadores para separar testes rápidos, lentos, completos, de Docker e de Metabase (8.3); bases temporárias criadas e apagadas pelos testes | a bateria rápida demora cerca de 20 minutos no computador do grupo |

Foram excluídos de propósito (D3): bases não relacionais, processamento distribuído, filas de mensagens e orquestradores dedicados. Nenhuma das fontes o exigia. O agendamento fica como proposta para produção (RO7).

## 8.3 Estratégia de testes

### Tipos de testes

**Tabela 8.3 — Tipos de testes e o que verificam**

| Tipo | O que verifica | Exemplos |
|---|---|---|
| Estrutura | esquemas, chaves, restrições, permissões | 39 tabelas e 7 vistas no DW; chaves estrangeiras validadas; papel do Metabase com `SELECT` só nos 14 objetos autorizados |
| Reconciliação | os dados não mudam entre camadas | CSV = origem; origem = DW, com as diferenças explicadas pela quarentena |
| Qualidade | regras Q01–Q10 e quarentena | contagens de quarentena por regra; nenhuma linha apagada |
| Comportamento do ETL | idempotência, recusas, falhas e retoma | repetir uma carga não altera os dados de negócio; uma falha não deixa nenhuma fonte parcialmente aplicada; a carga inicial interrompida pode ser retomada (I75) |
| Anti-fuga (C1) | nenhuma variável usa informação posterior à data de previsão | perturbar com dados reais o período-alvo e confirmar que as variáveis não mudam (Capítulo 7) |
| Resultados | os números publicados são reproduzidos | MAE do sazonal ingénuo; M2 melhor do que M0 nas três métricas; março de 2020 sinalizado como anomalia |
| Dashboards | consultas, cartões e textos obrigatórios | todos os cartões com dados; avisos de validade presentes; acessos indevidos recusados |

### Atomicidade e idempotência

Os testes verificam duas propriedades com âmbitos precisos:
- **Atomicidade por fonte, não por etapa.** Cada fonte da etapa `factos_internos` (talões, reposições, relatório) é carregada numa transação própria, que inclui `raw`, `stg`, o facto, a quarentena e o *watermark* (I32). Se a 2.ª fonte falhar, a 1.ª já pode estar confirmada, mas a fonte que falhou fica exatamente como estava: nenhuma transação de uma fonte fica parcialmente aplicada. A retoma (I75) carrega só as fontes em falta.
- **Idempotência dos dados de negócio.** Repetir uma carga com a mesma data de referência não altera as dimensões, os factos nem a quarentena. Os metadados técnicos de execução podem mudar: cada execução fica registada no esquema `ctl` com a sua data e o seu resumo.

### Onde correm os testes

Os testes que carregam ou alteram dados correm, em regra, em **bases temporárias** no servidor do DW, criadas e apagadas pelos próprios testes. Não tocam no DW principal nem na base de origem do ambiente em que correm.

Há duas exceções:
- **Os 4 testes de idempotência** (Fases 3, 4, 5 e 6): repetem, sobre o DW principal do ambiente, a carga das fontes internas, a do Google Trends, a análise e a previsão, só para confirmar que nada muda nos dados de negócio.
- **Os 2 testes `lento`** (`test_fase1_reimportacao`): apagam e recriam a base de origem do ambiente em que correm, para verificar que a reimportação produz exatamente o mesmo resultado e que uma falha a meio deixa a base como estava. Por serem destrutivos, **não foram executados no computador do grupo**; só correram no ambiente de desenvolvimento.

### Marcadores

**Tabela 8.4 — Grupos de testes (208 no total)**

| Grupo | Nº | Quando corre |
|---|---|---|
| Rápidos (`not lento and not completo`) | 201 | em cada fase e no fim; incluem os testes de Docker e de Metabase |
| `completo` | 5 | carga de todo o histórico em bases temporárias: equivalência entre carga incremental e carga única, reconciliação total (4) e anomalia de março de 2020 (1); vários minutos |
| `lento` | 2 | apagam e recriam a base de origem; destrutivos |

**Tabela 8.5 — Testes por fase**

| Fase | Ficheiros | Testes |
|---|---|---|
| 0 — Estrutura e ambiente | `test_fase0_*` (4) | 24 |
| 1 — Base de origem | `test_fase1_origem`, `test_fase1_reimportacao` | 41 (2 lentos) |
| 2 — DW: esquemas, controlo e dimensões | `test_fase2_dw` | 34 |
| 3 — ETL dos factos internos | `test_fase3_factos` | 24 (4 `completo`) |
| 4 — Google Trends | `test_fase4_google_trends` | 23 |
| 5 — Indicadores e deteção precoce | `test_fase5_analise` | 18 (1 `completo`) |
| 6 — Previsão por atributo | `test_fase6_previsao` | 12 |
| 7 — Metabase | `test_fase7_metabase` | 32 |

Além dos testes, as Fases 4 a 7 têm verificações só de leitura sobre o DW principal de cada ambiente (`verificar_fase4` a `verificar_fase7`).

## 8.4 Validação no computador do grupo

Cada fase foi validada no computador do grupo (Windows, Docker Desktop, Python 3.14), além do ambiente de desenvolvimento. O Anexo E resume os testes e os resultados por fase e por ambiente.

**Tabela 8.6 — Validação por fase no computador do grupo**

| Fase | Resultado registado | Observações |
|---|---|---|
| 0 | 24/24 | — |
| 1 | 63 testes aprovados (24 da Fase 0 + 39 da Fase 1) | os 2 testes lentos não foram executados, por opção, para não recriar a origem |
| 2 | 97 aprovados | idem |
| 3 | 114 aprovados | testes `completo` não executados neste computador |
| 4 | `verificar_fase4` 30/30; 137 aprovados | — |
| 5 | `verificar_fase5` 18/18; 154 aprovados | — |
| 6 | `verificar_fase6` 13/13; 166 aprovados | — |
| 7 | 43 cartões com dados; `verificar_fase7` 12/12; 32 testes da Fase 7 aprovados | depois das correções da auditoria |
| Final (31/10/2026) | bateria rápida: **201 aprovados, 0 ignorados, 0 falhados**, 7 não selecionados (os `lento` e `completo`); 20 min 38 s | com Docker e Metabase ligados, depois da correção I75 |

Os números de cada fase são cumulativos: a bateria de cada fase inclui as anteriores.

**Tabela 8.7 — Estado da validação por grupo de testes**

| Grupo | Ambiente de desenvolvimento | Computador do grupo |
|---|---|---|
| Rápidos (201) | aprovados (exceto o teste dos contentores, que não existem nesse ambiente) | **201 aprovados** |
| `completo` (5) | **5 aprovados** (9 min 27 s, depois da correção I75) | não executados |
| `lento` (2) | aprovados | não executados, por opção |

Os testes `completo` e `lento` estão, por isso, validados só no ambiente de desenvolvimento. Este ambiente usa o mesmo código e os mesmos CSV (verificados por SHA-256), mas não é o computador do grupo.

## 8.5 Auditoria técnica interna

Depois da Fase 7, foi feita uma auditoria técnica global ao sistema. É uma auditoria **interna**: foi conduzida no âmbito do próprio projeto, com apoio de IA, e não por uma entidade externa. Os scripts de evidência são só de leitura e estão em `docs/auditoria/`; o relatório está em `docs/auditoria_fase8.md`.

A auditoria recalculou os resultados de forma independente do código das fases, a partir dos CSV ou dos factos de base. As evidências essenciais da auditoria e da validação de ponta a ponta estão no Anexo F:

**Tabela 8.8 — Resultados da auditoria**

| Verificação | Resultado |
|---|---|
| CSV → origem | reconciliação completa |
| Origem → DW | talões iguais linha a linha; diferenças explicadas pela quarentena |
| Indicadores | recalculados, diferença 0 |
| Métricas de previsão e de deteção | recalculadas, diferença ≤ 10⁻¹⁵ |
| Anti-fuga | confirmado no código e nos dados |
| Dashboards | iguais ao DW |
| DW do grupo vs DW de desenvolvimento | iguais, exceto o ETS na 3.ª casa decimal |

Não foi encontrado nenhum erro de dados nem de cálculo. Foram encontrados 3 problemas de gravidade média e 7 de gravidade baixa, todos de apresentação, configuração ou documentação. Os principais:
- **M1:** o dashboard 2 não distinguia a precisão dos alertas (37,5%) da precisão de ordenação (0,53);
- **M2:** a partilha pública do Metabase estava ativa;
- **M3:** faltava a ressalva de validade de 2019 no dashboard 2.

O grupo aprovou as correções de M1–M3, B1–B3, B5 e B6, que foram aplicadas e validadas no computador do grupo (Tabela 8.6, Fase 7). B4 (cosmético) e B7 ficaram como estavam.

A auditoria não cobriu a retoma de uma carga inicial interrompida a meio. Esse problema foi encontrado depois, na revisão do Capítulo 6, e corrigido com a decisão I75 e 3 testes novos.

## 8.6 Reprodutibilidade

### O que está implementado

O sistema pode ser recriado a partir de scripts, sem passos manuais na base de dados:
- **bases:** `importar_origem` cria e povoa a origem a partir dos CSV; `criar_dw` cria o DW e `criar_dw --atualizar` aplica ficheiros SQL novos sem apagar dados (RM2);
- **cargas e análise:** `main_etl` e `main_analise`, por etapa e data de referência;
- **dashboards como código:** consultas em `database/queries/`, especificação em `src/metabase/dashboards.py` e provisionamento idempotente por API (RM3);
- **modelos determinísticos:** `random_state = 0`; os modelos são retreinados em cada execução (RM6);
- **ambiente:** imagens com versão fixa no Docker Compose e dependências em `requirements.txt`.

A sequência completa de comandos está no `README.md` (secção "Utilização") e no Anexo H. A 01/11/2026, a secção "Utilização" do README foi corrigida (alteração só documental): o Metabase passou a arrancar depois de `configurar_metabase`, e os testes destrutivos ficaram separados da verificação normal. Cada fase foi construída com estes comandos, e a auditoria confirmou que o DW do grupo é igual ao de desenvolvimento.

### Dois âmbitos de reprodução

A reprodução de ponta a ponta tem dois âmbitos diferentes:
- **Cadeia de dados e análise:** origem, DW, ETL, indicadores, modelos e avaliação, a partir de bases vazias.
- **Sistema completo:** a cadeia anterior mais o Metabase e os dashboards, recriados num Metabase isolado, com a sua própria base de metadados.

Só o primeiro âmbito foi validado (Tabela 8.9).

### Validação da cadeia de dados e análise (31/10/2026)

Com autorização do grupo, a sequência do README foi executada a partir de bases vazias, com a versão final do código, os CSV originais e a referência 2020-02-24. Detalhes e evidência: `docs/validacao_e2e.md` e `docs/auditoria/e2e/`.

**Condições.** A execução foi feita no ambiente de desenvolvimento (Linux), sem ligação às bases do computador do grupo:
- foram usadas bases temporárias novas, com nomes próprios: `visuelle_origem_e2e_20261031` e `visuelle_dw_e2e_20261031`;
- antes de cada comando, um guarda confirmou o servidor, a porta e `current_database()` de todas as ligações;
- o código usado é igual ao do computador do grupo (SHA-256 dos 65 ficheiros de código, SQL e configuração);
- os CSV coincidem com o manifesto;
- as bases principais do ambiente (`visuelle_origem`, `visuelle_dw`, `metabase_app`) tinham a mesma impressão digital antes e depois.

**Execução.** Todos os passos terminaram sem erros, em cerca de 7 minutos. As verificações só de leitura deram 30/30 (Fase 4), 18/18 (Fase 5) e 13/13 (Fase 6).

**Comparação, só de leitura, com o DW de referência do ambiente de desenvolvimento** (`visuelle_dw`, construído fase a fase nesse ambiente). Esta execução não foi comparada diretamente com o DW do computador do grupo. A equivalência entre o DW de desenvolvimento e o do grupo vem de verificações anteriores: a auditoria da Fase 8 comparou contagens e somas através do Metabase do grupo (8.5).
- **origem:** as 9 tabelas são iguais em contagens e conteúdo;
- **DW:** 25 das 39 tabelas são iguais em contagens e conteúdo, incluindo as chaves: as 5 dimensões, os 6 factos, as 5 tabelas de `ml`, 6 tabelas de `raw` com os incrementos extraídos e 3 de controlo (*watermarks*, regras de qualidade e registo do ficheiro externo). A quarentena tem o mesmo conteúdo; só o identificador interno difere. As contagens, somas, indicadores, métricas e previsões coincidem;
- **ETS:** as previsões são iguais, porque as duas bases foram calculadas em Linux. A diferença na 3.ª casa decimal entre Windows e Linux, já documentada, não foi medida de novo;
- **14 tabelas diferem, todas técnicas ou de histórico:** o registo de execuções e de deteções da quarentena (o DW de referência foi construído fase a fase, com reexecuções); 4 erros de desenvolvimento já corrigidos; a forma como os ficheiros SQL foram aplicados (`criar` ou `--atualizar`); cópias repetidas de dados mestre da Fase 2, anteriores a I31; e as tabelas transitórias `stg`, esvaziadas no início de cada carga.

**Tabela 8.9 — Âmbito da reprodução de ponta a ponta**

| Componente | Reproduzido a partir de bases vazias? |
|---|---|
| Base de origem (a partir dos CSV) | **sim**, igual à origem de referência do ambiente de desenvolvimento |
| DW: estrutura, dimensões, factos, quarentena, *watermarks* | **sim**, igual ao DW de referência do ambiente de desenvolvimento nos dados de negócio |
| Indicadores, modelos, previsões e avaliação | **sim**, igual nos dados de negócio |
| Metabase e dashboards | **não**: o Metabase não foi recriado num ambiente isolado. O provisionamento está validado separadamente pelos testes da Fase 7, no computador do grupo, sobre o DW do grupo |
| Arranque por Docker Compose | **não**: as bases temporárias foram criadas diretamente no PostgreSQL |
| Execução no computador do grupo (Windows) | **não**: a reprodução foi feita no ambiente de desenvolvimento |

O relatório não afirma, por isso, que todo o sistema, incluindo a interface, foi reproduzido do zero. O requisito RM1 mantém-se **parcial** (Capítulo 4): a cadeia de dados e análise está validada, mas falta a recriação do Metabase num ambiente isolado.

## 8.7 Documentação

**Tabela 8.10 — Documentação do projeto**

| Documento | Conteúdo | Público |
|---|---|---|
| `README.md` | arquitetura, estrutura, comandos de instalação e de execução | quem instala e opera o sistema |
| `docs/fase0_ambiente.md` a `docs/fase7_metabase.md` | desenho, decisões, testes, resultados e limitações de cada fase | engenharia e ciência de dados |
| `docs/decisoes.md` | decisões D1–D10, cuidados C1–C3 e decisões de implementação I1–I75, com data e justificação | todo o grupo; base do relatório |
| `docs/plano_implementacao.md` | plano por fases e testes de aceitação | planeamento |
| `docs/registo_progresso.md` | resultados de cada fase, por ambiente, com data | acompanhamento |
| `docs/acompanhamento_projeto.xlsx` | plano de fases, testes, decisões e ficheiros | acompanhamento |
| `docs/auditoria_fase8.md` e `docs/auditoria/` | auditoria técnica interna e scripts de evidência | verificação |
| `docs/validacao_e2e.md` e `docs/auditoria/e2e/` | validação de ponta a ponta da cadeia de dados e análise | verificação |
| `notebooks/analise_exploratoria/README.md` | testes exploratórios e resultados | ciência de dados |
| textos dos dashboards | validade e limitações junto dos resultados (RC9) | utilizadores de negócio |

A documentação também foi corrigida quando se afastava do código. Por exemplo, a auditoria marcou como substituída a proposta técnica inicial (B6) e corrigiu a descrição do momentum (B1, I72).

## 8.8 Síntese

**Tabela 8.11 — Estado da construção e da validação**

| Aspeto | Estado |
|---|---|
| Construção por fases, com testes de aceitação | implementado e validado |
| Bateria rápida (201 testes) no computador do grupo | validada (31/10/2026) |
| Testes `completo` e `lento` | validados só no ambiente de desenvolvimento |
| Auditoria técnica interna e correções aprovadas | concluída; correções validadas no computador do grupo |
| Recriação por scripts e dashboards como código | implementado |
| Reprodução de ponta a ponta da cadeia de dados e análise, a partir de bases vazias, com a versão final do código | **validada** em Linux, no ambiente de desenvolvimento (31/10/2026): igual ao DW de referência desse ambiente nos dados de negócio; sem qualquer alteração ao sistema do computador do grupo |
| Reprodução do sistema completo, com um Metabase isolado | **por validar** (RM1 parcial) |
| Documentação por fase, decisões e registo | implementado e mantido |



# 9. Análise Crítica e Propostas de Melhoria


Este capítulo avalia o que o sistema conseguiu e o que não conseguiu, e porquê. Não resume as funcionalidades, que estão descritas nos Capítulos 5 a 8.

Distinguem-se quatro tipos de limitação:
- **dos dados:** o que o Visuelle 2.0 não contém ou contém de forma parcial;
- **metodológicas:** escolhas de definição e de avaliação que condicionam a leitura dos resultados;
- **técnicas:** propriedades da implementação;
- **funcionalidades não implementadas:** o que um sistema em produção teria e o protótipo não tem.

As melhorias propostas em 9.4 **não foram implementadas nem testadas**. São hipóteses de trabalho, não resultados.

## 9.1 Resultados: o que funciona e o que não funciona

### Resultados positivos

- **Os talões dos primeiros 14 dias melhoram a deteção precoce por produto.** O M2 melhora o modelo só com informação de lançamento (M0) nas três métricas e nos 4 cortes de 2019: WAPE 0,482 → 0,412; Spearman 0,56 → 0,66; precisão no top-10% 0,39 → 0,53 (Capítulo 7). É o resultado mais consistente do trabalho.
- **O momentum dos talões melhora o sazonal ingénuo a 1 semana** em 2019, nos três tipos de atributo (categoria +12%, cor +6%, tecido +5%, com o intervalo do tecido a tocar o 0).
- **O indicador de anomalia reage a uma rutura real.** Em março de 2020, numa base temporária, sinalizou queda anómala em 8 de 8 cores na semana do confinamento.
- **A cadeia de dados é fiável.** A reconciliação CSV → origem → DW, o recálculo dos indicadores e das métricas com scripts independentes da lógica de implementação (auditoria interna, a1–a6) e a reprodução de ponta a ponta da cadeia de dados e análise deram resultados iguais (Capítulo 8).

### Resultados negativos ou fracos

- **O Google Trends não ajudou.** Não melhorou a deteção nem a previsão de forma consistente; na previsão por atributo, piorou o sazonal ingénuo em 8 de 9 casos (9.2.2).
- **O ETS foi pior do que o sazonal ingénuo a 4 e 8 semanas** em todos os tipos, e só se aplica a parte dos termos (ver Capítulo 7).
- **O sazonal ingénuo com constante nunca melhorou o puro:** o nível estimado num ano não se transfere para o seguinte.
- **A previsão a 8 semanas não acrescenta valor claro.** Fora da categoria, nenhum modelo supera de forma clara o sazonal ingénuo a esse horizonte.
- **Os alertas operacionais acertam pouco em termos absolutos.** A precisão dos alertas de aceleração do M2 foi de 37,5%, contra 10% ao acaso: é um sinal útil para priorizar, mas quase dois em cada três produtos sinalizados não ficaram no top-10% real. O limiar vem das previsões do treino, e as coortes de 2019 venderam mais do que o histórico. Por isso, o alerta marcou entre 11% e 28% dos produtos de cada corte, em vez de 10%. O limiar não está calibrado para mudanças de nível.

### O resultado que mais condiciona as conclusões

Os ganhos de 2019 **não são uma validação independente**. Os sinais (momentum, aceleração), a janela D+14, a referência e o conjunto de modelos foram escolhidos na análise exploratória com essas mesmas origens. A janela D+14 foi escolhida depois de se ver, nos mesmos cortes, que 7 dias não davam ganho.

O único período fora da análise exploratória (origens de 2019-12-23 a 2020-02) foi **desfavorável**: o momentum foi pior do que o sazonal ingénuo a 1 e 4 semanas nos três tipos (por exemplo, −0,077 na categoria e −0,211 no tecido a 1 semana). Esse período é curto (8 origens a 1 semana; 1 a 8 semanas) e inclui o Natal e os saldos, semanas atípicas. Por isso não refuta o resultado de 2019, mas também não o confirma.

A conclusão honesta é esta: **o sistema mostra que os talões recentes têm informação útil sobre a procura de curto prazo, mas não demonstra que essa vantagem se mantém em dados novos.**

## 9.2 Limitações

### 9.2.1 Limitações dos dados

**Tabela 9.1 — Limitações dos dados**

| Limitação | Efeito nos resultados |
|---|---|
| **Os talões cobrem só clientes fidelizados** | as tendências medem a procura dos clientes com cartão e não o total da empresa. Nas mesmas semanas e nos mesmos 106 850 pares produto × loja do relatório de vendas, as unidades dos talões, sem os 3 clientes anómalos (Q05), correspondem a **82,6%** das unidades válidas reportadas (1 323 817 em 1 602 091), como no Capítulo 5. Com esses clientes, o valor seria 84,4%. É uma razão entre duas fontes parciais em pares e semanas comparáveis; **não** é a cobertura das vendas totais da empresa pelos talões, que é desconhecida. Se o comportamento destes clientes diferir dos restantes, as tendências podem estar enviesadas, e não há forma de o verificar com estes dados |
| **O relatório de vendas é um subconjunto selecionado** | cobre cerca de 28% dos pares abastecidos, e a seleção pode depender do próprio desempenho. Por isso, não entra nos modelos (C1), e o preço e a data de lançamento oficial (`release_date`), que só existem para esses pares, também não. Esta regra protege contra a fuga de informação, mas custou desempenho ao M0 (WAPE 0,449 → 0,482 face à análise exploratória) |
| **Sem preços absolutos nem custos** | não é possível medir o valor económico das previsões (Capítulo 2) |
| **Lojas sem atributos** | não há análise por região ou tipo de loja |
| **Pouco histórico** | só 2019 tem um ano anterior completo; o *z*-score só existe a partir de junho de 2018; o ETS exige 104 semanas contíguas |
| **Sem lançamentos depois de dezembro de 2019** | a deteção precoce não tem coortes novas para avaliar, nem alertas atuais |
| **Google Trends relativo, de região e data de recolha desconhecidas, até 2019-12-16** | é um índice por termo (0–100), não um volume; alguns termos são ambíguos; não há dados para 2020 |
| **Só dados estruturados** | imagens e dados não estruturados ficaram fora (D9); a meteorologia foi testada na análise exploratória sem ganho (D10) |

### 9.2.2 Limitações metodológicas

**Avaliação não independente.** Já discutida em 9.1. É a limitação metodológica principal. Os intervalos de confiança por *bootstrap* em blocos também são aproximados: não captam toda a dependência entre termos do mesmo tipo.

**Par ativo aproximado (C2, I51).** Um par produto × loja é considerado ativo durante 12 semanas a partir da 1.ª reposição + 7 dias. Esta janela é o denominador das intensidades e cobre só cerca de 70% das unidades dos talões. O resto corresponde a vendas tardias ou a pares nunca repostos. A intensidade mostrou-se robusta a definições alternativas (correlação com a base ≥ 0,84), mas continua a ser uma aproximação, não uma medida observada.

**Data de lançamento aproximada (I52).** O lançamento de cada produto é estimado como a 1.ª reposição + 7 dias, a primeira data em que o lançamento é observável na informação semanal. Ao nível do produto, a regra coincide com o `release_date` do relatório em só 30% dos casos (+0 dias coincide em 55%), embora as duas regras fiquem parecidas a ±7 dias (90% e 86%). A variante +0 foi avaliada nos mesmos cortes de 2019, como sensibilidade, e não serviu para decidir. Um erro de uma semana no lançamento desloca a janela D+14 e, com ela, as variáveis da deteção precoce.

**Momentum com numerador e denominador de universos diferentes (I72).** O numerador soma os talões de **todos** os pares do atributo; o denominador conta só os pares **ativos**. Quando há muitas vendas fora da janela ativa (por exemplo, em saldos de fim de estação), o momentum pode subir sem que a procura por par ativo tenha subido. A definição foi mantida por ser a da análise exploratória e estar verificada, mas é uma fragilidade. Pode ajudar a explicar o mau resultado no período de Natal e saldos, embora isso não tenha sido testado.

**Horizontes de previsão.** Na convenção usada (I60), a origem *t* é uma segunda-feira, a última semana observada começa em *t* − 7 e *h* = 1 é a semana que começa em *t* + 7. **A semana em curso não é prevista.** Para um planeador, o horizonte útil mais curto é, por isso, de 1 a 2 semanas. O ganho do momentum concentra-se nesse horizonte e desaparece a 4 semanas na cor e no tecido, o que limita o seu uso a decisões de reposição de muito curto prazo.

**Escala da avaliação.** O MAE é calculado em log(intensidade + 0,05), ou seja, mede diferenças na escala logarítmica. Para erros pequenos, essas diferenças aproximam diferenças proporcionais, mas não correspondem diretamente a um erro percentual, e a constante 0,05 altera a relação quando a intensidade é baixa. O WAPE e o viés na escala da intensidade vêm de uma previsão mediana retransformada, sem correção de viés.

**Google Trends: um resultado negativo que não se consegue explicar.** O efeito nulo confirma a análise exploratória, incluindo os testes placebo. Mas não foi possível separar as causas possíveis: índice relativo, região e data de recolha desconhecidas, termos ambíguos, ou simplesmente ausência de relação entre pesquisa e compra neste retalhista. A integração cumpriu o requisito de uma fonte de natureza distinta; o seu valor analítico não foi demonstrado.

### 9.2.3 Limitações técnicas

- **Carga incremental simulada.** A carga incremental funciona por data de referência e *watermarks* sobre ficheiros históricos. Não lê alterações de um sistema vivo e não trata apagamentos nem correções retroativas na origem. Não há CDC (Capítulo 6).
- **Um único computador e credenciais predefinidas.** As duas bases e o Metabase correm na mesma máquina, com as portas ligadas só ao próprio computador. A execução local limita a exposição, mas as credenciais predefinidas não são uma prática de segurança adequada para produção e teriam de ser revistas antes de qualquer disponibilização a terceiros.
- **Metadados do Metabase no servidor do DW.** Uma falha nesse servidor afeta os dados e a configuração dos dashboards ao mesmo tempo (RM8).
- **Modelos não guardados.** Os modelos são retreinados em cada execução. São determinísticos, mas não há artefactos versionados para auditar uma previsão antiga com o modelo exato que a produziu (RM9).
- **Diferença numérica entre plataformas.** O ETS difere na 3.ª casa decimal entre Windows e Linux. Não muda conclusões, mas mostra que a reprodução bit a bit depende da plataforma.
- **Testes demorados.** A bateria rápida demora cerca de 20 minutos no computador do grupo, o que desincentiva a sua execução frequente.
- **Limitações cosméticas conhecidas** do Metabase v0.58 (gráficos de barras com "Outros", B4).

### 9.2.4 Funcionalidades não implementadas

Os requisitos não implementados têm todos prioridade Could e só fazem sentido em produção (Capítulo 4):
- **agendamento** das cargas e das análises semanais, com notificação de falhas (RO7);
- **monitorização** do desempenho dos modelos e decisão de retreinos (RM7);
- **cópias de segurança** e servidor próprio para os metadados do Metabase (RM8);
- **versionamento** dos modelos treinados (RM9).

Parcialmente implementados:
- **proteção de dados (RC8):** base jurídica, retenção e direitos dos titulares não tratados (Capítulo 2);
- **contas por utilizador de negócio (RO8):** os grupos sem administração estão configurados só para ver, mas não foram criadas contas de utilizadores;
- **recriação do sistema a partir dos scripts (RM1):** ver 9.2.5.

### 9.2.5 Limitações da validação

- **Validação de ponta a ponta incompleta.** A cadeia de dados e análise foi reproduzida a partir de bases vazias, mas em Linux, no ambiente de desenvolvimento, e comparada com o DW de referência desse ambiente. Não foram reproduzidos o Metabase num ambiente isolado, o arranque por Docker Compose nem a execução integral no computador do grupo (Windows).
- **Testes destrutivos e completos não executados no computador do grupo.** Os 2 testes `lento` e os 5 `completo` só correram no ambiente de desenvolvimento.
- **Auditoria interna.** A auditoria técnica foi feita no próprio projeto, com apoio de IA, e não por uma entidade externa.
- **Sem utilizadores reais.** Os dashboards nunca foram usados por quem toma decisões. A sua utilidade, a clareza dos avisos e a carga de trabalho criada pelos alertas não foram avaliadas.

## 9.3 Do protótipo a uma implementação empresarial

**Tabela 9.2 — Protótipo académico e implementação empresarial**

| Aspeto | Protótipo | Implementação empresarial (proposta, não testada) |
|---|---|---|
| Fontes | ficheiros históricos, carga simulada | ligação ao sistema de vendas, com CDC (por exemplo, auditoria por *trigger*, como na PL04) ou extração incremental pelo sistema de origem |
| Vendas | só talões de clientes fidelizados | vendas totais por loja, com os fidelizados como segmento |
| Frequência | execução manual por data de referência | carga diária ou semanal agendada, com alertas de falha |
| Modelos | retreinados em cada execução; avaliados em 2019 | avaliação contínua em dados novos, monitorização da deriva e retreino decidido por regra |
| Alertas | limiar fixo pelo treino | limiar recalibrado periodicamente e avaliado com os gestores |
| Infraestrutura | um computador, credenciais predefinidas | servidores separados, gestão de credenciais, cópias de segurança, ambiente de testes |
| Utilizadores | nenhum | perfis com acessos distintos e formação; período em paralelo com o processo atual |
| Proteção de dados | controlos técnicos de acesso | base jurídica, retenção e direitos dos titulares documentados |

A diferença mais importante não é técnica. O protótipo nunca foi avaliado com decisões reais. Uma implementação empresarial teria de medir se as reposições decididas com o sistema são melhores do que as decididas sem ele, o que exige custos, margens e um período de teste (Capítulo 2).

## 9.4 Ações corretivas e propostas de melhoria

### Ações corretivas já feitas

Durante o projeto, várias falhas foram encontradas e corrigidas antes da entrega:
- **auditoria da Fase 8:** apresentação das duas métricas de precisão (M1), partilha pública do Metabase desligada (M2), ressalva de validade no dashboard 2 (M3), grupos sem SQL nativo (B2), portas só em `127.0.0.1` (B3), descrição do momentum corrigida sem alterar cálculos (B1, I72) e documentação desatualizada assinalada (B5, B6);
- **carga inicial retomável (I75):** encontrada na revisão do Capítulo 6; a auditoria não a tinha coberto;
- **fugas de informação da análise exploratória corrigidas na implementação:** Google Trends só com semanas terminadas (I54) e termos avaliados escolhidos sem informação futura (I61).

Estas correções mostram que a revisão dos capítulos funcionou também como verificação do sistema. Também mostram que a auditoria não foi exaustiva.

### Melhorias propostas

As propostas abaixo estão ordenadas por prioridade, combinando a **utilidade** (quanto mudam a confiança nos resultados ou o valor do sistema) e a **viabilidade** (esforço e dependência de dados ou de terceiros). Nenhuma foi implementada nem testada.

**Tabela 9.3 — Melhorias propostas, por prioridade**

| # | Melhoria | Utilidade | Viabilidade | Observação |
|---|---|---|---|---|
| 1 | **Validação independente** dos modelos em dados não usados na análise exploratória | alta: é a lacuna principal | média: o dataset não tem um ano normal posterior a 2019 | os talões vão até 2021, mas 2020–2021 é um período de pandemia; poderia servir como teste de robustez, não como validação em condições normais |
| 2 | **Recriar o Metabase num ambiente isolado** e completar a validação de ponta a ponta, incluindo Docker Compose e o computador do grupo | média | alta: os scripts de provisionamento já existem | completaria o RM1 |
| 3 | **Monitorização dos modelos** (RM7): comparar previsões com valores reais a cada semana e assinalar deriva | alta em produção | alta: as previsões e os valores reais já estão em `fact_previsao` | base para decidir retreinos |
| 4 | **Recalibrar o limiar dos alertas** quando o nível das vendas muda | média | alta | atacaria a sobre-sinalização observada em 2019 |
| 5 | **Testar um momentum por par ativo** (numerador e denominador do mesmo universo) | média | alta | é uma hipótese nova; teria de ser avaliada em dados independentes, para não repetir a escolha pelo teste |
| 6 | **Agendamento e notificação de falhas** (RO7) | alta em produção | alta | uma tarefa agendada ou um orquestrador simples |
| 7 | **Guardar e versionar os modelos** (RM9) e **cópias de segurança** (RM8) | média | alta | rastreabilidade e recuperação |
| 8 | **CDC sobre o sistema real** | alta em produção | baixa no projeto: não há sistema vivo | padrão já praticado nas aulas (PL04) |
| 9 | **Medidas de proteção de dados** (RC8, Must parcial) | **obrigatória** antes de produção | média: depende de avaliação jurídica | base jurídica, retenção, direitos dos titulares; condição prévia, não opcional (ver abaixo) |
| 10 | **Outra fonte externa** (por exemplo, Google Trends recolhido por região e período conhecidos) | incerta: o resultado atual foi nulo | baixa a média | só se justificaria com uma hipótese mais específica |
| 11 | **Imagens dos produtos** como fonte não estruturada | incerta | baixa no prazo do projeto | o artigo do Visuelle 2.0 propõe este uso, mas não foi estudado aqui |

As propostas 1 a 5 aumentam a confiança nos resultados. As 6 a 9 são condições para produção. As 10 e 11 são exploratórias.

**A proteção de dados não é uma melhoria opcional.** O RC8 é um requisito Must, hoje parcial (Capítulo 4). A sua posição na tabela reflete só a ordem de trabalho dentro do projeto académico. Para uma adoção em produção, a avaliação jurídica, a determinação e documentação da base jurídica e as medidas de proteção de dados (retenção, direitos dos titulares, controlo de acessos) são **condições prévias obrigatórias**, a cumprir antes de qualquer tratamento de dados reais de clientes (Capítulo 2).

## 9.5 Comparação com o projeto de referência do ano anterior

O material disponível do projeto de referência do ano anterior (Grupo de trabalho NextByte, s.d.), relatório e repositório, foi analisado no início do trabalho (notas de 30/10/2026). As observações da Tabela 9.4 vêm dessas notas e referem-se **apenas aos ficheiros e às secções inspecionados**. Não são uma avaliação de todo o projeto.

**Tabela 9.4 — Observações sobre o material inspecionado do projeto de referência e resposta deste trabalho**

| Observação no material inspecionado | Resposta neste trabalho | Limite da resposta |
|---|---|---|
| Diferenças entre relatório e código em pontos concretos: o relatório indica VADER/NRClex e o código usa TextBlob; a tabela de histórico da dimensão Cliente (SCD tipo 4) está no esquema, mas não é povoada | cada capítulo foi revisto contra o código e as bases; a auditoria e a revisão encontraram e corrigiram descrições imprecisas (por exemplo, I72) | a verificação foi feita no próprio projeto, não por terceiros |
| O relatório descreve zonas de estágio, conciliação, uma tabela de controlo de execução e execução paralela; no código inspecionado, o tratamento é feito em memória e de forma sequencial | esquema `ctl`, camadas `raw`/`stg`, quarentena, *watermarks* e reconciliação implementados e testados | — |
| Repositório inspecionado não reproduzível: `popular.sql` é um *placeholder*, o extrator procura um ficheiro inexistente, o CSV incluído tem só 3 linhas com dados, e faltam o esquema do DW e os dados de origem das *reviews* | criação por scripts, dashboards como código; cadeia de dados e análise reproduzida a partir de bases vazias | o Metabase não foi recriado num ambiente isolado |
| Exceções ignoradas sem registo nos filtros do código inspecionado | falhas registadas em `ctl.erro`; recusas explícitas de estados inconsistentes | — |

O projeto de referência tinha um âmbito diferente (análise descritiva e de sentimento), por isso a comparação vale só para a engenharia do sistema, não para os resultados.



# 10. Conclusão


## Objetivo e sistema construído

Este trabalho teve como objetivo conceber, implementar e avaliar um sistema de dados que integrasse fontes heterogéneas da Nuna Lie e uma fonte externa, para apoiar a deteção precoce de tendências e a previsão da procura, com resultados verificáveis e limitações declaradas. O caso é académico e assenta no conjunto de dados público Visuelle 2.0. A empresa não foi contactada e o sistema não foi validado por ela.

O sistema construído tem quatro partes:
- uma base de origem que simula o sistema operacional, povoada a partir dos ficheiros originais sem os alterar;
- um *data warehouse* dimensional em camadas, alimentado por um processo de integração com carga incremental simulada, regras de qualidade e quarentena;
- uma camada analítica com indicadores de tendência, deteção de situações extraordinárias, deteção precoce por produto e previsão por atributo;
- seis dashboards no Metabase, um por requisito de suporte à decisão, com acesso só de leitura e avisos de validade junto dos resultados.

O Google Trends foi integrado como fonte de natureza distinta pela origem, pelo canal, pelo grão e pela semântica.

## Resultados da engenharia de dados

O resultado mais sólido do trabalho é a fiabilidade da cadeia de dados:
- os dados foram reconciliados dos ficheiros até ao *data warehouse*, e as únicas diferenças são as explicadas pela quarentena;
- os indicadores e as métricas foram recalculados de forma independente, com os mesmos resultados;
- as regras contra a fuga de informação foram testadas com dados reais;
- as cargas são idempotentes nos dados de negócio, atómicas por fonte e retomáveis após uma falha.

A cadeia de dados e análise foi reproduzida de raiz, a partir de bases vazias e com a versão final do código, e deu resultados de negócio iguais aos do *data warehouse* de referência do ambiente de desenvolvimento. O Metabase não foi recriado num ambiente isolado. Por isso, a reprodução do sistema completo, incluindo a interface, fica por demonstrar.

## Resultados da análise

**Resultado positivo principal:** as compras dos clientes fidelizados nos primeiros 14 dias de vida de um produto melhoram de forma consistente a deteção dos produtos com procura forte. Também o momentum recente dessas compras melhorou a previsão por atributo a uma semana.

**Resultados negativos:**
- o Google Trends não demonstrou utilidade preditiva, nem na deteção nem na previsão, e ficou no sistema só como informação descritiva;
- o ETS foi pior do que a referência sazonal a 4 e 8 semanas em todos os tipos de atributo. A esses horizontes, o momentum só manteve ganhos na categoria, em 2019; na cor e no tecido, o ganho desapareceu;
- os alertas operacionais, embora muito acima do acaso, sinalizaram mais produtos do que o previsto e acertaram em pouco mais de um terço dos casos.

O indicador de anomalia reagiu a uma rutura real, a queda de procura de março de 2020.

## Validade da avaliação

Estes resultados têm um limite que condiciona a sua leitura. Os sinais, a janela de observação e os modelos foram escolhidos na análise exploratória com as mesmas origens de 2019 usadas na avaliação. Os ganhos medidos em 2019 não são, por isso, uma validação independente. No único período posterior disponível, curto e atípico, o momentum foi pior do que a referência sazonal.

O trabalho mostra que os dados recentes de compras contêm informação útil sobre a procura de curto prazo. Não demonstra que essa vantagem se mantém em dados novos.

Os dados também limitam o alcance das conclusões:
- os talões cobrem só clientes fidelizados;
- o relatório de vendas é um subconjunto selecionado;
- não há preços absolutos nem custos.

Os ganhos medidos são de exatidão estatística. Não foram demonstrados benefícios operacionais nem financeiros.

## Contributos

Os contributos concretos do trabalho são:
1. **Um sistema de dados funcional e reprodutível** na cadeia de dados e análise, com testes de aceitação por fase, documentação das decisões e evidência verificável.
2. **Uma separação explícita entre fontes e níveis de análise:** talões e relatório de vendas nunca são somados, e as previsões por produto e por atributo nunca são misturadas.
3. **Uma avaliação que declara a sua própria validade.** Usa comparação emparelhada com intervalos de confiança e reporta os resultados negativos com o mesmo destaque que os positivos. Distingue três coisas:
   - os resultados exploratórios, que orientaram o desenho;
   - as verificações técnicas, como a reconciliação, o recálculo independente e os testes anti-fuga, que confirmam que o sistema calcula o que diz calcular;
   - a validação preditiva independente, que não foi possível fazer com os dados disponíveis.
4. **Um resultado negativo documentado** sobre o valor do Google Trends neste contexto, que evita assumir como sinal o que não o demonstrou ser.

## Perspetivas futuras

O passo mais importante é validar os modelos em dados não usados na sua conceção. Só essa validação permitirá dizer se a vantagem observada em 2019 é real. Seguem-se a recriação do Metabase num ambiente isolado, para completar a reprodução do sistema, e as funções de operação que um sistema em produção exigiria: agendamento, monitorização dos modelos e cópias de segurança.

Uma eventual adoção pela empresa dependeria ainda de condições que este trabalho identifica, mas não pode cumprir:
- avaliação jurídica e medidas de proteção de dados;
- ligação aos sistemas reais;
- validação com os utilizadores;
- medição do efeito do sistema nas decisões de reposição.

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa, como declarado no Capítulo 3. Uma parte substancial da implementação e das verificações foi executada com assistência de IA. O grupo acompanhou o trabalho, aprovou cada etapa e assume a responsabilidade pelo conteúdo do sistema e do relatório.


# Referências {.unnumbered .sem-numero .referencias}


Docker Inc. (s.d.-a). *Docker Compose* [Documentação]. Consultado em 31 de outubro de 2026, em https://docs.docker.com/compose/

Docker Inc. (s.d.-b). *Docker Desktop license agreement*. Consultado em 31 de outubro de 2026, em https://docs.docker.com/subscription-billing/desktop-license/

Google. (s.d.). *Perguntas frequentes sobre os dados do Google Trends* [Ajuda do Google Trends]. Consultado em 31 de outubro de 2026, em https://support.google.com/trends/answer/4365533

Grupo de trabalho NextByte. (s.d.). *NextByte: relatório e repositório do trabalho prático de Engenharia de Sistemas de Dados* [Trabalho académico não publicado, Universidade do Minho, ano letivo 2025/2026].

Humatics Lab. (s.d.). *Visuelle 2.0* [Página do conjunto de dados]. Consultado em 31 de outubro de 2026, em https://humaticslab.github.io/forecasting/visuelle

Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting*, *22*(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001

Kimball, R., & Ross, M. (2013). *The data warehouse toolkit: The definitive guide to dimensional modeling* (3.ª ed.). Wiley.

McKinney, W. (2010). Data structures for statistical computing in Python. Em S. van der Walt & J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56–61). https://doi.org/10.25080/Majora-92bf1922-00a

Metabase. (s.d.-a). *Metabase documentation* (versão 0.58). Consultado em 31 de outubro de 2026, em https://www.metabase.com/docs/v0.58/

Metabase. (s.d.-b). *Metabase licensing*. Consultado em 31 de outubro de 2026, em https://www.metabase.com/license

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, *12*, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html

PostgreSQL Global Development Group. (s.d.-a). *License*. Consultado em 31 de outubro de 2026, em https://www.postgresql.org/about/licence/

PostgreSQL Global Development Group. (s.d.-b). *PostgreSQL 16 documentation*. Consultado em 31 de outubro de 2026, em https://www.postgresql.org/docs/16/

Regulamento (UE) 2016/679 do Parlamento Europeu e do Conselho, de 27 de abril de 2016, relativo à proteção das pessoas singulares no que diz respeito ao tratamento de dados pessoais e à livre circulação desses dados (Regulamento Geral sobre a Proteção de Dados). (2016). *Jornal Oficial da União Europeia*, L 119, 1–88. https://eur-lex.europa.eu/legal-content/PT/TXT/?uri=CELEX:32016R0679

Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. Em S. van der Walt & J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 92–96). https://doi.org/10.25080/Majora-92bf1922-011

Skenderi, G., Joppi, C., Denitto, M., Scarpa, B., & Cristani, M. (2022). The multi-modal universe of fast-fashion: The Visuelle 2.0 benchmark. Em *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW)* (pp. 2241–2246). https://openaccess.thecvf.com/content/CVPR2022W/CVFAD/papers/Skenderi_The_Multi-Modal_Universe_of_Fast-Fashion_The_Visuelle_2.0_Benchmark_CVPRW_2022_paper.pdf

Universidade do Minho. (s.d.). *Ficha prática de modelação conceptual e lógica relacional: caso "Som+"* [Material de outra unidade curricular (CIAD, MEI), usado como aula PL05]. Material letivo não publicado.

Universidade do Minho. (2026a). *Enunciado do trabalho prático: Conceção e implementação de um sistema de análise de dados* [Unidade curricular de Engenharia de Sistemas de Dados, Mestrado em Inteligência Artificial, ano letivo 2026/2027, 1.º semestre]. Documento não publicado.

Universidade do Minho. (2026b). *Materiais das aulas práticas PL01 a PL04* [Unidade curricular de Engenharia de Sistemas de Dados, Mestrado em Inteligência Artificial, ano letivo 2026/2027]. Material letivo não publicado.


# Anexos {.unnumbered .sem-numero}


## Anexos do relatório

| Anexo | Ficheiro | Conteúdo | Dimensão | Citado em |
|---|---|---|---|---|
| A | `A_dicionario_dados.md` | dicionário de dados: origem (9 tabelas) e esquema `dw` (11 tabelas e 7 vistas) ao nível da coluna, 228 colunas descritas; `raw`, `stg`, `ml` e `ctl` (28 tabelas) ao nível da tabela | cerca de 290 linhas de tabela | Cap. 5 |
| B | `B_mapeamentos_fonte_destino.md` | matriz do percurso de cada fonte pelas camadas, com contagens à referência 2020-02-24 | 1 tabela (5 fontes) | Cap. 6 (6.3) |
| C | `C_regras_qualidade.md` | texto exato do catálogo Q01–Q10 e contagens por regra à referência 2020-02-24 | 2 tabelas | Cap. 6 (6.4) |
| D | `D_diagramas_bpmn.md` | reproduções ampliadas das Figuras 6.2–6.4, com os ficheiros `.bpmn` e a validação | 3 páginas | Cap. 6 (6.6) |
| E | `E_testes_aceitacao.md` | grupos e marcadores, testes por fase, resultados por fase e por ambiente | 4 tabelas | Cap. 8 (8.4) |
| F | `F_auditoria_validacao.md` | evidências essenciais da auditoria interna (comparação com o DW do grupo limitada aos 14 objetos autorizados) e da validação de ponta a ponta (em Linux, sem Metabase isolado) | 6 tabelas | Cap. 8 (8.5) |
| G | `G_resultados_completos.md` | as 40 linhas de `ml.avaliacao_deteccao` e as 126 de `ml.comparacao_atributo`, em 8 tabelas | 166 linhas de resultados | Cap. 7 (7.5) |
| H | `H_guia_instalacao.md` | guia de instalação e execução, baseado no README, com 3 correções assinaladas (arranque do Metabase depois de `configurar_metabase`; ativação em PowerShell; separação dos testes destrutivos); credenciais só como marcadores | 4 tabelas + sequência de comandos | Cap. 8 (8.6) |
| I | `I_inventario_scripts.md` | inventário dos ficheiros SQL e Python: caminho, função e número de linhas, sem código | 3 tabelas | Cap. 8 (8.1) |

O Capítulo 1 (§1.6) enumera os nove anexos.

## Material que fica só no repositório

| Material | Caminho |
|---|---|
| Dicionário completo de todas as colunas (441; 178 de `raw`, `stg`, `ml` e `ctl` sem descrição documentada) | `anexos/repositorio/A_dicionario_completo.md` |
| Lista completa dos testes (194 funções; 208 testes recolhidos) | `anexos/repositorio/E_lista_testes.md`; `docs/acompanhamento_projeto.xlsx` (folha "Testes") |
| Resultados completos com precisão total | `anexos/repositorio/G_avaliacao_deteccao.csv`, `anexos/repositorio/G_comparacao_atributo.csv` |
| Código SQL e Python | `database/`, `src/`, `tests/` |
| Relatórios completos da auditoria e da validação de ponta a ponta, scripts, registos e comparações | `docs/auditoria_fase8.md`, `docs/validacao_e2e.md`, `docs/auditoria/` |
| Ficheiros BPMN e scripts de geração das figuras | `docs/relatorio/figuras/` |
| Documentação por fase, decisões e registo de progresso | `docs/` |

## Privacidade e condições de utilização

- Os anexos não contêm valores de identificadores de clientes, palavras-passe, segredos nem extratos dos CSV originais. Os resultados exportados (G) são agregados por produto, atributo, corte ou origem.
- Os três clientes com volume anómalo são referidos só como "três clientes com volume anómalo, identificados por uma lista fechada no código (I37)". Os identificadores continuam no código (`src/etl/transforms/validacoes.py`) e em documentação técnica interna (`docs/decisoes.md`, `docs/fase1_origem.md`, `docs/fase3_factos.md`, `docs/contexto_novo_chat.md`), porque fazem parte da regra implementada.
- **O repositório deve manter-se com acesso controlado.** Não deve ser publicado abertamente sem uma revisão de privacidade (identificadores pseudonimizados no código e na documentação interna) e sem confirmar as condições de utilização do Visuelle 2.0 (Capítulo 2). Os CSV originais e o ficheiro `.env` não fazem parte do repositório.


::: {.paisagem}
# Anexo A — Dicionário de dados {.anexo}

Gerado por leitura dos catálogos de `visuelle_origem` e `visuelle_dw` (DW de referência do ambiente de desenvolvimento, referência 2020-02-24; ligações só de leitura). As contagens são as desse ambiente. A auditoria da Fase 8 comparou com o DW do grupo só os 14 objetos do `dw` acessíveis ao papel de leitura do Metabase; as tabelas técnicas (`ctl`, `raw`, `stg`) refletem o histórico de execuções do ambiente de desenvolvimento e não foram comparadas. As descrições vêm, por esta ordem: dos comentários SQL das bases; da implementação (código de importação e de transformação, DDL, definição das vistas), indicada entre parênteses retos; das Tabelas 6.5–6.9 do Capítulo 6. Quando nenhuma fonte confirma o significado, a coluna fica marcada como *não documentado*. Nenhum significado foi inferido só a partir do nome.

O dicionário contém só a estrutura, sem valores de dados. Mostra a origem e o esquema `dw` (tabelas e vistas) ao nível da coluna; `raw`, `stg`, `ml` e `ctl` aparecem ao nível da tabela (A.3). O dicionário completo de todas as colunas fica no repositório: `docs/relatorio/anexos/repositorio/A_dicionario_completo.md`.

**Nota.** Os comentários SQL de `origem.cliente` e de `dw.fact_compra.cliente_id` dizem "anonimizados" e reproduzem a descrição do conjunto de dados. Neste relatório, os identificadores são tratados como **pseudonimizados** (Capítulo 2). Os comentários não foram alterados, porque as bases não são modificadas nesta fase.

## A.1 Base de origem (`visuelle_origem`, esquema `origem`)

#### `origem.cliente`

Clientes com cartão de fidelização (ids anonimizados de customer_data.csv; inclui o id 0) *[comentário SQL original; neste relatório, os identificadores são tratados como pseudonimizados — Cap. 2]*
Linhas à data de referência 2020-02-24: 665 285

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `cliente_id` | integer | PK | não |  | identificador de cliente (`customer` de customer_data.csv); pseudonimizado (Cap. 2) [importar_origem.py] |

#### `origem.compra_cliente`

Linhas de talão de clientes fidelizados (customer_data.csv). Não é o total de vendas da empresa
Linhas à data de referência 2020-02-24: 3 184 162

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `linha_id` | bigint | PK | não |  | Número da linha de dados no CSV (1 = primeira linha após o cabeçalho): rastreável e determinístico. A fonte tem duplicados exatos, por isso não há chave natural [comentário SQL] |
| `cliente_id` | integer | FK → origem.cliente | não |  | `customer` do talão: identificador de cliente pseudonimizado (Cap. 2) [importar_origem.py] |
| `loja_id` | integer | FK → origem.loja | não |  | **chave natural** `retail` do talão [importar_origem.py] |
| `produto_id` | integer | FK → origem.produto | não |  | **chave natural** `external_code` do talão [importar_origem.py] |
| `data_hora` | timestamp without time zone |  | não |  | `data` do talão (AAAA-MM-DD HH:MM:SS) [importar_origem.py] |
| `quantidade` | integer |  | não |  | `qty` do talão [importar_origem.py] |

#### `origem.desconto_semanal`

price_discount_series.csv em formato longo. Desconto em fração (0 a 1); o NaN da fonte é guardado como NULL
Linhas à data de referência 2020-02-24: 1 282 200

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `produto_id` | integer | PK composta (com loja_id, semana_ciclo); FK → origem.lancamento_produto_loja | não |  | **chave natural** `external_code` [importar_origem.py] |
| `loja_id` | integer | PK composta (com produto_id, semana_ciclo); FK → origem.lancamento_produto_loja | não |  | **chave natural** `retail` [importar_origem.py] |
| `semana_ciclo` | smallint | PK composta (com produto_id, loja_id) | não | (semana_ciclo >= 0) AND (semana_ciclo <= 11) | coluna semanal 0–11 de price_discount_series.csv [importar_origem.py] |
| `semana_inicio` | date |  | não |  | `release_date` de sales.csv + 7 × semana_ciclo [importar_origem.py] |
| `desconto` | double precision |  | sim |  | valor da coluna semanal; fração de 0 a 1, NaN → NULL [importar_origem.py; comentário da tabela] |

#### `origem.importacao`

Registo da importação: que ficheiro (e com que SHA-256) deu origem aos dados. Não é uma tabela de negócio
Linhas à data de referência 2020-02-24: 4

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `ficheiro` | character varying(40) | PK | não |  | nome do CSV importado [importar_origem.py] |
| `sha256` | character(64) |  | não |  | SHA-256 do ficheiro [importar_origem.py] |
| `bytes` | bigint |  | não |  | tamanho do ficheiro em bytes [importar_origem.py] |
| `linhas_csv` | integer |  | não |  | número de linhas de dados lidas do CSV [importar_origem.py] |
| `tabelas_destino` | text |  | não |  | tabelas da origem povoadas a partir do ficheiro [importar_origem.py] |
| `importado_em` | timestamp with time zone |  | não |  | data e hora do registo (valor por omissão `now()`) [DDL] |

#### `origem.lancamento_produto_loja`

Pares produto x loja do relatório de vendas (sales.csv). SUBCONJUNTO SELECIONADO (~28% dos pares abastecidos), não o histórico completo
Linhas à data de referência 2020-02-24: 106 850

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `produto_id` | integer | PK composta (com loja_id); FK → origem.produto | não |  | **chave natural** `external_code` de sales.csv [importar_origem.py] |
| `loja_id` | integer | PK composta (com produto_id); FK → origem.loja | não |  | **chave natural** `retail` de sales.csv [importar_origem.py] |
| `data_lancamento` | date |  | não |  | release_date de sales.csv (só existe para o subconjunto; não usar como variável de modelos — decisão C1) [comentário SQL] |
| `preco_normalizado` | double precision |  | sim |  | price de price_discount_series.csv (normalizado pelo fornecedor do dataset; não está em euros) [comentário SQL] |
| `total_reposto_reportado` | integer |  | não |  | Coluna restock de sales.csv (= soma das reposições do par em restocks.csv) [comentário SQL] |
| `indice_origem` | integer | único | não |  | Coluna de índice sem nome de sales.csv (rastreabilidade) [comentário SQL] |

#### `origem.loja`

Lojas: união dos identificadores retail de sales, customer_data, price_discount_series e restocks
Linhas à data de referência 2020-02-24: 129

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `loja_id` | integer | PK | não |  | **chave natural**: `retail`, união dos identificadores de loja dos 4 CSV internos [importar_origem.py] |

#### `origem.produto`

Produtos (external_code). Atributos vêm de sales.csv; produtos que só aparecem noutros ficheiros ficam com atributos_conhecidos = false
Linhas à data de referência 2020-02-24: 5 577

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `produto_id` | integer | PK | não |  | **chave natural**: `external_code` [importar_origem.py] |
| `estacao` | character varying(4) |  | sim |  | `season` de sales.csv [importar_origem.py] |
| `categoria` | character varying(40) |  | sim |  | `category` de sales.csv [importar_origem.py] |
| `cor` | character varying(20) |  | sim |  | `color` de sales.csv [importar_origem.py] |
| `tecido` | character varying(40) |  | sim |  | `fabric` de sales.csv [importar_origem.py] |
| `caminho_imagem` | character varying(100) |  | sim |  | image_path de sales.csv, guardado só como metadado (decisão D9: imagens não são usadas) [comentário SQL] |
| `atributos_conhecidos` | boolean |  | não |  | verdadeiro se o produto está em sales.csv (com atributos); falso se só aparece noutros ficheiros [importar_origem.py] |

#### `origem.reposicao`

Reposições semanais de todos os pares abastecidos (restocks.csv). Chave duplicada e datas de 2021-2022 preservadas
Linhas à data de referência 2020-02-24: 949 766

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `reposicao_id` | bigint | PK | não |  | Número da linha de dados no CSV (a fonte tem uma chave produto/loja/ano/semana duplicada) [comentário SQL] |
| `produto_id` | integer | FK → origem.produto | não |  | **chave natural** `external_code` [importar_origem.py] |
| `loja_id` | integer | FK → origem.loja | não |  | **chave natural** `retail` [importar_origem.py] |
| `ano_iso` | smallint |  | não |  | `year` de restocks.csv [importar_origem.py] |
| `semana_iso` | smallint |  | não | (semana_iso >= 1) AND (semana_iso <= 53) | `week` de restocks.csv [importar_origem.py] |
| `semana_inicio` | date |  | não |  | Segunda-feira da semana ISO (ano_iso, semana_iso) [comentário SQL] |
| `quantidade` | integer |  | não |  | `qty` de restocks.csv [importar_origem.py] |

#### `origem.venda_semanal_relatorio`

sales.csv em formato longo: colunas 0..11 -> uma linha por semana do ciclo. Unidades negativas preservadas
Linhas à data de referência 2020-02-24: 1 282 200

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `produto_id` | integer | PK composta (com loja_id, semana_ciclo); FK → origem.lancamento_produto_loja | não |  | **chave natural** `external_code` [importar_origem.py] |
| `loja_id` | integer | PK composta (com produto_id, semana_ciclo); FK → origem.lancamento_produto_loja | não |  | **chave natural** `retail` [importar_origem.py] |
| `semana_ciclo` | smallint | PK composta (com produto_id, loja_id) | não | (semana_ciclo >= 0) AND (semana_ciclo <= 11) | coluna semanal 0–11 de sales.csv [importar_origem.py] |
| `semana_inicio` | date |  | não |  | data_lancamento + 7 x semana_ciclo (segunda-feira) [comentário SQL] |
| `unidades` | integer |  | não |  | valor da coluna semanal; negativos preservados [importar_origem.py; comentário da tabela] |

## A.2 Data warehouse (`visuelle_dw`, esquema `dw`)

### Tabelas

#### `dw.dim_atributo`

Valores de categoria, cor e tecido; também é a tabela de lookup atributo -> termo de pesquisa (PL04)
Linhas à data de referência 2020-02-24: 98

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `atributo_key` | integer | PK | não | restrição sobre várias colunas: (atributo_key > 0) OR tipo IN ('desconhecido', 'nao_aplicavel') | **chave substituta**; −1 desconhecido, −2 não aplicável [DDL] |
| `tipo` | character varying(15) | único em conjunto com valor | não | valores: categoria, cor, tecido, desconhecido, nao_aplicavel; restrição sobre várias colunas: (atributo_key > 0) OR tipo IN ('desconhecido', 'nao_aplicavel') | categoria, cor ou tecido (ou membro especial) [DDL; transform_dimensoes.py] |
| `valor` | character varying(40) | único em conjunto com tipo | não |  | valor do atributo na origem (categoria, cor ou tecido) [transform_dimensoes.py] |
| `termo_pesquisa` | character varying(40) |  | sim |  | termo do Google Trends; igual ao próprio valor [transform_dimensoes.py] |
| `termo_ambiguo` | boolean |  | não |  | Curadoria manual a priori (termo que em inglês se pesquisa por outros motivos); não depende dos dados [comentário SQL] |
| `tem_serie_gt` | boolean |  | sim |  | Preenchido pela etapa google_trends: o termo tem pelo menos um valor válido nas semanas já carregadas [comentário SQL] |
| `qualidade_gt` | character varying(10) |  | sim | valores: valida, esparsa, em_falta | SÓ DESCRITIVO: valida / esparsa (> 50% de zeros) / em_falta (sem valores), calculada sobre as semanas já carregadas (à data de referência da última carga). Os modelos têm de avaliar a qualidade à data da previsão [comentário SQL] |

#### `dw.dim_data`

Calendário diário 2015-01-01 a 2022-12-31; os factos semanais usam a segunda-feira (inicio_semana_key)
Linhas à data de referência 2020-02-24: 2 922

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `data_key` | integer | PK | não | restrição sobre várias colunas: data_key = ((((EXTRACT(year FROM data) * 10000) + (EXTRACT(month FROM data) * 100)) + EXTRACT(day FROM data))) | AAAAMMDD [comentário no DDL] |
| `data` | date | único | não | restrição sobre várias colunas: data_key = ((((EXTRACT(year FROM data) * 10000) + (EXTRACT(month FROM data) * 100)) + EXTRACT(day FROM data))) | dia do calendário [DDL] |
| `dia_semana_iso` | smallint |  | não | (dia_semana_iso >= 1) AND (dia_semana_iso <= 7) | dia da semana ISO, 1 = segunda a 7 = domingo [transform_dimensoes.py] |
| `nome_dia` | character varying(15) |  | não |  | nome do dia da semana [transform_dimensoes.py] |
| `fim_de_semana` | boolean |  | não |  | sábado ou domingo [transform_dimensoes.py] |
| `semana_iso` | smallint |  | não | (semana_iso >= 1) AND (semana_iso <= 53) | semana ISO [transform_dimensoes.py] |
| `ano_iso` | smallint |  | não |  | ano ISO da semana [transform_dimensoes.py] |
| `inicio_semana` | date |  | não | EXTRACT(isodow FROM inicio_semana) = 1 | segunda-feira da semana ISO [comentário no DDL] |
| `inicio_semana_key` | integer |  | não |  | `data_key` da segunda-feira da semana [transform_dimensoes.py] |
| `dia_mes` | smallint |  | não |  | dia do mês [transform_dimensoes.py] |
| `mes` | smallint |  | não | (mes >= 1) AND (mes <= 12) | mês (1–12) [transform_dimensoes.py] |
| `nome_mes` | character varying(12) |  | não |  | nome do mês [transform_dimensoes.py] |
| `trimestre` | smallint |  | não | (trimestre >= 1) AND (trimestre <= 4) | trimestre (1–4) [transform_dimensoes.py] |
| `ano` | smallint |  | não |  | ano civil [transform_dimensoes.py] |
| `dia_ano` | smallint |  | não |  | dia do ano [transform_dimensoes.py] |
| `feriado_nacional` | boolean |  | não |  | feriado nacional italiano (datas fixas, Páscoa e segunda-feira de Páscoa) [transform_dimensoes.py] |
| `nome_feriado` | character varying(40) |  | sim |  | nome do feriado, em italiano [transform_dimensoes.py] |
| `periodo_saldos` | character varying(10) |  | não | valores: nenhum, inverno, verao | Calendário aproximado dos saldos em Itália (conhecido antecipadamente): inverno 5/jan–28/fev; verão 1.º sábado de julho–31/ago [comentário SQL] |
| `periodo_extraordinario` | character varying(40) |  | sim |  | SÓ DESCRITIVO/FILTRAGEM (anotação ex-post, ex.: confinamento COVID-19). Nunca usar como variável preditiva [comentário SQL] |

#### `dw.dim_loja`

Lojas. As fontes não trazem atributos de loja (região, tipo); a cobertura por fonte é calculada a partir dos factos quando necessária
Linhas à data de referência 2020-02-24: 129

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `loja_key` | integer | PK | não |  | **chave substituta** (gerada no DW) [DDL] |
| `loja_id` | integer | único | não |  | **chave natural** da loja (`retail` na origem), única; a chave substituta é `loja_key` [Cap. 6] |
| `atualizado_em` | timestamp with time zone |  | não |  | data e hora da última escrita da linha (técnico) [DDL] |

#### `dw.dim_modelo`

Catálogo de modelos. O nível distingue previsões por produto (resto do ciclo de vida) de previsões por categoria/cor/tecido (intensidade semanal) — decisão C3
Linhas à data de referência 2020-02-24: 26

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `modelo_key` | integer | PK | não |  | **chave substituta** [DDL] |
| `codigo` | character varying(30) | único em conjunto com nivel, versao | não |  | código do modelo (ex.: P_M2_TALOES, A_MOMENTUM) [catalogo_modelos.py; conteúdo de dim_modelo] |
| `nivel` | character varying(10) | único em conjunto com codigo, versao | não | valores: produto, categoria, cor, tecido | produto, categoria, cor ou tecido (C3) [DDL] |
| `versao` | smallint | único em conjunto com codigo, nivel | não |  | versão da configuração do modelo (RM6) [DDL; Cap. 4] |
| `nome` | character varying(80) |  | não |  | nome legível (ex.: "M2 — lançamento + talões dos primeiros 14 dias") [catalogo_modelos.py; conteúdo de dim_modelo] |
| `familia` | character varying(20) |  | não | valores: ingenuo, ets, regressao, gradient_boosting | ingénuo, ETS, regressão ou *gradient boosting* [DDL] |
| `alvo` | text |  | não |  | o que o modelo prevê (ex.: unidades fidelizadas entre D+14 e D+84) [catalogo_modelos.py; conteúdo de dim_modelo] |
| `variaveis` | text |  | não |  | variáveis usadas pelo modelo [catalogo_modelos.py; conteúdo de dim_modelo] |
| `usa_gt` | boolean |  | não |  | o modelo usa o Google Trends [catalogo_modelos.py; conteúdo de dim_modelo] |
| `usa_taloes` | boolean |  | não |  | o modelo usa talões recentes [catalogo_modelos.py; conteúdo de dim_modelo] |
| `descricao` | text |  | sim |  | descrição textual (pode estar vazia) [catalogo_modelos.py; conteúdo de dim_modelo] |

#### `dw.dim_produto`

Produtos (SCD tipo 1: atributos estáticos). Sem preço nem agregados de vendas (regra anti-fuga)
Linhas à data de referência 2020-02-24: 5 579

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `produto_key` | integer | PK | não | restrição sobre várias colunas: (produto_key > 0) OR (produto_id < 0) | **chave substituta** (gerada no DW); −1 desconhecido, −2 não aplicável [DDL] |
| `produto_id` | integer | único | não | restrição sobre várias colunas: (produto_key > 0) OR (produto_id < 0) | **chave natural** do produto (`external_code` na origem), única; a chave substituta é `produto_key` [Cap. 6] |
| `estacao` | character varying(4) |  | sim |  | estação da origem [transform_dimensoes.py] |
| `tipo_estacao` | character varying(2) |  | sim | valores: SS, AW | 2 primeiros caracteres da estação: SS ou AW [transform_dimensoes.py] |
| `ano_estacao` | smallint |  | sim |  | ano da estação: "20" + 3.º e 4.º caracteres [transform_dimensoes.py] |
| `categoria_key` | integer | FK → dw.dim_atributo | não |  | categoria do produto (papel de `dim_atributo`) [DDL; transform_dimensoes.py] |
| `cor_key` | integer | FK → dw.dim_atributo | não |  | cor do produto (papel de `dim_atributo`) [DDL; transform_dimensoes.py] |
| `tecido_key` | integer | FK → dw.dim_atributo | não |  | tecido do produto (papel de `dim_atributo`) [DDL; transform_dimensoes.py] |
| `atributos_conhecidos` | boolean |  | não |  | como em `origem.produto` [Cap. 6, Tabela 6.8] |
| `data_lancamento_ref` | date |  | sim | restrição sobre várias colunas: (data_lancamento_ref IS NULL) = (origem_data_lancamento IS NULL) | Aproximação a validar (C2): 1.ª reposição + 7 dias; sem reposições, data da 1.ª compra. NULL se o primeiro evento ainda não tinha ocorrido na data de referência da carga [comentário SQL] |
| `origem_data_lancamento` | character varying(20) |  | sim | restrição sobre várias colunas: (data_lancamento_ref IS NULL) = (origem_data_lancamento IS NULL); valores: reposicao, primeira_compra | evento que deu `data_lancamento_ref`: `reposicao` ou `primeira_compra` [DDL; comentário de data_lancamento_ref] |
| `atualizado_em` | timestamp with time zone |  | não |  | data e hora da última escrita da linha (técnico) [DDL] |

#### `dw.fact_compra`

Linhas de talão de clientes fidelizados (grão: 1 linha de talão). NÃO é o total de vendas e nunca se soma a fact_relatorio_vendas
Linhas à data de referência 2020-02-24: 3 150 684

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `linha_id` | bigint | PK | não |  | Dimensão degenerada: nº da linha em customer_data.csv (origem.compra_cliente.linha_id) [comentário SQL] |
| `data_key` | integer | FK → dw.dim_data | não |  | data do talão (AAAAMMDD) [Cap. 6] |
| `produto_key` | integer | FK → dw.dim_produto | não |  | **chave substituta** de `dim_produto`, obtida por junção pela chave natural `produto_id` [Cap. 6] |
| `loja_key` | integer | FK → dw.dim_loja | não |  | **chave substituta** de `dim_loja`, obtida por junção pela chave natural `loja_id` [Cap. 6] |
| `cliente_id` | integer |  | não |  | identificador de cliente **pseudonimizado** (dimensão degenerada; 0 = desconhecido). O comentário SQL original diz «anonimizado» (ver nota no início) [comentário SQL; Cap. 2] |
| `data_hora` | timestamp without time zone |  | não |  | data e hora do talão, sem alteração [Cap. 6] |
| `unidades_fidelizadas` | integer |  | não |  | Quantidade comprada na linha de talão (cliente fidelizado) [comentário SQL] |
| `cliente_anomalo` | boolean |  | não |  | Q05: cliente com volume incompatível com uma pessoa; excluir das métricas [comentário SQL] |
| `cliente_desconhecido` | boolean |  | não |  | Cliente 0 (identificador desconhecido) [comentário SQL] |
| `fora_periodo` | boolean |  | não |  | Q06: data_hora a partir de 2020-02-24 (fora do período de análise; excluir dos modelos) [comentário SQL] |
| `execucao_id` | bigint | FK → ctl.execucao | não |  | execução (`ctl.execucao`) que escreveu a linha (técnico) [DDL] |

#### `dw.fact_interesse_pesquisa`

Interesse de pesquisa no Google Trends (grão: atributo x semana; data_key = segunda-feira de início da semana). Índice RELATIVO 0–100 normalizado por série: não é comparável entre termos nem é uma medida de procura. Hipótese testada na análise exploratória sem valor preditivo demonstrado
Linhas à data de referência 2020-02-24: 21 120

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `atributo_key` | integer | PK composta (com data_key); FK → dw.dim_atributo | não | atributo_key > 0 | **chave substituta** de `dim_atributo`, obtida por junção pelo termo de pesquisa (coluna do ficheiro) [Cap. 6] |
| `data_key` | integer | PK composta (com atributo_key); FK → dw.dim_data | não |  | origem coluna `date`; segunda-feira de início da semana; a extração recusa datas que não sejam segundas-feiras e semanas repetidas (Cap. 6) [Cap. 6] |
| `indice_interesse` | double precision |  | sim | restrição sobre várias colunas: valor_em_falta = (indice_interesse IS NULL); (indice_interesse IS NULL) OR ((indice_interesse >= 0) AND (indice_interesse <= 100)) | Índice 0–100 (0 = interesse residual, um valor real). NULL = dado indisponível (Q09), nunca confundir com 0 [comentário SQL] |
| `valor_em_falta` | boolean |  | não | restrição sobre várias colunas: valor_em_falta = (indice_interesse IS NULL) | Q09: valor -1 (série indisponível), vazio ou fora de [0, 100] no CSV [comentário SQL] |
| `execucao_id` | bigint | FK → ctl.execucao | não |  | execução (`ctl.execucao`) que escreveu a linha (técnico) [DDL] |

#### `dw.fact_previsao`

Previsões e alertas (grão: modelo x entidade x origem x período-alvo). Nível produto (Fase 5): unidades fidelizadas entre D+14 e D+84, previstas em D+14; nível categoria/cor/tecido (Fase 6). As métricas são sempre calculadas por nível (C3)
Linhas à data de referência 2020-02-24: 56 881

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `modelo_key` | integer | PK composta (com produto_key, atributo_key, data_origem_key, data_alvo_inicio_key); FK → dw.dim_modelo | não |  | modelo (`dim_modelo`) [DDL] |
| `produto_key` | integer | PK composta (com modelo_key, atributo_key, data_origem_key, data_alvo_inicio_key); FK → dw.dim_produto | não | restrição sobre várias colunas: (produto_key = -2) <> (atributo_key = -2) | produto previsto; −2 nas previsões por atributo [DDL] |
| `atributo_key` | integer | PK composta (com modelo_key, produto_key, data_origem_key, data_alvo_inicio_key); FK → dw.dim_atributo | não | restrição sobre várias colunas: (produto_key = -2) <> (atributo_key = -2) | atributo previsto; −2 nas previsões por produto [DDL] |
| `data_origem_key` | integer | PK composta (com modelo_key, produto_key, atributo_key, data_alvo_inicio_key); FK → dw.dim_data | não | restrição sobre várias colunas: data_corte_treino_key <= data_origem_key; restrição sobre várias colunas: data_alvo_inicio_key >= data_origem_key | Data em que a previsão é feita (produto: lançamento + 14 dias); só se usa informação anterior [comentário SQL] |
| `data_corte_treino_key` | integer | FK → dw.dim_data | não | restrição sobre várias colunas: data_corte_treino_key <= data_origem_key | Corte da origem móvel: o modelo foi treinado só com exemplos cujo alvo terminou antes desta data [comentário SQL] |
| `data_alvo_inicio_key` | integer | PK composta (com modelo_key, produto_key, atributo_key, data_origem_key); FK → dw.dim_data | não | restrição sobre várias colunas: data_alvo_inicio_key >= data_origem_key; restrição sobre várias colunas: data_alvo_fim_key >= data_alvo_inicio_key | primeiro dia do período-alvo [DDL; Cap. 7] |
| `data_alvo_fim_key` | integer | FK → dw.dim_data | não | restrição sobre várias colunas: data_alvo_fim_key >= data_alvo_inicio_key | Último dia do período-alvo (inclusive) [comentário SQL] |
| `horizonte_semanas` | smallint |  | não | horizonte_semanas > 0 | horizonte em semanas: 1, 4 ou 8 (atributo); 10 (produto, D+14 a D+84) [DDL; conteúdo do facto] |
| `medida` | character varying(30) |  | não | valores: unidades_fidelizadas, log_intensidade | `unidades_fidelizadas` (produto) ou `log_intensidade` (atributo) [DDL; Cap. 7] |
| `valor_previsto` | double precision |  | não |  | valor previsto, na medida indicada [DDL] |
| `valor_real` | double precision |  | sim |  | Valor observado; NULL enquanto o período-alvo não terminou (ou se cai depois de 2020-02-23, fora do período de análise) [comentário SQL] |
| `percentil_previsto` | double precision |  | sim | (percentil_previsto >= 0) AND (percentil_previsto <= 1) | Posição da previsão na distribuição das previsões do conjunto de treino (conhecida na origem) [comentário SQL] |
| `classe_alerta` | character varying(20) |  | sim | valores: aceleracao_forte, sem_alerta | aceleracao_forte = previsão acima do percentil 90 das previsões do treino [comentário SQL] |
| `execucao_id` | bigint | FK → ctl.execucao | não |  | execução (`ctl.execucao`) que escreveu a linha (técnico) [DDL] |

#### `dw.fact_relatorio_vendas`

Relatório de vendas das 12 semanas após o lançamento (grão: produto x loja x semana do ciclo). SUBCONJUNTO SELECIONADO (sales.csv): depende do resultado, não usar a pertença como variável (C1). Nunca se soma a fact_compra
Linhas à data de referência 2020-02-24: 1 280 416

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `produto_key` | integer | PK composta (com loja_key, semana_ciclo); FK → dw.dim_produto | não |  | **chave substituta** de `dim_produto`, obtida por junção pela chave natural `produto_id` [Cap. 6] |
| `loja_key` | integer | PK composta (com produto_key, semana_ciclo); FK → dw.dim_loja | não |  | **chave substituta** de `dim_loja`, obtida por junção pela chave natural `loja_id` [Cap. 6] |
| `semana_ciclo` | smallint | PK composta (com produto_key, loja_key) | não | (semana_ciclo >= 0) AND (semana_ciclo <= 11) | origem `semana_ciclo`; sem alteração (0 a 11) (Cap. 6) [Cap. 6] |
| `data_key` | integer | FK → dw.dim_data | não |  | Segunda-feira de início da semana do ciclo [comentário SQL] |
| `unidades_reportadas` | integer |  | não | restrição sobre várias colunas: unidades_reportadas_validas = GREATEST(unidades_reportadas, 0); restrição sobre várias colunas: unidades_negativas = (unidades_reportadas < 0) | Unidades líquidas reportadas (podem ser negativas — Q01) [comentário SQL] |
| `unidades_reportadas_validas` | integer |  | não | unidades_reportadas_validas >= 0; restrição sobre várias colunas: unidades_reportadas_validas = GREATEST(unidades_reportadas, 0) | max(0, unidades_reportadas) [comentário SQL] |
| `unidades_negativas` | boolean |  | não | restrição sobre várias colunas: unidades_negativas = (unidades_reportadas < 0) | Q01: unidades líquidas negativas na origem [comentário SQL] |
| `desconto` | double precision |  | sim | restrição sobre várias colunas: desconto_em_falta = (desconto IS NULL); (desconto IS NULL) OR ((desconto >= 0) AND (desconto < 1)) | Fração de desconto [0, 1); só existe para este subconjunto — nunca usar como variável de modelo (C1) [comentário SQL] |
| `desconto_em_falta` | boolean |  | não | restrição sobre várias colunas: desconto_em_falta = (desconto IS NULL) | Q02: desconto em falta (ou fora de [0, 1)) na origem [comentário SQL] |
| `preco_normalizado` | double precision |  | sim |  | SÓ DESCRITIVO: preço normalizado do par; nunca usar como variável de modelo (C1) [comentário SQL] |
| `execucao_id` | bigint | FK → ctl.execucao | não |  | execução (`ctl.execucao`) que escreveu a linha (técnico) [DDL] |

#### `dw.fact_reposicao`

Reposições (grão: produto x loja x semana ISO; data_key = segunda-feira da semana)
Linhas à data de referência 2020-02-24: 939 678

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `produto_key` | integer | PK composta (com loja_key, data_key); FK → dw.dim_produto | não |  | **chave substituta** de `dim_produto`, obtida por junção pela chave natural `produto_id` [Cap. 6] |
| `loja_key` | integer | PK composta (com produto_key, data_key); FK → dw.dim_loja | não |  | **chave substituta** de `dim_loja`, obtida por junção pela chave natural `loja_id` [Cap. 6] |
| `data_key` | integer | PK composta (com produto_key, loja_key); FK → dw.dim_data | não |  | origem `ano_iso`, `semana_iso`, `semana_inicio`; segunda-feira da semana ISO; a transformação verifica que `semana_inicio` coincide com (`ano_iso`, `semana_iso`) e falha se não coincidir (Cap. 6) [Cap. 6] |
| `unidades_repostas` | integer |  | não |  | Soma das quantidades repostas na semana (Q04: chave duplicada somada) [comentário SQL] |
| `n_linhas_origem` | smallint |  | não | n_linhas_origem >= 1; restrição sobre várias colunas: chave_duplicada = (n_linhas_origem > 1) | origem `reposicao_id`; número de linhas de origem agregadas (Cap. 6) [Cap. 6] |
| `chave_duplicada` | boolean |  | não | restrição sobre várias colunas: chave_duplicada = (n_linhas_origem > 1) | Q04: a origem tinha mais de uma linha para esta chave [comentário SQL] |
| `fora_periodo` | boolean |  | não |  | Q06: semana a começar a partir de 2020-02-24 [comentário SQL] |
| `execucao_id` | bigint | FK → ctl.execucao | não |  | execução (`ctl.execucao`) que escreveu a linha (técnico) [DDL] |

#### `dw.fact_tendencia_atributo`

Indicadores semanais por categoria/cor/tecido (grão: atributo x semana; data_key = segunda-feira). Calculados SÓ com talões de clientes fidelizados (sem clientes anómalos) e pares ativos. Cada linha usa apenas informação disponível no fim da sua semana (anti-fuga, C1)
Linhas à data de referência 2020-02-24: 13 685

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `atributo_key` | integer | PK composta (com data_key); FK → dw.dim_atributo | não | atributo_key > 0 | atributo (`dim_atributo`) [DDL] |
| `data_key` | integer | PK composta (com atributo_key); FK → dw.dim_data | não |  | segunda-feira da semana [DDL; conteúdo do facto] |
| `pares_ativos` | integer |  | não | pares_ativos >= 0 | Pares produto x loja ativos na semana (12 semanas a partir da segunda-feira seguinte à 1.ª reposição — C2) [comentário SQL] |
| `unidades_fidelizadas_ativas` | integer |  | não | unidades_fidelizadas_ativas >= 0 | Unidades dos talões nos pares ativos (numerador da intensidade) [comentário SQL] |
| `cobertura_suficiente` | boolean |  | não | restrição sobre várias colunas: cobertura_suficiente = (intensidade IS NOT NULL) | Pelo menos 30 pares ativos; sem cobertura os indicadores ficam NULL [comentário SQL] |
| `intensidade` | double precision |  | sim | restrição sobre várias colunas: cobertura_suficiente = (intensidade IS NOT NULL) | Unidades fidelizadas por par ativo (mede a procura sem o efeito do sortido) [comentário SQL] |
| `crescimento_homologo` | double precision |  | sim |  | Crescimento face à mesma semana do ano anterior: log((i_t + 0,05) / (i_t-52 + 0,05)) [comentário SQL] |
| `momentum_14d` | double precision |  | sim |  | Talões dos últimos 14 dias por par ativo face aos mesmos 14 dias do ano anterior (diferença de logaritmos) [comentário SQL] |
| `aceleracao_7d` | double precision |  | sim |  | Momentum a 7 dias menos o momentum a 7 dias da semana anterior [comentário SQL] |
| `residuo_sazonal` | double precision |  | sim |  | Igual a crescimento_homologo: resíduo face ao sazonal ingénuo (mesma semana do ano anterior) [comentário SQL] |
| `zscore_anomalia` | double precision |  | sim | restrição sobre várias colunas: (alerta IS NULL) OR (zscore_anomalia IS NOT NULL) | Z-score robusto do resíduo: (r_t - mediana) / (1,4826 x MAD) das 52 semanas ANTERIORES (mínimo 26) [comentário SQL] |
| `alerta` | character varying(14) |  | sim | valores: normal, subida_anomala, queda_anomala; restrição sobre várias colunas: (alerta IS NULL) OR (zscore_anomalia IS NOT NULL) | Situação extraordinária: \|z\| >= 3 (subida_anomala / queda_anomala); NULL sem histórico suficiente [comentário SQL] |
| `interesse_homologo_gt` | double precision |  | sim |  | SÓ DESCRITIVO: média do índice do Google Trends nas últimas 4 semanas menos as mesmas 4 semanas do ano anterior. Sem valor preditivo demonstrado (análise exploratória); NULL depois de 2019-12-16 ou se a série não existir [comentário SQL] |
| `execucao_id` | bigint | FK → ctl.execucao | não |  | execução (`ctl.execucao`) que escreveu a linha (técnico) [DDL] |

### Vistas

#### `dw.vw_avaliacao_modelo` (vista)

Avaliação dos modelos por nível (C3). Produto: média dos cortes trimestrais de 2019 (WAPE, viés, Spearman, top-10%). Categoria/cor/tecido: por horizonte e período de origens (MAE e MASE na escala log; WAPE e viés na escala da intensidade); n_cortes = nº de origens. As comparações entre modelos com amostras diferentes (ETS e variantes com Google Trends só onde aplicáveis) devem usar ml.comparacao_atributo (emparelhada)
Linhas à data de referência 2020-02-24: 131

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `nivel` | character varying(10) |  | sim |  | nível da previsão (C3) [10_vistas.sql] |
| `modelo_codigo` | character varying(30) |  | sim |  | `dim_modelo.codigo` [10_vistas.sql] |
| `horizonte` | smallint |  | sim |  | `fact_previsao.horizonte_semanas` [10_vistas.sql] |
| `periodo` | character varying() |  | sim |  | `2019` ou `2019-12-23_a_2020-02` (atributo); `2019` (produto) [10_vistas.sql] |
| `n` | integer |  | sim |  | número de previsões com valor real [10_vistas.sql] |
| `n_cortes` | integer |  | sim |  | cortes (produto) ou origens distintas (atributo) [10_vistas.sql] |
| `mae` | double precision |  | sim |  | MAE na escala log (só atributo) [10_vistas.sql] |
| `mase` | double precision |  | sim |  | MAE ÷ média de \\|crescimento homólogo\\| das semanas anteriores à origem (só atributo) [10_vistas.sql] |
| `wape` | double precision |  | sim |  | WAPE: média dos cortes (produto) ou na escala da intensidade (atributo) [10_vistas.sql] |
| `vies` | double precision |  | sim |  | viés relativo, calculado como o WAPE [10_vistas.sql] |
| `spearman` | double precision |  | sim |  | correlação de postos, média dos cortes (só produto) [10_vistas.sql] |
| `prec_top10` | double precision |  | sim |  | precisão no top-10%, média dos cortes (só produto) [10_vistas.sql] |

#### `dw.vw_comparacao_modelos` (vista)

Comparação emparelhada de cada modelo com o sazonal ingénuo (ml.comparacao_atributo, Fase 6), com rótulos de validade. O IC 95% é por bootstrap; no período 2019-12-23 a 2020-02 tem 1–2 blocos e não tem significado
Linhas à data de referência 2020-02-24: 126

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `tipo` | character varying(10) |  | sim |  | categoria, cor ou tecido [`ml.comparacao_atributo`; avaliacao.py] |
| `horizonte` | smallint |  | sim |  | horizonte em semanas [`ml.comparacao_atributo`; avaliacao.py] |
| `modelo_codigo` | character varying(30) |  | sim |  | código do modelo [`ml.comparacao_atributo`; avaliacao.py] |
| `modelo_nome` | character varying(80) |  | sim |  | `dim_modelo.nome` [11_vistas_bi.sql] |
| `periodo` | character varying(25) |  | sim |  | período das origens [`ml.comparacao_atributo`; avaliacao.py] |
| `validade` | text |  | sim |  | rótulo de validade do período (2019 não é validação independente) [11_vistas_bi.sql] |
| `n` | integer |  | sim |  | linhas avaliadas (emparelhadas com o sazonal ingénuo) [`ml.comparacao_atributo`; avaliacao.py] |
| `n_origens` | integer |  | sim |  | origens distintas [`ml.comparacao_atributo`; avaliacao.py] |
| `mae` | double precision |  | sim |  | MAE do modelo (escala log) [`ml.comparacao_atributo`; avaliacao.py] |
| `mae_b0_puro` | double precision |  | sim |  | MAE do sazonal ingénuo nas mesmas linhas [`ml.comparacao_atributo`; avaliacao.py] |
| `ganho_vs_b0_puro` | double precision |  | sim |  | 1 − MAE ÷ MAE do sazonal ingénuo [`ml.comparacao_atributo`; avaliacao.py] |
| `ganho_vs_b0_const` | double precision |  | sim |  | 1 − MAE ÷ MAE do sazonal ingénuo com constante [`ml.comparacao_atributo`; avaliacao.py] |
| `ic95_inf` | double precision |  | sim |  | percentil 2,5 do ganho em 400 réplicas *bootstrap* por blocos de 4 semanas; vazio com um só bloco [`ml.comparacao_atributo`; avaliacao.py] |
| `ic95_sup` | double precision |  | sim |  | percentil 97,5, idem [`ml.comparacao_atributo`; avaliacao.py] |
| `melhor_que_b0_com_ic` | boolean |  | sim |  | limite inferior do IC > 0 [11_vistas_bi.sql] |
| `pior_que_b0_com_ic` | boolean |  | sim |  | limite superior do IC < 0 [11_vistas_bi.sql] |
| `mase` | double precision |  | sim |  | média de erro ÷ escala do sazonal ingénuo [`ml.comparacao_atributo`; avaliacao.py] |
| `wape` | double precision |  | sim |  | WAPE na escala da intensidade [`ml.comparacao_atributo`; avaliacao.py] |
| `vies` | double precision |  | sim |  | viés relativo na escala da intensidade [`ml.comparacao_atributo`; avaliacao.py] |
| `usa_gt` | boolean |  | sim |  | `dim_modelo.usa_gt` [11_vistas_bi.sql] |

#### `dw.vw_qualidade_cargas` (vista)

Última execução de cada processo/etapa (ETL e análise), com contagens de execuções e falhas. Sem parâmetros nem mensagens de erro
Linhas à data de referência 2020-02-24: 9

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `processo` | character varying(40) |  | sim |  | `ctl.execucao.processo` (ETL ou análise) [11_vistas_bi.sql] |
| `etapa` | character varying(40) |  | sim |  | etapa da execução [11_vistas_bi.sql] |
| `modo` | character varying(20) |  | sim |  | modo da última execução [11_vistas_bi.sql] |
| `estado_ultima_execucao` | character varying(12) |  | sim |  | estado da última execução [11_vistas_bi.sql] |
| `data_referencia` | date |  | sim |  | igual a `ctl.execucao.data_referencia` [definição da vista] |
| `inicio` | timestamp with time zone |  | sim |  | início da última execução [11_vistas_bi.sql] |
| `fim` | timestamp with time zone |  | sim |  | fim da última execução [11_vistas_bi.sql] |
| `duracao_s` | numeric |  | sim |  | fim − início, em segundos [11_vistas_bi.sql] |
| `linhas_lidas` | bigint |  | sim |  | linhas lidas na última execução [11_vistas_bi.sql] |
| `linhas_carregadas` | bigint |  | sim |  | linhas carregadas na última execução [11_vistas_bi.sql] |
| `linhas_quarentena` | bigint |  | sim |  | linhas em quarentena na última execução [11_vistas_bi.sql] |
| `execucoes` | bigint |  | sim |  | número total de execuções do processo e etapa [11_vistas_bi.sql] |
| `falhas` | bigint |  | sim |  | número de execuções com estado `falha` [11_vistas_bi.sql] |

#### `dw.vw_qualidade_quarentena` (vista)

Quarentena agregada por regra, fonte e destino (um problema = regra x fonte x chave de origem). Sem os registos originais nem as chaves (ficam em ctl, sem acesso para o Metabase)
Linhas à data de referência 2020-02-24: 8

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `regra` | character varying(6) |  | sim |  | código da regra (Q01–Q10) [11_vistas_bi.sql] |
| `descricao` | text |  | sim |  | `ctl.regra_qualidade.descricao` [11_vistas_bi.sql] |
| `acao` | character varying(10) |  | sim |  | `ctl.regra_qualidade.acao` [11_vistas_bi.sql] |
| `fonte` | character varying(60) |  | sim |  | fonte do problema [11_vistas_bi.sql] |
| `tabela_destino` | character varying(60) |  | sim |  | tabela de destino [11_vistas_bi.sql] |
| `problemas` | bigint |  | sim |  | número de problemas (regra × fonte × chave de origem) [11_vistas_bi.sql] |
| `por_resolver` | bigint |  | sim |  | problemas não marcados como resolvidos [11_vistas_bi.sql] |
| `primeira_detecao` | timestamp with time zone |  | sim |  | primeira deteção [11_vistas_bi.sql] |
| `ultima_detecao` | timestamp with time zone |  | sim |  | última deteção [11_vistas_bi.sql] |

#### `dw.vw_qualidade_watermark` (vista)

Até onde cada fonte e cada etapa de análise foi carregada (data de referência; nunca recua)
Linhas à data de referência 2020-02-24: 8

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `fonte` | character varying(60) |  | sim |  | fonte ou etapa (`ctl.watermark.fonte`) [11_vistas_bi.sql] |
| `ultima_data_negocio` | timestamp without time zone |  | sim |  | igual a `ctl.watermark.ultima_data_negocio` [definição da vista] |
| `data_referencia` | date |  | sim |  | igual a `ctl.watermark.data_referencia` [definição da vista] |
| `atualizado_em` | timestamp with time zone |  | sim |  | última atualização do watermark (técnico) [11_vistas_bi.sql] |

#### `dw.vw_relatorio_semanal_atributo` (vista)

Unidades do RELATÓRIO de vendas (fact_relatorio_vendas, negativos a 0) por atributo e semana; pares_reportados = linhas par produto x loja x semana. Cobre só os pares selecionados para o relatório (12 semanas após o lançamento). Nunca somar com vw_taloes_semanais_atributo
Linhas à data de referência 2020-02-24: 11 311

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `tipo` | character varying(15) |  | sim |  | categoria, cor ou tecido [11_vistas_bi.sql] |
| `atributo` | character varying(40) |  | sim |  | `dim_atributo.valor` [11_vistas_bi.sql] |
| `atributo_key` | integer |  | sim |  | `dim_atributo.atributo_key` (sem membros especiais) [11_vistas_bi.sql] |
| `semana` | date |  | sim |  | `dim_data.inicio_semana` (segunda-feira) [11_vistas_bi.sql] |
| `unidades_reportadas_validas` | bigint |  | sim |  | igual a `dw.fact_relatorio_vendas.unidades_reportadas_validas` [definição da vista] |
| `pares_reportados` | bigint |  | sim |  | linhas par produto × loja × semana [11_vistas_bi.sql] |

#### `dw.vw_taloes_semanais_atributo` (vista)

Unidades dos TALÕES de clientes fidelizados (fact_compra, sem clientes anómalos nem linhas fora do período) por atributo e semana (segunda-feira). Não é o total de vendas da empresa. Nunca somar com vw_relatorio_semanal_atributo
Linhas à data de referência 2020-02-24: 12 311

| Coluna | Tipo | Chave | Nulo | Domínio | Descrição [fonte] |
|---|---|---|---|---|---|
| `tipo` | character varying(15) |  | sim |  | categoria, cor ou tecido [11_vistas_bi.sql] |
| `atributo` | character varying(40) |  | sim |  | `dim_atributo.valor` [11_vistas_bi.sql] |
| `atributo_key` | integer |  | sim |  | `dim_atributo.atributo_key` (sem membros especiais) [11_vistas_bi.sql] |
| `semana` | date |  | sim |  | `dim_data.inicio_semana` (segunda-feira) [11_vistas_bi.sql] |
| `unidades_fidelizadas` | bigint |  | sim |  | igual a `dw.fact_compra.unidades_fidelizadas` [definição da vista] |

## A.3 Esquemas técnicos (nível da tabela)

| Tabela | Colunas | Linhas (ref. 2020-02-24) | Descrição [comentário SQL] |
|---|---|---|---|
| `ctl.erro` | 7 | 4 | Erros técnicos (ligações, exceções); erros de DADOS vão para ctl.quarentena |
| `ctl.execucao` | 13 | 135 | Uma linha por execução de uma etapa do ETL ou da análise |
| `ctl.ficheiro_externo` | 11 | 1 | Versões dos ficheiros externos lidos pelo ETL (uma linha por conteúdo distinto, identificado pelo SHA-256), com a cópia datada em data/landing. Um ficheiro igual não volta a ser copiado |
| `ctl.quarentena` | 12 | 3 618 | Registos rejeitados ou sinalizados, com o registo original em JSON para revisão |
| `ctl.quarentena_detecao` | 4 | 17 665 | Histórico das validações: uma linha por (problema, execução que o detetou). O registo original fica uma única vez em ctl.quarentena |
| `ctl.regra_qualidade` | 5 | 10 | Catálogo das regras de qualidade aplicadas pelo ETL (problemas conhecidos das fontes) |
| `ctl.script_sql` | 4 | 11 | Ficheiros database/dw/*.sql aplicados a este DW (permite acrescentar fases sem recriar o DW) |
| `ctl.watermark` | 5 | 8 | Última data de negócio carregada por fonte (carga incremental simulada; NÃO é CDC) |
| `ml.avaliacao_deteccao` | 9 | 40 | Métricas da deteção precoce por corte da origem móvel (só produtos com alvo conhecido). Variante "oficial" = lançamento à 1.ª reposição + 7 dias (é a que alimenta fact_previsao); "lancamento_mais_0" = sensibilidade C2 |
| `ml.comparacao_atributo` | 16 | 126 | Comparação EMPARELHADA de cada modelo com o sazonal ingénuo nas mesmas linhas (termo x origem), com IC 95% por bootstrap em blocos de 4 semanas de origens. Regenerável (etapa previsao de main_analise) |
| `ml.painel_par_semana` | 5 | 4 521 954 | Pares produto x loja nas semanas ativas, COM ZEROS: 12 semanas a partir da segunda-feira seguinte à 1.ª reposição (C2). Unidades = talões de clientes fidelizados (sem clientes anómalos). Só semanas já terminadas na data de referência. Base do denominador (pares ativos) dos indicadores por atributo |
| `ml.sensibilidade_par_ativo` | 7 | 9 | Sensibilidade da definição de par ativo (C2): desfasamento 0/7/14 dias x 8/12/16 semanas. Cobertura = unidades dos talões dentro das janelas / total; correlação do log da intensidade (atributo x semana) com a definição base (7 dias, 12 semanas); MAE do sazonal ingénuo a 1 semana em 2019 (categorias) |
| `ml.variaveis_produto_d14` | 25 | 5 577 | Variáveis de cada produto conhecidas em D+14 (origem = lançamento + 14 dias) e alvo (unidades fidelizadas de D+14 a D+83, todas as lojas). Sem preço, release_date nem pertença ao relatório de vendas (C1) |
| `raw.compra_cliente` | 7 | 3 150 685 | Incremento de origem.compra_cliente extraído em cada execução (data_hora entre o watermark e a data de referência) |
| `raw.desconto_semanal` | 6 | 1 280 416 | Incremento de origem.desconto_semanal (mesma janela do relatório de vendas) |
| `raw.gtrends_interesse` | 5 | 21 120 | Incremento do Google Trends extraído em cada execução: uma linha por termo x semana, valor tal como no CSV (-1 preservado). A passagem de largo (96 colunas) a longo é estrutural e não altera nenhum valor |
| `raw.lancamento_produto_loja` | 4 | 106 850 | Preço normalizado dos pares do relatório, guardado só quando o par aparece pela primeira vez (ou o preço muda). release_date e total_reposto_reportado NÃO são extraídos (regra C1) |
| `raw.loja` | 2 | 258 | Versões de origem.loja: uma linha só quando a loja é nova |
| `raw.produto` | 7 | 11 154 | Versões de origem.produto: uma linha só quando o produto é novo ou mudou (caminho_imagem não é extraído — D9) |
| `raw.produto_marco` | 4 | 11 154 | Versões das datas do PRIMEIRO evento de cada produto à data de referência (só quando mudam). Base de data_lancamento_ref |
| `raw.reposicao` | 8 | 939 679 | Incremento de origem.reposicao (semanas terminadas entre o watermark e a data de referência) |
| `raw.venda_semanal_relatorio` | 6 | 1 280 416 | Incremento de origem.venda_semanal_relatorio (semanas terminadas) |
| `stg.compra_cliente` | 9 | 0 | área de preparação transitória de `fact_compra`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; Cap. 8) [main_etl.py] |
| `stg.interesse_pesquisa` | 4 | 0 | área de preparação transitória de `fact_interesse_pesquisa`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; Cap. 8) [main_etl.py] |
| `stg.loja` | 1 | 0 | área de preparação transitória de `dim_loja`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; Cap. 8) [main_etl.py] |
| `stg.produto` | 10 | 0 | área de preparação transitória de `dim_produto`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; Cap. 8) [main_etl.py] |
| `stg.relatorio_vendas` | 10 | 0 | área de preparação transitória de `fact_relatorio_vendas`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; Cap. 8) [main_etl.py] |
| `stg.reposicao` | 7 | 0 | área de preparação transitória de `fact_reposicao`: esvaziada (TRUNCATE) no início de cada carga dessa fonte; vazia no DW de referência no momento desta leitura (na validação de ponta a ponta, preenchida depois da carga inicial; Cap. 8) [main_etl.py] |

Colunas descritas ao nível da coluna neste anexo: 228; marcadas como *não documentado*: 0.

:::


# Anexo B — Mapeamentos fonte-destino (matriz) {.anexo}

Esta matriz resume o percurso de cada fonte pelas camadas do sistema. **Não substitui** os mapeamentos ao nível da coluna, que estão nas Tabelas 6.5 a 6.9 do Capítulo 6 e não são repetidos aqui. As regras de qualidade estão no Anexo C.

Contagens de linhas à data de referência **2020-02-24**, lidas no DW de referência do ambiente de desenvolvimento. A origem contém todo o histórico dos ficheiros. As camadas `raw` e `dw` só contêm o que estava disponível até à data de referência.

**Tabela B.1 — Percurso de cada fonte**

| Fonte (ficheiro) | Origem (`visuelle_origem`) | `raw` | `stg` | Destino (`dw`) | Grão do destino | Regras | Coluna a coluna |
|---|---|---|---|---|---|---|---|
| `customer_data.csv` | `compra_cliente` (3 184 162); `cliente` (665 285) | `compra_cliente` (3 150 685) | `compra_cliente` | `fact_compra` (3 150 684) | linha de talão | Q03, Q05, Q06, Q08 | Tabela 6.5 |
| `sales.csv` + `price_discount_series.csv` | `venda_semanal_relatorio` (1 282 200); `desconto_semanal` (1 282 200); `lancamento_produto_loja` (106 850) | `venda_semanal_relatorio` (1 280 416); `desconto_semanal` (1 280 416); `lancamento_produto_loja` (106 850) | `relatorio_vendas` | `fact_relatorio_vendas` (1 280 416) | produto × loja × semana do ciclo | Q01, Q02, Q08 | Tabela 6.6 |
| `restocks.csv` | `reposicao` (949 766) | `reposicao` (939 679) | `reposicao` | `fact_reposicao` (939 678) | produto × loja × semana ISO | Q04, Q06, Q08 | Tabela 6.7 |
| `sales.csv` (atributos) e os 4 ficheiros internos (identificadores) | `produto` (5 577); `loja` (129) | `produto`, `produto_marco`, `loja` (só versões novas ou alteradas, I31) | `produto`, `loja` | `dim_produto` (5 577 + 2 membros especiais); `dim_loja` (129); `dim_atributo` (96 + 2) | produto; loja; valor de atributo | Q07 | Tabela 6.8 |
| `vis2_gtrends_data.csv` (lido diretamente, com cópia datada em `data/landing/gtrends/`) | — (fonte externa, não passa pela origem) | `gtrends_interesse` (21 120) | `interesse_pesquisa` | `fact_interesse_pesquisa` (21 120); `dim_atributo.tem_serie_gt` e `qualidade_gt` | atributo × semana | Q09, Q10 | Tabela 6.9 |

**Outras dimensões, que não vêm das fontes:**
- `dim_data`: calendário gerado pelo ETL (2 922 dias, de 2015 a 2022);
- `dim_modelo`: catálogo dos modelos (26), definido no código da análise.

**Camada analítica**, gerada a partir dos factos do `dw`, sem nova extração das fontes (Capítulo 7):
- `ml.painel_par_semana` e `ml.variaveis_produto_d14`;
- `dw.fact_tendencia_atributo` (13 685) e `dw.fact_previsao` (56 881);
- `ml.avaliacao_deteccao` (40), `ml.comparacao_atributo` (126) e `ml.sensibilidade_par_ativo` (9).

**Diferenças de contagem entre a origem e o DW:**
- A origem guarda todo o histórico. A carga só extrai o que existe até à data de referência: semanas terminadas antes de 2020-02-24 e talões anteriores a essa data.
- As diferenças restantes estão na quarentena (Anexo C):
  - talões: uma linha duplicada rejeitada (Q03);
  - reposições: uma chave repetida somada (Q04).


# Anexo C — Regras de qualidade e quarentena {.anexo}

A Tabela 6.10 do Capítulo 6 resume as regras e os resultados. Este anexo dá o **texto exato do catálogo** guardado na base (`ctl.regra_qualidade`) e as **contagens por regra**. Tudo foi lido, só por leitura, no DW de referência do ambiente de desenvolvimento.

## C.1 Catálogo das regras (`ctl.regra_qualidade`)

**Tabela C.1 — Catálogo Q01–Q10, tal como está na base**

| Código | Fonte | Ação | Descrição | Tratamento |
|---|---|---|---|---|
| Q01 | venda_semanal_relatorio | sinalizar | Unidades negativas no relatório de vendas | Mantém unidades líquidas; unidades válidas = 0; indicador valor_negativo |
| Q02 | desconto_semanal | sinalizar | Desconto em falta | Desconto NULL com indicador desconto_em_falta (também se estiver fora de [0, 1)) |
| Q03 | compra_cliente | rejeitar | Linha de talão duplicada (todas as colunas iguais) | Mantém a primeira ocorrência; as restantes vão para quarentena |
| Q04 | reposicao | corrigir | Chave produto/loja/semana repetida nas reposições | Soma as quantidades no grão produto x loja x semana; regista na quarentena |
| Q05 | compra_cliente | sinalizar | Cliente anómalo (volume incompatível com uma pessoa) | Mantém as linhas com indicador cliente_anomalo; excluído das métricas |
| Q06 | compra_cliente, reposicao | sinalizar | Data fora do período de análise (>= 2020-02-24) | Mantém com indicador fora_periodo; excluído dos modelos |
| Q07 | produto | sinalizar | Produto sem atributos (categoria/cor/tecido) | Liga aos membros "desconhecido" de dim_atributo; excluído das análises por atributo |
| Q08 | todas | rejeitar | Chave estrangeira inexistente no DW | Registo vai para quarentena; não é carregado |
| Q09 | gtrends | sinalizar | Série do Google Trends em falta (valor -1) | Índice NULL com indicador valor_em_falta (-1, vazio ou fora de [0, 100]); um registo por termo; qualidade_gt = em_falta se a série não tiver nenhum valor |
| Q10 | gtrends | sinalizar | Série do Google Trends esparsa (> 50% de zeros) | qualidade_gt = esparsa (> 50% de zeros nas semanas já carregadas); um registo por termo; só descritivo |

**Q05.** Os três clientes com volume anómalo estão identificados por uma lista fechada no código (`src/etl/transforms/validacoes.py`, decisão I37). Os identificadores não são reproduzidos neste relatório.

## C.2 Resultados à data de referência 2020-02-24

**Tabela C.2 — Problemas na quarentena (`ctl.quarentena`) e linhas sinalizadas nos factos**

| Regra | Fonte → destino | Problemas na quarentena | Por resolver | Linhas sinalizadas no facto |
|---|---|---|---|---|
| Q01 | `origem.venda_semanal_relatorio` → `dw.fact_relatorio_vendas` | 3 381 | 3 381 | — |
| Q02 | `origem.desconto_semanal` → `dw.fact_relatorio_vendas` | 1 | 1 | — |
| Q03 | `origem.compra_cliente` → `dw.fact_compra` | 1 | 1 | — (linha rejeitada) |
| Q04 | `origem.reposicao` → `dw.fact_reposicao` | 1 | 1 | 1 linha com `chave_duplicada` |
| Q05 | `origem.compra_cliente` → `dw.fact_compra` | 3 (um registo por cliente) | 3 | 55 909 linhas com `cliente_anomalo` |
| Q06 | `origem.compra_cliente`, `origem.reposicao` | 0 | 0 | 0 (as datas a partir de 2020-02-24 ainda não estão carregadas) |
| Q07 | `origem.produto` → `dw.dim_produto` | 222 | 222 | — |
| Q08 | todas | 0 | 0 | — |
| Q09 | `gtrends.vis2_gtrends_data` → `dw.fact_interesse_pesquisa` | 3 (um registo por termo) | 3 | 660 valores com `valor_em_falta` |
| Q10 | `gtrends.vis2_gtrends_data` → `dw.dim_atributo` | 6 (um registo por termo) | 6 | — |
| **Total** | | **3 618** | **3 618** | |

**Notas:**
- "Por resolver" conta os problemas que não foram marcados como resolvidos. O ETL não marca problemas como resolvidos, por isso os dois valores coincidem (auditoria da Fase 8, B7).
- O talão com identificador de cliente desconhecido (código 0) aparece em 1 linha de `fact_compra`, com `cliente_desconhecido`. Não é uma regra de quarentena.
- Com o histórico completo dos ficheiros (testes `completo`), as contagens são outras, por exemplo Q01 = 3 386 (Capítulo 6, Tabela 6.16).


::: {.paisagem .bpmn}
# Anexo D — Diagramas BPMN (reproduções ampliadas) {.anexo}

As três figuras deste anexo são **reproduções ampliadas das Figuras 6.2 a 6.4** do Capítulo 6, em página inteira, só para facilitar a leitura. O conteúdo é o mesmo, e não há numeração nova de figuras. A descrição de cada fluxo e a legenda dos elementos estão no Capítulo 6 (6.6 e Tabela 6.12).

Os diagramas são ficheiros BPMN 2.0 (XML), gerados por `figuras/gerar_bpmn.py` e convertidos em imagem com o renderizador bpmn-js (`figuras/render_bpmn.js`). Na verificação de 31/10/2026, os três ficheiros passaram as regras recomendadas do bpmnlint sem nenhum problema.

| Reprodução | Figura original | Ficheiro BPMN | Imagem | SHA-256 do `.bpmn` (16 primeiros carateres) |
|---|---|---|---|---|
| D.1 — Carga das fontes internas: talões, reposições e relatório | Figura 6.2 | `figuras/fig6_2_bpmn_fonte_interna.bpmn` | `figuras/fig6_2_bpmn_fonte_interna.png` | `87879c1035676e11` |
| D.2 — Carga do Google Trends | Figura 6.3 | `figuras/fig6_3_bpmn_google_trends.bpmn` | `figuras/fig6_3_bpmn_google_trends.png` | `57cebf43861980ca` |
| D.3 — Carga das dimensões | Figura 6.4 | `figuras/fig6_4_bpmn_dimensoes.bpmn` | `figuras/fig6_4_bpmn_dimensoes.png` | `2ab25dccb2d4328b` |

---

## D.1 — Carga das fontes internas (reprodução ampliada da Figura 6.2)

Ficheiro de imagem: `docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.png` · fonte BPMN: `docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.bpmn`

![Reprodução ampliada da Figura 6.2](../figuras/fig6_2_bpmn_fonte_interna.png)

---

## D.2 — Carga do Google Trends (reprodução ampliada da Figura 6.3)

Ficheiro de imagem: `docs/relatorio/figuras/fig6_3_bpmn_google_trends.png` · fonte BPMN: `docs/relatorio/figuras/fig6_3_bpmn_google_trends.bpmn`

![Reprodução ampliada da Figura 6.3](../figuras/fig6_3_bpmn_google_trends.png)

---

## D.3 — Carga das dimensões (reprodução ampliada da Figura 6.4)

Ficheiro de imagem: `docs/relatorio/figuras/fig6_4_bpmn_dimensoes.png` · fonte BPMN: `docs/relatorio/figuras/fig6_4_bpmn_dimensoes.bpmn`

![Reprodução ampliada da Figura 6.4](../figuras/fig6_4_bpmn_dimensoes.png)

**Montagem.** As imagens são referidas por caminho relativo ao próprio anexo (`../figuras/…`), ou seja, ficheiros locais do repositório. Alguns visualizadores de Markdown mostram esse caminho como um endereço web, mas os ficheiros são locais. Na montagem final, as três imagens são incorporadas no documento, uma por página, em orientação horizontal se o modelo do docente o permitir. A legibilidade será verificada na versão consolidada.

:::


# Anexo E — Testes de aceitação: resumo e resultados {.anexo}

Este anexo resume os testes de aceitação e os seus resultados, por fase e por ambiente. A estratégia de testes está no Capítulo 8 (8.3 e 8.4). A **lista completa** dos 208 testes, com o que cada um verifica, fica no repositório:
- `tests/`, o código dos testes;
- `docs/relatorio/anexos/repositorio/E_lista_testes.md`, exportada da folha "Testes" de `acompanhamento_projeto.xlsx`.

**Ambientes:**
- computador do grupo: Windows, Docker Desktop, Python 3.14;
- ambiente de desenvolvimento: Linux, PostgreSQL 16, Python 3.14, sem Docker.

## E.1 Grupos de testes e marcadores

**Tabela E.1 — Grupos de testes (208 testes recolhidos pelo pytest)**

| Grupo | Seleção | Nº | O que faz |
|---|---|---|---|
| Rápidos | `-m "not lento and not completo"` | 201 | estrutura, reconciliação, qualidade, comportamento do ETL, anti-fuga, resultados e dashboards; incluem os testes que precisam do Docker e do Metabase |
| `completo` | `-m completo` | 5 | carregam todo o histórico em bases temporárias: equivalência entre carga incremental e carga única e reconciliação total (4), e anomalia de março de 2020 (1) |
| `lento` | `-m lento` | 2 | apagam e recriam a base de origem do ambiente em que correm (destrutivos) |

Marcadores auxiliares (`pytest.ini`):
- `integracao`: precisa das bases;
- `docker`: precisa dos contentores;
- `metabase`: precisa do serviço; o teste é ignorado se não estiver acessível.

## E.2 Testes por fase

**Tabela E.2 — Testes por fase e critério principal de aceitação**

| Fase | Ficheiro(s) | Testes | Critério principal (Capítulo 3, Tabela 3.2) |
|---|---|---|---|
| 0 — Estrutura e ambiente | `test_fase0_config`, `_bases`, `_docker`, `_integridade` | 24 | configuração válida e inválida; ligação às duas bases; serviços saudáveis; CSV iguais ao manifesto |
| 1 — Base de origem | `test_fase1_origem`, `test_fase1_reimportacao` | 41 (2 `lento`) | contagens e somas iguais aos CSV; problemas de qualidade preservados |
| 2 — DW: esquemas, controlo e dimensões | `test_fase2_dw` | 34 | 96 atributos com correspondência no Google Trends; chaves únicas; membros especiais; sem fuga de informação nas dimensões |
| 3 — ETL dos factos internos | `test_fase3_factos` | 24: 20 rápidos (17 na aprovação da Fase 3 + 3 de retoma acrescentados com I75) e 4 `completo` | incremental = carga única; idempotência; nada posterior à referência; reconciliação; falha e retoma |
| 4 — Google Trends | `test_fase4_google_trends` | 23 | 220 × 96 valores; nulos (−1) distintos dos zeros; só semanas terminadas; ficheiro alterado recusado |
| 5 — Indicadores e deteção precoce | `test_fase5_analise` | 18 (1 `completo`) | anti-fuga com dados reais; revalidação M2 > M0; anomalia em março de 2020 |
| 6 — Previsão por atributo | `test_fase6_previsao` | 12 | MAE do sazonal ingénuo reproduzido; anti-fuga; métricas por nível |
| 7 — Metabase | `test_fase7_metabase` | 32 | permissões mínimas; 43 cartões com dados; avisos obrigatórios; acessos indevidos recusados |

As Fases 4 a 7 têm também verificações só de leitura sobre o DW principal: `verificar_fase4` a `verificar_fase7`.

## E.3 Resultados por fase e por ambiente

**Tabela E.3 — Resultados registados por fase**

Os números do computador do grupo são cumulativos: cada bateria inclui as fases anteriores. Cada linha reflete o estado do repositório **no momento da aprovação dessa fase**. Os 3 testes de retoma da Fase 3 (I75) só foram acrescentados a 31/10/2026, depois da Fase 7; por isso, as contagens intermédias não os incluem, e a bateria rápida passou de 198 para 201 testes.

| Fase | Computador do grupo | Ambiente de desenvolvimento |
|---|---|---|
| 0 | 24/24 | aprovados, exceto o teste dos contentores Docker, que não existem nesse ambiente |
| 1 | 63 aprovados (Fases 0 e 1), `lento` excluídos | 41/41 da Fase 1, incluindo os 2 `lento` |
| 2 | 97 aprovados | 34/34 da Fase 2 |
| 3 | 114 aprovados | 17 rápidos da Fase 3 + 4 `completo` aprovados |
| 4 | 137 aprovados; `verificar_fase4` 30/30 | 23 da Fase 4 aprovados |
| 5 | 154 aprovados; `verificar_fase5` 18/18 | 17 rápidos + 1 `completo` aprovados |
| 6 | 166 aprovados; `verificar_fase6` 13/13 | 12 da Fase 6 aprovados |
| 7 | 32 testes da Fase 7 aprovados; `verificar_fase7` 12/12; 43 cartões com dados | testes sem o serviço Metabase aprovados |
| Final (31/10/2026, depois da correção I75) | **201 aprovados, 0 ignorados, 0 falhados**, 7 não selecionados; 20 min 38 s | bateria rápida: **198 aprovados, 2 ignorados, 1 falhado** (= 201); `completo` **5/5** (9 min 27 s). Ver a nota abaixo |

**Nota sobre a bateria rápida no ambiente de desenvolvimento (31/10/2026).** O registo de progresso guarda o resumo "198 passed, 2 skipped" e indica que a única falha é o teste dos contentores Docker, que não existem nesse ambiente: 198 + 2 + 1 = 201. A saída original do pytest com os nomes dos testes ignorados não foi guardada. A folha "Testes" identifica como não executáveis nesse ambiente exatamente três testes:
- `test_fase0_docker::test_servicos_estao_healthy`, a falha (sem contentores);
- `test_fase7_metabase::test_metabase_ligado_ao_dw_so_de_leitura` e `test_fase7_metabase::test_seis_dashboards_criados_e_todos_os_cartoes_com_dados`, que precisam do serviço Metabase.

Estes dois testes do Metabase dependem de um *fixture* que ignora o teste quando o serviço não está acessível. A atribuição dos 2 ignorados a estes testes é, por isso, uma inferência a partir da folha e do código, não um registo nominal da execução. Os três foram aprovados no computador do grupo.

**Tabela E.4 — Estado de cada grupo de testes por ambiente**

| Grupo | Computador do grupo | Ambiente de desenvolvimento |
|---|---|---|
| Rápidos (201) | **201 aprovados** | 198 aprovados, 2 ignorados (Metabase), 1 falhado (contentores Docker) |
| `completo` (5) | **não executados** | aprovados |
| `lento` (2) | **não executados**, por opção (são destrutivos) | aprovados |

Os testes `completo` e `lento` **não foram executados no computador do grupo**. A sua validação vem só do ambiente de desenvolvimento, que usa o mesmo código e os mesmos CSV, verificados por SHA-256.

## E.4 Verificações adicionais

| Verificação | Ambiente | Resultado | Anexo |
|---|---|---|---|
| Auditoria técnica interna (scripts `a1`–`a6`; `a7` acrescentado na revisão do Capítulo 7) | desenvolvimento, com comparação com o DW do grupo através do Metabase (só os 14 objetos autorizados) | sem erros de dados nem de cálculo | F |
| Validação de ponta a ponta da cadeia de dados e análise | desenvolvimento (Linux), bases temporárias | igual ao DW de referência nos dados de negócio; `verificar_fase4/5/6` 30/30, 18/18, 13/13 | F |


# Anexo F — Evidências essenciais da auditoria interna e da validação de ponta a ponta {.anexo}

Este anexo reúne só as evidências essenciais. Os relatórios completos, os scripts, os registos de execução e os ficheiros de comparação ficam no repositório (Tabela F.6).

## F.1 Auditoria técnica interna (Fase 8, 31/10/2026)

**Âmbito da comparação com o DW do grupo.** O papel `metabase_leitura` **não** tem acesso a `raw`, `stg`, `ml`, `ctl` nem a `fact_compra`, `fact_relatorio_vendas` e `fact_reposicao`. Por isso, a comparação com o DW do grupo cobriu só os 14 objetos autorizados. A quarentena e os *watermarks* foram comparados através das vistas agregadas (`vw_qualidade_quarentena`, `vw_qualidade_watermark`); os talões e o relatório, através das vistas semanais por atributo. As tabelas `ml` não foram comparadas diretamente.

**Natureza.** A auditoria é **interna**: foi feita no âmbito do próprio projeto, com apoio de IA, e não por uma entidade externa. Os scripts `a1`–`a6` recalculam os resultados de forma independente da lógica de implementação das fases, a partir dos CSV ou dos factos de base. O script `a7` é uma verificação posterior, acrescentada na revisão do Capítulo 7 (teste anti-fuga dentro do período-alvo). Todos os scripts são só de leitura.

**Tabela F.1 — Verificações e resultados** (referência 2020-02-24)

| Verificação | Script | Resultado |
|---|---|---|
| CSV → origem: SHA-256 dos 5 CSV, contagens, somas, talões por produto × loja × dia | `a1_csv_origem.py` | reconciliação completa; 0 diferenças |
| Origem → DW: contagens, somas e diferenças explicadas pela quarentena | `a2_origem_dw.py` | talões 3 150 685 → 3 150 684 (1 duplicado, Q03); relatório, reposições, produtos, lojas e Google Trends iguais ou explicados (Q01–Q10) |
| Talões linha a linha (produto, loja, cliente, data e hora, unidades, data) | `a3_linha_a_linha.py` | 0 diferenças; 0 linhas só no DW |
| Indicadores: pares ativos, intensidade, crescimento, *z*-score, alertas, momentum | `a4_indicadores.py` | diferença 0 (13 685 linhas; momentum numa amostra de 1 250) |
| Precisão de ordenação (0,530) vs precisão dos alertas (37,5%) | `a5_top10_vs_alertas.py` | métricas diferentes, sem erro (Capítulo 7) |
| Métricas: WAPE e Spearman por produto; MAE, ganho e contagens por atributo | `a6_metricas.py` | diferença 0 (produto); ≤ 4,4 × 10⁻¹⁶ (126 comparações por atributo) |
| Anti-fuga dentro do período-alvo (verificação posterior) | `a7_variaveis_vs_alvo.py` | 1 479 072 linhas alteradas: o alvo muda em 5 463 produtos; nenhuma variável muda |
| Dashboards vs DW | testes da Fase 7 | iguais |
| DW do grupo vs DW de desenvolvimento: impressões digitais (contagens e somas), lidas através do Metabase do grupo com o papel só de leitura | consultas aos **14 objetos autorizados** do esquema `dw`: `fact_tendencia_atributo`, `fact_previsao`, `fact_interesse_pesquisa` e as vistas de talões, relatório, quarentena e *watermarks* | iguais; só as somas do nível atributo de `fact_previsao` diferem em ≤ 0,35, por causa do ETS (Windows vs Linux) |
| Segurança do Metabase | API do Metabase do grupo | papel de leitura com 14 objetos; problemas de configuração encontrados (Tabela F.2) |

**Tabela F.2 — Problemas encontrados e decisões**

| ID | Gravidade | Problema | Decisão e estado |
|---|---|---|---|
| M1 | média | Dashboard 2 sem distinção entre a precisão dos alertas e a precisão de ordenação | corrigido (I73) |
| M2 | média | Partilha pública do Metabase ativa | corrigido (I74) |
| M3 | média | Falta da ressalva de validade de 2019 no dashboard 2 | corrigido |
| B1 | baixa | Descrição imprecisa do momentum | descrição corrigida, sem mudar cálculos (I72) |
| B2 | baixa | Grupo "All Users" com SQL nativo e descargas | corrigido (I74) |
| B3 | baixa | Portas publicadas em `0.0.0.0`; credenciais predefinidas | portas só em `127.0.0.1` (I74); credenciais registadas como limitação |
| B4 | baixa | Gráficos de barras com "Outros" | mantido (cosmético) |
| B5, B6 | baixa | README e proposta técnica desatualizados | corrigidos |
| B7 | baixa | Coluna `por_resolver` não usada | mantida |
| I1, I2 | informativo | ETS entre plataformas; só dados estruturados | documentados |
| *Posterior* | média | Carga inicial interrompida não retomável (fora do âmbito da auditoria; encontrado na revisão do Capítulo 6) | corrigido (I75), com 3 testes novos |

As correções foram validadas no computador do grupo a 31/10/2026: 43 cartões com dados, `verificar_fase7` 12/12, 32 testes da Fase 7 e, depois de I75, a bateria rápida completa (201 aprovados).

## F.2 Validação de ponta a ponta da cadeia de dados e análise (31/10/2026)

**Âmbito.**
- **Validado:** a cadeia de dados e análise, reconstruída **em Linux** (ambiente de desenvolvimento) a partir de bases temporárias vazias, com a versão final do código e os CSV originais, à referência 2020-02-24.
- **Não validado nesta execução:** o Metabase, que **não** foi recriado num ambiente isolado; o arranque por Docker Compose; a execução no computador do grupo (Windows).
- **Sistema do grupo:** não foi usado nem alterado.

**Tabela F.3 — Condições verificadas antes de escrever**

| Condição | Evidência |
|---|---|
| Nenhuma ligação às bases do grupo | execução no ambiente de desenvolvimento |
| Bases temporárias novas com nomes próprios | `visuelle_origem_e2e_20261031` e `visuelle_dw_e2e_20261031`; confirmado que não existiam antes |
| Redirecionamento de todos os componentes | os pontos de entrada usam `carregar_config()`, e as variáveis de ambiente sobrepõem-se ao `.env`. Um guarda confirmou o servidor, a porta e `current_database()` antes de cada comando |
| Código final | SHA-256 dos 65 ficheiros de código, SQL e configuração igual ao do computador do grupo |
| CSV originais | iguais ao manifesto SHA-256 |
| Bases de referência do ambiente inalteradas | impressão digital por tabela igual antes e depois (`visuelle_origem`, `visuelle_dw`, `metabase_app`) |

**Tabela F.4 — Execução** (sequência do README)

| Passo | Duração | Resultado |
|---|---|---|
| Importação da origem | 48 s | 9 tabelas; 3 184 162 talões |
| Criação do DW, dimensões, atualização | cerca de 4 s | 11 ficheiros SQL; 5 577 produtos, 129 lojas, 96 atributos |
| Factos internos (carga inicial) | 1 min 52 s | 3 150 684 talões; 939 678 reposições; 1 280 416 semanas do relatório |
| Google Trends (carga inicial) | 2 s | 21 120 valores |
| Análise (todas as etapas) | 4 min 28 s | 13 685 linhas de tendência; 9 435 previsões por produto; 47 446 por atributo; 126 comparações |
| Verificações só de leitura | — | `verificar_fase4` 30/30; `verificar_fase5` 18/18; `verificar_fase6` 13/13 |

**Tabela F.5 — Comparação, só de leitura, com o DW de referência do ambiente de desenvolvimento**

A comparação foi feita com o DW de referência desse ambiente, **não** com o DW do computador do grupo. A equivalência entre os dois vem da auditoria (F.1).

| Objeto | Resultado |
|---|---|
| Origem (9 tabelas) | iguais em contagens e conteúdo |
| DW: 5 dimensões, 6 factos, 5 tabelas `ml`, 6 tabelas `raw` de incrementos, 3 de controlo (*watermarks*, regras, ficheiro externo) | 25 de 39 tabelas iguais em contagens e conteúdo, incluindo chaves; o ETS é igual, porque as duas bases foram calculadas em Linux |
| Quarentena | mesmo conteúdo; só o identificador interno difere |
| 14 tabelas com diferenças | todas técnicas ou de histórico: registo de execuções, deteções e erros de desenvolvimento; modo de aplicação dos ficheiros SQL; cópias da Fase 2 anteriores a I31; tabelas `stg` transitórias |

**Conclusão:** a cadeia de dados e análise foi reproduzida de raiz, com resultados de negócio iguais. O Metabase não foi recriado num ambiente isolado, por isso o requisito RM1 mantém-se **parcial**.

## F.3 Material no repositório

**Tabela F.6 — Evidências completas**

| Caminho | Conteúdo |
|---|---|
| `docs/auditoria_fase8.md` | relatório completo da auditoria |
| `docs/auditoria/a1_csv_origem.py` … `a7_variaveis_vs_alvo.py` | scripts de evidência, só de leitura |
| `docs/validacao_e2e.md` | relatório completo da validação de ponta a ponta |
| `docs/auditoria/e2e/` | guarda, impressão digital, comparação, registos de execução e resultados em JSON |


::: {.paisagem}
# Anexo G — Resultados completos {.anexo}

Resultados das tabelas `ml.avaliacao_deteccao` (40 linhas) e `ml.comparacao_atributo` (126 linhas), exportados só por leitura do DW de referência do ambiente de desenvolvimento (referência 2020-02-24). Nenhuma linha foi omitida. Os valores estão arredondados a 3 casas decimais; os CSV completos, com precisão total, ficam no repositório (`anexos/repositorio/G_avaliacao_deteccao.csv`, `G_comparacao_atributo.csv`). Não contêm dados individuais de clientes.

**Validade (Capítulo 7):** as origens de 2019 foram usadas na análise exploratória e **não são validação independente**.

**Ressalva sobre o período posterior.** No período 2019-12-23 a 2020-02 (Tabelas G.6 a G.8) há só 8 origens a 1 semana, 5 a 4 semanas e 1 a 8 semanas, isto é, 1 ou 2 blocos de *bootstrap*. **Os intervalos de confiança destas tabelas não permitem conclusões inferenciais fiáveis.** São apresentados só para que os resultados fiquem completos. Estas tabelas vêm do ambiente de desenvolvimento. A auditoria comparou com o DW do grupo as previsões guardadas em `fact_previsao`: iguais ao nível do produto; as somas do nível atributo diferem em ≤ 0,35, por causa do ETS. As tabelas `ml.avaliacao_deteccao` e `ml.comparacao_atributo` **não** foram comparadas diretamente com o DW do grupo, porque o papel só de leitura do Metabase não acede ao esquema `ml` (Anexo F).

## G.1 Deteção precoce por produto (`ml.avaliacao_deteccao`)

Métricas por corte trimestral da origem móvel. A variante `oficial` (lançamento = 1.ª reposição + 7 dias) é a que alimenta `fact_previsao`; `lancamento_mais_0` é a sensibilidade C2. Os modelos estão descritos no Capítulo 7 (7.2 e Tabela 7.5).

**Tabela G.1 — Deteção precoce, variante oficial**

| Corte | Modelo | Treino | Teste | WAPE | Spearman | Precisão top-10% |
|---|---|---|---|---|---|---|
| 2019-01-01 | `P_INGENUO_CAT` | 3286 | 537 | 0,692 | 0,219 | 0,148 |
| 2019-01-01 | `P_M0` | 3286 | 537 | 0,667 | 0,641 | 0,222 |
| 2019-01-01 | `P_M1_GT` | 3286 | 537 | 0,591 | 0,645 | 0,259 |
| 2019-01-01 | `P_M2_TALOES` | 3286 | 537 | 0,535 | 0,767 | 0,444 |
| 2019-01-01 | `P_M3_TALOES_GT` | 3286 | 537 | 0,556 | 0,734 | 0,481 |
| 2019-04-01 | `P_INGENUO_CAT` | 3847 | 524 | 0,629 | 0,277 | 0,196 |
| 2019-04-01 | `P_M0` | 3847 | 524 | 0,495 | 0,552 | 0,453 |
| 2019-04-01 | `P_M1_GT` | 3847 | 524 | 0,495 | 0,502 | 0,340 |
| 2019-04-01 | `P_M2_TALOES` | 3847 | 524 | 0,406 | 0,678 | 0,642 |
| 2019-04-01 | `P_M3_TALOES_GT` | 3847 | 524 | 0,412 | 0,678 | 0,623 |
| 2019-07-01 | `P_INGENUO_CAT` | 4312 | 486 | 0,532 | 0,247 | 0,267 |
| 2019-07-01 | `P_M0` | 4312 | 486 | 0,421 | 0,540 | 0,490 |
| 2019-07-01 | `P_M1_GT` | 4312 | 486 | 0,438 | 0,541 | 0,320 |
| 2019-07-01 | `P_M2_TALOES` | 4312 | 486 | 0,387 | 0,607 | 0,592 |
| 2019-07-01 | `P_M3_TALOES_GT` | 4312 | 486 | 0,398 | 0,607 | 0,531 |
| 2019-10-01 | `P_INGENUO_CAT` | 4789 | 338 | 0,555 | 0,019 | 0,114 |
| 2019-10-01 | `P_M0` | 4789 | 338 | 0,347 | 0,522 | 0,412 |
| 2019-10-01 | `P_M1_GT` | 4789 | 338 | 0,338 | 0,510 | 0,500 |
| 2019-10-01 | `P_M2_TALOES` | 4789 | 338 | 0,321 | 0,574 | 0,441 |
| 2019-10-01 | `P_M3_TALOES_GT` | 4789 | 338 | 0,301 | 0,599 | 0,382 |

**Tabela G.2 — Deteção precoce, variante de sensibilidade lancamento_mais_0**

| Corte | Modelo | Treino | Teste | WAPE | Spearman | Precisão top-10% |
|---|---|---|---|---|---|---|
| 2019-01-01 | `P_INGENUO_CAT` | 3306 | 426 | 0,523 | 0,310 | 0,136 |
| 2019-01-01 | `P_M0` | 3306 | 426 | 0,480 | 0,536 | 0,140 |
| 2019-01-01 | `P_M1_GT` | 3306 | 426 | 0,509 | 0,501 | 0,163 |
| 2019-01-01 | `P_M2_TALOES` | 3306 | 426 | 0,498 | 0,557 | 0,256 |
| 2019-01-01 | `P_M3_TALOES_GT` | 3306 | 426 | 0,506 | 0,528 | 0,279 |
| 2019-04-01 | `P_INGENUO_CAT` | 3877 | 491 | 0,626 | 0,266 | 0,246 |
| 2019-04-01 | `P_M0` | 3877 | 491 | 0,486 | 0,540 | 0,460 |
| 2019-04-01 | `P_M1_GT` | 3877 | 491 | 0,495 | 0,523 | 0,300 |
| 2019-04-01 | `P_M2_TALOES` | 3877 | 491 | 0,417 | 0,678 | 0,480 |
| 2019-04-01 | `P_M3_TALOES_GT` | 3877 | 491 | 0,415 | 0,685 | 0,460 |
| 2019-07-01 | `P_INGENUO_CAT` | 4346 | 534 | 0,522 | 0,262 | 0,279 |
| 2019-07-01 | `P_M0` | 4346 | 534 | 0,449 | 0,524 | 0,370 |
| 2019-07-01 | `P_M1_GT` | 4346 | 534 | 0,449 | 0,496 | 0,296 |
| 2019-07-01 | `P_M2_TALOES` | 4346 | 534 | 0,381 | 0,639 | 0,500 |
| 2019-07-01 | `P_M3_TALOES_GT` | 4346 | 534 | 0,390 | 0,616 | 0,426 |
| 2019-10-01 | `P_INGENUO_CAT` | 4802 | 285 | 0,562 | −0,003 | 0,094 |
| 2019-10-01 | `P_M0` | 4802 | 285 | 0,350 | 0,487 | 0,310 |
| 2019-10-01 | `P_M1_GT` | 4802 | 285 | 0,318 | 0,444 | 0,345 |
| 2019-10-01 | `P_M2_TALOES` | 4802 | 285 | 0,304 | 0,634 | 0,379 |
| 2019-10-01 | `P_M3_TALOES_GT` | 4802 | 285 | 0,278 | 0,632 | 0,414 |

## G.2 Previsão por atributo (`ml.comparacao_atributo`)

Comparação emparelhada de cada modelo com o sazonal ingénuo nas mesmas linhas. Ganho = 1 − MAE ÷ MAE do sazonal ingénuo (puro ou com constante); IC 95% por *bootstrap* em blocos de 4 semanas (400 réplicas). MAE na escala log; WAPE e viés na escala da intensidade. A comparação está dividida por período e tipo de atributo; na montagem, estas tabelas usam orientação horizontal.

**Tabela G.3 — Categoria, origens de 2019 (não independentes)**

| Modelo | h | n | Origens | MAE | MAE B0 | Ganho vs B0 | Ganho vs B0 c/ const. | IC 95% inf. | IC 95% sup. | MASE | WAPE | Viés |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_B0_CONST` | 1 | 889 | 50 | 0,430 | 0,424 | −0,014 | 0,000 | −0,030 | −0,002 | 0,916 | 0,466 | 0,152 |
| `A_B0_CONST` | 4 | 886 | 50 | 0,427 | 0,420 | −0,017 | 0,000 | −0,027 | −0,008 | 0,914 | 0,463 | 0,144 |
| `A_B0_CONST` | 8 | 883 | 50 | 0,425 | 0,426 | 0,001 | 0,000 | −0,006 | 0,009 | 0,915 | 0,444 | 0,084 |
| `A_B0_PURO` | 1 | 889 | 50 | 0,424 | 0,424 | 0,000 | 0,014 | 0,000 | 0,000 | 0,901 | 0,455 | 0,131 |
| `A_B0_PURO` | 4 | 886 | 50 | 0,420 | 0,420 | 0,000 | 0,016 | 0,000 | 0,000 | 0,897 | 0,448 | 0,114 |
| `A_B0_PURO` | 8 | 883 | 50 | 0,426 | 0,426 | 0,000 | −0,001 | 0,000 | 0,000 | 0,917 | 0,448 | 0,099 |
| `A_ETS` | 1 | 476 | 50 | 0,255 | 0,276 | 0,076 | 0,096 | −0,050 | 0,183 | 0,707 | 0,273 | 0,033 |
| `A_ETS` | 4 | 473 | 50 | 0,307 | 0,280 | −0,097 | −0,070 | −0,211 | 0,027 | 0,844 | 0,347 | 0,029 |
| `A_ETS` | 8 | 469 | 50 | 0,324 | 0,287 | −0,130 | −0,134 | −0,270 | 0,020 | 0,917 | 0,353 | 0,033 |
| `A_GT` | 1 | 889 | 50 | 0,430 | 0,424 | −0,016 | −0,002 | −0,028 | −0,005 | 0,918 | 0,465 | 0,143 |
| `A_GT` | 4 | 886 | 50 | 0,428 | 0,420 | −0,018 | −0,001 | −0,028 | −0,007 | 0,915 | 0,461 | 0,135 |
| `A_GT` | 8 | 883 | 50 | 0,425 | 0,426 | 0,002 | 0,001 | −0,005 | 0,010 | 0,915 | 0,443 | 0,079 |
| `A_MOMENTUM` | 1 | 889 | 50 | 0,372 | 0,424 | 0,121 | 0,133 | 0,065 | 0,171 | 0,805 | 0,399 | 0,063 |
| `A_MOMENTUM` | 4 | 886 | 50 | 0,397 | 0,420 | 0,055 | 0,070 | 0,023 | 0,089 | 0,858 | 0,411 | 0,052 |
| `A_MOMENTUM` | 8 | 883 | 50 | 0,412 | 0,426 | 0,031 | 0,030 | 0,005 | 0,054 | 0,895 | 0,418 | 0,020 |
| `A_MOMENTUM_ACEL` | 1 | 889 | 50 | 0,371 | 0,424 | 0,125 | 0,137 | 0,075 | 0,174 | 0,802 | 0,398 | 0,067 |
| `A_MOMENTUM_ACEL` | 4 | 886 | 50 | 0,397 | 0,420 | 0,055 | 0,070 | 0,027 | 0,084 | 0,857 | 0,411 | 0,052 |
| `A_MOMENTUM_ACEL` | 8 | 883 | 50 | 0,412 | 0,426 | 0,032 | 0,031 | 0,006 | 0,055 | 0,895 | 0,417 | 0,017 |
| `A_MOMENTUM_GT` | 1 | 889 | 50 | 0,373 | 0,424 | 0,119 | 0,131 | 0,070 | 0,167 | 0,807 | 0,399 | 0,060 |
| `A_MOMENTUM_GT` | 4 | 886 | 50 | 0,398 | 0,420 | 0,054 | 0,069 | 0,021 | 0,091 | 0,858 | 0,410 | 0,046 |
| `A_MOMENTUM_GT` | 8 | 883 | 50 | 0,413 | 0,426 | 0,029 | 0,028 | 0,000 | 0,054 | 0,898 | 0,418 | 0,012 |

**Tabela G.4 — Cor, origens de 2019 (não independentes)**

| Modelo | h | n | Origens | MAE | MAE B0 | Ganho vs B0 | Ganho vs B0 c/ const. | IC 95% inf. | IC 95% sup. | MASE | WAPE | Viés |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_B0_CONST` | 1 | 468 | 50 | 0,290 | 0,285 | −0,018 | 0,000 | −0,041 | 0,002 | 0,883 | 0,311 | 0,090 |
| `A_B0_CONST` | 4 | 468 | 50 | 0,292 | 0,284 | −0,029 | 0,000 | −0,046 | −0,014 | 0,899 | 0,314 | 0,108 |
| `A_B0_CONST` | 8 | 467 | 50 | 0,290 | 0,289 | −0,004 | 0,000 | −0,011 | 0,004 | 0,901 | 0,305 | 0,067 |
| `A_B0_PURO` | 1 | 468 | 50 | 0,285 | 0,285 | 0,000 | 0,018 | 0,000 | 0,000 | 0,866 | 0,301 | 0,046 |
| `A_B0_PURO` | 4 | 468 | 50 | 0,284 | 0,284 | 0,000 | 0,029 | 0,000 | 0,000 | 0,870 | 0,297 | 0,042 |
| `A_B0_PURO` | 8 | 467 | 50 | 0,289 | 0,289 | 0,000 | 0,004 | 0,000 | 0,000 | 0,897 | 0,300 | 0,038 |
| `A_ETS` | 1 | 450 | 50 | 0,220 | 0,246 | 0,108 | 0,125 | −0,024 | 0,204 | 0,759 | 0,243 | 0,032 |
| `A_ETS` | 4 | 450 | 50 | 0,255 | 0,245 | −0,039 | −0,007 | −0,186 | 0,089 | 0,889 | 0,279 | 0,033 |
| `A_ETS` | 8 | 450 | 50 | 0,293 | 0,254 | −0,151 | −0,148 | −0,295 | 0,004 | 1,016 | 0,326 | 0,052 |
| `A_GT` | 1 | 468 | 50 | 0,294 | 0,285 | −0,033 | −0,015 | −0,067 | −0,009 | 0,898 | 0,318 | 0,096 |
| `A_GT` | 4 | 468 | 50 | 0,298 | 0,284 | −0,050 | −0,020 | −0,078 | −0,023 | 0,919 | 0,324 | 0,116 |
| `A_GT` | 8 | 467 | 50 | 0,293 | 0,289 | −0,016 | −0,012 | −0,034 | 0,003 | 0,909 | 0,310 | 0,077 |
| `A_MOMENTUM` | 1 | 468 | 50 | 0,267 | 0,285 | 0,060 | 0,077 | 0,026 | 0,089 | 0,823 | 0,282 | 0,039 |
| `A_MOMENTUM` | 4 | 468 | 50 | 0,282 | 0,284 | 0,007 | 0,035 | −0,014 | 0,026 | 0,865 | 0,296 | 0,056 |
| `A_MOMENTUM` | 8 | 467 | 50 | 0,289 | 0,289 | −0,002 | 0,001 | −0,011 | 0,009 | 0,900 | 0,304 | 0,063 |
| `A_MOMENTUM_ACEL` | 1 | 468 | 50 | 0,266 | 0,285 | 0,066 | 0,083 | 0,037 | 0,102 | 0,817 | 0,280 | 0,038 |
| `A_MOMENTUM_ACEL` | 4 | 468 | 50 | 0,282 | 0,284 | 0,005 | 0,033 | −0,015 | 0,024 | 0,868 | 0,298 | 0,058 |
| `A_MOMENTUM_ACEL` | 8 | 467 | 50 | 0,290 | 0,289 | −0,003 | 0,001 | −0,012 | 0,007 | 0,901 | 0,304 | 0,061 |
| `A_MOMENTUM_GT` | 1 | 468 | 50 | 0,272 | 0,285 | 0,045 | 0,062 | 0,012 | 0,075 | 0,838 | 0,288 | 0,045 |
| `A_MOMENTUM_GT` | 4 | 468 | 50 | 0,290 | 0,284 | −0,021 | 0,008 | −0,066 | 0,010 | 0,892 | 0,309 | 0,065 |
| `A_MOMENTUM_GT` | 8 | 467 | 50 | 0,296 | 0,289 | −0,024 | −0,020 | −0,053 | −0,004 | 0,921 | 0,314 | 0,072 |

**Tabela G.5 — Tecido, origens de 2019 (não independentes)**

| Modelo | h | n | Origens | MAE | MAE B0 | Ganho vs B0 | Ganho vs B0 c/ const. | IC 95% inf. | IC 95% sup. | MASE | WAPE | Viés |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_B0_CONST` | 1 | 933 | 50 | 0,434 | 0,418 | −0,038 | 0,000 | −0,065 | −0,015 | 0,993 | 0,453 | 0,184 |
| `A_B0_CONST` | 4 | 928 | 50 | 0,438 | 0,420 | −0,044 | 0,000 | −0,081 | −0,016 | 1,018 | 0,460 | 0,200 |
| `A_B0_CONST` | 8 | 914 | 50 | 0,437 | 0,425 | −0,030 | 0,000 | −0,058 | −0,009 | 1,018 | 0,453 | 0,173 |
| `A_B0_PURO` | 1 | 933 | 50 | 0,418 | 0,418 | 0,000 | 0,037 | 0,000 | 0,000 | 0,957 | 0,418 | 0,082 |
| `A_B0_PURO` | 4 | 928 | 50 | 0,420 | 0,420 | 0,000 | 0,043 | 0,000 | 0,000 | 0,975 | 0,420 | 0,087 |
| `A_B0_PURO` | 8 | 914 | 50 | 0,425 | 0,425 | 0,000 | 0,029 | 0,000 | 0,000 | 0,989 | 0,424 | 0,087 |
| `A_ETS` | 1 | 277 | 50 | 0,284 | 0,320 | 0,111 | 0,138 | −0,042 | 0,210 | 0,815 | 0,305 | 0,031 |
| `A_ETS` | 4 | 273 | 50 | 0,362 | 0,320 | −0,129 | −0,096 | −0,348 | 0,051 | 1,039 | 0,399 | 0,059 |
| `A_ETS` | 8 | 272 | 50 | 0,400 | 0,328 | −0,218 | −0,185 | −0,521 | 0,019 | 1,165 | 0,439 | 0,087 |
| `A_GT` | 1 | 933 | 50 | 0,435 | 0,418 | −0,041 | −0,003 | −0,074 | −0,018 | 0,996 | 0,452 | 0,180 |
| `A_GT` | 4 | 928 | 50 | 0,440 | 0,420 | −0,047 | −0,003 | −0,074 | −0,022 | 1,021 | 0,456 | 0,190 |
| `A_GT` | 8 | 914 | 50 | 0,439 | 0,425 | −0,034 | −0,003 | −0,057 | −0,012 | 1,021 | 0,451 | 0,164 |
| `A_MOMENTUM` | 1 | 933 | 50 | 0,396 | 0,418 | 0,052 | 0,087 | −0,002 | 0,099 | 0,912 | 0,406 | 0,108 |
| `A_MOMENTUM` | 4 | 928 | 50 | 0,422 | 0,420 | −0,006 | 0,037 | −0,036 | 0,022 | 0,983 | 0,428 | 0,115 |
| `A_MOMENTUM` | 8 | 914 | 50 | 0,433 | 0,425 | −0,019 | 0,011 | −0,034 | −0,003 | 1,009 | 0,436 | 0,115 |
| `A_MOMENTUM_ACEL` | 1 | 933 | 50 | 0,394 | 0,418 | 0,057 | 0,092 | 0,005 | 0,105 | 0,907 | 0,403 | 0,106 |
| `A_MOMENTUM_ACEL` | 4 | 928 | 50 | 0,422 | 0,420 | −0,006 | 0,037 | −0,040 | 0,020 | 0,982 | 0,429 | 0,118 |
| `A_MOMENTUM_ACEL` | 8 | 914 | 50 | 0,432 | 0,425 | −0,017 | 0,013 | −0,030 | −0,004 | 1,008 | 0,434 | 0,109 |
| `A_MOMENTUM_GT` | 1 | 933 | 50 | 0,397 | 0,418 | 0,051 | 0,086 | −0,002 | 0,093 | 0,912 | 0,404 | 0,104 |
| `A_MOMENTUM_GT` | 4 | 928 | 50 | 0,422 | 0,420 | −0,005 | 0,037 | −0,028 | 0,021 | 0,983 | 0,423 | 0,106 |
| `A_MOMENTUM_GT` | 8 | 914 | 50 | 0,434 | 0,425 | −0,023 | 0,007 | −0,041 | −0,004 | 1,014 | 0,435 | 0,109 |

**Tabela G.6 — Categoria, origens de 2019-12-23 a 2020-02 (amostra pequena)**

| Modelo | h | n | Origens | MAE | MAE B0 | Ganho vs B0 | Ganho vs B0 c/ const. | IC 95% inf. | IC 95% sup. | MASE | WAPE | Viés |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_B0_CONST` | 1 | 140 | 8 | 0,398 | 0,398 | −0,001 | 0,000 | −0,006 | 0,002 | 0,967 | 0,408 | −0,050 |
| `A_B0_CONST` | 4 | 86 | 5 | 0,450 | 0,452 | 0,005 | 0,000 | 0,000 | 0,022 | 1,091 | 0,488 | −0,040 |
| `A_B0_CONST` | 8 | 16 | 1 | 0,494 | 0,520 | 0,051 | 0,000 | — | — | 1,288 | 0,692 | 0,655 |
| `A_B0_PURO` | 1 | 140 | 8 | 0,398 | 0,398 | 0,000 | 0,001 | 0,000 | 0,000 | 0,965 | 0,409 | −0,035 |
| `A_B0_PURO` | 4 | 86 | 5 | 0,452 | 0,452 | 0,000 | −0,005 | 0,000 | 0,000 | 1,097 | 0,492 | −0,030 |
| `A_B0_PURO` | 8 | 16 | 1 | 0,520 | 0,520 | 0,000 | −0,054 | — | — | 1,362 | 0,744 | 0,718 |
| `A_ETS` | 1 | 64 | 8 | 0,397 | 0,373 | −0,062 | −0,059 | −0,118 | −0,014 | 1,291 | 0,470 | −0,013 |
| `A_ETS` | 4 | 40 | 5 | 0,455 | 0,387 | −0,176 | −0,182 | −0,233 | −0,157 | 1,499 | 0,549 | 0,036 |
| `A_ETS` | 8 | 8 | 1 | 0,392 | 0,480 | 0,182 | 0,122 | — | — | 1,254 | 0,600 | 0,563 |
| `A_GT` | 1 | 18 | 1 | 0,275 | 0,270 | −0,018 | −0,011 | — | — | 0,668 | 0,344 | −0,054 |
| `A_GT` | 4 | 18 | 1 | 0,343 | 0,344 | 0,003 | 0,007 | — | — | 0,826 | 0,353 | −0,230 |
| `A_GT` | 8 | 16 | 1 | 0,505 | 0,520 | 0,030 | −0,022 | — | — | 1,317 | 0,711 | 0,668 |
| `A_MOMENTUM` | 1 | 140 | 8 | 0,429 | 0,398 | −0,077 | −0,076 | −0,164 | 0,046 | 1,080 | 0,463 | 0,092 |
| `A_MOMENTUM` | 4 | 86 | 5 | 0,488 | 0,452 | −0,080 | −0,085 | −0,181 | −0,052 | 1,210 | 0,539 | −0,002 |
| `A_MOMENTUM` | 8 | 16 | 1 | 0,459 | 0,520 | 0,119 | 0,071 | — | — | 1,197 | 0,626 | 0,578 |
| `A_MOMENTUM_ACEL` | 1 | 140 | 8 | 0,431 | 0,398 | −0,083 | −0,082 | −0,178 | 0,051 | 1,092 | 0,468 | 0,107 |
| `A_MOMENTUM_ACEL` | 4 | 86 | 5 | 0,487 | 0,452 | −0,078 | −0,084 | −0,177 | −0,051 | 1,209 | 0,539 | 0,002 |
| `A_MOMENTUM_ACEL` | 8 | 16 | 1 | 0,456 | 0,520 | 0,124 | 0,076 | — | — | 1,190 | 0,622 | 0,573 |
| `A_MOMENTUM_GT` | 1 | 18 | 1 | 0,250 | 0,270 | 0,073 | 0,080 | — | — | 0,606 | 0,294 | −0,081 |
| `A_MOMENTUM_GT` | 4 | 18 | 1 | 0,366 | 0,344 | −0,064 | −0,060 | — | — | 0,875 | 0,359 | −0,270 |
| `A_MOMENTUM_GT` | 8 | 16 | 1 | 0,475 | 0,520 | 0,086 | 0,037 | — | — | 1,239 | 0,655 | 0,597 |

*IC sem valor inferencial: 1 ou 2 blocos de* bootstrap *(ver a ressalva no início).*

**Tabela G.7 — Cor, origens de 2019-12-23 a 2020-02 (amostra pequena)**

| Modelo | h | n | Origens | MAE | MAE B0 | Ganho vs B0 | Ganho vs B0 c/ const. | IC 95% inf. | IC 95% sup. | MASE | WAPE | Viés |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_B0_CONST` | 1 | 72 | 8 | 0,313 | 0,312 | −0,004 | 0,000 | −0,008 | −0,002 | 1,094 | 0,335 | 0,047 |
| `A_B0_CONST` | 4 | 45 | 5 | 0,359 | 0,360 | 0,002 | 0,000 | −0,034 | 0,018 | 1,257 | 0,411 | 0,050 |
| `A_B0_CONST` | 8 | 9 | 1 | 0,541 | 0,536 | −0,008 | 0,000 | — | — | 1,899 | 0,849 | 0,849 |
| `A_B0_PURO` | 1 | 72 | 8 | 0,312 | 0,312 | 0,000 | 0,004 | 0,000 | 0,000 | 1,090 | 0,332 | 0,037 |
| `A_B0_PURO` | 4 | 45 | 5 | 0,360 | 0,360 | 0,000 | −0,002 | 0,000 | 0,000 | 1,261 | 0,409 | 0,024 |
| `A_B0_PURO` | 8 | 9 | 1 | 0,536 | 0,536 | 0,000 | 0,008 | — | — | 1,884 | 0,840 | 0,840 |
| `A_ETS` | 1 | 72 | 8 | 0,362 | 0,312 | −0,161 | −0,156 | −0,467 | 0,020 | 1,286 | 0,400 | −0,006 |
| `A_ETS` | 4 | 45 | 5 | 0,438 | 0,360 | −0,215 | −0,218 | −0,264 | −0,102 | 1,566 | 0,520 | 0,069 |
| `A_ETS` | 8 | 9 | 1 | 0,344 | 0,536 | 0,360 | 0,365 | — | — | 1,210 | 0,473 | 0,363 |
| `A_GT` | 1 | 9 | 1 | 0,191 | 0,183 | −0,042 | −0,024 | — | — | 0,647 | 0,203 | 0,026 |
| `A_GT` | 4 | 9 | 1 | 0,233 | 0,228 | −0,022 | −0,033 | — | — | 0,831 | 0,255 | −0,068 |
| `A_GT` | 8 | 9 | 1 | 0,570 | 0,536 | −0,062 | −0,054 | — | — | 2,021 | 0,921 | 0,921 |
| `A_MOMENTUM` | 1 | 72 | 8 | 0,341 | 0,312 | −0,093 | −0,089 | −0,175 | 0,045 | 1,199 | 0,379 | 0,128 |
| `A_MOMENTUM` | 4 | 45 | 5 | 0,386 | 0,360 | −0,073 | −0,076 | −0,138 | −0,046 | 1,358 | 0,444 | 0,044 |
| `A_MOMENTUM` | 8 | 9 | 1 | 0,525 | 0,536 | 0,022 | 0,030 | — | — | 1,837 | 0,815 | 0,815 |
| `A_MOMENTUM_ACEL` | 1 | 72 | 8 | 0,353 | 0,312 | −0,131 | −0,126 | −0,197 | −0,018 | 1,244 | 0,396 | 0,147 |
| `A_MOMENTUM_ACEL` | 4 | 45 | 5 | 0,385 | 0,360 | −0,068 | −0,071 | −0,166 | −0,027 | 1,350 | 0,445 | 0,065 |
| `A_MOMENTUM_ACEL` | 8 | 9 | 1 | 0,520 | 0,536 | 0,030 | 0,038 | — | — | 1,822 | 0,806 | 0,806 |
| `A_MOMENTUM_GT` | 1 | 9 | 1 | 0,151 | 0,183 | 0,175 | 0,189 | — | — | 0,506 | 0,157 | −0,082 |
| `A_MOMENTUM_GT` | 4 | 9 | 1 | 0,243 | 0,228 | −0,063 | −0,075 | — | — | 0,855 | 0,262 | −0,136 |
| `A_MOMENTUM_GT` | 8 | 9 | 1 | 0,536 | 0,536 | 0,001 | 0,009 | — | — | 1,884 | 0,841 | 0,841 |

*IC sem valor inferencial: 1 ou 2 blocos de* bootstrap *(ver a ressalva no início).*

**Tabela G.8 — Tecido, origens de 2019-12-23 a 2020-02 (amostra pequena)**

| Modelo | h | n | Origens | MAE | MAE B0 | Ganho vs B0 | Ganho vs B0 c/ const. | IC 95% inf. | IC 95% sup. | MASE | WAPE | Viés |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_B0_CONST` | 1 | 116 | 8 | 0,394 | 0,386 | −0,021 | 0,000 | −0,028 | −0,014 | 0,977 | 0,450 | 0,178 |
| `A_B0_CONST` | 4 | 67 | 5 | 0,411 | 0,405 | −0,015 | 0,000 | −0,033 | −0,009 | 1,035 | 0,468 | 0,185 |
| `A_B0_CONST` | 8 | 11 | 1 | 0,693 | 0,676 | −0,025 | 0,000 | — | — | 1,861 | 1,101 | 0,976 |
| `A_B0_PURO` | 1 | 116 | 8 | 0,386 | 0,386 | 0,000 | 0,021 | 0,000 | 0,000 | 0,954 | 0,433 | 0,135 |
| `A_B0_PURO` | 4 | 67 | 5 | 0,405 | 0,405 | 0,000 | 0,015 | 0,000 | 0,000 | 1,016 | 0,453 | 0,133 |
| `A_B0_PURO` | 8 | 11 | 1 | 0,676 | 0,676 | 0,000 | 0,025 | — | — | 1,819 | 1,058 | 0,917 |
| `A_ETS` | 1 | 66 | 8 | 0,428 | 0,433 | 0,012 | 0,036 | 0,003 | 0,019 | 1,083 | 0,468 | 0,054 |
| `A_ETS` | 4 | 38 | 5 | 0,552 | 0,458 | −0,205 | −0,173 | −0,285 | −0,057 | 1,406 | 0,696 | 0,265 |
| `A_ETS` | 8 | 6 | 1 | 0,747 | 0,911 | 0,180 | 0,196 | — | — | 2,008 | 1,264 | 0,781 |
| `A_GT` | 1 | 17 | 1 | 0,334 | 0,315 | −0,060 | −0,022 | — | — | 0,846 | 0,361 | 0,081 |
| `A_GT` | 4 | 15 | 1 | 0,312 | 0,298 | −0,047 | −0,045 | — | — | 0,758 | 0,356 | 0,125 |
| `A_GT` | 8 | 11 | 1 | 0,711 | 0,676 | −0,052 | −0,026 | — | — | 1,908 | 1,151 | 1,037 |
| `A_MOMENTUM` | 1 | 116 | 8 | 0,467 | 0,386 | −0,211 | −0,186 | −0,448 | 0,031 | 1,183 | 0,556 | 0,276 |
| `A_MOMENTUM` | 4 | 67 | 5 | 0,448 | 0,405 | −0,106 | −0,089 | −0,121 | −0,066 | 1,134 | 0,523 | 0,157 |
| `A_MOMENTUM` | 8 | 11 | 1 | 0,682 | 0,676 | −0,008 | 0,017 | — | — | 1,804 | 1,073 | 0,877 |
| `A_MOMENTUM_ACEL` | 1 | 116 | 8 | 0,486 | 0,386 | −0,262 | −0,235 | −0,479 | −0,038 | 1,232 | 0,591 | 0,306 |
| `A_MOMENTUM_ACEL` | 4 | 67 | 5 | 0,459 | 0,405 | −0,134 | −0,117 | −0,155 | −0,081 | 1,170 | 0,538 | 0,169 |
| `A_MOMENTUM_ACEL` | 8 | 11 | 1 | 0,678 | 0,676 | −0,003 | 0,022 | — | — | 1,794 | 1,062 | 0,860 |
| `A_MOMENTUM_GT` | 1 | 17 | 1 | 0,303 | 0,315 | 0,041 | 0,075 | — | — | 0,740 | 0,284 | −0,039 |
| `A_MOMENTUM_GT` | 4 | 15 | 1 | 0,298 | 0,298 | −0,000 | 0,002 | — | — | 0,732 | 0,336 | 0,028 |
| `A_MOMENTUM_GT` | 8 | 11 | 1 | 0,690 | 0,676 | −0,020 | 0,005 | — | — | 1,832 | 1,101 | 0,927 |

*IC sem valor inferencial: 1 ou 2 blocos de* bootstrap *(ver a ressalva no início).*

**Códigos dos modelos por atributo** (catálogo `dim_modelo`; Capítulo 7, Tabela 7.8):

- `A_B0_CONST`: Sazonal ingénuo com constante
- `A_B0_PURO`: Sazonal ingénuo puro
- `A_ETS`: ETS / Holt-Winters
- `A_GT`: Regressão com Google Trends
- `A_MOMENTUM`: Regressão com momentum dos talões
- `A_MOMENTUM_ACEL`: Regressão com momentum e aceleração
- `A_MOMENTUM_GT`: Regressão com momentum e Google Trends

**Códigos dos modelos por produto:**

- `P_INGENUO_CAT`: Média da categoria (ingénuo)
- `P_M0`: M0 — informação de lançamento
- `P_M1_GT`: M1 — lançamento + Google Trends
- `P_M2_TALOES`: M2 — lançamento + talões dos primeiros 14 dias
- `P_M3_TALOES_GT`: M3 — talões + Google Trends

:::


# Anexo H — Guia de instalação e execução {.anexo}

Este guia reproduz a secção "Utilização" do `README.md`, atualizada a 01/11/2026 (alteração só documental). A versão anterior do README tinha três problemas, corrigidos aqui e no README: a ordem de arranque do Metabase, a ativação do ambiente virtual em PowerShell e a separação entre testes rápidos e destrutivos (H.4).

Todos os comandos usam scripts, opções e serviços que existem no repositório: os serviços são os do `docker/docker-compose.yml` (`postgres_origem`, `postgres_dw`, `metabase`). As credenciais e os segredos aparecem só como marcadores (`<...>`). Os valores reais ficam no `.env` de cada instalação, que não é versionado.

## H.1 Pré-requisitos

- Docker Desktop.
- Python: a versão **comprovadamente usada e testada** é a 3.14, no computador do grupo e no ambiente de desenvolvimento. O README declara 3.10 ou superior como mínimo, mas as versões 3.10 a 3.13 **não foram testadas**.
- A pasta do Visuelle 2.0 ao lado do repositório (`../visuelle2/visuelle2`), ou indicada em `DADOS_ORIGEM_DIR`. Os CSV originais nunca são alterados (D5) e não fazem parte do repositório.

## H.2 Configuração

O ficheiro `.env` é criado a partir de `.env.example` e lido pelo Docker Compose e pelo Python (I1). As variáveis de ambiente do sistema sobrepõem-se ao `.env`.

**Tabela H.1 — Variáveis de configuração**

| Variável | Função | Valor |
|---|---|---|
| `ORIGEM_DB`, `ORIGEM_USER`, `ORIGEM_PASSWORD`, `ORIGEM_HOST`, `ORIGEM_PORT` | base de origem | `<nome>`, `<utilizador>`, `<palavra-passe>`, `<servidor>`, `<porta>` (por omissão, 5434) |
| `DW_DB`, `DW_USER`, `DW_PASSWORD`, `DW_HOST`, `DW_PORT` | *data warehouse* | `<nome>`, `<utilizador>`, `<palavra-passe>`, `<servidor>`, `<porta>` (por omissão, 5433) |
| `METABASE_PORT` | porta do Metabase | `<porta>` (por omissão, 3000) |
| `METABASE_LEITURA_USER`, `METABASE_LEITURA_PASSWORD` | papel PostgreSQL só de leitura usado pelo Metabase | `<utilizador>`, `<palavra-passe>` |
| `METABASE_APP_DB`, `METABASE_APP_USER`, `METABASE_APP_PASSWORD` | base de metadados do Metabase | `<nome>`, `<utilizador>`, `<palavra-passe>` |
| `METABASE_ADMIN_EMAIL`, `METABASE_ADMIN_PASSWORD` | administrador do Metabase | `<email>`, `<palavra-passe>` |
| `DADOS_ORIGEM_DIR` | pasta dos CSV do Visuelle 2.0 | `<caminho>` |

**Segurança.** As palavras-passe predefinidas de `.env.example` servem só para desenvolvimento local, com as portas ligadas a `127.0.0.1`. Não são adequadas a produção e têm de ser substituídas antes de qualquer disponibilização a terceiros (Capítulo 9).

## H.3 Sequência de execução

Comandos para Windows (PowerShell), na raiz do projeto. As alternativas para Linux e macOS estão nos comentários.

### 1. Ambiente Python e configuração

```powershell
copy .env.example .env                       # Linux/macOS: cp .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1                 # Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Arranque só das duas bases PostgreSQL

O Metabase **não** arranca ainda: a sua base de metadados só é criada no passo 8.

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw
docker compose --env-file .env -f docker/docker-compose.yml ps    # ambos "healthy"
```

### 3. Verificações iniciais

```powershell
python -m src.config                         # configuração e CSV encontrados
python -m src.utils.integridade verificar    # CSV originais intactos
python -m src.utils.bd                       # ligação às duas bases
```

### 4. Base de origem (Fase 1)

```powershell
python -m src.bootstrap.importar_origem      # cria e povoa visuelle_origem (~1 min)
```

A opção `--recriar` reimporta a origem e apaga os dados existentes (ver H.5).

### 5. Data warehouse e dimensões (Fase 2)

```powershell
python -m src.bootstrap.criar_dw             # esquemas raw/stg/dw/ml/ctl, controlo e dimensões
python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24
```

### 6. Factos internos e Google Trends (Fases 3 e 4)

```powershell
python -m src.bootstrap.criar_dw --atualizar # aplica ficheiros SQL novos a um DW existente (não apaga dados)
python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24
python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24
```

Cargas seguintes, por data de referência:

```powershell
python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia AAAA-MM-DD
```

### 7. Análise: indicadores, deteção precoce e previsão (Fases 5 e 6)

`--etapa todas` já inclui a previsão por atributo e a avaliação. A etapa `previsao` **não** precisa de ser executada outra vez.

```powershell
python -m src.main_analise --etapa todas --data-referencia 2020-02-24
python -m src.utils.verificar_fase5          # verificação só de leitura
python -m src.utils.verificar_fase6          # verificação só de leitura + comparação com o sazonal ingénuo
```

O README indica, em comentário, `python -m src.main_analise --etapa previsao --data-referencia 2020-02-24`. Esse comando só serve para repetir **apenas** a previsão; não faz parte da sequência de instalação.

### 8. Metabase e dashboards (Fase 7)

Primeiro prepara-se o servidor do DW: o papel só de leitura e a base `metabase_app`. Só depois se arranca o Metabase.

```powershell
python -m src.bootstrap.configurar_metabase  # utilizador só de leitura + base de metadados (antes do 1.º arranque)
docker compose --env-file .env -f docker/docker-compose.yml up -d metabase
python -m src.metabase.provisionar           # cria/atualiza a ligação e os 6 dashboards (idempotente); http://localhost:3000
python -m src.utils.verificar_fase7          # verificação só de leitura
```

### 9. Testes de verificação normal (não destrutivos)

```powershell
python -m pytest -m "not lento and not completo"   # bateria rápida (201 testes)
```

Os testes rápidos **não são destrutivos para a origem**: nenhum escreve em `visuelle_origem`, e os que carregam dados usam bases temporárias. Também **não são estritamente só de leitura** sobre o DW principal. Os 4 testes de idempotência (Fases 3, 4, 5 e 6) repetem as cargas e a análise no DW principal, à mesma data de referência. Confirmam que os dados de negócio não mudam, mas criam registos técnicos: novas linhas em `ctl.execucao` e atualização de `dim_produto.atualizado_em`, por exemplo (Capítulo 6, 6.7).

### 10. Parar os serviços

```powershell
docker compose --env-file .env -f docker/docker-compose.yml stop
```

`stop` para os contentores e mantém os volumes de dados.

## H.4 Correções em relação à versão anterior do README

| Ponto | README anterior | README atual e este guia | Razão |
|---|---|---|---|
| Arranque | `up -d` sem serviços no passo 2, o que arranca também o Metabase | `up -d postgres_origem postgres_dw` no passo 2; `up -d metabase` só depois de `configurar_metabase` | o `docker-compose.yml` diz que a base `metabase_app` tem de existir antes do 1.º arranque do Metabase. `configurar_metabase.py` recusa correr se algum dos 14 objetos do `dw` ainda não existir, e no fim indica como passo seguinte `docker compose … up -d metabase` |
| Ativação em PowerShell | `.venv\Scripts\activate` | `.\.venv\Scripts\Activate.ps1` | forma explícita para PowerShell |
| Previsão | `--etapa previsao` como passo próprio | omitido da sequência | já incluída em `--etapa todas` |
| Testes | `python -m pytest` listado ao lado dos outros | só a bateria rápida como verificação normal; os outros comandos em H.5 | `python -m pytest` inclui os 2 testes `lento`, que recriam a origem |
| Parar | `down` (e `down -v`) | `stop` | `stop` não remove contentores nem volumes |
| Verificação da Fase 4 | não listada | continua não listada | o módulo `src.utils.verificar_fase4` existe e foi usado na validação (Anexos E e F), mas não faz parte da sequência do README |

**Aplicação.** Estas correções foram aplicadas à secção "Utilização" do `README.md` a 01/11/2026. É uma alteração só documental: nenhum script, opção ou serviço foi alterado.

## H.5 Comandos longos ou destrutivos (não usar nas bases principais)

| Comando | Efeito | Quando usar |
|---|---|---|
| `python -m pytest -m completo` | carrega todo o histórico em bases temporárias (vários minutos) | validação completa, num ambiente com tempo disponível |
| `python -m pytest -m lento` e `python -m pytest` (todos) | os 2 testes `lento` **apagam e recriam a base de origem** do ambiente em que correm | só num ambiente descartável; não foram executados no computador do grupo |
| `python -m src.bootstrap.importar_origem --recriar` | reimporta a origem e apaga os dados existentes | só quando se quer refazer a origem de propósito |
| `docker compose … down -v` | remove os contentores **e os volumes de dados** | nunca sobre uma instalação que se queira manter |

**Carga inicial interrompida.** Repete-se `--modo inicial` à mesma data de referência: a carga retoma as fontes em falta (I75).

## H.6 Tempos medidos

**Tabela H.2 — Tempos registados**

| Passo | Tempo | Ambiente |
|---|---|---|
| Importação da origem | 48 s (o README indica ~1 min) | desenvolvimento (validação de ponta a ponta) |
| Carga inicial dos factos internos | cerca de 1 min 40 s (Fase 3); 1 min 52 s (validação de ponta a ponta) | desenvolvimento |
| Análise completa (`--etapa todas`) | 4 min 28 s | desenvolvimento (validação de ponta a ponta) |
| Bateria rápida de testes | 20 min 38 s | computador do grupo |
| Testes `completo` | entre 6 min 30 s e 9 min 27 s | desenvolvimento |


# Anexo I — Inventário de scripts e consultas {.anexo}

Inventário dos ficheiros de código do repositório: caminho, função e número de linhas, verificado a 31/10/2026 na versão final (SHA-256 igual no computador do grupo e no ambiente de desenvolvimento). A função vem do cabeçalho de cada ficheiro. **O código não é reproduzido**: são cerca de 1 700 linhas de SQL e 4 700 de Python, que ficam no repositório.

## I.1 SQL — base de origem e *data warehouse*

**Tabela I.1 — Ficheiros SQL** (aplicados por ordem numérica: `importar_origem.py` aplica os da origem; `criar_dw.py` aplica os do DW)

| Ficheiro | Linhas | Função |
|---|---|---|
| `database/sources/origem_schema.sql` | 113 | esquema da base de origem (sistema operacional simulado): tabelas e chaves primárias |
| `database/sources/origem_indices.sql` | 42 | chaves estrangeiras e índices da origem, aplicados depois da carga em massa |
| `database/dw/01_esquemas.sql` | 22 | esquemas (camadas) do DW: `raw`, `stg`, `dw`, `ml`, `ctl` |
| `database/dw/02_ctl.sql` | 97 | controlo de execuções, *watermarks*, quarentena e catálogo das regras de qualidade |
| `database/dw/03_raw.sql` | 35 | aterragem (`raw`) das extrações para as dimensões |
| `database/dw/04_stg.sql` | 21 | preparação transitória (`stg`) das dimensões |
| `database/dw/05_dimensoes.sql` | 121 | as 5 dimensões e os membros especiais |
| `database/dw/06_factos_internos.sql` | 308 | factos internos (talões, reposições, relatório de vendas), com `raw` e `stg` |
| `database/dw/07_google_trends.sql` | 89 | fonte externa Google Trends (`raw`, `stg`, facto, registo do ficheiro externo) |
| `database/dw/08_factos_analiticos.sql` | 92 | factos analíticos: `fact_tendencia_atributo`, `fact_previsao` |
| `database/dw/09_ml.sql` | 91 | camada analítica `ml` (tabelas regeneráveis) |
| `database/dw/10_vistas.sql` | 99 | vista de avaliação dos modelos e tabela de comparação com IC |
| `database/dw/11_vistas_bi.sql` | 118 | vistas para os dashboards (acesso do Metabase) |

## I.2 SQL — consultas dos dashboards

**Tabela I.2 — Consultas** (43 consultas no total, que dão os 43 cartões do Metabase)

| Ficheiro | Linhas | Dashboard |
|---|---|---|
| `database/queries/01_tendencias_atributo.sql` | 79 | 1 — tendências por categoria, cor e tecido (RSD1) |
| `database/queries/02_deteccao_precoce.sql` | 124 | 2 — deteção precoce: produtos promissores (RSD2) |
| `database/queries/03_previsoes_vs_observado.sql` | 66 | 3 — previsões versus valores observados (RSD3) |
| `database/queries/04_avaliacao_modelos.sql` | 56 | 4 — avaliação e comparação dos modelos (RSD4) |
| `database/queries/05_vendas_google_trends.sql` | 55 | 5 — vendas e interesse de pesquisa, comparação descritiva (RSD5) |
| `database/queries/06_qualidade_dados.sql` | 53 | 6 — qualidade dos dados e quarentena (RSD6) |

## I.3 Python

**Tabela I.3 — Módulos Python** (sem os ficheiros `__init__.py`)

| Ficheiro | Linhas | Função |
|---|---|---|
| `src/config.py` | 141 | configuração central (`.env` e variáveis de ambiente) |
| `src/main_etl.py` | 477 | orquestrador do ETL: etapas, modos, transações por fonte, retoma |
| `src/main_analise.py` | 265 | orquestrador da análise: tendências, deteção, sensibilidade, previsão |
| `src/bootstrap/importar_origem.py` | 307 | criação e povoamento da origem a partir dos 4 CSV internos |
| `src/bootstrap/criar_dw.py` | 176 | criação ou atualização da estrutura do DW |
| `src/bootstrap/configurar_metabase.py` | 97 | papel só de leitura e base de metadados do Metabase |
| `src/etl/extratores/extract_origem.py` | 128 | extração da origem (só leitura) |
| `src/etl/extratores/extract_gtrends.py` | 105 | extração do Google Trends, com cópia datada |
| `src/etl/transforms/transform_dimensoes.py` | 123 | transformações das dimensões |
| `src/etl/transforms/transform_compras.py` | 55 | transformação dos talões |
| `src/etl/transforms/transform_relatorio.py` | 47 | transformação do relatório de vendas |
| `src/etl/transforms/transform_reposicoes.py` | 52 | transformação das reposições |
| `src/etl/transforms/transform_gtrends.py` | 72 | transformação do Google Trends |
| `src/etl/transforms/validacoes.py` | 78 | regras de qualidade (catálogo `ctl.regra_qualidade`) |
| `src/etl/loaders/loader.py` | 250 | carga no DW (`COPY`, inserção idempotente) |
| `src/analise/extracao.py` | 54 | leitura dos dados de entrada das análises |
| `src/analise/painel.py` | 169 | painel par × semana e agregados por atributo |
| `src/analise/indicadores.py` | 137 | indicadores de tendência por atributo e semana |
| `src/analise/variaveis.py` | 125 | variáveis de deteção precoce conhecidas em D+14 |
| `src/analise/deteccao_precoce.py` | 110 | modelos de deteção precoce, origem móvel e métricas |
| `src/analise/previsao.py` | 167 | previsão da procura por atributo |
| `src/analise/avaliacao.py` | 74 | avaliação emparelhada e intervalos de confiança |
| `src/analise/catalogo_modelos.py` | 47 | catálogo dos modelos (fonte de `dim_modelo`) |
| `src/metabase/dashboards.py` | 223 | especificação dos 6 dashboards |
| `src/metabase/provisionar.py` | 315 | provisionamento do Metabase pela API REST |
| `src/metabase/consultas.py` | 84 | leitura e execução das consultas fora do Metabase (testes) |
| `src/utils/bd.py` | 34 | ligações às bases |
| `src/utils/controlo.py` | 87 | controlo das execuções e *watermarks* |
| `src/utils/quarentena.py` | 73 | registo na quarentena |
| `src/utils/integridade.py` | 78 | integridade dos CSV (manifesto SHA-256) |
| `src/utils/verificar_fase4.py` … `verificar_fase7.py` | 178, 130, 116, 110 | verificações só de leitura das Fases 4 a 7 |

## I.4 Outros ficheiros do repositório

| Caminho | Conteúdo |
|---|---|
| `docker/docker-compose.yml` | serviços PostgreSQL (origem e DW) e Metabase v0.58.38 |
| `requirements.txt`, `pytest.ini` | dependências Python e marcadores dos testes |
| `tests/` | 12 ficheiros de testes de aceitação (Anexo E) |
| `data/sources/manifesto_sha256.csv` | manifesto SHA-256 dos 5 CSV originais |
| `notebooks/analise_exploratoria/` | scripts e resultados da análise exploratória |
| `docs/relatorio/figuras/` | figuras, ficheiros BPMN e scripts de geração |
| `docs/auditoria/` | scripts de auditoria e validação de ponta a ponta (Anexo F) |
