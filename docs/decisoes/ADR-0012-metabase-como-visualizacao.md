# ADR-0012 — Metabase como camada de visualização (dashboards como código e papel só de leitura)

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D3, I67–I71, I74; o CLAUDE.md §5 pede ADR para ferramentas fora da base das aulas)

> **Nota de 2026-11-10 (Fase 9):** As reviews da Amazon (Fase 9) ficam fora dos dashboards: a experiência mostrou que não melhoram a previsão, e um cartão no dashboard de decisão sugeria um uso que não têm (decisão de 2026-11-09; ADR-0019). O Metabase continua a ler só o DW.

> **Emenda de 2026-12-10 (auditoria final; DOC-08, MB-07):** este ADR não tinha sido revisto depois da D-12 ([ADR-0020](ADR-0020-vista-loja-e-perfis-metabase.md), 2026-11-10), que resolveu os dois pontos de «Mais difícil». Estado atual: 7 dashboards e 47 cartões; o papel `metabase_leitura` lê 15 objetos (os 14 e a `dw.vw_loja_semana`); há um grupo e uma conta de demonstração por perfil. «Validação» mantém os valores da aceitação, com a nota do que mudou; «Como explicar ao professor», as respostas do júri e os gatilhos foram atualizados. A D-05 (pgAdmin desktop para inspeção, ligação no README) fica referida na «Decisão».

> **Emenda de 2026-12-15 (programa de excelência; ADR-0025):** o `metabase_leitura` passa a ler 17 objetos (mais `dw.vw_execucoes_falhadas` e `dw.vw_monitorizacao_modelo`, do script 18), e os dashboards passam a 49 cartões (mais «Aviso: execuções a rever» no 6 e «Monitorização» no 4). O dashboard 1 passa a ordenar pelo alerta, e cada dashboard ganha um bloco «Como usar» (pergunta → ação → limite) com números já publicados (E28, E29). Os 15 objetos e os 47 cartões de «Validação» e das respostas do júri são o estado de 10 e 11/12. As capturas do relatório são de 11/12 e não mostram estas mudanças.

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

Opção A: dashboards reprodutíveis e seguros para perfis de negócio, acima de leveza e de alinhamento literal com a ferramenta das aulas. O pgAdmin continua útil para inspecionar as bases (decisão D-05: ligação do pgAdmin desktop documentada no README).

## Consequências

- **Mais fácil:** reconstruir os 6 dashboards (43 cartões) num computador novo (verificado pela auditoria: 12/12); mostrar avisos de validade fixos.
- **Mais difícil:** demonstrar perfis distintos (só existe o administrador, achado B-05); vista por loja inexistente (achado I-01). Ambos foram resolvidos pela D-12 (ADR-0020).
- **Dívida aceite:**
  - interface em português do Brasil (não existe pt-PT na v0.58);
  - sem `METABASE_ENCRYPTION_KEY` no `.env`, as credenciais da ligação ao DW ficam por cifrar na base de metadados (`metabase_app`). A variável passou a existir a 2026-12-10 (MB-16): fora do ambiente local, deve ser definida antes do 1.º arranque e nunca mudada, ou o Metabase deixa de ler a ligação.

## Validação

`src/utils/verificar_fase7.py` 12/12; `tests/test_fase7_metabase.py` 32 passaram; tempos SQL dos cartões p95 ≤ 251 ms (auditoria). São os valores da aceitação, antes da D-12; depois dela, o `verificar_fase7` tem 13 verificações, incluindo a dos perfis.

**Execução final (2026-12-10):**
- `python -m src.metabase.provisionar`: 459 s, 7 dashboards e 47 cartões, todos com dados, nada arquivado; `verificar_fase7` 13/13;
- `python -m src.metabase.provisionar --demo`: 111 s, 8 cartões com dados;
- chave de cifra (MB-16): com a chave definida, o Metabase arrancou com a cifra ativa (numa instância descartável); com a chave vazia, arranca sem cifra, como antes, e o `verificar_fase7` passa 13/13;
- `tests/test_fase7_metabase.py`: a precisão dos alertas, os produtos sinalizados e a cobertura do dashboard 2 passaram a ser comparados com o cálculo da D-03 (`ml.antecedencia_deteccao`) e com o facto, em vez de números fixos.

## Como explicar ao professor

O pgAdmin serve para administrar a base; para os gestores precisávamos de dashboards. Escolhemos o Metabase porque corre num contentor, liga-se ao PostgreSQL e tem uma API, o que nos permitiu criar os sete dashboards por código, em vez de os desenhar à mão. O Metabase só consegue ler 15 objetos agregados do DW: não vê talões nem identificadores de clientes. Cada perfil de utilizador tem um grupo e uma conta, e só vê os dashboards de que precisa (ADR-0020).

## Perguntas prováveis do júri

- **P:** Porque não pgAdmin, como nas aulas? — **R:** Usamos o pgAdmin para inspecionar as bases; o Metabase serve os utilizadores de negócio, que não escrevem SQL.
- **P:** Se apagarem o Metabase, perdem os dashboards? — **R:** Não: estão em `src/metabase/dashboards.py` e `database/queries/`; o script recria-os.
- **P:** Que dados vê o Metabase? — **R:** Só 15 objetos agregados (incluindo a vista por loja e semana, sem clientes), com um papel só de leitura; o acesso a talões é recusado e isso é testado.

## Gatilhos de revisão

Necessidade de alertas por e-mail; problemas de memória na máquina de demonstração. (Os grupos por perfil e a vista por loja foram feitos na D-12.)

## Referências

`docker/docker-compose.yml`; `src/metabase/`; `src/bootstrap/configurar_metabase.py`; `database/queries/`; `docs/decisoes.md` (D3, I67–I71, I74); `docs/fase7_metabase.md`.
