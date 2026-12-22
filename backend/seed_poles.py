# Copyright (c) 2026 Ibrahim OLAOYE. Tous droits réservés.
# Projet : Pôles Pilot — Plateforme territoriale et prédictive.
# Auteur : Ibrahim OLAOYE — Ingénieur Statisticien-Économètre | Data Scientist | Specialiste MEAL
# Contact : ibolaoye93@gmail.com | +229 0196958344
from .database import SessionLocal, engine
from . import models

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

poles = [
    ("NE", "Nord-Est", "Borgou, Alibori", "Ilyass Sina DOUNHOUIROU"),
    ("NO", "Nord-Ouest", "Atacora, Donga", "Inès Nissiba TCHA KEREKOU"),
    ("CE", "Centre", "Zou, Collines", "Faki Carnaud ADJÉ"),
    ("SE", "Sud-Est", "Ouémé, Plateau", "Chimène Astrid AGOSSOU-AGUENOU"),
    ("SO", "Sud-Ouest", "Mono, Couffo, Atlantique", "Faustin GUIDI"),
    ("GN", "Grand-Nokoué", "Littoral, Atlantique, Ouémé", "Majdouline ADAM SOULE"),
]

for code, nom, deps, delegue in poles:
    if not db.query(models.Pole).filter_by(code=code).first():
        db.add(models.Pole(code=code, nom=nom, departements=deps, delegue_nom=delegue))

db.commit()
print("Pôles insérés :", db.query(models.Pole).count())
db.close()