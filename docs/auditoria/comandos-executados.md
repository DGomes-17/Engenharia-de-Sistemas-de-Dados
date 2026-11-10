# Comandos executados na auditoria (2026-11-07 e 2026-11-08)

Todos os comandos foram executados num **clone limpo temporário** do repositório (fora do OneDrive) com um ambiente virtual próprio, contra uma stack Docker isolada (projeto Compose `zaza_auditoria`, portas 15434 origem / 15433 DW / 13000 Metabase, nomes de contentores `zaza_auditoria_*`, volumes próprios). O repositório principal não foi alterado. Palavras-passe estão redigidas. Durações medidas pelo registo da auditoria (`run.sh`); os tempos do próprio repositório para a mesma máquina de desenvolvimento do colega estão em `docs/validacao_e2e.md`.

Desvios face ao README, todos documentados: `.env` copiado de `.env.example` e alterado nas portas, em `DADOS_ORIGEM_DIR` e com `COMPOSE_PROJECT_NAME`; `docker compose` chamado sempre com `-p zaza_auditoria` e um ficheiro *override* que só muda `container_name`; `up` com `--wait`; papel SQL só de leitura `auditoria_ro` criado nas bases isoladas; testes repetidos por ficheiro/por teste para respeitar o limite de 10 minutos por comando da ferramenta.

## Notas de execução

- 2026-11-07 21:08:30: As linhas up-bases (rc=127), bd (rc=1) e pytest-fase0 (6 failed) acima resultaram de um erro do auditor (caminho relativo ./dcz.sh dentro do run.sh); as bases nao tinham arrancado. Repetidas a seguir com caminho absoluto.
- 2026-11-08 13:14:26: i8-pytest-idempotente foi interrompido pelo Claude Code (pouca memoria no sistema) apos 2 testes; repetido por ficheiro em primeiro plano a seguir.
- 2026-11-08 14:43:05: m7 falhou por PYTHONPATH (script fora da raiz) e m8 por falta de CONNECT em [redigido] (o configurar_metabase do repositorio revoga CONNECT de PUBLIC: ponto forte); corrigidos a seguir.
- 2026-11-08 18:24:20: As duas linhas c5-completo com rc=1 (18:12 e 18:20) sao um artefacto do auditor: a copia da sessao anterior ainda corria quando foi lancada outra; a segunda fez DROP DATABASE WITH (FORCE) da base temporaria da primeira (erros: database visuelle_dw_teste_f5_covid does not exist / server closed the connection). Nao e defeito do repositorio. Repetido sozinho a seguir.
- 2026-11-08 18:57:30: Correcao da nota anterior sobre i8: o shell foi terminado pelo Claude Code, mas o processo pytest continuou e concluiu com 4 passed, 204 deselected em 448 s (evidencias/i8-pytest-idempotente.out). Os 4 testes foram ainda repetidos por ficheiro (t1, t2, t4, t6), todos aprovados.

## Resumo

| etiqueta | início | duração | código | comando |
|---|---|---|---|---|
| clone-limpo | 2026-11-07 20:56:58 | 5s | rc=0 | `git clone --no-hardlinks <clone principal> <scratchpad>/zaza_clean` |
| venv | 2026-11-07 20:57:16 | 0.0s | rc=0 | `/c/Users/al80884/AppData/Local/Programs/Python/Python314/python.exe -m venv .venv` |
| pip-install | 2026-11-07 20:57:53 | 0.0s | rc=0 | `.venv/Scripts/python.exe -m pip install -r requirements.txt` |
| config | 2026-11-07 21:06:27 | 2.6s | rc=0 | `.venv/Scripts/python.exe -m src.config` |
| pytest-fase0-config | 2026-11-07 21:06:30 | 4.2s | rc=1 | `.venv/Scripts/python.exe -m pytest tests/test_fase0_config.py -ra -q` |
| up-bases | 2026-11-07 21:07:25 | 0.2s | rc=127 | `./dcz.sh up -d --wait --wait-timeout 180 postgres_origem postgres_dw` |
| integridade | 2026-11-07 21:07:30 | 2.3s | rc=0 | `.venv/Scripts/python.exe -m src.utils.integridade verificar` |
| bd | 2026-11-07 21:07:33 | 6.7s | rc=1 | `.venv/Scripts/python.exe -m src.utils.bd` |
| pytest-fase0 | 2026-11-07 21:07:40 | 28.3s | rc=1 | `.venv/Scripts/python.exe -m pytest tests/test_fase0_bases.py tests/test_fase0_docker.py tests/test_fase0_integ` |
| up-bases | 2026-11-07 21:08:31 | 19.2s | rc=0 | `/c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/dc` |
| bd | 2026-11-07 21:09:08 | 10.4s | rc=0 | `.venv/Scripts/python.exe -m src.utils.bd` |
| pytest-fase0 | 2026-11-07 21:09:19 | 25.3s | rc=0 | `.venv/Scripts/python.exe -m pytest tests/test_fase0_bases.py tests/test_fase0_docker.py tests/test_fase0_integ` |
| criar-ro | 2026-11-07 21:11:16 | - | rc=0 | `docker exec psql < criar_ro.sql (papel auditoria_ro, so leitura, nas bases isoladas origem e dw)` |
| p1-importar-origem | 2026-11-07 21:10:26 | 214.0s | rc=0 | `.venv/Scripts/python.exe -m src.bootstrap.importar_origem` |
| p2-criar-dw | 2026-11-07 21:14:02 | 15.9s | rc=0 | `.venv/Scripts/python.exe -m src.bootstrap.criar_dw` |
| p3-etl-dimensoes | 2026-11-07 21:14:21 | 30.0s | rc=0 | `.venv/Scripts/python.exe -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24` |
| p4-criar-dw-atualizar | 2026-11-07 21:14:53 | 9.0s | rc=0 | `.venv/Scripts/python.exe -m src.bootstrap.criar_dw --atualizar` |
| p5-etl-factos-inicial | 2026-11-07 21:15:05 | 411.0s | rc=0 | `.venv/Scripts/python.exe -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24` |
| p6-etl-gtrends-inicial | 2026-11-07 21:21:56 | 12.6s | rc=0 | `.venv/Scripts/python.exe -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24` |
| p7-analise-todas | 2026-11-07 21:22:10 | 742.0s | rc=0 | `.venv/Scripts/python.exe -m src.main_analise --etapa todas --data-referencia 2020-02-24` |
| p8-verificar-fase5 | 2026-11-07 21:34:32 | 7.7s | rc=0 | `.venv/Scripts/python.exe -m src.utils.verificar_fase5` |
| p9-verificar-fase6 | 2026-11-07 21:34:40 | 29.5s | rc=0 | `.venv/Scripts/python.exe -m src.utils.verificar_fase6` |
| impressao-antes | 2026-11-08 00:51:09 | 34.3s | rc=0 | `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465` |
| reconciliar-fase8 | 2026-11-08 00:51:44 | 0.2s | rc=0 | `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465` |
| i1-etl-dimensoes-2 | 2026-11-08 00:52:00 | 14.3s | rc=0 | `.venv/Scripts/python.exe -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24` |
| i2-etl-factos-incremental-2 | 2026-11-08 00:52:15 | 27.9s | rc=0 | `.venv/Scripts/python.exe -m src.main_etl --etapa factos_internos --modo incremental --data-referencia 2020-02-` |
| i3-etl-gtrends-incremental-2 | 2026-11-08 00:52:43 | 5.4s | rc=0 | `.venv/Scripts/python.exe -m src.main_etl --etapa google_trends --modo incremental --data-referencia 2020-02-24` |
| i4-analise-todas-2 | 2026-11-08 00:52:49 | 834.5s | rc=0 | `.venv/Scripts/python.exe -m src.main_analise --etapa todas --data-referencia 2020-02-24` |
| i5-impressao-depois | 2026-11-08 01:06:44 | 35.6s | rc=0 | `.venv/Scripts/python.exe /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-4` |
| i6-comparar-impressoes | 2026-11-08 01:07:21 | 0.3s | rc=0 | `.venv/Scripts/python.exe /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-4` |
| i7-git-status-clone-limpo | 2026-11-08 01:07:21 | 2.0s | rc=0 | `git status --short --ignored` |
| i8-pytest-idempotente | 2026-11-08 01:07:24 | 450.9s | rc=0 | `.venv/Scripts/python.exe -m pytest -k idempotente -m not lento and not completo -ra -q --durations=10` |
| t1-idempotente-f3 | 2026-11-08 13:14:27 | 83.1s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra tests/test_fase3_factos.py::test_reexecucao_a_mesma_data_e_idempoten` |
| t2-idempotente-f4 | 2026-11-08 13:15:55 | 70.7s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra tests/test_fase4_google_trends.py::test_reexecucao_a_mesma_data_e_id` |
| t3-rapida-f0-f1-f2 | 2026-11-08 13:17:08 | 215.9s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=10 -m not lento and not completo tests/test_fase0_bases.` |
| t4-idempotente-f5 | 2026-11-08 13:21:02 | 1448.2s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra tests/test_fase5_analise.py::test_reexecucao_e_idempotente` |
| t5-rapida-f3 | 2026-11-08 13:45:11 | 1034.7s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo -k not idempotente tests` |
| t6-idempotente-f6 | 2026-11-08 14:03:17 | 909.2s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra tests/test_fase6_previsao.py::test_reexecucao_da_previsao_e_idempote` |
| t7-rapida-f4 | 2026-11-08 14:18:26 | 189.2s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo -k not idempotente tests` |
| t8-rapida-f5 | 2026-11-08 14:22:00 | 162.4s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo -k not idempotente tests` |
| t9-rapida-f6 | 2026-11-08 14:24:43 | 76.9s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo -k not idempotente tests` |
| m1-configurar-metabase | 2026-11-08 14:26:17 | 3.8s | rc=0 | `.venv/Scripts/python.exe -m src.bootstrap.configurar_metabase` |
| m2-up-metabase | 2026-11-08 14:26:21 | 3.4s | rc=0 | `/c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/dc` |
| m3-espera-health | 2026-11-08 14:28:28 | 123s | rc=0 | `curl /api/health ate 200 (maximo 600 s)` |
| m4-provisionar | 2026-11-08 14:28:32 | 307.2s | rc=0 | `.venv/Scripts/python.exe -m src.metabase.provisionar` |
| m5-verificar-fase7 | 2026-11-08 14:33:39 | 155.5s | rc=0 | `.venv/Scripts/python.exe -m src.utils.verificar_fase7` |
| m6-provisionar-verificar | 2026-11-08 14:36:15 | 123.7s | rc=0 | `.venv/Scripts/python.exe -m src.metabase.provisionar --verificar` |
| m7-metabase-api | 2026-11-08 14:38:54 | 0.6s | rc=1 | `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465` |
| m8-query-execution | 2026-11-08 14:38:54 | 2.5s | rc=1 | `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465` |
| t10-rapida-f7 | 2026-11-08 14:38:57 | 223.2s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo tests/test_fase7_metabas` |
| m7-metabase-api | 2026-11-08 14:43:05 | 82.1s | rc=0 | `env PYTHONPATH=. .venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/` |
| m8a-grant-connect | 2026-11-08 14:44:28 | - | rc=0 | `docker exec psql: GRANT CONNECT ON DATABASE [redigido] TO auditoria_ro (base isolada)` |
| m8-query-execution | 2026-11-08 14:44:28 | 2.7s | rc=0 | `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465` |
| c1-completo | 2026-11-08 14:50:10 | 258.0s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 tests/test_fase3_factos.py::test_carga_completa_reconc` |
| c2-completo | 2026-11-08 14:54:41 | 287.1s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase3_factos.py::test_carga_completa_quaren` |
| c3-completo | 2026-11-08 14:59:29 | 769.3s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase3_factos.py::test_nenhum_passo_incremen` |
| c4-completo | 2026-11-08 15:12:32 | 1032.7s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase3_factos.py::test_equivalencia_incremen` |
| c5-completo | 2026-11-08 18:12:14 | 504.4s | rc=1 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase5_analise.py::test_anomalia_sinaliza_ma` |
| c5-completo | 2026-11-08 18:20:16 | 23.3s | rc=1 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase5_analise.py::test_anomalia_sinaliza_ma` |
| c5-completo | 2026-11-08 18:24:21 | 396.2s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase5_analise.py::test_anomalia_sinaliza_ma` |
| l1-lento | 2026-11-08 18:31:42 | 136.7s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase1_reimportacao.py::test_recriar_produz_` |
| l2-lento | 2026-11-08 18:33:59 | 71.9s | rc=0 | `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase1_reimportacao.py::test_falha_a_meio_de` |
| git-status-final | 2026-11-08 18:58:49 | - | rc=0 | `git status --short --ignored (clone principal): so ficheiros novos em docs/auditoria/` |
| dcz-stop | 2026-11-08 18:58:53 | - | rc=0 | `docker compose -p zaza_auditoria stop (contentores parados; volumes mantidos)` |

## Etapa 0 — preparação

### `clone-limpo` — 2026-11-07 20:56:58 · 5s · rc=0

Comando: `git clone --no-hardlinks <clone principal> <scratchpad>/zaza_clean`

### `venv` — 2026-11-07 20:57:16 · 0.0s · rc=0

Comando: `/c/Users/al80884/AppData/Local/Programs/Python/Python314/python.exe -m venv .venv`

### `pip-install` — 2026-11-07 20:57:53 · 0.0s · rc=0

Comando: `.venv/Scripts/python.exe -m pip install -r requirements.txt`

```text
Downloading wrapt-2.6.0.dev1-cp314-cp314-win_amd64.whl (106 kB)
Using cached tzdata-2026.6-py2.py3-none-any.whl (348 kB)
Installing collected packages: wrapt, tzdata, typing-extensions, threadpoolctl, python-dotenv, pygments, psycopg2-binary, pluggy, packaging, numpy, narwhals, in
Successfully installed SQLAlchemy-2.1.8 cloudpickle-3.1.2 colorama-0.4.6 formulaic-1.2.2 iniconfig-2.3.1 interface-meta-2.0.1 joblib-1.6.0 narwhals-2.28.0 numpy
[notice] A new release of pip is available: 26.2.1 -> 26.3
[notice] To update, run: C:\Users\al80884\AppData\Local\Temp\claude\812d9f5035d7d2d6\9f964c33-4653-465d-8c37-43841b3f0ab6\scratchpad\zaza_clean\.venv\Scripts\py
```

### `config` — 2026-11-07 21:06:27 · 2.6s · rc=0

Comando: `.venv/Scripts/python.exe -m src.config`

```text
Pasta dos dados:  C:\Users\al80884\OneDrive - UTAD\Documentos\MESTRADO\minho\1�ANO\1�Semestre\ESD\TP\visuelle2
  ok  sales.csv                      13,067,793 bytes
  ok  customer_data.csv             116,379,833 bytes
  ok  price_discount_series.csv       8,081,940 bytes
  ok  restocks.csv                   16,844,442 bytes
  ok  vis2_gtrends_data.csv              78,653 bytes
```

### `pytest-fase0-config` — 2026-11-07 21:06:30 · 4.2s · rc=1

Comando: `.venv/Scripts/python.exe -m pytest tests/test_fase0_config.py -ra -q`

```text
E       AssertionError: Pastas em falta: ['data/landing/gtrends']
E       assert not ['data/landing/gtrends']
tests\test_fase0_config.py:86: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_fase0_config.py::test_estrutura_de_pastas_da_fase0 - Assert...
1 failed, 14 passed in 1.49s
```

### `criar-ro` — 2026-11-07 21:11:16 · - · rc=0

Comando: `docker exec psql < criar_ro.sql (papel auditoria_ro, so leitura, nas bases isoladas origem e dw)`

## Etapa 1 — arranque da stack e verificações de fase 0

### `up-bases` — 2026-11-07 21:07:25 · 0.2s · rc=127

Comando: `./dcz.sh up -d --wait --wait-timeout 180 postgres_origem postgres_dw`

```text
 Container zaza_auditoria_dw Started
 Container zaza_auditoria_origem Started
 Container zaza_auditoria_origem Waiting
 Container zaza_auditoria_dw Waiting
 Container zaza_auditoria_origem Healthy
 Container zaza_auditoria_dw Healthy
```

### `up-bases` — 2026-11-07 21:08:31 · 19.2s · rc=0

Comando: `/c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/dcz.sh up -d --wait --wait-timeout 180 postgres_origem postgres_dw`

```text
 Container zaza_auditoria_dw Started
 Container zaza_auditoria_origem Started
 Container zaza_auditoria_origem Waiting
 Container zaza_auditoria_dw Waiting
 Container zaza_auditoria_origem Healthy
 Container zaza_auditoria_dw Healthy
```

### `integridade` — 2026-11-07 21:07:30 · 2.3s · rc=0

Comando: `.venv/Scripts/python.exe -m src.utils.integridade verificar`

```text
OK � os 5 CSV coincidem com o manifesto.
```

### `bd` — 2026-11-07 21:07:33 · 6.7s · rc=1

Comando: `.venv/Scripts/python.exe -m src.utils.bd`

```text
origem  origem@localhost:15434/visuelle_origem   -> visuelle_origem | PostgreSQL 16.15 (Debian 16.15-1.pgdg13+2) on x86_64-pc-linux-gnu | TZ=UTC
dw      dw@localhost:15433/visuelle_dw           -> visuelle_dw | PostgreSQL 16.15 (Debian 16.15-1.pgdg13+2) on x86_64-pc-linux-gnu | TZ=UTC
```

### `bd` — 2026-11-07 21:09:08 · 10.4s · rc=0

Comando: `.venv/Scripts/python.exe -m src.utils.bd`

```text
origem  origem@localhost:15434/visuelle_origem   -> visuelle_origem | PostgreSQL 16.15 (Debian 16.15-1.pgdg13+2) on x86_64-pc-linux-gnu | TZ=UTC
dw      dw@localhost:15433/visuelle_dw           -> visuelle_dw | PostgreSQL 16.15 (Debian 16.15-1.pgdg13+2) on x86_64-pc-linux-gnu | TZ=UTC
```

### `pytest-fase0` — 2026-11-07 21:07:40 · 28.3s · rc=1

Comando: `.venv/Scripts/python.exe -m pytest tests/test_fase0_bases.py tests/test_fase0_docker.py tests/test_fase0_integridade.py -ra -q`

```text
.........                                                                [100%]
9 passed in 20.97s
```

### `pytest-fase0` — 2026-11-07 21:09:19 · 25.3s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest tests/test_fase0_bases.py tests/test_fase0_docker.py tests/test_fase0_integridade.py -ra -q`

```text
.........                                                                [100%]
9 passed in 20.97s
```

## Etapa 1 — pipeline do README (passos 4–8)

### `p1-importar-origem` — 2026-11-07 21:10:26 · 214.0s · rc=0

Comando: `.venv/Scripts/python.exe -m src.bootstrap.importar_origem`

```text
  origem.cliente                       665,285
  origem.lancamento_produto_loja       106,850
  origem.venda_semanal_relatorio     1,282,200
  origem.desconto_semanal            1,282,200
  origem.reposicao                     949,766
  origem.compra_cliente              3,184,162
```

### `p2-criar-dw` — 2026-11-07 21:14:02 · 15.9s · rc=0

Comando: `.venv/Scripts/python.exe -m src.bootstrap.criar_dw`

```text
  aplicado 07_google_trends.sql
  aplicado 08_factos_analiticos.sql
  aplicado 09_ml.sql
  aplicado 10_vistas.sql
  aplicado 11_vistas_bi.sql
Estrutura do DW criada: esquemas raw, stg, dw, ml, ctl
```

### `p3-etl-dimensoes` — 2026-11-07 21:14:21 · 30.0s · rc=0

Comando: `.venv/Scripts/python.exe -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24`

```text
  dim_produto                                   5,577
  dim_loja                                        129
  dim_data                                      2,922
  dim_modelo                                       26
  raw_versoes_novas                            11,283
  quarentena_Q07                                  222
```

### `p4-criar-dw-atualizar` — 2026-11-07 21:14:53 · 9.0s · rc=0

Comando: `.venv/Scripts/python.exe -m src.bootstrap.criar_dw --atualizar`

```text
DW atualizado: nada a aplicar (j� estava atualizado)
```

### `p5-etl-factos-inicial` — 2026-11-07 21:15:05 · 411.0s · rc=0

Comando: `.venv/Scripts/python.exe -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24`

```text
  fact_relatorio_vendas.stg                 1,280,416
  fact_relatorio_vendas.facto               1,280,416
  fact_relatorio_vendas.quarentena              3,382
  fact_relatorio_vendas.q_Q01                   3,381
  fact_relatorio_vendas.q_Q02                       1
  fact_relatorio_vendas.q_Q08                       0
```

### `p6-etl-gtrends-inicial` — 2026-11-07 21:21:56 · 12.6s · rc=0

Comando: `.venv/Scripts/python.exe -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24`

```text
  stg                                          21,120
  facto                                        21,120
  quarentena                                        9
  q_Q09                                             3
  q_Q10                                             6
  q_Q08                                             0
```

### `p7-analise-todas` — 2026-11-07 21:22:10 · 742.0s · rc=0

Comando: `.venv/Scripts/python.exe -m src.main_analise --etapa todas --data-referencia 2020-02-24`

```text
          A_GT            -0.041 -0.047 -0.034
          A_MOMENTUM       0.052 -0.006 -0.019
          A_MOMENTUM_ACEL  0.057 -0.006 -0.017
          A_MOMENTUM_GT    0.051 -0.005 -0.023
[ 221.6s] previsao: conclu�da (COMMIT)
Resumo: {'tendencias': {'painel': 4521954, 'linhas': 13685, 'facto': 13685, 'alerta_normal': 3583, 'alerta_queda_anomala': 115, 'alerta_subida_anomala': 77}, 'd
```

### `p8-verificar-fase5` — 2026-11-07 21:34:32 · 7.7s · rc=0

Comando: `.venv/Scripts/python.exe -m src.utils.verificar_fase5`

```text
  OK     4. chaves estrangeiras por validar (dw, ml)                            0
  OK     5. revalida��o: M2 (tal�es D1�14) melhor do que M0 nas 3 m�tricas      True
  OK     5. sensibilidade: 9 defini��es de par ativo                            9
  OK     execu��es da an�lise presas 'em_curso'                                 0
  OK     �ltima execu��o de cada etapa da an�lise com sucesso                   {'deteccao': 'sucesso', 'sensibilidade': 'sucesso', 'tendencias': 'sucesso'}
18/18 verifica��es OK
```

### `p9-verificar-fase6` — 2026-11-07 21:34:40 · 29.5s · rc=0

Comando: `.venv/Scripts/python.exe -m src.utils.verificar_fase6`

```text
  OK     3. ml.comparacao_atributo: linhas (3 tipos x 3 h x 7 modelos x 2 per�odos)  126
  OK     3. vista = m�tricas em Python (n, MAE, MASE, WAPE, vi�s)                    126
  OK     3. vista, n�vel produto = ml.avaliacao_deteccao (oficial)                   5
  OK     4. chaves estrangeiras por validar (dw, ml)                                 0
  OK     4. �ltima execu��o da etapa previsao com sucesso                            sucesso
13/13 verifica��es OK
```

## Etapa 1 — impressão digital e reconciliação com a Fase 8

### `impressao-antes` — 2026-11-08 00:51:09 · 34.3s · rc=0

Comando: `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/impressao_dw.py /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/evidencias/impressao-antes.json`

```text
ctl.quarentena: (3618, 'Q01,Q02,Q03,Q04,Q05,Q07,Q09,Q10')
ctl.quarentena_por_regra: [('Q01', 3381), ('Q02', 1), ('Q03', 1), ('Q04', 1), ('Q05', 3), ('Q07', 222), ('Q09', 3), ('Q10', 6)]
ctl.quarentena_detecao: (3840,)
ctl.execucao: (10, 10, 0)
ctl.erro: (0,)
dims: [('dim_produto', 5579), ('dim_loja', 129), ('dim_atributo', 98), ('dim_data', 2922), ('dim_modelo', 26)]
```

### `reconciliar-fase8` — 2026-11-08 00:51:44 · 0.2s · rc=0

Comando: `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/reconciliar_fase8.py /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/evidencias/impressao-antes.json /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/zaza_clean /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/evidencias/reconciliacao-fase8.md`

```text
| origem.importacao | 4 | 4 | igual |
| origem.lancamento_produto_loja | 106850 | 106850 | igual |
| origem.loja | 129 | 129 | igual |
| origem.produto | 5577 | 5577 | igual |
| origem.reposicao | 949766 | 949766 | igual |
| origem.venda_semanal_relatorio | 1282200 | 1282200 | igual |
```

## Etapa 1 — idempotência (2.ª execução à mesma data de referência)

### `i1-etl-dimensoes-2` — 2026-11-08 00:52:00 · 14.3s · rc=0

Comando: `.venv/Scripts/python.exe -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24`

```text
  dim_produto                                   5,577
  dim_loja                                          0
  dim_data                                      2,922
  dim_modelo                                       26
  raw_versoes_novas                                 0
  quarentena_Q07                                  222
```

### `i2-etl-factos-incremental-2` — 2026-11-08 00:52:15 · 27.9s · rc=0

Comando: `.venv/Scripts/python.exe -m src.main_etl --etapa factos_internos --modo incremental --data-referencia 2020-02-24`

```text
  fact_relatorio_vendas.lidas                       0
  fact_relatorio_vendas.raw                         0
  fact_relatorio_vendas.stg                         0
  fact_relatorio_vendas.facto                       0
  fact_relatorio_vendas.quarentena                  0
  fact_relatorio_vendas.q_Q08                       0
```

### `i3-etl-gtrends-incremental-2` — 2026-11-08 00:52:43 · 5.4s · rc=0

Comando: `.venv/Scripts/python.exe -m src.main_etl --etapa google_trends --modo incremental --data-referencia 2020-02-24`

```text
  raw                                               0
  stg                                               0
  facto                                             0
  quarentena                                        0
  q_Q10                                             0
  q_Q08                                             0
```

### `i4-analise-todas-2` — 2026-11-08 00:52:49 · 834.5s · rc=0

Comando: `.venv/Scripts/python.exe -m src.main_analise --etapa todas --data-referencia 2020-02-24`

```text
          A_GT            -0.041 -0.047 -0.034
          A_MOMENTUM       0.052 -0.006 -0.019
          A_MOMENTUM_ACEL  0.057 -0.006 -0.017
          A_MOMENTUM_GT    0.051 -0.005 -0.023
[ 287.2s] previsao: conclu�da (COMMIT)
Resumo: {'tendencias': {'painel': 4521954, 'linhas': 13685, 'facto': 0, 'alerta_normal': 3583, 'alerta_queda_anomala': 115, 'alerta_subida_anomala': 77}, 'detec
```

### `i5-impressao-depois` — 2026-11-08 01:06:44 · 35.6s · rc=0

Comando: `.venv/Scripts/python.exe /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/impressao_dw.py /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/evidencias/impressao-depois.json`

```text
ctl.quarentena: (3618, 'Q01,Q02,Q03,Q04,Q05,Q07,Q09,Q10')
ctl.quarentena_por_regra: [('Q01', 3381), ('Q02', 1), ('Q03', 1), ('Q04', 1), ('Q05', 3), ('Q07', 222), ('Q09', 3), ('Q10', 6)]
ctl.quarentena_detecao: (4284,)
ctl.execucao: (20, 20, 0)
ctl.erro: (0,)
dims: [('dim_produto', 5579), ('dim_loja', 129), ('dim_atributo', 98), ('dim_data', 2922), ('dim_modelo', 26)]
```

### `i6-comparar-impressoes` — 2026-11-08 01:07:21 · 0.3s · rc=0

Comando: `.venv/Scripts/python.exe /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/comparar_impressoes.py /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/evidencias/impressao-antes.json /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/evidencias/impressao-depois.json`

```text
  dw:stg.reposicao                              linhas 939678 -> 0  conteudo_igual=False
--- resumo (antes -> depois) ---
  ctl.quarentena_detecao: [3840]  ->  [4284]
  ctl.execucao: [10, 10, 0]  ->  [20, 20, 0]
  stg_linhas: [['compra_cliente', 3150684], ['interesse_pesquisa', 21120], ['loja', 129], ['produto', 5577], ['relatorio_vendas', 1280416], ['reposicao', 939678
--- estado_factos iguais: True
```

### `i7-git-status-clone-limpo` — 2026-11-08 01:07:21 · 2.0s · rc=0

Comando: `git status --short --ignored`

```text
!! src/etl/__pycache__/
!! src/etl/extratores/__pycache__/
!! src/etl/loaders/__pycache__/
!! src/etl/transforms/__pycache__/
!! src/utils/__pycache__/
!! tests/__pycache__/
```

### `i8-pytest-idempotente` — 2026-11-08 01:07:24 · 450.9s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -k idempotente -m not lento and not completo -ra -q --durations=10`

```text
2.23s setup    tests/test_fase3_factos.py::test_reexecucao_a_mesma_data_e_idempotente
2.15s setup    tests/test_fase4_google_trends.py::test_reexecucao_a_mesma_data_e_idempotente
2.10s setup    tests/test_fase6_previsao.py::test_reexecucao_da_previsao_e_idempotente
2.08s setup    tests/test_fase5_analise.py::test_reexecucao_e_idempotente
(2 durations < 0.005s hidden.  Use -vv to show these durations.)
4 passed, 204 deselected in 448.16s (0:07:28)
```

## Etapa 1 — baterias de testes

### `t1-idempotente-f3` — 2026-11-08 13:14:27 · 83.1s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra tests/test_fase3_factos.py::test_reexecucao_a_mesma_data_e_idempotente`

```text
.                                                                        [100%]
1 passed in 77.35s (0:01:17)
```

### `t2-idempotente-f4` — 2026-11-08 13:15:55 · 70.7s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra tests/test_fase4_google_trends.py::test_reexecucao_a_mesma_data_e_idempotente`

```text
.                                                                        [100%]
1 passed in 44.50s
```

### `t3-rapida-f0-f1-f2` — 2026-11-08 13:17:08 · 215.9s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=10 -m not lento and not completo tests/test_fase0_bases.py tests/test_fase0_config.py tests/test_fase0_docker.py tests/test_fase0_integridade.py tests/test_fase1_origem.py tests/test_fase2_dw.py`

```text
10.72s call     tests/test_fase2_dw.py::test_dimensoes_nao_criam_watermarks
7.60s call     tests/test_fase1_origem.py::test_cobertura_parcial_do_relatorio_preservada
5.30s call     tests/test_fase1_origem.py::test_descontos_por_semana_do_ciclo
5.01s call     tests/test_fase0_bases.py::test_origem_e_dw_sao_servidores_distintos
4.41s call     tests/test_fase1_origem.py::test_reimportacao_sem_recriar_e_recusada_sem_alterar_dados
97 passed in 212.09s (0:03:32)
```

### `t4-idempotente-f5` — 2026-11-08 13:21:02 · 1448.2s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra tests/test_fase5_analise.py::test_reexecucao_e_idempotente`

```text
.                                                                        [100%]
1 passed in 1444.41s (0:24:04)
```

### `t5-rapida-f3` — 2026-11-08 13:45:11 · 1034.7s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo -k not idempotente tests/test_fase3_factos.py`

```text
487.61s call     tests/test_fase3_factos.py::test_equivalencia_incremental_vs_carga_unica_periodo_curto
143.18s call     tests/test_fase3_factos.py::test_retoma_de_carga_incremental_interrompida
137.59s call     tests/test_fase3_factos.py::test_retoma_da_carga_inicial_interrompida
55.14s call     tests/test_fase3_factos.py::test_falha_simulada_nao_deixa_factos_nem_watermark
53.93s call     tests/test_fase3_factos.py::test_retoma_recusa_estados_inconsistentes
19 passed, 5 deselected in 1032.29s (0:17:12)
```

### `t6-idempotente-f6` — 2026-11-08 14:03:17 · 909.2s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra tests/test_fase6_previsao.py::test_reexecucao_da_previsao_e_idempotente`

```text
.                                                                        [100%]
1 passed in 905.17s (0:15:05)
```

### `t7-rapida-f4` — 2026-11-08 14:18:26 · 189.2s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo -k not idempotente tests/test_fase4_google_trends.py`

```text
77.74s call     tests/test_fase4_google_trends.py::test_equivalencia_incremental_vs_carga_unica
34.70s call     tests/test_fase4_google_trends.py::test_modos_recusados_nao_alteram_nada
25.84s call     tests/test_fase4_google_trends.py::test_disponibilidade_semana_a_semana
25.29s call     tests/test_fase4_google_trends.py::test_falha_simulada_nao_deixa_facto_nem_watermark
15.92s call     tests/test_fase4_google_trends.py::test_ficheiro_diferente_do_manifesto_e_recusado
22 passed, 1 deselected in 187.02s (0:03:07)
```

### `t8-rapida-f5` — 2026-11-08 14:22:00 · 162.4s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo -k not idempotente tests/test_fase5_analise.py`

```text
60.41s call     tests/test_fase5_analise.py::test_painel_par_semana
39.79s setup    tests/test_fase5_analise.py::test_indicadores_reais_nao_mudam_com_dados_posteriores
34.73s call     tests/test_fase5_analise.py::test_origem_movel_nao_usa_alvos_futuros
5.00s call     tests/test_fase5_analise.py::test_indicadores_reais_nao_mudam_com_dados_posteriores
4.42s call     tests/test_fase5_analise.py::test_analise_recusa_referencias_invalidas
16 passed, 2 deselected in 160.32s (0:02:40)
```

### `t9-rapida-f6` — 2026-11-08 14:24:43 · 76.9s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo -k not idempotente tests/test_fase6_previsao.py`

```text
27.46s call     tests/test_fase6_previsao.py::test_vista_de_avaliacao_igual_as_metricas_python
21.10s call     tests/test_fase6_previsao.py::test_previsoes_nao_usam_informacao_posterior
6.70s call     tests/test_fase6_previsao.py::test_sazonal_ingenuo_reproduz_a_analise_exploratoria
4.26s call     tests/test_fase6_previsao.py::test_comparacao_emparelhada
4.21s call     tests/test_fase6_previsao.py::test_previsao_recusa_referencias_invalidas
11 passed, 1 deselected in 74.96s (0:01:14)
```

### `t10-rapida-f7` — 2026-11-08 14:38:57 · 223.2s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 -m not lento and not completo tests/test_fase7_metabase.py`

```text
116.52s call     tests/test_fase7_metabase.py::test_seis_dashboards_criados_e_todos_os_cartoes_com_dados
42.77s call     tests/test_fase7_metabase.py::test_todas_as_consultas_devolvem_dados_com_os_filtros
18.04s call     tests/test_fase7_metabase.py::test_taloes_e_relatorio_separados_e_iguais_aos_factos
14.72s call     tests/test_fase7_metabase.py::test_metabase_ligado_ao_dw_so_de_leitura
12.53s call     tests/test_fase7_metabase.py::test_avaliacao_igual_a_comparacao_da_fase6
32 passed in 222.24s (0:03:42)
```

### `c1-completo` — 2026-11-08 14:50:10 · 258.0s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=5 tests/test_fase3_factos.py::test_carga_completa_reconcilia_com_a_origem`

```text
.                                                                        [100%]
============================= slowest 5 durations =============================
243.10s setup    tests/test_fase3_factos.py::test_carga_completa_reconcilia_com_a_origem
10.20s call     tests/test_fase3_factos.py::test_carga_completa_reconcilia_com_a_origem
0.80s teardown tests/test_fase3_factos.py::test_carga_completa_reconcilia_com_a_origem
1 passed in 256.46s (0:04:16)
```

### `c2-completo` — 2026-11-08 14:54:41 · 287.1s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase3_factos.py::test_carga_completa_quarentena_e_indicadores`

```text
.                                                                        [100%]
============================= slowest 3 durations =============================
277.33s setup    tests/test_fase3_factos.py::test_carga_completa_quarentena_e_indicadores
5.68s call     tests/test_fase3_factos.py::test_carga_completa_quarentena_e_indicadores
0.73s teardown tests/test_fase3_factos.py::test_carga_completa_quarentena_e_indicadores
1 passed in 285.49s (0:04:45)
```

### `c3-completo` — 2026-11-08 14:59:29 · 769.3s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase3_factos.py::test_nenhum_passo_incremental_carrega_informacao_futura`

```text
.                                                                        [100%]
============================= slowest 3 durations =============================
765.26s setup    tests/test_fase3_factos.py::test_nenhum_passo_incremental_carrega_informacao_futura
0.39s teardown tests/test_fase3_factos.py::test_nenhum_passo_incremental_carrega_informacao_futura
(1 durations < 0.005s hidden.  Use -vv to show these durations.)
1 passed in 767.63s (0:12:47)
```

### `c4-completo` — 2026-11-08 15:12:32 · 1032.7s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase3_factos.py::test_equivalencia_incremental_vs_carga_unica`

```text
.                                                                        [100%]
============================= slowest 3 durations =============================
1018.74s setup    tests/test_fase3_factos.py::test_equivalencia_incremental_vs_carga_unica
9.83s call     tests/test_fase3_factos.py::test_equivalencia_incremental_vs_carga_unica
0.97s teardown tests/test_fase3_factos.py::test_equivalencia_incremental_vs_carga_unica
1 passed in 1031.00s (0:17:11)
```

### `c5-completo` — 2026-11-08 18:12:14 · 504.4s · rc=1

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase5_analise.py::test_anomalia_sinaliza_marco_de_2020`

```text
.                                                                        [100%]
============================= slowest 3 durations =============================
386.69s call     tests/test_fase5_analise.py::test_anomalia_sinaliza_marco_de_2020
(2 durations < 0.005s hidden.  Use -vv to show these durations.)
1 passed in 394.11s (0:06:34)
```

### `c5-completo` — 2026-11-08 18:20:16 · 23.3s · rc=1

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase5_analise.py::test_anomalia_sinaliza_marco_de_2020`

```text
.                                                                        [100%]
============================= slowest 3 durations =============================
386.69s call     tests/test_fase5_analise.py::test_anomalia_sinaliza_marco_de_2020
(2 durations < 0.005s hidden.  Use -vv to show these durations.)
1 passed in 394.11s (0:06:34)
```

### `c5-completo` — 2026-11-08 18:24:21 · 396.2s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase5_analise.py::test_anomalia_sinaliza_marco_de_2020`

```text
.                                                                        [100%]
============================= slowest 3 durations =============================
386.69s call     tests/test_fase5_analise.py::test_anomalia_sinaliza_marco_de_2020
(2 durations < 0.005s hidden.  Use -vv to show these durations.)
1 passed in 394.11s (0:06:34)
```

### `l1-lento` — 2026-11-08 18:31:42 · 136.7s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase1_reimportacao.py::test_recriar_produz_exatamente_o_mesmo_resultado`

```text
.                                                                        [100%]
============================= slowest 3 durations =============================
132.06s call     tests/test_fase1_reimportacao.py::test_recriar_produz_exatamente_o_mesmo_resultado
(2 durations < 0.005s hidden.  Use -vv to show these durations.)
1 passed in 135.12s (0:02:15)
```

### `l2-lento` — 2026-11-08 18:33:59 · 71.9s · rc=0

Comando: `.venv/Scripts/python.exe -m pytest -q -ra --durations=3 tests/test_fase1_reimportacao.py::test_falha_a_meio_deixa_a_base_como_estava`

```text
.                                                                        [100%]
============================= slowest 3 durations =============================
66.18s call     tests/test_fase1_reimportacao.py::test_falha_a_meio_deixa_a_base_como_estava
(2 durations < 0.005s hidden.  Use -vv to show these durations.)
1 passed in 69.70s (0:01:09)
```

## Etapa 1 — Metabase (passo 9 do README)

### `m1-configurar-metabase` — 2026-11-08 14:26:17 · 3.8s · rc=0

Comando: `.venv/Scripts/python.exe -m src.bootstrap.configurar_metabase`

```text
Utilizador s� de leitura '[redigido]': criado; SELECT em 14 objetos do esquema dw (sem raw, stg, ml, ctl nem factos ao n�vel do tal�o)
Base de metadados do Metabase '[redigido]' (dono '[redigido]'): criada
Seguinte: docker compose --env-file .env -f docker/docker-compose.yml up -d metabase
```

### `m2-up-metabase` — 2026-11-08 14:26:21 · 3.4s · rc=0

Comando: `/c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/dcz.sh up -d metabase`

```text
 Container zaza_auditoria_metabase Creating
 Container zaza_auditoria_metabase Created
 Container zaza_auditoria_dw Waiting
 Container zaza_auditoria_dw Healthy
 Container zaza_auditoria_metabase Starting
 Container zaza_auditoria_metabase Started
```

### `m3-espera-health` — 2026-11-08 14:28:28 · 123s · rc=0

Comando: `curl /api/health ate 200 (maximo 600 s)`

```text
api/health=ok codigo=200 apos 123s
```

### `m4-provisionar` — 2026-11-08 14:28:32 · 307.2s · rc=0

Comando: `.venv/Scripts/python.exe -m src.metabase.provisionar`

```text
  OK    6 � Qualidade dos dados e quarentena          6 � Watermarks por fonte                                          8 linhas
  OK    6 � Qualidade dos dados e quarentena          6 � Quarentena por regra de qualidade                             8 linhas
  OK    6 � Qualidade dos dados e quarentena          6 � Problemas por regra                                           8 linhas
  OK    6 � Qualidade dos dados e quarentena          6 � Qualidade das s�ries do Google Trends                         6 linhas
Todos os cart�es devolveram dados.
Abrir: http://localhost:13000  (utilizador admin@nunalie.local)
```

### `m5-verificar-fase7` — 2026-11-08 14:33:39 · 155.5s · rc=0

Comando: `.venv/Scripts/python.exe -m src.utils.verificar_fase7`

```text
  OK     3. Metabase ligado ao DW com o utilizador s� de leitura                        [redigido]
  OK     3. dashboards no Metabase                                                      ['1 � Tend�ncias por categoria, cor e tecido', '2 � Dete��o precoce e al
  OK     3. cart�es executados no Metabase com dados                                    (43, [])
  OK     3. partilha p�blica desativada                                                 False
  OK     3. grupos sem administra��o: sem SQL nativo nem descargas                      True
12/12 verifica��es OK
```

### `m6-provisionar-verificar` — 2026-11-08 14:36:15 · 123.7s · rc=0

Comando: `.venv/Scripts/python.exe -m src.metabase.provisionar --verificar`

```text
  OK    6 � Qualidade dos dados e quarentena          6 � Cobertura dos produtos                                        3 linhas
  OK    6 � Qualidade dos dados e quarentena          6 � Problemas por regra                                           8 linhas
  OK    6 � Qualidade dos dados e quarentena          6 � Quarentena por regra de qualidade                             8 linhas
  OK    6 � Qualidade dos dados e quarentena          6 � Problemas de qualidade registados                             1 linhas
Todos os cart�es devolveram dados.
Abrir: http://localhost:13000  (utilizador admin@nunalie.local)
```

### `m7-metabase-api` — 2026-11-08 14:38:54 · 0.6s · rc=1

Comando: `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/metabase_api.py /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/evidencias/metabase-api.md`

```text
| 1 · Intensidade semanal (unidades por par ativo) | 2178 | 2166 | 1005 | completed |
| 1 · Última semana com dados | 2115 | 2128 | 1 | completed |
| 1 · Subidas anómalas no período | 2127 | 2171 | 1 | completed |
| 1 · Crescimento homólogo e momentum (escala log) | 2132 | 2192 | 116 | completed |
| 1 · Atributos com cobertura na última semana | 2403 | 2236 | 1 | completed |
Resumo 2.ª execução: mín 2120 ms · mediana 2168 ms · máx 2236 ms · total 17310 ms (8 cartões)
```

### `m7-metabase-api` — 2026-11-08 14:43:05 · 82.1s · rc=0

Comando: `env PYTHONPATH=. .venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/metabase_api.py /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/evidencias/metabase-api.md`

```text
| 1 · Intensidade semanal (unidades por par ativo) | 2178 | 2166 | 1005 | completed |
| 1 · Última semana com dados | 2115 | 2128 | 1 | completed |
| 1 · Subidas anómalas no período | 2127 | 2171 | 1 | completed |
| 1 · Crescimento homólogo e momentum (escala log) | 2132 | 2192 | 116 | completed |
| 1 · Atributos com cobertura na última semana | 2403 | 2236 | 1 | completed |
Resumo 2.ª execução: mín 2120 ms · mediana 2168 ms · máx 2236 ms · total 17310 ms (8 cartões)
```

## Fecho

### `git-status-final` — 2026-11-08 18:58:49 · - · rc=0

Comando: `git status --short --ignored (clone principal): so ficheiros novos em docs/auditoria/`

```text
?? docs/auditoria/2026-11-08-auditoria-inicial.md
?? docs/auditoria/achados-descartados.md
?? docs/auditoria/adr-rascunhos/
?? docs/auditoria/evidencias/
```

### `dcz-stop` — 2026-11-08 18:58:53 · - · rc=0

Comando: `docker compose -p zaza_auditoria stop (contentores parados; volumes mantidos)`

```text
 Container zaza_auditoria_origem Stopped
 Container zaza_auditoria_metabase Stopped
 Container zaza_auditoria_dw Stopping
 Container zaza_auditoria_dw Stopped
```

## Outros comandos registados

### `m8-query-execution` — 2026-11-08 14:38:54 · 2.5s · rc=1

Comando: `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/consulta_ro.py [redigido] -q select c.name as cartao, count(*) as n, round(percentile_cont(0.5) within group (order by q.running_time)) as p50_ms, round(percentile_cont(0.95) within group (order by q.running_time)) as p95_ms, max(q.running_time) as max_ms, max(q.result_rows) as linhas from query_execution q left join report_card c on c.id = q.card_id group by c.name order by p95_ms desc nulls last --max 60`

```text
5 · Termo de pesquisa e qualidade da série	4	20.0	32.0	34	1
2 · Vendas observadas: produtos em alerta vs restantes	4	22.0	30.0	31	12
4 · Comparação emparelhada com intervalo de confiança	4	23.0	28.0	28	21
4 · Ganho de MAE face ao sazonal ingénuo, por modelo e horizonte	4	20.0	25.0	25	18
3 · MAE do modelo (escala log)	4	19.0	23.0	24	1
-- 44 linhas mostradas (rowcount=44); 32 ms
```

### `m8-query-execution` — 2026-11-08 14:44:28 · 2.7s · rc=0

Comando: `.venv/Scripts/python.exe -X utf8 /c/Users/al80884/AppData/Local/Temp/claude/812d9f5035d7d2d6/9f964c33-4653-465d-8c37-43841b3f0ab6/scratchpad/consulta_ro.py [redigido] -q select coalesce(c.name,'(ad hoc)') as cartao, count(*) as n, round(percentile_cont(0.5) within group (order by q.running_time)) as p50_ms, round(percentile_cont(0.95) within group (order by q.running_time)) as p95_ms, max(q.running_time) as max_ms, max(q.result_rows) as linhas from query_execution q left join report_card c on c.id = q.card_id group by c.name order by p95_ms desc nulls last --max 60`

```text
5 · Termo de pesquisa e qualidade da série	4	20.0	32.0	34	1
2 · Vendas observadas: produtos em alerta vs restantes	4	22.0	30.0	31	12
4 · Comparação emparelhada com intervalo de confiança	4	23.0	28.0	28	21
4 · Ganho de MAE face ao sazonal ingénuo, por modelo e horizonte	4	20.0	25.0	25	18
3 · MAE do modelo (escala log)	4	19.0	23.0	24	1
-- 44 linhas mostradas (rowcount=44); 32 ms
```

### `m8a-grant-connect` — 2026-11-08 14:44:28 · - · rc=0

Comando: `docker exec psql: GRANT CONNECT ON DATABASE [redigido] TO auditoria_ro (base isolada)`

## Ficheiros de evidência (em `docs/auditoria/evidencias/`)

`comandos.tsv` (registo completo), `pip-freeze.txt` (versões resolvidas), `docker-stats.md` (resumo das amostras de CPU/memória), `impressoes-sql.md` (impressões digitais antes/depois e comparação), `reconciliacao-fase8.md`, `pytest-resumo.md`, `metabase-api.md`, `compose.override.yml` (override usado), `env-auditoria.txt` (valores do .env sem segredos).
