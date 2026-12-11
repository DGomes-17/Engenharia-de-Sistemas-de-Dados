// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/montagem/01_resumos.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
#import "../zaza.typ": *

#heading(level: 1, numbering: none, outlined: false)[Abstract]
This work designs, implements and evaluates a data system for early trend detection and demand forecasting at a fast-fashion retailer, Nuna Lie. It is an academic case based on the public Visuelle 2.0 dataset; the company was not contacted.

#strong[The system:]

- a source database that simulates the operational system, built from four internal files;
- a layered dimensional data warehouse, fed by a simulated incremental load with quality rules and quarantine;
- Google Trends as an external source of a different nature;
- an analytical layer with trend indicators, anomaly detection, product-level early detection and forecasting by category, colour and fabric;
- six read-only Metabase dashboards.

#strong[Results:]

- Loyalty-card purchases in a product\'s first 14 days consistently improve the detection of high-demand products (WAPE from 0.482 to 0.412).
- Recent momentum improves one-week-ahead forecasts.
- Google Trends and ETS added no value.
- These gains were measured on 2019 forecast origins also used in the exploratory analysis, so #strong[they are not an independent validation]. In the only later period available, which is short, momentum performed worse than the seasonal naïve baseline.

#strong[System validation.] The data pipeline was reconciled and internally audited, and it was rebuilt from empty databases. The Metabase instance was not recreated in an isolated environment.

Generative AI was used substantially during development (Chapter 3).

#strong[Keywords:] early trend detection; demand forecasting; data warehouse; ETL; fast fashion; Visuelle 2.0; Google Trends.
