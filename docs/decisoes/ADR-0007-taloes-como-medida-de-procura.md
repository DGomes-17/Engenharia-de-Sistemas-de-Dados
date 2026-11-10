# ADR-0007 — Talões de clientes fidelizados como medida da procura; relatório de vendas fora dos modelos

**Estado:** Aceite a 2026-11-10 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como C1, D8, I21, I35, I53, I66)

## Contexto

O Visuelle 2.0 tem duas medidas de vendas que se sobrepõem: o relatório de 12 semanas por par produto × loja (`sales.csv`, 106 850 pares, um subconjunto **selecionado**) e os talões de clientes com cartão (`customer_data.csv`, 3,2 M linhas, ≈ 84% das unidades do relatório nos pares comuns). A análise exploratória mostrou que a seleção dos pares do relatório depende do resultado de vendas.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Modelos e indicadores só com os talões; relatório guardado no DW mas fora dos modelos** — *escolhida* | evita viés de seleção; série contínua no tempo; disponível para todos os produtos | mede só clientes fidelizados (≈ 84%); não representa o total da empresa |
| B. Usar o relatório (como o benchmark do artigo) | é a medida «oficial» do dataset; comparável com o artigo | subconjunto escolhido pelo resultado: fuga de informação na seleção; só 12 semanas por par |
| C. Combinar as duas medidas | mais cobertura | dupla contagem (sobreposição de ≈ 84%) |
| Não fazer | — | sem medida de procura |

## Decisão e trade-off

Opção A: validade dos resultados (sem fuga pela seleção) acima de cobertura total e de comparabilidade com o artigo.

## Consequências

- **Mais fácil:** defender a ausência de fuga de informação; séries contínuas por atributo.
- **Mais difícil:** comparar com os resultados publicados (outro protocolo, ver achado H-03); explicar que os totais não são os da empresa.
- **Dívida aceite:** tendências medidas na base de clientes fidelizados (declarado no cap. 9).

## Validação

Testes anti-fuga das Fases 5 e 6; verificação das medidas distintas (`unidades_fidelizadas` vs `unidades_reportadas`, I35).

## Como explicar ao professor

O relatório de vendas do dataset não cobre todos os produtos: cobre um subconjunto que foi escolhido depois de se saber como venderam, e usar essa escolha num modelo é usar informação do futuro. Por isso medimos a procura com os talões dos clientes com cartão, que existem para todos os produtos e todos os dias. O preço é medirmos a procura de cerca de 84% das unidades e não o total da empresa; dizemo-lo no relatório.

## Perguntas prováveis do júri

- **P:** Porque não usaram o `sales.csv`, que é o que os autores usam? — **R:** Porque a pertença ao ficheiro depende do resultado; usámo-lo só para descrever e reconciliar.
- **P:** Os clientes com cartão representam a procura? — **R:** Assumimos que as tendências relativas sim; os totais não. É um pressuposto declarado.
- **P:** Somam talões e relatório em algum sítio? — **R:** Nunca; têm nomes de medida diferentes e vistas separadas.

## Gatilhos de revisão

Replicação do protocolo do artigo (que usa o relatório); acesso a vendas totais.

## Referências

`docs/decisoes.md` (C1, D8, I35, I53, I66); `src/analise/extracao.py:1-6`; `src/analise/painel.py:7-12`; `docs/relatorio/cap9_analise_critica.md:48`.
