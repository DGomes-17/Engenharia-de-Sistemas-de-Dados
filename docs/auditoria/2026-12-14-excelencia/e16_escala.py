"""Programa de excelência (14/12/2026), item E16 — script SÓ DE LEITURA: números do caminho de escala (Tabela 1.4).

Fonte dos números novos da Tabela 1.4 (cap. 1, #tab-1-4), do parágrafo «Escalabilidade» do cap. 5 e da frase do cap. 6
sobre a memória do ETL. Junta duas coisas, que a saída separa:
  A. MEDIÇÕES no DW principal, à data de referência de trabalho (2020-02-24), só com SELECT:
     - linhas que a deteção precoce lê para o pandas: `extracao.compras_diarias` (grão produto x loja x dia, sem os
       clientes anómalos), chamada tal como em `main_analise._deteccao`; e o mesmo grão com os clientes anómalos
       (o majorante calculado a partir do CSV na verificação da proposta, 2 786 283);
     - linhas de `ml.painel_par_semana` (reconstruído em cada execução das tendências) e de `ml.variaveis_produto_d14`;
     - tamanhos atuais de `raw.compra_cliente`, `dw.fact_compra`, da `raw` e do DW, só para conferir a ordem de
       grandeza dos valores publicados (o relatório usa os da P-03 e de 10/12/2026, não estes).
  B. ESTIMATIVAS LINEARES a partir de valores JÁ PUBLICADOS (constantes abaixo, com a fonte). Não são medições:
     - modelo de custo do ETL por fonte, t = a + b x linhas, ajustado a dois regimes medidos na Tabela 7.x dos
       micro-lotes (#tab-7-microlotes, 2026-12-10): a preparação (carga inicial a 2019-10-07) e a média dos três
       lotes semanais. O declive vem da carga inicial, feita por `loader.carga_em_massa` (chaves estrangeiras e
       índices secundários retirados e recriados no fim); um incremento grande numa tabela já indexada não usa esse
       modo. Por isso o tempo estimado a 10x e a 100x é um LIMITE INFERIOR;
     - memória da carga inicial dos factos: pico de 1 439 MB (soma do working set dos processos Python, amostras a
       cerca de 10 s, auditoria de 07-08/11/2026, código de então; `docs/auditoria/evidencias/docker-stats.md`),
       multiplicado pelo fator de volume;
     - armazenamento: DW de 2,6 GB e origem de 863 MB (10/12/2026, Tabela 1.3) e bytes por linha de talão a partir
       da P-03 (`docs/ideias.md`, 11/11/2026: `raw.compra_cliente` 325 MB e `dw.fact_compra` 435 MB, 3,15 M linhas).
Hipótese das estimativas: o volume cresce por igual em todas as fontes de factos (fator 10 ou 100), e as dimensões
e o Google Trends ficam como estão. Não testa hipóteses nem muda resultados publicados.
Não escreve em nenhum ficheiro nem em nenhuma base; a saída datada guarda-se à parte (e16_escala_*.txt).

Uso (a partir da raiz, com o ambiente virtual e o DW a correr):
    python -I docs/auditoria/2026-12-14-excelencia/e16_escala.py
"""
import pathlib
import sys
from datetime import date, datetime
from statistics import mean

RAIZ = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))

from sqlalchemy import text  # noqa: E402

from src.analise import extracao  # noqa: E402
from src.config import carregar_config  # noqa: E402
from src.utils.bd import criar_engine  # noqa: E402

REF = date(2020, 2, 24)
FATORES = (1, 10, 100)

# Tabela dos micro-lotes (cap. 7, #tab-7-microlotes; docs/fase10_microlotes.md §4.1, 2026-12-10).
# (linhas da preparação, segundos da preparação, [(linhas, segundos) dos lotes 2019-10-14, -21 e -28])
ETL_POR_FONTE = {
    "fact_compra": (2_617_730, 77.9, [(24_324, 3.8), (23_447, 3.6), (22_177, 3.7)]),
    "fact_reposicao": (819_612, 20.7, [(15_639, 3.1), (12_686, 3.2), (8_079, 2.7)]),
    "fact_relatorio_vendas (lidas)": (2_245_847, 50.0, [(26_976, 3.3), (29_901, 3.5), (31_557, 3.3)]),
}
DIMENSOES_LOTE = [3.3, 3.1, 3.1]          # etl.dimensoes nos três lotes (s), suposto constante
GTRENDS_LOTE = [0.3, 0.3, 0.4]            # etl.fact_interesse_pesquisa nos três lotes (s), suposto constante

PICO_CARGA_INICIAL_MB = 1439              # docker-stats.md (07-08/11/2026)
DW_GB, ORIGEM_MB = 2.6, 863               # Tabela 1.3 (10/12/2026)
P03_MB = {"raw.compra_cliente": 325, "dw.fact_compra": 435}
P03_LINHAS = 3_150_000                    # «3,15 M de linhas» na P-03
TALOES_FACTO = 3_150_684                  # dw.fact_compra à data de referência (conferido abaixo)


def modelo(prep_n: int, prep_t: float, lotes: list[tuple[int, float]]) -> tuple[float, float, float]:
    n_lote, t_lote = mean(n for n, _ in lotes), mean(t for _, t in lotes)
    b = (prep_t - t_lote) / (prep_n - n_lote)
    return t_lote - b * n_lote, b, n_lote


sys.stdout.reconfigure(encoding="utf-8")
print(f"E16 — caminho de escala; execução de {datetime.now():%Y-%m-%d %H:%M}; referência {REF}")

print("\nA. Medições no DW principal (só SELECT)")
cfg = carregar_config()
with criar_engine(cfg.dw).connect() as c:
    c.execute(text("SET TRANSACTION READ ONLY"))
    um = lambda sql: c.execute(text(sql)).scalar_one()  # noqa: E731
    n_facto = um("SELECT count(*) FROM dw.fact_compra")
    lidas_deteccao = len(extracao.compras_diarias(c, REF))
    com_anomalos = um("SELECT count(*) FROM (SELECT f.produto_key, f.loja_key, d.data FROM dw.fact_compra f "
                      "JOIN dw.dim_data d USING (data_key) WHERE f.data_hora < '2020-02-24' GROUP BY 1, 2, 3) x")
    painel = um("SELECT count(*) FROM ml.painel_par_semana")
    var_d14 = um("SELECT count(*) FROM ml.variaveis_produto_d14")
    tamanhos = c.execute(text(
        "SELECT pg_total_relation_size('raw.compra_cliente'), pg_total_relation_size('dw.fact_compra'), "
        "(SELECT sum(pg_total_relation_size(c.oid)) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
        " WHERE n.nspname = 'raw' AND c.relkind IN ('r', 'p', 'm')), pg_database_size(current_database())")).one()
    c.rollback()
print(f"  dw.fact_compra: {n_facto:,d} linhas (constante usada: {TALOES_FACTO:,d}; "
      f"{'igual' if n_facto == TALOES_FACTO else 'DIFERENTE'})")
print(f"  deteção, extracao.compras_diarias (produto x loja x dia, sem anómalos): {lidas_deteccao:,d} linhas")
print(f"  o mesmo grão com os clientes anómalos (majorante): {com_anomalos:,d} linhas")
print(f"  razão talões / linhas lidas pela deteção: {n_facto / lidas_deteccao:.2f}")
print(f"  ml.painel_par_semana (reconstruído em cada execução das tendências): {painel:,d} linhas")
print(f"  ml.variaveis_produto_d14 (uma linha por produto): {var_d14:,d} linhas")
mb = [t / 2**20 for t in tamanhos]
print(f"  tamanhos atuais (conferência): raw.compra_cliente {mb[0]:,.0f} MB; dw.fact_compra {mb[1]:,.0f} MB; "
      f"raw {mb[2]:,.0f} MB; DW {mb[3] / 1024:,.2f} GB")

print("\nB. Estimativas lineares a partir de valores publicados (NÃO são medições)")
print("  B1. Modelo de custo do ETL por fonte, t = a + b x linhas (declive da carga em massa: limite inferior)")
modelos = {}
for fonte, (pn, pt, lotes) in ETL_POR_FONTE.items():
    a, b, n_lote = modelo(pn, pt, lotes)
    modelos[fonte] = (a, b, n_lote)
    print(f"    {fonte}: a = {a:.2f} s fixos; b = {b * 1e6:.1f} µs/linha ({1 / b:,.0f} linhas/s); "
          f"lote médio {n_lote:,.0f} linhas")
fixo_dim, fixo_gt = mean(DIMENSOES_LOTE), mean(GTRENDS_LOTE)
for k in FATORES:
    partes = {f: a + b * k * n for f, (a, b, n) in modelos.items()}
    total = fixo_dim + fixo_gt + sum(partes.values())
    fixos = fixo_dim + fixo_gt + sum(a for a, _, _ in modelos.values())
    detalhe = "; ".join(f"{f.split(' ')[0]} {t:.1f} s" for f, t in partes.items())
    print(f"    {k:>3}x: ETL de uma semana ≈ {total:.1f} s ({total / 60:.1f} min), dos quais {fixos:.1f} s fixos "
          f"[{detalhe}; dimensões {fixo_dim:.1f} s; Google Trends {fixo_gt:.1f} s]")

print("  B2. Memória da carga inicial dos factos (pico de 1 439 MB a 08/11/2026, soma amostrada)")
for k in FATORES[1:]:
    print(f"    {k:>3}x: ≈ {PICO_CARGA_INICIAL_MB * k / 1024:,.1f} GB")

print("  B3. Linhas lidas pela deteção e linhas do painel reconstruído em cada lote")
for k in FATORES[1:]:
    print(f"    {k:>3}x: deteção ≈ {lidas_deteccao * k / 1e6:,.1f} M linhas; painel ≈ {painel * k / 1e6:,.1f} M linhas")

print("  B4. Armazenamento")
b_linha = {t: v * 1e6 / P03_LINHAS for t, v in P03_MB.items()}
print("    bytes por linha de talão (P-03): " + "; ".join(f"{t} ≈ {v:.0f} B" for t, v in b_linha.items()))
for k in FATORES[1:]:
    linhas = TALOES_FACTO * k
    por_copia = [linhas * v / 1e9 for v in b_linha.values()]
    print(f"    {k:>3}x: DW ≈ {DW_GB * k:,.0f} GB; origem ≈ {ORIGEM_MB * k / 1024:,.1f} GB; talões "
          f"{linhas / 1e6:,.0f} M linhas, ≈ {min(por_copia):,.0f} a {max(por_copia):,.0f} GB por cópia (raw ou facto)")
