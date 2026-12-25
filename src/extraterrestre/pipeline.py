"""Orchestration : python -m extraterrestre.pipeline [--etapes collecte parsing …]."""

from __future__ import annotations

import argparse
import json
import sys
import time

import pandas as pd

from . import analyse, collect, config, features, parse, quality, replique, robustesse, validation, wyscout, xt

ETAPES = ["collecte", "parsing", "tables", "qualite", "resultats", "robustesse", "figures",
          "wyscout", "article"]


def charger(nom: str) -> pd.DataFrame:
    """Relit une table de data/processed (versionnée) ou data/interim (reconstruite)."""
    for dossier in (config.PROCESSED, config.INTERIM):
        chemin = dossier / f"{nom}.parquet"
        if chemin.exists():
            return pd.read_parquet(chemin)
    raise FileNotFoundError(f"{nom}.parquet absent : lancez « make pipeline »")


def _ids_reference(matchs):
    return matchs.loc[[(c, s) in config.REFERENCE for c, s in
                       zip(matchs["competition_id"], matchs["season_id"])], "match_id"]


def tables() -> None:
    """Trois tables légères, versionnées, suffisent à rejouer toute l'analyse."""
    actions, presences, matchs = (pd.read_parquet(config.INTERIM / f"{n}.parquet")
                                  for n in ("actions", "presences", "matchs"))
    surface = xt.estimer(actions[actions["match_id"].isin(_ids_reference(matchs))])
    table = features.par_match(features.enrichir(actions, surface), presences)
    # Deux décimales de seconde n'apportent rien et doublent la taille du fichier.
    table[["minutes", "xg", "xa", "xt"]] = table[["minutes", "xg", "xa", "xt"]].round(5)
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    matchs.to_parquet(config.PROCESSED / "matchs.parquet", compression="zstd")
    table.to_parquet(config.PROCESSED / "joueur_match.parquet", compression="zstd")
    colonnes = ["match_id", "equipe_id", "joueur_id", "x", "y", "xg", "reussi", "penalty"]
    actions.loc[actions["genre"] == "Shot", colonnes].reset_index(drop=True).to_parquet(
        config.PROCESSED / "tirs.parquet", compression="zstd")
    pd.DataFrame(surface.reshape(config.GRILLE_XT)).to_csv(
        config.PROCESSED / "surface_xt.csv", index=False)


def resultats() -> dict:
    """Tous les chiffres du rapport, dans un seul fichier JSON."""
    matchs, table, tirs = charger("matchs"), charger("joueur_match"), charger("tirs")
    ref = features.reference(table, matchs)
    pop = analyse.population(ref)
    note = analyse.noter(pop)
    messi, second = note.iloc[0], note.iloc[1]
    autres = note.loc[note["joueur_id"] != config.MESSI, "score"]
    boot = analyse.reechantillonner(ref, pop, [int(messi["joueur_id"]), int(second["joueur_id"])])
    poids = analyse.ponderations(pop)
    t = analyse.tirs_liga(tirs, matchs, table)
    conv = analyse.conversion(t)
    monde = analyse.mondiaux(table, matchs, pop)
    avec = analyse.avec_sans(tirs, matchs, table)
    carriere = analyse.carriere(table, matchs, pop)
    dep = analyse.dependance(ref, pop, "passes_profondeur")
    return {
        "sans_passes_profondeur": dep.iloc[1].to_dict(),
        "rarete_selon_seuil": analyse.seuils_rarete(note).to_dict("records"),
        "series_courtes": analyse.series_courtes(table, matchs, pop).to_dict("records"),
        "saisons_sans_ambiguite": int((carriere["bas"] > second["score"]).sum()),
        "population": len(pop),
        "premier": messi["joueur"], "score": float(messi["score"]),
        "pire_rang": int(messi["pire_rang"]),
        "second": second["joueur"], "score_second": float(second["score"]),
        "meilleur_pire_rang_autres": int(note.loc[note["joueur_id"] != config.MESSI, "pire_rang"].min()),
        "rarete": analyse.rarete(autres.to_numpy(), messi["score"]),
        "ic_score": boot.iloc[:, 0].quantile([0.025, 0.975]).tolist(),
        "ic_second": boot.iloc[:, 1].quantile([0.025, 0.975]).tolist(),
        "p_devant_second": float((boot.iloc[:, 0] > boot.iloc[:, 1]).mean()),
        "part_ponderations_premier": float(
            poids.loc[poids["joueur_id"] == config.MESSI, "part_premier"].sum()),
        "saisons_en_tete": int((carriere["rang_equivalent"] == 1).sum()),
        "mondiaux": monde.loc[monde["joueur_id"] == config.MESSI,
                              ["saison", "minutes", "score", "rang", "effectif"]].to_dict("records"),
        "conversion": conv["ratio"].to_dict(),
        "finition_brute": analyse.finition(t)[1],
        "finition_corrigee": analyse.finition(t, facteur=conv.loc["coéquipiers", "ratio"])[1],
        "avec_sans": avec.assign(avec=avec["minutes_messi"] > 0).groupby("avec")[
            ["xg_pour", "xg_contre", "points"]].mean().rename(index=str).to_dict("index"),
        "matchs_sans": int((avec["minutes_messi"] == 0).sum()),
    }


def main(arguments=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--etapes", nargs="+", choices=ETAPES, default=ETAPES)
    etapes = parser.parse_args(arguments).etapes
    for etape in [e for e in ETAPES if e in etapes]:
        debut = time.perf_counter()
        if etape == "collecte":
            collect.collecter()
        elif etape == "parsing":
            parse.mettre_a_plat()
        elif etape == "tables":
            tables()
        elif etape == "qualite":
            bilan = quality.controler_tout(charger("matchs"), charger("joueur_match"),
                                           charger("tirs"), charger("joueur_match"))
            bilan.to_csv(config.PROCESSED / "controles_qualite.csv", index=False)
            print(bilan.to_string(index=False))
            if (bilan["statut"] == quality.ECHEC).any():
                print("Un contrôle a échoué : la suite est interrompue.", file=sys.stderr)
                return 1
        elif etape == "resultats":
            config.REPORTS.mkdir(exist_ok=True)
            (config.REPORTS / "resultats.json").write_text(
                json.dumps(resultats(), indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
        elif etape == "robustesse":
            matchs = charger("matchs")
            actions = pd.read_parquet(config.INTERIM / "actions.parquet")
            robustesse.variantes(
                features.reference(charger("joueur_match"), matchs),
                actions[actions["match_id"].isin(_ids_reference(matchs))],
                pd.read_parquet(config.INTERIM / "presences.parquet"),
            ).to_csv(config.PROCESSED / "sensibilite.csv", index=False)
        elif etape == "figures":
            from . import viz
            viz.tout()
        elif etape == "wyscout":
            wyscout.preparer()
            replique.sans_conduites()
            validation.minutes()
        elif etape == "article":
            from . import viz_article
            replique.tout()
            viz_article.tout()
        print(f"[{etape}] {time.perf_counter() - debut:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
