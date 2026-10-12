# Guide d'annotation : VisionLab

Les règles appliquées pour décider de la classe d'une image, lors de la vérification des annotations d'origine.

## Classes et critères

| Classe | Critère visuel | Seuil de décision | Exemple de référence |
| --- | --- | --- | --- |
| `ok` (conforme) | Anneau complet, régulier, sans trait ni dépôt | Aucune marque visible à l'œil sur l'anneau, même en zoomant | `img_0056` |
| `rayure` | Trait clair, fin et allongé sur l'anneau | Un trait visible, quelle que soit sa longueur | `img_0158` |
| `tache` | Dépôt rond, sombre ou clair, en surface | Un point visiblement plus sombre ou plus clair que l'anneau | `img_0973`, `img_0826` |
| `fissure` | Anneau interrompu : une entaille coupe l'anneau | L'anneau n'est plus continu | `img_0535` |
| `deforme` | Anneau ovalisé, nettement plus large que haut (ou l'inverse) | Ovalisation visible à l'œil. Indice chiffré : les boîtes `deforme` mesurent en moyenne 87 x 69 px, contre environ 87 x 86 px pour une pièce ronde, Seuil précis (rapport hauteur / largeur) à fixer à l’étape 4, lors de l’analyse d’erreurs. | À choisir à l'étape 2 |

**Règle générale :** la classe et la boîte se jugent **séparément**. La classe est ce que le modèle apprend : une erreur de classe se corrige. Une boîte imprécise avec une classe juste est notée, sans correction, puisque la tâche est une classification.

Cette règle est née d'un désaccord réel lors de la relecture aléatoire : un premier passage jugeait l'ensemble classe + boîte, l'autre seulement la classe, et les deux lectures ont abouti à des conclusions différentes sur 3 images. Fixer la règle a résolu le désaccord.

## Cas limites

| Situation | Décision retenue | Pourquoi |
| --- | --- | --- |
| Deux défauts sur la même pièce | Le défaut le plus grave l'emporte : `fissure` > `deforme` > `rayure` > `tache` | Une fissure compromet l'étanchéité du joint, une déformation son montage, une rayure ou une tache seulement sa surface. Aucun cas observé dans le jeu |
| Défaut à la limite du seuil | En cas de doute réel, on retient le défaut plutôt que `ok` | Laisser passer un défaut coûte plus cher qu'une vérification par l'opérateur |
| Image floue ou mal cadrée | Conservée si le défaut (ou l'absence de défaut) reste lisible | Les 50 images les plus floues ont été vérifiées : les défauts y restent visibles. Le flou est une condition réaliste de production |
| Image unie (toute blanche ou toute noire) | Exclue | Aucune pièce visible, aucune classe possible |
| Boîte décalée, classe juste | Classe conservée, boîte notée comme imprécise | Sans effet sur une classification |
| Fissure ou déformation avec boîte de pièce entière | Normal | Convention du jeu : ces défauts concernent l'anneau entier |

## Annotations d'origine que vous avez corrigées

35 étiquettes corrigées. Liste complète, avec l'annotation d'origine, dans `decisions/corrections_annotations.csv`.

| Images | Annotation d'origine | Annotation retenue | Justification |
| --- | --- | --- | --- |
| `img_0065`, `0260`, `0357`, `0411`, `0848`, `0860`, `0872`, `0895`, `0930`, `0952` | `ok` | `rayure` | Boîte petite (taille d'un défaut) et trait clair visible dans la boîte |
| `img_0032`, `0060`, `0251`, `0875`, `0918` | `ok` | `tache` | Boîte petite et dépôt visible dans la boîte |
| `img_0034`, `0136`, `0148`, `0196`, `0484`, `0546`, `0548`, `0702`, `0773`, `0943` | `rayure` | `ok` | Boîte de pièce entière et aucun défaut visible |
| `img_0079`, `0140`, `0193`, `0222`, `0267`, `0434`, `0467`, `0646`, `0799`, `0962` | `tache` | `ok` | Boîte de pièce entière et aucun défaut visible |

Méthode de repérage : une boîte de plus de 60 px de côté correspond à une pièce entière, une boîte plus petite à un défaut local (seuil choisi d'après les tailles observées : environ 85 px pour une pièce, environ 20 px pour un défaut). Les 35 images où la taille de la boîte contredisait la classe ont été affichées sur `outputs/inspection_boites_suspectes.png` et vérifiées une par une à l'œil.

## Contrôle de cohérence

| | |
| --- | --- |
| Méthode | Double passage sur un échantillon aléatoire : une première relecture, puis une seconde quelques jours plus tard sans consulter la première |
| Échantillon contrôlé | 20 images tirées au hasard (graine 42) parmi les images non corrigées, consignées dans `decisions/relecture_aleatoire.csv` |
| Taux de désaccord observé | Premier passage : 0 classe fausse sur 20. Second passage : à faire |
| Ce que vous en concluez | À compléter après le second passage |