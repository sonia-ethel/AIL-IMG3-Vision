# Analyse d'erreurs visuelles : VisionLab

En vision, l'analyse d'erreurs se fait en **regardant les images**. Un tableau de scores ne dit pas pourquoi le modèle confond une rayure et une trace d'huile ; les images, si.

Toutes les analyses ci-dessous portent sur le **test scellé** (150 images, pli 0), évalué **une seule fois** avec le modèle figé (4 descripteurs faits main + régression logistique, entraîné sur les 845 images de validation croisée). Résultat global : **F1 macro 0,847**, **rappel des défauts 0,980** (49 défauts signalés sur 50). Rappel en validation croisée : F1 macro 0,875 (écart-type 0,027).

Planches complètes : `outputs/planche_echecs_test.png` (les 18 erreurs) et `outputs/planche_reussites_test.png` (réussites par classe et par caméra, tirées au hasard avec la graine 42).

## Matrice de confusion

Test, 150 images (lignes = classe réelle, colonnes = classe prédite).

| Réel \ Prédit | Conforme | Rayure | Tache | Fissure | Déformation |
| --- | --- | --- | --- | --- | --- |
| Conforme (100) | 90 | 9 | 0 | 0 | 1 |
| Rayure (19) | 1 | 16 | 1 | 1 | 0 |
| Tache (17) | 0 | 5 | 12 | 0 | 0 |
| Fissure (10) | 0 | 0 | 0 | 10 | 0 |
| Déformation (4) | 0 | 0 | 0 | 0 | 4 |

F1 par classe : conforme 0,94 ; rayure 0,65 ; tache 0,80 ; fissure 0,95 ; déformation 0,89.

Prudence : le test ne contient que 10 fissures et 4 déformations. Une seule erreur sur ces classes fait varier fortement leur score ; elles se lisent en nombre de pièces (10 sur 10, 4 sur 4) plutôt qu'en pourcentage.

## Les confusions qui comptent

Toutes les confusions ne se valent pas. Confondre deux types de défauts est ennuyeux ; laisser passer une pièce défectueuse pour conforme est un incident qualité.

| Confusion | Effectif | Conséquence sur la ligne | Gravité |
| --- | --- | --- | --- |
| Défaut → Conforme | 1 (une rayure fine, `img_0065`) | pièce défectueuse expédiée sans être vue par l'opérateur | **Élevée** (mais c'est une rayure, défaut peu grave dans notre échelle) |
| Conforme → Défaut | 10 (9 → rayure, 1 → déformation), **tous cam2** | pièce saine envoyée à l'opérateur pour vérification : temps perdu, pas de risque qualité | Faible |
| Défaut → autre défaut | 7 (5 tache → rayure, 1 rayure → fissure, 1 rayure → tache) | pièce bien écartée et vue par l'opérateur, mais motif de rejet faux | Faible |

Aucune fissure ni déformation (les défauts les plus graves) n'est ratée ou confondue.

## Galerie d'erreurs

Sept erreurs choisies pour représenter les quatre causes identifiées sur la planche d'échecs.

### Erreur 1 : étiquette probablement fausse

| | |
| --- | --- |
| Fichier | `img_0987.jpg` (cam2) |
| Prédit / réel | Déformation / Conforme |
| Ce que l'image montre | Un anneau nettement ovale et penché, contrairement aux anneaux conformes voisins, bien ronds. |
| Hypothèse d'explication | Le modèle a probablement raison et l'étiquette est fausse : même situation que `img_0726` à l'étape 3. Ajoutée aux étiquettes suspectes, **laissée inchangée et comptée comme erreur** (choix fait à l'étape 3, pour ne pas avantager le modèle). |

### Erreur 2 : fausse alerte due à l'éclairage de la cam2

| | |
| --- | --- |
| Fichier | `img_0228.jpg` (cam2) |
| Prédit / réel | Rayure / Conforme |
| Ce que l'image montre | Aucune rayure visible ; fond avec un fort dégradé de lumière et du grain. |
| Hypothèse d'explication | L'éclairage inégal crée des zones plus claires sur l'anneau, que le descripteur d'éclat prend pour le trait clair d'une rayure. |

### Erreur 3 : fausse alerte due à l'éclairage de la cam2

| | |
| --- | --- |
| Fichier | `img_0648.jpg` (cam2) |
| Prédit / réel | Rayure / Conforme |
| Ce que l'image montre | Anneau propre, haut de l'image assombri, grain fort. |
| Hypothèse d'explication | Même cause que l'erreur 2. Les 9 fausses alertes « rayure » du test viennent toutes de la cam2, aucune de la cam1. |

### Erreur 4 : le seul défaut raté

| | |
| --- | --- |
| Fichier | `img_0065.jpg` (cam1) |
| Prédit / réel | Conforme / Rayure |
| Ce que l'image montre | Rayure très fine et peu contrastée, en bas à droite de l'anneau. |
| Hypothèse d'explication | Le défaut ne fait que quelques pixels de large et se distingue peu de l'anneau : son éclat reste dans la plage des pièces conformes. |

### Erreur 5 : rayure prise pour une fissure

| | |
| --- | --- |
| Fichier | `img_0682.jpg` (cam1) |
| Prédit / réel | Fissure / Rayure |
| Ce que l'image montre | Trait clair qui traverse toute la largeur de l'anneau. |
| Hypothèse d'explication | Le trait coupe l'anneau d'un bord à l'autre : le descripteur de continuité le voit comme une coupure. L'erreur va dans le sens de la prudence (gravité surestimée). |

### Erreur 6 : rayure en bord d'anneau

| | |
| --- | --- |
| Fichier | `img_0131.jpg` (cam2) |
| Prédit / réel | Tache / Rayure |
| Ce que l'image montre | Rayure claire sur le bord extérieur de l'anneau. |
| Hypothèse d'explication | Au bord de l'anneau, le masque et la zone mesurée sont moins précis : le trait est mal mesuré. |

### Erreur 7 : tache claire prise pour une rayure

| | |
| --- | --- |
| Fichier | `img_0247.jpg` (cam1) |
| Prédit / réel | Rayure / Tache |
| Ce que l'image montre | Tache **claire** (blanche) sur l'anneau. |
| Hypothèse d'explication | Le sombreur ne détecte que les taches sombres. Pour une tache claire, seul l'éclat réagit, et c'est le descripteur de la rayure. Les 5 taches ratées sont toutes claires ; les taches réussies de la planche de réussites sont toutes sombres. |

## Performance par facteur de variation

| Facteur | Modalité | Effectif | Score (F1 macro) | Écart au global |
| --- | --- | --- | --- | --- |
| Caméra | cam1 | 101 | 0,913 (36 défauts signalés sur 37, 0 fausse alerte) | +0,066 |
| Caméra | cam2 | 49 | 0,734 (13 défauts signalés sur 13, 10 fausses alertes) | -0,113 |
| Lot | 39 lots (1 à 11 images chacun) | 150 | trop peu d'images par lot pour un F1 fiable | erreurs éparpillées : au plus 3 par lot (L106), pas de lot à problème |
| Taille du défaut | non mesuré | | | |

Lecture : l'écart entre caméras est net. Le modèle n'a pas « appris le capteur » au point de rater des défauts (aucun défaut raté sous la cam2), mais il **sur-alerte sous la cam2** : environ 1 pièce conforme sur 4 y est signalée à tort. Le biais caméra ne met pas la qualité en danger, il coûte du temps à l'opérateur.

Limite : la cam1 ne contient qu'une seule déformation dans le test (reconnue). On ne peut donc pas prouver que le modèle reconnaît une déformation indépendamment de la caméra, puisque 91 % des déformations du dataset viennent de la cam2.

Taille du défaut : non mesurée faute de temps. Les erreurs 4 et 6 suggèrent que les défauts fins ou en bord d'anneau sont plus difficiles, sans que ce soit chiffré.

## Ce que l'analyse a changé

**Rien dans le modèle, volontairement.** Le test scellé n'est ouvert qu'une fois : modifier les descripteurs après avoir vu ses erreurs, puis le remesurer, transformerait le test en exercice et rendrait son score optimiste.

Ce que l'analyse a changé :
- une 5e étiquette suspecte documentée (`img_0987`), conservée et comptée comme erreur ;
- des pistes d'amélioration identifiées, non appliquées : un 5e descripteur qui distingue un point clair (tache) d'un trait clair (rayure) ; une correction de l'éclairage inégal de la cam2 avant le calcul de l'éclat ; côté atelier, un meilleur éclairage de la cam2.

Pendant l'étape 3 (sur la validation croisée, avant d'ouvrir le test), l'analyse visuelle avait déjà changé les descripteurs : ombre de la cam2 qui piégeait le seuillage d'Otsu, distinction fissure (fond visible) et rayure (trait clair).

## Conditions d'échec

Je ne recommanderais pas d'utiliser ce modèle en l'état :
- **sans opérateur** : il est conçu pour trier les pièces à revoir, pas pour décider seul ;
- **sur des taches claires**, systématiquement confondues avec des rayures ;
- **sur des rayures très fines ou peu contrastées**, seul type de défaut qui a échappé au modèle ;
- **sous une caméra mal éclairée** comme la cam2 si le temps de l'opérateur est compté : environ 1 pièce conforme sur 4 y est signalée à tort ;
- **sur une nouvelle caméra, un nouvel éclairage ou un autre type de pièce** : les descripteurs ont été conçus sur ces images-là et n'ont jamais été testés ailleurs ;
- **pour reconnaître des déformations sous la cam1** : trop peu d'exemples pour le prouver.