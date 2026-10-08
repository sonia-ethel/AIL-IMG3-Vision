# Analyse d'erreurs visuelles : VisionLab

En vision, l'analyse d'erreurs se fait en **regardant les images**. Un tableau de scores ne dit pas pourquoi le modèle confond une rayure et une trace d'huile ; les images, si.

## Matrice de confusion

| Réel \ Prédit | Conforme | Rayure | Tache | Fissure | Déformation |
| --- | --- | --- | --- | --- | --- |
| Conforme | | | | | |
| Rayure | | | | | |
| Tache | | | | | |
| Fissure | | | | | |
| Déformation | | | | | |

## Les confusions qui comptent

Toutes les confusions ne se valent pas. Confondre deux types de défauts est ennuyeux ; laisser passer une pièce défectueuse pour conforme est un incident qualité.

| Confusion | Effectif | Conséquence sur la ligne | Gravité |
| --- | --- | --- | --- |
| Défaut → Conforme | | pièce défectueuse expédiée | |
| Conforme → Défaut | | pièce saine rebutée | |
| | | | |

## Galerie d'erreurs

Cinq à huit images mal classées, choisies pour être représentatives et non anecdotiques. Pour chacune : l'image, la prédiction, la vérité, et votre hypothèse.

### Erreur 1

| | |
| --- | --- |
| Fichier | |
| Prédit / réel | |
| Ce que l'image montre | |
| Hypothèse d'explication | |

Les hypothèses utiles sont visuelles : « le défaut fait moins de dix pixels de large », « la pièce est en bord de cadre », « l'éclairage crée une ombre qui ressemble à une fissure », « toutes ces images viennent de la caméra 2 ».

## Performance par facteur de variation

| Facteur | Modalité | Effectif | Score | Écart au global |
| --- | --- | --- | --- | --- |
| Caméra | | | | |
| Lot | | | | |
| Taille du défaut | | | | |

Un écart net entre caméras signale que le modèle a appris le capteur. C'est le piège classique de ce jeu de données.

## Ce que l'analyse a changé

Ce que vous avez modifié après ces observations et l'effet mesuré. Si rien n'a changé, dites pourquoi.

## Conditions d'échec

En une liste franche : les situations dans lesquelles vous ne recommanderiez pas d'utiliser ce modèle en l'état.