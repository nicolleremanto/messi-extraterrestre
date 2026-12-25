"""Le même protocole, appliqué à chaque population : StatsBomb 2015/16, puis Wyscout 2017/18.

Les règles sont figées dans docs/protocole.md, publié avant le calcul de la réplique.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import analyse, config, exception, features, wyscout
from .features import MESURES

SEUIL = 0.05
MINUTES_MONDIAL = 180
SANS_PROFONDEUR = [f"{m}_90" for m in MESURES if m != "passes_profondeur"]


def etudier(table: pd.DataFrame, joueur: int) -> dict:
    """Rang, incertitude, test du maximum et témoins pour une population."""
    pop = analyse.population(table)
    note = analyse.noter(pop)
    sans = analyse.noter(pop, SANS_PROFONDEUR)
    modele = exception.retrecir(table, pop)
    proba = exception.probabilite_premier(modele)
    latent = pop.assign(brut=modele["score"], latent=modele["score_latent"],
                        erreur=modele["erreur"], proba=proba).sort_values("latent", ascending=False)

    def rang(t):
        return int(np.flatnonzero(t["joueur_id"].to_numpy() == joueur)[0]) + 1

    def tests(scores):
        return {str(q): exception.tester(scores, q) for q in (0.05, 0.10, 0.20)}

    # Témoins : le premier de CHAQUE mesure et de chaque championnat passe le même test.
    temoins = [{"population": "ensemble", "mesure": m, "premier_id": int(
        pop.loc[pop[f"{m}_90"].idxmax(), "joueur_id"]), "premier": pop.loc[
        pop[f"{m}_90"].idxmax(), "joueur"], **exception.tester(pop[f"{m}_90"])} for m in MESURES]
    for nom, g in note.groupby("championnat"):
        h = g.sort_values("score", ascending=False).iloc[0]
        temoins.append({"population": nom, "mesure": "score", "premier_id": int(h["joueur_id"]),
                        "premier": h["joueur"], **exception.tester(g["score"], 0.20)})
    colonnes = ["joueur_id", "joueur", "brut", "latent", "erreur", "proba"]
    return {"n": len(pop), "rang": rang(note), "rang_sans_profondeur": rang(sans),
            "fiabilite": modele["fiabilite_score"],
            "podium": latent[colonnes].head(5).to_dict("records"),
            "joueur": latent.loc[latent["joueur_id"] == joueur, colonnes].iloc[0].to_dict(),
            "tests": tests(note["score"]), "tests_sans_profondeur": tests(sans["score"]),
            "groupe": {str(q): exception.tester_groupe(note["score"], q) for q in (0.05, 0.10, 0.20)},
            "groupe_sans_profondeur": {str(q): exception.tester_groupe(sans["score"], q)
                                       for q in (0.05, 0.10, 0.20)},
            "exponentiel": {str(q): exception.tester_exponentiel(note["score"], q)
                            for q in (0.05, 0.10, 0.20)},
            "scores": note["score"].round(4).tolist(),
            "test_liberal": exception.tester(note["score"], avec_premier=False),
            "temoins": temoins,
            "rangs_mesures": {m: int(note.loc[note["joueur_id"] == joueur, f"rang_{m}"].iloc[0])
                              for m in MESURES}}


def mondial(club: pd.DataFrame, tournoi: pd.DataFrame, joueur: int,
            joueur_tournoi: int | None = None, liens: dict | None = None) -> dict:
    """Score au Mondial prédit par le score en club, chez les AUTRES joueurs communs."""
    pop = analyse.population(club)
    moyenne, ecart = analyse.etalon(pop)
    x = analyse.ecarts(pop, moyenne, ecart).mean(axis=1)
    x.index = pop["joueur_id"].map(liens) if liens else pop["joueur_id"]
    q = features.profils(tournoi, minutes_min=MINUTES_MONDIAL).set_index("joueur_id")
    y = analyse.ecarts(q, moyenne, ecart).mean(axis=1)
    ids = [i for i in x.index if i in y.index and i == i]
    d = pd.DataFrame({"club": x[ids], "mondial": y[ids], "minutes": q.loc[ids, "minutes"],
                      "joueur": q.loc[ids, "joueur"]})
    moi = joueur_tournoi or joueur
    if moi not in d.index:
        return {"n": len(d), "absent": True}
    autres = d.drop(index=moi)
    r = exception.prediction(autres["club"], autres["mondial"], d.at[moi, "club"],
                             d.at[moi, "mondial"], poids=autres["minutes"])
    return {**r, "points": d.reset_index(names="joueur_id").to_dict("records")}


def retour_moyenne(avant: pd.DataFrame, apres: pd.DataFrame, liens: pd.DataFrame,
                   joueur: int) -> dict:
    """Score 2017/18 prédit par le score 2015/16 : le premier retombe-t-il dans le rang ?"""
    a, b = analyse.noter(analyse.population(avant)), analyse.noter(analyse.population(apres))
    d = (liens.merge(a[["joueur_id", "joueur", "score"]], left_on="statsbomb", right_on="joueur_id")
         .merge(b[["joueur_id", "score"]], left_on="wyscout", right_on="joueur_id",
                suffixes=("_avant", "_apres")))
    moi, autres = d[d["statsbomb"] == joueur], d[d["statsbomb"] != joueur]
    r = exception.prediction(autres["score_avant"], autres["score_apres"],
                             moi["score_avant"].iloc[0], moi["score_apres"].iloc[0])
    return {**r, "points": d[["statsbomb", "joueur", "score_avant", "score_apres"]]
            .to_dict("records")}


def accord_fournisseurs(sb_mondial: pd.DataFrame, wy_mondial: pd.DataFrame,
                        liens: dict) -> dict:
    """Mêmes joueurs, mêmes 64 matchs, deux fournisseurs : les mesures disent-elles pareil ?"""
    a = features.profils(sb_mondial, minutes_min=MINUTES_MONDIAL)
    b = features.profils(wy_mondial, minutes_min=MINUTES_MONDIAL).set_index("joueur_id")
    a = a[a["famille"].isin(["attaquant", "milieu"])].copy()
    a["w"] = a["joueur_id"].map(liens)
    a = a[a["w"].isin(b.index)]
    x, y = a[analyse.COLONNES].to_numpy(), b.loc[a["w"], analyse.COLONNES].to_numpy()

    def score(v):
        return ((v - v.mean(axis=0)) / v.std(axis=0, ddof=1)).mean(axis=1)

    return {"n": len(a), "score": float(np.corrcoef(score(x), score(y))[0, 1]),
            "minutes_ecart_moyen": float(np.abs(a["minutes"].to_numpy()
                                                - b.loc[a["w"], "minutes"].to_numpy()).mean()),
            "mesures": {m: float(np.corrcoef(x[:, i], y[:, i])[0, 1])
                        for i, m in enumerate(MESURES)}}


def resume_multivers(mv: pd.DataFrame) -> dict:
    r = {"variantes": len(mv), "premier": float((mv["rang"] == 1).mean()),
         "significatif": float((mv["p"] < SEUIL).mean()), "rang_median": float(mv["rang"].median())}
    for c in [*exception.CHOIX, "profondeur"]:
        r[c] = {str(k): {"premier": float((g["rang"] == 1).mean()),
                         "significatif": float((g["p"] < SEUIL).mean())} for k, g in mv.groupby(c)}
    return r


def sans_conduites() -> dict:
    """2015/16 sans aucune conduite de balle : Wyscout n'en publie presque pas."""
    from . import xt
    actions = pd.read_parquet(config.INTERIM / "actions.parquet")
    presences = pd.read_parquet(config.INTERIM / "presences.parquet")
    matchs = pd.read_parquet(config.PROCESSED / "matchs.parquet")
    dedans = [(c, s) in config.REFERENCE for c, s in zip(matchs["competition_id"],
                                                         matchs["season_id"])]
    ids = matchs.loc[dedans, "match_id"]
    a = actions[actions["match_id"].isin(ids) & (actions["genre"] != "Carry")]
    t = features.par_match(features.enrichir(a, xt.estimer(a)),
                           presences[presences["match_id"].isin(ids)])
    n = analyse.noter(analyse.population(features.reference(t, matchs)))
    r = {"podium": n[["joueur", "score"]].head(3).to_dict("records"),
         "test": exception.tester(n["score"])}
    (config.PROCESSED / "sans_conduites.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


def tout() -> dict:
    """Exécute le protocole sur les deux populations et écrit reports/article.json."""
    sb = pd.read_parquet(config.PROCESSED / "joueur_match.parquet")
    matchs = pd.read_parquet(config.PROCESSED / "matchs.parquet")
    wy = pd.read_parquet(config.PROCESSED / "wyscout_joueur_match.parquet")
    liens = pd.read_parquet(config.PROCESSED / "appariement.parquet")
    ref = features.reference(sb, matchs)
    ligues = wy[~wy["competition"].isin(["Mondial 2018", "Euro 2016"])].rename(
        columns={"competition": "championnat"})
    tournoi = wy[wy["competition"] == "Mondial 2018"]
    r = {"statsbomb_2015_16": etudier(ref, config.MESSI),
         "wyscout_2017_18": etudier(ligues, wyscout.MESSI)}
    for nom, t, j in (("statsbomb_2015_16", ref, config.MESSI),
                      ("wyscout_2017_18", ligues, wyscout.MESSI)):
        r[nom]["multivers"] = resume_multivers(exception.multivers(t, j))
    r["mondial_2018_wyscout"] = mondial(ligues, tournoi, wyscout.MESSI)
    for (c, s), nom in config.MONDIAUX.items():
        ids = matchs.loc[(matchs["competition_id"] == c) & (matchs["season_id"] == s), "match_id"]
        r[f"{nom.lower().replace(' ', '_')}_statsbomb"] = mondial(
            ref, sb[sb["match_id"].isin(ids)], config.MESSI)
    r["retour_moyenne"] = retour_moyenne(ref, ligues, liens, config.MESSI)
    d = pd.DataFrame(r["retour_moyenne"]["points"])
    deux = d[["score_avant", "score_apres"]].mean(axis=1)
    r["deux_saisons"] = {"n": len(d), "premier": d.loc[deux.idxmax(), "joueur"],
                         "tests": {str(q): exception.tester(deux, q) for q in (0.05, 0.10, 0.20)},
                         "groupe": {str(q): exception.tester_groupe(deux, q)
                                    for q in (0.05, 0.10, 0.20)}}
    tous = pd.read_parquet(config.PROCESSED / "appariement_mondial.parquet")
    c, s = next(k for k, v in config.MONDIAUX.items() if v == "Mondial 2018")
    ids = matchs.loc[(matchs["competition_id"] == c) & (matchs["season_id"] == s), "match_id"]
    r["accord_fournisseurs"] = accord_fournisseurs(
        sb[sb["match_id"].isin(ids)], tournoi, dict(zip(tous["statsbomb"], tous["wyscout"])))
    r["sans_conduites"] = json.loads(
        (config.PROCESSED / "sans_conduites.json").read_text(encoding="utf-8"))
    temps = ligues.groupby("joueur_id")["minutes"].sum()
    neymar = next(x["joueur_id"] for x in r["wyscout_2017_18"]["podium"] if x["joueur"] == "Neymar")
    r["minutes_2017_18"] = {"messi": temps[wyscout.MESSI], "neymar": temps[neymar]}
    r["grille_xt"] = f"{config.GRILLE_XT[0]} × {config.GRILLE_XT[1]}"
    r["calibration"] = exception.calibrer(multiple=(1.0, 1.5, 2.0, 3.0))
    r["calibration_exponentiel"] = exception.calibrer_exponentiel()
    r["calibration_liberal"] = exception.calibrer(multiple=(1.0, 2.0), avec_premier=False)
    (config.REPORTS / "article.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return r


if __name__ == "__main__":
    tout()
