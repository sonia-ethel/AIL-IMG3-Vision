"""Étape 2 : mesurer l'effet de chaque prétraitement, un par un.

Le modèle-outil (régression logistique) ne change jamais :
seul le prétraitement change d'un essai à l'autre.
Le test (pli 0) n'est jamais chargé ici.
"""
from pathlib import Path
import time

import cv2
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


RACINE = Path(__file__).resolve().parent.parent
IMAGES = RACINE / "dataset" / "images"
TAILLE = 32  # image réduite à 32 x 32 pour le modèle-outil
CLASSES = ["ok", "rayure", "tache", "fissure", "deforme"]


def charger_gris(nom):
    """Charge une image en niveaux de gris (128 x 128, valeurs 0 à 255)."""
    with Image.open(IMAGES / nom) as img:
        return np.asarray(img.convert("L"), dtype=np.float32)


def vers_vecteur(img):
    """Réduit l'image à 32 x 32 puis la 'déplie' en une ligne de 1 024 nombres."""
    petite = cv2.resize(img, (TAILLE, TAILLE), interpolation=cv2.INTER_AREA)
    return petite.ravel() / 255.0


def evaluer(X, y, plis):
    """Validation croisée sur les 5 plis avec le modèle-outil, toujours le même."""
    f1_macro, rappel_defauts, f1_classes = [], [], []
    for p in range(1, 6):
        entr, val = plis != p, plis == p
        modele = make_pipeline(
            StandardScaler(),
            LogisticRegression(class_weight="balanced", max_iter=2000),
        )
        modele.fit(X[entr], y[entr])
        pred = modele.predict(X[val])
        f1_macro.append(f1_score(y[val], pred, average="macro"))
        defaut = y[val] != "ok"
        rappel_defauts.append((pred[defaut] != "ok").mean())
        f1_classes.append(f1_score(y[val], pred, average=None, labels=CLASSES))
    return {
        "f1_macro": (np.mean(f1_macro), np.std(f1_macro)),
        "rappel_defauts": (np.mean(rappel_defauts), np.std(rappel_defauts)),
        "f1_par_classe": dict(zip(CLASSES, np.mean(f1_classes, axis=0))),
    }


def afficher(titre, res, duree):
    m, s = res["f1_macro"]
    r, rs = res["rappel_defauts"]
    print(f"\n{titre}  ({duree:.1f} s)")
    print(f"  F1 macro          : {m:.3f} (écart-type {s:.3f})")
    print(f"  Rappel des défauts: {r:.3f} (écart-type {rs:.3f})")
    print("  F1 par classe     : " + ", ".join(
        f"{c} {v:.2f}" for c, v in res["f1_par_classe"].items()))


# ---------------------------------------------------------------
# Chargement : uniquement la partie validation croisée (845 images)
# ---------------------------------------------------------------
splits = pd.read_csv(RACINE / "splits" / "splits.csv")
cv_df = splits[splits["partie"] == "validation_croisee"].reset_index(drop=True)
y = cv_df["classe"].to_numpy()
plis = cv_df["pli"].to_numpy()
print("Images chargées (sans le test) :", len(cv_df))

# ---------------------------------------------------------------
# Bloc 1a : passage en gris, avec son indicateur
# ---------------------------------------------------------------
ecart_max = 0
for nom in cv_df["image"]:
    with Image.open(IMAGES / nom) as img:
        rouge = np.asarray(img.convert("RGB"), dtype=np.int16)[:, :, 0]
        gris = np.asarray(img.convert("L"), dtype=np.int16)
    ecart_max = max(ecart_max, int(np.abs(gris - rouge).max()))
print(f"Écart max entre image grise et canal rouge : {ecart_max} (sur 255)")

images = [charger_gris(nom) for nom in cv_df["image"]]

# ---------------------------------------------------------------
# Bloc 1b : mesure de référence, sans aucun filtre
# ---------------------------------------------------------------
debut = time.time()
X_ref = np.stack([vers_vecteur(img) for img in images])
res_ref = evaluer(X_ref, y, plis)
afficher("Référence (gris seul, sans filtre)", res_ref, time.time() - debut)

# ---------------------------------------------------------------
# Bloc 2 : normalisation luminosité / contraste (biais caméra)
# ---------------------------------------------------------------
def normaliser(img):
    """Ramène chaque image à moyenne 0 et écart-type 1, avec ses PROPRES chiffres."""
    return (img - img.mean()) / (img.std() + 1e-6)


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


cameras = cv_df["camera"].to_numpy()
images_norm = [normaliser(img) for img in images]
X_norm = np.stack([vers_vecteur(img) for img in images_norm])

# 2a. Le thermomètre
print("\nPeut-on deviner la caméra à partir des pixels ? (0,5 = hasard, 1 = toujours)")
print(f"  avant normalisation : {devine_camera(X_ref, cameras, plis):.3f}")
print(f"  après normalisation : {devine_camera(X_norm, cameras, plis):.3f}")

# 2b. Le bilan de santé : score du modèle-outil
debut = time.time()
res_norm = evaluer(X_norm, y, plis)
afficher("Normalisation luminosité / contraste", res_norm, time.time() - debut)

