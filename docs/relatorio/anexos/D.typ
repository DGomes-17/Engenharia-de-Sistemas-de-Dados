// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/anexos/D_diagramas_bpmn.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#inicio-anexo("D", quebra: false)
#paisagem[
#attachment(caption: [Diagramas BPMN (reproduções ampliadas)], numbering: "A")[

As três figuras deste anexo são #strong[reproduções ampliadas das Figuras #ref(<fig-6-2>, supplement: none) a #ref(<fig-6-4>, supplement: none)] do #ref(<cap-6>), em página inteira, só para facilitar a leitura. O conteúdo é o mesmo, e não há numeração nova de figuras. A descrição de cada fluxo e a legenda dos elementos estão no #ref(<cap-6>) (6.6 e #ref(<tab-6-12>)).

Os diagramas são ficheiros BPMN 2.0 (XML), gerados por `figuras/gerar_bpmn.py` e convertidos em imagem com o renderizador bpmn-js (`figuras/render_bpmn.js`). Na verificação de 31/10/2026, os três ficheiros passaram as regras recomendadas do bpmnlint sem nenhum problema.

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Reprodução], [Figura original], [Ficheiro BPMN], [Imagem], [SHA-256 do `.bpmn` (16 primeiros carateres)],),
    table.hline(),
    [D.1 --- Carga das fontes internas: talões, reposições e relatório], [#ref(<fig-6-2>)], [`figuras/fig6_2_bpmn_fonte_interna.bpmn`], [`figuras/fig6_2_bpmn_fonte_interna.png`], [`87879c1035676e11`],
    [D.2 --- Carga do Google Trends], [#ref(<fig-6-3>)], [`figuras/fig6_3_bpmn_google_trends.bpmn`], [`figuras/fig6_3_bpmn_google_trends.png`], [`57cebf43861980ca`],
    [D.3 --- Carga das dimensões], [#ref(<fig-6-4>)], [`figuras/fig6_4_bpmn_dimensoes.bpmn`], [`figuras/fig6_4_bpmn_dimensoes.png`], [`2ab25dccb2d4328b`],
  )]

#horizontalrule

=== D.1 --- Carga das fontes internas (reprodução ampliada da #ref(<fig-6-2>))
<sec-d-1>
Ficheiro de imagem: `docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.png` · fonte BPMN: `docs/relatorio/figuras/fig6_2_bpmn_fonte_interna.bpmn`

#align(center, image("../figuras/fig6_2_bpmn_fonte_interna.png", width: 100%))

#horizontalrule

=== D.2 --- Carga do Google Trends (reprodução ampliada da #ref(<fig-6-3>))
<sec-d-2>
Ficheiro de imagem: `docs/relatorio/figuras/fig6_3_bpmn_google_trends.png` · fonte BPMN: `docs/relatorio/figuras/fig6_3_bpmn_google_trends.bpmn`

#align(center, image("../figuras/fig6_3_bpmn_google_trends.png", width: 100%))

#horizontalrule

=== D.3 --- Carga das dimensões (reprodução ampliada da #ref(<fig-6-4>))
<sec-d-3>
Ficheiro de imagem: `docs/relatorio/figuras/fig6_4_bpmn_dimensoes.png` · fonte BPMN: `docs/relatorio/figuras/fig6_4_bpmn_dimensoes.bpmn`

#align(center, image("../figuras/fig6_4_bpmn_dimensoes.png", width: 100%))
#strong[Montagem.] As imagens são referidas por caminho relativo ao próprio anexo (`../figuras/…`), ou seja, ficheiros locais do repositório. Alguns visualizadores de Markdown mostram esse caminho como um endereço web, mas os ficheiros são locais. Na montagem final, as três imagens são incorporadas no documento, uma por página, em orientação horizontal se o modelo do docente o permitir. A legibilidade será verificada na versão consolidada.

] <anexo-d>
]
