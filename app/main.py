from contextlib import asynccontextmanager
from fastapi import FastAPI
from .routers import anturit, lohkot, mittaukset, tilat
from .database.database import create_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Ladataan anturitietokanta...")
    create_db()
    yield
    print("Suljetaan anturitietokanta...")

app = FastAPI(lifespan=lifespan)
app.include_router(anturit.router)
app.include_router(lohkot.router)
app.include_router(mittaukset.router)
app.include_router(tilat.router)