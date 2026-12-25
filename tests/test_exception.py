import numpy as np
import pandas as pd

from extraterrestre import exception, replique, wyscout
from extraterrestre.features import SOMMES


def queue(forme, k=80, graine=0):
    return exception.tirer(np.full(1, forme), (1, k), np.random.default_rng(graine))[0]


def test_forme_retrouvee():
    x = exception.tirer(np.full(1, 0.2), (1, 200_000), np.random.default_rng(1))[0]
    assert abs(exception.ajuster(x) - 0.2) < 0.03


def test_taille_respectee():
    r = exception.calibrer(formes=(-0.15, 0.0), k=60, multiple=(1.0,), essais=200, tirages=300)
    assert all(x["rejet_ecart"] <= 0.10 for x in r)


def test_premier_detache_reconnu():
    x = np.r_[0.0, np.sort(queue(-0.3))]
    x[-1] *= 6
    assert exception.tester(x, part=80 / 81)["p_ecart"] < 0.05


def test_invariant_par_echelle():
    x = np.r_[0.0, queue(0.1)]
    a, b = exception.tester(x, 80 / 81), exception.tester(5 * x + 3, 80 / 81)
    assert np.isclose(a["p_ecart"], b["p_ecart"], atol=1e-6)


def test_un_duo_masque_le_premier_mais_pas_le_groupe():
    x = np.sort(queue(-0.2, graine=3))
    x[-2:] = [x[-3] * 5, x[-3] * 5.1]
    x = np.r_[0.0, x]
    assert exception.tester(x, 80 / 81)["p_ecart"] > 0.3
    g = exception.tester_groupe(x, 80 / 81)
    assert g["taille"] == 2 and g["p_corrige"] < 0.05


def test_p_tabule_proche_du_direct():
    x = queue(0.1, k=50, graine=5)
    _, g = exception.statistiques(x)
    p = exception.p_tabule(np.array([g]), np.array([exception.ajuster(x)]),
                           exception.table_nulle(50, 4000))[0]
    assert abs(p - exception.tester(np.r_[0.0, x], 50 / 51)["p_ecart"]) < 0.05


def test_sous_ensembles_gardent_les_trois_familles():
    m, _ = exception.sous_ensembles()
    assert m.shape == (343, 9)
    assert (m.reshape(343, 3, 3).sum(axis=2) >= 1).all()


def test_prediction_sans_le_joueur():
    rng = np.random.default_rng(0)
    x = rng.normal(size=300)
    y = 0.5 * x + rng.normal(scale=0.2, size=300)
    assert exception.prediction(x, y, 3.0, 1.5)["p_haut"] > 0.2
    r = exception.prediction(x, y, 3.0, 3.0)
    assert r["p_haut"] < 1e-6 and abs(r["pente"] - 0.5) < 0.05


def test_retrecissement(championnat):
    from extraterrestre import analyse
    m = exception.retrecir(championnat, analyse.population(championnat))
    assert 0 < m["fiabilite_score"] < 1
    assert exception.probabilite_premier(m, 2000).argmax() == m["score"].argmax()


def test_minutes_estimees():
    # Onze titulaires qui jouent tout, sauf le 11, remplacé par le 12 à la 60e minute.
    lignes = [(j, t) for j in range(1, 11) for t in (j / 10, 45, 89)]
    lignes += [(11, 2), (11, 58), (12, 60), (12, 88)]
    r = wyscout.minutes_estimees(pd.DataFrame(lignes, columns=["joueur_id", "t"]), 90)
    m = r.set_index("joueur_id")["minutes"]
    assert m[1] == 90 and m[11] == 60 and m[12] == 30 and m.sum() == 990


def test_appariement_prudent():
    a = pd.DataFrame({"joueur_id": [1, 2, 3], "joueur": ["Jack Frank Cork", "Ana Lima", "Paul Diaz Ruiz"]})
    b = pd.DataFrame({"joueur_id": [7, 8, 9],
                      "nom_complet": ["Jack Cork", "Ana Lima", "Paul Mora Ruiz"]})
    assert wyscout.apparier(a, b)[["statsbomb", "wyscout"]].values.tolist() == [[1, 7], [2, 8]]


def test_xg_hors_echantillon():
    rng = np.random.default_rng(0)
    n = 4000
    t = pd.DataFrame({"x": rng.uniform(85, 118, n), "y": rng.uniform(20, 60, n), "tete": False,
                      "contre": False, "coup_franc": False, "match_id": rng.integers(0, 80, n)})
    p = 1 / (1 + np.exp(0.2 * np.hypot(120 - t["x"], 40 - t["y"]) - 1.5))
    t["reussi"] = rng.random(n) < p
    xg = wyscout.modele_xg(t)
    assert np.corrcoef(xg, p)[0, 1] > 0.95 and abs(xg.mean() - t["reussi"].mean()) < 0.01


def test_etudier_retrouve_le_joueur_fabrique(championnat):
    r = replique.etudier(championnat, 5503)
    assert r["rang"] == 1 and r["joueur"]["proba"] > 0.99
    assert set(SOMMES) and len(r["scores"]) == r["n"]


def test_intervalle_de_forme():
    bas, haut = exception.intervalle_forme(np.r_[0.0, queue(0.1, k=200)], part=200 / 201)
    assert bas < 0.1 < haut


def test_exponentiel_reconnait_un_premier_aberrant():
    x = np.r_[0.0, queue(0.0, graine=2)]
    assert exception.tester_exponentiel(x, 80 / 81)["p_ecart"] > 0.05
    x[x.argmax()] *= 5
    r = exception.tester_exponentiel(x, 80 / 81)
    assert r["p_premier"] < 0.01 and r["p_ecart"] < 0.01


def test_retrecissement_valide_sur_faux_championnat(championnat):
    from extraterrestre import validation
    matchs = pd.DataFrame({"match_id": range(20), "date": range(20)})
    r = validation.retrecissement(championnat, matchs)
    assert r["n"] == 60 and set(r) == {"n", "brut", "commun", "par_joueur"}
