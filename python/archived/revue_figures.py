"""Note de revue du manuscrit (version du 30/11/2026) : recomptage de g_Marc et figures.

Entrées (dossier LaTeX parent) :
  - calcul.xlsx : von Mises par couche (11 couches x 80 noeuds) des calculs E et EP ;
  - MSC Marc (benchmark)/Model-Article-rev0(80el)_nonlinear-largeS.dat : table plas_new.
Sorties (ce dossier) : fig_*.pdf et chiffres_revue.json.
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
DAT = LATEX / "MSC Marc (benchmark)" / "Model-Article-rev0(80el)_nonlinear-largeS.dat"

SEUIL = 90.0     # filtre du classeur sur sigma_EP (MPa)
G_ADAPT = 0.435  # g « adapté » à lambda = 1 (manuscrit, eq:fe-reconstructed-g)
G_ADAPT=[0.435, 0.48, 0.554]
G_048 = 0.48     # seuil de la cellule BL16 de la feuille 22,5°
E_MOD, ALPHA, DT, NU = 155000.0, 18.5e-6, 530.0, 0.3
C0, N0, RP02 = 1.198, 0.1125, 106.0
K_RO = C0 * RP02
NC, NN = 11, 80

# clé : (feuille, 1re ligne de données, 1re colonne EP, 1re colonne E réelle, 1re colonne E des formules)
SECTIONS = {
    "milieu": ("position 1", 5, "F", "AI", "AI"),
    "22,5°": ("position 4 (22.5°)", 4, "F", "X", "V"),
    "67,5°": ("position 4 (67.5°)", 4, "F", "V", "V"),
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




def marc_float(t):
    """Réel au format Marc, exposant sans lettre : 1.645000000000000-4."""
    i = max(t.rfind("+"), t.rfind("-"))
    return float(t[:i] + "e" + t[i:]) if i > 0 else float(t)


def stats(ep, el, s,i):
    g = ep / el
    ret = ep > SEUIL
    d = {"n_ret": int(ret.sum()), "n_435": int((ret & (g > G_ADAPT[i])).sum()),
         "n_048": int((ret & (g > G_048)).sum()),
         "n_ret_E_sous_207": int((ret & (el < SEUIL / G_ADAPT[i])).sum()),
         "couches_ret": sorted({int(k) + 1 for k in np.nonzero(ret)[1]}),
         "E_min": float(el.min()), "E_max": float(el.max()),
         "EP_min": float(ep.min()), "EP_max": float(ep.max()),
         "g_min": float(g.min()), "g_max": float(g.max())}
    if ret.any():
        gi = np.where(ret, g, -np.inf)
        i, k = np.unravel_index(np.argmax(gi), g.shape)
        d.update(g_ret_min=float(g[ret].min()), g_ret_max=float(g[i, k]), g_ret_max_couche=int(k) + 1,
                 g_ret_max_s=float(s[i]), g_ret_max_EP=float(ep[i, k]), g_ret_max_E=float(el[i, k]))
    return d, g, ret


def main():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    out, data = {}, {}
    i=0
    for cle, (feuille, l0, cep, ce, cet) in SECTIONS.items():
        ws = wb[feuille]
        s = np.array([float(ws.cell(l0 + i, col("E")).value) for i in range(NN)])
        ep, el, elt = bloc(ws, l0, cep), bloc(ws, l0, ce), bloc(ws, l0, cet)
        data[cle] = (s, ep, el, elt)
        out[cle] = {"feuille": feuille, "s_max": float(s.max()), "correct": stats(ep, el, s,i)[0]}
        if ce != cet:
            out[cle]["formules_classeur"] = stats(ep, elt, s,i)[0]
        i=i+1

    # Contrôles : comptes des cellules du classeur
    ws = wb["position 1"]
    out["milieu"]["BY13"] = ws["BY13"].value
    ws = wb["position 4 (22.5°)"]
    out["22,5°"]["BL16"] = ws["BL16"].value
    cache = np.array([[ws.cell(5 + i, col("AZ") + k).value for k in range(NC)] for i in range(NN)], float)
    s, ep, el, elt = data["22,5°"]
    recalc = np.where(ep > SEUIL, ep / elt, 0.0)
    out["22,5°"]["ecart_max_cache_formules"] = float(np.abs(cache - recalc).max())

    # Ancrage : dilatation radiale bridée, modèle membranaire sigma_t = nu*sigma_x - E*alpha*dT
    ea = E_MOD * ALPHA * DT
    sx = np.array([299.3, -299.3])
    st = NU * sx - ea
    vm = np.sqrt(sx**2 + st**2 - sx * st)

    figure_nuages(data)


def figure_nuages(data):
    fig, axs = plt.subplots(1, 3, figsize=(16.5 / 2.54, 6.4 / 2.54), sharey=True, constrained_layout=True)
    titres_old = {"milieu": "Section milieu (position 1)", "22,5°": "22,5° (couches réalignées)", "67,5°": "67,5°"}
    titres = {"milieu": "Section R (45°)", "22,5°": "Section P (22.5°)", "11.25°": "Section O (11.25°)"}
    cmap = plt.get_cmap("viridis", NC)
    i=0
    for ax, cle, cle_new in zip(axs, titres_old,titres):
        s, ep, el, _ = data[cle]
        x = np.linspace(0, 440, 200)
        ax.fill_between(x, np.maximum(SEUIL, G_ADAPT[i] * x), 125, color="tab:red", alpha=0.10, lw=0)
        sc = ax.scatter(el.ravel(), ep.ravel(), c=np.tile(np.arange(1, NC + 1), NN), cmap=cmap,
                        vmin=0.5, vmax=NC + 0.5, s=4, lw=0)
        ax.axhline(SEUIL, color="k", ls="--", lw=0.8)
        ax.plot(x, G_ADAPT[i] * x, color="tab:red", lw=1.0)
        # ax.plot(x, G_048 * x, color="tab:red", lw=0.8, ls=":")
        ax.set_xlim(0, 440)
        ax.set_ylim(0, 125)
        ax.set_title(titres[cle_new])
        ax.set_xlabel(r"$\sigma_{\mathrm{VM}}^{\mathrm{E}}$ (MPa)")
        virgule(ax)
        i=i+1
    axs[0].set_ylabel(r"$\sigma_{\mathrm{VM}}^{\mathrm{EP}}$ (MPa)")
    axs[0].text(12, 118, "Non-covered zone", color="tab:red", fontsize=7, va="top")
    axs[0].plot([], [], color="k", ls="--", lw=0.8, label=r"$\sigma^{\mathrm{EP}} = 90$ MPa")
    axs[0].plot([], [], color="tab:red", lw=1.0, label=r"$\sigma^{\mathrm{EP}} = 0{,}435\,\sigma^{\mathrm{E}}$")
    axs[0].legend(loc="lower right", framealpha=0.95)

    axs[1].text(12, 118, "Non-covered zone", color="tab:red", fontsize=7, va="top")
    axs[1].plot([], [], color="k", ls="--", lw=0.8, label=r"$\sigma^{\mathrm{EP}} = 90$ MPa")
    axs[1].plot([], [], color="tab:red", lw=1.0, label=r"$\sigma^{\mathrm{EP}} = 0{,}48\,\sigma^{\mathrm{E}}$")
    axs[1].legend(loc="lower right", framealpha=0.95)


    axs[2].text(12, 118, "Non-covered zone", color="tab:red", fontsize=7, va="top")
    axs[2].plot([], [], color="k", ls="--", lw=0.8, label=r"$\sigma^{\mathrm{EP}} = 90$ MPa")
    axs[2].plot([], [], color="tab:red", lw=1.0, label=r"$\sigma^{\mathrm{EP}} = 0{,}554\,\sigma^{\mathrm{E}}$")
    axs[2].legend(loc="lower right", framealpha=0.95)


    cb = fig.colorbar(sc, ax=axs, ticks=range(1, NC + 1), pad=0.01, aspect=30)
    cb.set_label("Layer")
    fig.savefig(ICI / "fig_nuages.pdf")
    plt.close(fig)



if __name__ == "__main__":
    main()
