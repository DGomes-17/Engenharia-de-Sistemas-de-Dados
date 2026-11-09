# ADR-R-0003 — Âmbito das fontes: só fontes estruturadas (exclusão de imagens, meteorologia, reviews e stfore)

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08; **a rever pelo grupo**, ver decisão D-01 da secção 9 do relatório da auditoria) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA (a confirmar; registada em `docs/decisoes.md` como D2, D8, D9, D10)

> **Nota de 2026-11-09:** a exclusão das reviews foi revista. O ADR-0019 (Aceite) acrescenta as reviews da Amazon (Amazon Reviews 2023, Amazon_Fashion) como fonte semiestruturada, guardada em MongoDB e implementada na Fase 9. Este rascunho tem de ser atualizado antes de ser aceite; as imagens (D-01b) continuam por decidir.

## Contexto

O enunciado descreve dados «estruturados, semiestruturados e não estruturados» e exige, no mínimo, vendas históricas e uma fonte adicional de natureza distinta. O Visuelle 2.0 traz imagens dos produtos (não estruturadas), meteorologia, Google Trends e os ficheiros `stfore`; as reviews da Amazon seriam uma fonte externa semiestruturada com texto. Os testes exploratórios do repositório concluíram que meteorologia e Google Trends não acrescentam valor preditivo.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Só fontes estruturadas: talões, relatório, reposições, descontos + Google Trends** — *escolhida* | tudo ligável por chave; simples; cumpre o mínimo literal do enunciado | nenhuma fonte semi ou não estruturada; ponto mais exposto na defesa |
| B. + imagens do Visuelle (embeddings de uma rede pré-treinada, por produto, no Colab) | não estruturado genuíno, do mesmo dataset, ligado por produto | trabalho de GPU/CPU; valor preditivo incerto |
| C. + Amazon Reviews 2023 filtradas (JSONL com texto) | semiestruturado e texto livre; volume real | ligação fraca, só por atributo; volume e termos de uso a tratar |
| D. + posts de redes sociais simulados (JSON) | fácil de gerar | sinal sintético: a antecedência encontrada seria a que se lá pusesse (argumento do próprio repositório, D10) |
| Não fazer (manter A e justificar a heterogeneidade por origem, canal, grão e semântica) | sem custo | depende de o professor aceitar o argumento |

## Decisão e trade-off

Opção A, por simplicidade e por os testes exploratórios não mostrarem valor nas fontes extra. O trade-off foi trocar variedade estrutural por foco e qualidade nas fontes que mostraram sinal.

## Consequências

- **Mais fácil:** integração, testes e explicação dos dados.
- **Mais difícil:** defender a heterogeneidade do enunciado; os 5 V (variedade) ficam fracos.
- **Dívida aceite:** `caminho_imagem` guardado só como metadado; meteorologia e loja→município por integrar.

## Validação

Análise exploratória (`notebooks/analise_exploratoria/teste3_meteorologia.py`, resultados em `resultados/`); decisões D9/D10.

## Como explicar ao professor

Integrámos as fontes que mostraram sinal nos testes: os talões, o relatório, as reposições e o Google Trends. A meteorologia não acrescentou nada, nem com o tempo real futuro, e por isso ficou de fora. Reconhecemos que todas as fontes integradas são estruturadas; [completar com a decisão do grupo: ou a fonte semi/não estruturada acrescentada e porquê, ou o argumento de heterogeneidade por origem e grão].

## Perguntas prováveis do júri

- **P:** Onde estão os dados semiestruturados e não estruturados? — **R:** (depende da decisão D-01) Hoje não existem; as imagens estão no dataset e foram deixadas de fora por falta de valor demonstrado no tempo disponível.
- **P:** Porque não simularam redes sociais, como o enunciado sugere? — **R:** Porque um sinal simulado mostraria a antecedência que lá puséssemos; preferimos não fabricar resultados.
- **P:** O Google Trends é semiestruturado? — **R:** Não, é uma tabela numérica termo × semana: estruturado.

## Gatilhos de revisão

Decisão do grupo sobre a fonte semi/não estruturada (até 15/11/2026); indicação do docente sobre a variedade exigida.

## Referências

`docs/decisoes.md` (D2, D8, D9, D10); `data/sources/README.md`; `docs/relatorio/cap3_planeamento.md:159`; Skenderi et al. (2022).
