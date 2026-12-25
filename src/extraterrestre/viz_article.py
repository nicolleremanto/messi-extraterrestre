"""Les quatre figures de l'article, en anglais pour la revue et en français pour le dépôt."""

from __future__ import annotations

import json

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import config, exception, viz
from .viz import BLEU, ENCRE2, GRIS, ORANGE, VERT

ARTICLE = config.RACINE / "article" / "figures"
SAISONS = {"statsbomb_2015_16": ("2015/16", "StatsBomb"), "wyscout_2017_18": ("2017/18", "Wyscout")}
COURTS = {"Lionel Andrés Messi Cuccittini": "Messi", "L. Messi": "Messi",
          "Neymar da Silva Santos Junior": "Neymar", "Gareth Frank Bale": "Bale",
          "K. De Bruyne": "De Bruyne"}


def _source(langue):
    return ("Data: StatsBomb Open Data; Pappalardo et al. (2019), CC BY 4.0." if langue == "en"
            else "Données : StatsBomb Open Data ; Pappalardo et al. (2019), CC BY 4.0. Calculs de l'auteur.")


def bande_nulle(scores: np.ndarray, part: float = 0.10, tirages: int = 4000) -> np.ndarray:
    """Quantiles 5, 50 et 95 % de chaque rang de la queue, sous une population régulière."""
    rng = np.random.default_rng(config.GRAINE)
    s = np.sort(scores)
    k = int(round(part * len(s)))
    seuil, exces = s[-k - 1], s[-k:] - s[-k - 1]
    f = float(exception.ajuster(exces))
    formes = np.clip(2 * f - exception.ajuster(
        exception.tirer(np.full(tirages, f), (tirages, k), rng)), -1.0, 0.9)
    x = exception.tirer(formes, (tirages, k), rng)
    x = x / x.mean(axis=1, keepdims=True) * exces.mean()
    return seuil + np.quantile(np.sort(x, axis=1)[:, ::-1], [0.05, 0.5, 0.95], axis=0)


def queues(r: dict, langue: str):
    en = langue == "en"
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.2), sharey=True, layout="constrained")
    for ax, (cle, (saison, source)) in zip(axes, SAISONS.items()):
        s = np.sort(np.array(r[cle]["scores"]))[::-1]
        b = bande_nulle(s)
        rang = np.arange(1, 21)
        ax.fill_between(rang, b[0, :20], b[2, :20], color=GRIS, alpha=0.4, linewidth=0)
        ax.plot(rang, b[1, :20], color=ENCRE2, linewidth=1)
        ax.scatter(rang[2:], s[2:20], s=28, color=ENCRE2, zorder=3)
        ax.scatter(rang[:2], s[:2], s=60, zorder=4,
                   c=[BLEU if "Messi" in p["joueur"] else ORANGE for p in r[cle]["podium"][:2]])
        for i, p in enumerate(r[cle]["podium"][:3]):
            ax.annotate(COURTS.get(p["joueur"], p["joueur"]), (i + 1, s[i]), (8, -13 if i == 2 else 4),
                        textcoords="offset points", fontsize=9.5)
        ax.set_title(f"{saison} ({source}, n = {r[cle]['n']})", loc="left", fontsize=10.5)
        ax.set_xticks([1, 5, 10, 15, 20])
        ax.set_xlabel("rank" if en else "rang")
    axes[0].set_ylabel("composite score" if en else "score")
    viz._habiller(fig, "In 2017/18, the widest break comes after the second player" if en else
                  "En 2017/18, la plus nette cassure vient après le deuxième joueur",
                  "Twenty highest scores; band: 5–95% range of each rank in a population with a regular upper tail"
                  if en else "Les vingt meilleurs scores ; bande : intervalle à 90 % de chaque rang dans une population à la queue régulière",
                  _source(langue))
    return fig


def multivers(r: dict, langue: str):
    en = langue == "en"
    unites = {"90 minutes": ("per 90 minutes", "par 90 minutes"),
              "100 ballons": ("per 100 touches", "par 100 ballons"),
              "part de l'équipe": ("share of team output", "part de l'équipe")}
    fig, ax = plt.subplots(figsize=(8, 3.3), layout="constrained")
    for i, (cle, (saison, _)) in enumerate(SAISONS.items()):
        v = [100 * r[cle]["multivers"]["unite"][u]["premier"] for u in unites]
        y = np.arange(3)[::-1] + (0.19 if i == 0 else -0.19)
        ax.barh(y, v, height=0.34, color=[BLEU, VERT][i], label=saison)
        for a, b in zip(y, v):
            ax.text(b + 1, a, f"{b:.0f}", va="center", fontsize=9.5)
    ax.set_yticks(np.arange(3)[::-1], [u[0 if en else 1] for u in unites.values()])
    ax.set_xlim(0, 105)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("% of specifications ranking Messi first" if en else
                  "% des variantes qui classent Messi premier")
    ax.legend(loc="lower right")
    n = f"{r['statsbomb_2015_16']['multivers']['variantes']:,}"
    viz._habiller(fig, "Being first depends on the unit and the season" if en else
                  "Être premier dépend de l'unité et de la saison",
                  f"{n} specifications per season: units, transformations, populations, minutes, 343 metric sets"
                  if en else f"{n.replace(',', ' ')} variantes par saison : unités, transformations, populations, minutes, 343 jeux de mesures",
                  _source(langue))
    return fig


def puissance(r: dict, langue: str):
    en = langue == "en"
    d = pd.DataFrame(r["calibration"])
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    formes = [-0.3, -0.15, 0.0, 0.15, 0.3]
    teintes = mpl.colors.LinearSegmentedColormap.from_list("b", ["#0b3d73", BLEU, "#a9cdf5"])
    fins = []
    for i, f in enumerate(formes):
        g = d[d["forme"] == f]
        ax.plot(g["multiple"], 100 * g["rejet_ecart"], "o-", color=teintes(i / 4), linewidth=2)
        fins.append(100 * g["rejet_ecart"].iloc[-1])
    for f, y in zip(formes, fins):
        t = f"ξ = {f:g}".replace("-", "−")
        ax.text(3.05, y - (0.8 if f == 0.3 else 0), t if en else t.replace(".", ","), va="center", fontsize=9.5)
    ax.plot([0.95, 3], [5, 5], color=ENCRE2, linewidth=1, linestyle=":")
    ax.set_xlim(0.95, 3.35)
    ax.set_ylim(0, 100)
    ax.set_xticks([1, 1.5, 2, 3])
    ax.set_xlabel("leader's exceedance multiplied by (1 = no anomaly)" if en else
                  "dépassement du premier multiplié par (1 = aucune anomalie)")
    ax.set_ylabel("rejections, %" if en else "détections, %")
    viz._habiller(fig, "With a heavy tail, even a tripled exceedance usually goes undetected" if en else
                  "Si la queue est lourde, même un dépassement triplé passe inaperçu",
                  "Simulated populations of 75 exceedances; ξ: tail shape; dotted line: nominal 5% level" if en else
                  "Populations simulées de 75 dépassements ; ξ : forme de la queue ; pointillé : seuil de 5 %",
                  "Simulated data." if en else "Données simulées.")
    return fig


def predictions(r: dict, langue: str):
    en = langue == "en"
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.3), layout="constrained")
    vues = [("retour_moyenne", "score_avant", "score_apres", "statsbomb", config.MESSI, 4320,
             ("score 2015/16", "score 2017/18"), ("A. Two seasons later", "A. Deux saisons plus tard")),
            ("mondial_2018_wyscout", "club", "mondial", "joueur_id", 3359, None,
             ("club score 2017/18" if en else "score en club 2017/18",
              "2018 World Cup score" if en else "score au Mondial 2018"),
             ("B. From club to World Cup", "B. Du club au Mondial"))]
    for ax, (cle, x, y, ident, moi, lui, noms, titre) in zip(axes, vues):
        q = r[cle]
        p = pd.DataFrame(q["points"])
        lui = lui or int(p.loc[p["joueur"].str.startswith("Neymar"), ident].iloc[0])
        a = p[~p[ident].isin([moi, lui])]
        ax.scatter(a[x], a[y], s=14, color=GRIS, edgecolor="white", linewidth=0.4)
        m = p[p[ident] == moi].iloc[0]
        ax.errorbar([m[x]], [q["attendu"]], yerr=[[q["attendu"] - q["bas"]], [q["haut"] - q["attendu"]]],
                    color=ENCRE2, fmt="_", markersize=12, capsize=3, linewidth=1.4)
        for i, c, n in ((moi, BLEU, "Messi"), (lui, ORANGE, "Neymar")):
            j = p[p[ident] == i].iloc[0]
            ax.scatter(j[x], j[y], s=60, color=c, zorder=4)
            ax.annotate(n, (j[x], j[y]), (-28, -4) if n == "Messi" else (12, 9) if cle != "retour_moyenne" else (0, 9),
                        textcoords="offset points",
                        ha="center", fontsize=9.5)
        ax.set_xlabel(noms[0])
        ax.set_ylabel(noms[1])
        ax.set_title(titre[0 if en else 1], loc="left", fontsize=10.5)
    viz._habiller(fig, "In these comparisons, Messi stays within the predicted range" if en else
                  "Dans ces deux comparaisons, Messi reste dans la fourchette attendue",
                  "Bar: 95% prediction interval for Messi, from a line fitted without him" if en else
                  "Barre : intervalle de prédiction à 95 % pour Messi, droite ajustée sans lui", _source(langue))
    return fig


FIGURES = {"1_tails": queues, "3_multiverse": multivers, "4_power": puissance, "2_predictions": predictions}
FRANCAIS = {"1_tails": "12_queues", "3_multiverse": "13_multivers", "4_power": "14_puissance",
            "2_predictions": "15_predictions"}


def tout() -> None:
    r = json.loads((config.REPORTS / "article.json").read_text(encoding="utf-8"))
    ARTICLE.mkdir(parents=True, exist_ok=True)
    for nom, f in FIGURES.items():
        viz.style()
        fig = f(r, "fr")
        fig.savefig(config.FIGURES / f"{FRANCAIS[nom]}.png")
        with mpl.rc_context():
            fig = f(r, "en")
            virgule, mpl.ticker.ScalarFormatter.__call__ = (mpl.ticker.ScalarFormatter.__call__,
                                                            viz.POINT)
            fig.savefig(ARTICLE / f"figure_{nom}.png", dpi=300)
            mpl.ticker.ScalarFormatter.__call__ = virgule
        plt.close("all")


if __name__ == "__main__":
    tout()
