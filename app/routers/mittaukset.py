from fastapi import APIRouter, status, Depends
from sqlmodel import Session

from ..database import mittaukset_crud
from ..database.models import MittausIn, MittausOut
from ..database.database import get_session

router = APIRouter(prefix="/mittaukset", tags=["mittaukset"])

# Mittaustuloksen tallentaminen
@router.post("/anturit/{anturi_id}", response_model=MittausOut, status_code=status.HTTP_201_CREATED)
def tallenna_mittaus(*, session: Session = Depends(get_session), mittaus_in: MittausIn, anturi_id: int):
    return mittaukset_crud.tallenna_mittaus(session, mittaus_in, anturi_id)

# Mittaustuloksen poistaminen
@router.delete("/{mittaus_id}", status_code=status.HTTP_204_NO_CONTENT)
def poista_mittaus(*, session: Session = Depends(get_session), mittaus_id: int):
    return mittaukset_crud.poista_mittaus(session, mittaus_id)