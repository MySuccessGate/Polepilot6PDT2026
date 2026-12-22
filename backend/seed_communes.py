# Copyright (c) 2026 Ibrahim OLAOYE. Tous droits réservés.
# Projet : Pôles Pilot — Plateforme territoriale et prédictive.
# Auteur : Ibrahim OLAOYE — Ingénieur Statisticien-Économètre | Data Scientist | Specialiste MEAL
# Contact : ibolaoye93@gmail.com | +229 0196958344
from .database import SessionLocal, engine
from . import models

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

pole = db.query(models.Pole).filter_by(code="NE").first()
if not pole:
    raise SystemExit("Pôle NE introuvable. Lancez d'abord seed_poles.")

communes = [
    ("NE-01", "Banikoara", "Alibori"),
    ("NE-02", "Bembèrèkè", "Borgou"),
    ("NE-03", "Gogounou", "Alibori"),
    ("NE-04", "Kalalé", "Borgou"),
    ("NE-05", "Kandi", "Alibori"),
    ("NE-06", "Karimama", "Alibori"),
    ("NE-07", "Malanville", "Alibori"),
    ("NE-08", "N'Dali", "Borgou"),
    ("NE-09", "Nikki", "Borgou"),
    ("NE-10", "Parakou", "Borgou"),
    ("NE-11", "Pèrèrè", "Borgou"),
    ("NE-12", "Ségbana", "Alibori"),
    ("NE-13", "Sinendé", "Borgou"),
    ("NE-14", "Tchaourou", "Borgou"),
]

for code, nom, departement in communes:
    if not db.query(models.Commune).filter_by(code=code).first():
        db.add(models.Commune(
            code=code,
            nom=nom,
            departement=departement,
            pole_id=pole.id
        ))

db.commit()
print("Communes Nord-Est insérées :", db.query(models.Commune).filter_by(pole_id=pole.id).count())
db.close()