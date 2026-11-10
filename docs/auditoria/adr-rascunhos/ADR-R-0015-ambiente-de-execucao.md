# ADR-R-0015 — Ambiente de execução: Python 3.14, dependências em intervalos, um só .env, portas 5433/5434 e nomes de contentor fixos

**Estado:** Proposta (rascunho retroativo da auditoria de 2026-11-08; **a rever**, ver decisões D-07 e D-08 da secção 9) · **Data:** 2026-11-08 · **Decisores:** grupo ZAZA (a confirmar; registada em `docs/decisoes.md` como I1–I4, I67)

## Contexto

Pelo menos parte do grupo usa Windows, só CPU e 8–16 GB de RAM. Os laboratórios da UC usam as portas 5432 e 5433. O CLAUDE.md pede versões fixadas e portas configuráveis com um projeto Compose próprio.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. `requirements.txt` com intervalos (ex.: `pandas>=2.1,<4`), Python 3.14 testado, um só `.env` para Compose e Python, portas 5434/5433, `container_name` fixos** — *estado atual* | simples; instala em qualquer versão recente | instalação não reprodutível bit a bit (a auditoria resolveu versões diferentes e uma pré-versão); 5433 colide com os laboratórios; não admite duas instâncias |
| B. Lock de versões (`requirements.lock` gerado de um ambiente validado), `requires-python` explícito, portas fora das dos laboratórios (ex.: 55433/55434), sem `container_name` | reprodutível; convive com os laboratórios | atualizações manuais do lock |
| C. Contentor também para o Python (imagem com tudo) | máxima reprodutibilidade | mais pesado; desenvolvimento menos ágil no Windows |
| Não fazer | — | — |

## Decisão e trade-off

Opção A, por simplicidade no arranque do projeto. A auditoria recomenda B (achados B-02 e B-06), com custo de 1–2 horas.

## Consequências

- **Mais fácil (A):** instalar depressa.
- **Mais difícil (A):** reproduzir exatamente o ambiente validado; correr ao lado dos laboratórios.
- **Dívida aceite:** o mínimo declarado (Python 3.10) não foi testado (achado A2-02).

## Validação

Instalação e pipeline completos em Windows com Python 3.14.7 (auditoria; `pip-freeze.txt` em `docs/auditoria/evidencias/`).

## Como explicar ao professor

O sistema corre com Docker para as bases e o Metabase e com um ambiente Python local para o ETL e os modelos. Uma só configuração (`.env`) serve as duas partes. [Depois da decisão D-07: as versões estão fixadas num ficheiro de lock e as portas não colidem com as dos laboratórios.]

## Perguntas prováveis do júri

- **P:** Se eu instalar hoje, obtenho o mesmo ambiente? — **R:** (A) Não exatamente: os intervalos resolvem versões novas; (B) sim, pelo lock.
- **P:** Corre ao lado dos contentores das aulas? — **R:** (A) Não sem mudar portas e nomes; (B) sim.
- **P:** Porque Python 3.14? — **R:** É a versão testada pelo grupo; o mínimo tem de ser declarado de forma coerente.

## Gatilhos de revisão

Nova máquina do grupo; atualização de bibliotecas; demonstração ao lado dos laboratórios.

## Referências

`requirements.txt`; `.env.example`; `docker/docker-compose.yml`; `src/config.py`; `docs/decisoes.md` (I1–I4, I67).
