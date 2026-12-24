"""Chaque contrôle doit échouer quand on lui donne l'anomalie qu'il cherche."""

import pandas as pd
import pytest

from extraterrestre import config, quality


def _calendrier(n, manquants=0):
    m = [(a, b) for a in range(n) for b in range(n) if a != b]
    m = pd.DataFrame(m[manquants:], columns=["domicile_id", "exterieur_id"])
    c, s = next(iter(config.REFERENCE))
    return m.assign(competition_id=c, season_id=s)


@pytest.mark.parametrize("manquants, statut", [(0, "ok"), (3, "alerte"), (40, "echec")])
def test_calendrier_incomplet_detecte(manquants, statut):
    assert quality.completude_championnats(_calendrier(20, manquants))[0]["statut"] == statut


def test_cas_reel_de_la_bundesliga():
    """34 matchs publiés sur 306, tous du même club : 18 clubs apparaissent quand même."""
    m = _calendrier(18)
    m = m[(m["domicile_id"] == 0) | (m["exterieur_id"] == 0)]
    assert len(m) == 34
    assert quality.completude_championnats(m)[0]["statut"] == "echec"


def test_doublon_detecte():
    assert quality.unicite(pd.DataFrame({"a": [1, 1]}), ["a"], "")["statut"] == "echec"


def test_titulaires():
    p = pd.DataFrame({"match_id": 1, "equipe_id": 1, "titulaire": [True] * 10})
    assert quality.titulaires(p)["statut"] == "echec"


def test_plus_de_buts_que_le_score():
    tirs = pd.DataFrame({"match_id": [1, 1], "reussi": True})
    m = pd.DataFrame({"match_id": [1], "buts_domicile": [1], "buts_exterieur": [0]})
    assert quality.score_officiel(tirs, m)[0]["statut"] == "echec"


def test_buts_officiels_contredits():
    m = pd.DataFrame({"match_id": [1], "competition_id": 11, "saison": "2011/2012"})
    tirs = pd.DataFrame({"match_id": [1] * 49, "joueur_id": config.MESSI, "reussi": True})
    assert quality.buts_messi(tirs, m)["statut"] == "echec"


def test_xg_hors_bornes():
    from extraterrestre.features import MESURES
    t = pd.DataFrame({m: [1.0] for m in MESURES})
    assert quality.bornes(pd.DataFrame({"xg": [1.2]}), t)[0]["statut"] == "echec"
