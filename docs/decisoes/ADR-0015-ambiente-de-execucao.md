# ADR-0015 — Ambiente de execução: Python 3.14 com versões fixadas num lock, um só .env, portas fora das dos laboratórios e sem nomes de contentor fixos

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08, revisto com a decisão D-07: a opção B substitui o estado inicial A) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como I1–I4, I67); a D-07 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-10 (D-07):** O rascunho descrevia o estado inicial (opção A). A D-07 escolheu a opção B, que passa a ser a decisão. A mudança está em «Validação».

> **Emenda de 2026-12-15 (programa de excelência; E32):** as duas bases passam a `postgres:16.15` (Debian 13) no `docker-compose.yml`, a versão confirmada em uso com `SELECT version()` e `docker image inspect` (PG_VERSION 16.15-1.pgdg13+2); o `tests/test_fase0_docker.py` falha se a tag mudar. A -bookworm foi recusada (outra glibc, outras versões de collation). O digest validado fica só em comentário, para não prender os pacotes do Debian: a tag fixa a versão do PostgreSQL, não esses pacotes. Os contentores em execução a 2026-12-15 ainda usam a imagem `postgres:16` (o mesmo digest) e recriam-se no próximo `up -d`, com os mesmos volumes. A tag `postgres:16.15` não existe localmente: sem rede, `docker tag postgres:16 postgres:16.15` antes do `up`; com um `docker pull`, comparar o digest com o comentário do Compose.

## Contexto

Pelo menos parte do grupo usa Windows, só CPU e 8–16 GB de RAM. Os laboratórios da UC usam as portas 5432 e 5433. O `CLAUDE.md` pede versões fixadas e portas configuráveis, com um projeto Compose próprio. A auditoria encontrou três problemas:
- a instalação a partir dos intervalos resolvia versões diferentes, incluindo uma pré-versão (achado B-02);
- a porta 5433 do DW colidia com os laboratórios (B-06);
- os `container_name` fixos impediam uma 2.ª instância.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| A. `requirements.txt` com intervalos (ex.: `pandas>=2.1,<4`), um só `.env`, portas 5434/5433/3000, `container_name` fixos — *estado inicial* | simples; instala em qualquer versão recente | instalação não reprodutível; 5433 colide com os laboratórios; não admite duas instâncias |
| **B. Lock de versões (`requirements.lock`, gerado do ambiente validado), Python 3.14 declarado de forma coerente, portas por omissão 15434/15433/13000/17017, sem `container_name`** — *escolhida* | reprodutível; convive com os laboratórios; admite uma 2.ª instância com `-p` | o lock atualiza-se à mão; os documentos antigos ficam com as portas antigas, por isso levam notas datadas |
| C. Contentor também para o Python (imagem com tudo) | máxima reprodutibilidade | mais pesado; desenvolvimento menos ágil em Windows |
| Não fazer: manter A e documentar o procedimento da auditoria | sem custo | o problema repete-se na máquina da apresentação |

## Decisão e trade-off

Opção B: reprodutibilidade e convivência com os laboratórios, por cerca de 2 horas de trabalho e um lock para manter.

**Porquê estas portas:** ficam abaixo de 49152, fora da gama dinâmica do Windows.
- Nesta máquina, o Windows reservava 11 blocos de portas, todos acima de 50000. Um deles, 56859–56958, fica perto das portas 55xxx usadas até aqui no `.env` local.
- As reservas mudam com os reinícios, por isso uma porta da gama dinâmica pode falhar no dia da apresentação.

## Consequências

- **Mais fácil:**
  - instalar o ambiente exato (`pip install -r requirements.lock`);
  - correr ao lado dos contentores das aulas;
  - levantar uma 2.ª instância (`docker compose -p <nome>` com outro `.env`), como a auditoria fez à mão.
- **Mais difícil:** atualizar as bibliotecas, porque é preciso regenerar o lock e voltar a testar.
- **Dívida aceite:**
  - o lock vem de Windows (inclui `colorama` e `tzdata`, que se instalam sem problemas noutros sistemas) e não tem *hashes*;
  - o `requirements.lock` exige Python ≥ 3.12 (numpy 2.5 e scipy 1.18), mas só o 3.14 foi testado;
  - os documentos históricos mantêm as portas antigas, com notas datadas.

## Validação

- **Lock:** `pip freeze` do `.venv` validado (Python 3.14.7), com o `wrapt` fixado na versão estável 2.5.2 em vez da pré-versão 2.6.0.dev1.
  - A pré-versão entrava porque o requisito do `formulaic`, `wrapt>=1.17.0rc1`, admite pré-versões.
  - Instalado num venv novo, em 276 s: o resultado é igual ao lock (27 pacotes, sem diferenças), e os testes `unitario` passam (32 passed).
  - O `.venv` do projeto foi alinhado com o lock.
- **Contentores e portas:** recriados com `docker compose up -d`, com nomes `visuelle-<serviço>-1` e portas 15434/15433/13000.
  - As contagens da origem, do DW e da base de demonstração ficaram iguais antes e depois.
  - Os volumes mantiveram-se.
- **Testes:** `test_fase0_*` 22 passed; `test_fase7_metabase` 32 passed, já com o Metabase na porta 13000.

## Como explicar ao professor

O sistema corre com Docker para as bases e o Metabase, e com um ambiente Python local para o ETL e os modelos. Uma só configuração (`.env`) serve as duas partes. As versões das bibliotecas estão fixadas num ficheiro de lock, gerado do ambiente que testámos, por isso instalar hoje ou daqui a um mês dá o mesmo resultado. As portas não colidem com as dos laboratórios nem com as que o Windows reserva, e os contentores não têm nomes fixos, por isso podemos ter duas instâncias lado a lado.

## Perguntas prováveis do júri

- **P:** Se eu instalar hoje, obtenho o mesmo ambiente? — **R:** Sim, pelo `requirements.lock`. Validámo-lo num venv novo, que ficou igual ao lock, e os testes passaram.
- **P:** Corre ao lado dos contentores das aulas? — **R:** Sim. As portas por omissão (15434, 15433, 13000, 17017) não colidem com 5432 e 5433, e um 2.º projeto Compose arranca com `-p`.
- **P:** Porque não as portas 55xxx? — **R:** Estão na gama dinâmica do Windows, onde o Hyper-V reserva blocos de portas que mudam com os reinícios. Nesta máquina havia uma reserva a 56859–56958.
- **P:** Porque Python 3.14? — **R:** É a versão testada. As versões fixadas no lock exigem pelo menos o 3.12 (numpy 2.5 e scipy 1.18); não testámos o 3.12 nem o 3.13 e dizemo-lo.

## Gatilhos de revisão

- Uma nova máquina do grupo ou da apresentação, com outro sistema.
- A atualização de bibliotecas.
- Uma porta ocupada ou reservada na máquina da apresentação.

## Referências

`requirements.lock`; `requirements.txt`; `.env.example`; `docker/docker-compose.yml`; `src/config.py`; `src/metabase/__init__.py`; `src/reviews/__init__.py`; `docs/decisoes.md` (I1–I4, I67); achados B-02, B-06 e A2-02 da auditoria.
