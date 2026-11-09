# 2. Análise de Viabilidade

> **Aprovado pelo grupo** (31/10/2026).

Este capítulo avalia se o sistema proposto é viável nas dimensões técnica, económica, organizacional e legal, e distingue os ganhos esperados dos ganhos demonstrados.

A avaliação distingue sempre duas situações:
- **Protótipo académico:** o sistema implementado neste trabalho, que corre num único computador, sobre dados históricos públicos, sem utilizadores reais.
- **Implementação em produção:** a hipotética adoção pela Nuna Lie. Não foi estudada com a empresa. As condições indicadas para esse cenário são propostas do grupo.

A empresa não foi contactada (Capítulo 1). Nenhuma conclusão deste capítulo foi validada pela Nuna Lie.

## 2.1 Viabilidade técnica

### Tecnologias

O protótipo usa apenas software de código aberto ou de utilização gratuita no contexto do trabalho. A justificação técnica de cada escolha está no Capítulo 8.

**Tabela 2.1 — Tecnologias utilizadas e respetivas licenças**

| Componente | Versão | Papel | Licença |
|---|---|---|---|
| PostgreSQL | 16 | base de origem e *data warehouse* | PostgreSQL License (permissiva) |
| Metabase (edição *open source*) | v0.58.38 | dashboards | AGPL |
| Docker / Docker Compose | — | contentores das bases e do Metabase | Docker Desktop: gratuito para uso pessoal, educação e pequenas empresas |
| Python | 3 (desenvolvimento em 3.14) | ETL, indicadores e modelos | PSF License |
| pandas, NumPy, SciPy, scikit-learn, statsmodels, python-dotenv | ver `requirements.txt` | tratamento de dados e modelos | BSD-3-Clause |
| SQLAlchemy, pytest | idem | acesso às bases; testes | MIT |
| psycopg2 | idem | ligação ao PostgreSQL | LGPL (com exceções) |

As licenças das bibliotecas Python foram lidas dos metadados dos pacotes instalados no ambiente de desenvolvimento. As do PostgreSQL, do Metabase e do Docker Desktop vêm das páginas oficiais (PostgreSQL Global Development Group, s.d.-a; Metabase, s.d.-b; Docker Inc., s.d.-b).

### Infraestrutura e volume

O sistema completo corre num **único computador** com Docker: duas instâncias de PostgreSQL e o Metabase. As portas estão ligadas só ao próprio computador (`127.0.0.1`).

O volume de dados é compatível com esta infraestrutura:
- `visuelle_origem`: 9 tabelas, cerca de 863 MB;
- `visuelle_dw`: 39 tabelas e 7 vistas, cerca de 1,8 GB; o maior facto tem cerca de 3,15 milhões de linhas.

Tempos medidos no projeto:
- carga inicial dos factos internos: cerca de 1 min 40 s;
- bateria rápida de testes no computador do grupo: 201 testes aprovados em 20 min 38 s;
- testes com todo o histórico: entre 6 e 10 minutos, consoante a execução.

Estes números indicam que o volume do Visuelle 2.0 não exige infraestrutura distribuída. Não permitem extrapolar o desempenho para o volume total de vendas de uma retalhista, porque os talões cobrem só os clientes fidelizados.

### Disponibilidade dos dados

**Tabela 2.2 — Necessidades de informação e disponibilidade nos dados**

| Necessidade | Disponível? | Consequência para o sistema |
|---|---|---|
| Vendas totais da empresa | **não**: os talões cobrem só clientes com cartão; o relatório de vendas é um subconjunto de pares produto × loja | as duas fontes são tratadas como medidas distintas e nunca somadas (RC7) |
| Preços e custos absolutos | **não**: preços normalizados; não há custos | sem análise financeira rigorosa (2.2) |
| Atributos das lojas (região, tipo) | **não** | sem análise por loja ou região |
| Atributos dos produtos | parcial: os ficheiros utilizados têm 5 577 produtos, dos quais 222 (que só aparecem nos talões) não têm atributos; restam 5 355 com atributos. Esta contagem vem dos ficheiros e não se confunde com os 5 355 produtos referidos no artigo (Capítulo 1) | produtos sem atributos ficam fora das análises por atributo |
| Sinal externo | sim, mas só 96 séries do Google Trends, até 16/12/2019, relativas e entregues como ficheiro | integrado como fonte distinta; sem valor preditivo demonstrado (Capítulo 7) |
| Dados recentes | não: o histórico útil termina em fevereiro de 2020 | a carga incremental é simulada sobre datas de referência |

### O que falta para produção

O protótipo demonstra a viabilidade técnica da cadeia completa: fontes, integração, *data warehouse*, modelos e dashboards. Não demonstra a operação contínua. Para produção faltariam, pelo menos (Capítulo 4):
- **ligação a sistemas reais:** a carga incremental é simulada sobre ficheiros históricos e não usa captura de alterações (CDC);
- **agendamento e notificação de falhas** (RO7);
- **monitorização do desempenho dos modelos e decisão de retreinos** (RM7);
- **cópias de segurança e servidor próprio para os metadados do Metabase** (RM8);
- **versionamento dos modelos treinados** (RM9);
- **recriação do sistema completo num ambiente isolado, incluindo o Metabase** (RM1, parcial). A cadeia de dados e análise já foi reproduzida de ponta a ponta a partir de bases vazias, no ambiente de desenvolvimento (Capítulo 8).

**Conclusão:** tecnicamente viável como protótipo. Em produção, é plausível com a mesma pilha tecnológica, mas depende dos pontos acima e de fontes reais da empresa.

## 2.2 Viabilidade económica

### Limites desta análise

Não é possível fazer uma análise custo-benefício quantitativa com os dados disponíveis:
- os preços estão normalizados e não há custos de produtos, de ruturas ou de excesso de stock (Capítulo 1);
- a empresa não foi contactada, por isso não se conhecem os seus custos de infraestrutura, de pessoal ou de processo.

Por isso, esta secção identifica as **categorias** de custo e de benefício, sem atribuir valores monetários.

### Custos

**Tabela 2.3 — Categorias de custo**

| Categoria | Protótipo | Produção (hipotética) |
|---|---|---|
| Licenças de software | sem custo de licença (Tabela 2.1) | a confirmar: as condições gratuitas do Docker Desktop dependem da dimensão da empresa; a edição comercial do Metabase é paga, se as funcionalidades da edição livre não chegarem |
| Infraestrutura | um computador do grupo | servidor ou serviço na nuvem, cópias de segurança e um ambiente de testes separado |
| Integração com sistemas reais | não aplicável | extração das bases da empresa e de uma fonte externa atualizada |
| Pessoas | esforço do grupo, com apoio de IA (Capítulo 3) | engenharia de dados, ciência de dados e BI (2.3) |
| Manutenção | não aplicável | operação semanal das cargas, monitorização e retreino dos modelos, evolução dos dashboards |
| Conformidade legal | não aplicável | trabalho jurídico e de proteção de dados (2.4) |

É plausível que, em produção, a parte mais importante do custo não venha das licenças de software, mas do trabalho de integração com os sistemas reais e de manutenção. Trata-se de uma apreciação qualitativa do grupo: nenhum destes custos foi estimado nem medido.

### Benefícios

Os benefícios esperados (2.5) são operacionais: reposições mais bem dirigidas, deteção mais cedo de produtos e atributos com procura forte ou fraca. O seu valor económico depende de grandezas que os dados não contêm, como margens e custos de rutura e de excesso de stock. Para os quantificar, a empresa teria de fornecer esses dados e de comparar decisões tomadas com e sem o sistema durante um período de teste.

**Conclusão:** o custo de software do protótipo é nulo e a pilha escolhida não obriga a licenças pagas. A viabilidade económica em produção não pode ser demonstrada com os dados disponíveis.

## 2.3 Viabilidade organizacional

### Perfis

Os sete perfis de utilização propostos estão descritos no Capítulo 4 (Tabela 4.3). Do ponto de vista da viabilidade, dividem-se em dois grupos:
- **Perfis técnicos** (engenheiro de dados, cientista de dados, analista de BI): necessários para operar e manter o sistema. No projeto foram desempenhados pelo grupo.
- **Perfis de negócio** (direção, gestor de categoria, planeamento e reposição, marketing e CRM): usam os dashboards só em leitura. No projeto não há utilizadores reais.

### Mudanças de processo propostas

A adoção do sistema implicaria um ciclo semanal:
1. carga das vendas da semana terminada;
2. atualização dos indicadores, alertas e previsões;
3. revisão dos alertas pelo gestor de categoria e pelo planeamento;
4. decisão humana sobre reposições e destaques.

O passo 3 é essencial. A precisão dos alertas de aceleração foi de 37,5% (Capítulo 7): a maior parte dos produtos sinalizados não acabou no top-10% real. Os alertas servem para priorizar a atenção, não para decidir automaticamente.

### Riscos organizacionais

- **Confiança nos resultados:** os ganhos foram medidos em origens de 2019, que não são uma validação independente (Capítulo 7). Uma adoção prudente começaria por um período em paralelo com o processo atual.
- **Interpretação das medidas:** talões, relatório de vendas e Google Trends medem coisas diferentes. Os dashboards mostram textos de validade (RC9), mas os utilizadores precisariam de formação.
- **Dependência de competências técnicas:** a operação exige conhecimentos de SQL, Python e modelação, que a empresa teria de ter ou contratar.

**Conclusão:** os perfis e o processo propostos são coerentes com o sistema construído. A viabilidade organizacional real não foi avaliada: as necessidades, os perfis e os processos foram inferidos dos dados e do enunciado, sem validação com a Nuna Lie.

## 2.4 Viabilidade legal e ética

Esta secção identifica as questões legais relevantes e o que o protótipo faz em relação a cada uma. **Não é um parecer jurídico.** O sistema **não é apresentado como conforme com o RGPD**.

### Natureza dos dados de clientes

Os talões contêm, por linha, um identificador de cliente, a loja, o produto e a data e hora da compra. Não contêm nome, contacto ou morada.

Skenderi et al. (2022) descrevem a identidade dos clientes como anonimizada. O projeto adota uma posição mais prudente e trata o identificador como **pseudonimizado**, não como anónimo:
- O RGPD (Regulamento (UE) 2016/679) define **pseudonimização** como o tratamento de dados pessoais de forma que deixem de poder ser atribuídos a um titular específico sem recorrer a informações suplementares, mantidas separadamente (artigo 4.º, n.º 5).
- O considerando 26 indica que os dados pseudonimizados que possam ser atribuídos a uma pessoa com recurso a informações suplementares devem ser considerados informação sobre uma pessoa singular identificável. Só os dados verdadeiramente anónimos ficam fora do regulamento.
- O identificador é **persistente**: liga todas as compras do mesmo cliente, com loja, data e hora. Não é possível verificar, a partir dos materiais disponíveis, se a empresa ou os autores conservam a correspondência com o cartão de fidelização.

Por isso, o tratamento dos talões deve ser considerado, por prudência, um tratamento de dados pessoais (artigo 4.º, n.º 1).

### Controlos implementados e propostos

**Tabela 2.4 — Questões de proteção de dados e estado no protótipo**

| Questão (RGPD) | Implementado no protótipo | Proposto para produção |
|---|---|---|
| Minimização dos dados (art. 5.º, n.º 1, al. c)) | o identificador não é enriquecido com outros dados; o cliente não tem dimensão própria (Capítulo 5) | rever se o identificador é necessário depois da agregação |
| Proteção de dados desde a conceção e por defeito (art. 25.º) | o papel `metabase_leitura` só tem `SELECT` em 14 objetos autorizados de `dw` (dimensões de data, atributo, produto e modelo; factos analíticos de tendência, previsão e interesse de pesquisa; vistas de avaliação e de BI); não acede às linhas individuais de talão (`fact_compra`) nem aos identificadores de cliente; os dashboards mostram só agregados | — |
| Segurança do tratamento (art. 32.º) | portas ligadas só ao próprio computador; papel de leitura no Metabase; partilha pública desligada | gestão de credenciais, cifra, controlo de acessos por perfil, registo de acessos |
| Licitude e limitação das finalidades (art. 5.º e 6.º) | **não determinado:** a base jurídica do tratamento não foi determinada nem documentada no projeto. A disponibilização pública dos dados e a finalidade académica não dispensam, por si, uma base jurídica para o tratamento de dados eventualmente pessoais | determinar e documentar a base jurídica e a finalidade |
| Limitação da conservação (art. 5.º, n.º 1, al. e)) | **não implementado** | política de retenção |
| Direitos dos titulares (art. 15.º a 17.º) | **não implementado** | procedimento para pedidos de acesso e de apagamento |

Isto corresponde ao estado **parcial** do requisito RC8 (Capítulo 4).

O sistema não toma decisões sobre pessoas. Os alertas e as previsões incidem sobre produtos e atributos, não sobre clientes, e não há perfis de clientes individuais.

### Licença e condições de acesso aos dados

- **Visuelle 2.0:** o artigo de Skenderi et al. (2022) indica a página de distribuição do conjunto de dados, mas não indica uma licença nem termos de utilização. A página oficial do conjunto de dados (Humatics Lab, s.d.) disponibiliza os dados mediante um formulário e pede a citação do artigo, mas não apresenta uma licença explícita. Os ficheiros usados no projeto foram obtidos através desse formulário oficial, e não de espelhos não oficiais (`data/sources/README.md`). O grupo não conseguiu verificar eventuais condições indicadas no próprio formulário. Por isso, não se afirma que os dados tenham uma licença aberta. O projeto usa os dados apenas para fins académicos, cita o artigo e não altera os ficheiros originais. Uma reutilização fora deste contexto, ou uma redistribuição, exigiria confirmar os termos com os autores.
- **Google Trends:** as séries vêm do próprio Visuelle 2.0. Não foram obtidas através de uma API nem recolhidas pelo projeto. Segundo a documentação do Google (Google, s.d.), os valores são calculados sobre uma amostra das pesquisas e normalizados numa escala de 0 a 100, relativa ao período e à região. São, por isso, índices relativos, não volumes de pesquisa. Em produção, a recolha regular destes dados teria de respeitar os termos de utilização do Google, que não foram analisados neste trabalho.

### Questões éticas

- **Transparência dos resultados:** os dashboards mostram a validade e as limitações ao lado dos resultados (RC9). O relatório distingue resultados demonstrados, exploratórios e hipotéticos.
- **Risco de confiança excessiva:** a precisão dos alertas e a falta de validação independente são mostradas, para evitar que os modelos sejam usados como se fossem certos.
- **Utilização de IA generativa:** declarada no Capítulo 3 (3.2).

**Conclusão:** o protótipo tem medidas técnicas que limitam o acesso e a exposição dos dados individuais: não há identificadores diretos, as linhas de talão e os identificadores de cliente não estão acessíveis ao Metabase e os dashboards mostram só agregados. A avaliação de conformidade jurídica ficou, no entanto, incompleta: a base jurídica não foi determinada, e a retenção, os direitos dos titulares e os termos de utilização dos dados não foram tratados. Estas questões teriam de ser resolvidas antes de qualquer utilização em produção.

## 2.5 Ganhos esperados e ganhos demonstrados

Os ganhos operacionais esperados resultam dos requisitos de suporte à decisão (Capítulo 4). Só alguns foram medidos, e apenas sobre dados históricos.

**Tabela 2.5 — Ganhos esperados e evidência disponível**

| Ganho esperado (RSD) | Evidência no protótipo | Estado |
|---|---|---|
| Identificar cedo os produtos com procura forte (RSD2) | M2 com talões dos primeiros 14 dias: WAPE 0,482 → 0,412 face ao M0; precisão no top-10% 0,39 → 0,53; alertas com precisão de 37,5% e cobertura de 65,8% | **medido**, em origens de 2019, que não são validação independente |
| Prever a procura de curto prazo por atributo (RSD3) | momentum dos talões melhora o sazonal ingénuo a 1 semana (categoria +12%, cor +6%, tecido +5%; no tecido o intervalo toca o 0) | **medido**, só nas origens de 2019; a 4 e 8 semanas só se mantém na categoria |
| Detetar subidas e quedas anómalas por atributo (RSD1) | 192 alertas em 3 775 semanas (5,1%); março de 2020 sinalizado como queda anómala | **descrito**: a utilidade dos alertas para decisões não foi avaliada |
| Usar o interesse de pesquisa para antecipar a procura (RSD5) | sem ganho consistente na deteção nem na previsão | **não demonstrado**: o Google Trends fica só descritivo |
| Escolher modelos com base em evidência (RSD4) e confiar nos dados (RSD6) | avaliação emparelhada com intervalos de confiança; regras de qualidade, reconciliação e controlo de execuções | **implementado** como funcionalidade; o efeito nas decisões não foi medido |
| Reduzir ruturas e excesso de stock; melhorar margens | nenhuma: não há custos nem preços absolutos, nem decisões reais | **hipotético** |

Os ganhos medidos são ganhos de **exatidão estatística** sobre dados históricos. Não são ganhos operacionais nem financeiros demonstrados. Passar de uns aos outros exigiria um teste com decisões reais da empresa.

## 2.6 Síntese

**Tabela 2.6 — Síntese da viabilidade**

| Dimensão | Protótipo académico | Condição para produção |
|---|---|---|
| Técnica | viável e demonstrada: cadeia completa a funcionar, 201 testes aprovados | ligação a fontes reais; agendamento, monitorização, cópias de segurança (RO7, RM7, RM8, RM9) |
| Económica | custo de licenças nulo | dados de custos e margens; teste com decisões reais |
| Organizacional | perfis e processos propostos, coerentes com o sistema | validação com a empresa; formação; período em paralelo |
| Legal e ética | medidas técnicas de limitação de acesso implementadas; avaliação jurídica incompleta; RC8 parcial | base jurídica, retenção, direitos dos titulares; termos de utilização dos dados |
| Ganhos | ganhos de exatidão medidos em 2019, não independentes | validação em dados novos e medição do efeito nas decisões |

O protótipo é viável como demonstração académica. A adoção em produção pela Nuna Lie é plausível, mas não está demonstrada: depende de condições que este trabalho identifica e não pode verificar.

---

### Referências usadas neste capítulo (para a bibliografia)

- Skenderi, G., Joppi, C., Denitto, M., Scarpa, B., & Cristani, M. (2022). *The multi-modal universe of fast-fashion: the Visuelle 2.0 benchmark*. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW), pp. 2241–2246. https://openaccess.thecvf.com/content/CVPR2022W/CVFAD/papers/Skenderi_The_Multi-Modal_Universe_of_Fast-Fashion_The_Visuelle_2.0_Benchmark_CVPRW_2022_paper.pdf
- Regulamento (UE) 2016/679 do Parlamento Europeu e do Conselho, de 27 de abril de 2016 (Regulamento Geral sobre a Proteção de Dados). *Jornal Oficial da União Europeia*, L 119, 4.5.2016. https://eur-lex.europa.eu/legal-content/PT/TXT/?uri=CELEX:32016R0679 (texto oficial em português; artigos 4.º, 5.º, 6.º, 15.º a 17.º, 25.º e 32.º; considerando 26).
- Google (s.d.). *Perguntas frequentes sobre os dados do Google Trends*. Ajuda do Google Trends. https://support.google.com/trends/answer/4365533 (consultado a 31/10/2026).
- Metabase (s.d.). *Metabase licensing*. https://www.metabase.com/license (consultado a 31/10/2026).
- Docker Inc. (s.d.). *Docker Desktop license agreement*. https://docs.docker.com/subscription-billing/desktop-license/ (consultado a 31/10/2026).
- PostgreSQL Global Development Group (s.d.). *License*. https://www.postgresql.org/about/licence/
- Humatics Lab (s.d.). *Visuelle 2.0*. https://humaticslab.github.io/forecasting/visuelle (consultado pelo grupo a 31/10/2026).

**Fontes internas:**
- Capítulos 1, 3, 4 (Tabelas 4.3 a 4.7), 5 e 7 deste relatório;
- `requirements.txt` e metadados dos pacotes instalados (licenças das bibliotecas);
- `docker/docker-compose.yml` (versões e portas);
- `docs/registo_progresso.md` (tempos e resultados dos testes).
