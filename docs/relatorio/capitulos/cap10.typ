// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/cap10_conclusao.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Reescrito a 11/12/2026 para o sistema entregue e a execução final de 10/12/2026 (REL2-01, REL2-05, REL2-21, MB-02, RAST-01).
// Atualizado a 2026-12-15 com o programa de excelência: estados dos requisitos e experiências P-08 a P-21.
#import "../zaza.typ": *

= Conclusão
<cap-10>
#heading(level: 2, numbering: none)[Objetivo e sistema construído]
Este trabalho teve como objetivo conceber, implementar e avaliar um sistema de dados para a deteção precoce de tendências e a previsão da procura na ZAZA, uma retalhista de moda rápida idealizada, com resultados verificáveis e limitações declaradas. A ZAZA usa os dados reais da cadeia italiana Nuna Lie, do conjunto público Visuelle 2.0 (Skenderi et al., 2022). A Nuna Lie não foi contactada, e o sistema não foi validado por utilizadores reais.

O sistema entregue corre num só computador, em quatro serviços Docker Compose (PostgreSQL de origem, PostgreSQL do DW, MongoDB e Metabase), e tem cinco partes:

- uma base de origem que simula o sistema operacional da ZAZA, povoada a partir dos ficheiros originais sem os alterar;
- uma base documental MongoDB com 1~276~674 reviews da Amazon, a fonte semiestruturada (Fase 9);
- um #emph[data warehouse] em estrela, organizado em camadas, alimentado por um ETL incremental com regras de qualidade, quarentena e regras contra a fuga de informação, que integra também o Google Trends e as reviews, estas ligadas aos produtos só por atributo;
- uma camada analítica com indicadores de tendência, deteção de situações extraordinárias, deteção precoce por produto e previsão por atributo;
- sete dashboards no Metabase, um por requisito de suporte à decisão, só de leitura e com uma conta por perfil, e um oitavo para os micro-lotes semanais, que emulam a velocidade numa base de demonstração separada (Fase 10).

Dos 35 requisitos do #ref(<cap-4>), 31 estão implementados e 4 estão parciais (RO7, RC8, RM7 e RM8); nenhum fica só como proposta. Nos quatro parciais, fez-se e testou-se o código que cabia num computador, mas o registo real da tarefa semanal e a cópia das bases principais ficaram por fazer; falta ainda o que só uma operação real dá: a notificação ativa das falhas, previsões guardadas antes de se conhecer o alvo, cópias noutro suporte e a base jurídica do tratamento (#ref(<sec-9-2>)). A página «Conformidade com o enunciado», a seguir ao Abstract, liga cada exigência do enunciado à secção onde é tratada.

#heading(level: 2, numbering: none)[Resposta aos objetivos e ao problema]
A #ref(<tab-3-7>) liga cada objetivo da #ref(<tab-1-1>) ao critério fixado antes e ao resultado; os estados que se seguem são os dessa tabela. Estão cumpridos o O1, com a origem fiel aos ficheiros; o O2 e o O3, com o DW reconciliado com a origem, a carga incremental igual à carga única e nenhuma informação futura (#ref(<sec-6-8>), #ref(<sec-7-4>)); o O4, com os 660 `NULL` distintos dos zeros (#ref(<sec-6-5>)); o O5, com março de 2020 sinalizado (#ref(<sec-7-1>)); o O7 (#ref(<sec-7-7>)); e o O8 (#ref(<sec-8-4>)), com a reprodução de ponta a ponta cumprida para o sistema de 08/11, anterior ao MongoDB e aos micro-lotes (#ref(<sec-8-6>)); no sistema final, a reprodução de raiz (P-22) é «não equivalente» pela regra registada, só pelo registo dos scripts SQL aplicados, e a reprodução noutra máquina, por um membro do grupo (P-23), é «reproduzida com desvios». O O6 está cumprido em 2019, com avaliação não independente, e a H2 foi refutada em 2018 (#ref(<sec-7-robustez>)). O O9 está cumprido na integração, mas sem ganho preditivo, como o Google Trends (#ref(<sec-7-reviews>), #ref(<sec-7-6>)). O O10 está cumprido, com velocidade emulada (#ref(<sec-7-microlotes>)).

Quanto às duas partes do problema (#ref(<sec-1-3>)), a previsão da procura tem resposta nos dois níveis: por produto, a partir dos talões dos primeiros 14 dias; por atributo, nas origens de 2019, o momentum melhora o sazonal ingénuo a 1 semana nos três tipos (no tecido, com o intervalo a tocar o 0) e, a 4 e 8 semanas, só na categoria (#ref(<tab-7-9>)). Esse ganho não se repete no 2.º semestre de 2018 nem de dezembro de 2019 a fevereiro de 2020, por isso fica demonstrado só nas origens que orientaram o desenho (#ref(<sec-9-1>)). A deteção precoce só tem um modelo ao nível do produto: o alerta aos 14 dias (#ref(<sec-7-2>)). Ao nível do atributo, o sistema deteta subidas e quedas anómalas pelo #emph[z]-score robusto e mede se persistem: um alerta é 3,7 a 4 vezes mais provável de ser seguido por 4 semanas desviadas no mesmo sentido do que uma semana sem alerta (#ref(<sec-7-antecedencia>)). Não há um modelo que antecipe um atributo emergente: a decisão D-03 (ADR-0010) deixou essa opção de fora, porque o rótulo seria arbitrário e as séries são poucas.

#heading(level: 2, numbering: none)[Resultados da engenharia de dados]
O resultado mais sólido do trabalho continua a ser a fiabilidade da cadeia de dados:

- os dados foram reconciliados dos ficheiros até ao #emph[data warehouse], e as únicas diferenças são as explicadas pela quarentena, com 13 regras de qualidade (Q01--Q13);
- os indicadores e as métricas foram recalculados por scripts separados da implementação, com os mesmos resultados, na auditoria da Fase 8, sobre o sistema de 31/10/2026; no sistema final, a vista de avaliação recalcula as métricas a partir de `fact_previsao`, com diferença ≤ 10#super[−9] face ao Python, e um cartão recalcula a precisão dos alertas (baterias de 11/12 e de 19/12/2026); a 14/12/2026, a verificação P-21 recalculou o alvo e o IC de M2 − M0 por um caminho de código separado, com resultados iguais, mas escrita pelo grupo e não independente (#ref(<sec-9-1>));
- as regras contra a fuga de informação foram testadas com dados reais. Uma fuga escapou a esses testes, na escala do Google Trends: a auditoria final encontrou-a, corrigiu-a e mediu o seu efeito (#ref(<sec-9-fuga-gt>));
- as cargas são idempotentes nos dados de negócio, atómicas por fonte e retomáveis após uma falha, também na passagem das reviews do MongoDB para o DW; desde 15/12/2026, o reprocessamento a partir da `raw`, sem abrir a origem nem o MongoDB, está testado em bases temporárias (E50), e o SHA-256 de cada script SQL aplicado é conferido na CI e no #emph[hook] de pré-commit (E32);
- na execução final de 10/12/2026, na verificação final de 11/12/2026 e de novo na bateria final de 19/12/2026, os verificadores só de leitura deram 30/30, 18/18, 13/13, 13/13 e 14/14 (Fases 4, 5, 6, 7 e 9). A bateria de testes automáticos, com 969 de 970 testes aprovados a 19/12/2026, depois de corrigido um defeito de integração que ela própria encontrou, está no #ref(<cap-8>).

A cadeia de dados e análise foi reproduzida a partir de bases vazias a 31/10/2026. A 07--08/11/2026, o sistema completo de então, incluindo o Metabase e os dashboards, foi recriado a partir dos scripts, num clone limpo e numa stack Docker Compose isolada. Por isso, o requisito RM1 está implementado (#ref(<sec-8-6>)). Ficam dois limites: as duas reproduções foram feitas pelo próprio projeto, e foram anteriores à entrada do MongoDB e dos micro-lotes. A reexecução de 10/12/2026, com as correções da auditoria final, usou os mesmos scripts sobre o DW principal. As reproduções do sistema final ficaram registadas a 14/12/2026. A de raiz (P-22) correu a 15/12/2026, no computador do grupo, a partir de um clone limpo, em bases temporárias nos mesmos servidores. Pela regra registada, é «não equivalente», só porque o registo dos scripts SQL aplicados (`ctl.script_sql`) difere no SHA-256 de 6 scripts, por fins de linha; as tabelas de negócio e as coleções MongoDB são iguais pelo critério, e nenhum número publicado muda (#ref(<sec-8-6>)). A reprodução noutra máquina, por um membro do grupo, seguindo o README (P-23), correu a 19/12/2026: o critério cumpriu-se, e a leitura é «reproduzida com desvios», com os desvios ao README e ao pré-registo declarados (#ref(<sec-8-6>), #ref(<sec-9-2>)).

Os micro-lotes processam uma semana de negócio em cerca de 52 s com as tendências e em 232 s com a deteção precoce, sem tocar no DW principal (#ref(<sec-7-microlotes>)). É velocidade emulada, não um fluxo contínuo. Para as decisões de reposição da ZAZA, que são semanais, esta latência chega.

#heading(level: 2, numbering: none)[Resultados da análise]
#strong[Resultado positivo principal:] as compras dos clientes fidelizados nos primeiros 14 dias de vida de um produto melhoram a deteção dos produtos com procura forte. O modelo com os talões (M2) melhora o modelo sem talões (M0), que já usa a distribuição decidida pela empresa até ao dia 14, nos 4 cortes de 2019: a WAPE desce de 0,490 para 0,426, e o intervalo de confiança de 95% da diferença exclui o 0 (−0,064 \[−0,097; −0,041\]). Nos 4 cortes de 2018, a vantagem repetiu-se em média nas três métricas, com o IC a excluir o 0 (WAPE −0,075 \[−0,102; −0,046\]; melhor na WAPE em 3 dos 4 cortes), o que confirma a hipótese H1 (#ref(<sec-7-robustez>)). Nos mesmos cortes, o M2 também ordena melhor do que a decisão revelada da empresa, o stock até D+14, em 2018 e em 2019, no Spearman e no top-10% (P-10). Era o resultado provável, porque o M2 já usa o stock; os cortes não são novos, e o stock até D+14 pode já reagir às vendas das duas primeiras semanas (#ref(<sec-9-1>)).

Nas origens de 2019, que orientaram o desenho, o #emph[momentum] recente dos talões melhorou a previsão por atributo a uma semana, face ao sazonal ingénuo (categoria +12%, cor +6% e tecido +5%, com o intervalo do tecido a tocar o 0). Esse ganho não se repetiu noutros períodos (ver os resultados negativos). O indicador de anomalia reagiu a uma rutura real: em março de 2020, sinalizou queda anómala em 8 de 8 cores. É um só evento, e extremo: mostra que o indicador reage a uma rutura forte, mas não mede a sua sensibilidade a mudanças menores (#ref(<sec-7-1>)).

#strong[Resultados negativos,] apresentados com o mesmo destaque:

- #strong[Google Trends:] sem ganho consistente (P-04). No produto, o modelo com Google Trends só bate o M0 numa de três métricas; na previsão por atributo, piorou o sazonal ingénuo em 8 de 9 casos. Fica como informação descritiva (#ref(<sec-7-6>)).
- #strong[Reviews da Amazon:] não melhoraram a previsão em nenhuma das 9 combinações de tipo de atributo e horizonte, mesmo depois de corrigidos os falsos negativos do filtro (P-07). Ficam no DW como informação descritiva (#ref(<sec-7-reviews>)).
- #strong[Regra sem modelo:] nos cortes de 2018, ordenar os produtos só pelos talões dos primeiros 14 dias pôs mais produtos no top-10% real do que o M2 (0,506 contra 0,456). A hipótese H2 foi refutada, e continua refutada nas 11 configurações de hiperparâmetros de uma análise de sensibilidade descritiva (P-17). O M2 mantém a vantagem a ordenar o sortido todo, mas, para escolher só os 10% de topo, uma regra simples faz quase o mesmo.
- #strong[Momentum por atributo fora de 2019:] no 2.º semestre de 2018, um período nunca usado como teste nem na escolha dos sinais, mas que foi treino das previsões de 2019, o ganho do momentum a 1 semana face ao sazonal ingénuo foi de +0,034 \[−0,039; 0,083\] na categoria, −0,059 na cor e −0,014 no tecido. Pela regra registada antes de correr (P-09), a hipótese H3 foi refutada: o ganho de 2019 não se repete, e fica demonstrado só nas origens que orientaram o desenho. De dezembro de 2019 a fevereiro de 2020, o momentum também foi pior do que o sazonal ingénuo (#ref(<sec-9-1>)).
- #strong[Alertas operacionais:] acertam em 33,1% dos casos, contra 10% ao acaso, e marcaram entre 11,5% e 30,0% dos produtos de cada corte, em vez de 10%, porque o limiar não está calibrado para mudanças de nível. A curva de limiares (P-11) mostra a troca entre precisão e cobertura, mas não escolhe um limiar.
- #strong[Intervalos de previsão:] o intervalo empírico de 80% do M2, medido à parte (P-12), fica calibrado em 2018, mas, como o registo esperava, cobre menos do que o nominal em 2019 (74,5%), sem assimetria que ligue a falta de cobertura à deriva de nível. O sistema continua a dar só previsões pontuais.
- #strong[Horizontes longos:] o ETS não superou o sazonal ingénuo a 4 e 8 semanas (estimativas negativas, sem significância), e a previsão a 8 semanas não acrescenta valor claro fora da categoria.

#heading(level: 2, numbering: none)[Validade da avaliação]
Os sinais, a janela de observação e os modelos foram escolhidos na análise exploratória com as mesmas origens de 2019 usadas na avaliação. Os ganhos medidos em 2019 #strong[não são], por isso, uma validação independente.

Os 4 cortes de 2018 são uma #strong[validação independente parcial]. A experiência foi registada antes de correr (P-06), e esses cortes nunca serviram para escolher o desenho. Mas são coortes anteriores do mesmo retalhista: testam se a escolha se transfere para outras coortes, não se se mantém no futuro. A resposta foi dividida (H1 confirmada, H2 refutada). No único período posterior disponível, curto e atípico, o #emph[momentum] foi pior do que o sazonal ingénuo, e no 2.º semestre de 2018 o seu ganho também não se repetiu (H3 refutada).

As experiências complementares de 14 e 15/12/2026 (P-08 a P-12, P-14 a P-18 e P-21) foram registadas antes de correr e publicam-se seja qual for o resultado, mas reusam dados e períodos já vistos: nenhuma é uma validação independente, e nenhuma muda os resultados principais. A monitorização retrospetiva (P-08) comporta-se como descrito: nas séries em que o modelo batia a referência em 2019, ficam assinaladas 16,4% das janelas de 2019 e 58,6% das do período seguinte; não é validação, porque o resultado agregado desse período já era conhecido e são 29 janelas sobrepostas (#ref(<sec-9-1>)).

A correção da codificação e do limiar dentro da amostra (H-02), da auditoria final, piorou as métricas da deteção: levou a WAPE do M2 de 0,412 para 0,426 e a precisão dos alertas de 37,5% para 33,1%; a da escala do Google Trends não mudou o M2, que não o usa, e só mudou o M1 e o M3 (#ref(<sec-9-fuga-gt>)). Os números deste relatório são os corrigidos.

Os dados também limitam o alcance das conclusões:

- os talões cobrem só os clientes fidelizados;
- o relatório de vendas é um subconjunto selecionado;
- não há preços absolutos nem custos;
- as reviews são de outro mercado e ligam-se aos produtos só por atributo.

Os ganhos medidos são de exatidão estatística. Não foram demonstrados benefícios operacionais nem financeiros.

A conclusão é esta: #strong[os talões dos primeiros 14 dias têm informação útil sobre a procura de cada produto, e a vantagem do M2 sobre o M0 repete-se noutras coortes; ao nível do atributo, o ganho do momentum a 1 semana só aparece nas origens que orientaram o desenho; o sistema não demonstra que estas vantagens se mantêm em dados novos, e para escolher só os 10% de topo uma regra simples faz quase o mesmo.]

#heading(level: 2, numbering: none)[Contributos]
Os contributos concretos do trabalho são:

+ #strong[Um sistema de dados funcional e reprodutível,] com quatro serviços, fontes estruturadas e semiestruturadas, testes de aceitação por fase, decisões registadas em 25 ADR e evidência verificável.
+ #strong[Uma separação explícita entre fontes e níveis de análise:] talões e relatório de vendas nunca são somados, e as previsões por produto e por atributo nunca são misturadas.
+ #strong[Uma avaliação que declara a sua própria validade.] Usa comparação emparelhada com intervalos de confiança, regista as regras de leitura antes de correr (P-04 a P-07 e, nas experiências complementares, P-08 a P-23) e reporta os resultados negativos com o mesmo destaque que os positivos. Distingue três coisas:
  - os resultados exploratórios, que orientaram o desenho;
  - as verificações técnicas, como a reconciliação, o recálculo por scripts separados e os testes contra a fuga de informação, que confirmam que o sistema calcula o que diz calcular;
  - a validação preditiva independente, feita só em parte, com os cortes de 2018.
+ #strong[Resultados negativos documentados] sobre o Google Trends, as reviews, a vantagem do modelo sobre uma regra simples e o ganho do momentum fora das origens de 2019, que evitam assumir como sinal o que não o demonstrou ser.

#heading(level: 2, numbering: none)[O que falta para produção]
O passo mais importante é validar os modelos em dados novos, não usados na sua conceção. Só essa validação permitirá dizer se a vantagem do M2 se mantém fora das coortes estudadas e se o momentum por atributo tem algum ganho fora das origens de 2019. Com ela, o limiar dos alertas deve ser recalibrado quando o nível das vendas muda, comparado sempre com a regra sem modelo, e os intervalos de previsão devem ter a cobertura medida em dados novos.

Seguem-se as funções de operação que o protótipo só tem em parte (#ref(<sec-9-2>), #ref(<sec-9-3>)):

- notificação ativa das falhas e registo real da tarefa semanal no agendador (RO7, hoje com aviso passivo);
- monitorização prospetiva, com previsões guardadas antes de se conhecer o alvo, e uma regra de revisão validada (RM7, hoje só retrospetiva);
- cópias de segurança agendadas, cifradas e fora do local, e metadados do Metabase num servidor próprio (RM8, hoje com cópias lógicas manuais no mesmo disco);
- artefactos também da previsão por atributo e cópia dos ficheiros que uma nova execução substitui (o RM9 guarda os 5 modelos do corte operacional e o registo de versões);
- reprodução do sistema por alguém de fora do grupo, incluindo o Metabase e os micro-lotes;
- ligação às fontes reais, por CDC ou extração incremental, em vez de ficheiros históricos, e opiniões dos clientes da própria loja online, ligadas ao produto. Um fluxo contínuo só se justifica se a latência semanal deixar de chegar.

Uma eventual adoção pela empresa dependeria ainda de condições que este trabalho identifica, mas não pode cumprir:

- avaliação jurídica e medidas de proteção de dados, que são condição prévia (RC8): o procedimento de eliminação de um titular já está testado em bases temporárias, mas a base jurídica, os prazos de conservação (a retenção da P-03) e a resposta aos titulares dependem da organização;
- validação com os utilizadores;
- medição do efeito do sistema nas decisões de reposição, num piloto como o proposto na #ref(<sec-2-5>)\; passar esse efeito a dinheiro exigiria custos e margens.

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa, como declarado no #ref(<cap-3>). Uma parte substancial da implementação e das verificações foi executada com assistência de IA. O grupo acompanhou o trabalho, aprovou cada etapa e assume a responsabilidade pelo conteúdo do sistema e do relatório.
