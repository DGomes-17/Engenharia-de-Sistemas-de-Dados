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
