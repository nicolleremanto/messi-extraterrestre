# Protocole de la réplique 2017/18

Écrit et publié **avant** tout calcul de score, de rang ou de classement sur les données Wyscout. L'horodatage du commit fait foi. Ce n'est pas un
enregistrement auprès d'un registre indépendant (OSF, AsPredicted).

## Question

Toute population a un premier, et ce premier devance toujours quelqu'un. L'avance du premier dépasse-t-elle celle qu'aurait le premier d'une population
ordinaire, une fois comptés le bruit, le choix des mesures et le choix de l'unité ? Cas d'étude : Lionel Messi.

## Ce qui a déjà été vu

* **StatsBomb 2015/16 : tout.** Cette saison est exploratoire. Messi y est premier ; test du maximum p = 0,29 (0,58 sans les passes en profondeur) ; premier dans 92 % des
  variantes par 90 minutes, 26 % par ballon touché, 15 % en part de la production d'équipe.
* **StatsBomb, Mondiaux 2018 et 2022 : tout.** L'hypothèse H4 est donc une réplique chez un autre fournisseur, pas une découverte.
* **Wyscout 2017/18 : des totaux seulement.** Nombre de matchs, de buts, de minutes et d'actions par championnat, calibration des xG, répartition par poste. Aucun chiffre par joueur, hors identité.
* **Connaissance générale.** On sait que Messi a marqué 34 buts en Liga 2017/18 et qu'il y a été très bon. H1 n'est pas une prédiction audacieuse ; H2 et H3 le sont.

## Données et mesures

Cinq championnats masculins 2017/18 (1 826 matchs) et Mondial 2018 (64 matchs). Milieux et attaquants d'au moins 900 minutes. Mêmes neuf mesures, même moyenne simple
d'écarts-types. Différences imposées par la source, décrites dans `wyscout.py` : minutes déduites des actions (erreur moyenne de 1,2 minute, corrélation 0,994 avec les vraies minutes, sur 150 matchs StatsBomb) ; conduites
limitées aux accélérations et aux duels gagnés ; xG estimés par validation croisée ; poste fixe par joueur.

## Hypothèses et critères

| | Hypothèse | Critère, fixé ici |
| --- | --- | --- |
| H1 | Messi est premier | rang 1 au score principal |
| H2 | Son avance dépasse celle d'un premier ordinaire | test du maximum, statistique « écart », queue de 10 %, forme estimée premier compris : p < 0,05 |
| H3 | Il ne retombe pas dans le rang : son score 2017/18 dépasse ce que prédit son score 2015/16 | régression sur les autres joueurs présents les deux saisons : p unilatéral < 0,05 |
| H4 | Au Mondial 2018, il est sous ce que prédit sa saison en club | régression sur les autres joueurs communs (≥ 180 minutes), pondérée par les minutes : p unilatéral < 0,05 |

Quatre hypothèses : correction de Holm sur H2, H3 et H4 (H1 est un constat, sans test).

**Sensibilité, sans pouvoir de décision** : retrait des passes en profondeur ; queues de 5 et 20 % ; version libérale du test ; multivers de 111 132 variantes ; témoins (premier de chaque mesure et de chaque championnat).

## Comment on conclura

* H1 et H2 vraies : « à part ».
* H1 vraie, H2 fausse : « le meilleur, sans qu'on puisse établir qu'il est à part ». Un test non significatif ne prouve pas qu'il est ordinaire : la puissance est donnée à côté.
* H1 fausse : la thèse du projet tombe pour cette saison, et le titre change.
* H4 fausse : la phrase « en Coupe du monde, non » est retirée.

## Écarts

Tout écart à ce document sera listé dans le supplément de l'article.
