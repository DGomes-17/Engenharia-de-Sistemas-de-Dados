# Fase 8 — Auditoria técnica global (1.ª etapa)

**Data:** 31/10/2026 · **Âmbito:** CSV, `visuelle_origem`, `visuelle_dw`, ETL, indicadores, modelos, métricas, dashboards, Metabase e requisitos do enunciado.
**Estado:** concluída e **aprovada pelo grupo** (31/10/2026). Nenhum dado, modelo ou estrutura foi alterado. As correções aprovadas estão em §7.

## 0. Como foi feita

A auditoria verificou o sistema real, não os resumos das fases:

- **CSV originais:** SHA-256 calculado no computador do grupo e no ambiente de desenvolvimento.
- **Bases de desenvolvimento** (origem e DW): construídas com o mesmo código e os mesmos CSV. Foram reconciliadas de forma **independente**: os scripts recalculam tudo a partir dos CSV ou dos factos de base, sem usar o código das fases.
- **DW do computador do grupo:** consultado através do Metabase, com o utilizador só de leitura. Compararam-se "impressões digitais" (contagens e somas) com o DW de desenvolvimento.
- **Metabase do grupo:** inspecionado pela API (utilizadores, grupos, permissões, partilha pública).
- **Código:** revisto nos pontos críticos (painel, indicadores, variáveis D+14, modelos, avaliação, vistas).

Os scripts de evidência estão em `docs/auditoria/a1–a6_*.py`. São só de leitura e qualquer pessoa os pode correr de novo.

## 1. Resultado global

**Não foi encontrado nenhum erro de dados nem de cálculo.**

| Verificação | Resultado |
|---|---|
| CSV → origem | reconciliação completa |
| Origem → DW | reconciliação linha a linha |
| Indicadores | recalculados de forma independente, com diferença 0 |
| Métricas de previsão e de deteção | recalculadas, com diferença ≤ 10⁻¹⁵ |
| Anti-fuga | confirmado no código e nos dados |
| Dashboards | iguais ao DW |
| DW do grupo | igual ao de desenvolvimento (só o ETS difere na 3.ª casa decimal, como documentado) |

Os problemas encontrados são de **interpretação, documentação e configuração**. Nenhum obriga a refazer dados ou modelos (§4).

## 2. O que foi verificado e com que evidência

### 2.1 Integridade dos CSV e correspondência com `visuelle_origem` (`a1_csv_origem.py`)

| Verificação | CSV | Origem | |
|---|---|---|---|
| SHA-256 dos 5 CSV = manifesto (computador do grupo e desenvolvimento) | 5/5 | — | ✅ |
| Talões: linhas / unidades / clientes / produtos / lojas | 3 184 162 / 3 232 399 / 665 285 / 5 577 / 129 | iguais | ✅ |
| Talões por produto × loja × dia (soma e nº de linhas) | — | **0 diferenças** | ✅ |
| Relatório: pares / linhas (formato longo) / unidades por semana do ciclo / negativos | 106 850 / 1 282 200 / 12 somas / 3 386 | iguais | ✅ |
| `release_date`, `restock`, preço → `data_lancamento`, `total_reposto_reportado`, `preco_normalizado` | 106 850 | 106 850 iguais (preço: dif. 0) | ✅ |
| Descontos: linhas / não nulos / soma | 1 282 200 / 1 282 199 / 129 113,81 | iguais | ✅ |
| Reposições: linhas / unidades / pares / chave repetida | 949 766 / 4 943 230 / 379 562 / 1 | iguais | ✅ |
| `semana_inicio` = segunda-feira ISO (reposições); = lançamento + 7k (relatório) | — | 0 exceções | ✅ |
| Produtos (união dos ficheiros) / com atributos / atributos iguais ao CSV | 5 577 / 5 355 / 5 355 | iguais | ✅ |
| Lojas / clientes / Google Trends 220 × 96 | 129 / 665 285 / ✓ | iguais | ✅ |
| `origem.importacao` regista o SHA-256 e o nº de linhas de cada ficheiro | — | 4 ficheiros | ✅ |

### 2.2 Organização das duas bases

| Base | Verificação | Resultado |
|---|---|---|
| `visuelle_origem` | 9 tabelas; todas com PK; 9 FK, **todas validadas**; `CHECK` nas semanas do ciclo e ISO | ✅ |
| `visuelle_dw` | 39 tabelas e 7 vistas em 5 esquemas (`raw` 9, `stg` 6, `dw` 5 dim + 6 factos + 7 vistas, `ml` 5, `ctl` 8); todas as tabelas com PK; **0 FK por validar** | ✅ |
| `visuelle_dw` | `CHECK` de coerência nos factos (ex.: `unidades_reportadas_validas = greatest(unidades, 0)`, `chave_duplicada = (n_linhas > 1)`, `(produto_key = −2) <> (atributo_key = −2)`) | ✅ |
| Separação | origem e DW em servidores diferentes, sem `dblink`/`postgres_fdw` | ✅ |

**Observação (sem impacto):** `raw` guarda uma cópia de cada incremento extraído (cerca de 680 MB). É uma decisão de projeto (I31), que serve a linhagem e a reprocessabilidade.

### 2.3 Origem → DW (`a2_origem_dw.py`, `a3_linha_a_linha.py`; referência 2020-02-24)

| Fonte | Origem (< ref) | DW | Diferença explicada |
|---|---|---|---|
| Talões: linhas / unidades | 3 150 685 / 3 198 408 | 3 150 684 / 3 198 407 | 1 duplicado exato rejeitado (Q03, `linha_id` 2502313) |
| Talões **linha a linha** (por `linha_id`: produto, loja, cliente, data/hora, unidades, `data_key`) | — | **0 diferenças**; 0 linhas só no DW | ✅ |
| Talões: clientes anómalos (Q05) / cliente 0 | — | 3 clientes, 55 909 linhas / 1 linha | sinalizados, não apagados ✅ |
| Relatório: linhas / unidades / válidas / negativos | 1 280 416 / 1 598 651 / 1 602 091 / 3 381 | iguais | ✅ (Q01 = 3 381) |
| Descontos em falta | 1 | 1 | ✅ (Q02) |
| Reposições: linhas de origem / chaves / unidades | 939 679 / 939 678 / 4 906 496 | iguais | chave repetida somada (Q04) ✅ |
| Produtos / lojas | 5 577 / 129 | 5 577 / 129 | 222 sem atributos (Q07) ✅ |
| Google Trends | 21 120 células | 21 120 (660 nulos = −1; 1 243 zeros) | ✅ (Q09 = 3, Q10 = 6) |

**Não há perdas nem duplicações por explicar.**

### 2.4 ETL, qualidade, quarentena, watermarks e incrementalidade

| Aspeto | Evidência | Resultado |
|---|---|---|
| Quarentena | 8 regras com problemas (Q01 3 381, Q02 1, Q03 1, Q04 1, Q05 3, Q07 222, Q09 3, Q10 6); identidade estável; histórico em `quarentena_detecao` | ✅ |
| Watermarks | 4 fontes e 4 etapas de análise a 2020-02-24; últimas datas de negócio coerentes (talões 2020-02-23 21:15; semanais 2020-02-17; GT 2019-12-16) | ✅ |
| Nada posterior à referência | 0 talões ≥ ref; 0 semanas com `semana + 7 > ref` | ✅ |
| Incremental = carga única | testes `completo` (Fase 3: equivalência, reconciliação total até 2022, nenhum passo incremental carrega o futuro) — 5/5 a 31/10/2026 | ✅ |
| Execuções no DW do grupo | 0 falhas em todas as etapas (ETL e análise) | ✅ |
| Idempotência e recusas | testes de cada fase (reexecução = 0 linhas alteradas; referência a recuar recusada) | ✅ |

### 2.5 Indicadores de tendência (`a4_indicadores.py`)

Os indicadores foram **recalculados por SQL independente**, diretamente de `fact_compra` e `fact_reposicao`, sem usar `ml.painel_par_semana` nem `src/analise`.

| Indicador | Linhas comparadas | Diferença |
|---|---|---|
| Pares ativos e unidades dos pares ativos | 11 666 (todas com pares) | **0** |
| Intensidade, crescimento homólogo, *z*-score robusto | 13 685 | **0** (nulos iguais) |
| Alertas (77 subidas, 115 quedas) | 13 685 | **0** |
| Momentum 14 dias | amostra de 1 250 linhas | **0** |

### 2.6 Prevenção de fuga de informação

| Componente | Regra | Evidência |
|---|---|---|
| Painel / par ativo | janela começa na 1.ª reposição + 7 dias: a semana *s* só depende de reposições anteriores a *s* | código + teste anti-fuga com dados reais (Fase 5) |
| Indicadores | linha da semana *s* usa talões < *s* + 7 | teste de perturbação com dados reais |
| Variáveis D+14 | `data_max_informacao < origem` (`CHECK`); sem preço, `release_date`, descontos nem pertença ao relatório | `CHECK` + teste |
| Modelos por produto | treino = alvo terminado antes do corte; codificação e limiar só do treino | código + teste |
| Previsão por atributo | sinais da semana *t* − 7; B0 = y[*t* + *h* − 52] (verificado: a semana −52 é sempre anterior à origem); regressões com corte = 1.ª origem do mês e alvos < corte; seleção de termos e padronização só antes de 2019 | `a6_metricas.py` + testes de perturbação |

**Conclusão:** não há fuga de informação nos dados nem nos modelos.

Ficam as fragilidades **metodológicas** já declaradas: as escolhas feitas com o período de teste (§2.7).

### 2.7 Métricas de previsão e de avaliação (`a6_metricas.py`)

| Métrica | Verificação | Diferença |
|---|---|---|
| Produto: WAPE e Spearman por corte | recalculados com scipy a partir de `fact_previsao` | 0 (20 cortes × modelo) |
| Atributo: MAE, ganho vs B0, nº de linhas | recalculados em pandas a partir de `fact_previsao` | ≤ 4,4 × 10⁻¹⁶ (126 comparações) |
| IC bootstrap (momentum, categoria, h = 1) | 2 000 réplicas, outra semente | [0,071; 0,167] vs [0,065; 0,171] no DW (variação de Monte Carlo) |
| Vista `vw_avaliacao_modelo` | = Python (teste da Fase 6) | 10⁻⁹ |

**Limitações da validação temporal** (todas já documentadas; não são erros de cálculo):

1. **2019 não é validação independente.** Os sinais, o B0, o conjunto de modelos, a janela D+14 e a inicialização do ETS foram escolhidos com as mesmas origens.
2. **O período 2019-12-23 a 2020-02 tem poucos dados:** 8, 5 e 1 origens, em 2, 2 e 1 blocos de bootstrap. Os IC desse período não têm significado. O momentum é aí pior do que o B0.
3. **A deteção por produto tem só 4 cortes trimestrais** e não tem IC.

### 2.8 Os 53% (Fase 5) e os 37,5% (dashboard de alertas) — `a5_top10_vs_alertas.py`

**Não há contradição: são duas métricas diferentes, calculadas sobre conjuntos diferentes.**

| | **Precisão top-10% (Fase 5): 0,530** | **"Alertas no top-10% real" (dashboard 2): 37,5%** |
|---|---|---|
| Pergunta | Dos 10% de produtos **com maior previsão na coorte**, quantos ficaram nos 10% com mais vendas reais? | Dos produtos **com alerta operacional**, quantos ficaram nos 10% com mais vendas reais? |
| Conjunto marcado | top-10% das **previsões de teste** de cada corte (54 + 53 + 49 + 34 = 190 produtos) | previsão ≥ **percentil 90 das previsões do treino** (83 + 146 + 54 + 50 = **333** com valor real; 334 no total) |
| Limiar conhecido no momento? | **Não**: precisa das previsões de toda a coorte (métrica de ordenação, *ex post*) | **Sim** (C1): é o alerta que se pode emitir aos 14 dias |
| Agregação | média dos 4 cortes | proporção global dos 333 alertas (média dos cortes: 39,9%) |
| Por corte (M2) | 0,444 / 0,642 / 0,592 / 0,441 | 0,386 / 0,315 / 0,574 / 0,320 |

**Porque é que os alertas acertam menos:**
- O limiar vem do treino e as coortes de teste vendem mais do que o histórico, por isso o alerta marca **11% a 28%** dos produtos de cada corte em vez de 10% (28% no 2.º trimestre de 2019).
- Mais produtos marcados descem a precisão, mas sobem a cobertura: os alertas apanham **65% dos produtos que ficaram no top-10% real** (recall médio: 0,59 / 0,87 / 0,63 / 0,47).
- Ao acaso, a precisão seria de 10%. As duas métricas são, portanto, bem superiores ao acaso, mas respondem a perguntas diferentes.

**Como devem ser apresentadas:**
- **0,53** é uma métrica de **ordenação** (avaliação do modelo).
- **37,5%** é a **precisão do alerta operacional**. Deve aparecer junto da % de produtos marcados e da cobertura (recall).

### 2.9 Dashboards vs DW

| Verificação | Evidência | Resultado |
|---|---|---|
| 40 consultas = DW | testes da Fase 7 (consistência: alertas, produtos, métricas, avaliação, talões, relatório, quarentena) | ✅ |
| DW do grupo = DW de desenvolvimento | impressões digitais via Metabase: `fact_tendencia_atributo` (13 685; 77/115; Σ intensidade 4 655,180359); `fact_previsao` produto (9 435; Σ previsto 2 824 110,0236; 1 993 alertas); GT (21 120; 20 460; Σ 1 050 882,6); talões 3 098 314 por tipo; relatório 1 602 091; quarentena por regra; watermarks | **iguais**; só as somas do nível atributo diferem em ≤ 0,35 (ETS entre plataformas, documentado na Fase 6) |
| Execução no Metabase | 40/40 cartões com dados (`provisionar`, 16:59); suite de testes terminada às 17:04 sem falhas registadas (`.pytest_cache`) | ✅ |
| Apresentação | formato português, títulos, percentil em %, alertas legíveis | ✅ (com 1 exceção cosmética, §3) |

### 2.10 Segurança do Metabase

| Verificação | Resultado |
|---|---|
| Papel `metabase_leitura` | `SELECT` só em 14 objetos; sem escrita; sem `ctl`/`raw`/`ml`/`fact_compra`. No DW do grupo, `SELECT … FROM dw.fact_compra` pelo Metabase dá *permission denied* | ✅ |
| Ligação | uma só base (sem exemplo), filtro de esquema `dw`, recolha anónima desligada, incorporação (*embedding*) desligada | ✅ |
| Utilizadores | 1 administrador | ✅ |
| Partilha pública | **ativa** (predefinição do Metabase), sem nenhum link público criado | ⚠️ (§3, M2) |
| Grupo "All Users" | SQL nativo e descarga completa | ⚠️ (§3, B2) |
| Credenciais por omissão (`.env.example`) e portas em `0.0.0.0` | aceitável em desenvolvimento local | ⚠️ (§3, B3) |

## 3. Problemas encontrados, por gravidade

Nenhum problema é **crítico** (dados errados, fuga de informação ou cálculo incorreto).

| ID | Gravidade | Problema | Impacto | Correção proposta |
|---|---|---|---|---|
| M1 | **Média** | O dashboard 2 mostra "Alertas que ficaram no top-10% real: 37,5" ao lado de "Precisão top-10%: 0,53", sem explicar que são métricas diferentes (§2.8) | leitura errada da qualidade do modelo, no relatório ou na apresentação | **só apresentação:** renomear para "Precisão dos alertas (limiar do treino)"; acrescentar "% de produtos marcados" e "cobertura do top-10% real"; explicar no texto. Modelo e dados ficam iguais |
| M2 | **Média** | Partilha pública ativa no Metabase | um utilizador poderia criar links públicos sem autenticação | `provisionar`: `enable-public-sharing = false` |
| M3 | **Média** | O texto do dashboard 2 diz "Modelo recomendado: M2" sem lembrar que a avaliação por produto (cortes de 2019, janela D+14) não é independente | sobrevaloriza o resultado | acrescentar a ressalva de validade, como no dashboard 4 |
| B1 | Baixa | A documentação da Fase 5 diz "momentum = talões dos últimos 14 dias **por par ativo**". O numerador usa os talões de **todos** os pares do atributo e o denominador os pares ativos, como no teste exploratório 2b | descrição imprecisa (não é erro de cálculo: a definição é a da análise exploratória, verificada) | corrigir a frase em `fase5_analise.md`, no docstring e no texto do dashboard 1 |
| B2 | Baixa | O grupo "All Users" do Metabase tem SQL nativo e descarga | hoje só existe o administrador; um utilizador novo poderia escrever SQL (limitado aos 14 objetos e só de leitura) | `provisionar`: "All Users" só vê os dashboards; SQL só para administradores |
| B3 | Baixa | Credenciais por omissão (`dw/dw`, administrador do Metabase) e portas 5433, 5434 e 3000 abertas em `0.0.0.0` | aceitável num portátil; não em produção | documentar como limitação. Opcional: publicar só em `127.0.0.1` no compose |
| B4 | Baixa | Os gráficos de barras horizontais ainda agrupam categorias em "Outros (n)" (a chave usada não teve efeito na v0.58) | cosmético | `graph.max_categories` alto, ou gráfico de colunas |
| B5 | Baixa | O README diz que `modelos/` guarda "modelos treinados", mas a pasta está vazia: os modelos são retreinados (são determinísticos, `random_state = 0`) | documentação | corrigir o README (ou guardar os modelos, que não é necessário) |
| B6 | Baixa | `proposta_tecnica.md` está desatualizada: 10 factos, `dim_semana`, preço como variável | risco de o relatório copiar um desenho que não foi implementado (a lição da NextByte) | aviso no topo do ficheiro: "substituído por `plano_implementacao.md` e `decisoes.md`" |
| B7 | Baixa | `vw_qualidade_quarentena.por_resolver` não é usada (o ETL não marca problemas como resolvidos) | nenhum | manter, ou retirar a coluna |
| I1 | Info | ETS: diferença na 3.ª casa decimal entre Windows e Linux | já documentado | nenhuma |
| I2 | Info | Só dados estruturados: não há fonte semi- nem não estruturada | o enunciado só exige "pelo menos uma fonte adicional de natureza distinta", e o Google Trends cumpre-o. Já declarado como lacuna (contexto §5) | discutir na análise crítica |

## 4. O que está correto e pode ser mantido

- **Dados:** CSV intactos; origem = CSV; DW = origem (linha a linha nos talões); todas as diferenças explicadas pela quarentena.
- **Modelo do DW:** camadas `raw`/`stg`/`dw`/`ml`/`ctl`; 5 dimensões e 6 factos; PK, FK e `CHECK` validados; talões e relatório com medidas distintas e nunca somados.
- **ETL:** incremental simulado com watermarks; quarentena com identidade estável; idempotência e recusas testadas; equivalência incremental = carga única.
- **Indicadores:** intensidade, crescimento, momentum, aceleração e *z*-score corretos (recálculo independente com diferença 0).
- **Modelos:** sem fuga de informação; resultados reproduzíveis; métricas corretas (recálculo independente).
- **Avaliação:** comparação emparelhada com IC; resultados negativos e limitações declarados.
- **Dashboards e Metabase:** 6 dashboards = DW; utilizador só de leitura com recusas testadas; configuração reprodutível por código.

## 5. Correções realmente necessárias

Antes do relatório, nenhuma correção mexe em dados, modelos ou arquitetura:

1. **M1 + M3:** textos e cartões dos dashboards 2 e 4: precisão dos alertas vs precisão de ordenação, cobertura, % marcados e ressalva de validade. Só consultas e texto.
2. **M2 + B2:** desligar a partilha pública e restringir "All Users", no `provisionar` (configuração do Metabase).
3. **B1, B5, B6:** correções de texto (`fase5_analise.md`, README, aviso em `proposta_tecnica.md`).
4. **Opcionais:** B3 (portas em `127.0.0.1`), B4 (gráficos), B7 (coluna não usada).

As correções 1 e 2 implicam correr de novo `provisionar` e os testes da Fase 7 no computador do grupo.

## 6. Cumprimento do enunciado 2026/2027

| Requisito do enunciado | Implementação | Estado |
|---|---|---|
| Fontes heterogéneas: vendas históricas + ≥ 1 fonte de natureza distinta | talões, relatório, reposições e descontos (sistema operacional simulado) + Google Trends (fonte externa, CSV de fornecedor) | ✅ (só estruturados: I2) |
| Arquitetura em camadas | `raw`/`stg`/`dw`/`ml`/`ctl` + aterragem `data/landing` | ✅ |
| Ingestão, transformação, limpeza e preparação | ETL Python com incremental simulado, quarentena Q01–Q10, controlo de execuções | ✅ |
| Métricas de tendência: crescimento, aceleração, situações extraordinárias | crescimento homólogo, momentum, aceleração, *z*-score robusto (março de 2020 sinalizado à parte) | ✅ |
| Séries temporais e previsão de procura (produtos ou categorias) | por atributo a 1/4/8 semanas (B0, ETS, regressões, GT); por produto aos 14 dias (HistGradientBoosting) | ✅ |
| Avaliação com métricas apropriadas | MAE, MASE, WAPE, viés, Spearman, top-10%, IC por bootstrap, origem móvel | ✅ (validade limitada: §2.7) |
| Análise crítica: limitações, pressupostos, aplicação real | documentada por fase; **falta o capítulo do relatório** | ⏳ Fase 8 |
| Ponto 1 — definição, contexto, motivação, objetivos | proposta e contexto | ⏳ relatório |
| Ponto 2 — viabilidade e ganhos | — | ⏳ relatório |
| Ponto 3 — plano de execução e caracterização do sistema | plano por fases, arquitetura | ⏳ relatório (Gantt) |
| Ponto 4 — levantamento de requisitos e perfis × processos | RSD1–RSD6 e perfis (Fase 7); faltam RO/RC/RM e a matriz perfil × processo | ⏳ relatório |
| Ponto 5 — tipos de sistemas de dados | origem OLTP, DW dimensional, camada analítica | ⏳ relatório (diagramas existentes) |
| Ponto 6 — sistema de integração | ETL implementado e testado; faltam o BPMN de cada carga e os STM | ⏳ relatório |
| Ponto 7 — visualização e análise (ML) | Metabase + modelos | ✅ implementado · ⏳ relatório |
| Ponto 8 — construção, validação, documentação, justificação das ferramentas | código, testes por fase, esta auditoria | ✅ · ⏳ justificação no relatório |
| Ponto 9 — análise crítica e melhorias | — | ⏳ relatório |
| Áreas operacionais (recursos, serviços, informação, integração) | — | ⏳ relatório |
| Metodologia das aulas (PL01–PL04) | STM, validações, BPMN, watermark no destino, quarentena, lookup | ✅ código · ⏳ BPMN/STM no relatório |
| Relatório no modelo do docente | modelo ainda não disponível no projeto | ⏳ |
| Entrega a 20/12/2026 | — | ⏳ |

**Síntese:** o sistema (dados, ETL, DW, modelos, avaliação, dashboards) cumpre os requisitos técnicos do enunciado. O que falta é sobretudo do **relatório**:
- viabilidade, planeamento e requisitos RO/RC/RM;
- perfis × processos e áreas operacionais;
- BPMN e STM;
- justificação das ferramentas e análise crítica.

## 7. Correções aprovadas e aplicadas (31/10/2026)

| ID | Decisão do grupo | Aplicação |
|---|---|---|
| M1 | corrigir | Dashboard 2: "Precisão dos alertas operacionais" e "Precisão top-10% (ordenação)" com nomes e textos distintos; novos cartões "% sinalizados", "Cobertura do top-10% real" e tabela por corte (I73) |
| M3 | corrigir | Ressalva de validade de 2019 no texto do dashboard 2 |
| M2 | corrigir | `provisionar`: `enable-public-sharing = false` (I74) |
| B1 | corrigir a descrição, sem mudar cálculos | `fase5_analise.md`, docstring de `indicadores.py`, texto do dashboard 1 e consulta; limitação registada (I72) |
| B2 | corrigir | `provisionar`: grupos sem administração só veem (sem SQL nativo nem descargas; coleções só de leitura) (I74) |
| B3 | corrigir, se não prejudicar | portas publicadas só em `127.0.0.1` (I74) |
| B5 | corrigir | README: `modelos/` reservada; os modelos são treinados pelo pipeline |
| B6 | corrigir | aviso de documento substituído no topo de `proposta_tecnica.md` |
| B4 | não prioritário | mantido (cosmético) |
| B7 | manter | mantido |

**Correção posterior (31/10/2026, revisão do Capítulo 6).** A auditoria não cobriu a recuperação de uma carga inicial interrompida a meio. Reproduzido em bases temporárias: com uma falha na 2.ª fonte, `inicial` e `incremental` eram recusados e a etapa não podia ser concluída. Gravidade **média** (sem perda de dados nem efeito no DW principal, mas sem recuperação sem recriar o DW). Corrigido com a decisão I75 (carga inicial retomável à mesma data), com 3 testes novos.

**Verificação:** Computador do grupo (31/10/2026, ~17:35): `docker compose up -d` (portas só em 127.0.0.1; contentores recriados, volumes mantidos); `provisionar` → 6 dashboards e **43 cartões com dados**; `verificar_fase7` → **12/12** (partilha pública desativada; grupos sem administração sem SQL nativo nem descargas); `pytest tests/test_fase7_metabase.py` → **32 passed**. Dashboard 2 confirmado no browser: 1.887 avaliados, 334 alertas, 17,7% sinalizados, precisão dos alertas 37,5%, cobertura 65,8%, tabela por corte com a precisão de ordenação.
