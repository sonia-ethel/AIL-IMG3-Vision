# Dossier de preuves : VisionLab

Le rapport qui rassemble tout, écrit pour un lecteur qui n'a pas suivi votre travail et doit décider s'il croit vos résultats. Court et dense : chaque affirmation adossée à une preuve.

## Le besoin, en langage métier

Ce que Véloce Composants cherche à automatiser, et ce qui se passe aujourd'hui sans modèle. Trois à cinq lignes.

## La tâche, en langage vision

| | |
| --- | --- |
| Type de tâche | classification / détection / segmentation |
| Classes | |
| Métrique principale | |
| Pourquoi cette métrique | |

Justifiez la métrique par le coût des erreurs, pas par l'usage : sur une ligne de production, laisser passer un défaut et rebuter une pièce saine n'ont pas le même prix.

## Ce que dit le dataset

Renvoi vers votre carte de dataset, plus les deux ou trois faits qui ont pesé sur vos choix : déséquilibre, biais caméra, annotations douteuses.

## Ce que vous avez essayé

| Approche | Prétraitement | Score principal | Retenue ? |
| --- | --- | --- | --- |
| Baseline | | | |
| | | | |

Une baseline en vision peut être très simple : seuillage, taille de la zone détectée, classe majoritaire. Elle sert à mesurer ce que l'apprentissage apporte réellement.

## Résultats

| Classe | Précision | Rappel | Effectif test |
| --- | --- | --- | --- |
| | | | |

Le score global masque toujours les classes rares. Donnez le détail.

## Où le modèle se trompe

Les deux ou trois constats les plus importants de votre analyse d'erreurs, avec les images qui les illustrent.

## Prédictions livrées

| | |
| --- | --- |
| Fichier | `predictions.csv` |
| Colonnes | `image`, `classe` |
| Nombre de lignes | |

Vérifiez que le fichier couvre toutes les images à classer et qu'aucune classe n'est vide ou inventée.

## Reproduire l'ensemble

Arborescence du rendu et commandes, dans l'ordre, depuis un dépôt propre.

```

```

## Limites et conditions d'usage

Ce que ce modèle ne sait pas faire, et ce qu'il faudrait pour l'installer réellement en sortie de ligne.

## Transparence sur l'usage de l'IA

Outils utilisés, à quelles étapes, ce que vous avez vérifié vous-même. Voir la [Charte IA - ETNA](https://pedagit.etna.io/meta/chartes-ia-etna).