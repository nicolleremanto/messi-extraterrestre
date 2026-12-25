"""Le même protocole, appliqué à chaque population : StatsBomb 2015/16, puis Wyscout 2017/18.

Les règles sont figées dans docs/protocole.md, publié avant le calcul de la réplique.
"""

from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from . import analyse, config, exception, features, validation, wyscout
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
        pop[f"{m}_90"].idxmax(), "joueur"], "queue": 0.10,
        **exception.tester(pop[f"{m}_90"])} for m in MESURES]
    for nom, g in note.groupby("championnat"):
        h = g.sort_values("score", ascending=False).iloc[0]
        temoins += [{"population": nom, "mesure": "score", "premier_id": int(h["joueur_id"]),
                     "premier": h["joueur"], "queue": q, **exception.tester(g["score"], q)}
                    for q in (0.10, 0.20)]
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
            "forme_ic": exception.intervalle_forme(note["score"]),
            "scores": note["score"].round(4).tolist(),
            "test_liberal": exception.tester(note["score"], avec_premier=False),
            "temoins": temoins,
            "rangs_mesures": {m: int(note.loc[note["joueur_id"] == joueur, f"rang_{m}"].iloc[0])
                              for m in MESURES}}


def mondial(club: pd.DataFrame, tournoi: pd.DataFrame, joueur: int,
            sans: int | None = None) -> dict:
    """Score au Mondial prédit par le score en club, chez les AUTRES joueurs communs."""
    pop = analyse.population(club)
    moyenne, ecart = analyse.etalon(pop)
    x = analyse.ecarts(pop, moyenne, ecart).mean(axis=1)
    x.index = pop["joueur_id"]
    q = features.profils(tournoi, minutes_min=MINUTES_MONDIAL).set_index("joueur_id")
    y = analyse.ecarts(q, moyenne, ecart).mean(axis=1)
    ids = [i for i in x.index if i in y.index and i == i]
    d = pd.DataFrame({"club": x[ids], "mondial": y[ids], "minutes": q.loc[ids, "minutes"],
                      "joueur": q.loc[ids, "joueur"]})
    autres = d.drop(index=joueur)

    def predire(t):
        return exception.prediction(t["club"], t["mondial"], d.at[joueur, "club"],
                                    d.at[joueur, "mondial"], poids=t["minutes"])
    return {**predire(autres), "sans_neymar": predire(autres.drop(index=sans)), "points": d.reset_index(names="joueur_id").to_dict("records")}


def retour_moyenne(avant: pd.DataFrame, apres: pd.DataFrame, liens: pd.DataFrame,
                   joueur: int, sans: int) -> dict:
    """Score 2017/18 prédit par le score 2015/16 : le premier retombe-t-il dans le rang ?"""
    a, b = analyse.noter(analyse.population(avant)), analyse.noter(analyse.population(apres))
    d = (liens.merge(a[["joueur_id", "joueur", "score"]], left_on="statsbomb", right_on="joueur_id")
         .merge(b[["joueur_id", "score"]], left_on="wyscout", right_on="joueur_id",
                suffixes=("_avant", "_apres")))
    moi, autres = d[d["statsbomb"] == joueur], d[d["statsbomb"] != joueur]

    def predire(t):
        return exception.prediction(t["score_avant"], t["score_apres"],
                                    moi["score_avant"].iloc[0], moi["score_apres"].iloc[0])
    return {**predire(autres), "sans_neymar": predire(autres[autres["statsbomb"] != sans]), "points": d[["statsbomb", "joueur", "score_avant", "score_apres"]]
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
    r = {"variantes": len(mv), "classements": len(mv) // len(exception.CHOIX["queue"]),
         "premier": float((mv["rang"] == 1).mean()),
         "deux_premiers": float((mv["rang"] <= 2).mean()),
         "significatif": float((mv["p"] < SEUIL).mean()), "rang_median": float(mv["rang"].median())}
    for c in [*exception.CHOIX, "profondeur"]:
        r[c] = {str(k): {"premier": float((g["rang"] == 1).mean()),
                         "deux_premiers": float((g["rang"] <= 2).mean()),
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
    saisons = {"statsbomb_2015_16": (ref, config.MESSI), "wyscout_2017_18": (ligues, wyscout.MESSI)}
    with ProcessPoolExecutor(3) as pool:          # les parties longues sont indépendantes
        multi = {k: pool.submit(exception.multivers, *v) for k, v in saisons.items()}
        calibrage = {
            "calibration": pool.submit(exception.calibrer),
            "calibration_groupe": pool.submit(exception.calibrer_groupe),
            "calibration_liberal": pool.submit(exception.calibrer, multiple=(1.0, 2.0),
                                               avec_premier=False)}
        etudes = {k: pool.submit(etudier, *v) for k, v in saisons.items()}
        r = {k: {**etudes[k].result(), "multivers": resume_multivers(multi[k].result())}
             for k in saisons}
        r |= {k: v.result() for k, v in calibrage.items()}
    r["calibration_exponentiel"] = exception.calibrer_exponentiel()
    for k, (t, j) in saisons.items():
        z = exception.base(t, "100 ballons", "aucune", ("attaquant", "milieu"), 900, "ensemble")
        s = z.set_index("joueur_id").mean(axis=1)
        r[k]["rang_par_ballon"] = int((s > s[j]).sum()) + 1
    neymar = {k: next(x["joueur_id"] for x in r[k]["podium"] if x["joueur"].startswith("Neymar"))
              for k in saisons}
    r["mondial_2018_wyscout"] = mondial(ligues, tournoi, wyscout.MESSI, neymar["wyscout_2017_18"])
    for (c, s), nom in config.MONDIAUX.items():
        ids = matchs.loc[(matchs["competition_id"] == c) & (matchs["season_id"] == s), "match_id"]
        r[f"{nom.lower().replace(' ', '_')}_statsbomb"] = mondial(
            ref, sb[sb["match_id"].isin(ids)], config.MESSI, neymar["statsbomb_2015_16"])
    r["retour_moyenne"] = retour_moyenne(ref, ligues, liens, config.MESSI,
                                         neymar["statsbomb_2015_16"])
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
    r["minutes_2017_18"] = {"messi": temps[wyscout.MESSI], "neymar": temps[neymar["wyscout_2017_18"]]}
    r["grille_xt"] = f"{config.GRILLE_XT[0]} × {config.GRILLE_XT[1]}"
    r["validation_minutes"] = json.loads(validation.FICHIER.read_text(encoding="utf-8"))
    r["validation_retrecissement"] = validation.retrecissement(ref, matchs)
    (config.REPORTS / "article.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return r


if __name__ == "__main__":
    tout()
