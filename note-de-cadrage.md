# Note de cadrage : VisionLab

## 1. Le besoin métier

Véloce Composants fabrique des joints toriques. En sortie de ligne, chaque pièce passe sous l'une des deux caméras de contrôle, puis un opérateur qualifie l'image à l'écran : pièce conforme, ou défaut (rayure, tache, fissure, déformation).

L'entreprise veut automatiser ce tri pour que l'opérateur **ne regarde plus que les cas douteux**. Le modèle n'a donc pas à remplacer l'opérateur : il doit **trier**, et surtout ne pas laisser passer une pièce défectueuse comme conforme.

## 2. Le cas d'usage vision retenu

| | |
| --- | --- |
| Type de tâche | **Classification d'image**, une classe par image |
| Classes | `ok`, `rayure`, `tache`, `fissure`, `deforme` (5 classes) |
| Entrée | Une image JPEG 128 x 128 en niveaux de gris |
| Sortie | Une classe par image, livrée dans `outputs/predictions.csv` (colonnes `image`, `classe`) |

**Pourquoi la classification, et pas la détection ou la segmentation :**

- le livrable imposé (`predictions.csv` : image, classe) est le format d'une classification ;
- il n'existe aucune annotation au pixel près : la segmentation est impossible ;
- les boîtes englobantes existent, mais elles sont imparfaites (35 étiquettes contredites par leur boîte, au moins 2 boîtes décalées), et le sujet demande une brique « modeste mais mesurée » ;
- la classification prolonge directement la méthode d'AIL-MLN3 (référence simple, protocole stable, résultat rejouable).

Les boîtes ne sont pas abandonnées pour autant : elles servent à **vérifier les étiquettes** (étape 1) et à **mesurer la taille des défauts** pour l'analyse d'erreurs (étape 4).

**Pourquoi 5 classes et pas 2 (conforme / défaut) :** le format de `predictions.csv` exige les 5 classes écrites exactement comme dans la description du jeu.

## 3. Périmètre

**Dans le périmètre :**
- les 995 images annotées retenues après inspection (sur 1 020 lignes d'annotation) ;
- les 250 images de `dataset/a_scorer/` à classer ;
- un pipeline reproductible : préparation, prétraitement, modèle, évaluation, prédictions.

**Hors périmètre :**
- la localisation précise du défaut (détection, segmentation) ;
- les images d'autres caméras ou d'autres conditions de prise de vue que celles du jeu ;
- les pièces portant deux défauts (aucune observée, règle de priorité prévue dans le guide d'annotation).

## 4. Métriques envisagées

Les classes sont fortement déséquilibrées (`ok` = 67 %, `deforme` = 2,6 %) : l'**accuracy** est trompeuse. Un modèle qui répond toujours `ok` atteint 67 % d'accuracy et ne trouve aucun défaut (F1 macro = 0,16, mesuré à l'étape 1).

| Rôle | Métrique | Pourquoi |
| --- | --- | --- |
| Principale (proposition) | **F1 macro** sur les 5 classes | Chaque classe compte autant, une classe rare ignorée fait chuter le score |
| Garde-fou métier | **Rappel des défauts** : part des pièces défectueuses qui ne sont pas classées `ok` | L'erreur la plus coûteuse est une pièce défectueuse expédiée |
| Détail obligatoire | Précision, rappel et F1 **par classe**, et **par caméra** | Une moyenne peut cacher une classe ou une caméra mal reconnue |

Justification par le coût des erreurs : laisser passer un défaut (défaut prédit `ok`) envoie une pièce défectueuse chez le client ; rebuter une pièce saine (`ok` prédit défaut) coûte seulement une vérification par l'opérateur. Confondre deux défauts entre eux est moins grave : la pièce est écartée dans les deux cas.

## 5. Risques identifiés

| Risque | Constat (étape 1) | Ce qu'on prévoit |
| --- | --- | --- |
| **Biais caméra** (risque principal) | cam2 deux fois plus sombre (luminosité médiane 75 contre 133), plus bruitée, et porte 23 des 26 `deforme`. Un simple seuil de luminosité retrouve la caméra de 100 % des images | Normaliser luminosité et contraste, tester un débruitage, et évaluer **par caméra** |
| Annotations fausses | 35 étiquettes contredites par leur boîte et par l'image, corrigées. Relecture aléatoire : 0 erreur de classe sur 20 | Corrections tracées, limite du sondage documentée |
| Classe très rare | 26 `deforme` seulement : environ 4 en test | Split stratifié, prudence dans l'interprétation, effectifs affichés avec chaque score |
| Images inexploitables ou dupliquées | 10 lignes sans fichier, 5 images plates, 10 copies | Exclues avant le split (fuite évitée) |
| Colonne sans rapport avec la pièce | `lot` : aucun lien fiable avec la classe | Jamais utilisée comme entrée du modèle, seulement pour l'analyse par segment |
| Flou | 5 % d'images floues, défauts restant visibles | Images conservées, condition réaliste de production |

## 6. Transparence sur l'usage de l'IA

Un assistant IA (Claude, Anthropic) a été utilisé pour expliquer les notions, proposer le code d'inspection et un premier jet des documents. Chaque constat a été vérifié par l'exécution des scripts et par une relecture visuelle personnelle des images concernées. Les impressions visuelles de l'IA ont été traitées comme des pistes à vérifier, pas comme des preuves.