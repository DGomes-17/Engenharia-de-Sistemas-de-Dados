# 1. Introdução

> **Aprovado pelo grupo** (31/10/2026).

## 1.1 Contexto

No retalho de moda de ciclo rápido (*fast fashion*), as coleções renovam-se várias vezes por estação. Grande parte dos produtos à venda é nova e não tem histórico de vendas próprio. As decisões sobre quanto repor, que produtos reforçar e que atributos (categorias, cores, tecidos) privilegiar têm de ser tomadas cedo, com pouca informação, e um erro traduz-se em ruturas ou em excesso de stock. Skenderi et al. (2022) descrevem este problema como a previsão da procura de produtos novos a partir de uma observação curta do início das vendas.

Neste contexto, dois tipos de informação podem ajudar:
- **Sinais precoces internos:** as primeiras semanas de vendas de um produto, ou a evolução recente da procura de um atributo.
- **Sinais externos:** por exemplo, o interesse de pesquisa na Internet, que poderia antecipar a procura.

Este trabalho constrói um sistema de dados que integra as duas fontes e avalia, com dados reais, se esses sinais ajudam de facto a detetar tendências e a prever a procura.

## 1.2 Caso de estudo: a Nuna Lie e o Visuelle 2.0

### A empresa

O caso de estudo é a **Nuna Lie**, que Skenderi et al. (2022) descrevem como uma retalhista italiana de *fast fashion*. A empresa não foi contactada: o trabalho é um **cenário académico** construído sobre um conjunto de dados público. As necessidades, os perfis e os requisitos descritos neste relatório foram inferidos a partir dos dados e do enunciado. Não foram confirmados pela empresa (Capítulo 4).

### O conjunto de dados

O **Visuelle 2.0** foi publicado por Skenderi et al. (2022) como referência (*benchmark*) para a previsão de vendas de produtos de moda. Contém dados reais da Nuna Lie das estações de 2017 a 2019:
- vendas semanais;
- reposições;
- preços e descontos normalizados;
- compras de clientes com cartão de fidelização;
- séries do Google Trends para os atributos dos produtos;
- imagens dos produtos;
- dados meteorológicos.

O artigo propõe, entre outras, uma tarefa de previsão das vendas de um produto novo a partir das suas primeiras semanas. A deteção precoce deste trabalho (Capítulo 7) segue a mesma ideia, mas com fontes e regras de disponibilidade próprias.

Este trabalho usa **cinco ficheiros** do conjunto (Tabela 5.1, Capítulo 5):
- quatro representam o sistema operacional da empresa: talões de clientes fidelizados, relatório de vendas, preços e descontos, reposições;
- o quinto, com as séries do Google Trends, faz o papel da fonte externa de natureza distinta. Este ficheiro faz parte do próprio Visuelle 2.0. As séries não foram obtidas pelo projeto através de uma API nem recolhidas em tempo real.

Ficaram fora do sistema:
- as imagens (D9);
- os ficheiros de treino e teste do *benchmark*;
- os dados meteorológicos. Foram testados na análise exploratória sem ganho e não foram integrados (D10).

**Ordem de grandeza dos dados.** O artigo descreve 5 355 produtos, 110 lojas e seis estações, de 2017 a 2019 (Skenderi et al., 2022). As contagens feitas pelo projeto nos ficheiros utilizados (Capítulo 5) são:
- 5 577 produtos e 129 lojas;
- cerca de 3,2 milhões de linhas de talão, de dezembro de 2016 a junho de 2021;
- cerca de 950 mil reposições semanais;
- 106 850 pares produto × loja no relatório de vendas;
- 96 séries semanais do Google Trends, de outubro de 2015 a dezembro de 2019.

Nos ficheiros, os números do artigo coincidem com os do relatório de vendas: 110 lojas e 5 355 produtos com atributos. As 129 lojas e os 5 577 produtos resultam da união com os talões, que incluem mais 19 lojas e 222 produtos sem atributos.

Há duas características dos dados que condicionam todo o trabalho:
1. **Nenhuma fonte representa o total de vendas.** Os talões cobrem só os clientes com cartão. O relatório de vendas é um subconjunto selecionado de pares produto × loja.
2. **Não há valores monetários absolutos.** Os preços estão normalizados, por isso os dados não permitem calcular com rigor receitas, margens ou benefícios financeiros.

## 1.3 Motivação e problema

O problema proposto tem duas partes:
1. **Deteção precoce de tendências.** Identificar cedo que produtos e que atributos estão a ganhar ou a perder procura, incluindo situações fora do normal.
2. **Previsão da procura.** Prever a procura de curto prazo por atributo (a 1, 4 e 8 semanas) e o resto do ciclo de vida de cada produto a partir das suas primeiras semanas.

Para isso, é preciso integrar fontes heterogéneas:
- **na origem:** sistema interno e fornecedor externo;
- **no canal:** base de dados e ficheiro;
- **no grão:** linha de talão, semana do ciclo de vida, semana ISO, termo × semana;
- **na semântica:** unidades vendidas, unidades repostas, índice relativo de pesquisa.

Também é preciso garantir que nenhum modelo usa informação que ainda não existia no momento da previsão.

**A análise exploratória deu motivação concreta ao desenho.** Feita antes da implementação (`notebooks/analise_exploratoria/`), mostrou que:
- os talões dos primeiros 14 dias melhoram a previsão do resto do ciclo de vida de um produto;
- o momentum recente dos talões melhora uma previsão sazonal ingénua a curto prazo;
- o Google Trends não mostrou efeito, nem nos testes placebo nem como variável de previsão.

Estes resultados exploratórios, obtidos sobretudo com dados de 2019, orientaram escolhas do desenho. Por isso, a avaliação dos modelos nesse mesmo período não é uma validação independente (Capítulo 7). O sistema foi desenhado para verificar estes resultados de forma reprodutível, sem informação futura. O Google Trends foi mantido como hipótese a testar, não como sinal assumido.

## 1.4 Objetivos

**Objetivo geral.** Conceber, implementar e avaliar um sistema de dados que integre fontes heterogéneas da Nuna Lie e uma fonte externa, e que apoie a deteção precoce de tendências e a previsão da procura, com resultados verificáveis e limitações declaradas.

**Objetivos específicos:**

**Tabela 1.1 — Objetivos específicos**

| ID | Objetivo | Capítulo |
|---|---|---|
| O1 | Modelar um sistema operacional simulado a partir dos ficheiros internos, sem os alterar | 5 |
| O2 | Construir um *data warehouse* dimensional em camadas, que separe sem ambiguidade fontes e níveis de análise | 5 |
| O3 | Implementar um processo de integração com carga incremental simulada, regras de qualidade e controlo de execuções | 6 |
| O4 | Integrar o Google Trends como fonte de natureza distinta, preservando a diferença entre ausência de dado e valor zero (o −1 do ficheiro passa a `NULL`; o 0 continua a ser um valor válido) | 6 |
| O5 | Calcular indicadores de tendência (intensidade, crescimento, momentum, aceleração) e detetar situações extraordinárias | 7 |
| O6 | Desenvolver e avaliar modelos de deteção precoce por produto e de previsão por atributo, com regras explícitas contra a fuga de informação | 7 |
| O7 | Disponibilizar a informação em dashboards ligados a requisitos de suporte à decisão, com acesso só de leitura | 7 |
| O8 | Validar o sistema com testes de aceitação por fase e documentar as decisões e as limitações | 3, 8, 9 |

Os critérios mensuráveis destes objetivos e o seu estado estão no Capítulo 3 (3.6).

## 1.5 Âmbito

**Incluído:**
- os cinco ficheiros referidos em 1.2;
- o período até à data de referência **24 de fevereiro de 2020**, antes do efeito da pandemia de COVID-19. Os dados de março de 2020 foram usados só num teste separado do indicador de anomalias (Capítulo 7);
- dados estruturados: o Google Trends cumpre o requisito de fonte de natureza distinta pela origem, pelo canal, pelo grão e pela semântica, não pelo formato.

**Excluído:**
- **valores em euros, margens e custos:** os preços estão normalizados e não há custos;
- **análises por loja ou região:** as lojas não têm atributos;
- **imagens, meteorologia e dados não estruturados;**
- **carga em tempo real e captura de alterações (CDC):** a carga incremental é simulada sobre dados históricos (Capítulo 6);
- **funcionamento em produção:** o agendamento, a monitorização dos modelos e as cópias de segurança ficam como propostas (Capítulo 4).

O desenvolvimento recorreu de forma substancial a ferramentas de IA generativa. Essa utilização e o papel do grupo estão descritos no Capítulo 3 (3.2).

## 1.6 Estrutura do relatório

O relatório segue os pontos do enunciado (Universidade do Minho, 2026a):
- **Capítulo 2:** viabilidade técnica, económica, organizacional e legal, e ganhos esperados.
- **Capítulo 3:** planeamento, metodologia, cronograma, arquitetura global e processos.
- **Capítulo 4:** levantamento de requisitos, perfis de utilização e áreas operacionais.
- **Capítulo 5:** sistemas de dados: fontes, base de origem e *data warehouse*.
- **Capítulo 6:** sistema de integração de dados.
- **Capítulo 7:** sistema de visualização e análise, com os modelos e a sua avaliação.
- **Capítulo 8:** construção, validação e justificação das ferramentas.
- **Capítulo 9:** análise crítica e propostas de melhoria.
- **Capítulo 10:** conclusão.

Seguem-se as referências e nove anexos:
- A: dicionário de dados;
- B: mapeamentos fonte-destino;
- C: regras de qualidade;
- D: diagramas BPMN;
- E: testes de aceitação;
- F: auditoria e validação de ponta a ponta;
- G: resultados completos;
- H: guia de instalação;
- I: inventário de scripts e consultas.

---

### Referências usadas neste capítulo (para a bibliografia)

- Skenderi, G., Joppi, C., Denitto, M., Scarpa, B., & Cristani, M. (2022). *The multi-modal universe of fast-fashion: the Visuelle 2.0 benchmark*. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW), pp. 2241–2246. https://openaccess.thecvf.com/content/CVPR2022W/CVFAD/papers/Skenderi_The_Multi-Modal_Universe_of_Fast-Fashion_The_Visuelle_2.0_Benchmark_CVPRW_2022_paper.pdf
- Universidade do Minho, Mestrado em Inteligência Artificial (2026). *Engenharia de Sistemas de Dados: enunciado do trabalho prático 2026/27*.

**Fontes internas:**
- `docs/contexto_novo_chat.md` §3 e Capítulo 5 (contagens dos ficheiros);
- `docs/decisoes.md` (D1–D10);
- `notebooks/analise_exploratoria/README.md` e `docs/registo_progresso.md` §3 (análise exploratória).
