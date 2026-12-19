# ADR-0020 — Vista agregada loja × semana e acesso por perfil no Metabase (coleções por dashboard)

**Estado:** Aceite a 2026-11-10 pelo grupo (decisão D-12 da auditoria, aprovada pelo grupo a 2026-11-08; implementação aprovada no plano de 2026-11-10) · **Decisores:** o grupo

> **Emenda de 2026-12-11 (verificação final; D11-04, D11-08):** as remissões para o relatório seguem a numeração do PDF final: os perfis estão na Tabela 4.5 e a matriz de acesso perfil × RSD na Tabela 4.12 (onde este ADR dizia «Tabela 4.10»), o estado dos requisitos na Tabela 4.15 e a ligação RSD–testes na Tabela 4.16. A dívida da figura do dashboard 7 foi paga (Figura 7.13 do PDF de 15/12/2026, ficheiro `fig7_9_dashboard7_loja.jpg`, 11/12/2026). Os «28 requisitos implementados em 33» eram o estado de 10/11; desde 11/12 são 30 implementados em 35 (Tabela 4.15).

> **Emenda de 2026-12-10 (auditoria final; LING-06):** «clientes anonimizados» passa a «identificador pseudonimizado», como no cap. 2 e no Anexo A do relatório.

> **Emenda de 2026-12-15 (programa de excelência; ADR-0025):** o script 18 redefine `dw.vw_loja_semana` com a coluna `produtos_vendidos_em_alerta` no fim, com as colunas antigas na mesma ordem (o 15 já está aplicado, por isso a mudança vai num script novo, ETL-09). Alimenta a coluna «% dos produtos vendidos em alerta» do dashboard 7. Com os dois cartões novos do ADR-0025, as consultas da especificação passam de 47 a 49.

> **Nota de 2026-12-15 (P-20, E27; causa medida):** medido a quente com `EXPLAIN (ANALYZE, BUFFERS)`, a consulta `l_tabela` («Loja × semana») executa em 5 900 ms. O nó com o maior tempo exclusivo é «Incremental Sort», com 1 300 ms (22,4 % do tempo de execução). Na `dw.vw_loja_semana`, as CTE `reposicoes` e `taloes` ficam materializadas: o plano mostra `CTE Scan` em `reposicoes` e `taloes`. Os «5 a 7 s» deste ADR vêm de uma medição pontual de 10/11/2026. Na medição da P-20 (um portátil, uma data e uma execução; tempos de ordem de grandeza), os 4 cartões da vista responderam pela API em 3,8 a 5,1 s (mediana de 5 execuções a quente; os 5 900 ms acima incluem o custo da instrumentação do `EXPLAIN`), e nenhum dos 47 cartões registados passou de 10 s (H1 confirmada), por isso o gatilho «consultas acima de 10 s» não disparou e a vista continua simples. Evidência: `docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md` e `docs/auditoria/desempenho-2026-12-15/` (planos em `planos/`); relatório, Anexo H (H.6).

## Contexto

A auditoria encontrou duas lacunas na visualização:
- não havia nada ao nível da loja para o perfil de planeamento e reposição (achado I-01);
- o RO8, conta própria para cada utilizador de negócio com acesso só aos seus dashboards, estava parcial. Só existia o administrador, e todos os grupos liam todas as coleções (B-05).

Os dados têm restrições:
- as lojas só têm código;
- os talões identificam clientes por um identificador pseudonimizado, que não deve chegar aos dashboards;
- o relatório de vendas nunca se junta com os talões (I35).

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Vista agregada `dw.vw_loja_semana` (talões, reposições e produtos em alerta, sem clientes) e um dashboard novo; uma coleção por dashboard, com um grupo e uma conta de demonstração por perfil, e cada grupo só a ler as coleções da matriz perfil × requisito** — *escolhida* | cumpre o RO8 e o RSD7 com a edição gratuita; o acesso sai de uma regra do cap. 4 (Tabela 4.10) e testa-se entrando com cada conta | as consultas à vista demoram 5 a 7 s; as contas são de demonstração; mudar dashboards e cartões de coleção exige uma migração no provisionamento |
| B. Só documentar a limitação no cap. 4 | sem trabalho | o RO8 fica parcial e o planeamento não tem informação por loja |
| C. Filtragem por linha (*data sandboxing*), por exemplo cada loja a ver só os seus dados | acesso fino por loja | só existe nas edições pagas do Metabase; sem atributos de loja, não há a quem atribuir lojas |
| D. Uma tabela `ml` ou uma vista materializada, regenerada pela análise | consultas rápidas | mais uma etapa a manter em sincronia com o ETL e a deteção; desnecessária a 5–7 s |
| Não fazer | — | o RO8 fica parcial |

## Decisão e trade-off

Opção A: cumprir o requisito com a edição gratuita e com uma regra explicável, que é a matriz do cap. 4. Fica de fora o acesso fino por loja, que exigiria a edição paga e dados que não existem.

- **A vista é simples, não materializada.** A regra do plano era materializá-la acima de ~10 s por consulta, e as medições deram 5,4 a 7,4 s.
- **«Produtos em alerta ativos na loja»:** os produtos com alerta do M2 que a loja vendeu ou repôs na semana, contados entre a origem do alerta (dia 14) e o fim do alvo (dia 83). A origem é conhecida nessa segunda-feira, por isso não há fuga de informação.

## Consequências

- **Mais fácil:**
  - o planeamento vê, por loja e semana, as vendas dos talões, as reposições e os produtos em alerta;
  - cada perfil entra com a sua conta e vê só os seus dashboards;
  - o RO8 passa a implementado, e o cap. 4 fica com 28 requisitos implementados em 33.
- **Mais difícil:**
  - o provisionamento tem mais passos (coleções, grupos e utilizadores) e demora ≈ 7 min;
  - o grupo «All Users» deixa de ler as coleções. Como as permissões do Metabase se somam, um utilizador sem perfil não vê nada.
- **Dívida aceite:**
  - as contas são de demonstração (`<perfil>@zaza.local`), com uma palavra-passe comum de desenvolvimento (`METABASE_DEMO_PASSWORD`);
  - as consultas à vista demoram 5 a 7 s;
  - o dashboard 7 ainda não tinha figura no cap. 7 (paga a 11/12/2026: ver a emenda).

## Validação

- **Vista (`tests/test_fase7_metabase.py::test_vista_loja_semana_reconcilia_com_os_factos`):**
  - uma linha por loja e semana (13 732 linhas, 113 lojas, de 2016-11-28 a 2020-02-17);
  - as somas iguais às dos factos, com as mesmas exclusões das vistas de talões;
  - nenhuma coluna de cliente nem chave interna;
  - os produtos em alerta nunca passam dos produtos com atividade.
- **Perfis (`test_cada_perfil_ve_so_os_seus_dashboards`):** cada uma das 7 contas entra, vê exatamente os dashboards da sua linha da Tabela 4.10 e corre um cartão deles. Um dashboard de fora do perfil dá HTTP 403.
- **Fase 7:** `verificar_fase7` 13/13, e a especificação tem 47 consultas, todas com dados.
- **Um problema encontrado na implementação:** os grafos de permissões do Metabase só devolvem os grupos que já têm permissões, por isso os grupos novos ficavam sem leitura. Os grafos passaram a construir-se a partir das listas completas de grupos, coleções e bases.

## Como explicar ao professor

O responsável de reposição precisa de ver cada loja: o que vendeu, o que lhe foi reposto e que produtos em alerta tem em loja. Fizemos uma vista agregada por loja e semana, sem nenhum dado de cliente, e um dashboard para esse perfil. Para o acesso, usámos a matriz perfil × requisito do capítulo 4. Cada dashboard fica numa coleção do Metabase, cada perfil tem um grupo e uma conta, e cada grupo só lê as coleções que a matriz lhe dá. Testamos isto entrando com cada conta: cada uma vê os seus dashboards e é recusada nos outros.

## Perguntas prováveis do júri

- **P:** Porque não filtram os dados por loja, para cada gerente ver só a sua? — **R:** Isso exige a filtragem por linha do Metabase, que só existe nas edições pagas. Também não temos dados que digam quem gere que loja: as lojas só têm código.
- **P:** O dashboard por loja expõe dados de clientes? — **R:** Não. A vista agrega por loja e semana e não tem nenhuma coluna de cliente, e um teste confirma-o. O papel do Metabase continua sem acesso aos factos ao nível do talão.
- **P:** Como contam os «produtos em alerta» de uma loja? — **R:** São os produtos com alerta do M2 que a loja vendeu ou repôs nessa semana, só nas semanas a que o alerta se refere (do dia 14 ao dia 83). O alerta é conhecido nessa segunda-feira.
- **P:** E se um utilizador estiver em dois grupos? — **R:** As permissões do Metabase somam-se, por isso vê a união. É também por isso que o grupo de todos os utilizadores não lê nenhuma coleção.

## Gatilhos de revisão

- Atributos de loja (localização, tipo), que permitiriam análise por região.
- Uma licença do Metabase com filtragem por linha.
- Consultas acima de 10 s, que levariam a materializar a vista.
- Contas reais, com autenticação da organização.

## Referências

`database/dw/15_vista_loja_semana.sql`; `database/queries/07_lojas.sql`; `src/metabase/dashboards.py` (`PERFIS`, dashboard 7); `src/metabase/provisionar.py` (`utilizadores_demo`, `seguranca`); `tests/test_fase7_metabase.py`; `src/utils/verificar_fase7.py`; `docs/relatorio/capitulos/cap4.typ` (Tabelas 4.3, 4.4, 4.10, 4.12); achados I-01 e B-05 da auditoria; ADR-0012.
