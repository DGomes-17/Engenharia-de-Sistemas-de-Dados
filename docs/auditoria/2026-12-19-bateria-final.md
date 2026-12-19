# Bateria final — 19/12/2026

> Registo da última ronda de testes e verificações antes da entrega, depois de congelado o código do programa de excelência. Diz o que correu, sobre que commit, com que resultado e em quanto tempo; o defeito que a bateria encontrou e a sua correção; o que ficou por correr e porquê; e a comparação com a bateria de 11/12/2026 (`docs/auditoria/2026-12-11-verificacao-final.md`, secção 4). As contagens publicadas no relatório e nos documentos foram recontadas a partir destes números (E37). Sem nomes de pessoas.

## 1. Máquina e procedimento

- **Máquina:** o computador do grupo, com Windows 11, Docker Desktop (contentores do PostgreSQL, do MongoDB e do Metabase) e Python 3.14 no `.venv` do repositório.
- **Antes de começar:** o disco virtual do Docker foi compactado (de 57,6 para 48,0 GB), porque o disco do computador tinha ficado sem espaço. Para isso, a stack foi parada e reposta. A impressão digital do DW principal (contagem e soma de `hashtext` das 25 tabelas de `dw`, `ml`, `ctl.watermark` e `ctl.regra_qualidade`) ficou igual à de 15/12/2026, depois do RM9: nada se perdeu.
- **Procedimento:** um passo de cada vez, em primeiro plano, sempre com a mesma ordem. Antes de cada passo, a cache do WSL foi libertada e o espaço livre no disco foi medido; com menos de 2 GB livres, a bateria parava. Os `pytest` correram com `-q -rs -p no:cacheprovider`. Os registos de cada passo ficaram fora do Git; os números abaixo foram copiados deles.
- **Commits:**
  - 1.ª passagem: `eec5b3f`, de 03:38 a 05:01 UTC;
  - correção do defeito: `fe2534d`, às 05:08 UTC;
  - 2.ª passagem da bateria por omissão: `fe2534d`, de 05:12 a 05:58 UTC.
  - Entre os dois commits só mudaram `src/etl/extratores/extract_raw.py` e `tests/test_reprocessamento.py`.

## 2. Recolha

`pytest --collect-only` no `fe2534d`:

| Conjunto | Testes |
|---|---|
| Todos (`-m ""`) | **970** |
| Bateria por omissão (sem `lento` nem `completo`, pelo `pytest.ini`) | 957 |
| `completo` | 6 |
| `lento` | 7 |
| `unitario` | 712 |
| `integracao` | 249 |
| `docker`, `dados` e `mongo` | 4, 4 e 13 |

No `eec5b3f` havia 969 testes (956 na bateria por omissão): a correção acrescentou um teste de integração.

## 3. 1.ª passagem (`eec5b3f`)

| Passo | Comando | Resultado | Tempo |
|---|---|---|---|
| Bateria por omissão | `python -m pytest` | **948 aprovados, 4 falhados, 3 erros e 1 ignorado** | 46 min 29 s |
| `completo` | `python -m pytest -m completo` | **6 aprovados** | 18 min 05 s |
| `lento` (recria a `visuelle_origem`) | `python -m pytest -m lento` | **7 aprovados** | 8 min 49 s |
| Unitários | `python -m pytest -m unitario` | 711 aprovados e 1 ignorado | 2 min 27 s |
| Fase 4 (só de leitura) | `python -m src.utils.verificar_fase4` | 30/30 | 8 s |
| Fase 5 | `python -m src.utils.verificar_fase5` | 18/18 | 6 s |
| Fase 6 | `python -m src.utils.verificar_fase6` | 13/13 | 17 s |
| Fase 7 | `python -m src.utils.verificar_fase7` | 13/13; 7 dashboards e 49 cartões com dados | 243 s |
| Fase 9 | `python -m src.utils.verificar_fase9` | 14/14 | 59 s |
| Reprocessamento a partir da `raw` (E50) | `python -m src.utils.verificar_reprocessamento` | **parou** com o mesmo erro do defeito (`TypeError`), depois de criar as dimensões na base temporária | 21 s |
| Estilo | `python -m ruff check src tests notebooks` | sem erros | menos de 1 s |
| Base de demonstração | `python -m src.main_microlotes --estado` | data de referência 2019-10-28 | 7 s |

- **O ignorado** é `tests/unitarios/test_relatorio_conversao.py:264`, que precisa do pandoc, como a 11/12/2026. O pandoc não está instalado neste computador e só serviu a conversão única do relatório de Markdown para Typst (ADR-0022).
- **As falhas e os erros** estão todos em `tests/test_reprocessamento.py`:
  - erros na preparação de `test_fontes_internas_reprocessadas_sem_a_origem_iguais_ao_dw`, `test_dimensoes_watermarks_e_quarentena_reprocessados` e `test_comparacao_encontra_as_diferencas`;
  - falhas em `test_extracao_da_raw_igual_a_da_origem` (os 3 casos) e em `test_ultima_copia_quando_a_raw_repete_chaves`.
- **Espaço livre no disco C:**, medido no fim de cada passo: 8,9 GB depois da bateria por omissão, 4,2 GB depois dos `completo` e 3,3 GB depois dos `lento` e até ao fim.

## 4. O defeito

- **Sintoma:** `TypeError: extrator.<locals>.extrair() takes 3 positional arguments but 4 were given` (em `src/main_etl.py`, `carregar_fonte`), e, nos testes que chamavam o extrator da origem com 3 argumentos, `_extrair_compras() missing 1 required positional argument: 'lista'`.
- **Causa:** um defeito de integração entre o E50 (reprocessamento a partir da `raw`) e o RC8 (lista de supressão). Foram feitos em ramos próprios e juntos no ramo `excelencia` por *cherry-pick* a 15/12/2026. O RC8 passou a lista de supressão como 4.º argumento de `FonteInterna.extrair`; o extrator da `raw` do E50 ficou com 3 argumentos e sem a lista.
- **Como apareceu:** só os testes de integração o mostravam, porque correm o carregamento a partir da `raw` numa base temporária. O teste unitário do E50 fixava a assinatura antiga (`raw`, `ref`, `watermark`) e passava; a CI e o *hook* só correm os unitários.
- **Efeito, se não fosse corrigido:** o reprocessamento a partir da `raw` não corria para as fontes internas. O DW principal, a base de demonstração e os resultados publicados não foram tocados: o defeito só afeta o reprocessamento, que corre numa base temporária.
- **Correção (`fe2534d`):** o extrator da `raw` passa a ter o contrato do extrator da origem, com a lista de supressão, e aplica-a aos talões (os únicos com `cliente_id`): um titular eliminado não volta num reprocessamento. Os marcos dos produtos continuam a ser os guardados na `raw`, calculados com a lista que existia à data de cada extração.
- **Testes:**
  - o teste unitário `test_extrator_da_raw_cobre_cada_fonte_interna` passa a exigir o mesmo número de parâmetros que `FonteInterna.extrair`: falhava com a versão antiga e passa com a nova. Corre na CI, e uma nova divergência deixa de passar despercebida;
  - o teste de integração novo `test_extracao_da_raw_aplica_a_lista_de_supressao`: com um cliente na lista, a origem e a `raw` dão as mesmas linhas, e o cliente não aparece;
  - os testes de integração que chamavam os extratores com 3 argumentos passam a dar a lista (vazia).
- **Resultado:** `python -m pytest tests/test_reprocessamento.py`: 21 aprovados (eram 4 falhas e 3 erros), em 5 min 04 s; o *hook* de pré-commit correu a bateria unitária: 711 aprovados e 1 ignorado.

## 5. 2.ª passagem (`fe2534d`)

| Passo | Comando | Resultado | Tempo |
|---|---|---|---|
| Bateria por omissão | `python -m pytest` | **956 aprovados e 1 ignorado** (o do pandoc) | 46 min 27 s |
| CI no GitHub | `ruff` e `pytest -m unitario`, sem bases | sem erros; 708 aprovados e 4 ignorados | — |

- **Na CI,** os 3 ignorados a mais precisam do Typst e da fonte Carlito, que não estão no ambiente da CI.
- **Não se repetiram** os `completo`, os `lento` nem os verificadores. A correção só muda `extract_raw.extrator` e acrescenta um parâmetro opcional a `extract_raw.extrair_compras`; os `completo`, os `lento` e os verificadores passaram no `eec5b3f` sem passar por esse extrator (se passassem, teriam parado com o mesmo erro). O teste `completo` de `tests/test_reprocessamento.py` (a 1.ª extração das reviews) é um deles.

## 6. Resultado da bateria

- **970 testes; 969 aprovados e 1 ignorado:** 956 da bateria por omissão no `fe2534d`, mais os 6 `completo` e os 7 `lento` no `eec5b3f`. O ignorado precisa do pandoc.
- **Verificadores só de leitura:** 30/30, 18/18, 13/13, 13/13 e 14/14 (Fases 4, 5, 6, 7 e 9); 7 dashboards e 49 cartões com dados.
- **`ruff`:** sem erros. **Base de demonstração:** em 2019-10-28, como a apresentação precisa.
- **Contagens atuais** (recontadas no E37): 970 testes (712 unitários e 249 de integração); 18 scripts SQL do DW (`database/dw/01` a `18`); 25 ADR; 7 dashboards e 49 cartões; 35 requisitos, 31 implementados e 4 parciais (RO7, RC8, RM7 e RM8).

## 7. O que ficou por correr, e porquê

- **`verificar_reprocessamento` na escala completa** (os cinco factos do DW principal, comparados com EXCEPT nos dois sentidos): **por correr depois da correção.** Na 1.ª passagem parou com o defeito. Depois da correção não se repetiu por falta de espaço em disco: o comando cria uma base temporária com todos os factos, e o disco C: tinha cerca de 3,3 GB livres. A correção está coberta pelos 21 testes de `tests/test_reprocessamento.py` da bateria por omissão: 7 unitários e 14 de integração, numa base temporária pequena. Não se afirma que a comparação na escala completa passou.
- **Fora desta bateria:** a compilação e o `relatorio verificar` do PDF final, que se fazem depois da recontagem (E37) e da passagem final de paginação (E53).

## 8. Comparação com a bateria de 11/12/2026

| | 11/12/2026 | 19/12/2026 |
|---|---|---|
| Testes recolhidos | 445 | 970 |
| Bateria por omissão | 434: 433 aprovados e 1 ignorado; 30 min 19 s | 957: 956 aprovados e 1 ignorado; 46 min 27 s (2.ª passagem) |
| `completo` | 5 aprovados; 16 min 45 s | 6 aprovados; 18 min 05 s |
| `lento` | 6 aprovados; 6 min 04 s | 7 aprovados; 8 min 49 s |
| Unitários | 249: 248 aprovados e 1 ignorado; 59 s | 712: 711 aprovados e 1 ignorado; 2 min 27 s |
| Total | 444 aprovados e 1 ignorado | 969 aprovados e 1 ignorado |
| Verificadores | 30/30, 18/18, 13/13, 13/13 e 14/14; 47 cartões | 30/30, 18/18, 13/13, 13/13 e 14/14; 49 cartões |
| Tempos dos verificadores (Fases 4, 5, 6, 7 e 9) | 7 s, 7 s, 21 s, 249 s e 89 s | 8 s, 6 s, 17 s, 243 s e 59 s |
| `ruff` | sem erros | sem erros |
| Base de demonstração | 2019-10-28 | 2019-10-28 |

- **Mais 525 testes,** quase todos dos componentes e das experiências do programa de excelência (14 a 18/12/2026): RM9, RM8, RC8 e E51, E50, P-09, RO7 e RM7, E32, as experiências pré-registadas e as ferramentas do relatório. Mais 463 unitários; mais 1 `completo` (a 1.ª extração das reviews, E50) e mais 1 `lento` (a P-10).
- **A bateria por omissão demorou mais 16 min,** com mais 523 testes. Os tempos dependem da carga do computador.
- **O mesmo ignorado** nas duas datas (o do pandoc).
- **A diferença que importa:** a 11/12, a bateria correu sobre correções vindas da auditoria; a 19/12, foi a própria bateria que encontrou um defeito que os testes unitários, a CI e o *hook* não viam, por estar na junção de dois componentes. Foi corrigido com um teste unitário que agora o apanha na CI.
