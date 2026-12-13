from fastapi import APIRouter, status, Depends
from sqlmodel import Session

from ..database import lohkot_crud
from ..database.models import LohkoIn, LohkoOut, LohkoAnturitOut
from ..database.database import get_session

router = APIRouter(prefix="/lohkot", tags=["lohkot"])

# Tiettyyn lohkoon kuuluvien anturien hakeminen
@router.get("/{lohko_id}/anturit", response_model=list[LohkoAnturitOut])
def hae_lohkon_anturit(*, session: Session = Depends(get_session), lohko_id: int):
    return lohkot_crud.hae_lohkon_anturit(session, lohko_id)

# Uuden lohkon luominen
@router.post("", response_model=LohkoOut, status_code=status.HTTP_201_CREATED)
def luo_uusi_lohko(*, session: Session = Depends(get_session), lohko_in: LohkoIn):
    return lohkot_crud.luo_uusi_lohko(session, lohko_in)