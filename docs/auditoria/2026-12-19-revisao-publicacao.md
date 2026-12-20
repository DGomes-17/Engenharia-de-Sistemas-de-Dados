# Revisão de publicação — 19/12/2026

> Revisão interna, só de leitura e com apoio de IA, da privacidade e das condições de utilização, antes de o
> trabalho passar a público depois do prazo de entrega, por decisão do grupo. Regista o que se verificou, o que se
> corrigiu com commits normais e o que fica para o grupo decidir. Não reproduz nomes, logins, números de estudante,
> e-mails, caminhos com o utilizador do Windows, identificadores de clientes nem valores de palavras-passe: os
> comandos usam marcadores (`<nomes>`, `<ids>`, `<padrão>`) e, para o utilizador do Windows, a variável `$USERNAME`
> do computador onde se geraram as evidências. Não é aconselhamento jurídico.

## 1. Âmbito

- **Árvore:** o ramo `excelencia` em `dacf4b5` (igual a `origin/excelencia` a 19/12/2026) e as pontas dos 7 ramos
  remotos, entre eles `origin/main`, o ramo por omissão do GitHub (`6ca6eef`, de 11/11/2026).
- **Histórico:** 307 commits (`git rev-list --all`), 223 deles publicados (`git rev-list --remotes --tags`); os
  outros 84 estão só nos ramos locais `exc-*` e `exp-*`, que não se enviam. 1524 blobs distintos (1509 publicados)
  e 616 caminhos alguma vez adicionados.
- **Refs remotas:** 7 ramos, a etiqueta `v0.1-relatorio-provisorio` e 22 refs `refs/pull/*` (16 `head` e 6
  `merge`). O GitHub não deixa apagar as `refs/pull/*`, que mantêm acessíveis os commits antigos mesmo depois de se
  apagar um ramo.
- **GitHub:** títulos, descrições, comentários e histórico de edições dos 16 PR (10 integrados e 6 abertos); a
  *release* v0.1 e os seus anexos; as 45 execuções do GitHub Actions (registos, artefactos, segredos e variáveis);
  issues e wiki.
- **Fontes externas:** páginas oficiais do Visuelle 2.0, da Amazon Reviews 2023, do Google Trends e da SIL Open
  Font License; documentação e Termos de Serviço do GitHub.

## 2. Método

- Quatro revisões por tema: condições de utilização e licenças; pessoas e voz do grupo; dados e identificadores;
  segredos e credenciais. Cada uma foi seguida de uma verificação cética, que repetiu a evidência por outro método e
  deu o veredicto (confirmado, parcial ou rejeitado) e a classe final. Os números deste registo são os da
  verificação.
- Classes: **aceitável** (pode ficar público); **corrigido nestes commits** (commit normal, sem reescrever o
  histórico); **para decisão do grupo** (não se resolve sem reescrever o histórico, ou depende de terceiros ou de
  uma escolha do grupo).
- Comandos principais (com as saídas mascaradas):

| O quê | Comando |
|---|---|
| commits, publicados e refs | `git rev-list --all \| wc -l`; `git rev-list --remotes --tags \| wc -l`; `git ls-remote origin` |
| caminhos e maiores blobs | `git log --all --diff-filter=A --name-only --format= \| sort -u`; `git rev-list --all --objects \| cut -d' ' -f1 \| git cat-file --batch-check \| sort -k3 -n` |
| dados brutos | hash de cada linha dos CSV originais do Visuelle 2.0 (e de uma amostra dos ficheiros da Amazon) comparado com todas as linhas dos blobs de texto; hash Git dos ficheiros locais de dados, incluindo as imagens, comparado com os blobs |
| identificadores | `git rev-list --all \| xargs -n 60 git grep -I -l -E '<ids>'` e os padrões de `user_id` e ASIN da Amazon; leitura em memória do xlsx, do docx e dos PDF |
| pessoas e voz | `git grep -c -E '<nomes>\|<padrão>' <ref>` em cada ponta e em todas as versões; `git log --all --format='%an\|%ae' \| sort \| uniq -c` |
| caminhos locais | `git grep -c -i -F "$USERNAME" <ref>`; `git log --all -S"$USERNAME"` |
| segredos | varrimento dos 1524 blobs por tokens, chaves privadas, URL com credenciais, atribuições de palavras-passe e cadeias de alta entropia; metadados de todos os binários |
| GitHub | `gh pr list --state all --json number,title,body,comments,reviews`; GraphQL `userContentEdits`; `gh release view v0.1-relatorio-provisorio --json assets`; `gh api repos/{owner}/{repo}/actions/runs` e registos lidos em memória |
| condições externas | `curl` das páginas citadas na secção 3.1; `gh api repos/HumaticsLAB/visuelle2.0-code/license` |

## 3. Resultados

### 3.1 Aceitável

1. **Dados brutos.** Nenhum ficheiro original do Visuelle 2.0 nem da Amazon Reviews 2023 em nenhuma versão. A
   comparação por hash das linhas dos CSV originais com todos os blobs deu 0 correspondências; nenhum dos 5371
   ficheiros locais de dados é igual a um blob; o maior blob de dados é um registo de execução, com cerca de
   516 KiB. Em `data/` só há os README, os manifestos e os `.gitkeep`.
2. **Resultados derivados.** Os CSV e JSON versionados (`docs/relatorio/anexos/repositorio/G_*.csv`, 15 ficheiros;
   `docs/auditoria/**`; `docs/relatorio/figuras/*.csv`; `notebooks/analise_exploratoria/resultados/`) são métricas
   e agregados por modelo, corte, atributo, segmento ou semana; nenhum tem juntas as colunas de produto, loja e
   semana. Há três extratos mínimos e ilustrativos: `docs/relatorio/figuras/fig1_1_casos_alerta.typ` (vendas
   semanais de 2 produtos em 12 semanas), `docs/relatorio/figuras/cap6_percurso.sql` (3 linhas de talão, sem o
   cliente) e `tests/test_fase1_origem.py` (a primeira linha de talões, com um pseudónimo de cliente).
3. **Pseudónimos de clientes.** Os três da regra I37/Q05 estão no código, nos testes e na documentação interna (27
   ocorrências em 10 ficheiros de texto e uma célula da folha «Decisões» de `docs/acompanhamento_projeto.xlsx`) e
   em nenhum ficheiro de `docs/relatorio/`. Com o do teste do ponto 2, são pseudónimos atribuídos pelos autores do
   Visuelle 2.0: sem o conjunto de dados, não identificam ninguém.
4. **Amazon Reviews 2023.** Nenhum `user_id`, ASIN real ou texto de review em nenhuma versão; os testes usam
   valores sintéticos.
5. **Segredos.** Nenhum `.env`, token, chave privada, chave de cifra do Metabase ou URL com palavra-passe em claro
   no histórico, nas mensagens de commit, nos PR e na *release*. As palavras-passe que ficam públicas são as de
   exemplo do `.env.example`, repetidas no código, nos testes e em evidências; os serviços do Compose só aceitam
   ligações do próprio computador (`127.0.0.1`) desde o primeiro commit, e a CI usa o `.env.example`, sem
   segredos do repositório. Recomendação: não reutilizar estas cadeias noutros serviços.
6. **Binários.** Os metadados do xlsx, do docx, dos PDF, dos PNG, dos JPG e dos SVG não têm nomes nem e-mails;
   nunca entraram pptx, mp4, zip nem notebooks. Oito PNG têm credenciais de conteúdo (C2PA) da ferramenta de IA,
   sem dados pessoais, o que é coerente com a declaração de uso de IA do relatório (cap. 3).
7. **Ligações de sessão do assistente de IA** nas mensagens de commit e nas descrições dos PR #11 a #16: só abrem
   com a conta que as criou.
8. **Outras pastas de utilizador.** Uma conta genérica de fábrica de outra máquina, a pasta do ambiente de
   desenvolvimento em Linux e contas sintéticas dos testes: não identificam ninguém.
9. **GitHub Actions.** 45 execuções, 0 artefactos, 0 segredos e 0 variáveis; os registos, lidos em memória, não
   têm caminhos locais, nomes nem palavras-passe. Não há issues, e a wiki não existe.
10. **`docs/acompanhamento_projeto.xlsx`.** Sem nomes, logins nem números de estudante e sem atribuição de tarefas
    a pessoas.
11. **Condições de utilização** (páginas consultadas a 19/12/2026):
    - **Visuelle 2.0:** a página oficial (https://humaticslab.github.io/forecasting/visuelle) e o formulário de
      acesso não indicam licença nem condições; a página pede a citação do artigo. Os autores publicam o código
      (https://github.com/HumaticsLAB/visuelle2.0-code, `LICENSE.txt`) e a versão arXiv do artigo
      (https://arxiv.org/abs/2204.06972) com a licença CC BY-NC-SA 4.0, sem dizerem se esta cobre os dados. O
      artigo diz que a empresa partilhou parte dos dados «for research and innovation purposes» (Skenderi et al.,
      2022). Publicar o código e os resultados agregados, sem os dados, com citação e sem uso comercial, é
      compatível com a leitura mais prudente, que o grupo adota (`data/sources/README.md`).
    - **Amazon Reviews 2023:** a página (https://amazon-reviews-2023.github.io/) tem só o aviso de copyright e a
      citação; o repositório não tem dados da Amazon.
    - **Google Trends:** as séries vêm do Visuelle 2.0, e o relatório indica a origem (cap. 2). Melhoria opcional:
      «Fonte: Google Trends, via Visuelle 2.0» na legenda da figura do Dashboard 5.
    - **Ferramentas e bibliotecas:** nenhuma foi copiada para o repositório (sem `node_modules` nem código de
      terceiros com aviso de licença).
    - **Fontes Carlito:** a SIL Open Font License 1.1 permite redistribuí-las; o aviso de direitos de autor e o URL
      da licença já estavam nos metadados das fontes. Junta-se um `LEIA-ME.md`, como boa prática (secção 3.2).

### 3.2 Corrigido nestes commits

Commits normais, sem reescrever o histórico: `bc7b7fe` (evidências), `61dad47` (auditorias), `aa034cc` (condições e
fontes), `6d3604f` (verificador e *hook*; a bateria unitária do *hook* passou com 711 testes e 1 ignorado) e o commit
deste registo (índice e cap. 9).

| Ponto | Correção | Como verificar |
|---|---|---|
| A secção «Privacidade e condições de utilização» do índice de anexos mandava manter o repositório com acesso controlado até haver uma revisão de privacidade e das condições do Visuelle 2.0 | `docs/relatorio/anexos/indice.typ`: o estado real (privado até ao fim do prazo; público depois, sem os dados), o resultado desta revisão e os pontos para decisão | `git grep -c 'acesso controlado' HEAD -- docs/relatorio` não devolve nada |
| Condições do Visuelle 2.0 desatualizadas e incompletas | `data/sources/README.md` (Condições) e cap. 2: verificação de 19/12/2026, licença CC BY-NC-SA 4.0 do código e do artigo, finalidade declarada no artigo e leitura adotada pelo grupo | `git grep -n '19/12/2026' HEAD -- data/sources/README.md docs/relatorio/capitulos/cap2.typ` |
| Três frases do ADR-0014 afirmavam condições do Visuelle 2.0 que nenhuma fonte oficial indica | emenda de 2026-12-19 e correção das opções A e B e de «Como explicar ao professor» | `git grep -n 'licença declarada' HEAD -- docs/decisoes/ADR-0014-dados-e-binarios-fora-do-git.md` |
| As fontes Carlito não tinham o aviso de licença em texto | `docs/relatorio/fonts/LEIA-ME.md`, com a linha de direitos de autor, a licença e o URL do texto oficial; referido em `docs/relatorio/README.md` | `git ls-files docs/relatorio/fonts` |
| O cap. 9 dizia só que o repositório é privado | «privado até ao fim do prazo»; o pré-registo continua a não ser um registo público independente | `git grep -n 'até ao fim do prazo' HEAD -- docs/relatorio/capitulos/cap9.typ` |
| Caminhos com o utilizador do Windows em 8 ficheiros de evidência de 15 a 18/12 (114 linhas) | o marcador `<utilizador>`, como no TST-21 (`b205af9`); o *hook* de pré-commit passa a recusar caminhos da pasta pessoal de quem faz o commit | `git grep -c -i -F "$USERNAME" HEAD -- .` não devolve nada |
| O teste e o verificador do relatório tinham nomes e números de estudante reais | o verificador lê os nomes da capa; o teste usa nomes, números e frases fictícios | `python -m pytest tests/unitarios/test_relatorio.py`; `python -m src.utils.relatorio verificar` |
| A auditoria inicial e o inventário listavam os logins dos colaboradores e falavam de uma conta em falta | contagens («4 contas de colaborador para 5 membros, verificado a 08/11») | `git grep -n -E 'membro sem conta\|sem conta associada\|5\.º membro' HEAD -- docs/auditoria/2026-11-08-auditoria-inicial.md docs/auditoria/evidencias/inventario-detalhado.md` não devolve nada |
| Os resultados do programa de excelência falavam de «o coordenador» e de «a coordenação» | «a integração», o passo que propaga os resultados | `git grep -c -i -E 'coordenador\|coordenação' HEAD -- docs/auditoria/2026-12-14-excelencia` não devolve nada |
| A auditoria final e o verificador do relatório atribuíam decisões a uma pessoa | «decisão do grupo» | `git grep -c -i -E 'decis(ão\|ões) do utilizador' HEAD -- docs/auditoria src` não devolve nada |

### 3.3 Para decisão do grupo

A revisão não escolhe. Para cada ponto há quatro opções:

- **(a) publicar assim;**
- **(b) corrigir sem reescrever o histórico** (commit normal, edição no GitHub ou *merge*): muda o que se vê nas
  pontas e nas páginas, mas as versões anteriores continuam no histórico e nas `refs/pull/*`;
- **(c) repositório novo, só com o estado final,** mantendo este privado: não leva o histórico, mas perde as datas
  dos commits citados como prova (o relatório cita 11 commits, e a documentação cita 142 hashes de commits) e a
  ligação aos PR; a autoria do repositório novo fica na conta que o criar;
- **(d) não publicar.**

**1. Versões anteriores de documentos com formulações revistas a 14/12/2026.** As formulações sobre a organização
do trabalho foram revistas em `87b02d4` e `0585b41` (14/12/2026); as versões de 09/11 a 14/12 continuam no histórico
de 7 ficheiros e em 6 mensagens de commit, e há linhas com nomes de membros fora da capa em versões antigas de 35
ficheiros. Dos 223 instantâneos publicados, 222 têm pelo menos uma destas formulações (depois de 14/12, quase
sempre só num teste, corrigido nestes commits). Evidência: `git log --all -G'<padrão>' --name-only`;
`git log --all -i -E --grep='<padrão>'`. (a) quem abrir um commit, o *blame* ou uma versão anterior a 14/12 lê as
versões antigas; (b) não se aplica: um commit não muda versões nem mensagens antigas; (c) e (d) não as expõem.

**2. Metadados de autoria dos commits.** Cada commit guarda o nome e o e-mail de quem o fez. Há 3 identidades de
autor: uma com um e-mail institucional, cuja parte local é igual ao utilizador do Windows mascarado nas evidências;
uma com um e-mail pessoal, só no commit raiz (`2641f0f`, também alvo da etiqueta v0.1); e o endereço *noreply* do
GitHub, nos *merges* dos PR. Os PR e as execuções do Actions mostram também a conta que os abriu. Evidência:
`git log --all --format='%an|%ae' | sort | uniq -c`. (a) ficam públicos, e cada membro decide sobre o seu e-mail;
(b) não se aplica (só os commits futuros podem usar outro endereço, por exemplo o *noreply* do GitHub); (c) não os
leva, mas a autoria passa a ser só a da conta que criar o repositório; (d) não os expõe.

**3. Materiais da UC: o enunciado e o modelo do relatório do docente, com os contactos dos docentes, e o
logótipo.** O enunciado (`docs/enunciado/202627-UM-MIA-ESD-Enunciado-Trabalho-Pratico.pdf`) está no histórico desde
`074f1cb`, em todos os ramos remotos e nas `refs/pull/2` a `16`; não tem aviso de licença e tem os e-mails
institucionais dos docentes, que a auditoria inicial também cita (com excertos do enunciado). O modelo Typst
(`template.typ`, `cover.typ` e a versão original de `main.typ`) e o logótipo `images/uminho.png` estão desde
`e991e93` e `2bbb44c`, em 3 ramos remotos e nas `refs/pull/14` a `16`. Sem licença, os direitos ficam com os
autores, e os Termos de Serviço do GitHub (D.3) dizem que quem publica é responsável por ter o direito de o fazer.
Evidência:
`git log --all --diff-filter=A --format='%h %ad' -- docs/enunciado docs/relatorio/template.typ docs/relatorio/cover.typ docs/relatorio/images`;
`git branch -r --contains 074f1cb`. (a) com autorização escrita dos docentes, e com uma nota no README sobre a
autoria destes ficheiros; (b) retirar da ponta o PDF e os contactos, que continuam no histórico e nas
`refs/pull/*` (o modelo é preciso para compilar o relatório); (c) sem estes ficheiros, ou com eles se houver
autorização; (d) não os expõe.

**4. Ausência de LICENSE.** Não há LICENSE, COPYING nem NOTICE em nenhuma versão. Sem licença, aplicam-se os
direitos de autor por omissão: quem visita pode ver o repositório e criar uma bifurcação dentro do GitHub (Termos de
Serviço, D.5), mas não pode reutilizar, copiar para fora nem adaptar o trabalho. Evidência:
`git log --all --format= --name-only | sort -u | grep -i -E '(^|/)(LICEN[CS]E|COPYING|NOTICE)'` não devolve nada.
(a) sem licença, o trabalho fica visível sem dar permissões; (b) um commit com um LICENSE, por exemplo uma licença
permissiva ou *copyleft* para o código e uma Creative Commons para a documentação, com uma secção sobre materiais de
terceiros no README. Precisa do acordo dos cinco coautores; não pode cobrir o enunciado, o modelo, o logótipo nem as
fontes Carlito; os resultados derivados do Visuelle 2.0 ficam fora dela ou em termos compatíveis com a CC BY-NC-SA
4.0; e, uma vez dada, não se retira das cópias já obtidas; (c) a mesma escolha, no repositório novo; (d) não se
aplica.

**5. Release v0.1 com o relatório provisório.** A *release* `v0.1-relatorio-provisorio` (etiqueta leve em
`2641f0f`) tem o relatório provisório em DOCX e PDF (10,6 MB e 11,2 MB), com o mesmo SHA-256 dos ficheiros desse
commit. O conteúdo não tem nomes, números de estudante, e-mails, caminhos locais nem identificadores de clientes.
Evidência: `gh release view v0.1-relatorio-provisorio --json assets`; `git cat-file -p <blob> | sha256sum`. (a) a
versão provisória fica pública; (b) apagar a *release* e a etiqueta, o que é uma operação normal, mas os ficheiros
continuam no commit `2641f0f`; (c) não a leva; (d) não a expõe.

**6. Descrições dos PR.** As descrições de 5 PR (#1, #2, #10, #14 e #16) atribuem ações ou decisões a uma pessoa,
e a do #10 escreve também o valor de exemplo da palavra-passe de administrador do Metabase (o mesmo do
`.env.example`). 10 dos 16 PR têm histórico de edições, que quem lê o repositório também vê; as revisões antigas dos
#1, #2 e #10 têm os mesmos textos. Não há comentários nem revisões nos PR. Evidência:
`gh pr list --state all --json number,body`; GraphQL `pullRequests { nodes { number userContentEdits { totalCount } } }`.
(a) ficam públicas com o repositório; (b) editar as descrições no GitHub, com a voz do grupo e o nome da variável
`METABASE_ADMIN_PASSWORD` em vez do valor, e apagar as revisões antigas no histórico de edições de cada descrição,
sem tocar no Git; (c) não leva os PR; (d) não as expõe.

**7. Ramos remotos antigos e o `main` ainda sem a higiene deste ramo.** O `origin/main` (ramo por omissão,
`6ca6eef`) e os ramos `auditoria-final`, `correcoes-v09`, `documentacao-defesa` e `relatorio-typst` têm na ponta
`docs/contexto_novo_chat.md`, 37 linhas com o caminho do utilizador do Windows e as formulações revistas a 14/12;
estes e o `higiene-final` têm um e-mail pessoal numa tabela do inventário. O `correcoes-v09` e o
`documentacao-defesa` foram refeitos com *rebase*: não são antecessores de `excelencia`, mas
`git cherry origin/excelencia <ramo>` mostra um equivalente para cada commit. Evidência: `git branch -a --contains b205af9`;
`git grep -c -i -F "$USERNAME" origin/<ramo>`; `git grep -n -i '@gmail\.com' origin/<ramo>`. (a) o ramo por
omissão mostra a versão de 11/11; (b) depois das correções da secção 3.2, integrar a cadeia #11→#16 no `main` com
*merges* normais, apagar os ramos remotos já integrados e não enviar os ramos locais `exc-*` e `exp-*`; o conteúdo
antigo continua no histórico e nas `refs/pull/*`; (c) e (d) não os expõem. A ordem conta: um *merge* do #16 antes
das correções levaria para o `main` os caminhos que a secção 3.2 retira.

**8. Nomes e números de estudante na capa.** A capa do relatório (`docs/relatorio/main.typ`) e a linha da equipa na
Tabela 3.1 (`docs/relatorio/capitulos/cap3.typ`) têm os nomes e os números de estudante dos cinco membros, no
histórico desde `e991e93`. É normal num relatório académico, mas num repositório público os números ficam ao lado
dos nomes; cada membro dá o seu acordo. Evidência: `git grep -c -E '<padrão dos números>' HEAD`. (a) ficam públicos;
(b) retirar os números da ponta, que continuam no histórico; (c) sem os números, se o grupo quiser; (d) não os
expõe.

**9. Registo da reprodução P-23.** O registo (`docs/auditoria/reproducao-membro-2026-12-16/registo.md`) tem a
secção C, de resultados, por preencher, e o cap. 9 diz que esta reprodução não tinha terminado a 15/12/2026. (a) o
registo fica público assim; (b) um commit normal preenche o registo ou fecha a P-23 com uma nota sobre o estado;
(c) a mesma escolha, no repositório novo; (d) não se aplica.
*Nota de 19/12/2026, posterior a esta revisão:* a P-23 correu nesse dia; o registo preenchido (sem o nome da pessoa
nem o da máquina), os logs e os resultados estão na mesma pasta (`resultados.md`), pelo caminho (b).

## 4. Fora do âmbito e por verificar

- O e-mail que o formulário do Visuelle 2.0 possa ter enviado com a ligação de descarga: a mensagem de confirmação
  do formulário dá a ligação logo no ecrã, sem condições, mas a caixa de correio de quem preencheu o formulário não
  foi vista.
- A declaração de disponibilidade de dados do artigo de 2024 no *Journal of Forecasting* (Skenderi et al., 2024),
  que não foi possível abrir, e as regras da UMinho e dos docentes sobre a publicação de trabalhos, do enunciado,
  do modelo e do logótipo.
- O direito *sui generis* das bases de dados (Diretiva 96/9/CE): a conclusão de que métricas e agregados não são
  uma extração substancial é uma apreciação técnica, não jurídica.
- O texto dentro das imagens (sem OCR) e o `.env` dos outros computadores: a igualdade entre as palavras-passe
  locais e as de exemplo só se verificou no computador do grupo.
- Repetir, imediatamente antes de mudar a visibilidade, as verificações por blob sobre as refs remotas, porque o
  repositório pode mudar até lá.

## Nota de 2026-12-20: repositório público

O grupo tornou público o próprio repositório (e não um repositório novo só com o estado final), antes do envio do relatório. Ficam assim públicos o histórico, os autores dos commits e as descrições dos PR, como esta revisão descrevia nas opções. O relatório passa a dar o URL e a etiqueta da versão entregue (`v1.0`), e o `main` recebe os PR #11 a #16, porque estava 191 commits atrás do ramo `excelencia`. A licença e os materiais da UC continuam por decidir pelo grupo.
