import pandas as pd
from .database import SessionLocal
from . import models

def run(path="Data/valeurs_demo_NE.csv"):
    df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")
    df.columns = [str(c).strip() for c in df.columns]
    print("colonnes détectées :", list(df.columns))

    db = SessionLocal()
    n = 0
    rejets = []
    for i, r in df.iterrows():
        code_ind = str(r["code_indicateur"]).strip()
        code_pole = str(r["pole_code"]).strip()
        annee = int(r["annee"])
        periode = str(r.get("periode", "AN")).strip()
        valeur = float(r["valeur"])
        statut = str(r.get("statut", "demo")).strip()

        ind = db.query(models.Indicateur).filter_by(code=code_ind).first()
        pol = db.query(models.Pole).filter_by(code=code_pole).first()
        if not ind or not pol:
            rejets.append({"ligne": i + 2, "code_indicateur": code_ind, "pole_code": code_pole})
            continue

        ex = db.query(models.ValeurIndicateur).filter_by(
            indicateur_id=ind.id, pole_id=pol.id,
            annee=annee, periode=periode, commune_id=None
        ).first()
        if ex:
            ex.valeur = valeur
            ex.statut = statut
        else:
            db.add(models.ValeurIndicateur(
                indicateur_id=ind.id, pole_id=pol.id, commune_id=None,
                annee=annee, periode=periode, valeur=valeur, statut=statut
            ))
        n += 1

    db.commit()
    print("valeurs importées :", n)
    print("rejets :", rejets)
    print("total valeurs en base :", db.query(models.ValeurIndicateur).count())
    print("poles :", db.query(models.Pole).count())
    print("communes :", db.query(models.Commune).count())
    print("indicateurs :", db.query(models.Indicateur).count())
    db.close()

if __name__ == "__main__":
    run()