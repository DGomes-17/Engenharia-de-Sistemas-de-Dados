# P-12 (E34) — Intervalos de previsão empíricos do M2, com cobertura medida: resultados

Experiência pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)», registo
P-12 e «Regras comuns às P-11, P-12 e P-14 a P-18»; commits `8abf2e7` e `e722cf5`). Código:
`src/analise/experiencia_intervalos.py`; testes: `tests/unitarios/test_experiencia_intervalos.py` (unitários, dados
sintéticos) e `tests/test_experiencia_intervalos_dw.py` (integração, só leitura).

O registo já dizia, antes de correr, que se espera em 2019 uma cobertura abaixo da nominal (as coortes de 2019 venderam
mais do que o histórico, e o viés global do produto é negativo): a expectativa não é cega. Os 8 cortes já serviram para
as métricas pontuais (P-05 e P-06), e o resultado não é uma validação independente.

## Decisões de interpretação, tomadas antes de correr com os dados reais

Esta secção foi escrita e registada no Git antes da primeira execução com os dados do DW. O código e os testes só
tinham corrido com dados sintéticos; com os dados reais só se tinham feito duas consultas de contagem (linhas do M2 em
`dw.fact_previsao` por corte, e `n_treino`/`n_teste` de `ml.avaliacao_deteccao`), para confirmar que só há previsões
oficiais do M2 nos 4 cortes de 2019 (537, 524, 486 e 340 produtos; 2 sem alvo no corte de 2019-10-01). Nenhum destes
pontos muda o desenho registado: são leituras de passagens que o registo deixa abertas.

1. **Parte B (atributo).** O registo diz que é opcional («só depois de fechada a parte A; se não correr, o relatório diz
   "não executada"»). Não se executa: o relatório diz «não executada». Não é um desvio.
2. **Cobertura média.** Média aritmética simples das coberturas dos 4 cortes de cada período (sem pesos por *n*),
   calculada com frações exatas (contagens inteiras) para a comparação com as bandas. As bandas são fechadas:
   [75 %; 85 %] no intervalo de 80 % e [92,5 %; 97,5 %] no de 95 %. Um ponto em cima do limite conta como dentro.
3. **Ligação à deriva.** Só quando a classe é «cobre menos», com as falhas dos 4 cortes juntas (contagens somadas). Os
   limites são fechados e exatos: acima/total ≥ 2/3 dá a frase das vendas acima; acima/total ≤ 1/3 dá a das vendas
   abaixo; entre os dois, a frase sem assimetria. A mesma regra aplica-se ao intervalo de 95 % («a mesma regra, com a
   banda [92,5 %; 97,5 %]»), como leitura secundária.
4. **Produtos sem alvo.** Os limites calculam-se para todos os produtos do teste, mas as métricas usam só os que têm
   `alvo_d14_d84` (no corte de 2019-10-01, 338 de 340).
5. **Fatores e^q.** Publicam-se e^{q_inf} e e^{q_sup} de cada corte e nível. Como o intervalo se constrói em log1p, o
   fator é exato para 1 + ŷ e aproximado para ŷ quando ŷ é pequeno.
6. ***Interval score* relativo.** Média do IS no corte dividida pela média de y dos produtos com alvo desse corte.
7. **Verificações antes de ler.** (a) 2019: as previsões pontuais do M2 recalculadas são iguais às de
   `dw.fact_previsao` com diferença absoluta máxima ≤ 1e-9 (o limite registado), sem produtos em falta de nenhum dos
   lados; (b) 2019: a classe ŷ ≥ `np.quantile(previsões fora da dobra, 0.9)` é igual a `classe_alerta` em todos os
   produtos; (c) 2018: `n_teste`, WAPE, Spearman, precisão no top-10 %, sMAPE e RMSE do M2 recalculados são iguais aos
   de `ml.avaliacao_deteccao`, variante `retroativo_2018`, com diferença absoluta ≤ 1e-9 (a tolerância de
   `experiencia_robustez.py`). Se alguma falhar, o script não grava o CSV nem aplica a leitura, e o resultado fica por
   ler até se perceber a causa.
8. **Resumo MD5 (regras comuns).** Por tabela, uma consulta SELECT:
   `SELECT count(*), md5(coalesce(string_agg(t::text, E'\n' ORDER BY t::text), '')) FROM <tabela> t` (linha inteira,
   independente da ordem física). O resumo global é o MD5 das linhas `tabela;linhas;md5`, calculado em Python. O script
   regista-o no início (antes de ler as variáveis) e no fim (depois de calcular tudo), numa ligação com
   `default_transaction_read_only=on`.
9. **Formato do CSV.** Como os `G_*.csv`: cabeçalho, vírgula, fim de linha LF, reais com a representação mais curta e
   exata (precisão total). Ficheiro: `docs/relatorio/anexos/repositorio/G_intervalos_previsao.csv`.
10. **Ambiente de execução.** A execução real corre com o ambiente por omissão (sem `OMP_NUM_THREADS`), como a análise
    oficial, para que as previsões do HistGradientBoosting sejam as mesmas. Os testes unitários, só com dados
    sintéticos, podem correr com `OMP_NUM_THREADS=1` (a máquina estava partilhada por várias execuções em paralelo).
11. **Modelo.** A leitura de `dw.fact_previsao` junta `dw.dim_modelo` com `codigo = 'P_M2_TALOES'` e
    `nivel = 'produto'`, e `atributo_key = -2` (o membro «não aplicável» do nível produto).

### Testes vistos a falhar (retoma)

O trabalho foi interrompido por limite de utilização depois de escrito o código e os testes, e antes de qualquer commit
e de qualquer execução com os dados reais (não havia CSV gravado). Na retoma, antes de correr com os dados do DW, os
testes unitários correram contra um esqueleto do módulo, com as mesmas constantes e o corpo de cada função substituído
por `raise NotImplementedError`: 23 falharam e 1 passou (`test_desenho_registado`, que só confere as constantes do
desenho, mantidas no esqueleto). Com o módulo completo, passam todos.

## Execução

- **Comando** (Git Bash, na raiz do worktree, com o DW a correr):
  `env -u OMP_NUM_THREADS PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe -m src.analise.experiencia_intervalos`
  (`PYTHONIOENCODING` só muda a codificação da saída no ecrã; o comando correu dentro de `time`).
- **Data:** 2026-12-15, das 03:41:29 às 05:25:32 (UTC). Uma só execução com os dados reais.
- **Commit:** `41aebfd` (ramo `exp-intervalos`), com a árvore de trabalho limpa; a única alteração depois da execução
  é o CSV gravado.
- **Tempo de execução:** 6210 s (104 min), numa máquina partilhada com várias outras execuções em paralelo; o tempo
  não mede o custo do método.
- **Saída:** `docs/relatorio/anexos/repositorio/G_intervalos_previsao.csv` (16 linhas: 2 períodos × 4 cortes × 2
  níveis; precisão total).

### Resumo MD5 antes e depois (regras comuns)

Igual antes e depois, tabela a tabela (global `e1b7e003106cdd135a521030701aa6e7`). Uma consulta à parte, depois da
execução (05:26 UTC), deu o mesmo resumo global.

| Tabela | Linhas | MD5 (antes = depois) |
|---|---:|---|
| `dw.fact_previsao` | 56 881 | `cac251f7a45ed1e88875d60cee525a6d` |
| `dw.fact_tendencia_atributo` | 13 685 | `3783d3396d876b7938a40d55c68a6d5f` |
| `ml.avaliacao_deteccao` | 76 | `1ba7fe8ce446834bf9900e698904c8cb` |
| `ml.antecedencia_deteccao` | 5 | `79e165cfbee2d56de86bbc3ad6f7cc30` |
| `ml.persistencia_alertas` | 8 | `387c39ce770818b06178ee53bc0b37f2` |
| `ml.comparacao_atributo` | 126 | `0b30416b4e9c2c9bd915fe452e35e0ab` |
| `ml.robustez_deteccao` | 28 | `78733fe332bdd754ca6720f8711d9517` |
| `ml.robustez_leitura` | 7 | `ea53884d1f46db05165617af3c9cbca8` |

### Verificações antes de ler (registadas)

Passaram todas, e só por isso o CSV foi gravado e a regra aplicada.

- **2019, previsões pontuais:** 1 887 produtos do M2 nos 4 cortes, nenhum em falta de nenhum dos lados; diferença
  absoluta máxima face a `dw.fact_previsao` = 0,0 (limite registado: 1e-9).
- **2019, classes:** a classe ŷ ≥ `np.quantile(previsões fora da dobra, 0.9)` é igual a `classe_alerta` nos 1 887
  produtos (0 diferenças). Os resíduos vêm, portanto, das mesmas previsões fora da dobra da execução oficial.
- **2018, métricas:** `n_teste`, WAPE, Spearman, precisão no top-10 %, sMAPE e RMSE do M2 recalculados são iguais aos
  de `ml.avaliacao_deteccao`, variante `retroativo_2018`, nos 4 cortes (diferença ≤ 1e-9).
- **Teste de integração** (`tests/test_experiencia_intervalos_dw.py`, só leitura): passou depois da execução (`n` e
  `n_treino` iguais aos de `ml.avaliacao_deteccao`; cobertura = 1 − falhas/n; o intervalo de 95 % contém o de 80 %).

## Resultados

Por corte e nível (arredondado para leitura; o CSV tem a precisão total). Largura, média de y e *interval score* (IS)
em unidades fidelizadas D+14..D+83; q em log1p.

| Período | Corte | Nível | n (treino) | n (teste) | q_inf | q_sup | e^q_inf | e^q_sup | Cobertura | Falhas acima | Falhas abaixo | Largura média | Média de y | IS médio | IS ÷ média de y |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2018 | 2018-01-01 | 80 % | 1583 | 384 | -0,762 | 0,685 | 0,467 | 1,984 | 82,0 % | 57 | 12 | 352,1 | 282,9 | 662,9 | 2,34 |
| 2018 | 2018-01-01 | 95 % | 1583 | 384 | -1,430 | 1,184 | 0,239 | 3,269 | 91,9 % | 28 | 3 | 703,1 | 282,9 | 1262,9 | 4,46 |
| 2018 | 2018-04-01 | 80 % | 1932 | 431 | -0,705 | 0,700 | 0,494 | 2,014 | 82,8 % | 38 | 36 | 516,5 | 390,0 | 840,5 | 2,15 |
| 2018 | 2018-04-01 | 95 % | 1932 | 431 | -1,336 | 1,175 | 0,263 | 3,238 | 96,3 % | 11 | 5 | 1011,2 | 390,0 | 1329,4 | 3,41 |
| 2018 | 2018-07-01 | 80 % | 2316 | 481 | -0,730 | 0,686 | 0,482 | 1,985 | 77,5 % | 52 | 56 | 328,2 | 247,3 | 538,4 | 2,18 |
| 2018 | 2018-07-01 | 95 % | 2316 | 481 | -1,289 | 1,216 | 0,276 | 3,375 | 94,8 % | 16 | 9 | 676,6 | 247,3 | 886,7 | 3,59 |
| 2018 | 2018-10-01 | 80 % | 2767 | 470 | -0,654 | 0,647 | 0,520 | 1,909 | 76,6 % | 42 | 68 | 502,9 | 344,1 | 797,9 | 2,32 |
| 2018 | 2018-10-01 | 95 % | 2767 | 470 | -1,245 | 1,149 | 0,288 | 3,154 | 96,0 % | 8 | 11 | 1037,7 | 344,1 | 1232,6 | 3,58 |
| 2019 | 2019-01-01 | 80 % | 3286 | 537 | -0,669 | 0,630 | 0,512 | 1,878 | 55,9 % | 51 | 186 | 385,2 | 238,1 | 715,0 | 3,00 |
| 2019 | 2019-01-01 | 95 % | 3286 | 537 | -1,248 | 1,141 | 0,287 | 3,131 | 73,9 % | 20 | 120 | 802,0 | 238,1 | 1235,7 | 5,19 |
| 2019 | 2019-04-01 | 80 % | 3847 | 524 | -0,658 | 0,637 | 0,518 | 1,892 | 77,5 % | 68 | 50 | 555,4 | 474,6 | 1049,9 | 2,21 |
| 2019 | 2019-04-01 | 95 % | 3847 | 524 | -1,283 | 1,226 | 0,277 | 3,409 | 94,7 % | 20 | 8 | 1266,0 | 474,6 | 1823,5 | 3,84 |
| 2019 | 2019-07-01 | 80 % | 4312 | 486 | -0,655 | 0,650 | 0,520 | 1,915 | 77,8 % | 76 | 32 | 389,6 | 346,1 | 698,0 | 2,02 |
| 2019 | 2019-07-01 | 95 % | 4312 | 486 | -1,231 | 1,228 | 0,292 | 3,416 | 93,4 % | 26 | 6 | 872,1 | 346,1 | 1272,2 | 3,68 |
| 2019 | 2019-10-01 | 80 % | 4789 | 338 | -0,645 | 0,639 | 0,524 | 1,895 | 86,7 % | 17 | 28 | 497,3 | 364,9 | 573,0 | 1,57 |
| 2019 | 2019-10-01 | 95 % | 4789 | 338 | -1,191 | 1,184 | 0,304 | 3,267 | 98,8 % | 1 | 3 | 1074,8 | 364,9 | 1090,5 | 2,99 |

Médias dos 4 cortes de cada período (a cobertura média é a que a regra lê; o resto é descritivo):

| Período | Nível | Cobertura média | Cortes na banda | Falhas acima / abaixo (4 cortes) | % acima | Largura média | IS médio | IS ÷ média de y | e^q_inf | e^q_sup |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2018 | 80 % | 79,8 % | 4 de 4 | 189 / 172 | 52,4 % | 424,9 | 709,9 | 2,25 | 0,491 | 1,973 |
| 2018 | 95 % | 94,7 % | 3 de 4 | 63 / 28 | 69,2 % | 857,1 | 1177,9 | 3,76 | 0,266 | 3,259 |
| 2019 | 80 % | 74,5 % | 2 de 4 | 212 / 296 | 41,7 % | 456,9 | 759,0 | 2,20 | 0,519 | 1,895 |
| 2019 | 95 % | 90,2 % | 2 de 4 | 67 / 137 | 32,8 % | 1003,8 | 1355,5 | 3,92 | 0,290 | 3,306 |

## Aplicação mecânica da regra de leitura (parte A)

A regra lê a média das coberturas dos 4 cortes, em cada período, com as bandas fechadas e frações exatas (decisões 2
e 3).

- **2018, intervalo de 80 %.** Coberturas 315/384, 357/431, 373/481 e 360/470 (82,0 %, 82,8 %, 77,5 % e 76,6 %); média
  79,75 % ∈ [75 %; 85 %] → **«calibrado»**; 4 de 4 cortes na banda. Como não cobre menos, a ligação à deriva não se
  aplica.
- **2019, intervalo de 80 %.** Coberturas 300/537, 406/524, 378/486 e 293/338 (55,9 %, 77,5 %, 77,8 % e 86,7 %); média
  74,45 % < 75 % → **«cobre menos do que o nominal»**; 2 de 4 cortes na banda (2019-04-01 e 2019-07-01). Ligação à
  deriva: 508 falhas nos 4 cortes, 212 acima e 296 abaixo; 212/508 = 41,7 %, entre 1/3 e 2/3 → **«cobre menos, sem
  assimetria clara: a ligação à deriva não se sustenta»**.
- **2018, intervalo de 95 % (leitura secundária).** Coberturas 91,9 %, 96,3 %, 94,8 % e 96,0 %; média 94,74 % ∈
  [92,5 %; 97,5 %] → **«calibrado»**; 3 de 4 cortes na banda (2018-01-01 fica abaixo).
- **2019, intervalo de 95 % (leitura secundária).** Coberturas 73,9 %, 94,7 %, 93,4 % e 98,8 %; média 90,20 % < 92,5 %
  → **«cobre menos do que o nominal»**; 2 de 4 cortes na banda (2019-01-01 fica abaixo e 2019-10-01 acima). Ligação à
  deriva: 204 falhas, 67 acima e 137 abaixo; 67/204 = 32,8 % ≤ 1/3 → **«cobre menos, sobretudo por vendas abaixo do
  intervalo: a deriva de nível não explica a falta de cobertura»**.

### Texto a publicar (conforme a regra)

> Intervalo empírico pelos resíduos fora da dobra, M2 (parte A). O registo já esperava, antes de correr, que em 2019 o
> intervalo cobrisse menos do que o nominal (as coortes de 2019 venderam mais do que o histórico), e os 8 cortes já
> tinham servido às métricas pontuais (P-05 e P-06). 2018, intervalo de 80 %: calibrado (cobertura média
> de 79,8 %; 4 de 4 cortes em [75 %; 85 %]). 2019, intervalo de 80 %: cobre menos do que o nominal (cobertura média de
> 74,5 %; 2 de 4 cortes em [75 %; 85 %]); das 508 falhas dos 4 cortes, 212 ficam acima e 296 abaixo do intervalo
> (41,7 % acima): cobre menos, sem assimetria clara: a ligação à deriva não se sustenta. Leitura secundária, intervalo
> de 95 %: em 2018, calibrado (cobertura média de 94,7 %; 3 de 4 cortes em [92,5 %; 97,5 %]); em 2019, cobre menos do
> que o nominal (cobertura média de 90,2 %; 2 de 4 cortes na banda); das 204 falhas, 67 ficam acima e 137 abaixo
> (32,8 % acima): cobre menos, sobretudo por vendas abaixo do intervalo: a deriva de nível não explica a falta de
> cobertura. A parte B (atributo) não foi executada.

O registo não atribui a falta de cobertura a uma só causa, e este texto também não o faz. A largura e o *interval
score* são só descritivos; entre 2018 e 2019 lê-se a versão dividida pela média de y (2,25 e 2,20 no intervalo de
80 %; 3,76 e 3,92 no de 95 %).

### Observações descritivas (não mudam a leitura)

- A expectativa escrita no registo antes de correr (cobertura abaixo da nominal em 2019) verifica-se nos dois níveis.
  As falhas não ficam sobretudo acima do intervalo, como a deriva de nível faria esperar: no intervalo de 80 %, 41,7 %
  ficam acima, e a regra lê «sem assimetria clara»; no de 95 %, 32,8 %, e a regra lê «sobretudo por vendas abaixo».
- Duas leituras de 2019 ficam perto de um limite da regra e publicam-se como saem. No intervalo de 80 %, a cobertura
  média é 74,45 %, 0,55 pontos abaixo de 75 % (o texto arredonda para 74,5 %; a comparação usa o valor exato). No de
  95 %, 67 das 204 falhas ficam acima (32,8 %), perto do limite de 1/3 (68 de 204).
- A falta de cobertura de 2019 concentra-se no corte de 2019-01-01 (55,9 % no intervalo de 80 %, com 186 das 237
  falhas abaixo). Os outros três cortes de 2019 ficam entre 77,5 % e 86,7 %. A regra lê a média dos 4 cortes e não
  exclui nenhum; a observação não é uma leitura.
- Os quantis dos resíduos mudam pouco entre cortes: no intervalo de 80 %, o fator inferior vai de 0,47 a 0,52 e o
  superior de 1,88 a 2,01, isto é, um intervalo de cerca de metade a duas vezes (1 + ŷ).

## Desvios ao registo

Nenhum. A parte A correu com o desenho registado (dados, cortes, modelo, sementes, níveis, quantis, métricas e regra de
leitura), numa só execução. A parte B é opcional no registo e não foi executada: o relatório diz «não executada».

## Revisão cética (2026-12-15)

Revisão do registo P-12 contra o código (`git diff e722cf5...1205728`), o CSV e este ficheiro. A leitura não muda.

- **Desenho.** Ponto a ponto com o registo: modelo, cortes, variáveis, `treino_e_teste`, `previsoes_por_corte(…,
  com_alertas=False)`, `previsoes_fora_da_dobra` (K = 5, semente 0), resíduos em log1p, `np.quantile` com
  interpolação linear, um par de quantis por corte, intervalo com o corte em zero só em baixo, métricas só nos
  produtos com alvo, sem `avaliacao.metricas`, e a regra. Nenhum desvio por declarar nem variante a mais. As decisões
  1 a 11 entraram no commit `41aebfd` (03:37:47 UTC), antes da execução (03:41:29 UTC); o commit dos resultados só
  acrescenta linhas a este ficheiro.
- **Regra.** Recalculada a partir do CSV, com frações exatas: 2018, 80 %: 0,797511 (4 de 4 na banda); 2019, 80 %:
  0,744528 (2 de 4), 212 de 508 falhas acima; 2018, 95 %: 0,947437 (3 de 4); 2019, 95 %: 0,902045 (2 de 4), 67 de
  204 acima. As quatro leituras são as publicadas.
- **Determinismo.** Uma segunda execução completa, com o mesmo comando e `--saida` numa pasta temporária, deu um CSV
  igual byte a byte (MD5 do ficheiro `d907fc5126db51606abccd24c54a133a`), as mesmas verificações e o mesmo resumo
  MD5 antes e depois (551 s, com a máquina menos carregada).
- **Bases.** Às 09:20 UTC, por SELECT, o resumo das 8 tabelas era o mesmo, tabela a tabela (global
  `e1b7e003106cdd135a521030701aa6e7`). Não há em `ml` nem em `dw` tabelas com «interv» ou «cobert» no nome, e
  `ctl.execucao` não tem nenhuma execução depois de 2026-12-11.
- **Testes.** Com o corpo de cada função do módulo trocado por `raise NotImplementedError`, 23 testes unitários
  falham e 1 passa; com o módulo, passam os 24. Os 2 de integração passam (só leitura). O `ruff check .` passa e o
  `pytest -m unitario` passa.
- **Texto.** Três correções, sem mudar nenhuma leitura: o texto a publicar passa a dizer o que já se sabia antes de
  correr (a expectativa de 2019 e o uso anterior dos 8 cortes); a primeira observação descritiva dizia que, em 2019,
  as falhas abaixo eram mais do que as de cima, o que no intervalo de 80 % contrariava a leitura «sem assimetria
  clara», e passa a seguir a regra nos dois níveis; e acrescenta-se uma observação sobre as duas leituras perto de um
  limite.

## O que não se conclui

- O intervalo não é a predição conformal por divisão nem o CV+, e não tem a cobertura mínima em amostra finita que esses
  métodos provam. Sem permutabilidade entre o treino e as coortes seguintes, a cobertura nominal não é esperada.
- Os 8 cortes já serviram para as métricas pontuais (P-05 e P-06): o resultado não é uma validação independente.
- As coberturas dos cortes não têm IC: os produtos do mesmo corte partilham semanas de lançamento e choques de
  procura.
