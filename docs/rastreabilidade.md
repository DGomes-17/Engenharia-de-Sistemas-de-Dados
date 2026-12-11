# Rastreabilidade: enunciado → sistema → evidência → relatório

Este documento liga cada exigência do enunciado ([`docs/enunciado/`](enunciado/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf)) a quatro coisas:
- o componente que a cumpre;
- a evidência verificável (ficheiros, testes e verificadores);
- a secção do relatório onde é explicada;
- o estado.

É mantido segundo o `CLAUDE.md` §3. Os 35 requisitos do sistema (RSD, RO, RC e RM; os RO9 e RO10, das Fases 10 e 9, aceites a 11/12/2026) têm a sua própria rastreabilidade no cap. 4 (Tabelas 4.4 a 4.7 e 4.12); aqui ficam as exigências do enunciado.

**Estado a 2026-11-11; evidências atualizadas a 2026-12-10** com a execução final das correções da auditoria final (P-04 a P-07, RM9, MB-16). Atualizar sempre que um componente ou um capítulo mudar.

Estados:
- **cumprido:** o sistema e o relatório tratam a exigência;
- **sistema cumprido:** o sistema trata-a, mas o relatório ainda não a reflete;
- **parcial;**
- **em falta;**
- **por fazer:** depende de uma data ou de uma informação externa.

## 1. Exigências gerais (secção 2 do enunciado)

| # | Exigência | Componente | Evidência | Relatório | Estado e o que falta |
|---|---|---|---|---|---|
| 1.1 | Cenário aplicacional de retalho especializado que envolva *big data* («grandes volumes», «diversidade e volatilidade») | Visuelle 2.0: 3,15 M de talões, painel de 4,5 M de linhas; três fontes de naturezas diferentes; velocidade emulada em micro-lotes semanais numa base de demonstração (Fase 10, ADR-0005) | `src/bootstrap/importar_origem.py`; `src/main_microlotes.py`; `tests/test_fase10_microlotes.py`; tabela dos 5 V em `docs/enquadramento_5v.md` (números de 10/11; DW, micro-lotes e deteção de 2026-12-10); tempos dos lotes em `docs/fase10_microlotes.md` §4 e §4.1 | cap. 1 (1.1, 1.2); cap. 2 (2.1) | **parcial:** o sistema cumpre (D-02 feita a 10/11); falta passar o enquadramento dos 5 V para o cap. 1 (C1-01) |
| 1.2 | Empresa idealizada, com acesso a fontes de natureza heterogénea | ZAZA, sobre os dados da Nuna Lie | `CLAUDE.md` §1; ADR-0017; `docs/glossario.md`; README e Metabase com o nome da ZAZA | cap. 1 (1.2) | **sistema cumprido:** a interface usa a ZAZA (D-04); o relatório ainda fala só da Nuna Lie |
| 1.3 | Caso proposto e justificado pelo grupo; cenários aplicacionais identificados e caracterizados | alternativas avaliadas antes da escolha (REES46, Olist, H&M, M5) | `docs/registo_progresso.md` | cap. 1 | **em falta:** justificação comparativa (C1-09) e secção de cenários aplicacionais |
| 1.4 | Arquitetura em camadas, com ingestão, transformação, limpeza e preparação | aterragem `data/landing/`; camadas `raw`, `stg`, `dw`, `ml` e `ctl` (`database/dw/01–16`); ETL em `src/etl/` | `tests/test_fase2_dw.py`, `tests/test_fase3_factos.py`; ADR-0002 | cap. 5 (5.4); cap. 6 (6.1) | **cumprido** |
| 1.5 | Vendas históricas e pelo menos uma fonte adicional de natureza distinta | vendas: talões, relatório de vendas e reposições; pesquisa online: Google Trends (CSV); opiniões de clientes: reviews da Amazon (JSON Lines em MongoDB) | `verificar_fase4` 30/30; `verificar_fase9` 14/14; `tests/test_fase4_google_trends.py`, `tests/test_fase9_reviews.py`; ADR-0003, ADR-0004 e ADR-0019 | cap. 5 (5.1); cap. 6 (6.5) | **sistema cumprido:** o cap. 5 (l. 59) ainda diz que não há fontes semiestruturadas, e o cap. 3 (l. 159) que o MongoDB ficou de fora |
| 1.6 | Métricas de tendência: taxas de crescimento, aceleração da procura, situações extraordinárias | crescimento homólogo, momentum a 14 dias, aceleração a 7 dias, z-score robusto com alerta | `src/analise/indicadores.py`; `tests/test_fase5_analise.py`; `verificar_fase5` 18/18 | cap. 7 (7.1) | **cumprido** |
| 1.7 | Séries temporais para modelar e prever a procura de produtos ou categorias | previsão por categoria, cor e tecido a 1, 4 e 8 semanas: sazonal ingénuo, ETS e regressões | `src/analise/previsao.py`; `tests/test_fase6_previsao.py`; `verificar_fase6` 13/13 | cap. 7 (7.3) | **cumprido** |
| 1.8 | Desempenho dos modelos avaliado com métricas apropriadas | MAE, MASE, WAPE, viés, sMAPE, RMSE, Spearman, top-10 %; IC de 95 % por *bootstrap* em blocos, emparelhado com o sazonal ingénuo | `src/analise/avaliacao.py` (previsão); `src/analise/deteccao_precoce.py` (deteção: Spearman, top-10 %, alertas; `smape`, `rmse`); `database/dw/14_metricas_smape_rmse.sql`; `tests/unitarios/test_metricas.py`; `docs/fase6_previsao.md` §4.4 e §5.4; na deteção, IC de 95 % das diferenças entre modelos por *bootstrap* por conglomerado e 4 cortes de 2018 nunca usados (P-06: `src/analise/experiencia_robustez.py`, `ml.robustez_deteccao`, `ml.robustez_leitura`, `tests/unitarios/test_experiencia_robustez.py`, `docs/fase5_analise.md` §7.6) | cap. 7 (7.2, 7.5, Tabela 7.12) | **cumprido** (sMAPE e RMSE desde 10/11, D-09, ADR-0011; robustez da deteção desde 2026-12-10, P-06); falta passar a robustez para o cap. 7 |
| 1.9 | Análise crítica: limitações, pressupostos, aplicação num contexto real | proposta de retenção da `raw` e de pedidos de eliminação para produção (RC8); hipóteses pré-registadas e resultados desfavoráveis publicados (H2 refutada em 2018; métricas da deteção mais baixas depois da H-02) | `docs/ideias.md` (P-03; P-04 a P-07, com as linhas «Resultado»); `docs/fase5_analise.md` §7.6; ADR-0010 | cap. 9 (9.1–9.4) | **parcial:** os pressupostos estão dispersos (C2c-02); falta a crítica do processo (C2c-10) e o resultado das reviews (`docs/fase9_reviews.md` §10) |
| 1.10 | Áreas operacionais: recursos físicos e humanos, serviços, elementos de informação, integração no SI da organização | Tabela 4.9: 6 áreas × 4 colunas | — | cap. 4 (4.8) | **parcial:** falta a integração no modelo global do SI (C1-04) |
| 1.11 | Seguir a metodologia e as técnicas das aulas | mapeamentos fonte-destino, validações, quarentena, *watermark*, BPMN | `src/etl/`; `database/dw/02_ctl.sql` | cap. 6 (6.2–6.4, 6.6) | **parcial:** falta uma tabela «aula → onde entra» e a classificação de cada fonte (lote ou fluxo, *pull* ou *push*) |

## 2. Entregáveis 1 a 9 (secção 2 do enunciado)

| # | Entregável | Componente e evidência | Relatório | Estado e o que falta |
|---|---|---|---|---|
| E1 | Definição, contexto, motivação e objetivos; empresa idealizada com fontes heterogéneas | — | cap. 1 | **parcial:** ZAZA, *big data* e cenários aplicacionais (1.1–1.3) |
| E2 | Viabilidade, com vantagens e ganhos operacionais | — | cap. 2 | **cumprido** |
| E3 | Plano de execução e caracterização do sistema (componentes e serviços); processos de angariação, transformação, integração, visualização e análise; plataformas | `docker/docker-compose.yml`; `docs/plano_implementacao.md` | cap. 3 (3.3–3.5) | **cumprido**; acrescentar o MongoDB à arquitetura (cap. 3, l. 159) |
| E4 | Plano de levantamento de requisitos, geral e por processo; perfis associados aos processos | Perfis aplicados no Metabase (D-12, ADR-0020): um grupo e uma conta de demonstração por perfil, com acesso pela Tabela 4.10 (`src/metabase/dashboards.py`, `PERFIS`); `test_cada_perfil_ve_so_os_seus_dashboards`; `verificar_fase7` 13/13 | cap. 4 (4.1, 4.3, 4.6, 4.7; RSD7 e RO8 desde 10/11) | **cumprido** (C2a-01, 09/11; RO8 implementado a 10/11) |
| E5 | Tipos de sistemas de dados para a integração, a visualização e a análise | PostgreSQL de origem (sistema operacional simulado); PostgreSQL do DW (modelo dimensional); MongoDB (base documental das reviews); base de metadados do Metabase. ADR-0001, ADR-0002, ADR-0018 e ADR-0019 | cap. 5 | **sistema cumprido:** falta o MongoDB no cap. 5 e a análise de escalabilidade |
| E6 | Sistema de integração para povoar os sistemas de dados, segundo os requisitos | `src/main_etl.py` (etapas `dimensoes`, `factos_internos`, `google_trends` e `reviews`); quarentena Q01–Q13; *watermarks*; idempotência. `tests/test_fase3_factos.py`, `tests/test_fase4_google_trends.py`, `tests/test_fase9_reviews.py` | cap. 6 | **sistema cumprido:** falta a etapa das reviews no cap. 6 |
| E7 | Visualização e análise, com aprendizagem máquina para a deteção precoce e a previsão | `src/analise/deteccao_precoce.py` (HistGradientBoosting M0–M3, D+14); `src/analise/previsao.py`; Metabase, com 7 dashboards (`src/metabase/`; o 7.º, por loja, sobre `dw.vw_loja_semana`, da D-12). `tests/test_fase5_analise.py`, `tests/test_fase7_metabase.py`; `verificar_fase7` 13/13 | cap. 7 | **cumprido**. Antecedência e avaliação dos alertas (D-03) feitas a 10/11, em `ml.antecedencia_deteccao`, `ml.curva_espera_deteccao`, `ml.persistencia_alertas` e `tests/test_fase5_alertas.py`. Desde 2026-12-10: codificação e limiar fora da dobra (H-02, `tests/unitarios/test_deteccao_fora_da_dobra.py`), escala do Google Trends sem futuro (ADR-0021, `tests/unitarios/test_escala_gt.py`), modelo operacional guardado em `modelos/` (RM9, `src/analise/artefactos.py`) e robustez com IC (P-06). Faltam no cap. 7 estes resultados, os números da execução final e o resultado negativo das reviews |
| E8 | Construção, validação e documentação; justificação das ferramentas | README; `docs/faseN_*.md`; ADR em `docs/decisoes/`; 401 testes a passar a 2026-12-10 (390 da bateria por omissão, 5 `completo` e 6 `lento`); verificadores das fases 4, 5, 6, 7 e 9 com 30/30, 18/18, 13/13, 13/13 e 14/14; reprodução completa num clone limpo (RM1); ambiente fixado em `requirements.lock`, validado num venv novo, com portas fora das dos laboratórios (D-07, ADR-0015); pirâmide de testes com 207 unitários (`pytest -m unitario`), CI no GitHub (`ruff` + unitários) e *hook* de pré-commit (D-08, ADR-0016) | cap. 8 | **parcial:** justificar as ferramentas a partir dos ADR (C2c-03) |
| E9 | Análise crítica, com ações corretivas ou de melhoria | — | cap. 9 | **parcial:** ver 1.9 |

## 3. Relatório, entrega e apresentação (secções 3 e 4 do enunciado)

| # | Exigência | Estado e o que falta |
|---|---|---|
| R1 | Relatório técnico segundo o modelo fornecido pelo docente | **feito (11/12/2026):** relatório em Typst com o modelo do grupo (ADR-0022): fonte em `docs/relatorio/` (`main.typ`, `capitulos/`, `anexos/`), compilado e verificado com `python -m src.utils.relatorio compilar` / `verificar` |
| R2 | Envio por correio eletrónico para os dois endereços do enunciado (§4), até às 24h de 20/12/2026 | **por fazer:** envio planeado para 19/12 |
| R3 | Assunto «MIA-ESD-2026-27 – Entrega do Trabalho Prático (Grupo XX)»; no corpo, o número e a constituição do grupo, a designação do trabalho e um endereço para confirmar a receção | **por fazer:** falta o número do grupo e os nomes no cap. 3 (l. 36) |
| R4 | Apresentação do trabalho | **por fazer:** data e formato por confirmar. Materiais em `docs/apresentacao/` (notas, perguntas difíceis e roteiro da demonstração) |
