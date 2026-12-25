"""Un premier est-il hors norme ? Test calibré du maximum d'une population hétérogène.

Toute population a un premier, et ce premier devance toujours quelqu'un. La question est de
savoir si son avance dépasse celle qu'aurait le premier d'une population dont la queue est
régulière. On modélise les dépassements d'un seuil élevé par une loi de Pareto généralisée
(théorie des valeurs extrêmes), puis on simule la statistique *du maximum* sous cette loi.

Deux statistiques, sans dimension :
    hauteur = dépassement du premier / dépassement moyen des autres
    ecart   = (premier − deuxième)  / dépassement moyen des autres
"""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from scipy import stats

from . import config
from .features import AXES, MESURES, profils


def ajuster(exces: np.ndarray) -> np.ndarray:
    """Forme de la loi de Pareto généralisée par L-moments, sur la dernière dimension.

    Forme fermée, donc utilisable dans chaque tirage de la simulation. L'échelle n'est pas
    renvoyée : les statistiques n'en dépendent pas.
    """
    x = np.sort(exces, axis=-1)
    n = x.shape[-1]
    l1 = x.mean(axis=-1)
    b1 = (x * np.arange(n) / (n - 1)).mean(axis=-1)
    l2 = 2 * b1 - l1
    return np.clip(2 - l1 / l2, -1.0, 0.9)


def statistiques(exces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    x = np.sort(exces, axis=-1)
    autres = x[..., :-1].mean(axis=-1)
    return x[..., -1] / autres, (x[..., -1] - x[..., -2]) / autres


def tirer(forme, taille: tuple, rng) -> np.ndarray:
    """Échantillons de Pareto généralisée d'échelle 1 ; `forme` se diffuse par ligne."""
    e = rng.exponential(size=taille)
    f = np.asarray(forme, float)
    f = np.where(np.abs(f) < 1e-6, 1e-6, f)
    return np.expm1(f[..., None] * e) / f[..., None]


def tester(scores: np.ndarray, part: float = 0.10, tirages: int = 4000,
           graine: int = config.GRAINE, avec_premier: bool = True, rng=None) -> dict:
    """Probabilité qu'une population régulière produise un premier aussi détaché.

    `avec_premier=True` estime la forme de la queue premier compris, comme le veut
    l'hypothèse nulle : un premier réellement à part alourdit alors la queue, ce qui rend le
    test prudent. L'incertitude sur la forme est propagée : chaque tirage utilise une forme
    elle-même réestimée sur un échantillon simulé.
    """
    rng = rng or np.random.default_rng(graine)
    s = np.sort(np.asarray(scores, float))
    k = max(int(round(part * len(s))), 10)
    exces = s[-k:] - s[-k - 1]
    h, g = statistiques(exces)
    forme = float(ajuster(exces if avec_premier else exces[:-1]))
    formes = ajuster(tirer(np.full(tirages, forme), (tirages, k), rng))
    formes = np.clip(2 * forme - formes, -1.0, 0.9)      # bootstrap « de base », centré
    h0, g0 = statistiques(tirer(formes, (tirages, k), rng))
    return {"hauteur": float(h), "ecart": float(g), "forme": forme, "k": k, "n": len(s),
            "p_hauteur": float((1 + (h0 >= h).sum()) / (tirages + 1)),
            "p_ecart": float((1 + (g0 >= g).sum()) / (tirages + 1))}


def ecarts_groupe(exces: np.ndarray, taille_max: int = 5) -> np.ndarray:
    """(r-ième − suivant) / dépassement moyen du reste, pour r = 1 … taille_max."""
    x = np.sort(exces, axis=-1)[..., ::-1]
    return np.stack([(x[..., r - 1] - x[..., r]) / x[..., r:].mean(axis=-1)
                     for r in range(1, taille_max + 1)], axis=-1)


def tester_groupe(scores: np.ndarray, part: float = 0.10, taille_max: int = 5,
                  tirages: int = 40_000, graine: int = config.GRAINE) -> dict:
    """Un petit groupe de tête est-il détaché du reste ? La taille du groupe est inconnue.

    Deux joueurs hors norme se masquent l'un l'autre dans le test du premier. On cherche donc
    la plus nette des coupures après 1, 2, … joueurs, et on corrige de cette recherche en la
    refaisant dans chaque tirage (minimum des p). Analyse ajoutée APRÈS avoir vu la réplique.
    """
    rng = np.random.default_rng(graine)
    s = np.sort(np.asarray(scores, float))
    k = max(int(round(part * len(s))), 10)
    exces = s[-k:] - s[-k - 1]
    g = ecarts_groupe(exces, taille_max)
    forme = float(ajuster(exces))
    formes = np.clip(2 * forme - ajuster(tirer(np.full(tirages, forme), (tirages, k), rng)),
                     -1.0, 0.9)
    g0 = ecarts_groupe(tirer(formes, (tirages, k), rng), taille_max)
    p = (1 + (g0 >= g).sum(axis=0)) / (tirages + 1)
    rangs = (tirages + 1 - stats.rankdata(g0, axis=0, method="min")) / tirages
    return {"p_par_taille": p.tolist(), "taille": int(p.argmin()) + 1, "forme": forme, "k": k,
            "p_corrige": float((1 + (rangs.min(axis=1) <= p.min()).sum()) / (tirages + 1))}


def calibrer_groupe(formes=(-0.3, -0.15, 0.0, 0.15, 0.3), k: int = 75, essais: int = 1000,
                    tirages: int = 400, graine: int = config.GRAINE) -> dict:
    """Taille du test du groupe : part de rejets dans des populations sans aucune anomalie."""
    rng = np.random.default_rng(graine)
    return {f"{f:g}": float(np.mean([
        tester_groupe(np.r_[0.0, e], k / (k + 1), tirages=tirages, graine=i)["p_corrige"] < 0.05
        for i, e in enumerate(tirer(np.full(essais, f), (essais, k), rng))])) for f in formes}


def calibrer(formes=(-0.3, -0.15, 0.0, 0.15, 0.3), k: int = 75, multiple=(1.0, 1.5, 2.0, 3.0),
             essais: int = 400, tirages: int = 400, graine: int = config.GRAINE,
             avec_premier: bool = True) -> list[dict]:
    """Taille (multiple = 1) et puissance : on éloigne le premier d'un facteur connu."""
    rng = np.random.default_rng(graine)
    lignes = []
    for f in formes:
        base = np.sort(tirer(np.full(essais, f), (essais, k), rng), axis=1)
        for m in multiple:
            x = base.copy()
            x[:, -1] *= m
            r = [tester(np.r_[np.zeros(1), e], part=k / (k + 1),
                        tirages=tirages, avec_premier=avec_premier, rng=rng) for e in x]
            lignes.append({"forme": f, "multiple": m,
                           "rejet_hauteur": np.mean([a["p_hauteur"] < 0.05 for a in r]),
                           "rejet_ecart": np.mean([a["p_ecart"] < 0.05 for a in r])})
    return lignes


# --- Loi nulle tabulée, pour tester des milliers de variantes --------------------------

GRILLE_FORMES = np.round(np.arange(-1.0, 0.91, 0.05), 2)


def table_nulle(k: int, tirages: int = 3000, graine: int = config.GRAINE) -> np.ndarray:
    """Statistique « écart » triée, sous l'hypothèse nulle, pour chaque forme de la grille."""
    rng = np.random.default_rng(graine)
    lignes = []
    for f in GRILLE_FORMES:
        formes = ajuster(tirer(np.full(tirages, f), (tirages, k), rng))
        formes = np.clip(2 * f - formes, -1.0, 0.9)
        lignes.append(np.sort(statistiques(tirer(formes, (tirages, k), rng))[1]))
    return np.array(lignes)


def p_tabule(ecart: np.ndarray, forme: np.ndarray, table: np.ndarray) -> np.ndarray:
    n = table.shape[1]
    p = np.array([(1 + n - np.searchsorted(ligne, ecart)) / (n + 1) for ligne in table])
    i = np.clip(np.searchsorted(GRILLE_FORMES, forme) - 1, 0, len(GRILLE_FORMES) - 2)
    w = np.clip((forme - GRILLE_FORMES[i]) / 0.05, 0, 1)
    j = np.arange(len(ecart))
    return (1 - w) * p[i, j] + w * p[i + 1, j]


# --- Multivers croisé ----------------------------------------------------------------

def sous_ensembles() -> tuple[np.ndarray, list[str]]:
    """Les 343 façons de garder au moins une mesure par famille."""
    noms = list(MESURES)
    masques = [m for m in itertools.product([0, 1], repeat=len(noms))
               if all(any(m[noms.index(x)] for x in famille) for famille in AXES.values())]
    return np.array(masques, float), noms


def base(table: pd.DataFrame, unite: str, transformation: str, familles: tuple,
         minutes_min: float, cadre: str, ligue: str = "championnat") -> pd.DataFrame:
    """Matrice d'écarts-types joueur × mesure pour un jeu de choix donné."""
    p = profils(table, minutes_min=minutes_min)
    p = p[p["famille"].isin(familles)].reset_index(drop=True)
    x = p[list(MESURES)].to_numpy(float)
    if unite == "90 minutes":
        x = x / p[["minutes"]].to_numpy() * 90
    elif unite == "100 ballons":
        x = x / p[["touches"]].clip(lower=1).to_numpy() * 100
    else:                                   # part de la production de l'équipe, par minute
        eq = table.groupby("equipe")[[*MESURES, "minutes"]].sum()
        t = eq.loc[p["equipe"]].to_numpy()
        x = (x / p[["minutes"]].to_numpy()) / (t[:, :-1] / t[:, [-1]]).clip(min=1e-9)
    if transformation == "racine":
        x = np.sqrt(np.clip(x, 0, None))
    z = pd.DataFrame(x, columns=list(MESURES))
    if cadre == "championnat":
        l = p["joueur_id"].map(table.groupby("joueur_id")[ligue].agg(lambda s: s.mode().iat[0]))
        z = (z - z.groupby(l).transform("mean")) / z.groupby(l).transform("std")
    else:
        z = (z - z.mean()) / z.std()
    z.insert(0, "joueur_id", p["joueur_id"])
    return z


CHOIX = {
    "unite": ("90 minutes", "100 ballons", "part de l'équipe"),
    "transformation": ("aucune", "racine"),
    "population": (("attaquant", "milieu"), ("attaquant",), ("attaquant", "milieu", "défenseur")),
    "minutes": (600, 900, 1350),
    "cadre": ("ensemble", "championnat"),
    "queue": (0.05, 0.10, 0.20),
}


def multivers(table: pd.DataFrame, joueur: int) -> pd.DataFrame:
    """Toutes les combinaisons de choix × tous les sous-ensembles de mesures."""
    masques, noms = sous_ensembles()
    poids = masques / masques.sum(axis=1, keepdims=True)
    nulles: dict[int, np.ndarray] = {}
    sorties = []
    for u, t, f, m, c in itertools.product(*[CHOIX[x] for x in
                                             ("unite", "transformation", "population",
                                              "minutes", "cadre")]):
        z = base(table, u, t, f, m, c)
        if joueur not in set(z["joueur_id"]):
            continue
        scores = z[noms].to_numpy() @ poids.T                      # joueurs × sous-ensembles
        moi = scores[(z["joueur_id"] == joueur).to_numpy()][0]
        rang = 1 + (scores > moi).sum(axis=0)
        tri = np.sort(scores, axis=0)
        for q in CHOIX["queue"]:
            k = max(int(round(q * len(z))), 10)
            exces = (tri[-k:] - tri[-k - 1]).T
            forme = ajuster(exces)
            _, g = statistiques(exces)
            # Table réutilisée pour des tailles voisines : la loi varie peu avec k.
            cle = max(10, int(round(k / 5) * 5))
            if cle not in nulles:
                nulles[cle] = table_nulle(cle, 1500)
            sorties.append(pd.DataFrame({
                "unite": u, "transformation": t, "population": "+".join(f), "minutes": m,
                "cadre": c, "queue": q, "mesures": masques.sum(axis=1).astype(int),
                "profondeur": masques[:, noms.index("passes_profondeur")] == 1,
                "rang": rang, "ecart": g, "forme": forme,
                "p": np.where(rang == 1, p_tabule(g, forme, nulles[cle]), 1.0)}))
    return pd.concat(sorties, ignore_index=True)


# --- Du mesuré au réel : rétrécissement ------------------------------------------------

def retrecir(table: pd.DataFrame, pop: pd.DataFrame) -> dict:
    """Score réel estimé par Bayes empirique : mesuré = réel + bruit d'échantillonnage.

    Le bruit vient des écarts match à match ; l'a priori est normal, centré sur la moyenne de
    la population. Le même facteur s'applique à tous. Deux versions plus fines (un facteur par
    joueur ; une loi multivariée sur les neuf mesures) ont été essayées puis écartées, car elles
    prédisent moins bien une moitié de saison par l'autre. validation.retrecissement refait la
    comparaison pour la première ; le code de la seconde n'a pas été gardé.
    """
    noms = list(MESURES)
    r = pop[[f"{m}_90" for m in noms]]
    score = ((r - r.mean()) / r.std()).mean(axis=1).to_numpy()
    d = table[table["joueur_id"].isin(pop["joueur_id"])]
    i = pd.Index(pop["joueur_id"]).get_indexer(d["joueur_id"])
    expo = d["minutes"].to_numpy() / 90
    residu = ((d[noms].to_numpy(float) - r.to_numpy()[i] * expo[:, None])
              / r.std().to_numpy()).mean(axis=1)
    n = np.bincount(i, minlength=len(pop))
    v = n / (n - 1) * np.bincount(i, residu**2, len(pop)) / (pop["minutes"].to_numpy() / 90)**2
    tau2 = max(score.var(ddof=1) - v.mean(), 1e-9)
    b = tau2 / (tau2 + v.mean())
    return {"score": score, "bruit": np.sqrt(v), "score_latent": b * score,
            "erreur": np.sqrt(b * v), "fiabilite_score": float(b)}


def probabilite_premier(modele: dict, tirages: int = 20_000,
                        graine: int = config.GRAINE) -> np.ndarray:
    """Probabilité a posteriori, pour chaque joueur, d'avoir le meilleur score réel."""
    rng = np.random.default_rng(graine)
    t = rng.normal(modele["score_latent"], modele["erreur"], (tirages, len(modele["erreur"])))
    return np.bincount(t.argmax(axis=1), minlength=t.shape[1]) / tirages


# --- Prédire hors échantillon ----------------------------------------------------------

def prediction(x: np.ndarray, y: np.ndarray, x0: float, y0: float, poids=None) -> dict:
    """Droite ajustée sur les AUTRES joueurs, puis place du joueur étudié.

    p unilatéral : probabilité, sous cette droite, d'un écart au moins aussi marqué.
    """
    x, y = np.asarray(x, float), np.asarray(y, float)
    w = np.ones(len(x)) if poids is None else np.asarray(poids, float) / np.mean(poids)
    X = np.column_stack([np.ones(len(x)), x])
    A = np.linalg.inv(X.T @ (w[:, None] * X))
    b = A @ X.T @ (w * y)
    ddl = len(x) - 2
    s2 = float((w * (y - X @ b)**2).sum() / ddl)
    v = np.array([1.0, x0])
    et = np.sqrt(s2 * (1 + v @ A @ v))
    q = stats.t.ppf(0.975, ddl)
    t = (y0 - v @ b) / et
    return {"n": len(x), "pente": float(b[1]), "r": float(np.corrcoef(x, y)[0, 1]),
            "attendu": float(v @ b), "bas": float(v @ b - q * et), "haut": float(v @ b + q * et),
            "observe": float(y0), "t": float(t), "p_haut": float(stats.t.sf(t, ddl)),
            "p_bas": float(stats.t.cdf(t, ddl))}


def intervalle_forme(scores, part: float = 0.10, tirages: int = 20_000,
                     graine: int = config.GRAINE) -> list[float]:
    """Intervalle à 95 % de la forme de la queue (bootstrap paramétrique de base)."""
    s = np.sort(np.asarray(scores, dtype=float))
    k = int(round(part * len(s)))
    f = float(ajuster(s[-k:] - s[-k - 1]))
    t = ajuster(tirer(np.full(tirages, f), (tirages, k), np.random.default_rng(graine)))
    return np.quantile(2 * f - t, [0.025, 0.975]).tolist()


def tester_exponentiel(scores, part: float = 0.10, tirages: int = 20_000,
                       graine: int = config.GRAINE) -> dict:
    """Rapport « r plus grands dépassements / somme des autres », sous une queue exponentielle.

    C'est la forme la plus simple des tests de la famille étudiée par Sornette et Wei (2026).
    La queue y est supposée exponentielle au lieu d'être estimée : plus puissant si c'est vrai.
    """
    s = np.sort(np.asarray(scores, dtype=float))
    k = int(round(part * len(s)))
    x = np.vstack([s[-k:] - s[-k - 1],
                   np.random.default_rng(graine).exponential(size=(tirages, k))])
    x = np.sort(x, axis=1)[:, ::-1]
    p = {}
    for r in (1, 2):
        t = x[:, :r].sum(axis=1) / x[:, r:].sum(axis=1)
        p[str(r)] = float((1 + (t[1:] >= t[0]).sum()) / (1 + tirages))
    _, g = statistiques(x)
    return {"k": k, "p_premier": p["1"], "p_paire": p["2"],
            "p_ecart": float((1 + (g[1:] >= g[0]).sum()) / (1 + tirages))}


def calibrer_exponentiel(formes=(-0.3, -0.15, 0.0, 0.15, 0.3), k: int = 75, essais: int = 20_000,
                         graine: int = config.GRAINE) -> dict:
    """Taux de rejet du test exponentiel (premier seul) quand la vraie forme n'est pas nulle."""
    rng = np.random.default_rng(graine)

    def rapport(x):
        m = x.max(axis=1)
        return m / (x.sum(axis=1) - m)
    critique = np.quantile(rapport(rng.exponential(size=(essais, k))), 0.95)
    return {f"{f:g}": float((rapport(tirer(np.full(essais, f), (essais, k), rng)) > critique).mean())
            for f in formes}
