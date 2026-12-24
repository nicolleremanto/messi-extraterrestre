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
3. [La démarche en six épreuves](#la-démarche-en-six-épreuves)
4. [Les données](#les-données)
5. [Les résultats en huit figures](#les-résultats-en-huit-figures)
6. [Glossaire](#glossaire)
7. [Reproduire](#reproduire)
8. [Organisation du dépôt](#organisation-du-dépôt)
9. [Limites](#limites)

## En bref

**En club, oui, au sens statistique du terme ; en Coupe du monde, non.** Sur la seule
saison où l'on peut le comparer à tout le monde (2015/16), Messi devance le deuxième de
751 joueurs, et ce **rang** tient dans 23 des 25 variantes de l'analyse. L'**ampleur** de
l'avance est plus fragile : les trois quarts viennent d'une seule mesure, la passe en
profondeur. Il garde ce niveau pendant treize saisons. En Coupe du monde, en revanche, il
est un très grand joueur parmi d'autres, et la malchance ne suffit pas à l'expliquer.

| Épreuve | Ce qu'elle montre | Ce qu'elle ne montre pas |
| --- | --- | --- |
| Rareté : score de 4,7 points, contre 3,3 pour Neymar, deuxième | Dans une population de cette taille, on attendrait 0,02 à 0,23 joueur à ce niveau selon les choix de calcul | Une rareté précise : on extrapole au-delà des données |
| Hasard d'une saison : devant Neymar dans 99 % des saisons retirées au sort, 79 % sans les passes en profondeur | L'écart n'est sans doute pas une bonne série de matchs | Que la saison 2015/16 est représentative de sa carrière (voir la durée) |
| Critères : premier avec 98 % de 10 000 pondérations aléatoires, 87 % sans les passes en profondeur | On ne l'a pas couronné en choisissant les poids | Qu'il est meilleur dans ce qu'on ne mesure pas : défense, pressing, jeu sans ballon |
| Équipe : meilleur joueur offensif du Barça 14 saisons de suite, dans les mêmes matchs | Le Barça ne fabrique pas des Messi en série | Que l'équipe n'y est pour rien : en part de la production de son équipe, il est 3ᵉ |
| Durée : 13 saisons au-dessus du meilleur autre joueur de 2015/16, dont 7 sans ambiguïté statistique | Le plus étonnant n'est pas le pic, c'est le plateau | Le niveau de ses rivaux les autres années, non publié |
| Finition : 146 buts de plus que prévu, ramenés à 90 après correction | Il convertit mieux que les autres finisseurs du même Barça | Que tout l'excès lui revient : ses coéquipiers dépassent aussi leurs xG de 21 % |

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

## La démarche en six épreuves

Chaque joueur est résumé par **neuf mesures** pour 90 minutes, en trois familles : marquer
(buts, xG, tirs), faire marquer (xA, passes menant à un tir, passes en profondeur) et faire
avancer le ballon (menace ajoutée, passes et conduites vers le but, dribbles). Les
penalties sont exclus, ainsi que toute passe sur coup de pied arrêté ou touche ; les coups francs
tirés directement au but comptent. Sur chaque mesure, on compte de combien d'écarts-types le
joueur dépasse la moyenne ; le **score**, en points, est la moyenne de ces neuf écarts. Messi passe ensuite six épreuves,
dont chacune peut le ramener sur Terre :

1. **Rareté.** On estime la queue de la distribution *sans lui*, puis la probabilité d'y
   trouver un joueur à sa hauteur.
2. **Hasard.** On rejoue la saison 4 000 fois en retirant ses matchs au sort.
3. **Critères.** On tire 10 000 pondérations au hasard et on regarde qui gagne.
4. **Équipe.** On le compare à ses coéquipiers dans les mêmes matchs, puis en sélection.
5. **Durée.** On place ses saisons de Liga sur l'échelle de 2015/16.
6. **Finition.** On rejoue chacun de ses 2 278 tirs avec la probabilité de marquer d'un
   tireur moyen, puis avec celle de ses coéquipiers.

Enfin, vingt-cinq variantes modifient un choix à la fois. Le détail est dans
[`docs/methode.md`](docs/methode.md).

## Les données

[![StatsBomb](docs/statsbomb.png)](https://github.com/statsbomb/open-data)

Tout vient de [StatsBomb Open Data](https://github.com/statsbomb/open-data) : chaque passe,
conduite, dribble et tir, avec sa position et son issue. La source étant un dépôt Git, le
commit est figé : une reconstruction relit exactement les mêmes fichiers.

| Bloc | Matchs | À quoi il sert |
| --- | --- | --- |
| Liga, Premier League, Serie A et Ligue 1, 2015/16 | 1 517 sur 1 520 | population de comparaison : 751 milieux et attaquants d'au moins 900 minutes |
| Matchs de Messi en Liga, 2004-2021 | 519 | durée, coéquipiers, finition |
| Coupes du monde 2018 et 2022 | 128 | Messi hors du Barça |

Soit 2 131 matchs distincts (33 matchs de Messi sont dans les deux premiers blocs),
59 483 lignes joueur-match et 52 993 tirs.

**Le piège de la Bundesliga.** La saison 2015/16 allemande figure au catalogue, et la
première version de cette analyse parlait des « cinq grands championnats ». Or elle ne
compte que 34 matchs sur 306, tous du Bayer Leverkusen. Elle a été retirée : ni
Lewandowski ni Müller ne sont donc dans la comparaison.

**Contrôle externe.** Les buts de Messi reconstruits tir par tir tombent juste avec le
palmarès officiel pour 16 saisons sur 17 ; il manque un match à la source en 2007/08. Les 15 contrôles sont dans
[`data/processed/controles_qualite.csv`](data/processed/controles_qualite.csv).

## Les résultats en huit figures

### 1. Seul au bout de la distribution

![Distribution du score global des 751 joueurs](reports/figures/01_distribution.png)

**Comment lire.** Chaque barre compte des joueurs selon leur score. Zéro est la moyenne ;
un joueur à 4,7 dépasse la moyenne de 4,7 écarts-types *en moyenne sur les neuf mesures*.

**Ce qu'on en conclut.** Messi est à 4,7, le deuxième à 3,3. L'écart entre eux
(1,4) dépasse celui qui sépare Neymar du huitième (1,1). Pour savoir si c'est anormal, on
ajuste une loi de valeurs extrêmes aux 750 *autres* joueurs : elle prévoit 0,09 joueur à
ce niveau, contre 0,70 au niveau de Neymar : trouver un Neymar était normal, pas un Messi.

**Limites.** Extrapoler une queue à partir de 75 joueurs est fragile. Selon l'endroit où l'on
fait commencer la queue, on attend de 0,02 à 0,09 joueur, et 0,23 si l'on retire les passes en
profondeur. On retient « plus rare qu'un premier ordinaire », pas un chiffre.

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
Neymar. Sans elle, il reste premier, mais 3,7 contre 3,3 : l'écart devient celui d'un grand
premier, pas celui d'une autre planète.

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

### 6. En Coupe du monde, il redevient humain

![Huit meilleurs scores aux Mondiaux 2018 et 2022](reports/figures/07_mondiaux.png)

**Comment lire.** Le même score, pour les joueurs d'au moins 270 minutes.

**Ce qu'on en conclut.** 3ᵉ sur 126 en 2018, 4ᵉ sur 113 en 2022, l'année du titre. Excellent,
mais ni premier ni hors norme : 1,8 point, contre 3,4 à 4,8 en club selon les saisons. Est-ce
parce qu'un Mondial ne compte que quelques matchs ? On a tiré 10 000 séries aussi courtes parmi ses
matchs de Liga : 1,6 % sont aussi faibles que 2018, 0,1 % que 2022. Le hasard seul n'explique
donc pas la baisse. C'est le résultat qui contredit le plus la thèse de l'extraterrestre.

**Limites.** On ne sait pas départager les autres causes : des coéquipiers différents, des
adversaires plus forts, l'âge (31 et 35 ans). Les cinq penalties de 2022 sont exclus du score, comme tous les autres.

### 7. Le plus étonnant : la durée

![Score de chaque saison de Liga de Messi](reports/figures/08_carriere.png)

**Comment lire.** Chaque point est une saison ; la bande est son
intervalle à 95 %, le trait le score du meilleur autre joueur de 2015/16.

**Ce qu'on en conclut.** Treize saisons consécutives, de 2008/09 à 2020/21, passent
au-dessus d'un niveau que personne d'autre n'atteint en 2015/16. Sept le font sans ambiguïté ; pour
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
n'y arrive. Mais ses coéquipiers dépassent eux aussi le modèle, de 21 %, alors que leurs
adversaires sont à −4 %. Le modèle sous-estime donc les occasions du Barça, ou le Barça
recrute de bons finisseurs. En corrigeant de cet effet, l'excès tombe de 146 à 90 buts, et
reste hors de portée du hasard.

**Limites.** Les occasions de ses coéquipiers viennent souvent de Messi : la correction
lui retire peut-être une part de son propre mérite.

### Ce qui ferait changer d'avis

![Rang de Messi quand on modifie chaque choix de l'analyse](reports/figures/10_sensibilite.png)

Messi reste premier dans 23 variantes sur 25. Son avance fond quand on retire les passes en
profondeur, quand on plafonne les valeurs extrêmes ou quand on ne garde que les rangs. Il perd la
tête dans deux cas : par ballon touché il est 2ᵉ derrière Suárez, et en part de l'équipe 3ᵉ. **Une bonne part de
son avance vient de ce qu'il touche énormément de ballons et reste excellent malgré ce
volume**, pas de ce que chacun de ses ballons serait sans égal.

## Glossaire

| Terme | En clair |
| --- | --- |
| **xG (buts attendus)** | Probabilité qu'un tir soit un but, d'après sa position, l'angle, les défenseurs. Dix tirs à 0,1 valent un but attendu. |
| **xA** | xG des tirs déclenchés par les passes du joueur : la qualité des occasions offertes. |
| **xT (menace ajoutée)** | Gain de probabilité de marquer obtenu en déplaçant le ballon d'une zone à une autre. Récompense ceux qui font avancer le jeu sans tirer. |
| **Écart-type** | Unité de dispersion. Dans une distribution en cloche, 95 % des joueurs sont à moins de deux écarts-types de la moyenne. |
| **Valeurs extrêmes** | Branche des statistiques qui étudie les maximums (crues, records), où la courbe en cloche se trompe. |
| **Bootstrap** | Retirer au sort les données, avec remise, pour voir de combien un résultat aurait pu varier. |
| **Pondération** | Importance donnée à chaque mesure dans le score. |

## Reproduire

```bash
git clone https://github.com/nicolleremanto/messi-extraterrestre.git
cd messi-extraterrestre
pip install -r requirements.txt
```

Ouvrir `notebooks/rapport.ipynb` et faire **Run All** (Python 3.11 ou plus récent, moins
d'une minute). Les trois tables nécessaires, environ 2 Mo, sont dans le dépôt.

Pour tout reconstruire depuis les 6,5 Go d'événements bruts :

```bash
make pipeline
```

Compter moins de dix minutes. Autres cibles : `make tests`, `make qualite`, `make figures`,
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
├── analyse.py      les six épreuves
├── robustesse.py   vingt-cinq variantes, une par choix
├── quality.py      quinze contrôles de qualité
├── viz.py          onze figures
└── pipeline.py     orchestration (python -m extraterrestre.pipeline)

notebooks/rapport.ipynb   le rapport
docs/                     méthode, sources, journal des décisions
data/processed/           tables légères versionnées
reports/                  figures et resultats.json
tests/                    tests sur données fabriquées
```

## Limites

Par ordre de gravité :

1. **Une seule saison de comparaison complète.** Tout le classement repose sur 2015/16,
   sans la Bundesliga. Les autres saisons de Messi sont comparées à cette année-là.
2. **Le jeu offensif seulement.** Ni défense, ni pressing, ni déplacements sans ballon.
3. **Pas de comparaison entre époques.** Pelé, Maradona ou Cruyff n'ont que quelques matchs
   codés : rien ici ne permet de dire que Messi est le meilleur de l'histoire.
4. **L'équipe n'est jamais tout à fait séparable du joueur.** On encadre l'effet Barça, on
   ne l'élimine pas.
5. **Le score est une moyenne simple**, sensible à une valeur extrême sur une seule mesure. Le
   rang de Messi y résiste ; l'ampleur de son avance, non.
