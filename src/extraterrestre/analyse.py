"""Les six épreuves : rareté, hasard, pondérations, équipe, durée, finition."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from . import config
from .features import AXES, MESURES, profils

COLONNES = [f"{m}_90" for m in MESURES]


def population(table_reference: pd.DataFrame, minutes_min: float = config.MINUTES_MIN,
               familles=("attaquant", "milieu")) -> pd.DataFrame:
    """Milieux et attaquants assez utilisés pour qu'un taux par 90 minutes ait un sens."""
    p = profils(table_reference, minutes_min=minutes_min)
    p = p[p["famille"].isin(familles)].reset_index(drop=True)
    champ = table_reference.groupby("joueur_id")["championnat"].agg(lambda s: s.mode().iat[0])
    p["championnat"] = p["joueur_id"].map(champ)
    return p


def etalon(pop: pd.DataFrame, colonnes=COLONNES) -> tuple[pd.Series, pd.Series]:
    """Moyenne et écart-type de référence, qui servent à placer n'importe quel profil."""
    return pop[colonnes].mean(), pop[colonnes].std()


def ecarts(table: pd.DataFrame, moyenne: pd.Series, ecart_type: pd.Series) -> pd.DataFrame:
    """Écarts-types au-dessus de la moyenne de référence, mesure par mesure."""
    return (table[moyenne.index] - moyenne) / ecart_type


def noter(pop: pd.DataFrame, colonnes=COLONNES) -> pd.DataFrame:
    """Score = moyenne simple des écarts ; rangs par mesure ; pire rang.

    Une moyenne d'écarts-types n'est pas elle-même en écarts-types : le score a une
    dispersion d'environ 0,7. Il s'exprime donc en points, pas en « sigmas ».
    """
    z = ecarts(pop, *etalon(pop, colonnes))
    sortie = pop.copy()
    sortie["score"] = z.mean(axis=1)
    rangs = pop[COLONNES].rank(ascending=False, method="min")
    sortie[[f"rang_{m}" for m in MESURES]] = rangs.to_numpy()
    sortie["pire_rang"] = rangs.max(axis=1)
    return sortie.sort_values("score", ascending=False).reset_index(drop=True)


# --- Épreuve 1 : la rareté -------------------------------------------------------

def rarete(scores: np.ndarray, valeur: float, quantile: float = 0.90,
           tirages: int = 1000, graine: int = config.GRAINE) -> dict:
    """Probabilité de queue de `valeur`, estimée SANS l'individu étudié.

    Loi de Pareto généralisée ajustée aux dépassements du quantile (théorie des valeurs
    extrêmes). L'intervalle vient d'un bootstrap : il est large, et c'est l'information.
    """
    scores = np.asarray(scores, float)

    def queue(x):
        seuil = np.quantile(x, quantile)
        exces = x[x > seuil] - seuil
        forme, _, echelle = stats.genpareto.fit(exces, floc=0)
        return (1 - quantile) * stats.genpareto.sf(valeur - seuil, forme, 0, echelle), forme

    p, forme = queue(scores)
    rng = np.random.default_rng(graine)
    boot = np.array([queue(rng.choice(scores, len(scores)))[0] for _ in range(tirages)])
    return {"p": float(p), "forme": float(forme), "effectif": len(scores),
            "p_bas": float(np.quantile(boot, 0.025)), "p_haut": float(np.quantile(boot, 0.975)),
            # Combien de joueurs aussi hauts attend-on dans une population de cette taille ?
            "attendus": float(p * len(scores))}


# --- Épreuve 2 : le hasard d'une saison -------------------------------------------

def reechantillonner(table_reference: pd.DataFrame, pop: pd.DataFrame, joueurs: list[int],
                     tirages: int = 4000, graine: int = config.GRAINE,
                     mesures=tuple(MESURES), matchs_par_tirage: int | None = None) -> pd.DataFrame:
    """Rejoue la saison en tirant les matchs de chaque joueur avec remise."""
    moyenne, ecart = etalon(pop, [f"{m}_90" for m in mesures])
    rng = np.random.default_rng(graine)
    sortie = {}
    for j in joueurs:
        lignes = table_reference.loc[table_reference["joueur_id"] == j,
                                     ["minutes", *mesures]].to_numpy()
        n = len(lignes)
        sommes = lignes[rng.integers(0, n, (tirages, matchs_par_tirage or n))].sum(axis=1)
        taux = sommes[:, 1:] / sommes[:, [0]] * 90
        sortie[j] = ((taux - moyenne.to_numpy()) / ecart.to_numpy()).mean(axis=1)
    return pd.DataFrame(sortie)


# --- Épreuve 3 : l'arbitraire des pondérations --------------------------------------

def ponderations(pop: pd.DataFrame, tirages: int = config.TIRAGES,
                 graine: int = config.GRAINE, colonnes=COLONNES) -> pd.DataFrame:
    """Qui finit premier quand les poids des neuf mesures sont tirés au hasard ?

    Loi de Dirichlet(1) : toutes les répartitions de poids sont également probables, y
    compris celles qui donnent presque tout à une seule mesure.
    """
    z = ecarts(pop, *etalon(pop, colonnes)).to_numpy()
    poids = np.random.default_rng(graine).dirichlet(np.ones(z.shape[1]), tirages)
    premiers = np.argmax(z @ poids.T, axis=0)
    part = pd.Series(premiers).value_counts(normalize=True)
    return pd.DataFrame({"joueur_id": pop["joueur_id"].to_numpy()[part.index],
                         "joueur": pop["joueur"].to_numpy()[part.index],
                         "part_premier": part.to_numpy()})


def dependance(table_reference: pd.DataFrame, pop: pd.DataFrame, mesure: str) -> pd.DataFrame:
    """Les épreuves 1 à 3, avec les neuf mesures puis sans l'une d'elles."""
    lignes = {}
    for nom, gardees in (("neuf mesures", tuple(MESURES)),
                         (f"sans « {MESURES[mesure].lower()} »", tuple(m for m in MESURES if m != mesure))):
        cols = [f"{m}_90" for m in gardees]
        note = noter(pop, cols)
        messi = note.loc[note["joueur_id"] == config.MESSI, "score"].iat[0]
        autres = note[note["joueur_id"] != config.MESSI]
        second = int(autres["joueur_id"].iloc[0])
        boot = reechantillonner(table_reference, pop, [config.MESSI, second], mesures=gardees)
        poids = ponderations(pop, colonnes=cols)
        lignes[nom] = {
            "score_messi": messi, "second": config.NOMS.get(second, autres["joueur"].iloc[0]),
            "score_second": autres["score"].iloc[0],
            "devant_second": (boot[config.MESSI] > boot[second]).mean(),
            "ponderations_gagnees": poids.loc[poids["joueur_id"] == config.MESSI, "part_premier"].sum(),
            "joueurs_attendus": rarete(autres["score"].to_numpy(), messi, tirages=2)["attendus"]}
    return pd.DataFrame(lignes).T


def seuils_rarete(note: pd.DataFrame, quantiles=(0.80, 0.85, 0.90, 0.95)) -> pd.DataFrame:
    """Le début de la « queue » est un choix : combien de joueurs attendus selon ce choix ?"""
    autres = note.loc[note["joueur_id"] != config.MESSI, "score"].to_numpy()
    messi = note.loc[note["joueur_id"] == config.MESSI, "score"].iat[0]
    return pd.DataFrame([{"seuil": q, "joueurs_attendus": rarete(autres, messi, q, tirages=2)["attendus"]}
                         for q in quantiles])


# --- Épreuve 4 : l'équipe -----------------------------------------------------------

def coequipiers(table_match: pd.DataFrame, matchs: pd.DataFrame, pop: pd.DataFrame,
                minutes_min: float = config.MINUTES_MIN) -> pd.DataFrame:
    """Messi et ses coéquipiers offensifs, saison par saison, dans les MÊMES matchs."""
    liga = matchs[[(c, s) in config.CARRIERE_LIGA
                   for c, s in zip(matchs["competition_id"], matchs["season_id"])]]
    t = table_match[table_match["equipe_id"] == config.BARCELONE].merge(
        liga[["match_id", "saison"]], on="match_id")
    avec = t.loc[t["joueur_id"] == config.MESSI, "match_id"]
    p = profils(t[t["match_id"].isin(avec)], cles=("saison", "joueur_id"), minutes_min=minutes_min)
    p = p[p["famille"].isin(["attaquant", "milieu"])].copy()
    p["score"] = ecarts(p, *etalon(pop)).mean(axis=1)
    return p.reset_index(drop=True)


def mondiaux(table_match: pd.DataFrame, matchs: pd.DataFrame, pop: pd.DataFrame,
             minutes_min: float = 270) -> pd.DataFrame:
    """Le même score, en sélection : autres coéquipiers, autres entraîneurs."""
    m = matchs[[(c, s) in config.MONDIAUX
                for c, s in zip(matchs["competition_id"], matchs["season_id"])]]
    t = table_match.merge(m[["match_id", "saison"]], on="match_id")
    p = profils(t, cles=("saison", "joueur_id"), minutes_min=minutes_min)
    p = p[p["famille"].isin(["attaquant", "milieu"])].copy()
    p["score"] = ecarts(p, *etalon(pop)).mean(axis=1)
    p["rang"] = p.groupby("saison")["score"].rank(ascending=False).astype(int)
    p["effectif"] = p.groupby("saison")["score"].transform("size")
    return p.sort_values(["saison", "rang"]).reset_index(drop=True)


def series_courtes(table_match: pd.DataFrame, matchs: pd.DataFrame, pop: pd.DataFrame,
                   depuis: str = "2008/2009", tirages: int = 10_000) -> pd.DataFrame:
    """La baisse en Coupe du monde tient-elle au petit nombre de matchs ?

    On tire au hasard autant de matchs de Liga que Messi en a joué au Mondial et on compte
    les séries aussi faibles. Une part minuscule écarte l'explication par le hasard seul.
    """
    liga = matchs[(matchs["competition_id"] == 11) & (matchs["saison"] >= depuis)]
    club = table_match[(table_match["joueur_id"] == config.MESSI)
                       & table_match["match_id"].isin(liga["match_id"])]
    lignes = []
    for r in mondiaux(table_match, matchs, pop).query("joueur_id == @config.MESSI").itertuples():
        b = reechantillonner(club, pop, [config.MESSI], tirages, matchs_par_tirage=r.matchs)[config.MESSI]
        lignes.append({"mondial": r.saison, "matchs": r.matchs, "score": r.score,
                       "score_median_en_club": b.median(), "part_series_aussi_faibles": (b <= r.score).mean()})
    return pd.DataFrame(lignes)


def avec_sans(tirs_tous: pd.DataFrame, matchs: pd.DataFrame, presences: pd.DataFrame) -> pd.DataFrame:
    """Barça 2015/16, seule saison où les matchs sans Messi sont publiés."""
    m = matchs[(matchs["competition_id"] == 11) & (matchs["season_id"] == 27)
               & ((matchs["domicile_id"] == config.BARCELONE)
                  | (matchs["exterieur_id"] == config.BARCELONE))]
    messi = presences[presences["joueur_id"] == config.MESSI].set_index("match_id")["minutes"]
    lignes = []
    for r in m.itertuples():
        tirs = tirs_tous[(tirs_tous["match_id"] == r.match_id) & ~tirs_tous["penalty"]]
        pour = tirs.loc[tirs["equipe_id"] == config.BARCELONE, "xg"].sum()
        contre = tirs.loc[tirs["equipe_id"] != config.BARCELONE, "xg"].sum()
        dom = r.domicile_id == config.BARCELONE
        diff = (r.buts_domicile - r.buts_exterieur) * (1 if dom else -1)
        lignes.append({"match_id": r.match_id, "date": r.date, "minutes_messi": messi.get(r.match_id, 0.0),
                       "xg_pour": pour, "xg_contre": contre, "diff_buts": diff,
                       "points": 3 if diff > 0 else int(diff == 0)})
    return pd.DataFrame(lignes).sort_values("date").reset_index(drop=True)


# --- Épreuve 5 : la durée -------------------------------------------------------------

def carriere(table_match: pd.DataFrame, matchs: pd.DataFrame, pop: pd.DataFrame) -> pd.DataFrame:
    """Les 17 saisons de Liga de Messi, placées sur l'échelle 2015/16."""
    liga = matchs[[(c, s) in config.CARRIERE_LIGA
                   for c, s in zip(matchs["competition_id"], matchs["season_id"])]]
    t = table_match[table_match["joueur_id"] == config.MESSI].merge(
        liga[["match_id", "saison"]], on="match_id")
    p = profils(t, cles=("saison",))
    z = ecarts(p, *etalon(pop))
    p["score"] = z.mean(axis=1)
    for axe, mesures in AXES.items():
        p[f"axe_{axe}"] = z[[f"{m}_90" for m in mesures]].mean(axis=1)
    autres = noter(pop)
    autres = autres.loc[autres["joueur_id"] != config.MESSI, "score"].to_numpy()
    # Incertitude de chaque saison, et probabilité de dépasser le meilleur autre joueur.
    for i, s in enumerate(p["saison"]):
        b = reechantillonner(t[t["saison"] == s], pop, [config.MESSI], 2000)[config.MESSI]
        p.loc[i, ["bas", "haut"]] = b.quantile([0.025, 0.975]).to_numpy()
        p.loc[i, "p_au_dessus"] = (b > autres.max()).mean()
    p["rang_equivalent"] = [int((autres > s).sum()) + 1 for s in p["score"]]
    return p


# --- Épreuve 6 : la finition -------------------------------------------------------------

def tirs_liga(tirs: pd.DataFrame, matchs: pd.DataFrame, table_match: pd.DataFrame) -> pd.DataFrame:
    """Tirs hors penalty des matchs de Liga joués par Messi, étiquetés par camp."""
    liga = matchs[[(c, s) in config.CARRIERE_LIGA
                   for c, s in zip(matchs["competition_id"], matchs["season_id"])]]
    t = tirs[~tirs["penalty"]].merge(liga[["match_id", "saison"]], on="match_id")
    joues = table_match.loc[table_match["joueur_id"] == config.MESSI, "match_id"]
    t = t[t["match_id"].isin(joues)].copy()
    t["camp"] = np.select([t["joueur_id"] == config.MESSI, t["equipe_id"] == config.BARCELONE],
                          ["Messi", "coéquipiers"], "adversaires")
    return t


def conversion(tirs_etiquetes: pd.DataFrame) -> pd.DataFrame:
    """Buts / xG par camp. Les coéquipiers calibrent ce que le modèle xG ne voit pas."""
    g = tirs_etiquetes.groupby("camp").agg(tirs=("xg", "size"), xg=("xg", "sum"),
                                           buts=("reussi", "sum"))
    g["ratio"] = g["buts"] / g["xg"]
    # Intervalle à 95 % en supposant des buts de Poisson.
    demi = 1.96 * np.sqrt(g["buts"]) / g["xg"]
    g["bas"], g["haut"] = g["ratio"] - demi, g["ratio"] + demi
    return g.loc[["Messi", "coéquipiers", "adversaires"]]


def finition(tirs_etiquetes: pd.DataFrame, facteur: float = 1.0, tirages: int = config.TIRAGES,
             graine: int = config.GRAINE) -> tuple[pd.DataFrame, dict]:
    """Buts marqués contre buts attendus : un tireur moyen aurait-il fait pareil ?

    Chaque tir hors penalty est rejoué avec sa probabilité xG. La part des tirages qui
    atteignent le total réel est une p-value directe, sans hypothèse de normalité.
    `facteur` relève toutes les probabilités : au taux des coéquipiers (environ 1,2), la
    question devient « fait-il mieux que les autres finisseurs du même Barça ? ».
    """
    t = tirs_etiquetes[tirs_etiquetes["camp"] == "Messi"]
    proba = np.minimum(t["xg"].to_numpy() * facteur, 0.99)
    rng = np.random.default_rng(graine)
    simules = rng.random((tirages, len(t))) < proba
    saisons = t.assign(attendu=proba).groupby("saison").agg(
        tirs=("xg", "size"), attendu=("attendu", "sum"), buts=("reussi", "sum")).reset_index()
    for i, s in enumerate(saisons["saison"]):
        tot = simules[:, (t["saison"] == s).to_numpy()].sum(axis=1)
        saisons.loc[i, ["bas", "haut"]] = np.quantile(tot, [0.025, 0.975])
        saisons.loc[i, "p"] = ((tot >= saisons.loc[i, "buts"]).sum() + 1) / (tirages + 1)
    total = simules.sum(axis=1)
    buts = int(t["reussi"].sum())
    return saisons, {"tirs": len(t), "attendu": float(proba.sum()), "buts": buts,
                     "exces": float(buts - proba.sum()),
                     "bas": float(np.quantile(total, 0.025)),
                     "haut": float(np.quantile(total, 0.975)),
                     "p": float(((total >= buts).sum() + 1) / (tirages + 1))}
