"""Figura 7.2: ganho de MAE dos modelos por atributo face ao sazonal ingénuo, com IC de 95 % (origens de 2019).

Lê ganhos_previsao_atributo.csv (tipo, horizonte, modelo, ganho, IC inferior, IC superior), exportado de
ml.comparacao_atributo. Correr a partir desta pasta: python gerar_fig7_2.py (precisa do matplotlib).
"""
import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
d = {}
with open("ganhos_previsao_atributo.csv", encoding="utf-8") as f:
    for t, h, m, g, lo, hi in csv.reader(f):
        d[(t, int(h), m)] = (float(g), float(lo), float(hi))
mods = [("A_MOMENTUM", "Momentum dos talões", "#2a78d6", "o"), ("A_GT", "Google Trends", "#eb6834", "s"),
        ("A_ETS", "ETS", "#1baf7a", "^")]
tipos = [("categoria", "Categoria"), ("cor", "Cor"), ("tecido", "Tecido")]
fig, axs = plt.subplots(1, 3, figsize=(11, 3.9), sharey=True, facecolor="#fcfcfb")
for ax, (t, nome) in zip(axs, tipos):
    ax.set_facecolor("#fcfcfb")
    ax.axhline(0, color="#6b6a64", lw=1)
    for k, (m, lab, c, mk) in enumerate(mods):
        for i, h in enumerate((1, 4, 8)):
            g, lo, hi = d[(t, h, m)]
            x = i + (k - 1) * 0.22
            ax.plot([x, x], [lo * 100, hi * 100], color=c, lw=2, solid_capstyle="round")
            ax.plot(x, g * 100, marker=mk, ms=8, color=c, mec="#fcfcfb", mew=1.5, label=lab if i == 0 else None)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["1 semana", "4 semanas", "8 semanas"])
    ax.set_title(nome, fontsize=11, color="#1f1e1c")
    ax.grid(axis="y", color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#b7b6ad")
    ax.tick_params(colors="#4a4943")
axs[0].set_ylabel("Ganho de MAE face ao sazonal ingénuo (%)", color="#4a4943")
h, lab = axs[0].get_legend_handles_labels()
fig.legend(h, lab, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.02))
fig.text(0.5, -0.02, "Origens de 2019 (não são validação independente). Ponto = estimativa; barra = IC 95% (bootstrap "
         "em blocos de 4 semanas). Acima de 0 = melhor do que o sazonal ingénuo.", ha="center", fontsize=8.5,
         color="#4a4943")
fig.tight_layout(rect=(0, 0.02, 1, 0.93))
fig.savefig("fig7_2_ganhos_previsao_atributo.png", dpi=200, bbox_inches="tight", facecolor="#fcfcfb")
