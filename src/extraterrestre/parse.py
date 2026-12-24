"""Mise à plat : des événements imbriqués de StatsBomb à deux tables, actions et présences."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from . import collect, config

TYPES_ACTION = {"Pass", "Carry", "Dribble", "Shot", "Foul Won"}
COUPS_ARRETES = {"Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"}

# 25 postes StatsBomb ramenés à cinq familles.
FAMILLES = {
    "Goalkeeper": "gardien",
    "Back": "défenseur",
    "Wing Back": "défenseur",
    "Defensive Midfield": "milieu",
    "Center Midfield": "milieu",
    "Attacking Midfield": "attaquant",
    "Midfield": "milieu",
    "Wing": "attaquant",
    "Forward": "attaquant",
    "Striker": "attaquant",
}


def famille_poste(poste: str) -> str:
    """« Left Center Forward » → « attaquant ». Le motif le plus long gagne."""
    for motif in sorted(FAMILLES, key=len, reverse=True):
        if poste.endswith(motif):
            return FAMILLES[motif]
    # « Right Defensive Midfield », « Center Attacking Midfield »… sont couverts ci-dessus ;
    # un libellé inconnu doit se voir plutôt que d'être rangé au hasard.
    raise ValueError(f"poste inconnu : {poste!r}")


def horloge(evenements: list[dict]) -> dict[int, float]:
    """Minute de début réelle de chaque période (temps additionnel compris).

    Le champ `minute` repart à 45 en seconde période : le soustraire directement
    effacerait le temps additionnel de la première. On cumule donc les durées observées.
    """
    fins: dict[int, float] = {}
    for e in evenements:
        if e["period"] > 4:       # tirs au but : hors jeu
            continue
        fins[e["period"]] = max(fins.get(e["period"], 0.0), _secondes(e["timestamp"]) / 60)
    debuts, cumul = {}, 0.0
    for periode in sorted(fins):
        debuts[periode] = cumul
        cumul += fins[periode]
    debuts[99] = cumul            # fin du match
    return debuts


def _secondes(horodatage: str) -> float:
    h, m, s = horodatage.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def presences(evenements: list[dict], match_id: int) -> list[dict]:
    """Minutes jouées et poste principal de chaque joueur entré en jeu."""
    debuts = horloge(evenements)
    fin = debuts[99]
    entrees: dict[int, dict] = {}
    postes: dict[int, dict[str, float]] = {}
    courant: dict[int, tuple[str, float]] = {}

    def instant(e):
        return debuts[e["period"]] + _secondes(e["timestamp"]) / 60

    def clore(joueur, t):
        if joueur in courant:
            poste, depuis = courant.pop(joueur)
            postes[joueur][poste] = postes[joueur].get(poste, 0.0) + t - depuis

    def ouvrir(joueur, nom, equipe, poste, t):
        entrees.setdefault(joueur, {"joueur_id": joueur, "joueur": nom, "equipe_id": equipe["id"],
                                    "equipe": equipe["name"], "titulaire": t == 0})
        postes.setdefault(joueur, {})
        courant[joueur] = (poste, t)

    for e in evenements:
        if e["period"] > 4:
            continue
        genre, t = e["type"]["name"], instant(e)
        if genre == "Starting XI":
            for ligne in e["tactics"]["lineup"]:
                ouvrir(ligne["player"]["id"], ligne["player"]["name"], e["team"],
                       ligne["position"]["name"], 0.0)
        elif genre == "Tactical Shift":
            for ligne in e["tactics"]["lineup"]:
                j = ligne["player"]["id"]
                if j in courant:
                    clore(j, t)
                    courant[j] = (ligne["position"]["name"], t)
        elif genre == "Substitution":
            sortant, entrant = e["player"]["id"], e["substitution"]["replacement"]
            poste = courant.get(sortant, (e["position"]["name"], t))[0]
            clore(sortant, t)
            ouvrir(entrant["id"], entrant["name"], e["team"], poste, t)
        elif "player" in e:
            carton = (e.get("foul_committed", {}).get("card")
                      or e.get("bad_behaviour", {}).get("card") or {}).get("name", "")
            if carton in {"Red Card", "Second Yellow"}:
                clore(e["player"]["id"], t)
    for joueur in list(courant):
        clore(joueur, fin)

    lignes = []
    for joueur, infos in entrees.items():
        minutes = sum(postes[joueur].values())
        poste = max(postes[joueur], key=postes[joueur].get)
        lignes.append({"match_id": match_id, **infos, "minutes": minutes,
                       "poste": poste, "famille": famille_poste(poste)})
    return lignes


def actions(evenements: list[dict], match_id: int) -> list[dict]:
    """Une ligne par passe, conduite, dribble, tir ou faute obtenue."""
    xg_par_passe = {e["shot"]["key_pass_id"]: e["shot"]["statsbomb_xg"]
                    for e in evenements
                    if e["type"]["name"] == "Shot" and "key_pass_id" in e["shot"]}
    lignes = []
    for e in evenements:
        genre = e["type"]["name"]
        if genre not in TYPES_ACTION or e["period"] > 4 or "location" not in e:
            continue
        detail = e.get(genre.lower().replace(" ", "_"), {})
        arrivee = detail.get("end_location") or [None, None]
        issue = detail.get("outcome", {}).get("name")
        variante = detail.get("type", {}).get("name")
        lignes.append({
            "match_id": match_id,
            "equipe_id": e["team"]["id"],
            "joueur_id": e["player"]["id"],
            "genre": genre,
            "x": e["location"][0], "y": e["location"][1],
            "x2": arrivee[0], "y2": arrivee[1],
            # Une passe réussie n'a pas de champ `outcome` ; une conduite est toujours réussie.
            "reussi": {"Pass": issue is None, "Dribble": issue == "Complete",
                       "Shot": issue == "Goal"}.get(genre, True),
            "penalty": genre == "Shot" and variante == "Penalty",
            "coup_arrete": variante in COUPS_ARRETES or variante == "Penalty",
            "profondeur": genre == "Pass" and (
                detail.get("technique", {}).get("name") == "Through Ball"
                or bool(detail.get("through_ball"))),
            "passe_decisive": bool(detail.get("goal_assist")),
            "passe_cle": e["id"] in xg_par_passe,
            "xg": detail.get("statsbomb_xg", 0.0),
            "xa": xg_par_passe.get(e["id"], 0.0),
        })
    return lignes


def _un_match(match_id: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    evenements = collect.lire(f"events/{match_id}.json")
    return (pd.DataFrame(actions(evenements, match_id)),
            pd.DataFrame(presences(evenements, match_id)))


def calendrier() -> pd.DataFrame:
    """Tous les matchs du périmètre, une ligne par match."""
    lignes = []
    for (compet, saison), nom in config.PERIMETRE.items():
        for m in collect.lire(f"matches/{compet}/{saison}.json"):
            lignes.append({
                "match_id": m["match_id"], "competition_id": compet, "season_id": saison,
                "competition": m["competition"]["competition_name"],
                "saison": m["season"]["season_name"], "date": m["match_date"],
                "domicile_id": m["home_team"]["home_team_id"],
                "exterieur_id": m["away_team"]["away_team_id"],
                "domicile": m["home_team"]["home_team_name"],
                "exterieur": m["away_team"]["away_team_name"],
                "buts_domicile": m["home_score"], "buts_exterieur": m["away_score"],
            })
    return pd.DataFrame(lignes).drop_duplicates("match_id").reset_index(drop=True)


def mettre_a_plat(processus: int = 4) -> None:
    """Écrit `matchs`, `actions` et `presences` dans data/interim/."""
    config.INTERIM.mkdir(parents=True, exist_ok=True)
    matchs = calendrier()
    with ProcessPoolExecutor(processus) as pool:
        paires = list(pool.map(_un_match, matchs["match_id"], chunksize=20))
    matchs.to_parquet(config.INTERIM / "matchs.parquet")
    pd.concat([p[0] for p in paires], ignore_index=True).to_parquet(
        config.INTERIM / "actions.parquet")
    pd.concat([p[1] for p in paires], ignore_index=True).to_parquet(
        config.INTERIM / "presences.parquet")


if __name__ == "__main__":
    mettre_a_plat()
