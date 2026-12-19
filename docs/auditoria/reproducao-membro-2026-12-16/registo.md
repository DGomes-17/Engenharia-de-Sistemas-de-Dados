# P-23 (C14) — Registo da reprodução noutra máquina, por um membro do grupo, seguindo só o README

Formulário fixado no pré-registo (P-23 em `docs/ideias.md`). Preenche-se **durante** a reprodução, e não no fim.

**Instruções curtas**
- Siga só o README do commit indicado, este formulário e o `guia.md` desta pasta. Não há chamadas nem ajuda em
  direto. Pode fazer uma pergunta, mas conta como desvio do tipo 5 e regista-se em B, com a resposta.
- Não altere código. No `.env`, mude só os valores que o README manda ajustar (caminhos, portas e palavras-passe).
- Não escreva o seu nome nem o nome da máquina. Nos caminhos, troque o nome de utilizador por `<utilizador>` (por
  exemplo, `C:\Users\<utilizador>\zaza`).
- Horas em UTC. Em Portugal continental, em dezembro, a hora local é a UTC.
- Guarde a saída de cada comando num ficheiro de texto em `logs/`, nesta pasta, com o número do passo no nome (por
  exemplo, `logs/04_importar_origem.txt`). Copiar do terminal serve. Antes de guardar, troque o nome de utilizador por
  `<utilizador>`.
- No fim, corra o script de contagem a partir da raiz do repositório, com o `.venv` ativo:
  `python docs/auditoria/reproducao-membro-2026-12-16/contar.py`. Grava `contar_<AAAAMMDD>.json` nesta pasta.
- Devolva a pasta inteira (este ficheiro preenchido, `logs/` e o JSON), como diz o `guia.md`.

---

## A. Antes de começar

| Campo | Resposta |
|---|---|
| Data e hora de início (UTC) | 2026-12-19 11:30 UTC |
| `git rev-parse HEAD` (tem de ser o SHA indicado no `guia.md`) | `e23624a6c63d415db4bfd0fa6be62cc32aa0e646` |
| Participou na escrita do README? (sim/não) | não |
| Participou nas execuções de referência do sistema? (sim/não) | não |
| Já tinha instalado o sistema? (sim/não; quando) | sim, uma versão anterior (outubro–novembro de 2026) |
| Havia contentores ou volumes do projeto na máquina antes de começar? (`docker ps -a`, `docker volume ls`; sim/não; o que fez) | sim, de uma versão anterior; apagados antes do passo 2 |
| Sistema operativo e versão | Microsoft Windows 11 Home, 10.0.26300 |
| Processador (modelo e núcleos) | Intel Core i9-14900HX, 24 núcleos (32 lógicos) |
| RAM (GB) | 29,7 |
| Disco livre no início (GB) | 71,4 |
| Versão do Docker Desktop (`docker --version`) | Docker version 29.8.1, build 4a63305 |
| Versão do Python (`python --version`) | Python 3.14.7 |
| Versão do Git (`git --version`) | git version 2.54.0.windows.1 |
| Memória e CPU atribuídas ao Docker/WSL2 (`docker info`: «CPUs» e «Total Memory») | 32 CPU; 14,5 GiB |
| De onde vieram os CSV do Visuelle 2.0 (cópia do grupo ou formulário oficial) | formulário oficial do HumaticsLab (cópia própria) |
| De onde vieram os dois ficheiros das Amazon Reviews 2023 (URL) | `https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/review_categories/Amazon_Fashion.jsonl.gz` e `https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/meta_categories/meta_Amazon_Fashion.jsonl.gz` |
| Como guardou as saídas dos comandos (copiar do terminal, `Tee-Object`, outro) | `Tee-Object` |

## B. Um registo por comando do README

Uma linha por comando corrido, pela ordem em que correu, incluindo os comandos do âmbito obrigatório que não são
passos do README (`verificar_fase4`, `5`, `6` e `9`, `pytest -m unitario` e o script de contagem) e os do âmbito
opcional. Se decidir não correr uma linha de um passo do README, registe-a também, com o motivo. Se repetir um
comando, use uma linha nova.

- **Comando:** tal como foi corrido, com os argumentos.
- **Início:** hora UTC (hh:mm:ss).
- **Duração:** em segundos; um valor aproximado serve.
- **Código de saída:** no PowerShell, `$LASTEXITCODE`; no bash, `echo $?`, logo a seguir ao comando.
- **Desvio:** sim/não. Se sim, o tipo (1 a 5; ver a lista no fim) e a descrição; numa pergunta, a pergunta e a
  resposta.

| N.º | Passo | Comando (tal como foi corrido) | Início (UTC) | Duração (s) | Código de saída | Desvio (sim/não) | Tipo (1–5) | Descrição, ou a pergunta e a resposta |
|---:|---|---|---|---:|---:|---|---|---|
| 1 | 1 | `copy .env.example .env` | 11:30:00 | 0 | 0 | não | | |
| 2 | 1 | `python -m venv .venv` | 11:30:30 | 8 | 0 | não | | |
| 3 | 1 | `.\.venv\Scripts\Activate.ps1` | 11:31:00 | 0 | 0 | não | | |
| 4 | 1 | `python -m pip install -r requirements.lock` | 11:31:30 | 108 | 0 | não | | |
| 5 | 2 | `docker compose --env-file .env -f docker/docker-compose.yml up -d postgres_origem postgres_dw` | 11:34:00 | 24 | 0 | não | | |
| 6 | 2 | `docker compose --env-file .env -f docker/docker-compose.yml ps` | 11:36:00 | 0 | 0 | não | | |
| 7 | 3 | `python -m src.config` | 11:39:00 | 0 | 0 | não | | |
| 8 | 3 | `python -m src.utils.integridade verificar` | 11:44:00 | 1 | 0 | não | | |
| 9 | 3 | `python -m src.utils.bd` | 11:45:00 | 5 | 0 | não | | |
| 10 | 4 | `python -m src.bootstrap.importar_origem` | 11:46:00 | 33 | 0 | não | | |
| 11 | 5 | `python -m src.bootstrap.criar_dw` | 11:48:00 | 3 | 0 | não | | |
| 12 | 5 | `python -m src.main_etl --etapa dimensoes --data-referencia 2020-02-24` | 11:49:00 | 6 | 0 | não | | |
| 13 | 6 | `python -m src.bootstrap.criar_dw --atualizar` (não corrido) | 11:51:00 | — | — | não | | este codigo não foi corrido pois era só para um DW anterior o que nãoo se verifica no nosso caso |
| 14 | 6 | `python -m src.main_etl --etapa factos_internos --modo inicial --data-referencia 2020-02-24` | 11:55:00 | 77 | 0 | não | | |
| 15 | 6 | `python -m src.main_etl --etapa factos_internos --modo incremental --data-referencia AAAA-MM-DD` (não corrido) | 11:58:00 | — | — | não | | não corri é só para cargas seguintes |
| 16 | 7 | `python -m src.main_etl --etapa google_trends --modo inicial --data-referencia 2020-02-24` | 12:03:00 | 3 | 0 | não | | |
| 17 | 7 | `python -m src.utils.verificar_fase4` | 12:05:00 | 6 | 0 | não | | |
| 18 | 8 | `python -m src.main_analise --etapa todas --data-referencia 2020-02-24` | 12:08:00 | 230 | 0 | não | | |
| 19 | 8 | `python -m src.utils.verificar_fase5` | 12:13:00 | 4 | 0 | não | | |
| 20 | 8 | `python -m src.utils.verificar_fase6` | 12:16:00 | 8 | 0 | não | | |
| 21 | 8 | `python -m src.analise.artefactos` | 12:18:00 | 2 | 0 | não | | |
| 22 | 8 | `python -m src.analise.experiencia_robustez --data-referencia 2020-02-24` | 12:26:00 | 56 | 1 | sim | 4 | UnicodeEncodeError ao imprimir o carácter "−" (U+2212): com a saída redirecionada para Tee-Object, o Python no Windows usa cp1252. Problema do ambiente/registo, não do código. Resolvido com $env:PYTHONUTF8="1" e [Console]::OutputEncoding=UTF8 nesta sessão; comando repetido na linha seguinte |
| 22 | 8 | `python -m src.analise.experiencia_robustez --data-referencia 2020-02-24` | 12:26:00 | 56 | 1 | sim | 4 e 1 | UnicodeEncodeError ao imprimir o carácter "−" (U+2212): com a saída redirecionada para Tee-Object, o Python no Windows usa cp1252. Problema do ambiente/registo, não do código; o README não indica como o resolver. Resolvido com $env:PYTHONUTF8="1" e [Console]::OutputEncoding=UTF8 nesta sessão; comando repetido na linha seguinte |
| 23 | 8 | `python -m src.analise.experiencia_robustez --data-referencia 2020-02-24` (2.ª tentativa) | 12:29:00 | 53 | 1 | sim | 4 e 1 | mesmo UnicodeEncodeError; as definições UTF-8 ainda não tinham sido aplicadas no terminal |
| 24 | 8 | `$env:PYTHONUTF8="1"`; `$env:PYTHONIOENCODING="utf-8"`; `[Console]::OutputEncoding=[System.Text.Encoding]::UTF8` | 12:31:00 | 0 | — | sim | 4 e 1 | definições só desta sessão do terminal, para a saída redirecionada para Tee-Object usar UTF-8; não alteram código nem o .env; o README não as menciona |
| 26 | 8 | `python -m src.analise.experiencia_atributo_2018 --data-referencia 2020-02-24` | 12:33:00 | 5 | 0 | não | | |
| 27 | 8 | `python -m src.analise.experiencia_empresa_d14` | 12:34:00 | 60 | 0 | não | | |
| 28 | 8 | `python -m src.analise.experiencia_limiares` | 12:36:00 | 6 | 0 | não | | |
| 29 | 8 | `python -m src.analise.experiencia_intervalos` | 12:39:00 | 230 | 0 | não | | |
| 30 | 8 | `python -m src.analise.experiencia_descritivas --parte a` | 12:43:00 | 5 | 0 | não | | |
| 31 | 8 | `python -m src.analise.experiencia_descritivas --parte b` | 12:44:00 | 36 | 0 | não | | |
| 32 | 8 | `python -m src.analise.experiencia_descritivas --parte c` | 12:45:00 | 5 | 0 | não | | |
| 33 | 8 | `python -m src.analise.experiencia_descritivas --parte d` | 12:46:00 | 344 | 0 | não | | |
| 34 | 8 | `python -m src.analise.experiencia_descritivas --parte e` | 13:05:00 | 23 | 0 | não | | |
| 35 | 8 | `python -m src.analise.experiencia_monitorizacao` | 13:06:00 | 5 | 0 | não | |  |
| 36 | 8 | `python docs/auditoria/a8_numeros_finais.py` | 13:07:00 | 8 | 0 | não | | |
| 37 | 9 | passo 9 (Metabase) (não corrido agora) | 13:08:00 | — | — | não | | opcional, segundo o guia e a mensagem do grupo; fica para depois do âmbito obrigatório |
| 38 | 10 | `docker compose --env-file .env -f docker/docker-compose.yml up -d mongo_reviews` | 13:11:00 | 811 | 0 | não | | |
| 39 | 10 | `python -m src.bootstrap.configurar_mongo` | 13:26:00 | 1 | 0 | não | | |
| 40 | 10 | `python -m src.bootstrap.importar_reviews` | 13:27:00 | 60 | 0 | não | | |
| 41 | 10 | `python -m src.bootstrap.criar_dw --atualizar` (não corrido) | 13:29:00 | — | — | não | | não corrido: era só para um DW anterior à Fase 9; o DW foi criado de raiz no passo 5 e já aplicou o 12_reviews.sql e os seguintes |
| 42 | 10 | `python -m src.main_etl --etapa reviews --modo inicial --data-referencia 2020-02-24` | 13:32:00 | 139 | 0 | não | | |
| 43 | 10 | `python -m src.utils.verificar_fase9` | 13:34:00 | 29 | 0 | não | | |
| 44 | 10 | `python -m src.utils.verificar_fase9 --amostra 100` (não corrido) | 13:37:00 | — | — | não | | não corrido: o comentário indica uma amostra para validação manual ou assistida, seguida de `--precisao`; é um passo de validação manual que vai além da instalação, e o guia não o pede |
| 45 | 10 | `python -m src.analise.experiencia_reviews --data-referencia 2020-02-24` | 13:38:00 | 9 | 0 | não | | |
| 46 | final | `python -m src.utils.verificar_fase4` | 13:39:00 | 7 | 0 | não | | 30/30 verificações OK (verificação final, depois do passo 10) |
| 47 | final | `python -m src.utils.verificar_fase5` | 13:42:00 | 5 | 0 | não | | 18/18 verificações OK (verificação final) |
| 48 | final | `python -m src.utils.verificar_fase6` | 13:43:00 | 10 | 0 | não | | 13/13 verificações OK (verificação final) |
| 49 | final | `python -m src.utils.verificar_fase9` | 13:44:00 | 36 | 0 | não | | 14/14 verificações OK (verificação final); aviso de palavras-passe de exemplo |
| 50 | final | `python -m pytest -m unitario` | 13:49:00 | 270 | 0 | não | | 587 passed, 2 skipped, 257 deselected; ignorados: typst e pandoc não instalados (a mensagem do grupo esperava 1, o do pandoc; o README só pede o Typst para compilar o relatório) |
| 51 | final | `python docs/auditoria/reproducao-membro-2026-12-16/contar.py` | 13:54:00 | 20 | 0 | não | | critério 2 cumpre (32 de 32); critério 4 cumpre (10 de 10); impressão digital: 31 iguais, 6 diferentes (descritivo) |

(Acrescente linhas se precisar.)

## C. Resultados

**C.1 Verificadores** (âmbito obrigatório). Cole a saída completa de cada um, ou indique o ficheiro em `logs/`.

| Verificador | Esperado | Obtido | Ficheiro em `logs/` |
|---|---|---|---|
| `python -m src.utils.verificar_fase4` | 30/30 | 30/30 | `final_verificar_fase4.txt` |
| `python -m src.utils.verificar_fase5` | 18/18 | 18/18 | `final_verificar_fase5.txt` |
| `python -m src.utils.verificar_fase6` | 13/13 | 13/13 | `final_verificar_fase6.txt` |
| `python -m src.utils.verificar_fase9` | 14/14 | 14/14 | `final_verificar_fase9.txt` |

**C.2 Testes unitários** (`python -m pytest -m unitario`).

| Campo | Resposta |
|---|---|
| Aprovados | 587 |
| Falhados | 0 |
| Ignorados | 2 (typst e pandoc não encontrados) |
| Duração | 267 s (4 min 27 s); 4 min 30 s de relógio |
| Número de testes que o README do commit indicado diz para esta bateria | o README não indica o número; diz só «≈ 3 min» |

**C.3 Script de contagem** (`contar.py`). O JSON fica nesta pasta. Copie aqui o bloco «e)» do fim da saída e o
resumo da impressão digital («d)», linha «resumo»).

| Campo | Resposta |
|---|---|
| Nome do ficheiro JSON | `contar_20261219.json` |
| Código de saída (0 = os critérios 2 e 4 cumprem-se) | 0 |
| Critério 2, contagens (cumpre / não cumpre; quantas de 32) | cumpre (32 de 32) |
| Critério 4, grandezas de referência (cumpre / não cumpre; quantas de 10) | cumpre (10 de 10: 7 leituras, 2 WAPE e o IC) |
| Impressão digital: tabelas iguais / diferentes (descritivo) | 31 iguais; 6 diferentes: dw.fact_previsao (só os modelos ao nível do atributo, exceto A_B0_PURO; os 5 modelos ao nível do produto são iguais), ml.avaliacao_deteccao, ml.comparacao_atributo, ml.comparacao_reviews, ml.robustez_deteccao, ml.sensibilidade_par_ativo |

```text
e) Critérios que dependem só da base
   1. Verificadores: à parte (registo.md, secção C)
   2. Contagens: cumpre (32 de 32)
   3. Testes unitários: à parte (registo.md, secção C)
   4. Grandezas de referência: cumpre (10 de 10: 7 leituras, 2 WAPE e o IC)

resumo: 31 iguais; diferentes: ['dw.fact_previsao', 'ml.avaliacao_deteccao', 'ml.comparacao_atributo', 'ml.comparacao_reviews', 'ml.robustez_deteccao', 'ml.sensibilidade_par_ativo']; sem referência: nenhuma
```

**C.4 Âmbito opcional** (reporta-se à parte e não muda a leitura). Só depois do script de contagem.

| Item | Feito? (sim/não) | Resultado | Duração |
|---|---|---|---|
| Passo 9, Metabase: `verificar_fase7` (esperado 13/13) | não | — | — |
| Passo 11, micro-lotes: códigos de saída e durações de cada comando (também em B) | não | — | — |
| Bateria com bases: `python -m pytest` (por omissão) | não | — | — |
| Bateria com bases: `python -m pytest -m completo` | não | — | — |
| Bateria com bases: `python -m pytest -m lento` | não | — | — |

**C.5 Fim**

| Campo | Resposta |
|---|---|
| Disco livre no fim (GB) | 55,6 |
| Data e hora de fim (UTC) | 2026-12-19 13:55 |
| Tempo total, do início ao fim (h:min) | 2:25 (das 11:30 às 13:55; preparação do clone e dos dados a 18/12, à parte) |
| Tempo do âmbito obrigatório, se for diferente (h:min) | igual |

## D. Desvios e sugestões para o README

Numerados. Para cada um: o passo, o que o README diz (ou não diz), o que fez e o tipo (1 a 5). Inclua também o que
lhe fez falta saber e não estava no README (por exemplo, um pré-requisito, a memória ou o tempo).

1.
2.
3.

## E. Declaração

> «Segui só o README do commit indicado e este formulário; todas as ajudas estão em B e D.»

Confirmo (sim/não): sim  Data (UTC): 2026-12-19

> Nota do grupo (19/12/2026): a secção E chegou por preencher e foi preenchida pelo grupo depois da entrega do formulário, e não por quem reproduziu. A secção D continua por preencher; os desvios estão em B e em `resultados.md` (§6).

---

## Tipos de desvio (regra fixada no pré-registo)

Quem reproduz não altera código. No `.env`, só muda os valores que o README manda ajustar (caminhos, portas e
palavras-passe).

1. **Defeito do README ou da documentação** (instrução errada, em falta ou fora de ordem; pré-requisito, tempo ou
   memória não indicados): regista-se. O README corrige-se depois da reprodução, num commit só de documentação, com
   remissão para o registo. Não obriga a repetir a reprodução.
2. **Defeito de código não bloqueante** (o passo termina e o critério cumpre-se, mas há um comportamento errado, como
   uma mensagem, um aviso ou um tempo excessivo): declara-se como limitação no §9.2.5. Não se corrige nesta
   reprodução.
3. **Defeito de código bloqueante** (um passo falha e o README não tem contorno): a reprodução para nesse passo. A
   correção só entra com as regras do programa: teste visto a falhar e depois a passar, bateria completa, até 18/12 às
   12h00.
   - Se entrar, a reprodução retoma no passo que falhou, num commit novo registado no formulário, e o resultado
     reporta as duas partes.
   - Se não entrar, a leitura é «não reproduzida», e o defeito fica como limitação.
4. **Problema do ambiente da máquina** (pré-requisito do README não cumprido, porta ocupada, antivírus, falta de
   memória): regista-se. Se o README não disser como o resolver, é também do tipo 1.
5. **Pergunta a quem conhece o sistema:** conta sempre como desvio e regista-se com a resposta. Se a resposta não
   estiver no README, é também do tipo 1.

**Commit novo depois de um defeito do tipo 3** (só se a correção entrar):

| Campo | Resposta |
|---|---|
| SHA do commit novo | |
| Passo em que a reprodução retomou | |
