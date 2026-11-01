# Fase 3 — ETL dos factos internos com carga incremental simulada

**Estado:** ✅ concluída a 31/10/2026. No computador do grupo, 114 passed; a correção dos avisos do pandas (I39) foi confirmada num ambiente com as mesmas versões (pandas 3.1.0), sem avisos. Na Fase 4 foram adaptados mais 3 testes desta fase (ver `fase4_google_trends.md` §9).

## 1. Objetivo

Carregar no DW os três factos que vêm do sistema operacional simulado (`visuelle_origem`):

- talões de clientes fidelizados → `dw.fact_compra`;
- reposições → `dw.fact_reposicao`;
- relatório de vendas com descontos → `dw.fact_relatorio_vendas`.

A carga é **incremental simulada** (decisão D6): é feita por data de negócio, com um watermark por fonte e uma data de referência que simula o dia em que o ETL corre. **Não é CDC**: as fontes são históricas e só crescem, sem atualizações nem eliminações para capturar.

Restrições, todas testadas:

- `visuelle_origem` só é lida (`SET TRANSACTION READ ONLY`);
- nenhuma informação posterior à data de referência entra no DW;
- as cargas são idempotentes;
- o watermark só avança se a carga correr bem;
- os talões e o relatório de vendas **nunca se somam**.

## 2. Ficheiros

| Ficheiro | Novo/alterado | Função |
|---|---|---|
| `database/dw/06_factos_internos.sql` | novo | `raw`/`stg` das 3 fontes, os 3 factos, a quarentena com identidade estável, o watermark com data de referência e a migração da quarentena da Fase 2 |
| `src/bootstrap/criar_dw.py` | alterado | `--atualizar` aplica só os ficheiros SQL ainda não aplicados, registados em `ctl.script_sql`; a criação nova aplica 01–06 |
| `src/etl/extratores/extract_origem.py` | alterado | extração por janela `]watermark, referência[` com `COPY ... TO STDOUT` numa transação só de leitura |
| `src/etl/transforms/validacoes.py` | novo | constantes e estruturas das regras de qualidade (Q01–Q06), semana ISO e agregação por semana |
| `src/etl/transforms/transform_compras.py` | novo | Q03 (duplicado), Q05 (cliente anómalo), cliente 0 e Q06 |
| `src/etl/transforms/transform_reposicoes.py` | novo | grão produto × loja × semana; Q04 (soma) e Q06; verifica a coerência ISO |
| `src/etl/transforms/transform_relatorio.py` | novo | junção de vendas, desconto e preço; Q01 (negativos) e Q02 (desconto) |
| `src/etl/loaders/loader.py` | alterado | `carregar_facto` (idempotente), `registos_sem_dimensao` (Q08), `copiar_raw_versionado` e `carga_em_massa` |
| `src/utils/controlo.py` | alterado | watermark com data de referência, nunca recua e aceita fontes ainda sem dados |
| `src/utils/quarentena.py` | alterado | um registo por (regra, fonte, chave) e uma deteção por execução em `ctl.quarentena_detecao` |
| `src/main_etl.py` | alterado | etapa `factos_internos`, `--modo inicial\|incremental`, recusa de modos inválidos, uma transação por fonte |
| `tests/test_fase3_factos.py` | novo | testes de aceitação da Fase 3 (§8) |
| `tests/test_fase2_dw.py`, `pytest.ini` | alterados | adaptação aos objetos novos (§9) e marcador `completo` |
| `docs/diagramas/modelo_dw_fase3.mmd` / `.png` | novo | diagrama dos factos internos |

## 3. Fluxo de uma carga

```
python -m src.main_etl --etapa factos_internos --modo inicial|incremental --data-referencia AAAA-MM-DD

0. verificação prévia (só leitura): o modo é compatível com o estado? (senão: CARGA RECUSADA, nada alterado)
1. etapa dimensoes à mesma data de referência (data_lancamento_ref à data; produtos novos)
2. para cada fonte — UMA transação no DW:
     bloqueio da fonte (advisory lock) + leitura do watermark (FOR UPDATE)
     extração na origem, só leitura:   janela ]watermark, referência[
     raw:  incremento extraído (+ versões novas dos dados estáticos)
     transformação + regras de qualidade (pandas, sem acesso a bases)
     stg:  TRUNCATE + COPY
     quarentena: problemas Q01–Q06 + Q08 (chaves sem dimensão)
     facto: INSERT ... ON CONFLICT (chave de grão) DO UPDATE ... WHERE algo mudou
     watermark: avança para a maior data de negócio extraída e para a data de referência
   COMMIT  (qualquer erro → ROLLBACK de tudo; execução 'falha' + ctl.erro; watermark não avança)
```

### Disponibilidade e janela incremental

| Fonte | Disponível na referência `ref` se | Janela incremental | Watermark guardado |
|---|---|---|---|
| `compra_cliente` | `data_hora < ref` | `data_hora > watermark` | maior `data_hora` carregada |
| `reposicao` | `semana_inicio + 7 ≤ ref` (semana terminada) | `semana_inicio > watermark` | maior `semana_inicio` carregada |
| `venda_semanal_relatorio` + `desconto_semanal` | `semana_inicio + 7 ≤ ref` | `semana_inicio > watermark` | maior `semana_inicio` carregada |

Como a data de referência nunca recua (é testado e recusado), todas as linhas com data ≤ watermark já estavam disponíveis na carga anterior. A janela não perde nem repete linhas.

Uma referência a meio da semana não carrega a semana corrente das fontes semanais, mas carrega os talões até à véspera. O watermark guarda também a data de referência (`ctl.watermark.data_referencia`). Se uma fonte ainda não tinha dados na carga inicial, `ultima_data_negocio` fica `NULL`.

### Modos

| Modo | Aceite quando | Recusado quando |
|---|---|---|
| `inicial` | nenhuma das 3 fontes tem watermark e os factos estão vazios | já há carga → "use `--modo incremental`" |
| `incremental` | as 3 fontes têm watermark e a referência é ≥ à última | sem carga inicial, ou referência a recuar |
| `inicial` (retoma, I75) | uma carga inicial anterior foi interrompida: as fontes concluídas têm watermark com a **mesma** referência e as restantes não têm watermark e têm o facto vazio. As concluídas são ignoradas (não são reprocessadas) e as restantes são carregadas | as 3 fontes já concluídas; uma fonte com dados sem watermark; uma fonte com outra data de referência |

Uma recusa não escreve nada, nem sequer em `ctl.execucao`, e o processo termina com o código 2.

## 4. Factos

| Facto | Grão (chave primária) | Medidas | Indicadores | Dimensões |
|---|---|---|---|---|
| `fact_compra` | linha de talão (`linha_id`) | `unidades_fidelizadas` | `cliente_anomalo` (Q05), `cliente_desconhecido` (cliente 0), `fora_periodo` (Q06) | data, produto, loja; `cliente_id` e `linha_id` degenerados; `data_hora` |
| `fact_reposicao` | produto × loja × semana ISO (`data_key` = segunda-feira) | `unidades_repostas`, `n_linhas_origem` | `chave_duplicada` (Q04), `fora_periodo` (Q06) | data, produto, loja |
| `fact_relatorio_vendas` | produto × loja × semana do ciclo (0–11) | `unidades_reportadas` (líquidas), `unidades_reportadas_validas` = max(0, u) | `unidades_negativas` (Q01), `desconto_em_falta` (Q02) | data (início da semana), produto, loja; `desconto` e `preco_normalizado` (só descritivos) |

Todos os factos guardam `execucao_id` para a linhagem. Os três têm chaves estrangeiras para `dim_data`, `dim_produto`, `dim_loja` e `ctl.execucao`, e `CHECK` de coerência entre as medidas e os indicadores (por exemplo, `unidades_reportadas_validas = greatest(unidades_reportadas, 0)`).

### Talões e relatório nunca se somam

`customer_data.csv` (talões de clientes fidelizados) e `sales.csv` (relatório de um subconjunto de pares) sobrepõem-se em cerca de 84% das unidades nos pares comuns. Por isso:

- as medidas têm **nomes distintos** (`unidades_fidelizadas` e `unidades_reportadas`); nenhum facto tem uma medida genérica `unidades`;
- os comentários das tabelas avisam que nenhum facto representa o total de vendas;
- não existe nenhuma vista que combine os dois, e um teste verifica as duas coisas.

### Regra anti-fuga (C1)

Não se extraem `release_date` nem `total_reposto_reportado`, de `lancamento_produto_loja`. O preço normalizado e o desconto ficam no facto como **só descritivos**: existem apenas para o subconjunto de `sales.csv` e nunca podem ser variáveis de modelos.

## 5. Regras de qualidade e quarentena

| Regra | Fonte | Ação | Tratamento | Registo na quarentena (chave estável) |
|---|---|---|---|---|
| Q01 | relatório | sinalizar | mantém as unidades líquidas; válidas = 0; indicador | um por semana negativa (`produto\|loja\|semana_ciclo`) |
| Q02 | desconto | sinalizar | `NULL` + indicador (em falta ou fora de [0, 1)) | um por semana (`produto\|loja\|semana_ciclo`) |
| Q03 | talões | rejeitar | fica a 1.ª linha; as cópias não entram no facto | um por linha rejeitada (`linha_id`), com `duplicado_de` |
| Q04 | reposições | corrigir | soma das quantidades no grão | um por chave (`produto\|loja\|AAAA-Wss`), com as linhas de origem |
| Q05 | talões | sinalizar | indicador `cliente_anomalo` | **um por cliente** (`cliente_id`); o detalhe de cada deteção (linhas, unidades, datas) fica no histórico |
| Q06 | talões, reposições | sinalizar | indicador `fora_periodo` (data ≥ 2020-02-24) | **um por semana** (`AAAA-MM-DD`), com o detalhe por deteção |
| Q07 | produto | sinalizar | membros -1 de `dim_atributo` (Fase 2) | um por produto |
| Q08 | todas | rejeitar | produto, loja ou data sem dimensão: não entra (junção) | um por registo; 0 casos na origem atual |

Q05 e Q06 afetam dezenas de milhares de linhas: o indicador fica em cada linha do facto e a quarentena guarda um registo agregado.

**Clientes anómalos (Q05):** 170903, 171118 e 171119. São 55 909 linhas de talão, todas em quatro a seis dias entre novembro de 2017 e janeiro de 2018, identificadas na análise exploratória.

### Identidade estável e histórico (decisão I29)

| Antes (Fase 2) | Agora |
|---|---|
| Um registo por (problema, execução): os 222 produtos Q07 eram repetidos em cada execução | Um registo por **(regra, fonte, chave)** em `ctl.quarentena` (índice único), com o registo original da 1.ª deteção, `execucao_id` (1.ª deteção) e `ultima_execucao_id` / `ultima_detecao_em` |
| — | `ctl.quarentena_detecao`: uma linha por (problema, execução que o detetou), com o detalhe dessa deteção |

O estado de resolução (`resolvido`, `resolucao`) mantém-se no problema. Uma deteção nova de um problema já resolvido fica no histórico.

**Migração:** ao aplicar o `06` a um DW da Fase 2, os 444 registos Q07 (2 execuções × 222) passam a 222 problemas com 444 deteções. Nenhum dado se perde e nenhum ficheiro é apagado.

## 6. Camadas `raw` e `stg`

- **Incrementos das fontes transacionais** (`raw.compra_cliente`, `raw.reposicao`, `raw.venda_semanal_relatorio`, `raw.desconto_semanal`): cada execução guarda só o que extraiu. Uma reexecução à mesma referência grava 0 linhas.
- **Dados estáticos** (`raw.produto`, `raw.loja`, `raw.produto_marco`, `raw.lancamento_produto_loja`): só se grava uma linha quando a chave é nova ou algum valor mudou desde a última versão (decisão I31). As cópias por execução gravadas na Fase 2 ficam como histórico.
- **`stg`** (`compra_cliente`, `reposicao`, `relatorio_vendas`): `UNLOGGED`, com `TRUNCATE` no início de cada carga.

## 7. Resultados da carga à data de referência 2020-02-24 (ambiente de desenvolvimento)

`python -m src.bootstrap.criar_dw --atualizar` seguido de `python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24`:

| Tabela | Linhas | Medida | Origem disponível à data | Diferença explicada |
|---|---|---|---|---|
| `fact_compra` | 3 150 684 | 3 198 407 unidades fidelizadas | 3 150 685 linhas / 3 198 408 unidades | −1 duplicado exato (Q03, 1 unidade) |
| `fact_reposicao` | 939 678 | 4 906 496 unidades repostas | 939 679 linhas / 4 906 496 unidades | 2 linhas → 1 chave (Q04: 1 + 8 = 9) |
| `fact_relatorio_vendas` | 1 280 416 | 1 598 651 reportadas (1 602 091 válidas) | 1 280 416 / 1 598 651 | — (descontos e preços exatos) |

| Quarentena | Q01 | Q02 | Q03 | Q04 | Q05 | Q06 | Q07 | Q08 |
|---|---|---|---|---|---|---|---|---|
| Problemas à data 2020-02-24 | 3 381 | 1 | 1 | 1 | 3 | 0 | 222 | 0 |
| Problemas no histórico completo (até 2022-03-07) | 3 386 | 1 | 1 | 1 | 3 | 1 por semana | 222 | 0 |

Os 5 negativos que faltam à data 2020-02-24 (3 381 em vez de 3 386) são de semanas que ainda não tinham terminado. Por isso, os valores do plano (3 386 negativos) só se obtêm com o histórico completo.

**Watermarks:**

| Fonte | Última data de negócio | Data de referência |
|---|---|---|
| `compra_cliente` | 2020-02-23 21:15:42 | 2020-02-24 |
| `reposicao` | 2020-02-17 | 2020-02-24 |
| `venda_semanal_relatorio` | 2020-02-17 | 2020-02-24 |

**Carga completa** (até 2022-03-07, nos testes `completo`), que reconcilia com toda a origem:

- talões: 3 184 161 linhas e 3 232 398 unidades (3 232 399 menos o duplicado);
- reposições: 949 765 chaves e 4 943 230 unidades;
- relatório: 1 282 200 semanas e 1 599 100 unidades;
- linhas fora do período (Q06): 33 477 talões e 10 087 linhas de reposição.

**Tempos** (ambiente de desenvolvimento): a carga inicial a 2020-02-24 demora cerca de 1 min 40 s. Uma carga incremental semanal demora poucos segundos, e uma sem dados novos menos de 2 s.

Para acelerar, a carga inicial retira as chaves estrangeiras e os índices secundários e recria-os no fim da mesma transação, tal como a importação da Fase 1. Isto baixou o tempo de cerca de 4,5 min para 1 min 40 s.

## 8. Testes de aceitação (`tests/test_fase3_factos.py`)

| Grupo | Testes | Marcador | O que prova |
|---|---|---|---|
| Estrutura | `06` registado; tabelas `raw`/`stg`/factos/`ctl`; chaves primárias, estrangeiras e índices; medidas com nomes distintos e sem vistas que as somem | rápido | modelo da Fase 3 |
| Carga no DW principal | factos e watermarks coerentes; **nada posterior à referência** (factos, `raw` e watermark); **reconciliação** com a origem à data (linhas, unidades, descontos e preços exatos) | rápido | carga correta |
| Qualidade | Q01–Q06 e Q08 com as contagens e indicadores esperados; Q04 = 9; duplicado fora do facto | rápido | regras aplicadas |
| Quarentena | identidade única por (regra, fonte, chave); histórico Q07 = 222 × execuções | rápido | decisão I29 |
| `raw` | incrementos sem repetições; dados estáticos sem versões iguais | rápido | decisão I31 |
| Controlo | execuções registadas; nenhuma "em curso"; origem intacta (contagens e somas) | rápido | rastreabilidade |
| **Idempotência** | reexecução incremental à mesma referência: factos, `raw`, watermarks, quarentena e linhagem iguais; 0 linhas carregadas | rápido | carga idempotente |
| **Equivalência (período curto)** | inicial + 10 incrementais (incluindo uma referência a meio da semana) = carga única até 2017-06-05; nada futuro em cada passo | rápido | equivalência |
| Modos | incremental sem inicial, segunda inicial e referência a recuar: todos recusados sem alterar nada | rápido | proteção |
| **Falha simulada** | erro depois de escrever o facto: rollback de factos, `raw`, quarentena e watermark; execução `falha` + `ctl.erro`; a repetição carrega o mesmo lote | rápido | atomicidade do watermark |
| **Retoma da carga inicial** (I75) | falha na 2.ª fonte durante a carga inicial → `incremental` recusado → repetir `inicial` completa a etapa; a fonte concluída não é reprocessada (facto, linhagem, `raw`, watermark, execuções e deteções iguais); resultado = carga inicial sem falhas (factos, chaves, watermarks, `raw`, quarentena); nova carga inicial depois de concluída recusada | rápido | recuperação de uma carga inicial interrompida |
| **Estados inconsistentes** (I75) | retoma com outra data (mais tarde ou mais cedo), fonte com dados sem watermark, factos sem nenhum watermark, modo desconhecido: tudo recusado sem alterar nada | rápido | proteção |
| **Retoma de carga incremental** | falha na 2.ª fonte numa carga incremental → repetir `incremental` → igual a carga única à mesma data | rápido | recuperação (comportamento mantido) |
| Migração | `--atualizar` num DW da Fase 2: aplica só o `06`, consolida a quarentena, não repete o catálogo em `raw` | rápido | atualização sem recriar |
| **Equivalência completa** | inicial + 18 incrementais até 2022-03-07, passando por 2020-02-24 = carga única até 2022-03-07 | `completo` | equivalência com todo o histórico e Q06 |
| **Reconciliação total** | carga única até 2022: totais da origem (3 232 399 − 1, 4 943 230, 1 599 100), Q01 = 3 386, Q05 = 55 909 linhas, Q06 | `completo` | reconciliação |

Os testes que carregam dados usam **bases temporárias** no servidor do DW (`visuelle_dw_teste_f3_*`), criadas e apagadas pelos próprios testes. Nunca tocam no DW principal nem na origem. O teste de idempotência é o único que corre o ETL no DW principal, e só confirma que nada muda.

```powershell
python -m pytest -m "not lento and not completo"   # rápido (~3 min no ambiente de desenvolvimento)
python -m pytest -m completo                       # equivalência e reconciliação com todo o histórico (vários minutos)
```

## 9. Testes das fases anteriores

Os testes das Fases 0, 1 e 2 continuam a verificar o que essas fases implementaram. Seis testes da Fase 2 foram adaptados porque a Fase 3 acrescenta objetos. **Nenhuma verificação foi eliminada.**

| Teste da Fase 2 | Antes | Agora |
|---|---|---|
| `test_tabelas_de_controlo` | `ctl` = 5 tabelas | as mesmas 5 + `quarentena_detecao` + `script_sql` (igualdade exata) |
| `test_tabelas_raw_e_stg_das_dimensoes` | `raw` = 3, `stg` = 2, todas `UNLOGGED` | as mesmas + as da Fase 3 (igualdade exata); `stg` continua toda `UNLOGGED` |
| `test_as_cinco_dimensoes_e_nenhum_facto` → `test_as_cinco_dimensoes_e_so_os_factos_internos` | `dw` = 5 dimensões | 5 dimensões + exatamente os 3 factos internos; `ml` continua vazio |
| `test_execucao_das_dimensoes_registada` | 0 erros em `ctl.erro` | 0 erros **da etapa `dimensoes`** (os testes de falha da Fase 3 criam erros de propósito, mas em bases temporárias) |
| `test_quarentena_dos_produtos_sem_atributos` | 222 registos Q07 na última execução | 222 deteções na última execução + 222 problemas únicos no total |
| `test_ainda_nao_ha_watermarks` → `test_dimensoes_nao_criam_watermarks` | 0 watermarks | só os das 3 fontes internas; correr a etapa `dimensoes` não altera nenhum watermark |

`test_fase0_bases.py` não precisou de alterações: os esquemas continuam a ser os mesmos 5.

## 10. Como executar no computador do grupo

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d
python -m src.bootstrap.criar_dw --atualizar          # aplica 06_factos_internos.sql ao DW da Fase 2 (não apaga nada)
python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24
python -m pytest -m "not lento and not completo"
# opcional, demorado: python -m pytest -m completo
```

Simular cargas semanais a seguir à inicial (exemplo, num DW de teste):

```powershell
python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia 2020-03-02
```

No DW principal, a referência de trabalho é 2020-02-24 (o fim do período de análise). Avançá-la carrega dados de março de 2020 em diante, que ficam sinalizados com `fora_periodo` e são excluídos dos modelos. A referência não pode voltar atrás: depois de avançada, só recriando o DW.

Nenhum destes comandos altera `visuelle_origem`.

## 11. Notas para o relatório

- **Integração (ponto 6):** carga incremental por data de negócio com watermark no destino e na mesma transação (PL04); CDC por trigger ou log apresentado como alternativa de produção.
- **Integração (ponto 6):** idempotência por `ON CONFLICT` com escrita só quando algo muda (PL03); quarentena com identidade estável e histórico das validações, um passo além dos CSV da NextByte.
- **Qualidade:** cada regra tem ação, tratamento e evidência (contagens reconciliadas com a origem).
- **Kimball:** factos de transação (talão, reposição) e snapshot periódico (relatório), dimensões degeneradas e membros por omissão.
- **Limitação:** a carga incremental simulada não trata alterações nem eliminações na origem, porque as fontes históricas não as têm.

## 12. Problemas encontrados

1. **Tempo da carga inicial.** A primeira versão demorava cerca de 4,5 min. Passou para cerca de 1 min 40 s ao recriar as chaves estrangeiras e os índices no fim da transação (I34).
2. **Incremento vazio.** Um incremento sem linhas não trazia o tipo das colunas de data. Corrigido na extração.
3. **Testes demorados.** A equivalência com todo o histórico demora vários minutos e passou para o marcador `completo` (I38).
4. **Aviso do pandas no computador do grupo.** Os testes deram 77 avisos `Pandas4Warning`: `read_csv(float_precision="round_trip")` está descontinuado na versão mais recente do pandas. As colunas `double precision` passam a ser lidas como texto e convertidas com `astype("float64")`, que é exato (ida e volta) em qualquer versão (I39). Verificado: os 1 282 200 descontos e os 106 850 preços são iguais, valor a valor, aos da origem.
5. **Carga inicial interrompida sem recuperação (encontrado a 31/10/2026, na revisão do Capítulo 6 do relatório).** Com uma falha na 2.ª fonte durante a carga inicial, `inicial` era recusado (a 1.ª fonte já tinha carga) e `incremental` também (a 2.ª ainda não tinha). Corrigido tornando a carga inicial retomável à mesma data de referência (I75), com 3 testes novos. Não afetou o DW principal (as 3 fontes estavam carregadas e nenhuma execução tinha falhado).
