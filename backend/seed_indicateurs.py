# Copyright (c) 2026 Ibrahim OLAOYE. Tous droits réservés.
# Projet : Pôles Pilot — Plateforme territoriale et prédictive.
# Auteur : Ibrahim OLAOYE — Ingénieur Statisticien-Économètre | Data Scientist | Specialiste MEAL
# Contact : ibolaoye93@gmail.com | +229 0196958344
from .database import SessionLocal, engine
from . import models

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

indicateurs = [
    # Famille emploi
    ("T3", "Emplois créés (cumul annuel)", "nombre", "generique", "emploi"),
    ("T3b", "Taux d'emploi salarié", "%", "generique", "emploi"),
    # Famille filières
    ("P2.1", "Production cotonnière", "tonnes", "specifique", "filiere"),
    ("P2.2", "Rendement moyen des filières prioritaires", "kg/ha", "specifique", "filiere"),
    ("P2.3", "Taux de transformation locale", "%", "specifique", "filiere"),
    ("P2.4", "Nombre d'unités industrielles", "nombre", "generique", "filiere"),
    ("P2.5", "Nombre de visiteurs touristiques", "nombre", "specifique", "filiere"),
    ("P2.6", "Volume d'échanges transfrontaliers", "tonnes", "specifique", "filiere"),
    ("P2.7", "Taux de scolarisation / formation", "%", "generique", "filiere"),
    ("P2.8", "Taux de couverture énergétique", "%", "generique", "filiere"),
    # Famille attractivité
    ("A1", "Projets d'investissement privé accompagnés", "nombre", "generique", "attractivite"),
    ("A2", "Taux d'exécution des projets structurants", "%", "pilotage", "attractivite"),
    # Famille conditions de vie
    ("P1.1", "Taux de pauvreté monétaire", "%", "generique", "conditions_vie"),
    ("P1.2", "Taux d'accès à l'électricité", "%", "generique", "conditions_vie"),
    ("P1.3", "Taux d'accès à l'eau potable", "%", "generique", "conditions_vie"),
    ("P1.4", "Taux de couverture sanitaire", "%", "generique", "conditions_vie"),
    # Famille gouvernance
    ("P3.1", "Taux d'exécution budgétaire des communes", "%", "pilotage", "gouvernance"),
    ("T1", "Taux de réalisation physique des projets", "%", "pilotage", "gouvernance"),
    ("T4", "Taux de satisfaction des parties prenantes", "%", "pilotage", "gouvernance"),
]

for code, libelle, unite, niveau, famille in indicateurs:
    if not db.query(models.Indicateur).filter_by(code=code).first():
        db.add(models.Indicateur(
            code=code,
            libelle=libelle,
            unite=unite,
            niveau=niveau,
            famille_pag=famille,
        ))

db.commit()
print("Indicateurs insérés :", db.query(models.Indicateur).count())
db.close()