# VisionLab — description du jeu d'images

## Le cas

Véloce Composants (fictif) fabrique des joints toriques. En sortie de ligne, chaque pièce passe sur un convoyeur sous l'une des deux caméras de contrôle ; un opérateur qualifie ensuite l'image à l'écran. L'entreprise veut automatiser ce tri : dire si la pièce est bonne et, sinon, quel défaut elle porte, pour que l'opérateur ne regarde plus que les cas douteux.

Vous recevez un extrait de ce contrôle, tel qu'il est sorti de l'outil de qualification. Les images sont synthétiques et ne montrent aucune pièce réelle ; les annotations ont été produites comme le seraient celles d'un opérateur pressé.

| Dossier ou fichier | Contenu |
| --- | --- |
| `images/` | Les images annotées, en JPEG 128 × 128. |
| `annotations.csv` | Une ligne par annotation : classe, boîte englobante, caméra, lot. |
| `a_scorer/` | Des images du même contrôle, **sans annotation** : vous les classerez avec votre pipeline et joindrez le résultat à votre dossier de preuves. |

## Les classes

| Classe | Ce que l'opérateur a voulu dire |
| --- | --- |
| `ok` | Pièce conforme. |
| `rayure` | Trait clair sur l'anneau. |
| `tache` | Dépôt sombre ou clair, en surface. |
| `fissure` | Interruption de l'anneau. |
| `deforme` | Anneau ovalisé. |

## Les colonnes de `annotations.csv`

| Colonne | Description |
| --- | --- |
| `image` | Nom du fichier dans `images/`. |
| `classe` | Classe saisie par l'opérateur. |
| `x_min`, `y_min`, `x_max`, `y_max` | Boîte englobante du défaut, en pixels ; pour une pièce `ok`, boîte de la pièce. |
| `camera` | `cam1` ou `cam2`, la caméra qui a pris l'image. |
| `lot` | Identifiant du lot de production. |

## Ce que vous devez établir vous-même

Cette description dit ce que le jeu est censé contenir. Avant tout prétraitement, votre carte de données doit répondre au moins à ces questions :

- Combien d'images par classe, et qu'en déduisez-vous sur la métrique à retenir ?
- Toutes les lignes du CSV correspondent-elles à un fichier, et toutes les images sont-elles exploitables ?
- Les classes sont-elles écrites de façon homogène ?
- Les deux caméras produisent-elles des images comparables ? Regardez la luminosité, et regardez quelles classes viennent de quelle caméra.
- Les boîtes tombent-elles sur le défaut qu'elles annoncent ? Ouvrez-en une vingtaine au hasard.
- Y a-t-il des images identiques sous deux noms ?
- Quelle colonne n'a aucun rapport avec l'état de la pièce, et que se passe-t-il si un modèle l'utilise quand même ?

## Format des prédictions à joindre

Un fichier `predictions.csv` avec deux colonnes, `image` et `classe`, une ligne par fichier de `a_scorer/`, avec les cinq classes écrites exactement comme ci-dessus.
