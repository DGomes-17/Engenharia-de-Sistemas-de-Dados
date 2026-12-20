# P-08 (RM7, C01) — Monitorização retrospetiva da deriva dos modelos por atributo: resultados

Experiência pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)», registo
P-08, de 2026-12-14). Vista: `dw.vw_monitorizacao_modelo` (script `database/dw/18_operacao_monitorizacao_e_lojas.sql`,
já aplicado ao DW principal e à base de demonstração). Testes de integração da vista:
`tests/test_operacao_monitorizacao_dw.py`. Código desta experiência: `src/analise/experiencia_monitorizacao.py`; testes:
`tests/unitarios/test_experiencia_monitorizacao.py` (unitários, dados sintéticos) e
`tests/test_experiencia_monitorizacao_dw.py` (integração, só leitura).

A monitorização é **retrospetiva**: corre sobre as previsões guardadas, todas com o alvo já observado. Não é
monitorização prospetiva, não testa causas e não diz se a rutura de março de 2020 seria assinalada (as previsões
guardadas acabam nas semanas-alvo de fevereiro de 2020).

## Estado antes de correr

### Testes de integração do registo (vista contra o recálculo), com os dados reais

Antes de escrever qualquer código desta experiência, a 2026-12-15 às 10:14:44 UTC, na raiz do *worktree* do ramo
`exp-monitorizacao` (commit `4fad334`):

```sh
OMP_NUM_THREADS=2 .venv/Scripts/python.exe -m pytest tests/test_operacao_monitorizacao_dw.py -v -p no:cacheprovider
```

Resultado: **3 aprovados** em 4,72 s.

- `test_vista_igual_ao_recalculo_em_pandas`: a vista tem as mesmas janelas do recálculo em pandas a partir de
  `dw.fact_previsao` (junção completa, sem janelas a mais nem a menos), com a mesma origem inicial, o mesmo número de
  linhas, o mesmo período, todas com 4 origens, e o MAE do modelo e o do A_B0_PURO a menos de 1e-9; a marca `deriva`
  coincide fora dos empates numéricos (|diferença| > 1e-12).
- `test_contagens_de_janelas_por_periodo`: **2 538** janelas de 2019, **102** de transição e **84** do período
  seguinte, em **54** séries.
- `test_somas_por_origem_dao_a_comparacao_publicada`: as somas por origem do recálculo, juntas por período, dão o `n`, o
  `mae` e o `mae_b0_puro` das 108 linhas de `ml.comparacao_atributo` sem a referência (54 séries × 2 períodos), a menos
  de 1e-9.

Estes testes foram vistos a falhar no DW principal antes de se aplicar o script 18 (commit `942f4d2`: 2 erros, com a
indicação de aplicar o 18). Nesta sessão já estavam a passar, porque o 18 já estava aplicado. Os testes não calculam
nem mostram as frações de janelas assinaladas: até aqui ninguém as viu.

### Decisões de interpretação, tomadas antes de calcular as frações

Este bloco foi escrito e registado no Git antes de qualquer cálculo das frações *a* e *s*, antes de escrever o script
e antes de qualquer leitura da coluna `deriva` com os dados reais. Nenhum destes pontos muda o desenho registado: são
leituras de passagens que o registo deixa abertas, ou pormenores de formato. Se algum vier a ser considerado desvio,
está declarado aqui, antes do resultado.

1. **Fonte da marca.** As frações leem a coluna `deriva` da vista (`mae >= mae_b0_puro`, calculada no PostgreSQL em
   precisão dupla, sem arredondar e sem margem), como pede a tarefa («a partir da vista»). Não se recalcula a marca em
   Python. Publica-se, à parte, o número de janelas com |`mae` − `mae_b0_puro`| ≤ 1e-12 (empates numéricos, em que a
   ordem das somas poderia mudar a marca); se houver alguma, diz-se quantas e de que grupo e período, mas a leitura
   continua a usar a marca da vista.
2. **Grupos.** O grupo A é a lista fixa do registo, por (tipo, modelo, horizonte): A_MOMENTUM, A_MOMENTUM_ACEL e
   A_MOMENTUM_GT na categoria a 1, 4 e 8 semanas; os mesmos 3 na cor a 1 semana; o A_MOMENTUM_ACEL no tecido a 1
   semana (13 séries). O grupo B são as outras 41 séries da vista. A lista não se recalcula a partir de
   `ml.comparacao_atributo`; o script só confirma, como informação, se a tabela atual dá as mesmas 13 séries com o
   limite inferior do IC de 95 % do ganho acima de 0 em 2019 (se não der, diz-se, e os grupos não mudam).
3. **Verificações antes de ler** (se alguma falhar, o script não grava os CSV nem aplica a regra, e o desvio
   declara-se aqui antes de qualquer outra execução): 2 724 janelas, 2 538 / 102 / 84 por período, 54 séries, todas com
   4 origens; os 6 modelos monitorizados (sem o A_B0_PURO); grupo A com 13 séries, 611 janelas em 2019 e 29 no período
   seguinte; grupo B com 41 séries, 1 927 e 55; no período seguinte, 5 janelas por série a 1 semana, 2 a 4 semanas e 0
   a 8 semanas nos 4 modelos sem GT, e nenhuma nos 2 modelos com GT. Como informação, sem bloquear: o `execucao_id` das
   janelas (o registo diz que todas as linhas são da execução 11) e o ponto 2.
4. **Frações.** *a* = janelas assinaladas do grupo A em 2019 ÷ 611; *s* = janelas assinaladas do grupo A no período
   seguinte (`2019-12-23_a_2020-02`) ÷ 29. As janelas de transição publicam-se, mas não entram em *a* nem em *s*. A
   regra aplica-se com aritmética inteira, para não depender de arredondamentos: H1 (*a* ≤ 0,25) confirma-se se
   4 × assinaladas ≤ 611, isto é, com 152 ou menos janelas assinaladas; H2 (*s* ≥ 0,50) confirma-se se
   2 × assinaladas ≥ 29, isto é, com 15 ou mais.
5. **Texto a publicar (fixado agora; o script preenche só os números).** As frações escrevem-se como «*k* de *n*
   janelas (*x*,*x* %)», com uma casa decimal. Por ordem:
   - leitura de H1 e H2, conforme o caso:
     - H1 e H2 confirmadas: «Com a regra fixa da P-08 (janelas de 4 origens; alerta quando o MAE do modelo é maior ou
       igual ao do sazonal ingénuo nas mesmas linhas), o mecanismo comporta-se como descrito: nas 13 séries em que o
       modelo bate a referência no agregado de 2019, ficam assinaladas *k* de 611 janelas de 2019 (*x* %), e no período
       de 2019-12-23 a 2020-02 ficam assinaladas *k* de 29 (*x* %). Não é validação: o resultado agregado desse
       período já era conhecido (o momentum foi pior do que o sazonal ingénuo a 1 e a 4 semanas nos três tipos), e são
       29 janelas sobrepostas.»
     - só H1 refutada: «Regra ruidosa com janelas de 4 origens: nas 13 séries em que o modelo bate a referência no
       agregado de 2019, a regra assinala *k* de 611 janelas de 2019 (*x* %), mais de 1 em cada 4, num período em que
       estes modelos batem a referência no agregado; em produção daria alarmes a mais. Fica como limitação e proposta
       para produção; a janela não se muda aqui.» Segue-se: «No período de 2019-12-23 a 2020-02 ficam assinaladas *k*
       de 29 janelas (*x* %); o resultado agregado desse período já era conhecido, por isso este número mostra o
       mecanismo e não valida a regra.»
     - só H2 refutada: «Regra pouco sensível: no período de 2019-12-23 a 2020-02, em que o agregado já era
       desfavorável, ficam assinaladas *k* de 29 janelas do grupo A (*x* %), menos de metade.» Segue-se: «Em 2019
       ficam assinaladas *k* de 611 janelas do grupo A (*x* %), dentro do limite de 1 em cada 4; as origens de 2019
       serviram para escolher os modelos, por isso esta taxa é otimista.»
     - H1 e H2 refutadas: as duas frases de leitura acima («Regra ruidosa…» e «Regra pouco sensível…»), por esta
       ordem, sem as frases que se lhes seguem.
   - sempre, a seguir: «Nada disto é prova nova: as linhas são as da avaliação publicada, as origens de 2019 serviram
     para escolher os sinais, a referência e os modelos (a taxa de 2019 é, por isso, otimista), e o resultado agregado
     do período seguinte já era conhecido.»
   - grupo B, só descritivo: «Nas outras 41 séries (grupo B), em que o modelo já não batia a referência no agregado de
     2019, ficam assinaladas *k* de 1 927 janelas de 2019 (*x* %) e *k* de 55 do período seguinte (*x* %); aí, um
     alerta quer dizer que o modelo não bate a referência, e não deriva.»
   - alcance: «A monitorização é retrospetiva, sobre as previsões guardadas, e não diz se a rutura de março de 2020
     seria assinalada: as previsões guardadas acabam nas semanas-alvo de fevereiro de 2020.»
6. **Primeiro alerta depois de 2019-12-16.** Para cada série do grupo A (todas têm janelas com a origem final depois de
   2019-12-16: pelo menos uma de transição), a `data_alerta` da primeira janela assinalada, por ordem da origem final,
   entre as de transição e as do período seguinte; «sem alerta» se não houver nenhuma. Publica-se com o período dessa
   janela e o número de janelas e de assinaladas depois da fronteira, só como descrição e nunca como «deteção».
7. **`G_monitorizacao_janelas.csv`.** As 2 724 linhas da vista, com todas as colunas da vista e a coluna `grupo` (A ou
   B) à frente, ordenadas por tipo, modelo, horizonte e origem final. Reais com a representação mais curta e exata
   (`repr` do Python, que reproduz o valor em precisão dupla), booleanos `t`/`f` e nulos vazios, como o `\copy … CSV`
   do psql nos `G_*.csv` existentes; cabeçalho, vírgula e fim de linha LF.
8. **`G_monitorizacao_resumo.csv`.** Colunas `nivel, grupo, periodo, tipo, modelo_codigo, horizonte, janelas,
   janelas_assinaladas, fracao_assinaladas, fracao_registada, primeiro_alerta`:
   - `nivel = serie`: uma linha por grupo × período × tipo × modelo × horizonte, nos 3 períodos (2019, transição,
     período seguinte) e nas 54 séries (162 linhas), incluindo as combinações com 0 janelas (os modelos com GT e o
     horizonte de 8 semanas no período seguinte), em que a fração fica vazia; `primeiro_alerta` é a `data_alerta` da
     primeira janela assinalada dessa célula (vazia se não houver). O primeiro alerta do ponto 6 é o da linha de
     transição da série, ou, se essa estiver vazia, o da linha do período seguinte.
   - `nivel = grupo`: uma linha por grupo e período (6 linhas), com tipo, modelo, horizonte e `primeiro_alerta`
     vazios; `fracao_registada` vale `a` na linha (A, 2019) e `s` na linha (A, período seguinte), e fica vazia nas
     outras.
9. **Resumo MD5.** Por tabela, uma consulta SELECT numa transação só de leitura (a mesma das P-11 e seguintes):
   `SELECT count(*), md5(coalesce(string_agg(md5(x::text), '' ORDER BY md5(x::text)), '')) FROM <tabela> x`. O
   resumo global é o MD5 das linhas `tabela:linhas:md5`. Lê-se antes e depois do cálculo, dentro do script, e também à
   parte (`--so-md5`) antes e depois da execução. Além das 8 tabelas das regras comuns, entram `dw.dim_modelo` e
   `dw.dim_data`, que a vista também lê, e a própria vista `dw.vw_monitorizacao_modelo`. Se os resumos de antes e de
   depois diferirem, o script não grava os CSV.
10. **Uma só execução.** O script corre uma vez com os dados reais e grava os CSV. Depois corre o teste de integração
    do script, que repete o mesmo cálculo sem gravar e compara com os CSV gravados. Não há variantes, nem outras
    janelas, margens ou métricas.

### Testes do código novo, vistos a falhar e depois a passar

Ainda sem nenhuma leitura da coluna `deriva` com os dados reais:

- com um esqueleto de `src/analise/experiencia_monitorizacao.py` (as funções levantam `NotImplementedError`), os testes
  unitários de `tests/unitarios/test_experiencia_monitorizacao.py` falharam: 21 falhas e 1 aprovado (o que só confere
  a lista de tabelas do resumo MD5); com o código, passam os 22;
- uma verificação por mutação mostrou que os testes apanham cada uma de seis mudanças (H1 com `<` em vez de `<=`; H2
  com `>` em vez de `>=`; sem a verificação das janelas do período seguinte por série; sem a contagem dos empates;
  primeiro alerta só no período seguinte, sem as janelas de transição; marca recalculada pelo MAE em vez de lida da
  vista): 1 falha em cada caso, e 22 aprovados com o código original;
- o teste de integração `tests/test_experiencia_monitorizacao_dw.py::test_csv_publicados_existem` falhou, porque os
  dois CSV ainda não existiam. Os outros dois testes de integração desse ficheiro repetem o cálculo com os dados reais
  e só correm depois da execução publicada (ponto 10).

## Resultados

### Execução

- **Comando** (na raiz do *worktree* do ramo `exp-monitorizacao`, com a stack Docker a correr; cronometrado com o
  `time` do Git Bash):

  ```sh
  export OMP_NUM_THREADS=2
  .venv/Scripts/python.exe -m src.analise.experiencia_monitorizacao --so-md5     # MD5 à parte, antes
  .venv/Scripts/python.exe -m src.analise.experiencia_monitorizacao              # a execução (grava os 2 CSV)
  .venv/Scripts/python.exe -m pytest tests/test_experiencia_monitorizacao_dw.py tests/test_operacao_monitorizacao_dw.py -v -p no:cacheprovider
  .venv/Scripts/python.exe -m src.analise.experiencia_monitorizacao --so-md5     # MD5 à parte, depois
  ```

- **Data:** 2026-12-15; a execução correu das 10:27:53 às 10:28:01 UTC (relógio da máquina); a vista foi lida às
  10:27:59 (hora do servidor do DW).
- **Commit do código:** `537fd2f` (com a árvore de trabalho limpa; as decisões acima estão em `d1e9ab8`, das 10:17:35,
  anterior ao código e à execução).
- **Ambiente:** Python 3.14.7, NumPy 2.5.4, pandas 3.1.1, SQLAlchemy 2.1.8, psycopg2 2.9.13; PostgreSQL 16.15 no
  contentor do DW (base `visuelle_dw`).
- **Tempo:** 8,6 s de relógio (processo inteiro, com o arranque do Python); 4,1 s medidos dentro do script (MD5 antes,
  leitura, cálculo, MD5 depois e gravação). Código de saída 0.
- **Execuções com os dados reais:** uma só execução do script. Depois, o teste de integração do script repetiu o mesmo
  cálculo sem gravar no repositório e confirmou que os CSV publicados são iguais ao recálculo. Não houve variantes,
  nem outras janelas, margens ou métricas, nem escolha entre execuções.

### Resumo MD5

Quatro leituras, todas iguais: à parte antes (10:27:44, hora do servidor), dentro do script antes (10:27:59) e depois
do cálculo (10:28:00), e à parte depois (10:28:41, já depois dos testes de integração).

| Tabela | Linhas | MD5 |
|---|---:|---|
| dw.fact_previsao | 56 881 | `bd7b443316f1a8c7ceb2daae94bda7f9` |
| dw.fact_tendencia_atributo | 13 685 | `4c58a7268218f0b4481e191f5c682b91` |
| ml.avaliacao_deteccao | 76 | `866a26ee1bce789698eb2fa4b72b7a25` |
| ml.antecedencia_deteccao | 5 | `9f9a850dd87544589a0dd9f91a87172d` |
| ml.persistencia_alertas | 8 | `00b89116259aeb9b8b2895f3e9e9a5dc` |
| ml.comparacao_atributo | 126 | `f58f1b1b0374ca9b5caa10092fb9e3ec` |
| ml.robustez_deteccao | 28 | `09890f72375004b33b2d18fffd9d3040` |
| ml.robustez_leitura | 7 | `c475e95e966534b04cd5f22b30c19733` |
| dw.dim_modelo | 26 | `82bfe33ac5fa8539b2334b2f10506c7c` |
| dw.dim_data | 2 922 | `9caa3a36df67f17bb0dcf4b6c9d2f29b` |
| dw.vw_monitorizacao_modelo | 2 724 | `e82dd879653a405d2433b8076d5a8776` |

Resumo global, antes e depois: `9c6ce1d7ff9ee68805966c88d05060bd`. **Coincidem.** Das 8 tabelas das regras comuns, 6
têm os mesmos MD5 da P-11 (15/12, 03:56). `ml.avaliacao_deteccao` e `ml.antecedencia_deteccao` têm outros: foram
reescritas pela etapa `deteccao` na execução 129 (15/12), que, segundo o registo da integração, deu valores iguais
bit a bit aos de 14/12 e só mudou o `execucao_id`. A vista não lê essas duas tabelas.

### Verificações antes de ler

Todas passaram (lista de falhas vazia): 2 724 janelas; 2 538 de 2019, 102 de transição e 84 do período seguinte; 54
séries, todas com 4 origens, sem o A_B0_PURO; grupo A com 13 séries, 611 janelas em 2019 e 29 no período seguinte;
grupo B com 41 séries, 1 927 e 55; no período seguinte, 5 janelas por série a 1 semana, 2 a 4 semanas e 0 a 8 semanas
nos 4 modelos sem GT, e nenhuma nos modelos com GT. Como informação:

- as 2 724 janelas têm `execucao_id` = 11 (nenhuma junta linhas de execuções diferentes), como diz o registo;
- `ml.comparacao_atributo` é a da execução 127 e dá hoje as mesmas 13 séries do grupo A (limite inferior do IC de 95 %
  do ganho acima de 0 em 2019): nenhuma a mais, nenhuma em falta;
- 0 empates numéricos (|`mae` − `mae_b0_puro`| ≤ 1e-12) em todos os grupos e períodos: a marca da vista não depende da
  ordem das somas.

### O que já se sabia e o que é novo

Já se sabia, antes desta execução: o MAE agregado de cada modelo e do sazonal ingénuo por tipo × horizonte × período
(`ml.comparacao_atributo`, execução 127); que, no período de 2019-12-23 a 2020-02, o momentum foi pior do que o sazonal
ingénuo a 1 e a 4 semanas nos três tipos; que as 13 séries do grupo A batem a referência no agregado de 2019 (foi
assim que se escolheram, com as mesmas origens); as séries semana a semana de um atributo de cada vez no dashboard 3;
e, por desenho, as contagens de janelas. São novos o MAE por janela de 4 origens, as contagens de janelas assinaladas
(e, com elas, *a* e *s*) e as datas do primeiro alerta. Nada disto usa dados novos: as linhas são as da avaliação
publicada.

**Marcas que já podiam ter sido vistas (acrescentado na revisão cética).** O cartão do dashboard 4 que lê a mesma
vista («4 · Monitorização: última janela de 4 origens face ao sazonal ingénuo», cartão 60 do Metabase, criado a
2026-12-15 às 09:55:09 UTC, sobre `visuelle_dw`) mostra a última janela de cada série de um tipo, com a marca. Segundo
o registo de consultas do Metabase (`metabase_app.query_execution`, lido por SELECT numa transação só de leitura), esse
cartão correu três vezes antes desta experiência, sempre dentro do dashboard 4 e com o utilizador administrador: às
09:59:27 (0 linhas), às 10:06:04 (18 linhas) e às 10:10:15 (18 linhas). Foram três passagens pelos 8 dashboards
(09:58–10:02, 10:04–10:07 e 10:09–10:11). Depois das 10:11:32 não há nenhuma consulta no Metabase, e esta experiência
começou às 10:14:44. O registo não guarda o filtro usado. Com o filtro de tipo por omissão (categoria), as 18 linhas
incluem 4 das 29 janelas do grupo A que entram em *s*: as últimas do A_MOMENTUM e do A_MOMENTUM_ACEL a 1 e a 4 semanas,
todas assinaladas. Incluem também 5 janelas de transição do grupo A. Não sabemos se alguém leu essa tabela. O desenho, a
regra e os limiares vêm do registo de 14/12, anterior a tudo isto, e a leitura é mecânica, por isso nada muda. Mas a
frase «nenhuma marca […] foi mostrada antes da execução» só vale para os testes e para o script (desvio 6).

### Janelas assinaladas por grupo e período

| Grupo | Período | Janelas | Assinaladas | Fração | Na regra |
|---|---|---:|---:|---:|---|
| A | 2019 | 611 | 100 | 0,1637 (16,4 %) | *a* |
| A | transição | 27 | 8 | 0,2963 (29,6 %) | — (não entra) |
| A | 2019-12-23_a_2020-02 | 29 | 17 | 0,5862 (58,6 %) | *s* |
| B | 2019 | 1 927 | 1 226 | 0,6362 (63,6 %) | só descritivo |
| B | transição | 75 | 53 | 0,7067 (70,7 %) | — (não entra) |
| B | 2019-12-23_a_2020-02 | 55 | 36 | 0,6545 (65,5 %) | só descritivo |

Frações exatas, com precisão total, em `G_monitorizacao_resumo.csv` (linhas `nivel = grupo`).

### Aplicação mecânica da regra de leitura

- *a* = 100 / 611 = 0,16366612111292964. H1 (*a* ≤ 0,25) em aritmética inteira: 4 × 100 = 400 ≤ 611. **H1
  confirmada.** H1 só seria refutada com 153 ou mais janelas assinaladas (mais 53).
- *s* = 17 / 29 = 0,5862068965517241. H2 (*s* ≥ 0,50): 2 × 17 = 34 ≥ 29. **H2 confirmada.** H2 seria refutada com 14
  ou menos janelas assinaladas: a margem é de 3 janelas em 29.
- As duas confirmadas: aplica-se a primeira linha da regra, **«o mecanismo comporta-se como descrito»**, com a frase
  de que não é validação na mesma frase do resultado. No texto fixado no ponto 5, a ressalva vinha numa frase à parte;
  a revisão juntou-a à frase do resultado, como pede o registo (desvio 5). As leituras «regra ruidosa» e «regra pouco
  sensível» não se aplicam.
- Grupo B: só descritivo, com a frase de que estes alertas não são deriva.

### Texto exato a publicar

O texto fixado no ponto 5, com os números preenchidos pelo script. A revisão cética mudou só a pontuação da primeira
frase, para a ressalva «não é validação» ficar na mesma frase do resultado, como pede o registo (desvio 5). O texto
sai de `texto_publicar` com os CSV publicados:

> Com a regra fixa da P-08 (janelas de 4 origens; alerta quando o MAE do modelo é maior ou igual ao do sazonal ingénuo
> nas mesmas linhas), o mecanismo comporta-se como descrito: nas 13 séries em que o modelo bate a referência no
> agregado de 2019, ficam assinaladas 100 de 611 janelas de 2019 (16,4 %), e no período de 2019-12-23 a 2020-02 ficam
> assinaladas 17 de 29 (58,6 %); não é validação, porque o resultado agregado desse período já era conhecido (o
> momentum foi pior do que o sazonal ingénuo a 1 e a 4 semanas nos três tipos) e são 29 janelas sobrepostas. Nada
> disto é prova nova: as linhas são as da avaliação publicada, as origens de 2019 serviram para escolher os sinais,
> a referência e os modelos (a taxa de 2019 é, por isso, otimista), e o resultado agregado do período seguinte já era
> conhecido. Nas
> outras 41 séries (grupo B), em que o modelo já não batia a referência no agregado de 2019, ficam assinaladas 1 226
> de 1 927 janelas de 2019 (63,6 %) e 36 de 55 do período seguinte (65,5 %); aí, um alerta quer dizer que o modelo
> não bate a referência, e não deriva. A monitorização é retrospetiva, sobre as previsões guardadas, e não diz se a
> rutura de março de 2020 seria assinalada: as previsões guardadas acabam nas semanas-alvo de fevereiro de 2020.

### Primeiro alerta depois de 2019-12-16 (grupo A; só descrição, não é «deteção»)

Data em que o alerta podia ser dado (`data_alerta`) da primeira janela assinalada com a origem final depois de
2019-12-16, contando as de transição.

| Tipo | Modelo | h | Janelas depois | Assinaladas depois | Primeiro alerta | Período dessa janela | Origem final |
|---|---|---:|---:|---:|---|---|---|
| categoria | A_MOMENTUM | 1 | 8 | 2 | 2020-01-13 | transição | 2019-12-30 |
| categoria | A_MOMENTUM | 4 | 5 | 5 | 2020-01-27 | transição | 2019-12-23 |
| categoria | A_MOMENTUM | 8 | 1 | 0 | sem alerta | — | — |
| categoria | A_MOMENTUM_ACEL | 1 | 8 | 2 | 2020-02-17 | período seguinte | 2020-02-03 |
| categoria | A_MOMENTUM_ACEL | 4 | 5 | 5 | 2020-01-27 | transição | 2019-12-23 |
| categoria | A_MOMENTUM_ACEL | 8 | 1 | 0 | sem alerta | — | — |
| categoria | A_MOMENTUM_GT | 1 | 1 | 0 | sem alerta | — | — |
| categoria | A_MOMENTUM_GT | 4 | 1 | 1 | 2020-01-27 | transição | 2019-12-23 |
| categoria | A_MOMENTUM_GT | 8 | 1 | 0 | sem alerta | — | — |
| cor | A_MOMENTUM | 1 | 8 | 2 | 2020-02-17 | período seguinte | 2020-02-03 |
| cor | A_MOMENTUM_ACEL | 1 | 8 | 3 | 2020-01-27 | período seguinte | 2020-01-13 |
| cor | A_MOMENTUM_GT | 1 | 1 | 0 | sem alerta | — | — |
| tecido | A_MOMENTUM_ACEL | 1 | 8 | 5 | 2020-01-27 | período seguinte | 2020-01-13 |

As 5 séries sem alerta têm uma só janela depois da fronteira (de transição): os modelos com GT acabam em 2019-12-23 e,
a 8 semanas, a última origem é também 2019-12-23.

### Por série do grupo A (assinaladas / janelas)

| Tipo | Modelo | h | 2019 | Transição | Período seguinte |
|---|---|---:|---:|---:|---:|
| categoria | A_MOMENTUM | 1 | 4 / 47 | 1 / 3 | 1 / 5 |
| categoria | A_MOMENTUM | 4 | 4 / 47 | 3 / 3 | 2 / 2 |
| categoria | A_MOMENTUM | 8 | 9 / 47 | 0 / 1 | — |
| categoria | A_MOMENTUM_ACEL | 1 | 6 / 47 | 0 / 3 | 2 / 5 |
| categoria | A_MOMENTUM_ACEL | 4 | 4 / 47 | 3 / 3 | 2 / 2 |
| categoria | A_MOMENTUM_ACEL | 8 | 9 / 47 | 0 / 1 | — |
| categoria | A_MOMENTUM_GT | 1 | 5 / 47 | 0 / 1 | — |
| categoria | A_MOMENTUM_GT | 4 | 4 / 47 | 1 / 1 | — |
| categoria | A_MOMENTUM_GT | 8 | 11 / 47 | 0 / 1 | — |
| cor | A_MOMENTUM | 1 | 10 / 47 | 0 / 3 | 2 / 5 |
| cor | A_MOMENTUM_ACEL | 1 | 7 / 47 | 0 / 3 | 3 / 5 |
| cor | A_MOMENTUM_GT | 1 | 14 / 47 | 0 / 1 | — |
| tecido | A_MOMENTUM_ACEL | 1 | 13 / 47 | 0 / 3 | 5 / 5 |
| **total** | | | **100 / 611** | **8 / 27** | **17 / 29** |

As 41 séries do grupo B, e a primeira data de alerta de cada célula, estão em `G_monitorizacao_resumo.csv`.

### Observações descritivas (não mudam a leitura)

- A regra lê-se no grupo, e não série a série. Em 2019, duas séries do grupo A ficam acima de 1 janela em cada 4: a
  cor com o A_MOMENTUM_GT a 1 semana (14 de 47, 29,8 %) e o tecido com o A_MOMENTUM_ACEL a 1 semana (13 de 47, 27,7 %).
  As outras 11 ficam entre 8,5 % e 23,4 %.
- *s* depende de poucas séries: as 4 janelas a 4 semanas estão todas assinaladas, e a 1 semana são 13 de 25 (52,0 %),
  das quais 5 de 5 no tecido com o A_MOMENTUM_ACEL e 1 de 5 na categoria com o A_MOMENTUM.
- No grupo B, a fração quase não muda entre 2019 (63,6 %) e o período seguinte (65,5 %). O registo não previa nenhum
  valor para estas frações; diz só que, nestas séries, um alerta quer dizer que o modelo não bate a referência na
  janela, e não deriva.
- Parte do contraste entre *a* e *s* vem da escolha do grupo: as 13 séries foram escolhidas por baterem a referência
  nas mesmas origens de 2019, por isso era de esperar que *a* saísse baixa, e qualquer regresso à média no período
  seguinte tende a subir *s*, haja ou não deriva. É mais uma razão para não ler o resultado como validação da regra.

### Ficheiros gravados

- `docs/relatorio/anexos/repositorio/G_monitorizacao_janelas.csv`: 2 724 janelas + cabeçalho (16 colunas), precisão
  total; MD5 do ficheiro gravado `9432bd35be9214a8bc1e658badff80f3`.
- `docs/relatorio/anexos/repositorio/G_monitorizacao_resumo.csv`: 162 linhas `serie` + 6 linhas `grupo` + cabeçalho;
  MD5 `8c7f2c56fc372ef27b6b127056714b7c`.

(MD5 dos ficheiros com fim de linha LF, como o script os grava; no *checkout* em Windows o Git pode convertê-los.)

### Testes depois da execução

`tests/test_experiencia_monitorizacao_dw.py` (3) e `tests/test_operacao_monitorizacao_dw.py` (3), às 10:28:22 UTC: **6
aprovados** em 11,23 s. O teste dos CSV publicados, que tinha falhado antes da execução, passa agora, e o recálculo
deu ficheiros iguais aos gravados.

### Desvios ao registo

Nenhum no desenho, na regra nem nos limiares. Pontos a declarar:

1. **Correção de uma frase do bloco de decisões.** Ali diz-se que o bloco foi escrito «antes de qualquer leitura da
   coluna `deriva` com os dados reais», e na subsecção dos testes, «ainda sem nenhuma leitura da coluna `deriva`». Não
   é exato: o teste de integração do registo `test_vista_igual_ao_recalculo_em_pandas`, corrido às 10:14:44, antes do
   commit das decisões (`d1e9ab8`, 10:17:35), lê a coluna para a comparar com o recálculo. O teste só dá aprovado ou
   reprovado: não mostrou nenhuma marca, contagem nem fração, e nenhum código desta experiência calculou ou mostrou
   nada disso antes da execução das 10:27:53. Deixamos a frase como foi registada e corrigimo-la aqui. O cartão do
   dashboard 4, que correu antes, é outro caso (desvio 6).
2. **Resumo MD5 alargado.** Além das 8 tabelas das regras comuns, entram `dw.dim_modelo`, `dw.dim_data` e a vista
   (decidido no ponto 9, antes de correr). Não muda nada do desenho.
3. **Primeiro alerta.** Publica-se neste ficheiro e obtém-se do resumo (a linha de transição da série, ou, se estiver
   vazia, a do período seguinte), como decidido no ponto 8 antes de correr; não há um terceiro CSV.
4. **Por fazer, fora deste ramo.** Ficam para a integração, que propaga os resultados: a tabela curta do Anexo G
   (exportada pelo `gerar_anexo_g.py`), o parágrafo do cap. 9 com a leitura obtida, o RM7 a passar a «parcial» e as
   contagens de inventário que o registo indica. Este ramo não edita o relatório, o `gerar_anexo_g.py`, o
   `docs/ideias.md`, o `docs/diario.md` nem os ADR.
5. **Texto a publicar: a ressalva na mesma frase (correção da revisão cética).** O registo diz, para H1 e H2
   confirmadas: «Escreve-se, na mesma frase, que não é validação». O texto fixado no ponto 5 punha um ponto final
   antes de «Não é validação», ficando a ressalva numa frase à parte, que se pode citar sem ela. A revisão trocou
   «(*x* %). Não é validação: o resultado […] já era conhecido (…), e são» por «(*x* %); não é validação, porque o
   resultado […] já era conhecido (…) e são». O conteúdo não muda e a correção não depende do resultado: segue o
   registo, que prevalece sobre o ponto 5. Mudou o modelo do texto em `leitura` e o teste
   `test_leitura_mecanica`, visto primeiro a falhar com o texto antigo. Os CSV não mudam, porque não têm texto. O
   ponto 5 fica como foi registado.
6. **Marcas que já podiam ter sido vistas no Metabase (encontrado na revisão cética).** Antes desta experiência, o
   cartão do dashboard 4 que lê a vista correu duas vezes com 18 linhas (às 10:06:04 e às 10:10:15). Com o filtro por
   omissão, essas linhas mostram 4 das 29 janelas que entram em *s*, todas assinaladas (pormenor em «O que já se sabia
   e o que é novo»). Não sabemos se alguém as leu. Não muda o desenho, a regra, os limiares nem a leitura, que é
   mecânica. Muda só o que se pode dizer sobre o que já se sabia: o grupo não pode afirmar que nenhuma marca da vista
   tinha sido mostrada antes da execução.

## Revisão cética (2026-12-15)

Revisão do registo P-08 (`docs/ideias.md`), do código (`git diff 4fad334...f9adf0f`) e deste ficheiro, ponto por
ponto, no *worktree* do ramo `exp-monitorizacao`. Só SELECT, em transações só de leitura (no DW principal e no
`metabase_app`).

- **Desenho.** A vista (script 18, já integrado) segue os passos 1 a 6 da regra: emparelha cada linha com a do
  A_B0_PURO no mesmo atributo, origem e semana-alvo; usa janelas `ROWS BETWEEN 3 PRECEDING AND CURRENT ROW` e só as
  completas; calcula o MAE como Σ erros / n de todas as linhas, em precisão dupla (`valor_previsto` e `valor_real` são
  `double precision`); marca `mae >= mae_b0_puro` sem margem; dá `data_alerta` = fim da semana-alvo + 1; e usa a
  fronteira 2019-12-16. O script usa a lista fixa do grupo A, a regra em aritmética inteira (4*k* ≤ *n* e 2*k* ≥ *n*,
  testada nos limites 152/153 e 14/15) e não corre variantes. A transição publica-se e fica fora de *a* e de *s*.
- **Números recalculados a partir dos CSV publicados** (pandas, sem bases): 2 724 janelas (2 538 / 102 / 84); a marca
  coincide com `mae >= mae_b0_puro` nas 2 724, e a menor |`mae` − `mae_b0_puro`| é 2,4e-6, por isso não há empates; o
  ganho, a `data_alerta` (origem final + 7*h* + 7 dias), a origem inicial (origem final − 21 dias) e o período batem
  nas 2 724; todas da execução 11 e com 4 origens. Grupo A: 100/611 em 2019, 8/27 na transição e 17/29 no período
  seguinte. Grupo B: 1 226/1 927, 53/75 e 36/55. As 162 linhas por série do resumo e os 13 primeiros alertas coincidem
  com o recálculo. Os factos citados no texto («o momentum foi pior do que o sazonal ingénuo a 1 e a 4 semanas nos três
  tipos») confirmam-se em `ml.comparacao_atributo` (execução 127): A_MOMENTUM e A_MOMENTUM_ACEL com ganho negativo a 1 e
  a 4 semanas nos três tipos, no período seguinte.
- **Determinismo.** Uma segunda execução do mesmo comando, às 10:33 UTC, com `--saida` numa pasta temporária fora do
  repositório (o mesmo desenho, sem gravar no repositório), deu ficheiros com os mesmos MD5 dos publicados
  (`9432bd35be9214a8bc1e658badff80f3` e `8c7f2c56fc372ef27b6b127056714b7c`) e a mesma leitura. O texto antigo era
  igual, carácter a carácter, ao bloco publicado antes da correção do desvio 5.
- **MD5.** Resumo à parte às 10:33:25 (hora do servidor): global `9c6ce1d7ff9ee68805966c88d05060bd`, igual às quatro
  leituras do executor, e a execução de verificação leu-o igual antes e depois. A execução 129 (`deteccao`, das 09:47
  às 09:51 de 15/12, em `ctl.execucao`) é posterior à P-11 (03:56), o que explica os 2 MD5 diferentes da P-11.
- **Testes.** Com um esqueleto do módulo gerado automaticamente (o corpo de cada função trocado por
  `NotImplementedError`), os testes unitários deram 21 falhas e 1 aprovado; com o código, 22 aprovados. Os 6 testes de
  integração da P-08 passam. `ruff check .` passa. A bateria unitária (`pytest -m unitario`) deu 568 aprovados e 1
  ignorado (falta o pandoc) antes das correções; os números depois das correções estão no fim desta secção.
- **Texto.** O texto não diz que o resultado é independente nem usa as palavras evitadas no projeto, e declara o que
  já se sabia. Correções: a ressalva passa para a mesma frase (desvio 5); nas observações, tirámos «como o registo
  previa» do grupo B (o registo não previa nenhum valor) e trocámos «sai baixa por construção» por «era de esperar que
  saísse baixa»; no código, `actual` passou a `atual`. Acrescentámos o desvio 6 e as marcas que já podiam ter sido
  vistas.
- **Depois das correções:** `ruff check .` passa; `pytest -m unitario` dá 568 aprovados e 1 ignorado; os 6 testes de
  integração da P-08 passam (10:44:46 UTC); o resumo MD5 à parte, às 10:45:05 (hora do servidor), continua
  `9c6ce1d7ff9ee68805966c88d05060bd`; os dois CSV continuam com os mesmos MD5.
- **Leitura.** Não muda: **«o mecanismo comporta-se como descrito»** (*a* = 100/611 = 16,4 %, H1 confirmada;
  *s* = 17/29 = 58,6 %, H2 confirmada).
