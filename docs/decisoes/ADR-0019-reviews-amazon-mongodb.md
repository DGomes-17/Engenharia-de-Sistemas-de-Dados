# ADR-0019 — Reviews da Amazon (fonte semiestruturada) guardadas em MongoDB

**Estado:** Aceite · **Data:** 2026-11-09 · **Decisor:** o grupo · **Origem:** proposta P-01 em `docs/ideias.md`, decisão D-01a da auditoria inicial (aprovada pelo grupo a 2026-11-08)

> **Emenda de 2026-12-10 (auditoria final; LING-04, DOC-12, MB-11):** a validação da correspondência deixa de se dizer «verificada à mão» (23 itens marcados pelo grupo e 77 por um modelo de linguagem); os rascunhos ADR-R-0003 e ADR-R-0018 já foram aceites como ADR-0003 e ADR-0018. A P-07 (`docs/ideias.md`) corrigiu falsos negativos no filtro de vestuário e na correspondência (`src/etl/transforms/transform_reviews.py`); as contagens e a experiência da Fase 9 foram refeitas na execução final de 2026-12-10, e a conclusão mantém-se (ver «Execução final» em «Resultados medidos»).

> **Emenda de 2026-12-15 (programa de excelência, E08):** um perfil só de leitura do `meta_Amazon_Fashion.jsonl.gz` (`docs/auditoria/2026-12-14-excelencia/e08_perfil_meta_amazon.py`, saída datada ao lado; população: o ficheiro inteiro, 826 108 documentos, e não a coleção `produtos`) mostra que os 14 campos de topo aparecem em 100% dos documentos, que `categories` vem **sempre vazia**, que `features` está preenchida em 56,1% e que `details` tem 544 chaves distintas, 530 delas em menos de 1% dos documentos. O que se dizia de `categories` foi corrigido no «Contexto» e no «Desenho» (o código lê-a, mas não contribui com nada). A resposta 5 dizia que a escolha era «sobre o tipo de sistema adequado à forma dos dados e sobre a possibilidade de escalar na horizontal»; passa a dizer o mesmo que «Decisão e trade-off»: decidiu a diversidade pedida pelo entregável 5, a forma dos dados torna a escolha adequada e a escala horizontal fica descrita, não demonstrada. A resposta 6 passa a dizer a população das duas percentagens de Material. A decisão não muda, e o perfil, medido depois dela, não é a sua razão.

> **Emenda de 2026-12-15 (programa de excelência; E51 e RC8):** na linha «Extração» do desenho, «o ETL lê com um utilizador só de leitura, como na origem relacional» só fica exato depois de ativar o papel `etl_leitura` na origem principal (emenda de 2026-12-15 ao ADR-0001); até lá, a origem relacional é lida numa transação só de leitura, com o dono. O utilizador `reviews_leitura` do MongoDB não muda. Um pedido de eliminação de um `user_id` da Amazon apaga-o também no MongoDB e em `raw.reviews_amazon`, e a lista de supressão é aplicada pelo `importar_reviews` (emenda de 2026-12-15 ao ADR-0014).

## Contexto

- Todas as fontes integradas são estruturadas: CSV do Visuelle 2.0 e Google Trends (achado C2b-01 da auditoria). O enunciado descreve o desafio como a «diversidade estrutural — estruturados, semiestruturados e não estruturados», dá como exemplo de fonte adicional «opiniões de clientes sobre produtos» e pede, no entregável 5, os tipos de sistemas de dados adequados. A hipótese H8 do `CLAUDE.md` (NoSQL para JSON e texto) estava por implementar.
- O grupo aprovou a 2026-11-08 a fonte semiestruturada: reviews do Amazon Reviews 2023, categoria Amazon_Fashion (Hou et al., 2024). Ficou por decidir **onde guardar os documentos**.
- Estudo de viabilidade de 2026-11-08 (ficheiros oficiais em `TP/amazon_reviews_2023/`, fora do Git, com manifesto SHA-256; detalhe em `docs/ideias.md`, P-01):

| Medida | Valor |
|---|---|
| Reviews no ficheiro | 2 500 939 (2002–2023); 0 registos inválidos |
| Janela do Visuelle (2016-11-01 a 2020-02-23, 173 semanas) | 1 288 505 reviews de 447 864 produtos; 100% com metadados |
| Vestuário (filtro pelo título) | 185 371 produtos e 464 348 reviews |
| Séries atributo × semana com ≥ 30 reviews em mais de metade das semanas | 7 categorias, 7 cores, 2 tecidos |
| Forma dos registos | JSON Lines; `details` é um dicionário com chaves variáveis; `features` é uma lista de comprimento variável; `categories` é uma lista, mas vem sempre vazia (corrigido a 2026-12-15, E08); texto livre na review |
| Recursos | ≈ 2,5 min por passagem completa em streaming; memória máxima do processo ≈ 0,37 GB |

- Restrições: máquinas com 8–16 GB de RAM e só CPU; tudo em Docker Compose; entrega até 20/12/2026; código congelado a 13/12. Pico de memória medido na auditoria, sem a nova fonte: DW 1,5 GB, origem 0,7 GB, Metabase 1,25 GB e processos Python 1,4 GB (`docs/auditoria/evidencias/docker-stats.md`).

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. MongoDB (base documental) entre os ficheiros e o DW** — *escolhida* | guarda cada registo tal como chega (esquema na leitura); campos aninhados e listas consultáveis; índices e pipeline de agregação para a extração; acrescenta um **tipo de sistema de dados** à arquitetura (entregável 5, H8, C2b-01); caminho conhecido para escalar na horizontal | mais um serviço (memória, arranque, volume, credenciais, versão); sem transações entre o MongoDB e o PostgreSQL; segunda linguagem de consulta para explicar; os testes de integração e a CI passam a precisar do contentor |
| B. JSONB no PostgreSQL do DW | sem serviço novo; operadores JSON e índices GIN; uma só linguagem (SQL); a carga e a transformação podem ficar na mesma transação; reutiliza testes, cópias e acessos existentes | a arquitetura continua com uma só tecnologia de base de dados; o entregável 5 só se defende como «relacional com um tipo documental»; C2b-01 fica parcialmente respondido |
| C. Ler os JSONL diretamente no ETL, sem base intermédia | o mais simples: Python lê, filtra e carrega só os campos necessários | os documentos nunca vivem num sistema que preserve a sua forma; cada execução relê 290 MB comprimidos (≈ 2,5 min); não há consulta ad hoc aos documentos |
| D. Não fazer (ficar com as fontes estruturadas e, se houver tempo, as imagens) | nenhum esforço nem risco técnico | os semiestruturados continuam em falta face ao enunciado; a pergunta mais previsível da defesa fica sem resposta |

## Decisão e trade-off

**Opção A.** As reviews e os metadados de produto ficam no MongoDB; o ETL extrai deles uma projeção e carrega o DW relacional, que continua a ser o único sistema lido pelo Metabase.

Na comparação feita a 2026-11-09, o JSONB (opção B) foi identificado como a opção de menor custo de operação e de explicação, e funcionaria para este volume. O grupo escolheu o MongoDB porque **a diversidade de sistemas de dados, pedida pelo entregável 5 e em falta segundo a auditoria (C2b-01, H8), pesou mais do que o custo de mais um serviço**. Esse custo fica limitado pelo desenho seguinte.

### Desenho

| Aspeto | Decisão |
|---|---|
| Aterragem | os dois `.jsonl.gz` oficiais ficam imutáveis fora do Git, numa pasta indicada no `.env` (por omissão `../amazon_reviews_2023`, ao lado do repositório), com manifesto SHA-256 verificado antes da carga |
| Carga no MongoDB | carregador em Python com `pymongo`, leitura em streaming e **filtro da janela do Visuelle antes de carregar** (2016-11-01 a 2020-02-23); só entram os produtos com reviews na janela |
| Coleções | `reviews` (uma review por documento; índices em `parent_asin` e `timestamp`) e `produtos` (um produto por documento) |
| Idempotência no MongoDB | `_id` determinístico: reviews pela chave natural (`user_id`, `parent_asin`, `timestamp`); produtos por `parent_asin`; escrita por *upsert*, por isso repetir a carga não duplica. As colisões de chave com conteúdo diferente são contadas e registadas |
| Extração | pipeline de agregação: filtro por `timestamp` (semanas terminadas até à data de referência, a partir do watermark), `$lookup` de `reviews` para `produtos` e projeção só dos campos necessários; o ETL lê com um utilizador só de leitura, como na origem relacional (RO3) |
| Transformação | em Python, no `stg`: filtro de vestuário pelo título e correspondência de atributos pelo texto (título, `features` e `details`; `categories` também é lida, mas vem sempre vazia) com `dw.dim_atributo` como tabela de termos; os termos ambíguos ficam excluídos, como no Google Trends |
| DW | novo facto `dw.fact_opiniao_atributo` (atributo × semana): `n_reviews`, `n_produtos`, `nota_media`, `pct_positivas` (4–5 ★), `pct_verificadas`; carga numa **só transação por fonte** (I32), com *upserts* que só alteram linhas diferentes (`IS DISTINCT FROM`), e watermark em `ctl` |
| Qualidade | regras novas a seguir a Q10: review sem metadados do produto; JSON inválido; `timestamp` fora da janela; nota fora de [1, 5]; colisão de chave. Os registos rejeitados vão para a quarentena |
| Anti-fuga | só semanas terminadas antes da data de referência (regra I42 das fontes semanais) |
| Serviço | imagem oficial `mongo` com versão exata fixada no plano de implementação; cache do WiredTiger limitada a ≈ 0,5 GB (`--wiredTigerCacheSizeGB 0.5`); porta publicada só em `127.0.0.1` e configurável no `.env` (por omissão diferente da 27017); credenciais só no `.env`; volume próprio; *healthcheck* por `ping` |

## Consequências

**Fica mais fácil:**
- mostrar uma fonte semiestruturada guardada num sistema adequado à sua forma e responder ao entregável 5, à hipótese H8 e ao achado C2b-01;
- manter os registos sem os achatar: o texto livre e os campos variáveis ficam disponíveis para usos futuros (por exemplo, análise de sentimento);
- explicar a classificação das fontes (P-02) com um exemplo real de cada tipo.

**Fica mais difícil:**
- operar mais um serviço: memória, arranque, *healthcheck*, volume, credenciais e duas versões a fixar (imagem e `pymongo`);
- explicar duas linguagens de consulta (SQL e agregações do MongoDB) na defesa;
- testar: os testes de integração e a CI da decisão D-08 precisam do contentor MongoDB;
- manter a consistência sem transações entre sistemas: depende da idempotência das duas cargas e da repetição.

**Dívida técnica aceite:**
- MongoDB num só nó, sem réplicas nem *sharding*: a escalabilidade horizontal fica descrita, não demonstrada;
- só a janela do Visuelle é carregada (1,29 M de 2,5 M reviews);
- o texto livre é guardado, mas só é usado através da nota e das contagens;
- o Metabase não lê o MongoDB; o facto fica no DW, fora dos dashboards (ver «Valor» em «Resultados medidos»);
- a correspondência é feita com texto em inglês de um marketplace dos EUA e termos de um catálogo italiano: só 2 tecidos têm volume suficiente.

**Pressupostos documentados:** a ligação ao catálogo da ZAZA é só por atributo; as reviews medem a opinião online sobre o atributo, não a procura dos clientes da ZAZA, e usam-se como sinal relativo (variação no tempo), nunca em totais; licença não declarada pelos autores, por isso uso académico, citação e nenhuma redistribuição.

**Relação com outros ADR:** substituiu, nesta parte, os rascunhos retroativos ADR-R-0003 (só fontes estruturadas; reviews excluídas) e ADR-R-0018 (NoSQL excluído), que foram revistos e aceites a 2026-11-11 como ADR-0003 e ADR-0018.

## Validação

- **Unitários** (`pytest`, JSONL sintético): limites de palavra, termos ambíguos, filtro de vestuário, `timestamp` em milissegundos, atribuição da semana, filtro da janela, chave `_id`.
- **Integração** com uma amostra de 10 000 linhas: ficheiro → MongoDB → DW; contagens reconciliadas por semana (documentos na janela = reviews extraídas; reviews por atributo e semana no `stg` = facto).
- **Idempotência:** segunda carga com 0 documentos inseridos ou modificados no MongoDB e 0 linhas alteradas no DW.
- **Anti-fuga:** reviews da semana em curso não entram no facto.
- **Recursos:** tempo da carga completa e memória máxima do contentor MongoDB (`docker stats`), comparados com os valores da auditoria.
- **Correspondência:** amostra de 100 correspondências atributo × produto, 23 marcadas pelo grupo e 77 por um modelo de linguagem, com justificação. Feito a 10/11/2026: ver «Resultados medidos».
- **Valor:** comparação emparelhada com o mesmo esquema do Google Trends (`src/analise/previsao.py`, modelo `A_GT`), com intervalos de confiança; o resultado é reportado, mesmo que o ganho seja nulo.

## Como explicar ao professor

As reviews da Amazon são registos JSON com campos variáveis e aninhados e com texto livre: são a fonte semiestruturada que faltava. Guardámo-las no MongoDB porque é uma base documental: aceita cada registo tal como chega, sem impor um esquema à entrada, e consulta campos aninhados com índices e agregações. O DW continua relacional: o ETL extrai do MongoDB só a projeção de que precisa, aplica as mesmas regras de qualidade e anti-fuga e carrega um facto atributo × semana. A alternativa JSONB no PostgreSQL era mais simples de operar; aceitámos o custo de mais um serviço, limitado em memória e só acessível localmente, para que a arquitetura use o tipo de sistema adequado a cada forma de dados.

## Perguntas prováveis do júri

1. **Porque não guardaram o JSON no PostgreSQL, com JSONB?** Funcionaria para este volume e era mais simples. Escolhemos o MongoDB porque o entregável 5 pede os tipos de sistemas de dados adequados a cada fonte, e uma base documental é o tipo natural para registos com esquema variável. O custo de mais um serviço foi limitado: cache de 0,5 GB, porta local, versão fixa e carga idempotente.
2. **Os dados da Amazon não são da ZAZA. Que valor têm?** A ligação é só por atributo (categoria, cor, tecido), e isso é um pressuposto documentado. As reviews são um sinal relativo da opinião online sobre o atributo, nunca a procura da ZAZA. O valor preditivo é medido com o mesmo teste emparelhado do Google Trends e reportado, seja qual for.
3. **Porque não carregaram as 2,5 M reviews?** Só a janela do Visuelle é comparável com as vendas. Filtrar antes de carregar reduz o volume para 1,29 M e evita guardar dados sem uso; os ficheiros completos ficam na aterragem, com manifesto SHA-256.
4. **Como é que a carga é idempotente, sem transações entre o MongoDB e o PostgreSQL?** Cada documento tem um `_id` determinístico e é escrito com `$setOnInsert`, por isso repetir a carga não duplica nem altera nada. No DW, cada fonte carrega numa só transação, com *upserts* que só alteram linhas diferentes; se falhar, nada fica a meio. O teste mostra 0 alterações na segunda carga.
5. **O MongoDB está lá só para dizer que há NoSQL?** Faz trabalho real: guarda os documentos tal como chegam, indexa por produto e data e serve a extração por agregação. Reconhecemos que, a esta escala, o PostgreSQL também chegaria. O que decidiu foi a diversidade de sistemas pedida pelo entregável 5; a forma dos documentos torna a escolha adequada (o nível de topo é fixo, mas `details` tem 544 chaves, 530 delas em menos de 1% dos produtos), e a escala horizontal fica descrita, não demonstrada (um só nó).
6. **Como tratam campos que mudam de produto para produto?** O MongoDB não exige esquema; o ETL projeta só os campos de que precisa e trata a ausência como nulo. A correspondência de atributos é feita pelo texto, porque as chaves estruturadas são raras: Material aparece em 0,7% dos produtos de vestuário com reviews na janela (estudo de viabilidade de 2026-11-08) e em 2,7% de todos os produtos do ficheiro (perfil de 2026-12-15).
7. **Como evitam a fuga de informação com as reviews?** Só entram semanas terminadas antes da data de referência, a mesma regra das outras fontes semanais; a extração filtra por `timestamp`.
8. **Podem usar estes dados?** Os autores não declaram uma licença. Uso académico, com citação de Hou et al. (2024), ficheiros fora do Git e sem redistribuição.

## Gatilhos de revisão

- O docente indicar que não espera fontes semiestruturadas ou que prefere uma só tecnologia de base de dados: reavaliar entre B e D.
- A stack completa com o MongoDB não couber numa máquina de 8 GB (medição na implementação): passar para B.
- A implementação não estar concluída e testada até 29/11/2026: reduzir o âmbito (só contagens por atributo) ou passar para B, que reutiliza mais código.
- A verificação manual das correspondências mostrar muitos falsos positivos: rever o filtro de vestuário e os termos.
- Mudança das condições de uso do Amazon Reviews 2023.

## Atualização na implementação (2026-11-09, Fase 9)

A decisão mantém-se. Detalhes fixados durante a implementação (`docs/fase9_reviews.md`):

- **Versões:** imagem `mongo:8.0.34` (série 8.0); `pymongo>=4.19,<5`, testado com a 4.19.0 (exige Python 3.11+).
- **Janela:** alinhada às segundas-feiras, de 31/10/2016 a 23/02/2020 (173 semanas completas, UTC), para a primeira semana não ficar só com 6 dias.
- **Qualidade:**
  - *pressupostos* que fazem parar a carga: JSON inválido, campos obrigatórios em falta ou com tipo inesperado, chave repetida com conteúdo diferente, produto repetido nos metadados;
  - *regras por registo* no ETL: **Q11** review repetida no ficheiro (linha idêntica; sinalizada e contada uma vez), **Q12** review sem metadados do produto, **Q13** nota fora de {1, …, 5};
  - as reviews fora da janela não são um problema de qualidade: ficam de fora por desenho e são contadas no registo da carga.
- **Carga no MongoDB:** a primeira carga, com as coleções vazias, insere em lote e só cria os índices secundários no fim (o mesmo padrão da Fase 1). As seguintes escrevem por *upsert* com `$setOnInsert`.
- **Facto:** medidas aditivas (`n_reviews`, `n_produtos`, `soma_notas`, `n_positivas`, `n_verificadas`, `n_reviews_vestuario_semana`). A nota média, as percentagens e a quota estão na vista `dw.vw_opiniao_atributo`. Assim, as agregações por mês ou por período ficam corretas.
- **Raw:** a projeção das reviews é guardada por execução. Os metadados de produto ficam uma vez por conteúdo (`raw.produtos_amazon`, chave `parent_asin` + SHA-256 do conteúdo), como `ctl.ficheiro_externo`.
- **Extração por blocos de 13 semanas**, alinhados às segundas-feiras. A primeira medição deu 2,7 GB de pico no processo do ETL, acima do limite de 2 GB fixado no plano. Com os blocos, o pico baixou para 0,6 GB e o facto ficou igual: o teste de equivalência corre a carga em blocos de 1 e de 13 semanas.
- **Valor preditivo:** experiência isolada (`src/analise/experiencia_reviews.py`, tabela `ml.comparacao_reviews`). `previsao.py` passou a aceitar sinais extra sem mudar os modelos de produção. O resultado foi negativo; ver a secção seguinte.

### Resultados medidos (09/11/2026; detalhe em `docs/fase9_reviews.md`)

- **Carga:**
  - 2 500 939 linhas lidas, das quais 1 289 499 na janela;
  - 12 825 linhas repetidas, correspondentes a 11 013 reviews (Q11);
  - 1 276 674 reviews únicas e 448 080 produtos, todos com metadados;
  - 890 MB em disco.

  A 2.ª carga inseriu e alterou 0 documentos e levou 6,6 min.
- **ETL:** 6 402 linhas no facto, de 67 termos ao longo de 173 semanas. Q12 e Q13 com 0 casos. Repetir à mesma data altera 0 linhas.
- **Validação:**
  - `verificar_fase9` 14/14, incluindo uma recontagem a partir dos ficheiros originais em 3 semanas sorteadas: as 109 combinações termo × semana coincidem;
  - `tests/test_fase9_reviews.py`: 25 passed, incluindo 2 testes unitários da amostra de validação;
  - a amostra de 10 000 linhas prevista na secção «Validação» foi substituída por ficheiros sintéticos nos testes e pela verificação dos dados reais completos;
  - amostra de 100 correspondências (10/11/2026): a precisão é de 96 % [IC 95 %: 90,2 %; 98,4 %]. O grupo marcou 23 itens e o modelo de linguagem Claude Opus 5.5 marcou os outros 77, com justificação. Os 4 erros vêm de termos compostos com outro sentido («T-Shirt Dress», «Shorts Rompers») e de meias de liga que passaram o filtro de vestuário. Não são falsos positivos suficientes para rever os termos (`docs/fase9_reviews.md` §9.2).
- **Recursos:** o MongoDB chegou a 1,5–1,7 GB (`docker stats`) e o ETL a 0,6 GB com os blocos. O gatilho dos 8 GB não foi acionado, mas a folga é pequena.
- **Valor:**
  - sozinho, o sinal das reviews (`A_REV`) fica pior do que o sazonal ingénuo nas 9 combinações de tipo e horizonte; em 8 delas, o intervalo de confiança a 95% fica todo abaixo de 0;
  - junto ao momentum, piora-o nas 9 combinações, comparado na mesma amostra;
  - por isso, as reviews ficam como informação descritiva e os modelos de produção não mudam;
  - também não entram nos dashboards: a Fase F, opcional, não se fez. Um cartão no dashboard de decisão sugeria um uso que as reviews não têm. Ficam em `dw.vw_opiniao_atributo` para consulta.
- **Execução final (2026-12-10), com os falsos negativos corrigidos (P-07):**
  - correspondências review × termo: 596 458 → 605 837 (+9 379, +1,6 %); facto: 6 402 → 6 433 linhas, com os mesmos 67 termos e 173 semanas;
  - maiores ganhos: *long sleeve* +1 397, *maxi* +1 367 e *black* +1 130; só o *nylon* perde (−28);
  - Q11 igual (11 013); `verificar_fase9` 14/14;
  - regra pré-registada: juntas ao momentum, as reviews melhoram o MAE em **0 das 9** combinações (eram precisas 5), por isso a conclusão mantém-se; sozinho, o sinal continua pior do que o sazonal ingénuo nas 9 (`docs/fase9_reviews.md` §10.1).

## Referências

Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). *Bridging language and items for retrieval and recommendation* (arXiv:2403.03952). arXiv. https://doi.org/10.48550/arXiv.2403.03952
