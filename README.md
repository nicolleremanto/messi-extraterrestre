# Messi était-il un extraterrestre ?

[![tests](https://github.com/nicolleremanto/messi-extraterrestre/actions/workflows/tests.yml/badge.svg)](https://github.com/nicolleremanto/messi-extraterrestre/actions/workflows/tests.yml)

Une question de comptoir, traitée comme un problème de statistique : à quel point Messi
s'écarte-t-il de ce que produit le reste du football professionnel, et cet écart
survit-il quand on retire la chance, le choix des critères et l'effet du Barça ?

Le rapport complet est le notebook [`notebooks/rapport.ipynb`](notebooks/rapport.ipynb).
Ce README en donne la version courte, lisible sans rien connaître aux statistiques du
football.

## Sommaire

1. [En bref](#en-bref)
2. [La question et sa difficulté](#la-question-et-sa-difficulté)
3. [La démarche en sept épreuves](#la-démarche-en-sept-épreuves)
4. [Les données](#les-données)
5. [Les résultats en neuf points](#les-résultats-en-neuf-points)
6. [Glossaire](#glossaire)
7. [Reproduire](#reproduire)
8. [Organisation du dépôt](#organisation-du-dépôt)
9. [Limites](#limites)

## En bref

**Par 90 minutes jouées, l'un des deux meilleurs joueurs offensifs ; un extraterrestre, ce n'est pas démontré.**
En 2015/16, Messi a le meilleur score de 751 joueurs, et ce rang ne doit presque rien au
hasard. Mais le premier d'une population a toujours de l'avance, et la sienne n'est pas
plus grande que celle qu'aurait couramment un premier ordinaire. Pour trancher, on a fixé
les règles par écrit, puis regardé une seconde saison, 2017/18, chez un autre fournisseur
de données : **il y est deuxième sur 937, derrière Neymar**, et aucune des quatre hypothèses
annoncées n'est confirmée. Et tout cela vaut *par 90 minutes jouées* : par ballon touché, il n'est que
12ᵉ en 2017/18.

> **Ce qui a changé.** Une première version concluait « en club, oui ; en Coupe du monde,
> non ». Les deux moitiés tombent : la seconde saison ne confirme pas la première, et sa
> baisse en Coupe du monde n'est pas nettement plus forte que celle que l'on attend d'un
> joueur qui part d'aussi haut. L'étude complète est rédigée en anglais dans
> [`article/`](article/manuscript.md), avec le [protocole](docs/protocole.md) publié avant
> le calcul.

| Épreuve | Ce qu'elle montre | Ce qu'elle ne montre pas |
| --- | --- | --- |
| Rareté : score de 4,7 points, contre 3,3 pour Neymar, deuxième | Il est premier, et probablement le meilleur sur ce score (97 %) | Qu'il est hors norme : un premier ordinaire aurait une telle avance dans 29 % des cas |
| Hasard d'une saison : devant Neymar dans 99 % des saisons retirées au sort, 79 % sans les passes en profondeur | L'écart n'est sans doute pas une bonne série de matchs | Que la saison 2015/16 est représentative de sa carrière (voir la durée) |
| Seconde saison, 2017/18 : 4,3 points, contre 4,7 pour Neymar, premier | Il reste au sommet deux ans plus tard | Lequel des deux est le meilleur : 69 % de chances pour Neymar, 31 % pour Messi |
| Critères : premier avec 98 % de 10 000 pondérations aléatoires, 87 % sans les passes en profondeur | On ne l'a pas couronné en choisissant les poids | Qu'il est meilleur dans ce qu'on ne mesure pas : défense, pressing, jeu sans ballon |
| Équipe : meilleur joueur offensif du Barça 14 saisons de suite, dans les mêmes matchs | Le Barça ne fabrique pas des Messi en série | Que l'équipe n'y est pour rien : en part de la production de son équipe, il est 3ᵉ |
| Durée : 13 saisons au-dessus du meilleur autre joueur de 2015/16, dont 6 sans ambiguïté statistique | Le plus étonnant n'est pas le pic, c'est le plateau | Le niveau de ses rivaux les autres années, non publié |
| Finition : 146 buts de plus que prévu, ramenés à 90 après correction | Il convertit mieux que les autres finisseurs du même Barça | Que tout l'excès lui revient : ses coéquipiers dépassent aussi leurs xG de 22 % |

## La question et sa difficulté

Dire « il a marqué 50 buts en 2011/12 » ne répond pas à la question. Il faut un
**dénominateur** : parmi combien de joueurs, sur combien de critères, dans quelle équipe ?
Trois pièges attendent l'analyse.

**Il y a toujours un premier.** Le meilleur de 751 joueurs est par construction loin de la
moyenne. La bonne question n'est pas « est-il premier ? » mais « est-il plus loin que ne
le serait un premier ordinaire ? ».

**Le choix des critères peut fabriquer le vainqueur.** En comptant les buts on couronne un
avant-centre, en comptant les passes un meneur. Il faut vérifier que le résultat ne vient
pas de la liste choisie.

**Messi a joué au Barça.** Une équipe qui domine offre plus de ballons et de meilleures
occasions à chacun. Une partie de ce qu'on lui attribue peut venir de ses coéquipiers.

## La démarche en sept épreuves

Chaque joueur est résumé par **neuf mesures** pour 90 minutes, en trois familles : marquer
(buts, xG, tirs), faire marquer (xA, passes menant à un tir, passes en profondeur) et faire
avancer le ballon (menace ajoutée, passes et conduites vers le but, dribbles). Les
penalties sont exclus, ainsi que toute passe sur coup de pied arrêté ou touche ; les coups francs
tirés directement au but comptent. Sur chaque mesure, on compte de combien d'écarts-types le
joueur dépasse la moyenne ; le **score**, en points, est la moyenne de ces neuf écarts. Messi passe ensuite sept épreuves,
dont chacune peut le ramener sur Terre :

1. **Rareté.** On simule des milliers de populations ordinaires au sommet semblable, et on
   regarde si leur premier a souvent autant d'avance que lui.
2. **Hasard.** On rejoue la saison 4 000 fois en retirant ses matchs au sort.
3. **Critères.** On tire 10 000 pondérations au hasard et on regarde qui gagne.
4. **Équipe.** On le compare à ses coéquipiers dans les mêmes matchs, puis en sélection.
5. **Durée.** On place ses saisons de Liga sur l'échelle de 2015/16.
6. **Finition.** On rejoue chacun de ses 2 278 tirs avec la probabilité de marquer d'un
   tireur moyen, puis avec celle de ses coéquipiers.
7. **Seconde saison.** On refait le classement en 2017/18 sur des données d'un autre
   fournisseur, avec des règles publiées avant de regarder.

Enfin, vingt-cinq variantes modifient un choix à la fois, et 111 132 les croisent. Le détail est dans
[`docs/methode.md`](docs/methode.md).

## Les données

[![StatsBomb](docs/statsbomb.png)](https://github.com/statsbomb/open-data)

L'essentiel vient de [StatsBomb Open Data](https://github.com/statsbomb/open-data) : chaque passe,
conduite, dribble et tir, avec sa position et son issue. La source étant un dépôt Git, le
commit est figé : une reconstruction relit exactement les mêmes fichiers.

| Bloc | Matchs | À quoi il sert |
| --- | --- | --- |
| Liga, Premier League, Serie A et Ligue 1, 2015/16 | 1 517 sur 1 520 | population de comparaison : 751 milieux et attaquants d'au moins 900 minutes |
| Matchs de Messi en Liga, 2004-2021 | 519 | durée, coéquipiers, finition |
| Coupes du monde 2018 et 2022 | 128 | Messi hors du Barça |
| Cinq grands championnats 2017/18 et Mondial 2018, [Wyscout](https://doi.org/10.1038/s41597-019-0247-7) | 1 890 | seconde saison : 937 joueurs, Bundesliga comprise |

Côté StatsBomb, 2 131 matchs distincts (33 matchs de Messi sont dans les deux premiers blocs),
59 483 lignes joueur-match et 52 993 tirs.

**Le piège de la Bundesliga.** La saison 2015/16 allemande figure au catalogue, et la
première version de cette analyse parlait des « cinq grands championnats ». Or elle ne
compte que 34 matchs sur 306, tous du Bayer Leverkusen. Elle a été retirée : ni
Lewandowski ni Müller ne sont donc dans la comparaison.

**Deux fournisseurs, deux regards.** Wyscout ne publie ni conduites de balle, ni xG, ni
minutes jouées dans cette version : on les reconstruit ou on s'en passe. Sur le Mondial
2018, couvert par les deux, les scores des mêmes 188 joueurs sont corrélés à 0,91 ; mais
seulement à 0,50 pour les passes en profondeur.

**Contrôle externe.** Les buts de Messi reconstruits tir par tir tombent juste avec le
palmarès officiel pour 16 saisons sur 17 ; il manque un match à la source en 2007/08. Les 15 contrôles sont dans
[`data/processed/controles_qualite.csv`](data/processed/controles_qualite.csv).

## Les résultats en neuf points

### 1. Premier en 2015/16, mais pas anormalement loin

![Distribution du score global des 751 joueurs](reports/figures/01_distribution.png)

**Comment lire.** Chaque barre compte des joueurs selon leur score. Zéro est la moyenne ;
un joueur à 4,7 dépasse la moyenne de 4,7 écarts-types *en moyenne sur les neuf mesures*.

**Ce qu'on en conclut.** Messi est à 4,7, le deuxième à 3,3. L'écart paraît énorme. Mais au
sommet d'une telle distribution, les écarts entre joueurs sont naturellement grands : dans
des populations simulées sans aucun joueur à part, le premier a une avance au moins aussi
forte **29 fois sur 100**.

**Limites.** Le verdict dépend de ce qu'on suppose du sommet. S'il suivait exactement une
loi exponentielle, son avance resterait dans la norme (8 %) et sa hauteur serait tout juste
anormale (4 %), comme celle de Neymar deux ans plus tard. Et une seule saison détecte mal :
si le sommet est dispersé, même un joueur deux fois plus haut au-dessus du lot passe le plus
souvent inaperçu. « Pas démontré » ne veut donc pas dire « ordinaire ».

### 2. Aucun point faible

![Rangs des six meilleurs joueurs sur chacune des neuf mesures](reports/figures/02_rangs.png)

**Comment lire.** Le rang de chaque joueur sur chaque mesure ; plus c'est foncé, mieux c'est.

**Ce qu'on en conclut.** Messi est premier sur trois mesures et son **pire** rang est 18ᵉ
sur 751. Le deuxième joueur le plus complet, Neymar, descend à la 37ᵉ place ; Bale et Di
María au-delà de la 150ᵉ. Il est rarement le meilleur de tous dans une case donnée : c'est
la combinaison qui n'existe pas ailleurs.

**Une mesure pèse lourd.** Sur la passe en profondeur, il est à 12 écarts-types de la moyenne :

![Écart à la moyenne de Messi et de Neymar sur les neuf mesures](reports/figures/11_contributions.png)

Cette seule mesure, un geste rare (51 passes de Messi dans la saison), fournit 74 % de son avance sur
Neymar. Sans elle, il reste premier, mais 3,7 contre 3,3 : l'écart devient modeste.

**Limites.** Neuf mesures offensives. Rien ici ne parle de défense ni de pressing, où il
était en retrait.

### 3. Marquer et faire marquer

![Nuage de points : marquer en abscisse, faire marquer en ordonnée](reports/figures/03_marquer_creer.png)

**Comment lire.** À droite les buteurs, en haut les créateurs.

**Ce qu'on en conclut.** Les grands buteurs (Benzema, Ronaldo, Ibrahimović) sont à droite,
les grands créateurs en haut à gauche. Messi est le premier créateur de l'échantillon
*et* 8ᵉ buteur. Il n'est donc pas le meilleur finisseur de 2015/16 : Benzema, Ibrahimović,
Higuaín, Ronaldo ou Suárez le devancent sur cet axe.

**Limites.** Un poste libre comme le sien permet ce double rôle ; un avant-centre n'a pas
la même occasion de créer.

### 4. Les poids ne font pas le vainqueur

![Part des pondérations aléatoires qui placent chaque joueur premier](reports/figures/05_ponderations.png)

**Comment lire.** Pour 10 000 répartitions de poids tirées au hasard, la part de celles où
le joueur finit premier.

**Ce qu'on en conclut.** 98,4 % couronnent Messi. Les rares exceptions donnent le plus
souvent plus de la moitié du poids aux mesures de buteur.

**Limites.** Les poids changent, pas la liste. Sans les passes en profondeur, la part tombe à
87 % : toujours une large majorité, mais plus une quasi-certitude.

### 5. L'effet Barça : réel, mais insuffisant

![Messi et ses coéquipiers offensifs, saison par saison, dans les mêmes matchs](reports/figures/06_coequipiers.png)

**Comment lire.** Une ligne par saison. En bleu Messi, en orange son meilleur coéquipier.

**Ce qu'on en conclut.** Même équipe, mêmes matchs, mêmes adversaires : il est derrière
Ronaldinho jusqu'en 2006/07, puis premier 14 saisons de suite, y compris devant Neymar et
Suárez. L'épreuve inverse le ramène toutefois sur Terre. Si l'on mesure la **part** de
chaque joueur dans la production de son équipe, Messi n'est plus que 3ᵉ, derrière des
joueurs qui portent seuls une équipe modeste, comme Sofiane Boufal à Lille.

**Limites.** Cette part pénalise qui partage l'attaque avec Neymar et Suárez. La saison
2015/16 contient aussi 5 matchs du Barça sans lui : l'équipe n'y crée pas moins
d'occasions (2,3 xG contre 2,0), mais cinq matchs ne prouvent rien.

### 6. En Coupe du monde, il baisse, comme presque tous ceux qui partent de si haut

![Huit meilleurs scores aux Mondiaux 2018 et 2022](reports/figures/07_mondiaux.png)

**Comment lire.** Le même score, pour les joueurs d'au moins 270 minutes.

**Ce qu'on en conclut.** 3ᵉ sur 126 en 2018, 4ᵉ sur 113 en 2022, avec 1,8 point, contre 3,4 à
4,8 en club. La chute n'est pas due aux seuls hasards d'un tournoi court. Mais elle n'est pas
non plus propre à Messi : les joueurs les mieux notés en club perdent presque tous des
points en Coupe du monde.

![Score de Messi comparé à ce que prédit la tendance des autres joueurs](reports/figures/15_predictions.png)

**Comment lire.** Chaque point gris est un autre joueur. La barre est ce que leur tendance
prédit pour Messi, à 95 %.

**Ce qu'on en conclut.** En 2018 il est dans le bas de la fourchette, sans en sortir : 1,8
point, pour 2,6 attendus. Avec les données StatsBomb, non montrées ici, il en sort de peu en
2018 (1,80 pour un minimum de 1,91) et tombe juste en 2022. Et cette sortie tient à un seul
autre joueur : sans Neymar dans le calcul, elle disparaît. On ne peut pas affirmer que le maillot argentin le diminue plus
qu'un autre.

**Limites.** Presque personne ne part d'aussi haut que lui : la prédiction prolonge une
droite au-delà des autres joueurs.

### 7. Le plus étonnant : la durée

![Score de chaque saison de Liga de Messi](reports/figures/08_carriere.png)

**Comment lire.** Chaque point est une saison ; la bande est son
intervalle à 95 %, le trait le score du meilleur autre joueur de 2015/16.

**Ce qu'on en conclut.** Treize saisons consécutives, de 2008/09 à 2020/21, passent
au-dessus d'un niveau que personne d'autre n'atteint en 2015/16. Six le font sans ambiguïté ; pour
les autres, comme 2012/13 ou 2020/21, l'intervalle touche le trait. Son rôle change en
route : à partir de 2014/15, il est le plus souvent davantage créateur que buteur.

**Limites.** L'échelle est celle de 2015/16. On suppose que le niveau général a peu changé,
ce que les données ne permettent pas de vérifier.

### 8. Une finition exceptionnelle, même après correction

![Buts réels et attendus cumulés de Messi en Liga](reports/figures/09_finition.png)

**Comment lire.** En bleu ses buts hors penalty ; en gris ce qu'un tireur moyen aurait
marqué avec les mêmes tirs ; en orange ce qu'aurait marqué un tireur converti au taux de
ses coéquipiers.

**Ce qu'on en conclut.** 412 buts pour 266 attendus : aucune des 10 000 carrières simulées
n'y arrive. Mais ses coéquipiers dépassent eux aussi le modèle, de 22 %, alors que leurs
adversaires sont à −4 %. Le modèle sous-estime donc les occasions du Barça, ou le Barça
recrute de bons finisseurs. En corrigeant de cet effet, l'excès tombe de 146 à 90 buts, et
reste hors de portée du hasard, même en comptant l'incertitude sur ces 22 %.

**Limites.** Les occasions de ses coéquipiers viennent souvent de Messi : la correction
lui retire peut-être une part de son propre mérite.

### 9. Seconde saison : une cassure après le deuxième, pas après le premier

![Les vingt meilleurs scores de chaque saison, comparés à une population ordinaire](reports/figures/12_queues.png)

**Comment lire.** Chaque point est un joueur, du premier au vingtième. La bande grise est
l'endroit où devrait se trouver chaque rang dans une population sans joueur à part.

**Ce qu'on en conclut.** En 2017/18, Neymar (4,7) devance Messi (4,3) ; le troisième, De
Bruyne, est à 2,2. La cassure n'est pas derrière le premier mais derrière le **deuxième**.
Un test conçu pour repérer un groupe de tête la juge peu compatible avec le hasard (4 %).

**Limites.** Ce dernier test a été ajouté après avoir vu les données, et il ne montre rien
de tel en 2015/16 (68 %) : c'est une piste, pas une preuve. Neymar n'a joué que 1 869
minutes, dans un Paris dominateur et un autre championnat.

### Ce qui ferait changer d'avis

![Rang de Messi quand on modifie chaque choix de l'analyse](reports/figures/10_sensibilite.png)

En 2015/16, Messi reste premier dans 23 variantes sur 25 quand on change un choix à la fois. Son avance fond quand on retire les passes en
profondeur, quand on plafonne les valeurs extrêmes ou quand on ne garde que les rangs. Il perd la
tête dans deux cas : par ballon touché il est 2ᵉ derrière Suárez, et en part de l'équipe 3ᵉ. **Une bonne part de
son avance vient de ce qu'il touche énormément de ballons et reste excellent malgré ce
volume**, pas de ce que chacun de ses ballons serait sans égal.

![Part des variantes croisées qui classent Messi premier, selon l'unité et la saison](reports/figures/13_multivers.png)

Si l'on croise tous les choix, l'unité fait presque tout. Par 90 minutes, il est premier dans
92 % des variantes de 2015/16 ; par ballon touché, dans 26 %. En 2017/18, il est toujours
dans les deux premiers par 90 minutes, mais dans 5 % des variantes seulement par ballon
touché. (La « part de l'équipe » y est calculée plus simplement que dans la figure
précédente, d'où un rang un peu différent.)

## Glossaire

| Terme | En clair |
| --- | --- |
| **xG (buts attendus)** | Probabilité qu'un tir soit un but, d'après sa position, l'angle, les défenseurs. Dix tirs à 0,1 valent un but attendu. |
| **xA** | xG des tirs déclenchés par les passes du joueur : la qualité des occasions offertes. |
| **xT (menace ajoutée)** | Gain de probabilité de marquer obtenu en déplaçant le ballon d'une zone à une autre. Récompense ceux qui font avancer le jeu sans tirer. |
| **Écart-type** | Unité de dispersion. Dans une distribution en cloche, 95 % des joueurs sont à moins de deux écarts-types de la moyenne. |
| **Valeurs extrêmes** | Branche des statistiques qui étudie les maximums (crues, records), où la courbe en cloche se trompe. |
| **Bootstrap** | Retirer au sort les données, avec remise, pour voir de combien un résultat aurait pu varier. |
| **Queue de distribution** | Le sommet du classement : les 5 à 20 % de joueurs les mieux notés. Plus elle est « lourde », plus de grands écarts y sont normaux. |
| **Protocole public** | Hypothèses et règles de décision écrites et datées avant le calcul, pour s'interdire de les ajuster au résultat. |
| **Pondération** | Importance donnée à chaque mesure dans le score. |

## Reproduire

```bash
git clone https://github.com/nicolleremanto/messi-extraterrestre.git
cd messi-extraterrestre
pip install -r requirements.txt
```

Ouvrir `notebooks/rapport.ipynb` et faire **Run All** (Python 3.11 ou plus récent, moins
d'une minute). Les tables nécessaires, environ 4 Mo, sont dans le dépôt.

Pour tout reconstruire depuis les 6,5 Go d'événements bruts :

```bash
make pipeline
```

Compter une quinzaine de minutes. `make article` refait l'étude et l'article depuis les tables
versionnées (cinq minutes environ). Autres cibles : `make tests`, `make qualite`, `make figures`,
`make rapport`. À chaque poussée, GitHub Actions lance les tests et exécute le notebook sur
un clone neuf.

## Organisation du dépôt

```
src/extraterrestre/
├── config.py       périmètre, paramètres, contrôles externes
├── collect.py      téléchargement idempotent et manifeste
├── parse.py        événements imbriqués → actions et minutes jouées
├── xt.py           modèle de menace attendue
├── features.py     neuf mesures par joueur et par match
├── analyse.py      les six premières épreuves
├── wyscout.py      seconde source : collecte, minutes, xG, appariement
├── exception.py    tests du premier et du groupe de tête, variantes croisées
├── replique.py     le protocole appliqué aux deux saisons
├── robustesse.py   vingt-cinq variantes, une par choix
├── quality.py      quinze contrôles de qualité
├── validation.py   vérification de la règle des minutes et du rétrécissement
├── viz.py          onze figures
├── viz_article.py  quatre figures de l'article, en deux langues
└── pipeline.py     orchestration (python -m extraterrestre.pipeline)

notebooks/rapport.ipynb   le rapport
article/                  manuscrit, supplément, références (en anglais)
docs/                     protocole, méthode, sources, journal des décisions
data/processed/           tables légères versionnées
reports/                  figures, resultats.json et article.json
tests/                    tests sur données fabriquées
```

## Limites

Par ordre de gravité :

1. **Deux saisons, deux fournisseurs.** C'est peu pour juger une carrière, et les mesures
   de 2017/18 sont en partie reconstruites. Les autres saisons de Messi ne peuvent être
   comparées qu'à 2015/16.
2. **Le jeu offensif seulement.** Ni défense, ni pressing, ni déplacements sans ballon.
3. **Pas de comparaison entre époques.** Pelé, Maradona ou Cruyff n'ont que quelques matchs
   codés : rien ici ne permet de dire que Messi est le meilleur de l'histoire.
4. **L'équipe n'est jamais tout à fait séparable du joueur.** On encadre l'effet Barça, on
   ne l'élimine pas.
5. **Le score est une moyenne simple**, sensible à une valeur extrême sur une seule mesure. Le
   rang de Messi y résiste ; l'ampleur de son avance, non.
