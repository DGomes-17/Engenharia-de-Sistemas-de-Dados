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
