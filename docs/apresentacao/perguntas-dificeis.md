# Perguntas difíceis

> Perguntas que um professor exigente faria, com resposta curta e evidência (`CLAUDE.md` §4.4). Base: as 25 perguntas da secção 11.2 do relatório da auditoria inicial, atualizadas a 09/11/2026 com as decisões aprovadas (D-01a a D-14, D-10 confirmada, ADR-0019, P-02), mais as perguntas do ADR-0019, da classificação das fontes e do plano de requisitos. Revistas a 10/12/2026 com a auditoria final (DOC-01, DOC-02, LING-10, RAST-14), que acrescentou as perguntas 41 a 45, e com os números da execução final de 2026-12-10, que acrescentou as perguntas 46 e 47. O programa de excelência acrescentou, a 15/12/2026, as perguntas 48 a 59 (Etapa 1) e 60 a 75 (código de produção e experiências pré-registadas). A 18/12/2026 (E19), cada pergunta passou a abrir com uma linha «Em 20 s», as respostas com mais de 130 palavras foram encurtadas (os pormenores que saíram continuam no relatório e nas evidências indicadas), as perguntas 1, 6, 8, 9, 22 e 25 foram alargadas, e entraram a lista das 15 mais prováveis e as perguntas 76 a 96 (integração, escala e desempenho; P-19 a P-23; requisitos parciais; RGPD, COVID-19, custo dos alertas, ablação, BPMN e STM; uso de IA e autoria). A 19/12/2026 entraram a pergunta 97 (o defeito encontrado na bateria final) e a 98 (a reprodução noutra máquina, P-23), e a 83 passou a ter o resultado da P-23. Atualizar cada resposta quando a «Falta» for resolvida.
>
> **Números:** os da deteção por produto e os das reviews são os da execução final de 2026-12-10, com as correções P-04 a P-07 (14 dias, 0,506, 33,1%, 387 alertas avaliáveis, os 14 alertas da Fase 10). Os de antes ficam nas perguntas 41, 42 e 47, para comparação. Os da previsão por atributo e os da persistência dos alertas por atributo não mudaram.

**Como treinar:** dizer primeiro a linha «Em 20 s» (45 palavras ou menos, cerca de 20 segundos) e só passar à resposta completa se o júri pedir; a resposta completa cabe em menos de 1 minuto (130 palavras ou menos); ter a evidência pronta a mostrar. Os números de bloco remetem para `notas.md`.

## As 15 mais prováveis

Treinar primeiro estas, por esta ordem: 1 (big data), 9 (CDC e velocidade), 76 (lote ou fluxo; MQTT), 30 (MongoDB), 6 (grão), 59 (SCD), 10 (idempotência), 11 (fuga de informação), 17 (Google Trends), 14 (antecedência de 14 dias), 15 (os alertas acertam?), 46 (H2 refutada), 61 (momentum e P-09), 25 (quem fez o quê, e a IA) e 92 (os números foram inventados?). A seguir: 95 (quem validou os 96 %), 48 (compensa?), 20 (2019 é independente?), 62 (P-10), 82 (P-22) e 80 (P-20). A escolha é um juízo do grupo, a partir do enunciado e dos pontos mais frágeis dos resultados.

## Enquadramento e dados

**1. Porque é que isto é um cenário de big data? (bloco 16)**
- **Em 20 s:** É big data moderado e assumido: volume real mas de gigabytes (2,6 GB no DW), velocidade emulada e medida em micro-lotes semanais, variedade com tabelas e JSON, veracidade com 13 regras e quarentena. A escala acima disto está estimada, não medida.
- **Resposta:**
  - **Volume:** real mas moderado: 3,2 M de talões, 863 MB na origem, 2,6 GB no DW (pergunta 79) e 1,28 M de reviews.
  - **Velocidade:** emulada e medida: um micro-lote de uma semana entra em cerca de 52 s.
  - **Variedade:** relacional, séries externas e JSON (ADR-0019).
  - **Veracidade:** 13 regras de qualidade e 14 631 registos em quarentena.
  - **Valor:** a deteção poupa 14 dias de vendas nos cortes de 2019; nos de 2018, a regra sem modelo fica à frente (pergunta 46).
  - **Escala:** medida ao volume atual e na semana de pico (P-19, 18/12/2026; pergunta 81); a 10× e a 100×, estimada, não medida (§1.4, «Caminho de escala»). Os primeiros limites são a carga inicial, que passa a janela inteira pela memória (a reta da P-19 chega a 8 GB com cerca de 17 milhões de linhas de talões, 5,4 vezes as de hoje), e a análise, que relê o histórico em cada lote. Spark, só depois de agregar no motor (pergunta 77).
- **Evidência:** `docs/enquadramento_5v.md` (tabela dos 5 V, com números de 10/11/2026); `docs/fase10_microlotes.md` §4; `docs/auditoria/2026-12-14-excelencia/e16_escala.py`.
- **Feito:** cap. 1, secção 1.4 (Tabela 1.2).

**2. Onde estão os dados semiestruturados e não estruturados? (bloco 8)**
- **Em 20 s:** Nas reviews da Amazon: o JSON das reviews e dos produtos é semiestruturado, e o texto é não estruturado. Ficam no MongoDB, e para o DW vai só um facto agregado atributo × semana.
- **Resposta:** nas reviews do Amazon Reviews 2023 (Amazon_Fashion): os registos JSON de reviews e produtos são semiestruturados; o texto das reviews é não estruturado. Ficam no MongoDB, e o ETL leva um facto atributo × semana para o DW.
  - Está implementado e integrado desde 09–10/11/2026 (P-01, PR #1): 1,28 M de reviews no MongoDB, na janela do Visuelle; o facto `dw.fact_opiniao_atributo` (atributo × semana); o `verificar_fase9` passa 14/14 e reconta a partir dos ficheiros originais.
- **Evidência:** `docs/decisoes/ADR-0019-reviews-amazon-mongodb.md`; `docs/fase9_reviews.md`; `python -m src.utils.verificar_fase9`.

**3. O que é real e o que é simulado?**
- **Em 20 s:** Reais: os dados do Visuelle 2.0 e as reviews da Amazon. Simulados: o sistema operacional da empresa, a passagem do tempo (a data de referência) e a própria empresa, a ZAZA, idealizada a partir da Nuna Lie.
- **Resposta:** reais: os dados (Visuelle 2.0 e reviews da Amazon). Simulados: o sistema operacional (origem importada dos CSV), a passagem do tempo (data de referência) e a empresa (ZAZA, idealizada a partir da Nuna Lie).
- **Evidência:** ADR-0001, ADR-0005, ADR-0017; a tabela «real / emulado» dos 5 V em `docs/enquadramento_5v.md`.
- **Feito:** cap. 1, secção 1.4 (Tabela 1.2).

**4. Como obtiveram os dados e em que condições os podem usar? (bloco 2)**
- **Em 20 s:** Pelo formulário oficial do HumaticsLab. Sem licença declarada, o uso é só académico, com citação e sem redistribuição: os ficheiros não estão no Git, e a integridade verifica-se por SHA-256. As reviews seguem as mesmas regras.
- **Resposta:** pelo formulário oficial do HumaticsLab, antes de 30/10/2026. Os autores não declaram uma licença, por isso o uso é só académico, com citação de Skenderi et al. (2022) e sem redistribuição; os CSV não estão no Git e a integridade é verificada por SHA-256. As reviews da Amazon também não têm licença declarada: mesmas regras, com citação de Hou et al. (2024).
- **Evidência:** `data/sources/README.md` (Proveniência e Integridade); cap. 2 (licença e condições de acesso); D-10 confirmada a 09/11/2026.

**5. Porque é que a empresa é a ZAZA e os dados são da Nuna Lie?**
- **Em 20 s:** A ZAZA é a empresa idealizada que o enunciado pede; os dados reais são da Nuna Lie, através do Visuelle 2.0. O nome entra na narrativa e na interface; os identificadores técnicos ficaram `visuelle_*`, para não arriscar regressões.
- **Resposta:** a ZAZA é a empresa idealizada que o enunciado pede; os dados reais vêm da Nuna Lie, através do Visuelle 2.0. O nome ZAZA entra na narrativa e na interface; os identificadores técnicos (`visuelle_*`) ficam iguais, para não arriscar regressões.
- **Evidência:** ADR-0017; decisão D-04; `docs/glossario.md`; no Metabase, o site, a coleção e o administrador (`admin@zaza.local`).
- **Feito:** o relatório usa a ZAZA (cap. 1, secção 1.2).

## Arquitetura e integração

**6. Qual é o grão de cada tabela de factos? (bloco 1)**
- **Em 20 s:** Cada facto tem a chave primária no grão, com a frase «uma linha é…»: por exemplo, `fact_compra` é uma linha de talão e `fact_reposicao` é produto × loja × semana ISO. O único desvio deliberado é o `fact_previsao`, com dois níveis (pergunta 55).
- **Resposta:** cada facto tem a chave primária no grão. Os sete factos, com a frase «uma linha é…»:
  - `fact_compra`: uma linha de talão de um cliente fidelizado;
  - `fact_reposicao`: produto × loja × semana ISO;
  - `fact_relatorio_vendas`: produto × loja × semana do ciclo (as 12 semanas após o lançamento);
  - `fact_interesse_pesquisa`: atributo × semana do Google Trends (índice relativo 0–100);
  - `fact_tendencia_atributo`: atributo × semana, com os indicadores de tendência;
  - `fact_previsao`: modelo × entidade × origem × período-alvo, nos dois níveis (produto e atributo);
  - `fact_opiniao_atributo`: atributo × semana das reviews da Amazon (contagens e somas, que se somam entre semanas mas não entre atributos; as taxas estão na vista `dw.vw_opiniao_atributo`).
  - **E as medidas somam-se?** Só as aditivas: a intensidade e as taxas recalculam-se como soma ÷ soma (pergunta 58).
- **Evidência:** `database/dw/06_factos_internos.sql`, `07_google_trends.sql`, `08_factos_analiticos.sql`, `12_reviews.sql`; ADR-0006.

**7. Porque dois PostgreSQL e não um? E porque mais um MongoDB? (blocos 1 e 8)**
- **Em 20 s:** A origem simula o sistema transacional e o DW o analítico; separá-los torna a extração um passo explícito e testável. O MongoDB guarda os documentos das reviews na forma original. Cada sistema guarda a forma de dados para que foi feito.
- **Resposta:** a origem simula o sistema transacional e o DW é o sistema analítico; separá-los torna a extração um passo explícito e testável. O MongoDB guarda os documentos das reviews na sua forma original. Cada sistema guarda a forma de dados para que foi feito.
- **Evidência:** ADR-0001; ADR-0019; `docker/docker-compose.yml`.

**8. Onde está o data lake? (bloco 1)**
- **Em 20 s:** Não há um lago com esse nome. A aterragem são os ficheiros imutáveis com manifesto SHA-256, a `raw` guarda cada extração, e a `stg` e o `dw` fazem de silver e gold. Ficheiros Parquet seriam a alternativa; a esta escala, não compensavam.
- **Resposta:** não há um lago com esse nome. Os ficheiros originais ficam imutáveis, fora do Git, com manifesto SHA-256 (aterragem); o esquema `raw` guarda o que cada execução extraiu; `stg` e `dw` fazem de silver e gold. As reviews seguem o mesmo padrão de aterragem.
  - **Porque não ficheiros Parquet?** Um medalhão em Parquet com DuckDB foi a opção B do ADR-0002, com as alternativas reconstruídas depois: duas tecnologias e menos restrições do SGBD (chaves, `CHECK`), para cerca de 155 MB de CSV. Com mais volume, passaríamos a Parquet. O lakehouse é a pergunta 57.
- **Evidência:** ADR-0002 (opção B e perguntas do júri); `data/sources/README.md`; `src/etl/loaders/loader.py` (`copiar_raw_versionado`).

**9. Isto é CDC? Onde está a velocidade? (bloco 3)**
- **Em 20 s:** Não é CDC: é extração incremental por data de referência, com watermark por fonte. A velocidade é emulada em micro-lotes de uma semana de negócio, medidos: cerca de 52 s com as tendências. O CDC fica como evolução para produção.
- **Resposta:**
  - Não é CDC: é extração incremental por data de referência, com *watermark* por fonte.
  - A velocidade é emulada e medida em micro-lotes de uma semana de negócio, numa base de demonstração (D-02).
    - Na execução final (2026-12-10), o ETL de uma semana demorou 13 a 14 s.
    - Com as tendências, o lote demorou cerca de 52 s; com a deteção, 232 s, porque a H-02 ajusta cada modelo mais 5 vezes por corte.
  - Kafka e Debezium ficaram de fora pelo custo, pela memória e pelo prazo, e porque as decisões apoiadas são semanais. O CDC fica descrito como evolução.
  - Lote ou fluxo, *pull* ou *push*, e o MQTT da PL02: pergunta 76. Registos atrasados e CDC em produção: pergunta 78.
- **Evidência:**
  - `database/dw/02_ctl.sql`, a tabela `ctl.watermark`, comentada como «NÃO é CDC»;
  - ADR-0005;
  - `docs/fase10_microlotes.md` §4;
  - um lote ao vivo, com `python -m src.main_microlotes --semanas 1`, e a dashboard dos micro-lotes.

**10. Se correrem a carga duas vezes, o que muda? (bloco 5)**
- **Em 20 s:** Nada nos dados de negócio; só mudam os registos técnicos do `ctl`. Os factos entram por upsert na chave do grão e só reescrevem linhas que mudaram. A auditoria verificou-o: 42 tabelas iguais depois da segunda execução.
- **Resposta:** nada nos dados de negócio; só os registos técnicos de `ctl`. A auditoria verificou-o: 42 tabelas iguais depois da segunda execução.
- **Evidência:** `src/etl/loaders/loader.py` (`IS DISTINCT FROM` em `copiar_raw_versionado` e `carregar_facto`); `tests/test_fase3_factos.py` (`test_reexecucao_a_mesma_data_e_idempotente`).

**11. Como sabem que os modelos não usam informação do futuro? (bloco 11)**
- **Em 20 s:** Por regras de desenho testadas: cada variável só usa dados anteriores ao instante do cálculo, e os testes de perturbação mostram que mudar o futuro não muda o passado. Prova extra: a base de demonstração, só com dados até 2019-10-28, deu as mesmas 71 previsões.
- **Resposta:**
  - **Por regra de desenho testada.** Exemplo: o Google Trends da semana em curso não entra, e o indicador da semana *s* só usa talões com dia anterior a *s* + 7. Os testes de perturbação mostram que alterar o futuro não muda o passado.
  - **Por uma prova à parte (D-02).** A base de demonstração tinha dados só até 2019-10-28. Mesmo assim, deu exatamente as mesmas previsões do M2 que o DW principal, com dados até 2020-02-24, para os 71 produtos que chegaram ao dia 14 nessa semana, e os mesmos 14 alertas. Repetido a 2026-12-10 com o código final: as 71 previsões são iguais.
- **Evidência:** `src/analise/indicadores.py` (docstring); `tests/test_fase3_factos.py` (`test_nenhum_passo_incremental_carrega_informacao_futura`); `tests/test_fase5_analise.py` (`test_variaveis_reais_nao_usam_dados_da_origem_em_diante`); ADR-0009 e ADR-0021 (pergunta 41); `docs/fase10_microlotes.md` §4.

## Análise e modelos

**12. Porque não usaram o `sales.csv`, que é a fonte do artigo? (bloco 10)**
- **Em 20 s:** Porque é um subconjunto selecionado de pares produto × loja: medir a procura com uma seleção que depende do resultado enviesaria os indicadores. A procura mede-se com os talões; o relatório fica fora dos modelos e nunca se soma aos talões.
- **Resposta:** é um subconjunto selecionado de pares produto × loja, e medir a procura com uma seleção dependente do resultado enviesaria os indicadores. A procura mede-se com os talões de clientes fidelizados; o relatório fica fora dos modelos e nunca é somado aos talões.
- **Evidência:** `data/sources/README.md` («subconjunto selecionado»); `database/dw/08_factos_analiticos.sql` (comentário do topo); ADR-0007.

**13. Como distinguem «a empresa comprou mais» de «os clientes querem mais»? (bloco 10)**
- **Em 20 s:** Pela intensidade: unidades por par produto × loja ativo. Mais produtos em loja aumentam as vendas sem haver mais procura; dividir pelos pares ativos retira esse efeito.
- **Resposta:** pela intensidade: unidades por par produto × loja ativo. Mais produtos em loja aumentam as vendas sem aumento de procura; dividir pelos pares ativos retira esse efeito.
- **Evidência:** `src/analise/indicadores.py` (`calcular_indicadores`); ADR-0008. É um ponto forte: dizê-lo cedo.

**14. O que é a deteção precoce no vosso sistema e com quanta antecedência? (bloco 12)**
- **Em 20 s:** Aos 14 dias, o M2 prevê as vendas seguintes e alerta acima do P90. Em 2019, vale 14 dias de vendas face à regra sem modelo (na prática, 11 a 14; o IC começa em 0); em 2018, a regra fica à frente.
- **Resposta:** aos 14 dias, o M2 prevê as unidades dos dias 14 a 83 e alerta acima do P90 (pergunta 42).
  - **Antecedência:** contra a regra sem modelo, que ordena pelas vendas acumuladas e só iguala o M2 no top-10% (0,506) com mais 14 dias de vendas. O M0 e o M1, sem talões, não a batem.
  - **Incerteza:** estimativa pontual, de critério estrito: em *k* = 11 e 12, a regra fica a 0,00004 do M2, por isso 11 a 14 dias na prática; e o IC de M2 − regra no top-10% de 2019 (+0,059 [−0,022; +0,143]) inclui o 0, logo um IC de 95% da antecedência começaria em 0 dias.
  - **Ressalva:** em 2018, a regra fica à frente (pergunta 46): os 14 dias são um resultado de 2019.
- **Evidência:** `docs/fase5_analise.md` §7.5; `ml.antecedencia_deteccao` e `ml.curva_espera_deteccao`; `src/analise/avaliacao_alertas.py`; `ml.robustez_deteccao` (2019, `P_M2_TALOES` − `R_REGRA_D14`, `prec_top10`); relatório, §7.6, ressalvas.

**15. Os alertas acertam? (bloco 12)**
- **Em 20 s:** Em 2019, um em cada três: 33,1% dos 387 alertas do M2 estavam no top-10% real, contra 10% ao acaso, e cobriram 67,4% desse top-10%. Não confundir com a precisão da ordenação, 0,506. Por atributo, os alertas persistem cerca de 4 vezes mais.
- **Resposta:**
  - **Produtos:** em 2019, 33,1% dos 387 alertas avaliáveis do M2 estavam no top-10% real, e os alertas cobriram 67,4% desse top-10%, contra 10% ao acaso. Não confundir com a precisão da ordenação no top-10% (0,506).
  - **Atributos (*z*-score):** 72% das quedas e 47% das subidas mantêm-se nas 4 semanas seguintes, contra 18% e 12,5% nas semanas sem alerta (*lift* de 4,0 e 3,7). Nas cores, as subidas quase não persistem (*lift* 1,2).
- **Evidência:** `docs/fase5_analise.md` §7.4 e §7.5; `ml.antecedencia_deteccao` e `ml.persistencia_alertas`; dashboard 2.

**16. E os 192 alertas de anomalia por atributo, acertam? (bloco 10)**
- **Em 20 s:** Avaliámo-los pela persistência: 72% das quedas e 47% das subidas mantêm-se 4 semanas, contra 18% e 12,5% sem alerta (lift 4,0 e 3,7). As subidas das cores quase não persistem. Persistir não prova efeito no negócio.
- **Resposta:**
  - **Foram avaliados pela persistência (D-03).** São 192 alertas em 3 775 semanas atributo × semana (5,1%): 77 subidas e 115 quedas. 72,0% das quedas e 46,7% das subidas mantêm-se nas 4 semanas seguintes, contra 18,0% e 12,5% nas semanas sem alerta (*lift* de 4,0 e 3,7). A exceção são as subidas das cores (*lift* 1,2).
  - **Limites:** persistir não prova efeito no negócio, e os alertas não foram confrontados com acontecimentos conhecidos, como os saldos ou a Black Friday.
- **Evidência:** `ml.persistencia_alertas`; `src/analise/avaliacao_alertas.py`; `docs/fase5_analise.md` §7.5; ADR-0010; dashboard 2.

**17. Porque é que o Google Trends não ajuda? (bloco 7)**
- **Em 20 s:** Testámo-lo com comparação emparelhada e IC, pela regra registada antes de correr (P-04), e não houve ganho consistente. É um resultado, e por isso o Google Trends fica descritivo; nunca dizemos que antecipa a procura.
- **Resposta:** foi testado com comparação emparelhada e intervalos de confiança, na deteção e na previsão, e pela regra registada antes de correr (P-04) não houve ganho consistente. É um resultado: com estes dados, o interesse de pesquisa por atributo não melhorou a previsão da procura dos clientes fidelizados. Por isso fica só descritivo, e nunca se diz que «antecipa» a procura. O único ganho, na WAPE do M1 contra o M0 em 2019, aparece sem vendas observadas; com 14 dias de talões, nada. Uma leitura possível, não testada: o Google Trends ajuda a «prever o presente» de indicadores agregados (Choi e Varian, 2012), e aos 14 dias o presente do produto já está nos talões.
- **Evidência:** cap. 2, Tabela 2.5; cap. 7, secção do Google Trends; dashboards 4 e 5; ADR-0004; ADR-0021.

**18. Que modelo de previsão escolhem e porquê? (bloco 13)**
- **Em 20 s:** A 1 semana, o momentum dos talões, que bateu o sazonal ingénuo nas origens de 2019; a 4 e 8 semanas, o sazonal ingénuo. O ganho de 2019 não se repete no 2.º semestre de 2018 (P-09) nem em dez/2019–fev/2020.
- **Resposta:** a 1 semana, o momentum dos talões, que melhora o MAE face ao sazonal ingénuo em 12% na categoria, 6% na cor e 5% no tecido (intervalo a tocar o zero). A 4 e 8 semanas, só a categoria mantém um ganho pequeno, com o intervalo acima de zero; na cor não há ganho, e no tecido, a 8 semanas, o momentum é pior (−0,019 [−0,034; −0,003]). Nesses níveis fica o sazonal ingénuo. Tudo isto vale nas origens de 2019, que orientaram o desenho: de dezembro de 2019 a fevereiro de 2020, o momentum perde a 1 e 4 semanas, e no 2.º semestre de 2018 o ganho a 1 semana não se repete (P-09, H3 refutada; pergunta 61).
- **Evidência:** cap. 7, Tabelas 7.10 e 7.11; `docs/fase6_previsao.md` (5.2 e 6.1); dashboard 4; emenda de 2026-12-15 ao ADR-0011.
- **Feito:** a decisão de negócio está no cap. 1, Tabela 1.4 (cenário S3).

**19. Porque não sMAPE e RMSE? E o que acrescentam? (bloco 13)**
- **Em 20 s:** Já estão calculados, ao lado do MAE, do MASE, da WAPE e do viés. O sMAPE confirma o MAE em todos os casos; o RMSE também, exceto no tecido a 1 semana, onde o momentum acerta mais vezes mas falha por mais.
- **Resposta:**
  - **Já estão calculados** desde a D-09, nos dois níveis, ao lado do MAE (escala log), do MASE, da WAPE e do viés.
  - **Cada métrica responde a uma pergunta:** o sMAPE mede o erro relativo, limitado entre 0 e 2; o RMSE pesa os erros grandes, os que causam roturas.
  - **O sMAPE confirma o MAE** em todos os casos.
  - **O RMSE tem uma exceção, no tecido a 1 semana:** o momentum melhora o MAE (+5,2 %) e piora o RMSE (−1,6 %). Acerta mais vezes, mas falha por mais em algumas semanas.
- **Evidência:** `src/analise/deteccao_precoce.py` (`smape`, `rmse`); `database/dw/14_metricas_smape_rmse.sql`; `docs/fase6_previsao.md` §5.4; ADR-0011.

**20. A avaliação de 2019 é independente? (bloco 11)**
- **Em 20 s:** Não, e dizemo-lo: o desenho foi afinado com 2019. Os 4 cortes de 2018 da deteção nunca serviram para desenhar, mas são do mesmo dataset: validação parcial. Na previsão por atributo, o 2.º semestre de 2018 não confirmou o ganho.
- **Resposta:** não, e o relatório di-lo: o desenho foi afinado com 2019. Para a deteção por produto há 4 cortes de 2018 nunca usados no desenho (P-06): o M2 volta a bater o M0, mas a regra sem modelo fica à frente no top-10% (perguntas 43 e 46). São anteriores a 2019, por isso a validação é só parcial. Para a previsão por atributo, só as origens de dezembro de 2019 a fevereiro de 2020 são posteriores, e a amostra é pequena. Desde 15/12/2026 há também o 2.º semestre de 2018 (P-09), anterior e já usado no treino: aí o ganho do momentum a 1 semana não se repete (pergunta 61).
- **Evidência:** cap. 2, Tabela 2.5 («não são validação independente»); `docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md`.

**21. Como se comparam com os resultados do artigo do Visuelle 2.0?**
- **Em 20 s:** Não se comparam, e decidimos não forçar a comparação (D-13): o artigo prevê o relatório de vendas por produto com o protocolo SO-fore; nós medimos a procura com os talões, por atributo e por produto aos 14 dias.
- **Resposta:** não se comparam: a tarefa, a fonte e o grão são diferentes. O artigo usa o protocolo SO-fore sobre o relatório de vendas por produto; aqui mede-se a procura por atributo com talões. A D-13 decidiu não replicar o protocolo e explicar no cap. 9 porque não é comparável.
- **Evidência:** decisão D-13; Skenderi et al. (2022).
- **Feito:** cap. 9, secção 9.7 (Resultados publicados do Visuelle 2.0).

## Ferramentas, requisitos e processo

**22. Que alternativas consideraram para cada ferramenta e porque as rejeitaram?**
- **Em 20 s:** Cada decisão estrutural tem um ADR com opções, trade-off e «não fazer». Os ADR-0001 a 0018 e o 0023 são retroativos, com as alternativas reconstruídas depois, e dizemo-lo; os restantes, como o do MongoDB, foram decididos antes de implementar.
- **Resposta:** cada decisão estrutural tem um ADR com opções, prós e contras e o trade-off, e os 25 (ADR-0001 a ADR-0025) estão aceites. Os ADR-0001 a ADR-0018 e o ADR-0023 (indicadores) são retroativos: as alternativas foram reconstruídas depois, salvo nas partes decididas pelas D-01 a D-14 (Tabela 3.3), e o relatório di-lo. Os outros foram decididos antes de implementar: o ADR-0019 (MongoDB) e o ADR-0020 (perfis); o ADR-0021 (escala do Google Trends) e o ADR-0022 (Typst), da auditoria final; e o ADR-0024 (cópias) e o ADR-0025 (agendamento e monitorização), do programa de excelência.
  - **O que ficou de fora:** o Spark, o Kafka, um orquestrador e um lake de objetos (ADR-0018; perguntas 60 e 77). O MQTT da PL02 só entrou na tabela de alternativas na revisão de 12/2026 (pergunta 76).
- **Evidência:** `docs/decisoes/README.md`; cap. 3, Tabela 3.3 (mapa das ADR, com a coluna «Alternativas»: na altura ou depois); cap. 8.
- **Feito:** os ADR são citados nos cap. 5 a 8 (Tabelas 5.13 e 8.3).

**23. O que vê o responsável de reposição de uma loja? (bloco 14)**
- **Em 20 s:** Vê o dashboard 7, com a sua loja: talões e reposições por semana, produtos em alerta e a variação face às 4 semanas anteriores, sobre uma vista agregada sem clientes. Entra com uma conta própria que só vê os dashboards 1, 2, 3 e 7.
- **Resposta:**
  - **O que vê:** o dashboard 7 (RSD7), com a loja escolhida. Mostra as vendas dos talões e as reposições por semana, as lojas com mais produtos em alerta e a variação das vendas face às 4 semanas anteriores.
  - **De onde vêm os dados:** de uma vista agregada loja × semana, sem identificadores de clientes.
  - **Com que conta:** tem uma conta própria (`planeamento@zaza.local`) que só vê os dashboards 1, 2, 3 e 7, como manda a matriz perfil × requisito. Os outros dashboards são recusados.
  - **Limite:** as lojas só têm código, por isso não há análise por região nem por tipo de loja.
- **Evidência:** `database/dw/15_vista_loja_semana.sql`; ADR-0020; `tests/test_fase7_metabase.py` (`test_cada_perfil_ve_so_os_seus_dashboards`, `test_vista_loja_semana_reconcilia_com_os_factos`); cap. 4, Tabelas 4.12 e 4.13.

**24. Como fizeram o levantamento de requisitos? (bloco 9)**
- **Em 20 s:** Há um plano em seis etapas, segundo Kimball e Ross, mas sem acesso à empresa foi executado por análise documental e dos dados. As entrevistas e a aceitação pelo utilizador ficaram por fazer, e os critérios de aceitação foram escritos depois, a partir dos testes.
- **Resposta:** o plano tem seis etapas para o sistema (Tabela 4.1) e um plano por processo (Tabela 4.2), segundo Kimball e Ross (2013). Sem acesso à empresa, foi executado por análise documental e dos dados (secção 4.2); as entrevistas e a validação por utilizadores ficaram por fazer, e o capítulo di-lo. Os critérios de aceitação foram escritos depois, a 15/12/2026, a partir dos testes existentes: um por RSD, com o teste que o verifica (Tabela 4.16), e um de frescura no RO1 e no RO9 (Tabela 4.7). Quem aprova o quê ficou como proposta (Tabela 4.11): o planeamento aprova a ação sobre os alertas de produto; a direção, uma mudança de modelo ou de limiar, porque o limiar fixa quantos alertas há para rever por semana.
- **Evidência:** `docs/relatorio/capitulos/cap4.typ`, secções 4.1, 4.2 e 4.7; Tabelas 4.3, 4.7, 4.11 e 4.16.

**25. Quem fez o quê, e que papel teve a IA?**
- **Em 20 s:** O trabalho é do grupo. O projeto recorreu de forma substancial a IA generativa: o Claude escreveu o código, os testes e o relatório e correu as análises e as auditorias. O grupo definiu o âmbito, aprovou cada decisão e validou o sistema.
- **Resposta:**
  - **O trabalho é do grupo,** e cada membro está preparado para defender qualquer componente.
  - **A IA (cap. 3, 3.2):** o projeto recorreu de forma substancial a ferramentas de IA generativa. Claude (Anthropic): proposta de arquitetura e de plano, escrita do código do ETL, dos modelos e dos dashboards, escrita dos testes, execução das análises, das auditorias e da reexecução final, e redação da documentação e do relatório. ChatGPT (OpenAI): revisão crítica de propostas e resultados e apoio à tomada de decisões.
  - **O papel do grupo:** definir e acompanhar o âmbito, analisar as propostas, decidir (cada fase e cada decisão só avançou com aprovação explícita) e validar o sistema no seu próprio computador. A implementação não foi, portanto, inteiramente manual; a responsabilidade pelas decisões e pelo conteúdo entregue é do grupo.
- **Evidência:** cap. 3 (3.2, «Utilização de inteligência artificial»: o grupo correu no seu computador as cargas, os testes e as verificações); `docs/diario.md`; `docs/decisoes/` (ADR com data e decisores); `git log` (a implementação inicial entrou num único commit, 2641f0f; depois, commits pequenos e datados); perguntas 92 a 96.
- **Falta:** dominar todos os blocos de `notas.md` (N-01) e gravar o treino das 6 funções centrais (pergunta 96; bloco 27).

## Reviews e MongoDB (ADR-0019)

**26. Porque não guardaram o JSON no PostgreSQL, com JSONB?**
- **Em 20 s:** Funcionaria, e era mais simples; a própria comparação o disse. Escolhemos o MongoDB porque o entregável 5 pede os tipos de sistemas adequados a cada fonte, e essa diversidade pesou mais do que o custo de mais um serviço, que ficou limitado.
- **Resposta:** funcionaria para este volume e era mais simples. O que decidiu foi o entregável 5, que pede os tipos de sistemas de dados adequados a cada fonte: a diversidade de sistemas pesou mais do que o custo de mais um serviço. Uma base documental é o tipo natural para registos de esquema variável, mas o JSONB também os acomodaria. O custo de mais um serviço ficou limitado: cache de 0,5 GB, porta local, versão fixa, carga idempotente.
- **Evidência:** ADR-0019, «Opções consideradas» e «Decisão e trade-off»; cap. 5 (5.3, tabela das três opções critério a critério).

**27. Os dados da Amazon não são da ZAZA. Que valor têm?**
- **Em 20 s:** A ligação é só por atributo, um pressuposto documentado: as reviews são opinião online sobre a cor ou o tecido, nunca a procura da ZAZA. Medimos o valor preditivo e foi negativo, 0 de 9 combinações, por isso ficam descritivas.
- **Resposta:** a ligação é só por atributo (categoria, cor, tecido) e é um pressuposto documentado. As reviews são um sinal relativo da opinião online sobre o atributo, nunca a procura da ZAZA. Medimos o valor preditivo com o mesmo teste emparelhado da Fase 6 e o resultado foi negativo. Sozinho, o sinal fica pior do que o sazonal ingénuo nas 9 combinações de tipo e horizonte. Junto ao momentum, piora-o nas 9, comparado na mesma amostra. A execução final, com os falsos negativos do filtro corrigidos (P-07, pergunta 44), deu o mesmo: 0 de 9. Por isso, as reviews ficam como informação descritiva, sem entrar nos modelos de produção.
- **Evidência:** `docs/fase9_reviews.md` §10; `ml.comparacao_reviews`; ADR-0019, «Pressupostos documentados».

**28. Porque não carregaram as 2,5 M reviews?**
- **Em 20 s:** Porque só a janela do Visuelle, de novembro de 2016 a fevereiro de 2020, é comparável com as vendas. Filtrar antes de carregar deixa 1,29 M e evita guardar dados sem uso; os ficheiros completos ficam na aterragem, com manifesto.
- **Resposta:** só a janela do Visuelle (novembro de 2016 a fevereiro de 2020) é comparável com as vendas. Filtrar antes de carregar reduz o volume para 1,29 M e evita guardar dados sem uso; os ficheiros completos ficam na aterragem, com manifesto.
- **Evidência:** `docs/ideias.md`, estudo de viabilidade.

**29. Como é que a carga é idempotente, sem transações entre o MongoDB e o PostgreSQL?**
- **Em 20 s:** Cada documento tem um `_id` determinístico e é escrito com `$setOnInsert`, por isso repetir não duplica. O ETL só aceita uma carga com os SHA-256 do manifesto, e o DW carrega numa transação, com upserts. Medido: 0 documentos e 0 linhas alterados.
- **Resposta:** cada documento tem um `_id` determinístico e é escrito com `$setOnInsert`. Repetir a carga não duplica nem altera nada. O ETL só aceita uma carga do MongoDB cujos SHA-256 coincidam com o manifesto. No DW, cada execução corre numa só transação, com *upserts* que só alteram linhas diferentes; se falhar, nada fica a meio. Medido nos dados reais: a 2.ª carga no MongoDB inseriu e alterou 0 documentos, e repetir o ETL alterou 0 linhas.
- **Evidência:** `docs/fase9_reviews.md` §4 e §8; `tests/test_fase9_reviews.py` (idempotência, equivalência incremental vs. carga única, falha simulada).

**30. O MongoDB está lá só para dizer que há NoSQL?**
- **Em 20 s:** Faz trabalho real: guarda os documentos como chegam, indexa por produto e data e serve a extração por agregação. A esta escala, o PostgreSQL chegaria; decidiu o entregável 5. A forma dos documentos torna-o adequado: `details` tem 544 chaves diferentes.
- **Resposta:** faz trabalho real: guarda os documentos tal como chegam, indexa por produto e data e serve a extração por agregação. A esta escala, o PostgreSQL também chegaria. O que decidiu foi a diversidade de sistemas pedida pelo entregável 5; a forma dos documentos torna a escolha adequada (o nível de topo é fixo, mas `details` tem 544 chaves, 530 delas em menos de 1% dos produtos do ficheiro). A escala horizontal fica descrita, não demonstrada: um só nó, sem réplicas.
- **Evidência:** ADR-0019, «Decisão e trade-off» e emenda de 2026-12-15; `docs/auditoria/2026-12-14-excelencia/e08_perfil_meta_amazon_2026-12-15.txt`.

**31. Como tratam campos que mudam de produto para produto?**
- **Em 20 s:** O MongoDB não exige esquema; o ETL projeta só os campos de que precisa e trata a ausência como nulo. Como as chaves estruturadas são raras (Material em 0,7% do vestuário), a correspondência faz-se pelo texto do título, de `features` e de `details`.
- **Resposta:** o MongoDB não exige esquema; o ETL projeta só os campos de que precisa e trata a ausência como nulo. A correspondência de atributos faz-se pelo texto, porque as chaves estruturadas são raras: Material aparece em 0,7% dos produtos de vestuário com reviews na janela (estudo de viabilidade de 08/11/2026) e em 2,7% de todos os produtos do ficheiro (perfil de 15/12/2026). A lista `categories` vem sempre vazia, por isso só o título, `features` e `details` contribuem.
- **Evidência:** `docs/ideias.md`, estudo de viabilidade; `docs/auditoria/2026-12-14-excelencia/e08_perfil_meta_amazon_2026-12-15.txt`.

**32. Como evitam a fuga de informação com as reviews?**
- **Em 20 s:** Com a mesma regra das outras fontes semanais: só entram semanas terminadas antes da data de referência, e a extração filtra por `timestamp`.
- **Resposta:** só entram semanas terminadas antes da data de referência, a mesma regra das outras fontes semanais; a extração filtra por `timestamp`.
- **Evidência:** ADR-0019, «Desenho» (anti-fuga).

**33. Porque é que o Metabase não lê o MongoDB?**
- **Em 20 s:** Por desenho, o Metabase só lê o DW, com um papel só de leitura. As reviews chegam como facto agregado, depois das regras de qualidade e anti-fuga; ler o MongoDB daria acesso a documentos brutos e misturaria camadas.
- **Resposta:** por desenho, o Metabase só lê o DW, com um papel só de leitura sobre `dw`. As reviews chegam ao DW como facto agregado, depois das regras de qualidade e anti-fuga. Ligar o Metabase ao MongoDB daria acesso a documentos brutos e misturaria camadas.
- **Evidência:** ADR-0019, «Consequências»; cap. 4, RC6.

**34. Se integraram as reviews, porque é que não aparecem nos dashboards? (bloco 8)**
- **Em 20 s:** Porque a experiência mostrou que não melhoram a previsão: 0 de 9 combinações. Um cartão no dashboard de decisão sugeriria um uso que não têm. Ficam no DW como informação descritiva, e a demonstração mostra-as no MongoDB e no facto.
- **Resposta:** porque a experiência mostrou que não melhoram a previsão. Sozinhas, ficam pior do que o sazonal ingénuo nas 9 combinações; juntas ao momentum, pioram-no nas 9, comparadas na mesma amostra (também na execução final de 2026-12-10, com a P-07). Um cartão no dashboard de decisão sugeria um uso que não têm, e são opinião na Amazon, não procura da ZAZA. Ficam no DW como informação descritiva (`dw.vw_opiniao_atributo`), e a demo mostra-as no MongoDB e no facto. Só entram num dashboard se uma nova experiência mostrar valor, com uma decisão nova.
- **Evidência:** `docs/fase9_reviews.md` §10 e §13; ADR-0019, «Resultados medidos»; `docs/diario.md` (09/11, fecho).

**35. Como sabem que a correspondência pelo texto está certa? (bloco 8)**
- **Em 20 s:** Medimos a precisão numa amostra sorteada de 100 correspondências: 96% [90,2%; 98,4%]. A correspondência faz-se por regras de texto. A amostra mede só os falsos positivos e foi marcada pelo grupo (23) e por um modelo de linguagem (77), o que está declarado.
- **Resposta:** medimos a precisão numa amostra sorteada de 100 correspondências: 96 % [IC 95 %: 90,2 %; 98,4 %]. O grupo marcou 23 itens e um modelo de linguagem marcou os outros 77, com uma justificação por item; isso está declarado. A correspondência em si é feita por regras de texto, não pelo modelo, que só julgou o resultado. Os 4 erros vêm de termos compostos com outro sentido («T-Shirt Dress» não é um «shirt dress») e de meias de liga que passaram o filtro de vestuário. A amostra não mede as correspondências que faltam nem as variantes: um anúncio pode juntar várias cores.
- **Evidência:** `docs/fase9_reviews.md` §9.2 e §13; `python -m src.utils.verificar_fase9 --precisao`.

## Classificação das fontes e requisitos

**36. Os CSV têm valores impossíveis e linhas inválidas: não são semiestruturados? (bloco 6)**
- **Em 20 s:** Não. Classificamos pelo modelo de dados, não pela qualidade: os CSV têm o mesmo esquema em todas as linhas e carregam diretamente em tabelas. Os valores impossíveis são um problema de veracidade, tratado pelas regras de qualidade.
- **Resposta:** não. Classificamos pelo modelo de dados, não pela qualidade: os CSV têm o mesmo esquema em todas as linhas e carregam diretamente em tabelas relacionais. Os valores impossíveis (por exemplo, 3 386 unidades negativas) são um problema de veracidade, tratado pelas regras Q01 a Q10. Ressalva: o CSV não impõe tipos, por isso o ETL valida-os.
- **Evidência:** `docs/ideias.md` (P-02); `ctl.regra_qualidade`.

**37. O plano de levantamento foi escrito depois de o sistema estar construído. Não é um plano feito a posteriori? (bloco 9)**
- **Em 20 s:** Sim, e o capítulo não o esconde: o plano descreve como seria numa empresa real, e o método seguido está à parte. Os requisitos e os critérios de aceitação são uma formalização posterior, com data.
- **Resposta:** sim, foi acrescentado a 09/11/2026, depois de a auditoria identificar a falta, e o capítulo não o esconde: o plano (4.1) descreve como seria feito numa empresa real, e o método efetivamente seguido está descrito à parte (4.2). Os RO, RC e RM são apresentados como formalização posterior, não como requisitos levantados antes da implementação. O mesmo vale para os critérios de aceitação: foram escritos a 15/12/2026, a partir dos testes existentes, e a Tabela 4.3 data essa formalização. Os RSD não foram reescritos como decisões, porque a ponte para as decisões (quem decide, sinal, ação e antecedência) já está nos cenários da Tabela 1.4.
- **Evidência:** `docs/relatorio/capitulos/cap4.typ` (secções 4.1 e 4.2).

**38. Que requisitos Must não estão cumpridos?**
- **Em 20 s:** Nenhum Must está por implementar; um está parcial, o RC8: a eliminação de um titular está feita e testada em bases temporárias, mas faltam a base jurídica e os prazos de conservação. No total: 31 implementados e 4 parciais.
- **Resposta:** um está parcial: RC8 (proteção de dados). Desde 15/12/2026, o procedimento técnico de eliminação de um titular está implementado e testado em bases temporárias (`eliminar_titular`, com lista de supressão; pergunta 66), mas faltam a base jurídica, os prazos de conservação e a retenção (a janela de 13 semanas da P-03 continua proposta). O RM1 (recriar o sistema por scripts) passou a implementado: a auditoria recriou o sistema completo, incluindo o Metabase, num clone limpo em Windows, numa stack Docker Compose isolada. No total, a 15/12/2026: 31 implementados e 4 parciais (RC8, RO7, RM7 e RM8), nenhum por implementar.
  - **O comando consegue apagar no DW principal?** Só com `--executar` e `--permitir-base-principal`; sem esta opção recusa, e foi testado só em bases temporárias.
- **Evidência:** cap. 4, Tabela 4.15; cap. 2, Tabela 2.4; secção 3 do relatório da auditoria; P-03 e as suas emendas em `docs/ideias.md`; emenda de 2026-12-15 ao ADR-0014.

**39. Se eu instalar o sistema hoje noutra máquina, obtenho o mesmo ambiente? E corre ao lado dos contentores das aulas? (bloco 15)**
- **Em 20 s:** Sim: o `requirements.lock` fixa as versões, as imagens têm versão exata e um teste falha se mudarem. As portas não colidem com as dos laboratórios, e uma 2.ª instância arranca com `docker compose -p`.
- **Resposta:**
  - **Ambiente:** sim, pelo `requirements.lock`, que tem as versões exatas do ambiente testado. Validámo-lo num venv novo: ficou igual ao lock e os testes passaram.
  - **Ao lado das aulas:** sim. As portas por omissão (15434, 15433, 13000 e 17017) não colidem com as dos laboratórios e ficam fora da gama que o Windows reserva. Os contentores não têm nome fixo, por isso uma 2.ª instância arranca com `docker compose -p`.
  - **Imagens:** as dos quatro serviços têm versão exata no `docker-compose.yml` (PostgreSQL `16.15`, desde 15/12/2026; Metabase `v0.58.38`; MongoDB `8.0.34`), e um teste falha se alguém as mudar. A tag do PostgreSQL não fixa os pacotes do Debian; o digest validado fica em comentário.
- **Evidência:** ADR-0015 (emenda de 2026-12-15); `requirements.lock`; `docker/docker-compose.yml`; `tests/test_fase0_docker.py`; `netsh int ipv4 show excludedportrange protocol=tcp`.

**40. Porque não usaram as imagens dos produtos, que estão no próprio Visuelle? (bloco 8)**
- **Em 20 s:** Porque já tínhamos fontes das três naturezas, e as imagens exigiam extrair variáveis com uma rede pré-treinada, só com CPU. A experiência das reviews mostrou que uma fonte nova pode não ajudar; demos esse tempo ao relatório e à defesa.
- **Resposta:**
  - O enunciado pede vendas e pelo menos uma fonte de natureza distinta, e já temos fontes de três naturezas: os CSV e o Google Trends (estruturados), as reviews em JSON (semiestruturadas) e o texto livre dos produtos (não estruturado).
  - As imagens exigiam extrair variáveis com uma rede pré-treinada, só com CPU, e testar o seu valor. A experiência das reviews mostrou que uma fonte nova pode não melhorar a previsão, por isso preferimos dar esse tempo ao relatório e à defesa.
  - O caminho de cada imagem fica guardado na base de origem (`origem.produto.caminho_imagem`), para uma extensão futura; o DW não o carrega (D9).
- **Evidência:** ADR-0003; D-01b em `docs/ideias.md`; `docs/fase9_reviews.md` §10.

## Correções da auditoria final (2026-12-10)

**41. O Google Trends dos produtos não usava informação do futuro? (ADR-0021)**
- **Em 20 s:** Usava, na escala, e corrigimos. A escala de cada termo vinha fixada sobre a janela toda, cujo máximo podia estar no futuro; agora cada semana é reescalada ao máximo até essa semana. Os testes não a apanharam; foi a auditoria final que a encontrou.
- **Resposta:**
  - **Usava, na escala, e foi corrigido.** Cada termo vinha normalizado a 100 no máximo da janela toda, por isso um valor de 2017 dependia de um pico que podia estar em 2019. Os testes de perturbação não o apanharam: alteram o futuro sem renormalizar o passado.
  - **Correção:** as variáveis do produto são reescaladas, em cada semana *s*, por 100 / máximo do termo até *s*, como numa descarga feita nesse dia.
  - **Efeito medido:** só o M1 e o M3 usam o Google Trends; o M0, o M2, o ingénuo e as 126 comparações por atributo ficaram iguais bit a bit. No M3, o top-10% desceu de 0,504 para 0,459: a escala com o futuro favorecia-o.
  - **A leitura da P-04 não muda:** sem ganho consistente do Google Trends.
- **Evidência:** ADR-0021; `src/analise/variaveis.py` (`fator_escala_gt`); `tests/unitarios/test_escala_gt.py`.

**42. A codificação dos atributos e o limiar do alerta não aprendiam com o próprio alvo? (H-02)**
- **Em 20 s:** Aprendiam, e corrigimos (H-02): a codificação e o limiar P90 passaram a sair de previsões fora da dobra, em 5 dobras com semente fixa. Os números desceram, por exemplo o top-10% do M2 de 0,530 para 0,506, e a conclusão principal manteve-se.
- **Resposta:**
  - **Aprendiam, e foi corrigido.** Cada produto do treino recebia a média de log1p(alvo) da sua categoria, cor e tecido calculada com o seu próprio alvo, e o limiar P90 saía de previsões dentro da amostra, que são otimistas.
  - **Correção:** 5 dobras, com semente fixa: a codificação de cada produto vem das outras dobras, e o limiar sai de modelos treinados sem a dobra do produto.
  - **Alternativas rejeitadas:** suavizar para a média global (não elimina o viés); validar num período separado (tira ao treino os produtos mais recentes).
  - **Efeito (2026-12-10):** no M2, WAPE 0,412 → 0,426 e top-10% 0,530 → 0,506; alertas avaliáveis 333 → 387, precisão 37,5% → 33,1% e antecedência 17 → 14 dias. A P-05 mantém-se: −0,064 [IC 95%: −0,097; −0,041]. Porque desceram: pergunta 47.
- **Evidência:** emenda de 2026-12-10 ao ADR-0010; `src/analise/deteccao_precoce.py` (`_codificar`, `previsoes_fora_da_dobra`); `tests/unitarios/test_deteccao_fora_da_dobra.py`; `ml.avaliacao_deteccao` e `ml.antecedencia_deteccao`.

**43. Afinaram tudo com 2019. Como sabem que os resultados da deteção não são sorte desses cortes? (P-06)**
- **Em 20 s:** Com 4 cortes de 2018 nunca usados no desenho, IC por bootstrap por conglomerado e uma referência log-linear, tudo registado antes de correr. A H1 confirmou-se (o M2 bate o M0) e a H2 foi refutada; publicámos as duas.
- **Resposta:**
  - **Com um período nunca usado no desenho:** 4 cortes de 2018, numa experiência isolada.
  - **Com IC de 95%** das diferenças, por *bootstrap* emparelhado por semana de lançamento, com 2 000 réplicas e semente 0.
  - **Contra uma referência simples com a mesma informação:** a log-linear R_LOGLINEAR_D14, sobre os talões D1–14.
  - **Com pré-registo:** hipóteses e regras de leitura escritas antes de ver os resultados (P-04 a P-06); publicam-se todas.
  - **Resultados:** H1 confirmada (em 2018, o M2 bate o M0 na WAPE, no Spearman e no top-10%, com o IC a excluir 0); H2 refutada (a regra sem modelo fica à frente no top-10%; pergunta 46); o M2 bate a log-linear na WAPE em 3 de 4 cortes, nos dois anos (em 2019, com o IC a incluir 0).
- **Evidência:** `src/analise/experiencia_robustez.py`; `ml.robustez_deteccao` e `ml.robustez_leitura`; `tests/unitarios/test_experiencia_robustez.py`; emenda de 2026-12-10 ao ADR-0010.

**44. O filtro das reviews não deixava vestuário de fora? (P-07)**
- **Em 20 s:** Deixava algum: títulos como «Dress with Belt» eram excluídos por uma palavra de acessório. Corrigimos e reprocessámos: mais 1,6% de reviews com correspondência e a mesma conclusão, ganho em 0 de 9 combinações.
- **Resposta:**
  - **Deixava algum.** «Dress with Belt» ou «Scarf Neck Blouse» eram excluídos por uma palavra de acessório, e «long-sleeve», com hífen, não correspondia a «long sleeve».
  - **Correção:** exceções às exclusões e o hífen entre palavras tratado como espaço (sem partir «t-shirt»), com testes unitários; as reviews foram reprocessadas, e a experiência da Fase 9 correu de novo.
  - **Regra fixada antes:** as reviews só passavam a melhorar a previsão se, juntas ao momentum, melhorassem o MAE em pelo menos 5 das 9 combinações.
  - **Resultados:** 605 837 reviews com correspondência (+9 379, +1,6%) e 6 433 linhas no facto; melhoram o MAE em 0 de 9, por isso a conclusão mantém-se.
  - **A `raw` bastava:** relida com a regra nova, a primeira extração dá as mesmas 6 433 linhas (pergunta 68).
- **Evidência:** P-07 em `docs/ideias.md`; `src/etl/transforms/transform_reviews.py` (`EXCECOES`, `HIFEN_ENTRE_PALAVRAS`); `tests/unitarios/test_reviews_falsos_negativos.py`.

**45. Se uma carga for interrompida a meio, o que fica registado? (ETL-05)**
- **Em 20 s:** Fica como «falha», com o erro em `ctl.erro`, também num Ctrl+C. Os dados não ficam a meio, porque cada fonte carrega numa só transação, e o sucesso só se regista depois do COMMIT.
- **Resposta:**
  - **A execução fica como «falha», com o erro em `ctl.erro`**, também quando a interrupção é um Ctrl+C ou um `SystemExit`. Antes, o `except Exception` não as apanhava e a execução ficava «em_curso». Os dados não ficam a meio, porque cada fonte carrega numa só transação.
  - **O sucesso só se regista depois do COMMIT.**
  - Se nem o registo da falha for possível (por exemplo, o DW caiu), o processo avisa no terminal, e o README explica como fechar a execução presa.
- **Evidência:** `src/utils/controlo.py` (`registar_falha`); `src/main_etl.py`; `tests/unitarios/test_etl_falhas_e_guardas.py`; README, «Execuções presas».

**46. A H2 foi refutada. Então o modelo não serve para encontrar os produtos de topo? (P-06)**
- **Em 20 s:** Serve, mas não para tudo. Em 2018, ordenar pelos talões dos 14 dias pôs mais produtos no top-10% do que o M2 (0,506 contra 0,456), sem significância. O M2 ganha nos dois anos na quantidade e na ordenação de todo o sortido.
- **Resposta:**
  - **O que deu:** nos 4 cortes de 2018, ordenar pelos talões dos primeiros 14 dias, sem modelo, pôs mais produtos no top-10% real do que o M2: 0,506 contra 0,456 (−0,051 [IC 95%: −0,117; +0,022]). Pela regra registada, uma diferença no sentido contrário ao esperado conta como «refutada», mesmo com o IC a incluir 0.
  - **Em 2019,** o M2 fica à frente (+0,059 [−0,022; +0,143]), também sem significância (pergunta 14).
  - **O que se mantém nos dois anos, com o IC a excluir 0:** o M2 bate o M0 nas três métricas e ordena o sortido todo melhor do que a regra.
  - **Leitura para a ZAZA:** o valor do M2 está na quantidade e na ordenação de todo o sortido; para escolher só o top-10%, a regra simples chega.
- **Evidência:** `ml.robustez_leitura` (H2, 2018) e `ml.robustez_deteccao`; P-06 em `docs/ideias.md`; emenda de 2026-12-10 ao ADR-0010.

**47. Depois da correção H-02, as métricas da deteção desceram. Os resultados de antes estavam errados? (H-02)**
- **Em 20 s:** Eram otimistas: a codificação e o limiar usavam o alvo do próprio produto. Corrigido, o M2 desceu (top-10% de 0,530 para 0,506; alertas certos de 37,5% para 33,1%). A conclusão principal mantém-se, com o IC a excluir 0.
- **Resposta:**
  - **Eram otimistas.** A codificação usava o alvo do próprio produto, e o P90 saía de previsões dentro da amostra. Corrigidos (pergunta 42), o top-10% do M2 desceu de 0,530 para 0,506, a precisão dos alertas de 37,5% para 33,1% e a antecedência de 17 para 14 dias.
  - **Como sabemos que é a H-02:** a execução só com a correção do Google Trends deu o M0 e o M2 iguais bit a bit aos de antes.
  - **A conclusão mantém-se:** o M2 tem WAPE menor do que o M0 nos 4 cortes de 2019, com o IC a excluir 0 (P-05).
  - **Porque aceitamos números piores:** é a escolha do ADR-0009, a validade acima do desempenho aparente. Os de antes ficam numa tabela «antes e depois».
- **Evidência:** emenda de 2026-12-10 ao ADR-0010; `ml.avaliacao_deteccao`, `ml.antecedencia_deteccao` e `ml.robustez_leitura` (P-05); `tests/unitarios/test_deteccao_fora_da_dobra.py`; P-05 em `docs/ideias.md`.

## Programa de excelência (2026-12-14 e 15)

**48. O sistema compensa? (E38)**
- **Em 20 s:** Em dinheiro, não sabemos: faltam preços e custos. Em grandezas contáveis: face ao M0, o M2 acerta mais 6 produtos com menos 214 alertas; face à regra sem modelo, não há vantagem estável no top-10%. Falta um piloto, com critério fixado antes.
- **Resposta:**
  - **Sem preços nem custos, não há resposta em dinheiro.** Comparam-se três opções (§2.5): A, sem sistema; B, DW e dashboards com a regra dos talões D1–14; C, B mais o M2 e os alertas.
  - **Face ao M0:** em 2019, o M2 acerta em mais 6 produtos com menos 214 alertas; com listas do mesmo tamanho (top-10%), +25 produtos em 2019 e +26 em 2018, com o IC a excluir o 0.
  - **Face à regra:** +10 em 2019 e cerca de −9 em 2018, com o IC a incluir o 0. Se a decisão for só escolher o top-10%, B faz quase o mesmo com menos manutenção.
  - **O que falta:** um piloto com semanas de lançamento alternadas e um critério de adoção fixado antes (pergunta 89).
- **Evidência:** `src/analise/viabilidade.py` (lê os CSV do Anexo G); `tests/unitarios/test_viabilidade.py`; relatório §2.5 e `tab-2-opcoes`.

**49. O indicador de anomalia reagiu a março de 2020. Isso prova que deteta situações extraordinárias?**
- **Em 20 s:** Não por si só. Em março de 2020, numa base temporária, sinalizou queda nas 8 cores, com z médio de −9,9: reage a uma rutura forte. Não mede a sensibilidade a mudanças menores, porque é um só evento.
- **Resposta:** não por si só. Em março de 2020, numa base temporária, sinalizou queda anómala nas 8 cores avaliadas, com *z* médio de −9,9. Mas é um só evento, e extremo: mostra que o indicador reage a uma rutura forte, não mede a sua sensibilidade a mudanças menores. A persistência dos 192 alertas (pergunta 16) é a outra evidência, e também não prova efeito no negócio.
- **Evidência:** cap. 7 (7.1); cap. 9 (9.1); cap. 10.

**50. Se recomeçassem o projeto, o que fariam de forma diferente?**
- **Em 20 s:** Escreveríamos cada ADR no momento da decisão, reservaríamos os cortes de avaliação com a regra de leitura antes de explorar, e pediríamos cedo uma reprodução a alguém de fora. Cinco destas seis mudanças acabaram feitas, mas tarde.
- **Resposta:** está na Tabela 9.5, como juízo do grupo:
  - escrever cada ADR, com as alternativas, no momento da decisão;
  - reservar os cortes de avaliação e registar a regra de leitura antes de explorar;
  - testar a fuga de informação comparando com a informação disponível na data da previsão;
  - corrigir antes das conclusões uma dívida que afeta os resultados, como a H-02;
  - repetir a reprodução depois de cada fase e pedir uma a alguém de fora do projeto;
  - gerar do código os números que mudam com o sistema;
  - em cinco destes seis pontos, a mudança acabou feita no projeto, mas tarde; a exceção é a verificação de fora do projeto;
  - não mudaríamos a regra C1 (relatório de vendas fora dos modelos).
- **Evidência:** cap. 9 (9.6, Tabela 9.5); cap. 3 (3.2); cap. 8 (Tabela 8.8).

**51. Porquê HistGradientBoosting, porque não Prophet, e porquê regressão e não classificação? (E02)**
- **Em 20 s:** O HistGradientBoosting aceita variáveis heterogéneas, corre em CPU e vinha da análise exploratória, sem afinação nos cortes de teste. O Prophet e o SARIMA não foram testados. A regressão, e não a classificação, dá a quantidade e ordena todo o sortido.
- **Resposta:**
  - **HistGradientBoosting na deteção:** aceita variáveis heterogéneas, corre em CPU e era o modelo da análise exploratória. Os hiperparâmetros vêm do teste 2a dessa análise, sem afinação nos cortes de teste. O LightGBM não seria outra família e não foi testado. Contra duas referências sem *boosting* (P-06), o M2 bate a log-linear na WAPE, mas não a regra no top-10% de 2018.
  - **Prophet, SARIMA e LightGBM global, não testados:** com cerca de 3 ciclos anuais, o SARIMA tem poucas temporadas; os outros trazem mais parâmetros e mais risco de sobreajuste. O Holt-Winters representa os sazonais clássicos.
  - **Regressão e não classificação:** dá a quantidade e ordena o sortido todo; um classificador «top-10% sim/não» só daria o sim/não.
  - **Honestidade:** fora dos ADR-0010 e ADR-0011, as alternativas foram reconstruídas em 12/2026.
- **Evidência:** relatório, cap. 7, tabela «Decisões de modelação»; ADR-0010 e ADR-0011 (emendas de 2026-12-15).

**52. O artigo do Visuelle 2.0 diz que o Google Trends funciona. Porque é que aqui não? (E13)**
- **Em 20 s:** O artigo cita trabalhos sem vendas observadas, onde o ganho é pequeno (1,5 pontos de WAPE, sem IC). No mesmo cenário, o nosso M1 também ganha na WAPE, mas não chega à regra P-04; com 14 dias de talões, não acrescenta nada.
- **Resposta:**
  - **O que o artigo cita:** Silva et al. (2019) preveem a série do Google Trends da Burberry, não vendas. No GTM-Transformer (Skenderi et al., 2024), sem vendas observadas, tirar o índice sobe a WAPE a 6 semanas de 55,2% para 56,7%: 1,5 pontos, numa só partição e sem IC.
  - **O mesmo cenário aqui:** sem vendas, o nosso M1 também ganha ao M0 na WAPE (−0,018 [−0,036; −0,002]), mas não no Spearman nem no top-10%, e a P-04 pede duas das três métricas. Com 14 dias de talões (M3 contra M2), nada.
  - **Só a direção se compara** (D-13).
  - **Leitura possível, não testada:** o Google Trends ajuda a «prever o presente» (Choi e Varian, 2012); aos 14 dias, o presente do produto já está nos talões.
- **Evidência:** relatório, cap. 7, «Confronto com a literatura sobre os mesmos dados»; cap. 9 (9.2 e 9.7); ADR-0021, pergunta sobre o GTM.

**53. Todos os modelos de deteção têm viés negativo e o ingénuo erra −44%. Isso não invalida a comparação? (E15)**
- **Em 20 s:** Não. O viés negativo é o esperado ao modelar log1p e voltar com expm1, que aproxima a mediana. O Spearman e o top-10% medem a ordenação, não o nível, e mostram a mesma vantagem do M2 sobre o M0.
- **Resposta:**
  - **O sinal é o esperado:** os modelos aprendem log1p(unidades), e o expm1 da previsão aproxima a mediana, que fica abaixo da média quando as vendas são assimétricas. Daí −1% no M0 e −4% a −6% no M1 a M3.
  - **A média esconde sinais contrários:** no M2, +18% em janeiro e −20% em julho, a acompanhar o nível de cada coorte.
  - **O ingénuo é fraco por outra razão:** dá o mesmo valor a todos os produtos da categoria (Spearman 0,191); mesmo com a média das unidades, a WAPE (0,538) é a pior. As referências exigentes são a regra sem modelo e a log-linear.
  - **A comparação mantém-se:** o Spearman e o top-10% não dependem do nível, e a vantagem do M2 sobre o M0 aparece neles (0,55 → 0,65; 0,39 → 0,51).
- **Evidência:** relatório, Tabela 7.5 e os pontos que a seguem; `docs/relatorio/figuras/cap7_vies_deteccao.sql`; cap. 9, «Escala da avaliação».

**54. Porque é que o facto das reviews é transacional e não um instantâneo periódico? (E06)**
- **Em 20 s:** Porque só tem linha nas semanas com reviews: a falta de linha é quota 0. Um instantâneo periódico teria linha em todas as semanas. Por isso, ao agregar, o denominador soma-se sobre todas as semanas do período.
- **Resposta:** só tem linha nas semanas em que o atributo teve reviews; a falta de linha é quota 0. Um instantâneo periódico teria uma linha por atributo e semana, mesmo sem reviews. Por isso, ao agregar semanas, o denominador soma-se sobre todas as semanas do período.
- **Evidência:** cap. 5, «Os factos»; Anexo A, A.4; emenda de 2026-12-14 ao ADR-0006.

**55. `fact_previsao` mistura dois grãos; isso não viola Kimball? (E06)**
- **Em 20 s:** É um desvio deliberado: um só processo, previsto contra observado, com um catálogo de modelos. O risco de misturar níveis é controlado por um `CHECK` e três testes; dois factos duplicariam a avaliação e os dashboards.
- **Resposta:** sim, é um desvio deliberado (ADR-0006). É um só processo, previsto contra observado, com um catálogo de modelos e uma vista de avaliação. O risco de misturar níveis é controlado pelo `CHECK` (`08_factos_analiticos.sql:75`) e por três testes: um sobre as consultas dos dashboards e um por nível. Dois factos duplicariam a avaliação e os dashboards.
- **Evidência:** `test_niveis_de_previsao_nunca_misturados`, `test_fact_previsao_nivel_produto`, `test_fact_previsao_nivel_atributo`; emenda de 2026-12-14 ao ADR-0006.

**56. Porque não Inmon? (E06)**
- **Em 20 s:** É uma análise reconstruída. Um armazém em 3FN com data marts dependentes repetiria a origem, que já está em 3FN, e as dimensões conformadas já integram os factos.
- **Resposta:** é uma análise reconstruída, não comparada na altura. Um armazém em 3FN com data marts dependentes repetiria a origem, que já está em 3FN, e as dimensões conformadas já integram os factos (Kimball & Ross, 2013, pp. 28–29).
- **Evidência:** cap. 5, tabela das decisões de modelação (linha do modelo dimensional sem armazém normalizado intermédio); nota de 2026-12-14 ao ADR-0002.

**57. Onde estão o bronze, o silver e o gold? Porque não um lakehouse? (E06)**
- **Em 20 s:** Os ficheiros, a `raw` e o MongoDB são o bronze; a `stg` é o silver, transitória; o `dw` é o gold. Um lakehouse resolve os problemas de um lago mais um DW, na nuvem, e nós não temos nenhum dos dois.
- **Resposta:** os ficheiros, a `raw` e o MongoDB são o bronze; a `stg` é o silver, mas transitória; o `dw` é o gold; `ml` e `ctl` ficam fora. O lakehouse resolve os problemas de um data lake mais um DW e serve a nuvem; o sistema não tem nenhum dos dois. Armbrust et al. (2021) são da Databricks: servem para definir os termos, não como avaliação independente.
- **Evidência:** nota de 2026-12-14 ao ADR-0002; cap. 5 (camadas).

**58. Posso somar a intensidade, ou fazer a média das quotas? (E06)**
- **Em 20 s:** Não. As unidades somam-se; a intensidade é um rácio e recalcula-se como soma das unidades a dividir pela soma dos pares; as taxas das reviews, como soma a dividir por soma. O Anexo A classifica cada medida.
- **Resposta:** não. A intensidade recalcula-se como Σ unidades ÷ Σ pares, e as taxas como soma ÷ soma.
- **Evidência:** Anexo A, Tabela A.1 (aditividade).

**59. Que tipo de SCD usaram? (E07)**
- **Em 20 s:** Tipo 1 em todas as dimensões, escolhido atributo a atributo: a categoria, a cor e o tecido só mudam por correção. O tipo 2 fica como desenho para produção, por exemplo para a região da loja. A comparação com o tipo 2 foi reconstruída.
- **Resposta:** tipo 1 em todas as dimensões, escolhido por atributo. Categoria, cor e tecido só mudam por correção. A `data_lancamento_ref` muda com a data de referência: cada carga sobrescreve-a, e as versões ficam em `raw.produto_marco`. Um tipo 2 guardaria a data conhecida em cada carga, que nenhum consumidor pede, porque os modelos a recalculam dos factos. O tipo 2 fica como desenho para produção (região e formato da loja, termo de pesquisa). A comparação com o tipo 2 é reconstruída.
- **Evidência:** ADR-0002, perguntas do júri e nota de 2026-12-14; cap. 5, tabela «Política de alteração por dimensão».

## Programa de excelência: código de produção e experiências (2026-12-15)

**60. Isso é notificação de falhas? Porque não Airflow? E se o Docker estiver parado? (RO7; bloco 17)**
- **Em 20 s:** É um aviso passivo, por isso o RO7 é parcial: a tarefa semanal fica no agendador do sistema, e uma falha vê-se no código de saída, num cartão do dashboard 6 e em `--verificar`. Notificar exigia um canal, como o correio, que não temos.
- **Resposta:**
  - **É um aviso passivo, e por isso o RO7 fica parcial.** `python -m src.agendamento` mostra e, com `--registar`, regista a tarefa semanal no Agendador do Windows ou no cron. Uma falha vê-se no código de saída do micro-lote, no cartão «Aviso: execuções a rever» do dashboard 6 e no código 3 de `--verificar`. Notificar pede um canal, como o correio, que o projeto não tem.
  - **Porque não um orquestrador:** para um lote por semana, seria mais um serviço e outra base de metadados a disputar memória com o Metabase (ADR-0018). Com várias cadeias dependentes ou novas tentativas automáticas, já compensava.
  - **Docker parado:** nada chega à base; o aviso vem do código de saída ou do 1 de `--verificar`.
  - **Limite:** o registo real da tarefa nunca foi exercitado.
- **Evidência:** ADR-0025 e a sua emenda; `src/agendamento.py`; `tests/unitarios/test_agendamento.py`; `python -m src.agendamento --verificar --base visuelle_dw` (saída 0 a 15/12/2026).

**61. Afinal o momentum dos talões melhora a previsão ou não? (P-09; bloco 13)**
- **Em 20 s:** Melhorou nas origens de 2019, que orientaram o desenho, e não se repete fora delas: no 2.º semestre de 2018, pela regra registada antes, a hipótese foi refutada. Publicámo-lo com o mesmo destaque e mudámos a mensagem.
- **Resposta:**
  - **Melhorou nas origens de 2019, que orientaram o desenho, e não se repete fora delas.** Com o protocolo da Fase 6, nas 27 origens do 2.º semestre de 2018, o ganho de MAE do momentum a 1 semana face ao sazonal ingénuo é +0,034 [−0,039; 0,083] na categoria, −0,059 [−0,186; 0,030] na cor e −0,014 [−0,089; 0,048] no tecido. Pela regra registada antes de correr, a H3 é **refutada**.
  - **Não é uma validação:** o período foi treino e padronização das previsões de 2019.
  - **O que muda na mensagem:** «ganho nas origens de 2019; não se repete no 2.º semestre de 2018 nem em dez/2019–fev/2020». Os resultados principais (P-04 a P-07) não mudam.
  - **Mesmo destaque:** a regra decidia o texto antes de se conhecer o resultado.
- **Evidência:** P-09 em `docs/ideias.md`; `docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md`; `G_previsao_atributo_2018s2.csv`; emenda de 2026-12-15 ao ADR-0011.

**62. O vosso modelo é melhor do que a decisão que a empresa já tomou? (P-10; bloco 12)**
- **Em 20 s:** Nos dados, sim: o M2 ordena melhor do que o stock que a empresa colocou até D+14, nos dois anos e nas duas métricas (P-10). Mas era o provável: o M2 também usa o stock, e os cortes não são novos.
- **Resposta:**
  - **Nos dados, sim, nos dois anos e nas duas métricas.** A decisão revelada da empresa é a ordenação pelo stock que ela colocou até D+14. O M2 ordena melhor: 2018, Spearman +0,100 [+0,062; +0,135] e top-10 % +0,110 [+0,037; +0,184]; 2019, Spearman +0,077 [+0,043; +0,116] e top-10 % +0,092 [+0,004; +0,184] (3 de 4 cortes; é a célula com menos margem). A leitura é «confirmada».
  - **O contexto, sempre ao lado:** os cortes não são novos; o M2 também usa o stock e as lojas abastecidas, por isso o resultado era o provável; e o stock até D+14 inclui reposições que já podem reagir às vendas. O M0, que tem o stock mas não os talões, fica abaixo da ordenação pelo stock sozinho.
- **Evidência:** P-10 em `docs/ideias.md`; `docs/auditoria/2026-12-14-excelencia/resultados_empresa_d14.md`; `G_referencia_empresa_d14.csv`; emenda de 2026-12-15 ao ADR-0010.

**63. O P90 e o |z| ≥ 3 são os limiares ótimos? (P-11; blocos 10 e 12)**
- **Em 20 s:** Não dizemos que sejam. A curva mostra o compromisso: do P80 ao P95, a precisão sobe de 23% para 45% e a cobertura desce de 84% para 55%. Escolher agora outro limiar seria escolher pelo teste; é uma decisão de negócio.
- **Resposta:** não dizemos que sejam. A curva de limiares, registada antes de correr, é descritiva: entre P = 0,80 e P = 0,95, a precisão dos alertas do M2 vai de 23,4 % a 44,7 %, a cobertura de 84,2 % a 55,3 % e os produtos marcados de 36,3 % a 12,5 %. No atributo, os alertas persistem mais do que a taxa de base em toda a grelha de |*z*| (2 a 3,5), e um alerta com |*z*| ≥ 3 persiste mais do que um quase-alerta, em parte por construção. Escolher agora outro limiar seria escolher pelo teste; o limiar é uma decisão de negócio (quantos alertas por semana se conseguem rever), e por isso fica com a direção (Tabela 4.11).
- **Evidência:** P-11 em `docs/ideias.md`; `resultados_limiares.md`; `G_curva_limiares_produto.csv` e `G_curva_limiares_atributo.csv`; emendas de 2026-12-15 aos ADR-0010 e ADR-0023.

**64. Quanto se pode confiar numa previsão do M2? Têm intervalos? (P-12; bloco 12)**
- **Em 20 s:** O sistema dá previsões pontuais. Numa experiência à parte, o intervalo empírico de 80% ficou calibrado em 2018 e cobriu 74,5% em 2019, abaixo do nominal. Os intervalos ficam num CSV, fora dos dashboards.
- **Resposta:** o sistema dá previsões pontuais. Numa experiência à parte, um intervalo empírico pelos resíduos fora da dobra: o de 80 % está calibrado em 2018 (cobertura média de 79,8 %) e cobre menos do que o nominal em 2019 (74,5 %), sem assimetria clara, por isso a ligação à deriva de nível não se sustenta; o de 95 % cobre 94,7 % e 90,2 %. O registo já esperava menos cobertura em 2019. Os intervalos ficam num CSV, não no `fact_previsao` nem nos dashboards. A parte B (atributo) não foi executada.
- **Evidência:** P-12 em `docs/ideias.md`; `resultados_intervalos.md`; `G_intervalos_previsao.csv`.

**65. A vossa monitorização da deriva funciona? (RM7, P-08; bloco 18)**
- **Em 20 s:** O mecanismo comporta-se como descrito, pela regra registada antes: assinala 16% das janelas de 2019 e 59% das do período seguinte, onde o momentum já perdia. Não é validação: é retrospetivo, e o resultado agregado já era conhecido.
- **Resposta:** pela regra registada antes de calcular qualquer janela, «o mecanismo comporta-se como descrito»: nas 13 séries que batiam a referência em 2019, ficam assinaladas 100 de 611 janelas de 2019 (16,4 %) e 17 de 29 no período de 2019-12-23 a 2020-02 (58,6 %); não é validação, porque o resultado agregado desse período já era conhecido e são 29 janelas sobrepostas. É retrospetiva: as previsões guardadas acabam em fevereiro de 2020, por isso não diz se março de 2020 seria assinalado. O RM7 fica parcial: faltam previsões prospetivas imutáveis e uma regra de revisão validada.
- **Evidência:** P-08 em `docs/ideias.md`; `resultados_monitorizacao.md`; `dw.vw_monitorizacao_modelo`; `tests/test_operacao_monitorizacao_dw.py`; emenda de 2026-12-15 ao ADR-0025.

**66. Um cliente pede para ser apagado. O que fazem? (RC8; bloco 20)**
- **Em 20 s:** Um comando primeiro simula e conta; com `--executar`, apaga o titular de todas as camadas e do MongoDB e põe-no numa lista de supressão, para não voltar numa reimportação. Testado só em bases temporárias; a base jurídica e os prazos são da organização.
- **Resposta:** `python -m src.utils.eliminar_titular --cliente-id N --base … --origem …` primeiro simula e conta o que apagaria; com `--executar`, regista o titular numa lista de supressão fora do Git e apaga-o da origem, da `raw`, da `stg`, de `dw.fact_compra`, da quarentena e, para as reviews, do MongoDB. A lista existe porque a aterragem é imutável: sem ela, uma reimportação traria o titular de volta. Recusa as bases principais sem `--permitir-base-principal`. Foi testado só em bases temporárias e não foi aplicado ao sistema académico, porque mudaria os números publicados. Os agregados não são recalculados, e um restauro de uma cópia traz o titular de volta (volta a correr-se a eliminação). O RC8 continua parcial: a base jurídica e os prazos são decisões da organização.
- **Evidência:** emenda de 2026-12-15 ao ADR-0014; P-03 e as suas emendas; `tests/test_protecao_dados.py`.

**67. E se o disco falhar? (RM8; bloco 19)**
- **Em 20 s:** Reconstruímos a partir das fontes imutáveis e do código, em 45 a 75 min estimados; o que isso não devolve tem cópias lógicas com teste de restauro. Estão no mesmo disco: protegem de erros lógicos, não de uma avaria, e o RM8 fica parcial.
- **Resposta:**
  - **Reconstrução** a partir das fontes imutáveis (SHA-256) e do código, estimada em 45 a 75 min.
  - **Cópias lógicas com teste de restauro** (`python -m src.utils.copias`) para o que a reconstrução não devolve: o `metabase_app` e o histórico do controlo. O `verificar` restaura cada cópia numa base temporária e compara-a com a impressão tirada no momento da cópia.
  - **No mesmo disco:** protegem de erros lógicos, não de uma avaria. Em produção: cópia física com WAL noutro servidor, agendada e cifrada, e a `METABASE_ENCRYPTION_KEY` definida. O RM8 fica parcial, e a execução real sobre as quatro bases está por fazer.
- **Evidência:** ADR-0024 e a sua emenda; `src/utils/copias.py`; `tests/test_copias_restauro.py`.

**68. A `raw` ocupa 1,4 GB. Conseguem mesmo reprocessar sem a origem? (E50; bloco 21)**
- **Em 20 s:** Sim: um comando reconstrói os factos numa base temporária só a partir da `raw` e compara-os com o DW nos dois sentidos, sem abrir a origem. Nas reviews, dá as mesmas 6 433 linhas. Os cinco factos do DW principal não foram comparados.
- **Resposta:** sim, com `python -m src.utils.verificar_reprocessamento`, que não abre a origem nem o MongoDB (nos testes, a origem é inalcançável). Reconstrói os factos numa base temporária com o mesmo código de carga e compara-os com o DW nos dois sentidos. A primeira extração das reviews, com a regra da P-07, dá as mesmas 6 433 linhas do facto. A Q08 tem 0 casos, por isso não há ganho a mostrar aí. A comparação dos cinco factos com o DW principal não foi corrida até ao fim: a 19/12/2026 parou num defeito, já corrigido (pergunta 97), e depois faltou espaço em disco.
- **Evidência:** `tests/test_reprocessamento.py`; emenda de 2026-12-15 ao ADR-0002.

**69. O ETL consegue escrever na origem? (E51; bloco 20)**
- **Em 20 s:** O código só lê, numa transação só de leitura. Há também um papel só com `SELECT`, testado numa base temporária, mas ainda não ativado na origem principal; por isso, hoje, a barreira é a transação.
- **Resposta:** o código só faz leituras, numa transação só de leitura. Desde 15/12/2026 pode também ler com o papel `etl_leitura`, que só tem `SELECT`: um `INSERT`, `DELETE`, `TRUNCATE` ou `CREATE` dá «permission denied», mesmo que a sessão desligue o modo só de leitura (testado numa base temporária). Na origem principal, o papel ainda não foi ativado (faltam as variáveis no `.env`), por isso hoje a barreira é a transação; dizê-lo assim.
- **Evidência:** emenda de 2026-12-15 ao ADR-0001; `tests/test_protecao_dados.py::test_papel_so_de_leitura_le_a_origem_mas_nao_a_altera`; `tests/unitarios/test_papel_leitura_origem.py`.

**70. Como sabem que ninguém editou um script SQL depois de aplicado? (E32; bloco 21)**
- **Em 20 s:** Cada script aplicado fica com o SHA-256 no `ctl`, e o `criar_dw --atualizar` recusa um que tenha mudado. Um manifesto versionado e um teste na CI fazem o mesmo sem DW. Mudar o manifesto aceita a edição: a barreira é a revisão do commit.
- **Resposta:** cada script fica com o seu SHA-256 em `ctl.script_sql`, e o `criar_dw --atualizar` recusa um script aplicado que tenha mudado. Desde 15/12/2026 há também um manifesto versionado (`database/dw/manifesto_sha256.csv`) e um teste unitário que o compara com os ficheiros na CI e antes de cada commit, sem precisar de um DW. Um script novo tem de acrescentar a sua linha. Limite: mudar a linha do manifesto «aceita» uma edição; a barreira é a revisão do commit.
- **Evidência:** `tests/unitarios/test_scripts_sql_aplicados.py`; ETL-09; emenda de 2026-12-15 ao ADR-0016.

**71. Como reproduzem uma previsão antiga? Que modelos guardam? (RM9; bloco 12)**
- **Em 20 s:** As previsões dos cortes de avaliação estão no `fact_previsao`, ligadas ao modelo e à execução, e os modelos são determinísticos. Os 5 modelos do corte operacional ficam guardados com o commit, os parâmetros e o SHA-256 do treino.
- **Resposta:** as previsões dos cortes de avaliação estão no `fact_previsao`, ligadas ao modelo e à execução (RM6), e os modelos são determinísticos. Os 5 do corte operacional (os 4 HistGradientBoosting e o ingénuo) ficam guardados, com o commit, os parâmetros, o SHA-256 dos dados de treino e a distribuição fora da dobra, e `python -m src.analise.artefactos` confere-os; cada gravação entra num registo de versões. Retreinar com os mesmos dados dá o mesmo ficheiro, byte a byte. A previsão por atributo não tem artefacto, porque se reajusta em cada origem.
- **Evidência:** emenda de 2026-12-15 ao ADR-0010; `src/analise/artefactos.py`; `tests/unitarios/test_deteccao_fora_da_dobra.py`.

**72. Recalcularam os números. Isso não é verificar o próprio trabalho? (P-21)**
- **Em 20 s:** É, e dizemo-lo: não é independente. Acrescenta outro caminho de código, em SQL e NumPy, sem o código da análise. O alvo e o IC da conclusão principal reproduzem-se exatamente, e o IC fica abaixo de 0 com 20 sementes.
- **Resposta:** é, e dizemo-lo: não é uma verificação independente, porque usa as mesmas definições e foi o grupo a escrevê-la. O que acrescenta é outro caminho de código (SQL e NumPy, sem importar `src.analise` e sem treinar): o alvo é igual em 9 435 linhas, o IC de M2 − M0 na WAPE de 2019 (−0,064 [−0,097; −0,041]) reproduz-se exatamente, fica abaixo de 0 com as sementes 1 a 20, e as 28 linhas da robustez são coerentes. Os valores já eram conhecidos, e o IC de 2018 não foi refeito.
- **Evidência:** P-21 em `docs/ideias.md`; `docs/auditoria/a8_numeros_finais.py`; `docs/auditoria/evidencias/a8_*.csv`; `resultados_a8.md`.

**73. Porque retiraram a P-13?**
- **Em 20 s:** Porque o resultado já era provável antes de correr: a diferença de viés em 2020 já estava publicada, e correr seria confirmar o que já tínhamos visto. A hipótese fica no cap. 9 como não testada.
- **Resposta:** porque o resultado já era provável antes de correr: a diferença de viés do momentum em 2020 já estava publicada, e uma revisão de 14/12 já tinha visto a direção da variante. Correr seria confirmar o que já se viu. No cap. 9, a hipótese do fim dos lançamentos fica como formulada depois de ver o resultado e não testada.
- **Evidência:** P-13 em `docs/ideias.md`.

**74. A permutação, os hiperparâmetros e os segmentos mudam alguma conclusão? (P-15 a P-18)**
- **Em 20 s:** Não. São descritivas: os talões são o grupo com mais peso no M2, a conclusão aguenta as 11 configurações de hiperparâmetros e a H2 fica refutada em todas. Nos segmentos, só comentamos o que se repete nos dois anos.
- **Resposta:** não; são descritivos e não substituem os resultados oficiais. Os talões são o grupo de maior peso no M2 em 2018 e 2019 (a ablação já o fazia esperar); a P-05 e a H1 aguentam as 11 configurações de hiperparâmetros (sem IC, por isso mais fraco do que a leitura oficial), a H2 fica refutada em todas, e o tamanho do treino, sozinho, não explica a H2. Nos segmentos, só comentamos as ordens que se repetem nos dois anos, sempre com o n.
- **Evidência:** P-14 a P-18 em `docs/ideias.md`; `resultados_descritivas.md`; `docs/auditoria/2026-12-14-excelencia/E52*.csv`.

**75. Porque é que os cortes de 2018 do produto são «validação independente parcial» e o 2.º semestre de 2018 por atributo não é? (P-06, P-09)**
- **Em 20 s:** Nenhum é validação em dados novos. Os cortes de 2018 do produto nunca serviram para desenhar, daí «parcial». O 2.º semestre de 2018 foi treino das previsões de 2019 na previsão por atributo, por isso não é independente em nenhum sentido.
- **Resposta:** os dois reusam dados já vistos, e nenhum é uma validação em dados novos. A P-06 foi registada na auditoria final com a formulação «validação independente parcial»: os cortes de 2018 nunca serviram para escolher o desenho, mas são coortes do mesmo dataset; os seus resultados e o seu texto não mudam. O programa de excelência tem uma regra mais estrita: nenhum resultado novo se chama «independente». Além disso, o 2.º semestre de 2018 não é virgem na previsão por atributo: foi treino e padronização das previsões de 2019, e as suas intensidades são o sazonal ingénuo dos alvos de 2019. Por isso a P-09 diz «não é validação independente, em nenhum sentido».
- **Evidência:** P-06 e P-09 em `docs/ideias.md`; `docs/auditoria/2026-12-14-excelencia/resultados_atributo_2018.md`; cap. 7, tabela «O que não é validação independente».

## Integração, escala e desempenho (2026-12-18)

**76. Lote ou fluxo contínuo? *Pull* ou *push*? E o MQTT das aulas? (PL02; bloco 3)**
- **Em 20 s:** Lote, por *pull*: uma vez por semana, o ETL vai buscar à origem o que ficou entre o watermark e a data de referência. Não usámos o *push* com MQTT da PL02, porque as fontes são históricas e não há quem publique mensagens.
- **Resposta:**
  - **Classificação (PL02 1.2):** os fluxos que alimentam o DW são lotes semanais por *pull* (Tabela 4.14). A velocidade é emulada em micro-lotes de uma semana de negócio (ADR-0005), porque as decisões apoiadas são semanais.
  - **MQTT:** não foi usado nem avaliado quando se decidiu a velocidade (D-02), que comparou o *replay* dos talões e o Kafka ou Redpanda com Debezium. Entrou na tabela de alternativas do cap. 8 só na revisão de 12/2026: com fontes históricas, seria esse *replay* com um broker, mais um serviço e um resultado que depende do relógio, mais difícil de testar.
  - **Quando compensaria:** com um produtor real de eventos (as caixas das lojas ou a loja online), em *push*, para decisões abaixo da semana.
- **Evidência:** cap. 4, Tabelas 4.4 (técnicas das aulas) e 4.14 (fluxos); cap. 8, Tabela 8.3 (linha «Como mostrar a velocidade»); ADR-0005; ADR-0018.

**77. Porque não usaram Spark? (ADR-0018; bloco 16)**
- **Em 20 s:** Porque cerca de 3 milhões de linhas cabem num PostgreSQL num só computador. Antes de distribuir, a ordem é agregar no motor e usar armazenamento colunar; o Spark só compensa quando o conjunto de trabalho, já agregado, não couber num nó.
- **Resposta:**
  - **Hoje:** o painel (4,5 M de linhas) e os agregados por atributo calculam-se em SQL; pelo Python passam a carga inicial dos talões e, em cada lote, a leitura da deteção (2,7 M de linhas, produto × loja × dia). Num portátil de 8 a 16 GB, o Spark seria mais um motor a disputar memória, sem ganho (ADR-0018).
  - **A 10× e a 100×** (estimativas lineares, não medidas): os primeiros limites são a carga inicial e a análise que relê o histórico, e mitigam-se sem distribuir: carga inicial antiga mais incrementos, e as variáveis D1–14 agregadas no DW. A 100×, cerca de 260 GB de DW ainda cabem num servidor.
  - **O orquestrador** é outra decisão, com outra razão: pergunta 60.
- **Evidência:** ADR-0018; cap. 1, tabela «Caminho de escala»; cap. 6 (início); `docs/auditoria/2026-12-14-excelencia/e16_escala.py`.

**78. E se chegar um talão atrasado, ou um ficheiro com uma coluna nova? (blocos 3 e 4)**
- **Em 20 s:** Um talão que chegue com data abaixo do watermark não é lido: a carga é por data de negócio, não CDC. Apanha-se reconciliando a origem com o DW, como na Fase 8. Uma coluna em falta pára a importação; uma a mais é ignorada.
- **Resposta:**
  - **Atrasados:** a janela é ]watermark, referência[ pela data de negócio, por isso uma linha inserida mais tarde com data antiga fica de fora. Aqui não acontece: as fontes são históricas e só crescem.
  - **Como se apanha:** reconciliando a origem com o DW, como o `a2` (totais, descontando os duplicados exatos) e o `a3` (linha a linha, pelo `linha_id`) da Fase 8: 3 150 685 contra 3 150 684 talões, por 1 duplicado rejeitado. Não corre em cada lote.
  - **Em produção:** CDC pelo registo de transações, com a mesma carga idempotente e o watermark no destino.
  - **Colunas novas:** um ficheiro mudado falha o SHA-256; uma coluna em falta pára a importação; uma a mais é ignorada. Usá-la pede um script SQL novo (RM2) e o mapeamento fonte-destino atualizado.
- **Evidência:** cap. 6, «Diferença em relação a um CDC real» (tabela «Carga incremental simulada vs CDC») e tabela «Reconciliação origem → DW»; `docs/auditoria/a2_origem_dw.py` e `a3_linha_a_linha.py`; `src/bootstrap/importar_origem.py` (`validar_pressupostos`); cap. 5, «Evolução do esquema (RM2)».

**79. O DW tem 2,6 GB e a origem 863 MB. Porque é que o DW é três vezes maior? (P-20; bloco 16)**
- **Em 20 s:** Porque o DW guarda mais do que a origem: a `raw`, com uma cópia de cada extração, incluindo as reviews, que a origem não tem; a estrela; os índices, que são 38% do DW; e o painel da análise. Medimo-lo por camada a 15/12/2026.
- **Resposta:** medido a 2026-12-15 (P-20), por camada:
  - **`raw`, 1 479 MB:** a dos CSV ocupa 4,6 vezes os 154,5 MB dos ficheiros, e a das reviews 1,6 vezes os 516,7 MB comprimidos; `raw.reviews_amazon` tem duas extrações (a recarga da P-07).
  - **`dw` 721 MB, `ml` 393 MB e `ctl` 17 MB;** na `ml`, 391 MB são o `ml.painel_par_semana`.
  - **Índices:** 1 000 MB, 38,2% do DW.
  - **No total,** o DW ocupa 4,1 vezes as duas entradas (671,2 MB), e a origem 5,9 vezes os CSV.
  - **O ponto fraco é a `raw`,** que cresce a cada execução; a retenção de 13 semanas (P-03) está proposta, não feita. A explicação usa só a decomposição medida, sem estimativas.
- **Evidência:** `docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md` (tamanhos); `docs/auditoria/desempenho-2026-12-15/`; cap. 8, tabela do desempenho (P-20); P-03 em `docs/ideias.md`.

**80. Que índices usam, e como sabem que servem? (RO5; P-20, H2 refutada)**
- **Em 20 s:** Medimos em vez de supor. A extração semanal usa o índice da data dos talões. Na carga inicial esperávamos ler a tabela inteira, mas o plano percorre a chave primária: a H2 foi refutada. Todos os cartões respondem em 10 s ou menos.
- **Resposta:** P-20, registada antes de medir (15/12/2026):
  - **Extração:** a janela semanal do lote de pico (49 475 talões) usa `Index Scan` em `ix_compra_data_hora` (41 a 72 ms). Para a carga inicial, o registo previa `Seq Scan`; o plano percorre a chave primária (0,6 a 0,7 s): H2 refutada.
  - **Cartões (H1 confirmada):** a quente e pela API, 42 dos 47 em 1 s ou menos e 5 entre 1 e 10 s: os 4 da vista loja × semana (o nó mais caro é um `Incremental Sort`) e o MASE (uma subconsulta repetida 18 550 vezes).
  - **No DW:** a carga inicial tira os índices secundários e recria-os no fim (4,5 min → 1 min 40 s, no ambiente de desenvolvimento); os índices são 38,2% do DW.
  - **Não otimizámos:** a regra não o previa.
- **Evidência:** `docs/auditoria/2026-12-14-excelencia/resultados_desempenho.md`; `docs/auditoria/desempenho-2026-12-15/planos/`; cap. 4, RO5; cap. 8, tabela do desempenho; cap. 6, «Desempenho da carga inicial».

**81. Mediram a escala, ou é tudo estimativa? (P-19; bloco 16)**
- **Em 20 s:** Ao volume que temos, medimos. A P-19, registada a 14/12 antes de medir, correu a 18/12 o lote da semana de pico, com o dobro dos talões de uma semana normal, cinco cargas iniciais e 15 incrementos, e as três hipóteses confirmaram-se. A 10× e a 100×, a tabela do caminho de escala continua a ser estimativa linear, e dizemo-lo.
- **Resposta:**
  - **Semana de pico (H1 confirmada):** 49 475 talões, 2,19 vezes a mediana das 4 semanas anteriores; o passo dos talões demorou 8,2 s, contra 5,0 s (r_tempo = 1,64): aproximadamente proporcional. Na repetição deu 1,20, perto do limite de 1,5, mas nas duas sessões o tempo não cresce mais do que as linhas. O lote inteiro demorou 66,7 s, 1,01 vezes a mediana dos anteriores, e a deteção 205,8 s.
  - **Memória da carga inicial (H2 confirmada):** pico de um só processo de 451 MB, com 742 150 linhas de talões, a 1 596 MB, com 3 150 685; linear (R² = 0,9999; 477 MB por milhão de linhas). A reta chegaria a 8 GB com cerca de 17 milhões de linhas de talões (5,4 vezes as de hoje): extrapolação linear, não medida. Não se compara com os 1 439 MB de 08/11, que somavam vários processos.
  - **Incrementos (H3 confirmada):** 0,065 s por mil linhas nos incrementos de 4 semanas, contra 0,030 s na carga em massa; o modelo de custo que usa o declive da carga em massa é um limite inferior.
  - **Alcance:** uma máquina, uma data e uma execução por passo, sem IC. Dois desvios publicados (compilações do relatório e a bateria de testes durante 2 lotes da repetição) não mudam as leituras.
- **Evidência:** P-19 em `docs/ideias.md`; `docs/auditoria/2026-12-14-excelencia/resultados_escala.md`; relatório, §1.4 (tabela «Caminho de escala») e Anexo H.7; `docs/fase10_microlotes.md` §4.2.

## Experiências pré-registadas e requisitos parciais (2026-12-18)

**82. A reprodução de raiz deu «não equivalente». O sistema não é reproduzível? (P-22; bloco 15)**
- **Em 20 s:** É reproduzível nos dados: 41 das 42 tabelas e as duas coleções MongoDB ficaram iguais, e os verificadores passaram. Pela regra registada antes, deu «não equivalente», porque o registo dos scripts SQL difere em 6 SHA-256, só por fins de linha.
- **Resposta:** P-22, 15/12/2026, com o critério e a lista fechada registados antes de clonar:
  - **O que se fez:** clone limpo fora do OneDrive, `.venv` novo pelo `requirements.lock` (`pip freeze` igual), bases temporárias nos mesmos servidores e os passos do README um a um. Tudo terminou com código 0, em cerca de 38 min; verificadores 30/30, 18/18, 13/13 e 14/14.
  - **A diferença:** no DW principal, os scripts 12 a 17 foram aplicados com `--atualizar` e ficaram com o SHA-256 da variante LF; no clone em Windows têm CRLF. É história do DW principal; nenhum número publicado depende dela.
  - **O que não fizemos:** mudar o critério. Uma pré-condição já tinha falhado pela mesma razão; começámos na mesma, como desvio declarado.
  - **Limites:** mesma máquina, mesmos servidores e o próprio grupo, com apoio de IA.
- **Evidência:** P-22 em `docs/ideias.md`; `docs/auditoria/e2e-2026-12-15/resultados.md`; `docs/validacao_e2e.md`, secção 7; cap. 8 (§8.6).

**83. E a reprodução noutra máquina, por outra pessoa? (P-23; bloco 15)**
- **Em 20 s:** Correu a 19/12/2026: um membro do grupo, na sua máquina, seguindo o README. O critério registado cumpriu-se nas quatro partes; a leitura é «reproduzida com desvios», porque a saída redirecionada falhou num carácter e o README não dizia como o evitar.
- **Resposta:**
  - **Desenho (14/12/2026):** quem reproduz recebe o README do commit indicado, os dados, um guia, um formulário e um script de contagem; uma pergunta conta como desvio. O nome da pessoa não aparece. Fora do registo, recebeu também uma mensagem do grupo com a ordem dos comandos e os resultados esperados.
  - **Critério:** verificadores 30/30, 18/18, 13/13 e 14/14; 32 de 32 contagens; `pytest -m unitario` sem falhas (587 aprovados e 2 ignorados); as 7 leituras, as WAPE de 2019 (0,426 e 0,490) e o IC de M2 − M0 iguais.
  - **Desvio ao README:** com `Tee-Object`, o Python escreve em cp1252, e o `experiencia_robustez` falhou ao imprimir «−», depois de gravar os resultados; resolvido com `PYTHONUTF8=1`, e o README passou a dizê-lo. Não o contamos como tipo 3 (o trabalho do passo ficou gravado); a leitura mais estrita, «não reproduzida», está declarada.
  - **Desvios ao pré-registo:** terminou a 19/12, depois do prazo de 18/12 (pela letra, «não feita»; o novo prazo foi fixado na noite de 18/12, antes de haver resultado); commit de 15/12, e não a ponta; mensagem do grupo além do material registado; declaração final do formulário registada pelo grupo depois da entrega.
  - **Impressão digital:** 6 de 37 tabelas diferem (as previsões por atributo e as suas comparações, mais três tabelas da deteção e da sensibilidade, sem diferença à precisão impressa); nos ganhos e IC, só o ETS na categoria muda na 3.ª casa.
- **Evidência:** P-23 em `docs/ideias.md` (registo e resultado); `docs/auditoria/reproducao-membro-2026-12-16/resultados.md`, `registo.md`, `logs/`; cap. 8 (§8.6 e tabela «Estado da construção e da validação»); cap. 9, «Limitações da validação».
- **Falta:** a secção D do formulário; a declaração E foi registada pelo grupo depois da entrega.

**84. O que é, para vocês, um pré-registo, e porque havemos de acreditar nele? (P-04 a P-23)**
- **Em 20 s:** É escrever a hipótese, a regra de leitura e o texto a publicar antes de correr, num commit com data. A prova está no Git e nos resultados que publicámos contra nós. É interno: o repositório é privado, e os cortes já tinham sido vistos.
- **Resposta:**
  - **O que é:** cada registo diz o problema, o que o grupo já sabia, o desenho, as hipóteses, os limiares e o texto que sai em cada caso. As P-04 a P-07 são de 10/12/2026 e as P-08 a P-23 de 14/12/2026, antes de qualquer execução.
  - **A prova:** a data dos commits. O PR #11, com as P-04 a P-07, foi criado a 2026-12-10 às 18:33:58 UTC, antes do código da correção e cerca de 2 h 18 min antes da execução.
  - **O que não é:** um registo público externo (o registo está num commit do próprio repositório, que só passou a público no fim) nem cego (os cortes já tinham sido vistos, e cada registo di-lo). Segue a lógica de Nosek et al. (2018), mas é interno.
  - **Sinal de que funcionou:** os resultados desfavoráveis saíram como a regra mandava (pergunta 85).
- **Evidência:** `docs/ideias.md` (secções de pré-registo; commit `8abf2e7`); cap. 9 (§9.3, «Limitações da validação», ponto «Pré-registo interno»); `notas.md`, bloco 11.

**85. Que resultados vos correram mal, e o que fizeram com eles?**
- **Em 20 s:** Vários, e publicámo-los com o mesmo destaque: o Google Trends e as reviews não melhoram a previsão, a regra sem modelo bate o M2 no top-10% de 2018, o ganho do momentum não se repete em 2018 e a reprodução de raiz deu «não equivalente».
- **Resposta:**
  - **Sem ganho:** o Google Trends (P-04) e as reviews (0 de 9 combinações, P-07) ficam descritivos (perguntas 17 e 27).
  - **Refutados pela regra registada:** a H2 de 2018 (pergunta 46), a H3 da P-09 (pergunta 61) e a H2 da P-20, sobre o plano da carga inicial (pergunta 80).
  - **«Não equivalente»:** a P-22 (pergunta 82).
  - **Números piores aceites:** a correção H-02 baixou as métricas da deteção (pergunta 47).
  - **Uma fuga que escapou aos testes:** a escala do Google Trends (pergunta 41).
  - **O que mudou:** a mensagem («ganho nas origens de 2019»), os dashboards (as reviews ficaram de fora) e o código só onde havia defeito (H-02, ADR-0021). Nenhum número publicado foi trocado por outro mais favorável.
- **Evidência:** cap. 7 e cap. 9; `ml.robustez_leitura`; `docs/auditoria/2026-12-14-excelencia/resultados_*.md`; `docs/auditoria/e2e-2026-12-15/resultados.md`.

**86. O que falta para fechar os requisitos parciais? (RO7, RM7, RM8 e RC8; RM9)**
- **Em 20 s:** No RO7, um canal que leve o aviso a alguém; no RM7, previsões prospetivas imutáveis; no RM8, cópias noutro disco, agendadas e cifradas; no RC8, a base jurídica e os prazos, que são da organização. O RM9 está implementado, com âmbito limitado.
- **Resposta:**
  - **RO7 (agendar e notificar):** agendar está feito; falta notificar, por correio ou mensagens, e exercitar o registo real da tarefa (pergunta 60).
  - **RM7 (monitorizar os modelos):** a monitorização é retrospetiva; faltam previsões imutáveis, guardadas antes de o alvo existir, e uma regra de revisão validada (pergunta 65).
  - **RM8 (cópias e metadados à parte):** faltam a cópia noutro disco ou servidor, agendada e cifrada, a execução real sobre as quatro bases e o servidor próprio dos metadados do Metabase (pergunta 67).
  - **RC8 (proteção de dados):** falta o que é da organização: base jurídica, finalidade, prazos de conservação e a retenção da `raw` (P-03; pergunta 87).
  - **RM9:** implementado para os 5 modelos de produto do corte operacional; a previsão por atributo reajusta-se em cada origem (pergunta 71).
- **Evidência:** cap. 4, Tabelas 4.7, 4.8, 4.9 e 4.15; ADR-0024; ADR-0025; emendas de 2026-12-15 aos ADR-0010 e ADR-0014.

## Dados, negócio e métodos das aulas (2026-12-18)

**87. Há dados pessoais? Como tratam o RGPD? (RC8; bloco 20)**
- **Em 20 s:** Não há nomes nem contactos, mas há identificadores pseudónimos persistentes, de cliente e de autor das reviews, que podem continuar a ser dados pessoais. Não os cruzamos com outros dados, e o Metabase não os vê. Não dizemos que o sistema cumpre o RGPD.
- **Resposta:**
  - **O que existe:** o identificador de cliente do Visuelle 2.0, que liga todas as compras do mesmo cliente, e o `user_id` da Amazon, dentro do `_id` das reviews. São pseudónimos, não anónimos.
  - **O que está feito:** os identificadores não são enriquecidos com outros dados; nem as linhas de talão nem as reviews estão acessíveis no Metabase, que lê só 17 objetos do `dw`; os modelos guardados não têm dados de clientes; a eliminação de um titular está feita e testada em bases temporárias (pergunta 66).
  - **O que falta, e é da organização:** base jurídica, finalidade, prazos de conservação e a retenção da `raw` (P-03). Por isso o RC8 é parcial, e o relatório não apresenta o sistema como conforme com o RGPD.
- **Evidência:** cap. 4, RC8 (Tabela 4.8); cap. 2, Tabela 2.4; P-03 em `docs/ideias.md`; ADR-0014.

**88. Porque param a 24 de fevereiro de 2020? E a COVID-19?**
- **Em 20 s:** Porque é antes do efeito da pandemia: os talões colapsam a partir de março de 2020. Março só entrou num teste à parte, em que o indicador assinalou queda nas 8 cores avaliadas. O custo é não haver um período normal depois de 2019.
- **Resposta:**
  - **Porquê essa data:** os talões continuam até 2021, mas colapsam a partir de março de 2020, com a pandemia. A referência 2020-02-24 fica antes disso, e o DW principal não passa dela (I58).
  - **O que isso custa:** não há lançamentos depois de dezembro de 2019, por isso a deteção não tem coortes novas nem alertas atuais, e não há um ano normal posterior a 2019 para validar.
  - **O que se fez com 2020:** um teste à parte, numa base temporária até 2020-04-27: na semana do confinamento, as 8 cores avaliadas e 8 de 13 categorias ficaram em queda anómala (pergunta 49). A monitorização não diz se março de 2020 seria assinalado (pergunta 65).
  - **No DW,** o calendário anota o período COVID-19, só para descrever ou filtrar, nunca como variável preditiva.
- **Evidência:** cap. 1 (âmbito); cap. 7, «Situação extraordinária de referência»; cap. 9, tabela das limitações dos dados; Anexo A (`periodo_extraordinario`).

**89. Quanto custa um falso alarme? (§2.5; bloco 12)**
- **Em 20 s:** Em dinheiro, não sabemos: faltam preços e custos. Sabemos o limiar: com o M2, agir compensa se um acerto valer pelo menos o dobro de um engano; com o M0, quase o quádruplo. E a carga: cerca de 7,5 alertas por semana.
- **Resposta:**
  - **A conta (ilustração do §2.5):** agir compensa, em média, se *r* > (1 − *p*)/*p*, a razão entre falsos positivos e acertos; *r* é o ganho líquido de agir sobre um acerto a dividir pela perda de agir sobre um engano. Em 2019: 259 ÷ 128 ≈ 2,0 no M2 e 479 ÷ 122 ≈ 3,9 no M0.
  - **Carga de revisão:** cerca de 7,5 alertas de produto e 2,3 de atributo por semana; o tempo por alerta não foi medido.
  - **Pressupostos à vista:** ganho e perda iguais em todos os produtos e a precisão de 2019, que não é independente. A conta mostra de que depende a resposta, mas não a dá: o ganho e a perda teriam de vir da empresa.
  - **O limiar é da direção** (Tabela 4.11), com a curva da P-11 (pergunta 63).
- **Evidência:** cap. 2, §2.5 («Compensa?» e Tabela 2.6); `src/analise/viabilidade.py`; `tests/unitarios/test_viabilidade.py`.

**90. Como sabem que o ganho do M2 vem dos talões? (ablação; bloco 12)**
- **Em 20 s:** Pela ablação: quatro modelos, com e sem talões e com e sem Google Trends, e o mesmo algoritmo. Tirar os talões é o que custa: em 2019, a WAPE passa de 0,426 no M2 para 0,490 no M0. O Google Trends não ajuda.
- **Resposta:**
  - **Desenho:** os modelos são uma ablação 2 × 2: M0 (sem talões nem Google Trends), M1 (com Google Trends), M2 (com os talões D1–14) e M3 (com os dois), com o mesmo algoritmo, os mesmos cortes e o mesmo alvo.
  - **Resultado (2019):** WAPE 0,490 no M0, 0,449 na log-linear (só os talões) e 0,426 no M2; o M2 bate o M0 nas três métricas, também em 2018 (H1). Juntar o Google Trends não dá ganho consistente (P-04).
  - **Dentro do M2 (P-15, descritiva):** por permutação agrupada, os talões são o grupo com mais peso nos dois anos. Era o esperado depois da ablação, por isso não é uma prova à parte, e a permutação mede a dependência do modelo, não causalidade.
- **Evidência:** cap. 7, secções da deteção, da robustez e da permutação (P-15); `ml.avaliacao_deteccao`; `docs/auditoria/2026-12-14-excelencia/E52b_permutacao_agrupada.csv`.

**91. Onde estão o BPMN e o STM das aulas? (PL01 e PL02; bloco 3)**
- **Em 20 s:** No cap. 6 há um mapeamento fonte-destino por fonte, campo a campo, como na PL01, e as cargas estão em BPMN 2.0, como na PL02: quatro diagramas, construídos a partir do código. O cap. 4 acrescenta o ciclo semanal de decisão, proposto, em BPMN.
- **Resposta:**
  - **STM (PL01 3.1):** uma tabela por fonte (talões, relatório, reposições, dimensões, Google Trends e reviews), com o campo de origem, o campo do DW, a transformação e a regra de qualidade aplicada. As chaves substitutas vêm sempre da dimensão, pela chave natural.
  - **BPMN 2.0 (PL02 2.5):** quatro diagramas das cargas, construídos a partir do código: as fontes internas, o Google Trends, as dimensões e as reviews (importação no MongoDB e etapa do ETL). Cada um é um ficheiro `.bpmn`, em XML normalizado pela OMG. A base de dados aparece como *data store*, e não como participante, porque não troca mensagens com o ETL.
  - **O processo de decisão:** o ciclo semanal, com uma raia por perfil (cap. 4, Figura 4.2). É proposto, não observado: os perfis não têm utilizadores reais.
- **Evidência:** cap. 6, «Mapeamentos fonte-destino» e «Fluxos de cada carga (BPMN 2.0)» (Figuras 6.2 a 6.5); cap. 4, «Ciclo semanal de decisão (proposto)» (Figura 4.2); Anexo D; `docs/relatorio/figuras/*.bpmn`; cap. 4, Tabela 4.4.

## Uso de IA e autoria (2026-12-18)

> Começar pela pergunta 25. As frases sobre o que fez a IA e o que fez o grupo repetem as do cap. 3 (3.2), sem acrescentar nem tirar. O argumento é a reprodutibilidade e o pré-registo com data, não a independência: as auditorias e os scripts de verificação também foram feitos com IA. O trabalho é do grupo; não se atribuem partes a pessoas.

**92. Se a IA escreveu o código, como sabem que os números não foram inventados?**
- **Em 20 s:** Não pedimos que confiem em quem os escreveu: pedimos que os voltem a correr. Os dados verificam-se por SHA-256, os verificadores recontam a partir das fontes, a reprodução de raiz deu dados iguais, e as regras de leitura têm data no Git, antes dos resultados.
- **Resposta:**
  - **O que não dizemos:** que a verificação é independente. Os verificadores e os scripts `a1` a `a8` também foram escritos com apoio de IA (cap. 3, 3.2).
  - **Reprodutibilidade:** tudo correu no computador do grupo e pode voltar a correr, incluindo pelo docente: o SHA-256 dos ficheiros; os verificadores, que recontam a partir das fontes (o `verificar_fase9` relê os ficheiros originais); a reconciliação origem → DW, com 0 diferenças linha a linha nos talões; a reprodução de raiz (pergunta 82); e os números-chave do texto, que o `relatorio verificar` recalcula a partir dos CSV versionados.
  - **Pré-registo com data:** as regras de leitura estão em commits anteriores aos resultados, e os desfavoráveis foram publicados (perguntas 84 e 85).
- **Evidência:** `python -m src.utils.integridade verificar`; os `verificar_fase*` (Fases 4 a 7 e 9); `docs/auditoria/a1` a `a8`; cap. 6, «Reconciliação origem → DW»; `docs/relatorio/numeros_chave.csv`.

**93. As auditorias também foram feitas com IA. Valem alguma coisa?**
- **Em 20 s:** Valem como verificação sistemática, não como validação independente, e o relatório di-lo. O limite viu-se na fuga do Google Trends: escapou aos testes e às auditorias anteriores, e só a auditoria final a encontrou. A lição foi registar as regras antes de correr.
- **Resposta:**
  - **O que são:** três auditorias técnicas internas (a da Fase 8, a inicial, de 07–08/11, e a final, de 10/12), feitas com IA, a pedido do grupo. Nenhuma foi feita por uma entidade externa ao projeto.
  - **O que valem:** a inicial e a final encontraram 73 e 184 achados, nenhum crítico, e deram origem às decisões D-01 a D-14 e às correções P-04 a P-07, que mudaram números publicados (perguntas 41 e 47).
  - **O que não valem:** a fuga pela escala do Google Trends escapou aos testes anti-fuga e às auditorias anteriores. Uma verificação feita pelo mesmo processo pode falhar da mesma maneira.
  - **A resposta a esse limite:** a reprodutibilidade e o pré-registo com data (pergunta 92), e uma reprodução noutra máquina por um membro do grupo, que não é externa (perguntas 83 e 98).
- **Evidência:** cap. 3, «Auditorias»; cap. 8 (as três auditorias internas); `docs/auditoria/`; ADR-0021.

**94. Deem um exemplo de uma decisão do grupo contra a análise.**
- **Em 20 s:** O MongoDB. A comparação de 09/11 apontou o JSONB no PostgreSQL como a opção de menor custo de operação e de explicação, e que funcionaria. O grupo escolheu o MongoDB, porque a diversidade de sistemas pedida pelo entregável 5 pesou mais.
- **Resposta:**
  - **O exemplo (ADR-0019):** «Na comparação feita a 2026-11-09, o JSONB (opção B) foi identificado como a opção de menor custo de operação e de explicação, e funcionaria para este volume. O grupo escolheu o MongoDB porque a diversidade de sistemas de dados, pedida pelo entregável 5 e em falta segundo a auditoria (C2b-01, H8), pesou mais do que o custo de mais um serviço.» O custo ficou limitado pelo desenho (perguntas 26 e 30).
  - **As outras:** cada fase e cada decisão só avançou com aprovação explícita; as D-01 a D-14 estão aprovadas e datadas (`docs/ideias.md`; as D-01 a D-13, as do sistema, na Tabela 3.2 do cap. 3), e cada ADR tem data e decisores.
  - **Não é exemplo:** aceitar números piores com a H-02, que foi aplicar a regra do ADR-0009.
- **Evidência:** ADR-0019, «Decisão e trade-off»; cap. 3, Tabela 3.2; `docs/ideias.md` (decisões aprovadas a 2026-11-08).

**95. Quem validou os 96 %? (bloco 8)**
- **Em 20 s:** O grupo marcou 23 itens, e um modelo de linguagem marcou os outros 77, com uma justificação por item; está declarado. Os dois conjuntos não se sobrepõem, por isso não há medida de concordância, e os 4 erros estão todos nos itens marcados pelo modelo.
- **Resposta:**
  - **Os factos (cap. 6 e cap. 9):** 100 correspondências produto × termo, sorteadas com semente fixa e marcadas a 10/11/2026, antes da recarga: precisão de 96% (IC 95% de Wilson: 90,2% a 98,4%). O grupo marcou 23 itens, e um modelo de linguagem marcou os outros 77, com uma justificação por item.
  - **Os limites:** os dois conjuntos não se sobrepõem, por isso não há medida de concordância; os 4 erros encontrados estão todos nos itens marcados pelo modelo; a amostra mede só os falsos positivos e não foi refeita depois da recarga da P-07.
  - **A correspondência em si** é feita por regras de texto, não pelo modelo de linguagem (pergunta 35).
  - **O que a fortaleceria:** o grupo voltar a marcar parte dos 77 e medir a concordância (não feito).
- **Evidência:** cap. 6 (validade da correspondência); cap. 9 («Amostra de validação»); Anexo B; `python -m src.utils.verificar_fase9 --precisao`.

**96. Conseguem explicar o código sem a IA? Quem responde por cada parte?**
- **Em 20 s:** Sim: escolha uma das funções centrais e explicamo-la ao vivo, sem notas. Respondemos por todo o sistema como grupo, e não por partes; quem vai à defesa, e o que cada um diz, é decisão do grupo.
- **Resposta:**
  - **As 6 funções centrais,** que cada membro treina a explicar em 2 min, sem notas (treino gravado; `notas.md`, bloco 27):
    1. `_janela` (`src/etl/extratores/extract_origem.py`): a janela ]watermark, referência[;
    2. `carregar_facto` (`src/etl/loaders/loader.py`): o *upsert* no grão com `IS DISTINCT FROM`;
    3. `_zscore_robusto` (`src/analise/indicadores.py`): mediana e MAD em 52 semanas;
    4. `_codificar` (`src/analise/deteccao_precoce.py`): a codificação dos atributos pela média do alvo;
    5. `previsoes_fora_da_dobra` (mesmo ficheiro): a codificação e o P90 fora da dobra (H-02);
    6. `fator_escala_gt` (`src/analise/variaveis.py`): a escala do Google Trends sem futuro.
  - **Quem responde:** o grupo, por todo o sistema.
- **Evidência:** os seis ficheiros; perguntas 9, 10, 16, 41 e 42; `notas.md`, blocos 3, 5, 10, 11, 12 e 27.
- **Falta:** gravar o treino das 6 funções, cada explicação em 2 min ou menos, e registar no diário a decisão do grupo sobre quem vai à defesa.

## Bateria final (2026-12-19)

**97. A bateria final encontrou algum defeito? (E50 e RC8; blocos 15 e 21)**
- **Em 20 s:** Sim: na 1.ª passagem, 7 testes de integração do reprocessamento a partir da `raw` falharam ou deram erro. Ao juntar o E50 e o RC8, o extrator ficou sem a lista de supressão. Corrigimos e testámos; a 2.ª passagem deu 969 de 970.
- **Resposta:**
  - **O que falhou:** na 1.ª passagem (`eec5b3f`), 4 falhas e 3 erros, todos em `tests/test_reprocessamento.py`; o resto passou.
  - **Causa:** ao juntar o E50 e o RC8 (*cherry-pick* de 15/12), o RC8 passou a lista de supressão como 4.º argumento de `FonteInterna.extrair`, e o extrator da `raw` ficou com 3.
  - **Porque escapou:** o teste unitário fixava a assinatura antiga; só os de integração o mostravam.
  - **Correção (`fe2534d`):** o extrator da `raw` aplica a lista, e um titular eliminado não volta num reprocessamento.
  - **O que agora o apanha:** o teste unitário exige a assinatura de `FonteInterna.extrair` e corre na CI; um teste de integração novo compara a origem e a `raw` com um cliente na lista.
  - **Resultado:** 2.ª passagem com 956 aprovados e 1 ignorado. Falta comparar os cinco factos do DW principal (sem espaço em disco).
- **Evidência:** `docs/auditoria/2026-12-19-bateria-final.md`; commit `fe2534d`; `tests/test_reprocessamento.py` (`test_extrator_da_raw_cobre_cada_fonte_interna` e `test_extracao_da_raw_aplica_a_lista_de_supressao`); `notas.md`, blocos 15 e 21.
- **Falta:** correr `python -m src.utils.verificar_reprocessamento` na escala completa, quando houver espaço em disco.

## Reprodução noutra máquina (2026-12-19)

**98. Então a reprodução noutra máquina foi independente? (P-23; bloco 15)**
- **Em 20 s:** Não. Foi um membro do grupo, que conhece o sistema e já o tinha instalado. Mostra que, com o README do commit `e23624a`, a mensagem do grupo e um contorno de codificação que o README não tinha, o sistema foi recriado de raiz noutra máquina; não é uma verificação por alguém de fora do grupo.
- **Resposta:**
  - **O que acrescenta:** outra máquina física, outro processador, os contentores, os volumes e o MongoDB criados de raiz (a P-22 não o testava), e uma pessoa que não escreveu o README nem fez as execuções de referência.
  - **O que não é:** independente nem externa; o pré-registo proíbe as duas palavras.
  - **Limites:** só o âmbito obrigatório (sem o Metabase, os micro-lotes nem a bateria com bases); um commit de 15/12; terminou depois do prazo registado; mensagem do grupo além do material registado; a declaração final do formulário foi registada pelo grupo depois da entrega.
  - **O que fica para produção:** uma reprodução por alguém de fora do grupo, incluindo o Metabase e os micro-lotes (cap. 10).
- **Evidência:** `docs/auditoria/reproducao-membro-2026-12-16/resultados.md` (§2 e §7); cap. 9, «Limitações da validação».

## Modelação conceptual (2026-12-20)

**99. Nas aulas usámos a notação de Golfarelli. Onde está o DFM, e o que acrescenta à estrela? (P-24)**
- **Em 20 s:** No cap. 5, como esquema conceptual: um esquema de factos por grão, 8 para as 7 tabelas, desenhados com o método do artigo. Foram desenhados depois da implementação, a partir do DW, e o relatório di-lo: documentam o modelo, não o mudam.
- **Resposta:**
  - **O que acrescenta à estrela:** as hierarquias, os arcos opcionais (por exemplo, os 222 produtos sem atributos), os atributos que só descrevem e, por medida e por dimensão, os operadores permitidos (linhas tracejadas).
  - **Porque 8 esquemas:** no DFM, cada medida tem uma só definição (Def. 2), e `valor_previsto` mede unidades no nível do produto e um logaritmo no nível do atributo. Os dois grãos são dois factos; juntá-los numa tabela é o desvio deliberado do ADR-0006.
  - **Exemplos de leitura:** o índice do Google Trends não se agrega entre atributos com nenhum operador (cada termo tem a sua própria escala de 0 a 100); as contagens das reviews também não, porque uma review pode corresponder a vários termos (o «no. of customers» do artigo); os pares ativos são um nível, como o inventário do artigo, e entre semanas só admitem AVG, MIN e MAX.
  - **O que a notação de 1998 não mostra:** dependências entre dimensões (semana-alvo = semana de origem + 7 × horizonte) e a soma só dentro do mesmo tipo de atributo; ficam nas legendas.
  - **Porque é uma reconstrução:** o DW foi desenhado com os passos de Kimball; o DFM foi acrescentado a 20/12/2026, sem mudar tabelas nem resultados.
- **Evidência:** cap. 5, «Esquema conceptual: o Dimensional Fact Model» e «Do esquema conceptual ao esquema lógico» (Figuras 5.3 a 5.5); ADR-0002, nota de 2026-12-20; Golfarelli, Maio e Rizzi (1998), §3 a §5.
