# Registo de decisões de arquitetura (ADR)

Um ficheiro por decisão estrutural, no formato do `CLAUDE.md` §4.3: estado, data e decisores; contexto; opções (pelo menos duas e «não fazer»); decisão e trade-off; consequências; validação; como explicar ao professor; perguntas prováveis do júri; gatilhos de revisão. As decisões menores de implementação ficam numa linha em `docs/diario.md`.

Estados: **Proposta** · **Aceite** · **Substituída**.

## Aceites

| ADR | Decisão | Data | Decisor | Relação |
|---|---|---|---|---|
| [ADR-0019](ADR-0019-reviews-amazon-mongodb.md) | Reviews da Amazon (fonte semiestruturada) guardadas em MongoDB | 2026-11-09 | Diogo Borges | P-01 e D-01a (`docs/ideias.md`); revê, nesta parte, ADR-R-0003 e ADR-R-0018 |

## Rascunhos retroativos por aprovar

Os ADR-0001 a ADR-0018 estão reservados para as decisões já tomadas durante a implementação, que a auditoria de 2026-11-08 redigiu como rascunhos em [`docs/auditoria/adr-rascunhos/`](../auditoria/adr-rascunhos/README.md), todos no estado **Proposta**. Quando um for aprovado, passa para esta pasta como `ADR-NNNN-titulo.md` (sem o prefixo `R-`), com o estado «Aceite» e uma linha na tabela acima.

| Rascunho | Decisão | Depende de |
|---|---|---|
| ADR-R-0001 | Dois servidores PostgreSQL (origem simulada e DW) sem ligação direta | — |
| ADR-R-0002 | Modelo dimensional e camadas raw/stg/dw/ml/ctl num só PostgreSQL | — |
| ADR-R-0003 | Só fontes estruturadas; exclusão de imagens, meteorologia, reviews e stfore | rever à luz do ADR-0019 |
| ADR-R-0004 | Google Trends como fonte externa estruturada e descritiva | — |
| ADR-R-0005 | Carga incremental simulada por data de referência em vez de CDC/streaming | D-02 |
| ADR-R-0006 | Grão dos factos, membros especiais e um só facto de previsões com dois níveis | — |
| ADR-R-0007 | Talões de clientes fidelizados como medida da procura; relatório fora dos modelos | — |
| ADR-R-0008 | Par ativo e data de lançamento: 1.ª reposição + 7 dias, 12 semanas | — |
| ADR-R-0009 | Regras anti-fuga de informação como regra de desenho testada | — |
| ADR-R-0010 | Deteção precoce por produto aos 14 dias e alerta pelo percentil 90 do treino | D-03 |
| ADR-R-0011 | Previsão por atributo e protocolo de avaliação | D-09 |
| ADR-R-0012 | Metabase como camada de visualização | D-05 |
| ADR-R-0013 | Catálogo Q01–Q10, quarentena e clientes anómalos por lista fechada | — |
| ADR-R-0014 | Dados fora do Git com manifesto SHA-256; binários do relatório no Git | D-06 |
| ADR-R-0015 | Python 3.14, dependências em intervalos, um só .env, portas e nomes fixos | D-07 |
| ADR-R-0016 | Testes de aceitação por fase contra as bases reais | D-08 |
| ADR-R-0017 | Empresa idealizada: da Nuna Lie para a ZAZA | D-04 |
| ADR-R-0018 | Tecnologias excluídas: NoSQL, lake, Spark, Kafka, orquestrador | rever à luz do ADR-0019; D-02 |

O registo histórico `docs/decisoes.md` (decisões D, C e I da implementação) mantém-se como fonte dos rascunhos.
