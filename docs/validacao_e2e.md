# Fase 8 — Validação de ponta a ponta da cadeia de dados e análise

**Data:** 31/10/2026 (23:01–23:20 UTC) · **Autorizada pelo grupo** a 31/10/2026, só em ambiente isolado e com bases temporárias novas.

## 1. Âmbito

**Validado:** a cadeia de dados e análise, a partir de bases vazias, com a versão final do código:
- importação da origem a partir dos CSV originais;
- criação do DW;
- ETL: dimensões, factos internos e Google Trends;
- análise: tendências, deteção precoce, sensibilidade e previsão;
- verificações só de leitura das Fases 4 a 6.

A data de referência foi 2020-02-24.

**Não validado nesta execução:**
- **Metabase e dashboards:** o Metabase não foi recriado num ambiente isolado. O seu provisionamento está validado separadamente pelos testes da Fase 7, no computador do grupo, sobre o DW do grupo.
- **Docker Compose:** as bases temporárias foram criadas com `CREATE DATABASE`, com o mesmo dono (superutilizador) que o contentor oficial atribui.
- **Computador do grupo:** a execução foi feita no ambiente de desenvolvimento (Linux, PostgreSQL 16.15, Python 3.14), não no computador do grupo (Windows).

## 2. Condições de segurança verificadas antes de escrever

| Condição | Como foi obtida |
|---|---|
| Não tocar nas bases do grupo (`visuelle_origem`, `visuelle_dw`, `metabase_app`) | a execução decorreu no ambiente de desenvolvimento, que não tem ligação às bases do computador do grupo |
| Não alterar as bases principais do ambiente de desenvolvimento | impressão digital (nº de linhas e soma de `hashtext` de cada linha, por tabela) antes e depois: **iguais** em `visuelle_origem` (9 tabelas), `visuelle_dw` (39 tabelas) e `metabase_app` |
| Sem `--recriar` e sem comandos Docker | nenhum foi usado |
| Nomes exclusivos | `visuelle_origem_e2e_20261031` (servidor da origem, porta 5434) e `visuelle_dw_e2e_20261031` (servidor do DW, porta 5433); confirmado que não existiam antes |
| Redirecionamento de todos os componentes | todos os pontos de entrada usam `carregar_config()`, e as variáveis de ambiente sobrepõem-se ao `.env` (`src/config.py`). Usou-se uma cópia isolada do código (`/home/claude/e2e/…`), com `.env` próprio **e** variáveis de ambiente. Antes de **cada** comando, um guarda (`docs/auditoria/e2e/guarda.sh`) confirmou a raiz do projeto, o servidor, a porta e `current_database()` das duas ligações, e parava em caso de diferença |
| Código final | SHA-256 dos 65 ficheiros de código, SQL e configuração: igual no computador do grupo, na cópia de desenvolvimento e na cópia isolada |
| CSV originais | `integridade verificar`: os 5 CSV coincidem com o manifesto SHA-256 |
| Espaço em disco | cerca de 25 GB livres; usados cerca de 3,2 GB (origem 863 MB, DW 2,3 GB) |
| Código de produção | não foi alterado |

## 3. Execução (sequência do README)

| Passo | Comando | Duração | Resultado |
|---|---|---|---|
| Verificações | `src.config`, `src.utils.integridade verificar`, `src.utils.bd` | — | CSV encontrados e íntegros; ligação às bases temporárias |
| Origem | `src.bootstrap.importar_origem` | 48 s | 9 tabelas; 3 184 162 talões |
| DW | `src.bootstrap.criar_dw` | 1 s | 11 ficheiros SQL aplicados |
| Dimensões | `main_etl --etapa dimensoes` | 2 s | 5 577 produtos, 129 lojas, 96 atributos; 222 em quarentena (Q07) |
| Atualização | `criar_dw --atualizar` | 1 s | nada a aplicar |
| Factos internos | `main_etl --etapa factos_internos --modo inicial` | 1 min 52 s | 3 150 684 talões; 939 678 reposições; 1 280 416 semanas do relatório |
| Google Trends | `main_etl --etapa google_trends --modo inicial` | 2 s | 21 120 valores; 9 deteções em quarentena |
| Análise | `main_analise --etapa todas` | 4 min 28 s | 13 685 linhas de tendência; 9 435 previsões por produto; 47 446 por atributo; 126 comparações |
| Verificações | `verificar_fase4`, `verificar_fase5`, `verificar_fase6` | — | **30/30, 18/18, 13/13** |

Duração total: cerca de 7 min 15 s. Nenhum passo falhou.

## 4. Comparação com o DW de referência do ambiente de desenvolvimento (só leitura)

O DW de referência é `visuelle_dw` do ambiente de desenvolvimento, construído fase a fase nesse ambiente. Esta execução **não** foi comparada diretamente com o DW do computador do grupo. A equivalência entre o DW de desenvolvimento e o do grupo vem de verificações anteriores: a auditoria da Fase 8 comparou contagens e somas através do Metabase do grupo.

As ligações de comparação foram abertas em modo só de leitura (`transaction_read_only = on`). A comparação foi feita tabela a tabela, sobre todas as colunas, exceto as colunas técnicas de execução (`execucao_id`, `ultima_execucao_id`, datas de registo, nome da cópia de aterragem).

**Origem:** as 9 tabelas são iguais (contagens e conteúdo).

**DW:** 25 das 39 tabelas são iguais em contagem e conteúdo:
- as 5 dimensões, incluindo as chaves substitutas;
- os 6 factos;
- as 5 tabelas de `ml`;
- 6 tabelas de `raw` com os incrementos extraídos;
- 3 tabelas de `ctl`: `watermark` (datas de negócio e de referência), `regra_qualidade` e `ficheiro_externo`.

A quarentena (`ctl.quarentena`) tem o mesmo conteúdo; só o identificador interno difere (ver abaixo).

**Tabela 1 — Contagens e somas (iguais nas duas bases)**

| Tabela | Linhas | Soma / controlo |
|---|---|---|
| `fact_compra` | 3 150 684 | 3 198 407 unidades |
| `fact_reposicao` | 939 678 | 4 906 496 unidades |
| `fact_relatorio_vendas` | 1 280 416 | 1 602 091 unidades válidas |
| `fact_interesse_pesquisa` | 21 120 | 660 nulos (−1 do ficheiro) |
| `fact_tendencia_atributo` | 13 685 | 192 alertas de anomalia |
| `fact_previsao` | 56 881 | 1 993 alertas `aceleracao_forte` (todos os modelos) |
| `ml.comparacao_atributo` | 126 | soma dos MAE 50,343073032 |
| `ml.avaliacao_deteccao` | 40 | soma das WAPE 18,472641627 |
| `ctl.quarentena` | 3 618 | regras Q01–Q05, Q07, Q09, Q10; conteúdo igual (só o identificador interno difere) |
| `ctl.watermark` | 8 | as mesmas datas de negócio, todas à referência 2020-02-24 |

**ETS:** as previsões do ETS são iguais bit a bit, porque as duas bases foram calculadas na mesma plataforma (Linux). A diferença na 3.ª casa decimal já documentada é entre Windows e Linux (auditoria da Fase 8, I1). Não foi medida de novo nesta execução.

**Diferenças encontradas: 14 tabelas, todas técnicas ou de histórico**

| Tabela | Principal | Temporária | Explicação |
|---|---|---|---|
| `ctl.execucao` | 135 | 10 | histórico: o DW de referência foi construído fase a fase, com reexecuções e testes de idempotência |
| `ctl.erro` | 4 | 0 | erros de desenvolvimento das Fases 3 e 5, corrigidos na altura (por exemplo, "invalid input syntax for type integer: 146.0"); nenhum na execução de ponta a ponta |
| `ctl.quarentena_detecao` | 17 665 | 3 840 | uma linha por deteção e por execução; mais execuções no DW de referência |
| `ctl.quarentena` | 3 618 | 3 618 | só o identificador interno (`quarentena_id`) difere; regra, fonte, chave, registo e resolução são iguais |
| `ctl.script_sql` | 11 | 11 | nomes e SHA-256 iguais; muda só a coluna `modo`: no DW de referência, os ficheiros 06 a 11 foram aplicados com `--atualizar`, ao longo das fases |
| `raw.loja`, `raw.produto`, `raw.produto_marco` | 258, 11 154, 11 154 | 129, 5 577, 5 577 | o DW de referência guarda duas cópias idênticas da Fase 2 (execuções 1 e 3, de 30/10/2026), anteriores a I31; I31 manteve-as como histórico. As 5 577 linhas repetidas são iguais, exceto `execucao_id` |
| `stg.*` (6 tabelas) | 0 | populadas | `stg` é transitória: cada carga começa por `TRUNCATE`. No DW de referência, a última carga foi incremental e sem dados novos; na temporária, foi a carga inicial |

Nenhuma diferença afeta dados de negócio, indicadores, métricas, previsões ou *watermarks*.

O DW temporário ocupa mais espaço (2,3 GB contra 1,8 GB) por ter as tabelas `stg` preenchidas.

## 5. Conclusão

A cadeia de dados e análise foi reproduzida de ponta a ponta a partir de bases vazias, com a versão final do código e os CSV originais. O resultado é igual ao DW de referência do ambiente de desenvolvimento em todos os dados de negócio. As bases de referência desse ambiente não foram alteradas, e o sistema do computador do grupo não foi usado nem alterado.

Esta validação não cobre o Metabase nem os dashboards, que não foram recriados num ambiente isolado, nem o computador do grupo. O requisito RM1 mantém-se **parcial**, com esta evidência.

> **Nota de 10/11/2026:** a auditoria de 07–08/11/2026 recriou o sistema completo, incluindo o Metabase, num clone limpo em Windows e numa stack Docker Compose isolada (`docs/auditoria/2026-11-08-auditoria-inicial.md`, secção 3). O RM1 passou a implementado (C2c-01).

As bases temporárias foram mantidas para eventual inspeção. Podem ser apagadas depois, confirmando antes `current_database()`.

## 6. Evidência

`docs/auditoria/e2e/`:
- `guarda.sh` — redirecionamento e confirmação antes de cada passo;
- `impressao.py` — impressão digital só de leitura (antes e depois);
- `comparar.py` — comparação só de leitura;
- `log_e2e.txt`, `log_verif.txt` — saída completa da execução e das verificações;
- `comparacao_dw.json`, `comparacao_origem.json`, `resumo_somas.txt` — resultados da comparação.

## 7. Reprodução de raiz do sistema final num clone limpo (E23, 15/12/2026)

Pré-registo: P-22 em `docs/ideias.md` (commit `8abf2e7`, de 14/12/2026, antes do clone). Evidência:
`docs/auditoria/e2e-2026-12-15/` (`resultados.md`).

**O que já se sabia.** Foi a terceira reprodução a partir de bases vazias, e todas foram feitas pelo grupo, com apoio
de IA. As duas anteriores eram do sistema de então: a de 31/10, em Linux, só da cadeia de dados e análise (25 de 39
tabelas iguais e 14 diferentes, todas técnicas ou de histórico, §4); e a de 07–08/11, em Windows, num clone limpo e
numa stack Compose isolada, com o Metabase. Nenhuma incluiu o MongoDB, as experiências das reviews e de robustez,
nem as correções P-04 a P-07. A lista fechada das tabelas que podem diferir foi feita conhecendo essas 14
diferenças e as contagens do DW principal, por isso não é uma previsão cega. A mistura de fins de linha em
`ctl.script_sql` do DW principal (ver abaixo) já estava documentada no repositório antes do registo (commit
`ab9c858`), mas o registo não a previu.

**O que se fez.** No computador do grupo, clonámos o repositório no commit `bc02e2c` (ponta do ramo `excelencia`)
para uma pasta fora do OneDrive. Instalámos um `.venv` novo com o `requirements.lock`, e o `pip freeze` ficou
igual ao do ambiente principal. Criámos bases temporárias vazias nos mesmos servidores e corremos os passos 1, 3 a
8 e 10 do README, um de cada vez. Antes de cada passo, uma guarda confirmava a raiz do projeto, as bases e as
portas. Ficaram de fora, como registado, os comandos `docker compose`, o Metabase, os micro-lotes, a bateria com
bases e o relatório.

**Pré-condição falhada.** Em 6 dos 18 scripts do DW, o SHA-256 do ficheiro no clone não era o registado no DW
principal (a diferença está só nos fins de linha; ver abaixo). O registo mandava não começar. Começámos na mesma e
declarámos o desvio. A mesma diferença conta como diferença na comparação.

**Resultado.**
- Terminaram todos com código 0: a instalação do `.venv`, os 22 comandos dos passos 3 a 10, a bateria unitária e
  uma 2.ª ronda dos quatro verificadores. A soma das durações dos comandos foi de 38 min: 34 min 47 s nos passos 3
  a 10 e 3 min 26 s na instalação do `.venv`.
- Os verificadores deram 30/30, 18/18, 13/13 e 14/14 nas bases temporárias.
- 41 das 42 tabelas que têm de ser iguais (32 de 33 no DW e as 9 da origem) têm a mesma contagem e a mesma soma de
  `hashtext`, com os valores de vírgula flutuante escritos com todos os dígitos. No MongoDB, `reviews` (1 276 674
  documentos) e `produtos` (448 080) têm o mesmo SHA-256.
- Difere `ctl.script_sql`: 6 das 18 linhas (`12_reviews.sql` a `17_comentario_google_trends.sql`) têm outro
  SHA-256. No DW principal, estes 6 foram aplicados com `--atualizar` e ficaram com o SHA-256 da variante LF; os
  outros 12 ficaram com o da variante CRLF. Na base temporária, os 18 têm o da variante CRLF, como o Git escreve os
  ficheiros num clone em Windows. Com os fins de linha normalizados, os 18 coincidem, e o `criar_dw` já trata as
  duas variantes como o mesmo script (`src/bootstrap/criar_dw.py:68-72`). Causa: história do DW principal
  (categoria a). Com o critério registado, nenhum clone feito da forma normal podia reproduzir essa mistura.
- As impressões digitais das bases principais (`visuelle_origem`, `visuelle_dw`, `visuelle_dw_demo_inst` e
  `reviews_amazon`) ficaram iguais antes e depois.

**Leitura, pela regra registada: «não equivalente»,** porque uma tabela da lista das que têm de ser iguais
difere. Pelo desenho registado, a reprodução nem devia ter começado, por causa da pré-condição falhada. Nenhum dos
dois caminhos dá «equivalente». A diferença está no registo dos scripts SQL aplicados, e não nos dados: as tabelas
de negócio (`dw`, `ml`, `raw` de incrementos e `origem`) e as coleções MongoDB são iguais. Nenhum número publicado
vem dos SHA-256 de `ctl.script_sql`, por isso nenhum muda. Não mudámos código, nem o critério, nem o DW principal.

**Limites.** Foi o próprio grupo, com apoio de IA, noutra pasta da mesma máquina e nos mesmos servidores
(contentores). Não é uma reprodução noutra máquina, nem por outra pessoa, nem por alguém de fora do grupo (P-23).
Não testa a criação dos contentores e dos volumes, nem o arranque do MongoDB. A comparação registada soma, por
tabela, códigos `hashtext` de 32 bits: é uma impressão digital da tabela, e não uma comparação linha a linha.
