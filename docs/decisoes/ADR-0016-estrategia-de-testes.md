# ADR-0016 — Estratégia de testes: pirâmide com testes unitários, CI e hook de pré-commit, sobre os testes de aceitação por fase

**Estado:** Aceite a 2026-11-10 pelo grupo (rascunho retroativo da auditoria de 2026-11-08, completado com a decisão D-08: a opção B passa a decisão) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D4, I38); a D-08 foi aprovada pelo grupo a 2026-11-08

> **Nota de 2026-11-10 (D-08):** Os testes de aceitação por fase, a estratégia inicial, ficam. Por baixo entram uma bateria unitária com dados sintéticos, uma CI no GitHub e um *hook* de pré-commit.

> **Emenda de 2026-12-10 (auditoria final; TST-02):** o *hook* protegia menos do que este ADR dizia. Passou a ter modo executável no Git (corre também em Linux e macOS), a recusar `.env` e `.env.*` (exceto o `.env.example`) e a correr os unitários quando mudam dependências (`.lock`, `.txt`) ou configuração (`.yml`, `.yaml`), com testes em `tests/unitarios/test_antes_do_commit.py`. Só atua nos clones onde foi ativado (`git config core.hooksPath .githooks`) e contorna-se com `--no-verify`; a barreira comum é a CI. Por omissão, o `pytest.ini` deixa de fora os testes `lento` e `completo`, e o marcador `dados` identifica os testes que precisam dos CSV do Visuelle.
>
> **Contagens da execução final (2026-12-10):** 401 testes recolhidos, todos a passar. `pytest -m unitario`: 207 passed em ≈ 42 s. Bateria por omissão: 390 passed em 48 min (o único que falhou comparava a precisão dos alertas com 37,5 % fixos; foi corrigido para comparar com o cálculo da D-03 e repetido). `completo`: 5 passed em 22 min. `lento`: 6 passed em 8 min.
>
> **Contagens da verificação final (2026-12-11):** 445 testes recolhidos; 444 passed e 1 skipped (o teste da conversão inicial do relatório precisa do pandoc, que não está instalado neste computador). `pytest -m unitario`: 248 passed e 1 skipped em ≈ 59 s. Bateria por omissão: 433 passed e 1 skipped em 30 min 19 s. `completo`: 5 passed em 16 min 45 s. `lento`: 6 passed em 6 min 04 s. Verificadores das Fases 4, 5, 6, 7 e 9: 30/30, 18/18, 13/13, 13/13 e 14/14.
>
> **Contagens da bateria final (2026-12-19):** 970 testes recolhidos; 969 passed e 1 skipped (o mesmo, do pandoc). 1.ª passagem (`eec5b3f`): bateria por omissão com 948 passed, 4 failed, 3 errors e 1 skipped em 46 min 29 s, todos em `tests/test_reprocessamento.py`, por um defeito de integração entre o E50 e o RC8 que o teste unitário não apanhava; `completo`: 6 passed em 18 min 05 s; `lento`: 7 passed em 8 min 49 s; `pytest -m unitario`: 711 passed e 1 skipped em 2 min 27 s. Depois da correção (`fe2534d`, com o teste unitário a exigir a assinatura de `FonteInterna.extrair`): bateria por omissão com 956 passed e 1 skipped em 46 min 27 s; CI com 708 passed e 4 skipped (os 3 a mais precisam do Typst e da fonte Carlito). Verificadores das Fases 4, 5, 6, 7 e 9: 30/30, 18/18, 13/13, 13/13 e 14/14. Registo: `docs/auditoria/2026-12-19-bateria-final.md`.

> **Emenda de 2026-12-15 (programa de excelência; E32):** a bateria unitária passa a cobrir a regra ETL-09 sem DW e os pressupostos da importação da origem: `database/dw/manifesto_sha256.csv` guarda o SHA-256 de cada script aplicado (exportado de `ctl.script_sql`, só em leitura), e `tests/unitarios/test_scripts_sql_aplicados.py` compara-o com os ficheiros (aceita CRLF e LF; recusa linhas repetidas, SHA-256 inválido e cabeçalho errado); `tests/unitarios/test_importar_origem_pressupostos.py` testa `validar_pressupostos` com DataFrames sintéticos, um caso por pressuposto partido. São +33 testes unitários, vistos primeiro a falhar. Correm na CI e no *hook*, que passa a corrê-los também quando o commit só muda o manifesto. Um script novo tem de acrescentar a sua linha (o 18 entrou a 2026-12-15). Limite: aceitar uma edição a um script aplicado só exige mudar a linha do manifesto; a barreira é a revisão do commit, não o teste. Os outros itens do programa de excelência também acrescentaram testes, unitários e de integração, sempre vistos primeiro a falhar; as contagens totais recontam-se no fecho.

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
- **Bateria unitária** (`pytest -m unitario`; 101 testes e ≈ 8 s a 2026-11-10, 207 e ≈ 42 s a 2026-12-10, 249 e ≈ 59 s a 2026-12-11, 712 e 2 min 27 s a 2026-12-19): cobre as regras de cálculo, ou seja, as transformações e a qualidade (Q01–Q10), o calendário, os indicadores, as variáveis D+14, as métricas, a avaliação dos alertas, os micro-lotes, as reviews e a configuração; desde a auditoria final, também a escala do Google Trends, a deteção fora da dobra, a experiência de robustez e as falhas do ETL.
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
  - a CI não corre os testes de integração (precisam das bases e dos dados): a 2026-12-19, um defeito de integração entre o E50 e o RC8, juntos a 2026-12-15, só apareceu na bateria final;
  - os testes de aceitação continuam a demorar ≈ 35 min (48 min a 2026-12-10; 46 min, com 957 testes, a 2026-12-19) e correm à mão;
  - as regras de estilo do `ruff` (E731, E741) ficam desligadas.

## Validação

- **Bateria unitária:** `pytest -m unitario` dava 101 passed em ≈ 8 s a 2026-11-10; a 2026-12-10 dava 207 passed em ≈ 42 s; a 2026-12-11 dava 248 passed e 1 skipped em ≈ 59 s; a 2026-12-19 dá 711 passed e 1 skipped em 2 min 27 s. Inclui os 49 de `tests/unitarios/` (métricas, transformações, dimensões e Google Trends, indicadores e variáveis, *hook*) e os testes puros já existentes, agora marcados (configuração, Google Trends, D-03, Fase 9, Fase 10).
- **`ruff check src tests`:** sem erros. Corrigiu 6 importações por usar, uma *f-string* sem variáveis e uma variável por usar no ETL.
- **CI:** os passos foram corridos à mão num clone novo sem `.env` e passaram. O resultado no GitHub está no PR da D-08.
- ***Hook*:** recusou um ficheiro de 6 MB num clone de teste e aceitou um commit normal, e correu nos commits da própria D-08.

## Como explicar ao professor

Os testes têm três níveis. Na base, 712 testes unitários (a 2026-12-19) verificam as regras de cálculo com exemplos pequenos, feitos à mão, e correm em cerca de dois minutos e meio. Acima, os testes de aceitação de cada fase correm sobre os dados reais e verificam o que importa no sistema: que nada se perde entre a origem e o DW, que repetir uma carga não muda nada e que os modelos não usam informação do futuro. Os testes unitários correm automaticamente no GitHub em cada pull request e, nos clones onde o hook de pré-commit foi ativado, antes de cada commit. O hook também recusa ficheiros grandes, caminhos de dados brutos e ficheiros `.env`, mas é uma barreira local, que se contorna com `--no-verify`: a barreira comum a todos é a CI.

## Perguntas prováveis do júri

- **P:** Quanto tempo demora a bateria? — **R:**
  - a unitária, ≈ 1 min (249 testes a 2026-12-11) e 2 min 27 s (712 testes a 2026-12-19), e corre na CI e antes de cada commit;
  - a de aceitação, 30 a 48 min (434 testes a 2026-12-11) e 46 min (957 testes a 2026-12-19), e precisa das bases e dos dados;
  - as longas, mais 23 a 30 min (5 `completo` e 6 `lento`, até 2026-12-11) e 27 min (6 `completo` e 7 `lento`, a 2026-12-19).
- **P:** Os testes dependem dos dados reais? — **R:** Os de aceitação sim, e por isso não correm na CI. Os unitários usam dados sintéticos e correm em qualquer máquina.
- **P:** Que testes provam a ausência de fuga? — **R:**
  - os de perturbação das Fases 5 e 6, que alteram dados posteriores à origem e verificam que nada muda;
  - os unitários dos indicadores e das variáveis D+14, com o mesmo princípio em dados sintéticos;
  - a base de demonstração da D-02, que reproduz as previsões do DW principal só com dados até à origem.
- **P:** Porque não mediram a cobertura? — **R:** Ficou como dívida. Os testes de aceitação exercitam o código todo sobre os dados reais, mas não o medimos.

## Gatilhos de revisão

- Trabalho em paralelo em mais ramos ao mesmo tempo.
- A CI sem minutos.
- A medição da cobertura.
- Uma regra de cálculo nova sem teste unitário.

## Referências

`pytest.ini`; `tests/`; `tests/unitarios/`; `.github/workflows/ci.yml`; `ruff.toml`; `.githooks/pre-commit`; `src/utils/antes_do_commit.py`; `docs/plano_implementacao.md`; `docs/relatorio/anexos/E.typ`; `docs/decisoes.md` (D4, I38); achados B-04 e J-03 da auditoria.
