"""Figura 3.1 — cronograma do projeto, do plano de 30/10/2026 à entrega de 20/12/2026.

Lê fig3_1_cronograma.csv:
- linhas «plano»: as Fases 0–8 da folha 'Plano de fases' de acompanhamento_projeto.xlsx (plano aprovado a 30/10/2026),
  com o prazo previsto e a data real de conclusão;
- linhas «acrescentado»: o trabalho que entrou depois do plano (auditorias, decisões D-01 a D-14, Fases 9 e 10 e
  relatório em Typst), com as datas reais de docs/diario.md e o prazo do calendário de fecho aprovado a 10/12/2026.
Correr a partir desta pasta: python gerar_fig3_1.py
"""
import csv
from datetime import date, timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

AQUI = Path(__file__).resolve().parent
ESTADO_A = date(2026, 12, 11)
PLANO = date(2026, 10, 30)
ENTREGA = date(2026, 12, 20)
AZUL, LARANJA, TINTA, CINZA = "#2a78d6", "#eb6834", "#1f1e1c", "#8a8984"
DIA = timedelta(days=1)
ROTULO_REAL = "Execução real (do 1.º ao último dia; até 11/12: em curso)"


def _data(texto):
    return date.fromisoformat(texto) if texto else None


with open(AQUI / "fig3_1_cronograma.csv", encoding="utf-8", newline="") as f:
    linhas = [{**r, **{k: _data(r[k]) for k in ("prazo_previsto", "inicio_real", "fim_real")}} for r in csv.DictReader(f)]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, ax = plt.subplots(figsize=(11, 6.6), facecolor="white")
n = len(linhas)
legendas = set()


def _rotulo(chave, texto):
    if chave in legendas:
        return None
    legendas.add(chave)
    return texto


for i, r in enumerate(linhas):
    y = n - 1 - i
    prazo, inicio, fim = r["prazo_previsto"], r["inicio_real"], r["fim_real"]
    if r["grupo"] == "plano":
        ax.hlines(y, PLANO, prazo, color="#d9d8d3", lw=6, zorder=1,
                  label=_rotulo("janela", "Janela do plano (de 30/10 ao prazo previsto)"))
    elif prazo:
        ax.hlines(y, ESTADO_A, prazo, color="#c9dcf3", lw=6, zorder=1,
                  label=_rotulo("fecho", "Por fazer, no calendário de fecho (10/12)"))
    if prazo:
        ax.plot(prazo, y, marker="D", ms=8, color=LARANJA, mec="white", mew=1.2, zorder=3,
                label=_rotulo("prazo", "Prazo previsto"))
    if r["estado"] == "em_curso":
        ax.hlines(y, inicio, ESTADO_A, color=AZUL, lw=9, zorder=2, label=_rotulo("dias", ROTULO_REAL))
    elif r["grupo"] == "plano":
        ax.plot(fim, y, marker="o", ms=8, color=AZUL, mec="white", mew=1.2, zorder=4,
                label=_rotulo("conclusao", "Conclusão real"))
    else:
        # Trabalho acrescentado: dias reais de trabalho, do primeiro ao último, inclusive.
        ax.hlines(y, inicio, fim + DIA, color=AZUL, lw=9, zorder=2,
                  label=_rotulo("dias", ROTULO_REAL))

separador = n - 1 - sum(r["grupo"] == "plano" for r in linhas) + 0.5
ax.axhline(separador, color="#b7b6ad", lw=0.8)
ax.text(date(2026, 11, 14), separador - 0.45, "Acrescentado depois do plano de 30/10", fontsize=8.5,
        color="#4a4943", style="italic", va="center")
for d, txt in ((PLANO, "Plano aprovado\n30/10"), (ESTADO_A, "Estado\n11/12"), (ENTREGA, "Entrega\n20/12")):
    ax.axvline(d, color=CINZA, lw=1, ls="--", zorder=0)
    ax.text(d, n - 0.35, txt, ha="center", va="bottom", fontsize=8.5, color=TINTA)
ax.set_yticks(range(n))
ax.set_yticklabels([r["rotulo"] for r in linhas][::-1])
ax.set_ylim(-0.7, n + 0.6)
ax.set_xlim(date(2026, 10, 26), date(2026, 12, 24))
ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
ax.grid(axis="x", color="#ecebe7", lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#b7b6ad")
ax.tick_params(colors="#4a4943", length=0)
ax.legend(loc="upper left", bbox_to_anchor=(0.36, 0.93), frameon=False, fontsize=8.5)
fig.text(0.01, 0.005, "Antes de 30/10/2026 (datas não registadas nos documentos do projeto): análise do enunciado, "
         "escolha do dataset e análise exploratória; proposta técnica e plano: 30/10/2026.\nDatas reais do trabalho acrescentado: "
         "docs/diario.md. O plano de fases não foi refeito depois de 30/10; as Fases 9 e 10 não tinham prazo.",
         fontsize=8, color="#4a4943")
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(AQUI / "fig3_1_cronograma.png", dpi=170, facecolor="white")
