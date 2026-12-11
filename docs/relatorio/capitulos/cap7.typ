// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap7_visualizacao_analise.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

= Sistema de Visualização e Análise de Dados
<cap-7>
Este capítulo descreve como o sistema transforma os dados integrados no DW (Capítulos #ref(<cap-5>, supplement: none) e #ref(<cap-6>, supplement: none)) em informação de apoio à decisão. Trata de três tarefas analíticas e da sua publicação:

- indicadores de tendência por categoria, cor e tecido (7.1);
- deteção precoce de produtos promissores aos 14 dias de vida (7.2);
- previsão da procura por categoria, cor e tecido a 1, 4 e 8 semanas (7.3).

Seguem-se a prevenção de fuga de informação (7.4), a avaliação dos modelos (7.5), o resultado da hipótese do Google Trends (7.6) e os sete dashboards do Metabase (7.7). A arquitetura analítica é apresentada antes, numa secção introdutória.

Todos os resultados vêm do DW à data de referência 2020-02-24 e do código em `src/analise/` e `src/metabase/`. Na auditoria interna da Fase 8, os indicadores e as métricas foram recalculados com scripts próprios (`a1`--`a6`), independentes da lógica de implementação das fases, mas escritos e executados pela mesma equipa, com apoio de IA. O script `a7` é uma verificação posterior, feita na revisão deste capítulo, que acrescenta um teste anti-fuga ao período-alvo (7.4). O código não é reproduzido: os ficheiros são indicados para consulta.

#strong[Três avisos atravessam o capítulo:]

+ #strong[As origens de 2019 não são validação independente.] Os sinais, a janela D+14 e o conjunto de modelos foram escolhidos na análise exploratória com essas mesmas origens. Os ganhos de 2019 mostram consistência com a análise exploratória, não desempenho garantido fora da amostra (7.5).
+ #strong[A precisão de ordenação (0,53) e a precisão dos alertas (37,5%) são métricas diferentes], calculadas sobre conjuntos diferentes (7.5).
+ #strong[O Google Trends não demonstrou utilidade preditiva] e só é apresentado de forma descritiva (7.6).

#heading(level: 2, numbering: none)[Arquitetura analítica]
A #ref(<fig-7-1>) mostra o fluxo. A análise lê apenas os factos do DW e escreve em dois sítios:

- #strong[esquema `ml`]: tabelas de trabalho regeneráveis (painel, variáveis, tabelas de avaliação);
- #strong[esquema `dw`]: os factos analíticos publicados, `fact_tendencia_atributo` e `fact_previsao`, que o Metabase lê.

#figure(image("../figuras/fig7_1_fluxo_analitico.png", width: 100%), caption: [Fluxo analítico]) <fig-7-1>

A análise é orquestrada por `src/main_analise.py`, com as etapas `tendencias`, `deteccao`, `sensibilidade` e `previsao`. Segue o mesmo padrão de controlo do ETL:

- cada etapa corre numa transação e fica registada em `ctl.execucao`\;
- o watermark `analise.<etapa>` guarda a data de referência;
- a etapa é recusada se as fontes não estiverem carregadas até essa data, se a referência recuar, ou, na previsão, se os indicadores não tiverem sido calculados à mesma data;
- os modelos são determinísticos (`random_state = 0`) e os factos só são reescritos quando um valor muda, por isso repetir uma etapa não altera os resultados.

#strong[Fonte das unidades.] Todos os indicadores, variáveis e alvos usam apenas os #strong[talões de clientes fidelizados] (`dw.fact_compra`), sem os três clientes anómalos (Q05). O relatório de vendas não é lido em nenhum passo analítico, porque cobre só um subconjunto selecionado de pares (C1) e as duas fontes nunca se somam (#ref(<cap-5>)). Por isso, os resultados descrevem a procura dos clientes com cartão de fidelização e não as vendas totais da empresa.

== Indicadores de tendência por atributo
<sec-7-1>
=== Denominador: pares ativos
Somar talões por atributo misturaria a procura com o tamanho do sortido: uma cor com mais produtos em loja vende mais sem estar \"em tendência\". Para separar os dois efeitos, o sistema constrói um painel #strong[par produto × loja × semana] (`ml.painel_par_semana`, 4 521 954 linhas à data de referência). Um par está #strong[ativo] nas 12 semanas a partir da segunda-feira seguinte à sua 1.ª reposição (decisão I51). O painel guarda as unidades dos talões de cada semana ativa, incluindo as semanas sem vendas, e serve de denominador das intensidades.

Esta janela é uma aproximação. Cobre cerca de 70% das unidades dos talões; o restante corresponde a vendas tardias ou a pares nunca repostos, que continuam em `fact_compra`. A sensibilidade a outras definições (desfasamento de 0, 7 ou 14 dias; 8, 12 ou 16 semanas) foi testada: a correlação da intensidade com a definição base é sempre ≥ 0,84 e ≥ 0,95 com 12 semanas. A definição foi fixada antes deste teste e não foi escolhida por ele.

=== Indicadores
O facto `dw.fact_tendencia_atributo` tem uma linha por #strong[atributo × semana]. A linha da semana #emph[s] só usa informação disponível no fim dessa semana (#ref(<tab-7-1>)).

#figure(kind: table, caption: [Indicadores de tendência])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Indicador], [Definição], [Requisito do enunciado],),
    table.hline(),
    [Intensidade], [unidades dos talões dos pares ativos ÷ pares ativos; só calculada com ≥ 30 pares (cobertura suficiente)], [nível de procura comparável ao longo do tempo],
    [Crescimento homólogo], [log((#emph[i#sub[s]] + 0,05) / (#emph[i#sub[s−52]] + 0,05)); é também o resíduo do sazonal ingénuo], [crescimento],
    [Momentum a 14 dias], [log(talões dos últimos 14 dias ÷ média de pares ativos nessas 2 semanas + 0,05), menos o mesmo valor um ano antes], [crescimento de curto prazo],
    [Aceleração a 7 dias], [momentum a 7 dias menos o da semana anterior], [aceleração],
    [#emph[z]-score robusto], [\(resíduo − mediana) / (1,4826 × MAD) das 52 semanas anteriores (mínimo 26)], [situações extraordinárias],
    [Alerta], [|#emph[z]| ≥ 3 → queda ou subida anómala], [situações extraordinárias],
    [Interesse homólogo no Google Trends], [média de 4 semanas do índice menos a do ano anterior], [#strong[só descritivo] (7.6)],
  )]

] <tab-7-1>
#strong[Limitação do momentum (I72).] O numerador do momentum inclui os talões de #strong[todos] os pares do atributo, também os que já saíram da janela ativa, enquanto o denominador só conta os pares ativos. Não é, portanto, uma intensidade \"por par ativo\" em sentido estrito. Esta é a definição da análise exploratória, que foi mantida para não alterar resultados já validados. Como a comparação é homóloga, o efeito anula-se em parte. A auditoria da Fase 8 (B1) corrigiu a descrição na documentação e no dashboard 1; os cálculos não mudaram.

=== Resultados
#figure(kind: table, caption: [Indicadores à data de referência 2020-02-24])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([], [Categorias], [Cores], [Tecidos], [Total],),
    table.hline(),
    [Linhas (atributo × semana, 2016-12-05 a 2020-02-17)], [4 282], [1 655], [7 748], [13 685],
    [Com intensidade (≥ 30 pares)], [3 576], [1 603], [5 064], [10 243],
    [Alertas de queda / subida], [36 / 31], [25 / 15], [54 / 31], [115 / 77],
  )]

] <tab-7-2>
#strong[Início das séries.] Cada indicador precisa de histórico, por isso as séries começam em datas diferentes:

- a intensidade existe desde 2016-12-05;
- o crescimento homólogo precisa da mesma semana do ano anterior e começa em 2017-12-04;
- o #emph[z]-score precisa de pelo menos 26 resíduos anteriores e começa em #strong[2018-06-04]\;
- o primeiro alerta é de #strong[2018-06-11].

Há alertas em 192 das 3 775 semanas com #emph[z]-score (5,1%): 53 de 1 116 em 2018 (4,7%), 121 de 2 357 em 2019 (5,1%) e 18 de 302 nas semanas de 2020 até fevereiro (6,0%). Estas percentagens descrevem o que foi observado. Não foram comparadas com uma taxa teórica, porque a distribuição dos resíduos não foi modelada.

#strong[Situação extraordinária de referência.] Para verificar se o indicador reage a uma rutura real, carregou-se uma base temporária até 2020-04-27, que inclui o início da pandemia de COVID-19 em Itália. Na semana do confinamento (2020-03-09), as 8 cores avaliadas e 8 de 13 categorias ficaram em queda anómala, com #emph[z] médio das cores de −9,9; não houve nenhum alerta de subida nesse período. Este teste não faz parte do DW principal, que se mantém a 2020-02-24 (I58).

== Deteção precoce por produto (D+14)
<sec-7-2>
=== Problema e esquema
O objetivo é identificar, aos #strong[14 dias de vida] de um produto, os que vão ter mais procura nas semanas seguintes.

#figure(kind: table, caption: [Esquema da deteção precoce])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Elemento], [Definição],),
    table.hline(),
    [Lançamento], [1.ª reposição + 7 dias (sem reposições: dia da 1.ª compra), igual a `dim_produto.data_lancamento_ref` (C2, I52)],
    [Origem da previsão], [lançamento + 14 dias],
    [Alvo], [unidades dos talões de D+14 a D+83 (70 dias, todas as lojas)],
    [Variáveis], [atributos; mês; lojas abastecidas e stock reposto; talões de D1--7 e D8--14; lojas com venda; aceleração; venda por loja e sobre o stock; Google Trends dos 3 atributos (só M1 e M3)],
    [Controlo], [`data_max_informacao` \< origem, garantido por `CHECK` na tabela],
    [Excluído (C1)], [preço, `release_date`, descontos e pertença ao relatório de vendas, que só existem para o subconjunto selecionado],
  )]

] <tab-7-3>
#figure(kind: table, caption: legenda[Modelos de deteção precoce][\(HistGradientBoosting, alvo em `log1p`, 300 iterações, taxa 0,05)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Código], [Modelo], [Variáveis],),
    table.hline(),
    [`P_INGENUO_CAT`], [ingénuo], [média da categoria],
    [`P_M0`], [M0], [só informação do lançamento],
    [`P_M1_GT`], [M1], [M0 + Google Trends],
    [`P_M2_TALOES`], [M2], [M0 + talões dos primeiros 14 dias],
    [`P_M3_TALOES_GT`], [M3], [M2 + Google Trends],
  )]

] <tab-7-4>
#strong[Origem móvel.] Em cada corte trimestral de 2019 (janeiro, abril, julho e outubro):

- o treino usa só produtos cujo alvo já terminou antes do corte;
- o teste usa os produtos lançados nos três meses seguintes: 537, 524, 486 e 338 produtos com alvo conhecido, mais 2 lançados em dezembro de 2019 cujo alvo termina depois de 2020-02-23 (1 887 no total);
- a codificação dos atributos e o limiar do alerta usam apenas o treino.

=== Resultados
#figure(kind: table, caption: legenda[Deteção precoce: médias dos 4 cortes de 2019][\(5 modelos × 1 887 produtos = 9 435 previsões em `dw.fact_previsao`)])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Modelo], [WAPE ↓], [Spearman ↑], [Precisão top-10% (ordenação) ↑],),
    table.hline(),
    [Ingénuo (média da categoria)], [0,602], [0,191], [0,182],
    [M0 --- lançamento], [0,482], [0,564], [0,394],
    [M1 --- + Google Trends], [0,466], [0,550], [0,355],
    [#strong[M2 --- + talões D1--14]], [#strong[0,412]], [#strong[0,657]], [#strong[0,530]],
    [M3 --- + talões + Google Trends], [0,417], [0,654], [0,504],
  )]

] <tab-7-5>
- #strong[Os talões dos primeiros 14 dias são o sinal útil.] O M2 melhora o M0 nas três métricas e em todos os 4 cortes: a WAPE desce 15% (0,482 → 0,412), a correlação de Spearman passa de 0,56 para 0,66 e a precisão no top-10% de 0,39 para 0,53.
- #strong[O Google Trends não acrescenta de forma consistente:] o M1 melhora a WAPE do M0, mas piora a ordenação; o M3 é pior do que o M2 em média nas três métricas (7.6).
- Todos os modelos superam o ingénuo da categoria.

Face à análise exploratória, o M0 perdeu um pouco (WAPE 0,449 → 0,482), sobretudo por já não usar o preço, e o M2 ficou próximo (0,396 → 0,412). Mudaram a data de lançamento, o universo de produtos e a disponibilidade do Google Trends (só semanas terminadas), mas a conclusão manteve-se.

=== Alertas
O sistema emite um alerta `aceleracao_forte` quando a previsão de um produto é pelo menos o #strong[percentil 90 das previsões do treino]. Este limiar é conhecido no momento da previsão, ao contrário do top-10% da coorte de teste. No M2 houve 334 alertas (17,7% dos 1 887 produtos avaliados): esses produtos venderam em média 725 unidades no período-alvo, contra 275 nos restantes.

O dataset não tem lançamentos depois de dezembro de 2019. O corte de 2020-01-01 está implementado, mas fica vazio, por isso #strong[não há alertas \"atuais\"] a mostrar.

== Previsão da procura por categoria, cor e tecido
<sec-7-3>
=== Esquema
#figure(kind: table, caption: [Esquema da previsão por atributo])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Elemento], [Definição],),
    table.hline(),
    [Alvo], [y = log(intensidade + 0,05) da semana-alvo],
    [Origem #emph[t]], [segunda-feira; a última semana observada começou em #emph[t] − 7],
    [Horizontes], [#emph[h] = 1, 4 e 8: a semana-alvo começa em #emph[t] + 7#emph[h] (ver a convenção abaixo)],
    [Origens], [todas as segundas-feiras de 2019-01-07 até à última com o alvo terminado antes de 2020-02-24],
    [Termos], [os que têm intensidade em mais de 50% das semanas anteriores a 2019 e série do Google Trends antes de 2019: 22 categorias, 10 cores e 23 tecidos (22 com previsões)],
    [Períodos reportados], [#strong[\"2019\"] (origens da análise exploratória) e #strong[\"2019-12-23 a 2020-02\"] (posteriores, amostra pequena)],
  )]

] <tab-7-6>
A seleção de termos foi fixada antes do período de teste e é igual para todos os modelos. A análise exploratória aplicava a mesma regra a todo o período; foi corrigida para não usar informação futura.

#strong[Convenção dos horizontes.] Na origem #emph[t] (segunda-feira), a última semana observada é \[#emph[t] − 7, #emph[t] − 1\]. A semana em curso, \[#emph[t], #emph[t] + 6\], #strong[não é prevista]: o horizonte #emph[h] = 1 corresponde à semana seguinte, \[#emph[t] + 7, #emph[t] + 13\]. Assim, #emph[h] conta as semanas a partir da semana em curso, e a semana-alvo é a (#emph[h] + 1)-ésima depois da última observada. É a convenção da análise exploratória (testes 2b e 4), que o DW reproduz exatamente (Fase 6, §8). O ETS segue a mesma convenção e prevê #emph[h] + 1 passos à frente da última semana observada.

#figure(kind: table, caption: legenda[Exemplo: origem 2019-06-03][\(categoria #emph[culottes], sazonal ingénuo)])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([#emph[h]], [Última semana observada], [Semana-alvo], [Distância entre inícios],),
    table.hline(),
    [1], [2019-05-27 a 06-02], [2019-06-10 a 06-16], [14 dias],
    [4], [2019-05-27 a 06-02], [2019-07-01 a 07-07], [35 dias],
    [8], [2019-05-27 a 06-02], [2019-07-29 a 08-04], [63 dias],
  )]

] <tab-7-7>
Esta convenção foi verificada em `dw.fact_previsao` (31/10/2026). Nas 47 446 previsões por atributo:

- a semana-alvo começa sempre exatamente 7#emph[h] dias depois da origem;
- todas as origens são segundas-feiras;
- o valor real é sempre o log da intensidade dessa semana (0 diferenças).

Não há desfasamento face à definição. A diferença está só na leitura: «1 semana» significa a semana a seguir à semana em curso, e não a semana que começa na própria origem.

#figure(kind: table, caption: [Modelos de previsão por atributo])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Código], [Modelo], [Treino],),
    table.hline(),
    [`A_B0_PURO`], [sazonal ingénuo: ŷ = y\[#emph[t] + #emph[h] − 52\]], [sem parâmetros (referência)],
    [`A_B0_CONST`], [sazonal ingénuo + constante], [OLS de y − B0],
    [`A_MOMENTUM`], [B0 + a + b · momentum a 14 dias], [OLS],
    [`A_MOMENTUM_ACEL`], [+ c · aceleração a 7 dias], [OLS],
    [`A_GT`], [B0 + a + b · interesse homólogo no Google Trends], [OLS],
    [`A_MOMENTUM_GT`], [momentum + Google Trends], [OLS],
    [`A_ETS`], [Holt-Winters aditivo, sazonalidade 52, sem tendência], [sobre a própria série, reajustado em cada origem],
  )]

] <tab-7-8>
#strong[Pormenores dos modelos:]

- #strong[Regressões:] treino em janela expansiva, reajustado no início de cada mês, só com pares origem-alvo cujo alvo já terminou. Os sinais são os da semana #emph[t] − 7, padronizados com o desvio-padrão das origens anteriores a 2019.
- #strong[Modelos com Google Trends:] não fazem previsão quando não há índice na origem (depois de 2019-12-16); o valor em falta não é imputado.
- #strong[ETS:] só se aplica quando as últimas 104 semanas observadas são contíguas, o que acontece em cerca de metade das linhas de categoria e cor e em 30% das de tecido.

As previsões ficam em `dw.fact_previsao` ao nível atributo (`produto_key = −2`). É o mesmo facto das previsões por produto, mas os dois níveis nunca aparecem na mesma consulta (C3).

=== Resultados
A comparação válida é #strong[emparelhada]: cada modelo é comparado com o sazonal ingénuo nas mesmas linhas. O ganho é 1 − MAE do modelo ÷ MAE do sazonal ingénuo, com um intervalo de confiança a 95% obtido por #emph[bootstrap] em blocos de 4 semanas de origens (400 réplicas). A #ref(<fig-7-2>) e a #ref(<tab-7-9>) resumem os modelos principais.

#figure(image("../figuras/fig7_2_ganhos_previsao_atributo.png", width: 100%), caption: legenda[Ganho de MAE face ao sazonal ingénuo, origens de 2019][Os horizontes seguem a convenção acima (#emph[h] = 1 é a semana a seguir à semana em curso). Pontos: estimativa; barras: IC 95%. Acima de 0, o modelo é melhor do que o sazonal ingénuo.]) <fig-7-2>

#figure(kind: table, caption: [Ganho de MAE face ao sazonal ingénuo, origens de 2019 (IC 95%)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Tipo], [Modelo], [h = 1], [h = 4], [h = 8],),
    table.hline(),
    [Categoria], [Momentum], [#strong[\+0,121 \[+0,065; +0,171\]]], [#strong[\+0,055 \[+0,023; +0,089\]]], [#strong[\+0,031 \[+0,005; +0,054\]]],
    [], [Google Trends], [−0,016 \[−0,028; −0,005\]], [−0,018 \[−0,028; −0,007\]], [+0,002 \[−0,005; +0,010\]],
    [], [ETS], [+0,076 \[−0,050; +0,183\]], [−0,097 \[−0,211; +0,027\]], [−0,130 \[−0,270; +0,020\]],
    [Cor], [Momentum], [#strong[\+0,060 \[+0,026; +0,089\]]], [+0,007 \[−0,014; +0,026\]], [−0,002 \[−0,011; +0,009\]],
    [], [Google Trends], [−0,033 \[−0,067; −0,009\]], [−0,050 \[−0,078; −0,023\]], [−0,016 \[−0,034; +0,003\]],
    [], [ETS], [+0,108 \[−0,024; +0,204\]], [−0,039 \[−0,186; +0,089\]], [−0,151 \[−0,295; +0,004\]],
    [Tecido], [Momentum], [+0,052 \[−0,002; +0,099\]], [−0,006 \[−0,036; +0,022\]], [−0,019 \[−0,034; −0,003\]],
    [], [Google Trends], [−0,041 \[−0,074; −0,018\]], [−0,047 \[−0,074; −0,022\]], [−0,034 \[−0,057; −0,012\]],
    [], [ETS], [+0,111 \[−0,042; +0,210\]], [−0,129 \[−0,348; +0,051\]], [−0,218 \[−0,521; +0,019\]],
  )]

] <tab-7-9>
#strong[Leitura dos resultados de 2019:]

+ #strong[O momentum dos talões melhora o sazonal ingénuo a 1 semana] nos três tipos (categoria +12%, cor +6%, tecido +5%; no tecido o intervalo toca o 0). Na categoria, o ganho mantém-se, menor, a 4 e 8 semanas; na cor e no tecido desaparece a 4 semanas.
+ #strong[A aceleração acrescenta pouco] ao momentum (no máximo 0,6 pontos), dentro do ruído.
+ #strong[O ETS é pior a 4 e 8 semanas em todos os tipos.] A 1 semana a estimativa é positiva, mas os intervalos incluem o 0 e o modelo só se aplica a parte dos termos.
+ #strong[O sazonal ingénuo com constante nunca melhora o puro:] a constante estimada no passado não se transfere para o ano seguinte.
+ #strong[O Google Trends piora o sazonal ingénuo] (7.6).
+ #strong[O erro relativo cresce com o horizonte.] A 8 semanas, fora da categoria, nenhum modelo supera de forma clara o sazonal ingénuo.

#strong[Período posterior (2019-12-23 a 2020-02).] É o único período fora da análise exploratória: 8 origens a #emph[h] = 1, 5 a #emph[h] = 4 e 1 a #emph[h] = 8, com semanas de Natal e saldos. Aqui o momentum é #strong[pior] do que o sazonal ingénuo a 1 e 4 semanas nos três tipos (#ref(<tab-7-10>)). A amostra é demasiado pequena para refutar o resultado de 2019, mas também não o confirma. Os intervalos de confiança deste período não têm significado (1 ou 2 blocos de #emph[bootstrap]).

#figure(kind: table, caption: [Ganho de MAE do momentum face ao sazonal ingénuo, origens de 2019-12-23 a 2020-02])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Tipo], [h = 1], [h = 4], [h = 8 (1 origem)],),
    table.hline(),
    [Categoria], [−0,077], [−0,080], [+0,119],
    [Cor], [−0,093], [−0,073], [+0,022],
    [Tecido], [−0,211], [−0,106], [−0,008],
  )]

] <tab-7-10>
#strong[Conclusão:] o ganho do momentum a curto prazo está demonstrado #strong[apenas] nas origens de 2019, que não são uma validação independente.

== Prevenção de fuga de informação
<sec-7-4>
Um modelo de previsão só é útil se, no momento da previsão, usar apenas o que já era conhecido. A regra C1 aplica-se em todas as etapas (#ref(<tab-7-11>)). Os testes de #strong[perturbação com dados reais] alteram os dados posteriores a uma data e confirmam que nenhum indicador, variável ou previsão calculado nessa data muda. Os #strong[valores reais] (alvos) podem mudar quando se alteram as vendas do período-alvo, e isso é legítimo: são precisamente o que se quer prever. O que os testes excluem é que uma variável ou uma previsão use essas vendas antes de estarem disponíveis.

#figure(kind: table, caption: [Regras anti-fuga e como foram testadas])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Componente], [Regra], [Teste],),
    table.hline(),
    [Painel], [só semanas terminadas (`semana + 7 ≤ ref`); talões anteriores à referência], [nenhuma semana futura; semanas consecutivas desde a 1.ª reposição + 7],
    [Indicadores], [a semana #emph[s] usa talões \< #emph[s] + 7; pares e Google Trends de semanas ≤ #emph[s]\; #emph[z]-score só com semanas anteriores], [alterar as unidades semanais, os talões diários e o Google Trends a partir de 2019-01-07 não muda nenhuma das mais de 3 000 linhas de semanas terminadas até essa data; as linhas posteriores mudam],
    [Variáveis D+14], [talões \< origem; reposições e Google Trends de semanas terminadas antes da origem; `data_max_informacao` \< origem (`CHECK`)], [`data_max_informacao` \< origem nos 5 577 produtos. Com dados reais, alterar as reposições de semanas ainda não terminadas na origem e os talões posteriores ao período-alvo não muda nenhuma variável nem o alvo. Verificação adicional (31/10/2026, só de leitura): alterar os talões #strong[dentro] do período-alvo (1 479 072 linhas) muda o alvo de 5 463 produtos e não muda nenhuma variável],
    [Modelos por produto], [treino só com alvos terminados antes do corte; codificação e limiar só do treino], [mudar o valor real dos produtos cujo alvo ainda não terminou no corte não muda nenhuma previsão nem nenhum alerta desse corte],
    [Previsão por atributo], [sinais da semana #emph[t] − 7; B0 = valor da mesma semana um ano antes da semana-alvo; regressões só com alvos terminados; ETS só com semanas \< #emph[t]], [alterar intensidade, momentum, aceleração e Google Trends das semanas a partir de 2019-06-03 não muda nenhum dos mais de 10 000 valores previstos com origem até essa data (os valores reais dessas semanas mudam, mas não entram na comparação); as previsões posteriores mudam. Mudar o valor real dos alvos ainda não terminados no corte não muda as previsões das regressões desse mês; mudar as semanas a partir da origem não muda a previsão do ETS nessa origem],
    [Seleção de termos e padronização], [só semanas anteriores a 2019], [apagar o período de teste não muda os termos selecionados],
    [Variáveis proibidas], [sem preço, `release_date`, descontos, pertença ao relatório nem `qualidade_gt`], [colunas ausentes de `ml.variaveis_produto_d14`],
  )]

] <tab-7-11>
A auditoria da Fase 8 confirmou estas regras no código e nos dados. Por exemplo, verificou que a semana −52 usada pelo sazonal ingénuo é sempre anterior à origem.

Nos testes e na auditoria não foi encontrada fuga de informação nos dados nem nos modelos. O risco que fica é #strong[metodológico]: algumas escolhas foram feitas a olhar para o mesmo período de avaliação (7.5, #ref(<tab-7-14>)).

== Avaliação dos modelos
<sec-7-5>
Os resultados completos das tabelas `ml.avaliacao_deteccao` (40 linhas) e `ml.comparacao_atributo` (126 linhas) estão no #ref(<anexo-g>).

=== Métricas
#figure(kind: table, caption: [Métricas de avaliação])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Métrica], [Definição], [Nível],),
    table.hline(),
    [MAE], [média de |ŷ − y|, na escala logarítmica (erro relativo)], [atributo],
    [Ganho face ao sazonal ingénuo], [1 − MAE / MAE do sazonal ingénuo #strong[nas mesmas linhas], com IC 95% por #emph[bootstrap] em blocos], [atributo],
    [MASE (Hyndman & Koehler, 2006)], [MAE ÷ erro médio do sazonal ingénuo nas semanas anteriores à origem; abaixo de 1, melhor do que o sazonal ingénuo dentro da amostra], [atributo],
    [WAPE], [Σ|ŷ − y| / Σy, na escala das unidades ou da intensidade], [produto e atributo],
    [Viés], [\(Σŷ − Σy) / Σy], [atributo],
    [sMAPE], [média de 2|ŷ − y| / (|y| + |ŷ|), entre 0 e 2; um termo com y = ŷ = 0 vale 0], [produto e atributo],
    [RMSE], [√média((ŷ − y)#super[2]), nas unidades ou na intensidade; pesa mais os erros grandes], [produto e atributo],
    [Spearman], [correlação de ordens entre previsto e observado, por corte], [produto],
    [Precisão top-10% (ordenação)], [dos 10% de produtos com maior previsão na coorte, fração que ficou nos 10% com mais vendas reais], [produto],
    [Precisão dos alertas], [dos produtos com alerta (limiar do treino), fração que ficou no top-10% real], [produto],
  )]

] <tab-7-12>
#strong[Porquê estas métricas.] Cada uma responde a uma pergunta:

- o MAE, na escala logarítmica, mede o erro relativo típico e é comparável entre atributos de tamanhos muito diferentes;
- o MASE compara com o sazonal ingénuo;
- o WAPE e o viés pesam pelo volume;
- o sMAPE é um erro relativo simétrico e limitado;
- o RMSE pesa os erros grandes, os que levam a roturas ou a excesso de stock.

O sMAPE e o RMSE entraram com a decisão D-09 (ADR-0011). Confirmam o MAE, com uma exceção: no tecido, a 1 semana, o momentum melhora o MAE (+5,2 %) e piora o RMSE (−1,6 %).

As métricas estão na vista `dw.vw_avaliacao_modelo`, calculada em SQL sobre `fact_previsao` e separada por nível. Um teste confirma que dá os mesmos valores que o Python (diferença ≤ 10#super[−9]). Os intervalos de confiança ficam em `ml.comparacao_atributo`, porque o #emph[bootstrap] não se calcula em SQL. A auditoria recalculou as métricas de forma independente (diferença ≤ 4,4 × 10#super[−16]).

#strong[Porquê a comparação emparelhada.] O ETS e os modelos com Google Trends só produzem previsões numa parte das linhas. Comparar os MAE da vista entre modelos misturaria amostras diferentes. Por isso, cada modelo é comparado com o sazonal ingénuo nas suas próprias linhas.

#strong[Referência no sazonal ingénuo (B0).] No período de 2019 (#ref(<tab-7-13>)), o MASE é inferior a 1 em todos os tipos: o sazonal ingénuo de 2019 errou menos do que o seu erro médio histórico. O viés positivo indica que, em média, a intensidade de 2019 foi mais baixa do que a de 2018 nas mesmas semanas.

#figure(kind: table, caption: [Sazonal ingénuo puro, origens de 2019 (h = 1 / 4 / 8)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Tipo], [MAE (log)], [MASE], [WAPE], [Viés],),
    table.hline(),
    [Categoria], [0,424 / 0,420 / 0,426], [0,90 / 0,90 / 0,92], [0,455 / 0,448 / 0,448], [+0,13 / +0,11 / +0,10],
    [Cor], [0,285 / 0,284 / 0,289], [0,87 / 0,87 / 0,90], [0,301 / 0,297 / 0,300], [+0,05 / +0,04 / +0,04],
    [Tecido], [0,418 / 0,420 / 0,425], [0,96 / 0,98 / 0,99], [0,418 / 0,420 / 0,424], [+0,08 / +0,09 / +0,09],
  )]

] <tab-7-13>
=== Validade da avaliação
#figure(kind: table, caption: [O que não é validação independente])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Escolha], [Como foi feita], [Consequência],),
    table.hline(),
    [Sinais (momentum, aceleração), referência e conjunto de modelos], [análise exploratória #strong[com as mesmas origens de 2019]], [os ganhos de 2019 são otimistas],
    [Janela D+14 da deteção por produto], [escolhida depois de ver, nos mesmos cortes, que 7 dias não davam ganho], [as métricas por produto herdam esta limitação],
    [Inicialização do ETS], [comparada nos dados de 2019 antes de ser fixada], [ambas as variantes perdem a 4 e 8 semanas, por isso a conclusão negativa não depende da escolha],
    [Data de lançamento (+7 dias)], [fixada por disponibilidade da informação; a alternativa +0 dias foi avaliada nos mesmos cortes, como sensibilidade], [a escolha não se baseou no desempenho (I52)],
    [Escala log, ε = 0,05, ≥ 30 pares, par ativo], [definidos #emph[a priori]], [sem escolha pelo teste],
  )]

] <tab-7-14>
O dataset não tem um ano completo posterior a 2019 que permita uma validação independente. As únicas origens fora da análise exploratória (2019-12-23 a 2020-02) são poucas e foram desfavoráveis ao momentum. A deteção por produto tem só 4 cortes trimestrais e não tem intervalos de confiança.

=== Precisão de ordenação (0,53) e precisão dos alertas (37,5%)
Os dois números aparecem lado a lado no dashboard 2 e medem coisas diferentes (auditoria da Fase 8, §2.8). Para o M2:

#figure(kind: table, caption: [Duas métricas de precisão do M2])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([], [Precisão top-10% (ordenação): #strong[0,530]], [Precisão dos alertas: #strong[37,5%]],),
    table.hline(),
    [Pergunta], [Dos 10% de produtos com maior previsão #strong[na coorte de teste], quantos ficaram nos 10% com mais vendas reais?], [Dos produtos #strong[com alerta], quantos ficaram nos 10% com mais vendas reais?],
    [Produtos marcados], [sempre 10% de cada coorte (190 no total)], [previsão ≥ percentil 90 #strong[das previsões do treino]: 334 alertas (333 com valor real), 17,7% dos produtos],
    [Conhecido no momento da previsão?], [#strong[Não]: exige as previsões de toda a coorte (avaliação #emph[a posteriori])], [#strong[Sim]: é o alerta que pode ser emitido aos 14 dias],
    [Agregação], [média dos 4 cortes], [proporção global dos alertas],
    [Por corte], [0,444 / 0,642 / 0,592 / 0,441], [0,386 / 0,315 / 0,574 / 0,320],
    [Para que serve], [avaliar a capacidade do modelo de ordenar produtos], [medir o desempenho do alerta operacional],
  )]

] <tab-7-15>
O alerta acerta menos porque o limiar vem do treino e as coortes de 2019 venderam mais do que o histórico. Por isso, marca entre 11% e 28% dos produtos de cada corte, em vez de 10%. Mais produtos marcados descem a precisão, mas sobem a cobertura: os alertas apanham #strong[65,8%] dos produtos que ficaram no top-10% real (125 de 190). Ao acaso, a precisão seria de 10%. As duas métricas superam claramente esse valor, mas não são intercambiáveis. No relatório e nos dashboards, a precisão dos alertas aparece sempre ao lado da percentagem de produtos sinalizados e da cobertura.

== Google Trends: hipótese testada e resultado negativo
<sec-7-6>
#strong[Hipótese.] O interesse de pesquisa por uma categoria, cor ou tecido antecipa a procura desse atributo.

#strong[Como foi testada.] O Google Trends entrou como variável:

- na deteção precoce (M1 e M3), com o nível e a variação homóloga dos três atributos do produto, só de semanas terminadas;
- na previsão por atributo (`A_GT` e `A_MOMENTUM_GT`), com o interesse homólogo da semana #emph[t] − 7.

As variantes foram avaliadas com as mesmas regras e nas mesmas linhas que os outros modelos.

#strong[Resultado.]

#figure(kind: table, caption: [Efeito do Google Trends])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Tarefa], [Comparação], [Resultado],),
    table.hline(),
    [Deteção precoce], [M1 vs M0], [WAPE melhor (0,466 vs 0,482); Spearman e top-10% piores],
    [Deteção precoce], [M3 vs M2], [pior em média nas três métricas],
    [Previsão por atributo], [Google Trends vs sazonal ingénuo], [pior em 8 dos 9 casos; em 7, o IC exclui o 0],
    [Previsão por atributo], [momentum + Google Trends vs momentum], [ganho máximo de 0,001; piora a cor a 4 e 8 semanas],
  )]

] <tab-7-16>
#strong[Conclusão: o Google Trends não demonstrou utilidade preditiva] neste conjunto de dados, o que confirma a análise exploratória (testes placebo com efeito nulo). Há várias razões possíveis, que não foi possível separar:

- o índice é relativo a cada termo e não mede volume;
- a região e a data da recolha são desconhecidas;
- alguns termos são ambíguos;
- a série termina em 2019-12-16.

O índice mantém-se no sistema #strong[só como informação descritiva]: o dashboard 5 mostra-o ao lado da procura, com a indicação explícita de que a utilidade preditiva não foi demonstrada.

== Visualização: Metabase e dashboards
<sec-7-7>
=== Arquitetura e segurança
Os dashboards usam o Metabase v0.58.38, executado no mesmo Docker Compose que as bases de dados. Os metadados do próprio Metabase ficam na base `metabase_app`, no servidor do DW, e o Metabase lê o DW com o papel #strong[`metabase_leitura`] (#ref(<tab-7-17>)).

#figure(kind: table, caption: [Segurança do acesso do Metabase])[

#align(center)[#table(
    columns: 2,
    align: (left,left,),
    table.header([Aspeto], [Configuração],),
    table.hline(),
    [Papel], [sem superutilizador, sem criação de bases nem papéis; sessão só de leitura; limite de 120 s por consulta],
    [Acesso], [`SELECT` em 14 objetos do esquema `dw`: 4 dimensões, 3 factos analíticos, `vw_avaliacao_modelo` e 6 vistas próprias],
    [Sem acesso], [linhas de talão (`fact_compra`), relatório e reposições ao nível do par, lojas, esquemas `raw`, `stg`, `ml` e `ctl`],
    [Vistas para os dashboards (`11_vistas_bi.sql`)], [totais semanais de talões e de relatório #strong[em vistas separadas]\; comparação de modelos com rótulo de validade; qualidade e cargas só agregadas],
    [Aplicação (correções da auditoria)], [partilha pública desligada; utilizadores que não são administradores só veem os dashboards (sem SQL nem descargas); portas publicadas só em `127.0.0.1`],
  )]

] <tab-7-17>
Os testes confirmam 13 tentativas recusadas (ler tabelas proibidas; `INSERT`, `UPDATE`, `DELETE` e `CREATE`), mesmo forçando uma transação de escrita.

#strong[Dashboards como código.] As 47 consultas estão em `database/queries/01–07_*.sql` e a disposição em `src/metabase/dashboards.py`. O script `src/metabase/provisionar.py` cria ou atualiza os dashboards pela API do Metabase, de forma idempotente. Assim, os dashboards recriam-se num ambiente novo e podem ser testados fora do Metabase.

=== Os sete dashboards
Há um dashboard por requisito de suporte à decisão (RSD), como no projeto NextByte. Os requisitos e os perfis são descritos no #ref(<cap-4>). O dashboard 7 e as contas por perfil entraram a 10/11/2026 (decisão D-12, ADR-0020).

- Cada dashboard fica numa coleção própria do Metabase, com os seus cartões.
- Cada perfil tem um grupo e uma conta de demonstração, e só lê as coleções dos seus dashboards (#ref(<tab-4-10>)).

#figure(kind: table, caption: [Dashboards])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([\#], [Requisito], [Perfis principais], [Conteúdo], [Cartões],),
    table.hline(),
    [1], [#strong[RSD1] --- acompanhar a procura por categoria, cor e tecido e detetar subidas ou quedas anómalas], [direção, gestor de categoria], [intensidade semanal, crescimento homólogo e momentum, situação de cada atributo, semanas anómalas], [8],
    [2], [#strong[RSD2] --- identificar aos 14 dias os produtos promissores], [gestor de categoria, planeamento e reposição], [produtos avaliados e em alerta, % sinalizados, precisão dos alertas, cobertura, métricas de ordenação por corte, lista de alertas], [10],
    [3], [#strong[RSD3] --- comparar previsões e valores observados], [planeamento, cientista de dados], [nível atributo (MAE do modelo e do sazonal ingénuo, séries por horizonte) e, em secção separada, nível produto], [6],
    [4], [#strong[RSD4] --- escolher modelos com base na avaliação], [cientista de dados, direção], [ganhos com IC, MASE, tabela emparelhada com conclusão, métricas por produto, quadro \"exploratório vs DW\"], [5],
    [5], [#strong[RSD5] --- comparar procura e interesse de pesquisa (#strong[descritivo])], [marketing], [qualidade da série, intensidade e Google Trends em eixos separados, talões e relatório em gráficos separados], [5],
    [6], [#strong[RSD6] --- confiar nos dados], [engenheiro de dados, analista BI], [data de referência, quarentena por regra, qualidade das séries, cargas, watermarks, limitações dos dados], [9],
    [7], [#strong[RSD7] --- planear a reposição por loja e semana], [planeamento e reposição], [vendas dos talões e reposições por semana, lojas com mais produtos em alerta, variação das vendas face às 4 semanas anteriores, tabela loja × semana (`dw.vw_loja_semana`, sem identificadores de clientes)], [4],
  )]

] <tab-7-18>
Cada dashboard começa por um texto que explica para que serve e os avisos que lhe dizem respeito:

- dashboard 2: a avaliação de 2019 não é independente e não há alertas atuais;
- dashboard 3: os níveis produto e atributo não são comparáveis;
- dashboard 4: as origens de 2019 não são validação independente;
- dashboard 5: a utilidade preditiva do Google Trends não foi demonstrada;
- dashboard 6: o quadro de limitações dos dados;
- dashboard 7: os talões não são o total de vendas da loja, e os produtos em alerta contam só nas semanas a que o alerta se refere.

Os dashboards não mostram valores em euros, preços, mapas nem imagens de produtos: o dataset não tem preços absolutos nem atributos de loja, e as imagens ficaram fora do âmbito (D9). O dashboard 7 identifica as lojas só pelo código.

#strong[Distinções sempre visíveis (#ref(<tab-7-19>)).] Um teste verifica cada uma.

#figure(kind: table, caption: [Distinções nos dashboards])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Distinção], [Como aparece], [Verificação],),
    table.hline(),
    [Talões vs relatório de vendas], [vistas, cartões e gráficos separados], [nenhuma consulta lê as duas fontes],
    [Previsão por produto vs por atributo], [filtros e secções diferentes], [toda a consulta a `fact_previsao` filtra o nível],
    [Horizontes 1, 4 e 8 semanas], [filtro explícito e séries por horizonte], [valores por omissão nos filtros obrigatórios],
    [Resultados exploratórios vs validados no DW], [quadro \"exploratório vs DW\" e coluna de validade], [textos com os avisos obrigatórios],
    [Precisão dos alertas vs precisão de ordenação], [cartões com nomes distintos, % sinalizados e cobertura], [cada uma igual à sua definição],
  )]

] <tab-7-19>
=== Os dashboards no Metabase
As Figuras #ref(<fig-7-3>, supplement: none) a #ref(<fig-7-8>, supplement: none) mostram os seis primeiros dashboards no Metabase do grupo (31/10/2026), com o DW à data de referência 2020-02-24 e os filtros nos valores por omissão. Estão representados 43 cartões (8 + 10 + 6 + 5 + 5 + 9). O dashboard 7 (D-12) ainda não tem figura. As tabelas longas mostram só as primeiras linhas, porque no Metabase têm deslocamento próprio.

#figure(image("../figuras/fig7_3_dashboard1_tendencias.png", height: 19cm), caption: legenda[Dashboard 1: tendências por categoria, cor e tecido][Filtro #emph[Tipo] = categoria. Intensidade semanal dos 6 atributos com mais unidades, crescimento homólogo e momentum, situação de cada atributo na última semana e semanas com alerta.]) <fig-7-3>

#figure(image("../figuras/fig7_4_dashboard2_deteccao.png", height: 19cm), caption: legenda[Dashboard 2: deteção precoce e alertas][Modelo M2. Mostra lado a lado a percentagem de produtos sinalizados (17,7%), a precisão dos alertas (37,5%) e a cobertura (65,8%), e a tabela por corte com a precisão de ordenação.]) <fig-7-4>

#figure(image("../figuras/fig7_5_dashboard3_previsoes.png", height: 19cm), caption: legenda[Dashboard 3: previsões e valores observados][Nível atributo (categoria #emph[long dress], momentum, #emph[h] = 1) e, em secção separada, nível produto (M2). Na tabela de detalhe, a semana-alvo começa 7 dias depois da origem, de acordo com a convenção da #ref(<sec-7-3>).]) <fig-7-5>

#figure(image("../figuras/fig7_6_dashboard4_avaliacao.png", height: 19cm), caption: legenda[Dashboard 4: avaliação e comparação dos modelos][Categoria, origens de 2019. Inclui o aviso de validade, o quadro \"exploratório vs DW\", os ganhos com IC e as métricas da deteção por produto.]) <fig-7-6>

#figure(image("../figuras/fig7_7_dashboard5_google_trends.png", width: 100%), caption: legenda[Dashboard 5: procura e Google Trends (descritivo)][Categoria #emph[long dress]. Aviso de que a utilidade preditiva não foi demonstrada; talões e relatório em gráficos separados.]) <fig-7-7>

#figure(image("../figuras/fig7_8_dashboard6_qualidade.png", width: 100%), caption: legenda[Dashboard 6: qualidade dos dados e quarentena][Data de referência, quarentena por regra, qualidade das séries do Google Trends, estado das cargas, watermarks e limitações dos dados.]) <fig-7-8>

#strong[Como foram obtidas.] O painel do browser da aplicação só captura cerca de 800 px de largura. Por isso, cada dashboard foi desenhado com 1 560 px de largura e capturado em partes de 780 × 1 100 px, à escala 1:1, que depois foram juntas. No gráfico de linhas do dashboard 3, a metade direita foi desenhada 8 px abaixo da esquerda; essa zona foi realinhada na junção. Não foi alterado nenhum valor.

Há duas limitações de apresentação visíveis nas capturas. Os gráficos de barras horizontais agrupam as últimas categorias em \"Outros\", um ponto cosmético já registado na auditoria (B4). O gráfico de intensidade e Google Trends do dashboard 5 usa dois eixos verticais, porque as duas séries têm escalas diferentes (unidades por par e índice de 0 a 100); o título indica-o.

=== Verificação
- Os 43 cartões executam no Metabase do grupo e todos devolvem dados.
- `verificar_fase7` passou 12/12 verificações e os 32 testes da Fase 7 foram aprovados (31/10/2026).
- Os testes de consistência confirmam que os valores dos dashboards são iguais aos do DW: alertas (77 subidas, 115 quedas), produtos e métricas por modelo, tabela de avaliação, totais de talões e de relatório, quarentena, cargas e watermarks.
- Na auditoria, o DW do grupo, consultado através do Metabase, ficou igual ao de desenvolvimento. As únicas diferenças são as do ETS, na 3.ª casa decimal, por diferenças de otimização entre Windows e Linux.

== Limitações da análise
<sec-7-8>
- #strong[Validação de 2019 não independente] e período posterior pequeno e desfavorável ao momentum (7.3, 7.5).
- #strong[Só clientes fidelizados:] as tendências e previsões descrevem a procura dos clientes com cartão, não as vendas totais.
- #strong[Par ativo e data de lançamento aproximados] (I51, I52), com sensibilidade testada.
- #strong[Pouco histórico:] só 2019 tem um ano anterior completo; o #emph[z]-score só existe a partir de junho de 2018; o ETS só se aplica a termos com 2 anos contíguos.
- #strong[Intervalos de confiança aproximados:] o #emph[bootstrap] por blocos não capta toda a dependência entre termos; a deteção por produto não tem intervalos.
- #strong[Momentum] com numerador e denominador de universos diferentes (I72).
- #strong[Sem alertas atuais:] não há lançamentos depois de dezembro de 2019, e o DW termina em 2020-02-24.
- #strong[Google Trends] relativo, de origem incerta e terminado em 2019-12-16.
