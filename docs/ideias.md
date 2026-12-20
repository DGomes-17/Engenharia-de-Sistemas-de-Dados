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

**Emenda de 2026-12-15 (programa de excelência; item C05, parte técnica, e RM9).** O procedimento de eliminação foi implementado e testado em bases temporárias; a janela de retenção (opção B) continua por implementar. O texto acima e a emenda de 2026-12-14 mantêm-se como foram escritos, com estes acréscimos:
- **O que foi feito:** `python -m src.utils.eliminar_titular (--cliente-id N | --user-id X) --base NOME_DW [--origem NOME] [--mongo NOME] [--executar] [--permitir-base-principal]` (emenda de 2026-12-15 ao ADR-0014).
  - Por omissão só simula: conta por tabela, numa transação só de leitura.
  - Recusa executar numa base principal sem `--permitir-base-principal`; com `--executar`, lê primeiro todas as bases indicadas e, se alguma falhar, não altera nada.
  - Depois regista o titular na lista de supressão e apaga, uma transação por base e com o trinco do ETL da fonte:
    - na origem: `compra_cliente` e `cliente`;
    - no DW: quarentena Q03, Q05, Q08 e Q11 a Q13, `raw`, `stg`, `dw.fact_compra` e `raw.reviews_amazon`;
    - no MongoDB.
  - A lista de supressão (`SUPRESSAO_FICHEIRO`, fora do Git) guarda só o tipo, o identificador e a data, e o `importar_origem`, o `importar_reviews` e a extração do ETL aplicam-na: é a lista que o ponto 3 da emenda de 2026-12-14 pedia. Recusa o cliente 0 (o cliente desconhecido, partilhado por muitas linhas).
  - O identificador não fica em `ctl.execucao` nem em `ctl.erro`.
  - O passo 4 (lista dos clientes anómalos no código) continua manual, e o comando avisa. Os agregados do passo 3 são listados para recalcular, mas não são recalculados.
  - Testes: 40 unitários e 5 de integração em bases temporárias, vistos primeiro a falhar. O titular desaparece de todas as camadas e não volta depois de reimportar a origem e recriar o DW, nem depois de reimportar o MongoDB; o `--simular` não muda nada.
  - Não foi aplicado ao sistema académico, porque mudaria os números publicados e as reconciliações dos testes.
  - Um restauro de uma cópia de segurança (ADR-0024) traz o titular de volta: depois de restaurar, corre-se de novo a eliminação para cada entrada da lista.
- **Passo 3, modelos guardados:** os modelos guardados pelo RM9 passaram a ser os 4 HistGradientBoosting e o ingénuo do corte operacional (`src/analise/artefactos.py`, em `modelos/`). Não contêm dados de clientes: só árvores, médias por atributo, o limiar e previsões fora da dobra sem identificação do produto. O registo de versões (`modelos/registo.jsonl`) só tem metadados.
- **Retenção e reprocessamento:** desde o E50, o reprocessamento a partir da `raw` está implementado e testado (`python -m src.utils.verificar_reprocessamento`; emenda de 2026-12-15 ao ADR-0002). Uma janela de retenção deixaria de o permitir nas semanas apagadas: é mais um custo da opção B.

O RC8 continua **parcial**: a base jurídica, os prazos de conservação e a resposta aos titulares são decisões da organização.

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

**Estado a 2026-12-15** (o texto acima fica como foi aprovado; cada item foi revisto por um revisor cético antes de entrar no ramo):
- **Explicação das decisões no relatório (Etapa 1):** feita (commit `9d1bc5b`); o mapa das ADR no cap. 3 (E04) ficou feito a 15/12/2026 (Tabela 3.3, ADR-0001 a ADR-0025).
- **RM9:** feito; o RM9 passa a implementado para os modelos de produto do corte operacional (emenda de 2026-12-15 ao ADR-0010).
- **RM8 (só as cópias):** `src/utils/copias.py` (ADR-0024); fica parcial, sem servidor próprio para os metadados, sem agendamento e sem cifra. A execução real sobre as quatro bases está por fazer.
- **RC8 (eliminação de um titular):** procedimento técnico feito e testado em bases temporárias (emenda à P-03, acima, e ao ADR-0014); fica parcial: faltam a base jurídica, os prazos de conservação e a retenção.
- **RO7:** `src/agendamento.py`, com aviso de falhas passivo (código de saída, `dw.vw_execucoes_falhadas` e cartão no dashboard 6, `--verificar`) e sem notificação ativa; fica parcial (ADR-0025 e a sua emenda).
- **RM7:** `dw.vw_monitorizacao_modelo` e cartão no dashboard 4; a P-08 correu. Fica parcial: faltam as previsões prospetivas imutáveis e uma regra de revisão validada.
- **Endurecimento:**
  - manifesto SHA-256 dos scripts SQL verificado na CI e no *hook*, e PostgreSQL fixado na 16.15 no Compose (E32); os contentores ainda correm com a tag `postgres:16` (o mesmo digest) até ao próximo `up -d`;
  - papel só de leitura na origem (E51): código e testes feitos; a ativação na origem principal (variáveis no `.env` e `configurar_leitura_origem`) está por fazer;
  - reprocessamento a partir da `raw` (E50): feito e demonstrado nas reviews (6 433 linhas); a comparação dos cinco factos com o DW principal correu a 2026-12-19, depois da correção do defeito de integração: 5 398 331 linhas iguais, 0 diferenças (`docs/auditoria/2026-12-19-bateria-final.md`, §7).
- **Experiências pré-registadas,** corridas uma vez e revistas: P-08 («o mecanismo comporta-se como descrito»), P-09 (H3 **refutada**), P-10 (confirmada), P-11 e P-14 a P-18 (descritivas), P-12 (intervalo de 80 % calibrado em 2018 e a cobrir menos do que o nominal em 2019) e P-21 (A igual, B reprodução exata, C estável à semente, D coerente). Resultados em `docs/auditoria/2026-12-14-excelencia/resultados_*.md`. A P-13 foi retirada antes do registo. A 15/12/2026 correram também a P-20 (H1 confirmada; H2 refutada: a carga inicial usa `Index Scan` na chave primária; `resultados_desempenho.md`) e a P-22 («não equivalente»: difere só `ctl.script_sql`, por fins de linha; `docs/auditoria/e2e-2026-12-15/resultados.md`), já publicadas no relatório. A 18/12/2026 correu a P-19 (H1, H2 e H3 confirmadas; `resultados_escala.md`), já publicada no relatório (§1.4, tabela «Caminho de escala», e Anexo H.8). A P-23 está por correr (nota de 19/12/2026: correu nesse dia; ver o estado a 2026-12-19, abaixo).
- **Dashboards (E28, E29):** feitos (49 cartões; `verificar_fase7` 13/13). As capturas novas (E30) foram feitas a 19/12/2026, com os 49 cartões (cap. 7 e Anexo J, o topo de cada dashboard ampliado).
- **Requisitos:** 31 implementados, 4 parciais (RC8, RO7, RM7 e RM8) e 0 não implementados, em 35.

**Estado a 2026-12-19** (fecho; o estado de 15/12, acima, fica como registo):
- **E50 (reprocessamento a partir da `raw`):** a bateria final de 19/12/2026 encontrou um defeito de integração com o RC8. Os dois foram juntos por *cherry-pick* a 15/12; o RC8 passou a lista de supressão como 4.º argumento de `FonteInterna.extrair`, e o extrator da `raw` ficou com 3 argumentos e sem a lista (4 falhas e 3 erros em `tests/test_reprocessamento.py`; o `verificar_reprocessamento` parou com o mesmo erro). Só os testes de integração o mostravam; o teste unitário fixava a assinatura antiga. Corrigido no `fe2534d`: o extrator da `raw` tem o contrato do da origem e aplica a lista aos talões (um titular eliminado não volta num reprocessamento); o teste unitário exige a assinatura de `FonteInterna.extrair`, e um teste de integração novo compara a origem e a `raw` com um cliente na lista. `tests/test_reprocessamento.py`: 21 aprovados. A comparação dos cinco factos com o DW principal (EXCEPT nos dois sentidos) correu a 2026-12-19, às 17:41 UTC, depois de compactado o disco do Docker: 5 398 331 linhas iguais, 0 diferenças, em 6 min 17 s.
- **E37 (recontagem das contagens publicadas):** numa só passagem, com os números da bateria final de 19/12/2026 (`docs/auditoria/2026-12-19-bateria-final.md`) e sem mudar resultados técnicos: 970 testes, 969 aprovados e 1 ignorado (957 na bateria por omissão, 6 `completo` e 7 `lento`; 712 unitários e 249 de integração); 25 ADR; 18 scripts SQL do DW; 7 dashboards e 49 cartões; 35 requisitos, 31 implementados e 4 parciais. Os números de 11/12/2026 (445 testes, 444 aprovados) ficam como registo datado onde aparecem como tal.
- **E53 (passagem final de paginação e acabamento tipográfico do relatório):** faz-se depois do E37, sobre o texto já recontado, antes da compilação do PDF final.
- **P-23 (reprodução noutra máquina, por um membro do grupo, seguindo o README):** correu a 19/12/2026, das 11:30 às 13:55 UTC, no commit `e23624a`. Leitura **«reproduzida com desvios»**: critério cumprido nas quatro partes, com desvios ao README dos tipos 1, 2 e 4 e desvios ao pré-registo declarados (prazo, commit, material além do registado e formulário sem a secção D e com a declaração E registada pelo grupo depois da entrega). Ver o resultado no fim do registo da P-23 e `docs/auditoria/reproducao-membro-2026-12-16/resultados.md`.

---

## Pré-registo do programa de excelência (P-08 a P-23)

**Estado:** registo de 2026-12-14, feito **antes** de qualquer execução das experiências e verificações abaixo; a data do commit serve de prova. O código de alguns componentes (a vista da P-08, a parametrização da P-09) foi escrito em paralelo, em ramos próprios, e só testado com dados sintéticos ou com os valores por omissão; nenhum resultado com os dados reais foi calculado antes deste commit, e esse código só entra no ramo principal depois dele. As regras de leitura decidem o que se escreve, seja qual for o resultado, e publicam-se todos os resultados, incluindo os desfavoráveis e os passos falhados. Cada registo diz o que o grupo já tinha visto antes de o escrever, e nenhum resultado se descreve como validação independente. Estes registos não mudam os resultados nem as regras de leitura das P-04 a P-07: reportam-se à parte. As saídas vão para CSV (Anexo G ou `docs/auditoria/`), e não para tabelas novas do DW; a P-08 acrescenta uma vista, e a P-19 e a P-22 usam bases temporárias, apagadas no fim.

### P-08 — Monitorização retrospetiva da deriva dos modelos por atributo (RM7; C01)

**Estado:** registado a 2026-12-14, **antes** de se calcular qualquer janela. A data do commit serve de prova. A regra e os limiares abaixo decidem o que se escreve, seja qual for o resultado.

- **Problema:** o RM7 («monitorizar o desempenho dos modelos ao longo do tempo») está como «não implementado (proposta para produção)» (`docs/relatorio/capitulos/cap4.typ:254`), e o cap. 9 admite que, numa rutura, «os modelos erram, e não há monitorização que o assinale» (`cap9.typ:66`). As previsões por atributo e os valores observados já estão em `dw.fact_previsao`, mas nada os acompanha ao longo do tempo.
- **Objetivo:** mostrar o mecanismo de uma monitorização com regra fixa, em modo **retrospetivo**, sobre as previsões guardadas. Não é monitorização prospetiva: o nível atributo só guarda previsões com o alvo já observado (`src/analise/previsao.py:82-85`), e o *upsert* reescreve uma previsão que mude (`src/main_analise.py:105-110`).

**O que já se sabe e o que é novo.**
- **Já conhecido e publicado:** o MAE agregado de cada modelo e do sazonal ingénuo nas mesmas linhas, por tipo × horizonte × período, em `ml.comparacao_atributo` (execução 127; Anexo G, G.2). Em 2019, 13 das 54 séries batem o A_B0_PURO com o IC de 95 % do ganho acima de 0 (lista no grupo A, abaixo). No período de 2019-12-23 a 2020-02, o momentum foi pior do que o sazonal ingénuo a 1 e a 4 semanas nos três tipos (`cap9.typ:45`; `src/metabase/dashboards.py:103`).
- **As origens de 2019 não são validação independente:** serviram para escolher os sinais, a referência e os modelos (`cap9.typ:41`). A taxa de alertas em 2019 é, por isso, otimista.
- **Já visto em parte:** o dashboard 3 mostra, semana a semana, o observado, o previsto e o sazonal ingénuo de um atributo de cada vez (`database/queries/03_previsoes_vs_observado.sql:11-21`); algumas séries individuais foram vistas nas demonstrações.
- **Novo:** o MAE por janela de 4 origens e a contagem de janelas assinaladas. Nunca foram calculados.
- **Nada disto é independente:** as linhas são as da avaliação publicada, e o único período posterior à análise exploratória tem resultado agregado conhecido.
- **Fora do alcance:** a rutura de março de 2020 (`cap9.typ:66`). As previsões guardadas acabam com as semanas-alvo de fevereiro de 2020 (fim do período de análise, `src/analise/variaveis.py:28`), e março de 2020 só foi visto numa base temporária, no teste do indicador de anomalia (`cap9.typ:28`). Esta monitorização não diz se esse caso seria assinalado.

**Desenho.**
- **Dados** (verificados por SELECT a 2026-12-14): `dw.fact_previsao` no nível atributo (`dim_modelo.nivel` em categoria, cor e tecido; `database/dw/08_factos_analiticos.sql:59-78`). São 47 446 linhas, todas com `valor_real` e todas da execução 11, na escala log(intensidade + 0,05).
  - 7 modelos: A_B0_PURO (a referência), A_B0_CONST, A_ETS, A_GT, A_MOMENTUM, A_MOMENTUM_ACEL e A_MOMENTUM_GT (`src/analise/catalogo_modelos.py:27-35`). Monitorizam-se os 6 que não são a referência: 6 × 3 tipos × 3 horizontes = **54 séries**.
  - Origens semanais (segundas-feiras) desde 2019-01-07, sem falhas: 58 a 1 semana (até 2020-02-10), 55 a 4 semanas (até 2020-01-20) e 51 a 8 semanas (até 2019-12-23). O A_GT e o A_MOMENTUM_GT vão só até 2019-12-23, em todos os horizontes.
  - A semana-alvo começa em origem + 7·h dias e dura 7 dias (`previsao.py:83`; verificado: `data_alvo_inicio − data_origem` = 7, 28 e 56 dias; `data_alvo_fim − data_alvo_inicio` = 6 dias).
  - Todas as linhas dos 6 modelos têm a linha do A_B0_PURO com o mesmo atributo, origem e semana-alvo (0 em falta).
  - Ficam de fora o nível produto (não há coortes depois de 2019; `src/analise/deteccao_precoce.py:15-18`) e as experiências que não escrevem em `dw.fact_previsao` (reviews e 2.º semestre de 2018).
- **Regra (fixa, sem parâmetros livres):**
  1. **Linha emparelhada:** para cada linha de um modelo, o erro |`valor_previsto` − `valor_real`| e o erro do A_B0_PURO na mesma linha (atributo, origem, semana-alvo), com a junção de `03_previsoes_vs_observado.sql:32-38`.
  2. **Janela:** em cada série, as origens do modelo por ordem de data; a janela que termina na origem o_k junta as 4 origens consecutivas o_{k−3}, …, o_k. Só contam janelas com 4 origens: as 3 primeiras origens de cada série não fecham janela.
  3. **MAE da janela:** soma dos erros de todas as linhas das 4 origens (todos os valores do tipo com previsão), a dividir pelo número dessas linhas. Calcula-se para o modelo e para o A_B0_PURO nas mesmas linhas. Não é a média dos MAE por origem.
  4. **Deriva assinalada** quando MAE do modelo ≥ MAE do A_B0_PURO na janela, em precisão dupla, sem arredondar e sem margem. Publica-se também o ganho, 1 − MAE do modelo / MAE do A_B0_PURO, como em `src/analise/avaliacao.py:72`.
  5. **Data em que o alerta podia ser dado:** `data_alvo_fim` da última origem + 1 dia, isto é, o_k + 7·h + 7 dias.
  6. **Período da janela**, com a fronteira da avaliação publicada (origem ≤ 2019-12-16 é «2019»; `database/dw/10_vistas.sql:52`, `previsao.py:45, :176`): «2019» se as 4 origens são de 2019; «2019-12-23_a_2020-02» se as 4 são posteriores; «transição» se misturam os dois. As janelas de transição publicam-se, mas não entram nas leituras.
  7. **Ação associada ao alerta:** «rever o modelo ou voltar à referência». Não é retreino, porque o retreino já é periódico: as regressões são reajustadas no início de cada mês e o ETS em cada origem (`previsao.py:19-20`).
  - **Sem variantes:** não se correm outras janelas, margens nem métricas. Uma variante seria um registo novo, rotulado como exploratório.
- **Número de janelas** (decorre do desenho e das origens verificadas): **2 724**, das quais 2 538 de 2019 (54 séries × 47), 102 de transição e 84 do período seguinte. As 84 são do A_B0_CONST, do A_ETS, do A_MOMENTUM e do A_MOMENTUM_ACEL: 5 por série a 1 semana, 2 a 4 semanas e 0 a 8 semanas. Os modelos com GT não têm nenhuma.
- **Grupos**, fixados agora a partir de `ml.comparacao_atributo` (execução 127, período 2019). A lista abaixo é a que vale, mesmo que uma execução posterior mude essa tabela:
  - **Grupo A** (13 séries: o modelo bate o sazonal ingénuo em 2019 com o IC de 95 % do ganho acima de 0): A_MOMENTUM, A_MOMENTUM_ACEL e A_MOMENTUM_GT na categoria a 1, 4 e 8 semanas (na de 8 semanas, o limite inferior do A_MOMENTUM_GT é 0,0001); os mesmos 3 na cor a 1 semana; o A_MOMENTUM_ACEL no tecido a 1 semana. São 611 janelas em 2019 (13 × 47) e **29 no período seguinte** (categoria a 1 semana: 2 × 5; categoria a 4 semanas: 2 × 2; cor a 1 semana: 2 × 5; tecido a 1 semana: 1 × 5).
  - **Grupo B** (as outras 41 séries): 1 927 janelas em 2019 e 55 no período seguinte. Nestas séries, o modelo já não batia a referência no agregado de 2019. Um alerta quer dizer «o modelo não bate a referência», não «deriva».

**Hipóteses.** Seja *a* a fração de janelas assinaladas do grupo A em 2019 (611 janelas) e *s* a mesma fração no período seguinte (29 janelas).
- **H1 (poucos alertas onde o modelo é melhor):** *a* ≤ 0,25.
- **H2 (alertas no período desfavorável):** *s* ≥ 0,50. Esta hipótese decorre do resultado agregado já conhecido (`cap9.typ:45`). Confirmá-la mostra o mecanismo, **não valida a regra**.

**Regra de leitura.**
- *a* ≤ 0,25 **e** *s* ≥ 0,50: «o mecanismo comporta-se como descrito». Escreve-se, na mesma frase, que não é validação: o resultado agregado do período seguinte já era conhecido, e são 29 janelas sobrepostas.
- *a* > 0,25 (H1 refutada): «regra ruidosa com janelas de 4 origens». Assinala mais de 1 janela em cada 4 num período em que estes modelos batem a referência no agregado, e em produção daria alarmes a mais. Fica como limitação e proposta para produção; a janela não se muda aqui.
- *s* < 0,50 (H2 refutada): «regra pouco sensível». No período em que o agregado já era desfavorável, menos de metade das janelas fica assinalada. Escreve-se assim.
- Se H1 e H2 forem ambas refutadas, escrevem-se as duas leituras.
- **Grupo B:** só descritivo (frações em 2019 e no período seguinte), com a frase de que estes alertas não são deriva.
- **Sem testes de significância nem IC:** janelas consecutivas partilham 3 das 4 origens, e o período seguinte tem 29 janelas do grupo A.
- Os resultados principais (P-04 a P-07) e as métricas publicadas não mudam: a vista só lê `dw.fact_previsao`. Não se testam causas da degradação de 2020 (a P-13, que o faria, foi retirada antes do registo; ver abaixo).

**Implementação e verificação.**
- Uma vista `dw.vw_monitorizacao_modelo`, num script SQL novo em `database/dw/` aplicado por `criar_dw --atualizar`. O C01 propõe `18_monitorizacao_modelos.sql`; o número final depende dos outros scripts do programa. Usa somas por origem e funções de janela (`ROWS BETWEEN 3 PRECEDING AND CURRENT ROW`). Não cria tabela nem reexecuta a análise.
- Colunas: tipo, modelo, horizonte, origem inicial e final, data do alerta, origens, linhas, MAE do modelo, MAE do A_B0_PURO, ganho, deriva, período da janela e `execucao_id` (a das linhas da janela, para a rastreabilidade do Anexo G).
- Teste de integração, visto primeiro a falhar e depois a passar:
  - a vista é igual a um recálculo em pandas a partir de `dw.fact_previsao` (diferença ≤ 1e-9);
  - as contagens são 2 538, 102 e 84;
  - as somas por origem, juntas por período, reproduzem o `mae` e o `mae_b0_puro` de `ml.comparacao_atributo` (≤ 1e-9).
- Atualizar o conjunto fechado de objetos do esquema `dw` (`tests/test_fase2_dw.py:136-142`). Um cartão no dashboard 4 mostra a vista, para os perfis da análise. Só mostra o que a vista calcula e não muda a regra nem as leituras. Com o cartão de execuções falhadas do RO7, os cartões passam de 47 a 49.

**O que se publica, seja qual for o resultado.**
- `docs/relatorio/anexos/repositorio/G_monitorizacao_janelas.csv`: as 2 724 janelas, com precisão total.
- `G_monitorizacao_resumo.csv`: janelas e janelas assinaladas por grupo × período (2019, transição, período seguinte) × tipo × modelo × horizonte, e uma linha por grupo e período com as frações *a* e *s*.
- Para cada série do grupo A com janelas depois de 2019-12-16, a data do primeiro alerta (contando as de transição), só como descrição, nunca como «deteção».
- Uma tabela curta no Anexo G, exportada por `gerar_anexo_g.py` e nunca escrita à mão, e um parágrafo no cap. 9 com a leitura obtida.
- O RM7 passa a «parcial»: a monitorização retrospetiva fica feita; faltam as previsões prospetivas imutáveis e uma regra de revisão validada. Mudam as contagens de inventário (scripts, vistas, testes e requisitos: só por este item, 30/2/3 → 30/3/2; os outros itens do programa mudam outros requisitos), não os resultados.

**Nota de implementação (2026-12-15).** A vista ficou em `database/dw/18_operacao_monitorizacao_e_lojas.sql` (ADR-0025). Colunas: `origem_inicial`, `origem_final`, `data_alerta`, `n_origens`, `n`, `mae`, `mae_b0_puro`, `ganho_vs_b0_puro`, `deriva`, `periodo`, `execucao_id` (NULL se a janela juntar execuções diferentes). O teste com dados sintéticos está em `tests/test_operacao_monitorizacao.py`. A regra e as leituras não mudam.

### P-09 — Previsão por atributo no 2.º semestre de 2018, avaliação retroativa (E24; emenda ao ADR-0011)

**Estado:** registo de 2026-12-14, no programa de excelência aprovado a 2026-12-14. Feito **antes** de correr; a data do commit serve de prova. A parametrização do código foi escrita em paralelo, com o valor por omissão igual ao atual, e nenhum resultado de 2018 foi calculado. Publica-se seja qual for o resultado. Os resultados da Fase 6 (`ml.comparacao_atributo`, `dw.fact_previsao`) e as P-04 a P-07 não mudam.

- **Problema:** o ganho do momentum a 1 semana só está medido nas origens de 2019, que orientaram a escolha dos sinais e dos modelos (`docs/fase6_previsao.md:213`), e nas 8 origens de 2019-12-23 a 2020-02, onde é negativo nos três tipos (`fase6_previsao.md:194-207`). Falta um período cujos erros de previsão nunca tenham sido vistos.
- **O que já se sabe e o que é novo:**
  - Nunca houve previsões por atributo com origem em 2018. O teste começa em 2019-01-07 no código (`src/analise/previsao.py:44`, `:101`) e na análise exploratória (`notebooks/analise_exploratoria/teste2b_momentum_categoria.py:116`; `previsao_semanal.py:59`, também usado pelos testes 3b e 4). O nível atributo de `dw.fact_previsao` tem origens de 2019-01-07 a 2020-02-10 (consulta de 2026-12-14). Os sinais foram escolhidos pelos resultados de 2019. **O erro de previsão no 2.º semestre de 2018 é novo.**
  - O período **não é virgem**:
    1. é treino e padronização das previsões de 2019 (`previsao.py:91-94`, `:105`; `teste2b_momentum_categoria.py:110`, `:120`);
    2. as suas intensidades são o sazonal ingénuo dos alvos de 2019 (`previsao.py:88`), e o viés do B0 em 2019 (+0,13 / +0,05 / +0,08) já mostrou que 2019 ficou abaixo de 2018 (`fase6_previsao.md:126`);
    3. entrou nas regressões explicativas do Google Trends com todas as semanas (testes 1 e 4: `teste1_gtrends_normalizado.py:52-59`, `teste4_robustez.py:50-64`), que não avaliaram o momentum nem previsões;
    4. entra na persistência dos alertas por atributo, com semanas desde junho de 2018 (`docs/fase5_analise.md:270`), e as séries por atributo aparecem nos dashboards;
    5. ao nível do produto, os cortes de 2018-07-01 e 2018-10-01 já foram usados na P-06, com os mesmos talões.
  - Escreve-se, por isso, «período nunca usado como teste nem na escolha dos sinais», com estas ressalvas, e **nunca** «validação independente». É uma avaliação retroativa de um desenho escolhido com um período posterior.
- **Desenho:**
  - Em `previsao.py`, o início do teste passa a parâmetro (`inicio_teste`, por omissão 2019-01-07). Entra na seleção dos termos (`:72-73`), na padronização (`:91`), nas origens de teste (`:101`, `:150`, `:168`) e no rótulo do período (`:176`). Nada mais muda: as origens continuam a começar em 2017-12-04 (`:43`, `:82`), e o reajuste mensal e a regra do treino ficam iguais (`:103-105`).
  - **Antes de correr:**
    1. Teste de regressão: com o valor por omissão, as 47 446 previsões ficam iguais às de `dw.fact_previsao`. São iguais bit a bit no B0 e nas regressões; o `A_ETS` compara-se na máquina que gerou o DW, porque o statsmodels difere na 3.ª casa decimal entre Linux e Windows (`fase6_previsao.md:259`). O `verificar_fase6` dá 13/13.
    2. Teste anti-fuga: com `inicio_teste = 2018-07-02`, alterar a intensidade, o momentum, a aceleração e o GT de todas as semanas a partir de 2018-07-02 não muda os termos selecionados nem os desvios-padrão da padronização (como `tests/test_fase6_previsao.py:82-90`).
  - **Experiência isolada:** `prever(tendencia, com_ets=False, inicio_teste=2018-07-02)` sobre a leitura de `dw.fact_tendencia_atributo` da etapa `previsao` (`src/main_analise.py:228-236`). O ETS fica de fora: exige ≥ 104 semanas contíguas (`previsao.py:46`, `:139`), e as séries começam em 2016-12-05, por isso só existiria nas últimas 5 origens.
  - **Período:** origens de 2018-07-02 a 2018-12-31, ou seja, 27 segundas-feiras, todas anteriores à 1.ª origem de 2019. O rótulo é `2018-07-02_a_2018-12-31`. Esta execução também produz origens a partir de 2019-01-07, com seleção e padronização diferentes das oficiais: essas previsões descartam-se antes de qualquer métrica e não se gravam.
  - **Termos:** a regra de sempre (cobertura > 50 % e GT disponível), com as semanas anteriores a 2018-07-02. Estimativa por consulta: 22 categorias, 10 cores e 24 tecidos (entram *heavy jeans* e *marocain*, sai *plisse*; com o corte de 2019, a mesma consulta dá 23 tecidos, porque o *plisse* passa a regra mas não tem nenhuma linha em `dw.fact_previsao`, que tem 22). A 1 semana, são cerca de 500, 250 e 460 linhas, metade das de 2019.
  - **Treino mais curto do que em 2019:** o momentum só existe desde a semana de 2017-12-11, por isso o 1.º reajuste (julho de 2018) treina com cerca de 7 meses de origens, e a padronização usa cerca de 28 valores por termo.
  - **Métricas:** uma única chamada a `avaliacao.metricas` (`src/analise/avaliacao.py:46-79`) com as previsões do período (6 modelos × 3 tipos × 3 horizontes). Saem o MAE, o ganho face ao B0 puro com IC de 95 % (bootstrap em blocos de 28 dias de origens, 400 réplicas, semente 7; `:26`, `:56-74`), o ganho face ao B0 com constante, o MASE, a WAPE, o viés, o sMAPE e o RMSE. Não se repete com outra semente. Com 27 origens há só 7 blocos, por isso o IC é aproximado.
  - **Saída:** `docs/relatorio/anexos/repositorio/G_previsao_atributo_2018s2.csv`, gerado pelo script. Nada se escreve no DW.
- **Hipótese H3:** no 2.º semestre de 2018, a 1 semana, o `A_MOMENTUM` tem ganho de MAE face ao `A_B0_PURO`, nas mesmas linhas, com o IC de 95 % a excluir 0 em pelo menos 2 dos 3 tipos. Com as origens de 2019, o mesmo critério dá 2 de 3 (categoria e cor; no tecido, o IC toca no 0).
- **Regra de leitura:** cada tipo fica numa de três classes:
  - «a favor com significância»: ganho > 0 e `ic95_inf` > 0;
  - «a favor sem significância»: ganho > 0 e `ic95_inf` ≤ 0;
  - «contra»: ganho ≤ 0.

  A H3 tem três leituras possíveis:
  - **Confirmada:** pelo menos 2 tipos a favor com significância. Escreve-se que o ganho do momentum a 1 semana se repete num período anterior nunca usado como teste, e que continua a faltar uma validação num período futuro independente.
  - **Não confirmada com significância:** não é confirmada, mas há pelo menos 2 tipos com ganho > 0. Escreve-se «no sentido esperado, sem significância».
  - **Refutada:** há menos de 2 tipos com ganho > 0. Escreve-se que o ganho de 2019 não se repete, e que fica demonstrado só nas origens que orientaram o desenho.

  Há ainda um qualificador fixo e três resultados descritivos:
  - **Qualificador:** em cada tipo a favor, se o ganho face ao `A_B0_CONST` for ≤ 0, acrescenta-se que parte do ganho pode vir de uma mudança de nível entre 2017 e 2018, que uma constante também capta. O viés do B0 no período publica-se ao lado. Ressalva: entre 2017 e 2018 pode ter havido crescimento, e o sazonal ingénuo compara com 2017.
  - **Descritivo, sem leitura:** os horizontes de 4 e 8 semanas (parte dos alvos cai em janeiro e fevereiro de 2019, que já foram alvos na avaliação de 2019), os outros modelos e as outras métricas.
- **Publica-se:**
  - o CSV no Anexo G;
  - o resultado e a regra no cap. 7 (7.3), no S3 do cap. 1 (`cap1.typ:195`), no cap. 9 e nas lâminas;
  - uma emenda ao ADR-0011.

  A conclusão da Fase 6 só muda nas frases acima.

### P-10 — M2 contra a decisão revelada da empresa: ordenar pelo stock até D+14 (E25; emenda ao ADR-0010)

**Estado:** registo de 2026-12-14, no programa de excelência. Feito **antes** de escrever o script e de correr; a data do commit serve de prova. Publica-se seja qual for o resultado. A P-06, `ml.robustez_deteccao` (28 linhas), `ml.robustez_leitura` e os testes existentes ficam como estão.

- **Problema:** o M0 já usa a distribuição que a empresa decidiu até D+14 (`stock_inicial` e `lojas_abastecidas`: `src/analise/variaveis.py:96-100`; `src/analise/deteccao_precoce.py:40`). Mas nunca se mediu quanto ordena, sozinha, essa decisão. Sem isso, não se sabe se o M2 acrescenta valor ao que a empresa já mostrou saber quando distribuiu o produto.
- **Referência nova, `R_EMPRESA_D14` («decisão revelada»):** ordena os produtos de teste pelo `stock_inicial` de `ml.variaveis_produto_d14`, ou seja, as unidades repostas nas semanas terminadas até à origem D+14.
  - Como a `R_REGRA_D14`, não está nas unidades do alvo: só tem Spearman e precisão no top-10 %.
  - **Ressalvas:** o stock até D+14 inclui reposições das duas primeiras semanas, que já podem reagir às vendas. E o alvo inclui vendas permitidas por reposições feitas depois do D+14 (E11). As duas coisas tornam a referência mais forte do que uma decisão tomada só no lançamento.
- **O que já se sabe e o que é novo:**
  - **Os cortes não são novos.** Os de 2019 orientaram o desenho; os de 2018 foram usados na P-06, com resultados publicados para o M0, o M2 e a regra (`docs/fase5_analise.md:291-326`).
  - **Valores já conhecidos.** O M0, que inclui o stock, tem precisão no top-10 % de 0,386 em 2019 e 0,304 em 2018, e Spearman de 0,552 e 0,541. O M2 tem 0,506 e 0,456 no top-10 %, e 0,649 e 0,678 no Spearman. Por isso, **o resultado é provável**: espera-se que o M2 bata a referência.
  - **O que é novo:** só a ordenação pelo stock. Nunca foi calculada, nem na análise exploratória (`teste2a_produto_vendas_iniciais.py:110` usa o stock só como variável de um modelo), nem nas auditorias, nem nos documentos até esta data. O E11 (de que este item depende) admite uma correlação descritiva opcional; se for calculada antes de correr, declara-se no resultado.
- **Desenho:**
  - **Script novo só de leitura** (`src/analise/` ou `docs/auditoria/`; fora de `database/`). Reutiliza `ler_variaveis`, `previsoes` e `intervalos` de `src/analise/experiencia_robustez.py` (`:262-267`, `:77-98`, `:166-190`). A `intervalos` ganha dois parâmetros com o valor atual por omissão:
    - `comparacoes` (por omissão `COMPARACOES`, `:47`);
    - o conjunto dos modelos só de ordenação (por omissão `{R_REGRA_D14}`, `:50`), para não calcular uma WAPE do stock contra o alvo (`:149`, `:178`).
  - **Previsões:** em cada período (2018: `CORTES_2018`, `:41`; 2019: `CORTES_AVALIACAO`, `deteccao_precoce.py:37`), acrescenta-se uma linha `R_EMPRESA_D14` por produto de teste com alvo, com `valor_previsto = stock_inicial`. O `stock_inicial` nunca é nulo (`variaveis.py:118-119`).
  - **Comparações:** (`P_M2_TALOES`, `R_EMPRESA_D14`) decide; (`P_M0`, `R_EMPRESA_D14`) é descritiva. Métricas: Spearman e precisão no top-10 %.
  - **IC de 95 %, igual ao da P-06:** bootstrap por conglomerado (semana de lançamento dentro do corte), com o mesmo sorteio para todos os modelos, 2 000 réplicas, semente 0 e método dos percentis (`:51`, `:154-163`). O sorteio depende só do número de semanas de lançamento de cada corte (`:160`). Como a referência tem valor para todos os produtos, os cortes e os conglomerados são os da P-06, e o sorteio também.
  - **Antes de ler o resultado:**
    1. Um teste confirma que, com as comparações alargadas, as 28 linhas de `ml.robustez_deteccao` recalculadas ficam iguais (diferença 0).
    2. As métricas recalculadas de 2019 dos modelos do catálogo têm de ser iguais às da variante oficial de `ml.avaliacao_deteccao` (`diferencas_da_oficial`, `:270-283`). Se não forem, o script para.
  - **Empates:** em cada corte, o P90 do stock marca 34 a 54 produtos, cerca de 10 % (consulta de 2026-12-14, só ao stock). Os empates não distorcem o top-10 %.
  - **Saída:** `docs/relatorio/anexos/repositorio/G_referencia_empresa_d14.csv`, gerado pelo script: as métricas por corte da referência e as diferenças com IC. Nada se escreve no DW.
- **Hipótese:** o M2 tem maior precisão no top-10 % e maior Spearman do que a `R_EMPRESA_D14`, com o IC da diferença (média dos cortes) a excluir 0, em 2018 e em 2019.
- **Regra de leitura:** a da P-06 (`experiencia_robustez.py:214-221`), sem condição de cortes. Cada uma das 4 células (período × métrica) é:
  - «confirmada»: diferença > 0 e IC a excluir 0;
  - «não confirmada com significância»: diferença > 0 e IC a incluir 0;
  - «refutada»: diferença ≤ 0.

  A hipótese lê-se assim:
  - **Confirmada** se as 4 células forem confirmadas. Escreve-se que o M2 ordena melhor do que a decisão revelada da empresa, nos dois anos e nas duas métricas.
  - **Caso contrário,** o texto diz, célula a célula, onde o M2 não se distingue da decisão revelada e onde fica atrás. Uma célula refutada entra no cap. 9 como limitação.
  - O número de cortes em que o M2 é melhor publica-se ao lado, como na P-06, só como descrição. A comparação M0 − referência também é descritiva.
- **Publica-se:** o CSV no Anexo G e o resultado, seja qual for, com o nome «decisão revelada», na 7.7 (`cap7.typ:517`), na Tab. 2.5 (`cap2.typ:230`) e no cap. 9.

**Regras comuns às P-11, P-12 e P-14 a P-18 (E33, E34 e E52).** Cada registo entra em `docs/ideias.md` num commit anterior ao primeiro commit do código que o executa, e a data do commit serve de prova. As experiências são scripts só de leitura: leem o DW com SELECT, gravam CSV e não escrevem no DW principal nem na base de demonstração (sem scripts SQL novos e sem tabelas `ml` novas). Os resultados publicam-se seja qual for o sentido e reportam-se em subsecções à parte: não substituem os resultados principais, e nenhuma leitura das P-04 a P-07 muda. Antes e depois de cada execução regista-se um resumo MD5 (por SELECT) de `dw.fact_previsao`, `dw.fact_tendencia_atributo`, `ml.avaliacao_deteccao`, `ml.antecedencia_deteccao`, `ml.persistencia_alertas`, `ml.comparacao_atributo`, `ml.robustez_deteccao` e `ml.robustez_leitura`; os dois resumos têm de coincidir. Cada componente novo tem testes unitários vistos primeiro a falhar; as contagens de testes recontam-se uma só vez, no fecho (E37).

### P-11 — Curva de limiares dos alertas: P90 no produto e |z| ≥ 3 no atributo (descritiva; E33)

- **Objetivo:** os dois limiares operacionais são convenções sem curva medida (`src/analise/deteccao_precoce.py:45`, `PERCENTIL_ALERTA = 0.9`; `src/analise/indicadores.py:30`, `LIMIAR_Z = 3.0`). A análise mostra o que se ganha e o que se perde em precisão e cobertura ao mudar o limiar. Não diz qual é o «melhor» limiar: sem uma função de custo dos alertas, nenhuma curva escolhe um. **Os limiares oficiais ficam como estão, seja qual for o resultado (ADR-0009).**
- **O que já se conhece e o que é novo:** no P90, nos 4 cortes de 2019, o M2 tem 387 alertas, 128 verdadeiros positivos, precisão de 33,1 % e cobertura de 67,4 % (128 de 190; `ml.antecedencia_deteccao`), e marca entre 11,5 % e 30 % dos produtos de cada corte. Com |z| ≥ 3 há 77 subidas e 115 quedas, com *lift* de 3,7 e 4,0 (`ml.persistencia_alertas`). As taxas de base publicadas já permitiram a uma revisão estimar a cobertura semanal implícita em |z| = 3 (cerca de 6 % nas subidas e 10 % nas quedas). São novos os valores nos outros limiares e a comparação com os quase-alertas. Os dados são os mesmos já usados (cortes de 2019; semanas com *z* de 2018-06-04 a 2020-02-17): a curva descreve dados vistos e não é uma validação.
- **Dados (só leitura, sem retreino):**
  - produto: `dw.fact_previsao` no nível produto, nos 4 cortes de 2019, para os 5 modelos do catálogo (`P_INGENUO_CAT`, `P_M0`, `P_M1_GT`, `P_M2_TALOES`, `P_M3_TALOES_GT`), com `valor_previsto`, `valor_real`, `percentil_previsto` e `classe_alerta` (`database/dw/08_factos_analiticos.sql:59-79`). Entram só os produtos com `valor_real` (1 885 de 1 887; o corte de 2019-10-01 tem 2 sem alvo);
  - atributo: `dw.fact_tendencia_atributo` (`zscore_anomalia`, `crescimento_homologo`; `08_factos_analiticos.sql:16-35`) e `dw.dim_atributo.tipo`: 3 775 semanas com *z*, em 57 atributos.
- **Desenho, produto:**
  - limiar P ∈ {0,80; 0,81; …; 0,95} (16 valores); alerta(P) = `percentil_previsto` ≥ P;
  - o alvo fica fixo: o top-10 % real de cada corte (`valor_real` ≥ quantil 0,9 do corte, como em `src/analise/avaliacao_alertas.py:88`). Só varia o limiar do alerta;
  - por modelo e P, com os 4 cortes juntos: alertas, verdadeiros positivos, precisão (Σ verdadeiros ÷ Σ alertas), cobertura (Σ verdadeiros ÷ Σ top-10 %) e percentagem de produtos marcados, com o mínimo e o máximo por corte;
  - o percentil vem de `searchsorted` com `side="right"` sobre as previsões fora da dobra do treino (`deteccao_precoce.py:151-153`), e a classe oficial vem de previsão ≥ `np.quantile(referência, 0.9)`, com interpolação linear (`:169-171`). As duas regras podem divergir junto ao limiar. Por isso, a curva usa só o percentil, e uma linha à parte, «P90 oficial», usa `classe_alerta`. Reporta-se, por modelo e corte, o número de produtos em que (`percentil_previsto` ≥ 0,90) e (`classe_alerta` = `aceleracao_forte`) diferem.
- **Desenho, atributo:**
  - limiar L ∈ {2,00; 2,25; 2,50; 2,75; 3,00; 3,25; 3,50}. Alerta(L): subida se *z* ≥ L, queda se *z* ≤ −L e normal se |*z*| < L. É a regra de `indicadores.py:102-103` com L no lugar de 3;
  - persistência, taxa de base e *lift* com as funções publicadas, sem alterações: `persistencia_por_semana` e `resumo_persistencia` (`avaliacao_alertas.py:130-164`), com a coluna `alerta` recalculada; 4 semanas e limiar de persistência 1,0 (`:34`). Por tipo e no total, e por sentido: alertas, avaliáveis, persistentes, taxa, taxa de base (semanas com |*z*| < L) e *lift*;
  - quase-alertas: as semanas com 2 ≤ |*z*| < 3 (sentido dado pelo sinal de *z*), comparadas com as semanas com |*z*| < 2. As semanas com |*z*| ≥ 3 ficam fora desta comparação. Usam-se as mesmas funções;
  - cobertura semanal, mostrada só dentro da curva: alertas persistentes num sentido ÷ semanas avaliáveis (com *z* e *z* futuro) seguidas de um desvio ≥ 1 MAD nesse sentido. O texto explica que o gatilho é um desvio ≥ L MAD numa semana e o alvo é um desvio ≥ 1 MAD na média das 4 semanas seguintes, por isso a cobertura sai baixa por desenho;
  - sem antecedência no atributo: o *z* é contemporâneo, e uma semana com alerta já está dentro do desvio, por isso a antecedência seria ≤ 0 por construção. O atraso de deteção também fica fora desta versão, porque exigiria uma definição nova de episódio. Se for acrescentado, precisa de um registo próprio antes de correr.
- **Frases fixadas agora (leitura descritiva):**
  - produto: «Entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de *a* a *b*, a cobertura de *c* a *d*, e os produtos marcados de *e* % a *f* %.» Mais nada se lê da curva do M2; os outros modelos ficam só no CSV;
  - atributo (A1): a frase «os alertas persistem mais do que a taxa de base» mantém-se em toda a grelha se o *lift* (todos os tipos) for ≥ 2 nos dois sentidos em todos os L. Se falhar, diz-se em que limiares e em que sentidos;
  - atributo (A2): escreve-se «um alerta com |*z*| ≥ 3 persiste mais do que um quase-alerta» se a taxa de persistência dos alertas for maior do que a dos quase-alertas nos dois sentidos (todos os tipos). Os *lifts* publicam-se ao lado, mas não decidem: as taxas de base são diferentes (|*z*| < 3 e |*z*| < 2), e a frase é sobre a persistência. Se só num sentido, diz-se qual. Se em nenhum, escreve-se «com estes dados, um alerta com |*z*| ≥ 3 não persiste mais do que um quase-alerta»;
  - por tipo de atributo, os números são só descritivos (em |*z*| = 3, a subida nas cores tem 13 semanas avaliáveis).
- **O que não se conclui:** nenhum limiar é ótimo nem melhor do que o oficial. Em parte, *z* maiores persistem mais por construção: a persistência mede-se face à mesma linha de base do *z* (mediana e MAD das 52 semanas anteriores), e as séries têm inércia. As semanas não são independentes, porque um episódio gera alertas em semanas seguidas: não há IC, e os *lifts* de limiares vizinhos partilham semanas. A cobertura semanal baixa não é, sozinha, um defeito.
- **Verificações antes de ler:** com L = 3, reproduzem-se exatamente as 8 linhas de `ml.persistencia_alertas` (77/115 alertas; *lift* 3,720 e 3,997). A linha «P90 oficial» reproduz `ml.antecedencia_deteccao` nos 5 modelos (M2: 387, 128, 33,1 %, 67,4 %). Testes unitários com séries sintéticas: o número de alertas não cresce com L; um caso construído em que o percentil e o quantil divergem; L = 3 dá a classificação de `indicadores.py`.
- **O que se publica:** dois CSV no Anexo G (nomes provisórios `G_curva_limiares_produto.csv` e `G_curva_limiares_atributo.csv`), uma tabela e uma figura numa subsecção à parte da 7.6 e uma frase no cenário S2 do cap. 1.

### P-12 — Intervalos de previsão empíricos do M2, com cobertura medida (E34)

- **Problema:** todas as previsões são pontuais. Os cenários S1 (reforçar uma reposição) e S3 (ajustar quantidades) decidem quantidades e precisariam de um intervalo, e um intervalo sem cobertura medida não informa. Não há nenhum intervalo de previsão no repositório.
- **O que já se conhece e o que é novo:** os 8 cortes (4 de 2018 e 4 de 2019) já serviram para as métricas pontuais (P-05 e P-06). Já se sabe que as coortes de 2019 venderam mais do que o histórico (o alerta marca 11,5 % a 30 % dos produtos em vez de 10 %) e que o viés global do produto é negativo. Por isso espera-se, antes de correr, que em 2019 o intervalo cubra menos do que o nominal: esta expectativa não é cega, e o registo di-lo. São novos os quantis dos resíduos, a cobertura, a largura e o *interval score*. Não é uma validação independente.
- **Parte A, produto (obrigatória):**
  - modelo `P_M2_TALOES`, na configuração oficial (`deteccao_precoce.py:40-47`); cortes 2018-01-01, 2018-04-01, 2018-07-01 e 2018-10-01 (`src/analise/experiencia_robustez.py:41`) e os 4 de 2019 (`deteccao_precoce.py:37`); variáveis de `ml.variaveis_produto_d14`, lidas como em `experiencia_robustez.py:262-267`;
  - em cada corte: treino e teste de `treino_e_teste` (`deteccao_precoce.py:81-85`); previsão pontual ŷ com `previsoes_por_corte(var, corte, com_alertas=False)` (`:156-180`); previsões fora da dobra do treino com `previsoes_fora_da_dobra(treino)` (`:135-148`; K = 5, semente 0). As previsões de 2018 não estão guardadas no DW e são recalculadas;
  - resíduos: r = log1p(y) − log1p(ŷ fora da dobra), um por produto do treino;
  - intervalo de nível 1 − α: [máx(0; expm1(log1p(ŷ) + q(α/2))); expm1(log1p(ŷ) + q(1 − α/2))], com q = `np.quantile(r, ·)` (interpolação linear, a predefinição). Níveis de 80 % (quantis 0,10 e 0,90) e de 95 % (0,025 e 0,975). Usa-se um par de quantis por corte, com todo o treino, sem pesos nem janela;
  - nome: «intervalo empírico pelos resíduos fora da dobra». Não é a predição conformal por divisão nem o CV+, e não tem a cobertura mínima que esses métodos provam em amostra finita. Sem permutabilidade entre o treino e as coortes seguintes, não se espera cobertura nominal: é isso que se mede;
  - métricas, só sobre os produtos de teste com alvo e só sobre as previsões desta experiência (não se chama `avaliacao.metricas`, cujo gerador é partilhado entre grupos, `src/analise/avaliacao.py:56`): cobertura (fração com l ≤ y ≤ u); falhas acima (y > u) e abaixo (y < l); largura média u − l em unidades e os fatores e^q (o intervalo em múltiplos da previsão); *interval score* médio, IS = (u − l) + (2/α)(l − y)·1{y < l} + (2/α)(y − u)·1{y > u} (Gneiting & Raftery, 2007), em unidades e dividido pela média de y do corte.
- **Regra de leitura (parte A),** aplicada a 2018 e a 2019 em separado, à média das coberturas dos 4 cortes:
  - intervalo de 80 %: **«calibrado»** se a cobertura média ficar em [75 %; 85 %]; **«cobre menos do que o nominal»** se ficar abaixo de 75 %; **«cobre mais do que o nominal (intervalo conservador)»** se ficar acima de 85 %. Diz-se também em quantos dos 4 cortes a cobertura fica em [75 %; 85 %];
  - ligação à deriva, só quando cobre menos, com as falhas dos 4 cortes juntas. Se pelo menos 2/3 das falhas ficarem acima do intervalo, escreve-se «cobre menos, sobretudo por vendas acima do intervalo, no sentido da deriva de nível já documentada». Se no máximo 1/3, escreve-se «cobre menos, sobretudo por vendas abaixo do intervalo: a deriva de nível não explica a falta de cobertura». Entre os dois, escreve-se «cobre menos, sem assimetria clara: a ligação à deriva não se sustenta». Não se atribui a falta de cobertura a uma só causa;
  - intervalo de 95 %: a mesma regra, com a banda [92,5 %; 97,5 %], como leitura secundária;
  - a largura e o *interval score* são só descritivos. Em unidades, a comparação entre 2018 e 2019 mistura escala e incerteza, por isso lê-se a versão dividida pela média de y.
- **Parte B, atributo (opcional; só depois de fechada a parte A; se não correr, o relatório diz «não executada»):**
  - modelos `A_B0_PURO` e `A_MOMENTUM`; tipos categoria, cor e tecido; h = 1, 4 e 8; os termos, as origens e os períodos («2019» e «2019-12-23_a_2020-02») de `prever` (`src/analise/previsao.py:159-178`);
  - em cada corte mensal de `_regressoes` (`previsao.py:98-116`), com os pares de treino de alvo anterior ao corte, os resíduos são y − (y_naive + X·coef) no `A_MOMENTUM` (OLS dentro da amostra, refeita com o mesmo `lstsq`) e y − y_naive no `A_B0_PURO`. Quantis 0,10/0,90 e 0,025/0,975 por tipo × horizonte, com todos os termos do tipo juntos (por termo haveria poucos resíduos). O intervalo soma os quantis à previsão na escala log(intensidade + 0,05); a cobertura é a mesma na escala da intensidade, porque a transformação é monótona;
  - regra: por modelo, no período «2019», conta-se em quantas das 9 combinações tipo × horizonte a cobertura do intervalo de 80 % fica em [75 %; 85 %]. **«Calibrado»** se em ≥ 7 de 9; **«cobre menos»** se ≥ 5 de 9 ficarem abaixo de 75 %; **«cobre mais»** se ≥ 5 de 9 ficarem acima de 85 %; nos outros casos, **«misto»**. O segundo período é só descritivo (amostra pequena e já conhecida como desfavorável);
  - ressalvas: os resíduos da OLS dentro da amostra são otimistas; as origens seguidas e os termos do mesmo tipo partilham choques, por isso as coberturas não têm IC.
- **Verificações antes de ler:** as previsões pontuais do M2 de 2019 são iguais às de `dw.fact_previsao` (diferença máxima ≤ 1e-9); em 2018, as métricas recalculadas são iguais às de `ml.avaliacao_deteccao`, variante `retroativo_2018`. Os limiares `np.quantile(previsões fora da dobra, 0.9)` reproduzem `classe_alerta` do M2 em todos os produtos de 2019, o que mostra que os resíduos vêm das mesmas previsões fora da dobra da execução oficial. Na parte B, as previsões refeitas são iguais às de `fact_previsao`. Testes unitários: com ruído sintético i.i.d. conhecido, a cobertura fica perto da nominal; mudar os alvos do teste não muda os intervalos (anti-fuga).
- **O que se publica:** um CSV no Anexo G (nome provisório `G_intervalos_previsao.csv`: período, corte, nível, n, quantis, cobertura, falhas acima e abaixo, largura e *interval score*), uma subsecção à parte no cap. 7 e uma frase nos cenários S1 e S3. Gneiting & Raftery (2007) entra nas referências depois de confirmado o DOI. Nada vai para `fact_previsao` nem para os dashboards.

### P-13 — Fim dos lançamentos e degradação do momentum em 2020 (E35): retirado antes do registo

**Estado:** retirado pelo grupo a 2026-12-14, antes do registo, e não corrido. Fica escrito para que se saiba que foi considerado e porque não se fez.

- **O que era:** um diagnóstico da hipótese que o cap. 9 publica (I72): sem lançamentos depois de 2019-12-09, os pares ativos diminuem, as vendas fora da janela ativa pesam mais no numerador do momentum e a previsão fica por excesso em jan–fev/2020. A variante seria o momentum calculado só com os talões dos pares ativos.
- **Porque foi retirado:** as duas condições da regra de leitura já eram prováveis antes de correr. A diferença de viés do momentum face ao sazonal ingénuo em 2020 já estava publicada (`ml.comparacao_atributo`), e uma revisão só de leitura de 14/12, na preparação deste programa, já tinha calculado a direção da variante no fim da série. Uma variante próxima (S1 da definição B) também já tinha sido vista nas origens de 2019 na análise exploratória. Correr agora seria confirmar o que já se viu, e não um teste.
- **O que se escreve:** no cap. 9, a hipótese fica como formulada depois de ver o resultado e **não testada**; a definição oficial do momentum mantém-se.

### P-14 a P-18 — Análises descritivas do M2 e das séries (E52, partes a a e)

Cinco registos separados, executados por esta ordem e só se sobrar tempo. Cada parte vale por si: uma parte que não corra é reportada como «não executada» e não é trocada por outra. As saídas são CSV em `docs/auditoria/` (pasta provisória `docs/auditoria/excelencia/`), fora do Anexo G, e cada parte é reportada à parte no cap. 7. Nenhuma das cinco tem hipótese: diz-se o que se mede, a frase que se escreve (fixada agora) e o que não se conclui.

#### P-14 (E52-a) — Ganho face ao sazonal ingénuo por origem (figura estática)

- **Objetivo:** mostrar quanto varia, de origem para origem, o ganho dos modelos por atributo, que as médias por período escondem.
- **Já se conhece:** os ganhos médios por período e os seus IC (`ml.comparacao_atributo`), e que o período de 2019-12-23 a 2020-02 é desfavorável (dashboard 4). É nova a série por origem. Esta parte não tem regra de deriva nem de retreino; essa regra é da monitorização retrospetiva do RM7, que tem registo próprio (P-08). Se essa monitorização for feita primeiro, a figura pode ler a mesma vista, com a mesma definição Σe/Σe0.
- **Dados:** `dw.fact_previsao` no nível atributo (medida `log_intensidade`), emparelhado com o `A_B0_PURO` pela mesma (`atributo_key`, `data_origem_key`, `data_alvo_inicio_key`), como em `database/queries/03_previsoes_vs_observado.sql:30-38`. Entram só as linhas com `valor_real`. Origens de 2019-01-07 a 2020-02-10 (58, 55 e 51 origens para h = 1, 4 e 8); os períodos separam-se em 2019-12-16 (`previsao.py:45` e `:176`).
- **O que se mede:** por tipo × horizonte × modelo × origem: n (termos emparelhados), Σe e Σe0, com e = |`valor_previsto` − `valor_real`|, e ganho = 1 − Σe/Σe0. O ganho móvel de 4 origens é 1 − (Σe nas 4 origens) ÷ (Σe0 nas 4 origens), uma razão de somas e não a média dos ganhos (como em `avaliacao.py:66-78`). O CSV tem os 6 modelos que não são o B0. A figura mostra o `A_MOMENTUM` em 9 painéis (3 tipos × 3 horizontes), com os pontos por origem, a linha do ganho móvel, a referência em 0 e a separação entre os dois períodos.
- **Frase fixada:** por painel e por período, escreve-se só «em *x* de *n* origens, o `A_MOMENTUM` erra menos do que o sazonal ingénuo».
- **O que não se conclui:** não há IC por origem (no máximo 22 termos por origem); não há regra de deriva nem de retreino; não se afirma nenhuma tendência; não conta como RM7 no sistema. Não se acrescenta nenhum cartão ao Metabase: ficam os 47.
- **Verificação:** somando todas as origens de cada período, o ganho reproduz `ganho_vs_b0_puro` de `ml.comparacao_atributo` (diferença ≤ 1e-9).
- **O que se publica:** o CSV e uma figura estática no cap. 7.

#### P-15 (E52-b) — Importância por permutação agrupada no M2

- **Objetivo:** repartir, dentro do M2, o peso dos grupos de variáveis. A pergunta «o M2 é só os talões?» já tem resposta medida por ablação, e esta parte não a substitui: em 2019, a WAPE é 0,490 no M0 (sem talões), 0,449 na log-linear (só talões) e 0,426 no M2; em 2018, 0,509, 0,471 e 0,434.
- **Já se conhece:** as métricas pontuais de todos os cortes. É nova qualquer medida de importância (não há nenhuma no repositório).
- **Desenho:** os 8 cortes de 2018 e de 2019. O M2 e o M0 são treinados como em `_ajustar` (`deteccao_precoce.py:120-132`), que aplica ao teste a codificação dos atributos (`:96-117`). Entram só os produtos de teste com alvo. Os grupos seguem as colunas de `deteccao_precoce.py:40-42`: talões (as 6 colunas de `TAL`); abastecimento (`lojas_abastecidas`, `stock_inicial`); atributos (`te_categoria`, `te_cor`, `te_tecido`); mês (`mes`). O M0 só tem os três últimos. Em cada corte, geram-se 20 permutações das linhas do teste com um gerador `np.random.default_rng(0)` criado de novo nesse corte. A mesma permutação aplica-se a todas as colunas de um grupo, para manter as relações dentro do grupo, e as mesmas 20 servem a todos os grupos e aos dois modelos. Mede-se ΔWAPE = WAPE com permutação − WAPE original (em unidades, com `expm1` e o corte em 0 do modelo) e ΔSpearman = Spearman original − Spearman com permutação. Por corte, reportam-se a média, o mínimo e o máximo das 20 permutações; por ano, a média dos 4 cortes.
- **Frase fixada:** em cada ano, diz-se qual o grupo com maior ΔWAPE média no M2 e se é o mesmo no ΔSpearman. Nada mais.
- **O que não se conclui:** a permutação mede a dependência do modelo, não causalidade. Os grupos sobrepõem-se por construção: `tal_por_loja` e `venda_sobre_stock` dividem os talões por `lojas_abastecidas` e por `stock_inicial` (`src/analise/variaveis.py:124-125`). Por isso as importâncias não se somam, e a do abastecimento fica subestimada enquanto os talões se mantêm. Com variáveis correlacionadas, a permutação cria combinações pouco realistas. Nenhuma variável sai do modelo, e esta parte não serve de fundamento à mensagem do cap. 7 sobre a regra sem modelo, que assenta nas comparações com IC.
- **Verificação:** sem permutação, as previsões são iguais às de `fact_previsao` (2019) e reproduzem as métricas de `ml.avaliacao_deteccao`, variante `retroativo_2018` (2018).

#### P-16 (E52-c) — Autocorrelação a 52 semanas e semanas com intensidade antes de 2019

- **Objetivo:** descrever a sazonalidade anual e a cobertura das séries por atributo, que estão por trás da escolha do sazonal ingénuo como referência. Não se usa STL: com cerca de dois ciclos e séries com lacunas, a decomposição fica instável.
- **Já se conhece:** os termos da previsão foram escolhidos por terem intensidade em mais de 50 % das semanas anteriores a 2019 (`previsao.py:70-74`), por isso, nesses termos, a percentagem é > 50 % por construção. Também já se conhecem o erro do sazonal ingénuo em 2019 por tipo e a fração de linhas em que o ETS se aplica. As semanas anteriores a 2019 serviram de treino e para escolher os termos, não para avaliar. É nova a autocorrelação a 52 semanas (ACF52), nunca calculada.
- **Dados:** `dw.fact_tendencia_atributo.intensidade` e `dw.dim_atributo.tipo`, nas semanas de 2016-12-05 a 2018-12-31 (109 semanas; `INICIO_TESTE` = 2019-01-07, `previsao.py:44`). A série é y = log(intensidade + 0,05), como na previsão (`previsao.py:60`).
- **O que se mede, por atributo:** (i) a percentagem de semanas com intensidade (é o critério de `selecionar_termos`); (ii) a percentagem de semanas com intensidade 0, entre as que têm intensidade; (iii) a ACF52, isto é, a correlação de Pearson entre y(t) e y(t − 52) nos pares em que as duas existem, com t ≤ 2018-12-31 (no máximo 57 pares). A ACF52 só se calcula com ≥ 26 pares, e contam-se os atributos excluídos. O resumo por tipo dá n, a mediana e o intervalo interquartil, para duas populações: (A) os 54 termos com previsões em `dw.fact_previsao` (22 categorias, 10 cores e 22 tecidos) e (B) todos os atributos com linhas em `dw.fact_tendencia_atributo`.
- **Frase fixada:** por tipo, na população A, uma ACF52 mediana ≥ 0,5 diz-se «sazonalidade anual forte»; entre 0,2 e 0,5, «moderada»; abaixo de 0,2, «fraca».
- **O que não se conclui:** a frase descreve as séries e não reinterpreta os ganhos publicados nem a escolha do B0. Com no máximo 57 pares, o erro-padrão de uma correlação é de cerca de 0,13. A ACF52 está ligada por construção ao erro do sazonal ingénuo dentro da amostra (numa série estacionária, var[y(t) − y(t − 52)] = 2σ²(1 − ρ)), por isso não é uma prova à parte de que o B0 é a referência certa. Não se acrescentam modelos (achado C2b-03, descartado).
- **O que se publica:** o CSV e uma tabela curta, à parte, na secção 7.3.

#### P-17 (E52-d) — Sensibilidade do M2 aos hiperparâmetros e curva de aprendizagem

- **Objetivo:** ver se as leituras da P-05, da H1 e da H2 dependem da configuração herdada do teste 2a (`deteccao_precoce.py:47`, nunca variada) e medir o efeito do tamanho do treino, que o relatório só refere como ressalva dos cortes de 2018. **Não se adota nenhuma configuração, e a oficial não muda.**
- **Já se conhece:** os resultados com a configuração oficial: P-05, −0,064 [−0,097; −0,041]; H1, −0,075 [−0,102; −0,046]; H2 refutada (0,456 contra 0,506 em 2018). Com estas margens, a parte da WAPE é quase previsível. A H2, com 34 a 54 produtos no top-10 % de cada corte, vai oscilar entre configurações.
- **Desenho (d1, grelha):** `learning_rate` ∈ {0,025; 0,05; 0,1} × `max_iter` ∈ {150; 300; 600} (9 configurações, incluindo a oficial, 0,05 e 300), mais `min_samples_leaf` ∈ {10; 40} na configuração oficial (a predefinição é 20): 11 configurações no total, com `random_state = 0` e o resto por omissão. Com n < 10 000, o *early stopping* não atua. Corre o M0 e o M2 nos 8 cortes, com a codificação e o treino de `_ajustar`. A experiência passa os parâmetros ao `HistGradientBoostingRegressor` e não altera `deteccao_precoce.py`. A regra sem modelo (`R_REGRA_D14`, `experiencia_robustez.py:59-60` e `:91`) não depende da configuração.
- **Desenho (d2, curva de aprendizagem):** nos 4 cortes de 2019, uma subamostra aleatória sem reposição do treino com 25 %, 50 % e 75 % dos produtos e com o tamanho do corte de 2018 do mesmo trimestre (1 583, 1 932, 2 316 e 2 767), com as sementes 0 a 4. Os 100 % são a execução oficial. A codificação é refeita em cada subamostra. Só o M2, na configuração oficial. Mede-se a WAPE, o Spearman e a precisão no top-10 %.
- **Regras de leitura:**
  - a P-05 (2019) e a H1 (2018) dizem-se **robustas à configuração** se o M2 tiver WAPE menor do que o M0 em pelo menos 3 dos 4 cortes em todas as 11 configurações. Se falhar em alguma, diz-se em quais. É uma leitura sem IC, mais fraca do que a oficial, e não a substitui;
  - H2: em cada configuração, reporta-se a diferença média M2 − regra na precisão no top-10 % de 2018 e o número de cortes a favor do M2. Se a diferença for ≤ 0 em todas, escreve-se «a H2 fica refutada em todas as configurações». Se for > 0 em alguma, diz-se em quais, e que o resultado oficial não muda, porque adotar essa configuração seria escolher pelo teste;
  - tamanho do treino: se, com os tamanhos de 2018, a precisão no top-10 % do M2 em 2019 (média dos cortes e das sementes) ficar abaixo da da regra em 2019 (0,447, `ml.antecedencia_deteccao`), escreve-se «o tamanho do treino, sozinho, é compatível com a H2 refutada em 2018». Caso contrário, escreve-se «o tamanho do treino, sozinho, não explica a H2».
- **O que não se conclui:** a curva mede só o tamanho, não a composição: uma subamostra do treino de 2019 contém produtos recentes que o treino de 2018 não tinha. Nenhuma configuração é «melhor» para efeitos do relatório, e os resultados oficiais não mudam.
- **Verificação:** a configuração oficial reproduz `fact_previsao` (2019) e as métricas de `ml.avaliacao_deteccao`, variante `retroativo_2018`. Com 100 % do treino, a curva reproduz o ponto oficial.

#### P-18 (E52-e) — Erros por segmento, sempre com o n

- **Objetivo:** ver onde o M2 erra mais, em segmentos fixados agora, sem pescar resultados.
- **Já se conhece:** as métricas globais por corte e o viés global do produto (negativo; `dw.vw_avaliacao_modelo`, que o E15 passa para a Tab. 7.5). São novos os segmentos.
- **Segmentos (fixos; não se acrescentam outros):**
  - S1, categoria do produto: só as categorias com ≥ 30 produtos de teste no ano (4 cortes juntos). São 15 em 2018, com 1 601 produtos, e 15 em 2019, com 1 718;
  - S2, tercil do volume previsto pelo M2, calculado dentro de cada corte (T1: ŷ ≤ quantil 1/3; T2: até ao quantil 2/3; T3: acima). O mesmo tercil serve ao M0 e à regra, para comparar os mesmos produtos;
  - S3, categoria rara no treino do corte (menos de 20 produtos de treino da categoria) contra não rara. São 107 produtos de teste em 2018 e 50 em 2019.
- **Métricas por segmento e ano (4 cortes juntos):** n e Σy; WAPE e viés, (Σŷ − Σy)/Σy, a definição de `database/dw/14_metricas_smape_rmse.sql:62`, para o M2 e o M0; Spearman para o M2, o M0 e a regra (a regra não está em unidades, por isso só tem Spearman). Com os cortes juntos, o Spearman mistura coortes, e o texto di-lo.
- **(e2, atributo):** o ganho do `A_MOMENTUM` face ao `A_B0_PURO` por termo, a 1 semana, no período «2019», a partir de `fact_previsao` (1 − Σe/Σe0 por termo). Conta-se, por tipo, quantos termos têm ganho > 0. Não há teste de sinal, porque os termos partilham choques.
- **Frase fixada:** publicam-se só números, sempre com o n. Uma diferença entre segmentos só se comenta se aparecer nos dois anos e no mesmo sentido, e mesmo assim apenas como descrição.
- **O que não se conclui:** com poucas dezenas de produtos por célula, muitas diferenças são ruído, e há multiplicidade (cerca de 15 categorias × 3 métricas × 2 modelos × 2 anos). Nada é causal, e os segmentos não mudam o modelo. Um viés negativo mistura duas causas, a retransformação de log1p sem correção (`deteccao_precoce.py:129`) e a deriva de nível das coortes de 2019, e não se atribui a uma só.
- **Verificação:** com todos os produtos, a WAPE por corte reproduz `ml.avaliacao_deteccao` (variantes `oficial` e `retroativo_2018`), e o viés por corte de 2019 reproduz `dw.vw_avaliacao_modelo`.

### P-19 — Escala medida: semana de pico dos talões e memória da carga inicial (E26)

**Estado:** protocolo registado a 2026-12-14, antes de qualquer medição. Corre na máquina das medições de 10/12 (Windows 11, 31,6 GB de RAM, Docker Desktop). Os passos pesados correm um de cada vez, em primeiro plano, com a cache do WSL libertada antes de cada um, e nunca ao mesmo tempo que a medição de desempenho (P-20) ou que a bateria de testes.

- **Problema:** a Tab. 1.4 é «descrito, não medido» (`docs/relatorio/capitulos/cap1.typ:158`). A única medição de memória da carga inicial é o pico de 1 439 MB de 08/11. Esse valor é a soma do *working set* de todos os processos `python` do anfitrião, em amostras de cerca de 10 s, noutra stack (`docs/auditoria/evidencias/docker-stats.md:10`). Os micro-lotes só foram medidos em semanas normais, com 22 a 24 mil talões (`docs/fase10_microlotes.md:102`).
- **Objetivo:** medir (i) um micro-lote com a semana de maior volume, (ii) a memória e o tempo da carga inicial a 5 datas de referência e (iii) o declive do ETL incremental com os índices criados. Os números entram na Tab. 1.4 (E16) e no modelo de custo do ETL incremental, hoje apresentado como limite inferior.

**O que já se sabe e o que é novo.**
- **Conhecido** (SELECT a 2026-12-14):
  - a semana de máximo é a de 2019-11-25, com 49 475 talões em `dw.fact_compra`; a segunda é a de 2019-07-01, com 42 259;
  - as semanas de 2019-10-28 a 2019-11-18 têm entre 21 331 e 24 965 talões;
  - não há talões em quarentena nessa semana: os 4 registos da quarentena de talões são de 2017-11 a 2018-01 e de 2019-07-19;
  - os tempos de 10/12 dos lotes normais e da preparação a 2019-10-07 (2 617 730 talões lidos em 77,9 s; `fase10_microlotes.md:102`);
  - o pico do ETL das reviews num DW temporário (2,7 GB → 0,6 GB com blocos; `docs/fase9_reviews.md:343-344`).
- **Novo:** o lote de pico, a memória medida por processo, as cargas a 5 referências e os incrementos mensais.

**Métricas (iguais em todos os passos).**
- **`ctl.execucao` da base de teste, por passo:** duração (`fim − inicio`), `linhas_lidas`, `linhas_carregadas`, `linhas_quarentena` e estado.
- **Tempo de relógio** de cada invocação.
- **Pico de memória do interpretador:** lido no próprio processo, no fim, com `GetProcessMemoryInfo` (campo `PeakWorkingSetSize`, o mesmo contador do `PeakWorkingSet64` do .NET). Fá-lo um script de medição em `docs/auditoria/`, que corre o módulo pedido com `runpy`. Porquê no próprio processo: o `python.exe` do `.venv` é um lançador que arranca o interpretador base como processo filho. Verificou-se a 2026-12-14: o PID devolvido pelo PowerShell é o do lançador, e o filho é o `python.exe` de `Python314`. O `PeakWorkingSet64` do processo arrancado mediria o lançador. Não se acrescenta o `psutil`, que não está no `requirements.lock`.
- **`docker stats --no-stream`** em ciclo contínuo durante cada invocação, para `visuelle-postgres_dw-1` e `visuelle-postgres_origem-1`: máximo e mediana da memória e da CPU, com o intervalo real entre amostras.
- **O pico novo não é comparável com os 1 439 MB:** aquele era uma soma amostrada de vários processos, lançadores incluídos, noutra stack; este é o pico de um só processo, lido do contador do sistema. Diz-se isto ao lado de cada número.

**Desenho.**
- **(i) Semana de pico,** a partir do instantâneo da demonstração (referência 2019-10-28):
  - `CREATE DATABASE visuelle_dw_teste_pico TEMPLATE visuelle_dw_demo_inst STRATEGY FILE_COPY`, como em `fase10_microlotes.md:61`. O nome é aceite pelos micro-lotes (prefixo `visuelle_dw_teste`, `src/main_microlotes.py:37`). A base de demonstração e o instantâneo não são tocados.
  - Cinco invocações de `python -m src.main_microlotes --base visuelle_dw_teste_pico --semanas 1`, cada uma no seu processo, às referências 2019-11-04, 11-11, 11-18, 11-25 e 12-02, com as etapas por omissão (ETL e tendências; `main_microlotes.py:41`). O lote de 2019-12-02 é o da semana de pico. Um processo por lote dá o pico de memória de cada lote; com `--semanas 5` ter-se-ia só o máximo dos cinco.
  - **(i-b)** Apagar a base e criá-la de novo a partir do instantâneo. Avançar 4 lotes como acima e correr o de 2019-12-02 com `--analise tendencias,deteccao`, para medir a deteção na semana de pico (a referência é 177,8 s no lote de 2019-10-28; `fase10_microlotes.md:107`). Apagar a base no fim.
- **(ii) Cargas iniciais a 5 referências:** 2018-01-01, 2018-07-02, 2019-01-07, 2019-10-07 e 2020-02-24, todas segundas-feiras. No DW principal, têm antes de si 742 150, 1 189 880, 1 705 942, 2 617 729 e 3 150 684 talões.
  - Para cada referência R, numa base `visuelle_dw_teste_carga` criada vazia no servidor do DW:
    - `DW_DB=visuelle_dw_teste_carga`, por variável de ambiente, que se sobrepõe ao `.env` (`src/config.py:86`);
    - `python -m src.bootstrap.criar_dw`, que confirma `current_database()` (`src/bootstrap/criar_dw.py:99-102`);
    - `python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia R` (inclui as dimensões);
    - `--etapa google_trends --modo inicial --data-referencia R`.
  - Cada `main_etl` corre no seu processo. Ficam de fora as reviews (a sua carga não depende da referência e já corre em blocos) e a análise.
  - Apaga-se a base (`DROP DATABASE … WITH (FORCE)`) antes da referência seguinte, exceto a de 2019-01-07, que serve para (iii).
  - Não se usa `main_microlotes --preparar`, por duas razões: regista a base no Metabase (`main_microlotes.py:199`) e recusa referências anteriores a 2019-02-04 (`:38`).
- **(iii) Incrementos,** na base carregada a 2019-01-07: 15 incrementos (`--modo incremental`, factos internos e Google Trends), cada um no seu processo.
  - Referências: 2019-02-04, 03-04, 04-01, 04-29, 05-27, 06-24, 07-22, 08-19, 09-16, 10-14, 11-11 e 12-09, e 2020-01-06 e 02-03 (passos de 4 semanas), mais 2020-02-24 (3 semanas).
  - O modo incremental aceita qualquer referência que não recue (`src/main_etl.py:216-222`).
  - No fim, a base tem de ter 3 150 684 linhas em `dw.fact_compra`, como o DW principal. Depois apaga-se.

**Verificações (antes de ler os números).**
- O lote de 2019-12-02 lê 49 475 linhas em `etl.fact_compra`, com 0 em quarentena, e a base fica com 49 475 talões nessa semana, como o DW principal.
- Todas as execuções acabam em «sucesso».
- O DW principal fica igual: o `count(*)` e o `max(execucao_id)` de `ctl.execucao` e as contagens das tabelas `dw.fact_*` são os mesmos antes e depois.
- `python -m src.main_microlotes --estado` continua a mostrar 2019-10-28 na base de demonstração.
- Antes de cada passo de (ii) e (iii), confirma-se que a base ligada é a de teste.
- No fim, não resta em `pg_database` nenhuma das bases criadas por esta medição (`visuelle_dw_teste_pico` e `visuelle_dw_teste_carga`). Não se usa o prefixo `visuelle_dw_teste*` como critério, porque a 2026-12-14 já existiam outras bases com esse prefixo, de outros itens (eliminação e reprocessamento).
- Se uma verificação falhar, publica-se a falha, e os números desse passo não entram nas leituras.

**Hipóteses.**
- **H1:** na semana de pico, o tempo do `etl.fact_compra` cresce aproximadamente na proporção das linhas, porque a extração lê a janela inteira para memória (`src/etl/extratores/extract_origem.py:69-93`).
- **H2:** o pico de memória da carga inicial cresce de forma aproximadamente linear com as linhas lidas.
- **H3:** o custo por linha do ETL incremental é maior do que o da carga em massa. Se for, o modelo de custo atual, que usa o declive da carga em massa, é um limite inferior.

**Regra de leitura (limiares fixados agora).**
- **Lote de pico.** Define-se r_linhas como as linhas lidas do `etl.fact_compra` no lote de 2019-12-02 a dividir pela mediana dos 4 lotes anteriores da mesma sessão; r_tempo é a mesma razão para a duração do passo.
  - r_tempo ≤ 1,5: «dominado por custos fixos» (H1 refutada).
  - 1,5 < r_tempo ≤ 1,25 · r_linhas: «aproximadamente proporcional» (H1 confirmada).
  - r_tempo > 1,25 · r_linhas: «mais do que proporcional» (H1 refutada, no sentido oposto). É o primeiro sinal de limite do ETL e entra na Tab. 1.4.
  - As mesmas razões publicam-se para o lote inteiro e para a deteção de (i-b), sem classificação.
- **Memória da carga inicial.** Regressão linear (mínimos quadrados) do pico do processo de `factos_internos`, em MB, nas linhas lidas de `origem.compra_cliente` (a maior fonte), com as 5 referências.
  - R² ≥ 0,95: «linear no intervalo medido» (H2 confirmada). Publica-se o declive (MB por milhão de linhas) e o volume a que a reta chegaria a 8 GB e a 16 GB, com o rótulo «extrapolação linear, não medida».
  - R² < 0,95: «não linear no intervalo medido» (H2 refutada). Publica-se só a tabela, sem extrapolar.
- **Incremental.** Regressão linear da duração do `etl.fact_compra` nas linhas lidas, com os 15 incrementos: declive *b*, em segundos por mil linhas, e ordenada na origem. Seja *c* a duração a dividir pelas linhas lidas da carga inicial a 2020-02-24, nas mesmas unidades.
  - *b* > *c*: «o declive da carga em massa é um limite inferior do incremental» (H3 confirmada). O texto do E16 mantém-se, com os dois números.
  - *b* ≤ *c* (H3 refutada): escreve-se que o incremental não é mais caro por linha do que a carga em massa, e corrige-se o E16 nesse ponto.
- **Alcance:** uma máquina e uma execução por passo. Os números são de ordem de grandeza, com a data e a máquina, e sem IC.

**O que se publica, seja qual for o resultado, incluindo passos falhados.**
- Em `docs/auditoria/escala-2026-12-XX/`, CSV de:
  - lotes, cargas iniciais e incrementos;
  - amostras do `docker stats`;
  - descrição da máquina: CPU, RAM, versão do Windows e do Docker Desktop, memória da VM, e `shared_buffers` e `work_mem` do PostgreSQL.
- Uma tabela num anexo.
- As linhas medidas da Tab. 1.4 (E16), com data e método.
- Uma secção nova em `docs/fase10_microlotes.md` e a linha da escala em `docs/enquadramento_5v.md`.
- Não se escreve no DW principal, e os resultados de P-04 a P-07 não mudam.

**Riscos operacionais.**
- **Disco:** a base do pico ocupa cerca de 1,6 GB (o instantâneo tem 1 565 MB). Uma carga inicial sem análise ocupa menos do que o DW principal (2 620 MB). Usa-se uma base de cada vez, mas apagar uma base não devolve o espaço ao disco virtual do WSL.
- **Esquema:** o primeiro lote aplica à base de teste os scripts SQL novos que o ramo já tiver (`main_microlotes.py:236-239`). Isso entra no tempo de relógio desse lote, mas não nos passos de `ctl.execucao`.

### P-20 — Desempenho das consultas e tamanho por camada (E27)

**Estado:** protocolo registado a 2026-12-14, antes de qualquer medição. É só de leitura. A única exceção são os reinícios do contentor do DW nas medições a frio, por isso não corre ao mesmo tempo que a P-19 (escala) nem que outra tarefa nas bases.

- **Problema:** o RO5 diz que «não houve avaliação formal de desempenho» (`docs/relatorio/capitulos/cap4.typ:213`). Há o limite de 120 s por consulta e duas medições pontuais: o cartão dos talões, que passou de cerca de 10 s para 0,4 s, e a `dw.vw_loja_semana`, com 5 a 7 s, por isso não materializada (`docs/decisoes/ADR-0020-vista-loja-e-perfis-metabase.md:24, :27`). Os volumes da Tab. 1.3 são de datas diferentes (`cap1.typ:141`: DW de 10/12, MongoDB de 09/11) e não comparam com os bytes de entrada.
- **Objetivo:** medir, com a máquina e a data:
  - o tempo das 47 consultas dos dashboards, em SQL e pela API do Metabase;
  - os planos das consultas mais lentas e da extração de talões;
  - o tamanho por camada e o fator de amplificação face às entradas.

**O que já se sabe e o que é novo.**
- **Conhecido** (`cap1.typ:141`): 2,6 GB no DW, dos quais 1,4 GB na `raw`; origem com 863 MB; MongoDB com 890 MB em disco (639 MB de dados comprimidos e 251 MB de índices; `docs/fase9_reviews.md:352`). A vista loja × semana demora 5 a 7 s.
- **Visto na verificação deste registo** (2026-12-14): `raw` 1 479 MB, `dw` 721 MB, `ml` 393 MB, `ctl` 17 MB, num total de 2 620 MB; `dw.fact_compra` tem 435 MB.
- **Entradas:** os 5 CSV têm 154 452 661 B (`data/sources/manifesto_sha256.csv`), e os 2 ficheiros JSONL das reviews, comprimidos com gzip, têm 516 724 563 B (`data/sources/manifesto_reviews_sha256.csv`). Em unidades decimais, são 154,5 MB e 516,7 MB.
- **Novo:** tempos por consulta (a frio e a quente, em SQL e pela API), planos guardados, e tamanhos e fatores medidos na mesma data.

**Configuração registada** (verificada por SELECT a 2026-12-14; regista-se de novo no dia da medição):
- PostgreSQL 16.15, com `shared_buffers` = 128 MB, `work_mem` = 4 MB, `jit` = on e `max_parallel_workers_per_gather` = 2.
- Papel `metabase_leitura` com `default_transaction_read_only=on`, `statement_timeout=120s` e `search_path=dw`, sem acesso aos esquemas `raw`, `stg`, `ml` e `ctl`.
- No dia: a máquina (CPU, RAM, Windows, Docker Desktop e memória da VM) e a definição de cache de resultados do Metabase.

**Desenho.**
1. **Consultas.** São os 47 blocos de `database/queries/01_*.sql` a `07_*.sql` (8 + 10 + 6 + 5 + 5 + 9 + 4), lidos e executados por `src/metabase/consultas.py` (`ler_consultas`, `renderizar` e `executar`, `:43-84`). Os valores são os dos filtros por omissão dos dashboards (`src/metabase/dashboards.py:24-45`), aplicados como em `src/metabase/provisionar.py:201-226`; os blocos opcionais sem valor ficam de fora, como no Metabase. Correm contra `visuelle_dw`, com o papel `metabase_leitura`, a partir do anfitrião.
   - **A frio:** primeira execução depois de `docker restart visuelle-postgres_dw-1` e de o contentor voltar a «healthy», com um reinício por consulta, pela ordem dos ficheiros. A cache do PostgreSQL fica vazia; a do sistema operativo (VM do Docker) **não é controlada** nem libertada. Com `shared_buffers` de 128 MB e tabelas maiores do que isso, mesmo «a quente» as leituras grandes vêm em parte da cache do sistema operativo.
   - **A quente:** 5 execuções seguidas, logo depois da execução a frio. Publicam-se a mediana, o mínimo e o máximo.
   - **Tempo de SQL:** relógio do cliente, do envio da consulta até à última linha recebida.
   - **Tempo pela API:** cada cartão da coleção principal (não a dos micro-lotes) corre por `POST /api/dashboard/{d}/dashcard/{dc}/card/{c}/query`, com os filtros por omissão, como em `provisionar.verificar` (`provisionar.py:420-447`). Há 1 execução de aquecimento, que não conta, e 5 a quente. Medem-se o relógio do cliente e o `running_time` da resposta.
   - **Sem medição a frio pela API:** o reinício do contentor do DW reinicia também a base da aplicação do Metabase (`metabase_app` está no mesmo servidor), e o primeiro pedido mediria a religação.
   - **Validação cruzada:** o número de linhas é igual pelos dois caminhos, até ao limite de linhas do Metabase, que se regista.
2. **Planos.** `EXPLAIN (ANALYZE, BUFFERS)`, a frio e a quente, guardado em ficheiro de texto, para:
   - as 3 consultas com a maior mediana a quente do tempo de SQL (empates pela ordem dos ficheiros);
   - a primeira consulta de `07_lojas.sql`, se nenhuma das 3 for da `dw.vw_loja_semana`. Serve para ver se as CTE `taloes` e `reposicoes`, usadas duas vezes cada (`database/dw/15_vista_loja_semana.sql:17-65`), aparecem como `CTE Scan` (materializadas) ou integradas no plano;
   - a extração de talões (`src/etl/extratores/extract_origem.py:96-104`) em `visuelle_origem`, numa transação só de leitura, com duas janelas. A janela semanal do lote de pico tem como watermark a maior `data_hora` antes de 2019-11-25 e como referência 2019-12-02; a da carga inicial tem watermark nulo e referência 2020-02-24. O índice esperado é `ix_compra_data_hora` (`database/sources/origem_indices.sql:32`). Usa-se o utilizador de leitura da origem (E51) se já existir; senão, `ORIGEM_USER` com `BEGIN READ ONLY`.
3. **Tamanhos.**
   - `pg_database_size` de `visuelle_dw`, `visuelle_dw_demo`, `metabase_app` e `visuelle_origem`.
   - `pg_total_relation_size` por esquema e por tabela (tabelas, vistas materializadas e partições, com índices e TOAST, sem os catálogos partilhados `relisshared`). Lê-se com o utilizador `dw`, numa transação só de leitura, porque o `metabase_leitura` não vê `raw`, `stg`, `ml` e `ctl`.
   - MongoDB: `db.stats(1)` de `reviews_amazon` (`dataSize`, `storageSize`, `indexSize` e `totalSize`), com o utilizador de leitura.
   - **Fator de amplificação, por fonte:**
     - a `raw` dos CSV (todas as tabelas `raw` exceto `raw.reviews_amazon` e `raw.produtos_amazon`) a dividir por 154 452 661 B;
     - a `raw` das reviews a dividir por 516 724 563 B. A entrada é comprimida, por isso este fator não se compara com o dos CSV;
     - o DW inteiro a dividir pela soma das duas entradas;
     - a origem a dividir por 154 452 661 B;
     - o MongoDB (`storageSize + indexSize`) a dividir por 516 724 563 B.
   - A explicação usa só a decomposição medida (cópias versionadas na `raw`, índices, `ml.painel_par_semana`), sem estimativas.

**Verificações.**
- A soma por esquema é igual a `pg_database_size`, com resíduo de, no máximo, 0,5 %. A 2026-12-14, com os catálogos partilhados incluídos, o resíduo era de −0,4 MB em 2 620 MB.
- Os bytes das entradas coincidem com os manifestos.
- As 47 consultas ficam medidas pelos dois caminhos, ou fica registada a falha, incluindo o limite de 120 s.
- Os planos ficam guardados em ficheiro.
- O DW não muda: `ctl.execucao` fica igual antes e depois.
- `python -m src.utils.relatorio verificar` corre sem falhas.

**Hipóteses.**
- **H1:** a quente e pela API, todos os cartões respondem em 10 s ou menos.
- **H2:** a extração semanal usa o índice `ix_compra_data_hora`, e a da carga inicial lê a tabela inteira (`Seq Scan`).
- Que a `raw` é a maior camada já se sabe (`cap1.typ:141`), por isso não é hipótese.

**Regra de leitura (limiares fixados agora).**
- **Classe de cada cartão,** pela mediana a quente pela API: até 1 s; mais de 1 s e até 10 s; mais de 10 s (os limites de tempo de resposta de Nielsen, 1993).
  - O RO5 passa a dizer quantos dos 47 cartões ficam em cada classe, com a data e a máquina.
  - Cada cartão acima de 10 s é nomeado como limitação no cap. 8, e H1 fica refutada.
  - Não se reescreve a vista nem se retiram índices.
- **A frio:** publica-se a razão entre o tempo a frio e o tempo a quente de cada consulta, sem classificação.
- **API − SQL:** publica-se a diferença das medianas de cada cartão, como custo do Metabase.
- **CTE:** escreve-se «materializada» só se o plano mostrar `CTE Scan` em `taloes` ou `reposicoes`.
- **Causa para o ADR-0020:** o nó do plano a quente com o maior tempo exclusivo, nomeado como aparece no plano.
- **Extração:** só se escreve que a extração semanal usa o índice se o plano o mostrar (`Index Scan` ou `Bitmap Index Scan` em `ix_compra_data_hora`), e que a da carga inicial lê a tabela inteira se o plano mostrar `Seq Scan` em `origem.compra_cliente`. H2 confirma-se só com as duas; se falhar alguma, H2 fica refutada e escreve-se o plano obtido.
- **Alcance:** uma máquina e uma data. Os tempos são de ordem de grandeza e não se comparam entre máquinas.

**O que se publica, seja qual for o resultado.**
- Script e evidências em `docs/auditoria/desempenho-2026-12-XX/`: CSV dos tempos, planos em texto, tamanhos e descrição da máquina.
- O RO5 (`cap4.typ:213`) e os valores medidos na Tab. 1.3.
- Uma tabela curta no cap. 8 e o pormenor no Anexo H.
- Uma nota datada no ADR-0020, com a causa medida.
- O ETL incremental é medido na P-19 (escala), numa base de teste criada a partir da demonstração; esta medição não corre ETL nem escreve em bases.

### P-21 — Recálculo do alvo e do *bootstrap* no sistema final, por um caminho de código separado (E31, `a8`)

**Estado:** registo de 2026-12-14, no programa de excelência aprovado a 2026-12-14. Feito **antes** de escrever o `a8` e de o correr; a data do commit serve de prova, e este commit é anterior a qualquer saída. Publica-se seja qual for o resultado. Os resultados P-04 a P-07 não mudam por causa desta verificação.

- **Objetivo:** obter de novo, por um caminho de código diferente do que os produziu, dois números de que dependem as conclusões principais:
  1. o alvo de cada produto (`valor_real`: unidades fidelizadas de D+14 a D+83);
  2. o IC de 95 % da diferença M2 − M0 na WAPE de 2019, que sustenta a afirmação principal (P-05: −0,064 [−0,097; −0,041]).

  Verifica a implementação, não as definições nem o desenho: o `a8` usa as mesmas definições e é escrito pelo grupo, que conhece o código que verifica. **Não é uma verificação independente** e não se descreve como tal.
- **O que já se sabe e o que é novo:**
  - A bateria de 11/12 (444 aprovados) já confirma três coisas: `valor_real` = `ml.variaveis_produto_d14.alvo_d14_d84`; o valor é nulo quando o alvo passa de 2020-02-23; e origem = `data_lancamento_ref` + 14 nos produtos avaliados (`tests/test_fase5_analise.py:316-327`).
  - A vista SQL reproduz, com diferença ≤ 1e-9, as médias da variante `oficial` (`tests/test_fase6_previsao.py:219-229`). A `diferenca` de cada linha de `ml.robustez_deteccao` é a diferença das médias das métricas por corte guardadas, também com ≤ 1e-9 (`tests/test_fase5_analise.py:358-373`).
  - Na execução de 10/12, a experiência de robustez confirmou que as suas métricas de 2019 coincidiam com as da variante `oficial` (≤ 1e-9; `src/analise/experiencia_robustez.py:270-283`, `:318-324`).
  - Os scripts `a1` a `a6` (Fase 8) recalcularam números do sistema de 31/10, anterior à H-02 e às P-04 a P-07. O `a6` refez um *bootstrap* do nível atributo com outra semente.
  - Os valores publicados (P-05 e P-06) já são conhecidos: o `a8` só os pode reproduzir ou não.
  - **Novo:**
    1. o alvo recalculado em SQL, diretamente de `dw.fact_compra` e `dw.dim_produto`, sem o código pandas que o produziu (`src/analise/extracao.py:42-49`, `src/analise/variaveis.py:90-121`);
    2. o IC refeito a partir das previsões guardadas em `dw.fact_previsao`, sem voltar a treinar e sem importar `src.analise`;
    3. a variação de Monte Carlo dos limites do IC;
    4. a coerência de `media_a`, `media_b` e `cortes_a_melhor`.
- **Desenho:** `docs/auditoria/a8_numeros_finais.py` (novo), só de leitura.
  - Abre a sessão com `default_transaction_read_only = on` e confirma `current_database()` = `visuelle_dw` antes de ler.
  - Importa só `src.config` e `src.utils.bd`.
  - Corre no ambiente do `requirements.lock`, com o NumPy 2.5.4 da execução de 10/12, porque a sequência do gerador pode mudar de uma versão para outra.
  - Não escreve no DW e não entra na bateria de testes.

  O script faz cinco coisas:
  1. **Estado lido.** Regista a contagem e a soma de `hashtext` de cada tabela que lê, para ligar as saídas ao estado do DW: `dw.fact_previsao`, `dw.fact_compra`, `dw.dim_produto`, `dw.dim_modelo`, `dw.dim_data`, `ml.variaveis_produto_d14`, `ml.avaliacao_deteccao` e `ml.robustez_deteccao`.
  2. **A — alvo e datas.** Para cada produto com `data_lancamento_ref`:
     - origem = `data_lancamento_ref` + 14 dias;
     - alvo = soma de `unidades_fidelizadas` das linhas de `dw.fact_compra` com `NOT cliente_anomalo` e `data_hora` em [origem, origem + 70 dias);
     - 0 se não houver compras; nulo se origem + 70 dias > 2020-02-24.

     É a regra do código, escrita de novo (`variaveis.py:27-28`, `:90-93`, `:114-121`; `extracao.py:44-46`). Duas diferenças de caminho são intencionais: a janela usa `data_hora`, onde o código usa a data de `data_key`, e o filtro faz-se em SQL. Como no código, não se filtram `fora_periodo` nem `cliente_desconhecido`. Compara-se com:
     - o `valor_real` das 9 435 linhas de nível produto de `dw.fact_previsao` (5 modelos × 1 887 produtos dos 4 cortes de 2019); confirma-se também que os 5 modelos têm o mesmo `valor_real` em cada produto;
     - o `alvo_d14_d84` dos 5 577 produtos de `ml.variaveis_produto_d14` (5 575 com alvo conhecido), que inclui os alvos do treino;
     - nas datas: `ml.variaveis_produto_d14.data_lancamento` contra `dw.dim_produto.data_lancamento_ref`, nos 5 577 produtos.
  3. **B — IC de M2 − M0 na WAPE de 2019.** Reimplementa o *bootstrap* por conglomerado de `experiencia_robustez.py:125-190`, pela mesma ordem. Usa as linhas de `P_M0` e `P_M2_TALOES` de `dw.fact_previsao` com `valor_real` não nulo: 1 885 produtos (537, 524, 486 e 338 por corte).
     - **Ordem:** os cortes por ordem crescente; em cada corte, os produtos por `produto_key` crescente (a ordem do `pivot_table`, `:129`).
     - **Conglomerado:** a segunda-feira da semana de `dim_produto.data_lancamento_ref`. Os grupos numeram-se pela ordem da primeira ocorrência nessa lista de produtos, como faz o `pd.factorize` (`:133`), e não pela ordem das datas.
     - **Gerador:** um só, `numpy.random.default_rng(0)`, para todas as réplicas e cortes. Em cada réplica e, dentro dela, em cada corte, sorteia-se `rng.integers(0, G, G)`, com G grupos no corte. As linhas da réplica são as dos grupos sorteados, concatenadas por essa ordem (`:157-161`).
     - **Cálculo:** WAPE = Σ|y − ŷ| / Σy em float64 (`src/analise/deteccao_precoce.py:52-53`); média dos 4 cortes com `np.nanmean`; diferença M2 − M0; percentis 2,5 e 97,5 com `np.nanquantile`, no método por omissão (`:181-182`); 2 000 réplicas.
     - **Estimativa pontual:** a média das WAPE por corte do M2 menos a do M0 (`:187`); `cortes_a_melhor` = número de cortes em que a WAPE do M2 é menor.

     Compara-se com a linha (2019, `P_M2_TALOES`, `P_M0`, `wape`) de `ml.robustez_deteccao`: `diferenca`, `ic95_inf`, `ic95_sup`, `n_cortes`, `n_teste` e `cortes_a_melhor`.
  4. **C — variação de Monte Carlo (descritiva).** O mesmo procedimento com as sementes 1 a 20, fixadas agora, com 2 000 réplicas cada. Publicam-se os dois limites de cada semente, e o mínimo e o máximo de cada um.
  5. **D — resumos de 2018 e 2019 (coerência, não recálculo).** As previsões de 2018 não estão no DW: `dw.fact_previsao` só tem os cortes de 2019, e a variante `retroativo_2018` de `ml.avaliacao_deteccao` guarda só métricas por corte. Sem voltar a treinar, o IC de 2018 não se pode refazer, e o `a8` não o refaz. Lê as 28 linhas de `ml.robustez_deteccao` e confirma em cada uma:
     - que `media_a` e `media_b` são a média das métricas por corte de `ml.avaliacao_deteccao` (2018: `retroativo_2018`; 2019: `oficial` para os modelos do catálogo e `referencia_2019` para as duas referências);
     - que `diferenca` = `media_a` − `media_b` (a bateria já o confirma);
     - que `cortes_a_melhor` e `n_cortes` contam os cortes certos.
- **Previsão:**
  - A: sem diferenças.
  - B: igual bit a bit. As previsões de nível produto em `dw.fact_previsao` são da execução 98 (10/12) e passaram sem alteração pelas execuções 101, 113 e 126, porque o *upsert* só reescreve uma linha quando algum valor muda (`src/main_analise.py:106-110`). O modelo é determinístico (`deteccao_precoce.py:11`, `:47`), e a experiência de robustez (execução 102) voltou a treinar os mesmos modelos sobre as mesmas variáveis.
  - C: limite superior abaixo de 0 nas 20 sementes.
  - D: coerente.
- **Regra de leitura** (tolerâncias fixadas agora):
  - **A:** «igual» se não houver nenhuma diferença, nem nos valores nem nos nulos (tolerância 0, porque são inteiros). Caso contrário, «discrepância em k de n linhas», com a lista.
  - **B:**
    - «reprodução exata»: |Δ| = 0 em `diferenca`, `ic95_inf` e `ic95_sup`, e os três inteiros coincidem;
    - «reprodução à tolerância numérica»: 0 < máx |Δ| ≤ 1e-9 (a tolerância que o projeto já usa, `experiencia_robustez.py:52`), e os inteiros coincidem;
    - «discrepância»: qualquer outro caso.
  - **C:** «IC estável à semente» se `ic95_sup` < 0 nas 20 sementes; caso contrário, «depende da semente em k de 20». É descritivo e não muda a leitura da P-05.
  - **D:** «coerente» se as 28 linhas cumprem (reais com |Δ| ≤ 1e-9, inteiros exatos); caso contrário, «incoerente em k linhas».
  - **Discrepâncias:** publicam-se e investigam-se. O `a8` não se ajusta até dar igual.
    - Se a investigação mostrar um desvio do próprio `a8` à definição registada aqui, corrige-se num commit próprio, que diz qual foi o desvio, e guardam-se as saídas de antes e de depois.
    - Se o erro for do sistema, o relatório diz que números mudam e quanto. A correção segue as regras do programa (teste visto a falhar e depois a passar, bateria completa, até 18/12 às 12h00); se não couber nesse prazo, fica declarada como limitação.
    - Os números publicados não são substituídos por esta verificação.
- **O que se publica:**
  - `docs/auditoria/evidencias/a8_*.csv`: uma linha por número verificado (valor no DW, valor recalculado e diferença máxima), o estado lido e as 20 sementes.
  - Uma linha no §8.5 e outra no F.6.
  - No ponto «Pré-registo interno» do §9.2.5, uma frase sobre o carimbo, que já é conhecido e não é resultado desta verificação. O PR #11, com o pré-registo P-04 a P-07, foi criado a 2026-12-10 às 18:33:58 UTC, na hora do servidor do GitHub. O repositório é privado, por isso não é um registo público. Foi antes do código da correção (commit `3aa22b5`, 18:39:37 UTC) e cerca de 2 h 18 min antes do arranque da execução só com a correção do Google Trends (`ctl.execucao` 92, às 20:51:44 UTC, no relógio do servidor do DW). São relógios diferentes, mas a margem é muito maior do que qualquer desvio plausível entre eles.
- **Exequibilidade (verificada a 2026-12-14, só leitura):**
  - `dw.fact_previsao` (nível produto) tem 9 435 linhas, só dos 4 cortes de 2019, com 1 885 valores reais por modelo e `execucao_id` 98 em todas (consulta). `valor_previsto` e `valor_real` são `double precision` (`database/dw/08_factos_analiticos.sql:69-70`).
  - `data_lancamento_ref` está preenchida nos 1 887 produtos avaliados (consulta; `database/dw/05_dimensoes.sql:77`).
  - `dw.fact_compra` tem as colunas `data_hora`, `unidades_fidelizadas` e `cliente_anomalo` (`information_schema`).
  - `ml.robustez_deteccao` tem 28 linhas, com `replicas` = 2 000 e `semente` = 0. `ml.avaliacao_deteccao` tem as variantes `oficial` (20 linhas), `retroativo_2018` (28, 7 modelos), `referencia_2019` (8) e `lancamento_mais_0` (20) (consulta).
  - A parte C é a mais pesada (21 × 2 000 réplicas de 4 WAPE com cerca de 500 produtos cada): deve levar alguns minutos.

### P-22 — Reprodução de raiz do sistema final num clone limpo, com critério de equivalência registado antes (E23)

**Estado:** registo de 2026-12-14. Feito **antes** de clonar e de criar as bases temporárias; a data do commit serve de prova. Publica-se seja qual for o resultado. Os números publicados não mudam por causa desta reprodução (ver «Se houver diferenças»).

- **Objetivo:** mostrar que o sistema final, a partir de um clone limpo e de bases vazias, seguindo o README, produz um DW, uma origem e uma base MongoDB iguais às principais, segundo um critério fixado antes de correr.
- **O que já se sabe e o que é novo:**
  - Já houve duas reproduções a partir de bases vazias, ambas do sistema de então:
    - a 31/10, em Linux, só da cadeia de dados e análise. Com `docs/auditoria/e2e/comparar.py`, 25 das 39 tabelas ficaram iguais e 14 diferentes, todas técnicas ou de histórico (`docs/validacao_e2e.md`, §4);
    - a 07–08/11, em Windows, num clone limpo e numa stack Compose isolada, com o Metabase (auditoria inicial, §3).

    Nenhuma incluiu o MongoDB, as experiências das reviews e de robustez, a H-02 nem as correções P-04 a P-07.
  - A lista fechada abaixo foi feita conhecendo essas 14 diferenças e as contagens atuais do DW principal. Por exemplo, `raw.reviews_amazon` tem 2 553 348 linhas: são duas extrações de 1 276 674 reviews, por causa do reprocessamento da P-07. Não é uma previsão cega, mas é uma regra fixada antes de ver o resultado desta execução.
  - **Novo:** o sistema final, incluindo a Fase 9 e as duas experiências, reproduzido de raiz e comparado tabela a tabela com as bases principais.
  - **O que não muda:** a máquina, os servidores (contentores) e o grupo são os mesmos. Não é uma reprodução «noutra máquina» nem «por outra pessoa», nem é independente. Essa linha da Tab. 8.11 continua por validar (ver a P-23, C14).
- **Desenho:**
  1. **Pré-condições.** Se uma falhar, não se começa, e regista-se porquê.
     - O commit fica fixado e registado (`git rev-parse HEAD`): é a ponta do ramo `excelencia`, depois do E01.
     - O clone é limpo e fica fora do OneDrive (por exemplo, `C:\e2e\zaza-AAAAMMDD`), com `git status` vazio.
     - Os SHA-256 de `database/dw/*.sql` no clone são iguais aos de `ctl.script_sql` no DW principal, ou seja, o esquema é o mesmo.
     - O clone tem um `.venv` novo, instalado com `pip install -r requirements.lock` (passo 1 do README). O `pip freeze` desse `.venv` e o do `.venv` principal guardam-se e comparam-se (descritivo).
     - Há pelo menos 12 GB livres no C:.
     - Tira-se a impressão digital das bases principais: contagem e soma de `hashtext` da linha inteira, por tabela, em `visuelle_origem`, `visuelle_dw` e `visuelle_dw_demo_inst`; contagem e SHA-256 por coleção na `reviews_amazon` do MongoDB. O `metabase_app` fica de fora, porque o Metabase escreve nela sozinho e nenhum passo desta reprodução lhe toca.
  2. **Bases temporárias nos mesmos servidores.**
     - Criam-se `visuelle_origem_e2e_AAAAMMDD` (servidor da origem) e `visuelle_dw_e2e_AAAAMMDD` (servidor do DW), com `CREATE DATABASE … OWNER origem` e `… OWNER dw`, depois de confirmar que não existem. No MongoDB, `MONGO_DB=reviews_amazon_e2e`.
     - O `.env` do clone é uma cópia do principal com estes três nomes e com `DADOS_ORIGEM_DIR` e `DADOS_REVIEWS_DIR` absolutos.
     - As mesmas variáveis definem-se também no ambiente, que se sobrepõe ao `.env` (`src/config.py:86`, `src/reviews/__init__.py:72`).
  3. **Guarda antes de cada passo** (`docs/auditoria/e2e-2026-12-XX/guarda.py`, ao estilo de `docs/auditoria/e2e/guarda.sh`). Confirma a raiz do projeto (o clone), o `current_database()` das duas ligações PostgreSQL, a base do MongoDB e as portas, e para se alguma não for a esperada. Regista o comando, o início, a duração, o código de saída e o pico de memória do processo, sem dependências novas (o `psutil` não está no `requirements.lock`).
  4. **Passos do README, um de cada vez, em primeiro plano, com a cache do WSL libertada.**
     - Correm-se:
       - os passos 1, 3, 4, 5 e 7;
       - o 6, sem a linha `--modo incremental`, que é para cargas seguintes;
       - o 8, incluindo `experiencia_robustez`;
       - o 10, incluindo `experiencia_reviews`, mas sem o `docker compose up` e sem a linha `--amostra 100`;
       - e `pytest -m unitario` (descritivo).
     - As duas linhas `criar_dw --atualizar` (`README.md:116`, `:143`) correm, e espera-se «nada a aplicar».
     - **Não se correm:** os comandos `docker compose` (passos 2, 9 e 10; ver «Desvios declarados ao README»), o Metabase (passo 9), os micro-lotes (11), a bateria com bases (12) e o relatório (13).
  5. **Verificadores nas bases temporárias:** `verificar_fase4`, `5`, `6` e `9`. Espera-se 30/30, 18/18, 13/13 e 14/14 (`docs/auditoria/2026-12-11-verificacao-final.md:67`).
  6. **Comparação.** Faz-se com `docs/auditoria/e2e-2026-12-XX/comparar.py` e `comparar_mongo.py`, só de leitura e fora de `src/`.
     - As sessões abrem com `transaction_read_only = on`, `extra_float_digits = 1`, `TimeZone = 'UTC'` e `DateStyle = 'ISO, YMD'`, para que cada valor tenha o mesmo texto nas duas bases.
     - Por tabela: contagem e soma de `hashtext(row(colunas de negócio)::text)`, como em `docs/auditoria/e2e/comparar.py:25`.
     - No MongoDB: contagem e SHA-256 dos documentos em JSON canónico, com as chaves ordenadas, por ordem de `_id`.
  7. **Fim.**
     - Tira-se de novo a impressão digital das bases principais.
     - Só depois de guardar o diagnóstico, apagam-se as bases temporárias (confirmando antes o `current_database()`) e os utilizadores da `reviews_amazon_e2e`.
- **Critério de equivalência (lista fechada, fixada agora):**

  | Grupo | Tabelas | Regra |
  |---|---|---|
  | Podem diferir (17) | `ctl.execucao`, `ctl.erro` e `ctl.quarentena_detecao` (histórico das execuções); `raw.loja`, `raw.produto`, `raw.produto_marco` e `raw.lancamento_produto_loja` (cópias versionadas: `src/main_etl.py:131-133`, `:201`); `raw.reviews_amazon` e `raw.produtos_amazon` (cópias das reviews por execução: `main_etl.py:558-566`); as 8 tabelas de `stg` (transitórias) | publica-se a contagem dos dois lados; não entram no critério |
  | Têm de ser iguais (33 no DW) | as 12 de `dw`; as 11 de `ml`; `ctl.watermark`, `ctl.regra_qualidade`, `ctl.quarentena`, `ctl.ficheiro_externo` e `ctl.script_sql`; `raw.compra_cliente`, `raw.reposicao`, `raw.venda_semanal_relatorio`, `raw.desconto_semanal` e `raw.gtrends_interesse` | contagem e soma de `hashtext` iguais |
  | Têm de ser iguais (origem) | as 9 tabelas do esquema `origem` | contagem e soma de `hashtext` iguais |
  | MongoDB | `reviews` e `produtos` têm de ser iguais; `cargas` pode diferir (um documento por carga, com a hora) | contagem e SHA-256 |

  - **Colunas técnicas, excluídas das tabelas que têm de ser iguais (lista fechada):**
    - `execucao_id`, em todas;
    - `ultima_execucao_id`, `quarentena_id`, `criado_em` e `ultima_detecao_em` (`ctl.quarentena`);
    - `atualizado_em` (`dw.dim_loja`, `dw.dim_produto` e `ctl.watermark`);
    - `recebido_em` e `copia_landing` (`ctl.ficheiro_externo`; o nome da cópia leva a data da extração, `src/etl/extratores/extract_gtrends.py:60`);
    - `aplicado_em` e `modo` (`ctl.script_sql`; no DW principal, os ficheiros 12 a 17 foram aplicados com `--atualizar`);
    - `importado_em` (`origem.importacao`).

    Todas as outras colunas contam.
  - Uma tabela que exista só numa das bases conta como diferença, salvo se estiver entre as que podem diferir. Uma tabela nova, criada entretanto por outro item, entra automaticamente nas que têm de ser iguais. As vistas não se comparam: são consultas sobre estas tabelas.
  - Não há tolerância numérica. Espera-se igualdade bit a bit, também nas colunas de vírgula flutuante (mesma máquina, mesmo `requirements.lock`, `random_state` fixo). Um só bit diferente num `double precision` conta como diferença.
  - Este critério completa o do plano, que não classificava cinco coisas: `ctl.ficheiro_externo`, as colunas `nome` e `sha256` de `ctl.script_sql`, as cinco tabelas `raw` de incrementos não versionados e `origem.importacao`. Ficam todas nas que têm de ser iguais, sem as colunas técnicas acima.
- **Desvios declarados ao README (fixados agora):**
  - Não se corre nenhum `docker compose` a partir do clone. O Compose usa o nome de projeto `visuelle` (`docker/docker-compose.yml:22`) e atuaria sobre os contentores principais. Por isso, esta reprodução **não testa** a criação dos contentores e dos volumes, nem o arranque do MongoDB.
  - As bases criam-se à mão. O `importar_origem` e o `criar_dw` só criam os esquemas numa base que já existe (`src/bootstrap/importar_origem.py:229-252`; `src/bootstrap/criar_dw.py:106-118`); no Compose, quem cria as bases é o contentor.
  - O `.env` é uma cópia do principal, e não do `.env.example`, porque as palavras-passe têm de ser as dos servidores em uso.
  - Os caminhos dos dados são absolutos.
  - Qualquer outro desvio fica no log da guarda.
- **Previsão:** «equivalente». Se houver diferenças, os lugares mais prováveis, ditos antes de correr, são três:
  - `ctl.quarentena`, se alguma linha depender da história do DW principal (todas as linhas foram criadas a 09/11, na construção do DW principal);
  - as tabelas `ml` com vírgula flutuante, se o `pip freeze` dos dois ambientes diferir;
  - as tabelas `raw` de incrementos, se alguma carga incremental no DW principal tiver repetido linhas.
- **Regra de leitura:**
  - **«Equivalente»:** todos os passos terminam com código de saída 0; os quatro verificadores dão os valores esperados; todas as tabelas que têm de ser iguais são iguais (DW, origem e MongoDB); e as impressões digitais das bases principais são iguais antes e depois.
  - **«Não equivalente»:** os passos terminam, mas pelo menos uma tabela que tem de ser igual difere, ou um verificador fica abaixo do esperado.
  - **«Interrompida no passo N»:** um passo falha por um defeito de código. Não se corrige o código no clone para continuar.
  - **«Inconclusiva»:** a impressão digital de uma base principal mudou durante a experiência. Publica-se como incidente, com a causa (identificada pelas linhas novas de `ctl.execucao`), e não se tira conclusão da comparação.
  - **Defeito do README** (instrução errada ou em falta): regista-se, segue-se a instrução correta, anotada como desvio, e o README corrige-se depois, num commit só de documentação. Não muda a leitura.
- **Se houver diferenças (procedimento fixado agora):**
  1. A lista publica-se tal como sai: o JSON e uma tabela em `docs/validacao_e2e.md`.
  2. Antes de apagar as bases, faz-se o diagnóstico por linha de cada tabela diferente, com um script só de leitura na mesma pasta: as linhas que só existem numa das bases (pela chave primária ou, sem ela, pela linha inteira) e, nas colunas `double precision`, a diferença máxima absoluta e relativa.
  3. A causa regista-se numa de cinco categorias: (a) história do DW principal; (b) ambiente Python diferente (`pip freeze`); (c) não determinismo numérico com os mesmos pacotes; (d) defeito de código; (e) por explicar. A categoria não muda a leitura.
  4. Os números publicados não são substituídos por esta reprodução.
     - Se uma tabela diferente alimentar números do relatório, o §8.6 e o §9.2.5 dizem quais são e quanto diferem na reprodução.
     - Só a categoria (d) leva a mudar código, e com as regras do programa: teste visto a falhar e depois a passar, bateria completa, até 18/12 às 12h00. Se não couber nesse prazo, fica como limitação.
     - Nunca se muda o critério, a lista fechada ou o DW principal para que a comparação passe.
- **O que se publica:**
  - Em `docs/auditoria/e2e-2026-12-XX/`: o commit; o log da guarda (comandos, durações, códigos de saída e memória); as saídas dos passos e dos verificadores; os dois `pip freeze`; as impressões digitais de antes e de depois; o JSON da comparação; e o diagnóstico, se houver.
  - Uma secção nova em `docs/validacao_e2e.md`.
  - No relatório: Tab. 8.11 e 8.13, §8.6, §9.2.5, cap10:30, Tab. 3.7, Resumo e Abstract, F.6 e H.2. (Nota de 2026-12-15, só de numeração, sem mudar a regra: no PDF de 14/12, a «Tab. 3.7» era a dos processos, mas a reprodução é o critério O8 da tabela dos objetivos (`tab-3-7`), que no PDF de 15/12/2026 é a Tabela 3.10; a decidir pelo grupo ao publicar. A F.6 passou a ser a da P-21, por isso o texto desta experiência vai para uma F.7 nova.)
  - No README, uma caixa de requisitos com o que se mediu (RAM, disco e tempo, com a data e a máquina) e com o caminho sem dados (só a bateria unitária).
  - A frase do relatório é «reprodução de raiz no computador do grupo, a partir de um clone limpo, em bases temporárias nos mesmos servidores».
- **Exequibilidade (verificada a 2026-12-14, só leitura):**
  - O DW principal tem 50 tabelas e 9 vistas (`information_schema`): 8 tabelas em `ctl`, 12 em `dw`, 11 em `ml`, 11 em `raw` e 8 em `stg`. A lista acima cobre as 50. A origem tem 9 tabelas.
  - `ctl.script_sql` tem 17 ficheiros: os 01 a 11 em `criacao` e os 12 a 17 em `atualizacao` (consulta). Num clone limpo, serão todos `criacao` (`criar_dw.py:41`).
  - Os utilizadores do MongoDB são criados na própria base (`src/bootstrap/configurar_mongo.py:21-27`, `:48`), por isso os da `reviews_amazon_e2e` não tocam nos da `reviews_amazon`.
  - O nome da fonte das reviews é fixo (`main_etl.py:485`), por isso `ctl.watermark` e `ctl.quarentena` não dependem do nome da base MongoDB.
  - Os papéis `origem` e `dw` são superutilizadores (`pg_roles`) e podem criar as bases. Os servidores estão no PostgreSQL 16.15.
  - Disco: o C: tinha 29 GB livres a 14/12. A reprodução precisa de cerca de 6 GB: origem 0,9 GB, DW 2,6 a 3 GB e MongoDB 1,1 GB (`README.md:84-85`).
  - Tempo estimado: cerca de 1 h a 1 h 30 min para os passos, pelas medições de 07/11 e de 10/12, e 20 a 30 min para as comparações.

### P-23 — Reprodução noutra máquina, por um membro do grupo, seguindo só o README (C14)

**Estado:** registo de 2026-12-14. Feito **antes** de pedir a reprodução; a data do commit serve de prova. Só se faz se um membro do grupo se oferecer até 16/12 e se terminar até 18/12 às 12h00. Se não, a limitação já declarada no §9.2.5 fica como está. Publica-se seja qual for o resultado. Não muda código nem números publicados.

- **Objetivo:** testar o README por alguém que não o usou para construir o sistema, noutra máquina, e fechar com evidência a linha «Reprodução noutra máquina, por outra pessoa» da Tab. 8.11, hoje «por validar» (`docs/relatorio/capitulos/cap8.typ:449`; também `cap8.typ:14`, `cap9.typ:152-157` e `cap10.typ:85`).
- **O que já se sabe e o que é novo:**
  - Todas as reproduções até hoje foram feitas pelo grupo, com apoio de IA: a de 31/10, no ambiente de desenvolvimento; a de 07–08/11 e a reexecução de 10/12, no computador do grupo (`cap9.typ:152-157`). O E23 (P-22) também corre no computador do grupo.
  - As contagens e os resultados de referência estão publicados: Anexo A (contagens de 11/12/2026) e P-04 a P-07.
  - **Novo:** outra máquina física e outra pessoa, que só tem o README do commit indicado, o formulário abaixo e os dados.
  - **Limites:** quem reproduz é membro do grupo e pode conhecer o sistema. Por isso escreve-se sempre «reprodução por um membro do grupo, na sua máquina, seguindo o README», e **nunca** «independente» nem «externa». O nome da pessoa não aparece no relatório.
- **Desenho:**
  - **Quem:** um membro do grupo, na sua própria máquina, que não tenha participado nas execuções de referência. O formulário regista se participou na escrita do README e se já tinha instalado o sistema.
  - **O que recebe (e nada mais):**
    - acesso ao repositório, que é privado, no commit indicado, com o SHA registado antes de começar: a ponta do ramo `excelencia`, ou o `main` depois de integrados os PR;
    - os CSV do Visuelle 2.0: a cópia do grupo, só dentro do grupo, ou a do formulário oficial;
    - os dois ficheiros das Amazon Reviews 2023, do URL oficial (`data/sources/README.md`);
    - este formulário e o script de contagem.

    A integridade dos dados confirma-se pelo próprio sistema: `integridade verificar` para os 5 CSV e o manifesto das reviews no `importar_reviews`. Não há chamadas nem ajuda em direto. Pode fazer-se uma pergunta, mas conta como desvio.
  - **Âmbito obrigatório:** os passos 1 a 8 e 10 do README, com a stack Docker da própria máquina; `verificar_fase4`, `5`, `6` e `9`; `pytest -m unitario`; e o script de contagem.
  - **Âmbito opcional,** reportado à parte: o passo 9 (Metabase; `verificar_fase7`, esperado 13/13); o passo 11 (micro-lotes: códigos de saída e durações); a bateria com bases (por omissão, `completo` e `lento`).
  - **Script de contagem** (`docs/auditoria/reproducao-membro-2026-12-XX/contar.py`, só de leitura, versionado no commit indicado). Imprime e grava em JSON:
    - as 32 contagens do critério;
    - as 7 leituras de `ml.robustez_leitura`;
    - as WAPE médias do M0 e do M2 em 2019 e o IC de M2 − M0;
    - a impressão digital das tabelas de negócio, com as colunas técnicas excluídas na P-22 (E23). Em `dw.fact_previsao`, `ml.comparacao_atributo` e `ml.comparacao_reviews`, também por modelo.
- **Critério de sucesso** (fixado agora; têm de se cumprir os quatro):
  1. **Verificadores:** `verificar_fase4` 30/30, `verificar_fase5` 18/18, `verificar_fase6` 13/13 e `verificar_fase9` 14/14.
  2. **Contagens:** as 32 iguais às do Anexo A (`docs/relatorio/anexos/A.typ`, contagens de 11/12/2026, que coincidiam com o DW principal a 14/12):
     - origem: `cliente` 665 285; `compra_cliente` 3 184 162; `desconto_semanal` 1 282 200; `importacao` 4; `lancamento_produto_loja` 106 850; `loja` 129; `produto` 5 577; `reposicao` 949 766; `venda_semanal_relatorio` 1 282 200;
     - `dw`: `dim_atributo` 98; `dim_data` 2 922; `dim_loja` 129; `dim_modelo` 26; `dim_produto` 5 579; `fact_compra` 3 150 684; `fact_interesse_pesquisa` 21 120; `fact_opiniao_atributo` 6 433; `fact_previsao` 56 881; `fact_relatorio_vendas` 1 280 416; `fact_reposicao` 939 678; `fact_tendencia_atributo` 13 685;
     - `ml`: `antecedencia_deteccao` 5; `avaliacao_deteccao` 76; `comparacao_atributo` 126; `comparacao_reviews` 108; `curva_espera_deteccao` 70; `painel_par_semana` 4 521 954; `persistencia_alertas` 8; `robustez_deteccao` 28; `robustez_leitura` 7; `sensibilidade_par_ativo` 9; `variaveis_produto_d14` 5 577.

     As contagens de `raw`, `stg` e `ctl` ficam de fora, porque dependem da história de cada DW (por exemplo, `raw.reviews_amazon` tem duas extrações no DW principal).
  3. **Testes unitários:** `pytest -m unitario` sem falhas. Regista-se o número de testes e compara-se com o que o README desse commit indica.
  4. **Grandezas de referência,** que não dependem do ETS:
     - as 7 leituras de `ml.robustez_leitura`, com o mesmo texto: H1 2018 «confirmada»; H2 2018 «refutada»; P-04 2019 «sem ganho consistente», nas duas linhas; P-05 2019 «mantém-se»; P-06 log-linear «bate», em 2018 e em 2019;
     - a WAPE média de 2019 do M2 (0,426) e do M0 (0,490) e o IC de M2 − M0 ([−0,097; −0,041]), arredondados à 3.ª casa decimal.

  A impressão digital é **descritiva**: por tabela, «igual» ou «difere» face ao DW principal. Pode diferir nas linhas do `A_ETS`, porque o ETS difere na 3.ª casa decimal entre plataformas (`cap9.typ:120`). Nenhuma grandeza do critério depende do ETS.
- **Formulário de registo** (`docs/auditoria/reproducao-membro-2026-12-XX/registo.md`, preenchido durante a reprodução). Nos caminhos, o nome de utilizador troca-se por `<utilizador>`; não se registam o nome da pessoa nem o da máquina.
  - **A. Antes de começar:**
    - data e hora de início (UTC) e `git rev-parse HEAD` (tem de ser o SHA indicado);
    - participou na escrita do README ou nas execuções de referência? (sim/não) Já tinha instalado o sistema? (sim/não; quando);
    - sistema operativo e versão, processador (modelo e núcleos), RAM e disco livre (GB);
    - versões do Docker Desktop, do Python e do Git, e memória atribuída ao Docker/WSL2;
    - de onde vieram os CSV e os ficheiros das reviews.
  - **B. Um registo por comando do README:** passo; comando tal como foi corrido; início; duração (s); código de saída; desvio (sim/não); tipo de desvio (1 a 5, abaixo); descrição, ou a pergunta e a resposta.
  - **C. Resultados:**
    - as saídas completas dos quatro verificadores;
    - o resumo do `pytest -m unitario` (aprovados, falhados e ignorados);
    - o JSON do script de contagem;
    - os opcionais (`verificar_fase7`, micro-lotes, bateria com bases);
    - o disco livre no fim e o tempo total.
  - **D. Desvios e sugestões para o README,** numerados.
  - **E. Declaração:** «Segui só o README do commit indicado e este formulário; todas as ajudas estão em B e D.»
- **Regra para defeitos e desvios (fixada agora).** Quem reproduz não altera código. No `.env`, só muda os valores que o README manda ajustar (caminhos, portas e palavras-passe).
  1. **Defeito do README ou da documentação** (instrução errada, em falta ou fora de ordem; pré-requisito, tempo ou memória não indicados): regista-se. O README corrige-se depois da reprodução, num commit só de documentação, com remissão para o registo. Não obriga a repetir a reprodução.
  2. **Defeito de código não bloqueante** (o passo termina e o critério cumpre-se, mas há um comportamento errado, como uma mensagem, um aviso ou um tempo excessivo): declara-se como limitação no §9.2.5. Não se corrige nesta reprodução.
  3. **Defeito de código bloqueante** (um passo falha e o README não tem contorno): a reprodução para nesse passo. A correção só entra com as regras do programa: teste visto a falhar e depois a passar, bateria completa, até 18/12 às 12h00.
     - Se entrar, a reprodução retoma no passo que falhou, num commit novo registado no formulário, e o resultado reporta as duas partes.
     - Se não entrar, a leitura é «não reproduzida», e o defeito fica como limitação.
  4. **Problema do ambiente da máquina** (pré-requisito do README não cumprido, porta ocupada, antivírus, falta de memória): regista-se. Se o README não disser como o resolver, é também do tipo 1.
  5. **Pergunta a quem conhece o sistema:** conta sempre como desvio e regista-se com a resposta. Se a resposta não estiver no README, é também do tipo 1.
- **Previsão:** o critério cumpre-se. Aparecem desvios do tipo 1, porque o README não indica a RAM nem o tempo total (`README.md:81-86`). O âmbito obrigatório leva 3 a 5 h num portátil.
- **Regra de leitura:**
  - **«Reproduzida seguindo só o README»:** critério cumprido, sem nenhum desvio. Na Tab. 8.11, a linha passa a «validada».
  - **«Reproduzida com desvios»:** critério cumprido, com desvios dos tipos 1, 2, 4 ou 5, todos listados. Na Tab. 8.11: «validada, com desvios ao README», com remissão.
  - **«Não reproduzida»:** alguma parte do critério falha, ou há um defeito bloqueante sem correção. A linha fica «por validar», com uma nota do que falhou.
  - **«Não feita»:** ninguém disponível até 16/12, ou sem conclusão até 18/12 às 12h00. Nada muda no relatório.
  - O âmbito opcional reporta-se à parte e não muda a leitura.
- **O que se publica:**
  - O formulário preenchido, os logs e o JSON, em `docs/auditoria/reproducao-membro-2026-12-XX/`.
  - No relatório: a linha da Tab. 8.11, uma alínea nova no §8.6 (com a máquina e os tempos), `cap8.typ:14`, o 1.º ponto do §9.2.5 e `cap10.typ:85`.
  - No README: as correções dos defeitos do tipo 1 e os tempos medidos nesta máquina, ao lado dos do E23 (P-22).
- **Exequibilidade (verificada a 2026-12-14):**
  - As 32 contagens do Anexo A (`A.typ:17-148`, `:162-406` e `:662-679`) coincidem com as do DW principal (consulta de 14/12).
  - As 7 leituras e as WAPE médias (0,426 e 0,490) estão no DW (consulta).
  - Os valores esperados dos verificadores vêm de `docs/auditoria/2026-12-11-verificacao-final.md:67`.
  - O grupo tem de decidir, fora deste registo: o acesso ao repositório privado (ou um `git bundle`), o commit a indicar e quem se oferece, até 16/12.
  - O `contar.py` tem de estar no commit indicado antes de começar.

**Resultado (2026-12-19; o registo acima fica como foi escrito):** correu a 19/12/2026, das 11:30 às 13:55 UTC, por um membro do grupo, na sua máquina (Windows 11, Intel Core i9-14900HX, 29,7 GB de RAM), no commit `e23624a` (15/12/2026). Leitura **«reproduzida com desvios»**.
- **Critério:** cumprido nas quatro partes. Verificadores 30/30, 18/18, 13/13 e 14/14; 32 de 32 contagens; `pytest -m unitario` com 587 aprovados, 0 falhados e 2 ignorados (Typst e pandoc em falta); 10 de 10 grandezas de referência.
- **Impressão digital (descritiva):** 31 tabelas iguais e 6 diferentes. Diferem as previsões de todos os modelos ajustados ao nível do atributo (menos o `A_B0_PURO`), as duas comparações desses modelos e três tabelas que não dependem delas (avaliação e robustez da deteção, sensibilidade do par ativo), sem diferença à precisão impressa; as dos 5 modelos de produto são iguais. Nos ganhos e IC impressos, só o ETS na categoria muda na 3.ª casa decimal (6 dos 9 números da sua linha na Tabela 7.10, em 1 ou 2 unidades); as outras colunas das Tabelas G.1 a G.8 não se compararam. O DW principal a 19/12 continua igual à referência nas 37 tabelas.
- **Desvios ao README:** tipos 4 e 1 (com a saída redirecionada para `Tee-Object`, o `experiencia_robustez` falhou duas vezes com `UnicodeEncodeError`, depois de gravar os resultados; resolvido com `PYTHONUTF8=1` na sessão, sem mudar código nem o `.env`) e tipo 2 (comandos que imprimem carateres fora de cp1252 sem configurar a saída). Nenhum classificado como tipo 3 (a leitura mais estrita, que o contaria como tipo 3 e daria «não reproduzida», está em `resultados.md`, §6; o guia mandava parar no passo que falhou, e não se parou).
- **Desvios a este registo:** terminou a 19/12, depois do prazo de 18/12 às 12h00, e sem oferta registada até 16/12 (pela letra da regra de leitura, seria «não feita»; o grupo leu o resultado porque o pedido e o novo prazo, 19/12 às 20h00, foram fixados na noite de 18/12, já depois do prazo registado, mas antes de qualquer resultado, e o grupo não classifica nenhum defeito como tipo 3); reproduziu-se o `e23624a`, e não a ponta do ramo (25 commits depois, sem mudanças de código nos passos reproduzidos); quem reproduziu recebeu também uma mensagem do grupo com a ordem dos comandos e o que esperar; o formulário chegou sem as secções D e E (a declaração E foi registada pelo grupo depois da entrega, e não por quem reproduziu), com a linha 22 de B repetida e sem a linha 25.
- **Previsão:** o critério cumpriu-se, como previsto; o tipo 1 apareceu, mas pela codificação da saída, e não pela RAM nem pelo tempo, que o README do `e23624a` já indicava; o âmbito obrigatório levou 2 h 25 min de relógio (cerca de 45 min de execução), abaixo das 3 a 5 h previstas.
- **Publicado:** `docs/auditoria/reproducao-membro-2026-12-16/` (formulário preenchido, logs, JSON e `resultados.md`); README (saída em UTF-8, requisitos medidos e notas nos passos 10 e 12); relatório (tabela «Estado da construção e da validação», §8.6, «Limitações da validação», cap. 10, objetivo O8, conformidade, Resumo e Abstract, Anexo H).

---

## P-24 — Esquema conceptual em DFM (notação de Golfarelli, das aulas) para os 7 factos

**Estado:** proposta e aprovação do grupo a 2026-12-20 («os 7 factos», seguindo o artigo que o docente disponibilizou). Implementada no mesmo dia, no ramo `dfm-golfarelli`.

- **O quê e porquê:** nas aulas usou-se o *Dimensional Fact Model* (Golfarelli, Maio & Rizzi, 1998). O relatório só tinha o nível lógico (os quatro passos de Kimball, a matriz de barramento e a estrela). Acrescenta-se o nível conceptual: um esquema de factos por grão, com o método do §5 do artigo, e a ponte para a estrela.
- **Alternativas:** (a) **não fazer**: a estrela e a tabela de aditividade do Anexo A (A.4) já dizem o essencial, mas o relatório não usaria a notação das aulas, e a aditividade e as hierarquias ficariam só em texto; (b) só os três factos internos: menos trabalho, mas deixava de fora os factos onde o DFM mais acrescenta (reviews, tendência e previsão); (c) **os 7 factos** (escolhida): 8 esquemas, porque `fact_previsao` tem dois grãos.
- **Impacto e esforço:** um dia de trabalho (20/12/2026); três figuras e duas subsecções no cap. 5; referência, sigla, conformidade, Tabela 4.4 e nota no ADR-0002. O modelo lógico, as tabelas e os resultados não mudam. Os esquemas são uma reconstrução, desenhada depois da implementação, e o relatório di-lo.
- **Como se testa:** cada elemento dos esquemas tem evidência no DDL e em consultas só de leitura ao DW (unicidade dos padrões dimensionais, arcos opcionais, convergência, dependências entre colunas), e a compilação do relatório com `python -m src.utils.relatorio verificar` sem falhas.

---

## Decisões da auditoria aprovadas pelo grupo (2026-11-08)

Detalhe das opções na secção 9 de `docs/auditoria/2026-11-08-auditoria-inicial.md`. Cada decisão estrutural aprovada dá origem a um ADR antes de ser implementada (os rascunhos estão em `docs/auditoria/adr-rascunhos/`).

**Atualização de 2026-11-09:** D-10 confirmada; P-01 com MongoDB (ADR-0019); as tarefas passam a ser do grupo, sem responsáveis por membro; as duas tarefas de severidade Alta (C2a-01 e N-01) foram autorizadas e iniciadas.

**Atualização de 2026-11-11:** a D-01b fica fechada como «não fazer». Os ADR-0003, ADR-0014 e ADR-0018 foram aceites, revistos com as decisões já feitas. A retenção da `raw` e os pedidos de eliminação ficam como proposta para produção (P-03, RC8). A D-04 está aplicada à interface (ADR-0017).

| Decisão | Opção aprovada | Próxima ação |
|---|---|---|
| D-01a | Fonte semiestruturada: reviews Amazon_Fashion com MongoDB (P-01) | ADR-0019 aceite e implementado a 2026-11-09 (`docs/fase9_reviews.md`); amostra de correspondências validada a 2026-11-10 (precisão de 96 %) |
| D-01b | Imagens do Visuelle como fonte não estruturada (prioridade 2) | **fechada a 2026-11-11: não fazer** (ADR-0003). O enunciado já está cumprido com fontes de três naturezas, e o tempo que resta vai para o relatório e para a defesa. O `caminho_imagem` fica como metadado |
| D-02 | Velocidade demonstrada em micro-lotes com o ETL existente (data de referência a avançar), sem Kafka | feito a 2026-11-10 (Fase 10, `docs/fase10_microlotes.md`): `src/main_microlotes.py` numa base de demonstração separada; um lote de uma semana demora cerca de 93 s com as tendências (17–28 s de ETL) e 182 s com a deteção (52 s, 13–14 s e 232 s na execução final de 2026-12-10, §4.1); dashboard «Micro-lotes» no Metabase; tabela dos 5 V em `docs/enquadramento_5v.md`; ADR-0005 aceite. Texto no cap. 1 (§1.4) e no cap. 7 (§7.12) |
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
