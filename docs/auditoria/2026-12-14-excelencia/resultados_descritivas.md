# Resultados das análises descritivas E52 (P-14 a P-18)

**Registo:** `docs/ideias.md`, secção «Pré-registo do programa de excelência (P-08 a P-23)», registos P-14 a P-18 e
parágrafo «Regras comuns às P-11, P-12 e P-14 a P-18». O registo entrou nos commits `8abf2e7` e `e722cf5`
(2026-12-14), antes do primeiro commit do código que o executa (`5cf54d6`, 2026-12-15).

**Código:** `src/analise/experiencia_descritivas.py` (só de leitura), com 32 testes unitários em
`tests/unitarios/test_experiencia_descritivas.py` e 3 testes de integração só de leitura em
`tests/test_excelencia_e52_descritivas.py`. Commits: `5cf54d6` (script e testes, antes de qualquer execução) e
`40223d0` (correção de um erro de programação da parte d, antes de a repetir; ver «Execução»).

**Nenhuma destas partes tem hipótese.** Diz-se o que se mede e escreve-se só a frase fixada no registo. Os
resultados principais (P-04 a P-07) e as métricas publicadas não mudam. As cinco partes correram, por esta ordem, uma
de cada vez; nenhuma ficou por executar.

## Leituras obtidas (texto a publicar, conforme as regras registadas)

- **P-14:** por painel e por período, «em *x* de *n* origens, o `A_MOMENTUM` erra menos do que o sazonal ingénuo»,
  com os 18 pares (*x*, *n*) da tabela da P-14 (por exemplo, categoria a 1 semana: 42 de 50 em 2019 e 5 de 8 de
  2019-12-23 a 2020-02).
- **P-15:** em 2018 e em 2019, o grupo com maior ΔWAPE média no M2 é o dos talões, e é o mesmo no ΔSpearman.
- **P-16:** na população A, a ACF52 mediana dá «moderada» nos três tipos (categoria 0,333; cor 0,268; tecido 0,375).
- **P-17:** a P-05 (2019) e a H1 (2018) são **robustas à configuração** (leitura sem IC, mais fraca do que a oficial,
  que não a substitui); «a H2 fica refutada em todas as configurações»; «o tamanho do treino, sozinho, não explica a
  H2» (0,4608 contra 0,4466 da regra).
- **P-18:** só números, sempre com o n; as diferenças entre segmentos que aparecem nos dois anos e no mesmo sentido
  estão listadas na secção da P-18, só como descrição. (e2): o `A_MOMENTUM` tem ganho > 0 a 1 semana, no período
  «2019», em 17 de 22 categorias, 10 de 10 cores e 16 de 22 tecidos.

**O que já se sabia antes de correr (registo), e que o texto deve dizer ao lado de cada leitura.** P-14: as médias
por período e os seus IC já estavam publicados (`ml.comparacao_atributo`), e o período de 2019-12-23 a 2020-02 já se
sabia desfavorável (dashboard 4); só a série por origem é nova. P-15: a ablação já respondia à pergunta «o M2 é só os
talões?» (WAPE de 2019: 0,490 no M0, 0,449 só com os talões, 0,426 no M2), por isso era de esperar que os talões
fossem o grupo de maior peso; a permutação acrescenta a repartição dentro do M2, não uma prova à parte. P-16: nos
termos da população A, a percentagem de semanas com intensidade é > 50 % por construção, e a ACF52 está ligada por
construção ao erro do sazonal ingénuo dentro da amostra. P-17: o registo já dizia que, com as margens oficiais, a
parte da WAPE era quase previsível. P-18: as métricas globais por corte e o viés global negativo do produto já
estavam publicados; os segmentos são novos.

## Regras comuns, como se aplicaram

- **Só leitura.** O script liga-se ao DW principal (`visuelle_dw`) com `default_transaction_read_only = on` e
  confirma-o antes de ler; só faz SELECT. Não escreve no DW principal nem na base de demonstração, não cria tabelas
  `ml`, vistas nem scripts SQL, e não altera nenhum módulo existente de `src/analise/`. Um teste de integração
  confirma que essa ligação recusa uma escrita.
- **Resumo MD5 (por SELECT).** Para cada uma das 8 tabelas das regras comuns (`dw.fact_previsao`,
  `dw.fact_tendencia_atributo`, `ml.avaliacao_deteccao`, `ml.antecedencia_deteccao`, `ml.persistencia_alertas`,
  `ml.comparacao_atributo`, `ml.robustez_deteccao` e `ml.robustez_leitura`):
  `SELECT count(*), md5(coalesce(string_agg(md5(x::text), '' ORDER BY md5(x::text)), '')) FROM <tabela> x`
  (o MD5 dos MD5 das linhas, ordenados: não depende da ordem física). O resumo global é o MD5 de
  `tabela:linhas:md5` das 8 tabelas, juntas por `;`. O script calcula-o antes de ler e, numa ligação nova, depois de
  calcular; se os dois diferirem, não grava nenhum CSV. Nas cinco execuções completas, os 10 resumos (antes e depois)
  são iguais entre si, tabela a tabela (tabela na secção da P-14; global `6a9c0ed5d71788ed362d6a153a69eb1c`). No
  fecho, a 2026-12-15 às 09:22:52 (UTC), o mesmo SELECT deu o mesmo resumo global.
- **Saídas.** O registo das P-14 a P-18 diz que as saídas são CSV em `docs/auditoria/` («pasta provisória
  `docs/auditoria/excelencia/`»), **fora do Anexo G**. O pedido de execução indicava `docs/relatorio/anexos/repositorio/`
  para os CSV de todas as experiências; aqui prevalece o registo, e os CSV ficam nesta pasta
  (`docs/auditoria/2026-12-14-excelencia/`), com o formato dos `G_*.csv`: vírgula, cabeçalho, fim de linha LF,
  UTF-8, nulos vazios e precisão total. Não muda o desenho: é a pasta que o registo indica.
- **Testes.** Os 29 testes unitários do primeiro commit (dados sintéticos, sem bases) foram vistos primeiro a falhar
  (erro de importação: sem o módulo) e depois a passar; os 3 do segundo commit também (ver «Execução»). Depois das
  cinco execuções, a 2026-12-15, passaram os 32 testes unitários (`pytest tests/unitarios/test_experiencia_descritivas.py`:
  32 aprovados) e os 3 de integração (`pytest -m integracao tests/test_excelencia_e52_descritivas.py`: 3 aprovados;
  só leitura, sem gravar CSV). As contagens de testes do relatório não se atualizam aqui: recontam-se uma só vez, no
  fecho (E37).

## Decisões de implementação, tomadas antes de correr

O registo não fixa estes pormenores. Ficaram decididos no código e nos testes do commit `5cf54d6`, anterior às
execuções, antes de ver qualquer resultado, e não mudaram depois.

1. **Ganho móvel da P-14 entre períodos.** A P-14 remete para a definição Σe/Σe0 da P-08: a janela que termina na
   origem o_k junta as 4 origens consecutivas da série, e as 3 primeiras origens não fecham janela. A janela não
   para na fronteira de 2019-12-16; o CSV traz o período da janela («2019», «transição» ou o período seguinte), como
   na P-08. O ganho móvel só entra na figura; a frase fixada usa o ganho por origem.
2. **Treino do M0 e do M2 (P-15, P-17, P-18).** `ajustar_modelos` replica `deteccao_precoce._ajustar` só para os dois
   modelos e com os hiperparâmetros à escolha (o `_ajustar` treina os quatro com `PARAMETROS_HGB` fixo). Usa a mesma
   `_codificar` e as mesmas colunas; um teste unitário prova que, com `PARAMETROS_HGB`, as previsões são iguais às de
   `_ajustar` (bit a bit). Cada parte confirma também, com os dados reais, que as previsões de 2019 são iguais às de
   `dw.fact_previsao` e as métricas por corte iguais às de `ml.avaliacao_deteccao`.
3. **Resumo por tipo da P-16.** Dá-se n, excluídos, mediana, quartis (interpolação linear) e IIQ = Q3 − Q1 para as
   três medidas por atributo; só a ACF52 da população A entra na frase. Uma série com variância nula num dos lados do
   par ficaria sem ACF52 (correlação indefinida) e contaria como excluída; não aconteceu (os 2 excluídos da população
   A têm menos de 26 pares).
4. **Curva de aprendizagem da P-17.** O tamanho da subamostra é fração × n arredondado de forma convencional
   (metade para cima: 821,5 → 822); as linhas sorteiam-se com `np.random.default_rng(semente).choice(n, k,
   replace=False)` e mantêm a ordem original do treino (a ordem conta para as dobras da codificação).
5. **Tercis da P-18.** Os quantis 1/3 e 2/3 calculam-se, em cada corte, sobre os produtos de teste com alvo (a
   população de todas as métricas). Só o corte de 2019-10-01 tem produtos de teste sem alvo (2).
6. **Comentários na P-18.** Para aplicar a regra «só se comenta se aparecer nos dois anos e no mesmo sentido» de
   forma mecânica, compara-se, em S2 e em S3, a ordem dos segmentos em cada métrica e modelo nos dois anos (no S2, a
   ordem dos três tercis tem de ser a mesma). Em S1 (15 categorias) só se publicam os números.
7. **Verificações acrescentadas às registadas.** Param a parte, sem gravar, se falharem: na P-14, além do ganho, o `n`
   e o número de origens por período têm de ser os de `ml.comparacao_atributo`; na P-16, a população A tem de ter os
   54 termos do registo (22, 10 e 22); na P-17, os tamanhos do treino dos cortes de 2018 têm de ser os do registo
   (1 583, 1 932, 2 316 e 2 767) e o valor de `prec_top10_vendas_d14` tem de ser único. Na P-18, o script imprime as
   contagens do S1 e do S3 ao lado das do registo.
8. **Viés de 2019 face a `dw.vw_avaliacao_modelo` (P-18; desvio ao registo, só na verificação).** O registo pede que
   «o viés por corte de 2019 reproduz[a] `dw.vw_avaliacao_modelo`», mas a vista, no nível produto, só expõe a média
   dos 4 cortes (`avg(vies)` sobre `prod_corte`, `database/dw/14_metricas_smape_rmse.sql`), e não o viés de cada
   corte. A comparação corte a corte não é executável com a vista. Decisão mínima, fixada no código de `5cf54d6`
   antes de qualquer execução: calcula-se o viés de cada corte de 2019 e compara-se a sua média com a da vista, no M0
   e no M2. Como as previsões de cada corte de 2019 são iguais às de `dw.fact_previsao` (diferença 0, verificação
   registada), o viés de cada corte é o mesmo que a vista calcula antes de fazer a média.

## Execução

- **Ordem e máquina.** As partes correram a 2026-12-15 (hora de Portugal continental, igual a UTC), na raiz do
  worktree do ramo, com a stack Docker a correr e outras tarefas pesadas do programa em paralelo na mesma máquina
  (8 processadores lógicos).
- **Fios do OpenMP.** A parte b correu com os fios por omissão e demorou 66 min, por causa da sobrecarga da máquina
  (com 8 fios por processo e vários processos, o `HistGradientBoostingRegressor` passa a maior parte do tempo à
  espera). As partes c, d e e correram com `OMP_NUM_THREADS=1`. Antes de o fazer confirmou-se, com dados sintéticos,
  que as previsões do `HistGradientBoostingRegressor` com 1 e com 8 fios são iguais bit a bit (a mesma verificação,
  repetida no fecho, deu o mesmo: diferença máxima 0); com os dados reais, as
  verificações registadas da P-17 e da P-18 deram diferença 0 face a `dw.fact_previsao` e a
  `ml.avaliacao_deteccao`. A variável não muda dados, modelos, hiperparâmetros, sementes nem métricas.
- **Parte d: uma execução parou sem resultados.** A primeira execução da parte d (commit `5cf54d6`, às 05:04, 6 min
  19 s) parou com `KeyError: nan` depois da grelha, sem imprimir nem gravar nenhum resultado: com o pandas 3, o nulo
  da configuração da regra sem modelo passa a NaN, e o código procurava os hiperparâmetros da configuração NaN. A
  correção (commit `40223d0`) só muda essa passagem; entrou com um teste da função nova, visto a falhar, e com dois
  testes de ponta a ponta das partes d e e com dados sintéticos (o da parte d falha com o código de `5cf54d6`, com o
  mesmo erro, e passa com a correção). A parte d correu então de raiz, uma vez, e a parte e correu uma vez no mesmo
  commit. Não houve escolha entre execuções: a execução interrompida não produziu nenhum número.
- **Outras partes.** As partes a, b, c e e correram uma vez cada; nenhuma correu de novo depois de dar resultados, e
  não se correram variantes. O terceiro teste de integração volta a calcular a P-14 em memória, sem gravar CSV, só
  para conferir as origens por horizonte e os 6 modelos; não produz números para escolher.
- **Tempo de execução (relógio).** P-14: 28,4 s; P-15: 66 min 32 s; P-16: 20,6 s; P-17: 7 min 36 s; P-18: 40,0 s.
  Ao todo, 75 min 36 s nas cinco execuções com resultados, mais 6 min 19 s da execução da parte d que parou sem
  resultados.


## P-14 (E52-a) — Ganho face ao sazonal ingénuo por origem

**Comando** (raiz do repositório): `.venv/Scripts/python.exe -m src.analise.experiencia_descritivas --parte a`.
**Data:** 2026-12-15, início às 03:56:18 (UTC); 12,5 s dentro do script, 28,4 s de relógio. **Commit:** `5cf54d6`
(árvore sem alterações ao código; só ficheiros desta pasta por gravar).

**Resumo MD5 (antes | depois):**

| Tabela | Linhas | MD5 antes | MD5 depois |
|---|---:|---|---|
| `dw.fact_previsao` | 56 881 | `bd7b443316f1a8c7ceb2daae94bda7f9` | `bd7b443316f1a8c7ceb2daae94bda7f9` |
| `dw.fact_tendencia_atributo` | 13 685 | `4c58a7268218f0b4481e191f5c682b91` | `4c58a7268218f0b4481e191f5c682b91` |
| `ml.avaliacao_deteccao` | 76 | `ac9c4e13c6e97ca00b569d5107b7949a` | `ac9c4e13c6e97ca00b569d5107b7949a` |
| `ml.antecedencia_deteccao` | 5 | `28e6ed23bc1e9b34a7af13233f75de8e` | `28e6ed23bc1e9b34a7af13233f75de8e` |
| `ml.persistencia_alertas` | 8 | `00b89116259aeb9b8b2895f3e9e9a5dc` | `00b89116259aeb9b8b2895f3e9e9a5dc` |
| `ml.comparacao_atributo` | 126 | `f58f1b1b0374ca9b5caa10092fb9e3ec` | `f58f1b1b0374ca9b5caa10092fb9e3ec` |
| `ml.robustez_deteccao` | 28 | `09890f72375004b33b2d18fffd9d3040` | `09890f72375004b33b2d18fffd9d3040` |
| `ml.robustez_leitura` | 7 | `c475e95e966534b04cd5f22b30c19733` | `c475e95e966534b04cd5f22b30c19733` |
| **global** | | `6a9c0ed5d71788ed362d6a153a69eb1c` | `6a9c0ed5d71788ed362d6a153a69eb1c` (coincidem) |

**Verificações:** 47 446 linhas do nível atributo com `valor_real`; 40 048 linhas dos 6 modelos emparelhadas com o
`A_B0_PURO` na mesma (atributo, origem, semana-alvo), sem nenhuma em falta. Somando as origens de cada período, o
ganho reproduz `ganho_vs_b0_puro` de `ml.comparacao_atributo` nas 108 células (6 modelos × 3 tipos × 3 horizontes ×
2 períodos): diferença máxima 6,7e-16 (registo: ≤ 1e-9), com `n` e `n_origens` iguais. Origens do `A_MOMENTUM`: 58
a 1 semana (2019-01-07 a 2020-02-10), 55 a 4 semanas (até 2020-01-20) e 51 a 8 semanas (até 2019-12-23), como no
registo. Cada origem tem entre 4 e 22 termos emparelhados nos 6 modelos, e entre 9 e 22 no `A_MOMENTUM` (registo:
«no máximo 22»).

**Saídas:** `E52a_ganho_por_origem.csv` (2 886 linhas: tipo × horizonte × modelo × origem, com n, Σe, Σe0, ganho,
período, janela de 4 origens, Σe e Σe0 da janela e ganho móvel) e a figura estática `E52a_ganho_por_origem.png`,
desenhada em Typst por `E52a_ganho_por_origem.typ` a partir do CSV (9 painéis do `A_MOMENTUM`, pontos por origem,
ganho móvel de 4 origens, referência em 0 e separação entre os dois períodos; o comando de geração está no cabeçalho
do `.typ`).

**Resultados (`A_MOMENTUM`; origens com ganho > 0, isto é, Σe < Σe0):**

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

**Aplicação da regra (frase fixada, por painel e por período; não há outra leitura):**

- categoria, 1 semana: «em 42 de 50 origens, o `A_MOMENTUM` erra menos do que o sazonal ingénuo» (2019); «em 5 de 8
  origens, …» (2019-12-23 a 2020-02).
- categoria, 4 semanas: «em 39 de 50 origens, …» (2019); «em 1 de 5 origens, …» (2019-12-23 a 2020-02).
- categoria, 8 semanas: «em 35 de 50 origens, …» (2019); «em 1 de 1 origens, …» (2019-12-23 a 2020-02).
- cor, 1 semana: «em 39 de 50 origens, …» (2019); «em 4 de 8 origens, …» (2019-12-23 a 2020-02).
- cor, 4 semanas: «em 34 de 50 origens, …» (2019); «em 1 de 5 origens, …» (2019-12-23 a 2020-02).
- cor, 8 semanas: «em 24 de 50 origens, …» (2019); «em 1 de 1 origens, …» (2019-12-23 a 2020-02).
- tecido, 1 semana: «em 35 de 50 origens, …» (2019); «em 2 de 8 origens, …» (2019-12-23 a 2020-02).
- tecido, 4 semanas: «em 27 de 50 origens, …» (2019); «em 1 de 5 origens, …» (2019-12-23 a 2020-02).
- tecido, 8 semanas: «em 18 de 50 origens, …» (2019); «em 0 de 1 origens, …» (2019-12-23 a 2020-02).

(«…» = «o `A_MOMENTUM` erra menos do que o sazonal ingénuo».) Já se sabia (registo): os ganhos médios por período e
os seus IC (`ml.comparacao_atributo`, que a soma das origens reproduz) e que o período de 2019-12-23 a 2020-02 é
desfavorável (dashboard 4); só a série por origem é nova. Como o registo diz, não há IC por origem (no máximo 22
termos), não há regra de deriva nem de retreino, não se afirma nenhuma tendência, isto não conta como RM7 e não se
acrescenta nenhum cartão ao Metabase (ficam os 47). No período seguinte, a 8 semanas, há uma só origem.

**Desvios ao registo:** nenhum.

## P-15 (E52-b) — Importância por permutação agrupada no M2

**Comando:** `.venv/Scripts/python.exe -m src.analise.experiencia_descritivas --parte b`. **Data:** 2026-12-15, início
às 03:57:23 (UTC); 3 963,3 s dentro do script (66 min 32 s de relógio: a máquina estava a correr outras tarefas em
paralelo, e o `HistGradientBoostingRegressor` usou os fios do OpenMP por omissão). **Commit:** `5cf54d6`.

**Resumo MD5:** igual, tabela a tabela, ao da P-14 antes e depois (8 tabelas; global
`6a9c0ed5d71788ed362d6a153a69eb1c` antes e depois: coincidem).

**Verificações (registadas):** sem permutação, as previsões do M0 e do M2 nos 4 cortes de 2019 são iguais às de
`dw.fact_previsao` (3 770 linhas; diferença máxima 0); a WAPE, o Spearman e a precisão no top-10 % por corte são
iguais às de `ml.avaliacao_deteccao` (variante `oficial` em 2019 e `retroativo_2018` em 2018; 16 linhas; diferença
máxima 0; `n_treino` e `n_teste` iguais).

**Saída:** `E52b_permutacao_agrupada.csv` (70 linhas: por corte × modelo × grupo, a média, o mínimo e o máximo das 20
permutações do ΔWAPE e do ΔSpearman, e uma linha por ano × modelo × grupo com a média dos 4 cortes, com `data_corte`
vazia).

**Resultados (média dos 4 cortes das médias de 20 permutações; semente 0 em cada corte):**

| Ano | Modelo | WAPE original | Spearman original | Grupo | ΔWAPE média | ΔSpearman média |
|---|---|---:|---:|---|---:|---:|
| 2018 | M2 | 0,4340 | 0,6776 | talões | 0,1953 | 0,4246 |
| 2018 | M2 | | | abastecimento | 0,0342 | 0,0944 |
| 2018 | M2 | | | atributos | 0,0021 | 0,0112 |
| 2018 | M2 | | | mês | 0,0105 | 0,0198 |
| 2018 | M0 | 0,5089 | 0,5408 | abastecimento | 0,1808 | 0,4595 |
| 2018 | M0 | | | atributos | −0,0029 | 0,0193 |
| 2018 | M0 | | | mês | 0,0027 | 0,0075 |
| 2019 | M2 | 0,4259 | 0,6491 | talões | 0,2055 | 0,4358 |
| 2019 | M2 | | | abastecimento | 0,0476 | 0,1298 |
| 2019 | M2 | | | atributos | 0,0181 | 0,0375 |
| 2019 | M2 | | | mês | 0,0158 | 0,0125 |
| 2019 | M0 | 0,4901 | 0,5520 | abastecimento | 0,2102 | 0,5192 |
| 2019 | M0 | | | atributos | 0,0119 | 0,0293 |
| 2019 | M0 | | | mês | 0,0009 | 0,0002 |

(Valores arredondados a 4 casas; o CSV tem a precisão total. As WAPE originais são as da ablação citada no registo:
0,434 e 0,426 no M2, 0,509 e 0,490 no M0.)

**Já se sabia (registo):** a ablação já mostrava o peso dos talões (WAPE de 2019: 0,490 no M0, sem talões; 0,449 na
log-linear, só com os talões; 0,426 no M2; em 2018, 0,509, 0,471 e 0,434). Que os talões fiquem à frente era, por
isso, o esperado; a permutação não é uma prova à parte.

**Aplicação da regra (frase fixada):** em cada ano, o grupo com maior ΔWAPE média no M2 e se é o mesmo no ΔSpearman.

- 2018: o grupo com maior ΔWAPE média no M2 é o dos **talões** (0,1953), e é o mesmo no ΔSpearman (0,4246).
- 2019: o grupo com maior ΔWAPE média no M2 é o dos **talões** (0,2055), e é o mesmo no ΔSpearman (0,4358).

Nada mais se conclui (registo): a permutação mede a dependência do modelo, não causalidade; os grupos sobrepõem-se por
construção (`tal_por_loja` e `venda_sobre_stock` dividem os talões pelo abastecimento), por isso as importâncias não se
somam e a do abastecimento fica subestimada no M2; nenhuma variável sai do modelo, e esta parte não fundamenta a
mensagem do cap. 7 sobre a regra sem modelo.

**Desvios ao registo:** nenhum.

## P-16 (E52-c) — Autocorrelação a 52 semanas e semanas com intensidade antes de 2019

**Comando:** `OMP_NUM_THREADS=1 .venv/Scripts/python.exe -m src.analise.experiencia_descritivas --parte c` (a variável
só limita os fios do OpenMP; esta parte não treina modelos). **Data:** 2026-12-15, início às 05:03:56 (UTC); 6,4 s
dentro do script, 20,6 s de relógio. **Commit:** `5cf54d6`.

**Resumo MD5:** igual ao da P-14, antes e depois (global `6a9c0ed5d71788ed362d6a153a69eb1c`: coincidem).

**Verificações:** 109 semanas (2016-12-05 a 2018-12-31); população A com 54 termos (22 categorias, 10 cores e 22
tecidos), como no registo; população B com 96 atributos (27 categorias, 10 cores e 59 tecidos). Nenhum termo da
população A tem ≤ 50 % de semanas com intensidade (esperado 0, por construção de `selecionar_termos`).

**Saídas:** `E52c_acf52_atributos.csv` (96 linhas, uma por atributo: semanas, semanas com intensidade e a sua
percentagem, semanas com intensidade 0 e a sua percentagem, pares e ACF52) e `E52c_acf52_resumo.csv` (18 linhas: por
população × tipo × medida, n, excluídos, mediana, quartis e IIQ).

**Resultados (resumo por tipo; mediana [Q1; Q3], IIQ):**

| Pop. | Tipo | Atributos | % semanas com intensidade | % com intensidade 0 | ACF52: n (excluídos) | ACF52: mediana [Q1; Q3] | IIQ |
|---|---|---:|---|---|---|---|---:|
| A | categoria | 22 | 0,913 [0,803; 0,989] | 0 [0; 0] | 22 (0) | 0,333 [0,181; 0,605] | 0,424 |
| A | cor | 10 | 1,000 [1,000; 1,000] | 0 [0; 0] | 9 (1) | 0,268 [0,123; 0,458] | 0,335 |
| A | tecido | 22 | 0,890 [0,810; 0,945] | 0 [0; 0] | 21 (1) | 0,375 [0,155; 0,576] | 0,421 |
| B | categoria | 27 | 0,826 [0,739; 0,963] | 0 [0; 0] | 22 (5) | 0,333 [0,181; 0,605] | 0,424 |
| B | cor | 10 | 1,000 [1,000; 1,000] | 0 [0; 0] | 9 (1) | 0,268 [0,123; 0,458] | 0,335 |
| B | tecido | 59 | 0,394 [0,243; 0,858] | 0 [0; 0] (n = 57) | 22 (37) | 0,376 [0,171; 0,568] | 0,396 |

Os dois termos da população A sem ACF52 têm menos de 26 pares: `orange` (cor; 22 pares) e `satin cotton` (tecido; 25
pares). Na população B, os 2 tecidos sem a percentagem de intensidade 0 não têm nenhuma semana com intensidade na
janela.

**Aplicação da regra (frase fixada; população A, ACF52 mediana por tipo):** ≥ 0,5 «sazonalidade anual forte»; de 0,2 a
0,5 «moderada»; abaixo de 0,2 «fraca».

- categoria: mediana 0,333 (n = 22), entre 0,2 e 0,5 → «**moderada**».
- cor: mediana 0,268 (n = 9; 1 excluído), entre 0,2 e 0,5 → «**moderada**».
- tecido: mediana 0,375 (n = 21; 1 excluído), entre 0,2 e 0,5 → «**moderada**».

A frase descreve as séries e não reinterpreta os ganhos publicados nem a escolha do B0. Com no máximo 57 pares, o
erro-padrão de uma correlação é de cerca de 0,13; a ACF52 está ligada por construção ao erro do sazonal ingénuo dentro
da amostra, por isso não é uma prova à parte de que o B0 é a referência certa (registo).

**Desvios ao registo:** nenhum.

## P-17 (E52-d) — Sensibilidade do M2 aos hiperparâmetros e curva de aprendizagem

**Comando:** `OMP_NUM_THREADS=1 .venv/Scripts/python.exe -m src.analise.experiencia_descritivas --parte d`. **Data:**
2026-12-15, início às 05:15:34 (UTC); 440,8 s dentro do script, 7 min 36 s de relógio. **Commit:** `40223d0`
(a execução anterior, em `5cf54d6`, parou sem resultados; ver «Execução»).

**Resumo MD5:** igual ao da P-14, antes e depois (global `6a9c0ed5d71788ed362d6a153a69eb1c`: coincidem).

**Verificações:** com a configuração oficial (`learning_rate` 0,05, `max_iter` 300), as previsões do M0 e do M2 de 2019
são iguais às de `dw.fact_previsao` (3 770 linhas; diferença máxima 0) e as métricas dos 8 cortes iguais às de
`ml.avaliacao_deteccao` (`oficial` em 2019, `retroativo_2018` em 2018; diferença máxima 0; `n_treino` e `n_teste`
iguais). Com 100 % do treino, a curva reproduz o ponto oficial (diferença 0). Os tamanhos do treino de 2018 são os
do registo (1 583, 1 932, 2 316 e 2 767). A referência da regra em 2019 é `prec_top10_vendas_d14` de
`ml.antecedencia_deteccao` = 0,44664574425157905 (a média dos 4 cortes recalculada difere em 5,6e-17).

**Saídas:** `E52d_sensibilidade.csv` (184 linhas: por configuração × corte × modelo, com a regra uma vez por corte),
`E52d_sensibilidade_resumo.csv` (22 linhas: por configuração × ano) e `E52d_curva_aprendizagem.csv` (84 linhas: por
corte de 2019 × tamanho × semente, com o ponto de 100 %).

**Resultados (d1, grelha; médias dos 4 cortes):**

| Configuração | 2018: cortes M2 < M0 (WAPE) | 2018: ΔWAPE M2 − M0 | 2019: cortes M2 < M0 (WAPE) | 2019: ΔWAPE M2 − M0 | 2018: top-10 % M2 − regra | 2018: cortes M2 > regra |
|---|---|---:|---|---:|---:|---|
| `lr0.025_it150` | 3 de 4 | −0,0683 | 4 de 4 | −0,0445 | −0,0408 | 0 de 4 |
| `lr0.025_it300` | 3 de 4 | −0,0713 | 4 de 4 | −0,0554 | −0,0690 | 0 de 4 |
| `lr0.025_it600` | 3 de 4 | −0,0723 | 4 de 4 | −0,0633 | −0,0522 | 0 de 4 |
| `lr0.05_it150` | 3 de 4 | −0,0716 | 4 de 4 | −0,0566 | −0,0461 | 0 de 4 |
| `lr0.05_it300` (oficial) | 3 de 4 | −0,0749 | 4 de 4 | −0,0641 | −0,0507 | 0 de 4 |
| `lr0.05_it600` | 3 de 4 | −0,0854 | 4 de 4 | −0,0696 | −0,0461 | 0 de 4 |
| `lr0.1_it150` | 3 de 4 | −0,0759 | 4 de 4 | −0,0609 | −0,0690 | 0 de 4 |
| `lr0.1_it300` | 3 de 4 | −0,0803 | 4 de 4 | −0,0658 | −0,0752 | 0 de 4 |
| `lr0.1_it600` | 3 de 4 | −0,0973 | 4 de 4 | −0,0774 | −0,0747 | 0 de 4 |
| `lr0.05_it300_msl10` | 3 de 4 | −0,0749 | 4 de 4 | −0,0699 | −0,0343 | 0 de 4 |
| `lr0.05_it300_msl40` | 3 de 4 | −0,0805 | 4 de 4 | −0,0582 | −0,0512 | 0 de 4 |

Em 2018, o corte em que o M2 não tem WAPE menor do que o M0 é sempre o de 2018-10-01, nas 11 configurações. A precisão
no top-10 % da regra em 2018 é 0,5065 (média dos 4 cortes; não depende da configuração).

**Resultados (d2, curva de aprendizagem; M2, configuração oficial, cortes de 2019; média dos 4 cortes e, nas
subamostras, das 5 sementes):**

| Treino | n médio | WAPE | Spearman | Precisão no top-10 % |
|---|---:|---:|---:|---:|
| 25 % | 1 014,8 | 0,4572 | 0,6038 | 0,4476 |
| 50 % | 2 029,5 | 0,4327 | 0,6327 | 0,4851 |
| 75 % | 3 044,0 | 0,4321 | 0,6425 | 0,4934 |
| tamanho de 2018 | 2 149,5 | 0,4260 | 0,6420 | 0,4608 |
| 100 % (oficial) | 4 058,5 | 0,4259 | 0,6491 | 0,5055 |

**Já se sabia (registo):** os resultados com a configuração oficial (P-05, −0,064 [−0,097; −0,041]; H1, −0,075
[−0,102; −0,046]; H2 refutada, 0,456 contra 0,506 em 2018). Com estas margens, a parte da WAPE era quase previsível;
o registo esperava que a H2 oscilasse entre configurações.

**Aplicação das regras:**

- **P-05 (2019):** o M2 tem WAPE menor do que o M0 em 4 dos 4 cortes nas 11 configurações (≥ 3 em todas) → «a P-05 é
  **robusta à configuração**». É uma leitura sem IC, mais fraca do que a oficial, e não a substitui.
- **H1 (2018):** o M2 tem WAPE menor do que o M0 em 3 dos 4 cortes nas 11 configurações (≥ 3 em todas) → «a H1 é
  **robusta à configuração**». É uma leitura sem IC, mais fraca do que a oficial, e não a substitui.
- **H2:** a diferença média M2 − regra na precisão no top-10 % de 2018 é ≤ 0 nas 11 configurações (de −0,0752 a
  −0,0343; 0 cortes a favor do M2 em todas) → «**a H2 fica refutada em todas as configurações**».
- **Tamanho do treino:** com os tamanhos de 2018, a precisão no top-10 % do M2 em 2019 (média de 4 cortes × 5
  sementes) é 0,46077330303190467, que não fica abaixo da da regra em 2019 (0,44664574425157905) → «**o tamanho do
  treino, sozinho, não explica a H2**».

Não se conclui (registo): a curva mede só o tamanho, não a composição (uma subamostra do treino de 2019 contém produtos
recentes que o treino de 2018 não tinha); nenhuma configuração é «melhor» para efeitos do relatório, e os resultados
oficiais não mudam.

**Desvios ao registo:** nenhum.

## P-18 (E52-e) — Erros por segmento, sempre com o n

**Comando:** `OMP_NUM_THREADS=1 .venv/Scripts/python.exe -m src.analise.experiencia_descritivas --parte e`. **Data:**
2026-12-15, início às 05:23:47 (UTC); 31,5 s dentro do script, 40,0 s de relógio. **Commit:** `40223d0` (o código da
parte e é o mesmo de `5cf54d6`).

**Resumo MD5:** igual ao da P-14, antes e depois (global `6a9c0ed5d71788ed362d6a153a69eb1c`: coincidem).

**Verificações (registadas):** com todos os produtos, as previsões do M0 e do M2 de 2019 são iguais às de
`dw.fact_previsao` (3 770 linhas; diferença 0), e a WAPE, o Spearman e a precisão no top-10 % por corte iguais às de
`ml.avaliacao_deteccao` (`oficial` e `retroativo_2018`; diferença 0). O viés de 2019 (média dos 4 cortes, a que a vista
expõe) reproduz `dw.vw_avaliacao_modelo` no M0 e no M2 (diferença máxima 3,0e-16); a vista não tem o viés de cada
corte, por isso a comparação corte a corte do registo foi substituída pela da média (decisão 8, desvio só na
verificação). Contagens iguais às do registo:
em 2018, 1 766 produtos de teste com alvo, S1 com 15 categorias e 1 601 produtos, S3 com 107 produtos em categoria
rara; em 2019, 1 885 produtos, S1 com 15 categorias e 1 718 produtos, S3 com 50.

**Saídas:** `E52e_erros_segmento.csv` (120 linhas: ano × segmentação × segmento × modelo, com n, Σy, Σŷ, WAPE, viés e
Spearman; a regra só tem Spearman) e `E52e_ganho_por_termo.csv` (54 linhas: ganho do `A_MOMENTUM` face ao
`A_B0_PURO` por termo, a 1 semana, no período «2019», com n, Σe e Σe0).

**Resultados, S2 e S3 (4 cortes juntos; com os cortes juntos, o Spearman mistura coortes):**

| Seg. | Segmento | Ano | n | Σy | WAPE M2 | WAPE M0 | Viés M2 | Viés M0 | Spearman M2 | Spearman M0 | Spearman regra |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S2 | T1 | 2018 | 590 | 94 220 | 0,464 | 0,551 | −0,286 | −0,095 | 0,550 | 0,437 | 0,279 |
| S2 | T1 | 2019 | 629 | 115 257 | 0,511 | 0,616 | −0,259 | 0,042 | 0,556 | 0,476 | 0,483 |
| S2 | T2 | 2018 | 587 | 161 881 | 0,377 | 0,463 | −0,122 | −0,014 | 0,437 | 0,269 | 0,409 |
| S2 | T2 | 2019 | 627 | 198 611 | 0,349 | 0,442 | −0,117 | 0,069 | 0,509 | 0,368 | 0,352 |
| S2 | T3 | 2018 | 589 | 301 288 | 0,461 | 0,511 | −0,005 | −0,175 | 0,453 | 0,324 | 0,412 |
| S2 | T3 | 2019 | 629 | 354 255 | 0,436 | 0,473 | 0,013 | −0,119 | 0,419 | 0,370 | 0,359 |
| S3 | não rara | 2018 | 1 659 | 515 074 | 0,434 | 0,503 | −0,077 | −0,106 | 0,704 | 0,575 | 0,625 |
| S3 | não rara | 2019 | 1 835 | 652 660 | 0,419 | 0,490 | −0,075 | −0,037 | 0,679 | 0,588 | 0,605 |
| S3 | rara | 2018 | 107 | 42 315 | 0,471 | 0,513 | −0,211 | −0,220 | 0,678 | 0,572 | 0,797 |
| S3 | rara | 2019 | 50 | 15 463 | 0,617 | 0,456 | 0,019 | 0,035 | 0,616 | 0,638 | 0,686 |

**Resultados, S1 (categorias com ≥ 30 produtos de teste no ano):**

| Categoria | Ano | n | Σy | WAPE M2 | WAPE M0 | Viés M2 | Viés M0 | Spearman M2 | Spearman M0 | Spearman regra |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Desconhecido | 2018 | 79 | 4 715 | 0,533 | 0,566 | −0,040 | −0,195 | 0,628 | 0,171 | 0,521 |
| Desconhecido | 2019 | 73 | 5 276 | 0,524 | 0,632 | −0,207 | −0,401 | 0,498 | 0,157 | 0,471 |
| culottes | 2018 | 298 | 104 764 | 0,425 | 0,502 | −0,021 | −0,012 | 0,716 | 0,595 | 0,659 |
| culottes | 2019 | 312 | 123 233 | 0,419 | 0,496 | −0,087 | 0,028 | 0,587 | 0,506 | 0,458 |
| doll dress | 2018 | 110 | 44 560 | 0,441 | 0,553 | −0,144 | −0,080 | 0,712 | 0,592 | 0,613 |
| doll dress | 2019 | 130 | 61 120 | 0,466 | 0,521 | 0,016 | −0,003 | 0,630 | 0,571 | 0,645 |
| drop sleeve | 2018 | 38 | 16 098 | 0,484 | 0,593 | −0,206 | −0,228 | 0,653 | 0,275 | 0,720 |
| drop sleeve | 2019 | 44 | 21 994 | 0,591 | 0,558 | −0,196 | −0,276 | 0,394 | 0,305 | 0,264 |
| kimono dress | 2018 | 72 | 27 136 | 0,472 | 0,600 | −0,111 | −0,297 | 0,746 | 0,527 | 0,701 |
| kimono dress | 2019 | 57 | 16 001 | 0,432 | 0,651 | 0,009 | 0,020 | 0,781 | 0,629 | 0,829 |
| long coat | 2018 | 35 | 12 537 | 0,361 | 0,386 | −0,093 | −0,100 | 0,525 | 0,426 | 0,513 |
| long coat | 2019 | 37 | 10 526 | 0,425 | 0,473 | −0,092 | 0,056 | 0,626 | 0,622 | 0,662 |
| long dress | 2018 | 71 | 30 774 | 0,434 | 0,542 | −0,206 | −0,198 | 0,769 | 0,578 | 0,800 |
| long dress | 2019 | 73 | 49 730 | 0,435 | 0,564 | −0,263 | −0,284 | 0,672 | 0,566 | 0,623 |
| long sleeve | 2018 | 321 | 93 214 | 0,435 | 0,409 | −0,104 | −0,157 | 0,550 | 0,454 | 0,461 |
| long sleeve | 2019 | 438 | 143 058 | 0,390 | 0,413 | −0,002 | −0,000 | 0,609 | 0,597 | 0,535 |
| medium coat | 2018 | 34 | 8 405 | 0,482 | 0,310 | −0,076 | −0,113 | 0,593 | 0,616 | 0,550 |
| medium coat | 2019 | 39 | 9 209 | 0,658 | 0,739 | 0,232 | 0,388 | 0,856 | 0,735 | 0,885 |
| patterned top | 2018 | 72 | 15 529 | 0,393 | 0,618 | 0,180 | 0,280 | 0,732 | 0,402 | 0,776 |
| patterned top | 2019 | 50 | 16 603 | 0,307 | 0,459 | −0,101 | −0,021 | 0,707 | 0,256 | 0,579 |
| printed shirt | 2019 | 45 | 20 931 | 0,438 | 0,615 | −0,294 | −0,398 | 0,705 | 0,394 | 0,644 |
| short coat | 2018 | 32 | 10 556 | 0,475 | 0,598 | −0,383 | −0,092 | 0,187 | −0,018 | 0,094 |
| short sleeves | 2018 | 107 | 37 680 | 0,461 | 0,568 | −0,115 | −0,145 | 0,701 | 0,597 | 0,600 |
| short sleeves | 2019 | 114 | 41 944 | 0,347 | 0,460 | −0,078 | 0,026 | 0,689 | 0,481 | 0,537 |
| sleeveless | 2018 | 142 | 38 976 | 0,376 | 0,467 | −0,046 | −0,110 | 0,644 | 0,512 | 0,509 |
| sleeveless | 2019 | 138 | 46 238 | 0,416 | 0,531 | −0,135 | −0,106 | 0,643 | 0,392 | 0,660 |
| solid color top | 2018 | 153 | 41 494 | 0,433 | 0,549 | −0,074 | −0,263 | 0,615 | 0,246 | 0,525 |
| solid color top | 2019 | 123 | 36 472 | 0,394 | 0,461 | −0,015 | 0,035 | 0,628 | 0,430 | 0,494 |
| trapeze dress | 2018 | 37 | 15 029 | 0,487 | 0,418 | 0,150 | −0,014 | 0,811 | 0,808 | 0,786 |
| trapeze dress | 2019 | 45 | 13 674 | 0,447 | 0,404 | 0,044 | 0,018 | 0,799 | 0,784 | 0,854 |

(«Desconhecido» é o valor da categoria desconhecida em `dw.dim_atributo`; `printed shirt` só chega aos 30 produtos em
2019 e `short coat` só em 2018.)

**(e2) Ganho do `A_MOMENTUM` face ao `A_B0_PURO` por termo (1 semana, período «2019»; 1 − Σe/Σe0 por termo):**

| Tipo | Termos | Ganho > 0 | Mediana do ganho | Mínimo | Máximo |
|---|---:|---:|---:|---:|---:|
| categoria | 22 | 17 | 0,108 | −0,206 | 0,274 |
| cor | 10 | 10 | 0,044 | 0,002 | 0,136 |
| tecido | 22 | 16 | 0,051 | −0,183 | 0,225 |

Termos com ganho ≤ 0: categorias `long sleeve` (−0,206), `short cardigan` (−0,042), `long dress` (−0,033),
`drop sleeve` (−0,026) e `sleeveless` (−0,008); tecidos `dark jeans` (−0,183), `nice` (−0,112), `faux leather`
(−0,058), `light jeans` (−0,019), `bengaline` (−0,002) e `georgette` (−0,002). Não há teste de sinal, porque os termos
partilham choques (registo).

**Aplicação da regra (frase fixada):** publicam-se só números, sempre com o n. Uma diferença entre segmentos só se
comenta se aparecer nos dois anos e no mesmo sentido, e só como descrição. Aplicação mecânica (decisão 6), com a
ordem dos segmentos do maior para o menor valor de cada métrica:

| Seg. | Modelo | Métrica | Ordem em 2018 | Ordem em 2019 | Pode comentar-se? |
|---|---|---|---|---|---|
| S2 | M2 | WAPE | T1 > T3 > T2 | T1 > T3 > T2 | sim |
| S2 | M2 | viés | T3 > T2 > T1 | T3 > T2 > T1 | sim |
| S2 | M2 | Spearman | T1 > T3 > T2 | T1 > T2 > T3 | não |
| S2 | M0 | WAPE | T1 > T3 > T2 | T1 > T3 > T2 | sim |
| S2 | M0 | viés | T2 > T1 > T3 | T2 > T1 > T3 | sim |
| S2 | M0 | Spearman | T1 > T3 > T2 | T1 > T3 > T2 | sim |
| S2 | regra | Spearman | T3 > T2 > T1 | T1 > T3 > T2 | não |
| S3 | M2 | WAPE | rara > não rara | rara > não rara | sim |
| S3 | M2 | viés | não rara > rara | rara > não rara | não |
| S3 | M2 | Spearman | não rara > rara | não rara > rara | sim |
| S3 | M0 | WAPE | rara > não rara | não rara > rara | não |
| S3 | M0 | viés | não rara > rara | rara > não rara | não |
| S3 | M0 | Spearman | não rara > rara | rara > não rara | não |
| S3 | regra | Spearman | rara > não rara | rara > não rara | sim |

Descrições que a regra permite (só estas; os números estão nas tabelas acima, com o n):

- No M2, o tercil de menor volume previsto (T1) tem a maior WAPE e o tercil do meio (T2) a menor, nos dois anos
  (2018: 0,464, 0,377 e 0,461 em T1, T2 e T3; 2019: 0,511, 0,349 e 0,436).
- No M2, o viés é mais negativo no T1 e fica perto de 0 no T3, nos dois anos (2018: −0,286, −0,122 e −0,005; 2019:
  −0,259, −0,117 e 0,013).
- No M0, a WAPE segue a mesma ordem dos tercis (T1 > T3 > T2), o viés a ordem T2 > T1 > T3 e o Spearman a ordem
  T1 > T3 > T2, nos dois anos.
- No S3, a WAPE do M2 é maior nas categorias raras (2018: 0,471 com n = 107, contra 0,434 com n = 1 659; 2019: 0,617
  com n = 50, contra 0,419 com n = 1 835), e o Spearman do M2 é menor (0,678 contra 0,704; 0,616 contra 0,679); o
  Spearman da regra é maior nas raras (0,797 contra 0,625; 0,686 contra 0,605).

Em S1 não se comentam diferenças (decisão 6). Não se conclui (registo): com poucas dezenas de produtos por célula,
muitas diferenças são ruído, e há multiplicidade; nada é causal, e os segmentos não mudam o modelo; o viés negativo
mistura a retransformação de log1p sem correção e a deriva de nível das coortes de 2019, e não se atribui a uma só.
Os tercis definem-se pelo volume previsto pelo M2, e o viés por tercil depende dessa própria segmentação: a ordem
descreve-se, mas não se explica. Já se sabia (registo): as métricas globais por corte e o viés global negativo do
produto (`dw.vw_avaliacao_modelo`); os segmentos são novos.

**Desvios ao registo:** um, só na verificação e não no desenho: a vista `dw.vw_avaliacao_modelo` não expõe o viés
por corte, e compara-se a média dos 4 cortes de 2019 (decisão 8, fixada antes de correr). Dados, segmentos, métricas
e regra de leitura são os registados.

## Desvios ao registo (resumo)

Nenhum desvio ao desenho registado nas cinco partes: mesmos dados, cortes e origens, modelos, métricas, sementes,
grelhas e regras de leitura. Um desvio na verificação da P-18: o registo pede o viés «por corte» de 2019 face a
`dw.vw_avaliacao_modelo`, que só expõe a média dos 4 cortes; compara-se essa média (decisão 8, fixada no código antes
de qualquer execução; as previsões de cada corte são iguais às de `dw.fact_previsao`, por isso o viés de cada corte é
o que a vista calcula antes da média). Notas que não mudam o desenho: (i) os CSV ficam em `docs/auditoria/2026-12-14-excelencia/`,
como diz o registo («fora do Anexo G»), e não em `docs/relatorio/anexos/repositorio/`, como pedia a execução; (ii) a
primeira execução da parte d parou sem resultados por um erro de programação, corrigido antes de a repetir; (iii) as
partes c, d e e correram com `OMP_NUM_THREADS=1`, com as verificações registadas a reproduzir a execução oficial sem
diferenças. A figura da P-14 e a tabela da P-16 ficam nesta pasta; a sua entrada no cap. 7 faz-se na integração.

## Revisão cética (2026-12-15)

Revisão ponto por ponto do registo das P-14 a P-18 face ao código (`git diff e722cf5...HEAD`) e a este ficheiro.

- **Desenho.** Dados, cortes e origens, modelos, grupos, sementes, grelha, tamanhos da curva, segmentos, métricas e
  regras de leitura são os registados. Não se encontrou nenhum desvio por declarar nem nenhuma variante extra. O
  desvio da verificação da P-18 (decisão 8) confirma-se: `dw.vw_avaliacao_modelo` só expõe `avg(vies)` por modelo
  (`database/dw/14_metricas_smape_rmse.sql:85`), e a decisão estava no código de `5cf54d6`, antes das execuções.
- **Números.** Recalculados a partir dos CSV, sem o script: as 18 contagens da P-14, os maiores grupos da P-15 por
  ano, as medianas da ACF52 da P-16, as contagens de cortes e as diferenças M2 − regra das 11 configurações da P-17,
  a precisão do M2 com os tamanhos de 2018 (0,46077330303190467, 20 linhas) e as contagens do S1, do S3 e do (e2) da
  P-18. Coincidem todos com as tabelas acima.
- **Determinismo.** As cinco partes correram de novo, com o código de `7931276` e `OMP_NUM_THREADS=1`, para uma pasta
  temporária fora do repositório (nada foi gravado aqui). Os 10 CSV saíram iguais byte a byte aos publicados. A P-15,
  que na execução oficial usou os fios por omissão, deu o mesmo CSV com um só fio, em 36,7 s, o que aponta para a
  sobrecarga da máquina como causa dos 66 min da execução oficial. Em cada uma dessas execuções, o resumo MD5 global foi
  `6a9c0ed5d71788ed362d6a153a69eb1c` antes e depois, o mesmo das execuções oficiais. O script só abre o
  `visuelle_dw`, numa ligação só de leitura, e não abre as outras bases.
- **Testes.** `ruff check .` e `pytest -m unitario` passam. Um teste de mutação a 13 regras do script (fronteiras das
  leituras, sementes, arredondamento, limiares) mostrou uma lacuna: nenhum teste notava o limiar do S1 a 29 em vez de
  30. Acrescentou-se um teste da fronteira (commit `13193ce`), visto a falhar com os dois mutantes e a passar com o
  código, que não mudou. Ficam 33 testes unitários e 3 de integração neste módulo (todos aprovados).
- **Texto.** Três correções, nenhuma das quais muda uma leitura: (i) na P-15 saiu a frase sobre os talões estarem à
  frente «em cada um dos 8 cortes», porque a frase fixada termina em «nada mais» (os números por corte continuam no
  CSV); (ii) em cada parte passa a dizer-se o que já se sabia antes de correr (registo), em especial que a ablação
  já fazia esperar o peso dos talões na P-15 e que a parte da WAPE da P-17 era quase previsível; (iii) na P-18, a
  nota sobre os tercis passa a dizer só que a ordem se descreve e não se explica.
