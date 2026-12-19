"""Figura 3.1 — cronograma do projeto, do plano de 30/10/2026 à entrega de 20/12/2026 (estado a 19/12/2026).

Lê fig3_1_cronograma.csv:
- linhas «plano»: as Fases 0–8 da folha 'Plano de fases' de acompanhamento_projeto.xlsx (plano aprovado a 30/10/2026),
  com o prazo previsto e a data real de conclusão;
- linhas «acrescentado»: o trabalho que entrou depois do plano (auditorias, decisões D-01 a D-14, Fases 9 e 10,
  verificação final e relatório em Typst), com as datas reais de docs/diario.md e o prazo do calendário de fecho
  aprovado a 10/12/2026;
- linhas «excelencia»: o programa de excelência aprovado a 14/12/2026 (código de produção, experiências
  pré-registadas, explicação das decisões, revisões e bateria final), com as datas reais de docs/diario.md e do
  histórico do Git (do 1.º ao último dia com commits de cada parte);
- linha «entrega»: o envio do relatório por e-mail, previsto para 20/12/2026.
Cada data marca o fim do dia: um prazo de 20/12 é 20/12, 24h00, e uma barra de 14 a 15/12 cobre os dois dias.
Correr a partir desta pasta: python gerar_fig3_1.py
"""
import csv
import textwrap
from datetime import date, timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

AQUI = Path(__file__).resolve().parent
ESTADO_A = date(2026, 12, 19)
PLANO = date(2026, 10, 30)
ENTREGA = date(2026, 12, 20)
AZUL, LARANJA, TINTA, CINZA = "#2a78d6", "#eb6834", "#1f1e1c", "#8a8984"
DIA = timedelta(days=1)
ROTULO_REAL = "Execução real (em curso até 19/12)"
NOTA = (
    "Cada barra vai do 1.º ao último dia de trabalho, e cada data marca o fim do dia (a entrega é a 20/12, 24h00). "
    "Antes de 30/10/2026, sem datas nos documentos do projeto: análise do enunciado, escolha do conjunto de dados e "
    "análise exploratória. Datas reais do trabalho acrescentado: docs/diario.md e histórico do Git. O plano de fases "
    "não foi refeito depois de 30/10: as Fases 9 e 10 e o programa de excelência não tinham prazo."
)


def _data(texto):
    return date.fromisoformat(texto) if texto else None


def _fim(d):
    """Fim do dia d (24h00): a posição de um prazo ou de uma conclusão no eixo."""
    return d + DIA


with open(AQUI / "fig3_1_cronograma.csv", encoding="utf-8", newline="") as f:
    linhas = [{**r, **{k: _data(r[k]) for k in ("prazo_previsto", "inicio_real", "fim_real")}} for r in csv.DictReader(f)]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11.5})
fig, ax = plt.subplots(figsize=(8.6, 7.6), facecolor="white")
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
        ax.hlines(y, _fim(PLANO), _fim(prazo), color="#d9d8d3", lw=6, zorder=1,
                  label=_rotulo("janela", "Janela do plano (30/10 ao prazo)"))
    elif prazo and r["estado"] != "concluida":
        ax.hlines(y, _fim(ESTADO_A), _fim(prazo), color="#c9dcf3", lw=6, zorder=1,
                  label=_rotulo("fecho", "Por fazer (calendário de fecho)"))
    if prazo:
        ax.plot(_fim(prazo), y, marker="D", ms=8, color=LARANJA, mec="white", mew=1.2, zorder=3,
                label=_rotulo("prazo", "Prazo previsto"))
    if r["estado"] == "em_curso":
        ax.hlines(y, inicio, _fim(ESTADO_A), color=AZUL, lw=9, zorder=2, label=_rotulo("dias", ROTULO_REAL))
    elif r["estado"] == "prevista":
        continue
    elif r["grupo"] == "plano":
        ax.plot(_fim(fim), y, marker="o", ms=8, color=AZUL, mec="white", mew=1.2, zorder=4,
                label=_rotulo("conclusao", "Conclusão real"))
    else:
        # Trabalho acrescentado: dias reais de trabalho, do primeiro ao último, inclusive.
        ax.hlines(y, inicio, _fim(fim), color=AZUL, lw=9, zorder=2, label=_rotulo("dias", ROTULO_REAL))


def _separador(grupo, texto, x, ha):
    """Linha horizontal antes da 1.ª linha do grupo, com o nome do grupo nessa linha, fora das barras."""
    primeira = next(i for i, r in enumerate(linhas) if r["grupo"] == grupo)
    y = n - 1 - primeira + 0.5
    ax.axhline(y, color="#b7b6ad", lw=0.8)
    ax.text(x, y - 0.5, texto, fontsize=10.5, color="#4a4943", style="italic", va="center", ha=ha)


_separador("acrescentado", "Acrescentado depois do plano de 30/10", date(2026, 11, 11), "left")
_separador("excelencia", "Programa de excelência (aprovado a 14/12)", date(2026, 12, 12), "right")
for d, txt, ha in ((PLANO, "Plano aprovado\n30/10", "center"), (ESTADO_A, "Estado\n19/12 ", "right"),
                   (ENTREGA, " Entrega\n 20/12", "left")):
    ax.axvline(_fim(d), color=CINZA, lw=1, ls="--", zorder=0)
    ax.text(_fim(d), n - 0.35, txt, ha=ha, va="bottom", fontsize=10.5, color=TINTA)
ax.set_yticks(range(n))
ax.set_yticklabels([r["rotulo"] for r in linhas][::-1])
ax.set_ylim(-0.7, n + 0.9)
ax.set_xlim(date(2026, 10, 26), date(2026, 12, 27))
ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
ax.grid(axis="x", color="#ecebe7", lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#b7b6ad")
ax.tick_params(colors="#4a4943", length=0)
# Legenda no canto vazio das linhas do programa de excelência (antes de 14/12 não há barras).
ax.legend(loc="lower left", bbox_to_anchor=(mdates.date2num(date(2026, 11, 2)), -0.6), bbox_transform=ax.transData,
          fontsize=10.5, frameon=True, facecolor="white", edgecolor="white", framealpha=1, handlelength=1.8,
          labelspacing=0.35, borderpad=0.2)
fig.text(0.01, 0.005, textwrap.fill(NOTA, 112), fontsize=10, color="#4a4943", va="bottom")
fig.tight_layout(rect=(0, 0.085, 0.985, 1))
fig.savefig(AQUI / "fig3_1_cronograma.png", dpi=218, facecolor="white")
