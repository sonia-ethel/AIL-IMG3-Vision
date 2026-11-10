# Dossier de preuves : VisionLab

Le rapport qui rassemble tout, écrit pour un lecteur qui n'a pas suivi mon travail et doit décider s'il croit mes résultats. Court et dense : chaque affirmation adossée à une preuve.

## Le besoin, en langage métier

Véloce Composants fabrique des joints toriques et contrôle aujourd'hui leur aspect à l'œil, pièce par pièce, en sortie de ligne. Ce contrôle manuel est lent et inégal d'un opérateur à l'autre. L'entreprise veut un premier tri automatique qui signale les pièces douteuses, pour que l'opérateur ne regarde plus que celles-là au lieu de toutes.

## La tâche, en langage vision

| | |
| --- | --- |
| Type de tâche | Classification |
| Classes | ok, rayure, tache, fissure, deforme (5 classes) |
| Métrique principale | F1 macro, avec le rappel des défauts comme garde-fou |
| Pourquoi cette métrique | Les classes sont très déséquilibrées (ok domine). Le F1 macro pèse chaque classe à poids égal, donc une classe rare mal reconnue ne peut pas se cacher derrière le score global. Le rappel des défauts est surveillé en plus, parce que laisser passer un défaut coûte plus cher que rebuter à tort une pièce saine. |

## Ce que dit le dataset

Détail complet dans la carte de dataset (`gabarits/image-dataset-card.md`) et le guide d'annotation. Trois faits ont pesé sur mes choix :

- **Déséquilibre fort** : sur 995 images retenues, ok 667, rayure 128, tache 110, fissure 64, deforme seulement 26.
- **Biais caméra** : la caméra 2 est plus sombre, deux fois plus granuleuse, porte 91 % des pièces déformées, et sa seule luminosité permet de retrouver la caméra d'origine de 100 % des images.
- **Annotations imparfaites** : 35 étiquettes contredites par leur boîte englobante ont été corrigées à l'étape 1, et 5 étiquettes encore suspectes ont été conservées et documentées (`decisions/`).

## Ce que vous avez essayé

| Approche | Prétraitement | Score principal (F1 macro) | Retenue ? |
| --- | --- | --- | --- |
| Baseline (toujours « ok ») | gris | 0,161 (rappel défauts 0) | Non, sert de référence |
| Modèle-outil (pixels bruts 32 x 32) | gris, débruitage, normalisation | 0,345 | Non, montre le gain du prétraitement seul |
| **Descripteurs faits main (4)** | gris, débruitage, sans normalisation, 128 x 128 | **0,875 (validation croisée)** | **Oui** |

La baseline « toujours ok » mesure ce qu'un modèle qui ne regarde rien obtiendrait déjà grâce au déséquilibre. Le modèle-outil sur pixels bruts sert de second repère. Les 4 descripteurs faits main (allongement de l'anneau, continuité, éclat, sombreur) ont été choisis plutôt qu'un CNN pour leur lisibilité et leur faible besoin en données.

## Résultats

Mesure sur le **test scellé de 150 images, ouvert une seule fois après avoir figé le modèle** (entraîné sur les 845 autres).

| Classe | Précision | Rappel | Effectif test |
| --- | --- | --- | --- |
| ok | 0,99 | 0,90 | 100 |
| rayure | 0,53 | 0,84 | 19 |
| tache | 0,92 | 0,71 | 17 |
| fissure | 0,91 | 1,00 | 10 |
| deforme | 0,80 | 1,00 | 4 |

**F1 macro : 0,847** (contre 0,875 en validation croisée, baisse faible et attendue). **Rappel des défauts : 0,980**, soit 49 défauts détectés sur 50. La baseline sur ce même test donne 0,160 : l'écart mesure ce que le modèle apporte vraiment.

Le détail par classe montre que la fragilité est la classe rayure (précision 0,53) : le modèle crie « rayure » trop souvent. Les défauts graves (fissure, deforme) sont tous retrouvés.

## Où le modèle se trompe

Analyse complète dans `gabarits/visual-error-analysis.md`, illustrée par `outputs/planche_echecs_test.png` et `outputs/planche_reussites_test.png`. Trois constats dominent :

- **Toutes les fausses alertes viennent de la caméra 2** (10 sur 10 ; la caméra 1 n'en produit aucune). Son éclairage sombre fait prendre des zones claires pour des rayures. Mais la caméra 2 ne fait rater aucun défaut : le biais va dans le sens prudent, trop d'alertes plutôt qu'un défaut manqué.
- **Les taches claires sont classées rayure** (5 cas) : le descripteur de tache ne détecte que les taches plus sombres que l'anneau.
- **La frontière ok / rayure est la principale confusion**, et une des erreurs (`img_0987`) est en fait une étiquette probablement fausse, repérée et documentée, pas une faute du modèle.

## Prédictions livrées

| | |
| --- | --- |
| Fichier | `outputs/predictions.csv` |
| Colonnes | `image`, `classe` |
| Nombre de lignes | 250 |

Le fichier couvre les 250 images de `dataset/a_scorer/`. Répartition : ok 168, rayure 38, tache 25, fissure 15, deforme 4. Les proportions sont proches de celles du dataset, avec un léger surplus de rayures cohérent avec les fausses alertes observées. Aucune classe vide ni inventée : ce sont les 5 classes du jeu.

## Reproduire l'ensemble

Arborescence du rendu :

```
AIL-IMG3/
├── dataset/              # jeu fourni, jamais modifié
├── decisions/            # exclusions, corrections, étiquettes suspectes
├── splits/splits.csv     # découpage figé (test scellé + 5 plis stratifiés, graine 42)
├── src/
│   ├── vision.py         # boîte à outils : prétraitements et descripteurs
│   ├── inspection.py     # inspection de l'étape 1
│   └── preparation.py    # applique les décisions et produit splits.csv
├── visionlab.ipynb       # le rapport exécutable, parties 0 à 5
├── outputs/              # les deux planches et predictions.csv
└── requirements.txt, requirements.lock
```

Commandes, dans l'ordre, depuis un dépôt propre :

```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python src/preparation.py
jupyter nbconvert --to notebook --execute --inplace visionlab.ipynb
```

`preparation.py` reconstruit `splits.csv` à partir du dataset et des décisions ; le notebook rejoue tout le pipeline (prétraitements, descripteurs, validation croisée, test scellé, planches, `predictions.csv`) en une dizaine de minutes.

## Limites et conditions d'usage

Détail dans `note-de-limites.md`. Les plus importantes : le modèle **certifie une vue, pas une pièce** (un défaut sur la face non photographiée échappe au contrôle) ; il **sur-alerte sous la caméra 2** ; il **rate les taches claires** ; la classe deforme n'est presque vue que sous une seule caméra, donc son score est à prendre avec prudence ; les descripteurs ont été **conçus sur ce jeu précis** et doivent être réévalués sur une autre production avant d'étendre l'usage. Enfin, la brique classe des images déjà prises : la passer en production demande de la réétalonner sur la caméra réelle et de construire l'intégration au tri physique, hors périmètre de ce module.

## Transparence sur l'usage de l'IA

Détail dans `transparence-ia.md`. J'ai travaillé avec l'assistant IA Claude (Anthropic) comme un binôme : il a expliqué les notions, proposé le code et les premiers jets des documents ; j'ai exécuté, jugé les images à l'œil, pris les décisions de méthode, repéré et corrigé ses erreurs, et validé chaque proposition. Voir la [Charte IA - ETNA](https://pedagit.etna.io/meta/chartes-ia-etna).