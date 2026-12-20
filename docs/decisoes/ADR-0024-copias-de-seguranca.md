# ADR-0024 — Cópias de segurança lógicas com teste de restauro, a par da reconstrução a partir das fontes

**Estado:** Aceite a 2026-12-14 (programa de excelência, item C03, parte a) · **Decisores:** o grupo · **Completa:** o ADR-0012 (metadados do Metabase no servidor do DW), o ADR-0014 (dados fora do Git) e o ADR-0018 (componentes mínimos) · **Requisito:** RM8 (Could), que passa de «não implementado» a «parcial»

> **Emenda de 2026-12-15 (programa de excelência; integração com o RC8 e balanço):**
> - **Restauro e eliminação de titulares:** um restauro do DW, da origem ou do MongoDB traz de volta um titular já eliminado, porque a lista de supressão do RC8 (emenda de 2026-12-15 ao ADR-0014) só se aplica na importação e na extração. No passo 6 da «Recuperação a sério» acrescenta-se um passo: antes de reabrir o acesso, correr `python -m src.utils.eliminar_titular` para cada entrada da lista.
> - **Balanço dos requisitos:** com os outros itens do programa (RM9 implementado; RO7, RM7 e RC8 parciais), o balanço fica em 31 implementados, 4 parciais (RC8, RO7, RM7 e RM8) e 0 não implementados; a linha «Contagens publicadas que mudam» lê-se com esta.
> - **Execução real sobre as quatro bases:** continua por fazer; os tamanhos e os tempos ficam no diário antes de entrarem no relatório.

## Contexto

Até aqui o sistema recuperava-se por reconstrução, sem cópias:
- as fontes são imutáveis e conferidas por SHA-256 (`data/sources/manifesto_sha256.csv` e `manifesto_reviews_sha256.csv`), e o código e os scripts SQL estão no Git;
- o `provisionar` recria o administrador, a ligação, os 7 dashboards e os 49 cartões (47 até 14/12/2026), as contas por perfil e as permissões do Metabase (459 s, Anexo H);
- os instantâneos `visuelle_dw_antes` e `visuelle_dw_demo_inst` estão no mesmo servidor do DW: servem para comparar antes e depois, não para recuperar (cap. 4, linha do RM8).

A reconstrução não devolve tudo:
- **o `metabase_app`:** as alterações feitas à mão desaparecem e os identificadores dos dashboards mudam (`docs/fase7_metabase.md`, «Configuração por código»);
- **o histórico do controlo:** `ctl.execucao`, `ctl.erro` e as datas de deteção da quarentena voltam a ser as da nova execução;
- **o tempo:** a soma dos tempos medidos dá entre 45 e 75 min (estimativa: a sequência do README de então, cerca de 24,5 min, mais as reviews, a análise, a robustez, o `provisionar` e a preparação da demonstração, que variou entre 528 e 1 661 s; Anexo H e `docs/fase10_microlotes.md`).

A auditoria final rejeitou uma cópia de segurança por duas razões (`docs/auditoria/2026-12-10-auditoria-final.md`, ideias rejeitadas): um dump de 2,3 GB pesa no WSL, e pode ir parar a uma pasta sincronizada pelo OneDrive. Os dumps têm os identificadores pseudónimos dos clientes (RC8). Se a `METABASE_ENCRYPTION_KEY` estiver vazia, o dump do `metabase_app` guarda também a palavra-passe da ligação ao DW em claro (ADR-0012).

Ferramentas: o Windows não tem `pg_dump` nem `mongodump`. Em 2026-12-14 confirmámos que vêm nas imagens: `pg_dump` e `pg_restore` 16.15 na `postgres:16`, `mongodump` e `mongorestore` 100.20.0 na `mongo:8.0.34` (`docker exec … --version`).

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| Não fazer (só reconstruir a partir das fontes e do código) | nenhum código; a reconstrução já está documentada e testada | perde as alterações à mão no Metabase e o histórico do controlo; não há prova de que se recupera um estado concreto |
| **A. Cópias lógicas por base (`pg_dump -Fc` e `mongodump --archive --gzip`) com teste de restauro em bases temporárias** — *escolhida* | só as quatro bases que interessam; ficheiros portáveis entre servidores da mesma versão; o restauro testa-se sem tocar nas bases principais | o mesmo disco; sem agendamento nem cifra; ocupa espaço |
| B. `pg_dumpall` | um só comando | leva os instantâneos (cerca de 5,5 GB) e os papéis, com os hashes das palavras-passe |
| C. Cópia física com arquivo de WAL (pgBackRest, recuperação para um ponto no tempo) | RPO de segundos; o padrão em produção | mais um serviço e configuração do servidor; desproporcionado para um protótipo num só computador |
| D. Copiar os volumes do Docker | copia tudo | obriga a parar a stack; leva os instantâneos; só serve para a mesma versão e a mesma plataforma |
| E. Servidor PostgreSQL próprio para o `metabase_app` (parte b do RM8) | separa os metadados dos dados | no mesmo anfitrião, no mesmo disco e no mesmo `docker_data.vhdx` não separa a falha; seria um 5.º serviço, contra o ADR-0018; parte dois testes e o `verificar_fase7` e muda a Figura 3.2 |

## Decisão e trade-off

Opção A, em `src/utils/copias.py`, como complemento da reconstrução, que continua a ser o caminho principal para os dados derivados:

- **`guardar --destino PASTA`** cria `zaza_copia_<data UTC>` com:
  - `pg_dump -Fc` de `visuelle_origem`, `visuelle_dw` e `metabase_app`, uma base de cada vez;
  - `mongodump --archive --gzip --db reviews_amazon`;
  - um `manifesto.json` com o SHA-256, o tamanho e a duração de cada ficheiro, a data, o commit, as versões do servidor e da ferramenta, a imagem e a impressão de cada base.

  As ferramentas correm dentro dos contentores (`docker compose exec -T`). Os papéis ficam de fora (recriam-se com `configurar_metabase` e `configurar_mongo`).
- **Destino obrigatório, recusado** dentro do repositório, de outro repositório Git ou do OneDrive (pelas variáveis `OneDrive*` e pelo nome da pasta). É a resposta às duas razões da rejeição na auditoria. A opção `--base` corre um passo pesado de cada vez.
- **Impressão:** no PostgreSQL, por tabela, o número de linhas e a soma de `hashtextextended` do texto de cada linha, com as definições da sessão fixas (fuso, formato das datas e dos números). Tira-se no mesmo instantâneo transacional do `pg_dump` (`pg_export_snapshot` e `--snapshot`). No MongoDB, por coleção, o `countDocuments` e o md5 do `dbHash`.
- **`verificar --origem PASTA`:**
  - confere o SHA-256 e o tamanho de cada ficheiro; se algum não conferir, não restaura nada;
  - restaura cada cópia numa base temporária (`visuelle_dw_teste_copias_*`, `visuelle_origem_teste_copias_*` ou `reviews_teste_copias_*`), compara-a com a impressão do manifesto e apaga-a, mesmo em caso de erro.

  Só cria e apaga bases com esses prefixos, conferidos por uma expressão regular, e nunca precisa da base original.

**Porque se compara com o manifesto e não com a base atual:** num desastre, a base original já não existe. Além disso, a base muda depois da cópia. A impressão tirada no mesmo instantâneo do dump torna a comparação exata.

**RPO e RTO:**
- **RPO:** para os dados que se reconstroem a partir das fontes imutáveis, nada se perde. Para o que só a cópia guarda (as alterações à mão no Metabase e o histórico do controlo), perde-se o que mudou desde a última cópia: as cópias são manuais e não há agendamento.
- **RTO:** a reconstrução leva entre 45 e 75 min (estimativa acima). O restauro a partir das cópias ainda não foi medido sobre as bases reais; a execução real fica para depois, com os tempos no diário. No teste com bases sintéticas, cada restauro demorou segundos, o que não representa o DW.

**Trade-off:** ganhamos uma recuperação do `metabase_app` sem reprovisionar (mantém os identificadores, as contas e as alterações à mão) e uma prova automática de que o restauro funciona. Em troca, aceitamos que as cópias ficam no mesmo computador, salvo se alguém levar a pasta para outro suporte: protegem de erros lógicos (uma base apagada, um `--recriar` por engano), não de uma avaria do disco.

**Recuperação a sério** (procedimento previsto, não ensaiado sobre as bases principais):
1. Arrancar a stack e confirmar a cópia com `verificar`.
2. Parar o Metabase (`docker compose … stop metabase`). Ao arrancar, ele preenche uma base `metabase_app` vazia, e o restauro sobre ela falharia (é o mesmo cuidado de «Recomeçar o Metabase do zero», em `docs/fase7_metabase.md`).
3. Apagar cada base PostgreSQL a recuperar e criá-la vazia: `DROP DATABASE … WITH (FORCE)` e `CREATE DATABASE … TEMPLATE template0` para `visuelle_origem` e `visuelle_dw` (numa instalação nova, o contentor já as cria vazias); `configurar_metabase` para o `metabase_app`.
4. Restaurar com `docker compose … exec -T <serviço> pg_restore -U <superutilizador> -d <base> --no-privileges --exit-on-error < <ficheiro>`; o `metabase_app` leva ainda `--no-owner --role=metabase_app`.
5. Correr `configurar_metabase` (volta a dar as permissões ao `metabase_leitura`, que o `--no-privileges` deixou de fora) e arrancar o Metabase (`up -d`).
6. No MongoDB: `mongorestore --archive --gzip --drop`, com a autenticação do administrador.

## Consequências

- **Mais fácil:**
  - recuperar os metadados do Metabase e o histórico do controlo sem os reconstruir;
  - mostrar que uma cópia se restaura;
  - responder à pergunta «e se o disco falhar?» com o que existe e o que falta.
- **Mais difícil:**
  - cada cópia ocupa disco, num C: com cerca de 29 GB livres; o tamanho dos dumps comprimidos ainda não foi medido;
  - o `verificar` do DW ocupa por momentos cerca de 2,6 GB dentro do `docker_data.vhdx`, que não encolhe sozinho;
  - a impressão lê todas as linhas de cada tabela, por isso pesa no DW.
- **Dados pessoais:** as cópias guardam os identificadores pseudónimos. Um pedido de eliminação (P-03, RC8) também tem de chegar às cópias. As cópias apagam-se quando deixam de ser precisas, por exemplo depois da defesa.
- **Dívida aceite:**
  - sem agendamento, sem cifra das cópias e sem cópia fora do local;
  - sem recuperação para um ponto no tempo;
  - o mongodump num servidor isolado não é um instantâneo, o que serve porque a base das reviews só muda quando se reimportam os ficheiros;
  - o restauro sobre as bases principais é manual;
  - o teste de restauro compara dados, não prova que o Metabase arranca sobre o `metabase_app` restaurado.
- **Contagens publicadas que mudam:** testes (+21 unitários, +2 de integração) e o balanço dos requisitos (RM8 passa a «parcial»: de 30/2/3 para 30/3/2).

## Validação

- `tests/unitarios/test_copias.py` (21 testes, na CI):
  - destino recusado no repositório (também com outras maiúsculas no Windows), noutro repositório Git (pasta `.git` ou ficheiro `.git` de um worktree) e no OneDrive;
  - destino obrigatório;
  - as quatro bases por omissão, sem os instantâneos;
  - comandos de cópia e de restauro, sem `pg_dumpall` e sem a palavra-passe do MongoDB na linha de comandos;
  - lista branca das bases temporárias, que recusa as principais, as de outros testes e nomes com aspas;
  - manifesto com o SHA-256 alterado recusado antes de qualquer restauro;
  - manifesto em falta, de outro formato ou com um caminho para fora da pasta, recusado;
  - comparação das impressões;
  - recusa antes de tocar nas bases;
  - cópia incompleta apagada se um comando falhar;
  - leitura das imagens do `docker compose`;
  - lista de bases vazia e pasta com o mesmo nome recusadas, sem apagar a cópia anterior;
  - base temporária apagada quando o restauro falha (PostgreSQL e MongoDB);
  - códigos de saída: 0, 1 se o restauro diferir e 2 se uma base ou o Docker não responderem (antes saía com 1, como se o restauro diferisse).

  Antes do módulo, a recolha falhava (`ImportError`); depois, 14 passed. Na revisão, os códigos de saída e as recusas novas falharam primeiro (4 failed) e passaram depois da correção (21 passed); os dois testes de limpeza passaram logo e falham se se retirar a remoção da base temporária.
- `tests/test_copias_restauro.py` (2 testes, `integracao` e `docker`; o segundo também `mongo`), sobre bases sintéticas criadas pelo próprio teste:
  - no PostgreSQL: 3 tabelas com texto acentuado, `numeric`, `timestamptz`, `jsonb`, *arrays*, `double precision` aleatório, `interval` e uma sequência, mais uma vista;
  - no MongoDB: 2 coleções e um índice;
  - `guardar`, depois `verificar`: restauro igual ao manifesto e base temporária apagada;
  - no PostgreSQL, uma linha escrita na fonte entre o fim do `pg_dump` e a impressão não entra na impressão (60 linhas, não 61): a impressão vê a base como o dump a viu;
  - com a impressão do manifesto alterada, o `verificar` dá a diferença na tabela certa. A comparação não é vazia.

  Antes do módulo, `ImportError`; depois, 2 passed (cerca de 37 s com a máquina livre). Na revisão, o teste do instantâneo falhou sem o `REPEATABLE READ` da ligação que exporta o instantâneo (`assert 61 == 60`) e passou com ele.
- **Execução real sobre as quatro bases:** por fazer. Regista-se no diário com os tamanhos e os tempos, e só depois os números entram no relatório.

## Como explicar ao professor

O sistema recupera-se sobretudo por reconstrução: as fontes não mudam e têm SHA-256, e o código está no Git. Mas há coisas que a reconstrução não devolve: as alterações feitas à mão no Metabase e o histórico das execuções. Para essas, acrescentámos cópias lógicas de cada base, com `pg_dump` e `mongodump` dentro dos contentores, e um manifesto com o SHA-256 e uma impressão de cada tabela, tirada no mesmo instantâneo do dump. O comando `verificar` restaura cada cópia numa base temporária, compara-a com essa impressão e apaga-a. Assim, uma cópia não fica por testar. Não pusemos os metadados num servidor próprio, porque um segundo contentor no mesmo computador e no mesmo disco não separa nenhuma falha. Também não dizemos que isto é uma cópia de segurança de produção: fica no mesmo disco, não tem agendamento nem cifra, e por isso o RM8 está como parcial.

## Perguntas prováveis do júri

- **P:** Uma cópia no mesmo disco é uma cópia de segurança? — **R:** Não protege de uma avaria do disco. Protege de erros lógicos, como uma base apagada, um `--recriar` por engano ou uma migração que corre mal. Para a avaria, a pasta tem de ir para outro suporte. O OneDrive fica excluído pelos identificadores pseudónimos.
- **P:** Como sabem que a cópia se restaura? — **R:** O `verificar` restaura-a numa base temporária e compara, tabela a tabela, as linhas e a soma dos hashes das linhas com a impressão tirada no momento da cópia. O teste de integração também altera o manifesto, para mostrar que a comparação deteta a diferença.
- **P:** Porque não `pg_dumpall`? — **R:** Levaria os três instantâneos, cerca de 5,5 GB que se refazem, e os papéis com os hashes das palavras-passe. Os papéis recriam-se com os scripts de configuração.
- **P:** Qual é o RPO e o RTO? — **R:** Para os dados que vêm das fontes, o RPO é zero, porque se reconstroem; para os metadados do Metabase e o histórico do controlo, é o tempo desde a última cópia, porque as cópias são manuais. O RTO por reconstrução é uma estimativa de 45 a 75 min, pela soma dos tempos medidos. O do restauro a partir das cópias ainda não foi medido nas bases reais.
- **P:** Porque não compararam com a base original? — **R:** Porque num desastre ela já não existe, e porque muda depois da cópia. A impressão tirada no mesmo instantâneo do dump compara exatamente o que foi copiado.
- **P:** Porque não um servidor próprio para o Metabase? — **R:** Seria outro contentor no mesmo computador, no mesmo disco e na mesma máquina virtual do WSL: não separa a falha. Seria ainda um 5.º serviço, contra o princípio de componentes mínimos. Em produção, sim: um servidor gerido à parte, com as suas cópias.
- **P:** E a palavra-passe da ligação ao DW dentro do `metabase_app`? — **R:** Sem a `METABASE_ENCRYPTION_KEY`, fica em claro no dump. É mais uma razão para o destino ficar fora da nuvem. Em produção, define-se a chave e cifram-se as cópias.

## Gatilhos de revisão

Uma instalação de produção (outro servidor, agendamento, cópia cifrada fora do local, recuperação para um ponto no tempo); fontes que deixem de ser imutáveis; a `METABASE_ENCRYPTION_KEY` definida; mudança de versão principal do PostgreSQL ou do MongoDB; o DW crescer até a impressão ou o restauro de teste deixarem de caber na máquina.

## Referências

`src/utils/copias.py`; `tests/unitarios/test_copias.py`; `tests/test_copias_restauro.py`; `docs/fase7_metabase.md` («Metadados no mesmo servidor do DW» e «Configuração por código»); `docs/auditoria/2026-12-10-auditoria-final.md` (ideias rejeitadas: cópia de segurança fora do servidor e 5.º serviço); Anexo H (tempos); `docs/fase10_microlotes.md` (preparação da demonstração); ADR-0012; ADR-0014; ADR-0018.
