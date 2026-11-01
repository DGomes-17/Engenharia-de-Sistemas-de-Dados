# Registo de progresso do projeto

**ESD 2026/27 — Nuna Lie / Visuelle 2.0: deteção precoce de tendências e previsão da procura**

Última atualização: 31/10/2026 — **Fases 0 a 7 concluídas**. **Fase 8: auditoria técnica global feita ([`auditoria_fase8.md`](auditoria_fase8.md)), a aguardar aprovação antes do relatório.**
Acompanhamento detalhado: [`acompanhamento_projeto.xlsx`](acompanhamento_projeto.xlsx).

---

## 1. Análise do enunciado e dos materiais de referência

- **Enunciado 2026/27:** sistema de análise de dados para deteção precoce de tendências de aquisição no
  retalho especializado. Obrigatório: vendas históricas + pelo menos uma fonte de natureza distinta,
  arquitetura em camadas, ingestão/limpeza/transformação, métricas de tendência (crescimento, aceleração,
  situações extraordinárias), séries temporais e previsão, avaliação com métricas e análise crítica.
  Entrega a 20/12/2026.
- **Aulas práticas (PL01–PL04, caso Eletrotinete):** mapeamento fonte-destino, validação e tratamento de
  inválidos, BPMN, ingestão batch e streaming (MQTT), agregações idempotentes, tabela de lookup,
  CDC por watermark e por auditoria.
- **Projeto NextByte (2025/26, 17/20):** usado como referência de estrutura de código e relatório.
  Pontos a não repetir: relatório descrevia componentes que o código não tinha (zonas de estágio,
  histórico SCD4 não povoado, NLP diferente do descrito) e o repositório não era reproduzível.
- Notas guardadas no projeto ESD: `claude/referencias-aulas-e-projeto-2025.md`.

## 2. Escolha da empresa e do dataset

- Avaliadas alternativas (REES46 cosméticos e multicategoria, Olist, H&M, M5). Escolhido o
  **Visuelle 2.0 (Nuna Lie, moda, Itália)**: empresa real de retalho especializado, vendas, reposições,
  descontos, talões de clientes e Google Trends incluídos.
- Comentários sintéticos rejeitados: qualquer antecedência encontrada seria a que lá fosse colocada.

## 3. Análise exploratória dos dados (scripts em `notebooks/analise_exploratoria/`)

### Factos sobre os dados
- `sales.csv`: 106 850 pares produto×loja, 12 semanas após o lançamento — **subconjunto selecionado**
  (28% dos pares abastecidos, ~metade do volume; os pares incluídos têm mais stock e mais reposições).
- `customer_data.csv`: 3,18 M linhas de talões de clientes fidelizados (~84% das unidades nos pares
  comparáveis), contínuos de 12/2016 a 02/2020; 3 clientes anómalos; quebra COVID em 03/2020.
- `restocks.csv`: 949 766 reposições de 379 562 pares (todos os pares abastecidos).
- `price_discount_series.csv`: preço normalizado e descontos — só para o subconjunto de `sales.csv`.
- Google Trends: 96 termos (27 categorias, 10 cores, 59 tecidos) semanais de 10/2015 a 12/2019;
  3 séries a −1, 8 esparsas, termos ambíguos.

### Resultados dos testes
| Teste | Resultado principal |
|---|---|
| Google Trends vs vendas normalizadas por pares ativos (diferenças homólogas, efeitos fixos de semana, placebo) | Efeito nulo em categorias, cores e tecidos (p placebo ≥ 0,32 com definição completa de pares) |
| Talões dos primeiros 14 dias → resto do ciclo de vida do produto | WAPE 0,449 → 0,396; Spearman 0,45 → 0,64; precisão top-10% 0,40 → 0,47 (com 7 dias não há ganho) |
| Momentum dos talões por categoria (vs sazonal ingénuo puro) | +11% a 1 semana, +5% a 4 semanas, +2–3% a 8 semanas |
| Google Trends no mesmo esquema | Nunca melhora (−0,3% a −4%) |
| Meteorologia (observada e oráculo, por produto, loja e atributo) | Sem ganho, nem com o tempo real futuro; chuva a zero no ficheiro |

**Conclusão:** a deteção precoce real está nos sinais internos (primeiras 2 semanas de venda); o Google
Trends cumpre o requisito de fonte de natureza distinta mas é apresentado como hipótese testada sem
valor preditivo.

## 4. Conceção (documentos em `docs/`)

- [`proposta_tecnica.md`](proposta_tecnica.md): arquitetura, modelo relacional da origem, modelo
  dimensional, mapeamentos, regras de qualidade, deteção precoce e previsão.
- [`plano_implementacao.md`](plano_implementacao.md): revisão simplificada (5 dimensões, 6 factos,
  camadas raw/stg/dw/ml/ctl) e 8 fases com testes de aceitação.
- [`decisoes.md`](decisoes.md): decisões D1–D10, cuidados metodológicos C1–C3 e decisões de implementação I1–I58.

## 5. Fase 0 — Estrutura do repositório e ambiente ✅

**Data:** 30/10/2026 · Documentação: [`fase0_ambiente.md`](fase0_ambiente.md)

Criado:
- estrutura de pastas ao estilo da NextByte;
- `docker/docker-compose.yml` com `postgres_origem` (5434) e `postgres_dw` (5433), PostgreSQL 16, UTC;
- `.env.example` / `.env`, `requirements.txt`, `pytest.ini`, `.gitignore`;
- `src/config.py`, `src/utils/bd.py`, `src/utils/integridade.py`;
- `data/sources/manifesto_sha256.csv` com o SHA-256 dos 5 CSV originais;
- 24 testes de aceitação; README e documentação.

| Grupo de testes | Nº | Resultado (computador do grupo) |
|---|---|---|
| Configuração | 15 | ✅ 15/15 |
| Integridade dos CSV | 2 | ✅ 2/2 |
| Ligação às bases (PG16, UTC, 0 tabelas, servidores distintos) | 5 | ✅ 5/5 |
| Docker (compose válido, serviços healthy) | 2 | ✅ 2/2 |
| **Total** | **24** | ✅ **24/24** |

Correções feitas durante a fase: função de ligação renomeada (o pytest recolhia-a como teste);
`.gitignore` corrigido para não excluir o manifesto.

## 6. Fase 1 — Base de dados de origem `visuelle_origem` ✅

**Data:** 30/10/2026 · Documentação: [`fase1_origem.md`](fase1_origem.md) · Diagrama: [`diagramas/modelo_origem.png`](diagramas/modelo_origem.png)

Criado:
- `database/sources/origem_schema.sql` (esquema `origem`, 8 tabelas + `importacao`, chaves primárias);
- `database/sources/origem_indices.sql` (9 chaves estrangeiras e 9 índices, aplicados após a carga);
- `src/bootstrap/importar_origem.py` (validação dos pressupostos, largo → longo, `COPY` numa única transação,
  recusa sem `--recriar`, verificação SHA-256 antes e depois);
- 41 testes de aceitação; diagrama entidade-relação; decisões I5–I14.

| Tabela | Linhas |
|---|---|
| `compra_cliente` | 3 184 162 |
| `venda_semanal_relatorio` / `desconto_semanal` | 1 282 200 cada |
| `reposicao` | 949 766 |
| `cliente` | 665 285 |
| `lancamento_produto_loja` | 106 850 |
| `produto` / `loja` | 5 577 / 129 |

Problemas de qualidade **preservados** para o ETL: 3 386 unidades negativas, 1 desconto em falta,
1 duplicado nos talões, 1 chave duplicada nas reposições, 3 clientes anómalos, cliente 0,
5 238 reposições em 2021–2022, talões pós-COVID, 222 produtos sem atributos.

| Grupo de testes | Nº | Desenvolvimento | Computador do grupo |
|---|---|---|---|
| Estrutura, contagens, quantidades, datas | 22 | ✅ | ✅ |
| Problemas preservados | 7 | ✅ | ✅ |
| Integridade referencial, rastreabilidade, CSV intactos | 9 | ✅ | ✅ |
| Recusa de reimportação sem `--recriar` | 1 | ✅ | ✅ |
| Reimportação com `--recriar` e falha simulada (lentos, destrutivos) | 2 | ✅ | não executados (por opção) |
| **Total Fase 1** | **41** | ✅ **41/41** | ✅ **39/39 executados** |

**Validação no computador do grupo (30/10/2026, 22:20, Windows + Docker Desktop):**
- `visuelle_origem` estava vazia; primeira importação com `python -m src.bootstrap.importar_origem` (sem `--recriar`);
- 9 tabelas no esquema `origem` com as contagens esperadas (incluindo `importacao` com 4 registos);
- `python -m pytest -m "not lento"` → **63 passed, 2 deselected** (24 da Fase 0 + 39 da Fase 1), o que inclui
  as 9 chaves estrangeiras validadas, 0 registos órfãos e os 5 CSV iguais ao manifesto SHA-256;
- os 2 testes lentos apagam e recriam a base; não foram executados no computador do grupo para evitar
  operações destrutivas (passaram no ambiente de desenvolvimento).

Aprendizagem: somas de `double precision` no PostgreSQL variam na 12.ª casa decimal (agregação paralela)
e `float8::numeric` arredonda a 15 algarismos; os testes comparam via `::text::numeric`, provando que
cada valor foi guardado sem perda.

## 7. Fase 2 — Data Warehouse: esquemas, controlo e dimensões ✅

**Data:** 30/10/2026 · Documentação: [`fase2_dw.md`](fase2_dw.md) · Diagrama: [`diagramas/modelo_dw_fase2.png`](diagramas/modelo_dw_fase2.png)

Criado:
- esquemas `raw`, `stg`, `dw`, `ml`, `ctl` em `visuelle_dw` (servidor separado da origem, sem `dblink`/`postgres_fdw`);
- controlo: `ctl.execucao`, `ctl.watermark`, `ctl.erro`, `ctl.regra_qualidade` (Q01–Q10), `ctl.quarentena`;
- aterragem e preparação das dimensões: `raw.produto`, `raw.loja`, `raw.produto_marco`, `stg.produto`, `stg.loja`;
- dimensões: `dim_data` (2 922 dias), `dim_atributo` (96 + 2 membros), `dim_produto` (5 577 + 2 membros),
  `dim_loja` (129), `dim_modelo` (26: 5 por produto + 7 × categoria/cor/tecido);
- `criar_dw.py`, `main_etl.py` (etapa `dimensoes`), `extract_origem.py`, `transform_dimensoes.py`, `loader.py`,
  `controlo.py`, `quarentena.py`, `catalogo_modelos.py`; 34 testes; decisões I15–I27.

Regras anti-fuga nas dimensões: só dados mestre, calendário conhecido antecipadamente e a data do primeiro
evento já ocorrido. Sem preço, sem agregados, sem marcas dependentes da seleção de `sales.csv`
(removida a `presente_no_relatorio` prevista no plano).

| Grupo de testes | Nº | Desenvolvimento | Computador do grupo |
|---|---|---|---|
| Estrutura e separação | 9 | ✅ | ✅ |
| Dimensões (data, atributo, produto, loja, modelo) | 14 | ✅ | ✅ |
| Anti-fuga de informação | 4 | ✅ | ✅ |
| Controlo, quarentena e repetição controlada | 7 | ✅ | ✅ |
| **Total Fase 2** | **34** | ✅ **34/34** | ✅ **34/34** |

**Validação no computador do grupo (30/10/2026, 23:08, Windows + Docker Desktop):**
- `python -m src.bootstrap.criar_dw` e `python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24`
  executados sem erros; `visuelle_origem` não foi alterada;
- `python -m pytest -m "not lento"` → **97 passed, 2 deselected** (24 da Fase 0 + 39 da Fase 1 + 34 da Fase 2);
- 1 aviso do pandas num teste de calendário: `Series.dt.weekday` foi trocado por `dayofweek`, que também está
  descontinuado na versão do grupo (23:18, 97 passed, 1 warning); a forma final é `Series.dt.day_of_week`.
  O que o teste verifica não mudou.

Problemas encontrados: (1) nomes sem esquema por causa do `search_path` do utilizador `dw` — corrigido no teste e
adotada a regra de SQL sempre qualificado; (2) evidência de que, ao nível do produto, a 1.ª reposição sem os +7 dias
coincide mais vezes com o lançamento (55% vs 30%) — decisão adiada para a análise de sensibilidade da Fase 5.

## 8. Fase 3 — ETL dos factos internos (carga incremental simulada) ✅

**Data:** 30–31/10/2026 · Documentação: [`fase3_factos.md`](fase3_factos.md) · Diagrama: [`diagramas/modelo_dw_fase3.png`](diagramas/modelo_dw_fase3.png)

Decisões aprovadas pelo grupo antes da implementação (registadas como I28, I29, I31 e I38):

- numeração dos ficheiros SQL: 06 factos internos, 07 Google Trends, 08 factos analíticos, 09 `ml`, 10 vistas;
- quarentena com identidade estável por regra, fonte e chave, mais o histórico das validações;
- `raw` só com os incrementos realmente extraídos e sem duplicar dados estáticos;
- testes das fases anteriores adaptados sem eliminar nenhuma verificação;
- testes pesados separados no marcador `completo`.

Criado:

- `database/dw/06_factos_internos.sql`:
  - `fact_compra`, `fact_reposicao`, `fact_relatorio_vendas`;
  - `raw`/`stg` das 3 fontes;
  - `ctl.quarentena_detecao`;
  - watermark com data de referência;
  - migração da quarentena da Fase 2;
- `criar_dw --atualizar` (aplica só ficheiros novos, registados em `ctl.script_sql`);
- etapa `factos_internos` com `--modo inicial|incremental`;
- transformações e validações (Q01–Q06, Q08);
- carga idempotente;
- 21 testes novos; decisões I28–I39.

Resultados à data de referência 2020-02-24 (ambiente de desenvolvimento):

| Facto | Linhas | Medida | Reconciliação com a origem |
|---|---|---|---|
| `fact_compra` | 3 150 684 | 3 198 407 unidades fidelizadas | origem 3 150 685 / 3 198 408 − 1 duplicado (Q03) |
| `fact_reposicao` | 939 678 | 4 906 496 unidades repostas | 939 679 linhas → 939 678 chaves (Q04: 1 + 8 = 9) |
| `fact_relatorio_vendas` | 1 280 416 | 1 598 651 reportadas (1 602 091 válidas) | igual; descontos e preços exatos |

Quarentena (problemas únicos):

| Q01 | Q02 | Q03 | Q04 | Q05 | Q06 | Q07 | Q08 |
|---|---|---|---|---|---|---|---|
| 3 381 | 1 | 1 | 1 | 3 | 0 | 222 | 0 |

Com o histórico completo (testes `completo`), os números coincidem com o plano:

- Q01 = 3 386;
- talões 3 232 399 − 1;
- reposições 4 943 230;
- relatório 1 599 100.

| Grupo de testes | Nº | Desenvolvimento | Computador do grupo |
|---|---|---|---|
| Fase 3 rápidos (estrutura, carga, reconciliação, qualidade, quarentena, raw, idempotência, equivalência curta, modos, falha simulada, migração) | 17 | ✅ 17/17 | ✅ 17/17 |
| Fase 3 `completo` (equivalência e reconciliação com todo o histórico) | 4 | ✅ 4/4 (6 min 30 s) | opcional (vários minutos) |
| Fases 0–2 (6 testes da Fase 2 adaptados, nenhuma verificação eliminada) | 97 | ✅ 96/97 (o teste de Docker não corre no ambiente de desenvolvimento) | ✅ 97/97 |

**Validação no computador do grupo (31/10/2026, ~11:05, Windows + Docker Desktop, Python 3.14):**
- `criar_dw --atualizar` e a carga inicial `--etapa factos_internos --modo inicial --data-referencia 2020-02-24` correram;
- `python -m pytest -m "not lento and not completo"` → **114 passed, 6 deselected, 77 warnings** (1 min 09 s);
- o aviso do pandas da Fase 2 (`dt.day_of_week`) **desapareceu**;
- os 77 avisos eram novos: `Pandas4Warning`, porque o argumento `float_precision="round_trip"` usado na extração está
  descontinuado no pandas do grupo (mais recente do que o do desenvolvimento, 3.0.5). **Corrigido:** as colunas
  `double precision` (desconto e preço) passam a ser lidas como texto e convertidas com o conversor exato do numpy
  (decisão I39). Verificado no desenvolvimento: os 1 282 200 descontos e os 106 850 preços são iguais, valor a valor,
  aos da origem; testes rápidos e reconciliação total passam. **Por confirmar no computador do grupo:** 114 passed sem avisos.

Nota: na primeira tentativa os comandos correram antes de o ambiente virtual estar ativo (Python do sistema sem
`python-dotenv`); falharam ao importar e não alteraram nenhuma base.

Problemas encontrados:

1. A primeira versão da carga inicial demorava cerca de 4,5 min. Passou para cerca de 1 min 40 s ao retirar as chaves estrangeiras e os índices durante a carga e recriá-los no fim da mesma transação (I34).
2. Um incremento vazio não trazia o tipo das colunas de data; corrigido na extração.
3. Os testes de equivalência com todo o histórico demoram vários minutos; separados no marcador `completo` (I38).

**Encerramento (31/10/2026):** o grupo considerou a Fase 3 implementada e pediu a confirmação da correção dos avisos.
Confirmada num ambiente com as mesmas versões do computador do grupo (Python 3.14.6, pandas 3.1.0, numpy 2.5.4,
SQLAlchemy 2.1.6, pytest 9.2.0), com os avisos de descontinuação tratados como erros: 113 passed + o teste de Docker
(não executável nesse ambiente), **sem avisos**. O mesmo código com `float_precision` reproduz o `Pandas4Warning` nesse
ambiente, por isso a verificação é fiel. Não foi possível correr o pytest no computador do grupo a partir do chat
(as bases não são acessíveis); a repetição aí fica junto com a validação da Fase 4.

## 9. Fase 4 — Integração do Google Trends ✅

**Data:** 31/10/2026 · Documentação: [`fase4_google_trends.md`](fase4_google_trends.md) · Diagrama: [`diagramas/modelo_dw_fase4.png`](diagramas/modelo_dw_fase4.png)

Criado:

- `database/dw/07_google_trends.sql`: `ctl.ficheiro_externo`, `raw.gtrends_interesse`, `stg.interesse_pesquisa`,
  `dw.fact_interesse_pesquisa`, índice único do termo em `dim_atributo`;
- `extract_gtrends.py` (CSV original lido diretamente, SHA-256 verificado, cópia datada em `data/landing/gtrends/`,
  largo → longo, janela de disponibilidade) e `transform_gtrends.py` (Q09, qualidade das séries);
- etapa `google_trends` com `--modo inicial|incremental`;
- 23 testes; decisões I40–I48.

Valores reais do ficheiro (confirmam a análise exploratória, exceto o número de séries esparsas):

| 220 semanas × 96 termos | Valores | Válidos | −1 → NULL | Zeros | Esparsas (> 50% de zeros) |
|---|---|---|---|---|---|
| 2015-10-05 a 2019-12-16 | 21 120 | 20 460 (soma 1 050 882,6) | 660 (3 termos) | 1 243 | 6 (a proposta dizia 8 = limiar ≥ 40%) |

`fact_interesse_pesquisa`: 21 120 linhas, 96 atributos (27 categorias, 10 cores, 59 tecidos), igual ao CSV valor a valor.
`dim_atributo`: 87 séries válidas, 6 esparsas, 3 em falta. Quarentena: Q09 = 3 termos, Q10 = 6 termos, Q08 = 0.

Nota metodológica: a fonte foi integrada sem atribuir valor preditivo ao índice (os testes exploratórios não o
encontraram); a utilidade será reavaliada nas Fases 5 e 6.

| Grupo de testes | Nº | Desenvolvimento (versões do grupo) | Computador do grupo |
|---|---|---|---|
| Fase 4 | 23 | ✅ 23/23 (17 s) | por validar |
| Fases 0–3 rápidos (8 testes adaptados, nenhuma verificação eliminada) | 114 | ✅ 113/114 (Docker não executável) | por validar |
| Fase 3 `completo` | 4 | ✅ 4/4 (6 min 20 s) | opcional |

Problemas encontrados: (1) uma consulta de teste com `regclass::text` omitia o esquema `dw` (`search_path`, I26) —
corrigida com nomes qualificados; (2) um teste da Fase 3 lia as chaves de todos os `fact_*` — restringido aos 3 internos.

**Validação no computador do grupo (31/10/2026, ~12:24, Windows + Docker Desktop, Python 3.14.7):**
- `python -m src.utils.verificar_fase4` (só leitura) → **30/30 verificações OK**: 21 120 linhas, 96 atributos, 220 semanas,
  660 nulos (3 termos × 220), 1 243 zeros, reconciliação valor a valor com o CSV, `raw` com os −1 preservados, watermarks,
  quarentena (Q09 = 3, Q10 = 6, Q08 = 0), 0 órfãos, factos da Fase 3 preservados, origem e CSV intactos;
- `python -m pytest -m "not lento and not completo"` → **137 passed, 6 deselected**, sem avisos (1 min 26 s). No desenvolvimento
  tinham passado 136 porque o teste dos contentores Docker não corre lá;
- os 66 ficheiros do repositório coincidem com a versão testada (SHA-256; os PNG diferem só na compressão).

## 10. Fase 5 — Indicadores de tendência e deteção precoce ✅

**Data:** 31/10/2026 · Documentação: [`fase5_analise.md`](fase5_analise.md) · Diagrama: [`diagramas/modelo_dw_fase5.png`](diagramas/modelo_dw_fase5.png)

Criado:

- `08_factos_analiticos.sql` (`fact_tendencia_atributo`, `fact_previsao`) e `09_ml.sql` (painel, variáveis D+14, avaliação, sensibilidade);
- `src/analise/` (`painel`, `indicadores`, `variaveis`, `deteccao_precoce`, `extracao`) e `src/main_analise.py`;
- `src/utils/verificar_fase5.py`;
- 18 testes; decisões I49–I58.

Todas as unidades vêm só dos talões de clientes fidelizados (sem clientes anómalos); o relatório de vendas não é usado.

| Tabela | Linhas (ref. 2020-02-24) |
|---|---|
| `ml.painel_par_semana` (par × semana ativa, com zeros; 70% das unidades dos talões) | 4 521 954 |
| `dw.fact_tendencia_atributo` (96 atributos × semana; 115 quedas e 77 subidas anómalas) | 13 685 |
| `ml.variaveis_produto_d14` | 5 577 |
| `dw.fact_previsao` (5 modelos × 1 887 produtos das coortes de 2019) | 9 435 |

**Revalidação** (médias dos 4 cortes de 2019; lançamento pelas reposições, sem preço):

| Modelo | WAPE | Spearman | Top-10% | Exploratório |
|---|---|---|---|---|
| M0 (lançamento) | 0,482 | 0,564 | 0,394 | 0,449 / 0,45 / 0,40 |
| M2 (+ talões D1–14) | **0,412** | **0,657** | **0,530** | 0,396 / 0,64 / 0,47 |
| M3 (+ Google Trends) | 0,417 | 0,654 | 0,504 | — |

A conclusão mantém-se: o M2 melhora o M0 nas 3 métricas em todos os cortes; o Google Trends não melhora de forma
consistente. Decisões do grupo (31/10/2026): lançamento mantém-se em 1.ª reposição + 7 dias como aproximação operacional,
justificada pelo processo e pela disponibilidade da informação, não pelo desempenho no teste (I52); par ativo de 12 semanas
documentado como aproximação (I51); DW principal a 2020-02-24, com março de 2020 como experiência separada (I58).
Março de 2020 é sinalizado como queda anómala (8 de 8 cores na semana do confinamento), verificado numa base temporária.

| Grupo de testes | Nº | Desenvolvimento (versões do grupo) | Computador do grupo |
|---|---|---|---|
| Fase 5 rápidos | 17 | ✅ 17/17 | ✅ 17/17 |
| Fase 5 `completo` (março de 2020) | 1 | ✅ 1/1 (com os 4 da Fase 3: 5/5 em 10 min) | opcional |
| Fases 0–4 rápidos (2 testes da Fase 2, 1 da Fase 3 e o `verificar_fase4` adaptados) | 137 | ✅ 136/137 (Docker não executável) | ✅ 137/137 |

Problemas encontrados:
1. O cálculo do momentum em ciclos Python demorava cerca de 54 s. A versão vetorial demora 2 s e corrigiu um caso
   limite: semanas sem pares no início de uma série contavam como "em falta" em vez de zero (31 de 13 685 linhas).
2. Nas reconstruções do painel a carga em massa não chegava a ser usada (a tabela só era esvaziada depois da
   verificação). Corrigido, e passou a recriar também a PK: 96 s → 40 s.
3. O dataset não tem lançamentos depois de dezembro de 2019, por isso não há alertas "atuais" de 2020.

**Validação no computador do grupo (31/10/2026, ~13:39, Windows + Docker Desktop, Python 3.14.7):**
- `criar_dw --atualizar` aplicou 08 e 09; `main_analise --etapa todas` correu em cerca de 1 min 45 s (tendências 14 s,
  deteção 33 s, sensibilidade 58 s);
- painel 4 521 954 linhas; tendências 13 685 linhas (115 quedas, 77 subidas); 5 577 produtos; 9 435 previsões;
- métricas iguais às do desenvolvimento até à 3.ª casa decimal (M0 0,482 / 0,564 / 0,394; M2 0,412 / 0,657 / 0,530),
  incluindo a variante +0 dias e a sensibilidade do par ativo;
- `python -m src.utils.verificar_fase5` → **18/18 verificações OK**;
- `python -m pytest -m "not lento and not completo"` → **154 passed, 7 deselected**, sem avisos (2 min 57 s).

**Revisão do grupo (31/10/2026):** Fase 5 aprovada, com as decisões I51, I52 e I58 acima.

## 11. Fase 6 — Previsão por atributo e avaliação dos modelos ✅

**Data:** 31/10/2026 · Documentação: [`fase6_previsao.md`](fase6_previsao.md) · Diagrama: [`diagramas/modelo_dw_fase6.png`](diagramas/modelo_dw_fase6.png)

Criado:

- `10_vistas.sql` (`dw.vw_avaliacao_modelo`, `ml.comparacao_atributo`);
- `src/analise/previsao.py` e `avaliacao.py`; etapa `previsao` em `main_analise.py`;
- `src/utils/verificar_fase6.py`;
- 12 testes; decisões I59–I66.

Sem tabelas novas no `dw`: as previsões por atributo usam `dw.fact_previsao` (`produto_key = −2`, `medida = 'log_intensidade'`).

| Objeto | Linhas (ref. 2020-02-24) |
|---|---|
| `dw.fact_previsao`, nível atributo (7 modelos × 3 tipos × 3 horizontes; 54 termos) | 47 446 |
| `dw.fact_previsao`, nível produto (Fase 5, inalterado) | 9 435 |
| `ml.comparacao_atributo` (3 tipos × 3 h × 7 modelos × 2 períodos) | 126 |

**Resultados, origens de 2019** (ganho de MAE face ao sazonal ingénuo puro, nas mesmas linhas; h = 1 / 4 / 8):

| Modelo | Categoria | Cor | Tecido |
|---|---|---|---|
| Momentum | **+0,121 / +0,055 / +0,031** | **+0,060** / +0,007 / −0,002 | +0,052 / −0,006 / −0,019 |
| Google Trends | −0,016 / −0,018 / +0,002 | −0,033 / −0,050 / −0,016 | −0,041 / −0,047 / −0,034 |
| Momentum + GT | +0,119 / +0,054 / +0,029 | +0,045 / −0,021 / −0,024 | +0,051 / −0,005 / −0,023 |
| ETS (subconjunto) | +0,076 / −0,097 / −0,130 | +0,108 / −0,039 / −0,151 | +0,111 / −0,129 / −0,218 |
| B0 + constante | −0,014 / −0,017 / +0,001 | −0,018 / −0,029 / −0,004 | −0,038 / −0,044 / −0,030 |

**Resultados negativos** (todos documentados):

- o Google Trends piora;
- o ETS e a constante não batem o sazonal ingénuo a 4 e 8 semanas;
- nas origens de 2019-12-23 a 2020-02 (as únicas fora da análise exploratória, amostra pequena), o momentum é pior do que o B0 a 1 e 4 semanas.

**Validade:** as origens de 2019 foram usadas na análise exploratória para escolher sinais, referência, modelos e a janela D+14, e a inicialização do ETS foi comparada nesses dados. **Não é validação independente** (`fase6_previsao.md` §7).

| Grupo de testes | Nº | Desenvolvimento | Computador do grupo |
|---|---|---|---|
| Fase 6 | 12 | ✅ 12/12 | ✅ 12/12 |
| Fases 0–5 rápidos (3 testes da Fase 2, 2 da Fase 3, 1 da Fase 5 e `verificar_fase5` adaptados) | 154 | ✅ 153/154 (Docker não executável) | ✅ 154/154 |
| `completo` (Fases 3 e 5) | 5 | ✅ 5/5 | opcional |

Problemas encontrados:

1. O ETS com inicialização heurística e parâmetros reajustados por mês era muito pior. Passou-se à inicialização `estimated`, reajustada em cada origem. **Esta escolha foi feita olhando para os dados de teste** e está declarada (I63). A conclusão (ETS pior a 4 e 8 semanas) é a mesma com as duas variantes.
2. A regra de seleção de termos da análise exploratória usava a cobertura de todo o período. Passou a usar só semanas anteriores a 2019. Com a regra antiga, o B0 reproduz o MAE exploratório exatamente na categoria e na cor, e a menos de 0,001 no tecido.
3. Dois testes das fases anteriores pressupunham que o esquema `dw` não tinha vistas. Foram adaptados sem retirar verificações (`fase6_previsao.md` §10).

**Validação no computador do grupo (31/10/2026, ~14:30, Windows + Docker Desktop, Python 3.14.7):**
- `criar_dw --atualizar` aplicou `10_vistas.sql`; `main_analise --etapa previsao` em 50 s (47 446 previsões);
- `python -m src.utils.verificar_fase6` → **13/13**; `python -m src.utils.verificar_fase5` → **18/18**;
- `python -m pytest -m "not lento and not completo"` → **166 passed, 7 deselected** (4 min 8 s), sem avisos;
- ganhos iguais aos do desenvolvimento, exceto o ETS da categoria na 3.ª casa decimal (+0,075 / −0,098 / −0,131 contra +0,076 / −0,097 / −0,130): diferença numérica do otimizador do statsmodels entre plataformas, sem efeito na conclusão.

### 11.1 Testes `completo`

Desenvolvimento (31/10/2026, Python 3.14, avisos tratados como erros): `python -m pytest -m completo` → **5 passed** (4 da Fase 3 + março de 2020 da Fase 5, que já cria o DW temporário com `10_vistas.sql`) em 8 min 24 s. Testes rápidos das Fases 0–6: **165 passed**, 1 falha (Docker, não executável neste ambiente).

## 12. Fase 7 — Metabase e dashboards ✅

**Data:** 31/10/2026 · Documentação: [`fase7_metabase.md`](fase7_metabase.md)

Criado:

- serviço `metabase` (v0.58.38) no Docker Compose; metadados em `metabase_app` no servidor do DW (I67);
- papel `metabase_leitura` só com `SELECT` em 14 objetos do esquema `dw` (I68), por `configurar_metabase.py`;
- `11_vistas_bi.sql`: 6 vistas, nenhuma tabela nova (I69);
- `database/queries/01–06` (40 consultas) e `src/metabase/` (especificação e provisionamento pela API, I70);
- 6 dashboards, um por requisito RSD1–RSD6 (I71);
- `verificar_fase7.py`; 31 testes; decisões I67–I71.

**Computador do grupo (31/10/2026):**

- 1.ª tentativa: a descarga da imagem falhou (erro de rede do Docker Hub). Testes rápidos nesse momento: **195 passed, 2 skipped** (os do Metabase).
- Depois de `docker compose pull metabase`:
  - `provisionar` criou os 6 dashboards e executou os **40 cartões no Metabase, todos com dados**;
  - `verificar_fase7` → **10/10**;
  - `pytest tests/test_fase7_metabase.py` → **31 passed**.
- Revisão visual no browser (6 dashboards percorridos). Ajustes feitos depois:
  - títulos sem prefixo;
  - formato português de números e datas;
  - percentil em %;
  - alertas legíveis;
  - gráficos sem "Outros";
  - altura dos textos.

| Grupo de testes | Nº | Desenvolvimento | Computador do grupo |
|---|---|---|---|
| Fase 7 (sem Metabase) | 29 | ✅ 29/29 | ✅ 29/29 |
| Fase 7 (`metabase`) | 2 | não executável (sem Metabase) | ✅ 2/2 |
| Fases 0–6 rápidos (3 testes adaptados) | 166 | ✅ | ✅ |

**Encerramento (31/10/2026):** o grupo repetiu `provisionar` (16:59, com os ajustes visuais), `verificar_fase7` e os testes rápidos (terminados às 17:04, sem falhas registadas na cache do pytest). Fase 7 concluída.

## 13. Fase 8 — Auditoria global, documentação e relatório (em curso)

**1.ª etapa: auditoria técnica (31/10/2026)** — [`auditoria_fase8.md`](auditoria_fase8.md); scripts só de leitura em `docs/auditoria/`.

- **CSV → origem:** reconciliação completa (SHA-256 iguais no computador do grupo; talões iguais por produto × loja × dia).
- **Origem → DW:** talões iguais linha a linha; as únicas diferenças são as da quarentena.
- **Indicadores:** recalculados de forma independente, com diferença 0.
- **Métricas:** recalculadas, com diferença ≤ 10⁻¹⁵.
- **Anti-fuga:** confirmado.
- **Dashboards:** iguais ao DW. O DW do grupo é igual ao de desenvolvimento (via Metabase), exceto o ETS na 3.ª casa decimal.
- **53% vs 37,5%:** métricas diferentes (ordenação na coorte vs precisão do alerta operacional com o limiar do treino). Não há erro.
- **Problemas encontrados:** 0 críticos; 3 médios (M1 apresentação das métricas de alerta; M2 partilha pública do Metabase ativa; M3 ressalva de validade no dashboard 2); 7 baixos; 2 informativos.

**Auditoria aprovada pelo grupo (31/10/2026).** Correções aplicadas: M1, M2, M3, B1, B2, B3, B5, B6 (B4 adiada; B7 mantida); decisões I72–I74.

Computador do grupo (31/10/2026, ~17:35): `docker compose up -d` (portas só em 127.0.0.1; contentores recriados, volumes mantidos); `provisionar` → 6 dashboards e **43 cartões com dados**; `verificar_fase7` → **12/12** (partilha pública desativada; grupos sem administração sem SQL nativo nem descargas); `pytest tests/test_fase7_metabase.py` → **32 passed**. Dashboard 2 confirmado no browser: 1.887 avaliados, 334 alertas, 17,7% sinalizados, precisão dos alertas 37,5%, cobertura 65,8%, tabela por corte com a precisão de ordenação.

**2.ª etapa: relatório.** Índice aprovado ([`relatorio/indice_proposto.md`](relatorio/indice_proposto.md)). Capítulos 5 e 6 aprovados (Capítulo 6 a 31/10/2026, depois da correção I75); Capítulo 7 aprovado (31/10/2026; revisto a 31/10/2026: convenção dos horizontes confirmada em `fact_previsao`, início do *z*-score corrigido para 2018-06-04 também em `fase5_analise.md`, descrição dos testes anti-fuga precisada com a verificação `docs/auditoria/a7_variaveis_vs_alvo.py`, 6 capturas dos dashboards nas Figuras 7.3–7.8), com as Figuras 6.2–6.4 em BPMN 2.0 (`.bpmn` + `.png`).

**Capítulo 3 aprovado (31/10/2026; com declaração do uso de IA generativa em 3.2 e a auditoria descrita como interna). Capítulo 4 aprovado (31/10/2026; RC8 sem afirmar conformidade com o RGPD, RO3 restrito ao ETL, RO5 sem avaliação formal de desempenho, RM6 sem versionamento de artefactos e novo RM9, Tabela 4.11 com origem dos cálculos e publicação). Capítulo 1 aprovado (31/10/2026; referência Skenderi et al. com ordem de autores e páginas corrigidas, números do artigo distinguidos dos ficheiros, Google Trends como ficheiro do próprio Visuelle 2.0, resultados exploratórios de 2019 sem validação independente). Capítulo 2 (Análise de Viabilidade) aprovado (31/10/2026, depois de corrigir: base jurídica não determinada nem documentada; sem concluir que o risco legal é reduzido; licença do Visuelle 2.0 descrita como não explícita (formulário e pedido de citação); 14 objetos do Metabase descritos com rigor; 5 577 produtos nos ficheiros, 222 sem atributos; custos de integração como apreciação qualitativa; referências EUR-Lex e Docker atualizadas). Conteúdo: técnica, económica (qualitativa, sem valores inventados), organizacional, legal e ética (identificador de cliente tratado como pseudonimizado, sem afirmar conformidade com o RGPD; licença do Visuelle 2.0 não explícita) e ganhos esperados vs demonstrados. Capítulo 8 (Construção, Validação, Documentação e Justificação das Ferramentas) aprovado (2.ª versão, com as 6 correções pedidas e os resultados da validação de ponta a ponta).**

**Validação de ponta a ponta da cadeia de dados e análise (31/10/2026, 23:01–23:20 UTC; autorizada pelo grupo)** — [`validacao_e2e.md`](validacao_e2e.md). Ambiente de desenvolvimento (Linux), sem ligação às bases do grupo; bases temporárias novas `visuelle_origem_e2e_20261031` e `visuelle_dw_e2e_20261031`; guarda que confirma servidor, porta e `current_database()` antes de cada comando; código igual ao do computador do grupo (SHA-256 de 65 ficheiros); CSV = manifesto. Sequência do README à referência 2020-02-24 sem erros (cerca de 7 min); `verificar_fase4` 30/30, `verificar_fase5` 18/18, `verificar_fase6` 13/13. Comparação só de leitura com o DW de referência do ambiente de desenvolvimento (não com o DW do grupo): origem 9/9 tabelas iguais; DW 25/39 iguais (todas as dimensões, factos, `ml` e *watermarks*); as 14 diferenças são técnicas ou de histórico (registo de execuções, deteções, erros de desenvolvimento, modo de aplicação do SQL, cópias da Fase 2 anteriores a I31, `stg` transitória). Bases de referência do desenvolvimento inalteradas (impressão digital antes = depois); sistema do computador do grupo não usado. Validação aprovada pelo grupo; Capítulo 8 aprovado (31/10/2026). Bases temporárias mantidas até autorização para as apagar. Capítulo 8 corrigido (DW de referência do ambiente de desenvolvimento; exceções às bases temporárias: idempotência e os 2 testes `lento`, não executados no computador do grupo). Capítulo 9 (Análise Crítica e Propostas de Melhoria) aprovado (31/10/2026, depois de 5 correções de redação: RC8 como condição prévia obrigatória para produção; credenciais predefinidas; MAE na escala logarítmica; observações sobre a NextByte limitadas ao material inspecionado; 84% definido como talões ÷ relatório nos 106 850 pares do relatório, 12 semanas, recalculado só por leitura: 1 352 572 / 1 602 091). Capítulo 10 (Conclusão) aprovado (31/10/2026, com 3 correções: ETS vs momentum a 4 e 8 semanas; exploratório / verificações técnicas / falta de validação preditiva independente; papel da IA e do grupo). **Montagem final — Fase A (inventário e coerência):** [`relatorio/revisao_coerencia_faseA.md`](relatorio/revisao_coerencia_faseA.md); 10 capítulos presentes e aprovados; 10 inconsistências identificadas (A1–A10), nenhuma corrigida sem decisão do grupo; 2 referências a acrescentar na Fase B (Kimball; Hyndman e Koehler). **Revisão final da Fase A (31/10/2026):** A1–A10 aplicadas por decisão do grupo. A1 verificada só por leitura: 82,6% = 1 323 817 / 1 602 091 (sem os 3 clientes anómalos), 84,4% com eles; a diferença é de 28 755 unidades (os 56 649 da 1.ª versão eram o total dos clientes anómalos em todo o `fact_compra`, um universo diferente). Tabelas renumeradas (82, sem sufixos). **Fase B:** bibliografia consolidada proposta (`relatorio/bibliografia.md`, 19 referências, estilo de tipo APA, citações autor–data acrescentadas nos Capítulos 1, 2, 3, 4, 5, 6, 7, 8 e 9); por confirmar pelo grupo: páginas do RGPD, títulos dos guiões das aulas e identificação do NextByte. **Fase A aprovada e encerrada; Fase B aprovada** (31/10/2026) com ajustes: sufixos do Docker e do Metabase trocados (documentação = s.d.-a; licenças = s.d.-b), documentação do Metabase v0.58, Pedregosa sem o número 85, NextByte como s.d. (ano letivo 2025/2026; ano de entrega não documentado), RGPD pp. 1–88 confirmadas, lista alfabética única (APA 7). **Fase C:** inventário e proposta de anexos (`relatorio/anexos_proposta.md`), com as decisões D1–D10 em aberto; nenhum anexo produzido ainda. **Fase C — Anexos A–I produzidos (01/11/2026, em revisão)** em `relatorio/anexos/`, por leitura do DW de referência do ambiente de desenvolvimento (ref. 2020-02-24): A dicionário (228 colunas da origem e do `dw`, 0 sem descrição; completo no repositório, com 178 de 441 colunas técnicas não documentadas), B matriz fonte-destino, C catálogo Q01–Q10 e contagens, D BPMN ampliados (bpmnlint: 0 problemas), E testes (resumo; lista completa no repositório), F auditoria e validação de ponta a ponta, G resultados completos (40 + 126 linhas; CSV no repositório), H guia (fiel ao README, credenciais como marcadores), I inventário (sem código). D8 aplicada: identificadores dos 3 clientes anómalos retirados do Capítulo 6 e da revisão da Fase A; mantêm-se no código e na documentação interna (repositório com acesso controlado). Remissões para os anexos nos Capítulos 1, 6, 7 e 8. **Revisão dos anexos (01/11/2026):** 7 correções e confirmações em `relatorio/correcoes_faseC.md`. Destaques: no Anexo H, o Metabase só arranca depois de `configurar_metabase` (o README tem a ordem incorreta; correção documental proposta, não aplicada), `Activate.ps1`, testes destrutivos separados e `stop` em vez de `down`; Anexo F com o âmbito real da comparação através do Metabase (14 objetos); Anexo G com a ressalva sobre os IC do período posterior, sem afirmar que as tabelas `ml` foram comparadas com o DW do grupo. **2.ª ronda (01/11/2026):** Anexo A (restrições compostas, CHECK completos, pseudonimização, chaves naturais/substitutas), Anexo E (Fase 3 = 20 rápidos + 4 completo; desenvolvimento 198 + 2 ignorados + 1 falhado = 201, com a atribuição dos ignorados declarada como inferência), README atualizado (só documental). **Fase C encerrada.** **Fase D — versão consolidada provisória** (`relatorio/montagem/`): PDF (capa + 176 p.) e DOCX, com resumo, abstract, índice paginado, listas de figuras (18) e de tabelas (108), siglas, 10 capítulos, referências e 9 anexos; verificação visual em `montagem/verificacao_visual.md`. **Não está pronta para entrega:** faltam a revisão do grupo, a capa e o modelo do docente. Metabase não recriado num ambiente isolado: **RM1 mantém-se parcial**. Conteúdo do Capítulo 3: planeamento, metodologia por fases, cronograma com prazos previstos e datas reais (Figura 3.1), arquitetura global e processos (Figuras 3.2 e 3.3), objetivos mensuráveis.

**Correção encontrada na revisão do Capítulo 6 (31/10/2026, I75).** Uma carga inicial de `factos_internos` interrompida a meio (falha na 2.ª fonte) não podia ser retomada: `inicial` e `incremental` eram ambos recusados. Reproduzido em bases temporárias e corrigido em `src/main_etl.py` (`verificar_modo` e o ciclo das fontes): repetir `--modo inicial` à mesma data ignora as fontes concluídas e carrega as restantes; os estados inconsistentes continuam recusados. 3 testes novos em `test_fase3_factos.py`. Ambiente de desenvolvimento: bateria rápida **198 passed**, 2 skipped (a única falha é o teste dos contentores Docker, que não existem nesse ambiente); testes `completo` **5 passed** (equivalência e reconciliação com todo o histórico, 9 min 27 s). **Computador do grupo (31/10/2026, 19:49):** `pytest tests/test_fase3_factos.py -k "retoma or modos_recusados or falha_simulada"` → **5 passed** (4 min 52 s). **Bateria rápida completa no computador do grupo (31/10/2026, ~20:15, Docker e Metabase ligados):** `pytest -m "not lento and not completo" -rs` → **201 passed, 0 skipped, 0 failed, 7 deselected** (os `lento` e `completo`), 20 min 38 s. O DW principal e `visuelle_origem` não foram alterados.

## 14. Próximos passos

1. Escrever o Capítulo 7 (em curso), depois os restantes (3–4, 1–2, 8–9), com revisão do grupo em cada um.
