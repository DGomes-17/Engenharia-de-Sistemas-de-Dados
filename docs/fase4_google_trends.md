# Fase 4 — Integração do Google Trends

**Estado:** ✅ concluída a 31/10/2026. No computador do grupo: `verificar_fase4` 30/30 e 137 passed, 6 deselected, sem avisos. Na Fase 5, o `verificar_fase4.py` passou a aceitar os ficheiros 08–09 e os watermarks `analise.*` (ver `fase5_analise.md` §12).

## 1. Objetivo

Integrar `vis2_gtrends_data.csv` como **fonte externa de natureza distinta**. Distingue-se das fontes internas em quatro aspetos:

| Aspeto | Fontes internas | Google Trends |
|---|---|---|
| Origem | sistema da empresa | fornecedor externo |
| Canal | base de dados | ficheiro CSV |
| Grão | linha de talão | termo × semana |
| Semântica | unidades | índice relativo 0–100, normalizado por série |

São dados estruturados. O CSV é **lido diretamente pelo ETL em Python** e não passa por `visuelle_origem`, que não foi alterada.

Os pontos de controlo da Fase 3 mantêm-se:
- watermark e data de referência;
- uma transação por carga;
- carga idempotente;
- quarentena com identidade estável;
- nenhuma informação futura.

**Nota metodológica.** A análise exploratória não encontrou ganho preditivo do Google Trends:
- efeito nulo nos testes placebo;
- nunca melhora a previsão por atributo (entre −0,3% e −4%).

Esta fase só integra a fonte de forma correta. O facto e a documentação não afirmam que o índice antecipa a procura. A utilidade será reavaliada, de forma honesta, nas Fases 5 e 6.

## 2. O ficheiro (valores reais, confirmados)

| Medida | Valor |
|---|---|
| Semanas | **220**, de 2015-10-05 a 2019-12-16, contínuas, todas segundas-feiras |
| Termos | **96**: 27 categorias, 10 cores, 59 tecidos; todos correspondem a um atributo |
| Valores | 220 × 96 = **21 120** |
| `-1` (série indisponível) | **660**, que são 3 termos × 220 semanas: `polyviscous`, `muslin cotton or silk`, `fluid polyviscous` |
| Zeros (interesse residual, valor real) | **1 243** |
| Valores válidos | **20 460**, soma exata 1 050 882,6 |
| Valores fora de [0, 100] ou vazios | 0 |
| Valores não inteiros | 350, todos com uma casa decimal, só em `trapeze dress` e `shirt dress` |
| Séries esparsas (> 50% de zeros) | **6**: `gitana skirt`, `dainetto`, `viscose twill`, `milano stitch`, `shiny jersey`, `chambree` |
| Séries com máximo < 100 | 13 (por exemplo `brown`, `blue`, `grey`); fica só como observação, sem regra |

Isto confirma a expectativa da análise exploratória (220 × 96, 660 nulos), com uma diferença: a proposta técnica referia **8** séries esparsas. Com a regra do catálogo (Q10, **mais de 50%** de zeros) são **6**. O número 8 corresponde a um limiar de 40%, que acrescentaria `scuba crepe` (40,9%) e `medium cardigan` (40,0%). Mantém-se a regra aprovada (I44).

## 3. Ficheiros

| Ficheiro | Novo/alterado | Função |
|---|---|---|
| `database/dw/07_google_trends.sql` | novo | `ctl.ficheiro_externo`, `raw.gtrends_interesse`, `stg.interesse_pesquisa`, `dw.fact_interesse_pesquisa`, índice único `dim_atributo.termo_pesquisa`, Q09 e Q10 atualizadas no catálogo |
| `src/etl/extratores/extract_gtrends.py` | novo | lê o CSV, verifica o SHA-256, faz a cópia datada em `data/landing/gtrends/`, passa de largo a longo e aplica a janela de disponibilidade |
| `src/etl/transforms/transform_gtrends.py` | novo | Q09 (−1, vazio ou fora de [0, 100] → `NULL`); 0 mantém-se; classificação das séries |
| `src/etl/loaders/loader.py` | alterado | facto `fact_interesse_pesquisa` na carga idempotente; Q08 por termo |
| `src/main_etl.py` | alterado | etapa `google_trends` com `--modo inicial\|incremental` |
| `src/bootstrap/criar_dw.py` | alterado | inclui `07_google_trends.sql` (criação nova e `--atualizar`) |
| `tests/test_fase4_google_trends.py` | novo | 23 testes (§8) |
| `tests/test_fase2_dw.py`, `tests/test_fase3_factos.py` | alterados | adaptações aos objetos novos (§9) |
| `docs/diagramas/modelo_dw_fase4.mmd` / `.png` | novo | diagrama do Google Trends no DW |

## 4. Fluxo de uma carga

```
python -m src.main_etl --etapa google_trends --modo inicial|incremental --data-referencia AAAA-MM-DD

0. verificações prévias (só leitura): o modo é compatível? dim_atributo tem termos? (senão: CARGA RECUSADA, nada escrito)
1. lê vis2_gtrends_data.csv UMA vez para memória; SHA-256 desses bytes = manifesto? (senão: falha, nada carregado)
2. cópia datada data/landing/gtrends/vis2_gtrends_data_<AAAAMMDD>_<sha16>.csv (só se o conteúdo ainda não tiver cópia)
3. largo (96 colunas) -> longo (termo x semana), sem alterar valores
4. UMA transação no DW:
     bloqueio da fonte + watermark (FOR UPDATE)
     ctl.ficheiro_externo (uma linha por conteúdo)
     janela: semana + 7 <= referência  e  semana > watermark           -> raw.gtrends_interesse (-1 preservado)
     transformação (Q09)                                                -> stg.interesse_pesquisa
     quarentena: Q09 por termo; Q08 se um termo/semana não tiver dimensão
     facto: INSERT ... ON CONFLICT (atributo_key, data_key) DO UPDATE ... WHERE algo mudou
     se chegaram semanas novas: qualidade das séries -> dim_atributo (tem_serie_gt, qualidade_gt) + Q10
     watermark: maior semana carregada + data de referência
   COMMIT  (qualquer erro -> ROLLBACK; execução 'falha' + ctl.erro; watermark não avança)
```

### Disponibilidade temporal

Cada data do ficheiro é a **segunda-feira de início da semana**. Uma semana só está disponível quando já terminou: `semana + 7 dias ≤ data de referência`. É a mesma regra das fontes semanais da Fase 3.

| Data de referência | Último índice disponível |
|---|---|
| Domingo, 2015-10-11 | nenhum: a primeira semana (5 a 11 de outubro) ainda não terminou |
| Segunda, 2015-10-12 | semana de 2015-10-05 |
| Quarta, 2015-10-14 | semana de 2015-10-05: a semana corrente não entra |
| 2019-12-22 | semana de 2019-12-09 |
| 2019-12-23 | semana de 2019-12-16, a última do ficheiro |
| 2020-02-24 (referência de trabalho) | série completa; não há mais semanas |

Como o ficheiro termina a 2019-12-16, nas semanas seguintes (até 2020-02-23) o índice fica **indisponível**. Os modelos com Google Trends são avaliados só até dezembro de 2019 (ponto 6 do plano).

### Etapa separada

`google_trends` não corre a etapa `dimensoes`, porque `dim_atributo` não depende da data de referência: é um catálogo. Recusa-se a correr se `dim_atributo` ainda não tiver termos. Também não depende de `factos_internos` e pode correr antes ou depois.

## 5. Facto `fact_interesse_pesquisa`

| Coluna | Tipo | Significado |
|---|---|---|
| `atributo_key` (PK, FK `dim_atributo`) | integer | categoria, cor ou tecido (> 0; sem membros especiais) |
| `data_key` (PK, FK `dim_data`) | integer | segunda-feira de início da semana |
| `indice_interesse` | double precision, `NULL` | índice 0–100; **`NULL` = indisponível**; **0 = interesse residual (valor real)** |
| `valor_em_falta` | boolean | Q09; `CHECK (valor_em_falta = indice_interesse IS NULL)` |
| `execucao_id` (FK `ctl.execucao`) | bigint | linhagem |

Os `CHECK` limitam o índice a [0, 100] e exigem uma chave de atributo positiva.

- **Tipo de facto:** snapshot periódico; grão atributo × semana.
- **O índice é relativo a cada série:** não se compara entre termos (o 100 de `blue` não é o 100 de `red`) e **não é uma medida de procura**.
- **A escala usa o futuro, e o facto guarda-a tal como vem** (achado ML-02 da auditoria final, [ADR-0021](decisoes/ADR-0021-escala-do-google-trends.md)). Cada termo vem normalizado a 100 no máximo de toda a janela de recolha, e em 28 dos 96 termos esse máximo cai em 2019 (24 dos 80 que chegam a 100, mais 4 dos 13 que nunca lá chegam; 3 termos não têm dados). O facto fica como cópia fiel da fonte; a correção está no consumo: as variáveis do produto reescalam cada termo por 100 / máximo das semanas já terminadas. Na execução de 2026-12-10, só o M1 e o M3 mudaram, a previsão por atributo ficou igual (126 comparações, diferença máxima 0) e o Google Trends continua sem ganho consistente ([fase5_analise.md](fase5_analise.md) §7.6).
- **Ausência de dados vs zero:** um −1 do fornecedor nunca vira 0, e um 0 nunca vira `NULL`. Ambos são testados valor a valor.

### `dim_atributo` (preenchida nesta fase)

| Campo | Regra | Resultado à data 2020-02-24 |
|---|---|---|
| `tem_serie_gt` | há pelo menos um valor válido nas semanas já carregadas | 93 sim, 3 não |
| `qualidade_gt` | `em_falta` (sem valores) / `esparsa` (> 50% de zeros nos valores existentes) / `valida` | 3 / 6 / 87 |

A qualidade é calculada com as semanas **já carregadas**, ou seja, à data de referência da última carga. Só é recalculada quando chegam semanas novas. É **só descritiva** (C1): os modelos das Fases 5 e 6 têm de avaliar a qualidade com os dados disponíveis à data de cada previsão.

## 6. Qualidade e quarentena

| Regra | Tratamento | Registo na quarentena | Resultado |
|---|---|---|---|
| Q09 | −1, vazio ou fora de [0, 100] → `NULL` + `valor_em_falta` | um por **termo**; cada deteção guarda as semanas e os motivos | 3 termos (660 semanas, todos `indisponivel_-1`) |
| Q10 | série esparsa → `qualidade_gt = esparsa` | um por **termo**, com `prop_zeros` por deteção | 6 termos |
| Q08 | termo ou semana sem dimensão → não carregado | um por termo | 0 |

Sem duplicações desnecessárias: cada problema fica uma vez em `ctl.quarentena`, identificado por regra, fonte e chave, e cada execução que o volta a ver fica em `ctl.quarentena_detecao`. Uma reexecução sem semanas novas não gera deteções.

Q10 numa carga incremental: com poucas semanas carregadas, um termo pode parecer esparso e deixar de o ser mais tarde. Fica no histórico; a série completa sinaliza sempre os mesmos 6 termos (testado).

## 7. Camadas e controlo

- **`ctl.ficheiro_externo`:** uma linha por **conteúdo** recebido (SHA-256), com o nome original, o tamanho, as semanas, os termos, o intervalo de datas, o caminho da cópia de landing e a execução que o recebeu.
- **`data/landing/gtrends/`:** cópia datada do ficheiro, nunca do original alterado. Uma reexecução com o mesmo conteúdo não cria nova cópia. A pasta está no `.gitignore`.
- **`raw.gtrends_interesse`:** incremento de cada execução em formato longo, com o valor exatamente como no CSV (incluindo −1) e o SHA-256 do ficheiro.
- **`stg.interesse_pesquisa`:** `UNLOGGED`, esvaziada em cada carga.
- **`ctl.watermark`:** fonte `gtrends.vis2_gtrends_data`, com a maior semana carregada e a data de referência.

## 8. Testes de aceitação (`tests/test_fase4_google_trends.py`, 23 testes)

| Grupo | O que prova |
|---|---|
| Funções puras (7) | largo → longo sem alterar valores; recusa datas que não são segunda-feira, semanas repetidas e falta da coluna de data; janela (semana terminada, watermark, referência a meio da semana); −1/vazio/fora de [0, 100] → `NULL` e **0 mantém-se**; 50% exatos de zeros não é esparsa |
| Estrutura (1) | `07` registado; tabelas; PK de grão; FK para `dim_atributo`, `dim_data` e `ctl.execucao`; `stg` `UNLOGGED`; índices |
| Contagens e grão (2) | 21 120 = 220 × 96; 96 atributos (27/10/59); semanas contínuas, todas segundas-feiras; cada termo do CSV liga a um atributo |
| Reconciliação (2) | **valor a valor** com o CSV lido de forma independente; soma exata; `raw` igual ao CSV (−1 preservado) |
| Nulos vs zeros (1) | 660 nulos = 3 termos × 220; 1 243 zeros iguais ao CSV |
| Qualidade e quarentena (2) | 3 em falta, 6 esparsas, 87 válidas; Q09 = 3, Q10 = 6, Q08 = 0; sem problemas duplicados |
| Sem informação futura (1) | facto, `raw` e watermark ≤ referência |
| CSV e landing (1) | CSV original = manifesto; uma cópia de landing com o mesmo SHA-256 |
| **Idempotência (1)** | reexecução à mesma data: facto, `raw`, watermark, qualidade, quarentena, deteções e ficheiros iguais; nenhuma cópia nova; segunda carga inicial recusada |
| **Disponibilidade semana a semana (1)** | domingo → nada; segunda → 96 valores; quarta → nada novo; Q09 detetado em 2 execuções fica 1 vez com 2 deteções |
| **Equivalência (1)** | inicial + 13 incrementais (incluindo meio da semana, 2019-12-22 e 2019-12-23) = carga única a 2020-02-24; nada futuro em cada passo |
| Modos recusados (1) | sem dimensões, incremental sem inicial, segunda inicial, referência a recuar: nada é alterado |
| **Falha simulada (1)** | rollback de facto, quarentena e watermark; execução `falha` + `ctl.erro`; a repetição carrega o mesmo lote |
| **Ficheiro alterado (1)** | uma cópia alterada num diretório temporário (o original nunca é tocado) é recusada: nada é carregado nem copiado |

Os testes que carregam dados usam bases temporárias (`visuelle_dw_teste_f4_*`) e uma pasta de landing temporária do pytest. Correm em cerca de 17 s.

## 9. Testes das fases anteriores

Continuam todos. Foram adaptados porque a Fase 4 acrescenta objetos, sem retirar nenhuma verificação:

| Teste | Adaptação |
|---|---|
| `test_fase2_dw.py::test_tabelas_de_controlo` | `ctl` + `ficheiro_externo` (igualdade exata) |
| `test_fase2_dw.py::test_tabelas_raw_e_stg_das_dimensoes` | `raw` + `gtrends_interesse`; `stg` + `interesse_pesquisa` (igualdade exata; `stg` toda `UNLOGGED`) |
| `test_as_cinco_dimensoes_e_so_os_factos_internos` → `test_as_cinco_dimensoes_e_so_os_factos_implementados` | + `fact_interesse_pesquisa` (igualdade exata; `ml` vazio) |
| `test_termos_ambiguos_e_campos_da_fase4_por_preencher` → `test_termos_ambiguos_e_campos_gt_so_preenchidos_pela_fase4` | os campos GT só existem para atributos com semanas no facto; correr a etapa `dimensoes` não os altera (verificação **mais forte** do que a anterior) |
| `test_fase2_dw.py::test_dimensoes_nao_criam_watermarks` | aceita também o watermark do Google Trends |
| `test_fase3_factos.py::test_factos_carregados_e_watermarks` | os 3 watermarks internos ⊆ watermarks (antes: igualdade) |
| `test_fase3_factos.py::test_chaves_e_indices_dos_factos` | chaves primárias verificadas para os 3 factos internos (o novo facto tem teste próprio) |
| `test_fase3_factos.py::test_atualizar_dw_da_fase2_consolida_quarentena` | `--atualizar` de um DW da Fase 2 aplica 06 **e** 07 |

## 10. Resultados (ambiente de desenvolvimento)

| | |
|---|---|
| Carga inicial a 2020-02-24 | 21 120 valores em cerca de 1,3 s; 1 cópia de landing; Q09 = 3, Q10 = 6 |
| Reexecução | 0 linhas; nada alterado; nenhuma cópia nova |
| Testes rápidos (Fases 0–4, Python 3.14 + pandas 3.1.0, avisos de descontinuação tratados como erros) | **136 passed**, sem avisos; a única falha é o teste dos contentores Docker, que não existe no ambiente de desenvolvimento |
| Testes `completo` (Fase 3, com a estrutura 01–07) | **4/4** (6 min 20 s), sem avisos |

## 11. Como executar no computador do grupo

```powershell
.venv\Scripts\activate
docker compose --env-file .env -f docker/docker-compose.yml up -d
python -m src.bootstrap.criar_dw --atualizar      # aplica 07_google_trends.sql (não apaga nada)
python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24
python -m pytest -m "not lento and not completo"  # esperado: 137 passed, 6 deselected, sem avisos
```

Nenhum destes comandos altera `visuelle_origem` nem o CSV original. É criado um ficheiro em `data/landing/gtrends/`.

## 12. Notas para o relatório

- **Fonte de natureza distinta (requisito do enunciado):** cumprido pela origem, pelo canal, pelo grão e pela semântica, não pela estrutura. Todas as fontes são estruturadas, e isso deve ser declarado na análise crítica. *Nota (2026-12-10): isto valia até à Fase 9. Desde o [ADR-0019](decisoes/ADR-0019-reviews-amazon-mongodb.md), as reviews da Amazon (documentos JSON em MongoDB) são a fonte semiestruturada, e o texto dos produtos é a parte não estruturada ([fase9_reviews.md](fase9_reviews.md)).*
- **Integração:** zona de aterragem com cópia datada e verificação de integridade (SHA-256); conversão largo → longo; tabela de lookup atributo → termo (PL04); watermark no destino.
- **Qualidade:** distinção explícita entre ausência de dado e zero; qualidade das séries como atributo descritivo calculado à data.
- **Limitações:**
  - o índice é relativo a cada série e foi recolhido pelo fornecedor do dataset (não sabemos a região nem a data exata da recolha);
  - acaba a 2019-12-16;
  - os termos ambíguos ficam sinalizados em `dim_atributo.termo_ambiguo`;
  - a utilidade preditiva não foi demonstrada na análise exploratória e foi reavaliada nas Fases 5 e 6: sem ganho consistente, também depois de corrigida a escala (2026-12-10, P-04).
