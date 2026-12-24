# Journal des décisions

## 24 décembre 2026

| Décision | Raison |
| --- | --- |
| Figer le commit de StatsBomb | la source est un dépôt Git : autant profiter d'une version exacte |
| Retirer la Bundesliga | 34 matchs sur 306, vus en comptant les calendriers et non en lisant la documentation |
| Exclure les coups de pied arrêtés de la création | sinon on récompense celui qui tire les corners |
| Estimer la queue sans Messi | l'inclure reviendrait à lui demander de prouver sa propre normalité |
| Donner deux chiffres de finition | les coéquipiers dépassent aussi leurs xG, de 22 % |
| Garder les résultats défavorables dans le résumé | Coupe du monde, ballon touché et part d'équipe changent la conclusion |

**Erreurs commises, et comment elles ont été vues**

* « Cinq championnats complets » : hypothèse fausse, repérée parce que le total de matchs (2 165) était trop faible.
* Le contrôle de complétude comptait les clubs à domicile seulement. Un calendrier amputé des matchs à domicile d'un club passait
  pour complet. Repéré par un test qui fabrique l'anomalie.
* Excès de finition attribué d'abord entièrement à Messi, avant la comparaison avec ses coéquipiers.
* « Le choix des critères ne fait pas le résultat » : trop fort. Une relecture indépendante a retiré les mesures une à une ; la passe en
  profondeur fait 74 % de l'avance. Le retrait de familles entières masquait cette dépendance.
* Score présenté en « écarts-types » alors que c'est une moyenne d'écarts-types, de dispersion 0,69.
* Baisse en Coupe du monde attribuée au petit nombre de matchs, sans le tester. Le test dit le contraire.
* Saisons 2004-2008 décrites comme « incomplètes à la source » : il ne manque qu'un match. Messi jouait peu, c'est tout.
