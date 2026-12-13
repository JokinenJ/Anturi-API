from fastapi import HTTPException, status
from .models import AnturiIn, AnturiDB, AnturiTiedotOut, MittausDB, MittausOut, LohkoDB, TilaIn
from .tilat_crud import tallenna_tilamuutos
from sqlmodel import Session, select
from datetime import datetime


# Haetaan kaikki anturit (tunniste, lohko, tila)
def hae_kaikki_anturit(session: Session):
    return session.exec(select(AnturiDB)).all()


# Näytetään yksittäisen anturin kaikki tiedot (tunniste, lohko, tila ja mitta-arvot ajanhetkille)
def hae_anturin_tiedot(session: Session, anturi_id: int, alkuaika: datetime | None = None, loppuaika: datetime | None = None):    
    anturi = session.get(AnturiDB, anturi_id)
    # Varmistetaan, että anturi on olemassa
    if not anturi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Anturia ID:llä {anturi_id} ei löydy."
        )
    # Jos ajankohdat on määritetty, varmistetaan ettei niissä ole ristiriitaisuuksia
    if alkuaika is not None and loppuaika is not None and alkuaika > loppuaika:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=f"Alkuaika ei voi olla loppuaikaa myöhemmin."
            )
    # Haetaan 10 edellistä tulosta, jos ajankohtia ei ole määritelty
    if alkuaika is None and loppuaika is None:
        mittaukset = session.exec(
            select(MittausDB)
            .where(MittausDB.anturi_id == anturi_id)
            .order_by(MittausDB.aikaleima.desc())
            .limit(10)
        ).all()
    # Jos alkuaikaa ei määritetä, haetaan tulokset aikaväliltä: ensimmäinen tulos => määritetty loppuaika    
    elif alkuaika is None:
        mittaukset = session.exec(
            select(MittausDB)
            .where(MittausDB.anturi_id == anturi_id)
            .where(MittausDB.aikaleima <= loppuaika)
            .order_by(MittausDB.aikaleima)
        ).all()
    # Jos loppuaikaa ei määritetä, haetaan tulokset aikaväliltä: määritetty alkuaika => viimeisin tulos    
    elif loppuaika is None:
        mittaukset = session.exec(
            select(MittausDB)
            .where(MittausDB.anturi_id == anturi_id)
            .where(MittausDB.aikaleima >= alkuaika)
            .order_by(MittausDB.aikaleima)
        ).all()
    # Haetaan tulokset määritellyltä aikaväliltä
    else:
        mittaukset = session.exec(
            select(MittausDB)
            .where(MittausDB.anturi_id == anturi_id)
            .where(MittausDB.aikaleima >= alkuaika)
            .where(MittausDB.aikaleima <= loppuaika)
            .order_by(MittausDB.aikaleima)
        ).all()
    
    tulokset = []
    for m in mittaukset:
        tulos = MittausOut.model_validate({
            "id": m.id,
            "arvo": m.arvo,
            "aikaleima": m.aikaleima
        })
        tulokset.append(tulos)
    anturin_tiedot = AnturiTiedotOut.model_validate({
        "id": anturi.id,
        "lohko_id": anturi.lohko_id,
        "tila": anturi.tila,
        "mittaukset": tulokset
    })
    return anturin_tiedot


# Lisätään uusi anturi järjestelmään
def luo_uusi_anturi(session: Session, anturi_in: AnturiIn):
    # Varmistetaan, että lohko on olemassa
    lohko = session.get(LohkoDB, anturi_in.lohko_id)
    if not lohko:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Lohkoa ID:llä {anturi_in.lohko_id} ei löydy. Anturin luonti epäonnistui."
        )
    anturi = AnturiDB.model_validate(anturi_in)
    session.add(anturi)
    # flush() vie muutokset tietokantaan jo ennen commitia, jotta tallenna_tilamuutos -funktio saa anturin ID:n käyttöönsä.
    # Silti vasta session.commit() vahvistaa muutokset pysyvästi
    session.flush()
    # Tallennetaan tilamuutos historiaan
    tallenna_tilamuutos(session, anturi, anturi.tila)
    session.commit()
    session.refresh(anturi)
    return anturi


# Muutetaan anturin lohkoa
def muuta_anturin_lohkoa(session: Session, anturi_id: int, lohko_id: int):
    anturi = session.get(AnturiDB, anturi_id)
    # Varmistetaan, että anturi on olemassa
    if not anturi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Anturia ID:llä {anturi_id} ei löydy. Lohkon muuttaminen epäonnistui."
        )
    lohko = session.get(LohkoDB, lohko_id)
    # Varmistetaan, että lohko on olemassa
    if not lohko:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Lohkoa ID:llä {lohko_id} ei löydy. Lohkon muuttaminen epäonnistui."
        )
    anturi.lohko_id = lohko_id
    session.commit()
    session.refresh(anturi)
    return anturi


# Muutetaan anturin tilaa
def muuta_anturin_tilaa(session: Session, anturi_id: int, tila_in: TilaIn): 
    anturi = session.get(AnturiDB, anturi_id)
    # Varmistetaan, että anturi on olemassa
    if not anturi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Anturia ID:llä {anturi_id} ei löydy. Tilan muuttaminen epäonnistui."
        )
    # Varmistetaan, että syötetty tila on eri kuin edellinen, ettei synny tilannetta esim. (Normaali => Normaali => uusi kirjaus ja aikaleima, vaikka tila ei ole muuttunut)
    if anturi.tila == tila_in.tila:
        raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=f"Anturin tila on jo: {anturi.tila.value}. Tilan muuttaminen epäonnistui."
            )
    anturi.tila = tila_in.tila
    # Tallennetaan tilamuutos historiaan
    tallenna_tilamuutos(session, anturi, anturi.tila)
    session.commit()
    session.refresh(anturi)
    return anturi