// Figura 3.2 — arquitetura global: componentes, serviços e portas (Typst nativo; substitui o PNG gerado do .mmd).
// Portas por omissão do docker/docker-compose.yml (D-07, ADR-0015); MongoDB da Fase 9 (ADR-0019); micro-lotes da Fase 10.
#import "fig3_4_desenho.typ": *

#tela(15, 10.75, {
  // Colunas da primeira linha: fontes, carga inicial, sistemas de origem, integração.
  let c = (0, 3.9, 7.8, 11.7)
  let w = 3.3
  texto(c.at(0), 0.05, w, [Fontes (fora do Git)], peso: "bold")
  texto(c.at(1), 0.05, w, [Carga inicial (uma vez)], peso: "bold")
  texto(c.at(2), 0.05, w, [Sistemas de origem], peso: "bold")
  texto(c.at(3), 0.05, w, [Integração (ETL)], peso: "bold")

  // Linha 1: fontes → carga inicial → sistemas de origem → ETL
  caixa(c.at(0), 0.6, w, 1.3, fundo: cores.ficheiro)[*4 CSV internos do Visuelle 2.0* \ talões, relatório de vendas, preços e descontos, reposições]
  caixa(c.at(0), 2.15, w, 1.3, fundo: cores.ficheiro)[*JSON Lines da Amazon* \ reviews e metadados de produtos (Amazon_Fashion)]
  caixa(c.at(0), 3.7, w, 0.95, fundo: cores.ficheiro)[*CSV do Google Trends* \ 96 termos × 220 semanas]

  caixa(c.at(1), 0.6, w, 1.3, fundo: cores.python)[`importar_origem` \ verifica o SHA-256 e importa os CSV]
  caixa(c.at(1), 2.15, w, 1.3, fundo: cores.python)[`importar_reviews` \ filtra a janela do Visuelle e grava por _upsert_]

  caixa(c.at(2), 0.6, w, 1.3, fundo: cores.docker)[`postgres_origem` · porta 15434 \ `visuelle_origem`: sistema operacional simulado (PostgreSQL 16)]
  caixa(c.at(2), 2.15, w, 1.3, fundo: cores.docker)[`mongo_reviews` · porta 17017 \ MongoDB 8.0, base `reviews_amazon`: reviews, produtos e cargas]

  caixa(c.at(3), 0.6, w, 4.05, fundo: cores.python)[
    `main_etl.py`

    etapas: dimensões, factos internos, Google Trends e reviews

    lê a origem e o MongoDB só para leitura

    janela entre o _watermark_ e a data de referência; regras de qualidade e quarentena; uma transação por fonte]

  seta(3.3, 1.25, 3.9, 1.25)
  seta(7.2, 1.25, 7.8, 1.25)
  seta(11.1, 1.25, 11.7, 1.25)
  seta(3.3, 2.8, 3.9, 2.8)
  seta(7.2, 2.8, 7.8, 2.8)
  seta(11.1, 2.8, 11.7, 2.8)
  seta(3.3, 4.175, 11.7, 4.175)
  texto(4.2, 3.72, 6.7, [cópia datada em `data/landing/`, com SHA-256], cor: tinta, tam: 6pt)

  // Linha 2: DW, análise, micro-lotes e artefacto do modelo
  caixa(c.at(3), 5.3, w, 2.3, fundo: cores.docker)[
    `postgres_dw` · porta 15433

    `visuelle_dw`: camadas `raw`, `stg`, `dw`, `ml` e `ctl`

    `visuelle_dw_demo`: base dos micro-lotes

    `metabase_app`: metadados do Metabase]
  seta(13.35, 4.65, 13.35, 5.3)

  caixa(c.at(2), 5.3, w, 1.0, fundo: cores.python)[`main_analise.py` \ tendências, deteção, sensibilidade e previsão]
  seta(11.1, 5.8, 11.7, 5.8, duas: true)
  caixa(c.at(2), 6.6, w, 1.0, fundo: cores.python)[`main_microlotes.py` \ uma semana de negócio por lote (Fase 10)]
  seta(11.1, 7.1, 11.7, 7.1)

  caixa(c.at(1), 5.3, w, 1.0, fundo: cores.ficheiro)[`modelos/` (fora do Git) \ 5 modelos do corte operacional, SHA-256 e registo de versões (RM9)]
  seta(7.8, 5.8, 7.2, 5.8)

  caixa(0, 6.6, 7.2, 1.0, fundo: white, tracejado: true)[*Verificação transversal:* `pytest` (unitários, integração e aceitação), \ `verificar_faseN` e CI no GitHub com os testes unitários]

  // Linha 3: visualização e utilizadores
  caixa(c.at(3), 8.2, w, 1.1, fundo: cores.docker)[`metabase` · porta 13000 \ Metabase v0.58.38; papel `metabase_leitura`: só `SELECT` em 17 objetos de `dw`]
  seta(13.35, 7.6, 13.35, 8.2)
  texto(13.45, 7.68, 1.55, [só leitura], cor: tinta, tam: 5.8pt)
  caixa(c.at(2), 8.2, w, 1.1, fundo: cores.python)[`provisionar.py` \ dashboards como código, pela API REST]
  seta(11.1, 8.75, 11.7, 8.75)
  caixa(c.at(3), 9.85, w, 0.85, fundo: cores.pessoas)[*Perfis de utilização* (browser): \ 7 dashboards; Micro-lotes na demonstração]
  seta(13.35, 9.3, 13.35, 9.85)

  // Legenda
  item-legenda(0, 8.35, cores.ficheiro)[ficheiro ou fonte de dados, fora do Git]
  item-legenda(0, 8.8, cores.python)[programa Python, executado a pedido]
  item-legenda(0, 9.25, cores.docker)[contentor Docker Compose (porta publicada só em 127.0.0.1)]
  item-legenda(0, 9.7, cores.pessoas)[utilizadores]
  texto(0, 10.15, 7.2, [Setas: sentido dos dados. Portas por omissão, configuráveis no `.env`.], cor: cinza, tam: 6pt)
})
