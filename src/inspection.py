#!/usr/bin/env python3
"""VisionLab : inspection du dataset (étape 1).

Complète prise_en_main.py sur ce qu'il ne vérifie pas.
Ne modifie aucun fichier du dataset : il constate seulement.
Usage : python3 src/inspection.py
"""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from PIL import Image
import cv2
from PIL import ImageDraw

RACINE = Path(__file__).resolve().parent.parent
DATASET = RACINE / "dataset"
IMAGES = DATASET / "images"
CLASSES_OFFICIELLES = {"ok", "rayure", "tache", "fissure", "deforme"}

ann = pd.read_csv(DATASET / "annotations.csv")

# ---------------------------------------------------------------
# Bloc 1a : normalisation des classes
# ---------------------------------------------------------------
ann["classe_origine"] = ann["classe"]                      # on garde la trace de l'original
ann["classe"] = ann["classe"].str.strip().str.lower()

print("=== Bloc 1a : classes après normalisation ===")
print(ann["classe"].value_counts().to_string())
hors_liste = set(ann["classe"]) - CLASSES_OFFICIELLES
print(f"Classes hors des 5 officielles : {hors_liste if hors_liste else 'aucune'}")
print(f"Lignes dont l'écriture a été corrigée : {(ann['classe'] != ann['classe_origine']).sum()}")

# ---------------------------------------------------------------
# Bloc 1b : correspondance CSV <-> fichiers, dans les deux sens
# ---------------------------------------------------------------
noms_csv = set(ann["image"])
noms_fichiers = {p.name for p in IMAGES.glob("*.jpg")}

csv_sans_fichier = sorted(noms_csv - noms_fichiers)
fichier_sans_csv = sorted(noms_fichiers - noms_csv)

print("\n=== Bloc 1b : correspondance CSV <-> fichiers ===")
print(f"Lignes du CSV sans fichier : {len(csv_sans_fichier)}")
print(f"  {csv_sans_fichier}")
print(f"Fichiers sans ligne dans le CSV : {len(fichier_sans_csv)}")
print(f"  {fichier_sans_csv}")
print("Classes des lignes sans fichier :")
print(ann[ann["image"].isin(csv_sans_fichier)]["classe"].value_counts().to_string())

# ---------------------------------------------------------------
# Bloc 1c : chaque image s'ouvre-t-elle, et à la bonne taille ?
# ---------------------------------------------------------------
illisibles, tailles = [], {}
for nom in sorted(noms_fichiers):
    try:
        with Image.open(IMAGES / nom) as im:
            im.load()                                      # force la lecture complète
            tailles.setdefault((im.size, im.mode), []).append(nom)
    except Exception as e:
        illisibles.append((nom, str(e)))

print("\n=== Bloc 1c : lisibilité et format des images ===")
print(f"Images illisibles : {len(illisibles)} {illisibles if illisibles else ''}")
for (taille, mode), noms in tailles.items():
    print(f"  taille {taille}, mode {mode} : {len(noms)} images")
    
    
# ---------------------------------------------------------------
# Bloc 2 : canaux, images plates, doublons (sur les images présentes)
# ---------------------------------------------------------------
presentes = ann[ann["image"].isin(noms_fichiers)].copy()

canaux_identiques, moyennes, ecarts, empreintes = [], [], [], []
for nom in presentes["image"]:
    a = np.asarray(Image.open(IMAGES / nom).convert("RGB"))
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    canaux_identiques.append(bool((r == g).all() and (g == b).all()))
    gris = a.mean(axis=2)
    moyennes.append(gris.mean())
    ecarts.append(gris.std())
    empreintes.append(hashlib.md5(a.tobytes()).hexdigest())

presentes["canaux_identiques"] = canaux_identiques
presentes["moyenne"] = moyennes
presentes["ecart_type"] = ecarts
presentes["empreinte"] = empreintes

print("\n=== Bloc 2a : les 3 canaux R, G, B sont-ils identiques ? ===")
print(presentes["canaux_identiques"].value_counts().to_string())

print("\n=== Bloc 2b : images plates (écart-type < 2) ===")
plates = presentes[presentes["ecart_type"] < 2]
print(plates[["image", "classe", "camera", "lot", "moyenne", "ecart_type"]].round(1).to_string(index=False))

print("\n=== Bloc 2c : groupes de doublons stricts ===")
groupes = presentes.groupby("empreinte").filter(lambda g: len(g) > 1)
for _, g in groupes.groupby("empreinte"):
    meme_classe = "même classe" if g["classe"].nunique() == 1 else "CLASSES DIFFÉRENTES"
    plate = " (images plates)" if (g["ecart_type"] < 2).all() else ""
    print(f"- {len(g)} images, {meme_classe}{plate}")
    print(g[["image", "classe", "camera", "lot"]].to_string(index=False, header=False))
    

# ---------------------------------------------------------------
# Exclusions décidées aux blocs 1 et 2 (hors lignes sans fichier)
# ---------------------------------------------------------------
exclues = {nom: "image plate" for nom in plates["image"]}
for _, g in groupes.groupby("empreinte"):
    if (g["ecart_type"] < 2).all():
        continue                                    # groupe d'images plates, déjà exclues
    garde = sorted(g["image"])[0]                   # on garde le plus petit numéro
    for nom in g["image"]:
        if nom != garde:
            exclues[nom] = f"copie de {garde}"
print(f"\nImages exclues à ce stade (en plus des {len(csv_sans_fichier)} lignes sans fichier) : {len(exclues)}")

# ---------------------------------------------------------------
# Bloc 3 : les boîtes englobantes
# ---------------------------------------------------------------
travail = presentes[~presentes["image"].isin(exclues)].copy()
travail["largeur"] = travail["x_max"] - travail["x_min"]
travail["hauteur"] = travail["y_max"] - travail["y_min"]
suspects = {}

# 3a : coordonnées impossibles
mauvaises = travail[
    (travail[["x_min", "y_min"]] < 0).any(axis=1)
    | (travail[["x_max", "y_max"]] > 128).any(axis=1)
    | (travail["largeur"] <= 0) | (travail["hauteur"] <= 0)
]
for nom in mauvaises["image"]:
    suspects[nom] = "coordonnées impossibles"
print(f"\n=== Bloc 3a : boîtes aux coordonnées impossibles : {len(mauvaises)} ===")

# 3b : taille de boîte incohérente avec la classe
SEUIL_PIECE = 60                                    # en dessous : boîte de défaut, au-dessus : boîte de pièce
grande = (travail["largeur"] >= SEUIL_PIECE) & (travail["hauteur"] >= SEUIL_PIECE)
classe_piece = travail["classe"].isin(["ok", "fissure", "deforme"])
incoherentes = travail[(classe_piece & ~grande) | (~classe_piece & grande)]
for _, r in incoherentes.iterrows():
    suspects.setdefault(r["image"], f"boîte {r['largeur']}x{r['hauteur']} incohérente avec '{r['classe']}'")
print(f"\n=== Bloc 3b : taille de boîte incohérente avec la classe : {len(incoherentes)} ===")
print(incoherentes[["image", "classe", "largeur", "hauteur", "camera"]].to_string(index=False))

# 3c : pour rayure et tache, le centre de la boîte tombe-t-il sur l'anneau ?
def boite_anneau(nom):
    gris = cv2.imread(str(IMAGES / nom), cv2.IMREAD_GRAYSCALE)
    _, masque = cv2.threshold(gris, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(masque, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    x, y, w, h = cv2.boundingRect(max(contours, key=cv2.contourArea))
    return x, y, x + w, y + h

MARGE = 3
hors_anneau, anneau_rate = [], []
anneaux = {}
for _, r in travail[travail["classe"].isin(["rayure", "tache"])].iterrows():
    ax0, ay0, ax1, ay1 = boite_anneau(r["image"])
    anneaux[r["image"]] = (ax0, ay0, ax1, ay1)
    if ax1 - ax0 > 120:                             # l'anneau n'a pas été isolé du fond
        anneau_rate.append(r["image"])
        continue
    cx, cy = (r["x_min"] + r["x_max"]) / 2, (r["y_min"] + r["y_max"]) / 2
    if not (ax0 - MARGE <= cx <= ax1 + MARGE and ay0 - MARGE <= cy <= ay1 + MARGE):
        hors_anneau.append(r["image"])
        suspects.setdefault(r["image"], f"boîte de '{r['classe']}' hors de l'anneau")
print(f"\n=== Bloc 3c : boîtes de rayure/tache hors de l'anneau : {len(hors_anneau)} ===")
print(f"  {hors_anneau}")
print(f"Anneau non détecté (vérification impossible) : {len(anneau_rate)} {anneau_rate}")

# 3d : planche des cas suspects, pour vérification à l'œil
print(f"\n=== Bloc 3d : total d'images aux boîtes suspectes : {len(suspects)} ===")
noms = sorted(suspects)
colonnes = 8
lignes = max(1, -(-len(noms) // colonnes))
planche = Image.new("RGB", (128 * colonnes, 140 * lignes), (255, 255, 255))
for i, nom in enumerate(noms):
    r = travail[travail["image"] == nom].iloc[0]
    im = Image.open(IMAGES / nom).convert("RGB")
    d = ImageDraw.Draw(im)
    if nom in anneaux:
        d.rectangle(anneaux[nom], outline=(0, 200, 0))
    d.rectangle([r["x_min"], r["y_min"], r["x_max"], r["y_max"]], outline=(255, 80, 0))
    x, y = 128 * (i % colonnes), 140 * (i // colonnes)
    planche.paste(im, (x, y))
    ImageDraw.Draw(planche).text((x + 2, y + 128), f"{nom[4:8]} {r['classe']}", fill=(0, 0, 0))
(RACINE / "outputs").mkdir(exist_ok=True)
planche.save(RACINE / "outputs" / "inspection_boites_suspectes.png")
print("Planche écrite : outputs/inspection_boites_suspectes.png")
for nom in noms:
    print(f"  {nom} : {suspects[nom]}")
    
    