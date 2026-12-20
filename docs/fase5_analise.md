# Fase 5 — Indicadores de tendência e deteção precoce

**Estado:** **concluída.** Validada no computador do grupo a 31/10/2026 (`verificar_fase5` 18/18; 154 passed, 7 deselected, sem avisos) e aprovada pelo grupo, com as decisões I51, I52 e I58 (§8.1). **Números da deteção (§7 e §8.1) atualizados a 2026-12-10** com a execução final das correções da auditoria final (P-04 a P-06); os de antes e a experiência de robustez estão em §7.6.

## 1. Objetivo e regras

O plano aprovado define o que esta fase constrói:

1. o painel analítico par produto × loja × semana (`ml.painel_par_semana`);
2. os indicadores por atributo (intensidade, crescimento, momentum, aceleração e anomalias) em `dw.fact_tendencia_atributo`;
3. as variáveis conhecidas aos 14 dias de vida de cada produto (`ml.variaveis_produto_d14`);
4. os modelos de deteção precoce do catálogo, avaliados com origem móvel, com as previsões e os alertas em `dw.fact_previsao` (nível produto);
5. a revalidação dos resultados exploratórios com a data de lançamento baseada nas reposições;
6. a sensibilidade da definição de par ativo e a decisão entre +0 e +7 dias.

Regras seguidas:

- **Não misturar fontes.** Todas as unidades vêm **só dos talões de clientes fidelizados** (`dw.fact_compra`, sem os 3 clientes anómalos). O relatório de vendas (`fact_relatorio_vendas`) não é lido nem somado em nenhum passo (§11).
- **Anti-fuga (C1).** Cada indicador e cada variável usa só informação disponível no instante a que se refere. Está testado com dados reais (§10).
- **Google Trends.** Entra só como variável dos modelos M1 e M3 e como indicador **descritivo**. Os resultados confirmam a análise exploratória: **não melhora de forma consistente** (§7).
- **Sem preço, `release_date`, descontos nem pertença ao relatório** (C1). O modelo M0 do catálogo já não usa preço, ao contrário do teste exploratório (§7.3).

## 2. Ficheiros

| Ficheiro | Novo/alterado | Função |
|---|---|---|
| `database/dw/08_factos_analiticos.sql` | novo | `dw.fact_tendencia_atributo`, `dw.fact_previsao` |
| `database/dw/09_ml.sql` | novo | `ml.painel_par_semana`, `ml.variaveis_produto_d14`, `ml.avaliacao_deteccao`, `ml.sensibilidade_par_ativo` |
| `src/analise/painel.py` | novo | painel em SQL (par ativo: 1.ª reposição + 7 dias, 12 semanas, com zeros), agregados por atributo, sensibilidade |
| `src/analise/indicadores.py` | novo | indicadores por atributo × semana (função pura) |
| `src/analise/variaveis.py` | novo | variáveis D+14 e alvo D+14…D+83 (função pura) |
| `src/analise/deteccao_precoce.py` | novo | modelos do catálogo (ingénuo, M0–M3 com HistGradientBoosting), origem móvel, métricas e alertas |
| `src/analise/extracao.py` | novo | leitura do DW à data de referência (só leitura) |
| `src/main_analise.py` | novo | orquestrador: etapas `tendencias`, `deteccao`, `sensibilidade`, `todas` |
| `src/utils/verificar_fase5.py` | novo | verificação só de leitura do DW (18 verificações) e resumo dos resultados |
| `src/bootstrap/criar_dw.py` | alterado | aplica 08 e 09 (criação e `--atualizar`) |
| `src/etl/loaders/loader.py` | alterado | carga em massa pode recriar também a PK (só para tabelas reconstruídas de raiz) |
| `tests/test_fase5_analise.py` | novo | 18 testes (17 rápidos + 1 `completo`) |
| `tests/test_fase2_dw.py`, `tests/test_fase3_factos.py`, `src/utils/verificar_fase4.py` | alterados | adaptações aos objetos novos (§12) |
| `docs/diagramas/modelo_dw_fase5.mmd` / `.png` | novo | diagrama da Fase 5 |
| `database/dw/13_avaliacao_alertas.sql` | novo (D-03, 10/11/2026) | `ml.antecedencia_deteccao`, `ml.curva_espera_deteccao`, `ml.persistencia_alertas` (§7.5) |
| `src/analise/avaliacao_alertas.py` | novo (D-03) | antecedência equivalente da deteção e persistência dos alertas por atributo (funções puras) |
| `tests/test_fase5_alertas.py` | novo (D-03) | 7 testes: 5 unitários e 2 de integração |

## 3. Execução e controlo

```powershell
python -m src.bootstrap.criar_dw --atualizar          # aplica 08 e 09 (não apaga nada)
python -m src.main_analise --etapa todas --data-referencia 2020-02-24
python -m src.utils.verificar_fase5                    # verificação só de leitura
```

| Etapa | Escreve | Tempo (desenvolvimento) |
|---|---|---|
| `tendencias` | `ml.painel_par_semana` (regenerado) → `dw.fact_tendencia_atributo` | cerca de 40 s |
| `deteccao` | `ml.variaveis_produto_d14` → `dw.fact_previsao` + `ml.avaliacao_deteccao` | cerca de 45 s |
| `sensibilidade` | `ml.sensibilidade_par_ativo` | cerca de 2 min |

Na execução final de 2026-12-10 (`--etapa todas`, 470 s): tendências 34 s, deteção 168 s, sensibilidade 133 s e previsão 131 s. A deteção ficou mais lenta com a H-02, que ajusta cada modelo mais 5 vezes por corte.

Padrão de controlo das Fases 3 e 4:

- cada etapa corre numa **única transação**;
- cada execução fica em `ctl.execucao` (processo `analise`); em caso de erro, o rollback é total e o erro fica em `ctl.erro`;
- o watermark `analise.<etapa>` guarda a data de referência;
- a análise é **recusada** se a data de referência for posterior à das cargas (fontes ainda não carregadas até essa data) ou anterior à última análise;
- **repetir não altera nada**: os modelos são determinísticos (`random_state=0`) e os factos só são reescritos quando um valor muda (testado: 0 linhas alteradas);
- as tabelas `ml` são **regeneráveis**. Na reconstrução, o painel retira a PK, as FK e o índice e recria-os no fim da mesma transação (como na Fase 1). Isto baixou o tempo da etapa de cerca de 96 s para 40 s.

## 4. Painel par × semana (`ml.painel_par_semana`)

**Definição B (C2):** um par produto × loja está ativo nas **12 semanas a partir da segunda-feira seguinte à sua 1.ª reposição**. O painel guarda as unidades dos talões de cada semana ativa, **com zeros**. Só entram semanas já terminadas na data de referência.

| Medida (referência 2020-02-24) | Valor |
|---|---|
| Linhas (par × semana ativa) | **4 521 954** |
| Linhas com zero vendas | mais de metade |
| Unidades dos talões nas janelas ativas | 2 204 681, cerca de **70%** dos talões sem clientes anómalos; os outros 30% são vendas tardias ou de pares nunca repostos e ficam em `fact_compra` |

O painel serve de **denominador** (pares ativos) das intensidades. Assim, uma tendência reflete a procura e não o tamanho do sortido (teste 1 da análise exploratória).

## 5. Indicadores por atributo (`dw.fact_tendencia_atributo`)

Grão: **atributo (categoria, cor ou tecido) × semana** (segunda-feira). A linha da semana *s* usa só informação disponível no fim dessa semana.

| Indicador | Definição |
|---|---|
| `pares_ativos`, `unidades_fidelizadas_ativas` | painel agregado por atributo |
| `intensidade` | unidades / pares ativos; só com **≥ 30 pares** (`cobertura_suficiente`) |
| `crescimento_homologo` (= `residuo_sazonal`) | log((*i*ₛ + 0,05) / (*i*ₛ₋₅₂ + 0,05)): crescimento face à mesma semana do ano anterior e resíduo do sazonal ingénuo |
| `momentum_14d` | log(talões dos últimos 14 dias ÷ média de pares ativos nessas 2 semanas + 0,05), menos o mesmo valor um ano antes (teste 2b). **O numerador inclui as compras de todos os pares do atributo** (também pares fora da janela ativa de 12 semanas); o denominador só os pares ativos. Não é, portanto, uma intensidade "por par ativo" em sentido estrito; como a comparação é homóloga, o efeito anula-se em parte. Limitação metodológica registada na auditoria da Fase 8 (B1, I72); os cálculos não foram alterados |
| `aceleracao_7d` | momentum a 7 dias menos o momentum a 7 dias da semana anterior |
| `zscore_anomalia` | *z*-score **robusto** do resíduo: (*r*ₛ − mediana) / (1,4826 × MAD) das **52 semanas anteriores** (mínimo 26) |
| `alerta` | \|*z*\| ≥ 3 → `queda_anomala` / `subida_anomala`; caso contrário `normal`; nulo sem histórico |
| `interesse_homologo_gt` | **só descritivo**: média de 4 semanas do índice do Google Trends menos a mesma média do ano anterior |

**Resultados (referência 2020-02-24):**

| | Categorias | Cores | Tecidos | Total |
|---|---|---|---|---|
| Linhas (atributo × semana) | 4 282 | 1 655 | 7 748 | **13 685** (96 atributos, 2016-12-05 a 2020-02-17) |
| Com intensidade (≥ 30 pares) | 3 576 | 1 603 | 5 064 | 10 243 |
| Alertas de queda / subida | 36 / 31 | 25 / 15 | 54 / 31 | **115 / 77** (em 3 775 semanas com *z*) |

Os alertas ocorrem em 192 das 3 775 semanas com *z*-score (5,1%; valor observado, sem comparação com uma taxa teórica). O crescimento homólogo começa em 2017-12-04 (52 semanas depois da 1.ª intensidade) e o *z*-score precisa de ≥ 26 resíduos anteriores, por isso só existe a partir de **2018-06-04**; o 1.º alerta é de 2018-06-11 (corrigido a 31/10/2026, na revisão do Capítulo 7; antes dizia "fim de 2017").

**Situações extraordinárias: março de 2020 (teste do plano).** Foi testado numa **base temporária** carregada até 2020-04-27. O DW principal fica a 2020-02-24, a referência de trabalho.

| Semana | Cores em queda anómala | Categorias em queda anómala | *z* médio (cores) |
|---|---|---|---|
| 2020-02-24 (início do surto em Itália) | 6 de 8 | 5 de 14 | −4,4 |
| 2020-03-09 (confinamento) | **8 de 8** | 8 de 13 | −9,9 |
| 2020-03-16 a 2020-03-30 | 6–7 de 6–7 | 6–7 de 10 | −9,0 a −9,5 |

Nesse período não houve nenhum alerta de subida. Em 2019 os alertas ficam abaixo de 10% das semanas.

## 6. Variáveis D+14 (`ml.variaveis_produto_d14`)

| | |
|---|---|
| **Lançamento** | 1.ª reposição + 7 dias (sem reposições: dia da 1.ª compra). É a regra de `dim_produto.data_lancamento_ref`, e o teste confirma que coincide nos 5 577 produtos |
| **Origem** | lançamento + 14 dias: o momento em que a previsão é feita |
| **Variáveis** | atributos; mês; lojas abastecidas e stock reposto (semanas terminadas antes da origem); talões D1–7 e D8–14; lojas com venda; aceleração; venda por loja abastecida; venda sobre stock; Google Trends dos 3 atributos (nível e variação homóloga, só semanas terminadas) |
| **Alvo** | unidades fidelizadas de D+14 a D+83 (70 dias, todas as lojas); nulo se o período não terminou na referência ou passa de 2020-02-23 |
| **Controlo** | `data_max_informacao` = dia mais recente de qualquer dado usado, **sempre < origem** (`CHECK` na tabela e testes) |

Resultado: 5 577 produtos, 5 575 com alvo conhecido. Os 2 restantes são lançamentos de dezembro de 2019, cujo alvo passa de 2020-02-23.

## 7. Deteção precoce: modelos, revalidação e resultados

### 7.1 Esquema

Modelos do catálogo, nível produto:

| Código | Variáveis |
|---|---|
| `P_INGENUO_CAT` | média da categoria |
| `P_M0` | lançamento |
| `P_M1_GT` | M0 + Google Trends |
| `P_M2_TALOES` | M0 + talões D1–14 |
| `P_M3_TALOES_GT` | M2 + Google Trends |

Configuração igual à do teste exploratório 2a: HistGradientBoosting, alvo em `log1p`, `max_iter=300`, `learning_rate=0.05`.

**Origem móvel:**
- em cada corte trimestral de 2019, o treino usa só produtos cujo **alvo terminou antes do corte**;
- o teste usa os produtos lançados nos 3 meses seguintes;
- a codificação dos atributos e o limiar do alerta usam só o treino e, desde a H-02 (2026-12-10), saem fora da dobra: o treino é partido em 5 dobras com semente 0, e cada produto do treino recebe a codificação e a previsão de referência de modelos que não o viram.

**Métricas** (só produtos com alvo conhecido): WAPE, correlação de Spearman e precisão no top-10%.

### 7.2 Revalidação (médias dos 4 cortes de 2019; execução final de 2026-12-10)

| Modelo | WAPE | Spearman | Precisão top-10% | Exploratório (WAPE / Spearman / top-10%) |
|---|---|---|---|---|
| Ingénuo (média da categoria) | 0,602 | 0,191 | 0,182 | — |
| **M0** — lançamento | 0,490 | 0,552 | 0,386 | 0,449 / 0,45 / 0,40 |
| M1 — + Google Trends | 0,472 | 0,550 | 0,363 | — |
| **M2** — + talões D1–14 | **0,426** | **0,649** | **0,506** | 0,396 / 0,64 / 0,47 |
| M3 — + talões + Google Trends | 0,431 | 0,647 | 0,481 | — |

**sMAPE e RMSE** (decisão D-09, 2026-11-10; também em `ml.avaliacao_deteccao` e `dw.vw_avaliacao_modelo`), nas unidades fidelizadas D+14 a D+83, com a média dos 4 cortes:

| Modelo | sMAPE | RMSE |
|---|---|---|
| ingénuo | 0,693 | 346,6 |
| M0 | 0,535 | 270,9 |
| M1 | 0,523 | 274,1 |
| **M2** | **0,493** | **242,8** |
| M3 | 0,499 | 247,7 |

- **A ordem é a da WAPE:** o M2 é o melhor nas três métricas.
- **A exceção é o par M0 e M1.** O RMSE inverte-o por pouco: o Google Trends reduz o erro típico, mas aumenta alguns erros grandes.

Por corte:

| Corte (treino / teste) | M0: WAPE / Spearman / top-10% | M2 | M3 |
|---|---|---|---|
| 2019-01-01 (3 286 / 537) | 0,656 / 0,632 / 0,222 | 0,578 / **0,765 / 0,463** | **0,569** / 0,748 / 0,444 |
| 2019-04-01 (3 847 / 524) | 0,493 / 0,550 / 0,509 | **0,417** / 0,649 / **0,585** | 0,434 / **0,651** / 0,566 |
| 2019-07-01 (4 312 / 486) | 0,446 / 0,499 / 0,429 | **0,397** / 0,583 / **0,592** | 0,408 / **0,592** / 0,531 |
| 2019-10-01 (4 789 / 338) | 0,365 / 0,528 / 0,382 | **0,313 / 0,599** / 0,382 | 0,314 / 0,598 / 0,382 |

**Conclusões:**

1. **A conclusão exploratória mantém-se.** Os talões dos primeiros 14 dias (M2) melhoram o M0 na WAPE e no Spearman **em todos os 4 cortes**, e no top-10% em 3 (no corte de outubro empatam). A WAPE desce de 0,490 para 0,426 (−13%), a correlação de Spearman sobe de 0,55 para 0,65 e a precisão no top-10% de 0,39 para 0,51. A diferença na WAPE é −0,064, com IC de 95% [−0,097; −0,041] (§7.6).
2. **O Google Trends não acrescenta de forma consistente.**
   - M1 face a M0: a WAPE melhora (0,472 contra 0,490), mas a correlação de Spearman e o top-10% pioram.
   - M3 face a M2: piora em média nas três métricas. Ganha numa métrica em 3 cortes e perde nas outras.

   É o mesmo resultado da análise exploratória e não deve ser apresentado como preditivo.
3. Todos os modelos batem o ingénuo da categoria.

### 7.3 Diferenças face à análise exploratória (explicam os números, não a conclusão)

| Diferença | Exploratório | Agora | Porquê |
|---|---|---|---|
| Data de lançamento | `release_date` (só para os pares de `sales.csv`) | 1.ª reposição + 7 dias (todos os produtos) | C1/C2: `release_date` depende da seleção; decisão I22 |
| Preço no M0 | preço mediano | **sem preço** | C1: o preço só existe para o subconjunto de `sales.csv` |
| Universo | produtos de `sales.csv` | todos os produtos com lançamento (inclui os 222 sem atributos, codificados como "desconhecido") | C1: não depender da seleção |
| Coortes de teste | 404 / 470 / 532 / 400 | 537 / 524 / 486 / 338 | lançamento e universo diferentes |
| Google Trends | semanas com início antes da origem (até 6 dias por terminar) | **só semanas terminadas** antes da origem | correção de uma pequena fuga de informação |

O M0 piora um pouco (WAPE 0,449 → 0,482 antes da H-02 e 0,490 depois), sobretudo por perder o preço. O M2 fica próximo (0,396 → 0,426) e a precisão no top-10% até sobe (0,47 → 0,51).

### 7.4 Previsões e alertas (`dw.fact_previsao`, nível produto)

- **Volume:** 5 modelos × 1 887 produtos (as 4 coortes de 2019) = **9 435 previsões**. Cada linha guarda:
  - a origem (D+14) e o corte de treino;
  - o período-alvo (D+14 a D+83);
  - o valor previsto e o valor real (nulo em 2 produtos, cujo alvo passa de 2020-02-23);
  - o percentil da previsão face às previsões fora da dobra do treino;
  - a classe de alerta.
- **Classe de alerta:** `aceleracao_forte` quando a previsão é pelo menos o percentil 90 das previsões fora da dobra do treino, um limiar **conhecido na origem** (H-02).
  - No M2, 388 produtos têm alerta, 387 deles com o valor real já conhecido (o outro tem o alvo por terminar).
  - Estes produtos venderam em média **673 unidades** no período-alvo, contra 272 dos restantes.
  - **33,1%** destes 387 ficaram de facto no top-10% real da coorte, contra 10% ao acaso.
- **Sem corte operacional de 2020:** o corte de 2020-01-01 está implementado mas fica **vazio**. O dataset não tem lançamentos depois de dezembro de 2019 (os últimos são 7 produtos lançados nesse mês).

### 7.5 Avaliação dos alertas (decisão D-03, 10/11/2026)

A avaliação anterior deixava duas perguntas sem resposta:
- quanto tempo o modelo poupa face a esperar pelas vendas;
- se os alertas por atributo (*z*-score) assinalam mudanças que se mantêm.

As definições estão em `src/analise/avaliacao_alertas.py`. Os resultados ficam em três tabelas `ml` (`database/dw/13_avaliacao_alertas.sql`), regeneradas pelas etapas `deteccao` e `tendencias`.

**Antecedência equivalente da deteção por produto** (`ml.antecedencia_deteccao`, `ml.curva_espera_deteccao`)
- **A alternativa sem modelo:** esperar. Ordenam-se os produtos pelas unidades vendidas desde o lançamento até à origem + *k* dias e marca-se o top-10% dessa ordenação. Para cada *k* de 0 a 69, mede-se a precisão no top-10%, a mesma métrica dos modelos. Em *k* = 0 a regra só usa os talões D1–14, que os modelos M2 e M3 também conhecem.
- **Antecedência equivalente de um modelo:** o menor *k* em que essa regra iguala a precisão do modelo, ou seja, os dias de vendas que o modelo poupa. Vale 0 quando a regra, já na origem, ordena tão bem como o modelo.

| Modelo | Precisão no top-10% | Antecedência equivalente | Alertas | Precisão dos alertas | Cobertura dos alertas |
|---|---|---|---|---|---|
| P_M2_TALOES | 0,506 | **14 dias** | 387 | 33,1% | 67,4% |
| P_M3_TALOES_GT | 0,481 | 8 dias | 390 | 33,1% | 67,9% |
| P_M0 | 0,386 | 0 | 601 | 20,3% | 64,2% |
| P_M1_GT | 0,363 | 0 | 516 | 21,7% | 58,9% |
| P_INGENUO_CAT | 0,182 | 0 | 259 | 20,8% | 28,4% |

Execução final de 2026-12-10, com a H-02. Antes: M2 0,530, 17 dias, 333 alertas, 37,5% e 65,8%; M3 0,504, 11 dias, 346, 36,7% e 66,8% (§7.6).

Precisão da regra sem modelo por dias de espera: 0,447 (origem), 0,475 (7), 0,510 (14), 0,572 (21), 0,650 (28), 0,745 (42), 0,818 (56) e 0,874 (69).

Leitura:
- **Nos cortes de 2019, o M2 vale 14 dias de vendas.** No dia 14 após o lançamento, ordena os produtos como a regra sem modelo depois de mais duas semanas de vendas. Nos cortes de 2018, a regra já fica à frente do M2 no top-10% em *k* = 0 (H2 refutada, §7.6), por isso esta antecedência não é uma propriedade estável do modelo.
- **Sem talões, os modelos não batem a regra simples.** O M0 e o M1 ficam abaixo de ordenar pelos talões D1–14. O valor da deteção precoce vem desses talões, combinados com os atributos e com o abastecimento.
- **Alertas** (percentil 90 das previsões fora da dobra do treino, já descritos em 7.4): no M2, 33,1% dos alertas acertam no top-10% real, contra 10% ao acaso, e cobrem 67,4% desse top-10%.

**Persistência dos alertas por atributo** (`ml.persistencia_alertas`)

Um alerta (|z| >= 3) na semana *s* é **persistente** se a média do crescimento homólogo nas 4 semanas seguintes fica a pelo menos 1 MAD escalado da linha de base da semana *s*, no mesmo sentido. A linha de base é a do próprio *z*-score. A mesma medida nas semanas sem alerta dá a **taxa de base**, e o *lift* é a razão entre as duas. Só contam as semanas cujas 4 seguintes já terminaram.

| Tipo | Sentido | Alertas | Avaliáveis | Persistentes | Taxa | Taxa de base | *Lift* |
|---|---|---|---|---|---|---|---|
| categoria | subida | 31 | 25 | 14 | 56,0% | 13,5% | 4,1 |
| categoria | queda | 36 | 29 | 21 | 72,4% | 16,4% | 4,4 |
| cor | subida | 15 | 13 | 2 | 15,4% | 12,6% | 1,2 |
| cor | queda | 25 | 23 | 13 | 56,5% | 18,1% | 3,1 |
| tecido | subida | 31 | 22 | 12 | 54,5% | 11,6% | 4,7 |
| tecido | queda | 54 | 41 | 33 | 80,5% | 19,6% | 4,1 |
| **todos** | **subida** | **77** | **60** | **28** | **46,7%** | **12,5%** | **3,7** |
| **todos** | **queda** | **115** | **93** | **67** | **72,0%** | **18,0%** | **4,0** |

Leitura:
- **Os alertas não são ruído.** Um alerta é 3,7 a 4 vezes mais provável de ser seguido por 4 semanas desviadas no mesmo sentido do que uma semana sem alerta.
- **As quedas persistem mais do que as subidas** (72% contra 47%).
- **Nas cores, as subidas quase não persistem** (*lift* 1,2), o que pede cautela ao usá-las.

**Ressalvas:**
- **Cortes e semanas:** a antecedência vem de médias dos 4 cortes de 2019, sem intervalos de confiança (os IC das diferenças entre modelos estão em §7.6). A persistência usa todas as semanas com *z*-score (de meados de 2018 a fevereiro de 2020), e um episódio que dura várias semanas gera alertas em semanas seguidas, que não são independentes.
- **Persistência não é efeito no negócio:** um alerta persistente não prova que a mudança afetou as vendas.
- **Comparação ex post:** o top-10% de cada corte define-se dentro da coorte, como na métrica `prec_top10` dos modelos. É uma comparação entre ordenações, não uma regra pronta a usar.

### 7.6 Correções da auditoria final e robustez (P-04 a P-06, 2026-12-10)

As correções e as regras de leitura foram registadas antes de correr (`docs/ideias.md`, P-04 a P-07). Correram duas execuções: uma só com a escala do Google Trends (P-04), para isolar o seu efeito, e a final, com todas.

**Antes e depois** (médias dos 4 cortes de 2019; WAPE / Spearman / top-10%):

| Modelo | Antes | Só a P-04 | Final |
|---|---|---|---|
| P_INGENUO_CAT | 0,602 / 0,191 / 0,182 | igual | igual |
| P_M0 | 0,482 / 0,564 / 0,394 | igual | 0,490 / 0,552 / 0,386 |
| P_M1_GT | 0,466 / 0,550 / 0,355 | 0,460 / 0,556 / 0,363 | 0,472 / 0,550 / 0,363 |
| P_M2_TALOES | 0,412 / 0,657 / 0,530 | igual | 0,426 / 0,649 / 0,506 |
| P_M3_TALOES_GT | 0,417 / 0,654 / 0,504 | 0,430 / 0,649 / 0,459 | 0,431 / 0,647 / 0,481 |

- **P-04 (escala do Google Trends, ADR-0021):** na execução só com esta correção, o M0, o M2 e o ingénuo deram previsões, percentis e classes iguais bit a bit, e a previsão por atributo também (126 comparações, diferença máxima 0). Só o M1 e o M3 mudam; a escala com o futuro favorecia o M3.
- **P-05 (H-02):** entre a execução só com a P-04 e a final, a única correção que toca no M0 e no M2 é a H-02. As métricas descem porque as de antes eram otimistas. Os alertas sobem do M0 ao M3 (no M2, de 333 para 387 avaliáveis), com mais cobertura e menos precisão; no ingénuo descem (367 → 259).

**Experiência de robustez (P-06,** `src/analise/experiencia_robustez.py`**).** Avalia os mesmos modelos em 4 cortes de 2018 nunca usados (variante `retroativo_2018`, 1 766 produtos de teste) e acrescenta duas referências sem modelo de *boosting*: a log-linear `R_LOGLINEAR_D14`, log1p(alvo) = *a* + *b* · log1p(talões D1–14), ajustada no treino de cada corte, e a regra `R_REGRA_D14`, que ordena pelos talões D1–14 (*k* = 0). Em 2019 as referências ficam na variante `referencia_2019`. Não mexe nos alertas nem nos dashboards.

Médias dos 4 cortes de 2018 (WAPE / Spearman / top-10%): ingénuo 0,574 / 0,164 / 0,139; M0 0,509 / 0,541 / 0,304; M1 0,502 / 0,543 / 0,320; M2 0,434 / 0,678 / 0,456; M3 0,421 / 0,684 / 0,455; log-linear 0,471 / 0,610 / 0,506; regra — / 0,610 / 0,506. Em 2019, a log-linear dá 0,449 / 0,560 / 0,447. A log-linear e a regra têm o mesmo Spearman e o mesmo top-10%, porque a log-linear é monótona nos talões.

Diferenças entre modelos (`ml.robustez_deteccao`): IC de 95% por *bootstrap* emparelhado por conglomerado (semana de lançamento, dentro de cada corte), 2 000 réplicas, semente 0, método dos percentis.

| Período | a − b | Métrica | Diferença | IC 95% | Cortes a favor de a |
|---|---|---|---|---|---|
| 2018 | M2 − M0 | WAPE | −0,075 | [−0,102; −0,046] | 3 |
| 2018 | M2 − M0 | Spearman | +0,137 | [+0,096; +0,179] | 4 |
| 2018 | M2 − M0 | top-10% | +0,152 | [+0,083; +0,223] | 4 |
| 2018 | M2 − regra | top-10% | −0,051 | [−0,117; +0,022] | 0 |
| 2018 | M2 − regra | Spearman | +0,067 | [+0,032; +0,091] | 4 |
| 2018 | M2 − log-linear | WAPE | −0,037 | [−0,069; −0,002] | 3 |
| 2019 | M2 − M0 | WAPE | −0,064 | [−0,097; −0,041] | 4 |
| 2019 | M2 − M0 | Spearman | +0,097 | [+0,055; +0,132] | 4 |
| 2019 | M2 − M0 | top-10% | +0,120 | [+0,020; +0,203] | 3 |
| 2019 | M1 − M0 | WAPE | −0,018 | [−0,036; −0,002] | 3 |
| 2019 | M3 − M2 | WAPE | +0,005 | [−0,009; +0,019] | 1 |
| 2019 | M2 − regra | top-10% | +0,059 | [−0,022; +0,143] | 3 |
| 2019 | M2 − regra | Spearman | +0,089 | [+0,041; +0,147] | 4 |
| 2019 | M2 − log-linear | WAPE | −0,023 | [−0,055; +0,021] | 3 |

Leituras pelas regras pré-registadas (`ml.robustez_leitura`):

| Regra | Período | Resultado |
|---|---|---|
| P-05: o M2 tem WAPE menor do que o M0 em ≥ 3 de 4 cortes **e** o IC exclui 0 | 2019 | **mantém-se** (4 de 4) |
| P-04: o Google Trends ajuda se o IC excluir 0 a favor em ≥ 2 de 3 métricas | 2019 | **sem ganho consistente** (M1 − M0: 1 de 3; M3 − M2: 0 de 3) |
| H1: o M2 tem WAPE menor do que o M0 em ≥ 3 de 4 cortes | 2018 | **confirmada** |
| H2: o top-10% do M2 é maior do que o da regra sem modelo, com o IC a excluir 0 | 2018 | **refutada** (sentido contrário; o IC inclui 0) |
| O M2 bate a log-linear se tiver WAPE menor em ≥ 3 de 4 cortes | 2018 e 2019 | **bate** nos dois (em 2019, com o IC a incluir 0) |

Leitura:
- **O ganho dos talões sobre o modelo base é robusto:** repete-se em 2018, com o IC a excluir 0 nas três métricas, e em 2019.
- **No top-10%, a vantagem sobre a regra sem modelo não é robusta.** Em 2018, ordenar pelos talões D1–14 põe mais produtos no top-10% real do que o M2 (0,506 contra 0,456), em todos os cortes. Em 2019, o M2 fica à frente, sem significância. O M2 ordena melhor o sortido todo (Spearman, com o IC a excluir 0 nos dois anos) e prevê melhor a quantidade do que a log-linear com os mesmos talões.
- **Consequência:** a antecedência de 14 dias (§7.5) é um resultado dos cortes de 2019. O valor do M2 está na quantidade e na ordenação de todo o sortido; para escolher só os 10% de topo, uma regra simples sobre os talões D1–14 é uma alternativa à altura.

### 7.7 Programa de excelência: modelos guardados e experiências pré-registadas (2026-12-15)

**Modelos guardados (RM9, emenda de 2026-12-15 ao ADR-0010).** A etapa `deteccao` guarda em `modelos/` (fora do Git) os 5 modelos do corte operacional (os 4 HistGradientBoosting e o ingénuo), com o commit, os parâmetros, o SHA-256 do treino e a distribuição fora da dobra; `artefactos.prever` reproduz a previsão, o percentil e a classe sem retreinar, e `python -m src.analise.artefactos` lista e confere os SHA-256. Os resultados não mudaram: no DW principal, a etapa voltou a correr a 2026-12-15 (execução 129) e as tabelas da deteção só mudaram no `execucao_id`.

**Experiências.** Só de leitura, registadas em `docs/ideias.md` antes de correr (P-10 a P-12, P-15, P-17, P-18 e P-21), uma execução cada, com o resumo MD5 das tabelas de resultados igual antes e depois e uma revisão cética. Não substituem os resultados das §7.2 a §7.6, e nenhuma leitura das P-04 a P-07 muda. Os textos abaixo são os que as regras fixaram (`docs/auditoria/2026-12-14-excelencia/resultados_*.md`).

- **P-10, o M2 contra a decisão revelada da empresa (ordenar pelo stock até D+14; `G_referencia_empresa_d14.csv`): confirmada.** «O M2 ordena melhor do que a decisão revelada da empresa, nos dois anos e nas duas métricas: 2018, Spearman: o M2 ordena melhor do que a decisão revelada (diferença +0,100 [IC 95 % +0,062; +0,135]; melhor em 4 de 4 cortes); 2018, precisão no top-10 %: o M2 ordena melhor do que a decisão revelada (diferença +0,110 [IC 95 % +0,037; +0,184]; melhor em 4 de 4 cortes); 2019, Spearman: o M2 ordena melhor do que a decisão revelada (diferença +0,077 [IC 95 % +0,043; +0,116]; melhor em 4 de 4 cortes); 2019, precisão no top-10 %: o M2 ordena melhor do que a decisão revelada (diferença +0,092 [IC 95 % +0,004; +0,184]; melhor em 3 de 4 cortes).» Contexto, sempre ao lado: «Os cortes não são novos: os de 2019 orientaram o desenho e os de 2018 já tinham sido usados na P-06, com o M0 e o M2 publicados. O M2 também usa o stock e as lojas abastecidas entre as suas variáveis, por isso o resultado era o provável; só a ordenação pelo stock é nova. O stock até D+14 inclui reposições das duas primeiras semanas, que já podem reagir às vendas.» Médias da referência: Spearman 0,577 e 0,572, top-10 % 0,345 e 0,414 (2018 e 2019). Descritivo: o M0 fica abaixo da ordenação pelo stock nas 4 células (só no Spearman de 2018 o IC exclui 0).
- **P-11, curva de limiares do produto (`G_curva_limiares_produto.csv`; descritiva):** «Entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 23,4 % a 44,7 %, a cobertura de 84,2 % a 55,3 %, e os produtos marcados de 36,3 % a 12,5 %.» A linha P = 0,90 reproduz a §7.5 (387 alertas, 128 verdadeiros positivos, 33,1 %, 67,4 %). Nenhum limiar é ótimo nem melhor do que o P90, que não muda. No atributo (`G_curva_limiares_atributo.csv`; emenda ao ADR-0023), os alertas persistem mais do que a taxa de base em toda a grelha de |*z*| de 2,00 a 3,50, nos dois sentidos (*lift* mínimo 3,50), e um alerta com |*z*| ≥ 3 persiste mais do que um quase-alerta (subida 46,7 % contra 41,2 %; queda 72,0 % contra 58,6 %); em parte por construção, por isso não mostra que o limiar 3 seja melhor do que outro.
- **P-12, intervalos de previsão empíricos do M2, parte A (`G_intervalos_previsao.csv`):** «Intervalo empírico pelos resíduos fora da dobra, M2 (parte A). O registo já esperava, antes de correr, que em 2019 o intervalo cobrisse menos do que o nominal (as coortes de 2019 venderam mais do que o histórico), e os 8 cortes já tinham servido às métricas pontuais (P-05 e P-06). 2018, intervalo de 80 %: calibrado (cobertura média de 79,8 %; 4 de 4 cortes em [75 %; 85 %]). 2019, intervalo de 80 %: cobre menos do que o nominal (cobertura média de 74,5 %; 2 de 4 cortes em [75 %; 85 %]); das 508 falhas dos 4 cortes, 212 ficam acima e 296 abaixo do intervalo (41,7 % acima): cobre menos, sem assimetria clara: a ligação à deriva não se sustenta. Leitura secundária, intervalo de 95 %: em 2018, calibrado (cobertura média de 94,7 %; 3 de 4 cortes em [92,5 %; 97,5 %]); em 2019, cobre menos do que o nominal (cobertura média de 90,2 %; 2 de 4 cortes na banda); das 204 falhas, 67 ficam acima e 137 abaixo (32,8 % acima): cobre menos, sobretudo por vendas abaixo do intervalo: a deriva de nível não explica a falta de cobertura. A parte B (atributo) não foi executada.» Em 2019, a 80 %, as coberturas por corte são 55,9 %, 77,5 %, 77,8 % e 86,7 % (só descritivo). Os intervalos não vão para o `fact_previsao` nem para os dashboards.
- **P-15, importância por permutação agrupada (descritiva):** «Em 2018 e em 2019, o grupo com maior ΔWAPE média no M2 é o dos talões, e é o mesmo no ΔSpearman.» A ablação já o fazia esperar (WAPE de 2019: 0,490 no M0, 0,449 só com os talões, 0,426 no M2).
- **P-17, sensibilidade aos hiperparâmetros e curva de aprendizagem (descritiva):** a P-05 (2019) e a H1 (2018) são «robustas à configuração» nas 11 configurações (leitura sem IC, mais fraca do que a oficial, que não a substitui); «a H2 fica refutada em todas as configurações»; «o tamanho do treino, sozinho, não explica a H2» (com os tamanhos de 2018, o top-10 % do M2 em 2019 é 0,461, contra 0,447 da regra).
- **P-18, erros por segmento (descritiva, sempre com o n):** só se comentam as ordens que se repetem nos dois anos. No M2, a WAPE por tercil do volume previsto segue T1 > T3 > T2, e o viés T3 > T2 > T1; nas categorias raras no treino (107 produtos de teste em 2018 e 50 em 2019), a WAPE do M2 é maior e o Spearman menor. Nada é causal, e há multiplicidade.
- **P-21, recálculo do alvo e do *bootstrap* por um caminho de código separado (`docs/auditoria/a8_numeros_finais.py`):** A «igual», B «reprodução exata» (o IC de M2 − M0 na WAPE de 2019, −0,064 [−0,097; −0,041], com |Δ| = 0), C «IC estável à semente», D «coerente». Os valores já eram conhecidos, o IC de 2018 não foi refeito, e a verificação não é independente: usa as mesmas definições e foi escrita pelo grupo.

## 8. Sensibilidade (C2)

### 8.1 Data de lançamento: +0 ou +7 dias

| Variante | M0: WAPE / Spearman / top-10% | M2: WAPE / Spearman / top-10% |
|---|---|---|
| **1.ª reposição + 7 dias (oficial)** | 0,490 / **0,552** / **0,386** | 0,426 / **0,649** / **0,506** |
| 1.ª reposição + 0 dias | **0,454** / 0,512 / 0,290 | **0,403** / 0,624 / 0,401 |

Execução final de 2026-12-10. Antes da H-02: oficial 0,482 / 0,564 / 0,394 e 0,412 / 0,657 / 0,530; +0 dias 0,441 / 0,522 / 0,320 e 0,400 / 0,627 / 0,404. O padrão é o mesmo.

**Decisão do grupo (31/10/2026): mantém-se 1.ª reposição + 7 dias, como aproximação operacional (I52).**

A justificação é **metodológica**, baseada na disponibilidade da informação e na definição do processo, e **não no desempenho**:

1. **Disponibilidade:** as reposições são semanais e uma semana só é conhecida quando termina. O primeiro dia em que o sistema pode saber que um produto foi lançado é a segunda-feira seguinte à semana da 1.ª reposição, ou seja, 1.ª reposição + 7 dias.
2. **Coerência do processo:** é o mesmo instante em que começa a janela do par ativo (I51). "Início de vida" tem assim uma única definição em todo o sistema.
3. **Anterioridade:** a regra foi fixada antes desta fase (C2, I22), a partir da análise exploratória ao nível do par.

**Alternativas testadas** (registadas como sensibilidade, **não usadas para decidir**):
- **+0 dias:** os resultados estão na tabela acima. Foram obtidos com os **mesmos cortes de 2019** usados para avaliar os modelos, por isso **não são validação independente** e não podem justificar a escolha.
- **Comparação com o `release_date` (Fase 2):** ao nível do produto, +0 dias coincide mais vezes (55% contra 30%) e, a ±7 dias, as regras são parecidas (86% contra 90%). O `release_date` não é usado nos modelos (C1).

`dim_produto.data_lancamento_ref` **não muda**.

### 8.2 Definição de par ativo (desfasamento × semanas)

| Desfasamento / semanas | 8 | **12** | 16 |
|---|---|---|---|
| 0 dias — cobertura / correlação com a base | 52% / 0,84 | 69% / 0,96 | 79% / 0,95 |
| **7 dias** | 55% / 0,92 | **70% / 1** | 79% / 0,95 |
| 14 dias | 52% / 0,92 | 65% / 0,96 | 73% / 0,90 |

**Leitura:**
- a intensidade (log, atributo × semana) é **robusta** à definição: a correlação com a base é sempre ≥ 0,84, e ≥ 0,95 com 12 semanas;
- com 12 semanas, o desfasamento de 7 dias é o que **mais cobre** as vendas;
- 16 semanas cobrem mais, mas incluem vendas de fim de ciclo e afastam-se da janela do relatório de vendas (12 semanas).

**A base (7 dias, 12 semanas) mantém-se (I51), confirmada pelo grupo.** É uma **aproximação**: serve só de denominador das intensidades, e todas as compras continuam em `fact_compra`. A definição foi fixada a priori (definição B da análise exploratória); a sensibilidade mostra robustez e não foi usada para escolher. Os valores completos, incluindo o MAE do sazonal ingénuo em 2019, estão em `ml.sensibilidade_par_ativo`.

## 9. Factos e tabelas preenchidos (referência 2020-02-24)

| Tabela | Linhas |
|---|---|
| `ml.painel_par_semana` | 4 521 954 |
| `dw.fact_tendencia_atributo` | 13 685 |
| `ml.variaveis_produto_d14` | 5 577 |
| `dw.fact_previsao` (nível produto) | 9 435 |
| `ml.avaliacao_deteccao` | 76 (2 variantes × 5 modelos × 4 cortes de 2019; 7 modelos e referências × 4 cortes de 2018; 2 referências × 4 cortes de 2019) |
| `ml.robustez_deteccao` (P-06) | 28 (diferenças entre modelos com IC) |
| `ml.robustez_leitura` (P-06) | 7 (leituras das regras pré-registadas) |
| `ml.sensibilidade_par_ativo` | 9 |
| `ml.antecedencia_deteccao` (D-03) | 5 (um por modelo) |
| `ml.curva_espera_deteccao` (D-03) | 70 (dias de espera 0 a 69) |
| `ml.persistencia_alertas` (D-03) | 8 (4 tipos × 2 sentidos) |

## 10. Como se evita a informação futura

| Onde | Regra | Teste |
|---|---|---|
| Painel | semanas terminadas (`semana + 7 ≤ ref`); talões `< ref` | nenhuma semana futura; semanas consecutivas a partir da 1.ª reposição + 7 |
| Indicadores | a linha da semana *s* usa talões `< s + 7`, pares e GT de semanas ≤ *s*; *z*-score só com semanas anteriores | **dados reais:** alterar todos os talões, pares e GT a partir de 2019-01-07 não muda nenhuma das 3 000+ linhas anteriores |
| Variáveis D+14 | talões `< origem`; semanas de reposição e de GT terminadas antes da origem; `data_max_informacao < origem` (`CHECK`) | **dados reais:** alterar as reposições ainda não terminadas na origem e os talões posteriores ao período-alvo não muda nenhuma variável nem o alvo; o GT alterado só muda produtos com origem posterior. Os talões **dentro** do período-alvo definem o alvo e não são alterados neste teste; a verificação `docs/auditoria/a7_variaveis_vs_alvo.py` (31/10/2026) altera-os e confirma que o alvo muda (5 463 produtos) e nenhuma variável muda |
| Modelos | treino só com alvos terminados antes do corte; codificação e limiar só com o treino, fora da dobra (H-02) | **dados reais:** mudar os alvos que ainda não tinham terminado no corte não muda nenhuma previsão nem nenhum alerta |
| Dimensões e modelos | sem preço, `release_date`, descontos, pertença ao relatório nem `qualidade_gt` | colunas proibidas ausentes de `ml.variaveis_produto_d14` |

## 11. Talões e relatório nunca se misturam

- **Fonte das unidades:** o painel, os indicadores, as variáveis e o alvo leem apenas `dw.fact_compra` (talões de clientes fidelizados, `NOT cliente_anomalo`).
- **Reconciliação:** um teste confirma que as unidades do painel são exatamente os talões dos pares ativos, e que a soma de `unidades_fidelizadas_ativas` de cada tipo de atributo é igual ao painel agregado.
- **Medidas próprias:** `fact_tendencia_atributo` e `fact_previsao` só têm medidas de talões. Nenhuma tabela da Fase 5 tem colunas do relatório de vendas.

## 12. Testes

### Fase 5 (`tests/test_fase5_analise.py`, 17 rápidos + 1 `completo`)

| Grupo | Testes |
|---|---|
| Funções puras (sintético) | intensidade e crescimento; sem cobertura não há indicadores; *z*-score sinaliza a queda e exige histórico; anti-fuga dos indicadores; janelas e disponibilidade das variáveis D+14; alvo nunca passa de 2020-02-23 |
| **Anti-fuga com dados reais** | indicadores; variáveis D+14; origem móvel |
| DW principal | estrutura (PK, FK, colunas proibidas); painel (semanas consecutivas, zeros, reconciliação com os talões); `fact_tendencia_atributo`; `fact_previsao` (datas, valor real, nível produto); **revalidação**; sensibilidade; **recusas**; **reexecução idempotente** |
| `completo` | **março de 2020** sinalizado como queda anómala (base temporária até 2020-04-27; cerca de 4 min) |

**Resultados (desenvolvimento, Python 3.14 + pandas 3.1.0 + scikit-learn 1.9.1, avisos de descontinuação tratados como erros):**
- **Testes rápidos das Fases 0–5:** 153 passed, sem avisos. A única falha é o teste dos contentores Docker, que não existe no ambiente de desenvolvimento; no computador do grupo esperam-se **154 passed, 7 deselected**.
- **`completo`:** **5/5** (os 4 da Fase 3 e o de março de 2020) em 9 min 57 s, sem avisos.

Os testes rápidos passam a demorar cerca de 5 min. A reexecução idempotente (cerca de 80 s) e a reconciliação do painel (cerca de 40 s) são os mais lentos.

**Avaliação dos alertas (D-03, `tests/test_fase5_alertas.py`, 10/11/2026):**
- **5 unitários com cenários construídos à mão:**
  - curva de espera;
  - antecedência equivalente de dois modelos;
  - precisão e cobertura dos alertas;
  - vendas fora da janela;
  - a linha de base da persistência coincide com a do *z*-score;
  - um degrau persiste, um pico isolado não.
- **2 de integração:** as tabelas novas batem com os alertas de `dw.fact_previsao` e `dw.fact_tendencia_atributo`, e a precisão no top-10% bate com `ml.avaliacao_deteccao`.
- **Idempotência:** o teste de reexecução idempotente passa a comparar também as 3 tabelas novas.
- **Resultado:** 7 passed; `tests/test_fase5_analise.py` sem falhas; `verificar_fase5` 18/18.

### Testes e verificações das fases anteriores (adaptados, sem retirar verificações)

| Ficheiro | Adaptação |
|---|---|
| `test_fase2_dw.py::test_as_cinco_dimensoes_e_so_os_factos_implementados` | `dw` + os 2 factos analíticos; `ml` passa de "vazio" a exatamente as 4 tabelas da Fase 5 (igualdade exata) |
| `test_fase2_dw.py::test_dimensoes_nao_criam_watermarks` | aceita os watermarks `analise.*` |
| `test_fase3_factos.py::test_atualizar_dw_da_fase2_consolida_quarentena` | `--atualizar` de um DW da Fase 2 aplica 06 a 09 |
| `src/utils/verificar_fase4.py` | os scripts 01–07 e os 4 watermarks das cargas têm de estar presentes (antes: igualdade exata, que falharia com 08, 09 e `analise.*`) |

## 13. Limitações

- **Só clientes fidelizados.** As tendências representam a procura dos clientes com cartão (cerca de 84% das unidades nos pares comparáveis). Nunca se reportam totais da empresa.
- **Par ativo aproximado (C2).** A janela de 12 semanas cobre 70% das vendas. A sensibilidade mostra que a intensidade é robusta, mas o denominador continua a ser uma aproximação.
- **Pouco histórico.** Só 2019 tem um ano anterior completo para indicadores homólogos e avaliação, e o *z*-score só existe a partir de junho de 2018.
- **Sem lançamentos depois de 2019-12:** não há alertas "atuais" para 2020 no dataset.
- **Março de 2020 está fora do DW principal** (decisão do grupo, I58): fica documentado como experiência separada numa base temporária (teste `completo`). O DW principal mantém a referência 2020-02-24.
- **Google Trends:** sem valor preditivo consistente. Mantém-se como hipótese testada e indicador descritivo.
- **Métricas da deteção:** são médias de 4 cortes. Desde a P-06, as diferenças entre modelos têm IC de 95% por *bootstrap* por conglomerado, e há 4 cortes de 2018 nunca usados no desenho (§7.6). A Fase 6 acrescentou a vista de avaliação (`vw_avaliacao_modelo`) sobre `fact_previsao` ([`fase6_previsao.md`](fase6_previsao.md)).
- **Previsões pontuais:** o sistema não dá intervalos de previsão. O intervalo empírico da P-12 (§7.7) cobre menos do que o nominal em 2019 e fica fora do `fact_previsao` e dos dashboards.

## 14. Como executar no computador do grupo

```powershell
.venv\Scripts\activate
docker compose --env-file .env -f docker/docker-compose.yml up -d
python -m src.bootstrap.criar_dw --atualizar
python -m src.main_analise --etapa todas --data-referencia 2020-02-24      # cerca de 8 min (470 s a 2026-12-10)
python -m src.utils.verificar_fase5                                        # esperado: 18/18
python -m src.analise.experiencia_robustez --data-referencia 2020-02-24   # P-06, cerca de 3 min (§7.6)
python -m pytest -m "not lento and not completo"                          # esperado: 390 passed, 11 deselected (2026-12-10)
# opcional (cerca de 4 min, base temporária): python -m pytest tests/test_fase5_analise.py -m completo
```

Nenhum destes comandos altera `visuelle_origem`, os CSV ou os factos das Fases 3 e 4.

## 15. Notas para o relatório

- **Requisitos do enunciado:**
  - métricas de **crescimento** (homólogo, momentum) e **aceleração**;
  - identificação de **situações extraordinárias** (*z*-score robusto, validado com a quebra de março de 2020);
  - **aprendizagem automática** com avaliação temporal (origem móvel) e várias métricas.
- **Metodologia:**
  - separação entre painel regenerável (`ml`) e factos publicados (`dw`);
  - denominador de pares ativos para separar procura de sortido;
  - prevenção de fuga de informação demonstrada com testes de perturbação sobre dados reais.
- **Análise crítica:**
  - o sinal precoce útil está nos talões;
  - o Google Trends não ajuda;
  - o preço não foi usado por depender da seleção;
  - a aproximação da data de lançamento foi avaliada com dois desfasamentos.
