// Anexo I — inventário de scripts e consultas. As tabelas I.1 a I.3 vêm de I_dados.typ, gerado por
// gerar_anexo_i.py a partir do repositório (git ls-files): não se escrevem contagens de linhas à mão (REL2-08).
#import "../zaza.typ": *
#import "I_dados.typ": inventario, lista-codigo

#let codigo = csv(bytes(lista-codigo), row-type: dictionary)
#let do-grupo(g) = codigo.filter(r => r.grupo == g)
#let soma(lista, campo) = lista.map(r => int(r.at(campo))).sum()
#let milhar(n) = {
  let s = str(n)
  let partes = ()
  while s.len() > 3 {
    partes.insert(0, s.slice(s.len() - 3))
    s = s.slice(0, s.len() - 3)
  }
  partes.insert(0, s)
  partes.join(sym.space.nobreak)
}
#let data-pt(iso) = iso.split("-").rev().join("/")
#let funcao(r) = eval(r.funcao, mode: "markup")
#let tabela-ficheiros(lista, cabecalho: [Função], cartoes: false) = {
  let colunas = if cartoes { (auto, auto, auto, 1fr) } else { (auto, auto, 1fr) }
  align(center, table(
    columns: colunas,
    align: if cartoes { (left, right, right, left) } else { (left, right, left) },
    table.header(..([Ficheiro], [Linhas]) + if cartoes { ([Cartões],) } else { () } + (cabecalho,)),
    table.hline(),
    ..lista.map(r => (raw(r.caminho), r.linhas) + if cartoes { (r.cartoes,) } else { () } + (funcao(r),)).flatten(),
    table.hline(),
    ..([*Total (#lista.len() ficheiros)*], [*#milhar(soma(lista, "linhas"))*])
      + if cartoes { ([*#soma(lista, "cartoes")*],) } else { () } + ([],),
  ))
}

#let sql = do-grupo("sql")
#let consultas = do-grupo("consultas")
#let python = do-grupo("python")
#let linhas-sql = soma(sql, "linhas") + soma(consultas, "linhas")

#inicio-anexo("I")
#attachment(caption: [Inventário de scripts e consultas], numbering: "A")[

Inventário dos ficheiros de código do repositório: caminho, número de linhas e função. #strong[O código não é reproduzido]: são #milhar(linhas-sql) linhas de SQL, em #(sql.len() + consultas.len()) ficheiros, e #milhar(soma(python, "linhas")) linhas de Python, em #python.len() módulos, que ficam no repositório.

As tabelas não são escritas à mão. São geradas pelo script `docs/relatorio/anexos/gerar_anexo_i.py` a partir dos ficheiros que o Git conhece (`git ls-files database src`), à data de #data-pt(inventario.data) (commit #raw(inventario.commit)). A versão anterior deste anexo, escrita à mão a 31/10/2026, ficou desatualizada com as Fases 9 e 10 e com a auditoria final: faltavam ficheiros, e as contagens de linhas já não correspondiam ao código. Gerar o inventário evita que isso se repita: depois de mudar o código, volta-se a correr o script e o anexo acompanha.

- #strong[Linhas]: linhas físicas do ficheiro, incluindo as vazias e os comentários. É a contagem do `wc -l`, mais 1 quando a última linha não termina em mudança de linha. O `Measure-Object -Line` do PowerShell dá menos, porque não conta as linhas vazias.
- #strong[Função]: escrita a partir do cabeçalho de cada ficheiro (comentário inicial do SQL ou _docstring_ do módulo Python). O script avisa quando aparece um ficheiro sem descrição.
- Ficam de fora os #inventario.init-vazios ficheiros `__init__.py` vazios, que só marcam os pacotes. Os dois `__init__.py` com código (`src/metabase` e `src/reviews`) entram na I.3.

=== I.1 SQL --- base de origem e #emph[data warehouse]
<sec-i-1>
#figure(kind: table, caption: legenda[Ficheiros SQL][\(aplicados por ordem numérica: `importar_origem.py` aplica os da origem; `criar_dw.py` aplica os do DW, de 01 a 18)])[

#tabela-ficheiros(sql)

] <tab-i-1>
Os ficheiros do DW nunca são editados depois de aplicados. Cada mudança à estrutura vai para um ficheiro novo, com o número seguinte: de 12 a 18, a Fase 9, as decisões D-03, D-09 e D-12, a auditoria final, a verificação final e a operação e monitorização (ADR-0025). O `criar_dw.py` guarda o SHA-256 de cada ficheiro aplicado e recusa um ficheiro já aplicado que tenha mudado (ETL-09). Assim, um DW criado numa versão anterior chega ao estado atual com `criar_dw --atualizar`, e o histórico da estrutura fica reprodutível (#ref(<anexo-h>)).

=== I.2 SQL --- consultas dos dashboards
<sec-i-2>
#figure(kind: table, caption: legenda[Consultas][\(#soma(consultas, "cartoes") consultas no total, que dão os #soma(consultas, "cartoes") cartões dos #consultas.len() dashboards do Metabase)])[

#tabela-ficheiros(consultas, cabecalho: [Dashboard], cartoes: true)

] <tab-i-2>
Cada cartão começa por uma linha `-- [chave] Título` no ficheiro SQL. O provisionamento lê os ficheiros e cria um cartão por bloco (`src/metabase/consultas.py`), e os testes da Fase 7 correm as mesmas consultas fora do Metabase. Por isso, a contagem de cartões usa o mesmo leitor que o provisionamento, e não uma contagem de texto.

=== I.3 Python
<sec-i-3>
#figure(kind: table, caption: legenda[Módulos Python][\(sem os `__init__.py` vazios)])[

#tabela-ficheiros(python)

] <tab-i-3>
=== I.4 Outros ficheiros do repositório
<sec-i-4>
Estes ficheiros não entram na contagem de linhas: são configuração, dados de controlo, testes ou documentação.

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Caminho], [Conteúdo],),
    table.hline(),
    [`docker/docker-compose.yml`], [4 serviços: PostgreSQL 16 (origem e DW), Metabase v0.58.38 e MongoDB 8.0.34 (reviews, Fase 9)],
    [`.env.example`], [modelo do `.env`, com marcadores no lugar dos segredos (#ref(<anexo-h>))],
    [`requirements.lock`, `requirements.txt`], [versões exatas do ambiente validado; intervalos de versões, só para atualizar (ADR-0015)],
    [`pytest.ini`], [marcadores dos testes e seleção por omissão (sem `lento` nem `completo`)],
    [`ruff.toml`], [regras da verificação estática (`ruff`) que a CI corre],
    [`.github/workflows/ci.yml`], [CI: `ruff`, validação do `docker-compose.yml` e bateria unitária, em cada PR e _push_ para o `main` (ADR-0016)],
    [`.githooks/pre-commit`], [_hook_ de pré-commit, que chama `src/utils/antes_do_commit.py` (D-08)],
    [`.gitattributes`], [fins de linha: LF no repositório e sempre LF nos scripts de shell, no _hook_ e na fonte Typst],
    [`tests/`], [#inventario.ficheiros-teste ficheiros de testes: #(inventario.ficheiros-teste - inventario.ficheiros-teste-unitarios) de aceitação e integração, organizados por fase ou por tema, e #inventario.ficheiros-teste-unitarios unitários em `tests/unitarios/` (#ref(<anexo-e>))],
    [`data/sources/manifesto_sha256.csv`, `data/sources/manifesto_reviews_sha256.csv`], [manifestos SHA-256 dos 5 CSV originais do Visuelle 2.0 e dos 2 ficheiros do Amazon Reviews 2023],
    [`notebooks/analise_exploratoria/`], [scripts e resultados da análise exploratória],
    [`docs/relatorio/`], [fonte Typst deste relatório, figuras, ficheiros BPMN e scripts de geração (ADR-0022)],
    [`docs/relatorio/anexos/repositorio/`], [CSV completos do #ref(<anexo-e>) e do #ref(<anexo-g>) e dicionário de dados completo],
    [`docs/auditoria/`], [relatórios e scripts das auditorias e da validação de ponta a ponta (#ref(<anexo-f>))],
  )]

] <anexo-i>
