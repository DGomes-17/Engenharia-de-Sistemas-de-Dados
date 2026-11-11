# Rascunhos de ADR retroativos (auditoria de 2026-11-08)

**Estado a 2026-11-11:** os 18 rascunhos foram aceites e estão em `docs/decisoes/`. Esta pasta fica só com este índice.

Estes 18 ficheiros transformam em ADR, no formato do `CLAUDE.md` §4.3, as decisões estruturais que a auditoria encontrou já tomadas no código e em `docs/decisoes.md` (que regista 88 decisões, mas sem opções alternativas, trade-offs, consequências, «como explicar ao professor» nem perguntas do júri). Todos estão em estado **Proposta**: são rascunhos para o grupo aprovar, corrigir ou rejeitar.

Como usar:

1. Cada membro revê os ADR dos componentes que vai defender na apresentação.
2. Os ADR marcados «a rever pelo grupo» dependem de decisões da secção 9 do relatório da auditoria (`../2026-11-08-auditoria-inicial.md`).
3. Depois de aprovados, mover para `docs/decisoes/ADR-NNNN-titulo.md` (sem o prefixo `R-`), mudar o estado para «Aceite» e acrescentar uma linha ao índice `docs/decisoes/README.md`. O `docs/decisoes.md` atual pode ficar como registo histórico das decisões menores (ou passar para `docs/diario.md`).

| ADR | Decisão | Origem | Estado | Depende de |
|---|---|---|---|---|
| [ADR-0001](../../decisoes/ADR-0001-dois-servidores-postgresql.md) | Dois servidores PostgreSQL (origem simulada e DW) sem ligação direta | D1, D3, I15 | **Aceite** (2026-11-10) | — |
| [ADR-0002](../../decisoes/ADR-0002-modelo-dimensional-e-camadas.md) | Modelo dimensional e camadas raw/stg/dw/ml/ctl num só PostgreSQL | I5, I16, I19, I20, I28 | **Aceite** (2026-11-10) | — |
| [ADR-0003](../../decisoes/ADR-0003-ambito-das-fontes.md) | Âmbito das fontes: estruturadas + reviews da Amazon (semiestruturadas); sem imagens nem meteorologia | D2, D8, D9, D10 | **Aceite** (2026-11-11, revisto) | D-01a e D-01b (feitas) |
| [ADR-0004](../../decisoes/ADR-0004-google-trends-fonte-externa.md) | Google Trends como fonte externa estruturada e descritiva | D2, I40–I48, I54, I61 | **Aceite** (2026-11-10) | — |
| [ADR-0005](../../decisoes/ADR-0005-carga-incremental-simulada.md) | Carga incremental simulada por data de referência em vez de CDC/streaming; micro-lotes para a velocidade | D6, I17, I30, I32, I75 | **Aceite** (2026-11-10) | D-02 (feita) |
| [ADR-0006](../../decisoes/ADR-0006-grao-dos-factos.md) | Grão dos factos, membros especiais e um só facto de previsões com dois níveis | C3, I19–I21, I35, I36, I59 | **Aceite** (2026-11-10) | — |
| [ADR-0007](../../decisoes/ADR-0007-taloes-como-medida-de-procura.md) | Talões de clientes fidelizados como medida da procura; relatório fora dos modelos | C1, D8, I35, I53, I66 | **Aceite** (2026-11-10) | — |
| [ADR-0008](../../decisoes/ADR-0008-par-ativo-e-lancamento.md) | Par ativo e data de lançamento: 1.ª reposição + 7 dias, 12 semanas | C2, I22, I51, I52 | **Aceite** (2026-11-10) | — |
| [ADR-0009](../../decisoes/ADR-0009-regras-anti-fuga.md) | Regras anti-fuga de informação como regra de desenho testada | C1, D7, I54, I61, I62 | **Aceite** (2026-11-10) | — |
| [ADR-0010](../../decisoes/ADR-0010-detecao-precoce-por-produto.md) | Deteção precoce por produto aos 14 dias e alerta pelo percentil 90 do treino | I53, I55, I56, I73 | **Aceite** (2026-11-10) | D-03 (feita) |
| [ADR-0011](../../decisoes/ADR-0011-previsao-e-protocolo-de-avaliacao.md) | Previsão por atributo e protocolo de avaliação (+ sMAPE e RMSE) | I59–I65 | **Aceite** (2026-11-10) | D-09 (feita) |
| [ADR-0012](../../decisoes/ADR-0012-metabase-como-visualizacao.md) | Metabase como camada de visualização | D3, I67–I71, I74 | **Aceite** (2026-11-10) | D-05 |
| [ADR-0013](../../decisoes/ADR-0013-qualidade-e-quarentena.md) | Catálogo Q01–Q10, quarentena e clientes anómalos por lista fechada | I13, I18, I29, I37, I43, I44 | **Aceite** (2026-11-10) | — |
| [ADR-0014](../../decisoes/ADR-0014-dados-e-binarios-fora-do-git.md) | Dados e binários do relatório fora do Git: manifestos SHA-256, *release* e *hook* | D5, I11, I41 | **Aceite** (2026-11-11, revisto) | D-06 e D-08 (feitas) |
| [ADR-0015](../../decisoes/ADR-0015-ambiente-de-execucao.md) | Python 3.14 com lock de versões, um só .env, portas fora das dos laboratórios, sem nomes de contentor fixos | I1–I4, I67 | **Aceite** (2026-11-10, revisto) | D-07 (feita) |
| [ADR-0016](../../decisoes/ADR-0016-estrategia-de-testes.md) | Pirâmide de testes: unitários, CI e hook, sobre os testes de aceitação por fase | D4, I38 | **Aceite** (2026-11-10) | D-08 (feita) |
| [ADR-0017](../../decisoes/ADR-0017-empresa-idealizada-zaza.md) | Empresa idealizada: a ZAZA, com os dados da Nuna Lie; identificadores técnicos mantidos | decisão do grupo | **Aceite** (2026-11-11) | D-04 (feita) |
| [ADR-0018](../../decisoes/ADR-0018-tecnologias-do-sistema.md) | Tecnologias: dois PostgreSQL, MongoDB e micro-lotes; sem lake, Spark, Kafka nem orquestrador | D3 | **Aceite** (2026-11-11, revisto) | D-01a e D-02 (feitas) |

Decisões menores de implementação (por exemplo I6–I14, I24–I27, I33, I34, I39) não precisam de ADR: devem ficar como linhas em `docs/diario.md`, conforme o `CLAUDE.md` §4.3.
