"""Figura 3.1 — cronograma: prazo previsto de cada fase (folha 'Plano de fases' de acompanhamento_projeto.xlsx,
plano aprovado a 30/10/2026) e data real de conclusão. Correr a partir desta pasta: python gerar_fig3_1.py"""
from datetime import date, timedelta
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

HOJE = date(2026, 10, 31)
fases = [  # (rótulo, prazo previsto, conclusão real ou None)
    ("0 · Estrutura e ambiente", date(2026, 10, 30), date(2026, 10, 30)),
    ("1 · Base de origem", date(2026, 11, 5), date(2026, 10, 30)),
    ("2 · DW: esquemas e dimensões", date(2026, 11, 10), date(2026, 10, 30)),
    ("3 · ETL dos factos internos", date(2026, 11, 19), date(2026, 10, 31)),
    ("4 · Google Trends", date(2026, 11, 22), date(2026, 10, 31)),
    ("5 · Indicadores e deteção precoce", date(2026, 12, 2), date(2026, 10, 31)),
    ("6 · Previsão e avaliação", date(2026, 12, 9), date(2026, 10, 31)),
    ("7 · Metabase e dashboards", date(2026, 12, 14), date(2026, 10, 31)),
    ("8 · Auditoria, documentação e relatório", date(2026, 12, 20), None),
]
AZUL, LARANJA, TINTA, CINZA = "#2a78d6", "#eb6834", "#1f1e1c", "#8a8984"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, ax = plt.subplots(figsize=(11, 4.9), facecolor="white")
n = len(fases)
for i, (rot, prev, real) in enumerate(fases):
    y = n - 1 - i
    ax.hlines(y, date(2026, 10, 30), prev, color="#d9d8d3", lw=6, zorder=1)
    ax.plot(prev, y, marker="D", ms=8, color=LARANJA, mec="white", mew=1.2, zorder=3,
            label="Prazo previsto no plano (30/10/2026)" if i == 0 else None)
    if real:
        ax.plot(real, y, marker="o", ms=8, color=AZUL, mec="white", mew=1.2, zorder=4,
                label="Conclusão real" if i == 0 else None)
    else:
        ax.hlines(y, date(2026, 10, 30), HOJE + timedelta(days=0.8), color=AZUL, lw=9, zorder=2, label="Em curso")
        ax.text(HOJE + timedelta(days=1.2), y + 0.28, "em curso a 31/10/2026", color=TINTA, fontsize=8.5)
for d, txt in ((date(2026, 10, 30), "Plano aprovado\n30/10"), (date(2026, 12, 20), "Entrega\n20/12")):
    ax.axvline(d, color=CINZA, lw=1, ls="--", zorder=0)
    ax.text(d, n - 0.35, txt, ha="center", va="bottom", fontsize=8.5, color=TINTA)
ax.set_yticks(range(n)); ax.set_yticklabels([f[0] for f in fases][::-1])
ax.set_ylim(-0.7, n + 0.5)
ax.set_xlim(date(2026, 10, 26), date(2026, 12, 24))
ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
ax.grid(axis="x", color="#ecebe7", lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#b7b6ad"); ax.tick_params(colors="#4a4943", length=0)
ax.legend(loc="upper right", bbox_to_anchor=(0.98, 0.86), frameon=False, fontsize=9)
fig.text(0.01, 0.005, "Antes de 30/10/2026 (datas não registadas nos documentos do projeto): análise do enunciado, escolha do dataset, "
         "análise exploratória e proposta técnica.\nBarra cinzenta: período entre a aprovação do plano e o prazo previsto de cada fase.",
         fontsize=8, color="#4a4943")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig("fig3_1_cronograma.png", dpi=200, facecolor="white")
