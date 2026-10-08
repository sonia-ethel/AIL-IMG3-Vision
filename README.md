# VisionLab — starter

Ce dossier vous fait démarrer en dix minutes. Il ne contient ni pipeline ni modèle : la démarche est le travail attendu.

## Installation

```bash
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

Figez les versions que vous utilisez réellement (`pip freeze > requirements.lock`) : c'est une des conditions de la reproductibilité de votre dossier.

## Premier contact avec les images

```bash
python3 prise_en_main.py
```

Le script lit `dataset/annotations.csv`, vérifie les fichiers, mesure la luminosité par caméra, croise caméras et classes, cherche les doublons et écrit `planche_contact.png` (huit images par classe, boîtes dessinées). Regardez la planche et lisez la sortie en entier avant d'écrire une ligne de prétraitement, puis reportez vos constats dans la carte de données (`gabarits/image-dataset-card.md`, fournie avec le sujet).

La description du jeu est dans `dataset/description-dataset.md`. Elle dit ce que le jeu est censé contenir, pas ce qu'il contient.

## Ce qu'on attend de votre organisation

Notebook ou scripts, à votre convenance, à trois conditions :

- une commande documentée rejoue tout de bout en bout, de la lecture des annotations aux prédictions ;
- les graines aléatoires sont fixées et visibles ;
- les splits sont posés **avant** tout prétraitement appris sur les données, et ne bougent plus.

Une arborescence qui fonctionne bien :

```
visionlab/
├── data/            # le jeu fourni, jamais modifié à la main
├── notebooks/       # inspection, une trace par étape
├── src/             # nettoyage des annotations, prétraitements, features, modèle, évaluation
├── outputs/         # planches avant/après, métriques, planches d'erreurs, predictions.csv
├── requirements.txt
└── README.md        # commandes de lancement, décisions, limites
```

## Le fichier de prédictions

Les images de `dataset/a_scorer/` n'ont pas d'annotation. Vous produisez `outputs/predictions.csv` avec les colonnes `image` et `classe`, une ligne par fichier. Ce fichier fait partie du dossier de preuves : c'est sur lui qu'on vérifie que votre pipeline tient sur des images qu'il n'a jamais vues.
