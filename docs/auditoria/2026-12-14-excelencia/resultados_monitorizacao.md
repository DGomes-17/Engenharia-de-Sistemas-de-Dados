# P-08 (RM7, C01) — Monitorização retrospetiva da deriva dos modelos por atributo: resultados

Experiência pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)», registo
P-08, de 2026-12-14). Vista: `dw.vw_monitorizacao_modelo` (script `database/dw/18_operacao_monitorizacao_e_lojas.sql`,
já aplicado ao DW principal e à base de demonstração). Testes de integração da vista:
`tests/test_operacao_monitorizacao_dw.py`. Código desta experiência: `src/analise/experiencia_monitorizacao.py`; testes:
`tests/unitarios/test_experiencia_monitorizacao.py` (unitários, dados sintéticos) e
`tests/test_experiencia_monitorizacao_dw.py` (integração, só leitura).

A monitorização é **retrospetiva**: corre sobre as previsões guardadas, todas com o alvo já observado. Não é
monitorização prospetiva, não testa causas e não diz se a rutura de março de 2020 seria assinalada (as previsões
guardadas acabam nas semanas-alvo de fevereiro de 2020).

## Estado antes de correr

### Testes de integração do registo (vista contra o recálculo), com os dados reais

Antes de escrever qualquer código desta experiência, a 2026-12-15 às 10:14:44 UTC, na raiz do *worktree* do ramo
`exp-monitorizacao` (commit `4fad334`):

```sh
OMP_NUM_THREADS=2 .venv/Scripts/python.exe -m pytest tests/test_operacao_monitorizacao_dw.py -v -p no:cacheprovider
```

Resultado: **3 aprovados** em 4,72 s.

- `test_vista_igual_ao_recalculo_em_pandas`: a vista tem as mesmas janelas do recálculo em pandas a partir de
  `dw.fact_previsao` (junção completa, sem janelas a mais nem a menos), com a mesma origem inicial, o mesmo número de
  linhas, o mesmo período, todas com 4 origens, e o MAE do modelo e o do A_B0_PURO a menos de 1e-9; a marca `deriva`
  coincide fora dos empates numéricos (|diferença| > 1e-12).
- `test_contagens_de_janelas_por_periodo`: **2 538** janelas de 2019, **102** de transição e **84** do período
  seguinte, em **54** séries.
- `test_somas_por_origem_dao_a_comparacao_publicada`: as somas por origem do recálculo, juntas por período, dão o `n`, o
  `mae` e o `mae_b0_puro` das 108 linhas de `ml.comparacao_atributo` sem a referência (54 séries × 2 períodos), a menos
  de 1e-9.

Estes testes foram vistos a falhar no DW principal antes de se aplicar o script 18 (commit `942f4d2`: 2 erros, com a
indicação de aplicar o 18). Nesta sessão já estavam a passar, porque o 18 já estava aplicado. Os testes não calculam
nem mostram as frações de janelas assinaladas: até aqui ninguém as viu.

### Decisões de interpretação, tomadas antes de calcular as frações

Este bloco foi escrito e registado no Git antes de qualquer cálculo das frações *a* e *s*, antes de escrever o script
e antes de qualquer leitura da coluna `deriva` com os dados reais. Nenhum destes pontos muda o desenho registado: são
leituras de passagens que o registo deixa abertas, ou pormenores de formato. Se algum vier a ser considerado desvio,
está declarado aqui, antes do resultado.

1. **Fonte da marca.** As frações leem a coluna `deriva` da vista (`mae >= mae_b0_puro`, calculada no PostgreSQL em
   precisão dupla, sem arredondar e sem margem), como pede a tarefa («a partir da vista»). Não se recalcula a marca em
   Python. Publica-se, à parte, o número de janelas com |`mae` − `mae_b0_puro`| ≤ 1e-12 (empates numéricos, em que a
   ordem das somas poderia mudar a marca); se houver alguma, diz-se quantas e de que grupo e período, mas a leitura
   continua a usar a marca da vista.
2. **Grupos.** O grupo A é a lista fixa do registo, por (tipo, modelo, horizonte): A_MOMENTUM, A_MOMENTUM_ACEL e
   A_MOMENTUM_GT na categoria a 1, 4 e 8 semanas; os mesmos 3 na cor a 1 semana; o A_MOMENTUM_ACEL no tecido a 1
   semana (13 séries). O grupo B são as outras 41 séries da vista. A lista não se recalcula a partir de
   `ml.comparacao_atributo`; o script só confirma, como informação, se a tabela atual dá as mesmas 13 séries com o
   limite inferior do IC de 95 % do ganho acima de 0 em 2019 (se não der, diz-se, e os grupos não mudam).
3. **Verificações antes de ler** (se alguma falhar, o script não grava os CSV nem aplica a regra, e o desvio
   declara-se aqui antes de qualquer outra execução): 2 724 janelas, 2 538 / 102 / 84 por período, 54 séries, todas com
   4 origens; os 6 modelos monitorizados (sem o A_B0_PURO); grupo A com 13 séries, 611 janelas em 2019 e 29 no período
   seguinte; grupo B com 41 séries, 1 927 e 55; no período seguinte, 5 janelas por série a 1 semana, 2 a 4 semanas e 0
   a 8 semanas nos 4 modelos sem GT, e nenhuma nos 2 modelos com GT. Como informação, sem bloquear: o `execucao_id` das
   janelas (o registo diz que todas as linhas são da execução 11) e o ponto 2.
4. **Frações.** *a* = janelas assinaladas do grupo A em 2019 ÷ 611; *s* = janelas assinaladas do grupo A no período
   seguinte (`2019-12-23_a_2020-02`) ÷ 29. As janelas de transição publicam-se, mas não entram em *a* nem em *s*. A
   regra aplica-se com aritmética inteira, para não depender de arredondamentos: H1 (*a* ≤ 0,25) confirma-se se
   4 × assinaladas ≤ 611, isto é, com 152 ou menos janelas assinaladas; H2 (*s* ≥ 0,50) confirma-se se
   2 × assinaladas ≥ 29, isto é, com 15 ou mais.
5. **Texto a publicar (fixado agora; o script preenche só os números).** As frações escrevem-se como «*k* de *n*
   janelas (*x*,*x* %)», com uma casa decimal. Por ordem:
   - leitura de H1 e H2, conforme o caso:
     - H1 e H2 confirmadas: «Com a regra fixa da P-08 (janelas de 4 origens; alerta quando o MAE do modelo é maior ou
       igual ao do sazonal ingénuo nas mesmas linhas), o mecanismo comporta-se como descrito: nas 13 séries em que o
       modelo bate a referência no agregado de 2019, ficam assinaladas *k* de 611 janelas de 2019 (*x* %), e no período
       de 2019-12-23 a 2020-02 ficam assinaladas *k* de 29 (*x* %). Não é validação: o resultado agregado desse
       período já era conhecido (o momentum foi pior do que o sazonal ingénuo a 1 e a 4 semanas nos três tipos), e são
       29 janelas sobrepostas.»
     - só H1 refutada: «Regra ruidosa com janelas de 4 origens: nas 13 séries em que o modelo bate a referência no
       agregado de 2019, a regra assinala *k* de 611 janelas de 2019 (*x* %), mais de 1 em cada 4, num período em que
       estes modelos batem a referência no agregado; em produção daria alarmes a mais. Fica como limitação e proposta
       para produção; a janela não se muda aqui.» Segue-se: «No período de 2019-12-23 a 2020-02 ficam assinaladas *k*
       de 29 janelas (*x* %); o resultado agregado desse período já era conhecido, por isso este número mostra o
       mecanismo e não valida a regra.»
     - só H2 refutada: «Regra pouco sensível: no período de 2019-12-23 a 2020-02, em que o agregado já era
       desfavorável, ficam assinaladas *k* de 29 janelas do grupo A (*x* %), menos de metade.» Segue-se: «Em 2019
       ficam assinaladas *k* de 611 janelas do grupo A (*x* %), dentro do limite de 1 em cada 4; as origens de 2019
       serviram para escolher os modelos, por isso esta taxa é otimista.»
     - H1 e H2 refutadas: as duas frases de leitura acima («Regra ruidosa…» e «Regra pouco sensível…»), por esta
       ordem, sem as frases que se lhes seguem.
   - sempre, a seguir: «Nada disto é prova nova: as linhas são as da avaliação publicada, as origens de 2019 serviram
     para escolher os sinais, a referência e os modelos (a taxa de 2019 é, por isso, otimista), e o resultado agregado
     do período seguinte já era conhecido.»
   - grupo B, só descritivo: «Nas outras 41 séries (grupo B), em que o modelo já não batia a referência no agregado de
     2019, ficam assinaladas *k* de 1 927 janelas de 2019 (*x* %) e *k* de 55 do período seguinte (*x* %); aí, um
     alerta quer dizer que o modelo não bate a referência, e não deriva.»
   - alcance: «A monitorização é retrospetiva, sobre as previsões guardadas, e não diz se a rutura de março de 2020
     seria assinalada: as previsões guardadas acabam nas semanas-alvo de fevereiro de 2020.»
6. **Primeiro alerta depois de 2019-12-16.** Para cada série do grupo A (todas têm janelas com a origem final depois de
   2019-12-16: pelo menos uma de transição), a `data_alerta` da primeira janela assinalada, por ordem da origem final,
   entre as de transição e as do período seguinte; «sem alerta» se não houver nenhuma. Publica-se com o período dessa
   janela e o número de janelas e de assinaladas depois da fronteira, só como descrição e nunca como «deteção».
7. **`G_monitorizacao_janelas.csv`.** As 2 724 linhas da vista, com todas as colunas da vista e a coluna `grupo` (A ou
   B) à frente, ordenadas por tipo, modelo, horizonte e origem final. Reais com a representação mais curta e exata
   (`repr` do Python, que reproduz o valor em precisão dupla), booleanos `t`/`f` e nulos vazios, como o `\copy … CSV`
   do psql nos `G_*.csv` existentes; cabeçalho, vírgula e fim de linha LF.
8. **`G_monitorizacao_resumo.csv`.** Colunas `nivel, grupo, periodo, tipo, modelo_codigo, horizonte, janelas,
   janelas_assinaladas, fracao_assinaladas, fracao_registada, primeiro_alerta`:
   - `nivel = serie`: uma linha por grupo × período × tipo × modelo × horizonte, nos 3 períodos (2019, transição,
     período seguinte) e nas 54 séries (162 linhas), incluindo as combinações com 0 janelas (os modelos com GT e o
     horizonte de 8 semanas no período seguinte), em que a fração fica vazia; `primeiro_alerta` é a `data_alerta` da
     primeira janela assinalada dessa célula (vazia se não houver). O primeiro alerta do ponto 6 é o da linha de
     transição da série, ou, se essa estiver vazia, o da linha do período seguinte.
   - `nivel = grupo`: uma linha por grupo e período (6 linhas), com tipo, modelo, horizonte e `primeiro_alerta`
     vazios; `fracao_registada` vale `a` na linha (A, 2019) e `s` na linha (A, período seguinte), e fica vazia nas
     outras.
9. **Resumo MD5.** Por tabela, uma consulta SELECT numa transação só de leitura (a mesma das P-11 e seguintes):
   `SELECT count(*), md5(coalesce(string_agg(md5(x::text), '' ORDER BY md5(x::text)), '')) FROM <tabela> x`. O
   resumo global é o MD5 das linhas `tabela:linhas:md5`. Lê-se antes e depois do cálculo, dentro do script, e também à
   parte (`--so-md5`) antes e depois da execução. Além das 8 tabelas das regras comuns, entram `dw.dim_modelo` e
   `dw.dim_data`, que a vista também lê, e a própria vista `dw.vw_monitorizacao_modelo`. Se os resumos de antes e de
   depois diferirem, o script não grava os CSV.
10. **Uma só execução.** O script corre uma vez com os dados reais e grava os CSV. Depois corre o teste de integração
    do script, que repete o mesmo cálculo sem gravar e compara com os CSV gravados. Não há variantes, nem outras
    janelas, margens ou métricas.

### Testes do código novo, vistos a falhar e depois a passar

Ainda sem nenhuma leitura da coluna `deriva` com os dados reais:

- com um esqueleto de `src/analise/experiencia_monitorizacao.py` (as funções levantam `NotImplementedError`), os testes
  unitários de `tests/unitarios/test_experiencia_monitorizacao.py` falharam: 21 falhas e 1 aprovado (o que só confere
  a lista de tabelas do resumo MD5); com o código, passam os 22;
- uma verificação por mutação mostrou que os testes apanham cada uma de seis mudanças (H1 com `<` em vez de `<=`; H2
  com `>` em vez de `>=`; sem a verificação das janelas do período seguinte por série; sem a contagem dos empates;
  primeiro alerta só no período seguinte, sem as janelas de transição; marca recalculada pelo MAE em vez de lida da
  vista): 1 falha em cada caso, e 22 aprovados com o código original;
- o teste de integração `tests/test_experiencia_monitorizacao_dw.py::test_csv_publicados_existem` falhou, porque os
  dois CSV ainda não existiam. Os outros dois testes de integração desse ficheiro repetem o cálculo com os dados reais
  e só correm depois da execução publicada (ponto 10).
