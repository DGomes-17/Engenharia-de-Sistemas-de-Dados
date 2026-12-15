# P-12 (E34) — Intervalos de previsão empíricos do M2, com cobertura medida: resultados

Experiência pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)», registo
P-12 e «Regras comuns às P-11, P-12 e P-14 a P-18»; commits `8abf2e7` e `e722cf5`). Código:
`src/analise/experiencia_intervalos.py`; testes: `tests/unitarios/test_experiencia_intervalos.py` (unitários, dados
sintéticos) e `tests/test_experiencia_intervalos_dw.py` (integração, só leitura).

O registo já dizia, antes de correr, que se espera em 2019 uma cobertura abaixo da nominal (as coortes de 2019 venderam
mais do que o histórico, e o viés global do produto é negativo): a expectativa não é cega. Os 8 cortes já serviram para
as métricas pontuais (P-05 e P-06), e o resultado não é uma validação independente.

## Decisões de interpretação, tomadas antes de correr com os dados reais

Esta secção foi escrita e registada no Git antes da primeira execução com os dados do DW. O código e os testes só
tinham corrido com dados sintéticos; com os dados reais só se tinham feito duas consultas de contagem (linhas do M2 em
`dw.fact_previsao` por corte, e `n_treino`/`n_teste` de `ml.avaliacao_deteccao`), para confirmar que só há previsões
oficiais do M2 nos 4 cortes de 2019 (537, 524, 486 e 340 produtos; 2 sem alvo no corte de 2019-10-01). Nenhum destes
pontos muda o desenho registado: são leituras de passagens que o registo deixa abertas.

1. **Parte B (atributo).** O registo diz que é opcional («só depois de fechada a parte A; se não correr, o relatório diz
   "não executada"»). Não se executa: o relatório diz «não executada». Não é um desvio.
2. **Cobertura média.** Média aritmética simples das coberturas dos 4 cortes de cada período (sem pesos por *n*),
   calculada com frações exatas (contagens inteiras) para a comparação com as bandas. As bandas são fechadas:
   [75 %; 85 %] no intervalo de 80 % e [92,5 %; 97,5 %] no de 95 %. Um ponto em cima do limite conta como dentro.
3. **Ligação à deriva.** Só quando a classe é «cobre menos», com as falhas dos 4 cortes juntas (contagens somadas). Os
   limites são fechados e exatos: acima/total ≥ 2/3 dá a frase das vendas acima; acima/total ≤ 1/3 dá a das vendas
   abaixo; entre os dois, a frase sem assimetria. A mesma regra aplica-se ao intervalo de 95 % («a mesma regra, com a
   banda [92,5 %; 97,5 %]»), como leitura secundária.
4. **Produtos sem alvo.** Os limites calculam-se para todos os produtos do teste, mas as métricas usam só os que têm
   `alvo_d14_d84` (no corte de 2019-10-01, 338 de 340).
5. **Fatores e^q.** Publicam-se e^{q_inf} e e^{q_sup} de cada corte e nível. Como o intervalo se constrói em log1p, o
   fator é exato para 1 + ŷ e aproximado para ŷ quando ŷ é pequeno.
6. ***Interval score* relativo.** Média do IS no corte dividida pela média de y dos produtos com alvo desse corte.
7. **Verificações antes de ler.** (a) 2019: as previsões pontuais do M2 recalculadas são iguais às de
   `dw.fact_previsao` com diferença absoluta máxima ≤ 1e-9 (o limite registado), sem produtos em falta de nenhum dos
   lados; (b) 2019: a classe ŷ ≥ `np.quantile(previsões fora da dobra, 0.9)` é igual a `classe_alerta` em todos os
   produtos; (c) 2018: `n_teste`, WAPE, Spearman, precisão no top-10 %, sMAPE e RMSE do M2 recalculados são iguais aos
   de `ml.avaliacao_deteccao`, variante `retroativo_2018`, com diferença absoluta ≤ 1e-9 (a tolerância de
   `experiencia_robustez.py`). Se alguma falhar, o script não grava o CSV nem aplica a leitura, e o resultado fica por
   ler até se perceber a causa.
8. **Resumo MD5 (regras comuns).** Por tabela, uma consulta SELECT:
   `SELECT count(*), md5(coalesce(string_agg(t::text, E'\n' ORDER BY t::text), '')) FROM <tabela> t` (linha inteira,
   independente da ordem física). O resumo global é o MD5 das linhas `tabela;linhas;md5`, calculado em Python. O script
   regista-o no início (antes de ler as variáveis) e no fim (depois de calcular tudo), numa ligação com
   `default_transaction_read_only=on`.
9. **Formato do CSV.** Como os `G_*.csv`: cabeçalho, vírgula, fim de linha LF, reais com a representação mais curta e
   exata (precisão total). Ficheiro: `docs/relatorio/anexos/repositorio/G_intervalos_previsao.csv`.
10. **Ambiente de execução.** A execução real corre com o ambiente por omissão (sem `OMP_NUM_THREADS`), como a análise
    oficial, para que as previsões do HistGradientBoosting sejam as mesmas. Os testes unitários, só com dados
    sintéticos, podem correr com `OMP_NUM_THREADS=1` (a máquina estava partilhada por várias execuções em paralelo).
11. **Modelo.** A leitura de `dw.fact_previsao` junta `dw.dim_modelo` com `codigo = 'P_M2_TALOES'` e
    `nivel = 'produto'`, e `atributo_key = -2` (o membro «não aplicável» do nível produto).

### Testes vistos a falhar (retoma)

O trabalho foi interrompido por limite de utilização depois de escrito o código e os testes, e antes de qualquer commit
e de qualquer execução com os dados reais (não havia CSV gravado). Na retoma, antes de correr com os dados do DW, os
testes unitários correram contra um esqueleto do módulo, com as mesmas constantes e o corpo de cada função substituído
por `raise NotImplementedError`: 23 falharam e 1 passou (`test_desenho_registado`, que só confere as constantes do
desenho, mantidas no esqueleto). Com o módulo completo, passam todos.
