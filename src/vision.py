"""Boîte à outils VisionLab.

Ce fichier ne contient que des fonctions : il ne lance aucun calcul.
Le notebook les importe et les appelle.
Une seule version de chaque prétraitement, utilisée partout
(entraînement, validation, et plus tard les images à classer).
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

"""Ici je mets mes reglages de base"""
RACINE = Path(__file__).resolve().parent.parent   #l’adresse du projet et du dossier des photos
IMAGES = RACINE / "dataset" / "images"      # la même chose ici
TAILLE = 32  # image réduite à 32 x 32 pour le modèle-outil, je dois creuser pour savoir pourquoi
CLASSES = ["ok", "rayure", "tache", "fissure", "deforme"]


# ---------------------------------------------------------------
# Prétraitements
# ---------------------------------------------------------------
"""ici c'est pour etudier toutes les images en gris parce que 
garder les couleurs ne nous servirait à rien, c'est l'inspection qui l'a montré
en plus ça facilite, on aura un nombre par pixel au lieu de 3 (RGB)"""
def charger_gris(nom, dossier=IMAGES):
    """Charge une image en niveaux de gris (128 x 128, valeurs 0 à 255)."""
    with Image.open(dossier / nom) as img:
        return np.asarray(img.convert("L"), dtype=np.float32)

"""ici c'est pour ramener toutes les photos à une luminausité et contraste standar
la camera 2 est plus sombre et c'est pour éviter que le modele ne reconnaisse la camera au lieu du defaut"""
def normaliser(img):
    """Ramène chaque image à moyenne 0 et écart-type 1, avec ses PROPRES chiffres."""
    return (img - img.mean()) / (img.std() + 1e-6)


"""c'est pour avoir le bon format que le model outil va utiliser pour travailler
et je me demande comment les pixel sont alors aligne apres, dans quel ordre..."""
def vers_vecteur(img):
    """Réduit l'image à 32 x 32 puis la 'déplie' en une ligne de 1 024 nombres."""
    petite = cv2.resize(img, (TAILLE, TAILLE), interpolation=cv2.INTER_AREA)
    return petite.ravel() / 255.0


# ---------------------------------------------------------------
# Mesures
# ---------------------------------------------------------------
def modele_outil():
    """Le modèle-outil de l'étape 2 : standardisation + régression logistique équilibrée."""
    return make_pipeline(
        StandardScaler(),
        LogisticRegression(class_weight="balanced", max_iter=2000),
    )


def evaluer(X, y, plis, creer_modele=modele_outil):
    """Validation croisée sur les 5 plis.
    creer_modele : fonction qui fabrique un modèle neuf (par défaut le modèle-outil)."""
    f1_macro, rappel_defauts, f1_classes = [], [], []
    for p in range(1, 6):
        entr, val = plis != p, plis == p
        modele = creer_modele()
        modele.fit(X[entr], y[entr])
        pred = modele.predict(X[val])
        f1_macro.append(f1_score(y[val], pred, average="macro", zero_division=0))
        defaut = y[val] != "ok"
        rappel_defauts.append((pred[defaut] != "ok").mean())
        f1_classes.append(f1_score(y[val], pred, average=None, labels=CLASSES, zero_division=0))
    return {
        "f1_macro": (np.mean(f1_macro), np.std(f1_macro)),
        "rappel_defauts": (np.mean(rappel_defauts), np.std(rappel_defauts)),
        "f1_par_classe": dict(zip(CLASSES, np.mean(f1_classes, axis=0))),
    }


def devine_camera(X, cameras, plis):
    """Thermomètre : peut-on retrouver la caméra à partir des pixels ?
    Exactitude équilibrée : 0,5 = hasard, 1 = devine toujours."""
    scores = []
    for p in range(1, 6):
        entr, val = plis != p, plis == p
        modele = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
        modele.fit(X[entr], cameras[entr])
        scores.append(balanced_accuracy_score(cameras[val], modele.predict(X[val])))
    return np.mean(scores)


def afficher(titre, res, duree):
    """Affiche un résultat d'evaluer() de façon lisible."""
    m, s = res["f1_macro"]
    r, rs = res["rappel_defauts"]
    print(f"\n{titre}  ({duree:.1f} s)")
    print(f"  F1 macro          : {m:.3f} (écart-type {s:.3f})")
    print(f"  Rappel des défauts: {r:.3f} (écart-type {rs:.3f})")
    print("  F1 par classe     : " + ", ".join(
        f"{c} {v:.2f}" for c, v in res["f1_par_classe"].items()))

"""c'est pour faire un petit traitement et lisser les photos vue que les images
de la camera 2 sont généralement plus sombre"""
def debruiter(img, sigma):
    """Lissage gaussien : chaque pixel devient une moyenne pondérée de ses voisins.
    sigma = force du lissage (0 = aucun lissage)."""
    if sigma == 0:
        return img
    return cv2.GaussianBlur(img, (0, 0), sigmaX=sigma)

"""juste pour vérifier que le debruitage a été fait"""
def niveau_grain(img):
    """Thermomètre du bruit : on retire à l'image sa version lissée par un filtre
    médian 3 x 3 ; ce qui reste, c'est le grain. On en mesure l'écart-type."""
    img = img.astype(np.float32)
    return float(np.std(img - cv2.medianBlur(img, 3)))


# ---------------------------------------------------------------
# Descripteurs (étape 3), calculés sur l'image prétraitée en 128 x 128
# ---------------------------------------------------------------
def masque_anneau(img, taille_fond=41):
    """Isole l'anneau, plus sombre que le fond, même dans l'ombre.
    img : image grise débruitée, AVANT normalisation (valeurs 0 à 255).
    1. Estime le fond : pour chaque pixel, la luminosité de la zone claire autour
       de lui (fermeture morphologique assez large pour effacer l'anneau).
    2. Divise l'image par ce fond : l'ombre retire un pourcentage de lumière,
       la division l'annule (fond ≈ 1, anneau ≈ 0,5, à l'ombre comme en lumière).
    3. Seuillage d'Otsu, puis on garde la plus grande zone.
    Renvoie un masque : True = pixel de l'anneau."""
    img = img.astype(np.float32)
    noyau = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (taille_fond, taille_fond))
    fond = cv2.morphologyEx(img, cv2.MORPH_CLOSE, noyau)
    rapport = img / (fond + 1e-6)
    obscurite = np.clip((1 - rapport) * 255, 0, 255).astype(np.uint8)  # anneau = grandes valeurs
    _, masque = cv2.threshold(obscurite, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    n, etiquettes, stats, _ = cv2.connectedComponentsWithStats(masque)
    if n <= 1:
        return masque > 0
    plus_grande = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    return etiquettes == plus_grande


def allongement(masque):
    """Descripteur de forme : étalement le plus petit / étalement le plus grand
    des pixels de l'anneau. Environ 1 = rond, moins de 1 = ovale."""
    ys, xs = np.nonzero(masque)
    valeurs = np.linalg.eigvalsh(np.cov(np.vstack([xs, ys])))  # rangées en ordre croissant
    return float(np.sqrt(valeurs[0] / valeurs[1]))


def enveloppe(masque):
    """L'élastique : enveloppe convexe du masque, remplie.
    Passe par-dessus les morsures et les coupures, garde la forme générale."""
    contours, _ = cv2.findContours(
        masque.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
    )
    points = np.vstack(contours)
    plein = np.zeros(masque.shape, dtype=np.uint8)
    cv2.drawContours(plein, [cv2.convexHull(points)], -1, 1, thickness=-1)
    return plein > 0


def allongement_anneau(img):
    """Descripteur 1 complet : masque de l'anneau, élastique, puis allongement."""
    return allongement(enveloppe(masque_anneau(img)))


def derouler(masque):
    """Déroule l'anneau autour de son centre, comme un bracelet ouvert posé à plat.
    Ligne = un degré (360 lignes), colonne = distance au centre (0 à 64 pixels)."""
    ys, xs = np.nonzero(enveloppe(masque))
    centre = (float(xs.mean()), float(ys.mean()))
    polaire = cv2.warpPolar(
        masque.astype(np.uint8), (64, 360), centre, 64,
        cv2.WARP_POLAR_LINEAR + cv2.INTER_NEAREST,
    )
    return polaire > 0


def continuite(masque):
    """Descripteur 2 : épaisseur d'anneau la plus faible sur le tour, divisée par
    l'épaisseur habituelle (médiane). Environ 1 = continu, proche de 0 = coupé."""
    epaisseur = derouler(masque).sum(axis=1)  # une épaisseur par degré
    habituelle = np.median(epaisseur)
    if habituelle == 0:
        return 0.0
    return float(epaisseur.min() / habituelle)


def rapport_au_fond(img, taille_trait=7, taille_fond=41):
    """Image divisée par son fond estimé (fond ≈ 1, anneau ≈ 0,5).
    Pour estimer le fond, on efface d'abord les traits clairs plus fins que
    taille_trait (ouverture), puis l'anneau sombre (fermeture) : ainsi, un trait
    clair n'est pas confondu avec le fond, et peut dépasser 1."""
    img = img.astype(np.float32)
    petit = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (taille_trait, taille_trait))
    grand = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (taille_fond, taille_fond))
    fond = cv2.morphologyEx(cv2.morphologyEx(img, cv2.MORPH_OPEN, petit), cv2.MORPH_CLOSE, grand)
    return img / (fond + 1e-6)


def zone_anneau(masque, taille=15):
    """La zone où l'anneau devrait être : le masque avec ses coupures et morsures
    rebouchées, puis légèrement rétréci pour éviter les bords flous."""
    noyau = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (taille, taille))
    zone = cv2.morphologyEx(masque.astype(np.uint8), cv2.MORPH_CLOSE, noyau)
    zone = cv2.erode(zone, np.ones((3, 3), np.uint8), iterations=2)
    return zone > 0


def eclat(img):
    """Descripteur 3 : luminosité des pixels les plus clairs de la zone de l'anneau,
    en rapport au fond. Fissure ≈ 1 (on voit le fond), rayure > 1 (trait plus clair)."""
    zone = zone_anneau(masque_anneau(img))
    if not zone.any():
        return 0.0
    return float(np.percentile(rapport_au_fond(img)[zone], 99.5))


def sombreur(img):
    """Descripteur 4 : de combien les pixels les plus sombres de la zone de l'anneau
    sont plus sombres que sa couleur habituelle (médiane), en rapport au fond.
    Environ 0 = anneau uniforme, grand = zone nettement plus sombre (tache sombre)."""
    zone = zone_anneau(masque_anneau(img))
    if not zone.any():
        return 0.0
    valeurs = rapport_au_fond(img)[zone]
    return float(np.median(valeurs) - np.percentile(valeurs, 1))
