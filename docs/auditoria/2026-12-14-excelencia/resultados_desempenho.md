# P-20 (E27) — Desempenho das consultas e tamanho por camada: resultados

Experiência pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)», registo
P-20, de 2026-12-14, commit `8abf2e7`). É só de leitura: a única exceção são os reinícios do contentor do DW nas
medições a frio. Script e evidências em `docs/auditoria/desempenho-2026-12-15/`, como o registo pede
(`docs/auditoria/desempenho-2026-12-XX/`). Este ficheiro fica junto dos outros resultados do programa de excelência.

## Estado antes de correr

Este bloco foi escrito e registado no Git antes de qualquer medição de tempos, antes de qualquer `EXPLAIN` e antes de
escrever o script. Até aqui só se leram, para conferir o ambiente, a configuração do PostgreSQL (`SHOW`), os papéis,
a lista de bases, os índices de `origem.compra_cliente`, os tamanhos das tabelas `raw` (já publicados no registo), a
definição de cache do Metabase e a lista dos dashboards e cartões pela API (só `GET`, sem executar cartões).

Estado conferido a 2026-12-15, cerca das 13:00 UTC, na raiz do *worktree* do ramo `exp-desempenho` (commit `e23624a`):

- PostgreSQL 16.15 nos dois servidores; no DW, `shared_buffers` = 128 MB, `work_mem` = 4 MB, `jit` = on,
  `max_parallel_workers_per_gather` = 2 (os valores do registo; voltam a ler-se no dia, dentro do script).
- Papel `metabase_leitura` com `default_transaction_read_only=on`, `statement_timeout=120s` e `search_path=dw`.
- Metabase v0.58.38, com `enable-query-caching` = false e sem estratégias de cache (`GET /api/cache` vazio). Coleção
  principal com 7 dashboards e 49 cartões.
- Contentores `visuelle-postgres_dw-1`, `visuelle-postgres_origem-1`, `visuelle-mongo_reviews-1` e
  `visuelle-metabase-1`, todos «healthy». O do DW pára com `SIGINT` (paragem rápida do PostgreSQL).
- Na origem, o único papel de utilizador é `origem`: o papel só de leitura do E51 não existe, e o `.env` não define
  `ORIGEM_LEITURA_USER`.
- A lista de supressão (`data/privado/supressao_titulares.csv`) não existe: a extração de talões não exclui clientes.
- Máquina sossegada: nenhum processo `python` a correr e nenhuma sessão ativa nas bases além das do Metabase.

### Decisões de interpretação, tomadas antes de medir

Nenhum destes pontos muda o desenho registado: são leituras de passagens que o registo deixa abertas, pormenores de
formato ou desvios declarados aqui, antes de qualquer número.

1. **As 47 consultas registadas.** Hoje há 49 blocos em `database/queries/01_*.sql` a `07_*.sql`. O registo conta 47
   (8 + 10 + 6 + 5 + 5 + 9 + 4). Os 2 a mais são `a_monitorizacao` (04) e `q_execucoes_a_rever` (06). Entraram no
   commit `0d35530`, num ramo que o registo (`8abf2e7`) não incluía, e a contagem por ficheiro sem eles dá os 47 do
   registo. Medem-se os 47, pela ordem dos ficheiros. Depois, com o mesmo protocolo, medem-se os 2 novos, rotulados
   «acréscimo descritivo». Não entram em nenhuma contagem nem leitura: classes, H1, escolha dos planos. **Desvio sem
   efeito na leitura.**
2. **O SQL medido é o de hoje.** Depois do registo, o SQL de vários blocos mudou (ordenação pelo alerta, colunas
   novas; commits `0d35530`, `35c28d7` e `6183ea5`), e o script 18 substituiu a `dw.vw_loja_semana` com uma
   coluna nova (`database/dw/18_operacao_monitorizacao_e_lojas.sql:117`). O registo cita a versão do script 15
   (`15_vista_loja_semana.sql:17-65`). As CTE `taloes` e `reposicoes`, usadas duas vezes cada, continuam lá. Mede-se
   o SQL dos ficheiros no commit `e23624a`, que é o que o Metabase tem provisionado. O script confirma que o SQL de
   cada cartão no Metabase (`dataset_query.native.query`) é igual ao do ficheiro. Se algum diferir, diz-se.
3. **Valores dos filtros (caminho SQL).** Para cada cartão, cada variável recebe o valor por omissão do filtro do
   dashboard ligado à mesma variável ou, se não houver, o de `FILTROS[variavel]`. É a regra de `_etiquetas`
   (`src/metabase/provisionar.py:213-228`; o registo cita `:201-226`, que inclui `_parametro`), com os filtros de
   `src/metabase/dashboards.py:24-47`. Os filtros de data passam como `datetime.date`, como nos testes da Fase 7. Uma
   variável sem valor por omissão fica sem valor, e o seu bloco opcional sai (`renderizar`). Assim, no dashboard 4,
   `horizonte` fica sem valor (filtro `horizonte_opcional`); no dashboard 3, vale 1.
4. **Tempo de SQL.** É o tempo de `consultas.executar`, medido com `time.perf_counter`, do `execute` ao fim do
   `.all()`. A ligação abre-se antes, por isso a ligação e o `pool_pre_ping` ficam de fora. O frio e as 5 execuções a
   quente correm na mesma ligação, uma a seguir à outra, numa transação que no fim se desfaz (`ROLLBACK`).
   - **A frio:** o script corre `docker restart visuelle-postgres_dw-1` (o comando do registo) e consulta
     `docker inspect` de 0,5 em 0,5 s até o estado ser «healthy». Depois abre a ligação, com novas tentativas até
     60 s, e regista o tempo do reinício.
   - **Falhas:** um erro, incluindo o limite de 120 s, fica registado na linha da consulta. As execuções seguintes
     tentam-se na mesma.
   - **Cache do sistema operativo:** não se liberta a cache do WSL. O registo diz que a cache do sistema operativo
     (VM do Docker) «não é controlada nem libertada».
5. **Tempo pela API.**
   - **Relógio do cliente:** vai de imediatamente antes do pedido HTTP até ao corpo da resposta estar todo lido,
     antes de descodificar o JSON. O `running_time` (ms) vem da resposta.
   - **Classe de cada cartão:** pela mediana do relógio do cliente, que é o tempo que o utilizador espera (os limites
     de Nielsen são de tempo de resposta percebido). As classes pelo `running_time` publicam-se à parte, só como
     descrição.
   - **API − SQL:** mediana do relógio do cliente menos mediana do SQL a quente.
   - **Ordem e parâmetros:** dashboards por nome e cartões pela ordem da API, como em `provisionar.verificar`
     (`provisionar.py:420-443`). Só a coleção principal, sem a dos micro-lotes. Os parâmetros são os valores por
     omissão do dashboard ligados ao cartão, como em `verificar`. Há 1 execução de aquecimento, que não conta, e 5
     execuções medidas.
   - **Cache e sessão:** regista-se o campo `cached` de cada resposta. A sessão é do administrador do `.env`
     (`POST /api/session`). O Metabase grava a sessão e o registo das execuções (`query_execution`) na sua base,
     `metabase_app`, como já acontece com `provisionar --verificar`. Não são tabelas do projeto.
   - **Limite de linhas:** regista-se o `data.rows_truncated` de cada resposta e os valores das definições
     `unaggregated-query-row-limit` e `aggregated-query-row-limit`. A validação cruzada passa se as linhas pela API
     forem iguais às do SQL ou, quando a resposta vem truncada, iguais ao limite e menos do que as do SQL.
6. **Ordem das fases** (uma só execução):
   - (0) máquina, configuração, definições do Metabase e resumo MD5 antes;
   - (1) SQL a frio e a quente, primeiro os 47 e depois os 2 do acréscimo;
   - (2) planos;
   - (3) API;
   - (4) tamanhos;
   - (5) resumo MD5 depois e `ctl.execucao`.

   No fim, à parte, corre `python -m src.utils.relatorio verificar`. Antes de medir, há um **ensaio de canalização**
   (`--ensaio`): corre as fases 0, 1, 3, 4 e 5, mas a 1 e a 3 só com os 2 cartões do acréscimo. Corre também o plano
   de um desses 2 e, na origem, só a leitura do *watermark*, sem `EXPLAIN`. A saída do ensaio vai para uma pasta
   temporária e não se publica. Serve só para apanhar erros de código antes da execução que conta.
7. **Planos** (`EXPLAIN (ANALYZE, BUFFERS)`, formato de texto, com o papel `metabase_leitura` e os mesmos valores dos
   filtros):
   - **Quais:** as 3 consultas, entre as 47, com a maior mediana a quente do tempo de SQL (empates pela ordem dos
     ficheiros), e a `l_serie` (a primeira de `07_lojas.sql`) se nenhuma das 3 ler a `dw.vw_loja_semana` (o texto
     `vw_loja_semana` no SQL).
   - **Frio e quente:** para cada uma, reinício do DW como no ponto 4, um `EXPLAIN` a frio e logo a seguir um a quente,
     na mesma ligação. Ficam em `planos/<chave>_frio.txt` e `planos/<chave>_quente.txt`.
   - **CTE:** escreve-se «materializada» só se algum nó dos planos (frio ou quente) das consultas que leem a
     `dw.vw_loja_semana` começar por `CTE Scan on taloes` ou `CTE Scan on reposicoes`. Senão, escreve-se que as CTE
     ficam integradas no plano.
   - **Causa para o ADR-0020:** vem do plano a quente da consulta da vista com a maior mediana de SQL a quente, entre
     as que têm plano (empates pela ordem dos ficheiros).
   - **Tempo exclusivo,** definido agora:
     - tempo inclusivo de um nó = `actual time` final × `loops`; nos nós abaixo de um `Gather` ou `Gather Merge`,
       divide-se ainda por (`Workers Launched` + 1), os processos que correm o nó;
     - um nó `never executed` vale 0;
     - tempo exclusivo = inclusivo menos os inclusivos dos filhos diretos, incluindo `InitPlan` e `SubPlan` mas sem as
       CTE. O tempo de cada CTE desconta-se dos nós `CTE Scan` que a leem, por ordem do plano, cada um até ao seu
       inclusivo;
     - valores negativos passam a 0;
     - o nó escolhido é o de maior tempo exclusivo (empates: o primeiro no plano), com o nome como aparece no plano (o
       texto antes de `(cost=`).

     O tempo do JIT não pertence a nenhum nó: publica-se ao lado, com o tempo de execução.
8. **Extração de talões (H2).**
   - **Utilizador:** na origem não há papel só de leitura (ver acima), por isso usa-se `ORIGEM_USER`. A primeira
     instrução da transação é `SET TRANSACTION READ ONLY`, como no ETL.
   - **SQL:** sem lista de supressão, o SQL é igual ao do registo (`extract_origem.py:101-104` em `8abf2e7`; hoje
     `:105-110`). O script monta-o com `_janela` importada do próprio módulo e com `cursor.mogrify`, como
     `_copiar_para_dataframe`, por isso os valores entram como literais. O `EXPLAIN` é do `SELECT`: o ETL envolve-o em
     `COPY (…) TO STDOUT`, que usa o plano da mesma consulta.
   - **Janelas:** o *watermark* semanal é `max(data_hora)` de `origem.compra_cliente` com `data_hora < '2019-11-25'`,
     lido na mesma transação, e a referência é 2019-12-02. A carga inicial tem *watermark* nulo e referência
     2020-02-24.
   - **Frio e quente:** há 2 execuções por janela (semanal, semanal, inicial, inicial). O registo só admite reinícios
     do contentor do DW, por isso a origem não se reinicia. A 1.ª execução não é «a frio» no sentido do registo:
     chama-se «1.ª execução». **Desvio declarado,** sem efeito em H2, que lê a forma do plano.
   - **Regra:** a extração semanal usa o índice se um nó começar por `Index Scan using ix_compra_data_hora`,
     `Index Scan Backward using ix_compra_data_hora` ou `Bitmap Index Scan on ix_compra_data_hora`. A carga inicial
     lê a tabela inteira se um nó contiver `Seq Scan on compra_cliente`. Conta também o `Parallel Seq Scan`, que lê a
     tabela inteira repartida pelos processos. Cada condição tem de se ver nas duas execuções da janela. H2
     confirma-se só com as duas condições.
9. **Tamanhos.**
   - **Bases:** `pg_database_size` das 4 bases do registo. Os esquemas e as tabelas de `visuelle_dw` leem-se com o
     utilizador `dw`, numa transação só de leitura.
   - **Soma por esquema:** `pg_total_relation_size` (com índices e TOAST) das relações `relkind` em `r`, `m` e `p`,
     sem `relisshared`, em todos os esquemas, incluindo os catálogos e os temporários. As tabelas TOAST e os índices
     não se contam à parte, porque já estão no total da tabela.
   - **Por tabela:** também `pg_table_size` (dados com TOAST) e `pg_indexes_size`.
   - **Resíduo:** `pg_database_size` − soma por esquema, aceite se |resíduo| ≤ 0,5 %.
   - **Camadas das entradas:** a «`raw` dos CSV» são as tabelas `raw` exceto `raw.reviews_amazon` e
     `raw.produtos_amazon`; a «`raw` das reviews» são essas duas.
   - **MongoDB:** `dbStats` (escala 1) de `reviews_amazon`, com o utilizador de leitura.
   - **Bytes das entradas:** a soma da coluna `bytes` de cada manifesto tem de dar 154 452 661 B e 516 724 563 B, e o
     tamanho de cada ficheiro em disco (`DADOS_ORIGEM_DIR` e `DADOS_REVIEWS_DIR`) tem de ser igual ao do manifesto.
   - **Unidades:** publicam-se os bytes e os MB binários (2^20 B), como o `pg_size_pretty` e a Tab. 1.3. As entradas
     aparecem também em MB decimais, como no registo.
   - **Decomposição para a explicação:**
     - linhas por `execucao_id` em cada tabela `raw`. As tabelas de cópias por execução são as do critério da P-23
       (`docs/ideias.md:830`): `raw.loja`, `raw.produto`, `raw.produto_marco`, `raw.lancamento_produto_loja`,
       `raw.reviews_amazon` e `raw.produtos_amazon`;
     - a soma de `pg_indexes_size` por esquema;
     - o total de `ml.painel_par_semana`.

     Só contagens e bytes medidos: não se reparte o tamanho das cópias em bytes.
10. **Resumo MD5.** É o comando da P-21 (`resultados_a8.md`, «Resumo MD5»): `count(*)` e
    `md5(coalesce(string_agg(x::text, E'\n' ORDER BY x::text), ''))` das 8 tabelas das regras comuns, mais
    `ctl.execucao`, que o registo manda conferir. Também se regista o `max(execucao_id)` de `ctl.execucao`. O resumo
    global é o MD5 das linhas `tabela\tlinhas\tmd5`. Lê-se antes (fase 0) e depois (fase 5), numa transação
    `REPEATABLE READ READ ONLY`. Os dois resumos têm de coincidir. Na origem, só a contagem de
    `origem.compra_cliente`, antes e depois.
11. **Texto a publicar** (fixado agora; o script preenche só os números e os nomes). As durações escrevem-se com 2
    algarismos significativos, e as razões e os fatores com 1 casa decimal.
    - **RO5 (`cap4.typ:213`):** «Desempenho medido a {data}, num portátil (Intel Core i7-1065G7, 4 núcleos e 8 processadores lógicos,
      31,6 GB de RAM, Windows 11, Docker Desktop {versão} com {memória da VM} GiB para a VM): dos 47 cartões
      registados dos dashboards, a quente e pela API do Metabase (mediana de 5 execuções, relógio do cliente), {n1}
      respondem em 1 s ou menos, {n2} em mais de 1 s e até 10 s, e {n3} em mais de 10 s (limites de tempo de
      resposta de Nielsen, 1993). São tempos de ordem de grandeza, de uma máquina e de uma data, e não se comparam
      entre máquinas.»
    - **H1:** se {n3} = 0: «H1 confirmada: todos os cartões respondem em 10 s ou menos.» Se {n3} > 0: «H1 refutada:
      {cartões, cada um como "dashboard · título (mediana s)"} ficam acima de 10 s e entram no cap. 8 como
      limitação.»
    - **Cap. 8,** só se {n3} > 0: «Limitação medida (P-20, {data}): {cartões} demoram mais de 10 s a quente pela API
      do Metabase. Não se reescreveu a vista nem se retiraram índices.»
    - **Frio:** «A frio (primeira execução depois de reiniciar o contentor do DW, sem controlar a cache do sistema
      operativo), a razão entre o tempo a frio e a mediana a quente vai de {mín} a {máx} nas 47 consultas (mediana
      {med}); o valor de cada consulta está no Anexo H.»
    - **API − SQL:** «O custo do Metabase (mediana pela API menos mediana em SQL, a quente) vai de {mín} a {máx} s
      nos 47 cartões (mediana {med} s); o valor de cada cartão está no Anexo H.»
    - **CTE:**
      - se a regra do ponto 7 der «materializada»: «Na `dw.vw_loja_semana`, a(s) CTE {lista} fica(m) materializada(s):
        o plano mostra `CTE Scan` em {lista}.»
      - senão: «Na `dw.vw_loja_semana`, o plano não mostra `CTE Scan` em `taloes` nem em `reposicoes`: as CTE ficam
        integradas no plano.»
    - **ADR-0020 (nota datada):** «Nota de {data} (P-20): medido a quente com `EXPLAIN (ANALYZE, BUFFERS)`, a
      consulta `{chave}` («{título}») executa em {t} ms. O nó com o maior tempo exclusivo é «{nó}», com {x} ms ({p} %
      do tempo de execução).»
    - **H2:**
      - se as duas condições se virem: «A extração semanal de talões (janela do lote de pico, referência
        2019-12-02) usa o índice `ix_compra_data_hora` («{nó}»), e a da carga inicial (referência 2020-02-24) lê a
        tabela inteira («{nó}»). H2 confirmada.»
      - senão, escrevem-se só as metades que o plano mostra e depois: «H2 refutada: {condição que falhou}. Plano
        obtido: {nós que leem `compra_cliente`, por ordem do plano}.»
    - **Tab. 1.3 e tamanhos:** «Volumes medidos a {data}: DW {x} GB ({raw} MB na `raw`, {dw} MB na `dw`, {ml} MB na
      `ml`, {ctl} MB na `ctl` e {stg} MB na `stg`); base de demonstração {y} GB; base da aplicação do Metabase {z} MB;
      origem {o} MB; MongoDB com {m} MB em disco ({s} MB de dados comprimidos e {i} MB de índices).»
    - **Fatores:** «Fator de amplificação face às entradas: a `raw` dos CSV ocupa {f1} vezes os 154,5 MB dos CSV; a
      `raw` das reviews ocupa {f2} vezes os 516,7 MB dos JSONL comprimidos com gzip (um fator que não se compara com
      o dos CSV, porque a entrada vem comprimida); o DW inteiro ocupa {f3} vezes a soma das duas entradas (671,2 MB);
      a origem, {f4} vezes os CSV; e o MongoDB (dados e índices em disco), {f5} vezes os JSONL comprimidos.»
    - **Decomposição:** «Decomposição medida: os índices ocupam {I} MB do DW ({pI} %); a `ml.painel_par_semana`
      ocupa {P} MB; as 6 tabelas `raw` de cópias por execução têm {L} linhas, de {E} execuções, das quais {U} da
      última execução de cada tabela.»
    - **Alcance:** «Uma máquina, uma data e uma execução; os tempos são de ordem de grandeza, sem intervalos de
      confiança.»

### Adenda depois do ensaio de canalização, antes da execução que conta

O ensaio (ponto 6), que correu três vezes a 2026-12-15 entre as 13:21 e as 13:30 UTC só com os 2 cartões do
acréscimo, encontrou dois problemas de código. Os dois resolvem-se antes da execução que conta, e a resolução fica
registada aqui e no Git antes dela. Nenhum dos 47 cartões registados correu no ensaio, nem pela API nem em SQL, e não
houve `EXPLAIN` da extração.

12. **Endereço do Metabase.** No ensaio, o relógio do cliente deu cerca de 2,1 s por pedido, com um `running_time`
    de 12 a 84 ms. A causa é do cliente de medição e não do Metabase. O `.env` aponta para `http://localhost:13000`,
    `localhost` resolve primeiro para `::1` (IPv6), e o Docker só publica a porta em `127.0.0.1`. Cada ligação tenta
    `::1`, espera cerca de 2 s pela recusa e só depois passa a `127.0.0.1`. Para conferir: 3 `GET /api/health` deram
    2,10, 2,06 e 2,07 s com `localhost` e 0,005, 0,004 e 0,005 s com `127.0.0.1`. Um navegador tenta os dois endereços
    em paralelo (*Happy Eyeballs*) e não sofre este atraso. Assim, a fase 3 usa o mesmo URL com `127.0.0.1`. O script
    regista, na fase 0, os 3 pedidos `/api/health` por cada endereço (`maquina.json`, `latencia_health`). **Desvio
    declarado:** o registo não fixa o endereço, mas a escolha muda as classes. Com `localhost`, todos os cartões
    passariam de 2 s por causa do cliente.
13. **Religação do Metabase depois dos reinícios.** Os reinícios do DW das fases 1 e 2 cortam as ligações do Metabase
    à sua base (`metabase_app`, no mesmo servidor) e ao DW. No ensaio, o primeiro pedido da fase 3 falhou com HTTP 500
    («terminating connection due to administrator command»). Antes da fase 3, o script repete pedidos até 10 sucessos
    seguidos na base da aplicação (`GET /api/user/current`) e 20 `SELECT 1` seguidos no DW pela API
    (`POST /api/dataset`). Regista as falhas e o tempo (`religacao_metabase`). Não é medição. É a religação que o
    registo já previa quando excluiu a medição a frio pela API.

### Testes do código novo, vistos a falhar e depois a passar

Antes de qualquer medição:

- com o script em esqueleto (as funções puras levantam `NotImplementedError`), os testes unitários de
  `tests/unitarios/test_p20_desempenho.py` falharam todos: 42 falhas, às 13:16:52 UTC. Com o código, passam os 42;
- sete mutações apanhadas, com 1 falha cada:
  - classe com `<` em vez de `<=` no limite de 1 s;
  - resíduo com `<` em vez de `<=`;
  - H2 com `any` em vez de `all`;
  - tempo inclusivo sem a divisão pelos processos do `Gather`;
  - CTE sem desconto nos `CTE Scan`;
  - `l_serie` sempre acrescentada;
  - resposta truncada sempre válida;
- depois do ensaio, o teste de `endereco_ipv4` (ponto 12) falhou com a função por implementar e passou com ela: 43
  testes. Nos commits `c08ba90` e `f756b40`, o *hook* correu a bateria unitária: 630 e 631 aprovados, 1 saltado.
- na revisão, depois da execução: o teste `test_subplan_depois_dos_filhos_pertence_ao_no_do_cabecalho` falhou com o
  código da execução (pai do `SubPlan` errado) e passou com a correção de `ler_plano`: 44 testes (ver «Revisão
  cética»).

## Execução que conta

- **Data e duração:** 2026-12-15, das 13:32:37 às 13:45:56 UTC (13,3 min), uma só execução.
- **Código:** commit `f756b40` do ramo `exp-desempenho`.
- **Comando** (raiz do *worktree*; saída em `execucao_2026-12-15.txt`):

  ```sh
  PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe docs/auditoria/desempenho-2026-12-15/p20_desempenho.py
  ```
- **Máquina:**
  - Intel Core i7-1065G7 (4 núcleos, 8 processadores lógicos), 31,6 GB de RAM;
  - Windows 11 Pro 10.0.26300 (build 26300);
  - Docker Desktop 4.73.1 (226574), motor 29.4.3, com a VM WSL2 a 8 CPU e 15,4 GiB (kernel
    6.18.58.1-microsoft-standard-WSL2);
  - Python 3.14.7.
- **Máquina sossegada:** antes de arrancar, não havia processos `python` (a bateria do *hook* tinha acabado) e os
  contentores estavam a 0–1,4 % de CPU. Não se libertou a cache do WSL (ponto 4).
- **PostgreSQL (DW e origem, iguais):** 16.15, `shared_buffers` = 128MB, `work_mem` = 4MB, `jit` = on,
  `max_parallel_workers_per_gather` = 2, `parallel_leader_participation` = on, `effective_cache_size` = 4GB e
  `random_page_cost` = 4. O papel `metabase_leitura` tem `default_transaction_read_only=on`, `statement_timeout=120s`
  e `search_path=dw`: os valores do registo.
- **Metabase:**
  - versão v0.58.38, com `enable-query-caching` = false e sem estratégias de cache (`GET /api/cache?model=root`
    vazio);
  - os limites de linhas (`unaggregated-query-row-limit` e `aggregated-query-row-limit`) estão por definir, com os
    valores por omissão;
  - nas 245 respostas medidas (49 × 5), `cached` veio nulo e nenhuma veio truncada (sem `rows_truncated`).
- **Reinícios do DW:** 52 (49 consultas e 3 planos), de 5,8 a 6,3 s cada até «healthy». No registo do contentor, os 52
  têm `received fast shutdown request` e `database system was shut down at`, e nenhum tem «not properly shut down»: a
  paragem foi sempre limpa.
- **Religação do Metabase** (ponto 13): 1 falha na base da aplicação e 0 no DW, em 3,1 s. No cartão `v_tabela`, a
  execução de aquecimento devolveu HTTP 500 em 0,057 s, por outra ligação antiga do Metabase. Não conta, e as 5
  execuções medidas desse cartão acabaram em `completed`, como as dos outros 48.
- **Diagnóstico do endereço** (ponto 12): `GET /api/health` demorou 2,059, 2,055 e 2,049 s com `localhost` e 0,005,
  0,005 e 0,004 s com `127.0.0.1`. A fase 3 usou `http://127.0.0.1:13000`.

## Resumo MD5 antes e depois

É o comando da P-21 dentro do script (`md5_tabelas`), numa transação `REPEATABLE READ READ ONLY`. Por tabela, mede
`count(*)` e `md5(coalesce(string_agg(x::text, E'\n' ORDER BY x::text), ''))`. O resumo global é o MD5 das 9 linhas.

| Tabela | Linhas | MD5 antes (13:32:52 UTC) | MD5 depois (13:45:53 UTC) |
|---|---:|---|---|
| `dw.fact_previsao` | 56 881 | `cac251f7a45ed1e88875d60cee525a6d` | `cac251f7a45ed1e88875d60cee525a6d` |
| `dw.fact_tendencia_atributo` | 13 685 | `3783d3396d876b7938a40d55c68a6d5f` | `3783d3396d876b7938a40d55c68a6d5f` |
| `ml.avaliacao_deteccao` | 76 | `a088300ef1b6c2de30bb0de34d3d870f` | `a088300ef1b6c2de30bb0de34d3d870f` |
| `ml.antecedencia_deteccao` | 5 | `96f1cc84385b43f8c7a7ee6b62ab84e3` | `96f1cc84385b43f8c7a7ee6b62ab84e3` |
| `ml.persistencia_alertas` | 8 | `387c39ce770818b06178ee53bc0b37f2` | `387c39ce770818b06178ee53bc0b37f2` |
| `ml.comparacao_atributo` | 126 | `0b30416b4e9c2c9bd915fe452e35e0ab` | `0b30416b4e9c2c9bd915fe452e35e0ab` |
| `ml.robustez_deteccao` | 28 | `78733fe332bdd754ca6720f8711d9517` | `78733fe332bdd754ca6720f8711d9517` |
| `ml.robustez_leitura` | 7 | `ea53884d1f46db05165617af3c9cbca8` | `ea53884d1f46db05165617af3c9cbca8` |
| `ctl.execucao` | 115 | `59032ef138a5720180c7f33b0e8e6819` | `59032ef138a5720180c7f33b0e8e6819` |
| **resumo global** | | `ea18a5ffb29bedbf3c01f97f5bc54731` | `ea18a5ffb29bedbf3c01f97f5bc54731` |

**Os dois resumos coincidem.** O `max(execucao_id)` de `ctl.execucao` é 129 antes e depois, e
`origem.compra_cliente` tem 3 184 162 linhas antes e depois. Os MD5 de `ml.avaliacao_deteccao` e
`ml.antecedencia_deteccao` são diferentes dos da P-21 (14/12). A diferença é anterior a esta execução e está
explicada em `resultados_atributo_2018.md`. O que conta aqui é antes = depois.

## Verificações do registo

1. **Soma por esquema = `pg_database_size`:** 2 747 187 200 B contra 2 747 407 383 B. O resíduo é de +220 183 B
   (0,21 MB, 0,008 %), dentro do limite de 0,5 %.
2. **Bytes das entradas:** os manifestos somam 154 452 661 B e 516 724 563 B. Os 7 ficheiros em disco têm os bytes do
   manifesto (`entradas.csv`).
3. **47 consultas pelos dois caminhos:**
   - em SQL, as 47 têm frio e 5 execuções a quente, sem erro e sem chegar ao limite de 120 s;
   - pela API, as 47 têm 5 execuções `completed`;
   - a validação cruzada das linhas passa nos 49 cartões, sem respostas truncadas;
   - o SQL de cada um dos 49 cartões no Metabase é igual ao do ficheiro.
4. **Planos guardados:** 10 ficheiros em `planos/` (3 consultas × frio e quente, e 4 da extração).
5. **O DW não muda:** `ctl.execucao` fica igual (ver o resumo MD5).
6. **`python -m src.utils.relatorio verificar`:** corrida a seguir à medição, deu «10/10 verificações OK» (276
   páginas, 13,5 MB).

## Resultados

### 1. Tempos das 47 consultas registadas

Ficheiros `tempos_sql.csv` e `tempos_api.csv`, com todas as execuções. As colunas são:

- frio: a 1.ª execução depois do reinício;
- quente: 5 execuções seguidas, na mesma ligação;
- API: 5 execuções depois de 1 de aquecimento, com o relógio do cliente e o `running_time` da resposta;
- API − SQL: a diferença das medianas;
- classe: pela mediana do relógio do cliente pela API.

A ordem é a dos ficheiros, a da medição em SQL. A API correu pela ordem dos dashboards (`tempos_api.csv`, coluna
`ordem`).

| # | Chave | Ficheiro | Reinício (s) | Frio SQL (s) | Quente SQL: mediana [mín.; máx.] (s) | Frio/quente | API, relógio: mediana [mín.; máx.] (s) | API, `running_time` mediano (ms) | API − SQL (s) | Linhas SQL / API | Classe |
|---:|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| 1 | `t_ultima_semana` | 01 | 6,2 | 0,010 | 0,005 [0,004; 0,006] | 2,2 | 0,071 [0,061; 0,117] | 13 | 0,067 | 1 / 1 | ≤ 1 s |
| 2 | `t_atributos_cobertos` | 01 | 6,1 | 0,020 | 0,007 [0,006; 0,009] | 3,0 | 0,057 [0,056; 0,062] | 15 | 0,050 | 1 / 1 | ≤ 1 s |
| 3 | `t_alertas_subida` | 01 | 6,3 | 0,009 | 0,003 [0,003; 0,003] | 3,2 | 0,049 [0,046; 0,062] | 12 | 0,047 | 1 / 1 | ≤ 1 s |
| 4 | `t_alertas_queda` | 01 | 6,1 | 0,011 | 0,004 [0,003; 0,004] | 2,9 | 0,054 [0,051; 0,063] | 13 | 0,050 | 1 / 1 | ≤ 1 s |
| 5 | `t_intensidade` | 01 | 6,0 | 0,023 | 0,013 [0,011; 0,014] | 1,7 | 0,076 [0,070; 0,095] | 32 | 0,063 | 1005 / 1005 | ≤ 1 s |
| 6 | `t_crescimento` | 01 | 6,2 | 0,009 | 0,005 [0,004; 0,005] | 2,0 | 0,059 [0,047; 0,072] | 16 | 0,054 | 116 / 116 | ≤ 1 s |
| 7 | `t_ranking` | 01 | 6,1 | 0,012 | 0,005 [0,005; 0,005] | 2,4 | 0,053 [0,048; 0,064] | 15 | 0,048 | 18 / 18 | ≤ 1 s |
| 8 | `t_anomalias` | 01 | 6,2 | 0,007 | 0,003 [0,003; 0,003] | 2,2 | 0,070 [0,052; 0,084] | 20 | 0,066 | 67 / 67 | ≤ 1 s |
| 9 | `p_produtos` | 02 | 6,1 | 0,025 | 0,004 [0,004; 0,006] | 6,0 | 0,081 [0,063; 0,082] | 16 | 0,077 | 1 / 1 | ≤ 1 s |
| 10 | `p_alertas` | 02 | 5,9 | 0,010 | 0,004 [0,004; 0,005] | 2,2 | 0,065 [0,062; 0,081] | 14 | 0,061 | 1 / 1 | ≤ 1 s |
| 11 | `p_sinalizados` | 02 | 6,1 | 0,010 | 0,005 [0,004; 0,005] | 2,1 | 0,069 [0,057; 0,087] | 18 | 0,064 | 1 / 1 | ≤ 1 s |
| 12 | `p_acerto_alertas` | 02 | 6,2 | 0,019 | 0,008 [0,008; 0,011] | 2,4 | 0,087 [0,056; 0,104] | 23 | 0,079 | 1 / 1 | ≤ 1 s |
| 13 | `p_cobertura` | 02 | 6,1 | 0,016 | 0,015 [0,011; 0,015] | 1,0 | 0,067 [0,060; 0,121] | 20 | 0,052 | 1 / 1 | ≤ 1 s |
| 14 | `p_por_corte` | 02 | 6,1 | 0,013 | 0,007 [0,007; 0,010] | 1,8 | 0,054 [0,051; 0,080] | 15 | 0,047 | 4 / 4 | ≤ 1 s |
| 15 | `p_metricas` | 02 | 6,3 | 0,850 | 0,804 [0,723; 0,985] | 1,1 | 0,860 [0,802; 1,010] | 797 | 0,056 | 1 / 1 | ≤ 1 s |
| 16 | `p_alertas_categoria` | 02 | 6,0 | 0,010 | 0,005 [0,004; 0,005] | 2,2 | 0,064 [0,055; 0,140] | 13 | 0,059 | 28 / 28 | ≤ 1 s |
| 17 | `p_lista` | 02 | 6,0 | 0,024 | 0,013 [0,010; 0,013] | 1,9 | 0,093 [0,073; 0,143] | 34 | 0,081 | 388 / 388 | ≤ 1 s |
| 18 | `p_previsto_vs_real` | 02 | 6,2 | 0,011 | 0,006 [0,005; 0,007] | 1,8 | 0,059 [0,054; 0,066] | 16 | 0,053 | 12 / 12 | ≤ 1 s |
| 19 | `v_serie` | 03 | 6,0 | 0,029 | 0,003 [0,003; 0,003] | 9,2 | 0,073 [0,054; 0,088] | 22 | 0,069 | 58 / 58 | ≤ 1 s |
| 20 | `v_erro_modelo` | 03 | 5,9 | 0,005 | 0,002 [0,002; 0,003] | 2,7 | 0,051 [0,050; 0,069] | 12 | 0,049 | 1 / 1 | ≤ 1 s |
| 21 | `v_erro_b0` | 03 | 5,9 | 0,033 | 0,020 [0,015; 0,021] | 1,6 | 0,057 [0,055; 0,060] | 19 | 0,037 | 1 / 1 | ≤ 1 s |
| 22 | `v_tabela` | 03 | 6,1 | 0,008 | 0,004 [0,004; 0,004] | 2,2 | 0,067 [0,056; 0,085] | 16 | 0,063 | 58 / 58 | ≤ 1 s |
| 23 | `v_produto_dispersao` | 03 | 6,0 | 0,007 | 0,005 [0,005; 0,005] | 1,6 | 0,063 [0,053; 0,075] | 21 | 0,058 | 1885 / 1885 | ≤ 1 s |
| 24 | `v_produto_categoria` | 03 | 5,9 | 0,009 | 0,004 [0,004; 0,004] | 2,3 | 0,053 [0,051; 0,055] | 14 | 0,049 | 28 / 28 | ≤ 1 s |
| 25 | `a_ganho_grafico` | 04 | 5,9 | 0,006 | 0,002 [0,002; 0,002] | 2,6 | 0,055 [0,046; 0,066] | 11 | 0,053 | 18 / 18 | ≤ 1 s |
| 26 | `a_tabela` | 04 | 5,9 | 0,004 | 0,002 [0,002; 0,002] | 2,6 | 0,062 [0,053; 0,069] | 15 | 0,060 | 21 / 21 | ≤ 1 s |
| 27 | `a_resumo_validade` | 04 | 6,0 | 0,004 | 0,001 [0,001; 0,002] | 3,4 | 0,050 [0,045; 0,066] | 11 | 0,048 | 2 / 2 | ≤ 1 s |
| 28 | `a_produto` | 04 | 6,1 | 0,391 | 0,167 [0,160; 0,225] | 2,3 | 0,258 [0,242; 0,312] | 204 | 0,091 | 5 / 5 | ≤ 1 s |
| 29 | `a_mase` | 04 | 5,9 | 5,551 | 5,232 [5,112; 6,158] | 1,1 | 5,623 [5,228; 5,786] | 5 582 | 0,391 | 21 / 21 | 1–10 s |
| 30 | `g_comparacao` | 05 | 5,9 | 0,015 | 0,004 [0,004; 0,005] | 3,6 | 0,051 [0,049; 0,068] | 15 | 0,047 | 159 / 159 | ≤ 1 s |
| 31 | `g_taloes` | 05 | 6,0 | 0,495 | 0,221 [0,217; 0,244] | 2,2 | 0,290 [0,258; 0,424] | 255 | 0,069 | 167 / 167 | ≤ 1 s |
| 32 | `g_relatorio` | 05 | 6,0 | 0,177 | 0,046 [0,033; 0,064] | 3,9 | 0,086 [0,078; 0,127] | 44 | 0,040 | 167 / 167 | ≤ 1 s |
| 33 | `g_correlacao` | 05 | 6,0 | 0,005 | 0,002 [0,002; 0,002] | 2,4 | 0,049 [0,045; 0,051] | 12 | 0,047 | 1 / 1 | ≤ 1 s |
| 34 | `g_termo` | 05 | 5,9 | 0,005 | 0,002 [0,001; 0,002] | 2,7 | 0,051 [0,046; 0,066] | 12 | 0,049 | 1 / 1 | ≤ 1 s |
| 35 | `q_por_resolver` | 06 | 5,8 | 0,029 | 0,010 [0,010; 0,015] | 2,9 | 0,056 [0,051; 0,066] | 18 | 0,045 | 1 / 1 | ≤ 1 s |
| 36 | `q_referencia` | 06 | 6,0 | 0,008 | 0,001 [0,001; 0,001] | 7,5 | 0,070 [0,044; 0,083] | 11 | 0,069 | 1 / 1 | ≤ 1 s |
| 37 | `q_falhas` | 06 | 5,9 | 0,004 | 0,002 [0,001; 0,002] | 2,3 | 0,053 [0,049; 0,054] | 10 | 0,051 | 1 / 1 | ≤ 1 s |
| 38 | `q_quarentena` | 06 | 5,8 | 0,017 | 0,011 [0,011; 0,012] | 1,6 | 0,066 [0,052; 0,115] | 23 | 0,055 | 9 / 9 | ≤ 1 s |
| 39 | `q_quarentena_grafico` | 06 | 5,9 | 0,017 | 0,011 [0,010; 0,011] | 1,6 | 0,055 [0,050; 0,089] | 19 | 0,044 | 9 / 9 | ≤ 1 s |
| 40 | `q_cargas` | 06 | 5,9 | 0,007 | 0,003 [0,002; 0,003] | 2,6 | 0,055 [0,048; 0,056] | 13 | 0,052 | 12 / 12 | ≤ 1 s |
| 41 | `q_watermark` | 06 | 5,9 | 0,003 | 0,001 [0,001; 0,001] | 2,4 | 0,048 [0,045; 0,048] | 10 | 0,047 | 9 / 9 | ≤ 1 s |
| 42 | `q_gt` | 06 | 5,9 | 0,003 | 0,001 [0,001; 0,001] | 3,3 | 0,050 [0,042; 0,064] | 8 | 0,049 | 6 / 6 | ≤ 1 s |
| 43 | `q_produtos` | 06 | 5,9 | 0,011 | 0,003 [0,003; 0,004] | 3,2 | 0,045 [0,043; 0,051] | 10 | 0,042 | 3 / 3 | ≤ 1 s |
| 44 | `l_serie` | 07 | 5,9 | 3,515 | 3,768 [3,419; 4,084] | 0,9 | 3,808 [3,642; 4,134] | 3 767 | 0,040 | 169 / 169 | 1–10 s |
| 45 | `l_alertas` | 07 | 6,0 | 4,277 | 4,018 [3,958; 4,258] | 1,1 | 3,998 [3,981; 4,337] | 3 943 | -0,020 | 25 / 25 | 1–10 s |
| 46 | `l_variacao` | 07 | 5,9 | 3,652 | 3,800 [3,601; 3,904] | 1,0 | 4,009 [3,753; 4,331] | 3 973 | 0,209 | 25 / 25 | 1–10 s |
| 47 | `l_tabela` | 07 | 5,9 | 5,235 | 4,845 [4,806; 4,949] | 1,1 | 5,101 [4,787; 5,345] | 5 064 | 0,256 | 520 / 520 | 1–10 s |

### 2. Acréscimo descritivo: os 2 cartões novos

Medidos depois dos 47, com o mesmo protocolo. Não entram em nenhuma contagem nem leitura (ponto 1).

| # | Chave | Ficheiro | Reinício (s) | Frio SQL (s) | Quente SQL: mediana [mín.; máx.] (s) | Frio/quente | API, relógio: mediana [mín.; máx.] (s) | API, `running_time` mediano (ms) | API − SQL (s) | Linhas SQL / API | Classe |
|---:|---|---|---:|---:|---|---:|---|---:|---:|---:|---|
| 48 | `a_monitorizacao` | 04 | 6,0 | 0,091 | 0,087 [0,081; 0,093] | 1,0 | 0,139 [0,123; 0,260] | 97 | 0,051 | 18 / 18 | ≤ 1 s |
| 49 | `q_execucoes_a_rever` | 06 | 6,0 | 0,005 | 0,002 [0,002; 0,002] | 2,8 | 0,050 [0,046; 0,066] | 10 | 0,049 | 1 / 1 | ≤ 1 s |

### 3. Planos (`planos/`)

As 3 maiores medianas de SQL a quente entre as 47 são `a_mase` (5,232 s), `l_tabela` (4,845 s) e `l_alertas`
(4,018 s). Duas delas leem a `dw.vw_loja_semana`, por isso a `l_serie` não se acrescenta. Os tempos dos planos são os
do `EXPLAIN (ANALYZE, BUFFERS)`, com o custo da instrumentação. Por isso ficam acima das medianas de SQL.

| Consulta | Lê a vista | Execução a frio (ms) | Execução a quente (ms) | JIT a frio / a quente (ms) | Nó com o maior tempo exclusivo, a quente | Tempo exclusivo (ms) | `CTE Scan` em `taloes` / `reposicoes` (frio e quente) |
|---|---|---:|---:|---:|---|---:|---|
| `a_mase` | não | 7 573,9 | 7 225,4 | 70,5 / 49,0 | `Seq Scan on dim_data d` (corrigido na revisão; ver abaixo) | 3 914,0 | — |
| `l_tabela` | sim | 6 022,5 | 5 881,0 | 889,4 / 874,7 | `Incremental Sort` | 1 315,1 | sim / sim |
| `l_alertas` | sim | 6 923,3 | 4 944,4 | 877,2 / 875,8 | `Incremental Sort` | 1 329,3 | sim / sim |

### 4. Extração de talões na origem (H2)

Utilizador `origem` (não há papel só de leitura na origem), com `transaction_read_only` = on (lido na transação). O
SQL veio da própria `extrair_compras`, com a lista de supressão vazia, e é igual ao do registo:

- **janela semanal** (*watermark* `2019-11-24 21:48:35`, a maior `data_hora` antes de 2019-11-25; referência
  2019-12-02): `Index Scan using ix_compra_data_hora on compra_cliente`, 49 475 linhas, seguido de `Sort` por
  `linha_id`. Execução: 71,7 ms na 1.ª e 41,1 ms na 2.ª;
- **carga inicial** (*watermark* nulo, referência 2020-02-24): `Index Scan using compra_cliente_pkey on
  compra_cliente`, com `Filter: (data_hora < '2020-02-24'::date)`, 3 150 685 linhas devolvidas e 33 477 removidas
  pelo filtro. Não há `Seq Scan`. Execução: 715,1 ms na 1.ª e 631,9 ms na 2.ª.

As duas execuções de cada janela têm a mesma forma. A origem não se reiniciou, por isso a 1.ª execução não é «a
frio» (desvio declarado no ponto 8).

### 5. Tamanhos (`tamanhos_*.csv`, `raw_execucoes.csv`, `mongo_dbstats.json`)

MB = 2^20 B.

| Base | Bytes | MB |
|---|---:|---:|
| `visuelle_dw` | 2 747 407 383 | 2 620,1 |
| `visuelle_dw_demo` | 1 641 405 463 | 1 565,4 |
| `metabase_app` | 25 639 959 | 24,5 |
| `visuelle_origem` | 905 321 495 | 863,4 |
| MongoDB `reviews_amazon` (`storageSize` + `indexSize`) | 933 281 792 | 890,0 |

O MongoDB tem `dataSize` = 1 326 462 831 B (dados sem compressão), `storageSize` = 669 655 040 B, `indexSize` =
263 626 752 B e `totalSize` = 933 281 792 B, com 3 coleções e 1 724 756 objetos.

Por esquema de `visuelle_dw`:

| Esquema | Relações | Total (B) | Total (MB) | Dados e TOAST (MB) | Índices (MB) |
|---|---:|---:|---:|---:|---:|
| `raw` | 11 | 1 551 040 512 | 1 479,2 | 962,8 | 516,3 |
| `dw` | 12 | 756 277 248 | 721,2 | 412,0 | 309,2 |
| `ml` | 11 | 411 762 688 | 392,7 | 226,4 | 166,3 |
| `ctl` | 8 | 17 555 456 | 16,7 | 11,6 | 5,1 |
| `pg_catalog` | 53 | 9 461 760 | 9,0 | 6,1 | 3,0 |
| `stg` | 8 | 835 584 | 0,8 | 0,5 | 0,3 |
| `information_schema` | 4 | 253 952 | 0,2 | 0,2 | 0,0 |
| **soma** | | 2 747 187 200 | 2 619,9 | | |
| `pg_database_size` | | 2 747 407 383 | 2 620,1 | | |
| resíduo | | 220 183 | 0,21 (0,008 %) | | |

As 15 maiores tabelas dos esquemas do projeto:

| Tabela | Total (MB) | Dados e TOAST (MB) | Índices (MB) |
|---|---:|---:|---:|
| `raw.reviews_amazon` | 569,2 | 327,5 | 241,7 |
| `dw.fact_compra` | 434,6 | 230,1 | 204,5 |
| `ml.painel_par_semana` | 391,1 | 225,1 | 166,0 |
| `raw.compra_cliente` | 325,0 | 230,2 | 94,8 |
| `raw.produtos_amazon` | 231,1 | 186,5 | 44,5 |
| `dw.fact_relatorio_vendas` | 169,0 | 113,7 | 55,2 |
| `raw.desconto_semanal` | 123,5 | 74,0 | 49,4 |
| `raw.venda_semanal_relatorio` | 123,5 | 74,0 | 49,4 |
| `dw.fact_reposicao` | 94,9 | 54,0 | 40,9 |
| `raw.reposicao` | 89,9 | 61,6 | 28,3 |
| `ctl.quarentena` | 12,5 | 8,9 | 3,6 |
| `dw.fact_previsao` | 12,4 | 7,9 | 4,5 |
| `raw.lancamento_produto_loja` | 11,8 | 5,4 | 6,5 |
| `ctl.quarentena_detecao` | 4,0 | 2,6 | 1,4 |
| `dw.dim_produto` | 3,7 | 2,0 | 1,7 |

Linhas por `execucao_id` nas tabelas `raw`:

| Tabela `raw` | Cópias por execução | Execuções (`execucao_id`: linhas) |
|---|---|---|
| `raw.compra_cliente` | não | 3: 3 150 685 |
| `raw.desconto_semanal` | não | 5: 1 280 416 |
| `raw.gtrends_interesse` | não | 6: 21 120 |
| `raw.lancamento_produto_loja` | sim | 5: 106 850 |
| `raw.loja` | sim | 1: 129 |
| `raw.produto` | sim | 1: 5 577 |
| `raw.produto_marco` | sim | 1: 5 577 |
| `raw.produtos_amazon` | sim | 12: 448 080 |
| `raw.reposicao` | não | 4: 939 679 |
| `raw.reviews_amazon` | sim | 12: 1 276 674; 95: 1 276 674 |
| `raw.venda_semanal_relatorio` | não | 5: 1 280 416 |

**Fatores de amplificação** (bytes ÷ bytes):

| Camada | Bytes | Entrada (B) | Fator |
|---|---:|---:|---:|
| `raw` dos CSV (as 9 tabelas `raw` sem as das reviews) | 711 868 416 | 154 452 661 | 4,61 |
| `raw` das reviews (`raw.reviews_amazon` + `raw.produtos_amazon`) | 839 172 096 | 516 724 563 (gzip) | 1,62 |
| DW inteiro (`pg_database_size`) | 2 747 407 383 | 671 177 224 | 4,09 |
| origem (`pg_database_size`) | 905 321 495 | 154 452 661 | 5,86 |
| MongoDB (`storageSize` + `indexSize`) | 933 281 792 | 516 724 563 (gzip) | 1,81 |

## Aplicação mecânica da regra de leitura

- **Classes** (mediana do relógio do cliente pela API, 47 cartões registados): **42** até 1 s, **5** de mais de 1 s
  até 10 s e **0** acima de 10 s, sem falhas. Os 5 do meio são `a_mase` (5,623 s) e os 4 do dashboard 7: `l_serie`
  (3,808 s), `l_alertas` (3,998 s), `l_variacao` (4,009 s) e `l_tabela` (5,101 s). Pelo `running_time`, só como
  descrição, as classes são as mesmas: 42, 5 e 0.
- **H1:** nenhum cartão fica acima de 10 s, e nenhum ficou sem resposta. A maior mediana é 5,623 s (`a_mase`), e a
  maior execução isolada é 5,786 s. Aplica-se «H1 confirmada: todos os cartões respondem em 10 s ou menos». Não há
  limitação a nomear no cap. 8.
- **A frio:** publica-se a razão de cada consulta (tabela 1), sem classificação. Vai de 0,9 a 9,2, com mediana 2,3.
- **API − SQL:** publica-se a diferença de cada cartão (tabela 1). Vai de −0,020 a 0,391 s, com mediana 0,053 s.
- **CTE:** os planos a frio e a quente das duas consultas da vista com plano (`l_tabela` e `l_alertas`) têm nós
  `CTE Scan on taloes` e `CTE Scan on reposicoes`. A regra dá «materializada» para as duas CTE.
- **Causa para o ADR-0020:**
  - das consultas da vista com plano, a de maior mediana de SQL a quente é a `l_tabela` (4,845 s, contra 4,018 s da
    `l_alertas`);
  - no seu plano a quente, o nó com o maior tempo exclusivo, com o nome como aparece no plano, é «Incremental Sort»,
    com 1 315,1 ms de 5 881,0 ms (22,4 %);
  - há um só nó `Incremental Sort` nesse plano.
- **Extração (H2):**
  - a janela semanal mostra `Index Scan using ix_compra_data_hora on compra_cliente` nas duas execuções: escreve-se
    que usa o índice;
  - a carga inicial mostra `Index Scan using compra_cliente_pkey on compra_cliente` nas duas execuções, e nenhum nó
    com `Seq Scan on compra_cliente`: a condição falha e não se escreve que lê a tabela inteira;
  - **H2 refutada**, com o plano obtido.
- **Alcance:** uma máquina, uma data e uma execução.

## Texto exato a publicar

Gerado pelo script (`resumo.json`, chave `textos`) a partir das frases fixadas no ponto 11, sem edição. O RO5
(`cap4.typ:213`), a Tab. 1.3, o cap. 8, o Anexo H e a nota do ADR-0020 não se editam nesta execução (ver os
desvios).

1. > Desempenho medido a 2026-12-15, num portátil (Intel Core i7-1065G7, 4 núcleos e 8 processadores lógicos, 31,6 GB de RAM, Windows 11, Docker Desktop 4.73.1 com 15,4 GiB para a VM): dos 47 cartões registados dos dashboards, a quente e pela API do Metabase (mediana de 5 execuções, relógio do cliente), 42 respondem em 1 s ou menos, 5 em mais de 1 s e até 10 s, e 0 em mais de 10 s (limites de tempo de resposta de Nielsen, 1993). São tempos de ordem de grandeza, de uma máquina e de uma data, e não se comparam entre máquinas.

2. > H1 confirmada: todos os cartões respondem em 10 s ou menos.

3. > A frio (primeira execução depois de reiniciar o contentor do DW, sem controlar a cache do sistema operativo), a razão entre o tempo a frio e a mediana a quente vai de 0,9 a 9,2 nas 47 consultas (mediana 2,3); o valor de cada consulta está no Anexo H.

4. > O custo do Metabase (mediana pela API menos mediana em SQL, a quente) vai de -0,020 a 0,39 s nos 47 cartões (mediana 0,053 s); o valor de cada cartão está no Anexo H.

5. > Na `dw.vw_loja_semana`, as CTE `reposicoes` e `taloes` ficam materializadas: o plano mostra `CTE Scan` em `reposicoes` e `taloes`.

6. > Nota de 2026-12-15 (P-20): medido a quente com `EXPLAIN (ANALYZE, BUFFERS)`, a consulta `l_tabela` («Loja × semana») executa em 5 900 ms. O nó com o maior tempo exclusivo é «Incremental Sort», com 1 300 ms (22,4 % do tempo de execução).

7. > A extração semanal de talões (janela do lote de pico, referência 2019-12-02) usa o índice `ix_compra_data_hora` («Index Scan using ix_compra_data_hora on compra_cliente»).

8. > H2 refutada: o plano da carga inicial não mostra `Seq Scan` em `compra_cliente`. Plano obtido: semanal: Index Scan using ix_compra_data_hora on compra_cliente; inicial: Index Scan using compra_cliente_pkey on compra_cliente.

9. > Volumes medidos a 2026-12-15: DW 2,6 GB (1 479 MB na `raw`, 721 MB na `dw`, 393 MB na `ml`, 17 MB na `ctl` e 1 MB na `stg`); base de demonstração 1,5 GB; base da aplicação do Metabase 24 MB; origem 863 MB; MongoDB com 890 MB em disco (639 MB de dados comprimidos e 251 MB de índices).

10. > Fator de amplificação face às entradas: a `raw` dos CSV ocupa 4,6 vezes os 154,5 MB dos CSV; a `raw` das reviews ocupa 1,6 vezes os 516,7 MB dos JSONL comprimidos com gzip (um fator que não se compara com o dos CSV, porque a entrada vem comprimida); o DW inteiro ocupa 4,1 vezes a soma das duas entradas (671,2 MB); a origem, 5,9 vezes os CSV; e o MongoDB (dados e índices em disco), 1,8 vezes os JSONL comprimidos.

11. > Decomposição medida: os índices ocupam 1 000 MB do DW (38,2 %); a `ml.painel_par_semana` ocupa 391 MB; as 6 tabelas `raw` de cópias por execução têm 3 119 561 linhas, de 4 execuções, das quais 1 842 887 da última execução de cada tabela.

12. > Uma máquina, uma data e uma execução; os tempos são de ordem de grandeza, sem intervalos de confiança.

## Observações descritivas (fora da regra de leitura)

Só descrição. Nenhuma muda as leituras acima.

- **Onde está o tempo.** Os 5 cartões acima de 1 s são os 4 da vista loja × semana e o MASE. Todos os outros 42 ficam
  abaixo de 0,3 s pela API, exceto `p_metricas` (0,860 s). Pela API, as consultas da vista demoram de 3,8 a 5,1 s. O
  ADR-0020 falava em 5 a 7 s, numa medição pontual de outro dia.
- **Frio e quente.** Nas consultas da vista e no MASE, a razão fica entre 0,9 e 1,1. Os dados vêm da cache do
  sistema operativo nos dois casos (não controlada), e o tempo vai para ordenar e agregar. As razões altas (6,0 a 9,2:
  `p_produtos`, `q_referencia`, `v_serie`) são de consultas de 1 a 30 ms, em que uns milissegundos a mais a frio dão
  razões grandes.
- **Custo do Metabase.** Cerca de 50 ms por cartão (mediana 0,053 s). A diferença é negativa só na `l_alertas`
  (−0,020 s), dentro da variação das execuções em SQL dessa consulta (3,958 a 4,258 s). O relógio do cliente fica 35 a
  65 ms acima do `running_time` (mediana 42 ms).
- **Plano da `l_tabela`, a quente.**
  - O «Incremental Sort» está dentro da CTE `taloes`. Ordena as 3 094 775 linhas de `dw.fact_compra` por `loja_key`,
    `inicio_semana` e `produto_key`, para o `count(DISTINCT produto_key)`, e passa a disco em parte dos grupos
    («external merge»).
  - A CTE `taloes` ocupa 3 168 ms (inclusivo) de 5 881 ms, e a CTE `reposicoes` ocupa 767 ms.
  - O JIT gasta 875 ms (15 %). Aparece no tempo exclusivo do nó `Limit` do topo (865 ms), que fica em segundo lugar.
  - Na `l_alertas`, o nó de maior tempo exclusivo é o mesmo (1 329 ms de 4 944 ms).
- **Plano da `a_mase`** (corrigido na revisão, ver «Revisão cética»). Quase todo o tempo está no `SubPlan 3` do
  `GroupAggregate`, uma subconsulta correlacionada que corre 18 550 vezes, uma por linha. O nó com o maior tempo
  exclusivo é «Seq Scan on dim_data d», com 3 914 ms (0,211 ms × 18 550), seguido do `Hash Join` do mesmo
  `SubPlan` (2 078 ms). O `GroupAggregate` tem 78 ms de tempo exclusivo. A frio, o nó é o mesmo (4 025 ms). Não é da
  vista, por isso não entra na causa para o ADR-0020.
- **Extração da carga inicial.** O plano percorre o índice da chave primária (pela ordem de `linha_id`, a do
  `ORDER BY`). Devolve 3 150 685 linhas e o filtro remove 33 477, o que soma 3 184 162, o número de linhas de
  `origem.compra_cliente`. A janela semanal devolve 49 475 linhas, o número da semana de pico já conhecido (P-19).
- **Tamanhos.**
  - Os valores por esquema são os da verificação do registo a 14/12: `raw` 1 479 MB, `dw` 721 MB, `ml` 393 MB,
    `ctl` 17 MB, total 2 620 MB. A origem tem 863 MB, como na Tab. 1.3.
  - O MongoDB tem os 639 + 251 MB da Fase 9.
  - Das 6 tabelas `raw` de cópias por execução, só `raw.reviews_amazon` tem duas cópias (execuções 12 e 95, com
    1 276 674 linhas cada); os outros têm uma.
  - Os índices são 38,2 % do DW, e a `ml.painel_par_semana` ocupa 391 MB (14,9 % do DW).

## Desvios

1. **47 + 2** (ponto 1): os 2 cartões novos mediram-se à parte, como acréscimo descritivo. **Sem efeito na leitura.**
2. **SQL de hoje** (ponto 2): o SQL de vários blocos e a vista mudaram depois do registo. Mediu-se o SQL provisionado,
   igual nos ficheiros e no Metabase (49 de 49). Sem efeito no protocolo.
3. **Origem sem reinício** (ponto 8): a 1.ª execução dos planos da extração não é «a frio». Sem efeito em H2, que lê
   a forma do plano, igual nas duas execuções.
4. **Endereço `127.0.0.1`** (ponto 12, decidido depois do ensaio e antes da execução que conta): o registo não fixa o
   endereço. Com o `localhost` do `.env`, o cliente de medição acrescentaria cerca de 2,05 s a cada pedido (IPv6
   recusado), e todos os cartões passariam de 1 s. Pela regra, H1 ficaria igual (nenhum chegaria a 10 s), mas as
   classes mudariam. Pelo `running_time`, que não depende do cliente, as classes são as mesmas da leitura (42, 5, 0).
5. **Religação do Metabase** (ponto 13): passo técnico, não medido, entre a fase 2 e a 3. O aquecimento do
   `v_tabela` falhou uma vez (HTTP 500) e não conta. As 5 execuções medidas acabaram bem.
6. **SQL da extração:** o ponto 8 dizia que o script montava o SQL com `_janela`. Na execução, o SQL veio da própria
   `extrair_compras`: o script trocou `_copiar_para_dataframe` por uma captura, sem executar. É o mesmo texto (o do
   registo, `extract_origem.py:101-104` em `8abf2e7`), com os literais do `cursor.mogrify`. O `::timestamp::timestamp`
   do *watermark* é o que o ETL envia.
7. **Ensaio:** correu três vezes, só com os 2 cartões do acréscimo, numa pasta temporária. A saída não se publica, e
   nenhum dos 47 cartões nem a extração correram no ensaio.
8. **Texto fixado:** o único acréscimo, feito antes de medir, é a contagem «; N sem resposta» no RO5. Não se aplicou,
   porque não houve falhas.
9. **Publicação:** a P-20 manda pôr os números no RO5 (`cap4.typ:213`), na Tab. 1.3, no cap. 8, no Anexo H e numa
   nota datada no ADR-0020. Nesta execução não se editou o relatório, o `docs/ideias.md`, o diário nem as ADR, como a
   coordenação pediu. O texto exato está acima, para a coordenação aplicar.

## Revisão cética (2026-12-15, depois da execução)

Comparámos o registo da P-20 (`docs/ideias.md`) com o script (`git diff e23624a...HEAD`) e com este ficheiro. As
leituras foram recalculadas a partir dos ficheiros de medição, com código escrito à parte, sem importar o script.

**Conferido, sem diferenças:**

- **Protocolo:**
  - as 47 consultas (8 + 10 + 6 + 5 + 5 + 9 + 4) correm pela ordem dos ficheiros, com o papel `metabase_leitura`;
  - há um reinício do DW antes da execução a frio de cada consulta, seguido de 5 execuções a quente na mesma ligação;
  - pela API: 1 aquecimento e 5 execuções, só na coleção principal e sem medição a frio;
  - `EXPLAIN (ANALYZE, BUFFERS)` a frio e a quente das 3 maiores medianas;
  - a extração corre nas duas janelas registadas, com `ORIGEM_USER` numa transação só de leitura, e o SQL é igual ao
    de `8abf2e7`. O `ORDER BY linha_id`, que leva ao índice da chave primária, já estava no SQL registado;
  - os tamanhos leem-se com o utilizador `dw` numa transação só de leitura, e o MongoDB com o utilizador de leitura.
- **Tempos** (`tempos_sql.csv`, `tempos_api.csv`):
  - as medianas e as classes dão 42, 5 e 0, pelo relógio do cliente e pelo `running_time`;
  - a razão frio/quente vai de 0,93 a 9,21 (mediana 2,27);
  - a diferença API − SQL vai de −0,020 a 0,391 s (mediana 0,053 s);
  - as 3 maiores medianas de SQL são `a_mase`, `l_tabela` e `l_alertas`;
  - a contagem de linhas coincide nos 49 cartões, e o SQL de cada um dos 49 no Metabase é igual ao do ficheiro.
- **Planos da vista.** Refizemos o tempo exclusivo do plano da `l_tabela` a quente à mão e com outro programa:
  - o nó com o maior tempo exclusivo é «Incremental Sort», com 1 315,1 ms (2 906,9 − 1 591,8);
  - seguem-se o `Nested Loop`, com 894,3 ms, e o `Limit`, com 864,6 ms;
  - há nós `CTE Scan` em `taloes` e em `reposicoes`.
- **H2:** o plano da carga inicial não tem `Seq Scan`, por isso H2 fica refutada.
- **Tamanhos:**
  - a soma por tabela é igual à soma por esquema;
  - o resíduo é de 220 183 B (0,008 %);
  - os fatores são 4,61, 1,62, 4,09, 5,86 e 1,81;
  - a decomposição dá 1 000,2 MB de índices (38,2 %) e 3 119 561 linhas de cópias, das quais 1 842 887 são da
    última execução de cada tabela.
- **MD5:**
  - o `resumo.json` tem o mesmo resumo antes e depois, e o ficheiro tem o MD5 declarado;
  - às 14:02:28 UTC voltámos a ler o resumo (`--so-md5`, só leitura). O resumo continua a ser
    `ea18a5ffb29bedbf3c01f97f5bc54731`, com `max(execucao_id)` = 129 e 3 184 162 linhas em `origem.compra_cliente`.
- **Reinícios.** No registo do contentor do DW, entre as 13:32:30 e as 13:46:00 UTC:
  - há 52 `received fast shutdown request` e 52 `database system was shut down at`;
  - não há nenhum «not properly shut down»;
  - depois das 13:46 não houve mais reinícios.
- **Endereço:** a porta do Metabase só está publicada em `127.0.0.1` (`docker/docker-compose.yml:93`), o que confirma
  a causa do atraso com `localhost` (desvio 4).
- **Ordem dos commits:**
  - as decisões 1 a 11 e a adenda (12 e 13) foram gravadas antes da execução: `07fd9ed` às 13:09:57 UTC e `f756b40`
    às 13:29:52 UTC, e a execução começou às 13:32:37 UTC;
  - o commit dos resultados (`c1c1481`) só acrescenta linhas, sem mudar nenhuma das decisões.

**Correção: erro de código, fora da regra de leitura.**

- **O erro.** O PostgreSQL escreve os `SubPlan` depois dos filhos do nó, com o nó do `SubPlan` 2 colunas mais à
  direita do que esses filhos. A `ler_plano` dava como pai do `SubPlan` o último desses filhos, em vez do nó a que o
  cabeçalho pertence.
- **O efeito na `a_mase`:**
  - o `SubPlan 3` (7 012 ms em 18 550 ciclos) ficou como filho do `Sort`, quando é do `GroupAggregate`;
  - por isso, a execução deu ao `GroupAggregate` um tempo exclusivo de 7 089,8 ms, quando o certo é 77,9 ms;
  - o nó com o maior tempo exclusivo é, na verdade, «Seq Scan on dim_data d», com 3 914,0 ms a quente e 4 025,4 ms a
    frio.
- **O que não muda.** Os planos da `l_tabela` e da `l_alertas` não têm `SubPlan` nem `InitPlan`, e as CTE vêm antes
  dos filhos. Por isso, a causa para o ADR-0020, a leitura das CTE e H2 ficam iguais. Os textos a publicar não
  mencionam a `a_mase`.
- **A correção:**
  - corrigimos a `ler_plano`, com um teste novo, visto a falhar e depois a passar (44 testes);
  - o `resumo.json` fica como a execução o escreveu;
  - a releitura dos 6 planos guardados, com o código corrigido, está em `revisao_planos.json`
    (`p20_desempenho.py --reler-planos`, sem bases). Na `l_tabela` e na `l_alertas`, dá os nós e os tempos da execução
    (1 315,1 e 1 329,3 ms a quente);
  - corrigimos também a linha da `a_mase` na tabela 3 e a observação sobre o seu plano;
  - a execução usou o código de `f756b40`. A correção só muda a leitura de planos com `SubPlan` e não toca em nenhum
    valor medido.

**Notas para a coordenação, sem efeito na leitura:**

- **Sinal menos:** o texto 4 sai com hífen em «-0,020». Na publicação, deve usar-se o sinal menos: «−0,020».
- **Unidades:**
  - o texto 9 arredonda a `stg` para 1 MB, mas são 0,8 MB;
  - os textos 9 e 10 usam unidades diferentes: o 10 dá as entradas em MB decimais (154,5 e 516,7 MB), e o 9 dá MB
    binários;
  - os fatores são divisões de bytes por bytes e não dependem da unidade. Ainda assim, ao juntar os dois textos na
    Tab. 1.3, convém indicar a unidade.
- **Endereço:** a escolha de `127.0.0.1` (desvio 4) muda as classes face ao `localhost` do `.env`. O Anexo H deve
  levar este desvio junto da tabela dos tempos.
- **Limite de linhas:**
  - o registo pede que se registe o limite de linhas do Metabase;
  - o script registou as duas definições como vazias, o que no Metabase v0.58.38 quer dizer o valor por omissão, mas
    não registou o número;
  - a maior resposta tem 1 885 linhas e nenhuma veio truncada, por isso a validação cruzada não depende desse número.

## Ficheiros

- `docs/auditoria/desempenho-2026-12-15/p20_desempenho.py`: o script.
- `docs/auditoria/desempenho-2026-12-15/revisao_planos.json`: a releitura dos planos guardados com o código corrigido
  na revisão.
- `docs/auditoria/desempenho-2026-12-15/execucao_2026-12-15.txt`: a saída da execução, com o commit e o comando na
  1.ª linha.
- `docs/auditoria/desempenho-2026-12-15/maquina.json`: máquina, configuração do PostgreSQL, definições do Metabase e
  diagnóstico do endereço.
- `tempos_sql.csv`, `tempos_api.csv`: todas as execuções.
- `resumo.json`: MD5, planos, extração, tamanhos agregados, leitura e textos. MD5 do ficheiro
  `14be49d8d175c22bbf0a80c561844dc2`.
- `planos/*.txt`: os 10 planos.
- `tamanhos_bases.csv`, `tamanhos_esquemas.csv`, `tamanhos_tabelas.csv`, `raw_execucoes.csv`, `entradas.csv`,
  `mongo_dbstats.json`.
- `tests/unitarios/test_p20_desempenho.py`: 44 testes unitários das funções puras (43 da execução e 1 da revisão).
