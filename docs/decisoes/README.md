# Registo de decisões de arquitetura (ADR)

Um ficheiro por decisão estrutural, no formato do `CLAUDE.md` §4.3: estado, data e decisores; contexto; opções (pelo menos duas e «não fazer»); decisão e trade-off; consequências; validação; como explicar ao professor; perguntas prováveis do júri; gatilhos de revisão. As decisões menores de implementação ficam numa linha em `docs/diario.md`.

Estados: **Proposta** · **Aceite** · **Substituída**.

## Aceites

| ADR | Decisão | Data | Decisor | Relação |
|---|---|---|---|---|
| [ADR-0001](ADR-0001-dois-servidores-postgresql.md) | Dois servidores PostgreSQL (origem simulada e DW) sem ligação direta | 2026-11-10 | grupo | retroativo (D1, D3, I15) |
| [ADR-0002](ADR-0002-modelo-dimensional-e-camadas.md) | Modelo dimensional e camadas raw/stg/dw/ml/ctl num só PostgreSQL | 2026-11-10 | grupo | retroativo (I5, I16, I19, I20, I26, I28); nota da Fase 9; notas de 2026-12-14 (medalhão e SCD) |
| [ADR-0003](ADR-0003-ambito-das-fontes.md) | Âmbito das fontes: dados internos e Google Trends (estruturados) e reviews da Amazon (semiestruturadas); sem imagens nem meteorologia | 2026-11-11 | grupo | retroativo (D2, D8, D9, D10); revisto com a D-01a (ADR-0019) e a D-01b (fechada: «não fazer»); emenda de 2026-12-10 (auditoria final) |
| [ADR-0004](ADR-0004-google-trends-fonte-externa.md) | Google Trends como fonte externa estruturada e descritiva | 2026-11-10 | grupo | retroativo (D2, I40–I48, I54, I61) |
| [ADR-0005](ADR-0005-carga-incremental-simulada.md) | Carga incremental simulada por data de referência e watermark, com micro-lotes semanais para a velocidade | 2026-11-10 | grupo | retroativo (D6, I17, I30, I32, I75); completado com a D-02 (Fase 10); emenda de 2026-12-10 (auditoria final) |
| [ADR-0006](ADR-0006-grao-dos-factos.md) | Grão dos factos, membros especiais e um só facto de previsões com dois níveis | 2026-11-10 | grupo | retroativo (C3, I19–I21, I35, I36, I59); nota da Fase 9; emenda de 2026-12-10 (auditoria final); emenda de 2026-12-14 (tipo de cada facto e desvios controlados) |
| [ADR-0007](ADR-0007-taloes-como-medida-de-procura.md) | Talões de clientes fidelizados como medida da procura; relatório fora dos modelos | 2026-11-10 | grupo | retroativo (C1, D8, I21, I35, I53, I66) |
| [ADR-0008](ADR-0008-par-ativo-e-lancamento.md) | Par ativo e data de lançamento: 1.ª reposição + 7 dias, 12 semanas | 2026-11-10 | grupo | retroativo (C2, I22, I51, I52) |
| [ADR-0009](ADR-0009-regras-anti-fuga.md) | Regras anti-fuga de informação como regra de desenho testada | 2026-11-10 | grupo | retroativo (C1, D7, I21, I23, I54, I61, I62); emenda de 2026-12-10 (auditoria final); emenda de 2026-12-15 (definição de fuga) |
| [ADR-0010](ADR-0010-detecao-precoce-por-produto.md) | Deteção precoce por produto aos 14 dias e alerta pelo percentil 90 das previsões fora da dobra do treino | 2026-11-10 | grupo | retroativo (I53, I55, I56, I73); completado com a D-03 (antecedência e persistência dos alertas); emenda de 2026-12-10 (H-02, RM9, P-06 e ML-04); emendas de 2026-12-15 (decisões de modelação e fonte da H-02) |
| [ADR-0011](ADR-0011-previsao-e-protocolo-de-avaliacao.md) | Previsão por atributo e protocolo de avaliação (origem móvel, comparação emparelhada, bootstrap; MAE, MASE, WAPE, sMAPE e RMSE) | 2026-11-10 | grupo | retroativo (I59–I65); completado com a D-09; emenda de 2026-12-10 (auditoria final); emendas de 2026-12-15 (decisões de modelação e fontes do protocolo) |
| [ADR-0012](ADR-0012-metabase-como-visualizacao.md) | Metabase como camada de visualização | 2026-11-10 | grupo | retroativo (D3, I67–I71, I74); D-05; nota da Fase 9; emenda de 2026-12-10 (estado depois da D-12) |
| [ADR-0013](ADR-0013-qualidade-e-quarentena.md) | Catálogo de regras de qualidade, quarentena e clientes anómalos por lista fechada | 2026-11-10 | grupo | retroativo (I13, I18, I29, I37, I43, I44); nota da Fase 9 (Q11–Q13); emenda de 2026-12-10 (auditoria final) |
| [ADR-0014](ADR-0014-dados-e-binarios-fora-do-git.md) | Dados e binários do relatório fora do Git: manifestos SHA-256, *release* e *hook* de pré-commit | 2026-11-11 | grupo | retroativo (D5, I11, I41); revisto com a D-06 (opção D) e a D-08; emenda de 2026-12-10 (auditoria final) |
| [ADR-0015](ADR-0015-ambiente-de-execucao.md) | Ambiente: Python 3.14 com lock de versões, um só .env, portas fora das dos laboratórios, sem nomes de contentor fixos | 2026-11-10 | grupo | retroativo (I1–I4, I67); revisto com a D-07 (opção B) |
| [ADR-0016](ADR-0016-estrategia-de-testes.md) | Estratégia de testes: pirâmide com testes unitários, CI e hook de pré-commit, sobre os testes de aceitação por fase | 2026-11-10 | grupo | retroativo (D4, I38); completado com a D-08 (opção B); emenda de 2026-12-10 (auditoria final) |
| [ADR-0017](ADR-0017-empresa-idealizada-zaza.md) | Empresa idealizada: a ZAZA, com os dados da Nuna Lie (Visuelle 2.0); identificadores técnicos `visuelle_*` mantidos | 2026-11-11 | grupo | retroativo (decisão do grupo); completado com a D-04 (opção A) |
| [ADR-0018](ADR-0018-tecnologias-do-sistema.md) | Tecnologias: dois PostgreSQL, MongoDB para os documentos e micro-lotes com o ETL existente; sem lake de objetos, Spark, Kafka nem orquestrador | 2026-11-11 | grupo | retroativo (D3); revisto com o ADR-0019 e a D-02; emenda de 2026-12-14 (ferramenta de implementação do ETL); emenda de 2026-12-15 (escala) |
| [ADR-0019](ADR-0019-reviews-amazon-mongodb.md) | Reviews da Amazon (fonte semiestruturada) guardadas em MongoDB | 2026-11-09 | grupo | P-01 e D-01a (`docs/ideias.md`); revê, nesta parte, o ADR-0003 e o ADR-0018; emenda de 2026-12-10 (auditoria final); emenda de 2026-12-15 (perfil dos metadados da Amazon) |
| [ADR-0020](ADR-0020-vista-loja-e-perfis-metabase.md) | Vista agregada loja × semana e acesso por perfil no Metabase (coleções por dashboard) | 2026-11-10 | grupo | D-12 (`docs/ideias.md`); completa o RO8 e acrescenta o RSD7; emenda de 2026-12-10 (auditoria final) |
| [ADR-0021](ADR-0021-escala-do-google-trends.md) | Escala do Google Trends sem informação futura: variáveis do produto reescaladas ao máximo das semanas já terminadas | 2026-12-10 | grupo | auditoria final (ML-02) e P-04 (`docs/ideias.md`); completa o ADR-0004 e o ADR-0009 |
| [ADR-0022](ADR-0022-relatorio-em-typst.md) | Relatório em Typst com o modelo do docente: fonte no repositório, modelo intacto, regras em `zaza.typ`, conversão única do Markdown | 2026-12-10 | grupo | auditoria final (Bloco 4); substitui a montagem provisória de `docs/relatorio/montagem/` |
| [ADR-0023](ADR-0023-indicadores-de-tendencia.md) | Indicadores de tendência: crescimento homólogo em log e alerta por *z*-score robusto (mediana e 1,4826 × MAD das 52 semanas anteriores, \|z\| ≥ 3) | 2026-12-15 | grupo | retroativo (I50, I58, I72); alternativas reconstruídas no programa de excelência, nenhuma testada; completa o ADR-0008 e o ADR-0009 |

## Rascunhos retroativos (todos aceites)

Os ADR-0001 a ADR-0018 estão reservados para as decisões já tomadas durante a implementação. A auditoria de 2026-11-08 redigiu-as como rascunhos em [`docs/auditoria/adr-rascunhos/`](../auditoria/adr-rascunhos/README.md).
- A 2026-11-10 foram aceites os 9 que não dependiam de decisões em curso (tabela acima). Os ficheiros foram movidos para esta pasta, e o texto original só mudou no estado e nas notas datadas da Fase 9.
- No mesmo dia foram aceites:
  - o ADR-0010, completado com os resultados da D-03;
  - o ADR-0005, completado com a D-02;
  - o ADR-0015, revisto com a D-07;
  - o ADR-0011, completado com a D-09;
  - o ADR-0016, completado com a D-08.
- A 2026-11-11 foram aceites, revistos:
  - o ADR-0003, com as reviews da Amazon (D-01a) e as imagens fechadas como «não fazer» (D-01b);
  - o ADR-0014, com os binários na *release* (D-06) e o *hook* de pré-commit (D-08);
  - o ADR-0018, com o MongoDB (ADR-0019) e os micro-lotes (D-02).
- No mesmo dia foi aceite o ADR-0017 (ZAZA), com a D-04 aplicada à interface.
- Já não há rascunhos por aprovar: os ADR-0001 a ADR-0021 estão todos aceites.
- A 2026-12-10, a auditoria final acrescentou o ADR-0021 e o ADR-0022 (relatório em Typst, registado a 2026-12-11) e corrigiu vários ADR aceites: a correção vai no próprio texto e fica descrita numa «Emenda de 2026-12-10» no topo de cada um.
- A 2026-12-15, o programa de excelência acrescentou o ADR-0023, também retroativo: regista a decisão I50 (indicadores de tendência e alerta por *z*-score robusto), com as alternativas reconstruídas depois e nenhuma testada.

O registo histórico `docs/decisoes.md` (decisões D, C e I da implementação) mantém-se como fonte dos rascunhos.
