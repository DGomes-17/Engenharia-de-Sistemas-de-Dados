# Fontes de dados (CSV originais)

Os CSV do Visuelle 2.0 **não são copiados nem alterados**. O projeto lê-os diretamente da pasta indicada
em `DADOS_ORIGEM_DIR` no `.env` (por omissão `../visuelle2`, ao lado do repositório; se o zip oficial criar uma subpasta, aponte para ela).
Assim evita-se duplicar ~155 MB e existe uma única cópia dos originais.

| Ficheiro | Papel no projeto | Destino |
|---|---|---|
| `sales.csv` | Relatório de vendas de 12 semanas — **subconjunto selecionado** de pares produto×loja | `visuelle_origem` (Fase 1) |
| `customer_data.csv` | Talões de clientes com cartão de fidelização (linha de compra) | `visuelle_origem` (Fase 1) |
| `price_discount_series.csv` | Preço normalizado e descontos semanais (mesmo subconjunto de `sales.csv`) | `visuelle_origem` (Fase 1) |
| `restocks.csv` | Reposições semanais de todos os pares abastecidos | `visuelle_origem` (Fase 1) |
| `vis2_gtrends_data.csv` | Google Trends — fonte **externa** de dados **estruturados** | Lido pelo ETL (Fase 4) |

Não usados: imagens, `stfore_*.csv` (reservados para experiências opcionais), meteorologia.

## Proveniência

- **Canal:** formulário oficial de pedido de acesso do HumaticsLab, indicado na página do Visuelle 2.0
  (Humatics Lab, s.d.). Não foram usados espelhos não oficiais (por exemplo, Kaggle).
- **Data:** antes de 30/10/2026, data em que foi calculado o manifesto SHA-256. A data exata do pedido não
  ficou registada.
- **Condições:** a página do conjunto de dados não declara uma licença. O projeto usa os dados só para fins
  académicos, cita Skenderi et al. (2022) e não os redistribui: os CSV não são versionados, nem no histórico
  do Git.
- **Confirmação:** Diogo Borges, a 09/11/2026 (decisão D-10 da auditoria inicial).

## Integridade

`manifesto_sha256.csv` guarda o tamanho e o SHA-256 de cada CSV, calculados a 30/10/2026 no computador
do grupo, antes de qualquer processamento. Verificação:

```
python -m src.utils.integridade verificar
```

Os testes de todas as fases repetem esta verificação.

## Fonte semiestruturada: Amazon Reviews 2023 (Fase 9, ADR-0019)

| Ficheiro | Conteúdo | Destino |
|---|---|---|
| `Amazon_Fashion.jsonl.gz` | reviews em JSON Lines: nota, título, texto livre, utilizador, produto, data em milissegundos | MongoDB, coleção `reviews` (só a janela do Visuelle) |
| `meta_Amazon_Fashion.jsonl.gz` | metadados de produto em JSON Lines; `details` tem chaves que mudam de produto para produto | MongoDB, coleção `produtos` (só os produtos com reviews na janela) |

- **Pasta:** `DADOS_REVIEWS_DIR` no `.env` (por omissão `../amazon_reviews_2023`, ao lado do repositório). Os
  ficheiros não são copiados nem alterados.
- **Proveniência:** ficheiros oficiais do Amazon Reviews 2023, categoria Amazon_Fashion (McAuley Lab, UC San
  Diego; Hou et al., 2024), descarregados a 08/11/2026 de `https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/`.
- **Condições:** os autores não declaram uma licença (só aviso de copyright). Uso académico, com citação de
  Hou et al. (2024); sem redistribuição; fora do Git.
- **Integridade:** `manifesto_reviews_sha256.csv` guarda o tamanho e o SHA-256 dos dois ficheiros;
  `python -m src.bootstrap.importar_reviews` verifica-o antes de carregar e recusa ficheiros diferentes.
- **Janela:** de 31/10/2016 a 23/02/2020 (173 semanas completas, de segunda a domingo, em UTC), filtrada antes de
  carregar.
