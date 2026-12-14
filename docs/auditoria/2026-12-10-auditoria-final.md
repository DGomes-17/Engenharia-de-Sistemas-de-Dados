# Auditoria final — 2026-12-10

> Nota de 14/12/2026: formulação revista para a voz do grupo (sem atribuição individual de trabalho); o conteúdo técnico não mudou.

**Âmbito:** todo o repositório no commit `6ca6eef` (`main`, PR #1 a #10 integrados): código, SQL, testes, CI, documentação, ADR, materiais da defesa e relatório (`docs/relatorio/`). Os dados brutos não foram alterados.

**Método:** auditoria só de leitura, com 9 revisores independentes, um por dimensão, e um verificador cético por dimensão. O verificador reabriu cada evidência, tentou refutar o achado e reviu a severidade e a correção. Nenhum ficheiro do repositório foi alterado durante a auditoria; os scripts de verificação correram na pasta de rascunho. O Docker estava em pausa, por isso os testes de integração não correram; os 107 unitários passaram (`pytest -m unitario`: 107 passed, 207 deselected) e `ruff check src tests` estava limpo.

**Escala de severidade:** Crítico (o sistema falha, dados errados, violação de licença ou de privacidade, ou erro que põe em causa um resultado central); Alto (resultado ou afirmação importante errada, requisito do enunciado em falta, bug com efeito real); Médio (incoerência visível, bug em caso-limite, risco de reprodução); Baixo (melhoria clara e pequena); Cosmético.

Os nomes de pessoas foram substituídos pelo papel, e os caminhos locais por marcadores.

## 1. Resumo

**184 achados**, todos confirmados pelo verificador (165 confirmados e 19 parciais; 0 refutados). Severidade depois da verificação: 0 críticos, 25 altos, 67 médios, 61 baixos, 31 cosméticos.

| Dimensão | Achados | Crítico | Alto | Médio | Baixo | Cosmético |
|---|---|---|---|---|---|---|
| ETL — ETL, origem, DW e infraestrutura | 14 | 0 | 1 | 3 | 5 | 5 |
| ML — Análise, previsão, deteção precoce e micro-lotes | 14 | 0 | 0 | 1 | 10 | 3 |
| MB — Metabase, reviews e MongoDB | 19 | 0 | 3 | 6 | 7 | 3 |
| TST — Testes, CI, ferramentas, segurança e higiene do repositório | 21 | 0 | 0 | 5 | 11 | 5 |
| REL1 — Relatório cap. 1 a 5 e cumprimento do enunciado | 23 | 0 | 7 | 7 | 7 | 2 |
| REL2 — Relatório cap. 6 a 10, anexos e montagem | 29 | 0 | 4 | 16 | 4 | 5 |
| DOC — Documentação fora do relatório | 18 | 0 | 2 | 7 | 7 | 2 |
| LING — Língua, estilo e referências | 22 | 0 | 2 | 7 | 8 | 5 |
| RAST — Requisitos, rastreabilidade e seguimento da auditoria inicial | 24 | 0 | 6 | 15 | 2 | 1 |
| **Total** | **184** | **0** | **25** | **67** | **61** | **31** |

**Temas.**
1. **O relatório descreve o sistema de 31/10.** Faltam o MongoDB e as reviews (Fase 9), os micro-lotes (Fase 10), os resultados da D-03, a D-09 e a D-12 nos anexos, a ZAZA, os 5 V e os cenários aplicacionais. O RM1 está contraditório (Metabase recriado ou não). As contagens estão desatualizadas (6 dashboards, 43 cartões, 208 testes), e os Anexos A, B, C, E, G, H e I também.
2. **Os materiais da defesa estão desatualizados**, em plena fase de ensaios: respostas com o estado de 09/11, contradições nas notas, o roteiro não arranca o MongoDB.
3. **Bugs pequenos no código:** execuções interrompidas ficam «em_curso»; 3 extrações da origem sem transação só de leitura; a guarda dos micro-lotes deixa apagar a base do Metabase; KeyError sem produtos de teste; o `criar_dw --atualizar` não reaplica um SQL alterado; o provisionamento não arquiva cartões obsoletos; 14 testes puros fora da CI; unitários que não correm sem `.env`; *hook* não executável fora do Windows.
4. **Rigor metodológico:** fuga de escala do Google Trends nas variáveis do produto (normalização ao máximo de toda a janela); codificação pela média e limiar P90 dentro da amostra (H-02); falta de referência simples e de período independente; falsos negativos no filtro das reviews.

**Decisões do utilizador (10/12):** relatório em Typst com o modelo do grupo (fonte no repositório); corrigir o código e correr a bateria completa; reescalar o Google Trends e reexecutar; retirar do Git os ficheiros de trabalho; lâminas em PowerPoint; incluir a correção do H-02, os cortes de 2018 com IC, o RM9 e os falsos negativos das reviews. O plano de correções por blocos está no diário de 2026-12-10.

## 2. Lista de achados

### ETL — ETL, origem, DW e infraestrutura

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [ETL-01](#etl-01) | Alto | confirmado | `docs/relatorio/cap6_integracao.md:47` | O cap. 6 não descreve a etapa reviews (MongoDB → DW) nem as regras Q11–Q13 (já conhecido) |
| [ETL-02](#etl-02) | Médio | confirmado | `docs/relatorio/anexos/C_regras_qualidade.md:7` | Os Anexos A, B, C e I descrevem o DW anterior à Fase 9 e às D-03/D-09/D-12 |
| [ETL-03](#etl-03) | Médio | confirmado | `src/etl/extratores/extract_origem.py:22` | O ETL lê a origem com o superutilizador e as extrações das dimensões não usam transação só de leitura, ao contrário do que o relatório e o ADR-0019 afirmam |
| [ETL-05](#etl-05) | Médio | confirmado | `src/main_etl.py:121` | Execuções interrompidas ficam presas em «em_curso» e fazem falhar os verificadores |
| [ETL-04](#etl-04) | Baixo | parcial | `.env.example:42` | O DADOS_ORIGEM_DIR por omissão não corresponde à disposição real dos CSV na máquina do grupo |
| [ETL-06](#etl-06) | Baixo | confirmado | `docs/relatorio/cap6_integracao.md:310` | Uma reexecução gera sempre 222 deteções Q07, ao contrário do que o cap. 6 afirma |
| [ETL-07](#etl-07) | Baixo | confirmado | `src/main_etl.py:75` | A etapa dimensoes aceita uma data de referência anterior à dos factos e pode anular datas de lançamento |
| [ETL-08](#etl-08) | Baixo | confirmado | `docker/docker-compose.yml:25` | A imagem postgres:16 só fixa a versão principal, mas o cap. 8 afirma «versões fixas» e «requirements.txt» |
| [ETL-09](#etl-09) | Baixo | confirmado | `src/bootstrap/criar_dw.py:138` | O SHA-256 dos ficheiros SQL é registado mas nunca comparado |
| [ETL-10](#etl-10) | Cosmético | confirmado | `docker/docker-compose.yml:4` | O cabeçalho do Compose manda fazer «up -d» de tudo, contra as suas próprias notas e o README |
| [ETL-11](#etl-11) | Cosmético | confirmado | `README.md:103` | As instruções de criar_dw não correspondem ao que o código faz numa instalação nova |
| [ETL-12](#etl-12) | Cosmético | confirmado | `database/dw/02_ctl.sql:64` | O texto do catálogo de regras cita um indicador inexistente (Q01) e o ADR-0013 descreve mal a Q13 |
| [ETL-13](#etl-13) | Cosmético | confirmado | `src/main_etl.py:171` | Código morto e recursos não libertados em caminhos de erro |
| [ETL-14](#etl-14) | Cosmético | confirmado | `src/etl/loaders/loader.py:59` | O upsert das dimensões reescreve todas as linhas e infla linhas_carregadas |

### ML — Análise, previsão, deteção precoce e micro-lotes

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [ML-02](#ml-02) | Médio | confirmado | `src/analise/variaveis.py:111` | Google Trends normalizado pelo máximo de toda a janela de recolha: a escala das variáveis de GT depende do futuro (M1, M3, A_GT, A_MOMENTUM_GT) |
| [ML-01](#ml-01) | Baixo | confirmado | `src/main_microlotes.py:52` | Micro-lotes: a guarda contra apagar bases só recusa o DW e a origem, e `--base metabase_app --recriar` apaga a base do Metabase |
| [ML-03](#ml-03) | Baixo | parcial | `src/main_microlotes.py:38` | A análise nunca lê `fora_periodo`: a exclusão de março de 2020 depende só de a referência não passar de 2020-02-24, e nada impõe esse limite |
| [ML-04](#ml-04) | Baixo | parcial | `docs/decisoes/ADR-0010-detecao-precoce-por-produto.md:64` | Falta uma referência simples em unidades com os talões D1–14, e o ADR-0010 cita uma regressão linear que não existe |
| [ML-05](#ml-05) | Baixo | confirmado | `docs/apresentacao/notas.md:242` | As notas da apresentação contradizem-se sobre o sMAPE e o RMSE e descrevem mal a referência da deteção |
| [ML-06](#ml-06) | Baixo | confirmado | `docs/apresentacao/notas.md:228` | Referências a linhas de código desatualizadas nas notas da apresentação e no ADR-0009 |
| [ML-07](#ml-07) | Baixo | confirmado | `src/analise/catalogo_modelos.py:12` | A janela-alvo do produto aparece umas vezes como D+14 a D+83 e outras como D+14 a D+84 |
| [ML-08](#ml-08) | Baixo | confirmado | `docs/glossario.md:26` | O glossário define mal o par ativo e a origem móvel |
| [ML-09](#ml-09) | Baixo | confirmado | `src/main_analise.py:194` | A etapa `deteccao` falha com KeyError quando ainda não há produtos de teste (referência anterior a cerca de 2019-01-21) |
| [ML-10](#ml-10) | Baixo | confirmado | `src/analise/deteccao_precoce.py:63` | A codificação dos atributos pela média não usa validação cruzada no treino: cada produto vê o seu próprio alvo |
| [ML-11](#ml-11) | Baixo | confirmado | `src/main_analise.py:51` | RM9 continua por implementar: os modelos são retreinados em cada execução e nenhum artefacto é guardado (já conhecido) |
| [ML-12](#ml-12) | Cosmético | confirmado | `docs/fase10_microlotes.md:23` | O documento da Fase 10 diz que o esquema tem 13 ficheiros; hoje são 15 |
| [ML-13](#ml-13) | Cosmético | confirmado | `docs/fase5_analise.md:213` | A Fase 5 dá 334 alertas do M2 num parágrafo e 333 na tabela seguinte, sem explicar a diferença |
| [ML-14](#ml-14) | Cosmético | confirmado | `database/queries/02_deteccao_precoce.sql:103` | A regra «Percentil ≥ 90 = alerta» do dashboard 2 não é exata |

### MB — Metabase, reviews e MongoDB

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [MB-01](#mb-01) | Alto | confirmado | `docs/relatorio/montagem/01_resumos.md:10` | Resumo e Abstract desatualizados: «seis dashboards», «o Metabase não foi recriado» e nenhuma menção ao MongoDB |
| [MB-02](#mb-02) | Alto | confirmado | `docs/relatorio/cap8_construcao_validacao.md:68` | A Fase 9 (reviews em MongoDB) falta nos cap. 7 a 10 e nos anexos A, C, H e I, e o cap. 8 diz que as bases não relacionais foram excluídas |
| [MB-03](#mb-03) | Alto | confirmado | `docs/relatorio/cap3_planeamento.md:161` | Confirmado: os cap. 3 e 5 negam o MongoDB e os semiestruturados (a frase do cap. 3 está na l. 161, não na 159) (já conhecido) |
| [MB-04](#mb-04) | Médio | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:365` | Contagens do Metabase desatualizadas no relatório: 14 objetos, 43 cartões, 6 ficheiros SQL, 12/12 e 7 vistas |
| [MB-05](#mb-05) | Médio | confirmado | `src/metabase/dashboards.py:120` | O texto do dashboard 6 diz «regras Q01–Q10», mas o dashboard mostra o Q11 e as cargas das reviews |
| [MB-06](#mb-06) | Médio | confirmado | `docs/apresentacao/roteiro-demo.md:54` | Roteiro da demonstração: o MongoDB não é arrancado nem verificado antes do minuto 4–5, e faltam o comando mongosh, o 13/13 e a demonstração por perfil |
| [MB-07](#mb-07) | Médio | confirmado | `docs/decisoes/ADR-0012-metabase-como-visualizacao.md:37` | O ADR-0012 e os documentos das fases 7 e 10 não foram atualizados depois da D-12 (14 objetos, 6 dashboards, «sem grupos por perfil») |
| [MB-09](#mb-09) | Médio | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:416` | Confirmado: falta a figura do dashboard 7, e o plano B da demonstração também não a tem (já conhecido) |
| [MB-10](#mb-10) | Médio | confirmado | `docs/relatorio/anexos/repositorio/E_lista_testes.md:196` | Confirmado (Anexo E): as linhas da Fase 7 citam um teste que já não existe, e faltam os testes da D-12 e da Fase 9 (já conhecido) |
| [MB-08](#mb-08) | Baixo | parcial | `docs/relatorio/cap4_requisitos.md:112` | O analista de BI tem «administração do Metabase» na Tabela 4.3, mas a conta do perfil só lê |
| [MB-11](#mb-11) | Baixo | confirmado | `src/etl/transforms/transform_reviews.py:24` | O filtro de vestuário e a correspondência têm falsos negativos sistemáticos que não foram medidos («with Belt», «Boot Cut», «Paper Bag», «long-sleeve») |
| [MB-12](#mb-12) | Baixo | confirmado | `src/utils/verificar_fase9.py:153` | A precisão de 96 % é por produto × termo (não por review) e foi marcada sobretudo pelo modelo de linguagem, sem medida de concordância |
| [MB-13](#mb-13) | Baixo | confirmado | `docs/fase9_reviews.md:197` | A «recontagem independente» reutiliza as funções de filtro e correspondência do ETL |
| [MB-14](#mb-14) | Baixo | confirmado | `tests/test_fase7_metabase.py:45` | Os 8 testes de especificação do Metabase não têm o marcador unitario e o modelo de permissões não tem teste unitário: ficam fora da CI e do hook |
| [MB-15](#mb-15) | Baixo | confirmado | `src/metabase/provisionar.py:292` | O provisionamento não arquiva os cartões nem os dashboards que saíram da especificação |
| [MB-16](#mb-16) | Baixo | confirmado | `src/metabase/__init__.py:15` | Palavras-passe por omissão usadas sem aviso e Metabase sem chave de cifra para as credenciais da ligação |
| [MB-17](#mb-17) | Cosmético | confirmado | `tests/test_fase7_metabase.py:4` | Docstrings e comentários com o estado anterior à D-12 e à Fase 9 |
| [MB-18](#mb-18) | Cosmético | confirmado | `database/queries/07_lojas.sql:25` | O cartão l_variacao diz «lojas com venda nas 4 semanas», mas conta semanas com talões ou reposições |
| [MB-19](#mb-19) | Cosmético | parcial | `docs/relatorio/cap7_visualizacao_analise.md:387` | A direção aparece como perfil principal do dashboard 4, mas é secundária na Tabela 4.10 |

### TST — Testes, CI, ferramentas, segurança e higiene do repositório

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [TST-01](#tst-01) | Médio | confirmado | `tests/test_fase7_metabase.py:45` | 14 testes puros (sem bases) ficam fora da CI e do hook por falta do marcador unitario |
| [TST-04](#tst-04) | Médio | confirmado | `docs/diario.md:13` | Os 5 testes completo não voltaram a correr depois das alterações ao ETL e ao DW posteriores a 08/11 |
| [TST-05](#tst-05) | Médio | confirmado | `docs/apresentacao/notas.md:278` | Contagens de testes desatualizadas nas notas de apresentação, na rastreabilidade e no ADR-0016 |
| [TST-06](#tst-06) | Médio | confirmado | `docs/relatorio/cap8_construcao_validacao.md:102` | Cap. 8 e Anexo E contam 208 testes; a lista vem de uma folha .xlsx congelada que não se consegue regenerar (já conhecido) |
| [TST-07](#tst-07) | Médio | confirmado | `docs/relatorio/anexos/H_guia_instalacao.md:119` | Anexo H (instalação) e Anexo I (inventário) não acompanham o repositório: faltam MongoDB, micro-lotes, unitários, hook e 14 ficheiros de código |
| [TST-02](#tst-02) | Baixo | parcial | `src/utils/antes_do_commit.py:20` | O hook de pré-commit protege menos do que os documentos dizem: não corre em Linux/macOS, aceita .env e tem padrões permissivos |
| [TST-03](#tst-03) | Baixo | confirmado | `requirements.txt:2` | «Mínimo técnico Python 3.11» é falso para o requirements.lock (numpy 2.5.4 e scipy 1.18.1 exigem 3.12) |
| [TST-08](#tst-08) | Baixo | confirmado | `tests/test_fase0_bases.py:9` | A bateria unitária não corre sem .env: 10 erros de recolha, ao contrário do que dizem as docstrings e o ADR-0016 |
| [TST-09](#tst-09) | Baixo | parcial | `tests/test_fase4_google_trends.py:138` | Marcadores incoerentes: 7 testes unitario e integracao ao mesmo tempo e 4 testes que precisam dos CSV sem marcador |
| [TST-10](#tst-10) | Baixo | confirmado | `tests/test_fase7_metabase.py:349` | Os testes do Metabase e do MongoDB saltam (skip) também com erros de autenticação ou de configuração |
| [TST-11](#tst-11) | Baixo | parcial | `.gitignore:2` | .gitignore com lacunas: variantes de .env, reviews descomprimidas, ficheiros de bloqueio do Office e intermédios do relatório |
| [TST-12](#tst-12) | Baixo | confirmado | `pytest.ini:4` | `python -m pytest` sem opções corre os testes destrutivos que recriam a base de origem |
| [TST-13](#tst-13) | Baixo | confirmado | `docs/relatorio/montagem/relatorio_consolidado.md:2745` | Ficheiros de trabalho desatualizados versionados e ligados como documentação atual |
| [TST-14](#tst-14) | Baixo | confirmado | `docs/relatorio/montagem/render.py:20` | Cadeia de figuras e de montagem do relatório com dependências não declaradas e «Nuna Lie» fixo |
| [TST-15](#tst-15) | Baixo | confirmado | `.github/workflows/ci.yml:31` | A CI não valida o docker-compose.yml nem os notebooks |
| [TST-16](#tst-16) | Baixo | confirmado | `ruff.toml:5` | `ruff check .` dá 137 erros, todos em scripts de docs/ (a CI só verifica src e tests) (já conhecido) |
| [TST-17](#tst-17) | Cosmético | confirmado | `docs/relatorio/montagem/relatorio_consolidado_provisorio.pdf` | PDF e DOCX do relatório provisório (≈ 21,8 MB) continuam no histórico do Git |
| [TST-18](#tst-18) | Cosmético | confirmado | `.git` | Ramos já integrados por apagar, no local e no remoto |
| [TST-19](#tst-19) | Cosmético | confirmado | `tests/test_fase0_docker.py:29` | Nomes e docstrings de testes desatualizados e verificação de saúde só de 2 dos 4 serviços |
| [TST-20](#tst-20) | Cosmético | confirmado | `tests/test_fase3_factos.py:82` | Código de apoio duplicado nos testes, bases temporárias com nome fixo e limpeza incompleta |
| [TST-21](#tst-21) | Cosmético | parcial | `docs/auditoria/evidencias/env-auditoria.txt:36` | Evidências da auditoria com caminhos locais e identificador do utilizador do Windows; um ficheiro fora de UTF-8 e um .sh com CRLF |

### REL1 — Relatório cap. 1 a 5 e cumprimento do enunciado

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [REL1-01](#rel1-01) | Alto | confirmado | `docs/relatorio/cap1_introducao.md:19` | A Nuna Lie continua a ser a empresa do caso em vez da ZAZA (D-04) nos cap. 1–5, nos resumos e na capa (já conhecido) |
| [REL1-02](#rel1-02) | Alto | confirmado | `docs/relatorio/cap3_planeamento.md:36` | Falta o número do grupo e os nomes completos; a capa só tem lugar para 4 membros num grupo de 5 (já conhecido) |
| [REL1-03](#rel1-03) | Alto | confirmado | `docs/relatorio/cap1_introducao.md:1` | O relatório nunca enquadra o caso em big data (5 V), não caracteriza os cenários aplicacionais nem a velocidade emulada (D-02) (já conhecido) |
| [REL1-04](#rel1-04) | Alto | confirmado | `docs/relatorio/cap5_sistemas_de_dados.md:59` | MongoDB e reviews da Amazon (D-01a) ausentes dos cap. 3 e 5, que afirmam o contrário; P-02 aprovada e não integrada (já conhecido) |
| [REL1-05](#rel1-05) | Alto | confirmado | `docs/relatorio/cap1_introducao.md:103` | Cap. 1, 2, 4 e resumos também contradizem a D-01a: declaram só dados estruturados e excluem os não estruturados |
| [REL1-06](#rel1-06) | Alto | confirmado | `docs/relatorio/cap2_viabilidade.md:161` | A análise legal (2.4) ignora as reviews: licença não declarada, citação obrigatória em falta e user_id pseudonimizado guardado no MongoDB e na raw |
| [REL1-07](#rel1-07) | Alto | confirmado | `docs/relatorio/montagem/01_resumos.md:18` | Resumo e cap. 3 dizem que o Metabase não foi recriado num ambiente isolado; o cap. 2, a Tabela 3.7 e o RM1 dizem que foi (correção C2c-01 incompleta) |
| [REL1-08](#rel1-08) | Médio | confirmado | `docs/relatorio/cap1_introducao.md:15` | O caso não é justificado face às alternativas avaliadas, como pede o enunciado |
| [REL1-09](#rel1-09) | Médio | confirmado | `docs/relatorio/cap5_sistemas_de_dados.md:139` | Estrutura e volumes do DW desatualizados: 48 tabelas, 7 factos, 9 vistas, 15 objetos do Metabase, scripts 01–15, Q01–Q13 e 2,3 GB |
| [REL1-10](#rel1-10) | Médio | confirmado | `docs/relatorio/cap4_requisitos.md:269` | D-12 refletida só em parte: Tabela 4.13 sem RSD7, 43 em vez de 47 cartões, 14 em vez de 15 objetos e «sem análise por loja» |
| [REL1-11](#rel1-11) | Médio | confirmado | `docs/relatorio/cap4_requisitos.md:173` | Os cap. 2, 3 e 4 ainda contam 201 testes; hoje há 314 (303 na bateria rápida, 107 unitários, 6 lento, 5 completo) |
| [REL1-12](#rel1-12) | Médio | confirmado | `docs/relatorio/figuras/fig3_2_arquitetura_global.mmd:14` | A Figura 3.2 mostra as portas antigas (:5434, :5433, :3000), contra a Tabela 3.4 e a D-07 |
| [REL1-13](#rel1-13) | Médio | confirmado | `docs/relatorio/cap3_planeamento.md:117` | Planeamento e cronograma param a 31/10: faltam as Fases 9 e 10, a auditoria de 08/11, as decisões D-01–D-14, os ADR e o calendário de dezembro |
| [REL1-14](#rel1-14) | Médio | confirmado | `docs/relatorio/cap4_requisitos.md:237` | Áreas operacionais sem a integração no modelo global do sistema de informação da organização |
| [REL1-15](#rel1-15) | Baixo | parcial | `docs/relatorio/montagem/01_resumos.md:12` | Os resumos omitem os resultados acrescentados depois de 31/10 e o abstract afirma mais do que o resumo em português |
| [REL1-16](#rel1-16) | Baixo | confirmado | `docs/relatorio/cap5_sistemas_de_dados.md:267` | Uso de «garantir» e «assegurar» nos cap. 1 e 5, contra a regra de escrita |
| [REL1-17](#rel1-17) | Baixo | confirmado | `docs/relatorio/montagem/02_siglas.md:13` | Lista de siglas incompleta e com designações diferentes das do cap. 3 |
| [REL1-18](#rel1-18) | Baixo | confirmado | `docs/rastreabilidade.md:9` | A rastreabilidade, que guia as correções, tem números e referências desatualizados |
| [REL1-19](#rel1-19) | Baixo | confirmado | `docs/relatorio/indice_proposto.md:200` | O índice proposto está desatualizado e contradiz a estrutura atual (anexos, RSD, dashboards, fontes) |
| [REL1-20](#rel1-20) | Baixo | confirmado | `docs/relatorio/montagem/relatorio_consolidado.md:346` | O relatório consolidado é de 01/11 e não reflete nenhuma alteração posterior aos capítulos |
| [REL1-21](#rel1-21) | Baixo | confirmado | `docs/relatorio/cap2_viabilidade.md:57` | Cap. 2 diz que os 5 355 produtos com atributos «não se confundem» com os 5 355 do artigo; o cap. 1 diz que coincidem |
| [REL1-22](#rel1-22) | Cosmético | confirmado | `docs/relatorio/cap4_requisitos.md:178` | RM9 (guardar o modelo treinado) continua «não implementado»; a implementação só foi oferecida (já conhecido) |
| [REL1-23](#rel1-23) | Cosmético | confirmado | `docs/relatorio/cap4_requisitos.md:79` | Duas tabelas sem número nem título nos cap. 4 e 5 |

### REL2 — Relatório cap. 6 a 10, anexos e montagem

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [REL2-01](#rel2-01) | Alto | confirmado | `docs/relatorio/cap10_conclusao.md:25` | Cap. 10, cap. 9, cap. 8 (início), Resumo e índice dos anexos ainda dizem que o Metabase não foi recriado num ambiente isolado (RM1 parcial), contra o cap. 8.6 e o Anexo F |
| [REL2-02](#rel2-02) | Alto | confirmado | `docs/relatorio/cap8_construcao_validacao.md:68` | Cap. 8 e cap. 9 afirmam que não há bases não relacionais nem dados não estruturados, mas o sistema entregue tem MongoDB com as reviews (ADR-0018, ADR-0019) |
| [REL2-03](#rel2-03) | Alto | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:325` | A Fase 9 (reviews da Amazon em MongoDB) não aparece em nenhum dos cap. 7 a 10, no Anexo B nem na bibliografia |
| [REL2-04](#rel2-04) | Alto | confirmado | `docs/relatorio/cap6_integracao.md:29` | Cap. 6 sem a integração das reviews/MongoDB: todos os locais afetados (já conhecido) |
| [REL2-05](#rel2-05) | Médio | confirmado | `docs/relatorio/cap8_construcao_validacao.md:16` | Micro-lotes (Fase 10, D-02) ausentes dos cap. 6 a 10: o cap. 8 ainda diz que o sistema tem oito fases (0 a 7) |
| [REL2-06](#rel2-06) | Médio | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:131` | Resultados da D-03 (antecedência equivalente de 17 dias e persistência dos alertas) não estão no cap. 7 |
| [REL2-07](#rel2-07) | Médio | confirmado | `docs/relatorio/anexos/G_resultados_completos.md:3` | Anexo G («resultados completos», «nenhuma linha foi omitida») não tem as colunas sMAPE e RMSE da D-09 nem as tabelas ml novas |
| [REL2-08](#rel2-08) | Médio | confirmado | `docs/relatorio/anexos/I_inventario_scripts.md:3` | Anexo I (inventário de scripts) desatualizado: faltam 5 SQL e 11 módulos Python, e muitas contagens de linhas estão erradas |
| [REL2-09](#rel2-09) | Médio | confirmado | `docs/relatorio/anexos/H_guia_instalacao.md:119` | Anexo H (guia de instalação) já não reproduz o README: faltam os passos 10–12 (MongoDB, micro-lotes, testes unitários) e há contagens antigas |
| [REL2-10](#rel2-10) | Médio | confirmado | `docs/relatorio/cap8_construcao_validacao.md:127` | Contagens de testes desatualizadas: além do Anexo E e das Tabelas 8.4/8.5 (já conhecido), há mais locais e números errados (já conhecido) |
| [REL2-11](#rel2-11) | Médio | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:365` | Contagens de objetos do DW, consultas e ficheiros SQL anteriores à D-12/Fase 9 (14 objetos, 39 tabelas, 7 vistas, 43 consultas, 6/11 ficheiros) |
| [REL2-12](#rel2-12) | Médio | confirmado | `docs/relatorio/figuras/fig7_1_fluxo_analitico.mmd:19` | Figuras desatualizadas: «6 dashboards», portas antigas, sem MongoDB nem etapa reviews, capturas anteriores às D-04/D-09/D-12 |
| [REL2-13](#rel2-13) | Médio | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:416` | Falta a figura do dashboard 7 (RSD7) no cap. 7 (já conhecido) |
| [REL2-14](#rel2-14) | Médio | confirmado | `docs/relatorio/montagem/relatorio_consolidado.md:1690` | relatorio_consolidado.md e relatorio_consolidado_docx.md versionados estão dessincronizados das fontes dos capítulos |
| [REL2-15](#rel2-15) | Médio | confirmado | `docs/relatorio/montagem/render.py:6` | Montagem do relatório não é reproduzível a partir do repositório (passo Markdown→HTML/DOCX sem script, capa duplicada, dependências não declaradas) |
| [REL2-17](#rel2-17) | Médio | confirmado | `docs/relatorio/montagem/01_resumos.md:12` | Resumo e Abstract descrevem o sistema de 01/11: seis dashboards e sem a fonte semiestruturada nem os micro-lotes |
| [REL2-18](#rel2-18) | Médio | confirmado | `docs/relatorio/anexos/C_regras_qualidade.md:7` | Anexos A e C são um retrato do DW de 31/10: faltam tabelas, vistas, colunas e as regras Q11–Q13 |
| [REL2-19](#rel2-19) | Médio | confirmado | `docs/relatorio/cap8_construcao_validacao.md:254` | Cap. 8 não refere os 20 ADR nem a documentação criada depois de 31/10; ambiente ainda descrito com requirements.txt |
| [REL2-20](#rel2-20) | Médio | confirmado | `docs/relatorio/cap9_analise_critica.md:159` | Falta no cap. 9 o texto da D-13 (porque os resultados não são comparáveis com o SO-fore do artigo do Visuelle 2.0) (já conhecido) |
| [REL2-21](#rel2-21) | Médio | confirmado | `docs/relatorio/cap10_conclusao.md:7` | Nuna Lie como empresa do caso nos ficheiros da conclusão e da montagem (ZAZA em falta) (já conhecido) |
| [REL2-16](#rel2-16) | Baixo | parcial | `docs/relatorio/montagem/capa.html:10` | A capa tem lugar para 4 membros, mas o grupo tem 5 |
| [REL2-22](#rel2-22) | Baixo | confirmado | `docs/relatorio/cap9_analise_critica.md:80` | Cap. 9 não reflete as mudanças posteriores a 31/10 (testes unitários e CI, auditoria inicial, P-03) |
| [REL2-23](#rel2-23) | Baixo | confirmado | `docs/relatorio/cap6_integracao.md:403` | Cap. 6 atribui às Fases 0 a 6 uma bateria de 195 aprovados que incluía a Fase 7; o cap. 8 dá 166 para a Fase 6 |
| [REL2-24](#rel2-24) | Baixo | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:290` | A Figura 7.6 mostra «0,4368» como MAE do sazonal ingénuo (categoria, h = 1) no DW, mas a Tabela 7.13 dá 0,424, sem explicação no texto |
| [REL2-25](#rel2-25) | Cosmético | confirmado | `docs/relatorio/cap6_integracao.md:262` | Remissão errada: a utilidade do Google Trends não é avaliada no cap. 8 |
| [REL2-26](#rel2-26) | Cosmético | confirmado | `docs/relatorio/montagem/02_siglas.md:29` | Lista de siglas incompleta para os capítulos atuais |
| [REL2-27](#rel2-27) | Cosmético | confirmado | `docs/relatorio/anexos/D_diagramas_bpmn.md:9` | SHA-256 dos .bpmn só coincide com o conteúdo do Git (LF), não com a cópia de trabalho em Windows (CRLF) |
| [REL2-28](#rel2-28) | Cosmético | confirmado | `docs/relatorio/montagem/render.py:2` | Erros de ruff nos scripts do relatório (parte dos 137 conhecidos) (já conhecido) |
| [REL2-29](#rel2-29) | Cosmético | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:3` | Linhas de estado «Aprovado pelo grupo (31/10/2026)» em capítulos alterados depois dessa data |

### DOC — Documentação fora do relatório

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [DOC-01](#doc-01) | Alto | confirmado | `docs/apresentacao/perguntas-dificeis.md:100` | A pergunta 16 diz que os alertas por atributo não foram avaliados, mas a D-03 já os avaliou |
| [DOC-02](#doc-02) | Alto | confirmado | `docs/apresentacao/perguntas-dificeis.md:133` | Respostas da defesa com o estado de 09/11: P-01 por implementar, ADR-R e 18 ADR por aprovar |
| [DOC-03](#doc-03) | Médio | confirmado | `docs/apresentacao/roteiro-demo.md:54` | O minuto 4–5 da demonstração usa o MongoDB, mas o roteiro nunca o arranca nem diz como abrir o mongosh |
| [DOC-04](#doc-04) | Médio | parcial | `docs/apresentacao/roteiro-demo.md:17` | Roteiro desatualizado: provisionar --demo antes de criar a base, números antigos, sem dashboard 7 nem perfis |
| [DOC-05](#doc-05) | Médio | confirmado | `docs/apresentacao/notas.md:242` | notas.md contradiz-se: sMAPE/RMSE «em falta», ADR-R «Proposta», cap. 1 «a escrever», 12 ficheiros de testes |
| [DOC-06](#doc-06) | Médio | confirmado | `docs/rastreabilidade.md:47` | Contagens de testes antigas (101 unitários, 224 rápidos, 23 e 13 na Fase 9) |
| [DOC-07](#doc-07) | Médio | confirmado | `README.md:32` | O DW tem 7 tabelas de factos, mas README, notas e perguntas dizem 6 |
| [DOC-08](#doc-08) | Médio | confirmado | `docs/decisoes/ADR-0012-metabase-como-visualizacao.md:28` | ADR-0012 não foi revisto depois da D-12: 14 objetos, 6 dashboards e «só existe o administrador» |
| [DOC-09](#doc-09) | Médio | confirmado | `docs/apresentacao/notas.md:185` | 32 requisitos (6 RSD) contra os 33 do cap. 4 e do ADR-0020 |
| [DOC-10](#doc-10) | Baixo | confirmado | `docs/apresentacao/notas.md:106` | Referências ficheiro:linha desatualizadas no plano de estudo, numa resposta e no ADR-0009 |
| [DOC-11](#doc-11) | Baixo | confirmado | `docs/rastreabilidade.md:9` | Os documentos citam o CLAUDE.md como norma, mas o ficheiro está fora do repositório |
| [DOC-12](#doc-12) | Baixo | confirmado | `docs/decisoes/ADR-0019-reviews-amazon-mongodb.md:74` | Referências a ADR-R e a ramos por integrar depois da aceitação e da integração |
| [DOC-13](#doc-13) | Baixo | confirmado | `docs/fase10_microlotes.md:23` | fase10 ainda fala de 13 ficheiros SQL e de 6 dashboards principais |
| [DOC-14](#doc-14) | Baixo | confirmado | `docs/decisoes/ADR-0001-dois-servidores-postgresql.md:13` | Tamanhos e tempos divergentes entre ADR, README e medições atuais |
| [DOC-15](#doc-15) | Baixo | confirmado | `docs/fase1_origem.md:126` | «Como executar» da Fase 1 manda correr todos os testes como se fossem 2–3 min |
| [DOC-16](#doc-16) | Baixo | confirmado | `docs/fase4_google_trends.md:206` | fase4 ainda afirma que todas as fontes são estruturadas |
| [DOC-17](#doc-17) | Cosmético | confirmado | `docs/glossario.md:28` | Glossário diz dias 14 a 84, as perguntas dizem 14 a 83 |
| [DOC-18](#doc-18) | Cosmético | confirmado | `README.md:43` | A árvore do README começa numa pasta com outro nome |

### LING — Língua, estilo e referências

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [LING-01](#ling-01) | Alto | confirmado | `docs/relatorio/montagem/capa.html:6` | ZAZA vs Nuna Lie: além dos capítulos, a capa, o Resumo, as figuras 7.3–7.8 e uma ajuda da linha de comandos ainda mostram a Nuna Lie como empresa (já conhecido) |
| [LING-02](#ling-02) | Alto | confirmado | `docs/relatorio/cap5_sistemas_de_dados.md:59` | Afirmações de «só dados estruturados» e regras Q01–Q10 em mais sítios do que os conhecidos; a linha do cap. 3 é a 161, não a 159 (já conhecido) |
| [LING-03](#ling-03) | Médio | confirmado | `docs/relatorio/cap6_integracao.md:306` | Verbos proibidos «garantir» e «assegurar» ainda presentes no relatório e em documentos atuais |
| [LING-04](#ling-04) | Médio | confirmado | `docs/decisoes/ADR-0003-ambito-das-fontes.md:60` | «Amostra validada à mão» quando 77 dos 100 itens foram marcados por um modelo de linguagem |
| [LING-06](#ling-06) | Médio | confirmado | `docs/decisoes/ADR-0014-dados-e-binarios-fora-do-git.md:64` | ADR chamam «anonimizados» aos identificadores que o relatório trata como pseudonimizados |
| [LING-07](#ling-07) | Médio | confirmado | `src/metabase/dashboards.py:120` | Texto visível do dashboard 6 e materiais da defesa dizem Q01–Q10, mas a quarentena tem Q01–Q13 |
| [LING-08](#ling-08) | Médio | confirmado | `docs/relatorio/montagem/01_resumos.md:10` | Contagens antigas: «seis dashboards» no Resumo e noutros textos atuais, «6 factos» no README |
| [LING-10](#ling-10) | Médio | confirmado | `docs/apresentacao/perguntas-dificeis.md:100` | Materiais da defesa com respostas desatualizadas, contraditórias e remissões para rascunhos ADR-R |
| [LING-11](#ling-11) | Médio | confirmado | `docs/relatorio/montagem/relatorio_consolidado.md:2081` | Relatório consolidado versionado é de 01/11 e contradiz os capítulos atuais |
| [LING-05](#ling-05) | Baixo | parcial | `docs/relatorio/bibliografia.md:11` | Hou et al. (2024) citado em vários documentos e ausente da bibliografia do relatório |
| [LING-09](#ling-09) | Baixo | parcial | `src/analise/catalogo_modelos.py:12` | Período-alvo da deteção precoce descrito como D+14 a D+84 em vez de D+14 a D+83 |
| [LING-12](#ling-12) | Baixo | confirmado | `docs/relatorio/montagem/capa.html:9` | Número do grupo e nomes em falta; a capa só tem 4 linhas para um grupo de 5 (já conhecido) |
| [LING-13](#ling-13) | Baixo | confirmado | `docs/relatorio/bibliografia.md:35` | Skenderi et al. (2022) sem DOI e com páginas da versão CVF em vez da versão IEEE |
| [LING-14](#ling-14) | Baixo | confirmado | `docs/decisoes/ADR-0011-previsao-e-protocolo-de-avaliacao.md:103` | Hyndman e Athanasopoulos (2021) citado sem entrada; métodos e bibliotecas citados de forma desigual |
| [LING-16](#ling-16) | Baixo | confirmado | `docs/relatorio/montagem/02_siglas.md:13` | Códigos D-xx e ADR usados no relatório sem definição; D1–D10 e D-01–D-14 confundem-se |
| [LING-17](#ling-17) | Baixo | confirmado | `src/metabase/dashboards.py:114` | Textos visíveis: «painel» por dashboard, género de «dashboard» variável, «vs»/«versus» e valores sem acento |
| [LING-19](#ling-19) | Baixo | confirmado | `README.md:43` | Raiz da árvore do README e índice proposto desatualizados |
| [LING-15](#ling-15) | Cosmético | confirmado | `docs/relatorio/cap1_introducao.md:143` | Listas de referências no fim dos capítulos divergem da bibliografia aprovada |
| [LING-18](#ling-18) | Cosmético | parcial | `docs/glossario.md:11` | Glossário dá um período do Visuelle 2.0 diferente do medido no relatório |
| [LING-20](#ling-20) | Cosmético | parcial | `docs/decisoes/ADR-0005-carga-incremental-simulada.md:23` | Um brasileirismo e duas formas a rever (AO90 e léxico) |
| [LING-21](#ling-21) | Cosmético | parcial | `docs/relatorio/cap5_sistemas_de_dados.md:139` | Itálicos, maiúsculas, aspas e percentagens sem convenção única no relatório |
| [LING-22](#ling-22) | Cosmético | confirmado | `docs/relatorio/cap2_viabilidade.md:31` | Citações múltiplas fora da ordem APA 7 |

### RAST — Requisitos, rastreabilidade e seguimento da auditoria inicial

| Id | Severidade | Veredicto | Local | Achado |
|---|---|---|---|---|
| [RAST-01](#rast-01) | Alto | confirmado | `docs/relatorio/cap10_conclusao.md:25` | O C2c-01 (RM1) ficou por fechar no Resumo, na conclusão e nos cap. 8 e 9, que ainda dizem que o Metabase não foi recriado |
| [RAST-02](#rast-02) | Alto | confirmado | `docs/relatorio/cap1_introducao.md:103` | A frase «só fontes estruturadas; o Google Trends é a fonte distinta» repete-se no Resumo e nos cap. 1, 6, 9 e 10, e a rastreabilidade só acompanha dois locais |
| [RAST-13](#rast-13) | Alto | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:131` | Os resultados da D-03 (antecedência e persistência dos alertas) e o resultado negativo das reviews faltam nos cap. 7, 9 e 10 (resto do H-01) |
| [RAST-19](#rast-19) | Alto | confirmado | `docs/relatorio/montagem/01_resumos.md:3` | A D-04 ainda não chegou ao relatório: a Nuna Lie aparece como a empresa do caso, também no Resumo, no Abstract e no cap. 10 (conhecido; espera pelo modelo do docente) (já conhecido) |
| [RAST-22](#rast-22) | Alto | confirmado | `docs/relatorio/cap3_planeamento.md:36` | Faltam o número do grupo e os nomes completos dos membros (conhecido) (já conhecido) |
| [RAST-23](#rast-23) | Alto | confirmado | `docs/rastreabilidade.md:24` | O enquadramento de big data (5 V) e os cenários aplicacionais continuam fora do relatório (conhecido); a rastreabilidade aponta para o cap. 1 (já conhecido) |
| [RAST-03](#rast-03) | Médio | confirmado | `docs/relatorio/cap4_requisitos.md:147` | A evidência dos requisitos e outros capítulos usam contagens anteriores à D-12 e à Fase 9 (43 cartões, 14 objetos, 6 dashboards, 6 factos) |
| [RAST-04](#rast-04) | Médio | confirmado | `docs/relatorio/cap4_requisitos.md:273` | A D-12 (RSD7 e RO8) não chegou a toda a rastreabilidade: a Tabela 4.13 não tem o RSD7, e outras tabelas e o cap. 1 contradizem a análise por loja |
| [RAST-05](#rast-05) | Médio | confirmado | `docs/relatorio/cap4_requisitos.md:156` | Os requisitos do cap. 4 não cobrem as Fases 9 e 10 (reviews em MongoDB e micro-lotes), por isso estes componentes e os seus testes não têm requisito |
| [RAST-06](#rast-06) | Médio | confirmado | `docs/relatorio/cap4_requisitos.md:163` | O RC8 (Must, parcial) não abrange o identificador pseudónimo das reviews da Amazon, e a proposta P-03 não chega ao relatório |
| [RAST-07](#rast-07) | Médio | confirmado | `docs/relatorio/anexos/E_testes_aceitacao.md:3` | Contagens de testes desatualizadas no relatório e na rastreabilidade (conhecido no Anexo E e nas Tabelas 8.4/8.5; há outros locais) (já conhecido) |
| [RAST-08](#rast-08) | Médio | parcial | `docs/relatorio/cap8_construcao_validacao.md:52` | O C2b-03 continua aberto: os cap. 5 a 8 não usam as alternativas dos ADR, e o cap. 8 diz que não houve comparação |
| [RAST-09](#rast-09) | Médio | confirmado | `docs/relatorio/cap9_analise_critica.md:57` | O C2c-02 continua aberto: o entregável 9 pede pressupostos, e o relatório não tem nenhum explícito |
| [RAST-10](#rast-10) | Médio | confirmado | `docs/rastreabilidade.md:44` | O achado D-01 (escalabilidade) continua aberto no relatório: o texto existe em enquadramento_5v.md, mas não foi passado para os capítulos |
| [RAST-11](#rast-11) | Médio | confirmado | `docs/relatorio/cap6_integracao.md:1` | O C2b-02 continua aberto: os cap. 5 e 6 não citam os requisitos que justificam cada mecanismo |
| [RAST-12](#rast-12) | Médio | confirmado | `docs/relatorio/cap4_requisitos.md:237` | O C1-04 continua aberto: as áreas operacionais não descrevem a integração no sistema de informação da organização |
| [RAST-14](#rast-14) | Médio | confirmado | `docs/apresentacao/perguntas-dificeis.md:100` | Os materiais da defesa (D-14) têm respostas desatualizadas ou contraditórias, que podem ficar decoradas nos ensaios |
| [RAST-16](#rast-16) | Médio | confirmado | `docs/rastreabilidade.md:9` | A rastreabilidade e as notas da defesa têm contagens, referências e estados incoerentes com o cap. 4 e com a própria legenda |
| [RAST-18](#rast-18) | Médio | confirmado | `docs/rastreabilidade.md:26` | Continuam abertos achados de severidade Baixa que a rastreabilidade regista como «em falta» ou «parcial» (C1-09, C1-10, C2c-10 e C2b-04) |
| [RAST-20](#rast-20) | Médio | confirmado | `docs/relatorio/cap7_visualizacao_analise.md:416` | Falta a figura do dashboard 7 (conhecido), e as Figuras 7.3 a 7.8 são anteriores à D-04 e à D-09 (já conhecido) |
| [RAST-21](#rast-21) | Médio | confirmado | `docs/relatorio/cap9_analise_critica.md:1` | A D-13 continua sem texto no cap. 9 (conhecido) (já conhecido) |
| [RAST-15](#rast-15) | Baixo | parcial | `docs/apresentacao/notas.md:30` | N-01/D-14: não há registo do estudo nem dos ensaios planeados, e o ensaio 1 estava previsto até hoje |
| [RAST-17](#rast-17) | Baixo | confirmado | `docs/ideias.md:11` | Estados desatualizados em docs/ideias.md (P-01, D-08, D-11 e o pedido do modelo ao docente) |
| [RAST-24](#rast-24) | Cosmético | confirmado | `docs/relatorio/cap4_requisitos.md:178` | O RM9 só foi oferecido (conhecido). O estado está coerente, mas implementá-lo mexe na P-03 e no RC8 (já conhecido) |

## 3. Detalhe

### ETL — ETL, origem, DW e infraestrutura

#### ETL-01

**O cap. 6 não descreve a etapa reviews (MongoDB → DW) nem as regras Q11–Q13**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap6_integracao.md:47`
- **Evidência:** cap6_integracao.md não tem nenhuma ocorrência de «reviews», «MongoDB» ou «Q11». cap6:47-50 lista só 3 etapas (dimensoes, factos_internos, google_trends), mas main_etl.py:574-575 tem 4 («"reviews": etapa_reviews»). A Tabela 6.2 (cap6:79-82) não tem a janela [início, fim) das reviews (extract_reviews.py:41-48). A Tabela 6.10 (cap6:216-225) vai só de Q01 a Q10, mas 12_reviews.sql:14-20 insere Q11–Q13. cap6:312 diz «Os testes de idempotência, um para as fontes internas e outro para o Google Trends, são os únicos da integração», mas tests/test_fase9_reviews.py:508 também tem test_reexecucao_a_mesma_data_e_idempotente, e o README.md:160 fala em «5 testes de idempotência». O próprio docs/rastreabilidade.md:45 regista «falta a etapa das reviews no cap. 6».
- **Impacto:** O capítulo do entregável 6 (sistema de integração) não mostra a integração da fonte semiestruturada, que é a que cumpre o requisito das fontes heterogéneas. Um júri que leia só o relatório não a encontra.
- **Correção:** Acrescentar ao cap. 6: a linha de comando da etapa reviews; uma linha na Tabela 6.2 (semanas [segunda-feira a seguir ao watermark, segunda-feira da semana de ref), em UTC, por blocos de 13 semanas); Q11–Q13 na Tabela 6.10 (11 013 / 0 / 0, de docs/fase9_reviews.md:140-142); uma subsecção curta com o mapeamento MongoDB → raw.reviews_amazon/raw.produtos_amazon → stg.opiniao_atributo → dw.fact_opiniao_atributo. Corrigir cap6:312 para três testes de integração (internos, Google Trends, reviews).
- **Verificação:** Confirmado. Um grep a «reviews\|MongoDB\|Q11\|Q13» em cap6_integracao.md só devolve ocorrências de «idempotência». As linhas 47-49 listam 3 etapas, mas main_etl.py:574-576 tem «"reviews": etapa_reviews» e COM_MODO inclui «reviews». A frase de cap6:312 sobre os testes de idempotência («um para as fontes internas e outro para o Google Trends») omite tests/test_fase9_reviews.py:508. README.md:160 fala em «5 testes de idempotência (Fases 3 a 6 e 9)», que são de integração e análise. docs/rastreabilidade.md:45 regista «falta a etapa das reviews no cap. 6». Já constava da lista de pendentes (falta o MongoDB no cap. 6), por isso known=true. Os números para a Tabela 6.10 estão confirmados em docs/fase9_reviews.md:140-143 (Q11 11 013, Q12 0, Q13 0, Q08 0). Acrescento que cap6:32 diz «regras Q01–Q10» na tabela de módulos e que a Tabela 6.1 (linhas 30-35) também não tem extract_reviews.py nem transform_reviews.py.

#### ETL-02

**Os Anexos A, B, C e I descrevem o DW anterior à Fase 9 e às D-03/D-09/D-12**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/anexos/C_regras_qualidade.md:7`
- **Evidência:** C_regras_qualidade.md:7 tem «Catálogo Q01–Q10, tal como está na base», mas a base tem Q01–Q13 (12_reviews.sql:14-20). C.2 (linha 40) dá «Total 3 618» sem Q11 (11 013 reviews, docs/fase9_reviews.md:140). A_dicionario_dados.md:470 dá «ctl.regra_qualidade \| 5 \| 10» e a linha 471 dá «ctl.script_sql \| 4 \| 11», mas FICHEIROS_SQL tem 15 ficheiros (criar_dw.py:25-28). A.2/A.3 não têm raw.reviews_amazon, raw.produtos_amazon, stg.opiniao_atributo, stg.produtos_amazon, dw.fact_opiniao_atributo, dw.vw_opiniao_atributo, dw.vw_loja_semana, ml.comparacao_reviews, ml.antecedencia_deteccao, ml.curva_espera_deteccao nem ml.persistencia_alertas: um grep a «opiniao\|smape\|vw_loja\|avaliacao_alertas» em docs/relatorio/anexos devolve 0 resultados. A Tabela B.1 (B_mapeamentos_fonte_destino.md:9-15) não tem a linha das reviews. I_inventario_scripts.md:11-23 lista o SQL só até 11_vistas_bi.sql; a linha 45 tem «`src/main_etl.py` \| 477» (hoje 606 linhas) e a 67 tem «especificação dos 6 dashboards»; não aparecem extract_reviews.py, transform_reviews.py, importar_reviews.py, configurar_mongo.py nem main_microlotes.py.
- **Impacto:** Os anexos que documentam o modelo de dados e as regras contradizem a base real e o próprio cap. 4/ADR-0013 (Q01–Q13). A lacuna da fonte semiestruturada também aparece aqui, não só nos cap. 3, 5 e 6.
- **Correção:** Regenerar o Anexo A (o gerador lê os catálogos) e o Anexo I depois de criar_dw --atualizar. Acrescentar a linha das reviews à Tabela B.1. Atualizar o título e as Tabelas C.1/C.2 com Q11–Q13 e as contagens da Fase 9, ou declarar no texto que as contagens são anteriores à Fase 9.
- **Verificação:** Confirmado. C_regras_qualidade.md:7 tem «Catálogo Q01–Q10, tal como está na base», e o total da linha 40 é «3 618», sem Q11. A_dicionario_dados.md:470-471 tem «ctl.regra_qualidade \| 5 \| 10» e «ctl.script_sql \| 4 \| 11», e na linha 412 «código da regra (Q01–Q10)». A Tabela B.1 (B_mapeamentos_fonte_destino.md:11-15) não tem a linha das reviews. I_inventario_scripts.md:23 acaba em 11_vistas_bi.sql; a linha 45 tem «main_etl.py \| 477» e a 67 «especificação dos 6 dashboards». FICHEIROS_SQL (criar_dw.py:25-28) tem 15 ficheiros. O documento é atual (anexo do relatório), não histórico.

#### ETL-03

**O ETL lê a origem com o superutilizador e as extrações das dimensões não usam transação só de leitura, ao contrário do que o relatório e o ADR-0019 afirmam**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `src/etl/extratores/extract_origem.py:22`
- **Evidência:** extract_origem.py:22, 29 e 51 usam «with origem.connect() as c:» seguido de pd.read_sql, sem READ ONLY. Só _copiar_para_dataframe (linha 76) faz «cur.execute("SET TRANSACTION READ ONLY")». O utilizador do ETL é ORIGEM_USER=origem (.env.example:12), que é o POSTGRES_USER do contentor (docker-compose.yml:29); a imagem oficial cria-o como superutilizador. Mesmo assim, cap6_integracao.md:40 diz «Cada extração abre uma transação `SET TRANSACTION READ ONLY`», ADR-0019-reviews-amazon-mongodb.md:45 diz «o ETL lê com um utilizador só de leitura, como na origem relacional (RO3)» e docs/apresentacao/notas.md:75 diz «só a lê, numa transação só de leitura (RO3)».
- **Impacto:** O RO3 (Must, cap4_requisitos.md:145) cumpre-se de facto, porque o código só faz SELECT, mas a proteção descrita não existe nas 3 extrações das dimensões, e não há nenhum papel só de leitura na origem relacional. À pergunta «que utilizador usa o ETL para ler a origem?» a resposta certa é: o superutilizador. Isso contradiz o ADR-0019.
- **Correção:** Mínimo, sem decisão do utilizador: nas 3 extrações das dimensões, usar origem.connect().execution_options(postgresql_readonly=True) ou executar SET TRANSACTION READ ONLY, e corrigir ADR-0019:45 («a origem relacional é lida em transações só de leitura»). Opcional, a decidir pelo utilizador: um papel origem_leitura com default_transaction_read_only=on e variáveis próprias no .env.
- **Verificação:** Confirmado. extract_origem.py:22, 29 e 51 abrem «with origem.connect() as c:» sem READ ONLY; só _copiar_para_dataframe (linha 76) faz «SET TRANSACTION READ ONLY». docker-compose.yml:29 usa ORIGEM_USER como POSTGRES_USER, e a imagem oficial cria esse utilizador como superutilizador. Não há nenhum papel só de leitura na origem: os únicos papéis só de leitura são metabase_leitura e reviews_leitura. ADR-0019:45 diz «o ETL lê com um utilizador só de leitura, como na origem relacional (RO3)», o que é falso para a origem relacional. cap6:40 diz «Cada extração abre uma transação SET TRANSACTION READ ONLY», o que é falso para as 3 extrações das dimensões. O RO3 (cap4:145) cumpre-se na prática, porque o código só faz SELECT. A correção mínima não precisa do utilizador; só o papel dedicado precisa.

#### ETL-04

**O DADOS_ORIGEM_DIR por omissão não corresponde à disposição real dos CSV na máquina do grupo**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `.env.example:42`
- **Evidência:** .env.example:42 tem «DADOS_ORIGEM_DIR=../visuelle2/visuelle2», e o mesmo caminho aparece em README.md:78, data/sources/README.md:4 e H_guia_instalacao.md:11. Na máquina do grupo, os CSV estão diretamente em TP/visuelle2 (sales.csv, customer_data.csv, … sem subpasta visuelle2), e o .env local (não versionado) tem na linha 36 «DADOS_ORIGEM_DIR=../visuelle2».
- **Impacto:** Uma instalação nova, por exemplo na máquina da apresentação ou num clone limpo para os ensaios D-14, que siga o README («copy .env.example .env») falha logo em «python -m src.config», com «DADOS_ORIGEM_DIR não existe ou não é uma pasta» (config.py:127-128).
- **Correção:** Decidir a disposição canónica. A mais simples é alinhar com a máquina atual: pôr DADOS_ORIGEM_DIR=../visuelle2 no .env.example, no README.md:78, em data/sources/README.md:4, no Anexo H:11 e em tests/test_fase0_config.py:14 e :30. Em alternativa, manter o valor e juntar ao README uma nota sobre a pasta que o zip oficial cria.
- **Verificação:** A evidência existe: .env.example:42 tem «DADOS_ORIGEM_DIR=../visuelle2/visuelle2», os CSV estão diretamente em TP/visuelle2 (sales.csv, customer_data.csv, etc., sem subpasta) e o .env local tem «36: DADOS_ORIGEM_DIR=../visuelle2». Mas a documentação é coerente consigo própria: README.md:78, data/sources/README.md:4, H_guia_instalacao.md:11, docs/fase0_ambiente.md:41 e tests/test_fase0_config.py:14 usam todos o mesmo caminho. Esse caminho corresponde à disposição antiga (docs/contexto_novo_chat.md:35, «Trabalho1\visuelle2\visuelle2»). O .env.example:1 manda «copiar para .env e ajustar», o README diz «ou indicada em DADOS_ORIGEM_DIR», e o erro de config.py é imediato e explícito. O que existe é um desalinhamento entre o valor por omissão e a máquina do grupo, sem perda de dados, por isso baixo e não medio. Só pesa se a máquina da apresentação partir de um .env novo.

#### ETL-05

**Execuções interrompidas ficam presas em «em_curso» e fazem falhar os verificadores**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `src/main_etl.py:121`
- **Evidência:** Os tratadores são todos «except Exception as erro:» (main_etl.py:121, 302, 444 e 564), por isso não apanham KeyboardInterrupt/SystemExit; um processo terminado pelo sistema (falta de memória) não chega a nenhum. Já aconteceu: docs/diario.md:72 regista «ficou presa como «em_curso» e foi fechada como «falha»». verificar_fase4.py:141 exige «execuções presas 'em_curso'» = 0, e tests/test_fase3_factos.py:317 também. Além disso, terminar_execucao(…, "sucesso") corre depois do COMMIT (main_etl.py:299). Se falhar, o except marca «falha» uma carga já confirmada. A Tabela de falhas do cap6 (linha 329) diz «execução marcada falha; erro em ctl.erro» mesmo quando a base está indisponível, o que não é possível se a base indisponível for o DW.
- **Impacto:** Com a memória limitada do WSL, um Ctrl+C ou uma morte por falta de memória num ensaio ou na apresentação deixa ctl.execucao incoerente. Os verificadores passam a falhar até à correção manual por SQL.
- **Correção:** Acrescentar «except BaseException» (ou um bloco finally com uma marca) que registe «falha» com uma mensagem como «interrompida (KeyboardInterrupt)» e volte a lançar a exceção. Pôr terminar_execucao("sucesso") fora do try/except da carga. Documentar o SQL de recuperação para as linhas «em_curso» sem processo vivo, ou fechá-las em iniciar_execucao sob o bloqueio consultivo. Ajustar cap6:329 para distinguir origem e DW indisponíveis.
- **Verificação:** Confirmado. Os 4 tratadores são «except Exception as erro:» (main_etl.py:121, 302, 444, 564), e por isso KeyboardInterrupt e SystemExit deixam a linha de ctl.execucao em «em_curso». Os verificadores exigem 0 execuções nesse estado (verificar_fase4.py:141, verificar_fase5.py:103-104, tests/test_fase3_factos.py:317 e :600). Duas precisões. Primeiro, o incidente de docs/diario.md:72 foi numa execução da análise e não do ETL, mas o padrão é o mesmo. Segundo, se terminar_execucao("sucesso") falhar por o DW estar indisponível, o except também falha e não marca «falha». O registo errado só acontece com um erro transitório. Cap6:329 («base indisponível» → «execução marcada falha») só é verdade para a origem: com o DW indisponível, iniciar_execucao falha antes do try e não fica nada registado. Os dados de negócio e os watermarks não ficam inconsistentes, porque estão na transação da carga.

#### ETL-06

**Uma reexecução gera sempre 222 deteções Q07, ao contrário do que o cap. 6 afirma**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap6_integracao.md:310`
- **Evidência:** cap6:310 diz «Uma reexecução sem dados novos não gera deteções». Mas etapa_dimensoes envia sempre os 222 produtos sem atributos (main_etl.py:110-111) e factos_internos corre sempre as dimensões (main_etl.py:321). tests/test_fase2_dw.py:347-350 confirma 222 deteções Q07 na última execução, e o teste de idempotência exclui Q07 da comparação (tests/test_fase3_factos.py:150, «WHERE regra <> 'Q07'»).
- **Impacto:** Cada reexecução e cada micro-lote acrescentam 222 linhas a ctl.quarentena_detecao e atualizam ultima_execucao_id. Quem consultar a quarentena encontra o contrário do que o relatório diz.
- **Correção:** Reformular cap6:310: «A identidade (regra, fonte, chave) impede duplicações em ctl.quarentena. Uma reexecução sem dados novos não cria problemas novos, mas a Q07 é reavaliada em cada carga das dimensões e acrescenta uma deteção por produto ao histórico (ctl.quarentena_detecao).»
- **Verificação:** Confirmado. main_etl.py:110-111 envia sempre os produtos sem atributos para Q07, e quarentena.py:65-72 acrescenta uma linha a ctl.quarentena_detecao e atualiza ultima_execucao_id em cada execução. Os testes assumem este comportamento: test_fase3_factos.py:290 e :440 esperam «222 * número de execuções de dimensoes», e :150 exclui Q07 da comparação de idempotência. O comportamento é intencional; o que está errado é a frase de cap6:310 («Uma reexecução sem dados novos não gera deteções»). A identidade em ctl.quarentena não se duplica, ou seja, a 1.ª frase da linha 310 está certa.

#### ETL-07

**A etapa dimensoes aceita uma data de referência anterior à dos factos e pode anular datas de lançamento**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/main_etl.py:75`
- **Evidência:** etapa_dimensoes (main_etl.py:75-81) não consulta ctl.watermark, ao contrário de _verificar_modo (linhas 187-190) nas etapas com modo. Os marcos filtram pela referência (extract_origem.py:44 «WHERE semana_inicio + 7 <= :ref» e :48 «WHERE data_hora < :ref»), e loader.py:63 sobrescreve «data_lancamento_ref = EXCLUDED.data_lancamento_ref». cap6:56 diz «A etapa `dimensoes` … pode correr em qualquer momento».
- **Impacto:** Depois de cargas incrementais posteriores a 2020-02-24 no DW principal, correr «--etapa dimensoes» com a referência por omissão (2020-02-24) põe a NULL a data de lançamento de produtos que já têm factos carregados, e isso afeta o painel par × semana e a deteção. Hoje o DW principal está a 2020-02-24, por isso o risco é latente.
- **Correção:** Em etapa_dimensoes, ler max(data_referencia) de ctl.watermark e recusar (CargaRecusada) uma referência diferente da última carga dos factos, ou pelo menos uma anterior. Avisar se for posterior. Ajustar cap6:56.
- **Verificação:** Confirmado. etapa_dimensoes (main_etl.py:75-81) não lê ctl.watermark. Os marcos dependem da referência (extract_origem.py:44 e :48), e loader.py:63 sobrescreve data_lancamento_ref sem condição. main_etl não limita a referência (só tem o valor por omissão DATA_REFERENCIA_PADRAO, linha 62/582), por isso o cenário é possível. Também é possível o sentido inverso: num DW carregado até uma referência anterior, correr «--etapa dimensoes» com a referência por omissão (2020-02-24) preenche datas de lançamento posteriores aos factos carregados, o que é uma fuga de informação futura para a dimensão. Hoje o DW principal está a 2020-02-24 e o risco é latente.

#### ETL-08

**A imagem postgres:16 só fixa a versão principal, mas o cap. 8 afirma «versões fixas» e «requirements.txt»**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docker/docker-compose.yml:25`
- **Evidência:** docker-compose.yml:25 e :45 usam «image: postgres:16» (o minor flutua), enquanto metabase (linha 65) e mongo (linha 96) têm versão exata. cap8_construcao_validacao.md:65 diz «versões fixas das imagens», e cap8:199 diz «imagens com versão fixa no Docker Compose e dependências em `requirements.txt`»; desde a D-07, a instalação é feita pelo requirements.lock (README.md:87). Já estava assinalado na auditoria inicial (C2c-07) e continua por resolver.
- **Impacto:** A afirmação de reprodutibilidade do cap. 8 é parcialmente falsa. Um docker pull antes da apresentação pode trazer outro 16.x.
- **Correção:** Fixar postgres:16.15 (a versão validada, docs/auditoria/comandos-executados.md:178) e atualizar tests/test_fase0_docker.py:37, ou corrigir o texto do cap. 8. Em ambos os casos, trocar requirements.txt por requirements.lock em cap8:199.
- **Verificação:** Confirmado. docker-compose.yml:25 e :45 têm «image: postgres:16», e as linhas 65 e 96 têm versões exatas. tests/test_fase0_docker.py:37 fixa «postgres:16». A versão validada é 16.15 (docs/auditoria/comandos-executados.md:178-179). Precisão: requirements.txt existe na raiz com intervalos, e o próprio cap8:65 fala nas «mesmas versões principais (PostgreSQL 16…)». Por isso cap8:199 é impreciso, mas não falso: as versões fixas estão no requirements.lock, como diz cap8:129.

#### ETL-09

**O SHA-256 dos ficheiros SQL é registado mas nunca comparado**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/bootstrap/criar_dw.py:138`
- **Evidência:** sha256_sql e _registar (criar_dw.py:52-63) gravam o SHA-256 em ctl.script_sql, mas atualizar só compara nomes («SELECT nome FROM ctl.script_sql», linhas 138-143). Os verificadores também só verificam nomes (verificar_fase6.py:39, verificar_fase7.py:41, verificar_fase9.py:249).
- **Impacto:** Se um ficheiro database/dw/*.sql for corrigido depois de aplicado (por exemplo, antes da v0.9), «criar_dw --atualizar» responde «nada a aplicar» e o DW fica com a versão antiga, sem aviso.
- **Correção:** Em atualizar(), comparar o SHA-256 guardado com o atual para os ficheiros já aplicados e avisar ou recusar quando divergem (com uma opção explícita para aceitar).
- **Verificação:** Confirmado. criar_dw.py:61-63 grava o SHA-256, e atualizar() (linhas 138-143) só compara nomes. Não há nenhuma comparação de sha256 no código. Uma correção a um ficheiro já aplicado passa sem aviso («nada a aplicar»).

#### ETL-10

**O cabeçalho do Compose manda fazer «up -d» de tudo, contra as suas próprias notas e o README**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docker/docker-compose.yml:4`
- **Evidência:** A linha 4 tem «docker compose --env-file .env -f docker/docker-compose.yml up -d» e não há nenhum «profiles:» no ficheiro, por isso arrancam os 4 serviços. A linha 8 diz «(corra-o antes do 1.º arranque do Metabase)» e a linha 11 diz que o MongoDB «arranca à parte, quando for preciso». O README.md:90 arranca só as duas bases (correto), mas o README.md:171 repete «up -d» para a 2.ª instância.
- **Impacto:** Quem seguir o cabeçalho arranca o Metabase antes de existir metabase_app (o contentor reinicia em ciclo) e o MongoDB sem precisar dele, o que pesa na memória.
- **Correção:** Na linha 4, pôr «up -d postgres_origem postgres_dw» e corrigir o README.md:171 da mesma forma, ou dar profiles aos serviços metabase e mongo_reviews.
- **Verificação:** Confirmado. docker-compose.yml:4 tem «up -d» sem serviços nem profiles, e as linhas 8 e 11-12 dizem que o Metabase e o MongoDB arrancam à parte. README.md:90 está certo; README.md:171 repete «up -d» sem serviços.

#### ETL-11

**As instruções de criar_dw não correspondem ao que o código faz numa instalação nova**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `README.md:103`
- **Evidência:** criar() aplica por omissão os 15 ficheiros (criar_dw.py:25-28 e 86), mas README.md:103 diz «esquemas raw/stg/dw/ml/ctl, controlo e dimensões»; README.md:107 manda «criar_dw --atualizar» logo a seguir; e README.md:132 diz «--atualizar # aplica 12_reviews.sql», que já foi aplicado no passo 5. O mesmo acontece em H_guia_instalacao.md:75 e 82. A docstring criar_dw.py:9 enumera as fases só até «11 na Fase 7».
- **Impacto:** O README induz em erro quem segue o guia: os passos «--atualizar» não fazem nada numa instalação nova.
- **Correção:** Descrever criar_dw como «cria a estrutura completa (01–15)» e marcar os «--atualizar» como necessários só em DW criados em fases anteriores. Atualizar a docstring.
- **Verificação:** Confirmado. criar() usa FICHEIROS_SQL (15 ficheiros) por omissão (criar_dw.py:86). README.md:103 e H_guia_instalacao.md:75 dizem «esquemas raw/stg/dw/ml/ctl, controlo e dimensões». README.md:132 diz «--atualizar # aplica 12_reviews.sql», o que não acontece numa instalação nova. A docstring criar_dw.py:9 só vai até «11 na Fase 7». O comentário de README.md:107 («aplica os ficheiros SQL novos a um DW existente») está certo, mas é redundante numa instalação nova. O efeito é inofensivo (responde «nada a aplicar»).

#### ETL-12

**O texto do catálogo de regras cita um indicador inexistente (Q01) e o ADR-0013 descreve mal a Q13**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `database/dw/02_ctl.sql:64`
- **Evidência:** 02_ctl.sql:64 tem «'Mantém unidades líquidas; unidades válidas = 0; indicador valor_negativo'», mas a coluna chama-se unidades_negativas (06_factos_internos.sql:285, transform_relatorio.py:31). O texto é reproduzido em C_regras_qualidade.md:11, e 06_factos_internos.sql:102-104 corrige Q02 mas não Q01. ADR-0013-qualidade-e-quarentena.md:5 diz «Q13, nota fora de [1, 5]», mas 12_reviews.sql:19 e transform_reviews.py:29 usam o conjunto {1, 2, 3, 4, 5} (uma nota 3,5 seria rejeitada).
- **Impacto:** Uma pequena incoerência no texto «exato do catálogo» publicado no Anexo C.
- **Correção:** Num ficheiro SQL novo, ou na próxima migração, fazer UPDATE ctl.regra_qualidade SET tratamento = '… indicador unidades_negativas' WHERE codigo='Q01'; corrigir o Anexo C e o ADR-0013 («nota fora de {1, …, 5}»).
- **Verificação:** Confirmado. 02_ctl.sql:64 tem «indicador valor_negativo», mas a coluna é unidades_negativas (06_factos_internos.sql:214, :285, :303; transform_relatorio.py:31). 06_factos_internos.sql:101-104 corrige só a Q02. O texto chega ao Anexo C:11. ADR-0013:5 diz «nota fora de [1, 5]», e 12_reviews.sql:19 diz «Nota fora de {1, 2, 3, 4, 5}» (transform_reviews.py:92 usa isin(NOTAS_VALIDAS)).

#### ETL-13

**Código morto e recursos não libertados em caminhos de erro**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/main_etl.py:171`
- **Evidência:** FONTES_POR_NOME (main_etl.py:171) não é usado em lado nenhum. controlo.ler_watermark (controlo.py:48-51) só é usado em tests/test_fase2_dw.py:378 (foi substituído por ler_estado_watermark). Em etapa_dimensoes (main_etl.py:79-82) e carregar_fonte (240-243), iniciar_execucao corre antes do try, por isso se falhar os engines origem/dw não são libertados. Em loader.copiar (loader.py:31), o cursor DBAPI nunca é fechado.
- **Impacto:** Nenhum efeito nos resultados; é ruído na leitura do código e uma fuga de ligações em casos-limite.
- **Correção:** Remover FONTES_POR_NOME e ler_watermark (ajustando o teste), mover iniciar_execucao para dentro do try ou do finally que faz dispose, e usar «with … cursor() as cur» em copiar.
- **Verificação:** Confirmado. FONTES_POR_NOME (main_etl.py:171) não tem nenhum uso em src, tests ou docs. controlo.ler_watermark só é usado em tests/test_fase2_dw.py:378. iniciar_execucao corre antes do try em main_etl.py:80 e :241; se falhar, os engines não são libertados (o processo termina logo a seguir, por isso o efeito é desprezável). O cursor de loader.py:31 não é fechado.

#### ETL-14

**O upsert das dimensões reescreve todas as linhas e infla linhas_carregadas**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/etl/loaders/loader.py:59`
- **Evidência:** carregar_dim_atributo (loader.py:43-44), carregar_dim_produto (59-65) e carregar_dim_data (81) fazem «ON CONFLICT … DO UPDATE» sem «WHERE … IS DISTINCT FROM», ao contrário de carregar_facto (203-209). etapa_dimensoes regista linhas_carregadas = n_atr + n_prod + n_loja + n_data + len(modelos) (main_etl.py:118), cerca de 8,6 mil linhas por execução mesmo sem alterações. O cap6:308 assume a reescrita de atualizado_em, mas não a contagem.
- **Impacto:** Em ctl.execucao e na vista de qualidade das cargas, cada execução de dimensões aparece com milhares de linhas «carregadas» mesmo sem mudanças; deixa tuplos mortos em cada micro-lote.
- **Correção:** Acrescentar «WHERE (colunas) IS DISTINCT FROM (EXCLUDED.colunas)» aos upserts de dim_atributo, dim_produto e dim_data, e atualizar cap6:306 e :308 (atualizado_em deixa de mudar numa reexecução sem alterações). Em alternativa, manter o código e registar em linhas_carregadas só as linhas novas.
- **Verificação:** Confirmado. loader.py:43-44, 59-65 e 81 fazem DO UPDATE sem condição, e carregar_facto (linhas 203-209) tem «IS DISTINCT FROM». linhas_carregadas soma n_atr + n_prod + n_loja + n_data + len(modelos) (main_etl.py:118). Na reexecução, dim_loja dá 0 (DO NOTHING), mas dim_data (≈2 922) e dim_produto (≈5 577) contam sempre. O comportamento está documentado em cap6:306/308 (atualizado_em muda). Se se aplicar a correção, esse texto tem de mudar também.

### ML — Análise, previsão, deteção precoce e micro-lotes

#### ML-01

**Micro-lotes: a guarda contra apagar bases só recusa o DW e a origem, e `--base metabase_app --recriar` apaga a base do Metabase**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/main_microlotes.py:52`
- **Evidência:** src/main_microlotes.py:52 `if nome in (cfg.dw.nome, cfg.origem.nome):`; :186 `DROP DATABASE "{cfg.dw.nome}" WITH (FORCE)`; :291 `--base` aceita qualquer nome. A base de metadados do Metabase está no mesmo servidor: docker/docker-compose.yml:7-8 e :74 (`MB_DB_DBNAME: ${METABASE_APP_DB:-metabase_app}`, host postgres_dw). tests/test_fase10_microlotes.py:74 só testa os nomes principais. A documentação promete outra coisa: docstring :19 («apaga SÓ a base de demonstração») e docs/fase10_microlotes.md:20.
- **Impacto:** Basta enganar-se no nome (ex.: `--preparar --inicio 2019-10-07 --recriar --base metabase_app`, ou `--base postgres`) para apagar com FORCE os dashboards, as coleções e as contas por perfil do Metabase. Só se recupera reprovisionando tudo.
- **Correção:** Em config_demo, aceitar só nomes que comecem por «visuelle_dw_demo» ou «visuelle_dw_teste» e recusar sempre metabase_app (ou o valor de METABASE_APP_DB), postgres, template0 e template1. Acrescentar o caso ao teste test_so_corre_numa_base_de_demonstracao.
- **Verificação:** Verifiquei main_microlotes.py:52 («if nome in (cfg.dw.nome, cfg.origem.nome):»), :186 (DROP DATABASE ... WITH (FORCE)) e :291 (--base sem restrições). docker-compose.yml:7 e :72-74 põem a base metabase_app no servidor postgres_dw. O motor de administração liga-se com o DW_USER, que é o POSTGRES_USER e por isso superutilizador; o DROP passaria. O teste test_fase10_microlotes.py:72-74 só cobre os dois nomes principais. A guarda está mesmo incompleta, mas baixo a severidade: para chegar ao erro é preciso juntar --preparar, --recriar e um --base errado, e os dashboards recuperam-se reprovisionando pela API (src/metabase/). A correção proposta está certa.

#### ML-02

**Google Trends normalizado pelo máximo de toda a janela de recolha: a escala das variáveis de GT depende do futuro (M1, M3, A_GT, A_MOMENTUM_GT)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `src/analise/variaveis.py:111`
- **Evidência:** vis2_gtrends_data.csv (fora do repositório, lido só para esta verificação) tem 220 semanas, de 2015-10-05 a 2019-12-16. 80 dos 96 termos atingem exatamente 100. Em 24 desses termos o 100 surge depois de 2019-01-07, e o máximo até 2018 vale entre 41% e 99% do máximo global (mediana 92%; ex.: paillettes 0,41, plush 0,72, lurex 0,73). O ETL copia o valor sem o reescalar (src/etl/transforms/transform_gtrends.py:39). Usado em src/analise/variaveis.py:111-121 (gt_*_nivel/homologo) e src/analise/indicadores.py:118-123 (interesse_homologo_gt, sinal g1 da previsão). Os testes de perturbação alteram valores futuros sem renormalizar a série (tests/test_fase5_analise.py:104, :170, :189). Os documentos afirmam ausência de fuga: docs/relatorio/cap7_visualizacao_analise.md:248 «não foi encontrada fuga de informação nos dados nem nos modelos»; ADR-0009:7 lista as «normalizações globais» como fuga a evitar; cap9_analise_critica.md:54 enumera as limitações do GT sem esta.
- **Impacto:** Antes do pico de cada série, as variáveis do GT usam uma escala fixada por valores posteriores à origem (normalização global feita pelo fornecedor). A conclusão central mantém-se, porque esta fuga favoreceria o GT e mesmo assim ele não ajuda. Mas a afirmação «sem fuga» fica incompleta, e é uma pergunta provável num júri de IA.
- **Correção:** Proposta certa. No mínimo, acrescentar a fuga de escala do GT ao ADR-0009 (secções Consequências/Dívida e Como explicar), ao cap. 7 §7.4 (corrigir a frase da linha 248) e à Tabela 9.1 (linha 54), com os números acima e o sentido do efeito. O reescalamento pelo máximo acumulado fica para decisão do grupo.
- **Verificação:** Reproduzi os números com um script de rascunho sobre TP/visuelle2/vis2_gtrends_data.csv: 220 semanas, de 2015-10-05 a 2019-12-16; 80 dos 96 termos chegam a 100; em 24 desses o 100 cai depois de 2019-01-07. A razão entre o máximo até 2018 e o máximo global tem mediana 0,92 (paillettes 0,41, plush 0,72, lurex 0,73). variaveis.py:111-121 e indicadores.py:118-123 usam o índice sem o reescalar. As variáveis (m4 − m52, m4 − m4[−52]) são lineares na escala, por isso o fator de cada termo depende do futuro. A documentação sabe que cada série está normalizada ao seu máximo (ADR-0004:39, fase4_google_trends.md:14), mas nunca o trata como fuga de escala. ADR-0009:7 e :34 dizem que as escalas são calculadas só com o treino, cap7:248 afirma que não foi encontrada fuga, e cap9:54 não refere o problema. O sentido do efeito (favorece o GT) está certo e não muda a conclusão.

#### ML-03

**A análise nunca lê `fora_periodo`: a exclusão de março de 2020 depende só de a referência não passar de 2020-02-24, e nada impõe esse limite**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** horas.
- **Local:** `src/main_microlotes.py:38`
- **Evidência:** Não há nenhuma ocorrência de fora_periodo em src/analise/. extracao.py:46 e painel.py:44 e :103 filtram só `NOT cliente_anomalo AND data_hora < :ref`. main_analise.py:48 e main_etl.py:62 têm 2020-02-24 apenas como valor por omissão, sem máximo. main_microlotes.py:38 diz «REFERENCIA_MAXIMA = date(2020, 2, 24) # ... (como em main_etl e main_analise)», mas esse limite não existe nesses módulos. Os documentos prometem a exclusão: 06_factos_internos.sql:251 «excluir dos modelos», 02_ctl.sql:73 «excluído dos modelos», docs/fase3_factos.md:234 «são excluídos dos modelos». previsao.py:176 rotula todas as origens depois de 2019-12-16 como «2019-12-23_a_2020-02». O teste de março (fase5_analise.md:105) só funciona porque esses talões entram nos indicadores.
- **Impacto:** Se a referência do DW avançar (o ETL aceita-o, fase3_factos.md:234) e a análise correr à mesma data, as semanas de COVID entram em fact_tendencia_atributo (dashboard 1), nas previsões e no período rotulado «2019-12-23_a_2020-02», contra a regra Q06 publicada. O comentário dos micro-lotes induz em erro quem o lê.
- **Correção:** Corrigir o comentário de main_microlotes.py:38 (o limite é só da demonstração) e precisar fase3_factos.md:234 e o texto de Q06: «excluído dos modelos enquanto a referência da análise não passar de 2020-02-24 (o DW principal fica nessa data)». A recusa em main_analise é opcional e fica para depois da v0.9.
- **Verificação:** Confirmei: não há nenhuma ocorrência de fora_periodo em src/analise; main_analise só verifica se as fontes estão carregadas e se a referência não recua (:62-76), sem máximo; o comentário de main_microlotes.py:38 «como em main_etl e main_analise» é falso; fase3_factos.md:234 e 02_ctl.sql:73 dizem «excluídos dos modelos». O revisor exagera o efeito. No nível produto, o alvo já é cortado em FIM_ANALISE (variaveis.py:25, :104) e os últimos lançamentos são de dez/2019, por isso a deteção não usaria março. Só a previsão por atributo e os indicadores seriam afetados. Além disso, o DW principal fica a 2020-02-24 por decisão documentada (fase5_analise.md:382, I58), e março só entra na base temporária do teste completo. É uma promessa da documentação que o código não impõe, não um erro nos resultados publicados.

#### ML-04

**Falta uma referência simples em unidades com os talões D1–14, e o ADR-0010 cita uma regressão linear que não existe**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `docs/decisoes/ADR-0010-detecao-precoce-por-produto.md:64`
- **Evidência:** No nível produto há só duas referências: P_INGENUO_CAT, a média da categoria (deteccao_precoce.py:92; WAPE 0,602), e a regra sem modelo da D-03, que só mede a ordenação (avaliacao_alertas.py:8-13). ADR-0010:64 diz «a regressão linear foi a referência implícita pelo M0», mas o P_M0 é um HistGradientBoosting (catalogo_modelos.py:17-18; deteccao_precoce.py:87), e não há regressão linear nem no código nem no teste2a. Aproximação com os CSV brutos (script de rascunho; 1 808 produtos com reposições, não o DW): log1p(alvo) ~ a + b·log1p(talões D1–14), ajustada só no treino de cada corte, dá WAPE médio ≈ 0,44 (por corte: 0,51 / 0,48 / 0,43 / 0,34). O M2 tem 0,412, o M1 0,466 e o M0 0,482. A precisão no top-10% desta ordenação é 0,436, perto dos 0,447 da regra em k = 0 no DW. O ingénuo prevê um valor constante por categoria, por isso `yh >= np.quantile(yh, q)` (deteccao_precoce.py:59) marca mais de 10% dos produtos, e o seu prec_top10 (0,182) não é comparável com o dos outros modelos.
- **Impacto:** Face ao M0, o ganho de WAPE do M2 parece de 15%. Face a uma referência com a mesma informação, fica em cerca de 7%, e o M0 e o M1 ficam provavelmente abaixo dessa referência simples. A resposta escrita no ADR para a pergunta do júri não corresponde ao código.
- **Correção:** Corrigir ADR-0010:64: o M0 é a referência sem talões, a referência com os talões é a regra D-03 em k = 0 (0,447), e não houve regressão linear. Indicar no cap. 7 que o prec_top10 do ingénuo tem empates estruturais. Uma referência log-linear em WAPE só entra se o grupo a aprovar (needs_user).
- **Verificação:** Confirmei que ADR-0010:64 diz «a regressão linear foi a referência implícita pelo M0», que o P_M0 é um HistGradientBoostingRegressor (deteccao_precoce.py:87, catalogo_modelos.py:17-18) e que não há regressão linear em nenhum ponto do repositório. Isto é um erro real na resposta preparada para o júri. Também se confirma, pela lógica do código, que o ingénuo tem empates: te_categoria é constante dentro de cada categoria, por isso em precisao_top (:59) «yh >= quantile» marca mais de 10% dos produtos. Não confirmei o resto. O WAPE ≈ 0,44 da referência log-linear vem de uma aproximação feita sobre os CSV brutos e não é reproduzível a partir do repositório. Também não é verdade que falte uma referência com a mesma informação: a regra D-03 em k = 0 ordena pelos talões D1–14 (0,447 contra 0,530 do M2; ADR-0010:38 e :63), e responde à pergunta para a ordenação e os alertas. Falta apenas no WAPE.

#### ML-05

**As notas da apresentação contradizem-se sobre o sMAPE e o RMSE e descrevem mal a referência da deteção**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/apresentacao/notas.md:242`
- **Evidência:** notas.md:242 inclui nas limitações «sMAPE e RMSE em falta (D-09, aprovada)». As linhas :234 e :237-240 das mesmas notas já apresentam os resultados destas métricas, e perguntas-dificeis.md:115 diz «Já estão calculados». notas.md:224 indica como referência a «regra simples sobre as vendas da 1.ª semana (fica como referência)», mas a referência da D-03 ordena pelos talões D1–14 mais k dias de espera (fase5_analise.md:227; avaliacao_alertas.py:8-11).
- **Impacto:** Nos ensaios e na defesa (7 a 18/12), um membro do grupo pode afirmar que faltam métricas que existem, ou explicar mal a referência dos 17 dias de antecedência.
- **Correção:** Substituir «sMAPE e RMSE em falta» por «sMAPE e RMSE sem IC». Trocar «vendas da 1.ª semana» por «talões D1–14 mais k dias de espera (D-03)».
- **Verificação:** notas.md:242 diz «sMAPE e RMSE em falta (D-09, aprovada)», mas as linhas :234 e :237-240 das mesmas notas já dão os valores. notas.md:224 diz «regra simples sobre as vendas da 1.ª semana», mas a regra D-03 usa os talões D1–14 mais k dias (avaliacao_alertas.py:7-11; fase5_analise.md:227). A contradição é real. Baixei a severidade para baixo porque são notas internas de preparação, não um entregável, e corrigem-se em minutos.

#### ML-06

**Referências a linhas de código desatualizadas nas notas da apresentação e no ADR-0009**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/apresentacao/notas.md:228`
- **Evidência:** notas.md:228 cita deteccao_precoce.py `:43` (precisao_top, hoje na 58), `:62` (previsoes_por_corte, hoje na 77), `:90` (avaliar, hoje na 105) e main_analise.py `:47`/`:141` (hoje 51/151). notas.md:245 cita previsao.py `:92`/`:121`/`:152` (hoje 98/128/159) e avaliacao.py `:22`/`:25`/`:42` (hoje 26/29/46). notas.md:214 cita avaliacao.py:45, que é uma linha em branco. notas.md:132 cita main_analise.py:102-104 (`finally: dw.dispose()`; o `_upsert` está em 106-110). notas.md:160 cita variaveis.py:47 (definição de _gt_por_semana; a regra das semanas terminadas está na 113). ADR-0009:48 cita deteccao_precoce.py:48-55,80, que hoje são o sMAPE e o RMSE (a _codificar está em 63-69 e o limiar na 95; mudou com o commit 2a6eb9f, da D-09), e previsao.py:85-88 (a padronização está em 91-94).
- **Impacto:** Quem prepara a defesa pelas listas «ler:» abre linhas vazias ou de outra função, e a evidência do ADR das regras anti-fuga aponta para o código errado.
- **Correção:** Atualizar os números de linha (ver as linhas atuais indicadas acima) ou, melhor, citar os nomes das funções (`_codificar`, `previsoes_por_corte`, `tabela_origens`), que não mudam a cada alteração.
- **Verificação:** Verifiquei todos os casos. deteccao_precoce.py: precisao_top:58, previsoes_por_corte:77, avaliar:105. main_analise.py: HORIZONTE_PRODUTO:51, _deteccao:151, :102-104 = finally/dispose, _upsert:106. previsao.py: _regressoes:98, ets_por_origem:128, prever:159. avaliacao.py: REPLICAS:26, escala_mase:29, metricas:46, e a linha 45 está em branco. Em variaveis.py:47 está _gt_por_semana; a regra das semanas terminadas está na 113. ADR-0009:48: em deteccao_precoce.py, 48-55 é o código do sMAPE e do RMSE; em previsao.py, a padronização está em 91-94. Acrescento que notas.md:228 «:28-36» também está desviado (hoje 29-37).

#### ML-07

**A janela-alvo do produto aparece umas vezes como D+14 a D+83 e outras como D+14 a D+84**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/analise/catalogo_modelos.py:12`
- **Evidência:** «D+84» em: catalogo_modelos.py:4 e :12 (ALVO_PRODUTO, gravado em dim_modelo.alvo); 08_factos_analiticos.sql:82; glossario.md:28 («dias 14 a 84»); Anexo A, A_dicionario_dados.md:197, :257 e :269 (gerados destes comentários). «D+83» em: 09_ml.sql:56, main_analise.py:51, ADR-0010:15 («dias 14–83»), fase5_analise.md:122 e queries/02_deteccao_precoce.sql:4. O código usa o intervalo [origem, origem + 70) (variaveis.py:24, :77, :98), com data_fim_alvo = origem + 69 (09_ml.sql:51). A mesma docstring (catalogo_modelos.py:4-7) lista as métricas sem o sMAPE e o RMSE da D-09.
- **Impacto:** «D+14 a D+84» lê-se como 71 dias. O dicionário de dados, o glossário e dim_modelo.alvo (visível no DW) contradizem o ADR-0010, o cap. 7 e o dashboard 2.
- **Correção:** Proposta certa. Regenerar também o Anexo completo do repositório e os ficheiros consolidados de montagem do relatório. O comentário de horizonte_semanas («10 (produto, D+14 a D+84)») também tem de passar a D+83.
- **Verificação:** Há «D+84» em catalogo_modelos.py:4 e :12, 08_factos_analiticos.sql:82, glossario.md:28 e no Anexo A (A_dicionario_dados.md:197, :257, :269). As mesmas linhas aparecem replicadas em docs/relatorio/anexos/repositorio/A_dicionario_completo.md:399/459/471 e em relatorio_consolidado.md e relatorio_consolidado_docx.md. Há «D+83» em 09_ml.sql:56, 10_vistas.sql:6, 14_metricas_smape_rmse.sql:4/28/29, main_analise.py:51, ADR-0010:15/62, fase5_analise.md:122, cap7:93 e queries/02, 03 e 04. O código usa [origem, origem + 70) (variaveis.py:24, :77, :104). A docstring de catalogo_modelos.py:4-7 também omite o sMAPE e o RMSE.

#### ML-08

**O glossário define mal o par ativo e a origem móvel**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/glossario.md:26`
- **Evidência:** glossario.md:26 diz «Um par produto × loja nas 12 semanas que se seguem ao lançamento (1.ª reposição + 7 dias)». Mas o painel usa a 1.ª reposição de cada par produto × loja (painel.py:30-34, `GROUP BY f.produto_key, f.loja_key`; fase5_analise.md:70, «a sua 1.ª reposição»). Nos CSV brutos (aproximação), 29,6% dos 379 562 pares têm a 1.ª reposição depois da do produto (atraso mediano de 7 dias). glossario.md:29 descreve a origem móvel como «prevê 1, 4 e 8 semanas à frente», o que só vale no nível atributo: no produto são cortes trimestrais com a janela D+14 a D+83 (deteccao_precoce.py:13-16).
- **Impacto:** Quem defender o denominador das intensidades a partir do glossário dá uma definição diferente da implementada, que falha em cerca de 3 em cada 10 pares.
- **Correção:** Escrever «Par ativo: um par produto × loja nas 12 semanas a partir da segunda-feira seguinte à 1.ª reposição desse par (+7 dias)». Separar a origem móvel dos dois níveis: no produto, cortes trimestrais com treino só com alvos terminados; no atributo, origens semanais com h = 1, 4 e 8.
- **Verificação:** glossario.md:26 liga o par ativo ao «lançamento (1.ª reposição + 7 dias)», que é uma noção do produto (variaveis.py:37-44). painel.py:30-34 usa a 1.ª reposição de cada par (GROUP BY produto_key, loja_key), e ADR-0008 e cap9:61 descrevem o par corretamente. Reproduzi com restocks.csv: 379 562 pares, 29,6% com a 1.ª reposição depois da do produto, atraso mediano de 7 dias. glossario.md:29 define a origem móvel só com h = 1, 4 e 8, o que só vale no nível atributo.

#### ML-09

**A etapa `deteccao` falha com KeyError quando ainda não há produtos de teste (referência anterior a cerca de 2019-01-21)**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/main_analise.py:194`
- **Evidência:** Quando nenhum corte tem previsões, deteccao_precoce.py:124 devolve `pd.DataFrame()` sem colunas. main_analise.py:194 passa-o a curva_espera_por_corte, que faz `prev[prev["valor_real"].notna()]` (avaliacao_alertas.py:63); resumo_antecedencia faz o mesmo (:86). Reproduzido num script de rascunho: KeyError 'valor_real'. Só os micro-lotes evitam o caso, com INICIO_MINIMO (main_microlotes.py:37); main_analise não tem nenhuma guarda.
- **Impacto:** `python -m src.main_analise --etapa deteccao` com uma referência anterior aos primeiros produtos de 2019 termina com traceback em vez de AnaliseRecusada. Não há dados corrompidos, porque a transação faz rollback.
- **Correção:** Em _deteccao, saltar a avaliação D-03 quando `prev.empty` (ou pôr avaliar a devolver as colunas esperadas), e acrescentar um teste unitário com previsões vazias.
- **Verificação:** Reproduzi com um script de rascunho: curva_espera_por_corte(var, pd.DataFrame(), comp) dá «KeyError 'valor_real'». O caminho é alcançável: avaliar (:124) devolve um pd.DataFrame() vazio quando nenhum corte tem teste, e _deteccao (:194) chama a curva sem guarda; _verificar não impede referências antigas. A transação faz rollback, por isso não há dados corrompidos.

#### ML-10

**A codificação dos atributos pela média não usa validação cruzada no treino: cada produto vê o seu próprio alvo**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `src/analise/deteccao_precoce.py:63`
- **Evidência:** deteccao_precoce.py:63-69 (`_codificar`) calcula `media = y.groupby(treino[f"{papel}_key"]).mean()` e aplica-a também às linhas do próprio treino (`for df in [treino] + outros`). O HistGradientBoosting é treinado sobre esses te_* (:88), e o limiar P90 sai das previsões dentro da amostra (:89, :95; dívida H-02, ADR-0010:31).
- **Impacto:** Não há fuga para o teste. Mas, no treino, os te_* contêm o alvo de cada linha, o que os sobrevaloriza (sobretudo em cores e tecidos com poucos produtos) e torna mais otimistas as previsões dentro da amostra de onde sai o limiar dos alertas. O efeito não foi medido.
- **Correção:** No relatório, declarar esta dívida no ADR-0010 e no cap. 9, ao lado da H-02. Se o grupo reabrir o código: codificar fora da dobra (K-fold no treino) ou com suavização para a média global, tirar o limiar P90 de previsões fora da dobra, e reexecutar a deteção.
- **Verificação:** _codificar (deteccao_precoce.py:63-69) aplica a média do treino às linhas do próprio treino («for df in [treino] + outros»), e o limiar sai de predict(treino) (:89, :95). Não há fuga para o teste, como o revisor diz. A documentação só afirma que a codificação «usa só o treino» (fase5_analise.md:146, cap7:111) e não refere o viés dentro da amostra, que reforça a dívida H-02 do limiar. O efeito não foi medido.

#### ML-11

**RM9 continua por implementar: os modelos são retreinados em cada execução e nenhum artefacto é guardado**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria; depende de uma decisão do utilizador)
- **Local:** `src/main_analise.py:51`
- **Evidência:** Não há joblib, pickle nem dump em src/. docs/relatorio/cap4_requisitos.md:178 marca o RM9 como «não implementado (proposta para produção)», e docs/ideias.md:143 usa a ausência de artefactos como argumento de privacidade. A previsão do M2 só fica em dw.fact_previsao (main_analise.py:179-190).
- **Impacto:** Não é possível auditar o modelo exato que gerou um alerta. A reprodução depende de retreinar com random_state=0. Está declarado, mas é uma lacuna visível no plano de requisitos.
- **Correção:** Manter como «não implementado» no cap. 4 e na análise crítica, ou, se o grupo aceitar a oferta antes da v0.9, gravar o P_M2 de cada corte em modelos/ com joblib e um hash, sem dados de clientes. Nesse caso, rever a frase de docs/ideias.md:143.
- **Verificação:** Não há joblib, pickle nem dump em src/. cap4_requisitos.md:178 diz «não implementado (proposta para produção)», com prioridade Could, e ideias.md:143 usa a ausência de artefactos como argumento. A lacuna está declarada. É um problema conhecido (known).

#### ML-12

**O documento da Fase 10 diz que o esquema tem 13 ficheiros; hoje são 15**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/fase10_microlotes.md:23`
- **Evidência:** fase10_microlotes.md:23: «aplica o esquema completo (os 13 ficheiros de `database/dw/`)». src/bootstrap/criar_dw.py:25-28 aplica 15 (até 15_vista_loja_semana.sql). O documento é do commit f1d8240 (13:34 de 2026-11-10), anterior aos ficheiros 14 (D-09) e 15 (D-12), e as medições do §4 também são anteriores a essas alterações.
- **Impacto:** É um pormenor desatualizado num documento atual da Fase 10.
- **Correção:** Escrever «os 15 ficheiros» (ou «todos os ficheiros de FICHEIROS_SQL») e indicar que as medições são anteriores à D-09 e à D-12.
- **Verificação:** fase10_microlotes.md:23 diz «os 13 ficheiros», mas criar_dw.py:25-28 aplica 15. Do mesmo género: a docstring de criar_dw.py:9 só lista os ficheiros até à Fase 7 (11).

#### ML-13

**A Fase 5 dá 334 alertas do M2 num parágrafo e 333 na tabela seguinte, sem explicar a diferença**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/fase5_analise.md:213`
- **Evidência:** fase5_analise.md:213: «No M2, 334 produtos têm alerta», seguido de «37,5% deles». A tabela da linha :232 indica 333 alertas. O cap. 7 já explica a diferença (cap7_visualizacao_analise.md:317, «334 alertas (333 com valor real)»), porque um produto com alerta tem o alvo por conhecer.
- **Impacto:** O leitor da Fase 5 encontra dois números diferentes e não sabe a que conjunto se aplicam os 37,5% (125/333).
- **Correção:** Escrever «334 alertas, 333 com valor real; 37,5% destes 333», como no cap. 7.
- **Verificação:** fase5_analise.md:213 diz «334 produtos têm alerta» e :215 «37,5% deles», mas a tabela da linha 232 diz 333. O cap. 7 explica a diferença; a Fase 5 não.

#### ML-14

**A regra «Percentil ≥ 90 = alerta» do dashboard 2 não é exata**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `database/queries/02_deteccao_precoce.sql:103`
- **Evidência:** 02_deteccao_precoce.sql:103 diz que «Percentil (%)» é a posição da previsão face às do treino, com «≥ 90 = alerta». No código, o percentil é a fração de previsões do treino ≤ valor (deteccao_precoce.py:72-74), e o alerta compara com np.quantile interpolado (:95, :101). Num caso de rascunho com 10 previsões de treino (1..10), as previsões 9,05, 9,1 e 9,5 têm todas o percentil 0,9, mas só as duas últimas têm alerta.
- **Impacto:** Junto ao limiar, um produto pode mostrar percentil 90,0 sem alerta, ou ter alerta com percentil 89,99, que aparece arredondado para 90,0. O efeito é cosmético.
- **Correção:** Escrever na descrição «aproximadamente ≥ 90; o alerta usa o percentil 90 interpolado das previsões do treino», ou calcular o percentil com a mesma interpolação do limiar.
- **Verificação:** _percentil é searchsorted(side='right')/n (:72-74) e o limiar é np.quantile com interpolação linear (:95). Com o treino 1..10, o limiar é 9,1 e 9,05 tem percentil 0,9 sem alerta. Como a posição do quantil é (n−1)·0,9, também pode haver alerta com percentil ligeiramente abaixo de 0,9 (ex.: n = 1005, mínimo 904/1005 = 0,8995). O efeito é cosmético.

### MB — Metabase, reviews e MongoDB

#### MB-01

**Resumo e Abstract desatualizados: «seis dashboards», «o Metabase não foi recriado» e nenhuma menção ao MongoDB**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/01_resumos.md:10`
- **Evidência:** 01_resumos.md:10 «seis dashboards no Metabase, com acesso só de leitura.»; :18 «O Metabase não foi recriado num ambiente isolado.»; :33 «six read-only Metabase dashboards»; :41 «The Metabase instance was not recreated in an isolated environment.»; :8 só «o Google Trends como fonte externa» (nada sobre as reviews, o MongoDB nem os micro-lotes). Contradiz cap10_conclusao.md:13 «sete dashboards no Metabase»; cap8_construcao_validacao.md:230 «numa stack Docker Compose isolada ... incluindo o Metabase» e :250 «todo o sistema, incluindo a interface, foi recriado»; cap4_requisitos.md:170 (RM1 implementado). montar.py:29 lê este ficheiro; último commit dele: 2641f0f (01/11/2026).
- **Impacto:** O primeiro texto que o júri lê contradiz os cap. 4, 8 e 10 e subavalia o sistema: omite a fonte semiestruturada, o acesso por perfil e a velocidade emulada, e afirma uma limitação (Metabase não reproduzido) que o cap. 8 dá como resolvida.
- **Correção:** Corrigir como proposto e, além disso, cap9_analise_critica.md:169: trocar «o Metabase não foi recriado num ambiente isolado» por «sistema completo, Metabase incluído, recriado num clone limpo numa stack isolada (cap. 8)».
- **Verificação:** 01_resumos.md:10 «seis dashboards no Metabase», :18 «O Metabase não foi recriado num ambiente isolado.», :33 e :41 no Abstract. A citação é exata. montar.py:29 lê o ficheiro e o último commit dele é 2641f0f (2026-11-01). Contradiz cap10:13 («sete dashboards») e cap8:230/250. Há mais um local com a mesma frase desatualizada: cap9_analise_critica.md:169, última coluna, «o Metabase não foi recriado num ambiente isolado».

#### MB-02

**A Fase 9 (reviews em MongoDB) falta nos cap. 7 a 10 e nos anexos A, C, H e I, e o cap. 8 diz que as bases não relacionais foram excluídas**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** dia.
- **Local:** `docs/relatorio/cap8_construcao_validacao.md:68`
- **Evidência:** cap8:68 «Foram excluídos de propósito (D3): bases não relacionais»; cap8:33 «dois PostgreSQL 16 (origem e DW) e o Metabase»; cap8:35 «11 ficheiros SQL numerados (`01_esquemas` a `11_vistas_bi`)»; cap8:41 «`verificar_fase4` a `verificar_fase7`»; a Tabela 8.2 (cap8:56-66) não tem MongoDB nem pymongo. «Q01–Q10» em cap4:156, cap5:141, cap6:32 e cap8:80, e Anexo C:7 «Catálogo Q01–Q10, tal como está na base», mas 12_reviews.sql:14-20 insere Q11–Q13. Anexo H:5 «os serviços são ... (`postgres_origem`, `postgres_dw`, `metabase`)», e o H.3 não tem configurar_mongo, importar_reviews nem a etapa reviews (o README:128-136 tem-nos). Anexo I:3 «verificado a 31/10/2026 na versão final», sem nenhuma referência a 12–15_*.sql, 07_lojas.sql, src/reviews, importar_reviews ou verificar_fase9. O Anexo A não refere fact_opiniao_atributo nem vw_loja_semana. Os cap. 7, 9 e 10 não referem MongoDB nem reviews (só cap9:169, sobre a NextByte), embora fase9_reviews.md:356-358 os indique como destino (resultado negativo no cap. 7; análise crítica no cap. 9).
- **Impacto:** O requisito das fontes heterogéneas (semiestruturadas) e o entregável 5 ficam sem suporte no texto que se entrega. O cap. 8 afirma o contrário do ADR-0019, e o guia de instalação do relatório não carrega o MongoDB, o que deixa a reprodução incompleta.
- **Correção:** Como proposto. Acrescentar também Q11–Q13 a 02_siglas.md:29 e a A_dicionario_dados.md:412 («código da regra (Q01–Q10)»).
- **Verificação:** cap8:68 «Foram excluídos de propósito (D3): bases não relacionais», cap8:33, :35 e :41 estão como citado, e não há nenhum «MongoDB» no cap8. 12_reviews.sql:14-20 insere Q11–Q13, mas o Anexo C:7 e cap4:156, cap5:141, cap6:32 e cap8:80 dizem Q01–Q10. Os cap. 7, 9 e 10 não referem MongoDB nem reviews (cap9:169 só fala da NextByte). Ressalva: o Anexo H não é totalmente omisso, porque refere o pymongo (:10) e MONGO_PORT (:24). Falta-lhe, de facto, o serviço mongo_reviews em :5 e os passos configurar_mongo/importar_reviews. A parte dos cap. 3, 5 e 6 sobrepõe-se ao ponto já conhecido; a dos cap. 7–10 e dos anexos A, C, H e I é nova.

#### MB-03

**Confirmado: os cap. 3 e 5 negam o MongoDB e os semiestruturados (a frase do cap. 3 está na l. 161, não na 159)**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap3_planeamento.md:161`
- **Evidência:** cap3_planeamento.md:161 «Ficaram de fora, por não haver necessidade concreta: MongoDB, Spark, Kafka»; cap5_sistemas_de_dados.md:59 «Não existem fontes semiestruturadas nem não estruturadas.»; rastreabilidade.md:28 cita «o cap. 3 (l. 159)».
- **Impacto:** Contradição direta com o ADR-0019 e com o sistema implementado, num ponto que o júri pergunta quase de certeza.
- **Correção:** Como já previsto: reescrever as duas frases com o MongoDB e as reviews (ADR-0019) e corrigir a referência de linha em rastreabilidade.md.
- **Verificação:** cap3_planeamento.md:161 «Ficaram de fora, por não haver necessidade concreta: MongoDB, Spark, Kafka…» e cap5:59 «Não existem fontes semiestruturadas nem não estruturadas.». rastreabilidade.md:28 e :42 citam «cap. 3, l. 159», quando a frase está na l. 161. Já é conhecido (known=true).

#### MB-04

**Contagens do Metabase desatualizadas no relatório: 14 objetos, 43 cartões, 6 ficheiros SQL, 12/12 e 7 vistas**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:365`
- **Evidência:** «14 objetos»: cap2_viabilidade.md:151, cap4_requisitos.md:161, cap5_sistemas_de_dados.md:149, cap7:365 («4 dimensões, 3 factos analíticos, `vw_avaliacao_modelo` e 6 vistas próprias»), cap8:78, anexos/H_guia_instalacao.md:136. «43 cartões/consultas»: cap3_planeamento.md:152, cap4:147, cap7:436, cap8:36 («6 ficheiros SQL ... 43 consultas»), anexos/I_inventario_scripts.md:27; I:67 «especificação dos 6 dashboards» com 223 linhas e I:68 com 315 (hoje 291 e 481). cap7:372 diz «As 47 consultas» e cap7:436 «Os 43 cartões»; cap7:437 «`verificar_fase7` passou 12/12» (hoje tem 13 verificações); cap7:366 põe «lojas» em «Sem acesso»; cap8:78 «7 vistas no DW» (há 9 CREATE VIEW em 10, 11, 12 e 15). No código: src/metabase/__init__.py:29-35 tem 15 objetos (inclui vw_loja_semana), e tests/test_fase7_metabase.py:47 exige 47.
- **Impacto:** Números diferentes do código e o cap. 7 contradiz-se a si próprio (47 contra 43). Um elemento do júri que abra __init__.py ou o dashboard 7 vê a discrepância.
- **Correção:** Atualizar as afirmações de estado atual (cap2:151, cap4:147/161, cap5:149, cap7:365-366/372/436-437, cap8:36/78, I:27/67): 15 objetos, 47 cartões, 7 ficheiros de consultas, 9 vistas. Nas afirmações datadas (cap8:235/246, cap7:416), manter o valor e a data e acrescentar «depois da D-12 (10/11/2026): verificar_fase7 13/13, 47 cartões (ADR-0020)».
- **Verificação:** Confirmado: cap7:365 «14 objetos…6 vistas próprias», cap7:366 «lojas» em «Sem acesso», cap7:372 «As 47 consultas» contra cap7:436 «Os 43 cartões», cap8:36 «6 ficheiros SQL…43 consultas», cap8:78 «7 vistas», cap2:151, cap4:147 e cap4:161 (RC6, 14 objetos), cap5:149, I:27 e I:67. Há 9 vistas distintas no DW (10, 11×6, 12 e 15), __init__.py:29-35 tem 15 objetos e test_fase7_metabase.py:47 exige 47. Ressalvas: cap8:235/246 (12/12, 43 cartões) e cap7:416 (43 cartões nas figuras dos seis primeiros dashboards) descrevem factos datados anteriores à D-12 e estão certos para essa data. Não se devem trocar por 13/13, mas sim completar com o resultado de 10/11 (ADR-0020:55 «verificar_fase7 13/13», que existe).

#### MB-05

**O texto do dashboard 6 diz «regras Q01–Q10», mas o dashboard mostra o Q11 e as cargas das reviews**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/metabase/dashboards.py:120`
- **Evidência:** dashboards.py:120 «Problemas detetados pelo ETL (regras Q01–Q10).»; 11_vistas_bi.sql:84-89: vw_qualidade_quarentena agrega toda a ctl.quarentena, sem filtro de fonte; 12_reviews.sql:14-20 cria Q11–Q13; fase9_reviews.md:140: Q11 tem 11 013 casos; 06_qualidade_dados.sql:31-42 mostra também a etapa fact_opiniao_atributo e o watermark mongo.reviews_amazon. Ao mesmo tempo, fase9_reviews.md:344 diz «as reviews não entram no Metabase» e perguntas-dificeis.md:188 pergunta «porque é que não aparecem nos dashboards?».
- **Impacto:** O texto que o utilizador vê no dashboard está errado. Na defesa, a resposta «as reviews não estão nos dashboards» pode ser contrariada ao vivo pelo dashboard 6 (linha Q11 e carga das reviews).
- **Correção:** Mudar o texto para «regras Q01–Q13 (Q11–Q13: reviews da Amazon)» e provisionar de novo. Matizar fase9 §13, a nota do ADR-0012 e a resposta 34: «as reviews não têm cartões analíticos; a sua qualidade e as suas cargas aparecem no dashboard 6».
- **Verificação:** dashboards.py:120 «Problemas detetados pelo ETL (regras Q01–Q10).». vw_qualidade_quarentena (11_vistas_bi.sql:84-89) não filtra a fonte, e 06_qualidade_dados.sql:20-29 e :31-42 mostram a quarentena por regra, as cargas e os watermarks sem filtro. transform_reviews.py:90 grava Q11 na quarentena (11 013 casos, fase9:140), e as reviews foram carregadas no DW principal (fase9:178-184). Por isso, o dashboard 6 mostra Q11 e a etapa das reviews, ao contrário de fase9_reviews.md:344, ADR-0012:5 e perguntas-dificeis.md:188.

#### MB-06

**Roteiro da demonstração: o MongoDB não é arrancado nem verificado antes do minuto 4–5, e faltam o comando mongosh, o 13/13 e a demonstração por perfil**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/apresentacao/roteiro-demo.md:54`
- **Evidência:** roteiro-demo.md:14-15 só arranca «postgres_origem postgres_dw» e «metabase»; :41 a verificação final só refere «postgres_origem e postgres_dw «healthy»; metabase a correr»; :54 no minuto 4–5, «um documento de produto no `mongosh`», sem comando nem credenciais (o MongoDB tem autenticação: docker-compose.yml:100-101; utilizadores com authSource na base, src/reviews/__init__.py:90); docker-compose.yml:11-12 «O MongoDB ... arranca à parte»; :19 espera «12/12» do verificar_fase7, que tem hoje 13 verificações (verificar_fase7.py:41-111); :36 abre separadores nos dashboards 1, 2, 3, 4 e 6, sem o 7 nem a entrada com uma conta de perfil, que notas.md:266 manda demonstrar.
- **Impacto:** O passo das reviews pode falhar na apresentação (o MongoDB costuma ficar parado para poupar memória) e a contagem no ecrã não bate certo com o roteiro. A D-12 (RO8 e RSD7) fica por demonstrar.
- **Correção:** Em «Na véspera», acrescentar `docker compose ... up -d mongo_reviews` e incluí-lo no `ps` final. Escrever o comando exato, por exemplo `docker compose --env-file .env -f docker/docker-compose.yml exec mongo_reviews mongosh -u reviews_leitura -p <palavra-passe> --authenticationDatabase reviews_amazon reviews_amazon --eval "db.produtos.findOne({}, {title: 1, details: 1})"`. Atualizar para 13/13. Acrescentar o separador do dashboard 7 e a entrada com planeamento@zaza.local. Preparar a captura do documento usada no plano B (:70).
- **Verificação:** roteiro-demo.md:14-15 só arranca postgres_origem/postgres_dw e metabase; :41 o ps só espera esses; :54 «um documento de produto no `mongosh»», sem comando; :19 «12/12» para o verificar_fase7, que hoje tem 13 verificações (contadas em verificar_fase7.py:41-111); :36 abre os dashboards 1, 2, 3, 4 e 6. notas.md:266 manda demonstrar «entrar com planeamento@zaza.local». docker-compose.yml:11-12 confirma que o MongoDB arranca à parte, e src/reviews/__init__.py:98 usa authSource=base para os utilizadores não root.

#### MB-07

**O ADR-0012 e os documentos das fases 7 e 10 não foram atualizados depois da D-12 (14 objetos, 6 dashboards, «sem grupos por perfil»)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/decisoes/ADR-0012-metabase-como-visualizacao.md:37`
- **Evidência:** ADR-0012:15 «(14 objetos) ... sem grupos por perfil configurados»; :27 «reconstruir os 6 dashboards (43 cartões)»; :28 «só existe o administrador, achado B-05»; :37 (Como explicar) «criar os seis dashboards por código ... só consegue ler 14 objetos»; :43 «Só 14 objetos agregados». Só tem a nota da Fase 9 (:5) e nenhuma remete para o ADR-0020. decisoes/README.md:22 associa-lhe a «D-05», que o ADR não menciona. fase7_metabase.md:50, :70 e :188 dizem «14 objetos», sem a ressalva de :142, que só cobre os «6 dashboards» e a coleção. fase10_microlotes.md:39 «As 6 dashboards principais» e :93 «fora dos 6 dashboards».
- **Impacto:** As secções «Como explicar ao professor» e «Perguntas prováveis» do ADR, que servem para preparar a defesa, dão números errados e dizem que não há perfis, ao contrário do ADR-0020 e do RO8.
- **Correção:** Acrescentar ao ADR-0012 uma nota datada (2026-11-10, D-12/ADR-0020): 7 dashboards, 47 cartões, 15 objetos, grupos e contas por perfil; corrigir a explicação e as respostas, e referir a D-05 (pgAdmin) ou tirá-la do índice. No fase7_metabase.md, alargar a nota da D-12 aos 15 objetos. No fase10, «7 dashboards».
- **Verificação:** ADR-0012:15 «(14 objetos)…sem grupos por perfil configurados», :27 «6 dashboards (43 cartões)», :28 «só existe o administrador», :37 «seis dashboards…14 objetos», :43 «Só 14 objetos». Só tem a nota da Fase 9 (:5) e não refere o ADR-0020, embora o ADR-0020:78 o cite. decisoes/README.md:22 associa-lhe a «D-05», que não aparece no ADR. fase7_metabase.md:50/70 «14 objetos»; a nota de :142 só cobre os 6 dashboards e a coleção. fase10_microlotes.md:39/93 «6 dashboards». O fase7 é um documento de fase, em parte histórico, mas o ADR-0012 está «Aceite» e tem as secções de defesa, por isso o problema é real.

#### MB-08

**O analista de BI tem «administração do Metabase» na Tabela 4.3, mas a conta do perfil só lê**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/cap4_requisitos.md:112`
- **Evidência:** cap4_requisitos.md:110 Analista de BI: «administração do Metabase e `database/queries/`»; :112 «é um pouco mais largo do que a coluna «Acesso proposto»»; dashboards.py:271-272 dá ao Analista de BI RSD1–RSD7, só em leitura; provisionar.py:377-378 «"create-queries": "no"» e :386 «"read"» para todos os grupos que não são de administradores. O engenheiro de dados («bases de dados», :108) e o cientista («esquema `ml`», :109) também não têm esse acesso pelo Metabase.
- **Impacto:** A conta do perfil que «mantém os dashboards» não consegue alterar nada. Para três perfis, o acesso implementado é mais estreito, e não mais largo, do que o proposto. É uma pergunta provável do júri.
- **Correção:** Acrescentar em :112: «As contas de demonstração são só de leitura; a administração do Metabase (analista de BI) faz-se com a conta de administrador e por código (database/queries/ + provisionar, RM3); o acesso às bases e ao esquema ml fica fora do Metabase.»
- **Verificação:** cap4:110 (Analista de BI: «administração do Metabase e `database/queries/`») e :112 estão como citado. provisionar.py:377-386 dá «create-queries: no» e só «read» aos grupos que não são de administradores. Exagero: no engenheiro de dados («bases de dados») e no cientista («esquema `ml`»), o acesso proposto fica, por natureza, fora do Metabase (pgAdmin), e no Metabase eles veem mais dashboards do que os propostos. Só o analista de BI tem um acesso proposto que a conta de demonstração não cobre. A frase de :112 trata da visibilidade dos dashboards, não da administração.

#### MB-09

**Confirmado: falta a figura do dashboard 7, e o plano B da demonstração também não a tem**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:416`
- **Evidência:** cap7:416 «O dashboard 7 (D-12) ainda não tem figura.»; ADR-0020:45 regista-o como dívida; roteiro-demo.md:35 e :66: o plano B só tem «`fig7_3` a `fig7_8`».
- **Impacto:** O único dashboard por loja (RSD7, RO8) não aparece no relatório nem no plano B da apresentação.
- **Correção:** Quando o Docker estiver disponível: provisionar, capturar o dashboard 7 com a semana por omissão (2019-10-28) como Figura 7.9, com o mesmo método das 7.3–7.8, e juntá-la ao plano B.
- **Verificação:** cap7:416 «O dashboard 7 (D-12) ainda não tem figura.», ADR-0020:45 regista-o como dívida, e roteiro-demo.md:35 e :66 só têm as capturas fig7_3 a fig7_8. Já é conhecido (known=true); o plano B da demonstração é o pormenor novo.

#### MB-10

**Confirmado (Anexo E): as linhas da Fase 7 citam um teste que já não existe, e faltam os testes da D-12 e da Fase 9**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/anexos/repositorio/E_lista_testes.md:196`
- **Evidência:** E_lista_testes.md:178 «40 consultas, 6 dashboards RSD1–RSD6»; :181 «só os 14 objetos»; :196 «test_seis_dashboards_criados_e_todos_os_cartoes_com_dados» (hoje chama-se test_sete_dashboards_criados_e_todos_os_cartoes_com_dados, tests/test_fase7_metabase.py:380); nenhuma linha para test_fase9_reviews, test_metabase_nomes, test_cada_perfil_ve_so_os_seus_dashboards, test_vista_loja_semana_reconcilia_com_os_factos e test_perfis_cobrem_os_dashboards_sem_repetir_contas; E_testes_aceitacao.md:39 «32 ... 43 cartões com dados».
- **Impacto:** Pormenor do problema conhecido dos 208 testes: além da contagem, há um nome de teste inexistente e faltam os testes do RO8 e da fonte semiestruturada.
- **Correção:** Regenerar a lista a partir de `pytest --collect-only -q` (314) e atualizar as linhas da Fase 7 (47 consultas, 7 dashboards, 15 objetos) e da Fase 9 (25 testes).
- **Verificação:** E_lista_testes.md:178 «40 consultas, 6 dashboards RSD1–RSD6», :181 «só os 14 objetos», :196 test_seis_dashboards_… (hoje test_sete_dashboards_…, test_fase7_metabase.py:380). Nenhuma ocorrência de fase9, metabase_nomes, cada_perfil ou vista_loja_semana no anexo (grep -c = 0). E_testes_aceitacao.md:39 e :58 «32…43 cartões…12/12». Pormenor do ponto já conhecido dos 208 testes.

#### MB-11

**O filtro de vestuário e a correspondência têm falsos negativos sistemáticos que não foram medidos («with Belt», «Boot Cut», «Paper Bag», «long-sleeve»)**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `src/etl/transforms/transform_reviews.py:24`
- **Evidência:** EXCLUIDOS (l. 24-28) inclui «belt», «boot», «bag», «scarf» e «ring», e basta uma destas palavras para excluir o produto. Executado com o intérprete do projeto: e_vestuario('Womens Wrap Midi Dress with Belt') = False; 'Mens Boot Cut Jeans' = False; 'Women Paper Bag Waist Shorts' = False; 'Scarf Neck Blouse' = False; 'Shirt Stays for Men' = True (é um acessório). padrao_termos(['long sleeve','sleeve',...]).findall('red-black long-sleeve dress') → ['red','black','sleeve','dress']: não apanha «long sleeve», o 2.º termo com mais reviews (fase9_reviews.md:132). fase9_reviews.md:338-339 reconhece que a amostra «só mede os falsos positivos».
- **Impacto:** Padrões comuns de títulos (calças boot cut, cintura paper bag, vestidos com cinto, «Long-Sleeve» com hífen) ficam fora do vestuário ou do termo, de forma desigual entre termos. A quota por atributo fica enviesada sem medida e enfraquece a leitura do resultado negativo. O impacto é limitado porque o sinal é só descritivo.
- **Correção:** Com o código congelado a 13/12, o mínimo é registar estes padrões como limitação em fase9 §13 e no cap. 9. Se houver tempo: (a) exceções às exclusões («with belt», «boot cut», «paper bag», «scarf neck», «o-ring»); (b) no texto do produto, tratar o hífen entre palavras como espaço, sem partir «t-shirt»; (c) medir os falsos negativos com uma amostra de títulos excluídos. Depois, repetir o ETL das reviews e a experiência.
- **Verificação:** Executado com o intérprete do projeto: e_vestuario dá False para 'Womens Wrap Midi Dress with Belt', 'Mens Boot Cut Jeans', 'Women Paper Bag Waist Shorts', 'Scarf Neck Blouse' e 'Bra Friendly Tank Top', e True para 'Shirt Stays for Men'. Com os termos ['long sleeve','sleeve','red','black','dress'], padrao_termos(...).findall('red-black long-sleeve dress') devolve ['red','black','sleeve','dress']: «long sleeve» com hífen não é apanhado (transform_reviews.py:43, \b + espaço literal). Não confirmei se «sleeve» sozinho é termo da dim_atributo, mas a falha de «long-sleeve» não depende disso. fase9:338-339 já reconhece que só se mediram os falsos positivos, mas não refere estes padrões.

#### MB-12

**A precisão de 96 % é por produto × termo (não por review) e foi marcada sobretudo pelo modelo de linguagem, sem medida de concordância**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `src/utils/verificar_fase9.py:153`
- **Evidência:** verificar_fase9.py:145-153: os candidatos são pares (produto, termo) e o sorteio é uniforme («random.Random(SEMENTE).sample(candidatos, ...)»), sem ponderar pelo número de reviews, que é o que o facto conta (n_reviews). fase9_reviews.md:218-221: 77 dos 100 itens foram marcados pelo modelo e «não há medida de concordância»; :235 «Os 4 erros ... foram todos marcados pelo modelo». ADR-0019:83 diz o mesmo.
- **Impacto:** O valor de 96 % é usado (fase9 §9.2, ADR-0019) para dizer que o resultado negativo não vem de falsos positivos, mas a unidade não é a do facto e a etiquetagem não foi validada por pessoas. O júri pode pôr em causa a evidência.
- **Correção:** Marcar à mão 20 a 30 dos 77 itens do modelo e reportar a concordância (percentagem e kappa de Cohen). Escrever na §9.2 que a unidade é produto × termo. Como opção, estimar também a precisão ponderada por reviews (sortear reviews e depois o termo).
- **Verificação:** verificar_fase9.py:144-153: os candidatos são pares (produto, termo) e o sorteio é uniforme, random.Random(SEMENTE).sample(candidatos, …), sem ponderar por reviews. fase9:217-221: 77 itens marcados pelo modelo, «não há medida de concordância»; :235 os 4 erros foram todos marcados pelo modelo. Atenuante: a etiquetagem pelo modelo e a falta de concordância já estão declaradas em fase9 e no ADR-0019. A parte nova é a unidade de medida (produto × termo e não review), que não é dita.

#### MB-13

**A «recontagem independente» reutiliza as funções de filtro e correspondência do ETL**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/fase9_reviews.md:197`
- **Evidência:** fase9_reviews.md:197 «relê os ficheiros originais, sem passar pelo MongoDB nem pelo ETL»; verificar_fase9.py:31 «from src.etl.transforms.transform_reviews import NOTAS_VALIDAS, e_vestuario, padrao_termos, texto_produto», usadas em :71-80.
- **Impacto:** A recontagem valida a extração, a agregação e a carga, mas não a regra de correspondência. A afirmação exagera a independência.
- **Correção:** Reescrever: «relê os ficheiros originais sem passar pelo MongoDB nem pela extração e agregação do ETL; aplica as mesmas regras de filtro e de correspondência, cuja validade se mede na §9.2».
- **Verificação:** fase9:197 «relê os ficheiros originais, sem passar pelo MongoDB nem pelo ETL»; verificar_fase9.py:31 importa e_vestuario, padrao_termos e texto_produto do ETL e usa-os em :71-79. O próprio código reconhece o limite em verificar_fase9.py:114-117 («A recontagem … confirma as contagens, mas não que cada ligação está certa»), por isso basta corrigir o texto da §9.1.

#### MB-14

**Os 8 testes de especificação do Metabase não têm o marcador unitario e o modelo de permissões não tem teste unitário: ficam fora da CI e do hook**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `tests/test_fase7_metabase.py:45`
- **Evidência:** tests/test_fase7_metabase.py:45-115: 8 testes sem marcador. `pytest -m unitario` nos três ficheiros da dimensão: «21 passed, 45 deselected» (nenhum da Fase 7). Executados sem bases: «8 passed, 27 deselected». ci.yml corre `pytest -m unitario`. tests/unitarios/test_metabase_nomes.py só testa renomear_colecao_antiga e administrador_zaza. seguranca(), _acesso_por_grupo() e utilizadores_demo() (provisionar.py:322-387) só são testados com o serviço a correr (@pytest.mark.metabase).
- **Impacto:** Uma alteração em dashboards.py que quebre a especificação (cartão sem consulta, sobreposições, objeto proibido, PERFIS) ou o grafo de permissões (RO8) não é apanhada pela CI nem pelo hook, só com o Docker a correr.
- **Correção:** Marcar os 8 testes com @pytest.mark.unitario (não tocam nas bases; o import do módulo, como o de test_fase9, já corre na CI) ou passá-los para tests/unitarios/. Acrescentar um teste com uma API falsa: cada grupo de perfil com «read» só nas coleções dos seus dashboards, «All Users» com «none» e create-queries «no» em todas as bases.
- **Verificação:** test_fase7_metabase.py:45-115: 8 testes de especificação sem marcador e sem pytestmark no módulo. ci.yml:33 corre `pytest -m unitario`. pytest.ini:12 define unitario. tests/unitarios/test_metabase_nomes.py tem 6 testes, todos sobre nomes e coleções (:41-73); seguranca, _acesso_por_grupo e utilizadores_demo só são exercitados com o serviço. O import do módulo funciona na CI, porque ci.yml:29 copia .env.example para .env.

#### MB-15

**O provisionamento não arquiva os cartões nem os dashboards que saíram da especificação**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `src/metabase/provisionar.py:292`
- **Evidência:** provisionar.py:292-296 «if nome in cartoes_existentes: ... else: card_id = api.post("/api/card", corpo)["id"]»: o cartão procura-se pelo nome «N · título» e nenhum passo arquiva os que já não existem em DASHBOARDS (o mesmo para os dashboards, :308-311). fase7_metabase.md:136 «Atualiza os cartões e os dashboards com o mesmo nome e não os duplica».
- **Impacto:** Se se mudar o título de uma consulta (`-- [chave] Título`) ou o nome de um dashboard, o antigo fica na coleção do perfil, visível e executável. A idempotência só se verifica enquanto os nomes não mudam (o histórico do Git não tem casos destes desde 01/11).
- **Correção:** No fim de _dashboards(), arquivar (`PUT /api/card/{id} {"archived": true}`) os cartões e dashboards das coleções de destino cujo nome não está no conjunto gerado; ou identificar os cartões pela chave (por exemplo, na descrição).
- **Verificação:** provisionar.py:292-296 e :308-311: os cartões e os dashboards procuram-se pelo nome e nenhum passo arquiva os que saíram de DASHBOARDS. A única exceção é a subcoleção antiga, arquivada se ficar vazia (:249-250). fase7_metabase.md:136 afirma a idempotência, que só vale com os nomes estáveis.

#### MB-16

**Palavras-passe por omissão usadas sem aviso e Metabase sem chave de cifra para as credenciais da ligação**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/metabase/__init__.py:15`
- **Evidência:** src/metabase/__init__.py:15-25 «"METABASE_LEITURA_PASSWORD": "metabase_leitura"», «"METABASE_ADMIN_PASSWORD": "ZAZA-ESD-2026"», «"METABASE_DEMO_PASSWORD": "ZAZA-Demo-2026"», que :55-56 usa sem aviso quando o .env não as tem; src/reviews/__init__.py:29 «"MONGO_ROOT_PASSWORD": "reviews_admin"»; docker-compose.yml:70-82 não define MB_ENCRYPTION_SECRET_KEY, por isso a palavra-passe de metabase_leitura fica sem cifra em metabase_app; as 7 contas de demonstração têm a mesma palavra-passe (.env.example:36-37).
- **Impacto:** Risco baixo em local (portas em 127.0.0.1, documentado em H.2:32). Mas, com o recurso silencioso aos valores por omissão, uma instalação pode ficar com palavras-passe públicas sem dar por isso, e é uma pergunta de segurança previsível.
- **Correção:** Avisar quando o valor efetivo for igual ao do .env.example ou ao de omissão (não só quando falta); acrescentar MB_ENCRYPTION_SECRET_KEY: ${METABASE_ENCRYPTION_KEY} ao serviço metabase, com a variável no .env.example; registar o endurecimento no cap. 9.
- **Verificação:** src/metabase/__init__.py:15-25 e :53-56 (valores por omissão aplicados sem aviso), src/reviews/__init__.py:29, docker-compose.yml:66-84 sem MB_ENCRYPTION_SECRET_KEY, .env.example:35/37/50 com os mesmos valores. Nota: como o .env.example tem os mesmos valores que os de omissão, um aviso só quando falta a variável não apanha um .env copiado sem alterações.

#### MB-17

**Docstrings e comentários com o estado anterior à D-12 e à Fase 9**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `tests/test_fase7_metabase.py:4`
- **Evidência:** test_fase7_metabase.py:4 «as 6 consultas em database/queries/»; :5-6 «não usam preços, lojas nem imagens»; :10 «os 6 dashboards existem»; verificar_fase7.py:5 «6 dashboards»; docker-compose.yml:1 «as duas bases PostgreSQL (Fase 0) e o Metabase (Fase 7)», sem o MongoDB; fase7_metabase.md:29 «Fora do âmbito: valores em euros, preços, lojas e mapas ... Um teste confirma que nenhuma consulta os usa», quando o dashboard 7 é por loja.
- **Impacto:** Cosmético, mas induz em erro quem lê o código durante a defesa.
- **Correção:** Como proposto, e também atualizar notas.md:268 (números de linha e 01 a 07_lojas.sql).
- **Verificação:** test_fase7_metabase.py:4-6 «as 6 consultas…não usam preços, lojas nem imagens», :10 «os 6 dashboards»; verificar_fase7.py:5 «6 dashboards»; docker-compose.yml:1 sem o MongoDB; fase7_metabase.md:29 «Fora do âmbito: … lojas». Mais um caso do mesmo tipo: notas.md:268 manda ler «provisionar.py:183 (provisionar), :235 (seguranca), :262 (verificar)», mas hoje essas funções estão em :236, :364 e :404, e a lista das consultas para em «06_qualidade_dados.sql» (falta a 07_lojas.sql).

#### MB-18

**O cartão l_variacao diz «lojas com venda nas 4 semanas», mas conta semanas com talões ou reposições**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `database/queries/07_lojas.sql:25`
- **Evidência:** 07_lojas.sql:25 «(lojas com venda nas 4 semanas)»; a condição é `semanas_antes = 4` (l. 30 e 33), que conta linhas de vw_loja_semana; 15_vista_loja_semana.sql:60 cria uma linha quando há talões OU reposições, e :56 põe 0 nas vendas em falta.
- **Impacto:** Uma loja com só reposições numa das 4 semanas entra na média com 0 vendas, o que aumenta a «Variação».
- **Correção:** Mudar a descrição para «lojas com atividade (talões ou reposições) nas 4 semanas anteriores», ou filtrar unidades_vendidas > 0 antes da janela.
- **Verificação:** 07_lojas.sql:25 «(lojas com venda nas 4 semanas)»; a condição semanas_antes = 4 (:30/:33) conta linhas de vw_loja_semana; 15_vista_loja_semana.sql:60 cria uma linha com talões OU reposições, e :56 põe 0 nas vendas em falta. Uma semana só com reposições entra com 0 vendas na média.

#### MB-19

**A direção aparece como perfil principal do dashboard 4, mas é secundária na Tabela 4.10**

- **Severidade:** Cosmético. **Veredicto:** parcial. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:387`
- **Evidência:** cap7:382-387, coluna «Perfis principais» do dashboard 4: «cientista de dados, direção»; cap4_requisitos.md:218, Direção na coluna RSD4: «○» (secundário); cap4:125 lista-a como «Agente de decisão».
- **Impacto:** Pequena incoerência entre tabelas; o acesso implementado (PERFIS) segue a Tabela 4.10 e está certo.
- **Correção:** Decidir se a direção é agente principal do RSD4. Se for secundária, corrigir a Tabela 4.4 (cap4:125) e a Tabela 7.18 (cap7:387) para «cientista de dados (principal); direção (secundário)». Se for principal, mudar o ○ para ● na Tabela 4.10 (cap4:218).
- **Verificação:** cap7:387 «cientista de dados, direção» e cap4:218 (Direção ○ no RSD4) estão como citado. A Tabela 7.18 segue, no entanto, a Tabela 4.4 (cap4:125, RSD4, agente de decisão «cientista de dados, direção»). A incoerência é sobretudo entre as Tabelas 4.4 e 4.10 do próprio cap. 4; a correção só na Tabela 7.18 não chega.

### TST — Testes, CI, ferramentas, segurança e higiene do repositório

#### TST-01

**14 testes puros (sem bases) ficam fora da CI e do hook por falta do marcador unitario**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `tests/test_fase7_metabase.py:45`
- **Evidência:** tests/test_fase7_metabase.py:4 «1. Especificação (sem bases)» e linhas 45–115: 8 testes sem marcador (ex.: :45 `def test_todas_as_consultas_estao_num_dashboard_e_vice_versa():`). tests/test_fase5_analise.py:4 «1. Funções puras com dados sintéticos (sem bases)», mas :33 `pytestmark = pytest.mark.integracao` apanha os 6 testes das linhas 69, 80, 87, 97, 116 e 139. Verificado sem Docker: `pytest tests/test_fase7_metabase.py -m "not integracao and not metabase"` → 8 passed em 0,55 s; os 6 da Fase 5 também passam sem bases. A CI (.github/workflows/ci.yml:33) e o hook (src/utils/antes_do_commit.py:61) só correm `-m unitario` (107), que não os inclui; README.md:153 diz que a base da pirâmide inclui «os marcados `unitario` nas fases».
- **Impacto:** Uma alteração às 47 consultas SQL ou a src/metabase/dashboards.py que leia uma tabela proibida (ex.: dw.fact_compra, preços), deixe uma variável sem filtro ou sobreponha cartões, ou uma regressão nos indicadores sintéticos da Fase 5, passa na CI e no hook sem aviso.
- **Correção:** Acrescentar @pytest.mark.unitario aos 8 testes de especificação de test_fase7_metabase.py; em test_fase5_analise.py trocar o pytestmark do módulo por marcadores por grupo (ou mover os 6 testes para tests/unitarios/). Confirmar que `pytest -m unitario` passa a dar 121 e atualizar os números nos documentos.
- **Verificação:** test_fase7_metabase.py:45-115 tem 8 testes sem marcador (o módulo não tem pytestmark); test_fase5_analise.py:33 `pytestmark = pytest.mark.integracao` apanha os 6 testes puros das linhas 69-139. Corri sem Docker: test_fase7 `-m "not integracao and not metabase and not completo"` deu 8 passed; os 6 da Fase 5 deram 6 passed. `-m unitario` recolhe 107, sem nenhum destes. A recolha de testes sem nenhum marcador lista estes 8 e mais 4 da Fase 0. Um deles, test_manifesto_existe_e_cobre_os_cinco_csv, também é puro e podia ser unitario.

#### TST-02

**O hook de pré-commit protege menos do que os documentos dizem: não corre em Linux/macOS, aceita .env e tem padrões permissivos**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** minutos.
- **Local:** `src/utils/antes_do_commit.py:20`
- **Evidência:** `git ls-files -s .githooks/pre-commit` → «100644 0a1cab98… .githooks/pre-commit» (core.filemode=false): fora do Windows o Git ignora hooks não executáveis. Testado com as funções do hook: `problemas([(".env", 10)])` → [] (só data/, visuelle2/ e amazon_reviews_2023/ estão bloqueados, linha 21); o fnmatch de `DADOS_PERMITIDOS = ("data/*README.md", …, "data/sources/manifesto_*", …)` (linha 20) aceita «data/raw/vendas_README.md» e «data/sources/manifesto_copia_sales.csv»; `precisa_de_testes(["requirements.lock", ".github/workflows/ci.yml"])` → False (linha 22); os testes correm sobre a árvore de trabalho e não sobre o que está em stage (linha 61); `PurePosixPath(caminho).as_posix()` (linha 29) não normaliza nada (o Git já dá «/»). Afirmações: docs/decisoes/ADR-0016-estrategia-de-testes.md:60 «o mesmo controlo impede que entrem no Git ficheiros grandes ou dados brutos»; docs/apresentacao/notas.md:280.
- **Impacto:** Num clone em Linux ou macOS o hook não corre (só um aviso do Git); um `git add -f .env` com palavras-passe ou um CSV com nome terminado em README.md entram sem bloqueio; uma atualização do lock não corre os unitários localmente. A afirmação do ADR é mais forte do que o controlo real.
- **Correção:** Dar o modo executável ao hook (`git update-index --chmod=+x .githooks/pre-commit` + commit). Bloquear `.env` e `.env.*`, exceto `.env.example`. Juntar `.lock`, `.txt`, `.yml` e `.yaml` a EXTENSOES_COM_TESTES e cobrir estes casos em tests/unitarios/test_antes_do_commit.py. No ADR-0016:60 e em notas.md:280, dizer que o hook vale nos clones onde foi ativado, que se contorna com --no-verify e que a barreira comum é a CI. Não é preciso mudar o padrão dos manifestos.
- **Verificação:** Confirmado: `git ls-files -s` dá 100644 para .githooks/pre-commit, e o próprio hook prevê `.venv/bin/python`, ou seja, pensa em Linux. `problemas([('.env',10)])` devolve [] pelo código (linhas 21 e 31). `precisa_de_testes` ignora .lock, .txt e .yml (linha 22). Os testes correm sobre a árvore de trabalho (linha 61). O ADR-0016:60 diz «o mesmo controlo impede que entrem no Git ficheiros grandes ou dados brutos». Exagerado: o padrão `data/sources/manifesto_*` coincide de propósito com o .gitignore (`!data/sources/manifesto_*.csv`), por isso não é uma lacuna real. O PurePosixPath é cosmético. O hook é uma barreira local e auxiliar e a CI é a barreira comum, por isso a severidade baixa.

#### TST-03

**«Mínimo técnico Python 3.11» é falso para o requirements.lock (numpy 2.5.4 e scipy 1.18.1 exigem 3.12)**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `requirements.txt:2`
- **Evidência:** requirements.txt:2 «mínimo técnico 3.11 (o pymongo 4.19 exige-o)»; o mesmo em README.md:77, docs/decisoes/ADR-0015-ambiente-de-execucao.md:40 e :63, docs/relatorio/anexos/H_guia_instalacao.md:10. Metadados no .venv: numpy 2.5.4 Requires-Python «>=3.12»; scipy 1.18.1 «>=3.12» (requirements.lock:20 `numpy==2.5.4`, :33 `scipy==1.18.1`). O README manda instalar pelo lock (README.md:87). Os limites inferiores de requirements.txt (`pandas>=2.1`, `numpy>=1.26`) nunca foram testados (só pandas 3.1.1).
- **Impacto:** Quem tenha Python 3.11 e siga o README ou o Anexo H falha logo no `pip install -r requirements.lock` (não há numpy 2.5.4 para 3.11); o júri pode apontar a contradição entre o documento e o lock.
- **Correção:** Escrever «o lock exige Python ≥ 3.12 (numpy 2.5 e scipy 1.18); só o 3.14 foi testado» nos 5 locais, ou separar o mínimo do lock (3.12) do mínimo dos intervalos de requirements.txt (3.11).
- **Verificação:** Os metadados no .venv confirmam numpy 2.5.4 e scipy 1.18.1 com «Requires-Python: >=3.12»; pymongo, pandas, scikit-learn e SQLAlchemy exigem >=3.11. O texto «mínimo técnico 3.11» está em requirements.txt:2, README.md:77, ADR-0015:40 e :63 e H_guia_instalacao.md:10. README.md:87 manda instalar pelo lock. A frase só é verdadeira para os intervalos de requirements.txt. Desço a severidade porque todos os documentos dão o 3.14 como pré-requisito e dizem que o 3.11 não foi testado.

#### TST-04

**Os 5 testes completo não voltaram a correr depois das alterações ao ETL e ao DW posteriores a 08/11**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `docs/diario.md:13`
- **Evidência:** Único registo de execução dos `completo`: docs/diario.md:13 «pytest 208/208 (201 rápidos, 5 `completo`, 2 `lento`)» (auditoria de 07–08/11); depois só baterias `-m "not lento and not completo"` (diario.md:415, :463). Alterações posteriores exercidas por esses testes: d2b07e3 (2026-11-09) src/main_etl.py +139 linhas, src/etl/loaders/loader.py +20, criar_dw.py e database/dw/12_reviews.sql; 650cf3e, 2a6eb9f e d29e6de acrescentam 13_, 14_ e 15_*.sql aplicados por `criar(cfg)` nas bases temporárias (test_fase3_factos.py:94, test_fase5_analise.py:372). cap8_construcao_validacao.md:279 apresenta-os como validados na auditoria de 07–08/11. As alterações a importar_origem.py depois disso são só de docstring (4b69110), e os 4 `lento` da Fase 10 correram a 10/11 (diario.md:274).
- **Impacto:** A equivalência entre carga incremental e carga única e a reconciliação total com a origem, que sustentam resultados centrais do relatório, estão validadas numa versão do código que já não é a entregue; uma regressão na orquestração do ETL só apareceria nestes testes.
- **Correção:** Antes da etiqueta v0.9 (13/12), com o Docker ligado: `python -m pytest -m completo` e a bateria rápida completa (`-m "not lento and not completo"`); registar no diário e atualizar cap. 8 e Anexo E com a data e o commit.
- **Verificação:** Nos documentos, a única execução dos 5 `completo` depois de 31/10 é a da auditoria de 07-08/11 (diario.md:13; auditoria-inicial:357-365). As baterias seguintes excluem-nos (diario.md:415, :463). `git log --since=2026-11-08` mostra alterações em src/main_etl.py (+139 em d2b07e3), loader.py, criar_dw.py e database/dw, e mais três commits em database/dw e src/analise (650cf3e, 2a6eb9f, d29e6de). cap8:279 apresenta-os como validados a 07-08/11. A correção exige o Docker ligado, por isso precisa do utilizador.

#### TST-05

**Contagens de testes desatualizadas nas notas de apresentação, na rastreabilidade e no ADR-0016**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/apresentacao/notas.md:278`
- **Evidência:** docs/apresentacao/notas.md:278 «na base, 101 testes unitários»; :274 «testes `pytest` por fase (12 ficheiros)» e «verificadores só de leitura (`verificar_fase4` a `verificar_fase7`)» (falta o verificar_fase9); docs/rastreabilidade.md:47 «bateria rápida 224 passed» e «101 unitários»; docs/decisoes/ADR-0016-estrategia-de-testes.md:27 e :53 «101». Medido hoje (pytest --collect-only): 314 no total, `unitario` 107, rápidos 303, `lento` 6, `completo` 5, `mongo` 10, `metabase` 3, `docker` 2; 15 ficheiros em tests/ e 6 em tests/unitarios/.
- **Impacto:** Nos ensaios D-14 o grupo citaria 101 unitários e 224 testes rápidos; quem correr `pytest -m unitario` ao vivo vê 107 e 303 na bateria rápida.
- **Correção:** Atualizar os números com data e commit (ou remeter para `pytest --collect-only -q`); no ADR-0016 manter o 101 na validação com a data e acrescentar «107 desde a D-04 (test_metabase_nomes.py)».
- **Verificação:** Confirmei estas frases: notas.md:278 «101 testes unitários»; :274 «(12 ficheiros)» e «`verificar_fase4` a `verificar_fase7`» (o verificar_fase9 existe desde d2b07e3); rastreabilidade.md:47 «bateria rápida 224 passed» e «101 unitários»; ADR-0016:27 e :53 «101». Medi hoje 107 unitários e 303 rápidos, com 15 ficheiros em tests/ e 6 em tests/unitarios/. O 101 do ADR-0016:53 está numa secção de validação, que pode ficar com a data; o problema é sobretudo notas.md e rastreabilidade.md, que se leem como estado atual.

#### TST-06

**Cap. 8 e Anexo E contam 208 testes; a lista vem de uma folha .xlsx congelada que não se consegue regenerar**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap8_construcao_validacao.md:102`
- **Evidência:** Confirmado: cap8:102 «Tabela 8.4 — Grupos de testes (208 no total)», cap8:106 «Rápidos … 201», Anexo E:3 «lista completa dos 208 testes», E:13, E:17. Pormenores novos: cap8:128 «Testes unitários: 101» (hoje 107); cap8:98 e :108 «Os 2 testes `lento`» (hoje 6: 2 da Fase 1 e 4 da Fase 10, test_fase10_microlotes.py:141–189); cap8:66 só lista os marcadores «rápidos, lentos, completos, de Docker e de Metabase» (faltam unitario, integracao e mongo). anexos/repositorio/E_lista_testes.md:3 «Exportada da folha "Testes" de `docs/acompanhamento_projeto.xlsx` (31/10/2026)… 194 funções»; o .xlsx foi modificado pela última vez a 2026-11-01 e docs/contexto_novo_chat.md:615 diz «O script que a gerou não está no repositório». Contagens atuais por ficheiro: fase0 5+15+2+2, fase1 39+2, fase2 34, fase3 24, fase4 23, fase5 18+7, fase6 12, fase7 35, fase9 25, fase10 16, unitarios 55.
- **Impacto:** Incoerência que o júri apanha ao correr o pytest (314 vs 208); a lista do Anexo E não cobre as Fases 9 e 10, a D-03, a D-08 nem a D-12.
- **Correção:** Regenerar E_lista_testes.md a partir de `pytest --collect-only -q` e dos marcadores (script pequeno, versionado), em vez da folha .xlsx; atualizar Tabelas 8.4/8.5, cap8:66, :98, :108, :128 e o Anexo E com os números atuais e a data da última execução.
- **Verificação:** Já conhecido. Confirmei estas linhas: cap8:102 «(208 no total)», :106 «201», :108 «`lento` \| 2» (hoje 6), :128 «101», :66 sem unitario, integracao nem mongo, :234 «208/208». No Anexo E: :3, :13 e :17. E_lista_testes.md:3 diz «Exportada da folha "Testes" de `docs/acompanhamento_projeto.xlsx` (31/10/2026)… 194 funções». As contagens por marcador são as medidas: 314 no total, 303 rápidos, 6 lento, 5 completo, 10 mongo, 3 metabase e 2 docker.

#### TST-07

**Anexo H (instalação) e Anexo I (inventário) não acompanham o repositório: faltam MongoDB, micro-lotes, unitários, hook e 14 ficheiros de código**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/anexos/H_guia_instalacao.md:119`
- **Evidência:** H:5 «os serviços são os do `docker/docker-compose.yml` (`postgres_origem`, `postgres_dw`, `metabase`)» (falta mongo_reviews); os passos 1–10 do Anexo H não têm os passos 10–12 do README (MongoDB/reviews README.md:128–136, micro-lotes :138–143, `pytest -m unitario` e `git config core.hooksPath .githooks` :146–148); H:119 «bateria rápida (201 testes)»; H:122 «Os 4 testes de idempotência (Fases 3, 4, 5 e 6)» contra README.md:160 «Os 5 testes de idempotência (Fases 3 a 6 e 9)». Anexo I:3 «verificado a 31/10/2026», I:27 «43 consultas», I:67 «especificação dos 6 dashboards»; ausentes do Anexo I: database/dw/12_reviews.sql, 13_avaliacao_alertas.sql, 14_metricas_smape_rmse.sql, 15_vista_loja_semana.sql, database/queries/07_lojas.sql, src/analise/avaliacao_alertas.py, experiencia_reviews.py, src/bootstrap/configurar_mongo.py, importar_reviews.py, src/etl/extratores/extract_reviews.py, src/etl/transforms/transform_reviews.py, src/main_microlotes.py, src/utils/antes_do_commit.py, verificar_fase9.py.
- **Impacto:** Quem reproduzir pelo Anexo H fica sem a fonte semiestruturada (Fase 9); a bateria rápida não falha, só salta os 10 testes `mongo`, e a reprodução parece completa sem o ser.
- **Correção:** Sincronizar o Anexo H com a secção «Utilização» do README (passos 10–12, MongoDB no compose, unitários e hook, contagens atuais) e regenerar as tabelas do Anexo I a partir de `git ls-files database src` com o número de linhas.
- **Verificação:** H:5 lista só três serviços, sem mongo_reviews. O Anexo H só menciona o MongoDB em :10 (versão do pymongo) e :24 (MONGO_PORT): não tem os passos de importação das reviews, de micro-lotes, de `-m unitario` nem de hooksPath. H:119 diz «(201 testes)» e H:122 «Os 4 testes de idempotência (Fases 3, 4, 5 e 6)»; o README.md:160 diz «5 … (Fases 3 a 6 e 9)». No Anexo I: :3 «verificado a 31/10/2026», :27 «43 consultas» (hoje 47) e :67 «6 dashboards» (hoje 7). Nenhum dos 14 ficheiros listados aparece no Anexo I (procurei cada nome: 0 ocorrências). Não é a pendência conhecida dos capítulos 3, 5 e 6: aqui trata-se dos anexos.

#### TST-08

**A bateria unitária não corre sem .env: 10 erros de recolha, ao contrário do que dizem as docstrings e o ADR-0016**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `tests/test_fase0_bases.py:9`
- **Evidência:** Extração limpa de HEAD (git archive) sem .env: `pytest -m unitario` → «Interrupted: 10 errors during collection» (ConfigError de `CFG = carregar_config()` ao nível do módulo, ex.: tests/test_fase0_bases.py:9, test_fase7_metabase.py:30, test_fase9_reviews.py:51). tests/test_fase10_microlotes.py:4 e tests/unitarios/test_metricas.py:3 «Não precisam das bases nem do .env»; ADR-0016:68 «Os unitários … correm em qualquer máquina». A CI contorna com `cp .env.example .env` (.github/workflows/ci.yml:28–29).
- **Impacto:** Num clone novo com o hook ativo e sem .env, cada commit com código é recusado com «COMMIT RECUSADO: há testes unitários a falhar», mensagem enganadora; quem corra só os unitários sem configurar o .env vê 10 erros.
- **Correção:** Criar tests/conftest.py que, se o .env não existir, carregue os valores de .env.example para os.environ com setdefault antes da recolha (ou passar `carregar_config()` para fixtures de módulo); depois o passo `cp` da CI fica opcional.
- **Verificação:** Extraí HEAD com git archive para o scratchpad, sem .env, e corri `pytest -m unitario`. Resultado: «Interrupted: 10 errors during collection», com ConfigError em test_fase0_bases, fase1_origem, fase1_reimportacao, fase2, fase3, fase4, fase5, fase6, fase7 e fase9. As docstrings em test_fase10_microlotes.py:4 e unitarios/test_metricas.py:3 dizem «Não precisam das bases nem do .env»; isso vale para esses ficheiros, mas a recolha falha nos outros. O ADR-0016:68 diz que os unitários «correm em qualquer máquina». A CI contorna com o `cp .env.example .env`.

#### TST-09

**Marcadores incoerentes: 7 testes unitario e integracao ao mesmo tempo e 4 testes que precisam dos CSV sem marcador**

- **Severidade:** Baixo. **Veredicto:** parcial. **Esforço:** minutos.
- **Local:** `tests/test_fase4_google_trends.py:138`
- **Evidência:** tests/test_fase4_google_trends.py:138 `pytestmark = pytest.mark.integracao` está depois do grupo 1 («Funções puras (sem bases)», :5), mas vale para o módulo todo: `pytest --collect-only -m "unitario and integracao"` → 7/314. tests/test_fase0_config.py:71 `def test_ficheiro_env_existe_e_e_valido():` e :76 `def test_pasta_de_dados_contem_os_cinco_csv():`, e tests/test_fase0_integridade.py:6 e :11 não têm marcador e precisam do .env real e dos CSV de DADOS_ORIGEM_DIR. pytest.ini não tem um marcador para «precisa dos dados» nem `--strict-markers` (hoje `--strict-markers` passa).
- **Impacto:** `pytest -m "not integracao"`, o comando natural para «tudo o que não precisa das bases», exclui 7 testes puros e inclui 4 que falham numa máquina sem os CSV; um erro de escrita num marcador só daria um aviso.
- **Correção:** Em test_fase4, marcar os grupos 2 e 3 teste a teste em vez de usar o pytestmark do módulo. Marcar test_manifesto_existe_e_cobre_os_cinco_csv como unitario. Criar o marcador `dados` para test_pasta_de_dados_contem_os_cinco_csv e test_csv_originais_coincidem_com_o_manifesto. Acrescentar --strict-markers ao addopts.
- **Verificação:** Confirmei `-m "unitario and integracao"` com 7/314 (test_fase4:138, pytestmark depois do grupo 1). Também confirmei que pytest.ini não tem --strict-markers e que a recolha com --strict-markers passa (314). Os 4 testes sem marcador da Fase 0 são test_fase0_config.py:71 e :76 e test_fase0_integridade.py:6 e :11. Destes, só 2 precisam dos CSV (:76 e integridade:11); :71 precisa só do .env; integridade:6 (manifesto) é puro e lê um ficheiro versionado, por isso podia ser unitario.

#### TST-10

**Os testes do Metabase e do MongoDB saltam (skip) também com erros de autenticação ou de configuração**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `tests/test_fase7_metabase.py:349`
- **Evidência:** tests/test_fase7_metabase.py:349 `except (OSError, ErroMetabase, AssertionError, ValueError) as erro:` → `pytest.skip(...)`; ErroMetabase também é levantado em HTTP 401 (src/metabase/provisionar.py:57–58) por `autenticar` (:95). tests/test_fase9_reviews.py:289 e :457 `except Exception as erro:` → skip. A D-04 (4b69110) mudou em .env.example «METABASE_ADMIN_PASSWORD=NunaLie-ESD-2026» para «ZAZA-ESD-2026».
- **Impacto:** Uma instalação com o Metabase configurado com a palavra-passe antiga e o .env atualizado dá 3 testes ignorados e uma bateria sem falhas; o mesmo com credenciais do MongoDB erradas (10 testes). O -ra lista-os, mas um «0 failed» pode ser lido como aceitação completa.
- **Correção:** Saltar só em erros de ligação (URLError/ConnectionRefusedError; pymongo ServerSelectionTimeoutError) e falhar em 401/OperationFailure; ou uma variável (ex.: EXIGIR_SERVICOS=1) que transforme estes skips em falhas na bateria de aceitação final.
- **Verificação:** test_fase7_metabase.py:349 faz skip em ErroMetabase, e provisionar.py:57-58 converte qualquer HTTPError, incluindo 401, em ErroMetabase; autenticar (:95) chama-o. test_fase9_reviews.py:289 e :457 fazem skip em `except Exception`, o que também apanha a falha de autenticação do pymongo. A D-04 (4b69110) mudou METABASE_ADMIN_PASSWORD no .env.example de NunaLie-ESD-2026 para ZAZA-ESD-2026, o que dá um cenário plausível de credenciais desalinhadas.

#### TST-11

**.gitignore com lacunas: variantes de .env, reviews descomprimidas, ficheiros de bloqueio do Office e intermédios do relatório**

- **Severidade:** Baixo. **Veredicto:** parcial. **Esforço:** minutos.
- **Local:** `.gitignore:2`
- **Evidência:** `git check-ignore` mostra versionáveis: «.env.aulas» e «.env.local» (só `.env` na linha 2; README.md:171 sugere «outras portas num 2.º ficheiro `.env`»), «amazon_reviews_2023/Amazon_Fashion.jsonl» (só `*.gz`, linha 14; o hook bloqueia amazon_reviews_2023/ mas o .gitignore não), «docs/~$acompanhamento_projeto.xlsx», «docs/relatorio/figuras/node_modules/» (render_bpmn.js:5 lê node_modules ao lado do script), «docs/relatorio/montagem/corpo.html», «docs/relatorio/montagem/verif/», «docs/relatorio/relatorio_final.pdf» (só montagem/*.pdf, linha 27). Lacunas já apontadas na auditoria inicial (A3-10, A4-02).
- **Impacto:** Um 2.º ficheiro de ambiente com palavras-passe, o JSONL da Amazon (não redistribuível) ou o PDF final fora de montagem/ entram com um `git add .`, e o hook só trava parte destes casos.
- **Correção:** Acrescentar `.env.*` e `!.env.example`, `~$*`, `node_modules/`, `docs/relatorio/montagem/corpo*.html`, `docs/relatorio/montagem/verif/`, `docs/relatorio/*.pdf` e `docs/relatorio/*.docx`. `amazon_reviews_2023/` e `*.jsonl` ficam como reforço opcional.
- **Verificação:** `git check-ignore --no-index` confirma que não estão ignorados: .env.aulas, .env.local, amazon_reviews_2023/Amazon_Fashion.jsonl, docs/~$acompanhamento_projeto.xlsx, figuras/node_modules/, montagem/corpo.html, montagem/verif/ e docs/relatorio/relatorio_final.pdf. Exagero quanto às reviews: o .env.example:57 põe DADOS_REVIEWS_DIR=../amazon_reviews_2023, fora do repositório, os .gz já estão ignorados e o hook bloqueia amazon_reviews_2023/. A lacuna relevante é `.env.*`, porque README.md:171 sugere um 2.º ficheiro de ambiente. A seguir vêm os intermédios gerados por render.py e folhas.py (corpo_final.html e verif/*.png).

#### TST-12

**`python -m pytest` sem opções corre os testes destrutivos que recriam a base de origem**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `pytest.ini:4`
- **Evidência:** pytest.ini:4 `addopts = -ra` (sem seleção por omissão); pytest.ini:8 «lento: demora mais de 30 s (ex.: reimportação completa da origem)» não diz que é destrutivo; tests/test_fase1_reimportacao.py:38 `importar_origem.importar(CFG, recriar=True)`; README.md:184 avisa «os 2 testes `lento` da Fase 1 apagam e recriam a base de origem».
- **Impacto:** Num ensaio ou na demonstração, um `pytest` sem argumentos apaga e reimporta visuelle_origem e corre ≈ 9 min de micro-lotes e os `completo`; o aviso só está no README.
- **Correção:** `addopts = -ra -m "not lento and not completo"` (um -m explícito na linha de comandos sobrepõe-se) e descrever o `lento` como «destrutivo para a origem (Fase 1) ou demorado (Fase 10)», ou criar um marcador `destrutivo` próprio.
- **Verificação:** pytest.ini:4 `addopts = -ra`, sem -m. tests/test_fase1_reimportacao.py:14 tem `pytestmark = [pytest.mark.integracao, pytest.mark.lento]` e :38 e :53 chamam `importar(CFG, recriar=True)`. A descrição do marcador `lento` não diz que é destrutivo; o aviso só está em README.md:184. Um `-m` na linha de comandos sobrepõe-se ao do addopts, por isso a correção proposta funciona.

#### TST-13

**Ficheiros de trabalho desatualizados versionados e ligados como documentação atual**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/montagem/relatorio_consolidado.md:2745`
- **Evidência:** docs/relatorio/montagem/relatorio_consolidado.md e relatorio_consolidado_docx.md (347 740 e 347 566 bytes, quase iguais; último commit 2641f0f de 2026-11-01, capítulos alterados até 2026-11-10; verificacao_visual.md:11 «não editar: é gerada»); ex.: :2745 «194 funções; 208 testes recolhidos». docs/acompanhamento_projeto.xlsx (openpyxl, modificado a 2026-11-01, folha 1 «Projeto ESD 2026/27 — Nuna Lie / Visuelle 2.0») continua citado como evidência em cap8_construcao_validacao.md:263 e cap3_planeamento.md:89 e :210. README.md:221 liga docs/contexto_novo_chat.md, que diz na linha 5 «Fases 0 a 7 concluídas» e «bateria rápida 201 passed».
- **Impacto:** Quem abrir o repositório entregue encontra dois relatórios gerados que contradizem os capítulos, uma folha com outro nome de empresa e números antigos, e um documento de passagem de contexto de chat apresentado ao lado da documentação técnica.
- **Correção:** Retirar os dois relatorio_consolidado*.md do Git (ou ignorá-los, são gerados por montar.py); mover contexto_novo_chat.md e o .xlsx para uma secção «Histórico» do README ou retirar a ligação; nos capítulos, deixar de citar o .xlsx como evidência atual ou indicar que é de 01/11.
- **Verificação:** Os dois relatorio_consolidado*.md têm 347 740 e 347 566 bytes; o último commit é 2641f0f (2026-11-01). Esse ficheiro é gerado por montar.py:51 e verificacao_visual.md:11 diz «não editar: é gerada». A linha :2745 tem «194 funções; 208 testes recolhidos». O .xlsx continua citado em cap8:263 e cap3:89 e :210. README.md:221 liga docs/contexto_novo_chat.md, cuja linha 5 diz «Fases 0 a 7 concluídas» e «bateria rápida 201 passed». O contexto_novo_chat.md é histórico, mas a ligação no README apresenta-o como documentação atual.

#### TST-14

**Cadeia de figuras e de montagem do relatório com dependências não declaradas e «Nuna Lie» fixo**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/montagem/render.py:20`
- **Evidência:** Importações de terceiros fora de requirements.txt/lock: matplotlib e PIL (docs/relatorio/figuras/*.py, montagem/folhas.py), playwright e pypdf (montagem/render.py); render_bpmn.js:5 lê `node_modules/bpmn-js` sem package.json. render.py:20 «Nuna Lie — Deteção precoce de tendências e previsão da procura · versão provisória»; montagem/00_capa.html:4 e capa.html:6 «… na Nuna Lie». Já apontado na auditoria inicial (A2-03) e não resolvido.
- **Impacto:** Regenerar figuras (ex.: a figura em falta do dashboard 7) ou o PDF pede ferramentas sem versão registada; um PDF gerado com a montagem atual sairia com cabeçalho e capa da Nuna Lie, contra a D-04.
- **Correção:** Se a montagem continuar em uso: requirements-relatorio.txt com versões fixas, package.json para o render_bpmn.js, e cabeçalho/capa com ZAZA; se o modelo do docente a substituir, registar isso e retirar os scripts de montagem.
- **Verificação:** Há imports de terceiros fora de requirements: matplotlib (figuras/gerar_fig3_1.py e gerar_fig7_2.py), PIL (figuras/juntar_capturas.py e montagem/folhas.py), playwright e pypdf (montagem/render.py:3-4). render_bpmn.js:5-6 lê node_modules/bpmn-js e não há package.json no Git. folhas.py chama `pdftoppm` (poppler), que também não está declarado. render.py:20 tem «Nuna Lie — … · versão provisória»; 00_capa.html:4 e capa.html:6 também têm «Nuna Lie».

#### TST-15

**A CI não valida o docker-compose.yml nem os notebooks**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `.github/workflows/ci.yml:31`
- **Evidência:** .github/workflows/ci.yml:31 `python -m ruff check src tests` e :33 `pytest -m unitario`; tests/test_fase0_docker.py:29–38 (`docker compose … config`) não precisa de contentores e o runner ubuntu-latest tem Docker, mas está marcado `docker` e fica de fora; `ruff check notebooks` passa hoje, mas não é verificado.
- **Impacto:** Um erro de sintaxe ou de interpolação no compose (ex.: uma variável `${…:?…}` nova sem valor no .env.example) só aparece no arranque das bases, já na máquina de quem vai demonstrar.
- **Correção:** Acrescentar à CI `docker compose --env-file .env -f docker/docker-compose.yml config -q` (ou `pytest -m docker -k compose`) e `ruff check src tests notebooks`.
- **Verificação:** ci.yml:31 corre `ruff check src tests` e :33 corre `pytest -m unitario`. test_fase0_docker.py:29-38 só corre `docker compose config` e fica de fora por ter o marcador docker (há 2 testes docker). `ruff check notebooks` dá «All checks passed!», mas a CI não o corre. A CI já cria o .env a partir do .env.example, que é o que o `compose config` precisa.

#### TST-16

**`ruff check .` dá 137 erros, todos em scripts de docs/ (a CI só verifica src e tests)**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos. (já conhecido antes da auditoria)
- **Local:** `ruff.toml:5`
- **Evidência:** Confirmado: `ruff check . --statistics` → 91 E702, 16 E401, 16 E701, 6 E402, 5 F401, 2 E703, 1 E743 = 137 (23 corrigíveis com --fix), todos em docs/auditoria/, docs/auditoria/e2e/, docs/relatorio/montagem/ e docs/relatorio/figuras/; `ruff check src tests` e `ruff check notebooks` sem erros.
- **Impacto:** Quem corra o ruff na raiz (o comando mais óbvio) vê 137 erros e pode concluir que o código não está limpo.
- **Correção:** Em ruff.toml, `extend-exclude = ["docs/auditoria", "docs/relatorio"]` (são scripts de evidência e de montagem), ou `ruff check docs --fix` mais a correção manual dos 5 F401.
- **Verificação:** Já conhecido. `ruff check . --statistics` dá 137: 91 E702, 16 E401, 16 E701, 6 E402, 5 F401, 2 E703 e 1 E743 (23 corrigíveis). ruff.toml não tem exclusões.

#### TST-17

**PDF e DOCX do relatório provisório (≈ 21,8 MB) continuam no histórico do Git**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/montagem/relatorio_consolidado_provisorio.pdf`
- **Evidência:** Maiores blobs do histórico: 11 237 367 B «docs/relatorio/montagem/relatorio_consolidado_provisorio.pdf» e 10 551 616 B «…_provisorio.docx», apagados em 4cd4a23 «higiene: relatório provisório fora do Git, publicado como release (D-06)»; `git count-objects -vH` → size-pack 31.74 MiB; ficam alcançáveis pela etiqueta v0.1-relatorio-provisorio (2641f0f). Nenhum segredo real, .env, CSV do Visuelle ou amostra da Amazon no histórico (só os valores por omissão de desenvolvimento do .env.example).
- **Impacto:** Cada clone descarrega ≈ 22 MB que já não fazem parte do projeto; não há risco de licença nem de privacidade.
- **Correção:** Recomendação: não reescrever o histórico (obriga a force-push e a novos clones de todos) e referir o caso no ADR-0014; só se o repositório for entregue como clone e o tamanho importar, usar git filter-repo antes da entrega.
- **Verificação:** Os dois maiores blobs do histórico são 11 237 367 B (_provisorio.pdf) e 10 551 616 B (_provisorio.docx). `git count-objects -vH` dá size-pack 31.74 MiB. A etiqueta v0.1-relatorio-provisorio aponta para 2641f0f. Nunca houve .env nem docs/fase9_amostra_correspondencias.md no histórico. Os únicos CSV no histórico são os manifestos e resultados agregados (métricas por modelo, sem registos de venda). O env-auditoria.txt tem as palavras-passe como [redigido].

#### TST-18

**Ramos já integrados por apagar, no local e no remoto**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `.git`
- **Evidência:** `git branch -a --merged main` → adr-fontes-git-tecnologias, d04-zaza-interface, remotes/origin/adr-fontes-git-tecnologias, remotes/origin/d04-zaza-interface; `git branch -a --no-merged main` vazio; `gh repo view --json deleteBranchOnMerge` → false.
- **Impacto:** Ruído na lista de ramos que o docente vê; nenhum risco de perda (estão integrados no main 6ca6eef).
- **Correção:** `git push origin --delete adr-fontes-git-tecnologias d04-zaza-interface`, `git branch -d adr-fontes-git-tecnologias d04-zaza-interface` e `gh repo edit --delete-branch-on-merge`.
- **Verificação:** `git branch -a --merged main` lista adr-fontes-git-tecnologias e d04-zaza-interface, locais e em origin. Não verifiquei deleteBranchOnMerge com o gh.

#### TST-19

**Nomes e docstrings de testes desatualizados e verificação de saúde só de 2 dos 4 serviços**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `tests/test_fase0_docker.py:29`
- **Evidência:** tests/test_fase0_docker.py:29 `test_compose_e_valido_e_define_os_dois_servicos` verifica 4 serviços (:34); :41–47 `test_servicos_estao_healthy` só verifica postgres_origem e postgres_dw (metabase e mongo_reviews têm healthcheck, :38, mas o estado não é verificado); tests/test_fase10_microlotes.py:80 `…_fica_fora_dos_seis` (hoje 7 dashboards); tests/test_fase7_metabase.py:4 «as 6 consultas em database/queries/» e :10 «os 6 dashboards existem» (7 ficheiros, 47 consultas, 7 dashboards).
- **Impacto:** Leitura enganadora dos testes na defesa; um Metabase ou MongoDB «unhealthy» não é apanhado pelo teste de Docker.
- **Correção:** Renomear os testes e corrigir as docstrings; em test_servicos_estao_healthy exigir «healthy» nos 4 serviços (ou nos que estiverem a correr).
- **Verificação:** test_fase0_docker.py:29 tem o nome `…define_os_dois_servicos` mas compara 4 serviços (:34). As linhas :46-47 só exigem healthy em postgres_origem e postgres_dw. test_fase10_microlotes.py:80 chama-se `…fica_fora_dos_seis`. test_fase7_metabase.py:4 diz «as 6 consultas em database/queries/» e :10 «os 6 dashboards»; hoje há 7 ficheiros .sql, 47 consultas (ler_consultas) e 7 DASHBOARDS.

#### TST-20

**Código de apoio duplicado nos testes, bases temporárias com nome fixo e limpeza incompleta**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `tests/test_fase3_factos.py:82`
- **Evidência:** Sem tests/conftest.py: `class DwTemporario` repetida em test_fase3_factos.py:82, test_fase4_google_trends.py:277 e test_fase9_reviews.py:306; `def q(`/`def um(` repetidas em 8 módulos; as fixtures só registam a base depois do construtor (test_fase4_google_trends.py:301–302, test_fase9_reviews.py:330–331), por isso uma falha em `criar()` deixa a base criada; nomes fixos com `DROP DATABASE … WITH (FORCE)` fazem duas execuções em simultâneo apagarem as bases uma da outra (registado em docs/auditoria/evidencias/c5-completo-concorrente.out); test_fase5_analise.py:375 `Path(tempfile.mkdtemp())` nunca é apagado. Os verificadores src/utils/verificar_fase4/5/6.py repetem verificar()/relatorio() e uma lista global `resultados`.
- **Impacto:** Manutenção mais cara e resíduos em %TEMP% e no servidor do DW depois de falhas; sem efeito nos resultados.
- **Correção:** tests/conftest.py com q/um e uma fixture `dw_temporario` com sufixo único (uuid) e limpeza em finally; usar tmp_path em vez de tempfile.mkdtemp; um módulo comum para verificar()/relatorio() dos verificadores.
- **Verificação:** Não há tests/conftest.py. `class DwTemporario` aparece em test_fase3_factos.py:82, test_fase4_google_trends.py:277 e test_fase9_reviews.py:306. Em test_fase4:301-302 a base só entra na lista depois do construtor, que já fez CREATE DATABASE e criar(); uma falha em criar() deixa a base até à execução seguinte, que a apaga com DROP IF EXISTS. test_fase5_analise.py:375 usa `Path(tempfile.mkdtemp())` sem rmtree. Não tem efeito nos resultados.

#### TST-21

**Evidências da auditoria com caminhos locais e identificador do utilizador do Windows; um ficheiro fora de UTF-8 e um .sh com CRLF**

- **Severidade:** Cosmético. **Veredicto:** parcial. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/auditoria/evidencias/env-auditoria.txt:36`
- **Evidência:** env-auditoria.txt:36 «DADOS_ORIGEM_DIR=C:\Users\…» com o identificador de conta e a pasta OneDrive; ocorrências também em docs/auditoria/comandos-executados.md (25), evidencias/comandos.tsv (11), 2026-11-08-auditoria-inicial.md (7) e c5-completo-concorrente.out (1). docs/auditoria/evidencias/c5-completo-concorrente.out é o único ficheiro de texto versionado que não é UTF-8 (byte 0xe1 em «Base tempor\xe1ria»). `git ls-files --eol` → «i/lf w/crlf attr/text eol=lf docs/auditoria/e2e/guarda.sh».
- **Impacto:** Dados pessoais menores (identificador institucional e estrutura de pastas) num repositório entregue; codificação e fins de linha inconsistentes só nas evidências.
- **Correção:** Decidir se as evidências se anonimizam (substituir o caminho por «<pasta-local>») antes da entrega; converter o .out para UTF-8; `git add --renormalize docs/auditoria/e2e/guarda.sh` ou novo checkout do ficheiro.
- **Verificação:** Confirmado em env-auditoria.txt:36 (DADOS_ORIGEM_DIR com o caminho pessoal; as palavras-passe estão como [redigido]). `git grep -c` do identificador de conta dá comandos-executados.md 24 (e não 25), comandos.tsv 11, env-auditoria.txt 1 e c5-completo-concorrente.out 1. 2026-11-08-auditoria-inicial.md não contém o identificador: os 8 caminhos que tem são relativos ou de outras máquinas. O .out é o único ficheiro de texto versionado fora de UTF-8 (0xe1 na posição 6125). `git ls-files --eol` dá «i/lf w/crlf attr/text eol=lf docs/auditoria/e2e/guarda.sh»: o índice está correto, só a cópia de trabalho tem CRLF. São documentos históricos, por isso a anonimização é decisão do utilizador.

### REL1 — Relatório cap. 1 a 5 e cumprimento do enunciado

#### REL1-01

**A Nuna Lie continua a ser a empresa do caso em vez da ZAZA (D-04) nos cap. 1–5, nos resumos e na capa**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** dia. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap1_introducao.md:19`
- **Evidência:** cap1:19 «O caso de estudo é a **Nuna Lie**»; cap1:15 «## 1.2 Caso de estudo: a Nuna Lie e o Visuelle 2.0»; cap1:17 «### A empresa»; cap1:79 «integre fontes heterogéneas da Nuna Lie»; cap2:9 «a hipotética adoção pela Nuna Lie»; cap2:11 «Nenhuma conclusão deste capítulo foi validada pela Nuna Lie»; cap2:127 «sem validação com a Nuna Lie»; cap2:203 «A adoção em produção pela Nuna Lie é plausível»; cap3:19 «usa como caso de estudo a Nuna Lie»; cap4:68 «Não houve entrevistas nem contacto com a Nuna Lie»; cap5:20 «a empresa é o caso de estudo de um cenário académico»; cap5:168 «Não são transações da Nuna Lie»; montagem/01_resumos.md:3 «numa retalhista de moda rápida, a Nuna Lie»; 01_resumos.md:26 «at a fast-fashion retailer, Nuna Lie»; montagem/00_capa.html:4 e montagem/capa.html:6 «Previsão da Procura na Nuna Lie»; indice_proposto.md:36 «1.2 A empresa: Nuna Lie». Podem ficar (origem dos dados): cap1:23, cap1:35, 1.ª frase de cap5:20. Confirmado em ADR-0017:34 («Fica para o relatório») e rastreabilidade.md:25.
- **Impacto:** O enunciado (ponto 1) pede uma «empresa a idealizar»; o relatório apresenta uma marca real como o caso, contra a decisão D-04 aceite e já aplicada no README e no Metabase (contas @zaza.local, coleção ZAZA). Relatório e demonstração ficam incoerentes.
- **Correção:** Reescrever 1.2 como «A ZAZA e os dados da Nuna Lie (Visuelle 2.0)», separando empresa idealizada, marca real e dataset (como em docs/glossario.md). Nas linhas listadas, usar «a ZAZA» onde se fala do caso e manter «a Nuna Lie não foi contactada» onde se fala da origem dos dados. Atualizar o título da capa e os resumos PT/EN. Ao introduzir a ZAZA, explicar a «loja online» do ADR-0017:60, porque os dados só têm lojas físicas (cap4:233).
- **Verificação:** Verifiquei literalmente cap1:15, :19, :79; cap2:9, :11, :127, :203; cap3:19; cap4:68; cap5:20, :168; 01_resumos.md:3 e :26; 00_capa.html:4 e capa.html:6; indice_proposto.md:36. ADR-0017 e rastreabilidade.md:25 confirmam que o relatório é o que falta. Há mais um local: docs/relatorio/montagem/render.py:20, cujo cabeçalho de página no PDF diz «Nuna Lie — Deteção precoce de tendências...». A capa usada pelo render.py é capa.html (render.py:62); a 00_capa.html parece ser uma cópia. Pendente já conhecido.

#### REL1-02

**Falta o número do grupo e os nomes completos; a capa só tem lugar para 4 membros num grupo de 5**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** minutos. (já conhecido antes da auditoria; depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/cap3_planeamento.md:36`
- **Evidência:** cap3:36 «grupo de estudantes do MIA: [nomes dos membros a inserir]»; montagem/capa.html:9–13 e 00_capa.html:7–11 «Grupo n.º [ __ ]» com apenas 4 linhas «[Nome completo] \| [n.º de aluno]»; enunciado §4: «No corpo da mensagem ... deverá constar o número e a constituição do grupo» e assunto obrigatório «(Grupo XX)»; rastreabilidade.md:56 (R3 por fazer).
- **Impacto:** Sem estes dados o relatório e o e-mail de entrega não cumprem o §4 do enunciado; com 4 linhas na capa, um membro do grupo de 5 (exceção autorizada) ficaria de fora.
- **Correção:** Pedir ao utilizador o número do grupo, os 5 nomes completos e os números de aluno; preencher cap3:36 e acrescentar a 5.ª linha às duas capas (capa.html e 00_capa.html, ou só a que montar.py usa) e mencionar a exceção autorizada pelo docente.
- **Verificação:** cap3:36 tem «[nomes dos membros a inserir]». capa.html:9-13 e 00_capa.html:7-11 têm «Grupo n.º [ __ ]» e só 4 linhas «[Nome completo] \| [n.º de aluno]». O grupo tem 5 membros (CLAUDE.md §1). rastreabilidade.md:56 (R3) está «por fazer». A capa que o render.py usa é capa.html (render.py:62), por isso é essa que precisa da 5.ª linha. capa.html:15 ainda diz «Versão consolidada provisória — 01/11/2026». Pendente conhecido; só o utilizador pode dar os dados.

#### REL1-03

**O relatório nunca enquadra o caso em big data (5 V), não caracteriza os cenários aplicacionais nem a velocidade emulada (D-02)**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap1_introducao.md:1`
- **Evidência:** Pesquisa em docs/relatorio por «big data\|velocidade\|variedade\|veracidade\|cenário aplicacional\|micro-lote\|visuelle_dw_demo»: 0 ocorrências nos cap. 1–10 e nos resumos. Enunciado p. 1: «cenário aplicacional, envolvolvendo big data»; p. 2: «Após a identificação e caracterização dos vários cenários aplicacionais». O material existe: docs/enquadramento_5v.md:16–22 (tabela dos 5 V, real vs emulado) e :24–29 (escala 10× e 100×); docs/fase10_microlotes.md §4; src/main_microlotes.py:3 («base de demonstração SEPARADA ... visuelle_dw_demo»); dashboard «Micro-lotes» em src/metabase/dashboards.py:277–291. O âmbito (cap1:98–110) e a arquitetura (cap3:135–161) não referem os micro-lotes. rastreabilidade.md:24 e :26 («em falta: ... secção de cenários aplicacionais»); docs/ideias.md:177 («Falta o texto do cap. 1»).
- **Impacto:** Requisito central do enunciado sem resposta no texto: o júri lê um sistema de «volume moderado» sem a justificação de big data nem os cenários pedidos. A demonstração da velocidade (D-02) e a análise de escalabilidade ficam invisíveis no relatório.
- **Correção:** Acrescentar ao cap. 1 uma secção «Enquadramento de big data» com a tabela dos 5 V de enquadramento_5v.md (números de 10/11, distinguindo real e emulado) e uma secção de cenários aplicacionais (por exemplo: reposição semanal por loja, avaliação de lançamentos aos 14 dias, acompanhamento de tendências por atributo, monitorização da qualidade), cada um ligado a perfis, fontes e RSD. Incluir os micro-lotes no âmbito (1.5), na arquitetura (Tabelas 3.4–3.6, Fig. 3.2) e a escala 10×/100× no cap. 5.
- **Verificação:** Pesquisei, sem distinguir maiúsculas, «big data\|velocidade\|variedade\|veracidade\|cenário(s) aplicaciona(l/is)\|micro-lote\|visuelle_dw_demo\|5 V» em docs/relatorio/cap*.md: 0 ocorrências. O material está pronto em docs/enquadramento_5v.md:16-29, com a tabela dos 5 V e a escala 10×/100×. O âmbito (cap1:98-110) e a arquitetura do cap. 3 (:127-163) não referem a base de demonstração nem os micro-lotes. cap1:109 exclui a «carga em tempo real», mas não diz que a velocidade é emulada. Pendente conhecido.

#### REL1-04

**MongoDB e reviews da Amazon (D-01a) ausentes dos cap. 3 e 5, que afirmam o contrário; P-02 aprovada e não integrada**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** dia. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap5_sistemas_de_dados.md:59`
- **Evidência:** cap5:59 «Não existem fontes semiestruturadas nem não estruturadas»; cap3:161 (não 159, como dizem a lista de pendentes e rastreabilidade.md:28 e :42) «Ficaram de fora, por não haver necessidade concreta: MongoDB, Spark, Kafka». Outras frases afetadas no cap. 3: :129–131 (arquitetura sem MongoDB); Tabela 3.4 :137–141 (sem o serviço mongo_reviews, porta 17017, docker-compose.yml:92–106); Tabela 3.5 :149–150 (sem importar_reviews.py, configurar_mongo.py, src/reviews/ nem a etapa reviews do ETL); :156–159 (tecnologias sem MongoDB 8.0 e pymongo); Tabela 3.6 :175–176 (angariação/integração sem as reviews); Fig. 3.2 (fig3_2_arquitetura_global.mmd sem MongoDB); Fig. 3.3 (fig3_3_processos.mmd:2 «CSV verificados por SHA-256»). No cap. 5: :5–14 (introdução); :20 «cinco ficheiros selecionados»; :22–28; Tabela 5.1 :30–38 (sem as reviews: 1 276 674 reviews de 448 080 produtos, JSONL, enquadramento_5v.md:18); :40 «Todos os ficheiros são **estruturados**»; :125; processos :157–163 sem a opinião online; Tabela 5.4 :187–194 e Tabela 5.6 :230–237 sem dw.fact_opiniao_atributo (12_reviews.sql:78); Fig. 5.2 e 5.3 sem reviews. A classificação aprovada em docs/ideias.md:87–101 (P-02, «Integrar no capítulo 5») não está no capítulo.
- **Impacto:** Os cap. 3 e 5 negam a fonte semiestruturada que o sistema já integra (ADR-0003, ADR-0019) e que responde à exigência de heterogeneidade do enunciado; o entregável 5 («tipos de sistemas de dados») omite o sistema documental.
- **Correção:** No cap. 5: nova linha na Tabela 5.1 para as reviews e metadados (JSONL, MongoDB, período filtrado 2016-11-01 a 2020-02-23); substituir :40 e :59 pela tabela da P-02 (estruturado/semiestruturado/não estruturado pelo modelo de dados); nova secção 5.x «Base documental mongo_reviews» (coleções, chave _id, índices, porque MongoDB, ADR-0019); fact_opiniao_atributo nas Tabelas 5.4 e 5.6. No cap. 3: serviço e porta na Tabela 3.4, componentes na 3.5, tecnologias, Tabela 3.6, Fig. 3.2/3.3, e apagar MongoDB de :161. Corrigir a referência de linha (161) na rastreabilidade.
- **Verificação:** Confirmei cap5:59 «Não existem fontes semiestruturadas nem não estruturadas» e cap5:40 «Todos os ficheiros são **estruturados**». A frase do MongoDB está mesmo em cap3:161, não em :159 como dizem a rastreabilidade e a lista de pendentes. A Tabela 3.4 (:137-141) não tem o serviço mongo_reviews (docker-compose.yml:92-104, porta 17017). A Tabela 3.5 e as tecnologias (:155-159) não referem MongoDB nem pymongo. A Tabela 5.1 (:30-38) só tem os 5 CSV. A Tabela 5.4 (:187-194) e a 5.6 (:230-237) não têm fact_opiniao_atributo, que existe em 12_reviews.sql:78. fig3_3_processos.mmd:2 só mostra os CSV. Pendente conhecido; as frases enumeradas estão certas.

#### REL1-05

**Cap. 1, 2, 4 e resumos também contradizem a D-01a: declaram só dados estruturados e excluem os não estruturados**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap1_introducao.md:103`
- **Evidência:** cap1:103 «dados estruturados: o Google Trends cumpre o requisito de fonte de natureza distinta ... não pelo formato»; cap1:108 «**imagens, meteorologia e dados não estruturados;**» (excluídos), contra ADR-0003:23 «O texto livre dos produtos da Amazon ... é a parte não estruturada»; cap1:34 «Este trabalho usa **cinco ficheiros**»; cap1:36 e :101; cap1:79 «e uma fonte externa»; Tabela 1.1 :90 (só O4, Google Trends; nenhum objetivo para as reviews nem para a velocidade); cap2:35 «duas instâncias de PostgreSQL e o Metabase»; Tabela 2.1 :21–29 sem MongoDB 8.0, pymongo (Apache-2.0, metadados do pacote) e ruff (MIT), todos em requirements.txt; Tabela 2.2 :58 «sim, mas só 96 séries do Google Trends»; Tabela 2.5 :180–187 sem o resultado negativo das reviews; cap3:38 (fornecedores de dados sem os autores do Amazon Reviews 2023); cap4:84 e :156 «Q01–Q10» (existem Q11–Q13, 12_reviews.sql:14–20); cap4:158 RC3 sem o manifesto das reviews (ADR-0014:15); Tabela 4.8 :188–189 sem importar_reviews e a etapa reviews; Tabela 4.11 :244 (Marketing e CRM sem a opinião online); 01_resumos.md:6–8 e :29–31 (só quatro ficheiros e o Google Trends), palavras-chave :22 e :45.
- **Impacto:** Mesmo depois de corrigidos os cap. 3 e 5 (REL1-04), o cap. 1 continuaria a dizer que o projeto não tem dados não estruturados, e o resumo descreveria um sistema sem a segunda fonte externa: o júri leria que o requisito de heterogeneidade não foi cumprido.
- **Correção:** Fazer as alterações propostas, com um ajuste em cap1:103/:108. Classificar as fontes como na P-02 e no ADR-0003: os CSV são estruturados, as reviews em JSONL são semiestruturadas e o texto livre dos produtos é não estruturado, tratado só por pesquisa de termos. Passar para os excluídos apenas as imagens, a meteorologia e a análise do texto das reviews (sentimento ou modelos de linguagem). Nos resumos, acrescentar o MongoDB e as reviews com o resultado negativo.
- **Verificação:** Confirmei cap1:34 «cinco ficheiros», :79, :101, :103 («não pelo formato») e :108 («imagens, meteorologia e dados não estruturados», na lista de excluídos). A Tabela 1.1 tem só O4 para o Google Trends. cap2:35 diz «duas instâncias de PostgreSQL e o Metabase». A Tabela 2.1 não tem MongoDB, pymongo nem ruff, que estão em requirements.txt:12 e :27. A Tabela 2.2 (:58) e a 2.5 não referem as reviews. Em cap4:84 e :156 aparece «Q01–Q10», mas Q11-Q13 existem (12_reviews.sql:15-19). 01_resumos.md:6-8 e :29-31 falam de quatro ficheiros e do Google Trends. Em toda a pasta docs/relatorio não há nenhuma ocorrência de «Amazon». Corrijo um pormenor da proposta: segundo ADR-0003:23, a parte não estruturada é o texto livre dos produtos, tratado por pesquisa de termos. O texto das reviews está guardado mas não é analisado (enquadramento_5v.md:20). A reescrita de cap1:108 deve dizer isto e não declarar «dados não estruturados analisados».

#### REL1-06

**A análise legal (2.4) ignora as reviews: licença não declarada, citação obrigatória em falta e user_id pseudonimizado guardado no MongoDB e na raw**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap2_viabilidade.md:161`
- **Evidência:** cap2:161–164 «Licença e condições de acesso aos dados» só trata o Visuelle 2.0 e o Google Trends; ADR-0019:72 «licença não declarada pelos autores, por isso uso académico, citação e nenhuma redistribuição» e :149 Hou et al. (2024); bibliografia.md não contém Hou et al. (2024) (lista :5–41). Identificador do autor da review: src/bootstrap/importar_reviews.py:6 «_id = "user_id\|parent_asin\|timestamp"» e 12_reviews.sql:34–35 «review_id = _id no MongoDB (user_id\|parent_asin\|timestamp)»; docs/ideias.md:114 «raw.reviews_amazon: o user_id da Amazon dentro do review_id, em 1,28 M de linhas (269 MB)». O cap. 2 só discute o cliente dos talões (:133–142, Tabela 2.4 :150–155), tal como o RC8 (cap4:163) e a privacidade no cap. 5 (:218–222). A Tabela 2.4 :154 diz «política de retenção» sem citar a proposta P-03 (ideias.md:105–158).
- **Impacto:** Incoerência de critério: o projeto trata o cliente_id dos talões como dado pessoal pseudonimizado, mas guarda outro identificador persistente de pessoas (1,28 M de linhas) sem o declarar. A fonte usada não é citada, apesar de a citação ser a condição de uso assumida no ADR-0019. Um júri atento à proteção de dados apanha-o.
- **Correção:** Em 2.4: acrescentar as reviews (Hou et al., 2024; licença não declarada; uso académico sem redistribuição; ficheiros fora do Git) e o user_id como identificador pseudonimizado de terceiros (onde está: MongoDB _id e raw.reviews_amazon; não chega ao dw nem ao Metabase). Na Tabela 2.4, citar a P-03 como proposta de retenção e eliminação. Atualizar RC8 (cap4:163) e cap5:218–222. Acrescentar Hou et al. (2024) à bibliografia (APA 7) e à tabela de correspondência citações→referências.
- **Verificação:** cap2:161-164 só trata o Visuelle 2.0 e o Google Trends. ADR-0019:72 e :99 põem como condições de uso a citação de Hou et al. (2024) e a não redistribuição. Em docs/relatorio há 0 ocorrências de «Hou» e de «Amazon», incluindo a bibliografia. O user_id está no _id do MongoDB (importar_reviews.py:6 e :52) e no review_id de raw.reviews_amazon (12_reviews.sql:35). docs/ideias.md:114 e :145 já o tratam como dado a apagar a pedido. O cap. 2 (:133-155), o RC8 (cap4:163) e cap5:218-222 só tratam o cliente_id dos talões.

#### REL1-07

**Resumo e cap. 3 dizem que o Metabase não foi recriado num ambiente isolado; o cap. 2, a Tabela 3.7 e o RM1 dizem que foi (correção C2c-01 incompleta)**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/01_resumos.md:18`
- **Evidência:** 01_resumos.md:18 «O Metabase não foi recriado num ambiente isolado.» e :41 «The Metabase instance was not recreated in an isolated environment.»; cap3:123 «A recriação do Metabase num ambiente isolado não foi feita.»; indice_proposto.md:172 «Metabase isolado por fazer». Em sentido contrário: cap2:63 «Também foi recriado do zero, a partir dos scripts e incluindo o Metabase, num ambiente isolado»; cap3:200 «sistema completo, incluindo o Metabase, recriado num clone limpo em Windows ... (auditoria de 07–08/11/2026)»; cap4:170 (RM1 implementado). Fora desta dimensão, com o mesmo erro: cap8:10, cap9:169, cap10:25 e :64. docs/ideias.md:201 dá a correção como feita «nos cap. 2, 3, 4, 8 e 9».
- **Impacto:** O resumo, que é o primeiro texto lido, contradiz o corpo num resultado de validação; o cap. 3 contradiz-se a si próprio (:123 vs :200). Põe em causa a credibilidade da secção de reprodutibilidade.
- **Correção:** Substituir cap3:123 por uma frase coerente com a Tabela 3.7 (recriado na auditoria de 07–08/11/2026, clone limpo em Windows, stack isolada, 12/12 verificações) e reescrever 01_resumos.md:18 e :41 no mesmo sentido; marcar indice_proposto.md:172 como ultrapassado. Corrigir também cap8:10, cap9:169 e cap10:25/:64.
- **Verificação:** Confirmei 01_resumos.md:18 e :41, cap3:123 «A recriação do Metabase num ambiente isolado não foi feita.» e indice_proposto.md:172. Dizem o contrário cap2:63, cap3:200 (Tabela 3.7, «cumprido») e cap4:170 (RM1). O cap. 3 contradiz-se a si próprio, entre :123 e :200. Há mais um local fora desta dimensão com o mesmo erro: anexos/00_indice_anexos.md:14, «(em Linux, sem Metabase isolado)». Mantenho alto porque o resumo nega um resultado de validação de um requisito Must (RM1) que o corpo dá como cumprido.

#### REL1-08

**O caso não é justificado face às alternativas avaliadas, como pede o enunciado**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap1_introducao.md:15`
- **Evidência:** Enunciado p. 2: «O caso de aplicação deverá ser proposto e justificado por cada grupo»; cap3:46 só diz «escolha do conjunto de dados, entre várias alternativas»; o cap. 1 (1.1–1.3) motiva o problema mas não diz porque este caso e não outro. As alternativas estão em docs/registo_progresso.md:27 «Avaliadas alternativas (REES46 cosméticos e multicategoria, Olist, H&M, M5)». rastreabilidade.md:26 regista o mesmo como «em falta» (C1-09).
- **Impacto:** Requisito explícito do enunciado só parcialmente respondido; pergunta previsível na defesa («porquê o Visuelle?»).
- **Correção:** Acrescentar ao cap. 1 (1.2 ou nova 1.3) uma tabela curta com as alternativas (REES46, Olist, H&M, M5, Visuelle 2.0) e os critérios usados (domínio de retalho especializado, vendas por produto e loja, fonte externa associada, ciclo de vida de produtos novos, condições de acesso), com a razão da escolha.
- **Verificação:** Nos cap. 1 e 3 não há nenhuma ocorrência de REES46, Olist, H&M ou M5. cap3:46 diz só «entre várias alternativas». As alternativas estão em docs/registo_progresso.md:27 e a lacuna já estava registada em rastreabilidade.md:26 (C1-09) e na auditoria de 08/11 (:447, :1009), que propõe os critérios. Não está na lista de pendentes conhecidos.

#### REL1-09

**Estrutura e volumes do DW desatualizados: 48 tabelas, 7 factos, 9 vistas, 15 objetos do Metabase, scripts 01–15, Q01–Q13 e 2,3 GB**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap5_sistemas_de_dados.md:139`
- **Evidência:** cap5:139 «5 dimensões, 6 factos, 7 vistas»; :137 raw «9 tabelas» e «cerca de 680 MB»; :138 stg «6 tabelas»; :140 ml sem comparacao_reviews, antecedencia_deteccao, curva_espera_deteccao e persistencia_alertas (12_reviews.sql:121, 13_avaliacao_alertas.sql:14–44); :141 «regra_qualidade (Q01–Q10)»; :149 «só a 14 objetos (I68)»; :180 Figura 5.3 «(5 dimensões e 6 factos)»; :275 «O esquema `dw` contém sete vistas»; :321 «39 tabelas e 7 vistas, 1,8 GB»; :331 «database/dw/01–11_*.sql»; cap2:39 «39 tabelas e 7 vistas, cerca de 1,8 GB»; cap3:163 «o DW cerca de 1,8 GB»; fig5_2_camadas.mmd:15 «5 dimensões · 6 factos<br/>7 vistas». Código: criar_dw.py:25–28 aplica 01–15; contagem dos CREATE TABLE nos scripts = 48 (ctl 8, raw 11, stg 8, dw 12, ml 9) e 9 vistas (vw_opiniao_atributo e vw_loja_semana novas); src/metabase/__init__.py:29–35 tem 15 objetos; verificar_fase7.py:42–43 espera 8 vistas sem a das reviews. enquadramento_5v.md:18 «DW principal: 2,3 GB, dos quais 1,2 GB na camada raw».
- **Impacto:** Números do capítulo de sistemas de dados não batem com o código nem com o documento dos 5 V; um júri que abra o pgAdmin ou o Anexo A vê outra estrutura.
- **Correção:** Atualizar a Tabela 5.3 (raw 11, stg 8, dw 5 dimensões + 7 factos + 9 vistas, ml 9 tabelas, Q01–Q13), :149 e :275 (15 objetos; 9 vistas, com vw_loja_semana e vw_opiniao_atributo), :321/:331, cap2:39 e cap3:163 com volumes medidos de novo (ou os de 10/11 com data), e regenerar as Figuras 5.2 e 5.3 (contar de novo as chaves estrangeiras de :180). Indicar que a raw cresce a cada execução (P-03).
- **Verificação:** Contei os CREATE TABLE e CREATE VIEW em database/dw/*.sql e criar_dw.py:33. ctl tem 8 tabelas: execucao, watermark, erro, regra_qualidade, quarentena, quarentena_detecao, ficheiro_externo e script_sql. raw tem 11, com reviews_amazon e produtos_amazon. stg tem 8, com produtos_amazon e opiniao_atributo. dw tem 5 dimensões e 7 factos, com fact_opiniao_atributo. ml tem 9 tabelas. Ao todo são 48 tabelas e 9 vistas (vw_opiniao_atributo e vw_loja_semana são novas). criar_dw.py:25-28 aplica os scripts 01 a 15. OBJETOS_LEITURA (src/metabase/__init__.py:29-35) tem 15 objetos. enquadramento_5v.md:18 dá 2,3 GB, dos quais 1,2 GB na raw. Os números de cap5:137-141, :149, :180, :275, :321 e :331, cap2:39 e cap3:163 estão todos desatualizados.

#### REL1-10

**D-12 refletida só em parte: Tabela 4.13 sem RSD7, 43 em vez de 47 cartões, 14 em vez de 15 objetos e «sem análise por loja»**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap4_requisitos.md:269`
- **Evidência:** Tabela 4.13 (cap4:273–280) só tem RSD1–RSD6, apesar de cap4:116 «Cada RSD corresponde a um dashboard»; falta RSD7 \| 7 (4 cartões) \| dw.vw_loja_semana (dashboards.py:245–255). cap4:147 RO5 «os 43 cartões»; cap3:152 «43 consultas SQL»; o código tem 47 (verificar_fase7.py:70; cap3:198 já diz 47). cap4:161 RC6 «(14 objetos)», cap2:151 «SELECT em 14 objetos», cap5:149 — são 15 (src/metabase/__init__.py:34 vw_loja_semana). cap1:107 exclui «análises por loja ou região» e cap2:56 «sem análise por loja ou região», contra cap4:132 «A análise por loja individual passou a RSD7». cap2:152 põe «controlo de acessos por perfil» como proposta para produção, mas o RO8 está implementado (cap4:150). Tabela 4.11 :242–243 (logística e rede de lojas) não refere o dashboard 7. cap4:282 só fala das vistas sobre ml e ctl, mas vw_loja_semana lê fact_compra e dim_loja, que o papel não lê. 01_resumos.md:10 «seis dashboards» e :33 «six read-only Metabase dashboards»; fig3_3_processos.mmd:6 «6 dashboards (RSD1–RSD6)».
- **Impacto:** Contradições visíveis entre capítulos e com o código sobre um requisito acrescentado pela auditoria; a matriz de rastreabilidade RSD→teste fica incompleta.
- **Correção:** Acrescentar a linha RSD7 à Tabela 4.13 (origem: vw_loja_semana; testes: consulta com dados, test_cada_perfil_ve_so_os_seus_dashboards); 47 em cap3:152 e cap4:147; 15 objetos em cap2:151, cap4:161 e cap5:149; reescrever cap1:107 e cap2:56 («sem análise por região ou tipo de loja; por loja, só o RSD7»); mover «controlo de acessos por perfil» para a coluna «implementado» em cap2:152; dashboard 7 na Tabela 4.11; generalizar cap4:282; «sete dashboards» nos resumos; regenerar a Fig. 3.3.
- **Verificação:** A Tabela 4.13 (cap4:273-280) acaba no RSD6, embora cap4:116 diga «Cada RSD corresponde a um dashboard». verificar_fase7.py:70 e :91 esperam 47 cartões; cap3:152 e cap4:147 dizem 43. OBJETOS_LEITURA tem 15 objetos; cap2:151, cap4:161 e cap5:149 dizem 14. cap1:107 e cap2:56 excluem a análise por loja, contra cap4:132 e o RSD7. cap2:152 apresenta «controlo de acessos por perfil» como proposta, mas o RO8 está implementado (cap4:150). Fora desta dimensão, com o mesmo erro: fig7_1_fluxo_analitico.mmd:19 («6 dashboards RSD1–RSD6»), anexos/I_inventario_scripts.md:67 («6 dashboards») e src/utils/verificar_fase7.py:5 (docstring «6 dashboards»).

#### REL1-11

**Os cap. 2, 3 e 4 ainda contam 201 testes; hoje há 314 (303 na bateria rápida, 107 unitários, 6 lento, 5 completo)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/cap4_requisitos.md:173`
- **Evidência:** cap2:43 «201 testes aprovados em 20 min 38 s»; cap2:197 «201 testes aprovados»; cap3:113 «201 passed (31/10/2026)»; cap3:199 «201 passed, 0 falhas. Os 2 testes `lento` e os 5 `completo`»; cap4:173 RM4 «201 testes aprovados». pytest --collect-only (10/12): 314 recolhidos; -m unitario 107; -m lento 6; -m completo 5; -m «not lento and not completo» 303. Última bateria rápida completa registada: docs/diario.md:415 «297 passed e 11 desmarcados ... em 2 015 s», antes dos 6 testes unitários da D-04 (diario.md:458). Não incluído na lista de pendentes (que só refere o Anexo E e as Tabelas 8.4/8.5).
- **Impacto:** O número de testes é uma evidência citada em três capítulos e na defesa; 201 contra 314 é uma incoerência fácil de detetar (o README e a CI mostram o número atual).
- **Correção:** Correr a bateria rápida completa (303) e os testes lento/completo com o Docker ligado, antes da etiqueta v0.9 (13/12), e usar esse resultado com data em cap2:43/:197, cap3:113/:199 e cap4:173 (e no cap. 8/Anexo E). Se não houver nova execução, citar a de diario.md:415 com a ressalva dos 6 unitários posteriores.
- **Verificação:** Corri pytest --collect-only (só de leitura): 314 testes recolhidos; 303 com -m "not lento and not completo"; 6 com -m lento. cap2:43 e :197, cap3:113 e :199 e cap4:173 dizem 201. cap3:199 diz também «Os 2 testes `lento`», mas hoje são 6. A decisão de correr de novo a bateria com o Docker ligado é do utilizador (Docker em pausa).

#### REL1-12

**A Figura 3.2 mostra as portas antigas (:5434, :5433, :3000), contra a Tabela 3.4 e a D-07**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/figuras/fig3_2_arquitetura_global.mmd:14`
- **Evidência:** fig3_2_arquitetura_global.mmd:14 «PostgreSQL 16 · :5434», :15 «PostgreSQL 16 · :5433», :16 «Metabase v0.58.38 · :3000» (igual no PNG). cap3:139–141 (Tabela 3.4) «15434», «15433», «13000»; docker-compose.yml:34, :54, :84; docker-compose.yml:15–16 e cap3:143: as portas ficam fora das dos laboratórios (5432 e 5433).
- **Impacto:** A figura da arquitetura global contradiz a tabela ao lado e mostra a porta 5433, precisamente a que a D-07 evitou; quem seguir a figura não liga às bases.
- **Correção:** Regenerar a Fig. 3.2 com 15434/15433/13000 (e 17017 do MongoDB, e a base visuelle_dw_demo, ver REL1-03/REL1-04), ou retirar as portas da figura e remeter para a Tabela 3.4.
- **Verificação:** Confirmei no ficheiro de origem: fig3_2_arquitetura_global.mmd:14-16 mostra «:5434», «:5433» e «:3000». A Tabela 3.4 (cap3:139-141) e docker-compose.yml:34, :54 e :84 usam 15434, 15433 e 13000. Não abri o PNG, mas a figura é gerada a partir do .mmd. A figura também não mostra o MongoDB.

#### REL1-13

**Planeamento e cronograma param a 31/10: faltam as Fases 9 e 10, a auditoria de 08/11, as decisões D-01–D-14, os ADR e o calendário de dezembro**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap3_planeamento.md:117`
- **Evidência:** Tabela 3.2 (cap3:73–83) e Tabela 3.3 (:103–113) só têm as Fases 0–8; existem docs/fase9_reviews.md e docs/fase10_microlotes.md. cap3:120 «Os Capítulos 1 a 10 estão escritos e aprovados pelo grupo (31/10/2026)»; :125 «As datas destas tarefas serão definidas pelo grupo», mas há datas (docs/ideias.md:186 etiqueta v0.9 a 13/12; :189 ensaios de 7 a 18/12; rastreabilidade.md:55 envio a 19/12). :61 só descreve «D1–D10 ... C1–C3 ... I1–I75», sem a auditoria de 08/11, as decisões D-01–D-14 nem os ADR-0001–0020, que o próprio capítulo usa em :143 («decisão D-07, ADR-0015») e :198 («D-12»). :59 «decisões em docs/decisoes.md». Título da Tabela 3.7 (:187) «estado a 31/10/2026», mas a tabela inclui a auditoria de 07–08/11 (:200) e a D-12 de 10/11 (:198). O fluxo de trabalho por ramos, PR e CI (D-08, D-11) não aparece na metodologia (3.2).
- **Impacto:** O entregável 3 (plano de execução) descreve um projeto que acabou a 31/10, enquanto o sistema e os outros capítulos mostram trabalho posterior; a numeração D-07/D-12 aparece sem ter sido apresentada e confunde-se com D1–D10.
- **Correção:** Acrescentar à Tabela 3.2/3.3 e à Fig. 3.1 a auditoria (07–08/11), a Fase 9 (reviews, 09–10/11), a Fase 10 (micro-lotes, 10/11) e as decisões D-01–D-14; reescrever 3.3 «Trabalho por concluir» com o calendário real (v0.9, ensaios, envio); explicar em 3.2 as três séries de decisões (D/C/I iniciais, D-01–D-14 da auditoria, ADR) e o fluxo com PR e CI; corrigir a data do título da Tabela 3.7.
- **Verificação:** As Tabelas 3.2 (cap3:73-83) e 3.3 (:103-113) só vão até à Fase 8. cap3:120 diz «Capítulos 1 a 10 estão escritos e aprovados (31/10/2026)» e :125 «As datas destas tarefas serão definidas pelo grupo». cap3:61 só apresenta as séries D1–D10, C1–C3 e I1–I75, mas :143 usa «D-07, ADR-0015» e :198 usa «D-12». O título da Tabela 3.7 (:187) diz «estado a 31/10/2026», mas a tabela inclui factos de 07-08/11 e de 10/11.

#### REL1-14

**Áreas operacionais sem a integração no modelo global do sistema de informação da organização**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap4_requisitos.md:237`
- **Evidência:** Enunciado p. 3: avaliar «de que forma é que se poderão integrar no modelo global do sistema de informação da organização em causa». A Tabela 4.11 (cap4:239–246) tem a coluna «Integração no sistema», que descreve só o que este sistema de dados já fornece ou não (ex.: «existe: `dim_produto`, `dim_atributo`, dashboards 1 e 2»); não há referência aos sistemas da organização (vendas/POS, CRM e fidelização, logística, loja online) nem aos fluxos entre eles. rastreabilidade.md:33 «parcial: falta a integração no modelo global do SI (C1-04)».
- **Impacto:** Parte explícita do enunciado respondida só pelo lado do sistema de dados; o júri pode considerar a análise das áreas operacionais incompleta.
- **Correção:** Acrescentar à secção 4.8 uma figura ou tabela do SI da ZAZA (sistemas de origem por área: POS, fidelização/CRM, ERP de compras e reposição, loja online; fontes externas) com as setas para o sistema de dados (origem simulada, ETL, DW, MongoDB, Metabase) e o que cada área recebe de volta (dashboards por perfil).
- **Verificação:** Na Tabela 4.11 (cap4:239-246), a coluna «Integração no sistema» só diz o que este sistema fornece ou o que lhe falta. Não descreve os sistemas da organização (POS, CRM, ERP, loja online) nem os fluxos entre eles e o sistema de dados. rastreabilidade.md:33 regista o ponto como «parcial (C1-04)». Não reli o PDF do enunciado; a citação vem da rastreabilidade e da auditoria de 08/11.

#### REL1-15

**Os resumos omitem os resultados acrescentados depois de 31/10 e o abstract afirma mais do que o resumo em português**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** horas.
- **Local:** `docs/relatorio/montagem/01_resumos.md:12`
- **Evidência:** 01_resumos.md:12–16 (Resultados) sem a antecedência da deteção (o M2 equivale a 17 dias de vendas, docs/ideias.md:178, D-03), sem o resultado negativo das reviews (enquadramento_5v.md:22) e sem os micro-lotes (uma semana em ≈ 93 s, ideias.md:177); :36 «consistently improve the detection» contra :13 «melhoram a deteção», quando :16/:39 dizem que não há validação independente. Restantes problemas do resumo agrupados noutros achados: Nuna Lie (REL1-01), seis dashboards (REL1-10), Metabase isolado (REL1-07), fontes (REL1-05).
- **Impacto:** O resumo é o texto que o júri lê primeiro; sem os resultados novos subvaloriza o trabalho, e «consistently» é uma afirmação mais forte do que a evidência (origens de 2019 não independentes).
- **Correção:** Harmonizar os dois resumos: escrever «nos quatro cortes de 2019» em português ou retirar «consistently» do inglês. Acrescentar os resultados novos ao reescrever os resumos depois de corrigidos os cap. 1, 3, 5 e 7.
- **Verificação:** É verdade que os resultados de 01_resumos.md:12-16 não incluem a antecedência de 17 dias, o resultado negativo das reviews nem os micro-lotes. Estas omissões vêm, porém, dos achados REL1-03 e REL1-05 e resolvem-se com eles. A acusação de exagero no «consistently» (:36) é fraca: a Tabela 3.7 (cap3:196) diz «M2 melhor do que M0 nos 4 cortes de 2019», e o mesmo parágrafo do abstract (:39) ressalva que não há validação independente. O problema real é só a diferença entre a versão inglesa e a portuguesa (:13 diz apenas «melhoram»).

#### REL1-16

**Uso de «garantir» e «assegurar» nos cap. 1 e 5, contra a regra de escrita**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap5_sistemas_de_dados.md:267`
- **Evidência:** cap1:68 «Também é preciso garantir que nenhum modelo usa informação»; cap5:214 «o que assegura que "categoria · *long dress*" tem o mesmo significado»; cap5:267 «Uma restrição `CHECK` garante que exatamente uma das duas chaves». Fora desta dimensão: cap6:91, :235, :244, :250, :306; cap7:15, :95.
- **Impacto:** Viola a convenção de escrita académica do projeto (CLAUDE.md §9).
- **Correção:** cap1:68 «Também é preciso impedir que algum modelo use informação...»; cap5:214 «o que faz com que ... tenha o mesmo significado»; cap5:267 «Uma restrição `CHECK` obriga a que exatamente uma das duas chaves seja...».
- **Verificação:** Confirmei cap1:68 «garantir», cap5:214 «assegura» e cap5:267 «garante». Isto viola CLAUDE.md §9. Não verifiquei as ocorrências citadas nos cap. 6 e 7.

#### REL1-17

**Lista de siglas incompleta e com designações diferentes das do cap. 3**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/02_siglas.md:13`
- **Evidência:** Usadas nos capítulos e ausentes da lista: ADR (cap3:143, cap4:64, :83), D-01–D-14 (cap3:143 «D-07», cap4:112 «D-12»), OLTP (cap5:121, :291), MIA (cap3:36), PL01–PL05 (cap4:72, cap5:78), sMAPE e RMSE (cap7:265–266, D-09); a acrescentar com as reviews: JSON/JSONL, NoSQL. 02_siglas.md:29 «Q01–Q10» (são Q01–Q13); :9 «C1–C3 \| cuidados metodológicos» contra cap3:61 «C1–C3 (critérios transversais...)»; :13 «D1–D10 \| decisões de arquitetura» contra cap3:61 «D1–D10 (iniciais)».
- **Impacto:** Siglas sem definição e duas séries de decisões (D1 e D-01) que o leitor pode confundir.
- **Correção:** Acrescentar ADR, D-01–D-14 («decisões da auditoria de 2026-11-08»), OLTP, MIA, PL01–PL05, sMAPE, RMSE, JSON/JSONL e NoSQL; mudar para Q01–Q13; usar o mesmo nome para C1–C3 e D1–D10 no cap. 3 e na lista.
- **Verificação:** 02_siglas.md não tem ADR, D-01–D-14, OLTP (usada em cap5:121 e :291), MIA (cap3:36), PL01–PL05, sMAPE nem RMSE. :29 diz «Q01–Q10», mas as regras vão até Q13 (12_reviews.sql:15-19). :9 e :13 descrevem C1–C3 e D1–D10 de maneira diferente de cap3:61.

#### REL1-18

**A rastreabilidade, que guia as correções, tem números e referências desatualizados**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/rastreabilidade.md:9`
- **Evidência:** rastreabilidade.md:9 «Os 32 requisitos do sistema» (cap4:252 e Tabela 4.12: 33); :33 «Tabela 4.9: 6 áreas» (as áreas são a Tabela 4.11; a 4.9 é a matriz perfil × processo); :27 «`database/dw/01–12`» (existem 01–15, criar_dw.py:25–28); :28 e :42 «cap. 3 (l. 159)» (a frase está em cap3:161); :47 «bateria rápida 224 passed» e «101 unitários» (hoje 297 na última bateria completa, diario.md:415, e 107 unitários); :11 «Estado a 2026-11-11».
- **Impacto:** Quem corrigir o relatório a partir desta tabela procura a tabela e a linha erradas e copia números antigos.
- **Correção:** Atualizar os números e as referências indicadas e a data do estado; manter a regra de atualizar a rastreabilidade em cada PR.
- **Verificação:** rastreabilidade.md:9 diz 32 requisitos, mas a Tabela 4.12 (cap4:252, :262) tem 33. :33 diz «Tabela 4.9: 6 áreas», mas as áreas são a Tabela 4.11 (cap4:237). :27 refere 01–12, mas existem os scripts 01 a 15. :28 e :42 indicam «l. 159», mas a frase está em cap3:161. :47 diz «224 passed» e «101 unitários». :11 diz «Estado a 2026-11-11». É um documento atual, não histórico.

#### REL1-19

**O índice proposto está desatualizado e contradiz a estrutura atual (anexos, RSD, dashboards, fontes)**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/indice_proposto.md:200`
- **Evidência:** indice_proposto.md:200–207 lista 7 anexos A–G com outras letras (D = resultados, G = guia), contra cap1:127–136 e anexos/00_indice_anexos.md (9 anexos A–I, D = BPMN); :75 e :82 «RSD1–RSD6»; :145 «6 dashboards (um por RSD)»; :154 «Capturas dos 6 dashboards»; :62 «2 PostgreSQL + Metabase»; :39 e :188 só dados estruturados; :172 «Metabase isolado por fazer»; :19–23 fontes de verdade sem os ADR; :36 Nuna Lie. Não consta da lista de documentos históricos.
- **Impacto:** Documento de trabalho que pode ser usado na montagem final com o modelo do docente e reintroduzir a estrutura antiga.
- **Correção:** Decidir se passa a histórico (aviso no topo, como em proposta_tecnica.md) ou se é atualizado para a estrutura final (anexos A–I, RSD1–RSD7, sete dashboards, MongoDB, ADR como fonte de verdade).
- **Verificação:** indice_proposto.md:200-207 tem 7 anexos A–G com letras diferentes (D = resultados, G = guia), contra a lista A–I de cap1:127-136. :36 mantém a Nuna Lie, :39 exclui os dados não estruturados, :75, :82 e :145 falam de RSD1–RSD6 e de 6 dashboards, e :172 diz «Metabase isolado por fazer». :19-23 lista as fontes de verdade sem os ADR. Não está na lista de documentos históricos.

#### REL1-20

**O relatório consolidado é de 01/11 e não reflete nenhuma alteração posterior aos capítulos**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/relatorio_consolidado.md:346`
- **Evidência:** git log: último commit de relatorio_consolidado.md é 2641f0f (2026-11-01); cap4 mudou em 93bd9fb (2026-11-10). relatorio_consolidado.md:346 «Capítulo 4 (Tabela 4.1)» para os perfis (hoje Tabela 4.3); :862 «estado dos 32 requisitos»; :660 «Metabase não recriado ... \| parcial»; sem «Plano de levantamento de requisitos do sistema», RSD7 nem ZAZA (0 ocorrências). O mesmo em relatorio_consolidado_docx.md.
- **Impacto:** Quem rever ou exportar a partir do consolidado lê a versão antiga; a origem do achado «32 requisitos» da rastreabilidade é este ficheiro.
- **Correção:** Regenerar com montagem/montar.py depois das correções e antes de qualquer exportação; não rever o texto no consolidado.
- **Verificação:** git log: o último commit de relatorio_consolidado.md é 2641f0f, de 2026-11-01; o de cap4 e cap3 é 93bd9fb, de 2026-11-10. :346 diz «Capítulo 4 (Tabela 4.1)» e :862 «estado dos 32 requisitos». O consolidado mantém textos já corrigidos nos capítulos, como :2431 «Reprodução do sistema completo, com um Metabase isolado \| **por validar**». Basta regenerá-lo com montar.py.

#### REL1-21

**Cap. 2 diz que os 5 355 produtos com atributos «não se confundem» com os 5 355 do artigo; o cap. 1 diz que coincidem**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap2_viabilidade.md:57`
- **Evidência:** cap2:57 «restam 5 355 com atributos. Esta contagem vem dos ficheiros e não se confunde com os 5 355 produtos referidos no artigo (Capítulo 1)»; cap1:50 «Nos ficheiros, os números do artigo coincidem com os do relatório de vendas: 110 lojas e 5 355 produtos com atributos».
- **Impacto:** Frase confusa sobre o volume do dataset, num ponto em que o júri pode comparar com o artigo.
- **Correção:** Em cap2:57: «restam 5 355 com atributos, o mesmo número do artigo (Capítulo 1); os 222 restantes só aparecem nos talões».
- **Verificação:** cap2:57 diz «não se confunde com os 5 355 produtos referidos no artigo», mas cap1:50 diz «os números do artigo coincidem com os do relatório de vendas: 110 lojas e 5 355 produtos com atributos». As duas frases contradizem-se.

#### REL1-22

**RM9 (guardar o modelo treinado) continua «não implementado»; a implementação só foi oferecida**

- **Severidade:** Cosmético (o revisor propôs baixo). **Veredicto:** confirmado. **Esforço:** minutos. (já conhecido antes da auditoria; depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/cap4_requisitos.md:178`
- **Evidência:** cap4:178 «RM9 \| Guardar e versionar os modelos treinados (artefactos) \| Could \| **não implementado**»; cap2:68 «versionamento dos modelos treinados (RM9)»; cap2:197; repositório: só modelos/.gitkeep (git ls-files) e README.md:64 «reservada». O texto é coerente com o código hoje.
- **Impacto:** Nenhum enquanto não houver decisão; se o M2 passar a ser guardado, cap2:68/:197, cap4:178, a Tabela 4.12 (:261, 6 → 7 implementados) e o cap. 9 têm de mudar em conjunto.
- **Correção:** Pedir a decisão ao utilizador antes da v0.9 (13/12); se for aprovado, atualizar as linhas indicadas e a Tabela 4.12.
- **Verificação:** O texto está hoje coerente com o código: git ls-files modelos só devolve modelos/.gitkeep, e README.md:64 diz «reservada». Não há defeito a corrigir enquanto não houver decisão. Fica só como lembrete das linhas a mudar em conjunto se o RM9 for aprovado: cap2:68 e :197, cap4:178 e a Tabela 4.12 (:261-262). Pendente conhecido; depende do utilizador.

#### REL1-23

**Duas tabelas sem número nem título nos cap. 4 e 5**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap4_requisitos.md:79`
- **Evidência:** cap4:79 tabela «\| Elemento \| Quando foi definido \| Documento \|» sem legenda; cap5:262 tabela «\| Nível \| Chaves \| Medida \| Horizonte \|» sem legenda. Todas as outras tabelas dos cap. 1–5 estão numeradas em sequência (verificado).
- **Impacto:** Os índices de tabelas gerados pelo modelo do docente ficam incompletos.
- **Correção:** Dar-lhes número e título (por exemplo, Tabela 4.3a ou renumerar; Tabela 5.7 e renumerar a atual 5.7 para 5.8) quando se aplicar o modelo.
- **Verificação:** cap4:79 (tabela «Elemento \| Quando foi definido \| Documento», sob o título «### Momento em que foram definidos») e cap5:262 (tabela «Nível \| Chaves \| Medida \| Horizonte») não têm legenda numerada. As tabelas vizinhas estão numeradas (4.3 e seguintes; 5.6 e 5.7 em :228 e :287).

### REL2 — Relatório cap. 6 a 10, anexos e montagem

#### REL2-01

**Cap. 10, cap. 9, cap. 8 (início), Resumo e índice dos anexos ainda dizem que o Metabase não foi recriado num ambiente isolado (RM1 parcial), contra o cap. 8.6 e o Anexo F**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap10_conclusao.md:25`
- **Evidência:** cap10_conclusao.md:25 «O Metabase não foi recriado num ambiente isolado. Por isso, a reprodução do sistema completo, incluindo a interface, fica por demonstrar.»; cap10:64 «Seguem-se a recriação do Metabase num ambiente isolado»; cap9_analise_critica.md:169 (Tabela 9.4, coluna limite) «o Metabase não foi recriado num ambiente isolado»; cap8_construcao_validacao.md:10 «por validar: … É o caso da recriação do Metabase e dos dashboards num ambiente isolado (8.6)»; cap8:209 «Só o primeiro âmbito foi validado (Tabela 8.9).»; montagem/01_resumos.md:18 «O Metabase não foi recriado num ambiente isolado.» e :38 «The Metabase instance was not recreated in an isolated environment.»; anexos/00_indice_anexos.md:14 «(em Linux, sem Metabase isolado)». Em sentido contrário: cap8:230-250 «Com as duas reproduções, todo o sistema, incluindo a interface, foi recriado… RM1 passa a implementado», cap9:144 «feito na auditoria de 07–08/11/2026», Anexo F:84 «O requisito RM1 passou a implementado». A correção C2c-01 (ideias.md:201) só cobriu os cap. 2, 3, 4, 8 (parte) e 9 (parte).
- **Impacto:** O júri lê na conclusão e no resumo o contrário do que o cap. 8 demonstra; a mesma afirmação central (reprodutibilidade do sistema completo) aparece como feita e por fazer no mesmo relatório.
- **Correção:** Reescrever cap10:25 e :64 (reprodução completa feita a 07–08/11; perspetiva futura passa a ser a validação noutra máquina por terceiros), cap9:169 (limite: reproduções feitas pelo próprio projeto), cap8:10 (retirar o exemplo ou trocá-lo por um item realmente por validar), cap8:209 («Os dois âmbitos foram validados, em datas e ambientes diferentes (Tabela 8.9)»), 01_resumos.md:18/:38 e 00_indice_anexos.md:14.
- **Verificação:** Todas as citações existem literalmente: cap10:25 e :64, cap9:169 (coluna limite), cap8:10 e :209, 01_resumos.md:18 e :41 (o Abstract está na linha 41, não na 38), 00_indice_anexos.md:14. Em sentido contrário: cap8:250 «O requisito RM1 passa a implementado», cap8:283 «validada na auditoria de 07–08/11/2026», cap9:100 e :144 «feito». O registo C2c-01 (ideias.md:201) diz que corrigiu só os cap. 2, 3, 4, 8 e 9, e não apanhou cap8:10/:209, cap9:169, cap10 nem o Resumo. Ao corrigir, pode manter-se o limite real de cap9:102: as duas reproduções foram feitas pelo próprio projeto e não por terceiros.

#### REL2-02

**Cap. 8 e cap. 9 afirmam que não há bases não relacionais nem dados não estruturados, mas o sistema entregue tem MongoDB com as reviews (ADR-0018, ADR-0019)**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap8_construcao_validacao.md:68`
- **Evidência:** cap8:68 «Foram excluídos de propósito (D3): bases não relacionais, processamento distribuído, filas de mensagens e orquestradores dedicados. Nenhuma das fontes o exigia.»; cap9:55 (Tabela 9.1) «Só dados estruturados \| imagens e dados não estruturados ficaram fora (D9)»; cap9:76 «As duas bases e o Metabase correm na mesma máquina»; cap10:9-15 (quatro partes; só «O Google Trends foi integrado como fonte de natureza distinta»). Contra: docker/docker-compose.yml:92-96 serviço `mongo_reviews` (mongo:8.0.34); ADR-0018:1 «dois PostgreSQL, MongoDB para os documentos e micro-lotes»; ADR-0018:5 «O rascunho excluía o NoSQL. O ADR-0019 introduziu o MongoDB»; ideias.md:176 «O enunciado já está cumprido com fontes de três naturezas». Tabela 8.2 (cap8:56-66) não lista MongoDB nem pymongo (requirements.txt:12).
- **Impacto:** Afirmação falsa sobre o requisito de fontes heterogéneas (estruturadas/semiestruturadas), precisamente onde o júri procura a justificação; contradiz o README, o Compose e os ADR aceites.
- **Correção:** cap8:68: «Foram excluídos o lake de objetos, o Spark, o Kafka e um orquestrador (ADR-0018); o MongoDB entrou só para os documentos das reviews (ADR-0019)»; acrescentar MongoDB 8.0 e pymongo à Tabela 8.2 com justificação e limitação; cap9:55: substituir por «Imagens fora (D-01b); texto das reviews guardado no MongoDB mas não analisado (ADR-0003)»; cap9:76 e cap10:9-15: quatro serviços e as reviews como fonte semiestruturada.
- **Verificação:** cap8:68 «Foram excluídos de propósito (D3): bases não relacionais…», cap9:55 «Só dados estruturados» e cap9:76 «As duas bases e o Metabase» confirmados. Contra: docker-compose.yml:92 `mongo_reviews`; título do ADR-0018 «dois PostgreSQL, MongoDB para os documentos…»; ADR-0018:5 «O rascunho excluía o NoSQL. O ADR-0019 introduziu o MongoDB»; requirements.txt:12 pymongo. O cap10:13 já fala de sete dashboards, por isso a conclusão foi atualizada em parte, mas cap10:9-15 continua sem as reviews. Sobrepõe-se ao REL2-03 (resultados) e ao pendente conhecido (cap. 3, 5 e 6). Aqui o problema é haver afirmações falsas nos cap. 8 e 9, que esse pendente não cobre.

#### REL2-03

**A Fase 9 (reviews da Amazon em MongoDB) não aparece em nenhum dos cap. 7 a 10, no Anexo B nem na bibliografia**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** dia.
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:325`
- **Evidência:** Pesquisa por «mongo\|reviews\|amazon\|Fase 9» em cap7…cap10 e anexos/B: 0 ocorrências. docs/fase9_reviews.md:356-358 «Para o relatório: … cap. 7 (resultado negativo da experiência) e cap. 9 (análise crítica); entrada de Hou et al. (2024) na bibliografia». Resultado a reportar (fase9_reviews.md:284-288): «Sozinho, o sinal das reviews (`A_REV`) fica pior do que o sazonal ingénuo nas 9 combinações… Em 8 delas o intervalo de confiança fica todo abaixo de 0»; juntar ao momentum piora as 9 combinações (0,002 a 0,024). Limitações (fase9:332-355): ligação só por atributo, precisão 96 % [90,2; 98,4], 21 de 88 termos sem reviews, licença não declarada. Anexo B:9-15 sem linha para `raw.reviews_amazon`/`fact_opiniao_atributo` (1 276 674 reviews, fase9:37). bibliografia.md: sem «Hou». cap9:152 (proposta 10, «Outra fonte externa… incerta: o resultado atual foi nulo») ignora que uma 2.ª fonte externa já foi testada. O pendente conhecido só cobre os cap. 3, 5 e 6.
- **Impacto:** A única fonte semiestruturada do sistema, e um segundo resultado negativo bem medido, não chegam à análise, à crítica nem à conclusão; o júri não encontra no relatório a evidência do requisito «fontes heterogéneas».
- **Correção:** Cap. 7: nova secção 7.6b (ou alargar 7.6 a «fontes externas») com o desenho `A_REV`/`A_MOMENTUM_REV`/`A_MOMENTUM_AMOSTRA_REV` e a tabela de fase9 §10; cap. 9: limitações das reviews e atualizar a proposta 10; cap. 10: incluir as reviews nas partes do sistema e nos resultados negativos; Anexo B: linha das reviews com contagens; bibliografia: Hou et al. (2024) em APA 7.
- **Verificação:** Pesquisei «mongo\|reviews\|amazon\|Fase 9» nos cap*.md e nos anexos. Nos cap. 7 a 10 só aparece cap9:169, que fala das reviews do projeto NextByte e não destas. bibliografia.md não tem «Hou». fase9_reviews.md:356-358 prevê texto para os cap. 5, 6, 7 e 9 e a entrada Hou et al. (2024). O resultado negativo é o de fase9:283-292. cap9 proposta 10: «Outra fonte externa… incerta: o resultado atual foi nulo». O pendente conhecido cobre só os cap. 3, 5 e 6.

#### REL2-04

**Cap. 6 sem a integração das reviews/MongoDB: todos os locais afetados**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** dia. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap6_integracao.md:29`
- **Evidência:** cap6:5-13 (lista de secções sem MongoDB); cap6:29 «três etapas (`dimensoes`, `factos_internos`, `google_trends`)» contra src/main_etl.py:574-575 `"google_trends": etapa_google_trends, "reviews": etapa_reviews`; cap6:47-49 (comandos só com 3 etapas); cap6:242 «O ficheiro `vis2_gtrends_data.csv` é a fonte de natureza distinta… também é um ficheiro estruturado»; cap6:312 «Os testes de idempotência, um para as fontes internas e outro para o Google Trends, são os únicos da integração que correm o ETL no DW principal» contra tests/test_fase9_reviews.py:508 `test_reexecucao_a_mesma_data_e_idempotente(principal)`; cap6:212-225 (Tabela 6.10 só Q01–Q10) contra database/dw/12_reviews.sql:15-19 (Q11–Q13); cap6:414 «Todas as fontes são estruturadas»; cap6:264-298 e :437-441 (só 3 BPMN, nenhum para a carga das reviews).
- **Impacto:** O capítulo de integração descreve um sistema com menos uma fonte e menos uma etapa do que o código entregue.
- **Correção:** Acrescentar secção 6.5b (MongoDB → `raw`/`stg` → `fact_opiniao_atributo`, blocos de 13 semanas, Q11–Q13, idempotência), corrigir as frases citadas, incluir Q11–Q13 na Tabela 6.10 e, se houver tempo, um 4.º BPMN.
- **Verificação:** Confirmei cap6:29 «três etapas», cap6:242, cap6:312 «um para as fontes internas e outro para o Google Trends», cap6:414 «Todas as fontes são estruturadas» e a Tabela 6.10 só até Q10 (cap6:225). Do lado do código: main_etl.py:575 `"reviews": etapa_reviews`, test_fase9_reviews.py:508 `test_reexecucao_a_mesma_data_e_idempotente(principal)` e 12_reviews.sql:15-19 com Q11–Q13. Faz parte do pendente conhecido (MongoDB no cap. 6).

#### REL2-05

**Micro-lotes (Fase 10, D-02) ausentes dos cap. 6 a 10: o cap. 8 ainda diz que o sistema tem oito fases (0 a 7)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap8_construcao_validacao.md:16`
- **Evidência:** cap8:16 «O sistema foi construído em oito fases (0 a 7)… A Fase 8 (auditoria, documentação e relatório) está em curso.»; cap8:42 (Tabela 8.1) só «`src/main_etl.py`, `src/main_analise.py`» (falta `src/main_microlotes.py`, 329 linhas); cap7 7.7 descreve «Os sete dashboards» sem a dashboard «Micro-lotes» (src/metabase/dashboards.py:277-291, `DASHBOARD_DEMO`); cap9:115 (Tabela 9.2) «Frequência \| execução manual por data de referência». Resultados por reportar: um lote de uma semana ≈ 93 s com tendências (17–28 s de ETL) e 182 s com deteção (ideias.md:177; docs/fase10_microlotes.md:76-79). Relaciona-se com o pendente dos 5 V, mas este não indica os cap. 6–10.
- **Impacto:** A demonstração da «velocidade» (um dos 5 V que o enunciado pede justificar) não tem descrição técnica nem resultados nos capítulos de integração e construção.
- **Correção:** Cap. 6: subsecção curta sobre a carga em micro-lotes (mesma lógica de watermark, base `visuelle_dw_demo`); cap. 8: Fases 9 e 10 na construção, `main_microlotes.py` na Tabela 8.1 e tempos medidos; cap. 7.7: referir a dashboard de demonstração; cap. 9: limitação (velocidade emulada, sem streaming nem CDC, ADR-0005).
- **Verificação:** Confirmei cap8:16 «oito fases (0 a 7)… A Fase 8… está em curso» e a Tabela 8.1, cap8:42, só com main_etl e main_analise. Não há ocorrências de «micro-lote\|microlote\|Fase 10» em nenhum cap*.md. dashboards.py:277-278 define `DASHBOARD_DEMO` «Micro-lotes (demonstração da velocidade)», e cap9:115 diz «execução manual por data de referência». Tempos: ideias.md:177 «cerca de 93 s… 182 s»; fase10_microlotes.md:71 totais 94,1/92,5/182,3 s. Nota: a D-02 (ideias.md:177) só prevê texto no cap. 1, pelo que a falta nos cap. 6 a 10 não está registada em lado nenhum.

#### REL2-06

**Resultados da D-03 (antecedência equivalente de 17 dias e persistência dos alertas) não estão no cap. 7**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:131`
- **Evidência:** ideias.md:178 «D-03 … feito a 2026-11-10 (`docs/fase5_analise.md` §7.5): o M2 vale 17 dias de vendas…; os alertas por atributo persistem 3,7 a 4 vezes mais do que a taxa de base. … Falta o texto do cap. 7»; fase5_analise.md:232 «P_M2_TALOES \| 0,530 \| 17 dias \| 333 \| 37,5% \| 65,8%»; :257-258 lift 3,7 (subidas) e 4,0 (quedas); ADR-0010:42-49. cap7 (secções 7.1, 7.2 «Alertas», 7.5) sem «antecedência» nem «persistência»; cap7:458 (fontes) não lista `src/analise/avaliacao_alertas.py` nem `database/dw/13_avaliacao_alertas.sql`; tests/test_fase5_alertas.py (7 testes) sem menção.
- **Impacto:** Fica de fora a resposta mais direta à pergunta «quanto tempo ganha a deteção precoce?» e a evidência de que os alertas por z-score não são ruído; o enunciado pede métricas de deteção de tendências.
- **Correção:** Acrescentar ao cap. 7 (fim de 7.2 e de 7.1, ou em 7.5) as duas tabelas de fase5 §7.5 com as ressalvas (sem IC; semanas não independentes; comparação ex post) e citar ADR-0010.
- **Verificação:** cap7 não tem «antecedên», «persistên», «17 dias», «avaliacao_alertas» nem «D-03». Os números estão em fase5_analise.md:232 (17 dias, 37,5 %, 65,8 %) e :257-258 (lift 3,7 e 4,0). ideias.md:178 termina em «Falta o texto do cap. 7»: o pendente está registado no projeto, mas não vem na lista de conhecidos desta auditoria.

#### REL2-07

**Anexo G («resultados completos», «nenhuma linha foi omitida») não tem as colunas sMAPE e RMSE da D-09 nem as tabelas ml novas**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/anexos/G_resultados_completos.md:3`
- **Evidência:** G:3 «Resultados das tabelas `ml.avaliacao_deteccao` (40 linhas) e `ml.comparacao_atributo` (126 linhas)… Nenhuma linha foi omitida»; anexos/repositorio/G_avaliacao_deteccao.csv:1 «variante,modelo_codigo,data_corte,n_treino,n_teste,wape,spearman,prec_top10» e G_comparacao_atributo.csv:1 (termina em «mase,wape,vies»), sem `smape`/`rmse`; database/dw/14_metricas_smape_rmse.sql:18-23 `ALTER TABLE ml.avaliacao_deteccao ADD COLUMN … smape … rmse` (idem `ml.comparacao_atributo`); faltam `ml.comparacao_reviews` (fase9 §10), `ml.antecedencia_deteccao`, `ml.curva_espera_deteccao` e `ml.persistencia_alertas` (13_avaliacao_alertas.sql). cap7:252 remete para o Anexo G como resultados completos, e cap7:278 cita valores de sMAPE/RMSE que não estão em nenhum anexo.
- **Impacto:** Os números de sMAPE/RMSE do cap. 7 e da fase 6 (§5.4) não têm suporte no anexo de resultados; a afirmação de completude é falsa.
- **Correção:** Reexportar os dois CSV com as colunas novas, acrescentar sMAPE/RMSE às Tabelas G.1–G.8 (ou uma tabela G.9 só com as estimativas pontuais) e tabelas G.10–G.12 para reviews, antecedência e persistência. Exige o DW ligado (só leitura).
- **Verificação:** G:3 «Nenhuma linha foi omitida». Os cabeçalhos dos dois CSV não têm smape nem rmse, e G_resultados_completos.md não tem nenhuma ocorrência de sMAPE ou RMSE. 14_metricas_smape_rmse.sql:18-26 acrescenta smape e rmse a ml.avaliacao_deteccao, ml.comparacao_atributo e também ml.comparacao_reviews. cap7:252 remete para o Anexo G e cap7:278 cita sMAPE e RMSE. As tabelas ml.antecedencia_deteccao, ml.curva_espera_deteccao e ml.persistencia_alertas existem nos SQL do DW.

#### REL2-08

**Anexo I (inventário de scripts) desatualizado: faltam 5 SQL e 11 módulos Python, e muitas contagens de linhas estão erradas**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/anexos/I_inventario_scripts.md:3`
- **Evidência:** I:3 «verificado a 31/10/2026 na versão final… cerca de 1 700 linhas de SQL e 4 700 de Python» (hoje 2 098 de SQL em database/ e 6 822 de Python em src/, contadas por `\n`). Em falta na Tabela I.1: database/dw/12_reviews.sql (127), 13_avaliacao_alertas.sql (60), 14_metricas_smape_rmse.sql (114), 15_vista_loja_semana.sql (70); na I.2: database/queries/07_lojas.sql (45) e I.2 diz «43 consultas no total» (são 47); na I.3: src/main_microlotes.py, src/analise/avaliacao_alertas.py, experiencia_reviews.py, src/bootstrap/configurar_mongo.py, importar_reviews.py, src/etl/extratores/extract_reviews.py, src/etl/transforms/transform_reviews.py, src/reviews/__init__.py (91 linhas de código, excluído pela regra «sem `__init__.py`», tal como src/metabase/__init__.py com `OBJETOS_LEITURA`), src/utils/antes_do_commit.py, verificar_fase9.py. Linhas erradas: main_etl.py 477→606, provisionar.py 315→481, dashboards.py 223→291 (e «especificação dos 6 dashboards», são 7), main_analise.py 265→285, loader.py 250→270, deteccao_precoce.py 110→125, previsao.py 167→178, avaliacao.py 74→79, criar_dw.py 176→179, importar_origem.py 307→306, integridade.py 78→80, verificar_fase6/7 116/110→117/126, 04_avaliacao_modelos.sql 56→57. I.4: «docker-compose.yml \| serviços PostgreSQL (origem e DW) e Metabase» (falta mongo_reviews), «requirements.txt» (falta requirements.lock), «tests/ \| 12 ficheiros» (são 21: 15 de fase + 6 em tests/unitarios/); faltam .github/workflows/ci.yml e .githooks/.
- **Impacto:** O anexo que o júri usa para navegar no código omite um terço dos módulos, incluindo os da fonte semiestruturada e dos micro-lotes.
- **Correção:** Regenerar as três tabelas a partir de `git ls-files src database` (contagem física de linhas), mudar a data de verificação e acrescentar os ficheiros de CI e hook em I.4.
- **Verificação:** Recontei as linhas físicas (`\n`) em HEAD: main_etl 606, provisionar 481, dashboards 291, main_analise 285, loader 270, deteccao_precoce 125, previsao 178, avaliacao 79, criar_dw 179, importar_origem 306, integridade 80, verificar_fase6/7 117/126, 04_avaliacao_modelos.sql 57, src/reviews/__init__.py 91. Totais: 2 098 de SQL e 6 822 de Python. Os ficheiros em falta existem (git ls-files), database/queries tem 7 ficheiros e 47 blocos `-- [`, tests tem 21 ficheiros. I:3 e I.4 estão citados corretamente. Ao regenerar, convém dizer que se contam linhas físicas, porque `Measure-Object -Line` dá valores mais baixos.

#### REL2-09

**Anexo H (guia de instalação) já não reproduz o README: faltam os passos 10–12 (MongoDB, micro-lotes, testes unitários) e há contagens antigas**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/anexos/H_guia_instalacao.md:119`
- **Evidência:** README.md:128-148 tem os passos «10. Reviews da Amazon em MongoDB», «11. Velocidade em micro-lotes» e «12. Testes» (`pytest -m unitario`, `git config core.hooksPath .githooks`); o Anexo H termina no passo 10 «Parar os serviços». H:5 «os serviços são os do docker/docker-compose.yml (`postgres_origem`, `postgres_dw`, `metabase`)» (falta `mongo_reviews`); H.1 (H:9-11) sem os ficheiros do Amazon Reviews 2023 (README:79-80); Tabela H.1 sem `DADOS_REVIEWS_DIR` e `METABASE_DEMO_PASSWORD` (existem em .env.example); H:119 «bateria rápida (201 testes)» (hoje 303: `-m "not lento and not completo"` recolhe 303/314); H:122 «Os 4 testes de idempotência (Fases 3, 4, 5 e 6)» contra README:160 «Os 5 testes de idempotência (Fases 3 a 6 e 9)»; H:136 «14 objetos do `dw`» (são 15); H:150 «os 2 testes `lento`» (são 6: 2 da Fase 1 e 4 da Fase 10, README:184); H.5 sem `main_microlotes --preparar … --recriar` (README:186); H:165 «Bateria rápida de testes \| 20 min 38 s» (última medição: 2 015 s, diario.md:415). Portas 15434/15433/13000/17017 e nomes `visuelle-<serviço>-1` estão corretos.
- **Impacto:** Quem seguir o anexo não instala nem verifica a fonte semiestruturada nem a demonstração de velocidade, e recebe contagens que não batem com o pytest.
- **Correção:** Alinhar o Anexo H com README.md:75-187 (passos 10–12, variáveis, tabela de comandos destrutivos) e atualizar 201→303, 4→5, 14→15, 2→6 lento e o tempo da bateria.
- **Verificação:** O anexo foi atualizado em parte a 10/11 (H:3): portas, MONGO_PORT em H:24, requirements.lock e 7 dashboards em H:112. Continuam errados: H:5 só com três serviços; H.3 termina em «10. Parar os serviços», quando o README tem os passos 10 (Mongo), 11 (micro-lotes) e 12 (testes, README:128-147); H:119 «201 testes» (o pytest recolhe hoje 303 com -m "not lento and not completo"); H:122 «4 testes de idempotência» contra README:160 «5»; H:136 «14 objetos» (src/metabase/__init__.py:30-34 tem 15); H:150 «2 testes lento» (o pytest dá 6); a Tabela H.1 não tem DADOS_REVIEWS_DIR nem METABASE_DEMO_PASSWORD (.env.example:37 e :57); H:165 «20 min 38 s» (diario.md:415 dá 2 015 s).

#### REL2-10

**Contagens de testes desatualizadas: além do Anexo E e das Tabelas 8.4/8.5 (já conhecido), há mais locais e números errados**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap8_construcao_validacao.md:127`
- **Evidência:** Pytest hoje (collect-only): 314 recolhidos; 107 `unitario`; 303 rápidos; 6 `lento`; 5 `completo`; por ficheiro: test_fase5_alertas 7, test_fase7_metabase 35, test_fase9_reviews 25, test_fase10_microlotes 16, tests/unitarios 55. Conhecidos: E_testes_aceitacao.md:3,13,17 (208/201) e cap8:102-121 (Tabelas 8.4/8.5). Locais a acrescentar: cap8:127 «A bateria passou depois a 308 testes… 101 [unitários]» (hoje 314/107); anexos/00_indice_anexos.md:26 «194 funções; 208 testes recolhidos» (262 funções); repositorio/E_lista_testes.md:196 lista `test_seis_dashboards_criados_e_todos_os_cartoes_com_dados`, que já não existe (agora `test_sete_…`, tests/test_fase7_metabase.py:380), e faltam 86 funções (fase5_alertas 7, fase7 4, fase9 22, fase10 10, unitários 43); E_lista:29 «2 serviços postgres:16» (test_fase0_docker.py:34 exige 4 serviços); E:63 repete o nome antigo; cap8:43 «12 ficheiros de testes» (21); cap8:97 «Os 4 testes de idempotência (Fases 3, 4, 5 e 6)» (5, com a Fase 9); cap8:108 e Tabela 8.7 «lento \| 2» (6); cap8:123 e E:41 «verificar_fase4 a verificar_fase7» (falta verificar_fase9, 14/14); cap8:66 e cap9:80 «cerca de 20 minutos» (2 015 s na última bateria, diario.md:415); Tabelas 8.6 e 8.11 sem a execução de 10/11 (297 passed; verificar_fase7 13/13; verificar_fase9 14/14, diario.md:415-416) nem a de 11/11 (107 unitários; 35 da Fase 7; 47 cartões, diario.md:458-463).
- **Impacto:** Números de validação contraditórios entre capítulo, anexo e pytest; o júri pode correr `pytest --collect-only` na demonstração.
- **Correção:** Atualizar todos os locais para 314/303/107/6/5, acrescentar as Fases 5 (alertas), 9, 10 e os unitários à Tabela 8.5/E.2, uma linha «10–11/11/2026» nas Tabelas 8.6/E.3, e regenerar E_lista_testes.md a partir de `pytest --collect-only`.
- **Verificação:** Corri `pytest --collect-only -p no:cacheprovider`: 314 recolhidos, 107 unitários, 303 rápidos, 6 lento, 5 completo; 262 funções distintas; contagens por ficheiro iguais às do revisor. Confirmei cap8:127 «308… 101», cap8:43 «12 ficheiros», cap8:97 «4 testes de idempotência», cap8:108 «lento \| 2», cap8:123 e E:41 «verificar_fase4 a verificar_fase7», E_lista:29 «2 serviços postgres:16» (test_fase0_docker.py:34 exige 4 serviços), E_lista:196 e E:63 com `test_seis_dashboards…` (hoje `test_sete_…`, test_fase7_metabase.py:380), 00_indice_anexos.md:26 «194 funções; 208 testes». O núcleo já era conhecido. Não alterar cap8:234 («208/208» na auditoria de 07–08/11): é um registo datado.

#### REL2-11

**Contagens de objetos do DW, consultas e ficheiros SQL anteriores à D-12/Fase 9 (14 objetos, 39 tabelas, 7 vistas, 43 consultas, 6/11 ficheiros)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:365`
- **Evidência:** cap7:365 (Tabela 7.17) «`SELECT` em 14 objetos do esquema `dw`: 4 dimensões, 3 factos analíticos, `vw_avaliacao_modelo` e 6 vistas próprias» contra src/metabase/__init__.py:29-35 (15 objetos, com `vw_loja_semana`); cap7:366 «Sem acesso: … lojas» quando o dashboard 7 lê dados por loja (agregados); cap8:78 «39 tabelas e 7 vistas no DW; … `SELECT` só nos 14 objetos» (os SQL de database/dw criam hoje 48 tabelas e 9 vistas: + raw.reviews_amazon, raw.produtos_amazon, stg.produtos_amazon, stg.opiniao_atributo, dw.fact_opiniao_atributo, 4 tabelas ml; + dw.vw_opiniao_atributo, dw.vw_loja_semana); cap8:34 «11 ficheiros SQL numerados (`01_esquemas` a `11_vistas_bi`)» (15); cap8:36 «6 ficheiros SQL… 43 consultas que dão origem aos 43 cartões» (7 ficheiros, 47 blocos `-- [chave]`); cap7:460 «`database/queries/01–06_*.sql`» (cap7:372 já diz 01–07); cap7:436 (Verificação) «Os 43 cartões executam no Metabase do grupo» sem a verificação dos 47 cartões e de verificar_fase7 13/13 de 11/11 (diario.md:460-462); H:136 «14 objetos».
- **Impacto:** Incoerências internas no mesmo capítulo (47 vs 43 consultas) e entre capítulos; a tabela de segurança subdeclara o acesso do papel só de leitura.
- **Correção:** Substituir por 15 objetos (7 vistas próprias), 48 tabelas e 9 vistas, 15 ficheiros SQL, 7 ficheiros e 47 consultas; esclarecer «sem acesso a `dim_loja` nem a dados de loja ao nível do talão; só a vista agregada loja × semana»; acrescentar à Verificação a execução de 11/11.
- **Verificação:** Confirmei cap7:365 «14 objetos», cap7:366 «Sem acesso… lojas», cap7:436 «43 cartões», cap7:460 «01–06» (cap7:372 já diz «01–07» e «47 consultas»), cap8:34-36 e cap8:78 «39 tabelas e 7 vistas». Contagem atual: 47 tabelas nos SQL de database/dw, mais ctl.script_sql criada em criar_dw.py:33, o que dá 48; 9 vistas; 15 ficheiros SQL; 15 objetos de leitura. Ressalva: cap8:226 «25 das 39 tabelas» descreve a validação de 31/10 e deve ficar como está. Em cap8:78 basta datar o valor ou atualizá-lo.

#### REL2-12

**Figuras desatualizadas: «6 dashboards», portas antigas, sem MongoDB nem etapa reviews, capturas anteriores às D-04/D-09/D-12**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/figuras/fig7_1_fluxo_analitico.mmd:19`
- **Evidência:** fig7_1_fluxo_analitico.mmd:19 «Metabase — 6 dashboards<br/>RSD1–RSD6» (Figura 7.1); fig3_3_processos.mmd:6 «6 dashboards (RSD1–RSD6)»; fig3_2_arquitetura_global.mmd:14-16 «PostgreSQL 16 · :5434», «:5433», «Metabase v0.58.38 · :3000» (portas atuais 15434/15433/13000) e sem MongoDB nem `main_microlotes`; fig6_1_arquitetura_etl.mmd:2-6 só as etapas `dimensoes`, `factos_internos`, `google_trends` (src/main_etl.py:574-575 tem também `reviews`). Todos os PNG têm o último commit a 2026-11-01 (2641f0f). As capturas 7.3–7.8 são de 31/10: fig7_6_dashboard4_avaliacao.png mostra no cabeçalho a coleção «Nuna Lie — Tendências e Previsão (ESD 2026/27)» e a tabela da deteção por produto sem sMAPE/RMSE (D-09).
- **Impacto:** O júri vê nas figuras 6 dashboards e portas que não batem com o texto (7 dashboards) nem com o Anexo H; as capturas mostram a interface antiga.
- **Correção:** Atualizar os .mmd (7 dashboards, portas por omissão, MongoDB/reviews, micro-lotes, etapa reviews) e regenerar os PNG; refazer as capturas 7.3–7.8 (e a do dashboard 7) depois de o Metabase estar com os nomes ZAZA e os cartões da D-09.
- **Verificação:** Confirmei fig7_1_fluxo_analitico.mmd:19 «6 dashboards», fig3_3_processos.mmd:6, fig3_2_arquitetura_global.mmd:14-16 com as portas :5434, :5433 e :3000 e sem Mongo, e fig6_1_arquitetura_etl.mmd só com 3 etapas. O último commit dos PNG é 2641f0f de 2026-11-01. Abri fig7_6: o cabeçalho diz «Nuna Lie — Tendências e Previsão (ESD 2026/27)» e a tabela da deteção não tem sMAPE nem RMSE. As figuras 3.x estão fora dos cap. 6 a 10, mas o problema é o mesmo.

#### REL2-13

**Falta a figura do dashboard 7 (RSD7) no cap. 7**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:416`
- **Evidência:** cap7:416 «Estão representados 43 cartões (8 + 10 + 6 + 5 + 5 + 9). O dashboard 7 (D-12) ainda não tem figura.»; o dashboard tem 4 cartões (src/metabase/dashboards.py:245-255; database/queries/07_lojas.sql); ficheiros em figuras/: fig7_3 a fig7_8, nenhum para o dashboard 7. O procedimento de captura está em figuras/juntar_capturas.py.
- **Impacto:** O único dashboard por loja (RSD7) fica sem evidência visual; a numeração das figuras (passaria a 7.9) e a lista de figuras mudam.
- **Correção:** Capturar o dashboard 7 com os filtros por omissão (semana 2019-10-28) seguindo cap7:430, guardar como figuras/fig7_9_dashboard7_lojas.png e acrescentar a legenda «Figura 7.9».
- **Verificação:** cap7:416 «O dashboard 7 (D-12) ainda não tem figura.» Em figuras/ só existem fig7_3 a fig7_8. O dashboard 7 tem 4 cartões (47 − 43; ideias.md:187). Pendente conhecido.

#### REL2-14

**relatorio_consolidado.md e relatorio_consolidado_docx.md versionados estão dessincronizados das fontes dos capítulos**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/relatorio_consolidado.md:1690`
- **Evidência:** Executando a lógica de montar.py em memória (sem escrever), o resultado tem 4 154 linhas contra 4 060 do ficheiro versionado, com 57 blocos de diferença (212 linhas acrescentadas, 118 retiradas). Exemplos no ficheiro versionado: :1690 «os seis dashboards do Metabase (7.7)»; :595-597 portas «5434», «5433», «3000» e contentores `visuelle_origem`/`visuelle_metabase`; :782 «RM1 … **parcial**»; :876 «Falta recriar o Metabase e os dashboards num ambiente isolado»; :3819 «O README declara 3.10 ou superior»; cap. 4 com a numeração antiga (Tabela 4.1 = perfis; sem a secção 4.1 «Plano de levantamento»); sem a subsecção D-08 do cap. 8. O _docx.md (4 049 linhas) é a mesma fonte sem os marcadores ZZ.
- **Impacto:** Quem abrir os ficheiros consolidados (ou gerar o PDF/DOCX a partir deles sem voltar a correr montar.py) lê uma versão de 01/11 com erros já corrigidos nos capítulos.
- **Correção:** Regenerar com `python docs/relatorio/montagem/montar.py` depois das correções finais, ou retirá-los do Git (são gerados, como o PDF/DOCX na D-06) e gerá-los só na montagem.
- **Verificação:** relatorio_consolidado.md tem 4 060 linhas (o _docx.md tem 4 049), com último commit 2641f0f de 01/11. Confirmei :595-597 (portas 5434/5433/3000, `visuelle_metabase`), :782 «parcial», :876 «Falta recriar o Metabase», :1690 «seis dashboards» e :3819 «3.10 ou superior». Não voltei a contar os 57 blocos de diferença, mas os exemplos chegam para mostrar a dessincronização.

#### REL2-15

**Montagem do relatório não é reproduzível a partir do repositório (passo Markdown→HTML/DOCX sem script, capa duplicada, dependências não declaradas)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/montagem/render.py:6`
- **Evidência:** render.py:6 lê `corpo.html`, que nenhum script gera (montar.py:51 só escreve `relatorio_consolidado.md`); o DOCX e `relatorio_consolidado_docx.md` também não têm gerador; render.py:62 usa `capa.html`, mas verificacao_visual.md:12 lista `00_capa.html` (corpo idêntico ao de capa.html); render.py:3-4 importa playwright e pypdf, :38 chama `pdftotext`; folhas.py:2-4 usa PIL e `pdftoppm` e caminhos relativos ao diretório corrente («relatorio_consolidado_provisorio.pdf», «verif/p»); nada disto está em requirements.txt; montar.py:44 `t.replace('](../figuras/', '](../figuras/')` não faz nada. Já registado na auditoria inicial (2026-11-08-auditoria-inicial.md:735-737 e A1-07, :1724-1733) e não corrigido.
- **Impacto:** Com o modelo do docente a chegar perto da entrega, regenerar o PDF/DOCX depende de comandos que só existem na memória de quem os correu; risco de não conseguir reproduzir a versão final a tempo.
- **Correção:** Acrescentar a montar.py (ou a um script `gerar.ps1`) os comandos pandoc md→HTML e md→DOCX com as opções usadas, apagar `00_capa.html` (ou apontar render.py para ele), declarar as dependências da montagem num `requirements-relatorio.txt` ou no README da pasta, e usar caminhos relativos a `__file__` em folhas.py.
- **Verificação:** Confirmei: render.py:6 lê `corpo.html` e nenhum script o gera; montar.py só escreve relatorio_consolidado.md; render.py usa capa.html, mas verificacao_visual.md:12 lista 00_capa.html, que é um fragmento sem <html> com o mesmo corpo; folhas.py usa caminhos relativos ao diretório corrente; playwright, pypdf e PIL não estão em requirements.txt nem em requirements.lock; montar.py:44 faz um replace que não muda nada. `git grep pandoc` só dá resultados em docs/auditoria. Já estava registado na auditoria inicial e continua por corrigir.

#### REL2-16

**A capa tem lugar para 4 membros, mas o grupo tem 5**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/montagem/capa.html:10`
- **Evidência:** capa.html:9-13 «<tr><th colspan="2">Grupo n.º [ __ ]</th></tr>» seguido de quatro linhas «<tr><td>[Nome completo]</td><td>[n.º de aluno]</td></tr>»; o mesmo em 00_capa.html:7-11. O grupo tem 5 membros (exceção autorizada). :15 «Versão consolidada provisória — 01/11/2026».
- **Impacto:** Se a capa for preenchida tal como está, um membro fica de fora da página que o docente vê primeiro.
- **Correção:** Quando chegar o modelo do docente, fazer a capa com 5 linhas (número do grupo, nomes completos e números de aluno dados pelo utilizador), tirar a marca «provisória» e apagar 00_capa.html.
- **Verificação:** capa.html e 00_capa.html têm de facto 4 linhas «[Nome completo]» e a marca «provisória — 01/11/2026». Mas são modelos com marcadores, e a capa final vai seguir o modelo do docente, que ainda não chegou. O risco é pequeno e fica coberto pelo pendente conhecido «número do grupo e nomes completos». A severidade baixa para baixo.

#### REL2-17

**Resumo e Abstract descrevem o sistema de 01/11: seis dashboards e sem a fonte semiestruturada nem os micro-lotes**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/01_resumos.md:12`
- **Evidência:** 01_resumos.md:12 «seis dashboards no Metabase, com acesso só de leitura»; :33 «six read-only Metabase dashboards»; a lista «Sistema construído» (:7-12) e «The system» (:28-33) só tem o Google Trends como fonte externa; sem MongoDB/reviews, micro-lotes nem acesso por perfil; :18/:38 afirmam que o Metabase não foi recriado (ver REL2-01).
- **Impacto:** O Resumo é a parte mais lida do relatório e contradiz o cap. 7 (7 dashboards) e o README.
- **Correção:** Reescrever o Resumo/Abstract no fim, a partir da conclusão corrigida: 7 dashboards com acesso por perfil, reviews em MongoDB (resultado negativo), micro-lotes e reprodução completa validada.
- **Verificação:** 01_resumos.md:10 «seis dashboards», :33 «six read-only Metabase dashboards», :18 e :41 sobre o Metabase não recriado (o revisor indicou :38, mas é :41), :3 e :26 com a Nuna Lie. Não há MongoDB nem micro-lotes.

#### REL2-18

**Anexos A e C são um retrato do DW de 31/10: faltam tabelas, vistas, colunas e as regras Q11–Q13**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/anexos/C_regras_qualidade.md:7`
- **Evidência:** C:7 «Tabela C.1 — Catálogo Q01–Q10, tal como está na base», mas database/dw/12_reviews.sql:15-19 insere Q11, Q12 e Q13 em `ctl.regra_qualidade`. A_dicionario_dados.md: A.2 sem `dw.fact_opiniao_atributo`, `dw.vw_opiniao_atributo` e `dw.vw_loja_semana`; A:336-354 `vw_avaliacao_modelo` sem as colunas `smape` e `rmse` (14_metricas_smape_rmse.sql:33, :67-68); A.3 sem raw.reviews_amazon, raw.produtos_amazon, stg.produtos_amazon, stg.opiniao_atributo, ml.comparacao_reviews, ml.antecedencia_deteccao, ml.curva_espera_deteccao, ml.persistencia_alertas; A:470 `ctl.regra_qualidade` «10» linhas (13); A:471 `ctl.script_sql` «11» (15); 00_indice_anexos.md:9 «11 tabelas e 7 vistas… (28 tabelas)».
- **Impacto:** O dicionário de dados e o catálogo de regras, que o cap. 5 e o cap. 6 citam como referência exata, não descrevem o DW entregue.
- **Correção:** Regenerar o Anexo A e A_dicionario_completo.md com o mesmo script de leitura dos catálogos (DW ligado, só leitura) e reexportar a Tabela C.1/C.2 com Q11–Q13 e as contagens da fase9 (Q11 = 11 013; Q12 = Q13 = 0).
- **Verificação:** C:7 «Catálogo Q01–Q10» e C sem ocorrências de Q11–Q13, que existem em 12_reviews.sql:15-19. A_dicionario_dados.md e A_dicionario_completo.md não têm ocorrências de opiniao, vw_loja_semana, reviews_amazon, smape nem comparacao_reviews. Confirmei A:470 «10» e A:471 «11», e 00_indice_anexos.md:9 «11 tabelas e 7 vistas… (28 tabelas)».

#### REL2-19

**Cap. 8 não refere os 20 ADR nem a documentação criada depois de 31/10; ambiente ainda descrito com requirements.txt**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap8_construcao_validacao.md:254`
- **Evidência:** cap8:18-21 só «As decisões… ficaram registadas em `docs/decisoes.md`» (D1–D10, C1–C3, I1–I75); Tabela 8.10 (cap8:254-267) sem `docs/decisoes/` (ADR-0001 a ADR-0020, todos aceites), `docs/fase9_reviews.md`, `docs/fase10_microlotes.md`, `docs/glossario.md`, `docs/enquadramento_5v.md`, `docs/rastreabilidade.md` e `docs/apresentacao/`; cap8:199 «dependências em `requirements.txt`» (a instalação reprodutível é `requirements.lock`, D-07, README:87); Tabela 8.1 (cap8:41) `src/utils/` «`verificar_fase4` a `verificar_fase7`» (falta verificar_fase9.py e antes_do_commit.py), sem `src/reviews/`, `.github/workflows/` nem `.githooks/`; Tabela 8.2 sem ruff nem a CI (só referida em 8.3).
- **Impacto:** O entregável 8 («documentação e justificação das ferramentas») não aponta para os ADR, que são a justificação formal das decisões que o júri vai pedir.
- **Correção:** Acrescentar à 8.1 um parágrafo sobre os ADR (com a tabela-resumo de docs/decisoes/README.md) e à Tabela 8.10 as linhas em falta; trocar `requirements.txt` por `requirements.lock` em 8.6; atualizar a Tabela 8.1.
- **Verificação:** cap8:18-21 remete só para docs/decisoes.md (D1–D10, C1–C3, I1–I75). A Tabela 8.10 (cap8:256-267) não tem docs/decisoes/, fase9, fase10, glossário, enquadramento_5v, rastreabilidade nem apresentacao. Em todo o cap. 8 só há uma referência a um ADR (ADR-0016, em :127). cap8:199 diz «dependências em `requirements.txt`».

#### REL2-20

**Falta no cap. 9 o texto da D-13 (porque os resultados não são comparáveis com o SO-fore do artigo do Visuelle 2.0)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap9_analise_critica.md:159`
- **Evidência:** ideias.md:188 «D-13 \| Não replicar o protocolo SO-fore; explicar no cap. 9 porque não é comparável \| texto»; pesquisa por «SO-fore» em docs/relatorio/cap*.md: 0 ocorrências. O cap. 9.5 (:159-172) só compara com o projeto NextByte.
- **Impacto:** Pergunta provável do júri («como se compara com os resultados publicados?») sem resposta escrita.
- **Correção:** Acrescentar a 9.5 (ou nova 9.6) 4–6 frases: protocolo, alvo, horizonte e universo diferentes (talões de fidelizados, D+14, sem preço nem release_date por C1), pelo que WAPE/MAE do artigo não são comparáveis; decisão de não replicar (D-13).
- **Verificação:** «SO-fore» não aparece em nenhum cap*.md. ideias.md:188 regista a D-13 com o estado «texto». Pendente conhecido.

#### REL2-21

**Nuna Lie como empresa do caso nos ficheiros da conclusão e da montagem (ZAZA em falta)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap10_conclusao.md:7`
- **Evidência:** cap10:7 «integrasse fontes heterogéneas da Nuna Lie»; montagem/capa.html:6 e 00_capa.html:4 «Deteção Precoce de Tendências e Previsão da Procura na Nuna Lie»; montagem/render.py:20 cabeçalho «Nuna Lie — Deteção precoce de tendências…»; 01_resumos.md:3 «a Nuna Lie» e :26 «Nuna Lie»; capturas 7.3–7.8 com a coleção «Nuna Lie — Tendências e Previsão» (verificado em fig7_6_dashboard4_avaliacao.png). Os cap. 6 a 9 não nomeiam a empresa.
- **Impacto:** Título, cabeçalho de página e conclusão contradizem a D-04/ADR-0017 e a interface atual do Metabase.
- **Correção:** Na passagem à ZAZA: título da capa, cabeçalho de render.py, Resumo/Abstract, cap10:7 («a ZAZA, empresa idealizada, com os dados reais da Nuna Lie») e novas capturas.
- **Verificação:** Confirmei cap10:7 «fontes heterogéneas da Nuna Lie», o título em capa.html e 00_capa.html, o HEAD de render.py «Nuna Lie — Deteção precoce…», 01_resumos.md:3 e :26, e a captura fig7_6 com a coleção «Nuna Lie». Pendente conhecido (passagem à ZAZA).

#### REL2-22

**Cap. 9 não reflete as mudanças posteriores a 31/10 (testes unitários e CI, auditoria inicial, P-03)**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap9_analise_critica.md:80`
- **Evidência:** cap9:80 «Testes demorados. A bateria rápida demora cerca de 20 minutos… o que desincentiva a sua execução frequente» (ignora a bateria unitária de ≈ 8 s, a CI e o hook da D-08, ADR-0016); cap9:126-133 «Ações corretivas já feitas» só com a auditoria da Fase 8 e I75 (faltam a auditoria inicial de 07–08/11 e as decisões D-01 a D-14 aplicadas); cap9:151 (proposta 9, RC8) sem a proposta de retenção da `raw` e de pedidos de eliminação (ideias.md:105-107, P-03, «a decidir com a avaliação jurídica que o RC8 pede (cap. 4 e cap. 9)»).
- **Impacto:** A análise crítica subestima o que já foi corrigido e omite a proposta concreta para o único requisito Must parcial.
- **Correção:** Atualizar 9.2.3 (limitação passa a «a bateria de integração demora ≈ 34 min; a unitária cobre só as funções puras»), acrescentar a 9.4 a auditoria inicial e as decisões aplicadas, e referir a P-03 junto da proposta 9.
- **Verificação:** cap9:80 «A bateria rápida demora cerca de 20 minutos». As «Ações corretivas já feitas» (cap9:126-133) referem só a auditoria da Fase 8, a I75 e a I54/I61, sem a auditoria inicial de 07–08/11 nem as decisões D-01 a D-14 aplicadas. A P-03 está em ideias.md:105 e cap9:151 não a refere. A última bateria registada levou 2 015 s (diario.md:415).

#### REL2-23

**Cap. 6 atribui às Fases 0 a 6 uma bateria de 195 aprovados que incluía a Fase 7; o cap. 8 dá 166 para a Fase 6**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap6_integracao.md:403`
- **Evidência:** cap6:403 «antes da instalação do Metabase, a bateria rápida de testes das Fases 0 a 6 terminou com 195 aprovados e 2 ignorados»; cap8:146 (Tabela 8.6) «6 \| `verificar_fase6` 13/13; 166 aprovados»; a fonte (fase7_metabase.md:172; registo_progresso.md:423) diz «Testes rápidos completos (antes de o Metabase arrancar): 195 passed, 2 skipped (os 2 do Metabase)», ou seja, Fases 0 a 7 (166 + 31 da Fase 7 = 197).
- **Impacto:** Dois números diferentes para a mesma bateria em capítulos vizinhos.
- **Correção:** cap6:403: «a bateria rápida das Fases 0 a 7, com o Metabase ainda parado, terminou com 195 aprovados e 2 ignorados (os do Metabase)».
- **Verificação:** cap6:403 «Fases 0 a 6 terminou com 195 aprovados e 2 ignorados». cap8:147 dá 166 para a Fase 6. fase7_metabase.md:172 e registo_progresso.md:423 registam «195 passed, 2 skipped (os 2 do Metabase)», ou seja, a bateria já incluía os testes da Fase 7.

#### REL2-24

**A Figura 7.6 mostra «0,4368» como MAE do sazonal ingénuo (categoria, h = 1) no DW, mas a Tabela 7.13 dá 0,424, sem explicação no texto**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:290`
- **Evidência:** src/metabase/dashboards.py:109 «\| Sazonal ingénuo, MAE categoria h = 1 \| 0,4368 \| 0,4368 (mesma seleção de termos) \|» na coluna «DW (validado no computador do grupo)», visível em fig7_6_dashboard4_avaliacao.png, onde a tabela abaixo mostra «MAE sazonal ingénuo 0,42»; cap7:290 (Tabela 7.13) «Categoria \| 0,424 / 0,420 / 0,426». A diferença vem da seleção de termos da análise exploratória (fase6_previsao.md:229 «0,4368 = 0,4368»).
- **Impacto:** Um leitor atento vê dois MAE de referência diferentes para o mesmo caso na mesma página.
- **Correção:** Acrescentar à legenda da Figura 7.6 (ou a 7.5) uma frase: «0,4368 reproduz o valor exploratório com a seleção de termos da análise exploratória; com a seleção sem informação futura (7.3) o MAE é 0,424»; opcionalmente mudar o texto do dashboard para mostrar os dois.
- **Verificação:** dashboards.py:109 «0,4368 \| 0,4368 (mesma seleção de termos)»; na captura fig7_6 essa coluna está ao lado da tabela com «MAE sazonal ingénuo 0,42»; cap7:290 dá «0,424». Não há nenhuma ocorrência de 0,4368 nos cap*.md e a legenda (cap7:424) não explica a diferença. A origem do valor está em fase6_previsao.md:229.

#### REL2-25

**Remissão errada: a utilidade do Google Trends não é avaliada no cap. 8**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap6_integracao.md:262`
- **Evidência:** cap6:262 «A sua utilidade foi avaliada nos Capítulos 7 e 8, e o ganho preditivo não foi demonstrado.»; o cap. 8 não trata o Google Trends (a avaliação está em 7.6 e a discussão em 9.2.2).
- **Impacto:** Remissão que não leva a lado nenhum.
- **Correção:** «nos Capítulos 7 (7.6) e 9 (9.2.2)».
- **Verificação:** cap6:262 «avaliada nos Capítulos 7 e 8». O cap. 8 só menciona o Google Trends em :97 e :118, como teste, e não avalia a sua utilidade.

#### REL2-26

**Lista de siglas incompleta para os capítulos atuais**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/02_siglas.md:29`
- **Evidência:** 02_siglas.md:29 «Q01–Q10 \| regras de qualidade de dados» (existem Q11–Q13); faltam ADR, CI, sMAPE, RMSE, JSON/JSONL, NoSQL e D-01 a D-14 (usados em cap7:278, cap8:125-131, cap7:376, cap9:94).
- **Impacto:** Siglas usadas no texto sem definição na lista.
- **Correção:** Acrescentar as entradas e mudar para Q01–Q13.
- **Verificação:** 02_siglas.md:29 «Q01–Q10». Não há entradas para ADR, sMAPE, RMSE, JSON nem NoSQL.

#### REL2-27

**SHA-256 dos .bpmn só coincide com o conteúdo do Git (LF), não com a cópia de trabalho em Windows (CRLF)**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/anexos/D_diagramas_bpmn.md:9`
- **Evidência:** D:9-11 «87879c1035676e11», «57cebf43861980ca», «2ab25dccb2d4328b» coincidem com `git show HEAD:…bpmn`; na cópia de trabalho Windows (text=auto, CRLF) dão 8d2f8f4a74152b54, 67725c6fc6f18224 e dec851f22bd9a3c1.
- **Impacto:** Quem verificar os hashes num clone Windows conclui que os ficheiros mudaram.
- **Correção:** Indicar «SHA-256 do ficheiro no Git (fins de linha LF)» ou fixar `*.bpmn text eol=lf` no .gitattributes.
- **Verificação:** Calculei os hashes: o conteúdo em HEAD dá 87879c10…, 57cebf43… e 2ab25dcc…, iguais aos de D:9-11; a cópia de trabalho dá 8d2f8f4a…, 67725c6f… e dec851f2…. O .gitattributes só tem `* text=auto` e não fixa a regra para *.bpmn.

#### REL2-28

**Erros de ruff nos scripts do relatório (parte dos 137 conhecidos)**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/montagem/render.py:2`
- **Evidência:** `ruff check docs/relatorio`: 47 erros — render.py 17, figuras/gerar_fig7_2.py 10, montagem/folhas.py 7, figuras/gerar_bpmn.py 6, figuras/gerar_fig3_1.py 4, montagem/montar.py 3 (incluindo F401 «`subprocess` imported but unused» e «`json` imported but unused» em montar.py:2). juntar_capturas.py sem erros.
- **Impacto:** Só estilo; a CI não verifica docs/.
- **Correção:** `ruff check docs/relatorio --fix` para os 7 automáticos e separar instruções nas linhas restantes, ou excluir docs/ explicitamente no ruff.toml.
- **Verificação:** `ruff check docs/relatorio --no-cache` encontrou 47 erros (render 17, gerar_fig7_2 10, folhas 7, gerar_bpmn 6, gerar_fig3_1 4, montar 3), 7 dos quais com --fix. Fazem parte dos 137 erros conhecidos.

#### REL2-29

**Linhas de estado «Aprovado pelo grupo (31/10/2026)» em capítulos alterados depois dessa data**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:3`
- **Evidência:** cap7:3 «Aprovado pelo grupo (31/10/2026)» com texto de 10/11 (cap7:278 D-09, :376 D-12); cap8:3 «(31/10/2026; 2.ª versão…)» com a secção D-08 de 10/11 (cap8:125); cap9:3 com a D-12 (cap9:94); cap10:3. As linhas são retiradas na montagem (montar.py:11-13).
- **Impacto:** Rastreabilidade interna: não fica registado que as alterações posteriores foram revistas.
- **Correção:** Atualizar a data da linha de estado (ou acrescentar «revisto a 10–11/11/2026») na revisão final.
- **Verificação:** cap7:3, cap8:3, cap9:3 e cap10:3 dizem «Aprovado pelo grupo (31/10/2026)» sem revisão posterior, apesar de terem texto de 10/11. O cap4:3 já segue a convenção «Revisto a 09/11/2026», que pode servir de modelo. A montagem retira estas linhas (montar.py:11-13).

### DOC — Documentação fora do relatório

#### DOC-01

**A pergunta 16 diz que os alertas por atributo não foram avaliados, mas a D-03 já os avaliou**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/apresentacao/perguntas-dificeis.md:100`
- **Evidência:** perguntas-dificeis.md:100 «ainda não foram avaliados: são descritivos (192 em 3 775 semanas, 5,1%)» e :102 «Falta: D-03». Contradiz a pergunta 15 no mesmo ficheiro (:96 «72% das quedas e 47% das subidas mantêm-se… lift de 4,0 e 3,7»), ADR-0010:46-49 («Persistência dos alertas por atributo (D-03, ml.persistencia_alertas)»), fase5_analise.md §7.5, ideias.md:178 («D-03 … feito a 2026-11-10») e notas.md:225.
- **Impacto:** Na defesa, a resposta preparada nega um resultado que existe e está no DW e no dashboard 2. O júri vê a contradição entre a pergunta 15 e a 16.
- **Correção:** Reescrever a resposta 16 com a persistência medida (fase5 §7.5: 72,0% das quedas e 46,7% das subidas persistem, contra 18,0% e 12,5%; lift 4,0 e 3,7; nas cores as subidas têm lift 1,2). Na evidência, pôr ml.persistencia_alertas, fase5 §7.5 e ADR-0010. Apagar «Falta: D-03» e indicar como limitação que não houve confronto com acontecimentos conhecidos e que persistência não prova efeito no negócio (fase5:267).
- **Verificação:** perguntas-dificeis.md:100 diz literalmente «ainda não foram avaliados: são descritivos (192 em 3 775 semanas, 5,1%)» e :102 «Falta: D-03». O mesmo ficheiro, em :96-97, já cita a persistência e ml.persistencia_alertas. A D-03 está feita: fase5_analise.md §7.5 (:245-263, tabela com 77 subidas e 115 quedas = 192 alertas, lift 3,7 e 4,0), ADR-0010:5 e :46, ideias.md:178 «feito a 2026-11-10» e notas.md:225. O confronto com saldos, Black Friday e março de 2020 não aparece em §7.5. As ressalvas (:265-267) dizem só que a persistência não é efeito no negócio. A correção proposta está certa.

#### DOC-02

**Respostas da defesa com o estado de 09/11: P-01 por implementar, ADR-R e 18 ADR por aprovar**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/apresentacao/perguntas-dificeis.md:133`
- **Evidência:** perguntas-dificeis.md:3 «atualizadas a 09/11/2026»; :23 (pergunta 2) «Falta: a implementação (16 a 29/11)»; :27 (pergunta 3) «ADR-0001, ADR-0005, ADR-R-0017»; :133 (pergunta 22) «o ADR-0019 está aceite, e há 18 ADR retroativos por aprovar»; :135 «Falta: aprovar os rascunhos». Factos atuais: decisoes/README.md:47 «Já não há rascunhos por aprovar: os ADR-0001 a ADR-0020 estão todos aceites»; roteiro-demo.md:60 «A P-01 está implementada desde 09/11/2026»; PR #1 integrado (b826bd8).
- **Impacto:** Quem estudar por este ficheiro diz ao júri que a fonte semiestruturada não está feita e que as decisões não estão aprovadas. Ambas as afirmações são falsas e enfraquecem os pontos mais fortes da defesa.
- **Correção:** Pergunta 2: tirar a «Falta» e responder com o que está implementado (MongoDB, 1 276 674 reviews, fact_opiniao_atributo, verificar_fase9 14/14). Pergunta 3: ADR-R-0017 → ADR-0017. Pergunta 22: «os 20 ADR estão aceites; os ADR-0001 a ADR-0018 são retroativos, aceites a 10 e 11/11», e deixar na «Falta» só a integração nos cap. 5 a 8, se ainda faltar. Atualizar a data do cabeçalho.
- **Verificação:** Confirmei :3 «atualizadas a 09/11/2026», :23 «Falta: a implementação (16 a 29/11)», :27 «ADR-R-0017», :133 «há 18 ADR retroativos por aprovar» e :135 «Falta: aprovar os rascunhos». Contra estes, decisoes/README.md:47 diz «Já não há rascunhos por aprovar: os ADR-0001 a ADR-0020 estão todos aceites», o roteiro-demo.md:60 diz «A P-01 está implementada desde 09/11/2026» e o git log mostra b826bd8 «Merge pull request #1 from DGomes-17/p01-reviews-mongodb». O mesmo ficheiro (perguntas 26 a 35) já trata as reviews como feitas, o que torna a contradição ainda mais visível.

#### DOC-03

**O minuto 4–5 da demonstração usa o MongoDB, mas o roteiro nunca o arranca nem diz como abrir o mongosh**

- **Severidade:** Médio (o revisor propôs alto). **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/apresentacao/roteiro-demo.md:54`
- **Evidência:** roteiro-demo.md:14-15 arranca só «postgres_origem postgres_dw» e «metabase»; :41 verifica só «postgres_origem e postgres_dw «healthy»; metabase a correr»; :54 «um documento de produto no `mongosh`». O serviço docker-compose.yml:92 «mongo_reviews» não tem perfil e não depende dos outros, por isso não arranca com esses comandos. Nenhum documento atual tem o comando mongosh nem diz que credenciais usar (.env.example:47-55: MONGO_DB=reviews_amazon, MONGO_LEITURA_USER; src/reviews/__init__.py:90 autentica os não-root na própria base). verificar_fase9 não está no passo 3.
- **Impacto:** Seguido à letra, o roteiro falha ao vivo no minuto 4–5. É precisamente a parte que mostra a variedade (dados semiestruturados), e o MongoDB não está a correr.
- **Correção:** No passo 2 e na verificação dos 5 minutos, juntar `docker compose --env-file .env -f docker/docker-compose.yml up -d mongo_reviews` e o estado «healthy». No passo 3, juntar `python -m src.utils.verificar_fase9`. No minuto 4–5, escrever o comando exato: `docker compose --env-file .env -f docker/docker-compose.yml exec mongo_reviews mongosh -u reviews_leitura -p --authenticationDatabase reviews_amazon reviews_amazon`, seguido de `db.produtos.findOne()`. Juntar também a consulta a dw.fact_opiniao_atributo guardada no pgAdmin. Ensaiar a seguir.
- **Verificação:** O roteiro (:14-15) arranca só postgres_origem, postgres_dw e metabase, e a verificação dos 5 minutos (:41-42) só olha para estes serviços e para src.utils.bd (as duas bases). O serviço mongo_reviews (docker-compose.yml:92) não tem perfil nem depends_on, e o próprio compose diz em :11-12 que «arranca à parte». Nenhum documento atual tem o comando mongosh: só notas.md:177 e roteiro:54 o nomeiam. As coleções existem (configurar_mongo.py:17: «reviews», «produtos», «cargas») e os não-root autenticam-se na própria base (src/reviews/__init__.py:90). Baixo a severidade para medio por duas razões: o serviço tem «restart: unless-stopped» (:97), por isso volta a arrancar se já tiver corrido nessa máquina; e o ensaio 1 (notas.md:30) apanharia a falha. Mesmo assim, o roteiro está incompleto.

#### DOC-04

**Roteiro desatualizado: provisionar --demo antes de criar a base, números antigos, sem dashboard 7 nem perfis**

- **Severidade:** Médio. **Veredicto:** parcial. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/apresentacao/roteiro-demo.md:17`
- **Evidência:** O passo 2 corre :17 «python -m src.metabase.provisionar --demo» antes do passo 4, que cria visuelle_dw_demo (:27). Num computador novo, provisionar.py:447-449 termina com «ERRO: a base … não existe» e código 1. :19 «18/18, 13/13, 12/12», mas o verificar_fase7 tem hoje 13 verificações. :12 «provisionamento ≈ 5 min» contra notas.md:265 «≈ 7 min». :36 separadores «Metabase nos dashboards 1, 2, 3, 4 e 6»: faltam o dashboard «Micro-lotes» (usado no minuto 1–3), o 5 e o 7. Não há nenhum passo com uma conta de perfil (RO8, D-12; dashboards.py:263-271; provisionar.py:470-473), embora a pergunta 23 de perguntas-dificeis.md conte com o dashboard 7. :3 e :70 ainda põem condições «depois da P-01/D-02», que :60 dá como cumpridas.
- **Impacto:** O ensaio da véspera dá um erro sem razão aparente. Os números citados não batem com o que o verificador mostra. A demonstração omite o RSD7 e o acesso por perfil, que são resultados novos da D-12.
- **Correção:** Apagar :17 (o --demo já está em :30). Atualizar :19 para «estado atual: 18/18, 13/13, 13/13» e :12 para ≈ 7 min. Juntar aos separadores o «Micro-lotes» e o dashboard 7. Decidir (utilizador) se entram 30 s com planeamento@zaza.local (palavra-passe METABASE_DEMO_PASSWORD do .env), como prometem notas.md:266 e a pergunta 23. Apagar as ressalvas «depois da P-01/D-02» em :3 e :70.
- **Verificação:** Confirmei que :17 corre `provisionar --demo` antes do passo 4, e que provisionar.py:447-449 devolve 1 com «ERRO: a base ... não existe: corra primeiro python -m src.main_microlotes --preparar». A mensagem explica a causa, e o passo 4 (:30) repete o comando, por isso o efeito é um erro inofensivo. Dizer que é «sem razão aparente» exagera. O resto confirma-se. verificar_fase7.py tem 13 chamadas a verificar() (é o que hoje se vê), mas :19 diz «resultados da auditoria», ou seja, um valor histórico. :12 «≈ 5 min» contra notas.md:265 e ADR-0020 «≈ 7 min». :36 não abre o «Micro-lotes» (usado em 1–3) nem o 7. Não há nenhum passo com uma conta de perfil, embora notas.md:266 diga «entrar com planeamento@zaza.local». :3 e :70 mantêm a ressalva «depois da P-01». Abrir o dashboard 5 não é preciso, porque o roteiro não o usa.

#### DOC-05

**notas.md contradiz-se: sMAPE/RMSE «em falta», ADR-R «Proposta», cap. 1 «a escrever», 12 ficheiros de testes**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/apresentacao/notas.md:242`
- **Evidência:** notas.md:242 «sMAPE e RMSE em falta (D-09, aprovada)», contra perguntas-dificeis.md:115 «Já estão calculados desde a D-09» e database/dw/14_metricas_smape_rmse.sql. :10 «Os ADR-R são rascunhos retroativos… estado Proposta», contra decisoes/README.md:47. :3 «o bloco 8 muda com a implementação da P-01», contra :45 «implementado a 09/11». :53 «cap. 1 (a escrever)» e :315 «cap. 1 e 2 quando estiverem escritos», contra cap1_introducao.md:3 e cap2_viabilidade.md:3 «Aprovado pelo grupo (31/10/2026)». :274 «testes pytest por fase (12 ficheiros)… (`verificar_fase4` a `verificar_fase7`)»: há 15 tests/test_fase*.py e existe também o verificar_fase9. :268 «01_tendencias_atributo.sql a 06_qualidade_dados.sql» omite database/queries/07_lojas.sql (D-12).
- **Impacto:** É o plano de estudo da defesa. As frases desatualizadas levam a dizer ao júri que faltam métricas já calculadas ou que as decisões estão por aprovar.
- **Correção:** Aplicar as correções propostas e, além disso, mudar notas.md:112 para «treze regras (Q01 a Q13; Q11 a Q13 da Fase 9)». No bloco 15, deixar claro que «208/208» (:275) é o número da auditoria de 08/11 e juntar a contagem atual (314 recolhidos).
- **Verificação:** Todas as citações existem. :242 diz «sMAPE e RMSE em falta (D-09, aprovada)», mas o próprio bloco 13 (:237-240) dá os resultados e database/dw/14_metricas_smape_rmse.sql existe. :10 diz «estado Proposta». :3 diz «o bloco 8 muda com a implementação da P-01». :53 e :315 dizem «a escrever», mas cap1_introducao.md:3 e cap2_viabilidade.md:3 dizem «Aprovado pelo grupo (31/10/2026)». :274 fala de «12 ficheiros» e de «verificar_fase4 a verificar_fase7», mas git ls-files dá 15 tests/test_fase*.py e existe src/utils/verificar_fase9.py. :268 para em 06_qualidade_dados.sql, mas existe database/queries/07_lojas.sql. Há mais uma ocorrência do mesmo tipo: notas.md:112 «dez regras (Q01 a Q10)», contra notas.md:311 «Q01 a Q13», enquadramento_5v.md:21 «13 regras de qualidade (Q01–Q13)» e perguntas-dificeis.md:14 «13 regras». O ideias.md:99 também diz «Q01–Q10».

#### DOC-06

**Contagens de testes antigas (101 unitários, 224 rápidos, 23 e 13 na Fase 9)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/rastreabilidade.md:47`
- **Evidência:** rastreabilidade.md:47 «bateria rápida 224 passed» e «pirâmide de testes com 101 unitários»; notas.md:278 «101 testes unitários»; notas.md:45 «tests/test_fase9_reviews.py 23 passed»; notas.md:180 «-m unitario (13 testes, segundos)»; ADR-0016:27 «101 testes» e :53 «dá 101 passed». A recolha atual (`pytest --collect-only`, só leitura) dá 314 testes: 107 `unitario`, 303 com «not lento and not completo», 25 em test_fase9_reviews.py (15 unitários).
- **Impacto:** Se o júri correr as baterias, os números não coincidem com os dos documentos, e isso põe em causa a credibilidade da evidência de testes (E8).
- **Correção:** Atualizar rastreabilidade.md:47 e notas.md:45, :180 e :278 com as contagens atuais e a data (as recolhidas são 314, 107, 303 e 25/15; os «passed» só depois de correr as baterias). No ADR-0016, acrescentar «à data de 10/11» ou uma nota com a contagem atual.
- **Verificação:** Corri a recolha só de leitura com o intérprete do projeto: 314 testes recolhidos, 107 com -m unitario, 303 com «not lento and not completo», 25 em test_fase9_reviews.py (15 deles unitários), 6 lento e 5 completo. Os documentos dizem outra coisa: rastreabilidade.md:47 «bateria rápida 224 passed» e «101 unitários»; notas.md:278 «101 testes unitários»; notas.md:45 «23 passed»; notas.md:180 «13 testes»; ADR-0016:27 e :53 «101». O ADR-0016 foi aceite a 10/11, por isso o 101 vale como número dessa data.

#### DOC-07

**O DW tem 7 tabelas de factos, mas README, notas e perguntas dizem 6**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `README.md:32`
- **Evidência:** README.md:32 «dw ─ 5 dimensões + 6 factos»; notas.md:59 «modelo em estrela, com seis tabelas de factos»; perguntas-dificeis.md:42 «para os seis factos», com evidência só de «06_factos_internos.sql, 08_factos_analiticos.sql». Os SQL criam 7: fact_compra, fact_reposicao e fact_relatorio_vendas (06), fact_interesse_pesquisa (07), fact_tendencia_atributo e fact_previsao (08) e fact_opiniao_atributo (12_reviews.sql:78). fase9_reviews.md:187 já conta 6+1.
- **Impacto:** A pergunta 6 («qual é o grão de cada facto?») é das mais prováveis. Treinar seis grãos deixa de fora a fonte nova.
- **Correção:** Escrever «7 factos» nos três sítios e juntar 07_google_trends.sql e 12_reviews.sql à evidência da pergunta 6, com a frase «uma linha é…» para fact_interesse_pesquisa e fact_opiniao_atributo.
- **Verificação:** O grep a CREATE TABLE dw.fact_ dá 7 tabelas: 06 (compra, reposicao, relatorio_vendas), 07 (interesse_pesquisa), 08 (tendencia_atributo, previsao) e 12_reviews.sql:78 (opiniao_atributo). As dimensões são de facto 5 (05_dimensoes.sql). Confirmei README.md:32 «5 dimensões + 6 factos», notas.md:59 «seis tabelas de factos» e perguntas-dificeis.md:42-43 «seis factos», com a evidência só em 06 e 08. A tabela fact_interesse_pesquisa (07) também falta na evidência. Em fase9_reviews.md:187, a frase é «conta os 6 factos da Fase 6 sem o das reviews», e não um «6+1» literal, mas o sentido é o mesmo.

#### DOC-08

**ADR-0012 não foi revisto depois da D-12: 14 objetos, 6 dashboards e «só existe o administrador»**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/decisoes/ADR-0012-metabase-como-visualizacao.md:28`
- **Evidência:** ADR-0012:15 «papel só de leitura (14 objetos)… sem grupos por perfil configurados»; :27 «reconstruir os 6 dashboards (43 cartões)… 12/12»; :28 «só existe o administrador, achado B-05); vista por loja inexistente (achado I-01)»; :33 «verificar_fase7.py 12/12; test_fase7_metabase.py 32 passaram»; :37 e :43 «14 objetos». Estado atual: src/metabase/__init__.py:29-35 com 15 objetos (inclui vw_loja_semana), 7 dashboards e 47 cartões (notas.md:251), 7 perfis (dashboards.py:263-271), 35 testes em test_fase7_metabase.py, verificar_fase7 com 13. Os ADR-0003, 0014 e 0018 têm uma «Nota de 2026-11-11»; o ADR-0012 não tem.
- **Impacto:** Um ADR aceite descreve como limitação atual o que a D-12/ADR-0020 já resolveu, e com números diferentes dos do ADR-0020. O júri pode ler os dois e ver a contradição.
- **Correção:** Acrescentar ao ADR-0012 uma «Nota (D-12)» que remeta para o ADR-0020, atualizar ou datar os números (15 objetos, 7 dashboards, 47 cartões, 13/13, 35 testes) e passar os pontos de :28 a «resolvidos pela D-12».
- **Verificação:** Confirmei ADR-0012:15 «(14 objetos)», :27 «6 dashboards (43 cartões)... 12/12», :28 «só existe o administrador, achado B-05); vista por loja inexistente (achado I-01)», :33 «12/12; ... 32 passaram», e :37 e :43 «14 objetos». Do lado do código: src/metabase/__init__.py:29-35 tem 15 objetos, incluindo vw_loja_semana; verificar_fase7 verifica 47 consultas; test_fase7_metabase.py recolhe 35 testes. O ADR-0012 só tem a nota da Fase 9 (:5). O ADR-0020 nunca cita o ADR-0012 no corpo (só nas referências, :78), e a linha do índice (decisoes/README.md:22) não fala da D-12. Num ADR, os números da data de aceitação são aceitáveis, mas «Como explicar ao professor» (:37) e as respostas do júri (:43) servem para estudar e estão errados hoje.

#### DOC-09

**32 requisitos (6 RSD) contra os 33 do cap. 4 e do ADR-0020**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/apresentacao/notas.md:185`
- **Evidência:** notas.md:185 «32 requisitos (6 RSD, 8 RO, 9 RC, 9 RM)»; rastreabilidade.md:9 «Os 32 requisitos do sistema». Contra cap4_requisitos.md:252 «o estado dos 33 requisitos, já com o RSD7 e o RO8 da D-12» e ADR-0020:38 «28 requisitos implementados em 33».
- **Impacto:** Número diferente entre o relatório e o material da defesa num tema (entregável 4) em que o júri pode pedir a tabela.
- **Correção:** Escrever «33 requisitos (7 RSD, 8 RO, 9 RC, 9 RM)» nos dois sítios.
- **Verificação:** notas.md:185 diz «32 requisitos (6 RSD, 8 RO, 9 RC, 9 RM)» e rastreabilidade.md:9 «Os 32 requisitos». Mas o cap4_requisitos.md:252 diz «33 requisitos, já com o RSD7 e o RO8 da D-12», o ADR-0020 diz «28 requisitos implementados em 33», e o cap. 4 tem RSD1 a RSD7. Fora da dimensão, docs/relatorio/montagem/relatorio_consolidado*.md:862/851 ainda dizem «32 requisitos»: é a montagem antiga do relatório.

#### DOC-10

**Referências ficheiro:linha desatualizadas no plano de estudo, numa resposta e no ADR-0009**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/apresentacao/notas.md:106`
- **Evidência:** notas.md:106 «src/main_etl.py:188 (verificar_modo), :226 (carregar_fonte), :304 (etapa_factos_internos), :452-455 (argumentos)»: hoje são 195, 233, 311 e 581-584. :119 Q07/Q08/Q10 «:103», «:276», «:348» → 110, 283, 355. :132 loader.py «:195», «:190 (carregar_facto)» → 203, 198. :160 «:352» → 359. :228 deteccao_precoce «:43», «:62», «:90» → 58, 77, 105; main_analise «:47», «:141» → 51, 151. :245 previsao «:92», «:121», «:152» → 98, 128, 159; avaliacao «:25», «:42» → 29, 46. :268 provisionar «:183», «:235», «:262» → 236, 364, 404. :293 integridade «:45» → 47. :69 docker-compose.yml «:16-78» (os serviços estão em 22-112). perguntas-dificeis.md:68 «loader.py:118 e :195 (IS DISTINCT FROM)» → 118 e 203. ADR-0009:48 «deteccao_precoce.py:48-55» cai hoje nas funções smape e rmse (44 e 52).
- **Impacto:** Ao estudar, ou ao mostrar o código ao júri, abre-se a linha errada. Na defesa, isso parece falta de domínio do código.
- **Correção:** Trocar os números de linha por nomes de função (por exemplo `main_etl.py` → `verificar_modo`), que não mudam quando o código muda. Em alternativa, atualizá-los todos de uma vez com um verificador simples.
- **Verificação:** Verifiquei por grep. main_etl.py: verificar_modo 195, carregar_fonte 233, etapa_factos_internos 311, etapa_google_trends 359, add_argument 581-584, Q07 110, Q08 283, Q10 355. loader.py: IS DISTINCT FROM em 118 e 203, carregar_facto 198. deteccao_precoce.py: precisao_top 58, previsoes_por_corte 77, avaliar 105. main_analise.py: HORIZONTE_PRODUTO 51, _deteccao 151. provisionar.py: provisionar 236, seguranca 364, verificar 404. integridade.verificar 47. ADR-0009:48 «deteccao_precoce.py:48-55» cai hoje dentro de smape (44) e rmse (52). Baixo a severidade para baixo porque quase todas as referências trazem ao lado o nome da função entre crases, e quem estuda chega à função certa com uma pesquisa.

#### DOC-11

**Os documentos citam o CLAUDE.md como norma, mas o ficheiro está fora do repositório**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/rastreabilidade.md:9`
- **Evidência:** rastreabilidade.md:9 «É mantido segundo o `CLAUDE.md` §3» e :25 «`CLAUDE.md` §1» como evidência. Também em decisoes/README.md:3, ideias.md:3, notas.md:3, perguntas-dificeis.md:3, ADR-0002:9, ADR-0011:9, ADR-0012:3, ADR-0014:9 e :15, ADR-0015:9, ADR-0016:9 e ADR-0019:7. `git ls-files` não tem nenhum CLAUDE.md: o ficheiro está na pasta-mãe do clone. ADR-0019:7 «A hipótese H8 do `CLAUDE.md`»: o CLAUDE.md não numera hipóteses; o H8 é da auditoria (docs/auditoria/2026-11-08-auditoria-inicial.md:2250).
- **Impacto:** Quem lê o repositório no GitHub (o docente) não consegue seguir a referência, e uma linha de evidência da rastreabilidade aponta para um ficheiro inexistente.
- **Correção:** Substituir as citações pela fonte verificável: o enunciado para os requisitos, as convenções no README ou no decisoes/README para as regras, e a auditoria para o H8. A alternativa é versionar uma versão limpa das convenções, sem dados pessoais.
- **Verificação:** `git ls-files \| grep -i claude` não devolve nada: o CLAUDE.md está na pasta-mãe (TP/) e fica fora do repositório. As citações existem em rastreabilidade.md:9 e :25, decisoes/README.md, ideias.md, notas.md:3, perguntas-dificeis.md:3 e nos ADR-0002, 0011, 0012, 0014, 0015, 0016 e 0019. ADR-0019:7 diz «A hipótese H8 do `CLAUDE.md`», mas o CLAUDE.md (§7) não numera hipóteses: o H8 vem da auditoria (auditoria-inicial:464, :569, :686). O CLAUDE.md contém os nomes dos membros, por isso versioná-lo tal como está não é boa opção (needs_user).

#### DOC-12

**Referências a ADR-R e a ramos por integrar depois da aceitação e da integração**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/decisoes/ADR-0019-reviews-amazon-mongodb.md:74`
- **Evidência:** ADR-0019:74 «substitui… ADR-R-0003… e ADR-R-0018…, que têm de ser revistos antes de serem aceites», mas ADR-0003:3 e ADR-0018:3 estão «Aceite a 2026-11-11», revistos com a D-01a. ADR-0006:28 «ver ADR-R-0003». ideias.md:11 «Implementada a 2026-11-09 no ramo `p01-reviews-mongodb` (PR #1, por integrar)» e fase9_reviews.md:3 «implementada… no ramo `p01-reviews-mongodb`», mas o PR #1 foi integrado (b826bd8 «Merge pull request #1»).
- **Impacto:** Inconsistências pequenas, mas visíveis a quem percorre os ADR e as propostas.
- **Correção:** ADR-0019:74: «revistos e aceites a 2026-11-11 como ADR-0003 e ADR-0018». ADR-0006:28: ADR-R-0003 → ADR-0003. ideias:11 e fase9:3: «integrada no main (PR #1)».
- **Verificação:** Confirmei ADR-0019:74 («ADR-R-0003... e ADR-R-0018..., que têm de ser revistos antes de serem aceites»), ADR-0006:28 («ver ADR-R-0003») e ideias.md:11 («(PR #1, por integrar)»). fase9_reviews.md:3 diz «implementada a 09/11/2026 no ramo `p01-reviews-mongodb`»: não é falso, mas não diz que foi integrada. O ADR-0003 e o ADR-0018 foram aceites a 11/11 (decisoes/README.md:42-45), e o PR #1 foi integrado (b826bd8). O mesmo tipo de referência «ADR-R-0017» aparece em perguntas-dificeis.md:27, já incluído no DOC-02.

#### DOC-13

**fase10 ainda fala de 13 ficheiros SQL e de 6 dashboards principais**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/fase10_microlotes.md:23`
- **Evidência:** fase10_microlotes.md:23 «aplica o esquema completo (os 13 ficheiros de `database/dw/`)», mas criar_dw.py:25-28 tem 15 (até 15_vista_loja_semana.sql) e main_microlotes.py:173 usa criar_dw.criar. :39 «As 6 dashboards principais»; :128 «`python -m src.metabase.provisionar` \| 6 dashboards». Depois da D-12 são 7 (notas.md:251).
- **Impacto:** A tabela de comandos promete um resultado diferente do que se vê ao correr o comando.
- **Correção:** Escrever «15 ficheiros» e «7 dashboards», ou deixar uma nota de data como a de fase7_metabase.md:142.
- **Verificação:** fase10_microlotes.md:23 diz «os 13 ficheiros de `database/dw/`», mas criar_dw.py:24-27 tem 15 em FICHEIROS_SQL e main_microlotes.py:173 importa criar. :39 diz «As 6 dashboards principais» e :128 «6 dashboards», quando hoje são 7 (README.md:14 e :123). O documento foi escrito com a D-02, antes da D-09 e da D-12. O fase7_metabase.md:142 já tem a nota de data que se propõe copiar.

#### DOC-14

**Tamanhos e tempos divergentes entre ADR, README e medições atuais**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/decisoes/ADR-0001-dois-servidores-postgresql.md:13`
- **Evidência:** ADR-0001:13 «origem 863 MB + DW 1,8 GB» e :40 «Cerca de 2,7 GB», contra validacao_e2e.md:32 «DW 2,3 GB», ADR-0018:12 «o DW ocupa 2,3 GB» e perguntas-dificeis.md:11. ADR-0002:15 «`raw` duplica a origem (≈ 679 MB)», contra ideias.md:111 «a `raw` ocupa 1 179 MB dos 2 311 MB do DW» (P-03). README.md:99 importar_origem «(~1 min)», contra ADR-0001:25 «≈ 4 min de importação» (a auditoria mediu 214 s: auditoria-inicial:760 «Não reproduzido»). ADR-0002:32 «database/dw/01–11» e rastreabilidade.md:27 «database/dw/01–12», contra 01–15 (README.md:49).
- **Impacto:** Números diferentes para a mesma grandeza em documentos atuais. Um júri atento nota a diferença entre 1,8 e 2,3 GB, ou entre 1 e 4 min.
- **Correção:** Atualizar o ADR-0001 para 2,3 GB (≈ 3,2 GB no total), o ADR-0002 para ≈ 1,2 GB na raw (remetendo para a P-03) e o README para ≈ 3,5–4 min. Escrever «01–15» no ADR-0002 e na rastreabilidade.
- **Verificação:** Com o Grep (o texto usa espaços inseparáveis), confirmei ADR-0001:13 «origem 863 MB + DW 1,8», :25 «≈ 4 min de importação», :40 «Cerca de 2,7 GB», ADR-0002:15 «duplica a origem (≈ 679 MB)» e ADR-0002:32 «database/dw/01–11». Do outro lado: validacao_e2e.md:32 «DW 2,3 GB», ADR-0018:12 «o DW ocupa 2,3 GB», ideias.md:111 «1 179 MB dos 2 311 MB», README.md:99 «(~1 min)» contra a auditoria-inicial:309 «importar_origem \| 214,0 s», e rastreabilidade.md:27 «database/dw/01–12». Os valores dos ADR eram certos à data da auditoria, antes da Fase 9 e da P-03, mas hoje convivem com valores diferentes para as mesmas grandezas.

#### DOC-15

**«Como executar» da Fase 1 manda correr todos os testes como se fossem 2–3 min**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/fase1_origem.md:126`
- **Evidência:** fase1_origem.md:126 «python -m pytest  # todos os testes (inclui 2 lentos, ~2–3 min)» e :127 «-m "not lento"  # versão rápida». Hoje a recolha tem 314 testes, 6 `lento` e 5 `completo`. O README.md:184 avisa que os `lento` «apagam e recriam a base de origem» e criam bases temporárias, e :147 recomenda «not lento and not completo».
- **Impacto:** Quem seguir a secção «Como executar» recria a base de origem e espera muito mais do que o anunciado. A versão «rápida» ainda inclui os testes `completo`.
- **Correção:** Remeter para o README («Testes») ou trocar por `python -m pytest -m "not lento and not completo"` e `-m unitario`, com o aviso de que os `lento` são destrutivos.
- **Verificação:** fase1_origem.md:126 diz «python -m pytest  # todos os testes (inclui 2 lentos, ~2–3 min)» e :127 «-m "not lento"  # versão rápida». A recolha atual dá 314 testes, 6 lento e 5 completo, e o README.md:183-184 avisa que os lento apagam e recriam a origem (≈ 9 min nos da Fase 10). A «versão rápida» da Fase 1 deixa entrar os 5 testes completo, que carregam o histórico todo.

#### DOC-16

**fase4 ainda afirma que todas as fontes são estruturadas**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/fase4_google_trends.md:206`
- **Evidência:** fase4_google_trends.md:206 «Todas as fontes são estruturadas, e isso deve ser declarado na análise crítica.», sem nota de atualização. Desde a P-01/ADR-0019, as reviews (JSON) são semiestruturadas e o texto é não estruturado (perguntas-dificeis.md:21).
- **Impacto:** Um documento atual contradiz a resposta principal sobre a variedade.
- **Correção:** Acrescentar uma nota: «Até à Fase 9. Desde o ADR-0019, as reviews da Amazon são a fonte semiestruturada (fase9_reviews.md).»
- **Verificação:** fase4_google_trends.md:206 diz «Todas as fontes são estruturadas, e isso deve ser declarado na análise crítica.» A frase está na secção «12. Notas para o relatório» e não tem nota de atualização (o grep a ADR-0019, «Fase 9» e «semiestrutur» no ficheiro não dá nada). É uma instrução para o relatório que hoje está errada. O problema correspondente no cap. 5 (:59) já é conhecido.

#### DOC-17

**Glossário diz dias 14 a 84, as perguntas dizem 14 a 83**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/glossario.md:28`
- **Evidência:** glossario.md:28 «prever as vendas dos dias 14 a 84»; perguntas-dificeis.md:87 «as unidades dos dias 14 a 83»; src/analise/variaveis.py:7 «[origem, origem + 70 dias)», ou seja, 70 dias a contar do dia 14, com o fim exclusivo (a coluna chama-se alvo_d14_d84).
- **Impacto:** Divergência pequena numa definição que o júri pode pedir.
- **Correção:** Escrever «dias 14 a 83 (70 dias)» no glossário.
- **Verificação:** glossario.md:28 diz «dias 14 a 84». variaveis.py:7 define o alvo como [origem, origem + 70 dias), com a origem no dia 14, e main_analise.py:51 tem o comentário «D+14 a D+83». perguntas-dificeis.md:87 e notas.md:220 dizem «14 a 83». O nome da coluna (alvo_d14_d84) usa o fim exclusivo, e por isso o número diverge.

#### DOC-18

**A árvore do README começa numa pasta com outro nome**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `README.md:43`
- **Evidência:** README.md:43 «visuelle-tendencias/». O repositório remoto chama-se Engenharia-de-Sistemas-de-Dados (git remote -v), e é esse o nome da pasta criada pelo clone.
- **Impacto:** Pequena confusão para quem segue o README depois de clonar.
- **Correção:** Escrever «Engenharia-de-Sistemas-de-Dados/», ou «<raiz do repositório>/».
- **Verificação:** README.md:43 diz «visuelle-tendencias/», mas git remote -v dá origin .../Engenharia-de-Sistemas-de-Dados.git. O nome antigo ficou dos documentos históricos (proposta_tecnica.md:308, contexto_novo_chat.md:275).

### LING — Língua, estilo e referências

#### LING-01

**ZAZA vs Nuna Lie: além dos capítulos, a capa, o Resumo, as figuras 7.3–7.8 e uma ajuda da linha de comandos ainda mostram a Nuna Lie como empresa**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/montagem/capa.html:6`
- **Evidência:** Já conhecido nos capítulos (confirmado: cap1:15 «Caso de estudo: a Nuna Lie», cap1:19, :23, :79; cap2:9, :11, :127, :203; cap3:19; cap4:68; cap5:20, :168; cap10:7; zero ocorrências de «ZAZA» em docs/relatorio/cap*.md). Locais a mais: capa.html:6 e 00_capa.html:4 «Deteção Precoce de Tendências e Previsão da Procura na Nuna Lie»; montagem/01_resumos.md:3 «numa retalhista de moda rápida, a Nuna Lie» e :26 «at a fast-fashion retailer, Nuna Lie»; figuras fig7_3…fig7_8 capturadas a 31/10 (cap7:416) com a coleção antiga: em fig7_7_dashboard5_google_trends.png o cabeçalho mostra «Nuna Lie — Tendências e Previsão (ESD 2026/27)» (nome mudado a 2026-11-11, src/metabase/dashboards.py:11-12); src/main_analise.py:271 «Análise do projeto Visuelle» contra src/main_etl.py:580 «ETL do projeto ZAZA»; docs/relatorio/indice_proposto.md:36 «1.2 A empresa: Nuna Lie».
- **Impacto:** O júri vê na capa, no Resumo e nas capturas uma marca real como empresa do caso, contra o ADR-0017 e a «empresa a idealizar» do enunciado; as figuras ficariam incoerentes com o texto mesmo depois de reescrito.
- **Correção:** Na reescrita com o modelo do docente: título da capa «… na ZAZA», Resumo/Abstract com a ZAZA (dados da Nuna Lie via Visuelle 2.0), recapturar as figuras 7.3–7.8 com a coleção ZAZA (junto com a figura do dashboard 7 que falta), mudar a descrição do argparse de main_analise para «Análise do projeto ZAZA (dados do Visuelle 2.0)».
- **Verificação:** Todos os locais confirmados: capa.html:6 e 00_capa.html:4 «…Previsão da Procura na Nuna Lie»; 01_resumos.md:3 «a Nuna Lie» e :26 «Nuna Lie»; zero ocorrências de «ZAZA» em docs/relatorio; main_analise.py:271 «Análise do projeto Visuelle» contra main_etl.py:580 «ETL do projeto ZAZA»; indice_proposto.md:36. Abri fig7_7_dashboard5_google_trends.png: o cabeçalho mostra a coleção «Nuna Lie — Tendências e Previsão (ESD 2026/27)», que é a COLECAO_ANTIGA de dashboards.py:12. A mesma figura mostra também «Este painel» e o valor «valida» sem acento (ver LING-17). É conhecido nos capítulos. Na capa, no Resumo, nas figuras e na ajuda do argparse é novo, mas pertence à mesma tarefa D-04.

#### LING-02

**Afirmações de «só dados estruturados» e regras Q01–Q10 em mais sítios do que os conhecidos; a linha do cap. 3 é a 161, não a 159**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap5_sistemas_de_dados.md:59`
- **Evidência:** Confirmado: cap5:59 «Não existem fontes semiestruturadas nem não estruturadas». O texto do MongoDB está em cap3_planeamento.md:161 «Ficaram de fora…: MongoDB, Spark, Kafka» (a 159 é a lista de bibliotecas Python; rastreabilidade.md:28 e :42 citam «l. 159»). Locais a mais: cap1:103 «dados estruturados: o Google Trends cumpre o requisito… não pelo formato»; cap1:108 «imagens, meteorologia e dados não estruturados» como excluídos; cap8:68 «Foram excluídos de propósito (D3): bases não relacionais»; cap9:55 «Só dados estruturados»; 01_resumos.md:5-10 (sistema sem reviews nem MongoDB); catálogo «Q01–Q10» em cap4:156, cap5:141, cap6:32, cap8:80, anexos/C_regras_qualidade.md:7, anexos/A_dicionario_dados.md:412 e montagem/02_siglas.md:29, quando a base tem Q11–Q13 (database/dw/12_reviews.sql:15-19).
- **Impacto:** O relatório contradiz o sistema entregue num requisito central do enunciado (diversidade estrutural), num erro que o júri apanha logo no Resumo e no cap. 1.
- **Correção:** Na integração do MongoDB nos cap. 3, 5 e 6, rever também cap1:103/108, cap4:84/156, cap5:139, cap8:68/80, cap9:55, o Resumo, o Anexo C (com Q11–Q13), o índice de anexos, o Anexo F:39, a figura 3.3 (.mmd e .png) e 02_siglas.md:29. Em rastreabilidade.md, mudar «l. 159» para «l. 161» (ou citar a secção e não a linha).
- **Verificação:** Confirmado: cap5:59 «Não existem fontes semiestruturadas nem não estruturadas». O texto do MongoDB está em cap3:161 («Ficaram de fora… MongoDB»), não na 159, e rastreabilidade.md:42 cita «cap. 3, l. 159». Confirmados também cap1:103, cap1:108, cap8:68 («bases não relacionais»), cap9:55 e as menções «Q01–Q10», contra 12_reviews.sql:15-19 (Q11–Q13). Locais a mais que o revisor não listou: cap4:84 e :156; anexos/00_indice_anexos.md:11; anexos/F_auditoria_validacao.md:16 e :39 («só dados estruturados»); figuras/fig3_3_processos.mmd:4 «qualidade Q01–Q10» (entra numa figura); apresentacao/perguntas-dificeis.md:199 «regras Q01 a Q10». Na cap. 5:139, «5 dimensões, 6 factos» não conta dw.fact_opiniao_atributo.

#### LING-03

**Verbos proibidos «garantir» e «assegurar» ainda presentes no relatório e em documentos atuais**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap6_integracao.md:306`
- **Evidência:** Capítulos: cap1_introducao.md:68 «Também é preciso garantir que»; cap5:214 «o que assegura que»; cap5:267 «Uma restrição CHECK garante»; cap6:91 «A garantia de que» (substantivo); cap6:235 «garantido por um índice único»; cap6:244 «que a base de origem garante às fontes internas»; cap6:250 «garantir que o ficheiro é o esperado»; cap6:306 «Quatro mecanismos asseguram»; cap7:15 «não desempenho garantido fora da amostra»; cap7:95 «garantido por CHECK na tabela». Outros atuais: fase0_ambiente.md:13 «e garantir que»; fase4_google_trends.md:112 «Os CHECK garantem»; fase5_analise.md:322 e fase6_previsao.md:235 «Como se garante»; validacao_e2e.md:23 «Como foi garantida»; comentários de código src/bootstrap/importar_origem.py:5 «Garantias:» e src/etl/extratores/extract_origem.py:87 «garantir datas». Gerados (desatualizados): montagem/relatorio_consolidado.md:168, :723, :1127, :1180, :1335, :1479, :1488, :1494, :1568, :1695, :1781, :2081 e as mesmas frases em relatorio_consolidado_docx.md. Sem ocorrências em README, ADR, apresentação, glossário, rastreabilidade, enquadramento_5v e dashboards.py. Históricos não assinalados: decisoes.md:99, proposta_tecnica.md:70 e :346.
- **Impacto:** Viola a regra de escrita do projeto (CLAUDE.md §9) no próprio relatório de entrega; o diário só verificou os ficheiros alterados, por isso os capítulos de 31/10 ficaram por rever.
- **Correção:** As reformulações propostas servem para os capítulos e as fases. Os comentários de código ficam opcionais (a regra do CLAUDE.md §9 só abrange a escrita académica). Depois, regenerar o consolidado (LING-11).
- **Verificação:** Confirmadas literalmente todas as ocorrências atuais com Grep -i: cap1:68, cap5:214, cap5:267, cap6:91, :235, :244, :250, :306, cap7:15, :95; fase0_ambiente.md:13, fase4_google_trends.md:112, fase5_analise.md:322, fase6_previsao.md:235, validacao_e2e.md:23; consolidados :723 e :2081. A auditoria inicial (C2a-08, C2b-06, A5-06) já as tinha listado e só se corrigiram a Tabela 7.19 (diario.md:363) e cap4:58; ideias.md não tem decisão para manter as restantes. Os dois comentários de código (importar_origem.py:5, extract_origem.py:87) não são escrita académica e deviam sair do achado.

#### LING-04

**«Amostra validada à mão» quando 77 dos 100 itens foram marcados por um modelo de linguagem**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/decisoes/ADR-0003-ambito-das-fontes.md:60`
- **Evidência:** ADR-0003:60 (Como explicar ao professor) «com 96 % de precisão numa amostra validada à mão»; ADR-0019:83 «100 correspondências atributo × produto verificadas à mão. Feito a 10/11/2026, com 23 itens marcados à mão e 77 por um modelo de linguagem» (contradiz-se na mesma frase); src/utils/verificar_fase9.py:9 «precisão da amostra marcada à mão», :214 (ajuda do argparse) «calcula a precisão a partir da amostra marcada à mão», :109 título «validação manual», reproduzido em docs/fase9_amostra_correspondencias.md:1; README.md:135 «para validação manual». Formulação correta em notas.md:176 «(23 marcadas à mão e 77 por um modelo de linguagem)», perguntas-dificeis.md:193 e fase9_amostra_correspondencias.md:5.
- **Impacto:** Declaração do uso de IA incoerente entre documentos; se repetida na defesa, o júri pode ler como ocultação do papel do modelo de linguagem na validação.
- **Correção:** Usar sempre a fórmula de notas.md:176: «amostra de 100 correspondências, 23 marcadas pelo grupo e 77 por um modelo de linguagem, com justificação». Mudar a ajuda e o título gerados por verificar_fase9 para «amostra para validação (manual ou assistida)».
- **Verificação:** Confirmado: ADR-0003:60 «96 % de precisão numa amostra validada à mão»; ADR-0019:83 «verificadas à mão… 23 itens marcados à mão e 77 por um modelo de linguagem»; verificar_fase9.py:8, :9, :109, :212 e :214 «validação manual» / «marcada à mão»; fase9_amostra_correspondencias.md:1; README.md:135. A formulação correta está em notas.md:176, ADR-0019:139 e fase9_amostra_correspondencias.md:5.

#### LING-05

**Hou et al. (2024) citado em vários documentos e ausente da bibliografia do relatório**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** minutos.
- **Local:** `docs/relatorio/bibliografia.md:11`
- **Evidência:** bibliografia.md:5-41 não tem a entrada. Citado em ADR-0003:83, ADR-0019:8 e :99 («Uso académico, com citação de Hou et al. (2024)»), glossario.md:12, notas.md:166, perguntas-dificeis.md:31; fase9_reviews.md:358 regista como pendente «entrada de Hou et al. (2024) na bibliografia». A entrada em APA 7 correta já existe em glossario.md:37 e ADR-0019:149. Também não há entrada para a documentação do MongoDB, quando a Tabela 8.2 cita a documentação de cada outra ferramenta (cap8:58, :64, :65).
- **Impacto:** A condição de uso das reviews declarada pelo próprio projeto é citar o artigo; ao integrar o MongoDB no relatório sem a entrada, a condição falha e a lista de referências fica incompleta.
- **Correção:** Ao escrever o texto do MongoDB, acrescentar Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024)… (copiar de glossario.md:37) entre «Humatics Lab» e «Hyndman» (ordem alfabética: Ho… vem depois de Hu…? Não: «Hou» vem antes de «Humatics», portanto entre «Grupo de trabalho NextByte» e «Humatics Lab») e a linha na tabela de correspondências.
- **Verificação:** A entrada de Hou et al. (2024) não está em bibliografia.md, mas hoje nenhum capítulo do relatório cita a fonte, por isso a lista está coerente com o texto atual. A falta já está registada como pendente: diario.md:86/121/148 («acrescentar Hou et al. (2024) à bibliografia») e fase9_reviews.md:358. Faz parte da integração do MongoDB, que já é conhecida. A entrada da documentação do MongoDB depende de ele entrar na Tabela 8.2 e não é, por enquanto, um erro. Os ADR, o glossário e as notas citam Hou et al. e têm a entrada completa (ADR-0019:149, glossario.md:37).

#### LING-06

**ADR chamam «anonimizados» aos identificadores que o relatório trata como pseudonimizados**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/decisoes/ADR-0014-dados-e-binarios-fora-do-git.md:64`
- **Evidência:** ADR-0014:64 (resposta ao júri) «a lista fechada de 3 identificadores anonimizados de clientes anómalos»; ADR-0020:13 «os talões identificam clientes anonimizados». O relatório adota o contrário: cap2:137 «trata o identificador como pseudonimizado, não como anónimo»; cap5:220 «um pseudónimo e não uma anonimização completa»; anexos/A_dicionario_dados.md:7. Os comentários SQL (database/sources/origem_schema.sql:39, database/dw/06_factos_internos.sql:247) mantêm «anonimizados» de propósito, explicados no Anexo A:7.
- **Impacto:** Na defesa, a resposta preparada do ADR-0014 contradiz a posição jurídica do cap. 2 (RGPD, considerando 26), um ponto que um júri atento explora.
- **Correção:** Escrever «pseudonimizados» em ADR-0014:64, ADR-0020:13 e ideias.md:144.
- **Verificação:** Confirmado: ADR-0014:64 «3 identificadores anonimizados de clientes anómalos» e ADR-0020:13 «os talões identificam clientes anonimizados», contra cap2:137, cap5:220 e anexos/A_dicionario_dados.md:7. Há mais uma ocorrência num documento atual: ideias.md:144 «O histórico do Git continua a ter o identificador, que é anonimizado» (proposta P-03). As ocorrências em proposta_tecnica.md:160 são históricas.

#### LING-07

**Texto visível do dashboard 6 e materiais da defesa dizem Q01–Q10, mas a quarentena tem Q01–Q13**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/metabase/dashboards.py:120`
- **Evidência:** dashboards.py:120 «Problemas detetados pelo ETL (regras Q01–Q10)», no dashboard que lista todas as regras de dw.vw_qualidade_quarentena (database/dw/11_vistas_bi.sql:84-89), incluindo Q11 com 11 013 reviews repetidas (enquadramento_5v.md:21); montagem/02_siglas.md:29 «Q01–Q10 \| regras de qualidade de dados»; apresentacao/notas.md:112 «dez regras (Q01 a Q10)» e :121, contra notas.md:311 «regras Q01 a Q13» e glossario.md:24 «Q01 a Q13».
- **Impacto:** O texto do dashboard contradiz a tabela que está por baixo dele, e as notas de estudo dão dois números diferentes para o mesmo catálogo.
- **Correção:** Mudar dashboards.py:120 para «regras Q01–Q13» e reprovisionar; atualizar 02_siglas.md e o bloco 4 das notas (treze regras, com Q11–Q13 das reviews).
- **Verificação:** Confirmado: dashboards.py:120 «(regras Q01–Q10)» no texto do dashboard 6, cuja vista dw.vw_qualidade_quarentena (11_vistas_bi.sql:84-89) junta todas as regras de ctl.regra_qualidade, Q11–Q13 incluídas. Confirmados também 02_siglas.md:29, notas.md:112 e :121 («dez regras»), contra notas.md:311 e glossario.md:24 («Q01 a Q13»). Local a mais: perguntas-dificeis.md:199 «tratado pelas regras Q01 a Q10». A figura 7.8 (31/10) mostra o texto antigo.

#### LING-08

**Contagens antigas: «seis dashboards» no Resumo e noutros textos atuais, «6 factos» no README**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/01_resumos.md:10`
- **Evidência:** 01_resumos.md:10 «seis dashboards no Metabase» e :33 «six read-only Metabase dashboards», contra cap7:374 «Os sete dashboards», cap10:13 «sete dashboards», cap8:64 «7 dashboards»; anexos/I_inventario_scripts.md:67 «223 \| especificação dos 6 dashboards» (o ficheiro tem 291 linhas e 7 dashboards); ADR-0012:27 «reconstruir os 6 dashboards (43 cartões)» e :37 «criar os seis dashboards por código» (secção «Como explicar ao professor»); README.md:32 «5 dimensões + 6 factos» e perguntas-dificeis.md:42 «para os seis factos», quando existe o 7.º facto dw.fact_opiniao_atributo (database/dw/12_reviews.sql).
- **Impacto:** O Resumo é a primeira página que o júri lê e contradiz o cap. 7; as respostas de estudo levam números errados para a defesa.
- **Correção:** Resumo/Abstract: «sete dashboards… com acesso por perfil» / «seven»; Anexo I: 7 dashboards e contagem de linhas atual; ADR-0012 com nota datada (7 dashboards, 47 cartões); README e pergunta 6 com 7 factos.
- **Verificação:** Confirmado: 01_resumos.md:10 «seis dashboards» e :33 «six», contra cap7:374 e cap10:13 «sete dashboards». Anexo I:67 «223 \| especificação dos 6 dashboards»: o ficheiro tem hoje 291 linhas (Get-Content .Count). ADR-0012:27 «6 dashboards (43 cartões)» e :37 «os seis dashboards»; README.md:32 «5 dimensões + 6 factos»; perguntas-dificeis.md:42 «os seis factos». Locais a mais: notas.md:59 «modelo em estrela, com seis tabelas de factos» e cap5:139 «5 dimensões, 6 factos» (o 7.º facto vem do MongoDB e está ligado à lacuna conhecida do cap. 5).

#### LING-09

**Período-alvo da deteção precoce descrito como D+14 a D+84 em vez de D+14 a D+83**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** minutos.
- **Local:** `src/analise/catalogo_modelos.py:12`
- **Evidência:** catalogo_modelos.py:12 «entre D+14 e D+84» (conteúdo de dim_modelo.alvo); database/dw/08_factos_analiticos.sql:82 «fidelizadas entre D+14 e D+84» (comentário de fact_previsao); anexos/A_dicionario_dados.md:197, :257 e :269 «D+14 a D+84»; glossario.md:28 «prever as vendas dos dias 14 a 84». No resto: cap7:93 «D+14 a D+83 (70 dias…)», src/main_analise.py:51, dashboards.py:81, :93, :168, :186, database/dw/09_ml.sql:56, ADR-0010:62 «dias 14 a 83».
- **Impacto:** Duas definições do alvo no dicionário de dados e no glossário; quem confrontar o Anexo A com o cap. 7 encontra 71 dias num lado e 70 no outro.
- **Correção:** Corrigir o glossário para «dias 14 a 83». Nos restantes, escrever «[D+14, D+84)» ou «D+14 a D+83 (70 dias)». Se se mudar o texto de catalogo_modelos.py:12 e o comentário SQL, regenerar o Anexo A. A coluna alvo_d14_d84 pode manter o nome, com uma nota.
- **Verificação:** O código define o alvo como [origem, origem + 70 dias) (variaveis.py:7 e :24, DIAS_ALVO = 70), ou seja, os dias 14 a 83. «Entre D+14 e D+84» lê-se como intervalo semiaberto e coincide com o nome da coluna ml.variaveis_produto_d14.alvo_d14_d84 (09_ml.sql:49) e com catalogo_modelos.py:4 «D14–D84». Não é um erro de dados: é uma convenção de notação por explicitar. A única formulação errada sem ambiguidade é glossario.md:28 «prever as vendas dos dias 14 a 84» (71 dias). Evidência confirmada: catalogo_modelos.py:12, 08_factos_analiticos.sql:82, Anexo A:197, :257 e :269.

#### LING-10

**Materiais da defesa com respostas desatualizadas, contraditórias e remissões para rascunhos ADR-R**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/apresentacao/perguntas-dificeis.md:100`
- **Evidência:** perguntas-dificeis.md:23 «Falta: a implementação (16 a 29/11)» (implementada a 09/11); :27 «ADR-R-0017» (é o ADR-0017); :100-102 «ainda não foram avaliados… Falta: D-03», contra a própria pergunta 15 (:96, persistência dos alertas medida) e ideias.md:178 (D-03 feita a 10/11); :133 «há 18 ADR retroativos por aprovar» e :135, contra decisoes/README.md:47 (todos aceites); notas.md:10 «Os ADR-R são rascunhos retroativos… estado Proposta»; ADR-0006:28 «ver ADR-R-0003»; ADR-0019:74 «ADR-R-0003… e ADR-R-0018…, que têm de ser revistos antes de serem aceites».
- **Impacto:** Com os ensaios (D-14) entre 7 e 18/12, quem estuda por estas fichas responde ao júri com estados errados (por exemplo, que os alertas por atributo não foram avaliados).
- **Correção:** Rever as entradas «Falta» resolvidas, corrigir as respostas 2, 16 e 22, substituir ADR-R-00NN por ADR-00NN e atualizar o parágrafo inicial das notas.
- **Verificação:** Confirmado em perguntas-dificeis.md: :23 «Falta: a implementação (16 a 29/11)»; :27 «ADR-R-0017»; :100-102 «ainda não foram avaliados… Falta: D-03», contra a resposta 15 (:96, persistência medida) e ideias.md:178 (D-03 feita a 2026-11-10); :133 «há 18 ADR retroativos por aprovar» e :135, contra decisoes/README.md (todos aceites a 10–11/11). Também notas.md:10 («ADR-R… estado Proposta»), ADR-0006:28 «ver ADR-R-0003» e ADR-0019:74 «têm de ser revistos antes de serem aceites». O cabeçalho (:3) pede que se atualize cada «Falta» resolvida, e isso não foi feito.

#### LING-11

**Relatório consolidado versionado é de 01/11 e contradiz os capítulos atuais**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/relatorio_consolidado.md:2081`
- **Evidência:** Só o commit inicial 2641f0f (01/11) toca no ficheiro; os capítulos mudaram depois (93bd9fb, 9d8991b, 5b3f913, fa09862). Exemplos: relatorio_consolidado.md:723 «garantir cargas corretas e completas» contra cap4_requisitos.md:108 «manter as cargas corretas e completas»; :2081 «Tabela 7.19 — Distinções garantidas nos dashboards» contra cap7:404 «Distinções nos dashboards»; o mesmo em relatorio_consolidado_docx.md:712 e :2070. verificacao_visual.md:11 apresenta-o como «fonte única montada… (não editar: é gerada)».
- **Impacto:** Quem abrir o consolidado (ou o usar para aplicar o modelo do docente) lê texto antigo, com os verbos proibidos e contagens anteriores à D-12.
- **Correção:** Regenerar com montar.py depois das correções, ou retirá-lo do índice do Git e gerá-lo só na release, como o PDF e o DOCX (ADR-0014).
- **Verificação:** git log: o único commit que toca em relatorio_consolidado.md e relatorio_consolidado_docx.md é o 2641f0f (2026-11-01); o cap. 7 mudou depois (93bd9fb e 9d8991b, a 10/11). Confirmados :723 «garantir cargas corretas e completas» contra cap4:108 «manter as cargas…» e :2081 «Distinções garantidas» contra cap7:404. O consolidado conserva também «D+14 e D+84» e toda a narrativa da Nuna Lie. verificacao_visual.md:11 apresenta-o como «fonte única montada… (não editar: é gerada)». Os dois ficheiros estão no índice do Git (git ls-files).

#### LING-12

**Número do grupo e nomes em falta; a capa só tem 4 linhas para um grupo de 5**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos. (já conhecido antes da auditoria; depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/montagem/capa.html:9`
- **Evidência:** Confirmado o conhecido: cap3_planeamento.md:36 «[nomes dos membros a inserir]»; rastreabilidade.md:56 «(Grupo XX)». Acresce: capa.html:9-13 e 00_capa.html:7-11 «Grupo n.º [ __ ]» com apenas quatro linhas «[Nome completo] \| [n.º de aluno]».
- **Impacto:** Se a capa provisória servir de base, um membro fica de fora; o assunto do e-mail de entrega exige o número do grupo.
- **Correção:** Pedir ao utilizador o número do grupo, os 5 nomes completos e os números de aluno; acrescentar a 5.ª linha à capa (ou usar a do modelo do docente).
- **Verificação:** Confirmado: capa.html:9-13 tem «Grupo n.º [ __ ]» e só quatro linhas «[Nome completo] \| [n.º de aluno]» para um grupo de 5. capa.html:15 diz ainda «Versão consolidada provisória — 01/11/2026». Também cap3_planeamento.md:36 «[nomes dos membros a inserir]» e rastreabilidade.md:56 «(Grupo XX)». A parte conhecida depende do utilizador.

#### LING-13

**Skenderi et al. (2022) sem DOI e com páginas da versão CVF em vez da versão IEEE**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/bibliografia.md:35`
- **Evidência:** bibliografia.md:35 termina em «(pp. 2241–2246). https://openaccess.thecvf.com/…pdf»; o mesmo em glossario.md:39. O registo Crossref (consultado nesta auditoria) dá DOI 10.1109/CVPRW56347.2022.00245, «2022 IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW)», páginas 2240–2245. A nota de verificação (bibliografia.md:53) só diz «páginas 2241–2246».
- **Impacto:** A APA 7 pede o DOI quando existe; a entrada principal do relatório (o dataset) fica com páginas que não coincidem com a versão publicada pelo IEEE.
- **Correção:** Usar a versão IEEE: «(pp. 2240–2245). IEEE. https://doi.org/10.1109/CVPRW56347.2022.00245», ou manter a CVF e acrescentar o DOI com nota; aplicar o mesmo no glossário.
- **Verificação:** Confirmei o registo na API pública da Crossref (works/10.1109/CVPRW56347.2022.00245): título «The multi-modal universe of fast-fashion: the Visuelle 2.0 benchmark», «2022 IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW)», páginas 2240-2245. bibliografia.md:35 e glossario.md:39 dão «pp. 2241–2246» e o URL da CVF, sem DOI. A nota de verificação (:53) não indica a fonte das páginas.

#### LING-14

**Hyndman e Athanasopoulos (2021) citado sem entrada; métodos e bibliotecas citados de forma desigual**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/decisoes/ADR-0011-previsao-e-protocolo-de-avaliacao.md:103`
- **Evidência:** ADR-0011:103 «Hyndman e Athanasopoulos (2021)» sem entrada em bibliografia.md nem no ADR (só aparece no documento histórico docs/auditoria/2026-11-08-auditoria-inicial.md:2898). No relatório, o sazonal ingénuo, o ETS, o sMAPE e o RMSE (cap7:181, Tabela 7.12) não têm referência metodológica; na Tabela 8.2, pandas, scikit-learn e statsmodels têm citação (cap8:59, :61, :63) e NumPy, SciPy, SQLAlchemy, psycopg2 e pytest não (cap8:59, :60, :62, :66).
- **Impacto:** Referências incompletas num ADR aceite e critério de citação desigual na justificação das ferramentas.
- **Correção:** Acrescentar Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3.ª ed.). OTexts. https://otexts.com/fpp3/ e citá-lo no cap. 7 (7.3 e Tabela 7.12); na Tabela 8.2, citar NumPy (Harris et al., 2020) e SciPy (Virtanen et al., 2020) ou declarar que só se citam as bibliotecas de modelação.
- **Verificação:** ADR-0011:103 cita «Hyndman e Athanasopoulos (2021)» e a entrada completa só existe no documento histórico 2026-11-08-auditoria-inicial.md:2898. Na Tabela 8.2 (cap8:59-66), confirmei que pandas, scikit-learn e statsmodels têm citação e NumPy, SciPy, SQLAlchemy, psycopg2 e pytest não têm. A falta de referência metodológica para o sazonal ingénuo, o ETS e o sMAPE é uma sugestão de melhoria, não um erro.

#### LING-15

**Listas de referências no fim dos capítulos divergem da bibliografia aprovada**

- **Severidade:** Cosmético (o revisor propôs baixo). **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap1_introducao.md:143`
- **Evidência:** cap1:143 «Universidade do Minho, Mestrado em Inteligência Artificial (2026). *Engenharia de Sistemas de Dados: enunciado do trabalho prático 2026/27*», contra bibliografia.md:39 «(2026a). *Enunciado do trabalho prático: Conceção e implementação…*» (título do enunciado); cap2:212-214 «Metabase (s.d.)», «Docker Inc. (s.d.)», «PostgreSQL… (s.d.)» sem -a/-b, quando o texto cita s.d.-b/s.d.-a; cap8:290-295 sem DOI, «Scikit-learn: machine learning» em minúscula depois dos dois pontos, «Metabase (s.d.)», «Docker Compose documentation»; cap1:142 e cap2:209 põem em itálico o título do artigo e não o das atas. montar.py:15-17 retira estas secções, por isso não chegam ao PDF.
- **Impacto:** Quem passar os capítulos à mão para o modelo do docente pode copiar referências incoerentes com a lista final.
- **Correção:** Substituir cada lista local por «Ver bibliografia.md» ou apagá-las, mantendo só as «Fontes internas».
- **Verificação:** Confirmado: cap1:143 «Universidade do Minho, Mestrado em Inteligência Artificial (2026). *Engenharia de Sistemas de Dados: enunciado…*»; cap2 lista «Metabase (s.d.)», «Docker Inc. (s.d.)» e «PostgreSQL… (s.d.)» sem -a/-b; cap8 tem «Scikit-learn: machine learning» e «Docker Compose documentation», sem DOI. montar.py (tirar_referencias_do_capitulo) retira estas secções, por isso não chegam ao PDF. O título «(para a bibliografia)» já as marca como notas de trabalho. É cosmético; o risco só existe se alguém as copiar à mão.

#### LING-16

**Códigos D-xx e ADR usados no relatório sem definição; D1–D10 e D-01–D-14 confundem-se**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/montagem/02_siglas.md:13`
- **Evidência:** 02_siglas.md:13 só define «D1–D10 \| decisões de arquitetura» e não define ADR. O relatório usa D-03, D-07, D-08, D-09 e D-12 (cap3:143, :198; cap4:83, :112, :116, :128, :150, :226, :252; cap7:278, :376, :416; cap8:125, :127; cap9:94; anexos/H_guia_instalacao.md:3, :10) e ADR-0011/0015/0016/0020 (cap3:143, cap7:278, :376, cap8:127, cap4:83). Em enquadramento_5v.md, a mesma sigla tem dois sentidos: :3 «decisão D-02» (velocidade) e :28 «achado D-02 da auditoria» (retenção da raw).
- **Impacto:** O leitor do relatório não sabe o que é «decisão D-12» nem distingue D9 (implementação) de D-09 (auditoria).
- **Correção:** Acrescentar às siglas «D-01–D-14: decisões da auditoria de 08/11/2026» e «ADR: registo de decisão de arquitetura», ou citar no relatório só o ADR; em enquadramento_5v.md:28 remeter para a proposta P-03.
- **Verificação:** 02_siglas.md só define «D1–D10 \| decisões de arquitetura» (:13) e não define «ADR» nem «D-01–D-14». Há 18 ocorrências de D-0x/D-1x/ADR-00xx em 7 capítulos (Grep count). enquadramento_5v.md:3 usa «decisão D-02» (velocidade) e :28 «achado D-02 da auditoria» (retenção da raw): a mesma sigla com dois sentidos.

#### LING-17

**Textos visíveis: «painel» por dashboard, género de «dashboard» variável, «vs»/«versus» e valores sem acento**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `src/metabase/dashboards.py:114`
- **Evidência:** dashboards.py:114 «Este painel só mostra as séries» (no projeto, painel é ml.painel_par_semana, glossario.md:20); feminino «Esta dashboard» (dashboards.py:138, visível) e «a dashboard da demonstração» na ajuda (src/metabase/provisionar.py:434), também em README.md:140, notas.md:40, :104, perguntas-dificeis.md:64, roteiro-demo.md:68, ADR-0005:63, ADR-0017:54, fase10_microlotes.md:37, :39, :54, :93, contra o masculino do relatório (cap7:376, :416, :430) e de mais 46 ocorrências; «Previsões vs valores observados» (dashboards.py:89, :92) contra o nome «Previsões versus valores observados» (:185); a tabela do dashboard 5 mostra o código «valida» sem acento (database/queries/05_vendas_google_trends.sql:49, visível em fig7_7).
- **Impacto:** Pequenas incoerências na interface que o júri vê ao vivo e nas capturas.
- **Correção:** «Este dashboard só mostra…»; fixar o masculino («o dashboard»); escolher «vs» ou «versus»; na consulta 05, traduzir qualidade_gt para «válida», «esparsa», «em falta».
- **Verificação:** Confirmado: dashboards.py:114 «Este painel só mostra as séries», visível na fig. 7.7; dashboards.py:138 «Esta dashboard»; provisionar.py:434 «a dashboard da demonstração»; o feminino também em README.md:140, notas.md:40 e :104, perguntas-dificeis.md:64, roteiro-demo.md:68, ADR-0005:63, ADR-0017:54 e fase10_microlotes.md:37/54/93. dashboards.py:89 e :92 dizem «Previsões vs valores observados» e :185 «Previsões versus valores observados». 05_vendas_google_trends.sql:49 mostra o código de a.qualidade_gt sem tradução: na figura aparece «valida». A contagem de 46 ocorrências no masculino não foi verificada.

#### LING-18

**Glossário dá um período do Visuelle 2.0 diferente do medido no relatório**

- **Severidade:** Cosmético (o revisor propôs baixo). **Veredicto:** parcial. **Esforço:** minutos.
- **Local:** `docs/glossario.md:11`
- **Evidência:** glossario.md:11 «de nov. 2016 a dez. 2019»; cap5:34 talões «01/12/2016 – 24/06/2021»; cap1:45 «de dezembro de 2016 a junho de 2021»; cap1:48 Google Trends «de outubro de 2015 a dezembro de 2019»; perguntas-dificeis.md:165 «janela do Visuelle (novembro de 2016 a fevereiro de 2020)».
- **Impacto:** Três períodos diferentes para o mesmo dataset em documentos de estudo e no relatório.
- **Correção:** No glossário, escrever «lançamentos de nov. 2016 a dez. 2019 (talões até jun. 2021; DW até 2020-02-24)».
- **Verificação:** glossario.md:11 diz «de nov. 2016 a dez. 2019». Isto coincide com os lançamentos do relatório de vendas (cap5:35 «lançamentos de 28/11/2016 a 30/12/2019») e com o CLAUDE.md §6, mas não cobre os talões (cap5:34, até 24/06/2021) nem as reposições (até 14/02/2022). perguntas-dificeis.md:165 fala de outra coisa, a janela de filtragem das reviews (nov. 2016 a fev. 2020), por isso não é a mesma incoerência. É impreciso, mas não está errado.

#### LING-19

**Raiz da árvore do README e índice proposto desatualizados**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `README.md:43`
- **Evidência:** README.md:43 «visuelle-tendencias/» como raiz, quando o repositório é Engenharia-de-Sistemas-de-Dados; docs/relatorio/indice_proposto.md:36 «1.2 A empresa: Nuna Lie», :59 «3.1 Stakeholders e equipa (fictícios, como na NextByte)» e a lista de anexos (B «Scripts SQL», D «Resultados completos», E «Testes») diferente da atual (anexos/00_indice_anexos.md: B mapeamentos, D BPMN, G resultados).
- **Impacto:** Quem segue o índice proposto como estrutura atual ou procura a pasta do README fica confundido.
- **Correção:** Corrigir a raiz da árvore; marcar indice_proposto.md como histórico (31/10) ou alinhá-lo com o índice real.
- **Verificação:** README.md:43 tem «visuelle-tendencias/» como raiz da árvore. indice_proposto.md:36 diz «1.2 A empresa: Nuna Lie…», :59 «3.1 *Stakeholders* e equipa (fictícios, como na NextByte)» e :202-204 tem os anexos B «Scripts SQL» e D «Resultados completos». O cabeçalho diz «índice aprovado pelo grupo a 31/10/2026»: é um retrato datado, mas não está marcado como histórico.

#### LING-20

**Um brasileirismo e duas formas a rever (AO90 e léxico)**

- **Severidade:** Cosmético. **Veredicto:** parcial. **Esforço:** minutos.
- **Local:** `docs/decisoes/ADR-0005-carga-incremental-simulada.md:23`
- **Evidência:** ADR-0005:23 «A corretude verificável pesou mais» (brasileirismo; em PT-PT «correção»); cap9_analise_critica.md:146 «atacaria a sobre-sinalização» (AO90, Base XVI: «sobressinalização»); ADR-0014:29 «os arquivos comprimidos» (em PT-PT, «ficheiros comprimidos»). Pesquisa sem outras ocorrências de registro, usuário, tela, equipe, planilha, banco de dados, você, treinamento, acessar, fato (de facto), contato, seção, gerúndio progressivo, deletar, salvar ou rodar no texto corrido; AO90 coerente (deteção, ação, ótimo; «deteccao» só em nomes de ficheiros e identificadores).
- **Impacto:** Cosmético; a escrita está, no geral, em português europeu correto.
- **Correção:** «A correção verificável»; «a sobressinalização» (ou «o excesso de alertas»). ADR-0014:29 fica como está.
- **Verificação:** Confirmados ADR-0005:23 «A corretude verificável» (forma brasileira; em PT-PT, «correção») e cap9:146 «sobre-sinalização» (pelo AO90, «sobressinalização»). Refutado ADR-0014:29 «os arquivos comprimidos»: aqui «arquivo» quer dizer arquivo de conservação (como em ideias.md:134, «um arquivo comprimido fora do DW (Parquet…)»), uso legítimo em PT-PT, e não «ficheiro».

#### LING-21

**Itálicos, maiúsculas, aspas e percentagens sem convenção única no relatório**

- **Severidade:** Cosmético. **Veredicto:** parcial. **Esforço:** horas.
- **Local:** `docs/relatorio/cap5_sistemas_de_dados.md:139`
- **Evidência:** *watermark* em itálico 11 vezes (cap8:89, :226, :244; cap9:75, :168; anexos F:7, :23, :80; I:14, :71) e sem itálico 40 (por exemplo cap7:29); *dashboards* em itálico só no cap5:139, :222, :278, :283 (121 sem itálico); bootstrap sem itálico em anexos A:358, :474 e G:171, :199, :227 (13 com itálico); «Data warehouse» direito em anexos A:127 e H:72 e «Data Warehouse» com maiúsculas no README (:9, :14, :102, :194, :209) contra *data warehouse* (22); «dataset» (cap4:131, :163; cap7:135, :306, :400; cap9:143) e «conjunto de dados» (cap1:19, :23); «moda rápida» no Resumo (01_resumos.md:3, :22) e *fast fashion* nos capítulos (cap1:7, :19); aspas «» em cap4:112, cap7:169 e A:234 e retas no resto; «+5,2 %» e «−1,6 %» em cap7:278 contra 42 percentagens sem espaço no mesmo capítulo; «produto x loja» com a letra x em A:63, :279, :298, :321, :436, :475 e C:14; secções sem número em cap7:19 («Arquitetura analítica») e em todo o cap. 10.
- **Impacto:** Cosmético, mas visível num relatório longo.
- **Correção:** Aplicar a convenção só ao texto corrido dos capítulos e deixar o Anexo A e o C fiéis à base, com uma nota sobre a grafia «x».
- **Verificação:** Confirmados por amostragem: cap7:278 «(+5,2 %)» e «(−1,6 %)»; *dashboards* em itálico só em cap5:139, :149, :222, :278 e :283 (o revisor esqueceu a :149); «produto x loja» no Anexo A:63, :279, :298, :321, :436, :475 e C:14. As ocorrências do Anexo A e do C reproduzem à letra comentários SQL e textos da base (ctl.regra_qualidade), por isso só mudam se mudarem os comentários e o catálogo na base, ou com uma nota. As outras contagens (11/40 e 13 itálicos) não foram verificadas uma a uma.

#### LING-22

**Citações múltiplas fora da ordem APA 7**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap2_viabilidade.md:31`
- **Evidência:** cap2:31 «(PostgreSQL Global Development Group, s.d.-a; Metabase, s.d.-b; Docker Inc., s.d.-b)» (a APA 7 pede ordem alfabética: Docker Inc.; Metabase; PostgreSQL…); cap3:45 «(Universidade do Minho, 2026b; Universidade do Minho, s.d.)» (mesmo autor: nome uma vez, s.d. primeiro: «Universidade do Minho, s.d., 2026b»). Verificado: as 19 entradas da bibliografia são todas citadas e todas as citações dos capítulos têm entrada; ordem alfabética, et al. a partir de 3 autores e DOI em https://doi.org/ corretos.
- **Impacto:** Cosmético.
- **Correção:** «(Docker Inc., s.d.-b; Metabase, s.d.-b; PostgreSQL Global Development Group, s.d.-a)» e «(Universidade do Minho, s.d., 2026b)».
- **Verificação:** Confirmado: cap2:31 «(PostgreSQL Global Development Group, s.d.-a; Metabase, s.d.-b; Docker Inc., s.d.-b)», fora da ordem alfabética; cap3:45 «(Universidade do Minho, 2026b; Universidade do Minho, s.d.)», com o autor repetido e o s.d. depois do ano. A correção proposta segue a APA 7 (s.d. antes dos anos).

### RAST — Requisitos, rastreabilidade e seguimento da auditoria inicial

#### RAST-01

**O C2c-01 (RM1) ficou por fechar no Resumo, na conclusão e nos cap. 8 e 9, que ainda dizem que o Metabase não foi recriado**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap10_conclusao.md:25`
- **Evidência:** cap10_conclusao.md:25 «O Metabase não foi recriado num ambiente isolado. Por isso, a reprodução do sistema completo, incluindo a interface, fica por demonstrar.»; cap10:64 «Seguem-se a recriação do Metabase num ambiente isolado, para completar a reprodução do sistema»; montagem/01_resumos.md:18 «O Metabase não foi recriado num ambiente isolado.» e :41 «The Metabase instance was not recreated in an isolated environment.»; cap8_construcao_validacao.md:10 «por validar: previsto, mas ainda não executado. É o caso da recriação do Metabase e dos dashboards num ambiente isolado (8.6)»; cap9_analise_critica.md:169 (coluna «Limite da resposta») «o Metabase não foi recriado num ambiente isolado». Em sentido contrário: cap4_requisitos.md:170 RM1 «implementado … sistema completo, incluindo o Metabase, recriado num clone limpo»; cap8:250 «O requisito RM1 passa a implementado»; cap9:144 «feito». ideias.md:201 dá a correção como feita («RM1 implementado nos cap. 2, 3, 4, 8 e 9»), mas a lista deixa de fora o cap. 10 e o Resumo. Os consolidados da montagem também estão por atualizar: relatorio_consolidado.md:782 e relatorio_consolidado_docx.md:771 ainda dizem «RM1 … parcial».
- **Impacto:** O Resumo e a conclusão são o que o júri lê primeiro e contradizem o estado de um requisito Must que os cap. 4 e 8 dão como implementado. Além disso, desvalorizam um resultado que foi verificado.
- **Correção:** Para além do que o revisor propõe, reescrever cap3:123 (e a secção «Trabalho por concluir», cap3:117-125, que ainda dá a Fase 8 «em curso» com dados de 31/10), retirar o exemplo de cap8:10 e voltar a gerar os dois consolidados da montagem.
- **Verificação:** Todas as citações existem literalmente: cap10:25 e :64, 01_resumos.md:18 (e o Abstract), cap8:10 e cap9:169; ao mesmo tempo, cap4:170, cap8:250, cap8:283 e cap9:144 dizem «feito» ou «implementado». O revisor deixou escapar mais um local: cap3_planeamento.md:123 diz «A recriação do Metabase num ambiente isolado não foi feita. Fica como limitação conhecida». No entanto, ideias.md:201 dá o cap. 3 como corrigido, porque só a Tabela 3.6 (cap3:200) foi atualizada. Os consolidados (relatorio_consolidado.md:782 «RM1 … **parcial**», :2431, :3546) confirmam-no. O Anexo F:48 não é erro: descreve a execução de 31/10, e o :84 já diz que o Metabase foi recriado depois.

#### RAST-02

**A frase «só fontes estruturadas; o Google Trends é a fonte distinta» repete-se no Resumo e nos cap. 1, 6, 9 e 10, e a rastreabilidade só acompanha dois locais**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap1_introducao.md:103`
- **Evidência:** cap1_introducao.md:103 «dados estruturados: o Google Trends cumpre o requisito de fonte de natureza distinta»; cap1:108, em Excluído: «imagens, meteorologia e dados não estruturados»; cap5:40 «Todos os ficheiros são estruturados»; cap6_integracao.md:414 «Todas as fontes são estruturadas»; cap9_analise_critica.md:55 «Só dados estruturados \| imagens e dados não estruturados ficaram fora (D9)»; cap10_conclusao.md:15 «O Google Trends foi integrado como fonte de natureza distinta»; montagem/01_resumos.md:8 e :31 (só o Google Trends). Já conhecidos: cap5:59 e a frase do MongoDB no cap. 3, que está na l. 161 («Ficaram de fora … MongoDB»). A rastreabilidade cita a l. 159, que é «Execução: Docker Compose». rastreabilidade.md:28 só lista «cap. 5 (l. 59)» e «cap. 3 (l. 159)». A P-02 (ideias.md:89, «Integrar no capítulo 5») foi aprovada mas não chegou ao capítulo. O sistema real tem dw.fact_opiniao_atributo (database/dw/12_reviews.sql:78), o serviço mongo_reviews (docker-compose.yml:103-104) e o ADR-0019 aceite.
- **Impacto:** Afirmação central sobre a variedade das fontes (entregáveis 1 e 5) que contradiz o sistema demonstrado. Como a lista de correções da rastreabilidade está incompleta, a revisão final pode deixar estes locais por corrigir.
- **Correção:** Acrescentar estes locais à linha 1.5 da rastreabilidade e corrigir «l. 159» para «l. 161». Na revisão com o modelo do docente, reescrever cada frase com a classificação da P-02 (CSV estruturado; JSON das reviews semiestruturado; texto das reviews não estruturado) e citar o ADR-0019. No cap. 9, trocar a linha «Só dados estruturados» pelo pressuposto da ligação por atributo e pelo resultado negativo das reviews.
- **Verificação:** Confirmado: cap1:103 e :108, cap5:40, cap6:414, cap9:55, cap10:15 e 01_resumos.md:8/:31. Há mais um local, cap6:242: «também é um ficheiro estruturado, o que é assumido na análise crítica». A frase do MongoDB está mesmo em cap3:161; a l. 159 é «Execução: Docker Compose». rastreabilidade.md:28 e :42 citam a l. 159. Na origem, o problema é o item já conhecido (cap5:59 e cap. 3), mas os outros 7 locais não constam de nenhuma lista de correções, por isso o achado acrescenta informação útil. Em rigor, deveria ser known=true parcial.

#### RAST-03

**A evidência dos requisitos e outros capítulos usam contagens anteriores à D-12 e à Fase 9 (43 cartões, 14 objetos, 6 dashboards, 6 factos)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap4_requisitos.md:147`
- **Evidência:** cap4:147 (RO5) «os 43 cartões executam»; cap4:161 (RC6) «papel `metabase_leitura` (14 objetos)»; cap2:151 «14 objetos autorizados»; cap3:152 «43 consultas SQL»; cap5:139 «5 dimensões, 6 factos, 7 vistas»; cap5:149 «só a 14 objetos»; cap7:365 «`SELECT` em 14 objetos»; cap7:436 «Os 43 cartões executam»; cap8:36 «6 ficheiros SQL … 43 consultas»; anexos/H_guia_instalacao.md:136 «algum dos 14 objetos»; anexos/I_inventario_scripts.md:27 «43 consultas» e :67 «especificação dos 6 dashboards»; README.md:32 «dw ─ 5 dimensões + 6 factos»; src/utils/verificar_fase7.py:5 «6 dashboards». Estado atual: OBJETOS_LEITURA tem 15 nomes, com vw_loja_semana (src/metabase/__init__.py:29-35); tests/test_fase7_metabase.py:47 e :385 exigem «== 47» cartões; database/queries/ tem 7 ficheiros (07_lojas.sql); há 7 factos (fact_opiniao_atributo, 12_reviews.sql:78) e 9 vistas no esquema dw.
- **Impacto:** A evidência do RO5 e do RC6 não corresponde ao que os testes verificam, e os números mudam de capítulo para capítulo.
- **Correção:** Atualizar para 47 cartões, 7 ficheiros, 15 objetos e 7 factos, ou datar os números («a 31/10/2026»). Os resultados de execuções datadas (cap8:148, :235, :246; Anexo F) mantêm-se.
- **Verificação:** Confirmado no código: OBJETOS_LEITURA tem 15 nomes, com vw_loja_semana (src/metabase/__init__.py:29-35); tests/test_fase7_metabase.py:47 e :385 exigem «== 47»; database/queries tem 7 ficheiros; há 7 CREATE TABLE dw.fact_* (o fact_opiniao_atributo está em 12_reviews.sql:78) e 9 vistas dw (com vw_opiniao_atributo e vw_loja_semana). Os textos citados existem em cap4:147/161, cap2:151, cap3:152, cap5:139/149/180, cap7:365/436, cap8:36/78, I:27/67, README:32 e verificar_fase7.py:5. Os números de execuções datadas (cap8:148/235/246, Anexo F) mantêm-se, como diz o revisor.

#### RAST-04

**A D-12 (RSD7 e RO8) não chegou a toda a rastreabilidade: a Tabela 4.13 não tem o RSD7, e outras tabelas e o cap. 1 contradizem a análise por loja**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap4_requisitos.md:273`
- **Evidência:** A Tabela 4.13 (cap4:273-280) termina no RSD6, embora a Tabela 4.12 conte «\| RSD \| 7 \| 7 \|» e os testes existam (tests/test_fase7_metabase.py:311 test_vista_loja_semana_reconcilia_com_os_factos; :391 test_cada_perfil_ve_so_os_seus_dashboards). Na Tabela 4.3 (cap4:106), o planeamento tem «dashboards 2 e 3, só leitura», sem o 7, de que é o perfil principal (RSD7, cap4:128; ● na Tabela 4.10); cap4:112 apresenta o 7 como acesso «um pouco mais largo». A Tabela 4.11 (cap4:242-243) diz «**existe:** `fact_reposicao`, previsões (dashboards 2 e 3)» e «`dim_loja` (só o código)», sem dw.vw_loja_semana nem o dashboard 7. Em cap1:107, Excluído: «análises por loja ou região: as lojas não têm atributos», contra cap4:132 «A análise por loja individual passou a RSD7». perguntas-dificeis.md:143 cita «Tabelas 4.10 e 4.11», mas a 4.11 é a das áreas operacionais. notas.md:188 sugere «seguir um RSD … até ao dashboard e ao teste (Tabela 4.13)».
- **Impacto:** No relatório, o RSD7 é o único requisito sem a ligação requisito → dashboard → teste, e a demonstração sugerida pela apresentação falha precisamente nele.
- **Correção:** Acrescentar à Tabela 4.13 a linha do RSD7: dashboard 7, com 4 cartões; origem 15_vista_loja_semana.sql; publicação dw.vw_loja_semana; testes de reconciliação e de perfis. Pôr o dashboard 7 no acesso proposto do planeamento; atualizar as linhas de logística e de rede de lojas da Tabela 4.11; mudar cap1:107 para «análises por região ou tipo de loja»; corrigir a referência para Tabela 4.10.
- **Verificação:** A Tabela 4.13 (cap4:273-280) termina no RSD6; os testes do RSD7 existem (test_fase7_metabase.py:311 e :391). A Tabela 4.3 (cap4:106) dá ao planeamento «dashboards 2 e 3» e a 4.11 (cap4:242-243) não refere a vw_loja_semana. cap1:107 «análises por loja ou região: as lojas não têm atributos» contradiz cap4:132. Duas ressalvas: cap4:112 já reconhece de forma explícita que o acesso no Metabase é mais largo do que a coluna, por isso não é contradição; e a referência à Tabela 4.11 em perguntas-dificeis.md:143 é defensável (área de logística), embora pouco clara.

#### RAST-05

**Os requisitos do cap. 4 não cobrem as Fases 9 e 10 (reviews em MongoDB e micro-lotes), por isso estes componentes e os seus testes não têm requisito**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/cap4_requisitos.md:156`
- **Evidência:** O cap. 4 não tem nenhuma ocorrência de «review», «Amazon», «MongoDB» nem «micro». RC1 (cap4:156) refere «regras Q01–Q10», tal como cap4:84, mas 12_reviews.sql:15-19 acrescenta as Q11–Q13. A evidência do RC3 (cap4:158) é só «manifesto SHA-256; cópia de aterragem do Google Trends», embora as reviews também tenham manifesto (tests/test_fase9_reviews.py:386 test_ficheiro_diferente_do_manifesto_nao_carrega_nada). O RSD5 (cap4:126) diz «integra a fonte de natureza distinta», no singular. A Tabela 4.8 (cap4:188-192) não tem reviews nem micro-lotes. rastreabilidade.md:9 remete a rastreabilidade dos requisitos para o cap. 4, mas tests/test_fase9_reviews.py e tests/test_fase10_microlotes.py não estão ligados a nenhum RSD, RO, RC ou RM.
- **Impacto:** Entregáveis 4 e 6: a fonte e a função mais recentes não têm um requisito que as justifique, e a matriz requisito → teste fica incompleta.
- **Correção:** Atualizar o RC1 (Q01–Q13), o RC3 (manifesto das reviews) e o RO1/RO2 (evidência da Fase 9: idempotência no MongoDB e no DW; equivalência incremental). Decidir se se acrescenta um requisito para a velocidade, por exemplo um RO9 «processar um micro-lote semanal em minutos» (Should, implementado; test_fase10_microlotes.py; ADR-0005), e um requisito descritivo para as reviews. Atualizar a Tabela 4.12 e o total, e também rastreabilidade.md:9.
- **Verificação:** No cap. 4, o Grep -i por review, amazon, mongo e micro dá 0 ocorrências. RC1 (cap4:156) refere «Q01–Q10», quando 12_reviews.sql:15-19 acrescenta as Q11–Q13. A evidência do RC3 (cap4:158) não cita o manifesto das reviews, embora o teste exista (test_fase9_reviews.py:386). Nenhum teste das Fases 9 e 10 refere um RSD, RO, RC ou RM. A decisão de criar novos requisitos é do utilizador.

#### RAST-06

**O RC8 (Must, parcial) não abrange o identificador pseudónimo das reviews da Amazon, e a proposta P-03 não chega ao relatório**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/relatorio/cap4_requisitos.md:163`
- **Evidência:** Em raw.reviews_amazon, «review_id = _id no MongoDB (user_id\|parent_asin\|timestamp)» (database/dw/12_reviews.sql:34-35); ADR-0019:44 usa o user_id na chave do MongoDB. ideias.md:114 (P-03): «`raw.reviews_amazon`: o `user_id` da Amazon dentro do `review_id`, em 1,28 M de linhas». Mas o RC8 (cap4:163) só trata o identificador de cliente do Visuelle («o identificador de cliente é persistente»). cap4:265 e cap9:151 falam de «política de retenção» como proposta genérica, sem citar a P-03 (janela de 13 semanas e procedimento de eliminação). cap5:137 diz «persistente (cerca de 680 MB)», contra ideias.md:111 «a `raw` ocupa 1 179 MB dos 2 311 MB do DW».
- **Impacto:** Um requisito Must de proteção de dados tem âmbito incompleto, e a medida concreta, já desenhada, não aparece ao júri. O tamanho da raw no cap. 5 está desatualizado.
- **Correção:** Para além do proposto: na célula da raw em cap5:137, acrescentar as tabelas das reviews e o tamanho medido a 11/11 (1 179 MB), com a data da medição.
- **Verificação:** 12_reviews.sql:34-35 e ideias.md:111-116 confirmam a pseudonimização do user_id e a medição de 1 179 MB. O RC8 (cap4:163) só fala do identificador de cliente do Visuelle. cap5:137 diz «persistente (cerca de 680 MB)» e enumera só 9 tabelas raw, sem raw.reviews_amazon nem raw.produtos_amazon. A P-03 tem o procedimento de eliminação das reviews (ideias.md, passo 5), que não chega ao relatório.

#### RAST-07

**Contagens de testes desatualizadas no relatório e na rastreabilidade (conhecido no Anexo E e nas Tabelas 8.4/8.5; há outros locais)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/anexos/E_testes_aceitacao.md:3`
- **Evidência:** Conhecidos: E_testes_aceitacao.md:3 e :13 «208 testes»; cap8:102 «Tabela 8.4 — Grupos de testes (208 no total)». Outros locais: cap4:173 (RM4) «201 testes aprovados no computador do grupo»; cap8:127-128 «A bateria passou depois a 308 testes … Testes unitários: 101»; rastreabilidade.md:47 «bateria rápida 224 passed … 101 unitários». Em E_testes_aceitacao.md:21-24, a lista de marcadores não tem `unitario` nem `mongo` (pytest.ini:11-12). E_testes_aceitacao.md:63 cita `test_seis_dashboards_criados_e_todos_os_cartoes_com_dados`, que hoje se chama `test_sete_dashboards_criados_e_todos_os_cartoes_com_dados` (tests/test_fase7_metabase.py:380). A Tabela E.2 (l. 30-39) não tem as Fases 9 e 10 nem os unitários. Medido hoje com pytest --collect-only: 314 recolhidos; 107 com -m unitario; 303 na seleção «not lento and not completo». Última bateria rápida registada: 297 passed (diario.md:415, a 10/11), mais 6 unitários da D-04 (diario.md:457-458).
- **Impacto:** Para a mesma bateria aparecem três números de épocas diferentes (201, 224 e 308): o RM4 e a rastreabilidade não batem com o cap. 8.
- **Correção:** Depois de congelar o código (v0.9, 13/12), correr a bateria rápida e registar o resultado. Usar o mesmo número (314, 303 e 107) no RM4, no cap. 8, no Anexo E e na linha E8 da rastreabilidade; acrescentar à Tabela E.2 as Fases 9 e 10 e a pirâmide; atualizar o nome do teste e os marcadores.
- **Verificação:** Executado hoje: pytest --collect-only dá 314; -m unitario, 107/314; «not lento and not completo», 303/314. Os textos citados existem: E:3/:13 «208», cap8:102, cap8:127-128 «308 … 101», cap4:173 «201», rastreabilidade.md:47 «224 passed … 101». A Tabela E.2 só cobre as Fases 0 a 7, e os marcadores do Anexo E (l. 21-24) não incluem unitario nem mongo, que estão em pytest.ini. Ressalva: a menção a test_seis_dashboards… em E:63 está numa nota datada de 31/10, quando o teste tinha esse nome, por isso não é erro (no máximo, merece uma nota). O núcleo é conhecido (known=true).

#### RAST-08

**O C2b-03 continua aberto: os cap. 5 a 8 não usam as alternativas dos ADR, e o cap. 8 diz que não houve comparação**

- **Severidade:** Médio (o revisor propôs alto). **Veredicto:** parcial. **Esforço:** dia.
- **Local:** `docs/relatorio/cap8_construcao_validacao.md:52`
- **Evidência:** cap8:52 «Não foi feita uma comparação formal com alternativas.» Os cap. 5 e 6 não citam nenhum ADR: o Grep «ADR» só encontra cap3:143, cap4:64/83 e cap7:278/376. Há 0 ocorrências de «ELT», «Prophet», «LightGBM» ou «SARIMA» em cap*.md. No entanto, os ADR-0001 a ADR-0020 estão todos aceites e têm «opções consideradas» (docs/decisoes/README.md:47). perguntas-dificeis.md:135 regista «Falta: aprovar os rascunhos e integrá-los nos cap. 5 a 8 (C2b-03)», e rastreabilidade.md:47 (E8) «parcial: justificar as ferramentas a partir dos ADR». Era um achado Médio da auditoria inicial, ligado ao risco R13 (probabilidade «alta»).
- **Impacto:** A explicação de cada decisão é o critério que mais pesa, e o relatório continua a declarar que não houve alternativas quando os ADR já as têm.
- **Correção:** Em cada decisão estrutural dos cap. 5 a 8, uma frase «Alternativas: … (ADR-00NN)», ou uma tabela-resumo «decisão → opções → trade-off → ADR» na secção 8.2. Reformular cap8:52: as alternativas foram reconstruídas depois e registadas nos ADR, aceites a 10–11/11.
- **Verificação:** Confirmado: cap8:52 «Não foi feita uma comparação formal com alternativas»; ELT, Prophet, LightGBM e SARIMA têm 0 ocorrências nos capítulos; os cap. 5 e 6 não citam nenhum ADR; os ADR-0001 a 0020 estão todos aceites (decisoes/README.md). Mas o entregável 8 pede a justificação das ferramentas, e essa existe (Tabela 8.2). A falta de alternativas é uma lacuna de qualidade da explicação, que a auditoria inicial classificou como Média, e não um requisito em falta. A frase de cap8:52 é honesta quanto ao processo. Desce para médio. A correção proposta é adequada.

#### RAST-09

**O C2c-02 continua aberto: o entregável 9 pede pressupostos, e o relatório não tem nenhum explícito**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap9_analise_critica.md:57`
- **Evidência:** Há 0 ocorrências de «pressupost» em docs/relatorio/cap*.md. rastreabilidade.md:32 (1.9): «parcial: os pressupostos estão dispersos (C2c-02)». Já há pressupostos escritos fora do relatório: ideias.md:62-66 («Pressupostos a documentar» da P-01) e a secção «Pressupostos documentados» do ADR-0019 (citada em perguntas-dificeis.md:162).
- **Impacto:** Falta uma secção própria para um elemento que o enunciado pede explicitamente na análise crítica (limitações, pressupostos, aplicação real).
- **Correção:** Pôr no cap. 9 uma tabela «pressuposto → onde se usa → como foi verificado → efeito se falhar»: talões como medida da procura; lançamento = 1.ª reposição + 7 dias; zero = ausência de procura; ligação das reviews só por atributo; Google Trends comparável no tempo; e outros.
- **Verificação:** «pressupost» tem 0 ocorrências em docs/relatorio/cap*.md. rastreabilidade.md:32 regista o C2c-02 como parcial. Há pressupostos escritos fora do relatório (ideias.md P-01; ADR-0019, «Pressupostos documentados», citado em perguntas-dificeis.md:162). O cap. 9 tem limitações (9.2) e aplicação real (9.3), mas não tem nenhuma secção de pressupostos.

#### RAST-10

**O achado D-01 (escalabilidade) continua aberto no relatório: o texto existe em enquadramento_5v.md, mas não foi passado para os capítulos**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/rastreabilidade.md:44`
- **Evidência:** Há 0 ocorrências de «escalab» em docs/relatorio/cap*.md. rastreabilidade.md:44 (E5) regista «falta o MongoDB no cap. 5 e a análise de escalabilidade». O texto já existe em docs/enquadramento_5v.md:24 «## Escala (descrita, não medida)», com as linhas 10× e 100× (:28-29).
- **Impacto:** O entregável 5 (tipos de sistemas de dados) e o enquadramento de big data ficam sem a discussão do crescimento. É uma pergunta provável do júri, dado que o tratamento é feito em memória em pandas.
- **Correção:** Levar a tabela de escala de enquadramento_5v.md para o cap. 5 (ou para o 9), com as medições que já existem (tempos dos micro-lotes, memória) e a ligação à P-03 (retenção da raw).
- **Verificação:** «escalab» tem 0 ocorrências em cap*.md. docs/enquadramento_5v.md:24 «## Escala (descrita, não medida)», com as linhas 10× e 100×, confirmado. rastreabilidade.md:44 regista a falta.

#### RAST-11

**O C2b-02 continua aberto: os cap. 5 e 6 não citam os requisitos que justificam cada mecanismo**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap6_integracao.md:1`
- **Evidência:** O Grep «\b(RSD\|RO\|RC\|RM)[0-9]» dá 0 ocorrências em cap5_sistemas_de_dados.md e em cap6_integracao.md. Para comparação: cap2 15, cap4 55, cap7 7, cap8 10 e cap9 14. O cap. 4 diz que a carga incremental, a idempotência, a quarentena e a origem só lida pelo ETL respondem ao RO1–RO3, ao RC1 e ao RC3–RC5 (Tabela 4.8, cap4:188-190).
- **Impacto:** A ligação requisito → componente, que a rastreabilidade promete, falha justamente nos capítulos que descrevem os componentes.
- **Correção:** No cap. 6, citar o RO1–RO3, o RC1 e o RC3–RC5 em cada mecanismo; no cap. 5, o RC6, o RC7 e o RO6. Basta uma referência curta entre parênteses.
- **Verificação:** Grep -c «\b(RSD\|RO\|RC\|RM)[0-9]»: cap5 0, cap6 0, cap8 10. A Tabela 4.8 (cap4:186-192) liga os processos aos RO/RC, mas os capítulos dos componentes não fazem a ligação inversa.

#### RAST-12

**O C1-04 continua aberto: as áreas operacionais não descrevem a integração no sistema de informação da organização**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap4_requisitos.md:237`
- **Evidência:** rastreabilidade.md:33 (1.10): «parcial: falta a integração no modelo global do SI (C1-04)». A coluna «Integração no sistema» da Tabela 4.11 (cap4:239-246) só lista objetos do DW que existem e dados em falta (por exemplo, «**existe:** `dim_produto`, `dim_atributo`, dashboards 1 e 2. **Falta:** preços e margens»). Não descreve fluxos com os sistemas da organização (vendas/POS, fidelização, logística, CRM) nem a sua frequência ou sentido.
- **Impacto:** Fica em falta parte de um requisito explícito do enunciado: como cada área se integra no SI da organização.
- **Correção:** Acrescentar uma coluna ou um parágrafo, com um diagrama de contexto, que indique, por área, o sistema de origem, o sentido e o modo do fluxo (lote ou fluxo; pull ou push), a frequência e os consumidores. Isto também responde ao C1-10.
- **Verificação:** A Tabela 4.11 (cap4:239-246) só tem a coluna «Integração no sistema», com objetos do DW que existem e dados em falta; não descreve fluxos com os sistemas da organização. rastreabilidade.md:33 regista-o como parcial (C1-04).

#### RAST-13

**Os resultados da D-03 (antecedência e persistência dos alertas) e o resultado negativo das reviews faltam nos cap. 7, 9 e 10 (resto do H-01)**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:131`
- **Evidência:** Há 0 ocorrências de «antecedência», «persist», «17 dias», «lift» e «reviews» em cap7_visualizacao_analise.md e em cap9_analise_critica.md. O cap. 7 só tem a secção «7.6 Google Trends: hipótese testada e resultado negativo», sem uma equivalente para as reviews. ideias.md:178 (D-03) regista «Falta o texto do cap. 7»; rastreabilidade.md:46 (E7) «Faltam no cap. 7 estes resultados e o resultado negativo das reviews»; rastreabilidade.md:32 (1.9) «falta … o resultado das reviews». Os resultados existem: docs/fase5_analise.md §7.5 (o M2 vale 17 dias; lift de 3,7 a 4,0, segundo perguntas-dificeis.md:89 e :96) e docs/fase9_reviews.md §10 (as reviews pioram o sazonal ingénuo nas 9 combinações, segundo perguntas-dificeis.md:161). Os «Resultados negativos» de cap9:24-30 não incluem as reviews.
- **Impacto:** «Com quanta antecedência?» é a pergunta central da deteção precoce, e o relatório não lhe responde. Falta também um resultado negativo honesto sobre a nova fonte.
- **Correção:** Acrescentar ao cap. 7 uma secção «Antecedência e avaliação dos alertas (D-03)», com ml.antecedencia_deteccao, ml.curva_espera_deteccao e ml.persistencia_alertas, e outra «Reviews: hipótese testada e resultado negativo». Levar o resultado das reviews aos resultados negativos do cap. 9 e ao cap. 10.
- **Verificação:** cap7 e cap9: 0 ocorrências de «antecedência», «17 dias», «lift», «persist» (no sentido dos alertas) e «review»; o cap. 7 só tem a 7.6 sobre o Google Trends; cap10:31-35 lista os resultados negativos sem as reviews. ideias.md:178 «Falta o texto do cap. 7» e rastreabilidade.md:46 confirmam. Os resultados existem (perguntas-dificeis.md:89 e :96). Mantém-se alto: a antecedência é a métrica de avaliação da deteção que o próprio CLAUDE.md §7 define, e o relatório não lhe responde.

#### RAST-14

**Os materiais da defesa (D-14) têm respostas desatualizadas ou contraditórias, que podem ficar decoradas nos ensaios**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/apresentacao/perguntas-dificeis.md:100`
- **Evidência:** perguntas-dificeis.md:100-102 (P16): «ainda não foram avaliados … A D-03 prevê confrontá-los … Falta: D-03», o que contradiz a P15 (l. 96: «72% das quedas e 47% das subidas mantêm-se … lift de 4,0 e 3,7»). :133-135 (P22): «o ADR-0019 está aceite, e há 18 ADR retroativos por aprovar … Falta: aprovar os rascunhos», quando todos estão aceites (decisoes/README.md:47). :23 (P2): «Falta: a implementação (16 a 29/11)», quando a P-01 está integrada (PR #1, b826bd8). :27 cita «ADR-R-0017». :42 refere «os seis factos» (hoje são 7). notas.md:10 diz que os ADR-R são «rascunhos retroativos … estado Proposta». notas.md:242 diz «sMAPE e RMSE em falta (D-09, aprovada)», contra notas.md:234/:237. roteiro-demo.md:19 dá verificar_fase7 «12/12», contra 13/13 em rastreabilidade.md:43. roteiro-demo.md:3 e :70 ainda condicionam passos a «depois da P-01». O próprio cabeçalho (perguntas-dificeis.md:3) pede «Atualizar cada resposta quando a “Falta” for resolvida».
- **Impacto:** Os ensaios decorrem agora (7–18/12). Uma resposta dada a partir destas notas contradiria o sistema e os ADR à frente do júri.
- **Correção:** Rever todas as «Falta» resolvidas: P2, P16, P22 e P3 (ADR-0017); os seis factos passam a sete; notas.md:10 e :242; roteiro (13/13; retirar «depois da P-01»).
- **Verificação:** Confirmado: P16 (l. 100-102) «ainda não foram avaliados … Falta: D-03» contradiz a P15 (l. 96, persistência e lift dos alertas por atributo, que é precisamente o resultado da D-03); l. 23 «Falta: a implementação (16 a 29/11)»; l. 27 «ADR-R-0017»; l. 42 «seis factos»; l. 133-135 «18 ADR retroativos por aprovar»; notas.md:10 «ADR-R … estado Proposta»; notas.md:242 «sMAPE e RMSE em falta», que contradiz as l. 237-240; roteiro-demo.md:3 e :70 «depois da P-01»; roteiro-demo.md:19 «12/12».

#### RAST-15

**N-01/D-14: não há registo do estudo nem dos ensaios planeados, e o ensaio 1 estava previsto até hoje**

- **Severidade:** Baixo (o revisor propôs médio). **Veredicto:** parcial. **Esforço:** minutos. (depende de uma decisão do utilizador)
- **Local:** `docs/apresentacao/notas.md:30`
- **Evidência:** notas.md:30 «Ensaio 1 (até 10/12): apresentação, demonstração completa … e 10 perguntas sorteadas»; ideias.md:189 (D-14) «estudo semanal até 6/12; ensaios de 7 a 18/12»; ideias.md:198 «falta o estudo e os ensaios». A última entrada do diário é de 2026-11-11 (diario.md:440), e não há nenhum commit depois de 6ca6eef (11/11). O CLAUDE.md §4.3 pede uma entrada no diário por sessão.
- **Impacto:** O N-01 era um dos dois achados Altos da auditoria inicial, e não é possível verificar se a mitigação foi feita. Com os materiais desatualizados (RAST-14), o estudo pode fixar respostas erradas.
- **Correção:** Registar no diário (ou em notas.md) a data e o resultado de cada ensaio e as perguntas falhadas. Confirmar a data e o formato da apresentação, para atualizar a linha R4 da rastreabilidade.
- **Verificação:** Os factos estão certos: notas.md:30 «Ensaio 1 (até 10/12)»; a última entrada do diário é de 2026-11-11 (diario.md:440); o último commit é 6ca6eef, de 2026-11-11. Mas a falta de registo não prova que o estudo ou os ensaios não tenham sido feitos, e hoje ainda é 10/12. É uma lacuna de registo, sem efeito no que se entrega. Desce para baixo; o estado só o utilizador o conhece (needs_user).

#### RAST-16

**A rastreabilidade e as notas da defesa têm contagens, referências e estados incoerentes com o cap. 4 e com a própria legenda**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/rastreabilidade.md:9`
- **Evidência:** rastreabilidade.md:9 «Os 32 requisitos do sistema» e notas.md:185 «32 requisitos (6 RSD, 8 RO, 9 RC, 9 RM)», contra cap4:252 «estado dos 33 requisitos» (7+8+9+9). Na l. 33, «Tabela 4.9: 6 áreas» (hoje é a 4.11; a 4.9 é a matriz perfil × processo, cap4:196). Na l. 27, «`database/dw/01–12`», mas existem os ficheiros 13 a 15. Nas l. 28 e 42, «cap. 3 (l. 159)», em vez de l. 161. As linhas E3 (l. 42) e E7 (l. 46) estão marcadas «cumprido» mas dizem que o relatório está incompleto, quando a legenda (l. 15) define «sistema cumprido: o sistema trata-a, mas o relatório ainda não a reflete». Na l. 47 cita-se o C2c-03, que foi fundido no C2b-03 (auditoria inicial, l. 1141). Na l. 57, R4 diz «data e formato por confirmar», com o período das apresentações (7–18/12) já a decorrer. O cabeçalho da l. 11 diz «Estado a 2026-11-11».
- **Impacto:** O documento que o CLAUDE.md §3 manda manter, e que orienta o trabalho que falta, subestima o que falta (E3 e E7 marcados como cumpridos) e não bate com o cap. 4.
- **Correção:** Corrigir para 33 requisitos (e 7 RSD nas notas); Tabela 4.11; 01–15; l. 161; E3 e E7 passam a «sistema cumprido»; C2b-03; atualizar R4 e a data do estado.
- **Verificação:** Confirmado: rastreabilidade.md:9 «32 requisitos», quando cap4:252 diz 33; notas.md:185 «32 requisitos (6 RSD…)»; a l. 33 cita a «Tabela 4.9», quando a das áreas é a 4.11; a l. 27 «database/dw/01–12», mas existem os ficheiros 13 a 15; as l. 28 e 42 citam a «l. 159», que deve ser a 161; E3 (l. 42) e E7 (l. 46) estão marcados «cumprido» e dizem que o relatório está incompleto, ao contrário da legenda (l. 14-15); a l. 47 cita o C2c-03, que a auditoria inicial (l. 1141) fundiu no C2b-03; a l. 57 diz «data e formato por confirmar».

#### RAST-17

**Estados desatualizados em docs/ideias.md (P-01, D-08, D-11 e o pedido do modelo ao docente)**

- **Severidade:** Baixo. **Veredicto:** confirmado. **Esforço:** minutos.
- **Local:** `docs/ideias.md:11`
- **Evidência:** ideias.md:11 (P-01) «(PR #1, por integrar)», mas o PR foi integrado (merge b826bd8, a 2026-11-10). ideias.md:186 (D-11): a coluna «Próxima ação» continua «aplicar a partir da P-01», com os PR #1 a #10 já integrados e a etiqueta v0.9 prevista para 13/12 (git tag -l só mostra v0.1-relatorio-provisorio). ideias.md:183 (D-08) «(101 no total)», quando hoje são 107. ideias.md:199 «o modelo ainda não está pronto … (informação de 2026-11-10)», sem atualização há um mês. ideias.md:89 (P-02) «Integrar no capítulo 5», ainda por fazer (ver RAST-02).
- **Impacto:** Quem consulta as decisões para saber o que falta fica com uma ideia errada do estado.
- **Correção:** Marcar a P-01 como integrada, registar o estado do fluxo da D-11 e a etiqueta v0.9 quando for criada, atualizar a contagem de testes da D-08 e o estado do pedido do modelo.
- **Verificação:** ideias.md:11 «(PR #1, por integrar)», mas o merge b826bd8 foi feito; ideias.md:186 (D-11) tem a próxima ação «aplicar a partir da P-01»; git tag -l só mostra v0.1-relatorio-provisorio; ideias.md:199 tem a informação de 10/11. Ressalva: a D-08 «(101 no total)» descreve o que foi feito a 10/11 e é coerente com essa data, por isso basta uma nota, não é erro.

#### RAST-18

**Continuam abertos achados de severidade Baixa que a rastreabilidade regista como «em falta» ou «parcial» (C1-09, C1-10, C2c-10 e C2b-04)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas.
- **Local:** `docs/rastreabilidade.md:26`
- **Evidência:** C1-09 (justificar a escolha do caso face às alternativas): rastreabilidade.md:26 (1.3) «em falta: justificação comparativa (C1-09)»; 0 ocorrências de «REES46», «Olist», «H&M» ou «M5» em cap*.md. C1-10: rastreabilidade.md:34 (1.11) «falta uma tabela “aula → onde entra” e a classificação de cada fonte (lote ou fluxo, pull ou push)»; «pull» e «push» só aparecem nos capítulos em «pull request» (cap8:129). C2c-10 (crítica do processo): rastreabilidade.md:32; 0 ocorrências de «liç» ou de «plano vs» no cap. 9. C2b-04: perguntas-dificeis.md:111 «Falta: traduzir em decisão de negócio (C2b-04)».
- **Impacto:** A linha 1.3 cobre uma exigência do enunciado («caso proposto e justificado») que continua «em falta». As outras são lacunas pequenas, mas fáceis de apontar.
- **Correção:** No cap. 1, uma tabela curta das alternativas de dataset avaliadas, com a razão da escolha. No cap. 6, a tabela «aula → onde entra» e a classificação de cada fonte. No cap. 9, uma subsecção sobre o processo (plano e execução, uso de IA, lições). No cap. 7, um exemplo de conversão da previsão em quantidades para a reposição.
- **Verificação:** REES46, Olist, H&M e M5 têm 0 ocorrências nos capítulos; o cap. 3:46 diz apenas «escolha do conjunto de dados, entre várias alternativas». pull/push só aparece em «pull request» (cap8:129). Nada de «liç» nem de crítica do processo no cap. 9. perguntas-dificeis.md:111 tem «Falta: … (C2b-04)». O agrupamento está certo; a linha 1.3 é a que pesa, por ser uma exigência do enunciado.

#### RAST-19

**A D-04 ainda não chegou ao relatório: a Nuna Lie aparece como a empresa do caso, também no Resumo, no Abstract e no cap. 10 (conhecido; espera pelo modelo do docente)**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** dia. (já conhecido antes da auditoria; depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/montagem/01_resumos.md:3`
- **Evidência:** montagem/01_resumos.md:3 «numa retalhista de moda rápida, a Nuna Lie» e :26 «at a fast-fashion retailer, Nuna Lie»; cap10_conclusao.md:7 «fontes heterogéneas da Nuna Lie»; cap4:68 «Não houve entrevistas nem contacto com a Nuna Lie». Há 0 ocorrências de «ZAZA» em cap*.md. O Resumo diz ainda «seis dashboards» (l. 10) e «six read-only Metabase dashboards» (l. 33). ideias.md:179 (D-04) «Falta o relatório, com o modelo do docente»; ideias.md:199 «o modelo ainda não está pronto … (informação de 2026-11-10)»; perguntas-dificeis.md:37 «Falta: aplicar a D-04 ao relatório».
- **Impacto:** A falta da empresa idealizada, que o enunciado exige, nota-se logo na primeira página. Faltam 10 dias para a entrega, e a aplicação depende de um modelo que, segundo o registo, ainda não chegou.
- **Correção:** Se o modelo não chegar até cerca de 14/12, aplicar já a D-04 nos .md (Resumo, Abstract, cap. 1–10) segundo o glossário (ZAZA = empresa; Nuna Lie = origem dos dados) e mudar só a formatação quando o modelo chegar. Corrigir também «seis dashboards» no Resumo e no Abstract.
- **Verificação:** 01_resumos.md:3 e :26, cap10:7 e 0 ocorrências de «ZAZA» em cap*.md confirmados; também o Resumo :10 «seis dashboards» e o Abstract :33 «six». Ressalva: cap4:68 «Não houve entrevistas nem contacto com a Nuna Lie» continua certo segundo a D-04 (a Nuna Lie é a origem dos dados) e não deve ser mudado para ZAZA sem cuidado. Conhecido; depende do modelo do docente (needs_user).

#### RAST-20

**Falta a figura do dashboard 7 (conhecido), e as Figuras 7.3 a 7.8 são anteriores à D-04 e à D-09**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap7_visualizacao_analise.md:416`
- **Evidência:** cap7:416 «As Figuras 7.3 a 7.8 mostram os seis primeiros dashboards no Metabase do grupo (31/10/2026) … O dashboard 7 (D-12) ainda não tem figura»; ADR-0020:45 «o dashboard 7 ainda não tem figura no cap. 7». git ls-files docs/relatorio/figuras só tem fig7_3 a fig7_8. Por cima da fig7_3_dashboard1_tendencias.png vê-se a coleção «Nuna Lie — Tendências e Previsão (ESD 2026/27)». Todas foram capturadas a 31/10, antes da D-09 (10/11, sMAPE e RMSE nos dashboards 2 e 4, ideias.md:184) e da D-04 (11/11, nomes da ZAZA no Metabase). O plano B da demonstração (roteiro-demo.md:35 e :66) só tem as capturas fig7_3 a fig7_8.
- **Impacto:** As figuras do relatório não mostram o estado atual da interface: falta o dashboard 7, aparece o nome antigo e faltam as métricas da D-09. O plano B não cobre o dashboard 7.
- **Correção:** Com o Docker disponível, voltar a capturar os 7 dashboards depois de congelar o código (13/12), com o nome da ZAZA. Acrescentar a figura do dashboard 7 ao cap. 7 e as capturas ao plano B.
- **Verificação:** git ls-files só mostra fig7_3 a fig7_8; ADR-0020:45 «o dashboard 7 ainda não tem figura». Ao ver fig7_3_dashboard1_tendencias.png, aparece a coleção «Nuna Lie — Tendências e Previsão (ESD 2026/27)». roteiro-demo.md:35 e :66 só têm fig7_3 a fig7_8. Conhecido.

#### RAST-21

**A D-13 continua sem texto no cap. 9 (conhecido)**

- **Severidade:** Médio. **Veredicto:** confirmado. **Esforço:** minutos. (já conhecido antes da auditoria)
- **Local:** `docs/relatorio/cap9_analise_critica.md:1`
- **Evidência:** Há 0 ocorrências de «SO-fore» em docs/relatorio/cap*.md. ideias.md:188 (D-13): «Não replicar o protocolo SO-fore; explicar no cap. 9 porque não é comparável \| texto». perguntas-dificeis.md:128 (P21): «Falta: o parágrafo no cap. 9».
- **Impacto:** A pergunta «como se comparam com o artigo do Visuelle 2.0?» é provável, e o relatório não lhe responde.
- **Correção:** Um parágrafo no cap. 9 (limitações metodológicas): a tarefa (atributo e produto, com talões), a fonte (talões, não o relatório de vendas) e o grão diferem do protocolo SO-fore, por isso os números não são comparáveis. Citar Skenderi et al. (2022).
- **Verificação:** «SO-fore» tem 0 ocorrências em cap*.md; ideias.md:188 e perguntas-dificeis.md:128 registam que falta. Conhecido.

#### RAST-22

**Faltam o número do grupo e os nomes completos dos membros (conhecido)**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** minutos. (já conhecido antes da auditoria; depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/cap3_planeamento.md:36`
- **Evidência:** cap3_planeamento.md:36 «grupo de estudantes do MIA: [nomes dos membros a inserir]»; rastreabilidade.md:56 (R3): o assunto do e-mail tem de ser «MIA-ESD-2026-27 – Entrega do Trabalho Prático (Grupo XX)», com o número e a constituição do grupo no corpo; «por fazer: falta o número do grupo e os nomes no cap. 3 (l. 36)».
- **Impacto:** É um requisito formal da entrega (assunto e corpo do e-mail) e da capa do relatório.
- **Correção:** Pedir ao utilizador o número do grupo e os cinco nomes completos, e preencher o cap. 3, a capa e o rascunho do e-mail.
- **Verificação:** cap3:36 «[nomes dos membros a inserir]» e rastreabilidade.md:56 confirmados. O CLAUDE.md tem um dos apelidos «a confirmar», por isso só o utilizador pode dar os nomes completos e o número do grupo. Conhecido.

#### RAST-23

**O enquadramento de big data (5 V) e os cenários aplicacionais continuam fora do relatório (conhecido); a rastreabilidade aponta para o cap. 1**

- **Severidade:** Alto. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria)
- **Local:** `docs/rastreabilidade.md:24`
- **Evidência:** Há 0 ocorrências de «big data», «5 V», «velocidade» e «cenários aplicacionais» em docs/relatorio/cap*.md. rastreabilidade.md:24 (1.1): «falta passar o enquadramento dos 5 V para o cap. 1 (C1-01)»; rastreabilidade.md:26 (1.3): «em falta … secção de cenários aplicacionais». perguntas-dificeis.md:18 e :28 registam «Falta: passar o enquadramento para o cap. 1» e «levar essa tabela para o cap. 1». O texto de origem está em docs/enquadramento_5v.md.
- **Impacto:** O enunciado define o caso como um cenário de big data. Sem os 5 V no relatório, a pergunta mais provável da defesa fica sem resposta escrita.
- **Correção:** Levar a tabela dos 5 V (real ou emulado, com os números de 10/11) para o cap. 1, com uma referência no Resumo, e escrever a secção de cenários aplicacionais (por perfil e por decisão).
- **Verificação:** «big data», «5 V», «velocidade» e «cenários aplicacionais» têm 0 ocorrências em cap*.md; rastreabilidade.md:24 e :26 e perguntas-dificeis.md:18/:28 confirmam. O texto de origem existe em docs/enquadramento_5v.md. Conhecido.

#### RAST-24

**O RM9 só foi oferecido (conhecido). O estado está coerente, mas implementá-lo mexe na P-03 e no RC8**

- **Severidade:** Cosmético. **Veredicto:** confirmado. **Esforço:** horas. (já conhecido antes da auditoria; depende de uma decisão do utilizador)
- **Local:** `docs/relatorio/cap4_requisitos.md:178`
- **Evidência:** cap4:178 (RM9, Could) «não implementado … os modelos não são persistidos; a pasta `modelos/` está reservada (README)»; README.md:64 «modelos/ # reservada»; git ls-files modelos só mostra modelos/.gitkeep. O passo 3 do procedimento de eliminação da P-03 depende de não haver artefactos (ideias.md:143: «Os modelos são retreinados em cada execução e não há artefactos guardados (RM9), por isso … nada guarda os dados do cliente»).
- **Impacto:** Não há incoerência. Se o grupo decidir guardar o M2 treinado antes de 13/12, o RC8 e a P-03 passam a ter de tratar um artefacto treinado com dados de clientes.
- **Correção:** Decisão do utilizador. Se implementar, atualizar o RM9 (estado e evidência), a Tabela 4.12, o README e o passo 3 da P-03. Se não, nada a fazer.
- **Verificação:** cap4:178, README.md:64 e git ls-files modelos (só modelos/.gitkeep) confirmados. O passo 3 da P-03 (ideias.md) depende de não haver artefactos guardados. Não há incoerência; a decisão é do utilizador.

## 4. O que ficou por verificar

- **ETL:** Testes de integração e de aceitação e qualquer consulta ao DW real: o Docker está em pausa. Ficou por confirmar o conteúdo de ctl.script_sql (SHA-256 face aos ficheiros atuais), as execuções «em_curso», os watermarks e as contagens atuais da quarentena · database/dw/09_ml.sql, 11_vistas_bi.sql, 13–15 e as consultas em database/queries (pertencem à dimensão da análise e do Metabase; só listei os objetos que criam) · src/main_microlotes.py e a base visuelle_dw_demo (fora da lista de ficheiros desta dimensão) · src/bootstrap/importar_reviews.py e configurar_mongo.py em profundidade (só a parte que o ETL consome: ultima_carga, janela e manifesto) · src/utils/verificar_fase*.py (só pesquisa pontual por script_sql e em_curso) · Comportamento real dos healthchecks (curl na imagem do Metabase, pg_isready no 1.º arranque) e consumo de memória dos contentores: exigia Docker · Desempenho medido (tempos de carga): só análise estática; não encontrei processamento linha a linha relevante no caminho dos factos · Itens já conhecidos fora desta dimensão (cap. 3/5 sobre o MongoDB, Anexo E/208 testes, número do grupo, RM9, ruff em docs/): não reverificados, exceto a lacuna da etapa reviews no cap. 6 (ETL-01)
- **ML:** Valores reais no DW (ml.*, dw.fact_previsao, dw.fact_tendencia_atributo, vistas): o Docker está em pausa, por isso os números dos documentos só foram verificados pela coerência interna e, em parte, por aproximações a partir dos CSV brutos (universo diferente do DW: só produtos com reposições) · Testes de integração (test_fase5_analise, test_fase6_previsao, a parte de integração de test_fase10_microlotes) e o teste `completo` de março de 2020: precisam das bases · Magnitude do efeito da codificação pela média dentro da amostra (ML-10) e da normalização global do GT nos resultados de M1/M3/A_GT (ML-02): exigiriam reexecutar os modelos sobre o DW · Notebooks de notebooks/analise_exploratoria: só verificadas as sementes, a estrutura e o lint; não foram reexecutados, nem conferidos com os resultados exploratórios que os documentos citam · database/queries/06_qualidade_dados.sql e src/utils/verificar_fase5.py, verificar_fase6.py e verificar_fase9.py (fora do núcleo desta dimensão; do verificar_fase9 só se viu a função do IC de Wilson) · Capítulos do relatório fora das secções 7.3–7.6 e 9.1–9.2, os anexos (salvo o Anexo A, por pesquisa) e relatorio_consolidado*.md (documentos de montagem) · Linguagem (brasileirismos e «garantir»/«assegurar») nos ficheiros desta dimensão: não foi revista de forma sistemática
- **MB:** Testes de integração e com serviços (marcadores integracao, metabase e mongo), verificar_fase7, verificar_fase9 e provisionar --verificar: não corridos porque o Docker Desktop está em pausa, como a tarefa pede · Comportamento real da API do Metabase v0.58.38 (formato do grafo de permissões, chave download omitida, /api/user?include_deactivated, coleção do lixo no grafo) e visibilidade efetiva de cada conta de perfil: só verificado pelo código e pelos registos de 10/11/2026 · Números que dependem das bases (113 lojas e 13 732 linhas da vw_loja_semana, 6 402 linhas do facto, 25 termos sem sinal, semana de 2019-10-28 com mais alertas, tempos de 5–7 s): não verificados · Correção coluna a coluna das 47 consultas: não feita estaticamente; apoiei-me na validação de 10/11 e no histórico Git, sem alterações posteriores, mas sem execução · Licença do Amazon Reviews 2023: não verificada online · docs/relatorio/montagem/relatorio_consolidado*.md (gerados) e os documentos históricos indicados na tarefa: não auditados · Memória do dicionário de chaves em LeituraReviews com 1,29 M de reviews: não medida · Aspeto visual dos dashboards e capturas fig7_3 a fig7_8: não inspecionados · Valores de análise citados nos textos dos dashboards (37,5 %, 0,53, 17,7 %, 65,8 %, tabela exploratório vs DW): pertencem à dimensão da análise
- **TST:** Testes de integração, aceitação, `completo` e `lento`: não executados (Docker em pausa por instrução); não confirmei que passam em HEAD · Comportamento real do hook em Linux/macOS: não executado (sem ambiente Linux); a conclusão vem do modo 100644 no índice e do comportamento documentado do Git para hooks não executáveis · Proteção do ramo main no GitHub: a API devolveu 404, que pode significar «sem proteção» ou limitação do plano em repositórios privados; não classificado como achado · Leitura linha a linha de test_fase1_origem.py, test_fase2_dw.py e da maior parte de test_fase3_factos.py (só nomes e padrões de asserção) · Valores esperados fixos nos testes e nos verificadores (contagens, métricas) contra os dados reais: precisam das bases · verificar_fase7.py e verificar_fase9.py (fora da lista de ficheiros desta dimensão; o verificar_fase9 só indiretamente pelos testes) · Registos (logs) das execuções da CI no GitHub: só vi o estado de cada execução · Conteúdo das folhas 2–5 de docs/acompanhamento_projeto.xlsx · Licença de redistribuição do PDF do enunciado em docs/enunciado/ (repositório privado, entregue ao docente; não avaliado)
- **REL1:** Contagens de linhas e volumes das Tabelas 5.2, 5.5 e 5.6, os 863 MB/1,8 GB e os 680 MB da raw contra a base: o Docker está em pausa. Só comparei com os números de 10/11 em enquadramento_5v.md e com os scripts DDL. · Número de chaves estrangeiras da Figura 5.3 (23): exige o catálogo da base ou contar todas as REFERENCES dos scripts 05–15. Só confirmei que a figura não tem o facto das reviews. · Licença do MongoDB 8.0 na página oficial e URLs da bibliografia: sem acesso à web nesta auditoria. A SSPL é conhecimento geral, não verificado aqui; por isso a correção da Tabela 2.1 pede para a confirmar. · PNG das Figuras 3.1, 3.3, 5.1, 5.2 e 5.3: verifiquei os .mmd, não as imagens geradas (só vi o PNG da Fig. 3.2). O cronograma da Fig. 3.1 vem de acompanhamento_projeto.xlsx, que não abri. · Cap. 6 a 10, anexos e notas de apresentação: pertencem a outras dimensões. Só os pesquisei por referências cruzadas e por frases que repetem os achados (REL1-07, REL1-16). · Discrepância 3 386 (ideias.md:99) contra 3 381 (enquadramento_5v.md:21, Q01): não reconciliada. São documentos de apoio, não capítulos. · Leitura integral do relatório consolidado: só confirmei pelo git e por pesquisas pontuais que está desatualizado (REL1-20). · Resultados dos modelos citados nos cap. 1–2 (WAPE, precisão, 192 alertas, ganhos por horizonte) contra ml.* ou o cap. 7: são da dimensão do cap. 7 e precisam da base.
- **REL2:** Valores vivos nas bases (contagens de ctl.regra_qualidade, ctl.script_sql, cartões com dados, verificar_fase*): o Docker está em pausa e não foi usado; as contagens de tabelas/vistas foram inferidas dos ficheiros SQL e dos testes, não do catálogo · Testes de integração e de aceitação: não executados (precisam das bases); só a recolha do pytest · Anexo A completo (só cabeçalho, vistas e A.3), repositorio/A_dicionario_completo.md e Anexo F completo: não lidos linha a linha · relatorio_consolidado_docx.md: não comparado linha a linha com o regenerado; a diferença para o consolidado foi aceite a partir do registo da auditoria inicial (só os marcadores ZZ) · Capturas 7.3, 7.4, 7.5, 7.7 e 7.8 e figuras dos cap. 3 e 5 não inspecionadas visualmente (só fig7_6 e as fontes .mmd) · Geração do PDF/DOCX (render.py, pandoc): não executada, por exigir escrever ficheiros e ferramentas externas · Validade BPMN (bpmnlint/bpmn-moddle) não repetida · docs/acompanhamento_projeto.xlsx (folha «Testes») não aberto · Capítulos 1 a 5 e bibliografia completa: fora desta dimensão, exceto onde a montagem ou as figuras os tocam · Prioridades MoSCoW dos requisitos citados no cap. 9 (RO7, RM7–RM9) contra o cap. 4: não conferidas
- **DOC:** Execução ao vivo de qualquer passo do roteiro (Docker em pausa): tempos de arranque e de provisionamento, resultados dos verificadores, coleção ZAZA e contas por perfil efetivamente criadas no Metabase, estrutura real dos documentos no MongoDB. · Se os testes passam: só contei a recolha (`--collect-only`), não os corri. · Manifesto SHA-256 de data/sources contra os CSV reais. · Conteúdo das figuras PNG citadas no plano B (fig7_3 a fig7_8). · Tempos divergentes menores: verificar_fase9 2, 2,4 ou 2,5 min; duração da bateria de aceitação. · Fora desta dimensão, a passar à dimensão do relatório: cap8_construcao_validacao.md:127 diz «A bateria passou depois a 308 testes», mas a recolha atual dá 314. · Se o confronto dos alertas com saldos, Black Friday e março de 2020 (previsto na formulação inicial da D-03) foi feito ou abandonado: só confirmei a avaliação por persistência.
- **LING:** Leitura integral, frase a frase, dos capítulos 2 a 6 e 8 a 10, dos anexos A, B, D, E, F, G, H, I e dos ADR não citados acima: a verificação ortográfica foi por heurísticas (palavras únicas, duplicadas, acentos, listas de brasileirismos), não por corretor; podem restar gralhas que essas heurísticas não apanham · apresentacao/notas.md e perguntas-dificeis.md só foram lidos por excertos e pesquisas dirigidas; roteiro-demo.md só por pesquisa · Gramática do Abstract em inglês: só lido uma vez, sem revisão sistemática · Figuras 7.3–7.6 e 7.8 não foram abertas (inferido pelo mesmo dia de captura que também mostram a coleção antiga; só a 7.7 foi verificada) · docs/fase9_amostra_correspondencias.md: os títulos de produtos são dados da Amazon (incluindo mojibake como «Womenâ€s» na linha 380) e não foram tratados como erros de escrita · Documentos históricos (decisoes.md, registo_progresso.md, plano_implementacao.md, proposta_tecnica.md, contexto_novo_chat.md, diario.md, docs/auditoria/**, correcoes_faseC.md, revisao_coerencia_faseA.md, anexos_proposta.md) só consultados para contexto · Verificação online das restantes referências (URLs do Docker, Metabase, PostgreSQL, Google, EUR-Lex, JMLR) e das páginas exatas de McKinney/Seabold: não repetida · Contagens de testes (208/308/314), linhas do Anexo I e outros números fora desta dimensão: só registados quando afetam a terminologia ou o texto visível · PDF/DOCX do relatório não foram gerados (só leitura)
- **RAST:** Execução dos testes de integração e dos verificadores (verificar_fase4 a 9), porque o Docker está em pausa e a regra o proíbe: não confirmei que os 303 testes rápidos passam hoje (o último registo é de 297 passed, a 10/11) · Estado no GitHub (proteção do main, resultado da CI no último commit, conteúdo da release v0.1), porque o gh e a rede ficam fora dos comandos permitidos · Se os ensaios da D-14 se fizeram fora do repositório e se o docente já enviou o modelo do relatório: só o utilizador o pode confirmar · Leitura integral dos cap. 1–3 e 5–10 e dos anexos A–I: só foram consultados por Grep dirigido, porque pertencem a outras dimensões da auditoria · Achados Baixos e Sugestões da auditoria inicial que não estão registados como pendentes na rastreabilidade (por exemplo A1-05, A5-09, A4-07, H-04, G-01 e J-01): não foram verificados um a um · As figuras fig7_4 a fig7_8 não foram abertas: a afirmação de que são anteriores à D-04 e à D-09 vem da data de captura (31/10/2026, cap7:416), e o nome «Nuna Lie» só foi visto na fig7_3 · docs/auditoria/adr-rascunhos/ comparado com os ADR aceites (histórico) e o conteúdo de docs/relatorio/anexos/repositorio/E_lista_testes.md e do acompanhamento_projeto.xlsx · Os 137 erros do «ruff check .» nos scripts de docs/ (conhecidos), fora desta dimensão

## 5. Melhorias além da auditoria

Três revisores com olhares diferentes (júri e enunciado, ciência de dados, engenharia) propuseram melhorias; um juiz juntou-as, verificou a evidência e ordenou-as por valor para a nota e esforço.

**Veredicto do juiz:** Sim, ainda dá para melhorar, mas o ganho já não está em funcionalidades novas. Está em duas frentes.  A primeira, e a maior, é a narrativa pelos 9 pontos do enunciado. O que o júri lê e vê ainda tem buracos verificados: não existem lâminas, falta a secção de cenários aplicacionais (rastreabilidade 1.3 «em falta») e faltam a integração no SI e a tabela das técnicas das aulas (1.10 e 1.11 parciais).  A segunda é a credibilidade do resultado principal depois da fuga de escala do GT. Para isso servem o pré-registo, os cortes de 2018 nunca usados e um IC por conglomerado.  Há também um risco verificado que nenhum revisor apontou: o --atualizar não reaplica ficheiros .sql alterados (criar_dw.py:138-143, hash guardado mas nunca comparado). As correções da auditoria a vistas já aplicadas podem não chegar ao DW antes da reexecução.  Os itens 1–3 custam cerca de 2 h e devem ser feitos hoje e amanhã. Os 10 itens somam cerca de 24 h, o que é muito em cima das 184 correções e da passagem para Typst. Se a v0.9 deslizar para depois de 15/12, cortar primeiro o item 9 e o IC do item 6. Rejeitei todas as ideias de plataforma (agendador, monitorização, CI com base, cópias, linhagem, pré-voo, Mailpit): somam mais de 20 h de código novo no caminho da demonstração, a dias do congelamento.

| # | Melhoria | Horas | Código | Quando |
|---|---|---|---|---|
| 1 | Pedir hoje ao docente o modelo do relatório, o formato da apresentação e o número do grupo | 0.25 | não | antes da v0.9 (hoje; o resultado serve ao relatório e à defesa) |
| 2 | Pré-registar hoje os critérios de leitura do GT reescalado e dos cortes de 2018 | 1 | não | antes da v0.9 (hoje ou amanhã, antes de reexecutar) |
| 3 | Instantâneo do DW antes da reexecução, verificação dos hashes das migrações e instantâneo da demonstração | 1 | não | antes da v0.9 (instantâneo do DW e hashes antes de reexecutar); o instantâneo da demo só para a defesa |
| 4 | Lâminas organizadas pelos 9 pontos do enunciado, mais o ensaio 1 cronometrado | 4 | não | só defesa (depois da v0.9, com os números congelados) |
| 5 | Cenários de decisão da ZAZA, com um acerto e um falso positivo seguidos de ponta a ponta | 3 | não | só relatório (números do DW depois da v0.9; serve também de fio à demonstração) |
| 6 | Robustez da deteção D+14: 4 cortes de 2018 nunca usados e IC por conglomerado (junta as ideias do júri e de ciência de dados) | 4.5 | sim | antes da v0.9 (depois do GT reescalado e da correção H-02; se a v0.9 deslizar, cortar primeiro o IC) |
| 7 | Plano B gravado da demonstração e as capturas que faltam | 2 | não | só defesa (depois da v0.9) |
| 8 | Tabela de conformidade com o enunciado, tabela «técnica das aulas → onde entra» e mapa do SI da ZAZA | 3 | não | só relatório |
| 9 | Referência «decisões reais de reposição» na avaliação da deteção | 2.5 | sim | antes da v0.9 (depois da reexecução; é o primeiro a cortar se a v0.9 deslizar) |
| 10 | Perguntas de engenharia de sistemas de dados, com uma medição única dos tempos e do plano da consulta mais lenta | 2.5 | não | só defesa (a medição com o DW ativo, depois da reexecução) |

**1. Pedir hoje ao docente o modelo do relatório, o formato da apresentação e o número do grupo.** Enviar hoje um e-mail curto aos dois endereços do enunciado com quatro perguntas. (1) O modelo do docente vai existir? Se não, o modelo Typst do grupo (main.typ, template.typ, cover.typ) é aceite? (2) Qual é a duração e o formato da apresentação, a demonstração ao vivo é esperada, e há projetor ou HDMI? (3) Qual é o número do grupo, para o assunto «MIA-ESD-2026-27 – Entrega do Trabalho Prático (Grupo XX)»? (4) Há limite de páginas? Enquanto não houver resposta, assumir 10 min de lâminas e 10 min de demonstração, e montar o Typst de forma que a capa se troque com pouco esforço. Quando a resposta chegar, atualizar R1, R3 e R4 em docs/rastreabilidade.md e preencher docs/relatorio/cap3_planeamento.md:36. *Valor:* É um risco de forma que custa nota sem ter que ver com o mérito técnico. Verificado: docs/rastreabilidade.md:54-57 tem R1 «por fazer: o docente vai disponibilizar o modelo mais tarde», R3 «falta o número do grupo» e R4 «data e formato por confirmar». docs/relatorio/cap3_planeamento.md:36 ainda diz «[nomes dos membros a inserir]». A resposta define quanto tempo há para a demonstração, o que muda os itens 4 e 7. É o melhor valor por hora da lista.

**2. Pré-registar hoje os critérios de leitura do GT reescalado e dos cortes de 2018.** Antes de reexecutar, escrever em docs/ideias.md, com uma nota no ADR-0010 e no ADR-0011, o que se compara e que regra decide. (a) GT reescalado: P_M1 face a P_M0 e P_M3 face a P_M2 (WAPE, Spearman e top-10 % por corte); A_GT e A_MOMENTUM_GT face ao B0 e ao A_MOMENTUM, pelo ganho emparelhado. Só se diz que o GT ajuda se o IC excluir 0 em pelo menos 2 de 3 horizontes de um tipo. O GT não entra nos modelos de produção sem uma decisão nova. (b) Cortes de 2018 (item 6): H1, o M2 tem WAPE menor do que o M0 em pelo menos 3 de 4 cortes; H2, o M2 tem maior precisão no top-10 % do que a regra sem modelo (k = 0). O resultado publica-se, seja qual for. Se o utilizador aprovar, fazer um commit antes da execução: a data do Git serve de prova. *Valor:* Responde à pergunta mais provável depois da auditoria: «reescalaram o GT até ele dar o que queriam?». O próprio projeto já admite escolhas feitas a olhar para 2019 (docs/fase6_previsao.md:209-217, tabela «o que NÃO é validação independente»). O pré-registo faz da reexecução e do item 6 testes confirmatórios. É o argumento de credibilidade mais barato que há, mas só vale se for escrito antes de ver os resultados.

**3. Instantâneo do DW antes da reexecução, verificação dos hashes das migrações e instantâneo da demonstração.** Só comandos manuais, sem código novo. (1) Parar o Metabase, que tem ligações abertas. Numa ligação à base postgres (não à visuelle_dw), correr: CREATE DATABASE visuelle_dw_antes_gt TEMPLATE visuelle_dw STRATEGY FILE_COPY. A imagem é postgres:16 (docker/docker-compose.yml:25), e FILE_COPY evita escrever 2,3 GB no WAL. Confirmar antes o espaço com docker system df e correr sozinho, por causa do WSL. (2) Antes de reexecutar, comparar ctl.script_sql.sha256 com o SHA-256 dos ficheiros database/dw/*.sql atuais. Se algum ficheiro já aplicado foi alterado pelas correções, aplicá-lo à mão ou passar a alteração para um ficheiro novo. (3) Depois da v0.9, com a demonstração preparada a 2019-10-28, guardar o instantâneo visuelle_dw_demo_inst. Para repor: DROP DATABASE visuelle_dw_demo WITH (FORCE), depois CREATE DATABASE ... TEMPLATE visuelle_dw_demo_inst, depois configurar_metabase. Escrever os comandos em roteiro-demo.md. *Valor:* Encontrei um risco que não estava em nenhuma ideia. criar_dw.py guarda o hash (:61-63), mas o --atualizar só aplica os ficheiros cujo nome falta em ctl.script_sql (:138-143), e o hash nunca é comparado. Uma correção da auditoria numa vista já aplicada não chega ao DW, e a reexecução corre com SQL antigo sem dar erro. O instantâneo serve de rede de segurança e permite uma tabela «antes e depois da correção da fuga de escala» no relatório. Na demonstração, recomeçar passa de cerca de 28 min (roteiro-demo.md:27 e :34) para uma estimativa de 1 min, ainda por medir.

**4. Lâminas organizadas pelos 9 pontos do enunciado, mais o ensaio 1 cronometrado.** Fazer 12 a 14 lâminas, no formato que o docente confirmar (item 1). Fio: o problema da ZAZA; um cenário de decisão (item 5); uma lâmina-mapa com os 9 entregáveis e onde cada um está; a arquitetura em camadas e os três sistemas de dados; os 5 V (real, emulado, em falta); a integração (watermark, quarentena, idempotência); os resultados contra as referências; os resultados negativos (GT, reviews); a fuga de escala do GT encontrada e corrigida, apresentada como achado do processo de verificação; as limitações; a passagem para a demonstração. Pôr no máximo um número-chave por lâmina, sempre o da v0.9, com o detalhe nas notas do orador. Fazer depois o ensaio 1 cronometrado com o roteiro. *Valor:* É um entregável que não existe. Verificado: a pesquisa por *.pptx, *slides* e *lamina* não encontra nada; roteiro-demo.md:58 cita uma lâmina «real / emulado / em falta» que não existe; notas.md:29-31 marcava o ensaio 1 para até 10/12, e o diário só tem as linhas de planeamento (22 e 31). A demonstração mostra o sistema, mas não conta o problema, o valor nem as escolhas, que é o que os pontos 1, 2 e 9 avaliam. Na defesa, as lâminas são o guião.

**5. Cenários de decisão da ZAZA, com um acerto e um falso positivo seguidos de ponta a ponta.** Escrever no cap. 1 uma secção «Cenários aplicacionais da ZAZA», com uma tabela de 4 a 5 cenários. Colunas: perfil; momento (segunda-feira, depois do lote semanal); pergunta; dashboard; o que o sistema responde, com um número real de 2019; decisão; o que o sistema não responde. Cenários: planeamento com um alerta D+14; categoria com uma queda anómala; previsão a 1 semana convertida em unidades; marketing com o GT só descritivo; engenharia de dados com a quarentena. Na conversão, o alvo é log(intensidade + 0,05), por isso unidades = (exp(ŷ) − 0,05) × pares ativos, com os parênteses que faltam na proposta. Declarar que exp de uma previsão em log se aproxima da mediana e que só cobre os clientes fidelizados (cap7:33). Escolher dois produtos de 2019 com alerta, um que acertou e um falso positivo, e mostrar a história de cada um: lançamento, alerta, reposições e resultado. Usá-la como fio da demonstração. *Valor:* O enunciado pede a «identificação e caracterização dos vários cenários aplicacionais». Verificado: docs/rastreabilidade.md:26 marca o ponto 1.3 «em falta: … secção de cenários aplicacionais». A conversão em quantidades está pendente em perguntas-dificeis.md:111 (C2b-04) e no ADR-0011:44. Mostrar o falso positivo ao lado do acerto evita parecer escolha a favor.

**6. Robustez da deteção D+14: 4 cortes de 2018 nunca usados e IC por conglomerado (junta as ideias do júri e de ciência de dados).** Começar por uma proposta em docs/ideias.md (CLAUDE.md §4.1). Depois, criar uma experiência isolada, como src/analise/experiencia_reviews.py, que chama avaliar(var, cortes=[2018-01-01, 2018-04-01, 2018-07-01, 2018-10-01], operacional=False). Grava em ml.avaliacao_deteccao com a variante 'retroativo_2018': a chave primária já inclui a variante (database/dw/09_ml.sql:72). Atualizar o teste tests/test_fase5_analise.py:316, que exige exatamente {oficial: 20, lancamento_mais_0: 20}. Não toca em fact_previsao nem nos dashboards. Comparar o M2 com o M0, com a regra k = 0 e com a referência log-linear de 1 variável, sem a pôr no catálogo. Nos cortes de 2018 e de 2019, calcular um IC de 95 % por bootstrap por conglomerado (semana de lançamento dentro de cada corte), só para a diferença de WAPE M2 − M0 e para a diferença de top-10 % M2 − regra. O IC da antecedência fica de fora, porque é caro. Ler os resultados pelas regras do item 2 e publicá-los no cap. 7 (7.5) e no cap. 9 (9.1). Se os «17 dias» não se repetirem, reformular a frase no relatório, no ADR-0010:42 e nas notas. *Valor:* Ataca a lacuna que o próprio relatório classifica como principal: Tabela 9.3, n.º 1 (cap9_analise_critica.md:143), e «não demonstra que essa vantagem se mantém em dados novos» (cap9:38). O ADR-0010:32 admite que a antecedência «não tem intervalo de confiança». O código já está pronto: avaliar aceita os cortes como parâmetro (deteccao_precoce.py:105), e o treino só usa produtos com o alvo fechado antes do corte (:79), por isso os cortes de 2018 respeitam a ordem temporal. Depois da fuga de escala do GT, é o resultado que mais protege a credibilidade. As aproximações dos revisores (o M2 ganha ao M0 nos 4 cortes; o top-10 % não se distingue da regra) não foram verificadas aqui e têm de ser recalculadas no DW.

**7. Plano B gravado da demonstração e as capturas que faltam.** Com o código congelado e a demonstração preparada, gravar a demonstração completa em 1080p com a Xbox Game Bar, que já vem no Windows. Gravar também três clipes curtos: um micro-lote, a conta do planeamento a ser recusada fora dos seus dashboards, e um documento e a agregação no mongosh. Guardar os vídeos fora do Git (ADR-0014). Fazer as capturas que faltam: fig7_9 (dashboard 7, loja × semana), fig7_10 (Micro-lotes) e mongosh. Atualizar a tabela do plano B em roteiro-demo.md e ensaiar a passagem para o vídeo. *Valor:* Verificado: docs/relatorio/figuras/ só tem fig7_3 a fig7_8. Não há captura do dashboard 7, dos micro-lotes nem do MongoDB, e roteiro-demo.md:70 manda mostrar uma «captura de um documento» que não existe. São justamente as partes que provam velocidade, perfis e variedade, e dependem de Docker e da memória do WSL. Protege a parte mais arriscada da defesa por 2 horas.

**8. Tabela de conformidade com o enunciado, tabela «técnica das aulas → onde entra» e mapa do SI da ZAZA.** Na passagem para Typst, fazer três coisas. (1) Logo a seguir ao Resumo, uma página «ponto do enunciado → secção → evidência → estado», gerada a partir de rastreabilidade.md §1–2. (2) Uma tabela curta que liga cada técnica das aulas ao ficheiro ou secção onde entra: Kimball, mapeamentos fonte-destino, BPMN, quarentena, watermark, CDC da PL04 como proposta, e a classificação de cada fonte (lote ou fluxo, pull ou push). (3) Uma figura em Mermaid do SI da ZAZA (ponto de venda, ERP, armazém, CRM, loja online, fornecedores externos, depois a origem, o MongoDB, o ETL, o DW, o Metabase e os perfis), com o estado de cada caixa: real, simulado ou em falta. Decidir explicitamente se a loja online fica fora do âmbito. O orçamento de páginas fica só como guia, sem mover secções inteiras para os anexos. *Valor:* Fecha três pontos que a rastreabilidade marca como parciais. Verificado: docs/rastreabilidade.md:33 (1.10, «falta a integração no modelo global do SI»), :34 (1.11, «falta uma tabela aula → onde entra») e :40 (E1 parcial). O glossario.md:9 e o ADR-0017:60 descrevem a ZAZA «com loja online», mas nenhum dado a cobre, e o júri pode perguntar por isso. Os cap*.md somam 38 450 palavras (wc), por isso uma página de entrada que remete cada ponto para a sua secção baixa muito o custo de leitura.

**9. Referência «decisões reais de reposição» na avaliação da deteção.** Depois de uma proposta em docs/ideias.md, acrescentar a src/analise/avaliacao_alertas.py, ou à experiência do item 6, uma referência só de leitura: ordenar os produtos de cada corte pelas reposições que a empresa fez nas semanas 0–1 depois do lançamento, sem a 1.ª reposição. Ler de dw.fact_reposicao (06_factos_internos.sql:258). Calcular a precisão no top-10 % ao lado do M2, do M0 e da regra k = 0. Ao escrever, dizer que o stock_inicial do M0 já soma as reposições terminadas antes de D+14 (variaveis.py:83; deteccao_precoce.py:32). Por isso não é um sinal novo: é o comportamento revelado da empresa usado como referência, sem afirmar causalidade. *Valor:* Responde ao ponto 2 do enunciado («vantagens e ganhos operacionais») e à pergunta «a empresa já não sabia isto?». Verificado: cap2_viabilidade.md:187 diz «nenhuma: … nem decisões reais», e enquadramento_5v.md:22 diz «não há … decisões tomadas»; as reposições semanais são decisões reais. A aproximação do revisor (0,31 contra 0,53 do M2) não foi verificada aqui e tem de ser refeita no DW depois da reexecução.

**10. Perguntas de engenharia de sistemas de dados, com uma medição única dos tempos e do plano da consulta mais lenta.** Juntar a perguntas-dificeis.md cerca de 8 perguntas com resposta curta, separando o implementado do proposto: porquê scripts e não um orquestrador, e como seria o DAG semanal (com a linha do schtasks ou do cron); SQL versionado contra dbt; SCD tipo 1 contra tipo 2; dados tardios e correções retroativas; uma coluna nova na fonte; índices e o plano da consulta mais lenta; porquê não Parquet nem um lakehouse; porque é que as regras anti-fuga não apanharam a normalização do GT e o que mudou no processo. Para a pergunta dos índices, com o DW ativo e o papel metabase_leitura, medir uma vez os tempos das consultas dos cartões (a frio e a quente), correr EXPLAIN (ANALYZE, BUFFERS) na mais lenta (em princípio dw.vw_loja_semana), e escrever o método e os números na linha do RO5 e no cap. 8. O script fica no scratchpad. *Valor:* A defesa é feita perante docentes de engenharia de sistemas de dados, e as perguntas atuais quase não tocam na plataforma. Verificado: «EXPLAIN» tem 0 ocorrências fora da auditoria; Airflow e Prefect só aparecem em ADR-0018:9 e :25; cap4_requisitos.md:147 diz «Não houve avaliação formal de desempenho»; o ADR-0020:30 tem 5,4 a 7,4 s na vista loja × semana. Há 29 CREATE INDEX no DW (contei; o revisor indicou 31). Junta a ideia do júri sobre o desenho físico com a do RO5 com números.

**Rejeitadas pelo juiz:**

- **Log-linear no catálogo, codificação fora da dobra e limiar P90 fora da amostra numa só reexecução:** Já está na auditoria (H-02 e a referência simples). Pôr o P_LOGLIN em MODELOS e em dim_modelo muda alertas, dashboards e testes de contagem a dias do congelamento. A referência log-linear entra na experiência do item 6 sem ir para o catálogo. A única lição a guardar é de ordem: fazer a H-02 antes da reexecução do GT, para os números mudarem uma só vez.
- **Concordância humana e precisão ponderada nas correspondências das reviews:** A remarcação humana já está na auditoria. Uma concordância entre membros do grupo exigiria uma segunda marcação independente da mesma amostra. O resultado das reviews é negativo e isolado dos modelos de produção, e a versão ponderada exige o DW ativo para um ganho pequeno na nota.
- **Período retroativo de 2018 na previsão por atributo:** Leva 6 h e mexe em constantes usadas em vários sítios de previsao.py. Não dá para usar o ETS, o treino é curto e o resultado sai provavelmente ambíguo. Compete diretamente com o reescalamento do GT. Os cortes de 2018 por produto (item 6) dão quase o mesmo argumento por menos de metade do custo.
- **Teste de Diebold–Mariano em painel com correção de Holm:** O ganho marginal sobre o bootstrap emparelhado que já existe é pequeno, e o teste abre uma segunda leitura a explicar na defesa. Basta uma frase sobre comparações múltiplas no cap. 9.
- **Bootstrap do nível atributo com gerador por grupo e sensibilidade ao bloco:** A incoerência fica na 3.ª casa decimal. Basta corrigir a frase das limitações: o bootstrap já reamostra em conjunto todos os termos de cada origem (avaliacao.py:56-63, gerador partilhado e blocos por origem), e o gerador partilhado explica a diferença entre as Fases 6 e 9. Mudar o código acrescenta reexecuções sem ganho visível.
- **Análise de erros da deteção por categoria e volume:** É útil, mas secundária e ficou de fora pelo limite de 10. Se sobrar meia hora, citar no cap. 7 o viés global que 14_metricas_smape_rmse.sql:62 já calcula, sem consulta nova.
- **Instantâneos como código (--instantaneo guardar/repor em main_microlotes.py):** Os mesmos dois ou três comandos SQL manuais chegam e foram aproveitados no item 3. Código novo no caminho da demonstração depois da v0.9 é risco sem ganho para a nota.
- **RO7: agendador dos micro-lotes com exclusão mútua:** É código novo no caminho da demonstração, disputa CPU e memória com o Metabase durante a apresentação e exige proposta e aprovação. Fica como proposta (Tabela 9.3, n.º 6), com a linha do schtasks ou do cron como resposta oral no item 10.
- **Monitorização da frescura e da latência (16_operacao.sql, semáforo e verificador):** Muda as contagens de consultas e cartões verificadas nos testes (47), e a auditoria já aponta que o provisionamento não arquiva cartões obsoletos. A causa das execuções presas «em_curso» já é corrigida pela auditoria. São 3 h a dias do congelamento.
- **RO3 por privilégios: papel só de leitura na origem:** A auditoria já põe todas as extrações em READ ONLY. O papel novo mexe na ligação do ETL, no .env e nos testes de integração perto da v0.9. Serve como resposta oral («próximo passo: mínimo privilégio imposto pelo servidor»).
- **Comando único de arranque e de pré-voo (src/operacao.py):** São 3,5 h de código novo com variações do formato do Docker Compose. A parte com valor real, a verificação dos SHA-256 das migrações, passou para o item 3 como consulta manual. O roteiro manual já existe.
- **CI com contrato do DW e do BI num PostgreSQL limpo:** Não dá para validar localmente com o Docker em pausa, e pode revelar falhas em tabelas vazias a dias da entrega. A auditoria já trata os testes que estão fora da CI. Fica como dívida declarada (ADR-0016).
- **Cópia de segurança fora do servidor com RPO e RTO medidos:** O instantâneo do item 3 cobre o risco real, que é a reexecução. Um dump de 2,3 GB pesa no WSL e pode ir parar a uma pasta sincronizada pelo OneDrive.
- **Linhagem de ponta a ponta (src/utils/linhagem.py):** São 3,5 h de código. A pergunta «de onde vem este número?» responde-se ao vivo com execucao_id e ctl.ficheiro_externo, e o mapa do SI (item 8) dá a visão de conjunto.
- **Notificação por e-mail local com Mailpit:** Seria um 5.º serviço, contra o princípio de componentes mínimos do ADR-0018, e mais uma peça que pode falhar no dia. O próprio revisor a marca como opcional.
- **Desenho físico completo: vista materializada alternativa e fact_compra ×10:** Há risco de memória e de disco no WSL e não sobra tempo. A parte barata (tempos e EXPLAIN da consulta mais lenta) ficou no item 10.
- **Orçamento de páginas com passagem de secções para os anexos:** Mover texto durante a passagem para Typst parte remissões entre capítulos. Ficam a tabela de conformidade (item 8) e um orçamento só indicativo.

Nota: a melhoria 1 (pedir o modelo ao docente) ficou em parte resolvida no mesmo dia: o modelo do relatório chegou (projeto Typst do grupo). Mantêm-se o número do grupo e o formato da apresentação.

## 6. Desenho: reescalamento do Google Trends sem informação futura

Plano para reescalar o Google Trends (GT) sem informação futura e reexecutar a análise. Tudo foi feito só em leitura: li o código e as quantificações saíram do CSV, com scripts no scratchpad.

**Factos da auditoria, confirmados no CSV**
- 220 semanas e 96 termos.
- 3 termos não têm nenhum valor: polyviscous, muslin cotton or silk e fluid polyviscous. São as 660 células −1, todas nestes 3 termos, por isso não há NULL parciais.
- 80 termos chegam a 100; em 24 deles o 100 cai depois de 2019-01-07.
- A mediana de 0,92 vale só para esses 24 termos. Em todos os 93 termos com dados é 1,00. A razão mínima é a de paillettes: 0,41, com o máximo de 100 a 2019-09-02.
- Achados novos:
  - 13 termos nunca chegam a 100 (grey 27, hron 48, piquet 50). A normalização do fornecedor não foi termo a termo nesta janela.
  - Contando esses 13, são 28 os termos cujo máximo cai em 2019.
  - Há 1 010 valores não inteiros.
  - Desde a semana 60 (2016-11-21), o máximo corrido mínimo é 21 (grey). Nunca há máximo 0 nas semanas usadas.

**(1) Regra**
- Para o termo k e a origem o:
  - s*(o) é a última semana disponível em o, pela mesma regra do ADR-0009/I54: s* + 7 ≤ o (semana já terminada).
  - Nas variáveis D+14 é a `semana_gt`; nos indicadores é a linha s, com t = s + 7; na previsão é a linha t − 7.
  - M_k(s*) = máximo dos valores não NULL do termo nas semanas ≤ s*.
  - f_k(o) = 100 / M_k(s*).
  - Todos os valores ≤ s* usados nessa origem são multiplicados por f_k(o).
- O máximo usa exatamente as semanas que entram nas variáveis. Nunca entra a semana a decorrer, nem o máximo à data de referência, nem o global. O DW a 2020-02-24 tem todas as semanas, por isso o máximo tem de ser calculado por origem, não por carga.
- Casos-limite:
  - máximo 0 (só zeros até s*): f = 1, porque as variáveis são 0 de qualquer modo, como hoje;
  - sem nenhum valor até s* (os 3 termos sem dados, ou antes do 1.º valor): f = NaN e as variáveis ficam NULL, como hoje;
  - NULL a meio da série: fica fora do máximo, que se mantém o da semana anterior.
- Pressupostos a declarar:
  - emula uma descarga com início fixo em 2015-10-05 e fim em o, normalizada termo a termo;
  - o arredondamento do Google não é emulado (erro ≤ 0,5 × f pontos, com f ≤ 4,76).

**(2) Onde implementar: na camada de análise**
- O DW fica cópia fiel: `transform_gtrends.py:39`, `07_google_trends.sql` e `fact_interesse_pesquisa` não mudam, e a soma exata do `verificar_fase4` continua válida.
- As variáveis m4 − m52, m4 − m4[−52] e média4 − média4[−52] são lineares nos valores; os pesos das médias só dependem do padrão de NULL. A forma mais simples dá exatamente o mesmo resultado que a regra literal: multiplicar cada variável calculada na semana s por f(s).
- Mudanças:
  - função pura nova `fator_escala_gt(indice)` em `src/analise/variaveis.py`: `maximo = indice.cummax().ffill(); return (100.0 / maximo.where(maximo > 0)).where(~maximo.eq(0), 1.0)`;
  - `variaveis._gt_por_semana` (variaveis.py:52-58): `f = fator_escala_gt(g)`, com `nivel = ((m4 - m52) * f).where(ok)` e `homologo = ((m4 - m4.shift(52)) * f).where(ok)`;
  - `indicadores.calcular_indicadores` (indicadores.py:121-123): `gt_hom = ((media4 - media4.shift(52)) * fator_escala_gt(g)).reindex(idx)`.
- `previsao.py` não muda: lê o `interesse_homologo_gt` já reescalado de `fact_tendencia_atributo`.
- Alternativas rejeitadas:
  - **Vista SQL com `max() OVER (… ROWS UNBOUNDED PRECEDING)`:** precisaria do script 16 e não poupa código. Armadilha: uma vista que divide cada valor pelo seu próprio máximo corrido mistura escalas dentro de m4/m52 e dá resultados errados.
  - **Coluna nova no facto, calculada no ETL:** exige estado entre lotes, ALTER TABLE, recarga e mudar os testes da Fase 4 e a base de demonstração.
  - **Recalcular literalmente por origem:** O(origens × semanas). Serve só de oráculo nos testes.

**Achado importante sobre a Fase 6**
- O `A_GT` e o `A_MOMENTUM_GT` padronizam o sinal por termo com o desvio-padrão das origens anteriores a 2019 (previsao.py:91-94). Uma escala constante por termo não muda nenhuma previsão.
- Por isso, os números atuais da Fase 6 são exatamente os de uma «descarga na origem» e não tinham fuga.
- Com a regra uniforme (opção A), mudam por coerência do protocolo (sinal guardado com a escala de cada semana), não por remoção de fuga.
- Onde a fuga pesa de facto:
  - P_M1_GT e P_M3_TALOES_GT: HistGradientBoosting sobre valores absolutos dos 96 termos juntos;
  - a coluna descritiva guardada no facto.
- Hipótese não medida: o ganho de WAPE do M1 sobre o M0 (0,466 contra 0,482) concentra-se no corte 2019-01-01 (0,591 contra 0,667) e pode vir em parte da fuga.

**Quantificação no CSV**
- f > 1 em 62,5 % das células termo × semana de 2016-11-21 a 2018-12-31 (74 termos; mediana 1,068; p90 1,49; máximo 4,76).
- f > 1 em 30,1 % em 2019 (37 termos; p90 1,19; máximo 3,70).
- Aproximação por produto, com sales.csv e restocks.csv, sem o DW: cerca de 95 % dos produtos anteriores a 2019 e cerca de 64 % dos de 2019 têm pelo menos uma das 6 variáveis GT alterada.

**(3) Testes novos**
- 3 unitários, em `tests/unitarios`, que correm na CI:
  - U1: casos-limite do fator;
  - U2: variáveis D+14 com um máximo futuro e com um máximo na semana que contém a origem (por terminar), mais o oráculo da descarga em o;
  - U3: o mesmo para `interesse_homologo_gt`.
- 2 de integração:
  - I1 na Fase 5: renormalização do fornecedor nos dados reais;
  - I2 na Fase 6: invariância a uma escala constante por termo.
- U2, U3 e I1 falham hoje.
- Os testes de perturbação atuais passam apesar da fuga, porque só mudam valores futuros e mantêm os passados. São eles: `test_fase5` l.164 e l.178, `test_fase5` l.97, `test_fase6` l.105 e a igualdade do M2 na Fase 10.

**(4)–(6)** estão nos passos, nas listas de números e documentos afetados, nos riscos e nas decisões.

**Tempo:** cerca de 11 h no total. A execução em si é curta: cerca de 3 a 10 min de análise e 10 min de testes, mais 30 min da base de demonstração.

Scripts de quantificação:
- <pasta de rascunho>
- <pasta de rascunho>
- <pasta de rascunho>

| # | Passo | Ficheiros | Verificação | Horas |
|---|---|---|---|---|
| 1 | Proposta e decisão antes do código, como exige o CLAUDE.md 4.1. - Entrada em `docs/ideias.md`: regra, local, protocolo da Fase 6 e alternativas, incluindo «não fazer». - ADR-0021 «Escala do Google Trends sem informação futura», com linha no índice `docs/decisoes/README.md`. - Emendas:   - ADR-0009: acrescentar às regras anti-fuga as «normalizações do fornecedor»;   - ADR-0004: na consequência e na pergunta «O que significa o 100?», passa a ser 100 = máximo conhecido até à semana. - Incluir no ADR a explicação da invariância da Fase 6 e a resposta ao júri. | docs/ideias.md; docs/decisoes/ADR-0021-escala-google-trends-sem-futuro.md (novo); docs/decisoes/README.md; docs/decisoes/ADR-0009-regras-anti-fuga.md; docs/decisoes/ADR-0004-google-trends-fonte-externa.md; docs/decisoes.md (nova entrada I-nn) | Aprovação explícita do utilizador registada antes de mexer em src/.  O ADR tem ≥ 2 opções + «não fazer», gatilhos e perguntas do júri. | 0.75 |
| 2 | Testes primeiro, para ver o vermelho.  Unitários (`pytestmark` unitario, correm na CI): - U1 `test_fator_escala_gt_casos_limite`:   - [NaN, 0, 0, 5, NaN, 2, 20, 10] dá [NaN, 1, 1, 20, 20, 20, 5, 5];   - importar `fator_escala_gt` dentro do teste, para o módulo continuar a carregar antes de a função existir. - U2 `test_variaveis_gt_nao_dependem_de_maximo_futuro`:   - série latente de 170 semanas desde 2016-01-04 para os atributos 10/20/30;   - `_fornecedor()` põe cada termo a 100 no máximo da janela inteira;   - cenário B com picos de 10× o máximo na semana 2019-01-28 (contém a origem, ainda por terminar) e em 2019-03-04;   - com PRODUTOS (origem 2019-01-28), as 6 colunas gt_* não são NaN e são iguais nos dois cenários (rtol 1e-12);   - também iguais ao resultado com `_descarga_em(latente, origem)` (só semanas com s + 7 ≤ o, a 100 no seu máximo). - U3 `test_indicadores_gt_nao_dependem_de_maximo_futuro`:   - o mesmo com `_semanal()`: `interesse_homologo_gt` das linhas com s + 7 ≤ t é igual;   - oráculo para 3 semanas: `calcular_indicadores(..., _descarga_em(latente, s + 7), ...)` na linha s.  Integração: - I1 `test_gt_reais_nao_dependem_de_um_maximo_futuro(dados_reais)`, grupo 2 da Fase 5:   - `g2 = gt` com `indice_interesse / 2` em todas as semanas e 100 em 2019-01-07: é o que o fornecedor faria se surgisse um novo máximo depois de t;   - indicadores com semana + 7 ≤ 2019-01-07 e variáveis D+14 com data_origem ≤ 2019-01-07 iguais (rtol 1e-9);   - mínimos: > 1 000 linhas com GT e > 500 produtos com `gt_cor_nivel`. - I2 `test_previsao_invariante_a_escala_constante_por_termo(tendencia)`, grupo 1 da Fase 6:   - multiplica `interesse_homologo_gt` de cada termo por uma constante (rng fixo, 0,2 a 5);   - as previsões de A_GT e A_MOMENTUM_GT ficam iguais (`com_ets=False`, rtol 1e-9). | tests/unitarios/test_indicadores_e_variaveis.py; tests/test_fase5_analise.py; tests/test_fase6_previsao.py | Com o código atual: - `python -m pytest tests/unitarios/test_indicadores_e_variaveis.py -k "maximo_futuro"`: U2 e U3 falham (os valores anteriores a o mudam); - com o Docker ligado, `python -m pytest tests/test_fase5_analise.py -k maximo_futuro` falha (linhas anteriores a t passam a metade); - I2 passa e documenta que a Fase 6 não tinha fuga.  Guardar o resultado como evidência da fuga. | 1.5 |
| 3 | Implementar. - `fator_escala_gt` em `variaveis.py`. - 2 linhas em `_gt_por_semana` e 1 em `calcular_indicadores`, como no resumo. - Atualizar as docstrings:   - variaveis.py:10-14 (acrescentar «escala: 100 no máximo das semanas já terminadas»);   - indicadores.py:18;   - deteccao_precoce.py:7;   - previsao.py:17-22 (o g1 é o sinal guardado na escala da sua semana);   - catalogo_modelos.py:20. - Sem mudanças no ETL, no SQL nem em `previsao.py`. | src/analise/variaveis.py; src/analise/indicadores.py; src/analise/deteccao_precoce.py (docstring); src/analise/previsao.py (docstring); src/analise/catalogo_modelos.py (texto das variáveis) | - `python -m pytest -m unitario` (≈ 8 s): todos passam, incluindo U1–U3. Os testes antigos de GT constante continuam a dar 0, porque 0 × f = 0. - `ruff check .` (CI). | 0.5 |
| 4 | Preparar a reexecução e tirar a fotografia «antes», só de leitura. - Libertar a cache do WSL e correr os passos pesados um a um, em primeiro plano. - Ligar os contentores: `docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw`. - Guardar o estado atual:   - `python -m src.utils.verificar_fase5 > <scratch>\antes_f5.txt`   - `python -m src.utils.verificar_fase6 > <scratch>\antes_f6.txt` - Os CSV versionados `docs/relatorio/anexos/repositorio/G_avaliacao_deteccao.csv` e `G_comparacao_atributo.csv` já guardam os valores antigos e servem de referência. | nenhum no repositório (saídas no scratchpad) | - verificar_fase5: 18/18. - verificar_fase6: tudo OK. - As médias impressas coincidem com fase5_analise.md §7.2 (M0 0,482, M2 0,412, M1 0,466, M3 0,417). | 0.25 |
| 5 | Reexecutar a análise no DW principal. - O ETL não é preciso: o DW fica igual e os watermarks estão a 2020-02-24; a mesma referência é aceite. - Correr pela ordem:   - `python -m src.main_analise --etapa tendencias --data-referencia 2020-02-24` (≈ 40 s em fase5_analise.md §3; 91 s na preparação da Fase 10);   - `python -m src.main_analise --etapa deteccao --data-referencia 2020-02-24` (≈ 45 s; 117–504 s na Fase 10);   - `python -m src.main_analise --etapa previsao --data-referencia 2020-02-24` (≈ 50 s no computador do grupo; «≈ 1,5 min» no README e na fase6; 211 s na Fase 10). - A sensibilidade não usa GT e não precisa de correr (≈ 2 min; 371 s). `--etapa todas` também serve, mas repete-a sem necessidade. | nenhum ficheiro; escreve dw.fact_tendencia_atributo, ml.variaveis_produto_d14, dw.fact_previsao, ml.avaliacao_deteccao, ml.antecedencia_deteccao, ml.curva_espera_deteccao (igual), ml.comparacao_atributo | - `tendencias`: «inseridas/alteradas» > 0; as contagens de alertas ficam iguais (3 583/115/77). - `deteccao`: M0, M2 e ingénuo com as mesmas métricas do «antes»; só M1 e M3 mudam. - `previsao`: 47 446 previsões; só A_GT e A_MOMENTUM_GT mudam. - Repetir cada etapa dá «0 inseridas/alteradas». | 0.5 |
| 6 | Correr os verificadores e as baterias de testes. - Verificadores:   - `python -m src.utils.verificar_fase5 > <scratch>\depois_f5.txt`   - `python -m src.utils.verificar_fase6 > <scratch>\depois_f6.txt` - Testes:   - `python -m pytest tests/test_fase5_analise.py tests/test_fase6_previsao.py -m "not completo"`   - `python -m pytest -m "not lento and not completo"` (≈ 4–5 min segundo as fases 5 e 6; agora com mais testes). - Os testes de reexecução idempotente só passam depois do passo 5. | nenhum (saídas no scratchpad) | - Contagens fixas dos verificadores iguais: 13 685; 5 577/5 575; 5 × 1 887; 47 446; 126; termos 22/10/22. São a guarda de que o tratamento dos NULL não mudou. - I1 passa e U2, U3 e I2 passam. - `test_revalidacao_dos_resultados_exploratorios` (test_fase5 l.309) codifica um resultado («o GT não melhora o M2 de forma consistente»). Se falhar, é resultado novo: decide-se segundo a decisão 3, nunca se desativa. | 0.5 |
| 7 | Isolar o efeito do GT face aos outros achados que mudam números. - O H-02 (codificação pela média com validação cruzada; limiar P90 fora da amostra) e a referência log-linear D1–14 mudam M0 e M2. - Primeiro, correr a `deteccao` só com a correção do GT: mede-se o efeito do reescalamento com M0 e M2 iguais. - Depois, aplicar o H-02 e a referência e correr `deteccao` e `previsao` uma última vez: são os números finais para v0.9 e para o relatório. - O RM9 (guardar o modelo) entra nesta última execução. | src/analise/deteccao_precoce.py (H-02, noutra tarefa); saídas no scratchpad | Tabela antes / só GT / final para M0–M3 por corte, guardada no scratchpad e depois no Anexo G.  Na execução «só GT», M0, M2 e ingénuo iguais bit a bit: HistGradientBoosting com random_state=0 e sem paragem antecipada, porque o treino tem menos de 10 000 linhas (3 286 a 4 789). | 0.5 |
| 8 | Quantificar e regenerar os artefactos derivados com consultas só de leitura, não à mão. - Exportar `ml.avaliacao_deteccao` e `ml.comparacao_atributo` para `G_avaliacao_deteccao.csv` e `G_comparacao_atributo.csv`. Acrescentar as colunas sMAPE e RMSE, que faltam no CSV atual. - Exportar o ganho do `ml.comparacao_atributo` (período 2019) para `ganhos_previsao_atributo.csv`. - `python docs/relatorio/figuras/gerar_fig7_2.py`. - Escrever a tabela antes/depois de M1 e M3, por corte e na antecedência. Com a opção A, também A_GT e A_MOMENTUM_GT, com a tabela antiga como sensibilidade «descarga na origem». | docs/relatorio/anexos/repositorio/G_avaliacao_deteccao.csv; docs/relatorio/anexos/repositorio/G_comparacao_atributo.csv; docs/relatorio/figuras/ganhos_previsao_atributo.csv; docs/relatorio/figuras/fig7_2_ganhos_previsao_atributo.png; docs/relatorio/anexos/G_resultados_completos.md | - Médias do CSV = `dw.vw_avaliacao_modelo` (tolerância 1e-9). - Linhas sem GT iguais às do CSV antigo. - 40 e 126 linhas. | 1 |
| 9 | Atualizar o Metabase. - Textos em `src/metabase/dashboards.py`:   - TEXTO_GT: acrescentar «índice na escala da versão entregue (100 = máximo de 2015-10 a 2019-12); os modelos usam a escala conhecida em cada semana»;   - TEXTO_DETECAO, TEXTO_AVALIACAO e TEXTO_LIMITACOES: só se as conclusões sobre o GT mudarem. - Ligar e provisionar:   - `docker compose --env-file .env -f docker/docker-compose.yml up -d metabase`   - `python -m src.metabase.provisionar` (idempotente; tempo não registado nos documentos). - Os cartões são SQL sobre o DW, por isso os dados atualizam-se sem reprovisionar. Só os textos o exigem. - Esquema igual: não é preciso sincronizar. - Novas capturas dos dashboards 2 e 4, que mostram M1/M3 e A_GT nos filtros, e do 5 se o texto mudar, com `docs/relatorio/figuras/juntar_capturas.py`. | src/metabase/dashboards.py; docs/relatorio/figuras/fig7_4_dashboard2_deteccao.png; fig7_6_dashboard4_avaliacao.png; fig7_7_dashboard5_google_trends.png (se o texto mudar) | - `python -m src.utils.verificar_fase7` (12/12). - `python -m pytest tests/test_fase7_metabase.py` (32 passed). - Todos os cartões com dados. | 1 |
| 10 | Recriar a base de demonstração dos micro-lotes. - Em rigor, não é obrigatório para o que a demonstração mostra: o alerta do M2 e os alertas por atributo não usam GT. Um lote com `tendencias` recalcula todo o `interesse_homologo_gt`, e a `deteccao` refaz M1 e M3. - Mas as linhas A_GT e M1/M3 ficam desatualizadas até essas etapas correrem, e outros achados mexem em `main_microlotes` (guarda). Por isso, recriar uma vez no fim de todas as correções, depois de v0.9 e antes dos ensaios (até 18/12). - Comandos:   - `python -m src.main_microlotes --preparar --inicio 2019-10-07 --recriar` (≈ 28 min; 1 661 s medidos)   - `python -m src.metabase.provisionar --demo`   - `python -m src.main_microlotes --semanas 2` (2019-10-14 e 2019-10-21; ≈ 3 min)   - ensaio do lote ao vivo: `python -m src.main_microlotes --semanas 1 --analise tendencias,deteccao` (≈ 3 min) - Opcional: `python -m pytest tests/test_fase10_microlotes.py` (≈ 9 min; 545 s medidos). | nenhum (base visuelle_dw_demo; apaga só a base de demonstração) | - Lote de 2019-10-28: 71 produtos e 14 alertas do M2, iguais aos do DW principal (o M2 não usa GT). - Repetir o último lote não muda factos nem watermarks. | 0.75 |
| 11 | Atualizar a documentação técnica e o relatório (fonte Markdown e projeto Typst). - Regra e testes:   - fase4_google_trends.md §semântica, l.14, 44, 115 e 210;   - fase5_analise.md: §7.2 M1/M3, sMAPE/RMSE, coluna M3 por corte, conclusão 2, §7.3 nova linha «escala do GT», §7.5 linhas M1/M3, §anti-fuga l.327-328, testes;   - fase6_previsao.md §6 e §7 (só com a opção A) e a nota de invariância;   - fase10_microlotes.md §4: nota de que a equivalência do M2 não podia detetar a fuga. - Relatório:   - cap7: Tabela de M1/M3 (l.121-126), tabelas de ganhos (l.201-215, opção A), 7.4 anti-fuga, Tabela 7.16 (l.341-344);   - cap8: contagens de testes;   - cap9: l.26, l.54 e l.131 (nova fuga corrigida);   - cap10: l.32 e l.60, se a conclusão mudar;   - resumos;   - Anexos A (comentários das colunas), E e repositorio/E_lista_testes.md, F, G. - Contagem de testes: 314 passa a 319 e os unitários de 107 a 110, antes dos outros achados. | docs/fase4_google_trends.md; docs/fase5_analise.md; docs/fase6_previsao.md; docs/fase10_microlotes.md; docs/relatorio/cap7_visualizacao_analise.md; cap8_construcao_validacao.md; cap9_analise_critica.md; cap10_conclusao.md; montagem/01_resumos.md; anexos/A_dicionario_dados.md; anexos/E_testes_aceitacao.md; anexos/repositorio/E_lista_testes.md; anexos/F_auditoria_validacao.md; anexos/G_resultados_completos.md; projeto Typst (main.typ e capítulos) | - Uma pesquisa por 0,466, 0,417, 0,355, 0,504, 272,8, 243,7, «11 dias», 346, 36,7, 22,5, 53,2 e, com a opção A, −0,016 e «8 dos 9» não devolve valores antigos fora da tabela de sensibilidade. - Os números do relatório coincidem com os CSV do Anexo G. | 3 |
| 12 | Atualizar a apresentação e os registos. - `notas.md` §7: resposta a «O que significa o valor 100?»; Limitações. - `perguntas-dificeis.md`:   - n.º 17 revisto;   - pergunta nova: «O índice 0–100 do Google Trends usa o futuro?» Resposta: usava a escala da versão final; agora cada semana usa o máximo conhecido; na Fase 6 a padronização por termo já anulava o efeito, e o teste I2 prova-o. - `rastreabilidade.md`: testes U1–U3, I1 e I2. - `glossario.md`: «índice relativo». - Entrada em `diario.md` e em `decisoes.md`. | docs/apresentacao/notas.md; docs/apresentacao/perguntas-dificeis.md; docs/rastreabilidade.md; docs/glossario.md; docs/diario.md; docs/decisoes.md | Cada afirmação nova tem evidência: ficheiro:linha ou comando + resultado. Sem «garantir» nem «assegurar». | 0.75 |

**Riscos:**

- **A conclusão sobre o GT pode mudar.** O M1 ou o M3 podem melhorar ou piorar de forma consistente, e o mesmo pode acontecer ao A_GT com a opção A. - Impacto: o `test_revalidacao_dos_resultados_exploratorios` (test_fase5 l.309) codifica a conclusão e falharia; os textos dos dashboards, o cap7, o cap9, o cap10 e os resumos teriam de mudar. - Mitigação: fixar a regra de leitura antes de correr (decisão 3); se o resultado mudar, atualizar o teste para o novo resultado, sem o desativar; mostrar a tabela antes/depois como evidência da correção.
- **Escalas misturadas na opção A.** Com a opção A, o z-score da Fase 6 junta linhas com escalas de semanas diferentes. Quando surge um novo máximo, a série guardada tem uma quebra (37 termos em 2019), e um júri atento pode objetar. - Mitigação: o teste I2 prova que a escala constante por termo é irrelevante; a tabela antiga fica como sensibilidade «descarga na origem», igual à opção B; a explicação vai no ADR-0021.
- **Ruído de arredondamento amplificado.** O fator chega a 4,76 (grey) e 3,03 (paillettes) a partir da semana 60, por isso o arredondamento do fornecedor (±0,5) passa a até ±2,4 pontos. - Mitigação: declarar como limitação; não acrescentar limiares novos, que seriam escolhas feitas com os dados de avaliação.
- **Normalização do fornecedor desconhecida.** 13 termos nunca chegam a 100 (grey 27, hron 48, piquet 50) e há 1 010 valores não inteiros: a normalização original não foi só termo a termo nesta janela (talvez conjunta entre termos ou com outra janela). - Mitigação: a regra normaliza cada termo ao seu próprio máximo corrido, o que também remove essa escala desconhecida; documentar no fase4 e no ADR-0004.
- **Atraso de publicação.** A regra mantém s + 7 ≤ o (ADR-0009/I54). Na prática, o Google pode publicar a semana horas ou dias depois do fim. - Mitigação: declarar como pressuposto. Uma variante conservadora (+1 semana) mudaria todas as variáveis GT e não se recomenda agora.
- **Erro de implementação a mudar o padrão de NULL.** Se a função tratar mal os NULL, a seleção de termos da Fase 6, a regra «sem índice, sem previsão» e as contagens mudam. - Mitigação: os verificadores fixam 47 446, 126, 22/10/22 e 5 × 1 887; o U1 testa os casos-limite; a regra `where(~maximo.eq(0), 1.0)` mantém NaN onde não há valores.
- **Ordem dos testes.** Os testes de idempotência (test_fase5 l.336 e test_fase6 l.258) esperam 0 alterações e falham se correrem antes da reexecução. - Mitigação: correr a análise (passo 5) antes das baterias (passo 6).
- **Números a mudar duas vezes.** O H-02, a referência log-linear e o RM9 também mudam a deteção. Se forem corrigidos em momentos diferentes, os números dos documentos mudam duas vezes e há risco de incoerência. - Mitigação: uma execução só com o GT, para isolar o efeito, e uma execução final com tudo antes de v0.9; tabelas geradas por consulta, nunca transcritas à mão.
- **Prazo.** A v0.9 a 13/12 pode deslizar 1–2 dias. - A execução é curta (cerca de 10–15 min de análise e testes mais 30 min da base de demonstração); o grosso é a documentação (cerca de 4 h). - Mitigação: corrigir primeiro os achados que mudam números, congelá-los antes de passar o relatório para Typst e recriar a demonstração só no fim (até 18/12).
- **Memória e Docker.** O Docker está em pausa e o WSL tem pouca memória. - Mitigação: libertar a cache do WSL e correr as etapas uma a uma em primeiro plano; a sensibilidade não precisa de correr (poupa 2 a 6 min).
- **Reescalamento duplo.** No futuro, alguém pode reescalar também no DW ou no ETL. - Mitigação: uma só função, com um comentário explícito em `fact_interesse_pesquisa` («escala da versão entregue; os modelos usam `fator_escala_gt`») e no ADR-0021.
- **Artefactos desatualizados.** As capturas do Metabase (fig7_4, fig7_6) e a Fig. 7.2 ficam desatualizadas se não forem regeneradas. - Mitigação: o passo 8 e o passo 9 incluem a regeneração; verificar que as legendas e os números das figuras coincidem com o Anexo G.

**Decisões propostas:**

- **1. Protocolo da Fase 6.** - A (recomendada): regra uniforme. O sinal g1 é o guardado com a escala da sua semana e o `previsao.py` fica igual. Os números de A_GT e A_MOMENTUM_GT mudam por coerência do protocolo, não por fuga; a tabela antiga fica como sensibilidade «descarga na origem», que o teste I2 mostra ser equivalente. - B: manter os números da Fase 6. Em `main_analise._previsao`, divide-se o sinal pelo fator (cerca de 10 linhas) e justifica-se pela invariância. Poupa documentação, mas é mais subtil de explicar.
- **2. Sequência das correções que mudam números.** Fazer uma execução da `deteccao` só com o GT, para isolar o efeito no M1 e no M3, e uma execução final com o H-02, a referência log-linear e o RM9, antes de v0.9.
- **3. Regra de leitura fixada antes de correr.** Exemplo: - se o M3 passar a bater o M2 nas 3 métricas médias, ou o M1 bater o M0 nas 3, reporta-se como resultado novo e atualiza-se `test_revalidacao`; - caso contrário, mantém-se «sem ganho consistente».  O mesmo vale para «pior em 8 dos 9 casos» na opção A.
- **4. Comentários no DW.** Acrescentar um script `database/dw/16_escala_google_trends.sql` só com COMMENT ON (`fact_interesse_pesquisa`, `fact_tendencia_atributo.interesse_homologo_gt`, `ml.variaveis_produto_d14.gt_*`) e a sua entrada em `FICHEIROS_SQL` (src/bootstrap/criar_dw.py:25-28), ou limitar a mudança à documentação. Recomendo o script: são cerca de 15 min, e os COMMENT atuais dizem «SÓ DESCRITIVO» quando o A_GT usa a coluna.
- **5. Forma do registo da decisão.** ADR-0021 novo (recomendado) ou só emendas ao ADR-0004 e ao ADR-0009.
- **6. Base de demonstração.** Recriá-la uma vez, no fim de todas as correções (≈ 28 min mais 2 lotes), ou mantê-la e deixar que os lotes seguintes a atualizem. O que a demonstração mostra não usa GT.
- **7. Dashboard 5.** Mostrar também a série com a escala de cada semana (não recomendado: a 2020-02-24, a versão entregue é a escala conhecida) ou só acrescentar uma frase ao TEXTO_GT (recomendado).
- **8. Atraso de publicação.** Manter s + 7 ≤ o (ADR-0009, recomendado) ou adotar uma margem conservadora de mais uma semana para todo o GT, o que muda todas as variáveis GT e não só a escala.

## 7. Desenho: relatório em Typst com o modelo do grupo

Plano para passar o relatório para Typst com o modelo do grupo. Nada foi alterado no repositório: os scripts de análise só leram ficheiros e estão no scratchpad.

O QUE FOI VERIFICADO
- Enunciado (4 páginas): não há limite de páginas nem formato de ficheiro imposto. Pede um «relatório técnico, de acordo com o modelo fornecido pelo docente», que cubra os pontos 1 a 9 (correspondem aos capítulos 1 a 9). A entrega é por correio eletrónico até às 24h00 de 20/12, com o assunto «MIA-ESD-2026-27 – Entrega do Trabalho Prático (Grupo XX)».
- Markdown atual:
  - 206 tabelas: 110 com legenda (84 nos capítulos, 26 nos anexos) e 96 sem legenda (56 delas estão em anexos/repositorio).
  - 18 figuras, mais 3 reproduções no Anexo D.
  - 12 blocos de código, todos no Anexo H. Não há notas de rodapé, HTML nem «$».
  - 19 referências e cerca de 25 citações.
  - Remissões: cerca de 65 a tabelas, 22 a figuras, 170 a capítulos («Capítulo N» e «Cap. N»), 100 a secções (muitas como «(6.8)») e 26 a anexos.
- Fontes (tabela de carateres lida diretamente dos .ttf): todos os carateres especiais existem em Calibri e em Carlito, incluindo ×, ≥, ≤, −, →, ●, ○, ⁻¹ e ₂. Há duas exceções:
  - ✓ (17 ocorrências) não existe em nenhuma das duas;
  - ₛ (2 ocorrências) não existe na Carlito.
- A montagem atual não se reproduz nesta máquina. O render.py precisa de playwright, pypdf, pdftotext e PIL, que não estão instalados. Além disso, o passo Markdown → HTML (corpo.html) não está em nenhum script.
- O pre-commit recusa ficheiros com mais de 5 MB e a ADR-0014 diz que «no Git ficam as fontes em Markdown»; esta ADR terá de mudar.
- Versões disponíveis hoje: Typst 0.15.1 (winget) e 0.15.2 (PyPI); pandoc 3.14 (winget); pypandoc_binary 1.17.
- Sem compilador instalado, não pude confirmar o comportamento do Typst em alguns pontos. Estão listados nos riscos e validam-se no passo 4.

(1) ESTRUTURA PROPOSTA
A raiz do projeto Typst passa a ser docs/relatorio/, igual ao projeto web. Assim, figuras/ e anexos/repositorio/ ficam onde estão e os caminhos relativos funcionam localmente e na web.
- main.typ: o do grupo, com os #include dos capítulos e anexos e #show: regras.
- template.typ e cover.typ: cópias exatas do grupo, nunca editadas, com o SHA-256 registado.
- zaza.typ: as nossas regras e funções.
- siglas.typ e referencias.typ.
- fonts/ (Carlito e licença OFL) e images/uminho.png.
- capitulos/01_introducao.typ … 10_conclusao.typ.
- anexos/00_anexos.typ e anexos/A_dicionario_dados.typ … I_inventario_scripts.typ.
- anexos/repositorio/ e figuras/, sem alterações.
- referencias_verificacao.md: as notas e a correspondência que hoje estão em bibliografia.md, sem a lista.
- README.md do relatório.
- build/ (ignorado pelo Git).
- Código: src/utils/relatorio.py (permanente), src/utils/relatorio_conversao.py (uso único) e tests/unitarios/test_relatorio.py.

(2) FONTE DE VERDADE: o Typst, com uma conversão única. O conversor pode ser corrido de novo até ao congelamento do Markdown. Razões:
- As correções da auditoria vão acrescentar secções, tabelas e figuras (Fases 9 e 10, dashboard 7, D-03, referência log-linear, GT reescalado). O Typst numera sozinho e falha a compilação se um rótulo não existir. Hoje as remissões são texto e a renumeração é feita à mão.
- A paginação precisa de controlo direto: larguras das colunas, páginas em paisagem, legendas. Com conversão em cada montagem, esse controlo teria de passar por configuração do conversor, e qualquer edição feita no Typst seria apagada na montagem seguinte.
- Um conversor usado em cada montagem tem de aguentar todas as edições futuras. O de uso único só tem de acertar uma vez, com revisão manual.
- O modelo do grupo já é Typst.
- Custo: o Typst lê-se pior no GitHub do que o Markdown, e as tabelas são mais verbosas.

(3) MAPEAMENTO DAS CONVENÇÕES
- Títulos:
  - «# 4. X» passa a «= X <cap-requisitos>»;
  - «## 4.1 X» passa a «== X <sec-…>»;
  - os níveis 3 passam a ser numerados pelo template;
  - os rótulos são semânticos, para não ficarem errados quando a numeração mudar.
- Tabela com legenda: «**Tabela X.Y — título** (resto)» seguida da tabela passa a #figure(table(columns: (…), table.header[*…*]…), caption: [título], kind: table) <tab-…>.
  - Se o «resto» tiver mais de cerca de 60 carateres, sai da legenda para uma nota por baixo da tabela.
  - Tabelas sem legenda ficam #table simples, fora de figure. Dentro de figure contariam para a numeração.
- Figura: «**Figura X.Y — título** (`figuras/f.png`). Descrição» passa a #figure(image("figuras/f.png", width: 100%), caption: [título]) <fig-…>, com a descrição num parágrafo a seguir. Os .bpmn e .mmd entram pelo respetivo .png.
- Remissões:
  - «Tabela 4.3» passa a @tab-…;
  - «Tabelas 4.3 a 4.5» passa a «Tabelas #n(<a>) a #n(<b>)», em que n() é a remissão só com o número;
  - «Capítulo 6» passa a @cap-…, e «Cap. 6» a @cap-…[Cap.];
  - «secção 7.3» passa a @sec-…;
  - «(6.8)» passa a (#n(<sec-…>));
  - «Anexo G» passa a @anexo-g;
  - os «§2.1» que apontam para outros documentos ficam em texto.
- zaza.typ define:
  - a numeração por capítulo («Tabela 4.3») e por letra nos anexos («Tabela G.3»);
  - os suplementos explícitos «Capítulo», «secção» e «Anexo», porque a tradução portuguesa do Typst pode usar a grafia brasileira de «secção»;
  - a legenda das tabelas por cima.
- Citações APA: ficam em texto, e referencias.typ guarda a lista à mão com recuo francês. Não recomendo usar bibliography(). As 19 entradas já estão verificadas com convenções portuguesas («s.d.-a», «Consultado em», «Em», «3.ª ed.», «e» nas citações narrativas), e o estilo apa do Typst reescrevê-las-ia. Com tão poucas entradas, o ganho é pequeno. A correspondência entre citações e entradas é verificada pelo script.
- Notas de rodapé: não há. Se forem precisas, usar #footnote[…].
- Código: os blocos ```powershell mantêm-se, em letra de 8 pt e com fundo.
- Tabelas com mais de 22 linhas: figura quebrável, com o cabeçalho repetido em cada página.

(4) ANEXOS LONGOS
- A_dicionario_completo.md (71 KB), E_lista_testes.md (29 KB) e os 2 CSV ficam fora do PDF, no repositório. Proponho anexá-los também ao PDF com pdf.embed, porque o professor pode não ter acesso ao repositório.
- E_lista_testes.md tem de ser regenerado: lista 194 funções e o sistema tem 314 testes.
- O Anexo G passa a ser gerado com csv() a partir dos CSV, em páginas em paisagem. Depois da reexecução com o GT reescalado, basta exportar os CSV de novo e recompilar.
- O Anexo A (cerca de 27 páginas) fica no PDF em paisagem, ou passa para o repositório: é uma decisão tua.

(5) O QUE FICA OBSOLETO E SE APAGA
- Em montagem/: montar.py, render.py, folhas.py, estilo.css, capa.html, 00_capa.html, os dois consolidados (cerca de 350 KB cada, desatualizados), 01_resumos.md, 02_siglas.md e verificacao_visual.md. O histórico do Git e a release v0.1 guardam-nos.
- Os cap*.md, os anexos/*.md já convertidos e a lista de bibliografia.md, no mesmo PR da conversão. Isto evita ficarem duas fontes de verdade.
- O conversor, depois de a conversão ser aceite.
- Mantêm-se: figuras/, anexos/repositorio/ e os documentos de processo (indice_proposto.md e outros).

(6) SCRIPT: python -m src.utils.relatorio, só com a biblioteca padrão e a CLI do Typst. Tem quatro comandos (detalhe no passo 8):
- compilar: --ignore-system-fonts com a Carlito do repositório, para dar o mesmo resultado que o projeto web;
- verificar: zero avisos; remissões resolvidas (o Typst falha se faltar um rótulo) e zero remissões em texto que tenham ficado por converter; páginas (total e por capítulo, através de metadados); figuras presentes e tamanho do PDF; listas de figuras e de tabelas com mapa rótulo → número, comparadas com a compilação anterior; correspondência das citações; regras de escrita; glifos que faltem na Carlito;
- empacotar: o zip para a web;
- comparar-web.

(7) PÁGINAS
- A versão de 01/11 tinha capa + 176 páginas: capítulos 102, anexos 62 (A 27, G 10), elementos iniciais 10.
- No novo modelo, a densidade de texto é semelhante: Calibri 10 pt em cerca de 15 cm de largura equivale a Liberation Serif 11 pt em 16,8 cm.
- Estimativa: cerca de 175 a 190 páginas com o conteúdo atual, e 190 a 210 depois das correções da auditoria.
- O enunciado não tem limite. Se quiserem reduzir, passar o Anexo A para o repositório poupa cerca de 25 páginas.

(8) RISCOS: ver a lista de riscos.

(9) SINCRONIZAÇÃO COM O PROJETO WEB
- O projeto do outro membro não é alterado.
- Na primeira vez, gera-se o zip completo e o utilizador carrega-o num projeto web seu, arrastando a pasta extraída para o painel de ficheiros. Fixa a mesma versão do compilador nas definições e partilha o projeto com o grupo só para leitura.
- Depois, só zips incrementais. A edição faz-se apenas no repositório, e corre-se comparar-web antes de cada carregamento para detetar mudanças do grupo no template.typ ou no cover.typ.
- Se o grupo quiser a versão final no projeto do dono, é o dono que carrega o zip.

CALENDÁRIO PROPOSTO (cerca de 17 h no total)
- 11/12: passos 1–5. As edições ao Markdown podem continuar até ao congelamento, no fim do dia.
- 12/12: passos 6–9.
- 13/12: passos 10–11. A partir daí, as correções de texto fazem-se no Typst.
- O Anexo G e a Figura 7.2 refazem-se depois da reexecução com o GT reescalado.
- PDF final a 19/12.

Scripts de análise usados (só leitura):
- <pasta de rascunho>
- <pasta de rascunho>

| # | Passo | Ficheiros | Verificação | Horas |
|---|---|---|---|---|
| 1 | Proposta e ADR-0021 «Relatório em Typst com o modelo do grupo», com os campos do CLAUDE.md (opções: Typst como fonte única; Markdown convertido em cada montagem; manter HTML/Chromium; não fazer). Registo em docs/ideias.md e atualização da ADR-0014 (o Git passa a guardar as fontes em Typst, as figuras e, se aprovado, a Carlito). Esperar aprovação explícita antes de instalar ou converter. | docs/decisoes/ADR-0021-relatorio-em-typst.md; docs/decisoes/README.md; docs/decisoes/ADR-0014-dados-e-binarios-fora-do-git.md; docs/ideias.md | A ADR tem todos os campos do §4.3 (incluindo «como explicar ao professor» e perguntas do júri) e a aprovação fica registada. | 0.5 |
| 2 | Instalar as ferramentas, depois de aprovado. CLI do Typst na mesma versão que o projeto web mostra nas definições (winget install --id Typst.Typst --version <x>; hoje há a 0.15.1). Pandoc só para a conversão, num ambiente descartável fora do repositório (python -m venv <scratch>\venv-pandoc; pip install pypandoc_binary==1.17). Nada entra no .venv nem no requirements.lock. Opcional: extensão Tinymist no VS Code, para pré-visualizar. | nenhum ficheiro do repositório | typst --version igual à da web; pandoc --version; typst fonts --ignore-system-fonts --font-path docs/relatorio/fonts mostra só a Carlito e as fontes embutidas. | 0.3 |
| 3 | Trazer o modelo do grupo para o repositório sem o alterar. Descarregar ou copiar do projeto web main.typ, template.typ, cover.typ, fonts/ (Carlito e OFL) e images/uminho.png para docs/relatorio/, e registar o SHA-256 do template.typ e do cover.typ. Acrescentar «*.typ text eol=lf» ao .gitattributes e docs/relatorio/build/ ao .gitignore. | docs/relatorio/main.typ, template.typ, cover.typ, fonts/, images/uminho.png, README.md; .gitattributes; .gitignore | typst compile docs/relatorio/main.typ docs/relatorio/build/relatorio.pdf --ignore-system-fonts --font-path docs/relatorio/fonts gera a capa, a página de receção, o Resumo e os índices vazios. Os avisos ficam anotados (p. ex. Calibri inexistente, se o template a listar antes da Carlito). | 0.3 |
| 4 | Escrever zaza.typ, aplicado em main.typ com #show: regras depois de #show: project: - numeração por capítulo («Tabela 4.3», «Figura 6.2») e por letra nos anexos («Tabela G.3»), com os contadores reiniciados em cada título de nível 1 e em cada anexo; - legenda das tabelas por cima e das figuras por baixo; - tabelas com mais de 22 linhas quebráveis, com o cabeçalho repetido; - tabelas em 8,5 pt, com o cabeçalho a negrito; - suplementos explícitos «Capítulo» (nível 1), «secção» e «Anexo»; - função n(rótulo) = ref(rótulo, supplement: none); - código em linha com pontos de quebra depois de _ . /; - função anexo(letra, título, paisagem) que usa a figure(kind: "attachment") do template só como título, com o conteúdo fora dela (para quebrar páginas), quebra de página antes e page(flipped: true) opcional; - subtítulos dos anexos sem número e fora do índice geral; - metadados <ultima-pagina>, página de cada capítulo e <mapa-numeros> (rótulo → número de todas as figuras e tabelas). | docs/relatorio/zaza.typ; documento de teste mínimo no scratchpad | O documento mínimo (2 capítulos, 1 anexo, 3 tabelas, 1 figura e remissões de todos os tipos) compila sem avisos e mostra «Tabela 2.1», «secção 2.1» sem ponto final, «Capítulo 2», «Anexo A» e «Tabela A.1». Confirma também se o estilo das ligações do template se aplica às remissões e se a função de numeração tem contexto na versão fixada. | 1.5 |
| 5 | Conversor de uso único src/utils/relatorio_conversao.py, que se pode correr de novo até ao congelamento. Tem três fases.  Pré-processamento: - tirar a linha de estado; - passar «Fontes/Referências usadas neste capítulo» para um comentário /* */ no fim do capítulo; - converter os títulos numerados em rótulos semânticos; - converter as legendas de tabela e de figura em marcadores (a descrição da figura passa a parágrafo); - converter as remissões em marcadores, só quando o número existe no inventário (Tabela(s), Figura(s), Capítulo(s)/Cap., secção, (X.Y), Anexo).  Pandoc: -f markdown-auto_identifiers -t typst --wrap=preserve --columns=10000.  Pós-processamento: - marcadores → #figure(table…)/#figure(image…) com rótulo, @rótulo e #n(); - tabelas sem legenda tiradas de figure; - #horizontalrule removido (no Anexo D passa a #pagebreak()); - #strong/#emph → *…*/_…_ quando não há risco; - ✓ → ● e ₛ → #sub[s].  Saídas: capitulos/*.typ, anexos/*.typ, siglas.typ, referencias.typ, referencias_verificacao.md e build/mapa_conversao.csv (número antigo → rótulo). | src/utils/relatorio_conversao.py; docs/relatorio/capitulos/*.typ; docs/relatorio/anexos/*.typ; siglas.typ; referencias.typ; referencias_verificacao.md | O relatório de conversão mostra 110 legendas de tabela, 18 figuras e cerca de 380 remissões convertidas, com a lista do que ficou em texto. A contagem de palavras por capítulo, Markdown contra Typst, difere no máximo 2 %, descontados os textos retirados. | 3 |
| 6 | Congelar o Markdown, depois de integradas as correções de texto já feitas (commit e etiqueta só com pedido explícito), e correr a conversão final. Rever à mão: - o relatório de conversão; - as legendas longas; - as larguras das tabelas largas: 4.1, 4.2, 4.4–4.7, 5.1, 5.4, 5.6, 6.10, 7.11, 8.2, 9.1, B.1, F.1 e G.1–G.8; - as descrições das 18 figuras (p. ex. «A @fig-… mostra…»); - o Resumo e o Abstract. A partir daqui só se edita o Typst. | docs/relatorio/capitulos/*.typ; docs/relatorio/anexos/*.typ; docs/relatorio/main.typ | Compila. O mapa número antigo → número compilado é idêntico ao Markdown, o que prova que a numeração se manteve. Ficam 0 remissões em texto por converter, fora da lista aceite. | 3 |
| 7 | Anexos longos: - Anexo G gerado com csv() a partir de anexos/repositorio/G_*.csv: vírgula decimal, 3 casas, números alinhados à direita, páginas em paisagem; - Anexo A em paisagem; - Anexo D com as 3 reproduções sem numeração nova e fora da lista de figuras; - se aprovado, A_dicionario_completo.md, E_lista_testes.md (a regenerar com pytest --collect-only) e os 2 CSV anexados ao PDF com pdf.embed. | docs/relatorio/anexos/G_resultados_completos.typ, A_dicionario_dados.typ, D_diagramas_bpmn.typ, 00_anexos.typ; anexos/repositorio/E_lista_testes.md | 20 valores de G.1–G.8, escolhidos ao acaso, iguais aos do Markdown. Os ficheiros embutidos aparecem no painel de anexos do leitor de PDF. | 1.5 |
| 8 | Script permanente src/utils/relatorio.py, só com a biblioteca padrão e a CLI do Typst. Comandos:  compilar: --root docs/relatorio --ignore-system-fonts --font-path docs/relatorio/fonts. Falha com qualquer aviso que não esteja em avisos_aceites.txt.  verificar: - (a) zero avisos; - (b) zero remissões em texto por converter nos .typ; rótulos nunca citados (aviso); - (c) páginas, com typst query "<ultima-pagina>" e o início de cada capítulo → build/paginas.json, comparado com a compilação anterior; - (d) figuras de figuras/ não usadas e PDF com 10 MB no máximo; - (e) <mapa-numeros> → build/lista_figuras.tsv e build/lista_tabelas.tsv, comparadas com a compilação anterior; - (f) cada citação tem entrada em referencias.typ e cada entrada é citada; - (g) as duas palavras proibidas pelo guia de escrita, uma lista curta de brasileirismos e marcadores por preencher; - (h) carateres sem glifo na Carlito, lendo o cmap em Python puro; - (i) --miniaturas: typst compile --format png --ppi 40, que substitui o folhas.py.  empacotar [--completo]: zip com MANIFESTO.txt (SHA-256, commit e versão do Typst).  comparar-web <zip>.  Testes unitários das funções puras. | src/utils/relatorio.py; tests/unitarios/test_relatorio.py; docs/relatorio/avisos_aceites.txt | Testes unitários e ruff a passar; python -m src.utils.relatorio verificar devolve 0. | 3 |
| 9 | Primeira compilação completa e acerto da paginação: - corrigir os avisos, as tabelas que transbordam e as legendas isoladas no fim da página; - limitar as capturas dos dashboards a cerca de 19 cm de altura; - se o PDF passar de 10 MB, converter as capturas (0,8–1,4 MB cada) para JPEG de qualidade 85 ou reduzi-las para 1 200 px de largura. | docs/relatorio/capitulos/*.typ; docs/relatorio/zaza.typ; docs/relatorio/figuras/fig7_*.png (se for preciso reduzir) | verificar = 0; build/paginas.json registado; inspeção das miniaturas de todas as páginas. | 2.5 |
| 10 | Limpeza e documentação: - apagar montagem/ (montar.py, render.py, folhas.py, estilo.css, capa.html, 00_capa.html, os consolidados, 01_resumos.md, 02_siglas.md, verificacao_visual.md), os cap*.md, os anexos/*.md já convertidos, a lista de bibliografia.md e, depois de aceite, o conversor; - atualizar .gitignore, README (secção «Relatório»), docs/relatorio/README.md (como compilar, regras dos rótulos e da escrita) e o diário. | docs/relatorio/montagem/*; docs/relatorio/cap*.md; docs/relatorio/anexos/*.md; docs/relatorio/bibliografia.md; .gitignore; README.md; docs/relatorio/README.md; docs/diario.md | git grep não encontra render.py, montar.py nem relatorio_consolidado fora dos registos de auditoria; testes e ruff a passar. | 1 |
| 11 | Sincronizar com a web. Correr empacotar --completo. O utilizador cria um projeto web seu, arrasta a pasta extraída, fixa a mesma versão do compilador e partilha o projeto com o grupo só para leitura. O projeto do outro membro não é tocado. Depois disso, só zips incrementais; corre-se comparar-web antes de cada carregamento. | docs/relatorio/build/relatorio_typst_AAAAMMDD_<commit>.zip (ignorado pelo Git) | O número de páginas e a lista de tabelas são iguais na web e localmente. | 0.5 |
| 12 | Opcional: tarefa de CI «relatorio» (CLI do Typst fixada, compilar + verificar). Depois das correções de texto, usar o mapa rótulo → número para atualizar as cerca de 36 remissões numéricas noutros documentos. | .github/workflows/ci.yml; docs/apresentacao/notas.md, perguntas-dificeis.md, roteiro-demo.md; docs/rastreabilidade.md; ADR-0009, 0010, 0016, 0019, 0020 | A CI fica verde com o relatório; git grep não encontra números antigos em docs/apresentacao nem em rastreabilidade.md. | 1 |

**Riscos:**

- Tabelas largas: o G tem 13 colunas; a 4.1 e a 4.2 têm 6 colunas com células de 400–660 carateres; as matrizes têm 7–8 colunas. Mitigação: G e A em páginas em paisagem, letra de 8–8,5 pt, larguras explícitas e código em linha com pontos de quebra depois de _ . /.
- Tabelas longas (I.3 com 31 linhas; A e G com 20–21): as figuras do Typst não quebram por omissão e saem pelo fundo da página sem aviso. Mitigação: as figuras de tabela com mais de 22 linhas ficam quebráveis, com table.header repetido; as legendas isoladas veem-se nas miniaturas.
- Carateres: confirmado pelo cmap que ×, ≥, ≤, −, →, ●, ○, ⁻¹ e ₂ existem nas duas fontes. O ✓ não existe em nenhuma e o ₛ falta na Carlito; seriam substituídos por outra fonte, diferente entre a compilação local e a web. Mitigação: substituí-los; a verificação (h) bloqueia casos novos.
- Fontes: localmente há Calibri e Carlito, na web só Carlito. Compilar sempre com --ignore-system-fonts e a Carlito do repositório. Se o template listar a Calibri, o aviso «unknown font family» vai para avisos_aceites.txt. O código usa a DejaVu Sans Mono, que vem embutida no Typst.
- Versão do Typst diferente entre a máquina local e a web muda a paginação. Mitigação: fixar a mesma versão (hoje 0.15.x) e confirmá-la antes de cada carregamento.
- Imagens: 18 PNG somam 10,7 MB, e as capturas têm 1 545 × 1 600–2 350 px, com texto pequeno. O PDF ficaria com cerca de 11–12 MB. Mitigação: JPEG 85 ou 1 200 px de largura, limite de 10 MB na verificação, e recortes se a legibilidade o exigir.
- Pandoc: escapes, #horizontalrule por definir, tabelas sem legenda metidas em figure (que contam para a numeração), larguras iguais com \|---\|, #strong/#emph verbosos. Mitigação: pós-processamento, relatório de conversão e contagem de palavras por capítulo.
- Remissões falsas: «(2.1)» pode ser uma versão, e «§2.1–2.3» aponta para a auditoria. Mitigação: só converter números que existem, rever o que fica, e contar com o Typst para falhar quando falta um rótulo.
- Comportamentos que não pude confirmar sem compilador: a tradução pt dos suplementos, as remissões sem o ponto final da numeração «1.», a função de numeração com contexto, se o estilo das ligações do template pinta também as remissões (seriam cerca de 380 sublinhadas), csv(row-type) e pdf.embed (exige versão 0.13 ou posterior). Mitigação: validar no documento mínimo do passo 4.
- Se o template meter o conteúdo do anexo dentro da figure attachment, os anexos não quebram páginas. Mitigação: usar a figura só como título.
- O modelo oficial do docente ainda não estava disponível a 10/11 e pode chegar tarde e ser diferente. Mitigação: com template.typ e cover.typ separados dos capítulos, troca-se o modelo sem tocar no conteúdo.
- Tempo: cerca de 17 h entre 11 e 13/12, a par de 184 achados. A montagem antiga não serve de alternativa barata: não corre nesta máquina e o passo Markdown → HTML não está em nenhum script. Mitigação: o conversor pode correr de novo até ao congelamento, e a edição em Markdown só pára no fim de 11/12.
- Duas fontes de verdade, se alguém editar o Markdown ou o projeto web depois do congelamento. Mitigação: apagar o Markdown no mesmo PR, editar só no repositório e correr comparar-web.
- O material «só no repositório» pode ficar inacessível, porque o repositório tem acesso controlado. Mitigação: pdf.embed ou dar acesso ao professor.
- Números que mudam com o GT reescalado (Tabelas 7.x, Figura 7.2, Anexo G) e remissões noutros documentos que ficam desatualizadas. Mitigação: G gerado a partir dos CSV, a Figura 7.2 a partir de ganhos_previsao_atributo.csv, e o mapa rótulo → número para atualizar os diapositivos e a documentação.

**Decisões propostas:**

- Fonte de verdade: Typst com conversão única, que pode correr de novo até ao congelamento (recomendado), ou Markdown convertido em cada montagem. E a data do congelamento: proposta para o fim de 11/12.
- Localização: raiz Typst em docs/relatorio/, com figuras/ no mesmo sítio (recomendado), ou subpasta docs/relatorio/typst/, com --root e caminhos absolutos.
- Numeração: por capítulo, «Tabela 4.3», como hoje e nos diapositivos (recomendado), ou global.
- Rótulos semânticos, como <tab-plano-req-sistema> (recomendado), ou numéricos, como <tab-4-1>.
- Citações: texto + referencias.typ feito à mão (recomendado), ou bibliography() com o estilo apa e um ficheiro .yml.
- Abstract em inglês: seguir o modelo do grupo, que não o tem, ou acrescentar uma página. Também é preciso escolher qual Resumo fica (o do main.typ do grupo ou o de 01_resumos.md); qualquer dos dois tem de ser atualizado (ZAZA, 7 dashboards, MongoDB, micro-lotes).
- Anexo A no PDF em paisagem (cerca de 27 páginas) ou no repositório com um resumo no PDF. E se o A completo, a lista de testes e os CSV vão também anexados ao PDF com pdf.embed (recomendado), ou se se dá ao professor acesso ao repositório.
- Carlito no Git (2,7 MB, licença OFL; o repositório espelha a web e a CI compila igual), que recomendo, ou usar as fontes do sistema.
- Títulos de nível 3 numerados e no índice geral (cerca de 94 entradas a mais, perto de 2 páginas), ou o índice só até ao nível 2.
- Projeto web: o utilizador cria um projeto seu e carrega o zip (recomendado), ou pede ao dono do projeto do grupo que o carregue.
- Substituto do ✓: «●» ou «sim». Aspas: «» (com smartquote) ou “”.
- Reduzir as capturas dos dashboards (JPEG ou 1 200 px) se o PDF passar de 10 MB.
- Tarefa de CI para o relatório: sim ou não.
- Instalar a CLI do Typst e usar o pandoc uma vez, num ambiente descartável: é preciso aprovação antes de instalar, segundo o CLAUDE.md §8.
- Operações Git (etiqueta do Markdown final, ramo, commits, PR): só com pedido explícito.

**Decisão tomada sobre o protocolo da Fase 6 (GT):** os modelos de atributo (A_GT, A_MOMENTUM_GT) padronizam o sinal por termo com o desvio-padrão das origens anteriores a 2019, por isso uma escala constante por termo não muda nenhuma previsão; os números atuais da Fase 6 equivalem aos de uma descarga feita em cada origem. O reescalamento aplica-se às variáveis do produto (P_M1_GT e P_M3_TALOES_GT), onde a fuga pesa; o índice guardado no DW mantém a escala da versão entregue, e um teste de integração prova a invariância da Fase 6.

