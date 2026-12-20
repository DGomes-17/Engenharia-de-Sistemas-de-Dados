# Relatório técnico em Typst

Fonte do relatório entregue, sobre o modelo do docente (ADR-0022). Esta página diz o que está na pasta, como se compila
e verifica o relatório, e como se lê o `numeros_chave.csv`, a proveniência executável dos números do texto (E36).

## Conteúdo da pasta

| Caminho | O que é |
|---|---|
| `main.typ`, `cover.typ`, `template.typ` | modelo do docente. Só o `main.typ` muda (os `#include`, o Resumo e as regras próprias); o `cover.typ` e o `template.typ` ficam como vieram do projeto web |
| `zaza.typ` | regras próprias do relatório (ADR-0022) |
| `capitulos/` | Abstract, página de conformidade, Capítulos 1 a 10, referências e siglas |
| `anexos/` | Anexos A a J. Os `gerar_anexo_*.py` geram os anexos de dados; `anexos/repositorio/` tem os CSV versionados do Anexo G (`G_*.csv`) e as listas do repositório |
| `figuras/` | figuras (Typst, PNG, SVG e BPMN) e os scripts que as geram |
| `fonts/`, `images/` | fontes Carlito e logótipo do modelo. As fontes têm a licença SIL Open Font License, Version 1.1; o aviso de direitos de autor e o URL do texto oficial estão em `fonts/LEIA-ME.md` |
| `numeros_chave.csv` | proveniência dos números-chave do texto (secção seguinte) |
| `build/` | saída da compilação, fora do Git |

## Compilar e verificar

```
python -m src.utils.relatorio compilar     # gera build/relatorio.pdf
python -m src.utils.relatorio verificar    # compila e corre as 10 verificações
python -m src.utils.relatorio numeros      # só os números-chave: sem compilar e sem o Typst
python -m src.utils.relatorio empacotar    # zip para um projeto NOVO em typst.app
```

O `verificar` corre, por esta ordem: compilação sem erros; zero avisos do Typst; remissões ligadas; regras de escrita e
voz do grupo; citações com referência; **números-chave iguais aos CSV versionados** (a 10.ª, do E36); glifos na
Carlito; PDF até 15 MB; número de páginas; binários do modelo verdadeiros. O executável do Typst vem da variável
`TYPST` ou do PATH.

## Números-chave (`numeros_chave.csv`)

Cada linha liga um número publicado ao CSV versionado de onde vem. A verificação recalcula o número a partir da fonte,
com o filtro, a agregação e as casas decimais da linha, e procura-o, escrito exatamente assim, em cada `.typ` indicado.
Só lê ficheiros que estão no Git (este CSV, as fontes e os `.typ`) e não abre nenhuma base de dados, por isso corre
também na CI, pelo teste unitário `test_numeros_chave_do_relatorio_conferem_com_os_csv_versionados`
(`tests/unitarios/test_relatorio.py`). A verificação é a 10.ª do `verificar`, e não um teste de aceitação novo; os
testes unitários da função entram na bateria unitária, cujas contagens publicadas foram recontadas no fecho (E37), com a
bateria final de 19/12/2026.

**Âmbito.** Os números de análise do Resumo e do Abstract, das conclusões dos Capítulos 7, 9 e 10 e das experiências
pré-registadas (P-04 a P-17 e P-19 a P-21): 77 números, de 21 CSV (12 do Anexo G, 3 de
`docs/auditoria/2026-12-14-excelencia/`, o `a8_verificacao.csv` da P-21, em `docs/auditoria/evidencias/`, 2 da P-20, em
`docs/auditoria/desempenho-2026-12-15/`, e 3 da P-19, em `docs/auditoria/escala-2026-12-18/`).
Além dessas secções, cada número lista os outros `.typ` onde foi encontrado com o mesmo significado e a mesma escrita
(Capítulos 1 a 4 e 8, página de conformidade e Anexos F e H).

### Colunas

| Coluna | Conteúdo |
|---|---|
| `id` | identificador único |
| `descricao` | o que o número mede |
| `valor_pt` | o número como está no texto em português, na forma do código Typst: vírgula decimal, sinal de menos tipográfico (−, U+2212), `+` explícito quando o formato o pede e `~` (espaço inseparável) nos milhares |
| `valor_en` | o mesmo número no formato inglês (ponto decimal). Preenche-se só, e sempre, quando a lista de ficheiros tem o Abstract (`capitulos/abstract.typ`) |
| `ficheiros` | `.typ` onde o número aparece, relativos a `docs/relatorio` e separados por `;` |
| `contexto` | opcional: frase curta com `{}` no lugar do número (por exemplo, `{} de 9 casos`), para números pequenos ou ambíguos, ou que aparecem também com outro significado. Várias frases separam-se por ` \|\| ` (por exemplo, `0,490 para {} \|\| 0,490 → {}`), e cada ficheiro tem de ter pelo menos uma. Aplica-se aos ficheiros em português; no Abstract procura-se só o número |
| `fonte` | CSV versionado, relativo à raiz do repositório (nunca em `data/` nem em `docs/relatorio/build/`) |
| `filtro` | condições separadas por `;` (abaixo) |
| `agregacao` | `valor(col)`, `media(col)`, `mediana(col)`, `min(col)`, `max(col)`, `soma(a+b…)`, `contagem()` ou `razao(a/b)` |
| `casas` | casas decimais |
| `formato` | vazio, `%` (multiplica por 100 e acrescenta «%»), `+` (sinal nos positivos) ou `+%` |

### Filtro e agregação

- `col=valor` e `col!=valor` comparam como números quando os dois lados o são (`horizonte=1` apanha «1» e «1.0») e
  como texto nos outros casos; `col^=valor` quer dizer «começa por»;
- `col<v`, `col<=v`, `col>v` e `col>=v` comparam números, e uma célula vazia nunca os cumpre;
- `valor(col)` exige que o filtro deixe exatamente uma linha; `contagem()` aceita zero linhas; as outras agregações
  recusam um filtro que não deixe nenhuma linha;
- `razao(a/b)` é Σa ÷ Σb nas linhas filtradas, com somas de colunas em cada lado, por exemplo
  `razao(falhas_acima/falhas_acima+falhas_abaixo)`.

### Arredondamento e procura no texto

- arredonda-se metade para cima, sobre o valor decimal do número (o `repr` do float); um zero arredondado não leva
  sinal;
- o texto lê-se sem os comentários, sem o código e sem as funções de ênfase (`#emph[…]`, `#strong[…]`);
- o número tem de aparecer inteiro: «0,426» não conta dentro de «0,4261», «10,426» ou «−0,426»;
- a verificação confirma que cada ficheiro tem o número (ou uma das frases do `contexto`) pelo menos uma vez, e não
  conta as ocorrências. Quando o mesmo valor aparece noutra frase do mesmo ficheiro, com outro significado (o 0,506 da
  regra em 2018 e o do M2 em 2019; o 58,6% da P-08 e o da P-11) ou com o mesmo significado fora da conclusão (o 0,426
  da correção H-02 no Capítulo 10), só o `contexto` faz falhar a troca de uma das ocorrências. Esses casos, no Resumo e
  nas conclusões dos Capítulos 9 e 10, já têm contexto; nos outros ficheiros, a troca de uma só ocorrência repetida
  pode passar.

### Quando a verificação falha

- «o CSV diz X, mas a fonte dá Y»: a fonte mudou, ou a linha tem um erro. Corrige-se o texto e o `valor_pt` (e o
  `valor_en`) de acordo com os dados, nunca os dados de acordo com o texto;
- «ficheiro não tem X»: o texto diverge dos dados, ou o número saiu desse ficheiro. Corrige-se o texto; se a frase
  deixou de existir, tira-se o ficheiro da lista.

Para acrescentar um número: escolher a fonte (um CSV versionado), escrever o filtro, a agregação e as casas, pôr os
ficheiros onde o número aparece e correr `python -m src.utils.relatorio numeros`. Se o `valor_pt` estiver errado, a
mensagem diz o valor que a fonte dá.

### Correções ao texto feitas ao criar o ficheiro (15/12/2026)

- **Cap. 9 (P-16):** «medianas de 0,27 a 0,38» passou a «0,27 a 0,37». A maior mediana da ACF52 é 0,3748 (tecido,
  `E52c_acf52_resumo.csv`), que dá 0,37 com duas casas; o 0,38 vinha de arredondar duas vezes (0,375 na tabela da P-16,
  no cap. 7, e depois 0,38).
- **Caps. 2, 7 (duas vezes) e 10:** «11,5% e 30%» passou a «11,5% e 30,0%», como já estava no cap. 9 e na tabela da
  P-11. Não era uma divergência (0,2996 dá 30% sem casas decimais): o mesmo número passa a ter o mesmo arredondamento
  em todo o texto.

### Números do texto que ficam fora, e porquê

| Número | Onde | Porque fica fora |
|---|---|---|
| 1,28 milhões de reviews (1 276 674) e as 6 433 linhas do facto | Resumo, Abstract, caps. 9 e 10 | contagens do MongoDB e do DW, que nenhum CSV versionado guarda |
| 969 testes aprovados (970 recolhidos, 712 unitários), 25 ADR, 49 cartões, 7 dashboards, 4 serviços | Resumo, Abstract, caps. 2, 4, 7, 8 e 10 | contagens do repositório e de uma execução; recontadas no fecho (E37), com a bateria final de 19/12/2026 (§8.4); os números de 11/12/2026 (444 de 445) ficam como registo datado |
| 35 requisitos: 31 implementados e 4 parciais | cap. 10 | estado dos requisitos (cap. 4 e `docs/rastreabilidade.md`), não um resultado de um CSV |
| 388 alertas em 1 887 produtos (20,6%) | caps. 2, 7 e 9 | incluem os 2 produtos sem alvo do corte de 2019-10-01, que os CSV do Anexo G não guardam (têm 387 alertas avaliáveis em 1 885 produtos, 20,5%, como a tabela da P-11); a fonte é `dw.fact_previsao` |
| 8 de 8 cores e *z* médio de −9,9 em março de 2020 | caps. 9 e 10 | calculados numa base temporária, sem CSV versionado |
| WAPE 0,412, precisão dos alertas 37,5% e antecedência de 17 dias | caps. 3, 7, 9 e 10 | valores anteriores à correção H-02, que já não estão em nenhuma fonte |
| 660 `NULL`, 13 regras de qualidade, verificadores 30/30, 18/18, 13/13, 13/13 e 14/14 | caps. 9 e 10 | do DW e das execuções dos verificadores (as 9 435 linhas e o \|Δ\| = 0 da P-21 estão cobertos, pelo `a8_verificacao.csv`) |
| «0 das 9» combinações em que as reviews, juntas ao momentum, melhoram o MAE (regra da P-07) | caps. 7, 9 e 10 | compara duas linhas da fonte (`A_MOMENTUM_REV` e `A_MOMENTUM_AMOSTRA_REV`, por tipo e horizonte), o que as agregações não fazem; o «9» do sinal sozinho, pior do que o sazonal ingénuo, está coberto |
| 52 s e 232 s por micro-lote | cap. 10 | tempos medidos numa execução |
| 10% ao acaso, janela D+14, horizontes de 1, 4 e 8 semanas | todo o texto | definições do desenho, não resultados |
| pormenor das experiências (grupo B da P-08, bandas e falhas da P-12, subidas da P-11, P-14, P-18) | caps. 7 e 9 | ficam nos CSV do Anexo G e de `docs/auditoria/2026-12-14-excelencia/`; podem entrar aqui com as mesmas regras |

## Figura 7.2: colunas de `figuras/ganhos_previsao_atributo.csv`

O ficheiro não tem cabeçalho: o `figuras/fig7_2_ganhos_previsao_atributo.typ` lê-o por posição. Foi exportado de
`ml.comparacao_atributo` (período de 2019) e corresponde a `anexos/repositorio/G_comparacao_atributo.csv` com
`periodo=2019` e `modelo_codigo` em `A_MOMENTUM`, `A_GT` e `A_ETS`: 27 linhas, 3 tipos × 3 horizontes × 3 modelos.

| Posição | Conteúdo | Coluna de `G_comparacao_atributo.csv` |
|---|---|---|
| 1 | tipo de atributo | `tipo` |
| 2 | horizonte, em semanas | `horizonte` |
| 3 | modelo | `modelo_codigo` |
| 4 | ganho de MAE face ao sazonal ingénuo puro: 1 − MAE do modelo ÷ MAE do sazonal ingénuo, nas mesmas linhas | `ganho_vs_b0_puro` |
| 5 | limite inferior do IC de 95% | `ic95_inf` |
| 6 | limite superior do IC de 95% | `ic95_sup` |

Conferido a 15/12/2026: no momentum e no Google Trends, os valores são os do Anexo G (diferença máxima 2,2 × 10⁻¹⁶).
No ETS há diferenças até 7,2 × 10⁻⁶ no ganho e 1,1 × 10⁻⁵ nos limites do IC, do ajuste numérico do ETS entre a
exportação da figura e a execução final; com três casas decimais, os 27 valores de cada coluna são iguais, e a
diferença não se vê na figura.

## Dependências opcionais

Não estão no `requirements.lock` nem na CI, e não são precisas para compilar nem verificar o relatório: só servem para
gerar de novo figuras que já estão no Git.

- **matplotlib** (Python): `figuras/gerar_fig3_1.py` desenha a Figura 3.1 (cronograma) a partir de
  `figuras/fig3_1_cronograma.csv`. Instala-se à parte (`python -m pip install "matplotlib>=3.8,<4"`); não está no
  ambiente validado, e a versão que gerou o PNG não ficou registada.
- **bpmn-js** e **Playwright** (Node.js): `figuras/render_bpmn.js` converte os `.bpmn` das Figuras 6.2 a 6.4 em PNG com
  o renderizador de referência do bpmn.io. Precisa de `npm install bpmn-js playwright` dentro de `figuras/` (o
  `node_modules/` fica fora do Git) e de `npx playwright install chromium`. Uso:
  `node render_bpmn.js fig6_2_bpmn_fonte_interna.bpmn …`.
- `figuras/capturar_dashboards.mjs` (Figuras 7.3 a 7.9) não tem dependências: usa o Node (22 ou mais recente) e o
  Microsoft Edge, com o Metabase a correr.
