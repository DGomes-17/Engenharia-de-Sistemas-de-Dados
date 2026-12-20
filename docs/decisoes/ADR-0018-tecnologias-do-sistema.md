# ADR-0018 — Tecnologias do sistema: dois PostgreSQL, MongoDB para os documentos e micro-lotes com o ETL existente; sem lake de objetos, Spark, Kafka nem orquestrador

**Estado:** Aceite a 2026-11-11 pelo grupo (rascunho retroativo da auditoria de 2026-11-08, revisto com o ADR-0019 e com a decisão D-02) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D3); a D-01a e a D-02 foram aprovadas pelo grupo a 2026-11-08

> **Nota de 2026-11-11:** O rascunho excluía o NoSQL. O ADR-0019 introduziu o MongoDB para os documentos das reviews da Amazon (D-01a, Fase 9), e a D-02 mostrou a velocidade com micro-lotes semanais do ETL existente (ADR-0005, Fase 10). O lake de objetos, o Spark, o Kafka e o orquestrador continuam excluídos.

> **Emenda de 2026-12-14 (revisão de 12/2026):** acrescenta as opções G1–G3, sobre a forma de implementar o ETL, que não tinha alternativas registadas (ver «Opções consideradas»). A comparação foi reconstruída nesta revisão, depois da implementação, e não muda a decisão. O broker MQTT da PL02 não entra aqui como opção nova: com dados históricos, é a opção B do ADR-0005 (*replay*) com um broker.

> **Emenda de 2026-12-15 (revisão de 12/2026, escala):** só o ETL das reviews corre em blocos (de 13 semanas; `src/main_etl.py`, etapa `reviews`). O ETL dos factos internos extrai a janela inteira para a memória (`extract_origem._copiar_para_dataframe` e `loader.copiar`): na carga inicial, o pico foi de 1,4 GB a 08/11/2026, e a 10× seria da ordem de 14 GB (estimativa linear). A resposta sobre o Spark nas perguntas do júri fica corrigida. O caminho de escala, com a carga medida e o primeiro limite de cada componente, está no relatório (§1.4, tabela «Caminho de escala»; `docs/auditoria/2026-12-14-excelencia/e16_escala.py`). A decisão não muda.

> **Emenda de 2026-12-15 (programa de excelência; ADR-0025):** o agendamento do RO7 usa o agendador do sistema operativo (o Agendador de Tarefas do Windows ou o cron), por um comando do projeto (`src/agendamento.py`) que mostra a tarefa e só a regista quando se pede. A rejeição do orquestrador mantém-se: para um lote por semana, seria mais um serviço e outra base de metadados. As cópias de segurança (ADR-0024) correm com as ferramentas que já vêm nas imagens (`pg_dump` e `mongodump`), sem serviço novo.

## Contexto

As propostas iniciais previam MinIO, MongoDB, Redpanda/Kafka, Debezium, Spark e Airflow ou Prefect. O volume real é moderado:
- ≈ 155 MB de CSV do Visuelle, com 3,15 M de linhas de talões;
- ≈ 517 MB comprimidos de reviews e de metadados da Amazon, com 1,28 M de reviews na janela do Visuelle;
- o DW ocupa 2,6 GB (2026-12-10; 2,3 GB a 2026-11-10).

As máquinas do grupo têm 8 a 16 GB de RAM, só CPU, e não há orçamento de cloud.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| A. Componentes mínimos: dois PostgreSQL, Python e Metabase (estado inicial) | cabe num portátil; tudo testado; poucas peças para explicar | um só tipo de sistema de dados (relacional) além do BI; velocidade não demonstrada |
| **B. A + MongoDB para os documentos semiestruturados** — *escolhida* (ADR-0019) | um sistema adequado a documentos com campos variáveis; variedade de sistemas de dados (entregável 5) | mais um serviço, com utilizadores e índices a gerir |
| C. A + streaming/CDC (Redpanda e Debezium) | velocidade real; técnicas das aulas | memória e tempo de configuração; risco perto da entrega; com dados históricos, o fluxo seria sempre uma repetição |
| **D. Velocidade em micro-lotes semanais com o ETL existente** — *escolhida* (D-02, ADR-0005) | reutiliza o ETL testado; tem tempos medidos; sem peças novas | não é tempo real: o lote mínimo é uma semana |
| E. Lake de objetos (MinIO) para a aterragem | camada bronze explícita, ao estilo dos sistemas de *big data* | duplicaria a pasta externa com manifesto e a camada `raw`, que já cumprem esse papel |
| F. Spark e um orquestrador (Airflow, Prefect) | escala e agendamento | desproporcionados para o volume; pesados em 8 GB |
| Não fazer (manter A) | — | a variedade de sistemas e a velocidade ficam só no texto |

**Implementação do ETL (emenda de 2026-12-14; comparação reconstruída):**

| Opção | Prós | Contras |
|---|---|---|
| **G1. Código Python (pandas) com SQL versionado e testes pytest** — *escolhida* (D3) | continuidade com as PL01–PL04 (ETL em Python); cada transformação é testada pelo pytest e pela CI, como o resto do sistema; o mesmo ambiente serve o ETL e a análise | mais código próprio para manter (extratores, carregadores e o registo das execuções em `ctl`) |
| G2. Ferramenta gráfica de ETL (Pentaho Data Integration ou Apache Hop) | fluxos desenhados numa interface, com componentes prontos de leitura e escrita | não foi usada nas PL01 e PL02; traz um ambiente Java; os fluxos correm no motor da ferramenta e testam-se com os mecanismos dela, fora do pytest |
| G3. ELT em SQL com dbt | transformações em SQL, com testes e documentação próprios | só transforma dados já carregados no destino: pressupõe a opção B do ADR-0001 (um só PostgreSQL com ELT), rejeitada, ou outra ferramenta para extrair e carregar |

O que decidiu G1 foi a continuidade com as aulas e poder testar cada transformação como código, com os mesmos testes e a mesma CI. O trade-off é mais código próprio para manter.

## Decisão e trade-off

B + D:
- dois PostgreSQL, a origem simulada e o DW (ADR-0001);
- MongoDB para as reviews (ADR-0019);
- ETL em Python e Metabase, tudo em Docker Compose;
- a velocidade mostrada com micro-lotes semanais, numa base de demonstração (ADR-0005).

Cada tecnologia entra só onde os dados a exigem: o MongoDB porque as reviews são documentos, e os micro-lotes porque mostram a velocidade com o ETL que já está testado. O trade-off foi aceitar uma velocidade emulada, sem tempo real, e uma aterragem sem lake de objetos. Em troca, o sistema cabe num portátil, explica-se peça a peça e reproduz-se num clone limpo.

## Consequências

- **Mais fácil:**
  - reproduzir num portátil (verificado num clone limpo);
  - explicar cada peça;
  - mostrar três tipos de sistemas de dados (relacional operacional, relacional dimensional e documental) e uma camada de BI.
- **Mais difícil:** mostrar tempo real, porque a passagem do tempo é simulada pela data de referência.
- **Dívida aceite:**
  - sem lake de objetos: a aterragem é a pasta externa com manifesto, as cópias datadas do Google Trends e a camada `raw`;
  - sem agendamento automático: as etapas correm pela linha de comandos e ficam registadas em `ctl.execucao`;
  - sem processamento distribuído.

## Validação

- Execução completa da auditoria: pico de 1,4 GB no Python e ≈ 4,6 GB nos contentores, com o Metabase.
- Fase 9: o ETL das reviews em blocos de 13 semanas baixou o pico do processo de 2,7 GB para 0,6 GB; `verificar_fase9` passa 14/14.
- Fase 10: um micro-lote de uma semana demorou ≈ 93 s com as tendências e 182 s com a deteção a 2026-11-10, e cerca de 52 s e 232 s a 2026-12-10 (emenda de 2026-12-19; `docs/fase10_microlotes.md`); testes em `tests/test_fase10_microlotes.py`.

## Como explicar ao professor

Escolhemos o mínimo de tecnologias que resolve o problema com o volume que temos, porque cada peça a mais é uma peça a configurar, testar e explicar. O MongoDB entrou quando apareceram dados que são documentos, as reviews da Amazon, e o DW continua relacional. A velocidade mostra-se com micro-lotes semanais, com o mesmo ETL da carga histórica, em vez de uma plataforma de streaming que só repetiria dados antigos. O Spark e um orquestrador fazem sentido com volumes e agendamentos que este caso não tem; dizemos onde entrariam numa versão de produção.

## Perguntas prováveis do júri

- **P:** Isto é *big data*?
  - **R:** O volume real é moderado. `docs/enquadramento_5v.md` diz, para cada V, o que é real, o que é emulado e como o sistema escalaria.
- **P:** Porque não Spark?
  - **R:** 3 M de linhas cabem na memória de um portátil. Só o ETL das reviews corre em blocos; o dos factos internos passa a janela inteira pela memória, o primeiro limite a 10×, que se contorna com uma carga inicial a uma data antiga seguida de incrementos (já testada). Antes de distribuir vêm a agregação no motor e o armazenamento colunar; o Spark só se justifica quando o conjunto de trabalho não couber num nó. *(Corrigido na emenda de 2026-12-15; antes: «o ETL em blocos limita o pico de memória».)*
- **P:** Porque não Kafka ou CDC, que demos nas aulas?
  - **R:** Os dados são históricos, por isso um fluxo seria sempre uma repetição. Os micro-lotes mostram a mesma ideia, dados novos a entrar e indicadores a mudar, com o ETL testado e com tempos medidos.
- **P:** Porque MongoDB, se o PostgreSQL tem JSONB?
  - **R:** O JSONB também servia e era mais simples. O entregável 5 pede os tipos de sistemas de dados adequados a cada fonte, e uma base documental é o tipo natural para registos com esquema variável. O custo do serviço a mais ficou limitado (ADR-0019).
- **P:** E um orquestrador?
  - **R:** As etapas são encadeadas pela linha de comandos e registadas em `ctl.execucao`. Um agendador é a proposta para produção.
- **P:** Porque não uma ferramenta de ETL (Pentaho, Apache Hop) ou o dbt? *(emenda de 2026-12-14)*
  - **R:** O ETL em Python segue as PL01–PL04 e testa-se com o pytest e a CI, como o resto do sistema. Uma ferramenta gráfica traria um ambiente Java e testes à parte. O dbt só faz a transformação dentro do destino, que é a opção de um só PostgreSQL com ELT, rejeitada no ADR-0001. A comparação foi reconstruída na revisão de 12/2026.

## Gatilhos de revisão

- Um volume 10× maior.
- Um requisito de latência abaixo da semana.
- Uma fonte em fluxo real.
- A passagem a produção, que pede agendamento e monitorização.

## Referências

`docs/decisoes.md` (D3); ADR-0001; ADR-0005; ADR-0019; `docs/enquadramento_5v.md`; `docs/fase10_microlotes.md`; `docker/docker-compose.yml`.
