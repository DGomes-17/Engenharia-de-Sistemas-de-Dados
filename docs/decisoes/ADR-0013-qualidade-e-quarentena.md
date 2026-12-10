# ADR-0013 — Qualidade de dados: catálogo Q01–Q10, quarentena com identidade estável e clientes anómalos por lista fechada

**Estado:** Aceite a 2026-11-10 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I13, I18, I29, I37, I43, I44)

> **Nota de 2026-11-10 (Fase 9):** O catálogo passou a Q01–Q13 com a Fase 9 (ADR-0019), com a mesma quarentena: Q11, review repetida no ficheiro (sinalizar); Q12, review sem metadados do produto (rejeitar); Q13, nota fora de {1, 2, 3, 4, 5} (rejeitar).

> **Emenda de 2026-12-10 (auditoria final; ETL-12):** a Q13 rejeita as notas fora do conjunto {1, 2, 3, 4, 5} (`12_reviews.sql`, `transform_reviews.py`), e não fora do intervalo [1, 5]: uma nota 3,5 seria rejeitada. O texto da Q01 no catálogo citava um indicador inexistente (`valor_negativo`); `database/dw/16_robustez_e_correcoes.sql` corrige-o para `unidades_negativas`.

## Contexto

Os ficheiros têm problemas reais: 3 386 unidades negativas no relatório, 1 desconto em falta, 1 duplicado exato nos talões, 1 chave de reposição duplicada, 3 clientes com dezenas de milhares de linhas em poucos dias, 222 produtos sem atributos, séries do Google Trends a −1 ou esparsas. A origem tem de aceitar os dados como vêm; o DW não pode perder nem esconder problemas.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Catálogo de regras com ação (rejeitar / sinalizar / corrigir), quarentena em `jsonb` única por (regra, fonte, chave) e histórico de deteções por execução** — *escolhida* | rastreável; não repete problemas a cada carga; dashboard de qualidade | regras escritas à mão para os problemas conhecidos |
| B. Biblioteca de contratos declarativos (Great Expectations, pandera) | padrão da indústria; relatórios automáticos | dependência nova; curva de aprendizagem |
| C. Limpar silenciosamente | simples | perde-se a evidência e a explicação |
| Não fazer | — | resultados contaminados (os 3 clientes anómalos têm 55 909 linhas) |

## Decisão e trade-off

Opção A: transparência e linhagem acima de generalidade. Para os clientes anómalos escolheu-se uma lista fechada de 3 identificadores, porque um limiar dependeria de dados futuros.

## Consequências

- **Mais fácil:** reconciliar todas as diferenças entre origem e DW (a auditoria reproduziu as contagens por regra).
- **Mais difícil:** detetar automaticamente um problema novo (ex.: um 4.º cliente anómalo, achado G-01).
- **Dívida aceite:** `por_resolver` da vista de quarentena sem uso; regras sem contrato declarativo de esquema.

## Validação

Testes das Fases 3–4; dashboard 6; profiling da auditoria (sem anomalias por tratar além das regras).

## Como explicar ao professor

Não apagamos nem corrigimos dados em silêncio. Cada problema conhecido tem uma regra com um código, uma ação e um registo na quarentena, com a linha original em JSON. Assim, qualquer diferença entre a origem e o DW explica-se por uma regra. Por exemplo, três clientes compraram dezenas de milhares de artigos em poucos dias; são sinalizados e excluídos das análises, mas continuam no DW.

## Perguntas prováveis do júri

- **P:** O que acontece a uma unidade negativa? — **R:** Fica na origem e no facto, com uma marca; a medida «válida» trunca-a a zero e a regra Q01 regista-a.
- **P:** Porque uma lista fechada de clientes anómalos? — **R:** Para não usar um limiar calculado com dados futuros; para produção, propomos um limiar calculado só com o passado.
- **P:** Correr a carga duas vezes duplica a quarentena? — **R:** Não; cada problema é único e só ganha uma nova deteção no histórico.

## Gatilhos de revisão

Cargas com dados novos; adoção de contratos declarativos.

## Referências

`database/dw/02_ctl.sql`; `database/dw/06_factos_internos.sql:40-90`; `src/utils/quarentena.py`; `src/etl/transforms/validacoes.py`; `docs/decisoes.md` (I18, I29, I37); `docs/relatorio/anexos/C_regras_qualidade.md`.
