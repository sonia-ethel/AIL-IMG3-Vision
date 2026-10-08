# Journal de prétraitement : VisionLab

Ce que vous faites subir aux images avant qu'elles atteignent le modèle, dans l'ordre, avec l'effet mesuré. Un pipeline de prétraitement se juge sur des chiffres, pas sur une intuition esthétique.

## Pipeline retenu

| Ordre | Opération | Paramètres | Appliqué à |
| --- | --- | --- | --- |
| 1 | | | entraînement / inférence / les deux |

Une opération appliquée à l'entraînement mais pas à l'inférence est un bug silencieux : il ne se voit qu'en production. Vérifiez chaque ligne.

## Ce que chaque étape apporte

Pour les opérations qui ne vont pas de soi, mesurez plutôt que de supposer.

| Opération | Score sans | Score avec | Conservée ? |
| --- | --- | --- | --- |
| | | | |

## Avant / après

Deux ou trois exemples visuels, pris dans des classes différentes, avec l'image d'origine et l'image transformée. Commentez ce que la transformation a fait apparaître ou effacé.

### Exemple 1

| | |
| --- | --- |
| Image | |
| Classe | |
| Ce que la transformation change | |

## Augmentations

| Augmentation | Amplitude | Pourquoi elle est légitime ici |
| --- | --- | --- |
| | | |

Justifiez du point de vue du défaut, pas du modèle : une rotation est acceptable si un défaut peut réellement apparaître dans n'importe quelle orientation sur la pièce.

## Coût

| | |
| --- | --- |
| Temps de prétraitement par image | |
| Compatible avec un contrôle en sortie de ligne ? | |

## Reproduire ce pipeline

```

```