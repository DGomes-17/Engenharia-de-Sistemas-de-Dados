# Perguntas difíceis

> Perguntas que um professor exigente faria, com resposta curta e evidência (`CLAUDE.md` §4.4). Base: as 25 perguntas da secção 11.2 do relatório da auditoria inicial, atualizadas a 09/11/2026 com as decisões aprovadas (D-01a a D-14, D-10 confirmada, ADR-0019, P-02), mais as perguntas do ADR-0019, da classificação das fontes e do plano de requisitos. Revistas a 10/12/2026 com a auditoria final (DOC-01, DOC-02, LING-10, RAST-14), que acrescentou as perguntas 41 a 45, e com os números da execução final de 2026-12-10, que acrescentou as perguntas 46 e 47. O programa de excelência acrescentou, a 15/12/2026, as perguntas 48 a 59 (Etapa 1) e 60 a 75 (código de produção e experiências pré-registadas). Atualizar cada resposta quando a «Falta» for resolvida.
>
> **Números:** os da deteção por produto e os das reviews são os da execução final de 2026-12-10, com as correções P-04 a P-07 (14 dias, 0,506, 33,1%, 387 alertas avaliáveis, os 14 alertas da Fase 10). Os de antes ficam nas perguntas 41, 42 e 47, para comparação. Os da previsão por atributo e os da persistência dos alertas por atributo não mudaram.

**Como treinar:** responder em voz alta em menos de 1 minuto; dizer primeiro a resposta e só depois a justificação; ter a evidência pronta a mostrar. Os números de bloco remetem para `notas.md`.

## Enquadramento e dados

**1. Porque é que isto é um cenário de big data? (bloco 16)**
- **Resposta:**
  - **Volume:** real mas moderado: 3,2 M de linhas de talões, 863 MB na origem e 2,6 GB no DW, mais 1,28 M de reviews.
  - **Velocidade:** emulada e medida: um micro-lote de uma semana entra em cerca de 52 s.
  - **Variedade:** relacional, séries externas e JSON (ADR-0019).
  - **Veracidade:** 13 regras de qualidade e 14 631 registos em quarentena.
  - **Valor:** a deteção poupa 14 dias de vendas (nos cortes de 2019; nos de 2018, a regra sem modelo já fica à frente no dia 14, pergunta 46).
  - **Escala:** não medida acima do volume atual; estimativas lineares rotuladas (relatório, §1.4, tabela «Caminho de escala»). A 10×, os primeiros limites são a carga inicial dos factos, que passa a janela inteira pela memória (1,4 GB hoje, ≈ 14 GB a 10×), e a análise, que relê todo o histórico em cada lote. O ETL semanal chega (≈ 28 s a 10×, limite inferior), e o armazenamento também, num servidor (≈ 26 GB). Spark só quando o conjunto de trabalho, já agregado no motor e em armazenamento colunar, não couber num nó. Só o ETL das reviews corre em blocos.
- **Evidência:** `docs/enquadramento_5v.md` (tabela dos 5 V, com números de 10/11/2026); `docs/fase10_microlotes.md` §4; `docs/auditoria/2026-12-14-excelencia/e16_escala.py`.
- **Feito:** cap. 1, secção 1.4 (Tabela 1.2).

**2. Onde estão os dados semiestruturados e não estruturados? (bloco 8)**
- **Resposta:** nas reviews do Amazon Reviews 2023 (Amazon_Fashion): os registos JSON de reviews e produtos são semiestruturados; o texto das reviews é não estruturado. Ficam no MongoDB, e o ETL leva um facto atributo × semana para o DW.
  - Está implementado e integrado desde 09–10/11/2026 (P-01, PR #1): 1,28 M de reviews no MongoDB, na janela do Visuelle; o facto `dw.fact_opiniao_atributo` (atributo × semana); o `verificar_fase9` passa 14/14 e reconta a partir dos ficheiros originais.
- **Evidência:** `docs/decisoes/ADR-0019-reviews-amazon-mongodb.md`; `docs/fase9_reviews.md`; `python -m src.utils.verificar_fase9`.

**3. O que é real e o que é simulado?**
- **Resposta:** reais: os dados (Visuelle 2.0 e reviews da Amazon). Simulados: o sistema operacional (origem importada dos CSV), a passagem do tempo (data de referência) e a empresa (ZAZA, idealizada a partir da Nuna Lie).
- **Evidência:** ADR-0001, ADR-0005, ADR-0017; a tabela «real / emulado» dos 5 V em `docs/enquadramento_5v.md`.
- **Feito:** cap. 1, secção 1.4 (Tabela 1.2).

**4. Como obtiveram os dados e em que condições os podem usar? (bloco 2)**
- **Resposta:** pelo formulário oficial do HumaticsLab, antes de 30/10/2026. Os autores não declaram uma licença, por isso o uso é só académico, com citação de Skenderi et al. (2022) e sem redistribuição; os CSV não estão no Git e a integridade é verificada por SHA-256. As reviews da Amazon também não têm licença declarada: mesmas regras, com citação de Hou et al. (2024).
- **Evidência:** `data/sources/README.md` (Proveniência e Integridade); cap. 2 (licença e condições de acesso); D-10 confirmada a 09/11/2026.

**5. Porque é que a empresa é a ZAZA e os dados são da Nuna Lie?**
- **Resposta:** a ZAZA é a empresa idealizada que o enunciado pede; os dados reais vêm da Nuna Lie, através do Visuelle 2.0. O nome ZAZA entra na narrativa e na interface; os identificadores técnicos (`visuelle_*`) ficam iguais, para não arriscar regressões.
- **Evidência:** ADR-0017; decisão D-04; `docs/glossario.md`; no Metabase, o site, a coleção e o administrador (`admin@zaza.local`).
- **Feito:** o relatório usa a ZAZA (cap. 1, secção 1.2).

## Arquitetura e integração

**6. Qual é o grão de cada tabela de factos? (bloco 1)**
- **Resposta:** cada facto tem a chave primária no grão. Os sete factos, com a frase «uma linha é…»:
  - `fact_compra`: uma linha de talão de um cliente fidelizado;
  - `fact_reposicao`: produto × loja × semana ISO;
  - `fact_relatorio_vendas`: produto × loja × semana do ciclo (as 12 semanas após o lançamento);
  - `fact_interesse_pesquisa`: atributo × semana do Google Trends (índice relativo 0–100);
  - `fact_tendencia_atributo`: atributo × semana, com os indicadores de tendência;
  - `fact_previsao`: modelo × entidade × origem × período-alvo, nos dois níveis (produto e atributo);
  - `fact_opiniao_atributo`: atributo × semana das reviews da Amazon (medidas aditivas; as taxas estão na vista `dw.vw_opiniao_atributo`).
- **Evidência:** `database/dw/06_factos_internos.sql`, `07_google_trends.sql`, `08_factos_analiticos.sql`, `12_reviews.sql`; ADR-0006.

**7. Porque dois PostgreSQL e não um? E porque mais um MongoDB? (blocos 1 e 8)**
- **Resposta:** a origem simula o sistema transacional e o DW é o sistema analítico; separá-los torna a extração um passo explícito e testável. O MongoDB guarda os documentos das reviews na sua forma original. Cada sistema guarda a forma de dados para que foi feito.
- **Evidência:** ADR-0001; ADR-0019; `docker/docker-compose.yml`.

**8. Onde está o data lake? (bloco 1)**
- **Resposta:** não há um lago com esse nome. Os ficheiros originais ficam imutáveis, fora do Git, com manifesto SHA-256 (aterragem); o esquema `raw` guarda o que cada execução extraiu; `stg` e `dw` fazem de silver e gold. As reviews seguem o mesmo padrão de aterragem.
- **Evidência:** ADR-0002; `data/sources/README.md`; `src/etl/loaders/loader.py` (`copiar_raw_versionado`).

**9. Isto é CDC? Onde está a velocidade? (bloco 3)**
- **Resposta:**
  - Não é CDC: é extração incremental por data de referência, com *watermark* por fonte.
  - A velocidade é emulada e medida em micro-lotes de uma semana de negócio, numa base de demonstração (D-02).
    - Na execução final (2026-12-10), o ETL de uma semana demorou 13 a 14 s.
    - Com as tendências, o lote demorou cerca de 52 s; com a deteção, 232 s, porque a H-02 ajusta cada modelo mais 5 vezes por corte.
  - Kafka e Debezium ficaram de fora pelo custo, pela memória e pelo prazo, e porque as decisões apoiadas são semanais. O CDC fica descrito como evolução.
- **Evidência:**
  - `database/dw/02_ctl.sql`, a tabela `ctl.watermark`, comentada como «NÃO é CDC»;
  - ADR-0005;
  - `docs/fase10_microlotes.md` §4;
  - um lote ao vivo, com `python -m src.main_microlotes --semanas 1`, e a dashboard dos micro-lotes.

**10. Se correrem a carga duas vezes, o que muda? (bloco 5)**
- **Resposta:** nada nos dados de negócio; só os registos técnicos de `ctl`. A auditoria verificou-o: 42 tabelas iguais depois da segunda execução.
- **Evidência:** `src/etl/loaders/loader.py` (`IS DISTINCT FROM` em `copiar_raw_versionado` e `carregar_facto`); `tests/test_fase3_factos.py` (`test_reexecucao_a_mesma_data_e_idempotente`).

**11. Como sabem que os modelos não usam informação do futuro? (bloco 11)**
- **Resposta:**
  - **Por regra de desenho testada.** Exemplo: o Google Trends da semana em curso não entra, e o indicador da semana *s* só usa talões com dia anterior a *s* + 7. Os testes de perturbação mostram que alterar o futuro não muda o passado.
  - **Por uma prova independente (D-02).** A base de demonstração tinha dados só até 2019-10-28. Mesmo assim, deu exatamente as mesmas previsões do M2 que o DW principal, com dados até 2020-02-24, para os 71 produtos que chegaram ao dia 14 nessa semana, e os mesmos 14 alertas. Repetido a 2026-12-10 com o código final: as 71 previsões são iguais.
- **Evidência:** `src/analise/indicadores.py` (docstring); `tests/test_fase3_factos.py` (`test_nenhum_passo_incremental_carrega_informacao_futura`); `tests/test_fase5_analise.py` (`test_variaveis_reais_nao_usam_dados_da_origem_em_diante`); ADR-0009 e ADR-0021 (pergunta 41); `docs/fase10_microlotes.md` §4.

## Análise e modelos

**12. Porque não usaram o `sales.csv`, que é a fonte do artigo? (bloco 10)**
- **Resposta:** é um subconjunto selecionado de pares produto × loja, e medir a procura com uma seleção dependente do resultado enviesaria os indicadores. A procura mede-se com os talões de clientes fidelizados; o relatório fica fora dos modelos e nunca é somado aos talões.
- **Evidência:** `data/sources/README.md` («subconjunto selecionado»); `database/dw/08_factos_analiticos.sql` (comentário do topo); ADR-0007.

**13. Como distinguem «a empresa comprou mais» de «os clientes querem mais»? (bloco 10)**
- **Resposta:** pela intensidade: unidades por par produto × loja ativo. Mais produtos em loja aumentam as vendas sem aumento de procura; dividir pelos pares ativos retira esse efeito.
- **Evidência:** `src/analise/indicadores.py` (`calcular_indicadores`); ADR-0008. É um ponto forte: dizê-lo cedo.

**14. O que é a deteção precoce no vosso sistema e com quanta antecedência? (bloco 12)**
- **Resposta:** aos 14 dias do lançamento, o modelo prevê as unidades dos dias 14 a 83 e gera alerta acima do percentil 90 das previsões fora da dobra do treino (pergunta 42).
  - Medimos a antecedência contra a alternativa sem modelo, que é esperar e ordenar os produtos pelas vendas acumuladas.
  - Essa regra só iguala a precisão no top-10% do M2 (0,506) ao fim de mais 14 dias de vendas; com os talões D1–14 fica em 0,447. Nos cortes de 2019, o M2 vale, portanto, 14 dias (17 antes da H-02, pergunta 47).
  - **Incerteza:** os 14 dias são o critério estrito e uma estimativa pontual: em *k* = 11 e 12 a regra fica a 0,00004 do M2, por isso, na prática, 11 a 14 dias. A regra em *k* = 0 é a `R_REGRA_D14` da robustez, com a mesma média dos 4 cortes, e a diferença M2 − regra no top-10% de 2019 é +0,059 [−0,022; +0,143]: o IC inclui o 0, por isso o limite inferior de um IC de 95% da antecedência é 0 dias (não calculado à parte; decorre do IC publicado).
  - Os modelos sem talões (M0 e M1), que já usam a distribuição decidida até ao dia 14, não batem a regra simples.
  - **Ressalva:** nos cortes de 2018, nunca usados no desenho, a regra fica à frente do M2 no top-10% (pergunta 46). A antecedência de 14 dias é um resultado de 2019, não uma propriedade estável.
- **Evidência:** `docs/fase5_analise.md` §7.5; `ml.antecedencia_deteccao` e `ml.curva_espera_deteccao`; `src/analise/avaliacao_alertas.py`; `ml.robustez_deteccao` (2019, `P_M2_TALOES` − `R_REGRA_D14`, `prec_top10`); relatório, §7.6, ressalvas.

**15. Os alertas acertam? (bloco 12)**
- **Resposta:**
  - **Produtos:** em 2019, 33,1% dos 387 alertas avaliáveis do M2 estavam no top-10% real, e os alertas cobriram 67,4% desse top-10%, contra 10% ao acaso. Não confundir com a precisão da ordenação no top-10% (0,506).
  - **Atributos (*z*-score):** 72% das quedas e 47% das subidas mantêm-se nas 4 semanas seguintes, contra 18% e 12,5% nas semanas sem alerta (*lift* de 4,0 e 3,7). Nas cores, as subidas quase não persistem (*lift* 1,2).
- **Evidência:** `docs/fase5_analise.md` §7.4 e §7.5; `ml.antecedencia_deteccao` e `ml.persistencia_alertas`; dashboard 2.

**16. E os 192 alertas de anomalia por atributo, acertam? (bloco 10)**
- **Resposta:**
  - **Foram avaliados pela persistência (D-03).** São 192 alertas em 3 775 semanas atributo × semana (5,1%): 77 subidas e 115 quedas. 72,0% das quedas e 46,7% das subidas mantêm-se nas 4 semanas seguintes, contra 18,0% e 12,5% nas semanas sem alerta (*lift* de 4,0 e 3,7). A exceção são as subidas das cores (*lift* 1,2).
  - **Limites:** persistir não prova efeito no negócio, e os alertas não foram confrontados com acontecimentos conhecidos, como os saldos ou a Black Friday.
- **Evidência:** `ml.persistencia_alertas`; `src/analise/avaliacao_alertas.py`; `docs/fase5_analise.md` §7.5; ADR-0010; dashboard 2.

**17. Porque é que o Google Trends não ajuda? (bloco 7)**
- **Resposta:** foi testado com comparação emparelhada e intervalos de confiança, na deteção e na previsão, e pela regra registada antes de correr (P-04) não houve ganho consistente. É um resultado: com estes dados, o interesse de pesquisa por atributo não melhorou a previsão da procura dos clientes fidelizados. Por isso fica só descritivo, e nunca se diz que «antecipa» a procura. O único ganho, na WAPE do M1 contra o M0 em 2019, aparece sem vendas observadas; com 14 dias de talões, nada. Uma leitura possível, não testada: o Google Trends ajuda a «prever o presente» de indicadores agregados (Choi e Varian, 2012), e aos 14 dias o presente do produto já está nos talões.
- **Evidência:** cap. 2, Tabela 2.5; cap. 7, secção do Google Trends; dashboards 4 e 5; ADR-0004; ADR-0021.

**18. Que modelo de previsão escolhem e porquê? (bloco 13)**
- **Resposta:** a 1 semana, o momentum dos talões, que melhora o MAE face ao sazonal ingénuo em 12% na categoria, 6% na cor e 5% no tecido (intervalo a tocar o zero). A 4 e 8 semanas, só a categoria mantém um ganho pequeno com o intervalo acima de zero (+0,055 [+0,023; +0,089] e +0,031 [+0,005; +0,054]); na cor não há ganho e no tecido, a 8 semanas, o momentum é pior (−0,019 [−0,034; −0,003]). Nesses níveis fica o sazonal ingénuo. Tudo isto só nas origens de 2019, que orientaram o desenho e não são independentes; de dezembro de 2019 a fevereiro de 2020, o momentum perde a 1 e 4 semanas, e no 2.º semestre de 2018 o ganho a 1 semana não se repete (P-09, H3 refutada; pergunta 61). Por isso, a escolha do momentum a 1 semana é uma escolha com o alcance dessas origens, não um ganho demonstrado fora delas.
- **Evidência:** cap. 7, Tabelas 7.10 e 7.11; `docs/fase6_previsao.md` (5.2 e 6.1); dashboard 4; emenda de 2026-12-15 ao ADR-0011.
- **Feito:** a decisão de negócio está no cap. 1, Tabela 1.4 (cenário S3).

**19. Porque não sMAPE e RMSE? E o que acrescentam? (bloco 13)**
- **Resposta:**
  - **Já estão calculados** desde a D-09, nos dois níveis, ao lado do MAE (escala log), do MASE, da WAPE e do viés.
  - **Cada métrica responde a uma pergunta:** o sMAPE mede o erro relativo, limitado entre 0 e 2; o RMSE pesa os erros grandes, os que causam roturas.
  - **O sMAPE confirma o MAE** em todos os casos.
  - **O RMSE tem uma exceção, no tecido a 1 semana:** o momentum melhora o MAE (+5,2 %) e piora o RMSE (−1,6 %). Acerta mais vezes, mas falha por mais em algumas semanas.
- **Evidência:** `src/analise/deteccao_precoce.py` (`smape`, `rmse`); `database/dw/14_metricas_smape_rmse.sql`; `docs/fase6_previsao.md` §5.4; ADR-0011.

**20. A avaliação de 2019 é independente? (bloco 11)**
- **Resposta:** não, e o relatório di-lo: o desenho foi afinado com 2019. Para a deteção por produto há 4 cortes de 2018 nunca usados no desenho (P-06): o M2 volta a bater o M0, mas a regra sem modelo fica à frente no top-10% (perguntas 43 e 46). São anteriores a 2019, por isso a validação é só parcial. Para a previsão por atributo, só as origens de dezembro de 2019 a fevereiro de 2020 são posteriores, e a amostra é pequena. Desde 15/12/2026 há também o 2.º semestre de 2018 (P-09), anterior e já usado no treino: aí o ganho do momentum a 1 semana não se repete (pergunta 61).
- **Evidência:** cap. 2, Tabela 2.5 («não são validação independente»); `docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md`.

**21. Como se comparam com os resultados do artigo do Visuelle 2.0?**
- **Resposta:** não se comparam: a tarefa, a fonte e o grão são diferentes. O artigo usa o protocolo SO-fore sobre o relatório de vendas por produto; aqui mede-se a procura por atributo com talões. A D-13 decidiu não replicar o protocolo e explicar no cap. 9 porque não é comparável.
- **Evidência:** decisão D-13; Skenderi et al. (2022).
- **Feito:** cap. 9, secção 9.7 (Resultados publicados do Visuelle 2.0).

## Ferramentas, requisitos e processo

**22. Que alternativas consideraram para cada ferramenta e porque as rejeitaram?**
- **Resposta:** cada decisão estrutural tem um ADR com opções, prós e contras e o trade-off, e os 22 estão aceites. Os ADR-0001 a ADR-0018 são retroativos, aceites a 10 e 11/11/2026: nessas decisões, as alternativas foram reconstruídas depois, não houve comparação formal na altura, e o relatório di-lo. O ADR-0019 e o ADR-0020 foram decididos antes de implementar, e o ADR-0021 (escala do Google Trends) e o ADR-0022 (relatório em Typst) saíram da auditoria final.
- **Evidência:** `docs/decisoes/README.md`; cap. 8.
- **Feito:** os ADR são citados nos cap. 5 a 8 (Tabelas 5.13 e 8.4).

**23. O que vê o responsável de reposição de uma loja? (bloco 14)**
- **Resposta:**
  - **O que vê:** o dashboard 7 (RSD7), com a loja escolhida. Mostra as vendas dos talões e as reposições por semana, as lojas com mais produtos em alerta e a variação das vendas face às 4 semanas anteriores.
  - **De onde vêm os dados:** de uma vista agregada loja × semana, sem identificadores de clientes.
  - **Com que conta:** tem uma conta própria (`planeamento@zaza.local`) que só vê os dashboards 1, 2, 3 e 7, como manda a matriz perfil × requisito. Os outros dashboards são recusados.
  - **Limite:** as lojas só têm código, por isso não há análise por região nem por tipo de loja.
- **Evidência:** `database/dw/15_vista_loja_semana.sql`; ADR-0020; `tests/test_fase7_metabase.py` (`test_cada_perfil_ve_so_os_seus_dashboards`, `test_vista_loja_semana_reconcilia_com_os_factos`); cap. 4, Tabelas 4.12 e 4.13.

**24. Como fizeram o levantamento de requisitos? (bloco 9)**
- **Resposta:** o plano tem seis etapas para o sistema (Tabela 4.1) e um plano por processo (Tabela 4.2), segundo o ciclo de vida de Kimball e Ross (2013). Sem acesso à empresa, foi executado por análise documental e dos dados (secção 4.2); as entrevistas e a validação por utilizadores ficaram por fazer, e o capítulo di-lo. Os critérios de aceitação que o plano promete foram escritos depois, a 15/12/2026, a partir dos testes que já existiam: um por RSD, cada um com o teste que o verifica (Tabela 4.16), e um critério de frescura no RO1 (frequência) e no RO9 (atraso: cerca de 52 s e 232 s por micro-lote, medidos, sem teste com limite) (Tabela 4.7). A aceitação pelo utilizador não foi feita, porque não há utilizadores reais. Quem aprova o quê também ficou como proposta: na Tabela 4.11, o planeamento aprova a ação sobre os alertas de produto, e a direção aprova uma mudança de modelo ou de limiar, porque o limiar fixa quantos alertas os gestores têm de rever por semana (2.5).
- **Evidência:** `docs/relatorio/capitulos/cap4.typ`, secções 4.1, 4.2 e 4.7; Tabelas 4.3, 4.7, 4.11 e 4.16.

**25. Quem fez o quê, e que papel teve a IA?**
- **Resposta:** a implementação inicial entrou no repositório num único commit (2641f0f). Daí em diante, o trabalho fica registado no diário, nos ADR (com data e decisor) e em commits pequenos e datados. O trabalho é do grupo, e cada membro está preparado para defender qualquer componente. O uso de IA generativa está declarado no cap. 3 (3.2).
- **Evidência:** `docs/diario.md`; `docs/decisoes/`; cap. 3 (3.2).
- **Falta:** dominar todos os blocos de `notas.md` (N-01).

## Reviews e MongoDB (ADR-0019)

**26. Porque não guardaram o JSON no PostgreSQL, com JSONB?**
- **Resposta:** funcionaria para este volume e era mais simples. O que decidiu foi o entregável 5, que pede os tipos de sistemas de dados adequados a cada fonte: a diversidade de sistemas pesou mais do que o custo de mais um serviço. Uma base documental é o tipo natural para registos de esquema variável, mas o JSONB também os acomodaria. O custo de mais um serviço ficou limitado: cache de 0,5 GB, porta local, versão fixa, carga idempotente.
- **Evidência:** ADR-0019, «Opções consideradas» e «Decisão e trade-off»; cap. 5 (5.3, tabela das três opções critério a critério).

**27. Os dados da Amazon não são da ZAZA. Que valor têm?**
- **Resposta:** a ligação é só por atributo (categoria, cor, tecido) e é um pressuposto documentado. As reviews são um sinal relativo da opinião online sobre o atributo, nunca a procura da ZAZA. Medimos o valor preditivo com o mesmo teste emparelhado da Fase 6 e o resultado foi negativo. Sozinho, o sinal fica pior do que o sazonal ingénuo nas 9 combinações de tipo e horizonte. Junto ao momentum, piora-o nas 9, comparado na mesma amostra. A execução final, com os falsos negativos do filtro corrigidos (P-07, pergunta 44), deu o mesmo: 0 de 9. Por isso, as reviews ficam como informação descritiva, sem entrar nos modelos de produção.
- **Evidência:** `docs/fase9_reviews.md` §10; `ml.comparacao_reviews`; ADR-0019, «Pressupostos documentados».

**28. Porque não carregaram as 2,5 M reviews?**
- **Resposta:** só a janela do Visuelle (novembro de 2016 a fevereiro de 2020) é comparável com as vendas. Filtrar antes de carregar reduz o volume para 1,29 M e evita guardar dados sem uso; os ficheiros completos ficam na aterragem, com manifesto.
- **Evidência:** `docs/ideias.md`, estudo de viabilidade.

**29. Como é que a carga é idempotente, sem transações entre o MongoDB e o PostgreSQL?**
- **Resposta:** cada documento tem um `_id` determinístico e é escrito com `$setOnInsert`. Repetir a carga não duplica nem altera nada. O ETL só aceita uma carga do MongoDB cujos SHA-256 coincidam com o manifesto. No DW, cada execução corre numa só transação, com *upserts* que só alteram linhas diferentes; se falhar, nada fica a meio. Medido nos dados reais: a 2.ª carga no MongoDB inseriu e alterou 0 documentos, e repetir o ETL alterou 0 linhas.
- **Evidência:** `docs/fase9_reviews.md` §4 e §8; `tests/test_fase9_reviews.py` (idempotência, equivalência incremental vs. carga única, falha simulada).

**30. O MongoDB está lá só para dizer que há NoSQL?**
- **Resposta:** faz trabalho real: guarda os documentos tal como chegam, indexa por produto e data e serve a extração por agregação. A esta escala, o PostgreSQL também chegaria. O que decidiu foi a diversidade de sistemas pedida pelo entregável 5; a forma dos documentos torna a escolha adequada (o nível de topo é fixo, mas `details` tem 544 chaves, 530 delas em menos de 1% dos produtos do ficheiro). A escala horizontal fica descrita, não demonstrada: um só nó, sem réplicas.
- **Evidência:** ADR-0019, «Decisão e trade-off» e emenda de 2026-12-15; `docs/auditoria/2026-12-14-excelencia/e08_perfil_meta_amazon_2026-12-15.txt`.

**31. Como tratam campos que mudam de produto para produto?**
- **Resposta:** o MongoDB não exige esquema; o ETL projeta só os campos de que precisa e trata a ausência como nulo. A correspondência de atributos faz-se pelo texto, porque as chaves estruturadas são raras: Material aparece em 0,7% dos produtos de vestuário com reviews na janela (estudo de viabilidade de 08/11/2026) e em 2,7% de todos os produtos do ficheiro (perfil de 15/12/2026). A lista `categories` vem sempre vazia, por isso só o título, `features` e `details` contribuem.
- **Evidência:** `docs/ideias.md`, estudo de viabilidade; `docs/auditoria/2026-12-14-excelencia/e08_perfil_meta_amazon_2026-12-15.txt`.

**32. Como evitam a fuga de informação com as reviews?**
- **Resposta:** só entram semanas terminadas antes da data de referência, a mesma regra das outras fontes semanais; a extração filtra por `timestamp`.
- **Evidência:** ADR-0019, «Desenho» (anti-fuga).

**33. Porque é que o Metabase não lê o MongoDB?**
- **Resposta:** por desenho, o Metabase só lê o DW, com um papel só de leitura sobre `dw`. As reviews chegam ao DW como facto agregado, depois das regras de qualidade e anti-fuga. Ligar o Metabase ao MongoDB daria acesso a documentos brutos e misturaria camadas.
- **Evidência:** ADR-0019, «Consequências»; cap. 4, RC6.

**34. Se integraram as reviews, porque é que não aparecem nos dashboards? (bloco 8)**
- **Resposta:** porque a experiência mostrou que não melhoram a previsão. Sozinhas, ficam pior do que o sazonal ingénuo nas 9 combinações; juntas ao momentum, pioram-no nas 9, comparadas na mesma amostra (também na execução final de 2026-12-10, com a P-07). Um cartão no dashboard de decisão sugeria um uso que não têm, e são opinião na Amazon, não procura da ZAZA. Ficam no DW como informação descritiva (`dw.vw_opiniao_atributo`), e a demo mostra-as no MongoDB e no facto. Só entram num dashboard se uma nova experiência mostrar valor, com uma decisão nova.
- **Evidência:** `docs/fase9_reviews.md` §10 e §13; ADR-0019, «Resultados medidos»; `docs/diario.md` (09/11, fecho).

**35. Como sabem que a correspondência pelo texto está certa? (bloco 8)**
- **Resposta:** medimos a precisão numa amostra sorteada de 100 correspondências: 96 % [IC 95 %: 90,2 %; 98,4 %]. O grupo marcou 23 itens e um modelo de linguagem marcou os outros 77, com uma justificação por item; isso está declarado. A correspondência em si é feita por regras de texto, não pelo modelo, que só julgou o resultado. Os 4 erros vêm de termos compostos com outro sentido («T-Shirt Dress» não é um «shirt dress») e de meias de liga que passaram o filtro de vestuário. A amostra não mede as correspondências que faltam nem as variantes: um anúncio pode juntar várias cores.
- **Evidência:** `docs/fase9_reviews.md` §9.2 e §13; `python -m src.utils.verificar_fase9 --precisao`.

## Classificação das fontes e requisitos

**36. Os CSV têm valores impossíveis e linhas inválidas: não são semiestruturados? (bloco 6)**
- **Resposta:** não. Classificamos pelo modelo de dados, não pela qualidade: os CSV têm o mesmo esquema em todas as linhas e carregam diretamente em tabelas relacionais. Os valores impossíveis (por exemplo, 3 386 unidades negativas) são um problema de veracidade, tratado pelas regras Q01 a Q10. Ressalva: o CSV não impõe tipos, por isso o ETL valida-os.
- **Evidência:** `docs/ideias.md` (P-02); `ctl.regra_qualidade`.

**37. O plano de levantamento foi escrito depois de o sistema estar construído. Não é um plano feito a posteriori? (bloco 9)**
- **Resposta:** sim, foi acrescentado a 09/11/2026, depois de a auditoria identificar a falta, e o capítulo não o esconde: o plano (4.1) descreve como seria feito numa empresa real, e o método efetivamente seguido está descrito à parte (4.2). Os RO, RC e RM são apresentados como formalização posterior, não como requisitos levantados antes da implementação. O mesmo vale para os critérios de aceitação: foram escritos a 15/12/2026, a partir dos testes existentes, e a Tabela 4.3 data essa formalização. Os RSD não foram reescritos como decisões, porque a ponte para as decisões (quem decide, sinal, ação e antecedência) já está nos cenários da Tabela 1.4.
- **Evidência:** `docs/relatorio/capitulos/cap4.typ` (secções 4.1 e 4.2).

**38. Que requisitos Must não estão cumpridos?**
- **Resposta:** um está parcial: RC8 (proteção de dados). Desde 15/12/2026, o procedimento técnico de eliminação de um titular está implementado e testado em bases temporárias (`eliminar_titular`, com lista de supressão; pergunta 66), mas faltam a base jurídica, os prazos de conservação e a retenção (a janela de 13 semanas da P-03 continua proposta). O RM1 (recriar o sistema por scripts) passou a implementado: a auditoria recriou o sistema completo, incluindo o Metabase, num clone limpo em Windows, numa stack Docker Compose isolada. No total, a 15/12/2026: 31 implementados e 4 parciais (RC8, RO7, RM7 e RM8), nenhum por implementar.
  - **O comando consegue apagar no DW principal?** Só com `--executar` e `--permitir-base-principal`; sem esta opção recusa, e foi testado só em bases temporárias.
- **Evidência:** cap. 4, Tabela 4.15; cap. 2, Tabela 2.4; secção 3 do relatório da auditoria; P-03 e as suas emendas em `docs/ideias.md`; emenda de 2026-12-15 ao ADR-0014.

**39. Se eu instalar o sistema hoje noutra máquina, obtenho o mesmo ambiente? E corre ao lado dos contentores das aulas? (bloco 15)**
- **Resposta:**
  - **Ambiente:** sim, pelo `requirements.lock`, que tem as versões exatas do ambiente testado. Validámo-lo num venv novo: ficou igual ao lock e os testes passaram.
  - **Ao lado das aulas:** sim. As portas por omissão (15434, 15433, 13000 e 17017) não colidem com as dos laboratórios e ficam fora da gama que o Windows reserva. Os contentores não têm nome fixo, por isso uma 2.ª instância arranca com `docker compose -p`.
  - **Imagens:** as dos quatro serviços têm versão exata no `docker-compose.yml` (PostgreSQL `16.15`, desde 15/12/2026; Metabase `v0.58.38`; MongoDB `8.0.34`), e um teste falha se alguém as mudar. A tag do PostgreSQL não fixa os pacotes do Debian; o digest validado fica em comentário.
- **Evidência:** ADR-0015 (emenda de 2026-12-15); `requirements.lock`; `docker/docker-compose.yml`; `tests/test_fase0_docker.py`; `netsh int ipv4 show excludedportrange protocol=tcp`.

**40. Porque não usaram as imagens dos produtos, que estão no próprio Visuelle? (bloco 8)**
- **Resposta:**
  - O enunciado pede vendas e pelo menos uma fonte de natureza distinta, e já temos fontes de três naturezas: os CSV e o Google Trends (estruturados), as reviews em JSON (semiestruturadas) e o texto livre dos produtos (não estruturado).
  - As imagens exigiam extrair variáveis com uma rede pré-treinada, só com CPU, e testar o seu valor. A experiência das reviews mostrou que uma fonte nova pode não melhorar a previsão, por isso preferimos dar esse tempo ao relatório e à defesa.
  - O caminho de cada imagem fica guardado na base de origem (`origem.produto.caminho_imagem`), para uma extensão futura; o DW não o carrega (D9).
- **Evidência:** ADR-0003; D-01b em `docs/ideias.md`; `docs/fase9_reviews.md` §10.

## Correções da auditoria final (2026-12-10)

**41. O Google Trends dos produtos não usava informação do futuro? (ADR-0021)**
- **Resposta:**
  - **Usava, na escala, e foi corrigido.** Cada termo do CSV do Visuelle vem normalizado a 100 no máximo da janela toda, por isso o valor de uma semana de 2017 dependia do pico do termo, que podia estar em 2019. Os testes de perturbação não o apanharam, porque alteram o futuro sem renormalizar o passado.
  - **Correção:** as variáveis do produto passaram a ser reescaladas, em cada semana *s*, por 100 / máximo do termo até *s*, como numa descarga feita nesse dia. O DW (`fact_interesse_pesquisa`) fica com a escala da fonte, para consulta.
  - **O que muda:** só o M1 e o M3 usam o Google Trends; o M0, o M2 e o ingénuo não mudam. A previsão por atributo também não, porque padroniza cada termo e uma escala constante não mexe nas previsões.
  - **Efeito medido** numa execução só com esta correção (2026-12-10): o M0, o M2 e o ingénuo ficaram iguais bit a bit, e as 126 comparações da previsão por atributo também (diferença máxima 0). No M1, WAPE 0,466 → 0,460, Spearman 0,550 → 0,556, top-10% 0,355 → 0,363; no M3, 0,417 → 0,430, 0,654 → 0,649 e 0,504 → 0,459. A escala com o futuro favorecia o M3.
  - **Leitura pré-registada (P-04):** sem ganho consistente do Google Trends no produto. Com todas as correções, o M1 só bate o M0 na WAPE (−0,018 [IC 95%: −0,036; −0,002]), 1 de 3 métricas; o M3 não bate o M2 em nenhuma.
- **Evidência:** ADR-0021; `src/analise/variaveis.py` (`fator_escala_gt`); `tests/unitarios/test_escala_gt.py`.

**42. A codificação dos atributos e o limiar do alerta não aprendiam com o próprio alvo? (H-02)**
- **Resposta:**
  - **Aprendiam, e foi corrigido.** Cada produto do treino recebia a média de log1p(alvo) da sua categoria, cor e tecido calculada com o seu próprio alvo, e o limiar P90 saía de previsões dentro da amostra, que são otimistas.
  - **Correção:** o treino é partido em 5 dobras, com semente fixa. A codificação de cada produto vem das outras dobras, e o limiar e o percentil saem de previsões de modelos treinados sem a dobra desse produto, como se fosse novo. O teste continua a receber a codificação de todo o treino.
  - **Alternativas rejeitadas:** a suavização para a média global reduz o viés mas não o elimina; um conjunto de validação separado no tempo tira ao treino os produtos mais recentes, que são os mais informativos.
  - **Efeito medido (2026-12-10):** no M2, WAPE 0,412 → 0,426, Spearman 0,657 → 0,649 e top-10% 0,530 → 0,506; no M0, 0,482 → 0,490, 0,564 → 0,552 e 0,394 → 0,386. Os alertas avaliáveis do M2 passam de 333 para 387, a precisão de 37,5% para 33,1% e a cobertura de 65,8% para 67,4%; a antecedência equivalente desce de 17 para 14 dias. A leitura pré-registada (P-05) mantém-se: o M2 tem WAPE menor do que o M0 nos 4 cortes de 2019, com a diferença −0,064 [IC 95%: −0,097; −0,041]. Porque desceram: pergunta 47.
- **Evidência:** emenda de 2026-12-10 ao ADR-0010; `src/analise/deteccao_precoce.py` (`_codificar`, `previsoes_fora_da_dobra`); `tests/unitarios/test_deteccao_fora_da_dobra.py`; `ml.avaliacao_deteccao` e `ml.antecedencia_deteccao`.

**43. Afinaram tudo com 2019. Como sabem que os resultados da deteção não são sorte desses cortes? (P-06)**
- **Resposta:**
  - **Com um período que nunca usámos.** Uma experiência isolada avalia os mesmos modelos em 4 cortes de 2018 (janeiro, abril, julho e outubro), sem mexer nos alertas nem nos dashboards.
  - **Com intervalos de confiança:** IC de 95 % das diferenças entre modelos por *bootstrap* emparelhado por conglomerado (a semana de lançamento), com 2 000 réplicas, semente 0 e o método dos percentis.
  - **Contra uma referência simples com a mesma informação:** a log-linear R_LOGLINEAR_D14, log1p(alvo) = *a* + *b* · log1p(talões D1–14), ajustada no treino de cada corte.
  - **Pré-registo:** as hipóteses e as regras de leitura foram escritas antes de ver os resultados (P-04 a P-06 em `docs/ideias.md`) e estão no código: cada leitura fica em `ml.robustez_leitura` como «confirmada», «não confirmada com significância» ou «refutada». Publicam-se todas, também as desfavoráveis.
  - **Resultados (2026-12-10):**
    - **H1 confirmada:** em 2018, o M2 bate o M0 na WAPE (−0,075 [IC 95%: −0,102; −0,046], 3 de 4 cortes), no Spearman (+0,137 [+0,096; +0,179]) e no top-10% (+0,152 [+0,083; +0,223]). Em 2019, também nas três, com o IC a excluir 0.
    - **H2 refutada:** em 2018, a regra sem modelo (talões D1–14) fica à frente do M2 no top-10% (0,506 contra 0,456; −0,051 [−0,117; +0,022], 0 de 4 cortes). Ver pergunta 46.
    - **Referência log-linear:** o M2 bate-a na WAPE em 3 de 4 cortes, em 2018 (−0,037 [−0,069; −0,002]) e em 2019 (−0,023 [−0,055; +0,021], com o IC a incluir 0).
- **Evidência:** `src/analise/experiencia_robustez.py`; `ml.robustez_deteccao` e `ml.robustez_leitura`; `tests/unitarios/test_experiencia_robustez.py`; emenda de 2026-12-10 ao ADR-0010.

**44. O filtro das reviews não deixava vestuário de fora? (P-07)**
- **Resposta:**
  - **Deixava algum.** Títulos como «Dress with Belt», «Boot Cut Jeans» ou «Scarf Neck Blouse» eram excluídos por uma palavra de acessório, e «long-sleeve», com hífen, não correspondia ao termo «long sleeve».
  - **Correção:** exceções às exclusões e o hífen entre palavras tratado como espaço, sem partir «t-shirt», com testes unitários com esses títulos. As reviews são reprocessadas e a experiência da Fase 9 corre de novo.
  - **Regra de leitura, fixada antes:** as reviews só passam a melhorar a previsão se, juntas ao momentum, melhorarem o MAE em pelo menos 5 das 9 combinações tipo × horizonte. A precisão de 96 % mede os falsos positivos e não foi refeita depois da recarga.
  - **Resultados (2026-12-10):** as reviews com correspondência passam de 596 458 para 605 837 (+9 379, +1,6%) e o facto de 6 402 para 6 433 linhas. Os maiores ganhos são «long sleeve» (+1 397), «maxi» (+1 367) e «black» (+1 130); só o «nylon» perde (−28). Juntas ao momentum, as reviews melhoram o MAE em 0 das 9 combinações, por isso a conclusão da Fase 9 mantém-se. A quarentena Q11 não mudou (11 013) e o `verificar_fase9` passa 14/14.
  - **A recarga voltou ao MongoDB, mas a `raw` bastava:** a primeira extração, lida da `raw` e transformada com a regra nova, dá as mesmas 6 433 linhas (E50, 15/12/2026; pergunta 68).
- **Evidência:** P-07 em `docs/ideias.md`; `src/etl/transforms/transform_reviews.py` (`EXCECOES`, `HIFEN_ENTRE_PALAVRAS`); `tests/unitarios/test_reviews_falsos_negativos.py`.

**45. Se uma carga for interrompida a meio, o que fica registado? (ETL-05)**
- **Resposta:**
  - **A execução fica como «falha», com o erro em `ctl.erro`**, também quando a interrupção é um Ctrl+C ou um `SystemExit`. Antes, o `except Exception` não as apanhava e a execução ficava «em_curso». Os dados não ficam a meio, porque cada fonte carrega numa só transação.
  - **O sucesso só se regista depois do COMMIT.**
  - Se nem o registo da falha for possível (por exemplo, o DW caiu), o processo avisa no terminal, e o README explica como fechar a execução presa.
- **Evidência:** `src/utils/controlo.py` (`registar_falha`); `src/main_etl.py`; `tests/unitarios/test_etl_falhas_e_guardas.py`; README, «Execuções presas».

**46. A H2 foi refutada. Então o modelo não serve para encontrar os produtos de topo? (P-06)**
- **Resposta:**
  - **O que deu:** nos 4 cortes de 2018, ordenar os produtos pelos talões dos primeiros 14 dias, sem modelo, pôs mais produtos no top-10% real do que o M2: 0,506 contra 0,456. A diferença é −0,051 [IC 95%: −0,117; +0,022], e o M2 não fica à frente em nenhum dos 4 cortes. Pela regra pré-registada, a diferença no sentido contrário ao esperado conta como «refutada», mesmo com o IC a incluir 0.
  - **Em 2019** o M2 fica à frente (+0,059 [−0,022; +0,143], 3 de 4 cortes), também sem significância. A vantagem no top-10% depende do período, e os 14 dias de antecedência (pergunta 14) são um resultado de 2019.
  - **O que se mantém nos dois anos, com o IC a excluir 0:** o M2 bate o M0 nas três métricas (H1 e P-05) e ordena o sortido todo melhor do que a regra (Spearman +0,067 [+0,032; +0,091] em 2018 e +0,089 [+0,041; +0,147] em 2019).
  - **Leitura para a ZAZA:** o valor do M2 está na quantidade prevista e na ordenação de todos os produtos. Para escolher só os 10% de topo, os talões dos primeiros 14 dias já fazem quase todo o trabalho, e uma regra simples é uma alternativa à altura.
  - **Porque o publicamos:** as hipóteses e as regras de leitura foram registadas antes de ver os resultados, e publicam-se todas, também as desfavoráveis.
- **Evidência:** `ml.robustez_leitura` (H2, 2018) e `ml.robustez_deteccao`; P-06 em `docs/ideias.md`; emenda de 2026-12-10 ao ADR-0010.

**47. Depois da correção H-02, as métricas da deteção desceram. Os resultados de antes estavam errados? (H-02)**
- **Resposta:**
  - **Eram otimistas.** A codificação dos atributos usava o alvo do próprio produto do treino, e o limiar P90 saía de previsões dentro da amostra. Com a correção, o M2 passou de WAPE 0,412 para 0,426, de Spearman 0,657 para 0,649 e de 0,530 para 0,506 no top-10%; a precisão dos alertas desceu de 37,5% para 33,1% e a antecedência de 17 para 14 dias.
  - **Como sabemos que é a H-02:** a execução só com a correção do Google Trends deu o M0 e o M2 iguais bit a bit aos de antes. A diferença para a execução final vem da H-02.
  - **O que mudou nos alertas:** o limiar passou a sair de previsões fora da dobra. Do M0 ao M3 há mais alertas (no M2, 333 → 387 avaliáveis), mais cobertura (65,8% → 67,4%) e menos precisão. O ingénuo, que é só a média da categoria no treino, passa de 367 para 259 alertas.
  - **A conclusão principal mantém-se:** o M2 tem WAPE menor do que o M0 nos 4 cortes de 2019, com o IC da diferença a excluir 0 (−0,064 [−0,097; −0,041]), como pedia a regra registada antes (P-05).
  - **Porque aceitamos números piores:** é a mesma escolha do ADR-0009: a validade dos resultados acima do desempenho aparente. Os números de antes ficam numa tabela «antes e depois», para quem quiser comparar.
- **Evidência:** emenda de 2026-12-10 ao ADR-0010; `ml.avaliacao_deteccao`, `ml.antecedencia_deteccao` e `ml.robustez_leitura` (P-05); `tests/unitarios/test_deteccao_fora_da_dobra.py`; P-05 em `docs/ideias.md`.

## Programa de excelência (2026-12-14 e 15)

**48. O sistema compensa? (E38)**
- **Resposta:**
  - **Sem preços nem custos, não há resposta em dinheiro.** Respondemos em grandezas contáveis, com o contrafactual sempre nomeado (relatório §2.5, «Compensa?»).
  - **Três opções:** A, sem sistema (não se mede com estes dados); B, DW e dashboards com a regra que ordena pelos talões dos dias 1 a 14; C, B mais o M2 e os alertas.
  - **Face ao M0:** em 2019, o M2 acerta em mais 6 produtos com menos 214 alertas (menos 220 falsos positivos). Os orçamentos de alertas são diferentes (387 contra 601), por isso a comparação com listas do mesmo tamanho é a do top-10%: +25 produtos em 2019 e +26 em 2018, com o IC da diferença de precisão a excluir o 0.
  - **Face à regra:** +10 em 2019 e cerca de −9 em 2018 no top-10%, com o IC a incluir o 0. Só no Spearman o M2 fica à frente nos dois anos. Se a decisão for só escolher o top-10%, B faz quase o mesmo com menos manutenção.
  - **Carga:** cerca de 7,5 alertas de produto e 2,3 de atributo por semana; o tempo por alerta não foi medido.
  - **O que falta:** um piloto com semanas de lançamento alternadas, uma métrica sem preços (fração das unidades repostas entre D+14 e D+28 que vai para os produtos do top-10%) e um critério de adoção fixado antes.
- **Evidência:** `src/analise/viabilidade.py` (lê os CSV do Anexo G); `tests/unitarios/test_viabilidade.py`; relatório §2.5 e `tab-2-opcoes`.

**49. O indicador de anomalia reagiu a março de 2020. Isso prova que deteta situações extraordinárias?**
- **Resposta:** não por si só. Em março de 2020, numa base temporária, sinalizou queda anómala nas 8 cores avaliadas, com *z* médio de −9,9. Mas é um só evento, e extremo: mostra que o indicador reage a uma rutura forte, não mede a sua sensibilidade a mudanças menores. A persistência dos 192 alertas (pergunta 16) é a outra evidência, e também não prova efeito no negócio.
- **Evidência:** cap. 7 (7.1); cap. 9 (9.1); cap. 10.

**50. Se recomeçassem o projeto, o que fariam de forma diferente?**
- **Resposta:** está na Tabela 9.6, como juízo do grupo e não como resultado.
  - Escrever cada ADR, com as alternativas, no momento da decisão.
  - Reservar os cortes de avaliação e registar a regra de leitura antes de explorar.
  - Testar a fuga de informação comparando com a informação disponível na data da previsão.
  - Corrigir antes das conclusões uma dívida que afeta os resultados, como a H-02.
  - Repetir a reprodução depois de cada fase e pedir uma a alguém de fora do projeto.
  - Gerar do código os números que mudam com o sistema.
  - Em cinco destes seis pontos, a mudança acabou por ser feita no projeto, mas tarde. A exceção é a verificação de fora do projeto.
  - Não mudaríamos a regra C1 (relatório de vendas fora dos modelos).
- **Evidência:** cap. 9 (9.6, Tabela 9.6); cap. 3 (3.2); cap. 8 (Tabela 8.12).

**51. Porquê HistGradientBoosting, porque não Prophet, e porquê regressão e não classificação? (E02)**
- **Resposta:**
  - **HistGradientBoosting na deteção:** aceita variáveis heterogéneas (atributos codificados, contagens e rácios) sem pré-processamento pesado, corre em CPU e era o modelo da análise exploratória. Os hiperparâmetros (300 iterações, taxa 0,05, semente 0) vêm do teste 2a dessa análise, sem procura nem afinação nos cortes de teste. O LightGBM não seria outra família (o scikit-learn diz que o HGB se inspira nele) e não foi testado. Com a P-06, o M2 foi comparado com duas referências sem *boosting*: bate a log-linear na WAPE, mas não a regra sem modelo no top-10% de 2018.
  - **Prophet, SARIMA e LightGBM global na previsão por atributo:** não testados. Com cerca de 3 ciclos anuais, o SARIMA tem poucas temporadas para estimar a parte sazonal, e o Prophet e o LightGBM global trazem mais parâmetros e mais risco de sobreajuste. O Holt-Winters ficou como representante dos modelos sazonais clássicos. Se algum dos outros mudaria a conclusão, não sabemos.
  - **Regressão e não classificação:** a regressão dá a quantidade e ordena o sortido todo, o que serve o planeamento; um classificador «top-10% sim/não» só daria o sim/não (não testado). O alerta é a previsão acima do P90 das previsões fora da dobra do treino, que já se conhece no dia 14.
  - **Honestidade:** fora as opções registadas nos ADR-0010 e ADR-0011, as alternativas foram reconstruídas na revisão de 12/2026, e «não testado» quer dizer que nunca correram nos dados.
- **Evidência:** relatório, cap. 7, tabela «Decisões de modelação»; ADR-0010 e ADR-0011 (emendas de 2026-12-15).

**52. O artigo do Visuelle 2.0 diz que o Google Trends funciona. Porque é que aqui não? (E13)**
- **Resposta:**
  - **O que o artigo cita:** Silva et al. (2019) preveem a série do Google Trends da Burberry, não vendas. O GTM-Transformer (Skenderi et al., 2024) prevê as vendas de produtos novos sem vendas observadas: sem o índice, a WAPE a 6 semanas sobe de 55,2% para 56,7%, um ganho de 1,5 pontos numa só partição e sem IC.
  - **O mesmo cenário aqui:** sem vendas, o nosso M1 contra o M0 também ganha na WAPE em 2019 (−0,018 [−0,036; −0,002]), mas não no Spearman nem no top-10%, e a regra P-04 pede duas das três métricas. Com 14 dias de talões (M3 contra M2), não acrescenta nada.
  - **Só a direção se compara:** outra fonte, outro grão, outro horizonte e outra partição (D-13). A escala partilha com a do GTM a propriedade de só usar semanas anteriores à previsão (ADR-0021), mas é uma só descarga.
  - **Leitura possível, não testada:** o Google Trends ajuda a «prever o presente» (Choi e Varian, 2012); aos 14 dias, o presente do produto já está nos talões.
- **Evidência:** relatório, cap. 7, «Confronto com a literatura sobre os mesmos dados»; cap. 9 (9.2 e 9.7); ADR-0021, pergunta sobre o GTM.

**53. Todos os modelos de deteção têm viés negativo e o ingénuo erra −44%. Isso não invalida a comparação? (E15)**
- **Resposta:**
  - **O sinal é o esperado:** os modelos aprendem log1p(unidades), e o expm1 da previsão aproxima a mediana, que fica abaixo da média quando as vendas são assimétricas à direita. Daí −1% no M0 e −4% a −6% no M1 a M3, sem correção de viés.
  - **A média esconde sinais contrários:** no M2, +18% em janeiro, −15% em abril, −20% em julho e −1% em outubro, a acompanhar o nível de cada coorte de teste.
  - **O ingénuo é fraco por outra razão:** com a média das unidades no lugar da média em log, o viés passa a −17% e a WAPE a 0,538, ainda pior do que a de todos os modelos. O problema é dar o mesmo valor a todos os produtos da categoria (Spearman 0,191). As referências exigentes são a regra sem modelo e a log-linear sobre os talões D1–14.
  - **A comparação mantém-se:** o Spearman e a precisão no top-10% medem a ordenação e não dependem do nível, e a vantagem do M2 sobre o M0 aparece também neles (0,55 → 0,65 e 0,39 → 0,51).
  - **Limite:** a parte de cada causa no viés não foi separada; é uma medida descritiva.
- **Evidência:** relatório, Tabela 7.5 e os pontos que a seguem; `docs/relatorio/figuras/cap7_vies_deteccao.sql`; cap. 9, «Escala da avaliação».

**54. Porque é que o facto das reviews é transacional e não um instantâneo periódico? (E06)**
- **Resposta:** só tem linha nas semanas em que o atributo teve reviews; a falta de linha é quota 0. Um instantâneo periódico teria uma linha por atributo e semana, mesmo sem reviews. Por isso, ao agregar semanas, o denominador soma-se sobre todas as semanas do período.
- **Evidência:** cap. 5, «Os factos»; Anexo A, A.4; emenda de 2026-12-14 ao ADR-0006.

**55. `fact_previsao` mistura dois grãos; isso não viola Kimball? (E06)**
- **Resposta:** sim, é um desvio deliberado (ADR-0006). É um só processo, previsto contra observado, com um catálogo de modelos e uma vista de avaliação. O risco de misturar níveis é controlado pelo `CHECK` (`08_factos_analiticos.sql:75`) e por três testes: um sobre as consultas dos dashboards e um por nível. Dois factos duplicariam a avaliação e os dashboards.
- **Evidência:** `test_niveis_de_previsao_nunca_misturados`, `test_fact_previsao_nivel_produto`, `test_fact_previsao_nivel_atributo`; emenda de 2026-12-14 ao ADR-0006.

**56. Porque não Inmon? (E06)**
- **Resposta:** é uma análise reconstruída, não comparada na altura. Um armazém em 3FN com data marts dependentes repetiria a origem, que já está em 3FN, e as dimensões conformadas já integram os factos (Kimball & Ross, 2013, pp. 28–29).
- **Evidência:** cap. 5, tabela das decisões de modelação (linha do modelo dimensional sem armazém normalizado intermédio); nota de 2026-12-14 ao ADR-0002.

**57. Onde estão o bronze, o silver e o gold? Porque não um lakehouse? (E06)**
- **Resposta:** os ficheiros, a `raw` e o MongoDB são o bronze; a `stg` é o silver, mas transitória; o `dw` é o gold; `ml` e `ctl` ficam fora. O lakehouse resolve os problemas de um data lake mais um DW e serve a nuvem; o sistema não tem nenhum dos dois. Armbrust et al. (2021) são da Databricks: servem para definir os termos, não como avaliação independente.
- **Evidência:** nota de 2026-12-14 ao ADR-0002; cap. 5 (camadas).

**58. Posso somar a intensidade, ou fazer a média das quotas? (E06)**
- **Resposta:** não. A intensidade recalcula-se como Σ unidades ÷ Σ pares, e as taxas como soma ÷ soma.
- **Evidência:** Anexo A, Tabela A.1 (aditividade).

**59. Que tipo de SCD usaram? (E07)**
- **Resposta:** tipo 1 em todas as dimensões, escolhido por atributo. Categoria, cor e tecido só mudam por correção. A `data_lancamento_ref` muda com a data de referência: cada carga sobrescreve-a, e as versões ficam em `raw.produto_marco`. Um tipo 2 guardaria a data conhecida em cada carga, que nenhum consumidor pede, porque os modelos a recalculam dos factos. O tipo 2 fica como desenho para produção (região e formato da loja, termo de pesquisa). A comparação com o tipo 2 é reconstruída.
- **Evidência:** ADR-0002, perguntas do júri e nota de 2026-12-14; cap. 5, tabela «Política de alteração por dimensão».

## Programa de excelência: código de produção e experiências (2026-12-15)

**60. Isso é notificação de falhas? Porque não Airflow? E se o Docker estiver parado? (RO7; bloco 17)**
- **Resposta:**
  - **É um aviso passivo, e por isso o RO7 fica parcial.** O comando `python -m src.agendamento` mostra e, com `--registar`, regista a tarefa semanal no Agendador do Windows ou no cron. Uma falha vê-se no código de saída do micro-lote, no cartão «Aviso: execuções a rever» do dashboard 6 e no código 3 de `--verificar`. Notificar seria o aviso chegar a alguém sem que o vá procurar, e isso precisa de um canal (correio ou mensagens) que o projeto não tem.
  - **Porque não um orquestrador:** para um lote por semana, seria mais um serviço e outra base de metadados a disputar memória com o Metabase (ADR-0018). Com várias cadeias dependentes ou novas tentativas automáticas, já compensava.
  - **Docker parado:** nada chega à base nem ao Metabase. O aviso vem de fora: o código de saída, que fica no Agendador ou no registo do cron, ou o 1 de `--verificar`, se o DW ainda estiver parado quando se verifica.
  - **Limite:** o registo real da tarefa nunca foi exercitado; não a registamos na apresentação, porque avançava a base de demonstração.
- **Evidência:** ADR-0025 e a sua emenda; `src/agendamento.py`; `tests/unitarios/test_agendamento.py`; `python -m src.agendamento --verificar --base visuelle_dw` (saída 0 a 15/12/2026).

**61. Afinal o momentum dos talões melhora a previsão ou não? (P-09; bloco 13)**
- **Resposta:**
  - **Melhorou nas origens de 2019, que orientaram o desenho, e não se repete fora delas.** Com o protocolo da Fase 6 e o início do teste em 2018-07-02, nas 27 origens do 2.º semestre de 2018, o ganho de MAE do momentum a 1 semana face ao sazonal ingénuo é +0,034 [−0,039; 0,083] na categoria, −0,059 [−0,186; 0,030] na cor e −0,014 [−0,089; 0,048] no tecido. Pela regra registada antes de correr, a H3 é **refutada**. De dezembro de 2019 a fevereiro de 2020, o momentum também perde.
  - **O que isto não é:** uma validação. O período foi treino e padronização das previsões de 2019, e os cortes de 2018 já tinham sido usados no produto; o registo di-lo.
  - **O que muda na mensagem:** dizemos «ganho nas origens de 2019; não se repete no 2.º semestre de 2018 nem em dez/2019–fev/2020». Os números de 2019 ficam, e os resultados principais (P-04 a P-07) não mudam.
  - **Porque o publicamos com o mesmo destaque:** a regra decidia o texto antes de se conhecer o resultado.
- **Evidência:** P-09 em `docs/ideias.md`; `docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md`; `G_previsao_atributo_2018s2.csv`; emenda de 2026-12-15 ao ADR-0011.

**62. O vosso modelo é melhor do que a decisão que a empresa já tomou? (P-10; bloco 12)**
- **Resposta:**
  - **Nos dados, sim, nos dois anos e nas duas métricas.** A decisão revelada da empresa é a ordenação pelo stock que ela colocou até D+14. O M2 ordena melhor: 2018, Spearman +0,100 [+0,062; +0,135] e top-10 % +0,110 [+0,037; +0,184]; 2019, Spearman +0,077 [+0,043; +0,116] e top-10 % +0,092 [+0,004; +0,184] (3 de 4 cortes; é a célula com menos margem). A leitura é «confirmada».
  - **O contexto, sempre ao lado:** os cortes não são novos; o M2 também usa o stock e as lojas abastecidas, por isso o resultado era o provável; e o stock até D+14 inclui reposições que já podem reagir às vendas. O M0, que tem o stock mas não os talões, fica abaixo da ordenação pelo stock sozinho.
- **Evidência:** P-10 em `docs/ideias.md`; `docs/auditoria/2026-12-14-excelencia/resultados_empresa_d14.md`; `G_referencia_empresa_d14.csv`; emenda de 2026-12-15 ao ADR-0010.

**63. O P90 e o |z| ≥ 3 são os limiares ótimos? (P-11; blocos 10 e 12)**
- **Resposta:** não dizemos que sejam. A curva de limiares, registada antes de correr, é descritiva: entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 23,4 % a 44,7 %, a cobertura de 84,2 % a 55,3 % e os produtos marcados de 36,3 % a 12,5 %. No atributo, os alertas persistem mais do que a taxa de base em toda a grelha de |*z*| (2 a 3,5), e um alerta com |*z*| ≥ 3 persiste mais do que um quase-alerta, em parte por construção. Escolher agora outro limiar seria escolher pelo teste; o limiar é uma decisão de negócio (quantos alertas por semana se conseguem rever), e por isso fica com a direção (Tabela 4.11).
- **Evidência:** P-11 em `docs/ideias.md`; `resultados_limiares.md`; `G_curva_limiares_produto.csv` e `G_curva_limiares_atributo.csv`; emendas de 2026-12-15 aos ADR-0010 e ADR-0023.

**64. Quanto se pode confiar numa previsão do M2? Têm intervalos? (P-12; bloco 12)**
- **Resposta:** o sistema dá previsões pontuais. Numa experiência à parte, um intervalo empírico pelos resíduos fora da dobra: o de 80 % está calibrado em 2018 (cobertura média de 79,8 %) e cobre menos do que o nominal em 2019 (74,5 %), sem assimetria clara, por isso a ligação à deriva de nível não se sustenta; o de 95 % cobre 94,7 % e 90,2 %. O registo já esperava menos cobertura em 2019. Os intervalos ficam num CSV, não no `fact_previsao` nem nos dashboards. A parte B (atributo) não foi executada.
- **Evidência:** P-12 em `docs/ideias.md`; `resultados_intervalos.md`; `G_intervalos_previsao.csv`.

**65. A vossa monitorização da deriva funciona? (RM7, P-08; bloco 18)**
- **Resposta:** pela regra registada antes de calcular qualquer janela, «o mecanismo comporta-se como descrito»: nas 13 séries que batiam a referência em 2019, ficam assinaladas 100 de 611 janelas de 2019 (16,4 %) e 17 de 29 no período de 2019-12-23 a 2020-02 (58,6 %); não é validação, porque o resultado agregado desse período já era conhecido e são 29 janelas sobrepostas. É retrospetiva: as previsões guardadas acabam em fevereiro de 2020, por isso não diz se março de 2020 seria assinalado. O RM7 fica parcial: faltam previsões prospetivas imutáveis e uma regra de revisão validada.
- **Evidência:** P-08 em `docs/ideias.md`; `resultados_monitorizacao.md`; `dw.vw_monitorizacao_modelo`; `tests/test_operacao_monitorizacao_dw.py`; emenda de 2026-12-15 ao ADR-0025.

**66. Um cliente pede para ser apagado. O que fazem? (RC8; bloco 20)**
- **Resposta:** `python -m src.utils.eliminar_titular --cliente-id N --base … --origem …` primeiro simula e conta o que apagaria; com `--executar`, regista o titular numa lista de supressão fora do Git e apaga-o da origem, da `raw`, da `stg`, de `dw.fact_compra`, da quarentena e, para as reviews, do MongoDB. A lista existe porque a aterragem é imutável: sem ela, uma reimportação traria o titular de volta. Recusa as bases principais sem `--permitir-base-principal`. Foi testado só em bases temporárias e não foi aplicado ao sistema académico, porque mudaria os números publicados. Os agregados não são recalculados, e um restauro de uma cópia traz o titular de volta (volta a correr-se a eliminação). O RC8 continua parcial: a base jurídica e os prazos são decisões da organização.
- **Evidência:** emenda de 2026-12-15 ao ADR-0014; P-03 e as suas emendas; `tests/test_protecao_dados.py`.

**67. E se o disco falhar? (RM8; bloco 19)**
- **Resposta:**
  - **Reconstrução** a partir das fontes imutáveis (SHA-256) e do código, estimada em 45 a 75 min.
  - **Cópias lógicas com teste de restauro** (`python -m src.utils.copias`) para o que a reconstrução não devolve: o `metabase_app` e o histórico do controlo. O `verificar` restaura cada cópia numa base temporária e compara-a com a impressão tirada no momento da cópia.
  - **No mesmo disco:** protegem de erros lógicos, não de uma avaria. Em produção: cópia física com WAL noutro servidor, agendada e cifrada, e a `METABASE_ENCRYPTION_KEY` definida. O RM8 fica parcial, e a execução real sobre as quatro bases está por fazer.
- **Evidência:** ADR-0024 e a sua emenda; `src/utils/copias.py`; `tests/test_copias_restauro.py`.

**68. A `raw` ocupa 1,4 GB. Conseguem mesmo reprocessar sem a origem? (E50; bloco 21)**
- **Resposta:** sim, com `python -m src.utils.verificar_reprocessamento`, que não abre a origem nem o MongoDB (nos testes, a origem é inalcançável). Reconstrói os factos numa base temporária com o mesmo código de carga e compara-os com o DW nos dois sentidos. A primeira extração das reviews, com a regra da P-07, dá as mesmas 6 433 linhas do facto. A Q08 tem 0 casos, por isso não há ganho a mostrar aí. A comparação dos cinco factos com o DW principal não foi corrida.
- **Evidência:** `tests/test_reprocessamento.py`; emenda de 2026-12-15 ao ADR-0002.

**69. O ETL consegue escrever na origem? (E51; bloco 20)**
- **Resposta:** o código só faz leituras, numa transação só de leitura. Desde 15/12/2026 pode também ler com o papel `etl_leitura`, que só tem `SELECT`: um `INSERT`, `DELETE`, `TRUNCATE` ou `CREATE` dá «permission denied», mesmo que a sessão desligue o modo só de leitura (testado numa base temporária). Na origem principal, o papel ainda não foi ativado (faltam as variáveis no `.env`), por isso hoje a barreira é a transação; dizê-lo assim.
- **Evidência:** emenda de 2026-12-15 ao ADR-0001; `tests/test_protecao_dados.py::test_papel_so_de_leitura_le_a_origem_mas_nao_a_altera`; `tests/unitarios/test_papel_leitura_origem.py`.

**70. Como sabem que ninguém editou um script SQL depois de aplicado? (E32; bloco 21)**
- **Resposta:** cada script fica com o seu SHA-256 em `ctl.script_sql`, e o `criar_dw --atualizar` recusa um script aplicado que tenha mudado. Desde 15/12/2026 há também um manifesto versionado (`database/dw/manifesto_sha256.csv`) e um teste unitário que o compara com os ficheiros na CI e antes de cada commit, sem precisar de um DW. Um script novo tem de acrescentar a sua linha. Limite: mudar a linha do manifesto «aceita» uma edição; a barreira é a revisão do commit.
- **Evidência:** `tests/unitarios/test_scripts_sql_aplicados.py`; ETL-09; emenda de 2026-12-15 ao ADR-0016.

**71. Como reproduzem uma previsão antiga? Que modelos guardam? (RM9; bloco 12)**
- **Resposta:** as previsões dos cortes de avaliação estão no `fact_previsao`, ligadas ao modelo e à execução (RM6), e os modelos são determinísticos. Os 5 do corte operacional (os 4 HistGradientBoosting e o ingénuo) ficam guardados, com o commit, os parâmetros, o SHA-256 dos dados de treino e a distribuição fora da dobra, e `python -m src.analise.artefactos` confere-os; cada gravação entra num registo de versões. Retreinar com os mesmos dados dá o mesmo ficheiro, byte a byte. A previsão por atributo não tem artefacto, porque se reajusta em cada origem.
- **Evidência:** emenda de 2026-12-15 ao ADR-0010; `src/analise/artefactos.py`; `tests/unitarios/test_deteccao_fora_da_dobra.py`.

**72. Recalcularam os números. Isso não é verificar o próprio trabalho? (P-21)**
- **Resposta:** é, e dizemo-lo: não é uma verificação independente, porque usa as mesmas definições e foi o grupo a escrevê-la. O que acrescenta é outro caminho de código (SQL e NumPy, sem importar `src.analise` e sem treinar): o alvo é igual em 9 435 linhas, o IC de M2 − M0 na WAPE de 2019 (−0,064 [−0,097; −0,041]) reproduz-se exatamente, fica abaixo de 0 com as sementes 1 a 20, e as 28 linhas da robustez são coerentes. Os valores já eram conhecidos, e o IC de 2018 não foi refeito.
- **Evidência:** P-21 em `docs/ideias.md`; `docs/auditoria/a8_numeros_finais.py`; `docs/auditoria/evidencias/a8_*.csv`; `resultados_a8.md`.

**73. Porque retiraram a P-13?**
- **Resposta:** porque o resultado já era provável antes de correr: a diferença de viés do momentum em 2020 já estava publicada, e uma revisão de 14/12 já tinha visto a direção da variante. Correr seria confirmar o que já se viu. No cap. 9, a hipótese do fim dos lançamentos fica como formulada depois de ver o resultado e não testada.
- **Evidência:** P-13 em `docs/ideias.md`.

**74. A permutação, os hiperparâmetros e os segmentos mudam alguma conclusão? (P-15 a P-18)**
- **Resposta:** não; são descritivos e não substituem os resultados oficiais. Os talões são o grupo de maior peso no M2 em 2018 e 2019 (a ablação já o fazia esperar); a P-05 e a H1 aguentam as 11 configurações de hiperparâmetros (sem IC, por isso mais fraco do que a leitura oficial), a H2 fica refutada em todas, e o tamanho do treino, sozinho, não explica a H2. Nos segmentos, só comentamos as ordens que se repetem nos dois anos, sempre com o n.
- **Evidência:** P-14 a P-18 em `docs/ideias.md`; `resultados_descritivas.md`; `docs/auditoria/2026-12-14-excelencia/E52*.csv`.

**75. Porque é que os cortes de 2018 do produto são «validação independente parcial» e o 2.º semestre de 2018 por atributo não é? (P-06, P-09)**
- **Resposta:** os dois reusam dados já vistos, e nenhum é uma validação em dados novos. A P-06 foi registada na auditoria final com a formulação «validação independente parcial»: os cortes de 2018 nunca serviram para escolher o desenho, mas são coortes do mesmo dataset; os seus resultados e o seu texto não mudam. O programa de excelência tem uma regra mais estrita: nenhum resultado novo se chama «independente». Além disso, o 2.º semestre de 2018 não é virgem na previsão por atributo: foi treino e padronização das previsões de 2019, e as suas intensidades são o sazonal ingénuo dos alvos de 2019. Por isso a P-09 diz «não é validação independente, em nenhum sentido».
- **Evidência:** P-06 e P-09 em `docs/ideias.md`; `docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md`; cap. 7, tabela «O que não é validação independente».
