## Note de limites — VisionLab

Cette note recense ce que ma brique de contrôle visuel ne garantit pas. Chaque limite est décrite avec sa preuve dans mes données quand elle existe, et la piste qui permettrait de la lever dans un vrai déploiement.

### 1. La brique certifie une vue, pas une pièce

Chaque image du jeu est une seule prise de vue d'un joint. Rien, dans les données fournies, ne relie deux images à la même pièce physique. Mon pipeline juge donc une pièce à partir d'une seule face. Un défaut situé sur la face non photographiée (une fissure au dos, par exemple) n'apparaît sur aucune image et échappe au contrôle, qu'il s'agisse de l'opérateur qui a annoté ou de mon modèle.

Cette limite ne fausse pas mon évaluation : l'étiquette d'une image décrit ce qui est visible sur cette image, et mon score mesure si le modèle classe correctement cette vue. Elle marque la frontière entre « classer une vue » et « certifier qu'une pièce entière est sans défaut ».

Correction en production : plusieurs prises de vue par pièce (dessus, dessous, voire la tranche), chacune passée dans le même pipeline, la pièce déclarée défaut dès qu'une vue en montre un (combinaison par un OU).

### 2. Un modèle hors-ligne, validé en conditions maîtrisées

Ma brique classe des images déjà prises, cadrées sur la pièce, issues de l'une des deux caméras du jeu. Elle n'a jamais été confrontée à un flux caméra en direct. Deux obstacles séparent mon résultat d'une mise en production. D'abord la robustesse : mes descripteurs ont été réglés sur ces images précises, et une nouvelle caméra, un autre éclairage ou un cadrage différent peuvent dégrader le résultat (le biais caméra ci-dessous le montre déjà à l'intérieur même de mon jeu). Ensuite l'intégration : ma sortie est une classe écrite dans un fichier, pas un signal qui déclenche une capture ou pilote un aiguillage vers la bonne sortie. Ce n'est pas une question de vitesse (environ 27 ms par pièce, suffisant pour une ligne).

Correction en production : réétalonner et réévaluer la brique sur des images de la caméra réelle avant tout déploiement, puis construire la couche d'intégration (déclenchement, découpe de la pièce dans la scène, commande du tri), hors du périmètre de ce module.

### 3. Biais caméra : sur-alerte sous la caméra 2

Sur le test, la caméra 1 ne produit aucune fausse alerte (0 sur 101 images), tandis que la caméra 2 en produit 10 sur 49 images, soit environ une pièce conforme sur quatre signalée à tort (9 classées rayure, 1 deforme). La caméra 2 est plus sombre et moins contrastée, et mes descripteurs prennent ses zones claires pour des rayures. Point important : la caméra 2 ne fait rater aucun défaut (13 détectés sur 13). Le biais joue donc dans le sens prudent, trop d'alertes et aucun défaut manqué, mais il alourdit le travail de revue de l'opérateur.

Correction : égaliser l'éclairage des deux caméras à la prise de vue, ou appliquer une correction d'exposition propre à la caméra 2 en amont du pipeline, puis re-mesurer les fausses alertes.

### 4. Les taches claires sont mal reconnues

Mon descripteur de tache (la « sombreur ») mesure la présence de zones plus sombres que l'anneau. Il est donc aveugle aux taches claires : sur le test, 5 taches claires ont été classées rayure. C'est une limite de conception assumée du descripteur, pas une erreur d'étiquetage.

Correction : ajouter un descripteur symétrique qui repère les taches plus claires que l'anneau, ou mesurer l'écart de luminosité dans les deux sens.

### 5. Trop peu de pièces déformées sous la caméra 1

Le jeu ne contient quasiment que des deforme sous la caméra 2 (une seule sous la caméra 1). Je ne peux donc pas prouver que le modèle reconnaît une déformation indépendamment de la caméra : il pourrait s'appuyer en partie sur des indices propres à la caméra 2. Le score de cette classe est à prendre avec prudence.

Correction : collecter des pièces déformées sous les deux caméras pour tester la classe à conditions d'éclairage égales.

### 6. Des descripteurs faits main, conçus sur ce jeu précis

Mes 4 descripteurs ont été imaginés en regardant ces images. Ils capturent bien les défauts de ce jeu, mais rien ne garantit qu'ils tiennent sur des joints d'un autre diamètre, d'une autre matière ou d'une autre usine. C'est le revers de l'approche faite main, choisie ici pour sa lisibilité et son faible besoin en données.

Correction : réévaluer les descripteurs sur un lot issu d'une autre production avant d'étendre l'usage ; si la variété des défauts augmente, envisager un modèle appris plutôt que des descripteurs fixes.

### 7. Les étiquettes suspectes ont été conservées

En travaillant, j'ai repéré 5 images dont l'étiquette d'origine semble fausse (4 en validation croisée, plus img_0987 sur le test). J'ai choisi de ne pas les corriger et de les compter comme des erreurs du modèle. Ce choix est honnête (il n'avantage pas artificiellement mes descripteurs), mais il tire légèrement mon score vers le bas : une partie de mes « erreurs » sont en réalité des désaccords avec une étiquette probablement fausse.

Correction : faire trancher ces cas par un opérateur qualité, puis re-mesurer sur un jeu d'étiquettes consolidé.