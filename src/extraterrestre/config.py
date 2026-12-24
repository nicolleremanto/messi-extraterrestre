"""Chemins, périmètre des données et paramètres de l'analyse, réunis en un seul endroit."""

from __future__ import annotations

from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
RAW = RACINE / "data" / "raw"
INTERIM = RACINE / "data" / "interim"
PROCESSED = RACINE / "data" / "processed"
REPORTS = RACINE / "reports"
FIGURES = REPORTS / "figures"

# La source est un dépôt Git : figer le commit fige les données. Une reconstruction
# faite dans un an relira exactement les mêmes fichiers.
COMMIT_STATSBOMB = "4b73468fc5b0f1950f9f66fada70ad3a4f9327cb"
URL_BASE = f"https://raw.githubusercontent.com/statsbomb/open-data/{COMMIT_STATSBOMB}/data"

MESSI = 5503
BARCELONE = 217
ARGENTINE = 779

# --- Périmètre -----------------------------------------------------------------
# Population de référence : la seule saison où StatsBomb publie tous les matchs de
# plusieurs grands championnats. Clé : (competition_id, season_id).
# La Bundesliga 2015/16 figure au catalogue mais n'y compte que 34 matchs sur 306, tous
# du Bayer Leverkusen : l'inclure mêlerait un club suivi à des adversaires vus deux fois.
# quality.py vérifie cette complétude championnat par championnat.
REFERENCE = {
    (11, 27): "Liga",
    (2, 27): "Premier League",
    (12, 27): "Serie A",
    (7, 27): "Ligue 1",
}
SAISON_REFERENCE = "2015/2016"

# Carrière en Liga : hors 2015/16, seuls des matchs du Barça avec Messi sont publiés.
CARRIERE_LIGA = {
    (11, s): nom for s, nom in {
        37: "2004/2005", 38: "2005/2006", 39: "2006/2007", 40: "2007/2008",
        41: "2008/2009", 21: "2009/2010", 22: "2010/2011", 23: "2011/2012",
        24: "2012/2013", 25: "2013/2014", 26: "2014/2015", 27: "2015/2016",
        2: "2016/2017", 1: "2017/2018", 4: "2018/2019", 42: "2019/2020",
        90: "2020/2021"}.items()
}

# Coupes du monde : tous les matchs, donc une comparaison complète, hors du Barça.
MONDIAUX = {(43, 3): "Mondial 2018", (43, 106): "Mondial 2022"}

PERIMETRE = {**REFERENCE, **CARRIERE_LIGA, **MONDIAUX}

# --- Paramètres d'analyse (chacun est secoué dans robustesse.py) -----------------
MINUTES_MIN = 900          # dix matchs pleins
LONGUEUR, LARGEUR = 120, 80   # terrain StatsBomb, en yards
GRILLE_XT = (16, 12)
GRAINE = 20260
TIRAGES = 10_000

# Buts de Messi en Liga selon le palmarès officiel de la compétition : contrôle externe,
# qui ne vient pas de StatsBomb. 2007/08 manque : un de ses
# 28 matchs, et ses deux buts, ne sont pas dans la source.
BUTS_OFFICIELS = {
    "2004/2005": 1, "2005/2006": 6, "2006/2007": 14,
    "2008/2009": 23, "2009/2010": 34, "2010/2011": 31, "2011/2012": 50, "2012/2013": 46,
    "2013/2014": 28, "2014/2015": 43, "2015/2016": 26, "2016/2017": 37, "2017/2018": 34,
    "2018/2019": 36, "2019/2020": 25, "2020/2021": 30}

# Noms d'usage : StatsBomb donne l'état civil complet.
NOMS = {
    5503: "Messi", 4320: "Neymar", 6399: "Bale", 2995: "Di María", 5487: "Griezmann",
    3672: "Ibrahimović", 5246: "Suárez", 19677: "Benzema", 5207: "C. Ronaldo",
    20131: "Xavi", 5216: "Iniesta", 25879: "Ronaldinho", 19298: "Eto'o",
    15516: "Henry", 12737: "Villa", 5470: "Rakitić", 4324: "D. Alves", 3009: "Mbappé",
    3501: "Coutinho", 4370: "Pastore", 3385: "Alexis Sánchez", 5630: "Mertens", 3621: "Hazard",
    39565: "Musiala", 3478: "Fàbregas", 3089: "De Bruyne", 3083: "Son", 5477: "Dembélé",
    4926: "Isco", 5571: "H. Lozano"}
