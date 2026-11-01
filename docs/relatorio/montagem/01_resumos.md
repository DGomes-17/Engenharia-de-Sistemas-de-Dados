# Resumo {.unnumbered .sem-numero}

Este trabalho concebe, implementa e avalia um sistema de dados para a deteção precoce de tendências e a previsão da procura numa retalhista de moda rápida, a Nuna Lie. O caso é académico e assenta no conjunto de dados público Visuelle 2.0; a empresa não foi contactada.

**Sistema construído:**
- uma base de origem que simula o sistema operacional, a partir de quatro ficheiros internos;
- um *data warehouse* dimensional em camadas, alimentado por uma carga incremental simulada com regras de qualidade e quarentena;
- o Google Trends como fonte externa de natureza distinta;
- uma camada analítica com indicadores de tendência, deteção de anomalias, deteção precoce por produto e previsão por categoria, cor e tecido;
- seis dashboards no Metabase, com acesso só de leitura.

**Resultados:**
- As compras dos clientes fidelizados nos primeiros 14 dias melhoram a deteção dos produtos com procura forte (WAPE de 0,482 para 0,412).
- O momentum recente melhora a previsão a uma semana.
- O Google Trends e o ETS não acrescentaram valor.
- Estes ganhos foram medidos em origens de 2019 usadas na análise exploratória: **não são uma validação independente**. No único período posterior disponível, curto, o momentum foi desfavorável.

**Validação do sistema.** A cadeia de dados foi reconciliada e auditada internamente, e foi reproduzida de raiz a partir de bases vazias. O Metabase não foi recriado num ambiente isolado.

O desenvolvimento recorreu de forma substancial a IA generativa (Capítulo 3).

**Palavras-chave:** deteção precoce de tendências; previsão da procura; *data warehouse*; ETL; moda rápida; Visuelle 2.0; Google Trends.

# Abstract {.unnumbered .sem-numero}

This work designs, implements and evaluates a data system for early trend detection and demand forecasting at a fast-fashion retailer, Nuna Lie. It is an academic case based on the public Visuelle 2.0 dataset; the company was not contacted.

**The system:**
- a source database that simulates the operational system, built from four internal files;
- a layered dimensional data warehouse, fed by a simulated incremental load with quality rules and quarantine;
- Google Trends as an external source of a different nature;
- an analytical layer with trend indicators, anomaly detection, product-level early detection and forecasting by category, colour and fabric;
- six read-only Metabase dashboards.

**Results:**
- Loyalty-card purchases in a product's first 14 days consistently improve the detection of high-demand products (WAPE from 0.482 to 0.412).
- Recent momentum improves one-week-ahead forecasts.
- Google Trends and ETS added no value.
- These gains were measured on 2019 forecast origins also used in the exploratory analysis, so **they are not an independent validation**. In the only later period available, which is short, momentum performed worse than the seasonal naïve baseline.

**System validation.** The data pipeline was reconciled and internally audited, and it was rebuilt from empty databases. The Metabase instance was not recreated in an isolated environment.

Generative AI was used substantially during development (Chapter 3).

**Keywords:** early trend detection; demand forecasting; data warehouse; ETL; fast fashion; Visuelle 2.0; Google Trends.
