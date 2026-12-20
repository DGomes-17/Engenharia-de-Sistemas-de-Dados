// Convertido de docs/relatorio/anexos/D_diagramas_bpmn.md (ADR-0022); nota dos fins de linha a 11/12/2026 (REL2-27); D.4 e D.5 a 18/12/2026 (E49).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#inicio-anexo("D", quebra: false)
#paisagem[
#attachment(caption: [Diagramas BPMN (reproduções ampliadas)], numbering: "A")[

As cinco figuras deste anexo são #strong[reproduções ampliadas das Figuras #ref(<fig-6-2>, supplement: none) a #ref(<fig-6-5>, supplement: none)] do #ref(<cap-6>) #strong[e da #ref(<fig-4-ciclo-semanal>)] do #ref(<cap-4>), em página inteira, só para facilitar a leitura. O conteúdo é o mesmo, e não há numeração nova de figuras. A descrição de cada fluxo e a legenda dos elementos estão no #ref(<cap-6>) (#ref(<sec-6-6>, supplement: none) e #ref(<tab-6-12>)); a do ciclo semanal, na #ref(<sec-4-integracao-si>).

Os diagramas são ficheiros BPMN 2.0 (XML), gerados por `figuras/gerar_bpmn.py` e convertidos em imagem com o renderizador bpmn-js (`figuras/render_bpmn.js`). Os cinco são XML bem formado, o bpmn-moddle (o modelo BPMN do bpmn.io) e o bpmn-js 18.33.1 leem-nos sem avisos, e têm 0 problemas nas regras recomendadas do bpmnlint 12.2.0 (fluxos sem pontas soltas e elementos com nome).

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Reprodução], [Figura original], [Ficheiro BPMN], [Imagem], [SHA-256 do `.bpmn` no Git, com fins de linha LF (16 primeiros carateres)],),
    table.hline(),
    [D.1 --- Carga das fontes internas: talões, reposições e relatório], [#ref(<fig-6-2>)], [`figuras/fig6_2_bpmn_fonte_interna.bpmn`], [`figuras/fig6_2_bpmn_fonte_interna.png`], [`87879c1035676e11`],
    [D.2 --- Carga do Google Trends], [#ref(<fig-6-3>)], [`figuras/fig6_3_bpmn_google_trends.bpmn`], [`figuras/fig6_3_bpmn_google_trends.png`], [`57cebf43861980ca`],
    [D.3 --- Carga das dimensões], [#ref(<fig-6-4>)], [`figuras/fig6_4_bpmn_dimensoes.bpmn`], [`figuras/fig6_4_bpmn_dimensoes.png`], [`2ab25dccb2d4328b`],
    [D.4 --- Integração das reviews: importação no MongoDB e etapa `reviews` do ETL], [#ref(<fig-6-5>)], [`figuras/fig6_5_bpmn_reviews.bpmn`], [`figuras/fig6_5_bpmn_reviews.png`], [`d75a736db0aa8c10`],
    [D.5 --- Ciclo semanal de decisão da ZAZA (proposto)], [#ref(<fig-4-ciclo-semanal>)], [`figuras/fig4_2_bpmn_ciclo_semanal.bpmn`], [`figuras/fig4_2_bpmn_ciclo_semanal.png`], [`000b2a775c6d42d4`],
  )]


#strong[Como conferir o SHA-256.] Os valores da tabela são os do conteúdo guardado no Git, com fins de linha LF. Num clone em Windows, o Git escreve estes ficheiros com CRLF (o `.gitattributes` só tem `* text=auto`), e o SHA-256 da cópia de trabalho muda sem que o diagrama mude. Para conferir em qualquer sistema, calcula-se o SHA-256 do conteúdo do Git, por exemplo com `git show HEAD:docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.bpmn | sha256sum`.

#horizontalrule

#block(breakable: false)[
=== D.1 --- Carga das fontes internas (reprodução ampliada da #ref(<fig-6-2>))
<sec-d-1>

#align(center, image("../figuras/fig6_2_bpmn_fonte_interna.png", width: 100%))
]

#horizontalrule

#block(breakable: false)[
=== D.2 --- Carga do Google Trends (reprodução ampliada da #ref(<fig-6-3>))
<sec-d-2>

#align(center, image("../figuras/fig6_3_bpmn_google_trends.png", width: 100%))
]

#horizontalrule

#block(breakable: false)[
=== D.3 --- Carga das dimensões (reprodução ampliada da #ref(<fig-6-4>))
<sec-d-3>

#align(center, image("../figuras/fig6_4_bpmn_dimensoes.png", width: 100%))
]

#horizontalrule

#block(breakable: false)[
=== D.4 --- Integração das reviews (reprodução ampliada da #ref(<fig-6-5>))
<sec-d-4>

#align(center, image("../figuras/fig6_5_bpmn_reviews.png", width: 100%))
]

#horizontalrule

#block(breakable: false)[
=== D.5 --- Ciclo semanal de decisão, proposto (reprodução ampliada da #ref(<fig-4-ciclo-semanal>))
<sec-d-5>

#align(center, image("../figuras/fig4_2_bpmn_ciclo_semanal.png", width: 100%))
]
] <anexo-d>
]
