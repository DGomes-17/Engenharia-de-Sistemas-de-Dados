# Resultados da P-21 (E31, `a8`): recálculo do alvo e do *bootstrap* no sistema final

**Registo:** `docs/ideias.md`, «P-21 — Recálculo do alvo e do *bootstrap* no sistema final, por um caminho de código separado», nos commits `8abf2e7` e `e722cf5` (14/12/2026), anteriores ao primeiro commit do script (`777e35a`).
**Data da execução:** 2026-12-14, das 23:43:09 às 23:46:26 UTC (relógio da máquina); a transação de leitura abriu às 23:43:45 UTC (relógio do servidor do DW).
**Commit do script:** `d024f6f` (ramo `exp-a8`, a partir de `e722cf5`).
**Natureza:** verifica a implementação, não as definições nem o desenho. O `a8` usa as mesmas definições e foi escrito pelo grupo, que conhece o código que verifica: **não é uma verificação independente**.

## Comando e ambiente

```sh
cd C:/Users/<utilizador>/wt/exp-a8
.venv/Scripts/python.exe docs/auditoria/a8_numeros_finais.py              # verificação (só leitura)
.venv/Scripts/python.exe docs/auditoria/a8_numeros_finais.py --autoteste  # funções puras, dados sintéticos
```

- Python 3.14.7, NumPy 2.5.4 (a do `requirements.lock` e da execução de 10/12; o script recusa correr com outra versão), SQLAlchemy 2.1.8, psycopg2 2.9.13; PostgreSQL 16.15 no contentor do DW.
- O script importa do projeto só `src.config` e `src.utils.bd`. Não importa `src.analise` nem o pandas, e não volta a treinar.
- A sessão abre com `default_transaction_read_only = on`. Todas as leituras correm numa só transação `REPEATABLE READ READ ONLY`. Antes de ler, o script confirma `current_database()` = `visuelle_dw` e `transaction_read_only` = `on`.
- A execução correu a partir da cópia de trabalho, antes dos commits do código. O *hook* do primeiro commit (o do autoteste a falhar) ainda corria os testes unitários quando a sessão parou por limite de utilização, e esse commit não chegou a entrar. Os dois commits do código (`777e35a` e `d024f6f`) foram feitos na retoma, a 15/12, com o conteúdo que tinha corrido: no momento da execução, `git hash-object docs/auditoria/a8_numeros_finais.py` dava `e3aa4107a063743e55b5874da0b8d6bc5ef6dafc`, e é esse o blob do ficheiro em `d024f6f` (`git rev-parse d024f6f:docs/auditoria/a8_numeros_finais.py`). Não voltámos a correr a verificação: a execução publicada é a única.
- **Tempo de execução:** 3 min 16 s de relógio (`time`). Pelas contas do script: leitura 31,2 s, B 13,3 s, C 119,4 s, total 167,4 s. A máquina tinha outras experiências a correr em paralelo, por isso estes tempos são um majorante.

## Resumo MD5 antes e depois (regras comuns)

Por SELECT, numa transação só de leitura: `count(*)` e `md5(coalesce(string_agg(x::text, E'\n' ORDER BY x::text), ''))` de cada tabela.

| Tabela | Linhas | MD5 antes (23:42:20 UTC) | MD5 depois (23:47:02 UTC) |
|---|---:|---|---|
| `dw.fact_previsao` | 56 881 | `cac251f7a45ed1e88875d60cee525a6d` | `cac251f7a45ed1e88875d60cee525a6d` |
| `dw.fact_tendencia_atributo` | 13 685 | `3783d3396d876b7938a40d55c68a6d5f` | `3783d3396d876b7938a40d55c68a6d5f` |
| `ml.avaliacao_deteccao` | 76 | `1ba7fe8ce446834bf9900e698904c8cb` | `1ba7fe8ce446834bf9900e698904c8cb` |
| `ml.antecedencia_deteccao` | 5 | `79e165cfbee2d56de86bbc3ad6f7cc30` | `79e165cfbee2d56de86bbc3ad6f7cc30` |
| `ml.persistencia_alertas` | 8 | `387c39ce770818b06178ee53bc0b37f2` | `387c39ce770818b06178ee53bc0b37f2` |
| `ml.comparacao_atributo` | 126 | `0b30416b4e9c2c9bd915fe452e35e0ab` | `0b30416b4e9c2c9bd915fe452e35e0ab` |
| `ml.robustez_deteccao` | 28 | `78733fe332bdd754ca6720f8711d9517` | `78733fe332bdd754ca6720f8711d9517` |
| `ml.robustez_leitura` | 7 | `ea53884d1f46db05165617af3c9cbca8` | `ea53884d1f46db05165617af3c9cbca8` |
| **resumo global** (MD5 das 8 linhas) | | `abfccb820b90f610d6f875550562a7fd` | `abfccb820b90f610d6f875550562a7fd` |

**Os dois resumos coincidem.** Na retoma, a 15/12 às 03:35:07 UTC (hora do servidor), o mesmo comando voltou a dar os mesmos 8 MD5 e o mesmo resumo global (`abfccb820b90f610d6f875550562a7fd`): o DW não mudou desde a execução. Comando usado nas três vezes (a partir da raiz do *worktree*):

```sh
.venv/Scripts/python.exe - <<'EOF'
import hashlib
from sqlalchemy import text
from src.config import carregar_config
from src.utils.bd import criar_engine
TABELAS = ["dw.fact_previsao", "dw.fact_tendencia_atributo", "ml.avaliacao_deteccao", "ml.antecedencia_deteccao",
           "ml.persistencia_alertas", "ml.comparacao_atributo", "ml.robustez_deteccao", "ml.robustez_leitura"]
e = criar_engine(carregar_config().dw, connect_args={"options": "-c default_transaction_read_only=on"})
with e.connect() as c:
    c.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"))
    base, ro, agora = c.execute(text("SELECT current_database(), current_setting('transaction_read_only'), now()")).one()
    assert base == "visuelle_dw" and ro == "on", (base, ro)
    linhas = []
    for t in TABELAS:
        n, h = c.execute(text(f"SELECT count(*), md5(coalesce(string_agg(x::text, E'\\n' ORDER BY x::text), '')) "
                              f"FROM {t} x")).one()
        linhas.append(f"{t}\t{n}\t{h}")
    c.rollback()
e.dispose()
print(f"# {agora} (hora do servidor)")
print("\n".join(linhas))
print("resumo global (md5 das 8 linhas):", hashlib.md5("\n".join(linhas).encode()).hexdigest())
EOF
```

## 1. Estado lido

Contagem e soma de `hashtext(linha::text)` das 8 tabelas que o `a8` lê, na mesma transação das leituras (`docs/auditoria/evidencias/a8_estado_lido.csv`).

| Tabela | Linhas | Soma de `hashtext` |
|---|---:|---:|
| `dw.fact_previsao` | 56 881 | 123 701 650 697 |
| `dw.fact_compra` | 3 150 684 | −417 044 318 170 |
| `dw.dim_produto` | 5 579 | −149 143 295 830 |
| `dw.dim_modelo` | 26 | 6 154 497 782 |
| `dw.dim_data` | 2 922 | 131 539 082 646 |
| `ml.variaveis_produto_d14` | 5 577 | −135 978 599 135 |
| `ml.avaliacao_deteccao` | 76 | −1 412 960 939 |
| `ml.robustez_deteccao` | 28 | −1 629 199 654 |

## 2. Resultados

Os números verificados estão em `docs/auditoria/evidencias/a8_verificacao.csv` (152 linhas: valor no DW, valor recalculado e diferença máxima). As 20 sementes da parte C estão em `a8_sementes.csv`. A lista de discrepâncias da parte A está em `a8_alvo_discrepancias.csv`: só tem o cabeçalho, porque não houve nenhuma. A saída de consola da execução, tal como saiu, está em `a8_saida_execucao.out`.

### A — alvo e datas

O alvo foi recalculado em SQL, de `dw.fact_compra` e `dw.dim_produto`, para os 5 577 produtos com `data_lancamento_ref`.

| Comparação | Linhas | Diferentes | Máx. \|Δ\| | Soma no DW | Soma recalculada | Nulos (DW / recalc.) |
|---|---:|---:|---:|---:|---:|---:|
| `valor_real` de `dw.fact_previsao` (nível produto) = alvo recalculado | 9 435 | 0 | 0 | 3 340 615 | 3 340 615 | 10 / 10 |
| `valor_real` igual nos 5 modelos de cada produto | 1 887 produtos | 0 | 0 | — | — | — |
| `alvo_d14_d84` de `ml.variaveis_produto_d14` = alvo recalculado | 5 577 | 0 | 0 | 1 698 750 | 1 698 750 | 2 / 2 |
| `data_lancamento` de `ml.variaveis_produto_d14` = `dw.dim_produto.data_lancamento_ref` | 5 577 | 0 | 0 dias | — | — | — |

Os 1 887 produtos de `dw.fact_previsao` têm todos 5 modelos. Os 10 nulos são os 2 produtos do corte de 2019-10-01 sem alvo, nos 5 modelos.

### B — IC de M2 − M0 na WAPE de 2019 (semente 0, 2 000 réplicas)

O IC foi refeito a partir das previsões guardadas em `dw.fact_previsao`: 1 885 produtos (537, 524, 486 e 338 por corte), com 13, 13, 14 e 10 semanas de lançamento por corte. Nenhum produto ficou sem par M0/M2, e o `valor_real` é o mesmo nas linhas do M0 e do M2.

| Número | `ml.robustez_deteccao` | Recalculado | \|Δ\| |
|---|---:|---:|---:|
| `diferenca` | −0.06413675881869702 | −0.06413675881869702 | 0 |
| `ic95_inf` | −0.09686427413151852 | −0.09686427413151852 | 0 |
| `ic95_sup` | −0.04117240715774185 | −0.04117240715774185 | 0 |
| `n_cortes` | 4 | 4 | 0 |
| `n_teste` | 1 885 | 1 885 | 0 |
| `cortes_a_melhor` | 4 | 4 | 0 |

WAPE por corte (descritivo), recalculada a partir de `dw.fact_previsao`:
- M0: 0,6563; 0,4934; 0,4459; 0,3645;
- M2: 0,5778; 0,4167; 0,3966; 0,3126.

### C — variação de Monte Carlo (sementes 1 a 20, 2 000 réplicas cada; descritiva)

| Semente | `ic95_inf` | `ic95_sup` |
|---:|---:|---:|
| 1 | −0.09520400912070938 | −0.04211025137109985 |
| 2 | −0.09671594541470115 | −0.042988877720889634 |
| 3 | −0.09537445828446929 | −0.041477207538607966 |
| 4 | −0.09468790637977945 | −0.042190847660728496 |
| 5 | −0.09597233398500876 | −0.041353290302386124 |
| 6 | −0.09629465049906848 | −0.040884149430349855 |
| 7 | −0.09712348609059722 | −0.04097899511908676 |
| 8 | −0.09539335974402789 | −0.041166901206695874 |
| 9 | −0.09556677949076928 | −0.041634598696580545 |
| 10 | −0.09631343260443888 | −0.04102997378609152 |
| 11 | −0.09811492570101457 | −0.040689886030084194 |
| 12 | −0.09234769156731663 | −0.04136387502941925 |
| 13 | −0.0943045130124838 | −0.041002019826346534 |
| 14 | −0.09474049750313382 | −0.041087234403673095 |
| 15 | −0.09563606326713311 | −0.04099878642498421 |
| 16 | −0.09651066866843938 | −0.040769611274131194 |
| 17 | −0.09578568359657683 | −0.0408263916107063 |
| 18 | −0.09363472170642098 | −0.04137437479478956 |
| 19 | −0.09481573475781477 | −0.0421730444139419 |
| 20 | −0.0948053167850607 | −0.041493706989866284 |
| **mínimo** | **−0.09811492570101457** (semente 11) | **−0.042988877720889634** (semente 2) |
| **máximo** | **−0.09234769156731663** (semente 12) | **−0.040689886030084194** (semente 11) |

### D — coerência das 28 linhas de `ml.robustez_deteccao` (não é um recálculo)

Em cada uma das 28 linhas, o script verificou 5 números: `media_a`, `media_b`, `diferenca` = `media_a` − `media_b`, `n_cortes` e `cortes_a_melhor`. As médias por corte vêm de `ml.avaliacao_deteccao`: `retroativo_2018` em 2018; em 2019, `oficial` para os modelos do catálogo e `referencia_2019` para as duas referências. Os 140 números coincidem: **máx. |Δ| = 0**, ou seja, os reais são iguais bit a bit (a tolerância registada era 1e-9) e os inteiros são exatos. Todas as linhas têm 4 cortes.

## 3. Aplicação mecânica da regra de leitura

| Parte | Condição registada | Números | Leitura |
|---|---|---|---|
| A | «igual» se não houver nenhuma diferença, nem nos valores nem nos nulos (tolerância 0) | 0 diferentes em 9 435 linhas de `dw.fact_previsao` (nulos 10 = 10); 0 em 1 887 produtos (5 modelos iguais); 0 em 5 577 linhas de `ml.variaveis_produto_d14` (nulos 2 = 2); 0 em 5 577 datas | **igual** |
| B | «reprodução exata» se \|Δ\| = 0 em `diferenca`, `ic95_inf` e `ic95_sup` e os três inteiros coincidem | \|Δ\| = 0; 0; 0. `n_cortes` 4 = 4, `n_teste` 1 885 = 1 885, `cortes_a_melhor` 4 = 4 | **reprodução exata** |
| C | «IC estável à semente» se `ic95_sup` < 0 nas 20 sementes | `ic95_sup` < 0 em 20 de 20 (o maior é −0,0407, na semente 11) | **IC estável à semente** |
| D | «coerente» se as 28 linhas cumprem (reais com \|Δ\| ≤ 1e-9, inteiros exatos) | 28 de 28; máx. \|Δ\| = 0 | **coerente** |

As quatro previsões registadas confirmaram-se: A sem diferenças, B igual bit a bit, C com o limite superior abaixo de 0 nas 20 sementes e D coerente. Não houve discrepâncias para investigar, e nenhum número publicado muda. Como diz o registo, a parte C é descritiva e não muda a leitura da P-05.

**Texto a publicar** (uma linha no §8.5 e outra no F.6, como prevê o registo; a integração adapta-o ao sítio):

> Verificação P-21 (`a8`, 14/12/2026). Recalculámos dois números por um caminho de código separado: SQL e NumPy, sem importar `src.analise` e sem voltar a treinar. Os valores publicados já eram conhecidos, por isso a verificação só os podia reproduzir ou não. A bateria já confirmava que `valor_real` = `alvo_d14_d84` e que `diferenca` = `media_a` − `media_b`. O alvo de cada produto, recalculado em SQL a partir de `dw.fact_compra`, é **igual** ao do DW nas 9 435 linhas de nível produto de `dw.fact_previsao`, nos 5 577 produtos de `ml.variaveis_produto_d14` e nas datas de lançamento (0 diferenças, nulos incluídos). Refeito a partir das previsões guardadas no DW, o IC de 95 % de M2 − M0 na WAPE de 2019 tem **reprodução exata**: −0,064 [−0,097; −0,041], com |Δ| = 0 em `diferenca`, `ic95_inf` e `ic95_sup` e os inteiros iguais. O IC é **estável à semente** (leitura descritiva): com as sementes 1 a 20, o limite superior fica sempre abaixo de 0, entre −0,0430 e −0,0407. As 28 linhas de `ml.robustez_deteccao` são **coerentes** com as métricas por corte de `ml.avaliacao_deteccao`. O IC de 2018 não foi refeito, porque as previsões de 2018 não estão no DW. Esta verificação não é independente: usa as mesmas definições e foi escrita pelo grupo, que conhece o código que verifica.

**O que mais se publica** (pelo registo, «O que se publica»; a integração propaga): no ponto «Pré-registo interno» do §9.2.5, uma frase sobre o carimbo do PR #11. O conteúdo está no registo: criado a 2026-12-10 às 18:33:58 UTC, num repositório privado, antes do commit `3aa22b5` e da execução 92. Essa frase não é resultado desta verificação: o carimbo já era conhecido.

## 4. Testes do script

O registo diz que o `a8` não entra na bateria de testes. Por isso, as funções puras (segunda-feira da semana, numeração dos grupos pela primeira ocorrência, linhas por grupo, WAPE, *bootstrap*, estimativa pontual, IC, comparação com nulos, contagem de cortes melhores, escolha da variante e as quatro regras de leitura) têm um `--autoteste` no próprio script, só com dados sintéticos e sem bases. O autoteste não compara com `src.analise`: verifica o que o registo descreve.
- **Visto a falhar:** commit `777e35a`, com as funções por implementar, falhou nos 21 casos (`NotImplementedError`; saída 1). Na retoma, antes desse commit, voltámos a correr o autoteste dessa versão e vimos as mesmas 21 falhas.
- **Depois a passar:** commit `d024f6f` passa nos 21 casos. Na primeira execução depois de implementar as funções, um caso ainda falhou: um grupo sintético com y = 0 dava NaN, e NaN ≠ NaN em `np.array_equal`. O defeito estava nos dados sintéticos do teste, não no código: corrigiram-se os dados e o código ficou igual. A correção vê-se no diff de `777e35a` para `d024f6f`: no primeiro corte sintético, o segundo valor de `y` passou de 0 para 2.

## 5. Desvios ao registo

**Não houve desvios ao desenho registado.** Nenhum ponto se revelou inexequível. Os pontos que o registo não fixava resolveram-se assim, antes de correr e sem ver resultados (estão no código do commit `d024f6f`):
1. **«Nível produto»** de `dw.fact_previsao` = linhas cujo `dim_modelo.nivel` = `'produto'`. O corte é a data de `data_corte_treino_key`.
2. **«Cortes certos» na parte D:** os cortes comuns ao par (variante, modelo) de a e ao de b em `ml.avaliacao_deteccao`. «Melhor» é estrito: WAPE menor; Spearman e precisão no top-10 % maiores. É a mesma regra da parte B («cortes em que a WAPE do M2 é menor»).
3. **Comparações com nulos na parte A:** nulo contra nulo é igual. Nulo contra valor, ou produto sem recálculo, conta como discrepância, com diferença infinita.
4. **Estado lido:** soma de `hashtext(linha inteira::text)`, como em `docs/auditoria/e2e/impressao.py`, na mesma transação das leituras.
5. **Nomes das saídas `a8_*.csv`:** `a8_verificacao.csv`, `a8_estado_lido.csv` e `a8_sementes.csv`, mais `a8_alvo_discrepancias.csv`, para a lista que a regra A pede (vazia).

**Diferenças face ao modelo genérico da tarefa** (não são desvios ao registo, que prevalece):
- o script está em `docs/auditoria/a8_numeros_finais.py` e não em `src/analise/`;
- os CSV estão em `docs/auditoria/evidencias/` e não em `docs/relatorio/anexos/repositorio/`, como diz o registo («O que se publica»). O formato segue o dos `G_*.csv`: vírgula, LF, UTF-8, reais com a representação mais curta exata e inteiros sem ponto;
- não se acrescentaram testes à bateria.

**Nota de procedimento** (não é um desvio ao desenho nem às regras comuns): a execução, a 14/12 às 23:43 UTC, é anterior aos commits do código, feitos na retoma a 15/12 (ver «Comando e ambiente»). As regras pedem só que o registo entre num commit anterior ao primeiro commit do código, e isso cumpre-se (`e722cf5` antes de `777e35a`). O registo também é anterior à execução. A ligação entre a execução e o código guardado faz-se pelo blob `e3aa4107a063743e55b5874da0b8d6bc5ef6dafc`. A mensagem do commit `777e35a` foi corrigida com `--amend`, sem mudar o conteúdo: o ficheiro da mensagem, numa pasta temporária partilhada, foi substituído pelo de outra experiência enquanto o *hook* corria, e o commit tinha ficado com a mensagem da P-12.

## 6. Revisão cética (15/12/2026)

Revimos a execução ponto por ponto contra o registo, sem mudar o desenho, o código nem as saídas.
- **Desenho igual ao registado.** Não encontrámos desvios não declarados nem variantes extra. Verificámos:
  - a sessão só de leitura em `visuelle_dw`;
  - os imports: o script importa só `src.config` e `src.utils.bd`, e estes não carregam o pandas nem `src.analise` (`sys.modules`);
  - o NumPy 2.5.4, o SQLAlchemy 2.1.8 e o psycopg2 2.9.13 do `requirements.lock`;
  - na parte A, a janela em `data_hora`, que é `timestamp without time zone` e por isso não depende do fuso da sessão;
  - na parte B, a ordem dos cortes e dos produtos, o conglomerado e a numeração pela primeira ocorrência, comparados com `experiencia_robustez.py:125-163`. O gerador é um só para as réplicas e os cortes, e o sorteio não depende dos modelos;
  - na parte C, as sementes 1 a 20 com 2 000 réplicas;
  - na parte D, as 28 linhas e as variantes registadas.

  Os 10 nulos de `valor_real` estão todos no corte de 2019-10-01 (SELECT: 340 produtos nesse corte, 338 com alvo).
- **Leitura mecânica.** Recalculámos os números-chave a partir dos CSV:
  - 152 linhas (A 6, B 6, D 140) e 0 diferentes em todas;
  - na parte B, os três reais e os três inteiros são iguais como texto, e |Δ| = 0;
  - na parte C, `ic95_sup` < 0 em 20 de 20 sementes, entre −0.042988877720889634 (semente 2) e −0.040689886030084194 (semente 11); `ic95_inf` vai de −0.09811492570101457 (semente 11) a −0.09234769156731663 (semente 12);
  - na parte D, 28 linhas com 4 cortes cada e máx. |Δ| = 0.

  As leituras A «igual», B «reprodução exata», C «IC estável à semente» e D «coerente» resultam da regra.
- **Determinismo.** Voltámos a correr o script a 15/12, das 04:09:05 às 04:09:59 UTC (53 s de relógio; pelas contas do script, 48,8 s, com a máquina menos carregada). Os quatro CSV ficaram iguais byte a byte (`git status` sem alterações). A saída de consola também ficou igual, tirando a hora do servidor e os tempos. Esta segunda execução não substitui a publicada. Como a verificação não tem escolhas nem aleatoriedade fora das sementes fixadas, escolher entre execuções não mudaria nada.
- **MD5 das regras comuns na revisão:** antes (04:08:15 UTC, hora do servidor) e depois (04:10:12 UTC), os 8 MD5 e o resumo global `abfccb820b90f610d6f875550562a7fd` são iguais aos da execução de 14/12. O comando é o mesmo da secção «Resumo MD5». O estado lido (`a8_estado_lido.csv`) também ficou igual: `dw.fact_compra`, `dw.dim_produto`, `dw.dim_modelo`, `dw.dim_data` e `ml.variaveis_produto_d14` não mudaram. O script só abre uma sessão, em `visuelle_dw` e só de leitura, por isso não toca em `visuelle_origem` nem nas reviews.
- **Testes:**
  - o autoteste da versão de `777e35a` falha nos 21 casos, com saída 1, e o de `d024f6f` passa nos 21, com saída 0;
  - `ruff check` passa no script, passado explicitamente na linha de comandos: o `ruff.toml` exclui `docs/auditoria`, por isso o *hook* não o verifica;
  - `pytest -m unitario` (15/12, com outras experiências a correr em paralelo): 249 aprovados, 1 ignorado (o pandoc não está instalado) e 196 desmarcados, em 39 min 11 s. O `a8` não acrescenta testes à bateria nem muda módulos, e o resultado coincide com o dos *hooks* dos dois commits do código.
- **Correções da revisão** (só neste ficheiro; as leituras não mudam):
  - o texto a publicar passa a dizer o que já se sabia: os valores publicados eram conhecidos, e a bateria já confirmava `valor_real` = `alvo_d14_d84` e `diferenca` = `media_a` − `media_b`. Passa também a dizer que o IC de 2018 não foi refeito e que a parte C é descritiva;
  - lembramos a frase do §9.2.5 que o registo também manda publicar;
  - a secção 4 passa a dizer onde se vê a correção dos dados sintéticos.
