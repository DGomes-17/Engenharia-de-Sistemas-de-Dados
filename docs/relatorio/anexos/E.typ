// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/anexos/E_testes_aceitacao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#inicio-anexo("E")
#attachment(caption: [Testes de aceitação: resumo e resultados], numbering: "A")[

Este anexo resume os testes de aceitação e os seus resultados, por fase e por ambiente. A estratégia de testes está no #ref(<cap-8>) (8.3 e 8.4). A #strong[lista completa] dos 208 testes, com o que cada um verifica, fica no repositório:

- `tests/`, o código dos testes;
- `docs/relatorio/anexos/repositorio/E_lista_testes.md`, exportada da folha \"Testes\" de `acompanhamento_projeto.xlsx`.

#strong[Ambientes:]

- computador do grupo: Windows, Docker Desktop, Python 3.14;
- ambiente de desenvolvimento: Linux, PostgreSQL 16, Python 3.14, sem Docker.

=== E.1 Grupos de testes e marcadores
<sec-e-1>
#figure(kind: table, caption: [Grupos de testes (208 testes recolhidos pelo pytest)])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Grupo], [Seleção], [Nº], [O que faz],),
    table.hline(),
    [Rápidos], [`-m "not lento and not completo"`], [201], [estrutura, reconciliação, qualidade, comportamento do ETL, anti-fuga, resultados e dashboards; incluem os testes que precisam do Docker e do Metabase],
    [`completo`], [`-m completo`], [5], [carregam todo o histórico em bases temporárias: equivalência entre carga incremental e carga única e reconciliação total (4), e anomalia de março de 2020 (1)],
    [`lento`], [`-m lento`], [2], [apagam e recriam a base de origem do ambiente em que correm (destrutivos)],
  )]

] <tab-e-1>
Marcadores auxiliares (`pytest.ini`):

- `integracao`: precisa das bases;
- `docker`: precisa dos contentores;
- `metabase`: precisa do serviço; o teste é ignorado se não estiver acessível.

=== E.2 Testes por fase
<sec-e-2>
#figure(kind: table, caption: [Testes por fase e critério principal de aceitação])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Fase], [Ficheiro(s)], [Testes], [Critério principal (#ref(<cap-3>), #ref(<tab-3-2>))],),
    table.hline(),
    [0 --- Estrutura e ambiente], [`test_fase0_config`, `_bases`, `_docker`, `_integridade`], [24], [configuração válida e inválida; ligação às duas bases; serviços saudáveis; CSV iguais ao manifesto],
    [1 --- Base de origem], [`test_fase1_origem`, `test_fase1_reimportacao`], [41 (2 `lento`)], [contagens e somas iguais aos CSV; problemas de qualidade preservados],
    [2 --- DW: esquemas, controlo e dimensões], [`test_fase2_dw`], [34], [96 atributos com correspondência no Google Trends; chaves únicas; membros especiais; sem fuga de informação nas dimensões],
    [3 --- ETL dos factos internos], [`test_fase3_factos`], [24: 20 rápidos (17 na aprovação da Fase 3 + 3 de retoma acrescentados com I75) e 4 `completo`], [incremental = carga única; idempotência; nada posterior à referência; reconciliação; falha e retoma],
    [4 --- Google Trends], [`test_fase4_google_trends`], [23], [220 × 96 valores; nulos (−1) distintos dos zeros; só semanas terminadas; ficheiro alterado recusado],
    [5 --- Indicadores e deteção precoce], [`test_fase5_analise`], [18 (1 `completo`)], [anti-fuga com dados reais; revalidação M2 \> M0; anomalia em março de 2020],
    [6 --- Previsão por atributo], [`test_fase6_previsao`], [12], [MAE do sazonal ingénuo reproduzido; anti-fuga; métricas por nível],
    [7 --- Metabase], [`test_fase7_metabase`], [32], [permissões mínimas; 43 cartões com dados; avisos obrigatórios; acessos indevidos recusados],
  )]

] <tab-e-2>
As Fases 4 a 7 têm também verificações só de leitura sobre o DW principal: `verificar_fase4` a `verificar_fase7`.

=== E.3 Resultados por fase e por ambiente
<sec-e-3>
#figure(kind: table, caption: [Resultados registados por fase])[

Os números do computador do grupo são cumulativos: cada bateria inclui as fases anteriores. Cada linha reflete o estado do repositório #strong[no momento da aprovação dessa fase]. Os 3 testes de retoma da Fase 3 (I75) só foram acrescentados a 31/10/2026, depois da Fase 7; por isso, as contagens intermédias não os incluem, e a bateria rápida passou de 198 para 201 testes.

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Fase], [Computador do grupo], [Ambiente de desenvolvimento],),
    table.hline(),
    [0], [24/24], [aprovados, exceto o teste dos contentores Docker, que não existem nesse ambiente],
    [1], [63 aprovados (Fases 0 e 1), `lento` excluídos], [41/41 da Fase 1, incluindo os 2 `lento`],
    [2], [97 aprovados], [34/34 da Fase 2],
    [3], [114 aprovados], [17 rápidos da Fase 3 + 4 `completo` aprovados],
    [4], [137 aprovados; `verificar_fase4` 30/30], [23 da Fase 4 aprovados],
    [5], [154 aprovados; `verificar_fase5` 18/18], [17 rápidos + 1 `completo` aprovados],
    [6], [166 aprovados; `verificar_fase6` 13/13], [12 da Fase 6 aprovados],
    [7], [32 testes da Fase 7 aprovados; `verificar_fase7` 12/12; 43 cartões com dados], [testes sem o serviço Metabase aprovados],
    [Final (31/10/2026, depois da correção I75)], [#strong[201 aprovados, 0 ignorados, 0 falhados], 7 não selecionados; 20 min 38 s], [bateria rápida: #strong[198 aprovados, 2 ignorados, 1 falhado] (= 201); `completo` #strong[5/5] (9 min 27 s). Ver a nota abaixo],
  )]

] <tab-e-3>
#strong[Nota sobre a bateria rápida no ambiente de desenvolvimento (31/10/2026).] O registo de progresso guarda o resumo \"198 passed, 2 skipped\" e indica que a única falha é o teste dos contentores Docker, que não existem nesse ambiente: 198 + 2 + 1 = 201. A saída original do pytest com os nomes dos testes ignorados não foi guardada. A folha \"Testes\" identifica como não executáveis nesse ambiente exatamente três testes:

- `test_fase0_docker::test_servicos_estao_healthy`, a falha (sem contentores);
- `test_fase7_metabase::test_metabase_ligado_ao_dw_so_de_leitura` e `test_fase7_metabase::test_seis_dashboards_criados_e_todos_os_cartoes_com_dados`, que precisam do serviço Metabase.

Estes dois testes do Metabase dependem de um #emph[fixture] que ignora o teste quando o serviço não está acessível. A atribuição dos 2 ignorados a estes testes é, por isso, uma inferência a partir da folha e do código, não um registo nominal da execução. Os três foram aprovados no computador do grupo.

#figure(kind: table, caption: [Estado de cada grupo de testes por ambiente])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Grupo], [Computador do grupo], [Ambiente de desenvolvimento],),
    table.hline(),
    [Rápidos (201)], [#strong[201 aprovados]], [198 aprovados, 2 ignorados (Metabase), 1 falhado (contentores Docker)],
    [`completo` (5)], [#strong[não executados]], [aprovados],
    [`lento` (2)], [#strong[não executados], por opção (são destrutivos)], [aprovados],
  )]

] <tab-e-4>
Os testes `completo` e `lento` #strong[não foram executados no computador do grupo]. A sua validação vem só do ambiente de desenvolvimento, que usa o mesmo código e os mesmos CSV, verificados por SHA-256.

=== E.4 Verificações adicionais
<sec-e-4>
#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Verificação], [Ambiente], [Resultado], [Anexo],),
    table.hline(),
    [Auditoria técnica interna (scripts `a1`--`a6`\; `a7` acrescentado na revisão do #ref(<cap-7>))], [desenvolvimento, com comparação com o DW do grupo através do Metabase (só os 14 objetos autorizados)], [sem erros de dados nem de cálculo], [F],
    [Validação de ponta a ponta da cadeia de dados e análise], [desenvolvimento (Linux), bases temporárias], [igual ao DW de referência nos dados de negócio; `verificar_fase4/5/6` 30/30, 18/18, 13/13], [F],
  )]

] <anexo-e>
