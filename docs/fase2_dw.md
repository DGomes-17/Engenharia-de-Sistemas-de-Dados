# Fase 2 — Data Warehouse: esquemas, controlo e dimensões

**Estado:** ✅ concluída a 30/10/2026 — 34/34 testes no ambiente de desenvolvimento e no computador do grupo
(97 passed, 2 deselected no conjunto rápido das Fases 0–2).

## 1. Objetivo

Criar em `visuelle_dw` as cinco camadas, as tabelas de controlo (execuções, watermarks, erros, regras de
qualidade e quarentena) e as cinco dimensões do modelo, carregadas a partir da origem pelo ETL em Python,
**sem alterar `visuelle_origem`** e **sem introduzir informação futura** nos atributos das dimensões.
Os factos e o respetivo ETL ficam para as Fases 3 e 4.

## 2. Ficheiros

| Ficheiro | Função |
|---|---|
| `database/dw/01_esquemas.sql` | Esquemas `raw`, `stg`, `dw`, `ml`, `ctl` (documentados) |
| `database/dw/02_ctl.sql` | `ctl.execucao`, `ctl.watermark`, `ctl.erro`, `ctl.regra_qualidade` (Q01–Q10), `ctl.quarentena` |
| `database/dw/03_raw.sql` | Aterragem das extrações para as dimensões: `raw.produto`, `raw.loja`, `raw.produto_marco` |
| `database/dw/04_stg.sql` | Preparação transitória (`UNLOGGED`): `stg.produto`, `stg.loja` |
| `database/dw/05_dimensoes.sql` | `dim_data`, `dim_atributo`, `dim_produto`, `dim_loja`, `dim_modelo`, membros especiais, índices |
| `src/bootstrap/criar_dw.py` | Aplica 01–05 numa transação; recusa se já existir (`--recriar` só apaga esquemas do DW) |
| `src/utils/controlo.py` | Início/fim de execução, registo de erros, leitura e avanço do watermark |
| `src/utils/quarentena.py` | Envio de registos para `ctl.quarentena` (registo original em JSON) |
| `src/analise/catalogo_modelos.py` | Catálogo dos 26 modelos do plano (fonte única de `dim_modelo`) |
| `src/etl/extratores/extract_origem.py` | Extração (só leitura) de produtos, lojas e marcos à data de referência |
| `src/etl/transforms/transform_dimensoes.py` | Calendário (feriados, saldos), produtos, atributos |
| `src/etl/loaders/loader.py` | `COPY` e cargas idempotentes das dimensões (`ON CONFLICT`) |
| `src/main_etl.py` | Orquestrador (ao estilo NextByte); etapa `dimensoes` |
| `tests/test_fase2_dw.py` | 34 testes de aceitação |
| `docs/diagramas/modelo_dw_fase2.mmd` / `.png` | Diagrama do DW nesta fase |

## 3. Arquitetura desta fase

```
visuelle_origem ──(Python, só leitura)──▶ raw.produto / raw.loja / raw.produto_marco   (cópia por execução)
                                              │
                                              ▼
                                       stg.produto / stg.loja   (transitório, limpo e tipado)
                                              │
                                              ▼
                       dw.dim_atributo ◀── dw.dim_produto        dw.dim_loja   dw.dim_data   dw.dim_modelo
                                                                                (calendário)  (catálogo)
ctl.execucao ── ctl.erro / ctl.quarentena (── ctl.regra_qualidade) / ctl.watermark
```

Separação origem/DW: servidores distintos, sem `dblink` nem `postgres_fdw`; o DW só recebe dados pelo ETL.

![Modelo do DW na Fase 2](diagramas/modelo_dw_fase2.png)

## 4. Tabelas de controlo

| Tabela | Grão | Uso |
|---|---|---|
| `ctl.execucao` | 1 execução de uma etapa | processo, etapa, modo, data de referência, estado, contagens; escrita na sua própria transação (fica registada mesmo que a carga falhe) |
| `ctl.watermark` | 1 fonte | última data de negócio carregada; atualizada **na mesma transação da carga** e **nunca recua** (PL04). Vazia até à Fase 3 |
| `ctl.erro` | 1 erro técnico | exceções (tipo, mensagem, traceback) |
| `ctl.regra_qualidade` | 1 regra | catálogo Q01–Q10 com ação (`rejeitar`, `sinalizar`, `corrigir`) |
| `ctl.quarentena` | 1 registo afetado | regra, fonte, destino, chave, registo original em `jsonb`, estado de resolução |

## 5. Dimensões

| Dimensão | Linhas | Chave | Membros especiais | Conteúdo |
|---|---|---|---|---|
| `dim_data` | 2 922 | `data_key` (AAAAMMDD) | — | 2015-01-01 a 2022-12-31; semana e ano ISO, segunda-feira da semana, mês, trimestre, feriados nacionais italianos (12/ano), saldos, período extraordinário |
| `dim_atributo` | 96 + 2 | `atributo_key` | -1 desconhecido, -2 não aplicável | 27 categorias, 10 cores, 59 tecidos; termo de pesquisa; 8 termos ambíguos |
| `dim_produto` | 5 577 + 2 | `produto_key` | -1 desconhecido, -2 não aplicável | estação (tipo e ano), 3 papéis para `dim_atributo`, `atributos_conhecidos`, `data_lancamento_ref` |
| `dim_loja` | 129 | `loja_key` | — | identificador (as fontes não têm atributos de loja) |
| `dim_modelo` | 26 | `modelo_key` | — | 5 modelos ao nível produto + 7 × 3 níveis (categoria, cor, tecido) |

**Porque só há membros especiais em `dim_atributo` e `dim_produto`:**
- `-1` em `dim_atributo` é necessário para os 222 produtos sem atributos;
- `-2` (não aplicável) em ambas é necessário em `fact_previsao` (Fase 5/6): previsões por categoria/cor/tecido
  não têm produto, e previsões por produto não têm atributo (decisão C3);
- `dim_data`, `dim_loja` e `dim_modelo` não precisam: todos os factos terão data, loja e modelo válidos;
  um valor inválido vai para quarentena (Q08) em vez de ser escondido num membro "desconhecido".

## 6. Regras anti-fuga de informação nas dimensões (C1)

| Permitido | Exemplo | Proibido | Exemplo |
|---|---|---|---|
| Características conhecidas antes do lançamento | categoria, cor, tecido, estação | Agregados sobre o histórico | total vendido, nº de lojas, preço mediano, classes ABC |
| Calendário conhecido antecipadamente | semana ISO, feriados, saldos | Atributos que dependem da seleção de `sales.csv` | `presente_no_relatorio`, `release_date`, descontos |
| Data do **primeiro** evento, só se já ocorreu | `data_lancamento_ref` à data de referência | Anotações ex-post usadas como variável | `periodo_extraordinario`, `qualidade_gt` |

Concretização:
- `dim_produto` **não tem preço** (o preço existe só para o subconjunto de `sales.csv`) nem nenhum agregado;
- `dim_loja` não tem a marca `presente_no_relatorio` prevista no plano: dependia da seleção de `sales.csv`;
- `data_lancamento_ref` vem de `raw.produto_marco`, extraído com a regra de disponibilidade
  (reposição: semana terminada antes da data de referência; talão: anterior à data de referência).
  Testado com datas de referência de 2017, 2018 e 2019: nenhuma data é posterior à referência;
- `periodo_extraordinario` e `qualidade_gt` estão documentados como **só descritivos**.

### Evidência sobre a aproximação da data de lançamento (C2)

Comparação, só para validação (o `release_date` não entra no DW), entre a 1.ª reposição do produto e o
primeiro `release_date` do produto no subconjunto de `sales.csv` (5 346 produtos):

| Regra | Mediana da diferença | Igual | ±7 dias | ±14 dias |
|---|---|---|---|---|
| 1.ª reposição + 0 dias | 0 dias | 55,4% | 85,7% | 89,7% |
| **1.ª reposição + 7 dias** (atual) | +7 dias | 30,3% | 89,5% | 91,6% |

O desfasamento de +7 dias foi inferido ao nível do par produto×loja; ao nível do produto, +0 dias coincide
mais vezes. A regra mantém-se como no plano e a escolha é decidida na **análise de sensibilidade da Fase 5**.

## 7. Carga das dimensões

`python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24` (≈ 2 s):

1. regista a execução em `ctl.execucao`;
2. extrai da origem (só leitura) produtos, lojas e marcos à data de referência;
3. numa única transação no DW: grava em `raw` (com `execucao_id`), reconstrói `stg`, carrega as
   5 dimensões com `INSERT ... ON CONFLICT DO UPDATE` (SCD tipo 1) e envia os 222 produtos sem atributos
   para a quarentena (Q07, sinalizar);
4. fecha a execução com estado e contagens; em caso de erro, regista-o em `ctl.erro` e marca `falha`.

Reexecutar mantém **as mesmas chaves artificiais** (testado). `python -m src.bootstrap.criar_dw` recusa
recriar a estrutura se ela já existir.

## 8. Testes de aceitação (34)

| Grupo | Nº | Desenvolvimento e computador do grupo |
|---|---|---|
| Estrutura e separação (esquemas, origem intacta, controlo, raw/stg, dimensões, PK, FK, índices) | 9 | ✅ |
| `dim_data` (intervalo contínuo, coerência ISO, feriados, saldos, período extraordinário) | 4 | ✅ |
| `dim_atributo` (contagens, membros, correspondência com os 96 termos do Google Trends, ambíguos) | 3 | ✅ |
| `dim_produto` (contagens, membros, papéis, igualdade com a origem, estação, lançamento) | 5 | ✅ |
| Anti-fuga de informação (colunas permitidas, marcos e lançamento a 3 datas de referência) | 4 | ✅ |
| `dim_loja` e `dim_modelo` (nível produto vs atributo) | 2 | ✅ |
| Controlo e quarentena (execução, Q07, catálogo, watermark na transação e sem recuo) | 5 | ✅ |
| Repetição controlada (recusa de `criar_dw`, recarga com chaves estáveis) | 2 | ✅ |
| **Total Fase 2** | **34** | ✅ **34/34** |

Os testes das Fases 0 e 1 continuam a passar. No computador do grupo (30/10/2026, 23:08):
`python -m pytest -m "not lento"` → **97 passed, 2 deselected**.

**Problemas encontrados durante a fase:**
- O utilizador PostgreSQL `dw` tem o mesmo nome do esquema `dw`; com o `search_path` por omissão
  (`"$user", public`) os nomes aparecem sem esquema. Um teste falhou por isso; foi corrigido para usar
  nomes qualificados. Regra: **todo o SQL do projeto usa nomes qualificados** (`dw.dim_produto`).
- A aproximação da data de lançamento (C2) mostrou que +0 dias pode ser preferível ao nível do produto (§6).
- Na validação apareceu um aviso do pandas num teste (`Series.dt.weekday` e depois `Series.dt.dayofweek` descontinuados
  na versão do computador do grupo). Substituído por `Series.dt.day_of_week`, a forma recomendada.

## 9. Como executar no computador do grupo

```powershell
docker compose --env-file .env -f docker/docker-compose.yml up -d
python -m src.bootstrap.criar_dw
python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24
python -m pytest -m "not lento"
```

Nenhum destes comandos altera `visuelle_origem`.

## 10. Notas para o relatório

- **Sistemas de dados (ponto 5):** DW em camadas com controlo explícito; dimensões conformadas que servirão
  vendas, reposições, interesse de pesquisa, tendências e previsões.
- **Integração (ponto 6):** catálogo de regras de qualidade e quarentena em base de dados (a NextByte usava
  ficheiros CSV soltos), watermark no destino e na mesma transação (PL04).
- **Kimball:** dimensões com chaves artificiais, membros por omissão em vez de chaves nulas, dimensão com
  três papéis (`dim_atributo` para categoria, cor e tecido), SCD tipo 1.
