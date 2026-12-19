// Convertido de docs/relatorio/anexos/00_indice_anexos.md (ADR-0022) e atualizado a 11/12/2026 (sistema entregue).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#heading(level: 1, numbering: none)[Anexos]
#heading(level: 2, numbering: none, outlined: false)[Anexos do relatório]
#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Anexo], [Conteúdo], [Citado em],),
    table.hline(),
    [A], [dicionário de dados, gerado dos catálogos das bases: origem e esquema `dw` (tabelas e vistas) ao nível da coluna; `raw`, `stg`, `ml` e `ctl` ao nível da tabela], [#ref(<cap-5>, supplement: [Cap.])],
    [B], [percurso de cada fonte pelas camadas, com contagens à referência 2020-02-24; mapeamento das reviews do MongoDB ao DW e regras de correspondência], [#ref(<cap-6>, supplement: [Cap.])],
    [C], [texto exato do catálogo Q01--Q13, onde cada regra está implementada e contagens por regra], [#ref(<cap-6>, supplement: [Cap.])],
    [D], [reproduções ampliadas das Figuras #ref(<fig-6-2>, supplement: none)--#ref(<fig-6-4>, supplement: none), com os ficheiros `.bpmn`, o SHA-256 e a validação], [#ref(<cap-6>, supplement: [Cap.])],
    [E], [testes de aceitação: grupos, marcadores e resultados], [#ref(<cap-8>, supplement: [Cap.])],
    [F], [evidências da auditoria interna e da validação de ponta a ponta (31/10/2026), da auditoria final e da reexecução final (10/12/2026)], [#ref(<cap-8>, supplement: [Cap.])],
    [G], [resultados completos da avaliação da deteção e da previsão por atributo], [#ref(<cap-7>, supplement: [Cap.])],
    [H], [guia de instalação e execução, com credenciais só como marcadores], [#ref(<cap-8>, supplement: [Cap.])],
    [I], [inventário dos ficheiros SQL e Python: caminho e função, sem código], [#ref(<cap-8>, supplement: [Cap.])],
    [J], [topo de cada dashboard do Metabase (textos «Para que serve» e «Como usar», avisos e indicadores), ampliado em página horizontal a partir das Figuras #ref(<fig-7-3>, supplement: none)--#ref(<fig-7-9>, supplement: none)], [#ref(<cap-7>, supplement: [Cap.])],
  )]

A #ref(<sec-1-6>) enumera os dez anexos.

#heading(level: 2, numbering: none, outlined: false)[Material que fica só no repositório]
#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Material], [Caminho],),
    table.hline(),
    [Dicionário completo de todas as colunas dos seis esquemas, gerado com o #ref(<anexo-a>)], [`anexos/repositorio/A_dicionario_completo.typ`],
    [Gerador do #ref(<anexo-a>) e do dicionário completo, e as descrições curadas que ele junta aos comentários SQL], [`anexos/gerar_anexo_a.py`\; `anexos/repositorio/A_descricoes.csv`],
    [Lista completa dos testes (também anexada a este PDF, em `E_lista_testes.csv`)], [`anexos/repositorio/E_lista_testes.typ`],
    [Resultados completos com precisão total (também anexados a este PDF)], [`anexos/repositorio/G_*.csv` (8 ficheiros)],
    [Código SQL e Python], [`database/`, `src/`, `tests/`],
    [Relatórios completos das auditorias e da validação de ponta a ponta, scripts, registos e comparações], [`docs/auditoria_fase8.md`, `docs/validacao_e2e.md`, `docs/auditoria/` (incluindo `2026-12-10-auditoria-final.md`)],
    [Ficheiros BPMN e scripts de geração das figuras], [`docs/relatorio/figuras/`],
    [Documentação por fase, decisões, pré-registo e diário], [`docs/`],
  )]

Os caminhos das quatro primeiras linhas são relativos a `docs/relatorio/`.

#heading(level: 2, numbering: none, outlined: false)[Privacidade e condições de utilização]
- Os anexos não contêm valores de identificadores de clientes nem de utilizadores da Amazon, palavras-passe, segredos ou extratos dos ficheiros originais. Os resultados exportados (G) são agregados por produto, atributo, corte ou origem, e as reviews chegam ao DW só agregadas por atributo e semana (#ref(<anexo-b>)).
- Os três clientes com volume anómalo são referidos só como «três clientes com volume anómalo, identificados por uma lista fechada no código (I37)». Os identificadores continuam no código (`src/etl/transforms/validacoes.py`) e em documentação técnica interna (por exemplo, `docs/decisoes.md`, `docs/fase1_origem.md` e `docs/fase3_factos.md`), porque fazem parte da regra implementada.
- #strong[Visibilidade do repositório.] O repositório é privado até ao fim do prazo de entrega. Por decisão do grupo, o trabalho passa a público depois do prazo, sem os dados: os CSV originais e o ficheiro `.env` não fazem parte do repositório. Uma revisão de 19/12/2026 (`docs/auditoria/2026-12-19-revisao-publicacao.md`) verificou todo o histórico: não há dados brutos, ficheiros `.env`, tokens nem chaves, e as únicas palavras-passe são as de exemplo do `.env.example`, para serviços que só aceitam ligações do próprio computador; os pseudónimos de clientes estão só no código, nos testes e na documentação interna (os três da regra I37 e um numa verificação de teste); os resultados derivados são agregados. A mesma revisão verificou as condições de utilização do Visuelle 2.0 (#ref(<cap-2>)). Antes da publicação, o grupo decide os pontos que a revisão deixou em aberto, entre eles a licença do repositório, os materiais da UC (o enunciado e o modelo do relatório) e o histórico de autoria dos commits; a forma da publicação (este repositório ou um novo, só com o estado final) depende dessas decisões.
