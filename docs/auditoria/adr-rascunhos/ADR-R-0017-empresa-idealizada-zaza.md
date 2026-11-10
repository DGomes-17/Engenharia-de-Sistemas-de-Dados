# ADR-R-0017 — Empresa idealizada: da Nuna Lie para a ZAZA

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08; o grupo já decidiu renomear para ZAZA; falta decidir o **âmbito**, decisão D-04 da secção 9) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA

## Contexto

O enunciado pede uma «empresa a idealizar» com acesso a fontes heterogéneas. Os dados reais são da Nuna Lie (Visuelle 2.0). O repositório e o relatório tratam a Nuna Lie como a empresa do caso (73 ocorrências em 25 ficheiros; e-mail e palavra-passe do administrador do Metabase com o nome da marca). O grupo decidiu chamar à empresa idealizada ZAZA.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| A. Narrativa e interface: renomear no relatório, README, dashboards, capa e credenciais de demonstração; manter identificadores técnicos (`visuelle_*` nas bases, contentores, volumes) | baixo risco técnico; cumpre o enunciado; os dados continuam citados como Visuelle 2.0 / Nuna Lie | dois nomes no repositório (explicar: dataset vs empresa) |
| B. Renomeação total, incluindo bases, contentores, volumes, testes e SQL | coerência total | 57 linhas técnicas; risco de regressões a seis semanas da entrega; obriga a recriar bases |
| C. Manter Nuna Lie | nada a fazer | contraria a decisão do grupo e a «empresa idealizada» do enunciado; usa uma marca real como caso |
| Não fazer | — | idem C |

## Decisão e trade-off

A decisão de renomear já está tomada. A auditoria recomenda A: cumprir o enunciado e a decisão sem tocar no que funciona.

## Consequências

- **Mais fácil (A):** explicar «ZAZA é a empresa idealizada; os dados são da Nuna Lie através do Visuelle 2.0».
- **Mais difícil (A):** manter a distinção clara entre empresa e dataset nos textos.
- **Dívida aceite (A):** identificadores técnicos com o nome do dataset.

## Validação

`grep -rn "Nuna Lie"` nos capítulos e na interface sem ocorrências fora das secções sobre a origem dos dados; testes da Fase 7 depois de reprovisionar o Metabase.

## Como explicar ao professor

A ZAZA é a cadeia de moda que idealizámos: lojas físicas, loja online e o problema de detetar cedo o que vai vender. Para a alimentar com dados realistas usamos o Visuelle 2.0, que contém vendas reais da Nuna Lie, uma cadeia italiana, publicadas para investigação. Os nomes técnicos das bases mantêm «visuelle» porque descrevem a origem dos dados.

## Perguntas prováveis do júri

- **P:** A ZAZA existe? — **R:** Não; é a empresa idealizada pedida pelo enunciado, com dados reais de outra empresa.
- **P:** Porque é que as bases se chamam `visuelle_*`? — **R:** Porque o nome técnico descreve o dataset; mudá-lo agora traria risco sem benefício para o utilizador.
- **P:** A Nuna Lie autorizou? — **R:** Os dados são públicos para investigação e citamos o artigo; não usamos a marca como se fosse o nosso caso.

## Gatilhos de revisão

Decisão D-04; indicação do docente.

## Referências

`docs/relatorio/cap1_introducao.md`; `src/metabase/__init__.py:15-24`; `.env.example`; inventário A1 (pegada da renomeação).
