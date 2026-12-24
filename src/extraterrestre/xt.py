"""Menace attendue (« expected threat », xT) : combien vaut chaque zone du terrain.

Le but ne récompense que le dernier geste. Pour créditer une passe ou une conduite qui
rapproche du but, on estime la probabilité de marquer dans la suite de l'action depuis
chaque zone, en résolvant xT(z) = P(tir|z)·P(but|tir,z) + P(déplacer|z)·Σ T(z→z')·xT(z').
Modèle de Karun Singh (2018), réestimé ici sur la population de référence.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def zone(x, y, grille=config.GRILLE_XT) -> np.ndarray:
    """Indice de la case (colonne × lignes + ligne) contenant chaque point."""
    nx, ny = grille
    i = np.clip((np.asarray(x, float) / config.LONGUEUR * nx).astype(int), 0, nx - 1)
    j = np.clip((np.asarray(y, float) / config.LARGEUR * ny).astype(int), 0, ny - 1)
    return i * ny + j


def estimer(actions: pd.DataFrame, grille=config.GRILLE_XT, tolerance=1e-9) -> np.ndarray:
    """Surface xT, une valeur par case. Les penalties et les fautes sont exclus."""
    n = grille[0] * grille[1]
    jeu = actions[~actions["penalty"]]
    tirs = jeu[jeu["genre"] == "Shot"]
    mouvements = jeu[jeu["genre"].isin(["Pass", "Carry"]) & jeu["x2"].notna()]

    z_tirs = zone(tirs["x"], tirs["y"], grille)
    n_tirs = np.bincount(z_tirs, minlength=n)
    # xG plutôt que buts : même espérance, beaucoup moins de bruit par case.
    xg = np.bincount(z_tirs, weights=tirs["xg"], minlength=n)
    depart = zone(mouvements["x"], mouvements["y"], grille)
    n_mvt = np.bincount(depart, minlength=n)
    total = np.maximum(n_tirs + n_mvt, 1)

    ok = mouvements["reussi"].to_numpy()
    arrivee = zone(mouvements["x2"], mouvements["y2"], grille)
    transition = np.bincount(depart[ok] * n + arrivee[ok], minlength=n * n).reshape(n, n)
    # Diviser par TOUTES les tentatives : un mouvement raté vaut zéro.
    transition = transition / total[:, None]
    gain = xg / total

    valeur = np.zeros(n)
    while True:
        nouvelle = gain + transition @ valeur
        if np.abs(nouvelle - valeur).max() < tolerance:
            return nouvelle
        valeur = nouvelle


def valoriser(actions: pd.DataFrame, surface: np.ndarray, grille=config.GRILLE_XT,
              cout_perte: bool = False) -> np.ndarray:
    """xT ajouté par chaque passe ou conduite ; 0 pour le reste.

    `cout_perte=True` retire la valeur de la case de départ aux passes ratées :
    variante de robustesse qui pénalise les joueurs qui tentent beaucoup.
    """
    gain = np.zeros(len(actions))
    bouge = (actions["genre"].isin(["Pass", "Carry"]) & actions["x2"].notna()).to_numpy()
    a = actions[bouge]
    depart = surface[zone(a["x"], a["y"], grille)]
    delta = surface[zone(a["x2"], a["y2"], grille)] - depart
    rate = ~a["reussi"].to_numpy()
    gain[bouge] = np.where(rate, -depart if cout_perte else 0.0, delta)
    return gain
