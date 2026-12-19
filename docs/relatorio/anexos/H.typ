// Anexo H — guia de instalação e execução, alinhado com a secção «Utilização» do README.md (TST-07, REL2-09, ETL-04).
#import "../zaza.typ": *

#inicio-anexo("H")
#attachment(caption: [Guia de instalação e execução], numbering: "A")[
#show raw.where(block: true): set text(size: 7pt)
// Código em linha: o hífen que abre uma opção («-m», «--registar») não fica sozinho no fim da linha.
#show raw.where(block: false): it => { show regex("(^|\s)--?\w"): m => m.text.replace("-", "-\u{2060}"); it }

Este guia reproduz a secção «Utilização» do `README.md` tal como está no repositório depois da auditoria final (10/12/2026) e do código do programa de excelência (14--15/12/2026). Os passos e os comandos são os mesmos; aqui acrescenta-se o porquê de cada passo. O README foi corrigido a 01/11/2026 (H.4) e atualizado depois com a fonte semiestruturada (Fase 9), os micro-lotes (Fase 10), os testes unitários e o _hook_ (D-08), as portas novas (D-07) e, a 14--15/12/2026, com os comandos de operação, que aqui se juntam no passo 12. A H.6 junta os tempos registados; a H.7 tem o pormenor da medição de desempenho das consultas e de tamanho por camada (P-20, 15/12/2026), e a H.8 o da medição de escala (P-19, 18/12/2026).

Os comandos usam só scripts, opções e serviços que existem no repositório. Os serviços são os quatro do `docker/docker-compose.yml`: `postgres_origem`, `postgres_dw`, `metabase` e `mongo_reviews`. As credenciais e os segredos aparecem só como marcadores (`<...>`): os valores reais ficam no `.env` de cada instalação, que não é versionado.

=== H.1 Pré-requisitos
<sec-h-1>
- Docker Desktop.
- Python 3.14: é a versão suportada e testada. As versões exatas das bibliotecas estão em `requirements.lock` (D-07, ADR-0015), que exige Python ≥ 3.12 por causa do numpy 2.5 e do scipy 1.18.
- A pasta com os CSV do Visuelle 2.0 (Skenderi et al., 2022) ao lado do repositório (`../visuelle2`) ou indicada em `DADOS_ORIGEM_DIR`. Se o zip oficial criar uma subpasta, aponta-se para ela. Os CSV originais nunca são alterados e não fazem parte do repositório.
- Para a Fase 9, os dois ficheiros do Amazon Reviews 2023 (Hou et al., 2024), `Amazon_Fashion.jsonl.gz` e `meta_Amazon_Fashion.jsonl.gz`, em `../amazon_reviews_2023` ou em `DADOS_REVIEWS_DIR`.
- Espaço em disco medido a 10/12/2026: origem 863 MB, DW 2,6 GB e MongoDB cerca de 1,1 GB. A demonstração dos micro-lotes pede mais 1,6 GB para a base e 1,6 GB para o instantâneo.
- Requisitos medidos na reprodução de raiz de 15/12/2026 (P-22, #ref(<anexo-f>), F.7), no computador do grupo (Windows 11, Docker/WSL2 com 8 CPU e 15,4 GiB, Python 3.14.7; contentores já criados, sem o Metabase nem os micro-lotes):
  - tempo: cerca de 38 min de execução dos comandos dos passos 1, 3 a 8 e 10 (39 min de relógio nos passos 3 a 10); os mais longos são a análise do passo 8 (≈ 17 min) e as reviews do passo 10 (≈ 9 min). Não inclui a criação dos contentores (passo 2);
  - memória: pico de 1,6 GiB num processo Python (carga dos factos internos); os contentores chegaram a 0,7 GiB (origem), 1,3 GiB (DW) e 1,5 GiB (MongoDB), segundo o `docker stats`, que inclui a cache;
  - disco, num DW criado de raiz: origem 0,9 GB, DW 2,9 GB, MongoDB 0,9 GB e `.venv` 0,5 GB; as imagens Docker ocupam cerca de 0,6 GB (PostgreSQL), 1,3 GB (MongoDB) e 1,5 GB (Metabase);
  - sem dados, corre só a bateria unitária (`python -m pytest -m unitario`, ≈ 3 min), que a CI corre sem bases nem `.env`.
- Na reprodução noutra máquina, por um membro do grupo (P-23, 19/12/2026; Intel Core i9-14900HX, 29,7 GB de RAM, 32 CPU e 14,5 GiB no Docker/WSL2), com os contentores e as imagens criados de raiz, os comandos medidos na P-22 levaram cerca de 13 min, e todo o âmbito obrigatório cerca de 45 min de execução; o primeiro arranque do MongoDB levou 13,5 min, quase todo a transferir a imagem, e o espaço livre desceu 15,8 GB.
- No Windows, para guardar a saída de um comando num ficheiro (`Tee-Object`, `>` ou `|`), define-se antes `PYTHONUTF8=1` na mesma sessão: com a saída redirecionada, o Python escreve em cp1252, e um comando que imprima um carácter fora dela, como «−», termina com erro (H.4).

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

#strong[Bases temporárias nos mesmos servidores.] Na reprodução de raiz de 15/12/2026 (P-22, #ref(<anexo-f>), F.7), uma cópia do `.env` principal, só com `ORIGEM_DB`, `DW_DB` e `MONGO_DB` mudados para bases temporárias e com `DADOS_ORIGEM_DIR` e `DADOS_REVIEWS_DIR` absolutos, chegou para correr a sequência em bases vazias nos mesmos servidores, sem nenhum `docker compose`. As mesmas variáveis foram definidas também no ambiente de cada passo, que se sobrepõe ao `.env`. As bases criaram-se à mão (`CREATE DATABASE … OWNER origem` e `… OWNER dw`), porque o `importar_origem` e o `criar_dw` só criam os esquemas numa base que já existe; no Compose, quem as cria é o contentor. As impressões digitais das bases principais ficaram iguais antes e depois.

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

Com diferenças, o comando termina com o código 1, e as diferenças reportam-se sem ajustar nada (ADR-0009). A comparação dos cinco factos cria uma base temporária grande e carrega todos os talões em memória; a 15/12/2026, com os dados reais, só tinha corrido a das reviews. A 19/12/2026, a comparação dos cinco factos parou com um erro de argumentos no extrator da `raw` (um defeito de integração com a lista de supressão, corrigido no commit `fe2534d`; #ref(<sec-8-4>)); depois da correção, ficou por repetir, por falta de espaço em disco para a base temporária.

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
Registo das correções à secção «Utilização», de 01/11/2026 e das reproduções de 15 e 19/12/2026 (alteração só documental: nenhum script, opção ou serviço mudou), com o estado atual de cada ponto.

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
    [Verificação da Fase 4], [não listada], [listada no passo 7 desde 15/12/2026], [o módulo `src.utils.verificar_fase4` existe e foi usado na validação (Anexos #ref(<anexo-e>, supplement: none) e #ref(<anexo-f>, supplement: none)); a reprodução de raiz de 15/12/2026 (F.7) mostrou a falta, e o README passou a listá-lo],
    [Saída redirecionada para um ficheiro, no Windows], [nada dito], [`PYTHONUTF8=1` antes de redirecionar, desde 19/12/2026], [na reprodução noutra máquina (P-23), um comando do passo 8 terminou com `UnicodeEncodeError` ao imprimir «−» com a saída em cp1252, depois de gravar os resultados; o README não dizia como o evitar (`docs/auditoria/reproducao-membro-2026-12-16/`)],
  )]

=== H.5 Comandos longos ou destrutivos (não usar nas bases principais)
<sec-h-5>
#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Comando], [Efeito], [Quando usar],),
    table.hline(),
    [`python -m pytest -m completo`], [carrega todo o histórico em bases temporárias (17 a 22 min)], [validação completa, com tempo disponível],
    [`python -m pytest -m lento` e `python -m pytest -m ""` (todos)], [os 2 testes `lento` da Fase 1 #strong[apagam e recriam a base de origem]\; os 4 da Fase 10 criam e apagam uma base temporária, e o da P-10 (Fase 5) só lê o DW principal (os 7, cerca de 9 min)], [num ambiente descartável ou com a origem reproduzível a partir dos CSV],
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
    [Sequência do README do sistema final (passos 1, 3 a 8 e 10, sem o Metabase nem os micro-lotes)], [cerca de 38 min (soma das durações dos comandos; 39 min de relógio nos passos 3 a 10)], [reprodução de raiz no computador do grupo, num clone limpo, 15/12/2026 (P-22)],
    [A mesma sequência, noutra máquina, com os contentores e as imagens criados de raiz], [cerca de 13 min nos comandos da linha anterior; cerca de 45 min em todo o âmbito obrigatório (2 h 25 min de relógio); o primeiro `up -d mongo_reviews` 811 s], [reprodução por um membro do grupo, na sua máquina, 19/12/2026 (P-23)],
    [Carga inicial das reviews (etapa `reviews`)], [317 s], [computador do grupo, 10/12/2026],
    [Análise completa (`--etapa todas`)], [4 min 28 s; 470 s (tendências 34 s, deteção 168 s, sensibilidade 133 s, previsão 131 s)], [desenvolvimento (validação de ponta a ponta); computador do grupo, 10/12/2026],
    [Experiência de robustez (2~000 réplicas)], [173 s], [computador do grupo, 10/12/2026],
    [`provisionar` (7 dashboards, 47 cartões)], [459 s], [computador do grupo, 10/12/2026],
    [Preparação da base de demonstração], [cerca de 9 min], [computador do grupo, 10/12/2026],
    [Um micro-lote com deteção precoce], [232 s por semana], [computador do grupo, 10/12/2026],
    [Bateria de aceitação (`python -m pytest`)], [20 min 38 s (201 testes); 48 min 08 s (390 testes); 30 min 19 s (434 testes); 46 min 27 s (957 testes)], [computador do grupo, 31/10/2026, 10/12/2026, 11/12/2026 e 19/12/2026],
    [Testes `completo`], [entre 6 min 30 s e 9 min 27 s; 21 min 49 s; 16 min 45 s; 18 min 05 s (6 testes)], [desenvolvimento; computador do grupo, 10/12/2026, 11/12/2026 e 19/12/2026],
    [Testes `lento`], [7 min 59 s (6 testes); 6 min 04 s (6); 8 min 49 s (7)], [computador do grupo, 10/12/2026, 11/12/2026 e 19/12/2026],
  )]

] <tab-h-2>

=== H.7 Desempenho das consultas e tamanho por camada (P-20, 15/12/2026)
<sec-h-7>
#strong[O que já se sabia.] Antes desta medição havia o limite de 120 s por consulta e três medições pontuais: na auditoria inicial (08/11/2026), o SQL dos 43 cartões de então demorou entre 12 e 72 ms na mediana; o cartão dos talões passou de cerca de 10 s para 0,4 s; e a `dw.vw_loja_semana` demorou 5 a 7 s (10/11/2026, ADR-0020). Os volumes do #ref(<cap-1>) eram de datas diferentes (DW de 10/12, MongoDB de 09/11), e a verificação do registo (14/12/2026) já tinha dado 1~479 MB na `raw`, 721 MB na `dw`, 393 MB na `ml` e 17 MB na `ctl`. As entradas são as dos manifestos: 154~452~661 B nos 5 CSV e 516~724~563 B nos 2 JSONL comprimidos com gzip.

#strong[Protocolo e ambiente.] O registo P-20 (`docs/ideias.md`) fixou as hipóteses, o desenho e a regra de leitura antes de medir; as decisões de interpretação ficaram gravadas antes da execução que conta. Houve uma só execução do script `docs/auditoria/desempenho-2026-12-15/p20_desempenho.py` (commit `f756b40`), a 15/12/2026, das 13:32 às 13:46 UTC, num portátil Intel Core i7-1065G7 (4 núcleos, 8 processadores lógicos), com 31,6 GB de RAM, Windows 11 Pro, Docker Desktop 4.73.1 (VM WSL2 com 8 CPU e 15,4 GiB) e Python 3.14.7. O DW e a origem estão no PostgreSQL 16.15 (`shared_buffers` = 128MB, `work_mem` = 4MB, `jit` = on, `max_parallel_workers_per_gather` = 2); o papel `metabase_leitura` é só de leitura, com `statement_timeout` de 120 s; o Metabase (v0.58.38) não tem cache de resultados (`cached` nulo nas 245 respostas medidas, nenhuma truncada).

- #strong[SQL:] as 47 consultas registadas (os blocos de `database/queries/01_*.sql` a `07_*.sql`: 8 + 10 + 6 + 5 + 5 + 9 + 4), com os filtros por omissão dos dashboards, pela ordem dos ficheiros. A frio: 1.ª execução depois de reiniciar o contentor do DW (52 reinícios, todos com paragem limpa), sem controlar a cache do sistema operativo. A quente: 5 execuções seguidas, na mesma ligação.
- #strong[API:] cada cartão da coleção principal, com 1 execução de aquecimento e 5 medidas, pelo relógio do cliente e pelo `running_time` da resposta. O número de linhas é igual pelos dois caminhos nos 49 cartões, e o SQL de cada cartão no Metabase é igual ao do ficheiro.
- #strong[Planos:] `EXPLAIN (ANALYZE, BUFFERS)`, a frio e a quente, das 3 maiores medianas em SQL a quente e da extração de talões na origem, numa transação só de leitura.
- #strong[Tamanhos:] `pg_database_size` e `pg_total_relation_size` por esquema e por tabela, com o utilizador `dw` numa transação só de leitura; `db.stats` do MongoDB, com o utilizador de leitura. A soma por esquema fica 220~183 B (0,008%) abaixo do `pg_database_size`, dentro do limite de 0,5% registado.
- #strong[O DW não muda:] o resumo MD5 de 9 tabelas (8 de resultados e o `ctl.execucao`) é o mesmo antes e depois da execução.

#strong[Texto publicado.] Gerado pelo script a partir das frases fixadas antes de medir, sem edição. Na publicação, só mudaram o sinal menos (texto 4) e a `stg` (texto 9: 0,8 MB, e não 1 MB), pelas notas da revisão cética, e a remissão dos textos 3 e 4 para este anexo, que aqui aponta para a #ref(<tab-h-3>).

+ Desempenho medido a 2026-12-15, num portátil (Intel Core i7-1065G7, 4 núcleos e 8 processadores lógicos, 31,6 GB de RAM, Windows 11, Docker Desktop 4.73.1 com 15,4 GiB para a VM): dos 47 cartões registados dos dashboards, a quente e pela API do Metabase (mediana de 5 execuções, relógio do cliente), 42 respondem em 1 s ou menos, 5 em mais de 1 s e até 10 s, e 0 em mais de 10 s (limites de tempo de resposta de Nielsen, 1993). São tempos de ordem de grandeza, de uma máquina e de uma data, e não se comparam entre máquinas.
+ H1 confirmada: todos os cartões respondem em 10 s ou menos.
+ A frio (primeira execução depois de reiniciar o contentor do DW, sem controlar a cache do sistema operativo), a razão entre o tempo a frio e a mediana a quente vai de 0,9 a 9,2 nas 47 consultas (mediana 2,3); o valor de cada consulta está na #ref(<tab-h-3>).
+ O custo do Metabase (mediana pela API menos mediana em SQL, a quente) vai de −0,020 a 0,39 s nos 47 cartões (mediana 0,053 s); o valor de cada cartão está na #ref(<tab-h-3>).
+ Na `dw.vw_loja_semana`, as CTE `reposicoes` e `taloes` ficam materializadas: o plano mostra `CTE Scan` em `reposicoes` e `taloes`.
+ Nota de 2026-12-15 (P-20): medido a quente com `EXPLAIN (ANALYZE, BUFFERS)`, a consulta `l_tabela` («Loja × semana») executa em 5~900 ms. O nó com o maior tempo exclusivo é «Incremental Sort», com 1~300 ms (22,4% do tempo de execução).
+ A extração semanal de talões (janela do lote de pico, referência 2019-12-02) usa o índice `ix_compra_data_hora` («`Index Scan using ix_compra_data_hora on compra_cliente`»).
+ H2 refutada: o plano da carga inicial não mostra `Seq Scan` em `compra_cliente`. Plano obtido: semanal: `Index Scan using ix_compra_data_hora on compra_cliente`\; inicial: `Index Scan using compra_cliente_pkey on compra_cliente`.
+ Volumes medidos a 2026-12-15: DW 2,6 GB (1~479 MB na `raw`, 721 MB na `dw`, 393 MB na `ml`, 17 MB na `ctl` e 0,8 MB na `stg`); base de demonstração 1,5 GB; base da aplicação do Metabase 24 MB; origem 863 MB; MongoDB com 890 MB em disco (639 MB de dados comprimidos e 251 MB de índices).
+ Fator de amplificação face às entradas: a `raw` dos CSV ocupa 4,6 vezes os 154,5 MB dos CSV; a `raw` das reviews ocupa 1,6 vezes os 516,7 MB dos JSONL comprimidos com gzip (um fator que não se compara com o dos CSV, porque a entrada vem comprimida); o DW inteiro ocupa 4,1 vezes a soma das duas entradas (671,2 MB); a origem, 5,9 vezes os CSV; e o MongoDB (dados e índices em disco), 1,8 vezes os JSONL comprimidos.
+ Decomposição medida: os índices ocupam 1~000 MB do DW (38,2%); a `ml.painel_par_semana` ocupa 391 MB; as 6 tabelas `raw` de cópias por execução têm 3~119~561 linhas, de 4 execuções, das quais 1~842~887 da última execução de cada tabela.
+ Uma máquina, uma data e uma execução; os tempos são de ordem de grandeza, sem intervalos de confiança.

Nos textos 9 a 11, 1 MB = 2#super[20] B nos volumes, e as entradas (154,5 e 516,7 MB) estão em MB decimais (10#super[6] B); os fatores dividem bytes por bytes e não dependem da unidade.

#[
#show table: set text(size: 7pt)
#figure(kind: table, caption: [Tempos das 47 consultas registadas e dos 2 cartões acrescentados (P-20, 15/12/2026)])[

#nota[Frio: 1.ª execução em SQL depois de reiniciar o contentor do DW. Quente: 5 execuções seguidas em SQL. API: 5 execuções pelo Metabase, depois de 1 de aquecimento, com o relógio do cliente em `127.0.0.1`. `running_time`: mediana do tempo do Metabase na resposta. API − SQL: diferença das medianas. Linhas: iguais em SQL e pela API. Classe: pela mediana do relógio do cliente pela API. Dash.: o ficheiro `database/queries/0N_*.sql`.]

#align(center)[#table(
    columns: (0.45fr, 1.5fr, 0.5fr, 0.65fr, 1.75fr, 0.6fr, 1.75fr, 0.7fr, 0.7fr, 0.6fr, 0.75fr),
    align: (right,left,center,right,left,right,left,right,right,right,left,),
    table.header([N.º], [Consulta], [Dash.], [Frio SQL (s)], [Quente SQL: mediana \[mín.; máx.\] (s)], [Frio/quente], [API: mediana \[mín.; máx.\] (s)], [`running_time` (ms)], [API − SQL (s)], [Linhas], [Classe],),
    table.hline(),
    [1], [`t_ultima_semana`], [01], [0,010], [0,005 \[0,004; 0,006\]], [2,2], [0,071 \[0,061; 0,117\]], [13], [0,067], [1], [≤ 1 s],
    [2], [`t_atributos_cobertos`], [01], [0,020], [0,007 \[0,006; 0,009\]], [3,0], [0,057 \[0,056; 0,062\]], [15], [0,050], [1], [≤ 1 s],
    [3], [`t_alertas_subida`], [01], [0,009], [0,003 \[0,003; 0,003\]], [3,2], [0,049 \[0,046; 0,062\]], [12], [0,047], [1], [≤ 1 s],
    [4], [`t_alertas_queda`], [01], [0,011], [0,004 \[0,003; 0,004\]], [2,9], [0,054 \[0,051; 0,063\]], [13], [0,050], [1], [≤ 1 s],
    [5], [`t_intensidade`], [01], [0,023], [0,013 \[0,011; 0,014\]], [1,7], [0,076 \[0,070; 0,095\]], [32], [0,063], [1~005], [≤ 1 s],
    [6], [`t_crescimento`], [01], [0,009], [0,005 \[0,004; 0,005\]], [2,0], [0,059 \[0,047; 0,072\]], [16], [0,054], [116], [≤ 1 s],
    [7], [`t_ranking`], [01], [0,012], [0,005 \[0,005; 0,005\]], [2,4], [0,053 \[0,048; 0,064\]], [15], [0,048], [18], [≤ 1 s],
    [8], [`t_anomalias`], [01], [0,007], [0,003 \[0,003; 0,003\]], [2,2], [0,070 \[0,052; 0,084\]], [20], [0,066], [67], [≤ 1 s],
    [9], [`p_produtos`], [02], [0,025], [0,004 \[0,004; 0,006\]], [6,0], [0,081 \[0,063; 0,082\]], [16], [0,077], [1], [≤ 1 s],
    [10], [`p_alertas`], [02], [0,010], [0,004 \[0,004; 0,005\]], [2,2], [0,065 \[0,062; 0,081\]], [14], [0,061], [1], [≤ 1 s],
    [11], [`p_sinalizados`], [02], [0,010], [0,005 \[0,004; 0,005\]], [2,1], [0,069 \[0,057; 0,087\]], [18], [0,064], [1], [≤ 1 s],
    [12], [`p_acerto_alertas`], [02], [0,019], [0,008 \[0,008; 0,011\]], [2,4], [0,087 \[0,056; 0,104\]], [23], [0,079], [1], [≤ 1 s],
    [13], [`p_cobertura`], [02], [0,016], [0,015 \[0,011; 0,015\]], [1,0], [0,067 \[0,060; 0,121\]], [20], [0,052], [1], [≤ 1 s],
    [14], [`p_por_corte`], [02], [0,013], [0,007 \[0,007; 0,010\]], [1,8], [0,054 \[0,051; 0,080\]], [15], [0,047], [4], [≤ 1 s],
    [15], [`p_metricas`], [02], [0,850], [0,804 \[0,723; 0,985\]], [1,1], [0,860 \[0,802; 1,010\]], [797], [0,056], [1], [≤ 1 s],
    [16], [`p_alertas_categoria`], [02], [0,010], [0,005 \[0,004; 0,005\]], [2,2], [0,064 \[0,055; 0,140\]], [13], [0,059], [28], [≤ 1 s],
    [17], [`p_lista`], [02], [0,024], [0,013 \[0,010; 0,013\]], [1,9], [0,093 \[0,073; 0,143\]], [34], [0,081], [388], [≤ 1 s],
    [18], [`p_previsto_vs_real`], [02], [0,011], [0,006 \[0,005; 0,007\]], [1,8], [0,059 \[0,054; 0,066\]], [16], [0,053], [12], [≤ 1 s],
    [19], [`v_serie`], [03], [0,029], [0,003 \[0,003; 0,003\]], [9,2], [0,073 \[0,054; 0,088\]], [22], [0,069], [58], [≤ 1 s],
    [20], [`v_erro_modelo`], [03], [0,005], [0,002 \[0,002; 0,003\]], [2,7], [0,051 \[0,050; 0,069\]], [12], [0,049], [1], [≤ 1 s],
    [21], [`v_erro_b0`], [03], [0,033], [0,020 \[0,015; 0,021\]], [1,6], [0,057 \[0,055; 0,060\]], [19], [0,037], [1], [≤ 1 s],
    [22], [`v_tabela`], [03], [0,008], [0,004 \[0,004; 0,004\]], [2,2], [0,067 \[0,056; 0,085\]], [16], [0,063], [58], [≤ 1 s],
    [23], [`v_produto_dispersao`], [03], [0,007], [0,005 \[0,005; 0,005\]], [1,6], [0,063 \[0,053; 0,075\]], [21], [0,058], [1~885], [≤ 1 s],
    [24], [`v_produto_categoria`], [03], [0,009], [0,004 \[0,004; 0,004\]], [2,3], [0,053 \[0,051; 0,055\]], [14], [0,049], [28], [≤ 1 s],
    [25], [`a_ganho_grafico`], [04], [0,006], [0,002 \[0,002; 0,002\]], [2,6], [0,055 \[0,046; 0,066\]], [11], [0,053], [18], [≤ 1 s],
    [26], [`a_tabela`], [04], [0,004], [0,002 \[0,002; 0,002\]], [2,6], [0,062 \[0,053; 0,069\]], [15], [0,060], [21], [≤ 1 s],
    [27], [`a_resumo_validade`], [04], [0,004], [0,001 \[0,001; 0,002\]], [3,4], [0,050 \[0,045; 0,066\]], [11], [0,048], [2], [≤ 1 s],
    [28], [`a_produto`], [04], [0,391], [0,167 \[0,160; 0,225\]], [2,3], [0,258 \[0,242; 0,312\]], [204], [0,091], [5], [≤ 1 s],
    [29], [`a_mase`], [04], [5,551], [5,232 \[5,112; 6,158\]], [1,1], [5,623 \[5,228; 5,786\]], [5~582], [0,391], [21], [1--10 s],
    [30], [`g_comparacao`], [05], [0,015], [0,004 \[0,004; 0,005\]], [3,6], [0,051 \[0,049; 0,068\]], [15], [0,047], [159], [≤ 1 s],
    [31], [`g_taloes`], [05], [0,495], [0,221 \[0,217; 0,244\]], [2,2], [0,290 \[0,258; 0,424\]], [255], [0,069], [167], [≤ 1 s],
    [32], [`g_relatorio`], [05], [0,177], [0,046 \[0,033; 0,064\]], [3,9], [0,086 \[0,078; 0,127\]], [44], [0,040], [167], [≤ 1 s],
    [33], [`g_correlacao`], [05], [0,005], [0,002 \[0,002; 0,002\]], [2,4], [0,049 \[0,045; 0,051\]], [12], [0,047], [1], [≤ 1 s],
    [34], [`g_termo`], [05], [0,005], [0,002 \[0,001; 0,002\]], [2,7], [0,051 \[0,046; 0,066\]], [12], [0,049], [1], [≤ 1 s],
    [35], [`q_por_resolver`], [06], [0,029], [0,010 \[0,010; 0,015\]], [2,9], [0,056 \[0,051; 0,066\]], [18], [0,045], [1], [≤ 1 s],
    [36], [`q_referencia`], [06], [0,008], [0,001 \[0,001; 0,001\]], [7,5], [0,070 \[0,044; 0,083\]], [11], [0,069], [1], [≤ 1 s],
    [37], [`q_falhas`], [06], [0,004], [0,002 \[0,001; 0,002\]], [2,3], [0,053 \[0,049; 0,054\]], [10], [0,051], [1], [≤ 1 s],
    [38], [`q_quarentena`], [06], [0,017], [0,011 \[0,011; 0,012\]], [1,6], [0,066 \[0,052; 0,115\]], [23], [0,055], [9], [≤ 1 s],
    [39], [`q_quarentena_grafico`], [06], [0,017], [0,011 \[0,010; 0,011\]], [1,6], [0,055 \[0,050; 0,089\]], [19], [0,044], [9], [≤ 1 s],
    [40], [`q_cargas`], [06], [0,007], [0,003 \[0,002; 0,003\]], [2,6], [0,055 \[0,048; 0,056\]], [13], [0,052], [12], [≤ 1 s],
    [41], [`q_watermark`], [06], [0,003], [0,001 \[0,001; 0,001\]], [2,4], [0,048 \[0,045; 0,048\]], [10], [0,047], [9], [≤ 1 s],
    [42], [`q_gt`], [06], [0,003], [0,001 \[0,001; 0,001\]], [3,3], [0,050 \[0,042; 0,064\]], [8], [0,049], [6], [≤ 1 s],
    [43], [`q_produtos`], [06], [0,011], [0,003 \[0,003; 0,004\]], [3,2], [0,045 \[0,043; 0,051\]], [10], [0,042], [3], [≤ 1 s],
    [44], [`l_serie`], [07], [3,515], [3,768 \[3,419; 4,084\]], [0,9], [3,808 \[3,642; 4,134\]], [3~767], [0,040], [169], [1--10 s],
    [45], [`l_alertas`], [07], [4,277], [4,018 \[3,958; 4,258\]], [1,1], [3,998 \[3,981; 4,337\]], [3~943], [−0,020], [25], [1--10 s],
    [46], [`l_variacao`], [07], [3,652], [3,800 \[3,601; 3,904\]], [1,0], [4,009 \[3,753; 4,331\]], [3~973], [0,209], [25], [1--10 s],
    [47], [`l_tabela`], [07], [5,235], [4,845 \[4,806; 4,949\]], [1,1], [5,101 \[4,787; 5,345\]], [5~064], [0,256], [520], [1--10 s],
    table.hline(),
    table.cell(colspan: 11)[#emph[Acréscimo descritivo: os 2 cartões do ADR-0025, medidos depois, com o mesmo protocolo, fora das contagens e das leituras]],
    [48], [`a_monitorizacao`], [04], [0,091], [0,087 \[0,081; 0,093\]], [1,0], [0,139 \[0,123; 0,260\]], [97], [0,051], [18], [≤ 1 s],
    [49], [`q_execucoes_a_rever`], [06], [0,005], [0,002 \[0,002; 0,002\]], [2,8], [0,050 \[0,046; 0,066\]], [10], [0,049], [1], [≤ 1 s],
  )]

] <tab-h-3>
]

#strong[Planos das consultas mais lentas.] As 3 maiores medianas em SQL a quente são a `a_mase` (5,232 s), a `l_tabela` (4,845 s) e a `l_alertas` (4,018 s); duas leem a `dw.vw_loja_semana`, por isso não se acrescentou a `l_serie`. Os tempos são os do `EXPLAIN (ANALYZE, BUFFERS)`, com o custo da instrumentação, e ficam acima das medianas em SQL.

#figure(kind: table, caption: [Planos das 3 consultas mais lentas (P-20, 15/12/2026; tempos em ms)])[

#align(center)[#table(
    columns: (auto, auto, auto, auto, 1fr, auto),
    align: (left,left,right,right,left,left,),
    table.header([Consulta], [Lê a vista], [Execução a frio / a quente], [JIT a frio / a quente], [Nó com o maior tempo exclusivo, a quente], [`CTE Scan` em `taloes` e `reposicoes`],),
    table.hline(),
    [`a_mase`], [não], [7~573,9 / 7~225,4], [70,5 / 49,0], [`Seq Scan on dim_data d`, com 3~914,0, dentro de uma subconsulta correlacionada (`SubPlan 3`) que corre 18~550 vezes], [---],
    [`l_tabela`], [sim], [6~022,5 / 5~881,0], [889,4 / 874,7], [«Incremental Sort», com 1~315,1 (22,4%), dentro da CTE `taloes`: ordena as 3~094~775 linhas de `dw.fact_compra` para o `count(DISTINCT produto_key)` e passa em parte a disco], [sim, a frio e a quente],
    [`l_alertas`], [sim], [6~923,3 / 4~944,4], [877,2 / 875,8], [«Incremental Sort», com 1~329,3], [sim, a frio e a quente],
  )]

] <tab-h-4>
#strong[Extração de talões na origem (H2).] Com o utilizador `origem`, numa transação só de leitura, e o SQL da própria `extrair_compras`, com a lista de supressão vazia:

- janela semanal do lote de pico (#emph[watermark] `2019-11-24 21:48:35`, a maior `data_hora` antes de 2019-11-25; referência 2019-12-02): `Index Scan using ix_compra_data_hora on compra_cliente`, 49~475 linhas, seguido de `Sort` por `linha_id`\; 71,7 ms na 1.ª execução e 41,1 ms na 2.ª;
- carga inicial (#emph[watermark] nulo, referência 2020-02-24): `Index Scan using compra_cliente_pkey on compra_cliente`, pela ordem do `ORDER BY linha_id`, com o filtro `data_hora < '2020-02-24'`\; 3~150~685 linhas devolvidas e 33~477 removidas pelo filtro (as 3~184~162 da tabela); 715,1 ms na 1.ª execução e 631,9 ms na 2.ª.

Não há nenhum `Seq Scan`, por isso a condição da carga inicial falha e a H2 fica refutada, com o plano obtido.

#figure(kind: table, caption: legenda[Tamanho por base e por esquema do DW (P-20, 15/12/2026)][(MB = 2#super[20] B).])[

#align(center)[#table(
    columns: (auto, auto, auto, auto),
    align: (left,right,right,right,),
    table.header([Base ou esquema], [Total (MB)], [Dados e TOAST (MB)], [Índices (MB)],),
    table.hline(),
    [`visuelle_dw`], [2~620,1], [], [],
    [`visuelle_dw_demo`], [1~565,4], [], [],
    [`metabase_app`], [24,5], [], [],
    [`visuelle_origem`], [863,4], [], [],
    [MongoDB `reviews_amazon` (`storageSize` + `indexSize`)], [890,0], [638,6], [251,4],
    table.hline(),
    table.cell(colspan: 4)[#emph[Esquemas de `visuelle_dw`]],
    [`raw` (11 relações)], [1~479,2], [962,8], [516,3],
    [`dw` (12)], [721,2], [412,0], [309,2],
    [`ml` (11)], [392,7], [226,4], [166,3],
    [`ctl` (8)], [16,7], [11,6], [5,1],
    [`pg_catalog` (53)], [9,0], [6,1], [3,0],
    [`stg` (8)], [0,8], [0,5], [0,3],
    [`information_schema` (4)], [0,2], [0,2], [0,0],
    [Soma dos esquemas], [2~619,9], [], [],
    [Resíduo face ao `pg_database_size`], [0,21 (0,008%)], [], [],
  )]

] <tab-h-5>
#figure(kind: table, caption: [Fatores de amplificação face às entradas (P-20, 15/12/2026; bytes ÷ bytes)])[

#align(center)[#table(
    columns: (1fr, auto, auto, auto),
    align: (left,right,right,right,),
    table.header([Camada], [Bytes], [Entrada (B)], [Fator],),
    table.hline(),
    [`raw` dos CSV (as 9 tabelas `raw` sem as das reviews)], [711~868~416], [154~452~661], [4,61],
    [`raw` das reviews (`raw.reviews_amazon` e `raw.produtos_amazon`)], [839~172~096], [516~724~563 (gzip)], [1,62],
    [DW inteiro (`pg_database_size`)], [2~747~407~383], [671~177~224], [4,09],
    [Origem (`pg_database_size`)], [905~321~495], [154~452~661], [5,86],
    [MongoDB (`storageSize` + `indexSize`)], [933~281~792], [516~724~563 (gzip)], [1,81],
  )]

] <tab-h-6>
Das 6 tabelas `raw` de cópias por execução, só a `raw.reviews_amazon` tem duas cópias (execuções 12 e 95, com 1~276~674 linhas cada, pelo reprocessamento da P-07); as outras têm uma.

#strong[Desvios declarados] (com a razão de cada um em `resultados_desempenho.md`):

- #strong[Endereço `127.0.0.1`] (decidido depois do ensaio e antes da execução que conta): o registo não fixa o endereço. Com o `localhost` do `.env`, o cliente de medição acrescentaria cerca de 2,05 s a cada pedido: o `GET /api/health` demorou 2,05 s com `localhost` e 0,005 s com `127.0.0.1`, porque o IPv6 é recusado (a porta do Metabase só está publicada em `127.0.0.1`). Todos os cartões passariam de 1 s. Pela regra, a H1 ficaria igual (nenhum chegaria a 10 s), mas as classes mudariam. Pelo `running_time`, que não depende do cliente, as classes são as mesmas: 42, 5 e 0.
- #strong[47 + 2:] os 2 cartões novos mediram-se à parte, como acréscimo descritivo (#ref(<tab-h-3>)).
- #strong[SQL de hoje:] o SQL de vários blocos e a vista mudaram depois do registo; mediu-se o SQL provisionado, igual nos ficheiros e no Metabase (49 de 49).
- #strong[Origem sem reinício:] a 1.ª execução dos planos da extração não é «a frio»; a H2 lê a forma do plano, igual nas duas execuções.
- #strong[Religação do Metabase:] passo técnico, não medido, depois dos reinícios do DW; o aquecimento do `v_tabela` falhou uma vez (HTTP 500) e não conta, e as 5 execuções medidas acabaram bem.
- #strong[SQL da extração:] veio da própria `extrair_compras`, capturado sem executar, em vez de montado pelo script; é o texto do registo.
- #strong[Ensaio:] correu três vezes, só com os 2 cartões do acréscimo, numa pasta temporária; a saída não se publica.
- #strong[Limite de linhas do Metabase:] ficou registado como o valor por omissão, sem o número; a maior resposta tem 1~885 linhas, e nenhuma veio truncada.
- #strong[Correção na revisão cética:] a leitura dos `SubPlan` no script dava ao `GroupAggregate` da `a_mase` o tempo da subconsulta; corrigida, com um teste novo, o nó passa a `Seq Scan on dim_data d` (#ref(<tab-h-4>)). Não muda nenhum valor medido, nenhuma leitura nem nenhum texto publicado, porque os planos da vista não têm `SubPlan`.

Evidência: `docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md` (decisões antes de medir, execução, resultados, aplicação da regra e revisão cética) e `docs/auditoria/desempenho-2026-12-15/` (script, `tempos_sql.csv`, `tempos_api.csv`, `planos/`, `tamanhos_*.csv`, `raw_execucoes.csv`, `entradas.csv`, `mongo_dbstats.json`, `maquina.json` e `resumo.json`).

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

#strong[Desvios.] Os dois desvios estão em «Protocolo e ambiente»: as compilações do relatório, declaradas antes de medir, e a bateria de testes durante 2 lotes de (i-b), encontrada na revisão cética. Nenhum dos dois muda as leituras: o lote em que acabou a compilação entra só na mediana dos 4 anteriores de (i), e, com qualquer valor nesse lote, o r#sub[tempo] de (i) fica entre 1,64 e 1,69; a sessão (i-b) publica-se sem classificação. O registo fixa uma execução por passo, por isso nenhum passo se repetiu. A ordem dos passos, com (iii) entre as cargas de (ii) de 2019-01-07 e de 2019-10-07, foi decidida antes de medir, porque o registo usa uma só base de carga de cada vez e guarda a de 2019-01-07 para (iii).

#[
#show table: set text(size: 7pt)
#figure(kind: table, caption: [Micro-lotes da semana de pico: sessão (i) e repetição (i-b) (P-19, 18/12/2026)])[

#nota[Durações em segundos, de `ctl.execucao`. Lote: duração impressa pelo `main_microlotes`; relógio: processo inteiro, com o arranque. Pico: `PeakWorkingSetSize` do processo, em MB (2#super[20] B). Os 4 lotes anteriores de #box[(i-b)] correram sem a deteção, como pede o registo; os de 2019-11-04 e 2019-11-11 de (i-b) correram ao mesmo tempo que a bateria de testes unitários.]

#align(center)[#table(
    columns: (0.56fr, 0.88fr, 0.62fr, 0.6fr, 0.82fr, 0.82fr, 0.72fr, 0.82fr, 0.66fr, 0.62fr, 0.62fr, 0.52fr),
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
] <anexo-h>
