# Fontes de dados (CSV originais)

Os CSV do Visuelle 2.0 **não são copiados nem alterados**. O projeto lê-os diretamente da pasta indicada
em `DADOS_ORIGEM_DIR` no `.env` (por omissão `../visuelle2/visuelle2`, ao lado do repositório).
Assim evita-se duplicar ~155 MB e garante-se que existe uma única cópia dos originais.

| Ficheiro | Papel no projeto | Destino |
|---|---|---|
| `sales.csv` | Relatório de vendas de 12 semanas — **subconjunto selecionado** de pares produto×loja | `visuelle_origem` (Fase 1) |
| `customer_data.csv` | Talões de clientes com cartão de fidelização (linha de compra) | `visuelle_origem` (Fase 1) |
| `price_discount_series.csv` | Preço normalizado e descontos semanais (mesmo subconjunto de `sales.csv`) | `visuelle_origem` (Fase 1) |
| `restocks.csv` | Reposições semanais de todos os pares abastecidos | `visuelle_origem` (Fase 1) |
| `vis2_gtrends_data.csv` | Google Trends — fonte **externa** de dados **estruturados** | Lido pelo ETL (Fase 4) |

Não usados: imagens, `stfore_*.csv` (reservados para experiências opcionais), meteorologia.

## Integridade

`manifesto_sha256.csv` guarda o tamanho e o SHA-256 de cada CSV, calculados a 30/10/2026 no computador
do grupo, antes de qualquer processamento. Verificação:

```
python -m src.utils.integridade verificar
```

Os testes de todas as fases repetem esta verificação.
