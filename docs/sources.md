# Provenance des données

| | |
| --- | --- |
| Source | [StatsBomb Open Data](https://github.com/statsbomb/open-data) |
| Version | commit `4b73468fc5b0f1950f9f66fada70ad3a4f9327cb` |
| Collecte de référence | 24 décembre 2026 |
| Volume | 2 131 matchs, environ 6,5 Go de JSON (compressés à l'écriture) |
| Conditions | usage libre pour la recherche, en citant StatsBomb et avec son logo ([texte complet](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf)) |

Le manifeste `data/processed/manifeste.json`, écrit par `collect.py`, enregistre le commit, la date, le nombre de matchs, la
taille et une empreinte SHA-256 de l'ensemble.

Les événements bruts ne sont pas redistribués ici : seules le sont des tables agrégées par joueur et par match, et la liste
des tirs avec leur xG, nécessaires pour relire le rapport.

## Pièges rencontrés

* **Bundesliga 2015/16** : au catalogue, mais 34 matchs sur 306. Écartée.
* **Ligue 1 2015/16** : 377 matchs sur 380. Gardée, signalée par une alerte.
* **Une passe réussie n'a pas de champ `outcome`** : son absence signifie la réussite, pas une valeur manquante.
* **`minute` ne compte pas le temps additionnel de la première période** : voir `parse.horloge`.
* **Période 5** : tirs au but, à exclure des buts et des minutes.
* **Buts contre son camp** : ils ne sont pas des tirs et expliquent les 3,2 % d'écart avec les scores officiels.

## Contrôle externe

Les buts de Messi en Liga par saison (`config.BUTS_OFFICIELS`) sont ceux du palmarès public de la compétition. Ils ont été
saisis à la main, indépendamment de StatsBomb, et servent uniquement à vérifier la reconstruction.
