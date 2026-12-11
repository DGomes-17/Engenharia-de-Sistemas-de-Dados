// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/anexos/I_inventario_scripts.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#inicio-anexo("I")
#attachment(caption: [Inventário de scripts e consultas], numbering: "A")[

Inventário dos ficheiros de código do repositório: caminho, função e número de linhas, verificado a 31/10/2026 na versão final (SHA-256 igual no computador do grupo e no ambiente de desenvolvimento). A função vem do cabeçalho de cada ficheiro. #strong[O código não é reproduzido]: são cerca de 1 700 linhas de SQL e 4 700 de Python, que ficam no repositório.

=== I.1 SQL --- base de origem e #emph[data warehouse]
<sec-i-1>
#figure(kind: table, caption: legenda[Ficheiros SQL][\(aplicados por ordem numérica: `importar_origem.py` aplica os da origem; `criar_dw.py` aplica os do DW)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Ficheiro], [Linhas], [Função],),
    table.hline(),
    [`database/sources/origem_schema.sql`], [113], [esquema da base de origem (sistema operacional simulado): tabelas e chaves primárias],
    [`database/sources/origem_indices.sql`], [42], [chaves estrangeiras e índices da origem, aplicados depois da carga em massa],
    [`database/dw/01_esquemas.sql`], [22], [esquemas (camadas) do DW: `raw`, `stg`, `dw`, `ml`, `ctl`],
    [`database/dw/02_ctl.sql`], [97], [controlo de execuções, #emph[watermarks], quarentena e catálogo das regras de qualidade],
    [`database/dw/03_raw.sql`], [35], [aterragem (`raw`) das extrações para as dimensões],
    [`database/dw/04_stg.sql`], [21], [preparação transitória (`stg`) das dimensões],
    [`database/dw/05_dimensoes.sql`], [121], [as 5 dimensões e os membros especiais],
    [`database/dw/06_factos_internos.sql`], [308], [factos internos (talões, reposições, relatório de vendas), com `raw` e `stg`],
    [`database/dw/07_google_trends.sql`], [89], [fonte externa Google Trends (`raw`, `stg`, facto, registo do ficheiro externo)],
    [`database/dw/08_factos_analiticos.sql`], [92], [factos analíticos: `fact_tendencia_atributo`, `fact_previsao`],
    [`database/dw/09_ml.sql`], [91], [camada analítica `ml` (tabelas regeneráveis)],
    [`database/dw/10_vistas.sql`], [99], [vista de avaliação dos modelos e tabela de comparação com IC],
    [`database/dw/11_vistas_bi.sql`], [118], [vistas para os dashboards (acesso do Metabase)],
  )]

] <tab-i-1>
=== I.2 SQL --- consultas dos dashboards
<sec-i-2>
#figure(kind: table, caption: legenda[Consultas][\(43 consultas no total, que dão os 43 cartões do Metabase)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Ficheiro], [Linhas], [Dashboard],),
    table.hline(),
    [`database/queries/01_tendencias_atributo.sql`], [79], [1 --- tendências por categoria, cor e tecido (RSD1)],
    [`database/queries/02_deteccao_precoce.sql`], [124], [2 --- deteção precoce: produtos promissores (RSD2)],
    [`database/queries/03_previsoes_vs_observado.sql`], [66], [3 --- previsões versus valores observados (RSD3)],
    [`database/queries/04_avaliacao_modelos.sql`], [56], [4 --- avaliação e comparação dos modelos (RSD4)],
    [`database/queries/05_vendas_google_trends.sql`], [55], [5 --- vendas e interesse de pesquisa, comparação descritiva (RSD5)],
    [`database/queries/06_qualidade_dados.sql`], [53], [6 --- qualidade dos dados e quarentena (RSD6)],
  )]

] <tab-i-2>
=== I.3 Python
<sec-i-3>
#figure(kind: table, caption: legenda[Módulos Python][\(sem os ficheiros `__init__.py`)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Ficheiro], [Linhas], [Função],),
    table.hline(),
    [`src/config.py`], [141], [configuração central (`.env` e variáveis de ambiente)],
    [`src/main_etl.py`], [477], [orquestrador do ETL: etapas, modos, transações por fonte, retoma],
    [`src/main_analise.py`], [265], [orquestrador da análise: tendências, deteção, sensibilidade, previsão],
    [`src/bootstrap/importar_origem.py`], [307], [criação e povoamento da origem a partir dos 4 CSV internos],
    [`src/bootstrap/criar_dw.py`], [176], [criação ou atualização da estrutura do DW],
    [`src/bootstrap/configurar_metabase.py`], [97], [papel só de leitura e base de metadados do Metabase],
    [`src/etl/extratores/extract_origem.py`], [128], [extração da origem (só leitura)],
    [`src/etl/extratores/extract_gtrends.py`], [105], [extração do Google Trends, com cópia datada],
    [`src/etl/transforms/transform_dimensoes.py`], [123], [transformações das dimensões],
    [`src/etl/transforms/transform_compras.py`], [55], [transformação dos talões],
    [`src/etl/transforms/transform_relatorio.py`], [47], [transformação do relatório de vendas],
    [`src/etl/transforms/transform_reposicoes.py`], [52], [transformação das reposições],
    [`src/etl/transforms/transform_gtrends.py`], [72], [transformação do Google Trends],
    [`src/etl/transforms/validacoes.py`], [78], [regras de qualidade (catálogo `ctl.regra_qualidade`)],
    [`src/etl/loaders/loader.py`], [250], [carga no DW (`COPY`, inserção idempotente)],
    [`src/analise/extracao.py`], [54], [leitura dos dados de entrada das análises],
    [`src/analise/painel.py`], [169], [painel par × semana e agregados por atributo],
    [`src/analise/indicadores.py`], [137], [indicadores de tendência por atributo e semana],
    [`src/analise/variaveis.py`], [125], [variáveis de deteção precoce conhecidas em D+14],
    [`src/analise/deteccao_precoce.py`], [110], [modelos de deteção precoce, origem móvel e métricas],
    [`src/analise/previsao.py`], [167], [previsão da procura por atributo],
    [`src/analise/avaliacao.py`], [74], [avaliação emparelhada e intervalos de confiança],
    [`src/analise/catalogo_modelos.py`], [47], [catálogo dos modelos (fonte de `dim_modelo`)],
    [`src/metabase/dashboards.py`], [223], [especificação dos 6 dashboards],
    [`src/metabase/provisionar.py`], [315], [provisionamento do Metabase pela API REST],
    [`src/metabase/consultas.py`], [84], [leitura e execução das consultas fora do Metabase (testes)],
    [`src/utils/bd.py`], [34], [ligações às bases],
    [`src/utils/controlo.py`], [87], [controlo das execuções e #emph[watermarks]],
    [`src/utils/quarentena.py`], [73], [registo na quarentena],
    [`src/utils/integridade.py`], [78], [integridade dos CSV (manifesto SHA-256)],
    [`src/utils/verificar_fase4.py` … `verificar_fase7.py`], [178, 130, 116, 110], [verificações só de leitura das Fases 4 a 7],
  )]

] <tab-i-3>
=== I.4 Outros ficheiros do repositório
<sec-i-4>
#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Caminho], [Conteúdo],),
    table.hline(),
    [`docker/docker-compose.yml`], [serviços PostgreSQL (origem e DW) e Metabase v0.58.38],
    [`requirements.txt`, `pytest.ini`], [dependências Python e marcadores dos testes],
    [`tests/`], [12 ficheiros de testes de aceitação (#ref(<anexo-e>))],
    [`data/sources/manifesto_sha256.csv`], [manifesto SHA-256 dos 5 CSV originais],
    [`notebooks/analise_exploratoria/`], [scripts e resultados da análise exploratória],
    [`docs/relatorio/figuras/`], [figuras, ficheiros BPMN e scripts de geração],
    [`docs/auditoria/`], [scripts de auditoria e validação de ponta a ponta (#ref(<anexo-f>))],
  )]

] <anexo-i>
