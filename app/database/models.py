from datetime import datetime, timezone
from enum import Enum
from sqlmodel import SQLModel, Relationship, Field


# Anturin tilat rajataan Enumilla selkeästi kahteen vaihtoehtoon
class AnturinTila(str, Enum):
    NORMAALI = "Normaali"
    VIRHE = "Virhe"


# Anturi
class AnturiBase(SQLModel):    
    lohko_id: int

class AnturiIn(AnturiBase):
    pass

class AnturiDB(AnturiBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    lohko_id: int = Field(foreign_key="lohkodb.id")
    tila: AnturinTila = Field(default=AnturinTila.NORMAALI)
    lohko: "LohkoDB" = Relationship(back_populates="anturit")
    tilamuutokset: list["TilaDB"] = Relationship(back_populates="anturi")
    mittaustulokset: list["MittausDB"] = Relationship(back_populates="anturi")

class AnturiOut(SQLModel):
    id: int
    lohko_id: int
    tila: AnturinTila

class AnturiTiedotOut(SQLModel):
    id: int
    lohko_id: int
    tila: AnturinTila
    mittaukset: list["MittausOut"]


# Lohko
class LohkoBase(SQLModel):
    # Lohkon nimessä vähintään yksi merkki
    nimi: str = Field(min_length=1)

class LohkoIn(LohkoBase):
    pass

class LohkoDB(LohkoBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    anturit: list["AnturiDB"] = Relationship(back_populates="lohko")

class LohkoOut(SQLModel):
    id: int
    nimi: str

class LohkoAnturitOut(SQLModel):
    id: int
    tila: AnturinTila
    arvo: float | None
    aikaleima: datetime | None

class LohkoID(SQLModel):
    lohko_id: int


# Tilamuutokset
class TilaBase(SQLModel):
    tila: AnturinTila

class TilaIn(TilaBase):
    pass

class TilaDB(TilaBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    # Default_factory kutsuu lambda-funktiota aikaleiman muodostamiseksi aina uuden olion luomisen yhteydessä.
    # Muuten aikaleima annettaisiin vain kerran mallia määritettäessä,
    # ja kaikki tila-oliot saisivat saman aikaleiman.
    aikaleima: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    anturi_id: int = Field(foreign_key="anturidb.id")
    anturi: AnturiDB | None = Relationship(back_populates="tilamuutokset")

class TilaOut(SQLModel):
    tila: AnturinTila
    aikaleima: datetime

class TilaVirheAjat(SQLModel):
    anturi_id: int
    alkamisaika: datetime
    päättymisaika: datetime | None


# Mittaustulokset
class MittausBase(SQLModel):
    arvo: float

class MittausIn(MittausBase):
    pass

class MittausDB(MittausBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    # Default_factory = sama idea kuin ylempänä tilamuutoksissa
    aikaleima: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    anturi_id: int = Field(foreign_key="anturidb.id")
    anturi: AnturiDB | None = Relationship(back_populates="mittaustulokset")

class MittausOut(SQLModel):
    id: int
    arvo: float
    aikaleima: datetime


