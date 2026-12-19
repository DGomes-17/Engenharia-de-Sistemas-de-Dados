# ADR-0014 — Dados e binários do relatório fora do Git: manifestos SHA-256, *release* e *hook* de pré-commit

**Estado:** Aceite a 2026-11-11 pelo grupo (rascunho retroativo da auditoria de 2026-11-08, revisto com as decisões D-06 e D-08) · **Decisores:** o grupo, durante a implementação (registada em `docs/decisoes.md` como D5, I11, I41); a D-06 e a D-08 foram aprovadas pelo grupo a 2026-11-08

> **Nota de 2026-11-11:** O rascunho mantinha os binários do relatório no Git (opção C), sem decisão explícita. A D-06 escolheu a opção D, feita a 2026-11-10: o PDF e o DOCX saíram do índice e estão na *release* `v0.1-relatorio-provisorio`. A D-08 juntou o *hook* de pré-commit, que impede a entrada de dados e de ficheiros grandes.

> **Emenda de 2026-12-11 (verificação final; ADR-0022):** a fonte do relatório passou a Typst, em `docs/relatorio/`. O PDF é gerado em `docs/relatorio/build/` (fora do Git) e vai para a *release* v1.0; já não há DOCX nem a montagem em Markdown. As quatro fontes Carlito (`docs/relatorio/fonts/`) e o logótipo do modelo do docente (`docs/relatorio/images/uminho.png`) entram no Git como exceção, por serem pequenos e necessários à compilação. As figuras continuam no Git. As referências às «fontes em Markdown» e ao DOCX, na opção D, na decisão, no «Como explicar ao professor» e nas perguntas do júri, leem-se com esta emenda.

> **Emenda de 2026-12-10 (auditoria final; LING-06):** «anonimizados» passa a «pseudonimizados», como no cap. 2 e no Anexo A do relatório: o identificador do cliente é um pseudónimo, não uma anonimização completa (RGPD, considerando 26).

> **Emenda de 2026-12-15 (programa de excelência; RC8, item C05, parte técnica):** nenhum ADR tratava a proteção de dados; fica registada aqui, por ser o ADR dos dados fora do Git. O comando `python -m src.utils.eliminar_titular` apaga um titular (`--cliente-id` do Visuelle 2.0 ou `--user-id` da Amazon) da origem, da `raw`, da `stg` (que guarda o último incremento entre execuções), de `dw.fact_compra`, da quarentena e do MongoDB. Por omissão só simula; as bases vêm sempre da linha de comandos, e o comando recusa apagar numa base principal (as do `.env` e as de demonstração), salvo com `--permitir-base-principal` além de `--executar`. Antes de escrever, lê todas as bases indicadas: se alguma falhar, não altera nada. Como a aterragem é imutável (D5), uma reimportação traria o titular de volta: por isso o pedido fica numa **lista de supressão** (`SUPRESSAO_FICHEIRO`, por omissão `data/privado/supressao_titulares.csv`), fora do Git como os dados brutos, só com o tipo, o identificador e a data. O `importar_origem`, o `importar_reviews` e a extração do ETL aplicam-na. O identificador não fica em `ctl.execucao` nem em `ctl.erro`. A exceção da lista fechada dos clientes anómalos no código (ADR-0013) mantém-se: eliminar um deles obriga a editar `CLIENTES_ANOMALOS`, e o histórico do Git continua a ter o pseudónimo (o comando avisa). Os agregados são listados para recalcular, mas não são recalculados. Um restauro de uma cópia de segurança (ADR-0024) traz o titular de volta: depois de restaurar, volta a correr-se a eliminação para cada entrada da lista. Testado só em bases temporárias (`tests/test_protecao_dados.py`, 6 testes de integração; `tests/unitarios/test_lista_supressao.py` e `test_eliminar_titular.py`, vistos primeiro a falhar). Não foi aplicado ao sistema académico, porque mudaria os números publicados e as reconciliações dos testes. O RC8 continua **parcial**: a base jurídica, os prazos de conservação e a resposta aos titulares são decisões da organização.
> - **P (júri):** Porque não apagaram um cliente no DW principal para o demonstrar? — **R:** Porque mudaria os números publicados e as reconciliações origem↔DW. A demonstração é o teste: numa origem e num DW temporários, o titular desaparece de todas as camadas e não volta depois de uma reimportação a partir dos ficheiros originais.
> - **P (júri):** O comando consegue apagar no DW principal? — **R:** Só com `--executar` e `--permitir-base-principal`; sem esta opção recusa, e foi testado só em bases temporárias.

> **Emenda de 2026-12-19 (revisão de publicação; E21):** três frases afirmavam condições do Visuelle 2.0 que nenhuma fonte oficial indica. A página, o formulário e o artigo não indicam licença nem termos de utilização dos dados; o código e a versão arXiv do artigo têm a licença CC BY-NC-SA 4.0, sem dizerem se esta cobre os dados; e o artigo diz só que a empresa partilhou parte dos dados «for research and innovation purposes» (Skenderi et al., 2022). Na opção A, «cumpre os termos» passou a «não redistribui os dados»; na opção B, «o que os termos não permitem» passou a «sem licença que o permita»; em «Como explicar ao professor», «distribuídos só para investigação» passou a «não têm uma licença declarada que permita redistribuí-los». A decisão não muda: sem licença declarada para os dados, não há permissão para os redistribuir. O Contexto («distribuído para investigação») fica, porque o artigo o apoia. A verificação está em `data/sources/README.md` e em `docs/auditoria/2026-12-19-revisao-publicacao.md`.

## Contexto

O Visuelle 2.0 é distribuído para investigação, através de um formulário, sem licença explícita de redistribuição. O Amazon Reviews 2023 é público, mas também não é nosso. O `CLAUDE.md` proíbe versionar dados brutos, mesmo no histórico. Os CSV do Visuelle ocupam ≈ 155 MB e os dois ficheiros da Amazon ≈ 517 MB comprimidos. O relatório provisório (PDF e DOCX, ≈ 21 MB) estava versionado, e cada regeneração acrescentaria dezenas de MB incompressíveis ao histórico.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Dados numa pasta externa (`DADOS_ORIGEM_DIR`, `DADOS_REVIEWS_DIR`), nunca copiados; manifesto SHA-256 versionado e verificado** — *escolhida para os dados* | não redistribui os dados e cumpre o `CLAUDE.md`; integridade verificável | cada pessoa tem de obter os dados e configurar o caminho |
| B. Dados no Git LFS | clone completo num passo | redistribui os dados sem licença que o permita (não há licença declarada para os dados) |
| C. Binários do relatório no Git (estado inicial) | tudo num sítio | o histórico cresce a cada versão do relatório |
| **D. Binários do relatório numa *release* do GitHub; no Git ficam as fontes (Markdown até 11/12/2026, Typst depois) e as figuras** — *escolhida para os binários* (D-06) | repositório leve; cada versão entregue fica identificada | um passo extra para obter o PDF |
| E. D + reescrever o histórico para retirar os binários antigos | pacote do repositório mais pequeno | obriga a um *push* forçado e a refazer os clones; ganho pequeno (o pacote tem 31,7 MiB) |
| Não fazer | — | perde-se a verificação de integridade e o histórico continua a crescer |

## Decisão e trade-off

A para os dados e D para os binários, com o histórico intacto (E rejeitada). A conformidade e a integridade pesaram mais do que a conveniência, e o repositório fica leve sem reescrever o que já foi partilhado.

Duas barreiras evitam que o problema volte:
- o `.gitignore` ignora:
  - tudo em `data/`, exceto os README, os manifestos e os `.gitkeep`;
  - os arquivos comprimidos e o Parquet;
  - os PDF do relatório (e os DOCX da antiga montagem em Markdown);
- o *hook* de pré-commit (`.githooks/pre-commit`, que chama `src/utils/antes_do_commit.py`; D-08) recusa ficheiros com mais de 5 MB e caminhos de dados (`data/`, `visuelle2/`, `amazon_reviews_2023/`), mesmo forçados com `git add -f`; desde 2026-12-19 recusa também ficheiros de texto com o caminho da pasta pessoal de quem faz o commit (revisão de publicação, `docs/auditoria/2026-12-19-revisao-publicacao.md`).

## Consequências

- **Mais fácil:**
  - provar que os dados não foram alterados: `python -m src.utils.integridade verificar` para o Visuelle; para as reviews, o manifesto é verificado por `importar_reviews` e por `verificar_fase9`;
  - manter o repositório leve.
- **Mais difícil:** reproduzir exige dois passos (o clone e os dados); o PDF obtém-se na *release*.
- **Dívida aceite:**
  - o histórico guarda os binários antigos (pacote de 31,7 MiB);
  - as figuras PNG do relatório (24 ficheiros, ≈ 12 MB) continuam no Git, porque são fontes do relatório;
  - o *hook* só atua nos clones onde foi ativado (`git config core.hooksPath .githooks`), e a CI não repete esta verificação.

## Validação

- `python -m src.utils.integridade verificar`: os 5 CSV iguais ao manifesto (na auditoria e antes de cada fase).
- `git ls-files data` mostra só os README, os manifestos e os `.gitkeep`. O inventário da auditoria não encontrou dados brutos no histórico.
- `tests/unitarios/test_antes_do_commit.py` verifica as regras do *hook* com casos sintéticos.
- `gh release view v0.1-relatorio-provisorio` mostra o PDF e o DOCX do relatório provisório.

## Como explicar ao professor

Os dados do Visuelle não têm uma licença declarada que permita redistribuí-los (a empresa partilhou-os para investigação e inovação) e os da Amazon também não são nossos, por isso nenhum entra no repositório. Cada pessoa descarrega-os e o sistema verifica, com uma impressão digital SHA-256 de cada ficheiro, que são exatamente os mesmos; isto também prova que nunca alterámos os originais. O PDF do relatório fica numa *release* do GitHub; no Git fica a fonte em Typst, com as fontes tipográficas e o logótipo necessários à compilação (ADR-0022). Um *hook* de pré-commit recusa ficheiros grandes e caminhos de dados antes de chegarem ao Git.

## Perguntas prováveis do júri

- **P:** Como sabem que todos usam os mesmos dados?
  - **R:** O manifesto SHA-256 é verificado antes de cada fase, e os testes falham se um ficheiro mudar.
- **P:** O PDF do relatório está no Git?
  - **R:** Não: está numa *release* do GitHub. No Git ficam a fonte em Typst, as figuras, as fontes Carlito e o logótipo do modelo.
- **P:** Porque não apagaram os binários antigos do histórico?
  - **R:** Reescrever o histórico obriga a um *push* forçado e a refazer todos os clones, para ganhar pouco: o pacote tem 31,7 MiB.
- **P:** Há dados pessoais no repositório?
  - **R:** Não há dados brutos: só resultados agregados e os manifestos. A única exceção é a lista fechada de 3 identificadores pseudonimizados de clientes anómalos, no código do ETL (ADR-0013).

## Gatilhos de revisão

- Uma nova versão de um dos datasets.
- Uma mudança nos termos de utilização.
- A versão final do relatório, que vai para a *release* `v1.0`.

## Referências

`data/sources/README.md`; `data/sources/manifesto_sha256.csv`; `data/sources/manifesto_reviews_sha256.csv`; `src/utils/integridade.py`; `.gitignore`; `.githooks/pre-commit`; `src/utils/antes_do_commit.py`; ADR-0013; ADR-0016; `docs/decisoes.md` (D5, I11, I41).
