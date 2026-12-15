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
| Data e hora de início (UTC) | |
| `git rev-parse HEAD` (tem de ser o SHA indicado no `guia.md`) | |
| Participou na escrita do README? (sim/não) | |
| Participou nas execuções de referência do sistema? (sim/não) | |
| Já tinha instalado o sistema? (sim/não; quando) | |
| Havia contentores ou volumes do projeto na máquina antes de começar? (`docker ps -a`, `docker volume ls`; sim/não; o que fez) | |
| Sistema operativo e versão | |
| Processador (modelo e núcleos) | |
| RAM (GB) | |
| Disco livre no início (GB) | |
| Versão do Docker Desktop (`docker --version`) | |
| Versão do Python (`python --version`) | |
| Versão do Git (`git --version`) | |
| Memória e CPU atribuídas ao Docker/WSL2 (`docker info`: «CPUs» e «Total Memory») | |
| De onde vieram os CSV do Visuelle 2.0 (cópia do grupo ou formulário oficial) | |
| De onde vieram os dois ficheiros das Amazon Reviews 2023 (URL) | |
| Como guardou as saídas dos comandos (copiar do terminal, `Tee-Object`, outro) | |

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
| 1 | | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
| 5 | | | | | | | | |
| 6 | | | | | | | | |
| 7 | | | | | | | | |
| 8 | | | | | | | | |
| 9 | | | | | | | | |
| 10 | | | | | | | | |
| 11 | | | | | | | | |
| 12 | | | | | | | | |
| 13 | | | | | | | | |
| 14 | | | | | | | | |
| 15 | | | | | | | | |
| 16 | | | | | | | | |
| 17 | | | | | | | | |
| 18 | | | | | | | | |
| 19 | | | | | | | | |
| 20 | | | | | | | | |
| 21 | | | | | | | | |
| 22 | | | | | | | | |
| 23 | | | | | | | | |
| 24 | | | | | | | | |
| 25 | | | | | | | | |
| 26 | | | | | | | | |
| 27 | | | | | | | | |
| 28 | | | | | | | | |
| 29 | | | | | | | | |
| 30 | | | | | | | | |
| 31 | | | | | | | | |
| 32 | | | | | | | | |
| 33 | | | | | | | | |
| 34 | | | | | | | | |
| 35 | | | | | | | | |
| 36 | | | | | | | | |
| 37 | | | | | | | | |
| 38 | | | | | | | | |
| 39 | | | | | | | | |
| 40 | | | | | | | | |

(Acrescente linhas se precisar.)

## C. Resultados

**C.1 Verificadores** (âmbito obrigatório). Cole a saída completa de cada um, ou indique o ficheiro em `logs/`.

| Verificador | Esperado | Obtido | Ficheiro em `logs/` |
|---|---|---|---|
| `python -m src.utils.verificar_fase4` | 30/30 | | |
| `python -m src.utils.verificar_fase5` | 18/18 | | |
| `python -m src.utils.verificar_fase6` | 13/13 | | |
| `python -m src.utils.verificar_fase9` | 14/14 | | |

**C.2 Testes unitários** (`python -m pytest -m unitario`).

| Campo | Resposta |
|---|---|
| Aprovados | |
| Falhados | |
| Ignorados | |
| Duração | |
| Número de testes que o README do commit indicado diz para esta bateria | |

**C.3 Script de contagem** (`contar.py`). O JSON fica nesta pasta. Copie aqui o bloco «e)» do fim da saída e o
resumo da impressão digital («d)», linha «resumo»).

| Campo | Resposta |
|---|---|
| Nome do ficheiro JSON | `contar_<AAAAMMDD>.json` |
| Código de saída (0 = os critérios 2 e 4 cumprem-se) | |
| Critério 2, contagens (cumpre / não cumpre; quantas de 32) | |
| Critério 4, grandezas de referência (cumpre / não cumpre; quantas de 10) | |
| Impressão digital: tabelas iguais / diferentes (descritivo) | |

```text
(cole aqui o bloco «e)» e a linha «resumo» da saída do contar.py)
```

**C.4 Âmbito opcional** (reporta-se à parte e não muda a leitura). Só depois do script de contagem.

| Item | Feito? (sim/não) | Resultado | Duração |
|---|---|---|---|
| Passo 9, Metabase: `verificar_fase7` (esperado 13/13) | | | |
| Passo 11, micro-lotes: códigos de saída e durações de cada comando (também em B) | | | |
| Bateria com bases: `python -m pytest` (por omissão) | | | |
| Bateria com bases: `python -m pytest -m completo` | | | |
| Bateria com bases: `python -m pytest -m lento` | | | |

**C.5 Fim**

| Campo | Resposta |
|---|---|
| Disco livre no fim (GB) | |
| Data e hora de fim (UTC) | |
| Tempo total, do início ao fim (h:min) | |
| Tempo do âmbito obrigatório, se for diferente (h:min) | |

## D. Desvios e sugestões para o README

Numerados. Para cada um: o passo, o que o README diz (ou não diz), o que fez e o tipo (1 a 5). Inclua também o que
lhe fez falta saber e não estava no README (por exemplo, um pré-requisito, a memória ou o tempo).

1.
2.
3.

## E. Declaração

> «Segui só o README do commit indicado e este formulário; todas as ajudas estão em B e D.»

Confirmo (sim/não): ____  Data (UTC): ____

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
