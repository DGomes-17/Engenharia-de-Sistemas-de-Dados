# P-10 (E25): o M2 contra a decisão revelada da empresa (ordenar pelo stock até D+14) — resultados

**Registo:** `docs/ideias.md`, secção «Pré-registo do programa de excelência (P-08 a P-23)», P-10, e o parágrafo
«Regras comuns às P-11, P-12 e P-14 a P-18». O registo entrou nos commits `8abf2e7` e `e722cf5` (14/12/2026), antes do
código e antes de qualquer execução. O código entrou depois, no commit `4a19751` (ramo `exp-empresa`), e só depois
correu sobre os dados reais. Reporta-se à parte: não substitui os resultados principais e não muda nenhuma leitura das
P-04 a P-07.

## Execução

| | |
|---|---|
| Comando (Git Bash, na raiz do worktree) | `OMP_NUM_THREADS=1 PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe -m src.analise.experiencia_empresa_d14` |
| Data | 2026-12-15, das 04:12:56 às 04:19:17 (hora de Lisboa, UTC+0) |
| Commit | `4a197516c10f36f030ba9ac2b996bdea1a87a75e` (ramo `exp-empresa`) |
| Tempo | 370 s no script (6 min 20 s de relógio), com a máquina partilhada por outras execuções |
| Ambiente | Python 3.14.7, numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, scipy 1.18.1; DW no contentor `visuelle-postgres_dw-1` |
| Saída | `docs/relatorio/anexos/repositorio/G_referencia_empresa_d14.csv` (24 linhas, precisão total) |
| Acesso ao DW | só SELECT, em transações `READ ONLY`; nada escrito no DW nem em `ctl.execucao` |

O script correu uma só vez. Antes, os dois testes de integração (`tests/test_fase5_empresa_d14.py`) correram com
`OMP_NUM_THREADS=1 .venv/Scripts/python.exe -m pytest tests/test_fase5_empresa_d14.py -m integracao` e passaram
(392 s): o teste lento calcula as mesmas previsões, mas só confere as 28 linhas da P-06 e a variante oficial, e não
mostra as linhas novas.

## Verificações antes da leitura (registadas)

1. As 28 linhas de `ml.robustez_deteccao`, recalculadas com as comparações alargadas à `R_EMPRESA_D14`, ficaram iguais
   às guardadas, com diferença 0 em todas as colunas (comparação exata, sem tolerância).
2. As métricas recalculadas de 2019 dos modelos do catálogo são iguais às da variante oficial de
   `ml.avaliacao_deteccao` (20 linhas, `diferencas_da_oficial`, tolerância de 1e-9).

O script só escreve o CSV e mostra o resultado depois das duas verificações; se alguma falhasse, parava antes.

## Resumo MD5 (regras comuns), por SELECT

Consulta por tabela: `SELECT count(*), md5(coalesce(string_agg(t::text, E'\n' ORDER BY t::text), '')) FROM <tabela> t`.

| Tabela | Linhas antes | MD5 antes | Linhas depois | MD5 depois |
|---|---:|---|---:|---|
| `dw.fact_previsao` | 56 881 | `cac251f7a45ed1e88875d60cee525a6d` | 56 881 | `cac251f7a45ed1e88875d60cee525a6d` |
| `dw.fact_tendencia_atributo` | 13 685 | `3783d3396d876b7938a40d55c68a6d5f` | 13 685 | `3783d3396d876b7938a40d55c68a6d5f` |
| `ml.avaliacao_deteccao` | 76 | `1ba7fe8ce446834bf9900e698904c8cb` | 76 | `1ba7fe8ce446834bf9900e698904c8cb` |
| `ml.antecedencia_deteccao` | 5 | `79e165cfbee2d56de86bbc3ad6f7cc30` | 5 | `79e165cfbee2d56de86bbc3ad6f7cc30` |
| `ml.persistencia_alertas` | 8 | `387c39ce770818b06178ee53bc0b37f2` | 8 | `387c39ce770818b06178ee53bc0b37f2` |
| `ml.comparacao_atributo` | 126 | `0b30416b4e9c2c9bd915fe452e35e0ab` | 126 | `0b30416b4e9c2c9bd915fe452e35e0ab` |
| `ml.robustez_deteccao` | 28 | `78733fe332bdd754ca6720f8711d9517` | 28 | `78733fe332bdd754ca6720f8711d9517` |
| `ml.robustez_leitura` | 7 | `ea53884d1f46db05165617af3c9cbca8` | 7 | `ea53884d1f46db05165617af3c9cbca8` |

Resumo global (MD5 das linhas `tabela:linhas:md5`): antes `15dacb1f8eb6a7022c3df8bc25b130b0`, depois
`15dacb1f8eb6a7022c3df8bc25b130b0`. Os dois resumos coincidem.

## Resultados

Valores arredondados a 4 casas; o CSV tem a precisão total.

**Métricas por corte da `R_EMPRESA_D14` (ordenar pelo `stock_inicial` até D+14):**

| Período | Corte | Produtos de teste com alvo | Spearman | Precisão no top-10 % |
|---|---|---:|---:|---:|
| 2018 | 2018-01-01 | 384 | 0,4335 | 0,3000 |
| 2018 | 2018-04-01 | 431 | 0,6784 | 0,4222 |
| 2018 | 2018-07-01 | 481 | 0,6418 | 0,3673 |
| 2018 | 2018-10-01 | 470 | 0,5551 | 0,2917 |
| 2019 | 2019-01-01 | 537 | 0,6767 | 0,2963 |
| 2019 | 2019-04-01 | 524 | 0,5412 | 0,5185 |
| 2019 | 2019-07-01 | 486 | 0,5354 | 0,4286 |
| 2019 | 2019-10-01 | 338 | 0,5350 | 0,4118 |

**Diferenças a − `R_EMPRESA_D14` (média dos 4 cortes), IC de 95 % por bootstrap por conglomerado** (semana de
lançamento dentro do corte, o mesmo sorteio para todos os modelos, 2 000 réplicas, semente 0, percentis):

| Período | Modelo a | Métrica | Média a | Média referência | Diferença | IC 95 % | Cortes com a melhor | Papel |
|---|---|---|---:|---:|---:|---|---:|---|
| 2018 | M2 | Spearman | 0,6776 | 0,5772 | +0,1004 | [+0,0615; +0,1349] | 4 de 4 | decide |
| 2018 | M2 | Top-10 % | 0,4558 | 0,3453 | +0,1105 | [+0,0372; +0,1839] | 4 de 4 | decide |
| 2019 | M2 | Spearman | 0,6491 | 0,5721 | +0,0770 | [+0,0434; +0,1161] | 4 de 4 | decide |
| 2019 | M2 | Top-10 % | 0,5055 | 0,4138 | +0,0917 | [+0,0039; +0,1839] | 3 de 4 | decide |
| 2018 | M0 | Spearman | 0,5408 | 0,5772 | −0,0364 | [−0,0737; −0,0086] | 0 de 4 | descritiva |
| 2018 | M0 | Top-10 % | 0,3038 | 0,3453 | −0,0415 | [−0,1003; +0,0223] | 1 de 4 | descritiva |
| 2019 | M0 | Spearman | 0,5520 | 0,5721 | −0,0201 | [−0,0491; +0,0198] | 1 de 4 | descritiva |
| 2019 | M0 | Top-10 % | 0,3856 | 0,4138 | −0,0281 | [−0,0769; +0,0435] | 0 de 4 | descritiva |

As médias do M2 e do M0 coincidem com os valores que o registo já dava como conhecidos (top-10 %: M2 0,506 e 0,456,
M0 0,386 e 0,304; Spearman: M2 0,649 e 0,678, M0 0,552 e 0,541, em 2019 e em 2018). O que é novo é só a coluna da
referência.

## Aplicação mecânica da regra de leitura

Regra registada (a da P-06, sem condição de cortes), em cada uma das 4 células período × métrica de M2 − `R_EMPRESA_D14`:
«confirmada» se a diferença > 0 e o IC exclui 0; «não confirmada com significância» se a diferença > 0 e o IC inclui 0;
«refutada» se a diferença ≤ 0. A hipótese fica confirmada só se as 4 células forem confirmadas.

| Célula | Diferença > 0? | IC exclui 0? (limite inferior > 0) | Resultado |
|---|---|---|---|
| 2018, Spearman | sim (+0,1004) | sim (+0,0615) | confirmada |
| 2018, top-10 % | sim (+0,1105) | sim (+0,0372) | confirmada |
| 2019, Spearman | sim (+0,0770) | sim (+0,0434) | confirmada |
| 2019, top-10 % | sim (+0,0917) | sim (+0,003915031730244968) | confirmada |

As 4 células são confirmadas, por isso aplica-se a leitura **«Confirmada»**. Texto a publicar, tal como o script o
gera a partir da regra:

> O M2 ordena melhor do que a decisão revelada da empresa, nos dois anos e nas duas métricas: 2018, Spearman: o M2
> ordena melhor do que a decisão revelada (diferença +0,100 [IC 95 % +0,062; +0,135]; melhor em 4 de 4 cortes); 2018,
> precisão no top-10 %: o M2 ordena melhor do que a decisão revelada (diferença +0,110 [IC 95 % +0,037; +0,184];
> melhor em 4 de 4 cortes); 2019, Spearman: o M2 ordena melhor do que a decisão revelada (diferença +0,077 [IC 95 %
> +0,043; +0,116]; melhor em 4 de 4 cortes); 2019, precisão no top-10 %: o M2 ordena melhor do que a decisão revelada
> (diferença +0,092 [IC 95 % +0,004; +0,184]; melhor em 3 de 4 cortes).

Contexto que acompanha sempre o texto, onde quer que se publique. É fixo, vem do registo («O que já se sabe e o que é
novo» e «Ressalvas») e não depende do resultado:

> Os cortes não são novos: os de 2019 orientaram o desenho e os de 2018 já tinham sido usados na P-06, com o M0 e o M2
> publicados. O M2 também usa o stock e as lojas abastecidas entre as suas variáveis, por isso o resultado era o
> provável; só a ordenação pelo stock é nova. O stock até D+14 inclui reposições das duas primeiras semanas, que já
> podem reagir às vendas.

Sem células refutadas, nada entra no cap. 9 como limitação por esta regra. O número de cortes em que o M2 é melhor
(4, 4, 4 e 3 de 4) publica-se ao lado, só como descrição.

**Descritivo, sem regra (M0 − decisão revelada):** 2018, Spearman: −0,036 [IC 95 % −0,074; −0,009], melhor em 0 de 4
cortes; 2018, precisão no top-10 %: −0,042 [IC 95 % −0,100; +0,022], melhor em 1 de 4 cortes; 2019, Spearman: −0,020
[IC 95 % −0,049; +0,020], melhor em 1 de 4 cortes; 2019, precisão no top-10 %: −0,028 [IC 95 % −0,077; +0,043], melhor
em 0 de 4 cortes. O M0, que já usa o stock e as lojas abastecidas, fica abaixo da ordenação pelo stock sozinho nas 4
células; só no Spearman de 2018 o IC exclui 0.

**Ressalvas (do registo e da leitura):**
- O stock até D+14 inclui reposições das duas primeiras semanas, que já podem reagir às vendas, e o alvo inclui vendas
  permitidas por reposições feitas depois do D+14 (E11). As duas coisas tornam a referência mais forte do que uma
  decisão tomada só no lançamento; mesmo assim, o M2 fica à frente.
- A célula de 2019 no top-10 % cumpre a regra com margem pequena: o limite inferior do IC fica em +0,0039, e o M2 é
  melhor em 3 dos 4 cortes. A leitura segue a regra registada e não muda por isso.
- Os cortes não são novos (os de 2019 orientaram o desenho; os de 2018 foram usados na P-06), e o resultado era o
  provável, como o registo declarava. Por isso, não se apresenta como validação em dados novos.

## Desvios ao registo

**Nenhum no desenho:** mesmos dados (`ml.variaveis_produto_d14`), mesmos cortes (`CORTES_2018` e `CORTES_AVALIACAO`),
a referência com `valor_previsto = stock_inicial` para cada produto de teste com alvo, as duas comparações registadas,
Spearman e precisão no top-10 %, o bootstrap da P-06 (2 000 réplicas, semente 0, percentis), as duas verificações antes
da leitura e a regra de leitura registada. Não correu nenhuma variante.

Notas de execução e de implementação, sem efeito no desenho:
1. **`OMP_NUM_THREADS=1`.** A máquina estava partilhada por várias execuções em paralelo; com as threads OpenMP por
   omissão, os testes unitários levaram mais de 36 min (contra 38 s com uma thread). O número de threads não entra no
   desenho e a verificação 1, exata, mostra que o recálculo das 28 linhas da P-06 com uma thread dá os mesmos valores
   (diferença 0), tal como as métricas de 2019 da variante oficial.
2. **Parâmetro `so_ordenacao` também em `_tabela` e `bootstrap`.** O registo pede dois parâmetros na `intervalos`
   (`comparacoes` e o conjunto dos modelos só de ordenação), com o valor atual por omissão. Para o segundo chegar ao
   cálculo das métricas, `_tabela` e `bootstrap` (funções internas de `experiencia_robustez.py`) recebem o mesmo
   parâmetro, também com `SO_ORDENACAO` por omissão. Um teste mostra que, por omissão, os intervalos são iguais aos do
   código de `e722cf5` (diferença 0 em dados sintéticos), e outro que, com as comparações alargadas, as linhas da P-06
   e o sorteio não mudam.
3. **Correlação descritiva do E11.** Não foi calculada, nem antes nem depois de correr.
4. **Retoma.** O trabalho começou numa execução interrompida por limite de utilização. Na retoma, o worktree tinha o
   código e os testes por fazer commit e nenhum resultado (nem CSV, nem registo de execução). A fase «vermelha» foi
   mostrada de novo contra o código de `e722cf5`: três dos quatro testes novos de `test_experiencia_robustez.py`
   falham (o quarto, o do comportamento por omissão, passa, como deve) e `test_experiencia_empresa_d14.py` falha na
   importação sem o módulo; o teste do formato dos reais no CSV foi escrito e visto a falhar antes da alteração. O teste
   de integração passou a chamar-se `tests/test_fase5_empresa_d14.py`, porque o nome anterior repetia o do teste
   unitário e o pytest recusava a recolha.

## Revisão cética (2026-12-15)

Feita depois da execução, sobre os commits `4a19751` e `dc19ea2`, sem mudar o código, o CSV nem a leitura.

- **Desenho:** comparado ponto a ponto com o registo (dados, cortes, referência, comparações, métricas, bootstrap,
  verificações, saída e regra). Não há desvio não declarado nem variante extra. As comparações da P-06 calculam-se só
  para a verificação 1 e não se publicam.
- **Números:** recalculados por outro caminho, sem as funções do script, a partir de `ml.variaveis_produto_d14` e das
  métricas por corte do M2 e do M0 em `ml.avaliacao_deteccao` (variantes `retroativo_2018` e `oficial`). As 16
  métricas por corte da referência e os produtos de teste ficam iguais aos do CSV (diferença 0). As médias, as
  diferenças e os cortes com o modelo melhor das 8 linhas de diferenças também ficam iguais. O P90 do stock marca 34 a
  54 produtos por corte, como o registo previa.
- **Determinismo:** o script correu outra vez com o mesmo comando, mas com o CSV num ficheiro temporário (423 s). O
  CSV saiu igual byte a byte ao publicado (MD5 do ficheiro `73f5185e5c5c7ab389dc7b2d1cdb49eb`), com a mesma leitura.
  Como o resultado é determinista, não havia execuções entre as quais escolher.
- **Bases:** o resumo MD5 das 8 tabelas, recalculado por SELECT numa transação só de leitura (pelo `psql` no
  contentor e pela segunda execução), é igual ao publicado; o global continua `15dacb1f8eb6a7022c3df8bc25b130b0`. A
  última linha de `ctl.execucao` é de 2026-12-11: nenhuma execução ficou registada.
- **Testes:** contra o código de `e722cf5`, três dos quatro testes novos de `test_experiencia_robustez.py` falham e
  `test_experiencia_empresa_d14.py` falha na importação; com o módulo novo mas com o `experiencia_robustez.py` de
  `e722cf5`, os 5 testes que dependem do cálculo com os parâmetros novos dão erro. Com a implementação,
  `pytest -m unitario` dá 275 aprovados e 1 ignorado, e o `ruff check .` passa.
- **Correções:** só neste ficheiro. Acrescentou-se o contexto fixo que acompanha o texto a publicar, porque o texto
  gerado pela regra não dizia o que já se sabia. A frase sobre a validação passou a dizer «validação em dados novos».
  A leitura não muda: **«Confirmada»**.

## Onde se publica (pelo coordenador)

Pelo registo: o CSV no Anexo G e o resultado, com o nome «decisão revelada», na 7.7 (`cap7.typ:517`), na Tab. 2.5
(`cap2.typ:230`) e no cap. 9. Este ficheiro não altera o relatório, o `gerar_anexo_g.py`, o `docs/ideias.md`, o
`docs/diario.md` nem as ADR.
