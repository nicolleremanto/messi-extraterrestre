"""xT, mesures par action et profils."""

import numpy as np
import pandas as pd
import pytest

from extraterrestre import features, xt


def test_zone_couvre_les_bords():
    assert xt.zone([0], [0], (16, 12))[0] == 0
    assert xt.zone([120], [80], (16, 12))[0] == 16 * 12 - 1


def test_xt_se_propage_en_arriere(actions):
    """Case A → case B toujours, B tire toujours à 0,5 xG : A vaut aussi 0,5."""
    surface = xt.estimer(actions(
        dict(genre="Pass", x=10, y=40, x2=110, y2=40), dict(genre="Shot", x=110, y=40, xg=0.5)), (2, 1))
    assert surface == pytest.approx([0.5, 0.5])


def test_xt_une_passe_ratee_vaut_zero(actions):
    surface = xt.estimer(actions(
        dict(x=10, y=40, x2=110, y2=40), dict(x=10, y=40, x2=110, y2=40, reussi=False),
        dict(genre="Shot", x=110, y=40, xg=0.5)), (2, 1))
    assert surface == pytest.approx([0.25, 0.5])


def test_xt_ignore_les_penalties(actions):
    surface = xt.estimer(actions(dict(genre="Shot", x=110, y=40, xg=0.1),
                                 dict(genre="Shot", x=108, y=40, xg=0.78, penalty=True)), (2, 1))
    assert surface[1] == pytest.approx(0.1)


def test_valoriser_et_cout_des_pertes(actions):
    s = np.array([0.1, 0.5])
    a = actions(dict(x=10, x2=110, y2=40), dict(x=110, x2=10, y2=40, reussi=False), dict(genre="Shot", x=110))
    assert xt.valoriser(a, s, (2, 1)) == pytest.approx([0.4, 0, 0])
    assert xt.valoriser(a, s, (2, 1), cout_perte=True) == pytest.approx([0.4, -0.5, 0])


def _enrichir(a):
    return features.enrichir(a, np.zeros(16 * 12))


def test_progression_exige_un_quart_de_la_distance(actions):
    a = _enrichir(actions(dict(x=60, x2=80, y2=40), dict(x=60, x2=70, y2=40),
                          dict(x=20, x2=80, y2=40), dict(x=60, x2=80, y2=40, reussi=False)))
    # réussie et assez longue ; trop courte ; partie de trop loin ; ratée
    assert a["progressions"].tolist() == [True, False, False, False]


def test_penalties_et_coups_arretes_ne_comptent_pas(actions):
    a = _enrichir(actions(dict(genre="Shot", penalty=True, coup_arrete=True, xg=0.78),
                          dict(coup_arrete=True, passe_cle=True, xa=0.3, x2=110, y2=40)))
    assert a[["buts", "xg_hp", "tirs", "xa_jeu", "passes_cles", "xt"]].to_numpy().sum() == 0


def test_joueur_sans_action_garde_ses_minutes(actions):
    presences = pd.DataFrame({"match_id": [1, 1], "joueur_id": [1, 2], "minutes": [90.0, 90.0]})
    t = features.par_match(_enrichir(actions(dict(genre="Shot", xg=0.2))), presences)
    assert t.set_index("joueur_id").loc[2, "tirs"] == 0
    assert t["minutes"].sum() == 180


def test_profils_ramenes_a_90_minutes(championnat):
    t = championnat.assign(minutes=45.0, tirs=1.0)
    p = features.profils(t)
    assert p["tirs_90"].eq(2.0).all()
    assert len(features.profils(t, minutes_min=901)) == 0
