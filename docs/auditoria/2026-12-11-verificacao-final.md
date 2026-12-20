# Verificação final — 11/12/2026

> Auditoria independente e só de leitura do sistema, do relatório e dos materiais da defesa, seguida das correções e da bateria final de testes. Foi pedida para 11/12/2026, antecipando a verificação prevista para 18–19/12. Sem nomes de pessoas nos achados.

## 1. Âmbito e método

- **Árvore verificada:** o topo da pilha de PR, o ramo `higiene-final` (PR #15), depois de juntar o `relatorio-typst` (merge `13b14d5`). As correções ficaram no mesmo ramo, em commits por tema (secção 5).
- **Base de demonstração:** reposta a partir do instantâneo `visuelle_dw_demo_inst`, com a data de referência 2019-10-28, a do roteiro (`python -m src.main_microlotes --estado`).
- **Revisores:** 12, um por dimensão. Cada um confrontou as afirmações com a fonte primária: código, SQL, CSV, ADR e consultas só de leitura ao DW (`SELECT` por `docker exec … psql`).

| # | Dimensão | Contra o quê |
|---|---|---|
| 1 | Resumo, conformidade, cap. 1–2 | enunciado, `enquadramento_5v.md`, ADR |
| 2 | Cap. 3 (plano, componentes, cronograma) | diário, ADR, `git log` |
| 3 | Cap. 4 (requisitos, perfis, integração no SI) | `rastreabilidade.md`, testes, Metabase |
| 4 | Cap. 5–6 (DW, ETL, MongoDB, qualidade, micro-lotes) | `src/etl`, `database/`, contagens no DW |
| 5 | Cap. 7 (tendências, deteção, previsão, Google Trends, robustez, reviews) | CSV dos resultados, `ml.*`, ADR-0010 e ADR-0021, pré-registos P-04 a P-07 |
| 6 | Cap. 8 (construção, validação, testes, ferramentas, ADR) | `tests/`, `pytest --collect-only`, CI, *hook* |
| 7 | Cap. 9–10 e coerência dos números-chave | todos os capítulos |
| 8 | Anexos A–I | geradores `gerar_anexo_*.py`, DW, CSV, README |
| 9 | Forma do PDF | páginas em PNG e folhas de contacto |
| 10 | Materiais da defesa | notas, perguntas, roteiro e texto das lâminas, contra o relatório e o DW |
| 11 | Documentação do repositório | README, ADR, glossário, documentos das fases, `ideias.md` |
| 12 | Código alterado desde a auditoria final | `git diff main...HEAD -- src tests database`, regras do `CLAUDE.md` |

- **Verificadores:** 12, um por dimensão, encadeados com o revisor. Repetiram a evidência de cada achado e deram um veredicto: confirmado, parcial ou rejeitado. A severidade final é a do verificador.
- **Crítico de completude:** no fim, um agente procurou o que as 12 dimensões não cobriam. Os seus achados têm o prefixo CRI.

## 2. Resultado

- **Achados:** os revisores registaram 130. A verificação confirmou 91, confirmou em parte 35 e rejeitou 4. O crítico juntou 6. Ficaram **132 achados**: nenhum alto, 20 médios, 84 baixos e 28 cosméticos.
- **Sem erros de dados nem de cálculo.** Nenhum achado muda um número do sistema. Os achados são de quatro tipos:
  - texto do relatório que diz mais, ou menos, do que os dados mostram (por exemplo, a vantagem de 2018 «nos 4 cortes», que é em média e em 3 de 4; o ETS «pior», quando os intervalos incluem o 0);
  - coerência entre documentos (remissões com a numeração antiga das tabelas, estados desatualizados na rastreabilidade e nas perguntas difíceis, ADR sem emenda depois do ADR-0022);
  - forma do PDF (tabelas partidas, números a quebrar, legendas, títulos separados do conteúdo);
  - 5 de código (D12-01 a D12-05), nenhum com efeito nos resultados.
- **Os médios mais relevantes:**
  - D05-03: a semana por omissão do dashboard 7 era justificada como «a de mais alertas em 2019», o que é falso nos dados atuais. Passou a ser a semana do último lote da demonstração dos micro-lotes, que é o que a escolha realmente segue.
  - D05-02, D07-01 a D07-04: afirmações do cap. 7, 9 e 10 mais fortes do que os resultados (ETS, sazonal com constante, momentum + Google Trends, vantagem de 2018). Foram reescritas com os números exatos, confirmados no DW.
  - D06-01 e D06-02: no cap. 8, a validação de 31/10 no ambiente de desenvolvimento e o estado do achado B4.
  - D10-01, D10-02 e D10-08: nas lâminas e nas respostas da defesa, os 14 dias de antecedência sem a ressalva «cortes de 2019», o caminho das imagens «no DW» e a reprodução «num computador limpo» (foi num clone limpo, no computador do grupo).
  - D11-03 a D11-05: a rastreabilidade, as remissões dos documentos e o ADR-0014 ainda descreviam o relatório em Markdown.
  - CRI-01 e CRI-02: a Figura 3.2 com os ficheiros errados e a frase provisória no fim da declaração do uso de IA.
- **Rejeitados (4):** D01-07, D01-08, D05-11 e D10-09. Em cada um, o verificador repetiu a consulta ou leu a fonte e o texto estava certo (lista no fim da secção 7).

## 3. Correções de código, com testes

Cada correção de código teve o teste visto primeiro a falhar e depois a passar.

- **D12-02** (`src/main_etl.py`): uma interrupção depois do `COMMIT` de uma etapa (por exemplo, Ctrl+C no registo) marcava como falhada uma carga já gravada. O registo do `COMMIT` e o resumo passaram para o bloco `else`, antes de `controlo.terminar_execucao`, nas 4 etapas. Teste novo: `test_interrupcao_depois_do_commit_nao_marca_falha`.
- **D12-03** (`src/utils/antes_do_commit.py`): o *hook* não corria os testes quando mudavam as fontes `.ttf`, o próprio `pre-commit`, o `.env.example`, o `template.typ` ou o `cover.typ`. Passou a correr, e o teste do *hook* foi alargado.
- **D12-05** (`src/utils/relatorio.py`, `comparar-web`): o logótipo não era comparado com o do projeto web. Passou a ser, pelo CRC32. Teste novo: `test_comparar_web_confere_o_logotipo`.
- **D12-04**: um teste com um nome que prometia mais do que verificava foi renomeado para o que verifica.
- **D12-01** (escala do Google Trends): o comentário da tabela no DW dizia que o índice era normalizado «por série». O script novo `17_comentario_google_trends.sql` corrige-o: a escala é uma constante por termo; em 80 dos 93 termos com dados o máximo é 100, e nos outros 13 está entre 27 e 98 (confirmado no DW). Pela regra ETL-09, nenhum script aplicado foi editado. O 17 entrou em `FICHEIROS_SQL` e foi aplicado com `criar_dw --atualizar` ao DW principal, à base de demonstração e ao seu instantâneo.

## 4. Bateria final

A bateria correu no computador do grupo (Windows, Docker Desktop, Python 3.14), um passo de cada vez, depois das correções. A bateria por omissão correu sobre o `3818ae8`; as restantes, sobre o `4fddc27`. Entre os dois só mudaram textos e a docstring de um teste.

| Passo | Resultado | Tempo |
|---|---|---|
| `pytest` (por omissão: sem `lento` nem `completo`; 434 testes) | **433 aprovados, 1 ignorado** | 30 min 19 s |
| `pytest -m completo` (5) | **5 aprovados** | 16 min 45 s |
| `pytest -m lento` (6; recria a `visuelle_origem`) | **6 aprovados** | 6 min 04 s |
| `pytest -m unitario` (249) | 248 aprovados, 1 ignorado | 59 s |
| `ruff check .` | sem erros | — |
| `verificar_fase4`, `5`, `6`, `7` e `9` (só de leitura) | 30/30, 18/18, 13/13, 13/13 e 14/14; 7 dashboards e 47 cartões com dados | 7 s, 7 s, 21 s, 249 s e 89 s |
| `python -m src.utils.relatorio verificar` | 9/9; 209 páginas; PDF com 11,4 MB | — |
| zip para o typst.app (`empacotar`), extraído numa pasta nova e compilado só com o que traz | 209 páginas; só o aviso da Calibri do modelo do docente | — |
| Base de demonstração (`python -m src.main_microlotes --estado`) | data de referência 2019-10-28 | — |

- **Total:** 445 testes recolhidos (`pytest --collect-only -m ""`); 444 aprovados e 1 ignorado. O ignorado é `tests/unitarios/test_relatorio_conversao.py:264`, que precisa do pandoc. O pandoc não está instalado neste computador e só serviu a conversão única do relatório de Markdown para Typst (ADR-0022); não faz parte do sistema.
- **Diferença para 10/12/2026 (401 testes):** mais 44 testes. São 41 das ferramentas do relatório, 2 de integração da Fase 7 (os números escritos nos dashboards 2 e 4 comparados com o DW; barras horizontais só com listas curtas) e 1 unitário do ETL (D12-02).
- **Tempos:** a bateria por omissão demorou 30 min, contra 48 min a 10/12/2026, com 44 testes a mais. Os tempos dependem da carga do computador; antes de cada passo pesado libertou-se a cache do WSL.
- **Contagens no relatório e nos documentos:** atualizadas com estes números no commit `c046c64` (D02-08, D06-03, D06-04). A execução de 10/12/2026 ficou como linha datada. Os Anexos E e I foram gerados de novo (D08-04, D08-05).

## 5. Commits

Todos no ramo `higiene-final` (PR #15), depois do merge `13b14d5`:

| Commit | Tema |
|---|---|
| `34c5f03` | código: janela depois do `COMMIT`, *hook* e `comparar-web` (D12-02 a D12-05) |
| `f2ce063` | script SQL 17 (comentário do Google Trends) e semana por omissão do dashboard 7 (D12-01, D05-03) |
| `6843faa` | Resumo, Abstract, conformidade e cap. 1–3 |
| `0550d1c` | forma do PDF e cap. 4 |
| `7c797c1` | cap. 5 e 6 |
| `3af28fe` | cap. 7 e documentos das fases |
| `dd5e2ff` | cap. 8 a 10 |
| `4c70e37` | Anexos A, B, D, F e índice |
| `3de6d6b` | rastreabilidade e materiais da defesa |
| `c2952f2` | README, ADR e documentação |
| `665abea` | 17 scripts SQL e código em linha nos Anexos E e H |
| `3818ae8` | WAPE no feminino nos documentos |
| `4fddc27` | o modelo do relatório é o do docente (CRI-04) |
| `c046c64` | contagens da bateria final; Anexos E e I gerados de novo |

O commit deste registo junta-lhe a entrada do diário.

As lâminas (`ZAZA-apresentacao.pptx`) e o vídeo do plano B ficam fora do Git:

- as lâminas foram geradas de novo com `gerar_laminas.ps1`, primeiro para os achados D10-01, D10-12 e D10-14 e depois para as contagens finais (lâminas 4 e 7: 445 testes, 444 aprovados);
- no vídeo do plano B, o segmento do acesso por perfil foi gravado de novo, para mostrar o texto corrigido do dashboard 7 (D05-03); o vídeo continua com 3 min 18 s.

Os ficheiros anteriores ficaram guardados.

## 6. O que fica por decidir ou fazer

Nenhum achado ficou por decidir. O único que dependia do grupo, CRI-04 (a origem do modelo do relatório), foi respondido a 11/12/2026: o modelo é o do docente. A tabela de conformidade passou a cobrir o §3 do enunciado.

Fica para o grupo:

- o número do grupo na Tabela 3.1 (cap. 3);
- os ensaios cronometrados da apresentação e a confirmação do formato com o docente;
- os *merges* dos PR #11 a #15 para o `main` e as etiquetas `v0.9` e `v1.0`, quando forem pedidos;
- o envio do relatório por e-mail até 20/12/2026, 24h00 (o PDF tem 11,4 MB, abaixo do limite de 15 MB).

Limitação que se mantém, já declarada no relatório: a reprodução completa noutra máquina, por outra pessoa (RM1). A de 08/11/2026 foi num clone limpo, no computador do grupo.

## 7. Estado de cada achado

Ordenados por severidade e depois por identificador. «Corrigido» indica o commit; «lâminas» indica uma correção no ficheiro das lâminas, fora do Git.

| Id | Severidade | Veredicto | Onde | Achado | Estado |
|---|---|---|---|---|---|
| CRI-01 | médio | confirmado | `docs/relatorio/figuras/fig3_2_arquitetura_global.typ:15` | Na Figura 3.2 (arquitetura global, p. 39 do PDF), a caixa dos «4 CSV internos do Visuelle 2.0» enumera «talões, clientes, descontos e reposições». | corrigido (6843faa) |
| CRI-02 | médio | confirmado | `docs/relatorio/capitulos/cap3.typ:124` | A declaração do uso de IA termina com uma frase provisória: «A forma final desta declaração seguirá as regras da unidade curricular e as orientações do docente.» No relatório entregue, isto lê-se… | corrigido (6843faa) |
| D01-01 | médio | confirmado | `docs/relatorio/capitulos/conformidade.typ:17` | Na coluna Estado, a tabela de conformidade diz que «o texto livre das reviews só é tratado por pesquisa de termos». | corrigido (6843faa, 7c797c1, dd5e2ff) |
| D02-01 | médio | confirmado | `docs/relatorio/capitulos/cap3.typ:228` | A justificação do MongoDB no cap. 3 não é a do ADR. | corrigido (6843faa) |
| D02-02 | médio | confirmado | `docs/relatorio/figuras/fig3_1_cronograma.csv:11` | Contradição interna: a Figura 3.1 chama «Auditoria inicial externa» à auditoria de 07–08/11, e o texto do mesmo capítulo diz que nenhuma das auditorias foi feita por uma entidade externa. | corrigido (6843faa) |
| D03-02 | médio | confirmado | `docs/rastreabilidade.md:33` | Os estados das exigências 1.10 e 1.11, tratadas no cap. 4, estão desatualizados. | corrigido (3de6d6b) |
| D05-02 | médio | confirmado | `docs/relatorio/capitulos/cap7.typ:265` | O texto diz que o ETS se aplica «em cerca de metade das linhas de categoria e cor». | corrigido (3af28fe) |
| D05-03 | médio | confirmado | `docs/relatorio/capitulos/cap7.typ:727` | «A semana por omissão é 2019-10-28, a de mais alertas de produtos em 2019» é falso nos dados atuais, por qualquer das três medidas: alertas emitidos, alertas ativos e produtos em alerta por loja. | corrigido (f2ce063) |
| D06-01 | médio | confirmado | `docs/relatorio/capitulos/cap8.typ:258` | A Tabela 8.9 atribui ao ambiente de desenvolvimento, a 31/10/2026, «201 aprovados (exceto o teste dos contentores…)» na bateria por omissão. | corrigido (dd5e2ff) |
| D06-02 | médio | confirmado | `docs/relatorio/capitulos/cap8.typ:298` | O texto diz que o B4 da auditoria da Fase 8 (barras com «Outros») «ficou como estava». | corrigido (dd5e2ff) |
| D08-01 | médio | confirmado | `docs/relatorio/anexos/B.typ:79` | O B.2 diz que os 8 termos ambíguos «ficam de fora, como no Google Trends», mas no Google Trends não ficam de fora: são carregados no facto e usados nos modelos com Google Trends. | corrigido (7c797c1) |
| D08-02 | médio | confirmado | `docs/relatorio/anexos/B.typ:12` | O B.1 diz que «a origem e o MongoDB contêm todo o histórico dos ficheiros», mas o MongoDB só tem a janela [31/10/2016, 24/02/2020). | corrigido (4c70e37) |
| D10-01 | médio | confirmado | lâminas (texto extraído) | As lâminas 1 e 6 dão os «14 dias de antecedência» como propriedade do sistema, sem dizer que são só dos cortes de 2019. | lâminas (fora do Git), 11/12 |
| D10-02 | médio | confirmado | `docs/apresentacao/perguntas-dificeis.md:231` | A pergunta 40 afirma que «o caminho de cada imagem fica no DW». | corrigido (3de6d6b, c2952f2) |
| D10-05 | médio | confirmado | `docs/apresentacao/notas.md:186` | As remissões para tabelas do cap. 4 (e uma do cap. 8) seguem a numeração das etiquetas Typst antigas, não a do PDF, e mandam o júri para tabelas erradas. | corrigido (3de6d6b) |
| D10-08 | médio | confirmado | `docs/apresentacao/roteiro-demo.md:97` | A mensagem-chave 1 diz que o sistema «foi verificado num computador limpo». | corrigido (3de6d6b) |
| D11-01 | médio | parcial | `README.md:17` | O estado do README descreve uma fase já terminada: diz que a Fase 8 está «em curso», que as correções da auditoria final «estão a ser aplicadas por blocos» e que o relatório «está a ser passado» para… | corrigido (c2952f2) |
| D11-03 | médio | confirmado | `docs/rastreabilidade.md:24` | A coluna «Estado e o que falta» ainda descreve o relatório em Markdown anterior ao Typst. | corrigido (3de6d6b) |
| D11-04 | médio | confirmado | `docs/decisoes/ADR-0020-vista-loja-e-perfis-metabase.md:56` | Vários documentos do repositório remetem para tabelas e secções pela numeração do relatório antigo, em Markdown. | corrigido (c2952f2) |
| D11-05 | médio | confirmado | `docs/decisoes/ADR-0014-dados-e-binarios-fora-do-git.md:62` | O ADR-0014 não foi revisto depois do ADR-0022 e contradiz-o. | corrigido (c2952f2) |
| CRI-03 | baixo | confirmado | `docs/relatorio/capitulos/cap6.typ:405` | A precisão de 96% da correspondência foi medida a 10/11/2026, com o filtro anterior à recarga de 10/12, e não voltou a ser medida. | corrigido (7c797c1) |
| CRI-04 | baixo | confirmado | `docs/relatorio/capitulos/conformidade.typ:7` | A tabela de conformidade diz ligar «cada exigência do enunciado», mas omite o §3, que pede um relatório técnico «de acordo com o modelo fornecido pelo docente», e o §4 (entrega). | corrigido (6843faa, 4fddc27) |
| CRI-05 | baixo | confirmado | `docs/relatorio/capitulos/cap1.typ:183` | A Tabela 1.5 (cenários de decisão) usa os códigos C1–C5 para os cenários: C1 é o planeamento com o alerta do M2. | corrigido (6843faa) |
| D01-02 | baixo | confirmado | `docs/relatorio/capitulos/conformidade.typ:20` | A linha das séries temporais diz que «o ETS e o horizonte de 8 semanas não acrescentam valor». | corrigido (6843faa) |
| D01-03 | baixo | parcial | `docs/relatorio/main.typ:42` | O Resumo diz que a vantagem do M2 sobre o M0 na WAPE «repete-se em quatro cortes de 2018». | corrigido (6843faa) |
| D01-04 | baixo | parcial | `docs/relatorio/capitulos/cap1.typ:242` | O texto diz, sem qualificação, que a vantagem do M2 sobre a regra sem modelo «não é clara» e apresenta-o como um resultado global; os cap. 1 e 2 dizem ainda que, em 2018, o M2 não bate a regra. | corrigido (6843faa) |
| D01-05 | baixo | parcial | `docs/relatorio/main.typ:42` | O Resumo (e o Abstract, abstract.typ:11) dá a precisão dos alertas («acertam em 33,1% dos casos») sem dizer o período, logo a seguir à oração sobre 2018. | corrigido (6843faa) |
| D01-06 | baixo | confirmado | `docs/relatorio/capitulos/cap2.typ:167` | A frase «o tratamento é feito na União Europeia (artigo 3.º, n.º 1)» invoca o critério errado. | corrigido (6843faa) |
| D02-03 | baixo | parcial | `docs/relatorio/capitulos/cap3.typ:308` | A linha «Reprodutibilidade de ponta a ponta» da Tabela 3.8 (estado a 10/12) tem dois problemas: - diz que a cadeia reproduzida a 31/10 ficou «igual ao DW principal», mas a comparação foi feita com o… | corrigido (6843faa) |
| D02-04 | baixo | confirmado | `docs/relatorio/capitulos/cap3.typ:198` | O calendário de fecho está desatualizado face ao estado de 11/12 que a Figura 3.1 declara. | corrigido (6843faa) |
| D02-05 | baixo | confirmado | `docs/relatorio/capitulos/cap3.typ:201` | A data de envio do relatório não bate entre documentos: o cap. 3 prevê o envio a 20/12, e a rastreabilidade diz «envio planeado para 19/12». | corrigido (6843faa) |
| D02-06 | baixo | confirmado | `docs/relatorio/capitulos/cap3.typ:150` | O texto e a nota da Figura 3.1 dizem que as atividades de preparação (incluindo a proposta técnica) aconteceram antes de 30/10/2026 e que as suas datas não ficaram registadas. | corrigido (6843faa) |
| D02-07 | baixo | parcial | `docs/relatorio/capitulos/cap3.typ:183` | Na Tabela 3.4, a linha da Fase 7 dá números da validação feita depois da auditoria da Fase 8 (32 testes e 12/12), e não os da conclusão da fase. | corrigido (6843faa) |
| D02-08 | baixo | confirmado | `docs/relatorio/capitulos/cap3.typ:192` | A contagem «A 11/12/2026, o repositório tem 441 testes… 39 deles da ferramenta do relatório» já não corresponde ao repositório: hoje há 443, e 40 são da ferramenta do relatório. | corrigido (c046c64) |
| D03-01 | baixo | parcial | `docs/rastreabilidade.md:9` | O documento de rastreabilidade remete para números de tabela do cap. 4 que no PDF final pertencem a outras tabelas. | corrigido (3de6d6b) |
| D03-03 | baixo | parcial | `docs/relatorio/capitulos/cap4.typ:61` | A remissão «o catálogo de fontes e os acordos de integração, à secção 4.9» está errada. | corrigido (0550d1c) |
| D03-04 | baixo | confirmado | `docs/relatorio/figuras/fig4_1_si_zaza.typ:16` | A Figura 4.1 contradiz a Tabela 4.14 em dois pontos. | corrigido (0550d1c) |
| D03-05 | baixo | parcial | `docs/relatorio/capitulos/cap4.typ:291` | A matriz perfil × processo (Tabela 4.11) não associa perfis que o plano por processo (Tabela 4.2) dá como envolvidos: o planeamento na integração, o gestor de categoria na transformação e a direção… | corrigido (0550d1c) |
| D03-06 | baixo | confirmado | `docs/relatorio/capitulos/cap4.typ:365` | A frase «Todos os fluxos implementados são lotes por pull» (e, na Tabela 4.4, «todos os fluxos implementados são lotes semanais por pull») contradiz a própria Tabela 4.14. | corrigido (0550d1c) |
| D03-07 | baixo | parcial | `src/metabase/dashboards.py:261` | O comentário de PERFIS (que cap4.typ:322 indica como o sítio da regra de acesso) e a docstring do teste de acesso remetem para a «Tabela 4.3» e a «Tabela 4.10», números de uma versão antiga. | corrigido (f2ce063, 3de6d6b, c2952f2) |
| D04-01 | baixo | parcial | `docs/relatorio/capitulos/cap6.typ:357` | Os «290 MB de ficheiros comprimidos» que se evitam reler (cap6.typ:357 e cap5.typ:182) são só o ficheiro das reviews. | corrigido (7c797c1) |
| D04-02 | baixo | confirmado | `docs/relatorio/capitulos/cap6.typ:400` | O texto diz que a segunda extração das reviews deixada na raw ocupa «cerca de 269 MB» (cap6.typ:400 e cap5.typ:244). | corrigido (7c797c1) |
| D04-03 | baixo | confirmado | `docs/relatorio/capitulos/cap6.typ:403` | O relatório atribui ao verificar_fase9 a confirmação de que «a raw coincide com o MongoDB semana a semana» (cap6.typ:403, cap5.typ:464). | corrigido (7c797c1) |
| D04-04 | baixo | confirmado | `docs/relatorio/capitulos/cap5.typ:98` | A sobreposição «82,6% (1 323 817 em 1 602 091)» exclui os três clientes anómalos (Q05), mas o texto não o diz. | corrigido (7c797c1) |
| D04-05 | baixo | confirmado | `docs/relatorio/capitulos/cap5.typ:200` | A tabela do desenho do MongoDB afirma «credenciais só no .env». | corrigido (7c797c1) |
| D04-06 | baixo | confirmado | `docs/relatorio/capitulos/cap5.typ:196` | O texto diz que o índice em reviews.parent_asin serve para «junta[r] as reviews aos produtos». | corrigido (7c797c1) |
| D04-07 | baixo | parcial | `docs/relatorio/capitulos/cap6.typ:41` | A Tabela 6.1 atribui às transformações puras as regras Q01–Q13. | corrigido (7c797c1) |
| D04-08 | baixo | confirmado | `docs/relatorio/capitulos/cap5.typ:234` | A Tabela 5.5 põe os «lançamentos» entre os incrementos da raw. | corrigido (7c797c1) |
| D04-09 | baixo | confirmado | `docs/relatorio/capitulos/cap6.typ:130` | O texto apresenta o código de saída 2 como o que distingue uma recusa (sem escrita, nem em ctl.execucao) de uma falha. | corrigido (7c797c1) |
| D04-10 | baixo | confirmado | `docs/relatorio/capitulos/cap6.typ:554` | A frase «nenhuma execução do DW do grupo terminou em falha» descreve o estado à data da auditoria. | corrigido (7c797c1) |
| D04-11 | baixo | confirmado | `docs/relatorio/capitulos/cap5.typ:411` | A lista de vistas separa vw_avaliacao_modelo de «Sete vistas para os dashboards». | corrigido (7c797c1) |
| D04-12 | baixo | parcial | `docs/relatorio/capitulos/cap6.typ:568` | A Tabela 6.17 descreve o teste de equivalência das reviews como «4 cargas incrementais = 1 carga única, em blocos de 1 semana». | corrigido (7c797c1) |
| D05-01 | baixo | parcial | `docs/relatorio/capitulos/cap7.typ:578` | O texto diz que, em 2018, ordenar pelos talões D1–14 põe mais produtos no top-10% real do que o M2 «nos 4 cortes». | corrigido (3af28fe) |
| D05-04 | baixo | confirmado | `docs/relatorio/capitulos/cap7.typ:483` | Os «14 dias» de antecedência do M2 dependem de uma diferença de 0,00004. | corrigido (3af28fe) |
| D05-05 | baixo | confirmado | `docs/relatorio/capitulos/cap7.typ:659` | A descida do ganho ao juntar as reviews ao momentum vai de 0,002 a 0,027, não de 0,003 a 0,027. | corrigido (3af28fe) |
| D05-06 | baixo | confirmado | `docs/relatorio/capitulos/cap7.typ:298` | «O sazonal ingénuo com constante nunca melhora o puro» não é exato. | corrigido (3af28fe) |
| D05-07 | baixo | confirmado | `docs/relatorio/capitulos/cap7.typ:607` | Na Tabela 7.21, «momentum + Google Trends vs momentum: ganho máximo de 0,001; piora a cor a 4 e 8 semanas» omite que a cor também piora a 1 semana (−0,015, perda comparável às de 4 e 8 semanas). | corrigido (3af28fe) |
| D05-08 | baixo | confirmado | `docs/relatorio/capitulos/cap7.typ:819` | Os alertas por atributo atribuídos à «semana de 2019-10-28» (miniskirt e frise em queda, satin cotton em subida) são, na verdade, da semana de 2019-10-21: é a última semana terminada na referência… | corrigido (3af28fe) |
| D05-09 | baixo | confirmado | `docs/relatorio/capitulos/cap7.typ:812` | Na Tabela 7.26, a linha «Total» não é a soma dos passos e a tabela não o explica. | corrigido (3af28fe) |
| D05-10 | baixo | confirmado | `docs/relatorio/capitulos/cap7.typ:33` | A legenda e a caixa da Figura 7.1 dizem que o esquema ml fica «fora do Metabase» e que os resultados das tabelas ml estão só no relatório. | corrigido (3af28fe) |
| D06-03 | baixo | confirmado | `docs/relatorio/capitulos/cap8.typ:170` | As Tabelas 8.6 e 8.7 e o texto à volta dão contagens «de pytest --collect-only a 11/12/2026» que já não batem com a árvore a entregar. | corrigido (c046c64) |
| D06-04 | baixo | confirmado | `docs/relatorio/capitulos/cap8.typ:219` | O texto diz que, a 11/12/2026, «pytest -m unitario deu 244 aprovados e 2 ignorados… os ignorados precisam do pandoc e de uma fonte do modelo do relatório que ainda não está no repositório». | corrigido (c046c64) |
| D06-05 | baixo | confirmado | `docs/relatorio/capitulos/cap8.typ:106` | A linha «GitHub Actions e hook do Git» da Tabela 8.3 diz que os dois correm «o ruff, a validação do Compose e os testes unitários». | corrigido (dd5e2ff, c2952f2) |
| D06-06 | baixo | confirmado | `docs/relatorio/capitulos/cap8.typ:50` | O texto diz que os ADR-0001 a ADR-0018 foram «escritos a 10 e 11/11/2026». | corrigido (dd5e2ff) |
| D06-07 | baixo | confirmado | `docs/relatorio/capitulos/cap8.typ:19` | A frase «Uma fase só foi dada como concluída depois de os seus testes passarem no computador do grupo» exagera, e o próprio capítulo a contradiz. | corrigido (dd5e2ff) |
| D06-08 | baixo | confirmado | `docs/relatorio/capitulos/cap8.typ:249` | A nota da Tabela 8.8 diz que «as linhas datadas são baterias completas», mas a linha «11/11/2026» só tem os unitários e os testes da Fase 7. | corrigido (dd5e2ff) |
| D07-01 | baixo | parcial | `docs/relatorio/capitulos/cap7.typ:578` | Diz que, em 2018, a regra sem modelo põe mais produtos no top-10% do que o M2 «nos 4 cortes». | corrigido (3af28fe) |
| D07-02 | baixo | parcial | `docs/relatorio/capitulos/cap10.typ:35` | Lida à letra, a frase diz que a vantagem do M2 sobre o M0 se repetiu em cada um dos 4 cortes de 2018. | corrigido (6843faa, dd5e2ff) |
| D07-03 | baixo | parcial | `docs/relatorio/capitulos/cap9.typ:83` | Atribui à regra C1 (relatório de vendas fora dos modelos) toda a descida do M0, de 0,449 na análise exploratória para 0,490 na execução final. | corrigido (3af28fe, dd5e2ff) |
| D07-04 | baixo | parcial | `docs/relatorio/capitulos/cap9.typ:35` | Apresenta como resultado negativo firme que «o ETS foi pior do que o sazonal ingénuo a 4 e 8 semanas em todos os tipos». | corrigido (3af28fe, dd5e2ff) |
| D07-05 | baixo | confirmado | `docs/relatorio/capitulos/cap9.typ:123` | Apresenta o agrupamento em «Outros» das barras horizontais (B4) como limitação ainda presente, mas o cap. 7 (linha 776) diz que o defeito foi corrigido a 11/12/2026, com as listas longas em barras… | corrigido (3af28fe) |
| D07-06 | baixo | confirmado | `docs/relatorio/capitulos/cap9.typ:275` | A proposta P-03 usa a medição de 11/11/2026: a `raw` com 1 179 MB dos 2 311 MB do DW (51%). | corrigido (dd5e2ff) |
| D08-03 | baixo | parcial | `docs/relatorio/anexos/D.typ:9` | A remissão escrita à mão «(6.6 e Tabela 6.13)» aponta para a secção errada. | corrigido (4c70e37) |
| D08-04 | baixo | parcial | `docs/relatorio/anexos/E_dados.typ:4` | A recolha do Anexo E é do commit eec3bef e já não corresponde à árvore a entregar: faltam 2 testes. | corrigido (c046c64) |
| D08-05 | baixo | confirmado | `docs/relatorio/anexos/I_dados.typ:2` | O inventário do Anexo I foi gerado no commit eec3bef. | corrigido (c046c64) |
| D08-06 | baixo | parcial | `docs/relatorio/anexos/F.typ:55` | Na Tabela F.2 («Decisão e estado»), o B4 (barras com «Outros») está como «mantido (cosmético)». | corrigido (dd5e2ff, 4c70e37) |
| D08-07 | baixo | confirmado | `docs/relatorio/anexos/A.typ:620` | O dicionário diz que colunas agregadas de duas vistas são «igual a» uma coluna do facto, quando são somas por atributo e semana: vw_taloes_semanais_atributo.unidades_fidelizadas (A.typ:620) e… | corrigido (4c70e37) |
| D08-08 | baixo | parcial | `docs/relatorio/anexos/indice.typ:34` | Na tabela «Material que fica só no repositório», a linha dos resultados completos lista só 2 dos 8 CSV do Anexo G. | corrigido (4c70e37) |
| D08-09 | baixo | confirmado | `docs/relatorio/anexos/B.typ:25` | Na Tabela B.1, a linha do Google Trends tem nas regras só «Q09, Q10» e omite a Q08, que a carga do Google Trends aplica. | corrigido (4c70e37) |
| D09-01 | baixo | parcial | `docs/relatorio/zaza.typ:13` | Em 16 legendas, o título e a descrição ficam colados, sem pontuação entre eles. | corrigido (0550d1c) |
| D10-03 | baixo | parcial | `docs/apresentacao/perguntas-dificeis.md:133` | A resposta 20 («A avaliação de 2019 é independente?») diz que «só dezembro de 2019 a fevereiro de 2020 é novo». | corrigido (3de6d6b) |
| D10-04 | baixo | parcial | `docs/apresentacao/notas.md:10` | As notas e a pergunta 22 dizem que há 21 ADR aceites. | corrigido (3de6d6b) |
| D10-06 | baixo | parcial | `docs/apresentacao/perguntas-dificeis.md:121` | Os ganhos de MAE da previsão por atributo remetem para as Tabelas 7.9 e 7.10. | corrigido (3de6d6b) |
| D10-07 | baixo | parcial | `docs/apresentacao/perguntas-dificeis.md:20` | Seis respostas mantêm uma «Falta» sobre trabalho que o relatório final já tem. | corrigido (3de6d6b) |
| D10-10 | baixo | confirmado | `docs/apresentacao/notas.md:45` | Os números dos testes da Fase 9 estão desatualizados. | corrigido (3de6d6b) |
| D10-11 | baixo | confirmado | `docs/apresentacao/notas.md:216` | O comando de estudo do bloco 11 («pytest tests/test_fase3_factos.py tests/test_fase5_analise.py -k futur») não corre os dois testes anti-fuga citados na linha anterior. | corrigido (3de6d6b) |
| D10-12 | baixo | confirmado | lâminas (texto extraído) | A lâmina 2 diz «Origem: 863 MB em 4 CSV internos», o que lê como se os CSV somassem 863 MB. 863 MB é o tamanho da base visuelle_origem; os 4 CSV somam cerca de 154 MB. | lâminas (fora do Git), 11/12 |
| D10-13 | baixo | confirmado | `docs/apresentacao/roteiro-demo.md:65` | A frase-chave do minuto 1–3 diz que «este lote trouxe cerca de 23 mil linhas de talões». | corrigido (3de6d6b) |
| D10-14 | baixo | confirmado | lâminas (texto extraído) | As notas da lâmina 8 descrevem o M0 como «categoria, cor, tecido, estação». | lâminas (fora do Git), 11/12 |
| D10-15 | baixo | confirmado | `docs/apresentacao/roteiro-demo.md:89` | O plano B para «base de dados indisponível» manda mostrar «o registo da última bateria de testes» na secção 3 do relatório da auditoria. | corrigido (3de6d6b) |
| D11-02 | baixo | parcial | `README.md:193` | A tabela «Comandos longos ou destrutivos» não inclui «python -m src.bootstrap.criar_dw --recriar», que apaga todos os esquemas do DW principal. | corrigido (c2952f2) |
| D11-06 | baixo | parcial | `docs/ideias.md:220` | Várias entradas da tabela de decisões e da tabela de tarefas ainda dão como pendente texto do relatório que já foi escrito, e uma diz que o relatório «está a ser passado» para Typst. | corrigido (c2952f2) |
| D11-07 | baixo | confirmado | `docs/ideias.md:143` | O procedimento de eliminação da P-03 diz que «não há artefactos guardados (RM9)». | corrigido (c2952f2) |
| D11-08 | baixo | parcial | `docs/decisoes/ADR-0020-vista-loja-e-perfis-metabase.md:47` | Duas afirmações do ADR-0020 descrevem um estado antigo e nenhuma emenda as atualizou: a dívida «o dashboard 7 ainda não tem figura no cap. 7» e a contagem «28 requisitos implementados em 33». | corrigido (c2952f2) |
| D11-09 | baixo | confirmado | `docs/decisoes/ADR-0022-relatorio-em-typst.md:79` | As duas «Dívidas aceites» do ADR-0022 já não correspondem ao relatório final. | corrigido (c2952f2) |
| D11-10 | baixo | confirmado | `docs/ideias.md:173` | A P-04 (e a nota da Fase 4) diz que o máximo da escala do Google Trends cai em 2019 em «24 dos 96 termos». | corrigido (c2952f2) |
| D11-11 | baixo | confirmado | `README.md:189` | O README diz que, para ler o esquema dw no pgAdmin, basta o utilizador metabase_leitura. | corrigido (c2952f2) |
| D11-12 | baixo | confirmado | `README.md:56` | A árvore do repositório no README não mostra módulos que o próprio README manda correr ou que sustentam ADR. | corrigido (c2952f2) |
| D11-13 | baixo | confirmado | `docs/glossario.md:39` | A referência de Skenderi et al. (2022) no glossário não coincide com a do relatório e não tem DOI, que a APA 7 pede quando existe. | corrigido (c2952f2) |
| D11-14 | baixo | confirmado | `docs/decisoes/ADR-0010-detecao-precoce-por-produto.md:15` | A emenda de 2026-12-10 diz que tests/unitarios/test_deteccao_fora_da_dobra.py tem 10 testes. | corrigido (c2952f2) |
| D12-01 | baixo | confirmado | `database/dw/16_robustez_e_correcoes.sql:69` | O comentário novo de dw.fact_interesse_pesquisa diz que o índice está «normalizado por série» com «100 = máximo de toda a janela de recolha». | corrigido (f2ce063) |
| D12-02 | baixo | parcial | `src/main_etl.py:328` | Em carregar_fonte, o `_log(... (COMMIT))` e a construção do `resumo` ficam depois do `with dw.begin()` mas dentro do `try`. | corrigido (34c5f03) |
| D12-03 | baixo | confirmado | `src/utils/relatorio.py:439` | O `comparar-web` não compara o logótipo com o CRC32 registado em LOGOTIPO_CRC32 (linha 54). | corrigido (34c5f03) |
| D12-05 | baixo | confirmado | `src/utils/antes_do_commit.py:27` | O hook só corre os testes unitários quando o commit tem .py, .sql, .ini, .toml, .lock, .txt, .yml ou .yaml (ou o próprio pre-commit). | corrigido (34c5f03) |
| CRI-06 | cosmético | confirmado | `docs/relatorio/capitulos/abstract.typ:7` | No Abstract, «The scenario is framed by the five V of big data» não está correto em inglês: o plural da sigla é «Vs». | corrigido (6843faa) |
| D03-08 | cosmético | confirmado | `docs/relatorio/capitulos/cap4.typ:209` | Nas células estreitas das tabelas, o código em linha que ocupa mais de uma linha fica numa caixa indivisível. | corrigido (0550d1c) |
| D03-09 | cosmético | confirmado | `docs/relatorio/capitulos/cap4.typ:303` | A legenda e a nota da Tabela 4.12 ficam sozinhas no fundo da página 39, e a tabela começa na página 40. | corrigido (0550d1c) |
| D03-10 | cosmético | confirmado | `docs/relatorio/capitulos/cap4.typ:200` | O capítulo mistura aspas retas inglesas ("Estado", "origem intacta", "Integração", "Origem dos cálculos") com as aspas angulares portuguesas usadas no resto do texto («Acesso proposto»,… | corrigido (0550d1c) |
| D04-13 | cosmético | confirmado | `docs/relatorio/zaza.typ:13` | As legendas compostas juntam o título e o texto complementar sem pontuação. | corrigido (0550d1c) |
| D04-14 | cosmético | confirmado | `docs/relatorio/zaza.typ:66` | Nas colunas estreitas das Tabelas 5.6 e 5.8, os nomes em código partidos depois de «_» deixam a pontuação seguinte no sítio errado. | corrigido (0550d1c) |
| D04-15 | cosmético | confirmado | `docs/relatorio/capitulos/cap6.typ:348` | Erro de concordância antes da remissão: «avaliada no secção 7.8» e «discutido no secção 9.3». | corrigido (7c797c1) |
| D07-07 | cosmético | confirmado | `docs/relatorio/capitulos/cap9.typ:239` | Os achados da auditoria da Fase 8 aparecem como M1, M2 e M3 («partilha pública do Metabase desligada (M2)»), no mesmo capítulo em que M1, M2 e M3 são os modelos de deteção. | corrigido (dd5e2ff) |
| D07-08 | cosmético | confirmado | `docs/relatorio/capitulos/cap9.typ:141` | A citação «(Amazon Reviews 2023; Hou et al., 2024)» usa o nome do conjunto de dados como se fosse um autor. | corrigido (dd5e2ff) |
| D07-09 | cosmético | confirmado | `docs/relatorio/main.typ:42` | O género de WAPE varia ao longo do relatório. | corrigido (6843faa, 3818ae8) |
| D07-10 | cosmético | confirmado | `docs/relatorio/capitulos/cap9.typ:263` | Na Tabela 9.5 (Melhorias propostas), a linha 7 parte-se entre as páginas impressas 127 e 128. | corrigido (dd5e2ff) |
| D08-10 | cosmético | confirmado | `docs/relatorio/anexos/B.typ:21` | A Tabela B.1 tem defeitos visíveis: os números quebram a meio («(3 / 184 162)», «(5 / 577)», «(1 / 276 674)»), porque o separador de milhares é um espaço normal. | corrigido (0550d1c) |
| D08-11 | cosmético | confirmado | `docs/relatorio/zaza.typ:66` | Quando um código em linha quebra em duas linhas, a pontuação que se lhe segue aparece no fim da primeira. | corrigido (0550d1c, 665abea) |
| D08-12 | cosmético | confirmado | `docs/relatorio/anexos/D.typ:28` | No Anexo D, cada título D.1–D.3 e a linha «Ficheiro de imagem» ficam no fundo de uma página, e a imagem passa para a página seguinte. | corrigido (0550d1c) |
| D09-02 | cosmético | parcial | `docs/relatorio/anexos/D.typ:28` | No Anexo D, cada título fica numa página e a imagem passa para a seguinte. | corrigido (0550d1c) |
| D09-03 | cosmético | parcial | `docs/relatorio/anexos/B.typ:17` | Na Tabela B.1, as 8 colunas com largura automática deixam a primeira coluna estreita demais. | corrigido (0550d1c) |
| D09-04 | cosmético | confirmado | `docs/relatorio/anexos/gerar_anexo_a.py:270` | Nos anexos, as tabelas sem figura não passam de uma página para a seguinte. | corrigido (0550d1c) |
| D09-05 | cosmético | confirmado | `docs/relatorio/capitulos/cap4.typ:303` | Em três tabelas, a legenda e a nota que vem a seguir ficam no fundo de uma página e a tabela vai para a seguinte: - Tabela 4.12, nas pp. 39 e 40; - Tabela E.2, nas pp. 168 e 169; - Tabela F.5, nas… | corrigido (0550d1c) |
| D09-06 | cosmético | confirmado | `docs/relatorio/capitulos/cap7.typ:304` | Na Lista de Tabelas (p. x), o título da Tabela 7.11 chega ao número da página e cola-se a ele. | corrigido (0550d1c) |
| D09-07 | cosmético | confirmado | `docs/relatorio/anexos/indice.typ:6` | No Índice (p. vii), as entradas «Anexo A»–«Anexo I» estão menos recuadas do que as três subsecções de cima e mais juntas. | corrigido (0550d1c) |
| D09-08 | cosmético | confirmado | `docs/relatorio/capitulos/cap6.typ:432` | A legenda da Figura 6.2 acaba em «Em cada instância:». | corrigido (0550d1c) |
| D09-09 | cosmético | parcial | `docs/relatorio/capitulos/cap5.typ:392` | Há tabelas sem legenda nem número, ao contrário de todas as outras: - no corpo, a tabela «Nível / Chaves / Medida / Horizonte» da secção «Previsões por produto e por atributo no mesmo facto» (p. 57). | corrigido (0550d1c) |
| D09-10 | cosmético | confirmado | `docs/relatorio/capitulos/cap7.typ:27` | «Arquitetura analítica» é a única secção de nível 2 sem número nos Capítulos 1–9. | corrigido (0550d1c) |
| D09-11 | cosmético | confirmado | `docs/relatorio/capitulos/cap5.typ:80` | O primeiro item da lista de «Heterogeneidade», «1. | corrigido (0550d1c) |
| D10-16 | cosmético | confirmado | `docs/apresentacao/roteiro-demo.md:46` | O roteiro diz que gravar_plano_b.mjs e registar.mjs estão «na mesma pasta» do vídeo (apresentacao/). | corrigido (3de6d6b) |
| D11-15 | cosmético | confirmado | `docs/fase5_analise.md:385` | Os documentos de fase usam «garantir», palavra que o guia de escrita do projeto proíbe (CLAUDE.md §9 aplica-o também aos docs). | corrigido (c2952f2) |
| D12-04 | cosmético | parcial | `tests/unitarios/test_etl_falhas_e_guardas.py:139` | O teste `test_scripts_do_repositorio_iguais_aos_registados_por_eles_proprios` não pode falhar. | corrigido (34c5f03) |
| D12-06 | cosmético | confirmado | `docs/relatorio/anexos/gerar_anexo_g.py:8` | A docstring descreve um estado antigo do utilitário do relatório: diz que `src.utils.relatorio compilar` só copia os .typ e as imagens e que o zip só leva .typ. | corrigido (c2952f2) |

Rejeitados pela verificação:

- **D01-07** (`docs/relatorio/capitulos/cap1.typ:240`): Sobre o produto 5116, o texto diz «Depois, as vendas caíram para menos de 10 unidades por semana». Rejeitado: Corri a consulta 2 de cap1-2_casos_alerta.sql, que só tem SELECT.
- **D01-08** (`docs/relatorio/capitulos/cap1.typ:279`): O Âmbito diz que «os dados de março de 2020 foram usados só num teste separado». Rejeitado: tests/test_fase5_analise.py:420-445: a base temporária é carregada com ref = 2020-04-27, mas o teste só avalia as semanas de 2020-03-09 a 2020-03-30.
- **D05-11** (`docs/relatorio/capitulos/cap7.typ:579`): A leitura «O M2 … prevê melhor a quantidade … Na WAPE, bate a log-linear com os mesmos talões» e a consequência da linha 581 («O valor do M2 está na quantidade prevista») não dizem que, em 2019, o IC… Rejeitado: O pré-registo P-06 (docs/ideias.md, secção P-06, regra de leitura) diz: «A comparação com a referência log-linear é descritiva: diz-se que o M2 a bate se tiver WAPE menor em pelo menos 3 dos 4…
- **D10-09** (`docs/apresentacao/notas.md:116`): «3 386 unidades negativas» não coincide com o DW nem com o relatório. Rejeitado: Na origem, que reproduz o CSV, SELECT count(*) FROM origem.venda_semanal_relatorio WHERE unidades < 0 dá 3386.
