# Fase 1 — Base de dados de origem `visuelle_origem`

**Estado:** concluída a 30/10/2026. Desenvolvimento: 41/41 testes da Fase 1. Computador do grupo: 39/39 executados
(63 passed com a Fase 0; os 2 testes lentos e destrutivos não foram executados por opção) — ver §8.

## 1. Objetivo

Criar o sistema operacional simulado da Nuna Lie: 8 tabelas relacionais com chaves primárias, estrangeiras
e índices, povoadas a partir dos 4 CSV internos do Visuelle 2.0 **sem alterar os ficheiros** e **preservando
os problemas de qualidade** para o ETL (Fase 3) os tratar, tal como a base de clientes "suja" da PL04.

## 2. Ficheiros

| Ficheiro | Função |
|---|---|
| `database/sources/origem_schema.sql` | Esquema `origem`: 8 tabelas + `importacao`, chaves primárias, restrições estruturais (`CHECK`), comentários |
| `database/sources/origem_indices.sql` | 9 chaves estrangeiras e 9 índices, aplicados **depois** da carga em massa |
| `src/bootstrap/importar_origem.py` | Leitura, validação dos pressupostos, transformações estruturais, carga com `COPY` numa única transação |
| `tests/test_fase1_origem.py` | 39 testes de aceitação (estrutura, contagens, quantidades, datas, problemas preservados, integridade referencial, integridade dos CSV, recusa de reimportação) |
| `tests/test_fase1_reimportacao.py` | 2 testes lentos: reimportação com `--recriar` e falha simulada a meio |
| `docs/diagramas/modelo_origem.mmd` / `.png` | Diagrama entidade-relação |

## 3. Modelo relacional

![Modelo relacional da origem](diagramas/modelo_origem.png)

| Tabela | Chave primária | Chaves estrangeiras | Linhas | Fonte |
|---|---|---|---|---|
| `loja` | `loja_id` | — | 129 | União dos 4 CSV |
| `produto` | `produto_id` | — | 5 577 (5 355 com atributos + 222 sem) | `sales.csv` (+ ids de outros ficheiros) |
| `cliente` | `cliente_id` | — | 665 285 | `customer_data.csv` |
| `compra_cliente` | `linha_id` | cliente, loja, produto | 3 184 162 | `customer_data.csv` |
| `lancamento_produto_loja` | (`produto_id`, `loja_id`) | produto, loja | 106 850 | `sales.csv` + `price` |
| `venda_semanal_relatorio` | (`produto_id`, `loja_id`, `semana_ciclo`) | → lançamento | 1 282 200 | `sales.csv` (colunas 0–11) |
| `desconto_semanal` | (`produto_id`, `loja_id`, `semana_ciclo`) | → lançamento | 1 282 200 | `price_discount_series.csv` |
| `reposicao` | `reposicao_id` | produto, loja | 949 766 | `restocks.csv` |
| `importacao` (controlo) | `ficheiro` | — | 4 | SHA-256, tamanho e nº de linhas de cada CSV |

## 4. Importação: transformações estruturais (documentadas, decisão D5)

Só se mudou a **forma** dos dados, nunca o conteúdo.

| Fonte → destino | Transformação |
|---|---|
| `sales.csv` coluna sem nome → `lancamento_produto_loja.indice_origem` | Mantida para rastreabilidade |
| `sales.csv` `external_code`, `season`, `category`, `color`, `fabric`, `image_path` → `produto` | Uma linha por produto (atributos verificados iguais em todas as lojas) |
| `sales.csv` `release_date`, `restock` → `lancamento_produto_loja.data_lancamento`, `total_reposto_reportado` | Conversão para `date` / `integer` |
| `sales.csv` colunas `0`–`11` → `venda_semanal_relatorio` | **Largo → longo**: 1 linha por semana do ciclo; `semana_inicio = data_lancamento + 7 × semana_ciclo`; valores convertidos para inteiro (todos verificados inteiros) |
| `price_discount_series.csv` `price` → `lancamento_produto_loja.preco_normalizado` | Junção pelo par produto×loja (pares verificados idênticos aos de `sales.csv`) |
| `price_discount_series.csv` colunas `0`–`11` → `desconto_semanal` | **Largo → longo**; `semana_inicio` a partir do `release_date` do par; `NaN` → `NULL` |
| `restocks.csv` → `reposicao` | `reposicao_id` = nº da linha no CSV; `semana_inicio` = segunda-feira da semana ISO (`year`, `week`) |
| `customer_data.csv` → `compra_cliente` | `linha_id` = nº da linha no CSV; `data` → `timestamp` |
| Ids de produto, loja e cliente | Entradas mínimas em `produto`, `loja`, `cliente` para respeitar as chaves estrangeiras |

Antes de escrever na base, o script **valida os pressupostos** de que estas transformações dependem
(colunas esperadas, pares únicos, atributos consistentes por produto, semanas inteiras, pares iguais em
`sales` e `price_discount_series`, semanas ISO válidas, datas válidas). Se algum falhar, nada é escrito.

## 5. Problemas de qualidade preservados (para o ETL da Fase 3)

| Problema | Onde fica | Quantidade |
|---|---|---|
| Unidades negativas (só nas semanas 4, 5, 9 e 10 do ciclo) | `venda_semanal_relatorio.unidades` | 3 386 |
| Desconto em falta | `desconto_semanal` (produto 4613, loja 102, semana 0) | 1 (`NULL`) |
| Duplicado exato nos talões | `compra_cliente` | 1 grupo |
| Chave duplicada nas reposições | `reposicao` (3848 / 19 / 2019-W27, qtd 1 e 8) | 1 grupo |
| Clientes anómalos | `compra_cliente` (170903, 171118, 171119) | 34 346 + 12 367 + 9 196 linhas |
| Cliente 0 | `cliente` | 1 |
| Reposições em 2021–2022 | `reposicao` | 5 238 |
| Talões a partir de março de 2020 (COVID) | `compra_cliente` | preservados |
| Produtos sem atributos | `produto.atributos_conhecidos = false` | 222 |
| Cobertura parcial do relatório | 106 839 dos 379 562 pares abastecidos estão em `sales.csv` | 28% |

## 6. Repetição controlada

| Situação | Comportamento |
|---|---|
| Primeira importação | Cria o esquema e carrega tudo numa **única transação** |
| `python -m src.bootstrap.importar_origem` com dados já existentes | **Recusa** (código de saída 2); nada é alterado |
| `python -m src.bootstrap.importar_origem --recriar` | Apaga e recria o esquema `origem` **na mesma transação**; resultado idêntico (testado) |
| Falha a meio (ex.: erro durante o `COPY`) | `ROLLBACK`: a base fica exatamente como estava (testado com falha simulada) |
| CSV diferente do manifesto | Importação cancelada antes de qualquer escrita |

Tempo medido no ambiente de desenvolvimento: ~54 s (leitura e validação ~15 s; carga e índices ~40 s).

## 7. Testes de aceitação

| Grupo | Nº | Resultado (desenvolvimento) |
|---|---|---|
| Estrutura (8 tabelas + registo, chaves primárias, 9 chaves estrangeiras validadas, índices) | 4 | ✅ |
| Contagens por tabela | 8 | ✅ |
| Produtos com/sem atributos | 1 | ✅ |
| Quantidades comparadas com os CSV (unidades e descontos por semana, preços, totais repostos, reposições, talões, um par de referência) | 5 | ✅ |
| Datas e transformações estruturais (`semana_inicio`, semanas ISO, intervalo dos talões, ordem das linhas) | 4 | ✅ |
| Problemas de qualidade preservados | 7 | ✅ |
| Integridade referencial (6 verificações de órfãos + 12 semanas por par) | 7 | ✅ |
| Rastreabilidade e integridade dos CSV | 2 | ✅ |
| Recusa de reimportação sem `--recriar` | 1 | ✅ |
| Reimportação com `--recriar` e falha simulada (lentos) | 2 | ✅ |
| **Total Fase 1** | **41** | ✅ **41/41** |

Os testes da Fase 0 continuam a passar; o teste "0 tabelas" passou a "tabelas só nos esquemas previstos"
(origem: só `origem`; DW: nenhuma até à Fase 2).

**Nota técnica (encontrada nos testes):** somar colunas `double precision` no PostgreSQL não é
determinístico na 12.ª casa decimal (a agregação paralela muda a ordem das somas), e o cast direto
`float8::numeric` arredonda a 15 algarismos. As comparações com os CSV usam `x::text::numeric` (exato)
contra a soma exata da representação decimal de cada valor do CSV, o que prova que **cada valor foi
guardado sem perda**.

## 8. Validação no computador do grupo (30/10/2026, 22:20)

| Verificação | Resultado |
|---|---|
| `docker compose ps` | `visuelle_origem` e `visuelle_dw` *healthy* |
| Esquema `origem` antes da importação | Vazio (0 tabelas) → primeira importação, sem `--recriar` |
| `python -m src.bootstrap.importar_origem` | 8 tabelas carregadas com as contagens esperadas |
| Contagens por SQL (`docker exec ... psql`) | 9 tabelas, valores iguais à §3 |
| `python -m pytest -m "not lento"` | **63 passed, 2 deselected** em 7 s |

## 9. Como executar

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw
python -m src.bootstrap.importar_origem
python -m pytest tests/test_fase1_origem.py   # testes da Fase 1 (o pytest.ini deixa de fora os `lento` e os `completo`)
python -m pytest -m unitario                  # bateria unitária, sem bases
```

Os 2 testes `lento` da Fase 1 apagam e recriam `visuelle_origem` (`python -m pytest -m lento`). Antes de os correr,
ver «Testes» e «Comandos longos ou destrutivos» no [README](../README.md).

## 10. Notas para o relatório

- **Sistemas de dados (ponto 5 do enunciado):** a origem é um sistema OLTP normalizado; o relatório de
  vendas e os descontos dependem do par produto×loja; as reposições e os talões referenciam produto e loja
  diretamente porque cobrem pares fora do relatório.
- **Metodologias das aulas:** mapeamento fonte-destino (PL01), validação antes da carga e tratamento
  explícito de inválidos (PL02), carga idempotente/controlada (PL03), origem "suja" preservada para o ETL (PL04).
- **Diferença face à NextByte:** a importação da origem é reproduzível (a NextByte tinha um `popular.sql`
  vazio) e verificada por testes.
