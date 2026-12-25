"""Deux vérifications citées dans l'article : la règle des minutes et le rétrécissement."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import analyse, collect, config, exception, features, parse, wyscout

GENRES = {"Pass", "Shot", "Dribble", "Duel", "Clearance", "Foul Committed", "Foul Won",
          "Interception", "Goal Keeper"}
FICHIER = config.PROCESSED / "validation_minutes.json"


def minutes(n_matchs: int = 150) -> dict:
    """La règle « première et dernière action » appliquée à des matchs aux minutes connues."""
    m = pd.read_parquet(config.PROCESSED / "matchs.parquet")
    lignes = []
    for i in m.loc[m["season_id"] == 27, "match_id"].sample(n_matchs, random_state=1):
        evenements = collect.lire(f"events/{i}.json")
        debut = parse.horloge(evenements)
        a = pd.DataFrame(
            [(e["player"]["id"], e["team"]["id"],
              debut[e["period"]] + parse._secondes(e["timestamp"]) / 60)
             for e in evenements if e["period"] < 5 and e["type"]["name"] in GENRES and "player" in e],
            columns=["joueur_id", "equipe_id", "t"])
        vraies = pd.DataFrame(parse.presences(evenements, i))[["joueur_id", "minutes"]]
        for _, g in a.groupby("equipe_id"):
            lignes.append(wyscout.minutes_estimees(g, debut[99]).merge(
                vraies, on="joueur_id", suffixes=("_estimees", "_vraies")))
    t = pd.concat(lignes)
    ecart = t["minutes_estimees"] - t["minutes_vraies"]
    r = {"matchs": n_matchs, "n": len(t), "erreur_moyenne": float(ecart.abs().mean()),
         "biais": float(ecart.mean()),
         "r": float(np.corrcoef(t["minutes_estimees"], t["minutes_vraies"])[0, 1])}
    FICHIER.write_text(json.dumps(r, indent=1), encoding="utf-8")
    return r


def retrecissement(ref: pd.DataFrame, matchs: pd.DataFrame, minutes_min: float = 450) -> dict:
    """Matchs impairs prédits par les matchs pairs : quel rétrécissement se trompe le moins ?"""
    t = ref.merge(matchs[["match_id", "date"]], on="match_id").sort_values("date")
    moitie = t.groupby("joueur_id").cumcount() % 2
    a, b = t[moitie == 0], t[moitie == 1]
    pa, pb = analyse.population(a, minutes_min), analyse.population(b, minutes_min)
    modele = exception.retrecir(a, pa)
    moyenne, ecart = analyse.etalon(pa)
    apres = analyse.ecarts(pb, moyenne, ecart).mean(axis=1)
    apres.index = pb["joueur_id"]
    communs = [j for j in pa["joueur_id"] if j in apres.index]
    i = pd.Index(pa["joueur_id"]).get_indexer(communs)
    brut, bruit, y = modele["score"][i], modele["bruit"][i], apres[communs].to_numpy()
    tau2 = max(modele["score"].var(ddof=1) - (modele["bruit"]**2).mean(), 1e-9)
    haut = brut >= np.quantile(brut, 0.95)
    candidats = {"brut": brut, "commun": modele["fiabilite_score"] * brut,
                 "par_joueur": tau2 / (tau2 + bruit**2) * brut}
    return {"n": len(communs), **{k: {"tous": float(((y - v)**2).mean()),
                                      "meilleurs": float(((y - v)[haut]**2).mean())}
                                  for k, v in candidats.items()}}
