"""Préparation des données VisionLab.

Bloc 1 : applique les décisions de l'étape 1 (exclusions et corrections).
Bloc 2 : découpe en entraînement / validation / test (à venir).
"""
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
DATASET = RACINE / "dataset"
DECISIONS = RACINE / "decisions"

# ---------------------------------------------------------------
# Bloc 1 : appliquer les décisions de l'étape 1
# ---------------------------------------------------------------
ann = pd.read_csv(DATASET / "annotations.csv")
print("Lignes au départ :", len(ann))
assert ann["image"].is_unique, "Un même nom d'image apparaît deux fois"

# 1a. Même nettoyage des classes que dans l'inspection
ann["classe"] = ann["classe"].str.strip().str.lower()

# 1b. Exclusions
exclusions = pd.read_csv(DECISIONS / "exclusions.csv")
assert len(exclusions) == 25
ann = ann[~ann["image"].isin(exclusions["image"])].copy()
print("Après exclusions :", len(ann))

# 1c. Corrections, avec une sécurité : la classe d'origine notée
#     dans le fichier doit être celle du CSV
corrections = pd.read_csv(DECISIONS / "corrections_annotations.csv")
verif = ann.merge(corrections, on="image", how="inner")
assert len(verif) == 35, f"{len(verif)} corrections trouvées au lieu de 35"
origine = verif["classe_origine"].str.strip().str.lower()
assert (verif["classe"] == origine).all(), "Une classe d'origine ne correspond pas"

nouvelle_classe = dict(zip(corrections["image"], corrections["classe_retenue"]))
ann["classe"] = ann["image"].map(nouvelle_classe).fillna(ann["classe"])

# 1d. Contrôle final : doit retrouver exactement les effectifs de l'étape 1
attendu = {"ok": 667, "rayure": 128, "tache": 110, "fissure": 64, "deforme": 26}
obtenu = ann["classe"].value_counts().to_dict()
print("\nEffectifs après corrections :")
for classe, n in attendu.items():
    print(f"  {classe:8s} {obtenu.get(classe, 0):4d}  (attendu {n})")
assert obtenu == attendu, "Les effectifs ne correspondent pas à l'étape 1"
print(f"\nOK : {len(ann)} images retenues, effectifs conformes.")