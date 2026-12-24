import numpy as np
import pandas as pd
import pytest

from extraterrestre.features import MESURES, SOMMES


@pytest.fixture
def actions():
    """Fabrique d'actions : valeurs neutres, surchargées ligne par ligne."""
    def fabriquer(*lignes):
        base = dict(match_id=1, equipe_id=1, joueur_id=1, genre="Pass", x=60.0, y=40.0, x2=None, y2=None,
                    reussi=True, penalty=False, coup_arrete=False, profondeur=False,
                    passe_decisive=False, passe_cle=False, xg=0.0, xa=0.0)
        t = pd.DataFrame([{**base, **l} for l in lignes])
        return t.astype({"x2": float, "y2": float})
    return fabriquer


@pytest.fixture
def championnat():
    """Un faux championnat de 60 joueurs et 20 matchs, le joueur 5503 étant bien meilleur."""
    rng = np.random.default_rng(0)
    lignes = []
    for j in [*range(1, 60), 5503]:
        for m in range(20):
            niveau = 4.0 if j == 5503 else 1.0
            lignes.append({"match_id": m, "joueur_id": j, "joueur": f"J {j}", "equipe_id": j % 4,
                           "equipe": f"E{j % 4}", "famille": "attaquant", "titulaire": True,
                           "minutes": 90.0, "championnat": "A",
                           **{k: float(rng.poisson(niveau)) for k in SOMMES}})
    t = pd.DataFrame(lignes)
    assert set(MESURES) <= set(t.columns)
    return t
