# Montagem final — Fase A: inventário e revisão de coerência

**Data:** 31/10/2026 · 1.ª versão: revisão só de leitura. **2.ª versão (revisão final da Fase A):** as correções A1–A10, aprovadas pelo grupo, foram aplicadas (§6). Não houve alterações a código, bases, modelos ou dashboards.

## 1. Inventário dos capítulos

| Capítulo | Ficheiro | Estado no cabeçalho | Igual no computador do grupo |
|---|---|---|---|
| 1 Introdução | `cap1_introducao.md` | aprovado | sim |
| 2 Análise de Viabilidade | `cap2_viabilidade.md` | aprovado | sim |
| 3 Planeamento | `cap3_planeamento.md` | aprovado | sim |
| 4 Requisitos | `cap4_requisitos.md` | aprovado | sim |
| 5 Sistemas de Dados | `cap5_sistemas_de_dados.md` | aprovado | sim |
| 6 Integração | `cap6_integracao.md` | aprovado | sim |
| 7 Visualização e Análise | `cap7_visualizacao_analise.md` | aprovado | sim |
| 8 Construção e Validação | `cap8_construcao_validacao.md` | aprovado (2.ª versão) | sim |
| 9 Análise Crítica | `cap9_analise_critica.md` | aprovado | sim |
| 10 Conclusão | `cap10_conclusao.md` | aprovado (com as 3 correções de 31/10/2026) | sim, depois desta entrega |

A igualdade foi confirmada por SHA-256 entre a cópia de trabalho e o computador do grupo.

## 2. Verificações sem problemas

| Verificação | Resultado |
|---|---|
| **Figuras** | 18 figuras numeradas (3.1–3.3, 5.1–5.3, 6.1–6.4, 7.1–7.8), sem duplicados; todos os ficheiros citados existem; nenhuma referência a uma figura inexistente |
| **Tabelas** | 1.ª versão: 81 tabelas numeradas, sem duplicados. Depois de A8 e A9: **82 tabelas** (com a Tabela 1.1), numeração sequencial sem sufixos |
| **Nomes de tabelas e vistas** | todos os objetos citados com esquema (`dw.`, `ml.`, `ctl.`, `raw.`, `stg.`, `origem.`) e todos os `fact_*`, `dim_*` e `vw_*` existem nas bases; a única exceção, `dim_semana`, é citada precisamente como dimensão que **não** foi criada (I19) |
| **Números centrais** | iguais em todos os capítulos onde aparecem: 3 184 162 talões; 3 150 684 linhas em `fact_compra`; 5 577 / 5 355 produtos; 129 / 110 lojas; 39 tabelas e 7 vistas; 863 MB / 1,8 GB; 14 objetos do Metabase; 43 cartões; 201 testes rápidos (208 no total); 32 requisitos (25 / 3 / 4); M2 WAPE 0,412 e precisão no top-10% 0,530; alertas 334, 37,5%, 17,7%, 65,8%; 192 alertas em 3 775 semanas |
| **Datas** | referência 2020-02-24; início do *z*-score 2018-06-04; entrega 20/12/2026; validação de ponta a ponta 31/10/2026 |
| **Decisões** | D1–D10, C1–C3 e I1–I75 nos Capítulos 3, 4 e 8 (ver A6) |
| **Requisitos parciais e não implementados** | RO8, RC8 e RM1 parciais; RO7, RM7, RM8 e RM9 não implementados; o RM1 está descrito da mesma forma nos Capítulos 2, 3, 4, 8 e 9 |
| **Uso de IA** | declaração completa no Capítulo 3 (3.2); remissões coerentes nos Capítulos 1, 8 e 10; a auditoria é sempre "interna", com apoio de IA |
| **RGPD** | nenhum capítulo afirma conformidade; o identificador de cliente é "pseudonimizado" (Capítulos 2, 4 e 5); a única menção a "anonimizada" é a citação do artigo, seguida da posição prudente do projeto |
| **Validação independente** | todos os capítulos (1, 2, 7, 9 e 10) dizem que as origens de 2019 não são validação independente |

## 3. Inconsistências encontradas (1.ª versão)

Na 1.ª versão, nenhuma foi corrigida. As decisões do grupo e as correções aplicadas estão em §6.

| # | Onde | Inconsistência | Proposta |
|---|---|---|---|
| **A1** | Cap. 5 (§5.2) vs Cap. 9 (Tabela 9.1) | Os talões representam **82,6%** das unidades do relatório no Capítulo 5 e **84,4%** no Capítulo 9. Verificado só por leitura: os dois valores usam os mesmos pares e as mesmas semanas. O Capítulo 5 **exclui** os 3 clientes anómalos (1 323 817 / 1 602 091) e o Capítulo 9 **inclui-os** (1 352 572 / 1 602 091). ⚠ A 1.ª versão atribuía a diferença a 56 649 unidades, o que estava **errado**: ver a correção em §6 | usar no Capítulo 9 o mesmo valor do Capítulo 5 (82,6%, sem clientes anómalos), com uma nota a explicar que, com eles, o valor é 84,4% |
| **A2** | Cap. 6 (§6.8) | "Nenhum teste escreve na origem" é falso para os 2 testes `lento`, que apagam e recriam a origem do ambiente em que correm (descrito no Capítulo 8) | restringir a frase aos testes da integração, ou acrescentar a exceção dos testes `lento` |
| **A3** | Cap. 8 (§8.3) vs Cap. 6 (§6.7) | O Capítulo 8 fala de "o teste de idempotência", no singular. Na verdade, há **4** testes de idempotência que correm sobre o DW principal do ambiente: Fases 3, 4, 5 e 6. O Capítulo 6 refere os 2 da integração (Fases 3 e 4), o que é correto no seu âmbito | no Capítulo 8, escrever "os 4 testes de idempotência (Fases 3 a 6)" |
| **A4** | Cap. 3 (§3.3, "Trabalho por concluir") | Diz que faltam os Capítulos 1, 2, 8 e 9 e que "os Capítulos 3 a 7 já estão escritos". Está desatualizado | atualizar: Capítulos 1 a 10 escritos e aprovados; faltam a bibliografia, os anexos, a montagem e a formatação segundo o modelo do docente, além do Metabase isolado |
| **A5** | Cap. 3 (Tabela 3.7, medidas de sucesso) | "Validação no computador do grupo: testes de todas as fases aprovados — 201 passed". Os 2 testes `lento` e os 5 `completo` não correram nesse computador | precisar: "bateria rápida de todas as fases (201 testes); `lento` e `completo` só no ambiente de desenvolvimento" |
| **A6** | Cap. 5 (fontes do capítulo) | Cita as decisões "I1–I74". Os outros capítulos citam "I1–I75" | atualizar para I1–I75 |
| **A7** | Cap. 1 (§1.6) | A estrutura do relatório termina no Capítulo 9 e diz "seguem-se a conclusão…". A conclusão é agora o Capítulo 10 | acrescentar "Capítulo 10: conclusão" |
| **A8** | Cap. 1 (§1.4) | A tabela dos objetivos O1–O8 não tem título nem número | dar-lhe o título "Tabela 1.1 — Objetivos específicos" |
| **A9** | Caps. 5 e 7 | A numeração tem sufixos (5.5a, 5.5b, 7.6a), e o Capítulo 5 refere uma "Tabela 5.5" que não existe como tal | renumerar na montagem, sem mudar o conteúdo; a numeração já está marcada como provisória nos cabeçalhos |
| **A10** | Caps. 7 (introdução) e 9 (§9.1) | "Recalculados de forma independente" pode ser lido como uma verificação externa | escrever "recalculados de forma independente do código das fases", como no Capítulo 8 |

## 4. Pontos para a Fase B (bibliografia)

| # | Ponto | Proposta |
|---|---|---|
| B1 | **Kimball** é citado no Capítulo 5 (metodologia em quatro passos; tipos de facto) sem entrada bibliográfica | acrescentar Kimball, R., & Ross, M. (2013). *The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling* (3.ª ed.). Wiley — **a verificar** antes de incluir |
| B2 | O **MASE** e o **sazonal ingénuo** são usados no Capítulo 7 sem referência. O índice aprovado previa "Hyndman" | acrescentar Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting*, 22(4), 679–688 — **a verificar**; incluir só se o grupo concordar em citá-lo no Capítulo 7 |
| B3 | Referências já presentes | Skenderi et al. (2022); RGPD; Google Trends; licenças do Metabase, Docker Desktop e PostgreSQL; página do Visuelle 2.0; McKinney (2010); Pedregosa et al. (2011); Seabold e Perktold (2010); documentação do PostgreSQL 16, do Metabase e do Docker Compose; enunciado da UC |
| B4 | Materiais das aulas (PL01–PL05) e projeto de referência NextByte | são citados no texto; definir se entram na bibliografia como materiais da UC ou como documentação interna |

## 5. Figuras: ficheiros auxiliares

A pasta `figuras/` também tem ficheiros que não são figuras do relatório:
- `fig6_2/6_3/6_4_*.mmd`: versões antigas em Mermaid, substituídas pelos BPMN;
- scripts de geração (`gerar_*.py`, `render_bpmn.js`, `juntar_capturas.py`);
- o CSV da Figura 7.2.

Na cópia de trabalho há ainda 3 `.svg` intermédios dos BPMN, que não estão no computador do grupo.

Nada foi apagado. Na montagem, só os `.png` (e os `.bpmn` como fonte) entram no relatório e nos anexos.

## 6. Revisão final da Fase A (decisões do grupo de 31/10/2026)

### 6.1 A1 — origem exata dos valores (consultas só de leitura)

Consultas feitas ao DW de referência do ambiente de desenvolvimento (`visuelle_dw`, referência 2020-02-24), com `default_transaction_read_only = on`.

**Universo comum:**
- **pares:** os 106 850 pares produto × loja de `dw.fact_relatorio_vendas`;
- **semanas:** as 1 280 416 semanas desses pares presentes no facto. São as 12 semanas após o lançamento, já sem as linhas excluídas na integração: a origem tem 1 282 200;
- **talões:** contam-se as linhas de `dw.fact_compra` do mesmo produto e da mesma loja com `data_hora` dentro de cada semana do relatório `[início, início + 7 dias)`.

Os dois factos estão limitados à data de referência.

**Regra de exclusão (Q05, I37):** `cliente_anomalo = verdadeiro` para os três clientes com volume anómalo, identificados por uma lista fechada no código (`src/etl/transforms/validacoes.py`).

| Item | Linhas | Unidades | Interpretação |
|---|---|---|---|
| A. Denominador: unidades válidas do relatório (`unidades_reportadas_validas`) | 1 280 416 | **1 602 091** | vendas reportadas nos pares e semanas do relatório |
| B. Talões nesses pares e semanas, todos os clientes | 1 333 684 | **1 352 572** | numerador com os clientes anómalos |
| C. Talões nesses pares e semanas, sem os clientes anómalos | 1 305 317 | **1 323 817** | numerador usado no Capítulo 5 |
| D. Talões nesses pares e semanas, só dos clientes anómalos | 28 367 | **28 755** | D = B − C, confirmado |
| E. Talões dos clientes anómalos em **todo** o `fact_compra` (todos os pares e datas) | 55 909 | **56 649** | universo diferente: não está restrito aos pares e semanas do relatório |
| F. Clientes anómalos distintos | 3 | — | — |

**Conclusão:**
- **82,6%** = C ÷ A = 1 323 817 ÷ 1 602 091;
- **84,4%** = B ÷ A = 1 352 572 ÷ 1 602 091;
- a diferença entre os dois numeradores é **28 755 unidades (D)**, e não 56 649. Os 56 649 (E) são o total dos 3 clientes anómalos em todos os pares e datas. Este valor aparece no Capítulo 6, na regra Q05, com 55 909 linhas, mas não pertence a esta comparação. A 1.ª versão desta revisão misturou os dois universos.

**Interpretação:** é uma razão entre duas fontes parciais, nos mesmos pares e semanas. Não é a cobertura das vendas totais da empresa pelos talões. O Capítulo 9 usa agora 82,6% (sem clientes anómalos, como o Capítulo 5), com 84,4% em nota.

### 6.2 Correções aplicadas

| # | Correção aplicada |
|---|---|
| A1 | Cap. 9, Tabela 9.1: 82,6% (1 323 817 / 1 602 091), sem os 3 clientes anómalos; nota com 84,4%; razão entre fontes parciais, não cobertura das vendas totais. Fontes do capítulo atualizadas |
| A2 | Cap. 6, §6.8: "nenhum teste **da integração** escreve na origem"; exceção dos 2 testes `lento` da Fase 1, não executados no computador do grupo |
| A3 | Cap. 8, §8.3: "os 4 testes de idempotência (Fases 3, 4, 5 e 6)" |
| A4 | Cap. 3, §3.3: Capítulos 1 a 10 escritos e aprovados; faltam a bibliografia, os anexos, a montagem e a formatação. Metabase isolado registado como limitação conhecida, **não** como tarefa obrigatória antes da entrega |
| A5 | Cap. 3, Tabela 3.7: "bateria rápida de todas as fases: 201 passed"; `lento` e `completo` só no ambiente de desenvolvimento; estado "cumprido (bateria rápida)" |
| A6 | Cap. 5: I1–I75 |
| A7 | Cap. 1, §1.6: "Capítulo 10: conclusão" |
| A8 | Cap. 1: "Tabela 1.1 — Objetivos específicos" |
| A9 | Cap. 5: 5.5a → 5.5, 5.5b → 5.6, 5.6 → 5.7; a referência do §5.5 (grão dos factos) aponta para a Tabela 5.6. Cap. 7: 7.6a → 7.7 e 7.7–7.18 → 7.8–7.19, com todas as referências internas atualizadas. Nenhum outro capítulo citava estas tabelas |
| A10 | Cap. 7 (introdução): recálculo com scripts próprios (`a1`–`a6`), independentes da lógica de implementação, mas feitos pela mesma equipa, com apoio de IA; `a7` como verificação posterior, da revisão do Capítulo 7. Cap. 9 (§9.1): "scripts independentes da lógica de implementação (auditoria interna, a1–a6)" |

### 6.3 Inventário atualizado

| Item | Estado |
|---|---|
| Capítulos | 1 a 10 presentes e aprovados |
| Figuras | 18 (3.1–3.3, 5.1–5.3, 6.1–6.4, 7.1–7.8); todos os ficheiros existem |
| Tabelas | 82, numeração sequencial por capítulo, sem sufixos nem duplicados; todas as referências "Tabela X.Y" apontam para tabelas existentes |
| Citações bibliográficas | 19 referências na bibliografia proposta; todas citadas no texto e todas as citações com referência (`bibliografia.md`) |
| Listas "Referências usadas neste capítulo" | mantidas por agora como rasto de trabalho; na montagem serão substituídas pela bibliografia única, e as fontes internas passam para os anexos |
