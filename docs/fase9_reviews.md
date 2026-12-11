# Fase 9 — Reviews da Amazon em MongoDB (fonte semiestruturada)

**Estado:** implementada a 09/11/2026 no ramo `p01-reviews-mongodb` e integrada no `main` (PR #1, 10/11/2026), seguindo o
[ADR-0019](decisoes/ADR-0019-reviews-amazon-mongodb.md). Verificação: `verificar_fase9` 14/14;
`tests/test_fase9_reviews.py` 25 passed; bateria rápida (`-m "not lento and not completo"`, com o Metabase ligado):
224 passed, 7 deselected, em 32 min, antes dos 2 testes unitários da amostra (§8). Sem regressões:
`verificar_fase4` 30/30, `verificar_fase5` 18/18, `verificar_fase6` 13/13, `verificar_fase7` 12/12. Validação da
amostra de 100 correspondências (§9.2): precisão de 96 % [90,2 %; 98,4 %]. **Repetida a 2026-12-10** com os falsos
negativos do filtro corrigidos (P-07 da auditoria final): mais 9 379 correspondências, e a conclusão da §10 mantém-se
(§10.1).

## 1. Objetivo

Acrescentar a fonte **semiestruturada** que faltava: as reviews da categoria Amazon_Fashion do Amazon Reviews 2023
(Hou et al., 2024). São registos JSON Lines com campos variáveis e aninhados e com texto livre. Ficam guardados como
documentos em MongoDB; o DW continua relacional e recebe um facto atributo × semana.

| Aspeto | Google Trends (Fase 4) | Reviews da Amazon (Fase 9) |
|---|---|---|
| Natureza | estruturada (CSV) | semiestruturada (JSONL: campos variáveis, aninhados, texto livre) |
| Armazenamento antes do DW | nenhum: o ETL lê o CSV | MongoDB, base documental |
| Grão na origem | termo × semana | review (utilizador × produto × instante) |
| Ligação ao Visuelle | termo de pesquisa do atributo | termo do atributo no texto do produto |
| Grão no DW | atributo × semana | atributo × semana |

**Pressuposto documentado:** a ligação faz-se só por atributo (categoria, cor, tecido). As reviews são um sinal
relativo da opinião online sobre o atributo, nunca a procura da ZAZA.

**Pergunta testada:** as reviews melhoram a previsão da procura por atributo? A resposta está na §10: não.

## 2. Os ficheiros (valores medidos a 09/11/2026)

| Medida | Valor |
|---|---|
| Linhas de reviews lidas | 2 500 939 |
| Fora da janela [31/10/2016, 24/02/2020) | 1 211 440 |
| Na janela | 1 289 499 |
| Linhas idênticas repetidas (Q11) | 12 825, em 11 013 reviews |
| Reviews únicas carregadas | **1 276 674** |
| Produtos nos metadados | 826 108 |
| Produtos com reviews na janela | **448 080**, todos com metadados |
| JSON inválido, notas fora de [1, 5], chave repetida com conteúdo diferente | 0, 0, 0 |

A janela está alinhada às segundas-feiras: 173 semanas completas, em UTC. O estudo de viabilidade usou 01/11/2016,
por isso tinha 447 864 produtos; a diferença vem da segunda-feira 31/10/2016.

## 3. Ficheiros

| Ficheiro | Papel |
|---|---|
| `docker/docker-compose.yml` | serviço `mongo_reviews` (`mongo:8.0.34`, cache WiredTiger de 0,5 GB, porta só local, volume `reviews_data`) |
| `src/reviews/__init__.py` | configuração (`MONGO_*`, `DADOS_REVIEWS_DIR`, com valores por omissão), janela, ligação por papel |
| `src/bootstrap/configurar_mongo.py` | utilizadores `reviews_carga` (escrita) e `reviews_leitura` (só leitura), coleções e índices; idempotente |
| `src/bootstrap/importar_reviews.py` | ficheiros → MongoDB: manifesto, pressupostos, janela, `_id` determinístico, registo da carga |
| `data/sources/manifesto_reviews_sha256.csv` | tamanho e SHA-256 dos dois ficheiros (versionado; os dados não) |
| `database/dw/12_reviews.sql` | regras Q11–Q13, `raw`, `stg`, facto, vista e `ml.comparacao_reviews` |
| `src/etl/extratores/extract_reviews.py` | janela, blocos de semanas, extração por agregação, conversão para `raw` |
| `src/etl/transforms/transform_reviews.py` | filtro de vestuário, correspondência de termos, agregação ao grão, Q11–Q13 |
| `src/main_etl.py` (`etapa_reviews`) | orquestração numa só transação no DW |
| `src/utils/verificar_fase9.py` | verificação só de leitura e amostra para validação manual |
| `src/analise/experiencia_reviews.py` | experiência de valor preditivo, isolada dos modelos de produção |
| `tests/test_fase9_reviews.py` | 25 testes (§8) |

## 4. Fluxo

```
Amazon_Fashion.jsonl.gz + meta_Amazon_Fashion.jsonl.gz      (DADOS_REVIEWS_DIR; manifesto SHA-256)
  └─ importar_reviews ─▶ MongoDB reviews_amazon: reviews, produtos, cargas
       └─ etapa reviews do ETL (utilizador só de leitura; blocos de 13 semanas; uma transação no DW)
            raw.reviews_amazon, raw.produtos_amazon ─▶ stg.opiniao_atributo ─▶ dw.fact_opiniao_atributo
            + ctl.quarentena (Q11–Q13, Q08) + ctl.watermark
                 └─ dw.vw_opiniao_atributo ─▶ experiência (ml.comparacao_reviews)
```

### 4.1 Carga no MongoDB (`importar_reviews`)

- Verifica o manifesto antes de ler e recusa ficheiros diferentes, sem escrever nada.
- **Pressupostos**, que fazem parar a carga: JSON válido; `user_id`, `parent_asin`, `timestamp` e `rating` presentes e
  com o tipo certo; nenhuma chave repetida com conteúdo diferente; nenhum produto repetido nos metadados. Todos têm
  0 casos medidos.
- Filtra a janela antes de carregar. Só os produtos com reviews na janela entram na coleção `produtos`.
- `_id` da review = `user_id|parent_asin|timestamp`; `_id` do produto = `parent_asin`. Uma linha repetida fica uma
  vez, com `_ocorrencias` = número de cópias.
- Com as coleções vazias, insere em lote e só cria os índices secundários no fim, o mesmo padrão da Fase 1. Nas
  cargas seguintes, escreve por *upsert* com `$setOnInsert`: o que já existe não muda.
- Cada execução deixa um documento em `cargas`, com as contagens, os SHA-256 e a duração. O ETL só aceita uma carga
  cujos SHA-256 coincidam com o manifesto.

### 4.2 Etapa `reviews` do ETL

- **Verificações prévias, só de leitura:** modo pedido coerente com o watermark; `dim_atributo` com termos; carga
  do MongoDB válida. Se falharem, nada é escrito.
- **Janela:** só semanas terminadas na data de referência e posteriores ao watermark, a mesma regra das outras fontes
  semanais. O watermark fica na última semana terminada processada.
- **Blocos de 13 semanas:** a janela é extraída por blocos alinhados às segundas-feiras. Nenhuma semana fica
  repartida, por isso o grão não muda; o teste de equivalência corre a mesma carga em blocos de 1 semana e de
  13 semanas e obtém o mesmo facto. Os blocos baixaram o pico de memória do processo de 2,7 GB para 0,6 GB (§11).
- **Filtro de vestuário,** pelo título: uma lista de peças (*dress*, *blouse*, *jeans*…) e uma lista de exclusões
  (calçado, joalharia, malas, roupa interior, fatos de banho…). Ficam 460 218 reviews de vestuário (36%).
- **Termos:** os 88 termos não ambíguos de `dw.dim_atributo`. São procurados no título, nas categorias, nas
  características e nos detalhes do produto, com limites de palavra (*lace* não apanha *necklace*). Os mais longos são
  procurados primeiro, para que *long sleeve* não conte também como *long*. Os 8 termos ambíguos ficam de fora, como
  no Google Trends.
- **Semana:** segunda-feira da semana UTC do `timestamp`, com `validacoes.segunda_feira`.
- **Uma só transação:** *advisory lock*, `raw`, `stg`, quarentena, facto e watermark. Uma falha simulada depois do
  facto não deixa nada escrito (teste).

### 4.3 Disponibilidade temporal

Uma review da semana s só entra quando a semana s termina. O sinal da experiência usa, na origem t, a linha da
semana t − 7 (regra C1 da Fase 5). O teste de perturbação altera semanas futuras e confirma que o sinal passado não
muda.

## 5. Facto `dw.fact_opiniao_atributo` e vista `dw.vw_opiniao_atributo`

**Grão:** atributo × semana, só com as combinações que têm reviews. **Medidas, todas aditivas:**
- `n_reviews`;
- `n_produtos`, aditivo entre atributos mas não entre semanas;
- `soma_notas`;
- `n_positivas` (4 ou 5 estrelas);
- `n_verificadas` (compra verificada);
- `n_reviews_vestuario_semana`, o denominador da quota.

A vista calcula as taxas a partir das medidas: `nota_media`, `pct_positivas`, `pct_verificadas` e `quota`
(reviews do atributo ÷ reviews de vestuário da semana). Assim, uma agregação por mês ou por período soma as medidas
e só depois divide.

| Medida | 09/11/2026 | 2026-12-10 (com a P-07) |
|---|---|---|
| Linhas do facto | 6 402 | 6 433 |
| Semanas | 173, todas segundas-feiras | igual |
| Termos com reviews | 67 de 88: categoria 24 de 27, cor 10 de 10, tecido 33 de 51 | igual |
| Correspondências review × termo | 596 458 | 605 837 |
| Termos com mais reviews | *black* 102 724; *long sleeve* 66 655; *blue* 55 039; *cotton* 51 803; *sleeveless* 48 357 | *black* 103 854; *long sleeve* 68 052; *blue* 55 902; *cotton* 51 968; *sleeveless* 48 874 |
| Médias das linhas do facto | nota 3,86; 67,8% positivas; 95,8% compras verificadas | nota 3,85; 67,6% positivas; 95,8% compras verificadas |
| Séries com ≥ 30 reviews em mais de metade das semanas | 7 categorias, 7 cores e 2 tecidos, como no estudo de viabilidade | igual |

## 6. Qualidade e quarentena

| Regra | Ação | Casos |
|---|---|---|
| Q11 review repetida no ficheiro (linha idêntica) | sinalizar; contada uma vez | 11 013 |
| Q12 review sem metadados do produto | rejeitar | 0 |
| Q13 nota fora de {1, …, 5} | rejeitar | 0 |
| Q08 chave estrangeira inexistente (termo do `stg` sem atributo na dimensão) | rejeitar | 0 |

As reviews fora da janela não são um problema de qualidade: ficam de fora por desenho e são contadas no registo da
carga. Q12 e Q13 têm 0 casos nos dados reais; existem para a carga não depender dessa sorte.

## 7. Camadas e controlo

- `raw.reviews_amazon`: a projeção extraída, por execução (269 MB).
- `raw.produtos_amazon`: os metadados de produto, uma vez por conteúdo (chave `parent_asin` + SHA-256 do conteúdo), como
  `ctl.ficheiro_externo` (231 MB).
- `stg.produtos_amazon` e `stg.opiniao_atributo`: `UNLOGGED`, como o resto do `stg`.
- `ctl.execucao.parametros` guarda o identificador da carga do MongoDB e os SHA-256; o watermark chama-se
  `mongo.reviews_amazon`.

## 8. Testes (`tests/test_fase9_reviews.py`, 25 testes)

**15 unitários** (marcador `unitario`, dados sintéticos):
- leitura: janela, linhas repetidas, produtos sem metadados;
- os pressupostos fazem falhar a leitura;
- filtro de vestuário (*dress shoes* fica de fora);
- limites de palavra (*lace* não apanha *necklace*) e termos mais longos primeiro;
- semana UTC;
- janela de extração;
- blocos contíguos, alinhados às segundas-feiras;
- agregação ao grão e Q11–Q13;
- SHA-256 do produto independente da ordem das chaves;
- o sinal só usa semanas terminadas;
- amostra de validação manual: realce do termo com limites de palavra, excerto do contexto, leitura das marcas e
  precisão com o intervalo de Wilson.

**10 de integração** (marcadores `integracao` e `mongo`; saltam se o MongoDB não estiver acessível):
- carga no MongoDB idempotente: 0 inseridos e 0 alterados na 2.ª carga;
- ficheiro diferente do manifesto: nada é carregado;
- equivalência: 4 cargas incrementais = 1 carga única em blocos de 1 semana;
- reexecução, modos recusados e falha simulada sem efeitos;
- no stack principal:
  - MongoDB = última carga;
  - `raw` = MongoDB semana a semana (173 semanas);
  - grão e ausência de futuro;
  - Q11 = reviews repetidas no MongoDB;
  - reexecução à mesma data sem alterações;
  - a experiência reproduz a Fase 6 e é determinística.

**Testes das fases anteriores:** `tests/test_fase2_dw.py` passou a contar as tabelas novas e as regras Q01–Q13;
`tests/test_fase6_previsao.py` conta os 6 factos da Fase 6 sem o das reviews.

## 9. Verificação e validação

### 9.1 `python -m src.utils.verificar_fase9` (só leitura): 14/14

- ficheiros iguais ao manifesto; MongoDB = registo da última carga; timestamps dentro da janela; índices;
- `12_reviews.sql` aplicado; 173 semanas, todas segundas-feiras; nenhuma semana depois da referência;
- `raw` = reviews do MongoDB; produtos no `raw` = produtos com reviews;
- Q11 = reviews com `_ocorrencias > 1`; produtos sem metadados, Q12 e Q13 = (0, 0, 0);
- **recontagem a partir dos ficheiros originais:** relê-os sem passar pelo MongoDB nem pela extração e agregação do
  ETL, mas aplica as mesmas regras de filtro e de correspondência (importadas do ETL), cuja validade se mede na §9.2.
  Fá-lo para 3 semanas sorteadas com semente fixa (23/01/2017, 25/09/2017 e 25/03/2019). As 109 combinações termo × semana coincidem com o
  facto.

### 9.2 Validação das correspondências (manual e assistida)

`python -m src.utils.verificar_fase9 --amostra 100` escreve `docs/fase9_amostra_correspondencias.md`, com
100 correspondências produto × termo sorteadas entre 230 344 (semente 20261109): 33 de categoria, 48 de cor e 19 de
tecido. O ficheiro fica fora do Git (`.gitignore`), porque tem títulos de produtos da Amazon; a semente permite
refazê-lo. Cada item mostra o título completo, com o termo a negrito, e o excerto onde o termo aparece quando não
está no título.

Cada item é marcado segundo as regras no topo do ficheiro:
- «s»: o termo descreve o produto;
- «n»: o termo não descreve o produto;
- «?»: o texto não chega para decidir, e o item fica fora da conta.

`python -m src.utils.verificar_fase9 --precisao` calcula a precisão, s ÷ (s + n), com o intervalo de confiança de 95 %
de Wilson, no total e por tipo. Para não se perderem marcas, o gerador recusa substituir um ficheiro já marcado.

**Quem marcou (10/11/2026):**
- Diogo Borges marcou 23 itens: os 17 primeiros, todos de categoria, e 6 dos 7 que têm o termo fora do título.
- O modelo de linguagem Claude Opus 5.5 marcou os outros 77, a pedido de Diogo Borges, com uma justificação curta
  por item.
- Os dois conjuntos não se sobrepõem, por isso não há medida de concordância entre eles.

**Resultado:**

| Grupo | Itens | «s» | «n» | Precisão | IC 95 % (Wilson) |
|---|---|---|---|---|---|
| Total | 100 | 96 | 4 | 96,0 % | 90,2 %–98,4 % |
| Categoria | 33 | 30 | 3 | 90,9 % | 76,4 %–96,9 % |
| Cor | 48 | 48 | 0 | 100 % | 92,6 %–100 % |
| Tecido | 19 | 18 | 1 | 94,7 % | 75,4 %–99,1 % |

Nenhum item ficou com «?».
- **Onde está o termo:** 93 dos 100 itens têm o termo no título, e 89 desses estão certos. Os outros 7 têm-no
  noutros campos, e estão todos certos.
- **Os 4 erros:** estão todos no título e foram todos marcados pelo modelo.
  - Três têm outro sentido:
    - «shirt dress» foi apanhado dentro de «T-Shirt Dress» (#18 e #20), e um vestido-T-shirt não é um
      vestido-camisa;
    - «shorts» foi apanhado num macacão curto, em «Top Shorts Rompers» (#24).
  - O quarto vem do filtro de vestuário: umas meias de liga com «Lace Top» passaram como vestuário (#95), porque as
    meias de liga e os collants não estão nas exclusões.
- **Caso discutível:** no #59, o «blue» vem de uma lista de palavras-chave nas características. Diogo Borges
  marcou-o «s».
- **Conclusão:**
  - Com 96 % de precisão, o resultado negativo de §10 dificilmente se explica por falsos positivos na
    correspondência.
  - Não são falsos positivos suficientes para rever os termos agora.
  - Ficam como melhorias possíveis: procurar «t-shirt dress» antes de «shirt dress» e excluir meias de liga e
    collants do filtro.

## 10. Valor preditivo (experiência isolada)

- **Sinal `r1`:** variação homóloga, em 4 semanas, da quota de reviews do atributo, com a construção de
  `interesse_homologo_gt` (Fase 6). A quota normaliza o crescimento da própria plataforma.
- **Modelos:** os termos, as origens e os horizontes da Fase 6. Sem sinal não há previsão, como no Google Trends.
  - `A_REV`: sazonal ingénuo + `r1`;
  - `A_MOMENTUM_REV`: sazonal ingénuo + momentum dos talões + `r1`;
  - `A_MOMENTUM_AMOSTRA_REV`: o `A_MOMENTUM` só nas linhas onde o `A_MOMENTUM_REV` tem previsão, para comparar os
    dois na mesma amostra.
- **Avaliação:** `avaliacao.metricas`, emparelhada com o sazonal ingénuo puro, *bootstrap* em blocos, semente 7.
  Resultados em `ml.comparacao_reviews`. `dim_modelo`, `fact_previsao` e `ml.comparacao_atributo` não mudam.

Ganho de MAE face ao sazonal ingénuo puro, origens de 2019, IC 95% (positivo = melhor):

| Tipo | Modelo (linhas) | h = 1 | h = 4 | h = 8 |
|---|---|---|---|---|
| categoria | `A_MOMENTUM` (6 836) | +0,121 [+0,070; +0,168] | +0,055 [+0,024; +0,084] | +0,031 [+0,006; +0,054] |
| | `A_MOMENTUM_AMOSTRA_REV` (5 853) | +0,117 [+0,062; +0,167] | +0,064 [+0,036; +0,097] | +0,037 [+0,012; +0,062] |
| | `A_MOMENTUM_REV` (5 853) | +0,111 [+0,050; +0,165] | +0,047 [+0,021; +0,076] | +0,026 [−0,007; +0,047] |
| | `A_REV` (5 853) | −0,016 [−0,032; −0,001] | −0,028 [−0,056; −0,011] | −0,007 [−0,023; +0,011] |
| cor | `A_MOMENTUM` | +0,060 [+0,029; +0,088] | +0,007 [−0,012; +0,027] | −0,002 [−0,013; +0,009] |
| | `A_MOMENTUM_AMOSTRA_REV` | +0,060 [+0,030; +0,089] | +0,007 [−0,014; +0,025] | −0,002 [−0,012; +0,010] |
| | `A_MOMENTUM_REV` | +0,056 [+0,024; +0,084] | −0,014 [−0,041; +0,011] | −0,026 [−0,047; −0,003] |
| | `A_REV` | −0,024 [−0,053; −0,002] | −0,045 [−0,070; −0,021] | −0,023 [−0,042; −0,007] |
| tecido | `A_MOMENTUM` | +0,052 [+0,000; +0,091] | −0,006 [−0,038; +0,020] | −0,019 [−0,038; −0,003] |
| | `A_MOMENTUM_AMOSTRA_REV` | +0,054 [−0,005; +0,099] | −0,004 [−0,039; +0,029] | −0,024 [−0,049; +0,004] |
| | `A_MOMENTUM_REV` | +0,052 [−0,004; +0,097] | −0,012 [−0,052; +0,027] | −0,030 [−0,057; −0,007] |
| | `A_REV` | −0,030 [−0,054; −0,011] | −0,045 [−0,074; −0,022] | −0,032 [−0,051; −0,014] |

As linhas da cor e do tecido são as mesmas da categoria: 6 836 para o `A_MOMENTUM` e 5 853 para os outros três modelos,
somadas pelos três tipos. As 983 linhas sem sinal são de 25 termos sem nenhuma review no facto (verificado a
09/11/2026).

**Conclusão: as reviews não melhoram a previsão** (confirmada a 2026-12-10, §10.1).
- Sozinho, o sinal das reviews (`A_REV`) fica pior do que o sazonal ingénuo nas 9 combinações de tipo e horizonte. Em 8
  delas o intervalo de confiança fica todo abaixo de 0.
- Comparado na mesma amostra, juntar o sinal ao momentum (`A_MOMENTUM_REV` contra `A_MOMENTUM_AMOSTRA_REV`) piora as
  9 combinações, entre 0,002 e 0,024.
- Os modelos de produção não mudam. As reviews ficam como informação descritiva da opinião por atributo, como o
  Google Trends na Fase 4.
- É um resultado negativo útil: mostra que a integração funciona e que a pergunta foi testada com o mesmo rigor das
  outras fontes.

### 10.1 Repetição com os falsos negativos corrigidos (P-07, 2026-12-10)

- **O problema (achado MB-11 da auditoria final):** títulos como «Dress with Belt», «Boot Cut Jeans» ou «Scarf Neck
  Blouse» eram excluídos por uma palavra de acessório, e «long-sleeve», com hífen, não correspondia ao termo
  «long sleeve».
- **A correção:** exceções às exclusões e o hífen entre letras tratado como espaço, sem partir «t-shirt», com testes
  unitários com esses títulos (`tests/unitarios/test_reviews_falsos_negativos.py`). O facto e o *watermark* das reviews
  foram limpos e a carga inicial correu de novo (317 s), seguida da experiência (16 s).
- **Regra de leitura, registada antes (P-07 em `docs/ideias.md`):** as reviews passam a melhorar a previsão se,
  juntas ao momentum, melhorarem o MAE em pelo menos 5 das 9 combinações tipo × horizonte.

**O que mudou na carga:**
- reviews de vestuário nas 173 semanas: 460 218 → 465 957 (+5 739);
- correspondências review × termo: 596 458 → 605 837 (+9 379, +1,6 %); linhas do facto: 6 402 → 6 433;
- maiores ganhos: *long sleeve* +1 397, *maxi* +1 367, *black* +1 130, *blue* +863, *long dress* +668; 35 dos 67
  termos ficam iguais, e só o *nylon* perde (−28);
- a quarentena Q11 não muda (11 013), as séries com volume suficiente também não, e o `verificar_fase9` passa 14/14.

Ganho de MAE face ao sazonal ingénuo puro, origens de 2019, IC 95% (positivo = melhor), com as mesmas linhas da §10:

| Tipo | Modelo | h = 1 | h = 4 | h = 8 |
|---|---|---|---|---|
| categoria | `A_MOMENTUM` | +0,121 [+0,070; +0,168] | +0,055 [+0,024; +0,084] | +0,031 [+0,006; +0,054] |
| | `A_MOMENTUM_AMOSTRA_REV` | +0,117 [+0,062; +0,167] | +0,064 [+0,036; +0,097] | +0,037 [+0,012; +0,062] |
| | `A_MOMENTUM_REV` | +0,106 [+0,047; +0,157] | +0,039 [+0,007; +0,069] | +0,019 [−0,014; +0,040] |
| | `A_REV` | −0,023 [−0,040; −0,008] | −0,041 [−0,084; −0,014] | −0,015 [−0,034; +0,006] |
| cor | `A_MOMENTUM` | +0,060 [+0,029; +0,088] | +0,007 [−0,012; +0,027] | −0,002 [−0,013; +0,009] |
| | `A_MOMENTUM_AMOSTRA_REV` | +0,060 [+0,030; +0,089] | +0,007 [−0,014; +0,025] | −0,002 [−0,012; +0,010] |
| | `A_MOMENTUM_REV` | +0,055 [+0,024; +0,083] | −0,014 [−0,041; +0,010] | −0,029 [−0,050; −0,008] |
| | `A_REV` | −0,023 [−0,053; −0,002] | −0,045 [−0,069; −0,022] | −0,024 [−0,041; −0,009] |
| tecido | `A_MOMENTUM` | +0,052 [+0,000; +0,091] | −0,006 [−0,038; +0,020] | −0,019 [−0,038; −0,003] |
| | `A_MOMENTUM_AMOSTRA_REV` | +0,054 [−0,005; +0,099] | −0,004 [−0,039; +0,029] | −0,024 [−0,049; +0,004] |
| | `A_MOMENTUM_REV` | +0,051 [−0,004; +0,096] | −0,012 [−0,052; +0,027] | −0,029 [−0,057; −0,007] |
| | `A_REV` | −0,031 [−0,054; −0,011] | −0,045 [−0,073; −0,022] | −0,032 [−0,051; −0,014] |

**Leitura pela regra registada:** juntar o sinal ao momentum melhora o MAE em **0 das 9** combinações (piora entre
0,002 e 0,027), por isso a conclusão da §10 mantém-se. Sozinho, o sinal continua pior do que o sazonal ingénuo nas 9,
com o intervalo todo abaixo de 0 em 8. O `A_MOMENTUM` e o `A_MOMENTUM_AMOSTRA_REV` não mudam, porque não usam as
reviews. A precisão de 96 % da §9.2 mede os falsos positivos e não foi refeita.

## 11. Recursos (medições de 09/11/2026, Windows 11, 31,6 GB de RAM)

| Passo | Duração | Pico do processo Python | Pico dos contentores (`docker stats`) |
|---|---|---|---|
| 1.ª carga no MongoDB | 17 min¹ | não medido | não medido |
| 2.ª carga no MongoDB (idempotência) | 6,6 min | 0,3 GB | MongoDB 1,5 GB; DW 0,4 GB |
| ETL, extração única (DW temporário)² | 6,1 min | 2,7 GB (2,9 GB privada) | MongoDB 1,5 GB; DW 0,2 GB |
| ETL, blocos de 13 semanas (DW temporário)² | 6,9 min | 0,6 GB (0,8 GB privada) | MongoDB 1,5 GB; DW 0,8 GB |
| `verificar_fase9` | 2,4 min | 0,25 GB (0,45 GB privada) | — |
| Experiência | 26 s³ | 0,13 GB (0,36 GB privada) | — |

¹ Com a versão inicial do carregador (só *upserts*) e em paralelo com o pipeline do DW; as cargas seguintes numa base
vazia inserem em lote. ² Inclui criar o DW temporário e carregar as dimensões (≈ 16 s). ³ A primeira execução,
com pouca memória livre no Windows, levou 5,2 min.

- **MongoDB em disco:** 890 MB (639 MB de dados comprimidos e 251 MB de índices; 1,27 GB sem compressão).
- **Gatilho do ADR-0019 (8 GB):** não foi acionado. Com os blocos, a soma dos picos dos contentores (DW, MongoDB e
  origem) foi de cerca de 2,7 GB, mais 0,8 GB do processo Python. Numa máquina de 8 GB o WSL usa, por omissão,
  até metade da RAM: cabe, com pouca folga. Convém correr as etapas uma de cada vez e parar o `postgres_origem` quando
  não é preciso.
- **Cache do WSL:** depois das cargas, a máquina virtual do WSL chegou a ocupar 10,8 GB, quase tudo cache de ficheiros
  do Linux, e o Claude Code parou duas vezes tarefas em segundo plano por falta de memória. Libertar essa cache não
  apaga dados: `wsl -d docker-desktop -u root sh -c "sync; echo 3 > /proc/sys/vm/drop_caches"`.

## 12. Como executar

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d mongo_reviews
python -m src.bootstrap.configurar_mongo
python -m src.bootstrap.importar_reviews
python -m src.bootstrap.criar_dw --atualizar
python -m src.main_etl --etapa reviews --modo inicial --data-referencia 2020-02-24
python -m src.utils.verificar_fase9 --amostra 100
python -m src.utils.verificar_fase9 --precisao      # depois de marcar a amostra à mão
python -m src.analise.experiencia_reviews --data-referencia 2020-02-24
python -m pytest tests/test_fase9_reviews.py
```

## 13. Limitações e notas para o relatório

- **Ligação só por atributo:** as reviews são de clientes da Amazon dos EUA, não da Nuna Lie nem da ZAZA. Mostram a
  opinião online sobre o atributo, não as vendas.
- **Correspondência pelo texto:**
  - o filtro de vestuário e os termos são listas fixas, em inglês;
  - na amostra de 100, a precisão é de 96 % [90,2 %; 98,4 %] (§9.2), mas a amostra só mede os falsos positivos,
    não as correspondências que faltam;
  - nenhuma validação pelo texto resolve as variantes: um anúncio (`parent_asin`) pode juntar várias cores, e uma
    review contada numa cor pode ser de outra variante, o que afeta sobretudo as cores;
  - 21 dos 88 termos não aparecem nas reviews de vestuário, e no tecido só 2 séries têm volume suficiente.
- **Termos ambíguos excluídos:** os 8 de `TERMOS_AMBIGUOS`, como no Google Trends.
- **Fora dos dashboards:** as reviews não entram no Metabase, porque a Fase F, opcional, não se fez (decisão de
  09/11). Não têm valor preditivo (§10), por isso um cartão no dashboard de decisão sugeria um uso que não têm. Além
  disso, são opinião na Amazon, não procura da empresa. Ficam em `dw.vw_opiniao_atributo` para consulta, e a demo
  mostra-as no MongoDB e no facto.
- **Experiência:** só as origens de 2019, que não são independentes entre si. Os intervalos de confiança do
  `A_MOMENTUM` diferem ligeiramente dos da Fase 6 (por exemplo, h = 4: [+0,024; +0,084] em vez de [+0,023; +0,089]).
  O *bootstrap* de `avaliacao.metricas` usa a mesma semente, mas um único gerador para todos os grupos: com mais
  modelos, cada grupo recebe outras réplicas. As estimativas pontuais são iguais, e o teste confirma-o. Um gerador por
  grupo tornaria cada intervalo independente dos outros modelos; mudaria os intervalos publicados da Fase 6, por isso
  fica como melhoria possível.
- **Licença:** os autores não declaram uma licença. Uso académico, com citação; ficheiros fora do Git e sem
  redistribuição.
- **Para o relatório:** cap. 5 (tipos de sistemas de dados: base documental para registos com esquema variável),
  cap. 6 (integração: MongoDB → DW com as mesmas regras), cap. 7 (resultado negativo da experiência) e cap. 9 (análise
  crítica); entrada de Hou et al. (2024) na bibliografia.

## Referências

Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). *Bridging language and items for retrieval and
recommendation* (arXiv:2403.03952). arXiv. https://doi.org/10.48550/arXiv.2403.03952
