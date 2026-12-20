# Enquadramento de big data: os 5 V, o que é real e o que é emulado

> Base para o cap. 1 do relatório (achado C1-01 da auditoria; decisão D-02). Números medidos a 2026-11-10 na origem, no DW principal e na base de demonstração, salvo indicação. O tamanho do DW, os tempos dos micro-lotes e os resultados da deteção são os da execução final de 2026-12-10, com as correções da auditoria final. O enunciado pede um retalho especializado «em cenário de big data», com «grandes volumes» e «diversidade e volatilidade» dos dados.

## Resumo

O volume do Visuelle 2.0 é real mas moderado: cabe numa máquina. Por isso, o enquadramento assenta em três pontos:
- **variedade:** dados estruturados, semiestruturados e séries externas, em dois sistemas de base de dados;
- **veracidade:** regras de qualidade e quarentena;
- **valor:** nos cortes de 2019, a deteção precoce poupa 14 dias de vendas.

A velocidade é emulada e medida em micro-lotes semanais.

## Os 5 V

| V | O que é real | O que é emulado ou fica fora | Evidência |
|---|---|---|---|
| **Volume** | **Origem:** 863 MB, com 3 184 162 linhas de talões, 949 766 reposições, 1 282 200 linhas do relatório de vendas e outras tantas de descontos; 5 577 produtos, 129 lojas e 665 285 clientes. **DW principal:** 2,6 GB a 2026-12-10, dos quais 1,4 GB na camada `raw` (2,3 GB e 1,2 GB a 2026-11-10; a diferença é a 2.ª extração das reviews e as tabelas da robustez). **Reviews:** 1 276 674, de 448 080 produtos, no MongoDB. **Google Trends:** 220 semanas × 96 termos. | O volume não é de *terabytes*: o crescimento a 10× e a 100× fica estimado («Escala», abaixo), não demonstrado. | `docs/fase1_origem.md`; `docs/fase9_reviews.md`; contagens de 2026-11-10 |
| **Velocidade** | **Incrementos reais:** cada carga traz só a janela entre o *watermark* e a data de referência. **Micro-lote de uma semana de negócio:** lê 62 a 67 mil linhas nas fontes de factos (cerca de 23 mil talões) e demorou 52 a 53 s com as tendências e 232 s com a deteção, na execução final de 2026-12-10. O ETL, sozinho, demorou 13 a 14 s. | **O fluxo é emulado:** a data de referência avança semana a semana, e não há *streaming* nem CDC. **CDC com Debezium e Kafka:** descrito como evolução para produção. | `docs/fase10_microlotes.md` §4; ADR-0005 |
| **Variedade** | **Estruturados:** 4 CSV internos com esquema fixo. **Série temporal externa:** Google Trends, num CSV largo convertido para longo. **Semiestruturados:** reviews em JSONL, com campos aninhados e variáveis, num sistema documental (MongoDB). **Dois modelos de dados:** relacional (PostgreSQL) e documental (MongoDB). | **Texto das reviews:** guardado no MongoDB, mas não analisado. **Imagens do Visuelle:** fora do âmbito (D-01b). | ADR-0004; ADR-0019; P-02 em `docs/ideias.md` |
| **Veracidade** | **Quarentena:** 13 regras de qualidade (Q01–Q13), com 14 631 registos no DW principal. Os maiores grupos são 11 013 reviews repetidas (Q11), 3 381 unidades negativas no relatório (Q01) e 222 produtos sem atributos (Q07). **Clientes anómalos:** 3, por lista fechada. **Ligação das reviews por atributo:** 96 % de precisão [90,2; 98,4] numa amostra de 100. **Regras anti-fuga testadas:** a base de demonstração, só com dados até 2019-10-28, reproduz exatamente as previsões do DW principal. | **Ligação por atributo:** é um pressuposto documentado. As reviews são opinião online, não procura da empresa. | ADR-0013; ADR-0009; `docs/fase9_reviews.md` §9.2; `docs/fase10_microlotes.md` §4 |
| **Valor** | **Deteção precoce:** ao dia 14, nos cortes de 2019, o M2 ordena os produtos como a regra sem modelo depois de mais 14 dias de vendas. Os alertas acertam 33,1 % no top-10 %, contra 10 % ao acaso. **Previsão:** a 1 semana, o *momentum* dos talões melhora o MAE da categoria em 12 % face ao sazonal ingénuo. **Alertas por atributo:** persistem 3,7 a 4 vezes mais do que a taxa de base. | **Resultados negativos, com o mesmo destaque:** o Google Trends e as reviews não melhoram a previsão. Nos cortes de 2018, nunca usados no desenho, a regra sem modelo fica à frente do M2 no top-10 % (H2 refutada). **Sem efeito no negócio medido:** não há dados de margens nem de decisões tomadas. | ADR-0010; `docs/fase5_analise.md` §7.5 e §7.7; `docs/fase6_previsao.md` |

## Escala (medida ao volume atual e na semana de pico; a 10× e a 100×, estimada, não demonstrada)

| Componente | Carga hoje (medida) | Primeiro limite | Mitigação |
|---|---|---|---|
| Carga inicial dos factos internos | pico de 1 596 MB num só processo Python com os 3,15 M talões (P-19, 18/12/2026), linear nas linhas: 477 MB por milhão de talões; não comparável com os 1 439 MB de 08/11/2026 (soma amostrada de vários processos) | a reta chega a 8 GB com ≈ 17 M talões e a 16 GB com ≈ 34 M (extrapolação linear, não medida) | carga inicial a uma referência antiga e depois incrementos (equivalência testada; na P-19, 15 incrementos chegam aos mesmos 3 150 684 talões) |
| ETL incremental (semana) | 13–14 s para 62–67 mil linhas (10/12/2026); na semana de pico (49 475 talões, 2,2 vezes uma semana normal), os talões passaram de 5,0 para 8,2 s, aproximadamente proporcional (P-19, 18/12/2026) | nenhum próximo: ≈ 28 s a 10×, ≈ 2,8 min a 100× (limite inferior: no incremental, os talões custam 0,065 s por mil linhas; na carga em massa, 0,030) | a 100×, extração por blocos, como nas reviews |
| Análise (por lote) | tendências 24 s, deteção 178 s; reconstrói o painel (4 521 954 linhas) e a deteção lê 2 743 737 linhas para o pandas | o primeiro a pesar: relê todo o histórico em cada lote | variáveis D1–14 agregadas no DW; painel incremental |
| Armazenamento | DW 2,6 GB, 1,4 GB na `raw` | ≈ 26 GB de DW a 10×: num servidor | conservação da `raw` (P-03) com partição mensal (pela retenção, não pela velocidade) |
| Processamento distribuído | um só nó | só quando o conjunto de trabalho, já agregado no motor, excede um nó | agregar no motor → armazenamento colunar → só depois distribuir |

Fonte: relatório, §1.4, tabela «Caminho de escala»; `docs/auditoria/2026-12-14-excelencia/e16_escala.py`; P-19 (`docs/auditoria/2026-12-14-excelencia/resultados_escala.md`).

## Frase para a defesa

«O nosso volume cabe num portátil, e dizemo-lo. O desafio de big data que tratámos é a variedade e a veracidade. Juntamos tabelas relacionais, séries externas e documentos JSON em dois sistemas de base de dados, com regras de qualidade e quarentena. A velocidade é emulada e medida: uma semana de negócio entra em menos de um minuto. O valor também foi medido: nos cortes de 2019, a deteção precoce poupa 14 dias de vendas; nos de 2018, a vantagem no top-10 % não se repete, e também o dizemos.»
