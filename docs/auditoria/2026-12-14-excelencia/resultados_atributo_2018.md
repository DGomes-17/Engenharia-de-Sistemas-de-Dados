# P-09 (E24) — Previsão por atributo no 2.º semestre de 2018, avaliação retroativa: resultados

Experiência pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)», registo
P-09; commits `8abf2e7` e `e722cf5`, de 14/12/2026). Código: `src/analise/experiencia_atributo_2018.py` e o parâmetro
`inicio_teste` de `src/analise/previsao.py` (commits `dadcae9`, `dabb36d`, `ce8afee`, `79e3835` e `c53ee18`, todos
posteriores ao registo; `9b29ce6` só ajusta um teste). Testes: `tests/unitarios/test_experiencia_atributo_2018.py` e
`tests/unitarios/test_previsao_inicio_teste.py` (unitários, dados sintéticos) e `tests/test_fase6_inicio_teste.py`
(integração, só leitura do DW principal). A revisão cética está na secção final.

O período de 2018-07-02 a 2018-12-31 nunca foi usado como teste nem na escolha dos sinais, mas **não é virgem**: foi
treino e padronização das previsões de 2019, as suas intensidades são o sazonal ingénuo dos alvos de 2019, entrou nas
regressões explicativas do Google Trends e na persistência dos alertas por atributo, e os cortes de 2018 já foram usados
ao nível do produto (P-06). É uma avaliação retroativa de um desenho escolhido com um período posterior, e **não uma
validação independente**.

## Decisões de interpretação, tomadas antes de correr com os dados reais

Esta secção foi escrita e registada no Git antes da execução da experiência com os dados do DW. Até esse commit, o
código da experiência só tinha corrido com dados sintéticos; com os dados reais só tinham corrido os testes de
regressão e anti-fuga (`tests/test_fase6_inicio_teste.py`), que não calculam nenhuma previsão nem métrica de 2018, e o
`verificar_fase6`. Nenhum destes pontos muda o desenho registado: são leituras de passagens que o registo deixa abertas,
e quase todas já estão no código dos commits anteriores.

1. **Leitura.** `--data-referencia 2020-02-24` (o valor por omissão), igual à `data_referencia` de `analise.previsao`
   e de `analise.tendencias` em `ctl.watermark` (consulta de 15/12, 10:15 UTC). A consulta é a da etapa `previsao`
   (`src/main_analise.py:232-236`), numa transação `READ ONLY`.
2. **Semanas depois do último alvo.** O script corta a leitura na semana de 2019-02-25 (alvo a 8 semanas da última
   origem) antes de chamar `prever`. As previsões das origens de 2018 não mudam: a seleção dos termos e a padronização
   usam só as semanas anteriores a 2018-07-02, o treino de cada reajuste só usa alvos anteriores ao corte, e a escala do
   MASE é acumulada (só usa semanas até à origem − 7). O teste unitário
   `test_semanas_depois_do_ultimo_alvo_nao_mudam_as_previsoes` confirma-o com dados sintéticos (previsões e métricas
   iguais bit a bit). Não é uma mudança do desenho: `prever` corre com `com_ets=False` e `inicio_teste = 2018-07-02`,
   como no registo.
3. **Origens depois de 2018-12-31.** `prever` também produz origens de 2019-01-07 em diante (rótulo `depois_do_teste`,
   com a seleção e a padronização de 2018). Descartam-se antes das métricas e não se gravam, como diz o registo.
4. **Classes por tipo.** As comparações (ganho > 0, `ic95_inf` > 0, ganho face ao `A_B0_CONST` ≤ 0) fazem-se em
   precisão dupla, sem arredondar e sem margem. Os números do texto arredondam-se a 3 casas; o CSV tem a precisão
   total. Um tipo com ganho > 0 e sem IC (só aconteceria com um único bloco de 28 dias) conta como «a favor sem
   significância»; com 27 origens há 7 blocos, por isso este caso não é esperado.
5. **Qualificador de nível.** «Tipo a favor» quer dizer as duas classes a favor (com e sem significância). Compara-se o
   `ganho_vs_b0_const` do `A_MOMENTUM` a 1 semana, nas mesmas linhas, com 0. O «viés do B0 no período» que se publica
   ao lado é o `vies` do `A_B0_PURO` a 1 semana em cada tipo (escala da intensidade, como em `avaliacao.metricas`); o
   viés a 4 e 8 semanas fica no CSV, como descritivo.
6. **Uma só execução.** A execução publicada é a primeira que grava o CSV. Se o script parar antes de gravar (por
   exemplo, uma falha de ligação), o erro fica documentado e repete-se o mesmo comando: não há resultado entre os quais
   escolher. Depois de gravado o CSV, não se volta a correr, nem para confirmar.
7. **Contagens estimadas no registo.** Os termos (22, 10 e 24) e as linhas a 1 semana (cerca de 500, 250 e 460) eram
   estimativas por consulta. Publicam-se os números obtidos; uma diferença não é um desvio e não muda a regra.
8. **Resumo MD5 (regras comuns).** Antes e depois da execução, as 8 tabelas das regras comuns, com o comando da P-21
   (`resultados_a8.md`, «Resumo MD5»): `count(*)` e `md5(coalesce(string_agg(x::text, E'\n' ORDER BY x::text), ''))`
   de cada tabela, numa sessão com `default_transaction_read_only = on` e uma transação `REPEATABLE READ READ ONLY`, e o
   MD5 das 8 linhas como resumo global. Os dois resumos têm de coincidir.
9. **Ambiente.** Os testes de regressão e a experiência correm no mesmo ambiente (`OMP_NUM_THREADS=2`, porque a máquina
   tem outros processos a correr), com o Python do `.venv` (o do `requirements.lock`). Se o teste de regressão bit a bit
   passa nesse ambiente, as previsões das regressões e do B0 não dependem do número de fios de execução.
10. **Descritivos.** Os horizontes de 4 e 8 semanas, os outros 5 modelos e as outras métricas publicam-se no CSV e numa
    tabela curta, sem leitura.

## Verificações antes de correr (registadas)

Feitas a 15/12/2026, no *worktree* `exp-atributo2018` (commit `4fad334`, sem alterações), com `OMP_NUM_THREADS=2`:
- **Unitários** (`tests/unitarios/test_experiencia_atributo_2018.py` e `tests/unitarios/test_previsao_inicio_teste.py`,
  dados sintéticos): 30 aprovados, em 22,8 s.
- **Regressão e anti-fuga** (`tests/test_fase6_inicio_teste.py`, integração, só leitura do DW principal numa transação
  `READ ONLY`; das 10:15:48 às 10:17:40 UTC): 4 aprovados, em 109,8 s.
  - `test_omissao_reproduz_fact_previsao_bit_a_bit`: com os valores por omissão, as 47 446 previsões por atributo saem
    iguais às de `dw.fact_previsao`, bit a bit no B0 e nas regressões;
  - `test_omissao_reproduz_o_ets_na_maquina_que_gerou_o_dw`: o `A_ETS` também sai igual bit a bit nesta máquina;
  - `test_omissao_reproduz_comparacao_atributo`: as 126 linhas de `ml.comparacao_atributo` saem iguais, IC incluídos;
  - `test_inicio_2018_nao_usa_semanas_desde_o_inicio`: com o início em 2018-07-02, mudar a intensidade, o momentum, a
    aceleração e o GT de todas as semanas desde esse início não muda os termos selecionados nem os desvios-padrão da
    padronização. Este teste não calcula previsões nem métricas de 2018.
- **`verificar_fase6`** (só leitura; 10:17:37 a 10:17:56 UTC): **13/13**, saída 0.

## Execução

```sh
cd C:/Users/<utilizador>/wt/exp-atributo2018
export OMP_NUM_THREADS=2
time .venv/Scripts/python.exe -m src.analise.experiencia_atributo_2018 --data-referencia 2020-02-24
```

- **Data:** 2026-12-15, das 10:18:36,9 às 10:18:49,5 UTC (relógio da máquina). Saída 0. **Uma só execução**: não voltámos
  a correr o script.
- **Tempo de execução:** 12,5 s de relógio (`time`: `real 0m12.535s`), com outros processos a correr na máquina.
- **Commit:** a execução correu com `HEAD` em `0bf7ebb` (o commit das decisões acima, sobre `4fad334`) e a cópia de
  trabalho sem alterações. O código executado é o de `4fad334`; no momento da execução, `git hash-object` dava
  `9ca2c94bdaca9f9ce9b01708656e7d2f49a5579c` (`src/analise/experiencia_atributo_2018.py`),
  `4e90237fa91dd099a9ae539f0c89256fbb60c83d` (`src/analise/previsao.py`) e
  `b773e00fdc88c77c3901c8573fb808a6a138e587` (`src/analise/avaliacao.py`).
- **Ambiente:** Python 3.14.7, NumPy 2.5.4, pandas 3.1.1 e SQLAlchemy 2.1.8 (as versões do `requirements.lock`);
  PostgreSQL 16.15 no contentor do DW. Sem ETS, por isso o statsmodels não entra.
- **Saída de consola:** `docs/auditoria/evidencias/p09_atributo_2018_saida_execucao.out`. O terminal escreveu-a em
  cp1252; o ficheiro tem o mesmo texto, convertido para UTF-8 e com fins de linha LF.

## Resumo MD5 antes e depois (regras comuns)

Comando da P-21 (`resultados_a8.md`, «Resumo MD5»), a partir da raiz do *worktree*: `count(*)` e
`md5(coalesce(string_agg(x::text, E'\n' ORDER BY x::text), ''))` de cada tabela, numa sessão com
`default_transaction_read_only = on` e uma transação `REPEATABLE READ READ ONLY` em `visuelle_dw`.

| Tabela | Linhas | MD5 antes (10:18:36 UTC) | MD5 depois (10:18:52 UTC) |
|---|---:|---|---|
| `dw.fact_previsao` | 56 881 | `cac251f7a45ed1e88875d60cee525a6d` | `cac251f7a45ed1e88875d60cee525a6d` |
| `dw.fact_tendencia_atributo` | 13 685 | `3783d3396d876b7938a40d55c68a6d5f` | `3783d3396d876b7938a40d55c68a6d5f` |
| `ml.avaliacao_deteccao` | 76 | `a088300ef1b6c2de30bb0de34d3d870f` | `a088300ef1b6c2de30bb0de34d3d870f` |
| `ml.antecedencia_deteccao` | 5 | `96f1cc84385b43f8c7a7ee6b62ab84e3` | `96f1cc84385b43f8c7a7ee6b62ab84e3` |
| `ml.persistencia_alertas` | 8 | `387c39ce770818b06178ee53bc0b37f2` | `387c39ce770818b06178ee53bc0b37f2` |
| `ml.comparacao_atributo` | 126 | `0b30416b4e9c2c9bd915fe452e35e0ab` | `0b30416b4e9c2c9bd915fe452e35e0ab` |
| `ml.robustez_deteccao` | 28 | `78733fe332bdd754ca6720f8711d9517` | `78733fe332bdd754ca6720f8711d9517` |
| `ml.robustez_leitura` | 7 | `ea53884d1f46db05165617af3c9cbca8` | `ea53884d1f46db05165617af3c9cbca8` |
| **resumo global** (MD5 das 8 linhas) | | `945f37b58a2cfc212ecd17a6409736da` | `945f37b58a2cfc212ecd17a6409736da` |

**Os dois resumos coincidem.** Os MD5 de `ml.avaliacao_deteccao` e `ml.antecedencia_deteccao` são diferentes dos de
`resultados_a8.md` (14/12) porque a etapa `deteccao` voltou a correr a 15/12 (execução 129). Na revisão confirmámos,
por SELECT, que só mudou o `execucao_id`: trocando 129 por 126 nas linhas da execução 129 (`jsonb_populate_record`),
os MD5 das duas tabelas voltam a ser os de 14/12 (`1ba7fe8ce446834bf9900e698904c8cb` e
`79e165cfbee2d56de86bbc3ad6f7cc30`); as 36 linhas da execução 102 de `ml.avaliacao_deteccao` não mudaram. A comparação
que conta continua a ser a de antes e depois desta execução. As outras 6 tabelas têm os MD5 de 14/12. O script só abre uma sessão, em `visuelle_dw` e
numa transação `READ ONLY`, e não toca na base de demonstração.

## Resultados

### Amostra

- **Origens:** 27 (as segundas-feiras de 2018-07-02 a 2018-12-31) em todos os grupos, nos três horizontes; 7 blocos de
  28 dias no *bootstrap*. O CSV tem 54 linhas (6 modelos × 3 tipos × 3 horizontes), todas com o rótulo
  `2018-07-02_a_2018-12-31`.
- **Linhas a 1 semana:** 503 na categoria, 248 na cor e 463 no tecido (a estimativa do registo era de cerca de 500, 250
  e 460). Os modelos com GT têm as mesmas linhas do B0: o índice existe em todas as origens de 2018.
- **Termos selecionados** (a regra de sempre, com as semanas anteriores a 2018-07-02): 22 categorias, 10 cores e 24
  tecidos, como estimava o registo. Face ao corte de 2019, entram *heavy jeans* e *marocain* e sai *plisse*. Com linhas
  a 1 semana no período ficam 22, 10 e 22: os 2 tecidos sem nenhuma linha (valor real e sazonal ingénuo) são
  precisamente o *heavy jeans* e o *marocain*, os que entram com o corte de 2018. Estas contagens fizemo-las depois da execução, com `selecionar_termos` e `tabela_origens` sobre a mesma
  leitura (só leitura, sem previsões nem métricas); não mudam nada na regra.

### H3: `A_MOMENTUM` face ao `A_B0_PURO`, 1 semana (precisão total, do CSV)

| Tipo | `ganho_vs_b0_puro` | `ic95_inf` | `ic95_sup` | `ganho_vs_b0_const` | viés do `A_B0_PURO` | Linhas | Origens | Blocos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| categoria | 0.03382284873067609 | −0.038746795162632505 | 0.08343400668778334 | 0.09557693058421368 | 0.07238866819261061 | 503 | 27 | 7 |
| cor | −0.05941562229619146 | −0.18566664737253416 | 0.03002782841796738 | −0.03808808173672795 | −0.06432301030014467 | 248 | 27 | 7 |
| tecido | −0.013859633384929015 | −0.08889242917777816 | 0.04828965350634402 | 0.05962613187031185 | 0.025770661698818614 | 463 | 27 | 7 |

### O que já se sabia e o que é novo (ganho do `A_MOMENTUM` a 1 semana, IC de 95 %)

| Período | Origens | categoria | cor | tecido | Fonte |
|---|---:|---|---|---|---|
| 2019 | 50 | +0,121 [0,065; 0,171] | +0,060 [0,026; 0,089] | +0,052 [−0,002; 0,099] | `ml.comparacao_atributo` (publicado) |
| 2019-12-23 a 2020-02 | 8 | −0,077 [−0,164; 0,046] | −0,093 [−0,175; 0,045] | −0,211 [−0,448; 0,031] | `ml.comparacao_atributo` (publicado) |
| **2018-07-02 a 2018-12-31** | 27 | +0,034 [−0,039; 0,083] | −0,059 [−0,186; 0,030] | −0,014 [−0,089; 0,048] | **novo** (esta execução) |

As duas primeiras linhas já eram conhecidas quando se escreveu o registo; a terceira é a única nova.

### Descritivos (sem leitura)

Ganho de MAE face ao `A_B0_PURO`, nas mesmas linhas, com o IC de 95 % (3 casas; precisão total no CSV):

| Modelo | h | categoria | cor | tecido |
|---|---:|---|---|---|
| `A_MOMENTUM` | 1 | +0.034 [−0.039; 0.083] | −0.059 [−0.186; 0.030] | −0.014 [−0.089; 0.048] |
| `A_MOMENTUM` | 4 | +0.020 [−0.035; 0.075] | −0.026 [−0.073; 0.013] | −0.029 [−0.079; 0.019] |
| `A_MOMENTUM` | 8 | −0.015 [−0.081; 0.042] | −0.002 [−0.059; 0.066] | −0.070 [−0.140; −0.029] |
| `A_MOMENTUM_ACEL` | 1 | +0.032 [−0.040; 0.094] | −0.065 [−0.192; 0.033] | −0.012 [−0.094; 0.052] |
| `A_MOMENTUM_ACEL` | 4 | +0.031 [−0.026; 0.105] | −0.030 [−0.108; 0.033] | −0.043 [−0.099; 0.010] |
| `A_MOMENTUM_ACEL` | 8 | −0.014 [−0.087; 0.052] | −0.001 [−0.055; 0.063] | −0.066 [−0.139; −0.023] |
| `A_MOMENTUM_GT` | 1 | +0.029 [−0.028; 0.072] | −0.120 [−0.218; −0.031] | −0.016 [−0.090; 0.047] |
| `A_MOMENTUM_GT` | 4 | +0.016 [−0.032; 0.069] | −0.142 [−0.200; −0.076] | −0.026 [−0.102; 0.026] |
| `A_MOMENTUM_GT` | 8 | −0.026 [−0.106; 0.035] | −0.067 [−0.121; −0.020] | −0.069 [−0.136; −0.022] |
| `A_GT` | 1 | −0.075 [−0.142; −0.020] | −0.131 [−0.205; −0.058] | −0.074 [−0.140; −0.013] |
| `A_GT` | 4 | −0.108 [−0.200; −0.014] | −0.173 [−0.296; −0.093] | −0.102 [−0.201; −0.014] |
| `A_GT` | 8 | −0.059 [−0.116; −0.004] | −0.036 [−0.071; −0.002] | −0.067 [−0.137; 0.002] |
| `A_B0_CONST` | 1 | −0.068 [−0.125; −0.019] | −0.021 [−0.079; 0.019] | −0.078 [−0.148; −0.012] |
| `A_B0_CONST` | 4 | −0.105 [−0.196; −0.025] | −0.084 [−0.207; −0.004] | −0.111 [−0.207; −0.037] |
| `A_B0_CONST` | 8 | −0.049 [−0.106; 0.002] | −0.014 [−0.035; 0.003] | −0.075 [−0.148; −0.014] |

Sazonal ingénuo (`A_B0_PURO`) no período:

| h | Linhas (cat./cor/tec.) | MAE (cat./cor/tec.) | Viés (cat./cor/tec.) | MASE (cat./cor/tec.) |
|---:|---|---|---|---|
| 1 | 503 / 248 / 463 | 0.455 / 0.288 / 0.476 | +0.072 / −0.064 / +0.026 | 0.931 / 0.870 / 1.071 |
| 4 | 513 / 245 / 476 | 0.455 / 0.290 / 0.468 | +0.097 / −0.036 / +0.051 | 0.944 / 0.884 / 1.071 |
| 8 | 523 / 244 / 488 | 0.451 / 0.287 / 0.468 | +0.080 / −0.031 / +0.055 | 0.937 / 0.882 / 1.055 |

Os horizontes de 4 e 8 semanas têm parte dos alvos em janeiro e fevereiro de 2019, que já foram alvos na avaliação de
2019. Nenhum destes números entra na leitura.

## Aplicação mecânica da regra de leitura

Classes por tipo (registo: «a favor com significância» se ganho > 0 e `ic95_inf` > 0; «a favor sem significância» se
ganho > 0 e `ic95_inf` ≤ 0; «contra» se ganho ≤ 0), em precisão dupla e sem margem:

| Tipo | Ganho > 0? | `ic95_inf` > 0? | Classe | Qualificador de nível (tipo a favor e `ganho_vs_b0_const` ≤ 0) |
|---|---|---|---|---|
| categoria | sim (0.0338) | não (−0.0387) | **a favor sem significância** | não: `ganho_vs_b0_const` = 0.0956 > 0 |
| cor | não (−0.0594) | — | **contra** | não se aplica (tipo contra) |
| tecido | não (−0.0139) | — | **contra** | não se aplica (tipo contra) |

- **Confirmada?** Exige pelo menos 2 tipos «a favor com significância». Há 0. Não.
- **Não confirmada com significância?** Exige pelo menos 2 tipos com ganho > 0. Há 1 (categoria). Não.
- **Refutada:** menos de 2 tipos com ganho > 0 (há 1). **É esta a leitura que se aplica.**
- **Qualificador:** não se acrescenta. O único tipo a favor (categoria) também tem ganho face ao `A_B0_CONST` (+0,096).
  Na cor, o ganho face ao `A_B0_CONST` é ≤ 0 (−0,038), mas o tipo é «contra», e a regra só aplica o qualificador aos
  tipos a favor. O viés do B0 a 1 semana publica-se ao lado: +0,072 (categoria), −0,064 (cor) e +0,026 (tecido).

A leitura do script (`refutada`, na saída de consola) e a recontagem a partir do CSV, feita à parte com o pandas,
coincidem.

### Texto a publicar (leitura «refutada»; a integração adapta-o ao cap. 7 (7.3), ao S3 do cap. 1, ao cap. 9 e às lâminas)

> **Previsão por atributo no 2.º semestre de 2018 (P-09; avaliação retroativa, 15/12/2026).** Repetimos o protocolo da
> Fase 6 com o início do teste em 2018-07-02, sem ETS, e avaliámos as 27 origens de 2018-07-02 a 2018-12-31: um período
> nunca usado como teste nem na escolha dos sinais. O período não é virgem: foi treino e padronização das previsões de
> 2019, as suas intensidades são o sazonal ingénuo dos alvos de 2019, entrou nas regressões explicativas do Google
> Trends e na persistência dos alertas por atributo, e os cortes de 2018 já tinham sido usados ao nível do produto.
> Antes de correr, já se sabia que, com o mesmo critério, o momentum a 1 semana bate o sazonal ingénuo com o IC de 95 %
> acima de 0 em 2 dos 3 tipos nas origens de 2019 (categoria +0,121 [0,065; 0,171]; cor +0,060 [0,026; 0,089]; tecido
> +0,052 [−0,002; 0,099]), e que o ganho é negativo nos três tipos nas 8 origens de 2019-12-23 a 2020-02. No 2.º semestre
> de 2018, o ganho de MAE do momentum face ao sazonal ingénuo, nas mesmas linhas, é de +0,034 [−0,039; 0,083] na
> categoria, −0,059 [−0,186; 0,030] na cor e −0,014 [−0,089; 0,048] no tecido (IC por *bootstrap* em blocos de 28 dias;
> com 7 blocos, o IC é aproximado). Só a categoria tem ganho positivo, e sem significância: a hipótese é **refutada**. O
> ganho do momentum a 1 semana medido em 2019 não se repete neste período anterior, e fica demonstrado só nas origens
> que orientaram o desenho. No período, o viés do sazonal ingénuo a 1 semana é de +0,072 na categoria, −0,064 na cor e
> +0,026 no tecido. Este resultado não é uma validação independente. Os horizontes de 4 e 8 semanas, os outros modelos e
> as outras métricas ficam no Anexo G (`G_previsao_atributo_2018s2.csv`), como descritivos. Os resultados da Fase 6 e
> das P-04 a P-07 não mudam.

## O que não se conclui

- Não é uma validação independente, em nenhum sentido: o período foi usado como treino e padronização, e o desenho foi
  escolhido com as origens de 2019.
- A leitura vale só para o `A_MOMENTUM` a 1 semana face ao `A_B0_PURO`, neste período. Não se estende aos outros
  horizontes, aos outros modelos nem a períodos futuros. Continua a faltar uma avaliação num período futuro
  independente.
- Não testámos causas da diferença face a 2019, nem nada que o registo não previsse (outras janelas, sementes, termos ou
  modelos).
- Como na Fase 6, a amostra da padronização depende, em poucas linhas, de o alvo existir em semanas desde 2018-07-02
  (observação da revisão cética, no fim). Não medimos o efeito nas métricas.

## Ficheiros gravados

- `docs/relatorio/anexos/repositorio/G_previsao_atributo_2018s2.csv`: 54 linhas e o cabeçalho, gerado pelo script
  (vírgula, LF, ASCII, reais com a representação mais curta e exata). MD5 do ficheiro:
  `0cbdbab8175062c27de684a591c0e5e8`.
- `docs/auditoria/evidencias/p09_atributo_2018_saida_execucao.out`: a saída de consola da execução.
- Nada se escreveu no DW principal nem na base de demonstração (resumos MD5 iguais; transação `READ ONLY`).

## Testes

Este ramo não acrescenta nem muda código: a execução usa o código integrado em `4fad334`. Os testes desse código foram
vistos a falhar e depois a passar nos commits que o introduziram, como dizem as mensagens de `dadcae9` (parâmetro
`inicio_teste`, unitários e integração contra o `previsao.py` anterior), `dabb36d` e `ce8afee` (experiência e regra de
leitura), `79e3835` (recusas de `prever`, 8 testes falhados antes da correção) e `c53ee18` (recusa da data de
referência). Antes de correr, voltámos a correr esses testes e o `verificar_fase6` (secção «Verificações antes de
correr»). Na revisão, vimos de novo os testes falhar sem a implementação e passar com ela (secção final).

## Desvios ao registo

**Um desvio de implementação, declarado antes de correr e sem efeito em nenhum número.** O registo manda chamar
`prever` «sobre a leitura de `dw.fact_tendencia_atributo` da etapa `previsao`»; o script corta essa leitura na semana
de 2019-02-25 antes de chamar `prever` (decisão 2, registada no commit `0bf7ebb`, antes de correr). Como a chamada não é
literalmente a do registo, declaramo-lo como desvio, e não só como leitura de uma passagem aberta. Na revisão corremos
o desenho literal (a mesma leitura, sem corte; `prever` produz então origens até 2020-02-10, e as de 2019-01-07 em
diante descartam-se antes das métricas): as 22 218 previsões de 2018 saem iguais bit a bit às do script, e o CSV sai
igual byte a byte ao publicado (MD5 `0cbdbab8175062c27de684a591c0e5e8`). Nenhum outro ponto se revelou inexequível; as
outras passagens abertas resolveram-se antes de correr (secção «Decisões de interpretação»). Notas, que não são
desvios:
1. **Contagem dos termos depois da execução.** Os 22, 10 e 24 termos (e os 22, 10 e 22 com linhas) contaram-se depois
   de correr, com as funções do código e a mesma leitura, sem calcular previsões nem métricas. É só descritivo.
2. **Formato dos zeros no CSV.** O pandas escreve os 36 zeros exatos como `0.0` (o `ganho_vs_b0_const` do
   `A_B0_CONST`, e o ganho e o IC do `A_B0_PURO` face a si próprio), e os `G_*.csv` exportados do DW pelo
   `gerar_anexo_g.py` escrevem `0`. O valor é o mesmo. Não mudámos o script depois de ver os resultados: uniformizar
   obrigaria a mudar o código e a gravar de novo o CSV publicado, contra a decisão 6. Se o grupo quiser uniformizar, é
   uma mudança de formato sem efeito nos números.
3. **Linhas citadas.** O registo cita `src/main_analise.py:228-236` para a leitura da etapa `previsao`; a consulta está
   em `:232-236` (já estava aí no commit do registo; as linhas 228-231 são o cabeçalho da função). O código da consulta
   é o mesmo.
4. **Publicação.** O registo manda publicar o resultado no cap. 7 (7.3), no S3 do cap. 1, no cap. 9, nas lâminas e numa
   emenda ao ADR-0011. Não o fizemos aqui: a integração propaga a partir do texto acima.

## Revisão cética (15/12/2026)

Feita no mesmo *worktree*, sobre `0961039`, com `OMP_NUM_THREADS=2`. Comparámos ponto por ponto o registo P-09
(`docs/ideias.md`, sem alterações desde `e722cf5`), o código (`git diff 4fad334...HEAD` só tem os 3 ficheiros de
resultados; `src/` e `tests/` iguais a `4fad334`, com os blobs indicados na secção «Execução») e este ficheiro.

**Veredito:** o desenho executado é o registado, a leitura «refutada» decorre mecanicamente dos números e o texto a
publicar é honesto. As correções são só documentais e **a leitura não muda**: era «refutada» e continua «refutada», sem
qualificador.

- **Recontagem a partir do CSV.** Recalculámos o ganho (1 − `mae` / `mae_b0_puro`), o ganho face ao `A_B0_CONST`
  (1 − `mae` / `mae` do `A_B0_CONST`, nas mesmas linhas), o viés do `A_B0_PURO`, as linhas, as origens e os blocos: tudo
  coincide em precisão dupla com a tabela da H3. As tabelas descritivas e os valores publicados de 2019 e de 2019-12-23 a
  2020-02 (`G_comparacao_atributo.csv`) também coincidem. Classes: categoria «a favor sem significância» (0,0338 > 0;
  `ic95_inf` = −0,0387 ≤ 0), cor «contra» (−0,0594) e tecido «contra» (−0,0139). Há 0 tipos a favor com significância
  e 1 com ganho > 0, por isso a H3 fica refutada; o qualificador não se aplica (categoria: +0,0956 face ao
  `A_B0_CONST`).
- **Determinismo e desenho literal.** A decisão 6 dizia que, depois de gravado o CSV, não se voltava a correr. A revisão,
  por indicação da integração, voltou a correr duas vezes para confirmar o determinismo, com a saída numa pasta
  temporária fora do repositório:
  1. o mesmo comando, com `--saida` nessa pasta (10:26:37 a 10:26:50 UTC, 13,3 s): CSV igual byte a byte ao publicado
     e a mesma saída de consola;
  2. o desenho literal do registo, sem o corte da leitura (20,2 s; ver «Desvios ao registo»): previsões de 2018 iguais
     bit a bit e CSV igual byte a byte.

  O CSV publicado continua a ser o da primeira execução, e não houve resultados diferentes entre os quais escolher.
- **Bases.** Resumo MD5 das regras comuns, com o mesmo comando, antes (10:26:03 UTC, hora do servidor) e depois de
  todas as leituras da revisão (10:35:33 UTC): os 8 MD5 e o resumo global `945f37b58a2cfc212ecd17a6409736da` são iguais
  aos da execução. Confirmámos também que `ml.avaliacao_deteccao` e `ml.antecedencia_deteccao` só diferem das de 14/12
  no `execucao_id` (secção «Resumo MD5»). Todas as leituras da revisão foram feitas em transações só de leitura, em
  `visuelle_dw`; não tocámos na base de demonstração.
- **Testes.**
  - Sem a implementação (cópia de `4fad334` com o `previsao.py` de `d2b07e3`, anterior a `dadcae9`, e sem
    `experiencia_atributo_2018.py`): em `test_previsao_inicio_teste.py`, 15 testes falham e 2 dão erro (17 no total);
    `test_experiencia_atributo_2018.py` nem chega a ser recolhido (ImportError). Com a implementação: 30 aprovados, em
    18,8 s.
  - `ruff check .` (ruff 0.17.4): sem problemas.
  - `pytest -m unitario`: 546 aprovados, 1 ignorado (o pandoc não está instalado) e 254 desmarcados, em 2 min 2 s.
  - `tests/test_fase6_inicio_teste.py` (só leitura do DW): 4 aprovados, em 112,8 s.
  - `verificar_fase6`: 13/13.
- **Texto.** O texto a publicar segue a frase registada para a leitura «refutada», declara o que já se sabia (2019 e
  2019-12-23 a 2020-02) e só usa «independente» na negação. Está em português europeu e na voz do grupo.
- **Correções feitas neste ficheiro:**
  1. o corte da leitura passa a desvio de implementação declarado, com a prova de que não tem efeito (antes estava
     como «não houve desvios»);
  2. a verificação de que as tabelas da deteção só mudaram no `execucao_id`, que antes ficava por fazer;
  3. os 2 tecidos sem linhas ficam identificados (o *heavy jeans* e o *marocain*);
  4. as notas sobre o formato dos zeros e as linhas citadas ficam mais precisas, e `9b29ce6` entra na lista de commits;
  5. a observação seguinte sobre a padronização.
- **Observação sobre a padronização (propriedade do protocolo da Fase 6, não um desvio).** A padronização usa os
  sinais das origens anteriores a 2018-07-02, mas `tabela_origens` só guarda as linhas com valor real no alvo
  (`previsao.py:98`), e nas últimas origens antes do início o alvo cai já em 2018-07-02 ou depois. A composição da
  amostra (não os valores dos alvos) depende, por isso, de o alvo existir nessas semanas. A 1 semana, isto tira 2
  linhas à amostra da padronização na categoria (ficam 525), 4 no tecido (ficam 521) e nenhuma na cor (283); a 4 e a 8
  semanas, tira 8 e 14 na categoria, 15 e 29 no tecido e nenhuma na cor. O teste anti-fuga registado muda valores, e
  não a falta deles, por isso não o apanha. O mesmo acontece na Fase 6, com o início de 2019. Não medimos o efeito nas
  métricas, porque isso pediria uma variante não registada. Fica como limitação, para uma versão futura do protocolo.
