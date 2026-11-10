# Auditoria inicial do repositório do projeto ZAZA (Visuelle 2.0 / Nuna Lie)

**Data:** 2026-11-08 (execução a 2026-11-07 e 2026-11-08) · **Commit auditado:** `2641f0f` (ramo `main`, único commit) · **Repositório:** `DGomes-17/Engenharia-de-Sistemas-de-Dados` · **Âmbito:** áreas A–N do brief `prompt-auditoria-inicial.md`, só leitura · **Método:** inventário e execução reproduzida num clone limpo (Windows), análise por área com agentes independentes, verificação adversarial de cada achado de severidade Média ou superior (três lentes para Crítica/Alta), crítico de completude; evidência em `docs/auditoria/evidencias/` e comandos em `docs/auditoria/comandos-executados.md`.

**Convenções.** Severidades: Crítica (impede um requisito obrigatório ou invalida resultados), Alta, Média, Baixa, Sugestão. Estado de verificação da evidência: Confirmado (ficheiro aberto ou comando executado pela auditoria), Provável (inferido), Não verificado. Resultado da revisão adversarial: Confirmado, Parcial (reformulado), Refutado (passa para `achados-descartados.md`), Não aplicável (Baixa/Sugestão), Não revisto. Caminhos relativos à raiz do repositório. Os achados avaliam artefactos, não pessoas.

## Índice

- 1. Resumo executivo
- 2. Inventário e mapa do repositório
- 3. Execução e reprodutibilidade (área B)
- 4. Matriz de conformidade com o enunciado
- 5. Achados por área
- 6. Hipóteses: confirmadas, parciais e refutadas
- 7. Organização proposta do repositório
- 8. Plano de avanço até 20/12/2026
- 9. Decisões que o grupo tem de tomar
- 10. Skills, plugins e MCP recomendados (por aprovar)
- 11. Preparação da apresentação: perguntas difíceis e lacunas
- 12. Riscos e mitigação
- 13. Proposta de alterações ao `CLAUDE.md` (sem aplicar)
- Anexo A. Referências (APA 7)
- Anexo B. O que não foi verificado (e porquê)
- Anexo C. Entradas prontas a colar


## 1. Resumo executivo

### 1.1 Veredicto

O repositório está tecnicamente sólido e muito mais avançado do que «começou a implementação» sugere. O sistema completo — origem PostgreSQL que simula o sistema operacional, Data Warehouse em camadas (`raw`/`stg`/`dw`/`ml`/`ctl`) alimentado por um ETL incremental com watermarks e quarentena, indicadores de tendência normalizados pelo sortido, deteção precoce por produto aos 14 dias, previsão por categoria, cor e tecido com avaliação rigorosa, e seis dashboards Metabase provisionados por código — **foi reproduzido de ponta a ponta num clone limpo em Windows**, com os números de negócio iguais aos registados pelo repositório, idempotência confirmada e **208 de 208 testes aprovados**. **Não há nenhum achado Crítico.** As lacunas são de **enquadramento, explicação e conformidade formal do relatório**: falta o plano de levantamento de requisitos (entregável 4, a única lacuna de conteúdo de severidade Alta), o enquadramento big data e dos 5 V, uma fonte semi ou não estruturada, as alternativas e os trade-offs de cada decisão, os pressupostos explícitos e o registo da proveniência dos dados. O maior risco para a nota não está no código mas na **defesa oral**: o critério que mais pesa é a explicação das decisões, e o conhecimento está concentrado num histórico de um único commit e um único autor. **Recomendação:** não reescrever o sistema; usar as seis semanas para decidir o âmbito (decisões D-01 a D-04 até 13/11), transformar os 18 rascunhos de ADR em explicação nos capítulos 4–9, e preparar os cinco membros para a defesa (secções 8 e 11).

### 1.2 Prontidão estimada por entregável

Regra e detalhe na secção 4.1 (cobertura de sub-pontos: Cumprido 100, Parcial 50, Em falta 0). A percentagem não mede a qualidade da explicação; a coluna «Leitura» dá essa avaliação.

| # | Entregável | Prontidão | Leitura |
|---|---|---:|---|
| 1 | Contexto, motivação e objetivos | 71% | bom texto; faltam o enquadramento big data/5 V e a empresa idealizada ZAZA (C1-01, A5-01) |
| 2 | Viabilidade | 100% | completa, incluindo a vertente legal (RGPD, licença dos dados) |
| 3 | Plano e componentes/serviços | 100% | coincide com a configuração real; falta o calendário até 20/12 (C2a-06) |
| 4 | Plano de requisitos + perfis↔processos | 75% | perfis e matrizes bons; **não há plano de levantamento de requisitos** (C2a-01, Alta) |
| 5 | Tipos de sistemas de dados | 75% | bem descrito; só fontes estruturadas e uma tecnologia; requisitos não referenciados (C2b-01, C2b-02) |
| 6 | Sistema de integração | 82% | o ponto mais forte do trabalho (transações por fonte, watermarks, quarentena, idempotência) |
| 7 | Visualização e análise com ML | 95% | completo e honesto; falta medir a antecedência da deteção (H-01) |
| 8 | Construção, validação e ferramentas | 67% | validação forte; ferramentas sem alternativas comparadas; estado «RM1 parcial» desatualizado (C2b-03, C2c-01) |
| 9 | Análise crítica | 83% | invulgarmente honesta; pressupostos por explicitar (C2c-02) |
| | **Média** | **83%** | |

### 1.3 Cinco riscos principais (detalhe na secção 12)

1. **Defesa oral com conhecimento concentrado** (N-01, Alta): cinco membros terão de explicar decisões tomadas num processo com um único commit e apoio extensivo de IA. Mitigação: componentes atribuídos, ADR como guião, dois ensaios.
2. **Explicação das decisões sem alternativas nem trade-offs** (C2b-03): é o critério que mais pesa e o relatório raramente diz o que foi rejeitado e porquê. Mitigação: aprovar os ADR retroativos e integrá-los nos capítulos 5–8.
3. **Entregável 4 sem plano de levantamento de requisitos** (C2a-01, Alta). Mitigação: escrever o plano por processo (técnicas, participantes, calendário) na semana de 16–22/11.
4. **Big data e 5 V por enquadrar** (C1-01, D-01): o enunciado abre com «envolvendo big data» e o relatório não usa o termo nem analisa a escalabilidade. Mitigação: secção com o que é real e emulado, medições desta auditoria e plano de escala.
5. **Variedade de fontes só estruturada** (C2b-01) e **proveniência dos dados por registar** (K-01). Mitigação: decisões D-01 e D-10 na primeira semana.

### 1.4 Cinco pontos fortes

1. **Reprodutibilidade verificada:** pipeline do README sem erros num clone limpo em Windows; 68 contagens e somas iguais às do repositório (3 diferenças explicadas pelo ETS); 208/208 testes aprovados; Metabase recriado do zero com 43 cartões e 12/12 verificações.
2. **Engenharia de dados rigorosa:** uma transação por fonte com watermark, bloqueio e recusa de modos inválidos; quarentena Q01–Q10 com identidade estável; a 2.ª execução não altera nenhum dado de negócio (42 tabelas iguais).
3. **Rigor metodológico:** regras anti-fuga aplicadas a dados, estatísticas e limiares, com testes de perturbação; procura normalizada por par produto×loja ativo, para não confundir decisões de compra com procura.
4. **Avaliação honesta:** comparação emparelhada com o sazonal ingénuo e intervalos de confiança por bootstrap em blocos; resultados negativos (Google Trends, horizontes de 4 e 8 semanas) apresentados como resultados; 2019 declarado como não independente.
5. **Visualização como código e com menor privilégio:** seis dashboards reconstruídos por script; papel só de leitura sobre 14 objetos agregados, sem acesso a talões nem a identificadores de cliente; consultas com p95 ≤ 251 ms. A documentação é extensa e numericamente exata (mais de 30 números do relatório recalculados pela auditoria).

### 1.5 Como ler este relatório e notas de método

- Secções 2–3: o que existe e o que foi executado; 4: conformidade; 5: achados com evidência; 6: hipóteses; 7–9: o que fazer (organização, plano, decisões); 10: ferramentas; 11–12: apresentação e riscos; 13: alterações ao `CLAUDE.md`. Anexos: referências (A), não verificado (B), entradas prontas a colar (C), inventário detalhado (D, em `evidencias/inventario-detalhado.md`).
- **Método:** inventário (6 agentes), execução inline num clone limpo, análise por área (as áreas C1–C2c por agentes independentes; as áreas D–N pelo auditor principal, depois de a execução em larga escala ter sido interrompida por consumo excessivo de recursos), fusão de duplicados (128 → 73 achados) e verificação adversarial de todos os achados de severidade Média ou superior por três revisores independentes, um por lote, cada um com as três lentes (refutação, severidade, evidência). Nenhum achado foi refutado; 23 foram reformulados, quase sempre com descida de severidade. O enunciado de um dos revisores indicava que problemas de arrumação do repositório raramente passam de Baixa, o que pode ter favorecido descidas nesse lote; as justificações apresentadas assentam em evidência e foram aceites.
- **Erros do próprio auditor**, registados em `comandos-executados.md`: um caminho relativo errado no primeiro arranque (repetido de imediato) e duas cópias concorrentes de um teste longo depois de uma interrupção da sessão (repetido sozinho, aprovado).
- **Ficheiros:** este relatório; `adr-rascunhos/` (18 ADR + índice); `achados-descartados.md`; `comandos-executados.md`; `evidencias/`.

---

## 2. Inventário e mapa do repositório

### 2.1 Factos de base

| Item | Valor |
|---|---|
| Repositório | `DGomes-17/Engenharia-de-Sistemas-de-Dados` (privado), ramo único `main` |
| Commit auditado | `2641f0f` (2026-11-01 14:52 UTC), **único commit** do repositório (squash de todo o trabalho), um só autor |
| Colaboradores no GitHub | 4 contas para 5 membros: `DGomes-17` (Diogo Gomes, administrador), `abenjas7` (Diogo Borges), `hugo7979` (Hugo Martins), `serginho355` (Sérgio); sem conta para Tiago Mendes (a confirmar) |
| Dimensão | 230 ficheiros versionados em 30 pastas; pack Git de 31,7 MiB, dos quais ≈ 93% são binários gerados (PDF, DOCX e PNG do relatório) |
| Código | `src/` 43 ficheiros Python (4 740 linhas); `tests/` 12 ficheiros (3 032 linhas, 176 funções, 208 testes recolhidos); `database/` 19 ficheiros SQL (1 681 linhas) |
| Documentação | 47 ficheiros Markdown em `docs/` (≈ 9 900 linhas escritas à mão + 8 109 geradas), rascunho do relatório com 10 capítulos e 9 anexos, 88 decisões em `docs/decisoes.md` |
| Dados | nenhum dado bruto no repositório nem no histórico; manifesto SHA-256 dos 5 CSV usados; os CSV são lidos de `DADOS_ORIGEM_DIR` (fora do Git) |
| Estado declarado | Fases 0–7 concluídas; Fase 8 (auditoria interna e validação de ponta a ponta) feita; relatório em revisão (`README.md`, `docs/registo_progresso.md`) |
| Instruções para assistentes | nenhum `CLAUDE.md`/`AGENTS.md` no repositório; o papel equivalente é desempenhado por `docs/contexto_novo_chat.md` (regras de trabalho, caminhos da máquina anterior) — conflitos com o `CLAUDE.md` atual no Anexo D (A6) |

O inventário detalhado de dependências (A2), configuração e compatibilidade com Windows (A3), histórico e ficheiros grandes (A4), documentação (A5) e conflitos com o `CLAUDE.md` (A6) está no **Anexo D**, publicado à parte em `evidencias/inventario-detalhado.md` pela sua dimensão. A arquitetura em execução (diagrama Mermaid) está na secção 5, área D.

Base: `git ls-files` em 2641f0f (230 ficheiros, 30 pastas); árvore de trabalho igual ao índice (`find` = 230 ficheiros, 0 não seguidos). Linhas contadas com `wc -l` por ficheiro seguido; binários (png, pdf, docx, xlsx) só contados como ficheiros.

### 2.2 Árvore anotada

```
Engenharia-de-Sistemas-de-Dados/
├── .env.example                 modelo da configuração única Docker + Python (35 l.)
├── .gitignore                   exclui .env, CSV de origem, data/landing, modelos/*, caches, metabase-data/ (30 l.)
├── README.md                    visão geral, árvore declarada, sequência de 10 passos, stack, índice da documentação (153 l.)
├── pytest.ini                   testpaths=tests, pythonpath=., 5 marcadores (10 l.)
├── requirements.txt             8 dependências com intervalos >=,< (21 l.)
├── data/
│   └── sources/                 README das fontes + manifesto SHA-256 dos 5 CSV; os CSV ficam fora do repositório (DADOS_ORIGEM_DIR)
├── database/
│   ├── sources/                 DDL da base de origem: origem_schema.sql (113 l.), origem_indices.sql (42 l.); .gitkeep residual
│   ├── dw/                      DDL do DW por ordem de aplicação 01_esquemas … 11_vistas_bi (11 ficheiros, 1 093 l.); .gitkeep residual
│   └── queries/                 consultas dos 6 dashboards Metabase 01…06 (6 ficheiros, 433 l.); .gitkeep residual
├── docker/
│   └── docker-compose.yml       postgres_origem (5434), postgres_dw (5433), metabase v0.58.38 (3000); projeto Compose «visuelle» (88 l.)
├── docs/                        124 ficheiros, 34,7 MB (98 % do tamanho da árvore de trabalho)
│   ├── *.md (15) + 1 xlsx       proposta_tecnica, plano_implementacao, decisoes, fase0…fase7, registo_progresso, auditoria_fase8, validacao_e2e, contexto_novo_chat (623 l.), acompanhamento_projeto.xlsx
│   ├── auditoria/               7 scripts Python só de leitura da auditoria interna «Fase 8» (a1…a7, 302 l.) — colide com o destino desta auditoria
│   │   └── e2e/                 guarda.sh, comparar.py, impressao.py, 2 JSON de comparação, 3 registos .txt da validação ponta a ponta
│   ├── diagramas/               modelo_origem e modelo_dw_fase2…fase6 (.mmd + .png, 6 pares, 1,0 MB; instantâneos históricos); .gitkeep residual
│   └── relatorio/               cap1…cap10, bibliografia, indice_proposto, anexos_proposta, revisao_coerencia_faseA, correcoes_faseC; .gitkeep residual
│       ├── anexos/              anexos A–I do relatório + 00_indice_anexos (10 md, 1 314 l.)
│       │   └── repositorio/     (nível 4) A_dicionario_completo (891 l.), E_lista_testes (200 l.), 2 CSV de resultados — «material só do repositório»
│       ├── figuras/             18 figuras numeradas (.mmd/.bpmn → .png), 1 CSV, 4 scripts Python + 1 JS de geração (gerar_bpmn.py 352 l.)
│       └── montagem/            montar.py, render.py, folhas.py, estilo.css, 00_capa.html/capa.html, 01_resumos, 02_siglas, verificacao_visual; 2 md consolidados (343 KB cada), PDF (11,0 MB) e DOCX (10,3 MB) provisórios
├── modelos/                     vazia (só .gitkeep); «reservada» segundo README.md:49-50
├── notebooks/
│   └── analise_exploratoria/    8 scripts .py (não há .ipynb) + README com os comandos
│       └── resultados/          11 CSV com os resultados dos testes exploratórios 1–4
├── src/                         pacote Python: 43 .py, 4 740 l. (34 módulos + 9 __init__.py)
│   ├── config.py                configuração central a partir do .env (141 l.)
│   ├── main_etl.py              orquestrador do ETL: etapas, modos, transações, retoma (477 l.)
│   ├── main_analise.py          orquestrador da análise: tendências, deteção, previsão (265 l.)
│   ├── bootstrap/               importar_origem.py (307), criar_dw.py (176), configurar_metabase.py (97)
│   ├── etl/
│   │   ├── extratores/          extract_origem.py (128), extract_gtrends.py (105)
│   │   ├── transforms/          transform_dimensoes/compras/relatorio/reposicoes/gtrends.py + validacoes.py (427 l.)
│   │   └── loaders/             loader.py: COPY e inserção idempotente (250)
│   ├── analise/                 painel, indicadores, variaveis, deteccao_precoce, previsao, avaliacao, catalogo_modelos, extracao (883 l.)
│   ├── metabase/                __init__.py com configuração partilhada (56), dashboards.py (223), provisionar.py (315), consultas.py (84)
│   └── utils/                   bd, controlo, integridade, quarentena (272 l.) + verificar_fase4…7 (534 l.)
└── tests/                       12 ficheiros test_faseN_*.py, 3 032 l., 176 funções de teste
```

### 2.3 Linhas por linguagem e por área

| Extensão | Ficheiros | Linhas | src/ | tests/ | database/ | notebooks/ | docs/ | raiz + data + docker + modelos |
|---|---:|---:|---|---|---|---|---|---|
| py | 79 | 9 649 | 43 / 4 740 | 12 / 3 032 | – | 8 / 942 | 16 / 935 | – |
| sql | 19 | 1 681 | – | – | 19 / 1 681 | – | – | – |
| md | 50 | 17 972 | – | – | – | 1 / 27 | 47 / 17 766 | 2 / 179 (README 153, data/sources/README 26) |
| yml | 1 | 88 | – | – | – | – | – | 1 / 88 (docker) |
| js | 1 | 24 | – | – | – | – | 1 / 24 | – |
| html | 2 | 31 | – | – | – | – | 2 / 31 | – |
| css | 1 | 53 | – | – | – | – | 1 / 53 | – |
| sh | 1 | 22 | – | – | – | – | 1 / 22 | – |
| csv | 15 | 617 | – | – | – | 11 / 416 | 3 / 195 | 1 / 6 (manifesto) |
| json | 2 | 452 | – | – | – | – | 2 / 452 | – |
| mmd | 16 | 838 | – | – | – | – | 16 / 838 | – |
| bpmn | 3 | 190 | – | – | – | – | 3 / 190 | – |
| txt | 4 | 468 | – | – | – | – | 3 / 447 (registos e2e) | 1 / 21 (requirements.txt) |
| ini | 1 | 10 | – | – | – | – | – | 1 / 10 |
| outros texto (.gitignore, .env.example) | 2 | 65 | – | – | – | – | – | 2 / 65 |
| .gitkeep | 6 | 0 | – | – | 3 | – | 2 | 1 (modelos/) |
| binários (png 24, pdf 1, docx 1, xlsx 1) | 27 | n/a | – | – | – | – | 27 | – |
| **Total** | **230** | **32 160** | 43 / 4 740 | 12 / 3 032 | 22 / 1 681 | 20 / 1 385 | 124 / 20 953 | 9 / 369 |

**Código vs documentação**

| Categoria | Ficheiros | Linhas |
|---|---:|---:|
| Código do sistema (src/ py 4 740, tests/ py 3 032, database/ sql 1 681, docker yml 88) | 75 | 9 541 |
| Código auxiliar fora de src/ (notebooks/ py 942; scripts em docs/: py 935, sh 22, js 24) | 26 | 1 923 |
| Documentação escrita à mão (md 9 863 = 17 972 − 8 109 gerados; mmd 838; bpmn 190; html 31; css 53) | 70 | 10 975 |
| Documentação gerada (montagem/relatorio_consolidado.md 4 060 + relatorio_consolidado_docx.md 4 049) | 2 | 8 109 |
| Dados, resultados e registos (csv 617, json 452, txt de registos 447) | 20 | 1 516 |
| Configuração (requirements.txt, pytest.ini, .gitignore, .env.example) | 4 | 96 |
| Marcadores .gitkeep | 6 | 0 |
| Binários (png, pdf, docx, xlsx) | 27 | – |
| **Total** | **230** | **32 160** |

Maiores ficheiros de código: src/main_etl.py 477, src/metabase/provisionar.py 315, src/bootstrap/importar_origem.py 307, src/main_analise.py 265, src/etl/loaders/loader.py 250; database/dw/06_factos_internos.sql 308; tests/test_fase3_factos.py 706, tests/test_fase4_google_trends.py 429, tests/test_fase2_dw.py 390.

### 2.4 Maiores ficheiros

| # | Ficheiro | KB |
|---:|---|---:|
| 1 | docs/relatorio/montagem/relatorio_consolidado_provisorio.pdf | 10 974,0 |
| 2 | docs/relatorio/montagem/relatorio_consolidado_provisorio.docx | 10 304,3 |
| 3 | docs/relatorio/figuras/fig7_3_dashboard1_tendencias.png | 1 403,2 |
| 4 | docs/relatorio/figuras/fig7_4_dashboard2_deteccao.png | 1 277,3 |
| 5 | docs/relatorio/figuras/fig7_6_dashboard4_avaliacao.png | 1 222,8 |
| 6 | docs/relatorio/figuras/fig7_8_dashboard6_qualidade.png | 1 207,2 |
| 7 | docs/relatorio/figuras/fig7_5_dashboard3_previsoes.png | 1 032,2 |
| 8 | docs/relatorio/figuras/fig7_7_dashboard5_google_trends.png | 811,0 |
| 9 | docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.png | 506,3 |
| 10 | docs/relatorio/figuras/fig6_3_bpmn_google_trends.png | 505,8 |
| 11 | docs/relatorio/figuras/fig3_2_arquitetura_global.png | 374,7 |
| 12 | docs/relatorio/montagem/relatorio_consolidado.md | 343,6 |
| 13 | docs/relatorio/montagem/relatorio_consolidado_docx.md | 343,4 |
| 14 | docs/relatorio/figuras/fig5_1_modelo_origem.png | 339,3 |
| 15 | docs/relatorio/figuras/fig6_1_arquitetura_etl.png | 332,3 |
| 16 | docs/relatorio/figuras/fig5_3_modelo_dimensional.png | 318,2 |
| 17 | docs/relatorio/figuras/fig6_4_bpmn_dimensoes.png | 296,4 |
| 18 | docs/relatorio/figuras/fig7_1_fluxo_analitico.png | 267,5 |
| 19 | docs/relatorio/figuras/fig5_2_camadas.png | 259,2 |
| 20 | docs/diagramas/modelo_dw_fase3.png | 228,1 |

Soma dos 20: 32 347 KB (31,6 MB) de ~35 330 KB da árvore (92 %), todos em docs/. Tamanho por pasta de topo: docs 34 676,8 KB (relatorio 33 226,2; diagramas 1 028,6; ficheiros soltos 355,4; auditoria 66,7), src 257,1, tests 173,1, database 110,8, notebooks 95,5, raiz 11,7, docker 3,1, data 1,8, modelos 0. Pack Git: 31,74 MiB (248 objetos, 1 commit). O maior ficheiro de código é tests/test_fase3_factos.py (~31 KB).

### 2.5 Estrutura de pastas (Mermaid)

```mermaid
graph TD
  R["Engenharia-de-Sistemas-de-Dados<br/>230 ficheiros · 30 pastas · 1 commit"] --> CFG[".env.example · .gitignore<br/>README.md · pytest.ini · requirements.txt"]
  R --> DATA["data/sources<br/>manifesto SHA-256 + README<br/>(CSV fora do repositório)"]
  R --> DB["database/<br/>sources (2 SQL) · dw (01–11) · queries (01–06)<br/>19 SQL · 1 681 linhas"]
  R --> DOCKER["docker/docker-compose.yml<br/>postgres_origem · postgres_dw · metabase"]
  R --> DOCS["docs/<br/>124 ficheiros · 34,7 MB"]
  DOCS --> D1["15 md soltos + xlsx<br/>proposta · plano · decisoes · fase0–7<br/>registo · auditoria_fase8 · validacao_e2e · contexto_novo_chat"]
  DOCS --> D2["auditoria/ + e2e/<br/>7 scripts + guarda.sh · json · logs"]
  DOCS --> D3["diagramas/<br/>6 × (mmd + png)"]
  DOCS --> D4["relatorio/<br/>cap1–10 · anexos (A–I + repositorio/)<br/>figuras (18 png, 4 py, 1 js) · montagem (pdf, docx, 2 md)"]
  R --> MOD["modelos/<br/>vazia (.gitkeep)"]
  R --> NB["notebooks/analise_exploratoria<br/>8 scripts .py · resultados/ (11 csv)"]
  R --> SRC["src/<br/>43 .py · 4 740 linhas"]
  SRC --> S0["config.py · main_etl.py · main_analise.py"]
  SRC --> S1["bootstrap/ (3)"]
  SRC --> S2["etl/ extratores (2) · transforms (6) · loaders (1)"]
  SRC --> S3["analise/ (8)"]
  SRC --> S4["metabase/ (3 + __init__ com código)"]
  SRC --> S5["utils/ (4 + verificar_fase4–7)"]
  R --> TESTS["tests/<br/>12 ficheiros · 3 032 linhas · 176 funções"]
```

### 2.6 Módulos Python e testes

**src/**: 43 ficheiros .py = 34 módulos com código + 9 `__init__.py` (8 vazios; `src/metabase/__init__.py` tem 56 linhas de configuração partilhada). Por subpacote (sem __init__): raiz 3 (config, main_etl, main_analise), bootstrap 3, etl 9 (extratores 2, transforms 6, loaders 1), analise 8, metabase 3, utils 8 (dos quais 4 verificar_faseN).

**tests/**: 12 ficheiros, 3 032 linhas. `grep -c "^def test_"` (todas as definições estão ao nível do módulo; 0 classes `Test*`):

| Ficheiro | Linhas | def test_ | Marcador de módulo |
|---|---:|---:|---|
| tests/test_fase0_bases.py | 51 | 3 | integracao |
| tests/test_fase0_config.py | 86 | 11 | (nenhum) |
| tests/test_fase0_docker.py | 45 | 2 | docker |
| tests/test_fase0_integridade.py | 13 | 2 | (nenhum) |
| tests/test_fase1_origem.py | 255 | 27 | integracao |
| tests/test_fase1_reimportacao.py | 55 | 2 | integracao + lento |
| tests/test_fase2_dw.py | 390 | 34 | integracao |
| tests/test_fase3_factos.py | 706 | 24 | integracao |
| tests/test_fase4_google_trends.py | 429 | 21 | integracao |
| tests/test_fase5_analise.py | 388 | 18 | integracao |
| tests/test_fase6_previsao.py | 260 | 12 | integracao |
| tests/test_fase7_metabase.py | 354 | 20 | metabase (por teste) |
| **Total** | **3 032** | **176** | 172 nomes únicos; 8 decoradores parametrize; marcador `completo` em 5 linhas |

Só 13 funções (test_fase0_config.py + test_fase0_integridade.py) correm sem bases PostgreSQL; as restantes 163 exigem Docker/bases/Metabase. O anexo E declara «194 funções; 208 testes recolhidos» (ver C2c-07). A execução da auditoria recolheu 208 testes, todos aprovados (secção 3.7).

**Scripts fora de src/ e tests/** (não são módulos do pacote): notebooks/analise_exploratoria 8 .py (942 l.); docs/auditoria 7 .py (302 l.) + e2e 2 .py e 1 .sh (68 l.); docs/relatorio/figuras 4 .py (457 l.) + 1 .js (24 l.); docs/relatorio/montagem 3 .py (130 l.). Total: 26 ficheiros, 1 923 linhas.

### 2.7 Verificações de arrumação

| Verificação | Resultado |
|---|---|
| Pastas vazias / .gitkeep | 0 pastas vazias; 6 .gitkeep, 5 em pastas já povoadas (database/dw, database/queries, database/sources, docs/diagramas, docs/relatorio) e 1 em modelos/ (única pasta sem outro conteúdo) |
| Ficheiros fora do lugar | 981 linhas de código em docs/ (auditoria/, relatorio/figuras/, relatorio/montagem/); registos .txt/.json em docs/auditoria/e2e/; xlsx de acompanhamento em docs/ |
| Duplicados exatos (blob) | docs/diagramas/modelo_origem.mmd = docs/relatorio/figuras/fig5_1_modelo_origem.mmd |
| Quase-duplicados | relatorio_consolidado.md vs _docx.md (6 linhas diferentes em 4 060); 00_capa.html vs capa.html (mesmo corpo); modelo_dw_fase6.mmd vs fig5_3_modelo_dimensional.mmd (divergiram: 8 linhas comuns) |
| anexos/ vs anexos/repositorio/ | intencional e documentado em 00_indice_anexos.md:21-27 (resumo para o relatório vs versão completa só no repositório) — não é duplicação |
| «notebooks» que são scripts | sim: 8 .py, 0 .ipynb |
| Caminhos absolutos de outro ambiente | 4 ficheiros (guarda.sh, juntar_capturas.py, contexto_novo_chat.md, validacao_e2e.md) |

---

## 3. Execução e reprodutibilidade (área B)

### 3.1 Ambiente e método

| item | valor |
|---|---|
| máquina | Windows 11 Pro, 8 CPU, 32 GB RAM (5–11 GB livres durante a auditoria), Docker Desktop 29.4.3 (VM 16 GB), Compose v5.1.3, Python 3.14.7 (único interpretador instalado), Git 2.53 com `core.autocrlf=true` |
| repositório | clone principal em `TP\Engenharia-de-Sistemas-de-Dados` (commit `2641f0f`, 230 ficheiros, 13 s); **clone limpo temporário** fora do OneDrive (`git clone --no-hardlinks`, 3 s) onde tudo foi executado |
| dados | Visuelle 2.0 em `TP\visuelle2` (pasta sincronizada pelo OneDrive, ficheiros hidratados); SHA-256 dos 5 CSV iguais ao manifesto do repositório antes de qualquer comando |
| isolamento | projeto Compose `zaza_auditoria`; portas 15434 (origem), 15433 (DW), 13000 (Metabase), publicadas só em 127.0.0.1; nomes de contentores `zaza_auditoria_*` por ficheiro *override* externo (só `container_name`); volumes `zaza_auditoria_origem_data` e `zaza_auditoria_dw_data`; portas 15433/15434/13000 confirmadas livres e fora dos intervalos reservados pelo Windows (`netsh … excludedportrange`) |
| desvios face ao README | `.env` copiado de `.env.example` e alterado em `ORIGEM_PORT`, `DW_PORT`, `METABASE_PORT`, `DADOS_ORIGEM_DIR` (caminho absoluto, sem aspas) e acrescentado `COMPOSE_PROJECT_NAME`; `docker compose up` com `--wait`; papel SQL só de leitura `auditoria_ro` criado nas bases isoladas para a evidência dos agentes; baterias de testes repetidas por ficheiro/por teste por causa do limite de 10 minutos por comando da ferramenta; o teste `-k idempotente` original foi interrompido pelo sistema (ver 3.7) e repetido por ficheiro |
| registo | cada comando com hora de início, duração, código de saída e saída completa (`docs/auditoria/comandos-executados.md` e `docs/auditoria/evidencias/`) |

Os contentores dos laboratórios da UC (`esd_postgres` em 5432, `esd_pgadmin` em 5050) e os restantes contentores da máquina não foram tocados (verificado com `docker ps` antes e depois).

### 3.2 Instalação a partir de um clone limpo (README, passo 1)

| passo | resultado | observações |
|---|---|---|
| `python -m venv .venv` + `pip install -r requirements.txt` | OK | 25 pacotes; versões resolvidas em `evidencias/pip-freeze.txt`: pandas 3.1.1, numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, SQLAlchemy 2.1.8, psycopg2-binary 2.9.13, python-dotenv 1.2.4, pytest 9.2.0; **wrapt 2.6.0.dev1** (pré-versão) entrou pela resolução livre dos intervalos (achado B-02) |
| `python -m src.config` | OK (2,6 s) | imprime as duas bases com as portas da auditoria e os 5 CSV com tamanhos; o caminho com espaços e «º» funcionou sem aspas |
| `pytest tests/test_fase0_config.py` **antes** do pipeline | **1 falhou, 14 passaram** | `data/landing/gtrends` não existe num clone fresco (achado B-01); depois da carga do Google Trends o ficheiro passa 15/15 |
| `docker compose … config` sem `-p` (como os testes) | `"name": "zaza_auditoria"` | o `COMPOSE_PROJECT_NAME` do `.env` sobrepõe-se ao `name: visuelle` do compose, pelo que os testes de Docker funcionam no projeto isolado |

### 3.3 Arranque da stack e verificações da fase 0 (README, passos 2–3)

| comando | duração | resultado |
|---|---|---|
| `up -d --wait postgres_origem postgres_dw` | 19,2 s | rede, 2 volumes e 2 contentores criados; ambos `healthy` (PostgreSQL 16.15, TZ UTC, `restart: unless-stopped`) |
| `python -m src.utils.integridade verificar` | 2,3 s | «os 5 CSV coincidem com o manifesto» |
| `python -m src.utils.bd` | 10,4 s | ligação às duas bases, versão e fuso corretos |
| `pytest tests/test_fase0_bases.py tests/test_fase0_docker.py tests/test_fase0_integridade.py` | 25,3 s | **9 passaram** |

### 3.4 Pipeline do README (passos 4–8), data de referência 2020-02-24

| passo | comando | duração (auditoria) | duração documentada (`docs/validacao_e2e.md`, Linux) | resultado |
|---|---|---|---|---|
| 4 | `src.bootstrap.importar_origem` | **214,0 s** | 48 s | 9 tabelas; 3 184 162 talões |
| 5 | `src.bootstrap.criar_dw` | 15,9 s | 1 s | 11 ficheiros SQL aplicados |
| 5 | `main_etl --etapa dimensoes` | 30,0 s | 2 s | 5 577 produtos, 129 lojas, 96 atributos; 222 em quarentena (Q07) |
| 6 | `criar_dw --atualizar` | 9,0 s | 1 s | nada a aplicar |
| 6 | `main_etl --etapa factos_internos --modo inicial` | **411,0 s** | 1 min 52 s | 3 150 684 talões; 939 678 reposições; 1 280 416 semanas do relatório |
| 7 | `main_etl --etapa google_trends --modo inicial` | 12,6 s | 2 s | 21 120 valores |
| 8 | `main_analise --etapa todas` | **742,0 s** | 4 min 28 s | 13 685 linhas de tendência; 9 435 previsões por produto; 47 446 por atributo; 126 comparações |
| 8 | `verificar_fase5` / `verificar_fase6` | 7,7 s / 29,5 s | — | **18/18** e **13/13** verificações OK |
| total | | **≈ 24,5 min** | ≈ 7 min 15 s | nenhum passo falhou |

Recursos durante o pipeline (`docker stats` a cada 10 s, `evidencias/docker-stats.md`): pico de 1 439 MB nos processos Python do anfitrião; contentor do DW 1,46 GiB; origem 0,78 GiB. A stack cabe com folga em 8–16 GB; a diferença de tempos (3–4×) não se explica por falta de memória (achado B-03).

### 3.5 Impressão digital e reconciliação com a Fase 8

Depois do pipeline, uma impressão digital só de leitura (papel `auditoria_ro`; 48 tabelas; contagem e soma de `hashtext` das colunas de negócio, excluindo as mesmas colunas técnicas que `docs/auditoria/e2e/comparar.py` do repositório) foi comparada com os números que o repositório registou na Fase 8 (`docs/auditoria/e2e/resumo_somas.txt`, `comparacao_dw.json`, `comparacao_origem.json`). Resultado em `evidencias/reconciliacao-fase8.md`: **68 grandezas iguais e 3 diferenças, todas explicadas**:

- `fact_previsao` Σ `valor_previsto`: 2 789 928,772 vs 2 789 928,773 — diferença na 3.ª casa decimal do ETS entre Windows e Linux, já documentada pelo repositório (decisão I1);
- `ml.comparacao_atributo` Σ MAE: 50,343103 vs 50,343073 (mesma causa);
- `ctl.watermark`: a auditoria lista 8 linhas, incluindo `analise.sensibilidade` sem data de negócio, que o texto do repositório omitiu (a contagem «8» coincide).

Todas as contagens e somas de negócio coincidem: talões 3 150 684 / 3 198 407 unidades; reposições 939 678 / 4 906 496; relatório 1 280 416 / 1 602 091 unidades válidas; Google Trends 21 120 (660 nulos); tendência 13 685 linhas (192 alertas: 77 subidas, 115 quedas); previsões 56 881 (1 993 alertas `aceleracao_forte`); quarentena 3 618 (Q01 3 381, Q02 1, Q03 1, Q04 1, Q05 3, Q07 222, Q09 3, Q10 6).

### 3.6 Idempotência

Repetição, à **mesma** data de referência, de `main_etl --etapa dimensoes` (14,3 s), `factos_internos --modo incremental` (27,9 s; 0 linhas), `google_trends --modo incremental` (5,4 s) e `main_analise --etapa todas` (834,5 s), seguida de nova impressão digital e comparação (`evidencias/impressoes-sql.md`):

| resultado | detalhe |
|---|---|
| **42 tabelas iguais** em linhas e conteúdo de negócio | incluindo `dw.fact_*`, `dw.dim_*`, `raw.*`, `ml.*`, `ctl.quarentena`, `ctl.watermark` |
| 6 tabelas diferentes, **todas por desenho** | `ctl.execucao` 10 → 20 (10 execuções novas, todas `sucesso`, 0 linhas carregadas); `ctl.quarentena_detecao` 3 840 → 4 284 (uma deteção por problema e por execução: Q07 × 2); `stg.compra_cliente`, `stg.reposicao`, `stg.relatorio_vendas`, `stg.interesse_pesquisa` → 0 (transitórias, truncadas em cada carga) |
| estado dos 3 factos internos por chaves naturais | igual (consultas de `tests/test_fase3_factos.py::estado_factos`) |
| `git status --short --ignored` no clone limpo | só ficheiros ignorados (`.env`, `.venv/`, `.pytest_cache/`, `data/landing/`, `__pycache__/`): nenhum ficheiro versionado alterado |
| testes de idempotência do repositório | **4/4 passaram**: Fase 3 (77 s), Fase 4 (44 s), Fase 5 (**1 444 s**), Fase 6 (905 s) |

Conclusão: correr duas vezes dá o mesmo resultado nos dados de negócio; as diferenças são registos técnicos e tabelas transitórias, como o repositório documenta.

### 3.7 Baterias de testes

| bateria | ficheiros | resultado | duração (pytest) |
|---|---|---|---|
| rápida — fases 0, 1, 2 | `test_fase0_*`, `test_fase1_origem`, `test_fase2_dw` | **97 passaram** | 212 s |
| rápida — fase 3 (sem o teste de idempotência) | `test_fase3_factos` | **19 passaram** | 1 032 s |
| rápida — fase 4 | `test_fase4_google_trends` | **22 passaram** | 187 s |
| rápida — fase 5 | `test_fase5_analise` | **16 passaram** | 160 s |
| rápida — fase 6 | `test_fase6_previsao` | **11 passaram** | 75 s |
| rápida — fase 7 (Metabase) | `test_fase7_metabase` | **32 passaram** | 222 s |
| idempotência (4 testes, ver 3.6) | fases 3–6 | **4 passaram** | 77 + 44 + 1 444 + 905 s |
| **total da bateria rápida** | 201 testes | **201 passaram, 0 falharam, 0 saltados** | ≈ 35 min somados (documentado: 4–7 min noutra máquina) |
| `-m completo` — carga completa reconcilia com a origem | `test_fase3_factos` | passou | 256 s |
| `-m completo` — quarentena e indicadores na carga completa | `test_fase3_factos` | passou | 285 s |
| `-m completo` — nenhum passo incremental carrega informação futura | `test_fase3_factos` | passou | 768 s |
| `-m completo` — equivalência incremental vs carga única | `test_fase3_factos` | passou | 1 031 s |
| `-m completo` — anomalia sinaliza março de 2020 (base temporária) | `test_fase5_analise` | passou | 394 s (ver nota abaixo) |
| `-m lento` — recriar produz exatamente o mesmo resultado | `test_fase1_reimportacao` | passou | 135 s |
| `-m lento` — falha a meio deixa a base como estava | `test_fase1_reimportacao` | passou | 70 s |

**Total: 208 testes recolhidos, 208 aprovados** (201 rápidos, 5 `completo`, 2 `lento`), 0 falhados, 0 saltados.

Incidentes registados (nenhum é defeito do repositório):

- A primeira execução de `pytest -k idempotente` (em segundo plano) teve o seu shell terminado pelo próprio Claude Code por o sistema estar com pouca memória livre (3,6 GB de 32 GB; a VM do WSL ocupava 5,7 GB e outras aplicações o resto). Não foi um erro do repositório: o processo pytest continuou e concluiu com 4 aprovados em 448 s (`i8-pytest-idempotente.out`), a execução da análise em curso terminou com sucesso (registo 27 de `ctl.execucao`) e, por precaução, os 4 testes foram repetidos por ficheiro em primeiro plano, todos aprovados. Os `verificar_fase4`/`verificar_fase5` do repositório confirmam a ausência de execuções presas em `em_curso`.
- O teste `test_anomalia_sinaliza_marco_de_2020` falhou duas vezes por **erro do auditor**: depois de uma interrupção da sessão, foi lançada uma segunda cópia enquanto a primeira ainda corria, e a segunda apagou (`DROP DATABASE … WITH (FORCE)`) a base temporária da primeira (erros «database … does not exist» e «server closed the connection»; registo em `evidencias/c5-completo-concorrente.out`). Repetido sozinho, passou em 394 s e removeu a sua base temporária.

### 3.8 Metabase (README, passo 9)

| passo | duração | resultado |
|---|---|---|
| `src.bootstrap.configurar_metabase` | 3,8 s | utilizador só de leitura e base `metabase_app` criados; `CONNECT` revogado de `PUBLIC` em `metabase_app` (o papel da auditoria precisou de `GRANT CONNECT` explícito: ponto forte de mínimo privilégio) |
| `up -d metabase` → `/api/health` 200 | 123 s | `healthy` (healthcheck por `curl` dentro da imagem funciona) |
| `src.metabase.provisionar` | 307 s | 6 dashboards; «Todos os cartões devolveram dados» |
| `src.utils.verificar_fase7` | 155 s | **12/12** verificações OK (partilha pública desativada; grupos sem administração sem SQL nativo nem descargas) |
| `provisionar --verificar` | 124 s | **43 cartões** com dados |
| API (`evidencias/metabase-api.md`) | — | v0.58.38; 1 utilizador (administrador); grupos «Administrators» e «All Users»; base «Visuelle DW (só leitura)» com `metabase_leitura` e filtro de esquema `dw`; `enable-public-sharing=False`; **0 alertas, 0 subscrições, SMTP ausente**; dashboards 1–6 com 8/10/6/5/5/9 cartões de consulta e 1/1/2/2/1/2 de texto |
| desempenho | — | SQL dos 43 cartões (`metabase_app.query_execution`): p50 12–72 ms, **p95 23–251 ms**, máximo 300 ms (dashboard 1, «Intensidade semanal», 1 005 linhas); via API, cada cartão demora ≈ 2,1–2,2 s (sobrecarga do Metabase), 17,3 s para os 8 cartões do dashboard 1 |
| recursos | — | Metabase 1,19–1,25 GiB; DW 1,37–1,44 GiB; origem 0,78 GiB |

pgAdmin 4 não faz parte da stack. A ligação às duas bases foi verificada com psycopg2 e `psql`; a ligação pelo pgAdmin desktop (host `localhost`, portas 15433/15434, utilizador só de leitura, `gssencmode=disable` se necessário) **não foi verificada** nesta auditoria (sem interface gráfica).

### 3.9 Compatibilidade com Windows

- Os comandos do README estão escritos para PowerShell com a alternativa Linux em comentário; na auditoria correram em Git Bash sem alteração (só `python -m …` e `docker compose …`), e os 230 ficheiros versionados estão com LF no índice (não existe `.gitattributes`; com `core.autocrlf=true` o checkout fica em CRLF, o que muda o SHA-256 de `ctl.script_sql` entre Windows e Linux, achado A4-05).
- Caminhos com espaços e «º» funcionam (python-dotenv, pandas, `COPY … FROM STDIN`).
- Saída da consola com «—», «→», «º» fica corrompida quando redirecionada em cp1252 (achado B-08); os módulos do repositório não falharam, mas os scripts auxiliares precisaram de `-X utf8`.
- O `.sh` do repositório (`docs/auditoria/e2e/guarda.sh`) aponta para caminhos de um ambiente Linux externo e não é executável nesta máquina (achado B-09/A1-03).

### 3.10 O que não foi verificado nesta área

- Ligação do pgAdmin 4 desktop (sem interface gráfica na sessão).
- Instalação com Python 3.10–3.13 (mínimo declarado) e execução em Linux/macOS.
- Causa exata da lentidão (sem perfilamento; só tempos e recursos medidos).
- Comportamento com outros dados ou volumes (só os 5 CSV originais).

---

## 4. Matriz de conformidade com o enunciado

Fonte: análise das áreas C1 (checklist do `CLAUDE.md` §3 confrontada com o PDF do enunciado) e C2a–C2c (entregáveis 1–9 confrontados com os capítulos do rascunho do relatório), com números verificados por SQL nas bases da auditoria. Estados: **Cumprido**, **Parcial**, **Em falta**, **Ainda não aplicável**. O PDF do enunciado não está no repositório (achado C1-06); a auditoria usou a cópia em `TP/Propostas_Tema_TP/`.

### 4.1 Prontidão estimada por entregável

Regra: cada sub-ponto vale 100 (Cumprido), 50 (Parcial) ou 0 (Em falta); «Ainda não aplicável» sai do denominador; média simples dos sub-pontos de cada entregável (sem pesos). A percentagem mede a **cobertura** dos sub-pontos do enunciado, não a qualidade da explicação; a leitura qualitativa está na secção 1.

| Entregável | Sub-pontos | Cumprido | Parcial | Em falta | N/A | Prontidão |
|---|---:|---:|---:|---:|---:|---:|
| 1. contexto, motivação e objetivos | 7 | 4 | 2 | 1 | 0 | **71%** |
| 2. viabilidade | 5 | 5 | 0 | 0 | 0 | **100%** |
| 3. plano e componentes/serviços | 5 | 5 | 0 | 0 | 0 | **100%** |
| 4. plano de requisitos + perfis↔processos | 6 | 4 | 1 | 1 | 0 | **75%** |
| 5. tipos de sistemas de dados | 10 | 6 | 3 | 1 | 0 | **75%** |
| 6. sistema de integração | 12 | 8 | 2 | 1 | 1 | **82%** |
| 7. visualização e análise com ML | 10 | 9 | 1 | 0 | 0 | **95%** |
| 8. construção, validação, documentação e justificação das ferramentas | 6 | 2 | 4 | 0 | 0 | **67%** |
| 9. análise crítica | 6 | 4 | 2 | 0 | 0 | **83%** |
| **Média dos 9 entregáveis** | | | | | | **83%** |

### 4.2 Requisitos do enunciado (checklist do CLAUDE.md §3)

#### Matriz de conformidade — requisitos do enunciado (checklist CLAUDE.md §3) confrontados com o PDF

Estados: **Cumprido** / **Parcial** / **Em falta** / **Ainda não aplicável**. Colunas separadas para o SISTEMA (código, bases carregadas a 2020-02-24, dashboards) e para o RELATÓRIO (docs/relatorio/cap1–cap10 e anexos). Verificação: todas as linhas Confirmadas (ficheiros abertos, consultas executadas ou registos de execução lidos), exceto onde se indica «Provável».

| # | Item (CLAUDE.md §3) | Diferença face ao PDF do enunciado | Estado — SISTEMA | Estado — RELATÓRIO | Evidência | Ação necessária | Esforço | Observações |
|---|---|---|---|---|---|---|---|---|
| 1 | Retalho especializado em cenário de big data, com os 5 V justificados (real vs emulado) | O PDF diz «cenário aplicacional envolvendo big data» e fala de «grandes volumes», «natureza heterogénea» e «volatilidade»; **não** refere «5 V» nem pede a distinção real/emulado (acréscimo do CLAUDE.md) | **Parcial** — volume real mas moderado (origem 863 MB; DW 1 801 MB; fact_compra 3 150 684 linhas; painel 4 521 954); velocidade **emulada** (carga incremental simulada por data de referência e watermarks, D6; sem CDC/streaming); variedade só estrutural; veracidade tratada (manifesto SHA-256, Q01–Q10, quarentena) | **Em falta** — 0 ocorrências de «big data», «5 V», «velocidade», «variedade», «veracidade» em cap1–cap10; só docs/proposta_tecnica.md:369 (documento substituído) | consultas pg_database_size/count; grep em docs/relatorio/cap*.md; cap2:37-46; cap1:109; decisoes.md:15 | Secção «o que é real e o que é emulado» com tabela 5 V → evidência (C1-01) | S (secção) / M–L (componente real de velocidade) | O material existe disperso (cap2, cap5 §5.1, cap6 §6.2, §6.4, cap9); depende de decisão do grupo |
| 2 | Fontes heterogéneas (estruturadas, semiestruturadas e não estruturadas); mínimo vendas históricas + 1 fonte de natureza distinta | O PDF exige só «pelo menos uma fonte adicional de natureza distinta, como dados de pesquisa online, opiniões de clientes ... ou dados simulados de redes sociais»; a diversidade estrutural é apresentada como o desafio do domínio, não como obrigação de ter as três naturezas | **Cumprido (mínimo)** — 4 fontes internas (talões, relatório, descontos, reposições) + Google Trends = «dados de pesquisa online» (fact_interesse_pesquisa 21 120 linhas, 660 nulos). **Parcial (três naturezas)** — tudo CSV estruturado do mesmo dataset; fonte «externa» não obtida externamente (cap1:36) | **Cumprido com lacuna declarada** — cap5:40,59; cap9:55; Tabela 9.3 #10–11; D2, D9, D10 | data/sources/README.md:9-13; decisoes.md:11,18-19; cap5 Tabela 5.1; reconciliacao-fase8.md | Decisão do grupo: reforçar justificação e mapa de fontes da ZAZA idealizada, ou fonte mínima semi/não estruturada (C1-02) | S (justificar) / M (imagens como metadados) / M–L (reviews) | Enunciado ponto 1: «a empresa a idealizar deverá ter acesso a diferentes fontes de dados, de natureza heterogénea» |
| 3 | Arquitetura em camadas, com ingestão, transformação, limpeza e preparação | Igual («estruturando-os em diferentes camadas ... tarefas de ingestão, transformação, limpeza e preparação») | **Cumprido** — raw 9 / stg 6 / dw 11 tabelas + 7 vistas / ml 5 / ctl 8; aterragem data/landing/gtrends; ETL extração → transformação (funções puras) → carga; Q01–Q10 com quarentena de identidade estável; idempotência confirmada (i6: estado_factos iguais) | **Cumprido** — cap5 §5.4 Tabela 5.3; cap6 §6.1 Tabela 6.1, §6.4, §6.7; anexos B (mapeamentos), C (regras), D (BPMN) | consulta information_schema; ctl.regra_qualidade; p2/p3/p5/p6 rc=0; i1–i6 | — | — | Ponto forte; única nota: stg é transitório (UNLOGGED, truncado), o que o relatório explica |
| 4 | Métricas de tendência: crescimento, aceleração da procura e deteção de situações extraordinárias | O PDF dá exemplos («tais como taxas de crescimento, aceleração da procura **ou** indicadores de deteção de situações extraordinárias»); o CLAUDE.md torna os três obrigatórios — o repositório tem os três de qualquer modo | **Cumprido** — crescimento homólogo, momentum 14 d, aceleração 7 d, z-score robusto + alerta em dw.fact_tendencia_atributo (13 685 linhas; 6 012 com crescimento; 5 835 com aceleração; 3 775 com z; 115 quedas + 77 subidas anómalas); normalizado por par ativo; recálculo independente com diferença 0 (auditoria_fase8:194); teste contra o confinamento de março de 2020 | **Cumprido** — cap7 §7.1 Tabela 7.1 com coluna «Requisito do enunciado»; limitação I72 declarada | indicadores.py:8-17; 08_factos_analiticos.sql:16-35; p7-analise-todas.out; consultas | Opcional: avaliação descritiva dos alertas por atributo (C1-05) | S | Ponto forte |
| 5 | Séries temporais para modelar e prever a procura de produtos ou categorias | Igual («aplicar algumas técnicas de análise de séries temporais para modelação e previsão de procura de produtos ou de categorias de produtos») | **Cumprido** — por categoria/cor/tecido a h = 1/4/8: sazonal ingénuo (puro e com constante), ETS Holt-Winters, 4 regressões (momentum, aceleração, GT); por produto: D+14 → D+83; 47 446 + 9 435 previsões; 26 modelos em dim_modelo; origem móvel | **Cumprido** — cap7 §7.3 Tabelas 7.6–7.10, convenção de horizontes verificada (cap7:164-169) | catalogo_modelos.py; previsao.py:1-32; consulta dim_modelo; p9 13/13 | — | — | Resultados modestos e reportados: ETS pior do que o sazonal a 4/8 semanas; momentum só ganha a 1 semana em 2019 |
| 6 | Modelos ou técnicas de ML para deteção precoce de tendências (entregável 7) | O PDF (entregável 7) pede «modelos e técnicas de aprendizagem máquina escolhidas para a deteção precoce de tendências de aquisição de produtos e para a previsão da procura» e o sistema de visualização que os acolhe | **Cumprido** — HistGradientBoosting M0–M3 + ingénuo da categoria, origem móvel trimestral de 2019, alerta «aceleracao_forte» pelo percentil 90 do treino (334 alertas no M2; 1 993 nos 5 modelos), precisão 37,5 % e cobertura 65,8 %; 6 dashboards / 43 cartões no Metabase (dashboards 2 e 3) | **Cumprido** — cap7 §7.2 e §7.5; antecedência (70 dias) não enunciada como medida; alertas por atributo sem avaliação | deteccao_precoce.py:1-19; consulta fact_previsao; p8 18/18; m4/m5; metabase_app | Explicitar antecedência; declarar ou avaliar alertas por atributo (C1-05) | S | Refuta a hipótese 1 do brief na sua forma forte |
| 7 | Avaliação com métricas apropriadas + análise crítica (limitações, pressupostos, aplicação real) | Igual («métricas apropriadas» + «análise crítica dos resultados obtidos, discutindo limitações, pressupostos e a sua potencial aplicação num contexto real») | **Cumprido** — MAE, MASE, WAPE, viés, Spearman, top-10 %, precisão e cobertura dos alertas, IC 95 % por bootstrap em blocos; vista SQL = Python (diferença ≤ 1e-9); métricas recalculadas de forma independente na auditoria interna | **Cumprido** — cap7 §7.5 (Tabelas 7.12–7.15) e cap9 completo (4 tipos de limitação, §9.3 do protótipo à empresa, §9.4 melhorias) | consulta vw_avaliacao_modelo; p9; cap9 | Opcional: sMAPE/RMSE ou alinhar CLAUDE.md §7 (C1-08) | S | Ponto forte; validação de 2019 não independente é declarada |
| 8 | Áreas operacionais: recursos físicos e humanos, serviços, informação necessária e integração no SI | Igual nas quatro dimensões; o PDF acrescenta «os processos de tratamento de informação que com elas possam estar associados» e «integrar no modelo global do sistema de informação da organização» | **Ainda não aplicável** (requisito de análise, não de implementação) | **Parcial** — cap4 §4.7 Tabela 4.9 cobre as 4 dimensões para 6 áreas, declaradas inferidas dos dados; a coluna «Integração» descreve dados do DW, não a ligação ao SI da empresa (POS, ERP, CRM, loja online); processos por área implícitos | cap4:173-193; cap9:105-118 | Figura do SI global idealizado + coluna «processo» (C1-04) | S | Refuta a hipótese 7 do brief; falta só a dimensão SI global |
| 9 | docs/rastreabilidade.md (requisito → componente → evidência → secção) | Não é requisito do PDF; regra interna do CLAUDE.md:42 | — | **Em falta** (ficheiro); **Parcial** (conteúdo disperso: auditoria_fase8 §6 desatualizado; plano §5; cap4 Tabela 4.11 só RSD; proposta §9 substituída) | cat docs/rastreabilidade.md → inexistente | Criar e semear (C1-03) | S | — |

#### Requisitos do PDF que a checklist §3 não cobre

| Requisito do PDF | Estado | Evidência | Ação necessária | Esforço |
|---|---|---|---|---|
| «Seguir a metodologia e as técnicas apresentadas nas aulas» (p. 3) | **Cumprido (Provável)** — STM, validações, BPMN, lookup, watermark no destino, quarentena citados; materiais das aulas não disponíveis à auditoria; pgAdmin ausente; streaming e CDC por auditoria não usados (D6) | plano_implementacao.md:278-286; cap4:23; cap6:21; cap8:52; grep pgadmin → 0 | Tabela «aula → onde entra» no relatório; pgAdmin opcional (C1-10) | S |
| «O caso de aplicação deverá ser proposto e justificado por cada grupo» (p. 2) | **Parcial** — alternativas (REES46, Olist, H&M, M5) só em registo_progresso.md:27-30; cap1 sem justificação comparativa | cap1:19; registo_progresso.md:27-30 | Parágrafo no cap. 1 na reescrita ZAZA (C1-09) | S |
| Entregável 1: «a empresa a idealizar deverá ter acesso a diferentes fontes de dados, de natureza heterogénea» | **Parcial** — cap1 trata a Nuna Lie como caso real não contactado; 0 ocorrências de «idealiz»/«ZAZA» | cap1:19,36; cap3:19 | Reenquadrar ZAZA (inventário A5-01/A6-02) + mapa de fontes (C1-02, via A) | S |
| Relatório «de acordo com o modelo fornecido pelo docente» (§3) | **Ainda não aplicável** — modelo indisponível; numeração provisória; nomes e capa por preencher | auditoria_fase8.md:232; cap3:3,36,121; indice_proposto.md:6,15 | Pedir modelo; reservar tempo (C1-07) | S |
| Relatório «claro, detalhado e completo», com «as principais estratégias de desenvolvimento adotadas» (§3) | **Cumprido** — 10 capítulos + 9 anexos; cap3 §3.2 metodologia por fases e declaração do uso de IA | cap3:42-69; inventário A5 | — | — |
| Entrega por e-mail até às 24h de 20/12, assunto «MIA-ESD-2026-27 – Entrega do Trabalho Prático (Grupo XX)», corpo com n.º e constituição do grupo, designação e e-mail de confirmação (§4) | **Ainda não aplicável** — instruções registadas; falta n.º do grupo, nomes dos membros e checklist de envio | contexto_novo_chat.md:43-46; cap3:36 | Checklist de envio no plano 14–20/12 | S |
| «Entrega e Apresentação» (título da §4; sem detalhe) | **Ainda não aplicável** — sem docs/apresentacao/ (CLAUDE.md §4.4) | ls docs → inexistente | Confirmar formato com o docente; notas e perguntas difíceis (área M) | M |

#### Hipóteses do brief tocadas por esta área

| Hipótese | Resultado em C1 | Evidência |
|---|---|---|
| H1 — falta modelo explícito de ML para deteção precoce, com rótulos e antecedência | **Refutada na forma forte**: HistGradientBoosting M0–M3 em D+14, origem móvel, alertas e métricas (WAPE, Spearman, top-10 %, precisão/cobertura dos alertas). **Parcial** no resto: antecedência (70 dias) não enunciada como medida; alertas por atributo (z-score) não avaliados | deteccao_precoce.py:1-19; cap7 §7.2, :77; C1-05 |
| H2 — falta origem móvel, sMAPE e MASE | **Refutada em 2 de 3**: origem móvel (semanal por atributo com reajuste mensal; trimestral por produto) e MASE existem; sMAPE (e RMSE) ausentes, não exigidos pelo PDF | avaliacao.py:8; previsao.py:19-20; vw_avaliacao_modelo; C1-08 |
| H4 — falta componente de velocidade (streaming/CDC) | **Confirmada como facto**, mas é decisão documentada (D6; cap1:109; cap6 §6.2); relevante para o enquadramento dos 5 V (C1-01) e para a metodologia das aulas (C1-10) | decisoes.md:15 |
| H5 — métricas devem ser normalizadas pelo sortido | **Já satisfeita**: intensidade = unidades por par ativo, com sensibilidade a 9 definições | cap7:39-41; indicadores.py:9; p7 (bloco sensibilidade) |
| H6 — Google Trends e meteorologia em CSV são estruturados | **Confirmada pelo próprio repositório** (D2; cap5:40); proposta_tecnica.md:356 (substituída) diz «semiestruturado» — incoerência menor | decisoes.md:11 |
| H7 — faltam áreas operacionais e plano de levantamento de requisitos | **Refutada**: cap4 §4.1 (método de levantamento, 5 fontes, MoSCoW) e §4.7 existem; **Parcial** na integração no SI global (C1-04) | cap4:15-44, 173-193 |
| H8 / H9 — NoSQL para JSON; reviews filtradas | **Não implementados**, por decisão documentada (D3, D10; cap3:159); só relevantes via a decisão de C1-02 | decisoes.md:12,19 |

**Síntese da área:** sistema **Cumprido** em 5 itens (3, 4, 5, 6, 7), **Parcial** em 2 (1, 2); relatório **Cumprido** em 5 (2 com lacuna declarada, 3, 4, 5, 6, 7), **Parcial** em 1 (8), **Em falta** em 2 (1, 9). Nenhum item **Crítico**. O caminho mais curto para a conformidade plena é documental: secção dos 5 V (C1-01), rastreabilidade (C1-03), SI global nas áreas operacionais (C1-04) e justificação do caso (C1-09), todos com esforço S; a única decisão com esforço M–L é a das fontes semi/não estruturadas (C1-02).

### 4.3 Entregáveis 1–4

Legenda: **Cumprido** · **Parcial** · **Em falta** · **Ainda não aplicável**. «Verificado em SQL» = recalculado nas bases isoladas da auditoria (referência 2020-02-24) com `consulta_ro.py`; caminhos relativos à raiz do repositório.

#### 1. Matriz por entregável e sub-ponto

##### Entregável 1 — Definição, contextualização, motivação e objetivos (a empresa a idealizar tem acesso a fontes de natureza heterogénea)

| Item | Estado | Evidência | Ação necessária | Esforço | Observações |
|---|---|---|---|---|---|
| 1a Definição do sistema e do problema | Cumprido | `docs/relatorio/cap1_introducao.md:56-68` (§1.3: duas partes do problema; quatro eixos de heterogeneidade) | nenhuma | — | «garantir» em :68 (C2a-08) |
| 1b Contextualização do domínio e do caso | Cumprido | `cap1_introducao.md:5-13, 15-54`; contagens verificadas em SQL: 5 577 produtos, 129 lojas, 3 184 162 talões (2016-12-01→2021-06-24), 949 766 reposições, 106 850 pares, 96 séries GT 2015-10-05→2019-12-16, 110 lojas/5 355 produtos com atributos | nenhuma | — | todos os números de :43-50 coincidem |
| 1c Motivação | Cumprido | `cap1_introducao.md:70-75`; `notebooks/analise_exploratoria/README.md:23-26`; revalidação no DW (WAPE 0,482→0,412, verificado em SQL) | nenhuma | — | distingue exploração de validação (:75) |
| 1d Objetivos geral e específicos, mensuráveis | Cumprido | `cap1_introducao.md:77-96` (Tabela 1.1, O1–O8 → capítulos); `cap3_planeamento.md:181-199` (Tabela 3.7) | nenhuma | — | |
| 1e Empresa idealizada | Parcial | `cap1_introducao.md:19` («A empresa não foi contactada: o trabalho é um cenário académico»); 0 ocorrências de «idealiz» e de «ZAZA» nos cap. 1–4 | reescrever §1.2, `cap2:7-11/128/204`, `cap3:19` + Tabela 3.1, `cap4:19-26/175` em torno da ZAZA como empresa idealizada sobre dados reais da Nuna Lie; decidir alcance nos identificadores técnicos | S (texto) / M (identificadores) | decisão de renomeação já tomada; C2a-04 |
| 1f Acesso a fontes de natureza heterogénea | Parcial | `cap1_introducao.md:34-36, 103, 108`; `cap5_sistemas_de_dados.md:40, 59` («Não existem fontes semiestruturadas nem não estruturadas») | decidir: reforçar a justificação (alternativas consideradas, custo-benefício) ou adicionar fonte semiestruturada/não estruturada | S / L | mínimo literal do enunciado cumprido (vendas + «dados de pesquisa online»); CLAUDE.md §3 pede as três naturezas; C2a-03 |
| 1g Cenário «envolvendo big data» (5 V) | Em falta | `grep -i 'big data\|5 V' docs/relatorio/cap*.md` → 0; posição implícita em `cap2_viabilidade.md:46` e `cap3_planeamento.md:159`; argumento só em `docs/proposta_tecnica.md:369` | meia página com os 5 V (real vs emulado vs fora) e porquê a arquitetura escala | S | C2a-02 |

##### Entregável 2 — Análise e justificação da viabilidade; vantagens e ganhos operacionais

| Item | Estado | Evidência | Ação necessária | Esforço | Observações |
|---|---|---|---|---|---|
| 2a Viabilidade técnica | Cumprido | `cap2_viabilidade.md:13-71`; verificado em SQL: origem 9 tabelas / 863 MB; DW 39 tabelas + 7 vistas / 1 801 MB; 201 testes rápidos confirmados nas evidências t1–t10 + idempotência | nenhuma | — | «20 min 38 s» não verificado (máquina) |
| 2b Viabilidade económica | Cumprido | `cap2_viabilidade.md:73-102` (categorias de custo/benefício; limites declarados) | opcional: ordens de grandeza para a ZAZA idealizada | S | sem valores por falta de preços/custos — justificado |
| 2c Viabilidade organizacional | Cumprido | `cap2_viabilidade.md:104-128` (perfis, ciclo semanal, riscos; precisão 37,5 % verificada) | reformular «sem validação com a Nuna Lie» após ZAZA | S | |
| 2d Viabilidade legal e ética | Cumprido | `cap2_viabilidade.md:130-173` (Tabela 2.4); verificado em SQL: `metabase_leitura` com SELECT em 14 objetos de `dw`, 0 em raw/stg/ml/ctl, 0 escrita, `statement_timeout=120s` | nenhuma | — | ponto forte |
| 2e Enumeração de vantagens e ganhos operacionais | Cumprido | `cap2_viabilidade.md:175-190` (Tabela 2.5); verificado em SQL: WAPE 0,482→0,412; top-10 % 0,394→0,530; alertas 333 com real, precisão 37,5 %, cobertura 65,8 %; momentum h=1 +0,121/+0,060/+0,052 (IC tecido −0,002…0,099); 192 alertas em 3 775 semanas | opcional: enunciar primeiro os ganhos esperados por perfil, depois as ressalvas | S | ganhos só de exatidão estatística — declarado em :190 |

##### Entregável 3 — Plano de execução e caracterização global (componentes, serviços, processos, plataformas)

| Item | Estado | Evidência | Ação necessária | Esforço | Observações |
|---|---|---|---|---|---|
| 3a Plano de execução (fases, critérios de aceitação, cronograma) | Cumprido | `cap3_planeamento.md:42-125` (Tabelas 3.2, 3.3; Figura 3.1); `docs/plano_implementacao.md:6,119` | datar o trabalho restante até 20/12 (`cap3:125` «As datas destas tarefas serão definidas pelo grupo») | S | prazos por fase só no .xlsx (não verificado); Git com um commit; C2a-06 |
| 3b Componentes e serviços | Cumprido | `cap3_planeamento.md:127-161` (Tabelas 3.4, 3.5) ≡ `docker/docker-compose.yml:16-17,26,37-38,47,58-59,78`; `docs/relatorio/figuras/fig3_2_arquitetura_global.mmd` | nenhuma | — | 43 cartões e 6 dashboards verificados em `metabase_app` |
| 3c Processos de angariação, transformação, integração, visualização e análise | Cumprido | `cap3_planeamento.md:163-179` (Tabela 3.6: entrada→saída, componente, execução real vs proposta); `figuras/fig3_3_processos.mmd` | nenhuma | — | distingue «execução no projeto» de «proposta em produção» (:179) |
| 3d Plataformas necessárias | Cumprido | `cap3_planeamento.md:135-141, 153-157` (Docker Compose, PostgreSQL 16, Metabase v0.58.38, Python) | nenhuma | — | versões iguais ao Compose |
| 3e Intervenientes / cenário | Cumprido (lacuna formal) | `cap3_planeamento.md:15-40` (Tabela 3.1); :36 «[nomes dos membros a inserir]» | preencher o marcador; reformular «papel proposto» para a ZAZA | S | C2a-09 |

##### Entregável 4 — Plano de levantamento de requisitos (sistema geral + cada processo); perfis de utilização associados a cada processo

| Item | Estado | Evidência | Ação necessária | Esforço | Observações |
|---|---|---|---|---|---|
| 4a Plano de levantamento para o sistema geral | Parcial | `cap4_requisitos.md:15-44` (§4.1 «Método de levantamento»: 5 fontes, momento, MoSCoW); :35-38 RO/RC/RM «formalizados na redação deste capítulo» | escrever um plano prospetivo para a ZAZA (técnicas, perfis envolvidos, artefactos — dossier de requisitos —, validação, calendário) e distingui-lo do método seguido | M | C2a-01 |
| 4b Plano de levantamento para cada processo | Em falta | `cap4_requisitos.md:127-139` (§4.5 lista requisitos por processo, não um plano); `grep -i 'entrevista\|workshop\|questionário\|dossier' docs/relatorio/cap*.md` → só a negação em `cap4:19` | um bloco por processo (angariação, integração, transformação, análise, visualização): fontes de requisitos, técnica, perfis, saída | (incluído em 4a) | C2a-01 |
| 4c Identificação e caracterização dos perfis | Cumprido | `cap4_requisitos.md:46-60` (Tabela 4.1: 7 perfis × objetivo, decisões, informação, acesso); `cap2:104-110` | nenhuma | — | «garantir» em :58 (C2a-08) |
| 4d Associação perfis ↔ processos | Cumprido | `cap4_requisitos.md:141-157` (Tabela 4.7, R/U/C); Tabela 4.8 perfil × RSD (:159-171) | nenhuma | — | colaboração dos perfis de negócio declarada como «proposta» (:157) |
| 4e Requisitos RSD/RO/RC/RM com MoSCoW, estado e rastreabilidade | Cumprido | `cap4_requisitos.md:62-125, 195-228`; verificados: 14 objetos (SQL), 13 recusas (`tests/test_fase7_metabase.py:152-162`), 120 s (`src/bootstrap/configurar_metabase.py:53`), `random_state=0` (`src/analise/deteccao_precoce.py:72`), READ ONLY (`src/etl/extratores/extract_origem.py:76`), RM1 (`docs/validacao_e2e.md:1-20`) | atualizar RM1 com a evidência da auditoria em Windows | S | C2a-11 |
| 4f Áreas operacionais (recursos físicos e humanos, serviços, informação, integração no SI) | Cumprido (nível básico) | `cap4_requisitos.md:173-193` (Tabela 4.9: 6 áreas × 4 colunas) | coluna «processos de tratamento de informação» + sistema-fonte idealizado por área; opcional figura do modelo global do SI | S | H7 refutada nesta parte; C2a-05 |
| T Relatório segundo o modelo do docente (enunciado §3) | Ainda não aplicável | `cap3_planeamento.md:3, 121` («quando estiver disponível») | obter o modelo; prever 1–2 dias de reformatação | — | numeração de figuras/tabelas provisória |

**Resumo por entregável:** 1 — Parcial (1e, 1f) com uma lacuna (1g); 2 — Cumprido; 3 — Cumprido (acabamentos); 4 — Parcial (4a) com uma lacuna (4b).

#### 2. (a) Qualidade da explicação por capítulo

**Capítulo 1 (Introdução).** Contexto e problema expostos com clareza, em linguagem simples e defensável; o «porquê» das exclusões de âmbito (preços normalizados, lojas sem atributos, sem CDC) é dado em uma linha cada (:105-110), o que é suficiente. A motivação assenta em resultados exploratórios reais e o capítulo tem a honestidade de dizer que a avaliação em 2019 não é independente (:75). Faltam o enquadramento big data/5 V e a noção de empresa idealizada; a escolha do Visuelle 2.0 «entre várias alternativas» (cap3:46) nunca diz quais, pelo que a pergunta «porquê este dataset?» não tem resposta escrita. Uma ocorrência de «garantir».

**Capítulo 2 (Viabilidade).** É o capítulo mais sólido na separação entre o que se mediu, o que se descreve e o que é hipótese (Tabela 2.5), e a análise legal é mais rigorosa do que o habitual (pseudonimização vs anonimização, artigos citados, controlos verificados nas bases). As conclusões por secção dão frases prontas para a oral. O risco é o tom: o capítulo enumera mais limitações do que ganhos, e um júri pode perguntar «afinal, quais são as vantagens?»; convém abrir §2.5 com os ganhos esperados por perfil antes das ressalvas. As frases «não validado pela Nuna Lie» perdem sentido com a ZAZA.

**Capítulo 3 (Planeamento).** Metodologia por fases com critérios de aceitação explícitos (Tabela 3.2) e arquitetura que corresponde à configuração real — tudo o que descreve existe. A declaração do uso de IA (§3.2) é completa e protege o grupo de acusações de omissão, mas o cronograma «tudo em dois dias» exige que cada membro saiba explicar cada componente. Os «porquês» das exclusões tecnológicas estão numa linha (:159) com remissão para D3/D9/D10; faltam as alternativas comparadas (porquê Metabase e não Superset/Power BI, porquê dois PostgreSQL e não um) — provavelmente no cap. 8, mas o cap. 3 devia remeter. O plano para as seis semanas restantes não tem datas e há um marcador por preencher.

**Capítulo 4 (Requisitos).** Rastreabilidade exemplar: cada requisito tem prioridade, estado e evidência, e todas as evidências amostradas (14 objetos, 13 recusas, 120 s, random_state, READ ONLY, RM1) são verdadeiras. A admissão de que RO/RC/RM foram formalizados depois da implementação (:38) é honesta e defensável, mas expõe a ausência de um plano de levantamento, que é o que o ponto 4 do enunciado pede em primeiro lugar. Perfis e matrizes estão completos; as áreas operacionais cumprem as quatro dimensões mas a um nível de tabela-resumo. Linguagem defensável oralmente; uma ocorrência de «garantir».

**Índice proposto e Anexos B e D.** O índice está desatualizado face aos anexos finais (A–G vs A–I) e a duas secções. O Anexo B é curto, correto em todas as 20 contagens verificadas e explica as diferenças origem→DW (quarentena, data de referência). O Anexo D é funcional; os hashes só se reproduzem em LF.

#### 3. (b) Afirmações do relatório que o código ou os dados não suportam, ou que descrevem algo diferente do implementado

Resultado da verificação: **nenhuma afirmação verificada dos capítulos 1–4 e dos Anexos B e D é contrariada pelo código ou pelas bases.** Foram recalculados ou lidos 30+ valores e referências (contagens de 8 tabelas da origem e 22 do DW, tamanhos, datas-limite, 14 objetos e privilégios do papel de leitura, 13 recusas, 120 s, 6 dashboards/43 cartões, métricas de deteção e previsão, alertas, semente, transação só de leitura, −1→NULL em `src/etl/transforms/transform_gtrends.py:7,19,29`, manifesto SHA-256 em `src/utils/integridade.py:19-23`, pasta `modelos/` reservada em `README.md:49`, scripts `docs/auditoria/a1`–`a7`, `teste3_meteorologia.py`, D9/D10/I75 em `docs/decisoes.md`, 10→6 factos em `docs/proposta_tecnica.md:166-175` e `docs/plano_implementacao.md:11`). Casos com nuance:

1. `anexos/D_diagramas_bpmn.md:9-11` — os SHA-256 só coincidem com os ficheiros em LF (como versionados); no checkout Windows (`core.autocrlf=true`, sem `.gitattributes`) os `.bpmn` ficam em CRLF e os hashes diferem (C2a-10). Verdadeiro, mas não reproduzível tal como está escrito.
2. `cap4_requisitos.md:117`, `cap3_planeamento.md:123,198`, `cap2_viabilidade.md:69`, `cap4:211` — «Falta recriar o Metabase num ambiente isolado»: verdadeiro à data da escrita; a auditoria recriou pipeline e Metabase num clone limpo em Windows (evidências p1–p9, m1–m6: 12/12 verificações, 43 cartões com dados). Afirmação ultrapassada, não errada (C2a-11).
3. `cap2_viabilidade.md:43` — «201 testes aprovados em 20 min 38 s»: a contagem confirma-se (97+19+22+16+11+32+4); o tempo é específico da máquina do grupo (a auditoria mediu tempos muito superiores em execuções separadas). Não contrariado; dependente do ambiente.
4. `cap2_viabilidade.md:39` — «o maior facto tem cerca de 3,15 milhões de linhas»: correto para `dw.fact_*`; a maior tabela do DW é `ml.painel_par_semana` (4 521 954). Imprecisão de formulação.
5. `cap3_planeamento.md:93-113` — fases concluídas em 30–31/10/2026: não auditável no Git (um commit, 2026-11-01); suportado só por `docs/registo_progresso.md`.
6. `cap1_introducao.md:19,23,43` — caracterização da Nuna Lie e números do artigo (5 355/110/seis estações): não verificáveis sem o artigo; os números dos ficheiros (5 577/129) estão certos.

#### 4. (c) Empresa idealizada (Nuna Lie vs ZAZA) e áreas operacionais

- **Ocorrências nos sete ficheiros analisados:** «Nuna Lie» — cap1 4, cap2 4, cap3 2, cap4 1, indice_proposto 1, anexo B 0, anexo D 0 (total 12); «Visuelle» — 5/9/8/3/4/1/0; «ZAZA» — 0; «idealiz*» — 0; «académic*» — 1/5/1/1.
- **Frases que pressupõem uma empresa real não contactada** (a reformular com a ZAZA): `cap1:19`; `cap2:9, 11, 79, 128, 204`; `cap3:19`; `cap4:19, 175` — nove frases, mais a Tabela 3.1 (intervenientes com «papel proposto») e a Tabela 4.1.
- **Identificadores técnicos com a marca:** `README.md:1,5`; `docker/docker-compose.yml:11,15,17,38,59` (`name: visuelle`, `visuelle_origem`, `visuelle_dw`, `visuelle_metabase`); `.env.example:1,6,13,29-30` (`visuelle_origem`, `visuelle_dw`, `admin@nunalie.local`, palavra-passe por omissão com a marca); nomes das bases e do projeto Compose. O inventário A1 contou 29 ficheiros com «Nuna Lie» e 57 linhas técnicas (área A1 trata a mecânica da renomeação; aqui só a coerência narrativa — C2a-04).
- **Áreas operacionais:** presentes em `cap4_requisitos.md:173-193` (§4.7, Tabela 4.9) com seis áreas — coleção e gestão de categoria; logística e reposição; rede de lojas; marketing e CRM; direção; sistemas de informação e dados — e as quatro colunas pedidas pelo enunciado (recursos físicos e humanos, serviços, informação, integração no sistema, com «existe/falta»). Referidas em `cap1:119` e `cap4:12`; não ligadas aos processos da Tabela 3.6 nem a um modelo global do SI; a loja online da ZAZA (CLAUDE.md:8) não aparece como área nem como fonte. Hipótese H7 («faltam a análise das áreas operacionais e o plano de levantamento»): **refutada** na parte das áreas, **confirmada** na parte do plano de levantamento.

#### 5. (d) «garantir»/«assegurar» e brasileirismos (contagem por ficheiro)

| Ficheiro | garantir/assegurar (e derivados) | Linhas | Brasileirismos |
|---|---|---|---|
| `docs/relatorio/cap1_introducao.md` | 1 | :68 «é preciso garantir que nenhum modelo usa informação…» | 0 |
| `docs/relatorio/cap2_viabilidade.md` | 0 | — | 0 |
| `docs/relatorio/cap3_planeamento.md` | 0 | — | 0 |
| `docs/relatorio/cap4_requisitos.md` | 1 | :58 «garantir cargas corretas e completas» | 0 |
| `docs/relatorio/indice_proposto.md` | 0 | — | 0 |
| `docs/relatorio/anexos/B_mapeamentos_fonte_destino.md` | 0 | — | 0 |
| `docs/relatorio/anexos/D_diagramas_bpmn.md` | 0 | — | 0 |

Lista pesquisada (grep -i -w): você, arquivo, usuário, registro, equipe, time, acessar, tela, gerenciar, deletar, cadastro, aplicativo, planilha, mídia, banco de dados, contato, controle, seção, recepção, aspecto, detecção, conferir, ao invés de, fato(s), ótimo, mouse, a gente, e grafias com ô/ê (econômico, fenômeno, anônimo, eletrônico, acadêmico, gênero, bônus, prêmio, homogêneo/heterogêneo). Controlo de sanidade: «projeto» (2/7/11/3) e «secção» (0/2/0/1) foram encontrados, confirmando que a pesquisa funcionou. Nota lateral: a interface do Metabase está em `pt_BR` (`docker/docker-compose.yml:71`), o que trará vocabulário brasileiro à demonstração, não ao relatório.

#### 6. Hipóteses do brief tocadas por esta área

- **H4** (velocidade/streaming): o relatório exclui explicitamente CDC e tempo real (`cap1:109`); a velocidade é emulada pela carga incremental por data de referência — a ausência de qualquer enquadramento big data (C2a-02) deixa essa emulação sem nome.
- **H6** (Google Trends é estruturado): confirmada pelo próprio relatório (`cap1:103`, `cap5:40`, `docs/plano_implementacao.md:21-24,39`).
- **H7**: refutada quanto às áreas operacionais (Tabela 4.9 existe com as quatro dimensões); confirmada quanto ao plano de levantamento de requisitos (C2a-01).
- **H8/H9** (NoSQL para JSON/reviews; reviews filtradas): não há fonte semiestruturada nem não estruturada; o relatório declara a lacuna (`cap5:59`, `cap9:55,149`); decisão em aberto (C2a-03).

### 4.4 Entregáveis 5–7

#### Matriz de conformidade — entregáveis 5, 6 e 7 (texto exato do enunciado, p. 3)

**Entregável 5 — «Definição e caracterização dos diferentes tipos de sistemas de dados a modelar e a implementar para suporte aos processos de integração de dados referidos e aos processos de visualização e análise identificados e caracterizados no dossier de requisitos do sistema.»**

| item | estado | evidência | ação necessária | esforço | observações |
|---|---|---|---|---|---|
| 5.1 Identificação e caracterização das fontes (natureza, grão, forma, volume, período, cobertura) | Cumprido | cap5:30-59 (Tabela 5.1); SQL: 82,6% = 1 323 817 / 1 602 091 confirmado | acrescentar a meteorologia excluída (D10) e a nota Q05 no 82,6% | S | C2b-08; outros |
| 5.2 Sistema operacional simulado (OLTP, 3FN) definido e caracterizado | Cumprido | cap5:67-114; figuras/fig5_1_modelo_origem.mmd; SQL: origem 863 MB, 9 tabelas | — | — | problemas de qualidade preservados na origem, tratados no ETL (cap5:78-83) |
| 5.3 Separação OLTP ↔ DW (dois servidores, sem dblink, ETL só lê) | Cumprido | cap5:116-125; database/dw/01_esquemas.sql:4-6; cap6:40 | citar RO3 | S | C2b-02 |
| 5.4 Camadas do DW (raw/stg/dw/ml/ctl) definidas e coerentes com os esquemas reais | Cumprido | cap5:127-149 (Tabela 5.3) vs Anexo A.3 e SQL: raw 9 tabelas/679 MB, stg 6, dw 11 tabelas + 7 vistas, ml 5, ctl 8; total 1 801 MB | — | — | descrição e esquemas coincidem |
| 5.5 Modelo dimensional (Kimball: processos, grão, dimensões conformadas, factos; membros −1/−2; outrigger) | Cumprido | cap5:151-283; fig5_3 (23 FK = DDL de 05–08_*.sql); SQL dim_atributo 27/10/59, 8 ambíguos, 93 com série | explicitar alternativas (Data Vault, OBT, dois factos de previsão já referido) | S | C2b-03 |
| 5.6 Tipos de sistemas para fontes semiestruturadas e não estruturadas (variedade) | Em falta | cap5:40,59; docs/decisoes.md:12 (D3); cap9:55 | decisão do grupo: implementar (L) ou desenhar e justificar (S/M) | L | C2b-01; mínimo do enunciado cumprido pelo Google Trends |
| 5.7 Ligação dos sistemas de dados aos processos e requisitos do dossier (cap4) | Parcial | grep: 0 códigos RO/RC/RM/RSD em cap5; cap4:131-139 liga no sentido inverso | coluna «Requisito» na Tabela 5.7 e referências inline | S | C2b-02 |
| 5.8 Outros sistemas de dados do projeto (metadados do Metabase em metabase_app; zona de aterragem em ficheiro) | Parcial | cap7:347; cap5:143; metabase-api.md:10 | incluir na Tabela 5.3/fig5_2 como sistemas de dados com tipo e função | S | outros |
| 5.9 Verificação do modelo (testes de aceitação, auditoria, volumes) | Cumprido | cap5:305-321; reconciliacao-fase8.md (todas as contagens iguais); SQL tamanhos | — | — | — |
| 5.10 Escalabilidade dos sistemas escolhidos no cenário de big data do enunciado | Parcial | cap2:46; cap8:58 (uma frase sobre particionamento/réplicas); cap5 omisso | parágrafo no §5.4 ou §5.9 («o que mudaria com 10× o volume») | S | sobrepõe-se à área D |

**Entregável 6 — «Definição, caracterização do sistema de integração de dados a modelar e a implementar para povoamento dos diversos sistemas de dados identificados e caracterizados anteriormente, de acordo com o requistos estabelecidos.»**

| item | estado | evidência | ação necessária | esforço | observações |
|---|---|---|---|---|---|
| 6.1 Arquitetura do ETL (componentes, extração só de leitura, transformações puras, carga) | Cumprido | cap6:17-65; fig6_1; src/main_etl.py:239 (advisory lock), 465 (código 2); src/etl/loaders/loader.py:190-200 | — | — | correspondência código ↔ texto confirmada por amostragem |
| 6.2 Carga incremental simulada, watermark, modos, retoma (I75); diferença face a CDC | Cumprido | cap6:67-124 (Tabelas 6.2–6.4); evidências i1–i3 e i6 (42 objetos iguais; «estado_factos iguais: True») | registar «não fazer streaming/CDC» como decisão | S | H4; outros |
| 6.3 Mapeamentos fonte-destino coluna a coluna | Cumprido | cap6:126-197 (Tabelas 6.5–6.9); Anexo B; transform_relatorio.py:20-25 (outer join + falha), transform_reposicoes.py:19-23 (ISO), extract_gtrends.py:69-93 (segundas-feiras, repetidas, SHA-256) | — | — | — |
| 6.4 Regras de qualidade e quarentena (catálogo, ações, contagens) | Cumprido | cap6:199-238 (Tabela 6.10) = Anexo C = ctl (3 618 problemas, reconciliacao-fase8.md:29-30) | — | — | — |
| 6.5 Integração da fonte externa (Google Trends) com controlos próprios | Cumprido | cap6:240-262; SQL dim_atributo: 93 com série, 6 esparsas, 3 em falta; 21 120 linhas | — | — | — |
| 6.6 Fluxos em BPMN 2.0 | Cumprido (render não verificado) | cap6:264-300; figuras/fig6_2–6_4 .mmd e .bpmn existem | — | — | PNG/BPMN não abertos (regra 3) |
| 6.7 Idempotência, transações, falhas e retoma | Cumprido | cap6:302-365; i6-comparar-impressoes.out; i8-pytest-idempotente.out | — | — | só ctl.execucao, quarentena_detecao e stg mudam na 2.ª execução, como o texto diz |
| 6.8 Reconciliação origem → DW | Cumprido | cap6:367-408 (Tabela 6.15) = reconciliacao-fase8.md:9-15 | — | — | — |
| 6.9 Povoamento de todos os sistemas identificados (origem por bootstrap; metabase_app por configurar_metabase) | Parcial | cap5:71 (bootstrap fora do ETL); cap7:347; evidências p1 e m1 | uma frase no §6.1 a situar os três povoamentos | S | outros |
| 6.10 Conformidade explícita com os requisitos estabelecidos (RO1–RO3, RC1, RC3–RC5, RC7, RM2) | Parcial | grep: 0 códigos em cap6; cap4:86-125 tem o estado e a evidência | referências inline e coluna «Requisito» nas Tabelas 6.1/6.10/6.13 | S | C2b-02 |
| 6.11 Componente de velocidade (streaming / CDC real) | Ainda não aplicável | cap6:109-124; CLAUDE.md §7 (opcional) | decisão a registar | — | H4 |
| 6.12 Fontes semiestruturadas / não estruturadas no ETL | Em falta | cap6:242, 414 | depende de C2b-01 | L | — |

**Entregável 7 — «Definição, caracterização do sistema de visualização e análise de dados a implementar, para acolhimento e aplicação dos modelos e técnicas de aprendizagem máquina escolhidas para a deteção precoce de tendências de aquisição de produtos e para a previsão da procura de produtos ou de categorias de produtos na empresa idealizada.»**

| item | estado | evidência | ação necessária | esforço | observações |
|---|---|---|---|---|---|
| 7.1 Arquitetura analítica (fluxo, etapas, controlo, determinismo) | Cumprido | cap7:19-33; fig7_1; src/main_analise.py:3-17, 86-89 | — | — | — |
| 7.2 Métricas de tendência (crescimento, aceleração, situações extraordinárias) normalizadas pelo sortido | Cumprido | cap7:35-79 (Tabela 7.1); src/analise/indicadores.py:8-18; SQL Tabela 7.2 e alertas por ano exatos | — | — | limitação I72 (momentum) documentada |
| 7.3 Modelo de ML para deteção precoce (D+14, HistGradientBoosting, origem móvel, alertas com limiar do treino) | Cumprido | cap7:81-135; src/analise/deteccao_precoce.py:28-36, 72; SQL 334/333/125/190, 725 vs 275, % sinalizados 11–28% | explicitar antecedência e definição de «tendência emergente» | S | C2b-07; H1 refutada no essencial |
| 7.4 Previsão da procura por categoria/cor/tecido com técnicas de séries temporais (sazonal ingénuo, regressões, Holt-Winters; h = 1/4/8) | Cumprido | cap7:137-228; src/analise/previsao.py:41-49; SQL 47 446 previsões, 22/10/22 termos, origens 2019-01-07 a 2020-02-10 | ligação ao uso operacional; alternativas SARIMA/Prophet | S/M | C2b-04, C2b-03 |
| 7.5 Prevenção de fuga de informação | Cumprido | cap7:230-248 (Tabela 7.11); database/dw/09_ml.sql:52; previsao.py:65-69 | — | — | — |
| 7.6 Avaliação com métricas apropriadas e intervalos de confiança | Cumprido | cap7:250-312; vw_avaliacao_modelo = Python (test_fase6_previsao.py:215-225; p9 13/13) | justificar a escolha das métricas (sem sMAPE/RMSE) | S | C2b-07 |
| 7.7 Análise crítica dos resultados (validade, limitações, pressupostos) | Cumprido | cap7:283-312, 426-435; cap9 | corrigir cap7:186 (ETS nas cores = 96%) | S | C2b-05 |
| 7.8 Sistema de visualização (Metabase, 6 dashboards por RSD, perfis, segurança) | Cumprido | cap7:343-424; SQL 14 objetos dw/0 noutros esquemas; m4 (43 cartões OK); m5 (12/12); Tabela 7.18 = Tabela 4.8 | — | — | cartão MASE lento (outros) |
| 7.9 Hipótese do Google Trends testada e reportada (resultado negativo) | Cumprido | cap7:314-341; Anexo G.3–G.5 | — | — | — |
| 7.10 Alertas atuais e capacidade de demonstração ao vivo | Parcial (limitação dos dados) | cap7:135, 434; metabase-api.md:25 (0 alertas/subscrições no Metabase) | base de demonstração a uma data de 2019; explicar alerta = coluna vs notificação | S | outros |

#### (a) Qualidade da explicação por capítulo

**Capítulo 5.** Explica o porquê de cada escolha de modelação (Tabela 5.7), distingue factos observados de factos derivados, justifica os membros especiais, o outrigger da dimensão atributo, a dimensão de tempo única e a separação talões/relatório com três razões verificáveis, e fecha com a verificação do modelo. É honesto ao dizer que a heterogeneidade é semântica e não estrutural. Falta, porém, o enquadramento que o entregável 5 pede: nunca responde diretamente «quais são os tipos de sistemas de dados e porquê estes» (OLTP simulado, DW em camadas, zona de aterragem em ficheiro, metadados de BI), não considera alternativas (Data Vault, OBT, NoSQL), não cita requisitos e não discute escalabilidade. A omissão da meteorologia excluída e a nota em falta no 82,6% são pormenores.

**Capítulo 6.** É o capítulo mais maduro: componentes com responsabilidades, as duas opções de arquitetura justificadas, carga incremental simulada contrastada com CDC (Tabela 6.4), modos de carga, mapeamentos coluna a coluna, catálogo de qualidade com ações, BPMN, idempotência com quatro mecanismos, comportamento perante falhas (Tabela 6.13) e a narrativa da correção I75. As verificações por amostragem no código (outer join com falha, coerência ISO, segundas-feiras e SHA-256, código de saída 2, bloqueio consultivo) e a execução de idempotência da área B confirmam o texto. Fraquezas: cinco termos proibidos, nenhuma referência a requisitos, ausência da discussão ETL vs ELT e de streaming como alternativa rejeitada, e o povoamento da origem e de metabase_app fica fora do capítulo.

**Capítulo 7.** Explicação de nível elevado: define cada indicador com fórmula e janela, justifica o denominador por par ativo, expõe a convenção dos horizontes com exemplo, separa duas precisões que o leitor confundiria, reporta um resultado negativo (Google Trends) e lista o que não é validação independente. Todos os números testados coincidem com a base. Faltam a justificação da escolha das métricas, a ligação do alvo (intensidade em log) à decisão operacional de reposição, as alternativas de modelos (nenhuma menção a SARIMA/Prophet/LightGBM) e a citação dos CSV da análise exploratória que sustentam o quadro «exploratório vs DW»; uma frase sobre a cobertura do ETS está errada para as cores.

#### (b) Afirmações do relatório face ao código e aos dados

| capítulo:linhas | afirmação | ficheiro de código / dados | resultado |
|---|---|---|---|
| cap7:186 | ETS aplica-se «em cerca de metade das linhas de categoria e cor e em 30% das de tecido» | ml.comparacao_atributo (SQL); anexos/G_resultados_completos.md:100,103 | **Não suportada para a cor**: 476/889 = 53,5%; 450/468 = 96,2%; 277/933 = 29,7% |
| cap5:20 | ficheiros excluídos: imagens (D9) e partições stfore (D8) | docs/decisoes.md:19 (D10); notebooks/analise_exploratoria/README.md:19-24 | **Incompleta**: a meteorologia também foi excluída (D10) |
| cap5:57 | sobreposição talões/relatório 82,6% (1 323 817 em 1 602 091) | SQL sobre dw.fact_compra e dw.fact_relatorio_vendas | **Suportada** (82,6% exatos), mas só sem os 3 clientes anómalos, o que o cap5 não diz (cap9:48 diz) |
| cap7:93; cap5:264 | alvo «D+14 a D+83 (70 dias)» | src/analise/catalogo_modelos.py:12 e database/dw/08_factos_analiticos.sql:81-82 dizem «D+14 e D+84»; variaveis.py:24 e 09_ml.sql:51 confirmam D+83 inclusivo | **Notação dupla** (código correto; texto do catálogo com limite exclusivo) |
| cap6:308 | dimensões com «ON CONFLICT (chave natural) DO UPDATE» | src/etl/loaders/loader.py:59, 71, 81, 88 | **Suportada com nuance**: dim_loja usa DO NOTHING |
| cap7:129 e dashboards.py:95-97 | exploratório M0 0,449/0,45/0,40 → M2 0,396/0,64/0,47 | notebooks/analise_exploratoria/resultados/teste2a_resultados_14dias_alvo_taloes.csv (médias dos 4 cortes) | **Suportada**, mas a fonte não é citada no cap7 |
| cap5:135-141 (camadas) | raw 9 tabelas ~680 MB; stg 6 UNLOGGED; dw 5 dim + 6 factos + 7 vistas; ml 5; ctl 8 | SQL pg_class/pg_total_relation_size; Anexo A.3; 10_vistas.sql + 11_vistas_bi.sql | **Suportada** (679 MB; 11 tabelas + 7 vistas em dw; 1 801 MB no total) |
| cap7:98-107, 171-181 (modelos) | 5 modelos por produto (HistGradientBoosting, log1p, 300 iterações, taxa 0,05) e 7 por atributo | src/analise/catalogo_modelos.py:15-36; deteccao_precoce.py:72; previsao.py:47-49; dim_modelo 26 linhas | **Suportada** |
| cap7:256-269 (métricas) | MAE em log, ganho emparelhado com IC, MASE, WAPE, viés, Spearman, top-10%; vista = Python | database/dw/10_vistas.sql:13-69; src/analise/avaliacao.py:25-74; tests/test_fase6_previsao.py:215-225 | **Suportada** |
| cap7:361, 367-376, 401 (dashboards) | 43 consultas em database/queries/01–06; 6 dashboards (8+10+6+5+5+9) por RSD1–6 | database/queries/*.sql; src/metabase/dashboards.py:129-223; m4-provisionar.out | **Suportada** |
| cap7:354-359 (segurança) | SELECT em 14 objetos de dw; 13 tentativas recusadas | SQL has_table_privilege (14/18 em dw, 0 noutros); tests/test_fase7_metabase.py:153-161 (7 SELECT + 6 escritas = 13) | **Suportada** |
| cap6:159, 166, 193 (transformações) | outer join com falha; coerência ISO; segundas-feiras e semanas repetidas recusadas | transform_relatorio.py:20-25; transform_reposicoes.py:19-23; extract_gtrends.py:69-77 | **Suportada** |

#### (c) Coerência dos números do capítulo 7 com as bases (SQL só de leitura, papel auditoria_ro, bases da auditoria à referência 2020-02-24)

| número no relatório | resultado na base | estado |
|---|---|---|
| Tabela 7.2: 4 282 / 1 655 / 7 748 linhas; 3 576 / 1 603 / 5 064 com intensidade; alertas 36/31, 25/15, 54/31 (cap7:65-69) | iguais | igual |
| 192 alertas em 3 775 semanas com z-score; 53/1 116 (2018), 121/2 357 (2019), 18/302 (2020); 1.º z 2018-06-04; 1.º alerta 2018-06-11 (cap7:74-77) | 1 116 + 2 357 + 302 = 3 775; 53/121/18; datas iguais | igual |
| Tabela 7.5 (WAPE/Spearman/top-10% dos 5 modelos) e 1 887 produtos (cap7:115-123) | dw.vw_avaliacao_modelo: 0,602/0,191/0,182 … 0,412/0,657/0,530; n = 1 885 com valor real; 1 887 previsões por modelo | igual |
| M2: 334 alertas (333 com valor real), 17,7%; 725 vs 275 unidades; precisão 37,5%; cobertura 65,8% (125 de 190); coortes 537/524/486/338 + 2; 11%–28% sinalizados; por corte 0,386/0,315/0,574/0,320 e 0,444/0,642/0,592/0,441 (cap7:110, 133, 306-312) | 334/333/125/190; 725/275; coortes 537/524/486/340 (338 com real); 15,5/27,9/11,1/15,0%; precisões por corte iguais | igual |
| Tabela 7.9 (momentum: categoria +0,121 [+0,065; +0,171], +0,055, +0,031; cor +0,060 [+0,026; +0,089]; tecido +0,052 [−0,002; +0,099]) e Tabela 7.13 (B0: MAE 0,424/0,420/0,426; MASE 0,90/0,90/0,92; WAPE 0,455/0,448/0,448; viés +0,13/+0,11/+0,10) | ml.comparacao_atributo: iguais | igual |
| 47 446 previsões por atributo; 22 categorias, 10 cores, 22 tecidos com previsões; origens de 2019-01-07 (cap7:115, 149, 164) | 18 550 + 10 452 + 18 444 = 47 446; 22/10/22; origens 2019-01-07 a 2020-02-10 | igual |
| ETS aplicável em «cerca de metade» das linhas de categoria e cor e 30% de tecido (cap7:186) | 53,5% / 96,2% / 29,7% | **diferente** (cor) |
| 14 objetos do esquema dw acessíveis ao Metabase; sem acesso a raw/stg/ml/ctl (cap7:354-355) | 14/18 em dw; 0 em ctl, ml, raw, stg | igual |
| dim_atributo: 27 categorias, 10 cores, 59 tecidos; 8 termos ambíguos; 93 com série; 6 esparsas; 3 em falta (cap5:204; cap6:224-225) | 27/10/59; 8; 27 + 10 + 56 = 93; 1 + 5 = 6; 3 | igual |
| raw ≈ 680 MB; visuelle_dw 39 tabelas e 7 vistas, 1,8 GB; visuelle_origem 9 tabelas, 863 MB (cap5:137, 320-321) | raw 679 MB; 9 + 6 + 11 + 5 + 8 = 39 tabelas, 7 vistas; 1 801 MB; 863 MB, 9 tabelas | igual |
| 82,6% de sobreposição (1 323 817 em 1 602 091) (cap5:57) | 1 323 817 / 1 602 091 = 82,6% (sem clientes anómalos) | igual |
| painel 4 521 954 linhas; 13 685 linhas de tendência; 9 435 + 47 446 previsões; cobertura ≈ 70% do par ativo (cap7:39, 67, 115, 41) | p7-analise-todas.out: 4 521 954; 13 685; 9 435; 47 446; cobertura 0,702 | igual |

#### (d) Ocorrências de «garantir/assegurar» (e derivados) e brasileirismos

| ficheiro | garant*/assegur* | linhas | brasileirismos |
|---|---|---|---|
| docs/relatorio/cap5_sistemas_de_dados.md | 2 | 214 («o que assegura que»), 267 («CHECK garante que») | 0 |
| docs/relatorio/cap6_integracao.md | 5 | 91 («A garantia de que»), 235 («garantido por um índice único»), 244 («a base de origem garante»), 250 («garantir que o ficheiro»), 306 («Quatro mecanismos asseguram») | 0 |
| docs/relatorio/cap7_visualizacao_analise.md | 3 | 15 («desempenho garantido»), 95 («garantido por CHECK»), 389 («Distinções garantidas») | 0 |
| docs/relatorio/anexos/A_dicionario_dados.md | 0 | — | 0 (os 11 «time» detetados são o tipo SQL «timestamp with time zone», falsos positivos) |
| docs/relatorio/anexos/C_regras_qualidade.md | 0 | — | 0 |
| docs/relatorio/anexos/G_resultados_completos.md | 0 | — | 0 |
| docs/relatorio/figuras/*.mmd (9 ficheiros) | 0 | — | 0 |
| **Total** | **10** | | **0** |

Padrão de brasileirismos procurado: você, arquivo, usuário, registro, senha, time, equipe, gerenciar, deletar, acessar, mídia, contato, aplicativo, planejamento, banco de dados, cadastro, controle, fato, gerente, tela, celular, trem, ônibus, esporte, conosco, setor, tempo real. A única outra correspondência («através de», cap5:317) é português europeu corrente, não brasileirismo.

#### Hipóteses do brief tocadas por esta área

- **H1** (falta modelo explícito de deteção precoce): **refutada no essencial** — existe modelo de ML por produto (M0–M3, D+14, origem móvel, alerta com limiar do treino, precisão e cobertura); a antecedência é constante (14 dias) e não métrica; ao nível do atributo a deteção é por z-score (anomalia), como a hipótese dizia.
- **H2** (falta backtesting com origem móvel e faltam sMAPE/MASE): **parcialmente refutada** — origem móvel trimestral (produto) e semanal com reajuste mensal (atributo); MASE existe; sMAPE e RMSE não (C2b-07).
- **H3** (comparação com SO-fore): confirmada como não feita; o relatório não a reivindica e exclui as partições stfore (D8).
- **H4** (velocidade/streaming): confirmada como ausente; CDC discutido só como alternativa de produção (Tabela 6.4).
- **H5** (normalização pelo sortido): **refutada** — intensidade por par ativo com sensibilidade testada; limitação do momentum (I72) documentada.
- **H6 / H8 / H9** (variedade, NoSQL, reviews): confirmadas como lacunas assumidas (C2b-01).
- **H7** (áreas operacionais e plano de requisitos): fora do âmbito C2b; o cap4 existe e liga requisitos a processos, mas os caps 5–6 não o citam (C2b-02).

### 4.5 Entregáveis 8–9

#### Matriz dos entregáveis 8 e 9 (sub-pontos)

| Item | Estado | Evidência | Ação necessária | Esforço | Observações |
|---|---|---|---|---|---|
| **8.1 Construção do sistema** (fases, estrutura, inventário) | Cumprido | cap8_construcao_validacao.md:12-48 (Tabela 8.1); anexos/I_inventario_scripts.md:5-86; execução p1–p9 rc=0 (comandos.tsv) | — | — | Inventário coincide com o código: database/dw 11 SQL, queries 6, sources 2, tests 12 ficheiros |
| **8.2a Validação por testes** (estratégia, marcadores, resultados) | Cumprido | cap8:70-153 (Tabelas 8.3–8.7); anexos/E_testes_aceitacao.md; i8 «4 passed, 204 deselected» (208); t3/t5/t7–t10 = 201/201 aprovados | Corrigir «194 funções» → 176; acrescentar tempos Windows; versionar registo bruto | S | C2c-07, C2c-08 |
| **8.2b Validação de ponta a ponta do sistema completo** (Compose + Metabase isolado + Windows) | Parcial (declarado) — reproduzido pela auditoria | cap8:222-233 Tabela 8.9 («não» ×3); evidência contrária: m1–m6, t10, p1–p9 (Windows, projeto isolado, 43 cartões, 12/12, 32 passed) | Repetir num computador do grupo, guardar registos, atualizar cap4 RM1, cap8 §8.6/8.8, cap9 §9.2.5, cap10, Resumo, Anexo F.2 | S | C2c-01 |
| **8.3 Documentação** (README, docs por fase, decisões, anexos H/I) | Parcial | cap8:235-252 (Tabela 8.10); README.md:57-123; anexos H e I; A5-02 (README com estado antigo), A5-03 (sem ADR nem rastreabilidade) | Atualizar README; documentar a cadeia de montagem; ADR para decisões estruturais | S–M | C2c-05; cruza A5-02/A5-03 |
| **8.4 Justificação das ferramentas de integração** (PostgreSQL ×2, Python/pandas, SQLAlchemy/psycopg2, Docker Compose) | Parcial | cap8:50-68 (Tabela 8.2); decisoes.md:12 (D3, uma linha); cap8:52 «Não foi feita uma comparação formal com alternativas» | Tabela de alternativas e critérios; ADR retroativos | M | C2c-03 |
| **8.5 Justificação das ferramentas de visualização e análise** (Metabase, scikit-learn, statsmodels) | Parcial | cap8:61-64 (justificação do Metabase: «usado no projeto de referência do ano anterior») | Idem: porquê Metabase vs pgAdmin 4/Superset/Power BI; porquê HistGradientBoosting | M | C2c-03 |
| **9.1 Análise crítica do trabalho realizado em geral** (processo) | Parcial | cap9:120-129 (ações corretivas; «a auditoria não foi exaustiva»); cap3:63-83 (IA); cap3:117-125 | Secção «balanço do processo» | S | C2c-10 |
| **9.2 Análise crítica dos resultados** | Cumprido | cap9:15-38 (positivos, negativos, «o resultado que mais condiciona as conclusões») | — | — | Ponto forte |
| **9.3 Limitações** | Cumprido | cap9:40-101 (Tabela 9.1; §9.2.1–9.2.5, incl. limitações da validação) | Atualizar §9.2.5 após C2c-01 | S | Quatro tipos + validação |
| **9.4 Pressupostos** | Parcial | 0 ocorrências de «pressupost*» em cap1–cap10 (grep); conteúdo em cap9:61-65, cap2:138, cap4 | Tabela de pressupostos com efeito e verificação | S | C2c-02 |
| **9.5 Aplicação num contexto real** | Cumprido | cap9:103-118 (Tabela 9.2 protótipo vs empresa; «a diferença mais importante não é técnica») | — | — | |
| **9.6 Ações corretivas e melhorias** | Cumprido | cap9:120-153 (corretivas já feitas; Tabela 9.3 com 11 propostas priorizadas; RC8 como condição prévia) | Rever #2 após C2c-01 | S | |
| **Transversal — Conclusão (cap. 10)** | Cumprido | cap10_conclusao.md:1-72 | Atualizar linha 25 após C2c-01 | S | |
| **Transversal — Bibliografia** | Cumprido | bibliografia.md:5-41 (19 refs APA 7), 60-82 (citação → capítulo) | DOI Skenderi; PL04 no cap. 9 | S | C2c-11 |
| **Transversal — Consolidação e formato final** (modelo do docente) | Ainda não aplicável / Parcial | montagem/montar.py, render.py; verificacao_visual.md:3 («não pronta para entrega»; modelo não recebido) | Receita completa; alvo de extensão; estilos DOCX | S–M | C2c-05, C2c-06 |

#### (a) Qualidade da explicação por capítulo

**Cap. 8 — Construção e validação.** Explica *como* (fases, testes, marcadores, bases temporárias) e distingue honestamente três estados de validação, com uma tabela de âmbito que diz o que não foi reproduzido — raro e valioso. O *porquê* das ferramentas é o ponto fraco: razões dadas, alternativas ausentes e admitido como tal (8:52). As afirmações sobre atomicidade por fonte e idempotência dos dados de negócio são precisas e foram confirmadas por execução (i2, i6, i8). Pequenas imprecisões («versões fixas», «194 funções», tempos só de Linux) não alteram a substância.

**Cap. 9 — Análise crítica.** É o capítulo mais forte do relatório: declara que a avaliação não é independente, explica o mecanismo (seleção dos sinais nas mesmas origens de 2019), reporta o período posterior desfavorável e trata o Google Trends como resultado negativo documentado. As limitações estão tipificadas e cada melhoria tem utilidade e viabilidade. Falta nomear os «pressupostos» como tal e fazer o balanço do processo (planeamento, equipa, IA), que o enunciado inclui em «trabalho realizado em geral».

**Cap. 10 — Conclusão.** Curto, coerente com os caps. 8–9, sem afirmações novas; separa resultados de engenharia, resultados de análise e validade da avaliação, e assume a utilização de IA. Repete a frase «o Metabase não foi recriado num ambiente isolado», a atualizar.

**Bibliografia.** APA 7 correta, 19 referências todas citadas, com notas de verificação por referência e tabela de correspondência citação → capítulo. Skenderi et al. (2022) e os materiais das aulas estão referenciados. Faltas menores: DOI do artigo do Visuelle, PL04 sem citação no cap. 9, sem fontes para bootstrap em blocos e BPMN.

**Anexos E, F, H, I.** E e F são sínteses honestas (admitem inferências e o âmbito limitado da comparação com o DW do grupo). H é um guia executável que corrigiu o README e separa comandos destrutivos; só peca pelos tempos não representativos e pela ausência de requisitos de máquina e de isolamento. I é um inventário exato (contagens batem com o código).

#### (b) Bibliografia

- **APA 7?** Sim: ordem alfabética, s.d.-a/-b, itálico nos títulos de obras, «&» nas parentéticas, «et al.» para 3+ autores, URL e data de consulta para páginas web, materiais não publicados identificados (bibliografia.md:3, 5-41).
- **Skenderi et al. (2022) citado?** Sim: cap1:7,19,23,43; cap2:138,164; entrada completa em bibliografia.md:35 (pp. 2241–2246, URL openaccess; sem DOI).
- **Fontes das aulas?** Sim: Universidade do Minho (2026b) «Materiais das aulas práticas PL01 a PL04» citado em cap3:45, cap4:23, cap6:334; Universidade do Minho (s.d.) ficha «Som+» (PL05) em cap3:45; enunciado (2026a) em cap1:116 e cap3:45. O cap. 9 menciona a PL04 duas vezes (9:109, 9:146) sem citação.
- **Cobertura:** 19/19 referências citadas no texto e todas as citações com entrada (verificado por grep cruzado). Listas «Referências usadas neste capítulo» no fim de cada capítulo são removidas na montagem (montar.py:15-17).

#### (c) Estado do processo de consolidação

| Passo | Ficheiro | Estado | Dependências |
|---|---|---|---|
| 1. Capítulos + anexos + resumos + siglas → `relatorio_consolidado.md` | montagem/montar.py (52 linhas) | versionado e reprodutível; retira estados «Aprovado» e listas de referências por capítulo; embute figuras | Python padrão |
| 2. Markdown → `corpo.html` | **nenhum script** (sintaxe pandoc nos ficheiros) | não versionado; comando não registado | pandoc (não declarado) |
| 3. HTML → PDF paginado (índice, listas, capa) | montagem/render.py (69 linhas) | versionado; 3 passagens; cabeçalho «Nuna Lie» fixo (render.py:20) | playwright + Chromium, pypdf, pdftotext (poppler) — não declarados |
| 4. → DOCX | **nenhum script**; `relatorio_consolidado_docx.md` = consolidado sem as 11 linhas ZZ | não versionado; DOCX «sem estilos próprios» (verificacao_visual.md:49) | pandoc (presumido) |
| Verificação | montagem/folhas.py + verificacao_visual.md | folhas de miniaturas; verificações automáticas documentadas | Pillow, pdftoppm |
| Formato final | — | **modelo do docente não disponível** (17 menções «ainda não disponível»; nada na pasta do TP); PDF 176 páginas em formatação neutra; capa com 4 linhas de nomes por preencher | — |

Produtos versionados: 2 Markdown consolidados (≈344 KB cada), DOCX 10,1 MB e PDF 10,7 MB provisórios (cf. A5-07).

#### (d) Afirmações e suporte no código/execução

| Afirmação | Verificação | Resultado |
|---|---|---|
| cap8:58 «cerca de 1,8 GB no DW» | SQL pg_database_size | **Confirmado**: 1 801 MB |
| cap8:78 «39 tabelas e 7 vistas no DW» | information_schema.tables | **Confirmado**: ctl 8 + dw 11 + ml 5 + raw 9 + stg 6 = 39; 7 vistas |
| cap8:78, F.1 «14 objetos autorizados» | m1-configurar-metabase.out; m5 «SELECT só nos 14 objetos analíticos True» | **Confirmado** por execução |
| cap8:58 bloqueios consultivos; `INSERT … ON CONFLICT` | src/main_etl.py:239,381; src/main_analise.py:86 (`pg_advisory_xact_lock`); ON CONFLICT em loader.py, controlo.py, quarentena.py | **Confirmado** |
| cap8:61,190 `random_state` fixo | src/analise/deteccao_precoce.py:72 `random_state=0` | **Confirmado** |
| cap8:33, Tabela 8.2 Metabase v0.58.38; PostgreSQL 16 | docker-compose.yml:16,37,58; metabase-api.md «versão: v0.58.38»; bd.out 16.15 | **Confirmado** |
| cap8:65,191 «imagens com versão fixa» | postgres:16 (só major) | **Parcial** — só o Metabase está fixado |
| cap8:94 testes em bases temporárias criadas/apagadas | CREATE/DROP DATABASE em test_fase3:92-103, test_fase4:279-287, test_fase5:360-387 | **Confirmado** |
| cap8:97 «4 testes de idempotência (Fases 3–6)» | i8: exatamente 4 selecionados por `-k idempotente` | **Confirmado** |
| cap8:102-108 208 testes = 201 + 5 + 2 | i8 «4 passed, 204 deselected»; baterias por ficheiro 201/201 | **Confirmado** |
| Anexo E:3 / 00_indice:26 «194 funções» | 176 `def test_` | **Impreciso** (194 = linhas da folha) |
| cap8:66, cap9:80 bateria rápida «cerca de 20 minutos» | 39–74 min nesta máquina | **Dependente da máquina** |
| cap8:214 e2e «cerca de 7 minutos» | ≈24,5 min em Windows | **Confirmado para Linux**; não representativo |
| README:76 importar_origem «~1 min» | 214 s (p1) | **Não reproduzido** em Windows |
| cap9:139 «os talões vão até 2021» | SQL max(data_hora) origem.compra_cliente | **Confirmado**: 2021-06-24 |
| cap9:166 «falhas registadas em ctl.erro» | database/dw/02_ctl.sql:40; ctl.erro 0 linhas (auditoria), 4 (dev) | **Confirmado** |
| cap9:93 grupos sem administração só para ver | m5 «sem SQL nativo nem descargas True»; m7 Administrators (1), All Users (1) | **Confirmado** |
| cap9:76 portas só em 127.0.0.1 | docker-inspect-bases.txt HostIp 127.0.0.1 | **Confirmado** |
| cap8:36, I.2 43 consultas → 43 cartões | m4: 8+10+6+5+5+9 = 43, todos com dados | **Confirmado** |
| cap8:90 idempotência: só metadados técnicos mudam | i6: 42 tabelas iguais; mudam ctl.execucao, quarentena_detecao, stg | **Confirmado** |
| cap8:210 «SHA-256 dos 65 ficheiros» igual nos dois ambientes | — | **Não verificado** |
| cap8:141 201 aprovados / 20 min 38 s no computador do grupo | sem registo versionado | **Não verificado** |

#### (e) Termos proibidos e brasileirismos (linhas com ocorrências; grep -i, sem consolidados)

| Ficheiro | garant*/assegur* | Brasileirismos |
|---|---|---|
| cap1_introducao.md | 1 (l. 68) | 0 |
| cap2_viabilidade.md, cap3_planeamento.md | 0 | 0 |
| cap4_requisitos.md | 1 (l. 58) | 0 |
| cap5_sistemas_de_dados.md | 2 | 0 |
| cap6_integracao.md | 5 | 0 |
| cap7_visualizacao_analise.md | 3 | 0 |
| cap8, cap9, cap10, bibliografia.md | **0** | 0 |
| anexos/ (A–I, 00_indice, repositorio/) | **0** | 0 reais (36 «time» = tipos SQL em A_dicionario_dados.md e A_dicionario_completo.md) |
| anexos_proposta.md, correcoes_faseC.md, revisao_coerencia_faseA.md, indice_proposto.md | 0 | 0 |
| montagem/01_resumos.md, 02_siglas.md, verificacao_visual.md | 0 | 0 |
| Fora do relatório: proposta_tecnica.md 2; validacao_e2e.md 1; fase0/4/5/6 1 cada (títulos «Como se garant* que…» em fase5:251, fase6:216); decisoes.md 1; data/sources/README.md 1 (inventário A5) | 9 | 0 |
| Interface do Metabase | — | locale `pt_BR` (src/metabase/provisionar.py:85) — menus brasileiros na demonstração (A5-09) |

Total nos 10 capítulos: 12 linhas (todas fora da área C2c); correção sugerida em A5-06.

#### (f) Anexo H vs execução real (evidências p*/i*/m*/t*)

| O que o Anexo H diz | O que a execução mostrou | Desvio |
|---|---|---|
| H.1: Docker Desktop, Python 3.14, pasta `../visuelle2/visuelle2` ou `DADOS_ORIGEM_DIR` | Python 3.14 (venv); CSV encontrados (config.out); SHA-256 «os 5 CSV coincidem» (integridade.out) | Sem requisito de RAM/disco; pico ≈5 GB |
| H.2: `.env` a partir de `.env.example`; portas por omissão 5434/5433/3000 | Auditoria usou 15434/15433/13000 e projeto isolado `zaza_auditoria`; variáveis respeitadas (config.out) | Guia não explica como isolar da stack dos laboratórios (5433); compose com `name: visuelle` e `container_name` fixos |
| H.3 §1 venv + pip | rc=0; pip-freeze: pandas 3.1.1, numpy 2.5.4, SQLAlchemy 2.1.8, scikit-learn 1.9.1, statsmodels 0.15.0, pytest 9.2.0 | Versões flutuam dentro dos intervalos (A2-01) |
| §2 `up -d postgres_origem postgres_dw`; `ps` «healthy» | rc=0 em 19 s; ambos healthy (up-bases.out, docker-ps-bases.txt) | — |
| §3 config, integridade, bd | rc=0; PostgreSQL 16.15, TZ=UTC (bd.out) | 1.ª tentativa falhou por erro do auditor (caminho relativo); repetida com sucesso |
| §4 `importar_origem` (~1 min / 48 s) | rc=0, 214 s; 3 184 162 talões, 665 285 clientes (p1) | 4,5× o tempo |
| §5 `criar_dw` + dimensões | 15,9 s (11 SQL) + 30,0 s (96 atributos, 5 577 produtos, 129 lojas, 222 Q07) (p2, p3) | — |
| §6 `--atualizar`; factos inicial; Google Trends | 9,0 s «nada a aplicar»; 411 s (3 150 684 talões, 939 678 reposições, 1 280 416 semanas; quarentena 4/1/3 382); gtrends 12,6 s (21 120 valores, 9 deteções) (p4–p6) | Factos 3,7× o tempo (1 min 52 s) |
| §7 `main_analise --etapa todas`; verificar_fase5/6 | 742 s; 13 685 tendências (192 alertas), 9 435 + 47 446 previsões, 126 comparações; 18/18 e 13/13 (p7–p9); WAPE M2 0,412 e ganhos iguais aos do cap. 7/9 | 2,8× o tempo (4 min 28 s) |
| §8 Metabase: configurar → `up -d metabase` → provisionar → verificar_fase7 | 3,8 s; 3,4 s; saúde após 123 s; provisionar 307 s (6 dashboards, 43 cartões «Todos os cartões devolveram dados»); 12/12; `--verificar` 43 OK (m1–m6) | Funciona; o guia não diz que provisionar espera pela saúde (provisionar.py:63-74) |
| §9 bateria rápida «201 testes» | 201/201 aprovados por ficheiro (t1–t10); 39–74 min conforme agrupamento; idempotência f5/f6 24 e 15 min isolados vs ≈3 min em conjunto (i8) | «20 min 38 s» não reproduzido; `test_fase0_config` falha se corrido antes do §7 (pytest-fase0-config.out) |
| §10 `stop` | não executado pela auditoria | — |
| H.5 `-m completo` | 1 de 5 executado: `test_carga_completa_reconcilia_com_a_origem` 256 s (c1) | — |
| H.3 §6 «cargas seguintes» (idempotência, cap8 §8.3) | 2.ª execução: 0 linhas extraídas nas 3 fontes e no Google Trends, 0 alterações (i1–i4); impressão igual em 42 tabelas, difere só em ctl.execucao (10→20), quarentena_detecao (3 840→4 284) e stg esvaziadas (i6) | Exatamente o comportamento descrito em cap8:90 e H:119 |

---

## 5. Achados por área

Total: **73 achados** mantidos depois da fusão de duplicados entre áreas (128 achados brutos → 73) e da verificação adversarial; **0 descartados** (anexo `achados-descartados.md`). Os achados de severidade Média ou superior foram revistos por um revisor independente por lote, com três lentes (refutação, severidade, evidência); os de severidade Baixa e Sugestão não foram revistos adversarialmente (estado «Não aplicável»). A coluna «Verificação» é o estado da evidência dada pela área que encontrou o achado (Confirmado = ficheiro aberto ou comando executado); a coluna «Revisão» é o resultado da verificação adversarial.

### 5.1 Contagens

| Severidade | Crítica | Alta | Média | Baixa | Sugestão | Total |
|---|---:|---:|---:|---:|---:|---:|
| Achados mantidos | 0 | 2 | 11 | 46 | 14 | 73 |

| Revisão adversarial | Confirmado: 6 | Não aplicável: 44 | Parcial: 23 |
|---|

### 5.2 Tabela-resumo

| ID | Área(s) | Severidade | Título | Esforço | Decisão do grupo? | Verificação | Revisão |
|---|---|---|---|---|---|---|---|
| C2a-01 | C2a | Alta | Entregável 4: não existe um plano de levantamento de requisitos (nem para o sistema geral nem por processo); o capítulo 4 descreve, a posteriori, o… | M | sim | Confirmado | Confirmado |
| N-01 | N | Alta | Conhecimento concentrado para a defesa oral: o repositório tem um único commit e um único autor, e o relatório declara apoio extensivo de IA genera… | M | sim | Confirmado | Parcial |
| A5-01 | A1, A3, A5, A6, C2a | Média (era Alta) | Renomeação para «ZAZA» não iniciada: «Nuna Lie» aparece 73 vezes em 25 ficheiros (narrativa do relatório, capa, cabeçalho do PDF, interface do Meta… | M | sim | Confirmado | Parcial |
| C1-01 | C1, C2a | Média (era Alta) | Enquadramento «big data» e os 5 V ausentes do relatório: o enunciado define o cenário como «envolvendo big data» e nenhum capítulo usa o termo nem … | S | sim | Confirmado | Parcial |
| C1-04 | C1, C2a | Média | Áreas operacionais: a Tabela 4.9 existe, mas a «integração no modelo global do sistema de informação da organização» descreve os dados do DW e não … | S | não | Confirmado | Confirmado |
| C2b-01 | C1, C2a, C2b | Média (era Alta) | Entregável 5: todas as fontes são estruturadas e um único tipo de tecnologia (PostgreSQL) serve origem, DW e metadados; a diversidade estrutural qu… | L | sim | Confirmado | Parcial |
| C2b-02 | C2b | Média | Os capítulos 5 e 6 não referenciam os requisitos (RSD/RO/RC/RM) que justificam cada sistema e mecanismo, embora os entregáveis 5 e 6 estejam defini… | S | não | Confirmado | Confirmado |
| C2b-03 | C2b, C2c | Média (era Alta) | Alternativas rejeitadas não explicitadas nas decisões dos capítulos 5–7 (ETL vs ELT, estrela vs outras modelações, PostgreSQL vs NoSQL, HistGradien… | M | não | Confirmado | Parcial |
| C2c-01 | B, C2a, C2c | Média | Reprodução do sistema completo (Compose + Metabase isolado + Windows) declarada «por validar»/RM1 parcial em sete sítios do relatório, quando a exe… | S | não | Confirmado | Confirmado |
| C2c-02 | C2c | Média | Entregável 9: os «pressupostos» exigidos pelo enunciado não existem como item explícito — 0 ocorrências de «pressupost*» nos 10 capítulos; o conteú… | S | não | Confirmado | Confirmado |
| D-01 | D | Média | Não há análise de escalabilidade: extração, transformação e análise correm em memória em pandas (CSV lidos inteiros; incrementos extraídos para Str… | M | não | Confirmado | Parcial |
| H-01 | C1, C2b, H | Média | A «deteção precoce de tendências» está implementada como previsão do desempenho de produtos novos aos 14 dias (D+14 → D+14–D+83) com alerta por lim… | M | sim | Confirmado | Parcial |
| K-01 | K | Média | A proveniência dos dados não está registada: nenhum documento diz por que via, em que data e por quem foram obtidos os ficheiros do Visuelle 2.0, e… | S | sim | Confirmado | Confirmado |
| A1-01 | A1, A4, A5 | Baixa (era Média) | docs/ contém código executável e registos de execução; a pasta docs/auditoria/ está ocupada pela auditoria interna da Fase 8 e colide com o destino… | S | sim | Confirmado | Parcial |
| A1-03 | A1, A2, A3, A6 | Baixa (era Média) | Caminhos absolutos de um ambiente sandbox Linux (/home/claude/…, /root/.claude/projects/…) versionados em 4 ficheiros | S | sim | Confirmado | Parcial |
| A1-05 | A1 | Baixa | .gitkeep residuais em 5 pastas já com conteúdo e pasta modelos/ vazia «reservada» | S | sim | Confirmado | Não aplicável |
| A1-06 | A1 | Baixa | A pasta notebooks/ não tem notebooks: 8 scripts .py e 11 CSV de resultados; nome induz em erro | S | não | Confirmado | Não aplicável |
| A1-07 | A1 | Baixa | Fontes de diagramas e de capa duplicadas em dois locais canónicos (docs/diagramas/ e docs/relatorio/figuras/; 00_capa.html e capa.html) | S | não | Confirmado | Não aplicável |
| A2-02 | A2 | Baixa | Versão mínima de Python declarada de três formas incompatíveis (3.10+, 3.11+, 3.14 testada); a pilha validada não corresponde ao mínimo declarado | S | sim | Confirmado | Não aplicável |
| A2-03 | A1, A2, A3, C2c | Baixa (era Média) | A cadeia de produção do relatório e das figuras depende de pacotes e ferramentas não declarados (matplotlib, Pillow, playwright, pypdf, Node + bpmn… | M | sim | Confirmado | Parcial |
| A3-03 | A3 | Baixa | Credenciais por omissão fracas e conhecidas; as do Metabase têm valor por omissão no Compose (:-) e no código, pelo que o serviço arranca mesmo sem… | S | sim | Confirmado | Não aplicável |
| A4-01 | A4, A6 | Baixa (era Média) | Histórico reduzido a um único commit squash: sem rastreabilidade por alteração, sem bisect/blame úteis e sem autoria por ficheiro para um grupo de 5 | S | sim | Confirmado | Parcial |
| A4-02 | A2, A3, A4 | Baixa (era Média) | .gitignore cobre só os CSV diretamente em data/sources/: subpastas, arquivos (zip/gz), Parquet e imagens do Visuelle 2.0 entrariam no histórico com… | S | não | Confirmado | Parcial |
| A4-03 | A1, A4, A5, A6 | Baixa | Binários gerados do relatório (PDF, DOCX e capturas PNG dos dashboards) versionados: 93% do repositório e +21–28 MB incompressíveis por regeneração | S | sim | Confirmado | Não aplicável |
| A4-05 | A3, A4, C2a | Baixa | Sem .gitattributes: os fins de linha dependem do core.autocrlf de cada máquina e o SHA-256 dos scripts SQL registado em ctl.script_sql varia entre … | S | não | Confirmado | Não aplicável |
| A4-07 | A4 | Baixa | GitHub com 4 colaboradores para um grupo declarado de 5 membros | S | não | Provável | Não aplicável |
| A5-02 | A3, A5, C2a | Baixa (era Média) | README e registo de progresso descrevem um estado anterior («a aguardar aprovação antes do relatório») e o README não aponta para docs/relatorio/, … | S | não | Confirmado | Parcial |
| A5-03 | A5, A6 | Baixa (era Média) | Estrutura documental exigida pelo CLAUDE.md do grupo ausente: docs/enunciado/, docs/decisoes/ (ADR), docs/diario.md, docs/ideias.md, docs/rastreabi… | M | sim | Confirmado | Parcial |
| A6-06 | A5, A6, C2a, C2b | Baixa | Regra de escrita do CLAUDE.md §9 (duas palavras proibidas) violada em 23 linhas fora do relatório consolidado, 12 delas em capítulos do relatório; … | S | não | Confirmado | Não aplicável |
| A6-10 | A6 | Baixa (era Média) | O CLAUDE.md §6 enuncia factos sobre o Visuelle 2.0 já contrariados pelos ficheiros verificados, e o §7 lista modelos e métricas que o repositório n… | S | não | Confirmado | Parcial |
| A6-11 | A6 | Baixa | Ficheiros exigidos pelo CLAUDE.md ausentes: .gitattributes (§5), docs/enunciado/ (§1) e docs/rastreabilidade.md (§3) | S | sim | Confirmado | Não aplicável |
| B-01 | B, C2c | Baixa | Num clone fresco, `test_estrutura_de_pastas_da_fase0` falha porque `data/landing/gtrends` só passa a existir na 1.ª carga do Google Trends (o Git n… | S | não | Confirmado | Não aplicável |
| B-02 | A2, B | Baixa (era Média) | Instalação não reprodutível bit a bit: sem lock, `pip install -r requirements.txt` resolveu hoje versões diferentes das validadas pelo repositório … | S | não | Confirmado | Parcial |
| B-03 | B, C2c | Baixa (era Média) | Desempenho 3–4× inferior ao documentado: importação 214 s (vs 48 s), factos 411 s (vs 112 s), análise 742 s e 834 s na repetição (vs 268 s); a bate… | M | não | Confirmado | Parcial |
| B-04 | A3, A6, B | Baixa (era Média) | Não existe uma bateria de testes curta e independente dos dados reais: os 201 testes «rápidos» exigem as duas bases a correr, os 5 CSV (155 MB) e ≈… | M | sim | Confirmado | Parcial |
| B-05 | B | Baixa (era Média) | Metabase sem perfis de utilização: um único utilizador (administrador), só os grupos predefinidos (Administrators, All Users), nenhuma coleção/grup… | M | sim | Confirmado | Parcial |
| B-06 | A3, A6, B | Baixa (era Média) | A stack não admite uma segunda instância na mesma máquina sem alterar ficheiros do repositório: `container_name` fixos, portas 5433/5434 e nome de … | S | sim | Confirmado | Parcial |
| B-08 | B | Baixa | Saída de consola com caracteres fora de cp1252 («—», «º», «→») fica corrompida quando redirecionada no Windows e scripts Python auxiliares sem UTF-… | S | não | Confirmado | Não aplicável |
| B-10 | A3, A6, B | Baixa | pgAdmin 4 não faz parte da stack (não há serviço no compose) e a ligação do pgAdmin desktop às bases da auditoria não foi verificada (sem interface… | S | sim | Não verificado | Não aplicável |
| C1-03 | C1 | Baixa (era Média) | docs/rastreabilidade.md não existe; a rastreabilidade requisito → componente → evidência → secção do relatório está dispersa por quatro documentos,… | S | não | Confirmado | Parcial |
| C1-06 | C1 | Baixa | A checklist do CLAUDE.md §3 difere do PDF do enunciado: é mais exigente em três pontos e omite quatro requisitos do PDF; o PDF não está em docs/enu… | S | sim | Confirmado | Não aplicável |
| C1-07 | C1, C2a, C2c | Baixa | Relatório «no modelo do docente»: o modelo ainda não está disponível no projeto; capítulos com numeração provisória, nomes dos membros e capa por p… | S | não | Confirmado | Não aplicável |
| C1-09 | C1 | Baixa | «Caso de aplicação proposto e justificado»: a comparação de alternativas de dataset só está em docs/registo_progresso.md; o cap. 1 não a apresenta … | S | não | Confirmado | Não aplicável |
| C1-10 | C1 | Baixa | «Seguir a metodologia e as técnicas das aulas»: o repositório cita PL01–PL04 em vários sítios, mas a tabela «aula → onde entra no sistema» ficou no… | S | não | Provável | Não aplicável |
| C2a-06 | C2a | Baixa | Entregável 3: o plano para o trabalho restante até 20/12 não tem datas, os prazos por fase citados na Tabela 3.3 só existem na folha de cálculo, e … | S | não | Confirmado | Não aplicável |
| C2b-04 | C2b | Baixa (era Média) | Entregável 7: o alvo previsto por atributo é o logaritmo da intensidade por par ativo, mas o relatório não explica como o perfil de planeamento (RS… | S | não | Confirmado | Parcial |
| C2b-05 | C2b | Baixa | Afirmação incorreta no cap7:186 sobre a cobertura do ETS: nas cores aplica-se a 96% das linhas, não a «cerca de metade» | S | não | Confirmado | Não aplicável |
| C2b-08 | C2b | Baixa | O cap5 §5.1 lista os ficheiros do Visuelle 2.0 excluídos (imagens, partições stfore) mas omite a meteorologia, excluída pela decisão D10 e referida… | S | não | Confirmado | Não aplicável |
| C2b-09 | C2b | Baixa | Notação dupla do alvo da deteção precoce: «D+14 a D+83» no relatório e no DDL de ml, mas «D+14 e D+84» no catálogo que povoa dim_modelo e no coment… | S | não | Confirmado | Não aplicável |
| C2c-07 | A1, C2c | Baixa | Afirmações do cap. 8 e dos anexos só parcialmente suportadas pelo código ou pela execução: «imagens com versão fixa» (postgres:16 flutua no minor),… | S | não | Confirmado | Não aplicável |
| C2c-08 | C2c | Baixa | A validação no computador do grupo (201 aprovados; 20 min 38 s; verificações por fase) é afirmada em 6 documentos sem nenhum registo bruto versiona… | S | não | Confirmado | Não aplicável |
| E-01 | E | Baixa | dim_loja só tem o identificador: não há município, região, tipo nem dimensão da loja, pelo que não existe hierarquia loja → município nem ligação à… | M | sim | Confirmado | Não aplicável |
| E-02 | E | Baixa | fact_previsao mistura dois grãos e duas medidas (produto: unidades D+14–D+83; atributo: log da intensidade semanal), distinguidos por nivel/medida … | S | não | Confirmado | Não aplicável |
| F-01 | F | Baixa | Orquestração manual: o pipeline do README são nove comandos a executar por ordem (sem script único, agendador nem DAG), o que contribui para erros … | S | não | Confirmado | Não aplicável |
| G-01 | G | Baixa | A regra Q05 (clientes anómalos) é uma lista fechada de 3 identificadores: funciona para este dataset mas não deteta um cliente anómalo novo numa ca… | S | não | Confirmado | Não aplicável |
| H-02 | H | Baixa | O limiar do alerta usa o percentil 90 das previsões do próprio treino (ajustadas dentro da amostra), o que desloca a taxa de alertas: 17,7% dos pro… | S | não | Confirmado | Não aplicável |
| I-01 | I | Baixa (era Média) | O perfil de planeamento e reposição («responsável de stock e lojas») não tem nenhuma vista por loja nem de reposições: o papel do Metabase exclui d… | M | sim | Confirmado | Parcial |
| J-01 | J | Baixa | Sem logging estruturado: 0 usos do módulo logging; o progresso vai para a consola com print e o estado para ctl.execucao/ctl.erro | S | não | Confirmado | Não aplicável |
| J-03 | A4, J | Baixa | Sem integração contínua, linter, verificador de tipos nem medição de cobertura: não há .github/workflows, configuração de ruff/flake8/mypy nem pyte… | S | sim | Confirmado | Não aplicável |
| A3-11 | A3 | Sugestão | pytest.ini sem --strict-markers nem filterwarnings; a bateria documentada como 'rápida' inclui integracao, docker e metabase, e a política 'avisos … | S | não | Confirmado | Não aplicável |
| A4-10 | A4 | Sugestão | Sem LICENSE no repositório e sem nota, ao nível do repositório, sobre os termos de uso do dataset | S | sim | Confirmado | Não aplicável |
| A5-09 | A5 | Sugestão | Interface do Metabase provisionada em pt_BR (não existe pt-PT): na demonstração, os menus mostram termos brasileiros embora dashboards e consultas … | S | sim | Confirmado | Não aplicável |
| A6-12 | A6 | Sugestão | Duas definições de «concluído» coexistem: a anterior exige validação no computador do grupo (ausente do CLAUDE.md §10); a atual exige ADR, rastreab… | S | não | Confirmado | Não aplicável |
| B-11 | B | Sugestão | Arranque completo da stack e provisionamento do Metabase demoram: 123 s até `/api/health` responder, 307 s de provisionamento inicial, 2,1 s por ca… | S | não | Confirmado | Não aplicável |
| C1-08 | C1 | Sugestão | Métricas de previsão: sMAPE e RMSE ausentes (listadas no CLAUDE.md §7, não exigidas pelo enunciado); o MAE é calculado na escala logarítmica, o que… | S | não | Confirmado | Não aplicável |
| C2c-10 | C2c | Sugestão | A análise crítica «do trabalho realizado em geral» (processo: plano vs execução, equipa de 5, dependência da IA, lições) está dispersa entre cap. 3… | S | não | Confirmado | Não aplicável |
| C2c-11 | C2c | Sugestão | Bibliografia APA 7 completa e verificada, com pequenas lacunas: PL04 citada no cap. 9 sem referência, Skenderi et al. (2022) sem DOI, e sem fontes … | S | não | Confirmado | Não aplicável |
| D-02 | D | Sugestão | A camada raw guarda uma cópia de cada incremento extraído (≈ 679 MB, mais de um terço do DW de 1,8 GB) sem política de retenção documentada | S | não | Confirmado | Não aplicável |
| H-03 | H | Sugestão | Não há comparação com os resultados publicados do Visuelle 2.0 (SO-fore 2-10/2-1), embora o modelo por produto tenha uma estrutura análoga (2 seman… | M | sim | Confirmado | Não aplicável |
| H-04 | H | Sugestão | A coluna residuo_sazonal é uma cópia de crescimento_homologo (o nome sugere uma decomposição sazonal que não existe) | S | não | Confirmado | Não aplicável |
| I-02 | I | Sugestão | A direção não tem um painel-resumo de indicadores de negócio: usa os dashboards 1 e 4, de natureza analítica e técnica, e o relatório admite a falt… | S | não | Confirmado | Não aplicável |
| J-02 | J | Sugestão | Duplicação e funções longas nos verificadores: verificar_fase4–7 (534 linhas) repetem a mesma estrutura com funções auxiliares próprias; 3 funções … | S | não | Confirmado | Não aplicável |
| K-02 | K | Sugestão | O identificador de cliente pseudonimizado fica guardado ao nível da linha no DW (fact_compra.cliente_id) sem uso analítico além das marcas de anoma… | S | não | Confirmado | Não aplicável |

### 5.3 Detalhe por área

#### C1 · Conformidade — requisitos

**Pontos fortes**

- Os três tipos de métrica de tendência exigidos (crescimento, aceleração, situações extraordinárias) estão implementados num único facto, com regra anti-fuga por construção e recálculo independente com diferença 0 na auditoria interna *(Confirmado)* — `src/analise/indicadores.py:9-17`; `database/dw/08_factos_analiticos.sql:22-28`; `consulta_ro.py dw -q "SELECT count(*), count(crescimento_homologo), count(aceleracao_7d), count(zscore_anomalia) FROM dw.fact_tendencia_atributo" e "SELECT alerta, count(*) ... GROUP BY 1"`
- Séries temporais e ML num catálogo único: 26 modelos em dim_modelo (sazonal ingénuo, ETS, regressões por categoria/cor/tecido a 1/4/8 semanas; HistGradientBoosting por produto em D+14), com origem móvel, comparação emparelhada com IC por bootstrap e verificação 13/13 *(Confirmado)* — `src/analise/catalogo_modelos.py:3-8`; `consulta_ro.py dw -q "SELECT nivel, familia, count(*) FROM dw.dim_modelo GROUP BY 1,2" e "SELECT ... FROM dw.fact_previsao GROUP BY nivel, medida"`; `scratchpad/evidencias/p9-verificar-fase6.out (final)`
- Avaliação com métricas apropriadas e análise crítica honesta: MAE, MASE, WAPE, viés, Spearman, top-10 %, precisão e cobertura dos alertas, IC por bootstrap; resultados negativos (Google Trends, ETS) e a não independência da validação de 2019 são declarados no relatório e na própria saída do pipeline *(Confirmado)* — `docs/relatorio/cap7_visualizacao_analise.md:258-267`; `docs/relatorio/cap9_analise_critica.md:34-38`; `scratchpad/evidencias/p9-verificar-fase6.out:3-4`
- Arquitetura em camadas real e verificada nas bases: raw (9 tabelas), stg (6), dw (11 tabelas + 7 vistas), ml (5), ctl (8), zona de aterragem para a fonte externa, ETL em extração/transformação/carga com 10 regras de qualidade e quarentena; 2.ª execução deixa os factos iguais *(Confirmado)* — `consulta_ro.py dw -q "SELECT table_schema, table_type, count(*) FROM information_schema.tables WHERE table_schema IN ('raw','stg','dw','ml','ctl') GROUP BY 1,2"`; `consulta_ro.py dw -q "SELECT codigo, left(descricao,90) FROM ctl.regra_qualidade ORDER BY codigo"`; `docs/relatorio/cap6_integracao.md:29-35`
- O repositório já mantém a sua própria matriz de cumprimento do enunciado e declara as lacunas (só dados estruturados; validação não independente) em vez de as omitir *(Confirmado)* — `docs/auditoria_fase8.md:212-219`; `docs/relatorio/cap5_sistemas_de_dados.md:59`; `docs/plano_implementacao.md:290-301`
- Áreas operacionais tratadas explicitamente no relatório nas quatro dimensões do enunciado (recursos, serviços, informação, integração) para seis áreas, com a honestidade de as declarar inferidas dos dados *(Confirmado)* — `docs/relatorio/cap4_requisitos.md:173-186`
- Normalização das métricas pelo sortido já implementada (intensidade = unidades por par produto×loja ativo), com análise de sensibilidade a 9 definições de par ativo — a hipótese 5 do brief está satisfeita pelo repositório *(Confirmado)* — `docs/relatorio/cap7_visualizacao_analise.md:39-41`; `scratchpad/evidencias/p7-analise-todas.out (bloco sensibilidade)`
- A fonte de natureza distinta (Google Trends) foi integrada com rigor de engenharia (cópia de aterragem com hash, −1 → NULL, regras Q09/Q10) e o seu resultado analítico negativo é reportado em vez de omitido *(Confirmado)* — `docs/relatorio/cap6_integracao.md:224-225`; `docs/relatorio/cap9_analise_critica.md:71`; `scratchpad/evidencias/reconciliacao-fase8.md (secção A)`

##### C1-01 · C1, C2a · Média (proposta inicial: Alta) — Enquadramento «big data» e os 5 V ausentes do relatório: o enunciado define o cenário como «envolvendo big data» e nenhum capítulo usa o termo nem distingue o que é real do que é emulado

*Achados fundidos neste:* C2a-02: Entregável 1: o cenário «envolvendo big data» do enunciado nunca é enquadrado no relatório (zero ocorrências de «big data»/«5 V» nos capítulos 1–10); o 

- **Evidência** (verificação: Confirmado):
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf (fora do repositório), p. 1 §2` — «Pretende-se que cada grupo de alunos realize um trabalho de análise, planeamento, arquitetura e implementação de um sistema de análise de dados para um dado cenário aplic»
  - `grep -rn -i 'big data' --include=*.md . (sem docs/relatorio/montagem) ; grep -n -i -E 'cinco V|5 V|veracidade|velocidade|variedade' docs/relatorio/cap*.md` → «big data» só em docs/contexto_novo_chat.md:42 e docs/proposta_tecnica.md:369 (documento substituído); 0 ocorrências em cap1–cap10; 0 ocorrências de «
  - `docs/proposta_tecnica.md:369` — «| "Big data" | Cerca de 10 M linhas no total, escaláveis com `COPY`, particionamento por ano dos factos de transação e índices. A escala académica é declarada |»
  - `docs/relatorio/cap2_viabilidade.md:37-46` — «O volume de dados é compatível com esta infraestrutura: - `visuelle_origem`: 9 tabelas, cerca de 863 MB; - `visuelle_dw`: 39 tabelas e 7 vistas, cerca de 1,8 GB; o maior »
  - (+6 referências no registo da auditoria)
- **Impacto na nota:** O relatório não responde ao enquadramento com que o enunciado abre; o item 1 da checklist do grupo fica por cumprir. O material para a resposta já existe disperso (cap. 2 volume e infraestrutura, cap. 5 §5.1 heterogeneidade em quatro dimensões, cap. 6 §6.2 carga incremental simulada vs CDC, cap. 6 §6.4 veracidade, cap. 2 §2.5 valor), mas nenhuma secção o junta nem diz o que é real, emulado ou ausente.
- **Impacto na apresentação:** Pergunta previsível e sem secção a que apontar: «onde está o big data? como justificam volume, velocidade e variedade?». Risco de parecer que o grupo ignorou o cenário, quando na verdade tomou decisões conscientes (D3, D6) que só precisam de ser enquadradas.
- **Recomendação:** Acrescentar uma secção curta (fim do cap. 1 ou início do cap. 5) «Enquadramento em big data: o que é real e o que é emulado», com uma tabela V → evidência no sistema → real/emulado/ausente: Volume (3,2 M talões, 4,5 M linhas de painel, DW 1,8 GB: real mas moderado, sem necessidade de distribuição); Variedade (só estruturados; heterogeneidade de origem, grão, forma e semântica); Velocidade (emulada por carga incremental simulada com data de referência e watermarks, D6; sem CDC nem streaming); Veracidade (manifesto SHA-256, Q01–Q10, quarentena, reconciliação); Valor (ganhos demonstrados em 2.5). Fechar com o que seria preciso para escalar (particionamento, réplicas de leitura, CDC por trigger como na PL04), remetendo para a Tabela 8.2.
- **Alternativa:** Acrescentar uma componente real de velocidade (replay dos talões em micro-lotes diários ou CDC por trigger sobre visuelle_origem) para que pelo menos dois V sejam reais e não só justificados.
- **Trade-off:** A secção custa horas, não muda o sistema e aproveita texto existente. A componente real de velocidade custa dias, cria código novo a testar antes do congelamento de 13/12 e só compensa se o grupo a conseguir explicar e demonstrar ao vivo; o risco é dispersar esforço da explicação, que é o que mais pesa.
- **Esforço:** S · **Depende de decisão do grupo:** sim — O grupo limita-se a justificar os 5 V com o sistema atual numa secção nova (esforço S) ou acrescenta também uma componente real de velocidade (replay ou CDC, esforço M–L) antes do congelamento de 13/12?
- **Hipóteses relacionadas:** H4, H6
- **Revisão adversarial:** Parcial. As referências confirmam-se: «big data» só surge em dois documentos internos (contexto_novo_chat.md:42 e proposta_tecnica.md:369, este marcado como substituído) e há 0 ocorrências de 5 V, velocidade, variedade ou veracidade nos capítulos, anexos e bibliografia; os números de volume conferem com o DW (1801 MB; 3 150 684 linhas em fact_compra; 4 521 954 no painel). A parte do título «nem distingue o que é real do que é emulado» é falsa: cap1:87-109, cap5 §5.2 e cap6 §6.2 (com «Porque é simulada» e a Tabela 6.4) fazem essa distinção. A lacuna é de enquadramento, com material já escrito e correção de esforço S, pelo que Média é mais ajustada do que Alta. *Reformulação:* Enquadramento «big data» ausente dos capítulos: o termo e os 5 V nunca aparecem, embora volume, heterogeneidade, carga simulada e qualidade estejam tratados de forma dispersa O enunciado define o cenário como «envolvendo big data» (p. 1) e o relatório nunca usa o termo; o volume é discutido no cap. 2 (com a conclusão de que não exige infraestrutura distribuída) e o que é simulado está explícito nos caps. 1, 5 e 6 (origem simulada; carga incremental simulada vs CDC, Tabela 6.4). Falta uma secção curta que reúna estes elementos sob o enquadramento pedido; os 5 V vêm da checklist do grupo, não do enunciado.

##### C1-04 · C1, C2a · Média — Áreas operacionais: a Tabela 4.9 existe, mas a «integração no modelo global do sistema de informação da organização» descreve os dados do DW e não a ligação aos sistemas da empresa, e os processos de tratamento de informação por área ficam implícitos

*Achados fundidos neste:* C2a-05: Áreas operacionais tratadas a um nível básico: uma linha por área, sem ligação explícita aos processos de tratamento de informação nem ao «modelo global

- **Evidência** (verificação: Confirmado):
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf (fora do repositório), p. 3` — «as várias áreas operacionais identificadas no caso de estudo escolhido, bem como os processos de tratamento de informação que com elas possam estar eventualmente associad»
  - `docs/relatorio/cap4_requisitos.md:175,180,187-188` — «As áreas foram **inferidas a partir dos dados disponíveis**: ... Os recursos indicados são **estimativas qualitativas de um cenário plausível**, não dados da empresa. A c»
  - `docs/relatorio/cap9_analise_critica.md:107-109` — «| Aspeto | Protótipo | Implementação empresarial (proposta, não testada) | | Fontes | ficheiros históricos, carga simulada | ligação ao sistema de vendas, com CDC (por ex»
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf, p. 3` — «[...] as várias áreas operacionais identificadas no caso de estudo escolhido, bem como os processos de tratamento de informação que com elas possam estar eventualmente as»
  - (+2 referências no registo da auditoria)
- **Impacto na nota:** O requisito está tratado nas quatro dimensões pedidas, mas a dimensão mais «engenharia de sistemas de informação» do enunciado — como o sistema de análise se liga ao SI global da organização (POS/talões, ERP/logística, CRM/fidelização, loja online, fornecedor externo) — não tem figura nem parágrafo próprio; a coluna «Integração» responde «que dados do DW servem a área». A associação área → processo de tratamento de informação → perfil existe em peças separadas (3.5, 4.2, 4.5) mas não é feita na Tabela 4.9.
- **Impacto na apresentação:** Pergunta previsível «como é que isto se integra no sistema de informação da empresa?» sem uma figura a mostrar; a resposta hoje dispersa-se entre 4.7, 5.3 e 9.3.
- **Recomendação:** Completar 4.7 com (1) uma figura Mermaid do SI global idealizado da ZAZA (POS, ERP/logística, CRM, loja online, fornecedor externo de tendências) com o DW a receber de cada sistema, assinalando o que o protótipo simula com visuelle_origem e o que ficaria por ligar (CDC, agendamento), e (2) uma coluna «processo de tratamento de informação» por área, ligada aos processos de 3.5 e aos perfis de 4.2.
- **Alternativa:** Tratar a integração no SI apenas no cap. 9.3 (a Tabela 9.2 já contrasta protótipo e implementação empresarial) e remeter de 4.7 para lá.
- **Trade-off:** A figura no cap. 4 responde onde o enunciado o pede e serve a defesa oral; remeter para o cap. 9 evita duplicação mas deixa 4.7 incompleto face ao texto do PDF.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H7
- **Revisão adversarial:** Confirmado. A Tabela 4.9 cobre recursos, serviços e informação por área, mas a coluna «Integração no sistema» lista objetos do DW e dashboards (cap4:184-191) e o texto reinterpreta o pedido como «como se integra no sistema» (cap4:175). A Figura 3.2, apesar do título «Arquitetura global», mostra os componentes do sistema de análise num único computador (cap3:129-133), e a ligação aos sistemas da empresa só surge como proposta na Tabela 9.2 (cap9:109). A ligação área → processo de tratamento de informação não está na tabela; Média é adequada porque o ponto é explícito no enunciado mas está parcialmente tratado.

##### C1-03 · C1 · Baixa (proposta inicial: Média) — docs/rastreabilidade.md não existe; a rastreabilidade requisito → componente → evidência → secção do relatório está dispersa por quatro documentos, nenhum completo e um deles desatualizado

- **Evidência** (verificação: Confirmado):
  - `cat docs/rastreabilidade.md ; find . -iname '*rastreab*' -not -path './.git/*' ; git ls-files | grep enunciado` → ficheiro inexistente; 0 ficheiros com «rastreab» no nome; sem docs/enunciado/
  - `CLAUDE.md:42`
  - `docs/auditoria_fase8.md:210-229`
  - (+2 referências no registo da auditoria)
- **Impacto na nota:** O avaliador e o próprio grupo não têm um mapa único «requisito do enunciado → onde está no sistema → que teste o prova → que secção o explica». A matriz interna mais completa (auditoria_fase8 §6, de 31/10) marca como pendentes capítulos que já foram escritos e aprovados; a Tabela 4.11 cobre só os seis RSD e não os requisitos do enunciado.
- **Impacto na apresentação:** Numa pergunta do tipo «onde é que cumprem X?» a resposta obriga a navegar vários documentos; sem o mapa é mais difícil dividir as respostas pelos cinco membros e preparar a defesa de cada requisito.
- **Recomendação:** Criar docs/rastreabilidade.md com uma linha por requisito do PDF (8 itens desta matriz, entregáveis 1–9, áreas operacionais, metodologia das aulas, modelo do docente, entrega) e colunas: componente, ficheiros, testes (nomes das funções pytest, por exemplo test_fact_tendencia_atributo, test_vista_de_avaliacao_igual_as_metricas_python), verificação (verificar_faseN), secção do relatório, estado. Semear a partir de auditoria_fase8 §6, plano §5 e cap4 Tabela 4.11; marcar auditoria_fase8 §6 como histórica ou atualizá-la.
- **Alternativa:** Manter a matriz só no relatório, como anexo novo «Rastreabilidade com o enunciado», e apontar o CLAUDE.md §3 para esse anexo.
- **Trade-off:** O ficheiro em docs/ é mais fácil de manter até à entrega e serve a preparação da defesa; o anexo chega ao avaliador mas congela com o relatório; fazer os dois duplica manutenção, a menos que o anexo seja gerado a partir do ficheiro.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Parcial. Confirma-se que o ficheiro não existe, que auditoria_fase8.md §6 (linhas 210-230, não 210-229) marca como pendentes capítulos já aprovados e que a proposta técnica está marcada como substituída. Mas «nenhum completo» ignora o que o relatório já faz: cap1 §1.6 liga os pontos do enunciado aos capítulos, cap4:197 remete o estado e a evidência dos 32 requisitos para as Tabelas 4.2–4.5, a Tabela 4.6 liga requisitos a processos e a 4.11 liga cada RSD a código, publicação e testes. O que falta é uma matriz única enunciado → componente → teste → secção, útil para o grupo mas não exigida, daí Baixa. *Reformulação:* docs/rastreabilidade.md ainda não existe; a rastreabilidade está parcialmente no relatório (cap. 1 §1.6; cap. 4 Tabelas 4.2–4.6, 4.10 e 4.11) e a matriz de auditoria_fase8.md §6 está desatualizada O enunciado não pede este documento e o CLAUDE.md prevê criar o que faltar (linha 81). O ganho do ficheiro está em detetar lacunas face ao enunciado (como as de C1-01, C2a-01 e C2c-02) e em preparar a defesa; sobrepõe-se a A5-03.

##### C1-06 · C1 · Baixa — A checklist do CLAUDE.md §3 difere do PDF do enunciado: é mais exigente em três pontos e omite quatro requisitos do PDF; o PDF não está em docs/enunciado/ como o CLAUDE.md §1 prevê

- **Evidência** (verificação: Confirmado):
  - `CLAUDE.md:11,24-27`
  - `git ls-files | grep -i enunciado` → 0 ficheiros: docs/enunciado/ não existe no repositório
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf (fora do repositório), p. 2-4`
- **Impacto na nota:** O grupo mede-se por uma lista que não é exatamente a do enunciado: arrisca trabalho a mais num ponto (tratar os 5 V como exigência) e esquecimento noutros (modelo do docente, assunto do e-mail, justificação do caso, ligação às aulas). Não afeta o sistema.
- **Impacto na apresentação:** Nenhuma direta; indireta se a justificação do caso ou a metodologia das aulas não forem explicitadas no relatório (C1-09, C1-10).
- **Recomendação:** Propor ao grupo (sem aplicar) a revisão do §3: marcar «5 V» e «três naturezas de dados» como opções do grupo e não exigências do PDF, e acrescentar as linhas «metodologia e técnicas das aulas», «caso de aplicação proposto e justificado», «relatório no modelo do docente» e «entrega por e-mail até às 24h de 20/12 com o assunto obrigatório e o corpo exigido»; versionar o PDF em docs/enunciado/ (ou um resumo fiel, se o grupo não quiser versionar material do docente).
- **Alternativa:** Manter o §3 como está e registar as diferenças apenas em docs/rastreabilidade.md (C1-03).
- **Trade-off:** Alterar o CLAUDE.md exige aprovação e toca a fonte das regras de todas as sessões; registar só na rastreabilidade é mais leve mas mantém a divergência entre a lista que orienta o trabalho e a que o professor usará.
- **Esforço:** S · **Depende de decisão do grupo:** sim — O grupo quer que o CLAUDE.md §3 passe a espelhar o PDF (com «5 V» e «três naturezas» marcados como opções próprias) e que o PDF seja versionado em docs/enunciado/?
- **Revisão adversarial:** Não aplicável

##### C1-07 · C1, C2a, C2c · Baixa — Relatório «no modelo do docente»: o modelo ainda não está disponível no projeto; capítulos com numeração provisória, nomes dos membros e capa por preencher

*Achados fundidos neste:* C2c-06: Formato final: o modelo do docente exigido pelo enunciado não existe no repositório nem na pasta do TP; a versão provisória tem 176 páginas com formataç; C2a-09: Capítulo 3 aprovado com um marcador por preencher na tabela de intervenientes («[nomes dos membros a inserir]»)

- **Evidência** (verificação: Confirmado):
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf (fora do repositório), p. 3 §3`
  - `docs/auditoria_fase8.md:232`
  - `docs/relatorio/cap3_planeamento.md:3,36,121`
  - (+5 referências no registo da auditoria)
- **Impacto na nota:** Não é um defeito do repositório: a estrutura adotada segue os nove pontos do enunciado e está preparada para reordenação. O risco é de calendário: uma reformatação tardia na semana final, com regeneração do PDF/DOCX por uma cadeia de montagem com dependências não declaradas (inventário A2-03).
- **Impacto na apresentação:** Nenhuma.
- **Recomendação:** Pedir já o modelo ao docente (se não foi distribuído na discussão de 27/10) e reservar um bloco no plano (semana de 7–13/12) para a migração de formato; preencher desde já os nomes dos membros (cap3:36) e os campos da capa.
- **Alternativa:** Entregar na estrutura do enunciado se o modelo não existir, com uma nota na introdução a explicar a correspondência com os nove pontos.
- **Trade-off:** Pedir cedo custa um e-mail; esperar arrisca a semana final, em que o código já deve estar congelado.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### C1-09 · C1 · Baixa — «Caso de aplicação proposto e justificado»: a comparação de alternativas de dataset só está em docs/registo_progresso.md; o cap. 1 não a apresenta e descreve a Nuna Lie como caso de estudo real, não como «empresa a idealizar»

- **Evidência** (verificação: Confirmado):
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf (fora do repositório), p. 2`
  - `docs/registo_progresso.md:27-30`
  - `docs/relatorio/cap1_introducao.md:19`
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** O enunciado pede a justificação do caso no relatório; o grupo tem-na (quatro alternativas avaliadas, critérios claros) mas não a mostra. A renomeação para ZAZA (decisão já tomada; inventário A5-01/A6-02) é a ocasião natural para alinhar o cap. 1 com a expressão «empresa a idealizar» do enunciado.
- **Impacto na apresentação:** «Porquê este caso e estes dados?» — a resposta existe em documentação interna que o avaliador não lê.
- **Recomendação:** Na reescrita do cap. 1.2 para a ZAZA, acrescentar um parágrafo com as alternativas avaliadas (REES46, Olist, H&M, M5) e os critérios de escolha (retalho especializado, vendas + reposições + descontos + talões + fonte de pesquisa online, período sem COVID, dados reais, acesso oficial), mais um glossário de três linhas: ZAZA = empresa idealizada; Nuna Lie = retalhista de onde provêm os dados; Visuelle 2.0 = dataset (Skenderi et al., 2022).
- **Alternativa:** Nota de rodapé no cap. 1 a remeter para o registo de progresso.
- **Trade-off:** O parágrafo custa minutos e é lido pelo avaliador; a remissão para documentos internos não chega ao avaliador.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### C1-10 · C1 · Baixa — «Seguir a metodologia e as técnicas das aulas»: o repositório cita PL01–PL04 em vários sítios, mas a tabela «aula → onde entra no sistema» ficou no plano e não no relatório; pgAdmin 4, ferramenta das aulas, não está na stack

- **Evidência** (verificação: Provável):
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf (fora do repositório), p. 3`
  - `docs/plano_implementacao.md:278-286`
  - `docs/relatorio/cap6_integracao.md:21 e cap8_construcao_validacao.md:52`
  - (+2 referências no registo da auditoria)
- **Impacto na nota:** A ligação às aulas existe (STM, validações, BPMN, watermark no destino, lookup, quarentena) mas está implícita no relatório e explícita só num documento de plano. Marcado como Provável porque os materiais das aulas não estavam disponíveis a esta auditoria. Das técnicas das aulas, streaming (MQTT) e CDC por auditoria não foram usados, por decisão documentada (D6).
- **Impacto na apresentação:** «Que técnicas das aulas aplicaram e onde?» — resposta dispersa; a ausência do pgAdmin pode ser notada se o professor quiser inspecionar as bases ao vivo com a ferramenta que conhece.
- **Recomendação:** Mover a tabela do plano §4 para o cap. 3.2 ou 8.2, com uma coluna «ficheiro/teste» e as técnicas das aulas não usadas e porquê (streaming/MQTT e CDC por auditoria: D6, cap. 6 §6.2); acrescentar um serviço pgAdmin opcional no Compose para administração e demonstração, como já sugerido no inventário (A3-09, A6-08).
- **Alternativa:** Só a tabela no relatório; na demonstração, inspecionar as bases com psql ou com o próprio Metabase.
- **Trade-off:** O pgAdmin é mais um contentor (memória) e uma porta, mas é a ferramenta que o professor usa nas aulas; a tabela custa minutos e dá resposta direta à frase do PDF.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H4
- **Revisão adversarial:** Não aplicável

##### C1-08 · C1 · Sugestão — Métricas de previsão: sMAPE e RMSE ausentes (listadas no CLAUDE.md §7, não exigidas pelo enunciado); o MAE é calculado na escala logarítmica, o que exige explicação na defesa

- **Evidência** (verificação: Confirmado):
  - `grep -rn -i -E '\bsMAPE\b|\bRMSE\b' src/ docs/relatorio/cap*.md` → 0 ocorrências em código e capítulos
  - `consulta_ro.py dw -q "SELECT column_name FROM information_schema.columns WHERE table_schema='dw' AND table_name='vw_avaliacao_modelo'"` → mae, mase, wape, vies, spearman, prec_top10 (sem smape nem rmse)
  - `CLAUDE.md:123`
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** Nula face ao enunciado («métricas apropriadas» está cumprido com MAE, MASE, WAPE, viés, Spearman, top-10 % e IC); é apenas uma divergência entre o CLAUDE.md §7 (arquitetura de referência) e o implementado. A hipótese 2 do brief fica refutada em dois de três pontos (origem móvel e MASE existem).
- **Impacto na apresentação:** «Porquê MAE em log e não RMSE ou sMAPE?» — o cap9:69 responde em parte; convém ter a resposta curta preparada.
- **Recomendação:** Ou acrescentar sMAPE e RMSE à vista dw.vw_avaliacao_modelo e à Tabela 7.12 (SQL simples; o teste test_vista_de_avaliacao_igual_as_metricas_python já compara vista e Python e teria de ser estendido), ou atualizar o CLAUDE.md §7 para o conjunto implementado, com a justificação (MAE em log aproxima erro relativo; WAPE e viés cobrem a escala original).
- **Alternativa:** Não fazer nada e preparar só a resposta oral.
- **Trade-off:** Acrescentar métricas custa horas e obriga a regenerar tabelas e dashboards; atualizar o §7 custa minutos; não fazer nada deixa uma incoerência entre regras e sistema.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H2
- **Revisão adversarial:** Não aplicável

#### C2a · Conformidade — entregáveis 1–4

**Pontos fortes**

- Números dos capítulos 1–4 e do Anexo B reconciliados com as bases: 30+ valores iguais, incluindo as métricas dos modelos e dos alertas *(Confirmado)* — `consulta_ro.py origem -q "SELECT 'compra_cliente', count(*) FROM origem.compra_cliente UNION ALL ... cliente, venda_semanal_relatorio, desconto_semanal, lancamento_produto_loja, reposicao, produto, loja"`; `consulta_ro.py dw -q "SELECT 'dw.fact_compra', count(*) FROM dw.fact_compra UNION ALL ... raw.compra_cliente, fact_relatorio_vendas, fact_reposicao, raw.reposicao, dim_produto, dim_loja, dim_atributo, fact_interesse_pesquisa, dim_data, dim_modelo, fact_tendencia_atributo, fact_previsao, ml.avaliacao_deteccao, ml.comparacao_atributo, ml.sensibilidade_par_ativo"`; `consulta_ro.py dw -q "SELECT variante, modelo_codigo, avg(wape), avg(prec_top10), avg(spearman) FROM ml.avaliacao_deteccao GROUP BY 1,2"`
- Distinção sistemática entre protótipo e produção, entre implementado e proposto e entre ganho medido, descrito e hipotético *(Confirmado)* — `docs/relatorio/cap2_viabilidade.md:7-9`; `docs/relatorio/cap2_viabilidade.md:188-190`; `docs/relatorio/cap4_requisitos.md:38`
- Requisitos com estado e evidência rastreáveis até ao código e aos testes, e as evidências citadas existem e dizem o que o capítulo afirma *(Confirmado)* — `docs/relatorio/cap4_requisitos.md:94`; `src/bootstrap/configurar_metabase.py:53`; `consulta_ro.py dw -q "SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='dw' AND c.relkind IN ('r','v') AND has_table_privilege('metabase_leitura', c.oid, 'SELECT')" + contagem por esquema`
- Perfis de utilização caracterizados e associados aos processos e aos RSD em matrizes; áreas operacionais com as quatro dimensões pedidas pelo enunciado (hipótese H7 refutada nesta parte) *(Confirmado)* — `docs/relatorio/cap4_requisitos.md:145-155`; `docs/relatorio/cap4_requisitos.md:184-187`
- Caracterização global do sistema (serviços, portas, versões, camadas) coincide com a configuração real e com as fontes Mermaid das figuras *(Confirmado)* — `docs/relatorio/cap3_planeamento.md:137-141`; `docker/docker-compose.yml:16-17,26,37-38,47,58-59,66,78`; `consulta_ro.py metabase_app -q "SELECT d.name, count(dc.id) FROM report_dashboard d LEFT JOIN report_dashboardcard dc ON dc.dashboard_id=d.id GROUP BY d.name" e "SELECT count(*) FROM report_card WHERE NOT archived"`
- Declaração explícita e completa da utilização de IA generativa e do papel do grupo, com remissões coerentes *(Confirmado)* — `docs/relatorio/cap3_planeamento.md:65-69`; `docs/relatorio/revisao_coerencia_faseA.md:33`
- Viabilidade legal tratada com rigor (pseudonimização vs anonimização, artigos do RGPD, controlos implementados vs propostos), com os controlos técnicos confirmados nas bases *(Confirmado)* — `docs/relatorio/cap2_viabilidade.md:138-143`; `consulta_ro.py dw -q "SELECT table_schema, count(*) FILTER (WHERE has_table_privilege('metabase_leitura', ..., 'SELECT')), count(*) FILTER (WHERE has_table_privilege(..., 'INSERT, UPDATE, DELETE')) FROM information_schema.tables WHERE table_schema IN ('raw','stg','dw','ml','ctl') GROUP BY 1"`
- Escrita em português europeu sem brasileirismos detetados nos sete ficheiros analisados; apenas duas ocorrências de «garantir» em cerca de 1 100 linhas *(Confirmado)* — `grep -n -i -o -w -E 'contato|controle|seção|recepção|registro|aspecto|detecção|equipe|usuário|arquivo|você|tela|acessar|gerenci|deletar|cadastr|aplicativo|planilha|mídia|banco de dados|fato|fatos|ótimo|econômic|fenômeno|anônim|eletrônic|acadêmic|time|a gente|mouse' docs/relatorio/cap1_introducao.md cap2_viabilidade.md cap3_planeamento.md cap4_requisitos.md indice_proposto.md anexos/B_mapeamentos_fonte_destino.md anexos/D_diagramas_bpmn.md`; `grep -n -i -E 'garant|assegur' (mesmos 7 ficheiros)`

##### C2a-01 · C2a · Alta — Entregável 4: não existe um plano de levantamento de requisitos (nem para o sistema geral nem por processo); o capítulo 4 descreve, a posteriori, o método seguido e admite que RO/RC/RM foram formalizados depois da implementação

- **Evidência** (verificação: Confirmado):
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf, p. 2, ponto 4` — «4. Elaboração de um plano para a realização do levantamento de requisitos para o sistema geral, bem como para cada um dos processos manipulação de dados anteriormente ref»
  - `docs/relatorio/cap4_requisitos.md:15-26` — «## 4.1 Método de levantamento ### Fontes do levantamento **Não houve entrevistas nem contacto com a Nuna Lie.** Os requisitos foram levantados por **análise documental e »
  - `docs/relatorio/cap4_requisitos.md:35-38` — «| RO, RC e RM | **formalizados na redação deste capítulo** (31/10/2026), a partir das regras e decisões já implementadas | este capítulo | [...] Os RO, RC e RM descrevem,»
  - `docs/relatorio/cap4_requisitos.md:127-129` — «## 4.5 Requisitos por processo O enunciado pede requisitos para cada processo de manipulação de dados. A Tabela 4.6 agrupa os requisitos pelos processos apresentados no C» → a secção lista requisitos por processo; não há plano de levantamento por processo (técnicas, perfis a envolver, artefactos, validação)
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** O ponto 4 do enunciado tem duas metades; a primeira (plano de levantamento, geral e por processo) não tem artefacto correspondente. Num rubrica por entregável, o 4 fica com crédito parcial apesar de a segunda metade (perfis e associação a processos) estar muito bem resolvida.
- **Impacto na apresentação:** Pergunta provável: «Qual foi o vosso plano de levantamento de requisitos e como o aplicariam a cada processo (angariação, integração, transformação, análise, visualização)?» Hoje a resposta honesta é «não houve plano: fizemos análise documental e formalizámos os RO/RC/RM depois de implementar», o que o próprio capítulo já escreve.
- **Recomendação:** Acrescentar ao cap. 4 uma secção «4.1 Plano de levantamento de requisitos» prospetiva para a ZAZA (empresa idealizada): para o sistema geral e para cada um dos cinco processos, indicar fontes de requisitos, técnica (entrevista a cada perfil da Tabela 4.1, workshop com gestão de categoria e planeamento, análise documental dos sistemas-fonte, prototipagem dos dashboards com validação pelos utilizadores), artefactos de saída (dossier de requisitos: RSD/RO/RC/RM com MoSCoW, já existentes) e critério de validação; a seguir, manter a secção atual renomeada «Método efetivamente seguido», que explica o que foi possível fazer sem acesso à empresa e como o plano se concretizaria em produção.
- **Alternativa:** Manter o capítulo como está e preparar apenas uma resposta oral com o plano que se seguiria em produção.
- **Trade-off:** A alternativa poupa 1–2 dias de escrita, mas deixa um sub-ponto explícito do enunciado sem artefacto no relatório, que é o que é avaliado; a recomendação acrescenta 2–3 páginas e obriga a distinguir com clareza o plano (prospetivo) do método seguido (retrospetivo), para não parecer que se inventaram entrevistas.
- **Esforço:** M · **Depende de decisão do grupo:** sim — O grupo escreve um plano de levantamento prospetivo para a ZAZA (geral e por processo, com técnicas, perfis envolvidos, artefactos e validação), mantendo separada a descrição do método efetivamente seguido? (sim/não)
- **Hipóteses relacionadas:** H7
- **Revisão adversarial:** Confirmado. O ponto 4 do enunciado pede um plano de levantamento para o sistema geral e para cada processo de manipulação de dados; o cap. 4 apresenta só o método seguido (análise documental, §4.1) e requisitos agrupados por processo (Tabela 4.6), e admite que RO/RC/RM foram formalizados depois da implementação. Nenhum outro capítulo ou anexo tem plano de levantamento nem «dossier» (só cap1:119 e cap4 referem «levantamento»); o índice aprovado a 31/10 trocou as «entrevistas simuladas» por análise documental, o que explica a ausência mas não supre o plano. Não chega a Crítica porque a segunda metade do ponto 4 (perfis ↔ processos, §4.2 e §4.6) está tratada.

##### C2a-06 · C2a · Baixa — Entregável 3: o plano para o trabalho restante até 20/12 não tem datas, os prazos por fase citados na Tabela 3.3 só existem na folha de cálculo, e o histórico Git (um único commit de 01/11/2026) não permite auditar o cronograma declarado

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap3_planeamento.md:117-125`
  - `docs/relatorio/cap3_planeamento.md:89`
  - `docs/plano_implementacao.md:119` → o plano em Markdown não tem os prazos por fase (05/11, 10/11, 19/11, 22/11, 02/12, 09/12, 14/12) da Tabela 3.3; esses só estão no .xlsx (não aberto ne
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** O entregável 3 pede um plano de execução; o plano das fases existe e foi executado, mas o período que resta (seis semanas, incluindo a renomeação, as correções da auditoria e a formatação) não tem calendário no relatório. Um avaliador que abra o repositório vê tudo num só commit e não consegue confirmar o cronograma.
- **Impacto na apresentação:** Pergunta possível: «Como planearam as últimas seis semanas? O que fizeram entre 1/11 e 20/12?» Sem datas no cap. 3 e sem histórico Git, a resposta depende da memória do grupo.
- **Recomendação:** Acrescentar ao cap. 3 (§3.3) uma tabela com as tarefas da Fase 8 e as datas-alvo (renomeação ZAZA, correções da auditoria, plano de levantamento, 5 V, bibliografia, anexos, montagem, código congelado, relatório final, envio) e copiar os prazos por fase da folha de cálculo para docs/plano_implementacao.md; a partir de agora, fazer commits pequenos e datados para que o histórico suporte o cronograma.
- **Alternativa:** Manter a folha de cálculo como única fonte do cronograma e referir no cap. 3 que o histórico está em docs/registo_progresso.md.
- **Trade-off:** A alternativa evita duplicar informação, mas mantém o cronograma num ficheiro binário fora do relatório e sem rasto no Git; a recomendação custa uma hora e dá ao júri um plano legível no próprio relatório.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### C2b · Conformidade — entregáveis 5–7

**Pontos fortes**

- Os números do capítulo 7 reproduzem-se exatamente na base da auditoria (indicadores, alertas, cortes, ganhos e intervalos) *(Confirmado)* — `consulta_ro.py dw: SELECT a.tipo, count(*), count(*) FILTER (WHERE cobertura_suficiente), count(*) FILTER (WHERE alerta='queda_anomala'), count(*) FILTER (WHERE alerta='subida_anomala') FROM dw.fact_tendencia_atributo ... GROUP BY tipo`; `consulta_ro.py dw: alertas do P_M2_TALOES com percentil 90 do valor real por corte`; `consulta_ro.py dw: SELECT ... FROM ml.comparacao_atributo WHERE periodo='2019' AND modelo_codigo IN ('A_MOMENTUM','A_B0_PURO')`
- Métricas publicadas em SQL (dw.vw_avaliacao_modelo) iguais ao Python, com teste automático e verificação de fase *(Confirmado)* — `tests/test_fase6_previsao.py:215-225`; `scratchpad/evidencias/p9-verificar-fase6.out:126-128`
- Prevenção de fuga de informação como regra de desenho verificável (restrição CHECK, testes de perturbação, seleção de termos só com dados anteriores a 2019) *(Confirmado)* — `database/dw/09_ml.sql:50-52`; `src/analise/previsao.py:65-69`; `docs/relatorio/cap7_visualizacao_analise.md:234-244`
- Métricas de tendência normalizadas pelo sortido (intensidade por par ativo) com análise de sensibilidade da definição (hipótese H5 tratada) *(Confirmado)* — `src/analise/painel.py:25-26`; `scratchpad/evidencias/p7-analise-todas.out:14-23`
- Dashboards como código com menor privilégio comprovado: 14 objetos do esquema dw com SELECT, nenhum noutros esquemas; 43 cartões executam com dados *(Confirmado)* — `consulta_ro.py dw: SELECT n.nspname, count(*) FILTER (WHERE has_table_privilege('metabase_leitura', c.oid, 'SELECT')), count(*) FROM pg_class c JOIN pg_namespace n ... WHERE n.nspname IN ('dw','ml','ctl','raw','stg')`; `scratchpad/evidencias/m4-provisionar.out:4-9,54`; `tests/test_fase7_metabase.py:153-161`
- Honestidade metodológica: origens de 2019 declaradas como não independentes, Google Trends reportado como resultado negativo, duas precisões distinguidas e limitações listadas *(Confirmado)* — `docs/relatorio/cap7_visualizacao_analise.md:14-17`; `docs/relatorio/cap7_visualizacao_analise.md:285-295`
- Anexos A, B e C coerentes com as bases: dicionário com 228 colunas descritas e 0 não documentadas; quarentena 3 618 problemas; tabelas ml com 40/126 linhas *(Confirmado)* — `docs/relatorio/anexos/A_dicionario_dados.md:494`; `scratchpad/evidencias/reconciliacao-fase8.md:24-30`; `consulta_ro.py dw: SELECT esquema, tabelas, vistas, pg_size_pretty(sum(pg_total_relation_size)) ... GROUP BY esquema`
- Os números da análise exploratória citados no cap7 e no dashboard 4 são rastreáveis a CSV versionados (médias dos 4 cortes) *(Confirmado)* — `notebooks/analise_exploratoria/resultados/teste2a_resultados_14dias_alvo_taloes.csv:2-21`

##### C2b-01 · C1, C2a, C2b · Média (proposta inicial: Alta) — Entregável 5: todas as fontes são estruturadas e um único tipo de tecnologia (PostgreSQL) serve origem, DW e metadados; a diversidade estrutural que o enunciado enquadra como desafio central fica assumida como limitação, sem desenho nem alternativas

*Achados fundidos neste:* C1-02: Fontes heterogéneas: o mínimo do enunciado está cumprido (vendas + Google Trends = «dados de pesquisa online»), mas todas as fontes são CSV estruturados ; C2a-03: Entregável 1: todas as fontes integradas são estruturadas; a heterogeneidade é argumentada por origem, canal, grão e semântica — cumpre o mínimo literal

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap5_sistemas_de_dados.md:40,59` — «Todos os ficheiros são **estruturados**. A heterogeneidade não está no formato, mas em quatro outras dimensões, que condicionam o modelo: ... Não existem fontes semiestru»
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf, p. 2 e ponto 5 (p. 3)` — «a diversidade estrutural desses dados – estruturados, semiestruturados e não estruturados – levanta grandes desafios ... Definição e caracterização dos diferentes tipos d» → mínimo explícito («pelo menos uma fonte adicional de natureza distinta, como dados de pesquisa online») cumprido pelo Google Trends
  - `docs/decisoes.md:12` — «| D3 | Dois serviços PostgreSQL 16 (origem e DW), Python para ETL e análise, Metabase para dashboards | Componentes mínimos; sem MongoDB, Spark, Kafka nem orquestradores »
  - `docs/relatorio/cap9_analise_critica.md:55` — «| **Só dados estruturados** | imagens e dados não estruturados ficaram fora (D9); a meteorologia foi testada na análise exploratória sem ganho (D10) |»
  - (+6 referências no registo da auditoria)
- **Impacto na nota:** O entregável 5 pede «diferentes tipos de sistemas de dados»; o relatório caracteriza bem OLTP simulado, DW em camadas e BI, mas tudo relacional e sobre fontes estruturadas; os itens 1–2 da checklist do grupo (CLAUDE.md §3) ficam parciais. Não é Crítica porque o mínimo do enunciado está cumprido e o cap9 discute a limitação.
- **Impacto na apresentação:** Perguntas prováveis sem resposta preparada: «onde está a variedade/o big data?», «porque só PostgreSQL e não um armazenamento para JSON/texto?», «como acolheriam opiniões de clientes ou redes sociais?». Hoje a resposta é «não temos».
- **Recomendação:** Decisão do grupo entre duas vias. (A) Implementar uma fonte semiestruturada pequena e documentada — por exemplo Amazon Reviews 2023 (categoria de moda) filtrada a 2016–2019 antes de carregar, aterragem em JSONL em data/landing/, armazenamento em JSONB no DW ou num serviço NoSQL do Compose, ligação por atributo (categoria/cor/tecido) registada como pressuposto (CLAUDE.md §6) e um indicador descritivo no dashboard 5. (B) Não implementar, mas acrescentar ao cap5 uma secção «Sistemas de dados para fontes semiestruturadas e não estruturadas: desenho proposto e razão de não implementação», com diagrama Mermaid, critérios (volume real de 1,8 GB, cap2:46; prazo; ausência de fonte oficial) e o que mudaria no ETL e na segurança; registar a decisão como ADR.
- **Alternativa:** Via B (só desenho e justificação) em vez de via A (implementação).
- **Trade-off:** A via A dá evidência concreta de variedade e de um segundo tipo de sistema, mas custa L, depende de dados externos e de uma ligação por atributo frágil, e pode degradar a qualidade do que já existe; a via B custa S/M, mantém a coerência e a honestidade do relatório e prepara a resposta oral, mas um professor exigente pode considerar insuficiente para o entregável 5.
- **Esforço:** L · **Depende de decisão do grupo:** sim — O grupo implementa até 13/12 uma fonte semiestruturada (reviews em JSONL/JSONB, ligada por atributo) ou mantém só fontes estruturadas e defende a opção com uma secção de desenho e um ADR no cap5?
- **Hipóteses relacionadas:** H4, H6, H8, H9
- **Revisão adversarial:** Parcial. Os excertos confirmam-se (cap5:40 e :59, D3, D9, D10, cap9:55 e :148-149). Mas «sem desenho nem alternativas» é exagerado na parte das alternativas: a D3 exclui de propósito bases não relacionais e processamento distribuído (repetido em cap8:68), D9/D10 registam as exclusões e o cap. 9 lista imagens e outra fonte externa como melhorias. O ponto 5 pede tipos de sistemas de dados, não tecnologias distintas, e o próprio achado reconhece que o mínimo está cumprido; o que fica fraco é a resposta à diversidade estrutural (sobrepõe-se à «variedade» de C1-01), o que justifica Média e não Alta. *Reformulação:* Fontes e sistemas de dados: todas as fontes são CSV estruturados do Visuelle 2.0 e toda a persistência é PostgreSQL; a exclusão de fontes semiestruturadas e não estruturadas está decidida (D3, D9, D10) mas sem desenho de como a arquitetura as acolheria O mínimo do enunciado está cumprido com um exemplo que o próprio enunciado dá («dados de pesquisa online») e o cap. 5 caracteriza tipos distintos de sistemas de dados (origem operacional simulada, DW em camadas, modelo dimensional). Faltam a razão para excluir opiniões de clientes ou comentários (a D10 só justifica a meteorologia) e um desenho, mesmo não implementado, para dados semiestruturados e não estruturados.

##### C2b-02 · C2b · Média — Os capítulos 5 e 6 não referenciam os requisitos (RSD/RO/RC/RM) que justificam cada sistema e mecanismo, embora os entregáveis 5 e 6 estejam definidos «de acordo com os requisitos» do dossier

- **Evidência** (verificação: Confirmado):
  - `grep -n -o -E '(RSD|RM|RI|RQ|RO|RC)[0-9]+|requisito|perfil|dossier' docs/relatorio/cap5_sistemas_de_dados.md docs/relatorio/cap6_integracao.md docs/relatorio/cap7_visualizacao_analise.md` → cap5: 1 ocorrência («perfis», linha 20); cap6: 0; cap7: só RSD1–RSD6 na Tabela 7.18 (linhas 365-376)
  - `docs/relatorio/cap4_requisitos.md:131-139` — «| Integração | RO1, RO2, RO3, RC4, RC5 | carga incremental, repetível e retomável; origem só lida pelo ETL; execuções registadas | | Transformação | RC1, RC7, RM2 | regra» → a ligação requisito → processo existe no cap4, mas o leitor do cap6 não a vê
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf, p. 3, pontos 5 e 6` — «5. ... processos de visualização e análise identificados e caracterizados no dossier de requisitos do sistema. 6. ... povoamento dos diversos sistemas de dados identifica»
- **Impacto na nota:** Rastreabilidade só num sentido (cap4 → evidência); o avaliador que lê os caps 5–6 isoladamente não consegue confirmar que cada escolha responde a um requisito, e o ficheiro docs/rastreabilidade.md pedido pelo CLAUDE.md §3 não existe (ver A5-03/A6-11).
- **Impacto na apresentação:** Pergunta «que requisito justifica a quarentena / a atomicidade por fonte / a separação talões-relatório?» obriga a saltar para o cap4; na defesa, cada membro deveria conseguir ligar mecanismo → requisito sem procurar.
- **Recomendação:** Acrescentar uma coluna «Requisito» às Tabelas 5.7, 6.1, 6.10 e 6.13 e referências inline (ex.: 5.3 → RO3; 5.6 privacidade → RC8; 5.7 separação → RC7; 5.4 ml/dw → RSD4/RM6; 6.2 → RO1; 6.4 → RC1; 6.5 → RC3; 6.7 → RO2/RC5; 6.8 → RC4) e criar docs/rastreabilidade.md (requisito → componente → evidência/teste → secção).
- **Alternativa:** Só uma tabela «requisitos cobertos» no fim de cada capítulo, sem referências inline.
- **Trade-off:** As referências inline tornam a leitura do júri imediata mas exigem rever cada secção; a tabela final é mais rápida de produzir mas mantém a leitura em dois saltos.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H7
- **Revisão adversarial:** Confirmado. A pesquisa confirma: cap5 só tem «perfis» (linha 20), cap6 não tem nenhum identificador de requisito nem remissão para o Capítulo 4 ou as suas tabelas, e cap7 só refere RSD1–RSD6 na Tabela 7.18. A ligação requisito → processo existe na Tabela 4.6 (cap4:131-139) e as escolhas dos caps 5–6 são justificadas por decisões D/I (por exemplo cap5:291), mas os pontos 5 e 6 do enunciado pedem sistemas definidos a partir do dossier de requisitos. Combinada com a formalização tardia dos RO/RC/RM (C2a-01), a falta de remissões reforça a leitura de requisitos a posteriori; Média é adequada e a correção é de esforço S.

##### C2b-03 · C2b, C2c · Média (proposta inicial: Alta) — Alternativas rejeitadas não explicitadas nas decisões dos capítulos 5–7 (ETL vs ELT, estrela vs outras modelações, PostgreSQL vs NoSQL, HistGradientBoosting e Holt-Winters vs SARIMA/Prophet/LightGBM, Metabase vs outras ferramentas); o cap8 admite que não houve comparação formal

*Achados fundidos neste:* C2c-03: Entregável 8: a justificação das ferramentas não apresenta alternativas nem critérios de comparação — o cap. 8 admite «Não foi feita uma comparação form

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap8_construcao_validacao.md:52` — «As ferramentas foram escolhidas na decisão D3, antes da implementação, com dois critérios: usar os componentes mínimos necessários e manter continuidade com as aulas prát»
  - `grep -n -i -E 'arima|prophet|lightgbm|xgboost|antecedência' docs/relatorio/cap7_visualizacao_analise.md docs/relatorio/cap9_analise_critica.md docs/relatorio/cap8_construcao_validacao.md docs/decisoes.md docs/proposta_tecnica.md` → 0 ocorrências
  - `docs/relatorio/cap5_sistemas_de_dados.md:271` — «A alternativa, dois factos de previsão, foi rejeitada. Ambos registam o mesmo processo (comparar previsto com observado), e as métricas são calculadas pela mesma vista, `» → única alternativa explícita do cap5; no cap6 só a Tabela 6.4 (CDC) e I32 (atomicidade por fonte); no cap7 só a inicialização do ETS (Tabela 7.14)
  - `TP/CLAUDE.md:71-72` — «- opções consideradas: pelo menos 2 + "não fazer", com prós e contras; - decisão e o trade-off que a decidiu;»
  - (+3 referências no registo da auditoria)
- **Impacto na nota:** O que mais pesa é a explicação de cada decisão; sem alternativas, as justificações dos caps 5–7 lêem-se como descrição do que foi feito, não como escolha fundamentada. Sobrepõe-se a A5-03/A6-03 (formato ADR) mas aqui o problema é o conteúdo dos capítulos.
- **Impacto na apresentação:** Perguntas prováveis: «porquê transformar em pandas e não em SQL no DW (ELT)?», «porquê HistGradientBoosting?», «porquê Holt-Winters e não SARIMA?», «porquê Metabase e não pgAdmin/Superset/Power BI?», «porquê estrela com outrigger e não Data Vault?». Nenhuma tem resposta escrita.
- **Recomendação:** Para as 8–10 decisões estruturais dos caps 5–7 (origem simulada em PostgreSQL; cinco camadas; estrela com outrigger; ETL em Python vs ELT; carga incremental simulada; quarentena com identidade estável; HistGradientBoosting para D+14; conjunto de modelos por atributo e alvo em log da intensidade; Metabase; dashboards como código) escrever ADR retroativos no formato do CLAUDE.md §4.3 e resumir numa tabela «decisão | alternativas | porquê» no fim de cada capítulo.
- **Alternativa:** Só uma subsecção «Alternativas consideradas» por capítulo (3–5 parágrafos), sem ADR individuais.
- **Trade-off:** Os ADR cumprem o CLAUDE.md e preparam as perguntas do júri, mas custam M e exigem reconstruir raciocínios de outubro; a subsecção custa S e resolve a leitura do relatório, mas não deixa registo por decisão nem «como explicar ao professor».
- **Esforço:** M · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H2, H3, H4, H8
- **Revisão adversarial:** Parcial. O núcleo confirma-se: cap8:52 admite que não houve comparação formal e não há qualquer menção a ARIMA/SARIMA, Prophet, LightGBM ou XGBoost em cap7–cap9, decisoes.md ou proposta_tecnica.md. Mas o achado generaliza demais: o cap. 7 avalia vários modelos contra o sazonal ingénuo e o ingénuo da categoria (cap7:119-127, 175-216), e há alternativas explícitas em cap5:174, 178 e 271, cap6:115 (Tabela 6.4) e cap7:292. A subida de Média para Alta apoia-se só no peso que o grupo dá à explicação, sem bloqueio de requisito (o ponto 8 pede justificação, e ela existe), pelo que se mantém Média. *Reformulação:* Alternativas rejeitadas raramente explicitadas nas decisões de arquitetura (ETL vs ELT, modelação dimensional, PostgreSQL vs não relacional, Metabase vs outras ferramentas); o cap. 8 admite que não houve comparação formal das ferramentas A justificação das ferramentas pedida no ponto 8 existe (Tabela 8.2, com o critério de continuidade com as aulas, que o enunciado manda seguir) e o cap. 7 compara empiricamente um conjunto de modelos com referências ingénuas (comparação emparelhada com IC por bootstrap). Faltam as opções rejeitadas nas escolhas de arquitetura e a razão de não usar SARIMA, Prophet ou LightGBM.
- *Nota de fusão:* Severidade proposta na fusão: Alta (era Média), porque o brief e o CLAUDE.md dão o maior peso à explicação das decisões; a verificação adversarial decide.

##### C2b-04 · C2b · Baixa (proposta inicial: Média) — Entregável 7: o alvo previsto por atributo é o logaritmo da intensidade por par ativo, mas o relatório não explica como o perfil de planeamento (RSD3) o converte em quantidades a repor nem porque não há previsão em unidades por categoria

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap7_visualizacao_analise.md:143-149`
  - `docs/relatorio/cap4_requisitos.md:56`
  - `grep -n -i -E 'intensidade|quantidade|repor|reposi|contexto real' docs/relatorio/cap9_analise_critica.md` → linhas 61, 67, 69 e 118 discutem horizonte útil, escala do erro e ausência de avaliação com decisões reais; nenhuma explica a passagem intensidade → u
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** A «análise crítica ... potencial aplicação num contexto real» pedida pelo enunciado fica incompleta para a previsão por atributo; a justificação do alvo (separar procura do sortido) está no §7.1 para indicadores, mas não é retomada para a previsão.
- **Impacto na apresentação:** Pergunta provável: «o planeador recebe uma intensidade prevista de 0,42 por par; quantas unidades repõe?». Sem exemplo numérico, a resposta tem de ser improvisada.
- **Recomendação:** Acrescentar ao §7.3 (ou §7.8) um parágrafo com exemplo: unidades esperadas na semana-alvo ≈ exp(ŷ) − 0,05 × pares ativos planeados para essa semana, explicando que o sortido é decisão exógena e que por isso se prevê a intensidade; indicar no dashboard 3 a leitura operacional.
- **Alternativa:** Acrescentar um modelo de referência em unidades por categoria (sazonal ingénuo em unidades) e reportá-lo ao lado, para mostrar a diferença entre prever procura e prever vendas.
- **Trade-off:** O parágrafo com exemplo custa S e resolve a explicação; o modelo em unidades acrescenta evidência mas mais tabelas, mais linhas em fact_previsao e risco de confundir níveis (C3).
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H5
- **Revisão adversarial:** Parcial. Confirma-se o alvo log(intensidade + 0,05) (cap7:145) e a falta, no relatório, de um exemplo de conversão em quantidades. Mas «nem porque não há previsão em unidades por categoria» é refutado por cap7:37-39 (somar talões misturaria procura e tamanho do sortido), o alvo da previsão é o próprio indicador do §7.1 e o modelo por produto prevê unidades (cap7:93); além disso o RSD3 é «Comparar previsões com valores observados» (cap4:72), não converter em reposições. O cap9:118 já assume que o protótipo não foi avaliado com decisões reais de reposição; a lacuna resume-se a um parágrafo explicativo, daí Baixa. *Reformulação:* Entregável 7: falta um exemplo de leitura operacional da previsão por atributo (log da intensidade por par ativo) para o perfil de planeamento; a regra de conversão em unidades da proposta técnica não passou para o relatório O cap. 7 justifica a intensidade (separar procura e sortido) e tem previsão em unidades por produto, de D+14 a D+83; o RSD3 pede comparar previsto com observado, não quantidades a repor. Basta um parágrafo com exemplo que retome a regra e o pressuposto de proposta_tecnica.md:297 (pares ativos conhecidos à data; talões só de fidelizados).

##### C2b-05 · C2b · Baixa — Afirmação incorreta no cap7:186 sobre a cobertura do ETS: nas cores aplica-se a 96% das linhas, não a «cerca de metade»

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap7_visualizacao_analise.md:186`
  - `consulta_ro.py dw: SELECT tipo, horizonte, max(n) FILTER (WHERE modelo_codigo='A_ETS'), max(n) FILTER (WHERE modelo_codigo='A_B0_PURO') FROM ml.comparacao_atributo WHERE periodo='2019' GROUP BY 1,2` → categoria 476/889 = 53,5%; cor 450/468 = 96,2%; tecido 277/933 = 29,7% (h=1; h=4 e h=8 idênticos)
  - `docs/relatorio/anexos/G_resultados_completos.md:100,103`
- **Impacto na nota:** Erro factual pequeno num capítulo que, de resto, bate certo com os dados; contradiz o próprio Anexo G.
- **Impacto na apresentação:** Um leitor atento do Anexo G pode apontar a contradição; a frase também sustenta a leitura «o ETS só cobre parte dos termos», que para as cores não é verdade.
- **Recomendação:** Corrigir para «em cerca de metade das linhas de categoria (53%), em quase todas as de cor (96%) e em 30% das de tecido», e acrescentar a percentagem ao rodapé da Tabela 7.9.
- **Alternativa:** Remover a frase quantitativa e remeter para o Anexo G.
- **Trade-off:** Corrigir custa minutos e mantém a informação; remover empobrece a explicação do porquê da comparação emparelhada.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### C2b-08 · C2b · Baixa — O cap5 §5.1 lista os ficheiros do Visuelle 2.0 excluídos (imagens, partições stfore) mas omite a meteorologia, excluída pela decisão D10 e referida no cap1 e no cap9

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap5_sistemas_de_dados.md:20`
  - `docs/decisoes.md:19`
  - `docs/relatorio/cap9_analise_critica.md:55`
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** Incompletude na caracterização das fontes (entregável 5): o leitor do cap5 não fica a saber que existia uma fonte diária por loja e porque foi excluída.
- **Impacto na apresentação:** Pergunta provável: «o dataset tem meteorologia; porque não a usaram?». A resposta existe (D10, teste3) mas não está no capítulo das fontes.
- **Recomendação:** Na Tabela 5.1 ou logo a seguir, listar todos os ficheiros do conjunto com estado (usado / excluído) e a decisão que o justifica (D8, D9, D10), com a razão numa frase.
- **Alternativa:** Só acrescentar «e a meteorologia (D10)» à frase da linha 20.
- **Trade-off:** A tabela completa responde também a perguntas sobre âmbito e volume; a frase mínima custa menos mas não dá a razão.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### C2b-09 · C2b · Baixa — Notação dupla do alvo da deteção precoce: «D+14 a D+83» no relatório e no DDL de ml, mas «D+14 e D+84» no catálogo que povoa dim_modelo e no comentário de fact_previsao

- **Evidência** (verificação: Confirmado):
  - `src/analise/catalogo_modelos.py:12`
  - `database/dw/08_factos_analiticos.sql:80-82`
  - `database/dw/09_ml.sql:51,55-56`
  - (+2 referências no registo da auditoria)
- **Impacto na nota:** Incoerência visível entre o relatório e o que o Metabase mostra em dim_modelo.alvo (coluna carregada do catálogo; conteúdo na base inferido do código, não consultado); pode ser lida como erro de um dia.
- **Impacto na apresentação:** Durante a demonstração do dashboard 2 ou da dimensão modelo, o professor pode perguntar «é D+83 ou D+84?».
- **Recomendação:** Uniformizar para «D+14 a D+83 (70 dias)» em catalogo_modelos.py:12 (reaplicar a etapa dimensoes, que faz ON CONFLICT DO UPDATE) e nos comentários SQL de 08_factos_analiticos.sql, ou explicar numa nota que D+84 é o limite exclusivo.
- **Alternativa:** Manter o texto e acrescentar a nota de convenção no cap7 e no dicionário (Anexo A).
- **Trade-off:** Uniformizar elimina a dúvida mas exige reexecutar a carga das dimensões e regenerar o Anexo A; a nota é imediata mas deixa duas grafias.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### C2c · Conformidade — entregáveis 8–9

**Pontos fortes**

- O cap. 8 distingue três estados de validação e tem uma tabela de âmbito que declara o que NÃO foi reproduzido, em vez de afirmar reprodutibilidade total *(Confirmado)* — `docs/relatorio/cap8_construcao_validacao.md:7-10`; `docs/relatorio/cap8_construcao_validacao.md:222-233`
- O cap. 9 declara que a avaliação não é independente, reporta os resultados negativos com o mesmo destaque e marca as melhorias como não implementadas nem testadas *(Confirmado)* — `docs/relatorio/cap9_analise_critica.md:34-38`; `docs/relatorio/cap9_analise_critica.md:13`
- A sequência do Anexo H foi reproduzida integralmente em Windows, num clone limpo e com projeto Compose isolado, incluindo o Metabase: todos os passos com código de saída 0, 43 cartões com dados, verificações 18/18, 13/13 e 12/12, 32 testes da Fase 7 aprovados *(Confirmado)* — `evidencias/comandos.tsv (linhas p1–p9, m1–m6, t10)`; `evidencias/m4-provisionar.out`
- A idempotência descrita no cap. 8 §8.3 é exatamente a observada: a 2.ª execução não altera dimensões, factos nem quarentena, e só mudam os metadados técnicos (ctl.execucao, deteções, stg esvaziadas) *(Confirmado)* — `docs/relatorio/cap8_construcao_validacao.md:90`; `evidencias/i6-comparar-impressoes.out; evidencias/i8-pytest-idempotente.out`
- Os números centrais do relatório (factos, somas, alertas, métricas, quarentena, watermarks) coincidem com uma execução independente; a única diferença é o ETS na 3.ª casa decimal, tal como o cap. 8 documenta *(Confirmado)* — `evidencias/reconciliacao-fase8.md (secção A)`; `docs/relatorio/cap8_construcao_validacao.md:63`
- Bibliografia em APA 7 com 19 referências, todas citadas e todas as citações com entrada; Skenderi et al. (2022) citado 7 vezes; materiais das aulas (PL01–PL04, PL05) e enunciado referenciados; notas de verificação por referência *(Confirmado)* — `grep de citações parentéticas/narrativas em docs/relatorio/cap*.md cruzado com docs/relatorio/bibliografia.md:5-41`; `docs/relatorio/bibliografia.md:35-41`
- Zero ocorrências das duas palavras proibidas (garant*/assegur*) nos capítulos 8–10, bibliografia, anexos e ficheiros de montagem; zero brasileirismos em toda a documentação (os únicos «time» são tipos SQL no dicionário de dados) *(Confirmado)* — `grep -rinE 'garant|assegur' docs/relatorio/cap8*.md cap9*.md cap10*.md bibliografia.md anexos/ anexos_proposta.md correcoes_faseC.md revisao_coerencia_faseA.md montagem/01_resumos.md 02_siglas.md verificacao_visual.md indice_proposto.md`; `grep -rinowE 'você|arquivo(s)|usuário(s)|registro(s)|deletar|gerenciar|planilha|equipe|contato|fato(s)|detecção|acadêmic*|econômic*|planejamento|cadastro|acessar|senha|tela|time' README.md docs --include=*.md --exclude='relatorio_consolidado*'`
- O Anexo H documenta e corrige os erros do README anterior (ordem de arranque do Metabase, ativação em PowerShell, separação dos testes destrutivos) e o README foi alinhado; a contagem de 208 testes e a distribuição por fase batem com a execução *(Confirmado)* — `docs/relatorio/anexos/H_guia_instalacao.md:131-140`; `evidencias/t3-rapida-f0-f1-f2.out, t5-rapida-f3.out, t7-rapida-f4.out, t8-rapida-f5.out, t9-rapida-f6.out, t10-rapida-f7.out, i8-pytest-idempotente.out`

##### C2c-01 · B, C2a, C2c · Média — Reprodução do sistema completo (Compose + Metabase isolado + Windows) declarada «por validar»/RM1 parcial em sete sítios do relatório, quando a execução externa do Anexo H num clone limpo a reproduziu integralmente

*Achados fundidos neste:* C2a-11: O estado «parcial» do RM1 e da reprodutibilidade de ponta a ponta (cap. 2, 3 e 4) ficou ultrapassado: a auditoria recriou o pipeline e o Metabase num cl; B-09: A validação de ponta a ponta registada no repositório foi executada num ambiente Linux de assistente (/home/claude) e não numa máquina do grupo; a reprodu

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap8_construcao_validacao.md:229-233` — «| Metabase e dashboards | **não**: o Metabase não foi recriado num ambiente isolado. O provisionamento está validado separadamente pelos testes da Fase 7, no computador d»
  - `docs/relatorio/cap10_conclusao.md:25; docs/relatorio/montagem/01_resumos.md:18; docs/relatorio/cap9_analise_critica.md:98; docs/relatorio/cap4_requisitos.md:117; docs/relatorio/cap3_planeamento.md:123; docs/relatorio/anexos/F_auditoria_validacao.md:48` — «O Metabase não foi recriado num ambiente isolado. Por isso, a reprodução do sistema completo, incluindo a interface, fica por demonstrar. (cap10:25) (…) Não foram reprodu»
  - `evidencias/comandos.tsv (linhas up-bases, p1–p9, m1–m6, t10); evidencias/docker-ps-bases.txt` → Windows 11, clone limpo, projeto Compose isolado zaza_auditoria (portas 15433/15434/13000): up -d postgres_origem postgres_dw rc=0 (19 s, ambos health
  - `evidencias/m5-verificar-fase7.out` — «OK 3. Metabase ligado ao DW com o utilizador só de leitura metabase_leitura OK 3. dashboards no Metabase ['1 — Tendências por categoria, cor e tecido', (…) '6 — Qualidade»
  - (+6 referências no registo da auditoria)
- **Impacto na nota:** O relatório subavalia a própria validação: um requisito Must (RM1) fica «parcial» e os caps. 3, 4, 8, 9, 10, o Resumo/Abstract e o Anexo F repetem uma lacuna que a evidência mostra fechável em cerca de uma hora de execução. Na matriz do entregável 8 (validação) a linha «sistema completo» passa de Parcial a Cumprido assim que o grupo repetir e documentar.
- **Impacto na apresentação:** Pergunta previsível: «se o provisionamento é idempotente e por API, porque não recriaram o Metabase num ambiente isolado?». Hoje a resposta é «não foi feito»; com a repetição documentada passa a ser uma demonstração que o grupo controla (arranque do zero em ≈35 min em Windows, ou já carregado).
- **Recomendação:** Repetir a sequência do Anexo H num computador do grupo com projeto Compose e portas isolados (ex.: `-p zaza_demo`, 15433/15434/13000 no .env), guardar os registos (`pytest -ra`, `provisionar`, `verificar_fase7`) em docs/validacao_e2e_windows.md e atualizar cap4 RM1 (→ cumprido), cap8 §8.6 (Tabelas 8.9 e 8.11), cap9 §9.2.5 e Tabela 9.3 (#2), cap10, Resumo/Abstract e Anexo F.2; regenerar o consolidado.
- **Alternativa:** Citar a execução desta auditoria externa (evidências da área B) como validação de terceiros, sem repetir.
- **Trade-off:** Repetir custa 1–2 h de máquina mas produz evidência do grupo, no repositório, demonstrável ao vivo; citar a auditoria é imediato mas a evidência não foi produzida pelo grupo nem está versionada.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Confirmado. As oito passagens citadas (em sete ficheiros) afirmam que o Metabase, o arranque por Compose e a execução em Windows não foram reproduzidos, o que é verdadeiro para a evidência do grupo (validacao_e2e.md:16-19; guarda.sh corre em /home/claude). A execução da auditoria num clone limpo em Windows completou up-bases, p1–p9 e m1–m6 com rc=0, verificar_fase7 12/12 e 32 testes da Fase 7, e a reconciliação dá 68 grandezas iguais e uma diferença na 3.ª casa decimal do ETS, já documentada no relatório. O relatório não está errado, mas subavalia o que é fechável numa execução e mantém parcial um requisito Must (RM1); Média é adequada. Referência a corrigir: reconciliacao-fase8.md:7-27 (não 7-20).

##### C2c-02 · C2c · Média — Entregável 9: os «pressupostos» exigidos pelo enunciado não existem como item explícito — 0 ocorrências de «pressupost*» nos 10 capítulos; o conteúdo está disperso em limitações metodológicas (cap. 9) e em posições do cap. 2

- **Evidência** (verificação: Confirmado):
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf, p. 2 (§2) e p. 3 (ponto 9)` — «O trabalho deverá ainda incluir a avaliação do desempenho dos modelos desenvolvidos através de métricas apropriadas, bem como uma análise crítica dos resultados obtidos, »
  - `grep -rnc -i 'pressupost' docs/relatorio/cap*.md; grep -n -i -o 'hipótese[s]*|assum[a-z]*|premiss[a-z]*' docs/relatorio/cap9_analise_critica.md` → 0 ocorrências em cap1…cap10; no cap. 9 só «hipóteses» (linha 13) e «hipótese» (143, 148), sempre sobre melhorias futuras, não sobre pressupostos do si
  - `docs/relatorio/cap9_analise_critica.md:7-11` — «Distinguem-se quatro tipos de limitação: - **dos dados:** o que o Visuelle 2.0 não contém ou contém de forma parcial; - **metodológicas:** escolhas de definição e de aval»
  - `docs/relatorio/cap9_analise_critica.md:61-63` — «**Par ativo aproximado (C2, I51).** Um par produto × loja é considerado ativo durante 12 semanas a partir da 1.ª reposição + 7 dias. (…) **Data de lançamento aproximada (»
- **Impacto na nota:** O avaliador procura as palavras do enunciado; «pressupostos» é um dos três termos do ponto 9 e não aparece em nenhum capítulo. O conteúdo existe (par ativo, lançamento estimado, momentum com universos diferentes, zero = ausência de procura, talões = procura dos fidelizados, cenário ZAZA sobre dados da Nuna Lie, dados históricos como fonte viva simulada) mas não está identificado como tal nem reunido.
- **Impacto na apresentação:** «Quais são os pressupostos do vosso sistema e como os validaram?» exige hoje reunir respostas de 4 capítulos; uma tabela única dá uma resposta de um minuto e evita a impressão de que o grupo não pensou neles.
- **Recomendação:** Acrescentar ao cap. 9 uma secção «9.2.0 Pressupostos» com uma tabela (pressuposto | onde se aplica | efeito se falhar | como foi verificado) de 8–10 linhas, reutilizando o texto existente: cenário ZAZA sobre dados reais da Nuna Lie; talões = procura dos clientes fidelizados; zero = ausência de procura (não rutura); lançamento = 1.ª reposição + 7 dias; par ativo = 12 semanas; momentum com numerador e denominador de universos diferentes; Google Trends alinhado por semana terminada; data de referência fixa 2020-02-24 como «hoje»; ficheiros históricos como sistema de origem; 3 clientes anómalos excluídos (Q05). Remeter do cap. 2 e do cap. 4.
- **Alternativa:** Renomear §9.2.2 para «Pressupostos e limitações metodológicas» e prefixar cada parágrafo com «Pressuposto:» sem criar tabela.
- **Trade-off:** A tabela é mais clara para o júri e para a matriz de conformidade mas acrescenta cerca de uma página; renomear é mais rápido mas deixa de fora os pressupostos dos caps. 2, 4 e 6.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Confirmado. Zero ocorrências de «pressupost*» nos dez capítulos; o cap. 9 organiza a análise em quatro tipos de limitação (cap9:7-11) e trata como «limitações metodológicas» o que são pressupostos (par ativo e lançamento aproximados, cap9:61-63). O próprio grupo previu a secção: o índice aprovado a 31/10 tem «9.2 Limitações e pressupostos» (indice_proposto.md:177) e a proposta técnica um «Pressuposto a declarar no relatório» (proposta_tecnica.md:299-301), que não chegaram ao texto final. Pequena imprecisão do achado: o termo está no §2 do enunciado (p. 2), não no texto do ponto 9.

##### C2c-07 · A1, C2c · Baixa — Afirmações do cap. 8 e dos anexos só parcialmente suportadas pelo código ou pela execução: «imagens com versão fixa» (postgres:16 flutua no minor), «194 funções» de teste (176 definidas), importação da origem «~1 min» (214 s em Windows)

*Achados fundidos neste:* A1-08: Contagens de testes declaradas no relatório (194 funções; 208 recolhidos) não coincidem com as 176 funções de teste existentes no código

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap8_construcao_validacao.md:65,191`
  - `docker/docker-compose.yml:16,37,58; evidencias/bd.out`
  - `docs/relatorio/anexos/00_indice_anexos.md:26; docs/relatorio/anexos/repositorio/E_lista_testes.md:3`
  - (+5 referências no registo da auditoria)
- **Impacto na nota:** Pequeno: são imprecisões, não erros de substância (208 confirma-se; o Metabase está fixado; os tempos são de outro ambiente). Mas o cap. 8 é o capítulo da validação e um avaliador atento nota que «versão fixa» não se aplica ao PostgreSQL (16.15 hoje, 16.x amanhã) e que «194 funções» são 176 funções mais casos parametrizados (cruza A1-08, A2-01, A2-05).
- **Impacto na apresentação:** «As versões estão fixadas?» — resposta correta: só a do Metabase; PostgreSQL ao major e dependências Python em intervalos (pip instalou pandas 3.1.1, SQLAlchemy 2.1.8 na auditoria).
- **Recomendação:** cap8:65,191 → «imagem do Metabase fixada (v0.58.38); PostgreSQL fixado ao major 16; dependências Python em intervalos, com as versões validadas registadas (Python 3.14; pandas 3.1; numpy 2.5; scikit-learn 1.9; statsmodels 0.15)»; Anexo E/00_indice/E_lista_testes → «176 funções de teste; 208 testes recolhidos (parametrização)»; README:76 e Tabela H.2 → tempos por ambiente (ver C2c-04).
- **Alternativa:** Fixar de facto as versões (postgres:16.15 com digest; requirements com ==) e deixar o texto como está.
- **Trade-off:** Corrigir o texto é S e honesto; fixar versões também é S mas obriga a reinstalar e a repetir a bateria nos computadores do grupo antes do prazo.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### C2c-08 · C2c · Baixa — A validação no computador do grupo (201 aprovados; 20 min 38 s; verificações por fase) é afirmada em 6 documentos sem nenhum registo bruto versionado; o Anexo E admite que a atribuição dos 2 testes ignorados é uma inferência

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap8_construcao_validacao.md:141`
  - `docs/relatorio/anexos/E_testes_aceitacao.md:61,65`
  - `git ls-files | grep -iE 'pytest|\.log$|log_.*\.txt'; grep -rn '201 passed|201 aprovados' docs --include=*.md --exclude='relatorio_consolidado*'` → só docs/auditoria/e2e/log_e2e.txt e log_verif.txt (ambiente de desenvolvimento, validação e2e); nenhum registo do computador do grupo; a afirmação «20
- **Impacto na nota:** A credibilidade do cap. 8 §8.4 assenta em números reportados, não em evidência anexada. A auditoria externa confirmou 201/201 por execução própria noutra máquina, mas esse resultado não está no repositório do grupo (cruza A6-05: processo afirmado sem trilho verificável).
- **Impacto na apresentação:** «Mostrem o registo da bateria de testes no vosso computador» — não existe. Cruza C2c-01 e C2c-04: uma única repetição documentada resolve os três.
- **Recomendação:** Correr num computador do grupo `python -m pytest -m "not lento and not completo" -ra -q --durations=20 | Tee-Object docs/validacao/pytest_rapida_AAAA-MM-DD.txt`, versionar o ficheiro e citá-lo em cap8 Tabela 8.6 e Anexo E.3; fazer o mesmo para `verificar_fase4..7`.
- **Alternativa:** Anexar os registos da auditoria externa (t3, t5, t7–t10, i8) como evidência de terceiros.
- **Trade-off:** O registo do grupo prova «no computador do grupo»; o da auditoria prova «noutra máquina Windows» — ambos valem; o primeiro custa 40–75 min de máquina.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### C2c-10 · C2c · Sugestão — A análise crítica «do trabalho realizado em geral» (processo: plano vs execução, equipa de 5, dependência da IA, lições) está dispersa entre cap. 3 §3.2–3.3 e cap. 9 §9.4, sem secção própria no cap. 9

- **Evidência** (verificação: Confirmado):
  - `Propostas_Tema_TP/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf, p. 3, ponto 9`
  - `docs/relatorio/cap9_analise_critica.md:5,129`
  - `docs/relatorio/cap3_planeamento.md:63-65,113,117-125`
- **Impacto na nota:** O ponto 9 tem duas metades; a dos resultados está muito bem servida, a do «trabalho em geral» só por via indireta (cap. 3 e §9.4). Um balanço do processo — plano de 7 semanas executado em 5 dias com IA, riscos dessa concentração e de um único ambiente de desenvolvimento, divisão do trabalho pelos 5 membros (cap3:36 ainda tem «[nomes dos membros a inserir]»), o que o grupo faria de forma diferente — fecharia o requisito.
- **Impacto na apresentação:** «O que fariam de forma diferente?» e «qual foi o papel de cada membro?» são perguntas de fecho prováveis e hoje não têm texto de apoio.
- **Recomendação:** Acrescentar «9.6 Balanço do processo» (meia página): plano vs real; uso da IA e verificação humana; riscos de um só ambiente de desenvolvimento; divisão do trabalho; lições.
- **Alternativa:** Reforçar o §3.2 com o balanço e remeter do cap. 9.
- **Trade-off:** No cap. 9 fica junto da análise crítica, onde o avaliador procura; no cap. 3 evita repetir a metodologia mas separa o balanço das conclusões.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### C2c-11 · C2c · Sugestão — Bibliografia APA 7 completa e verificada, com pequenas lacunas: PL04 citada no cap. 9 sem referência, Skenderi et al. (2022) sem DOI, e sem fontes para o bootstrap em blocos nem para a norma BPMN

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap9_analise_critica.md:109,146 vs docs/relatorio/cap6_integracao.md:334`
  - `docs/relatorio/bibliografia.md:35`
  - `docs/relatorio/cap9_analise_critica.md:59; docs/relatorio/anexos/D_diagramas_bpmn.md`
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** Marginal; a bibliografia está acima do habitual (notas de verificação por referência e tabela citação → capítulo).
- **Impacto na apresentação:** Nulo.
- **Recomendação:** cap9:109,146 → acrescentar «(Universidade do Minho, 2026b)»; acrescentar o DOI oficial de Skenderi et al. (2022) depois de o confirmar na página IEEE Xplore; acrescentar uma referência para o bootstrap em blocos (por exemplo Künsch, 1989, ou Politis & Romano, 1994) e para a BPMN 2.0 (OMG, 2013), ambas a verificar antes de incluir.
- **Alternativa:** Deixar como está (os materiais das aulas já estão referenciados em 2026b).
- **Trade-off:** Minutos de trabalho; o risco de inserir referências sem verificação é maior do que o ganho, por isso só com confirmação.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### D · Arquitetura e camadas

**Pontos fortes**

- Camadas reais e separadas por responsabilidade: origem OLTP simulada num servidor próprio, DW noutro servidor com raw/stg/dw/ml/ctl, sem dblink nem postgres_fdw; CSV originais imutáveis com manifesto SHA-256 *(Confirmado)* — `docs/decisoes.md (D1, D5, I15, I16)`; `evidencias/integridade.out; evidencias/pytest-fase0.out`
- Arquitetura descrita no relatório coincide com a configuração real (serviços, portas, versões, camadas) *(Confirmado)* — `analise/areas/C2a.json (ponto forte: caracterização global coincide com o Compose)`

##### D-01 · D · Média — Não há análise de escalabilidade: extração, transformação e análise correm em memória em pandas (CSV lidos inteiros; incrementos extraídos para StringIO) e o relatório limita-se a dizer que «o volume de dados é compatível com esta infraestrutura»

- **Evidência** (verificação: Confirmado):
  - `src/bootstrap/importar_origem.py:60-67` — «sales = pd.read_csv(p("sales.csv")) … taloes = pd.read_csv(p("customer_data.csv"), …»
  - `src/etl/extratores/extract_origem.py:67-84` — «buf = io.StringIO(); cur.copy_expert(f"COPY ({consulta}) TO STDOUT …", buf); df = pd.read_csv(buf, …)»
  - `docs/relatorio/cap2_viabilidade.md:37` — «O volume de dados é compatível com esta infraestrutura:»
  - `evidencias/docker-stats.csv; evidencias/comandos.tsv` → pico de 1,4 GB em Python para 3,2 M talões; DW 1,8 GB; análise 742 s
- **Impacto na nota:** O enunciado enquadra o trabalho num cenário de big data; sem uma secção que diga o que muda a 10× e a 100× (memória, tempo, particionamento, ferramentas), o argumento de engenharia fica incompleto.
- **Impacto na apresentação:** Pergunta certa: «e se fossem 300 milhões de talões?» — hoje não há resposta escrita nem medições de base.
- **Recomendação:** Acrescentar ao cap. 5 ou 9 uma análise de escalabilidade com as medições reais (tempos e memória da secção 3) e o plano de evolução: leitura por blocos (chunksize), COPY por partições de data, particionamento de fact_compra por mês, DuckDB/Polars para a análise; opcionalmente uma experiência de carga com os talões replicados 10×.
- **Alternativa:** Declarar a escala como limitação e justificar que o volume real (3,2 M linhas) não exige outra arquitetura.
- **Trade-off:** A experiência 10× custa 1 dia e dá números defensáveis; só texto custa 1 hora mas fica no plano das intenções.
- **Esforço:** M · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H4
- **Revisão adversarial:** Parcial. O código citado confirma-se (importar_origem.py:60-67; extract_origem.py:78-84) e as medições também: o máximo de 1 439 MB do Python aparece às 21:17:41, dentro da carga inicial dos factos (iniciada às 21:15:05, 411 s), e a análise demorou 742 s. O título é, porém, impreciso: o relatório não se limita à frase de cap. 2:37 — dá volumes e tempos, avisa que não se pode extrapolar (cap. 2:46) e aponta particionamento e réplicas para volumes maiores (cap. 8:58) —, e a parte mais pesada da análise corre em SQL, não em pandas (painel.py:14-15). A severidade Média mantém-se: o enunciado enquadra o caso em big data e o relatório não tem medição de memória nem projeção quantitativa. *Reformulação:* A escalabilidade só é tratada de forma qualitativa e breve: o cap. 2 dá volumes e tempos medidos e avisa que «não permitem extrapolar»; o cap. 8 admite que «volumes muito maiores exigiriam reavaliar o desempenho e a arquitetura (por exemplo, particionamento ou réplicas de leitura)». Falta identificar o ponto de estrangulamento real — extração e transformação em memória com pandas (CSV lidos inteiros no bootstrap; incrementos copiados com COPY para StringIO, sendo o incremento da carga inicial todo o histórico; pico de cerca de 1,4 GB no processo Python durante a carga inicial dos factos) — e projetar o que muda a 10× e a 100×. O painel par × semana (cerca de 4,5 M linhas) já é calculado em SQL no DW, o que é um argumento a favor a explicitar. O plano de escala da proposta técnica (COPY, particionamento por ano, índices) não passou para o relatório, que também não usa a expressão «big data» nem discute os 5 V.

##### D-02 · D · Sugestão — A camada raw guarda uma cópia de cada incremento extraído (≈ 679 MB, mais de um terço do DW de 1,8 GB) sem política de retenção documentada

- **Evidência** (verificação: Confirmado):
  - `docs/decisoes.md (I16, I31)`
  - `analise/areas/C2b.json (tamanhos recalculados: raw 679 MB, DW 1 801 MB, origem 863 MB)` → confirmado nas bases da auditoria
- **Impacto na nota:** Nenhum para a nota; é uma decisão consciente (linhagem e reprocessamento).
- **Impacto na apresentação:** Pergunta possível sobre custo de armazenamento e retenção.
- **Recomendação:** Documentar a política de retenção da raw (ex.: N execuções ou N meses) e o seu custo.
- **Alternativa:** Particionar raw por execução e arquivar partições antigas.
- **Trade-off:** Retenção limita o reprocessamento histórico; sem retenção o volume cresce com cada carga.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### E · Modelação de dados

**Pontos fortes**

- Grão explícito e protegido por chave primária em todos os factos (talão; produto×loja×semana; produto×loja×semana do ciclo; atributo×semana; modelo×entidade×origem×alvo), com FK e CHECK de coerência *(Confirmado)* — `database/dw/06_factos_internos.sql:232,267,290`; `database/dw/08_factos_analiticos.sql:31,74`
- Dimensões desenhadas contra a fuga de informação: sem agregados nem preço em dim_produto, membros especiais −1/−2, chaves substitutas estáveis entre recargas, calendário com semana ISO, feriados italianos e saldos *(Confirmado)* — `database/dw/05_dimensoes.sql:1-13,67-90`; `evidencias/t3-rapida-f0-f1-f2.out`
- Particularidades do Visuelle 2.0 tratadas e verificadas nos dados: 12 semanas por par (CHECK 0–11), zeros mantidos no painel como ausência de procura, preços normalizados fora dos modelos, talões e reposições fora do período isolados pela data de referência, 3 clientes anómalos sinalizados *(Confirmado)* — `database/dw/06_factos_internos.sql:290 (semana_ciclo BETWEEN 0 AND 11)`; `src/analise/painel.py:3-5`; `consulta_ro origem: talões 2016-12-01 a 2021-06-24; 263 465 linhas depois de 2019; top-3 clientes com 34 346/12 367/9 196 linhas em 4–6 dias`

##### E-01 · E · Baixa — dim_loja só tem o identificador: não há município, região, tipo nem dimensão da loja, pelo que não existe hierarquia loja → município nem ligação à meteorologia, embora o Visuelle 2.0 traga a correspondência loja→localidade (shop_weather_pairs.pt, vis2_weather_data.csv)

- **Evidência** (verificação: Confirmado):
  - `database/dw/05_dimensoes.sql:97-101`
  - `docs/relatorio/cap4_requisitos.md:188`
  - `ls da pasta de dados local (TP/visuelle2)` → shop_weather_pairs.pt e vis2_weather_data.csv (coluna locality) presentes
- **Impacto na nota:** Limita a análise por loja e geográfica e o perfil de reposição; não é exigido pelo enunciado.
- **Impacto na apresentação:** Se o professor perguntar «onde ficam as lojas?», a resposta é que o dado existe no dataset mas não foi integrado.
- **Recomendação:** Documentar a limitação (já parcialmente no cap. 4) e, se o grupo quiser, acrescentar município a dim_loja a partir da correspondência loja→localidade.
- **Alternativa:** Manter e justificar pela exclusão da meteorologia (D10).
- **Trade-off:** Ler o .pt exige torch ou engenharia inversa do formato; o ganho analítico é pequeno sem a meteorologia.
- **Esforço:** M · **Depende de decisão do grupo:** sim — Acrescentar o município das lojas a dim_loja (sim/não)?
- **Revisão adversarial:** Não aplicável

##### E-02 · E · Baixa — fact_previsao mistura dois grãos e duas medidas (produto: unidades D+14–D+83; atributo: log da intensidade semanal), distinguidos por nivel/medida e membros −2; a soma entre níveis é possível por engano em consultas ad hoc

- **Evidência** (verificação: Confirmado):
  - `database/dw/08_factos_analiticos.sql:59-74`
  - `docs/decisoes.md (C3, I59)`
- **Impacto na nota:** Decisão consciente e mitigada pelas vistas; um modelador Kimball pode questioná-la.
- **Impacto na apresentação:** Pergunta provável: «porque não dois factos?» — a resposta existe (C3) mas deve ser explicada com o trade-off.
- **Recomendação:** Explicar no cap. 5 o trade-off (um só facto de previsões + vistas por nível vs dois factos) e manter o acesso do Metabase só às vistas.
- **Alternativa:** Separar em fact_previsao_produto e fact_previsao_atributo.
- **Trade-off:** Dois factos tornam o grão inequívoco mas duplicam a lógica de avaliação e de dashboards.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### F · Integração (ETL/ELT)

**Pontos fortes**

- ETL transacional por fonte com watermark na mesma transação, bloqueio consultivo, recusa de modos inválidos antes de escrever e carga inicial retomável *(Confirmado)* — `src/main_etl.py:10-13,188-215,237-240,285-288`
- Idempotência por desenho e verificada: upsert só quando algum valor muda (IS DISTINCT FROM), linhagem por execucao_id estável; 2.ª execução sem alterações de negócio *(Confirmado)* — `src/etl/loaders/loader.py:126,195-200`; `evidencias/i6-comparar-impressoes.out`
- Fonte externa integrada com rastreabilidade: SHA-256 calculado sobre os bytes lidos, cópia datada na aterragem, passagem largo→longo sem alterar valores, −1 tratado como em falta (Q09) *(Confirmado)* — `docs/decisoes.md (I40, I41, I43, I45)`
- Cargas em massa eficientes: COPY em blocos de 500 000 linhas na importação, COPY TO STDOUT na extração, FK e índices recriados no fim da transação *(Confirmado)* — `src/bootstrap/importar_origem.py:42,216-218`; `src/etl/extratores/extract_origem.py:67-84`

##### F-01 · F · Baixa — Orquestração manual: o pipeline do README são nove comandos a executar por ordem (sem script único, agendador nem DAG), o que contribui para erros de ordem e para o tempo de demonstração

- **Evidência** (verificação: Confirmado):
  - `README.md (secção Utilização, passos 4–9)`
  - `docs/relatorio/cap4_requisitos.md:191`
- **Impacto na nota:** Pequeno: o enunciado não exige orquestrador; a ordem está documentada.
- **Impacto na apresentação:** Uma reconstrução ao vivo exige vários comandos manuais.
- **Recomendação:** Um ponto de entrada único (ex.: python -m src.pipeline --data-referencia …) que encadeie as etapas com as mesmas recusas e registos; agendador só como proposta de produção.
- **Alternativa:** Script PowerShell/bash com a sequência do README.
- **Trade-off:** O ponto de entrada Python é portável e testável; o script de shell é mais rápido de escrever mas duplica-se por sistema operativo.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### G · Qualidade de dados

**Pontos fortes**

- Catálogo de regras Q01–Q10 com ação definida e quarentena de identidade estável; contagens reconciliadas com a Fase 8 (Q01 3 381, Q02 1, Q03 1, Q04 1, Q05 3, Q07 222, Q09 3, Q10 6) *(Confirmado)* — `evidencias/impressao-antes.json (ctl.quarentena_por_regra)`
- O profiling da auditoria não encontrou anomalias por tratar: quantidades 1–13 (p99 = 2) sem valores não positivos, descontos 0–0,92 com 1 nulo, Google Trends 0–100, nenhum produto sem data de lançamento; as 19 lojas sem reposições têm 252 linhas de talão (0,01% das unidades) *(Confirmado)* — `consulta_ro origem/dw (profiling da auditoria)`
- Reconciliação entre camadas automatizada nos testes (origem↔DW linha a linha nos talões; carga incremental = carga única em todo o histórico) *(Confirmado)* — `evidencias/c1-completo.out; evidencias/c4-completo.out`

##### G-01 · G · Baixa — A regra Q05 (clientes anómalos) é uma lista fechada de 3 identificadores: funciona para este dataset mas não deteta um cliente anómalo novo numa carga incremental

- **Evidência** (verificação: Confirmado):
  - `docs/decisoes.md (I37)`
  - `consulta_ro origem: clientes com mais linhas` → 170903 34 346 linhas em 4 dias; 171118 12 367 em 5; 171119 9 196 em 6; o 4.º tem 619 linhas em 274 dias
- **Impacto na nota:** Nenhum nos resultados atuais (a lista está completa para estes dados).
- **Impacto na apresentação:** Pergunta possível: «e se aparecer outro cliente assim amanhã?»
- **Recomendação:** Acrescentar uma regra de sinalização por limiar calculado só com dados passados (ex.: mais de 500 linhas num dia), mantendo a lista como exceção conhecida.
- **Alternativa:** Documentar a regra como específica do dataset.
- **Trade-off:** O limiar generaliza mas pode exigir afinação; a lista é exata mas estática.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### H · Métricas, previsão e ML

**Pontos fortes**

- Prevenção de fuga de informação como regra de desenho verificável: codificação de atributos e limiar de alerta só com o treino, sinais de semanas terminadas, padronização e seleção de termos só antes de 2019, escala do MASE só com semanas anteriores à origem *(Confirmado)* — `src/analise/deteccao_precoce.py:48-55,80`; `src/analise/previsao.py:65-69,85-88`; `evidencias/t8-rapida-f5.out; t9-rapida-f6.out`
- Backtesting com origem móvel: origens semanais desde 2019-01-07, regressões reajustadas mensalmente em janela expansiva só com alvos terminados, ETS reajustado em cada origem; deteção por produto com 4 cortes trimestrais *(Confirmado)* — `src/analise/previsao.py:19-23,92-109,121-139`
- Avaliação emparelhada com o sazonal ingénuo nas mesmas linhas, IC 95% por bootstrap em blocos de 4 semanas, MASE com a escala do sazonal ingénuo, WAPE e viés na escala da intensidade; sementes fixas *(Confirmado)* — `src/analise/avaliacao.py:3-13,22,52-63`; `src/analise/deteccao_precoce.py:72`
- Métricas de tendência normalizadas pelo sortido (unidades por par produto×loja ativo, só com ≥ 30 pares) e variáveis da deteção normalizadas por loja abastecida e por stock (venda_sobre_stock, proxy de sell-through) *(Confirmado)* — `src/analise/indicadores.py:9,98`; `src/analise/variaveis.py:108-109`
- Viável em CPU: análise completa em 742 s nesta máquina, pico de 1,4 GB nos processos Python *(Confirmado)* — `evidencias/comandos.tsv (p7-analise-todas 742,0 s); evidencias/docker-stats.csv`

##### H-01 · C1, C2b, H · Média — A «deteção precoce de tendências» está implementada como previsão do desempenho de produtos novos aos 14 dias (D+14 → D+14–D+83) com alerta por limiar; não há modelo de tendência emergente por atributo com rótulos, e a antecedência é uma constante de desenho, não uma métrica avaliada; os alertas por z-score não têm avaliação

*Achados fundidos neste:* C1-05: Deteção precoce: o modelo por produto existe e é avaliado, mas a antecedência não é enunciada como medida e os alertas de tendência por atributo (z-score; C2b-07: A escolha das métricas de avaliação não é justificada (faltam RMSE e sMAPE da arquitetura de referência) e a «antecedência» da deteção precoce é uma con

- **Evidência** (verificação: Confirmado):
  - `src/analise/deteccao_precoce.py:1-19` — «Deteção precoce por produto (D+14) … Alerta: classe 'aceleracao_forte' se a previsão >= percentil 90 das previsões do treino»
  - `src/analise/variaveis.py:6-8` — «origem = lançamento + 14 dias … alvo = unidades fidelizadas em [origem, origem + 70 dias)»
  - `src/analise/indicadores.py:16-17` — «zscore_anomalia … alerta |z| >= 3 -> subida_anomala / queda_anomala»
  - `src/analise/deteccao_precoce.py:39-45` — «def wape … def precisao_top»
  - (+6 referências no registo da auditoria)
- **Impacto na nota:** O entregável 7 pede ML para deteção precoce de tendências: a interpretação (sucesso de produto novo) é defensável e está implementada e avaliada, mas o relatório não a enquadra como tal nem mede antecedência, precisão e recall dos alertas como métricas do modelo.
- **Impacto na apresentação:** Perguntas certas: «quanto tempo antes detetam uma tendência?» e «os 192 alertas de anomalia acertam?» — hoje sem número.
- **Recomendação:** Enquadrar explicitamente a deteção precoce em dois níveis (produto: sucesso aos 14 dias; atributo: anomalias), reportar precisão/recall/cobertura dos alertas por corte e definir a antecedência como métrica (ex.: semanas entre o alerta aos 14 dias e o pico de vendas observado).
- **Alternativa:** Acrescentar um classificador «atributo emergente nas próximas 4–8 semanas» com rótulo por limiar de crescimento normalizado.
- **Trade-off:** O enquadramento + métricas custa 1–2 dias sobre o que existe; o classificador novo custa uma semana e não tem certeza de bater o sazonal ingénuo.
- **Esforço:** M · **Depende de decisão do grupo:** sim — Manter a deteção precoce por produto e medir a antecedência, ou acrescentar um classificador de tendência emergente por atributo?
- **Hipóteses relacionadas:** H1, H2
- **Revisão adversarial:** Parcial. Os excertos de código e do cap. 7 confirmam-se, mas o impacto declarado é falso numa parte: a precisão e o recall (cobertura) dos alertas por produto estão medidos e publicados por corte (cap. 7:297-312; 02_deteccao_precoce.sql:80-81), como a própria evidência m4-provisionar mostra, e o recálculo no DW dá 125/333 = 37,5% e 125/190 = 65,8%. O critério «precisão, recall e antecedência média» vem da secção 7 do CLAUDE.md do grupo, marcada como «hipótese a validar», não do enunciado, e o enquadramento em dois níveis já existe na estrutura do cap. 7 (7.1 atributo, 7.2 produto); os alertas por z-score têm uma validação por evento (março de 2020), embora sem métricas. Mantém-se Média porque a antecedência e a definição de tendência tocam o objetivo central do enunciado e são perguntas prováveis na defesa. *Reformulação:* A deteção precoce está implementada ao nível do produto (HistGradientBoosting em D+14, alvo D+14–D+83, alerta pelo percentil 90 das previsões do treino) e é avaliada por corte, incluindo a precisão (37,5%) e a cobertura/recall (65,8%) dos alertas operacionais face a 10% ao acaso (cap. 7, Tabela 7.15; dashboard 2 com as duas métricas por corte). O que falta é: (1) definir e medir a antecedência — hoje é uma constante de desenho (14 dias), sem medida de quanto da procura, ou do pico, ainda está à frente quando o alerta é emitido; (2) avaliar quantitativamente os alertas de anomalia por z-score (só há taxas observadas e a reação a março de 2020); (3) explicar no relatório porque «produto promissor aos 14 dias» operacionaliza a «deteção precoce de tendências» e o que seria uma tendência emergente por atributo (0 ocorrências de «antecedência» ou «emergente»). Um classificador de tendência emergente por atributo é opcional.

##### H-02 · H · Baixa — O limiar do alerta usa o percentil 90 das previsões do próprio treino (ajustadas dentro da amostra), o que desloca a taxa de alertas: 17,7% dos produtos sinalizados em média, 11–28% por corte, em vez dos 10% nominais

- **Evidência** (verificação: Confirmado):
  - `src/analise/deteccao_precoce.py:74,80`
  - `docs/auditoria_fase8.md §2.8`
- **Impacto na nota:** Pequeno: a precisão e a cobertura já são reportadas; afeta a calibração do alerta.
- **Impacto na apresentação:** Explicável como escolha operacional se for apresentada com a taxa de sinalização.
- **Recomendação:** Calcular o limiar sobre previsões fora da amostra (cross_val_predict no treino) ou sobre os alvos reais do treino, e reportar a taxa de sinalização por corte.
- **Alternativa:** Manter e documentar a deriva como característica.
- **Trade-off:** Previsões fora da amostra calibram melhor mas exigem k ajustes por corte (tempo).
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H1
- **Revisão adversarial:** Não aplicável

##### H-03 · H · Sugestão — Não há comparação com os resultados publicados do Visuelle 2.0 (SO-fore 2-10/2-1), embora o modelo por produto tenha uma estrutura análoga (2 semanas observadas → 10 previstas) com outra fonte (talões), outro grão (produto) e outra divisão de teste

- **Evidência** (verificação: Confirmado):
  - `grep -rniE "so-fore|2-10|resultados publicados" docs/relatorio/cap*.md` → 0 ocorrências: o relatório não afirma comparabilidade
  - `src/analise/variaveis.py:24`
- **Impacto na nota:** Nenhum negativo (não há afirmação inválida); uma replicação daria um ponto de referência externo.
- **Impacto na apresentação:** Pergunta possível: «como se comparam com o artigo?» — resposta honesta: tarefas diferentes, explicar porquê.
- **Recomendação:** Acrescentar ao cap. 9 um parágrafo que explique porque os números não são comparáveis; opcionalmente replicar o protocolo SO-fore 2-10 sobre sales.csv como experiência separada (Naive e LightGBM em CPU).
- **Alternativa:** Não replicar e explicar apenas.
- **Trade-off:** A replicação custa 2–3 dias e usa sales.csv, que o próprio repositório evita nos modelos operacionais por viés de seleção (C1).
- **Esforço:** M · **Depende de decisão do grupo:** sim — Replicar o protocolo SO-fore 2-10 como experiência separada (sim/não)?
- **Hipóteses relacionadas:** H3
- **Revisão adversarial:** Não aplicável

##### H-04 · H · Sugestão — A coluna residuo_sazonal é uma cópia de crescimento_homologo (o nome sugere uma decomposição sazonal que não existe)

- **Evidência** (verificação: Confirmado):
  - `src/analise/indicadores.py:10,131`
- **Impacto na nota:** Nenhum nos resultados.
- **Impacto na apresentação:** Pode gerar a pergunta «que decomposição usaram?»
- **Recomendação:** Documentar no dicionário que é o resíduo do sazonal ingénuo (igual ao crescimento homólogo) ou retirar a coluna.
- **Alternativa:** Implementar STL e guardar o resíduo verdadeiro.
- **Trade-off:** Documentar custa minutos; STL muda os alertas já validados.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### I · Visualização e utilizadores

**Pontos fortes**

- Consultas rápidas: SQL dos 43 cartões com p95 entre 23 e 251 ms; 6 dashboards com avisos de validade fixos e títulos em português *(Confirmado)* — `evidencias/m8-query-execution.out; evidencias/metabase-api.md`
- Matrizes perfil × processo e perfil × requisito (RSD1–RSD6) explícitas no relatório, com um dashboard por requisito *(Confirmado)* — `docs/relatorio/cap4_requisitos.md:143-171`

##### I-01 · I · Baixa (proposta inicial: Média) — O perfil de planeamento e reposição («responsável de stock e lojas») não tem nenhuma vista por loja nem de reposições: o papel do Metabase exclui dim_loja, fact_reposicao e fact_compra e todos os dashboards agregam por produto ou atributo

- **Evidência** (verificação: Confirmado):
  - `src/metabase/__init__.py:26-33`
  - `docs/relatorio/cap4_requisitos.md:164-168`
  - `docs/relatorio/cap4_requisitos.md:187`
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** Um dos quatro perfis do caso não tem a informação de que precisa para decidir reposições; enfraquece os entregáveis 4 e 7.
- **Impacto na apresentação:** Pergunta certa: «o que vê o responsável de reposição desta loja?» — hoje nada específico da loja.
- **Recomendação:** Criar uma vista agregada loja × semana (reposições, unidades dos talões, produtos em alerta) exposta ao Metabase, sem identificadores de cliente, e um dashboard ou separador para o perfil.
- **Alternativa:** Documentar como limitação e mostrar a previsão por produto como insumo de reposição.
- **Trade-off:** A vista agregada mantém o menor privilégio e custa 1 dia; a alternativa não custa nada mas deixa o perfil sem demonstração.
- **Esforço:** M · **Depende de decisão do grupo:** sim — Acrescentar uma vista/dashboard por loja para o perfil de reposição (sim/não)?
- **Revisão adversarial:** Parcial. Os factos confirmam-se (OBJETOS_LEITURA sem dim_loja, fact_reposicao nem fact_compra; nenhuma consulta agrega por loja), mas o achado omite que a ausência é uma decisão de âmbito declarada em dois capítulos e que, pela definição do próprio relatório (Tabela 4.1), a informação de que o perfil precisa são previsões e alertas, que existem. O problema real é a fragilidade da justificação «as lojas não têm atributos», não uma lacuna despercebida, e o enunciado pede a previsão da procura de produtos ou de categorias, não por loja. Por isso desce para Baixa; o perfil é um dos quatro de negócio (o relatório define sete). *Reformulação:* O perfil «Planeamento e reposição» só tem vistas por produto e por atributo (dashboards 2 e 3): não há vista por loja nem de reposições, e o papel metabase_leitura não lê dim_loja nem fact_reposicao. A exclusão está declarada como âmbito («Won't»: «requisitos por loja ou região: as lojas não têm atributos», cap. 1:107 e cap. 4:79), mas a justificação não serve este perfil: as decisões que lhe são atribuídas («quantidades e momento das reposições», cap. 4:56) tomam-se por loja, e uma vista agregada loja × semana não precisa de atributos das lojas — os talões e as reposições por loja já existem no DW. A Tabela 4.9 dá fact_reposicao como «existe» para a logística, mas nenhum dashboard o usa.

##### I-02 · I · Sugestão — A direção não tem um painel-resumo de indicadores de negócio: usa os dashboards 1 e 4, de natureza analítica e técnica, e o relatório admite a falta de indicadores financeiros

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap4_requisitos.md:190`
- **Impacto na nota:** Pequeno.
- **Impacto na apresentação:** Uma página-resumo facilita a demonstração em 2 minutos.
- **Recomendação:** Um dashboard «Resumo» com 4–6 indicadores (tendência por categoria, produtos em alerta, qualidade das previsões, frescura dos dados).
- **Alternativa:** Usar o dashboard 1 como página inicial.
- **Trade-off:** Pouco esforço (cartões já existem) contra mais um dashboard a manter.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### J · Qualidade do código

**Pontos fortes**

- Código modular e legível: pacotes etl/{extratores,transforms,loaders}, analise, metabase, utils e bootstrap; configuração central validada; funções puras para indicadores e variáveis; 173 de 186 funções com anotações de tipo *(Confirmado)* — `análise AST da auditoria sobre src/`
- Sem exceções engolidas: os 8 blocos except Exception registam e voltam a lançar o erro *(Confirmado)* — `análise AST da auditoria: src/main_etl.py:114,295,373,437; src/main_analise.py:94; src/bootstrap/criar_dw.py:103,142; src/bootstrap/importar_origem.py:268`

##### J-01 · J · Baixa — Sem logging estruturado: 0 usos do módulo logging; o progresso vai para a consola com print e o estado para ctl.execucao/ctl.erro

- **Evidência** (verificação: Confirmado):
  - `análise da auditoria: grep de print( e logging em src/` → print em 8+ módulos (máx. 9 em provisionar.py e verificar_fase6.py); logging: 0
  - `src/main_etl.py:63-66`
- **Impacto na nota:** Pequeno: o controlo em tabelas cobre a auditoria das cargas.
- **Impacto na apresentação:** Pergunta possível sobre monitorização em produção.
- **Recomendação:** Usar logging com níveis e ficheiro rotativo nos pontos de entrada, mantendo ctl.execucao como registo de negócio.
- **Alternativa:** Documentar ctl.execucao como mecanismo de observabilidade.
- **Trade-off:** Pouco esforço; ganho sobretudo em produção.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### J-03 · A4, J · Baixa — Sem integração contínua, linter, verificador de tipos nem medição de cobertura: não há .github/workflows, configuração de ruff/flake8/mypy nem pytest-cov

*Achados fundidos neste:* A4-08: Sem CI nem tags/releases: cerca de 200 testes existentes sem execução automática visível e sem marcos identificáveis no repositório

- **Evidência** (verificação: Confirmado):
  - `git ls-files | grep -E "^\.github|ruff|flake8|mypy|setup.cfg|pyproject|tox.ini|\.coveragerc"` → nenhum ficheiro (inventário A4: sem CI)
  - `requirements.txt`
  - `ls .github; gh api .../actions/workflows --jq .total_count; gh api .../tags --jq length; gh api .../releases --jq length; git tag -l` → .github não existe; workflows 0; tags 0; releases 0; git tag vazio.
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** Pequeno para a nota; relevante para cinco pessoas a trabalhar em paralelo nas próximas semanas.
- **Impacto na apresentação:** Pergunta possível: «como garantem que uma alteração não parte o que existe?» (responder com os testes por fase).
- **Recomendação:** GitHub Actions com ruff e uma bateria curta sem base de dados em cada PR; cobertura medida localmente.
- **Alternativa:** Hook local de pré-commit com ruff e testes unitários.
- **Trade-off:** A CI com PostgreSQL em serviço é possível mas lenta (a bateria rápida demora 35 min nesta máquina).
- **Esforço:** S · **Depende de decisão do grupo:** sim — Adotar CI no GitHub (sim/não; com que bateria)?
- **Revisão adversarial:** Não aplicável

##### J-02 · J · Sugestão — Duplicação e funções longas nos verificadores: verificar_fase4–7 (534 linhas) repetem a mesma estrutura com funções auxiliares próprias; 3 funções com mais de 80 linhas (verificar_fase4.main 129, etapa_google_trends 91, verificar_fase5.main 89)

- **Evidência** (verificação: Confirmado):
  - `wc -l src/utils/verificar_fase*.py; análise AST` → 178 + 130 + 116 + 110 linhas; funções > 80 linhas: 3
- **Impacto na nota:** Nenhum para a nota.
- **Impacto na apresentação:** Nenhum.
- **Recomendação:** Extrair um módulo comum de verificação (ligação, verificar(), relatório) quando houver tempo.
- **Alternativa:** Manter (código de verificação, não de produção).
- **Trade-off:** Refatorar agora arrisca regressões perto da entrega.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### K · Dados, licenças e ética

**Pontos fortes**

- Licença e condições dos dados tratadas com honestidade no relatório: sem licença explícita, uso só académico, citação de Skenderi et al. (2022), sem redistribuição; dados brutos fora do Git e do histórico *(Confirmado)* — `docs/relatorio/cap2_viabilidade.md:162-165`
- Minimização da exposição de dados pessoais: identificadores de cliente e linhas de talão fora do alcance do Metabase (papel com SELECT em 14 objetos agregados) *(Confirmado)* — `src/metabase/__init__.py:26-33`; `evidencias/t10-rapida-f7.out`

##### K-01 · K · Média — A proveniência dos dados não está registada: nenhum documento diz por que via, em que data e por quem foram obtidos os ficheiros do Visuelle 2.0, e o relatório escreve que o grupo «não conseguiu verificar eventuais condições indicadas no próprio formulário»

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/cap2_viabilidade.md:164` — «A página oficial do conjunto de dados (Humatics Lab, s.d.) disponibiliza os dados mediante um formulário … O grupo não conseguiu verificar eventuais condições indicadas n»
  - `data/sources/README.md` — «`manifesto_sha256.csv` guarda o tamanho e o SHA-256 de cada CSV, calculados a 30/10/2026 no computador do grupo, antes de qualquer processamento.» → o documento não indica o canal nem a data de obtenção dos ficheiros
  - `grep -rniE "kaggle|espelho|formul" docs README.md data/sources` → sem registo do pedido, da data nem do canal de obtenção
- **Impacto na nota:** O CLAUDE.md do grupo proíbe espelhos não oficiais sem autorização; se a origem não for a oficial, há um problema de conformidade; se for, falta só registá-lo.
- **Impacto na apresentação:** Pergunta provável: «como obtiveram os dados e em que condições?» — a resposta tem de ser factual e documentada.
- **Recomendação:** Registar em data/sources/README.md e no cap. 2 o canal (formulário oficial do HumaticsLab), a data, quem pediu e o texto das condições recebidas; guardar o e-mail de acesso fora do Git.
- **Alternativa:** Se os dados vieram de um espelho, pedir autorização escrita aos autores ou ao docente e registá-la.
- **Trade-off:** Custa minutos se a origem for oficial; se não for, a alternativa é obrigatória antes da entrega.
- **Esforço:** S · **Depende de decisão do grupo:** sim — Confirmar por escrito a origem dos ficheiros (formulário oficial: sim/não)?
- **Revisão adversarial:** Confirmado. Nenhum documento do repositório regista o canal, a data, quem pediu nem as condições recebidas com os dados; a frase do cap. 2:164 confirma-se e o próprio índice dos anexos admite que as condições de utilização estão por confirmar. O excerto do README citado pelo auditor é uma paráfrase com anotação («sem origem do download»); o texto literal só fala do manifesto SHA-256 calculado a 30/10/2026, o que não muda a conclusão. A severidade Média é adequada: é uma pergunta provável na defesa e, se a origem não for o formulário oficial, colide com a regra do grupo sobre espelhos não oficiais.

##### K-02 · K · Sugestão — O identificador de cliente pseudonimizado fica guardado ao nível da linha no DW (fact_compra.cliente_id) sem uso analítico além das marcas de anomalia; o princípio da minimização sugere reduzir ou justificar

- **Evidência** (verificação: Confirmado):
  - `database/dw/06_factos_internos.sql:232-245`
  - `docs/relatorio/cap2_viabilidade.md:173`
- **Impacto na nota:** Pequeno: o relatório já trata a pseudonimização e o acesso.
- **Impacto na apresentação:** Pergunta possível sobre RGPD e minimização.
- **Recomendação:** Justificar a retenção (linhagem até ao talão, deteção de anomalias) ou substituir por um hash com sal no DW.
- **Alternativa:** Manter e acrescentar a justificação ao cap. 2.
- **Trade-off:** O hash dificulta a reconciliação linha a linha com a origem.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### L · Documentação e decisões

**Pontos fortes**

- Registo de decisões datado e justificado com 88 entradas (D1–D10, C1–C3, I1–I75) e diagramas versionados com fonte (.mmd/.bpmn) e scripts de geração *(Confirmado)* — `docs/decisoes.md`

#### N · Organização e plano

**Pontos fortes**

- O sistema técnico está essencialmente construído a seis semanas da entrega, o que deixa o tempo restante para decisões de âmbito, explicação e relatório *(Confirmado)* — `secção 3 (execução): pipeline, testes e dashboards a funcionar`

##### N-01 · N · Alta — Conhecimento concentrado para a defesa oral: o repositório tem um único commit e um único autor, e o relatório declara apoio extensivo de IA generativa; a apresentação exige que os cinco membros expliquem e defendam qualquer decisão

- **Evidência** (verificação: Confirmado):
  - `git log --format='%h %an' (inventário A4)` → 1 commit (2641f0f), 1 autor, 230 ficheiros
  - `analise/areas/C2a.json (ponto forte: declaração explícita da utilização de IA generativa e do papel do grupo, cap. 3 §3.2)` → uso de IA declarado no relatório
  - `docs/contexto_novo_chat.md §0` — «Regras de trabalho com o utilizador … Trabalha-se por fases»
- **Impacto na nota:** A explicação de cada decisão é o critério que mais pesa; respostas fracas de qualquer membro afetam o grupo.
- **Impacto na apresentação:** Risco direto: perguntas dirigidas a membros que não construíram o componente.
- **Recomendação:** Atribuir a cada membro 1–2 componentes para dominar (com os ADR e as perguntas difíceis desta auditoria), sessões internas de explicação gravadas e dois ensaios com perguntas cruzadas antes de 18/12.
- **Alternativa:** Dividir a apresentação por autor do componente, assumindo que cada um responde só ao seu.
- **Trade-off:** A transferência de conhecimento custa 6–10 h por pessoa mas reduz o risco na defesa; a alternativa é mais barata e mais frágil.
- **Esforço:** M · **Depende de decisão do grupo:** sim — Adotar o plano de transferência de conhecimento e ensaios (sim/não)?
- **Revisão adversarial:** Parcial. Os factos citados confirmam-se (1 commit, 1 autor; uso «substancial» de IA declarado em 3.2), mas o enunciado não diz que os cinco membros têm de defender qualquer decisão — a secção 4 só trata da entrega por e-mail —, pelo que essa exigência deve ser atribuída às regras do grupo. Um único commit é, por si, um instantâneo publicado e não prova concentração; a evidência forte é o processo declarado no cap. 3 (código, testes e documentação escritos com IA, Fases 0–7 em dois dias, validação num único computador), a indicação do ficheiro de regras do grupo de que a implementação foi iniciada por um colega e a ausência de qualquer artefacto de distribuição do conhecimento. A aprovação de cada fase pelo grupo (cap. 3:58) atenua, mas não deixa registo de quem aprovou nem de como o conhecimento foi partilhado. Mantém-se Alta porque a qualidade da explicação é o critério que mais pesa; o achado deve ser formulado sobre artefactos e processo, não sobre pessoas. *Reformulação:* O processo e os artefactos do projeto não distribuem pelo grupo o conhecimento de que a defesa oral precisa: o histórico Git é um único commit-instantâneo de um só autor (2026-11-01, depois de concluídas as Fases 0–7), sem rasto de contribuições; o relatório declara que a IA generativa escreveu o código, os testes, as análises, a auditoria e a documentação, e que as Fases 0–7 foram concluídas e validadas em dois dias «no computador do grupo»; não há atribuição de componentes por membro nem material de preparação da apresentação (notas, perguntas difíceis, ensaios). Como o grupo quer que qualquer membro explique qualquer decisão (regra do próprio grupo; o enunciado não define o formato da apresentação), o risco para a defesa é alto. O registo de decisões (D1–D10, C1–C3, I1–I75) e a auditoria da Fase 8 já servem de material de estudo.

#### A1 · Árvore e linhas de código

**Pontos fortes**

- Estrutura convencional e limpa: pacote src/ por responsabilidade, tests/, database/ com DDL numerado, docker/, docs/; sem ficheiros não seguidos nem caches *(Confirmado)* — `git ls-files | wc -l ; find . -path ./.git -prune -o -type f -print | wc -l ; find . -path ./.git -prune -o -type d -print | sort`; `.gitignore:1-30`
- Dados brutos do Visuelle 2.0 fora do repositório e do histórico Git: só o manifesto SHA-256 (6 linhas) e o README das fontes *(Confirmado)* — `git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | awk '$1=="blob" && $3>512000'`; `data/sources/manifesto_sha256.csv:1-3`
- Fins de linha uniformes no índice: todos os ficheiros de texto em LF, binários marcados -text *(Confirmado)* — `git ls-files --eol | awk '{print $1}' | sort | uniq -c`
- O inventário de código do anexo I coincide com o repositório (totais e contagens por ficheiro) *(Confirmado)* — `docs/relatorio/anexos/I_inventario_scripts.md:3`; `git ls-files 'src/**/*.py' 'database/**/*.sql' | xargs wc -l (via ciclo com wc -l por ficheiro)`
- Bateria de testes substancial e organizada por fase, com marcadores declarados: 3 032 linhas de testes para 4 740 de src/ (rácio 0,64) *(Confirmado)* — `grep -c "def test_" tests/*.py`; `pytest.ini:1-10`
- DDL e consultas dos dashboards versionados como ficheiros numerados pela ordem de aplicação («dashboards como código») *(Confirmado)* — `git ls-files database`

##### A1-01 · A1, A4, A5 · Baixa (proposta inicial: Média) — docs/ contém código executável e registos de execução; a pasta docs/auditoria/ está ocupada pela auditoria interna da Fase 8 e colide com o destino dos entregáveis desta auditoria externa

*Achados fundidos neste:* A4-09: docs/auditoria/ já está ocupada pela auditoria interna da Fase 8 (15 ficheiros aprovados pelo grupo): colisão de nome com os entregáveis desta auditoria ; A5-04: docs/auditoria/ já contém a auditoria interna da Fase 8 (scripts e registos citados no relatório); os entregáveis desta auditoria externa, se escritos na; A1-10: Documentação de processo e de apoio a sessões de assistente misturada com a documentação do sistema em docs/

- **Evidência** (verificação: Confirmado):
  - `git ls-files docs/auditoria` → 15 ficheiros: a1_csv_origem.py … a7_variaveis_vs_alvo.py (7 scripts, 302 linhas), e2e/{guarda.sh, comparar.py, impressao.py, comparacao_dw.json, compa
  - `docs/auditoria/a1_csv_origem.py:1-7` → scripts que importam src/ e ligam às bases, guardados em docs/
  - `awk sobre a tabela de linhas por área (git ls-files + wc -l)` → docs/ tem 16 .py (935 linhas), 1 .sh (22), 1 .js (24), 2 .json (452) e 3 .txt de registos (447): 981 linhas de código em pastas de documentação (docs/
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** Baixo a moderado: não afeta o funcionamento, mas a separação «docs = texto, código = src/scripts» é um critério visível de organização; os registos de execução (.txt/.json) em docs/ dificultam perceber o que é documentação do sistema.
- **Impacto na apresentação:** Moderado e imediato: o brief desta auditoria manda escrever os entregáveis em docs/auditoria/, onde já vivem scripts e logs de uma «auditoria interna»; sem separação, o professor e o grupo confundem as duas auditorias e a pasta mistura relatório externo com scripts de verificação.
- **Recomendação:** Criar uma pasta própria para esta auditoria (p. ex. docs/auditoria/2026-11-07-externa/ ou docs/auditoria-externa/) e, numa migração pequena, mover os scripts da Fase 8 para scripts/auditoria_fase8/ (com os .json/.txt em scripts/auditoria_fase8/evidencias/), atualizando as 2 referências em docs/auditoria_fase8.md e docs/validacao_e2e.md e os sys.path.insert(parents[2]) dos scripts.
- **Alternativa:** Manter tudo onde está e só acrescentar um README.md em docs/auditoria/ que distinga «interna (Fase 8)» de «externa (nov. 2026)», escrevendo os novos entregáveis numa subpasta datada.
- **Trade-off:** Mover é mais limpo mas obriga a rever caminhos relativos em docs e scripts e a regenerar o relatório consolidado; manter custa quase nada mas perpetua código dentro de docs/.
- **Esforço:** S · **Depende de decisão do grupo:** sim
- **Revisão adversarial:** Parcial. As referências confirmam-se (15 ficheiros em docs/auditoria; 981 linhas de código em docs/), com duas correções: a tabela do cap. 8 está nas linhas 247-248 (não 246-247) e a nota de registo_progresso.md está na linha 23 (não 29) e situa o ficheiro «no projeto ESD», fora do repositório, pelo que não é uma ligação partida. A colocação dos scripts é deliberada e está declarada no relatório (cap8:247-248; 00_indice_anexos.md:29) e em auditoria_fase8.md:16, que os apresenta como reexecutáveis por qualquer pessoa. O enunciado não impõe organização do repositório e a sobreposição com os entregáveis desta auditoria é uma questão de processo, resolúvel com uma subpasta: é arrumação, Baixa. *Reformulação:* docs/ guarda scripts e registos de evidência por opção documentada, e docs/auditoria/ já está ocupada pela auditoria interna da Fase 8. Os 16 .py, 1 .sh e 1 .js em docs/ (981 linhas) estão catalogados no relatório como evidência e são reexecutáveis; basta escrever os entregáveis da auditoria externa numa subpasta própria e acrescentar um README em docs/auditoria/ que distinga as duas auditorias.

##### A1-03 · A1, A2, A3, A6 · Baixa (proposta inicial: Média) — Caminhos absolutos de um ambiente sandbox Linux (/home/claude/…, /root/.claude/projects/…) versionados em 4 ficheiros

*Achados fundidos neste:* A2-04: Scripts de registo com caminhos absolutos de um ambiente Linux externo e credenciais implícitas, lado a lado com scripts reutilizáveis; A3-06: Caminhos absolutos de outras máquinas (sandbox Linux e pasta pessoal Windows) em scripts e docs: guarda.sh, juntar_capturas.py e contexto_novo_chat.md nã; A6-04: Caminhos e nomes da máquina/ambiente anterior em documentos e scripts de evidência versionados (C:\Users\MSi\..., Trabalho1, /home/claude, visuelle-tende

- **Evidência** (verificação: Confirmado):
  - `git ls-files | xargs grep -nI '/home/claude\|/root/\.claude'` → 4 ficheiros: docs/auditoria/e2e/guarda.sh (linhas 6, 7, 13, 22), docs/relatorio/figuras/juntar_capturas.py (5, 6), docs/contexto_novo_chat.md (606), d
  - `docs/auditoria/e2e/guarda.sh:6-7,13,22` → o guarda falha fora desse computador; o nome de raiz «visuelle-tendencias» difere do nome do repositório
  - `docs/relatorio/figuras/juntar_capturas.py:5-6` → caminhos de resultados de ferramentas de um assistente; o cabeçalho admite que «as partes de origem não estão no repositório»
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** Baixo a moderado: os scripts não correm noutro computador, o que contradiz a reprodutibilidade reclamada em docs/validacao_e2e.md.
- **Impacto na apresentação:** Moderado: estes caminhos expõem, a quem abra o repositório, a ferramenta e o ambiente em que o trabalho foi produzido; o grupo deve decidir conscientemente como apresenta o uso de assistentes e não deixá-lo transparecer por acidente.
- **Recomendação:** Parametrizar guarda.sh (raiz e python via variáveis de ambiente ou RAIZ_PROJETO de src/config.py) e reduzir juntar_capturas.py a um registo textual do procedimento (ou aceitar argumentos de linha de comandos), removendo os caminhos de sandbox; rever as 2 menções em docs/contexto_novo_chat.md e docs/validacao_e2e.md.
- **Alternativa:** Retirar do repositório os dois scripts de uso único (guarda.sh, juntar_capturas.py) e descrever o procedimento nos documentos que os citam.
- **Trade-off:** Parametrizar preserva a evidência da validação ponta a ponta mas exige algum cuidado para não quebrar as referências; retirar é mais rápido mas perde o rasto executável da validação.
- **Esforço:** S · **Depende de decisão do grupo:** sim
- **Revisão adversarial:** Parcial. Confirmam-se os 4 ficheiros e as linhas (guarda.sh:6,7,13,22; juntar_capturas.py:5-6; contexto_novo_chat.md:34 e :606; validacao_e2e.md:29) e a ausência de caminhos absolutos em src/, tests/ e database/. Mas validacao_e2e.md:29 documenta que a validação correu numa cópia isolada nesse caminho, a afirmação de reprodução (validacao_e2e.md:103) refere-se à cadeia de dados e não ao guarda, e juntar_capturas.py:1-3 declara-se «Registo do procedimento» com partes fora do repositório, pelo que não há contradição com a reprodutibilidade reclamada. O impacto na apresentação está sobrestimado: cap3_planeamento.md:65-66 declara o uso substancial do assistente e define o «ambiente de desenvolvimento» como o ambiente de execução dele, logo nada transparece por acidente. *Reformulação:* Dois scripts de registo (guarda.sh, juntar_capturas.py) e duas notas em docs/ têm caminhos absolutos do ambiente de desenvolvimento; o pipeline (src/, tests/, database/) não tem nenhum. Os dois scripts são registos de uso único e assumem-se como tal, e o uso do assistente já está declarado no cap. 3; basta marcá-los como «registo, não reexecutável» ou parametrizá-los.

##### A1-05 · A1 · Baixa — .gitkeep residuais em 5 pastas já com conteúdo e pasta modelos/ vazia «reservada»

- **Evidência** (verificação: Confirmado):
  - `git ls-files | grep gitkeep ; find . -path ./.git -prune -o -type d -empty -print` → 6 .gitkeep: database/dw, database/queries, database/sources, docs/diagramas, docs/relatorio (todas com ficheiros) e modelos/ (só o .gitkeep); 0 pastas
  - `README.md:49-50` → pasta sem uso no pipeline atual
  - `docs/fase0_ambiente.md:25` → os .gitkeep vêm do esqueleto da Fase 0 e nunca foram retirados
- **Impacto na nota:** Nulo a baixo: ruído de estrutura que denuncia esqueleto não limpo.
- **Impacto na apresentação:** Baixo: uma pasta modelos/ vazia convida à pergunta «onde estão os modelos?».
- **Recomendação:** Apagar os 5 .gitkeep de pastas povoadas; para modelos/, decidir entre a remover (com a linha do README e a regra do .gitignore) ou a usar de facto (p. ex. guardar parâmetros/metadados dos modelos por execução), em articulação com a área H.
- **Alternativa:** Manter tudo como está (inócuo) e só acrescentar ao README que modelos/ é intencionalmente vazia.
- **Trade-off:** Limpar custa minutos e evita perguntas; manter evita tocar no .gitignore mas deixa o esqueleto à vista.
- **Esforço:** S · **Depende de decisão do grupo:** sim
- **Revisão adversarial:** Não aplicável

##### A1-06 · A1 · Baixa — A pasta notebooks/ não tem notebooks: 8 scripts .py e 11 CSV de resultados; nome induz em erro

- **Evidência** (verificação: Confirmado):
  - `git ls-files notebooks ; grep -rIn -i 'ipynb\|jupyter' . --exclude-dir=.git` → 20 ficheiros: 8 .py (942 linhas), 1 README.md, 11 .csv em resultados/; 0 ocorrências de ipynb/jupyter em todo o repositório
  - `notebooks/analise_exploratoria/README.md:3-4` → o próprio README chama-lhes scripts; exige Python 3.11+ enquanto requirements.txt:1 diz 3.10+ e README.md:59 diz testado com 3.14
  - `grep -rIn 'notebooks/' README.md docs/*.md` → 8 referências a atualizar se a pasta mudar de nome (README.md:40,153; docs/contexto_novo_chat.md:123,288,401; docs/fase0_ambiente.md:24; docs/proposta
- **Impacto na nota:** Baixo: o conteúdo é válido (análises exploratórias que fundamentam decisões); só o rótulo está errado.
- **Impacto na apresentação:** Baixo: um avaliador que procure notebooks não os encontra; a versão de Python exigida é inconsistente com o resto.
- **Recomendação:** Renomear para analise_exploratoria/ (ou scripts/exploracao/) e atualizar as 8 referências; alinhar a versão mínima de Python com requirements.txt.
- **Alternativa:** Manter o nome e acrescentar uma linha no README a explicar que são scripts versionáveis em vez de notebooks (decisão consciente, com vantagem de diff e revisão).
- **Trade-off:** Renomear é trivial mas toca em 8 documentos e no relatório consolidado; manter poupa trabalho e, bem explicado, até pode ser apresentado como escolha de engenharia.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### A1-07 · A1 · Baixa — Fontes de diagramas e de capa duplicadas em dois locais canónicos (docs/diagramas/ e docs/relatorio/figuras/; 00_capa.html e capa.html)

- **Evidência** (verificação: Confirmado):
  - `git ls-files -s | awk '{print $2}' | sort | uniq -d` → blob c0e58bab… partilhado por docs/diagramas/modelo_origem.mmd e docs/relatorio/figuras/fig5_1_modelo_origem.mmd (cópias idênticas); os outros blobs r
  - `awk 'NR==FNR{a[$0];next} ($0 in a) && length($0)>10' docs/diagramas/modelo_dw_fase6.mmd docs/relatorio/figuras/fig5_3_modelo_dimensional.mmd | sort -u | wc -l` → só 8 linhas comuns em 63/101: o modelo dimensional de docs/diagramas/ (fase6) já divergiu do que está no relatório; modelo_dw_fase2..6 (.mmd+.png, 1,0
  - `docs/relatorio/montagem/capa.html:3-16` → corpo idêntico ao de 00_capa.html:1-14; só o invólucro HTML difere (render.py:62 usa capa.html; verificacao_visual.md:12 lista 00_capa.html)
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** Baixo: risco de o relatório e a documentação técnica mostrarem modelos de dados diferentes.
- **Impacto na apresentação:** Baixo: se se mostrar docs/diagramas/modelo_dw_fase6 e a figura 5.3 lado a lado, há incoerências a explicar.
- **Recomendação:** Declarar docs/relatorio/figuras/ como única fonte dos diagramas atuais; mover modelo_dw_fase2..6 para docs/diagramas/historico/ (ou removê-los, ficam no histórico Git) e apagar o duplicado modelo_origem.mmd; eliminar 00_capa.html ou capa.html e apontar os dois scripts para o mesmo ficheiro.
- **Alternativa:** Manter os dois locais mas gerar docs/diagramas/ a partir de figuras/ por script, com nota no README.
- **Trade-off:** Uma única fonte evita divergências futuras com custo quase nulo; manter o histórico visível em pasta ajuda a contar a evolução do modelo na apresentação, mas o Git já guarda essa história.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### A2 · Dependências

**Pontos fortes**

- Declaração mínima e completa: 9 pacotes, todos usados, com limites de major, e nenhuma importação de terceiros não declarada em src/ e tests/ *(Confirmado)* — `requirements.txt:5-21`; `grep -rnE '^\s*(import|from)\s+...' --include='*.py' src tests notebooks docs | awk (módulo de topo, agregado por pasta)`; `src/metabase/provisionar.py:19-20,44,49`
- Imagem do Metabase fixada à versão completa (v0.58.38), com a razão comentada e verificada por teste *(Confirmado)* — `docker/docker-compose.yml:57-58`; `tests/test_fase0_docker.py:35`
- As versões realmente testadas ficaram registadas (ainda que dispersas) e o README é honesto sobre o que não foi testado *(Confirmado)* — `docs/registo_progresso.md:243-244`; `docs/fase5_analise.md:278; docs/fase6_previsao.md:237`; `README.md:59`
- Leitura do ficheiro .pt do Visuelle sem torch, com um Unpickler restritivo: evita uma dependência pesada na análise exploratória *(Confirmado)* — `notebooks/analise_exploratoria/comum_b.py:13-14,64-73`; `grep -rn 'torch' --include='*.py' src tests notebooks docs`
- Importação tardia do statsmodels e `from __future__ import annotations` generalizado reduzem o tempo de arranque e a sensibilidade a versões *(Confirmado)* — `src/analise/previsao.py:121-127`; `awk sobre imports de src/*.py (agregado)`
- Fins de linha LF no índice do Git em 100 % dos ficheiros de texto (compose, .sh, .py, .sql, .md), mesmo sem .gitattributes *(Confirmado)* — `git ls-files --eol (coluna i/)`
- Pré-requisitos do núcleo do sistema e tempos de execução documentados em dois sítios coerentes (README 'Utilização' e Anexo H com tabela de tempos) *(Confirmado)* — `docs/relatorio/anexos/H_guia_instalacao.md:7-11,153-163`

##### A2-02 · A2 · Baixa — Versão mínima de Python declarada de três formas incompatíveis (3.10+, 3.11+, 3.14 testada); a pilha validada não corresponde ao mínimo declarado

- **Evidência** (verificação: Confirmado):
  - `requirements.txt:1`
  - `notebooks/analise_exploratoria/README.md:3-4`
  - `README.md:59,129; docs/relatorio/anexos/H_guia_instalacao.md:10; docs/relatorio/cap2_viabilidade.md:26`
  - (+1 referências no registo da auditoria)
- **Impacto na nota:** Incoerência documental visível a um leitor atento (Anexo H vs. README vs. notebooks vs. requirements.txt); pequena, mas o relatório é o entregável que mais pesa.
- **Impacto na apresentação:** Um membro com Python 3.10/3.11/3.12 instala uma pilha diferente (pandas 2.x em 3.10) nunca testada; se a demonstração correr noutro portátil, pode comportar-se de forma diferente sem aviso.
- **Recomendação:** Declarar uma única versão mínima coerente com a pilha validada (3.12+ se todos os portáteis do grupo a tiverem; caso contrário 3.14) em requirements.txt, README, Anexo H e README dos notebooks, e registar a versão exata com que a demonstração será feita.
- **Alternativa:** Correr a bateria rápida uma vez em 3.11 ou 3.12 e, se passar, manter '3.11+' com a nota 'testado em 3.12 e 3.14'.
- **Trade-off:** Declarar só 3.14 é honesto mas pode excluir máquinas do grupo; testar outra versão custa cerca de 20 min de bateria por versão (Anexo H.6) mais a instalação.
- **Esforço:** S · **Depende de decisão do grupo:** sim — Fixar 3.12+ se todos os portáteis do grupo tiverem 3.12 ou superior; caso contrário declarar 3.14 em todos os ficheiros.
- **Revisão adversarial:** Não aplicável

##### A2-03 · A1, A2, A3, C2c · Baixa (proposta inicial: Média) — A cadeia de produção do relatório e das figuras depende de pacotes e ferramentas não declarados (matplotlib, Pillow, playwright, pypdf, Node + bpmn-js, Chromium, poppler-utils, conversor Markdown não identificado, renderizador Mermaid)

*Achados fundidos neste:* A3-07: A cadeia de geração de figuras e de montagem do relatório depende de ferramentas não declaradas (matplotlib, Pillow, playwright+Chromium, pypdf, poppler,; A1-02: Scripts de geração de figuras e de montagem do relatório com dependências não declaradas e cadeia de geração incompleta no repositório; C2c-05: Cadeia de consolidação do relatório só parcialmente reprodutível: dos 4 passos (capítulos → Markdown único → HTML → PDF; → DOCX) só 2 estão em scripts v

- **Evidência** (verificação: Confirmado):
  - `docs/relatorio/montagem/render.py:3-4,22-23,38`
  - `docs/relatorio/montagem/folhas.py:2-4; docs/relatorio/figuras/gerar_fig3_1.py:4-7; docs/relatorio/figuras/juntar_capturas.py:4`
  - `docs/relatorio/figuras/render_bpmn.js:1,5-6` → Sem package.json nem package-lock.json em toda a árvore (find); a versão bpmn-js 17.11.1 só aparece em prosa (docs/relatorio/cap6_integracao.md:441); 
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** O relatório é o entregável que mais pesa e a sua montagem (PDF com índice e listas paginados, DOCX de base para o modelo do docente) só é reproduzível por quem tenha o ambiente original. Após a mudança para ZAZA e as correções desta auditoria, tudo tem de ser regenerado; sem a lista de ferramentas e as opções do conversor, o custo é redescobrir o pipeline ou abandoná-lo. O Anexo I inventaria os scripts mas omite as suas dependências, o que enfraquece a secção de reprodutibilidade do capítulo 8.
- **Impacto na apresentação:** As Figuras 3.1 e 7.2 e os três BPMN só se atualizam com matplotlib e Node instalados; se o nome 'Nuna Lie' nas figuras e no cabeçalho do PDF (render.py:20) tiver de mudar para ZAZA, o bloqueio aparece tarde, em cima do congelamento do relatório.
- **Recomendação:** Criar `requirements-docs.txt` (matplotlib, Pillow, playwright, pypdf, com versões) e `docs/relatorio/figuras/package.json` + `package-lock.json` (playwright, bpmn-js 17.11.1, bpmnlint); escrever `docs/relatorio/montagem/README.md` com a sequência completa (montar.py → conversor com as opções exatas → render.py; `playwright install chromium`; poppler-utils; renderizador Mermaid usado) e as versões com que o PDF provisório foi gerado.
- **Alternativa:** Decidir que a versão final é editada no Word a partir do DOCX já gerado e congelar o pipeline, documentando só 'como foi gerado' e marcando os scripts como registo histórico. Menos trabalho imediato, mas cada correção aos capítulos .md passa a ser replicada à mão no DOCX e o índice e as listas deixam de ser automáticos.
- **Trade-off:** Manter o pipeline exige que pelo menos um membro consiga executá-lo (Node + pacotes Python extra + Chromium); abandoná-lo transfere o esforço para edição manual em cada iteração do relatório até 18/12.
- **Esforço:** M · **Depende de decisão do grupo:** sim — Manter o pipeline até ao congelamento do relatório (18/12) e declarar as suas dependências agora; só passar a edição em Word quando o modelo do docente for aplicado.
- **Revisão adversarial:** Parcial. As referências confirmam-se: playwright, pypdf, PIL e matplotlib importados, pdftotext/pdftoppm chamados por subprocess, node_modules/bpmn-js sem package.json, e montar.py só escreve o .md (linhas 51-52) apesar de o docstring anunciar HTML, PDF e DOCX; nenhuma destas ferramentas é mencionada na documentação. Contudo, o enunciado (§3) exige o relatório no modelo do docente e verificacao_visual.md:3 regista que esse modelo ainda não foi aplicado, pelo que a cadeia HTML→PDF é provisória; os BPMN abrem-se no bpmn.io ou no Camunda Modeler (cap6:266) e «Nuna Lie» não aparece nas fontes das figuras, só em render.py:20, nas capas e em 01_resumos.md, o que reduz o custo da mudança para ZAZA. Não bloqueia requisito nem altera resultados: Baixa. *Reformulação:* A montagem do relatório provisório (figuras, HTML→PDF, DOCX) depende de ferramentas não declaradas e tem passos fora do repositório (corpo.html e DOCX), apesar de verificacao_visual.md:12 a apresentar como «montagem reprodutível». O impacto é de tempo nas iterações do relatório: o sistema de dados não depende destas ferramentas, as figuras estão versionadas em PNG e a versão final terá de seguir o modelo do docente, para o qual o DOCX existente já serve de base.

#### A3 · Configuração e Windows

**Pontos fortes**

- Todos os ficheiros de texto versionados estão com LF no índice (sem CRLF nem mistos) *(Confirmado)* — `git ls-files --eol | awk '{split($NF,p,"."); print p[length(p)], $1}' | sort | uniq -c`
- Compose com portas ligadas a 127.0.0.1, variáveis obrigatórias com :? e mensagem, healthchecks, depends_on service_healthy, UTC e imagem do Metabase fixa *(Confirmado)* — `docker/docker-compose.yml:20-33`; `docker/docker-compose.yml:58-63`
- Configuração central única (.env partilhado por Compose e Python) com validação, prioridade ambiente > .env, caminhos resolvidos a partir da raiz e 15 testes unitários *(Confirmado)* — `src/config.py:80-86`; `src/config.py:112-121`; `tests/test_fase0_config.py:31-61`
- README e Anexo H dão os comandos em PowerShell com a alternativa Linux em comentário; o resto do fluxo (python -m, docker compose) é neutro *(Confirmado)* — `README.md:62-67`; `awk sobre README.md e docs/**/*.md (excluindo relatorio_consolidado*) à procura de export/$env:/chmod/./x.sh/python3/pip3/curl/Invoke-WebRequest`
- pytest.ini com pythonpath=., testpaths e marcadores que separam testes destrutivos (lento), longos (completo) e dependentes de serviços (integracao, docker, metabase); os de Metabase saltam se o serviço não estiver acessível *(Confirmado)* — `pytest.ini:1-10`; `tests/test_fase7_metabase.py:317`
- Scripts de auditoria (a1–a7) reutilizam carregar_config() em vez de credenciais embutidas, e os scripts e2e abrem sessões só de leitura *(Confirmado)* — `docs/auditoria/a2_origem_dw.py:3-10`; `docs/auditoria/e2e/comparar.py:7`
- Nenhum CSV do Visuelle 2.0, modelo treinado ou .env está versionado; .gitignore cobre .env, CSV de data/sources, modelos e caches; manifesto SHA-256 versionado *(Confirmado)* — `git ls-files | grep -c . ; ls -laR data modelos`; `.gitignore:1-12`
- A exploração está em scripts .py puros (não em notebooks .ipynb), executados com python -I e caminhos por argumento, com resultados pequenos versionados em CSV *(Confirmado)* — `notebooks/analise_exploratoria/README.md:6-9`; `git ls-files -- 'notebooks/**'`

##### A3-03 · A3 · Baixa — Credenciais por omissão fracas e conhecidas; as do Metabase têm valor por omissão no Compose (:-) e no código, pelo que o serviço arranca mesmo sem as definir

*Achados fundidos neste:* A3-04: Valores por omissão do Metabase replicados em três locais (compose, .env.example, código) e segundo leitor do .env fora de src/config.py; host do Metabas

- **Evidência** (verificação: Confirmado):
  - `.env.example:7-8,14-15,22-23,26-27,29-30`
  - `docker/docker-compose.yml:68-70`
  - `src/metabase/__init__.py:15-24`
  - (+4 referências no registo da auditoria)
- **Impacto na nota:** Baixo: a exposição é local (portas em 127.0.0.1) e a limitação está documentada (Anexo H:29; auditoria_fase8 B3). A inconsistência é de desenho: ORIGEM_*/DW_* são obrigatórias com `:?`, mas as palavras-passe do Metabase, incluindo a de administrador, têm omissão embutida em dois sítios, o que contraria a regra de segredos só no .env (CLAUDE.md §5).
- **Impacto na apresentação:** Pergunta provável do júri sobre segurança; a resposta existe (utilizador só de leitura, 127.0.0.1), mas uma palavra-passe de administrador escrita em `src/` enfraquece-a.
- **Recomendação:** Passar METABASE_APP_PASSWORD e METABASE_ADMIN_PASSWORD a `:?` no compose e retirar as palavras-passe de POR_OMISSAO (manter omissões só para porta e nomes); no .env.example deixar marcadores (`<alterar>`) ou valores claramente de desenvolvimento com aviso.
- **Alternativa:** Manter as omissões (compatibilidade com .env das fases anteriores, como explica src/metabase/__init__.py:3-4) e reforçar o aviso no README e no relatório.
- **Trade-off:** Exigir as variáveis quebra .env antigos dos membros (uma linha a acrescentar) mas elimina segredos do código; manter é zero esforço e deixa a inconsistência visível a quem ler o código.
- **Esforço:** S · **Depende de decisão do grupo:** sim
- **Revisão adversarial:** Não aplicável

##### A3-11 · A3 · Sugestão — pytest.ini sem --strict-markers nem filterwarnings; a bateria documentada como 'rápida' inclui integracao, docker e metabase, e a política 'avisos tratados como erros' citada nos docs não está na configuração

- **Evidência** (verificação: Confirmado):
  - `pytest.ini:4`
  - `docs/fase4_google_trends.md:189`
  - `README.md:107`
- **Impacto na nota:** Nulo nos resultados. Sem `--strict-markers`, um marcador mal escrito (ex.: `@pytest.mark.integração`) é aceite em silêncio e o teste deixa de ser filtrado; sem `filterwarnings`, a afirmação 'avisos tratados como erros' depende de opções passadas à mão e não é reproduzível a partir do repositório.
- **Impacto na apresentação:** Nulo.
- **Recomendação:** `addopts = -ra --strict-markers`; `filterwarnings = error::DeprecationWarning` (ou a lista efetivamente usada) se essa for a política; documentar no README os três níveis: sem ambiente (`-m "not integracao and not docker and not metabase"`), rápida com ambiente, completa.
- **Alternativa:** Manter como está e retirar dos docs a referência a avisos tratados como erros.
- **Trade-off:** Ativar `filterwarnings=error` pode fazer falhar testes com avisos novos de dependências não fixadas (requirements.txt usa intervalos, não versões exatas) — convém fixar versões ao mesmo tempo (área A2).
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### A4 · Histórico do Git

**Pontos fortes**

- Nenhum dado bruto do Visuelle 2.0 no histórico: só um manifesto SHA-256 e resultados derivados pequenos; os CSV originais ficam fora do repositório *(Confirmado)* — `git rev-list --objects --all | grep -iE 'sales\.csv|customer_data|restocks|price_discount|gtrends|weather|vis2_|visuelle|images/|\.jpe?g$'`; `data/sources/README.md:3-4`; `.gitignore:1-12`
- Os binários de figuras têm fonte versionada e scripts de geração; o PDF/DOCX do relatório é reproduzível a partir dos capítulos Markdown *(Confirmado)* — `git ls-tree -r -l HEAD docs/diagramas docs/relatorio/figuras`; `docs/relatorio/montagem/montar.py:1`
- Registo escrito de decisões e de progresso com datas, que compensa parcialmente a ausência de histórico git *(Confirmado)* — `docs/decisoes.md:1-9`; `docs/relatorio/cap3_planeamento.md:101-112`
- Índice do git com fins de linha uniformes (LF) e sem ficheiros de segredos; clone limpo e sincronizado com o remoto *(Confirmado)* — `git ls-files --eol | awk '{print $1}' | sort | uniq -c`; `git --no-optional-locks status --porcelain --ignored; git branch -a -vv`
- Repositório privado, pequeno em código (texto versionado ≈ 2,3 MB) e com estrutura de pastas estável e documentada no README *(Confirmado)* — `gh repo view DGomes-17/Engenharia-de-Sistemas-de-Dados --json visibility,isPrivate,diskUsage`; `README.md:27-56`

##### A4-01 · A4, A6 · Baixa (proposta inicial: Média) — Histórico reduzido a um único commit squash: sem rastreabilidade por alteração, sem bisect/blame úteis e sem autoria por ficheiro para um grupo de 5

*Achados fundidos neste:* A4-06: main sem proteção nem fluxo de revisão: 4 contas com push direto, 0 PR, 0 issues e sem CONTRIBUTING, no momento em que 5 pessoas vão passar a trabalhar e; A6-05: Processo: os documentos afirmam aprovação «pelo grupo» por fase (30-31/10/2026) mas o repositório tem um único commit e nenhum trilho de revisão verificá

- **Evidência** (verificação: Confirmado):
  - `git log --all --format='%h|%ad|%an|%ae|%cn|%s' --date=iso; git rev-list --all --count; git show --stat HEAD | tail -1` → 1 commit (2641f0f, 2026-11-01 14:52:06 +0000, 1 autor, autor = committer no mesmo instante); contagem 1; «230 files changed, 32163 insertions(+)»; men
  - `gh repo view --json createdAt,pushedAt; gh api repos/DGomes-17/Engenharia-de-Sistemas-de-Dados/commits` → Repositório criado 2026-11-01T14:50:49Z, commit 14:52:06Z (77 s depois), último push 14:56:28Z; 1 commit no remoto; 0 tags, 0 releases.
  - `docs/relatorio/cap3_planeamento.md:93-112` → A cronologia por fases, as 75 decisões I-nn (docs/decisoes.md) e correções como I75 («corrigido em src/main_etl.py», docs/registo_progresso.md:467) nã
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** Sem efeito direto na nota: o professor avalia sistema e relatório. Indireto: o processo que o relatório descreve (fases, auditoria interna da Fase 8, correções I72–I75, validação de ponta a ponta) não tem corroboração no repositório; o docs/rastreabilidade.md exigido pelo CLAUDE.md §3 terá de ser construído à mão, porque blame/log -S não ligam decisões a alterações; nas 6 semanas restantes não há bisect para localizar regressões no código já escrito.
- **Impacto na apresentação:** Perguntas prováveis («quem fez o quê?», «como evoluiu o sistema?», «esta correção foi feita quando?») não se respondem com o repositório: um autor, um commit, nenhuma tag. O contraste entre o «big bang» de 01/11 e a cronologia 27/10–01/11 documentada obriga a explicar a história oralmente.
- **Recomendação:** Não reescrever o histórico. A partir de agora: (1) commits pequenos e atómicos, com prefixo de área e ID da decisão na mensagem (ex.: «etl: retomar carga inicial após falha parcial (I75)»); (2) tag no estado atual (ex.: v0.1-fase8-provisorio) e tags por marco (código congelado 13/12, entrega 19/12); (3) docs/rastreabilidade.md a ligar requisito → decisão → ficheiro/teste → secção do relatório; (4) declaração de contributos por membro no relatório, apoiada por autoria real (cada membro commita com a sua conta; trailers Co-authored-by quando o trabalho é partilhado); (5) perguntar se o ambiente de desenvolvimento conserva um histórico git anterior e, se sim, publicá-lo num ramo de arquivo (arquivo/desenvolvimento-2026-10) sem o fundir.
- **Alternativa:** Manter «um commit por fase/marco» com mensagens longas que listem as decisões (menos ruído, mas continua sem bisect fino nem blame útil); ou PR por funcionalidade com squash-merge (main limpo, detalhe preservado nos PR).
- **Trade-off:** Commits pequenos exigem disciplina de 5 pessoas e geram mais mensagens para rever; o histórico anterior não se recupera em nenhuma das opções.
- **Esforço:** S · **Depende de decisão do grupo:** sim — Fixar numa ADR curta a convenção de commits (formato da mensagem, referência a IDs de decisão, autoria individual) e as tags por marco.
- **Revisão adversarial:** Parcial. Confirma-se: 1 commit, 0 tags, «230 files changed, 32163 insertions(+)». Mas o enunciado (§4) só pede o envio do relatório por e-mail, o relatório explica o processo que gerou este histórico (desenvolvimento no ambiente do assistente, validação e aprovação pelo grupo, sincronização por SHA-256: cap3_planeamento.md:65-69; registo_progresso.md:465) e as decisões D/C/I estão datadas e justificadas (cap3_planeamento.md:61). O próprio achado reconhece «Sem efeito direto na nota»; as afirmações sobre o GitHub (proteção do ramo, colaboradores, issues) não foram reverificadas porque exigem a API remota. Média está inflacionada: Baixa. *Reformulação:* O histórico Git tem um único commit (2641f0f, 230 ficheiros), sem blame nem bisect úteis e sem autoria por membro. Não afeta a avaliação, que incide sobre o relatório enviado por e-mail, e as decisões estão rastreadas em docs/decisoes.md; o que importa é adotar desde já commits pequenos com o ID da decisão e tags por marco.

##### A4-02 · A2, A3, A4 · Baixa (proposta inicial: Média) — .gitignore cobre só os CSV diretamente em data/sources/: subpastas, arquivos (zip/gz), Parquet e imagens do Visuelle 2.0 entrariam no histórico com git add .

*Achados fundidos neste:* A3-10: .gitignore com lacunas (variantes .env.*, CSV fora de data/sources, node_modules, pastas de verificação da montagem, caches de ferramentas) e um padrão s; A2-06: Produtos intermédios da montagem do relatório, SVG gerados e node_modules não estão no .gitignore

- **Evidência** (verificação: Confirmado):
  - `git check-ignore -v <caminhos hipotéticos>` → IGNORADOS: data/sources/sales.csv, customer_data.csv, restocks.csv, price_discount_series.csv, vis2_gtrends_data.csv, vis2_weather_data.csv (regra dat
  - `.gitignore:4-8` → O padrão data/sources/*.csv só casa um nível; o dataset é distribuído numa pasta visuelle2/ (data/sources/README.md:4: «por omissão ../visuelle2/visue
  - `data/sources/manifesto_sha256.csv:1-6` → Tamanhos dos brutos: 154,5 MB no total; customer_data.csv (111 MB) excede o limite de 100 MB por ficheiro do GitHub (o push seria recusado), mas sales
  - (+5 referências no registo da auditoria)
- **Impacto na nota:** Hoje nenhum. Risco futuro com gatilho plausível: um membro que extraia o zip do Visuelle 2.0 dentro de data/sources/ (estrutura visuelle2/) ou crie data/raw|bronze|landing-like (nomes da arquitetura de referência do CLAUDE.md §7) e faça git add . versiona dados sujeitos a termos de investigação; remover exigiria reescrever o histórico e forçar push a 5 clones, semanas antes da entrega, e contradiz D5 («Os CSV originais nunca são alterados nem copiados») e a regra do CLAUDE.md §6 («nunca versionar dados brutos, nem no histórico»).
- **Impacto na apresentação:** Um repositório com dados brutos expõe o grupo a perguntas sobre termos de uso e citação do dataset (área K) e desmente o que o relatório declara.
- **Recomendação:** Alargar o .gitignore: ignorar data/** com exceções explícitas (!data/sources/README.md, !data/sources/manifesto_sha256.csv, !data/**/.gitkeep); padrões globais *.zip, *.gz, *.7z, *.parquet, *.jpg, *.jpeg (exceto em docs/); visuelle2/ em qualquer nível. Acrescentar um hook pre-commit (ou skill verify, CLAUDE.md §8) que recuse ficheiros novos > 5 MB fora de docs/relatorio/.
- **Alternativa:** Manter o .gitignore atual e confiar na prática DADOS_ORIGEM_DIR fora do repositório: custo zero, mas depende da disciplina de 5 pessoas e de quem clona de novo.
- **Trade-off:** Regras amplas em data/** obrigam a listar exceções para amostras sintéticas pequenas (fixtures de testes) — melhor guardá-las em tests/fixtures/.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Parcial. git check-ignore confirma: data/sources/sales.csv é ignorado, mas data/sources/visuelle2/sales.csv, ficheiros .zip e .jpg, data/raw/, docs/relatorio/figuras/node_modules/ e montagem/corpo.html não o são. Porém o procedimento documentado nunca põe dados dentro do repositório (data/sources/README.md:3-4; H_guia_instalacao.md:11), o maior ficheiro (customer_data.csv, 116 MB) seria recusado pelo limite de 100 MB do GitHub e a própria auditoria não encontrou dados brutos no histórico. É um risco futuro que depende de um desvio ao procedimento, com correção trivial: Baixa. *Reformulação:* O .gitignore só cobre os CSV no 1.º nível de data/sources/ e não ignora node_modules/ nem os intermédios da montagem do relatório. O risco é hipotético (os CSV leem-se por omissão de ../visuelle2/visuelle2, fora do repositório, e o histórico está limpo), mas alargar o .gitignore custa minutos.

##### A4-03 · A1, A4, A5, A6 · Baixa — Binários gerados do relatório (PDF, DOCX e capturas PNG dos dashboards) versionados: 93% do repositório e +21–28 MB incompressíveis por regeneração

*Achados fundidos neste:* A1-04: Artefactos gerados e pesados versionados: PDF (11,0 MB) e DOCX (10,3 MB) provisórios, 2 Markdown consolidados quase idênticos (343 KB cada) e 24 PNG — 92; A5-07: Artefactos gerados versionados (2 × 344 KB de Markdown «não editar: é gerada», .docx 10,1 MB, .pdf 10,7 MB) e cadeia de montagem com dependências não dec; A6-09: Binários gerados versionados (PDF 11,2 MB, DOCX 10,5 MB, PNG de dashboards, XLSX com fórmulas cujo gerador não está no repositório): não viola a regra do; A4-04: Intermediários da montagem do relatório não ignorados e ficheiros gerados versionados (dois relatorio_consolidado*.md divergentes, um deles sem script ge

- **Evidência** (verificação: Confirmado):
  - `git ls-tree -r -l HEAD | awk (extensões pdf/docx/png/xlsx)` → 27 binários = 32 957,0 KB de 35 298,6 KB (93,4%): relatorio_consolidado_provisorio.pdf 10 974,0 KB; relatorio_consolidado_provisorio.docx 10 304,3 KB;
  - `git verify-pack -v .git/objects/pack/pack-9664276d75f93c39099993a560d56031d77111a1.idx` → Tamanho no pack vs original: png 95%, pdf 94%, docx 100%, xlsx 98% (sem ganho de compressão nem delta), contra md 33%, py 35%, sql 30%; total de blobs
  - `docs/relatorio/montagem/verificacao_visual.md:3` → O PDF/DOCX versionado é uma versão provisória que será regenerada várias vezes até 20/12 (revisão do grupo, modelo do docente, capa).
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** Nenhum direto. Custo operacional: cada regeneração do PDF+DOCX acrescenta ≈21 278 KB (20,8 MiB) ao histórico, que não se apaga sem reescrita; 10 regenerações até 20/12 ≈ +208 MiB, mais ≈6,8 MiB por nova ronda de capturas; clones e sincronizações (OneDrive, IDE) mais lentos; diffs e PR sem conteúdo útil nesses ficheiros. Limites do GitHub (100 MB por ficheiro; aviso aos 50 MB) não estão em risco (máximo atual 11 MB).
- **Impacto na apresentação:** Nenhum; ter o PDF provisório no repositório facilita a leitura pelos colegas sem instalar Playwright/Chromium/pdftotext.
- **Recomendação:** Fixar uma política de artefactos: regenerar e versionar PDF/DOCX só em marcos (fim de cada semana de trabalho, 13/12, 18/12) e publicar a versão de entrega como asset de uma GitHub Release/tag; entre marcos, partilhar o PDF fora do git (Release pré-lançamento ou pasta partilhada do grupo). Manter as PNG de figuras (fonte .mmd/.bpmn versionada, pequenas) e recapturar os dashboards só quando mudarem.
- **Alternativa:** Git LFS para *.pdf, *.docx e docs/relatorio/figuras/fig7_*.png (clone controlado, mas quota gratuita limitada e mais uma ferramenta para 5 pessoas); ou retirar os binários do git por completo, deixando só fontes e scripts (mais limpo, mas obriga todos a instalar a cadeia de geração).
- **Trade-off:** Versionar menos vezes reduz o custo mas tira aos colegas a leitura imediata da versão mais recente no repositório.
- **Esforço:** S · **Depende de decisão do grupo:** sim — Onde vive o PDF/DOCX entre marcos (Release vs pasta partilhada) e com que cadência se regenera a cópia versionada.
- **Revisão adversarial:** Não aplicável

##### A4-05 · A3, A4, C2a · Baixa — Sem .gitattributes: os fins de linha dependem do core.autocrlf de cada máquina e o SHA-256 dos scripts SQL registado em ctl.script_sql varia entre checkouts Windows (CRLF) e Linux (LF)

*Achados fundidos neste:* A3-02: Sem .gitattributes: os fins de linha dependem da configuração local de cada membro (CLAUDE.md §5 exige LF por .gitattributes); C2a-10: Os SHA-256 do Anexo D só se reproduzem com fins de linha LF; num checkout Windows com core.autocrlf=true (e sem .gitattributes) os ficheiros .bpmn ficam

- **Evidência** (verificação: Confirmado):
  - `ls .gitattributes; git ls-files --eol` → Não existe .gitattributes. Índice: 189 i/lf, 14 i/none, 27 i/-text (0 crlf, 0 mixed). Nesta máquina (core.autocrlf=true) a árvore de trabalho tem w/cr
  - `src/bootstrap/criar_dw.py:49-50` → O hash é calculado sobre os bytes do checkout; com CRLF no Windows e LF no Linux o mesmo ficheiro produz hashes diferentes em ctl.script_sql (linhas 5
  - `docs/auditoria/e2e/guarda.sh:1-6` → Único .sh do repositório; usado apenas no ambiente Linux de desenvolvimento (docs/validacao_e2e.md:29), não em contentores; o docker-compose.yml não m
  - (+6 referências no registo da auditoria)
- **Impacto na nota:** Nenhum funcional hoje: o SQL é aplicado por Python (criar_dw.py:64 read_text), que aceita CRLF, e nenhum .sh corre em contentor. Efeito real: o hash de linhagem em ctl.script_sql difere entre o DW do grupo (Windows) e o de desenvolvimento (Linux), o que enfraquece comparações «mesmo SQL aplicado» (cap8/Anexo F); o CLAUDE.md §5 exige .gitattributes com LF para .sh em contentores, requisito que qualquer script futuro de init do PostgreSQL ativará.
- **Impacto na apresentação:** Pergunta provável «o código no Windows é o mesmo que no Linux?» — responder «os hashes diferem por causa do CRLF» é evitável.
- **Recomendação:** Criar .gitattributes com «* text=auto eol=lf», «*.sh text eol=lf», «*.sql text eol=lf», «*.ps1 text eol=crlf» e «*.png *.pdf *.docx *.xlsx binary»; depois git add --renormalize . numa alteração própria (o índice já está em LF, por isso o diff será vazio ou mínimo). Opcional: sha256_sql normalizar CRLF→LF antes de calcular.
- **Alternativa:** Só «*.sh text eol=lf» (mínimo do CLAUDE.md): menos intrusivo, mas o hash do SQL continua a depender da máquina.
- **Trade-off:** Com eol=lf global, editores Windows mal configurados podem mostrar avisos de fim de linha; VS Code lida bem com LF.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### A4-07 · A4 · Baixa — GitHub com 4 colaboradores para um grupo declarado de 5 membros

- **Evidência** (verificação: Provável):
  - `gh api repos/DGomes-17/Engenharia-de-Sistemas-de-Dados/collaborators --jq length` → 4 (1 admin, 3 write); lista nominal na tabela (g) da carga específica.
  - `CLAUDE.md §1 (TP/CLAUDE.md, fora do repositório)` → 5 membros declarados vs 4 contas com acesso.
  - `gh api repos/DGomes-17/Engenharia-de-Sistemas-de-Dados/invitations` → HTTP 403 «Must have admin rights to Repository» — convites pendentes não verificáveis com a conta desta sessão (write).
- **Impacto na nota:** Nenhum direto; um membro sem acesso não pode contribuir nem ficar como autor no histórico (liga-se a A4-01: declaração de contributos).
- **Impacto na apresentação:** Nenhum.
- **Recomendação:** O administrador do repositório confirma convites pendentes/aceites e acrescenta o membro em falta com permissão write; registar em CONTRIBUTING.md a correspondência conta GitHub ↔ membro para a declaração de contributos do relatório.
- **Alternativa:** Não fazer nada se o 5.º membro trabalhar por outro canal — mas a sua contribuição não ficará registada no git.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### A4-10 · A4 · Sugestão — Sem LICENSE no repositório e sem nota, ao nível do repositório, sobre os termos de uso do dataset

- **Evidência** (verificação: Confirmado):
  - `ls LICENSE LICENSE.md LICENSE.txt; gh repo view --json licenseInfo; gh api .../community/profile` → Nenhum ficheiro de licença; licenseInfo null; license=false. Repositório privado.
  - `data/sources/README.md:1-20` → Explica onde ficam os CSV e o manifesto, mas não refere os termos de acesso ao Visuelle 2.0 (formulário oficial, uso de investigação) nem a citação ob
- **Impacto na nota:** Nenhum enquanto o repositório for privado. Se o grupo o tornar público (portefólio, partilha com o professor), sem licença o código fica «todos os direitos reservados» por omissão e o leitor não sabe que os dados exigem pedido oficial (área K).
- **Impacto na apresentação:** Nenhum.
- **Recomendação:** Decidir no grupo: manter privado (sem licença, mas com um parágrafo no README sobre os termos do Visuelle 2.0 e a citação de Skenderi et al., 2022) ou público com licença permissiva (MIT) só para o código, deixando explícito que os dados não estão incluídos.
- **Alternativa:** Não fazer nada enquanto o repositório for privado.
- **Trade-off:** Uma licença pública compromete o grupo com a reutilização do código por terceiros; a nota sobre o dataset é útil em qualquer cenário.
- **Esforço:** S · **Depende de decisão do grupo:** sim — Repositório público ou privado na entrega; licença do código.
- **Revisão adversarial:** Não aplicável

#### A5 · Documentação existente

**Pontos fortes**

- Rascunho do relatório completo e já montado numa versão consolidada provisória, antes de o modelo do docente existir *(Confirmado)* — `for f in docs/relatorio/cap*.md; do wc -l; grep -nE '^#{1,2} '; done`; `docs/relatorio/montagem/verificacao_visual.md:9-12`
- Registo de decisões datado e justificado, com 88 entradas (D1–D10, C1–C3, I1–I75) e regras anti-fuga explícitas *(Confirmado)* — `docs/decisoes.md:1-10`; `grep -oE '\bI[0-9]{1,3}\b' docs/decisoes.md | sort -u | wc -l; grep -c '^| ' docs/decisoes.md`
- Documentos substituídos estão marcados e há uma ordem explícita de «fontes de verdade» *(Confirmado)* — `docs/proposta_tecnica.md:3-6`; `docs/relatorio/indice_proposto.md:19-25`
- Integridade interna da documentação: 0 links relativos quebrados, todas as 27 referências a figuras existem, cada .mmd/.bpmn tem PNG, e o cap. 1 enumera os 9 anexos em coerência com o índice de anexos *(Confirmado)* — `ciclo sobre links ](…) relativos em README.md, docs/**/*.md (sem consolidados) com test -e`; `docs/relatorio/cap1_introducao.md:127-137`
- Citação de Skenderi et al. (2022) completa, verificada e com tabela de correspondência citação → capítulo *(Confirmado)* — `docs/relatorio/bibliografia.md:35`; `grep -rc Skenderi docs README.md --include=*.md`
- Português europeu consistente: 0 brasileirismos em toda a documentação; fins de linha LF no índice Git *(Confirmado)* — `grep -rniwE 'você|arquivo(s)|usuário(s)|registro(s)|deletar|gerenciar|planilha|equipe|fato(s)|contato|detecção|acadêmic|econômic' README.md docs data/sources/README.md notebooks/analise_exploratoria/README.md --include=*.md --exclude='relatorio_consolidado*'`; `git ls-files --eol -- README.md 'docs/**' data/sources/README.md notebooks/analise_exploratoria/README.md | awk '{print $1}' | sort | uniq -c`
- A secção «Utilização» do README corresponde ao código: módulos, opções de linha de comandos, marcadores pytest e serviços Compose existem; as correções de 01/11/2026 estão registadas no Anexo H *(Confirmado)* — `grep -c __main__ src/config.py src/utils/bd.py src/utils/integridade.py src/metabase/provisionar.py src/utils/verificar_fase{5,6,7}.py src/bootstrap/*.py src/main_etl.py src/main_analise.py; grep -nE '^(ETAPAS|MODOS)' src/main_etl.py src/main_analise.py; cat pytest.ini`; `docs/relatorio/anexos/H_guia_instalacao.md:129-141`

##### A5-01 · A1, A3, A5, A6, C2a · Média (proposta inicial: Alta) — Renomeação para «ZAZA» não iniciada: «Nuna Lie» aparece 73 vezes em 25 ficheiros (narrativa do relatório, capa, cabeçalho do PDF, interface do Metabase, credenciais de exemplo) e não é um simples substituir-texto

*Achados fundidos neste:* A6-02: A renomeação para ZAZA não existe no repositório e os documentos tratam a Nuna Lie como empresa real, ao contrário do enquadramento do CLAUDE.md §1; A1-09: Pegada da renomeação Nuna Lie → ZAZA: 29 ficheiros com o nome da empresa e 57 linhas de identificadores técnicos «visuelle_*» em compose, .env.example, S; A3-08: Renomeação para ZAZA: inventário dos identificadores de configuração ligados a Visuelle/Nuna Lie (projeto e contentores Compose, nomes das bases, e-mail/; C2a-04: Entregável 1: a narrativa dos capítulos 1–4 assenta numa empresa real «não contactada» e nunca usa a noção de empresa idealizada; com a decisão ZAZA já 

- **Evidência** (verificação: Confirmado):
  - `grep -rc 'Nuna Lie' README.md docs src database docker tests notebooks data --include=*.md --include=*.html --include=*.py --include=*.sql --include=*.yml --include=*.css --include=*.mmd --include=*.bpmn --include=*.txt | grep -v consolidado; grep -rci zaza README.md docs` → 73 ocorrências em 25 ficheiros (cap1 4, cap2 4, provisionar.py 4, README 2, cap5 2, origem_schema.sql 2, 01_resumos 2, …); 15 em cada consolidado; 0 o
  - `src/metabase/provisionar.py:83-85` — «"user": {"first_name": "Administrador", "last_name": "Nuna Lie", … "site_name": "Nuna Lie — Tendências e Previsão"}, "prefs": {"site_name": "Nuna Lie — Tendências e Previ»
  - `src/metabase/dashboards.py:9` — «COLECAO = "Nuna Lie — Tendências e Previsão (ESD 2026/27)"»
  - `docs/relatorio/cap1_introducao.md:19` — «O caso de estudo é a **Nuna Lie**, que Skenderi et al. (2022) descrevem como uma retalhista italiana de *fast fashion*. A empresa não foi contactada: o trabalho é um **ce»
  - (+6 referências no registo da auditoria)
- **Impacto na nota:** O relatório enquadra a Nuna Lie como caso de estudo real; o CLAUDE.md define a ZAZA como empresa idealizada cujos dados reais são da Nuna Lie. A mudança obriga a reescrever o enquadramento (cap. 1 §1.2, cap. 2 §2.3–2.4, cap. 3 §3.1, resumos, capa, siglas) e não só o nome; uma substituição parcial deixaria o relatório e os dashboards a contarem histórias diferentes.
- **Impacto na apresentação:** A demonstração ao vivo mostra o nome do site e da coleção do Metabase (provisionar.py, dashboards.py) e as 6 capturas PNG do cap. 7 foram tiradas com esses títulos (não verificado por não abrir imagens): qualquer incoerência entre o que o professor vê no ecrã e o que lê no relatório é imediata.
- **Recomendação:** Fixar o âmbito da renomeação numa decisão escrita e executá-la numa única passagem com lista de verificação: (1) narrativa e capa (cap. 1–3, 01_resumos.md, 00_capa.html/capa.html, render.py:20, README); (2) interface do Metabase (provisionar.py:83-85, dashboards.py:9) com novo provisionamento e recaptura das Figuras 7.3–7.8; (3) credenciais de exemplo (.env.example:29-30, src/metabase/__init__.py:22-23); (4) regenerar os consolidados. Manter «Visuelle 2.0 / Nuna Lie» apenas onde se descreve a origem dos dados.
- **Alternativa:** Renomear só a narrativa e a interface visível, mantendo os identificadores técnicos (`visuelle_origem`, `visuelle_dw`, nomes de contentores, comentários SQL) como referência ao dataset.
- **Trade-off:** A alternativa reduz o esforço e o risco de partir código e testes, mas exige explicar ao professor porque é que o sistema da ZAZA usa bases chamadas «visuelle_*» (defensável: são o nome do dataset).
- **Esforço:** M · **Depende de decisão do grupo:** sim — Âmbito da renomeação: narrativa + interface + credenciais de exemplo (recomendado) vs. também identificadores técnicos. Decidir antes de qualquer outra edição do relatório, para não repetir a montagem.
- **Revisão adversarial:** Parcial. Todas as referências citadas existem e dizem o que o achado afirma; git grep confirma 0 ocorrências de «ZAZA», 0 de «idealiz» em docs/ e README, e 28 ficheiros/71 linhas com «Nuna Lie» (30 dessas linhas nos dois consolidados). A severidade Alta está inflacionada: é uma alteração decidida pelo grupo (CLAUDE.md:8) ainda por executar a seis semanas da entrega, não um defeito do trabalho face ao enunciado. O impacto real depende da execução (coerência entre texto, capturas do cap. 7 e Metabase), daí Média. *Reformulação:* Renomeação para «ZAZA» por fazer: «Nuna Lie» aparece em 71 linhas de 28 ficheiros versionados (narrativa, capa, cabeçalho do PDF, interface e credenciais de exemplo do Metabase) e o relatório nunca usa a noção de empresa idealizada O enquadramento atual (cenário académico sobre a Nuna Lie, não contactada) é coerente e o enunciado pede uma «empresa a idealizar» sem impor nome, pelo que a falta da renomeação não bloqueia nenhum requisito. O risco está numa renomeação parcial ou tardia, que deixaria relatório, capturas dos dashboards e Metabase com nomes diferentes; convém fixar o âmbito (narrativa e interface vs identificadores técnicos visuelle_*) e executá-lo numa só passagem.

##### A5-02 · A3, A5, C2a · Baixa (proposta inicial: Média) — README e registo de progresso descrevem um estado anterior («a aguardar aprovação antes do relatório») e o README não aponta para docs/relatorio/, validacao_e2e.md, acompanhamento_projeto.xlsx nem docs/auditoria/

*Achados fundidos neste:* A5-05: Árvore do README cita a raiz como «visuelle-tendencias/» (nome da pasta local original) e lista data/landing/gtrends/, que não existe num clone (ignorada; A5-08: Documentos que descrevem estados anteriores sem aviso de «histórico»: plano_implementacao.md (versão de 30/10, alterada por decisões posteriores), anexos; C2a-07: docs/relatorio/indice_proposto.md está marcado como «aprovado» mas descreve anexos (A–G) e secções que já não correspondem aos capítulos e aos nove anex; A3-12: Comandos desatualizados ou perigosos em docs de fase anteriores ao README atual: ativação .venv\Scripts\activate (não ativa em PowerShell), `python -m py

- **Evidência** (verificação: Confirmado):
  - `README.md:10`
  - `docs/auditoria_fase8.md:4`
  - `docs/relatorio/montagem/verificacao_visual.md:3`
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** Reduzido no conteúdo avaliado; o rascunho existe e é extenso. O risco é de perceção: quem abre o repositório lê que o relatório ainda não começou.
- **Impacto na apresentação:** O README é a primeira página que o professor (ou um colega novo) vê; um estado desatualizado e a ausência de ligação ao relatório prejudicam a narrativa de rigor que o resto da documentação sustenta.
- **Recomendação:** Atualizar a linha de estado do README e o cabeçalho/§14 do registo_progresso.md com o estado real (capítulos aprovados 31/10, consolidado provisório 01/11, trabalho por concluir conforme cap3_planeamento.md:117-124), e acrescentar à secção «Documentação» as ligações a docs/relatorio/ (índice, capítulos, anexos, montagem), docs/validacao_e2e.md, docs/acompanhamento_projeto.xlsx e docs/auditoria/.
- **Alternativa:** Substituir a linha de estado por uma ligação única para docs/registo_progresso.md e manter o estado só aí (um único sítio a atualizar).
- **Trade-off:** A alternativa evita duplicação mas obriga o leitor a um clique para saber o estado; a recomendação dá contexto imediato mas cria dois sítios a manter.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Parcial. As linhas citadas confirmam-se (README.md:10; registo_progresso.md:5 e :471; contexto_novo_chat.md:5-6; auditoria_fase8.md:4; verificacao_visual.md:3), e o próprio registo_progresso.md:463 regista capítulos aprovados, o que contradiz o seu cabeçalho. É desatualização documental corrigível em minutos; o relatório segue por e-mail e o próprio achado admite impacto «reduzido no conteúdo avaliado». A falta de data/landing/gtrends tem um efeito concreto (1 falha em evidencias/pytest-fase0-config.out), resolúvel com um .gitkeep: Baixa. *Reformulação:* README, registo de progresso e contexto_novo_chat.md mostram o estado de 31/10 («a aguardar aprovação antes do relatório»), já contrariado pelos próprios documentos, e a secção de documentação do README não liga docs/relatorio/, validacao_e2e.md nem docs/auditoria/. Acresce que data/landing/gtrends/, listada na árvore do README, não existe num clone limpo (não há .gitkeep) e faz falhar test_estrutura_de_pastas_da_fase0 antes do primeiro ETL.

##### A5-03 · A5, A6 · Baixa (proposta inicial: Média) — Estrutura documental exigida pelo CLAUDE.md do grupo ausente: docs/enunciado/, docs/decisoes/ (ADR), docs/diario.md, docs/ideias.md, docs/rastreabilidade.md e docs/apresentacao/; o registo de decisões existente é tabular, sem alternativas consideradas nem «como explicar ao professor»

*Achados fundidos neste:* A6-03: Estrutura documental anterior (decisoes.md único, registo_progresso.md) não corresponde ao CLAUDE.md §3/§4.3/§4.4 (docs/decisoes/ADR-NNNN, diario.md, ide

- **Evidência** (verificação: Confirmado):
  - `for p in docs/enunciado docs/decisoes docs/decisoes.md docs/diario.md docs/ideias.md docs/rastreabilidade.md docs/apresentacao; do test -e $p && echo EXISTE $p || echo AUSENTE $p; done` → AUSENTE docs/enunciado, docs/decisoes, docs/diario.md, docs/ideias.md, docs/rastreabilidade.md, docs/apresentacao; EXISTE docs/decisoes.md
  - `docs/decisoes.md:49-53`
  - `docs/relatorio/cap1_introducao.md:116 e docs/relatorio/bibliografia.md:56`
  - (+5 referências no registo da auditoria)
- **Impacto na nota:** O enunciado é citado mas não está no repositório, pelo que a conformidade só pode ser verificada pela checklist do CLAUDE.md. A rastreabilidade requisito → componente → evidência existe apenas dentro do cap. 4, não como documento vivo. As decisões têm justificação mas não registam as opções rejeitadas, o que é o que o CLAUDE.md diz pesar mais na nota.
- **Impacto na apresentação:** Sem docs/apresentacao/notas.md e perguntas-dificeis.md, a preparação da defesa oral fica dispersa pelos faseN_*.md e pelo cap. 9; os 5 membros não têm um sítio único com «porquê, alternativas rejeitadas, como demonstrar».
- **Recomendação:** Criar as pastas e ficheiros do CLAUDE.md §4.3–4.4 e §3; juntar o PDF do enunciado em docs/enunciado/; converter as decisões estruturais (D1–D10, C1–C3 e as I com impacto de arquitetura, p. ex. I2, I6, I19, I35, I37, I47, I72–I75) em ADR retroativos com estado «Aceite», mantendo decisoes.md como índice cronológico; extrair o cap. 4 §4.8 para docs/rastreabilidade.md e mantê-lo sincronizado.
- **Alternativa:** Manter o registo único decisoes.md e acrescentar-lhe duas colunas («alternativas rejeitadas», «como explicar») só nas decisões estruturais; criar apenas docs/enunciado/, docs/rastreabilidade.md e docs/apresentacao/.
- **Trade-off:** A alternativa custa menos (S) e não duplica, mas as tabelas ficam largas e ilegíveis em Markdown, e perde-se o formato ADR com perguntas do júri; a recomendação (M) cria 15–20 ficheiros a manter.
- **Esforço:** M · **Depende de decisão do grupo:** sim — Adotar ADR individuais para decisões estruturais (recomendado) ou enriquecer decisoes.md; em ambos os casos criar docs/enunciado/, docs/rastreabilidade.md e docs/apresentacao/.
- **Revisão adversarial:** Parcial. Os factos confirmam-se: das sete localizações só docs/decisoes.md existe, com tabelas de três e quatro colunas (linhas 8 e 51). Contudo, o CLAUDE.md diz «Se não existir, usa a checklist da secção 3 e pede o PDF» e «Se estas pastas não existirem, cria-as», e a secção 11 declara que a implementação foi feita antes destas regras; a ausência é trabalho de processo por fazer, não incumprimento do enunciado. Média está inflacionada porque o que pesa na nota (alternativas e rastreabilidade) já é tratado noutros achados. *Reformulação:* Estrutura documental do CLAUDE.md (docs/enunciado/, ADR em docs/decisoes/, diario.md, ideias.md, rastreabilidade.md, docs/apresentacao/) ainda por criar; o registo de decisões é tabular, sem opções rejeitadas nem «como explicar ao professor» O próprio CLAUDE.md prevê esta ausência (linhas 11 e 81) e situa o repositório antes destas regras (§11), e o enunciado não exige nenhum destes ficheiros. As funções estão em parte cobertas por decisoes.md (D1–D10 e I1–I75, com justificação) e registo_progresso.md; o efeito na nota passa pelos achados C2b-03 e C1-03, com que se sobrepõe.

##### A5-09 · A5 · Sugestão — Interface do Metabase provisionada em pt_BR (não existe pt-PT): na demonstração, os menus mostram termos brasileiros embora dashboards e consultas estejam em português europeu

- **Evidência** (verificação: Confirmado):
  - `src/metabase/provisionar.py:85`
  - `docs/fase7_metabase.md:199`
- **Impacto na nota:** Nulo.
- **Impacto na apresentação:** Pequeno e já documentado; é uma escolha consciente. Vale a pena ter a resposta preparada se o professor reparar.
- **Recomendação:** Manter pt_BR e registar a escolha numa nota de apresentação (docs/apresentacao/notas.md) com a alternativa testada.
- **Alternativa:** Provisionar com site_locale «en» (menus em inglês, dados em PT-PT) e alterar a linha 85 antes de recapturar as figuras do cap. 7.
- **Trade-off:** pt_BR lê-se melhor para o público português apesar de alguns termos; «en» evita qualquer brasileirismo visível mas mistura idiomas no ecrã.
- **Esforço:** S · **Depende de decisão do grupo:** sim — Locale do Metabase para a demonstração: pt_BR (atual) ou en.
- **Revisão adversarial:** Não aplicável

#### A6 · Instruções anteriores e CLAUDE.md

**Pontos fortes**

- Nenhum ficheiro de instruções concorrente (CLAUDE.md, AGENTS.md, .cursor, .github, copilot) versionado: o CLAUDE.md atual não colide com instruções carregadas automaticamente *(Confirmado)* — `git ls-files | grep -iE 'claude|agents|cursor|copilot|\.github|instructions'`
- Regras de trabalho anteriores explícitas, datadas e compatíveis no essencial com o CLAUDE.md §4 (fases, validação, nada concluído sem confirmação, documentação por fase, PT-PT) *(Confirmado)* — `docs/contexto_novo_chat.md:17-35`
- Registo de decisões numerado, datado e justificado (88 decisões: D1-D10, C1-C3, I1-I75), com indicação explícita das que foram marcadas como aprovadas pelo grupo *(Confirmado)* — `docs/decisoes.md:6-19,49-53,127`
- Dados brutos fora do Git e do histórico, com manifesto SHA-256 versionado (regra do CLAUDE.md §6 cumprida) *(Confirmado)* — `.gitignore:4-8`; `git rev-list --objects --all | git cat-file --batch-check | sort -k3 -rn | head`
- Fins de linha LF no índice (189 i/lf, 14 i/none, 27 i/-text), incluindo o único .sh, apesar de não existir .gitattributes *(Confirmado)* — `git ls-files --eol | awk '{print $1}' | sort | uniq -c; git ls-files --eol | grep '\.sh$'`
- Hierarquia explícita de fontes de verdade e aviso de documento substituído na proposta inicial, o que reduz o risco de o relatório descrever o que não existe *(Confirmado)* — `docs/proposta_tecnica.md:3-7`; `docs/relatorio/indice_proposto.md:18-25`
- Portas configuráveis via .env, publicadas só em 127.0.0.1, com nome de projeto Compose próprio e segredos fora do Git (.env ignorado, .env.example versionado) *(Confirmado)* — `docker/docker-compose.yml:11,26,47,78`; `.gitignore:2`
- Transparência no relatório sobre o uso de IA generativa e sobre a natureza interna da auditoria da Fase 8 *(Confirmado)* — `docs/relatorio/cap3_planeamento.md:61-69`
- Convenções de escrita já alinhadas com o CLAUDE.md §9 em dois de três pontos: português de Portugal declarado e bibliografia em APA 7 *(Confirmado)* — `docs/relatorio/bibliografia.md:3`; `docs/contexto_novo_chat.md:31-32`

##### A6-06 · A5, A6, C2a, C2b · Baixa — Regra de escrita do CLAUDE.md §9 (duas palavras proibidas) violada em 23 linhas fora do relatório consolidado, 12 delas em capítulos do relatório; interface do Metabase em pt_BR

*Achados fundidos neste:* A5-06: Termos proibidos pelo CLAUDE.md §9 (garant*/assegur*): 3 ocorrências exatas do infinitivo nos capítulos (cap1:68, cap4:58, cap6:250) e 9 formas flexionad; C2a-08: Duas ocorrências de «garantir» nos capítulos 1 e 4, contra a regra de escrita do CLAUDE.md §9; C2b-06: Dez ocorrências de «garantir/assegurar» (e derivados) nos capítulos 5–7, contra a regra de escrita do CLAUDE.md §9; nenhuma nos anexos A/C/G nem nas fig

- **Evidência** (verificação: Confirmado):
  - `git grep -n -I -iE '\bgarant|\bassegur' -- . ':!docs/relatorio/montagem/relatorio_consolidado*.md' | wc -l; git grep -c -I -iE '\bgarant|\bassegur' -- docs/relatorio/montagem/relatorio_consolidado*.md` → 23 linhas: cap6_integracao.md:91,235,244,250,306; cap7_visualizacao_analise.md:15,95,389; cap5_sistemas_de_dados.md:214,267; cap4_requisitos.md:58; ca
  - `docs/relatorio/cap1_introducao.md:68`
  - `docker/docker-compose.yml:71`
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** Regra de estilo do grupo não cumprida no relatório; correção simples mas obriga a regenerar o consolidado (montagem/montar.py + render.py). O locale pt_BR do Metabase mostra rótulos brasileiros durante a demonstração (se o Metabase v0.58 tiver pt-PT, é uma configuração; se não, é uma limitação a declarar).
- **Impacto na apresentação:** Baixo; visível só para quem procurar as palavras ou reparar nos rótulos da interface.
- **Recomendação:** Reformular as 12 linhas dos capítulos e as 11 de docs internos e código, regenerar o consolidado, e adicionar a verificação (o grep acima) a um hook ou skill `verify` como o CLAUDE.md §8 propõe; registar o locale do Metabase no Capítulo 8/Anexo H.
- **Alternativa:** Corrigir só os capítulos do relatório (S) e deixar docs internos. Trade-off: mais rápido, mas o CLAUDE.md aplica a regra a docs e ADR também.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### A6-10 · A6 · Baixa (proposta inicial: Média) — O CLAUDE.md §6 enuncia factos sobre o Visuelle 2.0 já contrariados pelos ficheiros verificados, e o §7 lista modelos e métricas que o repositório não implementa

- **Evidência** (verificação: Confirmado):
  - `TP/CLAUDE.md:103-111,119-124 (fora do repositório)`
  - `docs/contexto_novo_chat.md:89-92,100,131`
  - `docs/decisoes.md:19,110`
  - (+2 referências no registo da auditoria)
- **Impacto na nota:** Uma sessão que siga o §6 como «particularidades a respeitar» trabalharia com números errados (667 086 vs 665 285 clientes; período; Google Trends por lançamento vs série global; meteorologia por município vs excluída e lojas sem atributos) e poderia reintroduzir fontes já rejeitadas. O §7, embora rotulado como hipótese, cria risco de alargamento de âmbito nas últimas semanas (Prophet, LightGBM, sMAPE, RMSE, antecedência).
- **Impacto na apresentação:** Discurso preparado com base no CLAUDE.md divergiria dos números do relatório; lacunas reais face ao brief (sMAPE, RMSE, antecedência média) ficam escondidas se não forem listadas como tal.
- **Recomendação:** Reescrever o §6 com os factos verificados e o §7 como «arquitetura implementada» mais uma lista explícita de lacunas a decidir (texto proposto em carga_especifica (d), propostas 6-9).
- **Alternativa:** Manter o §7 como hipótese e acrescentar a cada linha o estado «implementado / não implementado / decisão pendente». Trade-off: menos reescrita, mas o ficheiro continua a misturar o pretendido com o existente.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Hipóteses relacionadas:** H1 — modelo explícito de deteção precoce: existe (M0-M3, HistGradientBoosting) mas a antecedência não é medida em src, H2 — backtesting com origem móvel existe (origens trimestrais de 2019); sMAPE ausente, MASE presente, H4 — componente de velocidade/streaming excluída por D3/D6, H6 — Google Trends classificado como estruturado (D2), H8/H9 — fonte não estruturada (Amazon Reviews) não existe; lacuna declarada no plano §1
- **Revisão adversarial:** Parcial. As divergências confirmam-se: 665 285 clientes e talões até 24/06/2021 (contexto_novo_chat.md:89), série comum de Google Trends com 220 semanas × 96 termos (:92), meteorologia excluída (decisoes.md:19; contexto_novo_chat.md:131) e 0 ocorrências de smape, rmse, prophet, lightgbm e sarima em src/. Mas CLAUDE.md:103, :108 e :119 qualificam esses pontos como a confirmar ou como hipótese, e CLAUDE.md:161 manda propor alterações às secções 5–7 depois da auditoria. O enunciado só exige «métricas apropriadas» e o projeto usa MAE, MASE, WAPE e precisão/recall (6 ficheiros em src/), pelo que sMAPE, RMSE e antecedência não são lacunas face ao enunciado: Baixa. *Reformulação:* O CLAUDE.md do grupo (fora do repositório) tem no §6 factos do Visuelle 2.0 já contrariados pelos ficheiros (clientes, período, Google Trends, meteorologia) e no §7 modelos e métricas não implementados. O ficheiro marca esses pontos como «confirmar nos ficheiros» e «hipótese a validar» e prevê revê-los depois da auditoria (§11): é uma atualização esperada, não um defeito do sistema.

##### A6-11 · A6 · Baixa — Ficheiros exigidos pelo CLAUDE.md ausentes: .gitattributes (§5), docs/enunciado/ (§1) e docs/rastreabilidade.md (§3)

- **Evidência** (verificação: Confirmado):
  - `git ls-files | grep -iE 'gitattributes|rastreabilidade'; ls docs/enunciado` → nenhum .gitattributes; nenhum rastreabilidade.md; docs/enunciado: No such file or directory
  - `TP/CLAUDE.md:11,42,91 (fora do repositório)`
  - `docs/plano_implementacao.md:290-301`
- **Impacto na nota:** Sem o enunciado no repositório, cada sessão trabalha com a checklist do CLAUDE.md e não com o texto do docente; sem rastreabilidade formal, a matriz de conformidade (área C) tem de ser reconstruída à mão; a regra LF não tem aplicação automática (hoje funciona porque o índice está em LF).
- **Impacto na apresentação:** Baixo; a rastreabilidade ajuda a responder rapidamente a «onde está cumprido o requisito X».
- **Recomendação:** Acrescentar docs/enunciado/<pdf> (decisão do grupo sobre versionar material do docente), `.gitattributes` (`* text=auto`, `*.sh text eol=lf`, `*.png *.pdf *.docx *.xlsx -text`) e docs/rastreabilidade.md semeado a partir de plano_implementacao.md §5 e do Capítulo 4.
- **Alternativa:** Manter a checklist do CLAUDE.md §3 como substituto do enunciado e a tabela do plano como rastreabilidade. Trade-off: nada a criar, mas sem ligação a testes e a secções do relatório.
- **Esforço:** S · **Depende de decisão do grupo:** sim
- **Revisão adversarial:** Não aplicável

##### A6-12 · A6 · Sugestão — Duas definições de «concluído» coexistem: a anterior exige validação no computador do grupo (ausente do CLAUDE.md §10); a atual exige ADR, rastreabilidade e notas de apresentação (ausentes da anterior)

- **Evidência** (verificação: Confirmado):
  - `docs/contexto_novo_chat.md:19-24`
  - `TP/CLAUDE.md:152-157 (fora do repositório)`
  - `docs/relatorio/cap3_planeamento.md:55-59`
- **Impacto na nota:** Sem fusão, uma sessão futura pode declarar concluído sem validação na máquina do grupo (prática que detetou diferenças reais: pandas 3.1, ETS entre plataformas) ou sem os artefactos de defesa.
- **Impacto na apresentação:** Baixo; a fusão reforça a preparação da defesa.
- **Recomendação:** Acrescentar ao CLAUDE.md §10 o item «validado no computador do grupo (Windows, Docker Desktop) com `verificar_faseN` e a bateria rápida» e manter os restantes itens.
- **Alternativa:** Manter o §10 como está. Trade-off: nenhum esforço, mas perde-se uma prática que já provou valor.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

#### B · Execução e reprodutibilidade

**Pontos fortes**

- Pipeline do README reproduzido de ponta a ponta num clone limpo em Windows sem qualquer erro (p1–p9 com rc=0; verificar_fase5 18/18; verificar_fase6 13/13) *(Confirmado)* — `evidencias/comandos.tsv (p1-importar-origem … p9-verificar-fase6)`; `evidencias/p8-verificar-fase5.out; evidencias/p9-verificar-fase6.out`
- Os números de negócio coincidem com os registados pelo repositório na Fase 8 (68 grandezas iguais; 3 diferenças explicadas) *(Confirmado)* — `evidencias/reconciliacao-fase8.md`
- Idempotência confirmada: a 2.ª execução de dimensões, factos incrementais, Google Trends e análise à mesma data não alterou dados de negócio (42 tabelas iguais em linhas e conteúdo; estado dos factos por chaves naturais igual) e os 4 testes de idempotência passaram *(Confirmado)* — `evidencias/i6-comparar-impressoes.out`; `evidencias/t1-idempotente-f3.out; t2-idempotente-f4.out; t4-idempotente-f5.out; t6-idempotente-f6.out`
- Bateria rápida completa a passar nesta máquina: 201 testes (197 + 4 de idempotência), 0 falhas, 0 saltados *(Confirmado)* — `evidencias/t3-rapida-f0-f1-f2.out; t5-rapida-f3.out; t7-rapida-f4.out; t8-rapida-f5.out; t9-rapida-f6.out; t10-rapida-f7.out`
- Metabase como código: 6 dashboards e 43 cartões provisionados por script a partir de uma instância vazia, ligação com utilizador só de leitura e filtro de esquema, partilha pública desligada, 12/12 verificações *(Confirmado)* — `evidencias/m4-provisionar.out; m5-verificar-fase7.out; m6-provisionar-verificar.out; metabase-api.md`
- Consumo de memória modesto: pico de 1,44 GB nos processos Python do anfitrião e 1,46 GB no contentor do DW durante o pipeline; Metabase 1,2 GB; a stack cabe em portáteis de 8–16 GB *(Confirmado)* — `evidencias/docker-stats.csv (host_python_ws_max_mb; mem_usage)`
- Configuração central com validação clara: `python -m src.config` detetou as portas alteradas e os 5 CSV, com caminho com espaços e «º» e sem aspas no .env *(Confirmado)* — `evidencias/config.out`
- Compose com healthchecks eficazes e projeto parametrizável por COMPOSE_PROJECT_NAME: `up --wait` deu as duas bases healthy em 19 s e os testes resolveram o projeto a partir do .env *(Confirmado)* — `evidencias/up-bases.out; dcz-config.json; pytest-fase0.out`
- Mínimo privilégio na base de metadados do Metabase: `configurar_metabase` revoga CONNECT de PUBLIC em metabase_app (o papel de auditoria precisou de GRANT explícito) *(Confirmado)* — `evidencias/m8-query-execution.out (1.ª tentativa)`; `src/bootstrap/configurar_metabase.py`
- Controlo de execuções robusto a interrupções: uma execução da análise observada como em_curso durante uma bateria de testes interrompida pelo sistema terminou com sucesso, e verificar_fase4/verificar_fase5 verificam explicitamente que não há execuções presas em_curso *(Confirmado)* — `consulta_ro dw: select estado, count(*) from ctl.execucao group by 1`; `src/utils/verificar_fase5.py:103-104`

##### B-01 · B, C2c · Baixa — Num clone fresco, `test_estrutura_de_pastas_da_fase0` falha porque `data/landing/gtrends` só passa a existir na 1.ª carga do Google Trends (o Git não guarda pastas vazias e não há `.gitkeep` versionado)

*Achados fundidos neste:* C2c-09: Num clone limpo, `test_fase0_config::test_estrutura_de_pastas_da_fase0` falha antes do passo 7 do guia porque `data/landing/gtrends` não está versionada

- **Evidência** (verificação: Confirmado):
  - `evidencias/pytest-fase0-config.out` → falha reproduzida antes do pipeline; depois da carga do Google Trends o mesmo ficheiro passa (15/15 em t3-rapida-f0-f1-f2.out)
  - `.gitignore:7-8`
  - `tests/test_fase0_config.py:82-88`
  - (+4 referências no registo da auditoria)
- **Impacto na nota:** Pequeno: a primeira execução dos testes num computador novo mostra uma falha que não é do sistema; reduz a confiança na reprodutibilidade documentada («201 passed»).
- **Impacto na apresentação:** Se o professor pedir para correr os testes num clone fresco, aparece 1 falha logo na fase 0.
- **Recomendação:** Versionar `data/landing/gtrends/.gitkeep` (já previsto pelo padrão do .gitignore) ou criar a pasta em `src/config.py`/`criar_dw`.
- **Alternativa:** Tornar o teste condicional à existência da carga do Google Trends.
- **Trade-off:** O .gitkeep é a solução de 1 minuto e mantém o teste estrutural; a condicional esconde o pré-requisito.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### B-02 · A2, B · Baixa (proposta inicial: Média) — Instalação não reprodutível bit a bit: sem lock, `pip install -r requirements.txt` resolveu hoje versões diferentes das validadas pelo repositório (pandas 3.1.1 vs 3.1.0; SQLAlchemy 2.1.8 vs 2.1.6; python-dateutil 4.0.0) e instalou uma pré-versão (wrapt 2.6.0.dev1)

*Achados fundidos neste:* A2-01: Dependências Python em intervalos abertos, sem lock nem registo único das versões validadas; o relatório e o CLAUDE.md descrevem o ambiente como de versõ; A2-05: PostgreSQL fixado só ao major (postgres:16), sem digest; versão do Docker Desktop/Compose não declarada

- **Evidência** (verificação: Confirmado):
  - `evidencias/pip-freeze.txt` → 25 pacotes; instalação em Python 3.14.7 sem erros
  - `requirements.txt:5-17`
  - `docs/registo_progresso.md (versões validadas: pandas 3.1.0, SQLAlchemy 2.1.6)`
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** O enunciado valoriza a construção e validação reprodutíveis; o CLAUDE.md §5 exige versões fixadas. Hoje funcionou, mas uma futura versão de pandas/numpy pode quebrar o pipeline ou mudar resultados numéricos (ETS) sem aviso.
- **Impacto na apresentação:** Pergunta provável: «que versões usaram e como as fixaram?» — a resposta hoje é «intervalos».
- **Recomendação:** Gerar `requirements.lock` (saída de `pip freeze` do ambiente validado) e documentar `pip install -r requirements.lock`; declarar `requires-python >= 3.14` ou a versão realmente testada.
- **Alternativa:** Manter intervalos e acrescentar CI que corre a bateria rápida em cada push (deteta quebras, não as evita).
- **Trade-off:** O lock congela o ambiente (reprodutível) à custa de atualizações manuais; a CI mantém flexibilidade mas não dá reprodutibilidade.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Parcial. Os factos confirmam-se (evidencias/pip-freeze.txt; requirements.txt:5-21; versões validadas só em prosa em registo_progresso.md:243-244; CLAUDE.md:95; postgres:16 em docker-compose.yml:16,37), e a pré-versão entrou porque formulaic exige «wrapt>=1.17.0rc1» (pip-install.out:47-48). Mas evidencias/reconciliacao-fase8.md mostra resultados iguais ao DW de referência em todas as contagens e somas de negócio, com diferenças relativas inferiores a 1e-6 em valores derivados do ETS, já documentadas como variação entre plataformas; o Metabase está fixado em v0.58.38 (docker-compose.yml:57-58). Risco futuro, sem efeito nos resultados e com correção trivial: Baixa. *Reformulação:* O requirements.txt só tem intervalos e não há ficheiro de versões fixadas, contra a regra do CLAUDE.md §5: a instalação de 07/11 resolveu pandas 3.1.1, SQLAlchemy 2.1.8 e uma pré-versão transitiva (wrapt 2.6.0.dev1, pedida por formulaic) em vez das versões validadas. Não houve impacto observado: a reconciliação da auditoria deu contagens e somas iguais às de referência, salvo diferenças mínimas no ETS que o projeto já prevê (I1).

##### B-03 · B, C2c · Baixa (proposta inicial: Média) — Desempenho 3–4× inferior ao documentado: importação 214 s (vs 48 s), factos 411 s (vs 112 s), análise 742 s e 834 s na repetição (vs 268 s); a bateria «rápida» somou ≈35 min (vs 4–7 min) e um único teste de idempotência da Fase 5 demorou 24 min

*Achados fundidos neste:* C2c-04: Anexo H e caps. 8/9 dão tempos e condições de execução que uma máquina Windows não reproduziu: pipeline 3–4,5× mais lento, bateria rápida 39–74 min em v

- **Evidência** (verificação: Confirmado):
  - `evidencias/comandos.tsv` → máquina: Windows 11, 8 CPU, 32 GB, dados em OneDrive
  - `docs/validacao_e2e.md (tabela de durações: 48 s, 1 min 52 s, 4 min 28 s; total 7 min 15 s)`
  - `evidencias/docker-stats.csv` → CPU do DW e memória Python longe dos limites; o tempo não é explicado por falta de memória
  - (+5 referências no registo da auditoria)
- **Impacto na nota:** Os tempos documentados no relatório (cap. 8) não se verificam noutra máquina do grupo; a análise crítica deve declarar a variabilidade e as causas prováveis (CPU/IO, Windows, dados em pasta sincronizada pelo OneDrive, pandas 3).
- **Impacto na apresentação:** Uma demonstração ao vivo que recarregue dados ou corra testes não cabe no tempo; a stack tem de estar pré-carregada.
- **Recomendação:** Medir e registar os tempos em cada máquina do grupo (tabela no cap. 8), colocar os CSV fora do OneDrive, perfilar `main_analise` (previsão/sensibilidade) e separar uma bateria de testes curta para uso diário.
- **Alternativa:** Aceitar os tempos e documentar «correr antes de dormir»; não investir em otimização antes de 20/12.
- **Trade-off:** Medir e documentar custa pouco e protege a defesa; otimizar o pipeline pode consumir dias por ganhos que o professor não avalia.
- **Esforço:** M · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Parcial. Os tempos de comandos.tsv confirmam-se, mas o título compara a bateria rápida com «4–7 min», valor que não encontrei na documentação: o registado é 20 min 38 s (H_guia_instalacao.md:162; cap8:141) e os 7 min 15 s de validacao_e2e.md:49 são o pipeline. A Tabela H.2 indica o ambiente de cada tempo, e as medições da auditoria são instáveis: o mesmo teste de idempotência da Fase 5 levou 195,6 s na corrida conjunta (i8) e 1 444 s isolado (t4), e comandos.tsv:34 anota «pouca memoria no sistema», o que contradiz a conclusão de que a memória não explica os tempos. O enunciado não fixa requisitos de desempenho e, mesmo com os tempos documentados, a demonstração já exigiria a stack pré-carregada: Baixa. *Reformulação:* Os tempos de execução variam muito com a máquina e o Anexo H não o declara: no Windows da auditoria, importação, factos e análise foram 3–4× mais lentos do que os tempos do ambiente de desenvolvimento da Tabela H.2, e a bateria rápida levou cerca de 31–39 min (conforme se incluam os testes de idempotência) contra 20 min 38 s no computador do grupo. Falta registar essa variabilidade e os requisitos de memória e disco; não é um defeito de desempenho do código.

##### B-04 · A3, A6, B · Baixa (proposta inicial: Média) — Não existe uma bateria de testes curta e independente dos dados reais: os 201 testes «rápidos» exigem as duas bases a correr, os 5 CSV (155 MB) e ≈35 min nesta máquina; 9 módulos de teste importam a configuração ao nível do módulo e rebentam na recolha sem `.env`

*Achados fundidos neste:* A3-05: Num clone limpo sem .env, 9 módulos de teste chamam carregar_config() na importação e a bateria 'rápida' termina em erros de recolha, não em skips; teste; A6-07: Regras de teste: a convenção existente é «testes de aceitação por fase», quase todos de integração contra as bases; o CLAUDE.md §4.2 pede também unitário

- **Evidência** (verificação: Confirmado):
  - `pytest.ini:5-10`
  - `tests/test_fase0_bases.py:9-10`
  - `evidencias/t3-rapida-f0-f1-f2.out … t10-rapida-f7.out` → 97/19/22/16/11/32 passed em 212 s + 1 032 s + 187 s + 160 s + 75 s + 222 s
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** O CLAUDE.md §4.2 pede testes unitários com fixtures pequenas e um hook antes de cada commit; com a bateria atual isso não é praticável, o que leva a saltar testes.
- **Impacto na apresentação:** Pergunta provável: «como testam uma transformação sem carregar 3 milhões de talões?»
- **Recomendação:** Criar marcador `unitario` com fixtures sintéticas para transformações, indicadores e métricas (sem base de dados) e usar só esse no hook de pré-commit; manter a bateria completa para PR/CI.
- **Alternativa:** Manter a estrutura atual e correr a bateria rápida apenas antes de cada PR, documentando-o.
- **Trade-off:** Os testes unitários exigem refatorar funções para receberem DataFrames (1–2 dias) mas dão feedback em segundos; a alternativa não custa nada mas mantém o ciclo de 35 minutos.
- **Esforço:** M · **Depende de decisão do grupo:** sim — O grupo adota uma bateria `unitario` com dados sintéticos para pré-commit (sim/não)?
- **Revisão adversarial:** Parcial. Confirmam-se os 9 módulos com CFG = carregar_config() ao nível do módulo, o ConfigError de src/config.py:103-110, os marcadores de pytest.ini:5-10 e a duração da bateria. Mas a afirmação de que não há bateria independente dos dados reais é inexata: test_fase4_google_trends.py:63-117 e test_fase5_analise.py:61-147 testam transformações e indicadores com DataFrames sintéticos (um teste chama-se «…_sintetico») e test_fase0_config.py correu 15 testes em 1,49 s; o que falta é poder selecioná-los, porque pytestmark = integracao vale para o módulo inteiro (em test_fase4 está na linha 133, depois desses testes). O enunciado não exige testes unitários e a bateria existente reforça a validação; é ergonomia de desenvolvimento face a uma regra interna: Baixa. *Reformulação:* Há testes unitários com dados sintéticos (Google Trends, indicadores, variáveis, configuração), mas não se conseguem correr à parte: estão em módulos marcados integracao ao nível do módulo e 9 módulos carregam o .env na importação. Falta um marcador «unitario» (ou ficheiros separados) para ter uma bateria de segundos utilizável num hook de pré-commit, como pedem os §4.2 e §8 do CLAUDE.md.

##### B-05 · B · Baixa (proposta inicial: Média) — Metabase sem perfis de utilização: um único utilizador (administrador), só os grupos predefinidos (Administrators, All Users), nenhuma coleção/grupo por perfil (gestor de categoria, stock e lojas, direção comercial, analista) e nenhum alerta ou subscrição configurado (SMTP ausente)

- **Evidência** (verificação: Confirmado):
  - `evidencias/metabase-api.md`
  - `src/metabase/provisionar.py:235-247 (seguranca: só afina os grupos genéricos)`
  - `docs/fase7_metabase.md:100-107 (tabela RSD → perfis, só em documento)`
- **Impacto na nota:** O entregável 4 exige perfis de utilização associados aos processos e o 7 um sistema de visualização por utilizador; hoje a associação perfil → dashboard existe só no texto. Os «alertas» são colunas e cartões, não notificações.
- **Impacto na apresentação:** Pergunta provável: «mostrem o que o gestor de categoria vê e como é alertado». Hoje só há a vista de administrador.
- **Recomendação:** Provisionar por código grupos e coleções por perfil (4 grupos, um utilizador de demonstração por perfil, permissões de leitura por coleção) e documentar que os alertas operacionais são cartões/colunas, com uma subscrição de exemplo se houver SMTP local (ex.: MailHog).
- **Alternativa:** Manter um utilizador e explicar os perfis apenas no relatório, com a matriz perfil × dashboard.
- **Trade-off:** Grupos e utilizadores de demonstração custam poucas horas e tornam a demo convincente; a alternativa é mais rápida mas deixa o entregável 4 só no papel.
- **Esforço:** M · **Depende de decisão do grupo:** sim — Criar grupos/utilizadores de demonstração por perfil no Metabase (sim/não)?
- **Revisão adversarial:** Parcial. A evidência da API confirma-se (1 utilizador, grupos Administrators e All Users, 0 alertas, 0 subscrições, sem SMTP) e seguranca() em provisionar.py:235-247 restringe em bloco os grupos não administradores. Mas o entregável 4 pede identificar e caracterizar perfis e associá-los aos processos, o que cap4_requisitos.md faz (Tabela 4.1 e matrizes perfil × processo e perfil × requisito em 4.6), e o entregável 7 não exige visualização «por utilizador», ao contrário do que o achado afirma. Os perfis de negócio são apresentados como propostos, sem utilizadores reais (cap4_requisitos.md:48), e a notificação está declarada como melhoria (cap9_analise_critica.md:86 e :144): Baixa. *Reformulação:* O Metabase tem só o administrador e os grupos predefinidos, sem grupos ou coleções por perfil nem subscrições, embora a Tabela 4.1 do relatório proponha acesso por perfil (ex.: gestor de categoria, dashboards 1 e 2, só leitura). O requisito do enunciado (identificar perfis e associá-los aos processos) está cumprido no capítulo 4; criar alguns grupos de demonstração aproximaria o sistema da proposta.

##### B-06 · A3, A6, B · Baixa (proposta inicial: Média) — A stack não admite uma segunda instância na mesma máquina sem alterar ficheiros do repositório: `container_name` fixos, portas 5433/5434 e nome de projeto `visuelle` no compose; seguir o README «à letra» colidiria com os laboratórios da UC (5433) — a auditoria precisou de um ficheiro override, de portas alteradas no .env e de COMPOSE_PROJECT_NAME

*Achados fundidos neste:* A3-01: Portas por omissão 5433/5434 e nomes fixos de contentor colidem com os laboratórios da UC e impedem uma segunda instância (ex.: -p zaza_auditoria); A6-01: Portas por omissão 5433 (DW) e 5434 (origem) colidem com a regra do CLAUDE.md §5 (laboratórios em 5432/5433; recomendação de portas como 55432)

- **Evidência** (verificação: Confirmado):
  - `docker/docker-compose.yml:11,17,36,56`
  - `.env.example:11,18`
  - `evidencias/comandos.tsv; evidencias/dcz-config.json; compose.override.yml (scratchpad)` → com -p zaza_auditoria + override, os testes de Docker passaram (name = zaza_auditoria sem -p, via COMPOSE_PROJECT_NAME no .env)
  - (+7 referências no registo da auditoria)
- **Impacto na nota:** Reprodutibilidade em máquinas do grupo onde correm os laboratórios; o CLAUDE.md §5 pede portas configuráveis fora de 5432/5433 e projeto Compose próprio.
- **Impacto na apresentação:** Risco prático no dia da apresentação se outro PostgreSQL ocupar a 5433.
- **Recomendação:** Remover `container_name` (ou derivá-lo de `${COMPOSE_PROJECT_NAME}`), mudar os valores por omissão de `.env.example` para portas livres (ex.: 55434/55433) e documentar `COMPOSE_PROJECT_NAME`.
- **Alternativa:** Manter e documentar no README o procedimento de override usado pela auditoria.
- **Trade-off:** Remover container_name é uma linha por serviço e não afeta o código (os testes usam nomes de serviço); mudar portas obriga a atualizar documentação e dashboards de exemplo.
- **Esforço:** S · **Depende de decisão do grupo:** sim — Alterar as portas por omissão (5433/5434) para portas fora das dos laboratórios (sim/não; quais)?
- **Revisão adversarial:** Parcial. Confirmam-se name: visuelle, os container_name fixos e as portas 5434/5433, com duas referências deslocadas: os container_name estão em docker-compose.yml:17,38,59 (36 e 56 são as chaves dos serviços) e as portas em .env.example:10,17 (não 11,18). O CLAUDE.md:92 pede portas configuráveis via .env e nome de projeto Compose próprio, o que já se verifica (docker-compose.yml:26,47; Tabela H.1); só o valor por omissão colide, e apenas com os contentores dos laboratórios ligados ao mesmo tempo. A 2.ª instância só foi necessária para a auditoria, e o código e os testes leem as portas da configuração e usam nomes de serviço, pelo que a correção é local: Baixa. *Reformulação:* A porta por omissão do DW (5433) coincide com a dos laboratórios da UC, contra o CLAUDE.md §5, e os container_name fixos impedem uma 2.ª instância na mesma máquina. As portas já são configuráveis no .env e o projeto Compose tem nome próprio: basta mudar os valores por omissão de .env.example e documentar COMPOSE_PROJECT_NAME.

##### B-08 · B · Baixa — Saída de consola com caracteres fora de cp1252 («—», «º», «→») fica corrompida quando redirecionada no Windows e scripts Python auxiliares sem UTF-8 explícito falham com UnicodeEncodeError

- **Evidência** (verificação: Confirmado):
  - `evidencias/integridade.out; evidencias/config.out` → os módulos do repositório não falharam, mas os registos ficam ilegíveis; os scripts da auditoria tiveram de correr com -X utf8
- **Impacto na nota:** Afeta os registos (logs) e a leitura de evidências em Windows; não afeta os dados.
- **Impacto na apresentação:** Saídas feias na consola durante a demo.
- **Recomendação:** Definir `PYTHONUTF8=1` no `.env.example`/README (ou `sys.stdout.reconfigure(encoding="utf-8")` no arranque dos módulos de linha de comandos).
- **Alternativa:** Evitar caracteres fora de ASCII nas mensagens de consola.
- **Trade-off:** A variável de ambiente resolve tudo de uma vez mas depende de cada utilizador a definir; alterar o código é definitivo.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

##### B-10 · A3, A6, B · Baixa — pgAdmin 4 não faz parte da stack (não há serviço no compose) e a ligação do pgAdmin desktop às bases da auditoria não foi verificada (sem interface gráfica); a ligação às duas bases foi verificada com psycopg2 e psql

*Achados fundidos neste:* A3-09: A stack Compose não inclui pgAdmin 4, a ferramenta de inspeção usada nos laboratórios (CLAUDE.md §5) e esperada pela área B do brief; A6-08: pgAdmin 4 (base recomendada no CLAUDE.md §5 e no brief, área B) não existe na stack; o Metabase entrou por decisão de uma linha (D3), sem ADR no formato 

- **Evidência** (verificação: Não verificado):
  - `docker/docker-compose.yml:13-78`
  - `evidencias/bd.out; criar_ro.sql via docker exec psql` → ligação OK a origem@localhost:15434 e dw@localhost:15433 (PostgreSQL 16.15, TZ=UTC)
  - `docker/docker-compose.yml:13-56`
  - (+5 referências no registo da auditoria)
- **Impacto na nota:** O CLAUDE.md §5 e o brief esperam pgAdmin (ferramenta das aulas); o Metabase entrou por decisão D3 de uma linha, sem ADR. Não é requisito do enunciado.
- **Impacto na apresentação:** O professor conhece pgAdmin; convém mostrar o modelo no pgAdmin desktop (host localhost, porta do DW, gssencmode=disable) ou justificar a escolha do Metabase.
- **Recomendação:** Documentar no README a ligação por pgAdmin desktop (host, porta, utilizador só de leitura) e escrever o ADR da escolha do Metabase; opcionalmente serviço pgAdmin no compose com perfil `--profile ferramentas`.
- **Alternativa:** Não acrescentar pgAdmin; justificar o Metabase no ADR.
- **Trade-off:** O serviço pgAdmin acrescenta 300 MB e um contentor; a documentação da ligação desktop custa 10 linhas.
- **Esforço:** S · **Depende de decisão do grupo:** sim — Acrescentar pgAdmin à stack ou apenas documentar a ligação desktop (qual)?
- **Revisão adversarial:** Não aplicável

##### B-11 · B · Sugestão — Arranque completo da stack e provisionamento do Metabase demoram: 123 s até `/api/health` responder, 307 s de provisionamento inicial, 2,1 s por cartão via API (SQL em 20–300 ms); a demonstração ao vivo exige a stack previamente arrancada e provisionada

- **Evidência** (verificação: Confirmado):
  - `evidencias/comandos.tsv (m2-up-metabase 3,4 s; m3-espera-health 123 s; m4-provisionar 307 s; m6 124 s)` → healthy após 123 s; 43 cartões
  - `evidencias/metabase-api.md; evidencias/m8-query-execution.out` → 2.ª execução por cartão 2 120–2 236 ms via API; running_time p95 25–251 ms
- **Impacto na nota:** Nenhum na nota; relevante para o roteiro da apresentação.
- **Impacto na apresentação:** Arrancar a stack no início da apresentação consumiria 5–8 minutos.
- **Recomendação:** Roteiro de demo com stack pré-arrancada, dashboards abertos em separadores e consultas aquecidas; registar os tempos no cap. 8.
- **Alternativa:** Demonstrar com capturas de ecrã (já versionadas) e sem stack ao vivo.
- **Trade-off:** A stack ao vivo é mais convincente; as capturas são à prova de falhas.
- **Esforço:** S · **Depende de decisão do grupo:** não
- **Revisão adversarial:** Não aplicável

---

## 6. Hipóteses: confirmadas, parciais e refutadas

As nove hipóteses vinham de uma comparação de propostas feita antes da implementação e foram tratadas como afirmações a testar. O auditor avaliou cada uma com evidência do repositório e das bases; um revisor independente argumentou depois o estado oposto. O estado final é o do auditor, exceto quando a revisão trouxe evidência que o mudou (indicado na tabela).

| ID | Hipótese (resumo) | Estado final | Avaliação inicial | Revisão independente | Reformulação |
|---|---|---|---|---|---|
| H1 | falta ML de deteção precoce com rótulos e antecedência | **Parcial** | Parcial | Parcial (concorda) | Existe um modelo explícito de ML para deteção precoce ao nível do produto (HistGradientBoosting aos 14 dias do lançamento, alerta pelo percentil 90 das previsões do treino, avaliado em 4 cortes trimestrais de 2019 com WA… |
| H2 | falta origem móvel, sMAPE e MASE | **Parcial** | Parcial | Parcial (concorda) | O backtesting com origem móvel existe (origens semanais desde 2019-01-07 com reajuste mensal em janela expansiva só com alvos terminados; ETS reajustado em cada origem; 4 cortes trimestrais no nível produto) e o MASE est… |
| H3 | comparar com o artigo exige o protocolo SO-fore | **Confirmada** | Confirmada | Confirmada (concorda) | Correto como afirmação metodológica. O repositório não faz a comparação nem afirma comparabilidade (0 ocorrências de SO-fore ou de «resultados publicados» nos capítulos), por isso não há uma afirmação inválida a corrigir… |
| H4 | falta a velocidade (streaming/CDC) | **Confirmada** | Confirmada | Confirmada (não concorda) | Não há streaming nem CDC: a carga é incremental simulada por data de referência e watermark. A decisão está justificada (D6; cap. 1, 6 e 9), com o CDC descrito como alternativa de produção. O que falta é o enquadramento … |
| H5 | normalizar pelo sortido | **Parcial** | Refutada | Parcial (não concorda) | A normalização por par produto×loja ativo está implementada na intensidade, que é a base do crescimento homólogo, dos alertas de anomalia e da previsão por atributo. Mas o momentum e a aceleração usam no numerador os tal… |
| H6 | Trends e meteorologia são estruturados | **Confirmada** | Confirmada | Confirmada (não concorda) | Correto. O repositório classifica o Google Trends como estruturado (D2, `docs/decisoes.md:11`); a meteorologia não chega a ser classificada porque foi excluída (D10). A classificação errada estava na proposta inicial em … |
| H7 | faltam áreas operacionais e plano de requisitos | **Parcial** | Parcial | Parcial (concorda) | A análise das áreas operacionais existe (cap. 4, Tabela 4.9: recursos, serviços, informação, integração), embora a integração no sistema de informação global seja tratada de forma fraca. O plano de levantamento de requis… |
| H8 | NoSQL reforçaria a variedade | **Parcial** | Parcial | Parcial (concorda) | Só reforça a variedade se houver dados semiestruturados para guardar; hoje todas as fontes são CSV, e um NoSQL vazio seria cosmético. Se o grupo integrar reviews (JSONL) ou posts simulados, um armazenamento de documentos… |
| H9 | filtrar reviews; ligação por atributo é pressuposto | **Confirmada** | Confirmada | Confirmada (não concorda) | Correta como condição. As reviews da Amazon não são usadas nem mencionadas no repositório (0 ocorrências de «Amazon» nos documentos e no código); só existem nas propostas iniciais. Se forem integradas, a filtragem por ca… |

Contagem final: Confirmada: 4, Parcial: 5.

### H1 — Parcial

*Hipótese:* Falta um modelo explícito de ML para deteção precoce, com rótulos de tendência emergente e medida de antecedência. Z-score e Isolation Forest só detetam anomalias.

*O que é verdade:* Existe um modelo explícito de ML para deteção precoce ao nível do produto (HistGradientBoosting aos 14 dias do lançamento, alerta pelo percentil 90 das previsões do treino, avaliado em 4 cortes trimestrais de 2019 com WAPE, Spearman, precisão top-10%, precisão e cobertura dos alertas). O que falta é o resto da hipótese: não há rótulos de tendência emergente ao nível do atributo nem uma medida de antecedência; o z-score robusto deteta anomalias e não antecipa (não há Isolation Forest).

*Evidência:*
- `src/analise/deteccao_precoce.py:1-19,62-87` — «Deteção precoce por produto (D+14) … Alerta: classe 'aceleracao_forte' se a previsão >= percentil 90 das previsões do treino»
- `src/analise/variaveis.py:6-8` — «origem = lançamento + 14 dias … alvo = unidades fidelizadas em [origem, origem + 70 dias)»
- `src/analise/indicadores.py:16-17` — «zscore_anomalia … alerta |z| >= 3»
- `docs/auditoria_fase8.md §7` — «precisão dos alertas 37,5%, cobertura 65,8%»

*Consequência para o plano:* Não é preciso criar um modelo de raiz: enquadrar a deteção precoce em dois níveis, medir a antecedência e reportar precisão/recall dos alertas (achado H-01, esforço M). Um classificador de tendência emergente por atributo é opcional e depende de decisão do grupo.
*Achados relacionados:* H-01, H-02

*Revisão independente:* estado sugerido Parcial; concorda com a reformulação. Argumentando o oposto: «Refutada» não resiste, porque a hipótese também pede rótulos de tendência emergente e uma medida de antecedência e nenhum dos dois existe (0 ocorrências de «antecedência» ou «emergente» no relatório); «Confirmada» também não, porque há um modelo explícito de ML por produto, com origem móvel, linha de base ingénua e avaliação do alerta como classificador (precisão 37,5% e cobertura 65,8%, recalculadas no DW). A reformulação está correta, incluindo a ausência de Isolation Forest (0 ocorrências em src, database e relatório). Ressalva para o plano: a consequência «reportar precisão/recall dos alertas» já está cumprida ao nível do produto (cap. 7:297-312; dashboard 2 por corte), pelo que o trabalho restante é a antecedência e a avaliação dos alertas por z-score; a única análise de antecedência existente é a escolha de D+14 depois de ver que 7 dias não davam ganho (cap. 7:290), e deve ser explicada.

### H2 — Parcial

*Hipótese:* Falta backtesting com origem móvel e faltam as métricas sMAPE e MASE.

*O que é verdade:* O backtesting com origem móvel existe (origens semanais desde 2019-01-07 com reajuste mensal em janela expansiva só com alvos terminados; ETS reajustado em cada origem; 4 cortes trimestrais no nível produto) e o MASE está implementado com a escala do sazonal ingénuo. Só falta o sMAPE (e o RMSE, que a hipótese não refere).

*Evidência:*
- `src/analise/previsao.py:19-23,92-109,121-139` — «OLS em janela expansiva, reajustadas no início de cada mês (corte) só com pares origem/alvo cujo alvo já terminou no corte»
- `src/analise/avaliacao.py:3-13` — «MASE média de |ŷ - y| / escala; escala = média de |y_s - y_s-52| das semanas terminadas antes da origem»

*Consequência para o plano:* Acrescentar sMAPE e RMSE às métricas (esforço S) ou justificar a sua ausência; nenhum trabalho de backtesting adicional.
*Achados relacionados:* C1-08

*Revisão independente:* estado sugerido Parcial; concorda com a reformulação. O oposto «Confirmada» não resiste: há origem móvel nos dois níveis (produto: 4 cortes trimestrais com treino só de produtos cujo alvo terminou antes do corte; atributo: origens semanais desde 2019-01-07, regressões reajustadas no início de cada mês em janela expansiva só com alvos terminados, ETS reajustado em cada origem) e o MASE está implementado com a escala do sazonal ingénuo anterior à origem. O oposto «Refutada» também não: o sMAPE (e o RMSE) não existe no código, nas consultas nem no relatório, e a ausência não é justificada. Concordo com a reformulação. Se o grupo optar por não acrescentar o sMAPE, há um argumento disponível: o MAE é calculado na escala log(intensidade + 0,05), o que já o torna um erro relativo, e o sMAPE é instável com valores nulos ou pequenos; a reutilização das origens de 2019 da análise exploratória (cap. 7:289) é uma questão de independência da avaliação, não de existência do backtesting.

### H3 — Confirmada

*Hipótese:* Comparar com os resultados publicados exige replicar o protocolo SO-fore; a previsão por categoria é outra tarefa.

*O que é verdade:* Correto como afirmação metodológica. O repositório não faz a comparação nem afirma comparabilidade (0 ocorrências de SO-fore ou de «resultados publicados» nos capítulos), por isso não há uma afirmação inválida a corrigir. O modelo por produto tem uma estrutura análoga ao SO-fore 2-10 (14 dias observados → 70 dias previstos), mas com outra fonte (talões), outro grão (produto, todas as lojas) e outra divisão de teste.

*Evidência:*
- `grep -rniE "so-fore|2-10|resultados publicados" docs/relatorio/cap*.md` → 0 ocorrências
- `src/analise/variaveis.py:24` — «DIAS_ORIGEM, DIAS_ALVO = 14, 70»

*Consequência para o plano:* Explicar no cap. 9 porque os números não são comparáveis; replicação do protocolo opcional (achado H-03, depende de decisão).
*Achados relacionados:* H-03

*Revisão independente:* estado sugerido Confirmada; concorda com a reformulação. O oposto («Refutada») exigiria que uma comparação com os números do artigo fosse válida sem replicar o protocolo, o que não é o caso: o WAPE de séries agregadas por produto (todas as lojas, talões de clientes fidelizados) não é comparável com o de séries item × loja do relatório de vendas, e o repositório não faz essa comparação (0 ocorrências de SO-fore, stfore ou de resultados dos autores nos capítulos). Concordo com a reformulação, incluindo a analogia D+14 → 70 dias com o SO-fore 2-10. Acrescento um dado útil para a decisão H-03: os ficheiros da divisão oficial (stfore_*.csv) estão disponíveis mas não são importados (D8), e uma replicação teria, em princípio, de usar as séries item × loja do sales.csv, que a regra C1 exclui dos modelos por ser um subconjunto selecionado — seria uma experiência de referência isolada, com essa ressalva escrita.

### H4 — Confirmada

*Hipótese:* Falta a componente de velocidade, alinhada com os labs (ex.: replay em streaming/CDC com Kafka/Redpanda + Debezium sobre PostgreSQL).

*O que é verdade:* Não há streaming nem CDC: a carga é incremental simulada por data de referência e watermark. A decisão está justificada (D6; cap. 1, 6 e 9), com o CDC descrito como alternativa de produção. O que falta é o enquadramento dos 5 V no relatório, onde a velocidade teria de aparecer como emulada.

*Evidência:*
- `docs/decisoes.md:15 (D6)` — «Carga incremental simulada por data de negócio … Não é CDC … CDC real … é apresentado como alternativa de produção»
- `src/main_etl.py:10-13` — «Carga incremental SIMULADA (decisão D6 — não é CDC)»
- `docs/relatorio/cap3_planeamento.md:159` — «Ficaram de fora, por não haver necessidade concreta: MongoDB, Spark, Kafka …»

*Consequência para o plano:* Decisão do grupo: acrescentar um replay das compras em streaming/CDC (custo L) ou justificar a ausência no enquadramento dos 5 V (custo S).
*Achados relacionados:* C1-01

*Revisão independente:* estado sugerido Confirmada; não concorda com a reformulação. O oposto («Refutada») não resiste: a carga incremental é idempotente e bem controlada, mas é um processo em lotes sobre ficheiros históricos, e o próprio relatório diz que não é tempo real nem CDC. Concordo com o estado, não com a forma: a reformulação do auditor omite que a decisão já está justificada em quatro sítios (D6, cap. 1, cap. 6, cap. 9) e pressupõe um «enquadramento dos 5 V» que o relatório não tem, o que muda a natureza e o custo da ação.
*Reformulação alternativa proposta:* Não há componente de velocidade implementada: a carga é incremental, em lotes, simulada por data de referência e watermark (D6), e o relatório exclui do âmbito a «carga em tempo real e captura de alterações (CDC)» (cap. 1:109). A decisão está documentada e comparada com a alternativa de produção (cap. 6.2, Tabela 6.4; cap. 9:146), e a referência das aulas usada no relatório é o CDC por trigger da PL04 — a ligação a Kafka/Redpanda + Debezium vem da comparação de propostas e não está verificada. O enunciado não exige streaming, mas enquadra o caso em big data, e o relatório não discute os 5 V nem usa a expressão «big data» (0 ocorrências nos capítulos): a justificação da velocidade tem de ser escrita de raiz, quer se acrescente um replay em streaming/CDC (custo L), quer não (custo S).

*Decisão do auditor sobre a revisão:* Reformulação completada com a justificação já existente (D6, cap. 1, 6 e 9), como sugerido na revisão.

### H5 — Parcial

*Hipótese:* As métricas de tendência têm de ser normalizadas pelo sortido (vendas por par produto-loja ativo, sell-through).

*O que é verdade:* A normalização por par produto×loja ativo está implementada na intensidade, que é a base do crescimento homólogo, dos alertas de anomalia e da previsão por atributo. Mas o momentum e a aceleração usam no numerador os talões de todos os pares do atributo (limitação I72), e o sell-through só existe como variável da deteção por produto (venda_sobre_stock), não como métrica de tendência por atributo.

*Evidência:*
- `src/analise/indicadores.py:9,98` — «intensidade i_s = unidades nos pares ativos / pares ativos (só com >= 30 pares ativos)»
- `src/analise/painel.py:3-5,119-125` — «par ativo … sensibilidade: desfasamento 0/7/14 dias x 8/12/16 semanas»
- `src/analise/variaveis.py:109` — «p["venda_sobre_stock"] = total / p["stock_inicial"].clip(lower=1)»

*Consequência para o plano:* Nada a implementar; explicar a normalização na apresentação (é um ponto forte).
*Achados relacionados:* —

*Revisão independente:* estado sugerido Parcial; não concorda com a reformulação. Argumentando o oposto ao «Refutada» do auditor: a aceleração, um dos indicadores que o enunciado nomeia, não é uma intensidade por par ativo em sentido estrito, e o sell-through, que a hipótese nomeia, não entra nas métricas por atributo — a evidência resiste só em parte, por isso «Parcial». A afirmação do auditor de que a intensidade é a base da aceleração é imprecisa: a aceleração usa taxas de talões diários de todos os pares sobre a média de pares ativos. Nota de coerência: o auditor avalia H5 como lacuna (Refutada) e H3, H6 e H9 como afirmações (Confirmadas, sem lacuna no repositório); convém explicitar o critério para o grupo ler os estados da mesma forma.
*Reformulação alternativa proposta:* Como lacuna, verifica-se só em parte, de forma residual e documentada. A normalização pelo sortido existe onde mais importa: a intensidade (unidades dos talões nos pares ativos ÷ pares ativos, só com ≥ 30 pares; par ativo definido a partir da 1.ª reposição, independente das vendas, com as semanas sem venda) é a base do crescimento homólogo, do z-score e do alvo da previsão por atributo, com sensibilidade da definição de par ativo (correlação ≥ 0,84 com a base). Ficam duas lacunas pequenas: o momentum e a aceleração — a «aceleração da procura» do enunciado — têm no numerador os talões de todos os pares do atributo e no denominador só os pares ativos (limitação I72/B1, documentada; cerca de 30% das unidades ficam fora das janelas ativas); e o sell-through só existe como variável da deteção por produto (venda_sobre_stock), não como métrica de tendência por atributo. Ação: explicar a normalização na apresentação (ponto forte), preparar a resposta à limitação I72 e justificar a ausência do sell-through por atributo (ou acrescentá-lo, esforço S).

*Decisão do auditor sobre a revisão:* Aceite a revisão: «Refutada» passou a «Parcial» por coerência de critério com H3, H6 e H9 e pela limitação I72 do numerador do momentum.

### H6 — Confirmada

*Hipótese:* Google Trends e meteorologia em CSV são dados estruturados, não semiestruturados.

*O que é verdade:* Correto. O repositório classifica o Google Trends como estruturado (D2, `docs/decisoes.md:11`); a meteorologia não chega a ser classificada porque foi excluída (D10). A classificação errada estava na proposta inicial em PDF. A consequência é que todas as fontes integradas são estruturadas (C2b-01).

*Evidência:*
- `docs/decisoes.md:13 (D2)` — «Classificada como dados estruturados (tabela numérica termo×semana)»
- `data/sources/README.md` — «vis2_gtrends_data.csv — Google Trends — fonte externa de dados estruturados»

*Consequência para o plano:* Nenhuma correção de classificação; a variedade estrutural é uma decisão do grupo (C2b-01).
*Achados relacionados:* C2b-01

*Revisão independente:* estado sugerido Confirmada; não concorda com a reformulação. O oposto («Refutada») não resiste: os dois ficheiros são tabelas CSV de esquema fixo. A reformulação do auditor tem duas imprecisões menores: diz que o repositório classifica os dois ficheiros (a meteorologia está excluída e não é classificada) e situa D2 na linha 13 de decisoes.md (está na 11). Falta-lhe também o argumento do cap. 1:103, que é a defesa do requisito de fonte de natureza distinta.
*Reformulação alternativa proposta:* Correto como facto, sem correção a fazer no repositório. Só o Google Trends é integrado e está classificado como estruturado (D2; data/sources/README.md:13), com o argumento explícito de que cumpre a «natureza distinta» pela origem, pelo canal, pelo grão e pela semântica, não pelo formato (cap. 1:103). A meteorologia não é usada (D10; README:15) e, por isso, não é classificada. A classificação errada estava na proposta inicial. Consequência: todas as fontes integradas são estruturadas (C2b-01), e o argumento do cap. 1:103 é o que o grupo tem de saber defender.

*Decisão do auditor sobre a revisão:* Corrigida a linha de D2 (11) e acrescentado que a meteorologia não é classificada no repositório.

### H7 — Parcial

*Hipótese:* Faltam a análise das áreas operacionais e o plano de levantamento de requisitos.

*O que é verdade:* A análise das áreas operacionais existe (cap. 4, Tabela 4.9: recursos, serviços, informação, integração), embora a integração no sistema de informação global seja tratada de forma fraca. O plano de levantamento de requisitos (geral e por processo) não existe: o cap. 4 descreve o método seguido a posteriori.

*Evidência:*
- `docs/relatorio/cap4_requisitos.md:184-191` — «Coleção e gestão de categoria … Logística e reposição … Rede de lojas … Direção … Sistemas de informação e dados»
- `analise/areas/C2a.json (C2a-01) e analise/areas/C1.json (C1-04)` → plano de levantamento ausente; integração no SI fraca

*Consequência para o plano:* Escrever o plano de levantamento de requisitos (técnicas, fontes, participantes, calendário, por processo) e reforçar a integração no SI (achados C2a-01, C1-04).
*Achados relacionados:* C2a-01, C1-04

*Revisão independente:* estado sugerido Parcial; concorda com a reformulação. O oposto «Confirmada» não resiste: as áreas operacionais existem na Tabela 4.9, com as quatro dimensões que o enunciado pede (recursos, serviços, informação, integração). O oposto «Refutada» também não: o 4.1 descreve o método seguido (análise documental e dos dados, sem entrevistas) e assume que RO, RC e RM foram formalizados depois da implementação; a Tabela 4.6 agrupa requisitos por processo, mas não há um plano (técnicas, participantes, calendário) geral nem por processo, que é o que o entregável 4 pede. A coluna «Integração no sistema» trata a ligação ao sistema analítico e não ao sistema de informação global da organização, o que confirma a fragilidade apontada pelo auditor.

### H8 — Parcial

*Hipótese:* Um armazenamento NoSQL para reviews e JSON reforçaria a variedade.

*O que é verdade:* Só reforça a variedade se houver dados semiestruturados para guardar; hoje todas as fontes são CSV, e um NoSQL vazio seria cosmético. Se o grupo integrar reviews (JSONL) ou posts simulados, um armazenamento de documentos justifica-se; o JSONB do PostgreSQL é uma alternativa sem serviço novo (já usado em ctl.quarentena).

*Evidência:*
- `docs/decisoes.md:12 (D3)` — «sem MongoDB, Spark, Kafka nem orquestradores dedicados»
- `database/dw/02_ctl.sql (ctl.quarentena.registo jsonb)` — «registo jsonb NOT NULL»

*Consequência para o plano:* Depende da decisão sobre a fonte semi/não estruturada (C2b-01); se sim, escolher entre MongoDB e JSONB com ADR.
*Achados relacionados:* C2b-01

*Revisão independente:* estado sugerido Parcial; concorda com a reformulação. O oposto «Confirmada» só valeria se houvesse dados semiestruturados para guardar: hoje todas as fontes integradas são CSV, o âmbito exclui dados não estruturados (cap. 1:108) e o MongoDB (D3), e as reviews nunca foram integradas. O oposto «Refutada» também não resiste por inteiro: com reviews (JSONL) integradas, um armazenamento de documentos mostraria o tratamento de dados semiestruturados. A variedade é uma propriedade dos dados, não do armazenamento, e o PostgreSQL já usa JSONB no esquema ctl; a reformulação do auditor capta bem esta condição e a alternativa sem serviço novo.

### H9 — Confirmada

*Hipótese:* As reviews da Amazon devem ser filtradas antes de carregar (ex.: Amazon_Fashion ou só 2016–2019). A ligação por atributo é um pressuposto a documentar.

*O que é verdade:* Correta como condição. As reviews da Amazon não são usadas nem mencionadas no repositório (0 ocorrências de «Amazon» nos documentos e no código); só existem nas propostas iniciais. Se forem integradas, a filtragem por categoria e por período (2016–2019) antes da carga é necessária pelo volume e a ligação ao catálogo só pode ser por atributo, a documentar como pressuposto.

*Evidência:*
- `docs/relatorio/cap3_planeamento.md:159` — «Ficaram de fora … MongoDB, Spark, Kafka, processamento de imagens e geração de dados sintéticos»
- `TP/Propostas_Tema_TP/Comparacao_propostas.md §4 (Amazon_Fashion 1,05 GB; Clothing_Shoes_and_Jewelry 27,8 GB, fonte secundária)` → volumes citados, não verificados pela auditoria

*Consequência para o plano:* Só se aplica se o grupo decidir integrar reviews (decisão D-01 da secção 9).
*Achados relacionados:* C2b-01

*Revisão independente:* estado sugerido Confirmada; não concorda com a reformulação. O oposto («Refutada») não resiste: nada no repositório ou nos materiais contraria a necessidade de filtrar antes de carregar, nem o caráter de pressuposto da ligação por atributo, que é a única possível sem chaves comuns. A evidência do auditor para «as reviews não são usadas» está, porém, mal apontada: o cap. 3:159 lista MongoDB, Spark, Kafka, imagens e dados sintéticos, não reviews, e D3/D10 também não as referem. Vale a pena registar uma decisão explícita sobre as reviews, que vinham da proposta inicial e saíram do âmbito sem registo.
*Reformulação alternativa proposta:* Correta como recomendação condicional, não testável no repositório: as reviews da Amazon nunca entraram no âmbito implementado — não há nenhuma referência à Amazon na documentação nem uma decisão que as exclua explicitamente; o cap. 1:108 exclui «dados não estruturados» em geral e D10 exclui comentários sintéticos. Se forem integradas, filtrar por categoria e por período antes da carga e documentar a ligação por atributo (categoria, cor, tecido) como pressuposto, como a secção 6 do CLAUDE.md do grupo já fixa. Os volumes citados (Amazon_Fashion 1,05 GB; Clothing_Shoes_and_Jewelry 27,8 GB) vêm da comparação de propostas e não foram verificados.

*Decisão do auditor sobre a revisão:* Corrigida a evidência: o cap. 3 não refere reviews; o repositório nunca as considerou.

---

## 7. Organização proposta do repositório

### 7.1 Princípios

1. **Não mexer no que funciona sem ganho para a entrega.** O código em `src/`, o SQL em `database/` e os testes ficam onde estão; a reorganização é sobretudo da documentação e dos scripts de apoio.
2. **Separar o sistema do material de apoio.** Hoje `docs/` tem 981 linhas de código executável e registos de execução (achado A1-01); o que é ferramenta passa para `tools/`, o que é histórico passa para `docs/historico/`.
3. **Estrutura exigida pelo `CLAUDE.md`** (achado A5-03): `docs/decisoes/`, `docs/diario.md`, `docs/ideias.md`, `docs/rastreabilidade.md`, `docs/apresentacao/` e `docs/enunciado/`.
4. **Fontes no Git, artefactos gerados fora** (achado A4-03): o PDF e o DOCX do relatório passam a releases; as figuras PNG necessárias ao Markdown ficam.
5. **Mover com `git mv`, um PR por passo, sem reescrever o histórico.**

### 7.2 Árvore-alvo

```
Engenharia-de-Sistemas-de-Dados/
├── .gitattributes                 NOVO: * text=auto; *.sh/*.sql/*.py/*.bpmn eol=lf; *.png *.pdf *.docx *.xlsx binary  (A4-05)
├── .gitignore                     ALTERADO: dados (**/*.csv fora de resultados, *.parquet, *.zip, images/), intermediários da montagem, node_modules (A4-02)
├── .github/workflows/ci.yml       NOVO: ruff + testes unitários sem base de dados em cada PR (J-03, B-04)
├── .claude/                       NOVO (opcional, secção 10): settings.json (hook), skills/verify, skills/registar-decisao
├── CLAUDE.md                      MOVIDO para dentro do repositório (hoje está em TP/, fora do Git), com as alterações da secção 13
├── README.md                      ATUALIZADO: estado real, ZAZA, guia rápido, ligações para docs/ (A5-02)
├── requirements.txt               mantém intervalos (instalação flexível)
├── requirements.lock              NOVO: versões exatas do ambiente validado (B-02)
├── docker/docker-compose.yml      ALTERADO: sem container_name; portas por omissão fora das dos laboratórios (B-06)
├── data/
│   ├── sources/                   README (com proveniência dos dados, K-01) + manifesto SHA-256
│   └── landing/gtrends/.gitkeep   NOVO (B-01)
├── database/{sources,dw,queries}/ sem alterações
├── src/                           sem alterações estruturais
├── tests/
│   ├── unitarios/                 NOVO: testes com dados sintéticos, marcador `unitario` (B-04)
│   └── test_faseN_*.py            sem alterações
├── analise_exploratoria/          RENOMEADO de notebooks/analise_exploratoria (são scripts .py, A1-06)
├── tools/                         NOVO: apoio fora do sistema
│   ├── relatorio/                 montar.py, render.py, folhas.py, gerar_*.py, render_bpmn.js (de docs/relatorio/montagem e figuras) + requirements-relatorio.txt (A2-03)
│   └── auditoria_fase8/           a1–a7 e e2e/ (de docs/auditoria/), marcados «evidência histórica, não reexecutável» (A1-03)
├── modelos/                       mantida (reservada) ou removida; decidir (A1-05)
└── docs/
    ├── enunciado/                 PDF do enunciado (ou ligação, se o grupo preferir não versionar material do docente) (C1-06)
    ├── decisoes/                  ADR-NNNN-*.md aceites + README.md (índice); decisoes.md antigo vai para historico/
    ├── diario.md                  uma entrada por sessão (continua registo_progresso.md, que passa a historico/)
    ├── ideias.md                  propostas à espera de aprovação (CLAUDE.md §4.1)
    ├── rastreabilidade.md         requisito → componente → evidência → secção do relatório (C1-03; esqueleto no Anexo C)
    ├── apresentacao/              notas.md, perguntas-dificeis.md (secção 11), roteiro-demo.md
    ├── auditoria/                 relatórios de auditoria (este e futuros), adr-rascunhos/, evidencias/
    ├── fases/                     fase0…fase7, plano_implementacao, validacao_e2e, auditoria_fase8 (documentação técnica por fase)
    ├── relatorio/                 capítulos e anexos em Markdown + figuras (.mmd/.bpmn/.png); sem PDF/DOCX gerados
    └── historico/                 proposta_tecnica, contexto_novo_chat, indice_proposto, revisões e correções de fase (superados)
```

### 7.3 Justificação dos pontos principais

| Mudança | Porquê | Alternativa | Trade-off |
|---|---|---|---|
| `tools/` para scripts de apoio | o código do sistema fica só em `src/`; os scripts de auditoria interna e de montagem deixam de se confundir com documentação | manter em `docs/` com um README que os identifique | mover exige atualizar referências no relatório (≈ 10 ocorrências) |
| `docs/fases/` e `docs/historico/` | o leitor (e o professor) encontra primeiro o que está em vigor | manter tudo em `docs/` com avisos no topo dos ficheiros superados | mais pastas, menos ambiguidade |
| PDF/DOCX fora do Git (releases) | 93% do tamanho atual; cada regeneração soma 20+ MB ao histórico | Git LFS | releases não exigem instalar nada; LFS mantém tudo no repositório mas tem quotas |
| `CLAUDE.md` dentro do repositório | as regras passam a ser versionadas e partilhadas pelos 5 | manter fora (só na máquina de quem o escreveu) | dentro, qualquer alteração passa por PR |
| `tests/unitarios/` + CI | feedback em segundos e verificação em cada PR (CLAUDE.md §4.2) | só a bateria atual antes de cada entrega | 1–2 dias de trabalho; reduz o risco quando cinco pessoas mexem no código |

### 7.4 Migração em passos pequenos e seguros

Cada passo é um PR independente, revisto por outro membro, com o teste indicado; nenhum reescreve o histórico.

1. **Higiene (≤ 1 h).** `.gitattributes`; `.gitignore`; `data/landing/gtrends/.gitkeep`; `git rm --cached` do PDF e do DOCX provisórios (ficam no disco) e publicação como release `v0.1-relatorio-provisorio`. *Teste:* clone novo + `pytest tests/test_fase0_config.py` (15/15).
2. **Estrutura documental (≈ 2 h).** Criar `docs/decisoes/` (com os ADR aprovados a partir de `docs/auditoria/adr-rascunhos/`), `docs/diario.md`, `docs/ideias.md`, `docs/rastreabilidade.md` (Anexo C), `docs/apresentacao/` e `docs/enunciado/`. *Teste:* verificação de ligações (`grep` dos caminhos citados).
3. **Mover scripts e documentos (≈ 2 h).** `git mv` para `tools/`, `docs/fases/`, `docs/historico/` e `analise_exploratoria/`; atualizar referências no README e nos capítulos. *Teste:* `python tools/relatorio/montar.py` volta a gerar o Markdown consolidado; `grep` sem caminhos antigos.
4. **Renomeação ZAZA na narrativa e na interface (≈ 1 dia, decisão D-04).** Capítulos, README, textos e credenciais de demonstração do Metabase; identificadores técnicos `visuelle_*` mantidos (ADR-R-0017). *Teste:* `provisionar` + `verificar_fase7` 12/12 + `pytest tests/test_fase7_metabase.py`.
5. **Ambiente (≈ 2 h, decisão D-07).** `requirements.lock`; portas por omissão 55434/55433/53000 (ou outras fora dos laboratórios); sem `container_name`. *Teste:* clone limpo + pipeline do README + bateria rápida.
6. **Testes unitários e CI (1–2 dias, decisão D-08).** `tests/unitarios/` para indicadores, variáveis, métricas e transformações; workflow com ruff e esses testes. *Teste:* a própria CI verde num PR.

### 7.5 Fluxo de trabalho no Git

- Proteger `main`: só por PR, com pelo menos uma revisão de outro membro e sem push direto (achado A4-01).
- Ramos curtos por tarefa (`relatorio/cap4-requisitos`, `etl/vista-loja`, `docs/adr-0003`), um PR por tarefa, fundidos com *merge commit* para manter a autoria por alteração.
- Mensagens de commit em português, no imperativo, com referência ao achado ou à decisão (`D-04`, `C2a-01`).
- Acrescentar o 5.º membro como colaborador (o GitHub tem 4 contas para 5 pessoas; achado A4-07).
- Etiquetas (*tags*) nos marcos: `v0.9-codigo-congelado` (13/12) e `v1.0-entrega` (19/12).

---

## 8. Plano de avanço até 20/12/2026

> **Adenda de 2026-11-09 (posterior à entrega deste relatório).** Diogo Borges passa a fazer todo o trabalho restante. A divisão por membros da secção 8.3 e os ensaios por componente deixam de se aplicar; os marcos e o caminho crítico mantêm-se. Decisões do mesmo dia: D-10 confirmada (CSV obtidos pelo formulário oficial); reviews da P-01 em MongoDB (`docs/decisoes/ADR-0019-reviews-amazon-mongodb.md`); C2a-01 e N-01 iniciados (capítulo 4, secção 4.1, e `docs/apresentacao/`). Registo em `docs/ideias.md` e `docs/diario.md`.

### 8.1 Estado face ao calendário

O sistema técnico está essencialmente construído e reproduzível (secção 3): faltam seis semanas e o trabalho restante é sobretudo de **decisão de âmbito, explicação e conformidade formal do relatório**, mais três adições técnicas pequenas a médias (fonte não estruturada, métricas da deteção, vista por loja), se o grupo as aprovar. Marcos fixos: **código congelado a 13/12** (domingo), **relatório final a 18/12** (sexta), **envio a 19/12** (sábado), 20/12 como margem.

### 8.2 Plano semanal

| Semana | Objetivos | Tarefas (achados/decisões) | Critério de «pronto» |
|---|---|---|---|
| **S1 · 9–15 nov** | decidir e preparar | reunião de decisões D-01, D-02, D-03, D-04, D-10, D-11, D-14; pedir ao docente o modelo do relatório e esclarecer a variedade esperada; PR de higiene (secção 7.4, passo 1); aprovar os ADR retroativos sem dependências (0001, 0002, 0004, 0006–0009, 0013); corrigir o estado «RM1 parcial» (C2c-01) | decisões registadas em ADR/diário; modelo do docente pedido; `main` protegido; 5 colaboradores |
| **S2 · 16–22 nov** | fechar lacunas do relatório que não dependem de código | plano de levantamento de requisitos (C2a-01); enquadramento big data e 5 V (C1-01); pressupostos explícitos (C2c-02); áreas operacionais e integração no SI (C1-04); estrutura documental (passo 2); ZAZA na narrativa (passo 4, D-04); arranque de D-01 (imagens) | cap. 1, 2, 4 revistos; `rastreabilidade.md` com todos os requisitos |
| **S3 · 23–29 nov** | adições técnicas | D-01 (fonte não estruturada, ADR + testes); D-03 (antecedência e avaliação dos alertas); D-09 (sMAPE/RMSE); D-07 (lock, portas); D-12 (vista por loja) | testes verdes num clone limpo; números novos no DW |
| **S4 · 30 nov–6 dez** | integrar e explicar | capítulos 5–8 com alternativas e trade-offs (C2b-03, a partir dos ADR); análise de escalabilidade com medições (D-01 do achado); D-08 (unitários + CI); figuras e dashboards atualizados; ensaio n.º 1 (perguntas da secção 11) | capítulos 5–8 completos; CI verde |
| **S5 · 7–13 dez** | estabilizar | correções do ensaio; reprodução completa noutra máquina do grupo (clone limpo + pipeline + testes); **congelar o código a 13/12** (etiqueta `v0.9`) | 208+ testes verdes em duas máquinas; nenhum PR de código depois de 13/12 |
| **S6 · 14–20 dez** | entregar | consolidar no modelo do docente (16/12); revisão cruzada completa e verificação de escrita (palavras proibidas pelo `CLAUDE.md` §9, brasileirismos, APA 7) (17–18/12); **relatório final 18/12**; ensaio n.º 2 (18/12); **envio 19/12** com o assunto obrigatório | e-mail enviado com confirmação de receção pedida |

### 8.3 Divisão do trabalho (proposta a confirmar pelo grupo)

A divisão segue os componentes: cada componente tem um responsável técnico e um segundo membro capaz de o defender.

| Membro | Responsabilidade principal | Componentes que defende na apresentação | Carga estimada |
|---|---|---|---|
| Diogo Gomes | revisão técnica de todos os PR de código; D-03 (antecedência e alertas), D-07 (ambiente), D-08 (testes unitários e CI); sessões de transferência de conhecimento do ETL e dos modelos | ETL incremental, modelos de deteção e previsão | 8–10 h/semana |
| Diogo Borges | coordenação, registo de decisões (ADR, diário), estrutura documental, atualização do `CLAUDE.md`; cap. 1–2 (enquadramento big data e 5 V, ZAZA); consolidação no modelo do docente | arquitetura e camadas, enquadramento e 5 V | 8 h/semana |
| Tiago Mendes | cap. 4 (plano de levantamento de requisitos, perfis, áreas operacionais, integração no SI); `rastreabilidade.md`; especificação da vista por loja (D-12) | requisitos, perfis e áreas operacionais | 6–8 h/semana |
| Hugo Martins | D-01 (fonte não estruturada: imagens → *embeddings* → variáveis, testes, ADR); secções correspondentes dos cap. 5–7 | fontes de dados e variedade; qualidade de dados | 8 h/semana |
| Sérgio | cap. 8–9 (justificação das ferramentas com alternativas, pressupostos, análise crítica, escalabilidade com medições); materiais e roteiro da apresentação; perguntas difíceis | visualização (Metabase) e análise crítica | 6–8 h/semana |

Todos: rever os ADR dos componentes que defendem; participar nos dois ensaios; uma revisão cruzada de capítulos fora da sua área.

### 8.4 Caminho crítico

1. D-01, D-03, D-04 decididas (13/11) →
2. modelo do docente recebido (até 27/11; se não chegar, formatar com estrutura neutra e adaptar em S6) →
3. adições técnicas aprovadas implementadas e testadas (29/11) →
4. capítulos 5–8 com alternativas (6/12) →
5. reprodução noutra máquina e código congelado (13/12) →
6. consolidação, revisão e envio (16–19/12).

Folgas: a semana S5 absorve até 5 dias de atraso das adições técnicas; se D-01 b) não estiver pronta a 29/11, aplicar D-01 a) sem afetar o resto.

### 8.5 O que não fazer até 20/12 (cortes recomendados)

| Não fazer | Porquê | Trade-off aceite |
|---|---|---|
| Renomear identificadores técnicos (`visuelle_*`) | risco de regressão sem ganho visível | dois nomes, explicados num glossário |
| Kafka/Debezium, Spark, Airflow | infraestrutura pesada perto da entrega | velocidade só emulada (D-02 a) |
| Novos modelos de previsão (Prophet, LightGBM global) | os existentes já mostram o resultado principal; mais modelos não mudam a conclusão | comparação limitada a três famílias |
| Reescrever o histórico do Git | perigoso para cinco pessoas | o histórico mantém os binários antigos |
| Refatorar os verificadores e o código que funciona | sem ganho para a nota | duplicação mantida (J-02) |

---

## 9. Decisões que o grupo tem de tomar

> **Adenda de 2026-11-08 (posterior à entrega deste relatório).** Na discussão com o grupo surgiu a questão da fonte semiestruturada, que a recomendação original da D-01 (só imagens) não cobria. A recomendação foi revista: **D-01a, prioridade 1** — reviews de clientes do Amazon Reviews 2023, categoria Amazon_Fashion (JSON semiestruturado com texto livre); **D-01b, prioridade 2** — imagens do Visuelle. O grupo aprovou as recomendações desta secção, com essa revisão, a 2026-11-08; a D-10 continua por confirmar porque é uma pergunta factual. Proposta, estudo de viabilidade e critérios de classificação das fontes em `docs/ideias.md`.

Perguntas fechadas, por ordem de prazo. Cada uma indica as opções com custo (S = horas, M = 1–3 dias de uma pessoa, L = mais de 3 dias), o efeito na nota e na apresentação, a recomendação da auditoria e o que acontece em cada caso. As decisões D-01 a D-04 condicionam o resto do plano e devem ser tomadas na primeira reunião (até **13/11/2026**).

### D-01 — Acrescentar uma fonte semi ou não estruturada? (prazo: 13/11)

*Contexto:* todas as fontes integradas são CSV estruturados (achado C2b-01, Média depois da revisão; C1-01). O mínimo literal do enunciado está cumprido (vendas + Google Trends), mas o enunciado enquadra o caso em dados estruturados, semiestruturados e não estruturados, e o entregável 5 pede tipos de sistemas de dados.

| Opção | Custo | Nota / apresentação | Risco |
|---|---|---|---|
| a) Nenhuma; justificar a heterogeneidade por origem, canal, grão e semântica e declarar a lacuna | S | defesa possível mas exposta à pergunta mais provável | alto na defesa |
| **b) Imagens do Visuelle 2.0 como fonte não estruturada:** aterragem das 5 355 imagens, extração de *embeddings* com uma rede pré-treinada (CPU ou Colab), tabela de variáveis por produto em `ml`, teste do ganho no modelo D+14 | M (2–4 dias, 1 pessoa) | fonte não estruturada genuína, do mesmo dataset, ligada por produto; resultado avaliável (ganho ou não) | baixo: não toca no pipeline existente |
| c) Amazon Reviews 2023 (Amazon_Fashion, filtradas a 2016–2019) em JSONB ou MongoDB + sentimento por atributo | L | semiestruturado + texto; volume real | ligação fraca por atributo; termos de uso; tempo |
| d) Posts de redes sociais simulados | S | o enunciado admite-os | sinal fabricado (argumento do próprio repositório, D10) |

**Recomendação:** b), com a) como recurso se não estiver pronta a 29/11. *Consequências:* b) exige um ADR (substitui parte do ADR-R-0003), uma secção nos capítulos 5–7 e testes; a) exige um parágrafo forte no cap. 1 e na análise crítica. *Achados e hipóteses:* C2b-01, C1-01, H6, H8, H9.

### D-02 — Como tratar a velocidade (5 V)? (prazo: 13/11)

*Contexto:* a carga é incremental simulada por data de referência (ADR-R-0005); não há streaming nem CDC (H4 confirmada).

| Opção | Custo | Nota / apresentação | Risco |
|---|---|---|---|
| **a) Micro-lotes demonstráveis sem infraestrutura nova:** um script que avança a data de referência semana a semana e corre o ETL incremental e a análise, mostrando os watermarks a avançar e os dashboards a mudar; explicar o CDC como evolução | S | velocidade emulada e honesta, demonstrável ao vivo em 2–3 minutos | baixo |
| b) Replay dos talões para a origem com inserção progressiva + ETL a cada N segundos | M | aproxima-se de tempo quase real | altera a importação da origem |
| c) Redpanda/Kafka + Debezium (CDC) como nos laboratórios | L | alinhado com PL02/PL04 | 2–3 serviços novos, memória, risco perto da entrega |

**Recomendação:** a). *Consequências:* atualizar o enquadramento dos 5 V (o que é real e o que é emulado) e o ADR-R-0005. *Achados e hipóteses:* C1-01, H4.

### D-03 — Como fechar a «deteção precoce»? (prazo: 13/11)

| Opção | Custo | Efeito | Risco |
|---|---|---|---|
| **a) Manter o modelo por produto e medir:** antecedência (semanas entre o alerta aos 14 dias e o pico de vendas), precisão/recall/cobertura dos alertas por corte, avaliação mínima dos alertas por z-score | M | responde às perguntas «quanto tempo antes?» e «acertam?» | baixo |
| b) a) + classificador «atributo emergente nas próximas 4–8 semanas» | L | leitura literal de «tendência» | pode não bater o sazonal ingénuo |
| c) Não mexer; só explicar | S | resposta fraca à pergunta da antecedência | médio |

**Recomendação:** a). *Achados:* H-01, H-02; hipótese H1.

### D-04 — Âmbito da renomeação para ZAZA? (prazo: 13/11)

| Opção | Custo | Efeito | Risco |
|---|---|---|---|
| **a) Narrativa e interface** (capítulos, README, capa, textos e credenciais de demonstração do Metabase); identificadores técnicos `visuelle_*` mantidos com glossário «ZAZA = empresa idealizada; Nuna Lie = origem dos dados; Visuelle 2.0 = dataset» | M (≈ 1 dia) | cumpre o enunciado («empresa a idealizar») e a decisão já tomada | baixo |
| b) Renomeação total (bases, contentores, volumes, SQL, testes) | L | coerência total | regressões; recriar bases |

**Recomendação:** a). *Achados:* A5-01; ADR-R-0017.

### D-05 — pgAdmin ou Metabase? (prazo: 20/11)

**Recomendação:** manter o Metabase para os dashboards (ADR-R-0012) e documentar o pgAdmin desktop para inspeção das bases (host `localhost`, porta publicada, utilizador só de leitura). Alternativa: acrescentar um serviço pgAdmin ao Compose com um perfil opcional (S). *Achados:* B-10.

### D-06 — Binários do relatório no Git? (prazo: 20/11)

**Recomendação:** retirar o PDF e o DOCX do índice e publicá-los como *releases*; manter as figuras PNG. Alternativas: Git LFS (quotas) ou manter (histórico cresce 20+ MB por versão). Reescrever o histórico **não** é recomendado. *Achados:* A4-03; ADR-R-0014.

### D-07 — Fixar o ambiente? (prazo: 20/11)

**Recomendação:** `requirements.lock` a partir do ambiente validado; portas por omissão fora das dos laboratórios e da gama dinâmica do Windows; sem `container_name`; `requires-python` coerente. Alternativa: manter e documentar o procedimento usado pela auditoria. *Achados:* B-02, B-06, A2-02; ADR-R-0015.

### D-08 — Testes unitários e CI? (prazo: 20/11)

**Recomendação:** bateria `unitario` com dados sintéticos para indicadores, variáveis, métricas e transformações (as funções já são puras) e CI no GitHub com ruff + essa bateria; hook de pré-commit local (secção 10.3). Alternativa: só o hook local. *Achados:* B-04, J-03; ADR-R-0016.

### D-09 — Acrescentar sMAPE e RMSE? (prazo: 27/11)

**Recomendação:** acrescentar as duas métricas à avaliação e às vistas (S) e explicar a escolha de cada métrica no cap. 7; alternativa: justificar a ausência. *Achados:* C1-08; hipótese H2.

### D-10 — Os ficheiros do Visuelle 2.0 vieram do formulário oficial? (prazo: 13/11; **obrigatória**)

Pergunta factual: sim → registar canal, data e condições em `data/sources/README.md` e no cap. 2 (S). Não (espelho) → pedir autorização escrita aos autores ou ao docente antes da entrega, conforme o `CLAUDE.md` §6. *Achados:* K-01.

### D-11 — Fluxo de trabalho no Git? (prazo: 13/11)

**Recomendação:** proteger `main` (PR com revisão de outro membro), ramos por tarefa, acrescentar o 5.º membro como colaborador, etiquetas nos marcos. Alternativa: continuar com push direto (mais rápido, sem rasto de revisão). *Achados:* A4-01, A4-07.

### D-12 — Vista por loja e perfis no Metabase? (prazo: 20/11)

**Recomendação:** uma vista agregada loja × semana (reposições, unidades dos talões, produtos em alerta), sem identificadores de cliente, para o perfil de planeamento e reposição, e grupos/utilizadores de demonstração por perfil (M). Alternativa: só documentar a limitação no cap. 4. *Achados:* I-01, B-05.

### D-13 — Replicar o protocolo SO-fore do artigo? (prazo: 27/11)

**Recomendação:** não replicar; explicar no cap. 9 porque os números não são comparáveis (tarefa, fonte e grão diferentes). Alternativa: replicação como experiência separada sobre `sales.csv` (M), só se sobrar tempo depois de 6/12. *Achados:* H-03; hipótese H3.

### D-14 — Plano de transferência de conhecimento e ensaios? (prazo: 13/11)

**Recomendação:** sim — cada membro fica responsável por 1–2 componentes (secção 8.3), com uma sessão interna de explicação por componente e dois ensaios com perguntas cruzadas (secção 11). Alternativa: cada pessoa defende só o que fez (frágil se o professor perguntar a outra pessoa). *Achados:* N-01.

---

## 10. Skills, plugins e MCP recomendados (por aprovar)

Nada foi instalado. A lista distingue o que já está disponível nesta instalação do Claude Code (verificado na lista de skills da sessão) do que exigiria instalação, e marca «a confirmar» os nomes e comandos que a auditoria não validou na documentação oficial. Custo de contexto: baixo = só a descrição fica carregada; médio = esquemas de várias ferramentas ou instruções extensas quando usada; alto = resultados volumosos (páginas, consultas) entram na conversa.

### 10.1 Já disponíveis (sem instalar)

| Nome | Para quê neste projeto | Como usar | Âmbito | Custo de contexto | Riscos |
|---|---|---|---|---|---|
| `anthropic-skills:docx` e `anthropic-skills:pdf` | passar o relatório para o modelo do docente (DOCX) e verificar o PDF final | `/anthropic-skills:docx` com o modelo e os capítulos Markdown | sessão | médio | formatação a rever à mão; nunca substituir a revisão humana |
| `anthropic-skills:xlsx` | manter ou converter `docs/acompanhamento_projeto.xlsx` | `/anthropic-skills:xlsx` | sessão | médio | fórmulas da folha atual não têm gerador no repositório |
| `anthropic-skills:skill-creator` | criar as skills de projeto `verify` e `registar-decisao` (10.3) | `/anthropic-skills:skill-creator` | projeto (`.claude/skills/`) | baixo | uma skill mal especificada dá falsa confiança; rever o SKILL.md em PR |
| `code-review` | revisão de cada PR antes da fusão (correção, regressões) | `/code-review medium <PR>` | sessão | médio a alto | falsos positivos; níveis altos lançam muitos agentes (custo) |
| `security-review` | antes da entrega: credenciais por omissão, segredos no histórico | `/security-review` | sessão | médio | pouco valor além do que esta auditoria já viu |
| `update-config` | configurar o hook de pré-commit em `.claude/settings.json` (10.3) | `/update-config` | projeto | baixo | um hook demasiado lento bloqueia commits |
| `run` | arrancar a stack e o Metabase e confirmar que os dashboards respondem | `/run` | sessão | médio | pode arrancar contentores com portas que colidem com os laboratórios: usar o `.env` com portas próprias |
| `data:validate-data`, `data:sql-queries` | rever consultas de profiling e de validação (área G) | `/data:validate-data` | sessão | médio | as consultas devem correr com um utilizador só de leitura |

As skills referidas no `CLAUDE.md` §8 como *bundled* (`/run-skill-generator`, `/verify`, `/deep-research`, `/doctor`) **não aparecem** na lista desta instalação; confirmar com `/skills` antes de as recomendar (a confirmar).

### 10.2 A instalar, só com aprovação

| Nome | Para quê | Comando de instalação (a confirmar) | Âmbito | Custo de contexto | Riscos e mitigação |
|---|---|---|---|---|---|
| **MCP Playwright** (`@playwright/mcp`, Microsoft) | smoke test dos 6 dashboards (abrir, filtrar, capturar figuras para o relatório) | `claude mcp add playwright --scope local -- npx @playwright/mcp@latest` | local | alto (instantâneos de página) | o navegador pode abrir qualquer sítio: limitar a `http://localhost:*`; exige Node (v24 instalado nesta máquina) |
| **MCP PostgreSQL só de leitura** (ex.: Postgres MCP Pro, `crystaldba/postgres-mcp`, modo restrito) | consultar o DW sem scripts auxiliares (profiling, verificação de números do relatório) | `claude mcp add dw-leitura --scope local -e DATABASE_URI=… -- uvx postgres-mcp --access-mode=restricted` | local | médio a alto | **mínimo privilégio:** utilizador só de leitura (ex.: `metabase_leitura` ou um papel próprio com `default_transaction_read_only`); credenciais em variáveis de ambiente; nunca num `.mcp.json` versionado; o servidor de referência antigo (`@modelcontextprotocol/server-postgres`) foi descontinuado (a confirmar) |
| **MCP de documentação de bibliotecas** (ex.: Context7, `@upstash/context7-mcp`) | documentação atual de pandas 3, SQLAlchemy 2.1, statsmodels e da API do Metabase 0.58 | `claude mcp add context7 --scope user -- npx -y @upstash/context7-mcp` | utilizador | médio | as perguntas (nomes de bibliotecas) saem para um serviço externo |
| **Plugin de inteligência de código Python (LSP, ex.: Pyright)** do marketplace oficial | navegação e refatorações seguras ao mover scripts (secção 7) | `/plugin` → marketplace oficial → plugin LSP Python (nome exato a confirmar) | utilizador | baixo | nenhum relevante |
| **Plugin `security-guidance`** | avisos ao editar código com credenciais ou SQL dinâmico | `/plugin` (nome e disponibilidade a confirmar) | projeto | baixo | avisos genéricos |
| MCP GitHub | — | **não recomendado**: o `gh` já está autenticado e cobre issues e PR sem custo de contexto adicional | — | — | — |
| MCP da documentação do Claude Code (`https://code.claude.com/docs/mcp`) | dúvidas sobre hooks e skills | a confirmar o endereço do servidor | utilizador | baixo | — |

### 10.3 Configuração de projeto que o `CLAUDE.md` §8 exige (proposta)

**Hook de pré-commit.** O `CLAUDE.md` pede que «testes antes de cada commit» fiquem num hook. Com a bateria atual (≈ 35 minutos, precisa das bases) isso é impraticável; a proposta só faz sentido depois de existir a bateria `unitario` (decisão D-08):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "python .claude/hooks/antes_do_commit.py" }
        ]
      }
    ]
  }
}
```

O script `antes_do_commit.py` lê o JSON da chamada no stdin, só atua se o comando contiver `git commit`, corre `python -m ruff check src tests` e `python -m pytest -m unitario -q` e termina com código 2 (bloqueia o commit e devolve o erro ao assistente) se algo falhar. Semântica dos códigos de saída a confirmar na documentação de hooks.

**Skill de projeto `verify`** (`.claude/skills/verify/SKILL.md`): (1) confirmar portas livres e o projeto Compose do `.env`; (2) `python -m src.config` e `python -m src.utils.integridade verificar`; (3) `pytest -m unitario`; (4) com as bases a correr, `verificar_fase5`, `verificar_fase6` e `verificar_fase7`; (5) resumo com comando e resultado de cada passo. Nunca `--recriar`, `down -v` nem testes `lento` sem pedido explícito.

**Skill de projeto `registar-decisao`**: cria `docs/decisoes/ADR-NNNN-titulo.md` com os campos do §4.3 (pré-preenchidos a partir dos rascunhos desta auditoria), acrescenta a linha ao índice e uma linha a `docs/diario.md`.

---

## 11. Preparação da apresentação: perguntas difíceis e lacunas

### 11.1 Cada componente pode ser explicado e demonstrado?

| Componente | Explicável com o que existe hoje? | Demonstrável ao vivo? | Risco na defesa |
|---|---|---|---|
| Origem simulada e DW em camadas | sim (cap. 5; ADR-R-0001/0002) | sim: pgAdmin ou `psql` sobre as bases já carregadas | baixo |
| ETL incremental, watermark, quarentena | sim (cap. 6; ADR-R-0005/0013) | sim: correr `main_etl --modo incremental` a uma data seguinte e mostrar `ctl.watermark` (≈ 30 s) | baixo |
| Idempotência | sim (cap. 8 §8.3) | sim: repetir a carga e mostrar 0 linhas alteradas | baixo |
| Google Trends | sim (ADR-R-0004) | sim: dashboard 5 | médio (pergunta «porque não ajuda?») |
| Indicadores de tendência | sim (cap. 7 §7.1; ADR-R-0008) | sim: dashboard 1 | médio (normalização pelo sortido tem de ser bem explicada) |
| Deteção precoce | parcial: falta a antecedência como métrica (H-01) | sim: dashboard 2 | **alto** sem a decisão D-03 |
| Previsão e avaliação | sim (cap. 7 §7.3–7.5; ADR-R-0011) | sim: dashboards 3 e 4 | médio (escala log, 2019 não independente) |
| Dashboards por perfil | parcial: um só utilizador, sem vista por loja (B-05, I-01) | sim, como administrador | médio |
| Testes e reprodutibilidade | sim (cap. 8; secção 3 desta auditoria) | parcial: a bateria completa demora > 1 h | baixo (mostrar o registo) |
| Big data e 5 V | **não** (C1-01) | — | **alto** |
| Variedade de fontes | **não** sem D-01 | — | **alto** |
| Requisitos e perfis | parcial: sem plano de levantamento (C2a-01) | — | alto |

### 11.2 Perguntas difíceis (25)

Formato pronto a copiar para `docs/apresentacao/perguntas-dificeis.md`.

1. **P:** Porque é que isto é um cenário de big data? — **Resposta hoje:** não está escrito; os números reais são 3,2 M linhas de talões, ≈ 2,7 GB entre origem e DW, 5 fontes. — **Lacuna:** enquadramento dos 5 V com o que é real e o que é emulado, e como o sistema escalaria a 10×/100× (C1-01, D-01).
2. **P:** Onde estão os dados semiestruturados e não estruturados? — **Resposta hoje:** não existem; todas as fontes são CSV estruturados. — **Lacuna:** decisão D-01.
3. **P:** O que é real e o que é simulado no sistema? — **Resposta hoje:** dados reais (Visuelle 2.0); sistema operacional simulado por importação; incrementalidade simulada por data de referência. — **Lacuna:** uma tabela única no cap. 1 ou 5.
4. **P:** Como obtiveram os dados e em que condições os podem usar? — **Resposta hoje:** o cap. 2 diz que não há licença explícita e que o uso é académico. — **Lacuna:** canal, data e condições do pedido (K-01, D-10).
5. **P:** Porque é que a empresa é a ZAZA e os dados são da Nuna Lie? — **Resposta hoje:** decisão do grupo; o relatório ainda fala da Nuna Lie como empresa do caso. — **Lacuna:** D-04 aplicada (ADR-R-0017).
6. **P:** Qual é o grão de cada tabela de factos? — **Resposta hoje:** sim, com PK no grão (secção 5, área E). — **Lacuna:** nenhuma; treinar a resposta em frases «uma linha é…».
7. **P:** Porque dois PostgreSQL e não um? — **Resposta hoje:** separação OLTP/OLAP e extração demonstrável (ADR-R-0001). — **Lacuna:** nenhuma.
8. **P:** Onde está o data lake? — **Resposta hoje:** não há; CSV imutáveis com SHA-256 e camada `raw` (ADR-R-0002). — **Lacuna:** explicar a correspondência com bronze/silver/gold.
9. **P:** Isto é CDC? Onde está a velocidade? — **Resposta hoje:** é extração incremental simulada, não CDC (ADR-R-0005). — **Lacuna:** D-02 e demonstração em micro-lotes.
10. **P:** Se correrem a carga duas vezes, o que muda? — **Resposta hoje:** nada nos dados de negócio; só registos técnicos (verificado na auditoria: 42 tabelas iguais). — **Lacuna:** nenhuma.
11. **P:** Como sabem que os modelos não usam informação do futuro? — **Resposta hoje:** regras C1 e testes de perturbação (ADR-R-0009). — **Lacuna:** nenhuma; saber dar um exemplo (Google Trends da semana a decorrer, I54).
12. **P:** Porque não usaram o `sales.csv`, que é a fonte do artigo? — **Resposta hoje:** seleção dependente do resultado (ADR-R-0007). — **Lacuna:** nenhuma.
13. **P:** Como distinguem «a empresa comprou mais» de «os clientes querem mais»? — **Resposta hoje:** intensidade por par produto×loja ativo (ADR-R-0008). — **Lacuna:** nenhuma; é um ponto forte.
14. **P:** O que é a «deteção precoce» no vosso sistema e com quanta antecedência? — **Resposta hoje:** previsão aos 14 dias do lançamento das vendas dos dias 14–83 e alerta acima do percentil 90; antecedência fixa por desenho. — **Lacuna:** métrica de antecedência e avaliação dos alertas (H-01, D-03).
15. **P:** Os alertas acertam? — **Resposta hoje:** 37,5% de precisão e 65,8% de cobertura do top-10% real, contra 10% ao acaso. — **Lacuna:** reportar por corte e a taxa de produtos sinalizados (H-02).
16. **P:** E os 192 alertas de anomalia por atributo, acertam? — **Resposta hoje:** sem avaliação. — **Lacuna:** D-03 (ex.: confronto com saldos, Black Friday, março de 2020).
17. **P:** Porque é que o Google Trends não ajuda? — **Resposta hoje:** testado com comparação emparelhada e intervalos de confiança; ganho nulo. — **Lacuna:** nenhuma; apresentar como resultado.
18. **P:** Que modelo de previsão escolhem e porquê? — **Resposta hoje:** o momentum dos talões a 1 semana (≈ +12% de MAE face ao sazonal ingénuo em 2019); a 4 e 8 semanas nenhum modelo bate a referência com segurança. — **Lacuna:** traduzir em decisão de negócio (C2b-04). *(Correção de 2026-11-09: a frase sobre 4 e 8 semanas só vale para a cor e o tecido. Na categoria, o momentum mantém um ganho pequeno com o intervalo acima de zero: +0,055 [+0,023; +0,089] a 4 semanas e +0,031 [+0,005; +0,054] a 8 semanas, nas origens de 2019; cap. 7, Tabela 7.9.)*
19. **P:** Porque não sMAPE e RMSE? — **Resposta hoje:** não estão calculados. — **Lacuna:** D-09.
20. **P:** A avaliação de 2019 é independente? — **Resposta hoje:** não, e o relatório di-lo; só dez/2019–fev/2020 é novo e a amostra é pequena. — **Lacuna:** nenhuma.
21. **P:** Como se comparam com os resultados do artigo do Visuelle 2.0? — **Resposta hoje:** não se comparam: tarefa, fonte e grão diferentes. — **Lacuna:** um parágrafo no cap. 9 (H-03).
22. **P:** Que alternativas consideraram para cada ferramenta e porque as rejeitaram? — **Resposta hoje:** fraca: o cap. 8 admite que não houve comparação formal. — **Lacuna:** ADR retroativos aprovados e integrados nos cap. 5–8 (C2b-03).
23. **P:** O que vê o responsável de reposição de uma loja? — **Resposta hoje:** nada específico da loja. — **Lacuna:** D-12 (I-01).
24. **P:** Como fizeram o levantamento de requisitos? — **Resposta hoje:** descrição a posteriori do método seguido. — **Lacuna:** plano de levantamento por processo (C2a-01).
25. **P:** Quem fez o quê, e que papel teve a IA? — **Resposta hoje:** o relatório declara o uso de IA generativa (cap. 3); o repositório tem um único commit. — **Lacuna:** divisão do trabalho explícita a partir de agora (secção 8.3), PR por pessoa e ensaios (N-01).

### 11.3 Roteiro de demonstração (10 minutos)

Pré-requisito: stack arrancada e Metabase provisionado **antes** da apresentação (arranque medido: bases 19 s; Metabase 123 s até responder; provisionamento 5 min; secção 3.8).

| Min. | O quê | Comando ou ecrã |
|---|---|---|
| 0–1 | arquitetura | diagrama da secção 5 (área D) |
| 1–3 | carga incremental e watermark | `python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia <data seguinte>` e `SELECT * FROM ctl.watermark` |
| 3–4 | qualidade | dashboard 6 (quarentena por regra) |
| 4–6 | tendências | dashboard 1 (intensidade por par ativo; subidas/quedas anómalas) |
| 6–8 | deteção precoce | dashboard 2 (alertas, precisão, cobertura) |
| 8–9 | previsão e avaliação | dashboards 3 e 4 (ganho face ao sazonal ingénuo com IC) |
| 9–10 | limitações | uma lâmina com o que é real, emulado e em falta |

Plano B: se o Metabase falhar, usar as capturas `docs/relatorio/figuras/fig7_3`–`fig7_8` e consultas SQL diretas.

### 11.4 Mensagens-chave e armadilhas

**Mensagens-chave:** (1) o sistema é reproduzível de ponta a ponta e foi verificado num computador limpo; (2) não há fuga de informação, e isso é testado; (3) a procura é normalizada pelo sortido; (4) os resultados negativos (Google Trends, horizontes longos) são resultados; (5) cada decisão tem alternativas e um trade-off explícito.

**Armadilhas:** (1) chamar «big data» ao volume sem enquadramento; (2) chamar CDC à carga incremental; (3) somar talões e relatório; (4) apresentar o 0,53 e o 37,5% como a mesma métrica; (5) afirmar que o Google Trends «antecipa» a procura.

---

## 12. Riscos e mitigação

| # | Risco | Prob. | Impacto | Sinais de alerta | Mitigação | Dono (papel) | Achados |
|---|---|---|---|---|---|---|---|
| R1 | A defesa oral falha em perguntas dirigidas a membros que não construíram o componente | alta | nota e apresentação | um membro não consegue explicar um ADR no ensaio n.º 1 | componentes atribuídos (8.3), sessões de transferência, dois ensaios com perguntas cruzadas | coordenação | N-01 |
| R2 | O professor considera insuficiente a variedade de fontes (só estruturadas) | média | nota (entregáveis 1 e 5) e apresentação | resposta do docente sobre a variedade esperada | D-01 b) (imagens) ou argumento forte em a); pedir indicação ao docente na S1 | fontes de dados | C2b-01, C1-01 |
| R3 | Enquadramento big data/5 V fraco | alta | nota e apresentação | cap. 1 sem secção dos 5 V a 22/11 | secção com real vs emulado + escalabilidade com medições | arquitetura | C1-01, D-01 |
| R4 | Entregável 4 sem plano de levantamento de requisitos | alta | nota | cap. 4 inalterado a 22/11 | escrever o plano por processo (técnicas, participantes, calendário) | requisitos | C2a-01 |
| R5 | Modelo do relatório do docente chega tarde | média | prazo | sem modelo a 27/11 | estrutura neutra já pronta; consolidação com a skill `docx` em 16/12 | coordenação | C1-07 |
| R6 | Proveniência dos dados não comprovada | baixa a média | conformidade | ninguém sabe dizer o canal de obtenção | D-10 na S1; autorização escrita se necessário | coordenação | K-01 |
| R7 | Adições técnicas atrasam e partem o que funciona | média | prazo e nota | testes vermelhos depois de um PR | PR pequenos com revisão, testes antes da fusão, código congelado a 13/12, recurso às opções «a)» das decisões | revisão técnica | B-04, J-03 |
| R8 | Máquina da demonstração lenta ou com portas ocupadas pelos laboratórios | média | apresentação | arranque > 5 min; colisão na 5433 | stack arrancada antes; portas fora dos laboratórios (D-07); plano B com capturas | visualização | B-03, B-06 |
| R9 | Alterações simultâneas de cinco pessoas sem fluxo de revisão | média | prazo | conflitos de fusão; pushes diretos em `main` | proteção de `main`, ramos por tarefa, um responsável por capítulo | coordenação | A4-01 |
| R10 | Relatório descreve algo que o código não faz (a «lição da NextByte» citada no repositório) | baixa | nota | divergências encontradas na revisão cruzada | `rastreabilidade.md` com evidência por requisito; revisão cruzada S6 | requisitos | C1-03, C2c-07 |
| R11 | Renomeação ZAZA introduz regressões | baixa | prazo | testes da Fase 7 falham depois da renomeação | âmbito D-04 a) (só narrativa e interface); reprovisionar e correr os testes | coordenação | A5-01 |
| R12 | Falta de memória ou interrupções em execuções longas (observado na auditoria) | média | prazo | processos terminados pelo sistema | correr baterias por ficheiro; fechar aplicações pesadas; não lançar duas cópias do mesmo teste | revisão técnica | B-03 |
| R13 | A explicação das decisões não mostra alternativas nem trade-offs (o critério que mais pesa) | alta | nota e apresentação | capítulos 5–8 sem «opções consideradas» a 6/12 | aprovar os ADR retroativos e integrá-los nos capítulos; perguntas do júri de cada ADR nos ensaios | coordenação + cada responsável de componente | C2b-03 |

**Os cinco riscos principais** (os mesmos da secção 1.3):

1. **R1 — conhecimento concentrado para a defesa** (N-01). O critério que mais pesa é a explicação de cada decisão, e qualquer membro pode ser questionado. Mitigação barata e com efeito direto: componentes atribuídos, ADR como guião e dois ensaios.
2. **R13 — decisões sem alternativas nem trade-offs** (C2b-03). Os 18 rascunhos de ADR já têm as opções; falta aprová-los e passá-los para os capítulos.
3. **R4 — entregável 4 sem plano de levantamento de requisitos** (C2a-01). É pedido explicitamente e não existe.
4. **R3 — big data e 5 V por enquadrar** (C1-01, D-01). O enunciado abre com «envolvendo big data»; uma secção com números reais e um plano de escala resolve a maior parte.
5. **R2/R6 — variedade só estruturada e proveniência dos dados por registar** (C2b-01, K-01). As duas resolvem-se com decisões na primeira semana (D-01, D-10).

---

## 13. Proposta de alterações ao `CLAUDE.md` (sem aplicar)

### 13.1 O que mudar e porquê

| # | Secção | Mudança | Motivo (evidência) |
|---|---|---|---|
| 1 | §3 | Acrescentar à checklist os requisitos do PDF que faltam: seguir a metodologia e as técnicas das aulas; relatório no modelo do docente; entrega por e-mail com o assunto obrigatório | C1-06: a checklist omite quatro requisitos do PDF |
| 2 | §5 | Descrever a stack implementada (dois PostgreSQL 16 + Metabase), as portas reais e o procedimento até à decisão D-07; ordem de arranque do Metabase; pgAdmin como ferramenta de inspeção | A6-01, A6-08, B-06, B-10; `docker/docker-compose.yml` |
| 3 | §5 | Dependências: estado atual (intervalos) e a regra a adotar (`requirements.lock`) | B-02, A2-01 |
| 4 | §6 | Substituir as «particularidades a confirmar» pelos factos verificados nos ficheiros | A6-10: 665 285 clientes (não 667 086); talões até 06/2021; reposições até 02/2022; sem meteorologia; lojas sem atributos |
| 5 | §6 | Normalização pelo sortido: passar de instrução a estado («já implementada; manter em métricas novas») | H5 refutada como lacuna; ADR-R-0008 |
| 6 | §6 | Fonte não estruturada: estado atual e decisão pendente D-01 | C2b-01, ADR-R-0003 |
| 7 | §7 | Reescrever como «arquitetura implementada» + «lacunas a decidir» | A6-10: o §7 lista modelos e métricas que o repositório não implementa (Prophet, LightGBM, RMSE, sMAPE, antecedência) |
| 8 | §8 | Retirar da lista de *bundled* as skills que não existem nesta instalação ou marcá-las «a confirmar» | secção 10.1 |
| 9 | §10 | Acrescentar «reproduzido num clone limpo noutra máquina do grupo» à definição de concluído | A6-12; C2c-01 |
| 10 | §11 | Estado atual depois da auditoria | este relatório |

### 13.2 Diff sugerido

```diff
@@ §3. Requisitos do enunciado (checklist de conformidade) @@
 - [ ] Avaliação com métricas apropriadas + análise crítica (limitações, pressupostos, aplicação real).
 - [ ] Áreas operacionais: recursos físicos e humanos, serviços, informação necessária e integração no SI.
+- [ ] Seguir a metodologia e as técnicas apresentadas nas aulas (PL01–PL04): tabela «aula → onde entra no sistema».
+- [ ] Relatório técnico no modelo fornecido pelo docente.
+- [ ] Entrega por e-mail a abelha@di.uminho.pt e d12724@di.uminho.pt até 20/12/2026, 24h00, assunto «MIA-ESD-2026-27 – Entrega do Trabalho Prático (Grupo XX)», com número e constituição do grupo, designação do trabalho e endereço para confirmação.
@@ §5. Ambiente e stack @@
-- Base recomendada nas aulas práticas: **Docker + Docker Compose**, **PostgreSQL** e **pgAdmin 4**. Segue a metodologia e as técnicas das aulas; outras ferramentas só entram com ADR aprovado.
+- Base recomendada nas aulas práticas: **Docker + Docker Compose**, **PostgreSQL** e **pgAdmin 4**. Segue a metodologia e as técnicas das aulas; outras ferramentas só entram com ADR aprovado.
+- **Stack implementada** (`docker/docker-compose.yml`, ADR-R-0012/0015): dois PostgreSQL 16 (`postgres_origem`, `postgres_dw`) e Metabase v0.58.38, com papel só de leitura sobre 14 objetos do esquema `dw`. O pgAdmin 4 (desktop) serve para inspecionar as bases: host `localhost`, porta publicada, utilizador só de leitura.
-- **Portas**: os contentores dos laboratórios da UC usam 5432 e 5433. Usa portas configuráveis via `.env` (ex.: 55432) e um nome de projeto Compose próprio.
+- **Portas**: os contentores dos laboratórios da UC usam 5432 e 5433. As portas por omissão do projeto são hoje 5434 (origem), 5433 (DW) e 3000 (Metabase), e a 5433 colide com os laboratórios. Até à decisão D-07: antes de `docker compose up`, confirmar com `docker ps`; se houver colisão, definir no `.env` portas livres fora da gama dinâmica do Windows (ex.: 15433/15434/13000) e `COMPOSE_PROJECT_NAME` próprio; os `container_name` fixos impedem duas instâncias.
+- **Metabase**: correr `python -m src.bootstrap.configurar_metabase` antes do primeiro `up -d metabase`; parar com `stop`, nunca `down -v` sem pedido explícito.
-- Python com ambiente virtual por projeto e dependências com versões fixadas.
+- Python 3.14 (versão testada) com ambiente virtual por projeto. As dependências estão hoje em intervalos (`requirements.txt`); depois da decisão D-07, instalar a partir de `requirements.lock` (versões exatas do ambiente validado).
+- Em Windows, definir `PYTHONUTF8=1` para a consola não corromper «º», «—» e «→».
@@ §6. Dados @@
-- Particularidades a respeitar (confirmar nos ficheiros):
-  - cada série produto×loja tem **12 semanas** desde o lançamento;
-  - um zero nas vendas "legit" significa ausência de procura, não rotura;
-  - os preços estão normalizados por confidencialidade;
-  - descontos e reposições são sinais próprios;
-  - o Google Trends começa 52 semanas antes do lançamento (verificar a cobertura real);
-  - a meteorologia é diária por município, ligada a cada loja pelo seu município;
-  - há 667 086 clientes anonimizados;
-  - o período vai de nov. 2016 a dez. 2019 (sem COVID).
+- Factos verificados nos ficheiros (manifesto SHA-256 em `data/sources/manifesto_sha256.csv`; CSV lidos de `DADOS_ORIGEM_DIR`, nunca copiados):
+  - `sales.csv`: 106 850 pares produto×loja × 12 semanas (subconjunto **selecionado pelo resultado**; não usar em modelos, ADR-R-0007);
+  - `customer_data.csv`: 3 184 162 linhas de talão, 665 285 clientes (o artigo refere 667 086), 129 lojas, de 01/12/2016 a 24/06/2021;
+  - `restocks.csv`: 949 766 reposições em 110 lojas, até 14/02/2022; `price_discount_series.csv` só para os pares de `sales.csv`;
+  - `vis2_gtrends_data.csv`: 220 semanas × 96 termos, de 05/10/2015 a 16/12/2019, cada série normalizada ao seu máximo;
+  - zeros no painel = ausência de procura; preços normalizados fora dos modelos; DW de referência à data 2020-02-24 (quebra COVID tratada à parte);
+  - meteorologia e imagens não integradas (D9, D10); lojas sem atributos (sem município).
-- Normaliza as métricas de tendência pelo sortido (ex.: vendas por par produto-loja ativo, *sell-through*), para não confundir decisões de compra com procura.
+- A normalização pelo sortido já está implementada (intensidade = unidades por par produto×loja ativo, ADR-R-0008); qualquer métrica nova de tendência tem de a respeitar.
-- Fonte não estruturada adicional (ex.: Amazon Reviews 2023, categoria de moda):
-  - a ligação faz-se apenas por atributo (categoria, cor, tecido), registada como **pressuposto documentado**;
-  - filtra o período 2016–2019 antes de carregar.
+- Fonte semi/não estruturada: **não existe hoje** (todas as fontes integradas são estruturadas). A decisão D-01 define se entra uma (imagens do Visuelle, Amazon Reviews 2023 filtradas ou nenhuma). Se forem reviews: ligação só por atributo como pressuposto documentado e filtro de categoria e de 2016–2019 antes de carregar.
@@ §7. Arquitetura de referência (hipótese a validar, não é decisão tomada) @@
-## 7. Arquitetura de referência (hipótese a validar, não é decisão tomada)
-- Camadas: landing/bronze (bruto, imutável) → silver (limpo, conformado, semana ISO) → gold (DW em estrela no PostgreSQL + métricas).
-- Opcionais: NoSQL para JSON e texto; *replay* em streaming/CDC para cobrir a "velocidade".
-- Consumidores: modelos (baseline sazonal, ETS/SARIMA, Prophet, LightGBM) e dashboard por perfil de utilizador.
-- Avaliação da previsão: backtesting com origem móvel; MAE, RMSE, WAPE, sMAPE e MASE.
-- Avaliação da deteção: precisão, recall e antecedência média.
+## 7. Arquitetura implementada e lacunas a decidir
+- Implementado: CSV imutáveis (SHA-256) → origem PostgreSQL (sistema operacional simulado) → ETL Python incremental simulado (watermark, quarentena Q01–Q10) → DW PostgreSQL `raw`/`stg`/`dw`/`ml`/`ctl` (estrela Kimball) → análise Python → Metabase (6 dashboards como código).
+- Modelos: deteção precoce por produto aos 14 dias (HistGradientBoosting, alerta pelo percentil 90 do treino); previsão por atributo a 1/4/8 semanas (sazonal ingénuo, Holt-Winters, regressões com momentum e Google Trends).
+- Avaliação: origem móvel; MAE (escala log), MASE, WAPE, viés, Spearman, precisão top-10%, precisão e cobertura dos alertas; IC por bootstrap em blocos.
+- Lacunas a decidir (secção 9 da auditoria): fonte semi/não estruturada (D-01); velocidade/CDC (D-02); antecedência e avaliação dos alertas (D-03); sMAPE/RMSE (D-09).
@@ §8. Skills, plugins e MCP @@
-  - **Skills bundled:** `/run-skill-generator` (regista como arrancar a stack), `/verify`, `/code-review`, `/deep-research`, `/doctor`.
+  - **Skills disponíveis nesta instalação:** `/code-review`, `/security-review`, `/run`, `/update-config`, `anthropic-skills:docx|pdf|xlsx|skill-creator`. `/run-skill-generator`, `/verify`, `/deep-research` e `/doctor` não aparecem na lista: confirmar com `/skills`.
@@ §10. Definição de "concluído" @@
 - [ ] Implementação feita, com testes corridos e a passar (comando + resultado).
+- [ ] Reproduzido num clone limpo noutra máquina do grupo (comando + resultado registados).
@@ §11. Estado atual (atualizar após a auditoria) @@
-- A implementação foi iniciada por um colega. Primeira tarefa: **auditoria completa e imparcial** do repositório, só de leitura, com relatório em `docs/auditoria/`.
-- Depois da auditoria, propõe alterações às secções 5–7 e 11 com base no estado real, e aplica-as só com aprovação.
+- Auditoria inicial concluída a 2026-11-08 (`docs/auditoria/2026-11-08-auditoria-inicial.md`): sistema completo e reproduzível (pipeline, 208/208 testes, 6 dashboards); lacunas sobretudo de enquadramento, explicação e conformidade formal do relatório.
+- Rascunhos de ADR retroativos em `docs/auditoria/adr-rascunhos/` (estado Proposta) à espera de aprovação.
+- Decisões pendentes D-01 a D-14 (secção 9 da auditoria); plano semanal até 20/12 na secção 8.
```

### 13.3 O que não mudar

As regras de trabalho (§4: discutir antes de implementar, testar sempre, registar decisões, preparar a explicação), a imparcialidade (§2) e as regras de escrita (§9) estão certas e o repositório já as segue no essencial; não precisam de mudar. A regra de nunca versionar dados brutos (§6) está cumprida e deve manter-se como está.

---

## Anexo A. Referências (APA 7)

Elementos que a auditoria não confirmou numa fonte primária estão marcados «[a confirmar]».

Anthropic. (s.d.). *Claude Code documentation*. https://code.claude.com/docs/

Docker Inc. (s.d.). *Docker Compose documentation*. https://docs.docker.com/compose/

Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). *Bridging language and items for retrieval and recommendation* (arXiv:2403.03952). arXiv. https://doi.org/10.48550/arXiv.2403.03952

HumaticsLab. (s.d.). *Visuelle 2.0*. Universidade de Verona. https://humaticslab.github.io/forecasting/visuelle

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3.ª ed.). OTexts. https://otexts.com/fpp3/

Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting, 22*(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001

Kimball, R., & Ross, M. (2013). *The data warehouse toolkit: The definitive guide to dimensional modeling* (3.ª ed.). Wiley.

Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics, 17*(3), 1217–1241. https://doi.org/10.1214/aos/1176347265

Metabase. (s.d.). *Metabase documentation* [Versão 0.58, a confirmar]. https://www.metabase.com/docs/latest/

Microsoft. (s.d.). *Playwright MCP* [Software]. GitHub. https://github.com/microsoft/playwright-mcp

The pandas development team. (s.d.). *pandas-dev/pandas: Pandas* [Software]. Zenodo. https://doi.org/10.5281/zenodo.3509134

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

PostgreSQL Global Development Group. (s.d.). *PostgreSQL 16 documentation*. https://www.postgresql.org/docs/16/

Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. In *Proceedings of the 9th Python in Science Conference* (pp. 92–96). https://doi.org/10.25080/Majora-92bf1922-011

Skenderi, G., Joppi, C., Denitto, M., Scarpa, B., & Cristani, M. (2022). The multi-modal universe of fast-fashion: The Visuelle 2.0 benchmark. In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops* (pp. 2241–2246). [DOI a confirmar]. https://arxiv.org/abs/2204.06972

Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting, 16*(4), 437–450. https://doi.org/10.1016/S0169-2070(00)00065-0

---

## Anexo B. O que não foi verificado (e porquê)

Lista consolidada. «Não verificado» significa que a auditoria não conseguiu confirmar por execução ou leitura direta; não significa que esteja errado.

| Item | Área | Motivo | Como verificar depois |
|---|---|---|---|
| Ligação do pgAdmin 4 desktop às bases | B | sem interface gráfica na sessão da auditoria | pgAdmin → servidor com host `localhost`, porta do DW, utilizador só de leitura; `gssencmode=disable` se falhar |
| Instalação com Python 3.10–3.13 (mínimo declarado) | A2/B | só Python 3.14.7 instalado nesta máquina | `py -3.12 -m venv` + `pip install -r requirements.txt` + bateria rápida |
| Execução em Linux/macOS pela auditoria | B | só Windows foi testado (o repositório documenta uma execução em Linux) | clone limpo + README numa máquina Linux |
| Causa exata da lentidão face aos tempos documentados (3–4×) | B | sem perfilamento; só tempos e recursos medidos | `python -m cProfile -m src.main_analise …`; repetir com os CSV fora do OneDrive |
| Origem oficial dos ficheiros do Visuelle 2.0 (formulário vs espelho) | K | não há registo no repositório | pergunta ao grupo (D-10) |
| Lint (ruff/pyflakes) e cobertura de código | J | ferramentas não instaladas; a auditoria não instalou nada | `pip install ruff pytest-cov`; `ruff check src tests`; `pytest --cov=src` |
| Conteúdo dos binários (PDF/DOCX do relatório, XLSX, PNG) | A5 | não abertos por regra da auditoria | abrir e comparar com os capítulos Markdown |
| Áreas D–N com um só revisor por lote (em vez de três por achado) | método | a execução em larga escala foi interrompida por consumo excessivo de recursos; a verificação passou a ser por lotes | repetir a revisão dos achados Alta com revisores adicionais, se o grupo discordar de algum |
| Achados de severidade Baixa e Sugestão | método | não foram revistos adversarialmente (só os de Média ou superior, como pede o brief) | rever na reunião do grupo |
| Número de testes recolhidos pelo pytest (208 declarados no anexo E): não se correu pytest nem --collect-only (regra 2 da tarefa); só se contaram definições por grep. | A1 | (ver texto) | — |
| Conteúdo dos ficheiros grandes/binários (PDF 11 MB, DOCX 10 MB, xlsx, 24 PNG, os 2 relatorio_consolidado*.md de 343 KB): só tamanhos, contagem de linhas e diferença de linhas por awk; não se abriram. | A1 | (ver texto) | — |
| Execução dos scripts em docs/ e em notebooks/ (dependências, caminhos, tempos): só leitura de cabeçalhos e de imports. | A1 | (ver texto) | — |
| Se existe package.json/ambiente Node fora do repositório para render_bpmn.js: não há vestígio no clone. | A1 | (ver texto) | — |
| Estado do repositório remoto no GitHub (issues, PRs, outros ramos): não consultado com gh; localmente só existe origin/main. | A1 | (ver texto) | — |
| Não foi executado python/pip (regra 2): não se verificou para que versões `pip install -r requirements.txt` resolve hoje, nem se a bateria de testes passa com elas ou com Python 3.10–3.13. | A2 | (ver texto) | — |
| A afirmação de que pandas 3.x e numpy 2.5 não publicam para Python 3.10 vem de conhecimento geral das notas de lançamento e não foi confirmada em linha. | A2 | (ver texto) | — |
| A ferramenta usada para Markdown→HTML/DOCX (Provável: pandoc, pela sintaxe de fenced divs e atributos de cabeçalho) e a usada para Mermaid→PNG não são identificáveis a partir do repositório; as opções de invocação são desconhecidas. | A2 | (ver texto) | — |
| Versões de Node.js, do pacote npm `playwright`, do `bpmnlint` e do Chromium usadas para os BPMN e para o PDF não estão registadas em lado nenhum. | A2 | (ver texto) | — |
| Conteúdo dos ficheiros binários (PDF, DOCX, XLSX, PNG) não aberto, conforme a regra 3; só tamanhos e tipo (`file`). | A2 | (ver texto) | — |
| Presença de `curl` na imagem metabase/metabase:v0.58.38 (healthcheck) e versão de Docker Desktop/Compose no computador do grupo: não documentadas e não testáveis sem executar. | A2 | (ver texto) | — |
| Minor exato de `postgres:16` descarregado no computador do grupo: não registado. | A2 | (ver texto) | — |
| Presença de `curl` na imagem metabase/metabase:v0.58.38 (usado no healthcheck, docker-compose.yml:80): não foi executado nenhum comando Docker (regra 2); se faltar, o serviço funciona mas fica 'unhealthy'. | A3 | (ver texto) | — |
| Comportamento do Docker Compose com um .env em CRLF criado por `copy` em Windows: não reexecutado; o grupo reporta validação em Windows (docs/auditoria_fase8.md:258). | A3 | (ver texto) | — |
| Erros de recolha do pytest num clone limpo sem .env (A3-05): inferidos do código, não executados (python/pytest proibidos nesta sub-área); a área B deve confirmar. | A3 | (ver texto) | — |
| Se as portas 5433/5434 estão ocupadas nesta máquina ou nas dos membros (sem comandos de rede/Docker). | A3 | (ver texto) | — |
| Conteúdo de docs/relatorio/montagem/relatorio_consolidado*.md (2×348 KB), dos .docx/.pdf e de docs/acompanhamento_projeto.xlsx: não abertos (regra 3); só tamanhos listados. | A3 | (ver texto) | — |
| Validade da ferramenta e do comando usados para gerar corpo.html (passo Markdown→HTML ausente do repositório). | A3 | (ver texto) | — |
| Se o Metabase em pt_BR mostra números e datas em formato português como afirma docs/fase7_metabase.md:199 (não executado). | A3 | (ver texto) | — |
| Se existe um histórico git anterior no ambiente de desenvolvimento Linux (/home/claude/work/Trabalho1/visuelle-tendencias) que pudesse ser publicado como ramo de arquivo; os documentos sugerem sincronização por SHA-256 de ficheiros, não por git. | A4 | (ver texto) | — |
| Convites pendentes de colaboradores (gh api invitations → HTTP 403, exige admin) e qual dos 5 membros não tem conta associada ao repositório. | A4 | (ver texto) | — |
| Conteúdo do PDF, DOCX, PNG e XLSX (não abertos por regra 3 do brief); só tamanhos, hashes e scripts geradores foram verificados. | A4 | (ver texto) | — |
| Se o plano GitHub do proprietário permite proteção de ramos ou rulesets em repositório privado. | A4 | (ver texto) | — |
| Se o código cria data/landing/gtrends/ em tempo de execução num clone limpo (área B). | A4 | (ver texto) | — |
| Se as capturas-fonte dos dashboards (fig7_3–fig7_8) existem fora do repositório; juntar_capturas.py afirma que não estão no repositório. | A4 | (ver texto) | — |
| Diferença de conteúdo entre relatorio_consolidado.md e relatorio_consolidado_docx.md (11 linhas removidas; ficheiros de 340 KB não lidos por regra 3). | A4 | (ver texto) | — |
| Conteúdo dos binários (.docx, .pdf, .xlsx, PNG) — regra 3 da auditoria; a paginação (176 páginas), a presença das 18 figuras e a ausência de identificadores no PDF assentam só em verificacao_visual.md. | A5 | (ver texto) | — |
| Conteúdo integral de relatorio_consolidado.md e _docx.md (2 × 344 KB): lidas só as primeiras 40 linhas e feitas contagens (grep -c); a diferença de 11 linhas entre os dois foi contada, não lida na íntegra. | A5 | (ver texto) | — |
| Se as capturas fig7_3–7_8 mostram «Nuna Lie» nos títulos (provável, pelo site_name e pela coleção em provisionar.py/dashboards.py) — não aberto por ser imagem. | A5 | (ver texto) | — |
| O enunciado oficial (PDF ausente do repositório): o mapa entregável → capítulo usa a checklist do CLAUDE.md e indice_proposto.md, só por títulos; a conformidade de conteúdo é da área C. | A5 | (ver texto) | — |
| Se o modelo do docente já foi recebido depois de 01/11/2026 (todos os documentos dizem «ainda não disponível»). | A5 | (ver texto) | — |
| O comando que gerou relatorio_consolidado_provisorio.docx e relatorio_consolidado_docx.md (não está em montar.py nem em render.py). | A5 | (ver texto) | — |
| Datas de modificação por ficheiro: o Git tem um único commit (2641f0f), pelo que as datas do inventário são as datas internas citadas em cada documento. | A5 | (ver texto) | — |
| Existência de um CLAUDE.md/AGENTS.md anterior no repositório: não há nenhum versionado (test -e CLAUDE.md AGENTS.md → ausentes); o único vestígio de regras anteriores é docs/contexto_novo_chat.md §0. | A5 | (ver texto) | — |
| Conteúdo dos PNG (figuras e capturas de dashboards), PDF, DOCX e XLSX: não abertos (regra 3); não se sabe se contêm «Nuna Lie» em títulos, o que determina o esforço da renomeação. | A6 | (ver texto) | — |
| Existência de issues ou pull requests no GitHub: `gh issue list` e `gh pr list` não devolveram saída (possível falta de autenticação); a ausência de trilho de revisão no remoto fica por confirmar. | A6 | (ver texto) | — |
| Quem constitui «o grupo» nas aprovações datadas de 30-31/10/2026 e se cada aprovação foi coletiva: regista-se só o que os documentos afirmam; a confirmar com o grupo. | A6 | (ver texto) | — |
| Se o Metabase v0.58 dispõe de locale pt-PT (a configuração usa pt_BR). | A6 | (ver texto) | — |
| Proporção exata de testes unitários puros face aos de integração: contada por marcadores de módulo e por grep, não por execução do pytest (regra 2). | A6 | (ver texto) | — |
| Compatibilidade real das portas 5433/5434 com os contentores dos laboratórios nesta máquina e arranque do Compose: nenhum comando docker foi executado nesta sub-área (área B). | A6 | (ver texto) | — |
| Conteúdo de docs/relatorio/montagem/relatorio_consolidado*.md (2 × 348 KB): só contado por grep, não lido. | A6 | (ver texto) | — |
| Materiais das aulas PL01–PL04 não disponíveis a esta auditoria: a conformidade com «seguir a metodologia e as técnicas das aulas» assenta só nas citações do repositório (plano §4, cap4:23, cap6:21, cap8:52, bibliografia.md:41); por isso C1-10 é «Provável». | C1 | (ver texto) | — |
| Modelo do relatório do docente: não existe no repositório nem foi fornecido; a conformidade de formato (secções, capa, estilo) não é avaliável; só se verificou que a estrutura segue os nove pontos do enunciado. | C1 | (ver texto) | — |
| Conteúdo dos entregáveis 1–9 (viabilidade, plano, requisitos, tipos de sistemas, etc.): lidos apenas os títulos e as secções necessárias a esta matriz (cap1, cap2 §2.1, cap3 §3.1–3.4, cap4 §4.1, §4.7–4.8, cap5 §5.1, §5.3–5.4, cap6 §6.1, §6.4, cap7 §7.1–7.5, §7 | C1 | (ver texto) | — |
| Dashboards do Metabase não abertos no browser: verificação feita por consulta à base metabase_app (6 dashboards, 43 cartões), pelos registos m4–m6 e pelo teste t10 (rc=0 em comandos.tsv); adequação visual e por perfil é da área I. | C1 | (ver texto) | — |
| Testes das fases 5–7 não executados por esta sub-área (regra 2): usados os registos t4–t10 de comandos.tsv (todos rc=0) e as saídas p7–p9/m4–m6 da área B; o número exato de testes aprovados por ficheiro não foi lido destes registos. | C1 | (ver texto) | — |
| O PDF do enunciado foi lido fora do repositório (Propostas_Tema_TP/); não se confirmou se o docente distribuiu a 27/10 indicações adicionais (formato da apresentação, modelo do relatório, número do grupo) que alterem a checklist. | C1 | (ver texto) | — |
| Se as versões consolidadas do relatório (docs/relatorio/montagem/relatorio_consolidado*.md, PDF e DOCX) contêm algum texto sobre big data ou 5 V que não esteja nos capítulos fonte: não abertas (regra 3); a verificação baseia-se nos cap1–cap10 e anexos. | C1 | (ver texto) | — |
| Ganho real da ZAZA em «fontes heterogéneas» com a renomeação: o enunciado fala em «empresa a idealizar»; não se verificou se o grupo já decidiu descrever fontes idealizadas além das cinco do Visuelle 2.0 (depende da decisão em C1-02). | C1 | (ver texto) | — |
| Prazos previstos por fase da Tabela 3.3 (05/11, 10/11, 19/11, 22/11, 02/12, 09/12, 14/12): só existem em docs/acompanhamento_projeto.xlsx, ficheiro excluído desta auditoria (regra 3); docs/plano_implementacao.md:119 só tem o prazo global. | C2a | (ver texto) | — |
| Tempo «20 min 38 s» da bateria rápida no computador do grupo (cap2:43; registo_progresso.md:467): específico da máquina; a auditoria confirmou a contagem (201 = 97+19+22+16+11+32+4) em execuções separadas, com tempos muito superiores (só os testes de idempotên | C2a | (ver texto) | — |
| Afirmações sobre o artigo de Skenderi et al. (2022) — Nuna Lie como «retalhista italiana de fast fashion», 5 355 produtos, 110 lojas, seis estações, clientes «anonimizados» (cap1:19,23,43; cap2:138): o artigo não foi consultado. | C2a | (ver texto) | — |
| Modelo de relatório do docente (enunciado §3): não disponível no repositório nem referido como recebido (cap3:3,121); a conformidade formal do documento final é «Ainda não aplicável». | C2a | (ver texto) | — |
| Conteúdo visual das figuras 3.1–3.3 e dos PNG dos BPMN (regra 3: não abrir PNG); verificaram-se só as fontes .mmd e .bpmn e a existência dos ficheiros. | C2a | (ver texto) | — |
| Datas de conclusão das fases (30–31/10/2026) e de aprovação dos capítulos (31/10/2026): documentadas em docs/registo_progresso.md e nos cabeçalhos; não auditáveis no Git (um único commit, 2026-11-01). | C2a | (ver texto) | — |
| Materiais das aulas PL01–PL04 e projeto de referência NextByte, citados como fontes do método (cap4:23-24): não estão no repositório. | C2a | (ver texto) | — |
| Lógica «ON CONFLICT» citada em RO2 (cap4:91): não lida no loader; verificou-se apenas o efeito idempotente (scratchpad/evidencias/i6-comparar-impressoes.out: 42 tabelas iguais em conteúdo de negócio após a 2.ª execução, estado_factos iguais). | C2a | (ver texto) | — |
| Figuras PNG (fig5_1–fig7_8) e ficheiros .bpmn não abertos (regra 3): a coerência das figuras foi avaliada só nas fontes .mmd; as afirmações de cap6:266 (XML bem formado, bpmn-moddle sem avisos, 0 problemas no bpmnlint) não foram verificadas. | C2b | (ver texto) | — |
| Cabeçalhos «Aprovado pelo grupo (31/10/2026)» nos capítulos 5–7: processo não verificável no repositório (um só commit; ver A6-05). | C2b | (ver texto) | — |
| Resultados declarados «no computador do grupo» (cap6:402-408: 195 e 201 testes aprovados; cap7:422: 32 testes da Fase 7 e verificar_fase7 12/12): não reproduzíveis nesta área; a área B correu baterias próprias (scratchpad/evidencias/t1–t10, i8, m5) que não ana | C2b | (ver texto) | — |
| Scripts da análise exploratória (notebooks/analise_exploratoria/*.py) não executados (regra 2 e dependência do dataset); só recalculei as médias dos CSV versionados. | C2b | (ver texto) | — |
| Conteúdo efetivo de dw.dim_modelo.alvo na base («D+14 e D+84») inferido de src/analise/catalogo_modelos.py:12 e de loader.carregar_dim_modelo; não consultado diretamente (Provável). | C2b | (ver texto) | — |
| Capturas dos dashboards (fig7_3–fig7_8) vs dashboards provisionados na instância da auditoria: não comparadas (PNG). | C2b | (ver texto) | — |
| Tabelas 7.10 e 7.16 (período 2019-12-23 a 2020-02 e efeito do Google Trends): coerentes por leitura com o Anexo G e com p9-verificar-fase6.out, mas não recomputadas por SQL. | C2b | (ver texto) | — |
| cap5:65 («os cinco hashes são iguais no ambiente de desenvolvimento e no computador do grupo») e cap5:317 (comparação entre ambientes via Metabase): não verificáveis a partir do repositório. | C2b | (ver texto) | — |
| Afirmação de cap6:365 sobre tempos da carga inicial (4,5 min → 1 min 40 s): não cruzada com comandos.tsv da área B nesta área. | C2b | (ver texto) | — |
| Se o modelo do docente foi recebido depois de 01/11/2026: não está no repositório nem na pasta do TP (Propostas_Tema_TP só tem o enunciado e as propostas); todos os documentos dizem «ainda não disponível». | C2c | (ver texto) | — |
| O resultado «201 aprovados, 0 ignorados, 0 falhados; 20 min 38 s» no computador do grupo (cap8:141; Anexo E:59): não há registo bruto versionado; só foi possível confirmar 201/201 noutra máquina Windows (área B). | C2c | (ver texto) | — |
| «SHA-256 dos 65 ficheiros de código, SQL e configuração igual ao do computador do grupo» (cap8:210; Anexo F:58): não recontado nem recalculado. | C2c | (ver texto) | — |
| Conteúdo do PDF e do DOCX consolidados (176 páginas, 18 figuras, ausência de identificadores e credenciais, estilos do DOCX): não abertos por regra da auditoria; assenta em verificacao_visual.md. | C2c | (ver texto) | — |
| O comando exato que gerou corpo.html e o DOCX (presumivelmente pandoc, pela sintaxe `{.unnumbered}` e `::: {.figura}`): não está em nenhum ficheiro do repositório. | C2c | (ver texto) | — |
| Existência e valor do DOI de Skenderi et al. (2022) e das referências sugeridas para bootstrap em blocos e BPMN: não pesquisados na web (só leitura local). | C2c | (ver texto) | — |
| Causa da variância dos tempos dos testes de idempotência (t4 1 448 s e t6 909 s isolados vs 196–199 s em conjunto no i8): a nota em comandos.tsv refere pouca memória no sistema; não foi diagnosticado. | C2c | (ver texto) | — |
| Se a comparação com o DW do grupo através do Metabase (Anexo F.1, 14 objetos) foi feita como descrito: só o texto do repositório; a área B comparou com os JSON de docs/auditoria/e2e/, não com o DW do grupo. | C2c | (ver texto) | — |
| Achado B-10: pgAdmin 4 não faz parte da stack (não há serviço no compose) e a ligação do pgAdmin desktop às bases da auditoria não foi verificada (sem in | B | evidência não verificada | ver secção 5 |

---

## Anexo C. Entradas prontas a colar

### C.1 `docs/diario.md`

```markdown
## 2026-11-07/08 — Auditoria inicial externa (só leitura)

- **Feito:** auditoria completa do commit 2641f0f (áreas A–N), com execução num clone limpo em Windows (stack Docker isolada `zaza_auditoria`, portas 15434/15433/13000). Relatório em `docs/auditoria/2026-11-08-auditoria-inicial.md`.
- **Decisões:** nenhuma tomada; 14 decisões propostas (D-01 a D-14, secção 9 do relatório) e 18 ADR retroativos em rascunho (`docs/auditoria/adr-rascunhos/`, estado Proposta).
- **Testes corridos e resultado:** pipeline do README sem erros (≈ 24,5 min nesta máquina); `verificar_fase5` 18/18, `verificar_fase6` 13/13, `verificar_fase7` 12/12; idempotência confirmada (2.ª execução: 42 tabelas iguais nos dados de negócio); pytest 208/208 (201 rápidos, 5 `completo`, 2 `lento`); 1 falha esperada num clone fresco antes da carga do Google Trends (`data/landing/gtrends`, achado B-01).
- **Próximos passos:** reunião de decisões D-01, D-02, D-03, D-04, D-10, D-11, D-14 até 13/11; pedir o modelo do relatório ao docente; PR de higiene (secção 7.4, passo 1).
```

### C.2 Esqueleto de `docs/rastreabilidade.md`

Requisito → componente → evidência → secção do relatório, preenchido com o que existe hoje (estados da secção 4).

| Requisito (enunciado / CLAUDE.md §3) | Componente(s) | Evidência (ficheiros, testes) | Secção do relatório | Estado |
|---|---|---|---|---|
| Retalho especializado, cenário big data, 5 V | sistema completo | (falta o enquadramento) | cap. 1 | Em falta no relatório |
| Fontes heterogéneas; vendas + ≥ 1 fonte distinta | origem (talões, relatório, reposições, descontos); Google Trends | `database/sources/origem_schema.sql`; `src/etl/extratores/extract_gtrends.py`; `tests/test_fase1_origem.py`; `tests/test_fase4_google_trends.py` | cap. 5 §5.1; cap. 6 | Cumprido (mínimo); só estruturadas |
| Arquitetura em camadas, ingestão, transformação, limpeza, preparação | `raw`/`stg`/`dw`/`ml`/`ctl`; ETL Python | `database/dw/01–11`; `src/main_etl.py`; `tests/test_fase2_dw.py`; `tests/test_fase3_factos.py` | cap. 5 §5.4; cap. 6 | Cumprido |
| Métricas: crescimento, aceleração, situações extraordinárias | `dw.fact_tendencia_atributo` | `src/analise/indicadores.py`; `tests/test_fase5_analise.py` | cap. 7 §7.1 | Cumprido |
| Séries temporais para prever a procura | `dw.fact_previsao` (nível atributo) | `src/analise/previsao.py`; `tests/test_fase6_previsao.py` | cap. 7 §7.3 | Cumprido |
| ML para deteção precoce | `dw.fact_previsao` (nível produto); `ml.variaveis_produto_d14` | `src/analise/deteccao_precoce.py`; `src/analise/variaveis.py`; `tests/test_fase5_analise.py` | cap. 7 §7.2 | Cumprido; antecedência por medir (H-01) |
| Avaliação com métricas + análise crítica | `dw.vw_avaliacao_modelo`; `ml.comparacao_atributo`; `ml.avaliacao_deteccao` | `database/dw/10_vistas.sql`; `src/analise/avaliacao.py`; `tests/test_fase6_previsao.py` | cap. 7 §7.5; cap. 9 | Cumprido; pressupostos por explicitar (C2c-02) |
| Áreas operacionais (recursos, serviços, informação, integração no SI) | — | Tabela 4.9 | cap. 4 §4.7 | Parcial (C1-04) |
| Metodologia e técnicas das aulas | watermark, quarentena, STM, BPMN | `docs/relatorio/anexos/B_mapeamentos_fonte_destino.md`; `D_diagramas_bpmn.md` | cap. 3, 6 | Parcial (C1-10) |
| Entregável 1 — contexto, motivação, objetivos | — | `docs/relatorio/cap1_introducao.md` | cap. 1 | 71% |
| Entregável 2 — viabilidade | — | `cap2_viabilidade.md` | cap. 2 | 100% |
| Entregável 3 — plano e componentes | Compose, serviços | `cap3_planeamento.md`; `docker/docker-compose.yml` | cap. 3 | 100% |
| Entregável 4 — plano de requisitos + perfis↔processos | perfis, RSD/RO/RC/RM | `cap4_requisitos.md` (Tabelas 4.7, 4.8) | cap. 4 | 75%; sem plano de levantamento (C2a-01) |
| Entregável 5 — tipos de sistemas de dados | origem OLTP, DW, `ml` | `cap5_sistemas_de_dados.md`; `database/` | cap. 5 | 75% |
| Entregável 6 — sistema de integração | ETL incremental | `cap6_integracao.md`; `src/etl/`; `src/main_etl.py` | cap. 6 | 82% |
| Entregável 7 — visualização e análise com ML | Metabase (6 dashboards); modelos | `cap7_visualizacao_analise.md`; `src/metabase/`; `database/queries/` | cap. 7 | 95% |
| Entregável 8 — construção, validação, ferramentas | testes, validação ponta a ponta | `cap8_construcao_validacao.md`; `tests/`; `docs/validacao_e2e.md`; esta auditoria | cap. 8 | 67%; alternativas das ferramentas por explicitar (C2b-03) |
| Entregável 9 — análise crítica e melhorias | — | `cap9_analise_critica.md`; `cap10_conclusao.md` | cap. 9–10 | 83% |
