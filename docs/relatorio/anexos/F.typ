// Convertido de docs/relatorio/anexos/F_auditoria_validacao.md (ADR-0022); F.4 e F.5 acrescentados a 11/12/2026
// (auditoria final e reexecução de 2026-12-10); F.6 acrescentado a 15/12/2026 (verificação P-21, a8); F.7 acrescentado
// a 15/12/2026 (reprodução de raiz P-22, E23).
// A partir da conversão, a fonte é este ficheiro.
#import "../zaza.typ": *

#inicio-anexo("F")
#attachment(caption: [Evidências essenciais das auditorias e das validações], numbering: "A")[

Este anexo reúne só as evidências essenciais de seis verificações, por ordem de data:

- F.1 a F.3: a auditoria interna da Fase 8 e a validação de ponta a ponta, ambas de 31/10/2026, e o material de ambas no repositório (#ref(<tab-f-6>)). Verificaram o sistema dessa data, ainda sem as reviews em MongoDB (Fase 9) nem os micro-lotes (Fase 10).
- F.4: a auditoria final de 10/12/2026, a todo o repositório, e o modo como os 184 achados foram tratados.
- F.5: a validação da reexecução final de 10/12/2026, que produziu os números deste relatório e verifica o sistema entregue.
- F.6: a verificação de dois números finais por outro caminho de código (P-21, 14/12/2026), com a regra de leitura registada antes de escrever o script.
- F.7: a reprodução de raiz do sistema final num clone limpo, em bases temporárias nos mesmos servidores (P-22, 15/12/2026), com o critério de equivalência registado antes de clonar.

Os relatórios completos, os scripts, os registos de execução e os ficheiros de comparação ficam no repositório.

=== F.1 Auditoria técnica interna (Fase 8, 31/10/2026)
<sec-f-1>
#strong[Âmbito da comparação com o DW do grupo.] O papel `metabase_leitura` #strong[não] tem acesso a `raw`, `stg`, `ml`, `ctl` nem a `fact_compra`, `fact_relatorio_vendas` e `fact_reposicao`. Por isso, a comparação com o DW do grupo cobriu só os 14 objetos autorizados. A quarentena e os #emph[watermarks] foram comparados através das vistas agregadas (`vw_qualidade_quarentena`, `vw_qualidade_watermark`); os talões e o relatório, através das vistas semanais por atributo. As tabelas `ml` não foram comparadas diretamente.

#strong[Natureza.] A auditoria é #strong[interna]: foi feita no âmbito do próprio projeto, com apoio de IA, e não por uma entidade externa. Os scripts `a1`--`a6` recalculam os resultados por um caminho de código separado da lógica de implementação das fases, a partir dos CSV ou dos factos de base. O script `a7` é uma verificação posterior, acrescentada na revisão do #ref(<cap-7>) (teste anti-fuga dentro do período-alvo), e é diferente: testa por perturbação o próprio código das variáveis D+14. Todos os scripts são só de leitura.

#figure(kind: table, caption: legenda[Verificações e resultados][\(referência 2020-02-24)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Verificação], [Script], [Resultado],),
    table.hline(),
    [CSV → origem: SHA-256 dos 5 CSV, contagens, somas, talões por produto × loja × dia], [`a1_csv_origem.py`], [reconciliação completa; 0 diferenças],
    [Origem → DW: contagens, somas e diferenças explicadas pela quarentena], [`a2_origem_dw.py`], [talões 3~150~685 → 3~150~684 (1 duplicado, Q03); relatório, reposições, produtos, lojas e Google Trends iguais ou explicados (Q01--Q10)],
    [Talões linha a linha (produto, loja, cliente, data e hora, unidades, data)], [`a3_linha_a_linha.py`], [0 diferenças; 0 linhas só no DW],
    [Indicadores: pares ativos, intensidade, crescimento, #emph[z]-score, alertas, momentum], [`a4_indicadores.py`], [diferença 0 (13~685 linhas; momentum numa amostra de 1~250)],
    [Precisão de ordenação (0,530) vs precisão dos alertas (37,5%)], [`a5_top10_vs_alertas.py`], [métricas diferentes, sem erro (#ref(<cap-7>))],
    [Métricas: WAPE e Spearman por produto; MAE, ganho e contagens por atributo], [`a6_metricas.py`], [diferença 0 (produto); ≤ 4,4 × 10#super[−16] (126 comparações por atributo)],
    [Anti-fuga dentro do período-alvo (verificação posterior)], [`a7_variaveis_vs_alvo.py`], [1~479~072 linhas alteradas: o alvo muda em 5~463 produtos; nenhuma variável muda],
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
    [B2], [baixa], [Grupo «All Users» com SQL nativo e descargas], [corrigido (I74)],
    [B3], [baixa], [Portas publicadas em `0.0.0.0`\; credenciais predefinidas], [portas só em `127.0.0.1` (I74); credenciais registadas como limitação],
    [B4], [baixa], [Gráficos de barras com «Outros»], [mantido a 31/10 (cosmético); contornado a 11/12/2026 (listas longas em barras verticais, com teste)],
    [B5, B6], [baixa], [README e proposta técnica desatualizados], [corrigidos],
    [B7], [baixa], [Coluna `por_resolver` não usada], [mantida],
    [I1, I2], [informativo], [ETS entre plataformas; só dados estruturados], [documentados],
    [#emph[Posterior]], [média], [Carga inicial interrompida não retomável (fora do âmbito da auditoria; encontrado na revisão do #ref(<cap-6>))], [corrigido (I75), com 3 testes novos],
  )]

] <tab-f-2>
As correções foram validadas no computador do grupo a 31/10/2026 (#ref(<tab-e-3>), linhas da Fase 7 e de 31/10/2026).

=== F.2 Validação de ponta a ponta da cadeia de dados e análise (31/10/2026)
<sec-f-2>
#strong[Âmbito.] Foi validada a cadeia de dados e análise, reconstruída #strong[em Linux] (ambiente de desenvolvimento) a partir de bases temporárias vazias, com a versão final do código e os CSV originais, à referência 2020-02-24. Não foram validados nesta execução: o Metabase, que #strong[não] foi recriado num ambiente isolado; o arranque por Docker Compose; e a execução no computador do grupo (Windows). O sistema do grupo não foi usado nem alterado.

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
    [Importação da origem], [48 s], [9 tabelas; 3~184~162 talões],
    [Criação do DW, dimensões, atualização], [cerca de 4 s], [11 ficheiros SQL; 5~577 produtos, 129 lojas, 96 atributos],
    [Factos internos (carga inicial)], [1 min 52 s], [3~150~684 talões; 939~678 reposições; 1~280~416 semanas do relatório],
    [Google Trends (carga inicial)], [2 s], [21~120 valores],
    [Análise (todas as etapas)], [4 min 28 s], [13~685 linhas de tendência; 9~435 previsões por produto; 47~446 por atributo; 126 comparações],
    [Verificações só de leitura], [---], [`verificar_fase4` 30/30; `verificar_fase5` 18/18; `verificar_fase6` 13/13],
  )]

] <tab-f-4>
#figure(kind: table, caption: [Comparação, só de leitura, com o DW de referência do ambiente de desenvolvimento])[

#nota[A comparação foi feita com o DW de referência desse ambiente, #strong[não] com o DW do computador do grupo. A equivalência entre os dois vem da auditoria (F.1).]

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Objeto], [Resultado],),
    table.hline(),
    [Origem (9 tabelas)], [iguais em contagens e conteúdo],
    [DW: 5 dimensões, 6 factos, 5 tabelas `ml`, 6 tabelas `raw` de incrementos, 3 de controlo (#emph[watermarks], regras, ficheiro externo)], [25 de 39 tabelas iguais em contagens e conteúdo, incluindo chaves; o ETS é igual, porque as duas bases foram calculadas em Linux (a diferença entre Windows e Linux não foi medida de novo)],
    [Quarentena], [mesmo conteúdo; só o identificador interno difere],
    [14 tabelas com diferenças], [todas técnicas ou de histórico: registo de execuções e de deteções da quarentena (o DW de referência foi construído fase a fase, com reexecuções); 4 erros de desenvolvimento já corrigidos; modo de aplicação dos ficheiros SQL (`criar` ou `--atualizar`); cópias da Fase 2 anteriores a I31; tabelas `stg` transitórias],
  )]

] <tab-f-5>
#strong[Conclusão:] a cadeia de dados e análise foi reproduzida de raiz, com resultados de negócio iguais. O Metabase foi recriado depois, na auditoria de 07--08/11/2026, num clone limpo em Windows, numa stack Docker Compose isolada, e o requisito RM1 passou a implementado (#ref(<sec-8-6>)).

=== F.3 Material no repositório (F.1 e F.2)
<sec-f-3>
#figure(kind: table, caption: [Evidências completas das verificações de 31/10/2026])[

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

=== F.4 Auditoria final (10/12/2026)
<sec-f-4>
#strong[Âmbito.] Todo o repositório no commit `6ca6eef` (o `main` com os PR #1 a #10): código, SQL, testes, CI, documentação, ADR, materiais da defesa e relatório. Os dados brutos não foram alterados.

#strong[Método.] A auditoria correu só de leitura, com assistência de IA (#ref(<cap-3>)), e nenhum ficheiro do repositório mudou durante ela. Nove revisores viram uma dimensão cada. Um verificador cético por dimensão reabriu cada evidência, tentou refutar o achado e reviu a severidade e a correção proposta. O verificador existe porque um revisor sozinho tende a exagerar: só fica o achado que resiste a uma segunda leitura da evidência. O Docker estava em pausa, por isso os testes de integração não correram. Os 107 testes unitários passaram, e o `ruff check src tests` não deu erros. No relatório da auditoria, os nomes de pessoas foram substituídos pelo papel.

#figure(kind: table, caption: legenda[Achados por dimensão e severidade][\(depois da verificação)])[

#align(center)[#table(
    columns: 7,
    align: (left,right,right,right,right,right,right,),
    table.header([Dimensão], [Achados], [Crítico], [Alto], [Médio], [Baixo], [Cosmético],),
    table.hline(),
    [ETL, origem, DW e infraestrutura], [14], [0], [1], [3], [5], [5],
    [Análise, previsão, deteção precoce e micro-lotes], [14], [0], [0], [1], [10], [3],
    [Metabase, reviews e MongoDB], [19], [0], [3], [6], [7], [3],
    [Testes, CI, ferramentas, segurança e higiene], [21], [0], [0], [5], [11], [5],
    [Relatório, capítulos 1 a 5 e enunciado], [23], [0], [7], [7], [7], [2],
    [Relatório, capítulos 6 a 10, anexos e montagem], [29], [0], [4], [16], [4], [5],
    [Documentação fora do relatório], [18], [0], [2], [7], [7], [2],
    [Língua, estilo e referências], [22], [0], [2], [7], [8], [5],
    [Requisitos, rastreabilidade e auditoria inicial], [24], [0], [6], [15], [2], [1],
    [#strong[Total]], [#strong[184]], [#strong[0]], [#strong[25]], [#strong[67]], [#strong[61]], [#strong[31]],
  )]

] <tab-f-7>
O verificador confirmou os 184 achados, 19 deles só em parte, e não refutou nenhum. Os achados agrupam-se em quatro temas:

+ #strong[O relatório descrevia o sistema de 31/10/2026:] faltavam as reviews em MongoDB, os micro-lotes e várias decisões posteriores, e as contagens e sete dos nove anexos estavam desatualizados.
+ #strong[Os materiais da defesa estavam desatualizados.]
+ #strong[Bugs pequenos no código,] por exemplo execuções interrompidas que ficavam «em curso» e um script SQL alterado depois de aplicado que não era detetado.
+ #strong[Rigor metodológico:] a escala do Google Trends usava o máximo de toda a janela, incluindo semanas futuras face à origem; a codificação dos atributos e o limiar dos alertas saíam da própria amostra de treino (H-02); faltavam uma referência simples e um período independente; o filtro das reviews tinha falsos negativos.

#figure(kind: table, caption: legenda[Tratamento dos achados][\(um bloco por ramo e por PR)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Bloco], [O que fez], [Achados e propostas],),
    table.hline(),
    [0 --- registo e pré-registo], [relatório da auditoria, com evidência e correção de cada achado; regras de leitura das correções metodológicas escritas em `docs/ideias.md` antes de qualquer reexecução], [P-04 a P-07],
    [1 --- código], [correção dos bugs, com testes escritos primeiro; escala do Google Trends reconstituída em cada origem (ADR-0021); codificação e limiar fora da dobra (H-02); experiência de robustez com 4 cortes de 2018; modelo operacional guardado (RM9); falsos negativos das reviews], [ETL-03 a ETL-05, ETL-07, ETL-09, ETL-12, ML-01, ML-07, ML-09, MB-05, MB-11, MB-15, MB-16, TST-01 a TST-03, TST-08, TST-09, TST-11, TST-12, TST-15, LING-04],
    [2 --- reexecução], [instantâneo do DW, script 16, execução «só GT», recarga das reviews, execução final, robustez, Metabase e base de demonstração (F.5)], [números novos para todos os documentos],
    [3 --- documentação e defesa], [README, glossário, 12 ADR com uma emenda datada, documentos das fases, rastreabilidade e materiais da defesa], [DOC e parte de RAST],
    [4 --- relatório], [este relatório em Typst (ADR-0022), com os números da execução final], [REL1, REL2, RAST, LING, ETL-01, ETL-02, MB-02],
    [5 e 6], [lâminas da apresentação e higiene do repositório], [fora do relatório],
  )]

] <tab-f-8>
A ordem dos blocos tem uma razão. O código foi corrigido antes da reexecução, para todos os números do relatório saírem de uma única execução final. As regras de leitura foram escritas antes de correr, para o resultado não poder escolher a regra. Por isso, os resultados negativos ficam publicados como saíram (F.5).

Evidência completa: `docs/auditoria/2026-12-10-auditoria-final.md` (os 184 achados, com evidência, correção e verificação; o que ficou por verificar; as melhorias aceites), `docs/ideias.md` (pré-registo e resultados) e as entradas de 2026-12-10 em `docs/diario.md`.

=== F.5 Validação da reexecução final (10/12/2026)
<sec-f-5>
#strong[Âmbito.] O DW do grupo (`visuelle_dw`, Windows com Docker Desktop), com a data de referência 2020-02-24 e o código com as correções do bloco 1. Antes de qualquer mudança, ficou um instantâneo do DW no mesmo servidor, `visuelle_dw_antes` (2~311 MB), como ponto de regresso e base da comparação «antes e depois».

#figure(kind: table, caption: [Passos da reexecução, por ordem])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Passo], [Resultado],),
    table.hline(),
    [`criar_dw --atualizar`], [aplicou o `16_robustez_e_correcoes.sql`, com as tabelas da robustez e os comentários corrigidos],
    [Etapa `dimensoes`], [`dim_modelo` com o alvo «D+14 a D+83» (ML-07)],
    [Execução «só GT», no commit da escala do Google Trends], [efeito isolado da correção do Google Trends (#ref(<tab-f-10>))],
    [Recarga das reviews (facto e #emph[watermark] limpos, carga inicial), 317 s], [1~276~674 reviews e 448~080 produtos lidos do MongoDB; facto com 6~433 linhas],
    [Experiência das reviews], [as reviews melhoram 0 das 9 combinações tipo × horizonte],
    [Análise completa (`main_analise --etapa todas`), 470 s], [tendências, deteção, sensibilidade e previsão],
    [Deteção repetida, depois da correção do RM9], [modelo operacional guardado fora do Git, com o SHA-256],
    [Experiência de robustez], [2~000 réplicas #emph[bootstrap]\; 7 leituras pré-registadas em `ml.robustez_leitura`],
    [Provisionamento do Metabase, 459 s], [7 dashboards e 47 cartões, todos com dados; nada arquivado],
    [Base de demonstração dos micro-lotes, ≈ 9 min a preparar], [instantâneo `visuelle_dw_demo_inst` (1~570 MB), reposto em 9 s; dashboard dos micro-lotes com 8 cartões com dados],
  )]

] <tab-f-9>
#figure(kind: table, caption: [Verificações e testes depois da reexecução])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Verificação], [Resultado],),
    table.hline(),
    [`verificar_fase4` (DW depois do Google Trends), só de leitura], [30/30],
    [`verificar_fase5` (indicadores e deteção precoce), só de leitura], [18/18],
    [`verificar_fase6` (previsão por atributo), só de leitura], [13/13],
    [`verificar_fase7` (Metabase e dashboards), só de leitura], [13/13],
    [`verificar_fase9` (reviews em MongoDB), só de leitura], [14/14],
    [Invariância «só GT»], [M0, M2 e ingénuo da categoria: previsões, percentis e classes iguais bit a bit (1~887 produtos cada); previsão por atributo: as 126 comparações iguais, com diferença máxima 0],
    [Bateria rápida (`pytest`, sem `lento` nem `completo`)], [389 passaram e 1 falhou, em 48 min. O teste que falhou tinha fixa a precisão antiga dos alertas (37,5%). Passou a compará-la com o DW, foi repetido e passa: 390/390],
    [`pytest -m completo` (histórico completo dos ficheiros)], [5 passaram, em ≈ 22 min],
    [`pytest -m lento` (reimportação da origem e micro-lotes numa base de teste)], [6 passaram, em 8 min],
    [#strong[Total]], [#strong[401 testes recolhidos a 10/12/2026, todos a passar, 207 deles unitários]],
  )]

] <tab-f-10>
#strong[Defeitos encontrados pela reexecução e corrigidos antes destes números:]

- o modelo operacional não era guardado, porque o corte de 2020-01-01 não tem lançamentos (os do Visuelle acabam a 2019-12-23), e o teste escondia o caso (RM9);
- o `verificar_fase5` falhava ao listar as variantes da experiência de robustez;
- o teste do Metabase com a precisão antiga fixa (acima).

#strong[Leituras pré-registadas, calculadas pelo código e publicadas como saíram] (detalhe no #ref(<cap-7>)):

- H1, nos cortes de 2018: confirmada. O M2 tem WAPE menor do que o M0 em 3 dos 4 cortes, e o IC 95% da diferença exclui 0.
- H2, nos cortes de 2018: #strong[refutada]. A regra sem modelo (talões D1--14) tem mais precisão no top-10% do que o M2 (0,506 contra 0,456). O M2 não a supera em nenhum dos 4 cortes, e o IC 95% da diferença (−0,117 a +0,022) inclui 0.
- P-04: o Google Trends #strong[não dá ganho consistente] (M1 contra M0 e M3 contra M2, em 2019).
- P-05: a vantagem do M2 sobre o M0 mantém-se depois da correção H-02 (WAPE 0,426 contra 0,490; melhor nos 4 cortes; IC que exclui 0).
- P-06: o M2 bate a referência log-linear em 3 dos 4 cortes, em 2018 e em 2019. Em 2019, o IC da diferença inclui 0.
- P-07: as reviews continuam a #strong[não] melhorar a previsão (0 de 9 combinações).

Evidência: as entradas de 2026-12-10 em `docs/diario.md`, as tabelas `ml.robustez_deteccao` e `ml.robustez_leitura` no DW e as saídas dos verificadores (`src/utils/verificar_fase*.py`).

=== F.6 Verificação dos números finais por outro caminho de código (P-21, 14/12/2026)
<sec-f-6>
#strong[Natureza e âmbito.] O registo P-21 (`docs/ideias.md`) fixou o desenho, a previsão e a regra de leitura antes de o script ser escrito e corrido. O script `docs/auditoria/a8_numeros_finais.py` só lê o `visuelle_dw`, numa transação `REPEATABLE READ READ ONLY`, e importa do projeto só `src.config` e `src.utils.bd`. A execução publicada é a de 14/12/2026 (3 min 16 s); uma segunda execução, na revisão cética, deu os mesmos CSV, byte a byte, e o resumo MD5 das 8 tabelas de resultados ficou igual antes e depois de cada uma. Verifica a implementação, não as definições nem o desenho. Não houve desvios ao registo.

#strong[Texto publicado.] Recalculámos dois números por um caminho de código separado: SQL e NumPy, sem importar `src.analise` e sem voltar a treinar. Os valores publicados já eram conhecidos, por isso a verificação só os podia reproduzir ou não. A bateria já confirmava que `valor_real` = `alvo_d14_d84` e que `diferenca` = `media_a` − `media_b`. O alvo de cada produto, recalculado em SQL a partir de `dw.fact_compra`, é #strong[igual] ao do DW nas 9~435 linhas de nível produto de `dw.fact_previsao`, nos 5~577 produtos de `ml.variaveis_produto_d14` e nas datas de lançamento (0 diferenças, nulos incluídos). Refeito a partir das previsões guardadas no DW, o IC de 95 % de M2 − M0 na WAPE de 2019 tem #strong[reprodução exata]: −0,064 \[−0,097; −0,041\], com |Δ| = 0 em `diferenca`, `ic95_inf` e `ic95_sup` e os inteiros iguais. O IC é #strong[estável à semente] (leitura descritiva): com as sementes 1 a 20, o limite superior fica sempre abaixo de 0, entre −0,0430 e −0,0407. As 28 linhas de `ml.robustez_deteccao` são #strong[coerentes] com as métricas por corte de `ml.avaliacao_deteccao`. O IC de 2018 não foi refeito, porque as previsões de 2018 não estão no DW. Esta verificação não é independente: usa as mesmas definições e foi escrita pelo grupo, que conhece o código que verifica.

#figure(kind: table, caption: [Verificação P-21: regra de leitura registada e aplicação mecânica])[

#align(center)[#table(
    columns: (1.4fr, 1.5fr, 1.7fr, 0.9fr),
    align: (left,left,left,left,),
    table.header([Parte], [Condição registada], [Números], [Leitura],),
    table.hline(),
    [A --- alvo e datas], [«igual» se não houver nenhuma diferença, nem nos valores nem nos nulos (tolerância 0)], [0 diferentes em 9~435 linhas de `dw.fact_previsao` (nulos 10 = 10); 0 em 1~887 produtos (5 modelos iguais); 0 em 5~577 linhas de `ml.variaveis_produto_d14` (nulos 2 = 2); 0 em 5~577 datas], [#strong[igual]],
    [B --- IC de M2 − M0 na WAPE de 2019 (semente 0, 2~000 réplicas)], [«reprodução exata» se |Δ| = 0 em `diferenca`, `ic95_inf` e `ic95_sup` e os três inteiros coincidirem], [|Δ| = 0 nos três reais; `n_cortes` 4 = 4, `n_teste` 1~885 = 1~885, `cortes_a_melhor` 4 = 4], [#strong[reprodução exata]],
    [C --- sementes 1 a 20 (descritiva)], [«IC estável à semente» se o limite superior ficar abaixo de 0 nas 20 sementes], [abaixo de 0 em 20 de 20; o maior é −0,0407 (semente 11)], [#strong[IC estável à semente]],
    [D --- 28 linhas de `ml.robustez_deteccao` (coerência, não recálculo)], [«coerente» se as 28 linhas cumprirem (reais com |Δ| ≤ 10#super[−9], inteiros exatos)], [28 de 28; máx. |Δ| = 0 nos 140 números], [#strong[coerente]],
  )]

] <tab-f-11>
Evidência: `docs/auditoria/2026-12-14-excelencia/resultados_a8.md` (comando, ambiente, resumo MD5 antes e depois, resultados e revisão cética) e, em `docs/auditoria/evidencias/`, `a8_verificacao.csv` (152 números: valor no DW, valor recalculado e diferença máxima), `a8_estado_lido.csv`, `a8_sementes.csv`, `a8_alvo_discrepancias.csv` (só o cabeçalho: não houve discrepâncias) e `a8_saida_execucao.out`.

=== F.7 Reprodução de raiz do sistema final num clone limpo (P-22, 15/12/2026)
<sec-f-7>
#strong[Natureza e âmbito.] O registo P-22 (`docs/ideias.md`, commit `8abf2e7`, de 14/12/2026, antes do clone e das bases temporárias) fixou o desenho, o critério de equivalência (uma lista fechada das tabelas que podem diferir e das colunas técnicas excluídas), a previsão («equivalente») e a regra de leitura. É uma reprodução de raiz no computador do grupo, a partir de um clone limpo, em bases temporárias nos mesmos servidores: clone do commit `bc02e2c` (ponta do ramo `excelencia`) numa pasta fora do OneDrive; `.venv` novo, instalado pelo `requirements.lock`, com o `pip freeze` igual ao do ambiente principal (28 pacotes); bases `visuelle_origem_e2e_20261215`, `visuelle_dw_e2e_20261215` e `reviews_amazon_e2e`, apagadas no fim, depois de guardado o diagnóstico. Os passos 1, 3 a 8 e 10 do README correram um de cada vez (os passos 3 a 10 das 11:04 às 11:43 UTC), com uma guarda antes de cada passo (raiz do projeto, `current_database()` das duas ligações, base MongoDB e portas). A comparação só leu as bases: por tabela, contagem e soma de `hashtext` das colunas de negócio; no MongoDB, contagem e SHA-256 dos documentos em JSON canónico.

#strong[O que já se sabia.] Foi a terceira reprodução a partir de bases vazias, e todas foram feitas pelo grupo, com apoio de IA. As duas anteriores eram do sistema de então (F.2 e a auditoria inicial) e não incluíram o MongoDB, as experiências das reviews e de robustez nem as correções P-04 a P-07. A lista fechada foi feita conhecendo as 14 diferenças de 31/10 e as contagens do DW principal, por isso não é uma previsão cega. A mistura de fins de linha em `ctl.script_sql` do DW principal já estava documentada no repositório antes do registo (commit `ab9c858`), mas o registo não a previu.

#strong[Texto publicado.] Terminaram todos com código 0: a instalação do `.venv`, os 22 comandos dos passos 3 a 10, a bateria unitária e uma 2.ª ronda dos quatro verificadores. A soma das durações dos comandos foi de 38 min: 34 min 47 s nos passos 3 a 10 e 3 min 26 s na instalação do `.venv`. Os verificadores deram 30/30, 18/18, 13/13 e 14/14 nas bases temporárias. 41 das 42 tabelas que têm de ser iguais (32 de 33 no DW e as 9 da origem) têm a mesma contagem e a mesma soma de `hashtext`, com os valores de vírgula flutuante escritos com todos os dígitos. No MongoDB, `reviews` (1~276~674 documentos) e `produtos` (448~080) têm o mesmo SHA-256. Difere `ctl.script_sql`: 6 das 18 linhas (`12_reviews.sql` a `17_comentario_google_trends.sql`) têm outro SHA-256. No DW principal, estes 6 foram aplicados com `--atualizar` e ficaram com o SHA-256 da variante LF; os outros 12 ficaram com o da variante CRLF. Na base temporária, os 18 têm o da variante CRLF, como o Git escreve os ficheiros num clone em Windows. Com os fins de linha normalizados, os 18 coincidem, e o `criar_dw` já trata as duas variantes como o mesmo script. Causa: história do DW principal (categoria a do registo). Com o critério registado, nenhum clone feito da forma normal podia reproduzir essa mistura. As impressões digitais das bases principais (`visuelle_origem`, `visuelle_dw`, `visuelle_dw_demo_inst` e `reviews_amazon`) ficaram iguais antes e depois.

#strong[Leitura, pela regra registada: «não equivalente»,] porque uma tabela da lista das que têm de ser iguais difere. Pelo desenho registado, a reprodução nem devia ter começado, por causa da pré-condição falhada. Nenhum dos dois caminhos dá «equivalente». A diferença está no registo dos scripts SQL aplicados, e não nos dados: as tabelas de negócio (`dw`, `ml`, `raw` de incrementos e `origem`) e as coleções MongoDB são iguais pelo critério. Nenhum número publicado vem dos SHA-256 de `ctl.script_sql`, por isso nenhum muda. Não se mudou código, nem o critério, nem o DW principal.

#figure(kind: table, caption: [Reprodução P-22: regra de leitura registada e aplicação mecânica])[

#align(center)[#table(
    columns: (1.2fr, 2fr),
    align: (left,left,),
    table.header([Condição de «equivalente»], [Resultado],),
    table.hline(),
    [Todos os passos com código de saída 0], [sim: a instalação do `.venv` e 27 comandos (os 22 dos passos 3 a 10, a bateria unitária, com 574 aprovados e 1 ignorado, e a 2.ª ronda dos quatro verificadores)],
    [Verificadores 30/30, 18/18, 13/13 e 14/14], [sim, nas duas rondas],
    [Todas as tabelas que têm de ser iguais são iguais (DW, origem e MongoDB)], [#strong[não]: 41 de 42 tabelas e 2 de 2 coleções; difere `ctl.script_sql` (6 SHA-256, só por fins de linha)],
    [Impressões digitais das bases principais iguais antes e depois], [sim, nas 4 bases],
    [#strong[Leitura]], [#strong[não equivalente]\; pelo desenho, nem devia ter começado (pré-condição falhada; desvio declarado)],
  )]

] <tab-f-12>
#strong[Desvios.] Registados antes: nenhum `docker compose` a partir do clone (não se testam os contentores, os volumes nem o arranque do MongoDB); bases criadas à mão; `.env` copiado do principal, só com os nomes das três bases e os caminhos dos dados (absolutos) alterados, e as mesmas variáveis no ambiente. Novo ao desenho registado: começar com a 3.ª pré-condição falhada (o SHA-256 dos scripts do DW, pela mesma diferença); a reinterpretação foi feita depois de ver o resultado e não favorece a leitura, porque a diferença conta na comparação. Outros, sem efeito na comparação: a pasta do clone; `OMP_NUM_THREADS=4` e `PYTHONIOENCODING=utf-8`\; a bateria unitária sem a `.pytest_cache`\; o passo 8 do README do commit inclui a `experiencia_atributo_2018` (P-09), posterior ao registo, que só lê o DW e grava um CSV igual, byte a byte, ao versionado; os verificadores em duas rondas; a captura de consola do `comparar_mongo.py`, incompleta, transcrita do JSON que o script escreveu; e, nas saídas guardadas, uma linha de aviso sobre as palavras-passe e o nome do utilizador do Windows retirados. A reprodução encontrou também quatro defeitos do README (o passo 7 sem o `verificar_fase4`, a contagem de testes desatualizada, o disco de um DW novo, 2,9 GB, e o passo 5 com «01--17»), corrigidos no README a 15/12/2026, só na documentação.

#strong[Limites.] Foi o próprio grupo, com apoio de IA, noutra pasta da mesma máquina e nos mesmos servidores (contentores). Não é uma reprodução noutra máquina, nem por outra pessoa, nem por alguém de fora do grupo (P-23). Não testa a criação dos contentores e dos volumes, nem o arranque do MongoDB. A soma por tabela de códigos `hashtext` de 32 bits é uma impressão digital da tabela, e não uma comparação linha a linha.

Evidência: `docs/auditoria/e2e-2026-12-15/` (`resultados.md`, com a revisão cética; `precondicoes.txt`, `registo_guarda.json`, `saidas/`, `impressao_*.json`, `comparacao_pg.json`, `comparacao_mongo.json` e `diagnostico.json`) e a secção 7 de `docs/validacao_e2e.md`.
] <anexo-f>
