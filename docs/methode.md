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

**Le score n'est pas un « sigma ».** C'est une moyenne de neuf écarts-types ; sa propre dispersion vaut 0,69. Il s'exprime
donc en points.

**Rareté.** Les scores ne suivent pas une loi normale (asymétrie de 0,8 sans Messi) : lire la position de Messi dans une
table gaussienne donnerait une rareté astronomique, spectaculaire et fausse. La première version extrapolait la queue des
*autres* joueurs et trouvait 0,09 joueur attendu à son niveau. Ce calcul trompe : Messi a été choisi *parce qu'il* est
premier, et l'incertitude sur la forme de la queue n'était pas comptée. Il est remplacé par un test calibré
(`exception.tester`) : avance du premier divisée par le dépassement moyen des autres, comparée à celle de populations
simulées, le premier étant inclus dans l'ajustement. p = 0,29.

**Hasard.** Bootstrap sur les matchs du joueur. L'étalon (moyenne et écart-type de la population) reste fixe : on mesure
l'incertitude du joueur, pas celle de la population.

**Critères.** Poids tirés selon une loi de Dirichlet(1), uniforme sur toutes les répartitions possibles.

**La dépendance à une mesure.** La première version concluait que « le choix des critères ne fait pas le résultat », sur la foi
des pondérations et du retrait de familles entières. Une relecture indépendante a retiré les mesures une à une et montré que la passe
en profondeur, où Messi est à 12 écarts-types, fournit 1,0 des 1,36 point d'avance. Le tableau complet (`analyse.dependance`) :

| | Neuf mesures | Sans les passes en profondeur |
| --- | --- | --- |
| Score de Messi / Neymar | 4,69 / 3,33 | 3,72 / 3,32 |
| Devant Neymar après rééchantillonnage | 99 % | 79 % |
| Pondérations gagnées | 98 % | 87 % |
| p du test calibré | 0,29 | 0,58 |

Fallait-il retirer cette mesure ? Non : la passe qui casse une défense est bien un talent, et retirer après coup la mesure qui avantage
un joueur est aussi arbitraire que de l'ajouter. Mais l'ampleur de l'écart dépend d'elle, et le lecteur doit le savoir. Le score principal est donc
inchangé, et sa fragilité est affichée à côté.

**Équipe.** Quatre angles, aucun suffisant seul : coéquipiers dans les mêmes matchs, sélection nationale, Barça sans
lui, part de la production de l'équipe. Le troisième ne repose que sur 5 matchs. Pour la Coupe du monde, on vérifie
que la baisse ne vient pas du petit nombre de matchs, en tirant des séries aussi courtes dans ses matchs de Liga
(`analyse.series_courtes`) : 1,6 % et 0,1 % sont aussi faibles.

**Durée.** Projection de chaque saison sur l'échelle de 2015/16. Hypothèse invérifiable ici : un niveau général stable.
Chaque saison a son intervalle : sur treize saisons au-dessus de Neymar 2015/16, six ont un intervalle à 95 % entièrement au-dessus,
et 2020/21 seulement à 63 %.

**Finition.** Simulation tir par tir. La première version concluait à +146 buts tous dus à Messi. Le contrôle sur ses
coéquipiers (buts / xG de 1,22) et ses adversaires (0,96) a montré que le modèle se trompe sur le Barça en général. La version
publiée donne les deux chiffres. La simulation traite le facteur correctif comme connu. Il est estimé sur
833 buts : intervalle à 95 % de 1,13 à 1,30 en supposant des buts de Poisson, loin du 1,55 qui effacerait l'excès.

## 5. Ce qui contredit la thèse

Publié au même titre que le reste :

* 3ᵉ et 4ᵉ en Coupe du monde ;
* 2ᵉ par ballon touché, 3ᵉ en part de la production de l'équipe ;
* une avance divisée par trois quand on retire une mesure sur neuf ;
* 8ᵉ seulement sur l'axe « marquer » en 2015/16 ;
* un Barça qui, sur cinq matchs, ne souffre pas de son absence.

## 6. Ce que la méthode ne permet pas

Classer des joueurs d'époques différentes ; juger le jeu défensif ; séparer complètement le joueur de son équipe ; dire ce
que Messi aurait fait ailleurs. Les saisons 2004/05 à 2007/08 sont plus incertaines que les suivantes parce que Messi y a peu
joué ; un seul de ses matchs, en 2007/08, manque à la source.

## La seconde saison

Le [protocole](protocole.md) a été publié avant tout calcul de score, de rang ou de classement sur 2017/18. Aucune des quatre hypothèses n'y est
confirmée. La méthode, les calibrages, les écarts au protocole et tous les tableaux sont dans
[l'article](../article/manuscript.md) et son [supplément](../article/supplement.md).
