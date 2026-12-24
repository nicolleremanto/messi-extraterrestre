# Méthode, et ce qu'elle ne permet pas de dire

Les décisions dans l'ordre où elles ont été prises, y compris celles qui ont été annulées.

## 1. Choisir le dénominateur

StatsBomb publie presque toute la carrière de Messi en Liga, mais uniquement des matchs du Barça. Les autres joueurs n'y
apparaissent que lorsqu'ils l'affrontent : les classer sur ces matchs-là serait absurde. La seule population
complète est la saison **2015/16**. Tout le classement s'appuie sur elle ; les autres saisons servent à suivre Messi
et ses coéquipiers, qui, eux, sont vus dans les mêmes matchs que lui.

La première version annonçait « cinq grands championnats ». Le décompte des calendriers a montré que la Bundesliga ne
compte que 34 matchs sur 306. `quality.completude_championnats` compare désormais chaque calendrier à n(n − 1) et
arrête le pipeline en cas d'écart.

## 2. Minutes et postes

Diviser par 90 minutes exige de vraies minutes. Le champ `minute` repart à 45 après la pause : une
soustraction naïve efface le temps additionnel. `parse.horloge` additionne les durées observées de chaque période.
Remplacements et expulsions ferment le compteur. Contrôle : la somme des minutes vaut 99,7 % de 22 × la durée, le reste
s'expliquant par les équipes réduites à dix.

Population : milieux et attaquants d'au moins 900 minutes, soit 751 joueurs. Messi en fait partie, ce qui *réduit* son score,
puisqu'il gonfle l'écart-type.

## 3. Neuf mesures

| Famille | Mesures |
| --- | --- |
| marquer | buts, xG et tirs, hors penalty |
| faire marquer | xA, passes menant à un tir, passes en profondeur réussies, hors coups de pied arrêtés |
| faire avancer | xT ajouté, progressions, dribbles réussis |

* **Progression** : passe ou conduite réussie qui réduit d'au moins un quart la distance au but, à partir de 40 % de la
  longueur du terrain. Sans cette dernière condition, on compterait surtout les relances de défenseurs.
* **xT** : modèle de Karun Singh sur une grille de 16 × 12, estimé sur les 1 517 matchs de référence. On y remplace le
  taux de but par le xG moyen de la case, de même espérance et moins bruité. Une passe ratée vaut zéro ; la
  variante qui en fait un coût figure dans la robustesse.

Les trois familles ont le même nombre de mesures, pour qu'aucune ne pèse davantage. Les mesures sont corrélées (0,92 entre
xT et progressions, 0,87 entre buts et xG) : c'est la raison des pondérations aléatoires et des
variantes qui retirent une famille entière.

## 4. Les épreuves

**Rareté.** Les scores ne suivent pas une loi normale (asymétrie de 0,8 sans Messi) : un « 4,7 sigma » lu dans une
table gaussienne donnerait un sur un million, chiffre spectaculaire et faux. On ajuste une loi de Pareto généralisée aux
dépassements du neuvième décile, *sans Messi*. Résultat : 1 sur 8 700, avec une borne haute de 1 sur 1 230. La borne basse du
bootstrap est nulle, car certains tirages donnent une queue bornée. On ne retient que l'ordre de grandeur.

**Hasard.** Bootstrap sur les matchs du joueur. L'étalon (moyenne et écart-type de la population) reste fixe : on mesure
l'incertitude du joueur, pas celle de la population.

**Critères.** Poids tirés selon une loi de Dirichlet(1), uniforme sur toutes les répartitions possibles.

**Équipe.** Quatre angles, aucun suffisant seul : coéquipiers dans les mêmes matchs, sélection nationale, Barça sans
lui, part de la production de l'équipe. Le troisième ne repose que sur 5 matchs.

**Durée.** Projection de chaque saison sur l'échelle de 2015/16. Hypothèse invérifiable ici : un niveau général stable.

**Finition.** Simulation tir par tir. La première version concluait à +146 buts dus à Messi. Le contrôle sur ses
coéquipiers (buts / xG de 1,21) et ses adversaires (0,96) a montré que le modèle se trompe sur le Barça en général. La version
publiée donne les deux chiffres. Le facteur correctif est traité comme connu, alors qu'il est lui-même estimé ; il
faudrait qu'il atteigne 1,55 pour effacer l'excès.

## 5. Ce qui contredit la thèse

Publié au même titre que le reste :

* 3ᵉ et 4ᵉ en Coupe du monde ;
* 2ᵉ par ballon touché, 3ᵉ en part de la production de l'équipe ;
* 8ᵉ seulement sur l'axe « marquer » en 2015/16 ;
* un Barça qui, sur cinq matchs, ne souffre pas de son absence.

## 6. Ce que la méthode ne permet pas

Classer des joueurs d'époques différentes ; juger le jeu défensif ; séparer complètement le joueur de son équipe ; dire ce
que Messi aurait fait ailleurs. Les saisons 2004/05 à 2007/08 sont incomplètes à la source (77 matchs publiés), donc plus
incertaines que les suivantes.
