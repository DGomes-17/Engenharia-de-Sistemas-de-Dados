# ADR-0017 — Empresa idealizada: a ZAZA, com os dados da Nuna Lie (Visuelle 2.0); identificadores técnicos `visuelle_*` mantidos

**Estado:** Aceite a 2026-11-11 pelo grupo (rascunho retroativo da auditoria de 2026-11-08, completado com a decisão D-04: opção A, aplicada à interface) · **Decisores:** o grupo, que decidiu chamar ZAZA à empresa idealizada; a D-04 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-11:** A D-04 escolheu a opção A. Está aplicada ao README, ao Metabase e à configuração; o relatório muda quando chegar o modelo do docente. **Atualização de 2026-12-11:** aplicada também ao relatório, já no modelo do docente (cap. 1, §1.2; ADR-0022).

> **Emenda de 2026-12-15 (programa de excelência):** desde o ADR-0025, os dashboards têm 49 cartões, e não 47 como em «Validação» (estado de 11/12). Os nomes da ZAZA não mudam.

## Contexto

O enunciado pede uma «empresa a idealizar» com acesso a fontes heterogéneas. Os dados reais são da Nuna Lie, através do Visuelle 2.0. Na auditoria, o repositório e o relatório tratavam a Nuna Lie como a empresa do caso: havia 73 ocorrências em 25 ficheiros, e o e-mail e a palavra-passe do administrador do Metabase tinham o nome da marca. O grupo decidiu chamar ZAZA à empresa idealizada.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Narrativa e interface: renomear no relatório, no README, nos dashboards e nas credenciais de demonstração; manter os identificadores técnicos (`visuelle_*` nas bases, nos contentores e nos volumes)** — *escolhida* (D-04) | baixo risco técnico; cumpre o enunciado; os dados continuam citados como Visuelle 2.0 e Nuna Lie | dois nomes no repositório, que é preciso explicar (empresa e dataset) |
| B. Renomeação total, incluindo bases, contentores, volumes, testes e SQL | coerência total | 57 linhas técnicas; risco de regressões a seis semanas da entrega; obriga a recriar as bases |
| C. Manter a Nuna Lie | nada a fazer | contraria a decisão do grupo e a «empresa idealizada» do enunciado; usa uma marca real como caso |
| Não fazer | — | o mesmo que C |

## Decisão e trade-off

Opção A. A ZAZA é a empresa do caso, a Nuna Lie é a marca real cujos dados usamos e o Visuelle 2.0 é o dataset que os publica. Muda o que o utilizador vê, e os identificadores técnicos ficam, porque descrevem a origem dos dados. O trade-off foi cumprir o enunciado e a decisão do grupo sem tocar no que funciona e está testado.

Aplicado a 2026-11-11, na interface:
- **README:** o título e a descrição da ZAZA, com a origem dos dados;
- **Metabase:**
  - o site «ZAZA — Tendências e Previsão» e a coleção «ZAZA — Tendências e Previsão (ESD 2026/27)». O provisionamento muda o nome da coleção antiga, sem duplicar os dashboards;
  - o administrador `admin@zaza.local`, com o nome «Administrador ZAZA»;
  - as contas de demonstração já eram `<perfil>@zaza.local` (D-12);
- **configuração:** o `.env.example` e os valores por omissão em `src/metabase/__init__.py`;
- **textos visíveis:** o comentário do esquema `origem` (que o pgAdmin mostra), o do Compose e a ajuda do ETL;
- **`docs/glossario.md`:** a ZAZA, a Nuna Lie, o Visuelle 2.0 e os termos do sistema.

Fica para o relatório, com o modelo do docente: os capítulos ainda tratam a Nuna Lie como a empresa.

## Consequências

- **Mais fácil:** explicar que a ZAZA é a empresa idealizada e que os dados são da Nuna Lie, através do Visuelle 2.0.
- **Mais difícil:**
  - manter a distinção entre a empresa e o dataset nos textos;
  - os documentos históricos (`docs/decisoes.md`, `docs/registo_progresso.md`, `docs/plano_implementacao.md`, `docs/proposta_tecnica.md` e a documentação das fases) continuam a falar da Nuna Lie como empresa, porque registam o que foi decidido na altura. O glossário explica a mudança.
- **Dívida aceite:**
  - os identificadores técnicos têm o nome do dataset, e a ligação do Metabase chama-se «Visuelle DW (só leitura)»;
  - um Metabase criado antes da D-04 mantém o administrador antigo até se mudar o e-mail na conta e no `.env`. No computador do grupo, a mudança foi feita a 2026-11-11.

## Validação

- `tests/unitarios/test_metabase_nomes.py`, com 6 testes e uma API falsa:
  - os nomes novos;
  - a mudança do nome da coleção, sem a duplicar;
  - uma coleção nova vazia é arquivada antes;
  - o provisionamento para se as duas coleções tiverem conteúdo;
  - o apelido do administrador.
- Provisionamento sobre o Metabase existente: a coleção mudou de nome, sem duplicar, e os 47 cartões devolveram dados. A dashboard dos micro-lotes também (`provisionar --demo --verificar`).
- `verificar_fase7` passa 13/13, e `tests/test_fase7_metabase.py` dá 35 passed.
- `git grep "Nuna Lie"`, fora do relatório, da auditoria e dos documentos históricos: só aparece onde se fala da origem dos dados.

## Como explicar ao professor

A ZAZA é a cadeia de moda que idealizámos: lojas físicas, loja online e o problema de detetar cedo o que vai vender. Para a alimentar com dados realistas usamos o Visuelle 2.0, que contém vendas reais da Nuna Lie, uma cadeia italiana, publicadas para investigação. O que o utilizador vê tem o nome da ZAZA: os dashboards, as contas e a documentação. Os nomes técnicos das bases mantêm «visuelle», porque descrevem a origem dos dados.

## Perguntas prováveis do júri

- **P:** A ZAZA existe?
  - **R:** Não. É a empresa idealizada pedida pelo enunciado, com dados reais de outra empresa.
- **P:** Porque é que as bases se chamam `visuelle_*`?
  - **R:** O nome técnico descreve o dataset. Mudá-lo agora traria risco sem benefício para o utilizador.
- **P:** A Nuna Lie autorizou?
  - **R:** Os dados foram publicados para investigação, obtidos pelo formulário oficial, e citamos o artigo. Não usamos a marca como se fosse o nosso caso.

## Gatilhos de revisão

- Indicação do docente.
- O modelo do relatório.

## Referências

`docs/glossario.md`; `src/metabase/dashboards.py` (`COLECAO`, `COLECAO_ANTIGA`, `NOME_SITE`); `src/metabase/provisionar.py` (`renomear_colecao_antiga`, `administrador_zaza`); `.env.example`; `docs/relatorio/capitulos/cap1.typ` (a rever com o modelo); inventário A1 da auditoria (pegada da renomeação).
