# Ideias e propostas

Registo de propostas antes de implementar (`CLAUDE.md` §4.1): o quê e porquê, alternativas (incluindo «não fazer»), impacto, esforço e como se testa. Uma proposta aprovada dá origem a um ADR em `docs/decisoes/` antes da implementação.

Estados: **Proposta** · **Aprovada** · **Rejeitada** · **Implementada**.

---

## P-01 — Fonte semiestruturada: reviews de clientes (Amazon Reviews 2023, Amazon_Fashion)

**Estado:** Aprovada pelo grupo a 2026-11-08, com base na recomendação revista da auditoria (D-01a). Armazenamento decidido a 2026-11-09: MongoDB ([ADR-0019](decisoes/ADR-0019-reviews-amazon-mongodb.md), Aceite). **Implementada a 2026-11-09** no ramo `p01-reviews-mongodb` (PR #1, integrado no `main` a 2026-11-10): ver [Fase 9](fase9_reviews.md). Amostra de 100 correspondências validada a 2026-11-10, com precisão de 96 %. Resultado da experiência: as reviews não melhoram a previsão e ficam como informação descritiva. **Responsável:** o grupo. **Prazo:** 16–29/11/2026.

### O quê e porquê

Todas as fontes integradas hoje são estruturadas (achado C2b-01 da auditoria). O enunciado descreve o desafio como a «diversidade estrutural — estruturados, semiestruturados e não estruturados» e dá como exemplo de fonte adicional «opiniões de clientes sobre produtos». As reviews do Amazon Reviews 2023 (Hou et al., 2024) cobrem os dois tipos em falta:

- **Semiestruturado:** cada review e cada produto são registos JSON (JSON Lines); os metadados de produto têm campos aninhados e variáveis (`details` é um dicionário cujas chaves mudam de produto para produto; `categories` e `features` são listas).
- **Não estruturado:** o título e o texto livre de cada review.

O objetivo não é prever melhor. É mostrar que a arquitetura acolhe e transforma dados de outra natureza, e medir com honestidade se essa informação acrescenta alguma coisa à deteção de tendências.

### Estudo de viabilidade (2026-11-08)

Ficheiros oficiais descarregados para `TP/amazon_reviews_2023/` (fora do Git), com manifesto SHA-256 nessa pasta. Leitura em streaming com a biblioteca padrão de Python; scripts no espaço de trabalho do assistente.

| Medida | Valor |
|---|---|
| Ficheiros | `Amazon_Fashion.jsonl.gz` 292 425 439 B (SHA-256 `5fa6fa83…`); `meta_Amazon_Fashion.jsonl.gz` 224 299 124 B (`0b121c74…`) |
| Reviews no ficheiro | 2 500 939 (de 2002-05-07 a 2023-09-11); 0 registos inválidos |
| Reviews por ano | 2016: 288 585 · 2017: 371 900 · 2018: 369 714 · 2019: 412 058 |
| Janela do Visuelle (2016-11-01 a 2020-02-23, 173 semanas) | 1 288 505 reviews de 447 864 produtos; 100% com metadados |
| Qualidade na janela | nota média 3,99 (57% de 5 estrelas); 95,6% compras verificadas; texto com mediana de ≈ 79 caracteres |
| `main_category` | um só valor («AMAZON FASHION»): não separa vestuário de calçado ou acessórios |
| Vestuário (filtro pelo título: dress, top, shirt, skirt, coat, cardigan, jumpsuit…; exclui sapatos, meias, joias, carteiras, roupa interior, fatos de banho, trajes) | 185 371 produtos (41,4%) e 464 348 reviews (36,0%) |
| Vestuário com pelo menos um atributo do Visuelle (88 termos; 8 ambíguos excluídos) | 144 794 produtos e 371 199 reviews |
| Atributos com correspondência no vestuário | categorias 24/27 · cores 10/10 · tecidos 33/51 |
| Atributos com ≥ 30 reviews por semana em mais de metade das 173 semanas | **7 categorias** (long sleeve, sleeveless, maxi, shorts, shirt dress, jumpsuit, long dress) · **7 cores** · **2 tecidos** (cotton, lace) |
| Sem filtro de vestuário | 278 878 produtos e 794 448 reviews, mas inflacionados por acessórios (na amostra: botas, carteiras, meias, luvas, brincos, relógios) |
| Chaves estruturadas de `details` no vestuário | Department 7,1% · Material 0,7% · Color 0,3%: a correspondência tem de ser feita pelo texto |
| Termos sem nenhuma correspondência (18) | sobretudo tecidos e cortes com nomes italianos (dainetto, chambree, marocain, plumetis, devore, milano stitch, polyviscous, gitana skirt, medium coat, medium cardigan…) |
| Recursos | ≈ 2,5 min por passagem completa; memória máxima do processo ≈ 0,37 GB |

**Leitura:** a fonte é viável para **categorias e cores** ao nível atributo × semana (14 séries robustas) e fraca para **tecidos** (só cotton e lace). O filtro de vestuário é obrigatório para não contar acessórios. O volume, 1,3 M de reviews na janela e 2,5 M no ficheiro, também dá conteúdo real à componente «volume» dos 5 V.

### Desenho proposto

```
Amazon_Fashion*.jsonl.gz (aterragem imutável, manifesto SHA-256, fora do Git)
   └─ filtro da janela 2016-11-01..2020-02-23 antes de carregar (leitura em streaming)
      └─ MongoDB: coleções reviews e produtos (documentos tal como chegam; índices parent_asin e timestamp)
         └─ ETL Python (agregação e projeção) → raw (cópia por execução) → stg (filtro de vestuário, correspondência de atributos)
            └─ dw.fact_opiniao_atributo (atributo × semana): n_reviews, n_produtos, nota_media, pct_positivas (4–5 ★), pct_verificadas
               └─ extensão descritiva do dashboard 5 e teste emparelhado de valor preditivo
```

- **Armazenamento:** MongoDB (documental, esquema na leitura), decidido a 2026-11-09 depois da comparação com JSONB no PostgreSQL (ADR-0019, com as opções, o trade-off e o desenho da carga). Reforça o entregável 5 (tipos de sistemas de dados) e responde à hipótese H8.
- **Correspondência por atributo:** `dw.dim_atributo` como tabela de correspondência (`termo_pesquisa`, `termo_ambiguo`), como no Google Trends; procura com limites de palavra no título, `categories`, `features` e `details`.
- **Regras anti-fuga:** só semanas terminadas antes da data de referência (mesma regra das fontes semanais, decisão I42).
- **Qualidade (novas regras):** review sem metadados do produto; JSON inválido; timestamp fora da janela; nota fora de [1, 5]. Correspondências com termos ambíguos ficam excluídas por construção.
- **Análise:** série «volume de reviews por atributo» e variação homóloga, testada com o mesmo esquema emparelhado do Google Trends (`src/analise/previsao.py`, modelo `A_GT`). É provável que o ganho seja nulo; será reportado como resultado.

### Pressupostos a documentar

- A ligação ao catálogo da ZAZA é **só por atributo** (categoria, cor, tecido), através de texto em inglês de um marketplace dos EUA.
- As reviews medem a **opinião online sobre o atributo**, não a procura dos clientes da ZAZA; usam-se como sinal relativo (variação no tempo), nunca em totais.
- Licença não declarada (só aviso de copyright): uso académico, citação de Hou et al. (2024), sem redistribuição.

### Alternativas consideradas

| Opção | Prós | Contras |
|---|---|---|
| **MongoDB + reviews (escolhida, ADR-0019)** | semiestruturado + texto real; exemplo do próprio enunciado; acrescenta um tipo de sistema de dados | mais um serviço; ligação só por atributo |
| JSONB no PostgreSQL + reviews | sem serviço novo; operadores JSON e índices GIN | mantém uma só tecnologia (C2b-01 fica parcial) |
| Wikipedia Pageviews (API JSON) | aberto, reprodutível, pequeno | é outro «interesse online», como o Google Trends; semiestruturado só no transporte |
| Posts de redes sociais simulados | permitidos pelo enunciado; baratos | sinal fabricado: a antecedência encontrada seria a que se lá pusesse |
| Não fazer (só imagens, D-01b) | menos trabalho | os semiestruturados continuam em falta |

### Impacto, esforço e testes

- **Impacto:** entregáveis 1 e 5 (variedade e tipos de sistemas de dados), 6 (nova integração) e 7 (nova série). Fecha a pergunta mais previsível da defesa.
- **Esforço:** L, cerca de 4–6 dias de uma pessoa, mais meio dia para o ADR e o texto dos capítulos.
- **Testes:** unitários com JSONL sintético (limites de palavra, termos ambíguos, filtro de vestuário, timestamps em milissegundos, atribuição de semana); integração com uma amostra de 10 000 linhas (MongoDB → DW, contagens reconciliadas por semana); idempotência (2.ª carga = 0 alterações); anti-fuga (só semanas terminadas).
- **Reutilização:** padrão de `etapa_google_trends` em `src/main_etl.py`; `src/utils/controlo.py` (watermark); `src/utils/quarentena.py`; `src/etl/loaders/loader.py` (`copiar`); `src/utils/integridade.py` (manifesto).

---

## P-02 — Critérios de classificação das fontes (para o capítulo 5)

**Estado:** Aprovada pelo grupo a 2026-11-08. Integrar no capítulo 5 e usar na apresentação.

Classifica-se pelo **modelo de dados**, não pelo formato do ficheiro nem pela qualidade dos valores.

| Tipo | Critério | Fontes do projeto |
|---|---|---|
| Estruturado | esquema fixo, definido à parte dos dados; todos os registos com os mesmos campos, pela mesma ordem, com valores simples; cabe diretamente em linhas e colunas | CSV do Visuelle (talões, relatório de vendas, descontos, reposições); Google Trends |
| Semiestruturado | o esquema viaja com os dados; registos com campos diferentes ou opcionais, listas e objetos aninhados; esquema definido na leitura | reviews e metadados de produto da Amazon (JSON Lines) |
| Não estruturado | sem campos; o significado tem de ser extraído | texto livre das reviews e dos produtos da Amazon (o dos produtos é processado por termos); as imagens dos produtos não foram integradas (D-01b fechada como «não fazer») |

- **Variedade não é veracidade.** Valores impossíveis (3 386 unidades negativas, duplicados, clientes anómalos) são um problema de qualidade, tratado pelas regras Q01–Q10; não mudam a forma dos dados.
- **Ressalva:** o formato CSV não impõe esquema nem tipos (tudo é texto até ser lido). Por isso o ETL valida os tipos e põe em quarentena as linhas inválidas.
- **Frase para a defesa:** «Classificamos as fontes pelo modelo de dados e não pela qualidade. Os CSV do Visuelle têm o mesmo esquema em todas as linhas e carregam diretamente em tabelas relacionais, por isso são estruturados; os valores impossíveis são um problema de veracidade, que tratamos com as regras de qualidade. As reviews da Amazon são semiestruturadas: cada registo JSON pode ter campos diferentes e aninhados.»

---

## P-03 — Prazo de conservação da camada `raw` e pedidos de eliminação (RC8): proposta para produção

**Estado:** proposta documentada a 2026-11-11, **não implementada**. É uma medida para uma passagem a produção, a decidir com a avaliação jurídica que o RC8 pede (cap. 4 e cap. 9). Não muda o sistema académico.

**O quê e porquê.**
- A `raw` guarda, por execução, uma cópia fiel do que cada ETL extraiu: a chave começa por `execucao_id`. O ETL não a relê para construir o DW, porque transforma o incremento em memória. Só a leem os verificadores e os testes de reconciliação das Fases 3, 4 e 9.
- Medido a 2026-11-11, a `raw` ocupa 1 179 MB dos 2 311 MB do DW (51 %), mais do que o `dw` (719 MB) e o `ml` (393 MB) juntos.
- Duas das tabelas maiores têm identificadores pseudónimos de pessoas, sem prazo de conservação:
  - `raw.compra_cliente`: o `cliente_id`, em 3,15 M de linhas (325 MB);
  - `raw.reviews_amazon`: o `user_id` da Amazon dentro do `review_id`, em 1,28 M de linhas (269 MB).
- O `cliente_id` também está na origem, em `dw.fact_compra` (dimensão degenerada, 435 MB) e na lista fechada dos 3 clientes anómalos, no código (`validacoes.CLIENTES_ANOMALOS`).
- Sem prazo, a `raw` cresce a cada execução e guarda dados pseudonimizados para sempre. É a parte do RC8 (Must, parcial) que ainda não tinha proposta: a retenção e os pedidos de eliminação.

| Tabela da `raw` | Tamanho | Natureza | Identificador de pessoa | Proposta |
|---|---|---|---|---|
| `compra_cliente` | 325 MB | incremento por execução | `cliente_id` | janela de retenção |
| `reviews_amazon` | 269 MB | incremento por execução | `user_id` no `review_id` | janela de retenção |
| `produtos_amazon` | 231 MB | catálogo versionado pelo conteúdo, que o ETL consulta (`ON CONFLICT`) | não | manter |
| `venda_semanal_relatorio` e `desconto_semanal` | 123 MB cada | incremento por execução | não | janela de retenção |
| `reposicao` | 90 MB | incremento por execução | não | janela de retenção |
| `gtrends_interesse` | 3,7 MB | incremento por execução | não | manter: é pequena, e as cópias datadas do CSV estão em `data/landing/gtrends/` |
| `lancamento_produto_loja`, `produto`, `loja` e `produto_marco` | pequenas | versões: uma linha só quando muda; `produto_marco` é a base de `data_lancamento_ref` | não | manter |

**Alternativas.**

| Opção | Prós | Contras |
|---|---|---|
| A. Manter tudo (estado atual) | reprocessamento e auditoria completos sem voltar à origem | cresce sem limite; dados pseudonimizados sem prazo; o RC8 continua sem medida |
| **B. Janela de retenção: manter nos incrementos só os eventos das últimas N semanas antes da data de referência da última execução reconciliada em `ctl`, e apagar os anteriores** — *proposta, com N = 13 por omissão e configurável* | tamanho estável: deixa de crescer com o histórico; prazo de conservação explícito; simples | reprocessar uma semana antiga obriga a reextrair da origem; como o ETL é idempotente, o resultado é o mesmo |
| C. B + um arquivo comprimido fora do DW (Parquet, com manifesto SHA-256), com um prazo maior | auditoria de longo prazo barata | mais uma peça a gerir; o arquivo também tem dados pseudonimizados e precisa do seu próprio prazo |
| D. Pseudonimizar de novo o `cliente_id` na `raw` (hash com sal guardado fora do DW) | reduz o risco de reidentificação | não resolve o tamanho; quebra a reconciliação com a origem |
| Não fazer | — | o RC8 continua parcial sem medida concreta |

**Porquê 13 semanas.** Um trimestre cobre as 12 semanas de vida de cada série produto × loja (ADR-0008), mais uma semana de margem: é o período em que um problema de carga ainda afeta séries em análise. É também o tamanho dos blocos do ETL das reviews.

**Pedidos de eliminação (procedimento proposto).**
1. A origem apaga o cliente; a execução seguinte do ETL já não o extrai.
2. No DW, apagar pelo `cliente_id` em `raw.compra_cliente`, em `dw.fact_compra` e nos registos de quarentena que o tenham; a `stg` é transitória.
3. Os factos analíticos (atributo × semana e o painel) não guardam o `cliente_id` e são recalculados na execução seguinte. O único modelo guardado, o `P_M2_TALOES` do RM9 (`src/analise/artefactos.py`, em `modelos/`), não contém dados de clientes: só árvores, médias por atributo e o limiar. Por isso, depois dessa execução, nada guarda os dados do cliente.
4. Se o cliente estiver na lista dos clientes anómalos, retirá-lo de `CLIENTES_ANOMALOS`. O histórico do Git continua a ter o identificador, que é pseudonimizado.
5. Para as reviews, um pedido chegaria através do publicador do dataset: apagar pelo `user_id` no MongoDB e em `raw.reviews_amazon`.

**Impacto, esforço e como se testaria (opção B).**
- Um comando de retenção com *advisory lock*, como o ETL, e registo em `ctl.execucao`: cerca de um dia, com testes.
- Os testes de reconciliação da Fase 3 e os verificadores passariam a comparar só a janela retida.
- Teste com dados sintéticos:
  - com eventos em 30 semanas e N = 13, ficam só as últimas 13;
  - os factos do `dw` não mudam;
  - aplicar duas vezes dá o mesmo resultado;
  - depois de um pedido de eliminação, nenhuma tabela tem o cliente, e os factos agregados são iguais aos de uma carga feita sem ele.

**Porque não se implementa agora.**
- Mudaria o que os testes e os verificadores reconciliam, que hoje é o histórico completo.
- Os prazos de conservação são uma decisão da organização e da sua base jurídica, que o projeto não avalia (o RC8 não afirma conformidade com o RGPD).
- No projeto académico, os dados são um dataset público de investigação, e a avaliação dos modelos precisa do histórico completo.

**Emenda de 2026-12-14 (programa de excelência).** O texto acima fica como foi escrito; quatro pontos são imprecisos e corrigem-se aqui:
1. **«A `stg` é transitória» (passo 2).** Só durante a carga: cada carga começa por `TRUNCATE` e nada a esvazia no fim (`src/main_etl.py`, «stg (transitória)»), por isso `stg.compra_cliente` guarda o `cliente_id` do último incremento até à carga seguinte. Um pedido de eliminação tem de apagar também na `stg`.
2. **A retenção só na `raw` não limita a conservação do `cliente_id`.** `dw.fact_compra` guarda-o sem prazo, como dimensão degenerada (`database/dw/06_factos_internos.sql`). A linha «Minimização» da tab-2-4 do relatório já propõe rever se os identificadores são necessários depois da carga.
3. **Reimportar a aterragem traz de volta um titular apagado.** Os CSV e os ficheiros das reviews são imutáveis (D5, `src/utils/integridade.py`), e a importação das reviews é idempotente a partir dos `.gz` (`src/bootstrap/importar_reviews.py`). É uma propriedade da reconstrução académica (RM1), que parte dos ficheiros, e não de uma origem em produção, que é um sistema vivo onde o titular já foi apagado (passo 1). Numa reconstrução, seria precisa uma lista de supressão aplicada na importação.
4. **«A avaliação dos modelos precisa do histórico completo» vale para o `dw`, não para a `raw`.** O ETL e a análise não leem os incrementos da `raw`; só os testes e os verificadores o fazem (por exemplo, `tests/test_fase3_factos.py`, `src/utils/verificar_fase4.py`, `src/utils/verificar_fase9.py`). A primeira razão também só vale se a medida for aplicada ao sistema académico: um procedimento testado numa base temporária não muda o que os testes reconciliam. Não foi feito por prazo e prioridade.

O RC8 continua **parcial**, agora com uma proposta concreta para produção.

---

## Pré-registo das correções metodológicas da auditoria final (P-04 a P-07)

**Estado:** aprovadas a 2026-12-10 com o plano da auditoria final (`docs/auditoria/2026-12-10-auditoria-final.md`). Este registo é feito **antes** de qualquer reexecução, e a data do commit serve de prova. As regras de leitura abaixo decidem o que se escreve no relatório, seja qual for o resultado. Os números novos substituem os antigos em todos os documentos, e os antigos ficam numa tabela «antes e depois» no Anexo G.

**Ordem de execução.** Primeiro, uma execução só com a correção do Google Trends (P-04), para isolar o seu efeito: nessa execução o P_M0, o P_M2_TALOES e o P_INGENUO_CAT têm de dar resultados iguais aos atuais (mesmas entradas, `random_state=0`). Depois, a execução final com todas as correções (P-04 a P-07). As tabelas são geradas por consulta ao DW, nunca transcritas à mão.

### P-04 — Escala do Google Trends sem informação futura (ADR-0021)

- **Problema (achado ML-02):** cada termo do Google Trends vem normalizado a 100 no máximo de toda a janela de recolha (2015-10 a 2019-12). Em 28 dos 96 termos esse máximo cai em 2019 (24 dos 80 que chegam a 100, mais 4 dos 13 que nunca lá chegam; 3 termos não têm dados), por isso a escala das variáveis do produto calculadas antes de 2019 depende do futuro.
- **Correção:** para cada termo e cada origem `o`, as variáveis usam os valores multiplicados por 100 / (máximo do termo nas semanas já terminadas, `s + 7 ≤ o`). Aplica-se às 6 variáveis `gt_*` do produto (P_M1_GT e P_M3_TALOES_GT). O DW mantém-se como cópia fiel.
- **Fase 6:** o A_GT e o A_MOMENTUM_GT padronizam o sinal por termo com o desvio-padrão das origens anteriores a 2019, por isso uma escala constante por termo não muda nenhuma previsão. Previsão: as previsões de atributo ficam iguais; um teste de integração verifica a invariância.
- **Regra de leitura:** para cada par (P_M1_GT contra P_M0; P_M3_TALOES_GT contra P_M2_TALOES), calcula-se a diferença da média nos cortes oficiais de 2019 em WAPE, Spearman e precisão no top-10 %, com o IC de 95 % por bootstrap por conglomerado da P-06. Diz-se que o Google Trends **ajuda** no produto se o IC excluir 0 a favor do modelo com GT em pelo menos 2 das 3 métricas; caso contrário, escreve-se «sem ganho consistente», como hoje.

**Resultado (2026-12-10):** sem ganho consistente. Na execução só com esta correção, o P_M0, o P_M2_TALOES, o P_INGENUO_CAT e a previsão por atributo ficaram iguais bit a bit; o M1 passou a WAPE 0,460 e o M3 a 0,430. Na execução final, o IC exclui 0 a favor do GT só na WAPE do M1 − M0 (−0,018 [−0,036; −0,002]), 1 de 3 métricas, e em nenhuma do M3 − M2 (`ml.robustez_leitura`; `docs/fase5_analise.md` §7.6).

### P-05 — Codificação dos atributos e limiar P90 fora da amostra (H-02, emenda ao ADR-0010)

- **Problema (ML-10 e dívida H-02):** a codificação de categoria, cor e tecido pela média do alvo usa o alvo de cada produto do treino, e o limiar P90 dos alertas sai das previsões dentro da amostra.
- **Correção:** codificação fora da dobra no treino (K = 5, partição com semente fixa); as linhas de teste usam a média de todo o treino. O limiar P90 sai das previsões fora da dobra do treino.
- **Regra de leitura:** os números novos do M0 e do M2 passam a ser os oficiais. A afirmação principal do relatório («as compras dos clientes fidelizados nos primeiros 14 dias melhoram a deteção») mantém-se se a WAPE média do M2 for menor do que a do M0 em pelo menos 3 dos 4 cortes de 2019 **e** o IC de 95 % da diferença M2 − M0 excluir 0. Se só a primeira condição se cumprir, escreve-se «melhora em média, sem significância»; se nenhuma se cumprir, a afirmação sai do relatório.

**Resultado (2026-12-10):** a afirmação mantém-se. O M2 tem WAPE menor do que o M0 nos 4 cortes de 2019 (0,426 contra 0,490), e o IC da diferença exclui 0 (−0,064 [−0,097; −0,041]). As métricas descem face às de antes (M2: top-10 % 0,530 → 0,506; precisão dos alertas 37,5 % → 33,1 %; antecedência 17 → 14 dias), porque as de antes eram otimistas.

### P-06 — Robustez da deteção: cortes de 2018, referência log-linear e IC

- **Desenho:** uma experiência isolada (`src/analise/experiencia_robustez.py`) avalia os mesmos modelos em 4 cortes de 2018 nunca usados (2018-01-01, 2018-04-01, 2018-07-01 e 2018-10-01), com a variante `retroativo_2018` em `ml.avaliacao_deteccao`, sem mexer nos alertas nem nos dashboards. Acrescenta uma referência log-linear, `log1p(alvo) ~ a + b · log1p(talões D1–14)`, ajustada só no treino de cada corte, fora do catálogo. O IC de 95 % vem de um bootstrap por conglomerado (semana de lançamento, dentro de cada corte), com 2 000 réplicas e semente 0, pelo método dos percentis.
- **Hipóteses:**
  - **H1:** o M2 tem WAPE menor do que o M0 em pelo menos 3 dos 4 cortes de 2018.
  - **H2:** a precisão no top-10 % do M2 é maior do que a da regra sem modelo (talões D1–14, k = 0), em média nos 4 cortes de 2018, com o IC da diferença a excluir 0.
- **Regra de leitura:** cada hipótese é «confirmada», «não confirmada com significância» (diferença no sentido esperado com o IC a incluir 0) ou «refutada». A comparação com a referência log-linear é descritiva: diz-se que o M2 a bate se tiver WAPE menor em pelo menos 3 dos 4 cortes, em 2018 e em 2019 separadamente. Os resultados publicam-se todos.

**Resultado (2026-12-10):** H1 confirmada (em 2018, M2 − M0 na WAPE: −0,075 [−0,102; −0,046], 3 de 4 cortes). **H2 refutada:** em 2018, a regra sem modelo fica à frente do M2 no top-10 % (0,506 contra 0,456; −0,051 [−0,117; +0,022], 0 de 4 cortes). O M2 bate a log-linear em 2018 e em 2019 (3 de 4 cortes em cada; em 2019, com o IC a incluir 0). Detalhe em `docs/fase5_analise.md` §7.6.

### P-07 — Falsos negativos no filtro de vestuário e na correspondência das reviews

- **Problema (MB-11):** títulos como «Dress with Belt», «Boot Cut Jeans», «Paper Bag Waist Shorts» ou «Scarf Neck Blouse» são excluídos por uma palavra de acessório, e «long-sleeve» com hífen não corresponde ao termo «long sleeve».
- **Correção:** exceções às exclusões («with belt», «boot cut», «paper bag», «scarf neck», «o-ring») e hífen entre letras tratado como espaço na correspondência, sem partir «t-shirt»; testes unitários com estes títulos. Reprocessam-se as reviews e corre-se de novo a experiência da Fase 9.
- **Regra de leitura:** contam-se os produtos e as correspondências recuperados (antes e depois). Diz-se que as reviews melhoram a previsão se juntar o sinal ao momentum (`A_MOMENTUM_REV` contra `A_MOMENTUM_AMOSTRA_REV`, na mesma amostra) melhorar o MAE em pelo menos 5 das 9 combinações tipo × horizonte; caso contrário, mantém-se a conclusão da Fase 9 (§10: as reviews não melhoram a previsão). Se a conclusão mudar, o relatório diz que mudou e porquê. A precisão de 96 % da amostra (unidade: produto × termo) mantém-se como medida dos falsos positivos e não é refeita.

**Resultado (2026-12-10):** as correspondências passam de 596 458 para 605 837 (+9 379, +1,6 %) e o facto de 6 402 para 6 433 linhas; os maiores ganhos são *long sleeve* (+1 397), *maxi* (+1 367) e *black* (+1 130), e só o *nylon* perde (−28). Juntas ao momentum, as reviews melhoram o MAE em 0 das 9 combinações, por isso mantém-se a conclusão da Fase 9 (`docs/fase9_reviews.md` §10.1).

---

## Programa de excelência (14 a 20/12/2026)

**Estado:** aprovado pelo grupo a 2026-12-14. Ramo `excelencia` (PR #16), a partir do estado verificado a 11/12/2026 (`9dac192`). O estado de 11/12 fica guardado fora do Git como recurso (PDF, zip, lâminas e plano B). Qualquer item que não feche com os testes a passar até 18/12, às 12h00, é revertido pelo seu commit.

**Porquê.** O relatório declara lacunas e melhorias (cap. 9, Tab. 9.3) que, em parte, só ficaram por fazer por falta de tempo. Duas revisões só de leitura, com verificação cética, separaram três casos: o que é impossível com estes dados ou sem terceiros; o que seria desonesto fazer agora (testar hipóteses novas em cortes já vistos é escolher pelo teste, contra o ADR-0009); e o que é possível. Este programa faz o terceiro grupo.

**O que entra:**
- **Explicação das decisões no relatório:** alternativas e trade-off dos modelos e dos indicadores (ADR-0023, retroativo), modelação dimensional e SCD, justificação das ferramentas e das técnicas das aulas, objetivos → critério → resultado, mapa das ADR, fontes metodológicas, correções factuais e de coerência.
- **Requisitos de produção:** RM9 completo (todos os modelos do corte operacional guardados, com commit, parâmetros e SHA-256); cópias de segurança com teste de restauro (RM8, só a parte das cópias); procedimento de eliminação de um titular testado em base temporária (RC8, que continua parcial: falta a base jurídica); agendamento semanal com aviso de execuções falhadas (RO7); monitorização retrospetiva da deriva, com regra registada antes (RM7).
- **Endurecimento:** manifesto SHA-256 dos scripts SQL verificado por teste (ETL-09 na CI), PostgreSQL fixado na 16.15, papel só de leitura na origem, reprocessamento a partir da `raw` demonstrado.
- **Experiências complementares, pré-registadas antes de correr** (P-08 em diante, secção própria): previsão por atributo no 2.º semestre de 2018, M2 contra a distribuição decidida pela empresa, escala medida na semana de pico, desempenho das consultas, curva de limiares, intervalos de previsão com cobertura, efeito do fim dos lançamentos, análises descritivas do M2, recálculo independente do alvo e do *bootstrap*. Reportam-se à parte e não substituem os resultados principais.
- **Provas do sistema final:** reprodução de raiz num clone limpo com critério de equivalência registado antes; reprodução noutro computador por outra pessoa da equipa, seguindo só o README; proveniência executável dos números-chave do texto (10.ª verificação do relatório).
- **Dashboards e defesa:** dashboard 1 ordenado pelo alerta, blocos «pergunta → ação → limite», capturas legíveis, lâminas, plano B, banco de perguntas e roteiro.

**O que fica de fora, e porquê:** recalibrar o limiar oficial dos alertas e escolher um momentum novo (cortes já vistos); sentimento do texto das reviews e imagens (hipóteses novas depois de um resultado nulo); replicar o protocolo SO-fore (a partição dos autores viola a regra C1, e a comparação seria enganadora); CDC emulado (cerca de 44 h e risco para a cadeia validada); servidor próprio para os metadados do Metabase (no mesmo disco, não separa a falha).

**Como se testa:** cada componente novo tem testes vistos primeiro a falhar e depois a passar; a bateria completa (por omissão, `completo` e `lento`) e os verificadores correm no fim; as tabelas de resultados do DW principal têm de ficar iguais às de 11/12, exceto onde um pré-registo diga o contrário; `python -m src.utils.relatorio verificar` sem falhas.

---

## Decisões da auditoria aprovadas pelo grupo (2026-11-08)

Detalhe das opções na secção 9 de `docs/auditoria/2026-11-08-auditoria-inicial.md`. Cada decisão estrutural aprovada dá origem a um ADR antes de ser implementada (os rascunhos estão em `docs/auditoria/adr-rascunhos/`).

**Atualização de 2026-11-09:** D-10 confirmada; P-01 com MongoDB (ADR-0019); as tarefas passam a ser do grupo, sem responsáveis por membro; as duas tarefas de severidade Alta (C2a-01 e N-01) foram autorizadas e iniciadas.

**Atualização de 2026-11-11:** a D-01b fica fechada como «não fazer». Os ADR-0003, ADR-0014 e ADR-0018 foram aceites, revistos com as decisões já feitas. A retenção da `raw` e os pedidos de eliminação ficam como proposta para produção (P-03, RC8). A D-04 está aplicada à interface (ADR-0017).

| Decisão | Opção aprovada | Próxima ação |
|---|---|---|
| D-01a | Fonte semiestruturada: reviews Amazon_Fashion com MongoDB (P-01) | ADR-0019 aceite e implementado a 2026-11-09 (`docs/fase9_reviews.md`); amostra de correspondências validada a 2026-11-10 (precisão de 96 %) |
| D-01b | Imagens do Visuelle como fonte não estruturada (prioridade 2) | **fechada a 2026-11-11: não fazer** (ADR-0003). O enunciado já está cumprido com fontes de três naturezas, e o tempo que resta vai para o relatório e para a defesa. O `caminho_imagem` fica como metadado |
| D-02 | Velocidade demonstrada em micro-lotes com o ETL existente (data de referência a avançar), sem Kafka | feito a 2026-11-10 (Fase 10, `docs/fase10_microlotes.md`): `src/main_microlotes.py` numa base de demonstração separada; um lote de uma semana demora cerca de 93 s com as tendências (17–28 s de ETL) e 182 s com a deteção (52 s, 13–14 s e 232 s na execução final de 2026-12-10, §4.1); dashboard «Micro-lotes» no Metabase; tabela dos 5 V em `docs/enquadramento_5v.md`; ADR-0005 aceite. Texto no cap. 1 (§1.4) e no cap. 7 (§7.11) |
| D-03 | Manter a deteção por produto e medir a antecedência; avaliar os alertas por z-score | feito a 2026-11-10 (`docs/fase5_analise.md` §7.5): o M2 vale 17 dias de vendas face à regra sem modelo (14 dias depois da H-02, 2026-12-10; em 2018 a regra fica à frente no top-10 %, P-06); os alertas por atributo persistem 3,7 a 4 vezes mais do que a taxa de base. ADR-0010 aceite a 2026-11-10. Texto no cap. 7 (§7.6) |
| D-04 | Renomear para ZAZA só na narrativa e na interface; manter os identificadores técnicos | feito na interface a 2026-11-11: README, Metabase (site, coleção e administrador `admin@zaza.local`), `.env.example` e glossário (`docs/glossario.md`); ADR-0017 aceite. Aplicada também ao relatório (cap. 1, §1.2) |
| D-05 | Manter o Metabase; documentar o pgAdmin desktop para inspeção | feito a 2026-11-10: ADR-0012 aceite e ligação do pgAdmin no README |
| D-06 | PDF e DOCX do relatório fora do Git (releases) | feito a 2026-11-10: os dois ficheiros saíram do índice e estão na release `v0.1-relatorio-provisorio` (PR de higiene); ADR-0014 aceite a 2026-11-11 |
| D-07 | `requirements.lock`, portas fora das dos laboratórios, sem `container_name` | feito a 2026-11-10: `requirements.lock`, validado num venv novo (o `wrapt` passa da pré-versão 2.6.0.dev1 à estável 2.5.2); portas por omissão 15434/15433/13000/17017; contentores `visuelle-<serviço>-1`; ADR-0015 aceite |
| D-08 | Testes unitários com dados sintéticos + CI | feito a 2026-11-10: `tests/unitarios/` (49 testes) e os testes puros que já existiam marcados (101 no total a 2026-11-10, ≈ 8 s); CI no GitHub (`ruff` E4/E7/E9/F + unitários); *hook* de pré-commit do Git (ficheiros > 5 MB, dados brutos, unitários); ADR-0016 aceite |
| D-09 | Acrescentar sMAPE e RMSE | feito a 2026-11-10: nos dois níveis, em Python e na vista (`14_metricas_smape_rmse.sql`), nos cartões do dashboard 4 e na lista do 2; as métricas antigas não mudaram (274 linhas iguais); o sMAPE confirma o MAE e o RMSE só discorda no tecido a 1 semana; ADR-0011 aceite |
| D-10 | **Confirmada a 2026-11-09:** os CSV do Visuelle vieram do formulário oficial do HumaticsLab | feito: secção «Proveniência» de `data/sources/README.md` e cap. 2 (licença e condições de acesso) |
| D-11 | **Revista a 2026-11-09:** ramos por tarefa; PR aberto e integrado sem revisão obrigatória por um segundo revisor, com lista de verificação (testes corridos com resultado, ADR ou diário, verificação de escrita) e a CI da D-08 quando existir; etiquetas `v0.9` (13/12) e `v1.0` (entrega); proteção do `main` contra *force-push* e eliminação só se o administrador do repositório a configurar (`main` sem proteção, verificado a 09/11); sem novos colaboradores | aplicada desde a P-01: os PR #1 a #10 foram integrados assim; na auditoria final, um ramo e um PR por bloco (PR #11 e #12 abertos a 2026-12-10). A etiqueta `v0.9` ainda não foi criada (a única é `v0.1-relatorio-provisorio`) |
| D-12 | Vista agregada loja × semana e grupos por perfil no Metabase | feito a 2026-11-10: `dw.vw_loja_semana` (`15_vista_loja_semana.sql`; 5–7 s por consulta, por isso não materializada); dashboard 7 (RSD7) com 4 cartões; uma coleção por dashboard; um grupo e uma conta de demonstração por perfil, com acesso pela Tabela 4.12 (verificado entrando com cada conta); RO8 implementado; ADR-0020 |
| D-13 | Não replicar o protocolo SO-fore; explicar no cap. 9 porque não é comparável | feito: cap. 9 (§9.7) |
| D-14 | Revista a 2026-11-09: notas por componente, perguntas difíceis e roteiro da demonstração em `docs/apresentacao/`; dois ensaios cronometrados | estudo semanal até 6/12; ensaios de 7 a 18/12 |

## Tarefas que não dependem de decisão (podem começar já)

Responsável de todas: o grupo (decisão de 2026-11-09).

| Tarefa | Porquê | Estado |
|---|---|---|
| Plano de levantamento de requisitos, geral e por processo (C2a-01) | único achado Alto de conteúdo do relatório | feito a 2026-11-09 (cap. 4, secção 4.1; capítulo renumerado) |
| Materiais da defesa por componente: notas, perguntas difíceis, roteiro da demonstração (N-01) | o outro achado Alto: a defesa oral | materiais feitos a 2026-11-09 (`docs/apresentacao/`); falta o estudo e os ensaios |
| Pedir ao docente o modelo do relatório e se espera fontes semi/não estruturadas | pode confirmar o âmbito da P-01 | **feito a 2026-12-11:** relatório em Typst com o modelo do docente (ADR-0022). A 2026-11-10 ainda não estava pronto; a P-01 já cumpre o mínimo do enunciado, que pede uma fonte de natureza distinta |
| Aprovar os ADR sem dependências (0001, 0002, 0004, 0006–0009, 0013) | base da explicação nos capítulos | feito a 2026-11-10: aceites estes 8 e o 0012, em `docs/decisoes/`, com notas da Fase 9 no 0002, 0006, 0012 e 0013 |
| PR de higiene e corrigir o estado «RM1 parcial» (C2c-01) | baratos e sem risco | feito a 2026-11-10: `.gitattributes`, `.gitignore` alargado (A4-02), `.gitkeep` do Google Trends (B-01), enunciado em `docs/enunciado/` (C1-06), relatório provisório numa release (D-06); RM1 implementado nos cap. 2, 3, 4, 8 e 9 |
