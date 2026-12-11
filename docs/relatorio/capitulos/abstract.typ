// Gerado uma vez por src/utils/relatorio_conversao.py a partir de docs/relatorio/montagem/01_resumos.md (ADR-0022).
// A partir da conversão, a fonte é este ficheiro: edita-se aqui, não no Markdown.
// Reescrito a 11/12/2026 como versão fiel do Resumo (main.typ), para o sistema entregue (MB-01, REL1-15, REL2-17, LING-08).
#import "../zaza.typ": *

#heading(level: 1, numbering: none, outlined: false)[Abstract]
This report documents the design, implementation and evaluation of a data system for early trend detection and demand forecasting at #emph[ZAZA], an idealised fast-fashion retailer that uses the real data of the Italian chain Nuna Lie (the Visuelle 2.0 dataset). The goal is to anticipate which products and which fashion attributes (category, colour and fabric) will have strong demand, to support purchasing, replenishment and marketing decisions. The scenario is framed by the five Vs of #emph[big data]: variety and veracity are real; volume is real but moderate, and fits on one computer; velocity is emulated with weekly micro-batches.

The system integrates structured, semi-structured and external sources. A PostgreSQL relational database simulates the company's operational system, with receipts, the sales report, discounts and replenishments. Google Trends series measure online search interest. About 1.28 million Amazon customer reviews of fashion products, stored as JSON documents, are kept in a MongoDB document database. A Python extract, transform and load process, incremental by reference date, with data quality rules, quarantine and rules against the use of future information, populates a star-schema data warehouse designed with the Kimball approach. The analytical layer computes growth, acceleration and extraordinary-event indicators, identifies on the 14th day of sales the products with strong demand, and forecasts demand by attribute 1, 4 and 8 weeks ahead. Results reach users through seven read-only Metabase dashboards, with one account per user profile; an eighth dashboard follows the micro-batches in a separate demonstration database. The four services run with Docker Compose on a single computer.

In the final run, purchases by loyalty-card customers in the first 14 days improve the detection of products with strong demand: WAPE falls from 0.490, with launch information only, to 0.426 in the 2019 cut-offs, and the advantage holds on average over four 2018 cut-offs that were not used to choose the design (from 0.509 to 0.434). Recent momentum improves the one-week-ahead forecast. Negative results are reported with the same prominence: Google Trends brought no consistent gain and customer reviews did not improve the forecast; in 2018, to select the top 10% of products, the model did not beat a simple rule without a model (precision of 0.456 against 0.506; hypothesis H2 was refuted); and, in the 2019 cut-offs, only one in three alerts hit the top 10% (33.1%, against 10% by chance). The 2019 gains are not an independent validation, and the 2018 ones are only partly so.

The system was validated with 401 automated tests, read-only verifiers for each phase and reproductions from the scripts, one of them including Metabase, in an isolated environment. Development made substantial use of generative artificial intelligence, as declared in Chapter 3.

#v(1em)
#strong[Application Area:] Data Engineering, #emph[Business Intelligence] and Retail Demand Forecasting.

#strong[Keywords:] Early Trend Detection, Demand Forecasting, #emph[Big Data], #emph[Data Warehouse], Dimensional Modelling, ETL, MongoDB, Fast Fashion, Time Series.
