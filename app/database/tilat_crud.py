from fastapi import HTTPException, status
from .models import AnturinTila, AnturiDB, TilaOut, TilaDB, TilaVirheAjat
from sqlmodel import Session, select


# Haetaan anturit nykyisen tilan mukaan
def hae_anturit_tilan_mukaan(session: Session, tila: AnturinTila):
    anturit = session.exec(
        select(AnturiDB)
        .where(AnturiDB.tila == tila)
    ).all()
    return anturit


# Näytetään yksittäisen anturin tilamuutokset ajankohtineen
def hae_anturin_tilamuutokset(session: Session, anturi_id: int):
    anturi = session.get(AnturiDB, anturi_id)
    # Varmistetaan, että anturi on olemassa
    if not anturi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Anturia ID:llä {anturi_id} ei löydy. Tilamuutoksia ei voi näyttää."
        )
    tilat = session.exec(
        select(TilaDB)
        .where(TilaDB.anturi_id == anturi_id)
        # Oletuksena nouseva järjestys, eli ajallisesti vanhimmasta uusimpaan
        .order_by(TilaDB.aikaleima)
    ).all()
    tilamuutokset = []
    for t in tilat:
        tila = TilaOut.model_validate({
            "tila": t.tila,
            "aikaleima": t.aikaleima
        })
        tilamuutokset.append(tila)
    return tilamuutokset


# Tallennetaan tilamuutokset historiaan
def tallenna_tilamuutos(session: Session, anturi: AnturiDB, tila: AnturinTila):
    muutos = {
    "anturi_id": anturi.id,
    "tila": tila
    }
    tilamuutos = TilaDB.model_validate(muutos)
    session.add(tilamuutos)
    # Session commit ja refreshiä ei tehdä,
    # koska tätä apufunktiota kutsuvat funktiot hoitavat asian apufunktion suorittamisen jälkeen 


# Haetaan virhetilanteiden tarkat ajanjaksot graafien muodostamista varten
def hae_kaikki_virhetilat(session: Session):
    tilat = session.exec(select(TilaDB).order_by(TilaDB.aikaleima)).all()
    virhetilanteet: list[TilaVirheAjat] = []
    alkuajat = {}
    # Kun vastaan tulee virhetilaan mennyt anturi, laitetaan se odottelemaan alkamisajan kera dictionaryyn,
    # kunnes loopissa vastaan tulee samalla anturi_id:llä varustettu Normaali-tila.
    # Siten saadaan päättymisaika yksittäiselle virhetilanteelle.
    for t in tilat:
        if t.tila == AnturinTila.VIRHE:
            alkuajat[t.anturi_id] = t.aikaleima
        else:
            alkuaika = alkuajat.pop(t.anturi_id, None)
            if alkuaika is not None:
                loppuaika = t.aikaleima
                virhe = TilaVirheAjat.model_validate({
                    "anturi_id": t.anturi_id,
                    "alkamisaika": alkuaika,
                    "päättymisaika": loppuaika
                })
                virhetilanteet.append(virhe)
    # Loput dictionaryyn jääneet avain-arvoparit liitetään mukaan niin,
    # ettei päättymisaikaa tiedetä, koska virhetila on edelleen päällä.
    for anturi_id in alkuajat:
        alkuaika = alkuajat[anturi_id]
        loppuaika = None
        virhe = TilaVirheAjat.model_validate({
            "anturi_id": anturi_id,
            "alkamisaika": alkuaika,
            "päättymisaika": loppuaika
        })
        virhetilanteet.append(virhe)
    # Virhetilanteet vielä lopuksi alkamisajan mukaan järjestykseen
    virhetilanteet.sort(key=lambda v: v.alkamisaika)       
    return virhetilanteet

            
        