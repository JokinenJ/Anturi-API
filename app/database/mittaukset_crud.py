from fastapi import HTTPException, Response, status
from .models import AnturiDB, AnturinTila, MittausIn, MittausDB
from sqlmodel import Session


# Mittaustuloksen tallentaminen
def tallenna_mittaus(session: Session, mittaus_in: MittausIn, anturi_id):
    anturi = session.get(AnturiDB, anturi_id)
    # Varmistetaan, että anturi on olemassa
    if not anturi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Anturia ID:llä {anturi_id} ei löydy. Mittaustuloksen tallentaminen epäonnistui."
        )
    # Varmistetaan, että tuloksen lähettäneen anturin tila on normaali
    if anturi.tila == AnturinTila.VIRHE:
        raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=f"Anturi ID {anturi_id} on virhetilassa. Mittaustulosta ei voida hyväksyä."
            )
    mittaustulos = {
    "anturi_id": anturi.id,
    "arvo": mittaus_in.arvo
    }
    mittaus = MittausDB.model_validate(mittaustulos)
    # Pyöristys yhteen desimaaliin
    mittaus.arvo = round(mittaus.arvo, 1)
    session.add(mittaus)
    session.commit()
    session.refresh(mittaus)
    return mittaus


# Yksittäisen mittaustuloksen poistaminen
def poista_mittaus(session: Session, mittaus_id: int):
    mittaus = session.get(MittausDB, mittaus_id)
    if not mittaus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Mittaustulosta ID:llä {mittaus_id} ei löydy."
        )
    session.delete(mittaus)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)