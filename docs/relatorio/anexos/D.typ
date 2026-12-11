// Convertido de docs/relatorio/anexos/D_diagramas_bpmn.md (ADR-0022); nota dos fins de linha a 11/12/2026 (REL2-27).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#inicio-anexo("D", quebra: false)
#paisagem[
#attachment(caption: [Diagramas BPMN (reproduções ampliadas)], numbering: "A")[

As três figuras deste anexo são #strong[reproduções ampliadas das Figuras #ref(<fig-6-2>, supplement: none) a #ref(<fig-6-4>, supplement: none)] do #ref(<cap-6>), em página inteira, só para facilitar a leitura. O conteúdo é o mesmo, e não há numeração nova de figuras. A descrição de cada fluxo e a legenda dos elementos estão no #ref(<cap-6>) (#ref(<sec-6-6>, supplement: none) e #ref(<tab-6-12>)).

Os diagramas são ficheiros BPMN 2.0 (XML), gerados por `figuras/gerar_bpmn.py` e convertidos em imagem com o renderizador bpmn-js (`figuras/render_bpmn.js`). Na verificação de 31/10/2026, os três ficheiros passaram as regras recomendadas do bpmnlint sem nenhum problema.

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Reprodução], [Figura original], [Ficheiro BPMN], [Imagem], [SHA-256 do `.bpmn` no Git, com fins de linha LF (16 primeiros carateres)],),
    table.hline(),
    [D.1 --- Carga das fontes internas: talões, reposições e relatório], [#ref(<fig-6-2>)], [`figuras/fig6_2_bpmn_fonte_interna.bpmn`], [`figuras/fig6_2_bpmn_fonte_interna.png`], [`87879c1035676e11`],
    [D.2 --- Carga do Google Trends], [#ref(<fig-6-3>)], [`figuras/fig6_3_bpmn_google_trends.bpmn`], [`figuras/fig6_3_bpmn_google_trends.png`], [`57cebf43861980ca`],
    [D.3 --- Carga das dimensões], [#ref(<fig-6-4>)], [`figuras/fig6_4_bpmn_dimensoes.bpmn`], [`figuras/fig6_4_bpmn_dimensoes.png`], [`2ab25dccb2d4328b`],
  )]


#strong[Como conferir o SHA-256.] Os valores da tabela são os do conteúdo guardado no Git, onde os ficheiros `.bpmn` têm fins de linha LF. Num clone em Windows, o `.gitattributes` só tem `* text=auto` para estes ficheiros, e o Git escreve-os na cópia de trabalho com CRLF. O SHA-256 dessa cópia é outro (`8d2f8f4a74152b54`, `67725c6fc6f18224` e `dec851f22bd9a3c1`, pela ordem da tabela), sem que o diagrama tenha mudado. Para conferir em qualquer sistema, calcula-se o SHA-256 do conteúdo do Git, por exemplo com `git show HEAD:docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.bpmn | sha256sum` (achado REL2-27 da auditoria final).

#horizontalrule

#block(breakable: false)[
=== D.1 --- Carga das fontes internas (reprodução ampliada da #ref(<fig-6-2>))
<sec-d-1>
Ficheiro de imagem: `docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.png` · fonte BPMN: `docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.bpmn`

#align(center, image("../figuras/fig6_2_bpmn_fonte_interna.png", width: 100%))
]

#horizontalrule

#block(breakable: false)[
=== D.2 --- Carga do Google Trends (reprodução ampliada da #ref(<fig-6-3>))
<sec-d-2>
Ficheiro de imagem: `docs/relatorio/figuras/fig6_3_bpmn_google_trends.png` · fonte BPMN: `docs/relatorio/figuras/fig6_3_bpmn_google_trends.bpmn`

#align(center, image("../figuras/fig6_3_bpmn_google_trends.png", width: 100%))
]

#horizontalrule

#block(breakable: false)[
=== D.3 --- Carga das dimensões (reprodução ampliada da #ref(<fig-6-4>))
<sec-d-3>
Ficheiro de imagem: `docs/relatorio/figuras/fig6_4_bpmn_dimensoes.png` · fonte BPMN: `docs/relatorio/figuras/fig6_4_bpmn_dimensoes.bpmn`

#align(center, image("../figuras/fig6_4_bpmn_dimensoes.png", width: 100%))
]
] <anexo-d>
]
