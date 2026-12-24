"""Contrôles de qualité : une erreur de données donne un tableau plausible et faux."""

from __future__ import annotations

import pandas as pd

from . import config
from .features import MESURES

OK, ALERTE, ECHEC = "ok", "alerte", "echec"


def _controle(nom, constat, statut, commentaire="") -> dict:
    return {"contrôle": nom, "constat": constat, "statut": statut, "commentaire": commentaire}


def unicite(table: pd.DataFrame, cles: list[str], nom: str) -> dict:
    d = int(table.duplicated(cles).sum())
    return _controle(f"unicité {nom}", f"{len(table)} lignes, {d} doublon(s)", OK if d == 0 else ECHEC)


def completude_championnats(matchs: pd.DataFrame) -> list[dict]:
    """Un championnat de n clubs compte n(n−1) matchs : la référence l'exige à 1 % près."""
    lignes = []
    for (c, s), nom in config.REFERENCE.items():
        m = matchs[(matchs["competition_id"] == c) & (matchs["season_id"] == s)]
        n = pd.concat([m["domicile_id"], m["exterieur_id"]]).nunique()
        attendu = n * (n - 1)
        part = len(m) / attendu if attendu else 0.0
        statut = OK if part == 1 else ALERTE if part >= 0.99 else ECHEC
        lignes.append(_controle(f"calendrier complet : {nom}", f"{len(m)} matchs sur {attendu}", statut,
                                "" if statut == OK else "matchs absents de la source"))
    return lignes


def durees(presences: pd.DataFrame) -> list[dict]:
    t = presences.groupby("match_id")["minutes"].agg(["max", "sum"])
    long = int(((t["max"] < 85) | (t["max"] > 145)).sum())
    # Onze joueurs par équipe, moins les expulsions et blessures : 22 × durée au plus.
    ratio = t["sum"] / (22 * t["max"])
    hors = int(((ratio > 1.001) | (ratio < 0.85)).sum())
    return [_controle("durée de match plausible (85 à 145 min)", f"{long} match(s) hors bornes",
                      OK if long == 0 else ALERTE if long <= 5 else ECHEC),
            _controle("minutes distribuées ≤ 22 × durée", f"{hors} match(s) hors bornes, "
                      f"ratio moyen {ratio.mean():.3f}", OK if hors == 0 else ALERTE if hors <= 5 else ECHEC)]


def titulaires(presences: pd.DataFrame) -> dict:
    n = presences[presences["titulaire"]].groupby(["match_id", "equipe_id"]).size()
    faux = int((n != 11).sum())
    return _controle("onze titulaires par équipe", f"{faux} équipe(s) sur {len(n)} en écart",
                     OK if faux == 0 else ECHEC)


def score_officiel(tirs: pd.DataFrame, matchs: pd.DataFrame) -> list[dict]:
    """Les buts reconstruits depuis les tirs ne dépassent jamais le score officiel.

    L'écart restant est fait des buts contre son camp, qui ne sont pas des tirs.
    """
    buts = tirs[tirs["reussi"]].groupby("match_id").size()
    officiel = matchs.set_index("match_id")[["buts_domicile", "buts_exterieur"]].sum(axis=1)
    ecart = officiel - buts.reindex(officiel.index, fill_value=0)
    trop = int((ecart < 0).sum())
    csc = ecart.clip(lower=0).sum() / officiel.sum()
    return [_controle("buts reconstruits ≤ score officiel", f"{trop} match(s) en excès sur {len(ecart)}",
                      OK if trop == 0 else ECHEC),
            _controle("écart au score = buts contre son camp", f"{100 * csc:.1f} % des buts",
                      OK if csc < 0.05 else ECHEC, "2 à 4 % attendus en championnat")]


def buts_messi(tirs: pd.DataFrame, matchs: pd.DataFrame) -> dict:
    """Contrôle externe : les totaux officiels de Messi, saison par saison."""
    liga = matchs[matchs["competition_id"] == 11][["match_id", "saison"]]
    b = (tirs[(tirs["joueur_id"] == config.MESSI) & tirs["reussi"]].merge(liga, on="match_id")
         .groupby("saison").size())
    faux = {s: (int(b.get(s, 0)), n) for s, n in config.BUTS_OFFICIELS.items() if b.get(s, 0) != n}
    return _controle("buts de Messi = palmarès officiel", f"{len(config.BUTS_OFFICIELS) - len(faux)} saisons "
                     f"exactes sur {len(config.BUTS_OFFICIELS)}", OK if not faux else ECHEC, str(faux or ""))


def bornes(tirs: pd.DataFrame, table: pd.DataFrame) -> list[dict]:
    hors = int((~tirs["xg"].between(0, 1)).sum())
    manquants = int(table[list(MESURES)].isna().sum().sum())
    negatifs = int((table[[m for m in MESURES if m != "xt"]] < 0).sum().sum())
    return [_controle("xG entre 0 et 1", f"{hors} hors bornes sur {len(tirs)} tirs", OK if hors == 0 else ECHEC),
            _controle("mesures complètes et positives", f"{manquants} manquante(s), {negatifs} négative(s)",
                      OK if manquants + negatifs == 0 else ECHEC)]


def calibrage_xg(tirs: pd.DataFrame, matchs: pd.DataFrame) -> dict:
    ref = matchs[[(c, s) in config.REFERENCE for c, s in zip(matchs["competition_id"], matchs["season_id"])]]
    t = tirs[tirs["match_id"].isin(ref["match_id"]) & ~tirs["penalty"]]
    r = t["reussi"].sum() / t["xg"].sum()
    return _controle("calibrage du modèle xG (buts / xG)", f"{r:.3f} sur {len(t)} tirs",
                     OK if abs(r - 1) < 0.02 else ALERTE if abs(r - 1) < 0.10 else ECHEC,
                     "le modèle sous-estime légèrement les buts : voir l'épreuve 6")


def controler_tout(matchs, presences, tirs, table) -> pd.DataFrame:
    lignes = [unicite(matchs, ["match_id"], "des matchs"),
              unicite(presences, ["match_id", "joueur_id"], "joueur-match"),
              *completude_championnats(matchs), *durees(presences), titulaires(presences),
              *score_officiel(tirs, matchs), buts_messi(tirs, matchs), *bornes(tirs, table),
              calibrage_xg(tirs, matchs)]
    return pd.DataFrame(lignes)
