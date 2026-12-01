# VisionLab — Contrôle qualité visuel

Projet ETNA (module AIL-IMG3) : automatiser le tri visuel de pièces industrielles (joints toriques) à partir de photos prises par deux caméras en sortie de ligne, pour qu'un opérateur ne vérifie plus que les cas douteux.

## Démarche

1. **Inspection des données** (`src/inspection.py`, `note-de-cadrage.md`) : vérification des 1020 images annotées, détection de 35 étiquettes contredites par leur boîte, de fichiers manquants, d'images plates et de doublons — exclus avant tout entraînement pour éviter toute fuite de données.
2. **Analyse de biais** : la caméra 2 s'est révélée deux fois plus sombre et plus bruitée que la caméra 1, et portait l'essentiel des défauts "déformé". Un modèle naïf aurait pu confondre ce biais matériel avec un vrai signal de défaut, d'où un prétraitement (normalisation de luminosité/contraste) et une évaluation systématique **par caméra**.
3. **Choix de la tâche** : classification en 5 classes (`ok`, `rayure`, `tache`, `fissure`, `deforme`) plutôt que détection ou segmentation, faute d'annotations fiables au pixel près.
4. **Modélisation** (`src/vision.py`) : pipeline scikit-learn (descripteurs d'image + régression logistique), avec le **F1 macro** comme métrique principale — les classes sont très déséquilibrées (67 % de pièces conformes) — et le **rappel des défauts** comme garde-fou métier, l'erreur la plus coûteuse étant de laisser passer une pièce défectueuse.
5. **Analyse d'erreurs** (`gabarits/visual-error-analysis.md`, `outputs/*.png`) : relecture visuelle systématique des cas d'erreur, pas seulement des chiffres.

## Lancer le projet

```bash
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt

python3 prise_en_main.py                      # premier contact avec les images
jupyter nbconvert --execute visionlab.ipynb   # pipeline complet
```

Résultat livré : `outputs/predictions.csv` (colonnes `image`, `classe`).

## Structure

```
AIL-IMG3/
├── dataset/            # images, annotations et description du jeu
├── decisions/           # corrections d'annotations, exclusions, relecture aléatoire
├── outputs/              # planches de contrôle, prédictions
├── gabarits/             # cartes de dataset, guide d'annotation, analyse d'erreurs
├── src/                  # inspection, préparation, modèle
├── visionlab.ipynb
└── requirements.txt
```

## Outils

Python, OpenCV, Pillow, scikit-learn, pandas, numpy, Jupyter Notebook.

## Transparence sur l'IA

Ce projet a été réalisé avec l'aide d'un assistant IA conversationnel, utilisé pour expliquer des notions et proposer des premiers jets de code (détail complet dans `transparence-ia.md`). Les décisions de méthode (métrique, découpage des données, choix des descripteurs), l'exécution du code et les vérifications visuelles ont été faites par moi.

## 🔗 Perspective Embarqué & Robotique

Le contrôle qualité visuel est l'un des cas d'usage les plus courants de la vision embarquée : une caméra fixée sur une ligne de production ou sur un robot, et un modèle qui doit décider en quelques millisecondes si une pièce est bonne. Ce projet pose des bases utiles avant d'aller vers l'embarqué : traiter une image brute avec OpenCV, repérer un biais matériel (ici, une caméra moins bien éclairée qu'une autre — exactement le type de problème que l'on rencontre avec des caméras embarquées en conditions réelles de lumière variable), et choisir une métrique qui reflète le vrai coût d'une erreur plutôt qu'un score flatteur mais trompeur. La suite logique serait de s'intéresser à des modèles de vision plus légers pour qu'ils puissent tourner directement sur la carte d'un robot ou d'une caméra intelligente, sans dépendre d'un serveur distant.
