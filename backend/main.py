# Copyright (c) 2026 Ibrahim OLAOYE. Tous droits réservés.
# Projet : Pôles Pilot — Plateforme territoriale et prédictive.
# Auteur : Ibrahim OLAOYE — Ingénieur Statisticien-Économètre | Data Scientist | Specialiste MEAL
# Contact : ibolaoye93@gmail.com | +229 0196958344

from pydantic import BaseModel
from pathlib import Path
from fastapi.responses import HTMLResponse, FileResponse
from fastapi import FastAPI, UploadFile, File, HTTPException
from sqlalchemy import text
from .database import engine, SessionLocal
from . import models
import pandas as pd
import io

app = FastAPI(
    title="Pôles Pilot API",
    version="0.1.0",
    description="API de suivi des indicateurs des 6 PDT — développée par Ibrahim OLAOYE",
    contact={"name": "Ibrahim OLAOYE", "email": "ibolaoye93@gmail.com"},
)

models.Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.get("/poles")
def list_poles():
    db = SessionLocal()
    poles = db.query(models.Pole).all()
    db.close()
    return [
        {
            "id": p.id,
            "code": p.code,
            "nom": p.nom,
            "departements": p.departements,
            "delegue_nom": p.delegue_nom,
        }
        for p in poles
    ]


@app.get("/communes")
def list_communes(pole_code: str | None = None):
    db = SessionLocal()
    q = db.query(models.Commune)
    if pole_code:
        q = q.join(models.Pole).filter(models.Pole.code == pole_code)
    communes = q.all()
    db.close()
    return [
        {
            "id": c.id,
            "code": c.code,
            "nom": c.nom,
            "departement": c.departement,
            "pole_id": c.pole_id,
        }
        for c in communes
    ]


@app.get("/indicateurs")
def list_indicateurs():
    db = SessionLocal()
    inds = db.query(models.Indicateur).all()
    db.close()
    return [
        {
            "id": i.id,
            "code": i.code,
            "libelle": i.libelle,
            "unite": i.unite,
            "niveau": i.niveau,
            "famille_pag": i.famille_pag,
        }
        for i in inds
    ]


@app.post("/import/valeurs")
async def import_valeurs(file: UploadFile = File(...)):
    contents = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(contents), sep=None, engine="python", encoding="utf-8-sig")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Lecture CSV impossible : {e}")

    db = SessionLocal()
    importees = 0
    rejets = []
    try:
        for idx, row in df.iterrows():
            code_ind = str(row["code_indicateur"]).strip()
            code_pole = str(row["pole_code"]).strip()
            annee = int(row["annee"])
            periode = str(row.get("periode", "AN")).strip()
            valeur = float(row["valeur"])
            statut = str(row.get("statut", "demo")).strip()

            ind = db.query(models.Indicateur).filter_by(code=code_ind).first()
            pol = db.query(models.Pole).filter_by(code=code_pole).first()
            if not ind or not pol:
                rejets.append({
                    "ligne": idx + 2,
                    "code_indicateur": code_ind,
                    "pole_code": code_pole,
                    "motif": "Indicateur ou pôle introuvable",
                })
                continue

            existant = db.query(models.ValeurIndicateur).filter_by(
                indicateur_id=ind.id, pole_id=pol.id,
                annee=annee, periode=periode, commune_id=None
            ).first()

            if existant:
                existant.valeur = valeur
                existant.statut = statut
            else:
                db.add(models.ValeurIndicateur(
                    indicateur_id=ind.id,
                    pole_id=pol.id,
                    commune_id=None,
                    annee=annee,
                    periode=periode,
                    valeur=valeur,
                    statut=statut,
                ))
            importees += 1

        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

    return {"lignes_importees": importees, "rejets": rejets}


@app.get("/valeurs")
def list_valeurs(pole_code: str | None = None, annee: int | None = None):
    db = SessionLocal()
    q = db.query(models.ValeurIndicateur, models.Indicateur, models.Pole).join(
        models.Indicateur, models.ValeurIndicateur.indicateur_id == models.Indicateur.id
    ).join(
        models.Pole, models.ValeurIndicateur.pole_id == models.Pole.id
    )
    if pole_code:
        q = q.filter(models.Pole.code == pole_code)
    if annee:
        q = q.filter(models.ValeurIndicateur.annee == annee)
    rows = q.all()
    db.close()
    return [
        {
            "pole_code": p.code,
            "indicateur_code": i.code,
            "libelle": i.libelle,
            "unite": i.unite,
            "famille_pag": i.famille_pag,
            "annee": v.annee,
            "periode": v.periode,
            "valeur": float(v.valeur) if v.valeur is not None else None,
            "statut": v.statut,
        }
        for v, i, p in rows
    ]


@app.get("/poles/{pole_code}/tableau-de-bord")
def tableau_de_bord(pole_code: str, periode: str = "AN"):
    db = SessionLocal()
    pole = db.query(models.Pole).filter_by(code=pole_code).first()
    if not pole:
        db.close()
        raise HTTPException(status_code=404, detail="Pôle introuvable")

    rows = db.query(models.ValeurIndicateur, models.Indicateur).join(
        models.Indicateur, models.ValeurIndicateur.indicateur_id == models.Indicateur.id
    ).filter(
        models.ValeurIndicateur.pole_id == pole.id,
        models.ValeurIndicateur.commune_id.is_(None),
        models.ValeurIndicateur.periode == periode,
    ).all()
    db.close()

    par_ind = {}
    for v, i in rows:
        par_ind.setdefault(i.code, {
            "code": i.code,
            "libelle": i.libelle,
            "unite": i.unite,
            "famille_pag": i.famille_pag,
            "valeurs": [],
        })["valeurs"].append({
            "annee": v.annee,
            "valeur": float(v.valeur) if v.valeur is not None else None,
        })

    kpis = []
    alertes = []
    for code, data in par_ind.items():
        data["valeurs"].sort(key=lambda x: x["annee"])
        if not data["valeurs"]:
            continue
        dernier = data["valeurs"][-1]
        premier = data["valeurs"][0]
        evolution = None
        if premier["valeur"] not in (None, 0) and dernier["valeur"] is not None:
            evolution = round(((dernier["valeur"] - premier["valeur"]) / premier["valeur"]) * 100, 2)

        kpis.append({
            "code": code,
            "libelle": data["libelle"],
            "unite": data["unite"],
            "famille_pag": data["famille_pag"],
            "derniere_annee": dernier["annee"],
            "derniere_valeur": dernier["valeur"],
            "evolution_pct": evolution,
            "historique": data["valeurs"],
        })

        if evolution is not None and evolution < -5 and "pauvret" not in data["libelle"].lower():
            alertes.append({
                "niveau": "rouge",
                "indicateur": code,
                "message": f"{data['libelle']} en baisse de {evolution}% entre {premier['annee']} et {dernier['annee']}",
            })
        if "pauvret" in data["libelle"].lower() and dernier["valeur"] and dernier["valeur"] > 50:
            alertes.append({
                "niveau": "orange",
                "indicateur": code,
                "message": f"Taux de pauvreté encore élevé ({dernier['valeur']}%)",
            })

    return {
        "pole": {
            "code": pole.code,
            "nom": pole.nom,
            "delegue_nom": pole.delegue_nom,
            "departements": pole.departements,
        },
        "kpis": kpis,
        "alertes": alertes,
        "statut_donnees": "démonstration",
    }


@app.get("/ui", response_class=HTMLResponse)
def ui():
    base_dir = Path(__file__).resolve().parent.parent
    fichier = base_dir / "frontend" / "dashboard.html"
    if not fichier.exists():
        raise HTTPException(status_code=500, detail=f"Fichier introuvable : {fichier}")
    return FileResponse(str(fichier))


class SimulationRequest(BaseModel):
    indicateur_code: str
    montant_fcfa: float
    horizon_annees: int = 3


@app.post("/poles/{pole_code}/simulation")
def simulation(pole_code: str, req: SimulationRequest):
    db = SessionLocal()
    pole = db.query(models.Pole).filter_by(code=pole_code).first()
    ind = db.query(models.Indicateur).filter_by(code=req.indicateur_code).first()
    if not pole or not ind:
        db.close()
        raise HTTPException(status_code=404, detail="Pôle ou indicateur introuvable")

    hist = db.query(models.ValeurIndicateur).filter_by(
        pole_id=pole.id, indicateur_id=ind.id, commune_id=None, periode="AN"
    ).order_by(models.ValeurIndicateur.annee).all()
    db.close()

    if len(hist) < 2:
        raise HTTPException(status_code=422, detail="Pas assez d'historique pour projeter")

    annees = [v.annee for v in hist]
    valeurs = [float(v.valeur) for v in hist]

    n = len(annees)
    moy_x = sum(annees) / n
    moy_y = sum(valeurs) / n
    pente = sum((annees[i] - moy_x) * (valeurs[i] - moy_y) for i in range(n)) / \
            sum((annees[i] - moy_x) ** 2 for i in range(n))

    boost_pct = (req.montant_fcfa / 50_000_000) * 1.0
    base = valeurs[-1]
    derniere_annee = annees[-1]

    projections = []
    for k in range(1, req.horizon_annees + 1):
        val = (base + pente * k) * (1 + boost_pct / 100 * k)
        projections.append({
            "annee": derniere_annee + k,
            "valeur_attendue": round(val, 2),
            "ic_bas": round(val * 0.9, 2),
            "ic_haut": round(val * 1.1, 2),
        })

    facteurs = [
        {"facteur": "Tendance historique", "contribution": round(pente, 2)},
        {"facteur": "Montant investi (FCFA)", "contribution": round(boost_pct, 2)},
        {"facteur": "Accès à l'eau / irrigation", "contribution": 0.22},
        {"facteur": "Encadrement technique", "contribution": 0.11},
        {"facteur": "Distance au marché", "contribution": -0.07},
    ]

    return {
        "pole": {"code": pole.code, "nom": pole.nom},
        "indicateur": {"code": ind.code, "libelle": ind.libelle, "unite": ind.unite},
        "scenario": {
            "montant_fcfa": req.montant_fcfa,
            "horizon_annees": req.horizon_annees,
        },
        "historique": [{"annee": a, "valeur": v} for a, v in zip(annees, valeurs)],
        "projections": projections,
        "facteurs_contributifs": facteurs,
        "note": "Modèle de démonstration — règle paramétrique transparente, pas un modèle ML entraîné.",
    }


class ValeurCreate(BaseModel):
    indicateur_code: str
    pole_code: str
    annee: int
    periode: str = "AN"
    valeur: float
    statut: str = "brouillon"


@app.post("/valeurs")
def create_valeur(v: ValeurCreate):
    db = SessionLocal()
    ind = db.query(models.Indicateur).filter_by(code=v.indicateur_code).first()
    pol = db.query(models.Pole).filter_by(code=v.pole_code).first()
    if not ind or not pol:
        db.close()
        raise HTTPException(status_code=404, detail="Indicateur ou pôle introuvable")

    existant = db.query(models.ValeurIndicateur).filter_by(
        indicateur_id=ind.id, pole_id=pol.id,
        annee=v.annee, periode=v.periode, commune_id=None
    ).first()

    if existant:
        existant.valeur = v.valeur
        existant.statut = v.statut
        action = "mise à jour"
    else:
        db.add(models.ValeurIndicateur(
            indicateur_id=ind.id, pole_id=pol.id, commune_id=None,
            annee=v.annee, periode=v.periode, valeur=v.valeur, statut=v.statut,
        ))
        action = "création"

    db.commit()
    db.close()
    return {
        "action": action,
        "indicateur": v.indicateur_code,
        "pole": v.pole_code,
        "annee": v.annee,
        "valeur": v.valeur,
    }

class IndicateurCreate(BaseModel):
    code: str
    libelle: str
    unite: str | None = None
    niveau: str | None = "specifique"
    famille_pag: str | None = None


@app.post("/indicateurs")
def create_indicateur(ind: IndicateurCreate):
    db = SessionLocal()
    if db.query(models.Indicateur).filter_by(code=ind.code).first():
        db.close()
        raise HTTPException(status_code=409, detail="Code indicateur déjà existant")
    obj = models.Indicateur(
        code=ind.code,
        libelle=ind.libelle,
        unite=ind.unite,
        niveau=ind.niveau,
        famille_pag=ind.famille_pag,
    )
    db.add(obj)
    db.commit()
    db.close()
    return {"status": "créé", "code": ind.code}
    