# Passagem de contexto para um novo chat

**Projeto:** ESD 2026/27, Nuna Lie / Visuelle 2.0. Deteção precoce de tendências e previsão da procura.
**Preparado a:** 30/10/2026, 23:15 (Europe/Lisbon), depois de concluídas as Fases 0, 1 e 2.
**Atualizado a:** 31/10/2026 — **Fases 0 a 7 concluídas.** **Fase 8:** auditoria técnica aprovada e correções aplicadas (M1–M3, B1–B3, B5–B6; I72–I74). No computador do grupo: 43 cartões, `verificar_fase7` 12/12, 32 testes da Fase 7. Índice do relatório aprovado; Capítulos 5 e 6 aprovados; Capítulo 7 em revisão. Correção I75: carga inicial de `factos_internos` retomável depois de uma falha parcial (3 testes novos). Computador do grupo: bateria rápida 201 passed, 0 skipped, 7 deselected.
**Próximo passo:** aprovar o índice e escrever o relatório capítulo a capítulo (modelo do docente ainda não disponível).

Este documento foi escrito a partir do estado real dos ficheiros e das bases, verificado a 30/10/2026:

- **Ficheiros:** os 81 ficheiros do repositório no computador do grupo têm os mesmos SHA-256 que no ambiente de desenvolvimento.
- **Bases:** as bases de desenvolvimento foram consultadas só em leitura.

As bases do computador do grupo não são acessíveis a partir do chat. O estado delas conhece-se pelos testes que o utilizador correu.

---

## 0. Regras de trabalho com o utilizador (obrigatórias)

1. **Trabalha-se por fases.** Nunca se avança de fase sem autorização explícita do utilizador. No fim de cada fase:
   - apresentar um resumo (tabelas, relações, testes, problemas);
   - esperar a validação do utilizador no computador dele.
2. **Não alterar, apagar nem recriar `visuelle_origem`.** Já foi validada no computador do grupo.
3. **Evitar operações destrutivas.** Os 2 testes marcados `lento` apagam e recriam a origem, por isso não se correm no computador do grupo. Não se apagam ficheiros: no computador do grupo a eliminação está bloqueada, e o utilizador apaga os ficheiros auxiliares ele próprio.
4. **Não afirmar que algo está concluído sem confirmação.** Uma fase só fica "concluída" depois de o utilizador a validar no computador dele.
5. **A documentação acompanha cada fase.** Em cada uma atualiza-se:
   - `docs/faseN_*.md`;
   - `docs/decisoes.md`;
   - `docs/registo_progresso.md`;
   - `docs/acompanhamento_projeto.xlsx`;
   - `README.md`.
6. **Língua e ambiente do utilizador.**
   - Português de Portugal.
   - Windows, Docker Desktop, PowerShell e `.venv` ativado, na pasta
     `C:\Users\MSi\Desktop\Mestrado\1\Engenharia de Sistemas de Dados\Trabalho1\visuelle-tendencias`.
   - Os CSV estão em `Trabalho1\visuelle2\visuelle2` (`DADOS_ORIGEM_DIR=../visuelle2/visuelle2`).

---

## 1. Contexto do trabalho

- **Unidade curricular:** Engenharia de Sistemas de Dados (ESD). Mestrado em Inteligência Artificial, Universidade do Minho, 1.º ano, 1.º semestre de 2026/27.
- **Enunciado:** "Conceção e Implementação de um Sistema de Análise de Dados". O domínio é a análise de tendências de aquisição de produtos no retalho especializado, com *big data*. O PDF está em `Trabalho1\202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf` e também nos ficheiros do projeto ESD.
- **Datas:** a discussão foi a 27/10/2026. A **entrega é a 20/12/2026, até às 24h**:
  - por correio eletrónico para `abelha@di.uminho.pt` e `d12724@di.uminho.pt`;
  - assunto: "MIA-ESD-2026-27 – Entrega do Trabalho Prático (Grupo XX)";
  - corpo: número e constituição do grupo, designação do trabalho e um endereço para confirmação.
- **Obrigatório pelo enunciado:**
  - arquitetura em camadas que acolha várias fontes heterogéneas;
  - ingestão, transformação, limpeza e preparação;
  - **dados históricos de vendas + pelo menos uma fonte adicional de natureza distinta** (pesquisa online, opiniões ou redes sociais simuladas);
  - **métricas quantitativas de tendência**: crescimento, aceleração da procura, deteção de situações extraordinárias;
  - **séries temporais** para modelar e prever a procura de produtos ou categorias;
  - **avaliação dos modelos com métricas apropriadas**;
  - **análise crítica**: limitações, pressupostos, aplicação real.
- **Os 9 pontos do relatório**, que segue o modelo do docente (ainda não fornecido):
  1. contexto e objetivos;
  2. viabilidade;
  3. plano e caracterização do sistema;
  4. levantamento de requisitos e perfis de utilização associados aos processos;
  5. sistemas de dados;
  6. sistema de integração;
  7. visualização, análise e ML;
  8. construção, validação, documentação e justificação das ferramentas;
  9. análise crítica.
- **Análise por área operacional:** recursos, serviços, informação e integração de cada área.

## 2. Referências utilizadas e o que aproveitámos

As notas detalhadas estão no projeto ESD: `claude/referencias-aulas-e-projeto-2025.md`.

| Referência | O que aproveitámos |
|---|---|
| PL01 (extração em lote, JSON) | Mapeamento fonte-destino (STM) por carga; validações |
| PL02 (*streaming* MQTT) | Classificação *batch*/*streaming* e *push*/*pull*; tratamento explícito de inválidos; **BPMN** de cada carga |
| PL03 (*batch* + CDC de ficheiros) | Agregações em lote idempotentes com `INSERT … ON CONFLICT DO UPDATE` |
| PL04 (qualidade + CDC de base de dados) | Origem "suja" preservada para o ETL; **tabela de lookup** (`dim_atributo` atributo → termo); **watermark guardado no destino, na mesma transação da carga**; CDC por auditoria (*trigger*) apresentado só como alternativa de produção |
| PL05 (modelação relacional, outra UC) | Apoio à modelação da origem |
| Projeto NextByte 2025/26 (17/20) | Estrutura de pastas e do relatório (viabilidade em 4 eixos, planeamento com Gantt, requisitos RSD/RO/RC/RM com MoSCoW, Kimball, STM por fonte, BPMN por carga, um dashboard por requisito, análise crítica); quarentena; Metabase |
| Erros da NextByte a **não repetir** | Relatório que descrevia o que o código não fazia (zonas de estágio, SCD4 não povoado, NLP diferente); repositório não reproduzível (`popular.sql` vazio, CSV com 3 linhas); exceções engolidas; chaves recalculadas a cada execução. **Aqui:** tudo o que o relatório disser tem de existir no código e ser coberto por testes |

## 3. Empresa e dataset

- **Empresa:** Nuna Lie, retalhista italiana de moda *fast fashion*. É uma empresa real e é a fonte do dataset.
- **Dataset:** Visuelle 2.0. Os 5 CSV originais estão em `Trabalho1\visuelle2\visuelle2` e a integridade é verificada por `data/sources/manifesto_sha256.csv`.

| Ficheiro | Bytes | SHA-256 (início) | Conteúdo |
|---|---|---|---|
| `sales.csv` | 13 067 793 | 79ed6a1c… | Relatório de 12 semanas após o lançamento por par produto×loja; **subconjunto selecionado**: 106 850 pares |
| `customer_data.csv` | 116 379 833 | 64dea3dd… | Talões de clientes fidelizados: 3 184 162 linhas, 3 232 399 unidades, 665 285 clientes, 01/12/2016 a 24/06/2021 |
| `price_discount_series.csv` | 8 081 940 | 43ca8e38… | Preço normalizado e desconto semanal, **só para os pares de `sales.csv`** |
| `restocks.csv` | 16 844 442 | 41cce094… | 949 766 reposições semanais (ano/semana ISO) de **379 562 pares**, 28/11/2016 a 14/02/2022, 4 943 230 unidades |
| `vis2_gtrends_data.csv` | 78 653 | f87881f5… | Google Trends: 220 semanas (05/10/2015 a 16/12/2019) × 96 termos |

**Principais características verificadas:**

- **Produtos e lojas:**
  - 5 577 produtos: 5 355 com atributos e 222 que só aparecem nos talões, sem atributos;
  - estações AW17–AW19 e SS17–SS19;
  - atributos: 27 categorias, 10 cores, 59 tecidos;
  - 129 lojas, sem atributos (sem região nem tipo).
- **Cobertura parcial de `sales.csv`:** tem 28% dos pares abastecidos e cerca de metade do volume. Os pares incluídos têm mais stock e mais reposições, ou seja, **a seleção depende do resultado**.
- **Talões vs relatório:** os talões cobrem cerca de 84% das unidades do relatório nos pares comuns. Há cerca de 30% das unidades dos talões fora das janelas ativas.
- **Datas:**
  - os lançamentos no relatório vão de 28/11/2016 a 30/12/2019;
  - as semanas do relatório vão até 16/03/2020;
  - 10 087 reposições têm `semana_inicio` > 23/02/2020, das quais 5 238 em 2021–2022;
  - os talões a partir de 24/02/2020 são 33 477 linhas e 33 991 unidades; há uma quebra COVID em 03/2020.
- **Anomalias** (preservadas na origem):
  - 3 386 unidades negativas no relatório, só nas semanas 4, 5, 9 e 10;
  - 1 desconto `NaN` (produto 4613, loja 102, semana 0);
  - 1 duplicado exato nos talões;
  - 1 chave duplicada nas reposições (3848 / 19 / 2019-W27, quantidades 1 e 8);
  - 3 clientes anómalos: 170903 (34 346 linhas), 171118 (12 367) e 171119 (9 196);
  - cliente 0.
- **Google Trends:**
  - 3 séries a −1 (`polyviscous`, `muslin cotton or silk`, `fluid polyviscous`);
  - séries esparsas: 6 com mais de 50% de zeros (`gitana skirt`, `dainetto`, `chambree`, `viscose twill`, `milano stitch`, `shiny jersey`). A proposta referia 8, por isso o critério exato fixa-se na Fase 4;
  - 8 termos ambíguos (`goose`, `nice`, `cloth`, `technical`, `fluid`, `mutton`, `scottish`, `hron`);
  - cada série está normalizada ao seu próprio máximo, por isso não se compara o nível entre termos.

## 4. Análises exploratórias (concluídas antes da implementação)

Scripts e resultados em `notebooks/analise_exploratoria/` (README com os comandos).

| Teste | Resultado |
|---|---|
| **1 — Google Trends vs intensidade de vendas** (diferenças homólogas, efeitos fixos de semana, placebo) | Efeito nulo em categorias, cores e tecidos. Com a definição B (todos os pares abastecidos) o p placebo é sempre ≥ 0,32 (`teste4_teste1_defB.csv`). Os coeficientes negativos das cores com a definição A (`sales.csv`) não são robustos |
| **2a — Primeiros 14 dias de talões → resto do ciclo por produto** (origem móvel trimestral em 2019; alvo nos talões) | Médias das 4 origens, de M0 (só lançamento) para M2 (+ talões D1–14): WAPE **0,449 → 0,396**, Spearman **0,45 → 0,64**, precisão no top-10% **0,40 → 0,47**. Com 7 dias não há ganho. M1/M3 (+GT) não melhoram de forma consistente. Foi medido com o `release_date`, por isso **tem de ser revalidado na Fase 5** com o lançamento baseado nas reposições |
| **2b / 3b — *Momentum* dos talões por atributo** (intensidade semanal; base: sazonal ingénuo **puro**) | Categoria, definição B: ganho de MAE de **+12% a 1 semana, +5,5% a 4 semanas, +3% a 8 semanas** (IC95 > 0 até 4 semanas). O sazonal ingénuo com constante é a referência secundária |
| **Google Trends no mesmo esquema** | Nunca melhora: −0,4% a +0,4% face ao B0 com constante, com intervalos que incluem 0 |
| **3 — Meteorologia** (observada e oráculo com o tempo real futuro, por loja e por atributo) | Sem ganho, nem com o oráculo. A chuva está a zero no ficheiro. **Excluída** do pipeline |
| **4 — Robustez** (definições A vs B de pares ativos; B0 puro vs com constante) | As conclusões mantêm-se |

**Conclusão:** a deteção precoce real está nos **sinais internos** (as primeiras 2 semanas de talões). O Google Trends cumpre o requisito de fonte de natureza distinta, mas é apresentado como **hipótese testada sem valor preditivo**. Comentários sintéticos foram rejeitados: a antecedência encontrada seria a que lá se pusesse.

## 5. Decisões definitivas

O registo completo está em `docs/decisoes.md` (D1–D10, C1–C3, I1–I27).

- **Fontes:**
  - os 4 CSV internos → PostgreSQL `visuelle_origem` (D1);
  - `vis2_gtrends_data.csv` → lido diretamente pelo ETL em Python, classificado como **estruturado**, **não apresentado como preditivo** (D2).
- **Tecnologias:**
  - PostgreSQL 16 em 2 serviços Docker (origem na porta 5434, DW na 5433, UTC);
  - Python 3.10+ (pandas, SQLAlchemy 2, psycopg2, numpy, scipy, scikit-learn, statsmodels);
  - pytest;
  - Metabase na Fase 7;
  - um único `docker-compose.yml` e um único `.env` na raiz (I1–I4).
- **Excluídos:** MongoDB, Spark, Kafka, Airflow, comentários sintéticos, meteorologia, imagens (`image_path` só como metadado na origem), `stfore_*.csv` (D3, D9, D10).
- **Carga incremental simulada, não CDC (D6):**
  - funciona com `--data-referencia` + watermark por data de negócio;
  - o CDC real (*trigger* de auditoria ou leitura de log) entra só como alternativa de produção, no relatório.
- **Preservação:** os CSV nunca são alterados nem copiados (D5); as compras ficam ao nível da linha de talão (D8).
- **Lacuna declarada:** não há dados não estruturados. A heterogeneidade justifica-se pela origem, pelo canal, pelo grão e pela semântica.

## 6. Arquitetura do sistema

```
visuelle_origem (PostgreSQL 16, :5434)      visuelle_dw (PostgreSQL 16, :5433)                     Metabase (Fase 7)
 esquema origem:                             raw ─ cópia de cada extração (execucao_id)            só leitura,
  produto, loja, cliente,          ETL        stg ─ transitório (UNLOGGED), limpo e tipado          esquema dw
  compra_cliente,                ─Python─▶    dw  ─ 5 dimensões + 6 factos (Kimball)    ───────▶
  lancamento_produto_loja,     (data de       ml  ─ painel par×semana, variáveis, conjuntos de treino
  venda_semanal_relatorio,      referência    ctl ─ execuções, watermarks, erros, regras, quarentena
  desconto_semanal, reposicao   + watermark)
  (+ importacao, técnica)
CSV Google Trends ──ETL (cópia datada em data/landing/gtrends/)──▶ raw   (Fase 4)
Modelos (Python): resultados gravados em dw.fact_previsao / fact_tendencia_atributo; ficheiros em modelos/
```

- **Separação:** origem e DW estão em servidores distintos, sem `dblink`/`postgres_fdw` (I15, testado).
- **Importação da origem:** é um *bootstrap* (`src/bootstrap/importar_origem.py`) e não faz parte do ETL.
- **Orquestração:** `src/main_etl.py`, com registo em `ctl.execucao`; não há orquestrador externo.

## 7. Modelo de dados

### 7.1 Origem `visuelle_origem` (esquema `origem`)

Implementada e validada.

| Tabela | PK | FK | Linhas | Notas |
|---|---|---|---|---|
| `loja` | `loja_id` | — | 129 | |
| `produto` | `produto_id` | — | 5 577 | `estacao`, `categoria`, `cor`, `tecido`, `caminho_imagem`, `atributos_conhecidos` |
| `cliente` | `cliente_id` | — | 665 285 | Inclui o cliente 0 |
| `compra_cliente` | `linha_id` (nº da linha no CSV) | cliente, loja, produto | 3 184 162 | `data_hora` timestamp, `quantidade` |
| `lancamento_produto_loja` | (`produto_id`, `loja_id`) | produto, loja | 106 850 | `data_lancamento` (= `release_date`), `preco_normalizado`, `total_reposto_reportado`, `indice_origem` |
| `venda_semanal_relatorio` | (`produto_id`, `loja_id`, `semana_ciclo` 0–11) | → lançamento | 1 282 200 | `semana_inicio` = lançamento + 7×k; `unidades` integer |
| `desconto_semanal` | idem | → lançamento | 1 282 200 | `desconto` double, com 1 `NULL` |
| `reposicao` | `reposicao_id` (nº da linha) | produto, loja | 949 766 | `ano_iso`, `semana_iso`, `semana_inicio` (segunda-feira ISO), `quantidade` |
| `importacao` (técnica) | `ficheiro` | — | 4 | SHA-256, bytes, linhas e destino de cada CSV |

Tem 9 FK e 19 índices no total (as FK e os índices de negócio foram criados depois do `COPY`).

**Relações:**
- `cliente 1─N compra_cliente N─1 produto/loja`;
- `produto 1─N reposicao N─1 loja`;
- `produto/loja 1─N lancamento_produto_loja 1─N venda_semanal_relatorio / desconto_semanal`.

### 7.2 Data Warehouse `visuelle_dw`

#### Camada `ctl` (implementada)

| Tabela | Uso |
|---|---|
| `execucao` | `execucao_id` (identity); `processo`, `etapa`, `modo` (inicial/incremental/completo), `data_referencia`, `inicio`, `fim`, `estado` (em_curso/sucesso/falha), `linhas_lidas`, `linhas_carregadas`, `linhas_quarentena`, `mensagem`, `parametros` (jsonb) |
| `watermark` | PK `fonte`; `ultima_data_negocio` (pode ser NULL), `data_referencia` (Fase 3), `execucao_id` (FK). Uma linha por fonte interna desde a Fase 3 |
| `erro` | Exceções por execução |
| `regra_qualidade` | Catálogo Q01–Q10 com a ação de cada regra (`rejeitar`/`sinalizar`/`corrigir`) |
| `quarentena` | `regra` (FK), `execucao_id` (FK, 1.ª deteção), `ultima_execucao_id`, `ultima_detecao_em`, `fonte`, `tabela_destino`, `chave_origem`, `registo` (jsonb), `resolvido`, `resolucao`. **Desde a Fase 3: único por (regra, fonte, chave_origem)** (I29) |
| `quarentena_detecao` (Fase 3) | PK (`quarentena_id`, `execucao_id`), `detetado_em`, `detalhe` (jsonb): histórico das validações |
| `script_sql` (Fase 3) | ficheiros `database/dw/*.sql` aplicados (nome, SHA-256, modo); usado por `criar_dw --atualizar` (I33) |

**Regras de qualidade:**

| Regra | Descrição |
|---|---|
| Q01 | Unidades negativas |
| Q02 | Desconto em falta |
| Q03 | Duplicado no talão |
| Q04 | Chave de reposição duplicada |
| Q05 | Cliente anómalo |
| Q06 | Fora do período (≥ 24/02/2020) |
| Q07 | Produto sem atributos |
| Q08 | FK inexistente |
| Q09 | Google Trends −1 |
| Q10 | Google Trends esparso |

#### Camadas `raw` e `stg`

- Dimensões: `raw.produto`, `raw.loja` e `raw.produto_marco` (primeira reposição e primeira compra à data de referência), com PK (`execucao_id`, id). Desde a Fase 3 só ganham linhas quando o registo é novo ou mudou (I31); as cópias da Fase 2 ficam como histórico.
- Factos (Fase 3): `raw.compra_cliente`, `raw.reposicao`, `raw.venda_semanal_relatorio`, `raw.desconto_semanal` (só o incremento de cada execução) e `raw.lancamento_produto_loja` (preço do par, versionado; sem `release_date`).
- `stg.produto`, `stg.loja`, `stg.compra_cliente`, `stg.reposicao`, `stg.relatorio_vendas`, todas `UNLOGGED`.

#### Dimensões (implementadas)

| Dimensão | Linhas | Chave | Conteúdo |
|---|---|---|---|
| `dim_data` | 2 922 (01/01/2015 a 31/12/2022) | `data_key` AAAAMMDD | dia ISO, nome, fim de semana, semana e ano ISO, `inicio_semana` + `inicio_semana_key` (segunda-feira, usada pelos factos semanais), mês, trimestre, ano, dia do ano, feriados nacionais italianos (12 por ano, Páscoa por Meeus), `periodo_saldos` (inverno 5/jan–28/fev; verão do 1.º sábado de julho a 31/ago), `periodo_extraordinario` (COVID 09/03–17/05/2020, **só descritivo**) |
| `dim_atributo` | 96 + 2 membros (-1 desconhecido, -2 não aplicável) | `atributo_key` | `tipo` (categoria/cor/tecido), `valor`, `termo_pesquisa`, `termo_ambiguo`, `tem_serie_gt` e `qualidade_gt` (preenchidos na Fase 4; `qualidade_gt` só descritivo). Funciona como lookup atributo → termo (PL04) |
| `dim_produto` | 5 577 + 2 membros | `produto_key` (`produto_id` UK) | `estacao`, `tipo_estacao`, `ano_estacao`; **3 papéis** `categoria_key`/`cor_key`/`tecido_key` → `dim_atributo` (os 222 sem atributos → -1); `atributos_conhecidos`; `data_lancamento_ref` + `origem_data_lancamento` (5 346 por reposição + 7 dias, 231 por 1.ª compra, à data de referência 24/02/2020). **Sem preço nem agregados** |
| `dim_loja` | 129 | `loja_key` (`loja_id` UK) | Sem `presente_no_relatorio`, que foi retirado por fuga de informação |
| `dim_modelo` | 26 | `modelo_key`; UNIQUE (`codigo`, `nivel`, `versao`) | `nivel` produto/categoria/cor/tecido, `familia`, `alvo`, `variaveis`, `usa_gt`, `usa_taloes`. Catálogo em `src/analise/catalogo_modelos.py`: P_INGENUO_CAT, P_M0, P_M1_GT, P_M2_TALOES, P_M3_TALOES_GT; e, para cada nível de atributo, A_B0_PURO, A_B0_CONST, A_ETS, A_MOMENTUM, A_MOMENTUM_ACEL, A_GT, A_MOMENTUM_GT |

- **Cargas:** SCD tipo 1 com `INSERT … ON CONFLICT DO UPDATE`. As chaves artificiais mantêm-se estáveis entre recargas (testado).
- **Membros especiais** só em `dim_atributo` e `dim_produto` (I20). Noutras dimensões, os valores inválidos vão para a quarentena (Q08).
- **Totais no DW de desenvolvimento:** 10 FK e 30 índices.

#### Factos (6 previstos; os 3 internos implementados na Fase 3)

| Facto | Fase | Tipo | Grão | Dimensões |
|---|---|---|---|---|
| `fact_compra` | 3 | Transação | 1 linha de talão (`linha_id`, `cliente_id` degenerados) | data, produto, loja |
| `fact_reposicao` | 3 | Transação | produto × loja × semana ISO (duplicados somados) | data (segunda-feira), produto, loja |
| `fact_relatorio_vendas` | 3 | Snapshot periódico | produto × loja × semana do ciclo (subconjunto `sales.csv`) | data (segunda-feira), produto, loja |
| `fact_interesse_pesquisa` | 4 ✅ | Snapshot periódico | atributo × semana (21 120 = 220 × 96) | data (segunda-feira), atributo |
| `fact_tendencia_atributo` | 5 | Derivado | atributo × semana | data, atributo |
| `fact_previsao` | 5–6 | Derivado | modelo × nível × entidade × origem × período-alvo | modelo, data (origem e alvo), produto (-2 se atributo), atributo (-2 se produto) |

Previsto também:
- `dw.vw_avaliacao_modelo`, uma vista sobre `fact_previsao`, sempre agrupada por `nivel` (C3);
- na camada `ml`: `ml.painel_par_semana` e `ml.variaveis_produto_d14` (Fase 5).

Factos internos implementados (Fase 3): medidas `unidades_fidelizadas` (talões) e `unidades_reportadas` / `unidades_reportadas_validas` (relatório) — nomes distintos, nunca se somam (I35); indicadores `cliente_anomalo`, `cliente_desconhecido`, `fora_periodo`, `chave_duplicada`, `unidades_negativas`, `desconto_em_falta`; `execucao_id` para linhagem.

Diagramas: `docs/diagramas/modelo_origem.png`, `docs/diagramas/modelo_dw_fase2.png` e `docs/diagramas/modelo_dw_fase3.png`.

## 8. Estrutura de pastas (estado real a 30/10/2026)

```
Trabalho1/
├── 202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf
├── visuelle2/visuelle2/            CSV originais (nunca alterados). A subpasta "Claude outputs"
│                                   tem cópias ANTIGAS de documentos: não são a referência
└── visuelle-tendencias/            repositório (fonte de verdade)
    ├── .env / .env.example         configuração única (Docker + Python)
    ├── README.md, requirements.txt, pytest.ini, .gitignore
    ├── docker/docker-compose.yml   postgres_origem (5434), postgres_dw (5433)
    ├── data/sources/               README.md, manifesto_sha256.csv
    ├── data/landing/gtrends/       vazio (Fase 4)
    ├── database/sources/           origem_schema.sql, origem_indices.sql
    ├── database/dw/                01_esquemas.sql, 02_ctl.sql, 03_raw.sql, 04_stg.sql, 05_dimensoes.sql
    ├── database/queries/           vazio (Fase 7)
    ├── docs/                       proposta_tecnica.md, plano_implementacao.md, decisoes.md,
    │                               fase0_ambiente.md, fase1_origem.md, fase2_dw.md,
    │                               registo_progresso.md, contexto_novo_chat.md, acompanhamento_projeto.xlsx,
    │                               diagramas/ (modelo_origem.*, modelo_dw_fase2.*), relatorio/ (vazio)
    ├── notebooks/analise_exploratoria/   scripts dos testes 1–4 + resultados/*.csv
    ├── src/
    │   ├── config.py                carregar_config, verificar_ficheiros_fonte, ConfigError, BaseDados.url()
    │   ├── main_etl.py              --etapa dimensoes --data-referencia (padrão 2020-02-24)
    │   ├── bootstrap/               importar_origem.py (--recriar), criar_dw.py (--recriar só nos esquemas do DW)
    │   ├── etl/extratores/          extract_origem.py (produtos, lojas, marcos à data)
    │   ├── etl/transforms/          transform_dimensoes.py (calendário, produtos, atributos)
    │   ├── etl/loaders/             loader.py (COPY + cargas das dimensões)
    │   ├── analise/                 catalogo_modelos.py
    │   └── utils/                   bd.py, integridade.py, controlo.py, quarentena.py
    ├── tests/                       test_fase0_{config,integridade,bases,docker}.py,
    │                                test_fase1_origem.py, test_fase1_reimportacao.py, test_fase2_dw.py
    ├── modelos/                     vazio (Fase 5)
    └── fase2.tar.gz                 ficheiro auxiliar de transferência; pode ser apagado pelo utilizador
```

**Funções úteis já existentes:**

| Módulo | Funções |
|---|---|
| `src/utils/bd.py` | `criar_engine`, `verificar_ligacao` |
| `src/utils/controlo.py` | `iniciar_execucao` e `terminar_execucao` (transação própria), `registar_erro`, `ler_watermark` (`SELECT … FOR UPDATE`), `atualizar_watermark` (upsert que **não recua**) |
| `src/utils/quarentena.py` | `enviar(conn, execucao_id, regra, fonte, tabela_destino, df, colunas_chave)` |
| `src/etl/loaders/loader.py` | `copiar(conn, tabela, df)` |

**Acrescentado na Fase 7 (31/10/2026):** `database/dw/11_vistas_bi.sql`; `database/queries/01–06_*.sql`; `src/bootstrap/configurar_metabase.py`; `src/metabase/{__init__,consultas,dashboards,provisionar}.py`; `src/utils/verificar_fase7.py`; `tests/test_fase7_metabase.py`; `docs/fase7_metabase.md`. Alterados: `docker-compose.yml` (serviço metabase), `.env.example`, `pytest.ini`, `criar_dw.py`, `test_fase0_docker.py`, `test_fase2_dw.py`, `test_fase3_factos.py`, README e documentação.

**Acrescentado na Fase 6 (31/10/2026):** `database/dw/10_vistas.sql`; `src/analise/{previsao,avaliacao}.py`; `src/utils/verificar_fase6.py`; `tests/test_fase6_previsao.py`; `docs/fase6_previsao.md`; `docs/diagramas/modelo_dw_fase6.{mmd,png}`. Alterados: `main_analise.py`, `criar_dw.py`, `verificar_fase5.py`, `test_fase2_dw.py`, `test_fase3_factos.py`, `test_fase5_analise.py`, README e documentação.

**Acrescentado na Fase 5 (31/10/2026):** `database/dw/08_factos_analiticos.sql`, `09_ml.sql`; `src/analise/{painel,indicadores,variaveis,deteccao_precoce,extracao}.py`; `src/main_analise.py`; `src/utils/verificar_fase4.py` (Fase 4) e `verificar_fase5.py`; `tests/test_fase5_analise.py`; `docs/fase5_analise.md`; `docs/diagramas/modelo_dw_fase5.{mmd,png}`. Alterados: `criar_dw.py`, `loader.py`, `test_fase2_dw.py`, `test_fase3_factos.py`, README e documentação.

**Acrescentado na Fase 4 (31/10/2026):** `database/dw/07_google_trends.sql`; `src/etl/extratores/extract_gtrends.py`; `src/etl/transforms/transform_gtrends.py`; `tests/test_fase4_google_trends.py`; `docs/fase4_google_trends.md`; `docs/diagramas/modelo_dw_fase4.{mmd,png}`; `data/landing/gtrends/` passa a ter a cópia datada do CSV. Alterados: `criar_dw.py`, `loader.py`, `main_etl.py`, `test_fase2_dw.py`, `test_fase3_factos.py`, README e documentação.

**Acrescentado na Fase 3 (31/10/2026):** `database/dw/06_factos_internos.sql`; `src/etl/transforms/{validacoes,transform_compras,transform_reposicoes,transform_relatorio}.py`; `tests/test_fase3_factos.py`; `docs/fase3_factos.md`; `docs/diagramas/modelo_dw_fase3.{mmd,png}`. Alterados: `criar_dw.py`, `extract_origem.py`, `loader.py`, `controlo.py`, `quarentena.py`, `main_etl.py`, `test_fase2_dw.py`, `pytest.ini`, README e documentação.

## 9. Fases concluídas

### Fase 0: estrutura e ambiente ✅

- **Criado:**
  - `docker-compose.yml`, `.env`/`.env.example`;
  - `config.py`, `bd.py`, `integridade.py`;
  - o manifesto SHA-256;
  - 24 testes.
- **Validação:** 24/24 no computador do grupo, com Docker Desktop (30/10/2026, 21:30).
- **Correções feitas:**
  - a função de ligação foi renomeada, porque o pytest a recolhia como teste;
  - a exceção ao manifesto foi acrescentada no `.gitignore`.

### Fase 1: base de origem ✅

- **Criado:** 8 tabelas + `importacao`, 9 FK e 9 índices.
- **`importar_origem.py`:**
  - valida os pressupostos antes de escrever;
  - converte de largo para longo;
  - carrega com `COPY` numa única transação;
  - recusa reimportar sem `--recriar` (código 2);
  - verifica o SHA-256 antes e depois.
- **Testes:** 39 rápidos + 2 lentos.
- **Validação:** 63 passed, 2 deselected no computador do grupo (30/10/2026, 22:20). A importação foi feita uma única vez, sem `--recriar`.
- **Aprendizagem:** somas de `double precision` variam na 12.ª casa decimal, por isso os testes comparam com `::text::numeric`.

### Fase 2: DW (camadas, controlo, dimensões) ✅

- **Criado:**
  - `database/dw/01–05`;
  - `criar_dw.py`;
  - `main_etl.py` (etapa `dimensoes`);
  - `extract_origem.py`, `transform_dimensoes.py`, `loader.py`, `controlo.py`, `quarentena.py`, `catalogo_modelos.py`;
  - 34 testes;
  - decisões I15–I27;
  - diagrama.
- **Fluxo da etapa `dimensoes`:**
  1. regista a execução;
  2. extrai da origem (só leitura);
  3. numa transação: `raw` → `stg` → 5 dimensões + Q07 (222 produtos sem atributos) para a quarentena;
  4. fecha a execução.
- **Validação no computador do grupo (30/10/2026, 23:08):**
  - `criar_dw` e `--etapa dimensoes --data-referencia 2020-02-24` correram sem erros;
  - `pytest -m "not lento"` → **97 passed, 2 deselected**.
- **Problemas encontrados:**
  1. O utilizador `dw` tem o esquema `dw` no `search_path`, por isso o SQL passou a ser sempre qualificado (I26).
  2. Data de lançamento (C2): ao nível do produto, a regra +0 dias coincide em 55% e +7 dias em 30%; dentro de ±7 dias, 86% contra 90%. Mantém-se +7 dias; a escolha final fica para a Fase 5.
  3. Foram retirados o preço de `dim_produto` e `presente_no_relatorio` de `dim_loja`, por fuga de informação (I21).

## 10. Estado dos testes

| Ficheiro | Nº | Computador do grupo | Desenvolvimento |
|---|---|---|---|
| `test_fase0_config.py` | 15 | ✅ | ✅ |
| `test_fase0_integridade.py` | 2 | ✅ | ✅ |
| `test_fase0_bases.py` | 5 | ✅ | ✅ |
| `test_fase0_docker.py` | 2 | ✅ | ❌ não executável (sem Docker Hub) |
| `test_fase1_origem.py` | 39 | ✅ | ✅ |
| `test_fase1_reimportacao.py` (`lento`, destrutivos) | 2 | não executados por opção | ✅ (na Fase 1) |
| `test_fase2_dw.py` | 34 (6 adaptados na Fase 3, nenhuma verificação eliminada) | ✅ (antes da Fase 3) | ✅ |
| `test_fase3_factos.py` | 17 rápidos + 4 `completo` | ✅ 17/17 (31/10/2026, 77 avisos do pandas, já corrigidos); `completo` não executados | ✅ 17/17 + 4 `completo` |
| `test_fase4_google_trends.py` | 23 | ✅ (31/10/2026) | ✅ 23/23 |
| `test_fase5_analise.py` | 17 rápidos + 1 `completo` | ✅ 17/17 (31/10/2026) | ✅ 17/17 + 1 `completo` |
| `test_fase6_previsao.py` | 12 | ✅ 12/12 (31/10/2026) | ✅ 12/12 |
| `test_fase7_metabase.py` | 29 + 2 `metabase` | ✅ 31/31 (31/10/2026) | ✅ 29/29 (2 `metabase` sem serviço) |
| **Total** | **204** | **195 passed, 2 skipped, 7 deselected** (31/10/2026, ~16:30, Metabase ainda sem arrancar); Fase 7 com Metabase: 31 passed | 165 passed (Docker excluído; Python 3.14 + pandas 3.1.0 + statsmodels 0.15.0, sem avisos), 2 `lento` e 5 `completo` à parte |

Comando rápido: `python -m pytest -m "not lento and not completo"` (esperado desde a Fase 6: 166 passed, 7 deselected; cerca de 7 min). Os 4 `completo` correm com `python -m pytest -m completo` (vários minutos; opcional).

**Correção do aviso do pandas:**

- **Problema:** em `test_dim_data_atributos_coerentes_com_o_calendario` (linha 142 de `tests/test_fase2_dw.py`), o pandas instalado no computador do grupo, mais recente do que o do desenvolvimento (3.0.5), avisa que as formas antigas de obter o dia da semana vão desaparecer.
- **1.ª correção:** `dt.weekday` → `dt.dayofweek`. Não chegou: a 30/10/2026, às 23:18, o computador do grupo deu **97 passed, 2 deselected, 1 warning**, porque `dayofweek` também está descontinuado nessa versão.
- **2.ª correção (atual):** `dt.day_of_week`, a forma recomendada pelo próprio aviso. O que o teste verifica não muda.
- **Já testado no desenvolvimento:** o teste passou com `-W error`.
- **Por confirmar no computador do grupo:** espera-se 97 passed **sem avisos**.
- **Lição:** o pandas do grupo é mais recente. Antes de usar acessores `dt.*`, preferir os nomes atuais (`day_of_week`, `day_of_year`, `isocalendar()`).
- **Scripts exploratórios:** `notebooks/analise_exploratoria/comum_b.py` e `teste3_meteorologia.py` ainda usam `dt.dayofweek`. Não foram alterados, porque são análises já concluídas e não fazem parte do pipeline nem dos testes.

## 11. Fase 3: ETL dos factos internos ✅ (concluída a 31/10/2026)

Autorizada a 30/10/2026 com estas decisões do grupo (todas registadas em `decisoes.md`):

- numeração dos ficheiros SQL: 06 internos, 07 GT, 08 analíticos, 09 `ml`, 10 vistas (I28);
- quarentena com identidade estável por regra, fonte e chave, mais o histórico das validações (I29);
- `raw` só com os incrementos extraídos e sem duplicar dados estáticos (I31);
- testes das fases anteriores adaptados sem eliminar verificações;
- testes pesados no marcador `completo` (I38).

Implementado (detalhe em `docs/fase3_factos.md`):

- `database/dw/06_factos_internos.sql`, aplicado a um DW existente com `python -m src.bootstrap.criar_dw --atualizar` (não apaga nada; consolida a quarentena da Fase 2: 444 → 222 problemas, 444 deteções);
- `python -m src.main_etl --etapa factos_internos --modo inicial|incremental --data-referencia AAAA-MM-DD`:
  - corre primeiro a etapa `dimensoes` à mesma data;
  - depois as 3 fontes, cada uma numa transação (`raw` → `stg` → facto + quarentena + watermark);
  - janela `]watermark, ref[`; a referência não recua;
  - um modo inválido é recusado sem escrever nada (código 2);
- transformações `transform_compras.py`, `transform_reposicoes.py`, `transform_relatorio.py`, `validacoes.py`;
- regras Q01–Q06 e Q08; Q05 e Q06 agregados por cliente / semana na quarentena;
- carga em massa (FK e índices recriados no fim da transação, I34): carga inicial ≈ 1 min 40 s no desenvolvimento.

Resultados à data 2020-02-24 (desenvolvimento):

- `fact_compra`: 3 150 684 linhas / 3 198 407 unidades;
- `fact_reposicao`: 939 678 / 4 906 496;
- `fact_relatorio_vendas`: 1 280 416 / 1 598 651;
- quarentena: Q01 3 381, Q02 1, Q03 1, Q04 1, Q05 3, Q07 222, Q08 0.

Com o histórico completo (até 2022-03-07, testes `completo`): Q01 = 3 386 e reconciliação total com a origem.

**Para validar no computador do grupo** (`docs/fase3_factos.md` §10):

```
docker compose --env-file .env -f docker/docker-compose.yml up -d
python -m src.bootstrap.criar_dw --atualizar
python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24
python -m pytest -m "not lento and not completo"
```

Resultado do grupo (31/10/2026): 114 passed, 6 deselected; o aviso `day_of_week` desapareceu; surgiram 77 `Pandas4Warning` (`float_precision` descontinuado), corrigidos com I39 — falta repetir.

## 11-A. Fase 4: Google Trends ✅ (concluída a 31/10/2026)

- **Fonte:** `vis2_gtrends_data.csv` lido diretamente pelo ETL (não passa pela origem). O SHA-256 dos bytes lidos tem de coincidir com o manifesto, senão a carga é recusada (I40). A cópia datada fica em `data/landing/gtrends/`, uma por conteúdo, registada em `ctl.ficheiro_externo` (I41).
- **Comandos:** `python -m src.bootstrap.criar_dw --atualizar` (aplica o 07) e `python -m src.main_etl --etapa google_trends --modo inicial|incremental --data-referencia AAAA-MM-DD`. A etapa é separada e não corre `dimensoes`, mas exige `dim_atributo` com termos (I46).
- **Disponibilidade:** cada data é a segunda-feira de início da semana; `semana + 7 ≤ ref`; watermark `gtrends.vis2_gtrends_data` (I42).
- **`fact_interesse_pesquisa`:** PK (`atributo_key`, `data_key`); `indice_interesse` double precision 0–100 (I48); `valor_em_falta`. −1, vazio ou fora de [0, 100] → NULL + Q09 (um registo por termo). **O 0 mantém-se** (I43).
- **`dim_atributo.tem_serie_gt` / `qualidade_gt`:** calculados com as semanas já carregadas, só descritivos (I44).
- **Valores reais:** 220 × 96 = 21 120; 660 −1 (`polyviscous`, `muslin cotton or silk`, `fluid polyviscous`); 1 243 zeros; 20 460 válidos (soma 1 050 882,6); 6 esparsas com > 50% de zeros (`gitana skirt`, `dainetto`, `viscose twill`, `milano stitch`, `shiny jersey`, `chambree`). A proposta dizia 8, que corresponde a ≥ 40%. Quarentena: Q09 = 3, Q10 = 6, Q08 = 0.
- **Testes:** 23 novos (puros, reconciliação valor a valor, nulos vs zeros, disponibilidade semana a semana, equivalência incremental vs única, idempotência, modos, falha simulada, ficheiro alterado). 8 testes das Fases 2 e 3 adaptados, sem retirar verificações (`fase4_google_trends.md` §9).
- **Nota metodológica:** sem valor preditivo demonstrado na análise exploratória. Não afirmar o contrário; reavaliar nas Fases 5 e 6.

## 11-B. Fase 5: indicadores e deteção precoce — concluída (validada e aprovada a 31/10/2026)

- **Comandos:** `criar_dw --atualizar` (08, 09); `python -m src.main_analise --etapa tendencias|deteccao|sensibilidade|todas --data-referencia 2020-02-24`; `python -m src.utils.verificar_fase5` (só leitura).
- **Fonte das unidades:** só `fact_compra` (talões, sem clientes anómalos). O relatório de vendas nunca é usado.
- **`ml.painel_par_semana`:** 4 521 954 pares × semana ativa, com zeros. Par ativo = 1.ª reposição + 7 dias, 12 semanas (I51). Cobre 70% das unidades dos talões.
- **`dw.fact_tendencia_atributo`:** 13 685 linhas (96 atributos × semana). Intensidade com ≥ 30 pares; crescimento homólogo; momentum 14 dias; aceleração 7 dias; *z*-score robusto e alerta \|z\| ≥ 3 (I50); 115 quedas e 77 subidas; `interesse_homologo_gt` só descritivo. Março de 2020 sinalizado numa base temporária (I58).
- **Deteção precoce:** `ml.variaveis_produto_d14` (5 577 produtos; `data_max_informacao` < origem); modelos do catálogo com origem móvel trimestral em 2019; `dw.fact_previsao` com 9 435 linhas (5 modelos × 1 887 produtos; alerta = percentil 90 das previsões do treino, I55); métricas em `ml.avaliacao_deteccao`.
- **Revalidação:** M0 0,482 / 0,564 / 0,394 → M2 **0,412 / 0,657 / 0,530** (WAPE / Spearman / top-10%), contra 0,449→0,396, 0,45→0,64 e 0,40→0,47 no exploratório. O M2 é melhor em todos os cortes. O GT (M1, M3) não melhora de forma consistente. Diferenças face ao exploratório: lançamento pelas reposições, sem preço, todo o universo de produtos, GT só com semanas terminadas (I53, I54).
- **Decisões do grupo (31/10/2026):** lançamento mantém-se em 1.ª reposição + 7 dias como aproximação operacional, justificada pelo processo e pela disponibilidade da informação e **não** pelo desempenho no teste (I52; a alternativa +0 fica registada); par ativo 12 semanas a partir de 1.ª reposição + 7, documentado como aproximação (I51); DW principal fica a 2020-02-24 e março de 2020 é experiência separada (I58).
- **Limitações:** sem lançamentos depois de 12/2019; o DW principal fica a 2020-02-24 (avançar fica à decisão do grupo).
- **Testes:** 17 rápidos (incluindo anti-fuga com dados reais, revalidação, recusas e idempotência) + 1 `completo` (março de 2020). Adaptados: 2 testes da Fase 2, 1 da Fase 3 e `verificar_fase4.py`.

## 11-C. Fase 6: previsão por atributo e avaliação — concluída (aprovada a 31/10/2026)

- **Validação:** 13/13, 18/18, 166 passed. O ETS da categoria difere na 3.ª casa decimal entre Windows e Linux (otimizador do statsmodels); o resto é igual.

- **Comandos:** `criar_dw --atualizar` (10); `python -m src.main_analise --etapa previsao --data-referencia 2020-02-24` (cerca de 80 s; também em `todas`; exige `tendencias` à mesma referência); `python -m src.utils.verificar_fase6` (só leitura, 13 verificações).
- **Estruturas (I59):** sem tabelas novas no `dw`. As 47 446 previsões vão para `dw.fact_previsao` com `produto_key = −2` e `medida = 'log_intensidade'`, e os modelos `A_*` de `dim_modelo` (níveis categoria/cor/tecido). Métricas na vista `dw.vw_avaliacao_modelo` (por nível; igual ao Python a 10⁻⁹ e, no nível produto, a `ml.avaliacao_deteccao`). IC por bootstrap em `ml.comparacao_atributo` (126 linhas).
- **Esquema (I60–I62):**
  - alvo log(intensidade + 0,05) da semana *t* + 7*h* (*h* = 1, 4, 8); sinais da semana *t* − 7;
  - termos com cobertura > 50% antes de 2019 (22 categorias, 10 cores, 23 tecidos, 22 com previsões);
  - B0 puro e + constante; regressões OLS sobre y − B0 (momentum, + aceleração, GT, momentum + GT), reajuste mensal só com alvos terminados;
  - ETS Holt-Winters (sazonalidade 52) com ≥ 104 semanas contíguas (I63).
- **Resultados, origens de 2019** (ganho de MAE face ao B0 puro, emparelhado, h = 1 / 4 / 8):
  - momentum: categoria +0,121 / +0,055 / +0,031; cor +0,060 / +0,007 / −0,002; tecido +0,052 / −0,006 / −0,019;
  - GT: pior em 8 de 9 casos; momentum + GT não melhora o momentum;
  - ETS: pior a 4 e 8 semanas em todos os tipos (−4% a −22%);
  - B0 + constante: igual ou pior.
- **Origens 2019-12-23 a 2020-02** (fora da análise exploratória; 8/5/1 origens): o momentum é **pior** do que o B0 a 1 e 4 semanas nos três tipos. É um resultado negativo, com amostra pequena.
- **Validade (I65, `fase6_previsao.md` §7):**
  - 2019 **não é validação independente**: sinais, B0, conjunto de modelos e janela D+14 foram escolhidos com as mesmas origens;
  - a inicialização do ETS foi comparada nos dados de teste (I63);
  - a regra de seleção de termos passou a usar só semanas anteriores a 2019.
- **Testes:** 12 novos (B0 reproduz o MAE exploratório — categoria e cor exatos, tecido a < 0,001; anti-fuga com dados reais; regressões e ETS só com dados terminados; vista = Python; recusas; idempotência). Adaptados: 3 testes da Fase 2, 2 da Fase 3, 1 da Fase 5 e `verificar_fase5.py`.
- **Não implementado:** o sinal "S1 vendas semanais" da análise exploratória, porque usa o relatório (I66).

## 11-D. Fase 7: Metabase e dashboards — concluída (31/10/2026)

- **Comandos:**
  - `criar_dw --atualizar` (11);
  - `python -m src.bootstrap.configurar_metabase` (papel e base de metadados; antes do 1.º arranque);
  - `docker compose … up -d`;
  - `python -m src.metabase.provisionar` (idempotente);
  - `python -m src.utils.verificar_fase7` (10 verificações).
- **Serviço:** `metabase/metabase:v0.58.38` em http://localhost:3000; metadados na base `metabase_app` do servidor do DW; administrador `admin@nunalie.local` (`.env.example`) (I67).
- **Segurança (I68):** `metabase_leitura` com `SELECT` só em 14 objetos de `dw` e leitura por omissão. Sem `raw`/`stg`/`ml`/`ctl`, sem `fact_compra`, `fact_relatorio_vendas`, `fact_reposicao` nem `dim_loja`. As 13 recusas estão testadas.
- **Vistas novas (`11_vistas_bi.sql`, I69):**
  - `vw_taloes_semanais_atributo` e `vw_relatorio_semanal_atributo` (separadas, nunca somadas);
  - `vw_comparacao_modelos` (com a validade);
  - `vw_qualidade_quarentena`, `vw_qualidade_cargas` e `vw_qualidade_watermark`.
- **Dashboards (I70, I71):** SQL em `database/queries/01–06` (40 cartões) e especificação em `src/metabase/dashboards.py`. São 6 dashboards (RSD1–RSD6):
  1. tendências;
  2. deteção precoce e alertas;
  3. previsões vs observado (atributo e produto separados; horizonte 1/4/8);
  4. avaliação (comparação emparelhada, IC, quadro exploratório vs DW, validade);
  5. vendas vs Google Trends (descritivo, com aviso);
  6. qualidade e limitações.
- **Testes:** 31 (29 sem Metabase + 2 `metabase`). Adaptados: `test_fase0_docker` (3 serviços), `test_fase2_dw` (6 vistas) e comentários de `test_fase3_factos`.

## 11-E. Fase 8 — 1.ª etapa: auditoria técnica (31/10/2026)

- **Documento:** `docs/auditoria_fase8.md`. Scripts só de leitura: `docs/auditoria/a1–a6_*.py`.
- **Resultado:** sem erros de dados nem de cálculo.
  - CSV → origem → DW reconciliados (talões linha a linha);
  - indicadores e métricas recalculados de forma independente, com diferença 0;
  - sem fuga de informação;
  - dashboards iguais ao DW;
  - DW do grupo igual ao de desenvolvimento.
- **53% vs 37,5%:**
  - precisão top-10% de ordenação (top-10% das previsões da coorte, média dos 4 cortes) **vs** precisão dos 334 alertas operacionais (limiar = p90 das previsões do treino);
  - os alertas marcam 11–28% dos produtos por corte e cobrem 65% do top-10% real.
- **Problemas médios:** M1 (apresentar as duas métricas sem as confundir), M2 (partilha pública do Metabase ativa), M3 (ressalva de validade no dashboard 2).
- **Problemas baixos:** B1 (descrição do momentum: numerador com todos os pares), B2 ("All Users" com SQL nativo), B3 (credenciais/portas de desenvolvimento), B4 ("Outros" nos gráficos), B5 (`modelos/` vazia), B6 (`proposta_tecnica.md` desatualizada), B7 (coluna não usada).

## 12. Fases seguintes (plano aprovado)

| Fase | Conteúdo | Testes principais |
|---|---|---|
| 4 — Google Trends | `extract_gtrends.py` (cópia datada em `data/landing/gtrends/`), `transform_gtrends.py`, `fact_interesse_pesquisa`; preencher `tem_serie_gt`/`qualidade_gt` | 220 × 96 linhas; 660 nulos (3 termos × 220); qualidade correta; nenhuma semana com `date + 7 > ref` |
| 5 — Indicadores e deteção precoce | `ml.painel_par_semana` (par ativo = 1.ª reposição + 7 dias, 12 semanas, com zeros), crescimento homólogo, *momentum* a 14 dias, aceleração, *z-score* robusto → `fact_tendencia_atributo`; variáveis D+14 e modelos M0–M3 (HistGradientBoosting) → `fact_previsao` (nível produto, `classe_alerta`) | Anti-fuga (mudar dados posteriores a *t* não muda as variáveis; data máxima < *t*); revalidar 0,449 → 0,396; anomalia sinaliza 03/2020; sensibilidade do par ativo (0/7/14 dias; 8/12/16 semanas) e decisão +0 vs +7 |
| 6 — Previsão por atributo e avaliação | B0 puro, B0 + constante, ETS, *momentum*, variantes com GT; origem móvel em 2019; horizontes 1, 4 e 8 semanas; `vw_avaliacao_modelo` (MAE, WAPE, MASE, viés, Spearman, top-10%) por nível | B0 reproduz o MAE exploratório; anti-fuga; previsões com valor real quando o alvo já passou |
| 7 — Metabase | Serviço no compose; utilizador só de leitura no esquema `dw`; `database/queries/`; 6 dashboards (tendências por atributo, alertas de produto, previsto vs real, avaliação, vendas vs pesquisa (descritivo), qualidade/quarentena) ligados a requisitos RSD | Todas as consultas devolvem dados; checklist dos requisitos |
| 8 — Documentação e relatório | BPMN por carga, diagramas, STM, justificação das ferramentas, análise crítica; validação ponta a ponta a partir de bases vazias | cadeia de dados e análise validada a 31/10/2026 (`validacao_e2e.md`); Metabase isolado por fazer |

**Relatório:** os capítulos 1–4 podem ser escritos em paralelo (estrutura da NextByte), à espera do modelo do docente.

- **Prazo:** 20/12/2026.
- **Datas propostas** na folha `acompanhamento_projeto.xlsx` ("Plano de fases"), ajustáveis:

  | Fase | Período |
  |---|---|
  | 3 | 11/11–19/11 |
  | 4 | 20/11–22/11 |
  | 5 | 23/11–02/12 |
  | 6 | 03/12–09/12 |
  | 7 | 10/12–14/12 |
  | 8 | documentação contínua até 20/12 |

  As Fases 0–2 terminaram a 30/10, adiantadas face ao plano.

**Avaliação temporal:** treino 2017–2018, teste 2019 com origem móvel. Só 2019 tem um ano anterior completo; é uma limitação a declarar. Os modelos com GT são avaliados só até 12/2019, porque o GT termina a 16/12/2019.

## 13. Decisões e cuidados metodológicos (resumo; detalhe em `decisoes.md`)

- **C1 — Prevenção de fuga de informação.** Numa origem *t*, nada pode usar:
  - dados com data de negócio ≥ *t*, incluindo semanas de reposição ou de GT ainda não terminadas;
  - **reposições futuras**, nem pares ativos ainda não abastecidos;
  - **preços ou estatísticas calculadas com dados posteriores** (médias, codificações, padronizações e quantis só com o treino);
  - **a pertença ao `sales.csv`**, `release_date` e descontos, porque a seleção depende do resultado.
  
  Nas dimensões só entram dados mestre, calendário conhecido antecipadamente e a data do 1.º evento já ocorrido. Anotações *ex-post* (`periodo_extraordinario`, `qualidade_gt`) são só descritivas. Haverá testes automáticos anti-fuga a partir da Fase 5.
- **C2 — O par ativo é uma aproximação.** A regra é: 1.ª reposição + 7 dias, durante 12 semanas.
  - É usada só como denominador das intensidades.
  - Todas as compras ficam preservadas, mesmo fora das janelas.
  - Validação de sensibilidade na Fase 5.
- **C3 — Produto vs atributo.** `fact_previsao.nivel` distingue as previsões por produto das previsões por categoria/cor/tecido, com membros -2. As métricas são sempre calculadas por nível, porque as unidades, os alvos e as métricas diferem.
- **Duplicação de vendas entre fontes:**
  - talões e relatório sobrepõem-se (cerca de 84%): factos separados e nunca somados;
  - **nunca se reportam totais da empresa**;
  - pressuposto declarado: as tendências relativas dos fidelizados representam a procura.
- **Preservação dos CSV:** nunca alterados nem copiados; manifesto SHA-256 verificado em todas as fases; a origem reflete as fontes com todos os problemas (só mudou a forma: largo → longo).
- **Anomalias:** tratadas no ETL segundo o catálogo Q01–Q10 e registadas na quarentena (registo original em jsonb) ou como indicador no facto. Nunca são apagadas da origem.
- **Limitações do Google Trends:**
  - índices normalizados por série (sem comparação de níveis);
  - região desconhecida;
  - termos ambíguos e genéricos;
  - grão por atributo e não por produto;
  - 3 séries a −1 e várias esparsas;
  - termina a 16/12/2019;
  - efeito nulo nos testes.
  
  É apresentado como hipótese testada, com dashboards só descritivos.
- **Outros:**
  - preços normalizados, por isso os dashboards usam unidades e não euros;
  - lojas sem atributos, por isso não há análise geográfica;
  - período COVID a partir de 03/2020, com corte dos modelos a 23/02/2020;
  - 222 produtos sem atributos excluídos das análises por atributo.

### Documentos e o que prevalece

- **Fontes de verdade:**
  1. `docs/decisoes.md`;
  2. `docs/plano_implementacao.md` (o plano aprovado);
  3. os `docs/faseN_*.md`;
  4. este documento.
- **`docs/proposta_tecnica.md`** é a versão **anterior** ao plano: tem 10 factos, `dim_semana`, `fact_compra_fidelizada`, preço mediano em `dim_produto`, `presente_no_relatorio` e o GT chamado "semiestruturado" numa tabela. Onde diverge, **prevalecem o plano e as decisões I19–I21**. Continua útil pelas secções de mapeamentos, qualidade e modelos.
- **No plano, a `dim_data` "2015-10 a 2021-06"** foi substituída por 2015–2022 (I19). **`docs/importacao_origem.md`** passou a `fase1_origem.md` (I14).

## 14. Notas práticas para o novo chat

- **O ambiente de desenvolvimento não passa para o novo chat.** Os servidores PostgreSQL locais e a cópia de trabalho em `/home/claude` deixam de existir. A **fonte de verdade é a pasta do utilizador** (`Trabalho1\visuelle-tendencias`), acessível pelas ferramentas de dispositivo quando o chat estiver ligado ao computador.
- **Para testar no novo ambiente cloud:**
  1. trazer o repositório e os CSV para a cloud;
  2. instalar o PostgreSQL 16 (o Docker Hub não está acessível);
  3. criar duas instâncias nas portas 5434 e 5433, com os utilizadores, palavras-passe e bases do `.env.example`, em UTC;
  4. correr `importar_origem` (cerca de 1 min), `criar_dw` e a etapa `dimensoes`.
  
  O teste `healthy` do Docker falha sempre aí, e isso é esperado.
- **Entrega de ficheiros ao utilizador:** escrever na pasta dele, sem apagar, porque a eliminação está bloqueada. O utilizador corre os comandos no PowerShell e envia a saída para validação.
- **Folha `docs/acompanhamento_projeto.xlsx`:** tem as folhas Resumo, Plano de fases, Testes, Ficheiros e Decisões, com fórmulas. Deve ser editada preservando a estrutura (openpyxl) e recalculada. O script que a gerou não está no repositório.
- **Comandos de validação habituais** (na raiz do repositório):
  ```powershell
  docker compose --env-file .env -f docker/docker-compose.yml up -d
  python -m src.utils.integridade verificar
  python -m src.bootstrap.criar_dw          # recusa se já existir (código 2) — normal
  python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24
  python -m pytest -m "not lento"
  ```
