# Enquadramento de big data: os 5 V, o que é real e o que é emulado

> Base para o cap. 1 do relatório (achado C1-01 da auditoria; decisão D-02). Números medidos a 2026-11-10 na origem, no DW principal e na base de demonstração, salvo indicação. O enunciado pede um retalho especializado «em cenário de big data», com «grandes volumes» e «diversidade e volatilidade» dos dados.

## Resumo

O volume do Visuelle 2.0 é real mas moderado: cabe numa máquina. Por isso, o enquadramento assenta em três pontos:
- **variedade:** dados estruturados, semiestruturados e séries externas, em dois sistemas de base de dados;
- **veracidade:** regras de qualidade e quarentena;
- **valor:** a deteção precoce poupa 17 dias de vendas.

A velocidade é emulada e medida em micro-lotes semanais.

## Os 5 V

| V | O que é real | O que é emulado ou fica fora | Evidência |
|---|---|---|---|
| **Volume** | **Origem:** 863 MB, com 3 184 162 linhas de talões, 949 766 reposições, 1 282 200 linhas do relatório de vendas e outras tantas de descontos; 5 577 produtos, 129 lojas e 665 285 clientes. **DW principal:** 2,3 GB, dos quais 1,2 GB na camada `raw`. **Reviews:** 1 276 674, de 448 080 produtos, no MongoDB. **Google Trends:** 220 semanas × 96 termos. | O volume não é de *terabytes*: o crescimento a 10× e a 100× fica descrito («Escala», abaixo), não demonstrado. | `docs/fase1_origem.md`; `docs/fase9_reviews.md`; contagens de 2026-11-10 |
| **Velocidade** | **Incrementos reais:** cada carga traz só a janela entre o *watermark* e a data de referência. **Micro-lote de uma semana de negócio:** lê 62 a 67 mil linhas nas fontes de factos (cerca de 23 mil talões) e demora 92 a 94 s com as tendências e 182 s com a deteção. O ETL, sozinho, demora 17 a 28 s. | **O fluxo é emulado:** a data de referência avança semana a semana, e não há *streaming* nem CDC. **CDC com Debezium e Kafka:** descrito como evolução para produção. | `docs/fase10_microlotes.md` §4; ADR-0005 |
| **Variedade** | **Estruturados:** 4 CSV internos com esquema fixo. **Série temporal externa:** Google Trends, num CSV largo convertido para longo. **Semiestruturados:** reviews em JSONL, com campos aninhados e variáveis, num sistema documental (MongoDB). **Dois modelos de dados:** relacional (PostgreSQL) e documental (MongoDB). | **Texto das reviews:** guardado no MongoDB, mas não analisado. **Imagens do Visuelle:** fora do âmbito (D-01b). | ADR-0004; ADR-0019; P-02 em `docs/ideias.md` |
| **Veracidade** | **Quarentena:** 13 regras de qualidade (Q01–Q13), com 14 631 registos no DW principal. Os maiores grupos são 11 013 reviews repetidas (Q11), 3 381 unidades negativas no relatório (Q01) e 222 produtos sem atributos (Q07). **Clientes anómalos:** 3, por lista fechada. **Ligação das reviews por atributo:** 96 % de precisão [90,2; 98,4] numa amostra de 100. **Regras anti-fuga testadas:** a base de demonstração, só com dados até 2019-10-28, reproduz exatamente as previsões do DW principal. | **Ligação por atributo:** é um pressuposto documentado. As reviews são opinião online, não procura da empresa. | ADR-0013; ADR-0009; `docs/fase9_reviews.md` §9.2; `docs/fase10_microlotes.md` §4 |
| **Valor** | **Deteção precoce:** ao dia 14, o M2 ordena os produtos como a regra sem modelo depois de mais 17 dias de vendas. Os alertas acertam 37,5 % no top-10 %, contra 10 % ao acaso. **Previsão:** a 1 semana, o *momentum* dos talões melhora o MAE da categoria em 12 % face ao sazonal ingénuo. **Alertas por atributo:** persistem 3,7 a 4 vezes mais do que a taxa de base. | **Resultados negativos, com o mesmo destaque:** o Google Trends e as reviews não melhoram a previsão. **Sem efeito no negócio medido:** não há dados de margens nem de decisões tomadas. | ADR-0010; `docs/fase5_analise.md` §7.5; `docs/fase6_previsao.md` |

## Escala (descrita, não medida)

| Escala | O que mudaria |
|---|---|
| **10× (≈ 30 M de linhas de talões)** | Partição mensal de `fact_compra` e da `raw`. Política de retenção para a `raw`, que hoje guarda cada incremento (achado D-02 da auditoria). A análise passaria a agregar em SQL antes do pandas. O ETL já usa `COPY` e uma transação por fonte. |
| **100×** | Processamento distribuído (por exemplo, Spark) sobre armazenamento de objetos. CDC com Debezium e Kafka para a chegada contínua. O modelo dimensional e as regras de qualidade não mudam. |

## Frase para a defesa

«O nosso volume cabe num portátil, e dizemo-lo. O desafio de big data que tratámos é a variedade e a veracidade. Juntamos tabelas relacionais, séries externas e documentos JSON em dois sistemas de base de dados, com regras de qualidade e quarentena. A velocidade é emulada e medida: uma semana de negócio entra em minuto e meio. O valor também foi medido: a deteção precoce poupa 17 dias de vendas.»
