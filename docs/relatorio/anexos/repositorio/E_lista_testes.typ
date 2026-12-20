// Lista completa dos testes (material do repositório; não entra no PDF do relatório, que a leva em anexo como CSV).
// Os dados vêm de ../E_dados.typ, gerado por ../gerar_anexo_e.py a partir da recolha do pytest (TST-06, MB-10).
// Compilar à parte, na raiz do repositório:
//   typst compile --root docs/relatorio docs/relatorio/anexos/repositorio/E_lista_testes.typ
#import "../E_dados.typ": recolha, lista-testes

#set page(paper: "a4", flipped: true, margin: 1.5cm, numbering: "1")
#set text(lang: "pt", size: 7.5pt)
#set par(justify: false)
#show raw: set text(size: 7pt)
// Nomes longos quebram depois de «_», «.», «/» e «[» em vez de saírem da célula (como no zaza.typ).
#show raw: it => {
  show regex("[_./\[]"): c => c + sym.zws
  it
}

#let testes = csv(bytes(lista-testes), row-type: dictionary)
#let data-pt(iso) = iso.split("-").rev().join("/")

#heading(level: 1)[Lista completa dos testes automáticos (material do repositório)]

Recolha do pytest de #data-pt(recolha.data) (commit #raw(recolha.commit)), feita por `docs/relatorio/anexos/gerar_anexo_e.py` com `pytest --collect-only -m ""`: #recolha.testes testes de #recolha.funcoes funções (algumas funções são parametrizadas). Substitui a exportação da folha «Testes» de `docs/acompanhamento_projeto.xlsx` (31/10/2026), que deixou de ser fonte. A lista diz que testes existem e o que verificam; os resultados das execuções estão no Anexo E do relatório. O que cada teste verifica é a 1.ª frase da docstring ou, sem docstring, o nome da função em palavras.

#table(
  columns: (auto, auto, 1.6fr, auto, auto, 2fr),
  stroke: 0.4pt + rgb("9aa3b2"),
  inset: (x: 3pt, y: 2pt),
  table.header([*Fase*], [*Ficheiro*], [*Teste*], [*Marcadores*], [*Seleção*], [*O que verifica*]),
  ..testes.map(t => (
    t.fase,
    raw(t.ficheiro.split("/").last()),
    raw(t.teste),
    t.marcadores,
    t.selecao,
    t.descricao,
  )).flatten(),
)
