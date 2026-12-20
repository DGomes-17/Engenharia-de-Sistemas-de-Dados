# E23 (P-22) — Reprodução de raiz do sistema final num clone limpo: resultados (15/12/2026)

Pré-registo: P-22 em `docs/ideias.md`, no commit `8abf2e7` (14/12/2026, 23:12 UTC), antes do clone e das bases
temporárias. Seguimos o texto desse commit. Até ao commit reproduzido (`bc02e2c`), o texto da P-22 só mudou na data
da linha «Estado» (de 15 para 14/12, a data do commit). A nota de numeração acrescentada a 15/12 na cópia de trabalho
só diz onde publicar no relatório. Nenhuma das duas muda a regra.

**Leitura, pela regra registada: «não equivalente».** Os 27 comandos terminaram com código 0, os quatro
verificadores deram os valores esperados e as impressões digitais das bases principais ficaram iguais. Mas uma das
42 tabelas que têm de ser iguais difere: `ctl.script_sql`, em 6 valores de SHA-256 que só diferem nos fins de linha
(categoria a, história do DW principal). As tabelas de negócio do DW, as da origem e as duas coleções MongoDB são
iguais pelo critério registado.

**Desvio ao desenho registado.** A mesma diferença já tinha feito falhar a 3.ª pré-condição (SHA-256 dos scripts do
DW). O registo diz que, se uma pré-condição falhar, «não se começa». Começámos na mesma (§1). Pelo desenho, a
reprodução devia ter ficado por começar; a execução que se fez dá «não equivalente». Nenhum dos dois caminhos dá
«equivalente».

## 1. Commit, ambiente e pré-condições

- **Commit reproduzido:** `bc02e2c94d4317040e5e9a2d3fd0a46706d1fd41`, a ponta do ramo `excelencia` a 15/12/2026.
  O clone parte do commit: as alterações por confirmar que outros trabalhos fizeram na cópia de trabalho principal
  durante a experiência não entram.
- **Máquina:** o computador do grupo (Windows 11 Pro; o Docker/WSL2 com 8 CPU e 15,4 GiB). PostgreSQL 16.15 nos
  dois servidores; MongoDB no contentor principal; Python 3.14.7.
- **Horário (UTC):** impressão digital antes, das 10:55 às 10:59; passos, das 11:04 às 11:48; comparações, das
  11:48 às 11:55; impressão digital depois, das 11:55 às 11:59; limpeza às 12:01.
- **Pré-condições** (`precondicoes.txt`):
  - clone com `git clone --no-hardlinks` e `checkout bc02e2c`, numa pasta fora do OneDrive
    (`C:\Users\<utilizador>\e2e\clone`), com `git status` vazio;
  - `.venv` novo, com `pip install -r requirements.lock` (206 s, código 0). O `pip freeze` é igual ao do `.venv`
    principal: 28 pacotes, `diff` vazio (`pip_freeze_clone.txt` e `pip_freeze_principal.txt`);
  - 25 GB livres no C: (o registo exige pelo menos 12 GB);
  - impressão digital das bases principais tirada antes de criar as bases temporárias (`impressao_antes.json`);
  - **SHA-256 dos scripts do DW.** Há 18 ficheiros no clone e 18 em `ctl.script_sql` do DW principal (o 18 foi
    aplicado a 15/12, depois do registo). 12 coincidem byte a byte. Os 6 restantes (`12_reviews.sql` a
    `17_comentario_google_trends.sql`) coincidem com a variante LF do ficheiro do clone, que o Git escreveu com CRLF
    (`core.autocrlf = true`, `.gitattributes` com `* text=auto`). **A pré-condição falhou** nesses 6. O registo
    diz: «Se uma falhar, não se começa, e regista-se porquê.» Começámos na mesma, com o argumento de que o esquema é
    o mesmo (o `criar_dw` trata as duas variantes como o mesmo script, `src/bootstrap/criar_dw.py:68-72`). Isto é
    uma reinterpretação da pré-condição feita depois de ver o resultado, por isso conta como **desvio ao desenho
    registado**, e não como pré-condição cumprida. Não favorece o resultado: a mesma diferença reaparece na
    comparação e conta como diferença, e a leitura é «não equivalente».
  - **O que já estava no repositório antes do registo.** A mistura de fins de linha em `ctl.script_sql` do DW
    principal (CRLF em 01–11, LF em 12–17) já estava escrita na docstring de `ler_manifesto_sql`
    (`src/bootstrap/criar_dw.py`) e no `database/dw/manifesto_sha256.csv`, no commit `ab9c858` (14/12/2026, 22:35
    UTC), 37 min antes do registo (`8abf2e7`, 23:12 UTC). O registo excluiu `modo` e `aplicado_em` por causa do
    `--atualizar`, mas deixou `sha256` entre as colunas que contam e não previu esta diferença. Com o critério
    registado, nenhum clone feito da forma normal (só CRLF ou só LF) podia reproduzir a mistura do DW principal. Na
    revisão, recalculámos os 18 SHA-256 a partir dos blobs do commit `bc02e2c`: 01–11 e 18 coincidem com a variante
    CRLF e 12–17 com a variante LF.

## 2. Desvios

**Registados antes** (P-22, «Desvios declarados ao README»):
- nenhum `docker compose` a partir do clone, por isso não se testam os contentores, os volumes nem o arranque do
  MongoDB;
- bases criadas à mão: `CREATE DATABASE … OWNER origem` e `… OWNER dw`, depois de confirmar que não existiam;
- `.env` copiado do principal (não do `.env.example`), só com `ORIGEM_DB`, `DW_DB`, `MONGO_DB`, `DADOS_ORIGEM_DIR`
  e `DADOS_REVIEWS_DIR` alterados, estes dois para caminhos absolutos. As mesmas variáveis também no ambiente de
  cada passo.

**Desvio novo ao desenho registado:** começar com a 3.ª pré-condição falhada (§1). Não muda a comparação nem a leitura da
execução, mas, pelo registo, a reprodução não devia ter começado.

**Novos, todos sem efeito na comparação:**
1. Nomes das bases: `visuelle_origem_e2e_20261215`, `visuelle_dw_e2e_20261215` e `reviews_amazon_e2e`, como no
   registo. O clone ficou em `C:\Users\<utilizador>\e2e\clone`, em vez do exemplo `C:\e2e\zaza-AAAAMMDD`.
2. Em todos os passos, `OMP_NUM_THREADS=4` e `PYTHONIOENCODING=utf-8`. Este último só serve para gravar a saída em
   ficheiro sem erros de codificação.
3. `pytest -m unitario` correu com `-q -p no:cacheprovider`, para não gravar a `.pytest_cache` no clone.
4. O passo 8 do README do commit inclui `experiencia_atributo_2018` (E24, P-09), posterior ao registo. Correu como
   passo do README. Só lê o DW, e o CSV que grava ficou igual, byte a byte, ao versionado (SHA-256 `37ccea3f…`).
5. Verificadores: correram onde o README os põe (`verificar_fase5` e `6` no passo 8, `9` no passo 10;
   `verificar_fase4`, que o README não lista, logo a seguir ao passo 7) e outra vez, os quatro, depois de todos os
   passos. A regra de leitura usa a segunda ronda. As duas deram o mesmo.
6. A captura de consola do `comparar_mongo.py` ficou incompleta: um `sed` sobre a pasta `saidas/` substituiu o
   ficheiro enquanto o comando corria. `saidas/comparacao_mongo.txt` transcreve o `comparacao_mongo.json`, que o
   próprio script escreveu.
7. Nas saídas, tirámos uma linha de aviso do código sobre os valores das palavras-passe no `.env` (fica a nota
   «linha omitida»). Trocámos também o nome de utilizador do Windows por `<utilizador>`. Depois da execução, o
   `guarda.py` passou a obter os caminhos sem o nome escrito à mão; o comportamento é o mesmo.

**Defeitos do README** (documentação; a regra diz que não mudam a leitura; corrigem-se depois, num commit só de
documentação):
- o passo 12 diz «249 testes, ≈ 1 min». No commit `bc02e2c`, `pytest -m unitario` reúne 575 testes (574
  aprovados e 1 ignorado, por falta do pandoc) e demora 3 min 14 s;
- o passo 7 não tem a linha do `verificar_fase4`, ao contrário dos passos 8 e 10;
- o espaço em disco indicado para o DW (2,6 GB) é o do DW principal (2 620 MB na revisão). Um DW novo ocupa 2,9 GB,
  porque as tabelas de `stg` ficam com a última carga (no DW principal, seis das oito estão vazias);
- o passo 5 diz que o `criar_dw` «aplica database/dw/01–17», mas no commit `bc02e2c` são 18 ficheiros.

## 3. Passos (`registo_guarda.jsonl`; saídas em `saidas/`)

Antes de cada passo, a guarda (`guarda.py`) confirmou: a raiz do projeto (o clone); o `current_database()` das duas
ligações PostgreSQL (`visuelle_origem_e2e_20261215` e `visuelle_dw_e2e_20261215`); a base MongoDB
(`reviews_amazon_e2e`); e as portas (15434, 15433 e 17017). Nos passos do MongoDB, fez também um `ping` ao servidor.
A memória do processo é a memória comprometida (privada) máxima do processo Python, lida de um Job Object do
Windows. A dos contentores é o máximo do `docker stats`, amostrado a cada 3 s; inclui a cache de páginas. O Metabase
principal ficou ligado, sem uso (≈ 1,1 GiB).

| Passo | Comando (`python …`) | Duração (s) | Código | Processo (MiB) | Origem / DW / MongoDB (MiB) | Cache WSL libertada |
|---|---|---:|---:|---:|---|---|
| 1 | `-m venv .venv` + `-m pip install -r requirements.lock` | 206 | 0 | — | — | — |
| 3 | `-m src.config` | 0,8 | 0 | 34 | 460 / 2 357¹ / 1 246 | |
| 3 | `-m src.utils.integridade verificar` | 1,0 | 0 | 35 | — | |
| 3 | `-m src.utils.bd` | 6,6 | 0 | 37 | — | |
| 4 | `-m src.bootstrap.importar_origem` | 91,8 | 0 | 1 440 | 743 / 166 / 879 | sim |
| 5 | `-m src.bootstrap.criar_dw` | 5,6 | 0 | 38 | 608 / 166 / 880 | |
| 5 | `-m src.main_etl --etapa dimensoes --data-referencia 2020-02-24` | 10,8 | 0 | 181 | 306 / 167 / 620 | sim |
| 6 | `-m src.bootstrap.criar_dw --atualizar` («nada a aplicar») | 2,9 | 0 | 39 | — | |
| 6 | `-m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24` | 220,1 | 0 | **1 665** | 594 / 1 310 / 883 | sim |
| 7 | `-m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24` | 8,3 | 0 | 187 | 594 / 1 355 / 726 | |
| 7 | `-m src.utils.verificar_fase4` (30/30) | 7,9 | 0 | 184 | 602 / **1 365** / 888 | |
| 8 | `-m src.main_analise --etapa todas --data-referencia 2020-02-24` | **998,7** | 0 | 1 168 | 176 / 1 083 / 890 | sim |
| 8 | `-m src.utils.verificar_fase5` (18/18) | 6,4 | 0 | 37 | — | |
| 8 | `-m src.utils.verificar_fase6` (13/13) | 18,5 | 0 | 37 | — | |
| 8 | `-m src.analise.artefactos` (5 artefactos, SHA-256 conferido) | 3,5 | 0 | 330 | — | |
| 8 | `-m src.analise.experiencia_robustez --data-referencia 2020-02-24` | 153,8 | 0 | 391 | 172 / 171 / 882 | sim |
| 8 | `-m src.analise.experiencia_atributo_2018 --data-referencia 2020-02-24` | 10,4 | 0 | 385 | — | |
| 10 | `-m src.bootstrap.configurar_mongo` | 2,5 | 0 | 42 | — | |
| 10 | `-m src.bootstrap.importar_reviews` | 147,5 | 0 | 313 | 164 / 169 / 1 338 | sim |
| 10 | `-m src.bootstrap.criar_dw --atualizar` («nada a aplicar») | 3,1 | 0 | 39 | — | |
| 10 | `-m src.main_etl --etapa reviews --modo inicial --data-referencia 2020-02-24` | 310,2 | 0 | 719 | 174 / 526 / **1 541** | sim |
| 10 | `-m src.utils.verificar_fase9` (14/14) | 58,3 | 0 | 432 | 171 / 531 / 1 529 | sim |
| 10 | `-m src.analise.experiencia_reviews --data-referencia 2020-02-24` | 17,9 | 0 | 395 | — | sim |
| — | `-m pytest -m unitario` (574 aprovados, 1 ignorado; descritivo) | 196,4 | 0 | 421 | — | |
| — | `verificar_fase4`, `5`, `6` e `9`, depois de todos os passos | 7,4 + 6,1 + 18,3 + 56,2 | 0 | 433 | — | |

¹ Cache do DW principal, deixada pela impressão digital tirada antes; não vem dos passos.

- **Tempo:** soma das durações dos 22 comandos dos passos 3 a 10, 2 086,6 s (34 min 47 s); com o passo 1, 38 min
  13 s. Em tempo de relógio, os passos 3 a 10 foram das 11:04:02 às 11:43:01 (39 min), com a guarda e a libertação da
  cache entre comandos. Por passo: 3, 8 s; 4, 92 s; 5,
  16 s; 6, 223 s; 7, 16 s; 8, 1 191 s (19 min 51 s); 10, 540 s (9 min). Mais 3 min 14 s da bateria unitária e
  1 min 28 s da 2.ª ronda dos verificadores. As comparações levaram 6 min: PostgreSQL, 37 s; MongoDB, 314 s;
  diagnóstico, poucos segundos. O registo previa 1 h a 1 h 30 min para os passos e 20 a 30 min para as comparações.
- **Memória:** o pico de um processo foi 1 665 MiB (carga dos factos internos). Os picos dos contentores foram
  743 MiB na origem, 1 365 MiB no DW e 1 541 MiB no MongoDB, em passos diferentes.
- **Disco:** as bases temporárias ocupavam, no fim, 863 MB (origem), 2 857 MB (DW) e 850 MB (MongoDB: 681 MB de
  dados e 169 MB de índices); o `.venv`, 485 MB. O disco livre do Windows quase não mudou (25,5 GB no início, 24,97 GB
  no fim), porque o disco virtual do Docker reaproveitou espaço que já tinha reservado. Por isso, medimos as bases
  e não o disco livre.

## 4. Comparação, tabela a tabela (`comparar.py`, `comparacao_pg.json`, `saidas/comparacao_pg.txt`)

Sessões só de leitura, com `extra_float_digits = 1`, `TimeZone = 'UTC'` e `DateStyle = 'ISO, YMD'`. Por tabela,
contagem e soma de `hashtext(row(colunas de negócio)::text)`, sem as colunas técnicas da lista fechada.

**Têm de ser iguais (DW: 32 de 33; origem: 9 de 9):**

| Tabela | Linhas (principal) | Linhas (temporária) | Resultado | Colunas técnicas excluídas |
|---|---:|---:|---|---|
| `ctl.ficheiro_externo` | 1 | 1 | igual | `copia_landing`, `execucao_id`, `recebido_em` |
| `ctl.quarentena` | 14 631 | 14 631 | igual | `quarentena_id`, `execucao_id`, `criado_em`, `ultima_execucao_id`, `ultima_detecao_em` |
| `ctl.regra_qualidade` | 13 | 13 | igual | — |
| `ctl.script_sql` | 18 | 18 | **difere** | `aplicado_em`, `modo` |
| `ctl.watermark` | 9 | 9 | igual | `execucao_id`, `atualizado_em` |
| `dw.dim_atributo` | 98 | 98 | igual | — |
| `dw.dim_data` | 2 922 | 2 922 | igual | — |
| `dw.dim_loja` | 129 | 129 | igual | `atualizado_em` |
| `dw.dim_modelo` | 26 | 26 | igual | — |
| `dw.dim_produto` | 5 579 | 5 579 | igual | `atualizado_em` |
| `dw.fact_compra` | 3 150 684 | 3 150 684 | igual | `execucao_id` |
| `dw.fact_interesse_pesquisa` | 21 120 | 21 120 | igual | `execucao_id` |
| `dw.fact_opiniao_atributo` | 6 433 | 6 433 | igual | `execucao_id` |
| `dw.fact_previsao` | 56 881 | 56 881 | igual | `execucao_id` |
| `dw.fact_relatorio_vendas` | 1 280 416 | 1 280 416 | igual | `execucao_id` |
| `dw.fact_reposicao` | 939 678 | 939 678 | igual | `execucao_id` |
| `dw.fact_tendencia_atributo` | 13 685 | 13 685 | igual | `execucao_id` |
| `ml.antecedencia_deteccao` | 5 | 5 | igual | `execucao_id` |
| `ml.avaliacao_deteccao` | 76 | 76 | igual | `execucao_id` |
| `ml.comparacao_atributo` | 126 | 126 | igual | `execucao_id` |
| `ml.comparacao_reviews` | 108 | 108 | igual | `execucao_id` |
| `ml.curva_espera_deteccao` | 70 | 70 | igual | `execucao_id` |
| `ml.painel_par_semana` | 4 521 954 | 4 521 954 | igual | — |
| `ml.persistencia_alertas` | 8 | 8 | igual | `execucao_id` |
| `ml.robustez_deteccao` | 28 | 28 | igual | `execucao_id` |
| `ml.robustez_leitura` | 7 | 7 | igual | `execucao_id` |
| `ml.sensibilidade_par_ativo` | 9 | 9 | igual | `execucao_id` |
| `ml.variaveis_produto_d14` | 5 577 | 5 577 | igual | — |
| `raw.compra_cliente` | 3 150 685 | 3 150 685 | igual | `execucao_id` |
| `raw.desconto_semanal` | 1 280 416 | 1 280 416 | igual | `execucao_id` |
| `raw.gtrends_interesse` | 21 120 | 21 120 | igual | `execucao_id` |
| `raw.reposicao` | 939 679 | 939 679 | igual | `execucao_id` |
| `raw.venda_semanal_relatorio` | 1 280 416 | 1 280 416 | igual | `execucao_id` |
| `origem.cliente` | 665 285 | 665 285 | igual | — |
| `origem.compra_cliente` | 3 184 162 | 3 184 162 | igual | — |
| `origem.desconto_semanal` | 1 282 200 | 1 282 200 | igual | — |
| `origem.importacao` | 4 | 4 | igual | `importado_em` |
| `origem.lancamento_produto_loja` | 106 850 | 106 850 | igual | — |
| `origem.loja` | 129 | 129 | igual | — |
| `origem.produto` | 5 577 | 5 577 | igual | — |
| `origem.reposicao` | 949 766 | 949 766 | igual | — |
| `origem.venda_semanal_relatorio` | 1 282 200 | 1 282 200 | igual | — |

Nenhuma tabela existe só numa das bases, e as colunas são as mesmas nas duas.

**Podem diferir (17; só a contagem, fora do critério):**

| Tabela | Principal | Temporária |
|---|---:|---:|
| `ctl.erro` | 0 | 0 |
| `ctl.execucao` | 115 | 13 |
| `ctl.quarentena_detecao` | 33 858 | 14 853 |
| `raw.lancamento_produto_loja` | 106 850 | 106 850 |
| `raw.loja` | 129 | 129 |
| `raw.produto` | 5 577 | 5 577 |
| `raw.produto_marco` | 5 577 | 5 577 |
| `raw.produtos_amazon` | 448 080 | 448 080 |
| `raw.reviews_amazon` | 2 553 348 | 1 276 674 |
| `stg.compra_cliente` | 0 | 3 150 684 |
| `stg.interesse_pesquisa` | 0 | 21 120 |
| `stg.loja` | 129 | 129 |
| `stg.opiniao_atributo` | 0 | 6 433 |
| `stg.produto` | 5 577 | 5 577 |
| `stg.produtos_amazon` | 0 | 24 821 |
| `stg.relatorio_vendas` | 0 | 1 280 416 |
| `stg.reposicao` | 0 | 939 678 |

`raw.reviews_amazon` tem, no DW principal, as duas extrações da P-07; na temporária, uma.

**MongoDB** (`comparar_mongo.py`, `comparacao_mongo.json`): por coleção, contagem e SHA-256 dos documentos em
Extended JSON canónico, com as chaves ordenadas, por ordem de `_id`.

| Coleção | Principal | Temporária | Resultado |
|---|---:|---:|---|
| `reviews` | 1 276 674 | 1 276 674 | igual (SHA-256 `1ff50549…`) |
| `produtos` | 448 080 | 448 080 | igual (SHA-256 `c3f7129a…`) |
| `cargas` (pode diferir) | 2 | 1 | — |

## 5. A diferença e o seu diagnóstico (`diagnostico.py`, `diagnostico.json`)

O diagnóstico por linha foi feito e gravado antes de apagar as bases.
- `ctl.script_sql`, com a chave `nome`: 18 linhas de cada lado; nenhuma só de um lado. Há 6 com a mesma chave e
  conteúdo diferente (`12_reviews.sql`, `13_avaliacao_alertas.sql`, `14_metricas_smape_rmse.sql`,
  `15_vista_loja_semana.sql`, `16_robustez_e_correcoes.sql` e `17_comentario_google_trends.sql`), só na coluna
  `sha256`. A tabela não tem colunas `double precision`.
- **Causa.** Na base temporária, o `criar_dw` registou o SHA-256 dos ficheiros tal como o Git os escreveu no clone
  em Windows (CRLF). No DW principal, estes 6 ficheiros foram aplicados com `--atualizar` entre 09/11 e 11/12
  (`aplicado_em`), e o SHA-256 registado é o da variante com fins de linha LF. Os 01 a 11 e o 18 foram registados
  com CRLF, nos dois lados. Com os fins de linha normalizados, os 18 SHA-256 coincidem (`precondicoes.txt`).
- **Categoria:** (a) história do DW principal: o valor registado depende da cópia de trabalho de onde cada ficheiro
  foi aplicado. Não é (d): nenhum passo falhou nem deu um resultado errado. O próprio código trata as duas variantes
  como o mesmo script (`criar_dw.py:68-72`, usado na recusa de scripts alterados, ETL-09).
- **Efeito nos números publicados:** nenhum. `ctl.script_sql` só regista os scripts SQL aplicados, e nenhum número
  do relatório sai dela. Pelas regras do registo, não se mudou código (só a categoria d o pediria), nem o critério,
  nem a lista fechada, nem o DW principal.
- **Previsão:** o registo previa «equivalente» e apontava três lugares prováveis para diferenças: `ctl.quarentena`,
  as tabelas `ml` com vírgula flutuante e as `raw` de incrementos. Nenhum deles difere: as `ml` são iguais pelo critério
  e o `pip freeze` é o mesmo. A diferença apareceu num lugar que o registo não previu. Mesmo assim, não foi uma
  surpresa: a mistura de fins de linha já estava documentada no repositório antes do registo (commit `ab9c858`, §1),
  e a verificação das pré-condições mostrou-a antes de correr os passos.

## 6. Impressões digitais das bases principais (`impressao.py`; `impressao_antes.json` e `impressao_depois.json`)

| Base | Tabelas ou coleções | Antes = depois |
|---|---:|---|
| `visuelle_origem` | 9 | sim |
| `visuelle_dw` | 50 | sim |
| `visuelle_dw_demo_inst` | 50 | sim |
| `reviews_amazon` (MongoDB) | 3 | sim |

O script do orquestrador (`impressao.sh`, 25 tabelas de `dw`, `ml`, `ctl.watermark` e `ctl.regra_qualidade`) deu o
mesmo ficheiro antes e depois (`impressao_dw_antes.tsv` e `impressao_dw_depois.tsv`, MD5
`c9b0c35690a28598e7afb7319ba3de69`). O `metabase_app` ficou de fora, como no registo.

## 7. Aplicação da regra de leitura

| Condição de «equivalente» | Resultado |
|---|---|
| Todos os passos com código de saída 0 | sim (27 comandos e a instalação do `.venv`) |
| Verificadores 30/30, 18/18, 13/13 e 14/14 | sim, nas duas rondas |
| Todas as tabelas que têm de ser iguais são iguais (DW, origem e MongoDB) | **não**: 41 de 42 tabelas e 2 de 2 coleções; difere `ctl.script_sql` |
| Impressões digitais das bases principais iguais antes e depois | sim |

Nenhum passo falhou («interrompida»), e as impressões digitais não mudaram («inconclusiva»). Os passos terminaram e
uma tabela que tem de ser igual difere, por isso a leitura é **«não equivalente»**. A categoria (a) não muda a
leitura.

As regras de leitura só se aplicam a uma execução feita. Antes delas, o desenho manda não começar se uma pré-condição
falhar, e a 3.ª falhou (§1). Por isso, publica-se assim: pelo desenho registado, a reprodução não devia ter começado;
começou, por um desvio declarado; e a regra de leitura aplicada à execução feita dá «não equivalente», pela mesma
diferença.

## 8. Limpeza

- `DROP DATABASE visuelle_dw_e2e_20261215 WITH (FORCE)` e `DROP DATABASE visuelle_origem_e2e_20261215 WITH (FORCE)`,
  as duas a partir da base `postgres` (confirmada com `current_database()`).
- No MongoDB, confirmámos que a base era `reviews_amazon_e2e` e corremos `dropAllUsersFromDatabase` (2 utilizadores)
  e `dropDatabase`.
- O clone foi apagado, com o `.venv` e o `.env` (a pasta `e2e` já não existe).
- **Bases que ficaram:** no servidor do DW, `metabase_app`, `postgres`, `visuelle_dw`, `visuelle_dw_antes`,
  `visuelle_dw_demo` e `visuelle_dw_demo_inst`; no da origem, `postgres` e `visuelle_origem`; no MongoDB, `admin`,
  `config`, `local` e `reviews_amazon`. Ficaram 0 utilizadores da `reviews_amazon_e2e` e os 2 da `reviews_amazon`.

## 9. Ficheiros desta pasta

`comum.py`, `guarda.py`, `impressao.py`, `comparar.py`, `comparar_mongo.py` e `diagnostico.py` são as ferramentas,
todas só de leitura nas bases, exceto o comando que a guarda corre. Os registos são estes: `precondicoes.txt`,
`pip_freeze_*.txt`, `registo_guarda.jsonl` (o `.gitignore` deixa de fora os `*.jsonl`; `registo_guarda.json` é a mesma lista, versionável), `saidas/` (uma saída por comando), `impressao_*.json`,
`impressao_dw_*.tsv`, `comparacao_pg.json`, `comparacao_mongo.json` e `diagnostico.json`. Não há chaves de clientes
nem de utilizadores: as comparações gravam só contagens e somas, e o diagnóstico só grava chaves de exemplo em
tabelas sem dados pessoais (aqui, os nomes dos ficheiros SQL).

## 10. Texto a publicar (proposta; aplica-se fora desta pasta)

### 10.1 Secção nova em `docs/validacao_e2e.md`

> ## 7. Reprodução de raiz do sistema final num clone limpo (E23, 15/12/2026)
>
> Pré-registo: P-22 em `docs/ideias.md` (commit `8abf2e7`, de 14/12/2026, antes do clone). Evidência:
> `docs/auditoria/e2e-2026-12-15/` (`resultados.md`).
>
> **O que já se sabia.** Foi a terceira reprodução a partir de bases vazias, e todas foram feitas pelo grupo, com apoio
> de IA. As duas anteriores eram do sistema de então: a de 31/10, em Linux, só da cadeia de dados e análise (25 de 39
> tabelas iguais e 14 diferentes, todas técnicas ou de histórico, §4); e a de 07–08/11, em Windows, num clone limpo e
> numa stack Compose isolada, com o Metabase. Nenhuma incluiu o MongoDB, as experiências das reviews e de robustez,
> nem as correções P-04 a P-07. A lista fechada das tabelas que podem diferir foi feita conhecendo essas 14
> diferenças e as contagens do DW principal, por isso não é uma previsão cega. A mistura de fins de linha em
> `ctl.script_sql` do DW principal (ver abaixo) já estava documentada no repositório antes do registo (commit
> `ab9c858`), mas o registo não a previu.
>
> **O que se fez.** No computador do grupo, clonámos o repositório no commit `bc02e2c` (ponta do ramo `excelencia`)
> para uma pasta fora do OneDrive. Instalámos um `.venv` novo com o `requirements.lock`, e o `pip freeze` ficou
> igual ao do ambiente principal. Criámos bases temporárias vazias nos mesmos servidores e corremos os passos 1, 3 a
> 8 e 10 do README, um de cada vez. Antes de cada passo, uma guarda confirmava a raiz do projeto, as bases e as
> portas. Ficaram de fora, como registado, os comandos `docker compose`, o Metabase, os micro-lotes, a bateria com
> bases e o relatório.
>
> **Pré-condição falhada.** Em 6 dos 18 scripts do DW, o SHA-256 do ficheiro no clone não era o registado no DW
> principal (a diferença está só nos fins de linha; ver abaixo). O registo mandava não começar. Começámos na mesma e
> declarámos o desvio. A mesma diferença conta como diferença na comparação.
>
> **Resultado.**
> - Terminaram todos com código 0: a instalação do `.venv`, os 22 comandos dos passos 3 a 10, a bateria unitária e
>   uma 2.ª ronda dos quatro verificadores. A soma das durações dos comandos foi de 38 min: 34 min 47 s nos passos 3
>   a 10 e 3 min 26 s na instalação do `.venv`.
> - Os verificadores deram 30/30, 18/18, 13/13 e 14/14 nas bases temporárias.
> - 41 das 42 tabelas que têm de ser iguais (32 de 33 no DW e as 9 da origem) têm a mesma contagem e a mesma soma de
>   `hashtext`, com os valores de vírgula flutuante escritos com todos os dígitos. No MongoDB, `reviews` (1 276 674
>   documentos) e `produtos` (448 080) têm o mesmo SHA-256.
> - Difere `ctl.script_sql`: 6 das 18 linhas (`12_reviews.sql` a `17_comentario_google_trends.sql`) têm outro
>   SHA-256. No DW principal, estes 6 foram aplicados com `--atualizar` e ficaram com o SHA-256 da variante LF; os
>   outros 12 ficaram com o da variante CRLF. Na base temporária, os 18 têm o da variante CRLF, como o Git escreve os
>   ficheiros num clone em Windows. Com os fins de linha normalizados, os 18 coincidem, e o `criar_dw` já trata as
>   duas variantes como o mesmo script (`src/bootstrap/criar_dw.py:68-72`). Causa: história do DW principal
>   (categoria a). Com o critério registado, nenhum clone feito da forma normal podia reproduzir essa mistura.
> - As impressões digitais das bases principais (`visuelle_origem`, `visuelle_dw`, `visuelle_dw_demo_inst` e
>   `reviews_amazon`) ficaram iguais antes e depois.
>
> **Leitura, pela regra registada: «não equivalente»,** porque uma tabela da lista das que têm de ser iguais
> difere. Pelo desenho registado, a reprodução nem devia ter começado, por causa da pré-condição falhada. Nenhum dos
> dois caminhos dá «equivalente». A diferença está no registo dos scripts SQL aplicados, e não nos dados: as tabelas
> de negócio (`dw`, `ml`, `raw` de incrementos e `origem`) e as coleções MongoDB são iguais. Nenhum número publicado
> vem dos SHA-256 de `ctl.script_sql`, por isso nenhum muda. Não mudámos código, nem o critério, nem o DW principal.
>
> **Limites.** Foi o próprio grupo, com apoio de IA, noutra pasta da mesma máquina e nos mesmos servidores
> (contentores). Não é uma reprodução noutra máquina, nem por outra pessoa, nem por alguém de fora do grupo (P-23).
> Não testa a criação dos contentores e dos volumes, nem o arranque do MongoDB. A comparação registada soma, por
> tabela, códigos `hashtext` de 32 bits: é uma impressão digital da tabela, e não uma comparação linha a linha.

### 10.2 Caixa de requisitos no README

> **Requisitos medidos** (reprodução de raiz, 15/12/2026, no computador do grupo: Windows 11, Docker/WSL2 com 8 CPU
> e 15,4 GiB, Python 3.14.7; contentores já criados, sem o Metabase nem os micro-lotes):
> - **Tempo:** cerca de 38 min de execução dos comandos dos passos 1, 3 a 8 e 10 (39 min de relógio nos passos 3 a
>   10). Os mais longos são a análise do passo 8 (≈ 17 min) e as reviews do passo 10 (≈ 9 min). Não inclui a criação
>   dos contentores (passo 2).
> - **Memória:** pico de 1,6 GiB num processo Python (carga dos factos internos). Os contentores chegaram a 0,7 GiB
>   (origem), 1,3 GiB (DW) e 1,5 GiB (MongoDB), segundo o `docker stats`, que inclui a cache.
> - **Disco:** origem 0,9 GB, DW 2,9 GB, MongoDB 0,9 GB e `.venv` 0,5 GB.
> - **Sem dados:** só a bateria unitária, `python -m pytest -m unitario` (575 testes, ≈ 3 min), que a CI corre sem
>   bases nem `.env`.

### 10.3 Relatório

- Frase registada: «reprodução de raiz no computador do grupo, a partir de um clone limpo, em bases temporárias nos
  mesmos servidores».
- Linha curta, para a Tab. 8.11 e o §8.6: «Reprodução de raiz no computador do grupo, a partir de um clone limpo, em
  bases temporárias nos mesmos servidores (E23, 15/12/2026): não equivalente pela regra registada. 41 de 42 tabelas e
  2 de 2 coleções iguais; difere o SHA-256 de 6 scripts em `ctl.script_sql`, só por fins de linha (história do DW
  principal, já documentada antes do registo). Começou apesar de uma pré-condição falhada pela mesma diferença
  (desvio declarado). Nenhum número publicado muda.»
- §9.2.5: a linha «noutra máquina, por outra pessoa» continua por validar (P-23). A reprodução de raiz não testa os
  contentores, os volumes nem o arranque do MongoDB.
- Os outros lugares do registo (Tab. 8.13, cap10:30, a tabela dos objetivos (O8), Resumo e Abstract, anexos F e H)
  seguem a nota de numeração de 15/12 na P-22.

## 11. Revisão cética (15/12/2026)

Revimos o registo, as ferramentas, os registos e a comparação, e repetimos algumas verificações, só de leitura.

- **Critério.** O `comparar.py` tem as 17 tabelas que podem diferir e as colunas técnicas exatamente como na P-22.
  Não se acrescentou nenhuma tabela nem coluna depois de ver a diferença: o `sha256` de `ctl.script_sql` continua a
  contar. As 50 tabelas do DW e as 9 da origem existem nas duas bases, com as mesmas colunas. O `comparar.py` (11:07)
  e o `diagnostico.py` (11:12) são anteriores à comparação (11:48 UTC).
- **Leitura.** Sai da regra: 41 de 42 tabelas e 2 de 2 coleções iguais, logo «não equivalente». Corrigimos o
  enquadramento da 3.ª pré-condição, que estava descrita como cumprida «pelo fim que o registo lhe dá». Passa a
  desvio ao desenho registado (§1, §2 e §7), porque o registo manda não começar.
- **O que já se sabia.** Acrescentámos que a mistura de fins de linha estava documentada no commit `ab9c858`, 37 min
  antes do registo, e que, com o critério registado, um clone feito da forma normal não podia dar «equivalente».
- **Causa confirmada.** Recalculámos os SHA-256 dos 18 scripts a partir dos blobs de `bc02e2c` e comparámo-los com
  `ctl.script_sql` do DW principal: 01–11 e 18 coincidem com a variante CRLF, e 12–17 com a variante LF.
- **Impressão digital do DW principal.** Voltámos a correr `impressao.sh visuelle_dw` às 12:08 UTC: 25 tabelas e
  MD5 `c9b0c35690a28598e7afb7319ba3de69`, igual ao de antes e ao de depois. O `impressao_antes.json` e o
  `impressao_depois.json` só diferem nas horas.
- **Limpeza.** Não há bases `*_e2e*` no `pg_database` dos dois servidores: ficam `metabase_app`, `postgres`,
  `visuelle_dw`, `visuelle_dw_antes`, `visuelle_dw_demo` e `visuelle_dw_demo_inst` num, e `postgres` e
  `visuelle_origem` no outro (mais os `template0` e `template1`). O `listDatabases` do MongoDB dá `admin`, `config`,
  `local` e `reviews_amazon`, e só há utilizadores da `admin` e da `reviews_amazon`. A pasta
  `C:\Users\<utilizador>\e2e` já não existe.
- **Registos.** Não têm valores de `cliente_id` nem de `user_id`, nem identificadores da Amazon, nem o nome de
  utilizador do Windows. Não há segredos além dos valores de desenvolvimento que já estão versionados no
  `.env.example`. Apagámos o `saidas/x`, um ficheiro vazio que tinha sobrado.
- **Textos.** Fizemos também estas correções:
  - o tempo passa a ser descrito como soma das durações dos comandos, com o tempo de relógio ao lado;
  - a memória passa a GiB, em todos os valores;
  - «iguais bit a bit» passa a «iguais pelo critério registado», porque uma soma de `hashtext` não prova igualdade
    bit a bit;
  - no DW principal, estão vazias seis das oito tabelas de `stg`, e não as oito;
  - acrescentámos mais um defeito do README (passo 5, «01–17»).
- **O que fica por notar.** O `guarda.py` desta pasta foi mudado depois da execução, para obter os caminhos sem o nome
  de utilizador (desvio 7). O `saidas/comparacao_mongo.txt` é uma transcrição do JSON (desvio 6).
