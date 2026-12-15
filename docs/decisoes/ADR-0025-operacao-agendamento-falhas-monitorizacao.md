# ADR-0025 — Operação: agendamento semanal, aviso de falhas e monitorização retrospetiva dos modelos

**Estado:** Aceite a 2026-12-14 (programa de excelência, itens C01, C02, E28 e E29) · **Decisores:** o grupo · **Relação:** completa em parte o RO7 e o RM7; não muda a rejeição do orquestrador no ADR-0018; usa os micro-lotes do ADR-0005 e a vista loja × semana do ADR-0020; a monitorização segue o pré-registo P-08 (`docs/ideias.md`)

## Contexto

O RO7 (agendar as cargas e as análises semanais e notificar as falhas) e o RM7 (monitorizar o desempenho dos modelos) eram requisitos Could, classificados como propostas para produção. No sistema entregue a 11/12:
- a execução era manual. Uma falha via-se nos códigos de saída dos comandos (0 sucesso, 2 recusado, 1 erro), em `ctl.execucao` e `ctl.erro` e no cartão «Execuções com falha» do dashboard 6, que conta todo o histórico, incluindo as falhas já resolvidas;
- nenhum cartão mostrava o desempenho recente dos modelos por atributo: o dashboard 4 agrega as origens em dois períodos.

As restrições são as do projeto:
- os dados são históricos. O DW principal já está na referência máxima (2020-02-24), e só a base de demonstração tem semanas por carregar (17, de 2019-10-28 a 2020-02-24);
- não há servidor de correio nem canal de mensagens, e os metadados do Metabase estão no mesmo servidor do DW;
- o nível atributo só guarda previsões com o alvo já observado (`previsao.py`), e o *upsert* reescreve as previsões em cada execução. Não há previsões prospetivas para comparar mais tarde.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Comando sem dependências (`src/agendamento.py`) que mostra por omissão e regista só com `--registar` a tarefa semanal (Register-ScheduledTask no Windows, cron no Linux); vista `dw.vw_execucoes_falhadas` com um cartão de aviso no dashboard 6 e o código de saída de `--verificar`; vista retrospetiva `dw.vw_monitorizacao_modelo` com um cartão no dashboard 4** — *escolhida* | sem serviços novos; reutiliza o micro-lote e o `ctl` que já existem; tudo testável com dados sintéticos | aviso passivo; cadência semanal só sobre dados históricos; monitorização só retrospetiva; contagens publicadas mudam (cartões, vistas, scripts) |
| B. Orquestrador (Airflow, Prefect ou Dagster) | agendamento, novas tentativas, histórico e alertas num só sítio | mais um serviço e outra base de metadados para um lote por semana; disputa CPU e memória com o Metabase em 8 GB; já rejeitado no ADR-0018 |
| C. Notificação ativa: e-mail (Mailpit ou SMTP) ou alerta do Metabase | o aviso chega sem ninguém abrir o dashboard | precisa de um canal que não existe; um 5.º serviço, rejeitado na auditoria final |
| D. Monitorização prospetiva: guardar as previsões com alvo futuro numa tabela só de acréscimo e decidir o retreino por regra | é o que um sistema em produção precisa | obriga a mudar `previsao.py`, a criar uma tabela e a reexecutar a análise: mudam números, execuções e o instantâneo da demonstração |
| E. Só documentar: resposta oral com as linhas do agendador e onde se vê hoje uma falha | sem código nem contagens novas | o RO7 e o RM7 continuam só no papel |
| Não fazer | — | a operação continua manual, e o desempenho recente dos modelos só se vê no relatório |

## Decisão e trade-off

Opção A: a menor peça que torna a operação visível sem acrescentar um serviço. Fica de fora a notificação ativa e a monitorização prospetiva, que precisam de infraestrutura e de dados que não temos.

- **Agendamento.** A tarefa corre `python -m src.main_microlotes --semanas 1 --base visuelle_dw_demo` à segunda-feira às 06:00. No Windows, `Register-ScheduledTask` com `-WorkingDirectory` na raiz do projeto, porque o `-m src` precisa dela e o `schtasks /TR` não a define. No Linux, uma linha do cron marcada com o nome da tarefa, para a poder substituir ou remover. O comando mostra por omissão e só regista com `--registar`; registar de novo substitui a tarefa e remover uma tarefa que não existe não é erro, nas duas plataformas. Recusa bases que não sejam de demonstração e o instantâneo usado para repor a demonstração (`visuelle_dw_demo_inst`). Sem o `crontab` ou o `powershell.exe` na máquina, sai com 1 e uma linha de erro.
- **Aviso de falhas.** `dw.vw_execucoes_falhadas` junta as execuções com falha sem sucesso posterior da mesma etapa e as que estão «em curso» há mais de **2 h**. As 2 h são o limiar do procedimento «Execuções presas» do README. A etapa mais longa medida (a deteção na preparação dos micro-lotes, 504 s) fica muito abaixo, por isso uma execução em curso há mais de 2 h já não está a correr. A vista mostra só o tipo do erro, sem mensagens nem parâmetros, como as outras vistas do Metabase. O aviso aparece em três sítios: no código de saída do micro-lote, que o Agendador do Windows guarda e que a linha do cron escreve no registo (o cron, por si, não o guarda); no cartão «Aviso: execuções a rever» do dashboard 6; e no `python -m src.agendamento --verificar`, que sai com 3 quando há execuções a rever e com 1 quando o DW não responde. Ficou de fora o critério «último sucesso há mais tempo do que a cadência» (execução atrasada): no DW principal, que já está no fim do período, e na base de demonstração sem a tarefa registada, daria sempre o aviso.
- **Monitorização (RM7).** A vista `dw.vw_monitorizacao_modelo` segue a regra pré-registada na P-08 (`docs/ideias.md`, 2026-12-14). Para cada tipo × modelo × horizonte do nível atributo, cada janela de 4 origens consecutivas com alvo observado tem o MAE do modelo e o do sazonal ingénuo (A_B0_PURO) nas mesmas linhas: a soma dos erros de todas as linhas a dividir pelo número de linhas. Marca «deriva» quando o primeiro é maior ou igual ao segundo, sem margem. Só há janelas completas: as 3 primeiras origens de cada série não fecham nenhuma. Cada janela tem também o período (2019, transição ou o período seguinte, com a fronteira de 2019-12-16 da avaliação publicada) e a data em que o alerta podia ser dado. O cartão do dashboard 4 mostra a última janela de cada série e só escreve «deriva» nas séries do grupo A da P-08, em que o modelo batia a referência nas origens de 2019 com IC 95% > 0 (lido de `dw.vw_comparacao_modelos`; no DW principal coincide com a lista fixada na P-08, e numa base com outra execução, como a de demonstração, segue a comparação dessa base; a leitura publicada usa sempre a lista fixa da P-08); nas outras escreve «não bate (sem ganho claro em 2019)», porque a P-08 diz que esses alertas não são deriva. A regra e a janela foram fixadas antes de se calcular qualquer janela, mas já sabíamos o resultado agregado do período seguinte e quantas origens tem (8, 5 e 1 a 1, 4 e 8 semanas), por isso a marca lê-se só como descrição. A regra mede a perda de vantagem face à referência, não a mudança face ao desempenho anterior do próprio modelo. Por isso, na cor e no tecido a 4 semanas, onde o momentum já não batia a referência em 2019, a marca não quer dizer que algo mudou. A decisão associada é «rever o modelo ou voltar à referência», não «retreinar», porque o retreino já é periódico (reajuste mensal das regressões e ETS em cada origem).
- **Dashboards (E28, E29).** Fazem parte da mesma ronda porque mudam as mesmas contagens. A tabela do dashboard 1 passa a ordenar pelo alerta, porque o momentum pode ficar inflacionado no fim da série. Cada dashboard ganha um bloco «Como usar» (pergunta → ação → limite) com números já publicados. A vista loja × semana ganha a coluna `produtos_vendidos_em_alerta`, redefinida no script 18 porque o 15 já está aplicado (ETL-09).

## Consequências

- **Mais fácil:**
  - registar a tarefa semanal com um comando, nas duas plataformas, e removê-la antes da apresentação;
  - ver num cartão se há algo a rever, sem contar falhas já resolvidas;
  - um monitor externo pode usar o código de saída de `--verificar`;
  - ver num cartão se cada modelo ainda bate o sazonal ingénuo nas últimas origens.
- **Mais difícil:**
  - o DW principal precisa de `criar_dw --atualizar` (aplica o 18), de `configurar_metabase` (17 objetos de leitura em vez de 15) e de `provisionar` (49 cartões em vez de 47);
  - na base de demonstração, o 1.º micro-lote depois desta mudança aplica o 18 e imprime uma linha a mais («Esquema … atualizado»). Para a saída ao vivo ficar igual ao roteiro, convém repor a base, aplicar o 18 e refazer o instantâneo;
  - mudam contagens publicadas: 47 → 49 cartões, 15 → 17 objetos do `metabase_leitura`, 17 → 18 scripts SQL e 9 → 11 vistas no DW. O RO7 e o RM7 passam de «não implementados» a «parciais», e os totais de requisitos de 30/2/3 a 30/4/1.
- **Dívida aceite:**
  - o aviso é passivo: não há e-mail nem mensagem;
  - com o DW ou o Docker parados nada chega a `ctl.execucao` nem ao Metabase. O aviso dessa falha só existe fora da base: no código de saída do micro-lote ou no 1 de `--verificar`, se o DW ainda estiver parado nessa altura. Se o DW voltar antes, `--verificar` diz «nada a rever», porque uma execução que não chegou a escrever no DW não fica na vista; resta o último resultado no Agendador ou o registo do cron;
  - por omissão, a tarefa do Windows só corre com o utilizador com sessão iniciada e precisa do Docker Desktop ativo;
  - depois de 2020-02-24, cada micro-lote agendado é recusado (código 2). A tarefa tem de ser removida;
  - a monitorização é retrospetiva e assenta em poucas origens no fim da série (8, 5 e 1 origens a 1, 4 e 8 semanas depois de 2019-12-23). Não é interpretável estatisticamente. A leitura no DW principal segue as hipóteses e a regra de leitura da P-08, e os resultados publicam-se como lá está escrito, sejam quais forem.

## Validação

- **Testes vistos primeiro a falhar e depois a passar:**
  - `tests/unitarios/test_agendamento.py` (23 testes): o comando do Windows com espaços, «º» e aspas, a pasta de trabalho e o gatilho semanal; a linha do cron com aspas, o `%` escapado e o código de saída escrito no registo; a substituição idempotente da linha no crontab e o registo e a remoção idempotentes no Windows (`-Force` e a remoção só se a tarefa existir); `--registar` e `--remover` com o `subprocess` substituído; `--verificar` com os códigos 0, 3 e 1, e a indicação de como aplicar o 18 à base verificada quando a vista não existe; a recusa do instantâneo da demonstração; o erro claro sem o `crontab` ou o `powershell.exe`; um `crontab -l` que falha por outra razão que não a falta de crontab não leva a escrever um crontab novo (apagava as outras linhas); e, só no Windows, os dois comandos sem erros no analisador do PowerShell (nada é executado; é uma guarda, que passou antes e depois da correção do registo idempotente);
  - `tests/test_operacao_monitorizacao.py` (12 testes): numa base temporária `visuelle_dw_teste_operacao_vistas`, com o esquema 01–18 e dados sintéticos, as falhas resolvidas, por resolver e presas; a vista do RM7 igual a um recálculo em pandas da regra da P-08 (tolerância 1e-9): só janelas completas, o período de cada janela (as origens sintéticas atravessam 2019-12-16), a data do alerta e a execução, incluindo uma origem sem referência, uma origem sem alvo observado, um empate e uma série com só 3 origens; o rótulo do cartão (deriva só no grupo A da P-08); a coluna nova da vista loja × semana; e as 49 consultas a correr contra o esquema completo, com as alteradas a dar o resultado esperado;
  - `tests/test_fase7_metabase.py`: 7 testes novos de especificação (ordem pelo alerta, aviso do fim da série, blocos «Como usar» com os números publicados, coluna do top-10%, defeitos visuais e os 2 cartões).
- **Sintaxe do comando do Windows:** validada com o analisador do PowerShell (também num teste unitário), com o gatilho (`MSFT_TaskWeeklyTrigger`) e a ação construídos sem registar nenhuma tarefa. A linha do cron foi ensaiada num `sh` com um comando no lugar do micro-lote: o registo recebe a saída e o código de saída. O registo real da tarefa não foi exercitado em nenhuma das plataformas.
- **Por correr com as bases principais (coordenação):** os testes de integração novos da Fase 7 (os «Sim» da lista igual aos 128 verdadeiros positivos, o 1.º atributo da tabela com alerta, os 673 e 272 do texto, o aviso igual à vista, 18 linhas por tipo no cartão da monitorização), os testes da P-08 com o DW principal em `tests/test_operacao_monitorizacao_dw.py` (a vista igual ao recálculo em pandas; 2 538, 102 e 84 janelas; as somas por origem, juntas por período, iguais ao `mae` e ao `mae_b0_puro` de `ml.comparacao_atributo`), que falham até o 18 ser aplicado (o recálculo foi visto a passar numa base temporária com os dados sintéticos), o `verificar_fase7` (10 vistas, 49 cartões) e o `provisionar` com todos os cartões com dados.

## Como explicar ao professor

Em produção, a carga semanal não pode depender de alguém se lembrar de a correr, e uma falha tem de se ver sem abrir a base. Não pusemos um orquestrador, porque para um lote por semana era mais um serviço a manter. Usámos o agendador do sistema operativo: um comando nosso mostra a linha do Agendador do Windows ou do cron e só a regista quando se pede. As falhas já ficavam registadas no controlo das execuções. Juntámos uma vista com o que está por resolver, um cartão no dashboard da qualidade e um código de saída para um monitor externo. Para os modelos, um cartão mostra, nas últimas 4 origens, se cada modelo ainda bate o sazonal ingénuo. É uma monitorização só retrospetiva e sem e-mail, e é isso que dizemos.

## Perguntas prováveis do júri

- **P:** Porque não usaram Airflow ou Prefect? — **R:** Para um lote por semana, um orquestrador é mais um serviço e outra base de metadados a disputar memória com o Metabase. O agendador do sistema operativo chega. Se houvesse várias cadeias com dependências entre si, ou novas tentativas automáticas, já compensava.
- **P:** Isso é notificação de falhas? — **R:** É um aviso passivo: o código de saída, um cartão e um comando de verificação. Notificação ativa, por e-mail ou mensagem, precisa de um canal que o projeto não tem. Por isso o RO7 fica parcial.
- **P:** E se o Docker estiver parado? — **R:** Aí nada chega à base nem ao Metabase. O aviso tem de vir de fora: do código de saída do micro-lote, que fica no Agendador ou no registo do cron, ou do código 1 do `--verificar`, se o DW ainda estiver parado quando se verifica.
- **P:** A vossa «deriva» mede o quê? — **R:** Mede se o modelo deixou de bater o sazonal ingénuo numa janela de 4 origens seguidas; o cartão mostra a última. Só lhe chamamos deriva quando o modelo batia a referência em 2019 com IC > 0; nas outras séries, a marca diz só que o modelo não bate a referência, o que já acontecia em 2019. Não é um teste estatístico nem compara o modelo com o seu passado. A ação é rever o modelo ou voltar à referência, e não retreinar, porque o retreino já é periódico.
- **P:** Porquê 4 origens e 2 horas? — **R:** As 4 origens são um mês de origens semanais. Ficaram fixadas, com a regra, no pré-registo P-08, antes de se calcular qualquer janela, mas já conhecíamos o resultado agregado do período seguinte: por isso a marca lê-se só como descrição. As 2 horas são o limiar que o README já usava para as execuções presas, muito acima da etapa mais longa medida (504 s).
- **P:** Vão correr a tarefa agendada na apresentação? — **R:** Não. Mostramos o comando sem o registar e o cartão de aviso. Uma tarefa esquecida avançava a base de demonstração.

## Gatilhos de revisão

- Um canal de mensagens ou um servidor de correio disponível (notificação ativa).
- Mais do que um lote por semana, dependências entre cadeias ou necessidade de novas tentativas automáticas (orquestrador).
- Dados posteriores a 2020-02 ou previsões por atributo com alvo futuro guardadas sem reescrita (monitorização prospetiva e regra de retreino).
- Uma regra de deriva face ao desempenho anterior do próprio modelo, pré-registada.

## Referências

`database/dw/18_operacao_monitorizacao_e_lojas.sql`; `src/agendamento.py`; `database/queries/01_tendencias_atributo.sql`, `02_deteccao_precoce.sql`, `04_avaliacao_modelos.sql`, `06_qualidade_dados.sql` e `07_lojas.sql`; `src/metabase/dashboards.py`; `src/metabase/__init__.py` (`OBJETOS_LEITURA`); `src/utils/verificar_fase7.py`; `tests/unitarios/test_agendamento.py`; `tests/test_operacao_monitorizacao.py`; `tests/test_fase7_metabase.py`; ADR-0005, ADR-0018 e ADR-0020; P-08 em `docs/ideias.md`; README, «Execuções presas».
