// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/anexos/H_guia_instalacao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#inicio-anexo("H")
#attachment(caption: [Guia de instalação e execução], numbering: "A")[

Este guia reproduz a secção \"Utilização\" do `README.md`, atualizada a 01/11/2026 (alteração só documental) e a 10/11/2026 (portas, nomes dos contentores e `requirements.lock`, decisão D-07). A versão anterior do README tinha três problemas, corrigidos aqui e no README: a ordem de arranque do Metabase, a ativação do ambiente virtual em PowerShell e a separação entre testes rápidos e destrutivos (H.4).

Todos os comandos usam scripts, opções e serviços que existem no repositório: os serviços são os do `docker/docker-compose.yml` (`postgres_origem`, `postgres_dw`, `metabase`). As credenciais e os segredos aparecem só como marcadores (`<...>`). Os valores reais ficam no `.env` de cada instalação, que não é versionado.

=== H.1 Pré-requisitos
<sec-h-1>
- Docker Desktop.
- Python 3.14: é a versão suportada e testada. As versões exatas das bibliotecas estão em `requirements.lock` (decisão D-07, ADR-0015). O `requirements.lock` exige Python ≥ 3.12 (numpy 2.5 e scipy 1.18); só o 3.14 foi testado.
- A pasta com os CSV do Visuelle 2.0 ao lado do repositório (`../visuelle2`), ou indicada em `DADOS_ORIGEM_DIR`. Os CSV originais nunca são alterados (D5) e não fazem parte do repositório.

=== H.2 Configuração
<sec-h-2>
O ficheiro `.env` é criado a partir de `.env.example` e lido pelo Docker Compose e pelo Python (I1). As variáveis de ambiente do sistema sobrepõem-se ao `.env`.

#figure(kind: table, caption: [Variáveis de configuração])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Variável], [Função], [Valor],),
    table.hline(),
    [`ORIGEM_DB`, `ORIGEM_USER`, `ORIGEM_PASSWORD`, `ORIGEM_HOST`, `ORIGEM_PORT`], [base de origem], [`<nome>`, `<utilizador>`, `<palavra-passe>`, `<servidor>`, `<porta>` (por omissão, 15434)],
    [`DW_DB`, `DW_USER`, `DW_PASSWORD`, `DW_HOST`, `DW_PORT`], [#emph[data warehouse]], [`<nome>`, `<utilizador>`, `<palavra-passe>`, `<servidor>`, `<porta>` (por omissão, 15433)],
    [`METABASE_PORT`], [porta do Metabase], [`<porta>` (por omissão, 13000)],
    [`MONGO_PORT` (e as outras `MONGO_*`)], [MongoDB das reviews (Fase 9)], [`<porta>` (por omissão, 17017)],
    [`METABASE_LEITURA_USER`, `METABASE_LEITURA_PASSWORD`], [papel PostgreSQL só de leitura usado pelo Metabase], [`<utilizador>`, `<palavra-passe>`],
    [`METABASE_APP_DB`, `METABASE_APP_USER`, `METABASE_APP_PASSWORD`], [base de metadados do Metabase], [`<nome>`, `<utilizador>`, `<palavra-passe>`],
    [`METABASE_ADMIN_EMAIL`, `METABASE_ADMIN_PASSWORD`], [administrador do Metabase], [`<email>`, `<palavra-passe>`],
    [`DADOS_ORIGEM_DIR`], [pasta dos CSV do Visuelle 2.0], [`<caminho>`],
  )]

] <tab-h-1>
#strong[Portas.] As portas por omissão ficam fora das dos laboratórios da UC (5432 e 5433) e da gama dinâmica do Windows (49152--65535), onde o Hyper-V reserva blocos de portas. Os contentores chamam-se `visuelle-<serviço>-1`. Uma 2.ª instância corre com outro nome de projeto (`docker compose -p <nome>`) e outras portas.

#strong[Segurança.] As palavras-passe predefinidas de `.env.example` servem só para desenvolvimento local, com as portas ligadas a `127.0.0.1`. Não são adequadas a produção e têm de ser substituídas antes de qualquer disponibilização a terceiros (#ref(<cap-9>)).

=== H.3 Sequência de execução
<sec-h-3>
Comandos para Windows (PowerShell), na raiz do projeto. As alternativas para Linux e macOS estão nos comentários.

==== 1. Ambiente Python e configuração
```powershell
copy .env.example .env                       # Linux/macOS: cp .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1                 # Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.lock   # versões exatas do ambiente validado (requirements.txt só para atualizar)
```

==== 2. Arranque só das duas bases PostgreSQL
O Metabase #strong[não] arranca ainda: a sua base de metadados só é criada no passo 8.

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw
docker compose --env-file .env -f docker/docker-compose.yml ps    # ambos "healthy"
```

==== 3. Verificações iniciais
```powershell
python -m src.config                         # configuração e CSV encontrados
python -m src.utils.integridade verificar    # CSV originais intactos
python -m src.utils.bd                       # ligação às duas bases
```

==== 4. Base de origem (Fase 1)
```powershell
python -m src.bootstrap.importar_origem      # cria e povoa visuelle_origem (~1 min)
```

A opção `--recriar` reimporta a origem e apaga os dados existentes (ver H.5).

==== 5. Data warehouse e dimensões (Fase 2)
```powershell
python -m src.bootstrap.criar_dw             # esquemas raw/stg/dw/ml/ctl, controlo e dimensões
python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24
```

==== 6. Factos internos e Google Trends (Fases 3 e 4)
```powershell
python -m src.bootstrap.criar_dw --atualizar # aplica ficheiros SQL novos a um DW existente (não apaga dados)
python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24
python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24
```

Cargas seguintes, por data de referência:

```powershell
python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia AAAA-MM-DD
```

==== 7. Análise: indicadores, deteção precoce e previsão (Fases 5 e 6)
`--etapa todas` já inclui a previsão por atributo e a avaliação. A etapa `previsao` #strong[não] precisa de ser executada outra vez.

```powershell
python -m src.main_analise --etapa todas --data-referencia 2020-02-24
python -m src.utils.verificar_fase5          # verificação só de leitura
python -m src.utils.verificar_fase6          # verificação só de leitura + comparação com o sazonal ingénuo
```

O README indica, em comentário, `python -m src.main_analise --etapa previsao --data-referencia 2020-02-24`. Esse comando só serve para repetir #strong[apenas] a previsão; não faz parte da sequência de instalação.

==== 8. Metabase e dashboards (Fase 7)
Primeiro prepara-se o servidor do DW: o papel só de leitura e a base `metabase_app`. Só depois se arranca o Metabase.

```powershell
python -m src.bootstrap.configurar_metabase  # utilizador só de leitura + base de metadados (antes do 1.º arranque)
docker compose --env-file .env -f docker/docker-compose.yml up -d metabase
python -m src.metabase.provisionar           # cria/atualiza a ligação, os 7 dashboards e as contas por perfil (idempotente); http://localhost:13000
python -m src.utils.verificar_fase7          # verificação só de leitura
```

==== 9. Testes de verificação normal (não destrutivos)
```powershell
python -m pytest -m "not lento and not completo"   # bateria rápida (201 testes)
```

Os testes rápidos #strong[não são destrutivos para a origem]: nenhum escreve em `visuelle_origem`, e os que carregam dados usam bases temporárias. Também #strong[não são estritamente só de leitura] sobre o DW principal. Os 4 testes de idempotência (Fases 3, 4, 5 e 6) repetem as cargas e a análise no DW principal, à mesma data de referência. Confirmam que os dados de negócio não mudam, mas criam registos técnicos: novas linhas em `ctl.execucao` e atualização de `dim_produto.atualizado_em`, por exemplo (#ref(<cap-6>), 6.7).

==== 10. Parar os serviços
```powershell
docker compose --env-file .env -f docker/docker-compose.yml stop
```

`stop` para os contentores e mantém os volumes de dados.

=== H.4 Correções em relação à versão anterior do README
<sec-h-4>
#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Ponto], [README anterior], [README atual e este guia], [Razão],),
    table.hline(),
    [Arranque], [`up -d` sem serviços no passo 2, o que arranca também o Metabase], [`up -d postgres_origem postgres_dw` no passo 2; `up -d metabase` só depois de `configurar_metabase`], [o `docker-compose.yml` diz que a base `metabase_app` tem de existir antes do 1.º arranque do Metabase. `configurar_metabase.py` recusa correr se algum dos 14 objetos do `dw` ainda não existir, e no fim indica como passo seguinte `docker compose … up -d metabase`],
    [Ativação em PowerShell], [`.venv\Scripts\activate`], [`.\.venv\Scripts\Activate.ps1`], [forma explícita para PowerShell],
    [Previsão], [`--etapa previsao` como passo próprio], [omitido da sequência], [já incluída em `--etapa todas`],
    [Testes], [`python -m pytest` listado ao lado dos outros], [só a bateria rápida como verificação normal; os outros comandos em H.5], [`python -m pytest` inclui os 2 testes `lento`, que recriam a origem],
    [Parar], [`down` (e `down -v`)], [`stop`], [`stop` não remove contentores nem volumes],
    [Verificação da Fase 4], [não listada], [continua não listada], [o módulo `src.utils.verificar_fase4` existe e foi usado na validação (Anexos #ref(<anexo-e>, supplement: none) e #ref(<anexo-f>, supplement: none)), mas não faz parte da sequência do README],
  )]

#strong[Aplicação.] Estas correções foram aplicadas à secção \"Utilização\" do `README.md` a 01/11/2026. É uma alteração só documental: nenhum script, opção ou serviço foi alterado.

=== H.5 Comandos longos ou destrutivos (não usar nas bases principais)
<sec-h-5>
#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Comando], [Efeito], [Quando usar],),
    table.hline(),
    [`python -m pytest -m completo`], [carrega todo o histórico em bases temporárias (vários minutos)], [validação completa, num ambiente com tempo disponível],
    [`python -m pytest -m lento` e `python -m pytest` (todos)], [os 2 testes `lento` #strong[apagam e recriam a base de origem] do ambiente em que correm], [só num ambiente descartável; não foram executados no computador do grupo],
    [`python -m src.bootstrap.importar_origem --recriar`], [reimporta a origem e apaga os dados existentes], [só quando se quer refazer a origem de propósito],
    [`docker compose … down -v`], [remove os contentores #strong[e os volumes de dados]], [nunca sobre uma instalação que se queira manter],
  )]

#strong[Carga inicial interrompida.] Repete-se `--modo inicial` à mesma data de referência: a carga retoma as fontes em falta (I75).

=== H.6 Tempos medidos
<sec-h-6>
#figure(kind: table, caption: [Tempos registados])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Passo], [Tempo], [Ambiente],),
    table.hline(),
    [Importação da origem], [48 s (o README indica \~1 min)], [desenvolvimento (validação de ponta a ponta)],
    [Carga inicial dos factos internos], [cerca de 1 min 40 s (Fase 3); 1 min 52 s (validação de ponta a ponta)], [desenvolvimento],
    [Análise completa (`--etapa todas`)], [4 min 28 s], [desenvolvimento (validação de ponta a ponta)],
    [Bateria rápida de testes], [20 min 38 s], [computador do grupo],
    [Testes `completo`], [entre 6 min 30 s e 9 min 27 s], [desenvolvimento],
  )]

] <tab-h-2>
] <anexo-h>
