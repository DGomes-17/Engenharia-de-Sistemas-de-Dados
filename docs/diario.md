# Diário do projeto

Uma entrada por sessão de trabalho (`CLAUDE.md` §4.3): data, o que foi feito, decisões e ADR, testes corridos e resultado, próximos passos. Decisões menores de implementação: uma linha (o quê + porquê).

O histórico anterior a 2026-11-07 está em `docs/registo_progresso.md`.

---

## 2026-11-07/08 — Auditoria inicial externa (só leitura)

- **Feito:** auditoria completa do commit 2641f0f (áreas A–N), com execução num clone limpo em Windows (stack Docker isolada `zaza_auditoria`, portas 15434/15433/13000). Relatório em `docs/auditoria/2026-11-08-auditoria-inicial.md`.
- **Decisões:** nenhuma tomada nesta sessão; 14 decisões propostas (D-01 a D-14, secção 9 do relatório) e 18 ADR retroativos em rascunho (`docs/auditoria/adr-rascunhos/`, estado Proposta).
- **Testes corridos e resultado:** pipeline do README sem erros (≈ 24,5 min nesta máquina); `verificar_fase5` 18/18, `verificar_fase6` 13/13, `verificar_fase7` 12/12; idempotência confirmada (2.ª execução: 42 tabelas iguais nos dados de negócio); pytest 208/208 (201 rápidos, 5 `completo`, 2 `lento`); 1 falha esperada num clone fresco antes da carga do Google Trends (`data/landing/gtrends`, achado B-01).
- **Próximos passos:** reunião de decisões até 13/11; pedir o modelo do relatório ao docente; PR de higiene.

## 2026-11-08 — Decisões aprovadas e estudo de viabilidade da fonte semiestruturada

- **Feito:** o grupo aprovou as recomendações da auditoria, com uma revisão da D-01: a fonte semiestruturada (reviews do Amazon Reviews 2023, categoria Amazon_Fashion) passa a prioridade 1 e as imagens a prioridade 2. Estudo de viabilidade dessa fonte: ficheiros oficiais descarregados para `TP/amazon_reviews_2023/` (fora do Git, com manifesto SHA-256) e medidos em streaming. Criados `docs/ideias.md` (P-01, P-02, decisões aprovadas e tarefas independentes) e este diário; adenda datada na secção 9 do relatório da auditoria.
- **Decisões:** D-01a a D-14 aprovadas conforme `docs/ideias.md`; a D-10 continua por confirmar (pergunta factual sobre a origem dos CSV). Os ADR de cada decisão estrutural ficam por escrever antes da implementação.
- **Testes e resultado:** estudo de viabilidade (não altera o sistema): 1 288 505 reviews de 447 864 produtos na janela do Visuelle; 464 348 reviews de vestuário; 14 séries atributo × semana com volume suficiente (7 categorias, 7 cores) e 2 tecidos; ≈ 2,5 min por passagem; memória máxima ≈ 0,37 GB. Nenhum teste do sistema foi corrido nesta sessão porque o código não foi alterado.
- **Decisões menores:** filtro de vestuário pelo título, porque `main_category` tem um só valor e as cores e tecidos apanhavam acessórios; correspondência pelo texto, porque as chaves estruturadas de `details` são raras no vestuário (Material 0,7%).
- **Próximos passos:** ADR da P-01 (MongoDB vs JSONB) e plano de implementação; plano de levantamento de requisitos (C2a-01); atribuição de componentes e ensaios (N-01); pergunta ao docente; confirmar a D-10.

## 2026-11-09 — Organização do trabalho, ADR-0019 (MongoDB) e as duas tarefas de severidade Alta

- **Feito:**
  - D-10 confirmada (CSV do Visuelle obtidos pelo formulário oficial): secção «Proveniência» em `data/sources/README.md` e uma frase no cap. 2 (licença e condições de acesso).
  - Organização do trabalho restante revista: `docs/ideias.md` atualizado (D-10, D-14 adaptada, estado das tarefas) e adenda datada na secção 8 do relatório da auditoria.
  - ADR-0019 (reviews da Amazon em MongoDB, Aceite) e índice `docs/decisoes/README.md`, com os 18 rascunhos retroativos por aprovar.
  - C2a-01: nova secção 4.1 «Plano de levantamento de requisitos» (Tabela 4.1, plano do sistema em seis etapas; Tabela 4.2, plano por processo); a antiga 4.1 passa a 4.2 «Método efetivamente seguido»; secções 4.3–4.9 e Tabelas 4.3–4.13 renumeradas; referências atualizadas no cap. 2, na bibliografia (Kimball e Ross, 2013, passa a ser citado no cap. 4) e em `docs/relatorio/indice_proposto.md`.
  - N-01: `docs/apresentacao/notas.md` (16 blocos, plano de estudo semanal e dois ensaios), `perguntas-dificeis.md` (36 perguntas com resposta e evidência) e `roteiro-demo.md` (10 minutos, verificação prévia e plano B).
- **Decisões e ADR:** D-10 confirmada; organização do trabalho restante revista; MongoDB para a P-01 (ADR-0019). Na comparação, o JSONB no PostgreSQL era a opção de menor custo de operação; o grupo deu mais peso à diversidade de sistemas de dados (entregável 5, H8, C2b-01).
- **Decisões menores:**
  - o plano de levantamento usa «etapas», para não se confundir com as Fases 1–8 do projeto;
  - a secção 4.1 fala de «a empresa», sem nome, até a D-04 (ZAZA na narrativa) ser aplicada ao relatório;
  - data de obtenção dos CSV registada como «antes de 30/10/2026», porque a data exata do pedido não ficou registada;
  - ADR numerado 0019, para deixar 0001–0018 aos rascunhos retroativos;
  - corrigidas duas ocorrências anteriores das palavras proibidas pelo `CLAUDE.md` §9: na Tabela 4.3 do cap. 4 e em `data/sources/README.md`;
  - `docs/relatorio/montagem/` não foi regenerado (é gerado na consolidação final).
- **Testes e resultado:** o código do sistema não foi alterado, por isso não se correu o pytest. Verificações da documentação: secções 4.1–4.9 e Tabelas 4.1–4.13 sequenciais e sem duplicados; todas as referências ao cap. 4 resolvem, sem referências antigas no cap. 2 nem na bibliografia; ADR-0019 com os 9 campos do `CLAUDE.md` §4.3; 36 perguntas, todas com evidência; nenhuma palavra proibida pelo `CLAUDE.md` §9 nem brasileirismos nos ficheiros criados ou alterados; fins de linha CRLF mantidos.
- **Pontos a confirmar:** a 4 e 8 semanas, o cap. 2 diz que o ganho «só se mantém na categoria» e a auditoria diz que «nenhum modelo bate a referência com segurança»; ver o intervalo no dashboard 4 antes da defesa. A D-11 (PR com revisão) pressupõe revisores e pode ter de ser revista.
- **Próximos passos:** plano de implementação da P-01 em MongoDB (versões da imagem e do `pymongo`, serviço no Compose, carregador, ETL, facto, testes); pedir ao docente o modelo do relatório; aprovar os ADR retroativos sem dependências; PR de higiene e estado do RM1 (C2c-01); estudo semanal segundo `docs/apresentacao/notas.md`.

## 2026-11-09 (continuação) — Confirmações, D-11 revista e implementação da P-01 (Fase 9)

- **Feito:**
  - **Confirmações:**
    - Na categoria, o momentum mantém um ganho pequeno, com o IC acima de 0: +0,055 [+0,023; +0,089] a 4 semanas e +0,031 [+0,005; +0,054] a 8 semanas (cap. 7, Tabela 7.9). A frase da auditoria só vale para a cor e o tecido.
    - Corrigidos a pergunta 18, o bloco 13 das notas e a secção 11.2 da auditoria, esta com uma nota datada.
    - A D-11 foi revista: ramos por tarefa, PR com lista de verificação, sem revisão obrigatória. Verificado no GitHub que o `main` não tem proteção.
  - **P-01 implementada** no ramo `p01-reviews-mongodb`, sem commit, segundo o ADR-0019:
    - serviço `mongo_reviews` (`mongo:8.0.34`), `configurar_mongo` e `importar_reviews` (com manifesto SHA-256);
    - `12_reviews.sql` e a etapa `reviews` do ETL;
    - `verificar_fase9`, a experiência `experiencia_reviews` e 23 testes;
    - documentação em `docs/fase9_reviews.md`;
    - atualizados o README, `data/sources/README.md`, `.env.example`, o ADR-0019, `docs/ideias.md` e os materiais da defesa.
  - **Ambiente:** stack `visuelle` nova (portas 55433, 55434, 53000 e 57017), sem tocar na `zaza_auditoria`. Correu o pipeline completo até à análise, e o Metabase foi configurado e provisionado nesta stack.
- **Decisões e ADR:**
  - ADR-0019 atualizado com os resultados medidos.
  - Extração por blocos de 13 semanas: o pico do ETL passou de 2,7 GB para 0,6 GB, como pedia o gatilho de memória do plano.
  - O `A_MOMENTUM_REV` passou a ser comparado com o momentum na mesma amostra (`A_MOMENTUM_AMOSTRA_REV`).
  - Resultado: as reviews não melhoram a previsão e ficam descritivas.
- **Decisões menores:**
  - **Janela:** alinhada às segundas-feiras, de 31/10/2016 a 23/02/2020 (173 semanas).
  - **Qualidade:** regras por registo (Q11–Q13) separadas dos pressupostos que param a carga.
  - **Modelação:**
    - medidas aditivas no facto e taxas na vista;
    - produtos no `raw` guardados uma vez por conteúdo;
    - a carga em coleções vazias insere em lote e cria os índices no fim.
  - **Testes e verificadores antigos:** os testes das Fases 0, 2 e 6 que contavam objetos foram atualizados; no `verificar_fase7`, a vista da Fase 9 deixa de contar.
  - **Operação:**
    - uma execução da análise que o sistema terminou por falta de memória ficou presa como «em_curso» e foi fechada como «falha», com uma mensagem a explicar;
    - uma medição interrompida deixou uma base temporária, criada por ela própria (13 MB), que foi apagada;
    - a cache de ficheiros do WSL foi libertada duas vezes, com autorização, sem apagar dados.
- **Testes e resultado:**
  - `tests/test_fase9_reviews.py`: 23 passed (13 unitários e 10 de integração).
  - Verificadores: `verificar_fase9` 14/14; `verificar_fase4` 30/30; `verificar_fase5` 18/18; `verificar_fase6` 13/13; `verificar_fase7` 12/12.
  - `tests/test_fase7_metabase.py`: 32 passed.
  - Bateria rápida, 1.ª execução: 197 passed e 25 failed. Dois testes contavam objetos e foram corrigidos. Os outros 23 eram do Metabase, ainda por configurar nesta stack, e passam depois de configurado.
  - Bateria rápida, 2.ª execução, com o Metabase ligado: 224 passed e 7 deselected, em 32 min, sem falhas.
  - Idempotência: a 2.ª carga no MongoDB teve 0 inseridos e 0 alterados, e a reexecução do ETL alterou 0 linhas.
- **Próximos passos:**
  - validar à mão as 100 correspondências de `docs/fase9_amostra_correspondencias.md` e registar a precisão no ADR-0019 e em `docs/fase9_reviews.md` §9.2;
  - decidir a Fase F (cartão opcional no dashboard 5);
  - commit e PR do ramo, quando o grupo pedir;
  - escrever os cap. 5–7 e 9 e acrescentar Hou et al. (2024) à bibliografia (semana de 30/11);
  - criar `docs/rastreabilidade.md`, pedido pelo `CLAUDE.md` mas ainda inexistente.

## 2026-11-09 (fecho) — Amostra de validação, commits e PR da P-01

- **Feito:**
  - **Amostra de validação manual refeita:**
    - mantém os mesmos 100 itens: os pares ASIN × termo são iguais aos da versão anterior;
    - cada item mostra o título completo com o termo a negrito, o excerto quando o termo vem de outro campo, o tipo do atributo e as regras de marcação;
    - a versão anterior cortava o título aos 90 caracteres e, em alguns itens, escondia o termo.
  - `verificar_fase9 --precisao` calcula a precisão, s ÷ (s + n), com o IC de 95 % de Wilson, no total e por tipo.
  - A amostra passa a estar fora do Git (`.gitignore`).
  - Ramo `p01-reviews-mongodb`:
    - commits temáticos: auditoria; decisões e defesa; P-01; amostra; este fecho;
    - PR para o `main`, por integrar.
- **Decisões:**
  - **Fase F (cartão das reviews no dashboard 5): não se faz.**
    - As reviews não têm valor preditivo, por isso um cartão no dashboard de decisão sugeria um uso que não têm.
    - A demo não precisa dele.
    - Ficou registada no ADR-0019, em `docs/fase9_reviews.md` §13 e na pergunta 34.
  - **Amostra fora do Git:** tem títulos de produtos da Amazon, que não se redistribuem; refaz-se com a mesma semente.
- **Decisões menores:**
  - mensagens de commit no formato «área: descrição (ID)», como recomendou a auditoria;
  - a pergunta nova entrou como 34, junto das das reviews, e as antigas 34–36 passaram a 35–37, porque nenhum documento as referia pelo número;
  - o gerador da amostra recusa substituir um ficheiro já marcado, porque as marcas não estão no Git.
- **Testes e resultado:**
  - `tests/test_fase9_reviews.py`: 25 passed (15 unitários e 10 de integração), em 3 min;
  - `verificar_fase9 --amostra 100`: 14/14, com os 100 pares iguais aos da amostra anterior;
  - `verificar_fase9 --precisao` com a amostra por marcar: 100 itens (33 de categoria, 48 de cor e 19 de tecido) e código 1, como esperado.
- **Operação:**
  - a stack `visuelle` fica parada no fim da sessão, com os volumes;
  - os volumes da `zaza_auditoria` (5 GB) ficam até pedido em contrário.
- **Próximos passos:**
  - o grupo marca as 100 correspondências e corre `--precisao`; o resultado fica no ADR-0019, em `docs/fase9_reviews.md` §9.2 e neste diário;
  - rever e integrar o PR (D-11), de preferência com «Create a merge commit», para manter os commits;
  - escrever os cap. 5–7 e 9 e acrescentar Hou et al. (2024) à bibliografia (semana de 30/11);
  - criar `docs/rastreabilidade.md`.

## 2026-11-10 — Validação da amostra de correspondências (P-01)

- **Feito:**
  - Validação das 100 correspondências produto × termo da amostra:
    - o grupo marcou 23 itens: os 17 primeiros e 6 dos 7 que têm o termo fora do título;
    - o modelo de linguagem Claude Opus 5.5 marcou os outros 77, a pedido do grupo, com uma justificação por item.
  - O resultado ficou registado:
    - em `docs/fase9_reviews.md` (§9.2 e §13), no ADR-0019 e em `docs/ideias.md`;
    - nas notas (bloco 8) e na nova pergunta 35.
- **Decisões:**
  - **Validação mista, declarada:** o grupo considerou que, com o termo no título, a correspondência é quase sempre certa, e pediu ao modelo que marcasse o resto. O relatório diz quem marcou o quê. Os dois conjuntos não se sobrepõem, por isso não há concordância medida.
  - **Termos e filtro sem alterações:** 4 falsos positivos em 100 não justificam mexer agora. Ficam como melhorias possíveis: procurar «t-shirt dress» antes de «shirt dress» e excluir meias de liga e collants do filtro.
- **Decisões menores:**
  - o #59 («blue» numa lista de palavras-chave) fica com «s», como o grupo o marcou, e é referido como caso discutível;
  - a pergunta nova ficou com o número 35, junto das das reviews, e as antigas 35–37 passaram a 36–38.
- **Testes e resultado:**
  - `verificar_fase9 --precisao`:
    - 100 itens, 96 «s» e 4 «n»: precisão de 96,0 % [IC 95 %: 90,2 %; 98,4 %], com código 0;
    - por tipo: categoria 30/33, cor 48/48 e tecido 18/19.
  - Contagem à parte, pelo sítio do termo: 89/93 no título e 7/7 fora do título.
  - Contagem à parte, por quem marcou: o grupo 23/23 e o modelo 73/77.
  - O código não mudou, por isso não se correu o pytest.
- **Próximos passos:**
  - rever e integrar o PR #1 (D-11);
  - escrever os cap. 5–7 e 9 e acrescentar Hou et al. (2024) à bibliografia (semana de 30/11);
  - criar `docs/rastreabilidade.md`.

## 2026-11-10 (continuação) — Análise do enunciado e PR de higiene

- **Feito:**
  - **Análise do enunciado:**
    - O grupo juntou o PDF à pasta da UC. É o mesmo que a auditoria usou: o SHA-256 é igual ao da cópia em `TP/Propostas_Tema_TP/`.
    - Cada exigência foi confrontada com o repositório. O sistema cumpre todas as exigências técnicas; o que falta está no relatório.
    - Lacunas novas:
      - o enunciado pede a identificação dos «cenários aplicacionais», que o relatório não faz;
      - duas frases ficaram falsas com a P-01: o cap. 5 (l. 59) diz que não há fontes semiestruturadas e o cap. 3 (l. 159) que o MongoDB ficou de fora.
  - **PR de higiene** (ramo `higiene-repositorio`):
    - `.gitattributes`: LF no repositório e `*.sh` sempre em LF;
    - `.gitignore` alargado (A4-02): nada em `data/` entra no Git, exceto o README, os manifestos e os `.gitkeep`; arquivos, cópias de `visuelle2/` e imagens fora de `docs/` ficam de fora;
    - `data/landing/gtrends/.gitkeep` (B-01);
    - o enunciado em `docs/enunciado/` (C1-06);
    - o PDF e o DOCX do relatório provisório saíram do índice e foram publicados na release `v0.1-relatorio-provisorio` (D-06);
    - o RM1 passou a implementado (C2c-01).
      - Sítios atualizados: os cap. 2, 3, 4, 8 e 9, o anexo F, as notas, a pergunta 38 e uma nota datada em `validacao_e2e.md`.
      - Evidência: a reprodução da auditoria de 07–08/11, num clone limpo em Windows e numa stack Compose isolada, com o Metabase e 208/208 testes.
    - `docs/rastreabilidade.md` (C1-03), criado a partir do texto do enunciado: 11 exigências gerais, os 9 entregáveis e 4 exigências de entrega, cada uma com componente, evidência, secção do relatório e estado. Os 32 requisitos do sistema continuam rastreados no cap. 4.
  - **ADR retroativos:** o grupo aprovou 9 (0001, 0002, 0004, 0006–0009, 0012 e 0013).
    - Os ficheiros passaram para `docs/decisoes/` com `git mv`, no estado Aceite e com linha no índice.
    - O texto só mudou no estado e numa nota datada da Fase 9 no 0002, 0006, 0012 e 0013.
    - As referências nas notas, nas perguntas, nas ideias e na rastreabilidade passaram a ADR-NNNN.
    - Ficam por aprovar o 0003, 0005, 0010, 0011 e 0014–0018, porque dependem de decisões em curso. O 0014 tem de ser revisto, porque a D-06 já mudou o que ele descreve.
  - **D-05:** o README tem agora a ligação do pgAdmin desktop, com o utilizador só de leitura para o esquema `dw` e o `gssencmode=disable` em Windows.
- **Decisões:**
  - O modelo do relatório chega mais tarde, porque o docente ainda não o disponibilizou; avança-se com o que não depende dele.
  - As tarefas opcionais (D-07, D-08, D-09, D-12 e o *hook* de pré-commit) mantêm-se no plano. O projeto está adiantado e, ao ritmo atual, devem ser feitas (decisão do grupo).
- **Decisões menores:**
  - o ramo de higiene parte do ramo do PR #1, que ainda não está integrado, e o PR novo di-lo;
  - a Tabela 8.9 passa a ter uma coluna por reprodução (31/10 e 07–08/11);
  - em `validacao_e2e.md`, documento datado, o texto original fica e entra uma nota datada.
- **Testes e resultado:**
  - `git check-ignore` em 16 casos, todos como esperado;
  - o índice só tem LF, por isso o `.gitattributes` não altera nenhum ficheiro;
  - num clone novo do ramo, configurado como diz o README, `tests/test_fase0_config.py` deu 15 passed. Num clone do `main`, o teste de estrutura falhava.
  - O código Python não mudou.
- **Próximos passos:**
  - integrar o PR #1 e depois o PR de higiene;
  - D-03, D-02 e as tarefas opcionais;
  - relatório (S2–S4): cenários aplicacionais, ZAZA, big data e a nova fonte nos cap. 3 e 5.

## 2026-11-10 (continuação) — D-03: antecedência da deteção e persistência dos alertas

- **Feito** (ramo `d03-avaliacao-alertas`):
  - **Código novo:**
    - `src/analise/avaliacao_alertas.py`, com funções puras;
    - `database/dw/13_avaliacao_alertas.sql`, com três tabelas `ml` regeneradas pelas etapas `deteccao` e `tendencias`.
  - **Antecedência equivalente da deteção por produto** (origens de 2019):
    - a regra sem modelo ordena os produtos pelas vendas acumuladas; com os talões D1–14 dá 0,447 de precisão no top-10%;
    - o M2 (0,530) vale 17 dias de vendas e o M3 (0,504) vale 11;
    - o M0, o M1 e o ingénuo não batem a regra simples;
    - alertas do M2: precisão de 37,5% e cobertura de 65,8%, iguais aos números da auditoria.
  - **Persistência dos alertas por atributo:**
    - 72% das quedas e 47% das subidas persistem, contra 18% e 12,5% nas semanas sem alerta (*lift* de 4,0 e 3,7);
    - nas cores, as subidas quase não persistem (*lift* 1,2).
  - **Documentação:** `docs/fase5_analise.md` §7.5, perguntas 14 e 15, notas, ideias, rastreabilidade e README.
- **Decisões:**
  - **Antecedência:** mede-se como «antecedência equivalente» face a uma regra sem modelo, na mesma métrica dos modelos (precisão no top-10%).
    - A 1.ª versão foi abandonada antes do commit. Contava o dia em que uma regra reativa «revelava» os acertos do modelo, sem medir os falsos alarmes da própria regra.
    - Dava uma mediana de 1 dia, enganadora.
  - **Persistência:** a média das 4 semanas seguintes tem de ficar a pelo menos 1 MAD da linha de base do próprio *z*-score, com o *lift* face às semanas sem alerta.
- **Decisões menores:**
  - as avaliações correm dentro das etapas existentes, na mesma transação, sem etapa nova;
  - os testes ficam num ficheiro próprio (`tests/test_fase5_alertas.py`), com o marcador `unitario` nos testes puros;
  - o teste de reexecução idempotente da Fase 5 passa a comparar também as 3 tabelas novas.
- **Operação:**
  - As tabelas da 1.ª versão, criadas nesta sessão, foram apagadas e o registo do SQL 13 removido, antes de aplicar a versão final.
  - Uma 1.ª corrida dos testes com o contentor da origem desligado deixou, no DW principal, 3 execuções de dimensões em «falha» (47, 48 e 50) e 3 erros associados.
    - Foram removidos, porque eram um artefacto do ambiente e o teste da Fase 2 exige que todas as execuções de dimensões tenham sucesso.
- **Testes e resultado:**
  - `tests/test_fase5_alertas.py`: 7 passed (5 unitários e 2 de integração);
  - `tests/test_fase5_analise.py`: sem falhas, incluindo a reexecução idempotente com as tabelas novas;
  - `tests/test_fase2_dw.py`: 34 passed;
  - `test_atualizar_dw_da_fase2_consolida_quarentena`: passed;
  - `verificar_fase5`: 18/18;
  - as etapas `tendencias` e `deteccao` alteraram 0 linhas dos factos.
- **Próximos passos:**
  - integrar os PR #1, #2 e #3, por esta ordem;
  - aceitar o ADR-R-0010 (deteção precoce), que dependia da D-03;
  - D-02 (velocidade em micro-lotes);
  - D-09, D-07, D-12 e D-08;
  - texto do cap. 7 com estes resultados.

## 2026-11-10 (noite) — ADR-0010 aceite

- **Feito:** o rascunho ADR-R-0010 passou a `docs/decisoes/ADR-0010-detecao-precoce-por-produto.md`, aceite pelo grupo na aprovação do plano das tarefas D-02, D-07, D-09, D-12 e D-08.
  - Entram os resultados da D-03: antecedência equivalente de 17 dias no M2 e persistência dos alertas por atributo.
  - Saem da dívida a falta de métrica de antecedência e o *z*-score sem avaliação (H-01). Fica o limiar sobre as previsões do treino (H-02).
- **Também mudaram:** o índice dos ADR, o README dos rascunhos e as notas da apresentação.
- **Testes:** só documentação; não houve código alterado.
- **Próximos passos:** D-02, D-07, D-09, D-12 e D-08, por esta ordem, um ramo e um PR por tarefa.

## 2026-11-10 (noite, continuação) — D-02: velocidade em micro-lotes (Fase 10)

- **Feito** (ramo `d02-microlotes`, que parte do `d03-avaliacao-alertas`):
  - **`src/main_microlotes.py`:** micro-lotes semanais numa base de demonstração separada (`visuelle_dw_demo`).
    - Modos `--preparar`, `--semanas`, `--estado` e `--recriar`.
    - Recusa o DW e a origem do `.env`.
    - Reutiliza as etapas do ETL e da análise, com o `cfg` da demonstração.
  - **Metabase:**
    - `provisionar --demo` cria uma 2.ª ligação e a dashboard «Micro-lotes»: 8 cartões, todos com consultas que já existiam, numa coleção só do administrador;
    - o ciclo de criação das dashboards passou a uma função comum (`_dashboards`).
  - **Documentação:**
    - `docs/fase10_microlotes.md` e `docs/enquadramento_5v.md`, a tabela dos 5 V com números medidos;
    - o ADR-0005 aceite;
    - o roteiro da demonstração, as perguntas 1, 3 e 9, as notas, a rastreabilidade, as ideias, o README e a Fase 7.
- **Resultados:**
  - preparação a 2019-10-07 em 1 661 s, dos quais 7,7 min de ETL e 20 min de análise;
  - um lote com as tendências demora 92–94 s, dos quais 17–28 s de ETL, para 62–67 mil linhas lidas nas fontes de factos;
  - um lote com a deteção demora 182 s;
  - **anti-fuga:** na semana de 2019-10-28, os 71 produtos que chegaram ao dia 14 têm as mesmas previsões do M2 na base de demonstração (dados até 2019-10-28) e no DW principal (dados até 2020-02-24): diferença máxima 0,0 e os mesmos 14 alertas.
- **Decisões menores:**
  - Os lotes correm, por omissão, só as tendências. Na preparação, a deteção demorou 504 s. É a alternativa do plano para lotes de mais de 3 min; a deteção pede-se com `--analise tendencias,deteccao`.
  - Os produtos novos de um lote são os que têm origem em ]ref − 7, ref], porque a deteção avalia os produtos com origem até à referência, inclusive (`src/analise/variaveis.py:75`).
    - A 1.ª versão contava [ref − 7, ref[ e mostrava produtos já avaliados no lote anterior. Foi corrigida antes do commit.
  - A dashboard da demonstração fica fora de `DASHBOARDS`, para os testes e os verificadores da Fase 7 não mudarem.
  - O início a 2019-10-07 foi escolhido pelas datas de lançamento e de alerta: em outubro há mais alertas do M2, com 14 em 71 produtos na semana de 2019-10-28.
- **Operação:**
  - a base `visuelle_dw_demo` (1,6 GB, a 2019-10-28) fica para a apresentação;
  - a base temporária do teste foi criada e apagada pelo próprio teste;
  - o Metabase ficou ligado.
- **Testes e resultado:**
  - `tests/test_fase10_microlotes.py`: 16 passed em 545 s (12 unitários e 4 de integração);
  - `tests/test_fase7_metabase.py`: 32 passed;
  - `verificar_fase7` 12/12 e `verificar_fase5` 18/18;
  - `provisionar` e `provisionar --demo`: todos os cartões com dados.
- **Próximos passos:** D-07, D-09, D-12 e D-08.

## 2026-11-10 (noite, continuação) — D-07: ambiente fixado

- **Feito** (ramo `d07-ambiente`, que parte do `d02-microlotes`):
  - **`requirements.lock`:** gerado do `.venv` validado (Python 3.14.7), com uma alteração. O `wrapt` passou da pré-versão 2.6.0.dev1 à estável 2.5.2: o requisito do `formulaic`, `wrapt>=1.17.0rc1`, admitia pré-versões. O `requirements.txt` fica com os intervalos, para atualizações.
  - **Portas por omissão:** 15434, 15433, 13000 e 17017, no Compose, no `.env.example` e nos valores por omissão do código (Metabase e MongoDB).
  - **Contentores:** sem `container_name`; passam a chamar-se `visuelle-<serviço>-1`.
  - **Versão do Python:** a mesma frase no README, no `requirements.txt`, no *lock* e no anexo H.
  - **Documentação:** README, anexo H, cap. 3 (Tabela 3.4) e cap. 5, roteiro da demonstração, notas, notas datadas nas Fases 0 e 7, ideias, rastreabilidade e ADR-0015 aceite.
- **Decisões menores:**
  - **Portas:** ficam abaixo de 49152. Nesta máquina, o Windows reservava 11 blocos acima de 50000, um deles a 56859–56958.
  - **Testes:** as portas que os testes injetam (5434/5433) são valores sintéticos e não mudam.
  - **Documentos datados:** levam notas datadas; o texto original não muda.
- **Operação:**
  - o `.env` local foi alinhado com as portas novas (só as 4 linhas de portas; cópia anterior no *scratchpad* da sessão);
  - o `.venv` do projeto foi alinhado com o lock (só o `wrapt` mudou);
  - os contentores foram recriados com `docker compose up -d`, e os volumes mantiveram-se. As contagens da origem, do DW e da base de demonstração ficaram iguais antes e depois.
  - No pgAdmin desktop, as portas dos 2 servidores passam a 15434 e 15433.
- **Testes e resultado:**
  - venv novo a partir do lock: igual ao lock (27 pacotes) e `pytest -m unitario` 32 passed;
  - `test_fase0_config`, `test_fase0_docker` e `test_fase0_bases`: 22 passed;
  - `test_fase7_metabase`: 32 passed, com o Metabase na porta 13000.
- **Próximos passos:** D-09, D-12 e D-08.

## 2026-11-10 (noite, continuação) — D-09: sMAPE e RMSE

- **Feito** (ramo `d09-smape-rmse`, que parte do `d07-ambiente`):
  - **Código:** as funções puras `smape()` e `rmse()`, ao lado de `wape()` (`src/analise/deteccao_precoce.py`), usadas por `avaliar()` (nível produto, em unidades) e por `metricas()` (nível atributo, na escala da intensidade).
  - **`database/dw/14_metricas_smape_rmse.sql`:**
    - as colunas novas em `ml.avaliacao_deteccao`, `ml.comparacao_atributo` e `ml.comparacao_reviews`;
    - as vistas `dw.vw_avaliacao_modelo` e `dw.vw_comparacao_modelos` redefinidas, com as colunas no fim.
  - **Metabase:** as colunas entram nos cartões `a_tabela` e `a_produto` (dashboard 4) e `p_metricas` (dashboard 2).
  - **Micro-lotes:** o `main_microlotes` aplica os ficheiros SQL em falta antes de cada série de lotes, para o esquema da demonstração acompanhar o do DW. O 14 também foi aplicado à base de demonstração.
  - **Testes:**
    - `tests/unitarios/test_metricas.py`, o 1.º ficheiro da bateria unitária da D-08;
    - os testes da Fase 6 e o `verificar_fase6` comparam também as duas métricas novas (vista = Python).
  - **Documentação:**
    - definições e resultados em `fase6_previsao.md` (§4.4 e §5.4) e em `fase5_analise.md`;
    - a Tabela 7.12 do cap. 7, com a razão de cada métrica;
    - a pergunta 19, as notas, a rastreabilidade (1.8), as ideias e o ADR-0011 aceite.
- **Resultados (origens de 2019):**
  - **Momentum vs sazonal ingénuo, nas mesmas linhas:** o sMAPE confirma o MAE em todos os casos. O RMSE também, exceto no tecido a 1 semana, onde o momentum dá +5,2 % de MAE e −1,6 % de RMSE.
  - **Nível produto:** o M2 tem sMAPE 0,487 e RMSE 236,8 unidades. A ordem é a do WAPE, exceto o par M0 e M1, que o RMSE inverte por pouco.
- **Decisões menores:**
  - as duas métricas ficam sem IC, como o MASE e o WAPE;
  - um termo do sMAPE com y = ŷ = 0 vale 0;
  - **um quadro descartado:** juntei um quadro de «melhor modelo por métrica» entre todos os modelos e deitei-o fora. O ETS e os modelos com GT têm amostras diferentes, por isso só se compara pelo ganho emparelhado.
- **Operação:**
  - o 14 foi aplicado ao DW principal e à base de demonstração;
  - as etapas `deteccao` (93 s) e `previsao` (165 s) e a experiência das reviews correram de novo a 2020-02-24, com 0 linhas alteradas nos factos;
  - o Metabase foi reprovisionado;
  - o MongoDB passou à porta 17017.
  - Um 1.º lançamento da bateria não correu nenhum teste: a expressão do marcador ia sem aspas no `Start-Process`. Foi repetido com as aspas.
- **Testes e resultado:**
  - **Métricas antigas:** as 274 linhas das três tabelas `ml` ficaram iguais antes e depois, incluindo os IC.
  - **Bateria:** `pytest tests/unitarios tests/test_fase2_dw.py tests/test_fase6_previsao.py tests/test_fase5_analise.py tests/test_fase7_metabase.py` + `test_atualizar_dw_da_fase2_consolida_quarentena` + o teste da experiência das reviews (`-m "not lento and not completo"`): 106 passed em 858 s.
  - **Verificador:** `verificar_fase6` 13/13.
- **Próximos passos:** D-12 e D-08.

## 2026-11-10 (noite, continuação) — D-12: vista por loja e perfis no Metabase

- **Feito** (ramo `d12-vista-loja`, que parte do `d09-smape-rmse`):
  - **`15_vista_loja_semana.sql`:** a vista `dw.vw_loja_semana`, uma linha por loja e semana, sem identificadores de clientes. Tem as unidades dos talões (sem anómalos nem fora do período), as reposições e os produtos com alerta do M2 ativos na loja, contados entre a origem e o fim do alvo.
  - **Dashboard 7 (RSD7), «Planeamento e reposição por loja»:** 4 cartões (`database/queries/07_lojas.sql`) e os filtros novos `loja` e `semana`.
  - **Perfis:**
    - cada dashboard tem uma coleção própria, com os seus cartões;
    - há um grupo e uma conta de demonstração por perfil da Tabela 4.3 (`dashboards.PERFIS`, `METABASE_DEMO_PASSWORD`);
    - cada grupo só lê as coleções da sua linha da Tabela 4.10, e o «All Users» não lê nenhuma.
  - **Testes:**
    - a reconciliação da vista com os factos;
    - o acesso por perfil, entrando com cada conta;
    - a consistência dos perfis;
    - as contagens, que passam a 47 consultas e RSD1–RSD7;
    - o inventário da Fase 2;
    - o `verificar_fase7`, que passa a 13 verificações.
  - **Documentação:**
    - cap. 4: RSD7, RO8 implementado, Tabela 4.10 com o RSD7 e Tabela 4.12 com 28 implementados em 33;
    - cap. 3, 7, 8, 9 e 10, o anexo H e o README;
    - a Fase 7, as notas, a pergunta 23, a rastreabilidade (E4, E7), as ideias e o ADR-0020.
- **Decisões menores:**
  - **A vista não é materializada.** As consultas medidas demoraram 5,4 a 7,4 s, abaixo do limite de ~10 s do plano.
  - **A semana por omissão do dashboard 7 é 2019-10-28,** a semana com mais alertas.
  - **Acesso secundário:** o gestor de categoria e o analista de BI também veem o RSD7, como utilizadores secundários.
  - **A subcoleção única de perguntas foi arquivada,** porque ficou vazia depois da mudança. Arquivar é reversível.
  - **Escrita:** o título da Tabela 7.19 tinha «garantidas» e passou a «Distinções nos dashboards».
- **Problemas encontrados e corrigidos:**
  - O Metabase recusou criar os utilizadores sem o grupo «All Users» na lista, porque o entendeu como um pedido para os retirar desse grupo.
  - Os grafos de permissões só devolvem os grupos que já têm permissões, e os grupos novos ficavam sem leitura. Os grafos passaram a construir-se a partir das listas completas de grupos, coleções e bases.
- **Operação:**
  - o 15 foi aplicado ao DW principal, e o `configurar_metabase` reaplicado, com 15 objetos de leitura;
  - provisionamento completo (427 s) e `--demo`, os dois sem erros;
  - a base de demonstração recebe o 15 no próximo lote, porque o `main_microlotes` aplica os ficheiros em falta.
- **Testes e resultado:**
  - as 7 contas veem só os seus dashboards, e um dashboard de fora dá HTTP 403;
  - `pytest tests/test_fase7_metabase.py`, `test_atualizar_dw_da_fase2_consolida_quarentena`, `tests/unitarios` e `tests/test_fase10_microlotes.py` (`-m "not lento and not completo"`): 57 passed;
  - `tests/test_fase2_dw.py`: 34 passed;
  - `verificar_fase7`: 13/13.
- **Próximos passos:** D-08 (testes unitários, CI e *hook*).

## 2026-11-10 (noite, continuação) — D-08: testes unitários, CI e *hook* de pré-commit

- **Feito** (ramo `d08-testes-ci`, que parte do `d12-vista-loja`):
  - **`tests/unitarios/`:** 49 testes, com dados sintéticos e valores calculados à mão:
    - as transformações e as regras Q01–Q10;
    - o calendário, os produtos e os atributos;
    - o Google Trends;
    - os indicadores e as variáveis D+14, incluindo as regras anti-fuga;
    - as métricas;
    - o *hook*.
  - **Testes que já existiam:** os puros da configuração e do Google Trends passam a ter o marcador `unitario`. No total, `pytest -m unitario` dá 101 testes, em ≈ 8 s.
  - **CI (`.github/workflows/ci.yml`):** em cada PR e em cada *push* para o `main`, instala o *lock*, copia o `.env.example` e corre o `ruff` e os unitários.
  - **`ruff.toml`:** regras E4, E7, E9 e F, com E731 e E741 desligadas por serem só de estilo.
    - corrigidas 6 importações por usar, uma *f-string* sem variáveis e uma variável por usar no ETL;
    - o `ruff` 0.17.4 entra no `requirements.txt` e no *lock*.
  - ***Hook*:** `.githooks/pre-commit` chama `src/utils/antes_do_commit.py`.
    - recusa ficheiros com mais de 5 MB e caminhos de dados;
    - corre os unitários quando o commit tem código;
    - o `.gitattributes` passa a pôr LF nos *hooks*.
  - **Documentação:** README (testes, CI e *hook*), cap. 8 (pirâmide de testes), notas (bloco 15), rastreabilidade (E8), ideias e ADR-0016 aceite.
- **Decisões menores:**
  - **`ruff` conservador:** o 0.17 traz por omissão muitas regras de estilo (105 casos). Ficou o conjunto conservador do plano, para não reescrever o código do grupo.
  - ***Hook* do Git em vez de um *hook* do Claude Code:** vale para todos os commits.
  - **Execução dos testes:** o *hook* corre os unitários só quando há código, SQL ou configuração no commit.
- **Operação:** o *hook* ficou ativo neste clone (`git config core.hooksPath .githooks`). O commit do código da D-08 já passou por ele (9 s).
- **Testes e resultado:**
  - `pytest -m unitario`: 101 passed em 5,5 s (7,7 s com o arranque);
  - num clone novo sem `.env`, os passos da CI à mão: `ruff check src tests` sem erros e 101 passed;
  - num clone de teste, o *hook* recusou um ficheiro de 6 MB e um CSV forçado em `data/`, e aceitou um commit normal.
  - O resultado da CI no GitHub fica no PR da D-08.
- **Próximos passos:** a verificação final, com a bateria rápida completa e os verificadores.

## 2026-11-10 (fim da noite) — verificação final do plano (ADR-0010, D-02, D-07, D-09, D-12, D-08)

- **CI no GitHub:** verde no PR #8 (execução 42847381498, ≈ 1 min em Ubuntu com Python 3.14).
  - O `requirements.lock`, gerado em Windows, instalou-se em Linux.
  - O `ruff` não apontou nada, e os 101 unitários passaram.
- **Bateria rápida completa** (`pytest -m "not lento and not completo"`, no ramo `d08-testes-ci`, que tem as 5 tarefas): 297 passed e 11 desmarcados (`lento` e `completo`), em 2 015 s.
- **Verificadores só de leitura:** `verificar_fase5` 18/18, `verificar_fase6` 13/13, `verificar_fase7` 13/13 e `verificar_fase9` 14/14.
- **PR abertos, para integrar por esta ordem:** #1 → #2 → #3 → #4 (D-02) → #5 (D-07) → #6 (D-09) → #7 (D-12) → #8 (D-08).
- **Rascunhos de ADR que ficam por aceitar:** R-0003 (âmbito das fontes, a rever à luz do ADR-0019), R-0014 (dados e binários no Git, a reescrever depois da D-06), R-0017 (ZAZA, D-04) e R-0018 (tecnologias excluídas).

## 2026-11-11 — ADR-0003, ADR-0014 e ADR-0018 aceites; D-01b fechada; proposta de retenção da `raw` (P-03)

- **Pedido:** fazer tudo o que falta, exceto o relatório, e parar no *push* para o GitHub.
- **ADR aceites, revistos com as decisões já feitas.** Os rascunhos passaram para `docs/decisoes/`:
  - ADR-0003 (âmbito das fontes): opções A + C, com as reviews da Amazon (D-01a) e sem imagens (D-01b);
  - ADR-0014 (dados e binários fora do Git): os dados com manifestos, os binários na *release* (D-06) e o *hook* (D-08); reescrever o histórico ficou rejeitado;
  - ADR-0018 (tecnologias): o MongoDB e os micro-lotes; sem lake de objetos, Spark, Kafka nem orquestrador.
- **D-01b fechada como «não fazer»:** o enunciado já está cumprido com fontes de três naturezas, e o `caminho_imagem` fica como metadado.
- **P-03 (RC8):** proposta para produção, não implementada. Prevê uma janela de retenção de 13 semanas nos incrementos da `raw` e um procedimento para os pedidos de eliminação.
  - Medido hoje: a `raw` ocupa 1 179 MB dos 2 311 MB do DW.
  - `raw.compra_cliente` (325 MB) e `raw.reviews_amazon` (269 MB) têm identificadores pseudónimos.
- **Decisões menores:**
  - os ficheiros do ADR-0014 e do ADR-0018 mudaram de nome, porque a decisão mudou: os binários saíram do Git, e o ADR-0018 descreve também as tecnologias usadas;
  - o ADR-0003 regista que o texto das reviews fica guardado no MongoDB, mas não é analisado.
- **Testes e resultado** (só documentação):
  - `pytest -m unitario`: 101 passed, com 207 desmarcados (308 testes no total);
  - `ruff check src tests`: sem erros;
  - verificação de escrita nos ficheiros mudados: sem «garantir» nem «assegurar».
- **Próximos passos:** a D-04 na interface (ADR-0017), noutro PR.

## 2026-11-11 (continuação) — D-04: a ZAZA na interface (ADR-0017)

- **Feito (opção A da D-04):**
  - **Metabase:**
    - a coleção passou a «ZAZA — Tendências e Previsão (ESD 2026/27)» e o site a «ZAZA — Tendências e Previsão»;
    - o administrador passou a `admin@zaza.local`, com o nome «Administrador ZAZA»;
    - o provisionamento muda o nome da coleção antiga em vez de criar outra (`renomear_colecao_antiga`). Se encontrar uma coleção nova vazia, arquiva-a primeiro; se as duas tiverem conteúdo, para;
    - `verificar()` deixou de criar a coleção quando não a encontra: agora falha com uma mensagem.
  - **Configuração e textos visíveis:** o `.env.example` e os valores por omissão do administrador; os comentários do esquema `origem` e do Compose; a ajuda do ETL.
  - **README:** o título, a descrição, o estado (sistema implementado; a Fase 8 com o relatório por fazer), os SQL 14 e 15, o administrador e as ligações ao glossário, aos ADR e à rastreabilidade.
  - **`docs/glossario.md`:** a ZAZA, a Nuna Lie, o Visuelle 2.0, o Amazon Reviews 2023 e 14 termos do sistema.
  - **ADR-0017 aceite:** com ele, os 20 ADR estão aceites e já não há rascunhos por aprovar.
- **Operação (computador do grupo):** o administrador do Metabase local passou para o e-mail e a palavra-passe novos, e o `.env` foi alinhado (só essas duas linhas).
- **Decisões menores:**
  - os documentos históricos e a documentação das fases ficam como estavam; o glossário explica a mudança;
  - a ligação «Visuelle DW (só leitura)» e as bases `visuelle_*` mantêm o nome, porque descrevem a origem dos dados.
- **Testes e resultado:**
  - `pytest tests/unitarios/test_metabase_nomes.py`: 6 passed;
  - `pytest -m unitario`: 107 passed, com 207 desmarcados (314 testes no total);
  - `ruff check src tests`: sem erros;
  - `python -m src.metabase.provisionar`: a coleção mudou de nome, sem duplicar, e os 47 cartões devolveram dados;
  - `python -m src.metabase.provisionar --demo --verificar`: os cartões dos micro-lotes também devolveram dados;
  - `verificar_fase7`: 13/13;
  - `pytest tests/test_fase7_metabase.py -m "not lento and not completo"`: 35 passed, em 455 s;
  - verificação de escrita: sem «garantir» nem «assegurar».
- **Próximos passos:** o relatório, quando chegar o modelo do docente. Inclui a ZAZA nos capítulos, a figura do dashboard 7, as contagens de testes no Anexo E e nas Tabelas 8.4 e 8.5, e as duas frases desatualizadas dos cap. 3 e 5.

## 2026-12-10 — Auditoria final (só leitura) e plano de fecho

- **Feito:**
  - Auditoria final só de leitura a todo o repositório (`main` em `6ca6eef`), com 9 revisores, um por dimensão, e um verificador cético por dimensão. Resultado em `docs/auditoria/2026-12-10-auditoria-final.md`:
    - 184 achados, nenhum crítico: 25 altos, 67 médios, 61 baixos e 31 cosméticos;
    - todos confirmados pelo verificador, 19 só em parte.
  - Segunda ronda só de leitura:
    - três olhares sobre melhorias além da auditoria, ordenadas por um juiz;
    - o desenho do reescalamento do Google Trends;
    - o desenho da passagem do relatório para Typst.
  - O modelo do relatório chegou: é o projeto Typst do grupo, com a capa, os 5 membros e os números, o Resumo e os índices. Foi só lido.
  - Pré-registo das correções metodológicas em `docs/ideias.md` (P-04 a P-07), feito antes de qualquer reexecução.
- **Decisões do grupo:**
  - relatório em Typst com o modelo do grupo, com a fonte no repositório;
  - corrigir os bugs e correr a bateria completa antes da `v0.9`;
  - reescalar o Google Trends e reexecutar a análise;
  - retirar do Git os ficheiros de trabalho (`docs/contexto_novo_chat.md`, consolidados do relatório, caminhos locais nas evidências);
  - lâminas em PowerPoint;
  - incluir a correção do H-02, os cortes de 2018 com IC, o RM9 e os falsos negativos das reviews.
- **Plano por blocos (um ramo e um PR cada):**
  - 0: registo e pré-registo;
  - 1: código;
  - 2: reexecução com o Docker;
  - 3: documentação e defesa;
  - 4: relatório em Typst;
  - 5: lâminas;
  - 6: higiene.

  O calendário fecha a 19/12 com o PDF final.
- **Decisão menor:** na Fase 6 o reescalamento não muda as previsões, porque o A_GT padroniza o sinal por termo, e uma escala constante por termo não altera nada. A correção aplica-se às variáveis do produto, e o índice do DW fica na escala da versão entregue (detalhe na P-04 e no futuro ADR-0021).
- **Testes e resultado:**
  - `pytest -m unitario`: 107 passed, com 207 desmarcados (314 recolhidos);
  - `ruff check src tests`: sem erros;
  - `ruff check .`: 137 erros, só em scripts de `docs/`.

  Os testes de integração não correram: o Docker Desktop estava em pausa.
- **Próximos passos:** o Bloco 1 (correções de código), com testes primeiro.

## 2026-12-10 — Bloco 1: correções de código (ramo `correcoes-v09`)

- **Feito (um commit por tema):**
  - **Google Trends (ADR-0021, P-04):** as 6 variáveis `gt_*` do produto passam a usar a escala que uma descarga na origem teria, ou seja, 100 / máximo do termo nas semanas já terminadas. O DW continua a ser uma cópia fiel. Este commit (`3aa22b5`) fica isolado para a execução «só GT».
  - **H-02 (P-05, emenda ao ADR-0010):**
    - codificação dos atributos fora da dobra (K = 5, semente 0);
    - limiar P90 e percentil tirados de previsões fora da dobra;
    - o M2 operacional fica guardado em `modelos/`, fora do Git, com SHA-256 (RM9);
    - a avaliação D-03 já não falha quando não há previsões (ML-09).
  - **Reviews (P-07):** exceções às exclusões («with belt», «boot cut», …) e hífen entre palavras tratado como espaço.
  - **ETL:**
    - interrupções marcadas como `falha`, com o «sucesso» só depois do COMMIT (ETL-05);
    - extrações das dimensões só de leitura (ETL-03);
    - a etapa `dimensoes` recusa uma referência diferente da dos factos (ETL-07);
    - `criar_dw --atualizar` recusa scripts alterados depois de aplicados (ETL-09).
  - **Metabase e micro-lotes:**
    - cartões obsoletos arquivados (MB-15);
    - aviso das palavras-passe de exemplo (MB-16);
    - texto Q01–Q13 (MB-05);
    - `config_demo` só aceita bases de demonstração ou de teste (ML-01).
  - **Robustez (P-06):**
    - `src/analise/experiencia_robustez.py`, com 4 cortes de 2018, a referência log-linear, a regra k = 0 e IC por bootstrap por conglomerado;
    - as regras de leitura P-04 a P-06 são aplicadas pelo código;
    - script `16_robustez_e_correcoes.sql`, com as tabelas novas e os comentários corrigidos sem reaplicar scripts antigos (ML-07, ETL-12).
  - **Testes e ferramentas:**
    - marcadores coerentes (TST-01, TST-09);
    - `pytest` sem opções sem os testes destrutivos (TST-12);
    - unitários sem `.env` (TST-08);
    - *hook* que recusa o `.env` (TST-02);
    - CI com `docker compose config` e ruff aos notebooks (TST-15);
    - Python ≥ 3.12 (TST-03), `DADOS_ORIGEM_DIR=../visuelle2` (ETL-04) e `.gitignore` (TST-11);
    - texto «validação manual ou assistida» (LING-04).
- **Decisões menores:**
  - as correções de comentários dos scripts já aplicados vão para o script 16, porque a ETL-09 proíbe mudar um script aplicado;
  - a regra sem modelo não tem WAPE (não está nas unidades do alvo);
  - a etapa `deteccao` só apaga as suas variantes de `ml.avaliacao_deteccao`;
  - a experiência de robustez recusa correr se as variáveis e a variante oficial vierem de execuções diferentes.
- **Adiado para o Bloco 2:** a chave de cifra do Metabase (`MB_ENCRYPTION_SECRET_KEY`), a testar com o Docker antes de mudar o contentor que tem os dashboards provisionados.
- **Testes e resultado:**
  - `pytest -m unitario`: 205 passed, com 194 desmarcados (399 recolhidos). Corre também num *worktree* limpo sem `.env`.
  - `ruff check src tests notebooks`: sem erros.
  - `docker compose … config -q`: válido.
  - Os testes novos do GT, das reviews e do H-02 foram corridos antes da correção e falharam (GT 3 de 7, reviews 10 de 20, a propriedade fora da dobra); os do ETL, do Metabase e da robustez foram escritos com o código.
  - Os testes de integração não correram: o Docker Desktop está em pausa.
- **Próximos passos:** o Bloco 2, com o Docker:
  - instantâneo do DW;
  - `criar_dw --atualizar`;
  - execução «só GT» no commit `3aa22b5`;
  - reviews, a execução final, a experiência de robustez e a bateria completa.

## 2026-12-10 — Bloco 3, parte A: texto da documentação (ramo `documentacao-defesa`)

- **Feito:** correções de texto que não dependem dos números novos, fora do relatório:
  - README e cabeçalho do Compose: 7 factos, árvore com o nome do repositório, `criar_dw` cria a estrutura completa (01–16), `--aceitar-alterados` (ETL-09), filtro por omissão do `pytest.ini` e marcador `dados`, limites do *hook*, secção «Execuções presas» (a que `controlo.registar_falha` remete), arranque só das duas bases (ETL-10);
  - glossário (par ativo, D+14 a D+83, origem móvel por nível, período do Visuelle) e documentos das Fases 1, 4, 5, 7, 9 e 10;
  - 12 ADR com uma «Emenda de 2026-12-10» cada e o índice;
  - materiais da defesa: roteiro (MongoDB, `mongosh`, ordem do `--demo`, dashboard 7, perfis), perguntas difíceis (P2, P3, P6, P14, P16, P22 e as novas 41 a 45) e notas;
  - estados em `docs/ideias.md` (P-01 integrada, D-11, modelo Typst).
- **Decisões menores:**
  - as listas «ler:» e a evidência das perguntas citam funções em vez de números de linha, que mudam a cada alteração (DOC-10);
  - os documentos de fase recebem notas datadas em vez de terem as medições reescritas;
  - onde o resultado depende da execução final, o texto diz «(números da execução final, Bloco 2)»;
  - «Execuções presas» só fecha as execuções com mais de 2 horas, acima da etapa mais longa (≈ 28 min);
  - `python -m pytest -m ""` é a forma documentada de correr todos os testes, porque o `-m` da linha de comandos substitui o do `pytest.ini`.
- **Testes e resultado:** `pytest -m unitario`: 205 passed, com 194 desmarcados; `ruff check src tests notebooks`: sem erros; `docker compose … config -q`: válido. Só mudou texto, por isso não há testes novos; os comandos, os nomes de funções e de testes citados foram conferidos no código.
- **Fica para depois do Bloco 2:** contagens de testes (TST-05, DOC-06), métricas, `docs/rastreabilidade.md` (incluindo os 33 requisitos, DOC-09), DOC-14, os números marcados nas perguntas 41 a 45 e no roteiro, e as correções em `docs/relatorio/` (Anexo H, `indice_proposto.md`, bibliografia).

## 2026-12-10 — Bloco 2: reexecução com as correções (DW principal e base de demonstração)

- **Feito:**
  - Docker Desktop reiniciado (estava em pausa) e instantâneo `visuelle_dw_antes` do DW, antes de qualquer mudança.
  - `criar_dw --atualizar` aplicou o script 16; a etapa `dimensoes` atualizou o alvo em `dim_modelo` (D+14 a D+83).
  - **Execução «só GT»** (commit `3aa22b5`, num *worktree*):
    - o M0, o M2 e o ingénuo deram previsões, percentis e classes iguais bit a bit;
    - a previsão por atributo ficou igual nas 126 comparações (a invariância do ADR-0021);
    - o M1 passou de 0,466 para 0,460 de WAPE e o M3 de 0,417 para 0,430.
  - **Reviews recarregadas** (facto e *watermark* limpos, carga inicial de novo): +9 379 reviews com correspondência (+1,6 %); o facto passou de 6 402 para 6 433 linhas.
  - **Execução final** de todas as etapas da análise, experiência de robustez, base de demonstração recriada até 2019-10-28, instantâneo `visuelle_dw_demo_inst` e os 8 dashboards provisionados.
- **Resultados** (leituras pré-registadas, calculadas pelo código):
  - P-04: sem ganho consistente do Google Trends (M1 contra M0 e M3 contra M2).
  - P-05: a afirmação mantém-se. O M2 tem WAPE de 0,426 contra 0,490 do M0, melhor nos 4 cortes, com IC que exclui 0.
  - P-06:
    - H1 confirmada;
    - H2 refutada: em 2018, a regra sem modelo tem mais precisão no top-10 % do que o M2 (0,506 contra 0,456);
    - o M2 bate a referência log-linear em 2018 e em 2019.
  - P-07: a conclusão da Fase 9 mantém-se (as reviews melhoram 0 de 9 combinações).
  - Com o H-02, a antecedência equivalente do M2 passa de 17 para 14 dias e a precisão dos alertas de 37,5 % para 33,1 %.
- **Defeitos encontrados na reexecução e corrigidos** (commits no ramo `correcoes-v09`, PR #12, trazidos para este ramo com `cherry-pick`):
  - **RM9:** o modelo operacional não era guardado, porque o corte 2020-01-01 não tem lançamentos (os do Visuelle acabam em 2019-12-23). O teste escondia o caso.
  - **Verificador:** `verificar_fase5` falhava ao listar as variantes da robustez.
  - **Teste do Metabase:** tinha fixa a precisão antiga dos alertas (37,5).
- **MB-16, 2.ª parte:** a chave de cifra do Metabase é opcional e vazia por omissão. Testada com chave (cifra ativa num Metabase descartável) e sem chave (o Metabase do projeto sem mudanças, `verificar_fase7` 13/13).
- **Decisões menores:**
  - Na recarga das reviews, o `raw` fica com uma 2.ª extração (novo `execucao_id`, +269 MB), para não apagar histórico.
  - Os instantâneos `visuelle_dw_antes` e `visuelle_dw_demo_inst` ficam no servidor do DW. O primeiro só se apaga a pedido, depois da `v1.0`.
- **Testes e resultado:**
  - verificadores das fases 4, 5, 6, 7 e 9: 30/30, 18/18, 13/13, 13/13 e 14/14;
  - `pytest` sem opções: 389 passed e 1 failed em 48 min. A falha era o teste da precisão fixa: foi corrigido e repetido, e passa;
  - `-m completo`: 5 passed (22 min); `-m lento`: 6 passed (8 min);
  - no total, os 401 testes passam (207 unitários).
- **Próximos passos:**
  - Bloco 3B: os números novos nos documentos, na defesa e na rastreabilidade;
  - capturas dos dashboards (o browser ligado ao Claude está noutro computador);
  - logótipo e fontes do modelo Typst;
  - Bloco 4.

## 2026-12-10 — Bloco 3B: números da execução final nos documentos e nos dashboards

- **Feito:**
  - Os números da execução final entraram nos materiais da defesa, nos documentos das fases 4, 5, 9 e 10, nos ADR 0001, 0002, 0010, 0011, 0012, 0016, 0018, 0019 e 0021, na rastreabilidade, no README e em `docs/ideias.md`:
    - a defesa abrange o roteiro, as perguntas (duas novas: a H2 refutada e a descida das métricas com o H-02), as notas e os 5 V;
    - em `docs/ideias.md` ficou uma linha de resultado por proposta, de P-04 a P-07; as regras do pré-registo não mudaram.
  - Os textos dos dashboards 2 e 4 ainda diziam 37,5 %, 0,53, 0,482 → 0,412 e «limiar do treino». Foram corrigidos no ramo do código (PR #12) e trazidos para aqui com `cherry-pick`. Há agora um teste de integração que compara esses textos com o DW, e o Metabase foi provisionado de novo: todos os cartões devolvem dados e `verificar_fase7` dá 13/13.
- **Decisões menores:**
  - O `COMMENT` de `dw.fact_previsao.classe_alerta` (script 08) fica como está: continua certo, e mudá-lo obrigava a um script novo (ETL-09).
  - Os registos com data (auditorias antigas, `decisoes.md`, `registo_progresso.md`) mantêm os números da altura.
- **Testes e resultado:**
  - `pytest -m unitario`: 207 passed;
  - o teste novo dos textos falha sem a correção (37,5 %) e passa com ela;
  - os testes da precisão dos alertas passam.
- **Próximos passos:**
  - Bloco 4 (relatório em Typst): falta o logótipo e as fontes do modelo;
  - capturas dos dashboards.

## 2026-12-11 — Bloco 4: relatório em Typst com o modelo do grupo

- **Feito (ramo `relatorio-typst`):**
  - ADR-0022.
  - Modelo do grupo copiado byte a byte; `template.typ` e `cover.typ` ficam iguais ao projeto web (`comparar-web`).
  - Regras próprias em `zaza.typ`: numeração por capítulo e por anexo, tabelas que quebram, legendas presas à tabela e código em linha que quebra nas células.
  - Conversão única do Markdown (`src/utils/relatorio_conversao.py`) e script permanente `src/utils/relatorio.py`, com os comandos `compilar [--build]`, `verificar`, `empacotar` e `comparar-web`.
  - **Conteúdo, fase 1:** 7 agentes em paralelo, cada um no seu *worktree* e com os seus ficheiros, integrados por `cherry-pick`:
    - cap. 1–2: ZAZA, 5 V, cenários com um acerto e um falso positivo reais de 2019, e análise legal das reviews;
    - cap. 3–4: cronograma até 20/12, decisões D-01 a D-14, mapa do SI da ZAZA e técnicas das aulas;
    - cap. 5–6: MongoDB, etapa das reviews e Q01–Q13;
    - cap. 7: números finais, H-02, escala do GT, antecedência, robustez de 2018 com IC, reviews e micro-lotes;
    - cap. 8–9: pressupostos, fuga do GT e D-13;
    - anexos A, E, G e I gerados por scripts a partir do DW, do `pytest` e do repositório.
  - **Conteúdo, fase 2:** Resumo e Abstract, tabela de conformidade com o enunciado, cap. 10, siglas e 25 referências confirmadas (Skenderi et al. com DOI; Hou et al., v1).
  - **Limpeza:** saíram a montagem provisória, os `.md` convertidos e as figuras substituídas; ficam no histórico do Git.
- **Decisões menores:**
  - As figuras de arquitetura desatualizadas foram redesenhadas em Typst nativo, porque não há Mermaid nem Graphviz e não se descarregou nada.
  - O RM9 fica **parcial**: só o M2 operacional fica guardado.
  - Os RO9 (micro-lotes) e RO10 (reviews) foram formalizados no cap. 4, passando de 33 para 35 requisitos. **Falta a confirmação do grupo.**
- **Testes e resultado:**
  - `pytest -m unitario`: 243 passed, 3 skipped (os 3 precisam do pandoc, do Typst ou da Carlito);
  - `relatorio verificar` 6/9: 213 páginas, 0 avisos, remissões ligadas, citações com referência e sem palavras proibidas;
  - falham só os binários do modelo (fontes Carlito e logótipo), os glifos (dependem das fontes) e o tamanho do PDF (15,6 MB, por causa das capturas antigas).
- **Próximos passos:**
  - trazer o logótipo e as fontes do `ESD.zip`;
  - refazer as capturas dos dashboards (7.3–7.8 e a do dashboard 7), em formato leve;
  - verificação final independente;
  - lâminas (Bloco 5) e higiene (Bloco 6).

## 2026-12-11 (tarde) — Bloco 6 (higiene) e capturas dos dashboards

- **Feito:**
  - PR #14 aberto (Bloco 4, rascunho) e PR #15 (Bloco 6, ramo `higiene-final`, empilhado sobre o #14):
    - evidências da auditoria inicial sem o utilizador do Windows nem caminhos locais (TST-21);
    - `docs/contexto_novo_chat.md` fora do Git (TST-13);
    - `ruff check .` limpo em todo o repositório, com `docs/auditoria/` excluída por ser evidência histórica;
    - os ramos `adr-fontes-git-tecnologias` e `d04-zaza-interface`, já integrados, apagados no repositório local e no GitHub.
  - Capturas dos 7 dashboards refeitas com o DW final (Fig. 7.3–7.9; a 7.9, do dashboard 7, é nova).
    - Feitas com `docs/relatorio/figuras/capturar_dashboards.mjs`: Edge sem janela, controlado pelo protocolo DevTools com o WebSocket do Node, sem instalar o Playwright.
- **Defeito encontrado e corrigido (PR #12, levado por *cherry-pick*):**
  - No Metabase 0.58, as barras horizontais juntam em «Outros» as linhas que não cabem na altura do cartão, mesmo com `graph.max_categories_enabled` desligado. A correção do B4 não pegava.
  - No dashboard 4, a barra «Outros (2)» somava os ganhos de dois modelos.
  - Os 3 gráficos com listas longas passaram a barras verticais. Teste novo: `test_barras_horizontais_so_com_listas_curtas`, a vermelho antes da correção e a verde depois.
  - Metabase provisionado de novo (454 s).
- **Decisões menores:**
  - JPEG q85, com o tema claro forçado.
  - Os PNG do BPMN ficam como estão: reduzi-los só baixava o PDF de 11,3 para 11,0 MB.
  - A pasta `.git/worktrees/wt_sogt` fica: são marcadores do OneDrive que não se deixam apagar, e o Git já não a regista.
- **Testes:**
  - `tests/test_fase7_metabase.py`: 37 passed;
  - unitários no *hook*: 243 passed, 3 skipped;
  - `relatorio compilar`: 214 páginas, 0 avisos;
  - `relatorio verificar`: 6/9.
- **Por decidir (grupo):**
  - tamanho do PDF: 11,0 MB com as etiquetas de acessibilidade do Typst e 6,7 MB sem elas;
  - RO9 e RO10 (35 requisitos);
  - trazer o `ESD.zip` (fontes Carlito e logótipo).

## 2026-12-11 (fim do dia) — Bloco 5: lâminas e plano B

- **Decisões do grupo:**
  - PDF com as etiquetas de acessibilidade e limite de 15 MB na verificação (commit 68ffeaf; o PDF tem 11,3 MB);
  - RO9 e RO10 aceites: são 35 requisitos em todos os documentos;
  - lâminas aprovadas.
- **Lâminas:**
  - 14, em `.pptx`, com notas do orador, fora do Git (pasta `apresentacao/` ao lado do repositório);
  - geradas pelo próprio PowerPoint por COM (`gerar_laminas.ps1`), com gráficos nativos;
  - números conferidos com o relatório. Ficaram de fora dois que o relatório não sustenta: a percentagem sinalizada por corte (o relatório só dá o intervalo 11,5–30%) e o número de testes unitários.
- **Plano B:** vídeo `ZAZA-plano-B.mp4` (3 min 18 s), gravado com o Edge sem janela e o `ffmpeg`, sem capturar o ambiente de trabalho. Segue os 7 passos do roteiro mais o acesso por perfil.
  - O lote de 2019-11-04 correu na base de demonstração: 71,3 s, 24 registos do relatório de vendas em quarentena e 6 alertas por atributo.
  - A base de demonstração ficou em 2019-11-04: na véspera, repor o instantâneo (`roteiro-demo.md`, passo 4).
  - Roteiro atualizado: plano B com o vídeo, linha «falha geral» e tempo real do lote a frio.
- **Achado para a verificação final:** o relatório conta 207 testes unitários (execução final de 10/12), mas o *hook* corre hoje 243–244, porque entretanto entraram testes novos (relatório, *hook*, Metabase). Atualizar as contagens.
- **Testes:** neste bloco não mudou código do repositório, só documentação; o *hook* correu os unitários no commit.
- **`ESD.zip`:** o grupo guardou-o em `TP/`.
  - Os três `.typ` são iguais byte a byte às cópias de 10/12, e os CRC32 das fontes são os registados.
  - As fontes Carlito e o `images/uminho.png` entraram em `docs/relatorio/`, com os SHA-256 no ADR-0022.
  - O `verificar` passou a conferir o CRC32 do logótipo e a não contar o aviso da Calibri que vem do `template.typ` (com teste).
  - Resultado: `python -m src.utils.relatorio verificar` dá 9/9 (PDF de 11,3 MB, 214 páginas), e a capa já tem o logótipo.
- **Seguinte:** ensaios cronometrados e a verificação final de 18 a 19/12.


## 2026-12-11 (noite) — Verificação final, antecipada de 18–19/12

- **Pedido do grupo:** repor a base de demonstração e fazer já a verificação final. Plano aprovado: verificar o topo da pilha de PR, correr a bateria completa (com os `lento`) e fazer uma auditoria independente.
- **Preparação:**
  - merge do `relatorio-typst` no `higiene-final` (`13b14d5`);
  - stack arrancada;
  - base de demonstração reposta a partir do instantâneo (data de referência 2019-10-28).
- **Auditoria independente, só de leitura:**
  - 12 revisores e 12 verificadores, um par por dimensão, mais um crítico de completude;
  - 132 achados mantidos: 0 altos, 20 médios, 84 baixos e 28 cosméticos (97 confirmados, 35 em parte); 4 rejeitados;
  - registo: `docs/auditoria/2026-12-11-verificacao-final.md`.
- **Correções:** todas aplicadas, em 14 commits por tema (`34c5f03` a `c046c64`).
  - Código: D12-01 a D12-05, cada uma com o teste visto primeiro a falhar e depois a passar.
  - Script SQL 17 para o comentário do Google Trends. Pela regra ETL-09, nenhum script aplicado foi editado.
- **Decisões do grupo:**
  - o modelo do relatório é o do docente (CRI-04). O ADR-0022 tem uma emenda e a tabela de conformidade cobre o §3 do enunciado;
  - voltar a gravar o plano B.
- **Testes (computador do grupo):**
  - `pytest`: 433 aprovados e 1 ignorado, em 30 min 19 s;
  - `-m completo`: 5/5, em 16 min 45 s;
  - `-m lento`: 6/6, em 6 min 04 s;
  - `-m unitario`: 248 aprovados e 1 ignorado, em 59 s;
  - `ruff`: sem erros;
  - verificadores: 30/30, 18/18, 13/13, 13/13 e 14/14;
  - total: 445 testes, 444 aprovados. O ignorado precisa do pandoc, que só serviu a conversão inicial do relatório.
- **Relatório:**
  - `relatorio verificar` dá 9/9 (209 páginas, 11,4 MB);
  - o zip para o typst.app, extraído numa pasta nova, compila sozinho com 209 páginas;
  - contagens finais no relatório e nos documentos; Anexos E e I gerados de novo.
- **Fora do Git:**
  - lâminas geradas de novo, com as contagens finais (lâminas 4 e 7);
  - plano B com o segmento do acesso por perfil gravado de novo (texto corrigido do dashboard 7), sempre com 3 min 18 s;
  - os ficheiros anteriores ficaram guardados.
- **Decisões menores:**
  - a descrição do script 17 entrou no dicionário do `gerar_anexo_i.py`;
  - na Tabela 8.8, a linha de 10/12/2026 deixou de estar a negrito: a de 11/12/2026 é a final.
- **Estado no fim:** base de demonstração em 2019-10-28; contentores parados, volumes mantidos.
- **Seguinte (grupo):**
  - número do grupo na Tabela 3.1;
  - ensaios cronometrados;
  - *merges* dos PR #11 a #15 e etiquetas `v0.9` e `v1.0`, a pedido;
  - envio do e-mail até 20/12/2026, 24h00.

## 2026-12-15 — Programa de excelência: código, experiências e propagação

- **Contexto:** programa de excelência aprovado a 14/12 (`docs/ideias.md`). Cada item foi feito num ramo próprio e revisto por um revisor cético, que corrigiu o que encontrou em commits próprios, antes de entrar no ramo `excelencia`. As experiências seguiram os pré-registos P-08 a P-21 (`8abf2e7` e `e722cf5`, de 14/12), com a leitura tirada mecanicamente da regra registada.
- **Etapa 1 (relatório, explicação das decisões):** commit `9d1bc5b`; ficou por fazer o mapa das ADR no cap. 3 (E04).
- **Código integrado** (hashes do ramo `excelencia`, depois do *cherry-pick*):
  - **RM9** (`0b3cb17`, `d986b99`, `7a5e1bb`, `8e5e77a`, `b686962`): a etapa `deteccao` guarda os 4 HistGradientBoosting e o ingénuo do corte operacional em `modelos/`, com o commit, os parâmetros, o SHA-256 do treino e a distribuição fora da dobra (`src/analise/artefactos.py`); registo de versões em `modelos/registo.jsonl`; `python -m src.analise.artefactos` lista e confere. Sem tabela nova nem script SQL. Revisão: o estado do Git passa a ler-se em UTF-8 (com um nome de ficheiro acentuado, a etapa falhava), e metadados ou registo ilegíveis dão RECUSADO com o nome do ficheiro. Emenda ao ADR-0010.
  - **RM8, só as cópias** (`ba31b4b`, `06e027a`, `6b8942c`, `c5169a2`, `2654d0b`, `6c57011`): `src/utils/copias.py`, com `guardar --destino` e `verificar --origem` (ADR-0024): `pg_dump -Fc` de `visuelle_origem`, `visuelle_dw` e `metabase_app` e `mongodump` de `reviews_amazon`, dentro dos contentores; manifesto com o SHA-256 e a impressão de cada base, tirada no mesmo instantâneo do dump; restauro em bases temporárias, comparação e remoção. Revisão: códigos de saída fiéis (2 quando uma base ou o Docker falham), recusas antes de criar a pasta e o teste do instantâneo.
  - **RC8, parte técnica, e E51** (`4fb67c7`, `1be8902`, `431b532`, `923620a`, `543f8c0`, `a89aa3f`): `src/utils/eliminar_titular.py` (simula por omissão) e lista de supressão fora do Git (`src/utils/supressao.py`), aplicada pelo `importar_origem`, pelo `importar_reviews` e pela extração; papel `etl_leitura` na origem (`src/bootstrap/configurar_leitura_origem.py`). Revisão: a linha de comandos recusa as bases principais (só `--permitir-base-principal` o permite) e lê todas as bases antes de escrever; a lista aceita BOM e para sem mostrar o identificador. Emendas ao ADR-0014, ao ADR-0001 e à P-03.
  - **E50, reprocessamento a partir da `raw`** (`460ff46`, `3fb4df5`, `d855086`, `83106b3`, `07e2946`): extrator da `raw` com a forma dos extratores da origem e do MongoDB; `python -m src.utils.verificar_reprocessamento` reconstrói os factos numa base temporária e compara-os com o DW por chaves naturais (EXCEPT nos dois sentidos). Revisão: recusas antes de ligar e base temporária apagada se a criação falhar. Emenda ao ADR-0002.
  - **E24, código da P-09** (`dadcae9`, `dabb36d`, `ce8afee`, `9b29ce6`, `79e3835`, `c53ee18`): `inicio_teste` e `periodos` em `src/analise/previsao.py`, com os valores da Fase 6 por omissão; script `src/analise/experiencia_atributo_2018.py`. Revisão: `prever` recusa um início fora das origens semanais e períodos mal formados, e o script recusa datas de referência anteriores a 2019-03-04. Emenda ao ADR-0011.
  - **RO7, RM7 e dashboards E28/E29** (`fcdb316`, `c13ec39`, `0d35530`, `51b4ff2`, `d3a6354`, `7a70f10`, `3916687`, `35c28d7`, `4ef68b8`, `6183ea5`, `942f4d2`, `f4c67d7`, `581a56d`): script 18 com `dw.vw_execucoes_falhadas`, `dw.vw_monitorizacao_modelo` (regra da P-08) e `dw.vw_loja_semana` com `produtos_vendidos_em_alerta`; `python -m src.agendamento` (mostra a tarefa semanal; `--registar`, `--remover` e `--verificar`); dashboard 1 ordenado pelo alerta, blocos «Como usar», coluna «Ficou no top-10% real?» no 2 e 2 cartões novos. Revisão: recusa do instantâneo da demonstração, «deriva» só no grupo A da P-08, e um `crontab -l` que falhe por outra razão deixa de levar a escrever um crontab novo. ADR-0025.
  - **E32** (`ab9c858`, `8a1928b`, `e35476c`, `ea78964`, `229ebef`, `339bfc2`): manifesto `database/dw/manifesto_sha256.csv`, exportado de `ctl.script_sql` só em leitura, e teste unitário que o compara com os scripts, na CI e no *hook*; `postgres:16.15` no Compose; testes dos pressupostos da importação da origem. Revisão: o manifesto aceita BOM, e a mensagem de script alterado pede o `--aceitar-alterados` nos DW já criados. Emendas ao ADR-0015 e ao ADR-0016.
- **Integração (`16a9067`):** dois conflitos resolvidos à mão (`src/main_etl.py`: o extrator dos dados mestre por omissão continua a aplicar a lista de supressão; `README.md`: ficam as secções da proteção de dados e do agendamento). O script 18 foi aplicado ao DW principal (`criar_dw --atualizar`), à base de demonstração e ao instantâneo; as 25 tabelas `dw`, `ml` e `ctl` do DW ficaram iguais às de 14/12, e o 18 entrou no manifesto. A etapa `deteccao` voltou a correr no DW principal (execução 129, que grava os 5 artefactos): as tabelas da deteção só mudaram no `execucao_id`. Com o Metabase configurado e provisionado de novo, o `verificar_fase7` dá 13/13, com 49 cartões.
- **Experiências** (uma execução cada, só de leitura, com o resumo MD5 das tabelas de resultados igual antes e depois e a leitura confirmada pela revisão cética; textos a publicar em `docs/auditoria/2026-12-14-excelencia/resultados_*.md`):
  - **P-10** (`b2b40f2`, `d7fd5b0`, `9f50cdc`): confirmada. O M2 ordena melhor do que a decisão revelada da empresa (o stock até D+14), em 2018 e 2019, no Spearman e no top-10 %; a célula com menos margem é a de 2019 no top-10 % (+0,092 [+0,004; +0,184], 3 de 4 cortes). Os cortes não são novos e o resultado era o provável.
  - **P-11** (`63f4ded`, `ac625f6`, `172345c`): descritiva. Entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 23,4 % a 44,7 % e a cobertura de 84,2 % a 55,3 %; no atributo, a persistência acima da taxa de base mantém-se em toda a grelha de L. O P90 e o limiar 3 não mudam.
  - **P-12** (`d836b34`, `7869438`, `c719d96`): o intervalo de 80 % do M2 está calibrado em 2018 (79,8 %) e cobre menos do que o nominal em 2019 (74,5 %), sem assimetria clara: a ligação à deriva não se sustenta. A parte B não foi executada.
  - **P-14 a P-18** (`15cef60`, `5aa1e1f`, `2678392`, `082d041`, `bcf4ad0`): descritivas. Os talões são o grupo de maior peso no M2 (P-15), a sazonalidade anual é moderada nos três tipos (P-16), a P-05 e a H1 são robustas à configuração e a H2 fica refutada em todas (P-17), e os erros por segmento publicam-se só com o n (P-18).
  - **P-21** (`eb39e6d`, `d37c767`, `98e83b7`, `4fad334`): A igual, B reprodução exata, C IC estável à semente, D coerente. Não é uma verificação independente: usa as mesmas definições e foi escrita pelo grupo.
  - **P-08** (`fd68bc5`, `e4c69af`, `7837766`, `84c3c70`, `bb35ade`): «o mecanismo comporta-se como descrito» (*a* = 16,4 %, *s* = 58,6 %), com a ressalva de que não é validação na mesma frase. A revisão declarou um desvio sem efeito na leitura: o cartão da monitorização correu no Metabase antes da execução.
  - **P-09** (`0887c01`, `b9228ef`, `bc02e2c`): **H3 refutada.** No 2.º semestre de 2018, o ganho do momentum a 1 semana face ao sazonal ingénuo é +0,034 [−0,039; 0,083] na categoria, −0,059 na cor e −0,014 no tecido: o ganho de 2019 não se repete e fica demonstrado só nas origens que orientaram o desenho.
- **Decisões:**
  - o RO7 fica **parcial**, e não implementado: o aviso é passivo, e o requisito pede notificar as falhas, o que precisa de um canal que o projeto não tem (emenda ao ADR-0025);
  - o RM9 passa a **implementado** para os modelos de produto do corte operacional, sempre com o âmbito escrito; o RM7, o RM8 e o RC8 ficam **parciais**. Balanço: 31 implementados, 4 parciais e 0 não implementados, em 35;
  - a P-09 muda o tom do resultado do momentum em todos os documentos: «ganho nas origens de 2019, que orientaram o desenho; não se repete no 2.º semestre de 2018 nem em dez/2019–fev/2020». O resultado de 2019 não se apaga, e os resultados principais (P-04 a P-07) não mudam;
  - a P-13 fica retirada; a hipótese do fim dos lançamentos fica «não testada».
- **Propagação nos documentos desta sessão:** emendas datadas aos ADR-0001, 0002, 0010, 0011, 0012, 0014, 0015, 0016, 0017, 0018, 0019, 0020, 0023, 0024 e 0025; índice dos ADR com o ADR-0024 e o ADR-0025; emenda à P-03 e estado do programa em `docs/ideias.md`; rastreabilidade (secção 4, requisitos de produção); notas, perguntas difíceis e roteiro da apresentação; documentos das Fases 5, 6 e 10; README. O relatório é propagado pelos donos dos capítulos e dos anexos.
- **Testes** (corridos pelos implementadores e pelos revisores; cada componente visto primeiro a falhar):
  - RM9: 10 unitários novos; RM8: 21 unitários e 2 de integração; RC8 e E51: 50 unitários e 6 de integração; E50: 21 (7 unitários, 13 de integração e 1 `completo`, a demonstração da P-07: lidas 1 276 674, facto 6 433); E24: 30 unitários e 4 de integração (47 446 previsões e 126 métricas iguais bit a bit; `verificar_fase6` 13/13); operação: 23 unitários do agendamento, 12 de integração numa base temporária, 7 unitários e 5 de integração novos em `tests/test_fase7_metabase.py` e 3 da P-08 no DW principal (2 538, 102 e 84 janelas); E32: 33 unitários;
  - `ruff check src tests` sem erros em todos os ramos; o *hook* correu a bateria unitária em cada commit com código;
  - depois de acrescentar o 18 ao manifesto: `pytest tests/unitarios/test_scripts_sql_aplicados.py`, 10 passed;
  - as contagens totais publicadas (testes, ADR, scripts e cartões) recontam-se no fecho, com uma bateria completa datada.
- **Revisões céticas do relatório e revisão final de coerência:** nos cinco blocos de capítulos, correções sem mudar números nem leituras (datas da 7.8: a P-21 a 14/12 e a primeira tentativa da P-17 sem resultados; rótulos da P-08 distintos da H1 e da H2 da P-06; descrição da `vw_execucoes_falhadas` e RO7 parcial no cap. 7; fórmula do intervalo da P-12 no G.10; ressalvas da P-08, da P-09 e da P-10 na mesma frase). Na revisão final: estados do RM8 e do RM9 no cap. 5; reprocessamento a partir da `raw` (E50) e papel `etl_leitura` ainda não ativado (E51) nos cap. 5 e 6; 17 objetos do Metabase, 11 vistas e 18 scripts do DW (contados por SELECT só de leitura a 15/12/2026) e 49 cartões (contados em `DASHBOARDS`) nos cap. 3, 4, 5 e 8, na conformidade e nas Figuras 3.2, 3.3, 5.2 e 7.1 (PNG e SVG gerados de novo); Anexo A gerado de novo, com as duas vistas do script 18 e 22 descrições curadas em `A_descricoes.csv`; referência Gneiting & Raftery (2007), com o DOI confirmado; sigla H3; listas das experiências executadas (P-08 a P-12, P-14 a P-18 e P-21) nos cap. 9 e 10; numeração das tabelas, figuras e secções do cap. 7 na rastreabilidade, no ADR-0020 e em `docs/ideias.md`; nota de numeração no registo da P-22 e nota de implementação na P-08; pergunta 75 (validação «parcial» de 2018 contra 2018s2); `fase7_metabase.md` e `fase0_ambiente.md` com o estado de 15/12; lâminas (`gerar_laminas.ps1`) com os estados de 15/12 e a H3 refutada (o pptx gera-se no fecho). `relatorio verificar`: 9/9.
- **2026-12-15 — P-20 e P-22 publicadas** (textos tal como saíram, com o que já se sabia): P-20 (E27), H1 confirmada (42, 5 e 0 dos 47 cartões até 1 s, de 1 a 10 s e acima de 10 s, pela API em `127.0.0.1`, desvio declarado) e H2 refutada (a carga inicial usa `Index Scan` na chave primária, não `Seq Scan`), com a causa medida para o ADR-0020 («Incremental Sort») e os tamanhos e fatores de amplificação, no RO5, na Tabela 1.2 (5 V; `tab-1-3`), na Tabela 8.10 nova, no H.7 do Anexo H, numa nota datada no ADR-0020, na referência Nielsen (1993) e em 4 números-chave; P-22 (E23), «não equivalente» pela regra registada (difere só `ctl.script_sql`, SHA-256 de 6 scripts por fins de linha; tabelas de negócio e coleções iguais pelo critério; começou com uma pré-condição falhada, desvio declarado), na secção 7 de `docs/validacao_e2e.md`, nas Tabelas 8.12 e 8.14 (antes 8.11 e 8.13), no §8.6, no §9.2.5, no cap. 10, no O8 da Tabela 3.10, no Resumo e no Abstract, no F.7 e no H.1, H.2 e H.6; estado do programa em `docs/ideias.md`. Na revisão cética: soma dos tempos da P-22 no §8.6 separada dos 27 comandos; «5 a 7 s» da vista datados (10/11/2026) nos cap. 5 e 7, ao lado dos 3,8 a 5,1 s da P-20; retrospetiva e §9.1 do cap. 9 com a P-22 e a P-20; terceira coluna da Tabela 8.12 anunciada no texto. `relatorio verificar`: 10/10.
- **Seguinte:**
  - bateria completa (por omissão, `completo` e `lento`) e verificadores; só depois recontar as contagens publicadas (E37);
  - ~~E04 (mapa das ADR no cap. 3)~~: feito (Tabela 3.3, ADR-0001 a ADR-0025);
  - ativar o papel `etl_leitura` na origem principal (`.env` e `configurar_leitura_origem`), com o acordo do grupo, e repetir a bateria rápida, o `verificar_fase4` e um micro-lote;
  - execução real das cópias sobre as quatro bases, uma de cada vez; a comparação dos cinco factos do E50 com o DW principal, se houver tempo;
  - recriar os contentores com a tag `postgres:16.15` (sem rede: `docker tag postgres:16 postgres:16.15` antes do `up -d`);
  - capturas novas dos dashboards (E30) e lâminas;
  - P-19, P-20, P-22 e P-23;
  - número do grupo, ensaios, *merges* e etiquetas e envio do e-mail até 20/12/2026.

## 2026-12-18 e 19 — Fecho: P-19, Etapa 5, revisão de publicação e bateria final

- **Contexto:** últimos dois dias antes da entrega, no ramo `excelencia`; as decisões de conteúdo foram do grupo.
- **P-19 publicada (E26):** o estado antes de correr e as decisões de interpretação ficaram registados antes de qualquer medição (`cddfa96`); script de medição e testes das funções puras (`d74952c`); medição a 18/12, um passo de cada vez, só nas bases temporárias `visuelle_dw_teste_pico` e `visuelle_dw_teste_carga`, apagadas no fim, com o DW principal e a demonstração iguais (`5499a5d`):
  - semana de pico (49 475 talões): r_tempo 1,64 para r_linhas 2,19, aproximadamente proporcional (H1 confirmada);
  - carga inicial: pico do processo de 451 a 1 596 MB, linear nas linhas (R² 0,9999; 477 MB por milhão de talões); 8 GB a ≈ 17 M e 16 GB a ≈ 34 M de talões, por extrapolação linear, não medida (H2 confirmada);
  - incrementos: 0,065 s por mil talões, contra 0,030 na carga em massa (H3 confirmada);
  - as revisões céticas (`6e01546`, `ef9b521`, `2804097`) recalcularam as leituras a partir dos CSV, corrigiram o número de verificações (21) e publicaram dois desvios sem efeito na leitura: uma compilação do relatório e a bateria unitária de um *hook* correram durante lotes da medição;
  - no relatório (`9eb8c4a`): tabela «Caminho de escala» (§1.4), Anexo H.8 com o texto registado e os desvios, cap. 9, `docs/fase10_microlotes.md` §4.2 e `docs/enquadramento_5v.md`; 9 números-chave novos (77, todos conferidos).
- **E47 e E49** (`396205d`, 18/12):
  - E47 (menos duplicação): o cap. 8 passou de 16 para 14 páginas e o Anexo E de 5 para 4, trocando repetição por remissões no ponto de uso, sem perder nada datado; as contagens de testes da §8.3 passaram a vir de `E_dados.typ`; saíram duas tabelas redundantes do cap. 8;
  - E49 (BPMN): Fig. 6.5 (integração das reviews, passo a passo como no código) e Fig. 4.2 (ciclo semanal de decisão proposto, uma raia por perfil); `bpmnlint` sem erros;
  - no mesmo commit, as 96 perguntas difíceis com a versão de 20 s (E19) e o roteiro da demonstração (E22). `relatorio verificar`: 10/10.
- **Etapa 5** (`9eb8c4a`, 19/12):
  - capturas de 19/12/2026 dos 7 dashboards, com os 49 cartões e as mudanças de 15/12 (E30);
  - Anexo J (novo): o topo de cada dashboard em página horizontal, a partir das mesmas imagens;
  - lâminas geradas de novo, com as capturas novas;
  - plano B gravado de novo a 19/12/2026 (3 min 38 s, sem som), incorporado numa lâmina oculta; o vídeo de 11/12 ficou guardado fora da pasta;
  - `relatorio verificar`: 10/10.
- **ADR** (`dacf4b5`): o relatório passa a contar 25 ADR (cap. 3, 4, 8 e 10 e siglas), e o cap. 3 distingue os retroativos (0001 a 0018 e 0023), os das auditorias (0019 a 0022) e os do programa de excelência (0024 e 0025). Emenda de 2026-12-19 ao ADR-0005, com os tempos publicados dos micro-lotes (52 s com as tendências e 232 s com a deteção, a 2026-12-10); no ADR-0018, a validação junta as duas medições. Nenhum ADR novo.
- **E21, revisão de publicação** (`docs/auditoria/2026-12-19-revisao-publicacao.md`, `eec5b3f`): revisão interna, só de leitura e com apoio de IA, da privacidade e das condições de utilização, antes de o trabalho passar a público depois do prazo, por decisão do grupo. Cobriu 307 commits, 1 524 blobs, as refs remotas, os PR, a *release* e as execuções do GitHub Actions. Correções em commits próprios:
  - `bc7b7fe`: o utilizador do Windows passa a `<utilizador>` nas evidências de 15 a 18/12;
  - `61dad47`: auditorias com a voz do grupo (contas por contagem; «decisão do grupo»);
  - `aa034cc`: condições do Visuelle 2.0 verificadas a 19/12/2026 (o grupo adota a leitura mais prudente: uso não comercial, citação e nenhuma redistribuição dos dados), emenda ao ADR-0014 e licença das fontes Carlito;
  - `6d3604f`: o verificador do relatório lê os autores da capa, sem nomes no código, e o *hook* recusa ficheiros com o caminho da pasta pessoal;
  - `eec5b3f`: anexo «Índice» e cap. 9 com «privado até ao fim do prazo». A licença, os materiais da UC e a autoria dos commits ficam para decisão do grupo, com as opções de cada ponto.
- **Disco e stack:** o disco do computador tinha ficado sem espaço. O disco virtual do Docker foi compactado, de 57,6 para 48,0 GB, com a stack parada e reposta. A impressão digital do DW principal (contagem e soma de `hashtext` de 25 tabelas) ficou igual à de 15/12/2026: nada se perdeu.
- **Bateria final** (19/12/2026, computador do grupo; registo em `docs/auditoria/2026-12-19-bateria-final.md`):
  - 1.ª passagem no `eec5b3f`: na bateria por omissão, 948 aprovados, 4 falhados, 3 erros e 1 ignorado (46 min 29 s); tudo o resto passou;
  - as falhas e os erros estavam todos em `tests/test_reprocessamento.py`: um defeito de integração entre o E50 e o RC8, juntos por *cherry-pick* a 15/12. O RC8 passou a lista de supressão como 4.º argumento de `FonteInterna.extrair`, e o extrator da `raw` ficou com 3 argumentos e sem a lista. Só os testes de integração o mostravam; o teste unitário fixava a assinatura antiga. O `verificar_reprocessamento` parou com o mesmo erro;
  - correção (`fe2534d`): o extrator da `raw` tem o contrato do da origem e aplica a lista aos talões (um titular eliminado não volta num reprocessamento); o teste unitário passa a exigir a assinatura de `FonteInterna.extrair` (vermelho antes, verde depois) e há um teste de integração novo (com um cliente na lista, a origem e a `raw` dão as mesmas linhas, sem ele);
  - 2.ª passagem da bateria por omissão no `fe2534d`: 956 aprovados e 1 ignorado (46 min 27 s).
- **E37 e E53:** as contagens publicadas foram recontadas numa só passagem com os números da bateria final, sem mudar resultados técnicos, no relatório, nos anexos gerados e nos documentos da defesa: 970 testes (969 aprovados e 1 ignorado; 712 unitários), 25 ADR, 18 scripts SQL do DW, 7 dashboards com 49 cartões e 35 requisitos (31 implementados e 4 parciais). Os números de 11/12/2026 ficam como registo datado onde aparecem como tal. A passagem final de paginação e acabamento tipográfico do relatório (E53) faz-se sobre o texto já recontado, antes de compilar o PDF final.
- **Decisões:**
  - os números publicados são os da bateria de 19/12/2026 (a 2.ª passagem por omissão no `fe2534d`, com os `completo` e os `lento` da 1.ª), e não os de 11/12;
  - o `verificar_reprocessamento` na escala completa não se dá como corrido: depois da correção, faltou espaço em disco para a base temporária com todos os factos. A correção fica coberta pelos testes de integração numa base temporária pequena;
  - nova pergunta difícil 97 («A bateria final encontrou algum defeito?»).
- **Testes corridos e resultado:**
  - 1.ª passagem (`eec5b3f`): `pytest` como acima; `-m completo` 6 aprovados (18 min 05 s); `-m lento` 7 aprovados (8 min 49 s; recria a `visuelle_origem`); `-m unitario` 711 aprovados e 1 ignorado (2 min 27 s); verificadores 30/30, 18/18, 13/13, 13/13 (7 dashboards e 49 cartões com dados) e 14/14; `ruff` sem erros; base de demonstração em 2019-10-28;
  - correção: `pytest tests/test_reprocessamento.py` 21 aprovados (5 min 04 s); o *hook* correu os unitários: 711 aprovados e 1 ignorado;
  - 2.ª passagem (`fe2534d`): 956 aprovados e 1 ignorado; CI no GitHub: `ruff` e 708 aprovados com 4 ignorados (os 3 a mais precisam do Typst e da fonte Carlito);
  - total: 970 testes, 969 aprovados e 1 ignorado (o do pandoc, como a 11/12).
- **Seguinte:**
  - correr o `verificar_reprocessamento` na escala completa, quando houver espaço em disco;
  - P-23 (reprodução noutra máquina, por outra pessoa da equipa): em curso; registar a leitura quando fechar;
  - decisões do grupo sobre a publicação (licença, materiais da UC, autoria dos commits);
  - e-mail de entrega a 20/12/2026.

## 2026-12-19 (fim da tarde) — P-23: reprodução noutra máquina, por um membro do grupo

- **O que se fez:** um membro do grupo reproduziu o sistema final na sua máquina (Windows 11, Intel Core i9-14900HX, 29,7 GB de RAM; 32 CPU e 14,5 GiB no Docker/WSL2), seguindo o README do commit `e23624a`, a 19/12/2026, das 11:30 às 13:55 UTC, e devolveu a pasta num zip (SHA-256 `797b6e27…`, guardado fora do Git). O grupo conferiu o formulário, os 42 logs e o JSON, refez a comparação das impressões digitais e correu o `contar.py` sobre o DW principal (37 tabelas iguais à referência de 15/12). Publicado em `docs/auditoria/reproducao-membro-2026-12-16/` (`resultados.md`, `registo.md`, `logs/`, `contar_20261219.json` e `contar_20261219_dw_principal.json`).
- **Resultado:** leitura **«reproduzida com desvios»**. Critério cumprido nas quatro partes: verificadores 30/30, 18/18, 13/13 e 14/14; 32 de 32 contagens; `pytest -m unitario` com 587 aprovados e 2 ignorados (Typst e pandoc em falta); 10 de 10 grandezas. Impressão digital: 31 tabelas iguais e 6 diferentes (as previsões por atributo, as duas comparações desses modelos e três tabelas da deteção e da sensibilidade, sem diferença à precisão impressa); nos ganhos e IC impressos, só o ETS na categoria muda na 3.ª casa (6 dos 9 números da sua linha na Tabela 7.10); as outras colunas do Anexo G não se compararam. Cerca de 45 min de execução e 2 h 25 min de relógio.
- **Desvios ao README:** tipos 4 e 1 (com a saída redirecionada para `Tee-Object`, o `experiencia_robustez` falhou com `UnicodeEncodeError` ao imprimir «−» em cp1252, depois de gravar os resultados; resolvido com `PYTHONUTF8=1` na sessão) e tipo 2 (comandos que imprimem carateres fora de cp1252 sem configurar a saída; fica como limitação, código congelado).
- **Desvios ao pré-registo (declarados):** terminou a 19/12, depois do prazo de 18/12 às 12h00, sem oferta registada até 16/12; reproduziu-se o `e23624a`, e não a ponta (sem mudanças de código nos passos reproduzidos); a pessoa recebeu também a mensagem do grupo; o formulário chegou sem as secções D e E (a E foi registada pelo grupo depois da entrega, e não por quem reproduziu), com a linha 22 de B repetida e sem a linha 25.
- **Decisões:**
  - ler o resultado pela regra de leitura, apesar do prazo, porque o pedido e o novo prazo (19/12 às 20h00) foram fixados na noite de 18/12, antes de qualquer resultado, e não houve nenhum defeito do tipo 3; declarado no registo, no `resultados.md` e no relatório;
  - o desvio da codificação não se conta como tipo 3: o trabalho do passo ficou gravado, na consola sem redirecionar o comando não falha, e o contorno não mudou código; a leitura alternativa («não reproduzida») fica escrita;
  - a secção E (declaração) foi preenchida pelo grupo depois da entrega, com a nota de que não foi escrita por quem reproduziu; a D fica por preencher;
  - o `registo.md` e o `contar_20261219.json` publicam-se com a dupla codificação desfeita (transformação exata e declarada); os logs ficam como chegaram;
  - o relatório passa a dizer que o ETS difere na 3.ª casa «entre máquinas», e não só «entre Windows e Linux».
- **Mudanças:** README (saída em UTF-8 no Windows; requisitos medidos da P-23 ao lado da P-22; notas nos passos 10 e 12; linha de estado); relatório (tabela «Estado da construção e da validação», §8.6, legenda dos estados do cap. 8, «Limitações da validação» e «Diferença numérica entre máquinas» do cap. 9, revisão retrospetiva, cap. 10, objetivo O8 e programa de excelência no cap. 3, conformidade, Resumo e Abstract, Anexo H); `docs/ideias.md` (resultado da P-23 e estado a 19/12); rastreabilidade; notas e perguntas da defesa (83 atualizada; 98 nova); roteiro da demonstração; nota na revisão de publicação.
- **Testes corridos e resultado:** `python -m src.utils.relatorio verificar`: 10/10. Não se correu o `pytest` (a reprodução não muda código, e havia uma verificação pesada a correr no Docker).
- **Seguinte:**
  - se quem reproduziu enviar a secção D e a linha 25 de B, juntá-las num commit à parte;
  - commit desta publicação quando o Docker estiver livre: os `.txt` dos logs fazem o *hook* correr os testes unitários;
  - corrigir, depois da entrega, os comandos que imprimem carateres fora de cp1252 (`sys.stdout.reconfigure`) e o código de saída do `experiencia_robustez`.

## 2026-12-19 (fim da tarde) — Reprocessamento na escala completa

- **Feito:** com o disco C: em 2,7 GB livres, compactou-se o disco virtual do Docker (`fstrim`, paragem do Docker e do WSL, `Optimize-VHD` numa sessão com privilégios de administrador): de 58,8 para 50,6 GB, em cerca de 1 min. A seguir correu o `python -m src.utils.verificar_reprocessamento` (código do `fe2534d`), das 17:41 às 17:47 UTC: os cinco factos reconstruídos só a partir da `raw`, sem a origem nem o MongoDB, são iguais aos do DW principal nos dois sentidos (5 398 331 linhas, 0 diferenças, 6 min 17 s); a base temporária apagou-se no fim.
- **DW principal:** a impressão digital da linha inteira tinha mudado em 7 tabelas desde a manhã, porque os testes `completo` da bateria final repetem a cadeia sobre o DW principal (0 linhas novas nos factos) e recalculam as tabelas de análise com um `execucao_id` novo. Sem as colunas técnicas (`contar.py` da P-23), as 37 tabelas ficam iguais à referência de 15/12.
- **Publicado em:** §8.4 e tabela de estado do cap. 8, Anexo E (texto da bateria final e Tab. E.4), `docs/auditoria/2026-12-19-bateria-final.md` (§7, com a tabela por facto), evidência em `docs/auditoria/evidencias/2026-12-19-verificar-reprocessamento.txt`, README, rastreabilidade (E50), `docs/ideias.md` e notas.
- **P-23, secção E do formulário:** preenchida pelo grupo («sim», 19/12/2026), com a nota, no próprio `registo.md`, de que não foi escrita por quem reproduziu; os textos que diziam que faltava passaram a dizê-lo.
- **Seguinte:** redução do relatório (só o irrelevante e o redundante; a preparação da defesa sai do relatório).

## 2026-12-19 (noite) — Redução do relatório

- **Feito:** o relatório passou de 299 para 279 páginas (corpo de 187 para 175; anexos de 91 para 83), tirando só o irrelevante e o redundante, com o nível igual ou melhor. A preparação da defesa saiu toda (D-14, R1, R8, calendário de fecho, lâminas, plano B e ensaios); a cronologia interna ficou numa síntese junto da Figura 3.1; cada redundância ficou no sítio canónico, com remissão nos outros. Saíram 12 labels (8 tabelas e 4 secções de anexos), nenhuma citada.
- **Decisões:** a D-14 não se renumera (o relatório diz «D-01 a D-13» e a D-14 fica em `docs/ideias.md`); 23 propostas rejeitadas, porque cortavam porquês, limitações, publicações obrigatórias de pré-registos ou anexos gerados; as duas revisões adversariais encontraram 18 problemas distintos (4 importantes, de honestidade), todos corrigidos. Pormenores em `docs/auditoria/2026-12-19-reducao-relatorio.md`.
- **Mudanças fora do relatório:** 16 remissões numéricas em `docs/rastreabilidade.md`, `docs/apresentacao/` (notas, perguntas difíceis e roteiro), ADR-0005, ADR-0020 e `docs/fase10_microlotes.md`.
- **Testes corridos e resultado:** `python -m src.utils.relatorio verificar`: 10/10 (279 páginas, 14,3 MB, 77 números-chave, 54 referências); `pytest -m unitario tests/unitarios/test_relatorio.py`: 36 aprovados.
- **Seguinte:** commit da redução; acertar as remissões e as contagens de páginas nas lâminas e nos rascunhos de e-mail, fora do Git.

## 2026-12-20 — Grupo 7, repositório público e versão entregue

- **Feito:** o docente indicou o número do grupo: 7 (Tabela 3.1; assunto do e-mail «(Grupo 07)», no formato de dois dígitos do enunciado). O grupo tornou público o repositório; o relatório passa a dar o URL no §8.1 e no índice dos anexos, com a versão entregue identificada pela etiqueta `v1.0`. O código não é entregue por e-mail.
- **Decisão do grupo:** integrar os PR #11 a #16 no `main` (estava 191 commits atrás do ramo `excelencia`) e criar a etiqueta `v1.0` no commit final.
- **Testes corridos e resultado:** `relatorio verificar`: 10/10, 279 páginas (compilado numa pasta à parte, porque o PDF de `build/` estava aberto num leitor).

## 2026-12-20 — Esquemas DFM

- **Pedido do grupo:** nas aulas usou-se a notação de Golfarelli (*Dimensional Fact Model*), e o relatório só tinha o nível lógico, à maneira de Kimball. O grupo aprovou acrescentar o esquema conceptual dos 7 factos, seguindo o artigo que o docente disponibilizou (Golfarelli, Maio & Rizzi, 1998); P-24 em `docs/ideias.md`. Ramo `dfm-golfarelli`, a partir do `main`.
- **Feito (texto):** cap. 5, «Modelação dimensional»: abertura com os dois níveis; subsecção «Esquema conceptual: o Dimensional Fact Model» (porquê, notação, método do §5 do artigo, hierarquias partilhadas e, por facto, só o que o DFM mostra e a estrela não: exceções de aditividade e operadores, arcos opcionais, atributos não dimensionais, dimensões degeneradas); subsecção «Do esquema conceptual ao esquema lógico» (tradução para a estrela, esquemas compatíveis e matriz de barramento); remissão às figuras no parágrafo da tabela de aditividade (Anexo A, A.4). Fora do cap. 5: referência APA, sigla DFM, conformidade (entregável 5 e técnicas das aulas), linha nova na tabela das técnicas das aulas (cap. 4), nota de 2026-12-20 e pergunta no ADR-0002, rastreabilidade (E5 e 1.11), notas e pergunta 99 da defesa.
- **Decisões:**
  - 8 esquemas de factos para as 7 tabelas: `fact_previsao` tem dois grãos, e no DFM cada medida tem uma só definição (Def. 2);
  - os esquemas são uma reconstrução, desenhada a partir do DW implementado, e o relatório di-lo; não mudam nenhuma tabela, número nem resultado;
  - o DFM descreve o DW tal como está: a loja fica sem hierarquia; o mês e o trimestre só entram porque a `dim_data` os permite calcular; os factos semanais usam a hierarquia contraída à semana, ao ano ISO e ao n.º da semana (regra I19);
  - as restrições que a notação de 1998 não representa (dependências entre dimensões; soma só dentro do mesmo tipo de atributo) vão para as legendas;
  - a subsecção do DFM fica depois dos quatro passos de Kimball, que fixam os factos e o grão, e antes da estrela;
  - as três figuras entram no relatório em Typst nativo (o cap5.typ importa o desenho de cada `fig5_dfm_*.typ`), e não como SVG: no SVG, cada letra é um traçado, e com os três SVG o PDF passava a 15,2 MB, acima do limite de 15 MB do verificador. Em nativo, o texto das figuras fica texto e o PDF tem 14,4 MB. Os `.svg` continuam a ser gerados de cada `.typ`, para pré-visualização e para a apresentação.
- **Integração:** a legenda da figura dos resultados analíticos perdia o «;» depois de uma remissão (no Typst, `#ref(...);` consome o ponto e vírgula; passou a `\;`); o título «3. Dimensões.» ficava sozinho no fim de uma página e passou a ficar com a lista que o segue; o §5.8 dizia que `fact_opiniao_atributo` só tem «medidas aditivas», o que contradizia a Tabela A.4 e o esquema da OPINIÃO ONLINE, e passou a «contagens e somas», que se somam entre semanas (exceto `n_produtos`), mas não entre atributos.
- **Testes corridos e resultado:** `relatorio verificar` (compilado numa pasta à parte): 10/10, 285 páginas, PDF com 14,4 MB. As três figuras ficam nas páginas 71 a 73 do relatório, cada uma no topo da sua página, com texto por baixo; revisão visual das páginas 68 a 75 sem páginas meio vazias nem sobreposições.
- **Revisão adversarial dos esquemas (dois revisores):** todos os pontos confirmados contra o artigo, o DDL e o DW (consultas só de leitura) foram corrigidos. Figuras: na PREVISÃO DE PRODUTO, o percentil previsto passa a ter linhas sem rótulo também para a data de origem, a de corte e a classe de alerta (não se agrega em nenhuma dimensão), e o «+AVG» passa a valer para o valor previsto e o real (somam-se entre produtos); rótulos dos operadores por baixo da sua linha quando ficavam entre duas linhas, e com o tamanho dos nomes (6,3 pt); «nome do feriado» em vez de «feriado» (o arco opcional é o de `nome_feriado`; `feriado_nacional` não tem nulos); ano ISO acima do n.º da semana também em COMPRA. Texto: o índice do Google Trends deixa de se dizer «normalizado ao máximo de cada termo» (80 dos 93 termos com dados chegam a 100; os outros 13 ficam entre 27 e 98), também na tabela de aditividade do Anexo A (A.4) e na pergunta 99; o termo do Google Trends deixa de se dizer enxertado; quase-árvores em vez de árvores; tradução para a estrela corrigida (chaves de `fact_compra`, do relatório, da tendência e da previsão; tabelas de dimensão das dimensões conformadas); remissões «§» e «Def.» declaradas como do artigo; compatibilidade estrita (Def. 7) em vez de compatibilidade por contração; denominador da quota das reviews como exceção ao §5.5. Os números e resultados não mudam.
- **Fecho:** a mesma imprecisão sobre o Google Trends estava em texto anterior a este ramo (cap. 3, linha N1 da tabela das fugas; cap. 5, fontes; cap. 7, escala do Google Trends; cap. 9, limitações e fuga) e em duas respostas da defesa: «normalizado ao máximo da janela» passa a «escala fixada sobre toda a janela», com a contagem dos termos que chegam a 100 onde a frase a pedia. O argumento da fuga não muda: a escala de cada termo depende de semanas futuras. `relatorio verificar`: 10/10, 285 páginas, 14,4 MB.
- **Seguinte:** integração do ramo `dfm-golfarelli` no `main`, etiqueta `v1.0` no novo commit e PDF final para o envio.
