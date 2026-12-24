"""Chaque choix fait à la main est modifié, un à la fois : Messi reste-t-il premier ?"""

from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd

from . import analyse, config, features, xt
from .features import AXES, MESURES


def _ligne(variante: str, scores: pd.Series, joueurs: pd.Series, ids: pd.Series) -> dict:
    messi = scores[ids == config.MESSI].iat[0]
    autres = scores[ids != config.MESSI]
    second = autres.idxmax()
    return {"variante": variante, "effectif": len(scores), "rang": int((autres > messi).sum()) + 1,
            "score": messi, "poursuivant": config.NOMS.get(ids[second], joueurs[second]),
            "score_poursuivant": autres[second],
            # Avance rapportée à la dispersion des dix meilleurs autres : comparable entre échelles.
            "avance": (messi - autres[second]) / autres.nlargest(10).std()}


def _score(pop: pd.DataFrame, colonnes=analyse.COLONNES) -> pd.Series:
    return analyse.ecarts(pop, *analyse.etalon(pop, colonnes)).mean(axis=1)


def part_equipe(table: pd.DataFrame) -> pd.DataFrame:
    """Remplace chaque total par la part du joueur dans la production de son équipe.

    Le dénominateur est ramené aux minutes du joueur. Une équipe dominante fabrique plus
    d'occasions pour tous : cette part retire l'avantage d'évoluer dans un club fort.
    """
    t = table.copy()
    cle = ["match_id", "equipe_id"]
    duree = t.groupby(cle)["minutes"].transform("max")
    for m in MESURES:
        equipe = t.groupby(cle)[m].transform("sum") * t["minutes"] / duree
        t[f"eq_{m}"] = equipe
    return t


def variantes(table_reference: pd.DataFrame, actions_ref: pd.DataFrame | None = None,
              presences: pd.DataFrame | None = None) -> pd.DataFrame:
    """Une ligne par variante. Les actions brutes ne servent qu'aux variantes de l'xT."""
    pop = analyse.population(table_reference)
    lignes = [_ligne("référence", _score(pop), pop["joueur"], pop["joueur_id"])]

    def ajouter(nom, p, score):
        lignes.append(_ligne(nom, score, p["joueur"], p["joueur_id"]))

    for seuil in (450, 1350, 1800):
        p = analyse.population(table_reference, minutes_min=seuil)
        ajouter(f"au moins {seuil} minutes", p, _score(p))
    p = analyse.population(table_reference, familles=("attaquant",))
    ajouter("attaquants seulement", p, _score(p))
    for axe, mesures in AXES.items():
        cols = [f"{m}_90" for m in MESURES if m not in mesures]
        ajouter(f"sans l'axe « {axe} »", pop, _score(pop, cols))
    for m, nom in MESURES.items():
        ajouter(f"sans « {nom.lower()} »".replace("(xg", "(xG").replace("(xa", "(xA").replace("(xt", "(xT"),
                pop, _score(pop, [f"{k}_90" for k in MESURES if k != m]))
    ecretes = analyse.ecarts(pop, *analyse.etalon(pop)).clip(upper=5)
    ajouter("écarts plafonnés à 5", pop, ecretes.mean(axis=1))
    rangs = pop[analyse.COLONNES].rank(pct=True)
    ajouter("percentiles au lieu d'écarts-types", pop, rangs.mean(axis=1))
    racine = np.sqrt(pop[analyse.COLONNES].clip(lower=0))
    ajouter("racine carrée (queues comprimées)", pop,
            ((racine - racine.mean()) / racine.std()).mean(axis=1))
    par_touche = pop[list(MESURES)].div(pop["touches"], axis=0)
    ajouter("par ballon touché, pas par minute", pop,
            ((par_touche - par_touche.mean()) / par_touche.std()).mean(axis=1))
    g = pop.groupby("championnat")[analyse.COLONNES]
    z = (pop[analyse.COLONNES] - g.transform("mean")) / g.transform("std")
    ajouter("comparé à son seul championnat", pop, z.mean(axis=1))

    parts = part_equipe(table_reference).groupby("joueur_id")[
        [*MESURES, *(f"eq_{m}" for m in MESURES)]].sum()
    parts = pd.DataFrame({m: parts[m] / parts[f"eq_{m}"] for m in MESURES}).loc[pop["joueur_id"]]
    z = ((parts - parts.mean()) / parts.std()).reset_index(drop=True)
    ajouter("part de la production de l'équipe", pop, z.mean(axis=1))

    if actions_ref is not None:
        for nom, grille, perte in (("grille xT 12 × 8", (12, 8), False),
                                   ("grille xT 24 × 16", (24, 16), False),
                                   ("xT avec coût des pertes", config.GRILLE_XT, True)):
            surface = xt.estimer(actions_ref, grille)
            a = features.enrichir(actions_ref, xt.estimer(actions_ref))
            gain = xt.valoriser(a, surface, grille, cout_perte=perte)
            a["xt"] = np.where(a["coup_arrete"], 0.0, gain)
            pres = presences[presences["match_id"].isin(table_reference["match_id"].unique())]
            t = features.par_match(a, pres).merge(
                table_reference[["match_id", "championnat"]].drop_duplicates(), on="match_id")
            p = analyse.population(t)
            ajouter(nom, p, _score(p))
    return pd.DataFrame(lignes)


def empreinte(table: pd.DataFrame) -> str:
    """Empreinte d'une table arrondie : deux exécutions doivent donner la même."""
    return hashlib.sha256(table.round(9).to_csv(index=False).encode()).hexdigest()


