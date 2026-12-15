// Anexo H — guia de instalação e execução, alinhado com a secção «Utilização» do README.md (TST-07, REL2-09, ETL-04).
#import "../zaza.typ": *

#inicio-anexo("H")
#attachment(caption: [Guia de instalação e execução], numbering: "A")[
#show raw.where(block: true): set text(size: 7pt)

Este guia reproduz a secção «Utilização» do `README.md` tal como está no repositório depois da auditoria final (10/12/2026) e do código do programa de excelência (14--15/12/2026). Os passos e os comandos são os mesmos; aqui acrescenta-se o porquê de cada passo. O README foi corrigido a 01/11/2026 (H.4) e atualizado depois com a fonte semiestruturada (Fase 9), os micro-lotes (Fase 10), os testes unitários e o _hook_ (D-08), as portas novas (D-07) e, a 14--15/12/2026, com os comandos de operação, que aqui se juntam no passo 12.

Os comandos usam só scripts, opções e serviços que existem no repositório. Os serviços são os quatro do `docker/docker-compose.yml`: `postgres_origem`, `postgres_dw`, `metabase` e `mongo_reviews`. As credenciais e os segredos aparecem só como marcadores (`<...>`): os valores reais ficam no `.env` de cada instalação, que não é versionado.

=== H.1 Pré-requisitos
<sec-h-1>
- Docker Desktop.
- Python 3.14: é a versão suportada e testada. As versões exatas das bibliotecas estão em `requirements.lock` (D-07, ADR-0015), que exige Python ≥ 3.12 por causa do numpy 2.5 e do scipy 1.18.
- A pasta com os CSV do Visuelle 2.0 (Skenderi et al., 2022) ao lado do repositório (`../visuelle2`) ou indicada em `DADOS_ORIGEM_DIR`. Se o zip oficial criar uma subpasta, aponta-se para ela. Os CSV originais nunca são alterados e não fazem parte do repositório.
- Para a Fase 9, os dois ficheiros do Amazon Reviews 2023 (Hou et al., 2024), `Amazon_Fashion.jsonl.gz` e `meta_Amazon_Fashion.jsonl.gz`, em `../amazon_reviews_2023` ou em `DADOS_REVIEWS_DIR`.
- Espaço em disco medido a 10/12/2026: origem 863 MB, DW 2,6 GB e MongoDB cerca de 1,1 GB. A demonstração dos micro-lotes pede mais 1,6 GB para a base e 1,6 GB para o instantâneo.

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
    [`ORIGEM_LEITURA_USER`, `ORIGEM_LEITURA_PASSWORD`], [papel PostgreSQL só de leitura com que o ETL lê a origem (E51); sem estas variáveis, o ETL lê com `ORIGEM_USER` e avisa], [`<utilizador>`, `<palavra-passe>`],
    [`DW_DB`, `DW_USER`, `DW_PASSWORD`, `DW_HOST`, `DW_PORT`], [#emph[data warehouse]], [`<nome>`, `<utilizador>`, `<palavra-passe>`, `<servidor>`, `<porta>` (por omissão, 15433)],
    [`METABASE_PORT`], [porta do Metabase], [`<porta>` (por omissão, 13000)],
    [`METABASE_LEITURA_USER`, `METABASE_LEITURA_PASSWORD`], [papel PostgreSQL só de leitura usado pelo Metabase], [`<utilizador>`, `<palavra-passe>`],
    [`METABASE_APP_DB`, `METABASE_APP_USER`, `METABASE_APP_PASSWORD`], [base de metadados do Metabase], [`<nome>`, `<utilizador>`, `<palavra-passe>`],
    [`METABASE_ADMIN_EMAIL`, `METABASE_ADMIN_PASSWORD`], [administrador do Metabase], [`<email>`, `<palavra-passe>`],
    [`METABASE_DEMO_PASSWORD`], [palavra-passe das contas de demonstração por perfil, `<perfil>@zaza.local` (D-12)], [`<palavra-passe>`],
    [`METABASE_ENCRYPTION_KEY`], [chave que cifra, na base de metadados, as credenciais da ligação ao DW (MB-16); vazia = sem cifra], [vazia em local; fora dele, `<chave>` com 16 ou mais carateres, definida antes do 1.º arranque e nunca mudada depois],
    [`DADOS_ORIGEM_DIR`], [pasta dos CSV do Visuelle 2.0], [`../visuelle2` (relativo à raiz do projeto, ou absoluto)],
    [`MONGO_HOST`, `MONGO_PORT`, `MONGO_DB`], [MongoDB das reviews (Fase 9, ADR-0019)], [`<servidor>`, `<porta>` (por omissão, 17017), `<nome>`],
    [`MONGO_ROOT_*`, `MONGO_ESCRITA_*`, `MONGO_LEITURA_*` (`USER` e `PASSWORD`)], [administrador criado no 1.º arranque; carregador (escreve); ETL e verificador (só leitura)], [`<utilizador>`, `<palavra-passe>`],
    [`DADOS_REVIEWS_DIR`], [pasta dos dois ficheiros do Amazon Reviews 2023], [`../amazon_reviews_2023`],
    [`SUPRESSAO_FICHEIRO`], [opcional: lista de supressão dos titulares eliminados (RC8), que a importação e a extração aplicam], [por omissão, `data/privado/supressao_titulares.csv`, fora do Git],
  )]

] <tab-h-1>
#strong[Portas.] As portas por omissão (origem 15434, DW 15433, Metabase 13000 e MongoDB 17017) ficam fora das dos laboratórios da UC (5432 e 5433) e da gama dinâmica do Windows (49152--65535), onde o Hyper-V reserva blocos de portas. Assim, a stack do projeto corre ao lado dos contentores das aulas sem conflitos. Para confirmar que estão livres:

```powershell
Get-NetTCPConnection -State Listen -LocalPort 15434,15433,13000,17017
netsh int ipv4 show excludedportrange protocol=tcp
```

#strong[Contentores.] Chamam-se `visuelle-<serviço>-1` (os nomes do Compose, sem nomes fixos), por isso uma 2.ª instância corre com outro nome de projeto e outras portas, num 2.º ficheiro `.env`, com o comando seguinte:

```
docker compose -p <nome> --env-file <ficheiro> -f docker/docker-compose.yml `
  up -d postgres_origem postgres_dw
```

#strong[Segurança.] As palavras-passe predefinidas de `.env.example` servem só para desenvolvimento local, com as portas ligadas a `127.0.0.1`. Não são adequadas a produção e têm de ser substituídas antes de qualquer disponibilização a terceiros (#ref(<cap-9>)).

=== H.3 Sequência de execução
<sec-h-3>
Comandos para Windows (PowerShell), na raiz do projeto. As alternativas para Linux e macOS estão nos comentários.

==== 1. Ambiente Python e configuração
```powershell
copy .env.example .env                       # Linux/macOS: cp .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1                 # Linux/macOS: source .venv/bin/activate
# versões exatas do ambiente validado (o requirements.txt serve só para atualizar)
python -m pip install -r requirements.lock
```

==== 2. Arranque só das duas bases PostgreSQL
O Metabase #strong[não] arranca ainda: a sua base de metadados só é criada no passo 9.

```powershell
docker compose --env-file .env -f docker/docker-compose.yml `
  up -d postgres_origem postgres_dw
docker compose --env-file .env -f docker/docker-compose.yml ps   # ambos "healthy"
```

As duas bases usam a imagem `postgres:16.15`, com a versão exata desde 14/12/2026. Se a imagem não estiver na máquina, o `up -d` vai buscá-la à rede; o digest validado está em comentário no `docker-compose.yml`, para comparar.

==== 3. Verificações iniciais
```powershell
python -m src.config                         # configuração e CSV encontrados
python -m src.utils.integridade verificar    # CSV intactos (SHA-256 do manifesto)
python -m src.utils.bd                       # ligação às duas bases
```

==== 4. Base de origem (Fase 1)
```powershell
python -m src.bootstrap.importar_origem      # cria e povoa visuelle_origem
```

A opção `--recriar` apaga e reimporta a origem (H.5). No fim de cada importação, o `importar_origem` cria ou atualiza o papel só de leitura `ORIGEM_LEITURA_USER`, com que o ETL lê a origem (E51), porque os privilégios se perdem quando o esquema é recriado. Numa origem já importada, `python -m src.bootstrap.configurar_leitura_origem` faz o mesmo e pode repetir-se.

==== 5. Data warehouse e dimensões (Fase 2)
```powershell
# estrutura completa: aplica database/dw/01–18 (recusa se o DW já existir)
python -m src.bootstrap.criar_dw
python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24
```

Num DW criado numa versão anterior, `criar_dw --atualizar` aplica só os ficheiros SQL em falta, sem apagar dados. Recusa (código 2) se um ficheiro já aplicado mudou, porque não o volta a executar (ETL-09): a mudança vai para um script novo, e o histórico do DW fica reprodutível. Se só mudaram comentários ou formatação, `--atualizar --aceitar-alterados` regista o SHA-256 atual.

==== 6. Factos internos (Fase 3)
```powershell
# só num DW anterior à Fase 3; numa instalação nova não há nada a aplicar
python -m src.bootstrap.criar_dw --atualizar
python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24
# cargas seguintes
python -m src.main_etl --etapa factos_internos --modo incremental `
  --data-referencia AAAA-MM-DD
```

==== 7. Google Trends (Fase 4)
```powershell
python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24
```

==== 8. Análise: indicadores, deteção precoce, previsão e avaliação (Fases 5 e 6)
`--etapa todas` já inclui a previsão por atributo e a avaliação; a etapa `previsao` só se corre sozinha para repetir apenas a previsão. A experiência de robustez é isolada: escreve só os seus resultados em `ml` (as variantes `retroativo_2018` e `referencia_2019` e as tabelas `ml.robustez_*`) e não mexe nos alertas nem nos dashboards.

```powershell
python -m src.main_analise --etapa todas --data-referencia 2020-02-24
python -m src.utils.verificar_fase5          # verificação só de leitura
# só de leitura + comparação com o sazonal ingénuo
python -m src.utils.verificar_fase6
# 5 modelos guardados do corte operacional (RM9): lista e confere o SHA-256
python -m src.analise.artefactos
# cortes de 2018, IC e leituras pré-registadas
python -m src.analise.experiencia_robustez --data-referencia 2020-02-24
```

==== 9. Metabase e dashboards (Fase 7)
Primeiro prepara-se o servidor do DW: o papel só de leitura e a base `metabase_app`. Só depois se arranca o Metabase, porque a base de metadados tem de existir antes do 1.º arranque.

```powershell
# utilizador só de leitura + base de metadados (ANTES do 1.º arranque)
python -m src.bootstrap.configurar_metabase
docker compose --env-file .env -f docker/docker-compose.yml up -d metabase
# ligação, 7 dashboards e contas por perfil (idempotente); http://localhost:13000
python -m src.metabase.provisionar
python -m src.utils.verificar_fase7          # verificação só de leitura
```

O administrador é o `METABASE_ADMIN_EMAIL` do `.env`; as contas de demonstração são `<perfil>@zaza.local`, com a palavra-passe `METABASE_DEMO_PASSWORD`.

==== 10. Reviews da Amazon em MongoDB (Fase 9, ADR-0019)
A fonte semiestruturada entra pelo MongoDB, que guarda os documentos JSON tal como chegam (esquema na leitura), só na janela do Visuelle 2.0; o ETL lê-o com o utilizador só de leitura.

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d mongo_reviews
# utilizadores (carga e só leitura), coleções e índices (idempotente)
python -m src.bootstrap.configurar_mongo
# verifica o manifesto e carrega a janela do Visuelle (idempotente)
python -m src.bootstrap.importar_reviews
# só num DW anterior à Fase 9 (aplica 12_reviews.sql e seguintes)
python -m src.bootstrap.criar_dw --atualizar
python -m src.main_etl --etapa reviews --modo inicial --data-referencia 2020-02-24
# verificação só de leitura (relê os ficheiros originais, cerca de 2 min)
python -m src.utils.verificar_fase9
# + amostra local (fora do Git) para validação; depois: --precisao
python -m src.utils.verificar_fase9 --amostra 100
# valor preditivo das reviews (experiência isolada)
python -m src.analise.experiencia_reviews --data-referencia 2020-02-24
```

==== 11. Velocidade em micro-lotes (Fase 10, D-02)
Os micro-lotes correm numa base de demonstração própria, `visuelle_dw_demo`: o DW principal não é tocado, e a demonstração pode repetir-se sem estragar os resultados do relatório.

```powershell
# cria visuelle_dw_demo, carga inicial e análise (cerca de 9 min)
python -m src.main_microlotes --preparar --inicio 2019-10-07
# ligação à base de demonstração e dashboard dos micro-lotes (cerca de 2 min)
python -m src.metabase.provisionar --demo
# um micro-lote: ETL incremental + tendências (cerca de 1 min)
python -m src.main_microlotes --semanas 1
# + deteção precoce (cerca de 4 min)
python -m src.main_microlotes --semanas 1 --analise tendencias,deteccao
# watermarks e últimas execuções da base de demonstração
python -m src.main_microlotes --estado
```

Para repetir a demonstração sem a preparar de novo, guarda-se um instantâneo da base antes do `provisionar --demo` (o PostgreSQL só copia uma base sem ligações abertas) e repõe-se a partir dele (9 s):

```powershell
# instantâneo
docker exec visuelle-postgres_dw-1 psql -U dw -d postgres `
  -c "CREATE DATABASE visuelle_dw_demo_inst TEMPLATE visuelle_dw_demo STRATEGY FILE_COPY;"
# reposição (fecha as ligações abertas à base de demonstração)
docker exec visuelle-postgres_dw-1 psql -U dw -d postgres `
  -c "DROP DATABASE visuelle_dw_demo WITH (FORCE);" `
  -c "CREATE DATABASE visuelle_dw_demo TEMPLATE visuelle_dw_demo_inst STRATEGY FILE_COPY;"
```

O acento grave (#raw("`")) no fim da linha continua o comando na linha seguinte em PowerShell; em Linux e macOS usa-se `\`.

==== 12. Operação: agendamento, cópias de segurança, reprocessamento e eliminação de um titular
#strong[Agendamento e aviso de falhas] (RO7, parcial; ADR-0025). A tarefa semanal corre um micro-lote na base de demonstração, à segunda-feira às 06:00. O comando recusa o DW principal, que já está no fim do período, e o instantâneo `visuelle_dw_demo_inst`, que serve para repor a demonstração.

```powershell
# mostra a tarefa do Agendador do Windows, sem a registar (--plataforma linux: a linha do cron)
python -m src.agendamento
# regista ou substitui a tarefa; --remover apaga-a (repetir qualquer dos dois não é erro)
python -m src.agendamento --registar
# aviso de falhas: 0 = nada a rever, 3 = execuções a rever, 1 = DW inacessível
python -m src.agendamento --verificar
```

O aviso é passivo: além do `--verificar`, fica no código de saída do micro-lote (no Agendador ou no registo do cron) e no cartão «Aviso: execuções a rever» do dashboard 6. Não há e-mail. Antes da apresentação, corre-se `--remover`, porque uma tarefa esquecida avança a base de demonstração.

#strong[Cópias de segurança e teste de restauro] (RM8, parcial; ADR-0024). Correm com a stack ligada. O destino é obrigatório e é recusado dentro do repositório, de outro repositório Git ou do OneDrive, porque os ficheiros têm os identificadores pseudónimos dos clientes.

```powershell
# cópias lógicas da origem, do DW, do metabase_app e do MongoDB, com manifesto SHA-256
python -m src.utils.copias guardar --destino <pasta>
# só uma base (repetível): os passos pesados correm um de cada vez
python -m src.utils.copias guardar --destino <pasta> --base metabase_app
# restaura em bases temporárias, compara com a impressão do manifesto e apaga-as
python -m src.utils.copias verificar --origem <pasta>\zaza_copia_AAAAMMDDTHHMMSSZ
```

O `verificar` sai com 0 se tudo conferir, com 1 se houver diferenças e com 2 se o pedido for recusado ou se um comando ou uma base falharem. O restauro de teste do DW ocupa por momentos cerca de 2,6 GB no disco do Docker. As cópias ficam no mesmo disco, salvo se a pasta for levada para outro suporte, e a 15/12/2026 os tamanhos e os tempos sobre as bases principais ainda não tinham sido medidos. A recuperação de uma base perdida é manual e está descrita no ADR-0024.

#strong[Reprocessamento a partir da `raw`] (E50). Reconstrói os factos numa base temporária só a partir da `raw` do DW, com o código de carga do ETL, e compara-os com os do DW por chaves naturais, nos dois sentidos. O DW só é lido, e o comando não abre a origem nem o MongoDB.

```powershell
# os cinco factos; por facto, «iguais N | diferentes M»
python -m src.utils.verificar_reprocessamento
# só a 1.ª extração das reviews, com a regra da P-07 (cerca de 5 min)
python -m src.utils.verificar_reprocessamento `
  --fontes fact_opiniao_atributo --reviews-primeira-extracao
```

Com diferenças, o comando termina com o código 1, e as diferenças reportam-se sem ajustar nada (ADR-0009). A comparação dos cinco factos cria uma base temporária grande e carrega todos os talões em memória; a 15/12/2026, com os dados reais, só tinha corrido a das reviews.

#strong[Eliminação de um titular] (RC8, parcial). Por omissão, o comando só simula: conta, por tabela, o que apagaria, sem alterar nada. Com `--executar`, apaga o titular das bases indicadas e regista-o na lista de supressão (H.5).

```powershell
# simulação (as bases vêm sempre da linha de comandos, nunca do .env)
python -m src.utils.eliminar_titular --cliente-id N --base NOME_DW --origem NOME_ORIGEM
```

==== 13. Testes, CI e _hook_ (D-08, ADR-0016)
Por omissão, o `pytest.ini` deixa de fora os testes `lento` e `completo`; um `-m` na linha de comandos substitui esse filtro. As contagens e os resultados estão no #ref(<anexo-e>).

```powershell
# bateria unitária: funções puras, dados sintéticos, sem bases (a da CI)
python -m pytest -m unitario
# bateria de aceitação (precisa das bases; não escreve na origem)
python -m pytest
# uma vez por clone: ativa o hook de pré-commit
git config core.hooksPath .githooks
```

- A CI (`.github/workflows/ci.yml`) corre, em cada PR e em cada _push_ para o `main`, o `ruff`, a validação do `docker-compose.yml` e a bateria unitária, sem bases nem `.env`.
- O _hook_ recusa ficheiros com mais de 5 MB, caminhos de dados e ficheiros `.env` (exceto o `.env.example`). Corre a bateria unitária quando o commit tem código, SQL, dependências ou configuração dos testes. Só atua nos clones onde foi ativado, por isso a barreira comum a todos é a CI.

Os testes rápidos #strong[não escrevem na base de origem]. Também #strong[não são estritamente só de leitura] sobre o DW principal. Os 5 testes de idempotência (Fases 3 a 6 e 9) repetem as cargas e a análise no DW principal, à mesma data de referência. Confirmam que os dados de negócio não mudam, mas deixam registos técnicos: novas linhas em `ctl.execucao`, por exemplo (#ref(<cap-6>)).

==== 14. Parar os serviços
```powershell
docker compose --env-file .env -f docker/docker-compose.yml stop
```

`stop` para os contentores e mantém os volumes de dados.

=== H.4 Correções em relação à versão anterior do README
<sec-h-4>
Registo das correções de 01/11/2026 à secção «Utilização» (alteração só documental: nenhum script, opção ou serviço mudou), com o estado atual de cada ponto.

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Ponto], [README até 31/10/2026], [README atual e este guia], [Razão],),
    table.hline(),
    [Arranque], [`up -d` sem serviços no passo 2, o que arranca também o Metabase], [`up -d postgres_origem postgres_dw` no passo 2; `up -d metabase` só depois de `configurar_metabase`], [o `docker-compose.yml` diz que a base `metabase_app` tem de existir antes do 1.º arranque do Metabase. `configurar_metabase.py` recusa correr se algum dos objetos do `dw` autorizados ainda não existir (hoje 15) e no fim indica como passo seguinte `docker compose … up -d metabase`],
    [Ativação em PowerShell], [`.venv\Scripts\activate`], [`.\.venv\Scripts\Activate.ps1`], [forma explícita para PowerShell],
    [Previsão], [`--etapa previsao` como passo próprio], [omitido da sequência], [já incluída em `--etapa todas`],
    [Testes], [`python -m pytest` listado ao lado dos outros], [`python -m pytest` é a bateria de aceitação; os outros comandos em H.5], [em 31/10/2026, `python -m pytest` incluía os testes `lento`, que recriam a origem. Desde 10/12/2026, o `pytest.ini` deixa-os de fora por omissão (TST-12)],
    [Parar], [`down` (e `down -v`)], [`stop`], [`stop` não remove contentores nem volumes],
    [Verificação da Fase 4], [não listada], [continua não listada], [o módulo `src.utils.verificar_fase4` existe e foi usado na validação (Anexos #ref(<anexo-e>, supplement: none) e #ref(<anexo-f>, supplement: none)), mas não faz parte da sequência do README],
  )]

=== H.5 Comandos longos ou destrutivos (não usar nas bases principais)
<sec-h-5>
#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Comando], [Efeito], [Quando usar],),
    table.hline(),
    [`python -m pytest -m completo`], [carrega todo o histórico em bases temporárias (17 a 22 min)], [validação completa, com tempo disponível],
    [`python -m pytest -m lento` e `python -m pytest -m ""` (todos)], [os 2 testes `lento` da Fase 1 #strong[apagam e recriam a base de origem]\; os 4 da Fase 10 criam e apagam uma base temporária (cerca de 9 min)], [num ambiente descartável ou com a origem reproduzível a partir dos CSV],
    [`python -m src.bootstrap.importar_origem --recriar`], [apaga e reimporta a origem], [só quando se quer refazer a origem de propósito],
    [`python -m src.main_microlotes --preparar --inicio AAAA-MM-DD --recriar`], [apaga só a base de demonstração `visuelle_dw_demo` e prepara-a de novo], [para mudar o início da demonstração],
    [reposição a partir do instantâneo (`DROP DATABASE visuelle_dw_demo WITH (FORCE)` e `CREATE DATABASE … TEMPLATE visuelle_dw_demo_inst`, passo 11)], [apaga a base de demonstração, fecha as ligações abertas a ela e recria-a a partir do instantâneo], [antes de repetir a demonstração],
    [`docker compose … down -v`], [remove os contentores #strong[e os volumes de dados]], [nunca sobre uma instalação que se queira manter],
    [`python -m src.utils.eliminar_titular … --executar`], [apaga um titular das bases indicadas (origem, `raw`, `stg`, `dw.fact_compra`, quarentena e MongoDB) e regista-o na lista de supressão; recusa as bases principais, salvo com `--permitir-base-principal`], [só em bases temporárias; a opção `--permitir-base-principal` não se usa no sistema académico (RC8)],
    [`python -m src.agendamento --registar`], [regista uma tarefa que avança a base de demonstração uma semana por semana], [só para mostrar o agendamento; `--remover` antes da apresentação],
  )]

#strong[Carga inicial interrompida.] Repete-se `--modo inicial` à mesma data de referência: a carga retoma as fontes em falta (I75).

#strong[Execuções presas.] Cada etapa regista-se em `ctl.execucao` e, se terminar com erro ou for interrompida (Ctrl+C), marca-se como `falha` antes de sair (ETL-05). Só fica `em_curso` se não conseguir escrever no DW nesse momento (por exemplo, se o contentor parou a meio); o terminal mostra então um aviso, e o `verificar_fase4` e o `verificar_fase5` contam essas linhas. O README tem as duas consultas SQL para as encontrar e fechar como `falha`, depois de confirmar que nenhuma etapa está a correr.

=== H.6 Tempos medidos
<sec-h-6>
#figure(kind: table, caption: [Tempos registados])[

#nota[Registos datados: dependem da máquina e da carga do momento.]

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Passo], [Tempo], [Ambiente e data],),
    table.hline(),
    [Importação da origem], [48 s; 214 s], [desenvolvimento (validação de ponta a ponta); auditoria de 07--08/11/2026],
    [Carga inicial dos factos internos], [cerca de 1 min 40 s (Fase 3); 1 min 52 s (validação de ponta a ponta)], [desenvolvimento],
    [Sequência do README de então (Fases 0 a 7)], [cerca de 24,5 min], [auditoria de 07--08/11/2026, num clone limpo],
    [Carga inicial das reviews (etapa `reviews`)], [317 s], [computador do grupo, 10/12/2026],
    [Análise completa (`--etapa todas`)], [4 min 28 s; 470 s (tendências 34 s, deteção 168 s, sensibilidade 133 s, previsão 131 s)], [desenvolvimento (validação de ponta a ponta); computador do grupo, 10/12/2026],
    [Experiência de robustez (2~000 réplicas)], [173 s], [computador do grupo, 10/12/2026],
    [`provisionar` (7 dashboards, 47 cartões)], [459 s], [computador do grupo, 10/12/2026],
    [Preparação da base de demonstração], [cerca de 9 min], [computador do grupo, 10/12/2026],
    [Um micro-lote com deteção precoce], [232 s por semana], [computador do grupo, 10/12/2026],
    [Bateria de aceitação (`python -m pytest`)], [20 min 38 s (201 testes); 48 min 08 s (390 testes); 30 min 19 s (434 testes)], [computador do grupo, 31/10/2026, 10/12/2026 e 11/12/2026],
    [Testes `completo`], [entre 6 min 30 s e 9 min 27 s; 21 min 49 s; 16 min 45 s], [desenvolvimento; computador do grupo, 10/12/2026 e 11/12/2026],
    [Testes `lento` (6)], [7 min 59 s; 6 min 04 s], [computador do grupo, 10/12/2026 e 11/12/2026],
  )]

] <tab-h-2>
] <anexo-h>
