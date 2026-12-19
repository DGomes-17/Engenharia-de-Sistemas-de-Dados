# P-23 (C14) — Reprodução noutra máquina, por um membro do grupo, seguindo o README: resultados (19/12/2026)

Pré-registo: P-23 em `docs/ideias.md`, no commit `8abf2e7` (14/12/2026, 23:12 UTC), antes de pedir a reprodução.
Até hoje, o texto da P-23 só mudou na data da linha «Estado» (de 15 para 14/12, a data do commit), o que não muda a
regra. O material para quem reproduz (`guia.md`, `registo.md` em branco e `contar.py`) entrou no commit `e23624a`
(15/12/2026, 12:53 UTC) e não mudou desde então.

**Leitura, pela regra registada: «reproduzida com desvios».** O critério de sucesso cumpre-se nas quatro partes:
verificadores 30/30, 18/18, 13/13 e 14/14; as 32 contagens do Anexo A iguais; `pytest -m unitario` sem falhas (587
aprovados e 2 ignorados); e as 10 grandezas de referência iguais. Há desvios dos tipos 4 e 1 (a codificação da saída
redirecionada para ficheiro, no Windows) e um do tipo 2 (o comportamento do código que levou a essa falha), todos
listados no §6. O grupo não classifica nenhum como tipo 3 (§6, desvio 1, com a leitura alternativa), e não há
perguntas registadas.

**Desvios ao pré-registo, declarados ao mesmo nível (§2).** A reprodução terminou a 19/12/2026, depois do prazo
registado (18/12 às 12h00), e não houve oferta registada até 16/12: pela letra da regra, a leitura seria «não
feita». Reproduziu-se o commit `e23624a`, de 15/12, e não a ponta do ramo. Quem reproduziu recebeu também uma
mensagem do grupo. O formulário chegou sem as secções D e E (a declaração) preenchidas; a E foi depois registada pelo grupo.

Esta é uma reprodução por um membro do grupo, na sua máquina, seguindo o README. Quem a fez não participou na escrita
do README nem nas execuções de referência, mas já tinha instalado uma versão anterior do sistema.

## 1. Commit, máquina e horário

- **Commit reproduzido:** `e23624a6c63d415db4bfd0fa6be62cc32aa0e646` (15/12/2026, 12:53 UTC), confirmado com
  `git rev-parse HEAD` (registo, A) e no JSON (`ambiente.commit`).
- **Máquina** (registo, A): Windows 11 Home 10.0.26300; Intel Core i9-14900HX, 24 núcleos (32 lógicos); 29,7 GB de
  RAM; Docker 29.8.1, com 32 CPU e 14,5 GiB atribuídos ao Docker/WSL2; Python 3.14.7; Git 2.54.0. Disco livre: 71,4 GB
  no início e 55,6 GB no fim.
- **Dados:** CSV do Visuelle 2.0 do formulário oficial (cópia própria) e os dois ficheiros das Amazon Reviews 2023 do
  URL oficial. O `integridade verificar` e o manifesto do `importar_reviews` confirmaram-nos (`logs/03b_integridade.txt`,
  `logs/10c_importar_reviews.txt`).
- **Instalação anterior:** havia contentores e volumes de uma versão anterior (outubro–novembro de 2026), apagados
  antes do passo 2 (registo, A). Os logs `02a_compose_up.txt` e `10a_mongo_up.txt` mostram a transferência das imagens
  `postgres:16.15` e `mongo:8.0.34` e a criação da rede, dos contentores e dos volumes: a stack foi criada de raiz.
- **Horário (UTC):** 19/12/2026, das 11:30 às 13:55 (2 h 25 min de relógio). O clone e os dados foram preparados a
  18/12, fora deste tempo.

## 2. Desvios ao pré-registo

Declaram-se sem reescrever o registo. Nenhum muda o critério, que se aplicou como estava.

1. **Prazo.** O registo dizia «Só se faz se um membro do grupo se oferecer até 16/12 e se terminar até 18/12 às
   12h00» (`docs/ideias.md`, P-23, «Estado») e «Não feita: ninguém disponível até 16/12, ou sem conclusão até 18/12
   às 12h00» (regra de leitura); o `guia.md` repete-o. Não há registo de uma oferta até 16/12. A reprodução foi
   pedida na noite de 18/12, por uma mensagem do grupo (fora do Git, por ter nomes) com prazo de 19/12 às 20h00, e
   correu a 19/12, das 11:30 às 13:55 UTC. O calendário do programa ajustado a 15/12 passou o congelamento do código
   para 19/12 (cap. 3 do relatório), mas nenhum registo no repositório mudou o prazo da P-23.
   **Pela letra da regra, a leitura seria «não feita», e o relatório não mudaria.** O grupo decidiu ler e publicar o
   resultado pela regra de leitura, por três razões: o pedido e o novo prazo foram fixados antes de qualquer
   resultado (na noite de 18/12, já depois do prazo registado); o prazo servia, na leitura do grupo (o registo não o
   escreve), para que um defeito do tipo 3 ainda pudesse ser corrigido com as regras do programa, e o grupo não
   classifica nenhum como tal (§6, desvio 1); e o registo manda publicar seja qual for o resultado. A escolha é do
   grupo e fica escrita aqui, no bloco «Resultado» da P-23 em `docs/ideias.md` e no relatório.
2. **Commit.** O registo pedia «a ponta do ramo `excelencia`, ou o `main` depois de integrados os PR», com o SHA
   registado antes de começar. Indicou-se o `e23624a`, que era a ponta do ramo a 15/12 (até às 14:08 UTC), porque é
   o commit que contém o material da P-23. A 19/12, às 11:30, a ponta já era o `9edd5c7`, 25 commits depois; o `main`
   continua no `6ca6eef`, de 11/11. O resultado vale para o `e23624a`; o §7 mostra o que mudou depois e porque não toca
   nos passos reproduzidos.
3. **Material além do registado.** O registo diz que quem reproduz recebe o repositório, os dados, o formulário e o
   script, «e nada mais». Recebeu também a mensagem do grupo, com: requisitos da máquina (16 GB de RAM e cerca de
   12 GB de disco); a ordem dos comandos com `*>&1 | Tee-Object` para guardar a saída; resultados esperados («1
   ignorado é normal: falta o pandoc»); uma estimativa de 3 a 5 h; e a regra de que as perguntas de logística, acesso
   ou dados não contam como desvio (o registo conta todas as perguntas). Foi o comando com `Tee-Object` que levou ao
   desvio 1 do §6. O formulário não regista nenhuma pergunta.
4. **Formulário incompleto.** A secção D (desvios e sugestões) e a secção E (a declaração «Segui só o README do commit
   indicado e este formulário; todas as ajudas estão em B e D») chegaram por preencher. Em B, a linha 22 aparece duas
   vezes (a mesma execução, com o tipo revisto de «4» para «4 e 1») e não há linha 25: a 3.ª execução do
   `experiencia_robustez`, a que correu até ao fim (`logs/08e_robustez_3.txt`), não tem hora, duração nem código de
   saída. **A secção E foi preenchida pelo grupo depois da entrega do formulário («sim», 19/12/2026), com uma nota
   no próprio `registo.md`: não foi escrita por quem reproduziu.** A secção D continua por preencher.
5. **Impressão digital com mais diferenças do que as previstas.** O registo admitia que «pode diferir nas linhas do
   `A_ETS`». Diferem 6 das 37 tabelas, com todos os modelos de regressão da previsão por atributo (§4). A impressão
   digital é descritiva e não entra no critério.
6. **Numeração.** O registo remete para `cap8.typ:449`, `cap8.typ:14`, `cap9.typ:152-157`, `cap10.typ:85` e
   `cap9.typ:120`; hoje, as mesmas passagens estão em `cap8.typ:443`, `:17`, `cap9.typ:170-179`, `cap10.typ:95` e
   `cap9.typ:140`. O «§9.2.5» é a secção «Limitações da validação» (`<sec-9-2-5>`).

## 3. Critério de sucesso

| Parte | Esperado (registo) | Obtido | Evidência |
|---|---|---|---|
| 1. Verificadores | `verificar_fase4` 30/30, `5` 18/18, `6` 13/13 e `9` 14/14 | 30/30, 18/18, 13/13 e 14/14, sem nenhuma FALHA; as corridas intermédias dos passos 7, 8 e 10 deram os mesmos totais | `logs/final_verificar_fase4.txt` a `final_verificar_fase9.txt`; `07b`, `08b`, `08c`, `10e` |
| 2. Contagens | as 32 do Anexo A | 32 de 32 iguais | `logs/final_contar.txt`, secção a); `contar_20261219.json` |
| 3. Testes unitários | `pytest -m unitario` sem falhas; registar o número e comparar com o README do commit | 587 aprovados, 0 falhados, 2 ignorados e 257 não selecionados (589 selecionados), em 267 s | `logs/final_pytest_unitario.txt` |
| 4. Grandezas de referência | 7 leituras com o mesmo texto; WAPE média de 2019 do M2 0,426 e do M0 0,490; IC de M2 − M0 [−0,097; −0,041] | as 7 leituras iguais; 0,426 e 0,490; [−0,097; −0,041] (10 de 10) | `logs/final_contar.txt`, secções b) e c) |

- **Parte 3.** Os 2 ignorados precisam de programas que não estavam instalados: o Typst (`tests/unitarios/test_relatorio.py`)
  e o pandoc. A comparação com o número de testes do README não se pode fazer: o README do `e23624a` só diz «≈ 3 min»,
  sem o número. Fica registado: 589 testes unitários no `e23624a` e 712 no `9edd5c7`, cujo README já os indica. Na
  P-22 (commit `bc02e2c`) eram 575; entre os dois commits, só mudaram a ferramenta do relatório e os seus testes.
- **Parte 4.** A prova é mais forte do que a 3.ª casa decimal: em `logs/08p_a8_numeros_finais.txt`, a diferença
  (−0.06413675881869702) e o IC ([−0.09686427413151852; −0.04117240715774185]) são iguais em todos os algarismos aos
  de `docs/auditoria/evidencias/a8_verificacao.csv`, e as 20 sementes do *bootstrap* são as de `a8_sementes.csv`.

## 4. Impressão digital (descritiva)

O `contar.py` soma o `hashtext` das colunas de negócio de 37 tabelas e compara com a referência
`contar_20261215.json` (DW principal a 15/12/2026, versionada no commit `e23624a`). A comparação foi refeita pelo
grupo a partir dos dois JSON, lidos só como dados, e dá o mesmo que a registada no JSON de quem reproduziu.

**31 tabelas iguais e 6 diferentes**, todas com o mesmo número de linhas:

| Tabela | O que difere | Causa provável | Magnitude observada |
|---|---|---|---|
| `dw.fact_previsao` | 18 de 26 grupos modelo × nível: `A_B0_CONST`, `A_ETS`, `A_GT`, `A_MOMENTUM`, `A_MOMENTUM_ACEL` e `A_MOMENTUM_GT`, nos 3 tipos. Iguais: `A_B0_PURO` (3) e os 5 modelos do produto | mínimos quadrados (`np.linalg.lstsq`, `src/analise/previsao.py:117-123`) e o otimizador do ETS (statsmodels, `:151-152`), sobre a biblioteca de álgebra linear | só o `A_ETS` na categoria, em 2019, muda na 3.ª casa decimal (abaixo); os ganhos do momentum de 2018 coincidem à 6.ª casa |
| `ml.comparacao_atributo` | 6 de 7 modelos (todos menos o `A_B0_PURO`) | cascata das previsões | a mesma |
| `ml.comparacao_reviews` | 5 de 6 modelos (todos menos o `A_B0_PURO`) | a experiência refaz as regressões pelo mesmo caminho | nenhuma à precisão impressa: as 54 células de `logs/10g_experiencia_reviews.txt` são iguais às da P-22 |
| `ml.avaliacao_deteccao` | não se sabe que linhas (impressão só por tabela) | hipótese: a referência log-linear (`np.polyfit`, `src/analise/experiencia_robustez.py:63-68`) | nenhuma à 3.ª casa nas médias impressas; a WAPE do M0 e do M2 de 2019 igual em todos os algarismos |
| `ml.robustez_deteccao` | não se sabe que linhas | cascata da anterior | nenhuma à 4.ª casa nas 28 linhas; as 7 leituras iguais |
| `ml.sensibilidade_par_ativo` | 9 linhas, sem divisão | hipótese: a correlação (`np.corrcoef`, `src/analise/painel.py:162`) | nenhuma à 3.ª casa nas 9 linhas |

- **O que é igual em todos os algarismos:** as previsões dos 5 modelos de produto (HistGradientBoosting e ingénuo, com
  32 CPU lógicas aqui e 8 no computador do grupo), as WAPE de 2019 do M0 e do M2 e o IC de M2 − M0.
- **Causa.** Não foi medida. Hipótese, declarada como tal: a aritmética de vírgula flutuante dos modelos ajustados
  noutro processador. O Python 3.14.7, o NumPy 2.5.4 e o PostgreSQL 16.15 são os mesmos nas duas máquinas
  (`logs/08p_a8_numeros_finais.txt`, registo A); no computador do grupo (Intel Core i7-1065G7), o OpenBLAS do NumPy
  usa o núcleo de cálculo para AVX-512, que o i9-14900HX não tem. O modelo sem ajuste (`A_B0_PURO`, que copia o valor
  de 52 semanas antes) é igual em todas as tabelas.
- **DW principal a 19/12/2026.** O `contar.py`, corrido sobre o DW principal no commit `9edd5c7` (17:42 UTC), dá **37
  tabelas iguais e 0 diferentes** face à referência de 15/12, com as contagens, as leituras, as WAPE e os critérios
  iguais (`contar_20261219_dw_principal.json`). As 6 diferenças são, portanto, da outra máquina, e não de uma mudança
  no DW do grupo entre 15 e 19/12.

### 4.1 Números publicados afetados

Um só caso nos números que os logs permitem comparar (ganhos e IC), na 3.ª casa decimal: a linha do ETS na categoria
da tabela da previsão por atributo nas origens de 2019 (`docs/relatorio/capitulos/cap7.typ:350`, «Tabela 7.10» no PDF;
também a Tab. G.3 do Anexo G).

| Horizonte | Publicado (computador do grupo) | Nesta reprodução |
|---|---|---|
| 1 semana | +0,076 [−0,050; +0,183] | +0,075 [−0,051; +0,183] |
| 4 semanas | −0,097 [−0,211; +0,027] | −0,098 [−0,211; +0,025] |
| 8 semanas | −0,130 [−0,270; +0,020] | −0,131 [−0,272; +0,020] |

Fonte: `logs/final_verificar_fase6.txt` (e `08a_main_analise.txt`) contra
`docs/auditoria/e2e-2026-12-15/saidas/V6_verificar_fase6_final.txt`: só estas 3 das 108 linhas de modelo diferem.
Mudam 6 dos 9 números, 1 a 2 unidades na 3.ª casa; a leitura do texto (negativo a 4 e 8 semanas, positivo a 1 semana,
todos os IC com o 0) não muda. O ETS na cor e no tecido e todos os modelos de regressão ficam iguais à 3.ª casa.
Nenhuma grandeza do critério e nenhuma conclusão mudam. O relatório dizia que o ETS difere na 3.ª casa «entre
Windows e Linux»; esta reprodução mostra a mesma ordem de diferença entre dois computadores com Windows 11 e o mesmo
ambiente Python, por isso o texto passa a dizer «entre máquinas».

As colunas MAE, MAE B0, MASE, WAPE, viés, sMAPE e RMSE das Tabelas G.3 a G.8 e os valores por corte das Tabelas G.1
e G.2 não aparecem nos logs e não se compararam.

## 5. Passos e tempos

Durações da secção B do registo (as horas de início estão arredondadas ao minuto). Entre parênteses, a P-22, no
computador do grupo (8 CPU e 15,4 GiB no Docker/WSL2, contentores já criados; `docs/auditoria/e2e-2026-12-15/`).

| Passo | Duração (s) | Notas |
|---|---:|---|
| 1. Configuração | 116 (206) | `pip install` 108 s |
| 2. Contentores das bases | 24 | já com a transferência da imagem do PostgreSQL; a P-22 não o mediu |
| 3. Verificações | 6 (8) | |
| 4. Origem | 33 (92) | o README diz «≈ 4 min» |
| 5. DW e dimensões | 9 (16) | |
| 6. Factos internos | 77 (223) | 2 linhas não corridas (§6, desvio 3) |
| 7. Google Trends e `verificar_fase4` | 9 (16) | |
| 8. Análise e experiências | cerca de 1 026 | 971 registados, mais cerca de 55 da 3.ª execução do `experiencia_robustez`, sem registo; as duas tentativas falhadas somam 109. Nos comandos que a P-22 mediu: cerca de 304 (1 191), dos quais o `main_analise` 230 (999) |
| 10. Reviews | 1 049 | `up -d mongo_reviews` 811 s (13 min 31 s), quase todo na primeira transferência da imagem do MongoDB; sem ele, 238 (540) |
| Verificadores finais | 58 (88) | |
| `pytest -m unitario` | 267 (196) | 589 testes (575 na P-22) |
| `contar.py` | 20 | |

- **Totais:** cerca de 45 min de execução dos comandos do âmbito obrigatório (cerca de 47 min com as tentativas
  falhadas); nos comandos que a P-22 mediu (passos 1, 3 a 8 e 10), cerca de 13 min, contra 38 min na P-22. As
  2 h 25 min de relógio incluem o registo feito à mão e uma pausa de cerca de 13 min (12:52 a 13:05).
- **Previsão do registo** («3 a 5 h num portátil»): não se confirmou; ficou abaixo, num processador portátil de gama
  alta. A previsão de desvios do tipo 1 «porque o README não indica a RAM nem o tempo total» também falhou na razão: o
  README do `e23624a` já tinha a caixa «Requisitos medidos» da P-22 (commit `4f9b694`, 15/12, 12:35 UTC), e nenhum
  desvio registado tem a ver com a memória ou o tempo.
- **Disco:** o espaço livre desceu 15,8 GB (de 71,4 para 55,6 GB), mais do que a soma das partes que o README lista
  (cerca de 7 GB). A descida inclui o crescimento do disco virtual do Docker/WSL2, que não encolhe sozinho, e tudo o
  que a máquina escreveu nesse intervalo; não se separou cada parte.

## 6. Desvios da reprodução, tipos e tratamento

1. **Codificação da saída redirecionada (tipos 4 e 1; e tipo 2).** As duas primeiras execuções de
   `python -m src.analise.experiencia_robustez --data-referencia 2020-02-24` (12:26 e 12:29 UTC; 56 e 53 s)
   terminaram com código 1: `UnicodeEncodeError: 'charmap' codec can't encode character '\u2212'`, ao imprimir
   «Diferenças a − b…» (`logs/08e_robustez.txt` e `08e_robustez_2.txt`, iguais byte a byte). A saída ia para
   `Tee-Object`; redirecionada, o Python no Windows escreve na página de código cp1252, que não tem o carácter «−»
   (U+2212). Às 12:31, quem reproduziu definiu nessa sessão `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8` e a consola em
   UTF-8, sem mudar código nem o `.env`, e a 3.ª execução correu até ao fim (`logs/08e_robustez_3.txt`, com as 7
   leituras iguais às do critério 4).
   - **Tipos 4 e 1** (como no registo): a causa é o ambiente, resolvida sem mexer no código, e o README não dizia como
     a resolver. O grupo já conhecia o problema: o achado B-08 da auditoria inicial recomendava `PYTHONUTF8=1` no
     README (`docs/auditoria/2026-11-08-auditoria-inicial.md`), e a P-22 correu com `PYTHONIOENCODING=utf-8`
     (`docs/auditoria/e2e-2026-12-15/resultados.md`, §2). **Tratamento:** o README passa a dizê-lo (§8), num commit só
     de documentação.
   - **Tipo 2** (acrescentado pelo grupo): quatro comandos do passo 8 imprimem carateres fora de cp1252 sem configurar
     a saída (`experiencia_robustez.py:367`, `experiencia_empresa_d14.py:337` e `:339`, `experiencia_intervalos.py:319`,
     `experiencia_descritivas.py:404`, `:484` e `:487`; os três últimos correram depois das 12:31, já com `PYTHONUTF8=1`),
     ao contrário de outros que já o fazem (`experiencia_limiares.py:512`, `experiencia_monitorizacao.py:442`); e o
     `experiencia_robustez` sai com código 1 depois de ter gravado os resultados e marcado a execução como «sucesso»
     (`executar()` confirma a transação e só depois `main()` imprime; `src/analise/experiencia_robustez.py:319-371`).
     **Tratamento:** declara-se como limitação no relatório e não se corrige nesta reprodução (código congelado).
   - **Porque não é do tipo 3** («um passo falha e o README não tem contorno»): o trabalho do passo ficou gravado
     antes da exceção; o comando, tal como o README o escreve, sem redirecionar a saída, escreve na consola do
     Windows em UTF-16 (PEP 528) e não falha por isto, o que não foi testado nesta máquina; e o contorno não tocou no
     código nem no `.env`. **Leitura alternativa, mais estrita:** contar a falha como tipo 3, porque o comando
     terminou com erro e o README não tinha contorno, daria «não reproduzida». O grupo não a adota, pelas razões
     acima, e declara-a aqui.
   - **Paragem não feita.** O guia (`guia.md`, «Regras») e a mensagem do grupo mandavam parar num passo que falhasse
     sem contorno no README; quem reproduziu não parou e contornou a falha no ambiente: é também um desvio ao
     protocolo, declarado aqui.
2. **Logs com acentos trocados (consequência do desvio 1).** Nos logs capturados antes das 12:31 (`01d` a
   `08e_robustez_2`), o Python escreveu em cp1252 e o PowerShell leu em cp850: «verificações» aparece como
   «verificaþ§es». Os números não mudam. Publicam-se como chegaram.
3. **Linhas do README não corridas (a `--amostra 100`: tipo 1, identificado pelo grupo, porque o README não dizia que
   a linha é opcional; as outras, nenhum tipo).** `criar_dw --atualizar` (passos 6 e 10), a linha `--modo
   incremental` do passo 6 e `verificar_fase9 --amostra 100` (registo, B, linhas 13, 15, 41 e 44, cada uma com o
   motivo). As três primeiras seguem o comentário do próprio README («só num DW anterior…», «cargas seguintes»); a
   P-22 também deixou de fora a linha incremental e a `--amostra`. A `--amostra 100` prepara uma validação manual que
   não entra no critério; o README não dizia que é opcional, e passa a dizê-lo (§8).
4. **Âmbito opcional não feito.** O passo 9 (Metabase), o passo 11 (micro-lotes) e a bateria com bases ficaram por
   fazer (registo, C.4). Pelo registo, o âmbito opcional reporta-se à parte e não muda a leitura.
5. **Testes ignorados (tipo 1, identificado pelo grupo: o README não dizia o número de testes nem que, sem o Typst e o
   pandoc, alguns ficam ignorados).** 2 ignorados, e não 1 como a mensagem do grupo previa: além do pandoc, faltava o
   Typst, que o README só pede para compilar o relatório. O README do `e23624a` não tinha o número de testes
   unitários (tipo 1, já corrigido no `9edd5c7`, que indica 712); o README passa a dizer que, sem o Typst e o pandoc,
   alguns testes ficam ignorados (§8).
6. **Primeiro arranque do MongoDB (tipo 1, identificado pelo grupo: tempo do primeiro arranque não indicado).** O
   `up -d mongo_reviews` levou 811 s, quase todo a transferir a imagem pela primeira vez; o README não dava esse
   tempo, e a P-22 não o mediu (contentores já criados). Quem reproduziu não o registou como desvio; o README passa a
   indicá-lo (§8).

## 7. O que esta reprodução não cobre

- **Código posterior ao `e23624a`** (`git diff --stat e23624a 9edd5c7 -- src database docker requirements.lock
  requirements.txt .githooks tests .env.example pytest.ini .github`): mudaram só `src/etl/extratores/extract_raw.py`
  (correção `fe2534d`, usado só no `verificar_reprocessamento`), `src/utils/antes_do_commit.py` e
  `.githooks/pre-commit` (o *hook*), `src/utils/relatorio.py` (o relatório) e testes (`test_reprocessamento.py`,
  `test_antes_do_commit.py`, `test_p19_escala.py`, `test_p20_desempenho.py` e `test_relatorio.py`). Nada mudou em
  `database/`, `docker/`, `requirements.lock`, `.env.example` nem nos passos 1 a 11 do README. O caminho obrigatório
  (passos 1 a 8 e 10) tem, por isso, o mesmo código no `9edd5c7`; ficam por exercitar noutra máquina a correção
  `fe2534d`, o *hook*, a ferramenta do relatório e os 123 testes unitários acrescentados depois.
- **Âmbito opcional:** o Metabase e os dashboards, os micro-lotes e a bateria com bases.
- **Quem reproduziu:** um membro do grupo, que conhece o sistema e já o tinha instalado. Não é uma reprodução por
  alguém de fora do grupo.

## 8. Correções ao README (commit só de documentação, com remissão para esta pasta)

- Parágrafo novo depois dos pré-requisitos: guardar a saída num ficheiro, no Windows, com `PYTHONUTF8=1` (desvio 1).
- Caixa «Requisitos medidos»: os tempos, o disco e a máquina desta reprodução, ao lado dos da P-22.
- Passo 10: o tempo do primeiro `up -d mongo_reviews` (desvio 6) e a linha `--amostra 100` marcada como opcional
  (desvio 3).
- Passo 12: os testes que ficam ignorados sem o Typst e o pandoc (desvio 5).

## 9. Aplicação da regra de leitura

| Leitura (registo) | Condição | Aqui |
|---|---|---|
| Reproduzida seguindo só o README | critério cumprido, sem nenhum desvio | não: há desvios |
| **Reproduzida com desvios** | critério cumprido, com desvios dos tipos 1, 2, 4 ou 5, todos listados | **sim:** critério cumprido nas 4 partes; desvios dos tipos 1, 2 e 4 (§6) |
| Não reproduzida | alguma parte do critério falha, ou defeito bloqueante sem correção | não, se o desvio 1 não for do tipo 3 (§6) |
| Não feita | ninguém disponível até 16/12, ou sem conclusão até 18/12 às 12h00 | pela letra do prazo, sim; o grupo lê o resultado com o desvio declarado (§2) |

No relatório, a linha «Reprodução noutra máquina» da tabela «Estado da construção e da validação» passa a «validada,
com desvios ao README», com remissão para esta pasta e com os desvios ao pré-registo declarados no texto.

## 10. Ficheiros desta pasta

- `guia.md`, `contar.py` e `contar_20261215.json` (referência: DW principal a 15/12/2026): como no `e23624a`.
- `registo.md`: o formulário preenchido, que substitui o formulário em branco (este continua em
  `git show e23624a:docs/auditoria/reproducao-membro-2026-12-16/registo.md`).
- `contar_20261219.json`: a saída do `contar.py` na máquina de quem reproduziu.
- `contar_20261219_dw_principal.json`: a saída do mesmo script sobre o DW principal, no commit `9edd5c7`, a
  19/12/2026 às 17:42 UTC (§4). O bloco `ambiente.sistema` é igual nos dois JSON; a prova de que são máquinas
  diferentes é o registo, secção A.
- `logs/`: as 42 saídas dos comandos, tal como chegaram (UTF-8 com BOM; o Git guarda os fins de linha em LF).
- `resultados.md`: este ficheiro.

**O que chegou e o que se transformou.** A pasta chegou num zip com 47 ficheiros e 90 392 bytes, guardado pelo grupo
fora do Git (`*.zip` está no `.gitignore`), com o SHA-256
`797b6e276d48dd1ddb9a4135ecf364b6dcb2c8601bcb083938ca941b4c69b28b`. O `registo.md`, o `guia.md` e os dois JSON vinham
com dupla codificação (texto UTF-8 lido como Windows-1252 e gravado de novo em UTF-8, com BOM e CRLF: «−» aparecia
como «âˆ’»), compatível com a troca do nome de utilizador por `<utilizador>` no Windows PowerShell 5.1. Só se
transformaram o `registo.md` e o `contar_20261219.json`: desfez-se a dupla codificação (texto → bytes Windows-1252 →
UTF-8), sem BOM, com LF e sem a linha vazia final acrescentada. A transformação é exata: aplicada ao contrário,
devolve os bytes recebidos. Aplicada ao `guia.md` e ao `contar_20261215.json` do zip, dá os ficheiros versionados
(a menos de uma linha vazia final), por isso estes não se copiaram; o `contar.py` do zip só difere nos fins de linha.
Não se corrigiram gralhas nem o conteúdo do formulário. Antes do `contar.py` correr, a referência não tinha BOM
(o `json.loads` recusa-o, e a execução terminou com código 0), por isso a codificação não mudou a comparação; de
qualquer modo, os 301 valores numéricos da referência do zip são iguais aos da versionada.

**Privacidade.** Nenhum ficheiro tem o nome da pessoa nem o da máquina; os caminhos têm `<utilizador>`; os logs só
mostram os nomes das variáveis das palavras-passe e os utilizadores de exemplo do `.env.example`. A mensagem do grupo
não se publica, por ter nomes; o §2 resume o que tinha de técnico.

## 11. Pendentes

- Se quem reproduziu enviar a secção D e a linha 25 de B, juntam-se num commit à parte; a leitura não muda.
- Correr de novo, noutra máquina, o que ficou fora (§7), se houver ocasião.
