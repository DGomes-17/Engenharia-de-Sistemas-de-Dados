# Fase 6 — Previsão da procura por atributo e avaliação dos modelos

**Estado:** implementada e **validada no computador do grupo** a 31/10/2026 (`verificar_fase6` 13/13; `verificar_fase5` 18/18; 166 passed, 7 deselected). **Concluída** (aprovada pelo grupo a 31/10/2026, com as limitações da avaliação mantidas; a revisão independente global será feita no fim do projeto).

## 1. Objetivo e regras

O plano aprovado (`plano_implementacao.md`, Fase 6) pede:

- previsões por **categoria, cor e tecido** a **1, 4 e 8 semanas**;
- modelos: **sazonal ingénuo** (puro e com constante), **ETS**, **regressão com momentum** e **variantes com Google Trends**;
- validação por **origem móvel** que respeite a disponibilidade dos dados;
- a vista `vw_avaliacao_modelo` com MAE, WAPE, MASE, viés, Spearman e top-10%.

Regras seguidas:

- **Só talões de clientes fidelizados.** O alvo é a intensidade de `dw.fact_tendencia_atributo` (unidades dos talões dos pares ativos ÷ pares ativos). O relatório de vendas não é lido. O sinal exploratório "S1 vendas semanais", calculado com o relatório, **não foi implementado** (C1 e não misturar fontes).
- **Anti-fuga (C1).** Cada previsão usa só semanas terminadas antes da origem. Está testado com dados reais (§9).
- **Sem estruturas redundantes.** As previsões vão para o facto existente `dw.fact_previsao`, ao nível atributo (`produto_key = −2`, `medida = 'log_intensidade'`). As métricas são uma **vista** sobre o facto. Só se criou uma tabela, `ml.comparacao_atributo`, para os intervalos de confiança por bootstrap, que o SQL não calcula.
- **Nada é assumido sobre o Google Trends.** As variantes com GT são avaliadas como as outras, na mesma amostra. O resultado é negativo (§6).

## 2. Ficheiros

| Ficheiro | Novo/alterado | Função |
|---|---|---|
| `database/dw/10_vistas.sql` | novo | `dw.vw_avaliacao_modelo` (nível produto e atributo) e `ml.comparacao_atributo` |
| `src/analise/previsao.py` | novo | séries, seleção de termos, origens, modelos (B0, regressões, ETS) |
| `src/analise/avaliacao.py` | novo | métricas, escala do MASE, comparação emparelhada e bootstrap |
| `src/main_analise.py` | alterado | etapa `previsao`; `todas` passa a incluí-la; recusa se `tendencias` não estiver à mesma referência |
| `src/bootstrap/criar_dw.py` | alterado | aplica `10_vistas.sql` |
| `src/utils/verificar_fase6.py` | novo | verificação só de leitura (13 verificações) e resumo dos resultados |
| `tests/test_fase6_previsao.py` | novo | 12 testes |
| `tests/test_fase2_dw.py`, `tests/test_fase3_factos.py`, `tests/test_fase5_analise.py`, `src/utils/verificar_fase5.py` | alterados | adaptações aos objetos novos (§10) |
| `docs/diagramas/modelo_dw_fase6.mmd` / `.png` | novo | diagrama da Fase 6 |

## 3. Execução e controlo

```powershell
python -m src.bootstrap.criar_dw --atualizar                                # aplica 10 (não apaga nada)
python -m src.main_analise --etapa previsao --data-referencia 2020-02-24   # cerca de 80 s
python -m src.utils.verificar_fase6                                         # só de leitura
```

O controlo segue o padrão da Fase 5:

- uma transação por execução, registada em `ctl.execucao`;
- watermark `analise.previsao`;
- recusa se as fontes não estiverem carregadas até à referência, se a referência recuar, ou se a etapa `tendencias` não tiver corrido com essa referência;
- reexecução idempotente: os modelos são determinísticos e só se reescrevem linhas que mudam (testado: 0 linhas alteradas);
- `ml.comparacao_atributo` é regenerada em cada execução.

## 4. Esquema de previsão e validação

### 4.1 Alvo e convenção temporal

| | |
|---|---|
| Alvo | `y = log(intensidade + 0,05)` da semana-alvo (a escala da análise exploratória, teste 2b/4) |
| Origem *t* | segunda-feira; a última semana observada começou em *t* − 7 |
| Alvo a *h* semanas | a semana que começa em *t* + 7*h* (*h* = 1, 4, 8). A semana em curso [*t*, *t* + 6] não é prevista: *h* = 1 é a semana seguinte, ou seja, a 2.ª depois da última observada (convenção da análise exploratória; verificada em `fact_previsao` a 31/10/2026: alvo sempre a 7*h* dias da origem) |
| Origens avaliadas | todas as segundas-feiras de 2019-01-07 até à última com alvo terminado antes de 2020-02-24 |
| Períodos reportados | **"2019"** (2019-01-07 a 2019-12-16, as origens da análise exploratória) e **"2019-12-23_a_2020-02"** (posteriores; não foram usadas na análise exploratória; amostra pequena) |

### 4.2 Amostra de termos (decidida antes de ver o teste)

Um termo entra se tiver intensidade em **mais de 50% das semanas anteriores a 2019** e série do Google Trends antes de 2019. Os termos são os mesmos para todos os modelos, para a comparação ser justa.

- **Categoria:** 22 termos.
- **Cor:** 10 termos.
- **Tecido:** 23 termos. Um deles, *plisse*, não tem nenhum par (y, y[−52]) em 2019, por isso só 22 têm previsões.

A análise exploratória aplicava a regra a **todo o período**, incluindo o de teste. Essa regra foi alterada para não usar informação futura (§7).

### 4.3 Modelos (`dw.dim_modelo`, níveis categoria/cor/tecido)

| Código | Modelo | Treino |
|---|---|---|
| `A_B0_PURO` | ŷ = y[*t* + *h* − 52] (sazonal ingénuo) | sem parâmetros |
| `A_B0_CONST` | B0 + constante | OLS de y − B0 |
| `A_MOMENTUM` | B0 + a + b·`momentum_14d` | OLS |
| `A_MOMENTUM_ACEL` | + c·`aceleracao_7d` | OLS |
| `A_GT` | B0 + a + b·`interesse_homologo_gt` | OLS |
| `A_MOMENTUM_GT` | momentum + GT | OLS |
| `A_ETS` | Holt-Winters aditivo, sazonalidade 52, sem tendência | sobre a própria série |

Detalhes:

- **Regressões:**
  - janela expansiva, reajustada no início de cada mês (o corte), **só com pares origem/alvo cujo alvo já terminou no corte**;
  - os sinais são os da linha da semana *t* − 7 em `fact_tendencia_atributo`, padronizados por termo com o desvio-padrão das origens anteriores a 2019;
  - um sinal em falta vale 0 (como na análise exploratória);
  - sem índice GT na origem (depois de 2019-12-16), os modelos com GT **não fazem previsão** (não se imputa).
- **ETS:**
  - só se aplica a um termo numa origem se as últimas ≥ 104 semanas observadas forem contíguas;
  - aplica-se a cerca de metade das linhas de categoria, a quase todas as de cor (≈96%) e a cerca de 30% das de tecido;
  - reajustado em cada origem (`corte = origem`), com inicialização `estimated` (predefinição do statsmodels).

### 4.4 Métricas

| Métrica | Definição | Onde |
|---|---|---|
| MAE | média \|ŷ − y\| na escala log | vista + `ml` |
| Ganho vs B0 | 1 − MAE / MAE do B0 puro **nas mesmas linhas** (comparação emparelhada); IC 95% por bootstrap em blocos de 4 semanas de origens (400 réplicas, semente 7) | `ml.comparacao_atributo` |
| MASE | média \|ŷ − y\| / escala; escala = média de \|y_s − y_s−52\| das semanas terminadas antes da origem (erro do sazonal ingénuo dentro da amostra) | vista + `ml` |
| WAPE | Σ\|ŷ − y\| / Σy, na escala da intensidade (exp(·) − 0,05, truncada em 0) | vista + `ml` |
| Viés | (Σŷ − Σy) / Σy, na mesma escala | vista + `ml` |
| sMAPE (D-09) | média de 2\|ŷ − y\| / (\|y\| + \|ŷ\|), entre 0 e 2, na escala da intensidade; um termo com y = ŷ = 0 vale 0 | vista + `ml` |
| RMSE (D-09) | √média((ŷ − y)²), na escala da intensidade; pesa mais os erros grandes; só se compara nas mesmas linhas | vista + `ml` |
| Spearman, top-10% | só nível produto (ordenação de produtos), média dos 4 cortes trimestrais; não se aplicam às séries por atributo | vista |

O sMAPE e o RMSE entraram a 2026-11-10 (decisão D-09, ADR-0011, `database/dw/14_metricas_smape_rmse.sql`), também no nível produto (em unidades). Não têm IC, como o MASE e a WAPE, e não usam sorteios: os IC do ganho não mudaram.

A vista `dw.vw_avaliacao_modelo` calcula tudo em SQL a partir de `fact_previsao`, separada por nível (C3). Um teste confirma que dá os mesmos valores que o Python: nível atributo igual a 10⁻⁹; nível produto igual a `ml.avaliacao_deteccao`.

**Leitura certa da vista:** o ETS e as variantes com GT só existem num subconjunto de linhas, por isso os MAE da vista não são diretamente comparáveis entre modelos. A comparação válida é a emparelhada, em `ml.comparacao_atributo`.

## 5. Resultados — origens de 2019 (n ≈ 890 categoria, 468 cor, 930 tecido; 50 origens)

### 5.1 Sazonal ingénuo puro (referência)

| Tipo | h | MAE (log) | MASE | WAPE | Viés |
|---|---|---|---|---|---|
| categoria | 1 / 4 / 8 | 0,424 / 0,420 / 0,426 | 0,90 / 0,90 / 0,92 | 0,455 / 0,448 / 0,448 | +0,13 / +0,11 / +0,10 |
| cor | 1 / 4 / 8 | 0,285 / 0,284 / 0,289 | 0,87 / 0,87 / 0,90 | 0,301 / 0,297 / 0,300 | +0,05 / +0,04 / +0,04 |
| tecido | 1 / 4 / 8 | 0,418 / 0,420 / 0,425 | 0,96 / 0,98 / 0,99 | 0,418 / 0,420 / 0,424 | +0,08 / +0,09 / +0,09 |

O viés positivo indica que a intensidade de 2019 foi, em média, mais baixa do que a de 2018 nas mesmas semanas.

### 5.2 Ganho de MAE face ao sazonal ingénuo puro (IC 95%)

**Categoria**

| Modelo | h = 1 | h = 4 | h = 8 |
|---|---|---|---|
| B0 + constante | −0,014 [−0,030; −0,002] | −0,017 [−0,027; −0,008] | +0,001 [−0,006; +0,009] |
| **Momentum** | **+0,121 [+0,065; +0,171]** | **+0,055 [+0,023; +0,089]** | **+0,031 [+0,005; +0,054]** |
| Momentum + aceleração | +0,125 [+0,075; +0,174] | +0,055 [+0,027; +0,084] | +0,032 [+0,006; +0,055] |
| Google Trends | −0,016 [−0,028; −0,005] | −0,018 [−0,028; −0,007] | +0,002 [−0,005; +0,010] |
| Momentum + GT | +0,119 [+0,070; +0,167] | +0,054 [+0,021; +0,091] | +0,029 [+0,000; +0,054] |
| ETS (n ≈ 470) | +0,076 [−0,050; +0,183] | −0,097 [−0,211; +0,027] | −0,130 [−0,270; +0,020] |

**Cor**

| Modelo | h = 1 | h = 4 | h = 8 |
|---|---|---|---|
| B0 + constante | −0,018 [−0,041; +0,002] | −0,029 [−0,046; −0,014] | −0,004 [−0,011; +0,004] |
| **Momentum** | **+0,060 [+0,026; +0,089]** | +0,007 [−0,014; +0,026] | −0,002 [−0,011; +0,009] |
| Momentum + aceleração | +0,066 [+0,037; +0,102] | +0,005 [−0,015; +0,024] | −0,003 [−0,012; +0,007] |
| Google Trends | −0,033 [−0,067; −0,009] | −0,050 [−0,078; −0,023] | −0,016 [−0,034; +0,003] |
| Momentum + GT | +0,045 [+0,012; +0,075] | −0,021 [−0,066; +0,010] | −0,024 [−0,053; −0,004] |
| ETS (n = 450) | +0,108 [−0,024; +0,204] | −0,039 [−0,186; +0,089] | −0,151 [−0,295; +0,004] |

**Tecido**

| Modelo | h = 1 | h = 4 | h = 8 |
|---|---|---|---|
| B0 + constante | −0,038 [−0,065; −0,015] | −0,044 [−0,081; −0,016] | −0,030 [−0,058; −0,009] |
| Momentum | +0,052 [−0,002; +0,099] | −0,006 [−0,036; +0,022] | −0,019 [−0,034; −0,003] |
| Momentum + aceleração | +0,057 [+0,005; +0,105] | −0,006 [−0,040; +0,020] | −0,017 [−0,030; −0,004] |
| Google Trends | −0,041 [−0,074; −0,018] | −0,047 [−0,074; −0,022] | −0,034 [−0,057; −0,012] |
| Momentum + GT | +0,051 [−0,002; +0,093] | −0,005 [−0,028; +0,021] | −0,023 [−0,041; −0,004] |
| ETS (n ≈ 275) | +0,111 [−0,042; +0,210] | −0,129 [−0,348; +0,051] | −0,218 [−0,521; +0,019] |

Os valores absolutos (MAE, MASE, WAPE e viés de todos os modelos) estão em `ml.comparacao_atributo` e na vista, e o `verificar_fase6` mostra-os.

### 5.3 Leitura

1. **O momentum dos talões** melhora o sazonal ingénuo a **1 semana** nos três tipos (categoria +12%, cor +6%, tecido +5%; no tecido o IC toca o 0). É um resultado das origens de 2019, que orientaram o desenho: no 2.º semestre de 2018 o ganho não se repete (P-09, §6.1), e de dezembro de 2019 a fevereiro de 2020 o momentum perde (§6).
   - Na **categoria**, o ganho mantém-se, menor, a 4 e 8 semanas.
   - Na **cor e no tecido** desaparece a 4 semanas e fica ligeiramente negativo a 8 semanas no tecido.
   - É a mesma ordem de grandeza da análise exploratória (S2, categoria: +0,114 / +0,051 / +0,024).
2. **A aceleração** acrescenta pouco (≤ 0,6 pontos), dentro do ruído.
3. **Resultados negativos** (registados e não escondidos):
   - O **Google Trends sozinho** é **pior** do que o sazonal ingénuo em 8 dos 9 casos; em 7 deles o IC exclui o 0.
   - Juntar o GT ao momentum **não melhora** de forma relevante (pior em 8 das 9 combinações; único ganho de +0,0004, no tecido a 4 semanas) e na cor perde nos três horizontes (−0,015, −0,029 e −0,022).
   - O **ETS** é **pior** a 4 e 8 semanas em todos os tipos (−4% a −22%). A 1 semana o ganho estimado é positivo, mas os IC incluem o 0 e só existe para o subconjunto de termos com 2 anos contíguos.
   - **B0 + constante** é sempre igual ou pior do que o B0 puro: a constante estimada no passado não se transfere para o ano seguinte.
4. **Horizonte:** o erro relativo aumenta com *h* para todos os modelos com sinais recentes. A 8 semanas, nenhum modelo bate de forma clara o sazonal ingénuo fora da categoria.

### 5.4 sMAPE e RMSE (decisão D-09, 2026-11-10)

Ganho relativo do momentum face ao sazonal ingénuo puro, **nas mesmas linhas** (o `n` dos dois é igual), nas origens de 2019. São estimativas pontuais, sem IC.

| Tipo | Horizonte | MAE | sMAPE | RMSE |
|---|---|---|---|---|
| categoria | 1 / 4 / 8 | +12,1% / +5,5% / +3,1% | +10,2% / +4,4% / +2,5% | +9,8% / +6,5% / +5,4% |
| cor | 1 / 4 / 8 | +6,0% / +0,7% / −0,2% | +4,0% / +0,4% / −0,1% | +5,3% / +0,1% / −1,8% |
| tecido | 1 / 4 / 8 | +5,2% / −0,6% / −1,9% | +4,1% / −0,6% / −1,6% | −1,6% / −4,3% / −3,7% |

- **O sMAPE confirma o MAE** em todos os casos, com o mesmo sinal e ganhos um pouco menores.
- **O RMSE confirma-o na categoria e na cor.** No **tecido a 1 semana**, piora (−1,6%) quando o MAE melhora (+5,2%). O momentum acerta mais vezes, mas falha por mais em algumas semanas, o que bate com o IC do ganho de MAE a tocar no 0.
- **Valores absolutos:** estão em `ml.comparacao_atributo` e na vista. Por exemplo, na categoria a 1 semana, o sMAPE é 0,410 no momentum e 0,456 no sazonal ingénuo, e o RMSE é 0,263 e 0,291.
- **Não comparar modelos com amostras diferentes:** o ETS e os modelos com GT têm sMAPE e RMSE mais baixos só porque cobrem um subconjunto de linhas. Compara-se sempre pelo ganho emparelhado (§4.4).

## 6. Resultados — origens 2019-12-23 a 2020-02 (não usadas na análise exploratória)

São 8 origens a h = 1, 5 a h = 4 e **1 a h = 8**. Os blocos de bootstrap são só 2 (h = 1, 4) ou 1 (sem IC a h = 8), por isso **os IC não têm significado estatístico**.

| Tipo | Momentum h = 1 | h = 4 | h = 8 | ETS h = 1 | h = 4 |
|---|---|---|---|---|---|
| categoria | −0,077 | −0,080 | +0,119 | −0,062 | −0,176 |
| cor | −0,093 | −0,073 | +0,022 | −0,161 | −0,215 |
| tecido | −0,211 | −0,106 | −0,008 | +0,012 | −0,205 |

- **Resultado negativo.** No único período fora da análise exploratória, o momentum é **pior** do que o sazonal ingénuo a 1 e 4 semanas nos três tipos. Isto não confirma o ganho de 2019.
- A amostra é muito pequena (semanas de Natal e saldos, com 140 / 72 / 116 linhas a h = 1), por isso também não o refuta.
- Sem índice GT depois de 2019-12-16, as variantes com GT só têm a origem de 2019-12-23.
- **Conclusão honesta:** o ganho do momentum a curto prazo está demonstrado **apenas** nas origens de 2019, que não são uma validação independente (§7).

### 6.1 Origens do 2.º semestre de 2018: avaliação retroativa (P-09, 2026-12-15)

O início do teste passou a parâmetro de `previsao.prever` (`inicio_teste`, por omissão 2019-01-07; o rótulo vem de `periodos`). Com os valores por omissão, as 47 446 previsões por atributo de `dw.fact_previsao` e as 126 linhas de `ml.comparacao_atributo` saem iguais bit a bit (`tests/test_fase6_inicio_teste.py`; o A_ETS só na máquina que gerou o DW), e o `verificar_fase6` dá 13/13. A P-09 (`docs/ideias.md`), registada antes de correr, repetiu o protocolo com o início do teste em 2018-07-02, sem ETS (`src/analise/experiencia_atributo_2018.py`; CSV `G_previsao_atributo_2018s2.csv`). A regra pedia, para «confirmada», o ganho do momentum a 1 semana face ao sazonal ingénuo com o IC acima de 0 em pelo menos 2 dos 3 tipos e, para «não confirmada com significância», um ganho positivo em pelo menos 2; nos outros casos, «refutada». A H3 foi **refutada**. Texto fixado pela regra (`docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md`):

> Repetimos o protocolo da Fase 6 com o início do teste em 2018-07-02, sem ETS, e avaliámos as 27 origens de 2018-07-02 a 2018-12-31: um período nunca usado como teste nem na escolha dos sinais. O período não é virgem: foi treino e padronização das previsões de 2019, as suas intensidades são o sazonal ingénuo dos alvos de 2019, entrou nas regressões explicativas do Google Trends e na persistência dos alertas por atributo, e os cortes de 2018 já tinham sido usados ao nível do produto. Antes de correr, já se sabia que, com o mesmo critério, o momentum a 1 semana bate o sazonal ingénuo com o IC de 95 % acima de 0 em 2 dos 3 tipos nas origens de 2019 (categoria +0,121 [0,065; 0,171]; cor +0,060 [0,026; 0,089]; tecido +0,052 [−0,002; 0,099]), e que o ganho é negativo nos três tipos nas 8 origens de 2019-12-23 a 2020-02. No 2.º semestre de 2018, o ganho de MAE do momentum face ao sazonal ingénuo, nas mesmas linhas, é de +0,034 [−0,039; 0,083] na categoria, −0,059 [−0,186; 0,030] na cor e −0,014 [−0,089; 0,048] no tecido (IC por *bootstrap* em blocos de 28 dias; com 7 blocos, o IC é aproximado). Só a categoria tem ganho positivo, e sem significância: a hipótese é **refutada**. O ganho do momentum a 1 semana medido em 2019 não se repete neste período anterior, e fica demonstrado só nas origens que orientaram o desenho. No período, o viés do sazonal ingénuo a 1 semana é de +0,072 na categoria, −0,064 na cor e +0,026 no tecido. Este resultado não é uma validação independente. Os horizontes de 4 e 8 semanas, os outros modelos e as outras métricas ficam no Anexo G (`G_previsao_atributo_2018s2.csv`), como descritivos. Os resultados da Fase 6 e das P-04 a P-07 não mudam.

- **O que muda na leitura da §5.3:** o ponto 1 («o momentum dos talões melhora o sazonal ingénuo a 1 semana nos três tipos») vale para as origens de 2019, que orientaram o desenho; o ganho não se repete no 2.º semestre de 2018 nem de dezembro de 2019 a fevereiro de 2020. Os números de 2019 não mudam.
- **Desvio declarado, sem efeito:** o script corta a leitura em 2019-02-25 antes de chamar `prever`; o desenho literal, sem corte, deu as mesmas 22 218 previsões de 2018 e o mesmo CSV.
- **Limitação herdada:** a amostra da padronização depende de o alvo existir, e não do seu valor, nas semanas desde 2018-07-02 (a 1 semana, menos 2 linhas na categoria e 4 no tecido); o efeito nas métricas não foi medido.

### 6.2 Descritivos por origem e monitorização (P-14, P-16 e P-08, 2026-12-15)

- **Ganho por origem (P-14; `docs/auditoria/2026-12-14-excelencia/E52a_ganho_por_origem.csv` e a figura):** «em *x* de *n* origens, o `A_MOMENTUM` erra menos do que o sazonal ingénuo».

| Tipo | h | 2019 | 2019-12-23 a 2020-02 |
|---|---:|---:|---:|
| categoria | 1 | 42 de 50 | 5 de 8 |
| categoria | 4 | 39 de 50 | 1 de 5 |
| categoria | 8 | 35 de 50 | 1 de 1 |
| cor | 1 | 39 de 50 | 4 de 8 |
| cor | 4 | 34 de 50 | 1 de 5 |
| cor | 8 | 24 de 50 | 1 de 1 |
| tecido | 1 | 35 de 50 | 2 de 8 |
| tecido | 4 | 27 de 50 | 1 de 5 |
| tecido | 8 | 18 de 50 | 0 de 1 |

  As médias por período e os IC já estavam publicados (§5.2 e §6); só a série por origem é nova. Não há IC por origem nem regra de deriva.
- **Autocorrelação a 52 semanas (P-16; `E52c_*.csv`):** na população A, a mediana dá «sazonalidade anual moderada» nos três tipos (categoria 0,333, n = 22; cor 0,268, n = 9; tecido 0,375, n = 21). Está ligada por construção ao erro do sazonal ingénuo, por isso não é uma prova à parte de que ele é a referência certa.
- **Ganho por termo (P-18, e2):** a 1 semana, no período «2019», o momentum tem ganho > 0 em 17 de 22 categorias, 10 de 10 cores e 16 de 22 tecidos.
- **Monitorização retrospetiva (P-08, `dw.vw_monitorizacao_modelo`; ADR-0025):** com janelas de 4 origens, «o mecanismo comporta-se como descrito»: nas 13 séries que batiam a referência em 2019, ficam assinaladas 100 de 611 janelas de 2019 (16,4 %) e 17 de 29 de 2019-12-23 a 2020-02 (58,6 %); não é validação, porque o resultado agregado desse período já era conhecido e são 29 janelas sobrepostas.

## 7. Validade da avaliação — o que NÃO é validação independente

| Escolha | Como foi feita | Consequência |
|---|---|---|
| Sinais (momentum 14 dias, aceleração 7 dias), sazonal ingénuo como referência e conjunto de modelos | testes exploratórios 2b e 4 **com as mesmas origens de 2019** | os ganhos de 2019 são **otimistas**; mostram consistência com a análise exploratória, não desempenho fora da amostra |
| Janela D+14 da deteção por produto (Fase 5) | escolhida depois de ver, nos mesmos cortes de 2019, que 7 dias não davam ganho | a métrica de produto da vista herda esta limitação |
| Inicialização do ETS (`estimated` vs `heuristic` com parâmetros mensais) | **comparada nos dados de teste de 2019** antes de fixar | a escolha usou o teste. Ambas ficam piores do que o B0 a 4 e 8 semanas, por isso a conclusão negativa não depende dela |
| Regra de seleção de termos | alterada de "cobertura em todo o período" (exploratória) para "cobertura antes de 2019" | correção para não usar informação futura; 2 categorias e 1 tecido saem e outro tecido entra |
| Escala log, ε = 0,05, ≥ 30 pares, par ativo e lançamento + 7 | definidos a priori (I50–I52) | sem escolha pelo teste |

**Única avaliação fora da amostra exploratória:** as origens de 2019-12-23 a 2020-02 (§6), pequenas e desfavoráveis ao momentum. Desde 2026-12-15 há também a avaliação retroativa do 2.º semestre de 2018 (P-09, §6.1): nunca usado como teste nem na escolha dos sinais, mas usado no treino e na padronização; aí o ganho do momentum a 1 semana não se repete.

O dataset não tem um ano completo posterior que permita uma validação independente a sério. Essa limitação é do dataset e fica declarada.

## 8. Reprodução da análise exploratória

Com a regra de seleção exploratória, o B0 puro calculado a partir do DW reproduz o MAE exploratório (teste 4, definição B):

| Tipo | h = 1 | h = 4 | h = 8 | Linhas |
|---|---|---|---|---|
| categoria | 0,4368 = 0,4368 | 0,4333 = 0,4333 | 0,4385 = 0,4385 | iguais (935/935/936) |
| cor | 0,2845 = 0,2845 | 0,2836 = 0,2836 | 0,2887 = 0,2887 | iguais (468/468/467) |
| tecido | 0,4235 vs 0,4228 | 0,4231 vs 0,4236 | 0,4274 vs 0,4269 | 978 vs 952 |

No tecido, a seleção exploratória incluía um conjunto ligeiramente diferente de termos limítrofes (cobertura perto de 50%). A diferença no MAE é inferior a 0,001.

## 9. Como se evita a informação futura

| Onde | Regra | Teste |
|---|---|---|
| Entrada | só `fact_tendencia_atributo` de semanas terminadas (`semana + 7 ≤ ref`), já testada na Fase 5 | — |
| Sinais | linha da semana *t* − 7; B0 = y[*t* + *h* − 52] < *t* | os sinais de uma origem são os da semana anterior |
| Previsões | nenhuma usa semanas ≥ *t* | **dados reais:** alterar intensidade, momentum, aceleração e GT de todas as semanas a partir de 2019-06-03 não muda nenhuma das 10 000+ previsões com origem ≤ 2019-06-03 (e muda as posteriores) |
| Regressões | treino só com alvos terminados antes do corte | mudar y dos alvos ainda não terminados não muda as previsões desse mês |
| ETS | ajustado só com semanas < origem | mudar semanas futuras não muda a previsão |
| Seleção e padronização | só semanas anteriores a 2019 | apagar todo o período de teste não muda os termos selecionados |
| Facto | `corte ≤ origem`, `alvo = origem + 7h`, alvo terminado antes da referência | verificado em SQL |

## 10. Testes

### Fase 6 (`tests/test_fase6_previsao.py`, 12 testes rápidos)

| Grupo | Testes |
|---|---|
| Dados reais (só leitura) | B0 reproduz o MAE exploratório; seleção de termos só com semanas anteriores ao teste; sinais da semana *t* − 7; **anti-fuga das previsões**; regressões só com alvos terminados; ETS só com semanas terminadas |
| DW principal | estrutura (script, vista, PK da tabela `ml`, nenhum facto novo); `fact_previsao` nível atributo (modelos, datas, valor real = log da intensidade, GT só quando disponível, nível produto intacto); **vista = Python**; comparação emparelhada; **recusas**; **reexecução idempotente** |

**Resultados no desenvolvimento** (Python 3.14, pandas 3.1.0, statsmodels 0.15.0, avisos de descontinuação tratados como erros):

- testes rápidos das Fases 0–6: **165 passed**. A única falha é o teste dos contentores Docker, que não existe neste ambiente. No computador do grupo: **166 passed, 7 deselected** (4 min 8 s); a etapa `previsao` demorou 50 s.
- **ETS entre plataformas:** no computador do grupo, o ETS da categoria dá +0,075 / −0,098 / −0,131 (desenvolvimento: +0,076 / −0,097 / −0,130), com IC iguais à 2.ª casa. A otimização dos parâmetros do statsmodels difere na 3.ª casa decimal entre Linux e Windows. Todos os outros modelos e todas as verificações são iguais. A conclusão não muda; na mesma máquina a reexecução é idempotente.
- `verificar_fase6`: 13/13. `verificar_fase5`: 18/18.
- `completo` (Fases 3 e 5, que criam DW temporários já com `10_vistas.sql`): **5 passed** em 8 min 24 s.

### Testes das fases anteriores (adaptados, sem retirar verificações)

| Ficheiro | Adaptação |
|---|---|
| `test_fase2_dw.py::test_as_cinco_dimensoes_e_so_os_factos_implementados` | `dw` + `vw_avaliacao_modelo` (o `information_schema.tables` inclui vistas); `ml` + `comparacao_atributo` (igualdade exata) |
| `test_fase2_dw.py::test_todas_as_tabelas_do_dw_tem_chave_primaria` | só tabelas (`BASE TABLE`): as vistas não têm PK |
| `test_fase2_dw.py::test_dimensoes_nao_criam_watermarks` | aceita `analise.previsao` |
| `test_fase3_factos.py::test_medidas_com_nomes_distintos_e_nunca_somadas` | antes exigia zero vistas em `dw`. Agora exige que nenhuma vista leia talões e relatório em conjunto, nem as duas medidas |
| `test_fase3_factos.py::test_atualizar_dw_da_fase2_consolida_quarentena` | aplica 06 a 10 (só comentário; o teste já era genérico) |
| `test_fase5_analise.py::test_fact_previsao_nivel_produto` | filtra `nivel = 'produto'`, porque o facto passa a ter também o nível atributo |
| `src/utils/verificar_fase5.py` | watermarks e última execução por etapa como subconjunto; as datas do nível produto só para modelos de produto |

## 11. Limitações

- **Avaliação não independente em 2019 (§7).** O único período fora da amostra exploratória é pequeno e desfavorável, e o 2.º semestre de 2018 (P-09, §6.1) refuta a repetição do ganho a 1 semana.
- **Pouco histórico:** só um ano anterior completo para o sazonal ingénuo; o ETS só se aplica a termos com 2 anos contíguos.
- **Intervalos de confiança aproximados:** bootstrap por blocos de 4 semanas, que não capta toda a dependência entre termos do mesmo tipo.
- **Escala do alvo:** o MAE em log mede erro relativo. O WAPE e o viés na intensidade são de uma previsão mediana retransformada, sem correção de viés.
- **Só clientes fidelizados e par ativo aproximado (I51)**, como na Fase 5.
- **Sem previsões para depois de 2020-02-24:** o DW está a essa referência (I58), e março de 2020 (COVID-19) não entra.

## 12. Como executar no computador do grupo

```powershell
.venv\Scripts\activate
docker compose --env-file .env -f docker/docker-compose.yml up -d
python -m src.bootstrap.criar_dw --atualizar                                 # aplica 10_vistas.sql
python -m src.main_analise --etapa previsao --data-referencia 2020-02-24    # cerca de 1,5 min
python -m src.utils.verificar_fase6                                          # esperado: 13/13
python -m src.utils.verificar_fase5                                          # esperado: 18/18
python -m pytest -m "not lento and not completo"                            # esperado: 166 passed, 7 deselected
```

Nenhum destes comandos altera `visuelle_origem`, os CSV, os factos das Fases 3 e 4 ou as previsões por produto da Fase 5.

## 13. Notas para o relatório

- **Requisitos do enunciado:** previsão da procura com vários modelos, horizontes e métricas (MAE, MASE, WAPE, viés), com avaliação temporal e comparação com uma referência ingénua.
- **Metodologia:**
  - comparação emparelhada com IC por bootstrap;
  - modelos aplicados à mesma amostra de termos;
  - anti-fuga testado por perturbação sobre dados reais;
  - métricas calculadas no DW (vista) e verificadas contra o Python.
- **Análise crítica:**
  - o momentum dos talões ajudou a 1 semana nas origens de 2019, que orientaram o desenho; o ganho não vem de uma avaliação independente, não se confirmou nas poucas origens seguintes e não se repete no 2.º semestre de 2018 (P-09, H3 refutada, §6.1);
  - o Google Trends piora;
  - o ETS e a constante não batem o sazonal ingénuo a médio prazo.
