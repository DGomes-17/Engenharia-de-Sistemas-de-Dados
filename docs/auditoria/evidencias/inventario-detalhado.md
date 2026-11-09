## Anexo D. Inventário detalhado (área A)

Tabelas produzidas pela fase de inventário (agentes independentes, só leitura, sobre o commit `2641f0f`). Os achados destas sub-áreas foram fundidos e verificados com os restantes (secção 5); aqui fica só a descrição. Os resumos de cada sub-área estão no início de cada bloco.

### D.2 A2 — Dependências e versões

*Resumo:* A gestão de dependências do sistema principal é simples e coerente: nove pacotes em requirements.txt, todos usados, todos com limite superior de major, e nenhuma importação de terceiros não declarada em src/ e tests/ (o cliente REST do Metabase usa urllib da biblioteca padrão). Falta, porém, qualquer fixação exata ou ficheiro de lock: as versões efetivamente validadas (Python 3.14.6/3.14.7, pandas 3.1.0, numpy 2.5.4, SQLAlchemy 2.1.6, scikit-learn 1.9.1, statsmodels 0.15.0, pytest 9.2.0) só constam dispersas em documentos de progresso, enquanto o capítulo 8 do relatório descreve o ambiente como de versão fixa e o CLAUDE.md pede versões fixadas. A versão mínima de Python é declarada de três formas (3.10+, 3.11+, 3.14 testada). A cadeia de produção do relatório e das figuras depende de quatro pacotes Python, dois pacotes npm, Chromium, poppler-utils, um conversor Markdown não identificado (provavelmente pandoc) e um renderizador Mermaid, nenhum deles declarado em ficheiro de requisitos nem nos pré-requisitos do README/Anexo H. No Docker, o Metabase está fixado a v0.58.38 e verificado por teste; o PostgreSQL só ao major 16.

#### (a) requirements.txt — pacotes, restrições e uso

Fonte: `requirements.txt:5-21` (9 pacotes; nenhum com `==`; sem ficheiro de lock, pyproject, constraints ou `.python-version` — `find` em toda a árvore devolve só `requirements.txt`). "Versão testada registada" = a que os documentos do projeto citam para o ambiente de desenvolvimento e o computador do grupo (`docs/registo_progresso.md:243-244`, `docs/fase5_analise.md:278`, `docs/fase6_previsao.md:237`); "—" = não registada em lado nenhum. Coluna "usado onde": ficheiros `.py` que importam o módulo (grep de `^(import|from)` em `src/`, `tests/`, `notebooks/`, `docs/auditoria`, `docs/relatorio/figuras`, `docs/relatorio/montagem`).

| Pacote | Restrição | Fixado | Versão testada registada | Usado onde |
|---|---|---|---|---|
| python-dotenv | `>=1.0,<2` | Não | — | src: `src/config.py:20`, `src/metabase/__init__.py:11` (2). tests/notebooks/docs: 0 |
| SQLAlchemy | `>=2.0,<3` | Não | 2.1.6 | src: 16 (config, utils/bd, utils/controlo, utils/quarentena, utils/verificar_fase4–7, etl/extratores/extract_origem, etl/loaders/loader, analise/extracao, analise/painel, metabase/consultas, metabase/provisionar, main_etl, main_analise); tests: 9; docs/auditoria: 6 (a1–a6); notebooks, figuras, montagem: 0 |
| psycopg2-binary | `>=2.9,<3` | Não | — | direto: `src/bootstrap/configurar_metabase.py:18-19`, `docs/auditoria/e2e/comparar.py:3`, `docs/auditoria/e2e/impressao.py:2` (3); indireto: driver `postgresql+psycopg2` em `src/config.py:58` (todas as ligações SQLAlchemy) |
| pandas | `>=2.1,<4` | Não | 3.1.0 | src: 21; tests: 7; notebooks: 8; docs/auditoria: 7; figuras/montagem: 0 |
| numpy | `>=1.26,<3` | Não | 2.5.4 | src: 7; tests: 3; notebooks: 8; docs/auditoria: 4 |
| scipy | `>=1.11,<2` | Não | — | `src/analise/deteccao_precoce.py:25` (`spearmanr`); `notebooks/analise_exploratoria/teste2a_produto_vendas_iniciais.py:26`; `docs/auditoria/a6_metricas.py:5` (3) |
| scikit-learn | `>=1.4,<2` | Não | 1.9.1 | `src/analise/deteccao_precoce.py:26` (`HistGradientBoostingRegressor`); `notebooks/analise_exploratoria/teste2a_produto_vendas_iniciais.py:27` (2) |
| statsmodels | `>=0.14,<1` | Não | 0.15.0 | `src/analise/previsao.py:127` (`ExponentialSmoothing`, importação tardia dentro da função); notebooks teste1:19, teste3:27, teste4:18 (`statsmodels.api`) (4) |
| pytest | `>=8,<10` | Não | 9.2.0 | tests: 11 ficheiros; `pytest.ini` sem plugins nem `filterwarnings` |

**Declarados e não importados:** nenhum (9/9 usados). **Em `docs/relatorio/figuras` e `docs/relatorio/montagem` nenhum dos 9 pacotes é usado**: esses scripts dependem só de pacotes fora do requirements (secção b).

#### (b) Importações de terceiros fora de requirements.txt

| Módulo importado | Pacote a instalar | Onde | Declarado? |
|---|---|---|---|
| `matplotlib` | matplotlib | `docs/relatorio/figuras/gerar_fig3_1.py:4-7`; `docs/relatorio/figuras/gerar_fig7_2.py:1-2` | Não |
| `PIL` | Pillow | `docs/relatorio/figuras/juntar_capturas.py:4`; `docs/relatorio/montagem/folhas.py:2` | Não |
| `playwright.sync_api` | playwright (+ `playwright install chromium`) | `docs/relatorio/montagem/render.py:3,22-23` | Não |
| `pypdf` | pypdf | `docs/relatorio/montagem/render.py:4` | Não |
| `require('playwright')` (Node) | npm `playwright` | `docs/relatorio/figuras/render_bpmn.js:1` | Não (sem package.json) |
| `node_modules/bpmn-js/dist/...` (Node) | npm `bpmn-js` 17.11.1 (versão só em prosa: `docs/relatorio/cap6_integracao.md:441`) | `docs/relatorio/figuras/render_bpmn.js:5-6` | Não |

Verificado também: `requests`, `urllib3`, `httpx`, `docx`, `torch` não são importados em nenhum `.py`. O cliente REST do Metabase usa a biblioteca padrão (`src/metabase/provisionar.py:19-20,44,49`, `urllib.request`). O `.pt` do Visuelle é lido com `zipfile` + `pickle` restrito, sem torch (`notebooks/analise_exploratoria/comum_b.py:13-14,64-73`). Executáveis externos chamados via `subprocess`: `docker compose` (`tests/test_fase0_docker.py:15-20`, com `shutil.which('docker')` e `pytest.skip` se ausente), `pdftotext` (`render.py:38`), `pdftoppm` (`folhas.py:4`). Módulos da biblioteca padrão em src: argparse, contextlib, csv, dataclasses, datetime, decimal, hashlib, io, json, os, pathlib, re, sys, time, traceback, types, typing, urllib, uuid, warnings.

#### (c) Versão de Python declarada vs. testada; pyproject/lock

| Fonte | Declaração |
|---|---|
| `requirements.txt:1` | "Python 3.10+" |
| `README.md:59,129` | testada 3.14; mínimo declarado 3.10 "não foi testado" |
| `docs/relatorio/anexos/H_guia_instalacao.md:10` | 3.14 testada; 3.10–3.13 não testadas |
| `notebooks/analise_exploratoria/README.md:3` | "Requer Python 3.11+" |
| `docs/relatorio/cap2_viabilidade.md:26` | "3 (desenvolvimento em 3.14)" |
| `docs/registo_progresso.md:243,283,338,398` | 3.14.6 (desenvolvimento) e 3.14.7 (computador do grupo) |
| `docs/auditoria/e2e/guarda.sh:7,22` | `/home/claude/venv314/bin/python` |
| Sintaxe exclusiva de 3.11+/3.12+ no código (grep: `match`, `except*`, `datetime.UTC`, `tomllib`, `typing.Self`, `itertools.batched`, `type X =`, `StrEnum`) | 0 ocorrências; `from __future__ import annotations` em 35 ficheiros de `src/` |
| `pyproject.toml`, `setup.cfg`, `setup.py`, `.python-version`, `Pipfile`, `poetry.lock`, `uv.lock`, `constraints.txt`, `package.json`, `package-lock.json`, `environment.yml`, `Dockerfile` | ausentes (`find` em toda a árvore, excluindo `.git`: só `requirements.txt`) |

Leitura: a sintaxe permite 3.10, mas a pilha validada (pandas 3.1.0, numpy 2.5.4) pertence a famílias que já não publicam para 3.10 (Provável); em 3.10 o `pip` instalaria pandas 2.x, nunca testado. Os notebooks pedem 3.11+. Três declarações diferentes para o mesmo projeto.

#### (d) Versões fixadas em Docker e Node/JS

| Componente | Valor | Grau de fixação | Evidência |
|---|---|---|---|
| `postgres_origem`, `postgres_dw` | `postgres:16` | só major (o minor flutua a cada `pull`; o desenvolvimento usou servidores 16.15 locais; o minor do computador do grupo não está registado) | `docker/docker-compose.yml:16,37`; `docs/fase0_ambiente.md:56-58` |
| `metabase` | `metabase/metabase:v0.58.38` | completa, comentada ("Versão fixa (LTS 0.58) para a configuração por API ser reprodutível") e verificada por teste | `docker/docker-compose.yml:57-58`; `tests/test_fase0_docker.py:35` |
| Digest `@sha256` | nenhum | — | compose |
| Dockerfile da aplicação Python | nenhum (o Python corre no host, em venv) | — | `git ls-files` |
| Versão de Docker Desktop / Compose | não declarada; o ficheiro usa `name:` (linha 11) e `depends_on.condition: service_healthy` (61-63), próprios do Compose v2 | — | `docker/docker-compose.yml`; grep "Docker Desktop <versão>" → 0 |
| Node.js | versão não registada | — | `docs/relatorio/figuras/render_bpmn.js` |
| npm `playwright` | versão não registada | — | `render_bpmn.js:1` |
| npm `bpmn-js` | 17.11.1 só em prosa; sem `package.json`/lock; `node_modules` nem versionado nem ignorado | — | `docs/relatorio/cap6_integracao.md:441`; `render_bpmn.js:5-6`; `.gitignore` |
| `bpmnlint` | referido na verificação dos BPMN, sem configuração nem versão | — | `docs/relatorio/anexos/D_diagramas_bpmn.md:5` |

**`render_bpmn.js` (24 linhas):** usa `playwright` (`chromium.launch()`, `setContent`, `addScriptTag`, `screenshot` com `deviceScaleFactor: 2`) e `bpmn-js` (`dist/bpmn-viewer.development.js` + CSS `diagram-js.css`, `bpmn-js.css`, `bpmn-font/css/bpmn.css`) lidos de `node_modules` ao lado do script; escreve `.svg` e `.png` por cada `.bpmn` passado em argumento. Não há `package.json`.

#### (e) Ferramentas externas exigidas por scripts de docs

| Ferramenta | Script / uso | Evidência | Nos pré-requisitos (README:59-60; Anexo H.1)? |
|---|---|---|---|
| Docker Desktop + Compose v2 | stack e `tests/test_fase0_docker.py` | `tests/test_fase0_docker.py:15-26` | Sim |
| Chromium (instalado pelo Playwright) | PDF do relatório; render dos BPMN | `render.py:23` (`p.chromium.launch()`); `render_bpmn.js:4` | Não |
| `pdftotext` (poppler-utils) | paginação das legendas de figuras/tabelas no PDF | `render.py:38` | Não |
| `pdftoppm` (poppler-utils) | folhas de verificação visual (miniaturas) | `folhas.py:4` | Não |
| Node.js + npm (`playwright`, `bpmn-js`) | render dos 3 BPMN → SVG/PNG | `render_bpmn.js:1,5-6` | Não |
| Conversor Markdown → HTML e → DOCX (**Provável: pandoc**) | `montar.py` emite sintaxe Pandoc (fenced divs `::: {.figura}`, `::: {.paisagem}`, atributos `{.unnumbered .sem-numero #indice}`, `{.anexo}`, `{.referencias}`) e `estilo.css:22-52` estiliza exatamente essas classes; `render.py:6` lê `corpo.html`, que nenhum script versionado gera; `relatorio_consolidado_docx.md` difere do `.md` principal em 12 linhas (sem os marcadores ZZ…) e nenhum script o produz; o DOCX é descrito como "gerado diretamente da fonte" | `montar.py:25,30,37,40,45,48`; `render.py:6`; `verificacao_visual.md:10-12,49`; grep `pandoc` em todo o repositório → 0 | Não |
| Renderizador Mermaid (`.mmd` → `.png`) | 16 `.mmd` (6 em `docs/diagramas`, 10 em `docs/relatorio/figuras`); 13 PNG gerados a partir deles (os PNG 6.2–6.4 vêm dos BPMN; os `.mmd` 6.2–6.4 são versões antigas, `docs/relatorio/revisao_coerencia_faseA.md:66`) | `docs/relatorio/cap3_planeamento.md:213`, `cap6_integracao.md:437`, `cap7_visualizacao_analise.md:455` ("Mermaid", sem ferramenta) | Não |
| `bpmnlint` | validação dos `.bpmn` ("passaram as regras recomendadas") | `docs/relatorio/anexos/D_diagramas_bpmn.md:5` | Não |
| Captura dos dashboards (browser + ferramenta remota) com caminhos absolutos de um ambiente Linux | `juntar_capturas.py:5-6`; também `guarda.sh:6-7,22` e `comparar.py:7` (utilizador `postgres` sem palavra-passe) | ficheiros citados | Registo documentado como tal; não reproduzível por desenho |
| Fontes | DejaVu Sans (incluída no matplotlib); Liberation Sans/Arial no cabeçalho e rodapé do PDF | `gerar_fig3_1.py:22`; `render.py:19-20` | — |
| Dataset `shop_weather_pairs.pt` (lido sem torch) | notebooks | `comum_b.py:73` | Parcial (README dos notebooks) |

#### (f) O que a reprodutibilidade exige hoje num computador novo

**Núcleo do sistema (documentado em README "Utilização" e Anexo H):** Docker Desktop com Compose v2 e acesso ao Docker Hub (`postgres:16` e `metabase/metabase:v0.58.38`); Python 3.14 (única versão testada; 3.10–3.13 nunca testadas; notebooks pedem 3.11+); `python -m venv .venv` + `pip install -r requirements.txt`, que resolve para as versões mais recentes dentro dos intervalos — não há forma de obter a partir do repositório exatamente pandas 3.1.0 / numpy 2.5.4 / SQLAlchemy 2.1.6 / scikit-learn 1.9.1 / statsmodels 0.15.0 / pytest 9.2.0; a pasta Visuelle 2.0 com os 5 CSV e SHA-256 iguais ao manifesto (`data/sources/manifesto_sha256.csv`, verificados por `src/utils/integridade.py`); `.env` copiado de `.env.example`; portas 5433, 5434 e 3000 livres (5433 coincide com um dos labs da UC — cruza com A3/B); tempos registados: origem 48 s, factos ~1 min 52 s, análise 4 min 28 s, bateria rápida 20 min 38 s (Anexo H.6).

**Relatório e figuras (não documentado como pré-requisito):** pacotes Python extra `matplotlib`, `Pillow`, `playwright` (+ `playwright install chromium`), `pypdf`; `poppler-utils` (`pdftotext`, `pdftoppm`); Node.js com `playwright` e `bpmn-js@17.11.1` instalados em `docs/relatorio/figuras/node_modules`; `bpmnlint`; conversor Markdown→HTML/DOCX com as opções usadas (não registadas; Provável pandoc com `estilo.css`); renderizador Mermaid. Sem isto, após a mudança de nome para ZAZA, o PDF/DOCX consolidado, as Figuras 3.1 e 7.2 e os BPMN não se regeneram a partir do repositório.

**Análise exploratória (`notebooks/analise_exploratoria/README.md:3-16`):** Python 3.11+, pandas, numpy, scipy, scikit-learn, statsmodels; o dataset completo incluindo `shop_weather_pairs.pt`; execução com `python -I <script> <pasta_visuelle2> resultados`; cerca de 6 min.

**Histórico Git (facto de inventário):** 1 commit (`2641f0f`, 2026-11-01 14:52 +0000, autor DGomes-17), ramo `main` único; pack 31,74 MiB — não há histórico de alterações a `requirements.txt` ou ao compose para analisar.

### D.3 A3 — Configuração, scripts e compatibilidade com Windows

*Resumo:* A configuração está concentrada em dois ficheiros coerentes entre si (docker/docker-compose.yml e .env.example, lidos por src/config.py), com validação explícita, portas publicadas só em 127.0.0.1, variáveis obrigatórias com erro claro e imagens com versão fixa no caso do Metabase. Todos os 230 ficheiros versionados estão com LF no índice e os comandos do README/Anexo H são dados para PowerShell com a alternativa Linux em comentário. Os pontos fracos são de isolamento e de reprodutibilidade periférica: as portas por omissão (5433/5434) e os container_name fixos colidem com os laboratórios da UC e impedem duas instâncias; não existe .gitattributes; as palavras-passe por omissão são fracas e, no caso do Metabase, embutidas no Compose e no código; os testes importam a configuração ao nível do módulo e falham num clone sem .env; e os scripts de documentação (figuras, montagem do relatório, e2e) dependem de ferramentas não declaradas e de caminhos absolutos de outras máquinas. Nenhum achado desta sub-área impede um requisito do enunciado; o mais relevante para a apresentação é o risco de conflito de portas/nomes no dia da demonstração, de correção trivial.

#### (a) Serviços de `docker/docker-compose.yml`

Projeto: `name: visuelle` (l. 11). Executar a partir da raiz com `docker compose --env-file .env -f docker/docker-compose.yml …` (l. 3-5). Sem `networks:` explícito (rede `visuelle_default`), sem serviço pgAdmin, sem *bind mounts*, sem Dockerfile nem `.dockerignore` (o Python corre no anfitrião).

| Serviço | Imagem | Portas (interface de *bind*) | Healthcheck | depends_on | Volumes | restart | Variáveis `:?` (obrigatórias) / `:-` (omissão) / fixas | container_name |
|---|---|---|---|---|---|---|---|---|
| `postgres_origem` (l. 14-33) | `postgres:16` (só *major*, sem *digest*) | `127.0.0.1:${ORIGEM_PORT:-5434}` → 5432 | `pg_isready -U $POSTGRES_USER -d $POSTGRES_DB`; 5 s / 5 s / 10 tentativas | — | `origem_data:/var/lib/postgresql/data` (nomeado) | `unless-stopped` | `:?` ORIGEM_DB, ORIGEM_USER, ORIGEM_PASSWORD; `:-` ORIGEM_PORT=5434; fixas TZ=UTC, PGTZ=UTC | `visuelle_origem` |
| `postgres_dw` (l. 35-54) | `postgres:16` | `127.0.0.1:${DW_PORT:-5433}` → 5432 | idem | — | `dw_data:/var/lib/postgresql/data` | `unless-stopped` | `:?` DW_DB, DW_USER, DW_PASSWORD; `:-` DW_PORT=5433; TZ/PGTZ=UTC | `visuelle_dw` |
| `metabase` (l. 56-84) | `metabase/metabase:v0.58.38` (fixa) | `127.0.0.1:${METABASE_PORT:-3000}` → 3000 | `curl --fail -s http://localhost:3000/api/health \|\| exit 1`; 15 s / 5 s / 20; `start_period` 120 s (presença de `curl` na imagem: não verificada) | `postgres_dw: condition: service_healthy` | nenhum (metadados em `metabase_app` no `postgres_dw`) | `unless-stopped` | `:-` METABASE_APP_DB/USER/PASSWORD=`metabase_app`, METABASE_PORT=3000; fixas MB_DB_TYPE=postgres, MB_DB_HOST=`postgres_dw`, MB_DB_PORT=5432, MB_SITE_LOCALE=`pt_BR`, MB_REPORT_TIMEZONE=UTC, MB_LOAD_SAMPLE_CONTENT / MB_ANON_TRACKING_ENABLED / MB_CHECK_FOR_UPDATES=false, JAVA_TIMEZONE=UTC | `visuelle_metabase` |

Volumes declarados (l. 86-88): `origem_data`, `dw_data`. Os SQL de `database/` não são montados em `/docker-entrypoint-initdb.d`; são aplicados por `src/bootstrap/importar_origem.py` e `criar_dw.py`. A base `metabase_app` tem de ser criada por `python -m src.bootstrap.configurar_metabase` antes do 1.º arranque do Metabase (l. 7-8; README.md:100-102). Ordem documentada: `up -d postgres_origem postgres_dw` → pipeline → `configurar_metabase` → `up -d metabase` → `provisionar`.

#### (b) `.env.example`

| Variável | Valor por omissão | Segredo? | Usada em `src/` | Usada em `docker/` |
|---|---|---|---|---|
| ORIGEM_DB | visuelle_origem | não | config.py:37,112 (obrigatória) | compose:20 (`:?`) |
| ORIGEM_USER | origem | não | config.py:37,112 | compose:21 (`:?`) |
| ORIGEM_PASSWORD | origem | **sim** | config.py:37,112 | compose:22 (`:?`) |
| ORIGEM_HOST | localhost | não | config.py:37,113 | não |
| ORIGEM_PORT | 5434 | não | config.py:37,113 | compose:26 (`:-5434`) |
| DW_DB | visuelle_dw | não | config.py:38,114 | compose:41 (`:?`) |
| DW_USER | dw | não | config.py:38,114 | compose:42 (`:?`) |
| DW_PASSWORD | dw | **sim** | config.py:38,114 | compose:43 (`:?`) |
| DW_HOST | localhost | não | config.py:38,115 | não |
| DW_PORT | 5433 | não | config.py:38,115 | compose:47 (`:-5433`) |
| METABASE_PORT | 3000 | não | metabase/__init__.py:16,56 | compose:78 (`:-3000`) |
| METABASE_LEITURA_USER | metabase_leitura | não | metabase/__init__.py:17,54 | não |
| METABASE_LEITURA_PASSWORD | metabase_leitura | **sim** | metabase/__init__.py:18,54 | não |
| METABASE_APP_DB | metabase_app | não | metabase/__init__.py:19,55 | compose:68 (`:-`) |
| METABASE_APP_USER | metabase_app | não | metabase/__init__.py:20,55 | compose:69 (`:-`) |
| METABASE_APP_PASSWORD | metabase_app | **sim** | metabase/__init__.py:21,55 | compose:70 (`:-`) |
| METABASE_ADMIN_EMAIL | admin@nunalie.local | não | metabase/__init__.py:22,56 | não |
| METABASE_ADMIN_PASSWORD | NunaLie-ESD-2026 | **sim** | metabase/__init__.py:23,56 | não |
| DADOS_ORIGEM_DIR | ../visuelle2/visuelle2 | não | config.py:39,119-121 | não |

19 variáveis, todas usadas; 5 segredos, todos com valor por omissão conhecido; nenhuma variável do código em falta no `.env.example`. Dois leitores: `src/config.py` (11 obrigatórias, sem omissões) e `src/metabase/__init__.py` (8 METABASE_*, com omissões no código). Os testes usam o mesmo conjunto por injeção (`tests/test_fase0_config.py:9-15`).

#### (c) `pytest.ini`

```
[pytest]
testpaths = tests
pythonpath = .
addopts = -ra
markers = integracao, docker, lento, completo, metabase   (l. 5-10, cada um com descrição)
```

| Marcador | Onde é usado | O que implica |
|---|---|---|
| `integracao` | `pytestmark` de módulo em test_fase0_bases:8, test_fase1_origem:20, test_fase1_reimportacao:15, test_fase2_dw:38, test_fase3_factos:43, test_fase4_google_trends:133, test_fase5_analise:33, test_fase6_previsao:26; por função em test_fase7_metabase:130-297 | as duas bases a correr e carregadas; sem `.env`/bases → erro de recolha ou de ligação, não *skip* |
| `docker` | test_fase0_docker:14 | corre `docker compose config` e `ps` com `--env-file .env`; salta só se não existir o binário `docker` (l. 23-26); verifica só postgres_* `healthy` |
| `lento` | test_fase1_reimportacao:15 (com `integracao`) | > 30 s; **apaga e recria a base de origem** (README.md:121) |
| `completo` | test_fase3_factos:380,398,420,426; test_fase5_analise:353 | histórico completo em bases temporárias `visuelle_dw_teste_*`; 6-9 min (Anexo H:163) |
| `metabase` | test_fase7_metabase:321,346 | Metabase provisionado; salta se inacessível (l. 309-317) |

Sem marcador: test_fase0_config (15), test_fase0_integridade (2), parte de test_fase4 e de test_fase7 (especificação). Destes, dependem do ambiente local `test_ficheiro_env_existe_e_e_valido` e `test_pasta_de_dados_contem_os_cinco_csv` (test_fase0_config:64-71), `test_csv_originais_coincidem_com_o_manifesto` (test_fase0_integridade:11-13) e `test_estrutura_de_pastas_da_fase0` (test_fase0_config:80-86, exige `data/landing/gtrends`, não versionada). Não há `--strict-markers`, `filterwarnings` nem `conftest.py`. Bateria documentada: `-m "not lento and not completo"` (README.md:107; 201 testes segundo Anexo H:116) — inclui `integracao`, `docker` e `metabase`.

#### (d) `.gitignore`

| Área | Coberto? | Linhas | Observações |
|---|---|---|---|
| `.env` | sim (só o nome exato) | 2 | `.env.local`, `.env.auditoria`, `.env.bak` não ficam ignorados |
| Dados | parcial | 5-8 | `data/sources/*.csv` (só esse nível; exceção para o manifesto) e `data/landing/**`; a exceção `!data/landing/**/.gitkeep` não tem ficheiro no índice (`data/landing/` não existe num clone limpo). CSV noutra pasta do repositório não ficam ignorados |
| Modelos | sim | 11-12 | `modelos/*` menos `.gitkeep`; `*.pkl`/`*.joblib` fora de `modelos/` não |
| Caches Python | sim | 15-20 | `__pycache__/`, `*.py[cod]`, `.venv/`, `venv/`, `.pytest_cache/`, `*.egg-info/` |
| IDE/SO | sim | 23-26 | `.vscode/`, `.idea/`, `.DS_Store`, `Thumbs.db` |
| Logs/ferramentas | parcial | 29-30 | `*.log`; `metabase-data/` sem *bind mount* correspondente (padrão sem efeito) |
| Em falta | — | — | `node_modules/` (render_bpmn.js:5), `docs/relatorio/montagem/verif/` e `corpo.html` (folhas.py:4; render.py:6), `.ipynb_checkpoints/`, `.mypy_cache/`, `.ruff_cache/`, `.coverage`/`htmlcov/`, `*.parquet` |

Estado em disco (clone limpo): `git ls-files -o --exclude-standard` e `git ls-files -o -i --exclude-standard --directory` sem resultados; sem `.env`; `data/` só com `sources/`; `modelos/` só com `.gitkeep`.

#### (e) Scripts fora de `src/`

Todos com modo `100644` (sem bit de execução, incluindo `guarda.sh`); só `guarda.sh:1` tem *shebang* (`#!/bin/bash`).

| Ficheiro | Linhas | Finalidade | Dependências | Entrada / caminhos |
|---|---|---|---|---|
| docs/auditoria/a1_csv_origem.py | 66 | CSV vs `origem.*` (contagens, somas, datas) — só leitura | pandas, numpy, sqlalchemy, `src.config`, `src.utils.bd` | `carregar_config()`; `sys.path.insert(parents[2])`; correr da raiz |
| docs/auditoria/a2_origem_dw.py | 40 | origem vs DW à referência 2020-02-24 | idem | idem |
| docs/auditoria/a3_linha_a_linha.py | 20 | `fact_compra` vs `compra_cliente` por `linha_id` | idem | idem |
| docs/auditoria/a4_indicadores.py | 70 | recálculo SQL independente dos indicadores | pandas, numpy, sqlalchemy, src | idem |
| docs/auditoria/a5_top10_vs_alertas.py | 24 | precisão top-10 % vs alertas | idem | idem |
| docs/auditoria/a6_metricas.py | 56 | recálculo de WAPE/Spearman/MAE/ganho | + scipy | idem |
| docs/auditoria/a7_variaveis_vs_alvo.py | 26 | fuga de informação: alterar o alvo não muda as variáveis D+14 | pandas, `src.analise.*`, `tests.test_fase5_analise` (REF, D) | `sys.path.insert(0, ".")` — só a partir da raiz |
| docs/auditoria/e2e/comparar.py | 30 | compara duas bases (linhas + hashtext), sessão só de leitura | psycopg2 | argv: porta, base A, base B, saída; `host="localhost"`, `user="postgres"` fixos, sem palavra-passe |
| docs/auditoria/e2e/impressao.py | 16 | impressão digital de uma base (linhas + hashtext) | psycopg2 | argv: host, porta, base, utilizador, palavra-passe, saída |
| docs/auditoria/e2e/guarda.sh | 22 | guarda do e2e: exporta ORIGEM_*/DW_* temporários e confirma `current_database()` antes de cada comando | bash, Python de um venv Linux | caminhos absolutos `/home/<conta>/e2e/visuelle-tendencias` e `/home/<conta>/venv314/bin/python` (l. 6-7, 13, 22); portas 5434/5433 |
| docs/relatorio/figuras/gerar_bpmn.py | 352 | gera os `.bpmn` (Fig. 6.2-6.4) | stdlib (`xml.sax.saxutils`) | argv[1] = pasta de saída |
| docs/relatorio/figuras/gerar_fig3_1.py | 52 | cronograma (Fig. 3.1) com datas embutidas no código | matplotlib (fora de requirements.txt) | corre na própria pasta |
| docs/relatorio/figuras/gerar_fig7_2.py | 26 | ganhos de previsão (Fig. 7.2) | matplotlib; lê `ganhos_previsao_atributo.csv` (versionado) | relativo à pasta |
| docs/relatorio/figuras/juntar_capturas.py | 27 | cola capturas do Metabase (Fig. 7.3-7.8) — "registo do procedimento" | Pillow | caminhos absolutos `/root/.claude/.../tool-results/...` e `/home/<conta>/work/.../figuras/` (l. 5-6); partes de origem fora do repositório |
| docs/relatorio/figuras/render_bpmn.js | 24 | `.bpmn` → `.svg`/`.png` com bpmn-js em Chromium | Node, `playwright` (npm), `node_modules/bpmn-js` (sem `package.json` versionado) | argv = ficheiros `.bpmn` |
| docs/relatorio/montagem/folhas.py | 9 | folhas de contacto das páginas do PDF para verificação visual | Pillow, `pdftoppm` (poppler) | argv: página inicial, final, dpi; escreve em `verif/` |
| docs/relatorio/montagem/montar.py | 52 | junta capítulos/anexos em `relatorio_consolidado.md` | stdlib (importa `subprocess`, `json` sem os usar) | relativo a `__file__`; o passo md→HTML (`corpo.html`) não está no repositório |
| docs/relatorio/montagem/render.py | 69 | HTML → PDF (Chromium) com índice paginado em duas passagens | playwright (Python), pypdf, `pdftotext` (poppler); lê `corpo.html` (não versionado) | relativo a `__file__` |
| notebooks/analise_exploratoria/comum.py | 71 | leitura dos CSV; definição A de pares ativos | pandas, numpy | `f"{pasta}/sales.csv"` etc. (argv) |
| notebooks/analise_exploratoria/comum_b.py | 102 | definição B; meteorologia; lê `shop_weather_pairs.pt` sem torch (zipfile+pickle) | pandas, numpy, stdlib | precisa de `vis2_weather_data.csv` e do `.pt` (fora dos 5 CSV do manifesto) |
| notebooks/analise_exploratoria/previsao_semanal.py | 106 | esquema de previsão semanal (B0, janela expansiva, bootstrap) | numpy, pandas | módulo importado pelos testes 3 e 4 |
| notebooks/analise_exploratoria/teste1_gtrends_normalizado.py | 81 | Google Trends vs intensidade (regressão por desfasamento, placebo) | statsmodels + comum | `python -I … <pasta> <saida>` |
| notebooks/analise_exploratoria/teste2a_produto_vendas_iniciais.py | 209 | vendas iniciais vs resto do ciclo (HistGradientBoosting) | scikit-learn, scipy + comum | argv (dias, alvo, meteo) |
| notebooks/analise_exploratoria/teste2b_momentum_categoria.py | 159 | momentum vs intensidade seguinte | comum | argv |
| notebooks/analise_exploratoria/teste3_meteorologia.py | 125 | meteorologia observada/oráculo | statsmodels, comum_b, previsao_semanal | argv |
| notebooks/analise_exploratoria/teste4_robustez.py | 89 | robustez dos testes 1 e 2b | statsmodels, comum_b, previsao_semanal | argv |

Dependências usadas por estes scripts e ausentes de `requirements.txt`: matplotlib, Pillow, playwright (Python e npm), pypdf, poppler (`pdftoppm`, `pdftotext`), Node + bpmn-js. As dependências do sistema (`src/`) estão todas declaradas (pandas, numpy, scipy, SQLAlchemy, psycopg2-binary, python-dotenv, scikit-learn, statsmodels, pytest); `src/metabase/provisionar.py` usa `urllib` (stdlib), sem `requests`.

#### (f) Fins de linha (`git ls-files --eol`, coluna `i/`)

Nesta máquina `core.autocrlf=true`; a coluna `w/` mostra `crlf` em `.sh`, `.yml`, `.ini`, `.gitignore` e `.env.example` e foi ignorada na avaliação.

| Extensão | Ficheiros | `i/lf` | `i/none` (vazios) | `i/-text` (binário) | `i/crlf` ou `i/mixed` |
|---|---|---|---|---|---|
| .py | 79 | 71 | 8 (`__init__.py`) | — | 0 |
| .md | 50 | 50 | — | — | 0 |
| .sql | 19 | 19 | — | — | 0 |
| .mmd | 16 | 16 | — | — | 0 |
| .csv | 15 | 15 | — | — | 0 |
| .txt | 4 | 4 | — | — | 0 |
| .bpmn | 3 | 3 | — | — | 0 |
| .json | 2 | 2 | — | — | 0 |
| .html | 2 | 2 | — | — | 0 |
| .sh | 1 | 1 | — | — | 0 |
| .yml | 1 | 1 | — | — | 0 |
| .ini, .js, .css, .gitignore, .env.example | 5 | 5 | — | — | 0 |
| .gitkeep | 6 | — | 6 | — | — |
| .png / .pdf / .docx / .xlsx | 27 (24+1+1+1) | — | — | 27 | — |
| **Total** | **230** | **196** | **14** | **27** | **0** |

`.gitattributes`: ausente (não versionado nem em disco; `git check-attr -a` sem atributos). `.sh` usados em contentores: nenhum — o Compose não tem *bind mounts* nem `command:`/`entrypoint:` personalizados (só volumes nomeados; l. 27-28, 48-49, 86-88); o único `.sh` (`docs/auditoria/e2e/guarda.sh`) é um artefacto de auditoria para Linux. Consequência: hoje nenhuma; sem `.gitattributes`, um membro com `core.autocrlf=false` em Windows pode passar a versionar CRLF, e o `.env` criado com `copy` em Windows fica em CRLF (python-dotenv tolera; o Compose foi validado assim no computador do grupo segundo docs/auditoria_fase8.md:258 — não reexecutado aqui).

#### (g) Comandos dependentes da shell e caminhos de outras máquinas

| Local | Comando | Shell | Observação |
|---|---|---|---|
| README.md:64; Anexo H:38 | `copy .env.example .env` + comentário `cp .env.example .env` | PowerShell/cmd + alternativa Linux | bloco marcado `powershell`; equivalentes em comentário |
| README.md:66; Anexo H:40 | `.\.venv\Scripts\Activate.ps1` + comentário `source .venv/bin/activate` | PowerShell + alternativa | correto |
| docs/fase4_google_trends.md:195 | `.venv\Scripts\activate` | forma antiga (cmd); em PowerShell não ativa a sessão | assinalada como problema e corrigida no README (Anexo H:134), mas mantida neste doc |
| docs/fase0_ambiente.md:65 | `python -m pytest` (todos) | neutro | inclui os 2 testes `lento` que recriam a origem (README.md:121) |
| docs/fase0_ambiente.md:70-71 | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` | só PowerShell | rotulado "Nota para Windows" |
| docs/contexto_novo_chat.md:618,622 | `up -d` sem serviços; `pytest -m "not lento"` | neutro | arranca o Metabase antes de `configurar_metabase`; inclui `completo` |
| notebooks/analise_exploratoria/README.md:7-15 | `python -I script.py <pasta> resultados` | neutro | correto |
| Restantes comandos do README/Anexo H | `python -m …`, `docker compose …` | neutros | correto |

Nenhum uso de `export`, `$env:`, `chmod`, `./script.sh`, `python3`, `pip3`, `curl`/`Invoke-WebRequest` nos fluxos documentados. Caminhos absolutos de máquinas (awk sobre todos os ficheiros de texto versionados, excluindo `relatorio_consolidado*`; `grep -rn "C:\\Users" docs README.md` equivalente):

| Ficheiro:linha | Caminho | Tipo |
|---|---|---|
| docs/contexto_novo_chat.md:34 | `C:\Users\<conta>\Desktop\Mestrado\1\Engenharia de Sistemas de Dados\Trabalho1\visuelle-tendencias` | pasta pessoal Windows de outro computador |
| docs/contexto_novo_chat.md:606 | `/home/<conta>` | sandbox Linux de desenvolvimento (já extinto, segundo o próprio doc) |
| docs/auditoria/e2e/guarda.sh:6,7,13,22 | `/home/<conta>/e2e/visuelle-tendencias`, `/home/<conta>/venv314/bin/python` | sandbox Linux; script não reexecutável noutra máquina sem edição |
| docs/relatorio/figuras/juntar_capturas.py:5-6 | `/root/.claude/projects/.../tool-results/...`, `/home/<conta>/work/Trabalho1/visuelle-tendencias/docs/relatorio/figuras/` | sandbox; as partes de origem não estão no repositório |
| docs/validacao_e2e.md:29 | `/home/<conta>/e2e/…` | descrição do procedimento |

Nenhum caminho absoluto em `src/`, `tests/`, `database/`, `docker/` ou `.env.example` (o único caminho, `DADOS_ORIGEM_DIR=../visuelle2/visuelle2`, é relativo e resolvido a partir da raiz).

#### (h) Centralização da configuração (`src/config.py`)

| Aspeto | O que faz | Linhas |
|---|---|---|
| Fonte | `dotenv_values(RAIZ_PROJETO/.env)` sem alterar `os.environ`; depois `os.environ`, mas só para as 11 variáveis obrigatórias | 20-24, 80-86 |
| Prioridade | ambiente > `.env`; o parâmetro `env=` (dicionário) nos testes ignora ambos | 80-86, 99-102 |
| Obrigatórias | ORIGEM_{DB,USER,PASSWORD,HOST,PORT}, DW_{DB,USER,PASSWORD,HOST,PORT}, DADOS_ORIGEM_DIR; vazias/brancos contam como em falta; a mensagem lista as que faltam e manda copiar `.env.example` | 36-40, 103-110 |
| Validações | porta inteira em 1-65535; origem e DW não podem partilhar (host, porta); URL SQLAlchemy com escape da palavra-passe | 89-96, 112-117, 55-64 |
| Caminhos | DADOS_ORIGEM_DIR relativo resolve-se a partir da raiz do repositório (independente do cwd); `~` expandido | 119-121 |
| Ficheiros fonte | 5 CSV fixos; `verificar_ficheiros_fonte` só quando pedido (não ao carregar) | 27-34, 125-132 |
| Diagnóstico | `python -m src.config` imprime origem, DW, pasta e tamanhos dos CSV | 135-141 |
| Consumidores | todos os pontos de entrada chamam `carregar_config()`: main_etl.py:71,307,361; main_analise.py:244; bootstrap/importar_origem.py:223; bootstrap/criar_dw.py:85,119; utils/bd.py:31; utils/integridade.py:66; utils/verificar_fase4-7; os 12 módulos de testes; docs/auditoria/a1-a7 | grep `carregar_config` |
| 2.º leitor | `src/metabase/__init__.py:48-56`: METABASE_* com omissões no código (`POR_OMISSAO`, l. 15-24), prioridade ambiente > `.env` > omissão; URL do Metabase fixa em `http://localhost:<porta>` | 15-24, 48-56 |
| Fixos no código | `src/metabase/provisionar.py:31` `HOST_DW_NO_DOCKER = "postgres_dw"` e porta 5432 (l. 95): nome do serviço na rede do Compose — correto, mas acoplado ao nome do serviço | — |
| Fora do mecanismo | `docs/auditoria/e2e/comparar.py:7` (`host="localhost"`, `user="postgres"`), `impressao.py:3` (argv); `notebooks/*` (argv) — artefactos de auditoria e exploração | — |
| Não valida | existência de DADOS_ORIGEM_DIR ao carregar (adiada para `verificar_ficheiros_fonte`), força das palavras-passe, coerência entre as omissões do Compose e as do código | — |

Testes da configuração: `tests/test_fase0_config.py` (15 testes: em falta, vazias, porta inválida, mesma porta, escape de caracteres especiais, pasta relativa, `.env` presente, 5 CSV, estrutura de pastas). Achados típicos verificados: porta 5433 coincide com a dos laboratórios (confirmado, A3-01); `container_name` fixo impede duas instâncias (confirmado, A3-01); credenciais por omissão (confirmado, A3-03); `pt_BR` (confirmado e justificado em docs/fase7_metabase.md:199, A3-08).

### D.4 A4 — Histórico do Git, autores e ficheiros grandes

*Resumo:* O repositório tem um único commit (2641f0f, 2026-11-01 14:52:06 UTC; 230 ficheiros, 32 163 linhas inseridas), um só autor, um só ramo (main = origin/main), sem tags, issues, PR, CI, LICENSE, CONTRIBUTING nem .gitattributes; no GitHub há 4 colaboradores (1 admin, 3 write) para um grupo declarado de 5 membros. O pack ocupa 31,74 MiB e 93% dos bytes versionados são 27 binários gerados (PDF e DOCX do relatório provisório, 21 278 KB; 24 PNG, 11 639 KB; 1 XLSX), quase incompressíveis no pack (94–100%), que fazem o histórico crescer ~21–28 MB a cada regeneração. Não há dados brutos do Visuelle 2.0 no histórico: os 15 CSV versionados (81 KB no total, máximo 28,5 KB) são resultados derivados e um manifesto SHA-256, mas o .gitignore só cobre os CSV diretamente em data/sources/ (subpastas, arquivos, Parquet e imagens entrariam com git add .). O histórico squash impede rastrear por commit as 75 decisões I-nn e as fases 0–8 documentadas em docs/ (27/10–01/11/2026), usar bisect ou blame, e atribuir autoria por ficheiro; a documentação escrita (decisoes.md, registo_progresso.md, cap3 Tabela 3.3) compensa parte dessa lacuna. Os achados desta sub-área são sobretudo de higiene e governação (uma Média preventiva sobre o .gitignore e uma Média sobre a rastreabilidade futura); nenhum impede requisitos do enunciado.

Repositório: clone local de `https://github.com/DGomes-17/Engenharia-de-Sistemas-de-Dados.git` (clonado a 2026-11-07 20:53:51 UTC, segundo `git reflog`). Todos os comandos foram executados com `git -C <raiz>` (só leitura) e `gh` (só GET); caminhos relativos à raiz do repositório; KB = 1024 bytes. Fins de linha avaliados só pela coluna `i/` (core.autocrlf=true nesta máquina).

#### (a) Histórico, autores, ramos e tags

Comando: `git log --all --format='%h|%ad|%an|%ae|%cn|%s' --date=iso`

| Commit | Data (autor = committer) | Autor | E-mail | Committer | Mensagem |
|---|---|---|---|---|---|
| 2641f0f (2641f0f7e56f9d09ac6ebe6ea25304a76aadbf6a) | 2026-11-01 14:52:06 +0000 | DGomes-17 | diogofgomes05@gmail.com | DGomes-17 | Trabalho prático ESD 2026/27: sistema de dados Nuna Lie / Visuelle 2.0 |

- `git rev-list --all --count` → **1**; `git show --stat HEAD | tail -1` → **230 files changed, 32163 insertions(+)**; `git shortlog -sne --all` → 1 autor; corpo da mensagem de uma linha; trailers `Co-authored-by`: 0; assinatura `%G?` = N; timestamp 1793544726 (autor = committer).
- Ramos (`git branch -a -vv`): `main` (local, HEAD, igual a `origin/main`), `remotes/origin/HEAD -> origin/main`, `remotes/origin/main`. Remoto único `origin` (fetch e push). Stash: vazio. `git --no-optional-locks status --porcelain --ignored`: vazio.
- Tags: `git tag -l` → nenhuma; `gh api .../tags` → 0; `.../releases` → 0.
- GitHub (`gh repo view`): criado 2026-11-01T14:50:49Z; commit 14:52:06Z (77 s depois); último push 14:56:28Z; privado; ramo por omissão `main`; `protected=false`; rulesets 0; issues ativadas; diskUsage 32 492 KB.
- Cronologia documentada fora do git (sem commits correspondentes): `docs/relatorio/cap3_planeamento.md:103-112` (Tabela 3.3 — Fases 0–2 concluídas a 30/10/2026, Fases 3–7 a 31/10/2026, Fase 8 em curso); `docs/decisoes.md:7` («Decisões de âmbito (fixadas a 30/10/2026)»; D1–D10 e 75 identificadores I-nn distintos); `data/sources/README.md:21` (manifesto calculado a 30/10/2026); `docs/relatorio/montagem/verificacao_visual.md:3` (01/11/2026). Frequência de datas nos .md/.py/.txt (excluindo os consolidados): 31/10/2026 ×199, 30/10/2026 ×68, 01/11/2026 ×10, 27/10/2026 ×1, 2026-10-31 ×1.

#### (b) Objetos e tamanho do .git

```
git count-objects -vH
count: 0 | size: 0 bytes | in-pack: 248 | packs: 1 | size-pack: 31.74 MiB | prune-packable: 0 | garbage: 0
```

| Medida | Valor |
|---|---|
| `du -sk .git` | 32 607 KB (objects 32 512 KB; hooks 53 KB, só amostras; index 28 KB; logs 3 KB) |
| Pack | `pack-9664276d75f93c39099993a560d56031d77111a1.pack` 33 272 382 bytes; `.idx` 8 016; `.rev` 1 044 |
| Objetos por tipo (`rev-list --objects --all` + `cat-file --batch-check`) | 216 blobs (35 296,8 KB), 31 trees (11,6 KB), 1 commit (0,2 KB) |
| Árvore de trabalho sem `.git` (`du -sk --exclude=.git`) | 35 866 KB |
| Árvore versionada (`git ls-tree -r -l HEAD`) | 230 ficheiros, 35 298,6 KB (34,47 MB) |
| `git verify-pack -v` | blobs 35 088 KB → 32 483 KB no pack (93%): png 95%, pdf 94%, docx 100%, xlsx 98%; md 33%, py 35%, sql 30%, csv 37% |
| GitHub `diskUsage` | 32 492 KB |

#### (c) Os 30 maiores blobs do histórico

Comando: `git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | sort -k3 -n | tail -30` (todos são `blob`; soma = 33 715,5 KB = 95,5% dos bytes de blobs).

| # | Blob | KB | Caminho |
|---|---|---|---|
| 1 | 15a3db5 | 10 974,0 | docs/relatorio/montagem/relatorio_consolidado_provisorio.pdf |
| 2 | 7463fdb | 10 304,3 | docs/relatorio/montagem/relatorio_consolidado_provisorio.docx |
| 3 | bd370ec | 1 403,2 | docs/relatorio/figuras/fig7_3_dashboard1_tendencias.png |
| 4 | 44ae5e0 | 1 277,3 | docs/relatorio/figuras/fig7_4_dashboard2_deteccao.png |
| 5 | f8ba1ac | 1 222,8 | docs/relatorio/figuras/fig7_6_dashboard4_avaliacao.png |
| 6 | 898eea4 | 1 207,2 | docs/relatorio/figuras/fig7_8_dashboard6_qualidade.png |
| 7 | 9f10d0e | 1 032,2 | docs/relatorio/figuras/fig7_5_dashboard3_previsoes.png |
| 8 | 2e39bd2 | 811,0 | docs/relatorio/figuras/fig7_7_dashboard5_google_trends.png |
| 9 | c8f2579 | 506,3 | docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.png |
| 10 | e3e2baa | 505,8 | docs/relatorio/figuras/fig6_3_bpmn_google_trends.png |
| 11 | b6c70c9 | 374,7 | docs/relatorio/figuras/fig3_2_arquitetura_global.png |
| 12 | 2fa4bc2 | 339,6 | docs/relatorio/montagem/relatorio_consolidado.md |
| 13 | aac3e20 | 339,4 | docs/relatorio/montagem/relatorio_consolidado_docx.md |
| 14 | 5bd67be | 339,3 | docs/relatorio/figuras/fig5_1_modelo_origem.png |
| 15 | c8baab4 | 332,3 | docs/relatorio/figuras/fig6_1_arquitetura_etl.png |
| 16 | 5d4b185 | 318,2 | docs/relatorio/figuras/fig5_3_modelo_dimensional.png |
| 17 | bec58c2 | 296,4 | docs/relatorio/figuras/fig6_4_bpmn_dimensoes.png |
| 18 | 751d421 | 267,5 | docs/relatorio/figuras/fig7_1_fluxo_analitico.png |
| 19 | ab4de56 | 259,2 | docs/relatorio/figuras/fig5_2_camadas.png |
| 20 | abef974 | 228,1 | docs/diagramas/modelo_dw_fase3.png |
| 21 | 94f975e | 190,2 | docs/relatorio/figuras/fig3_1_cronograma.png |
| 22 | 74d7426 | 181,8 | docs/diagramas/modelo_dw_fase6.png |
| 23 | a4a86cc | 181,2 | docs/diagramas/modelo_dw_fase5.png |
| 24 | cdd813e | 168,7 | docs/diagramas/modelo_origem.png |
| 25 | 6309ad9 | 156,2 | docs/relatorio/figuras/fig3_3_processos.png |
| 26 | be2dcb0 | 137,1 | docs/diagramas/modelo_dw_fase2.png |
| 27 | 87bee5c | 123,7 | docs/relatorio/figuras/fig7_2_ganhos_previsao_atributo.png |
| 28 | e49f8c7 | 118,2 | docs/diagramas/modelo_dw_fase4.png |
| 29 | 05b8728 | 68,5 | docs/relatorio/anexos/repositorio/A_dicionario_completo.md |
| 30 | dba40e7 | 51,1 | docs/contexto_novo_chat.md |

#### (d) Soma do tamanho por extensão (árvore HEAD, `git ls-tree -r -l HEAD`)

| Extensão | Ficheiros | KB | % da árvore |
|---|---|---|---|
| png | 24 | 11 638,7 | 33,0% |
| pdf | 1 | 10 974,0 | 31,1% |
| docx | 1 | 10 304,3 | 29,2% |
| md | 50 | 1 495,6 | 4,2% (dos quais 679,0 KB nos 2 consolidados gerados) |
| py | 79 | 532,7 | 1,5% |
| sql | 19 | 109,2 | 0,3% |
| csv | 15 | 81,0 | 0,2% |
| bpmn | 3 | 44,6 | 0,1% |
| xlsx | 1 | 40,0 | 0,1% |
| txt | 4 | 29,7 | 0,1% |
| mmd | 16 | 27,6 | 0,1% |
| json | 2 | 7,8 | <0,1% |
| css | 1 | 3,5 | <0,1% |
| yml | 1 | 3,0 | <0,1% |
| html | 2 | 2,1 | <0,1% |
| (sem extensão: .env.example, .gitignore, 6 .gitkeep) | 8 | 1,7 | <0,1% |
| js | 1 | 1,5 | <0,1% |
| sh | 1 | 1,1 | <0,1% |
| ini | 1 | 0,5 | <0,1% |
| **Total** | **230** | **35 298,6** | 100% |

Binários (png+pdf+docx+xlsx): 27 ficheiros, 32 957,0 KB (93,4%); texto: 203 ficheiros, 2 341,6 KB (6,6%). Ficheiros por pasta de topo: docs 124 (relatorio 80, raiz 16, auditoria 15, diagramas 13), src 43, database 22, notebooks 20, tests 12, raiz 5, data 2, modelos 1, docker 1.

#### (e) Dados brutos no histórico

- CSV > 1 MB em qualquer objeto do histórico: **nenhum** (maior CSV: 29 151 bytes).
- `git rev-list --objects --all | grep -iE 'sales\.csv|customer_data|restocks|price_discount|gtrends|weather|vis2_|visuelle|images/|\.jpe?g$'` → só 3 ficheiros de código: `notebooks/analise_exploratoria/teste1_gtrends_normalizado.py`, `src/etl/extratores/extract_gtrends.py`, `src/etl/transforms/transform_gtrends.py`. Nenhuma imagem (`*.jpg/*.jpeg`), nenhum `stfore_*`, nenhum arquivo (zip/gz/parquet/pkl/pt) no histórico.
- Os 5 CSV brutos existem só fora do repositório (`DADOS_ORIGEM_DIR`, por omissão `../visuelle2/visuelle2`); `data/sources/manifesto_sha256.csv` regista nome, bytes e SHA-256: sales.csv 13 067 793 B; customer_data.csv 116 379 833 B; price_discount_series.csv 8 081 940 B; restocks.csv 16 844 442 B; vis2_gtrends_data.csv 78 653 B (total 154,5 MB).

CSV versionados (lista completa; `git ls-tree -r -l HEAD` + `wc -l` + `head -3`):

| Ficheiro | Bytes | Linhas | Natureza |
|---|---|---|---|
| docs/relatorio/anexos/repositorio/G_comparacao_atributo.csv | 29 151 | 127 | Derivado: métricas por modelo/horizonte (MAE, MASE, WAPE, IC95) — Anexo G |
| notebooks/analise_exploratoria/resultados/teste4_teste2b_defA_defB.csv | 17 292 | 127 | Derivado: resultados exploratórios (MAE, ganho vs B0) |
| notebooks/analise_exploratoria/resultados/teste3b_atributos.csv | 7 775 | 64 | Derivado: resultados exploratórios por atributo |
| notebooks/analise_exploratoria/resultados/teste2b_resultados.csv | 6 180 | 55 | Derivado: resultados exploratórios |
| docs/relatorio/anexos/repositorio/G_avaliacao_deteccao.csv | 4 030 | 41 | Derivado: avaliação da deteção (WAPE, Spearman, prec_top10 por corte) — Anexo G |
| notebooks/analise_exploratoria/resultados/teste1_resultados.csv | 3 090 | 28 | Derivado: regressões Google Trends (beta, t, p_placebo) |
| notebooks/analise_exploratoria/resultados/teste2a_resultados_14dias_alvo_taloes_meteo.csv | 2 871 | 29 | Derivado: resultados exploratórios |
| notebooks/analise_exploratoria/resultados/teste2a_resultados_14dias_meteo.csv | 2 744 | 29 | Derivado: resultados exploratórios |
| docs/relatorio/figuras/ganhos_previsao_atributo.csv | 2 141 | 27 | Derivado: dados da Figura 7.2 |
| notebooks/analise_exploratoria/resultados/teste2a_resultados_14dias_alvo_taloes.csv | 1 983 | 21 | Derivado: resultados exploratórios |
| notebooks/analise_exploratoria/resultados/teste2a_resultados_14dias.csv | 1 940 | 21 | Derivado: resultados exploratórios |
| notebooks/analise_exploratoria/resultados/teste2a_resultados_7dias.csv | 1 935 | 21 | Derivado: resultados exploratórios |
| notebooks/analise_exploratoria/resultados/teste4_teste1_defB.csv | 1 006 | 16 | Derivado: resultados exploratórios |
| data/sources/manifesto_sha256.csv | 478 | 6 | Metadados: nome, bytes e SHA-256 dos 5 CSV brutos (não contém dados) |
| notebooks/analise_exploratoria/resultados/teste3a_lojas.csv | 316 | 5 | Derivado: resultados exploratórios por loja |

Teste do `.gitignore` (`git check-ignore -v`): **ignorados** — data/sources/{sales,customer_data,restocks,price_discount_series,vis2_gtrends_data,vis2_weather_data}.csv (regra `data/sources/*.csv`), data/landing/x/sales.csv (`data/landing/**`), modelos/modelo.pkl (`modelos/*`), metabase-data/x.db; **não ignorados** — data/sources/visuelle2/sales.csv, data/sources/images/foto.jpg, data/sources/images/foto.png, data/sources/sales.zip, data/sources/sales.csv.gz, data/sources/sales.parquet, data/raw/sales.csv, data/bronze/sales.csv, notebooks/sales.csv, src/sales.csv, docs/sales.csv (ver A4-02).

#### (f) Binários versionados que mudam a cada regeneração

| Grupo | Ficheiros | KB | Fonte versionada? | Gerador |
|---|---|---|---|---|
| Relatório provisório PDF (`docs/relatorio/montagem/relatorio_consolidado_provisorio.pdf`) | 1 | 10 974,0 | sim (cap1–cap10, bibliografia, anexos A–I em Markdown) | `montar.py` → `render.py` (Playwright/Chromium, pypdf, pdftotext); capa + 176 páginas |
| Relatório provisório DOCX (`…_provisorio.docx`) | 1 | 10 304,3 | sim («mesma fonte», verificacao_visual.md:10) | não identificado no repositório; `relatorio_consolidado_docx.md` sem gerador |
| Capturas dos 6 dashboards Metabase (`fig7_3`…`fig7_8`) | 6 | 6 953,7 | não (partes de origem fora do repositório) | `juntar_capturas.py` (PIL) a partir de capturas manuais |
| Figuras Mermaid/BPMN do relatório (`fig3_2`, `fig3_3`, `fig5_1`–`fig5_3`, `fig6_1`–`fig6_4`, `fig7_1`) | 10 | 3 355,9 | sim (10 .mmd + 3 .bpmn) | Mermaid; `gerar_bpmn.py` + `render_bpmn.js` |
| `fig3_1_cronograma.png`, `fig7_2_ganhos_previsao_atributo.png` | 2 | 313,9 | sim (`gerar_fig3_1.py`, `gerar_fig7_2.py` + CSV) | scripts Python |
| `docs/diagramas/*.png` (modelo_origem, modelo_dw_fase2–6) | 6 | 1 015,1 | sim (6 .mmd) | Mermaid |
| `docs/acompanhamento_projeto.xlsx` | 1 | 40,0 | não | manual, atualizado em cada fase |
| **Total** | **27** | **32 957,0** | | |

Custo para o repositório (cada versão fica para sempre no histórico; `verify-pack` mostra 94–100% do tamanho original no pack, sem delta útil):

| Artefacto regenerado | Custo por regeneração | 5 regenerações | 10 regenerações |
|---|---|---|---|
| PDF + DOCX | ≈ 21 278 KB (20,8 MiB) | +104 MiB | +208 MiB |
| 6 capturas de dashboards | ≈ 6 954 KB (6,8 MiB) | +34 MiB | +68 MiB |
| 2 consolidados .md gerados | ≈ 679 KB (≈ 200 KB no pack) | +1 MiB | +2 MiB |
| xlsx de acompanhamento | 40 KB | — | — |

Estado atual: pack 31,74 MiB; GitHub diskUsage 32 492 KB. Limites do GitHub: 100 MB por ficheiro (bloqueio), aviso aos 50 MB, recomendação de repositório < 1 GB — nenhum em risco (maior ficheiro 11 MB). Intermediários criados por `render.py` (corpo_final.html, corpo.pdf, capa.pdf) e `node_modules/`/`.playwright/` não estão no `.gitignore` (A4-04).

#### (g) GitHub e ficheiros de governação

| Verificação | Comando | Resultado |
|---|---|---|
| Issues | `gh issue list -R DGomes-17/Engenharia-de-Sistemas-de-Dados --state all` | 0 |
| Pull requests | `gh pr list -R … --state all` | 0 |
| Colaboradores | `gh api repos/DGomes-17/Engenharia-de-Sistemas-de-Dados/collaborators` | 4 (tabela abaixo) |
| Conta autenticada nesta sessão | `gh api user` | abenjas7 (permissão write) |
| Convites pendentes | `gh api …/invitations` | HTTP 403 (exige admin) — não verificado |
| Ramos remotos / proteção | `gh api …/branches`; `…/branches/main/protection`; `…/rulesets` | main, protected=false; 404; 0 rulesets |
| Tags / releases | `gh api …/tags`; `…/releases` | 0 / 0 |
| CI | `ls .github`; `gh api …/actions/workflows` | `.github/` não existe; total_count 0 |
| LICENSE | `ls LICENSE*`; `gh repo view --json licenseInfo` | não existe; null |
| CONTRIBUTING | `ls CONTRIBUTING*` | não existe |
| .gitattributes | `ls .gitattributes` | não existe |
| .gitignore | `cat .gitignore` | existe (30 linhas: .env, dados, modelos, Python, IDE, logs, metabase-data/) |
| CODEOWNERS, SECURITY.md, CHANGELOG.md, CODE_OF_CONDUCT.md, .editorconfig, .pre-commit-config.yaml, .dockerignore, CLAUDE.md, AGENTS.md | `ls` | nenhum existe no repositório |
| README.md | 9 195 bytes | existe; sem secção de contribuição, ramos ou commits |
| Perfil de comunidade | `gh api …/community/profile` | health 14% (só README) |
| Repositório | `gh repo view` | privado; wiki e projects ativados; discussions desativadas; não é fork; 0 stars/forks |

Colaboradores (facto de inventário):

| Login | Papel | admin | push | pull |
|---|---|---|---|---|
| DGomes-17 | admin (proprietário; conta criada 2025-02-19) | sim | sim | sim |
| abenjas7 | write | não | sim | sim |
| hugo7979 | write | não | sim | sim |
| serginho355 | write | não | sim | sim |

Grupo declarado no CLAUDE.md: 5 membros → 1 membro sem conta associada ou com convite pendente (não verificável; A4-07).

#### (h) O que o histórico de 1 commit squash impede

- **Rastreabilidade de decisões por commit:** as 75 decisões I-nn e D1–D10 (`docs/decisoes.md`), as correções M1–M3/B1–B6 da Fase 8 e a correção I75 («corrigido em src/main_etl.py», `docs/registo_progresso.md:467`) não têm diff associado; `git log -S`, `git log -- <ficheiro>` e `git log --grep` devolvem sempre e só 2641f0f. O `docs/rastreabilidade.md` pedido no CLAUDE.md §3 terá de ser construído manualmente.
- **Bisect:** `git bisect` precisa de pelo menos um commit bom e um mau; com um único commit não há intervalo — regressões no código existente só se localizam por testes e leitura.
- **Blame e autoria por ficheiro:** `git blame` atribui 100% das 32 163 linhas a um único autor e commit; a contribuição de cada um dos 5 membros (o relatório ainda tem «[nomes dos membros a inserir]», cap3:36) não é derivável do git; não há trailers `Co-authored-by`.
- **Cronologia:** o git regista um instante (01/11/2026 14:52) para um trabalho que os documentos datam de 27/10 a 01/11/2026 (Fases 0–8, Tabela 3.3); o único indício sobre a origem é documental (sincronização por SHA-256 de 65 ficheiros entre ambiente de desenvolvimento e computador do grupo), o que sugere que nunca existiu histórico git anterior (não verificado).
- **Reversão seletiva e revisão:** não é possível reverter uma funcionalidade isolada (`git revert`) nem rever o trabalho por partes; qualquer comparação «antes/depois» só existe daqui para a frente.
- **O que não impede:** o estado atual é íntegro (clone limpo, main = origin/main) e a documentação por fase (`docs/faseN_*.md`, `registo_progresso.md`, `decisoes.md`, `acompanhamento_projeto.xlsx`) preserva a narrativa; a partir do próximo commit a rastreabilidade pode ser total se o grupo adotar commits pequenos com IDs de decisão, tags por marco e autoria individual (A4-01, A4-06).

### D.5 A5 — README e documentação existente

*Resumo:* O repositório (commit único 2641f0f, working tree limpa) tem uma documentação invulgarmente extensa para a fase em que está: README com sequência de utilização verificada contra o código, 17 documentos de projeto em docs/ (fases 0–7, decisões D1–D10/C1–C3/I1–I75, auditoria interna, validação de ponta a ponta), um rascunho completo do relatório com 10 capítulos (2 601 linhas), 9 anexos, bibliografia APA 7 e uma versão consolidada provisória (PDF de 176 páginas, 01/11/2026). Os documentos substituídos estão marcados, todos os links relativos e figuras resolvem, não há brasileirismos e o idioma é consistente. As lacunas principais são de organização e de atualidade: o README e o registo de progresso descrevem um estado anterior ao do relatório e não apontam para docs/relatorio/; faltam as estruturas exigidas pelo CLAUDE.md do grupo (docs/enunciado/, docs/decisoes/ em formato ADR, diario, ideias, rastreabilidade, apresentacao); e a renomeação para «ZAZA» ainda não começou (73 ocorrências de «Nuna Lie» em 25 ficheiros, incluindo a interface do Metabase e a narrativa do cap. 1). Há 3 ocorrências exatas dos termos proibidos pelo CLAUDE.md nos capítulos (mais 9 formas flexionadas) e artefactos gerados de 21 MB versionados sem as dependências de montagem declaradas.

#### (a) Inventário da documentação

Tamanhos por `git ls-files -z … | xargs -0 wc -c` (KB = bytes/1024, 1 casa). «Última data interna» = data de 2026 mais recente citada no ficheiro (grep de `dd/mm/2026`, `2026-mm-dd`, «de <mês> de 2026»), excluindo a menção ao prazo de entrega 20/12/2026; «—» = sem data de 2026 (as restantes datas são datas de negócio do dataset, p. ex. a referência 2020-02-24). O repositório tem um único commit (2641f0f, working tree limpa), logo não há datas de modificação por ficheiro no Git.

##### Raiz e READMEs secundários

| Caminho | KB | Finalidade | Última data interna |
|---|---|---|---|
| README.md | 9,0 | Porta de entrada: arquitetura em texto, árvore, sequência de utilização em 10 passos, stack, índice da documentação | — (só 2020-02-24, data de referência dos dados) |
| data/sources/README.md | 1,4 | Os 5 CSV do Visuelle 2.0, papel de cada um, política de não cópia, manifesto SHA-256 | 30/10/2026 |
| notebooks/analise_exploratoria/README.md | 1,9 | Como correr os 5 testes exploratórios (GT, vendas iniciais, momentum, meteorologia, robustez) e o que cada script faz | — |

##### docs/*.md e folha de acompanhamento

| Caminho | KB | Finalidade | Última data interna |
|---|---|---|---|
| docs/auditoria_fase8.md | 22,7 | Auditoria técnica interna da Fase 8 (CSV→origem→DW, indicadores, métricas, dashboards, requisitos), aprovada pelo grupo | 31/10/2026 |
| docs/contexto_novo_chat.md | 51,7 | Passagem de contexto para uma nova sessão de IA: regras de trabalho, dataset, decisões, modelo de dados, estado das fases, notas práticas | 31/10/2026 (preparado a 30/10) |
| docs/decisoes.md | 24,3 | Registo tabular de decisões: âmbito D1–D10, cuidados metodológicos C1–C3, implementação I1–I75 (87 linhas de tabela) | 31/10/2026 |
| docs/fase0_ambiente.md | 5,1 | Fase 0: esqueleto do repositório, Docker Compose, .env, 24/24 testes | 30/10/2026 |
| docs/fase1_origem.md | 9,0 | Fase 1: base de origem `visuelle_origem` a partir dos 4 CSV internos | 30/10/2026 |
| docs/fase2_dw.md | 10,7 | Fase 2: esquemas raw/stg/dw/ml/ctl, tabelas de controlo e 5 dimensões (factos ficam para as Fases 3–4) | 30/10/2026 |
| docs/fase3_factos.md | 21,3 | Fase 3: ETL dos factos internos, carga incremental simulada, quarentena | 31/10/2026 |
| docs/fase4_google_trends.md | 15,4 | Fase 4: Google Trends (manifesto, cópia datada em landing, `fact_interesse_pesquisa`) | 31/10/2026 |
| docs/fase5_analise.md | 24,4 | Fase 5: indicadores de tendência, painel par×semana, deteção precoce D+14 | 31/10/2026 |
| docs/fase6_previsao.md | 21,4 | Fase 6: previsão por atributo (1/4/8 semanas), avaliação, comparação com o sazonal ingénuo | 31/10/2026 |
| docs/fase7_metabase.md | 17,4 | Fase 7: Metabase, 6 dashboards como código, permissões, locale | 31/10/2026 |
| docs/plano_implementacao.md | 17,7 | Revisão da proposta e plano por fases com testes de aceitação («Versão para aprovação — 30/10/2026») | 31/10/2026 |
| docs/proposta_tecnica.md | 25,8 | Proposta técnica inicial, marcada como **substituída** (10 factos, `dim_semana`, preço como variável) | 30/10/2026 |
| docs/registo_progresso.md | 39,5 | Registo cronológico por fase com resultados de testes por ambiente; §13 Fase 8; §14 próximos passos | 01/11/2026 |
| docs/validacao_e2e.md | 9,0 | Validação de ponta a ponta em bases temporárias novas (Linux, 31/10 23:01–23:20 UTC) | 31/10/2026 |
| docs/acompanhamento_projeto.xlsx | 40,0 | Folha de acompanhamento (plano de fases, testes, decisões, ficheiros) — binário, não aberto | n/a |

##### docs/relatorio/*.md

| Caminho | KB | Finalidade | Última data interna |
|---|---|---|---|
| docs/relatorio/indice_proposto.md | 11,3 | Índice aprovado (31/10): estrutura pelos pontos 1–9 do enunciado, fontes de verdade, trabalho novo necessário | 31/10/2026 |
| docs/relatorio/revisao_coerencia_faseA.md | 12,9 | Montagem, Fase A: inventário dos capítulos e revisão de coerência (correções A1–A10 aplicadas) | 31/10/2026 |
| docs/relatorio/anexos_proposta.md | 8,1 | Montagem, Fase C: proposta dos anexos («Nenhum anexo foi ainda produzido»; superada pelos anexos) | 31/10/2026 |
| docs/relatorio/correcoes_faseC.md | 6,4 | Registo das correções de redação da revisão de 01/11 | 01/11/2026 |
| docs/relatorio/bibliografia.md | 7,6 | Referências APA 7 (19 entradas), notas de verificação, correspondência citação → capítulo | 31/10/2026 |
| docs/relatorio/cap1_introducao.md | 10,4 | Cap. 1: contexto, caso de estudo, motivação, objetivos, âmbito, estrutura | 31/10/2026 |
| docs/relatorio/cap2_viabilidade.md | 20,1 | Cap. 2: viabilidade técnica, económica, organizacional, legal/ética; ganhos esperados vs demonstrados | 31/10/2026 |
| docs/relatorio/cap3_planeamento.md | 16,7 | Cap. 3: cenário, metodologia, cronograma, arquitetura global, processos, objetivos mensuráveis | 31/10/2026 (marcos planeados até 14/12/2026) |
| docs/relatorio/cap4_requisitos.md | 21,7 | Cap. 4: método, perfis, RSD/RO/RC/RM, requisitos por processo, matrizes, áreas operacionais, rastreabilidade | 31/10/2026 |
| docs/relatorio/cap5_sistemas_de_dados.md | 26,8 | Cap. 5: fontes, origem simulada, camadas, modelação dimensional, dimensões, factos, verificação | 31/10/2026 |
| docs/relatorio/cap6_integracao.md | 42,1 | Cap. 6: ETL, carga incremental, STM, qualidade/quarentena, GT, BPMN, idempotência, reconciliação | 31/10/2026 |
| docs/relatorio/cap7_visualizacao_analise.md | 40,1 | Cap. 7: indicadores, deteção precoce, previsão, anti-fuga, avaliação, GT (negativo), dashboards, limitações | 31/10/2026 |
| docs/relatorio/cap8_construcao_validacao.md | 24,0 | Cap. 8: construção por fases, ferramentas, testes, validação, auditoria interna, reprodutibilidade, documentação | 01/11/2026 |
| docs/relatorio/cap9_analise_critica.md | 21,0 | Cap. 9: resultados, limitações, aplicação empresarial, melhorias, comparação com o projeto do ano anterior | 31/10/2026 |
| docs/relatorio/cap10_conclusao.md | 6,1 | Cap. 10: conclusão | 31/10/2026 |

##### docs/relatorio/anexos/**

| Caminho | KB | Finalidade | Última data interna |
|---|---|---|---|
| anexos/00_indice_anexos.md | 4,2 | Índice dos 9 anexos, material só no repositório, privacidade («Em revisão pelo grupo, 2.ª versão») | 01/11/2026 |
| anexos/A_dicionario_dados.md | 49,7 | Dicionário de dados: origem e esquema `dw` ao nível da coluna | — (ref. 2020-02-24) |
| anexos/B_mapeamentos_fonte_destino.md | 3,1 | Matriz fonte → camadas com contagens | — |
| anexos/C_regras_qualidade.md | 4,1 | Catálogo Q01–Q10 e contagens por regra | — |
| anexos/D_diagramas_bpmn.md | 2,6 | Reproduções ampliadas das Figuras 6.2–6.4 | 31/10/2026 |
| anexos/E_testes_aceitacao.md | 6,8 | Testes de aceitação: resumo e resultados por fase e ambiente | 31/10/2026 |
| anexos/F_auditoria_validacao.md | 8,4 | Evidências essenciais da auditoria interna e da validação e2e | 31/10/2026 |
| anexos/G_resultados_completos.md | 20,9 | 40 + 126 linhas de `ml.avaliacao_deteccao` e `ml.comparacao_atributo` | — (dados até 2019-12-23) |
| anexos/H_guia_instalacao.md | 9,8 | Guia de instalação (README corrigido a 01/11; H.4 lista as correções) | 01/11/2026 |
| anexos/I_inventario_scripts.md | 6,3 | Inventário de ficheiros SQL/Python: caminho, função, linhas | 31/10/2026 |
| anexos/repositorio/A_dicionario_completo.md | 69,4 | Dicionário de todas as 441 colunas (inclui raw/stg/ml/ctl) | — |
| anexos/repositorio/E_lista_testes.md | 28,3 | Lista das 194 funções de teste (208 testes recolhidos) | 31/10/2026 |
| anexos/repositorio/G_avaliacao_deteccao.csv | 4,0 | Exportação CSV com precisão total | n/a |
| anexos/repositorio/G_comparacao_atributo.csv | 28,6 | Exportação CSV com precisão total | n/a |

##### docs/relatorio/montagem/* (exceto consolidados; ver (c))

| Caminho | KB | Finalidade | Última data interna |
|---|---|---|---|
| montagem/00_capa.html | 0,9 | Fragmento da capa com marcadores por preencher (grupo, nomes, data) e «versão provisória 01/11/2026» | 01/11/2026 |
| montagem/capa.html | 1,2 | Capa como documento HTML completo (duplica 00_capa.html) | 01/11/2026 |
| montagem/01_resumos.md | 3,3 | Resumo, Abstract e palavras-chave | — |
| montagem/02_siglas.md | 1,8 | Lista de siglas e códigos | — |
| montagem/estilo.css | 3,5 | Estilo A4 do PDF | n/a |
| montagem/montar.py | 3,2 | Junta resumos + capítulos + bibliografia + anexos num único Markdown (52 linhas) | n/a |
| montagem/render.py | 4,7 | HTML → PDF com Chromium (playwright), índices paginados em 3 passagens (pypdf, pdftotext) | n/a |
| montagem/folhas.py | 0,6 | Folhas de contacto do PDF para verificação visual (pdftoppm, Pillow) | n/a |
| montagem/verificacao_visual.md | 4,9 | Relatório da verificação da versão consolidada provisória (176 páginas) | 01/11/2026 |

##### docs/relatorio/figuras/ (fontes, scripts e dados; PNG só listados em (d))

| Caminho | KB | Finalidade | Última data interna |
|---|---|---|---|
| figuras/fig3_2_arquitetura_global.mmd | 1,3 | flowchart TB — arquitetura global | — |
| figuras/fig3_3_processos.mmd | 0,7 | flowchart LR — processos principais | — |
| figuras/fig5_1_modelo_origem.mmd | 1,8 | erDiagram da origem (igual a docs/diagramas/modelo_origem.mmd) | — |
| figuras/fig5_2_camadas.mmd | 1,1 | flowchart LR — camadas raw/stg/dw/ml/ctl | — |
| figuras/fig5_3_modelo_dimensional.mmd | 3,0 | erDiagram do DW consolidado (5 dimensões + 6 factos) | — |
| figuras/fig6_1_arquitetura_etl.mmd | 1,5 | flowchart LR — arquitetura do ETL | — |
| figuras/fig6_2_bpmn_fonte_interna.mmd / .bpmn | 1,8 / 16,5 | Carga das fontes internas: .mmd antigo (substituído) e BPMN 2.0 atual | — |
| figuras/fig6_3_bpmn_google_trends.mmd / .bpmn | 1,6 / 18,2 | Carga do Google Trends: idem | — |
| figuras/fig6_4_bpmn_dimensoes.mmd / .bpmn | 0,8 / 10,1 | Carga das dimensões: idem | — |
| figuras/fig7_1_fluxo_analitico.mmd | 1,3 | flowchart LR — fluxo analítico | — |
| figuras/gerar_bpmn.py | 21,3 | Gera os 3 ficheiros BPMN 2.0 (semântica + DI) | — |
| figuras/gerar_fig3_1.py | 3,3 | Cronograma (matplotlib) a partir da folha «Plano de fases» do .xlsx | — |
| figuras/gerar_fig7_2.py | 1,9 | Gráfico de ganhos por atributo (matplotlib) a partir de ganhos_previsao_atributo.csv | — |
| figuras/juntar_capturas.py | 2,2 | Procedimento para juntar as capturas do Metabase (Figuras 7.3–7.8) | 31/10/2026 (docstring) |
| figuras/render_bpmn.js | 1,5 | bpmn-js + playwright → PNG dos BPMN | — |
| figuras/ganhos_previsao_atributo.csv | 2,1 | Dados da Figura 7.2 | n/a |

##### docs/diagramas/*.mmd

| Caminho | KB | Finalidade | Última data interna |
|---|---|---|---|
| diagramas/modelo_origem.mmd | 1,8 | erDiagram da base de origem (9 tabelas) | — |
| diagramas/modelo_dw_fase2.mmd | 2,1 | erDiagram parcial da Fase 2: 5 dimensões + 5 tabelas `ctl` | — |
| diagramas/modelo_dw_fase3.mmd | 2,9 | erDiagram parcial da Fase 3: factos internos + controlo | — |
| diagramas/modelo_dw_fase4.mmd | 1,8 | erDiagram parcial da Fase 4: GT (raw, ficheiro_externo, fact_interesse_pesquisa) | — |
| diagramas/modelo_dw_fase5.mmd | 2,7 | erDiagram parcial da Fase 5: `ml` (painel, avaliação) + factos analíticos | — |
| diagramas/modelo_dw_fase6.mmd | 2,1 | erDiagram parcial da Fase 6: previsão/avaliação (7 entidades) | — |

##### docs/auditoria/ (auditoria interna da Fase 8 — não é documentação narrativa, mas é citada pelo relatório)

| Caminho | KB | Finalidade |
|---|---|---|
| auditoria/a1_csv_origem.py … a7_variaveis_vs_alvo.py | 6,1 / 3,6 / 1,7 / 5,2 / 1,8 / 4,7 / 1,6 | 7 scripts «só de leitura» de evidência de auditoria_fase8.md (a7: verificação anti-fuga da revisão do cap. 7) |
| auditoria/e2e/{comparar.py, impressao.py, guarda.sh} | 2,1 / 0,9 / 1,1 | Comparação e impressão digital de bases; guarda que confirma servidor/base antes de cada passo |
| auditoria/e2e/{comparacao_dw.json, comparacao_origem.json, log_e2e.txt, log_verif.txt, resumo_somas.txt} | 6,8 / 1,4 / 11,9 / 16,1 / 1,6 | Resultados e registos da validação e2e de 31/10/2026 |

#### (b) Estrutura do rascunho do relatório

| Capítulo | Linhas | Títulos de nível 2 (grep -nE '^#{1,2} ') |
|---|---|---|
| cap1_introducao.md | 148 | 1.1 Contexto · 1.2 Caso de estudo: a Nuna Lie e o Visuelle 2.0 · 1.3 Motivação e problema · 1.4 Objetivos · 1.5 Âmbito · 1.6 Estrutura do relatório |
| cap2_viabilidade.md | 222 | 2.1 Viabilidade técnica · 2.2 económica · 2.3 organizacional · 2.4 legal e ética · 2.5 Ganhos esperados e ganhos demonstrados · 2.6 Síntese |
| cap3_planeamento.md | 213 | 3.1 Cenário e intervenientes · 3.2 Metodologia de desenvolvimento · 3.3 Cronograma · 3.4 Arquitetura global e tecnologias · 3.5 Processos principais · 3.6 Objetivos mensuráveis |
| cap4_requisitos.md | 239 | 4.1 Método de levantamento · 4.2 Perfis de utilização · 4.3 RSD · 4.4 Requisitos operacionais, de controlo e de manutenção · 4.5 Requisitos por processo · 4.6 Matrizes de perfis · 4.7 Áreas operacionais · 4.8 Rastreabilidade |
| cap5_sistemas_de_dados.md | 342 | 5.1 Fontes de dados e heterogeneidade · 5.2 Sistema operacional simulado · 5.3 Separação operacional/DW · 5.4 Arquitetura em camadas · 5.5 Modelação dimensional · 5.6 As dimensões · 5.7 Os factos · 5.8 Principais decisões de modelação · 5.9 Verificação do modelo |
| cap6_integracao.md | 441 | 6.1 Arquitetura do ETL · 6.2 Carga incremental simulada · 6.3 Mapeamentos fonte-destino · 6.4 Qualidade de dados e quarentena · 6.5 Google Trends · 6.6 Fluxos de cada carga (BPMN 2.0) · 6.7 Idempotência, transações e falhas · 6.8 Reconciliação origem → DW |
| cap7_visualizacao_analise.md | 457 | «Arquitetura analítica» (sem número) · 7.1 Indicadores de tendência por atributo · 7.2 Deteção precoce por produto (D+14) · 7.3 Previsão da procura por categoria, cor e tecido · 7.4 Prevenção de fuga de informação · 7.5 Avaliação dos modelos · 7.6 Google Trends: hipótese testada e resultado negativo · 7.7 Metabase e dashboards · 7.8 Limitações da análise |
| cap8_construcao_validacao.md | 285 | 8.1 Construção por fases e estrutura do repositório · 8.2 Justificação das ferramentas · 8.3 Estratégia de testes · 8.4 Validação no computador do grupo · 8.5 Auditoria técnica interna · 8.6 Reprodutibilidade · 8.7 Documentação · 8.8 Síntese |
| cap9_analise_critica.md | 182 | 9.1 Resultados · 9.2 Limitações · 9.3 Do protótipo a uma implementação empresarial · 9.4 Ações corretivas e propostas de melhoria · 9.5 Comparação com o projeto de referência do ano anterior |
| cap10_conclusao.md | 72 | Objetivo e sistema construído · Resultados da engenharia de dados · Resultados da análise · Validade da avaliação · Contributos · Perspetivas futuras (sem numeração) |
| **Total** | **2 601** | todos com cabeçalho «Aprovado pelo grupo (31/10/2026)»; cap8 «2.ª versão» |

**Mapa provisório entregável → capítulo (só por títulos; verificação de conteúdo na área C).** indice_proposto.md:6 declara que a estrutura segue «os pontos 1 a 9 do enunciado».

| Entregável (CLAUDE.md §3) | Capítulo / secção | Observação por títulos |
|---|---|---|
| 1. Contexto e objetivos | Cap. 1 (1.1–1.5) | — |
| 2. Viabilidade | Cap. 2 (2.1–2.6) | 4 eixos + ganhos |
| 3. Plano e componentes/serviços | Cap. 3 (3.2–3.5) | Fig. 3.1 cronograma, Fig. 3.2 arquitetura global |
| 4. Plano de requisitos + perfis ↔ processos | Cap. 4 (4.1–4.6); áreas operacionais 4.7; rastreabilidade 4.8 | matrizes perfil × processo e perfil × requisito |
| 5. Tipos de sistemas de dados | Cap. 5 (5.1–5.9) | — |
| 6. Sistema de integração | Cap. 6 (6.1–6.8) | STM, BPMN, idempotência |
| 7. Visualização/análise com ML | Cap. 7 (7.1–7.8) | — |
| 8. Construção, validação, documentação e justificação das ferramentas | Cap. 8 (8.1–8.8) | — |
| 9. Análise crítica | Cap. 9 (9.1–9.5) + Cap. 10 | — |

| Requisito transversal (CLAUDE.md §3) | Onde aparece por títulos | Sinal de alerta |
|---|---|---|
| 5 V justificados (real vs emulado) | sem secção própria; «Volume/Velocidade/Variedade» em 3 linhas do cap. 2, 1 do cap. 5, 2 do cap. 6, 2 do cap. 8 | ⚠️ a confirmar pela área C/D |
| Fontes heterogéneas (estruturadas, semiestruturadas, não estruturadas) | 5.1 «Fontes de dados e heterogeneidade» | ⚠️ o índice (indice_proposto.md:186) e o cap. 9 registam «só dados estruturados» como limitação; decisoes.md D2/D10 |
| Arquitetura em camadas | 5.4 + 6.1 | — |
| Métricas de tendência (crescimento, aceleração, situações extraordinárias) | 7.1 | índice: «crescimento homólogo, momentum, aceleração, z-score robusto» |
| Séries temporais para prever a procura | 7.3 | sazonal ingénuo, ETS, regressões com momentum |
| ML para deteção precoce | 7.2 | modelos M0–M3, origem móvel, alertas |
| Avaliação com métricas + análise crítica | 7.5, 7.8, cap. 9 | MAE, MASE, WAPE, viés, Spearman, top-10% (sem RMSE/sMAPE por títulos — área H) |
| Áreas operacionais | 4.7 | — |

#### (c) Estado das versões consolidadas

| Ficheiro | Bytes | Tamanho | Linhas | Data / estado |
|---|---|---|---|---|
| docs/relatorio/montagem/relatorio_consolidado.md | 351 800 | 343,6 KB | 4 060 | sem data nas primeiras 40 linhas (começa em «# Resumo»); gerado por montar.py («não editar: é gerada», verificacao_visual.md:11) |
| docs/relatorio/montagem/relatorio_consolidado_docx.md | 351 615 | 343,4 KB | 4 049 | idem; difere do anterior em 11 linhas (marcadores ZZINDICEZZ/ZZFIGURASZZ/ZZTABELASZZ dos índices, ausentes na variante DOCX); o script que o gera não está versionado |
| docs/relatorio/montagem/relatorio_consolidado_provisorio.docx | 10 551 616 | 10,1 MB | — | «provisorio» no nome; «gerado diretamente da fonte, sem estilos próprios; índice a atualizar ao abrir; anexos não ficam em paisagem» (verificacao_visual.md:49) |
| docs/relatorio/montagem/relatorio_consolidado_provisorio.pdf | 11 237 367 | 10,7 MB | — | A4, capa + 176 páginas numeradas; 18 figuras, 108 tabelas (verificacao_visual.md:9,29) |

Data e estado declarados: 00_capa.html:15 «Versão consolidada provisória — 01/11/2026 — não é a versão de entrega»; verificacao_visual.md:3 «Data: 01/11/2026 · Estado: versão provisória, não pronta para entrega. Falta a revisão do grupo, o preenchimento da capa e a aplicação do modelo oficial do docente, que ainda não foi recebido». Contagens de controlo no .md (só grep -c): 0 «Aprovado pelo grupo», 0 «Referências usadas neste capítulo» (removidos por montar.py), 3 «01/11/2026», 27 títulos de nível 1 (Resumo, Abstract, Índice, Lista de figuras, Lista de tabelas, Siglas, 10 capítulos, Referências, Anexos, 9 anexos) — coerente com a estrutura declarada.

#### (d) Diagramas: .mmd/.bpmn e correspondência com PNG

| Fonte | Tipo | Linhas | PNG homónimo | Nota |
|---|---|---|---|---|
| docs/diagramas/modelo_origem.mmd | erDiagram | 64 | ✔ modelo_origem.png (172,7 KB) | byte a byte igual a figuras/fig5_1_modelo_origem.mmd (git hash-object); PNG diferente do de figuras/ |
| docs/diagramas/modelo_dw_fase2.mmd | erDiagram | 84 | ✔ (140,4 KB) | parcial: dim_atributo, dim_data, dim_loja, dim_modelo, dim_produto, erro, execucao, quarentena, regra_qualidade, watermark |
| docs/diagramas/modelo_dw_fase3.mmd | erDiagram | 99 | ✔ (233,6 KB) | parcial: dims + fact_compra, fact_relatorio_vendas, fact_reposicao, controlo |
| docs/diagramas/modelo_dw_fase4.mmd | erDiagram | 60 | ✔ (121,0 KB) | parcial: GT (raw_gtrends_interesse, ficheiro_externo, fact_interesse_pesquisa) |
| docs/diagramas/modelo_dw_fase5.mmd | erDiagram | 85 | ✔ (185,5 KB) | parcial: ml (painel_par_semana, avaliacao_deteccao), fact_tendencia_atributo, fact_previsao |
| docs/diagramas/modelo_dw_fase6.mmd | erDiagram | 63 | ✔ (186,2 KB) | parcial: 7 entidades (previsão/avaliação); ≠ fig5_3 |
| figuras/fig3_2_arquitetura_global.mmd | flowchart TB | 31 | ✔ (383,7 KB) | Fig. 3.2 |
| figuras/fig3_3_processos.mmd | flowchart LR | 11 | ✔ (159,9 KB) | Fig. 3.3 |
| figuras/fig5_1_modelo_origem.mmd | erDiagram | 64 | ✔ (347,4 KB) | Fig. 5.1 |
| figuras/fig5_2_camadas.mmd | flowchart LR | 28 | ✔ (265,4 KB) | Fig. 5.2 |
| figuras/fig5_3_modelo_dimensional.mmd | erDiagram | 101 | ✔ (325,9 KB) | Fig. 5.3 — modelo completo: 5 dims + fact_compra, fact_interesse_pesquisa, fact_previsao, fact_relatorio_vendas, fact_reposicao, fact_tendencia_atributo |
| figuras/fig6_1_arquitetura_etl.mmd | flowchart LR | 39 | ✔ (340,3 KB) | Fig. 6.1 |
| figuras/fig6_2_bpmn_fonte_interna.bpmn (+ .mmd antigo, 33 linhas) | BPMN 2.0 XML | — | ✔ (518,5 KB) | Fig. 6.2; PNG gerado do .bpmn por render_bpmn.js; o .mmd está «substituído» (revisao_coerencia_faseA.md:66) |
| figuras/fig6_3_bpmn_google_trends.bpmn (+ .mmd antigo, 30 linhas) | BPMN 2.0 XML | — | ✔ (517,9 KB) | Fig. 6.3; idem |
| figuras/fig6_4_bpmn_dimensoes.bpmn (+ .mmd antigo, 11 linhas) | BPMN 2.0 XML | — | ✔ (303,6 KB) | Fig. 6.4; idem |
| figuras/fig7_1_fluxo_analitico.mmd | flowchart LR | 35 | ✔ (273,9 KB) | Fig. 7.1 |

PNG sem .mmd/.bpmn (outra fonte): fig3_1_cronograma.png ← gerar_fig3_1.py (a partir do .xlsx); fig7_2_ganhos_previsao_atributo.png ← gerar_fig7_2.py + ganhos_previsao_atributo.csv; fig7_3…fig7_8 (dashboards 1–6, 0,8–1,4 MB cada) ← capturas do Metabase juntas por juntar_capturas.py (31/10/2026). Resultado: 19/19 fontes com PNG; 8 PNG com fonte alternativa documentada; 0 PNG órfãos. As 27 referências `figuras/*` nos capítulos e anexos resolvem para ficheiros existentes.

#### (e) Documentos marcados como substituídos e documentos que descrevem estados anteriores

| Documento | Marca explícita? | Evidência | Estado que descreve |
|---|---|---|---|
| docs/proposta_tecnica.md | **Sim** (aviso no topo) | :3-6 «⚠️ Documento substituído … prevalecem o plano, as decisões e a documentação de cada fase»; auditoria_fase8.md:184,252 (B6) | desenho inicial: 10 factos, `dim_semana`, preço como variável, `fact_par_semana` (8 menções) |
| docs/plano_implementacao.md | Não (só «Versão para aprovação — 30/10/2026», :6) | contexto_novo_chat.md:602: `dim_data` do plano substituída por I19; indice_proposto.md:22 coloca-o em 3.º nas fontes de verdade | plano de 30/10 antes das decisões I |
| docs/contexto_novo_chat.md | Parcial (cabeçalho «Atualizado a 31/10») | :5-6 «Próximo passo: aprovar o índice e escrever o relatório»; §8 «Estrutura de pastas (estado real a 30/10/2026)» | estado anterior à escrita do relatório |
| docs/registo_progresso.md | Não | :5 «a aguardar aprovação antes do relatório»; :471 «Escrever o Capítulo 7 (em curso)» vs :463 capítulos aprovados | cabeçalho e §14 anteriores a 31/10 à noite |
| README.md (linha de estado) | Não | :10 «Fase 8 em curso … a aguardar aprovação antes do relatório» | idem; a secção Utilização é a de 01/11 (Anexo H) |
| docs/relatorio/anexos_proposta.md | Sim, pelo próprio texto | :3 «Nenhum anexo foi ainda produzido»; :7 «sete anexos»; :39-41 reletração B/I | proposta anterior aos 9 anexos existentes |
| docs/relatorio/indice_proposto.md (secção Anexos) | Não | :198-206 anexos A–G com letras diferentes das finais (B = scripts SQL; final B = mapeamentos, I = inventário) | índice de 31/10 antes da reletração |
| docs/diagramas/modelo_dw_fase2–5.* | Sim, indiretamente | anexos_proposta.md:52 «diagramas intermédios modelo_dw_fase2–6 … documentos de trabalho, não evidência final»; cada faseN_*.md cita o seu | modelo parcial por fase (fase2 = só dims + ctl) |
| docs/diagramas/modelo_dw_fase6.* | Idem | só 7 entidades de ml/previsão; o modelo completo é figuras/fig5_3 | vista parcial da Fase 6 |
| figuras/fig6_2–6_4_*.mmd | Sim | revisao_coerencia_faseA.md:66 «versões antigas em Mermaid, substituídas pelos BPMN» | versão Mermaid anterior aos .bpmn |
| docs/fase2_dw.md | Sim, no texto | :11 «Os factos e o respetivo ETL ficam para as Fases 3 e 4»; 3 menções a fases posteriores | estado da Fase 2 (por desenho) |
| cap3_planeamento.md:108-113 | — | marcos 05/11–14/12/2026 para fases concluídas a 31/10 | plano vs real (projeto adiantado) |

#### (f) Coerência README ↔ repositório

| Citação no README | Linha | Existe? | Evidência |
|---|---|---|---|
| raiz `visuelle-tendencias/` | 30 | **Não** | remoto `…/Engenharia-de-Sistemas-de-Dados.git`; nome vem da pasta local original (contexto_novo_chat.md:33) |
| `data/sources/` + manifesto | 32 | Sim | data/sources/README.md, manifesto_sha256.csv |
| `data/landing/gtrends/` | 33 | **Não no clone** | .gitignore:7-8 ignora, sem .gitkeep versionado; criada em execução (extract_gtrends.py:55 mkdir parents=True) |
| `database/sources/` (origem_schema.sql, origem_indices.sql) | 35 | Sim | git ls-files |
| `database/dw/` 01–11 por fase | 36 | Sim | 11 ficheiros 01_esquemas … 11_vistas_bi |
| `database/queries/` 6 dashboards | 37 | Sim | 01–06 |
| `docker/docker-compose.yml` postgres_origem, postgres_dw, metabase | 38, 70, 102 | Sim | compose:14,35,56; imagens postgres:16 e metabase/metabase:v0.58.38 (README «PostgreSQL 16», «Metabase v0.58» ✔) |
| `docs/` «proposta, plano, decisões, fases, diagramas, relatório» | 39 | Sim | mas a secção Documentação (137-153) não liga docs/relatorio/, validacao_e2e.md, acompanhamento_projeto.xlsx, docs/auditoria/ |
| `notebooks/analise_exploratoria/` | 40 | Sim | README + 9 scripts + resultados/ |
| `src/config.py`, `bootstrap/{importar_origem,criar_dw}.py` | 42-43 | Sim | configurar_metabase.py existe mas não está na árvore (usado em :101) |
| `src/main_etl.py` etapas dimensoes/factos_internos/google_trends | 44, 84-92 | Sim | main_etl.py:445 ETAPAS; :56 MODOS=(inicial, incremental) |
| `src/etl/{extratores,transforms,loaders}/`, `analise/`, `metabase/`, `utils/` | 45-48 | Sim | git ls-files |
| `modelos/` «pode estar vazia» | 49-50 | Sim | só modelos/.gitkeep |
| `tests/` por fase; `.env.example`; `pytest.ini`; `requirements.txt` | 51-54 | Sim | 12 ficheiros de teste; marcadores lento/completo em pytest.ini |
| `../visuelle2/visuelle2` / `DADOS_ORIGEM_DIR` | 60 | Sim | .env.example:35; config.py:119-128 |
| `python -m src.config`, `src.utils.integridade verificar`, `src.utils.bd` | 74-76 | Sim | bloco __main__ em todos; integridade.py:65 ação «verificar» por omissão |
| `--recriar` (importar_origem), `--atualizar` (criar_dw) | 80, 87 | Sim | importar_origem.py:289; criar_dw.py:154-155 |
| `--etapa todas` (main_analise), `verificar_fase5/6/7` | 95-97, 104 | Sim | main_analise.py:252; utils/verificar_fase{4,5,6,7}.py (fase4 existe mas não é citada — Anexo H.4) |
| `configurar_metabase`, `src.metabase.provisionar`, http://localhost:3000 | 101-104 | Sim | compose:78 `127.0.0.1:${METABASE_PORT:-3000}:3000` |
| `pytest -m "not lento and not completo"`, `-m completo`, `-m lento` | 107, 120-121 | Sim | pytest.ini markers |
| Python «3.14 testado; 3.10 mínimo» | 59, 129 | Parcial | requirements.txt «3.10+»; notebooks README «3.11+» |
| Ligações da secção Documentação (15) | 139-153 | Sim, todas | verificação de links: 0 quebrados |
| Nome da empresa «Nuna Lie» | 1, 5 | Desalinhado com a decisão ZAZA | 0 ocorrências de «ZAZA» no repositório |

#### (g) Presença / ausência

| Item | Estado | Evidência |
|---|---|---|
| docs/enunciado/ (PDF do enunciado) | **Ausente** | test -e; cap1:116 cita «Universidade do Minho, 2026a»; bibliografia.md:56 descreve-o sem anexar |
| docs/decisoes/ (ADR) | **Ausente** — existe docs/decisoes.md (registo tabular, 88 decisões) | decisoes.md:6-53 |
| docs/diario.md | **Ausente** — papel parcialmente coberto por registo_progresso.md (cronológico) | — |
| docs/ideias.md | **Ausente** — anexos_proposta.md e indice_proposto.md são «propostas para decisão do grupo» avulsas | anexos_proposta.md:3 |
| docs/rastreabilidade.md | **Ausente** — existe cap4 §4.8 «Rastreabilidade» dentro do relatório | cap4_requisitos.md:195 |
| docs/apresentacao/ | **Ausente** | test -e |
| docs/auditoria/ | Presente, mas ocupada pela auditoria interna da Fase 8 (16 ficheiros) | git ls-files docs/auditoria |
| Bibliografia com Skenderi et al. (2022) | **Presente**, APA 7, verificada | bibliografia.md:35,53,79; cap1:142 e cap2:210 repetem a entrada nas listas por capítulo |
| CLAUDE.md / AGENTS.md no repositório | Ausentes | test -e; regras anteriores só em contexto_novo_chat.md §0 |
| .gitattributes | Ausente | — |

#### (h) Idioma e termos

Regra: CLAUDE.md §9 proíbe «garant*» e «assegur*» na escrita académica (grafia truncada neste relatório por regra da auditoria). Comandos: `grep -rciwE '<infinitivos>'` e `grep -rnoiwE '<todas as formas>'` em docs/relatorio (sem consolidados), docs/*.md e READMEs.

| Ficheiro | Infinitivos exatos | Todas as formas (garante, garantem, garantido/a(s), garantia, assegura…) | Linhas |
|---|---|---|---|
| docs/relatorio/cap1_introducao.md | 1 | 1 | 68 |
| docs/relatorio/cap4_requisitos.md | 1 | 1 | 58 |
| docs/relatorio/cap5_sistemas_de_dados.md | 0 | 2 | 214, 267 |
| docs/relatorio/cap6_integracao.md | 1 | 5 | 91, 235, 244, 250, 306 |
| docs/relatorio/cap7_visualizacao_analise.md | 0 | 3 | 15, 95, 389 (título da Tabela 7.19) |
| **Subtotal capítulos** | **3** | **12** | — |
| docs/relatorio/anexos/** | 0 | 0 | — |
| montagem/relatorio_consolidado.md e _docx.md | 3 cada (só contagem) | n/c | — |
| docs/proposta_tecnica.md | 1 | 2 | 70, 346 (documento substituído) |
| docs/fase0_ambiente.md | 1 | 1 | 7 |
| docs/fase4_google_trends.md | 0 | 1 | 112 |
| docs/fase5_analise.md | 0 | 1 | 251 (**título** «## 10. Como se garant* que não há informação futura») |
| docs/fase6_previsao.md | 0 | 1 | 216 (**título** «## 9. Como se garant* …») |
| docs/decisoes.md | 0 | 1 | 99 |
| docs/validacao_e2e.md | 0 | 1 | 23 |
| data/sources/README.md | 0 | 1 | 5 |
| README.md, notebooks README, restantes docs | 0 | 0 | — |

Brasileirismos (`grep -rniwE 'você|vocês|arquivo(s)|usuário(s)|registro(s)|deletar|gerenciar|gerenciamento|planilha|equipe|salvar|tela|mouse|fato(s)|contato|detecção|acadêmic|econômic|fenômeno|gênero|cadastro|senha|aplicativo'` em todos os .md fora dos consolidados):

| Ficheiro | Ocorrências |
|---|---|
| docs/relatorio/cap1…cap10, anexos, bibliografia, montagem/*.md | **0** |
| docs/*.md, README.md, data/sources/README.md, notebooks README | **0** (única linha devolvida: «LOGIN» como atributo SQL em fase7_metabase.md:66, não é brasileirismo) |

Observação adicional: a interface do Metabase é provisionada com `site_locale: pt_BR` (provisionar.py:85; fase7_metabase.md:199 explica que não existe pt-PT), pelo que os menus da demonstração mostram termos brasileiros embora os dashboards e consultas estejam em português europeu (A5-09). Fins de linha: `git ls-files --eol` (coluna i/) → 98 i/lf, 27 i/-text (binários), 2 i/none (.gitkeep vazios), 0 i/crlf em README.md, docs/** e READMEs secundários.

### D.6 A6 — Instruções anteriores para assistentes e conflitos com o CLAUDE.md atual

*Resumo:* O repositório (commit único 2641f0f, 01/11/2026, 230 ficheiros) não contém nenhum CLAUDE.md, AGENTS.md nem outro ficheiro de instruções para assistentes; as regras de trabalho anteriores vivem em docs/contexto_novo_chat.md §0 e §13-14, em docs/plano_implementacao.md (fases e testes de aceitação) e em docs/decisoes.md (D1-D10, C1-C3, I1-I75). No essencial são compatíveis com o CLAUDE.md atual (trabalho por fases, nada concluído sem testes executados, decisões datadas e justificadas, português de Portugal, dados brutos fora do Git), mas divergem em pontos concretos: empresa (Nuna Lie descrita como empresa real; 0 ocorrências de ZAZA), portas (DW em 5433, a porta dos laboratórios), ferramenta de visualização (Metabase, sem pgAdmin e sem ADR no formato pedido), estrutura documental (um único decisoes.md em vez de docs/decisoes/ADR-NNNN; registo_progresso.md em vez de diario.md; sem ideias.md, rastreabilidade.md nem apresentacao/) e factos de dados do CLAUDE.md §6 já contrariados pelos ficheiros verificados. O processo descrito (validação no computador do grupo e aprovação por fase, datadas de 30-31/10/2026) está registado só em prosa, num único commit, sem trilho de revisão verificável; a confirmação coletiva fica por obter junto do grupo. A regra de escrita sem as duas palavras proibidas pelo §9 é violada em 23 linhas fora do relatório consolidado, 12 delas em capítulos do relatório. Os caminhos de máquina (C:\Users\MSi\..., /home/claude/...) só aparecem em documentação e scripts de evidência; o pipeline resolve caminhos a partir da raiz do projeto e do .env.

Histórico git (facto de inventário): 1 commit `2641f0f` (2026-11-01 14:52:06 UTC, autor DGomes-17, mensagem «Trabalho prático ESD 2026/27: sistema de dados Nuna Lie / Visuelle 2.0»), ramo `main` = `origin/main`, 230 ficheiros, pack 31,74 MiB. Nenhum CLAUDE.md, AGENTS.md, .cursor, .github ou copilot-instructions versionado (`git ls-files | grep -iE 'claude|agents|cursor|copilot|\.github|instructions'` → 0).

#### (a) Artefacto anterior → o que define

| Artefacto anterior | Natureza | O que define | Evidência |
|---|---|---|---|
| `docs/contexto_novo_chat.md` §0 | regras de trabalho com o assistente | 6 regras obrigatórias: trabalho por fases sem avançar sem autorização explícita; resumo no fim de cada fase e validação «no computador dele»; não alterar/apagar/recriar `visuelle_origem`; evitar operações destrutivas (2 testes `lento` não se correm no computador do grupo; eliminação de ficheiros bloqueada); nada «concluído» sem validação; documentação por fase (`faseN_*.md`, `decisoes.md`, `registo_progresso.md`, `acompanhamento_projeto.xlsx`, `README.md`); português de Portugal; Windows + Docker Desktop + PowerShell + `.venv`; caminhos da máquina anterior | `docs/contexto_novo_chat.md:17-35` |
| `docs/contexto_novo_chat.md` §5, §12, §13 | decisões definitivas, plano aprovado, prevalência de documentos | portas 5434/5433 e UTC; Python 3.10+; Metabase; exclusões (MongoDB, Spark, Kafka, Airflow, comentários sintéticos, meteorologia, imagens); calendário de fases (3: 11-19/11 … 8: até 20/12); hierarquia: `decisoes.md` > `plano_implementacao.md` > `faseN_*.md` > contexto; `proposta_tecnica.md` substituída | `:136-155`, `:530-556`, `:594-602` |
| `docs/contexto_novo_chat.md` §14 | notas práticas de ambiente | o ambiente de desenvolvimento (Linux, `/home/claude`) não transita; fonte de verdade = pasta do utilizador; recriação das bases na cloud (portas 5434/5433, `.env.example`); XLSX editado com openpyxl (gerador fora do repositório); comandos de validação habituais | `:604-623` |
| `docs/registo_progresso.md` | diário/registo por fase | por fase: data, o que foi criado, tabelas de testes (nº; desenvolvimento vs computador do grupo), validação no computador do grupo com hora e versões (Python 3.14, pandas 3.1), problemas encontrados, «Revisão do grupo»/«aprovada pelo grupo» com data; Fase 8: auditoria aprovada, capítulos 1-10 aprovados (31/10/2026), anexos A-I (01/11/2026), montagem provisória (PDF 176 p.), RM1 parcial; próximos passos | `:5`, `:65-83`, `:121-127`, `:174`, `:223-231`, `:347`, `:442`, `:457-471` |
| `docs/plano_implementacao.md` | plano por fases (versão para aprovação, 30/10/2026) | 10 decisões já fixadas; 13 problemas a resolver; arquitetura `raw/stg/dw/ml/ctl`; 8 fases com ficheiros e testes de aceitação por fase; metodologias das aulas PL01-PL04 e NextByte; tabela de cumprimento do enunciado; «Próximo passo: depois da aprovação deste plano» | `:6`, `:17-31`, `:35-51`, `:117-274`, `:278-286`, `:290-305` |
| `docs/decisoes.md` | registo de decisões | D1-D10 (âmbito, 30/10), C1-C3 (anti-fuga, par ativo, nível produto/atributo), I1-I75 (implementação, 30-31/10) em tabela ID/Decisão/Justificação; 7 marcadas como aprovadas/confirmadas/decididas pelo grupo (I28, I29, I31, I38, I51, I52, I58) | `:6-19`, `:21-47`, `:49-127` |
| `docs/fase0_ambiente.md` (modelo dos `faseN_*.md`) | documentação por fase | o que foi criado, variáveis do `.env` com valores por omissão (5434/5433, `../visuelle2/visuelle2`), testes da fase, limitação do ambiente de desenvolvimento (sem Docker Hub), nota PowerShell (`Set-ExecutionPolicy`), notas para o relatório; estado «concluída e validada» com data | `:3`, `:13-37`, `:39-47`, `:54-79` |
| `README.md` | manual de utilização e convenções | estrutura de pastas (`visuelle-tendencias/`), 10 passos em PowerShell com equivalentes Linux, bateria rápida vs comandos destrutivos, stack (Python 3.14 testado; 3.10 mínimo não testado), índice da documentação | `:27-55`, `:57-123`, `:125-154` |
| `docs/relatorio/indice_proposto.md` | regras do relatório | «tudo o que o relatório descreve tem de existir no código e estar coberto por testes ou pela auditoria»; fontes de verdade (código e bases > decisoes/faseN > plano > auditoria_fase8); estrutura provisória pelos pontos 1-9 do enunciado e pela NextByte; índice aprovado a 31/10 | `:3-25` |
| `docs/auditoria_fase8.md` + `docs/auditoria/a1-a7_*.py` | auditoria interna | âmbito, método (scripts só de leitura, reconciliação independente), resultado, problemas M1-M3/B1-B7, correções aprovadas §7 com verificação no computador do grupo | `:1-33`, `:181`, `:241-258` |
| `docs/relatorio/cap3_planeamento.md` §3.2 | metodologia e declaração de IA | 5 passos por fase (âmbito → implementação Linux → validação Windows → aprovação pelo grupo → registo); auditoria «não feita por entidade externa»; uso substancial de IA generativa (dois fornecedores); papel do grupo; cronograma previsto vs real | `:55-69`, `:85-97` |
| `docs/validacao_e2e.md` + `docs/auditoria/e2e/guarda.sh` | protocolo de validação ponta a ponta | bases temporárias, guarda que confirma servidor/porta/`current_database()` antes de cada comando, código igual por SHA-256; caminhos do ambiente anterior | `validacao_e2e.md:3,23-29`; `guarda.sh:5-22` |
| `docs/proposta_tecnica.md` | desenho inicial substituído | aviso no topo: prevalecem plano, decisões e `faseN_*.md`; útil só para mapeamentos, qualidade e modelos | `:3-7` |
| `pytest.ini`, `requirements.txt`, `.env.example`, `.gitignore`, `docker/docker-compose.yml` | convenções técnicas | marcadores `integracao/docker/lento/completo/metabase`; intervalos de versões; variáveis e valores por omissão (incl. administrador do Metabase); exclusão de `.env`, CSV, `data/landing/**`, `modelos/*`; projeto Compose `visuelle`, portas em 127.0.0.1, imagens `postgres:16` e `metabase/metabase:v0.58.38` | `pytest.ini:5-10`; `requirements.txt:5-21`; `.env.example:6-35`; `.gitignore:2-13`; `docker-compose.yml:11-16,26,47,58,78` |
| `docs/acompanhamento_projeto.xlsx` | folha de acompanhamento (binário, 41 KB; não aberto) | folhas Resumo / Plano de fases / Testes / Ficheiros / Decisões com fórmulas; gerador não versionado | `docs/contexto_novo_chat.md:615` |

#### (b) Conflitos e sobreposições com o CLAUDE.md atual (TP/CLAUDE.md, fora do repositório)

| Tema | Estado | CLAUDE.md atual | Repositório | Proposta de resolução |
|---|---|---|---|---|
| Nome da empresa | **conflito** | `:8` ZAZA = empresa idealizada; dados reais da Nuna Lie via Visuelle 2.0 | ZAZA: 0 ocorrências; Nuna Lie em 28 ficheiros, Visuelle em 85; `contexto_novo_chat.md:83` e `registo_progresso.md:28` «empresa real»; `README.md:1-5`; `indice_proposto.md:36`; identificadores `visuelle_*` em `docker-compose.yml:11,17,38,59` e `.env.example:1,6,13,29-30` | Prevalece o CLAUDE.md (decisão do grupo). ADR a fixar o âmbito: narrativa em ZAZA com glossário (ZAZA idealizada · Nuna Lie origem dos dados · Visuelle 2.0 dataset) e identificadores técnicos mantidos, ou renomeação integral (ver A6-02) |
| Portas | **conflito** | `:92` labs em 5432/5433; usar portas livres (ex.: 55432) + projeto Compose próprio | `.env.example:10,17` 5434/5433; `docker-compose.yml:26,47`; `decisoes.md:54` (I2); repetido em 8 documentos | ADR: mudar valores por omissão (55433/55434, I76 substitui I2) ou manter com verificação prévia; projeto `visuelle` já cumpre a 2.ª parte (A6-01) |
| pgAdmin vs Metabase | **conflito de letra**, compatível no espírito | `:89,93` pgAdmin 4 na base recomendada; outras ferramentas só com ADR | pgAdmin: 0 ocorrências; Metabase em 62 ficheiros; D3 (`decisoes.md:12`), justificação em `cap8_construcao_validacao.md:64` | ADR retroativo «Metabase»; CLAUDE.md §5 passa a descrever a stack real; pgAdmin opcional para administração/demonstração (A6-08) |
| Documentação: decisões | **lacuna** | `:68-78` `docs/decisoes/ADR-NNNN` + índice; campos (opções, trade-off, consequências, explicação ao professor, perguntas do júri) | `docs/decisoes.md` único em tabela (`:8,51`), 88 decisões sem esses campos | `decisoes.md` fica como índice; ADR só para decisões estruturais; CLAUDE.md §4.3 admite o formato existente para as já tomadas (A6-03) |
| Documentação: diário | **sobreposição** | `:79-80` `docs/diario.md`, entrada por sessão | `docs/registo_progresso.md` por fase, com datas, testes e aprovações (`:65-83`, `:457-467`) | `registo_progresso.md` assume o papel de diário (nota no topo; entradas por sessão) ou `diario.md` só para sessões futuras; evitar dois diários (ligações em `README.md:150`) |
| Documentação: ideias, rastreabilidade, apresentação | **lacuna** | `:42,51,84-85` | grep → nenhuma ocorrência; não existem | Criar; rastreabilidade semeada de `plano_implementacao.md:290-301` e Capítulo 4; `apresentacao/notas.md` e `perguntas-dificeis.md` a partir dos ADR (A6-03, A6-11) |
| Processo: discutir antes de implementar / aprovação explícita | compatível na regra; **a confirmar com o grupo** na prática | `:47-54` proposta em `ideias.md`, aprovação explícita, sem commit/push sem pedido | `contexto:19-24` aprovação «do utilizador» por fase; `cap3:58,69` «aprovação pelo grupo»; `registo:174,347,457,461-465` e `decisoes:80-83,90,103-104,110` com datas 30-31/10/2026; 1 commit; sem issues/PR verificados | Facto: os documentos afirmam as aprovações e as datas. Sessão de ratificação + ADR-0001; a partir daí `ideias.md` e commits por tarefa (A6-05) |
| Processo: não alterar trabalho de outro membro | compatível; **a confirmar com o grupo** | `:53` | `contexto:22-23` (não alterar `visuelle_origem`; eliminação bloqueada); `indice_proposto.md:18` (nenhuma inconsistência corrigida sem decisão do grupo) | Manter ambas; explicitar no CLAUDE.md que artefactos validados (origem, DW de referência, resultados aprovados) só mudam com decisão registada |
| Regras de teste | compatível, com **lacuna** nos unitários puros e no hook | `:56-65,141` unitários com fixtures pequenas; integração com PostgreSQL; idempotência; divisão temporal; smoke do dashboard; hook antes do commit | `pytest.ini:5-10`; `pytestmark integracao` em 8 módulos; idempotência em 4 ficheiros; anti-fuga e baseline (Fases 5-6); smoke `test_fase7_metabase.py:176,347`; bateria rápida ≈ 20 min (`registo:467`); sem hook | Reconhecer «testes de aceitação por fase» como convenção (§9); unitários puros só para código novo; skill/hook `verify` rápido (A6-07) |
| Escrita: PT-PT | compatível | `:148` | `contexto:31-32`; relatório em PT-PT; `MB_SITE_LOCALE: pt_BR` só na UI (`docker-compose.yml:71`) | Manter; declarar o locale do Metabase como limitação |
| Escrita: palavras proibidas | **conflito** | `:149` | 23 linhas fora do consolidado (12 em capítulos) + 12 em cada consolidado (A6-06) | Corrigir, regenerar o consolidado, grep no `verify` |
| Escrita: APA 7 | compatível | `:150` | `bibliografia.md:3` (APA 7.ª ed., aprovada 31/10) | Manter |
| Dados: nunca versionar brutos | **cumprido** | `:100` | `.gitignore:4-8`; maiores blobs = PDF/DOCX/PNG do relatório; CSV versionados são resultados ≤ 29 KB; manifesto SHA-256 | Manter; acrescentar regra para binários gerados (A6-09) |
| Dados: factos do §6 | **conflito factual** | `:103-111` (667 086 clientes; nov. 2016-dez. 2019; GT 52 semanas antes do lançamento; meteorologia por município) | `contexto:86-119` (665 285 clientes; talões até 06/2021; reposições até 02/2022; GT série global 2015-10→2019-12; sem meteorologia, D10; lojas sem atributos; DW a 2020-02-24, I58) | Prevalece o verificado nos ficheiros: reescrever §6 (proposta 6) |
| Dados: fonte não estruturada (Amazon Reviews) | **lacuna assumida** | `:113-115` | `plano:39` lacuna declarada; `decisoes:19` D10; `contexto:154` | Decisão do grupo (hipóteses 8-9 do brief); se avançar, ADR + impacto nas Fases 3-7 e no relatório (proposta 7) |
| Ambiente: `.gitattributes`/LF | **lacuna sem efeito atual** | `:91` | sem `.gitattributes`; índice 189 i/lf; único `.sh` em i/lf | Criar `.gitattributes` (proposta 4) |
| Ambiente: Windows + Linux | compatível | `:90-91` | `README.md:62-67` PowerShell com equivalentes; `cap3:56-57` desenvolvimento Linux, validação Windows; ETS difere na 3.ª casa decimal (`registo:402`) | Manter; registar a diferença numérica (proposta 5) |
| Segredos | compatível | `:94` | `.gitignore:2`; `.env.example` versionado com valores de desenvolvimento (`anexo H:30`) | Manter; mudar e-mail/palavra-passe do administrador com a renomeação |
| Versões fixadas | **conflito ligeiro** | `:95` | `requirements.txt:5-21` intervalos; `README.md:59` 3.14 testado, 3.10 não; I39 por causa do pandas 3.1 | ADR: `requirements.lock` do ambiente validado ou manter intervalos (proposta 5) |
| Definição de concluído | **sobreposição** | `:152-157` | `contexto:19-24`; `cap3:55-59` (validação no computador do grupo) | Fundir: acrescentar «validado no computador do grupo» ao §10 (A6-12) |
| Enunciado em `docs/enunciado/` | **lacuna** | `:11` | `contexto:42` PDF fora do repositório; `ls docs/enunciado` → não existe | Copiar o PDF (decisão do grupo sobre versionar material do docente) (A6-11) |
| Skills, plugins e MCP (§8) | sem equivalente (lacuna neutra) | `:126-141` | nenhum `.mcp.json`, hook ou skill no repositório | Propor skill `verify` + hook; MCP PostgreSQL só com o papel `metabase_leitura` ou outro só de leitura |
| Arquitetura (§7) | hipótese vs implementado | `:119-124` bronze/silver/gold; NoSQL/streaming opcionais; ETS/SARIMA, Prophet, LightGBM; MAE, RMSE, WAPE, sMAPE, MASE; precisão, recall, antecedência | `README.md:17-24` raw/stg/dw/ml/ctl; modelos B0, ETS, OLS momentum, HistGradientBoosting; MAE, WAPE, MASE, viés, Spearman, top-10%, precisão dos alertas, cobertura; sem RMSE/sMAPE/antecedência em `src` | Reescrever §7 como «implementado» + lacunas a decidir (propostas 8-9; A6-10) |
| Folha XLSX de acompanhamento | obrigação anterior sem equivalente | — | `contexto:25-30` regra 5; gerador fora do repositório | Decidir se continua; se sim, exportar para CSV/Markdown versionável |

#### (c) Caminhos e nomes específicos de outra máquina/ambiente

| Onde (ficheiro:linhas) | Caminho ou nome | Implicação para a reprodutibilidade |
|---|---|---|
| `docs/contexto_novo_chat.md:33-34` | `C:\Users\MSi\Desktop\Mestrado\1\Engenharia de Sistemas de Dados\Trabalho1\visuelle-tendencias` | pasta do utilizador anterior; o clone nesta máquina chama-se `Engenharia-de-Sistemas-de-Dados`; um assistente que siga o documento procura a pasta errada |
| `contexto:35,84`; `.env.example:35`; `README.md:60`; `data/sources/README.md:4`; `fase0_ambiente.md:35`; `anexos/H_guia_instalacao.md:11`; `tests/test_fase0_config.py:14,28` | `Trabalho1\visuelle2\visuelle2` / `../visuelle2/visuelle2` | convenção de pasta irmã, resolvida a partir da raiz do projeto (`src/config.py:23,119`); funciona em qualquer máquina desde que a pasta irmã exista com esse nome ou `DADOS_ORIGEM_DIR` seja definido; o teste usa o valor só como entrada sintética |
| `contexto:42` | `Trabalho1\202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf` | enunciado fora do repositório; o CLAUDE.md `:11` espera `docs/enunciado/` |
| `contexto:271-275`; `README.md:30` | árvore `Trabalho1/` e nome `visuelle-tendencias/` | nome do repositório diferente do clone real; só documental |
| `contexto:273` | subpasta «Claude outputs» dentro de `visuelle2` | cópias antigas fora do repositório; sem efeito |
| `contexto:69`; `registo_progresso.md:23` | `claude/referencias-aulas-e-projeto-2025.md` («projeto ESD») | notas das aulas e do projeto de referência fora do repositório: a fundamentação PL01-PL04/NextByte não é reconstruível a partir do clone |
| `contexto:606`; `validacao_e2e.md:29`; `docs/auditoria/e2e/guarda.sh:6-7,13,22` | `/home/claude`, `/home/claude/e2e/visuelle-tendencias`, `/home/claude/venv314/bin/python` | ambiente Linux do assistente; `guarda.sh` falha noutra máquina (assert do caminho); é evidência, não ferramenta |
| `docs/relatorio/figuras/juntar_capturas.py:5-6` | `/root/.claude/projects/-home-claude/093847e9-…/tool-results/mcp-remote-devices-blob-`; `/home/claude/work/Trabalho1/visuelle-tendencias/docs/relatorio/figuras/` | montagem das capturas (Figuras 7.3-7.8) não reexecutável; regeneração só manual |
| `docs/relatorio/figuras/render_bpmn.js:1`; `docs/relatorio/montagem/render.py:3,22-23` | `playwright` + Chromium | dependência ausente de `requirements.txt` e do Anexo H; necessária só para regenerar figuras e PDF |
| `contexto:301` | `fase2.tar.gz` | ficheiro auxiliar de transferência; não existe no clone |
| `contexto:5,10,289`; `registo:465` | «81 ficheiros», «66 ficheiros», «65 ficheiros» verificados por SHA-256 | contagens de momentos diferentes; o clone tem 230 ficheiros tracked |

Síntese: o pipeline (config, ETL, análise, testes, Compose) não contém caminhos de máquina; as dependências de máquina estão em documentação de passagem de contexto e em scripts de evidência/regeneração de figuras. Recomendação: rotular esses scripts como não reexecutáveis ou parametrizá-los; reescrever o contexto em termos neutros; listar o Playwright como dependência opcional de montagem.

#### (d) Alterações propostas ao CLAUDE.md (secções 5-7 e 11), SEM aplicar

| # | Secção (linha) | Texto atual | Texto proposto | Motivo (evidência) |
|---|---|---|---|---|
| 1 | §5 (`:89`) | «Base recomendada nas aulas práticas: Docker + Docker Compose, PostgreSQL e pgAdmin 4. Segue a metodologia e as técnicas das aulas; outras ferramentas só entram com ADR aprovado.» | «Stack implementada (`docker/docker-compose.yml`, projeto `visuelle`): PostgreSQL 16 em dois serviços (`postgres_origem`, `postgres_dw`) e Metabase v0.58.38 com papel só de leitura sobre 14 objetos de `dw` (D3, I67-I71; ADR retroativo a criar). pgAdmin 4 é opcional, só para administração ou demonstração. Outras ferramentas só com ADR aprovado.» | pgAdmin: 0 ocorrências; Metabase: 62 ficheiros; `decisoes.md:12,119-120`; `cap8_construcao_validacao.md:64` |
| 2 | §5 (`:92`) | «Portas: os contentores dos laboratórios da UC usam 5432 e 5433. Usa portas configuráveis via .env (ex.: 55432) e um nome de projeto Compose próprio.» | «Portas por omissão (`.env.example`): origem 5434, DW 5433, Metabase 3000, publicadas só em 127.0.0.1 (I74). O DW colide com o contentor 5433 dos laboratórios: antes de `docker compose up`, confirmar com `docker ps` e, se necessário, alterar `DW_PORT`/`ORIGEM_PORT` no `.env`. Decisão pendente (ADR): mudar os valores por omissão para 55433/55434. O nome de projeto Compose é `visuelle` (fixo no ficheiro).» | `.env.example:10,17,20`; `docker-compose.yml:11,26,47,78`; `decisoes.md:54,126` |
| 3 | §5 (`:93`) | «pgAdmin em contentor: o host do servidor é o nome do serviço no Compose, não localhost. Se a ligação falhar no Windows por GSSAPI, usar gssencmode=disable (...)» | «Dentro da rede Compose usa-se o nome do serviço (o Metabase liga a `postgres_dw:5432`); a partir do host usa-se `localhost` e a porta publicada. Ordem obrigatória de arranque do Metabase: `python -m src.bootstrap.configurar_metabase` antes do primeiro `up -d metabase`; parar com `stop`, nunca `down -v` sem pedido. A nota pgAdmin/GSSAPI aplica-se só se o pgAdmin for adicionado.» | `docker-compose.yml:66-67`; `README.md:69,100-104,114,123`; `correcoes_faseC.md` (ordem corrigida) |
| 4 | §5 (`:91`) | «Ficheiros .sh usados em contentores precisam de fins de linha LF, definidos em .gitattributes.» | «Não existe `.gitattributes`; o índice está em LF (189 ficheiros i/lf) e o único `.sh` (`docs/auditoria/e2e/guarda.sh`) é um script de evidência não reexecutável. Criar `.gitattributes` (`* text=auto`, `*.sh text eol=lf`, binários `-text`) antes de acrescentar scripts para contentores. Comandos documentados em PowerShell com equivalente Linux (README, secção Utilização).» | `git ls-files --eol`; `README.md:62-67` |
| 5 | §5 (`:90,95`) | «Máquinas: pelo menos parte do grupo usa Windows + VS Code (...)» / «Python com ambiente virtual por projeto e dependências com versões fixadas.» | «Python testado: 3.14 em Windows (computador do grupo) e Linux (desenvolvimento); mínimo declarado 3.10 não testado. `requirements.txt` usa intervalos (`pandas>=2.1,<4`, `numpy>=1.26,<3`, …), não versões fixadas; o pandas 3.1 já obrigou à correção I39. Decisão pendente (ADR): gerar `requirements.lock` a partir do ambiente validado. Diferença numérica conhecida entre plataformas: ETS na 3.ª casa decimal.» | `requirements.txt:5-21`; `README.md:59,129`; `registo_progresso.md:243-244,402` |
| 6 | §6 (`:103-111`) | «Particularidades a respeitar (confirmar nos ficheiros): (...) o Google Trends começa 52 semanas antes do lançamento (...); a meteorologia é diária por município, ligada a cada loja pelo seu município; há 667 086 clientes anonimizados; o período vai de nov. 2016 a dez. 2019 (sem COVID).» | «Factos verificados nos 5 CSV (manifesto SHA-256 em `data/sources/manifesto_sha256.csv`; CSV lidos de `DADOS_ORIGEM_DIR`, nunca copiados, D5): `sales.csv` 106 850 pares × 12 semanas (subconjunto selecionado, 28% dos pares abastecidos, seleção dependente do resultado); `customer_data.csv` 3 184 162 talões de 665 285 clientes, 01/12/2016-24/06/2021; `restocks.csv` 949 766 reposições até 14/02/2022; `price_discount_series.csv` só para os pares de `sales.csv`; `vis2_gtrends_data.csv` 220 semanas × 96 termos (05/10/2015-16/12/2019, cada série normalizada ao seu máximo). Sem meteorologia (D10); lojas sem atributos (sem análise geográfica); preços normalizados (dashboards em unidades). DW de referência cortado a 2020-02-24 (I58); março de 2020 como experiência separada. Anomalias preservadas na origem e tratadas pelo catálogo Q01-Q10.» | `contexto_novo_chat.md:86-119`; `decisoes.md:19,110`; `registo_progresso.md:35-42` |
| 7 | §6 (`:113-115`) | «Fonte não estruturada adicional (ex.: Amazon Reviews 2023, categoria de moda): (...)» | «Estado: não há fonte não estruturada; a lacuna está declarada (`plano_implementacao.md` §1, ponto 1) e os comentários sintéticos foram rejeitados (D10). Uma fonte nova (ex.: Amazon Reviews) é uma proposta a decidir pelo grupo com ADR, estimativa de impacto nas Fases 3-7 e no relatório, ligação só por atributo registada como pressuposto e filtro 2016-2019 antes de carregar.» | `plano_implementacao.md:39`; `decisoes.md:19`; `contexto_novo_chat.md:154` |
| 8 | §7 (`:119-122`) | «Arquitetura de referência (hipótese a validar, não é decisão tomada): landing/bronze → silver → gold (...). Opcionais: NoSQL (...); replay em streaming/CDC (...). Consumidores: modelos (baseline sazonal, ETS/SARIMA, Prophet, LightGBM) e dashboard por perfil.» | «Arquitetura implementada: `visuelle_origem` (esquema `origem`, 8 tabelas + `importacao`) → ETL Python (`src/main_etl.py`: `dimensoes`, `factos_internos`, `google_trends`; watermark + data de referência, D6) → `visuelle_dw` com `raw` (imutável por execução), `stg` (transitória), `dw` (5 dimensões + 6 factos, Kimball), `ml` (painel, variáveis D+14, avaliação), `ctl` (execuções, watermarks, Q01-Q10, quarentena) → `src/main_analise.py` (`tendencias`, `deteccao`, `sensibilidade`, `previsao`) → Metabase (6 dashboards RSD1-RSD6). Correspondência para a explicação: bronze≈raw, silver≈stg, gold≈dw. Modelos: sazonal ingénuo B0, ETS Holt-Winters, OLS com momentum/aceleração/GT, HistGradientBoosting M0-M3. Não implementados (decisão do grupo se entram): NoSQL, streaming/CDC real (D3/D6), Prophet, LightGBM, SARIMA.» | `README.md:17-24`; grep em `src`: prophet/lightgbm/sarima 0, HistGradientBoosting 1, ETS 4 |
| 9 | §7 (`:123-124`) | «Avaliação da previsão: backtesting com origem móvel; MAE, RMSE, WAPE, sMAPE e MASE. Avaliação da deteção: precisão, recall e antecedência média.» | «Avaliação implementada: nível atributo com origem móvel em 2019, horizontes 1/4/8 semanas, MAE, WAPE, MASE, viés e IC por bootstrap emparelhado com o sazonal ingénuo (I64); nível produto com WAPE, Spearman, precisão top-10%, precisão dos alertas operacionais (37,5%) e cobertura do top-10% real (65,8%) (I73). As origens de 2019 não são validação independente (I65). Não calculados: RMSE, sMAPE e antecedência média (0 ocorrências em `src`). Decisão pendente: acrescentar sMAPE/RMSE (S) e definir «antecedência» face à janela fixa D+14, ou documentar a janela como equivalente.» | `decisoes.md:116-117,125`; grep em `src`: smape 0, rmse 0, antecedência 0 |
| 10 | §11 (`:159-161`) | «A implementação foi iniciada por um colega. Primeira tarefa: auditoria completa e imparcial (...). Depois da auditoria, propõe alterações às secções 5-7 e 11 (...)» | «Estado a 07/11/2026: repositório em commit único `2641f0f` (01/11/2026), ramo `main`, 230 ficheiros. Segundo a documentação interna: Fases 0-7 concluídas e validadas no computador do grupo (30-31/10/2026); Fase 8 com auditoria interna (`docs/auditoria_fase8.md`), 10 capítulos e 9 anexos aprovados e relatório provisório (PDF 176 p.) em `docs/relatorio/montagem`; modelo do docente em falta; Metabase não recriado em ambiente isolado (RM1 parcial). Regras anteriores em `docs/contexto_novo_chat.md` §0 e §13-14: este CLAUDE.md prevalece e o contexto passa a histórico. A pasta `docs/auditoria/` já contém os scripts da auditoria interna (a1-a7, e2e/): a auditoria externa usa a subpasta `docs/auditoria/externa-2026-11/`. Ratificação do estado pelo grupo pendente (ADR-0001). Depois da auditoria, aplicar as alterações às secções 5-7 só com aprovação.» | `git log`; `registo_progresso.md:5,465`; `git ls-files docs/auditoria` |

