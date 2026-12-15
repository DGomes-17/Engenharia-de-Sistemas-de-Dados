# P-09 (E24) — Previsão por atributo no 2.º semestre de 2018, avaliação retroativa: resultados

Experiência pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)», registo
P-09; commits `8abf2e7` e `e722cf5`, de 14/12/2026). Código: `src/analise/experiencia_atributo_2018.py` e o parâmetro
`inicio_teste` de `src/analise/previsao.py` (commits `dadcae9`, `dabb36d`, `ce8afee`, `79e3835` e `c53ee18`, todos
posteriores ao registo). Testes: `tests/unitarios/test_experiencia_atributo_2018.py` e
`tests/unitarios/test_previsao_inicio_teste.py` (unitários, dados sintéticos) e `tests/test_fase6_inicio_teste.py`
(integração, só leitura do DW principal).

O período de 2018-07-02 a 2018-12-31 nunca foi usado como teste nem na escolha dos sinais, mas **não é virgem**: foi
treino e padronização das previsões de 2019, as suas intensidades são o sazonal ingénuo dos alvos de 2019, entrou nas
regressões explicativas do Google Trends e na persistência dos alertas por atributo, e os cortes de 2018 já foram usados
ao nível do produto (P-06). É uma avaliação retroativa de um desenho escolhido com um período posterior, e **não uma
validação independente**.

## Decisões de interpretação, tomadas antes de correr com os dados reais

Esta secção foi escrita e registada no Git antes da execução da experiência com os dados do DW. Até esse commit, o
código da experiência só tinha corrido com dados sintéticos; com os dados reais só tinham corrido os testes de
regressão e anti-fuga (`tests/test_fase6_inicio_teste.py`), que não calculam nenhuma previsão nem métrica de 2018, e o
`verificar_fase6`. Nenhum destes pontos muda o desenho registado: são leituras de passagens que o registo deixa abertas,
e quase todas já estão no código dos commits anteriores.

1. **Leitura.** `--data-referencia 2020-02-24` (o valor por omissão), igual à `data_referencia` de `analise.previsao`
   e de `analise.tendencias` em `ctl.watermark` (consulta de 15/12, 10:15 UTC). A consulta é a da etapa `previsao`
   (`src/main_analise.py:232-236`), numa transação `READ ONLY`.
2. **Semanas depois do último alvo.** O script corta a leitura na semana de 2019-02-25 (alvo a 8 semanas da última
   origem) antes de chamar `prever`. As previsões das origens de 2018 não mudam: a seleção dos termos e a padronização
   usam só as semanas anteriores a 2018-07-02, o treino de cada reajuste só usa alvos anteriores ao corte, e a escala do
   MASE é acumulada (só usa semanas até à origem − 7). O teste unitário
   `test_semanas_depois_do_ultimo_alvo_nao_mudam_as_previsoes` confirma-o com dados sintéticos (previsões e métricas
   iguais bit a bit). Não é uma mudança do desenho: `prever` corre com `com_ets=False` e `inicio_teste = 2018-07-02`,
   como no registo.
3. **Origens depois de 2018-12-31.** `prever` também produz origens de 2019-01-07 em diante (rótulo `depois_do_teste`,
   com a seleção e a padronização de 2018). Descartam-se antes das métricas e não se gravam, como diz o registo.
4. **Classes por tipo.** As comparações (ganho > 0, `ic95_inf` > 0, ganho face ao `A_B0_CONST` ≤ 0) fazem-se em
   precisão dupla, sem arredondar e sem margem. Os números do texto arredondam-se a 3 casas; o CSV tem a precisão
   total. Um tipo com ganho > 0 e sem IC (só aconteceria com um único bloco de 28 dias) conta como «a favor sem
   significância»; com 27 origens há 7 blocos, por isso este caso não é esperado.
5. **Qualificador de nível.** «Tipo a favor» quer dizer as duas classes a favor (com e sem significância). Compara-se o
   `ganho_vs_b0_const` do `A_MOMENTUM` a 1 semana, nas mesmas linhas, com 0. O «viés do B0 no período» que se publica
   ao lado é o `vies` do `A_B0_PURO` a 1 semana em cada tipo (escala da intensidade, como em `avaliacao.metricas`); o
   viés a 4 e 8 semanas fica no CSV, como descritivo.
6. **Uma só execução.** A execução publicada é a primeira que grava o CSV. Se o script parar antes de gravar (por
   exemplo, uma falha de ligação), o erro fica documentado e repete-se o mesmo comando: não há resultado entre os quais
   escolher. Depois de gravado o CSV, não se volta a correr, nem para confirmar.
7. **Contagens estimadas no registo.** Os termos (22, 10 e 24) e as linhas a 1 semana (cerca de 500, 250 e 460) eram
   estimativas por consulta. Publicam-se os números obtidos; uma diferença não é um desvio e não muda a regra.
8. **Resumo MD5 (regras comuns).** Antes e depois da execução, as 8 tabelas das regras comuns, com o comando da P-21
   (`resultados_a8.md`, «Resumo MD5»): `count(*)` e `md5(coalesce(string_agg(x::text, E'\n' ORDER BY x::text), ''))`
   de cada tabela, numa sessão com `default_transaction_read_only = on` e uma transação `REPEATABLE READ READ ONLY`, e o
   MD5 das 8 linhas como resumo global. Os dois resumos têm de coincidir.
9. **Ambiente.** Os testes de regressão e a experiência correm no mesmo ambiente (`OMP_NUM_THREADS=2`, porque a máquina
   tem outros processos a correr), com o Python do `.venv` (o do `requirements.lock`). Se o teste de regressão bit a bit
   passa nesse ambiente, as previsões das regressões e do B0 não dependem do número de fios de execução.
10. **Descritivos.** Os horizontes de 4 e 8 semanas, os outros 5 modelos e as outras métricas publicam-se no CSV e numa
    tabela curta, sem leitura.

## Verificações antes de correr (registadas)

Feitas a 15/12/2026, no *worktree* `exp-atributo2018` (commit `4fad334`, sem alterações), com `OMP_NUM_THREADS=2`:
- **Unitários** (`tests/unitarios/test_experiencia_atributo_2018.py` e `tests/unitarios/test_previsao_inicio_teste.py`,
  dados sintéticos): 30 aprovados, em 22,8 s.
- **Regressão e anti-fuga** (`tests/test_fase6_inicio_teste.py`, integração, só leitura do DW principal numa transação
  `READ ONLY`; das 10:15:48 às 10:17:40 UTC): 4 aprovados, em 109,8 s.
  - `test_omissao_reproduz_fact_previsao_bit_a_bit`: com os valores por omissão, as 47 446 previsões por atributo saem
    iguais às de `dw.fact_previsao`, bit a bit no B0 e nas regressões;
  - `test_omissao_reproduz_o_ets_na_maquina_que_gerou_o_dw`: o `A_ETS` também sai igual bit a bit nesta máquina;
  - `test_omissao_reproduz_comparacao_atributo`: as 126 linhas de `ml.comparacao_atributo` saem iguais, IC incluídos;
  - `test_inicio_2018_nao_usa_semanas_desde_o_inicio`: com o início em 2018-07-02, mudar a intensidade, o momentum, a
    aceleração e o GT de todas as semanas desde esse início não muda os termos selecionados nem os desvios-padrão da
    padronização. Este teste não calcula previsões nem métricas de 2018.
- **`verificar_fase6`** (só leitura; 10:17:37 a 10:17:56 UTC): **13/13**, saída 0.
