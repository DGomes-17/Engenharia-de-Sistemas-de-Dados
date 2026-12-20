# 👗 Deteção Precoce de Tendências e Previsão da Procura — ZAZA

> **Engenharia de Sistemas de Dados** | Mestrado em Inteligência Artificial | Universidade do Minho | 2026/27

Sistema de análise de dados para a **ZAZA**, uma cadeia de moda *fast fashion* idealizada para este trabalho, com
lojas físicas e loja online. Os dados são reais: as vendas, as reposições e os descontos da Nuna Lie, retalhista
italiana de moda, publicados no dataset **Visuelle 2.0** (Skenderi et al., 2022). O sistema integra esse histórico
com duas fontes externas, as pesquisas online (Google Trends) e as reviews de moda da Amazon (em MongoDB), num
Data Warehouse em camadas. Calcula indicadores de tendência, deteta precocemente produtos em aceleração e prevê a
procura por produto e por categoria, cor e tecido. O [glossário](docs/glossario.md) separa a empresa (ZAZA), a
marca dos dados (Nuna Lie) e o dataset (Visuelle 2.0).

**Estado (19/12/2026):** o sistema está implementado.
- **Fases 0 a 7:** origem, Data Warehouse, factos internos com carga incremental simulada, Google Trends, indicadores e deteção precoce, previsão por atributo e Metabase (7 dashboards, com acesso por perfil).
- **Fase 9:** reviews da Amazon em MongoDB, a fonte semiestruturada ([documentação](docs/fase9_reviews.md)).
- **Fase 10:** velocidade emulada em micro-lotes semanais, numa base de demonstração ([documentação](docs/fase10_microlotes.md)).
- **Fase 8 (documentação e relatório):**
  - as auditorias estão feitas: a [técnica global](docs/auditoria_fase8.md), a [inicial](docs/auditoria/2026-11-08-auditoria-inicial.md) e a [final](docs/auditoria/2026-12-10-auditoria-final.md);
  - as decisões das auditorias estão aplicadas e registadas nos [ADR](docs/decisoes/README.md); as correções da auditoria final estão aplicadas (Blocos 0 a 6);
  - o relatório está em Typst, com o modelo do docente, em [`docs/relatorio/`](docs/relatorio/) ([ADR-0022](docs/decisoes/ADR-0022-relatorio-em-typst.md));
  - faltam o envio e a apresentação.
- **Bateria final (19/12/2026):** 970 testes, 969 aprovados e 1 ignorado (precisa do pandoc); os verificadores das Fases 4 a 7 e 9 sem falhas. A 1.ª passagem encontrou um defeito de integração no reprocessamento a partir da `raw`, corrigido antes da 2.ª ([registo](docs/auditoria/2026-12-19-bateria-final.md)).
- **Reprodução noutra máquina (P-23, 19/12/2026):** por um membro do grupo, na sua máquina, seguindo o README do commit `e23624a` (15/12/2026): critério cumprido, com desvios ao README e ao pré-registo ([resultados](docs/auditoria/reproducao-membro-2026-12-16/resultados.md)).

Ver o [diário](docs/diario.md) e o [registo de progresso](docs/registo_progresso.md).

---

## 🏗️ Arquitetura

```
visuelle_origem (PostgreSQL)          visuelle_dw (PostgreSQL)                         Metabase
 ├ produto, loja, cliente              raw  ─ incrementos extraídos                     (Fase 7)
 ├ compra_cliente          ─ETL──▶     stg  ─ limpo, tipado, validado (transitório)
 ├ lancamento_produto_loja  Python      dw   ─ 5 dimensões + 7 factos           ──────▶
 ├ venda_semanal_relatorio              ml   ─ painel, variáveis, modelos
 ├ desconto_semanal                     ctl  ─ execuções, watermarks, quarentena
 └ reposicao
CSV Google Trends ──ETL──▶ raw
JSONL Amazon Reviews ─▶ MongoDB reviews_amazon ─ETL─▶ raw   (Fase 9, fonte semiestruturada)
```

## 📁 Estrutura do repositório

```
Engenharia-de-Sistemas-de-Dados/
├── data/
│   ├── sources/              # manifesto SHA-256 dos CSV originais (os CSV ficam em DADOS_ORIGEM_DIR)
│   └── landing/gtrends/      # cópias datadas do CSV do Google Trends (uma por conteúdo; Fase 4)
├── database/
│   ├── sources/              # origem_schema.sql, origem_indices.sql (Fase 1)
│   ├── dw/                   # 01–05 (Fase 2), 06 factos internos (3), 07 Google Trends (4), 08 analíticos e 09 ml (5), 10 vistas (6), 11 vistas BI (7), 12 reviews (9), 13 avaliação dos alertas (D-03), 14 sMAPE e RMSE (D-09), 15 vista loja × semana (D-12), 16 robustez e correções (auditoria final), 17 comentário do Google Trends (verificação final), 18 operação, monitorização e lojas (programa de excelência, ADR-0025);
│   │                         # manifesto_sha256.csv: SHA-256 de cada script aplicado (ETL-09, verificado por teste sem DW)
│   └── queries/              # consultas dos 7 dashboards do Metabase (Fase 7; o 7.º da D-12)
├── docker/docker-compose.yml # postgres_origem, postgres_dw, metabase (Fase 7), mongo_reviews (Fase 9)
├── docs/                     # proposta, plano, decisões, documentação por fase, diagramas, relatório
├── notebooks/analise_exploratoria/   # testes exploratórios que fundamentaram as decisões
├── src/
│   ├── config.py             # configuração central (.env)
│   ├── bootstrap/            # importar_origem.py (Fase 1), criar_dw.py (Fase 2), configurar_metabase.py (Fase 7), configurar_mongo.py e importar_reviews.py (Fase 9); configurar_leitura_origem.py (papel só de leitura na origem, E51)
│   ├── main_etl.py           # orquestrador do ETL (etapas dimensoes, factos_internos, google_trends e reviews)
│   ├── main_analise.py       # orquestrador da análise: tendências, deteção, sensibilidade e previsão (Fases 5 e 6)
│   ├── main_microlotes.py    # micro-lotes semanais numa base de demonstração (Fase 10, D-02)
│   ├── agendamento.py        # tarefa semanal dos micro-lotes e aviso de falhas (RO7, ADR-0025)
│   ├── etl/{extratores,transforms,loaders}/
│   ├── analise/              # painel, indicadores, variáveis D+14, deteção precoce (Fase 5); previsão e avaliação (Fase 6); experiência das reviews (Fase 9); experiência de robustez (auditoria final); artefactos dos 5 modelos do corte operacional (RM9) e experiências pré-registadas do programa de excelência (experiencia_*.py)
│   ├── metabase/             # dashboards como código: especificação e provisionamento pela API (Fase 7)
│   ├── reviews/              # configuração do MongoDB das reviews: ligação, utilizadores, janela (Fase 9)
│   └── utils/                # bd.py, integridade.py, controlo.py, quarentena.py, verificar_faseN.py; antes_do_commit.py (hook, D-08);
│                             # relatorio.py e relatorio_conversao.py (relatório em Typst, ADR-0022); copias.py (cópias com teste de
│                             # restauro, RM8); eliminar_titular.py e supressao.py (RC8); verificar_reprocessamento.py (E50)
├── modelos/                  # fora do Git: os 4 HistGradientBoosting e o ingénuo do corte operacional (joblib + JSON com
│                             # SHA-256, commit, parâmetros e SHA-256 do treino) e o registo de versões (registo.jsonl),
│                             # gravados pela etapa deteccao (RM9); os modelos dos cortes de avaliação são treinados em
│                             # cada execução (determinísticos) e os resultados ficam no DW (fact_previsao)
├── tests/                    # testes de aceitação por fase; tests/unitarios/ com a bateria unitária (D-08)
├── .github/workflows/ci.yml  # CI: ruff + testes unitários (D-08)
├── .githooks/pre-commit      # hook de pré-commit (ativar com git config core.hooksPath .githooks)
├── .env.example
├── pytest.ini
├── requirements.lock         # versões exatas do ambiente validado (instalação reprodutível, D-07)
└── requirements.txt          # intervalos de versões (para atualizar o lock)
```

## 🚀 Utilização

Pré-requisitos: Docker Desktop, Python 3.14 (suportado e testado; o `requirements.lock` exige Python ≥ 3.12, por
causa do numpy 2.5 e do scipy 1.18) e a pasta com os CSV do Visuelle 2.0 ao lado do repositório (`../visuelle2`;
se o zip oficial criar uma subpasta, aponte para ela) ou indicada em `DADOS_ORIGEM_DIR`. Para compilar o relatório, o Typst 0.15.1. Para a Fase 9, os dois ficheiros do Amazon Reviews 2023 em `../amazon_reviews_2023` ou em
`DADOS_REVIEWS_DIR` (ver [fontes de dados](data/sources/README.md)). Espaço em disco medido a 2026-12-10: origem
863 MB, DW 2,6 GB e MongoDB ≈ 1,1 GB (pasta de dados); para a demonstração dos micro-lotes, mais 1,6 GB da base e 1,6 GB
do instantâneo.

**Guardar a saída num ficheiro, no Windows.** Com a saída redirecionada (`Tee-Object`, `>` ou `|`), o Python escreve
na página de código do Windows (cp1252), e um comando que imprima um carácter fora dela, como «−», termina com
`UnicodeEncodeError` (código 1). Na reprodução P-23 (19/12/2026), aconteceu no `experiencia_robustez` do passo 8,
depois de os resultados já estarem gravados no DW. Antes de redirecionar, defina na mesma sessão do PowerShell
`$env:PYTHONUTF8 = "1"` e `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` (no Git Bash,
`export PYTHONUTF8=1`). Na consola, sem redirecionar, não é preciso.

**Requisitos medidos** em duas reproduções de raiz, sem o Metabase nem os micro-lotes, em Windows 11 com Python 3.14.7:
- **P-22** (15/12/2026), no computador do grupo, com 8 CPU e 15,4 GiB no Docker/WSL2 e os contentores já criados
  ([`docs/auditoria/e2e-2026-12-15/`](docs/auditoria/e2e-2026-12-15/resultados.md));
- **P-23** (19/12/2026), por um membro do grupo, na sua máquina, no commit `e23624a`: Intel Core i9-14900HX (24 núcleos,
  32 lógicos), 29,7 GB de RAM, 32 CPU e 14,5 GiB no Docker/WSL2, com os contentores e as imagens criados de raiz
  ([`docs/auditoria/reproducao-membro-2026-12-16/`](docs/auditoria/reproducao-membro-2026-12-16/resultados.md)).

Valores:
- **Tempo:** na P-22, cerca de 38 min de execução dos comandos dos passos 1, 3 a 8 e 10 (39 min de relógio nos passos
  3 a 10); os mais longos são a análise do passo 8 (≈ 17 min) e as reviews do passo 10 (≈ 9 min). Na P-23, os mesmos
  comandos levaram cerca de 13 min, e todo o âmbito (passos 1 a 8 e 10, com todas as experiências do passo 8, os
  quatro verificadores, a bateria unitária e a contagem) cerca de 45 min de execução e 2 h 25 min de relógio, com o
  registo feito à mão. O primeiro `up -d mongo_reviews` levou 13,5 min, quase todo a transferir a imagem.
- **Memória:** pico de 1,6 GiB num processo Python (carga dos factos internos). Os contentores chegaram a 0,7 GiB
  (origem), 1,3 GiB (DW) e 1,5 GiB (MongoDB), segundo o `docker stats`, que inclui a cache (P-22; na P-23 não se mediu).
- **Disco:** num DW criado de raiz, origem 0,9 GB, DW 2,9 GB, MongoDB 0,9 GB e `.venv` 0,5 GB; as imagens Docker
  ocupam cerca de 0,6 GB (PostgreSQL), 1,3 GB (MongoDB) e 1,5 GB (Metabase). Na P-23, o espaço livre do Windows desceu
  15,8 GB do início ao fim, incluindo o crescimento do disco virtual do Docker/WSL2, que não encolhe sozinho: reserve
  pelo menos 16 GB, além dos dados.
- **Sem dados:** só a bateria unitária (`python -m pytest -m unitario`, ≈ 3 min; 4 min 27 s na P-23), que a CI corre
  sem bases nem `.env`.

```powershell
# 1. Configuração
copy .env.example .env                       # Linux/macOS: cp .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1                 # Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.lock    # versões exatas do ambiente validado (D-07); requirements.txt só para atualizar

# 2. Só as duas bases de dados (o Metabase arranca no passo 9, depois de configurar_metabase)
docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw
docker compose --env-file .env -f docker/docker-compose.yml ps    # ambos "healthy"

# 3. Verificações
python -m src.config                         # configuração e CSV encontrados
python -m src.utils.integridade verificar    # CSV originais intactos
python -m src.utils.bd                       # ligação às duas bases

# 4. Base de origem (Fase 1)
python -m src.bootstrap.importar_origem      # cria e povoa visuelle_origem (≈ 4 min; 214 s na auditoria)
                                             # (--recriar apaga e reimporta a origem: ver "Comandos destrutivos")

# 5. Data Warehouse (Fase 2)
python -m src.bootstrap.criar_dw             # estrutura completa: aplica database/dw/01–18 (recusa se o DW já existir)
python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24
# Num DW criado numa versão anterior, `criar_dw --atualizar` aplica só os ficheiros SQL em falta, sem apagar dados.
# Recusa (código 2) se um ficheiro já aplicado mudou, porque não o volta a executar (ETL-09): a mudança vai para um
# script novo. Se só mudaram comentários ou formatação, `--atualizar --aceitar-alterados` regista o SHA-256 atual.
# Sem DW, tests/unitarios/test_scripts_sql_aplicados.py compara os scripts com database/dw/manifesto_sha256.csv (CI e hook);
# um script novo acrescenta lá a sua linha (a mensagem do teste dá-a).

# 6. Factos internos (Fase 3) — carga incremental simulada
python -m src.bootstrap.criar_dw --atualizar # só num DW anterior à Fase 3; numa instalação nova não há nada a aplicar
python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24
python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia AAAA-MM-DD   # cargas seguintes

# 7. Google Trends (Fase 4) — fonte externa lida diretamente do CSV
python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24
python -m src.utils.verificar_fase4          # verificação só de leitura (30 verificações)

# 8. Análise: indicadores, deteção precoce, previsão por atributo e avaliação (Fases 5 e 6)
python -m src.main_analise --etapa todas --data-referencia 2020-02-24   # já inclui a previsão
python -m src.utils.verificar_fase5          # verificação só de leitura
python -m src.utils.verificar_fase6          # verificação só de leitura + comparação com o sazonal ingénuo
python -m src.analise.artefactos             # modelos guardados do corte operacional (RM9): lista e confere o SHA-256
# (só para repetir apenas a previsão: python -m src.main_analise --etapa previsao --data-referencia 2020-02-24)
python -m src.analise.experiencia_robustez --data-referencia 2020-02-24   # robustez da deteção: cortes de 2018, IC por
                                             # bootstrap e leituras pré-registadas (experiência isolada; auditoria final)
python -m src.analise.experiencia_atributo_2018 --data-referencia 2020-02-24   # previsão por atributo nas origens
                                             # de 2018-07-02 a 2018-12-31 (E24, P-09; experiência isolada, só
                                             # depois do pré-registo): só lê o DW e grava um CSV do Anexo G
# Outras experiências pré-registadas do programa de excelência (docs/ideias.md, P-08 a P-21): só leem o DW, gravam
# CSV (Anexo G ou docs/auditoria/) e imprimem o resumo MD5 das tabelas de resultados antes e depois
python -m src.analise.experiencia_empresa_d14       # P-10: M2 contra a decisão revelada da empresa (stock até D+14)
python -m src.analise.experiencia_limiares          # P-11: curva de limiares dos alertas (produto e atributo)
python -m src.analise.experiencia_intervalos        # P-12: intervalos de previsão empíricos do M2 (demorado)
python -m src.analise.experiencia_descritivas --parte a   # P-14 a P-18: uma parte de cada vez (a, b, c, d, e)
python -m src.analise.experiencia_monitorizacao     # P-08: monitorização retrospetiva (precisa do script 18)
python docs/auditoria/a8_numeros_finais.py          # P-21: recálculo do alvo e do bootstrap, sem src.analise

# 9. Metabase e dashboards (Fase 7) — http://localhost:13000 (porta METABASE_PORT do .env)
python -m src.bootstrap.configurar_metabase  # utilizador só de leitura + base de metadados (ANTES do 1.º arranque)
docker compose --env-file .env -f docker/docker-compose.yml up -d metabase
python -m src.metabase.provisionar           # cria/atualiza a ligação, os 7 dashboards e as contas por perfil (idempotente)
                                             # administrador: METABASE_ADMIN_EMAIL do .env (admin@zaza.local no .env.example)
                                             # contas de demonstração <perfil>@zaza.local (palavra-passe METABASE_DEMO_PASSWORD)
python -m src.utils.verificar_fase7          # verificação só de leitura

# 10. Reviews da Amazon em MongoDB (Fase 9, ADR-0019) — fonte semiestruturada; ficheiros em DADOS_REVIEWS_DIR
docker compose --env-file .env -f docker/docker-compose.yml up -d mongo_reviews   # na 1.ª vez, transfere a imagem (≈ 1,3 GB)
python -m src.bootstrap.configurar_mongo     # utilizadores (carga e só leitura), coleções e índices (idempotente)
python -m src.bootstrap.importar_reviews     # verifica o manifesto e carrega a janela do Visuelle (idempotente)
python -m src.bootstrap.criar_dw --atualizar # só num DW anterior à Fase 9 (aplica 12_reviews.sql e seguintes)
python -m src.main_etl --etapa reviews --modo inicial --data-referencia 2020-02-24
python -m src.utils.verificar_fase9          # verificação só de leitura (relê os ficheiros originais, ≈ 2 min)
python -m src.utils.verificar_fase9 --amostra 100   # opcional, fora da instalação: amostra local (fora do Git) para validação (manual ou assistida); depois: --precisao
python -m src.analise.experiencia_reviews --data-referencia 2020-02-24   # valor preditivo (experiência isolada)

# 11. Velocidade em micro-lotes (Fase 10, D-02) — numa base de demonstração; o DW principal não é tocado
python -m src.main_microlotes --preparar --inicio 2019-10-07   # cria visuelle_dw_demo, carga inicial e análise (≈ 9 min)
python -m src.metabase.provisionar --demo    # ligação à base de demonstração e a dashboard dos micro-lotes (≈ 2 min)
python -m src.main_microlotes --semanas 1    # um micro-lote: ETL incremental + tendências (≈ 1 min)
python -m src.main_microlotes --semanas 1 --analise tendencias,deteccao   # + deteção precoce (≈ 4 min)
python -m src.main_microlotes --estado       # watermarks e últimas execuções da base de demonstração
python -m src.agendamento                    # RO7 (ADR-0025): mostra a tarefa semanal (Windows ou cron), sem a registar
python -m src.agendamento --verificar        # aviso de falhas: 0 = nada a rever, 3 = execuções a rever, 1 = DW inacessível
# Instantâneo da base de demonstração, para repetir a demo sem a preparar de novo (antes do provisionar --demo:
# o PostgreSQL só copia uma base sem ligações abertas) e reposição a partir dele (9 s; fecha as ligações à base):
docker exec visuelle-postgres_dw-1 psql -U dw -d postgres -c "CREATE DATABASE visuelle_dw_demo_inst TEMPLATE visuelle_dw_demo STRATEGY FILE_COPY;"
docker exec visuelle-postgres_dw-1 psql -U dw -d postgres -c "DROP DATABASE visuelle_dw_demo WITH (FORCE);" -c "CREATE DATABASE visuelle_dw_demo TEMPLATE visuelle_dw_demo_inst STRATEGY FILE_COPY;"

# 12. Testes (por omissão, o pytest.ini deixa de fora os `lento` e os `completo`; um -m na linha de comandos substitui o filtro)
python -m pytest -m unitario                       # bateria unitária: funções puras, dados sintéticos, sem bases (712 testes, ≈ 3 min; a da CI)
                                                   # sem o Typst e o pandoc (opcionais), alguns ficam ignorados: 4 na CI a 19/12/2026, 2 na P-23
python -m pytest                                   # bateria de aceitação (precisa das bases; não escreve na origem; 957 testes, ≈ 46 min a 19/12/2026)
git config core.hooksPath .githooks                # uma vez por clone: ativa o hook de pré-commit (D-08)

# 13. Relatório (Typst 0.15.1, ADR-0022)
python -m src.utils.relatorio compilar             # gera docs/relatorio/build/relatorio.pdf (fora do Git)
python -m src.utils.relatorio verificar            # compila e verifica: avisos, remissões, citações, regras de escrita, glifos, páginas e tamanho
```

**Reprocessamento a partir da `raw`** (E50). Reconstrói os factos numa base temporária só a partir da `raw` do DW,
com o código de carga do ETL (dimensões e fontes internas pela `etapa_dimensoes` e pelo `carregar_fonte`, com um
extrator da `raw` no lugar do da origem), e compara-os com os do DW por chaves naturais (EXCEPT nos dois sentidos).
Não abre a origem nem o MongoDB (nos testes, a origem é inalcançável): precisa só do contentor do DW. O DW só é lido; a base temporária
`visuelle_dw_teste_reprocessamento_verificacao` é recriada e apagada no fim (`--manter` guarda-a).

```powershell
python -m src.utils.verificar_reprocessamento      # os cinco factos; por facto, «iguais N | diferentes M»
python -m src.utils.verificar_reprocessamento --fontes fact_opiniao_atributo --reviews-primeira-extracao
                                                   # só a 1.ª extração das reviews (anterior à recarga de 2026-12-10),
                                                   # com a regra da P-07: as mesmas 6 433 linhas (≈ 5 min)
```

Com diferenças, o comando termina com o código 1 e as diferenças reportam-se, sem ajustar nada (ADR-0009).
O extrator da `raw` aplica a lista de supressão do RC8, como o da origem: um titular eliminado não volta num
reprocessamento (correção de 19/12/2026, depois do defeito encontrado na bateria final). Com os cinco factos
do DW principal, a 19/12/2026, depois da correção: 5 398 331 linhas iguais ao DW, 0 diferenças, em 6 min 17 s (cria uma
base temporária com todos os factos; [saída](docs/auditoria/evidencias/2026-12-19-verificar-reprocessamento.txt)).

**Testes, CI e *hook*** (D-08, [ADR-0016](docs/decisoes/ADR-0016-estrategia-de-testes.md)):
- **Pirâmide de testes:**
  - na base, os testes unitários (`tests/unitarios/` e os marcados `unitario` nas fases; 712 a 19/12/2026), com dados sintéticos;
  - acima, os testes de integração e de aceitação por fase (249 marcados `integracao` a 19/12/2026), sobre as bases e os dados reais.
- **Marcadores** (`pytest.ini`, com `--strict-markers`): `unitario`, `integracao`, `dados` (precisam do `.env` local e dos CSV do Visuelle 2.0, fora do Git), `mongo`, `metabase`, `docker`, `lento` (destrutivos ou demorados) e `completo` (histórico completo em bases temporárias).
- **CI** (`.github/workflows/ci.yml`): em cada PR e em cada *push* para o `main`, corre o `ruff` (`ruff.toml`), valida o `docker-compose.yml` e corre a bateria unitária, sem bases nem `.env` (a 19/12/2026: 708 aprovados e 4 ignorados, por faltarem na CI o pandoc, o Typst e a fonte Carlito).
- ***Hook* de pré-commit** (`.githooks/pre-commit`):
  - recusa ficheiros com mais de 5 MB, caminhos de dados e ficheiros `.env` (exceto o `.env.example`);
  - corre a bateria unitária quando o commit tem código, SQL, dependências ou configuração dos testes;
  - só atua nos clones onde foi ativado e contorna-se com `--no-verify`: a barreira comum a todos é a CI.

Os testes rápidos não escrevem na base de origem. Os 5 testes de idempotência (Fases 3 a 6 e 9) repetem as cargas
no DW principal só para confirmar que os dados de negócio não mudam; deixam registos técnicos (por exemplo, novas
linhas em `ctl.execucao`).

Parar sem remover contentores nem volumes: `docker compose --env-file .env -f docker/docker-compose.yml stop`

**Portas e contentores** (D-07, [ADR-0015](docs/decisoes/ADR-0015-ambiente-de-execucao.md)):
- **Portas por omissão:** origem 15434, DW 15433, Metabase 13000 e MongoDB 17017. Ficam fora das portas dos laboratórios da UC (5432 e 5433) e da gama dinâmica do Windows (49152–65535), onde o Hyper-V reserva blocos de portas.
  - Mudam-se no `.env`.
  - Para confirmar que estão livres: `Get-NetTCPConnection -State Listen -LocalPort 15434,15433,13000,17017` e `netsh int ipv4 show excludedportrange protocol=tcp`.
- **Nomes dos contentores:** são os do Compose, `visuelle-<serviço>-1` (ver `docker compose ps`), sem nomes fixos.
- **Uma 2.ª instância,** por exemplo ao lado dos contentores das aulas: outro nome de projeto e outras portas num 2.º ficheiro `.env`, com `docker compose -p <nome> --env-file <ficheiro> -f docker/docker-compose.yml up -d postgres_origem postgres_dw` (o Metabase e o MongoDB arrancam à parte, como nos passos 9 e 10).

**Inspeção com o pgAdmin 4 desktop** (opcional; D-05, [ADR-0012](docs/decisoes/ADR-0012-metabase-como-visualizacao.md)). Os dashboards são o Metabase; o pgAdmin serve para inspecionar as bases.
- Registar dois servidores com host `localhost` e as portas do `.env` (`ORIGEM_PORT` e `DW_PORT`).
- Para ver os 17 objetos agregados do esquema `dw` que o Metabase lê (sem talões, lojas, reposições nem opiniões), usar o utilizador só de leitura `metabase_leitura`.
- Para o resto do `dw` e para as camadas `raw`, `stg`, `ml` e `ctl`, o utilizador `dw`, que pode escrever: usar com cuidado.
- Em Windows, se a ligação falhar por GSSAPI, pôr *GSS encryption mode* = `disable` (separador *Parameters*).

**Comandos longos ou destrutivos** (não usar sobre bases que se queiram manter):

| Comando | Efeito |
|---|---|
| `python -m pytest -m completo` | os 6 testes `completo` (≈ 18 min a 19/12/2026) carregam todo o histórico, ou a 1.ª extração das reviews da `raw` (E50), em bases temporárias |
| `python -m pytest -m lento` / `python -m pytest -m ""` (todos) | os 7 testes `lento` (≈ 9 min a 19/12/2026): os 2 da Fase 1 apagam e recriam a base de origem; os 4 da Fase 10 criam e apagam uma base temporária; o da P-10 só lê o DW principal. Com `-m ""`, os 970 testes |
| `python -m src.bootstrap.importar_origem --recriar` | apaga e reimporta a origem |
| `python -m src.bootstrap.criar_dw --recriar` | apaga os esquemas `raw`, `stg`, `dw`, `ml` e `ctl` do DW principal e recria a estrutura vazia (obriga a repetir o ETL, a análise e o provisionamento do Metabase) |
| `python -m src.main_microlotes --preparar --inicio AAAA-MM-DD --recriar` | apaga só a base de demonstração `visuelle_dw_demo` e prepara-a de novo |
| reposição a partir do instantâneo (`DROP DATABASE visuelle_dw_demo WITH (FORCE)` e `CREATE DATABASE … TEMPLATE visuelle_dw_demo_inst`, passo 11) | apaga a base de demonstração, fecha as ligações abertas a ela e recria-a a partir do instantâneo |
| `docker compose --env-file .env -f docker/docker-compose.yml down -v` | remove os contentores e os volumes de dados |
| `python -m src.utils.eliminar_titular … --executar` | apaga um titular das bases indicadas e regista-o na lista de supressão (ver «Proteção de dados»); recusa as bases principais, salvo com `--permitir-base-principal`, que não se usa no sistema académico |

**Cópias de segurança e teste de restauro** (RM8, parcial; [ADR-0024](docs/decisoes/ADR-0024-copias-de-seguranca.md)). Com a stack a correr:

```powershell
python -m src.utils.copias guardar --destino D:\copias_zaza                  # cria D:\copias_zaza\zaza_copia_<data UTC> com os dumps e o manifesto
python -m src.utils.copias verificar --origem D:\copias_zaza\zaza_copia_AAAAMMDDTHHMMSSZ   # restaura em bases temporárias, compara e apaga-as
python -m src.utils.copias guardar --destino D:\copias_zaza --base metabase_app   # só uma base (repetível): os passos pesados correm um de cada vez
```

- **O que se copia:** `visuelle_origem`, `visuelle_dw` e `metabase_app` (`pg_dump -Fc`, uma base de cada vez) e `reviews_amazon` (`mongodump --archive --gzip`), dentro dos contentores. Ficam de fora os instantâneos (`visuelle_dw_antes`, `visuelle_dw_demo` e `visuelle_dw_demo_inst`) e os papéis.
- **Destino:** é obrigatório e é recusado dentro do repositório, de outro repositório Git ou do OneDrive. Os dumps têm os identificadores pseudónimos dos clientes e, com a `METABASE_ENCRYPTION_KEY` vazia, a palavra-passe da ligação do Metabase ao DW. Uma pasta no mesmo disco não protege de uma avaria do disco: para isso, leve a pasta para outro suporte. Apague as cópias quando deixarem de ser precisas.
- **Verificação:** o `verificar` confere o SHA-256 de cada ficheiro antes de restaurar. Depois compara, por tabela, as linhas e a soma dos hashes das linhas (no MongoDB, o `countDocuments` e o `dbHash` de cada coleção) com a impressão tirada no momento da cópia, e apaga as bases temporárias (`*_teste_copias_*`). Sai com 0 se tudo conferir, 1 se houver diferenças e 2 se o pedido for recusado ou se um comando ou uma base falharem. O restauro de teste do DW ocupa por momentos cerca de 2,6 GB no disco do Docker.
- **Recuperar uma base perdida** é um passo manual, descrito no ADR-0024.

**Execuções presas.** Cada etapa regista-se em `ctl.execucao` e, se terminar com erro ou for interrompida (Ctrl+C),
marca-se como `falha` antes de sair (ETL-05). Só fica `em_curso` se não conseguir escrever no DW nesse momento (por
exemplo, o contentor parou a meio); o terminal mostra então um aviso, e o `verificar_fase4` e o `verificar_fase5`
contam essas linhas. Para as fechar, confirme que nenhuma etapa está a correr e use o pgAdmin ou o `psql` com o
utilizador `dw` (na base onde ficou presa: `visuelle_dw` ou `visuelle_dw_demo`):

```sql
-- 1. Ver quais são
SELECT execucao_id, processo, etapa, data_referencia, inicio
FROM ctl.execucao
WHERE estado = 'em_curso' AND inicio < now() - interval '2 hours'
ORDER BY inicio;

-- 2. Fechá-las como falha
UPDATE ctl.execucao
SET estado = 'falha', fim = now(), mensagem = 'fechada à mão: ficou em_curso'
WHERE estado = 'em_curso' AND inicio < now() - interval '2 hours';
```

**Proteção de dados: eliminação de um titular e papel só de leitura na origem** (RC8 e E51; testados só em bases
temporárias, em `tests/test_protecao_dados.py`):
- **Papel só de leitura na origem.** O ETL lê a origem com `ORIGEM_LEITURA_USER` (`etl_leitura` no `.env.example`), que só tem `SELECT` no esquema `origem`.
  - O `importar_origem` cria-o ou atualiza-o no fim de cada importação, porque os privilégios se perdem quando o esquema é recriado.
  - Numa origem já importada: `python -m src.bootstrap.configurar_leitura_origem` (idempotente).
  - Sem as variáveis `ORIGEM_LEITURA_*`, o ETL lê com `ORIGEM_USER` e avisa. Os verificadores continuam a usar o dono.
- **Eliminação de um titular.** Por omissão só simula: conta, por tabela, o que apagaria, sem alterar nada.

```powershell
python -m src.utils.eliminar_titular --cliente-id N --base NOME_DW --origem NOME_ORIGEM          # simulação
python -m src.utils.eliminar_titular --user-id X --base NOME_DW --mongo NOME_MONGO --executar    # apaga e regista
```

  - apaga o identificador da origem, da `raw`, da `stg` (que guarda o último incremento), de `dw.fact_compra`, da quarentena (Q03, Q05, Q08, Q11 a Q13) e do MongoDB; as bases vêm sempre da linha de comandos, nunca do `.env`. Recusa apagar numa base principal (só `--permitir-base-principal` o permite) e, antes de escrever, lê todas as bases indicadas: se alguma falhar, não altera nada;
  - regista o titular na lista de supressão (`SUPRESSAO_FICHEIRO`, dentro de `data/`, fora do Git), que o `importar_origem`, o `importar_reviews` e a extração do ETL aplicam: o titular não volta numa recarga a partir dos ficheiros originais;
  - não guarda o identificador em `ctl.execucao` e lista os agregados a recalcular, sem os recalcular;
  - não foi aplicado ao sistema académico: numa base principal mudaria os números publicados e as reconciliações dos testes. A base jurídica e os prazos de conservação são decisões da organização, por isso o RC8 continua parcial.

**Agendamento e aviso de falhas** (RO7, parcial: aviso passivo, sem notificação ativa; [ADR-0025](docs/decisoes/ADR-0025-operacao-agendamento-falhas-monitorizacao.md)):
- `python -m src.agendamento` mostra, sem registar nada, a tarefa que corre um micro-lote por semana na base de demonstração (segunda-feira às 06:00): `Register-ScheduledTask` no Windows (com a pasta de trabalho na raiz do projeto) ou a linha do cron no Linux (`--plataforma linux`). Só `--registar` a regista (ou substitui) e `--remover` a apaga, sempre na própria plataforma; repetir qualquer um dos dois não é erro. Recusa o DW principal, que já está no fim do período, e o instantâneo `visuelle_dw_demo_inst`, que serve para repor a demonstração.
- O aviso de falhas é passivo, em três sítios:
  - o código de saída do micro-lote (0 sucesso, 2 recusado, 1 erro): no Windows, no «Último resultado da execução» do Agendador; no cron, escrito em `zaza_microlotes.log`, na raiz, a seguir à saída do micro-lote;
  - o cartão «Aviso: execuções a rever» do dashboard 6 (`dw.vw_execucoes_falhadas`: falhas sem sucesso posterior da mesma etapa e execuções presas há mais de 2 h);
  - `python -m src.agendamento --verificar`, que sai com 3 quando há execuções a rever e com 1 quando o DW não responde.
- Não há e-mail (o projeto não tem servidor de correio). Com o DW ou o Docker parados nada chega à base: o aviso vem só dos códigos de saída. Se o DW voltar entretanto, `--verificar` diz «nada a rever», porque não vê uma execução que não chegou a escrever no DW; nesse caso, o que conta é o último resultado no Agendador ou o fim do registo do cron. Por omissão, a tarefa do Windows só corre com a sessão iniciada e com o Docker Desktop ativo.
- Antes da apresentação, confirme que a tarefa não está registada (`--remover`): uma tarefa esquecida avança a base de demonstração. Depois de 2020-02-24, cada micro-lote é recusado (código 2).

**Monitorização retrospetiva dos modelos** (RM7, parcial: sem previsões prospetivas; [ADR-0025](docs/decisoes/ADR-0025-operacao-agendamento-falhas-monitorizacao.md), regra do pré-registo P-08 em [`docs/ideias.md`](docs/ideias.md)): `dw.vw_monitorizacao_modelo` tem uma linha por janela de 4 origens consecutivas de cada tipo × modelo × horizonte do nível atributo, com o MAE do modelo e o do sazonal ingénuo nas mesmas linhas, a marca `deriva` (MAE do modelo ≥ MAE da referência), o período da janela e a data do alerta. O cartão «Monitorização» do dashboard 4 mostra a última janela de cada série e só escreve «deriva» quando o modelo batia a referência em 2019 com IC 95% > 0 (grupo A da P-08). Só lê `dw.fact_previsao`: não há previsões prospetivas, porque o nível atributo só guarda previsões com o alvo já observado.

## 🛠️ Stack tecnológica

| Componente | Tecnologia |
|---|---|
| Linguagem | Python 3.14 (suportado e testado; versões exatas em `requirements.lock`) |
| Bases de dados | PostgreSQL 16.15 (origem e Data Warehouse); MongoDB 8.0 (reviews da Amazon, Fase 9) |
| ETL | pandas, SQLAlchemy, psycopg2, pymongo |
| Modelos | scikit-learn, statsmodels |
| Visualização | Metabase v0.58 (Fase 7) |
| Infraestrutura | Docker Compose |
| Testes | pytest |

## 📚 Documentação

- [Proposta técnica](docs/proposta_tecnica.md)
- [Plano de implementação](docs/plano_implementacao.md)
- [Decisões de arquitetura (ADR)](docs/decisoes/README.md)
- [Registo histórico de decisões (D, C e I)](docs/decisoes.md)
- [Fase 0 — ambiente](docs/fase0_ambiente.md)
- [Fase 1 — base de origem](docs/fase1_origem.md)
- [Fase 2 — Data Warehouse: camadas, controlo e dimensões](docs/fase2_dw.md)
- [Fase 3 — Factos internos e carga incremental simulada](docs/fase3_factos.md)
- [Fase 4 — Integração do Google Trends](docs/fase4_google_trends.md)
- [Fase 5 — Indicadores de tendência e deteção precoce](docs/fase5_analise.md)
- [Fase 6 — Previsão por atributo e avaliação dos modelos](docs/fase6_previsao.md)
- [Fase 7 — Metabase e dashboards](docs/fase7_metabase.md)
- [Fase 9 — Reviews da Amazon em MongoDB](docs/fase9_reviews.md)
- [Fase 10 — Velocidade em micro-lotes (D-02)](docs/fase10_microlotes.md)
- [Relatório em Typst (fonte, anexos e ferramentas)](docs/relatorio/) e [ADR-0022](docs/decisoes/ADR-0022-relatorio-em-typst.md)
- [Enquadramento de big data: os 5 V, o que é real e o que é emulado](docs/enquadramento_5v.md)
- [Rastreabilidade: enunciado → sistema → evidência → relatório](docs/rastreabilidade.md)
- [Glossário: ZAZA, Nuna Lie, Visuelle 2.0 e termos do sistema](docs/glossario.md)
- [Registo de progresso](docs/registo_progresso.md)
- [Fontes de dados](data/sources/README.md)
- [Análise exploratória](notebooks/analise_exploratoria/README.md)
