# Carte de dataset image : VisionLab

Décrit le jeu d'images tel que reçu, puis tel que préparé. Tous les chiffres sont reproduits par `python3 src/inspection.py`.

## Origine et périmètre

| | |
| --- | --- |
| Source | Extrait du contrôle visuel de Véloce Composants (fictif), fourni dans `visionlab-starter.zip`. Images **synthétiques**, aucune pièce réelle, aucune donnée sensible ou identifiante |
| Nombre d'images annotées | 1 020 lignes dans `annotations.csv`, 1 010 fichiers présents, **995 retenues** après inspection |
| Nombre d'images à classer | 250 (`dataset/a_scorer/`) |
| Format et résolution | JPEG 128 x 128. Stockées en RGB, mais les 3 canaux sont identiques sur les 1 010 images : ce sont des images en niveaux de gris |
| Conditions de prise de vue connues | 2 caméras (`cam1`, `cam2`) sur convoyeur, 40 lots de production. Variations observées : luminosité, contraste, bruit, flou, éclairage non uniforme |

## Classes

Effectifs après exclusions et corrections (995 images) :

| Classe | Effectif | Part du total | Ce qu'elle recouvre visuellement |
| --- | --- | --- | --- |
| `ok` | 667 | 67,0 % | Anneau complet, régulier, sans marque |
| `rayure` | 128 | 12,9 % | Trait clair et fin sur l'anneau |
| `tache` | 110 | 11,1 % | Dépôt sombre ou clair, rond, en surface |
| `fissure` | 64 | 6,4 % | Anneau interrompu |
| `deforme` | 26 | 2,6 % | Anneau ovalisé |

Avant normalisation, les classes étaient écrites de 14 façons différentes (`OK`, `Ok`, `FISSURE`, espaces invisibles...). Après passage en minuscules et suppression des espaces, il reste exactement les 5 classes officielles (20 lignes concernées).

**Comment on tient compte du déséquilibre :** on ne fabrique pas d'images pour équilibrer, c'est la réalité d'une ligne de production. On en tient compte par le choix des métriques (F1 macro, rappel des défauts, scores par classe), par un split stratifié, et par la pondération des classes dans le modèle. La classe `deforme` (26 images, environ 4 en test) sera interprétée avec prudence.

## Sources de variation

| Facteur | Comment il varie | Corrélé à une classe ? | Ce que vous en faites |
| --- | --- | --- | --- |
| Caméra | cam2 nettement plus sombre (luminosité médiane 75 contre 133) et moins contrastée (écart-type 26 contre 50). Un seuil de luminosité à 95 retrouve la caméra de **100 %** des images | **Oui** : cam2 porte 23 des 26 `deforme` (1 image sur 14 contre 1 sur 224 pour cam1) | Normalisation de la luminosité et du contraste à l'étape 2, effet mesuré. Évaluation par caméra à l'étape 4. La colonne `camera` n'est jamais donnée au modèle |
| Bruit | cam2 plus granuleuse (score Laplacien relatif médian 1,10 contre 0,45) | Indirectement, via cam2 | Débruitage léger à tester à l'étape 2, en vérifiant qu'il n'efface pas les rayures fines |
| Flou | 5 % d'images nettement floues, plus souvent sur cam1 (41 sur 50) | Non : répartition par classe identique à celle du jeu complet | Images conservées, les défauts y restent visibles |
| Lot | 40 lots de 16 à 35 images, chacun mélangeant les deux caméras. Part de défauts de 15 % à 57 %, écart compatible avec le hasard vu la taille des lots | Non : les 26 `deforme` sont répartis sur 22 lots, 2 au maximum par lot | Jamais utilisé comme entrée du modèle, seulement pour l'analyse par segment |
| Éclairage non uniforme | Un côté de l'image plus sombre que l'autre sur certaines images | Non mesuré | Observé à l'œil, non traité à ce stade |

Images à classer : même mélange de caméras que l'entraînement (environ 34 % ressemblent à cam2, contre 32 %), aucune image plate, aucune copie d'une image d'entraînement.

**Limite de mesure :** la variance du Laplacien détecte bien le flou (score bas), mais un score élevé traduit souvent du bruit plutôt qu'une bonne netteté. Vérifié visuellement sur `outputs/inspection_nettete.png`.

## Qualité des annotations

| | |
| --- | --- |
| Images relues par vos soins | 36 images signalées par les contrôles de boîtes (relecture complète), plus 20 images tirées au hasard parmi les autres (graine 42) |
| Annotations jugées douteuses | 35 étiquettes fausses, 2 boîtes imprécises avec une classe juste (`img_0985`, `img_0440`) |
| Désaccords types observés | 15 pièces `ok` dont la petite boîte entoure un défaut visible (10 rayures, 5 taches) ; 20 pièces `rayure` ou `tache` dont la boîte entoure toute la pièce, sans défaut visible (en réalité `ok`). Dans les deux cas, la boîte disait vrai et l'étiquette était fausse |
| Décision prise sur les cas douteux | Les 35 étiquettes sont **corrigées**, l'annotation d'origine est conservée dans `decisions/corrections_annotations.csv`. Les boîtes imprécises sont notées sans correction (sans effet sur une classification) |

Relecture aléatoire : 20 classes justes sur 20. Ce résultat reste compatible avec un taux d'erreur résiduel allant jusqu'à environ 15 %, vu la petite taille de l'échantillon. Les erreurs qui ne sont pas trahies par leur boîte ne peuvent pas être détectées par nos contrôles automatiques.

## Préparation appliquée

À compléter à l'étape 2.

| Étape | Traitement | Paramètres | Justification |
| --- | --- | --- | --- |
| 1 | Normalisation des noms de classe | minuscules, espaces retirés | 14 écritures pour 5 classes |
| 2 | Exclusions | voir section Exclusions | Images inexploitables ou dupliquées |
| 3 | Corrections d'étiquettes | `decisions/corrections_annotations.csv` | 35 étiquettes contredites par la boîte et par l'image |

Les augmentations comptent ici : une rotation ou un flip peut être légitime sur une pièce symétrique et absurde sur un défaut orienté.

## Splits

À compléter à l'étape 3.

| | Effectif | Répartition des classes | Séparé par |
| --- | --- | --- | --- |
| Entraînement | | | |
| Validation | | | |
| Test | | | |

Les doublons sont exclus **avant** le split, ce qui évite qu'une même image se retrouve des deux côtés. Le lot n'étant pas lié à la classe, un split par lot n'est pas indispensable ; le split sera stratifié par classe pour garantir des `deforme` dans chaque partie.

## Exclusions

25 images écartées sur 1 020 lignes :

| Motif | Nombre | Images | Justification |
| --- | --- | --- | --- |
| Ligne sans fichier image | 10 | `img_9241`, `img_9272`, `img_9379`, `img_9659`, `img_9662`, `img_9697`, `img_9707`, `img_9764`, `img_9945`, `img_9983` | Aucune image à exploiter. Numérotation hors de la plage des vraies images |
| Image plate | 5 | `img_0750`, `img_0126`, `img_0190`, `img_0511` (blanches), `img_0797` (noire) | Aucun joint visible, étiquette impossible (`ok` ou `rayure` sur une image unie) |
| Copie d'une autre image | 10 | `img_1001` à `img_1010` | Copies exactes au pixel près d'images déjà présentes, avec la même classe, la même caméra et le même lot. On garde l'original pour éviter qu'une image et sa copie se retrouvent de part et d'autre du split |