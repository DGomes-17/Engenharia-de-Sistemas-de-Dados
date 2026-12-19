# Fase 10 — Velocidade emulada em micro-lotes (decisão D-02)

> Implementada a 2026-11-10. Decisão D-02 (aprovada pelo grupo a 08/11) e [ADR-0005](decisoes/ADR-0005-carga-incremental-simulada.md).
> Código: `src/main_microlotes.py`. Testes: `tests/test_fase10_microlotes.py`. Metabase: dashboard «Micro-lotes (demonstração da velocidade)».

## 1. O que é e porquê

- **O problema:** o enunciado enquadra o sistema num cenário de big data, e a velocidade é um dos 5 V. Os dados do Visuelle 2.0 são históricos, por isso não chegam em fluxo.
- **A decisão D-02:** emular a velocidade sem infraestrutura nova.
  - O mesmo ETL incremental corre em **micro-lotes de uma semana de negócio**, numa base de demonstração.
  - Mede-se quanto demora cada lote.
- **Alternativas rejeitadas (ADR-0005):**
  - *replay* dos talões para a origem, com o ETL a correr a cada N segundos: altera a importação da origem;
  - Kafka ou Redpanda com Debezium (CDC): 2 a 3 serviços novos e mais memória, perto da entrega;
  - CDC por *trigger* na origem: continua sem fluxo contínuo e altera a origem.

## 2. Como funciona

- **Base separada:** `visuelle_dw_demo`, no servidor do DW.
  - O script recusa o nome do DW e o da origem do `.env`, por isso o DW principal nunca é tocado.
  - A configuração é a do `.env`, só com outro nome de base (`config_demo`).
- **Preparação (`--preparar --inicio AAAA-MM-DD`):**
  - cria a base e aplica o esquema completo (todos os ficheiros de `database/dw/` em `criar_dw.FICHEIROS_SQL`: 13 a 2026-11-10, 16 desde a auditoria final, 18 desde 2026-12-15);
  - dá a leitura ao utilizador do Metabase (`configurar_metabase`);
  - faz a carga inicial das 4 fontes e a análise completa à data de início.
- **Cada micro-lote (`--semanas N`):**
  - a data de referência avança 7 dias;
  - o ETL incremental corre como sempre: dimensões, talões, reposições, relatório e Google Trends, numa transação por fonte, com a janela ]*watermark*, referência[;
  - depois corre a análise pedida: as tendências por omissão; a deteção, a sensibilidade e a previsão só se forem pedidas (`--analise`).
- **Resumo de cada lote:**
  - os *watermarks* antes e depois;
  - por passo, as linhas lidas, carregadas e em quarentena e a duração, lidas de `ctl.execucao`;
  - os alertas novos: produtos que chegaram ao dia 14 nessa semana (se a deteção correu) e alertas por atributo da última semana.
- **As reviews ficam de fora:** a análise não as usa e o MongoDB fica desligado, o que poupa memória.
- **Metabase:**
  - uma 2.ª ligação, à base de demonstração;
  - uma dashboard numa coleção só do administrador;
  - 8 cartões, todos com consultas que já existiam nos dashboards 1, 2 e 6 (data de referência, última semana, produtos avaliados e em alerta, *watermarks*, estado das cargas, *ranking* da última semana, lista de alertas).
  - Os dashboards principais (6 a 2026-11-10; 7 desde a D-12) continuam ligados ao DW principal.

## 3. Como correr

```powershell
python -m src.main_microlotes --preparar --inicio 2019-10-07   # ≈ 9 min a 2026-12-10 (análise completa incluída)
python -m src.metabase.provisionar --demo                      # ligação e dashboard da demonstração (≈ 2 min)
python -m src.main_microlotes --semanas 1                      # um lote: ETL + tendências (≈ 1 min)
python -m src.main_microlotes --semanas 1 --analise tendencias,deteccao   # + deteção precoce (≈ 4 min)
python -m src.main_microlotes --estado                         # watermarks e últimas execuções
python -m src.main_microlotes --preparar --inicio 2019-10-07 --recriar    # apaga SÓ a base de demonstração
```

- **Datas aceites:** segundas-feiras de 2019-02-04 a 2020-02-24. Antes de meados de janeiro de 2019, a deteção e a previsão ainda não têm os cortes de 2019 e falham.
- **Porquê começar a 2019-10-07:** outubro tem lançamentos e alertas. Na semana de 2019-10-28, 71 produtos chegam ao dia 14 e 14 ficam em alerta.
- **Na apresentação:** os lotes anteriores correm antes. Ao vivo corre 1 lote, e a dashboard é atualizada a seguir.
- **Instantâneo para repetir a demonstração** (testado a 2026-12-10). Depois do lote de 2019-10-28 e antes do `provisionar --demo` (o PostgreSQL só copia uma base sem ligações abertas), guarda-se uma cópia da base (3 s, 1 570 MB):
  ```
  docker exec visuelle-postgres_dw-1 psql -U dw -d postgres -c "CREATE DATABASE visuelle_dw_demo_inst TEMPLATE visuelle_dw_demo STRATEGY FILE_COPY;"
  ```
  Para voltar a esse estado (9 s; fecha as ligações abertas à base de demonstração):
  ```
  docker exec visuelle-postgres_dw-1 psql -U dw -d postgres -c "DROP DATABASE visuelle_dw_demo WITH (FORCE);" -c "CREATE DATABASE visuelle_dw_demo TEMPLATE visuelle_dw_demo_inst STRATEGY FILE_COPY;"
  ```

## 4. Resultados medidos (2026-11-10)

> **Nota (2026-12-10):** as medições desta secção são anteriores à D-09 e à D-12. Nessa altura o esquema tinha 13 ficheiros SQL (hoje 17), o Metabase 6 dashboards e 43 cartões (hoje 7 e 47) e o `verificar_fase7` 12 verificações (hoje 13).

Máquina: Windows 11, 31,6 GB de RAM, Docker Desktop, com outros programas abertos.

| Passo | Preparação (2019-10-07) | Lote 2019-10-14 | Lote 2019-10-21 | Lote 2019-10-28 (com deteção) |
|---|---|---|---|---|
| `etl.dimensoes` | 8,3 s | 4,8 s | 6,9 s | 5,1 s |
| `etl.fact_compra` (linhas lidas) | 2 617 730 em 238,7 s | 24 324 em 11,5 s | 23 447 em 8,7 s | 22 177 em 4,4 s |
| `etl.fact_reposicao` | 819 612 em 75,2 s | 15 639 em 3,9 s | 12 686 em 3,7 s | 8 079 em 2,9 s |
| `etl.fact_relatorio_vendas` (lidas / carregadas) | 2 245 847 / 1 075 805 em 133,0 s | 26 976 / 8 992 em 3,7 s | 29 901 / 9 967 em 7,7 s | 31 557 / 10 519 em 4,0 s |
| `etl.fact_interesse_pesquisa` | 20 064 em 6,6 s | 96 em 0,4 s | 96 em 1,4 s | 96 em 0,4 s |
| `analise.tendencias` | 90,9 s | 54,7 s | 48,5 s | 31,8 s |
| `analise.deteccao` | 504,3 s | — | — | 116,9 s |
| `analise.sensibilidade` | 370,7 s | — | — | — |
| `analise.previsao` | 210,8 s | — | — | — |
| **Total** | **1 661 s** | **94,1 s** | **92,5 s** | **182,3 s** |

No relatório, as linhas lidas são as das três tabelas extraídas (vendas, descontos e preços). As carregadas são uma por produto × loja × semana.

Leitura:
- **O ETL de uma semana demora 17 a 28 s.** Lê 62 a 67 mil linhas nas fontes de factos: cerca de 23 mil de talões, 8 a 16 mil de reposições, 27 a 32 mil do relatório e 96 do Google Trends. Com as dimensões, relidas em cada lote, são mais 5 706.
- **A análise é a parte cara:**
  - um lote com as tendências demora cerca de 1,5 min, e com a deteção cerca de 3 min;
  - a sensibilidade e a previsão demoram vários minutos e ficam para o fim da semana, fora dos micro-lotes.
- **A deteção não usa o futuro.** Na semana de 2019-10-28, 71 produtos chegaram ao dia 14.
  - A base de demonstração só tinha dados até 2019-10-28, mas deu exatamente as mesmas previsões do M2 que o DW principal, que tem dados até 2020-02-24: a diferença máxima é 0,0 e os alertas são os mesmos 14.
  - É uma verificação independente das regras anti-fuga (ADR-0009).
- **Tempos variáveis:** na preparação, a deteção demorou 504 s, contra 117 s no lote de 2019-10-28. A causa provável é a cache fria da base logo após a carga inicial, mas não foi medida.

### 4.1 Repetição com o código final (2026-12-10)

A mesma sequência, com as correções da auditoria final (`--preparar --inicio 2019-10-07 --recriar`, `--semanas 2` e `--semanas 1 --analise tendencias,deteccao`), numa máquina com a mesma configuração (Windows 11, 31,6 GB de RAM, Docker Desktop).

| Passo | Preparação (2019-10-07) | Lote 2019-10-14 | Lote 2019-10-21 | Lote 2019-10-28 (com deteção) |
|---|---|---|---|---|
| `etl.dimensoes` | 4,7 s | 3,3 s | 3,1 s | 3,1 s |
| `etl.fact_compra` (linhas lidas) | 2 617 730 em 77,9 s | 24 324 em 3,8 s | 23 447 em 3,6 s | 22 177 em 3,7 s |
| `etl.fact_reposicao` | 819 612 em 20,7 s | 15 639 em 3,1 s | 12 686 em 3,2 s | 8 079 em 2,7 s |
| `etl.fact_relatorio_vendas` (lidas / carregadas) | 2 245 847 / 1 075 805 em 50,0 s | 26 976 / 8 992 em 3,3 s | 29 901 / 9 967 em 3,5 s | 31 557 / 10 519 em 3,3 s |
| `etl.fact_interesse_pesquisa` | 20 064 em 2,0 s | 96 em 0,3 s | 96 em 0,3 s | 96 em 0,4 s |
| `analise.tendencias` | 34,0 s | 24,1 s | 23,9 s | 24,3 s |
| `analise.deteccao` | 160,2 s | — | — | 177,8 s |
| `analise.sensibilidade` | 88,4 s | — | — | — |
| `analise.previsao` | 69,4 s | — | — | — |
| **Total** | **528 s** | **52,6 s** | **52,2 s** | **231,9 s** |

Leitura:
- **O ETL de uma semana demorou 13 a 14 s nos passos registados** (o total do lote inclui ainda cerca de 15 s fora dos passos: arranque e intervalos), e um lote com as tendências cerca de 52 s: menos de metade de 2026-11-10, com as mesmas linhas.
- **A deteção ficou mais lenta** (178 s, contra 117 s): a H-02 ajusta cada modelo mais 5 vezes por corte, para a codificação e o limiar fora da dobra.
- **A prova anti-fuga repete-se com o código final:** na semana de 2019-10-28, 71 produtos chegam ao dia 14 e 14 ficam em alerta do M2, e as 71 previsões são iguais às do DW principal. No lote de 2019-10-28, os alertas por atributo, que são os da última semana terminada (2019-10-21), são *miniskirt* (queda), *frise* (queda) e *satin cotton* (subida).
- **Variabilidade:** as duas medições são de uma só máquina, com cargas diferentes; a diferença na preparação (1 661 s contra 528 s) mostra quanto o estado da máquina pesa.

### 4.2 Semana de pico (P-19, 2026-12-18)

Medição pré-registada (P-19 em `docs/ideias.md`); decisões, verificações, regra aplicada e evidências em
`docs/auditoria/2026-12-14-excelencia/resultados_escala.md` e `docs/auditoria/escala-2026-12-18/`. Mesma máquina
(Windows 11, 31,6 GB de RAM, Docker Desktop 4.73.1), numa cópia do instantâneo (`visuelle_dw_teste_pico`), nunca na
base de demonstração. Cada lote correu no seu processo, com a cache do WSL libertada antes; os 5 lotes avançam de
2019-10-28 até à semana de maior volume (2019-11-25 a 2019-12-01, com a Black Friday).

O que já se sabia: os lotes das secções 4 e 4.1 eram de semanas normais, com 22 a 24 mil talões; a semana de
2019-11-25, com 49 475 talões, já estava identificada no registo (contagem de 2026-12-14), mas nunca tinha passado por
um micro-lote.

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

Desvios: os dois do ponto «Alcance». O primeiro foi declarado antes de medir; o segundo foi encontrado na revisão
cética. Nenhum dos dois muda as leituras: o lote de 2019-11-04 de (i) entra só na mediana dos 4 anteriores (com
qualquer valor nesse lote, o r_tempo fica entre 1,64 e 1,69), e a repetição (i-b) publica-se sem classificação. Cada
passo correu uma vez, como o registo fixa, e nenhum se repetiu.

Na mesma medição, a carga inicial dos factos internos e os incrementos de 4 semanas também foram medidos. O pico de
memória do processo é linear nas linhas lidas, com 477 MB por milhão de talões. Nos incrementos, os talões custam
0,065 s por mil linhas, contra 0,030 s na carga em massa. Os pormenores estão no relatório (§1.4, tabela «Caminho de escala», e Anexo H.8).

## 5. Testes

`tests/test_fase10_microlotes.py`:
- **12 unitários (`unitario`):**
  - o calendário dos lotes;
  - as datas aceites (segunda-feira, dentro do intervalo);
  - as etapas de análise (ordem, «previsão» sem «tendências» recusada);
  - a recusa das bases principais;
  - a dashboard da demonstração: só consultas que já existem, grelha sem sobreposições, fora dos 6 dashboards.
- **4 de integração (`integracao`, `lento`, cerca de 9 min),** numa base temporária `visuelle_dw_teste_microlotes`, com a preparação a 2019-02-04 (só as tendências) e 2 lotes:
  - os *watermarks* avançam uma semana por lote e nunca passam a data de referência;
  - não há factos com datas a partir da referência;
  - cada passo de cada lote tem uma execução «sucesso»;
  - repetir o último lote não muda os factos nem os *watermarks*;
  - o DW principal fica igual (execuções e factos).

Resultados em «Verificação», no fim deste documento.

## 6. Limitações

- **Não é *streaming* nem CDC.** A latência é de minutos por semana de negócio, não de segundos. Para a ZAZA chega, porque as decisões de reposição são semanais.
- **Custos fixos por lote:**
  - o ETL relê as dimensões completas (5 706 registos) e o CSV do Google Trends inteiro (220 semanas × 96 termos), cerca de 5 s;
  - a análise recalcula sobre todo o histórico, porque não é incremental.
- **Espaço:** a base de demonstração ocupa cerca de 1,6 GB.
- **Medições de uma só máquina,** com outros programas abertos.
- **Agendamento não exercitado:** a tarefa semanal (§8) mostra-se e regista-se por um comando, mas o registo real no Agendador e no cron não foi exercitado, e o aviso de falhas é passivo.

## 7. Evolução para produção

- **CDC com Debezium:** o Debezium lê o *log* de transações (WAL) da origem e publica cada alteração num tópico Kafka por tabela.
- **Consumidor:** grava na `raw` com as mesmas regras de hoje: uma transação por lote e idempotência pela chave natural.
- **Watermark:** passa a ser a posição no *log*.
- **O que não muda:** o modelo de dados (raw → stg → dw) e as regras de qualidade.
- **Custo estimado (não medido):** 2 a 3 serviços novos e 2 a 3 GB de RAM.

## 8. Agendamento semanal e aviso de falhas (RO7, 2026-12-15)

[ADR-0025](decisoes/ADR-0025-operacao-agendamento-falhas-monitorizacao.md). O micro-lote semanal pode correr sozinho, pelo agendador do sistema operativo, sem orquestrador:

```powershell
python -m src.agendamento                    # mostra a tarefa desta plataforma (segunda-feira às 06:00), sem registar nada
python -m src.agendamento --plataforma linux # mostra a linha do cron
python -m src.agendamento --registar         # regista (ou substitui) a tarefa: micro-lote de uma semana em visuelle_dw_demo
python -m src.agendamento --remover          # apaga a tarefa (não é erro se não existir)
python -m src.agendamento --verificar        # 0 = nada a rever; 3 = execuções a rever; 1 = DW inacessível
```

- **Windows:** `Register-ScheduledTask` com um gatilho semanal e a pasta de trabalho na raiz do projeto (o `python -m src...` precisa dela). **Linux:** uma linha no crontab, marcada com o nome da tarefa, que escreve a saída e o código de saída em `zaza_microlotes.log`.
- **Recusas:** o DW principal (já está no fim do período) e o instantâneo `visuelle_dw_demo_inst`, que serve para repor a demonstração.
- **Aviso de falhas, passivo:** o código de saída do lote (0 sucesso, 2 recusado, 1 erro); o cartão «Aviso: execuções a rever» do dashboard 6 (`dw.vw_execucoes_falhadas`: falhas sem sucesso posterior da mesma etapa e execuções presas há mais de 2 h); e o código 3 de `--verificar`. Sem e-mail: o RO7 fica parcial. A 2026-12-15, `--verificar` dá 0 na base de demonstração e no DW principal.
- **Limites:** com o Docker parado nada chega à base, e o aviso só existe fora dela; a tarefa do Windows só corre com a sessão iniciada e o Docker Desktop ativo; depois de 2020-02-24, cada lote é recusado (código 2). **Antes da apresentação, confirmar que a tarefa não está registada:** uma tarefa esquecida avançava a base de demonstração.
- **Script 18:** aplicado à base de demonstração e ao instantâneo a 2026-12-15, por isso o lote ao vivo não imprime a linha «Esquema … atualizado». Os testes estão em `tests/unitarios/test_agendamento.py` (com o `subprocess` substituído: nada é registado) e em `tests/test_operacao_monitorizacao.py` (base temporária).

## Verificação

| Comando | Resultado |
|---|---|
| `python -m pytest tests/test_fase10_microlotes.py` | 16 passed em 545 s (12 unitários e 4 de integração; a base temporária é apagada no fim) |
| `python -m src.utils.verificar_fase7` e `verificar_fase5` | 12/12 e 18/18 |
| `python -m pytest tests/test_fase7_metabase.py` | 32 passed (depois da 2.ª ligação e da coleção da demonstração) |
| `python -m src.metabase.provisionar --demo` | 8 cartões, todos com dados |
| `python -m src.metabase.provisionar` | 6 dashboards, todos os cartões com dados |
| previsões do M2 na semana de 2019-10-28, demonstração vs DW principal | 71 produtos, diferença máxima 0,0, 14 alertas em ambas (repetido a 2026-12-10 com o código final: igual) |
| `python -m src.metabase.provisionar --demo` (2026-12-10) | 111 s; 8 cartões com dados (353 produtos em alerta na lista) |
| reposição a partir do instantâneo (2026-12-10) | 9 s; a base volta ao estado de 2019-10-28 |
