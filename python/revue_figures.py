"""Modif Thuy - 12/19/2026: remove unecessary lines, only to ouput Figure 21 (PDF) used by the main .tex

Entrées (dossier LaTeX parent) :
  - calcul.xlsx : von Mises par couche (11 couches x 80 noeuds) des calculs E et EP ;
Sorties (ce dossier) : fig_*.pdf
"""
import json
import pathlib

import numpy as np
import openpyxl
from openpyxl.utils import column_index_from_string as col
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

ICI = pathlib.Path(__file__).resolve().parent
LATEX =  ICI  #       ICI.parent
XLSX = LATEX / "calcul.xlsx"

SEUIL = 90.0     # filtre du classeur sur sigma_EP (MPa)
G_ADAPT=[0.435, 0.444, 0.48, 0.554]
E_MOD, ALPHA, DT, NU = 155000.0, 18.5e-6, 530.0, 0.3
C0, N0, RP02 = 1.198, 0.1125, 106.0
K_RO = C0 * RP02
NC, NN = 11, 80

# clé : (feuille, 1re ligne de données, 1re colonne EP, 1re colonne E réelle, 1re colonne E des formules)
SECTIONS = {
    "milieu": ("Section R (45°)", 5, "F", "AI", "AI"),
    "33.75°": ("Section Q (33.75°)", 4, "F", "V", "V"),
    "22,5°": ("position P (22.5°)", 4, "F", "V", "V"),
    "11.25°": ("Section O (11.25°)", 4, "F", "V", "V"),   
}

plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix",
                     "font.size": 9, "axes.titlesize": 9, "legend.fontsize": 7.5,
                     "axes.grid": True, "grid.alpha": 0.3})
VIRGULE = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))


def virgule(ax):
    ax.xaxis.set_major_formatter(VIRGULE)
    ax.yaxis.set_major_formatter(VIRGULE)


def bloc(ws, l0, c0, n=NC):
    j = col(c0)
    return np.array([[float(ws.cell(l0 + i, j + k).value) for k in range(n)] for i in range(NN)])




def main():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    out, data = {}, {}
    i=0
    for cle, (feuille, l0, cep, ce, cet) in SECTIONS.items():
        ws = wb[feuille]
        s = np.array([float(ws.cell(l0 + i, col("E")).value) for i in range(NN)])
        ep, el, elt = bloc(ws, l0, cep), bloc(ws, l0, ce), bloc(ws, l0, cet)
        data[cle] = (s, ep, el, elt)
        i=i+1

    figure_nuages(data)


def figure_nuages(data):
    fig, axs = plt.subplots(1, 4, figsize=(16.5 / 2.54, 6.4 / 2.54), sharey=True, constrained_layout=True)
    titres = {"milieu": "Section R (45°)","33.75°": "Section Q (33.75°)", "22,5°": "Section P (22.5°)", "11.25°": "Section O (11.25°)"}
    cmap = plt.get_cmap("viridis", NC)
    i=0
    for ax, cle in zip(axs,titres):
        s, ep, el, _ = data[cle]
        x = np.linspace(0, 440, 200)
        ax.fill_between(x, np.maximum(SEUIL, G_ADAPT[i] * x), 125, color="tab:red", alpha=0.10, lw=0)
        sc = ax.scatter(el.ravel(), ep.ravel(), c=np.tile(np.arange(1, NC + 1), NN), cmap=cmap,
                        vmin=0.5, vmax=NC + 0.5, s=4, lw=0)
        ax.axhline(SEUIL, color="k", ls="--", lw=0.8)
        ax.plot(x, G_ADAPT[i] * x, color="tab:red", lw=1.0)
        ax.set_xlim(0, 440)
        ax.set_ylim(0, 125)
        ax.set_title(titres[cle])
        ax.set_xlabel(r"$\sigma_{\mathrm{VM}}^{\mathrm{E}}$ (MPa)")
        virgule(ax)
        i=i+1
    axs[0].set_ylabel(r"$\sigma_{\mathrm{VM}}^{\mathrm{EP}}$ (MPa)")
    axs[0].text(12, 118, "Non-covered \n zone", color="tab:red", fontsize=7, va="top")
    axs[0].plot([], [], color="k", ls="--", lw=0.8, label=r"$\sigma^{\mathrm{EP}} = 90$ MPa")
    axs[0].plot([], [], color="tab:red", lw=1.0, label=r"$\sigma^{\mathrm{EP}} = 0{,}433\,\sigma^{\mathrm{E}}$")
    axs[0].legend(loc="lower right", framealpha=0.95)

    axs[1].text(12, 118, "Non-covered \n zone", color="tab:red", fontsize=7, va="top")
    axs[1].plot([], [], color="k", ls="--", lw=0.8, label=r"$\sigma^{\mathrm{EP}} = 90$ MPa")
    axs[1].plot([], [], color="tab:red", lw=1.0, label=r"$\sigma^{\mathrm{EP}} = 0{,}444\,\sigma^{\mathrm{E}}$")
    axs[1].legend(loc="lower right", framealpha=0.95)

    axs[2].text(12, 118, "Non-covered \n zone", color="tab:red", fontsize=7, va="top")
    axs[2].plot([], [], color="k", ls="--", lw=0.8, label=r"$\sigma^{\mathrm{EP}} = 90$ MPa")
    axs[2].plot([], [], color="tab:red", lw=1.0, label=r"$\sigma^{\mathrm{EP}} = 0{,}48\,\sigma^{\mathrm{E}}$")
    axs[2].legend(loc="lower right", framealpha=0.95)


    axs[3].text(12, 118, "Non-covered \n zone", color="tab:red", fontsize=7, va="top")
    axs[3].plot([], [], color="k", ls="--", lw=0.8, label=r"$\sigma^{\mathrm{EP}} = 90$ MPa")
    axs[3].plot([], [], color="tab:red", lw=1.0, label=r"$\sigma^{\mathrm{EP}} = 0{,}554\,\sigma^{\mathrm{E}}$")
    axs[3].legend(loc="lower right", framealpha=0.95)


    cb = fig.colorbar(sc, ax=axs, ticks=range(1, NC + 1), pad=0.01, aspect=30)
    cb.set_label("Layer")
    fig.savefig(ICI / "fig_nuages.pdf")
    plt.close(fig)



if __name__ == "__main__":
    main()
