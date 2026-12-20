# P-23 (C14) — Guia para quem reproduz o sistema na sua máquina

O grupo quer saber se o README chega para pôr o sistema a funcionar noutra máquina, nas mãos de quem não o usou para
construir o sistema. A experiência foi registada antes de ser pedida (P-23 em `docs/ideias.md`), e o resultado
publica-se seja qual for. No relatório, escreve-se «reprodução por um membro do grupo, na sua máquina, seguindo o
README». O seu nome não aparece.

## O que recebe (e nada mais)

- **Repositório** (privado): acesso no GitHub, ou um `git bundle`, no commit **indicado na mensagem do grupo** (o commit que contém esta pasta; `git rev-parse HEAD` tem de dar esse SHA). Depois de clonar,
  `git checkout <SHA>` e confirme com `git rev-parse HEAD`.
- **CSV do Visuelle 2.0** (cerca de 155 MB): a cópia do grupo, partilhada só dentro do grupo, ou a do formulário
  oficial do HumaticsLab. Não os redistribua nem os ponha dentro do repositório.
- **Amazon Reviews 2023**: os ficheiros `Amazon_Fashion.jsonl.gz` e `meta_Amazon_Fashion.jsonl.gz` (cerca de
  0,5 GB), do URL oficial indicado em `data/sources/README.md`
  (`https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/`).
- **Nesta pasta**, no mesmo commit: este guia, o formulário `registo.md` e o script `contar.py`.

O próprio sistema confirma que os dados estão intactos: `integridade verificar` para os 5 CSV e o manifesto das
reviews no `importar_reviews`.

## Pré-requisitos

Docker Desktop, Python 3.14 e Git, com cerca de **10 GB livres** em disco. Para planear, o grupo mediu isto na
reprodução de raiz de 15/12/2026 (E23, `docs/auditoria/e2e-2026-12-15/resultados.md`), no computador do grupo
(Windows 11; Docker/WSL2 com 8 CPU e 15,4 GiB de memória; Python 3.14.7):

- **Tempo:** 38 min de execução dos comandos dos passos 1, 3 a 8 e 10, com os contentores já criados. Os mais longos
  foram a análise do passo 8 (≈ 17 min) e o passo 10 (≈ 9 min). A bateria unitária levou mais 3 min e os quatro
  verificadores cerca de 1,5 min. Ficaram de fora o passo 2 (transferir as imagens e criar os contentores), a
  transferência dos dados e as linhas do passo 8 acrescentadas ao README depois dessa reprodução (outras
  experiências), que não foram medidas. O pré-registo prevê 3 a 5 h para o âmbito obrigatório num portátil.
- **Memória:** o pico de um processo Python foi 1,6 GiB (carga dos factos internos, passo 6). Os contentores chegaram
  a 0,7 GiB (origem), 1,3 GiB (DW) e 1,5 GiB (MongoDB), em passos diferentes, pelo `docker stats` (inclui a cache).
  Não medimos com menos memória.
- **Disco:** bases de dados 0,9 GB (origem), 2,9 GB (DW) e 0,9 GB (MongoDB); `.venv` 0,5 GB; dados 0,7 GB; imagens
  Docker ≈ 0,6 GB (PostgreSQL) e 1,3 GB (MongoDB), mais 1,5 GB se fizer o passo 9 (Metabase).

Estes números vêm dessa medição, e não do README. Se o README do commit indicado não os tiver e lhe fizerem falta,
registe-o em D.

## Âmbito

- **Obrigatório:**
  - os passos 1 a 8 e 10 do README, com a stack Docker da sua máquina (se já houver contentores ou volumes do
    projeto, registe-o em A);
  - os quatro verificadores: `python -m src.utils.verificar_fase4`, `verificar_fase5`, `verificar_fase6` e
    `verificar_fase9`, depois do passo 10;
  - `python -m pytest -m unitario`;
  - no fim, `python docs/auditoria/reproducao-membro-2026-12-16/contar.py`, a partir da raiz do repositório, com o
    `.venv` ativo. Só lê as bases e grava `contar_<AAAAMMDD>.json` nesta pasta.
- **Opcional,** só depois do script de contagem, e reportado à parte (C.4): o passo 9 (Metabase e
  `verificar_fase7`), o passo 11 (micro-lotes) e a bateria com bases (`python -m pytest`, `-m completo` e `-m lento`;
  os `lento` apagam e recriam a base de origem).

## Regras

- **Só o README** do commit indicado, este guia e o `registo.md`. Não há chamadas nem ajuda em direto.
- **Uma pergunta conta como desvio** (tipo 5). Pode fazê-la, mas regista-se em B, com a resposta.
- **Não altere código.** No `.env`, mude só os valores que o README manda ajustar (caminhos, portas e
  palavras-passe).
- **Se um passo falhar** e o README não tiver contorno, pare nesse passo e registe-o (tipo 3; ver o fim do
  `registo.md`).
- **Preencha o `registo.md` durante a reprodução:** uma linha por comando em B, a saída de cada comando em `logs/`, e
  nada que identifique a pessoa ou a máquina (nos caminhos, `<utilizador>`).

## Prazo e devolução

- Quem se oferecer avisa o grupo **até 16/12**. A reprodução e o registo terminam **até 18/12 às 12h00**. Sem
  conclusão nesse prazo, a experiência fica «não feita» e o relatório não muda.
- Para devolver, comprima esta pasta (`registo.md` preenchido, `logs/` e `contar_<AAAAMMDD>.json`) e envie-a ao
  grupo pelo canal interno habitual. Não faça commit nem push: é o grupo que publica a pasta.
- Guarde o clone e os contentores até o grupo confirmar que recebeu a pasta.
