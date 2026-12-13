from fastapi import APIRouter, status, Depends
from sqlmodel import Session
from datetime import datetime

from ..database import anturit_crud
from ..database.models import AnturiIn, AnturiOut, AnturiTiedotOut, LohkoID, TilaIn
from ..database.database import get_session

router = APIRouter(prefix="/anturit", tags=["anturit"])

# Kaikkien anturien hakeminen
@router.get("", response_model=list[AnturiOut])
def hae_kaikki_anturit(*, session: Session = Depends(get_session)):
    return anturit_crud.hae_kaikki_anturit(session)

# Yksittäisen anturin kaikki tiedot
@router.get("/{anturi_id}", response_model=AnturiTiedotOut)
def hae_anturin_tiedot(*, session: Session = Depends(get_session), anturi_id: int, alkuaika: datetime | None = None, loppuaika: datetime | None = None):
    return anturit_crud.hae_anturin_tiedot(session, anturi_id, alkuaika, loppuaika)

# Uuden anturin lisääminen
@router.post("", response_model=AnturiOut, status_code=status.HTTP_201_CREATED)
def luo_uusi_anturi(*, session: Session = Depends(get_session), anturi_in: AnturiIn):
    return anturit_crud.luo_uusi_anturi(session, anturi_in)

# Anturin lohkon muuttaminen
@router.patch("/{anturi_id}/lohko", response_model=AnturiOut, status_code=status.HTTP_200_OK)
def muuta_anturin_lohkoa(*, session: Session = Depends(get_session), anturi_id: int, lohko_id: LohkoID):
    return anturit_crud.muuta_anturin_lohkoa(session, anturi_id, lohko_id.lohko_id)

# Anturin tilan muuttaminen
@router.patch("/{anturi_id}/tila", response_model=AnturiOut, status_code=status.HTTP_200_OK)
def muuta_anturin_tilaa(*, session: Session = Depends(get_session), anturi_id: int, tila_in: TilaIn):
    return anturit_crud.muuta_anturin_tilaa(session, anturi_id, tila_in)



    
