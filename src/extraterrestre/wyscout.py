"""Seconde population, chez un autre fournisseur : Wyscout, saison 2017/18.

Cinq championnats complets (Bundesliga comprise) et le Mondial 2018, publiés sous licence
CC BY 4.0 par Pappalardo et al. (2019). Les définitions diffèrent de StatsBomb : on
reconstruit les neuf mêmes mesures et on analyse cette saison à part, sans fusion.

Trois choses manquent dans ces fichiers et sont reconstruites ici :
    les minutes jouées (déduites de la première et de la dernière action),
    les conduites de balle (accélérations et duels offensifs gagnés),
    les xG (régression logistique, chaque match prédit par un modèle qui ne l'a pas vu).
"""

from __future__ import annotations

import gzip
import json
import re
import unicodedata
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import collect, config, features, xt

COMMIT = "ebc4c54c1093c420a81ce442c69e4186fab33bb4"
URL = f"https://raw.githubusercontent.com/koenvo/wyscout-soccer-match-event-dataset/{COMMIT}/processed"
DOSSIER = config.RAW / "wyscout"
MESSI = 3359
COMPETITIONS = {"matches_England.json": "Premier League", "matches_France.json": "Ligue 1",
                "matches_Germany.json": "Bundesliga", "matches_Italy.json": "Serie A",
                "matches_Spain.json": "Liga", "matches_World_Cup.json": "Mondial 2018",
                "matches_European_Championship.json": "Euro 2016"}
# Nombre officiel de matchs : contrôle bloquant de complétude.
ATTENDUS = {"Premier League": 380, "Ligue 1": 380, "Bundesliga": 306, "Serie A": 380,
            "Liga": 380, "Mondial 2018": 64, "Euro 2016": 51}
ROLES = {"GK": "gardien", "DF": "défenseur", "MD": "milieu", "FW": "attaquant"}


# --- Collecte ---------------------------------------------------------------------

def calendrier() -> pd.DataFrame:
    """Matchs et compétitions, lus dans l'index du miroir."""
    lignes = re.findall(r"^\|\[(\d+)\][^|]*\|(.*?)\|(.*?)\|(\S+\.json)\|", (DOSSIER / "index.md")
                        .read_text(encoding="utf-8"), flags=re.M)
    m = pd.DataFrame(lignes, columns=["match_id", "affiche", "date", "fichier"])
    m["match_id"] = m["match_id"].astype(int)
    m["competition"] = m.pop("fichier").map(COMPETITIONS)
    m[["buts_domicile", "buts_exterieur"]] = (
        m["affiche"].str.extract(r", (\d+) - (\d+)").astype(float))
    return m


def collecter(fils: int = 12) -> None:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    session = collect._session()
    index = DOSSIER / "index.md"
    if not index.exists():
        r = session.get(f"{URL}/README.md", timeout=60)
        r.raise_for_status()
        index.write_bytes(r.content)

    def un(i):
        cible = DOSSIER / f"{i}.json.gz"
        if cible.exists():
            return
        r = session.get(f"{URL}/files/{i}.json", timeout=60)
        r.raise_for_status()
        json.loads(r.content)
        provisoire = cible.with_suffix(".tmp")
        provisoire.write_bytes(gzip.compress(r.content, compresslevel=4, mtime=0))
        provisoire.replace(cible)

    with ThreadPoolExecutor(fils) as pool:
        list(pool.map(un, calendrier()["match_id"]))


# --- Minutes ----------------------------------------------------------------------

def minutes_estimees(actions: pd.DataFrame, duree: float) -> pd.DataFrame:
    """Entrée et sortie de chaque joueur d'UNE équipe dans UN match (`joueur_id`, `t`).

    Les onze premiers à toucher le ballon sont dits titulaires. Chaque entrant remplace le
    joueur encore présent qui n'agit plus jamais ensuite et s'est tu depuis le plus longtemps.
    La règle est validée sur StatsBomb, où les vraies minutes sont connues.
    """
    g = actions.groupby("joueur_id")["t"].agg(["min", "max"]).sort_values("min")
    debut = pd.Series(0.0, index=g.index)
    fin = pd.Series(float(duree), index=g.index)
    presents = list(g.index[:11])
    for entrant in g.index[11:]:
        t = g.at[entrant, "min"]
        debut[entrant] = t
        muets = [j for j in presents if g.at[j, "max"] <= t]
        if muets:
            sortant = min(muets, key=lambda j: g.at[j, "max"])
            fin[sortant] = t
            presents.remove(sortant)
        presents.append(entrant)
    return pd.DataFrame({"joueur_id": g.index, "minutes": (fin - debut).to_numpy(),
                         "titulaire": (debut == 0).to_numpy()})


# --- Mise à plat ------------------------------------------------------------------

def _texte(s: str) -> str:
    """Le miroir laisse des échappements « \\u00e9 » en clair dans certains noms."""
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)


def _un_match(match_id: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    with gzip.open(DOSSIER / f"{match_id}.json.gz", "rt", encoding="utf-8") as f:
        d = json.load(f)
    lignes, cumul, periode, dernier = [], 0.0, None, 0.0
    for e in d["events"]:
        if e["matchPeriod"] == "P":            # tirs au but
            continue
        if e["matchPeriod"] != periode:
            cumul, periode, dernier = cumul + dernier, e["matchPeriod"], 0.0
        dernier = max(dernier, e["eventSec"] / 60)
        pos = e["positions"]
        lignes.append((e["eventName"], e["subEventName"], frozenset(t["id"] for t in e["tags"]),
                       e["playerId"], e["teamId"], cumul + e["eventSec"] / 60,
                       pos[0]["x"], pos[0]["y"],
                       pos[1]["x"] if len(pos) > 1 else np.nan,
                       pos[1]["y"] if len(pos) > 1 else np.nan))
    duree = cumul + dernier
    e = pd.DataFrame(lignes, columns=["nom", "sous", "tags", "joueur_id", "equipe_id", "t",
                                      "x", "y", "x2", "y2"])
    for c in ("x", "x2"):
        e[c] *= config.LONGUEUR / 100
    for c in ("y", "y2"):
        e[c] *= config.LARGEUR / 100

    def tag(n):
        return e["tags"].map(lambda s: n in s).to_numpy()

    e["genre"] = np.select(
        [(e["nom"] == "Shot") | e["sous"].isin(["Free kick shot", "Penalty"]),
         (e["nom"] == "Pass") | ((e["nom"] == "Free Kick") & e["x2"].notna()),
         (e["sous"] == "Ground attacking duel") & (tag(503) | tag(504))],
        ["Shot", "Pass", "Dribble"], default="")
    e["but"] = tag(101)
    e["reussi"] = np.select([e["genre"] == "Shot", e["genre"] == "Dribble"],
                            [e["but"], tag(703)], default=tag(1801))
    e["penalty"] = e["sous"] == "Penalty"
    e["coup_arrete"] = e["nom"] == "Free Kick"
    e["profondeur"] = tag(901)
    e["tete"] = tag(403)
    e["contre"] = tag(1901)
    e["coup_franc"] = e["sous"] == "Free kick shot"
    e["passe_cle"] = (e["genre"] == "Pass") & (tag(301) | tag(302))
    e["rang"] = np.arange(len(e))

    # Conduites : Wyscout n'en publie pas, et l'arrivée d'une passe y est par construction le
    # départ de l'action suivante. On retient les deux déplacements balle au pied annotés :
    # accélérations et duels offensifs gagnés.
    c = (((e["sous"] == "Acceleration") & tag(1801))
         | ((e["sous"] == "Ground attacking duel") & tag(703))) & e["x2"].notna()
    conduites = e.loc[c, ["joueur_id", "equipe_id", "t", "x", "y", "x2", "y2"]].assign(
        genre="Carry", reussi=True)
    # Passe menant à un tir : premier tir de la même équipe dans les dix secondes.
    tirs = e[e["genre"] == "Shot"]
    lien = {}
    for _, c in e[e["passe_cle"]].iterrows():
        suite = tirs[(tirs["rang"] > c["rang"]) & (tirs["equipe_id"] == c["equipe_id"])
                     & (tirs["t"] - c["t"] <= 10 / 60)]
        if len(suite):
            lien[c["rang"]] = suite["rang"].iloc[0]
    e["tir_lie"] = e["rang"].map(lien)

    presences = []
    noms = {j["playerId"]: j["player"] for eq in d["players"].values() for j in eq if j and j["player"]}
    joue = e[e["joueur_id"] != 0]
    for equipe, g in joue.groupby("equipe_id"):
        t = minutes_estimees(g, duree)
        t["equipe_id"], t["equipe"] = equipe, d["teams"][str(equipe)]["team"]["name"] \
            if "team" in d["teams"][str(equipe)] else d["teams"][str(equipe)]["name"]
        presences.append(t)
    pr = pd.concat(presences, ignore_index=True)
    pr["joueur"] = pr["joueur_id"].map(
        lambda j: _texte(noms[j]["shortName"]) if j in noms else str(j))
    pr["famille"] = pr["joueur_id"].map(
        lambda j: ROLES.get(noms[j]["role"]["code2"], "inconnu") if j in noms else "inconnu")
    a = pd.concat([e[e["genre"] != ""].drop(columns=["tags", "nom", "sous", "but"]), conduites],
                  ignore_index=True)
    for c in ("penalty", "coup_arrete", "profondeur", "tete", "contre", "coup_franc", "passe_cle"):
        a[c] = a[c].fillna(False).astype(bool)
    a["reussi"] = a["reussi"].astype(bool)
    a["match_id"] = pr["match_id"] = match_id
    return a[a["joueur_id"] != 0], pr


def joueurs() -> pd.DataFrame:
    """Identité complète, pour relier les joueurs à ceux de StatsBomb."""
    vus = {}
    for i in calendrier()["match_id"]:
        with gzip.open(DOSSIER / f"{i}.json.gz", "rt", encoding="utf-8") as f:
            for equipe in json.load(f)["players"].values():
                for j in equipe:
                    if j and j["player"] and j["playerId"] not in vus:
                        p = j["player"]
                        vus[j["playerId"]] = _texte(" ".join(
                            [p["firstName"], p["middleName"], p["lastName"]]))
    return pd.DataFrame({"joueur_id": list(vus), "nom_complet": list(vus.values())})


def _mots(nom: str) -> frozenset:
    plat = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().lower()
    return frozenset(m for m in re.split(r"[^a-z]+", plat) if len(m) > 1)


def apparier(statsbomb: pd.DataFrame, wyscout: pd.DataFrame) -> pd.DataFrame:
    """Relie (`joueur_id`, `joueur`) à (`joueur_id`, `nom_complet`) par les mots du nom.

    Au moins deux mots communs ; puis un nom contenu dans l'autre, ou plus de 60 % des mots en commun ;
    et meilleur candidat unique dans les deux sens. Un joueur ambigu est laissé de côté plutôt que deviné.
    """
    a = [(i, _mots(n)) for i, n in statsbomb[["joueur_id", "joueur"]].itertuples(index=False)]
    b = [(i, _mots(n)) for i, n in wyscout[["joueur_id", "nom_complet"]].itertuples(index=False)]
    lignes = [(i, j, len(x & y) / len(x | y)) for i, x in a for j, y in b
              if len(x & y) >= 2 and (x <= y or y <= x or len(x & y) / len(x | y) > 0.6)]
    t = pd.DataFrame(lignes, columns=["statsbomb", "wyscout", "proximite"])
    for cote in ("statsbomb", "wyscout"):
        t = t[t["proximite"] == t.groupby(cote)["proximite"].transform("max")]
    for cote in ("statsbomb", "wyscout"):
        t = t[~t.duplicated(cote, keep=False)]
    return t.reset_index(drop=True)


# --- xG ---------------------------------------------------------------------------

def modele_xg(tirs: pd.DataFrame, plis: int = 10) -> np.ndarray:
    """Probabilité de but, prédite pour chaque match par un modèle appris sur les autres."""
    dx, dy = config.LONGUEUR - tirs["x"], tirs["y"] - config.LARGEUR / 2
    d = np.hypot(dx, dy).clip(lower=0.5)
    angle = np.arctan2(8 * dx, dx**2 + dy**2 - 16) % np.pi     # but de 8 yards
    x = pd.DataFrame({"d": d, "logd": np.log(d), "angle": angle, "tete": tirs["tete"] * 1.0,
                      "contre": tirs["contre"] * 1.0, "cf": tirs["coup_franc"] * 1.0})
    x["d_tete"] = x["d"] * x["tete"]
    y = tirs["reussi"].to_numpy()
    sortie = np.zeros(len(tirs))
    for app, val in GroupKFold(plis).split(x, y, tirs["match_id"]):
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
        sortie[val] = m.fit(x.iloc[app], y[app]).predict_proba(x.iloc[val])[:, 1]
    return sortie


def construire(processus: int = 2) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(joueur_match, matchs, tirs) avec les mêmes colonnes que la table StatsBomb."""
    matchs = calendrier()
    with ProcessPoolExecutor(processus) as pool:
        paires = list(pool.map(_un_match, matchs["match_id"], chunksize=20))
    a = pd.concat([p[0] for p in paires], ignore_index=True)
    pr = pd.concat([p[1] for p in paires], ignore_index=True)
    a["xg"] = 0.0
    tir = (a["genre"] == "Shot") & ~a["penalty"]
    a.loc[tir, "xg"] = modele_xg(a[tir])
    a.loc[(a["genre"] == "Shot") & a["penalty"], "xg"] = 0.76
    valeur = a[a["genre"] == "Shot"].set_index(["match_id", "rang"])["xg"]
    cle = pd.MultiIndex.from_frame(a[["match_id", "tir_lie"]])
    a["xa"] = valeur.reindex(cle).fillna(0.0).to_numpy()
    championnats = matchs.loc[~matchs["competition"].isin(["Mondial 2018", "Euro 2016"]), "match_id"]
    surface = xt.estimer(a[a["match_id"].isin(championnats)])
    table = features.par_match(features.enrichir(a, surface), pr)
    table = table.merge(matchs[["match_id", "competition"]], on="match_id")
    return table, matchs, a[a["genre"] == "Shot"]


def controler(table: pd.DataFrame, matchs: pd.DataFrame, tirs: pd.DataFrame) -> None:
    """Contrôles bloquants : des totaux connus d'avance, aucun chiffre par joueur."""
    compte = matchs["competition"].value_counts().to_dict()
    if compte != ATTENDUS:
        raise ValueError(f"calendriers incomplets : {compte}")
    officiels = matchs[["buts_domicile", "buts_exterieur"]].to_numpy().sum()
    # Les tirs n'incluent pas les buts contre son camp : 2 à 5 % du total.
    part = tirs["reussi"].sum() / officiels
    if not 0.94 < part < 0.99:
        raise ValueError(f"{part:.1%} des buts officiels retrouvés dans les tirs")
    jeu = tirs[~tirs["penalty"]]
    if abs(jeu["xg"].sum() / jeu["reussi"].sum() - 1) > 0.02:
        raise ValueError("xG mal calibrés")


def preparer() -> None:
    """Télécharge, met à plat, contrôle et écrit les tables versionnées."""
    collecter()
    table, matchs, tirs = construire()
    controler(table, matchs, tirs)
    identites = joueurs()
    table.to_parquet(config.PROCESSED / "wyscout_joueur_match.parquet", compression="zstd")
    matchs.to_parquet(config.PROCESSED / "wyscout_matchs.parquet", compression="zstd")
    sb = pd.read_parquet(config.PROCESSED / "joueur_match.parquet")
    m = pd.read_parquet(config.PROCESSED / "matchs.parquet").set_index("match_id")
    saison, compet = (sb["match_id"].map(m[c]) for c in ("season_id", "competition_id"))
    mondial = table.loc[table["competition"] == "Mondial 2018", "joueur_id"]
    for nom, garder, candidats in (
            ("appariement", saison == 27, identites),
            ("appariement_mondial", (compet == 43) & (saison == 3),
             identites[identites["joueur_id"].isin(mondial)])):
        a = sb[garder].drop_duplicates("joueur_id")[["joueur_id", "joueur"]]
        apparier(a, candidats).to_parquet(config.PROCESSED / f"{nom}.parquet")


if __name__ == "__main__":
    preparer()
