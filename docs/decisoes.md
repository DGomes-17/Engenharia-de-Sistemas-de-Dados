# Registo de decisões técnicas

Documento vivo: cada decisão tem data, justificação e consequências. Serve de base aos capítulos de
arquitetura, sistemas de dados e análise crítica do relatório.

## Decisões de âmbito (fixadas a 30/10/2026)

| ID | Decisão | Justificação / consequência |
|---|---|---|
| D1 | Os quatro CSV internos (`sales`, `customer_data`, `price_discount_series`, `restocks`) são importados para a base PostgreSQL `visuelle_origem` | Simula o sistema operacional da Nuna Lie, como a base relacional da NextByte e da PL04 |
| D2 | `vis2_gtrends_data.csv` é a fonte externa de natureza distinta, lida diretamente pelo ETL | Classificada como **dados estruturados** (tabela numérica termo×semana). Nos testes exploratórios **não demonstrou valor preditivo**; não é apresentada como indicador comprovado de procura |
| D3 | Dois serviços PostgreSQL 16 (origem e DW), Python para ETL e análise, Metabase para dashboards | Componentes mínimos; sem MongoDB, Spark, Kafka nem orquestradores dedicados |
| D4 | Implementação por fases com testes de aceitação | Ver `plano_implementacao.md` |
| D5 | Os CSV originais nunca são alterados nem copiados | Lidos de `DADOS_ORIGEM_DIR`; integridade verificada por manifesto SHA-256 |
| D6 | Carga incremental **simulada** por data de negócio (`--data-referencia` + watermark) | **Não é CDC**: as fontes são históricas e só crescem. CDC real (trigger de auditoria ou leitura de log, PL04) é apresentado como alternativa de produção |
| D7 | Os modelos só usam informação disponível no momento da previsão | Ver secção "Regras anti-fuga de informação" |
| D8 | Compras preservadas ao nível da linha de talão, na origem e no DW | `stfore_*.csv` não são importados |
| D9 | Sem imagens | `image_path` guardado só como metadado na origem; nunca lido nem processado |
| D10 | Sem comentários sintéticos e sem meteorologia no pipeline | Testes exploratórios: a meteorologia não acrescentou valor nem com o tempo real futuro; a chuva está a zero no ficheiro |

## Cuidados metodológicos (30/10/2026)

### C1 — Regras anti-fuga de informação (D7)
Nenhum modelo ou indicador pode usar, numa origem de previsão *t*:
- dados com data de negócio ≥ *t* (talões, semanas de reposição ou do Google Trends ainda não terminadas);
- **reposições futuras** (incluindo pares ativos que só serão abastecidos depois de *t*);
- **preços ou estatísticas calculadas com dados posteriores** a *t* (médias, codificações de atributos,
  padronizações e quantis calculados apenas com o conjunto de treino disponível em *t*);
- **a pertença de um par ao `sales.csv`** nem colunas que só existem para esse subconjunto
  (`release_date`, desconto), porque a seleção depende do resultado de vendas.

Cada fase de modelação terá testes automáticos: (a) a data máxima usada nas variáveis é < *t*;
(b) alterar dados posteriores a *t* não muda nenhuma variável.

### C2 — Definição de produto/par ativo é uma aproximação a validar
"Ativo durante 12 semanas a partir da 1.ª reposição + 7 dias" foi inferida nos dados (mediana do
desfasamento entre 1.ª reposição e `release_date` no subconjunto). É usada **apenas** como denominador
dos indicadores de intensidade. Todas as compras são preservadas na origem e em `fact_compra`,
mesmo fora das janelas ativas (~30% das unidades). A validação (Fase 5) compara alternativas
(desfasamento 0/7/14 dias; janela 8/12/16 semanas) e reporta a sensibilidade dos indicadores.

### C3 — Previsões por produto e por atributo são distinguidas no modelo
`fact_previsao` tem o atributo `nivel` (`produto` | `categoria` | `cor` | `tecido`) e chaves para
`dim_produto` e `dim_atributo` com membros "não aplicável", em vez de nulos. As métricas de avaliação são
sempre calculadas **separadamente por nível** (as vistas de avaliação agrupam por `nivel`), porque as
unidades, horizontes e métricas diferem: produto = vendas no resto do ciclo de vida (WAPE, Spearman,
precisão top-10%); atributo = intensidade semanal a 1/4/8 semanas (MAE, WAPE, MASE, viés).

## Decisões de implementação

| Data | ID | Decisão | Justificação |
|---|---|---|---|
| 30/10/2026 | I1 | Um único `.env` na raiz do projeto, usado pelo Docker Compose e pelo Python | Evita duas fontes de configuração divergentes (o plano previa `docker/.env.example`) |
| 30/10/2026 | I2 | Portas: origem 5434, DW 5433 | Mesmas convenções da NextByte; não colide com um PostgreSQL local na 5432 |
| 30/10/2026 | I3 | Fuso horário UTC nos dois servidores | As datas dos talões não têm fuso; evita conversões implícitas |
| 30/10/2026 | I4 | Um único `docker-compose.yml` (NextByte tinha um por serviço) | Arranque e testes mais simples; o Metabase entra no mesmo ficheiro na Fase 7 |
| 30/10/2026 | I5 | Tabelas da origem no esquema `origem` (não em `public`) | Separação explícita; o mesmo padrão será usado no DW (`raw`, `stg`, `dw`, `ml`, `ctl`) |
| 30/10/2026 | I6 | `compra_cliente.linha_id` e `reposicao.reposicao_id` = nº da linha no CSV | As fontes têm duplicados exatos (sem chave natural); o número da linha é determinístico e rastreável até ao ficheiro |
| 30/10/2026 | I7 | `NaN` do desconto guardado como `NULL` | `NULL` é a representação relacional de valor em falta; o caso fica identificável (1 linha) para o ETL |
| 30/10/2026 | I8 | Unidades do relatório guardadas como `integer` | Os 1 282 200 valores são inteiros (verificado antes da carga; a importação falha se não forem) |
| 30/10/2026 | I9 | Chaves estrangeiras e índices criados depois do `COPY`, na mesma transação | Carga mais rápida; a integridade referencial é validada de uma vez e uma falha anula toda a importação |
| 30/10/2026 | I10 | Reimportação só com `--recriar`, que apaga e recria o esquema dentro da transação | Repetição controlada sem duplicação; sem `--recriar` a importação é recusada |
| 30/10/2026 | I11 | Tabela `origem.importacao` com SHA-256, tamanho e nº de linhas de cada CSV | Rastreabilidade dos dados até ao ficheiro de origem (não é tabela de negócio) |
| 30/10/2026 | I12 | Preços e descontos em `double precision`; comparações nos testes via `::text::numeric` | Guarda o valor exato do CSV; `float8::numeric` arredonda a 15 algarismos e somas de `double` dependem da ordem |
| 30/10/2026 | I13 | Restrições só estruturais (`CHECK` em `semana_ciclo` 0–11 e `semana_iso` 1–53) | As regras de qualidade (ex.: unidades ≥ 0) pertencem ao ETL; a origem tem de aceitar os dados como vêm |
| 30/10/2026 | I14 | Documentação da importação em `docs/fase1_origem.md` (o plano previa `docs/importacao_origem.md`) | Nome consistente com `fase0_ambiente.md` |
| 30/10/2026 | I15 | O DW só recebe dados pelo ETL em Python (sem `dblink`/`postgres_fdw`) | Separação estrita entre o sistema operacional e o analítico; testado |
| 30/10/2026 | I16 | `raw` guarda uma cópia por execução (`execucao_id`); `stg` é `UNLOGGED` e transitória | Auditoria e reprocessamento a partir de `raw`; `stg` não precisa de durabilidade |
| 30/10/2026 | I17 | Registo da execução na sua própria transação; watermark na transação da carga e sem recuo | A execução fica registada mesmo em falha; o watermark nunca avança sem os dados (PL04) |
| 30/10/2026 | I18 | Catálogo de regras de qualidade Q01–Q10 e quarentena em `jsonb` | Regras documentadas e rastreáveis; substitui os CSV de quarentena da NextByte |
| 30/10/2026 | I19 | `dim_data` diária 2015–2022; factos semanais referenciam a segunda-feira (`inicio_semana_key`); sem `dim_semana` | Uma só dimensão de tempo; cobre o Google Trends (2015) e as reposições fora do período (2022) |
| 30/10/2026 | I20 | Membros -1/-2 só em `dim_atributo` e `dim_produto` | São os únicos necessários (produtos sem atributos; previsões de nível diferente). Valores inválidos noutras dimensões vão para quarentena |
| 30/10/2026 | I21 | `dim_produto` sem preço nem agregados; `dim_loja` sem `presente_no_relatorio` | Regra anti-fuga C1: o preço e a marca de presença dependem da seleção de `sales.csv` |
| 30/10/2026 | I22 | `data_lancamento_ref` = 1.º evento à data de referência (reposição + 7 dias; senão 1.ª compra) | Nunca posterior à referência (testado). Evidência C2: ao nível do produto, +0 dias coincide em 55% e +7 dias em 30% (±7 dias: 86% vs 90%); decisão final na Fase 5 |
| 30/10/2026 | I23 | `periodo_extraordinario` e `qualidade_gt` são só descritivos | Anotações ex-post ou calculadas sobre a série completa; proibidas como variáveis |
| 30/10/2026 | I24 | Catálogo de modelos em `src/analise/catalogo_modelos.py`; `dim_modelo.nivel` distingue produto de categoria/cor/tecido | Fonte única para o DW e para as Fases 5–6 (C3) |
| 30/10/2026 | I25 | `tem_serie_gt` e `qualidade_gt` preenchidos só na Fase 4 | A Fase 2 não carrega dados do Google Trends (só o cabeçalho é lido nos testes) |
| 30/10/2026 | I26 | Todo o SQL usa nomes qualificados (`esquema.tabela`) | O utilizador `dw` tem o esquema `dw` no `search_path` por omissão |
| 30/10/2026 | I27 | Saldos em Itália aproximados: inverno 5/jan–28/fev; verão 1.º sábado de julho–31/ago | Calendário conhecido antecipadamente; aproximação documentada |
| 31/10/2026 | I28 | Numeração dos ficheiros SQL do DW: 06 factos internos, 07 Google Trends, 08 factos analíticos, 09 `ml`, 10 vistas | O plano reservava o 06 para os factos analíticos (Fase 5); a ordem dos ficheiros passa a seguir a ordem das fases. Aprovado pelo grupo |
| 31/10/2026 | I29 | Quarentena com identidade estável `(regra, fonte, chave_origem)` (índice único) e histórico em `ctl.quarentena_detecao` (uma linha por problema × execução) | Evita repetir os mesmos problemas em cada execução (os 222 Q07 multiplicavam-se), mantendo a rastreabilidade e o histórico das validações. Q05 e Q06 guardam um registo por cliente / por semana, com o detalhe de cada deteção. Os registos repetidos da Fase 2 foram consolidados na migração (444 → 222 problemas, 444 deteções). Aprovado pelo grupo |
| 31/10/2026 | I30 | Watermark = maior data de negócio já carregada (pode ser `NULL`) + data de referência da última carga; janela `]watermark, ref[`; a referência nunca recua | Com a regra de disponibilidade e a referência monótona, a janela não perde nem repete linhas (testado com uma carga inicial e 18 incrementais); `NULL` cobre fontes ainda sem dados na carga inicial |
| 31/10/2026 | I31 | `raw` guarda só os incrementos extraídos; os dados estáticos (produtos, lojas, marcos, preço do par) só ganham uma linha quando são novos ou mudam | Evita duplicar dados mestre em cada execução, sem perder versões. As cópias por execução da Fase 2 ficam como histórico (nada é apagado). Aprovado pelo grupo |
| 31/10/2026 | I32 | Uma transação por fonte (`raw` + `stg` + facto + quarentena + watermark); `--modo inicial\|incremental` validado antes de escrever; bloqueio por fonte (`pg_advisory_xact_lock`) | Atomicidade por fonte (PL04): se algo falhar, a fonte fica exatamente como estava e o lote repete-se. Modo errado é recusado sem alterar nada |
| 31/10/2026 | I33 | `ctl.script_sql` regista os ficheiros SQL aplicados; `criar_dw --atualizar` aplica só os novos | Permite acrescentar uma fase a um DW existente sem o recriar (o DW da Fase 2 é atualizado, não apagado) |
| 31/10/2026 | I34 | Cargas grandes retiram as FK e os índices secundários e recriam-nos no fim, na mesma transação | Mesmo padrão da Fase 1 (I9): a carga inicial passou de ~4,5 min para ~1 min 40 s; a integridade é validada de uma vez e uma falha anula tudo |
| 31/10/2026 | I35 | Medidas com nomes distintos: `unidades_fidelizadas` (talões) e `unidades_reportadas` / `unidades_reportadas_validas` (relatório); sem medida genérica `unidades` nem vistas que as combinem | Os talões e o relatório sobrepõem-se (~84%) e nunca se somam |
| 31/10/2026 | I36 | Factos guardam `execucao_id` (linhagem); uma linha só é reescrita quando algum valor muda | Reexecutar não altera nada, nem a linhagem (idempotência testada) |
| 31/10/2026 | I37 | Clientes anómalos (Q05): lista fechada 170903, 171118, 171119 | Identificados na análise exploratória (55 909 linhas em 4–6 dias cada); lista explícita e testada em vez de um limiar que dependeria de dados futuros |
| 31/10/2026 | I38 | Marcador de testes `completo` para a equivalência e a reconciliação com todo o histórico | Carregam ~3,2 M talões duas vezes (vários minutos); o conjunto rápido mantém uma equivalência num período curto. Aprovado pelo grupo |
| 31/10/2026 | I39 | Na extração, as colunas `double precision` são lidas como texto e convertidas com `astype("float64")` | Conversão exata em qualquer versão do pandas; `float_precision="round_trip"` está descontinuado na versão do grupo (77 avisos). Verificado valor a valor |
| 31/10/2026 | I40 | O Google Trends é lido diretamente do CSV original; o SHA-256 é calculado sobre os mesmos bytes que são lidos e tem de coincidir com o manifesto | Fonte externa sem passar pela origem (D2); a carga é recusada se o ficheiro tiver sido alterado (D5); testado com uma cópia alterada |
| 31/10/2026 | I41 | Cópia datada em `data/landing/gtrends/vis2_gtrends_data_<AAAAMMDD>_<sha16>.csv`, uma por conteúdo; registo em `ctl.ficheiro_externo` | Zona de aterragem rastreável sem duplicar o mesmo ficheiro em cada execução (como I31) |
| 31/10/2026 | I42 | Cada data do Google Trends é a segunda-feira de início da semana; disponível quando `semana + 7 ≤ referência`; watermark `gtrends.vis2_gtrends_data` | Mesma regra das fontes semanais internas (D6/C1); as datas do ficheiro são todas segundas-feiras |
| 31/10/2026 | I43 | −1, vazio ou fora de [0, 100] → `indice_interesse` NULL com `valor_em_falta` (Q09, um registo por termo); o 0 mantém-se | Distingue ausência de dado de interesse residual; Q09 alargada (0 casos além dos −1) |
| 31/10/2026 | I44 | `qualidade_gt` com as semanas já carregadas, recalculada só quando chegam semanas novas; esparsa = mais de 50% de zeros (catálogo Q10) → 6 termos | A proposta referia 8, que corresponde a ≥ 40% (acrescenta `scuba crepe` e `medium cardigan`); mantém-se a regra aprovada. Só descritiva (C1) |
| 31/10/2026 | I45 | `raw.gtrends_interesse` em formato longo, com o valor tal como no CSV (−1 preservado) e o SHA-256 do ficheiro | A passagem largo → longo é estrutural (como na Fase 1) e não altera valores; reconciliação valor a valor testada |
| 31/10/2026 | I46 | Etapa `google_trends` separada, sem correr `dimensoes`; recusa se `dim_atributo` não tiver termos | `dim_atributo` não depende da data de referência; a fonte externa é independente das internas |
| 31/10/2026 | I47 | Índice único em `dim_atributo.termo_pesquisa` | Garante a correspondência 1:1 termo ↔ atributo usada pela carga |
| 31/10/2026 | I48 | `indice_interesse` em `double precision` | 350 valores com uma casa decimal (`trapeze dress`, `shirt dress`); guarda o valor exato do CSV |
| 31/10/2026 | I49 | Fase 5 em `08_factos_analiticos.sql` (`fact_tendencia_atributo`, `fact_previsao`) e `09_ml.sql` (painel, variáveis D+14, avaliação, sensibilidade); orquestrador `src/main_analise.py` com etapas `tendencias`, `deteccao`, `sensibilidade` | Numeração I28; separação entre factos publicados (`dw`) e tabelas regeneráveis (`ml`), como no plano |
| 31/10/2026 | I50 | Indicadores: intensidade só com ≥ 30 pares ativos; crescimento homólogo = diferença de log(i + 0,05); momentum e aceleração dos talões como no teste 2b; *z*-score robusto (mediana/MAD das 52 semanas anteriores, mínimo 26) e alerta com \|z\| ≥ 3 | Definições da análise exploratória e da proposta §7.B; cada linha só usa dados até ao fim da sua semana (testado com dados reais); valida a quebra de março de 2020 |
| 31/10/2026 | I51 | Par ativo mantém-se: 12 semanas a partir da 1.ª reposição + 7 dias. **É uma aproximação** (só denominador das intensidades; C2) | Definida a priori na análise exploratória (definição B) a partir do processo: o par só pode vender depois de abastecido e a janela de 12 semanas é a mesma do relatório de vendas. A sensibilidade (0/7/14 dias × 8/12/16 semanas: correlação com a base ≥ 0,84; cobertura 70%) mostra robustez; não foi usada para escolher a regra. Revista e confirmada pelo grupo a 31/10/2026 |
| 31/10/2026 | I52 | Data de lançamento mantém-se em 1.ª reposição + 7 dias, como **aproximação operacional** | Justificação pelo processo e pela disponibilidade da informação, não pelo desempenho: (1) a reposição semanal só é conhecida quando a sua semana termina, por isso a 1.ª data em que o lançamento é observável é a segunda-feira seguinte = 1.ª reposição + 7; (2) é a mesma regra do início do par ativo (I51), o que dá uma definição única de "início de vida"; (3) foi fixada antes da Fase 5 (C2/I22, inferida ao nível do par na análise exploratória). Alternativa testada: + 0 dias (sensibilidade na Fase 5, sobre os mesmos cortes de 2019 — NÃO é validação independente e não foi usada para decidir). Também comparada na Fase 2 com o `release_date` (+0 coincide mais vezes ao nível do produto). Revista e confirmada pelo grupo a 31/10/2026 |
| 31/10/2026 | I53 | Modelos por produto sem preço, `release_date` nem pertença ao relatório; universo = todos os produtos com lançamento | C1 (dependem da seleção de `sales.csv`); diferença assumida face ao teste exploratório 2a (M0 piora: WAPE 0,449 → 0,482) |
| 31/10/2026 | I54 | Variáveis do Google Trends só com semanas terminadas antes da origem | Corrige uma fuga de até 6 dias do script exploratório (semanas iniciadas antes da origem) |
| 31/10/2026 | I55 | Alerta `aceleracao_forte` = previsão ≥ percentil 90 das previsões do treino; `percentil_previsto` face ao treino | Limiar conhecido na origem (não depende dos outros produtos da coorte) |
| 31/10/2026 | I56 | Métricas da deteção em `ml.avaliacao_deteccao` (variante oficial e lançamento + 0); a vista `vw_avaliacao_modelo` fica para a Fase 6 | O plano prevê a vista sobre `fact_previsao` na Fase 6; a Fase 5 precisa de registar a revalidação |
| 31/10/2026 | I57 | A análise só corre se as 4 fontes estiverem carregadas até à data de referência; a referência não recua (watermark `analise.<etapa>`); o painel é reconstruído com PK/FK/índice recriados no fim | Mesmo controlo das cargas; idempotência testada; reconstrução 96 s → 40 s |
| 31/10/2026 | I58 | O DW principal fica a 2020-02-24; a deteção da anomalia de março de 2020 (COVID-19) fica documentada como **experiência separada** numa base temporária (teste `completo`) | Março de 2020 está fora do período de análise e não entra na base principal nesta fase. Decisão do grupo a 31/10/2026 |
| 31/10/2026 | I59 | Fase 6 sem tabelas novas no `dw`: previsões por atributo em `dw.fact_previsao` (`produto_key = −2`, `medida = 'log_intensidade'`); métricas na vista `dw.vw_avaliacao_modelo` (`10_vistas.sql`); só `ml.comparacao_atributo` guarda os IC por bootstrap | Reaproveita o facto e o catálogo `dim_modelo` (C3); o bootstrap não se calcula em SQL. A vista é verificada contra o Python |
| 31/10/2026 | I60 | Alvo por atributo = log(intensidade + 0,05) da semana-alvo; origem à segunda-feira; última semana observada = *t* − 7; alvo = semana que começa em *t* + 7*h*, *h* ∈ {1, 4, 8} | Mesma convenção e escala da análise exploratória (testes 2b/4), definida antes da Fase 6 |
| 31/10/2026 | I61 | Termos avaliados: cobertura > 50% e GT disponível **só com semanas anteriores a 2019** (22 categorias, 10 cores, 23 tecidos); os mesmos para todos os modelos | A regra exploratória usava todo o período (informação futura). Alterada por regra, não por resultado |
| 31/10/2026 | I62 | Regressões: OLS sobre y − B0 com constante e sinais padronizados por termo (desvio-padrão anterior a 2019); janela expansiva, reajuste mensal só com alvos terminados no corte; sinal em falta = 0, exceto GT (sem GT na origem, sem previsão) | Simples e auditável; não imputa um índice inexistente depois de 2019-12-16 |
| 31/10/2026 | I63 | ETS: Holt-Winters aditivo, sazonalidade 52, sem tendência, inicialização `estimated`, reajustado em cada origem; só com ≥ 104 semanas contíguas | **Escolhido depois de comparar com a inicialização `heuristic` nos dados de 2019 (não é validação independente).** As duas variantes são piores do que o B0 a 4 e 8 semanas, por isso a conclusão não depende da escolha |
| 31/10/2026 | I64 | Avaliação emparelhada com o sazonal ingénuo nas mesmas linhas, com IC 95% por bootstrap em blocos de 4 semanas de origens (400 réplicas, semente 7); MASE com a escala do sazonal ingénuo das semanas anteriores à origem; WAPE e viés na escala da intensidade | O ETS e o GT só cobrem parte das linhas: comparar MAE de amostras diferentes enganaria |
| 31/10/2026 | I65 | Resultados reportados em dois períodos: origens de 2019 (as da análise exploratória, **não independentes**) e 2019-12-23 a 2020-02 (fora da análise exploratória, amostra pequena) | Separa o que confirma a análise exploratória do que é avaliação nova. Os sinais, a janela D+14 e o conjunto de modelos foram escolhidos com as origens de 2019 |
| 31/10/2026 | I66 | O sinal exploratório "S1 vendas semanais" não foi implementado | Usa o relatório de vendas (seleção dependente do futuro, C1; não misturar fontes) |
| 31/10/2026 | I67 | Metabase v0.58.38 (imagem fixa) no Docker Compose; metadados na base `metabase_app` do servidor do DW | Usa os dois PostgreSQL existentes (sem serviço novo); a versão fixa torna a configuração por API reprodutível |
| 31/10/2026 | I68 | Papel `metabase_leitura`: só `SELECT` em 14 objetos do esquema `dw` (dimensões sem lojas, factos analíticos, vistas); leitura por omissão; sem acesso a `raw`, `stg`, `ml`, `ctl`, `fact_compra`, `fact_relatorio_vendas`, `fact_reposicao`, `dim_loja` | Menor privilégio: o Metabase não lê linhas de talão nem dados técnicos; recusas testadas |
| 31/10/2026 | I69 | 6 vistas em `11_vistas_bi.sql` (talões e relatório semanais **em vistas separadas**, comparação de modelos com validade, qualidade agregada); nenhuma tabela nova | Dão ao Metabase só o necessário, já agregado; reaproveitam os factos e `vw_avaliacao_modelo` |
| 31/10/2026 | I70 | Dashboards como código: SQL em `database/queries/` + especificação em `src/metabase/dashboards.py` + `src/metabase/provisionar.py` (API REST, idempotente) | Reprodutíveis num ambiente novo e testáveis fora do Metabase (falha da NextByte a não repetir) |
| 31/10/2026 | I71 | Um dashboard por requisito RSD1–RSD6; avisos fixos em texto (Google Trends descritivo, validade de 2019, níveis não comparáveis, limitações) | Estrutura da NextByte; as distinções pedidas ficam visíveis e são testadas |
| 31/10/2026 | I72 | Momentum: mantém-se a definição da análise exploratória (numerador = talões de **todos** os pares do atributo; denominador = pares ativos) e regista-se como **limitação metodológica** | Auditoria da Fase 8 (B1): a descrição "por par ativo" era imprecisa. Os cálculos foram verificados e não se alteram para não mudar resultados já validados |
| 31/10/2026 | I73 | Dashboard 2 separa a precisão dos alertas operacionais (limiar do treino, 37,5%) da precisão top-10% de ordenação (0,53), com a % sinalizada e a cobertura | Auditoria da Fase 8 (M1, M3): são métricas diferentes, sobre conjuntos diferentes |
| 31/10/2026 | I74 | Metabase sem partilha pública; grupos que não são de administradores só veem dashboards (sem SQL nativo, sem descargas); portas publicadas só em `127.0.0.1` | Auditoria da Fase 8 (M2, B2, B3): menor privilégio também na aplicação |
| 31/10/2026 | I75 | Carga inicial **retomável**: se uma carga inicial de `factos_internos` falhar depois de algumas fontes terem terminado, repetir `--modo inicial` à **mesma** data de referência ignora as fontes já concluídas e carrega as restantes. Continua recusada: uma 2.ª carga inicial com a etapa concluída, uma fonte com dados no facto sem watermark e uma fonte já carregada com outra data de referência | Encontrado na revisão do Capítulo 6: a validação do modo exigia as 3 fontes no mesmo estado e uma carga inicial interrompida ficava sem recuperação (`inicial` e `incremental` recusados). Alteração mínima em `verificar_modo` e no ciclo das fontes; transação por fonte e watermarks inalterados; 3 testes novos |
