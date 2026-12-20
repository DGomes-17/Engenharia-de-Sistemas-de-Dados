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

Não usados no sistema: imagens, `stfore_*.csv` (reservados para experiências opcionais) e meteorologia
(`vis2_weather_data.csv`, que segundo o artigo vem do IlMeteo). A meteorologia é lida só na análise exploratória
(`notebooks/analise_exploratoria/`).

## Proveniência

- **Canal:** formulário oficial de pedido de acesso do HumaticsLab, indicado na página do Visuelle 2.0
  (Humatics Lab, s.d.). Não foram usados espelhos não oficiais (por exemplo, Kaggle).
- **Data:** antes de 30/10/2026, data em que foi calculado o manifesto SHA-256. A data exata do pedido não
  ficou registada.
- **Condições:** verificadas a 19/12/2026 (revisão E21, `docs/auditoria/2026-12-19-revisao-publicacao.md`):
  - a página oficial (https://humaticslab.github.io/forecasting/visuelle) não indica licença nem condições de uso;
    pede só a citação do artigo («If you use Visuelle 2.0, please cite our paper.»);
  - o formulário oficial (https://forms.gle/8Sk431AsEgCot9Kv5) pede só e-mail, nome, apelido e afiliação, sem
    condições nem caixas de aceitação, e indica um contacto dos autores para problemas no acesso;
  - os autores publicam o código do artigo (https://github.com/HumaticsLAB/visuelle2.0-code, ficheiro
    `LICENSE.txt`, desde 09/05/2022) e a versão arXiv do artigo (https://arxiv.org/abs/2204.06972) com a licença
    CC BY-NC-SA 4.0 («Attribution-NonCommercial-ShareAlike 4.0 International»), sem dizerem se esta cobre os
    dados; o repositório de código não inclui os dados (o `.gitignore` exclui a pasta `visuelle2/`);
  - o artigo diz que a empresa decidiu partilhar parte dos seus dados «for research and innovation purposes»
    (Skenderi et al., 2022, secção 1; https://doi.org/10.1109/CVPRW56347.2022.00245).

  O grupo adota a leitura mais prudente: uso não comercial, citação de Skenderi et al. (2022) e nenhuma
  redistribuição dos dados. Os CSV não são versionados, nem no histórico do Git. O repositório publica o código e
  resultados agregados (métricas e agregados por modelo, corte, atributo ou semana), além de extratos mínimos e
  ilustrativos em duas figuras do relatório e num teste. Uma confirmação formal pode pedir-se aos autores, pelo
  contacto indicado no formulário.
- **Confirmação:** o grupo, a 09/11/2026 (decisão D-10 da auditoria inicial); condições revistas pelo grupo a
  19/12/2026.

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
  Hou et al. (2024); sem redistribuição; fora do Git. Verificado a 19/12/2026: a página
  (https://amazon-reviews-2023.github.io/) tem só «Copyright © 2024, McAuley Lab» e a citação; o cartão do
  conjunto de dados no Hugging Face não indica licença; o repositório de código dos autores no GitHub tem a
  licença MIT, sem indicação de que se aplique aos dados.
- **Integridade:** `manifesto_reviews_sha256.csv` guarda o tamanho e o SHA-256 dos dois ficheiros;
  `python -m src.bootstrap.importar_reviews` verifica-o antes de carregar e recusa ficheiros diferentes.
- **Janela:** de 31/10/2016 a 23/02/2020 (173 semanas completas, de segunda a domingo, em UTC), filtrada antes de
  carregar.
