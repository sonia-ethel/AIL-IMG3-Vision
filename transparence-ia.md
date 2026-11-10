## Transparence sur l'usage de l'IA — VisionLab

Conformément à la Charte IA de l'ETNA, cette note décrit comment j'ai utilisé un assistant IA pendant le projet, ce qu'il a produit, et ce que j'ai fait et vérifié moi-même.

### Outil utilisé

J'ai travaillé avec l'assistant IA Claude (Anthropic), en dialogue, tout au long du projet. Je ne m'en suis pas servie pour obtenir un résultat clé en main, mais comme d'un binôme : comprendre les notions, écrire du code que je relis, et produire des premiers jets que je corrige.

### Répartition du travail

Ce que l'IA a fait : expliquer les notions, souvent par analogies ; proposer le code de `inspection.py`, `preparation.py` et `vision.py` ; proposer les cellules du notebook ; rédiger les premiers jets des documents (note de cadrage, carte de dataset, guide d'annotation, analyse d'erreurs, note de limites et cette note).

Ce que j'ai fait moi-même : exécuter tout le code, juger les images à l'œil, choisir les descripteurs, prendre les décisions de méthode (métrique, découpage train/test, conservation des étiquettes suspectes, arrêt à 4 descripteurs), repérer les erreurs, et valider ou rejeter chaque proposition.

### Garde-fous que je me suis donnés

Les impressions de l'IA ne sont pas des preuves : avant d'écrire une cellule, je relis le vrai code (par exemple avec `grep`) plutôt que de deviner. Je vérifie à l'œil avant de croire un chiffre : plusieurs lectures visuelles ont confirmé ou corrigé une hypothèse. Les erreurs de l'IA sont corrigées ouvertement : au moins une erreur de code (syntaxe pandas ancienne) et plusieurs hypothèses de l'IA ont été démenties par la mesure.

### Journal des séances

- 08/10 : explication des notions, premier code de `inspection.py` et premiers jets de l'étape 1 proposés par l'IA ; j'ai exécuté, vérifié visuellement les images suspectes, confirmé les 35 corrections et fait la relecture aléatoire.
- 12/10 : relecture de l'étape 1 ; j'ai validé les 3 propositions de méthode et repéré une erreur de l'IA. `preparation.py` et `exclusions.csv` proposés.
- 15/10 : passage au notebook (organisation que j'ai choisie), jugements visuels avant et après par moi, choix du débruitage.
- 29/10 : j'ai choisi les descripteurs et mené les diagnostics décisifs, identifié les 4 étiquettes suspectes et décidé de les conserver. Deux hypothèses de l'IA démenties par la mesure, une confirmée.
- 05/11 matin : séance de compréhension du code (`vision.py`, `inspection.py`, `preparation.py`) ; j'ai lu la matrice de confusion et relié les erreurs aux 4 suspectes ; décision d'arrêter à 4 descripteurs.
- 05/11 après-midi : étape 4 ; code du test, des scores par caméra et par lot, des planches et des prédictions proposé par l'IA, premier jet de l'analyse d'erreurs rédigé par elle ; j'ai exécuté, jugé les planches, confirmé que `img_0987` est ovale (5e suspecte) et que les 9 conformes de la caméra 2 ne montrent pas de rayure, puis commité. Une erreur de code de l'IA corrigée.
- 10/11 : étape 5 ; rédaction de la note de limites à partir de mes propres questions (contrôle d'une seule face, passage en production), puis de cette note de transparence.
