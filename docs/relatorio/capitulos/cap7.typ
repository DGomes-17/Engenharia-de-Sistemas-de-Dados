// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap7_visualizacao_analise.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Atualizado com a execução final de 2026-12-10 (auditoria final: P-04 a P-07, D-03, Fases 9 e 10, D-12) e com as
// experiências complementares e os dashboards de 15/12/2026 (P-08 a P-12, P-14 a P-18; RM7, RM9, E28, E29).
#import "../zaza.typ": *
// As tabelas podem mudar de página, mas uma linha nunca se parte entre duas páginas.
#set table.cell(breakable: false)

= Sistema de Visualização e Análise de Dados
<cap-7>
Este capítulo descreve como o sistema transforma os dados integrados no DW (Capítulos #ref(<cap-5>, supplement: none) e #ref(<cap-6>, supplement: none)) em informação de apoio à decisão. Trata de três tarefas analíticas:

- indicadores de tendência por categoria, cor e tecido (#ref(<sec-7-1>));
- deteção precoce de produtos promissores aos 14 dias de vida (#ref(<sec-7-2>));
- previsão da procura por categoria, cor e tecido a 1, 4 e 8 semanas (#ref(<sec-7-3>)).

Seguem-se a prevenção de fuga de informação (#ref(<sec-7-4>)), a avaliação dos modelos (#ref(<sec-7-5>)), a antecedência e a persistência dos alertas (#ref(<sec-7-antecedencia>)), a robustez da deteção num período nunca usado (#ref(<sec-7-robustez>)) e as experiências complementares, pré-registadas e executadas a 14 e 15/12/2026 (#ref(<sec-7-complementares>)). As duas fontes externas foram testadas como sinais preditivos, com resultado negativo: o Google Trends (#ref(<sec-7-6>)) e as reviews da Amazon (#ref(<sec-7-reviews>)). O capítulo termina com os dashboards do Metabase (#ref(<sec-7-7>)), a demonstração da velocidade em micro-lotes (#ref(<sec-7-microlotes>)) e as limitações (#ref(<sec-7-8>)).

Todos os resultados vêm do DW à data de referência 2020-02-24 e do código em `src/analise/` e `src/metabase/`. Os números são os da execução final de 2026-12-10, que já inclui as correções da auditoria final; os anteriores só aparecem quando se compara o antes e o depois. As experiências complementares só leem o DW e não mudam nenhum destes números. Na auditoria interna da Fase 8, os indicadores e as métricas foram recalculados com scripts próprios (`a1`–`a6`), separados do código das fases, mas escritos e executados pela mesma equipa, com apoio de IA. O script `a7` é uma verificação posterior, feita na revisão deste capítulo, que acrescenta um teste anti-fuga ao período-alvo (#ref(<sec-7-4>)). O código não é reproduzido: os ficheiros são indicados para consulta.

#strong[Quatro avisos atravessam o capítulo:]

+ #strong[As origens de 2019 não são validação independente.] Os sinais, a janela D+14 e o conjunto de modelos foram escolhidos na análise exploratória com essas mesmas origens. Escolhas feitas depois de ver os dados tornam os resultados otimistas, mesmo sem procurar de propósito o melhor resultado (Gelman & Loken, 2014). Os cortes de 2018, nunca usados, são a verificação mais limpa que o dataset permite: confirmam o ganho dos talões, mas não a vantagem do modelo sobre uma regra simples no top-10% (#ref(<sec-7-robustez>)). Na previsão por atributo, o ganho do momentum medido em 2019 não se repete no 2.º semestre de 2018 (P-09, #ref(<sec-7-3>)).
+ #strong[A precisão de ordenação (0,506) e a precisão dos alertas (33,1%) são métricas diferentes], calculadas sobre conjuntos diferentes (#ref(<sec-7-5>)).
+ #strong[Nem o Google Trends nem as reviews da Amazon demonstraram utilidade preditiva.] Ficam no sistema só como informação descritiva (#ref(<sec-7-6>), #ref(<sec-7-reviews>)).
+ #strong[Os números da deteção desceram face à versão de 31/10/2026.] A auditoria final corrigiu duas fontes de otimismo: a codificação e o limiar dos alertas dentro da amostra (H-02) e a escala do Google Trends (ADR-0021). As regras de leitura foram registadas antes de correr (#ref(<sec-7-2>)).

#caixa[
#strong[Como ler os números.] As métricas estão definidas na #ref(<tab-7-12>) e, com fórmulas, da #ref(<eq-mae>) à #ref(<eq-lift>).

- #strong[Ganho por atributo:] 1 − MAE do modelo ÷ MAE do sazonal ingénuo, nas mesmas linhas. Um ganho de +0,121 é um MAE 12,1% menor do que o do sazonal ingénuo. O MAE está em escala logarítmica e, para erros pequenos, lê-se como um erro relativo (#ref(<sec-9-2>), «Escala da avaliação»).
- #strong[Deteção por produto:] uma WAPE de 0,426 quer dizer que os erros absolutos somam 42,6% das unidades reais. A precisão no top-10% compara-se com 10%, o valor ao acaso.
- #strong[Intervalos:] \[a; b\] é um IC de 95% por #emph[bootstrap]. Se exclui o 0, a diferença não se explica só pela variação entre semanas reamostradas; não quer dizer que se repita noutro ano.
- #strong[Previsões:] cada previsão é um só valor, sem intervalo (a P-12 mediu à parte um intervalo para o M2, #ref(<sec-7-complementares>)). Os modelos aprendem em escala logarítmica, e o valor retransformado aproxima a mediana, não a média, e só se o erro em log for simétrico (#ref(<sec-9-2>), «Escala da avaliação»).
- #strong[Confirmatório ou descritivo:] só as leituras com regra registada antes de correr são confirmatórias (#ref(<tab-7-leituras>)); os outros números e IC são descritivos.
]

=== Arquitetura analítica
A #ref(<fig-7-1>) mostra o fluxo. A análise lê apenas os factos do DW e escreve em dois sítios:

- #strong[esquema `ml`]: tabelas de trabalho regeneráveis (painel, variáveis, tabelas de avaliação e das experiências);
- #strong[esquema `dw`]: os factos analíticos publicados, `fact_tendencia_atributo` e `fact_previsao`, e as vistas `vw_avaliacao_modelo`, `vw_comparacao_modelos` (esta sobre `ml.comparacao_atributo`) e `vw_monitorizacao_modelo` (as janelas da monitorização retrospetiva, #ref(<sec-7-7>)), que o Metabase lê.

#figure(image("../figuras/fig7_1_fluxo_analitico.png", width: 100%), caption: legenda(sep: [. ])[Fluxo analítico][As quatro etapas de `src/main_analise.py` escrevem no esquema `dw` (publicado e lido pelo Metabase) e no esquema `ml` (trabalho; o Metabase só lê `ml.comparacao_atributo`, pela vista `dw.vw_comparacao_modelos`). As duas experiências isoladas só escrevem em `ml`. Os micro-lotes repetem o ETL e as etapas numa base de demonstração (#ref(<sec-7-microlotes>)).]) <fig-7-1>

A análise é orquestrada por `src/main_analise.py`, com as etapas `tendencias`, `deteccao`, `sensibilidade` e `previsao`. Segue o mesmo padrão de controlo do ETL:

- cada etapa corre numa transação e fica registada em `ctl.execucao`\;
- o watermark `analise.<etapa>` guarda a data de referência;
- a etapa é recusada se as fontes não estiverem carregadas até essa data, se a referência recuar, ou, na previsão, se os indicadores não tiverem sido calculados à mesma data;
- os modelos são determinísticos (`random_state = 0`) e os factos só são reescritos quando um valor muda, por isso repetir uma etapa não altera os resultados.

Duas experiências correm à parte, depois da análise: `experiencia_robustez` (#ref(<sec-7-robustez>)) e `experiencia_reviews` (#ref(<sec-7-reviews>)). São isoladas de propósito: escrevem só em tabelas `ml` próprias e não mudam os factos, os alertas nem os dashboards. Assim, testar uma pergunta nova não altera os resultados que os utilizadores já veem. As experiências complementares (#ref(<sec-7-complementares>)) vão mais longe: só leem o DW e gravam CSV, sem escrever em nenhuma base.

#strong[Fonte das unidades.] Todos os indicadores, variáveis e alvos usam apenas os #strong[talões de clientes fidelizados] (`dw.fact_compra`), sem os três clientes anómalos (Q05). O relatório de vendas não é lido em nenhum passo analítico, porque cobre só um subconjunto selecionado de pares (C1) e as duas fontes nunca se somam (#ref(<cap-5>)). Por isso, os resultados descrevem a procura dos clientes com cartão de fidelização e não as vendas totais da empresa.

== Indicadores de tendência por atributo
<sec-7-1>
=== Denominador: pares ativos
Somar talões por atributo misturaria a procura com o tamanho do sortido: uma cor com mais produtos em loja vende mais sem estar «em tendência». Para separar os dois efeitos, o sistema constrói um painel #strong[par produto × loja × semana] (`ml.painel_par_semana`, 4~521~954 linhas à data de referência). Um par está #strong[ativo] nas 12 semanas a partir da segunda-feira seguinte à sua 1.ª reposição (decisão I51). O painel guarda as unidades dos talões de cada semana ativa, incluindo as semanas sem vendas, e serve de denominador das intensidades.

Esta janela é uma aproximação. Cobre cerca de 70% das unidades dos talões; o restante corresponde a vendas tardias ou a pares nunca repostos, que continuam em `fact_compra`. A sensibilidade a outras definições (desfasamento de 0, 7 ou 14 dias; 8, 12 ou 16 semanas) foi testada: a correlação da intensidade com a definição base fica entre 0,84 e 1, e é de pelo menos 0,95 com 12 semanas. A definição foi fixada antes deste teste e não foi escolhida por ele.

=== Indicadores
O facto `dw.fact_tendencia_atributo` tem uma linha por #strong[atributo × semana]. A linha da semana #emph[s] só usa informação disponível no fim dessa semana (#ref(<tab-7-1>)).

#figure(kind: table, caption: [Indicadores de tendência])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Indicador], [Definição], [Requisito do enunciado],),
    table.hline(),
    [Intensidade], [unidades dos talões dos pares ativos ÷ pares ativos, só com ≥ 30 pares (cobertura suficiente); #ref(<eq-intensidade>)], [nível de procura comparável ao longo do tempo],
    [Crescimento homólogo], [log da intensidade face à da mesma semana do ano anterior; é também o resíduo do sazonal ingénuo; #ref(<eq-crescimento>)], [crescimento],
    [Momentum a 14 dias], [talões dos últimos 14 dias por par ativo, em log, face aos mesmos 14 dias do ano anterior; #ref(<eq-taxa>) e #ref(<eq-momentum>)], [crescimento de curto prazo],
    [Aceleração a 7 dias], [momentum a 7 dias menos o da semana anterior; #ref(<eq-aceleracao>)], [aceleração],
    [#emph[z]-score robusto], [resíduo face à mediana e ao MAD das 52 semanas anteriores (mínimo 26); #ref(<eq-zscore>)], [situações extraordinárias],
    [Alerta], [|#emph[z]| ≥ 3 → queda ou subida anómala; #ref(<eq-alerta>)], [situações extraordinárias],
    [Interesse homólogo no Google Trends], [média de 4 semanas do índice menos a do ano anterior], [#strong[só descritivo] (#ref(<sec-7-6>))],
  )]

] <tab-7-1>
#strong[Definições.] Na semana $s$ (segunda-feira) de um atributo, $U_s$ são as unidades dos talões dos pares ativos, $P_s$ o número de pares ativos e $epsilon = #dec("0,05")$ (`src/analise/indicadores.py`). Antes de cada equação está a pergunta a que o indicador responde.

#emph[Quanto vende, em média, cada par produto × loja à venda?] A intensidade separa a procura do tamanho do sortido:
$ i_s = U_s / P_s, quad "só com" P_s >= 30. $ <eq-intensidade>

#emph[Vende-se mais do que na mesma semana do ano anterior?] A comparação com o ano anterior retira a sazonalidade da moda:
$ g_s = ln(i_s + epsilon) - ln(i_(s-52) + epsilon). $ <eq-crescimento>
Como é uma diferença de logs, lê-se em percentagem com $e^(g_s) - 1$: $g_s = #dec("0,1")$ é uma subida de cerca de 10,5% em $i_s + epsilon$.

#emph[E nos últimos dias, a procura cresce face ao ano anterior?] O momentum usa os talões diários. Para uma janela de $d$ dias que termina no instante $f$ (exclusive), a taxa é
$ tau_d (f) = ln(T_([f-d, f)) / (overline(P)_d (f)) + epsilon), $ <eq-taxa>
onde $T_([f-d, f))$ são os talões de todos os pares do atributo nesses dias (limitação I72, abaixo) e $overline(P)_d (f)$ é a média dos pares ativos nas $d slash 7$ semanas da janela, que tem de ser pelo menos 30. Com $t_s = s + 7$ dias, o fim da semana $s$,
$ m_s^((d)) = tau_d (t_s) - tau_d (t_s - 364), quad d in {7, 14}. $ <eq-momentum>
O indicador publicado é o de 14 dias; o de 7 dias só entra na aceleração. Ao contrário de $g_s$, o momentum soma duas semanas e conta os talões de todos os pares, por isso os dois podem divergir.

#emph[Esse crescimento está a acelerar ou a travar?]
$ a_s = m_s^((7)) - m_(s-1)^((7)). $ <eq-aceleracao>

#emph[Este crescimento é invulgar para este atributo?] Seja $H_s$ o conjunto dos valores de $g$ nas 52 semanas anteriores a $s$, sem a própria semana e sem os valores em falta. Se $H_s$ tem pelo menos 26 valores e $"MAD"_s > 0$,
$ z_s = (g_s - tilde(g)_s) / (#dec("1,4826") dot "MAD"_s), quad tilde(g)_s = op("med")(H_s), quad "MAD"_s = op("med")_(g in H_s) |g - tilde(g)_s|, $ <eq-zscore>
e o alerta da semana é
$ "alerta"_s = cases("subida anómala" & "se" z_s >= 3, "queda anómala" & "se" z_s <= -3, "normal" & "nos outros casos".) $ <eq-alerta>

#strong[Exemplo: uma linha de `dw.fact_tendencia_atributo`.] Para o exemplo não ser escolhido a dedo, a regra foi escrita antes de ver os valores: a categoria com mais unidades dos talões dos pares ativos em todo o período (a ordem do gráfico de intensidade do dashboard 1) e a sua última semana com alerta. Dá a categoria #emph[long sleeve] na semana de 2020-01-27 (consulta em `docs/relatorio/figuras/cap7_exemplo_indicadores.sql`):

- #strong[Intensidade:] 2~730 unidades em 6~675 pares ativos dão $i_s = #dec("0,4090")$; na mesma semana de 2019, $i_(s-52) = #dec("0,2483")$ (#ref(<eq-intensidade>)).
- #strong[Crescimento homólogo:] $g_s = ln(#dec("0,4590") slash #dec("0,2983")) = #dec("0,431")$, isto é, $i_s + epsilon$ subiu 53,9% (#ref(<eq-crescimento>)). Sem o $epsilon$, a intensidade subiu 64,7%: com intensidades desta ordem, o $epsilon$ não é desprezável e aproxima o crescimento de 0.
- #strong[#emph[z]-score:] nas 52 semanas anteriores, $tilde(g)_s = -#dec("0,028")$ e $#dec("1,4826") dot "MAD"_s = #dec("0,145")$, por isso $z_s = (#dec("0,431") + #dec("0,028")) slash #dec("0,145") = #dec("3,17")$ (#ref(<eq-zscore>)). A consulta recalcula a mediana e o MAD em SQL e obtém o $z$ guardado no facto.
- #strong[Alerta:] como $z_s >= 3$, é uma subida anómala (#ref(<eq-alerta>)). O alerta não vem do tamanho da subida, mas de ela ser grande face à variação habitual da categoria: a mesma subida, com semanas anteriores mais variáveis, daria um $z$ menor.
- #strong[Curto prazo:] nessa semana, $m_s^((14)) = #dec("0,404")$ e $a_s = #dec("0,475")$. As 4 semanas seguintes ainda não tinham terminado à data de referência, por isso este alerta não conta na persistência (#ref(<sec-7-antecedencia>)).

#strong[Porquê estes parâmetros.] Nenhum valor da #ref(<tab-7-1>) saiu de uma comparação com alternativas. O ε e o mínimo de 30 pares vêm da análise exploratória; o #emph[z]-score robusto vem da proposta técnica, que admitia também o resíduo de uma decomposição sazonal STL; a janela de 52 semanas e o limiar 3 foram fixados na implementação (I50). Os pontos seguintes dizem porque os valores são razoáveis, não como foram escolhidos:

- #strong[Escala log:] a diferença de logs mede o crescimento relativo, por isso uma subida relativa igual pesa o mesmo num atributo pequeno e num grande.
- #strong[ε = 0,05:] evita log(0) nas semanas sem vendas.
- #strong[Pelo menos 30 pares:] com menos, a intensidade dependeria de poucos produtos.
- #strong[Mediana e 1,4826 × MAD:] ao contrário da média e do desvio-padrão, a mediana e o MAD não são arrastados pelos picos que se quer detetar. A constante 1,4826 torna o MAD consistente com o desvio-padrão sob normalidade (Leys et al., 2013), por isso o #emph[z] lê-se na escala de um #emph[z] clássico.
- #strong[52 semanas, mínimo 26:] a linha de base cobre um ciclo anual e não inclui a própria semana, por isso um pico não alarga a sua própria escala. Com o mínimo de 26, o #emph[z] pode começar meio ano mais cedo.
- #strong[|#emph[z]| ≥ 3:] adota o critério de Leys et al. (2013), mediana ± #emph[k] MAD, com um #emph[k] mais exigente do que os 2,5 que os autores sugerem por omissão; no artigo, 3 aparece como «muito conservador». Há menos alertas a rever, em troca de menos sensibilidade. O artigo trata valores atípicos numa amostra, e aqui o critério aplica-se aos resíduos de uma série. O limiar também não é uma probabilidade de falso alarme, porque a distribuição dos resíduos não foi modelada.

As alternativas foram reconstruídas depois, no ADR-0023, e nenhuma foi testada: crescimento semana a semana (mistura a estação com a tendência), resíduo de STL (para não usar o futuro, teria de ser reajustada todas as semanas), #emph[z]-score clássico (arrastado pelos próprios picos), cartas CUSUM ou EWMA (mais parâmetros a afinar) e Isolation Forest (pontuação sem limiar natural, difícil de explicar).

#strong[Aceleração e aceleração forte.] A aceleração a 7 dias (`aceleracao_7d`) é um indicador do atributo. A `aceleracao_forte` é outra coisa: a classe do alerta por produto da deteção precoce (#ref(<sec-7-2>)), dada pela previsão aos 14 dias acima do percentil 90, sem usar este indicador. A variável «aceleração» do produto (#ref(<tab-7-3>)) também é diferente: compara os talões de D8–14 com os de D1–7.

#strong[Limitação do momentum (I72).] O numerador do momentum inclui os talões de #strong[todos] os pares do atributo, também os que já saíram da janela ativa, enquanto o denominador só conta os pares ativos. Não é, portanto, uma intensidade «por par ativo» em sentido estrito. Esta é a definição da análise exploratória, que foi mantida para não alterar resultados já validados. Como a comparação é homóloga, o efeito anula-se em parte. A auditoria da Fase 8 (B1) corrigiu a descrição na documentação e no dashboard 1; os cálculos não mudaram.

=== Resultados
#figure(kind: table, caption: [Indicadores à data de referência 2020-02-24])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([], [Categorias], [Cores], [Tecidos], [Total],),
    table.hline(),
    [Linhas (atributo × semana, 2016-12-05 a 2020-02-17)], [4~282], [1~655], [7~748], [13~685],
    [Com intensidade (≥ 30 pares)], [3~576], [1~603], [5~064], [10~243],
    [Alertas de queda / subida], [36 / 31], [25 / 15], [54 / 31], [115 / 77],
  )]

] <tab-7-2>
#strong[Início das séries.] Cada indicador precisa de histórico, por isso as séries começam em datas diferentes:

- a intensidade existe desde 2016-12-05;
- o crescimento homólogo precisa da mesma semana do ano anterior e começa em 2017-12-04;
- o #emph[z]-score precisa de pelo menos 26 resíduos anteriores e começa em #strong[2018-06-04]\;
- o primeiro alerta é de #strong[2018-06-11].

Há alertas em 192 das 3~775 semanas com #emph[z]-score (5,1%): 53 de 1~116 em 2018 (4,7%), 121 de 2~357 em 2019 (5,1%) e 18 de 302 nas semanas de 2020 até fevereiro (6,0%). Estas percentagens descrevem o que foi observado. Não foram comparadas com uma taxa teórica, porque a distribuição dos resíduos não foi modelada. Se os alertas assinalam mudanças que se mantêm, ou só ruído, é avaliado na #ref(<sec-7-antecedencia>).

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
    [Variáveis], [atributos; mês; lojas abastecidas e stock reposto; talões de D1–7 e D8–14; lojas com venda; aceleração; venda por loja e sobre o stock; Google Trends dos 3 atributos (só M1 e M3), reescalado em cada origem ao máximo das semanas já terminadas (ADR-0021)],
    [Codificação dos atributos], [média de log1p(alvo) por categoria, cor e tecido; no treino, fora da dobra (5 dobras, semente 0); no teste, a média de todo o treino (H-02)],
    [Controlo], [`data_max_informacao` \< origem, verificado por um `CHECK` na tabela],
    [Excluído (C1)], [preço, `release_date`, descontos e pertença ao relatório de vendas, que só existem para o subconjunto selecionado],
  )]

] <tab-7-3>
#figure(kind: table, caption: legenda[Modelos de deteção precoce][(HistGradientBoosting, alvo em `log1p`, 300 iterações, taxa 0,05)])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Código], [Modelo], [Variáveis],),
    table.hline(),
    [`P_INGENUO_CAT`], [ingénuo], [média de log1p(unidades) da categoria no treino, retransformada com expm1],
    [`P_M0`], [M0], [atributos, mês e distribuição decidida pela empresa até ao dia 14 (lojas abastecidas, stock reposto)],
    [`P_M1_GT`], [M1], [M0 + Google Trends],
    [`P_M2_TALOES`], [M2], [M0 + talões dos primeiros 14 dias],
    [`P_M3_TALOES_GT`], [M3], [M2 + Google Trends],
  )]

] <tab-7-4>
A tarefa, o modelo, os hiperparâmetros, o alvo em log1p e a codificação dos atributos, com as alternativas e o que ficou por testar, estão na #ref(<tab-7-decisoes>).

#strong[O que o M0 já sabe e o que o alvo mede.] O M0 já usa a distribuição decidida pela empresa até ao dia 14: as lojas abastecidas e as unidades repostas nas semanas terminadas antes da origem (`variaveis_d14` em `src/analise/variaveis.py`; `BASE` em `src/analise/deteccao_precoce.py`). O M2 acrescenta-lhe as vendas dos talões dos dias 1 a 14, e o seu ganho mede o valor desse sinal face à distribuição já decidida, não face a tudo o que a empresa sabia: nas lojas, a empresa via também as vendas aos clientes sem cartão. O alvo, por sua vez, inclui o efeito das reposições feitas depois do dia 14, que nenhuma variável conhece (4~192 unidades no produto 3929 e 1 no 5116, #ref(<tab-1-6>)). Por isso, o alerta prevê as vendas dada a reposição habitual da empresa, e não a procura intrínseca do produto; em produção, o próprio alerta influenciaria a reposição (#ref(<tab-9-pressupostos>)).

#strong[Origem móvel.] A avaliação segue a origem móvel das séries temporais (Hyndman & Athanasopoulos, 2021): cada modelo é reajustado em cada corte, só com o que já era conhecido nesse corte. Avaliar em várias origens, com o modelo reajustado em cada uma, é mais fiável do que avaliar a partir de uma só origem fixa (Tashman, 2000). Em cada corte trimestral de 2019 (janeiro, abril, julho e outubro):

- o treino usa só produtos cujo alvo já terminou antes do corte;
- o teste usa os produtos lançados nos três meses seguintes: 537, 524, 486 e 338 produtos com alvo conhecido, mais 2 lançados em dezembro de 2019 cujo alvo termina depois de 2020-02-23 (1~887 no total);
- a codificação dos atributos e o limiar do alerta usam apenas o treino e saem de previsões fora da dobra (H-02, abaixo).

=== Resultados
// Viés da tabela seguinte e números dos dois últimos pontos depois dela: docs/relatorio/figuras/cap7_vies_deteccao.sql, sobre o DW da execução final.
#figure(kind: table, caption: legenda[Deteção precoce: médias dos 4 cortes de 2019][(5 modelos × 1~887 produtos = 9~435 previsões em `dw.fact_previsao`; execução final de 2026-12-10). O sMAPE e o RMSE estão nas unidades dos talões de D+14 a D+83 (D-09). O viés é (Σŷ − Σy) / Σy em cada corte: negativo quando o modelo prevê menos unidades do que as vendidas (vista `dw.vw_avaliacao_modelo`).])[

#align(center)[#table(
    columns: 7,
    align: (left,left,left,left,left,left,left,),
    table.header([Modelo], [WAPE ↓], [Viés (ideal: 0)], [Spearman ↑], [Precisão top-10% (ordenação) ↑], [sMAPE ↓], [RMSE ↓],),
    table.hline(),
    [Ingénuo (média da categoria)], [0,602], [−0,443], [0,191], [0,182], [0,693], [346,6],
    [M0 --- lançamento], [0,490], [−0,014], [0,552], [0,386], [0,535], [270,9],
    [M1 --- + Google Trends], [0,472], [−0,057], [0,550], [0,363], [0,523], [274,1],
    [#strong[M2 --- + talões D1–14]], [#strong[0,426]], [−0,044], [#strong[0,649]], [#strong[0,506]], [#strong[0,493]], [#strong[242,8]],
    [M3 --- + talões + Google Trends], [0,431], [−0,058], [0,647], [0,481], [0,499], [247,7],
  )]

] <tab-7-5>
- #strong[Os talões dos primeiros 14 dias são o sinal útil.] O M2 melhora o M0 na WAPE e no Spearman nos 4 cortes, e no top-10% em 3 (no corte de outubro empatam). A WAPE desce 13% (0,490 → 0,426), a correlação de Spearman passa de 0,55 para 0,65 e a precisão no top-10% de 0,39 para 0,51. A diferença na WAPE é −0,064, com IC de 95% \[−0,097; −0,041\] (#ref(<sec-7-robustez>)).
- #strong[O Google Trends não acrescenta de forma consistente:] o M1 melhora a WAPE do M0, mas não a ordenação; o M3 é pior do que o M2 em média nas três métricas (#ref(<sec-7-6>)).
- #strong[O sMAPE e o RMSE seguem a WAPE:] o M2 é o melhor nas cinco métricas de erro e de ordenação. A exceção é o par M0 e M1, que o RMSE inverte (274,1 contra 270,9): o Google Trends reduz o erro típico, mas aumenta alguns erros grandes.
- #strong[Os modelos preveem, em média, um pouco menos do que se vendeu:] o viés é de −1% no M0 e de −4% a −6% no M1 a M3. O sinal é o esperado: o expm1 de uma previsão em log1p, sem correção, aproxima a mediana, que fica abaixo da média quando as vendas são assimétricas à direita (#ref(<tab-7-decisoes>)\; #ref(<sec-9-2>), «Escala da avaliação»). Mas a média dos 4 cortes junta sinais contrários: no M2, +18% em janeiro, −15% em abril, −20% em julho e −1% em outubro. O nível das coortes de teste varia no mesmo sentido: a média das unidades da categoria no treino, aplicada aos produtos de teste, prevê 11% a mais em janeiro e 18% a 38% a menos nos outros três cortes. É uma medida descritiva; a parte de cada causa no viés dos modelos não foi separada.
- #strong[Todos os modelos superam o ingénuo da categoria, mas este é uma referência fraca, e não por causa do viés.] O ingénuo retransforma a média de log1p(unidades) da categoria: um valor do tipo mediana, daí o viés de −44%. Com a média das unidades no lugar da média em log (a mesma medida descritiva), o viés passa a −17% e a WAPE desce para 0,538, ainda pior do que a de todos os modelos. A fraqueza está em dar o mesmo valor a todos os produtos da categoria, ignorando a informação dentro dela (Spearman 0,191); corrigir o viés não muda a ordem dos produtos. As referências exigentes são a regra sem modelo e a log-linear sobre os talões D1–14 (#ref(<sec-7-robustez>)).

Face à análise exploratória, o M0 perdeu (WAPE 0,449 → 0,482 na versão de 31/10/2026, 0,490 depois da correção H-02), sobretudo por já não usar o preço, e o M2 ficou próximo (0,396 → 0,426), com a precisão no top-10% até a subir (0,47 → 0,51). Mudaram a data de lançamento, o universo de produtos e a disponibilidade do Google Trends (só semanas terminadas), mas a conclusão manteve-se.

=== Correções da auditoria final (P-04 e P-05)
A auditoria final (10/12/2026) encontrou duas fontes de otimismo nos modelos por produto. As correções e as #strong[regras de leitura] foram registadas em `docs/ideias.md` (P-04 a P-07) #strong[antes] de qualquer reexecução, e a data do commit serve de prova. Assim, a conclusão a escrever ficou decidida antes de se verem os números. É a lógica do pré-registo, que separa as leituras confirmatórias das exploratórias (Nosek et al., 2018). Este foi interno (um commit do repositório, não um registo público) e feito com dados já vistos na análise exploratória, por isso vale menos do que um registo público anterior aos dados. Correram duas execuções: uma só com a correção do Google Trends, para isolar o seu efeito, e a final, com todas (#ref(<tab-7-correcoes>)).

#figure(kind: table, caption: legenda[Deteção precoce antes e depois das correções][(médias dos 4 cortes de 2019; top-10%: precisão no top-10%)])[
#show: cabecalho-duplo
#align(center)[#table(
    columns: 10,
    align: left,
    table.header(
      table.cell(rowspan: 2)[Modelo], table.cell(colspan: 3)[Antes (versão de 31/10/2026)],
      table.cell(colspan: 3)[Só a escala do Google Trends (P-04)], table.cell(colspan: 3)[Final (P-04 e P-05)],
      [WAPE], [Spearman], [Top-10%], [WAPE], [Spearman], [Top-10%], [WAPE], [Spearman], [Top-10%],
    ),
    table.hline(),
    [Ingénuo], [0,602], [0,191], [0,182], table.cell(colspan: 3)[igual, bit a bit], table.cell(colspan: 3)[igual],
    [M0], [0,482], [0,564], [0,394], table.cell(colspan: 3)[igual, bit a bit], [0,490], [0,552], [0,386],
    [M1], [0,466], [0,550], [0,355], [0,460], [0,556], [0,363], [0,472], [0,550], [0,363],
    [M2], [0,412], [0,657], [0,530], table.cell(colspan: 3)[igual, bit a bit], [0,426], [0,649], [0,506],
    [M3], [0,417], [0,654], [0,504], [0,430], [0,649], [0,459], [0,431], [0,647], [0,481],
  )]

] <tab-7-correcoes>
#strong[Escala do Google Trends (P-04, ADR-0021).] O índice de cada termo vem normalizado a 100 no máximo da janela descarregada, que vai até dezembro de 2019. Um valor de 2017 já trazia, assim, informação sobre o pico futuro do termo: em 24 dos 96 termos, o 100 cai depois de 2019-01-07. A correção reescala, em cada origem, cada termo ao máximo das semanas já terminadas, o que equivale a uma descarga feita nesse dia. Na execução só com esta correção, o M0, o M2 e o ingénuo deram previsões, percentis e classes de alerta iguais bit a bit, porque não usam o Google Trends; só o M1 e o M3 mudaram. A escala com o futuro favorecia o M3 (top-10% 0,504 → 0,459). A previsão por atributo também não mudou, e a #ref(<sec-7-4>) explica porquê.

#strong[Codificação e limiar fora da dobra (P-05, achado H-02).] Duas peças do modelo usavam o próprio alvo dos produtos do treino:

- a codificação de categoria, cor e tecido pela média do alvo incluía o alvo de cada produto do treino;
- o limiar dos alertas (percentil 90) saía de previsões do treino feitas por um modelo que já tinha visto esses produtos.

As duas tornam o treino mais fácil do que um produto novo, por isso as métricas e os alertas eram otimistas. A primeira é um caso conhecido de fuga do alvo: na codificação pela média do alvo (Micci-Barreca, 2001), a variável de cada produto do treino traz o seu próprio alvo, e a relação que o modelo aprende com ela não se repete num produto novo (Prokhorenkova et al., 2018). A correção parte o treino em 5 dobras (semente 0): cada produto do treino recebe a codificação e a previsão de modelos que não o viram. É a ideia geral que os mesmos autores descrevem: calcular a estatística de cada exemplo sem o seu alvo. Não é perfeita: num valor com poucos produtos, as 5 dobras aproximam-se de deixar de fora só o próprio produto, que os autores mostram não chegar; a alternativa deles, as estatísticas ordenadas do CatBoost, não foi testada. As métricas desceram (no M2: WAPE 0,412 → 0,426; top-10% 0,530 → 0,506; precisão dos alertas 37,5% → 33,1%; antecedência 17 → 14 dias). Desceram porque os números de antes eram otimistas, não porque o modelo piorou. A alternativa de separar no tempo um conjunto de validação foi rejeitada: tirava ao treino os produtos mais recentes, que são os mais informativos (ADR-0010).

#strong[Regra pré-registada (P-05).] A afirmação principal, «as compras dos clientes fidelizados nos primeiros 14 dias melhoram a deteção», mantinha-se se a WAPE do M2 fosse menor do que a do M0 em pelo menos 3 dos 4 cortes de 2019 #strong[e] o IC de 95% da diferença excluísse 0. Resultado: menor nos 4 cortes, com IC \[−0,097; −0,041\]. A afirmação mantém-se.

=== Alertas
O sistema emite um alerta `aceleracao_forte` quando a previsão de um produto é pelo menos o #strong[percentil 90 das previsões fora da dobra do treino]. Este limiar é conhecido no momento da previsão, ao contrário do top-10% da coorte de teste. No M2 há 388 alertas (20,6% dos 1~887 produtos avaliados), 387 deles com o valor real já conhecido. Esses produtos venderam em média 673 unidades no período-alvo, contra 272 nos restantes. A precisão e a cobertura destes alertas estão na #ref(<tab-7-15>), e a antecedência na #ref(<sec-7-antecedencia>).

O dataset não tem lançamentos depois de dezembro de 2019. O corte de 2020-01-01 está implementado, mas fica vazio, por isso #strong[não há alertas «atuais»] a mostrar. Mesmo assim, os 5 modelos desse corte operacional (os 4 HistGradientBoosting e o ingénuo da categoria) são treinados e guardados como artefactos (`modelos/`, fora do Git), cada um com a codificação, o limiar e as previsões fora da dobra do treino. O ficheiro de metadados de cada um regista o commit, os parâmetros e o SHA-256 dos dados de treino; cada gravação entra num registo de versões (`modelos/registo.jsonl`), e `python -m src.analise.artefactos` confere os SHA-256 (RM9). São os modelos que pontuariam um produto novo: um teste unitário confirma que reproduzem as previsões, os percentis e as classes, e retreinar com os mesmos dados dá o mesmo ficheiro, byte a byte. A previsão por atributo e os cortes de avaliação não guardam artefactos, porque se reajustam em cada origem ou corte; as suas previsões ficam em `fact_previsao`, ligadas ao modelo e à execução.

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
    [Períodos reportados], [#strong[«2019»] (origens da análise exploratória) e #strong[«2019-12-23 a 2020-02»] (posteriores, amostra pequena); à parte, #strong[«2018-07-02 a 2018-12-31»] (avaliação retroativa da P-09, abaixo)],
  )]

] <tab-7-6>
A seleção de termos foi fixada antes do período de teste e é igual para todos os modelos. A análise exploratória aplicava a mesma regra a todo o período; foi corrigida para não usar informação futura.

#strong[Convenção dos horizontes.] Na origem #emph[t] (segunda-feira), a última semana observada é \[#emph[t] − 7, #emph[t] − 1\]. A semana em curso, \[#emph[t], #emph[t] + 6\], #strong[não é prevista]: o horizonte #emph[h] = 1 corresponde à semana seguinte, \[#emph[t] + 7, #emph[t] + 13\]. Assim, #emph[h] conta as semanas a partir da semana em curso, e a semana-alvo é a (#emph[h] + 1)-ésima depois da última observada. É a convenção da análise exploratória (testes 2b e 4), que o DW reproduz exatamente (Fase 6, §8). O ETS segue a mesma convenção e prevê #emph[h] + 1 passos à frente da última semana observada.

#figure(kind: table, caption: legenda[Exemplo: origem 2019-06-03][(categoria #emph[culottes], sazonal ingénuo)])[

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
Esta convenção foi verificada em `dw.fact_previsao` (31/10/2026). Nas 47~446 previsões por atributo:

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
- #strong[Modelos com Google Trends:] não fazem previsão quando não há índice na origem (depois de 2019-12-16); o valor em falta não é imputado. Como o sinal é padronizado por termo, a correção da escala do Google Trends não muda nenhuma destas previsões (#ref(<sec-7-4>)).
- #strong[ETS:] só se aplica quando as últimas 104 semanas observadas são contíguas, o que acontece em cerca de metade das linhas de categoria, em quase todas as de cor (≈96%) e em cerca de 30% das de tecido.

Porque se usam estes modelos e não o SARIMA, o Prophet ou um LightGBM global, que não foram testados, está na #ref(<tab-7-decisoes>).

As previsões ficam em `dw.fact_previsao` ao nível atributo (`produto_key = −2`). É o mesmo facto das previsões por produto, mas os dois níveis nunca aparecem na mesma consulta (C3).

=== Resultados
A comparação válida é #strong[emparelhada]: cada modelo é comparado com o sazonal ingénuo nas mesmas linhas. O ganho é 1 − MAE do modelo ÷ MAE do sazonal ingénuo, com um intervalo de confiança a 95% obtido por #emph[bootstrap] em blocos (Davison & Hinkley, 1997, cap. 8): as origens são agrupadas em blocos fixos de 4 semanas, sem sobreposição, e sorteiam-se blocos inteiros com reposição (400 réplicas), para manter juntas as origens próximas, que não são independentes. A #ref(<fig-7-2>) e a #ref(<tab-7-9>) resumem os modelos principais. Estes resultados não mudaram na execução final: as 126 comparações de `ml.comparacao_atributo` ficaram iguais.

#figure(include "../figuras/fig7_2_ganhos_previsao_atributo.typ", kind: image, caption: legenda(sep: [. ])[Ganho de MAE face ao sazonal ingénuo, origens de 2019][Ganho = 1 − MAE do modelo ÷ MAE do sazonal ingénuo, nas mesmas linhas, em percentagem; acima de 0, o modelo é melhor. Pontos: estimativa; barras: IC de 95% por #emph[bootstrap] em blocos de 4 semanas (400 réplicas). Os três painéis têm a mesma escala. Os horizontes seguem a convenção acima (#emph[h] = 1 é a semana a seguir à semana em curso). As origens de 2019 são as da análise exploratória e não são uma validação independente (#ref(<tab-7-14>)). Os valores estão na #ref(<tab-7-9>).]) <fig-7-2>

#figure(kind: table, caption: [Ganho de MAE face ao sazonal ingénuo, origens de 2019 (IC 95%)])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Tipo], [Modelo], [h = 1], [h = 4], [h = 8],),
    table.hline(),
    [Categoria], [Momentum], [#strong[+0,121 \[+0,065; +0,171\]]], [#strong[+0,055 \[+0,023; +0,089\]]], [#strong[+0,031 \[+0,005; +0,054\]]],
    [], [Google Trends], [−0,016 \[−0,028; −0,005\]], [−0,018 \[−0,028; −0,007\]], [+0,002 \[−0,005; +0,010\]],
    [], [ETS], [+0,076 \[−0,050; +0,183\]], [−0,097 \[−0,211; +0,027\]], [−0,130 \[−0,270; +0,020\]],
    [Cor], [Momentum], [#strong[+0,060 \[+0,026; +0,089\]]], [+0,007 \[−0,014; +0,026\]], [−0,002 \[−0,011; +0,009\]],
    [], [Google Trends], [−0,033 \[−0,067; −0,009\]], [−0,050 \[−0,078; −0,023\]], [−0,016 \[−0,034; +0,003\]],
    [], [ETS], [+0,108 \[−0,024; +0,204\]], [−0,039 \[−0,186; +0,089\]], [−0,151 \[−0,295; +0,004\]],
    [Tecido], [Momentum], [+0,052 \[−0,002; +0,099\]], [−0,006 \[−0,036; +0,022\]], [−0,019 \[−0,034; −0,003\]],
    [], [Google Trends], [−0,041 \[−0,074; −0,018\]], [−0,047 \[−0,074; −0,022\]], [−0,034 \[−0,057; −0,012\]],
    [], [ETS], [+0,111 \[−0,042; +0,210\]], [−0,129 \[−0,348; +0,051\]], [−0,218 \[−0,521; +0,019\]],
  )]

] <tab-7-9>
#strong[Leitura dos resultados de 2019:]

+ #strong[Nas origens de 2019, que orientaram o desenho, o momentum dos talões melhora o sazonal ingénuo a 1 semana] nos três tipos (categoria +12%, cor +6%, tecido +5%; no tecido o intervalo toca o 0). Na categoria, o ganho mantém-se, menor, a 4 e 8 semanas; na cor e no tecido desaparece a 4 semanas. Este ganho não se repete no 2.º semestre de 2018 (P-09) nem nas origens de 2019-12-23 a 2020-02 (abaixo).
+ #strong[A aceleração acrescenta pouco] ao momentum (no máximo 0,6 pontos), dentro do ruído.
+ #strong[O ETS não melhora o sazonal ingénuo a 4 e 8 semanas:] as estimativas são negativas em todos os tipos, mas os intervalos incluem o 0. A 1 semana, a estimativa é positiva, também com os intervalos a incluir o 0, e o modelo só se aplica a parte dos termos.
+ #strong[O sazonal ingénuo com constante não melhora o puro de forma clara:] é pior em 8 das 9 combinações, e na restante (categoria, 8 semanas) o ganho é +0,001, com o IC a incluir 0. A constante estimada no passado não se transfere para o ano seguinte.
+ #strong[O Google Trends piora o sazonal ingénuo] (#ref(<sec-7-6>)), e o sinal das reviews também (#ref(<sec-7-reviews>)).
+ #strong[O erro relativo cresce com o horizonte.] A 8 semanas, fora da categoria, nenhum modelo supera de forma clara o sazonal ingénuo.

#strong[Período posterior (2019-12-23 a 2020-02).] É o único período da avaliação da Fase 6 fora da análise exploratória: 8 origens a #emph[h] = 1, 5 a #emph[h] = 4 e 1 a #emph[h] = 8, com semanas de Natal e saldos. Aqui o momentum é #strong[pior] do que o sazonal ingénuo a 1 e 4 semanas nos três tipos (#ref(<tab-7-10>)). A amostra é demasiado pequena para refutar o resultado de 2019, mas também não o confirma. Os intervalos de confiança deste período não têm significado (1 ou 2 blocos de #emph[bootstrap]).

#figure(kind: table, caption: legenda[Ganho de MAE do momentum, origens de 2019-12-23 a 2020-02][(face ao sazonal ingénuo)])[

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
=== Avaliação retroativa no 2.º semestre de 2018 (P-09)
A experiência com os cortes de 2018 (#ref(<sec-7-robustez>)) cobre só a deteção por produto. Para a previsão por atributo faltava um período cujos erros de previsão nunca tivessem sido vistos, e a P-09 (`src/analise/experiencia_atributo_2018.py`) foi registada em `docs/ideias.md` a 14/12/2026, antes de correr, com a hipótese e a regra de leitura:

- #strong[H3:] no 2.º semestre de 2018, a 1 semana, o `A_MOMENTUM` tem ganho de MAE face ao `A_B0_PURO`, nas mesmas linhas, com o IC de 95% a excluir 0 em pelo menos 2 dos 3 tipos (com as origens de 2019, o mesmo critério dá 2 de 3);
- #strong[regra:] cada tipo é «a favor com significância» (ganho > 0 e limite inferior do IC > 0), «a favor sem significância» (ganho > 0) ou «contra» (ganho ≤ 0). A H3 fica confirmada com pelo menos 2 tipos a favor com significância, «no sentido esperado, sem significância» com pelo menos 2 tipos com ganho > 0, e #strong[refutada] com menos de 2 tipos com ganho > 0.

O resultado, com o texto que a regra manda escrever:

#strong[Previsão por atributo no 2.º semestre de 2018 (P-09; avaliação retroativa, 15/12/2026).] Repetimos o protocolo da Fase 6 com o início do teste em 2018-07-02, sem ETS, e avaliámos as 27 origens de 2018-07-02 a 2018-12-31: um período nunca usado como teste nem na escolha dos sinais. O período não é virgem: foi treino e padronização das previsões de 2019, as suas intensidades são o sazonal ingénuo dos alvos de 2019, entrou nas regressões explicativas do Google Trends e na persistência dos alertas por atributo, e os cortes de 2018 já tinham sido usados ao nível do produto. Antes de correr, já se sabia que, com o mesmo critério, o momentum a 1 semana bate o sazonal ingénuo com o IC de 95% acima de 0 em 2 dos 3 tipos nas origens de 2019 (categoria +0,121 \[0,065; 0,171\]; cor +0,060 \[0,026; 0,089\]; tecido +0,052 \[−0,002; 0,099\]), e que o ganho é negativo nos três tipos nas 8 origens de 2019-12-23 a 2020-02. No 2.º semestre de 2018, o ganho de MAE do momentum face ao sazonal ingénuo, nas mesmas linhas, é de +0,034 \[−0,039; 0,083\] na categoria, −0,059 \[−0,186; 0,030\] na cor e −0,014 \[−0,089; 0,048\] no tecido (IC por #emph[bootstrap] em blocos de 28 dias; com 7 blocos, o IC é aproximado). Só a categoria tem ganho positivo, e sem significância: a hipótese é #strong[refutada]. O ganho do momentum a 1 semana medido em 2019 não se repete neste período anterior, e fica demonstrado só nas origens que orientaram o desenho. No período, o viés do sazonal ingénuo a 1 semana é de +0,072 na categoria, −0,064 na cor e +0,026 no tecido. Este resultado não é uma validação independente. Os horizontes de 4 e 8 semanas, os outros modelos e as outras métricas ficam no #ref(<anexo-g>) (`G_previsao_atributo_2018s2.csv`), como descritivos. Os resultados da Fase 6 e das P-04 a P-07 não mudam.

#figure(kind: table, caption: legenda[Ganho de MAE do momentum a 1 semana face ao sazonal ingénuo, nos três períodos][(IC de 95% por #emph[bootstrap] em blocos de origens; `ml.comparacao_atributo` e `G_previsao_atributo_2018s2.csv`)])[

#align(center)[#table(
    columns: 6,
    align: (left, left, left, left, left, left),
    table.header([Período], [Origens], [Categoria], [Cor], [Tecido], [Estado antes da P-09]),
    table.hline(),
    [2019], [50], [+0,121 \[+0,065; +0,171\]], [+0,060 \[+0,026; +0,089\]], [+0,052 \[−0,002; +0,099\]], [publicado; orientou a escolha dos sinais e dos modelos],
    [2019-12-23 a 2020-02], [8], [−0,077], [−0,093], [−0,211], [publicado; IC sem significado (2 blocos)],
    [#strong[2018-07-02 a 2018-12-31]], [27], [+0,034 \[−0,039; +0,083\]], [−0,059 \[−0,186; +0,030\]], [−0,014 \[−0,089; +0,048\]], [#strong[novo]; IC aproximado (7 blocos)],
  )]

] <tab-7-p09>
O qualificador de nível registado não se aplica: o único tipo a favor, a categoria, também ganha face ao sazonal ingénuo com constante (+0,096). Não se testaram causas da diferença face a 2019, nem nada que o registo não previsse. A leitura vale só para o `A_MOMENTUM` a 1 semana face ao sazonal ingénuo puro, neste período.

#strong[Conclusão:] o ganho do momentum a curto prazo está demonstrado #strong[apenas] nas origens de 2019, que orientaram o desenho e não são uma validação independente: não se repete no 2.º semestre de 2018 (H3 refutada) nem nas 8 origens de 2019-12-23 a 2020-02. Continua a faltar uma avaliação num período futuro independente. A conclusão da Fase 6 só muda nesta frase: o resultado de 2019 mantém-se, mas não se lê como um ganho que se repete fora das origens que orientaram o desenho.

=== Ganho origem a origem e sazonalidade das séries (P-14 e P-16, descritivas)
As médias por período escondem quanto o ganho varia de origem para origem. A P-14 (`src/analise/experiencia_descritivas.py`, parte a), registada antes de correr, mostra-o para o `A_MOMENTUM` (#ref(<fig-7-ganho-origem>)). Os ganhos médios por período e os seus IC já estavam publicados (somadas as origens, o ganho reproduz o de `ml.comparacao_atributo`, nas Tabelas #ref(<tab-7-9>, supplement: none) e #ref(<tab-7-10>, supplement: none), com diferença máxima de 6,7 × 10#super[−16]), e o período de 2019-12-23 a 2020-02 já se sabia desfavorável: só a série por origem é nova.

#figure(include "../figuras/fig7_ganho_por_origem.typ", kind: image, caption: legenda(sep: [. ])[Ganho de MAE do momentum face ao sazonal ingénuo, origem a origem (P-14)][Pontos: ganho de cada origem, 1 − Σ|erro| do `A_MOMENTUM` ÷ Σ|erro| do sazonal ingénuo nos termos emparelhados (no máximo 22 por origem); linha: o mesmo ganho nas 4 origens que terminam em cada origem (razão de somas); tracejado: separação entre as origens de 2019 e as de 2019-12-23 a 2020-02. Acima de 0, o momentum erra menos. Sem IC por origem; os valores estão em `docs/auditoria/2026-12-14-excelencia/E52a_ganho_por_origem.csv`.]) <fig-7-ganho-origem>

A frase fixada no registo é, por painel e por período, «em #emph[x] de #emph[n] origens, o `A_MOMENTUM` erra menos do que o sazonal ingénuo» (#ref(<tab-7-p14>)). Não há IC por origem, nem regra de deriva ou de retreino (essa é a da monitorização, #ref(<sec-7-complementares>)), e não se afirma nenhuma tendência.

#figure(kind: table, caption: legenda[Origens em que o `A_MOMENTUM` erra menos do que o sazonal ingénuo (P-14)][(#emph[x] de #emph[n] origens, por tipo e horizonte)])[

#align(center)[#table(
    columns: 4,
    align: (left, left, left, left),
    table.header([Tipo], [#emph[h]], [2019], [2019-12-23 a 2020-02]),
    table.hline(),
    [Categoria], [1], [42 de 50], [5 de 8],
    [], [4], [39 de 50], [1 de 5],
    [], [8], [35 de 50], [1 de 1],
    [Cor], [1], [39 de 50], [4 de 8],
    [], [4], [34 de 50], [1 de 5],
    [], [8], [24 de 50], [1 de 1],
    [Tecido], [1], [35 de 50], [2 de 8],
    [], [4], [27 de 50], [1 de 5],
    [], [8], [18 de 50], [0 de 1],
  )]

] <tab-7-p14>
#strong[Sazonalidade anual das séries (P-16).] O sazonal ingénuo é a referência porque a moda tem estações. A P-16 (parte c do mesmo script) descreve essa sazonalidade com a autocorrelação a 52 semanas (ACF52) de y = log(intensidade + 0,05), nas 109 semanas de 2016-12-05 a 2018-12-31, só com os pares de semanas em que as duas existem (no máximo 57) e só com pelo menos 26 pares. Pela frase fixada no registo (mediana ≥ 0,5, «forte»; de 0,2 a 0,5, «moderada»; abaixo de 0,2, «fraca»), nos 54 termos com previsões os três tipos ficam em #strong[«sazonalidade anual moderada»] (#ref(<tab-7-acf52>)).

#figure(kind: table, caption: legenda[Autocorrelação a 52 semanas dos termos com previsões (P-16)][(semanas de 2016-12-05 a 2018-12-31; `E52c_acf52_resumo.csv`)])[

#align(center)[#table(
    columns: 5,
    align: (left, left, left, left, left),
    table.header([Tipo], [Termos com ACF52 (excluídos)], [Semanas com intensidade (mediana)], [ACF52: mediana \[Q1; Q3\]], [Leitura]),
    table.hline(),
    [Categoria], [22 (0)], [91,3%], [0,333 \[0,181; 0,605\]], [moderada],
    [Cor], [9 (1)], [100%], [0,268 \[0,123; 0,458\]], [moderada],
    [Tecido], [21 (1)], [89,0%], [0,375 \[0,155; 0,576\]], [moderada],
  )]

] <tab-7-acf52>
Os dois termos excluídos têm menos de 26 pares (#emph[orange], com 22, e #emph[satin cotton], com 25). Já se sabia que estes termos têm intensidade em mais de 50% das semanas, porque é o critério da seleção. A frase descreve as séries e não reinterpreta os ganhos nem a escolha do sazonal ingénuo: com no máximo 57 pares, o erro-padrão de uma correlação é de cerca de 0,13, e a ACF52 está ligada por construção ao erro do sazonal ingénuo dentro da amostra.

== Prevenção de fuga de informação
<sec-7-4>
Um modelo de previsão só é útil se, no momento da previsão, usar apenas o que já era conhecido. Kaufman et al. (2012) definem fuga de informação como o uso de informação sobre o alvo que não estaria legitimamente disponível para o modelo; em previsão, o caso mais comum é usar dados posteriores ao momento da previsão. Para a evitar, propõem marcar cada dado com o que é preciso para decidir se pode ser usado; nas variáveis D+14, a coluna `data_max_informacao`, com um `CHECK` contra a origem, faz esse papel. A regra C1 aplica-se em todas as etapas (#ref(<tab-7-11>)). Os testes de #strong[perturbação com dados reais] alteram os dados posteriores a uma data e confirmam que nenhum indicador, variável ou previsão calculado nessa data muda. Os #strong[valores reais] (alvos) podem mudar quando se alteram as vendas do período-alvo, e isso é legítimo: são precisamente o que se quer prever. O que os testes excluem é que uma variável ou uma previsão use essas vendas antes de estarem disponíveis.

#figure(kind: table, caption: [Regras anti-fuga e como foram testadas])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Componente], [Regra], [Teste],),
    table.hline(),
    [Painel], [só semanas terminadas (`semana + 7 ≤ ref`); talões anteriores à referência], [nenhuma semana futura; semanas consecutivas desde a 1.ª reposição + 7],
    [Indicadores], [a semana #emph[s] usa talões \< #emph[s] + 7; pares e Google Trends de semanas ≤ #emph[s]\; #emph[z]-score só com semanas anteriores], [alterar as unidades semanais, os talões diários e o Google Trends a partir de 2019-01-07 não muda nenhuma das mais de 3~000 linhas de semanas terminadas até essa data; as linhas posteriores mudam],
    [Variáveis D+14], [talões \< origem; reposições e Google Trends de semanas terminadas antes da origem; Google Trends reescalado ao máximo dessas semanas (ADR-0021); `data_max_informacao` \< origem (`CHECK`)], [`data_max_informacao` \< origem nos 5~577 produtos. Com dados reais, alterar as reposições de semanas ainda não terminadas na origem e os talões posteriores ao período-alvo não muda nenhuma variável nem o alvo. Verificação adicional (31/10/2026, só de leitura): alterar os talões #strong[dentro] do período-alvo (1~479~072 linhas) muda o alvo de 5~463 produtos e não muda nenhuma variável. As variáveis do Google Trends são iguais às de uma descarga simulada na origem (`test_escala_gt.py`)],
    [Modelos por produto], [treino só com alvos terminados antes do corte; codificação e limiar só do treino, fora da dobra (H-02)], [mudar o valor real dos produtos cujo alvo ainda não terminou no corte não muda nenhuma previsão nem nenhum alerta desse corte; mudar os alvos de uma dobra não muda as previsões fora da dobra dessa dobra (`test_deteccao_fora_da_dobra.py`)],
    [Previsão por atributo], [sinais da semana #emph[t] − 7; B0 = valor da mesma semana um ano antes da semana-alvo; regressões só com alvos terminados; ETS só com semanas \< #emph[t]], [alterar intensidade, momentum, aceleração e Google Trends das semanas a partir de 2019-06-03 não muda nenhum dos mais de 10~000 valores previstos com origem até essa data (os valores reais dessas semanas mudam, mas não entram na comparação); as previsões posteriores mudam. Mudar o valor real dos alvos ainda não terminados no corte não muda as previsões das regressões desse mês; mudar as semanas a partir da origem não muda a previsão do ETS nessa origem],
    [Seleção de termos e padronização], [só semanas anteriores a 2019], [apagar o período de teste não muda os termos selecionados],
    [Variáveis proibidas], [sem preço, `release_date`, descontos, pertença ao relatório nem `qualidade_gt`], [colunas ausentes de `ml.variaveis_produto_d14`],
  )]

] <tab-7-11>
A auditoria da Fase 8 confirmou estas regras no código e nos dados. Por exemplo, verificou que a semana −52 usada pelo sazonal ingénuo é sempre anterior à origem.

#strong[Uma fuga que os testes não apanharam: a escala do Google Trends.] Os testes de perturbação alteram valores futuros e confirmam que o passado não muda. A escala do Google Trends escapava-lhes, porque o problema estava nos valores passados, que já vinham normalizados com o máximo de toda a janela, semanas posteriores incluídas: uma fuga do futuro, na definição acima. A auditoria final encontrou-a ao medir, no ficheiro da fonte, em que semana cai o máximo de cada termo (ADR-0021). Foi corrigida nas variáveis do produto (#ref(<sec-7-2>)). Um teste novo compara as variáveis com as de uma descarga simulada na origem: antes da correção, 3 dos 7 testes de `tests/unitarios/test_escala_gt.py` falhavam; depois, passam todos.

#strong[Porque é que a previsão por atributo não mudou.] Uma descarga feita na origem #emph[t] daria a cada termo a mesma série, multiplicada por uma constante #emph[c] \> 0 (100 ÷ máximo até #emph[t]). O `A_GT` e o `A_MOMENTUM_GT` padronizam o sinal de cada termo pelo seu desvio-padrão, que também fica multiplicado por #emph[c]. A constante cancela-se: (#emph[c] · #emph[x]) / (#emph[c] · σ) = #emph[x] / σ. A regressão recebe, por isso, os mesmos valores com qualquer escala constante por termo, e as previsões são as que uma descarga em cada origem daria. A execução só com a correção confirmou-o (126 comparações iguais, diferença máxima 0), e um teste unitário verifica a invariância.

Fora da escala do Google Trends, nem os testes nem as duas auditorias encontraram fuga do futuro nos dados ou nos modelos. O achado H-02 (#ref(<sec-7-2>)) não era uma fuga do futuro, mas uma fuga do alvo dentro do treino, também corrigida. O risco que fica é #strong[metodológico]: algumas escolhas foram feitas a olhar para o mesmo período de avaliação (#ref(<sec-7-5>), #ref(<tab-7-14>)), o que Kaufman et al. (2012) também contam como fuga, por decisões de desenho.

== Avaliação dos modelos
<sec-7-5>
Os resultados completos das tabelas `ml.avaliacao_deteccao` (76 linhas, com as variantes da sensibilidade e da robustez) e `ml.comparacao_atributo` (126 linhas) estão no #ref(<anexo-g>).

=== Métricas
#figure(kind: table, caption: [Métricas de avaliação])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Métrica], [Definição], [Nível],),
    table.hline(),
    [MAE], [erro absoluto médio, na escala logarítmica (erro relativo); #ref(<eq-mae>)], [atributo],
    [Ganho face ao sazonal ingénuo], [1 − razão entre o MAE do modelo e o do sazonal ingénuo #strong[nas mesmas linhas], com IC 95% por #emph[bootstrap] em blocos; #ref(<eq-ganho>)], [atributo],
    [MASE (Hyndman & Koehler, 2006)], [erro de cada linha ÷ erro médio do sazonal ingénuo nas semanas anteriores à origem; abaixo de 1, melhor do que o sazonal ingénuo dentro da amostra; #ref(<eq-mase>)], [atributo],
    [WAPE], [erro absoluto total ÷ valor real total, na escala das unidades ou da intensidade; ao contrário do erro percentual absoluto médio (MAPE), serve com valores reais nulos ou perto de zero (Kolassa & Schütz, 2007); #ref(<eq-wape>)], [produto e atributo],
    [Viés], [(total previsto − total real) ÷ total real; negativo quando se prevê menos do que o real; #ref(<eq-wape>)], [produto e atributo],
    [sMAPE], [erro relativo simétrico, entre 0 e 2; #ref(<eq-smape>)], [produto e atributo],
    [RMSE], [raiz do erro quadrático médio, nas unidades ou na intensidade; pesa mais os erros grandes; #ref(<eq-smape>)], [produto e atributo],
    [Spearman], [correlação de ordens entre previsto e observado, por corte], [produto],
    [Precisão top-10% (ordenação)], [dos 10% de produtos com maior previsão na coorte, fração que ficou nos 10% com mais vendas reais; #ref(<eq-precisao>)], [produto],
    [Precisão dos alertas], [dos produtos com alerta (limiar do treino), fração que ficou no top-10% real], [produto],
    [Cobertura dos alertas], [dos produtos do top-10% real, fração que teve alerta (a sensibilidade, ou #emph[recall])], [produto],
    [Antecedência equivalente], [dias de vendas de que uma regra sem modelo precisa para igualar a precisão top-10% do modelo (#ref(<sec-7-antecedencia>)); #ref(<eq-antecedencia>)], [produto],
    [#emph[Lift] de persistência], [probabilidade de um alerta ser seguido de 4 semanas desviadas no mesmo sentido, a dividir pela de uma semana sem alerta (#ref(<sec-7-antecedencia>)); #ref(<eq-lift>)], [atributo],
  )]

] <tab-7-12>
#strong[Definições.] Em cada linha $j$ com valor real e previsto (atributo × origem × horizonte, ou produto × corte), $y_j$ é o valor real e $hat(y)_j$ o previsto; $n$ é o número de linhas. Na previsão por atributo, $y = ln(i + epsilon)$ (#ref(<tab-7-6>)). As definições estão em `src/analise/avaliacao.py`, `deteccao_precoce.py` e `avaliacao_alertas.py`.
$ "MAE" = 1/n sum_(j=1)^n |hat(y)_j - y_j|, $ <eq-mae>
$ "ganho" = 1 - "MAE"_M / "MAE"_"B0", $ <eq-ganho>
com os dois MAE calculados nas linhas em que o modelo $M$ tem previsão.
$ "MASE" = 1/n sum_(j=1)^n (|hat(y)_j - y_j|) / q_j, quad q_j = op("média")_(u <= o_j - 7) |y_u - y_(u-52)|, $ <eq-mase>
onde $o_j$ é a origem da linha $j$ e $q_j$ o erro médio do sazonal ingénuo do mesmo atributo nas semanas que começam até $o_j - 7$, a última observada. A WAPE, o viés, o sMAPE e o RMSE usam a escala das unidades (produto) ou da intensidade (atributo): $v_j$ e $hat(v)_j$, com $hat(v) = max(e^(hat(y)) - epsilon, 0)$ no atributo.
$ "WAPE" = (sum_j |hat(v)_j - v_j|) / (sum_j v_j), quad "viés" = (sum_j hat(v)_j - sum_j v_j) / (sum_j v_j), $ <eq-wape>
$ "sMAPE" = 1/n sum_(j=1)^n (2 |hat(v)_j - v_j|) / (|v_j| + |hat(v)_j|), quad "RMSE" = sqrt(1/n sum_(j=1)^n (hat(v)_j - v_j)^2), $ <eq-smape>
com o termo do sMAPE igual a 0 quando $v_j = hat(v)_j = 0$. Na deteção, a precisão no top-10% de um corte, com $Q_(#dec("0,9"))$ o quantil de 90%, é
$ p_(10%) = (|{j : hat(v)_j >= Q_(#dec("0,9")) (hat(v))} inter {j : v_j >= Q_(#dec("0,9")) (v)}|) / (|{j : hat(v)_j >= Q_(#dec("0,9")) (hat(v))}|), $ <eq-precisao>
e publica-se a média dos 4 cortes, $overline(p)$. A antecedência equivalente de um modelo $M$ é
$ k^* = min{k in {0, 1, dots, 69} : overline(p)_"regra" (k) >= overline(p)_M - 10^(-9)}, $ <eq-antecedencia>
onde $overline(p)_"regra" (k)$ é a precisão da #ref(<eq-precisao>) obtida pela regra que ordena os produtos pelos talões D1–14 mais as unidades dos $k$ dias a seguir à origem; a tolerância de $10^(-9)$ só absorve erros de arredondamento. Por fim, com $tilde(g)_s$ e $"MAD"_s$ da #ref(<eq-zscore>) e $sigma = +1$ nas subidas e $-1$ nas quedas,
$ "lift"_sigma = Pr(sigma z_s^+ >= 1 | "alerta" sigma) / Pr(sigma z_s^+ >= 1 | "normal"), quad z_s^+ = (1/4 sum_(j=1)^4 g_(s+j) - tilde(g)_s) / (#dec("1,4826") dot "MAD"_s), $ <eq-lift>
em que as probabilidades são frequências nas semanas cujas 4 seguintes já terminaram; um alerta com $sigma z_s^+ >= 1$ é persistente.

#strong[Porquê estas métricas.] Cada uma responde a uma pergunta:

- o MAE, na escala logarítmica, mede o erro relativo típico e é comparável entre atributos de tamanhos muito diferentes;
- o MASE compara com o sazonal ingénuo;
- a WAPE e o viés pesam pelo volume;
- o sMAPE é um erro relativo simétrico e limitado;
- o RMSE pesa os erros grandes, os que levam a roturas ou a excesso de stock;
- a precisão, a cobertura e a antecedência avaliam o alerta como decisão: quantos acertam, quantos dos produtos promissores apanha e quanto tempo poupa;
- o #emph[lift] diz se um alerta por atributo acrescenta algo à inércia normal das séries.

O sMAPE e o RMSE entraram com a decisão D-09 (ADR-0011). Na previsão por atributo, confirmam o MAE, com uma exceção: no tecido, a 1 semana, o momentum melhora o MAE (+5,2%) e piora o RMSE (−1,6%). Na deteção por produto, seguem a WAPE (#ref(<tab-7-5>)).

As métricas estão na vista `dw.vw_avaliacao_modelo`, calculada em SQL sobre `fact_previsao` e separada por nível. Um teste confirma que dá os mesmos valores que o Python (diferença ≤ 10#super[−9]). Os intervalos de confiança ficam em `ml.comparacao_atributo`, porque o #emph[bootstrap] não se calcula em SQL. A auditoria recalculou as métricas com código separado (diferença ≤ 4,4 × 10#super[−16]).

#strong[Porquê a comparação emparelhada.] O ETS e os modelos com Google Trends só produzem previsões numa parte das linhas. Comparar os MAE da vista entre modelos misturaria amostras diferentes. Por isso, cada modelo é comparado com o sazonal ingénuo nas suas próprias linhas.

#strong[Referência no sazonal ingénuo (B0).] No período de 2019 (#ref(<tab-7-13>)), o MASE é inferior a 1 em todos os tipos: o sazonal ingénuo de 2019 errou menos do que o seu erro médio histórico. O viés positivo indica que, em média, a intensidade de 2019 foi mais baixa do que a de 2018 nas mesmas semanas.

#figure(kind: table, caption: legenda[Sazonal ingénuo puro, origens de 2019][(por horizonte #emph[h], em semanas)])[
#show: cabecalho-duplo
#align(center)[#table(
    columns: 13,
    align: left,
    table.header(
      table.cell(rowspan: 2)[Tipo], table.cell(colspan: 3)[MAE (log)], table.cell(colspan: 3)[MASE],
      table.cell(colspan: 3)[WAPE], table.cell(colspan: 3)[Viés],
      [#emph[h] = 1], [#emph[h] = 4], [#emph[h] = 8], [#emph[h] = 1], [#emph[h] = 4], [#emph[h] = 8],
      [#emph[h] = 1], [#emph[h] = 4], [#emph[h] = 8], [#emph[h] = 1], [#emph[h] = 4], [#emph[h] = 8],
    ),
    table.hline(),
    [Categoria], [0,424], [0,420], [0,426], [0,90], [0,90], [0,92], [0,455], [0,448], [0,448], [+0,13], [+0,11], [+0,10],
    [Cor], [0,285], [0,284], [0,289], [0,87], [0,87], [0,90], [0,301], [0,297], [0,300], [+0,05], [+0,04], [+0,04],
    [Tecido], [0,418], [0,420], [0,425], [0,96], [0,98], [0,99], [0,418], [0,420], [0,424], [+0,08], [+0,09], [+0,09],
  )]

] <tab-7-13>
No quadro «exploratório vs DW» do dashboard 4 (#ref(<fig-7-6>)), o MAE do sazonal ingénuo na categoria a 1 semana aparece como 0,4368. É o valor com a seleção de termos da análise exploratória, que o DW reproduz exatamente. Com a seleção sem informação futura (#ref(<tab-7-6>)), o MAE é 0,424. Os dois valores medem o mesmo modelo em conjuntos de termos diferentes.

=== Decisões de modelação: opções e #emph[trade-off]
A #ref(<tab-7-decisoes>) reúne as decisões dos modelos da #ref(<sec-7-2>) e da #ref(<sec-7-3>), no formato da #ref(<tab-8-alternativas>). Os ADR-0010 e ADR-0011 registam as opções da tarefa e das famílias de modelos; as outras alternativas foram reconstruídas nesta revisão (12/2026). «Não testado» quer dizer que a opção nunca correu nos dados: a razão dada é anterior a qualquer resultado.

#figure(kind: table, caption: [Decisões de modelação: opções consideradas e #emph[trade-off]])[

#align(center)[#table(
    columns: (0.8fr, 1.3fr, 1.5fr, auto),
    align: (left,left,left,left,),
    table.header([Decisão], [Opções consideradas (a escolhida em primeiro)], [O que decidiu], [ADR],),
    table.hline(),
    [Tarefa da deteção], [regressão por produto ao D+14, com os alertas por atributo do #emph[z]-score; classificador de «atributo emergente» nas 4 a 8 semanas seguintes (não testado); só deteção de anomalias (#emph[z]-score ou Isolation Forest); não fazer], [#strong[sinal medido:] os talões D1–14 melhoram a previsão do resto do ciclo. O rótulo de «emergente» seria um limiar arbitrário sobre poucas séries, e as anomalias assinalam o extraordinário, não o antecipam. O preço é detetar produtos promissores, não atributos emergentes], [0010],
    [Modelo da deteção], [HistGradientBoosting (HGB) do scikit-learn; LightGBM (não testado); log-linear e regra sem modelo sobre os talões D1–14 (acrescentadas na auditoria final, P-06)], [#strong[simplicidade:] aceita variáveis heterogéneas (atributos codificados, contagens e rácios) sem pré-processamento pesado, corre em CPU e era o modelo da análise exploratória. O LightGBM não seria outra família: o scikit-learn diz que o HGB se inspira nele. As duas referências sem #emph[boosting] só entraram com a P-06: o M2 bate a log-linear na WAPE, mas não a regra no top-10% de 2018 (#ref(<sec-7-robustez>))], [0010],
    [Hiperparâmetros do HGB], [300 iterações, taxa 0,05, semente 0 e os restantes valores por omissão; procura de hiperparâmetros (não feita)], [#strong[sem afinação:] vêm do teste 2a da análise exploratória, numa só configuração; não houve procura de hiperparâmetros nem afinação nos cortes de teste. A paragem antecipada (#emph[early stopping]) do scikit-learn só atua com mais de 10~000 exemplos, e o treino tem no máximo 4~789 produtos (#ref(<tab-g-1>)): as 300 iterações correm sempre], [0010],
    [Alvo da deteção], [log1p(unidades), retransformado com expm1; unidades sem transformação (não testado)], [#strong[erro relativo:] na escala log, o erro conta em proporção das vendas de cada produto, e os produtos grandes não dominam o ajuste; vem do teste 2a. O expm1 da previsão aproxima a mediana, não a média, e só se o erro em log for simétrico. A WAPE, o sMAPE e o RMSE em unidades herdam esta retransformação, sem correção de viés (#ref(<sec-9-2>), «Escala da avaliação»)], [0010],
    [Regressão ou classificação], [regressão, com alerta se a previsão ≥ P90 das previsões fora da dobra do treino; classificador «top-10% sim/não» (não testado); alerta pelo top-10% da coorte de teste], [#strong[informação para o planeamento:] a regressão dá a quantidade e ordena o sortido todo; um classificador só daria o sim/não. O P90 é o decil superior das previsões fora da dobra do treino e conhece-se no dia 14; o top-10% da coorte exige as previsões de toda a coorte (#ref(<tab-7-15>))], [0010],
    [Codificação de categoria, cor e tecido], [média de log1p(alvo) por valor, fora da dobra no treino (codificação pela média do alvo; Micci-Barreca, 2001); a mesma média com suavização para a média global; categóricas nativas do HGB ou #emph[one-hot]], [vem do teste 2a; as alternativas não foram testadas. A suavização, que o artigo propõe, foi considerada na auditoria final como correção da H-02 e rejeitada, porque reduz o viés mas não o elimina; a correção foi calcular a média fora da dobra (#ref(<sec-7-2>))], [0010],
    [Forma das regressões por atributo], [sazonal ingénuo corrigido, B0 + #emph[a] + #emph[b] · sinal, por mínimos quadrados; regressão direta sobre o nível (não testado)], [#strong[poucos parâmetros:] a previsão parte do valor da mesma semana do ano anterior (B0) e só aprende a correção: uma constante #emph[a] e um peso #emph[b] para o sinal padronizado (momentum, aceleração ou Google Trends). Há 2 ou 3 coeficientes por modelo com sinal, comuns aos termos do tipo em cada horizonte e reestimados todos os meses; com #emph[b] = 0, fica o sazonal ingénuo com constante], [0011],
    [ETS], [Holt-Winters aditivo, sazonalidade 52, sem tendência; com tendência (não testado)], [representa o alisamento exponencial sazonal, reajustado em cada origem, e só se aplica com 104 semanas contíguas. A versão sem tendência não ganha ao sazonal ingénuo a 4 e 8 semanas (#ref(<tab-7-9>)); a versão com tendência não foi testada], [0011],
    [Outras famílias de séries temporais], [SARIMA de período 52, Prophet e LightGBM global sobre todas as séries (não testados)], [#strong[séries curtas:] com cerca de 3 ciclos anuais, o SARIMA tem poucas temporadas para estimar a parte sazonal, e o Prophet e o LightGBM global trazem mais parâmetros e mais risco de sobreajuste. O Holt-Winters ficou como representante dos modelos sazonais clássicos. Se algum dos outros mudaria a conclusão, não se sabe], [0011],
    [Comparação entre modelos], [IC de 95% do ganho emparelhado, por #emph[bootstrap] em blocos de 4 semanas de origens; teste de Diebold–Mariano (não calculado)], [o #emph[bootstrap] responde a uma pergunta semelhante à do teste de Diebold e Mariano (1995), mas não à mesma: dá um intervalo para o ganho relativo, com todos os termos de cada bloco de origens juntos; o teste verifica se a diferença média das perdas de duas previsões é zero, com uma variância assintótica], [0011],
  )]

] <tab-7-decisoes>
#strong[Duas decisões vizinhas.] No lançamento e no par ativo (1.ª reposição + 7 dias, 12 semanas), a informação disponível na data da decisão pesou mais do que a coincidência com o `release_date`, que só existe no subconjunto selecionado (ADR-0008, #ref(<sec-7-1>)). Os alertas do M2 chegam ao planeamento por loja numa vista simples, sem identificadores de clientes e sem acesso fino por loja, que exigiria a edição paga do Metabase (ADR-0020, #ref(<sec-7-7>)).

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
    [Escala log, ε = 0,05, ≥ 30 pares, par ativo, janela do #emph[z]-score (52 semanas, mínimo 26) e |#emph[z]| ≥ 3], [definidos #emph[a priori] (ADR-0008, ADR-0023)], [sem escolha pelo teste],
    [Correções da auditoria final (H-02 e escala do Google Trends)], [regras de leitura registadas antes de reexecutar (P-04 a P-07)], [os números novos não foram escolhidos depois de vistos],
    [Cortes de 2018 (P-06)], [nunca usados na análise exploratória nem em nenhuma escolha], [a verificação mais limpa disponível, mas anterior a 2019 e com menos treino (1~583 a 2~767 produtos)],
    [Origens do 2.º semestre de 2018 na previsão por atributo (P-09)], [nunca usadas como teste nem na escolha dos sinais, mas foram treino e padronização das previsões de 2019], [avaliação retroativa, não independente: o ganho do momentum não se repete (H3 refutada)],
  )]

] <tab-7-14>
O dataset não tem um ano completo posterior a 2019 que permita uma validação independente. As únicas origens posteriores (2019-12-23 a 2020-02) são poucas e foram desfavoráveis ao momentum. Para a deteção por produto, os 4 cortes de 2018 servem de período nunca usado, agora com intervalos de confiança (#ref(<sec-7-robustez>)). Não são uma validação no futuro: são anteriores a 2019 e têm menos histórico de treino. Na previsão por atributo, o 2.º semestre de 2018 fez o mesmo papel (P-09, #ref(<sec-7-3>)), e aí o ganho do momentum não se repetiu.

#strong[Comparações múltiplas.] Só são confirmatórias as leituras com regra registada antes de correr: as P-04 a P-07, as hipóteses H1 e H2 e, desde 15/12/2026, as P-08 a P-10 (#ref(<tab-7-leituras>)). As P-11 e P-12 têm regras de leitura fixadas antes, mas não têm hipótese, e as P-14 a P-18 são descritivas (#ref(<sec-7-complementares>)). Os outros IC são descritivos e não têm correção para comparações múltiplas. A #ref(<tab-7-9>) tem 27 IC de 95%: se nenhum modelo diferisse do sazonal ingénuo (hipótese nula global), cerca de 1,4 excluiriam o 0 só por acaso. O cálculo só vale nessa hipótese e não diz quais são os acasos. Na tabela, 12 dos 27 excluem o 0, mas os IC partilham as mesmas origens e não são independentes, por isso a comparação com 1,4 é só indicativa.

=== Precisão de ordenação (0,506) e precisão dos alertas (33,1%)
Os dois números aparecem lado a lado no dashboard 2 e medem coisas diferentes (auditoria da Fase 8, §2.8). Para o M2:

// Linha «Por corte de 2019» da tabela seguinte: docs/relatorio/figuras/cap7_precisao_por_corte.sql, sobre o DW da execução final.
#figure(kind: table, caption: [Duas métricas de precisão do M2])[

#align(center)[#table(
    columns: (3cm,) + (1fr,) * 8,
    align: left,
    table.header([], table.cell(colspan: 4)[Precisão top-10% (ordenação): #strong[0,506]], table.cell(colspan: 4)[Precisão dos alertas: #strong[33,1%]],),
    table.hline(),
    [Pergunta], table.cell(colspan: 4)[Dos 10% de produtos com maior previsão #strong[na coorte de teste], quantos ficaram nos 10% com mais vendas reais?], table.cell(colspan: 4)[Dos produtos #strong[com alerta], quantos ficaram nos 10% com mais vendas reais?],
    [Produtos marcados], table.cell(colspan: 4)[sempre 10% de cada coorte (190 no total)], table.cell(colspan: 4)[previsão ≥ percentil 90 #strong[das previsões fora da dobra do treino]: 388 alertas (387 com valor real), 20,6% dos produtos],
    [Conhecido no momento da previsão?], table.cell(colspan: 4)[#strong[Não]: exige as previsões de toda a coorte (avaliação #emph[a posteriori])], table.cell(colspan: 4)[#strong[Sim]: é o alerta que pode ser emitido aos 14 dias],
    [Agregação], table.cell(colspan: 4)[média dos 4 cortes], table.cell(colspan: 4)[proporção global dos alertas (128 de 387)],
    table.cell(rowspan: 2)[Por corte de 2019], [#emph[janeiro]], [#emph[abril]], [#emph[julho]], [#emph[outubro]], [#emph[janeiro]], [#emph[abril]], [#emph[julho]], [#emph[outubro]],
    [0,463], [0,585], [0,592], [0,382], [0,310], [0,287], [0,536], [0,295],
    [Para que serve], table.cell(colspan: 4)[avaliar a capacidade do modelo de ordenar produtos], table.cell(colspan: 4)[medir o desempenho do alerta operacional],
  )]

] <tab-7-15>
O alerta acerta menos porque o limiar vem do treino e as coortes de 2019 venderam mais do que o histórico. Por isso, marca entre 11,5% e 30,0% dos produtos de cada corte, em vez de 10%. Mais produtos marcados descem a precisão, mas sobem a cobertura: os alertas apanham #strong[67,4%] dos produtos que ficaram no top-10% real (128 de 190). Ao acaso, a precisão seria de 10%. As duas métricas superam claramente esse valor, mas não são intercambiáveis. No relatório e nos dashboards, a precisão dos alertas aparece sempre ao lado da percentagem de produtos sinalizados e da cobertura.

== Antecedência e persistência dos alertas
<sec-7-antecedencia>
A avaliação da #ref(<sec-7-5>) deixava duas perguntas sem resposta, que a decisão D-03 (ADR-0010) mandou medir:

- quanto tempo o modelo poupa face a esperar pelas vendas;
- se os alertas por atributo assinalam mudanças que se mantêm, ou só ruído.

As definições estão em `src/analise/avaliacao_alertas.py`. Os resultados ficam em três tabelas `ml` (`database/dw/13_avaliacao_alertas.sql`), regeneradas pelas etapas `deteccao` e `tendencias`.

=== Antecedência equivalente da deteção por produto
#strong[A alternativa sem modelo é esperar.] Ordenam-se os produtos pelas unidades vendidas desde o lançamento até à origem mais #emph[k] dias, e marca-se o top-10% dessa ordenação. Para cada #emph[k] de 0 a 69 mede-se a precisão no top-10%, a mesma métrica dos modelos. Em #emph[k] = 0, a regra só usa os talões D1–14, que o M2 e o M3 também conhecem.

#strong[A antecedência equivalente] de um modelo é o menor #emph[k] em que a regra iguala a precisão do modelo (#ref(<eq-antecedencia>)): são os dias de vendas que o modelo poupa. Vale 0 quando a regra, já na origem, ordena tão bem como o modelo.

#strong[Porquê esta medida.] A pergunta de negócio é «quanto mais cedo posso decidir?». Uma precisão isolada não lhe responde. Comparada com a curva de espera, traduz-se em dias, a unidade em que o planeamento pensa.

#figure(image("../figuras/fig7_antecedencia_curva.png", width: 100%), caption: legenda(sep: [. ])[Curva de espera da regra sem modelo e precisão dos modelos, cortes de 2019][A linha contínua é a precisão no top-10% de ordenar pelas vendas acumuladas até à origem + #emph[k] dias (`ml.curva_espera_deteccao`). As linhas tracejadas são a precisão de cada modelo na origem. O M1 (0,363) fica, como o M0, abaixo da regra em #emph[k] = 0.]) <fig-7-antecedencia>

#figure(kind: table, caption: legenda[Antecedência e alertas por modelo, cortes de 2019][(`ml.antecedencia_deteccao`; alertas com valor real conhecido). Antes da H-02, o M2 tinha 0,530, 17 dias, 333 alertas, 37,5% e 65,8%.])[

#align(center)[#table(
    columns: 6,
    align: (left,left,left,left,left,left,),
    table.header([Modelo], [Precisão top-10%], [Antecedência equivalente], [Alertas], [Precisão dos alertas], [Cobertura dos alertas],),
    table.hline(),
    [#strong[M2]], [#strong[0,506]], [#strong[14 dias]], [387], [33,1%], [67,4%],
    [M3], [0,481], [8 dias], [390], [33,1%], [67,9%],
    [M0], [0,386], [0], [601], [20,3%], [64,2%],
    [M1], [0,363], [0], [516], [21,7%], [58,9%],
    [Ingénuo], [0,182], [0], [259], [20,8%], [28,4%],
  )]

] <tab-7-antecedencia>
- #strong[Nos cortes de 2019, o M2 vale 14 dias de vendas.] No dia 14 de vida, ordena os produtos como a regra sem modelo depois de mais duas semanas de vendas (#ref(<fig-7-antecedencia>)). O M3 vale 8 dias. São estimativas pontuais; a incerteza dos 14 dias está nas ressalvas, no fim da secção.
- #strong[Sem talões, os modelos não batem a regra simples.] O M0 e o M1 ficam abaixo de ordenar só pelos talões D1–14 (0,447). O valor da deteção precoce vem desses talões, combinados com os atributos e com o abastecimento.
- #strong[A antecedência não é uma propriedade estável do modelo.] Nos cortes de 2018, a regra já fica à frente do M2 no top-10% em #emph[k] = 0 (H2 refutada, #ref(<sec-7-robustez>)). Pela definição, a antecedência seria aí de 0 dias.
- #strong[Alertas:] no M2, 33,1% dos alertas acertam no top-10% real, contra 10% ao acaso, e cobrem 67,4% desse top-10%. O M0 e o M1 dão mais alertas, com menos precisão.

=== Persistência dos alertas por atributo
Um alerta (|#emph[z]| ≥ 3) na semana #emph[s] é #strong[persistente] se a média do crescimento homólogo nas 4 semanas seguintes fica a pelo menos 1 MAD escalado da linha de base da semana #emph[s], no mesmo sentido. A linha de base é a do próprio #emph[z]-score (mediana das 52 semanas anteriores). A mesma medida nas semanas sem alerta dá a #strong[taxa de base], e o #emph[lift] é a razão entre as duas (#ref(<eq-lift>)). Só contam as semanas cujas 4 seguintes já terminaram (`ml.persistencia_alertas`).

#strong[Porquê o #emph[lift].] Uma taxa de persistência sozinha diz pouco: as séries têm inércia, e muitas semanas sem alerta também são seguidas de semanas desviadas. O #emph[lift] compara com essa taxa de base e mede o que o alerta acrescenta.

#figure(kind: table, caption: [Persistência dos alertas por atributo (z-score robusto, |z| ≥ 3)])[

#align(center)[#table(
    columns: 8,
    align: (left,left,left,left,left,left,left,left,),
    table.header([Tipo], [Sentido], [Alertas], [Avaliáveis], [Persistentes], [Taxa], [Taxa de base], [#emph[Lift]],),
    table.hline(),
    [Categoria], [subida], [31], [25], [14], [56,0%], [13,5%], [4,1],
    [Categoria], [queda], [36], [29], [21], [72,4%], [16,4%], [4,4],
    [Cor], [subida], [15], [13], [2], [15,4%], [12,6%], [1,2],
    [Cor], [queda], [25], [23], [13], [56,5%], [18,1%], [3,1],
    [Tecido], [subida], [31], [22], [12], [54,5%], [11,6%], [4,7],
    [Tecido], [queda], [54], [41], [33], [80,5%], [19,6%], [4,1],
    [#strong[Todos]], [#strong[subida]], [#strong[77]], [#strong[60]], [#strong[28]], [#strong[46,7%]], [#strong[12,5%]], [#strong[3,7]],
    [#strong[Todos]], [#strong[queda]], [#strong[115]], [#strong[93]], [#strong[67]], [#strong[72,0%]], [#strong[18,0%]], [#strong[4,0]],
  )]

] <tab-7-persistencia>
- #strong[Os alertas não são ruído.] Um alerta é 3,7 a 4 vezes mais provável de ser seguido por 4 semanas desviadas no mesmo sentido do que uma semana sem alerta.
- #strong[As quedas persistem mais do que as subidas] (72% contra 47%).
- #strong[Nas cores, as subidas quase não persistem] (#emph[lift] 1,2; 2 de 13), o que pede cautela ao usá-las.

#strong[Ressalvas.] As medidas desta secção não têm intervalos de confiança próprios. Os 14 dias são uma estimativa pontual, feita com médias dos 4 cortes de 2019. Em #emph[k] = 11 e 12, a regra fica a 0,00004 do M2, menos do que um produto num corte: pelo critério estrito (o menor #emph[k] com precisão igual ou superior à do modelo), a antecedência é de 14 dias, mas na prática o M2 vale 11 a 14 dias de vendas. A incerteza já publicada na #ref(<sec-7-robustez>) dá-lhe um limite inferior. A regra em #emph[k] = 0 é a referência `R_REGRA_D14` dessa secção, com os mesmos produtos e a mesma média dos 4 cortes (precisão 0,447), e a diferença M2 − regra no top-10% de 2019 é +0,059 \[−0,022; +0,143\]. Como o IC inclui valores negativos, pelo menos 2,5% das réplicas do #emph[bootstrap] põem a regra à frente do M2 já em #emph[k] = 0, e nessas réplicas a antecedência seria de 0 dias. O limite inferior de um IC de 95% da antecedência é, por isso, 0 dias; não foi calculado à parte, decorre do IC publicado. Em 2018, o resultado não se repete (ponto acima). A persistência usa todas as semanas com #emph[z]-score (de meados de 2018 a fevereiro de 2020), e um episódio que dura várias semanas gera alertas em semanas seguidas, que não são independentes. Um alerta persistente não prova efeito no negócio. Por fim, o top-10% de cada corte define-se dentro da coorte, como na precisão de ordenação: a antecedência é uma comparação entre ordenações, não uma regra pronta a usar.

=== Curva de limiares dos alertas (P-11, descritiva)
Os dois limiares oficiais, o percentil 90 no produto e |#emph[z]| ≥ 3 no atributo, não saíram de uma comparação com alternativas (#ref(<sec-7-1>), #ref(<sec-7-2>)). A P-11 (`src/analise/experiencia_limiares.py`), registada antes de correr, descreve o que muda com outros limiares, nos mesmos dados: 16 valores de #emph[P] de 0,80 a 0,95 no produto, nos 4 cortes de 2019, e 7 valores de #emph[L] de 2 a 3,5 no atributo. Os limiares oficiais ficam como estão, seja qual for o resultado (ADR-0009).

#figure(include "../figuras/fig7_curva_limiares.typ", kind: image, caption: legenda(sep: [. ])[Curva de limiares dos alertas do M2, cortes de 2019 (P-11)][Alerta quando o percentil previsto é pelo menos #emph[P]. Precisão: alertas que acertam no top-10% real; cobertura: produtos do top-10% real com alerta; marcados: produtos com alerta. Os 4 cortes juntos (1~885 produtos com alvo, 190 no top-10%); no M2, #emph[P] = 0,90 coincide com o alerta oficial. Os outros modelos estão no #ref(<anexo-g>).]) <fig-7-limiares>

#figure(kind: table, caption: legenda[Alertas do M2 com quatro limiares (P-11)][(4 cortes de 2019; `G_curva_limiares_produto.csv`)])[

#align(center)[#table(
    columns: 7,
    align: (left, left, left, left, left, left, left),
    table.header([#emph[P]], [Alertas], [Verdadeiros], [Precisão], [Cobertura], [Marcados], [Marcados por corte]),
    table.hline(),
    [0,80], [684], [160], [23,4%], [84,2%], [36,3%], [22,4% a 51,5%],
    [0,85], [536], [142], [26,5%], [74,7%], [28,4%], [15,2% a 42,0%],
    [#strong[0,90 (oficial)]], [387], [128], [33,1%], [67,4%], [20,5%], [11,5% a 30,0%],
    [0,95], [235], [105], [44,7%], [55,3%], [12,5%], [7,4% a 18,9%],
  )]

] <tab-7-limiares>
As frases fixadas no registo, com os números que saíram:

- #strong[Produto:] «Entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 23,4% a 44,7%, a cobertura de 84,2% a 55,3%, e os produtos marcados de 36,3% a 12,5%.» As três curvas são monótonas (#ref(<fig-7-limiares>)).
- #strong[Atributo, persistência (A1):] «A frase «os alertas persistem mais do que a taxa de base» mantém-se em toda a grelha (L de 2,00 a 3,50, nos dois sentidos, todos os tipos; #emph[lift] mínimo 3,50). Os 14 #emph[lifts] não são independentes: os limiares vizinhos partilham semanas, e não há IC.»
- #strong[Atributo, quase-alertas (A2):] «Um alerta com |#emph[z]| ≥ 3 persiste mais do que um quase-alerta (subida: 46,7% contra 41,2%; queda: 72,0% contra 58,6%). Os #emph[lifts] (3,72 contra 3,36 na subida; 4,00 contra 3,58 na queda) não decidem, porque as taxas de base são diferentes (|#emph[z]| < 3 e |#emph[z]| < 2). Em parte, a diferença vem da construção: a persistência mede-se face à mesma linha de base do #emph[z], e as séries têm inércia. Por isso, a frase não mostra que o limiar 3 seja melhor do que outro.»

Já se sabia a linha do percentil 90 do M2 (#ref(<tab-7-antecedencia>)), a fração de 11,5% a 30,0% de produtos marcados por corte e as 8 linhas de |#emph[z]| ≥ 3 (#ref(<tab-7-persistencia>)). São novos os outros 15 limiares do produto, os outros 6 do atributo e a comparação com os quase-alertas. Por tipo, só como descrição: na subida das cores, o #emph[lift] fica abaixo de 2 a partir de #emph[L] = 2,5, com 11 a 19 semanas avaliáveis, o que repete a cautela da #ref(<tab-7-persistencia>). Nenhum limiar é ótimo nem melhor do que o oficial: a curva descreve dados já vistos e não é validação, e sem uma função de custo dos alertas não há base para mudar o limiar. A curva completa, com os outros modelos e por tipo, está no #ref(<anexo-g>).

== Robustez da deteção: cortes de 2018 e referências simples
<sec-7-robustez>
A avaliação da #ref(<sec-7-5>) tinha três fragilidades:

- as origens de 2019 serviram para escolher os sinais;
- o M2 só era comparado com modelos do mesmo tipo (o M0 também é um HistGradientBoosting);
- a deteção por produto não tinha intervalos de confiança.

A experiência de robustez (P-06, `src/analise/experiencia_robustez.py`) responde às três, com hipóteses e regras de leitura fixadas antes de correr.

=== Desenho
- #strong[Cortes de 2018, nunca usados:] 2018-01-01, 2018-04-01, 2018-07-01 e 2018-10-01 (variante `retroativo_2018`), com 1~766 produtos de teste e entre 1~583 e 2~767 de treino. Os modelos e as regras são os de 2019.
- #strong[Duas referências sem #emph[boosting]:] a log-linear `R_LOGLINEAR_D14`, log1p(alvo) = #emph[a] + #emph[b] · log1p(talões D1–14), ajustada no treino de cada corte; e a regra `R_REGRA_D14`, que ordena pelos talões D1–14 (#emph[k] = 0 da curva de espera). A regra não está nas unidades do alvo, por isso só tem Spearman e precisão no top-10%. As duas respondem à pergunta «é preciso um modelo de #emph[boosting]?».
- #strong[IC de 95% por #emph[bootstrap] por conglomerado] (Davison & Hinkley, 1997): em cada corte sorteiam-se, com reposição, as semanas de lançamento da coorte de teste, e o mesmo sorteio serve todos os modelos (comparação emparelhada); 2~000 réplicas, semente 0, método dos percentis.
- #strong[Porquê conglomerados:] os produtos lançados na mesma semana partilham a estação, a coleção e o abastecimento, por isso os seus erros estão correlacionados. Sortear produtos um a um daria intervalos demasiado estreitos.
- #strong[Isolamento:] escreve só em `ml` (`robustez_deteccao`, `robustez_leitura` e as variantes novas de `avaliacao_deteccao`); não mexe nos alertas, nos factos nem nos dashboards.

=== Resultados
#figure(kind: table, caption: legenda[Médias dos 4 cortes por período][(`ml.avaliacao_deteccao`; top-10%: precisão no top-10%)])[
#show: cabecalho-duplo
#align(center)[#table(
    columns: 7,
    align: left,
    table.header(
      table.cell(rowspan: 2)[Modelo], table.cell(colspan: 3)[2018 (nunca usados)], table.cell(colspan: 3)[2019 (análise exploratória)],
      [WAPE], [Spearman], [Top-10%], [WAPE], [Spearman], [Top-10%],
    ),
    table.hline(),
    [Ingénuo], [0,574], [0,164], [0,139], [0,602], [0,191], [0,182],
    [M0], [0,509], [0,541], [0,304], [0,490], [0,552], [0,386],
    [M1], [0,502], [0,543], [0,320], [0,472], [0,550], [0,363],
    [#strong[M2]], [#strong[0,434]], [#strong[0,678]], [#strong[0,456]], [#strong[0,426]], [#strong[0,649]], [#strong[0,506]],
    [M3], [0,421], [0,684], [0,455], [0,431], [0,647], [0,481],
    [Log-linear (talões D1–14)], [0,471], [0,610], [0,506], [0,449], [0,560], [0,447],
    [Regra sem modelo (#emph[k] = 0)], [---], [0,610], [0,506], [---], [0,560], [0,447],
  )]

] <tab-7-robustez-medias>
A log-linear e a regra têm o mesmo Spearman e a mesma precisão no top-10%, porque a log-linear é monótona nos talões e ordena os produtos da mesma forma. A #ref(<fig-7-robustez>) mostra as diferenças entre modelos com os intervalos.

#figure(image("../figuras/fig7_robustez_ic.png", width: 100%), caption: legenda[Diferenças entre modelos com IC de 95%, cortes de 2018 e de 2019][(`ml.robustez_deteccao`). Na WAPE, valores negativos favorecem o modelo #emph[a]\; no Spearman e na precisão top-10%, os positivos. A regra só aparece no Spearman e no top-10%, e a log-linear só na WAPE, porque as duas ordenam da mesma forma.]) <fig-7-robustez>

#figure(kind: table, caption: legenda[Leituras pré-registadas e resultado][(regras de `docs/ideias.md`, P-04 a P-10; `ml.robustez_leitura`, `ml.comparacao_reviews` e os CSV das P-08 a P-10 no #ref(<anexo-g>))])[

#align(center)[#table(
    columns: 4,
    align: (left,left,left,left,),
    table.header([Pré-registo], [Regra fixada antes de correr], [Período], [Resultado],),
    table.hline(),
    [P-05], [o M2 tem WAPE menor do que o M0 em ≥ 3 de 4 cortes #strong[e] o IC da diferença exclui 0], [2019], [#strong[mantém-se]: 4 de 4; −0,064 \[−0,097; −0,041\]],
    [P-04 (M1 − M0)], [o Google Trends ajuda se o IC excluir 0 a favor em ≥ 2 de 3 métricas], [2019], [#strong[sem ganho consistente]: só a WAPE, −0,018 \[−0,036; −0,002\] (1 de 3)],
    [P-04 (M3 − M2)], [a mesma], [2019], [#strong[sem ganho consistente]: 0 de 3; WAPE +0,005 \[−0,009; +0,019\]],
    [H1 (P-06)], [o M2 tem WAPE menor do que o M0 em ≥ 3 de 4 cortes], [2018], [#strong[confirmada]: 3 de 4; −0,075 \[−0,102; −0,046\]],
    [H2 (P-06)], [a precisão top-10% do M2 é maior do que a da regra sem modelo, com o IC a excluir 0], [2018], [#strong[refutada]: −0,051 \[−0,117; +0,022\]; 0 de 4 cortes (regra 0,506; M2 0,456)],
    [Log-linear (P-06, descritiva)], [o M2 bate-a se tiver WAPE menor em ≥ 3 de 4 cortes], [2018], [#strong[bate]: 3 de 4; −0,037 \[−0,069; −0,002\]],
    [Log-linear (P-06, descritiva)], [a mesma], [2019], [#strong[bate]: 3 de 4; −0,023 \[−0,055; +0,021\], com o IC a incluir 0],
    [P-07 (reviews)], [as reviews melhoram a previsão se, juntas ao momentum, melhorarem o MAE em ≥ 5 de 9 combinações], [2019], [#strong[não melhoram]: 0 de 9 (#ref(<sec-7-reviews>))],
    [P-08 (monitorização)], [janela de 4 origens assinalada se o MAE do modelo ≥ o do sazonal ingénuo; duas hipóteses próprias: #emph[a] ≤ 0,25 nas séries que batem a referência em 2019 e #emph[s] ≥ 0,50 no período seguinte], [2019 e 2019-12-23 a 2020-02], [#strong[o mecanismo comporta-se como descrito]: #emph[a] = 16,4% (100 de 611), #emph[s] = 58,6% (17 de 29); não é validação (#ref(<sec-7-7>))],
    [P-09 (H3)], [o momentum a 1 semana bate o sazonal ingénuo com o IC a excluir 0 em ≥ 2 de 3 tipos; refutada com menos de 2 tipos com ganho > 0], [2.º semestre de 2018], [#strong[refutada]: ganho > 0 só na categoria, +0,034 \[−0,039; +0,083\] (#ref(<sec-7-3>))],
    [P-10], [o M2 ordena melhor do que a decisão revelada da empresa se a diferença for > 0 com o IC a excluir 0 nas 4 células (2 anos × Spearman e top-10%)], [2018 e 2019], [#strong[confirmada]: 4 de 4 células; a de menor margem é 2019, top-10%: +0,092 \[+0,004; +0,184\]],
  )]

] <tab-7-leituras>
Pela regra da P-06, cada hipótese é «confirmada», «não confirmada com significância» (no sentido esperado, com o IC a incluir 0) ou «refutada». A H2 ficou no sentido contrário, por isso é #strong[refutada], mesmo com o IC a incluir 0. Fica escrita como saiu: a regra foi fixada antes, e mudá-la depois de ver os números seria escolher o resultado.

=== Leitura
- #strong[O ganho dos talões sobre o modelo base é robusto.] Repete-se em 2018, com o IC a excluir 0 nas três métricas (WAPE, Spearman e top-10%), e em 2019.
- #strong[O M2 não é só os talões, mas os talões fazem mais de metade da descida.] Nos cortes de 2019, a WAPE passa de 0,490 no M0 (sem talões) para 0,449 na log-linear (só os talões D1–14) e 0,426 no M2 (os talões com os atributos e o abastecimento); em 2018, de 0,509 para 0,471 e 0,434 (#ref(<tab-7-robustez-medias>)). A última descida, do M2 face à log-linear, tem o IC a excluir o 0 em 2018 e a incluí-lo em 2019 (#ref(<tab-7-leituras>)), e mistura duas mudanças: o HGB e as outras variáveis.
- #strong[No top-10%, a vantagem sobre a regra sem modelo não é robusta.] Em 2018, ordenar pelos talões D1–14 põe mais produtos no top-10% real do que o M2 em 3 dos 4 cortes e empata no de janeiro; o M2 não fica à frente em nenhum. Em 2019, o M2 fica à frente, sem significância (+0,059 \[−0,022; +0,143\]).
- #strong[O M2 ordena melhor o sortido todo e prevê melhor a quantidade.] No Spearman, bate a regra nos dois anos com o IC a excluir 0 (2018: +0,067 \[+0,032; +0,091\]; 2019: +0,089 \[+0,041; +0,147\]). Na WAPE, bate a log-linear com os mesmos talões.
- #strong[O Google Trends continua sem ganho claro.] Em 2018, o M1 − M0 na WAPE dá −0,007 \[−0,023; +0,010\], e o M3 − M2 dá −0,013 \[−0,027; +0,000\], com o IC a tocar o 0.
- #strong[Consequência para a ZAZA.] A antecedência de 14 dias (#ref(<sec-7-antecedencia>)) é um resultado dos cortes de 2019, e mesmo aí o IC da diferença à regra admite 0 dias. O valor do M2 está na quantidade prevista e na ordenação de todo o sortido, que servem o planeamento e a reposição, e ordena melhor do que a distribuição que a empresa já tinha decidido até ao dia 14 (P-10, abaixo). Para escolher só os 10% de topo, uma regra simples sobre os talões D1–14 é uma alternativa à altura, e mais fácil de explicar.

=== O M2 contra a decisão revelada da empresa (P-10)
A referência mais exigente do ponto de vista do negócio é a decisão que a empresa já tinha tomado. A P-10 (`src/analise/experiencia_empresa_d14.py`), registada a 14/12/2026 antes de correr, compara o M2 com a #strong[decisão revelada] da empresa: ordenar os produtos de teste pelo stock reposto até D+14 (`R_EMPRESA_D14`), nos mesmos 8 cortes e com o mesmo #emph[bootstrap] por conglomerado da P-06. A regra é a da P-06, sem condição de cortes, aplicada a cada uma das 4 células período × métrica (Spearman e precisão no top-10%): a célula fica confirmada se a diferença M2 − referência for positiva com o IC a excluir 0, e a hipótese só fica confirmada com as 4 células confirmadas. A ordenação pelo stock tem Spearman de 0,577 e precisão no top-10% de 0,345 em 2018 (0,572 e 0,414 em 2019), contra 0,678 e 0,456 do M2 (0,649 e 0,506; #ref(<tab-7-robustez-medias>)). O texto que a regra escreve:

«O M2 ordena melhor do que a decisão revelada da empresa, nos dois anos e nas duas métricas: 2018, Spearman: o M2 ordena melhor do que a decisão revelada (diferença +0,100 \[IC 95% +0,062; +0,135\]; melhor em 4 de 4 cortes); 2018, precisão no top-10%: o M2 ordena melhor do que a decisão revelada (diferença +0,110 \[IC 95% +0,037; +0,184\]; melhor em 4 de 4 cortes); 2019, Spearman: o M2 ordena melhor do que a decisão revelada (diferença +0,077 \[IC 95% +0,043; +0,116\]; melhor em 4 de 4 cortes); 2019, precisão no top-10%: o M2 ordena melhor do que a decisão revelada (diferença +0,092 \[IC 95% +0,004; +0,184\]; melhor em 3 de 4 cortes).»

Os cortes não são novos: os de 2019 orientaram o desenho e os de 2018 já tinham sido usados na P-06, com o M0 e o M2 publicados. O M2 também usa o stock e as lojas abastecidas entre as suas variáveis, por isso o resultado era o provável; só a ordenação pelo stock é nova. O stock até D+14 inclui reposições das duas primeiras semanas, que já podem reagir às vendas. Por isso, o resultado não se apresenta como validação em dados novos. A célula de 2019 no top-10% cumpre a regra com margem pequena (limite inferior do IC em +0,004; o M2 é melhor em 3 dos 4 cortes), e a leitura segue a regra registada. Descritivo, sem regra: o M0, que já usa o stock e as lojas abastecidas, fica abaixo da ordenação pelo stock sozinho nas 4 células, e só no Spearman de 2018 o IC exclui 0 (−0,036 \[−0,074; −0,009\]). Os valores por corte e as diferenças estão no #ref(<anexo-g>).

== Experiências complementares (pré-registadas)
<sec-7-complementares>
Depois da auditoria final, o grupo registou em `docs/ideias.md` (commits `8abf2e7` e `e722cf5`, de 14/12/2026) um programa de experiências complementares, cada uma com o desenho, o que já se sabia e a regra ou a frase de leitura fixados #strong[antes] do código que a executa; a data dos commits serve de prova. As experiências desta secção correram a 15/12/2026 (a P-21 a 14/12/2026), cada uma com uma só execução publicada (a primeira tentativa da P-17 parou num erro de programação, sem nenhum resultado, e repetiu-se depois da correção), com regras comuns:

- só leem o DW, com `SELECT`, e gravam CSV, sem escrever no DW principal nem na base de demonstração. O resumo MD5 de 8 tabelas de resultados, tirado antes e depois de cada execução, coincidiu sempre;
- publicam-se seja qual for o sentido do resultado, em subsecções à parte, e não substituem os resultados principais: nenhuma leitura das P-04 a P-07 muda;
- cada execução teve uma revisão cética, que conferiu o desenho com o registo, recalculou os números a partir dos CSV e repetiu a execução (CSV iguais byte a byte). As correções da revisão não mudaram nenhum número nem nenhuma leitura;
- nenhuma é validação em dados novos: todas reusam períodos, cortes ou linhas já vistos, e cada texto diz o que já se sabia antes de correr.

A #ref(<tab-7-complementares>) resume as leituras e diz onde está cada uma. A P-13 (fim dos lançamentos e degradação do momentum em 2020) foi retirada antes do registo, porque as duas condições da sua regra já eram prováveis antes de correr: a hipótese fica «não testada» (#ref(<cap-9>)).

#figure(kind: table, caption: legenda[Experiências complementares de 14 e 15/12/2026: leitura e onde está][(registos em `docs/ideias.md`; CSV no #ref(<anexo-g>), menos os das P-14 a P-18, que ficam em `docs/auditoria/2026-12-14-excelencia/`, e os da P-21, em `docs/auditoria/evidencias/`)])[

#align(center)[#table(
    columns: (auto, 1.4fr, 0.8fr, 1.6fr, 0.8fr),
    align: (left, left, left, left, left),
    table.header([Registo], [Pergunta], [Tipo], [Leitura], [Onde]),
    table.hline(),
    [P-08], [Uma regra fixa de monitorização assinala poucas janelas onde o modelo bate a referência e muitas no período desfavorável?], [duas hipóteses (#emph[a] e #emph[s])], [o mecanismo comporta-se como descrito (#emph[a] = 16,4%, #emph[s] = 58,6%); não é validação], [#ref(<sec-7-7>), #ref(<cap-9>), G.6],
    [P-09], [O ganho do momentum a 1 semana repete-se no 2.º semestre de 2018?], [hipótese H3], [#strong[refutada]], [#ref(<sec-7-3>), G.7],
    [P-10], [O M2 ordena melhor do que a decisão revelada da empresa (stock até D+14)?], [hipótese], [confirmada nas 4 células], [#ref(<sec-7-robustez>), G.8],
    [P-11], [Como mudam os alertas com outros limiares?], [descritiva, com frases fixadas], [M2: precisão de 23,4% a 44,7% entre #emph[P] = 0,80 e 0,95; persistência acima da base em toda a grelha], [#ref(<sec-7-antecedencia>), G.9],
    [P-12], [O intervalo empírico do M2 cobre o nível nominal?], [regra de leitura, sem hipótese], [80%: calibrado em 2018; cobre menos em 2019 (74,5%), sem assimetria clara], [nesta secção, G.10],
    [P-14], [Quanto varia o ganho por atributo de origem para origem?], [descritiva], [«em #emph[x] de #emph[n] origens…» por painel], [#ref(<sec-7-3>)],
    [P-15], [Que grupo de variáveis pesa mais no M2?], [descritiva], [os talões, em 2018 e em 2019, nas duas medidas], [nesta secção],
    [P-16], [Que sazonalidade anual têm as séries por atributo?], [descritiva], [moderada nos três tipos], [#ref(<sec-7-3>)],
    [P-17], [As leituras dependem dos hiperparâmetros e do tamanho do treino?], [descritiva, com regras sem IC], [P-05 e H1 robustas à configuração; H2 refutada em todas; o tamanho não explica a H2], [nesta secção],
    [P-18], [Onde erra mais o M2?], [descritiva], [só números, sempre com o #emph[n]], [nesta secção],
    [P-21], [O alvo e o IC publicados reproduzem-se por outro caminho de código?], [verificação], [igual; reprodução exata], [#ref(<sec-8-5>)],
  )]

] <tab-7-complementares>
=== Intervalos de previsão empíricos do M2 (P-12)
Todas as previsões do sistema são pontuais (#ref(<sec-7-8>)), e as decisões de reforçar uma reposição ou ajustar quantidades precisariam de um intervalo com cobertura medida. A P-12 (`src/analise/experiencia_intervalos.py`) construiu, para o M2, um #strong[intervalo empírico pelos resíduos fora da dobra]: em cada corte, os quantis dos resíduos r = log1p(#emph[y]) − log1p(ŷ fora da dobra) do treino somam-se à previsão na escala log1p, para os níveis de 80% e 95%. Não é a predição conformal por divisão nem o CV+, e não tem a cobertura mínima em amostra finita que esses métodos provam: sem permutabilidade entre o treino e as coortes seguintes, a cobertura nominal não é esperada, e é isso que se mede. A regra, aplicada à média das coberturas dos 4 cortes de cada ano: no intervalo de 80%, «calibrado» com a cobertura em \[75%; 85%\] e «cobre menos do que o nominal» abaixo de 75%. Quando cobre menos, a posição das falhas diz se a deriva de nível das coortes de 2019 a explica: com pelo menos 2/3 das falhas acima do intervalo, sim; com no máximo 1/3, não; entre os dois, «sem assimetria clara». O intervalo de 95% lê-se da mesma forma, com a banda \[92,5%; 97,5%\], como leitura secundária. O texto que a regra escreve:

«Intervalo empírico pelos resíduos fora da dobra, M2 (parte A). O registo já esperava, antes de correr, que em 2019 o intervalo cobrisse menos do que o nominal (as coortes de 2019 venderam mais do que o histórico), e os 8 cortes já tinham servido às métricas pontuais (P-05 e P-06). 2018, intervalo de 80%: calibrado (cobertura média de 79,8%; 4 de 4 cortes em \[75%; 85%\]). 2019, intervalo de 80%: cobre menos do que o nominal (cobertura média de 74,5%; 2 de 4 cortes em \[75%; 85%\]); das 508 falhas dos 4 cortes, 212 ficam acima e 296 abaixo do intervalo (41,7% acima): cobre menos, sem assimetria clara: a ligação à deriva não se sustenta. Leitura secundária, intervalo de 95%: em 2018, calibrado (cobertura média de 94,7%; 3 de 4 cortes em \[92,5%; 97,5%\]); em 2019, cobre menos do que o nominal (cobertura média de 90,2%; 2 de 4 cortes na banda); das 204 falhas, 67 ficam acima e 137 abaixo (32,8% acima): cobre menos, sobretudo por vendas abaixo do intervalo: a deriva de nível não explica a falta de cobertura. A parte B (atributo) não foi executada.»

#figure(kind: table, caption: legenda[Intervalos empíricos do M2: médias dos 4 cortes de cada ano (P-12)][(`G_intervalos_previsao.csv`; IS: #emph[interval score], dividido pela média de #emph[y] do corte)])[

#align(center)[#table(
    columns: 7,
    align: (left, left, left, left, left, left, left),
    table.header([Ano], [Nível], [Cobertura média], [Cortes na banda], [Falhas acima / abaixo], [IS ÷ média de #emph[y]], [Leitura]),
    table.hline(),
    [2018], [80%], [79,8%], [4 de 4], [189 / 172], [2,25], [calibrado],
    [2019], [80%], [74,5%], [2 de 4], [212 / 296], [2,20], [cobre menos, sem assimetria clara],
    [2018], [95%], [94,7%], [3 de 4], [63 / 28], [3,76], [calibrado],
    [2019], [95%], [90,2%], [2 de 4], [67 / 137], [3,92], [cobre menos, sobretudo por vendas abaixo],
  )]

] <tab-7-intervalos>
Duas leituras de 2019 ficam perto de um limite da regra e publicam-se como saem: a cobertura de 74,45% contra 75%, e 67 falhas acima em 204 contra o limite de 68 (1/3). A falta de cobertura concentra-se no corte de janeiro de 2019 (55,9% no intervalo de 80%, com 186 das 237 falhas abaixo); a regra lê a média dos 4 cortes e não exclui nenhum. No intervalo de 80%, o fator inferior vai de 0,47 a 0,52 e o superior de 1,88 a 2,01: um intervalo de cerca de metade a duas vezes (1 + ŷ). A largura e o #emph[interval score] (Gneiting & Raftery, 2007) são só descritivos, e as coberturas não têm IC, porque os produtos do mesmo corte partilham semanas de lançamento e choques de procura. O intervalo não entra em `fact_previsao` nem nos dashboards; os valores por corte estão no #ref(<anexo-g>).

=== Importância por permutação agrupada no M2 (P-15)
A ablação já mostrava o peso dos talões: nos cortes de 2019, a WAPE é 0,490 no M0 (sem talões), 0,449 na log-linear (só os talões) e 0,426 no M2 (#ref(<sec-7-robustez>)). A P-15 reparte esse peso dentro do M2: em cada corte, as linhas do teste de um grupo de variáveis de cada vez (talões, abastecimento, atributos, mês) são permutadas 20 vezes, com as mesmas permutações para todos os grupos, e mede-se quanto piora a WAPE (ΔWAPE) e o Spearman (ΔSpearman). A frase fixada: em 2018 e em 2019, o grupo com maior ΔWAPE média no M2 é o dos #strong[talões] (0,195 e 0,206), e é o mesmo no ΔSpearman (0,425 e 0,436). Era o esperado depois da ablação, por isso não é uma prova à parte. A permutação mede a dependência do modelo, não causalidade, e os grupos sobrepõem-se por construção (a venda por loja e a venda sobre o stock dividem os talões pelo abastecimento): as importâncias não se somam, e a do abastecimento fica subestimada.

=== Sensibilidade aos hiperparâmetros e curva de aprendizagem (P-17)
A configuração do HistGradientBoosting veio do teste 2a da análise exploratória e nunca tinha sido variada (#ref(<tab-7-decisoes>)). A P-17 repete o M0 e o M2 nos 8 cortes com 11 configurações (taxa de aprendizagem de 0,025, 0,05 e 0,1 com 150, 300 e 600 iterações, mais 10 e 40 exemplos mínimos por folha na configuração oficial) e mede, nos cortes de 2019, o efeito do tamanho do treino, com subamostras de 25%, 50% e 75% e com os tamanhos dos cortes de 2018 (5 sementes). Já se sabia que, com as margens oficiais, a parte da WAPE era quase previsível. Pelas regras registadas:

- a P-05, nos cortes de 2019, e a H1, nos de 2018, são #strong[robustas à configuração]: o M2 tem WAPE menor do que o M0 em 4 dos 4 cortes de 2019 e em 3 dos 4 de 2018, nas 11 configurações. É uma leitura sem IC, mais fraca do que a oficial, e não a substitui;
- «a H2 fica refutada em todas as configurações»: a diferença M2 − regra na precisão no top-10% de 2018 vai de −0,075 a −0,034, com 0 cortes a favor do M2 em todas;
- «o tamanho do treino, sozinho, não explica a H2»: com os tamanhos de 2018, a precisão no top-10% do M2 em 2019 é 0,461, acima dos 0,447 da regra.

Nenhuma configuração é «melhor» para efeitos do relatório, e a oficial não muda: adotar outra seria escolher pelo teste. A curva mede só o tamanho do treino, não a composição: uma subamostra de 2019 tem produtos recentes que o treino de 2018 não tinha.

=== Erros por segmento (P-18)
A P-18 mede os erros do M2 em três segmentações fixadas antes de correr, sempre com o #emph[n]: as categorias com pelo menos 30 produtos de teste no ano (S1), os tercis do volume previsto pelo M2 dentro de cada corte (S2) e as categorias raras no treino, com menos de 20 produtos (S3). Uma diferença só se comenta se aparecer nos dois anos e no mesmo sentido, e só como descrição (#ref(<tab-7-segmentos>)):

- no M2, o tercil de menor volume previsto (T1) tem a maior WAPE e o do meio (T2) a menor, nos dois anos, e o viés é mais negativo no T1 e fica perto de 0 no T3. Os tercis definem-se pela própria previsão do M2, por isso a ordem descreve-se, mas não se explica. No M0, a WAPE segue a mesma ordem dos tercis;
- nas categorias raras, a WAPE do M2 é maior e o seu Spearman menor, nos dois anos, e o Spearman da regra é maior;
- no atributo, o `A_MOMENTUM` tem ganho positivo a 1 semana, nas origens de 2019, em 17 de 22 categorias, 10 de 10 cores e 16 de 22 tecidos; não há teste de sinal, porque os termos partilham choques.

#figure(kind: table, caption: legenda[Erros do M2 por tercil do volume previsto e por raridade da categoria (P-18)][(4 cortes juntos de cada ano; com os cortes juntos, o Spearman mistura coortes; `E52e_erros_segmento.csv`)])[

#align(center)[#table(
    columns: 7,
    align: (left, left, left, left, left, left, left),
    table.header([Segmento], [Ano], [#emph[n]], [WAPE do M2], [Viés do M2], [Spearman do M2], [Spearman da regra]),
    table.hline(),
    [T1 (menor volume previsto)], [2018], [590], [0,464], [−0,286], [0,550], [0,279],
    [], [2019], [629], [0,511], [−0,259], [0,556], [0,483],
    [T2], [2018], [587], [0,377], [−0,122], [0,437], [0,409],
    [], [2019], [627], [0,349], [−0,117], [0,509], [0,352],
    [T3 (maior volume previsto)], [2018], [589], [0,461], [−0,005], [0,453], [0,412],
    [], [2019], [629], [0,436], [+0,013], [0,419], [0,359],
    [Categoria não rara], [2018], [1~659], [0,434], [−0,077], [0,704], [0,625],
    [], [2019], [1~835], [0,419], [−0,075], [0,679], [0,605],
    [Categoria rara], [2018], [107], [0,471], [−0,211], [0,678], [0,797],
    [], [2019], [50], [0,617], [+0,019], [0,616], [0,686],
  )]

] <tab-7-segmentos>
Já se sabia o viés global negativo do produto (#ref(<tab-7-5>)); os segmentos são novos. Com poucas dezenas de produtos por célula e cerca de 15 categorias × 3 métricas × 2 modelos × 2 anos, muitas diferenças são ruído, e nada é causal. O viés negativo mistura a retransformação de log1p sem correção e a deriva de nível das coortes de 2019, e não se atribui a uma só. As categorias do S1, sem comentário, estão no CSV da experiência.

== Google Trends: hipótese testada e resultado negativo
<sec-7-6>
#strong[Hipótese.] O interesse de pesquisa por uma categoria, cor ou tecido antecipa a procura desse atributo.

#strong[Como foi testada.] O Google Trends entrou como variável:

- na deteção precoce (M1 e M3), com o nível e a variação homóloga dos três atributos do produto, só de semanas terminadas e reescalado em cada origem (ADR-0021);
- na previsão por atributo (`A_GT` e `A_MOMENTUM_GT`), com o interesse homólogo da semana #emph[t] − 7.

As variantes foram avaliadas com as mesmas regras e nas mesmas linhas que os outros modelos.

#strong[Resultado.]

#figure(kind: table, caption: [Efeito do Google Trends])[

#align(center)[#table(
    columns: 3,
    align: (left,left,left,),
    table.header([Tarefa], [Comparação], [Resultado],),
    table.hline(),
    [Deteção precoce (2019)], [M1 vs M0], [WAPE melhor (0,472 vs 0,490), com o IC a excluir 0; Spearman e top-10% piores, com o IC a incluir 0],
    [Deteção precoce (2019)], [M3 vs M2], [pior em média nas três métricas; nenhuma diferença com o IC a excluir 0],
    [Deteção precoce (2018)], [M1 vs M0; M3 vs M2], [WAPE −0,007 \[−0,023; +0,010\] e −0,013 \[−0,027; +0,000\]: sem ganho claro],
    [Previsão por atributo], [Google Trends vs sazonal ingénuo], [pior em 8 dos 9 casos; em 7, o IC exclui o 0],
    [Previsão por atributo], [momentum + Google Trends vs momentum], [pior em 8 das 9 combinações; único ganho de +0,0004 (tecido, 4 semanas); na cor perde nos três horizontes (−0,015, −0,029 e −0,022)],
  )]

] <tab-7-16>
Pela regra pré-registada (P-04), o Google Trends só «ajudava» no produto se o IC excluísse 0 a favor em pelo menos 2 das 3 métricas. Não aconteceu em nenhum dos dois pares (#ref(<tab-7-leituras>)). A correção da escala mudou os números do M1 e do M3, mas não a conclusão (#ref(<tab-7-correcoes>)).

#strong[Conclusão: o Google Trends não demonstrou utilidade preditiva] neste conjunto de dados, o que confirma a análise exploratória (testes placebo com efeito nulo). Há várias razões possíveis, que não foi possível separar:

- o índice é relativo a cada termo e não mede volume;
- a região e a data da recolha são desconhecidas;
- alguns termos são ambíguos;
- a série termina em 2019-12-16.

#strong[Confronto com a literatura sobre os mesmos dados.] Skenderi et al. (2022) escrevem que a eficácia do Google Trends em previsões de moda rápida «has been demonstrated before» (p. 2242) e citam dois trabalhos:

- Silva et al. (2019) preveem a própria série do Google Trends da Burberry, não vendas, e reconhecem que, sem dados de vendas, não sabem se as pesquisas vêm de quem quer comprar;
- o GTM-Transformer (Skenderi et al., 2024), do mesmo grupo de autores, prevê as vendas de produtos novos ainda sem vendas observadas. Consulta o Google Trends pelos três atributos textuais (categoria, cor e tecido), nas 52 semanas até ao lançamento, normalizado nessa janela e com a média de 10 descargas. Sem o índice, a WAPE a 6 semanas sobe de 55,2% para 56,7%: um ganho de 1,5 pontos, medido numa só partição (os 497 produtos mais recentes) e sem IC.

O cenário do GTM, sem vendas observadas, corresponde ao M1 contra o M0. Aqui também há ganho na WAPE nos cortes de 2019 (−0,018 \[−0,036; −0,002\]), mas não no Spearman nem no top-10%, e a P-04 exige duas das três métricas; nos cortes de 2018, o IC da WAPE inclui o 0. Só a direção se compara: as WAPE vêm de outra fonte, outro grão, outro horizonte e outra partição (decisão D-13, #ref(<sec-9-5>)). Com os talões dos primeiros 14 dias (M3 contra M2), o Google Trends não acrescenta nada em 2019 (0 de 3 métricas), e em 2018 o IC da WAPE toca o 0. Na previsão por atributo, é pior do que o sazonal ingénuo em 8 dos 9 casos. A escala das variáveis do M1 e do M3 partilha com a do GTM a propriedade essencial, só usar semanas anteriores à previsão (ADR-0021), mas não a construção: aqui, uma só descarga, reescalada ao máximo de todas as semanas terminadas desde 2015-10-05.

Uma leitura compatível com estes resultados, que não foi testada: nos exemplos de Choi e Varian (2012), o Google Trends ajuda a «prever o presente», isto é, a estimar o valor atual de indicadores agregados, como as vendas de automóveis ou os pedidos de subsídio de desemprego, contra modelos autorregressivos sazonais simples. Na deteção precoce, o único ganho com o IC a excluir o 0 apareceu sem vendas do produto; com 14 dias de talões, esse presente já é observado.

O índice mantém-se no sistema #strong[só como informação descritiva]: o dashboard 5 mostra-o ao lado da procura, com a indicação explícita de que a utilidade preditiva não foi demonstrada. Mostra-o na escala da fonte, que é cópia fiel do ficheiro; só as variáveis dos modelos por produto usam a escala reescalada.

== Reviews da Amazon: hipótese testada e resultado negativo
<sec-7-reviews>
#strong[Hipótese.] A opinião online sobre uma categoria, cor ou tecido antecipa a procura desse atributo. As reviews da categoria Amazon_Fashion do Amazon Reviews 2023 (Hou et al., 2024) são a fonte semiestruturada do sistema: ficam em MongoDB e chegam ao DW como `dw.fact_opiniao_atributo`, ao grão atributo × semana (Capítulos #ref(<cap-5>, supplement: none) e #ref(<cap-6>, supplement: none)). A ligação faz-se só por atributo, pelo termo encontrado no texto do produto. São clientes da Amazon dos EUA, não da ZAZA: as reviews medem a opinião online sobre o atributo, nunca a procura da empresa.

#strong[Desenho.] A experiência (`src/analise/experiencia_reviews.py`) usa os termos, as origens, os horizontes e a avaliação emparelhada da previsão por atributo (#ref(<sec-7-3>)):

- #strong[sinal:] variação homóloga da média das quotas semanais das últimas 4 semanas (quota = reviews do atributo ÷ reviews de vestuário da semana), construída como o interesse homólogo do Google Trends. A quota retira o crescimento da própria plataforma;
- #strong[disponibilidade:] uma review da semana #emph[s] só entra quando a semana termina, e o sinal na origem #emph[t] é o da semana #emph[t] − 7, como os outros (#ref(<sec-7-4>));
- #strong[modelos:] sem sinal não há previsão, por isso a comparação fica com 5~853 das 6~836 linhas do momentum;
  - `A_REV`: sazonal ingénuo + sinal;
  - `A_MOMENTUM_REV`: momentum + sinal;
  - `A_MOMENTUM_AMOSTRA_REV`: o `A_MOMENTUM` só nas linhas onde há sinal, para comparar os dois na mesma amostra;
- #strong[isolamento:] os resultados ficam em `ml.comparacao_reviews`, e a dimensão dos modelos, o facto das previsões e `ml.comparacao_atributo` não mudam.

#strong[Correção antes da execução final (P-07).] A auditoria final encontrou falsos negativos no filtro de vestuário. Títulos como «Dress with Belt», «Boot Cut Jeans» ou «Scarf Neck Blouse» eram excluídos por uma palavra de acessório, e «long-sleeve», com hífen, não correspondia ao termo «long sleeve». Com exceções às exclusões e o hífen tratado como espaço, as correspondências passaram de 596~458 para 605~837 (+1,6%) e o facto de 6~402 para 6~433 linhas. A regra de leitura foi registada antes: as reviews melhoram a previsão se, juntas ao momentum, melhorarem o MAE em pelo menos 5 das 9 combinações tipo × horizonte.

#figure(kind: table, caption: legenda[Ganho de MAE das reviews face ao sazonal ingénuo, origens de 2019 (IC 95%)][(execução final, com a P-07; `ml.comparacao_reviews`). «Momentum (mesma amostra)» é o `A_MOMENTUM_AMOSTRA_REV`; «momentum + reviews», o `A_MOMENTUM_REV`; «só reviews», o `A_REV`. Positivo: melhor do que o sazonal ingénuo.])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Tipo], [Modelo], [h = 1], [h = 4], [h = 8],),
    table.hline(),
    [Categoria], [Momentum (mesma amostra)], [+0,117 \[+0,062; +0,167\]], [+0,064 \[+0,036; +0,097\]], [+0,037 \[+0,012; +0,062\]],
    [], [Momentum + reviews], [+0,106 \[+0,047; +0,157\]], [+0,039 \[+0,007; +0,069\]], [+0,019 \[−0,014; +0,040\]],
    [], [Só reviews], [−0,023 \[−0,040; −0,008\]], [−0,041 \[−0,084; −0,014\]], [−0,015 \[−0,034; +0,006\]],
    [Cor], [Momentum (mesma amostra)], [+0,060 \[+0,030; +0,089\]], [+0,007 \[−0,014; +0,025\]], [−0,002 \[−0,012; +0,010\]],
    [], [Momentum + reviews], [+0,055 \[+0,024; +0,083\]], [−0,014 \[−0,041; +0,010\]], [−0,029 \[−0,050; −0,008\]],
    [], [Só reviews], [−0,023 \[−0,053; −0,002\]], [−0,045 \[−0,069; −0,022\]], [−0,024 \[−0,041; −0,009\]],
    [Tecido], [Momentum (mesma amostra)], [+0,054 \[−0,005; +0,099\]], [−0,004 \[−0,039; +0,029\]], [−0,024 \[−0,049; +0,004\]],
    [], [Momentum + reviews], [+0,051 \[−0,004; +0,096\]], [−0,012 \[−0,052; +0,027\]], [−0,029 \[−0,057; −0,007\]],
    [], [Só reviews], [−0,031 \[−0,054; −0,011\]], [−0,045 \[−0,073; −0,022\]], [−0,032 \[−0,051; −0,014\]],
  )]

] <tab-7-reviews>
#strong[Conclusão: as reviews não melhoram a previsão.]

- Pela regra registada, juntar o sinal ao momentum melhora o MAE em #strong[0 das 9] combinações: o ganho desce em todas, entre 0,002 e 0,027.
- Sozinho, o sinal é pior do que o sazonal ingénuo nas 9 combinações, com o intervalo todo abaixo de 0 em 8.
- A versão anterior, sem a correção do filtro (09/11/2026), dava a mesma conclusão: 9 de 9 piores, entre 0,002 e 0,024.

Há razões possíveis, que não foi possível separar:

- a ligação é só por atributo, com clientes de outro mercado e de outra plataforma;
- a correspondência faz-se pelo texto, com listas fixas em inglês. Numa amostra de 100 correspondências, marcada em parte com um modelo de linguagem, a precisão foi de 96% \[90,2%; 98,4%\], mas a amostra só mede os falsos positivos;
- um anúncio pode juntar várias cores, e uma review contada numa cor pode ser de outra variante;
- 21 dos 88 termos não aparecem nas reviews de vestuário, e no tecido só 2 séries têm volume suficiente.

Como o Google Trends, as reviews ficam como #strong[informação descritiva] da opinião por atributo, na vista `dw.vw_opiniao_atributo`. Não têm cartões analíticos no Metabase, para não sugerir um uso que não têm; a sua qualidade (regras Q11–Q13) e as suas cargas aparecem no dashboard 6. É um resultado negativo útil: mostra que a integração de uma fonte semiestruturada funciona e que a pergunta foi testada com o mesmo rigor das outras fontes.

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
    [Acesso], [`SELECT` em 17 objetos do esquema `dw`: 4 dimensões, os factos `fact_tendencia_atributo`, `fact_previsao` e `fact_interesse_pesquisa`, `vw_avaliacao_modelo` e 9 vistas próprias, incluindo `vw_loja_semana` (D-12), `vw_execucoes_falhadas` e `vw_monitorizacao_modelo` (ADR-0025)],
    [Sem acesso], [linhas de talão (`fact_compra`), relatório e reposições ao nível do par, `dim_loja`, reviews (`fact_opiniao_atributo`) e esquemas `raw`, `stg`, `ml` e `ctl`. Os dados por loja só chegam agregados por loja e semana, pela vista `vw_loja_semana`],
    [Vistas para os dashboards (`11_vistas_bi.sql`, `15_vista_loja_semana.sql` e `18_operacao_monitorizacao_e_lojas.sql`)], [totais semanais de talões e de relatório #strong[em vistas separadas]\; comparação de modelos com rótulo de validade; qualidade e cargas só agregadas; loja × semana sem identificadores de clientes; execuções a rever e janelas da monitorização dos modelos],
    [Aplicação], [partilha pública desligada; uma coleção por dashboard e um grupo por perfil (D-12); os grupos sem administração só veem os seus dashboards, sem SQL nativo nem descargas; portas publicadas só em `127.0.0.1`],
  )]

] <tab-7-17>
Os testes confirmam 13 tentativas recusadas (ler tabelas técnicas, incluindo `dim_loja`; `INSERT`, `UPDATE`, `DELETE` e `CREATE`), mesmo forçando uma transação de escrita.

#strong[Dashboards como código.] As 49 consultas estão em `database/queries/01–07_*.sql` e a disposição em `src/metabase/dashboards.py`. O script `src/metabase/provisionar.py` cria ou atualiza os dashboards, as coleções, os grupos e as contas por perfil pela API do Metabase, de forma idempotente. Assim, os dashboards recriam-se num ambiente novo e podem ser testados fora do Metabase. Na execução de 2026-12-10, o provisionamento demorou 459 s.

=== Os sete dashboards
Há um dashboard por requisito de suporte à decisão (RSD), como no projeto NextByte. Os requisitos e os perfis são descritos no #ref(<cap-4>). O dashboard 7 e as contas por perfil entraram a 10/11/2026 (decisão D-12, ADR-0020). Há ainda um oitavo dashboard, «Micro-lotes», que lê a base de demonstração e só existe com ela (#ref(<sec-7-microlotes>)).

- Cada dashboard fica numa coleção própria do Metabase, com os seus cartões.
- Cada perfil tem um grupo e uma conta de demonstração, e só lê as coleções dos dashboards em que é utilizador principal ou secundário (#ref(<tab-4-10>)). Foi verificado entrando com cada uma das 7 contas.

#figure(kind: table, caption: legenda(sep: [. ])[Dashboards][Os perfis principais seguem a #ref(<tab-4-10>)\; os secundários também têm acesso.])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([\#], [Requisito], [Perfis principais], [Conteúdo], [Cartões],),
    table.hline(),
    [1], [#strong[RSD1] --- acompanhar a procura por categoria, cor e tecido e detetar subidas ou quedas anómalas], [direção, gestor de categoria], [intensidade semanal, crescimento homólogo e momentum, situação de cada atributo na última semana (ordenada pelo alerta), semanas anómalas], [8],
    [2], [#strong[RSD2] --- identificar aos 14 dias os produtos promissores], [gestor de categoria, planeamento e reposição], [produtos avaliados e em alerta, % sinalizados, precisão dos alertas, cobertura, métricas por corte (com sMAPE e RMSE), lista de alertas com a coluna «Ficou no top-10% real?»], [10],
    [3], [#strong[RSD3] --- comparar previsões e valores observados], [planeamento, cientista de dados], [nível atributo (MAE do modelo e do sazonal ingénuo, séries por horizonte) e, em secção separada, nível produto], [6],
    [4], [#strong[RSD4] --- escolher modelos com base na avaliação], [cientista de dados (a direção é secundária)], [ganhos com IC, MASE, tabela emparelhada com conclusão, monitorização das últimas 4 origens face ao sazonal ingénuo, métricas por produto (com sMAPE e RMSE), quadro «exploratório vs DW»], [6],
    [5], [#strong[RSD5] --- comparar procura e interesse de pesquisa (#strong[descritivo])], [marketing], [qualidade da série, intensidade e Google Trends em eixos separados, talões e relatório em gráficos separados], [5],
    [6], [#strong[RSD6] --- confiar nos dados], [engenheiro de dados, analista BI], [aviso de execuções a rever, data de referência, quarentena por regra (Q01–Q13, com as reviews), qualidade das séries, cargas, watermarks, limitações dos dados], [10],
    [7], [#strong[RSD7] --- planear a reposição por loja e semana], [planeamento e reposição], [vendas dos talões e reposições por semana, lojas com mais produtos em alerta e % dos produtos vendidos em alerta, variação das vendas face às 4 semanas anteriores, tabela loja × semana], [4],
    [---], [#strong[Micro-lotes] --- demonstrar a velocidade (D-02)], [administrador], [data de referência, última semana, produtos avaliados e em alerta, watermarks, cargas, atributos da semana, lista de alertas], [8],
  )]

] <tab-7-18>
#strong[Dashboard 7: planeamento e reposição por loja (RSD7).] O responsável de reposição precisa de ver cada loja: o que vendeu, o que lhe foi reposto e que produtos em alerta tem em loja. O dashboard lê a vista `dw.vw_loja_semana` (`15_vista_loja_semana.sql`), com uma linha por loja e semana e sem identificadores de clientes. Os 4 cartões são:

- a série semanal das unidades vendidas nos talões e das unidades repostas, por loja;
- as lojas com mais produtos em alerta na semana escolhida;
- as lojas com maior variação das vendas face à média das 4 semanas anteriores;
- a tabela loja × semana.

Um produto em alerta conta numa loja só nas semanas a que o alerta se refere (do dia 14 ao dia 83 de vida) e quando a loja o vendeu ou repôs. A semana por omissão é 2019-10-28, a do último lote da demonstração dos micro-lotes (#ref(<sec-7-microlotes>)). A vista não é materializada: cada consulta demorava 5 a 7 s a 10/11/2026 (3,8 a 5,1 s pela API na medição de 15/12/2026, #ref(<tab-8-desempenho>)), o que chega para uma decisão semanal e evita mais uma tabela para manter. Talões e reposições podem estar na mesma vista; o relatório de vendas nunca entra com os talões.

Cada dashboard começa por um texto que explica para que serve e os avisos que lhe dizem respeito:

- dashboard 2: a avaliação de 2019 não é independente, nos cortes de 2018 o M2 não bate a regra sem modelo no top-10%, e não há alertas atuais;
- dashboard 3: os níveis produto e atributo não são comparáveis;
- dashboard 4: as origens de 2019 não são validação independente;
- dashboard 5: a utilidade preditiva do Google Trends não foi demonstrada;
- dashboard 6: o quadro de limitações dos dados;
- dashboard 7: os talões são só as compras de clientes fidelizados, e os produtos em alerta contam só nas semanas a que o alerta se refere.

#strong[«Como usar» e as mudanças de 15/12/2026.] Cada texto principal tem agora um bloco «Como usar» em três partes: a #emph[pergunta] a que o dashboard responde, a #emph[ação] a rever e o #emph[limite] dessa ação, escrito só com números já publicados neste relatório. No dashboard 2, por exemplo, a ação é rever a reposição dos produtos em alerta, a começar pelos de maior previsão, e o limite diz que dois em cada três alertas ficam fora do top-10% real (precisão de 33,1%) e que o alerta prioriza a atenção, não decide sozinho. As outras mudanças:

- #strong[dashboard 1:] a tabela da última semana ordenava os atributos pelo momentum, que no fim da série pode ficar inflacionado: sem lançamentos depois de dezembro de 2019, os talões dos pares fora da janela ativa pesam cada vez mais no numerador (I72). Passou a ordenar pelo alerta, depois pelo maior |#emph[z]| e depois pelo crescimento homólogo, e o texto avisa dos efeitos do fim da série;
- #strong[dashboard 2:] a lista de alertas diz se cada produto ficou no top-10% real, com o mesmo percentil 90 por corte da precisão dos alertas;
- #strong[dashboard 7:] a percentagem dos produtos vendidos que estão em alerta, a variação por loja em percentagem e a tabela ligada à semana escolhida;
- #strong[correções visuais:] escala logarítmica nas regras de qualidade, títulos curtos e o gráfico do ganho colorido pela conclusão do IC;
- #strong[dois cartões novos] (de 47 para 49), descritos a seguir.

#strong[Monitorização dos modelos no dashboard 4 (RM7).] O cartão «Monitorização: últimas 4 origens face ao sazonal ingénuo» lê a vista `dw.vw_monitorizacao_modelo` (`18_operacao_monitorizacao_e_lojas.sql`), que tem uma linha por janela de 4 origens consecutivas de cada série tipo × modelo × horizonte, e mostra a última janela de cada modelo e horizonte. A regra é a do registo P-08, fixada antes de calcular qualquer janela: a janela fica assinalada quando o MAE do modelo é maior ou igual ao do sazonal ingénuo nas mesmas linhas, e o cartão só escreve «deriva» nas séries em que o modelo batia a referência no agregado de 2019. A leitura registada, sobre todas as previsões guardadas: «Com a regra fixa da P-08 (janelas de 4 origens; alerta quando o MAE do modelo é maior ou igual ao do sazonal ingénuo nas mesmas linhas), o mecanismo comporta-se como descrito: nas 13 séries em que o modelo bate a referência no agregado de 2019, ficam assinaladas 100 de 611 janelas de 2019 (16,4%), e no período de 2019-12-23 a 2020-02 ficam assinaladas 17 de 29 (58,6%); não é validação, porque o resultado agregado desse período já era conhecido (o momentum foi pior do que o sazonal ingénuo a 1 e a 4 semanas nos três tipos) e são 29 janelas sobrepostas.» O texto completo, com as outras 41 séries e as ressalvas, está no #ref(<cap-9>), e as janelas no #ref(<anexo-g>). A monitorização é retrospetiva: corre sobre previsões cujo alvo já é conhecido e que o sistema reescreve se mudarem, e não diz se a rutura de março de 2020 seria assinalada. Faltam previsões prospetivas imutáveis e uma regra de revisão validada, por isso o RM7 fica parcial (ADR-0025). Na base de demonstração, o cartão usa as 11 séries que lá batem a referência, e não as 13 do DW principal.

#strong[Aviso de execuções a rever no dashboard 6.] O cartão «Aviso: execuções a rever» lê a vista `dw.vw_execucoes_falhadas` e tem sempre uma linha. A vista lista as execuções de `ctl.execucao` com falha e as que estão «em curso» há mais de 2 horas, porque o processo morreu sem escrever no DW, e mostra só o tipo do erro, sem a mensagem; o cartão conta as que ficam por resolver: as presas e as falhas sem um sucesso posterior da mesma etapa. A tarefa semanal (um micro-lote na base de demonstração) regista-se no agendador do sistema operativo com `python -m src.agendamento --registar`; sem opções, o comando só mostra o que registaria. `python -m src.agendamento --verificar` sai com o código 3 quando há execuções a rever. O aviso é passivo: só se vê neste cartão ou nesse código de saída, não há notificação ativa (por exemplo, por e-mail), e com o DW parado nada chega ao dashboard. Por isso, o RO7 fica parcial (ADR-0025).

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
    [Resultados exploratórios vs validados no DW], [quadro «exploratório vs DW» e coluna de validade], [textos com os avisos obrigatórios],
    [Precisão dos alertas vs precisão de ordenação], [cartões com nomes distintos, % sinalizados e cobertura], [cada uma igual à sua definição],
  )]

] <tab-7-19>
=== Os dashboards no Metabase
As Figuras #ref(<fig-7-3>, supplement: none) a #ref(<fig-7-9>, supplement: none) mostram os sete dashboards no Metabase do grupo, capturados a 19/12/2026 com o DW da execução final, com o script 18 aplicado a 15/12/2026 (data de referência 2020-02-24), e os filtros nos valores por omissão. Mostram os 49 cartões, com as mudanças de 15/12/2026: os blocos «Como usar», a nova ordem do dashboard 1, a coluna do dashboard 2 e os 2 cartões novos (a monitorização no dashboard 4 e o aviso de execuções a rever no dashboard 6). As tabelas longas mostram só as primeiras linhas, porque no Metabase têm deslocamento próprio.

#strong[Como foram obtidas.] Cada dashboard foi aberto no Microsoft Edge sem janela, com 1~560 px de largura e a altura do dashboard, e gravado numa só imagem depois de terminadas as consultas, à escala 1:1 e em JPEG com qualidade 75, para o PDF ficar abaixo do limite de tamanho. O script `docs/relatorio/figuras/capturar_dashboards.mjs` faz isto pelo protocolo DevTools, sem dependências, e inicia sessão com a conta de administração do `.env`. Força o tema claro, porque o Metabase segue o tema do sistema, e esconde os avisos flutuantes do Metabase, que podem tapar os cartões de baixo. Não foi alterado nenhum valor.

#strong[Como ler as figuras.] Cada figura tem a maior escala que cabe numa página (de 11 a 15 cm de largura) e guarda os 1~560 px da captura. No papel, o texto corrido dos cartões fica com 3,2 a 4,4 pt, por isso lê-se ampliando o PDF (a 200% ou mais). O #ref(<anexo-j>) repete o topo de cada dashboard (o título, os filtros, os textos «Para que serve» e «Como usar», os avisos e os indicadores do topo) em página horizontal, com 21 a 23,7 cm de largura. Aí o texto corrido fica com 6 a 7 pt e lê-se sem ampliar.

#strong[Uma limitação de apresentação e uma correção.] O gráfico de intensidade e Google Trends do dashboard 5 usa dois eixos verticais, porque as duas séries têm escalas diferentes (unidades por par e índice de 0 a 100); o título indica-o. As capturas mostraram também um defeito, entretanto corrigido. No Metabase 0.58, as barras horizontais juntam em «Outros» as linhas que não cabem na altura do cartão, mesmo com a opção que desliga esse agrupamento (a correção do achado B4 da auditoria da Fase 8). No dashboard 4, a barra «Outros (2)» somava os ganhos de dois modelos. As listas longas dos dashboards 2, 3 e 4 passaram a barras verticais, e um teste verifica que só as listas curtas (até 13 linhas) usam barras horizontais.

// Cada captura à maior escala que cabe na página: a largura do texto (15 cm) ou a altura dada, o que der a imagem
// mais pequena. A largura e a altura em px vêm de capturas_dashboards.json, gravado pelo script das capturas.
#let capturas = json("../figuras/capturas_dashboards.json").figuras
#let captura(nome, altura) = {
  let f = capturas.at(nome)
  image("../figuras/" + nome + ".jpg", width: calc.min(15cm, altura * f.largura / f.altura))
}

#figure(captura("fig7_3_dashboard1_tendencias", 21cm), caption: legenda(sep: [. ])[Dashboard 1: tendências por categoria, cor e tecido][Filtro #emph[Tipo] = categoria. Intensidade semanal dos 6 atributos com mais unidades, crescimento homólogo e momentum, situação de cada atributo na última semana, ordenada pelo alerta, e semanas com alerta.]) <fig-7-3>

#figure(captura("fig7_4_dashboard2_deteccao", 22.3cm), caption: legenda(sep: [. ])[Dashboard 2: deteção precoce e alertas][Modelo M2. Mostra lado a lado a percentagem de produtos sinalizados (20,6%), a precisão dos alertas (33,1%) e a cobertura (67,4%), a tabela por corte com a precisão de ordenação (#ref(<tab-7-15>)) e a lista de alertas, que diz se cada produto ficou no top-10% real.]) <fig-7-4>

#figure(captura("fig7_5_dashboard3_previsoes", 22.3cm), caption: legenda(sep: [. ])[Dashboard 3: previsões e valores observados][Nível atributo (categoria #emph[long dress], momentum, #emph[h] = 1) e, em secção separada, nível produto (M2). Na tabela de detalhe, a semana-alvo começa 7 dias depois da origem, de acordo com a convenção da #ref(<sec-7-3>).]) <fig-7-5>

#figure(captura("fig7_6_dashboard4_avaliacao", 21.3cm), caption: legenda(sep: [. ])[Dashboard 4: avaliação e comparação dos modelos][Categoria, origens de 2019. Inclui o aviso de validade, o quadro «exploratório vs DW» (WAPE de 0,490 → 0,426), os ganhos com IC, a monitorização das últimas 4 origens (RM7) e as métricas da deteção por produto, com o sMAPE e o RMSE. O 0,4368 do quadro é o MAE do sazonal ingénuo com a seleção de termos da análise exploratória; com a seleção sem informação futura, é 0,424 (#ref(<tab-7-13>)).]) <fig-7-6>

#figure(captura("fig7_7_dashboard5_google_trends", 21cm), caption: legenda(sep: [. ])[Dashboard 5: procura e Google Trends (descritivo)][Categoria #emph[long dress]. Aviso de que a utilidade preditiva não foi demonstrada; talões e relatório em gráficos separados.]) <fig-7-7>

#figure(captura("fig7_8_dashboard6_qualidade", 21.3cm), caption: legenda(sep: [. ])[Dashboard 6: qualidade dos dados e quarentena][Data de referência, aviso de execuções a rever (RO7; nenhuma por resolver), quarentena por regra (Q01–Q13, com as regras Q11–Q13 das reviews), qualidade das séries do Google Trends, estado das cargas, watermarks e limitações dos dados. A execução com falha é a análise de sensibilidade de 09/11/2026: o sistema terminou-a por falta de memória e foi repetida com sucesso.]) <fig-7-8>

#figure(captura("fig7_9_dashboard7_loja", 22.3cm), caption: legenda(sep: [. ])[Dashboard 7: planeamento e reposição por loja][Semana por omissão 2019-10-28. Vendas nos talões e unidades repostas por semana, lojas com mais produtos em alerta (com a percentagem dos produtos vendidos que estão em alerta) e com maior variação das vendas, em percentagem, na semana escolhida, e a tabela loja × semana com essa semana e as 4 anteriores.]) <fig-7-9>

=== Verificação
- Na execução final de 2026-12-10, os 47 cartões executaram no Metabase do grupo e todos devolveram dados, e o `verificar_fase7` passou 13/13 verificações, incluindo a de que cada uma das 7 contas de perfil só vê os seus dashboards.
- A 15/12/2026, com o script 18 aplicado ao DW e à base de demonstração e os dashboards provisionados de novo, os 49 cartões devolveram dados e o `verificar_fase7` passou 13/13 verificações.
- Na bateria final de 19/12/2026, o `verificar_fase7` voltou a passar 13/13 verificações, com os 7 dashboards e os 49 cartões a devolver dados, e os testes da Fase 7 foram aprovados (#ref(<sec-8-4>)).
- A 31/10/2026, antes da D-12, passavam 12/12 verificações e os 43 cartões de então; os 32 testes da Fase 7 foram aprovados nessa data.
- Os testes de consistência confirmam que os valores dos dashboards são iguais aos do DW: alertas por atributo (77 subidas, 115 quedas), produtos e métricas por modelo, precisão dos alertas igual à de `ml.antecedencia_deteccao`, tabela de avaliação, totais de talões e de relatório, quarentena, cargas, watermarks e a vista loja × semana, que reconcilia com os factos.
- Na auditoria da Fase 8, o DW do grupo, consultado através do Metabase, ficou igual ao de desenvolvimento. As únicas diferenças são as do ETS, na 3.ª casa decimal, por diferenças de otimização entre Windows e Linux.

== Velocidade emulada: micro-lotes
<sec-7-microlotes>
#strong[Porquê.] O enunciado enquadra o sistema num cenário de big data, e a velocidade é um dos 5 V (#ref(<cap-1>)). Os dados do Visuelle 2.0 são históricos e não chegam em fluxo. A decisão D-02 (ADR-0005) emula a velocidade sem infraestrutura nova: o mesmo ETL incremental (#ref(<cap-6>)) e a mesma análise correm em #strong[micro-lotes de uma semana de negócio], e mede-se quanto demora cada lote. As alternativas, Kafka com Debezium (CDC) ou um #emph[replay] contínuo dos talões, pediam 2 a 3 serviços novos e mais memória perto da entrega. Para a ZAZA, cujas decisões de reposição são semanais, uma latência de minutos por semana chega.

#strong[Como funciona] (`src/main_microlotes.py`, Fase 10):

- #strong[base separada:] `visuelle_dw_demo`, no servidor do DW. O script recusa os nomes do DW principal e da origem, por isso o DW principal nunca é tocado;
- #strong[preparação:] esquema completo, carga inicial e análise completa a uma data de início (2019-10-07 na demonstração, porque outubro tem lançamentos e alertas);
- #strong[cada lote:] avança a data de referência 7 dias, corre o ETL incremental (a janela entre o watermark e a nova referência) e depois a análise pedida: as tendências por omissão, a deteção se for pedida;
- #strong[resumo de cada lote:] os watermarks antes e depois, as linhas e a duração de cada passo (`ctl.execucao`) e os alertas novos;
- #strong[sem reviews:] a análise não as usa, e o MongoDB fica desligado para poupar memória.

#figure(kind: table, caption: legenda[Tempos dos micro-lotes com o código final][(2026-12-10; Windows 11, 31,6 GB de RAM, Docker Desktop; `docs/fase10_microlotes.md`, §4.1). O total é o tempo de relógio do lote e inclui cerca de 15 s fora dos passos registados em `ctl.execucao` (arranque dos processos e intervalos entre passos).])[

#align(center)[#table(
    columns: 5,
    align: (left,left,left,left,left,),
    table.header([Passo], [Preparação (2019-10-07)], [Lote 2019-10-14], [Lote 2019-10-21], [Lote 2019-10-28 (com deteção)],),
    table.hline(),
    [`etl.dimensoes`], [4,7 s], [3,3 s], [3,1 s], [3,1 s],
    [`etl.fact_compra` (linhas lidas)], [2~617~730 em 77,9 s], [24~324 em 3,8 s], [23~447 em 3,6 s], [22~177 em 3,7 s],
    [`etl.fact_reposicao`], [819~612 em 20,7 s], [15~639 em 3,1 s], [12~686 em 3,2 s], [8~079 em 2,7 s],
    [`etl.fact_relatorio_vendas` (lidas / carregadas)], [2~245~847 / 1~075~805 em 50,0 s], [26~976 / 8~992 em 3,3 s], [29~901 / 9~967 em 3,5 s], [31~557 / 10~519 em 3,3 s],
    [`etl.fact_interesse_pesquisa`], [20~064 em 2,0 s], [96 em 0,3 s], [96 em 0,3 s], [96 em 0,4 s],
    [`analise.tendencias`], [34,0 s], [24,1 s], [23,9 s], [24,3 s],
    [`analise.deteccao`], [160,2 s], [---], [---], [177,8 s],
    [`analise.sensibilidade`], [88,4 s], [---], [---], [---],
    [`analise.previsao`], [69,4 s], [---], [---], [---],
    [#strong[Total]], [#strong[528 s]], [#strong[52,6 s]], [#strong[52,2 s]], [#strong[231,9 s]],
  )]

] <tab-7-microlotes>
- #strong[O ETL de uma semana demora 13 a 14 s nos passos registados.] Lê 62 a 67 mil linhas nas fontes de factos, mais as 5~706 das dimensões, relidas em cada lote.
- #strong[A análise é a parte cara.] Um lote com as tendências demora cerca de 52 s; com a deteção, cerca de 4 min. A análise recalcula sobre todo o histórico, porque não é incremental. A sensibilidade e a previsão ficam para o fim da semana, fora dos micro-lotes.
- #strong[A deteção ficou mais lenta] do que a 2026-11-10 (178 s contra 117 s): a H-02 ajusta cada modelo mais 5 vezes por corte.
- #strong[Uma prova anti-fuga noutra base.] Na semana de 2019-10-28, 71 produtos chegam ao dia 14 e 14 ficam em alerta do M2. A base de demonstração só tem dados até essa semana, mas deu as mesmas 71 previsões do DW principal, que tem dados até 2020-02-24 (diferença máxima 0). Se o modelo usasse o futuro, as previsões seriam diferentes. No lote de 2019-10-28, os alertas por atributo, que são os da última semana terminada (2019-10-21), são #emph[miniskirt] e #emph[frise] (queda) e #emph[satin cotton] (subida).
- #strong[Variabilidade.] A 2026-11-10, a mesma preparação demorou 1~661 s, contra 528 s agora. As medições são de uma só máquina, e o estado da máquina pesa.

#strong[Demonstração.] O dashboard «Micro-lotes» (#ref(<tab-7-18>)) fica numa coleção só do administrador e lê a base de demonstração com 8 cartões, todos com consultas que já existiam nos dashboards 1, 2 e 6 (provisionado em 111 s a 2026-12-10). Na apresentação, os lotes anteriores correm antes; ao vivo corre um lote, e o dashboard é atualizado a seguir. Para repetir a demonstração, guarda-se um instantâneo da base depois do lote de 2019-10-28 (3 s, 1~570 MB), que se repõe em 9 s.

#strong[Limites.] Não é #emph[streaming] nem CDC: a latência é de minutos por semana de negócio, não de segundos. Cada lote relê as dimensões e o ficheiro do Google Trends inteiro, e a análise não é incremental. A evolução para fluxo contínuo (CDC com Debezium e Kafka) está descrita no ADR-0005 e não foi implementada.

== Limitações da análise
<sec-7-8>
- #strong[Validação de 2019 não independente] e período posterior pequeno e desfavorável ao momentum (#ref(<sec-7-3>), #ref(<sec-7-5>)). Os cortes de 2018 cobrem a deteção por produto (#ref(<sec-7-robustez>)) e o 2.º semestre de 2018 a previsão por atributo, onde o ganho do momentum não se repete (P-09); os dois são anteriores, não posteriores, a 2019.
- #strong[No top-10%, o M2 não bate de forma robusta uma regra simples] sobre os talões D1–14 (H2 refutada); a antecedência de 14 dias só vale para os cortes de 2019.
- #strong[Só clientes fidelizados:] as tendências e previsões descrevem a procura dos clientes com cartão, não as vendas totais.
- #strong[Par ativo e data de lançamento aproximados] (I51, I52), com sensibilidade testada.
- #strong[Pouco histórico:] só 2019 tem um ano anterior completo; o #emph[z]-score só existe a partir de junho de 2018; o ETS só se aplica a termos com 2 anos contíguos.
- #strong[Previsões pontuais:] cada previsão guardada, por produto ou por atributo, é um só valor. A P-12 mediu à parte um intervalo empírico para o M2, calibrado em 2018 e abaixo do nominal em 2019 (74,5% no de 80%), mas ele não entra em `fact_previsao` nem nos dashboards (#ref(<sec-7-complementares>)). Os outros IC do capítulo são das métricas e das diferenças entre modelos, por isso, no sistema, o planeamento não sabe quanto pode errar num produto ou numa semana.
- #strong[Monitorização só retrospetiva] (RM7 parcial): a regra da P-08 corre sobre previsões já avaliadas, que o sistema reescreve se mudarem; faltam previsões prospetivas imutáveis e uma regra de revisão validada (#ref(<sec-7-7>)).
- #strong[Intervalos de confiança aproximados:] o #emph[bootstrap] em blocos (atributo) e por conglomerado (produto) não capta toda a dependência entre termos e entre cortes; a antecedência e a persistência não têm intervalos próprios (da antecedência só se sabe que um IC de 95% começaria em 0 dias, #ref(<sec-7-antecedencia>)).
- #strong[Momentum] com numerador e denominador de universos diferentes (I72).
- #strong[Sem alertas atuais:] não há lançamentos depois de dezembro de 2019, e o DW termina em 2020-02-24.
- #strong[Fontes externas sem utilidade preditiva demonstrada:] o Google Trends é relativo, de origem incerta e termina em 2019-12-16; as reviews ligam-se só por atributo e são de outro mercado.
- #strong[Velocidade emulada] em micro-lotes semanais, não em fluxo contínuo.
