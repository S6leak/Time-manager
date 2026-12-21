"""Connexion à la base de données : engine, sessions et classe de base des modèles."""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Classe mère de tous les modèles : chaque classe qui en hérite devient une table."""

    pass


def get_session():
    """Fournit une session de base de données à une route, puis la ferme.

    S'utilise avec ``Depends(get_session)`` : une nouvelle session est ouverte
    pour chaque requête et fermée à la fin, même si la route lève une erreur.

    Yields
    ------
    Session
        La session SQLAlchemy de la requête en cours.
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
