// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/anexos/F_auditoria_validacao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#inicio-anexo("F")
#attachment(caption: [Evidências essenciais da auditoria interna e da validação de ponta a ponta], numbering: "A")[

Este anexo reúne só as evidências essenciais. Os relatórios completos, os scripts, os registos de execução e os ficheiros de comparação ficam no repositório (#ref(<tab-f-6>)).

=== F.1 Auditoria técnica interna (Fase 8, 31/10/2026)
<sec-f-1>
#strong[Âmbito da comparação com o DW do grupo.] O papel `metabase_leitura` #strong[não] tem acesso a `raw`, `stg`, `ml`, `ctl` nem a `fact_compra`, `fact_relatorio_vendas` e `fact_reposicao`. Por isso, a comparação com o DW do grupo cobriu só os 14 objetos autorizados. A quarentena e os #emph[watermarks] foram comparados através das vistas agregadas (`vw_qualidade_quarentena`, `vw_qualidade_watermark`); os talões e o relatório, através das vistas semanais por atributo. As tabelas `ml` não foram comparadas diretamente.

#strong[Natureza.] A auditoria é #strong[interna]: foi feita no âmbito do próprio projeto, com apoio de IA, e não por uma entidade externa. Os scripts `a1`--`a6` recalculam os resultados de forma independente da lógica de implementação das fases, a partir dos CSV ou dos factos de base. O script `a7` é uma verificação posterior, acrescentada na revisão do #ref(<cap-7>) (teste anti-fuga dentro do período-alvo). Todos os scripts são só de leitura.

#figure(kind: table, caption: legenda[Verificações e resultados][\(referência 2020-02-24)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Verificação], [Script], [Resultado],),
    table.hline(),
    [CSV → origem: SHA-256 dos 5 CSV, contagens, somas, talões por produto × loja × dia], [`a1_csv_origem.py`], [reconciliação completa; 0 diferenças],
    [Origem → DW: contagens, somas e diferenças explicadas pela quarentena], [`a2_origem_dw.py`], [talões 3 150 685 → 3 150 684 (1 duplicado, Q03); relatório, reposições, produtos, lojas e Google Trends iguais ou explicados (Q01--Q10)],
    [Talões linha a linha (produto, loja, cliente, data e hora, unidades, data)], [`a3_linha_a_linha.py`], [0 diferenças; 0 linhas só no DW],
    [Indicadores: pares ativos, intensidade, crescimento, #emph[z]-score, alertas, momentum], [`a4_indicadores.py`], [diferença 0 (13 685 linhas; momentum numa amostra de 1 250)],
    [Precisão de ordenação (0,530) vs precisão dos alertas (37,5%)], [`a5_top10_vs_alertas.py`], [métricas diferentes, sem erro (#ref(<cap-7>))],
    [Métricas: WAPE e Spearman por produto; MAE, ganho e contagens por atributo], [`a6_metricas.py`], [diferença 0 (produto); ≤ 4,4 × 10#super[−16] (126 comparações por atributo)],
    [Anti-fuga dentro do período-alvo (verificação posterior)], [`a7_variaveis_vs_alvo.py`], [1 479 072 linhas alteradas: o alvo muda em 5 463 produtos; nenhuma variável muda],
    [Dashboards vs DW], [testes da Fase 7], [iguais],
    [DW do grupo vs DW de desenvolvimento: impressões digitais (contagens e somas), lidas através do Metabase do grupo com o papel só de leitura], [consultas aos #strong[14 objetos autorizados] do esquema `dw`: `fact_tendencia_atributo`, `fact_previsao`, `fact_interesse_pesquisa` e as vistas de talões, relatório, quarentena e #emph[watermarks]], [iguais; só as somas do nível atributo de `fact_previsao` diferem em ≤ 0,35, por causa do ETS (Windows vs Linux)],
    [Segurança do Metabase], [API do Metabase do grupo], [papel de leitura com 14 objetos; problemas de configuração encontrados (#ref(<tab-f-2>))],
  )]

] <tab-f-1>
#figure(kind: table, caption: [Problemas encontrados e decisões])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([ID], [Gravidade], [Problema], [Decisão e estado],),
    table.hline(),
    [M1], [média], [Dashboard 2 sem distinção entre a precisão dos alertas e a precisão de ordenação], [corrigido (I73)],
    [M2], [média], [Partilha pública do Metabase ativa], [corrigido (I74)],
    [M3], [média], [Falta da ressalva de validade de 2019 no dashboard 2], [corrigido],
    [B1], [baixa], [Descrição imprecisa do momentum], [descrição corrigida, sem mudar cálculos (I72)],
    [B2], [baixa], [Grupo \"All Users\" com SQL nativo e descargas], [corrigido (I74)],
    [B3], [baixa], [Portas publicadas em `0.0.0.0`\; credenciais predefinidas], [portas só em `127.0.0.1` (I74); credenciais registadas como limitação],
    [B4], [baixa], [Gráficos de barras com \"Outros\"], [mantido (cosmético)],
    [B5, B6], [baixa], [README e proposta técnica desatualizados], [corrigidos],
    [B7], [baixa], [Coluna `por_resolver` não usada], [mantida],
    [I1, I2], [informativo], [ETS entre plataformas; só dados estruturados], [documentados],
    [#emph[Posterior]], [média], [Carga inicial interrompida não retomável (fora do âmbito da auditoria; encontrado na revisão do #ref(<cap-6>))], [corrigido (I75), com 3 testes novos],
  )]

] <tab-f-2>
As correções foram validadas no computador do grupo a 31/10/2026: 43 cartões com dados, `verificar_fase7` 12/12, 32 testes da Fase 7 e, depois de I75, a bateria rápida completa (201 aprovados).

=== F.2 Validação de ponta a ponta da cadeia de dados e análise (31/10/2026)
<sec-f-2>
#strong[Âmbito.]

- #strong[Validado:] a cadeia de dados e análise, reconstruída #strong[em Linux] (ambiente de desenvolvimento) a partir de bases temporárias vazias, com a versão final do código e os CSV originais, à referência 2020-02-24.
- #strong[Não validado nesta execução:] o Metabase, que #strong[não] foi recriado num ambiente isolado; o arranque por Docker Compose; a execução no computador do grupo (Windows).
- #strong[Sistema do grupo:] não foi usado nem alterado.

#figure(kind: table, caption: [Condições verificadas antes de escrever])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Condição], [Evidência],),
    table.hline(),
    [Nenhuma ligação às bases do grupo], [execução no ambiente de desenvolvimento],
    [Bases temporárias novas com nomes próprios], [`visuelle_origem_e2e_20261031` e `visuelle_dw_e2e_20261031`\; confirmado que não existiam antes],
    [Redirecionamento de todos os componentes], [os pontos de entrada usam `carregar_config()`, e as variáveis de ambiente sobrepõem-se ao `.env`. Um guarda confirmou o servidor, a porta e `current_database()` antes de cada comando],
    [Código final], [SHA-256 dos 65 ficheiros de código, SQL e configuração igual ao do computador do grupo],
    [CSV originais], [iguais ao manifesto SHA-256],
    [Bases de referência do ambiente inalteradas], [impressão digital por tabela igual antes e depois (`visuelle_origem`, `visuelle_dw`, `metabase_app`)],
  )]

] <tab-f-3>
#figure(kind: table, caption: legenda[Execução][\(sequência do README)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Passo], [Duração], [Resultado],),
    table.hline(),
    [Importação da origem], [48 s], [9 tabelas; 3 184 162 talões],
    [Criação do DW, dimensões, atualização], [cerca de 4 s], [11 ficheiros SQL; 5 577 produtos, 129 lojas, 96 atributos],
    [Factos internos (carga inicial)], [1 min 52 s], [3 150 684 talões; 939 678 reposições; 1 280 416 semanas do relatório],
    [Google Trends (carga inicial)], [2 s], [21 120 valores],
    [Análise (todas as etapas)], [4 min 28 s], [13 685 linhas de tendência; 9 435 previsões por produto; 47 446 por atributo; 126 comparações],
    [Verificações só de leitura], [---], [`verificar_fase4` 30/30; `verificar_fase5` 18/18; `verificar_fase6` 13/13],
  )]

] <tab-f-4>
#figure(kind: table, caption: [Comparação, só de leitura, com o DW de referência do ambiente de desenvolvimento])[

A comparação foi feita com o DW de referência desse ambiente, #strong[não] com o DW do computador do grupo. A equivalência entre os dois vem da auditoria (F.1).

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Objeto], [Resultado],),
    table.hline(),
    [Origem (9 tabelas)], [iguais em contagens e conteúdo],
    [DW: 5 dimensões, 6 factos, 5 tabelas `ml`, 6 tabelas `raw` de incrementos, 3 de controlo (#emph[watermarks], regras, ficheiro externo)], [25 de 39 tabelas iguais em contagens e conteúdo, incluindo chaves; o ETS é igual, porque as duas bases foram calculadas em Linux],
    [Quarentena], [mesmo conteúdo; só o identificador interno difere],
    [14 tabelas com diferenças], [todas técnicas ou de histórico: registo de execuções, deteções e erros de desenvolvimento; modo de aplicação dos ficheiros SQL; cópias da Fase 2 anteriores a I31; tabelas `stg` transitórias],
  )]

] <tab-f-5>
#strong[Conclusão:] a cadeia de dados e análise foi reproduzida de raiz, com resultados de negócio iguais. O Metabase não foi recriado nesta validação, mas foi-o depois, na auditoria de 07--08/11/2026: num clone limpo em Windows, numa stack Docker Compose isolada (#ref(<cap-8>)). O requisito RM1 passou a implementado.

=== F.3 Material no repositório
<sec-f-3>
#figure(kind: table, caption: [Evidências completas])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Caminho], [Conteúdo],),
    table.hline(),
    [`docs/auditoria_fase8.md`], [relatório completo da auditoria],
    [`docs/auditoria/a1_csv_origem.py` … `a7_variaveis_vs_alvo.py`], [scripts de evidência, só de leitura],
    [`docs/validacao_e2e.md`], [relatório completo da validação de ponta a ponta],
    [`docs/auditoria/e2e/`], [guarda, impressão digital, comparação, registos de execução e resultados em JSON],
  )]

] <tab-f-6>
] <anexo-f>
