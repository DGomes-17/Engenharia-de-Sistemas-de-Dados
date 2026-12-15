# P-11 (E33) — Curva de limiares dos alertas: resultados

Experiência descritiva pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)»,
registo P-11 e «Regras comuns às P-11, P-12 e P-14 a P-18»; commits `8abf2e7` e `e722cf5`). Código:
`src/analise/experiencia_limiares.py`; testes: `tests/unitarios/test_experiencia_limiares.py` (unitários) e
`tests/test_experiencia_limiares_dw.py` (integração, só leitura).

Os limiares oficiais (P90 no produto, |z| ≥ 3 no atributo) ficam como estão, seja qual for o resultado (ADR-0009). A
curva descreve dados já vistos (cortes de 2019; semanas com *z* de 2018-06-04 a 2020-02-17) e não é uma validação.

## Decisões de interpretação, tomadas antes de correr com os dados reais

Este ficheiro foi escrito e registado no Git antes da primeira execução com os dados do DW. O código e os testes só
tinham corrido com dados sintéticos. Nenhum destes pontos muda o desenho registado: são leituras de passagens que o
registo deixa abertas. Se algum vier a ser considerado desvio, está declarado aqui, antes do resultado.

1. **«com o mínimo e o máximo por corte» (desenho do produto).** A frase admite duas leituras: só a percentagem de
   produtos marcados ou todas as medidas da lista. Publicam-se o mínimo e o máximo por corte das três proporções
   (precisão, cobertura e fração de produtos marcados), o que cobre as duas leituras. As contagens (alertas e
   verdadeiros positivos) ficam só agregadas. Um corte sem alertas num limiar não tem precisão definida e não entra no
   mínimo nem no máximo da precisão.
2. **Frase do produto («vai de *a* a *b*»).** *a*, *c* e *e* são os valores do M2 em P = 0,80; *b*, *d* e *f* são os
   valores em P = 0,95, com os 4 cortes juntos (Σ verdadeiros ÷ Σ alertas, Σ verdadeiros ÷ Σ top-10 %, Σ alertas ÷ Σ
   produtos). A precisão e a cobertura escrevem-se em percentagem, com uma casa decimal, como no texto do registo
   («33,1 %»). Se alguma das três curvas do M2 não for monótona, este ficheiro diz onde, mas a frase não muda.
3. **A1 com *lift* indefinido.** Se num limiar e num sentido não houver *lift* calculável (sem alertas avaliáveis ou
   taxa de base nula), conta como falha da condição «*lift* ≥ 2» e diz-se «sem *lift* calculável».
4. **A2.** «Maior» é estrito: taxas iguais não contam. A comparação usa a linha L = 3,00 da curva (todos os tipos)
   contra a linha dos quase-alertas (todos os tipos).
5. **Cobertura semanal.** Calcula-se por tipo e no total, por sentido, só nas linhas da curva; nas linhas dos
   quase-alertas fica vazia («mostrada só dentro da curva»). O denominador (semanas com *z* e *z* futuro seguidas de um
   desvio ≥ 1 MAD nesse sentido) não depende de L.
6. **Quase-alertas.** As semanas com |*z*| ≥ 3 ficam com `alerta` nulo e saem da comparação, mas o seu crescimento
   continua na série, na linha de base e na média futura das outras semanas, como em `persistencia_por_semana`.
7. **Divergências entre o percentil e a classe oficial.** Contam-se por modelo e corte, só nos produtos com
   `valor_real` (o âmbito dos dados do registo), e separam-se pelo lado da divergência (só percentil ≥ 0,90; só classe
   oficial). A tabela por modelo e corte fica neste ficheiro; o CSV do produto tem o total por modelo na linha
   «P90 oficial» (`n_diferem_percentil_p90`).
8. **«Reproduzem-se exatamente» (verificações antes de ler).** Inteiros iguais e reais com diferença absoluta
   ≤ 10⁻¹²; publica-se a maior diferença encontrada (espera-se 0). Se as verificações falharem, o script não grava os
   CSV nem aplica as leituras.
9. **Resumo MD5 (regras comuns).** Por tabela, uma consulta SELECT:
   `SELECT count(*), md5(coalesce(string_agg(md5(x::text), '' ORDER BY md5(x::text)), '')) FROM <tabela> x`
   (linha inteira, independente da ordem física). O resumo global é o MD5 das linhas `tabela:linhas:md5`, calculado em
   Python. Regista-se antes e depois da execução, dentro do script e também por comandos à parte.
10. **Formato dos CSV.** Como os `G_*.csv` exportados pelo `gerar_anexo_g.py`: cabeçalho, vírgula, fim de linha LF,
    reais com a representação mais curta e exata (sem «.0» nos inteiros) e nulos vazios.
11. **Modelos do catálogo.** A leitura de `dw.fact_previsao` junta `dw.dim_modelo` com `nivel = 'produto'` e
    `versao = 1`, como a etapa `deteccao` de `src/main_analise.py` quando grava as previsões. Hoje só existe a versão 1
    dos 5 modelos (consulta a `dw.dim_modelo`, sem olhar para as previsões).

### Testes vistos a falhar (retoma)

O trabalho foi interrompido por limite de utilização depois de escrito o código e os testes, e antes de qualquer commit
e de qualquer execução com os dados reais (não havia CSV gravados nem testes de integração na cache do pytest). Na
retoma, antes de correr com os dados do DW:

- sem o módulo `src/analise/experiencia_limiares.py`, os testes unitários falham na recolha (`ImportError`); com ele,
  passam;
- uma verificação por mutação mostrou que dois pormenores não estavam cobertos (o alvo com empates no quantil 0,9 e o
  desvio de exatamente 1 MAD na cobertura semanal). Acrescentámos dois testes, vistos a falhar com as mutações
  (`>=` trocado por `>`) e a passar com o código original: 31 testes unitários aprovados.

## Resultados

### Execução

- **Comando** (na raiz do *worktree* do ramo `exp-limiares`, com a stack Docker a correr):
  `.venv/Scripts/python.exe -m src.analise.experiencia_limiares` (grava os 2 CSV; cronometrado com o `time` do Git
  Bash). Os resumos MD5 à parte: `.venv/Scripts/python.exe -m src.analise.experiencia_limiares --so-md5`.
- **Data:** 2026-12-15, das 03:57:26 às 03:58:10 (UTC).
- **Commit do código:** `6c8a885` (o commit anterior a este ficheiro de resultados, com o código, os testes e as
  decisões acima).
- **Tempo:** 44,7 s de relógio (processo inteiro, com o arranque do Python); 20,7 s medidos dentro do script (leitura,
  cálculo, verificações e gravação).
- **Execuções com os dados reais:** uma só execução do script, e a seguir o teste de integração
  (`.venv/Scripts/python.exe -m pytest tests/test_experiencia_limiares_dw.py -q -p no:cacheprovider`: 5 aprovados), que
  repete o mesmo cálculo sem gravar CSV. Não houve variantes nem escolha entre execuções. Uma tentativa anterior de
  cronometrar com `/usr/bin/time` falhou antes de arrancar o Python (o programa não existe no Git Bash; código 127) e
  não leu nada da base.

### Resumo MD5 (regras comuns)

Quatro leituras, todas iguais: à parte antes (03:56:39), dentro do script antes e depois do cálculo, e à parte depois
(03:59:31, já depois do teste de integração).

| Tabela | Linhas | MD5 |
|---|---|---|
| dw.fact_previsao | 56881 | bd7b443316f1a8c7ceb2daae94bda7f9 |
| dw.fact_tendencia_atributo | 13685 | 4c58a7268218f0b4481e191f5c682b91 |
| ml.avaliacao_deteccao | 76 | ac9c4e13c6e97ca00b569d5107b7949a |
| ml.antecedencia_deteccao | 5 | 28e6ed23bc1e9b34a7af13233f75de8e |
| ml.persistencia_alertas | 8 | 00b89116259aeb9b8b2895f3e9e9a5dc |
| ml.comparacao_atributo | 126 | f58f1b1b0374ca9b5caa10092fb9e3ec |
| ml.robustez_deteccao | 28 | 09890f72375004b33b2d18fffd9d3040 |
| ml.robustez_leitura | 7 | c475e95e966534b04cd5f22b30c19733 |

Resumo global, antes e depois: `4d5e6abbd11f12d8f4b6f541363171de`. **Coincidem.**

### Dados e verificações antes de ler

- Produto: 5 modelos do catálogo × 1 887 produtos nos 4 cortes de 2019 (9 435 previsões); com `valor_real`, 1 885 por
  modelo (9 425), como no registo. Top-10 % real: 190 produtos, o mesmo em todos os limiares.
- Atributo: 3 775 semanas com *z*, em 57 atributos, de 2018-06-04 a 2020-02-17, como no registo.
- Com L = 3, a curva reproduz as 8 linhas de `ml.persistencia_alertas`: 0 linhas diferentes, maior diferença absoluta
  nos reais = 0 (77/115 alertas; *lift* 3,720 e 3,997).
- A linha «P90 oficial» reproduz `ml.antecedencia_deteccao` nos 5 modelos: 0 modelos diferentes, maior diferença
  absoluta = 0 (M2: 387 alertas, 128 verdadeiros positivos, 33,1 %, 67,4 %).
- Em todas as combinações de tipo e sentido, o número de alertas não cresce com L.

As verificações passaram; as leituras aplicam-se.

### O que já se sabia e o que é novo

Parte destes números já estava publicada antes desta experiência, e repeti-los não acrescenta prova:

- a linha P90 do M2 (387 alertas, 128 verdadeiros positivos, 33,1 %, 67,4 %) já estava em `ml.antecedencia_deteccao`,
  e a fração de produtos marcados por corte em P = 0,90 (11,5 % a 30,0 %) já vinha no registo;
- as 8 linhas de L = 3 (77 subidas e 115 quedas; *lift* 3,72 e 4,00; na subida das cores, 13 semanas avaliáveis e
  *lift* 1,23) já estavam em `ml.persistencia_alertas`;
- a cobertura semanal em L = 3 (6,4 % nas subidas e 10,1 % nas quedas) mede o que uma revisão já tinha estimado a
  partir das taxas de base publicadas (cerca de 6 % e 10 %).

São novos os valores nos outros 15 limiares do produto e nos outros 6 do atributo e a comparação com os quase-alertas.
Tudo descreve os mesmos dados já usados (cortes de 2019; semanas com *z* de 2018-06-04 a 2020-02-17): não há dados
novos nem validação.

### Produto: curva do M2

Os 4 cortes juntos (Σ verdadeiros ÷ Σ alertas; Σ verdadeiros ÷ 190; Σ alertas ÷ 1 885), com o mínimo e o máximo por
corte. Os outros modelos ficam só no CSV.

| Regra | P | Alertas | VP | Precisão (%) | Cobertura (%) | Marcados (%) | Marcados por corte (%) | Precisão por corte (%) | Cobertura por corte (%) |
|---|---|---|---|---|---|---|---|---|---|
| percentil | 0,80 | 684 | 160 | 23,4 | 84,2 | 36,3 | 22,4–51,5 | 18,9–34,9 | 77,6–96,2 |
| percentil | 0,81 | 648 | 158 | 24,4 | 83,2 | 34,4 | 20,4–48,7 | 20,0–38,4 | 77,6–96,2 |
| percentil | 0,82 | 633 | 158 | 25,0 | 83,2 | 33,6 | 19,3–47,9 | 20,3–40,4 | 77,6–96,2 |
| percentil | 0,83 | 605 | 156 | 25,8 | 82,1 | 32,1 | 18,5–45,4 | 21,0–42,2 | 76,5–94,3 |
| percentil | 0,84 | 576 | 151 | 26,2 | 79,5 | 30,6 | 17,3–43,9 | 21,3–42,9 | 70,6–92,5 |
| percentil | 0,85 | 536 | 142 | 26,5 | 74,7 | 28,4 | 15,2–42,0 | 21,0–47,3 | 61,8–88,7 |
| percentil | 0,86 | 503 | 139 | 27,6 | 73,2 | 26,7 | 14,0–39,7 | 22,6–50,0 | 61,8–88,7 |
| percentil | 0,87 | 475 | 137 | 28,8 | 72,1 | 25,2 | 13,0–37,8 | 23,7–50,8 | 61,8–88,7 |
| percentil | 0,88 | 450 | 134 | 29,8 | 70,5 | 23,9 | 12,8–35,5 | 25,3–50,0 | 58,8–88,7 |
| percentil | 0,89 | 416 | 130 | 31,2 | 68,4 | 22,1 | 11,9–33,0 | 26,6–51,7 | 52,9–86,8 |
| percentil | 0,90 | 387 | 128 | 33,1 | 67,4 | 20,5 | 11,5–30,0 | 28,7–53,6 | 52,9–84,9 |
| percentil | 0,91 | 358 | 125 | 34,9 | 65,8 | 19,0 | 11,1–27,7 | 31,0–55,6 | 50,0–84,9 |
| percentil | 0,92 | 329 | 119 | 36,2 | 62,6 | 17,5 | 10,5–25,6 | 31,0–56,9 | 44,1–83,0 |
| percentil | 0,93 | 303 | 117 | 38,6 | 61,6 | 16,1 | 9,7–23,7 | 32,3–61,7 | 41,2–83,0 |
| percentil | 0,94 | 266 | 112 | 42,1 | 58,9 | 14,1 | 8,6–20,4 | 35,3–61,9 | 35,3–83,0 |
| percentil | 0,95 | 235 | 105 | 44,7 | 55,3 | 12,5 | 7,4–18,9 | 39,2–58,3 | 32,4–83,0 |
| P90 oficial (classe_alerta) | 0,90 | 387 | 128 | 33,1 | 67,4 | 20,5 | 11,5–30,0 | 28,7–53,6 | 52,9–84,9 |

As três curvas do M2 são monótonas: a precisão sobe em todos os passos, a fração de produtos marcados desce em todos os
passos e a cobertura nunca sobe (fica igual entre P = 0,81 e P = 0,82, 158 verdadeiros positivos nos dois).

Linha «P90 oficial» (`classe_alerta`) nos 5 modelos, com o número de produtos em que (`percentil_previsto` ≥ 0,90) e
(`classe_alerta` = `aceleracao_forte`) diferem:

| Modelo | Alertas | VP | Precisão (%) | Cobertura (%) | Marcados (%) | Diferem (percentil ≥ 0,90 contra classe) |
|---|---|---|---|---|---|---|
| P_INGENUO_CAT | 259 | 54 | 20,8 | 28,4 | 13,7 | 0 |
| P_M0 | 601 | 122 | 20,3 | 64,2 | 31,9 | 1 |
| P_M1_GT | 516 | 112 | 21,7 | 58,9 | 27,4 | 1 |
| P_M2_TALOES | 387 | 128 | 33,1 | 67,4 | 20,5 | 0 |
| P_M3_TALOES_GT | 390 | 129 | 33,1 | 67,9 | 20,7 | 0 |

O percentil e a classe oficial divergem em 2 dos 9 425 pares produto × modelo, ambos no corte de 2019-04-01 e ambos do
mesmo lado (classe oficial sem percentil ≥ 0,90): 1 no M0 (267 contra 268 alertas) e 1 no M1_GT (230 contra 231). Nos
outros 18 pares modelo × corte, incluindo os 4 do M2, não há divergências; por isso, no M2, a linha P = 0,90 da curva
e a linha «P90 oficial» são iguais.

| Modelo | Corte | Produtos | Percentil ≥ 0,90 | Classe oficial | Diferem | Só percentil | Só classe |
|---|---|---|---|---|---|---|---|
| P_M0 | 2019-04-01 | 524 | 267 | 268 | 1 | 0 | 1 |
| P_M1_GT | 2019-04-01 | 524 | 230 | 231 | 1 | 0 | 1 |
| restantes 18 pares modelo × corte | — | — | — | — | 0 | 0 | 0 |

### Atributo: curva, todos os tipos

Alerta(L): subida se *z* ≥ L, queda se *z* ≤ −L; taxa de base nas semanas com |*z*| < L; persistência a 4 semanas,
limiar 1,0 MAD. A cobertura semanal tem o mesmo denominador em todos os L (semanas com *z* e *z* futuro seguidas de um
desvio ≥ 1 MAD nesse sentido): o gatilho é um desvio ≥ L MAD numa semana e o alvo é um desvio ≥ 1 MAD na média das 4
semanas seguintes, por isso a cobertura sai baixa por desenho.

| L | Sentido | Alertas | Avaliáveis | Persistentes | Taxa (%) | Taxa de base (%) | Lift | Semanas-alvo | Cobertura semanal (%) |
|---|---|---|---|---|---|---|---|---|---|
| 2,00 | subida | 177 | 145 | 63 | 43,4 | 12,2 | 3,548 | 440 | 14,3 |
| 2,00 | queda | 292 | 238 | 152 | 63,9 | 16,4 | 3,904 | 664 | 22,9 |
| 2,25 | subida | 138 | 114 | 54 | 47,4 | 12,2 | 3,868 | 440 | 12,3 |
| 2,25 | queda | 241 | 196 | 128 | 65,3 | 16,8 | 3,877 | 664 | 19,3 |
| 2,50 | subida | 111 | 89 | 43 | 48,3 | 12,4 | 3,911 | 440 | 9,8 |
| 2,50 | queda | 199 | 159 | 106 | 66,7 | 17,3 | 3,853 | 664 | 16,0 |
| 2,75 | subida | 92 | 73 | 35 | 47,9 | 12,5 | 3,850 | 440 | 8,0 |
| 2,75 | queda | 161 | 128 | 93 | 72,7 | 17,5 | 4,155 | 664 | 14,0 |
| 3,00 | subida | 77 | 60 | 28 | 46,7 | 12,5 | 3,720 | 440 | 6,4 |
| 3,00 | queda | 115 | 93 | 67 | 72,0 | 18,0 | 3,997 | 664 | 10,1 |
| 3,25 | subida | 63 | 49 | 22 | 44,9 | 12,6 | 3,556 | 440 | 5,0 |
| 3,25 | queda | 86 | 69 | 49 | 71,0 | 18,4 | 3,864 | 664 | 7,4 |
| 3,50 | subida | 53 | 43 | 19 | 44,2 | 12,6 | 3,501 | 440 | 4,3 |
| 3,50 | queda | 65 | 50 | 35 | 70,0 | 18,7 | 3,739 | 664 | 5,3 |

### Atributo: quase-alertas (2 ≤ |*z*| < 3) contra as semanas com |*z*| < 2

| Tipo | Sentido | Quase-alertas | Avaliáveis | Persistentes | Taxa (%) | Taxa de base, \|z\| < 2 (%) | Lift |
|---|---|---|---|---|---|---|---|
| categoria | subida | 42 | 37 | 16 | 43,2 | 13,0 | 3,325 |
| categoria | queda | 59 | 42 | 25 | 59,5 | 15,0 | 3,959 |
| cor | subida | 25 | 21 | 8 | 38,1 | 12,3 | 3,107 |
| cor | queda | 41 | 35 | 21 | 60,0 | 16,5 | 3,627 |
| tecido | subida | 33 | 27 | 11 | 40,7 | 11,5 | 3,552 |
| tecido | queda | 77 | 68 | 39 | 57,4 | 17,6 | 3,261 |
| todos | subida | 100 | 85 | 35 | 41,2 | 12,2 | 3,363 |
| todos | queda | 177 | 145 | 85 | 58,6 | 16,4 | 3,583 |

### Atributo: por tipo (só descritivo)

Os números por tipo estão no CSV (42 linhas da curva). Descrevemos, sem leitura: na subida das cores, o *lift* fica
abaixo de 2 a partir de L = 2,50 (1,25; 0,93; 1,23; 0,66; 0,72 em L = 2,50 a 3,50), com 19 a 11 semanas avaliáveis e
3 a 1 persistentes; em L = 3 são as 13 semanas já publicadas em `ml.persistencia_alertas` (*lift* 1,23). Nos outros
cinco pares tipo × sentido, o *lift* fica entre 2,84 (queda nas cores) e 5,32 (subida nos tecidos) em toda a grelha.

### Aplicação mecânica das regras de leitura

- **Produto.** A frase fixada usa os valores do M2 em P = 0,80 (*a*, *c*, *e*) e em P = 0,95 (*b*, *d*, *f*):
  precisão 160/684 = 23,4 % e 105/235 = 44,7 %; cobertura 160/190 = 84,2 % e 105/190 = 55,3 %; marcados
  684/1 885 = 36,3 % e 235/1 885 = 12,5 %. Texto a publicar:

  > Entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 23,4 % a 44,7 %, a cobertura de 84,2 % a 55,3 %, e
  > os produtos marcados de 36,3 % a 12,5 %.

  Mais nada se lê da curva do M2.
- **A1.** Condição: *lift* (todos os tipos) ≥ 2 nos dois sentidos em todos os L. Os 14 *lifts* vão de 3,501
  (subida, L = 3,50) a 4,155 (queda, L = 2,75); nenhum fica abaixo de 2. A condição cumpre-se, e aplica-se o primeiro
  ramo. Texto a publicar:

  > A frase «os alertas persistem mais do que a taxa de base» mantém-se em toda a grelha (L de 2,00 a 3,50, nos dois
  > sentidos, todos os tipos; *lift* mínimo 3,50). Os 14 *lifts* não são independentes: os limiares vizinhos partilham
  > semanas, e não há IC.
- **A2.** Condição: taxa de persistência dos alertas com |*z*| ≥ 3 maior (estritamente) do que a dos quase-alertas,
  todos os tipos, em cada sentido. Subida: 28/60 = 46,7 % contra 35/85 = 41,2 % (maior). Queda: 67/93 = 72,0 % contra
  85/145 = 58,6 % (maior). Cumpre-se nos dois sentidos, e aplica-se o primeiro ramo. Os *lifts* publicam-se ao lado e
  não decidem (3,72 contra 3,36 na subida; 4,00 contra 3,58 na queda). Texto a publicar:

  > Um alerta com |*z*| ≥ 3 persiste mais do que um quase-alerta (subida: 46,7 % contra 41,2 %; queda: 72,0 % contra
  > 58,6 %). Os *lifts* (3,72 contra 3,36 na subida; 4,00 contra 3,58 na queda) não decidem, porque as taxas de base
  > são diferentes (|*z*| < 3 e |*z*| < 2). Em parte, a diferença vem da construção: a persistência mede-se face à
  > mesma linha de base do *z*, e as séries têm inércia. Por isso, a frase não mostra que o limiar 3 seja melhor do
  > que outro.

### O que não se conclui (do registo)

Nenhum limiar é ótimo nem melhor do que o oficial, e os limiares oficiais ficam como estão (ADR-0009). Em parte, *z*
maiores persistem mais por construção (a persistência mede-se face à mesma linha de base do *z*, e as séries têm
inércia). As semanas não são independentes: não há IC, e os *lifts* de limiares vizinhos partilham semanas. A cobertura
semanal baixa não é, sozinha, um defeito. A curva descreve dados já vistos e não é uma validação.

### Ficheiros gravados

| Ficheiro | Linhas de dados | MD5 do ficheiro |
|---|---|---|
| `docs/relatorio/anexos/repositorio/G_curva_limiares_produto.csv` | 85 (5 modelos × 17 linhas) | c04bbcaadad0d7c1860126a70623054e |
| `docs/relatorio/anexos/repositorio/G_curva_limiares_atributo.csv` | 64 (8 × 7 limiares e 8 dos quase-alertas) | b81a6df36e64b81ea3f8f8afa74d25f6 |

Os dois com cabeçalho, vírgula, fim de linha LF e precisão total, como os outros `G_*.csv`.

### Desvios ao registo

Nenhum no desenho: os dados, a grelha, o alvo, as métricas, as funções e as regras de leitura são os registados, e as
decisões de interpretação 1 a 11 foram fixadas e registadas no Git antes da execução. Dois incidentes de processo, sem
efeito nos números:

1. **Mensagem do primeiro commit.** O commit do código saiu primeiro com a mensagem de outra experiência (P-12): o
   ficheiro da mensagem estava numa pasta temporária partilhada com outra sessão em paralelo, que o reescreveu durante
   os testes do *hook*. O conteúdo (código, testes e decisões) era o nosso. Corrigimos a mensagem com
   `git commit --amend`, antes de qualquer execução com os dados reais: o commit `6c8a885` tem a data de autor
   03:30:12 e a de *commit* 03:56:33 (UTC); a execução começou às 03:57:26.
2. **Testes vistos a falhar só na retoma.** Não temos registo de os testes escritos antes da interrupção terem sido
   vistos a falhar no momento da escrita. Na retoma, vimo-los falhar sem o módulo e, nos dois testes novos, com
   mutações (ver «Testes vistos a falhar (retoma)», acima).

## Revisão cética (15/12)

Revisão do desenho, do código (`git diff e722cf5...ce93daa`) e deste ficheiro, ponto por ponto, contra o registo P-11.

### O que se verificou

- **Desenho.** Os dados (5 modelos do catálogo, 4 cortes de 2019, só produtos com `valor_real`; 3 775 semanas com
  *z* em 57 atributos), as grelhas (16 valores de P, 7 de L), o alvo fixo, as métricas, as funções publicadas e as três
  regras de leitura são os registados. O script não tem variantes: as opções `--saida`, `--sem-gravar` e `--so-md5`
  só mudam a pasta dos CSV, se estes se gravam e se o script só lê o resumo MD5. As decisões 1 a 11 são leituras
  de passagens abertas e entraram no Git (`6c8a885`) antes da execução, sem mudança no código entre `6c8a885` e
  `ce93daa`.
- **Recálculo por outra via.**
  - A curva do produto, recalculada em SQL puro (outra implementação: `percentile_cont(0.9)` por modelo e corte e
    contagens por limiar), dá as 85 linhas do CSV sem nenhuma diferença, incluindo o mínimo e o máximo por corte.
  - As contagens de alertas por L e as dos quase-alertas, contadas por SQL, coincidem com o CSV (por exemplo, 177 e
    292 em L = 2,00; 100 e 177 quase-alertas, iguais a L = 2,00 menos L = 3,00).
  - Refizemos, a partir dos CSV, as contas das três leituras (160/684, 105/235, 160/190, 105/190, 684/1 885,
    235/1 885; *lift* mínimo 3,5012 em L = 3,50, subida; 28/60 contra 35/85 e 67/93 contra 85/145), a monotonia das
    três curvas do M2 e os números por tipo citados acima. Tudo confere, e as leituras resultam mecanicamente das
    regras.
- **Determinismo.** Uma segunda execução do script, às 04:06 (UTC), com `--saida` numa pasta temporária, gravou CSV
  iguais byte a byte aos publicados (mesmos MD5 de ficheiro: `c04bbcaa…` e `b81a6df3…`).
- **Só leitura.** O resumo MD5 das 8 tabelas, recalculado por uma consulta SELECT à parte do script às 04:35 (UTC),
  continua `4d5e6abbd11f12d8f4b6f541363171de`, e a segunda execução também o leu igual antes e depois. A última
  linha de `ctl.execucao` é a 128, de 2026-12-11: as execuções não registaram nada. O script só se liga a
  `visuelle_dw`, em transações READ ONLY; não toca em `visuelle_origem` nem em `reviews_amazon`.
- **Testes.** Sem o módulo, a recolha falha; com ele, passam. Mutações (`>=` trocado por `>` na classificação, no alvo,
  na cobertura semanal e na curva; `<` trocado por `<=` nos quase-alertas; `>` trocado por `>=` na A2): cada uma faz
  falhar pelo menos um teste. Três mutações sobreviviam: a precisão por corte calculada sobre todos os produtos, o
  mínimo e o máximo por corte trocados, e «*lift* ≥ 2» trocado por «*lift* > 2» na A1. O `ruff` passa.

### Correções

1. **Dois testes novos** (`test_minimo_e_maximo_por_corte_da_precisao_e_da_cobertura` e
   `test_leitura_a1_aceita_lift_de_exatamente_2`), vistos a falhar com as três mutações sobreviventes (e com a troca do
   mínimo e do máximo da precisão) e a passar com o código original: 33 testes unitários no ficheiro. O código não
   mudou, e os números publicados não mudam (o recálculo em SQL já os confirmava).
2. **Honestidade do texto.** Acrescentámos a subsecção «O que já se sabia e o que é novo» (a linha P90, as 8 linhas de
   L = 3 e a estimativa anterior da cobertura semanal em L = 3 já eram conhecidas) e, nos textos a publicar da A1 e da
   A2, as ressalvas que o próprio registo impõe: os *lifts* não são independentes e não há IC; na A2, os *lifts*
   publicam-se ao lado e não decidem, e a diferença vem em parte da construção, por isso não mostra que o limiar 3
   seja melhor. Os ramos aplicados e as frases fixadas não mudam.

Nenhuma correção muda uma leitura: o produto, a A1 («mantém-se em toda a grelha») e a A2 («nos dois sentidos») ficam
como estavam.
