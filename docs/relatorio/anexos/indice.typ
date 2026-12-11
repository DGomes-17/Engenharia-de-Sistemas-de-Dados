// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/anexos/00_indice_anexos.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#heading(level: 1, numbering: none)[Anexos]
#heading(level: 2, numbering: none)[Anexos do relatório]
#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Anexo], [Ficheiro], [Conteúdo], [Dimensão], [Citado em],),
    table.hline(),
    [A], [`A_dicionario_dados.md`], [dicionário de dados: origem (9 tabelas) e esquema `dw` (11 tabelas e 7 vistas) ao nível da coluna, 228 colunas descritas; `raw`, `stg`, `ml` e `ctl` (28 tabelas) ao nível da tabela], [cerca de 290 linhas de tabela], [#ref(<cap-5>, supplement: [Cap.])],
    [B], [`B_mapeamentos_fonte_destino.md`], [matriz do percurso de cada fonte pelas camadas, com contagens à referência 2020-02-24], [1 tabela (5 fontes)], [#ref(<cap-6>, supplement: [Cap.]) (6.3)],
    [C], [`C_regras_qualidade.md`], [texto exato do catálogo Q01--Q10 e contagens por regra à referência 2020-02-24], [2 tabelas], [#ref(<cap-6>, supplement: [Cap.]) (6.4)],
    [D], [`D_diagramas_bpmn.md`], [reproduções ampliadas das Figuras #ref(<fig-6-2>, supplement: none)--#ref(<fig-6-4>, supplement: none), com os ficheiros `.bpmn` e a validação], [3 páginas], [#ref(<cap-6>, supplement: [Cap.]) (6.6)],
    [E], [`E_testes_aceitacao.md`], [grupos e marcadores, testes por fase, resultados por fase e por ambiente], [4 tabelas], [#ref(<cap-8>, supplement: [Cap.]) (8.4)],
    [F], [`F_auditoria_validacao.md`], [evidências essenciais da auditoria interna (comparação com o DW do grupo limitada aos 14 objetos autorizados) e da validação de ponta a ponta (em Linux, sem Metabase isolado)], [6 tabelas], [#ref(<cap-8>, supplement: [Cap.]) (8.5)],
    [G], [`G_resultados_completos.md`], [as 40 linhas de `ml.avaliacao_deteccao` e as 126 de `ml.comparacao_atributo`, em 8 tabelas], [166 linhas de resultados], [#ref(<cap-7>, supplement: [Cap.]) (7.5)],
    [H], [`H_guia_instalacao.md`], [guia de instalação e execução, baseado no README, com 3 correções assinaladas (arranque do Metabase depois de `configurar_metabase`\; ativação em PowerShell; separação dos testes destrutivos); credenciais só como marcadores], [4 tabelas + sequência de comandos], [#ref(<cap-8>, supplement: [Cap.]) (8.6)],
    [I], [`I_inventario_scripts.md`], [inventário dos ficheiros SQL e Python: caminho, função e número de linhas, sem código], [3 tabelas], [#ref(<cap-8>, supplement: [Cap.]) (8.1)],
  )]

O #ref(<cap-1>) (§1.6) enumera os nove anexos.

#heading(level: 2, numbering: none)[Material que fica só no repositório]
#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Material], [Caminho],),
    table.hline(),
    [Dicionário completo de todas as colunas (441; 178 de `raw`, `stg`, `ml` e `ctl` sem descrição documentada)], [`anexos/repositorio/A_dicionario_completo.md`],
    [Lista completa dos testes (194 funções; 208 testes recolhidos)], [`anexos/repositorio/E_lista_testes.md`\; `docs/acompanhamento_projeto.xlsx` (folha \"Testes\")],
    [Resultados completos com precisão total], [`anexos/repositorio/G_avaliacao_deteccao.csv`, `anexos/repositorio/G_comparacao_atributo.csv`],
    [Código SQL e Python], [`database/`, `src/`, `tests/`],
    [Relatórios completos da auditoria e da validação de ponta a ponta, scripts, registos e comparações], [`docs/auditoria_fase8.md`, `docs/validacao_e2e.md`, `docs/auditoria/`],
    [Ficheiros BPMN e scripts de geração das figuras], [`docs/relatorio/figuras/`],
    [Documentação por fase, decisões e registo de progresso], [`docs/`],
  )]

#heading(level: 2, numbering: none)[Privacidade e condições de utilização]
- Os anexos não contêm valores de identificadores de clientes, palavras-passe, segredos nem extratos dos CSV originais. Os resultados exportados (G) são agregados por produto, atributo, corte ou origem.
- Os três clientes com volume anómalo são referidos só como \"três clientes com volume anómalo, identificados por uma lista fechada no código (I37)\". Os identificadores continuam no código (`src/etl/transforms/validacoes.py`) e em documentação técnica interna (`docs/decisoes.md`, `docs/fase1_origem.md`, `docs/fase3_factos.md`, `docs/contexto_novo_chat.md`), porque fazem parte da regra implementada.
- #strong[O repositório deve manter-se com acesso controlado.] Não deve ser publicado abertamente sem uma revisão de privacidade (identificadores pseudonimizados no código e na documentação interna) e sem confirmar as condições de utilização do Visuelle 2.0 (#ref(<cap-2>)). Os CSV originais e o ficheiro `.env` não fazem parte do repositório.
