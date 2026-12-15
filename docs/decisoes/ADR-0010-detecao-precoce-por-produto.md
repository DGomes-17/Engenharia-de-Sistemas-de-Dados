# ADR-0010 — Deteção precoce por produto aos 14 dias (HistGradientBoosting) e alerta pelo percentil 90 das previsões fora da dobra do treino

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08, completado com a decisão D-03) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I53, I55, I56, I73); a medição da D-03 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-10 (D-03):** A auditoria deixou duas perguntas em aberto: quanto tempo a deteção poupa e se os alertas acertam. A D-03 mediu as duas (`docs/fase5_analise.md` §7.5); os resultados estão em «Validação» e nas respostas do júri.

> **Emenda de 2026-12-10 (auditoria final; P-05 em `docs/ideias.md`), aceite pelo grupo.** A dívida H-02 e o achado ML-10 foram corrigidos no código (`src/analise/deteccao_precoce.py`):
> - **Codificação dos atributos fora da dobra.** O treino é partido em 5 dobras, com semente fixa. Cada produto do treino recebe a média de log1p(alvo) das outras dobras; antes recebia a média de todo o treino, que incluía o seu próprio alvo. O teste continua a receber a média de todo o treino.
> - **Limiar P90 e percentil do alerta tirados de previsões fora da dobra.** Cada produto do treino é previsto por modelos treinados sem a sua dobra, com a codificação refeita nessas dobras: é a previsão que teria como produto novo. Antes, saíam das previsões dentro da amostra, que são otimistas.
> - **RM9.** O P_M2_TALOES do corte operacional fica guardado em `modelos/` (joblib, fora do Git), com o limiar, a codificação e um JSON de metadados com o SHA-256 (`src/analise/artefactos.py`). O artefacto não tem dados de clientes.
> - **Alternativas rejeitadas:**
>   - suavização para a média global: reduz o viés mas não o elimina;
>   - um conjunto de validação separado no tempo: tira ao treino os produtos mais recentes, que são os mais informativos.
> - **Custo:** 5 treinos extra por modelo e por corte. A variante «lançamento + 0 dias» só calcula métricas, por isso não os faz.
> - **Testes:** `tests/unitarios/test_deteccao_fora_da_dobra.py`, com 11 testes:
>   - o próprio alvo não muda a codificação do produto (o código anterior falhava este teste);
>   - mudar os alvos de uma dobra não muda as previsões fora da dobra dessa dobra;
>   - as previsões são determinísticas;
>   - o artefacto guardado reproduz as previsões;
>   - o modelo operacional fica guardado mesmo sem lançamentos depois do corte (commit 3766747, acrescentado depois desta emenda).
>
> **Resultado (execução final de 2026-12-10):** os números desta página são os novos. A regra pré-registada na P-05 mantém-se: o M2 tem WAPE menor do que o M0 nos 4 cortes de 2019, e o IC de 95 % da diferença exclui 0 (−0,064 [−0,097; −0,041]). As métricas descem porque as de antes eram otimistas: no M2, WAPE 0,412 → 0,426, top-10 % 0,530 → 0,506, precisão dos alertas 37,5 % → 33,1 %, antecedência 17 → 14 dias. O título passou a dizer «fora da dobra».

> **Emenda de 2026-12-10 (auditoria final; ML-04, P-06):** a resposta do júri sobre o HistGradientBoosting dizia que «a regressão linear foi a referência implícita pelo M0», mas o M0 também é um HistGradientBoosting e não havia regressão linear no código; foi corrigida. A P-06 (`docs/ideias.md`) acrescenta, numa experiência isolada (`src/analise/experiencia_robustez.py`, tabelas `ml.robustez_deteccao` e `ml.robustez_leitura`), os 4 cortes de 2018 (variante `retroativo_2018`), a referência log-linear R_LOGLINEAR_D14 e IC de 95 % por bootstrap por conglomerado (semana de lançamento), com as regras de leitura pré-registadas. **Resultados (2026-12-10):** H1 confirmada (em 2018, o M2 bate o M0 na WAPE, −0,075 [−0,102; −0,046], no Spearman e no top-10 %, com o IC a excluir 0); **H2 refutada** (em 2018, a regra sem modelo fica à frente do M2 no top-10 %: 0,506 contra 0,456, −0,051 [−0,117; +0,022], 0 de 4 cortes); o M2 bate a log-linear na WAPE em 3 de 4 cortes em 2018 e em 2019. Detalhe em `docs/fase5_analise.md` §7.6.

> **Emenda de 2026-12-15 (programa de excelência, E02):** o relatório junta as decisões de modelação numa tabela (cap. 7, §7.5, «Decisões de modelação»). Pormenores que este ADR não dizia, confirmados no código e no ambiente (scikit-learn 1.9.1):
> - **HGB e LightGBM:** a documentação do scikit-learn diz que o `HistGradientBoostingRegressor` se inspira no LightGBM, por isso o LightGBM não seria outra família. Não foi testado.
> - **Hiperparâmetros:** `max_iter=300`, `learning_rate=0.05`, `random_state=0` e os restantes por omissão (`PARAMETROS_HGB`), os do teste 2a da análise exploratória, numa só configuração, sem procura de hiperparâmetros. A paragem antecipada (`early_stopping='auto'`) só atua com mais de 10 000 exemplos, e o treino tem no máximo 4 789 produtos (Anexo G, Tabela G.1): as 300 iterações correm sempre.
> - **Alvo em log1p:** o `expm1` da previsão aproxima a mediana, não a média, e só se o erro em log for simétrico; não há correção de viés. A alternativa sem transformação não foi testada.
> - **Codificação pela média do alvo** (Micci-Barreca, 2001, que a propõe com suavização para a média global): vem do teste 2a. As categóricas nativas do HGB e o *one-hot* não foram testados.
> - **Classificador «top-10 % sim/não»:** não testado; perderia a quantidade prevista e a ordenação do sortido.
> - **«O M2 é só os talões?»** Nos cortes de 2019, a WAPE passa de 0,490 (M0) para 0,449 (log-linear, só os talões D1–14) e 0,426 (M2); em 2018, de 0,509 para 0,471 e 0,434. Os talões fazem mais de metade da descida; o resto mistura o HGB e as outras variáveis.

> **Emenda de 2026-12-15 (programa de excelência, E14):** fonte para a H-02. A codificação pela média do alvo calculada com o alvo do próprio exemplo é uma fuga do alvo: a variável do treino traz o alvo, e a relação aprendida não se repete num produto novo (Prokhorenkova et al., 2018, §3.2). A correção fora da dobra segue a ideia geral do artigo, calcular a estatística de cada exemplo sem o seu alvo. Não é perfeita: num valor de categoria, cor ou tecido com poucos produtos, as 5 dobras aproximam-se de deixar de fora só o próprio produto, que o artigo mostra não chegar. As estatísticas ordenadas do CatBoost, a alternativa do artigo, não foram testadas.

> **Emenda de 2026-12-15 (programa de excelência; RM9):** o RM9 passa a cobrir os 5 modelos que pontuariam um produto novo, e não só o P_M2_TALOES. A etapa `deteccao` guarda em `modelos/` (fora do Git) os 4 HistGradientBoosting (P_M0, P_M1_GT, P_M2_TALOES e P_M3_TALOES_GT) e o ingénuo da categoria (P_INGENUO_CAT) do corte operacional (`artefactos.guardar_corte`). Cada artefacto leva a codificação, o limiar e as previsões fora da dobra do treino, ordenadas, e `artefactos.prever` reproduz a previsão, o percentil e a classe sem retreinar. O ingénuo não tem modelo: usa a média de log1p(alvo) da categoria e, numa categoria nova, a média global. O JSON de cada artefacto passa a registar o commit (`git rev-parse HEAD`) e se havia alterações por gravar (nulos fora do Git), os parâmetros (`PARAMETROS_HGB`, `K_DOBRAS`, `SEMENTE_DOBRAS` e `PERCENTIL_ALERTA`; no ingénuo, só os três últimos), o SHA-256 da matriz de treino (colunas usadas e alvo) e o tamanho e o SHA-256 da distribuição fora da dobra. Cada gravação acrescenta uma linha a `modelos/registo.jsonl`, o registo de versões. `python -m src.analise.artefactos` lista os artefactos e recusa a lista se algum SHA-256 não bater. A linha «RM9» da emenda de 2026-12-10 lê-se com esta.
> - **O que não se guarda, e porquê:** os modelos das dobras (cerca de 100 por execução; para o percentil chega a distribuição fora da dobra); os dos cortes de avaliação (são determinísticos, e as previsões já estão no `dw.fact_previsao`, com o modelo e a execução, RM6); os da previsão por atributo (as regressões e o ETS reajustam-se em cada origem, por isso não há um artefacto reutilizável).
> - **Os resultados não mudam:** o treino é o mesmo. `deteccao_precoce` só acrescenta ao resultado de cada corte as previsões fora da dobra, que já calculava para o limiar, e o SHA-256 do treino. As tabelas `ml` e o `dw.fact_previsao` saem só das previsões e das métricas. Um teste com dados sintéticos confirma-o. Uma comparação do código anterior com o novo, com `max_iter = 300`, deu previsões, métricas e limiares iguais bit a bit. No DW principal, a etapa voltou a correr a 2026-12-15 (execução 129): as tabelas da deteção só mudaram no `execucao_id`.
> - **Versões:** o ficheiro chama-se pela base, pelo modelo e pela data de referência. Repetir a etapa com a mesma data substitui-o; o registo guarda os metadados da versão substituída, mas não o ficheiro. Retreinar com os mesmos dados dá o mesmo ficheiro, byte a byte, por isso uma repetição tem o mesmo SHA-256 no registo e só um modelo diferente tem outro.
> - **Alternativas rejeitadas:** uma tabela `ml.registo_modelos` com um script SQL novo (mudava a contagem de scripts e o lote ao vivo da demonstração, e uma transação desfeita apagava a linha mas deixava o ficheiro); a distribuição fora da dobra no JSON (o JSON não está coberto pelo SHA-256); não fazer (o M0, o M1, o M3 e o ingénuo tinham de ser retreinados, e o artefacto não dizia com que código, parâmetros e dados tinha sido treinado).
> - **Limites:** no DW principal, o corte operacional não tem produtos, porque o Visuelle 2.0 acaba em 2019: os modelos guardados servem produtos de uma origem futura. O M1 e o M3 precisam do Google Trends, que acaba em 2019-12-16. Os ficheiros continuam a ser escritos dentro da transação da etapa: se ela falhar depois, ficam com o `execucao_id` de uma execução marcada «falha». É de rever se a deteção passar a correr agendada (RO7). O `sha256_treino` depende da versão do pandas, que fica registada no JSON.
> - **Testes:** 10 novos em `tests/unitarios/test_deteccao_fora_da_dobra.py`, vistos primeiro a falhar. Cobrem o seguinte: cada artefacto reproduz previsões, percentis e classes, e pontuar não treina nada; o ingénuo pontua sem modelo; os metadados ligam o artefacto ao commit, aos parâmetros e ao treino; o estado do Git, também com nomes de ficheiro acentuados (UTF-8); o registo de versões e a recusa de artefactos alterados; metadados ou linhas do registo ilegíveis dão RECUSADO com o nome do ficheiro; guardar não muda as previsões nem as métricas; o corte operacional sem lançamentos (o caso do DW principal); o comando de listagem.
> - **Estado do RM9:** implementado para os modelos de produto do corte operacional. O âmbito escreve-se sempre: a previsão por atributo e os cortes de avaliação não têm artefacto, pelas razões acima.

> **Emenda de 2026-12-15 (programa de excelência; resultados das P-10, P-11, P-12 e P-21):** quatro experiências só de leitura, registadas em `docs/ideias.md` antes de correr. A leitura de cada uma saiu mecanicamente da regra registada e foi confirmada por uma revisão cética; o resumo MD5 das tabelas de resultados ficou igual antes e depois. Não substituem os resultados principais (P-04 a P-07), e a decisão deste ADR não muda. Os textos abaixo são os que as regras fixaram (`docs/auditoria/2026-12-14-excelencia/resultados_*.md`).
> - **P-10, o M2 contra a decisão revelada da empresa (ordenar pelo stock até D+14): confirmada.** «O M2 ordena melhor do que a decisão revelada da empresa, nos dois anos e nas duas métricas: 2018, Spearman: o M2 ordena melhor do que a decisão revelada (diferença +0,100 [IC 95 % +0,062; +0,135]; melhor em 4 de 4 cortes); 2018, precisão no top-10 %: o M2 ordena melhor do que a decisão revelada (diferença +0,110 [IC 95 % +0,037; +0,184]; melhor em 4 de 4 cortes); 2019, Spearman: o M2 ordena melhor do que a decisão revelada (diferença +0,077 [IC 95 % +0,043; +0,116]; melhor em 4 de 4 cortes); 2019, precisão no top-10 %: o M2 ordena melhor do que a decisão revelada (diferença +0,092 [IC 95 % +0,004; +0,184]; melhor em 3 de 4 cortes).» O que já se sabia: «Os cortes não são novos: os de 2019 orientaram o desenho e os de 2018 já tinham sido usados na P-06, com o M0 e o M2 publicados. O M2 também usa o stock e as lojas abastecidas entre as suas variáveis, por isso o resultado era o provável; só a ordenação pelo stock é nova. O stock até D+14 inclui reposições das duas primeiras semanas, que já podem reagir às vendas.» A célula de 2019 no top-10 % passa com margem pequena (limite inferior +0,0039). Descritivo: o M0 fica abaixo da ordenação pelo stock nas 4 células (só no Spearman de 2018 o IC exclui 0). CSV: `G_referencia_empresa_d14.csv`.
> - **P-11, curva de limiares (descritiva):** «Entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 23,4 % a 44,7 %, a cobertura de 84,2 % a 55,3 %, e os produtos marcados de 36,3 % a 12,5 %.» A linha P = 0,90 reproduz a oficial (387 alertas, 33,1 %, 67,4 %). Nenhum limiar é ótimo nem melhor do que o P90, que não muda: escolher outro agora seria escolher pelo teste. CSV: `G_curva_limiares_produto.csv` (a parte do atributo está na emenda ao ADR-0023).
> - **P-12, intervalos de previsão empíricos do M2 (parte A):** «Intervalo empírico pelos resíduos fora da dobra, M2 (parte A). O registo já esperava, antes de correr, que em 2019 o intervalo cobrisse menos do que o nominal (as coortes de 2019 venderam mais do que o histórico), e os 8 cortes já tinham servido às métricas pontuais (P-05 e P-06). 2018, intervalo de 80 %: calibrado (cobertura média de 79,8 %; 4 de 4 cortes em [75 %; 85 %]). 2019, intervalo de 80 %: cobre menos do que o nominal (cobertura média de 74,5 %; 2 de 4 cortes em [75 %; 85 %]); das 508 falhas dos 4 cortes, 212 ficam acima e 296 abaixo do intervalo (41,7 % acima): cobre menos, sem assimetria clara: a ligação à deriva não se sustenta. Leitura secundária, intervalo de 95 %: em 2018, calibrado (cobertura média de 94,7 %; 3 de 4 cortes em [92,5 %; 97,5 %]); em 2019, cobre menos do que o nominal (cobertura média de 90,2 %; 2 de 4 cortes na banda); das 204 falhas, 67 ficam acima e 137 abaixo (32,8 % acima): cobre menos, sobretudo por vendas abaixo do intervalo: a deriva de nível não explica a falta de cobertura. A parte B (atributo) não foi executada.» Duas leituras ficam perto de um limite da regra e publicam-se como saem (74,45 % contra 75 %; 67 contra 68 falhas). Os intervalos ficam num CSV (`G_intervalos_previsao.csv`) e não vão para o `fact_previsao` nem para os dashboards: o sistema continua a dar previsões pontuais.
> - **P-21, recálculo do alvo e do *bootstrap* por um caminho de código separado (`docs/auditoria/a8_numeros_finais.py`, SQL e NumPy, sem `src.analise`):** A «igual» (o alvo, em 9 435 linhas de `dw.fact_previsao` e 5 577 produtos), B «reprodução exata» (o IC de M2 − M0 na WAPE de 2019, −0,064 [−0,097; −0,041], com |Δ| = 0), C «IC estável à semente» (limite superior abaixo de 0 nas sementes 1 a 20; descritiva) e D «coerente» (as 28 linhas de `ml.robustez_deteccao`). Os valores já eram conhecidos, e o IC de 2018 não foi refeito, porque as previsões de 2018 não estão no DW. Não é uma verificação independente: usa as mesmas definições e foi escrita pelo grupo. Nenhum número publicado muda.

## Contexto

O entregável 7 pede modelos de aprendizagem máquina para a deteção precoce de tendências de aquisição. No Visuelle cada produto vende cerca de 12 semanas; a análise exploratória mostrou que as vendas dos primeiros 14 dias melhoram muito a previsão do resto do ciclo, e que o Google Trends não ajuda.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Regressão HistGradientBoosting aos 14 dias do lançamento (alvo: unidades dos dias 14–83), alerta «aceleração forte» se a previsão ≥ percentil 90 das previsões do treino (fora da dobra desde 2026-12-10)** — *escolhida* | sinal real e forte (talões D1–14); conhecido na data do alerta; avaliado com origem móvel | é sucesso de produto, não «tendência emergente» de atributo; antecedência fixa por desenho; limiar calculado dentro da amostra até à emenda de 2026-12-10 |
| B. Classificador «atributo emergente nas próximas 4–8 semanas» (rótulo por limiar de crescimento) | corresponde à leitura literal de «tendência» | rótulo arbitrário; poucas séries; sem certeza de bater o sazonal ingénuo |
| C. Só deteção de anomalias (z-score, Isolation Forest) | simples | deteta o extraordinário, não antecipa |
| Não fazer | — | não cumpre o entregável 7 |

## Decisão e trade-off

Opção A: um sinal preditivo comprovado (WAPE 0,490 → 0,426 do M0 para o M2, com o IC de 95 % da diferença a excluir 0, em 2019 e nos cortes de 2018) acima da leitura literal de «tendência». O limiar do alerta é conhecido na origem, ao contrário de um top-10% da coorte. Ao nível do atributo, o sistema mantém a deteção de subidas e quedas anómalas pelo *z*-score, que a D-03 também avaliou.

## Consequências

- **Mais fácil:**
  - alertas acionáveis por produto aos 14 dias;
  - avaliação clara: WAPE, Spearman, precisão no top-10%, precisão e cobertura dos alertas, e a antecedência equivalente medida pela D-03.
- **Mais difícil:** a taxa de alertas varia por corte (no M2, de 11,5 % a 30 %).
- **Dívida aceite:**
  - o limiar era calculado sobre as previsões do treino dentro da amostra (achado H-02): dívida paga a 2026-12-10, com o limiar e a codificação fora da dobra;
  - a antecedência é uma média dos 4 cortes de 2019, que não são independentes, e não tem intervalo de confiança próprio: os 14 dias são o critério estrito e, na prática, 11 a 14 dias; como a regra em *k* = 0 é a `R_REGRA_D14` da P-06, com a mesma média dos 4 cortes, o IC da diferença M2 − regra no top-10 % de 2019 (+0,059 [−0,022; +0,143]) põe em 0 dias o limite inferior de um IC de 95 % da antecedência; nos cortes de 2018, a regra sem modelo já fica à frente do M2 no top-10 % (H2 refutada), por isso a antecedência não é uma propriedade estável;
  - as subidas das cores quase não persistem (*lift* 1,2), por isso valem pouco como alerta.

## Validação

- **Avaliação dos modelos:** 4 cortes trimestrais de 2019, com treino só com alvos terminados (`ml.avaliacao_deteccao`, dashboard 2, testes da Fase 5).
- **Antecedência equivalente** (D-03, `ml.antecedencia_deteccao` e `ml.curva_espera_deteccao`): são os dias de vendas que uma regra sem modelo (ordenar pelas vendas desde o lançamento) tem de esperar para igualar a precisão no top-10% do modelo. Com os talões D1–14, essa regra tem 0,447.

| Modelo | Precisão no top-10% | Antecedência equivalente | Precisão dos alertas | Cobertura dos alertas |
|---|---|---|---|---|
| P_M2_TALOES | 0,506 | **14 dias** | 33,1% | 67,4% |
| P_M3_TALOES_GT | 0,481 | 8 dias | 33,1% | 67,9% |
| P_M0, P_M1_GT e ingénuo | 0,386; 0,363; 0,182 | 0 | 20,3%; 21,7%; 20,8% | 64,2%; 58,9%; 28,4% |

Execução final de 2026-12-10. Antes da H-02: M2 0,530, 17 dias, 37,5% e 65,8%; M3 0,504, 11 dias, 36,7% e 66,8%.

- **Robustez (P-06, `ml.robustez_deteccao` e `ml.robustez_leitura`):** IC de 95 % por *bootstrap* emparelhado por conglomerado (semana de lançamento), 2 000 réplicas, semente 0.

| Período | Comparação | Diferença | IC 95 % | Leitura |
|---|---|---|---|---|
| 2019 | M2 − M0, WAPE | −0,064 | [−0,097; −0,041] | P-05 mantém-se (4 de 4 cortes) |
| 2018 | M2 − M0, WAPE | −0,075 | [−0,102; −0,046] | H1 confirmada (3 de 4 cortes) |
| 2018 | M2 − regra sem modelo, top-10 % | −0,051 | [−0,117; +0,022] | H2 refutada (0 de 4 cortes) |
| 2019 | M2 − regra sem modelo, top-10 % | +0,059 | [−0,022; +0,143] | a favor do M2, sem significância |
| 2018 | M2 − log-linear, WAPE | −0,037 | [−0,069; −0,002] | o M2 bate-a (3 de 4 cortes) |
| 2019 | M2 − log-linear, WAPE | −0,023 | [−0,055; +0,021] | o M2 bate-a (3 de 4 cortes), sem significância |

- **Persistência dos alertas por atributo** (D-03, `ml.persistencia_alertas`):
  - 72% das quedas e 47% das subidas mantêm-se nas 4 semanas seguintes;
  - nas semanas sem alerta, as taxas são de 18% e 12,5%, o que dá um *lift* de 4,0 e 3,7;
  - a exceção são as subidas das cores, com *lift* 1,2.
- **Testes:**
  - `tests/test_fase5_alertas.py` (7 testes, 5 unitários com cenários calculados à mão);
  - a reexecução idempotente da Fase 5, que compara também as tabelas novas;
  - `verificar_fase5` 18/18.

## Como explicar ao professor

Num retalhista de moda rápida, a decisão crítica é reforçar ou não um produto logo no início da sua vida. O nosso modelo olha para as primeiras duas semanas de vendas, para a distribuição pelas lojas e para os atributos, e prevê quanto o produto vai vender nas dez semanas seguintes. Se a previsão está entre as 10% mais altas do histórico, emite um alerta. Os alertas acertam em cerca de 33% dos casos e apanham dois terços dos produtos que acabam no topo, contra 10% ao acaso. Medimos também o tempo que isto poupa: nos cortes de 2019, ao dia 14, o modelo ordena os produtos tão bem como quem esperasse mais 14 dias de vendas. Num período nunca usado, 2018, o ganho sobre o modelo sem talões repete-se, mas no top-10 % uma regra simples sobre os mesmos talões fica à frente, e dizemo-lo.

## Perguntas prováveis do júri

- **P:** Isto é deteção de tendências ou previsão de vendas? — **R:** É deteção precoce ao nível do produto: identificar, aos 14 dias, os produtos que vão acelerar. Ao nível do atributo, o sistema deteta subidas e quedas anómalas, e esses alertas mantêm-se 3,7 a 4 vezes mais do que a taxa de base.
- **P:** Com quanta antecedência? — **R:** O alerta sai ao dia 14 e refere-se aos dias 14 a 83. Face à alternativa sem modelo, nos cortes de 2019, o M2 poupa 14 dias: ao dia 14 acerta tanto como esperar até ao dia 28 e ordenar os produtos pelas vendas. É uma estimativa pontual: na prática, 11 a 14 dias, e, como o IC da diferença para a regra inclui o 0, um IC de 95 % começaria em 0 dias. Nos cortes de 2018 não poupa: a regra já fica à frente no dia 14.
- **P:** Então o modelo não serve sem os talões? — **R:** Exato. O M0 e o M1, sem os talões D1–14, ficam abaixo de ordenar por esses talões. O valor vem dos talões, combinados com os atributos e o abastecimento.
- **P:** A H2 foi refutada. Para que serve então o M2? — **R:** Em 2018, ordenar só pelos talões D1–14 pôs mais produtos no top-10 % real do que o M2 (0,506 contra 0,456, sem significância), e em 2019 foi o contrário. O que se repete nos dois anos, com o IC a excluir 0, é o M2 bater o M0 e ordenar melhor o sortido todo (Spearman +0,067 em 2018 e +0,089 em 2019 face à regra). O valor do M2 está na quantidade prevista e na ordenação de todos os produtos; para escolher só o topo, a regra simples é uma alternativa à altura. As hipóteses foram registadas antes de ver os resultados, e publicamos também esta.
- **P:** Porque HistGradientBoosting? — **R:** Lida com variáveis heterogéneas e não lineares sem pré-processamento pesado, corre em CPU em segundos e foi o modelo da análise exploratória. O M0 é a referência sem talões. Com os talões D1–14 há duas referências simples: a regra sem modelo da D-03 em *k* = 0, que ordena os produtos por esses talões (precisão no top-10 % de 0,447), e, desde a auditoria final, a referência log-linear R_LOGLINEAR_D14, log1p(alvo) = *a* + *b* · log1p(talões D1–14), ajustada no treino de cada corte, que também dá WAPE (`src/analise/experiencia_robustez.py`). Antes disso não houve regressão linear.

## Gatilhos de revisão

- Um novo período de avaliação independente (os cortes de 2019 não o são). Os 4 cortes de 2018 da P-06 foram o primeiro (2026-12-10): H1 confirmada e H2 refutada. Se outro período confirmar que a regra sem modelo iguala o M2 no top-10 %, os alertas podem passar a usar a regra, que é mais simples de explicar.
- Um pedido do docente para a leitura literal de «tendência» por atributo (opção B).

## Referências

`src/analise/deteccao_precoce.py`; `src/analise/variaveis.py`; `src/analise/avaliacao_alertas.py`; `database/dw/13_avaliacao_alertas.sql`; `src/analise/experiencia_robustez.py`; `docs/fase5_analise.md` §7.4–7.6; `docs/decisoes.md` (I53, I55, I56, I73); `docs/auditoria_fase8.md` §2.8.

Micci-Barreca, D. (2001). A preprocessing scheme for high-cardinality categorical attributes in classification and prediction problems. *ACM SIGKDD Explorations Newsletter*, *3*(1), 27–32. https://doi.org/10.1145/507533.507538

Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A. V., & Gulin, A. (2018). CatBoost: Unbiased boosting with categorical features. Em S. Bengio, H. Wallach, H. Larochelle, K. Grauman, N. Cesa-Bianchi, & R. Garnett (Eds.), *Advances in Neural Information Processing Systems 31* (pp. 6638–6648). Curran Associates. https://proceedings.neurips.cc/paper_files/paper/2018/hash/14491b756b3a51daac41c24863285549-Abstract.html
