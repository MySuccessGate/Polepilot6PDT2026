# Copyright (c) 2026 Ibrahim OLAOYE. Tous droits réservés.
# Projet : Pôles Pilot — Plateforme territoriale et prédictive.
# Auteur : Ibrahim OLAOYE — Ingénieur Statisticien-Économètre | Data Scientist | Specialiste MEAL
# Contact : ibolaoye93@gmail.com | +229 0196958344
from .database import SessionLocal, engine
from . import models

models.Base.metadata.create_all(bind=engine)
db = SessionLocal()

data = {
    "NO": ("Nord-Ouest", [
        ("Natitingou", "Atacora"), ("Bassila", "Donga"), ("Boukoumbé", "Atacora"),
        ("Cobly", "Atacora"), ("Copargo", "Donga"), ("Djougou", "Donga"),
        ("Kérou", "Atacora"), ("Kouandé", "Atacora"), ("Matéri", "Atacora"),
        ("Ouaké", "Donga"), ("Péhunco", "Atacora"), ("Tanguiéta", "Atacora"),
        ("Toucountouna", "Atacora"),
    ]),
    "CE": ("Centre", [
        ("Abomey", "Zou"), ("Agbangnizoun", "Zou"), ("Bantè", "Collines"),
        ("Bohicon", "Zou"), ("Covè", "Zou"), ("Dassa-Zoumè", "Collines"),
        ("Djidja", "Zou"), ("Glazoué", "Collines"), ("Ouèssè", "Collines"),
        ("Ouinhi", "Zou"), ("Savalou", "Collines"), ("Savè", "Collines"),
        ("Za-Kpota", "Zou"), ("Zagnanado", "Zou"), ("Zogbodomey", "Zou"),
    ]),
    "SE": ("Sud-Est", [
        ("Pobè", "Plateau"), ("Adja-Ouèrè", "Plateau"), ("Adjarra", "Ouémé"),
        ("Adjohoun", "Ouémé"), ("Aguégués", "Ouémé"), ("Akpro-Missérété", "Ouémé"),
        ("Avrankou", "Ouémé"), ("Bonou", "Ouémé"), ("Dangbo", "Ouémé"),
        ("Ifangni", "Plateau"), ("Kétou", "Plateau"), ("Sakété", "Plateau"),
    ]),
    "SO": ("Sud-Ouest", [
        ("Lokossa", "Mono"), ("Allada", "Atlantique"), ("Aplahoué", "Couffo"),
        ("Athiémé", "Mono"), ("Bopa", "Mono"), ("Comè", "Mono"),
        ("Djakotomey", "Couffo"), ("Dogbo", "Couffo"), ("Grand-Popo", "Mono"),
        ("Houéyogbé", "Mono"), ("Klouékanmè", "Couffo"), ("Kpomassè", "Atlantique"),
        ("Lalo", "Couffo"), ("Sô-Ava", "Atlantique"), ("Toffo", "Atlantique"),
        ("Tori-Bossito", "Atlantique"), ("Toviklin", "Couffo"), ("Zè", "Atlantique"),
    ]),
    "GN": ("Grand-Nokoué", [
        ("Abomey-Calavi", "Atlantique"), ("Cotonou", "Littoral"),
        ("Ouidah", "Atlantique"), ("Porto-Novo", "Ouémé"),
        ("Sèmè-Kpodji", "Ouémé"),
    ]),
}

total = 0
for code, (nom, communes) in data.items():
    pole = db.query(models.Pole).filter_by(code=code).first()
    if not pole:
        print("Pôle absent :", code)
        continue
    for i, (c_nom, c_dep) in enumerate(communes, start=1):
        c_code = f"{code}-{i:02d}"
        if not db.query(models.Commune).filter_by(code=c_code).first():
            db.add(models.Commune(
                code=c_code, nom=c_nom, departement=c_dep, pole_id=pole.id
            ))
            total += 1

db.commit()
print("Communes ajoutées :", total)
print("Total communes en base :", db.query(models.Commune).count())
db.close()