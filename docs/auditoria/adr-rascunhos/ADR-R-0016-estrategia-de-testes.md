# ADR-R-0016 — Estratégia de testes: testes de aceitação por fase contra as bases reais

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08; **a completar com a decisão D-08** da secção 9) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA (a confirmar; registada em `docs/decisoes.md` como D4, I38)

## Contexto

O plano de implementação definiu fases com critérios de aceitação. O CLAUDE.md §4.2 pede também testes unitários com fixtures pequenas e um hook antes de cada commit.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Testes de aceitação por fase (208 recolhidos), quase todos de integração contra as bases carregadas com os dados reais; marcadores `lento` e `completo`** — *escolhida* | testam o sistema real, incluindo reconciliação, idempotência e anti-fuga | exigem as bases, os dados e ≈ 35 min nesta máquina; não servem para um hook de pré-commit |
| B. Pirâmide: unitários com dados sintéticos (segundos) + integração + aceitação | ciclo rápido; documentação viva das regras | refatorar funções para aceitarem DataFrames; 1–2 dias |
| C. Só verificações manuais (`verificar_faseN`) | rápido de escrever | não regressivo |
| Não fazer | — | nenhuma evidência regressiva de que o sistema funciona |

## Decisão e trade-off

Opção A: confiança no sistema real acima da velocidade de feedback. Muitas funções já são puras (`calcular_indicadores`, `variaveis_d14`), o que torna a opção B barata de acrescentar.

## Consequências

- **Mais fácil:** demonstrar que o sistema completo funciona (a auditoria executou 208/208 com sucesso).
- **Mais difícil:** trabalhar em paralelo com feedback rápido; CI no GitHub (achados B-04 e J-03).
- **Dívida aceite:** cobertura de código não medida; sem CI.

## Validação

Execução completa pela auditoria: 201 rápidos, 5 `completo` e 2 `lento`, todos aprovados (secção 3).

## Como explicar ao professor

Cada fase do projeto tem testes de aceitação que correm sobre os dados reais e verificam o que importa: que nada se perde entre a origem e o DW, que repetir uma carga não muda nada e que os modelos não usam informação do futuro. São 208 testes e passam todos num computador limpo. [Se D-08 = sim: acrescentámos testes unitários rápidos para as regras de cálculo, que correm antes de cada commit.]

## Perguntas prováveis do júri

- **P:** Quanto tempo demora a bateria? — **R:** Nesta máquina, cerca de 35 minutos a rápida e mais 30 as longas; por isso propomos uma bateria unitária de segundos.
- **P:** Os testes dependem dos dados reais? — **R:** Sim, quase todos; é uma limitação para quem não tem os dados.
- **P:** Que testes provam a ausência de fuga? — **R:** Os de perturbação das Fases 5 e 6, que alteram dados posteriores à origem e verificam que nada muda.

## Gatilhos de revisão

Decisão D-08; início de trabalho em paralelo por cinco pessoas.

## Referências

`pytest.ini`; `tests/`; `docs/plano_implementacao.md`; `docs/relatorio/anexos/E_testes_aceitacao.md`; `docs/decisoes.md` (D4, I38).
