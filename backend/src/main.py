"""Point d'entrée de l'API Time Manager : crée l'application et y branche les routers."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

import models  # noqa: F401  (enregistre toutes les tables avant create_all)
from database.db import Base, engine
from routers import absences, equipes, pointages, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Prépare la base au démarrage de l'API.

    Le code avant ``yield`` s'exécute au démarrage, celui après ``yield`` à l'arrêt.
    Au démarrage, les tables qui n'existent pas encore sont créées à partir des
    modèles importés. Une table qui existe déjà n'est pas modifiée.

    Parameters
    ----------
    app : FastAPI
        L'application qui démarre.

    Yields
    ------
    None
        Rend la main à FastAPI tant que l'API tourne.
    """
    Base.metadata.create_all(engine)
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(users.router)
app.include_router(equipes.router)
app.include_router(pointages.router)
app.include_router(absences.router)


@app.get("/")
def init():
    """Route de test temporaire, qui indique que l'API répond."""
    return {"init": "test"}
