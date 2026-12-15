# P-11 (E33) — Curva de limiares dos alertas: resultados

Experiência descritiva pré-registada em `docs/ideias.md` (secção «Pré-registo do programa de excelência (P-08 a P-23)»,
registo P-11 e «Regras comuns às P-11, P-12 e P-14 a P-18»; commits `8abf2e7` e `e722cf5`). Código:
`src/analise/experiencia_limiares.py`; testes: `tests/unitarios/test_experiencia_limiares.py` (unitários) e
`tests/test_experiencia_limiares_dw.py` (integração, só leitura).

Os limiares oficiais (P90 no produto, |z| ≥ 3 no atributo) ficam como estão, seja qual for o resultado (ADR-0009). A
curva descreve dados já vistos (cortes de 2019; semanas com *z* de 2018-06-04 a 2020-02-17) e não é uma validação.

## Decisões de interpretação, tomadas antes de correr com os dados reais

Este ficheiro foi escrito e registado no Git antes da primeira execução com os dados do DW. O código e os testes só
tinham corrido com dados sintéticos. Nenhum destes pontos muda o desenho registado: são leituras de passagens que o
registo deixa abertas. Se algum vier a ser considerado desvio, está declarado aqui, antes do resultado.

1. **«com o mínimo e o máximo por corte» (desenho do produto).** A frase admite duas leituras: só a percentagem de
   produtos marcados ou todas as medidas da lista. Publicam-se o mínimo e o máximo por corte das três proporções
   (precisão, cobertura e fração de produtos marcados), o que cobre as duas leituras. As contagens (alertas e
   verdadeiros positivos) ficam só agregadas. Um corte sem alertas num limiar não tem precisão definida e não entra no
   mínimo nem no máximo da precisão.
2. **Frase do produto («vai de *a* a *b*»).** *a*, *c* e *e* são os valores do M2 em P = 0,80; *b*, *d* e *f* são os
   valores em P = 0,95, com os 4 cortes juntos (Σ verdadeiros ÷ Σ alertas, Σ verdadeiros ÷ Σ top-10 %, Σ alertas ÷ Σ
   produtos). A precisão e a cobertura escrevem-se em percentagem, com uma casa decimal, como no texto do registo
   («33,1 %»). Se alguma das três curvas do M2 não for monótona, este ficheiro diz onde, mas a frase não muda.
3. **A1 com *lift* indefinido.** Se num limiar e num sentido não houver *lift* calculável (sem alertas avaliáveis ou
   taxa de base nula), conta como falha da condição «*lift* ≥ 2» e diz-se «sem *lift* calculável».
4. **A2.** «Maior» é estrito: taxas iguais não contam. A comparação usa a linha L = 3,00 da curva (todos os tipos)
   contra a linha dos quase-alertas (todos os tipos).
5. **Cobertura semanal.** Calcula-se por tipo e no total, por sentido, só nas linhas da curva; nas linhas dos
   quase-alertas fica vazia («mostrada só dentro da curva»). O denominador (semanas com *z* e *z* futuro seguidas de um
   desvio ≥ 1 MAD nesse sentido) não depende de L.
6. **Quase-alertas.** As semanas com |*z*| ≥ 3 ficam com `alerta` nulo e saem da comparação, mas o seu crescimento
   continua na série, na linha de base e na média futura das outras semanas, como em `persistencia_por_semana`.
7. **Divergências entre o percentil e a classe oficial.** Contam-se por modelo e corte, só nos produtos com
   `valor_real` (o âmbito dos dados do registo), e separam-se pelo lado da divergência (só percentil ≥ 0,90; só classe
   oficial). A tabela por modelo e corte fica neste ficheiro; o CSV do produto tem o total por modelo na linha
   «P90 oficial» (`n_diferem_percentil_p90`).
8. **«Reproduzem-se exatamente» (verificações antes de ler).** Inteiros iguais e reais com diferença absoluta
   ≤ 10⁻¹²; publica-se a maior diferença encontrada (espera-se 0). Se as verificações falharem, o script não grava os
   CSV nem aplica as leituras.
9. **Resumo MD5 (regras comuns).** Por tabela, uma consulta SELECT:
   `SELECT count(*), md5(coalesce(string_agg(md5(x::text), '' ORDER BY md5(x::text)), '')) FROM <tabela> x`
   (linha inteira, independente da ordem física). O resumo global é o MD5 das linhas `tabela:linhas:md5`, calculado em
   Python. Regista-se antes e depois da execução, dentro do script e também por comandos à parte.
10. **Formato dos CSV.** Como os `G_*.csv` exportados pelo `gerar_anexo_g.py`: cabeçalho, vírgula, fim de linha LF,
    reais com a representação mais curta e exata (sem «.0» nos inteiros) e nulos vazios.
11. **Modelos do catálogo.** A leitura de `dw.fact_previsao` junta `dw.dim_modelo` com `nivel = 'produto'` e
    `versao = 1`, como a etapa `deteccao` de `src/main_analise.py` quando grava as previsões. Hoje só existe a versão 1
    dos 5 modelos (consulta a `dw.dim_modelo`, sem olhar para as previsões).

### Testes vistos a falhar (retoma)

O trabalho foi interrompido por limite de utilização depois de escrito o código e os testes, e antes de qualquer commit
e de qualquer execução com os dados reais (não havia CSV gravados nem testes de integração na cache do pytest). Na
retoma, antes de correr com os dados do DW:

- sem o módulo `src/analise/experiencia_limiares.py`, os testes unitários falham na recolha (`ImportError`); com ele,
  passam;
- uma verificação por mutação mostrou que dois pormenores não estavam cobertos (o alvo com empates no quantil 0,9 e o
  desvio de exatamente 1 MAD na cobertura semanal). Acrescentámos dois testes, vistos a falhar com as mutações
  (`>=` trocado por `>`) e a passar com o código original: 31 testes unitários aprovados.

## Resultados

(Preenchido depois da execução.)
