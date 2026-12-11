# ADR-0022 — Relatório em Typst com o modelo do docente

**Estado:** Aceite a 2026-12-10 por Diogo Borges (plano da auditoria final, Bloco 4); registado a 2026-12-11 · **Decisores:** Diogo Borges · **Substitui:** a montagem provisória do relatório em `docs/relatorio/montagem/` (Markdown → HTML → PDF e DOCX)

## Contexto

Até à auditoria final, o relatório vivia em Markdown: um ficheiro por capítulo e por anexo (`docs/relatorio/cap*.md`, `anexos/*.md`). Os scripts de `montagem/` juntavam tudo num Markdown único e geravam um PDF com o Chromium e um DOCX com o pandoc. Os números das tabelas, das figuras e das secções eram escritos à mão («Tabela 4.3», «secção 7.2»). A auditoria final mostrou o custo disso: remissões desatualizadas depois de cada renumeração e 110 legendas sem ligação ao texto que as cita.

> **Emenda de 2026-12-11 (verificação final; CRI-04):** o grupo confirmou que o modelo é o do docente. Onde a versão anterior deste ADR dizia «modelo do grupo», lê-se «modelo do docente».

Faltava o modelo do docente. O modelo chegou como um projeto Typst em typst.app, partilhado no grupo:
- `main.typ`: capa com os 5 membros, Resumo, índices e listas;
- `template.typ`: A4, Calibri/Carlito 10 pt, títulos «1.», anexos como `figure(kind: "attachment")`;
- `cover.typ`: as duas páginas de capa;
- `fonts/`: Carlito;
- `images/uminho.png`.

O enunciado não impõe formato nem limite de páginas. A entrega é um PDF por e-mail até 20/12/2026.

## Opções consideradas

| Opção | Prós | Contras |
|---|---|---|
| **A. Typst no repositório, com o modelo do docente intacto e regras próprias à parte** (*escolhida*) | uma só fonte, versionada e revista como o código; numeração, remissões e listas automáticas; compila em segundos sem dependências pesadas; o mesmo projeto abre na web (zip) | uma conversão inicial (≈ 5 400 linhas de Markdown); o grupo tem de aprender a sintaxe Typst |
| B. Manter o Markdown e a montagem com pandoc e Chromium; copiar o texto para o projeto web no fim | nada a converter agora | duas fontes por sincronizar até ao fim; números à mão; a montagem depende do Playwright e do `pdftotext` |
| C. LaTeX | maduro, muito usado em relatórios académicos | o modelo do docente é Typst; compilação mais lenta e pesada; ninguém no grupo o propôs |
| Não fazer (entregar o PDF da montagem antiga) | zero esforço | não usa o modelo do docente; mantém as remissões à mão |

## Decisão e trade-off

Opção A.
- **Modelo:** `main.typ`, `template.typ` e `cover.typ` foram copiados byte a byte do projeto web para `docs/relatorio/` e ficaram num commit próprio, sem alterações. `template.typ` e `cover.typ` nunca se alteram. Em `main.typ` só se acrescentam os `#include` dos capítulos e dos anexos, as regras próprias e o Abstract e a lista de siglas que vêm do relatório.
- **Regras próprias:** ficam em `docs/relatorio/zaza.typ`:
  - numeração por capítulo («Tabela 4.3», «Figura 7.2») e por letra nos anexos («Tabela G.3»);
  - «Capítulo» e «secção» nas remissões;
  - tabelas que quebram de página, com a legenda por cima;
  - anexos largos em paisagem;
  - legendas curtas nas listas.
- **Conversão:** feita uma única vez por `src/utils/relatorio_conversao.py` (pandoc mais pós-processamento em Python). Os números escritos à mão passam a rótulos (`<cap-4>`, `<sec-4-1>`, `<tab-4-3>`, `<fig-3-1>`, `<anexo-g>`) e as remissões a `#ref`. A partir daí, a fonte é o Typst e o Markdown antigo sai no fim do Bloco 4.
- **Compilação e verificação:** `python -m src.utils.relatorio`, com quatro comandos:
  - `compilar`;
  - `verificar`: avisos, remissões, citações, regras de escrita, glifos, páginas, tamanho e binários do modelo;
  - `empacotar`: o zip para um projeto web novo;
  - `comparar-web`.
- **Versões e identificação do modelo:**
  - Typst 0.15.1, a mesma versão da web.
  - SHA-256 e CRC32 dos ficheiros tal como vieram do projeto web:

| Ficheiro | SHA-256 | CRC32 |
|---|---|---|
| `main.typ` | `e2041dea64326ac70b3de6a48ce3e654b5c0695c125c89018746e4ea513b6785` | `274af0e9` |
| `cover.typ` | `5cde38216c4dbf7adc2128764691fe6014f31db0723ab28f74eca128124c9ba9` | `e9cb87ed` |
| `template.typ` | `189030ec58a457ba1b8cc8aff839571262c431f614569c35ab16e675c4f37304` | `c3c1843f` |
| `fonts/Carlito-Regular.ttf` | `f6418f708baede9789daef5d458c0f53d2a888af9820e8062934e504fedc6595` | `b2f923b3` |
| `fonts/Carlito-Bold.ttf` | `bb5d20f79b82599ec72983597437373a80f2d2085fa91fc144fd74e876a594db` | `05e45174` |
| `fonts/Carlito-Italic.ttf` | `0b019225e58d702bfedcbd35c21696769f8ee115cb6343f84c2f240312450d1c` | `0b3f17de` |
| `fonts/Carlito-BoldItalic.ttf` | `b32928186c119599e03ca6a1ffc680fdcb7fac95772f4b95d989cf6cd3861517` | `c2401a81` |
| `images/uminho.png` | `a7aa28e1dd229b49c01fb1e415bedd452f665bca230fa32f009aa76d0ed8e9b1` | `49a3054e` |

  Os CRC32 das fontes vêm da listagem do zip do projeto web. O zip (`ESD.zip`) chegou a esta máquina a 11/12/2026:
  - os CRC32 das quatro fontes coincidem com os da listagem;
  - os três `.typ` coincidem byte a byte com as cópias de 10/12.

  Nessa data, as fontes e o logótipo entraram no repositório, e o `verificar` passou a conferir também o CRC32 do logótipo. Antes disso, o `compilar` usava um logótipo substituto, só na pasta `build/` (fora do Git).

  Com os binários presentes, o `verificar` compila só com as fontes do modelo (`--ignore-system-fonts`), como na web. O `template.typ` pede a Calibri antes da Carlito, e o Typst avisa que a Calibri não existe. O aviso é do modelo, que não se altera, e a Carlito tem as mesmas métricas da Calibri. Por isso, o `verificar` não conta esse aviso, e só esse: o do `template.typ` sobre a Calibri, numa compilação só com as fontes do modelo. Há um teste unitário para esta regra.

**Trade-off:** pagamos uma conversão inicial e uma sintaxe nova para ter uma só fonte com numeração automática. As remissões passam a ser verificadas pelo compilador, que falha se uma apontar para um rótulo que não existe.

## Consequências

- **Mais fácil:**
  - renumerar e mover tabelas e secções sem rever o texto à mão;
  - rever o relatório como código (diffs pequenos, PR, CI);
  - gerar o PDF final em segundos;
  - levar o projeto para a web com um zip.
- **Mais difícil:**
  - quem editar o relatório tem de escrever Typst;
  - as tabelas do pandoc ficam com colunas automáticas, e algumas precisam de larguras ajustadas à mão.
- **Dívida aceite:**
  - as secções de nível 3 dos capítulos não são numeradas, por opção (`zaza.typ`: só os níveis 1 e 2 têm número); só os anexos mantêm a numeração escrita no título (A.1, …);
  - o Abstract e a lista de siglas, que vinham do relatório antigo, foram revistos a 11/12/2026 (commits 0357c42 e 581c57d).

## Validação

- `tests/unitarios/test_relatorio_conversao.py` e `tests/unitarios/test_relatorio.py`: pré-processamento, títulos, legendas, remissões, carateres, citações, regras de escrita, leitura do `cmap` das fontes e CRC32 do modelo.
- `python -m src.utils.relatorio compilar` e `verificar`.
- Comparação do texto do PDF com o do Markdown por amostragem.
- PNG de páginas escolhidas (capa, tabela longa, figura, anexo).

## Como explicar ao professor

O relatório estava em Markdown, com os números das tabelas e das secções escritos à mão, e o modelo do docente chegou em Typst. Convertemos o texto uma única vez e passámos a escrever em Typst no repositório, com o modelo do docente intacto. A numeração e as remissões passaram a ser automáticas e o compilador recusa uma remissão sem destino. Um script verifica o que o compilador não vê: citações sem referência, palavras proibidas no nosso guia de escrita e carateres sem glifo na fonte do modelo.

## Perguntas prováveis do júri

- **P:** Porque não Word ou LaTeX? — **R:** O modelo do docente é Typst. O Word não se versiona bem, e o LaTeX não traria nada que o Typst não faça aqui, com uma compilação mais lenta.
- **P:** A conversão automática não alterou o conteúdo? — **R:** Foi verificada: o compilador resolve todas as remissões, os números das legendas foram validados contra a ordem do texto, e o texto do PDF foi comparado com o do Markdown por amostragem.
- **P:** Mexeram no modelo do docente? — **R:** Não. O `template.typ` e o `cover.typ` estão iguais aos da web, o que se confirma pelo CRC32 com `comparar-web`. As regras próprias estão noutro ficheiro.

## Gatilhos de revisão

Um modelo oficial do docente noutro formato; uma versão do Typst na web diferente da 0.15.1; o grupo deixar de conseguir editar Typst.

## Referências

Plano da auditoria final (Bloco 4) e achados REL1, REL2, RAST e LING em `docs/auditoria/2026-12-10-auditoria-final.md`; `docs/relatorio/zaza.typ`; `src/utils/relatorio_conversao.py`; `src/utils/relatorio.py`.
