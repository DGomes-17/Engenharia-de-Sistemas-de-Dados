# P-19 (E26) — Escala medida: semana de pico dos talões e memória da carga inicial: resultados

Experiência pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)», registo
P-19, de 2026-12-14, commit `8abf2e7`; o texto do registo só mudou na data, no commit `e722cf5`). Script e evidências
em `docs/auditoria/escala-2026-12-18/`, como o registo pede (`docs/auditoria/escala-2026-12-XX/`). Este ficheiro fica
junto dos outros resultados do programa de excelência.

## Estado antes de correr

Este bloco foi escrito e registado no Git antes de qualquer medição e antes de escrever o script. Até aqui só se leram
(só `SELECT`), para conferir o ambiente: a lista de bases e os tamanhos, os *watermarks* e os scripts aplicados do
instantâneo, as contagens do DW principal que o registo já publica e a configuração (sem mostrar segredos).

Estado conferido a 2026-12-18, cerca das 21:30 (UTC, igual à hora de Lisboa em dezembro), na raiz do *worktree* do
ramo `exp-escala` (commit `c5c4033`):

- **Contentores:** `visuelle-postgres_dw-1`, `visuelle-postgres_origem-1`, `visuelle-mongo_reviews-1` e
  `visuelle-metabase-1`, todos «healthy», arrancados por volta das 21:20.
- **Bases no servidor do DW:** `metabase_app`, `visuelle_dw` (2 620 MB), `visuelle_dw_antes` (2 310 MB),
  `visuelle_dw_demo` (1 565 MB) e `visuelle_dw_demo_inst` (1 565 MB). Não há nenhuma base `visuelle_dw_teste*` (as que
  existiam a 14/12 já foram apagadas) e não há ligações abertas às bases `visuelle*`.
- **Instantâneo** (`visuelle_dw_demo_inst`): referência 2019-10-28 (*watermark* de `origem.compra_cliente` em
  2019-10-27 21:27:25), com os 18 scripts SQL aplicados (o último é `18_operacao_monitorizacao_e_lojas.sql`), os
  mesmos 18 de `FICHEIROS_SQL`.
- **DW principal** (contagens já publicadas no registo, conferidas): 49 475 talões com `data_hora` em
  [2019-11-25, 2019-12-02), 3 150 684 no total e 742 150 antes de 2018-01-01; `ctl.execucao` com 115 linhas e
  `max(execucao_id)` = 129.
- **Configuração:** o `.env` não define `ORIGEM_LEITURA_USER` (a extração lê com o dono da origem e avisa) e a lista de
  supressão não existe (nenhum cliente fica de fora da extração).
- **Máquina:** a mesma das medições de 10/12 (Windows 11, 31,6 GB de RAM, Docker Desktop). Disco C: com 25 GB livres.
  Memória do anfitrião com 77 % de carga e 7,0 GB disponíveis; `vmmemWSL` com 3,3 GB depois de libertar a cache.
- **Condição da medição, declarada antes de começar:** em paralelo, outros agentes editam o texto do relatório e
  compilam o Typst de vez em quando (cargas de CPU leves e intermitentes), desde antes das 21:20 e até ao fim desta
  medição. Não há outras cargas pesadas nem a bateria de testes. **Desvio declarado, sem efeito na leitura:** as
  compilações não são passos pesados desta medição, e as razões da regra comparam passos que correm todos nas mesmas
  condições. Para o documentar, o script regista, no início e no fim de cada invocação, se há algum processo
  `typst.exe` a correr (descritivo).

### Decisões de interpretação, tomadas antes de medir

Nenhum destes pontos muda o desenho registado: são leituras de passagens que o registo deixa abertas, pormenores de
formato ou desvios declarados aqui, antes de qualquer número.

1. **Ordem dos passos.** (i), (i-b), depois (ii) a 2018-01-01, 2018-07-02 e 2019-01-07; a seguir, (iii) sobre a base
   carregada a 2019-01-07; e por fim (ii) a 2019-10-07 e a 2020-02-24. Porquê: o registo usa um só nome,
   `visuelle_dw_teste_carga`, uma base de cada vez, e guarda a de 2019-01-07 para (iii). As 5 cargas de (ii) mantêm a
   ordem do registo entre si.
2. **Um processo por invocação.** Cada passo corre como
   `.venv/Scripts/python.exe docs/auditoria/escala-2026-12-18/p19_escala.py correr --saida <json> -- -m <módulo> <args>`.
   - O `correr` só importa a biblioteca-padrão antes de chamar `runpy.run_module(módulo, run_name="__main__",
     alter_sys=True)`, com o `sys.argv` que o `python -m` daria.
   - No fim, também depois de `SystemExit` ou de uma exceção, lê o pico do próprio processo com `GetProcessMemoryInfo`
     (`psapi.dll`, campo `PeakWorkingSetSize`) e grava um JSON.
   - Regista o PID devolvido pelo `subprocess.Popen` (o do lançador), o `os.getpid()` do interpretador, o
     `sys.executable` e o `sys._base_executable`, para conferir no dia o que o registo verificou a 14/12.
   - O ambiente do filho é o do orquestrador, mais `PYTHONIOENCODING=utf-8` (só para captar a saída) e, em (ii) e
     (iii), `DW_DB=visuelle_dw_teste_carga`.
3. **Tempo de relógio.** `time.perf_counter()` no orquestrador, de imediatamente antes do `Popen` até ao fim do
   processo: inclui o arranque do lançador e do interpretador e as importações. Grava-se também a duração medida
   dentro do processo, desde o início do `correr`.
4. **Cache do WSL.** É libertada imediatamente antes de cada invocação, incluindo as leves (`criar_dw` e Google
   Trends), para que todos os passos partam do mesmo estado. Os `shared_buffers` do PostgreSQL (128 MB) não se
   libertam: o registo não o pede. Se o comando falhar, regista-se, e o passo corre na mesma (desvio a publicar).
5. **`docker stats`.**
   - **Recolha:** num fio do orquestrador, `docker stats --no-stream --format "{{json .}}" visuelle-postgres_dw-1
     visuelle-postgres_origem-1` em ciclo contínuo, de imediatamente antes do `Popen` até ao fim do processo. A chamada
     em curso no fim termina e conta, porque começou durante a invocação.
   - **Hora e intervalo:** a hora de cada amostra é o fim da chamada. O intervalo real é a diferença entre amostras
     consecutivas do mesmo contentor (publicam-se a mediana e o máximo).
   - **Valores:** a memória é o primeiro termo de `MemUsage`, em MiB; a CPU é `CPUPerc`, em que um núcleo vale 100 %.
     Por invocação e contentor: máximo e mediana de cada um.
   - **Passos curtos:** podem ter 0 ou 1 amostras; publica-se o número de amostras. O próprio `docker stats` gasta
     CPU no anfitrião (declarado).
6. **Confirmação da base.** Antes de cada invocação de (i), (i-b), (ii) e (iii), o orquestrador monta a configuração
   com o mesmo ambiente do filho e liga-se: `SELECT current_database()` tem de devolver a base de teste esperada, e o
   nome tem de ser um dos dois registados e não ser `visuelle_dw`, `visuelle_dw_demo`, `visuelle_dw_demo_inst`,
   `visuelle_origem`, `metabase_app` nem `postgres`. Se falhar, o passo não corre. O resultado fica numa coluna de cada
   linha dos CSV.
7. **`CREATE` e `DROP`.** Numa ligação à base de manutenção `postgres` do servidor do DW, em AUTOCOMMIT (não ao DW
   principal, ao contrário de `main_microlotes._admin`), e só com os dois nomes registados: a função recusa qualquer
   outro.
   - (i) e (i-b): `CREATE DATABASE visuelle_dw_teste_pico TEMPLATE visuelle_dw_demo_inst STRATEGY FILE_COPY`.
   - (ii): `CREATE DATABASE visuelle_dw_teste_carga`, vazia (a partir do `template1`).
   - Para apagar: `DROP DATABASE … WITH (FORCE)`.
8. **Leituras do DW principal e da demonstração.** Os invariantes e as contagens de comparação leem-se só com
   `SELECT`, em sessões com `default_transaction_read_only=on`. O `--estado` dos micro-lotes também só lê.
9. **Passos e durações.** Vêm de `ctl.execucao` da base de teste: as linhas com `execucao_id` maior do que o máximo
   antes da invocação. A duração é `extract(epoch FROM fim - inicio)`, sem arredondar. As «linhas lidas do
   `etl.fact_compra`» são o `linhas_lidas` da linha com `processo = 'etl'` e `etapa = 'fact_compra'`.
10. **Lote de pico, regra de (i).** r_linhas e r_tempo como no registo, com os 4 lotes anteriores da sessão (i)
    (2019-11-04 a 2019-11-25) e o de 2019-12-02. Classificação, pela ordem:
    - r_tempo ≤ 1,5: «dominado por custos fixos»;
    - senão, r_tempo ≤ 1,25 · r_linhas: «aproximadamente proporcional»;
    - senão: «mais do que proporcional».

    As comparações usam os valores sem arredondar.
11. **Lote inteiro.** A duração do lote é a que o `main_microlotes` imprime (`Lote.duracao_s`, o «Total» das tabelas de
    `docs/fase10_microlotes.md`), lida da saída. O r_tempo do lote é a duração do lote de 2019-12-02 a dividir pela
    mediana dos 4 anteriores. Ao lado, publicam-se o r_linhas (talões, como no registo), a mesma razão para a soma das
    linhas lidas de todos os passos do ETL do lote, e o tempo de relógio. Sem classificação.
12. **Deteção de (i-b).** Os 4 lotes anteriores de (i-b) correm sem deteção, como o registo manda, por isso a razão da
    deteção faz-se contra a referência que o registo cita: duração de `analise.deteccao` no lote de 2019-12-02 a
    dividir por 177,8 s (lote de 2019-10-28, 10/12; `fase10_microlotes.md:107`). Ao lado, os produtos que chegam ao
    dia 14 nessa semana (da saída do lote), contra os 71 de 2019-10-28. Sem classificação. As razões do
    `etl.fact_compra` e do lote em (i-b) publicam-se como repetição, também sem classificação: a regra lê só (i).
13. **Memória da carga inicial, (ii).**
    - x = linhas lidas do `etl.fact_compra` na invocação de `factos_internos`; y = `PeakWorkingSetSize` dessa
      invocação, em MB, com 1 MB = 2^20 B (como o `docker stats` e os volumes da Tab. 1.3).
    - Mínimos quadrados com ordenada na origem, e R² = 1 − SQ_res / SQ_tot.
    - Se R² ≥ 0,95: declive em MB por milhão de linhas; o volume a 8 GB e a 16 GB é x = (Y − a) / b, com Y = 8 192 e
      16 384 MB, em milhões de linhas e em múltiplos dos 3 150 684 talões, com o rótulo «extrapolação linear, não
      medida». Se o declive não for positivo, não há volume a publicar, e diz-se.
    - Se R² < 0,95: só a tabela.
14. **Incremental, (iii).** x = linhas lidas do `etl.fact_compra` em cada um dos 15 incrementos; y = duração desse
    passo, em s. *b* é o declive × 1 000 (s por mil linhas) e *a* a ordenada na origem (s). *c* = duração / linhas
    lidas × 1 000 do `etl.fact_compra` na carga inicial a 2020-02-24 de (ii). H3 confirma-se com *b* > *c* (estrito).
15. **Verificações acrescentadas** às do registo:
    - em (i) e (i-b), a referência da base avança exatamente para a data planeada em cada lote;
    - o código de saída de cada invocação é 0;
    - em (iii), o *watermark* de `origem.compra_cliente` acaba com a referência 2020-02-24.

    Como se leem as do registo:
    - **semana de pico:** `count(*)` de `dw.fact_compra` com `data_hora` em [2019-11-25, 2019-12-02), na base de teste
      depois do lote de 2019-12-02, igual ao mesmo valor no DW principal;
    - **`--estado`:** corre antes de tudo e depois de tudo, e a linha «data de referência atual» tem de dizer
      2019-10-28;
    - **invariantes do DW principal:** leem-se antes de (i) e no fim de tudo.
16. **Falhas.** Se uma verificação falhar, publica-se a falha, e os números desse passo não entram nas leituras, como
    no registo. Cada passo corre uma vez. Se uma invocação falhar por um erro do script de medição (e não do código do
    projeto), corrige-se o script, recria-se a base do passo e repete-se o passo, com o desvio publicado.
17. **Ensaio de canalização.** Antes da execução que conta, o `correr` corre `python -m src.main_microlotes --estado`
    (só leitura na base de demonstração), com o ciclo do `docker stats`, para apanhar erros de código. Não toca em
    nenhuma base de teste, e a saída não se publica.
18. **Texto a publicar.** As frases para a Tab. 1.4, o anexo, `docs/fase10_microlotes.md` e
    `docs/enquadramento_5v.md` saem de uma função do script (`texto_publicar`), escrita antes de medir, com um ramo
    por resultado possível de cada regra.

### Testes do código novo, vistos a falhar e depois a passar

Antes de qualquer medição:

- com o script em esqueleto (só as constantes; as funções levantam `NotImplementedError`), os 58 testes de
  `tests/unitarios/test_p19_escala.py` deram 57 falhas e 1 aprovado (o das datas, que só lê constantes), às 21:31:44
  UTC. Com o código, passam os 58 (21:39:50);
- cinco mutações apanhadas, com 1 a 3 falhas cada:
  - `<` em vez de `<=` no limite de 1,5;
  - `<` em vez de `<=` no limite de 1,25 · r_linhas;
  - `>` em vez de `>=` no limite de R² = 0,95;
  - `>=` em vez de `>` em *b* > *c*;
  - aceitar qualquer base com o prefixo `visuelle_dw_teste`;
- a troca da mediana pela média não era apanhada, porque os dados do teste eram simétricos. O teste passou a usar uma
  amostra assimétrica e apanha-a (1 falha);
- no commit `842c57b`, o *hook* correu a bateria unitária: 690 aprovados e 1 saltado (o do pandoc), em 17 min 56 s,
  das 21:41 às 21:59 UTC. A demora vem das threads OpenMP com a máquina partilhada, como na nota 1 de
  `resultados_empresa_d14.md`. A bateria acabou antes da primeira medição (22:00), por isso não correu ao mesmo tempo
  que nenhum passo.

### Ensaio de canalização

Às 21:40 UTC, o `ensaio` correu `python -m src.main_microlotes --estado` pelo `correr`, com o ciclo do `docker stats`:
- código 0, e a referência da demonstração é 2019-10-28;
- o PID do lançador é 7224 e o do interpretador 17148. O `sys._base_executable` é o `python.exe` de `Python314`, como o
  registo verificou a 14/12;
- pico de 181 MB, e 13 amostras por contentor, com 2,0 s de intervalo mediano.

Não tocou em nenhuma base de teste, e a saída não se publica.

## Execução que conta

Script no commit `842c57b`. Todos os passos correram a 18/12/2026 (horas em UTC, iguais às de Lisboa), um de cada vez e
em primeiro plano, a partir da raiz do *worktree*, com `S=docs/auditoria/escala-2026-12-18/p19_escala.py`:

```
python $S maquina                                                      # 22:00:16
python $S invariantes --momento antes                                  # 22:00:48
python $S criar --base visuelle_dw_teste_pico                          # 22:01:09 (11,0 s)
python $S lote --parte i --referencia 2019-11-04                       # e 11-11, 11-18, 11-25, 12-02: 22:01:25 a 22:10:06
python $S contar-pico --parte i                                        # 22:10:33
python $S apagar --base visuelle_dw_teste_pico                         # 22:10:45
python $S criar --base visuelle_dw_teste_pico                          # 22:10:59 (8,1 s)
python $S lote --parte i-b --referencia 2019-11-04                     # e 11-11, 11-18, 11-25: 22:11:14 a 22:18:33
python $S lote --parte i-b --referencia 2019-12-02 --analise tendencias,deteccao   # 22:18:51 a 22:23:33
python $S contar-pico --parte i-b                                      # 22:23:58
python $S apagar --base visuelle_dw_teste_pico                         # 22:24:08
# (ii) a 2018-01-01, 2018-07-02 e 2019-01-07, de 22:24:16 a 22:31:25, cada uma assim:
python $S criar --base visuelle_dw_teste_carga
python $S carga --referencia R --etapa criar_dw                        # depois factos_internos e google_trends
python $S apagar --base visuelle_dw_teste_carga                        # exceto depois de 2019-01-07
# (iii) sobre a base de 2019-01-07, de 22:31:37 a 22:50:26
python $S incrementos --de 1 --ate 4                                   # depois 5 a 9 e 10 a 15
python $S contar-final                                                 # 22:50:58
python $S apagar --base visuelle_dw_teste_carga                        # 22:51:03
# (ii) a 2019-10-07 e 2020-02-24, como acima, de 22:51:11 a 22:59:43; a base apagada às 22:59:54
python $S invariantes --momento depois                                 # 23:00:23
python $S ler                                                          # 23:00:25
```

O que cada processo filho correu, pelo `correr` (como `python -m`):
- **(i) e (i-b):** `python -m src.main_microlotes --base visuelle_dw_teste_pico --semanas 1`; no lote de 2019-12-02 de
  (i-b), também `--analise tendencias,deteccao`;
- **(ii),** com `DW_DB=visuelle_dw_teste_carga`: `python -m src.bootstrap.criar_dw`;
  `python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia R`; e
  `python -m src.main_etl --etapa google_trends --modo inicial --data-referencia R`;
- **(iii),** com a mesma variável: as duas etapas do `main_etl`, com `--modo incremental`, nas 15 referências.

Ao todo, foram 55 processos (10 lotes, 15 de (ii) e 30 de (iii)), 161 execuções em `ctl.execucao` das bases de teste e
2 272 amostras do `docker stats`. Nenhum passo se repetiu, e o script de medição não falhou. Nenhum lote aplicou scripts
SQL novos à base de teste: o instantâneo já tinha os 18.

## Verificações do registo

As 21 verificações passaram todas (`verificacoes.csv`: 7 por sessão de lotes e 7 gerais), por isso nenhum
número fica de fora das leituras.

| Verificação | Resultado |
|---|---|
| O lote de 2019-12-02 lê 49 475 linhas no `etl.fact_compra`, com 0 em quarentena | sim, em (i) e em (i-b) |
| A base fica com 49 475 talões na semana de 2019-11-25, como o DW principal | sim, em (i) e em (i-b): 49 475 na base de teste e no DW principal |
| Todas as execuções acabam em «sucesso» | sim: 161 execuções, e os 55 processos acabam com o código 0 |
| O DW principal fica igual | sim: `ctl.execucao` com 115 linhas e `max(execucao_id)` = 129, antes e depois; as 7 tabelas `dw.fact_*` com as mesmas contagens (por exemplo, 3 150 684 em `dw.fact_compra`) |
| O `--estado` dos micro-lotes mostra 2019-10-28 na base de demonstração | sim, antes (22:00) e depois (23:00) |
| Antes de cada passo de (ii) e (iii), a base ligada é a de teste | sim, nos 45 processos de (ii) e (iii), e também nos 10 lotes |
| No fim, nenhuma das bases criadas está em `pg_database` | sim: ficam `metabase_app`, `postgres`, `template0`, `template1`, `visuelle_dw`, `visuelle_dw_antes`, `visuelle_dw_demo` e `visuelle_dw_demo_inst`, as mesmas de antes |
| No fim de (iii), a base tem 3 150 684 linhas em `dw.fact_compra`, como o DW principal | sim, com a referência 2020-02-24 |
| Acrescentadas (decisão 15): a referência avança para a data planeada em cada lote; o código de saída é 0; a referência final de (iii) é 2020-02-24 | sim: 10 de 10 lotes, 55 de 55 processos e 2020-02-24 |

## Resultados

Durações em segundos, de `ctl.execucao`. «Lote» é a duração que o `main_microlotes` imprime e «relógio» o tempo do
processo inteiro, com o arranque. Pico em MB (1 MB = 2^20 B): o `PeakWorkingSetSize` do processo. `docker stats` em
MiB e em % de CPU (um núcleo = 100 %). Os valores completos estão em `lotes.csv`, `cargas_iniciais.csv`,
`incrementos.csv`, `passos.csv` e `docker_stats.csv`.

### 1. Lote de pico (i) e repetição (i-b)

| Sessão | Lote | `fact_compra`: lidas | `fact_compra` (s) | quarentena | `dimensoes` (s) | `fact_reposicao` (s) | `fact_relatorio_vendas` (s) | `fact_interesse_pesquisa` (s) | `tendencias` (s) | `deteccao` (s) | lote (s) | relógio (s) | pico (MB) | DW: mem. máx./med. (MiB) | DW: CPU máx./med. (%) | origem: mem. máx. (MiB) | amostras |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (i) | 2019-11-04 | 24 965 | 9,2 | 0 | 6,3 | 4,1 | 5,7 | 0,4 | 36,7 | — | 77,2 | 92,6 | 205 | 688 / 279 | 297,7 / 32,1 | 370 | 46 |
| (i) | 2019-11-11 | 23 450 | 4,7 | 0 | 3,7 | 3,2 | 4,1 | 0,4 | 34,6 | — | 65,4 | 81,1 | 206 | 775 / 410 | 288,9 / 12,3 | 362 | 41 |
| (i) | 2019-11-18 | 21 776 | 4,9 | 0 | 3,8 | 3,0 | 4,1 | 0,4 | 35,4 | — | 66,4 | 84,1 | 206 | 922 / 515 | 298,0 / 30,9 | 259 | 42 |
| (i) | 2019-11-25 | 21 331 | 5,0 | 0 | 3,7 | 3,3 | 4,2 | 0,3 | 29,3 | — | 60,5 | 73,4 | 206 | 854 / 484 | 302,1 / 25,6 | 363 | 37 |
| (i) | **2019-12-02** | **49 475** | **8,2** | 0 | 5,4 | 3,3 | 4,6 | 0,3 | 30,2 | — | 66,7 | 79,5 | 213 | 1018 / 534 | 294,1 / 20,7 | 256 | 40 |
| (i-b) | 2019-11-04 | 24 965 | 8,4 | 0 | 5,3 | 4,0 | 5,2 | 0,5 | 49,9 | — | 88,1 | 104,2 | 207 | 760 / 447 | 311,9 / 67,4 | 306 | 52 |
| (i-b) | 2019-11-11 | 23 450 | 6,4 | 0 | 4,8 | 4,0 | 5,0 | 0,3 | 42,6 | — | 78,0 | 93,5 | 206 | 802 / 437 | 309,5 / 59,1 | 344 | 47 |
| (i-b) | 2019-11-18 | 21 776 | 4,5 | 0 | 3,7 | 2,9 | 4,1 | 0,4 | 29,4 | — | 59,6 | 73,0 | 207 | 943 / 572 | 290,5 / 11,3 | 319 | 37 |
| (i-b) | 2019-11-25 | 21 331 | 4,5 | 0 | 4,0 | 3,3 | 4,3 | 0,3 | 29,3 | — | 60,4 | 73,4 | 206 | 876 / 483 | 289,9 / 18,6 | 348 | 37 |
| (i-b) | **2019-12-02** | **49 475** | **6,6** | 0 | 3,4 | 3,0 | 4,1 | 0,4 | 27,4 | **205,8** | 267,6 | 281,2 | 930 | 1013 / 899 | 294,2 / 0,5 | 338 | 139 |

Linhas lidas dos outros passos (iguais nas duas sessões): `dimensoes` 5 706 em todos os lotes; `fact_reposicao`
9 254, 13 639, 8 602, 10 052 e 8 548; `fact_relatorio_vendas` 34 674, 37 359, 39 342, 42 039 e 44 499; Google Trends
96. Somadas, as linhas lidas pelo ETL de cada lote são 74 695, 80 250, 75 522, 79 224 e 108 324.

### 2. Cargas iniciais (ii)

| Referência | Processo | `fact_compra`: lidas em s | `dimensoes` (s) | `fact_reposicao`: lidas em s | `fact_relatorio_vendas`: lidas em s | `fact_interesse_pesquisa`: lidas em s | relógio (s) | pico (MB) | DW: mem. máx. (MiB) | DW: CPU máx./med. (%) | origem: mem. máx. (MiB) | origem: CPU máx. (%) | amostras |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2018-01-01 | `criar_dw` | — | — | — | — | — | 4,0 | 60 | 178 | 5,7 / 5,6 | 160 | 5,2 | 3 |
| 2018-01-01 | `factos_internos` | 742 150 em 16,7 | 3,6 | 253 281 em 6,2 | 657 131 em 11,2 | — | 50,3 | **451** | 342 | 139,1 / 19,9 | 387 | 95,0 | 26 |
| 2018-01-01 | `google_trends` | — | — | — | — | 11 232 em 0,9 | 5,2 | 114 | 172 | 22,7 / 2,1 | 164 | 1,2 | 3 |
| 2018-07-02 | `criar_dw` | — | — | — | — | — | 3,4 | 60 | 174 | 8,8 / 4,4 | 163 | 3,1 | 2 |
| 2018-07-02 | `factos_internos` | 1 189 880 em 24,7 | 3,7 | 388 045 em 9,1 | 1 062 466 em 18,0 | — | 68,0 | **660** | 430 | 176,7 / 40,4 | 430 | 106,7 | 34 |
| 2018-07-02 | `google_trends` | — | — | — | — | 13 728 em 1,4 | 5,3 | 116 | 178 | 26,8 / 0,2 | 160 | 0,0 | 3 |
| 2019-01-07 | `criar_dw` | — | — | — | — | — | 3,5 | 60 | 174 | 10,9 / 0,2 | 167 | 4,9 | 3 |
| 2019-01-07 | `factos_internos` | 1 705 942 em 34,5 | 3,4 | 545 132 em 11,4 | 1 504 685 em 23,5 | — | 85,2 | **898** | 434 | 147,3 / 28,5 | 595 | 101,8 | 43 |
| 2019-01-07 | `google_trends` | — | — | — | — | 16 320 em 1,3 | 5,3 | 118 | 313 | 21,5 / 21,0 | 166 | 4,7 | 3 |
| 2019-10-07 | `criar_dw` | — | — | — | — | — | 3,5 | 60 | 171 | 16,1 / 8,5 | 164 | 0,0 | 2 |
| 2019-10-07 | `factos_internos` | 2 617 730 em 59,1 | 3,5 | 819 612 em 16,8 | 2 245 847 em 36,6 | — | 128,6 | **1 343** | 1 052 | 166,3 / 57,4 | 542 | 97,3 | 64 |
| 2019-10-07 | `google_trends` | — | — | — | — | 20 064 em 2,1 | 6,6 | 120 | 176 | 94,5 / 0,5 | 165 | 8,3 | 4 |
| 2020-02-24 | `criar_dw` | — | — | — | — | — | 4,3 | 59 | 173 | 8,8 / 0,0 | 164 | 0,0 | 3 |
| 2020-02-24 | `factos_internos` | 3 150 685 em 94,6 | 4,0 | 939 679 em 26,0 | 2 667 682 em 93,3 | — | 231,0 | **1 596** | 1 230 | 246,1 / 54,8 | 593 | 143,2 | 113 |
| 2020-02-24 | `google_trends` | — | — | — | — | 21 120 em 4,3 | 11,3 | 120 | 176 | 101,4 / 19,2 | 164 | 24,2 | 6 |

As linhas lidas dos talões são as do registo (742 150, 1 189 880, 1 705 942, 2 617 729 e 3 150 684 no DW principal),
mais 1 nas duas últimas referências: o talão que fica na quarentena.

Ajuste da memória (pico do processo de `factos_internos` nas linhas lidas de talões):

| Referência | Linhas lidas | Pico medido (MB) | Reta (MB) | Resíduo (MB) |
|---|---:|---:|---:|---:|
| 2018-01-01 | 742 150 | 451,1 | 446,6 | 4,4 |
| 2018-07-02 | 1 189 880 | 659,6 | 660,0 | −0,4 |
| 2019-01-07 | 1 705 942 | 898,3 | 906,0 | −7,7 |
| 2019-10-07 | 2 617 730 | 1 343,0 | 1 340,6 | 2,4 |
| 2020-02-24 | 3 150 685 | 1 595,9 | 1 594,6 | 1,3 |

### 3. Incrementos (iii)

| Incremento | `fact_compra`: lidas | `fact_compra` (s) | `dimensoes` (s) | `fact_reposicao` (s) | `fact_relatorio_vendas` (s) | relógio factos (s) | pico factos (MB) | DW: mem. máx. (MiB) | Google Trends: valores lidos em s | relógio GT (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2019-02-04 | 106 346 | 9,5 | 3,6 | 3,3 | 5,0 | 33,9 | 161 | 400 | 384 em 0,3 | 4,2 |
| 2019-03-04 | 78 872 | 6,7 | 3,1 | 3,7 | 4,4 | 30,5 | 147 | 387 | 384 em 0,3 | 4,5 |
| 2019-04-01 | 67 178 | 6,0 | 3,2 | 3,5 | 4,4 | 29,5 | 144 | 401 | 384 em 0,3 | 4,4 |
| 2019-04-29 | 78 294 | 6,9 | 3,1 | 3,6 | 5,0 | 31,0 | 148 | 534 | 384 em 0,3 | 4,2 |
| 2019-05-27 | 81 215 | 7,1 | 3,3 | 3,9 | 6,1 | 32,7 | 151 | 610 | 384 em 0,3 | 4,2 |
| 2019-06-24 | 87 334 | 7,5 | 3,2 | 4,0 | 6,7 | 33,9 | 153 | 458 | 384 em 0,3 | 4,6 |
| 2019-07-22 | 145 719 | 11,5 | 3,3 | 4,1 | 6,6 | 37,9 | 180 | 408 | 384 em 0,3 | 4,5 |
| 2019-08-19 | 114 372 | 9,9 | 3,2 | 3,8 | 5,8 | 35,2 | 165 | 565 | 384 em 0,6 | 4,8 |
| 2019-09-16 | 89 387 | 8,2 | 3,4 | 3,8 | 5,1 | 33,1 | 153 | 458 | 384 em 0,4 | 4,4 |
| 2019-10-14 | 87 395 | 8,0 | 3,2 | 5,1 | 5,5 | 34,1 | 152 | 610 | 384 em 0,5 | 4,6 |
| 2019-11-11 | 94 039 | 8,1 | 3,2 | 4,8 | 6,2 | 34,9 | 156 | 404 | 384 em 0,4 | 4,3 |
| 2019-12-09 | 114 360 | 9,9 | 3,2 | 4,4 | 7,4 | 37,2 | 166 | 460 | 384 em 0,3 | 4,2 |
| 2020-01-06 | 104 008 | 9,3 | 3,4 | 3,1 | 6,9 | 35,1 | 161 | 658 | 192 em 0,4 | 4,6 |
| 2020-02-03 | 138 008 | 11,9 | 3,2 | 2,8 | 5,0 | 35,1 | 176 | 604 | 0 em 0,1 | 4,1 |
| 2020-02-24 | 58 216 | 8,0 | 3,1 | 2,5 | 3,2 | 29,3 | 140 | 728 | 0 em 0,1 | 4,2 |

O Google Trends já não tem semanas novas depois de 2020-01-06 (as 220 semanas do ficheiro acabam antes), por isso os
dois últimos incrementos leem 0 valores.

### 4. Anfitrião e amostragem

- **Memória disponível** antes de cada processo: de 5,8 a 12,2 GiB. O mínimo foi antes do Google Trends a 2020-02-24,
  logo a seguir à maior carga.
- **`docker stats`:** intervalo real com mediana de 2,0 s em todas as invocações (a maior mediana é 2,0 s e o maior
  intervalo 3,1 s); sem erros de recolha.
- **Arranque:** a diferença entre o relógio e a duração medida dentro do processo, que é o arranque do lançador e do
  interpretador, ficou entre 0,3 e 1,2 s.
- **Typst:** não se viu nenhum processo `typst.exe` no início nem no fim de nenhum dos 55 processos. A verificação só
  olha para esses dois instantes: na revisão cética, as horas de escrita dos PDF compilados por outros processos
  mostraram uma compilação acabada às 22:02:03, a meio do primeiro lote de (i), e a bateria de testes unitários correu
  durante os dois primeiros lotes de (i-b) («Desvios», pontos 1 e 2).
- **Cache do WSL:** libertada com sucesso antes dos 55 processos.

## Aplicação mecânica da regra de leitura

**Lote de pico (regra de (i)).**
- r_linhas = 49 475 / 22 613 = 2,188. O denominador é a mediana de 24 965, 23 450, 21 776 e 21 331.
- r_tempo = 8,159 s / 4,974 s = 1,640. O denominador é a mediana de 9,179, 4,736, 4,944 e 5,004 s.
- Como 1,640 > 1,5 e 1,640 ≤ 1,25 × 2,188 = 2,735, a leitura é **«aproximadamente proporcional» (H1 confirmada)**.

**Lote inteiro e deteção (publicados sem classificação).**
- **Sessão (i):** o lote de 2019-12-02 demorou 66,7 s, contra a mediana de 65,9 s dos 4 anteriores (77,2; 65,4; 66,4;
  60,5): r_tempo do lote = 1,01. A razão das linhas é 2,19 nos talões e 1,40 na soma das linhas lidas pelo ETL do lote
  (108 324 contra a mediana de 77 373). Pelo relógio, 79,5 s contra 82,6 s (0,96).
- **Sessão (i-b):** o `etl.fact_compra` dá r_tempo = 6,586 / 5,466 = 1,205 (mediana de 8,383, 6,401, 4,531 e 4,493 s),
  com o mesmo r_linhas = 2,188. O lote de 2019-12-02, com a deteção, demorou 267,6 s, 3,87 vezes a mediana dos
  4 anteriores (69,2 s), que correram sem ela.
- **Deteção:** 205,8 s, 1,16 vezes os 177,8 s registados do lote de 2019-10-28. Nessa semana, 20 produtos chegaram ao
  dia 14 (4 com alerta do M2), contra 71 (14 com alerta) a 2019-10-28.

**Memória da carga inicial (ii).**
- Mínimos quadrados: a = 92,9 MB, declive de 476,6 MB por milhão de linhas, R² = 0,99990.
- Como R² ≥ 0,95, a leitura é **«linear no intervalo medido» (H2 confirmada)**.
- Volumes: a 8 GB, (8 192 − 92,9) / 476,6 = 16,99 milhões de linhas, 5,4 vezes os 3 150 684 talões de hoje; a 16 GB,
  34,18 milhões, 10,8 vezes. Rótulo: «extrapolação linear, não medida».

**Incremental (iii).**
- Mínimos quadrados nos 15 incrementos (de 58 216 a 145 719 linhas): *a* = 2,29 s e *b* = 0,0653 s por mil linhas
  (R² = 0,851).
- *c* = 94,649 s / 3 150 685 linhas × 1 000 = 0,0300 s por mil linhas (carga inicial a 2020-02-24).
- Como 0,0653 > 0,0300, a leitura é **«o declive da carga em massa é um limite inferior do incremental» (H3
  confirmada)**, e o texto do E16 mantém-se, com os dois números.

Os valores sem arredondar estão em `leitura.json`. Foram recalculados à parte, com `numpy.polyfit` e `numpy.median`
sobre `passos.csv` e os CSV das invocações, e coincidem.

## Texto exato a publicar

### Frases geradas pelo script (`texto_publicar`, fixadas antes de medir; saída do `ler`, sem edição)

1. [Tab. 1.4, ETL incremental (semana), «Carga hoje (medida)»; fase10] Semana de pico (2019-11-25 a 2019-12-01,
   49 475 talões; P-19, 2026-12-18): o `etl.fact_compra` demorou 8,2 s, contra 5,0 s na mediana das 4 semanas
   anteriores (22 613 talões): r_tempo = 1,64 para r_linhas = 2,19, aproximadamente proporcional (H1 confirmada).
2. [Tab. 1.4, ETL incremental, «Primeiro limite»] Na semana de pico, o tempo dos talões cresceu aproximadamente na
   proporção das linhas, como previa a extração da janela inteira para memória.
3. [Anexo; fase10] O lote inteiro de 2019-12-02 (ETL e tendências) demorou 66,7 s, 1,01 vezes a mediana dos 4
   anteriores (65,9 s); sem classificação.
4. [Anexo; fase10] Deteção na semana de pico (P-19, 2026-12-18): 205,8 s, 1,16 vezes os 177,8 s do lote de 2019-10-28
   (10/12/2026); 20 produtos chegaram ao dia 14 nessa semana (4 com alerta do M2), contra 71 a 2019-10-28. Sem
   classificação: o registo não fixa limiares para a deteção.
5. [Tab. 1.4, carga inicial (factos internos), «Carga hoje (medida)»] Pico de memória do processo Python da carga
   inicial dos factos internos (P-19, 2026-12-18; `PeakWorkingSetSize` do próprio processo, uma execução por
   referência): 451 MB com 742 150 linhas de talões lidas e 1 596 MB com 3 150 685. O pico novo não é comparável com
   os 1 439 MB de 08/11/2026: esse valor era uma soma amostrada (cerca de 10 s) do working set de vários processos
   `python`, lançadores incluídos, noutra stack; este é o pico de um só processo, lido do contador do sistema.
6. [Tab. 1.4, carga inicial, «Primeiro limite»] Pico de memória linear no intervalo medido (R² = 1,000; H2
   confirmada): 477 MB por milhão de linhas, com 93 MB na ordenada na origem. A reta chegaria a 8 GB com ≈ 17,0 milhões
   de linhas de talões (5,4 vezes os 3 150 684 de hoje) e a 16 GB com ≈ 34,2 milhões de linhas de talões (10,8 vezes
   os 3 150 684 de hoje) (extrapolação linear, não medida).
7. [Tab. 1.4, ETL incremental, «Primeiro limite»; E16] Incrementos medidos (P-19, 2026-12-18; 15 incrementos de
   2019-02-04 a 2020-02-24, de 4 semanas e o último de 3): o `etl.fact_compra` custa 0,0653 s por mil linhas lidas,
   com 2,3 s fixos (ajuste linear); na carga em massa a 2020-02-24 custou 0,0300 s por mil linhas.
8. [E16] Como 0,0653 > 0,0300, o declive da carga em massa é um limite inferior do incremental (H3 confirmada): o texto
   do E16 mantém-se, com os dois números.
9. [Todos] Uma máquina (portátil com Intel Core i7-1065G7, 31,6 GB de RAM, Windows 11 e Docker Desktop 4.73.1, com
   15,4 GiB para a VM), uma data (2026-12-18) e uma execução por passo: números de ordem de grandeza, sem intervalos de
   confiança. Durante a medição, outros processos compilaram o relatório de vez em quando (carga de CPU leve e
   intermitente).

Acrescento da revisão cética, fora do texto gerado (ver «Revisão cética», ponto 1), a publicar ao lado da frase 1 no
anexo e em `fase10` (revisto na segunda revisão cética, pelo desvio 2): «Na repetição (i-b), noutra cópia da mesma
base, o mesmo passo deu r_tempo = 1,20 (6,6 s contra 5,5 s), que cairia em "dominado por custos fixos". Dois dos
4 lotes anteriores dessa repetição correram ao mesmo tempo que a bateria de testes unitários, o que alonga o
denominador; só com os outros dois, a razão é 1,46, também abaixo de 1,5. A regra lê só (i), mas a classificação está
perto do limite de 1,5: com o ajuste dos incrementos de (iii) (cerca de 2,3 s fixos e 0,065 s por mil linhas), estes
volumes dão 1,47. Nas duas sessões, o tempo não cresce mais do que proporcionalmente (1,64 e 1,20, abaixo de
1,25 · 2,19 = 2,73): não há sinal de limite do ETL na semana de pico.»

### Tab. 1.4 (`docs/relatorio/capitulos/cap1.typ`)

Na passagem para Typst, só muda a formatação (espaços fixos nos milhares, `r#sub[...]`, `#emph[...]`).

Legenda (linha 170), novo texto entre parênteses:

```typst
(«≈»: estimativa linear, não medida; cálculos e contagens em `docs/auditoria/2026-12-14-excelencia/e16_escala.py`, com a saída de 15/12/2026; medições de escala da P-19, de 18/12/2026, no #ref(<anexo-h>), H.8).
```

Frase de abertura (linha 168), em vez de «O sistema não foi posto à prova com mais volume.»:

```typst
O sistema não foi posto à prova com mais volume do que o do Visuelle 2.0. Com estes dados, a P-19 (18/12/2026) mediu a semana com mais talões, a memória da carga inicial a 5 datas de referência e o custo dos incrementos (#ref(<anexo-h>), H.8).
```

Linha «Carga inicial (factos internos)» (linha 177):

```typst
    [Carga inicial (factos internos)], [pico de 1~596 MB num só processo Python com os 3~150~685 talões lidos a 2020-02-24, e de 451 a 1~596 MB nas 5 referências medidas, linear nas linhas (R² = 0,9999; 477 MB por milhão de linhas; P-19, 18/12/2026, `PeakWorkingSetSize` do próprio processo). Não é comparável com os 1~439 MB de 08/11/2026, uma soma amostrada de vários processos noutra stack. A janela inteira passa por um #emph[buffer] e um #emph[DataFrame], e o carregador copia-a outra vez], [toda a janela, de uma vez], [a reta chegaria a 8 GB com ≈ 17 milhões de linhas de talões (5,4×) e a 16 GB com ≈ 34 milhões (10,8×) (extrapolação linear, não medida)], [carga inicial a uma referência antiga e depois incrementos (por exemplo, mensais), sem código novo], [sim: equivalência à carga única testada (#ref(<sec-6-8>)); é o que fazem os micro-lotes; na P-19, 15 incrementos a partir de 2019-01-07 (de 4 semanas e o último de 3) chegaram aos mesmos 3~150~684 talões], [uma carga inicial maior do que a de hoje],
```

Linha «ETL incremental (semana)» (linha 178):

```typst
    [ETL incremental (semana)], [13 a 14 s para 62 a 67 mil linhas (10/12/2026, #ref(<tab-7-microlotes>)); ≈ 3 s fixos por fonte (ajuste linear). Na semana de pico (49~475 talões, 2,2 vezes a mediana das 4 anteriores; P-19, 18/12/2026), o passo dos talões demorou 8,2 s, contra 5,0 s (r#sub[tempo] = 1,64): aproximadamente proporcional (H1 confirmada; 1,20 na repetição)], [as linhas da semana], [nenhum próximo: ≈ 28 s a 10× e ≈ 2,8 min a 100×, um limite inferior (declive da carga inicial, feita sem índices secundários nem chaves estrangeiras); nos incrementos de 4 semanas da P-19, o passo dos talões custa 0,065 s por mil linhas, contra 0,030 s na carga em massa (H3 confirmada)], [a 100×, extrair por blocos, como nas reviews], [`COPY` e uma transação por fonte; blocos só nas reviews (pico de 2,7 para 0,6 GB)], [latência pedida abaixo da semana (ADR-0018)],
```

As outras linhas e o parágrafo depois da tabela ficam iguais.

### Anexo H.8 (`docs/relatorio/anexos/H.typ`, depois da H.7 e antes de `] <anexo-h>`)

```typst
=== H.8 Escala medida: semana de pico e memória da carga inicial (P-19, 18/12/2026)
<sec-h-8>
#strong[O que já se sabia.] A #ref(<tab-1-4>) era descrita, não medida. A única medição de memória da carga inicial era o pico de 1~439 MB de 08/11/2026, uma soma amostrada (cerca de 10 s) do #emph[working set] de todos os processos `python`, noutra stack. Os micro-lotes só tinham sido medidos em semanas normais, com 22 a 24 mil talões (#ref(<tab-7-microlotes>)). E o modelo de custo do ETL incremental usava o declive da carga em massa, apresentado como limite inferior.

#strong[Protocolo e ambiente.] O registo P-19 (`docs/ideias.md`) fixou as hipóteses, o desenho e a regra de leitura antes de medir, e as decisões de interpretação ficaram gravadas antes da execução. Cada passo correu uma vez, com o script `docs/auditoria/escala-2026-12-18/p19_escala.py` (commit `842c57b`), a 18/12/2026, das 22:00 às 23:00 UTC, no portátil das medições anteriores: Intel Core i7-1065G7 (4 núcleos, 8 processadores lógicos), 31,6 GB de RAM, Windows 11 Pro, Docker Desktop 4.73.1 (VM WSL2 com 8 CPU e 15,4 GiB) e Python 3.14.7; PostgreSQL 16.15, com `shared_buffers` = 128MB e `work_mem` = 4MB no DW e na origem. Em paralelo, outros processos editaram e compilaram o relatório de vez em quando (carga leve e intermitente; uma compilação acabou às 22:02, a meio do primeiro lote de (i)). E, contra o que o registo pedia, a bateria de testes unitários de outra tarefa correu das 22:11 às 22:15, durante os 2 primeiros lotes de (i-b). Nenhuma das duas cargas coincidiu com o lote de pico de (i), que a regra lê, nem com a deteção, (ii) ou (iii).
- #strong[Processos:] cada passo correu num processo próprio (55 ao todo), com a cache do WSL libertada antes. O pico de memória é o `PeakWorkingSetSize` lido dentro do próprio interpretador, porque o `python.exe` do `.venv` é um lançador: nos 55 processos, o PID do lançador e o do interpretador são diferentes.
- #strong[Contentores:] o `docker stats` do DW e da origem foi lido em ciclo durante cada processo (2~272 amostras, com 2,0 s de intervalo mediano).
- #strong[Bases:] só se escreveu em `visuelle_dw_teste_pico` (cópia do instantâneo da demonstração, a 2019-10-28) e em `visuelle_dw_teste_carga` (criada vazia). Antes de cada passo, confirmou-se a base com `current_database()`, e as duas foram apagadas no fim.
- #strong[Passos:]
  - (i) 5 micro-lotes, de 2019-11-04 a 2019-12-02. O último é a semana de pico, de 2019-11-25 a 2019-12-01.
  - (i-b) a mesma sequência noutra cópia, com a deteção no lote de pico.
  - (ii) cargas iniciais dos factos internos e do Google Trends a 5 referências.
  - (iii) 15 incrementos sobre a carga de 2019-01-07, de 4 semanas e o último de 3.
- #strong[Verificações:] todas passaram.
  - O lote de pico leu 49~475 talões, com 0 em quarentena, e a base ficou com os mesmos 49~475 talões nessa semana que o DW principal.
  - As 161 execuções acabaram em «sucesso».
  - O DW principal ficou igual: `ctl.execucao` com 115 linhas e `max(execucao_id)` = 129, e as mesmas contagens nas 7 tabelas de factos.
  - A base de demonstração continuou a 2019-10-28.
  - (iii) acabou com 3~150~684 talões, como o DW principal.
  - Não ficou nenhuma das duas bases de teste.

#strong[Texto publicado.] Gerado pelo script a partir das frases fixadas antes de medir; na passagem para Typst só mudou a formatação.

+ Semana de pico (2019-11-25 a 2019-12-01, 49~475 talões; P-19, 2026-12-18): o `etl.fact_compra` demorou 8,2 s, contra 5,0 s na mediana das 4 semanas anteriores (22~613 talões): r#sub[tempo] = 1,64 para r#sub[linhas] = 2,19, aproximadamente proporcional (H1 confirmada).
+ Na semana de pico, o tempo dos talões cresceu aproximadamente na proporção das linhas, como previa a extração da janela inteira para memória.
+ O lote inteiro de 2019-12-02 (ETL e tendências) demorou 66,7 s, 1,01 vezes a mediana dos 4 anteriores (65,9 s); sem classificação.
+ Deteção na semana de pico (P-19, 2026-12-18): 205,8 s, 1,16 vezes os 177,8 s do lote de 2019-10-28 (10/12/2026); 20 produtos chegaram ao dia 14 nessa semana (4 com alerta do M2), contra 71 a 2019-10-28. Sem classificação: o registo não fixa limiares para a deteção.
+ Pico de memória do processo Python da carga inicial dos factos internos (P-19, 2026-12-18; `PeakWorkingSetSize` do próprio processo, uma execução por referência): 451 MB com 742~150 linhas de talões lidas e 1~596 MB com 3~150~685. O pico novo não é comparável com os 1~439 MB de 08/11/2026: esse valor era uma soma amostrada (cerca de 10 s) do #emph[working set] de vários processos `python`, lançadores incluídos, noutra stack; este é o pico de um só processo, lido do contador do sistema.
+ Pico de memória linear no intervalo medido (R² = 1,000; H2 confirmada): 477 MB por milhão de linhas, com 93 MB na ordenada na origem. A reta chegaria a 8 GB com ≈ 17,0 milhões de linhas de talões (5,4 vezes os 3~150~684 de hoje) e a 16 GB com ≈ 34,2 milhões de linhas de talões (10,8 vezes os 3~150~684 de hoje) (extrapolação linear, não medida).
+ Incrementos medidos (P-19, 2026-12-18; 15 incrementos de 2019-02-04 a 2020-02-24, de 4 semanas e o último de 3): o `etl.fact_compra` custa 0,0653 s por mil linhas lidas, com 2,3 s fixos (ajuste linear); na carga em massa a 2020-02-24 custou 0,0300 s por mil linhas.
+ Como 0,0653 > 0,0300, o declive da carga em massa é um limite inferior do incremental (H3 confirmada): o texto do E16 mantém-se, com os dois números.
+ Uma máquina (portátil com Intel Core i7-1065G7, 31,6 GB de RAM, Windows 11 e Docker Desktop 4.73.1, com 15,4 GiB para a VM), uma data (2026-12-18) e uma execução por passo: números de ordem de grandeza, sem intervalos de confiança. Durante a medição, outros processos compilaram o relatório de vez em quando (carga de CPU leve e intermitente).

#strong[Nota da revisão cética.]
- #strong[Lote de pico:] na repetição (i-b), noutra cópia da mesma base, o mesmo passo deu r#sub[tempo] = 1,20 (6,6 s contra 5,5 s), que cairia em «dominado por custos fixos». Dois dos 4 lotes anteriores dessa repetição correram ao mesmo tempo que a bateria de testes, o que alonga o denominador; só com os outros dois, a razão é 1,46, também abaixo de 1,5. A regra lê só (i), mas a classificação está perto do limite de 1,5. Com o ajuste dos incrementos de (iii), cerca de 2,3 s fixos e 0,065 s por mil linhas, estes volumes dão 1,47. Nas duas sessões, o tempo não cresce mais do que proporcionalmente (1,64 e 1,20, abaixo de 1,25 · 2,19 = 2,73): não há sinal de limite do ETL na semana de pico.
- #strong[Memória:] o R² é 0,9999 (1,000 com 3 casas). O declive conta por milhão de talões lidos, mas o mesmo processo lê também as reposições e o relatório de vendas, que crescem com a referência. Por isso, a extrapolação a 8 e a 16 GB supõe que as três fontes continuam a crescer na mesma proporção.

#[
#show table: set text(size: 7pt)
#figure(kind: table, caption: [Micro-lotes da semana de pico: sessão (i) e repetição (i-b) (P-19, 18/12/2026)])[

#nota[Durações em segundos, de `ctl.execucao`. Lote: duração impressa pelo `main_microlotes`; relógio: processo inteiro, com o arranque. Pico: `PeakWorkingSetSize` do processo, em MB (2#super[20] B). Os 4 lotes anteriores de (i-b) correram sem a deteção, como pede o registo; os de 2019-11-04 e 2019-11-11 de (i-b) correram ao mesmo tempo que a bateria de testes unitários.]

#align(center)[#table(
    columns: (0.5fr, 0.9fr, 0.8fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr),
    align: (left,left,right,right,right,right,right,right,right,right,right,right,),
    table.header([Sessão], [Lote], [Talões lidos], [Talões (s)], [Dimensões (s)], [Reposições (s)], [Relatório (s)], [Tendências (s)], [Deteção (s)], [Lote (s)], [Relógio (s)], [Pico (MB)],),
    table.hline(),
    [(i)], [2019-11-04], [24~965], [9,2], [6,3], [4,1], [5,7], [36,7], [—], [77,2], [92,6], [205],
    [(i)], [2019-11-11], [23~450], [4,7], [3,7], [3,2], [4,1], [34,6], [—], [65,4], [81,1], [206],
    [(i)], [2019-11-18], [21~776], [4,9], [3,8], [3,0], [4,1], [35,4], [—], [66,4], [84,1], [206],
    [(i)], [2019-11-25], [21~331], [5,0], [3,7], [3,3], [4,2], [29,3], [—], [60,5], [73,4], [206],
    [(i)], [#strong[2019-12-02]], [#strong[49~475]], [#strong[8,2]], [5,4], [3,3], [4,6], [30,2], [—], [66,7], [79,5], [213],
    [(i-b)], [2019-11-04], [24~965], [8,4], [5,3], [4,0], [5,2], [49,9], [—], [88,1], [104,2], [207],
    [(i-b)], [2019-11-11], [23~450], [6,4], [4,8], [4,0], [5,0], [42,6], [—], [78,0], [93,5], [206],
    [(i-b)], [2019-11-18], [21~776], [4,5], [3,7], [2,9], [4,1], [29,4], [—], [59,6], [73,0], [207],
    [(i-b)], [2019-11-25], [21~331], [4,5], [4,0], [3,3], [4,3], [29,3], [—], [60,4], [73,4], [206],
    [(i-b)], [#strong[2019-12-02]], [#strong[49~475]], [#strong[6,6]], [3,4], [3,0], [4,1], [27,4], [#strong[205,8]], [267,6], [281,2], [930],
  )]

] <tab-h-7>

#figure(kind: table, caption: [Cargas iniciais dos factos internos a 5 referências (P-19, 18/12/2026)])[

#nota[Linhas lidas e duração de cada passo, de `ctl.execucao`; relógio e pico do processo de `factos_internos`. DW e origem: máximo da memória do contentor no `docker stats`, em MiB. O Google Trends e o `criar_dw` correram em processos à parte (pico de 114 a 120 MB e de 59 a 60 MB).]

#align(center)[#table(
    columns: (0.8fr, 1.1fr, 0.6fr, 1fr, 1.1fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr),
    align: (left,right,right,right,right,right,right,right,right,),
    table.header([Referência], [Talões: lidos em s], [Dimensões (s)], [Reposições: lidas em s], [Relatório: lidas em s], [Relógio (s)], [Pico (MB)], [DW (MiB)], [Origem (MiB)],),
    table.hline(),
    [2018-01-01], [742~150 em 16,7], [3,6], [253~281 em 6,2], [657~131 em 11,2], [50,3], [451], [342], [387],
    [2018-07-02], [1~189~880 em 24,7], [3,7], [388~045 em 9,1], [1~062~466 em 18,0], [68,0], [660], [430], [430],
    [2019-01-07], [1~705~942 em 34,5], [3,4], [545~132 em 11,4], [1~504~685 em 23,5], [85,2], [898], [434], [595],
    [2019-10-07], [2~617~730 em 59,1], [3,5], [819~612 em 16,8], [2~245~847 em 36,6], [128,6], [1~343], [1~052], [542],
    [2020-02-24], [3~150~685 em 94,6], [4,0], [939~679 em 26,0], [2~667~682 em 93,3], [231,0], [1~596], [1~230], [593],
  )]

] <tab-h-8>

#figure(kind: table, caption: [Incrementos de 4 semanas sobre a carga de 2019-01-07 (P-19, 18/12/2026)])[

#nota[Talões: linhas lidas e duração do `etl.fact_compra`; relógio e pico do processo de `factos_internos` (o Google Trends correu à parte, em 4,1 a 4,8 s de relógio). O último incremento tem 3 semanas.]

#align(center)[#table(
    columns: (0.9fr, 0.8fr, 0.6fr, 0.6fr, 0.6fr),
    align: (left,right,right,right,right,),
    table.header([Referência], [Talões lidos], [Talões (s)], [Relógio (s)], [Pico (MB)],),
    table.hline(),
    [2019-02-04], [106~346], [9,5], [33,9], [161],
    [2019-03-04], [78~872], [6,7], [30,5], [147],
    [2019-04-01], [67~178], [6,0], [29,5], [144],
    [2019-04-29], [78~294], [6,9], [31,0], [148],
    [2019-05-27], [81~215], [7,1], [32,7], [151],
    [2019-06-24], [87~334], [7,5], [33,9], [153],
    [2019-07-22], [145~719], [11,5], [37,9], [180],
    [2019-08-19], [114~372], [9,9], [35,2], [165],
    [2019-09-16], [89~387], [8,2], [33,1], [153],
    [2019-10-14], [87~395], [8,0], [34,1], [152],
    [2019-11-11], [94~039], [8,1], [34,9], [156],
    [2019-12-09], [114~360], [9,9], [37,2], [166],
    [2020-01-06], [104~008], [9,3], [35,1], [161],
    [2020-02-03], [138~008], [11,9], [35,1], [176],
    [2020-02-24], [58~216], [8,0], [29,3], [140],
  )]

] <tab-h-9>
]

Evidência: `docs/auditoria/2026-12-14-excelencia/resultados_escala.md` (decisões antes de medir, execução, verificações, aplicação da regra e revisão cética) e `docs/auditoria/escala-2026-12-18/` (script, CSV das invocações, dos passos, do `docker stats`, da máquina e das verificações).
```

Se o `#nota` não aceitar texto antes de `#align`, segue-se o modelo da H.7, que usa a mesma estrutura.

### `docs/fase10_microlotes.md`: secção nova, depois da 4.1

```markdown
### 4.2 Semana de pico (P-19, 2026-12-18)

Medição pré-registada (P-19 em `docs/ideias.md`); decisões, verificações, regra aplicada e evidências em
`docs/auditoria/2026-12-14-excelencia/resultados_escala.md` e `docs/auditoria/escala-2026-12-18/`. Mesma máquina
(Windows 11, 31,6 GB de RAM, Docker Desktop 4.73.1), numa cópia do instantâneo (`visuelle_dw_teste_pico`), nunca na
base de demonstração. Cada lote correu no seu processo, com a cache do WSL libertada antes; os 5 lotes avançam de
2019-10-28 até à semana de maior volume (2019-11-25 a 2019-12-01, com a Black Friday).

| Passo | Lote 2019-11-04 | Lote 2019-11-11 | Lote 2019-11-18 | Lote 2019-11-25 | Lote 2019-12-02 (pico) |
|---|---|---|---|---|---|
| `etl.dimensoes` | 6,3 s | 3,7 s | 3,8 s | 3,7 s | 5,4 s |
| `etl.fact_compra` (linhas lidas) | 24 965 em 9,2 s | 23 450 em 4,7 s | 21 776 em 4,9 s | 21 331 em 5,0 s | 49 475 em 8,2 s |
| `etl.fact_reposicao` | 9 254 em 4,1 s | 13 639 em 3,2 s | 8 602 em 3,0 s | 10 052 em 3,3 s | 8 548 em 3,3 s |
| `etl.fact_relatorio_vendas` (lidas) | 34 674 em 5,7 s | 37 359 em 4,1 s | 39 342 em 4,1 s | 42 039 em 4,2 s | 44 499 em 4,6 s |
| `etl.fact_interesse_pesquisa` | 96 em 0,4 s | 96 em 0,4 s | 96 em 0,4 s | 96 em 0,3 s | 96 em 0,3 s |
| `analise.tendencias` | 36,7 s | 34,6 s | 35,4 s | 29,3 s | 30,2 s |
| **Total do lote** | **77,2 s** | **65,4 s** | **66,4 s** | **60,5 s** | **66,7 s** |
| Pico de memória do processo | 205 MB | 206 MB | 206 MB | 206 MB | 213 MB |

Leitura (regra registada):
- **Talões:** o passo dos talões demorou 8,2 s com 49 475 linhas, contra 5,0 s na mediana das 4 semanas anteriores
  (22 613 linhas): r_tempo = 1,64 para r_linhas = 2,19, **aproximadamente proporcional** (H1 confirmada).
- **Repetição:** noutra cópia (i-b), o mesmo passo deu 6,6 s contra 5,5 s (r_tempo = 1,20), abaixo do limite de 1,5.
  Dois dos 4 lotes anteriores dessa repetição correram ao mesmo tempo que a bateria de testes unitários; só com os
  outros dois, a razão é 1,46. A classificação está perto do limite de 1,5: cerca de 2,3 s do passo são fixos. Nas
  duas sessões, o tempo não cresce mais do que proporcionalmente, por isso não há sinal de limite do ETL na semana de
  pico.
- **O lote inteiro quase não mudou:** 66,7 s, 1,01 vezes a mediana dos 4 anteriores. O passo dos talões cresceu cerca de
  3 s, menos do que a variação das tendências de lote para lote (29,3 a 36,7 s).
- **Deteção na semana de pico** (i-b, com `--analise tendencias,deteccao`): 205,8 s, 1,16 vezes os 177,8 s do lote de
  2019-10-28. Nessa semana só 20 produtos chegaram ao dia 14 (4 com alerta do M2), contra 71, o que condiz com a
  deteção reler todo o histórico em cada lote.
- **Alcance:** uma máquina, uma data e uma execução por lote. Durante a medição, outros processos compilaram o relatório
  de vez em quando (uma compilação acabou a meio do primeiro lote), e a bateria de testes unitários correu durante os
  2 primeiros lotes de (i-b), contra o que o registo pedia. Nenhuma das duas coincidiu com o lote de pico de (i) nem
  com a deteção.

Na mesma medição, a carga inicial dos factos internos e os incrementos de 4 semanas também foram medidos. O pico de
memória do processo é linear nas linhas lidas, com 477 MB por milhão de talões. Nos incrementos, os talões custam
0,065 s por mil linhas, contra 0,030 s na carga em massa. Os pormenores estão no relatório (Tab. 1.4 e Anexo H.8).
```

### `docs/enquadramento_5v.md`: linhas da tabela «Escala»

Título da secção, em vez de «Escala (estimada a partir das medições atuais, não demonstrada)»:

```markdown
## Escala (medida ao volume atual e na semana de pico; a 10× e a 100×, estimada, não demonstrada)
```

As duas primeiras linhas da tabela:

```markdown
| Carga inicial dos factos internos | pico de 1 596 MB num só processo Python com os 3,15 M talões (P-19, 18/12/2026), linear nas linhas: 477 MB por milhão de talões; não comparável com os 1 439 MB de 08/11/2026 (soma amostrada de vários processos) | a reta chega a 8 GB com ≈ 17 M talões e a 16 GB com ≈ 34 M (extrapolação linear, não medida) | carga inicial a uma referência antiga e depois incrementos (equivalência testada; na P-19, 15 incrementos chegam aos mesmos 3 150 684 talões) |
| ETL incremental (semana) | 13–14 s para 62–67 mil linhas (10/12/2026); na semana de pico (49 475 talões, 2,2 vezes uma semana normal), os talões passaram de 5,0 para 8,2 s, aproximadamente proporcional (P-19, 18/12/2026) | nenhum próximo: ≈ 28 s a 10×, ≈ 2,8 min a 100× (limite inferior: no incremental, os talões custam 0,065 s por mil linhas; na carga em massa, 0,030) | a 100×, extração por blocos, como nas reviews |
```

Linha da fonte:

```markdown
Fonte: relatório, §1.4, tabela «Caminho de escala»; `docs/auditoria/2026-12-14-excelencia/e16_escala.py`; P-19 (`docs/auditoria/2026-12-14-excelencia/resultados_escala.md`).
```

## Observações descritivas (fora da regra de leitura)

1. **Lote de pico, perto do limite.** A regra classifica pela sessão (i) (r_tempo = 1,64). A repetição (i-b) dá 1,20,
   mas com o denominador alongado pela bateria de testes, que correu durante 2 dos 4 lotes anteriores; só com os
   outros dois (4,531 e 4,493 s), dá 6,586 / 4,512 = 1,46 («Desvios», ponto 2).
   - O ajuste de (iii) (2,29 s fixos e 0,0653 s por mil linhas) prevê, para 49 475 contra 22 613 linhas,
     (2,29 + 3,23) / (2,29 + 1,48) = 1,47, quase em cima do limite de 1,5.
   - Com estes volumes, a parte fixa e a variável do passo dos talões têm o mesmo tamanho. Por isso a classificação
     depende de variações de 1 a 2 s entre execuções.
   - O primeiro lote de cada sessão, logo a seguir à cópia da base, foi o mais lento (9,2 e 8,4 s). Os dois
     coincidiram com cargas em paralelo (uma compilação do relatório em (i) e a bateria de testes em (i-b)), por isso
     não se separa o efeito da cópia do efeito dessas cargas. A mediana não depende do primeiro lote: com qualquer
     valor nesse lote, o r_tempo de (i) fica entre 1,64 e 1,69.
2. **O lote inteiro e a deteção não dependem da semana.** O lote de pico demorou o mesmo que os outros (1,01 vezes a
   mediana). Na deteção, o tempo subiu 16 % face a 10/12 com menos produtos avaliados (20 contra 71), o que condiz com a
   Tab. 1.4: a análise relê todo o histórico em cada lote.
3. **Memória.**
   - **Ordenada na origem:** é de 93 MB. Os processos que não carregam factos ficam perto disso: 59 a 60 MB no
     `criar_dw` e 114 a 120 MB no Google Trends. Os lotes ficam em 205 a 213 MB, e o lote com a deteção em 930 MB.
   - **Leave-one-out:** sem uma das 5 referências, o declive fica entre 475,6 e 479,3 MB por milhão.
   - **O que o declive mede:** o processo também lê as reposições e o relatório, que crescem com a referência, por isso
     o declive é «por milhão de talões lidos», e não só o custo dos talões.
   - **A 10×:** com 31,5 milhões de talões, a reta dá 15 110 MB (cerca de 14,8 GB). O valor anterior da Tab. 1.4, de
     cerca de 14 GB a 10×, vinha dos 1 439 MB, que não são comparáveis; a proximidade é coincidência. A frase a
     publicar segue o registo (8 GB e 16 GB).
   - **Contentores:** o pico do processo Python não inclui o PostgreSQL. Na carga a 2020-02-24, o contentor do DW chegou
     a 1 230 MiB e o da origem a 593 MiB.
4. **Incremental.**
   - **Leave-one-out:** sem um dos 15 incrementos, *b* fica entre 0,0613 e 0,0769 s por mil linhas, sempre acima de
     *c*. Sem o último (3 semanas, 58 216 linhas em 8,0 s), *b* = 0,0769.
   - ***c* noutra referência:** a carga em massa a 2019-10-07 deu 59,1 s para 2 617 730 linhas (0,0226 s por mil). O E16
     usava 0,0286, de 10/12; *b* fica acima dos três.
   - **Só para contexto** (extrapolação linear, não medida, fora do registo e não para publicar): com *b*, o passo dos
     talões de uma semana a 10× demoraria cerca de 17,5 s, e não os cerca de 9,7 s do E16.
5. **Carga a 2020-02-24.** Comparada com a de 2019-10-07, o relatório de vendas demorou 93,3 s, contra 36,6 s, para
   19 % mais linhas, e o processo 231 s, contra 129 s. A memória disponível no anfitrião antes do passo era de 10,5 GiB;
   não se mediu paginação. Não entra em nenhuma regra: *c* usa só o passo dos talões.
6. **CPU do DW.** Chegou a cerca de 300 % (3 núcleos) nas tendências de cada lote, pelos *workers* paralelos do
   PostgreSQL.

## Desvios

1. **Agentes em paralelo** (declarado antes de medir): outros agentes editaram o relatório e compilaram o Typst de vez
   em quando. Não se viu `typst.exe` no início nem no fim de nenhum dos 55 processos. Na revisão cética, as horas de
   escrita dos ficheiros deram as horas (UTC):
   - edições de ficheiros do relatório e da apresentação às 21:59, 22:01, 22:08 e 22:11;
   - quatro compilações do relatório, com o PDF escrito às 21:58:29, 22:00:25, 22:02:03 e 22:11:13 (a hora de início
     não se conhece). As duas primeiras acabaram antes do primeiro processo (22:01:25). A de 22:02:03 acabou a meio do
     lote de 2019-11-04 de (i) (22:01:25 a 22:02:57), 4 s depois do fim do passo dos talões desse lote (22:01:50 a
     22:01:59). A de 22:11:13 acabou entre processos, depois da cópia da base de (i-b) e antes do primeiro lote
     (22:11:14).

   Sem efeito na leitura: o lote de 2019-11-04 entra só na mediana dos 4 lotes anteriores de (i), e, com qualquer valor
   nesse lote, o r_tempo fica entre 1,64 e 1,69, sempre «aproximadamente proporcional». Não se encontrou nenhuma carga
   durante o lote de pico de (i) (22:08:47 a 22:10:06).
2. **Bateria de testes unitários durante (i-b)** (não declarado antes; encontrado na revisão cética).
   - O *hook* deste ramo correu a bateria das 21:41 às 21:59, antes da primeira medição (22:00).
   - Mas a bateria correu outra vez durante a medição. Às 22:11:25, um commit de outra tarefa no repositório principal
     (`396205d`, ramo `excelencia`; o Git fixa a hora do commit antes de correr o *hook*) fez o *hook* correr
     `pytest -m unitario`. A pasta temporária dessa sessão do pytest (`pytest-1295`) tem ficheiros das 22:11:33 às
     22:14:58. O registo diz que a P-19 nunca corre ao mesmo tempo que a bateria de testes, e nesses 3,5 min não se
     cumpriu. O script não o detetou, porque só procurava o `typst.exe`.
   - **Passos atingidos:** os lotes de 2019-11-04 (22:11:14 a 22:12:58) e de 2019-11-11 (22:13:25 a 22:14:58) de (i-b),
     com os dois passos dos talões (22:11:39 a 22:11:47 e 22:13:49 a 22:13:56). Nesses dois lotes, as tendências
     demoraram 49,9 e 42,6 s, contra 27,4 a 29,4 s nos outros três de (i-b), e o passo dos talões 8,4 e 6,4 s, contra
     4,5 s nos dois lotes seguintes.
   - **Passos não atingidos:** toda a sessão (i) (22:01 a 22:10), a deteção de (i-b) (22:18:51 a 22:23:33), e (ii) e
     (iii) (desde 22:24).
   - **Efeito na leitura:** nenhum. A regra lê só a sessão (i) (decisão 10, registada antes de medir), e (i-b)
     publica-se sem classificação. Mas as razões de (i-b) que dependem dos 4 lotes anteriores têm o denominador
     alongado: 1,20 no passo dos talões e 3,87 no lote inteiro. Só com os 2 lotes anteriores sem a bateria, a razão do
     passo dos talões é 6,586 / 4,512 = 1,46.
   - **Sem repetição:** o registo fixa uma execução por passo, e a decisão 16 só prevê repetir um passo por erro do
     script de medição.
3. **Ordem de (iii)** entre as cargas de (ii): decisão 1, declarada antes.
4. Não se encontraram mais desvios: nenhum passo se repetiu, nenhuma verificação falhou, e nenhuma base fora das duas
   registadas recebeu escritas. O DW principal, a demonstração e o instantâneo só foram lidos. O instantâneo foi lido
   como modelo do `CREATE DATABASE … TEMPLATE`.

## Revisão cética (2026-12-18, depois da execução)

1. **H1 confirma-se pela regra, mas com pouca margem.** O r_tempo de (i), 1,64, está a 0,14 do limite de 1,5, e a
   repetição (i-b) ficaria abaixo dele (1,20; 1,46 só com os lotes de (i-b) que não coincidiram com a bateria de
   testes, «Desvios», ponto 2). A conclusão robusta, comum às duas sessões, é a negativa: não há crescimento mais do
   que proporcional (1,64 e 1,20, contra 2,73). Por isso a frase gerada publica-se com o acrescento da secção
   «Texto exato a publicar», sem mudar a leitura mecânica.
2. **Uma execução por passo.** Entre sessões, o mesmo lote variou até 1,7 s no passo dos talões e até 13 s nas
   tendências. Os números são de ordem de grandeza, como o registo diz.
3. **H2 com 5 pontos e uma variável que arrasta outras.** O R² é alto (0,9999), e o declive é estável no leave-one-out.
   Mas o intervalo medido vai de 0,74 a 3,15 milhões de talões, e os 8 GB e os 16 GB ficam 5 e 11 vezes acima. O
   comportamento do pandas e do `COPY` a esse volume não foi medido, e o rótulo «extrapolação linear, não medida» é
   necessário.
4. **H3 com *b* de um intervalo estreito** (58 a 146 mil linhas, R² = 0,85). Ainda assim, *b* > *c* em todos os
   subconjuntos com menos um ponto e para os três valores de *c* conhecidos. A causa provável é a que o E16 já
   apontava: a carga em massa corre sem índices secundários nem chaves estrangeiras, e o incremental mantém os índices
   do facto. A causa não foi medida.
5. **A medição perturba pouco, mas não nada** (e houve cargas de fora, nos desvios 1 e 2).
   - O `docker stats` em ciclo arranca um processo `docker` a cada 2 s.
   - A cache do WSL libertada antes de cada passo põe todos os passos a frio no sistema operativo, mas não nos
     `shared_buffers`.
   - As duas condições são iguais em todos os passos e não favorecem nenhum lado da regra.
6. **Recálculo independente:** as razões, as regressões e *c* foram recalculados com `numpy` a partir dos CSV, e
   coincidem com o script até à última casa.

## Segunda revisão cética (2026-12-18, 23:15 a 23:40, depois dos commits `9ef4a07` e `6836a9d`)

Feita com código próprio, que não importa o script, e só com leituras nas bases.

- **Registo contra o script.** O texto da P-19 em `docs/ideias.md` é igual em `e722cf5` e em `c5c4033`, e o script e os
  testes são os do commit `842c57b` (21:41), sem mudanças depois. As decisões (`eb10ee4`, 21:28) e o script são
  anteriores à primeira medição (22:00). O script segue o registo:
  - as mesmas referências, um processo por invocação e o `PeakWorkingSetSize` lido no próprio interpretador (nos 55
    processos, o PID do lançador difere do do interpretador, e o `sys._base_executable` é o `python.exe` de
    `Python314`);
  - o `docker stats` em ciclo, as métricas e as verificações do registo;
  - as hipóteses e os limiares sem mudança.

  Os 55 processos correram um de cada vez, sem sobreposição, com a cache libertada («ok») e o código 0. A ordem é a
  da decisão 1. O x da memória são as linhas lidas do `etl.fact_compra`, que lê só `origem.compra_cliente`
  (`src/main_etl.py:192-193`), como o registo pede.
- **Recálculo** a partir de `passos.csv`, `cargas_iniciais.csv` e `incrementos.csv`:
  - **lote de pico (i):** r_linhas = 49 475 / 22 613 = 2,18790; r_tempo = 8,159 / 4,974 = 1,64037. Como
    1,5 < 1,64037 ≤ 2,73487 (1,25 · r_linhas), a leitura é «aproximadamente proporcional»;
  - **memória:** *a* = 92,888 MB, declive de 476,629 MB por milhão de linhas e R² = 0,999904. Chega-se a 8 GB com
    16,992 milhões de linhas (5,39 vezes) e a 16 GB com 34,180 milhões (10,85 vezes);
  - **incremental:** *a* = 2,2891 s, *b* = 0,06525 s por mil linhas e R² = 0,8508. *c* = 94,649 / 3 150 685 × 1 000
    = 0,03004, e *b* > *c*;
  - **leave-one-out:** o declive da memória fica entre 475,6 e 479,3 MB por milhão e *b* entre 0,0613 e 0,0769.

  Tudo coincide com `leitura.json`. Os 58 testes de `tests/unitarios/test_p19_escala.py` passam, e falham com cada uma
  de 6 mutações feitas numa cópia do script: `<` no limite de 1,5, `>` no de R² = 0,95, `>=` em *b* > *c*, a média em
  vez da mediana, qualquer base com o prefixo `visuelle_dw_teste` e a extrapolação sem a guarda do declive.
- **Bases** (às 23:25, só com `SELECT`, em sessões só de leitura):
  - **`visuelle_dw`:** `ctl.execucao` com 115 linhas e máximo 129 (a última execução acabou a 2026-12-15), as mesmas
    contagens nas 7 tabelas `dw.fact_*`, 2 620 MB e 49 475 talões na semana de pico.
  - **`visuelle_dw_demo` e `visuelle_dw_demo_inst`:** iguais entre si, com `ctl.execucao` de 28 linhas (a última acabou
    a 2026-12-10) e a referência 2019-10-28. Têm os 18 scripts, o último aplicado a 2026-12-15 às 09:46, as mesmas
    contagens das 7 tabelas de factos e 1 565 MB cada uma.
  - O `--estado` mostra 2019-10-28 na base de demonstração, e `pg_database` não tem nenhuma das duas bases de teste.
  - Os ficheiros publicados não têm palavras-passe nem URL de ligação.
- **Achados:**
  - **Cargas em paralelo:** os desvios 1 e 2, com as horas. A bateria de testes correu durante 2 lotes de (i-b), o que
    o registo proíbe e não estava declarado. Não muda nenhuma leitura.
  - **Correções no texto a publicar:**
    - a nota da revisão cética passa a dizer que a repetição (i-b) teve 2 lotes sob a bateria de testes (1,46 sem
      eles);
    - na Tab. 1.4, o R² passa a 0,9999: arredondado a 3 casas, dava «1,000», que parece um ajuste exato. A frase
      gerada fica como saiu do script;
    - o anexo passa a dizer que o declive é por milhão de talões lidos, mas que o processo também lê as reposições e o
      relatório de vendas, por isso a extrapolação supõe que as três fontes crescem na mesma proporção;
    - na Tab. 1.4, «15 incrementos de 4 semanas» passa a dizer que o último tem 3;
    - a legenda da Tab. 1.4 está na linha 170 (e não na 169), e a frase de abertura deixa de repetir «volume»;
    - na `fase10`, a explicação causal do lote inteiro dá lugar aos números (o passo dos talões cresce cerca de 3 s,
      menos do que a variação das tendências entre lotes), e a da deteção passa a «condiz com»;
    - o arranque dos processos vai de 0,3 s, e não de 0,5 s, a 1,2 s.
  - **Typst:** o texto Typst corrigido (legenda, abertura, as duas linhas da Tab. 1.4 e o H.8 inteiro) compila numa
    cópia do relatório sem erros nem avisos novos, e passa as verificações de `src/utils/relatorio.py`: remissões,
    palavras proibidas e voz do grupo, citações e glifos. Só falha a dos números-chave, porque a cópia fora do
    repositório não encontra os CSV.

## Ficheiros

Em `docs/auditoria/escala-2026-12-18/`:
- `p19_escala.py`: o script (commit `842c57b`; testes em `tests/unitarios/test_p19_escala.py`);
- `lotes.csv`, `cargas_iniciais.csv` e `incrementos.csv`: uma linha por processo, com o comando, a base confirmada, os
  tempos, os PID, o pico, a memória do anfitrião, a cache, o Typst e os resumos do `docker stats`;
- `passos.csv`: as 161 execuções de `ctl.execucao` das bases de teste;
- `docker_stats.csv`: as 2 272 amostras;
- `maquina.csv`: CPU, RAM, Windows, Docker Desktop, memória da VM e a configuração dos dois PostgreSQL;
- `operacoes.csv`: os `CREATE` e `DROP`;
- `contagens.csv`, `invariantes.csv` e `verificacoes.csv`: as verificações;
- `leitura.json`: a regra aplicada, sem arredondar;
- `execucao_2026-12-18.txt`: a saída de cada processo;
- os registos em bruto, de onde o `ler` volta a gerar tudo: `invocacoes.jsonl`, `operacoes.jsonl`,
  `verificacoes.jsonl` e `invariantes.jsonl`. Entram no Git com `git add -f`, porque o `.gitignore` ignora `*.jsonl`
  para as cópias de conjuntos de dados; estes são registos da medição, com 0,5 MB ao todo.
