"""Des actions aux profils de joueurs : neuf mesures, ramenées à 90 minutes."""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config, xt

# Neuf mesures, trois familles : marquer, faire marquer, faire avancer le ballon.
MESURES = {
    "buts": "Buts (hors penalty)",
    "xg": "Occasions (xG hors penalty)",
    "tirs": "Tirs",
    "xa": "Occasions offertes (xA)",
    "passes_cles": "Passes menant à un tir",
    "passes_profondeur": "Passes en profondeur",
    "xt": "Menace ajoutée (xT)",
    "progressions": "Passes et conduites vers le but",
    "dribbles": "Dribbles réussis",
}
AXES = {
    "marquer": ["buts", "xg", "tirs"],
    "faire marquer": ["xa", "passes_cles", "passes_profondeur"],
    "faire avancer": ["xt", "progressions", "dribbles"],
}


def _distance_but(x, y):
    return np.hypot(config.LONGUEUR - x, config.LARGEUR / 2 - y)


def enrichir(actions: pd.DataFrame, surface: np.ndarray, cout_perte: bool = False) -> pd.DataFrame:
    """Ajoute à chaque action les colonnes qui alimentent les neuf mesures."""
    a = actions.copy()
    genre = a["genre"]
    tir = (genre == "Shot") & ~a["penalty"]
    passe_jeu = (genre == "Pass") & ~a["coup_arrete"]
    mouvement = (passe_jeu | (genre == "Carry")) & a["reussi"]
    avant, apres = _distance_but(a["x"], a["y"]), _distance_but(a["x2"], a["y2"])
    # Progression : rapprocher le ballon d'au moins un quart de la distance au but,
    # dans les 60 % offensifs du terrain (sinon on compte les relances des défenseurs).
    a["progressions"] = mouvement & (apres <= 0.75 * avant) & (a["x"] >= 0.4 * config.LONGUEUR)
    a["buts"] = tir & a["reussi"]
    a["xg_hp"] = np.where(tir, a["xg"], 0.0)
    a["tirs"] = tir
    # Corners et coups francs exclus de la création : tirer les corners est une fonction,
    # pas un talent, et gonflerait les tireurs attitrés.
    a["xa_jeu"] = np.where(passe_jeu, a["xa"], 0.0)
    a["passes_cles"] = passe_jeu & a["passe_cle"]
    a["passes_profondeur"] = passe_jeu & a["profondeur"] & a["reussi"]
    a["xt"] = np.where(a["coup_arrete"], 0.0, xt.valoriser(a, surface, cout_perte=cout_perte))
    a["dribbles"] = (genre == "Dribble") & a["reussi"]
    a["touches"] = genre.isin(["Pass", "Shot", "Dribble"])
    return a


SOMMES = {"buts": "buts", "xg": "xg_hp", "tirs": "tirs", "xa": "xa_jeu",
          "passes_cles": "passes_cles", "passes_profondeur": "passes_profondeur", "xt": "xt",
          "progressions": "progressions", "dribbles": "dribbles", "touches": "touches"}


def par_match(actions_enrichies: pd.DataFrame, presences: pd.DataFrame) -> pd.DataFrame:
    """Totaux par joueur et par match, zéros compris pour qui n'a rien fait."""
    totaux = actions_enrichies.groupby(["match_id", "joueur_id"]).agg(
        **{nom: (col, "sum") for nom, col in SOMMES.items()}).reset_index()
    table = presences.merge(totaux, on=["match_id", "joueur_id"], how="left")
    table[list(SOMMES)] = table[list(SOMMES)].fillna(0.0).astype(float)
    return table


def profils(table_match: pd.DataFrame, cles=("joueur_id",), minutes_min=0.0) -> pd.DataFrame:
    """Agrège des lignes joueur-match en profils pour 90 minutes."""
    cles = list(cles)
    g = table_match.groupby(cles)
    p = g[["minutes", *SOMMES]].sum()
    p["matchs"] = g.size()
    p["joueur"] = g["joueur"].first()
    # Équipe et famille où le joueur a passé le plus de minutes.
    for col in ("equipe", "famille"):
        temps = table_match.groupby([*cles, col])["minutes"].sum().reset_index()
        meilleur = temps.sort_values("minutes").drop_duplicates(cles, keep="last")
        p[col] = meilleur.set_index(cles)[col]
    p = p[p["minutes"] >= minutes_min].copy()
    for nom in SOMMES:
        p[f"{nom}_90"] = p[nom] / p["minutes"] * 90
    return p.reset_index()


def reference(table_match: pd.DataFrame, matchs: pd.DataFrame) -> pd.DataFrame:
    """Lignes joueur-match des quatre championnats 2015/16."""
    ligues = pd.DataFrame([{"competition_id": c, "season_id": s, "championnat": n}
                           for (c, s), n in config.REFERENCE.items()])
    m = matchs.merge(ligues, on=["competition_id", "season_id"])
    return table_match.merge(m[["match_id", "championnat"]], on="match_id")
