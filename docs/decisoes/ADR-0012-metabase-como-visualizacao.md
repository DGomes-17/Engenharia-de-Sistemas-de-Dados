# ADR-0012 — Metabase como camada de visualização (dashboards como código e papel só de leitura)

**Estado:** Aceite a 2026-11-10 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D3, I67–I71, I74; o CLAUDE.md §5 pede ADR para ferramentas fora da base das aulas)

> **Nota de 2026-11-10 (Fase 9):** As reviews da Amazon (Fase 9) ficam fora dos dashboards: a experiência mostrou que não melhoram a previsão, e um cartão no dashboard de decisão sugeria um uso que não têm (decisão de 2026-11-09; ADR-0019). O Metabase continua a ler só o DW.

## Contexto

O entregável 7 pede um sistema de visualização e análise para os perfis de utilização. A base recomendada nas aulas é Docker + PostgreSQL + pgAdmin 4; o pgAdmin é uma ferramenta de administração, não de dashboards.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Metabase v0.58.38 em contentor, ligado ao DW com um papel só de leitura (14 objetos), dashboards provisionados por código pela API** — *escolhida* | dashboards para utilizadores de negócio; reprodutível num ambiente novo; menor privilégio testado | mais um serviço Java (≈ 1,2 GB); arranque ≈ 2 min; interface só em pt_BR; sem grupos por perfil configurados |
| B. Streamlit | totalmente em Python; flexível | é código de aplicação a manter; autenticação e permissões por fazer |
| C. Superset / Power BI | ricos em funcionalidades | Superset pesado; Power BI fora do Docker e com licença |
| D. pgAdmin 4 (ferramenta das aulas) | conhecido do docente | não faz dashboards |
| Não fazer (consultas SQL soltas) | — | não cumpre o entregável 7 |

## Decisão e trade-off

Opção A: dashboards reprodutíveis e seguros para perfis de negócio, acima de leveza e de alinhamento literal com a ferramenta das aulas. O pgAdmin continua útil para inspecionar as bases (ligação documentada no relatório da auditoria).

## Consequências

- **Mais fácil:** reconstruir os 6 dashboards (43 cartões) num computador novo (verificado pela auditoria: 12/12); mostrar avisos de validade fixos.
- **Mais difícil:** demonstrar perfis distintos (só existe o administrador, achado B-05); vista por loja inexistente (achado I-01).
- **Dívida aceite:** interface em português do Brasil (não existe pt-PT na v0.58).

## Validação

`src/utils/verificar_fase7.py` 12/12; `tests/test_fase7_metabase.py` 32 passaram; tempos SQL dos cartões p95 ≤ 251 ms (auditoria).

## Como explicar ao professor

O pgAdmin serve para administrar a base; para os gestores precisávamos de dashboards. Escolhemos o Metabase porque corre num contentor, liga-se ao PostgreSQL e tem uma API, o que nos permitiu criar os seis dashboards por código, em vez de os desenhar à mão. O Metabase só consegue ler 14 objetos agregados do DW: não vê talões nem identificadores de clientes.

## Perguntas prováveis do júri

- **P:** Porque não pgAdmin, como nas aulas? — **R:** Usamos o pgAdmin para inspecionar as bases; o Metabase serve os utilizadores de negócio, que não escrevem SQL.
- **P:** Se apagarem o Metabase, perdem os dashboards? — **R:** Não: estão em `src/metabase/dashboards.py` e `database/queries/`; o script recria-os.
- **P:** Que dados vê o Metabase? — **R:** Só 14 objetos agregados, com um papel só de leitura; o acesso a talões é recusado e isso é testado.

## Gatilhos de revisão

Necessidade de grupos por perfil, alertas por e-mail ou vista por loja; problemas de memória na máquina de demonstração.

## Referências

`docker/docker-compose.yml`; `src/metabase/`; `src/bootstrap/configurar_metabase.py`; `database/queries/`; `docs/decisoes.md` (D3, I67–I71, I74); `docs/fase7_metabase.md`.
