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

RACINE = Path(__file__).resolve().parent.parent
IMAGES = RACINE / "dataset" / "images"
TAILLE = 32  # image réduite à 32 x 32 pour le modèle-outil
CLASSES = ["ok", "rayure", "tache", "fissure", "deforme"]


# ---------------------------------------------------------------
# Prétraitements
# ---------------------------------------------------------------
def charger_gris(nom, dossier=IMAGES):
    """Charge une image en niveaux de gris (128 x 128, valeurs 0 à 255)."""
    with Image.open(dossier / nom) as img:
        return np.asarray(img.convert("L"), dtype=np.float32)


def normaliser(img):
    """Ramène chaque image à moyenne 0 et écart-type 1, avec ses PROPRES chiffres."""
    return (img - img.mean()) / (img.std() + 1e-6)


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

def debruiter(img, sigma):
    """Lissage gaussien : chaque pixel devient une moyenne pondérée de ses voisins.
    sigma = force du lissage (0 = aucun lissage)."""
    if sigma == 0:
        return img
    return cv2.GaussianBlur(img, (0, 0), sigmaX=sigma)


def niveau_grain(img):
    """Thermomètre du bruit : on retire à l'image sa version lissée par un filtre
    médian 3 x 3 ; ce qui reste, c'est le grain. On en mesure l'écart-type."""
    img = img.astype(np.float32)
    return float(np.std(img - cv2.medianBlur(img, 3)))
