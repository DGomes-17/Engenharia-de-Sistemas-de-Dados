# Revisão da proposta técnica e plano de implementação

**Engenharia de Sistemas de Dados — Trabalho Prático 2026/27**
**Nuna Lie / Visuelle 2.0 — Deteção precoce de tendências e previsão da procura**

Versão para aprovação — 30/10/2026

---

## Resumo

- O Data Warehouse passa de 10 para **6 factos**: 4 que integram as fontes e 2 que publicam resultados.
- O painel par×semana e as variáveis da deteção precoce passam para a camada `ml`, como tabelas de trabalho que se podem regenerar.
- Há **13 pontos** a fechar antes de escrever código (secção 1).
- O plano tem **8 fases**, cada uma com ficheiros e testes de aceitação (secção 3).

### Decisões já fixadas

1. Os quatro CSV internos (`sales.csv`, `customer_data.csv`, `price_discount_series.csv`, `restocks.csv`) ficam na base PostgreSQL de origem `visuelle_origem`.
2. `vis2_gtrends_data.csv` é a fonte externa de natureza distinta:
   - é lida diretamente pelo ETL em Python;
   - é classificada como **dados estruturados**;
   - **não** é apresentada como indicador comprovado de procura futura.
3. Dois serviços PostgreSQL (origem e Data Warehouse), Python para o ETL e a análise, Metabase para os dashboards, arquitetura em camadas.
4. Implementação por fases, começando pela estrutura de pastas, pelo ambiente e pela base de origem.
5. Os CSV originais são preservados. As transformações estruturais feitas na importação ficam documentadas.
6. Carga incremental **simulada** a partir dos dados históricos, distinguida claramente de CDC real.
7. Os modelos usam apenas informação disponível no momento da previsão.
8. As compras são preservadas ao nível da linha de transação no Data Warehouse. `stfore_train.csv` e `stfore_test.csv` ficam reservados para experiências opcionais e não são importados.
9. Sem imagens: `image_path` é preservado apenas como metadado, sem carregar nem processar imagens.
10. Sem MongoDB, comentários sintéticos, Spark, Kafka ou outras tecnologias sem necessidade concreta.

---

## 1. Problemas e inconsistências a resolver

| # | Problema | Proposta |
|---|---|---|
| 1 | Com o Google Trends classificado como estruturado e sem imagens, **todas as fontes são estruturadas**. O enunciado fala da diversidade "estruturados, semiestruturados e não estruturados" | O requisito obrigatório é uma fonte de **natureza** distinta, e esse está cumprido. A heterogeneidade justifica-se por: origem (sistema interno vs fornecedor externo), canal (base de dados vs ficheiro), grão (linha de talão vs termo×semana) e semântica (unidades vs índice relativo 0–100 normalizado por série). Declarar na análise crítica que não há dados não estruturados |
| 2 | **Carga incremental simulada não é CDC.** As fontes são históricas e só crescem: não há atualizações nem eliminações para capturar | Extração por **data de negócio** com watermark e um parâmetro `--data-referencia`. No relatório: CDC real (trigger de auditoria ou leitura de log, como na PL04) seria a alternativa em produção, desnecessária aqui. Sem triggers, sem slots de replicação |
| 3 | **Disponibilidade temporal por fonte.** Uma semana só é conhecida quando termina | Talões: `data_hora < ref`. Relatório e reposições: `semana_inicio + 7 dias ≤ ref`. Google Trends: `date + 7 dias ≤ ref` (o mesmo critério) |
| 4 | **Data de lançamento.** A proposta usa a primeira reposição + 7 dias. Há 9 produtos do relatório sem reposições e 222 produtos só nos talões, sem atributos | Os 9: usar a primeira venda nos talões, com indicador. Os 222: ficam em `fact_compra` com o membro "atributos desconhecidos" e saem das análises por atributo e produto |
| 5 | **30% das unidades dos talões ficam fora das janelas ativas** (vendas tardias e 16 047 pares que nunca foram repostos) | Ficam em `fact_compra` (o detalhe preserva-se). Os indicadores de intensidade usam só as janelas ativas; a cobertura é documentada |
| 6 | **O Google Trends acaba a 16/12/2019** e os modelos vão até 23/02/2020 | Nas últimas semanas, o Google Trends fica como "não disponível" (nulo). Os modelos com Google Trends são avaliados só até dezembro de 2019 |
| 7 | **Só 2019 tem um ano anterior completo** para usar indicadores homólogos | Treino em 2017–2018, teste em 2019 com origem móvel. Declarar como limitação |
| 8 | Os resultados da deteção precoce (WAPE 0,449 → 0,396) foram obtidos com o lançamento tirado de `release_date` | **Revalidar na fase 5** com o lançamento baseado nas reposições; registar a diferença |
| 9 | Os preços estão normalizados e os descontos existem só para o subconjunto | Dashboards em unidades, não em euros. O desconto **não** entra como variável dos modelos |
| 10 | As lojas não têm atributos (região, tipo) | Sem dashboards geográficos ao estilo da NextByte. A análise por loja usa apenas o volume relativo |
| 11 | `image_path` | Fica só na origem (`produto.caminho_imagem`) como metadado. Não passa para o Data Warehouse. Nunca é lido |
| 12 | Metabase com acesso de escrita ao Data Warehouse | Utilizador PostgreSQL só de leitura, limitado ao esquema `dw` (requisito de controlo, como na NextByte) |
| 13 | `stfore_*.csv` | Não são importados. Uma eventual comparação com resultados publicados fica numa pasta de experiências fora do pipeline |

---

## 2. Arquitetura final recomendada

```
visuelle_origem (PostgreSQL)          visuelle_dw (PostgreSQL)                         Metabase
 ├ produto, loja, cliente              raw  ─ incrementos extraídos (com execucao_id)    (só leitura,
 ├ compra_cliente          ─ETL──▶     stg  ─ transitório: limpo, tipado, validado       esquema dw)
 ├ lancamento_produto_loja  Python      dw   ─ 5 dimensões + 6 factos           ──────▶
 ├ venda_semanal_relatorio  (watermark  ml   ─ painel par×semana, variáveis,
 ├ desconto_semanal          + data de        modelos (gravam resultados em dw)
 └ reposicao                 referência)ctl  ─ execuções, watermarks, quarentena
CSV Google Trends ──ETL (cópia datada em data/landing)──▶ raw
```

### Camadas

| Camada | Conteúdo | Persistência |
|---|---|---|
| `raw` | Incrementos extraídos em cada execução, com `execucao_id`, `extraido_em` e `fonte` | Persistente (auditoria) |
| `stg` | Dados limpos, tipados e validados | **Transitória**: limpa-se e reconstrói-se em cada execução |
| `dw` | Dimensões e factos consultados pelo Metabase | Persistente |
| `ml` | Painel par×semana, variáveis, conjuntos de treino | Regenerável |
| `ctl` | Execuções, watermarks, quarentena | Persistente |

### Simplificações face à proposta anterior

- **`stg` é transitória.** O histórico auditável fica em `raw` (incrementos por execução) e em `dw`.
- **`dim_semana` desaparece.** Os factos semanais referenciam a segunda-feira na `dim_data`, que já tem ano e semana ISO.

### 2.1 Dimensões (5)

| Dimensão | Notas |
|---|---|
| `dim_data` | Diária; semana ISO; `periodo_saldos`; `periodo_extraordinario` |
| `dim_produto` | `categoria_key`, `cor_key`, `tecido_key`, estação, preço mediano, `data_lancamento_ref`; membro "desconhecido" |
| `dim_loja` | `loja_id`, `presente_no_relatorio` |
| `dim_atributo` | Tipo e valor; qualidade da série do Google Trends. Funciona também como **tabela de lookup** atributo → termo (padrão da PL04) |
| `dim_modelo` | Nome, versão, nível, variáveis, `usa_gt` |

### 2.2 Factos (6)

| Facto | Tipo | Grão | Porque fica |
|---|---|---|---|
| `fact_compra` | Transação | Linha de talão (`linha_id` e `cliente_id` degenerados) | Decisão 8: preservar o detalhe |
| `fact_reposicao` | Transação | Produto × loja × semana ISO | Distribuição, stock inicial, definição de pares ativos |
| `fact_relatorio_vendas` | Snapshot periódico | Produto × loja × semana do ciclo | Preserva a fonte, os descontos e o preço; **nunca se soma a `fact_compra`** |
| `fact_interesse_pesquisa` | Snapshot periódico | Atributo × semana | Fonte de natureza distinta |
| `fact_tendencia_atributo` | Derivado | Atributo × semana | Crescimento, aceleração, anomalia, intensidade e o homólogo do Google Trends (descritivo) |
| `fact_previsao` | Derivado | Modelo × nível × entidade × origem × período-alvo | Previsões por atributo **e** alertas por produto, mais valores reais |

### 2.3 O que sai do Data Warehouse, e para onde

| Antes | Agora | Razão |
|---|---|---|
| `fact_par_semana` | `ml.painel_par_semana` | Estrutura analítica derivada que se pode reconstruir; o Metabase não precisa dela |
| `fact_ciclo_vida_produto` | `ml.variaveis_produto_d14` | É um conjunto de variáveis do modelo |
| `fact_alerta_produto` | Incluído em `fact_previsao` (nível = produto; coluna `classe_alerta`) | Mesmo padrão: previsto vs real |
| `fact_avaliacao_modelo` | Vista `dw.vw_avaliacao_modelo` sobre `fact_previsao` | Métricas calculadas, sem duplicar dados |

Em `fact_previsao`, as previsões por atributo usam o membro "não aplicável" de `dim_produto`, e os alertas por produto usam o de `dim_atributo`. Kimball recomenda membros por omissão em vez de chaves nulas.

---

## 3. Plano de implementação por fases

Prazo: **20/12/2026**, ou seja, cerca de 7 semanas. As fases 0 a 2 cabem na primeira semana e meia. O relatório (capítulos 1 a 4) escreve-se em paralelo.

### Fase 0: estrutura do repositório e ambiente

**Objetivo:** esqueleto ao estilo da NextByte e os dois PostgreSQL a correr.

**Ficheiros:**
- `README.md`, `.gitignore`, `requirements.txt`;
- `docker/docker-compose.yml` com `postgres_origem` (porta 5434) e `postgres_dw` (porta 5433), *healthchecks* e volumes;
- `docker/.env.example`;
- `src/config.py` (lê o `.env`);
- pastas vazias com `.gitkeep`.

**Testes:**
- `docker compose up` deixa os 2 serviços *healthy*;
- um teste de ligação Python a cada base;
- `config.py` falha com uma mensagem clara se faltar uma variável.

### Fase 1: base de origem `visuelle_origem`

**Objetivo:** as 8 tabelas com chaves primárias, estrangeiras e índices, povoadas a partir dos 4 CSV sem os alterar.

**Ficheiros:**
- `database/sources/origem_schema.sql`;
- `database/sources/origem_indices.sql`;
- `src/bootstrap/importar_origem.py`, que faz: largo → longo, cálculo de `semana_inicio` e `COPY`;
- `docs/importacao_origem.md`, que documenta cada transformação estrutural.

**Testes de aceitação:**

| Verificação | Valor esperado |
|---|---|
| Linhas em `compra_cliente` | 3 184 162 |
| Linhas em `venda_semanal_relatorio` e `desconto_semanal` | 1 282 200 cada |
| Linhas em `reposicao` | 949 766 |
| Linhas em `lancamento_produto_loja` | 106 850 |
| Linhas em `produto`, `loja`, `cliente` | 5 577 / 129 / 665 285 |
| Soma das unidades do relatório | 1 599 100 (igual à soma no formato largo) |
| Quantidade total nos talões | 3 232 399 |
| Problemas de qualidade preservados | 1 NaN, 1 duplicado, 3 386 negativos |
| Integridade referencial | 0 órfãos |
| CSV originais | *Hash* SHA-256 igual antes e depois |
| Reexecução | Recusa ou recria de forma controlada |

### Fase 2: Data Warehouse (esquemas, controlo, dimensões)

**Ficheiros:**
- `database/dw/01_esquemas.sql`, `02_ctl.sql`, `03_raw.sql`, `04_stg.sql`, `05_dimensoes.sql`;
- `src/utils/controlo.py` (execuções e watermarks na mesma transação da carga, como na PL04);
- `src/utils/quarentena.py`;
- `src/etl/transforms/transform_dimensoes.py`.

**Testes:**
- `dim_atributo` tem 96 valores e todos os termos do Google Trends têm correspondência;
- os membros "desconhecido" e "não aplicável" existem;
- as chaves naturais são únicas;
- `dim_data` cobre 2015-10 a 2021-06.

### Fase 3: ETL dos factos internos (incremental simulado)

> Implementada a 31/10/2026 — ver `docs/fase3_factos.md`. Ficheiro SQL: `database/dw/06_factos_internos.sql` (I28).

**Ficheiros:**
- `src/etl/extratores/extract_origem.py`;
- transformações de compras, reposições e relatório, mais `validacoes.py`;
- `src/etl/loaders/loader.py` (cargas idempotentes com `ON CONFLICT`);
- `src/main_etl.py` (`--data-referencia`, `--modo inicial|incremental`).

**Funcionalidades:** regras de disponibilidade temporal da secção 1; quarentena; registo de cada execução.

**Testes:**
- **Equivalência:** uma carga inicial seguida de N cargas semanais dá o mesmo resultado que uma carga única até à mesma data.
- **Idempotência:** repetir uma execução não altera nada.
- Nenhum registo posterior à data de referência entra no Data Warehouse.
- Reconciliação de somas entre origem e Data Warehouse.
- Quarentena e indicadores com as contagens esperadas (1 duplicado, 3 clientes anómalos, 3 386 negativos).

### Fase 4: Google Trends

> Implementada a 31/10/2026 — ver `docs/fase4_google_trends.md`. Ficheiro SQL: `database/dw/07_google_trends.sql` (I28). Valores reais: 220 × 96, 660 nulos, 6 séries esparsas (> 50% de zeros; I44).

**Ficheiros:** `src/etl/extratores/extract_gtrends.py` (cópia datada para `data/landing/gtrends/`), `src/etl/transforms/transform_gtrends.py`.

**Testes:**
- 220 × 96 linhas;
- 660 nulos (3 termos × 220 semanas, vindos do −1);
- indicadores de qualidade corretos;
- nenhuma semana com `date + 7 > ref`.

### Fase 5: indicadores e deteção precoce

> Concluída a 31/10/2026 (validada e aprovada) — ver `docs/fase5_analise.md`. Ficheiros SQL `08_factos_analiticos.sql` e `09_ml.sql` (I28). Revalidação: M0 0,482 → M2 0,412 (WAPE); conclusão exploratória mantém-se. Decisões I49–I58 (lançamento +7 mantido; par ativo 7 dias / 12 semanas mantido).

**Ficheiros:**
- `database/dw/08_factos_analiticos.sql`, `09_ml.sql` (numeração revista na Fase 3 — decisão I28: 06 factos internos, 07 Google Trends, 08 analíticos, 09 `ml`, 10 vistas);
- `src/analise/painel.py`, `indicadores.py`, `variaveis.py`, `deteccao_precoce.py`;
- `src/main_analise.py`.

**Funcionalidades:**
- `ml.painel_par_semana`;
- crescimento homólogo, *momentum* a 14 dias, aceleração e *z-score* robusto → `fact_tendencia_atributo`;
- variáveis D+14 e modelos M0–M3 → `fact_previsao` (nível produto).

**Testes:**
- **Anti-fuga de informação:** alterar dados posteriores à origem não muda nenhuma variável, e a data máxima usada é sempre anterior à origem.
- **Revalidação** dos resultados exploratórios, registando as diferenças.
- O indicador de anomalia sinaliza março de 2020.

### Fase 6: previsão por atributo e avaliação

> Implementada a 31/10/2026 — ver `docs/fase6_previsao.md`; concluída (validada e aprovada). Desvios ao plano: `ml.comparacao_atributo` para os IC por bootstrap (I59); Spearman e top-10% só no nível produto (não se aplicam às séries por atributo).

**Ficheiros:** `src/analise/previsao.py`, `src/analise/avaliacao.py`, `database/dw/10_vistas.sql` (I28).

**Funcionalidades:**
- sazonal ingénuo puro e com constante;
- ETS;
- regressão com *momentum*;
- variantes com Google Trends;
- origem móvel em 2019, a 1, 4 e 8 semanas;
- `vw_avaliacao_modelo` com MAE, WAPE, MASE, viés, Spearman e top-10%.

**Testes:**
- o sazonal ingénuo reproduz o MAE da análise exploratória;
- teste anti-fuga de informação;
- todas as previsões têm valor real quando o período-alvo já passou.

### Fase 7: Metabase

> Concluída a 31/10/2026 — ver `docs/fase7_metabase.md` (40 cartões com dados; 31 testes). Ficheiro SQL `11_vistas_bi.sql` (6 vistas, sem tabelas). Decisões I67–I71.

**Ficheiros:**
- serviço `metabase` no `docker-compose`;
- utilizador só de leitura;
- `database/queries/` com uma consulta por dashboard.

**Dashboards** (cada um ligado a um requisito RSD, como na NextByte):
- tendências por atributo;
- alertas de produtos em aceleração;
- previsões vs real;
- avaliação dos modelos;
- vendas vs interesse de pesquisa (descritivo, com nota de que não é preditivo);
- qualidade de dados e quarentena.

**Testes:** todas as consultas devem devolver resultados; *checklist* de cada requisito.

### Fase 8: documentação e relatório

> Em curso. 1.ª etapa (auditoria técnica global) feita a 31/10/2026 — ver `docs/auditoria_fase8.md`.

- BPMN de cada carga (como a NextByte);
- diagramas da arquitetura, do modelo relacional e do dimensional;
- mapeamentos fonte-destino;
- justificação das ferramentas;
- análise crítica;
- validação final de ponta a ponta a partir de uma base vazia — cadeia de dados e análise feita a 31/10/2026 (`validacao_e2e.md`); Metabase isolado por fazer.

---

## 4. Metodologias das aulas aplicadas

| Aula | Onde entra |
|---|---|
| PL01 | Mapeamento fonte-destino de cada carga |
| PL02 | Validações e tratamento de inválidos; BPMN |
| PL03 | Agregações em lote; cargas idempotentes com `ON CONFLICT` |
| PL04 | Tabela de lookup (`dim_atributo`); watermark guardado no destino na mesma transação; CDC por auditoria apresentado como alternativa de produção |
| NextByte | Estrutura do relatório; requisitos RSD/RO/RC/RM; quarentena; um dashboard por requisito |

---

## 5. Cumprimento do enunciado

| Requisito do enunciado | Como é cumprido |
|---|---|
| Vendas históricas | `fact_compra` e `fact_relatorio_vendas` |
| Fonte adicional de natureza distinta | Google Trends |
| Arquitetura em camadas | `raw`, `stg`, `dw`, `ml` (e `ctl`) |
| Ingestão, limpeza e transformação | Fases 3 e 4 |
| Métricas de tendência e de situações extraordinárias | `fact_tendencia_atributo` |
| Séries temporais, aprendizagem automática e avaliação | Fases 5 e 6 |
| Visualização | Fase 7 |
| Análise crítica | Fase 8 |

A simplificação retirou tabelas, não funcionalidades.

**Próximo passo:** depois da aprovação deste plano, começar pela **fase 0**.
