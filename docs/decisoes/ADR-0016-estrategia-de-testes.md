# ADR-0016 — Estratégia de testes: pirâmide com testes unitários, CI e hook de pré-commit, sobre os testes de aceitação por fase

**Estado:** Aceite a 2026-11-10 por Diogo Borges (rascunho retroativo da auditoria de 2026-11-08, completado com a decisão D-08: a opção B passa a decisão) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D4, I38); a D-08 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-10 (D-08):** Os testes de aceitação por fase, a estratégia inicial, ficam. Por baixo entram uma bateria unitária com dados sintéticos, uma CI no GitHub e um *hook* de pré-commit.

> **Emenda de 2026-12-10 (auditoria final; TST-02):** o *hook* protegia menos do que este ADR dizia. Passou a ter modo executável no Git (corre também em Linux e macOS), a recusar `.env` e `.env.*` (exceto o `.env.example`) e a correr os unitários quando mudam dependências (`.lock`, `.txt`) ou configuração (`.yml`, `.yaml`), com testes em `tests/unitarios/test_antes_do_commit.py`. Só atua nos clones onde foi ativado (`git config core.hooksPath .githooks`) e contorna-se com `--no-verify`; a barreira comum é a CI. Por omissão, o `pytest.ini` deixa de fora os testes `lento` e `completo`, e o marcador `dados` identifica os testes que precisam dos CSV do Visuelle.
>
> **Contagens da execução final (2026-12-10):** 401 testes recolhidos, todos a passar. `pytest -m unitario`: 207 passed em ≈ 42 s. Bateria por omissão: 390 passed em 48 min (o único que falhou comparava a precisão dos alertas com 37,5 % fixos; foi corrigido para comparar com o cálculo da D-03 e repetido). `completo`: 5 passed em 22 min. `lento`: 6 passed em 8 min.

## Contexto

O plano de implementação definiu fases com critérios de aceitação. O `CLAUDE.md` §4.2 pede também testes unitários com fixtures pequenas e um *hook* antes de cada commit. A auditoria verificou três coisas:
- a bateria completa demora ≈ 35 min e precisa das bases e dos dados reais, que não estão no Git;
- não havia CI (achados B-04 e J-03);
- muitas funções já eram puras.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| A. Só testes de aceitação por fase (208 recolhidos na auditoria), quase todos de integração contra as bases carregadas com os dados reais — *estratégia inicial* | testam o sistema real, incluindo reconciliação, idempotência e anti-fuga | exigem as bases, os dados e ≈ 35 min; não servem para um *hook* nem para uma CI sem dados |
| **B. Pirâmide: unitários com dados sintéticos (segundos) + integração e aceitação por fase; CI no GitHub com `ruff` e a bateria unitária; *hook* de pré-commit do Git** — *escolhida* | feedback em segundos; a CI corre sem dados; o *hook* trava ficheiros grandes e dados brutos antes de entrarem no Git | mais um ficheiro de configuração (CI) e uma ativação por clone (*hook*); os minutos da CI contam na conta do dono do repositório |
| C. Só verificações manuais (`verificar_faseN`) | rápido de escrever | não regressivo |
| D. Só o *hook* local, sem CI | sem serviços externos | ninguém vê o resultado nos PR; depende de cada clone |
| Não fazer | — | nenhuma evidência regressiva de que o sistema funciona |

## Decisão e trade-off

Opção B: feedback rápido e uma CI possível sem os dados, sem perder os testes de aceitação.
- **Bateria unitária** (`pytest -m unitario`; 101 testes e ≈ 8 s a 2026-11-10, 207 e ≈ 42 s a 2026-12-10): cobre as regras de cálculo, ou seja, as transformações e a qualidade (Q01–Q10), o calendário, os indicadores, as variáveis D+14, as métricas, a avaliação dos alertas, os micro-lotes, as reviews e a configuração; desde a auditoria final, também a escala do Google Trends, a deteção fora da dobra, a experiência de robustez e as falhas do ETL.
- **CI e *hook*:**
  - a CI corre o `ruff` e essa bateria em cada PR e em cada *push* para o `main`;
  - o *hook* corre-a antes de cada commit com código, e recusa ficheiros com mais de 5 MB e caminhos de dados.
- **Porquê um *hook* do Git e não do Claude Code:** vale para todos os commits, de qualquer pessoa ou ferramenta.
- **Porquê um `ruff` conservador:** fica com os erros de sintaxe, de importação e do pyflakes (E4, E7, E9, F), e sem regras de estilo. Assim não reescreve o código do grupo e só aponta erros.

## Consequências

- **Mais fácil:**
  - verificar uma alteração em segundos;
  - ver nos PR se a bateria unitária passa;
  - evitar que um ficheiro grande ou um CSV do Visuelle entrem no Git por engano;
  - explicar as regras de cálculo com exemplos pequenos e calculados à mão.
- **Mais difícil:**
  - é preciso ativar o *hook* uma vez por clone (`git config core.hooksPath .githooks`);
  - a CI depende de as Actions estarem ativas no repositório;
  - o *lock* passa a incluir o `ruff`.
- **Dívida aceite:**
  - a cobertura de código não é medida;
  - a CI não corre os testes de integração (precisam das bases e dos dados);
  - os testes de aceitação continuam a demorar ≈ 35 min (48 min a 2026-12-10) e correm à mão;
  - as regras de estilo do `ruff` (E731, E741) ficam desligadas.

## Validação

- **Bateria unitária:** `pytest -m unitario` dava 101 passed em ≈ 8 s a 2026-11-10; a 2026-12-10 dá 207 passed em ≈ 42 s. Inclui os 49 de `tests/unitarios/` (métricas, transformações, dimensões e Google Trends, indicadores e variáveis, *hook*) e os testes puros já existentes, agora marcados (configuração, Google Trends, D-03, Fase 9, Fase 10).
- **`ruff check src tests`:** sem erros. Corrigiu 6 importações por usar, uma *f-string* sem variáveis e uma variável por usar no ETL.
- **CI:** os passos foram corridos à mão num clone novo sem `.env` e passaram. O resultado no GitHub está no PR da D-08.
- ***Hook*:** recusou um ficheiro de 6 MB num clone de teste e aceitou um commit normal, e correu nos commits da própria D-08.

## Como explicar ao professor

Os testes têm três níveis. Na base, cerca de duzentos testes unitários verificam as regras de cálculo com exemplos pequenos, feitos à mão, e correm em menos de um minuto. Acima, os testes de aceitação de cada fase correm sobre os dados reais e verificam o que importa no sistema: que nada se perde entre a origem e o DW, que repetir uma carga não muda nada e que os modelos não usam informação do futuro. Os testes unitários correm automaticamente no GitHub em cada pull request e, nos clones onde o hook de pré-commit foi ativado, antes de cada commit. O hook também recusa ficheiros grandes, caminhos de dados brutos e ficheiros `.env`, mas é uma barreira local, que se contorna com `--no-verify`: a barreira comum a todos é a CI.

## Perguntas prováveis do júri

- **P:** Quanto tempo demora a bateria? — **R:**
  - a unitária, ≈ 42 s (207 testes a 2026-12-10), e corre na CI e antes de cada commit;
  - a de aceitação, ≈ 48 min (390 testes), e precisa das bases e dos dados;
  - as longas, mais ≈ 30 min (5 `completo` e 6 `lento`).
- **P:** Os testes dependem dos dados reais? — **R:** Os de aceitação sim, e por isso não correm na CI. Os unitários usam dados sintéticos e correm em qualquer máquina.
- **P:** Que testes provam a ausência de fuga? — **R:**
  - os de perturbação das Fases 5 e 6, que alteram dados posteriores à origem e verificam que nada muda;
  - os unitários dos indicadores e das variáveis D+14, com o mesmo princípio em dados sintéticos;
  - a base de demonstração da D-02, que reproduz as previsões do DW principal só com dados até à origem.
- **P:** Porque não mediram a cobertura? — **R:** Ficou como dívida. Os testes de aceitação exercitam o código todo sobre os dados reais, mas não o medimos.

## Gatilhos de revisão

- Mais pessoas a trabalhar em paralelo.
- A CI sem minutos.
- A medição da cobertura.
- Uma regra de cálculo nova sem teste unitário.

## Referências

`pytest.ini`; `tests/`; `tests/unitarios/`; `.github/workflows/ci.yml`; `ruff.toml`; `.githooks/pre-commit`; `src/utils/antes_do_commit.py`; `docs/plano_implementacao.md`; `docs/relatorio/anexos/E_testes_aceitacao.md`; `docs/decisoes.md` (D4, I38); achados B-04 e J-03 da auditoria.
