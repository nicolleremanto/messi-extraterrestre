"""Les épreuves : chacune est essayée sur un cas dont la réponse est connue."""

import numpy as np
import pandas as pd
import pytest

from extraterrestre import analyse, config, robustesse


def test_noter_place_le_meilleur_en_tete(championnat):
    n = analyse.noter(analyse.population(championnat))
    assert n["joueur_id"].iloc[0] == config.MESSI
    assert n["pire_rang"].iloc[0] == 1
    assert n["score"].mean() == pytest.approx(0, abs=1e-9)


def test_rarete_retrouve_une_queue_connue():
    """Loi exponentielle : P(X > 7) = e^-7 ≈ 0,0009."""
    x = np.random.default_rng(1).exponential(size=5000)
    r = analyse.rarete(x, 7.0, tirages=100)
    assert r["p"] == pytest.approx(np.exp(-7), rel=0.6)
    assert r["p_bas"] <= r["p"] <= r["p_haut"]


def test_rarete_ne_crie_pas_au_loup():
    x = np.random.default_rng(2).normal(size=750)
    assert analyse.rarete(x, x.max(), tirages=50)["attendus"] > 0.2


def test_ponderations_somment_a_un(championnat):
    p = analyse.ponderations(analyse.population(championnat), tirages=500)
    assert p["part_premier"].sum() == pytest.approx(1)
    assert p["joueur_id"].iloc[0] == config.MESSI


def test_ponderations_sans_dominant_sont_partagees(championnat):
    p = analyse.ponderations(analyse.population(championnat[championnat["joueur_id"] != config.MESSI]), tirages=500)
    assert p["part_premier"].max() < 0.8


def test_reechantillonnage_centre_sur_le_score(championnat):
    pop = analyse.population(championnat)
    boot = analyse.reechantillonner(championnat, pop, [config.MESSI], tirages=500)
    attendu = analyse.noter(pop)["score"].iloc[0]
    assert boot[config.MESSI].mean() == pytest.approx(attendu, rel=0.05)


def _tirs(proba, buts, n=1000):
    return pd.DataFrame({"camp": "Messi", "xg": proba, "saison": "S",
                         "reussi": np.arange(n) < buts, "joueur_id": 5503}, index=range(n))


def test_finition_tireur_moyen_non_significatif():
    r = analyse.finition(_tirs(0.1, 100), tirages=2000)[1]
    assert r["p"] > 0.3 and r["bas"] < 100 < r["haut"]


def test_finition_tireur_exceptionnel():
    assert analyse.finition(_tirs(0.1, 160), tirages=2000)[1]["p"] < 0.001


def test_facteur_de_correction_absorbe_l_exces():
    assert analyse.finition(_tirs(0.1, 160), facteur=1.6, tirages=2000)[1]["p"] > 0.3


def test_tirs_liga_ne_garde_que_les_matchs_de_messi():
    matchs = pd.DataFrame({"match_id": [1, 2], "competition_id": 11, "season_id": 27, "saison": "2015/2016"})
    tirs = pd.DataFrame({"match_id": [1, 1, 1, 2], "joueur_id": [5503, 8, 9, 8], "equipe_id": [217, 217, 3, 217],
                         "penalty": False, "xg": 0.1, "reussi": False})
    presences = pd.DataFrame({"match_id": [1], "joueur_id": [5503]})
    assert analyse.tirs_liga(tirs, matchs, presences)["camp"].tolist() == ["Messi", "coéquipiers", "adversaires"]


def test_part_equipe_somme_a_la_production(championnat):
    """Pour qui joue tout le match, le dénominateur est exactement le total de l'équipe."""
    t = robustesse.part_equipe(championnat)
    total = championnat.groupby(["match_id", "equipe_id"])["tirs"].transform("sum")
    pd.testing.assert_series_equal(t["eq_tirs"], total, check_names=False)


def test_variantes_sans_actions_brutes(championnat):
    v = robustesse.variantes(championnat)
    assert v["variante"].is_unique
    assert v.set_index("variante").loc["référence", "rang"] == 1


def test_determinisme(championnat):
    pop = analyse.population(championnat)
    a, b = (robustesse.empreinte(analyse.ponderations(pop, tirages=300)) for _ in range(2))
    assert a == b


def test_dependance_revele_une_mesure_dominante(championnat):
    """Un joueur fort sur une seule mesure perd son avance quand on la retire."""
    t = championnat.copy()
    messi = t["joueur_id"] == config.MESSI
    for m in analyse.MESURES:
        t.loc[messi, m] = 60.0 if m == "xt" else 1.0
    d = analyse.dependance(t, analyse.population(t), "xt")
    avance = d["score_messi"] - d["score_second"]
    assert avance.iloc[0] - avance.iloc[1] > 0.5


def test_series_plus_courtes_plus_dispersees(championnat):
    pop = analyse.population(championnat)
    court, long = (analyse.reechantillonner(championnat, pop, [1], 1000, matchs_par_tirage=n)[1].std() for n in (4, 20))
    assert court > 1.5 * long
