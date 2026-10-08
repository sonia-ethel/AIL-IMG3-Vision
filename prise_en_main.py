#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VisionLab — prise en main du jeu d'images.

Charge les annotations, vérifie qu'elles pointent vers des fichiers, mesure
la luminosité par caméra, compte les classes et produit une planche-contact
par classe (`planche_contact.png`). Il ne corrige rien et n'entraîne rien :
c'est le point de départ de votre carte de données, pas un livrable.

Usage : python3 prise_en_main.py [chemin du dossier dataset]
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

DOSSIER = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "dataset"
IMAGES = DOSSIER / "images"

ann = pd.read_csv(DOSSIER / "annotations.csv")
print(f"annotations.csv : {len(ann)} lignes, {ann['image'].nunique()} noms d'image distincts")
print(f"images/         : {len(list(IMAGES.glob('*.jpg')))} fichiers ; a_scorer/ : {len(list((DOSSIER / 'a_scorer').glob('*.jpg')))} fichiers")

print("\n=== Classes telles qu'écrites dans le CSV ===")
print(ann["classe"].value_counts(dropna=False).to_string())

manquants = ann[~ann["image"].map(lambda n: (IMAGES / n).exists())]
print(f"\n=== Lignes dont le fichier n'existe pas : {len(manquants)} ===")
print(manquants["image"].head().to_string(index=False) if len(manquants) else "aucune")

print("\n=== Luminosité moyenne par caméra (sur les fichiers présents) ===")
lum, empreintes = [], {}
for _, r in ann[~ann.index.isin(manquants.index)].iterrows():
    im = Image.open(IMAGES / r["image"]).convert("L")
    a = np.asarray(im, dtype=np.float32)
    lum.append({"camera": r["camera"], "classe": r["classe"].strip().lower(), "moyenne": a.mean(), "ecart_type": a.std()})
    empreintes.setdefault(im.tobytes(), []).append(r["image"])
lum = pd.DataFrame(lum)
print(lum.groupby("camera")[["moyenne", "ecart_type"]].mean().round(1).to_string())

print("\n=== Répartition caméra × classe ===")
print(pd.crosstab(lum["classe"], lum["camera"]).to_string())

plates = lum[lum["ecart_type"] < 2]
print(f"\n=== Images sans aucun contraste (écart-type < 2) : {len(plates)} ===")

doublons = [v for v in empreintes.values() if len(v) > 1]
print(f"\n=== Images strictement identiques sous plusieurs noms : {len(doublons)} groupes ===")
for g in doublons[:5]:
    print("  ", ", ".join(g))

print("\n=== Boîtes englobantes ===")
ann["largeur"] = ann["x_max"] - ann["x_min"]
ann["hauteur"] = ann["y_max"] - ann["y_min"]
print(ann.groupby(ann["classe"].str.strip().str.lower())[["largeur", "hauteur"]].describe().round(0).to_string())

# Planche-contact : jusqu'à 8 images par classe, boîte dessinée.
from PIL import ImageDraw
classes = sorted(lum["classe"].unique())
planche = Image.new("RGB", (128 * 8, 128 * len(classes)), (255, 255, 255))
for j, c in enumerate(classes):
    sel = ann[ann["classe"].str.strip().str.lower() == c]
    sel = sel[sel["image"].map(lambda n: (IMAGES / n).exists())].head(8)
    for i, (_, r) in enumerate(sel.iterrows()):
        im = Image.open(IMAGES / r["image"]).convert("RGB")
        ImageDraw.Draw(im).rectangle([r["x_min"], r["y_min"], r["x_max"], r["y_max"]], outline=(255, 80, 0))
        planche.paste(im, (128 * i, 128 * j))
planche.save("planche_contact.png")
print(f"\nplanche_contact.png écrite ({len(classes)} lignes, une par classe, boîtes en orange). Regardez-la avant toute chose.")
print("Prochaine étape : remplir la carte de données (gabarits/image-dataset-card.md) à partir de ce que vous venez de lire et de voir.")
