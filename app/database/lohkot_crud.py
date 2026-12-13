from fastapi import HTTPException, status
from .models import LohkoIn, LohkoDB, LohkoAnturitOut, AnturiDB, MittausDB
from sqlmodel import Session, select


# Luodaan uusi lohko
def luo_uusi_lohko(session: Session, lohko_in: LohkoIn):
    lohko = LohkoDB.model_validate(lohko_in)
    session.add(lohko)
    session.commit()
    session.refresh(lohko)
    return lohko


# Haetaan tiettyyn lohkoon kuuluvat anturit (tunniste, tila, viimeisin mittausarvo ja sen aikaleima)
def hae_lohkon_anturit(session: Session, lohko_id: int): 
    lohko = session.get(LohkoDB, lohko_id)
    # Varmistetaan, että lohko on olemassa
    if not lohko:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Lohkoa ID:llä {lohko_id} ei löydy. Anturien listaus epäonnistui."
        )
    anturit = session.exec(
        select(AnturiDB).
        where(AnturiDB.lohko_id == lohko_id)
    ).all()
    anturit_lohko = []
    for a in anturit:
        # first() palauttaa suoraan listan ensimmäisen alkion tai Nonen, kun taas all() limit(1)-ehdolla palauttaisi yhden alkion mittaisen listan
        viimeisin = session.exec(
            select(MittausDB).
            where(MittausDB.anturi_id == a.id).
            order_by(MittausDB.aikaleima.desc())
        ).first()
        if not viimeisin:
            arvo = None
            aikaleima = None
        else:
            arvo = viimeisin.arvo
            aikaleima = viimeisin.aikaleima
        anturi = LohkoAnturitOut.model_validate({
            "id": a.id,
            "tila": a.tila,
            "arvo": arvo,
            "aikaleima": aikaleima
        })
        anturit_lohko.append(anturi)
    return anturit_lohko