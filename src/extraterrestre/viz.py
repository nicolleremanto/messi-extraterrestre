"""Les onze figures du rapport. Le titre énonce la conclusion, le sous-titre la mesure."""

from __future__ import annotations

import textwrap

import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

from . import analyse, config, features
from .features import AXES, MESURES

BLEU, ORANGE, VERT = "#257de0", "#f47230", "#00b894"   # Messi, comparaison, troisième série
GRIS, ENCRE, ENCRE2 = "#b8b8b8", "#191919", "#666666"
SOURCE = "Données : StatsBomb Open Data. Calculs de l'auteur."


POINT = mpl.ticker.ScalarFormatter.__call__      # format d'origine, pour les figures anglaises


def _virgule(formateur):
    if getattr(formateur, "virgule", False):
        return formateur

    def avec_virgule(self, x, pos=None):
        return formateur(self, x, pos).replace(".", ",")
    avec_virgule.virgule = True
    return avec_virgule


def style() -> None:
    # Virgule décimale sur les axes, sans dépendre d'une locale française installée.
    mpl.ticker.ScalarFormatter.__call__ = _virgule(mpl.ticker.ScalarFormatter.__call__)
    mpl.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight", "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#cccccc",
        "axes.grid": True, "axes.axisbelow": True, "grid.color": "#ececec", "grid.linewidth": 0.8,
        "xtick.color": ENCRE2, "ytick.color": ENCRE2, "text.color": ENCRE,
        "axes.labelcolor": ENCRE2, "legend.frameon": False, "figure.facecolor": "white"})


def _habiller(fig, titre: str, sous_titre: str, source: str = SOURCE) -> None:
    """Titre, sous-titre et source placés en points : ils ne chevauchent jamais les axes."""
    largeur = int(fig.get_figwidth() * 13.5)
    haut = fig.get_figheight() * 72
    sous = textwrap.wrap(sous_titre, largeur)
    y = haut + 14 * len(sous) + 12
    fig.text(0.01, y / haut, titre, fontsize=13, fontweight="bold", va="bottom")
    fig.text(0.01, (y - 5) / haut, "\n".join(sous), fontsize=9.5, color=ENCRE2, va="top")
    fig.text(0.01, -10 / haut, source, fontsize=7.5, color="#888888", va="top")


def _nom(ligne) -> str:
    return config.NOMS.get(ligne.joueur_id, ligne.joueur.split()[0] + " " + ligne.joueur.split()[-1])


def distribution(note: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8.5, 3.8), layout="constrained")
    autres = note[note["joueur_id"] != config.MESSI]
    ax.hist(autres["score"], bins=np.arange(-1.6, 5.2, 0.1), color=GRIS, edgecolor="white", linewidth=0.8)
    for r in note.head(4).itertuples():
        messi = r.joueur_id == config.MESSI
        ax.plot([r.score, r.score], [0, 8], color=BLEU if messi else ENCRE2, lw=2 if messi else 1)
        ax.text(r.score, 9, _nom(r), ha="center" if messi or r.Index == 1 else ("left" if r.Index == 2 else "right"),
                fontweight="bold" if messi else None, fontsize=10 if messi else 9)
    ax.set(xlabel="score global (moyenne des neuf écarts à la moyenne, en points)", ylabel="nombre de joueurs")
    ax.grid(axis="x", visible=False)
    _habiller(fig, "En 2015/16, Messi est seul au bout de la distribution",
              f"Score moyen sur neuf mesures offensives, {len(note)} milieux et attaquants de quatre "
              "championnats ayant joué au moins 900 minutes")
    return fig


def rangs(note: pd.DataFrame, n: int = 6):
    haut = note.head(n)
    m = haut[[f"rang_{k}" for k in MESURES]].to_numpy()
    fig, ax = plt.subplots(figsize=(9.5, 3.9), layout="constrained")
    cmap = mpl.colors.LinearSegmentedColormap.from_list("b", ["#1757ac", "#84b9f3", "#f3f7fc"])
    norme = mpl.colors.LogNorm(1, len(note))
    ax.pcolormesh(m, cmap=cmap, norm=norme, edgecolor="white", linewidth=2)
    for i in range(n):
        for j in range(m.shape[1]):
            ax.text(j + .5, i + .5, f"{int(m[i, j])}", ha="center", va="center",
                    color="white" if m[i, j] <= 8 else ENCRE,
                    fontweight="bold" if haut["joueur_id"].iloc[i] == config.MESSI else None)
    ax.set_yticks(np.arange(n) + .5, [_nom(r) for r in haut.itertuples()], color=ENCRE)
    ax.set_xticks(np.arange(len(MESURES)) + .5,
                  [textwrap.fill(v, 13) for v in MESURES.values()], fontsize=8)
    ax.invert_yaxis()
    ax.grid(visible=False)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    _habiller(fig, f"Messi n'a aucun point faible : son pire rang est {int(note['pire_rang'].iloc[0])}ᵉ",
              f"Rang parmi {len(note)} joueurs sur chaque mesure (1 = meilleur), pour les six meilleurs scores globaux")
    return fig


def marquer_creer(pop: pd.DataFrame):
    z = analyse.ecarts(pop, *analyse.etalon(pop))
    x = z[[f"{m}_90" for m in AXES["marquer"]]].mean(axis=1)
    y = z[[f"{m}_90" for m in AXES["faire marquer"]]].mean(axis=1)
    fig, ax = plt.subplots(figsize=(7.5, 5.6), layout="constrained")
    messi = (pop["joueur_id"] == config.MESSI).to_numpy()
    ax.scatter(x[~messi], y[~messi], s=26, color=GRIS, edgecolor="white", linewidth=0.7)
    ax.scatter(x[messi], y[messi], s=90, color=BLEU, edgecolor="white", linewidth=1)
    for i, r in enumerate(pop.itertuples()):
        if r.joueur_id in {5503, 4320, 3672, 5246, 5207, 19677, 2995, 6399, 4370}:
            gauche = r.joueur_id in {2995}
            ax.annotate(_nom(r), (x.iloc[i], y.iloc[i]), xytext=(-7 if gauche else 7, 4),
                        ha="right" if gauche else "left", textcoords="offset points",
                        fontsize=11 if r.joueur_id == config.MESSI else 9,
                        fontweight="bold" if r.joueur_id == config.MESSI else None)
    ax.set(xlabel="marquer (buts, xG, tirs ; écarts-types)",
           ylabel="faire marquer (xA, passes clés, profondeur ; écarts-types)")
    ax.margins(x=0.08)
    _habiller(fig, "D'ordinaire on marque ou on fait marquer ; Messi fait les deux",
              "Chaque point est un joueur de 2015/16 ; la moyenne vaut 0 sur les deux axes")
    return fig


def hasard(boot: pd.DataFrame, p: float):
    fig, ax = plt.subplots(figsize=(8.5, 3.4), layout="constrained")
    bacs = np.arange(1.8, 6.8, 0.1)
    for col, couleur in zip(boot.columns, (BLEU, ORANGE)):
        ax.hist(boot[col], bins=bacs, color=couleur, alpha=0.75, edgecolor="white", linewidth=0.6)
        ax.text(boot[col].median(), ax.get_ylim()[1] * 1.0, config.NOMS.get(col, str(col)),
                ha="center", va="bottom", fontweight="bold")
    ax.set(xlabel="score global", yticks=[])
    ax.grid(visible=False)
    ax.spines["left"].set_visible(False)
    _habiller(fig, f"L'écart avec le deuxième résiste au hasard des matchs ({100 * p:.0f} % des tirages)",
              f"Score recalculé sur {len(boot)} saisons fictives, obtenues en retirant au sort les matchs de chaque joueur")
    return fig


def ponderations(poids: pd.DataFrame):
    p = poids.head(5)[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 2.7), layout="constrained")
    couleurs = [BLEU if j == config.MESSI else GRIS for j in p["joueur_id"]]
    barres = ax.barh([_nom(r) for r in p.itertuples()], 100 * p["part_premier"], color=couleurs, height=0.6)
    ax.bar_label(barres, labels=[f"{100 * v:.1f} %".replace(".", ",") for v in p["part_premier"]],
                 padding=4, color=ENCRE)
    ax.set(xlim=(0, 110), xlabel="part des pondérations où le joueur finit premier (%)")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", labelcolor=ENCRE, length=0)
    _habiller(fig, "Presque toutes les pondérations couronnent Messi",
              "10 000 façons de pondérer les neuf mesures, tirées au hasard ; cinq joueurs le plus souvent premiers")
    return fig


def carriere(c: pd.DataFrame, meilleur_autre: float, minutes_min: int = 900):
    c = c[c["minutes"] >= minutes_min]
    fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
    x = np.arange(len(c))
    ax.plot(x, c["score"], color=BLEU, lw=2, marker="o", ms=8, mec="white")
    ax.fill_between(x, c["bas"], c["haut"], color=BLEU, alpha=0.15, linewidth=0)
    ax.axhline(meilleur_autre, color=ENCRE2, lw=1)
    ax.text(len(c) - 0.6, 2.3, "trait : meilleur autre joueur de 2015/16 (Neymar)",
            ha="right", va="top", fontsize=9, color=ENCRE2)
    ax.set_xticks(x, [s[2:5] + s[7:] for s in c["saison"]])
    ax.set(ylim=(0, 6.4), ylabel="score global (échelle 2015/16)")
    ax.grid(axis="x", visible=False)
    haut = c["score"].idxmax()
    ax.annotate(f"{c.loc[haut, 'saison']} : {c.loc[haut, 'score']:.1f}".replace(".", ","),
                (list(c.index).index(haut), c.loc[haut, "score"]), xytext=(0, 9),
                textcoords="offset points", ha="center", fontweight="bold")
    n = int((c["score"] > meilleur_autre).sum())
    sur = int((c["bas"] > meilleur_autre).sum())
    _habiller(fig, f"{n} saisons de suite au-dessus du deuxième de 2015/16, dont {sur} sans ambiguïté",
              "Score de chaque saison de Liga de Messi (au moins 900 minutes publiées), placé sur l'échelle "
              "des joueurs de 2015/16 ; bande : intervalle à 95 %")
    return fig


def coequipiers(co: pd.DataFrame):
    saisons = sorted(co["saison"].unique())
    fig, ax = plt.subplots(figsize=(9, 5.2), layout="constrained")
    for i, s in enumerate(saisons):
        g = co[co["saison"] == s]
        messi = g[g["joueur_id"] == config.MESSI]["score"].iat[0]
        a = g[g["joueur_id"] != config.MESSI]
        b = a.loc[a["score"].idxmax()]
        ax.scatter(a["score"], [i] * len(a), color=GRIS, s=28, edgecolor="white", linewidth=0.6, zorder=2)
        ax.scatter(b["score"], i, color=ORANGE, s=60, edgecolor="white", zorder=3)
        ax.scatter(messi, i, color=BLEU, s=80, edgecolor="white", zorder=4)
        ax.text(5.15, i, _nom(b), va="center", fontsize=9)
    ax.set_yticks(range(len(saisons)), [s[2:5] + s[7:] for s in saisons])
    ax.text(5.15, -1, "meilleur coéquipier", fontsize=8.5, color=ENCRE2, va="center")
    ax.set(xlim=(-1.6, 6.2), ylim=(len(saisons) - 0.4, -1.5), xlabel="score global (échelle 2015/16)")
    ax.set_xticks(range(-1, 6))
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[mpl.lines.Line2D([], [], marker="o", ls="", ms=8, color=c, label=t) for c, t in
                       ((BLEU, "Messi"), (ORANGE, "meilleur coéquipier"), (GRIS, "autres"))],
              loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3)
    _habiller(fig, "Dans la même équipe et les mêmes matchs, Messi domine dès 2007/08",
              "Milieux et attaquants du Barça, au moins 900 minutes, sur les seuls matchs où Messi a joué")
    return fig


def mondiaux(m: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8), layout="constrained", sharex=True)
    for ax, (annee, g) in zip(axes, m.groupby("saison")):
        g = g.head(8)[::-1]
        messi = g["joueur_id"] == config.MESSI
        ax.barh([_nom(r) for r in g.itertuples()], g["score"], height=0.6,
                color=np.where(messi, BLEU, GRIS))
        ax.set_title(f"Mondial {annee} ({g['effectif'].iat[0]} joueurs)", loc="left", fontsize=10)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", labelcolor=ENCRE, length=0)
        ax.set_xlabel("score global")
    r = m[m["joueur_id"] == config.MESSI]["rang"].tolist()
    _habiller(fig, f"En Coupe du monde, Messi redevient un très grand joueur parmi d'autres ({r[0]}ᵉ et {r[1]}ᵉ)",
              "Même score, milieux et attaquants ayant joué au moins 270 minutes ; huit premiers de chaque tournoi")
    return fig


def finition(saisons: pd.DataFrame, saisons_corrigees: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 4.6), layout="constrained")
    x = np.arange(len(saisons))
    series = ((saisons["buts"].cumsum(), BLEU, "Buts réels"),
              (saisons_corrigees["attendu"].cumsum(), ORANGE, "Attendus au taux\nde ses coéquipiers"),
              (saisons["attendu"].cumsum(), ENCRE2, "Attendus d'un\ntireur moyen (xG)"))
    for y, couleur, nom in series:
        ax.plot(x, y, color=couleur, lw=2)
        ax.text(x[-1] + 0.25, y.iloc[-1], f"{nom} : {y.iloc[-1]:.0f}", va="center", fontsize=9)
    ax.set_xticks(x[::2], [s[2:5] + s[7:] for s in saisons["saison"][::2]])
    ax.set(xlim=(-0.3, x[-1] + 4.6), ylim=(0, None), ylabel="buts hors penalty, cumulés")
    ax.grid(axis="x", visible=False)
    brut = saisons["buts"].sum() - saisons["attendu"].sum()
    net = saisons["buts"].sum() - saisons_corrigees["attendu"].sum()
    _habiller(fig, f"Messi marque {brut:.0f} buts de plus que prévu, dont {net:.0f} que son équipe n'explique pas",
              "Buts hors penalty en Liga, 2004-2021, contre les buts attendus d'après la qualité de chaque tir")
    return fig


def contributions(pop: pd.DataFrame, a: int = config.MESSI, b: int = 4320):
    z = analyse.ecarts(pop, *analyse.etalon(pop)).set_index(pop["joueur_id"])
    d = pd.DataFrame({"a": z.loc[a].to_numpy(), "b": z.loc[b].to_numpy()}, index=list(MESURES.values()))
    d = d.sort_values("a")
    fig, ax = plt.subplots(figsize=(9, 4.4), layout="constrained")
    y = np.arange(len(d))
    ax.barh(y + 0.2, d["a"], height=0.36, color=BLEU, label=config.NOMS[a])
    ax.barh(y - 0.2, d["b"], height=0.36, color=ORANGE, label=config.NOMS[b])
    ax.set_yticks(y, d.index)
    ax.tick_params(axis="y", labelcolor=ENCRE, length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("écarts-types au-dessus de la moyenne")
    ax.legend(loc="lower right", reverse=False)
    ecart = d["a"] - d["b"]
    part = ecart.max() / ecart.sum()
    _habiller(fig, f"Une seule mesure fournit {100 * part:.0f} % de l'avance de Messi : la passe en profondeur",
              "Écart à la moyenne sur chacune des neuf mesures, Messi et son dauphin, 2015/16")
    return fig


def sensibilite(s: pd.DataFrame):
    s = s[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 7), layout="constrained")
    couleurs = np.where(s["rang"] == 1, BLEU, ORANGE)
    ax.barh(s["variante"], s["avance"], color=couleurs, height=0.6)
    for i, r in s.iterrows():
        ax.text(max(r["avance"], 0) + 0.06, i, f"{r['rang']}{'er' if r['rang'] == 1 else 'ᵉ'}", va="center", fontsize=9)
    ax.axvline(0, color=ENCRE2, lw=1)
    ax.set(xlabel="avance de Messi sur le meilleur autre joueur (en dispersion des dix suivants)")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", labelcolor=ENCRE, length=0)
    ax.legend(handles=[mpl.patches.Patch(color=BLEU, label="Messi premier"),
                       mpl.patches.Patch(color=ORANGE, label="Messi devancé")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    _habiller(fig, f"Messi reste premier dans {int((s['rang'] == 1).sum()) - 1} variantes sur {len(s) - 1}, mais avec une avance très variable",
              "Chaque ligne modifie un seul choix de l'analyse ; l'étiquette donne le rang de Messi")
    return fig


def tout() -> None:
    """Régénère les onze fichiers de reports/figures/."""
    from .pipeline import charger
    style()
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    matchs, table, tirs = charger("matchs"), charger("joueur_match"), charger("tirs")
    ref = features.reference(table, matchs)
    pop = analyse.population(ref)
    note = analyse.noter(pop)
    boot = analyse.reechantillonner(ref, pop, note["joueur_id"].head(2).tolist())
    t = analyse.tirs_liga(tirs, matchs, table)
    ratio = analyse.conversion(t).loc["coéquipiers", "ratio"]
    figures = {
        "01_distribution": distribution(note),
        "02_rangs": rangs(note),
        "03_marquer_creer": marquer_creer(pop),
        "04_hasard": hasard(boot, (boot.iloc[:, 0] > boot.iloc[:, 1]).mean()),
        "05_ponderations": ponderations(analyse.ponderations(pop)),
        "06_coequipiers": coequipiers(analyse.coequipiers(table, matchs, pop)),
        "07_mondiaux": mondiaux(analyse.mondiaux(table, matchs, pop)),
        "08_carriere": carriere(analyse.carriere(table, matchs, pop), note["score"].iloc[1]),
        "09_finition": finition(analyse.finition(t)[0], analyse.finition(t, ratio)[0]),
        "11_contributions": contributions(pop),
        "10_sensibilite": sensibilite(pd.read_csv(config.PROCESSED / "sensibilite.csv")),
    }
    for nom, fig in figures.items():
        fig.savefig(config.FIGURES / f"{nom}.png")
        plt.close(fig)
