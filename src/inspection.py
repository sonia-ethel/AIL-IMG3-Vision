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
from sklearn.metrics import accuracy_score, f1_score

RACINE = Path(__file__).resolve().parent.parent
DATASET = RACINE / "dataset"
IMAGES = DATASET / "images"
CLASSES_OFFICIELLES = {"ok", "rayure", "tache", "fissure", "deforme"}

ann = pd.read_csv(DATASET / "annotations.csv")

# ---------------------------------------------------------------
# Bloc 1a : normalisation des classes
# ---------------------------------------------------------------
"""ici je remet les noms de classe au propre, les espaces, 
majuscules, tout en gardant l'original"""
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
"""pour vérifier qu'une ligne dans annotation.csv existe bien parmi les images
et vice versa"""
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

"""c'est cette partie qui justifie la fonction charger_gris du fichier vision.py
si les 3 canaux son identiques alors la couleur n'apport rien
on calcule aussi l'écart-type pour trouver les images plates
on fait aussi l'empreinte à partir de chaque pixel de chaque image, d'ou la detcetion des images doubles."""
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
    

# ---------------------------------------------------------------
# Application des corrections décidées (decisions/corrections_annotations.csv)
# ---------------------------------------------------------------
corr = pd.read_csv(RACINE / "decisions" / "corrections_annotations.csv")
travail = travail.merge(corr[["image", "classe_retenue"]], on="image", how="left")
travail["classe_finale"] = travail["classe_retenue"].fillna(travail["classe"])

print("\n=== Effectifs après exclusions et corrections ===")
print(f"Images retenues : {len(travail)}  (corrections appliquées : {travail['classe_retenue'].notna().sum()})")
eff = travail["classe_finale"].value_counts()
print(pd.DataFrame({"effectif": eff, "part_%": (100 * eff / eff.sum()).round(1)}).to_string())
print("\nRépartition caméra x classe (après corrections) :")
print(pd.crosstab(travail["classe_finale"], travail["camera"]).to_string())

# ---------------------------------------------------------------
# Bloc 4 : la colonne lot
# ---------------------------------------------------------------
print("\n=== Bloc 4a : les lots ===")
taille_lots = travail["lot"].value_counts()
print(f"Nombre de lots : {len(taille_lots)}")
print(f"Images par lot : min {taille_lots.min()}, médiane {taille_lots.median():.0f}, max {taille_lots.max()}")

cams_par_lot = travail.groupby("lot")["camera"].nunique()
print(f"Lots photographiés par une seule caméra : {(cams_par_lot == 1).sum()} sur {len(cams_par_lot)}")

print("\n=== Bloc 4b : part de défauts par lot ===")
par_lot = (travail.assign(defaut=travail["classe_finale"] != "ok")
           .groupby("lot")["defaut"].agg(images="size", part_defauts="mean")
           .sort_values("part_defauts", ascending=False))
par_lot["part_defauts"] = (100 * par_lot["part_defauts"]).round(0)
print("Les 5 lots avec le plus de défauts (%) :")
print(par_lot.head(5).to_string())
print("Les 5 lots avec le moins de défauts (%) :")
print(par_lot.tail(5).to_string())
print(f"Part de défauts sur l'ensemble : {100 * (travail['classe_finale'] != 'ok').mean():.0f} %")
print("\nLots des images 'deforme' :")
print(travail[travail["classe_finale"] == "deforme"]["lot"].value_counts().to_string())

print("\n=== Bloc 4c : peut-on deviner la classe SANS regarder l'image ? ===")
def deviner_par(colonne):
    """Pour chaque image : classe majoritaire des AUTRES images partageant la même valeur."""
    preds = []
    for idx, r in travail.iterrows():
        autres = travail[(travail[colonne] == r[colonne]) & (travail.index != idx)]
        preds.append(autres["classe_finale"].mode().iloc[0] if len(autres) else "ok")
    return preds

vrai = travail["classe_finale"]
strategies = {
    "toujours 'ok'": ["ok"] * len(travail),
    "d'après le lot": deviner_par("lot"),
    "d'après la caméra": deviner_par("camera"),
}
for nom, pred in strategies.items():
    print(f"{nom:20s} accuracy {accuracy_score(vrai, pred):.3f}   "
          f"F1 macro {f1_score(vrai, pred, average='macro', zero_division=0):.3f}")
    
   # ---------------------------------------------------------------
# Bloc 5 : netteté (variance du Laplacien)
# ---------------------------------------------------------------
"""Le Laplacien est un détecteur de contours : sur une photo nette, les contours sont francs
sur une photo floue, ils sont mous. Le script mesure la netteté par 
caméra et par classe, isole les 5 % les plus floues, et fait une planche."""
def nettete(nom, dossier=IMAGES):
    gris = cv2.imread(str(dossier / nom), cv2.IMREAD_GRAYSCALE).astype(np.float64)
    lap = cv2.Laplacian(gris, cv2.CV_64F)
    return lap.var(), lap.var() / (gris.var() + 1e-6)   # score brut, score relatif au contraste

scores = [nettete(n) for n in travail["image"]]
travail["nettete"] = [s[0] for s in scores]
travail["nettete_rel"] = [s[1] for s in scores]

print("\n=== Bloc 5a : netteté par caméra (médiane) ===")
print(travail.groupby("camera")[["nettete", "nettete_rel"]].median().round(2).to_string())

print("\n=== Bloc 5b : netteté relative par classe (quartiles) ===")
print(travail.groupby("classe_finale")["nettete_rel"].describe()[["25%", "50%", "75%"]].round(2).to_string())

seuil_flou = travail["nettete_rel"].quantile(0.05)
floues = travail[travail["nettete_rel"] <= seuil_flou].sort_values("nettete_rel")
print(f"\n=== Bloc 5c : les 5 % d'images les moins nettes (score relatif <= {seuil_flou:.2f}) : {len(floues)} ===")
print("Par classe :")
print(floues["classe_finale"].value_counts().to_string())
print("Par caméra :")
print(floues["camera"].value_counts().to_string())

# Planche : 16 images les moins nettes (2 premières lignes) puis 8 plus nettes (dernière ligne)
selection = list(floues["image"][:16]) + list(travail.sort_values("nettete_rel")["image"][-8:])
planche = Image.new("RGB", (128 * 8, 140 * 3), (255, 255, 255))
for i, nom in enumerate(selection):
    r = travail[travail["image"] == nom].iloc[0]
    x, y = 128 * (i % 8), 140 * (i // 8)
    planche.paste(Image.open(IMAGES / nom).convert("RGB"), (x, y))
    ImageDraw.Draw(planche).text((x + 2, y + 128), f"{nom[4:8]} {r['classe_finale']} {r['nettete_rel']:.2f}", fill=(0, 0, 0))
planche.save(RACINE / "outputs" / "inspection_nettete.png")
print("Planche écrite : outputs/inspection_nettete.png (lignes 1-2 : moins nettes, ligne 3 : plus nettes)")

 # ---------------------------------------------------------------
# Bloc 6a : tirage au hasard de 20 images à relire (graine fixée)
# ---------------------------------------------------------------
GRAINE = 42
echantillon = travail[travail["classe_retenue"].isna()].sample(20, random_state=GRAINE).reset_index(drop=True)

planche = Image.new("RGB", (128 * 5, 140 * 4), (255, 255, 255))
for i, r in echantillon.iterrows():
    im = Image.open(IMAGES / r["image"]).convert("RGB")
    ImageDraw.Draw(im).rectangle([r["x_min"], r["y_min"], r["x_max"], r["y_max"]], outline=(255, 80, 0))
    x, y = 128 * (i % 5), 140 * (i // 5)
    planche.paste(im, (x, y))
    ImageDraw.Draw(planche).text((x + 2, y + 128), f"#{i + 1} {r['image'][4:8]} {r['classe_finale']}", fill=(0, 0, 0))
planche.save(RACINE / "outputs" / "relecture_aleatoire.png")

print(f"\n=== Bloc 6a : 20 images tirées au hasard (graine {GRAINE}) ===")
print("Planche écrite : outputs/relecture_aleatoire.png")
print(echantillon[["image", "classe_finale", "camera"]].assign(num=range(1, 21))
      [["num", "image", "classe_finale", "camera"]].to_string(index=False))

# ---------------------------------------------------------------
# Bloc 6b : les images à classer ressemblent-elles aux images d'entraînement ?
# ---------------------------------------------------------------
A_SCORER = DATASET / "a_scorer"
lignes = []
for chemin in sorted(A_SCORER.glob("*.jpg")):
    a = np.asarray(Image.open(chemin).convert("RGB"))
    gris = a.mean(axis=2)
    lap = cv2.Laplacian(gris, cv2.CV_64F)
    lignes.append({
        "image": chemin.name,
        "moyenne": gris.mean(),
        "ecart_type": gris.std(),
        "nettete_rel": lap.var() / (gris.var() + 1e-6),
        "empreinte": hashlib.md5(a.tobytes()).hexdigest(),
        "taille": a.shape[:2],
    })
scorer = pd.DataFrame(lignes)

print(f"\n=== Bloc 6b : images à classer ({len(scorer)}) ===")
print(f"Tailles rencontrées : {scorer['taille'].astype(str).value_counts().to_dict()}")
print(f"Images plates (écart-type < 2) : {(scorer['ecart_type'] < 2).sum()}")
print(f"Copies exactes d'une image d'entraînement : {scorer['empreinte'].isin(set(presentes['empreinte'])).sum()}")
print(f"Doublons entre images à classer : {scorer['empreinte'].duplicated().sum()}")

# Seuil de luminosité qui sépare le mieux cam1 et cam2 sur les images d'entraînement
meilleur_seuil, meilleure_justesse = None, 0
for s in range(40, 220):
    justesse = ((travail["moyenne"] < s) == (travail["camera"] == "cam2")).mean()
    if justesse > meilleure_justesse:
        meilleur_seuil, meilleure_justesse = s, justesse
print(f"\nSeuil de luminosité séparant cam1/cam2 sur l'entraînement : {meilleur_seuil} "
      f"(classe correctement la caméra de {100 * meilleure_justesse:.1f} % des images)")
part_cam2 = (scorer["moyenne"] < meilleur_seuil).mean()
print(f"Images à classer qui ressemblent à cam2 : {100 * part_cam2:.0f} % "
      f"(contre {100 * (travail['camera'] == 'cam2').mean():.0f} % à l'entraînement)")

print("\nComparaison des médianes :")
comparaison = pd.DataFrame({
    "entraînement cam1": travail[travail["camera"] == "cam1"][["moyenne", "ecart_type", "nettete_rel"]].median(),
    "entraînement cam2": travail[travail["camera"] == "cam2"][["moyenne", "ecart_type", "nettete_rel"]].median(),
    "à classer (toutes)": scorer[["moyenne", "ecart_type", "nettete_rel"]].median(),
}).round(2)
print(comparaison.to_string())

   