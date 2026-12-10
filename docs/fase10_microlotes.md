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
  - cria a base e aplica o esquema completo (todos os ficheiros de `database/dw/` em `criar_dw.FICHEIROS_SQL`: 13 a 2026-11-10, 16 desde a auditoria final);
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
python -m src.main_microlotes --preparar --inicio 2019-10-07   # ≈ 28 min nesta máquina (análise completa incluída)
python -m src.metabase.provisionar --demo                      # ligação e dashboard da demonstração
python -m src.main_microlotes --semanas 1                      # um lote: ETL + tendências (≈ 1,5 min)
python -m src.main_microlotes --semanas 1 --analise tendencias,deteccao   # + deteção precoce (≈ 3 min)
python -m src.main_microlotes --estado                         # watermarks e últimas execuções
python -m src.main_microlotes --preparar --inicio 2019-10-07 --recriar    # apaga SÓ a base de demonstração
```

- **Datas aceites:** segundas-feiras de 2019-02-04 a 2020-02-24. Antes de meados de janeiro de 2019, a deteção e a previsão ainda não têm os cortes de 2019 e falham.
- **Porquê começar a 2019-10-07:** outubro tem lançamentos e alertas. Na semana de 2019-10-28, 71 produtos chegam ao dia 14 e 14 ficam em alerta.
- **Na apresentação:** os lotes anteriores correm antes. Ao vivo corre 1 lote, e a dashboard é atualizada a seguir.

## 4. Resultados medidos (2026-11-10)

> **Nota (2026-12-10):** as medições desta secção são anteriores à D-09 e à D-12. Nessa altura o esquema tinha 13 ficheiros SQL (hoje 16), o Metabase 6 dashboards e 43 cartões (hoje 7 e 47) e o `verificar_fase7` 12 verificações (hoje 13).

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

## 7. Evolução para produção

- **CDC com Debezium:** o Debezium lê o *log* de transações (WAL) da origem e publica cada alteração num tópico Kafka por tabela.
- **Consumidor:** grava na `raw` com as mesmas regras de hoje: uma transação por lote e idempotência pela chave natural.
- **Watermark:** passa a ser a posição no *log*.
- **O que não muda:** o modelo de dados (raw → stg → dw) e as regras de qualidade.
- **Custo estimado (não medido):** 2 a 3 serviços novos e 2 a 3 GB de RAM.

## Verificação

| Comando | Resultado |
|---|---|
| `python -m pytest tests/test_fase10_microlotes.py` | 16 passed em 545 s (12 unitários e 4 de integração; a base temporária é apagada no fim) |
| `python -m src.utils.verificar_fase7` e `verificar_fase5` | 12/12 e 18/18 |
| `python -m pytest tests/test_fase7_metabase.py` | 32 passed (depois da 2.ª ligação e da coleção da demonstração) |
| `python -m src.metabase.provisionar --demo` | 8 cartões, todos com dados |
| `python -m src.metabase.provisionar` | 6 dashboards, todos os cartões com dados |
| previsões do M2 na semana de 2019-10-28, demonstração vs DW principal | 71 produtos, diferença máxima 0,0, 14 alertas em ambas |
