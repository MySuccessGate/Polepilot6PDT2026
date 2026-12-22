# Copyright (c) 2026 Ibrahim OLAOYE. Tous droits réservés.
# Projet : Pôles Pilot — Plateforme territoriale et prédictive.
# Auteur : Ibrahim OLAOYE — Ingénieur Statisticien-Économètre | Data Scientist | Specialiste MEAL
# Contact : ibolaoye93@gmail.com | +229 0196958344
from .database import SessionLocal, engine
from . import models

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

# Référence Nord-Est (déjà en base) : base de calcul pour les autres pôles
base = {
    "T3":   (1850, 2240, 2610),
    "T3b":  (14.0, 15.5, 17.0),
    "P2.1": (385000, 412000, 428000),
    "P2.2": (1120, 1180, 1240),
    "P2.3": (12, 15, 18),
    "P2.4": (6, 7, 8),
    "P2.5": (2800, 3200, 3650),
    "P2.6": (145000, 158000, 172000),
    "P2.7": (78, 80, 82),
    "P2.8": (38, 42, 46),
    "A1":   (8, 11, 14),
    "A2":   (32, 51, 68),
    "P1.1": (52, 49, 46),
    "P1.2": (38, 42, 47),
    "P1.3": (58, 62, 66),
    "P1.4": (65, 68, 71),
    "P3.1": (55, 63, 71),
    "T1":   (40, 55, 67),
    "T4":   (62, 68, 74),
}

# Coefficients de démonstration par pôle
coeff = {"NO": 0.85, "CE": 1.10, "SE": 0.95, "SO": 0.90, "GN": 1.60}
coeff_pauvrete = {"NO": 1.05, "CE": 0.95, "SE": 0.98, "SO": 1.00, "GN": 0.60}

annees = [2023, 2024, 2025]
ajoutees = 0

for pole_code in coeff:
    pole = db.query(models.Pole).filter_by(code=pole_code).first()
    if not pole:
        continue
    for code, vals in base.items():
        ind = db.query(models.Indicateur).filter_by(code=code).first()
        if not ind:
            continue
        f = coeff_pauvrete[pole_code] if code == "P1.1" else coeff[pole_code]
        for an, v in zip(annees, vals):
            valeur = round(v * f, 2 if v < 100 else 0)
            existant = db.query(models.ValeurIndicateur).filter_by(
                indicateur_id=ind.id, pole_id=pole.id,
                annee=an, periode="AN", commune_id=None
            ).first()
            if existant:
                existant.valeur = valeur
                existant.statut = "demo"
            else:
                db.add(models.ValeurIndicateur(
                    indicateur_id=ind.id, pole_id=pole.id, commune_id=None,
                    annee=an, periode="AN", valeur=valeur, statut="demo"
                ))
                ajoutees += 1

db.commit()
print("Valeurs ajoutées :", ajoutees)
print("Total valeurs :", db.query(models.ValeurIndicateur).count())
db.close()