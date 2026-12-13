from fastapi import APIRouter, Depends
from sqlmodel import Session

from ..database import tilat_crud
from ..database.models import AnturinTila, AnturiOut, TilaOut, TilaVirheAjat
from ..database.database import get_session

router = APIRouter(prefix="/tilat", tags=["tilat"])

# Anturien hakeminen tilan mukaan
@router.get("/anturit", response_model=list[AnturiOut])
def hae_anturit_tilan_mukaan(*, session: Session = Depends(get_session), tila: AnturinTila):
    return tilat_crud.hae_anturit_tilan_mukaan(session, tila)

# Yksittäisen anturin kaikki tilamuutokset
@router.get("/anturit/{anturi_id}", response_model=list[TilaOut])
def hae_anturin_tilamuutokset(*, session: Session = Depends(get_session), anturi_id: int):
    return tilat_crud.hae_anturin_tilamuutokset(session, anturi_id)   

# Kaikkien virhetilanteiden hakeminen ajankohtineen
@router.get("/virhetilat", response_model=list[TilaVirheAjat])
def hae_kaikki_virhetilat(*, session: Session = Depends(get_session)):
    return tilat_crud.hae_kaikki_virhetilat(session)