# ADR-R-0014 — Dados fora do Git com manifesto SHA-256; binários gerados do relatório dentro do Git

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08; **a parte dos binários depende da decisão D-06** da secção 9) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA (a confirmar; registada em `docs/decisoes.md` como D5, I11, I41; os binários não têm decisão registada)

## Contexto

O Visuelle 2.0 é distribuído para investigação, sem licença explícita, e o CLAUDE.md proíbe versionar dados brutos. O relatório provisório (PDF e DOCX, ≈ 21 MB) e 24 capturas PNG foram versionados, e cada regeneração acrescenta dezenas de MB incompressíveis ao histórico.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. CSV numa pasta externa (`DADOS_ORIGEM_DIR`), nunca copiados; manifesto SHA-256 versionado e verificado em cada fase** — *escolhida para os dados* | cumpre os termos e o CLAUDE.md; integridade verificável | cada membro tem de obter os dados e configurar o caminho |
| B. Dados no Git LFS | clone completo num passo | redistribuição dos dados (termos não o permitem) |
| **C. Binários do relatório no Git** — *estado atual* | tudo num sítio | 93% do tamanho da árvore; histórico cresce a cada versão |
| D. Binários fora do Git (releases do GitHub ou pasta partilhada), só as fontes Markdown versionadas | repositório leve | um passo extra para obter o PDF |
| Não fazer (nada versionado sobre os dados) | — | perde-se a verificação de integridade |

## Decisão e trade-off

Dados: opção A, conformidade e integridade acima de conveniência. Binários: opção C por omissão, sem decisão explícita; a auditoria recomenda D (achado A4-03).

## Consequências

- **Mais fácil:** provar que os dados não foram alterados (`python -m src.utils.integridade verificar`).
- **Mais difícil:** clone + dados em dois passos; com C, histórico pesado (pack de 31,7 MiB num só commit).
- **Dívida aceite:** o `.gitignore` só cobre CSV diretamente em `data/sources/` (achado A4-02).

## Validação

Manifesto verificado pela auditoria (5/5 iguais); inventário do histórico (nenhum dado bruto versionado).

## Como explicar ao professor

Os dados do Visuelle não são nossos e não têm licença de redistribuição, por isso nunca entram no repositório: cada membro descarrega-os e o sistema verifica, com uma impressão digital SHA-256, que são exatamente os mesmos ficheiros. Isto também prova que nunca alterámos os originais.

## Perguntas prováveis do júri

- **P:** Como sabem que todos usam os mesmos dados? — **R:** O manifesto SHA-256 é verificado antes de cada fase e os testes falham se um ficheiro mudar.
- **P:** O PDF do relatório está no Git? — **R:** (depende de D-06) Hoje sim; propomos guardá-lo como release.
- **P:** Há dados pessoais no repositório? — **R:** Não; só resultados agregados e o manifesto.

## Gatilhos de revisão

Decisão D-06; nova versão do dataset.

## Referências

`data/sources/README.md`; `data/sources/manifesto_sha256.csv`; `src/utils/integridade.py`; `.gitignore`; `docs/decisoes.md` (D5, I11, I41).
