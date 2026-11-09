# Relatório — índice

**Estado:** índice aprovado pelo grupo a 31/10/2026. No ponto 4.1, as "entrevistas simuladas" foram substituídas por análise documental (sem entrevistas).

**Estrutura:**
- O modelo oficial do docente ainda não existe. Usa-se provisoriamente a **estrutura do enunciado** (pontos 1 a 9), com a organização do relatório da NextByte (2025/26):
  - viabilidade em 4 eixos;
  - planeamento com Gantt;
  - requisitos RSD/RO/RC/RM com MoSCoW;
  - Kimball;
  - mapeamentos fonte-destino (STM) por fonte;
  - BPMN de cada carga;
  - um dashboard por requisito;
  - análise crítica.
- Quando o modelo do docente chegar, os capítulos mudam de lugar sem reescrita.

**Regra:** tudo o que o relatório descreve tem de existir no código e estar coberto por testes ou pela auditoria. A NextByte descrevia componentes que não existiam.

**Fontes de verdade, por ordem de prioridade:**
1. código e bases;
2. `decisoes.md` e `faseN_*.md`;
3. `plano_implementacao.md`;
4. `auditoria_fase8.md`.

`proposta_tecnica.md` está **substituída** e só serve para o histórico do desenho.

Legenda: ✅ material existente que se aproveita · 🆕 a produzir · ⚠️ atenção.

---

## Elementos iniciais
Capa, grupo, resumo e *abstract*, palavras-chave, índices (geral, figuras, tabelas), lista de siglas (DW, ETL, STM, RSD/RO/RC/RM, MASE, WAPE, GT…).

## 1. Introdução: definição, contexto, motivação e objetivos (ponto 1)
1.1 Contexto: o retalho de moda *fast fashion* e a deteção precoce de tendências
1.2 A empresa: Nuna Lie e o dataset Visuelle 2.0 (fontes, períodos, volumes)
1.3 Motivação e problema: decidir cedo o que repor, com dados heterogéneos
1.4 Objetivos (gerais e mensuráveis)
1.5 Âmbito e o que fica de fora: preços em euros, imagens, lojas georreferenciadas, dados não estruturados
1.6 Estrutura do relatório

- ✅ `contexto_novo_chat.md` §3 (dataset: 5 CSV, volumes, SHA-256); `registo_progresso.md` §2 (escolha da empresa).
- ✅ Decisões de âmbito D1–D10 (`decisoes.md`).
- ✅ Análise exploratória (`notebooks/analise_exploratoria/README.md`) como motivação: os talões dos primeiros 14 dias antecipam o resto do ciclo.

## 2. Análise de viabilidade (ponto 2)
2.1 Técnica: dados disponíveis, ferramentas *open source*, volume (≈ 3,2 M talões, 1,8 GB de DW)
2.2 Económica: custos (software livre, infraestrutura local) vs ganhos (reposição, ruturas, saldos)
2.3 Organizacional: perfis envolvidos, mudança de processos
2.4 Legal e ética: RGPD (identificadores de cliente pseudonimizados, não anonimizados), Google Trends, sem dados pessoais nos dashboards
2.5 Vantagens e ganhos operacionais esperados (ligados aos RSD)

- ✅ Números reais: auditoria §2.1–2.3, dimensão das bases.
- ✅ Resultados que suportam os ganhos: deteção precoce M2 (WAPE 0,412, Spearman 0,657); alertas (37,5% de precisão, 65,8% de cobertura).
- ⚠️ Os ganhos financeiros são **estimativas qualitativas**: o dataset não tem preços absolutos.
- 🆕 Texto dos 4 eixos (formato da NextByte).

## 3. Planeamento e caracterização global do sistema (ponto 3)
3.1 *Stakeholders* e equipa (fictícios, como na NextByte)
3.2 Metodologia por fases (0–8) com testes de aceitação em cada uma
3.3 Cronograma (Gantt) e marcos
3.4 Arquitetura global: componentes e serviços (Docker Compose: 2 PostgreSQL + Metabase; Python)
3.5 Processos: angariação, transformação, integração, visualização e análise
3.6 Medidas de sucesso

- ✅ `plano_implementacao.md` (fases e testes); `acompanhamento_projeto.xlsx` (plano de fases, datas, estado).
- ✅ README (arquitetura em texto); `docker/docker-compose.yml`.
- 🆕 Gantt (a partir da folha de acompanhamento).
- 🆕 Diagrama de arquitetura (componentes, camadas e fluxos).

## 4. Levantamento de requisitos e perfis de utilização (ponto 4)
4.1 Plano de levantamento de requisitos, para o sistema e para cada processo (acrescentado a 09/11/2026, achado C2a-01 da auditoria)
4.2 Método efetivamente seguido (análise documental: enunciado, dataset, análise exploratória, aulas e NextByte; sem entrevistas)
4.3 Perfis de utilização: direção, gestor de categoria, planeamento e reposição, marketing/CRM, engenheiro de dados, cientista de dados, analista BI
4.4 Requisitos de suporte à decisão (**RSD1–RSD6**), cada um com data, prioridade MoSCoW, justificação e agente de decisão
4.5 Requisitos de ordem operacional (RO), de controlo (RC) e de manutenção (RM)
4.6 Requisitos por processo: integração, transformação, visualização, análise
4.7 Matriz perfil × processo e perfil × requisito
4.8 Áreas operacionais: recursos físicos e humanos, serviços, informação e integração (exigido pelo enunciado)
4.9 Rastreabilidade entre requisitos, implementação e testes

- ✅ RSD1–RSD6 e perfis (`fase7_metabase.md` §6).
- ✅ Regras de qualidade Q01–Q10 (base de RC); anti-fuga C1 (requisito de controlo).
- 🆕 RO/RC/RM com MoSCoW.
- 🆕 Matriz perfil × processo.
- 🆕 Análise por área operacional: compras, logística e reposição, lojas, marketing, direção.

## 5. Sistemas de dados (ponto 5)
5.1 Tipos de sistemas: fontes (CSV de fornecedor), sistema operacional simulado (OLTP), DW dimensional, camada analítica, metadados de controlo
5.2 Caracterização das fontes: estruturadas; *batch*/*pull*; grão; heterogeneidade de origem, canal, grão e semântica
5.3 Base de origem `visuelle_origem`: modelo relacional, chaves, justificações
5.4 Data Warehouse `visuelle_dw` (Kimball em 4 passos):
- processos;
- grão;
- dimensões;
- factos;
- matriz de barramento;
- camadas `raw`/`stg`/`dw`/`ml`/`ctl`.
5.5 Medidas sem ambiguidade: talões ≠ relatório (I35); níveis produto/atributo (C3)
5.6 Diferenças face à NextByte e justificações

- ✅ Diagramas `modelo_origem.mmd` e `modelo_dw_fase2–6.png` (🆕 um diagrama dimensional final consolidado e o PNG da origem).
- ✅ `fase1_origem.md`, `fase2_dw.md`, `decisoes.md` (I1–I74).
- ✅ Auditoria §2.2: 46 objetos, chaves primárias e estrangeiras validadas.

## 6. Sistema de integração de dados (ponto 6)
6.1 Arquitetura do ETL: extração, transformação e carga; orquestração (`main_etl.py`) e controlo de execuções
6.2 Carga incremental simulada: data de referência e watermarks. Não é CDC; o CDC fica como alternativa de produção (PL04)
6.3 Mapeamentos fonte-destino (STM), por fonte:
- talões;
- relatório e descontos;
- reposições;
- dimensões;
- Google Trends.
6.4 Qualidade de dados: regras Q01–Q10, quarentena com identidade estável, resultados
6.5 Fonte externa: Google Trends (manifesto SHA-256, aterragem datada, −1 ≠ 0)
6.6 BPMN de cada carga
6.7 Idempotência, recusas, falhas e recuperação
6.8 Reconciliação origem → DW (evidência)

- ✅ `fase3_factos.md`, `fase4_google_trends.md`.
- ✅ Auditoria §2.3–2.4 (talões iguais linha a linha; quarentena 3 381 / 1 / 1 / 1 / 3 / 222 / 3 / 6).
- ✅ Testes da Fase 3 (equivalência incremental = carga única).
- 🆕 BPMN de cada carga (formato PL02 e NextByte).
- 🆕 Tabelas STM consolidadas.

## 7. Sistema de visualização e análise de dados (ponto 7)
7.1 Indicadores de tendência: intensidade por par ativo, crescimento homólogo, momentum, aceleração, *z*-score robusto
7.2 Deteção precoce por produto (D+14):
- variáveis;
- modelos M0–M3 e o ingénuo;
- origem móvel;
- alertas.
7.3 Previsão da procura por categoria, cor e tecido (1, 4 e 8 semanas):
- sazonal ingénuo;
- ETS;
- regressões com momentum;
- variantes com Google Trends.
7.4 Prevenção de fuga de informação (C1) e como foi testada
7.5 Avaliação:
- métricas MAE, MASE, WAPE, viés, Spearman, top-10%;
- comparação emparelhada e intervalos de confiança;
- distinção entre a precisão dos alertas e a precisão de ordenação.
7.6 Google Trends: hipótese testada e resultado negativo
7.7 Metabase: 6 dashboards (um por RSD), segurança e permissões

- ✅ `fase5_analise.md`, `fase6_previsao.md`, `fase7_metabase.md`; `docs/auditoria/` (recálculos independentes).
- ✅ Tabelas de resultados:
  - revalidação M0 → M2;
  - ganhos por horizonte com IC;
  - período 2019-12 a 2020-02;
  - 53% vs 37,5%.
- ✅ Diagrama `modelo_dw_fase6.png`.
- 🆕 Capturas dos 6 dashboards (tiradas do Metabase do grupo).

## 8. Construção, validação e documentação; justificação das ferramentas (ponto 8)
8.1 Implementação por fases e estrutura do repositório
8.2 Justificação das ferramentas:
- PostgreSQL 16;
- Python (pandas, SQLAlchemy, scikit-learn, statsmodels);
- Metabase v0.58;
- Docker Compose;
- pytest.
8.3 Estratégia de testes: testes de aceitação por fase, anti-fuga com dados reais, testes `completo`
8.4 Validação no computador do grupo, por fase
8.5 Auditoria técnica global (Fase 8)
8.6 Reprodutibilidade: do zero com os comandos do README; dashboards como código

- ✅ README; `registo_progresso.md` (resultados por fase).
- ✅ Folha "Testes" do acompanhamento.
- ✅ `auditoria_fase8.md`.
- ✅ Validação de ponta a ponta da cadeia de dados e análise a partir de bases vazias (`validacao_e2e.md`, 31/10/2026); Metabase isolado por fazer.

## 9. Análise crítica e melhorias (ponto 9)
9.1 Resultados: o que funciona e o que não funciona
- o momentum ajuda a 1 semana;
- os talões dos primeiros 14 dias melhoram a deteção;
- o Google Trends, o ETS e a constante não melhoram.
9.2 Limitações e pressupostos:
- só clientes fidelizados;
- relatório de vendas selecionado;
- par ativo e lançamento aproximados;
- 2019 não é validação independente;
- poucas origens em 2020;
- DW a 2020-02-24;
- momentum com numerador de todos os pares (I72);
- ETS diferente entre plataformas;
- só dados estruturados.
9.3 Aplicação num contexto real (CDC, frequência das cargas, monitorização dos modelos)
9.4 Ações corretivas e melhorias (inclui as correções da auditoria)
9.5 Comparação com a NextByte: o que se corrigiu

- ✅ Secções "Limitações" e "Notas para o relatório" de cada `faseN_*.md`; auditoria §3–§7; decisões I51, I52, I58 e I63–I65.

## 10. Conclusão

## Referências
Visuelle 2.0 (artigo do dataset), documentação de PostgreSQL, Metabase, scikit-learn e statsmodels, Hyndman (sazonal ingénuo, MASE), Kimball, aulas PL01–PL05.

## Anexos
- A. Dicionário de dados (origem e DW)
- B. Scripts SQL (01–11) e consultas dos dashboards (01–06)
- C. Regras de qualidade e quarentena
- D. Resultados completos (`ml.comparacao_atributo`, `ml.avaliacao_deteccao`)
- E. Testes de aceitação por fase
- F. Evidências da auditoria
- G. Guia de instalação e execução

---

## Trabalho novo necessário (resumo)

| Elemento | Capítulo | Base |
|---|---|---|
| Diagrama de arquitetura | 3, 5 | README, compose, camadas |
| Gantt | 3 | folha "Plano de fases" |
| Requisitos RO/RC/RM, MoSCoW, matrizes perfil × processo | 4 | RSD1–RSD6, regras Q, C1 |
| Áreas operacionais | 4 | dataset e perfis |
| Diagrama dimensional final + PNG da origem | 5 | `.mmd` existentes |
| STM consolidados | 6 | `fase3`/`fase4` |
| BPMN de cada carga (talões, relatório, reposições, dimensões, GT, análise) | 6 | código do ETL |
| Capturas dos dashboards | 7 | Metabase do grupo |
| Texto de viabilidade e análise crítica | 2, 9 | auditoria e limitações |

**Proposta de ordem de escrita:**
1. Capítulos 5–7: os mais técnicos, onde há mais material verificado.
2. Capítulos 3–4.
3. Capítulos 1–2.
4. Capítulos 8–9 e a conclusão.

Cada capítulo será revisto pelo grupo antes de avançar.
