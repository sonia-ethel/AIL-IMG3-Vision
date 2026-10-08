# Carte de dataset image : VisionLab

Décrit le jeu d'images tel que vous l'avez reçu, puis tel que vous l'avez préparé. En vision, ce document compte davantage encore qu'en tabulaire : la plupart des mauvaises surprises viennent de la donnée, pas du modèle.

## Origine et périmètre

| | |
| --- | --- |
| Source | |
| Nombre d'images annotées | |
| Nombre d'images à classer | |
| Format et résolution | |
| Conditions de prise de vue connues | |

## Classes

| Classe | Effectif | Part du total | Ce qu'elle recouvre visuellement |
| --- | --- | --- | --- |
| | | | |

Un déséquilibre entre classes n'est pas un défaut à corriger d'office : c'est la réalité d'une ligne de production où la plupart des pièces sont conformes. Dites comment vous en tenez compte.

## Sources de variation

Ce qui change d'une image à l'autre sans que le défaut change : éclairage, angle, distance, capteur, lot de production. En vision, une variation systématique corrélée à la classe est l'équivalent d'une fuite de données.

| Facteur | Comment il varie | Corrélé à une classe ? | Ce que vous en faites |
| --- | --- | --- | --- |
| Caméra | | | |
| | | | |

Vérifiez explicitement le cas de la caméra : si un capteur a photographié majoritairement une classe, votre modèle apprendra le capteur, pas le défaut.

## Qualité des annotations

Les annotations ont été posées par des opérateurs, dans le rythme de la ligne. Elles sont donc imparfaites.

| | |
| --- | --- |
| Images relues par vos soins | |
| Annotations jugées douteuses | |
| Désaccords types observés | |
| Décision prise sur les cas douteux | |

## Préparation appliquée

| Étape | Traitement | Paramètres | Justification |
| --- | --- | --- | --- |
| 1 | | | |

Les augmentations comptent ici : une rotation ou un flip peut être légitime sur une pièce symétrique et absurde sur un défaut orienté.

## Splits

| | Effectif | Répartition des classes | Séparé par |
| --- | --- | --- | --- |
| Entraînement | | | |
| Validation | | | |
| Test | | | |

Attention au regroupement : si plusieurs images viennent de la même pièce ou du même lot, elles doivent rester du même côté du split. Sinon le score est faux.

## Exclusions

Les images écartées, combien, et pourquoi. Une exclusion non documentée est une décision qui disparaît.