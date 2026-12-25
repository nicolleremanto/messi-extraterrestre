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

## Seconde source : Wyscout

| | |
| --- | --- |
| Source | Pappalardo et al. (2019), [Scientific Data 6, 236](https://doi.org/10.1038/s41597-019-0247-7), licence CC BY 4.0 |
| Copie utilisée | dépôt public `koenvo/wyscout-soccer-match-event-dataset`, version figée dans `wyscout.py` ; l'hébergeur d'origine n'était pas accessible |
| Périmètre | cinq championnats 2017/18 (1 826 matchs), Mondial 2018 (64), Euro 2016 (51, non utilisé) |

Les tables agrégées de `data/processed/wyscout_*.parquet` et `appariement*.parquet` en dérivent et restent sous CC BY 4.0. Aucune
composition d'équipe dans cette copie : les minutes sont déduites de la première et de la dernière action de chaque joueur.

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
