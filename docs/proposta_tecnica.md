# Proposta técnica: Nuna Lie / Visuelle 2.0

> ⚠️ **Documento substituído.** Esta é a proposta técnica inicial (30/10/2026). O desenho implementado está em
> [`plano_implementacao.md`](plano_implementacao.md) e nas decisões posteriores de [`decisoes.md`](decisoes.md)
> (por exemplo: 6 factos em vez de 10, sem `dim_semana`, sem preço como variável, `fact_par_semana` → `ml.painel_par_semana`).
> Em caso de diferença, prevalecem o plano, as decisões e a documentação de cada fase (`faseN_*.md`).
> O relatório não deve descrever elementos desta proposta que não tenham sido implementados.


**Engenharia de Sistemas de Dados — Trabalho Prático 2026/27**
**Sistema de análise para deteção precoce de tendências e previsão da procura**

Versão para revisão — 30/10/2026

> Esta proposta segue as fontes escolhidas: os quatro CSV numa base PostgreSQL de origem e o Google Trends lido diretamente pelo ETL. A organização segue a NextByte, e cada afastamento em relação a ela está assinalado e justificado. No fim há uma lista de decisões ainda em aberto.

---

## 1. Arquitetura do sistema

```
 FONTES               INGESTÃO (Python)         ARMAZENAMENTO visuelle_dw (PostgreSQL)              CONSUMO
┌──────────────────┐                          ┌────────────────────────────────────────────┐
│ visuelle_origem  │  extração incremental    │ raw  (aterragem: cópia fiel + metadados)   │
│ (PostgreSQL)     │─ por data de negócio ───▶│   │                                        │
│ compras, vendas  │  + watermark             │   ▼ validação ──▶ ctl.quarentena           │
│ relatório,       │                          │ stg  (tipado, limpo, formato longo)        │
│ descontos,       │                          │   │                                        │
│ reposições       │                          │   ▼                                        │   ┌──────────┐
└──────────────────┘                          │ dw   (estrela/constelação Kimball)         │──▶│ Metabase │
┌──────────────────┐  leitura do ficheiro     │   │                                        │   └──────────┘
│ Google Trends    │─ + cópia datada ────────▶│   ▼                                        │
│ (CSV externo)    │  (data/landing)          │ ml   (features "à data", previsões,        │
└──────────────────┘                          │       avaliações) ──▶ grava em dw          │
                                              │ ctl  (execuções, watermarks, quarentena)   │
                                              └────────────────────────────────────────────┘
```

### Componentes

Só os componentes necessários:

- **Dois serviços PostgreSQL**, como na NextByte e na PL04:
  - `visuelle_origem` simula o sistema operacional da empresa;
  - `visuelle_dw` é o sistema analítico.
- **Metabase** para a visualização.
- **Python** para o ETL, os indicadores e os modelos (pandas, SQLAlchemy/psycopg2, scikit-learn, statsmodels).
- Um único `docker-compose`.
- **Não há** Airflow, Spark nem MongoDB. A orquestração é feita por um `main_etl.py` com registo de execuções. A NextByte reconheceu a falta de controlo da orquestração como fraqueza; aqui corrigimo-la com uma tabela de controlo.

### Camadas

As camadas são persistentes. Na NextByte, as zonas de estágio existiam só no relatório.

| Camada | Onde | Conteúdo |
|---|---|---|
| Aterragem (`raw`) | esquema `raw` + `data/landing/` | Cópia fiel do que foi extraído em cada execução, com `execucao_id`, `extraido_em` e `fonte` |
| Preparação (`stg`) | esquema `stg` | Dados tipados, em formato longo, limpos, com indicadores de qualidade e chaves conformadas |
| Data Warehouse (`dw`) | esquema `dw` | Dimensões e factos; é o que o Metabase consulta |
| Analítica (`ml`) | esquema `ml` + pasta `modelos/` | Variáveis calculadas "à data", conjuntos de treino e metadados dos modelos |
| Controlo (`ctl`) | esquema `ctl` | Execuções, watermarks, quarentena e métricas de qualidade |

### Execução incremental com data de referência simulada

Os dados são históricos e não chegam ao longo do tempo. Por isso:

- o ETL recebe uma `--data-referencia` (por exemplo, todas as segundas-feiras de 2018 a 2020);
- só extrai registos com data de negócio entre o último watermark e essa data de referência.

Isto dá significado real ao watermark (como na PL04). Além disso, garante por construção que nenhum indicador ou modelo usa dados posteriores à data de referência.

---

## 2. Modelo relacional de `visuelle_origem`

**Princípio:** a origem **reflete fielmente as fontes**. Os problemas de qualidade (valores negativos, NaN, duplicados) ficam na origem para o ETL os tratar, tal como a base de clientes "suja" da PL04. A única transformação feita na importação é passar o formato largo a longo.

| Tabela | Colunas | Chave primária | Chaves estrangeiras | Linhas (aprox.) |
|---|---|---|---|---|
| `loja` | `loja_id` | `loja_id` | — | 129 (união de todos os ficheiros) |
| `produto` | `produto_id`, `estacao`, `categoria`, `cor`, `tecido`, `caminho_imagem`, `atributos_conhecidos` | `produto_id` | — | 5 577 (222 sem atributos) |
| `cliente` | `cliente_id` | `cliente_id` | — | 665 285 |
| `compra_cliente` | `linha_id`, `cliente_id`, `loja_id`, `produto_id`, `data_hora`, `quantidade` | `linha_id` (*bigserial*) | cliente, loja, produto | 3 184 162 |
| `lancamento_produto_loja` | `produto_id`, `loja_id`, `data_lancamento`, `preco_normalizado`, `total_reposto_reportado` | (`produto_id`, `loja_id`) | produto, loja | 106 850 |
| `venda_semanal_relatorio` | `produto_id`, `loja_id`, `semana_ciclo` (0–11), `semana_inicio`, `unidades` | (`produto_id`, `loja_id`, `semana_ciclo`) | → `lancamento_produto_loja` | 1 282 200 |
| `desconto_semanal` | `produto_id`, `loja_id`, `semana_ciclo`, `semana_inicio`, `desconto` | (`produto_id`, `loja_id`, `semana_ciclo`) | → `lancamento_produto_loja` | 1 282 200 |
| `reposicao` | `reposicao_id`, `produto_id`, `loja_id`, `ano_iso`, `semana_iso`, `semana_inicio`, `quantidade` | `reposicao_id` (*serial*) | produto, loja | 949 766 |

### Relações

```
cliente 1──N compra_cliente N──1 produto 1──N reposicao N──1 loja
                    N──1 loja                 │
                                              1──N lancamento_produto_loja N──1 loja
                                                         1──N venda_semanal_relatorio
                                                         1──N desconto_semanal
```

### Justificações

- **`compra_cliente` e `reposicao` têm chave artificial.** As fontes têm duplicados reais (1 linha repetida nos talões e 1 chave repetida nas reposições), e uma chave natural impediria importá-los fielmente.
- **`reposicao` liga diretamente a produto e loja**, e não a `lancamento_produto_loja`, porque 72% dos pares abastecidos não existem no relatório de vendas.
- **`produto` inclui os 222 produtos que só aparecem nos talões**, com `atributos_conhecidos = false`, para que as chaves estrangeiras se mantenham.
- **`semana_inicio` é calculada na importação:** lançamento + 7k nas tabelas de 12 semanas e semana ISO nas reposições. Serve de data de negócio para a extração incremental.
- **Índices:** `compra_cliente(data_hora)`, `reposicao(semana_inicio)` e as colunas `semana_inicio`.

---

## 3. Importação dos CSV para a origem

A importação é feita por um script de preparação (`bootstrap`) separado do ETL. Representa a existência do sistema operacional e não faz parte da integração. Usa `COPY` para carga em massa e corre uma única vez.

| CSV | Tratamento na importação | O que **não** se faz |
|---|---|---|
| `sales.csv` | Ignorar a coluna de índice sem nome. Atributos → `produto`. Par → `lancamento_produto_loja`. Colunas `0`–`11` → linhas de `venda_semanal_relatorio` | Não corrigir os valores negativos nem o rótulo `season` |
| `price_discount_series.csv` | `price` → `lancamento_produto_loja.preco_normalizado`. Colunas `0`–`11` → `desconto_semanal` | Manter o NaN |
| `restocks.csv` | Calcular `semana_inicio` a partir do ano e semana ISO | Manter o duplicado e as datas de 2021–2022 |
| `customer_data.csv` | Converter `data` em *timestamp*; criar entradas mínimas em `cliente`, `loja` e `produto` para respeitar as chaves estrangeiras | Manter o duplicado, o cliente 0 e os clientes anómalos |

### Granularidade e cobertura

Ficam documentadas como metadados da origem:

| Fonte | Granularidade | Cobertura |
|---|---|---|
| Talões | Dia e hora | Clientes fidelizados; todos os pares; até 2021 |
| Relatório de vendas | Semana relativa ao lançamento | **Subconjunto selecionado** de pares (28%, cerca de metade do volume) |
| Descontos | Semana relativa ao lançamento | A mesma do relatório |
| Reposições | Semana ISO | Todos os pares abastecidos |

---

## 4. Modelo dimensional de `visuelle_dw` (Kimball)

### 4.1 Processos de negócio e matriz de barramento

| Processo / facto | `dim_data` | `dim_semana` | `dim_produto` | `dim_loja` | `dim_atributo` | `dim_modelo` |
|---|---|---|---|---|---|---|
| Compras fidelizadas | ✓ | | ✓ | ✓ | (via produto) | |
| Reposições | | ✓ | ✓ | ✓ | (via produto) | |
| Atividade do par por semana | | ✓ | ✓ | ✓ | (via produto) | |
| Relatório de vendas (subconjunto) | | ✓ | ✓ | ✓ | (via produto) | |
| Ciclo de vida do produto | ✓ (marcos) | | ✓ | | (via produto) | |
| Interesse de pesquisa | | ✓ | | | ✓ | |
| Tendência por atributo | | ✓ | | | ✓ | |
| Alertas de produto | ✓ | | ✓ | | | ✓ |
| Previsões e avaliação | | ✓ | | | ✓ | ✓ |

### 4.2 Dimensões

| Dimensão | Chave artificial | Atributos principais | Notas |
|---|---|---|---|
| `dim_data` | `data_key` (AAAAMMDD) | data, dia da semana, semana ISO, mês, trimestre, ano, `periodo_saldos`, `periodo_extraordinario` (COVID) | Diária |
| `dim_semana` | `semana_key` | segunda-feira, ano e semana ISO, mês, trimestre, ano, temporada comercial | Agregação da `dim_data` (dimensão reduzida, no termo de Kimball) |
| `dim_produto` | `produto_key` | `produto_id`, estação (SS/AW + ano), `categoria_key`, `cor_key`, `tecido_key`, preço normalizado mediano, `data_lancamento_ref`, `atributos_conhecidos` | SCD tipo 1 (os atributos não mudam). Liga a `dim_atributo` três vezes, uma por papel |
| `dim_loja` | `loja_key` | `loja_id`, `presente_no_relatorio` | As fontes não trazem atributos de loja |
| `dim_atributo` | `atributo_key` | tipo (categoria, cor, tecido), valor, `tem_serie_gt`, `qualidade_gt` (válida / esparsa / em falta), `termo_ambiguo` | Conforme: serve os produtos e o Google Trends |
| `dim_modelo` | `modelo_key` | nome, versão, nível (produto / atributo), variáveis, `usa_gt`, data de treino | Rastreia cada previsão |

O cliente fica como **dimensão degenerada** (`cliente_id` no facto). Só existe o identificador, já anonimizado. Criar uma dimensão com 665 mil linhas sem atributos não acrescentaria nada.

### 4.3 Factos

| Facto | Tipo (Kimball) | Grão | Medidas |
|---|---|---|---|
| `fact_compra_fidelizada` | Transação | 1 linha de talão | quantidade; `cliente_id`; indicadores `cliente_anomalo` e `fora_periodo` |
| `fact_reposicao` | Transação | produto × loja × semana ISO | quantidade reposta (duplicados somados) |
| `fact_par_semana` | Snapshot periódico | produto × loja × semana, **só nas 12 semanas ativas** (definição B), **com zeros** | `semana_ciclo`, unidades fidelizadas, unidades repostas, `ativo` |
| `fact_relatorio_vendas` | Snapshot periódico | produto × loja × semana do ciclo (subconjunto) | unidades reportadas, unidades válidas, desconto, `valor_negativo` |
| `fact_ciclo_vida_produto` | Snapshot acumulado | produto | lançamento, lojas e stock até D+14, vendas D1–7 e D8–14, aceleração, venda sobre stock, vendas D14–D84, estado |
| `fact_interesse_pesquisa` | Snapshot periódico | atributo × semana | índice 0–100 (nulo se a série é −1), `indice_valido` |
| `fact_tendencia_atributo` | Facto derivado | atributo × semana | unidades fidelizadas, pares ativos, intensidade, crescimento homólogo, *momentum* 14 dias, aceleração, *z-score* de anomalia, `alerta`, indicador homólogo de pesquisa |
| `fact_alerta_produto` | Facto derivado | produto × data de avaliação (D+14) × modelo | previsão do resto do ciclo, posição prevista, classe de alerta; depois o real e o erro |
| `fact_previsao` | Facto derivado | modelo × origem × atributo × semana-alvo | horizonte, previsto, real, erro |
| `fact_avaliacao_modelo` | Facto derivado | modelo × janela × horizonte × nível | MAE, WAPE, MASE, viés, Spearman, precisão no top-10% |

**Definição B de par ativo:** um par produto×loja está ativo durante as 12 semanas que começam na segunda-feira a seguir à sua primeira reposição.

### 4.4 Decisões de modelação que divergem da NextByte

1. **Os dois históricos de vendas ficam em factos separados.**
   - A NextByte juntava vendas físicas e online numa só tabela de factos, distinguidas por uma coluna `Fonte`. Isso funcionava porque eram canais disjuntos.
   - Aqui, o relatório e os talões **sobrepõem-se**: os talões cobrem cerca de 84% das unidades do relatório nos mesmos pares. Somá-los contaria a mesma venda duas vezes.
   - Por isso, as medidas têm nomes explícitos (`unidades_fidelizadas` vs `unidades_reportadas`).
   - Uma vista de reconciliação mostra, só nos pares comuns, a cobertura dos talões face ao relatório, como indicador de qualidade.
2. **`fact_par_semana` é a peça central da análise.** Guarda os zeros e o número de pares ativos, que é o denominador de todas as intensidades. Sem isto, as tendências refletiriam o sortido e não a procura, como mostrou o teste 1.

---

## 5. Mapeamentos fonte-destino e regras de qualidade

### 5.1 Mapeamentos principais

| Origem | Destino | Transformação |
|---|---|---|
| `produto.*` | `dim_produto` | Atributos → chaves de `dim_atributo`; `data_lancamento_ref` = primeira reposição + 7 dias (**não** `release_date`, que existe só para o subconjunto selecionado) |
| `compra_cliente` | `fact_compra_fidelizada` | Chaves de data, produto e loja; remover o duplicado exato; marcar clientes anómalos e datas fora do período |
| `reposicao` | `fact_reposicao` | Somar chaves duplicadas; marcar `semana_inicio` > 2020-02-23 |
| `reposicao` + `compra_cliente` | `fact_par_semana` | Janela = primeira reposição + 7 dias, durante 12 semanas; vendas fidelizadas semanais, com zeros |
| `venda_semanal_relatorio` + `desconto_semanal` | `fact_relatorio_vendas` | Junção pela chave composta; unidades válidas = max(0, unidades), com indicador; desconto validado em [0, 1) |
| `fact_par_semana` + `fact_reposicao` | `fact_ciclo_vida_produto` | Janelas D1–7, D8–14 e D14–84 calculadas só com dados anteriores a cada marco |
| CSV do Google Trends | `fact_interesse_pesquisa` | Passar de largo a longo; −1 → nulo; mapear termo → `dim_atributo` |

### 5.2 Regras de limpeza e validação

Todas as regras são registadas em `ctl.quarentena`, com o registo original em `jsonb`, ou como indicador no próprio facto.

| Regra | Ação | Volume conhecido |
|---|---|---|
| Unidades negativas no relatório (só nas semanas 4, 5, 9 e 10) | Manter as líquidas; criar unidades válidas = 0 com indicador | 3 386 células |
| Desconto em falta | Nulo + indicador | 1 |
| Duplicado exato nos talões | Remover; registar | 1 |
| Clientes com mais de 5 000 linhas em mais de 50 lojas em menos de 7 dias | Manter com `cliente_anomalo`; excluir das métricas | 3 clientes, 1,8% das linhas |
| Cliente 0 | Tratar como desconhecido | 1 |
| Produto sem atributos | Manter com `atributos_conhecidos = false`; excluir das análises por atributo | 222 produtos |
| Datas a partir de março de 2020 | `periodo_extraordinario`; corte dos modelos em 23/02/2020 | — |
| Série do Google Trends = −1 | Nulo; `qualidade_gt = em falta` | 3 termos, 200 produtos |
| Mais de 50% de zeros no Google Trends | `qualidade_gt = esparsa` | 8 termos |
| Chave estrangeira inexistente | Quarentena | Verificado a cada execução |

---

## 6. Integração e análise do Google Trends

- **Extração:** o extrator lê o CSV (o "fornecedor externo"), guarda uma cópia datada em `data/landing/gtrends/` e carrega `raw.gtrends` em formato largo. Num cenário real seria a API oficial do Google Trends, que neste momento está em versão alfa.
- **Transformação:**
  - passagem a formato longo;
  - mapeamento para `dim_atributo`;
  - indicadores de qualidade.

  Cada série está normalizada para o seu próprio máximo, por isso os níveis **não se comparam entre termos**; só a evolução de cada um.
- **Utilização:**
  1. Indicadores homólogos de pesquisa em `fact_tendencia_atributo`, ao lado das vendas, em dashboards descritivos.
  2. Os modelos com e sem Google Trends ficam ambos registados em `fact_avaliacao_modelo`.
- **Posição explícita no relatório:**
  - O Google Trends cumpre o requisito de fonte de natureza distinta.
  - Nos testes exploratórios **não melhorou a previsão**: efeito nulo com vendas normalizadas, placebo com p ≥ 0,32, WAPE pior no modelo por produto.
  - Fica documentado como hipótese testada. A análise crítica explica as causas prováveis: termos genéricos ou ambíguos, região desconhecida, grão por atributo e não por produto.

---

## 7. Deteção precoce e previsão

### Regras para não usar informação futura

Aplicadas por construção:

- todas as variáveis são calculadas com dados com data anterior à origem;
- semanas de reposição e do Google Trends só entram quando já terminaram;
- a codificação de atributos e a padronização são calculadas só com o treino;
- só se treina com exemplos cujo alvo já era conhecido na origem;
- nunca se usam `release_date` nem a pertença ao relatório de vendas como variável, porque a seleção depende do resultado.

### A) Deteção precoce por produto (o argumento central)

- **Momento de avaliação:** D+14 após o lançamento.
- **Variáveis:**
  - vendas fidelizadas D1–7 e D8–14;
  - lojas com venda;
  - aceleração;
  - vendas por loja abastecida;
  - venda sobre o stock inicial;
  - informação de lançamento (preço, lojas abastecidas, stock reposto, mês, atributos).
- **Saídas:**
  - previsão das vendas fidelizadas em D14–D84;
  - posição prevista;
  - classe de alerta (por exemplo, *top-10% previsto* = "aceleração forte").
- **Modelos comparados:**
  - média da categoria (ingénuo);
  - M0 (só lançamento);
  - M1 (M0 + Google Trends);
  - M2 (M0 + talões dos primeiros 14 dias);
  - M3 (M2 + Google Trends).

  Usa-se `HistGradientBoosting` do scikit-learn, sem acrescentar dependências.
- **Avaliação:**
  - origem móvel trimestral;
  - WAPE, Spearman e precisão no top-10%;
  - valores de referência dos testes: WAPE 0,449 → 0,396 e top-10% 0,40 → 0,47. **Têm de ser revalidados** com a data de lançamento baseada nas reposições.

### B) Tendências por atributo (categoria, cor, tecido)

- **Crescimento:** homólogo semanal e *momentum* a 14 dias.
- **Aceleração:** variação do *momentum* a 7 dias.
- **Situações extraordinárias:** *z-score* robusto (mediana/MAD) do resíduo face ao sazonal ingénuo, ou resíduo de uma decomposição STL. Validação natural: o sistema deve sinalizar a quebra de março de 2020.

### C) Previsão da procura por atributo (séries temporais)

- **Alvo:** intensidade semanal (vendas fidelizadas ÷ pares ativos), a 1, 4 e 8 semanas.
- **Modelos:**
  - sazonal ingénuo puro;
  - sazonal ingénuo com constante;
  - ETS / Holt-Winters (statsmodels);
  - regressão com *momentum* dos talões;
  - variantes com Google Trends.
- **Avaliação:** origem móvel em 2019; MAE, WAPE, MASE e viés.
- **Unidades:** obtêm-se multiplicando a intensidade pelos pares ativos **já conhecidos** à data, com o pressuposto declarado de que o sortido se mantém. Os pares ativos futuros dependem de reposições futuras.

### Pressuposto a declarar no relatório

Os talões representam clientes fidelizados (cerca de 84% das unidades nos pares comparáveis). Assumimos que as **tendências relativas** destes clientes representam a procura total. **Nunca reportamos totais da empresa.**

---

## 8. Estrutura de pastas (adaptada da NextByte)

```
visuelle-tendencias/
├── data/
│   ├── sources/              # CSV originais do Visuelle 2.0 (fora do git)
│   └── landing/gtrends/      # cópias datadas extraídas pelo ETL
├── database/
│   ├── sources/              # origem_schema.sql, origem_indices.sql
│   ├── dw/                   # 01_esquemas, 02_ctl, 03_raw, 04_stg, 05_dimensoes, 06_factos, 07_ml, 08_vistas
│   └── queries/              # validações e consultas dos dashboards
├── docker/
│   ├── docker-compose.yml    # postgres_origem, postgres_dw, metabase
│   └── .env.example
├── docs/
│   ├── relatorio/            # relatório (modelo do docente quando existir)
│   └── diagramas/            # arquitetura, BPMN por carga, modelo relacional e dimensional
├── notebooks/                # análise exploratória (testes 1–4 já feitos)
├── src/
│   ├── config.py
│   ├── bootstrap/importar_origem.py      # cria e povoa visuelle_origem (fora do ETL)
│   ├── etl/
│   │   ├── extratores/       # extract_origem.py, extract_gtrends.py
│   │   ├── transforms/       # produtos, compras, reposicoes, relatorio_vendas, gtrends, validacoes
│   │   └── loaders/          # loader.py (cargas idempotentes com ON CONFLICT)
│   ├── analise/              # indicadores.py, features.py, deteccao_precoce.py, previsao.py, avaliacao.py
│   ├── utils/                # controlo.py (execuções/watermarks), quarentena.py, datas.py
│   ├── main_etl.py
│   └── main_analise.py
├── modelos/                  # modelos treinados (fora do git)
├── tests/                    # testes de qualidade e anti-fuga de informação
├── requirements.txt
├── README.md
└── .gitignore
```

### Diferenças face à NextByte

- Um só `docker-compose`.
- `bootstrap/` separado do ETL.
- Pasta `analise/` para indicadores e modelos.
- Pasta `tests/` para garantir que não há fuga de informação.
- Quarentena guardada na base de dados e não em CSV soltos.

---

## 9. Correspondência com o enunciado

| Requisito do enunciado | Como é cumprido |
|---|---|
| Dados históricos de vendas | Talões (`fact_compra_fidelizada`, `fact_par_semana`) e relatório semanal (`fact_relatorio_vendas`) |
| Fonte adicional de natureza distinta | Google Trends (pesquisas online, externo, semiestruturado, outro grão) |
| Fontes heterogéneas | Base relacional operacional + ficheiro externo de séries temporais |
| Arquitetura em camadas | `raw` → `stg` → `dw` → `ml`, mais `ctl` |
| Ingestão, transformação, limpeza e preparação | Extração incremental com watermark, validações, quarentena, mapeamentos fonte-destino |
| Métricas de crescimento, aceleração e situações extraordinárias | `fact_tendencia_atributo` e `fact_alerta_produto` |
| Séries temporais e previsão | Sazonal ingénuo, ETS, regressão com *momentum*, por atributo (1/4/8 semanas) |
| Aprendizagem automática (ponto 7) | Gradient boosting para deteção precoce por produto |
| Avaliação com métricas apropriadas | `fact_avaliacao_modelo`: WAPE, MAE, MASE, Spearman, top-10%, validação temporal |
| Análise crítica | Google Trends nulo, cobertura dos fidelizados, seleção de `sales.csv`, ruturas de stock, um só ano de teste |
| Pontos 1–3 (contexto, viabilidade, plano) | Estrutura NextByte (viabilidade em 4 eixos, Gantt, medidas de sucesso) |
| Ponto 4 (requisitos e perfis) | Requisitos RSD/RO/RC/RM + matriz perfil × processo. Perfis: direção, gestor de categoria, planeamento e reposição, marketing/CRM, engenheiro de dados, cientista de dados, analista BI |
| Áreas operacionais | Compras e coleção, distribuição e reposição, lojas, marketing e fidelização, sistemas de informação; cada uma com recursos, serviços, dados e integração |
| Pontos 5–8 | Secções 2–8 desta proposta + BPMN de cada carga + justificação das ferramentas |
| "Big data" | Cerca de 10 M linhas no total, escaláveis com `COPY`, particionamento por ano dos factos de transação e índices. A escala académica é declarada |
| Estruturados, semiestruturados e **não estruturados** | **Lacuna:** não usamos dados não estruturados. As imagens dos produtos existem; proposta: guardar só o caminho como metadado e discutir a lacuna na análise crítica |

---

## 10. Decisões para revermos

1. Data de referência simulada para as execuções incrementais, ou carga única seguida de *backtesting*.
2. Facto de compras ao nível da linha de talão (3,2 M linhas) ou agregado por dia.
3. Incluir ou não uma comparação opcional com a referência publicada do Visuelle (`stfore_*`). Fica fora do núcleo porque usa o subconjunto selecionado.
4. Como responder à lacuna dos dados não estruturados (só metadados das imagens, ou nada).
5. Dois serviços PostgreSQL (mais realista, como na NextByte) ou um serviço com duas bases de dados (mais simples).
