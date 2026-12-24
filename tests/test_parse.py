"""Mise à plat : horloge, minutes jouées, postes, actions."""

import pytest

from extraterrestre import parse


def ev(genre, t="00:00:00.000", periode=1, joueur=None, equipe=1, **plus):
    e = {"id": plus.pop("id", "x"), "type": {"name": genre}, "timestamp": t, "period": periode,
         "team": {"id": equipe, "name": f"E{equipe}"}}
    if joueur:
        e |= {"player": {"id": joueur, "name": f"J{joueur}"}, "position": {"name": "Right Wing"}}
    return e | plus


def onze(*postes, equipe=1):
    return ev("Starting XI", equipe=equipe, tactics={"lineup": [
        {"player": {"id": i, "name": f"J{i}"}, "position": {"name": p}} for i, p in postes]})


@pytest.mark.parametrize("poste, famille", [
    ("Goalkeeper", "gardien"), ("Left Center Back", "défenseur"), ("Right Wing Back", "défenseur"),
    ("Center Defensive Midfield", "milieu"), ("Left Midfield", "milieu"),
    ("Left Attacking Midfield", "attaquant"), ("Right Wing", "attaquant"),
    ("Secondary Striker", "attaquant"), ("Right Center Forward", "attaquant")])
def test_familles_de_poste(poste, famille):
    assert parse.famille_poste(poste) == famille


def test_poste_inconnu_leve_une_erreur():
    with pytest.raises(ValueError):
        parse.famille_poste("Libero")


def test_horloge_compte_le_temps_additionnel():
    h = parse.horloge([ev("Pass", "00:47:00.000", 1), ev("Pass", "00:49:00.000", 2)])
    assert h == {1: 0.0, 2: 47.0, 99: 96.0}


def test_horloge_ignore_les_tirs_au_but():
    assert parse.horloge([ev("Pass", "00:45:00.000", 1), ev("Shot", "00:10:00.000", 5)])[99] == 45.0


def test_minutes_remplacement():
    p = {l["joueur_id"]: l for l in parse.presences([
        onze((1, "Right Wing")),
        ev("Substitution", "00:15:00.000", 2, 1, substitution={"replacement": {"id": 2, "name": "J2"}}),
        ev("Pass", "00:45:00.000", 1), ev("Pass", "00:45:00.000", 2)], 7)}
    assert p[1]["minutes"] == 60 and p[2]["minutes"] == 30
    assert p[1]["titulaire"] and not p[2]["titulaire"]
    assert p[2]["famille"] == "attaquant"       # l'entrant hérite du poste du sortant


def test_carton_rouge_arrete_le_chronometre():
    p = parse.presences([
        onze((1, "Right Wing"), (2, "Left Wing")),
        ev("Foul Committed", "00:20:00.000", 1, 1, foul_committed={"card": {"name": "Second Yellow"}}),
        ev("Pass", "00:45:00.000", 1)], 7)
    assert [l["minutes"] for l in p] == [20, 45]


def test_poste_principal_est_le_plus_joue():
    p = parse.presences([
        onze((1, "Right Wing")),
        ev("Tactical Shift", "00:10:00.000", tactics={"lineup": [
            {"player": {"id": 1, "name": "J1"}, "position": {"name": "Center Forward"}}]}),
        ev("Pass", "00:45:00.000", 1)], 7)
    assert p[0]["poste"] == "Center Forward" and p[0]["minutes"] == 45


def test_passe_cle_recoit_le_xg_du_tir():
    a = parse.actions([
        ev("Pass", joueur=1, id="p", location=[90, 40], **{"pass": {"end_location": [110, 40]}}),
        ev("Shot", joueur=2, id="t", location=[110, 40],
           shot={"statsbomb_xg": 0.4, "key_pass_id": "p", "outcome": {"name": "Goal"}, "type": {"name": "Open Play"}})], 7)
    assert a[0]["xa"] == 0.4 and a[0]["passe_cle"] and a[0]["reussi"]
    assert a[1]["reussi"] and not a[1]["penalty"]


def test_issue_des_actions():
    a = parse.actions([
        ev("Pass", joueur=1, location=[1, 1], **{"pass": {"end_location": [2, 2], "outcome": {"name": "Incomplete"}}}),
        ev("Dribble", joueur=1, location=[1, 1], dribble={"outcome": {"name": "Complete"}}),
        ev("Shot", joueur=1, location=[108, 40], shot={"statsbomb_xg": 0.78, "outcome": {"name": "Saved"},
                                                       "type": {"name": "Penalty"}})], 7)
    assert [l["reussi"] for l in a] == [False, True, False]
    assert a[2]["penalty"]


def test_tirs_au_but_exclus():
    assert parse.actions([ev("Shot", periode=5, joueur=1, location=[108, 40],
                             shot={"statsbomb_xg": 0.78, "outcome": {"name": "Goal"}})], 7) == []
