"""Routes de l'API pour le pointage : arrivée, sortie et historique."""

from fastapi import APIRouter, status
from sqlalchemy import select

from dependencies import SessionDep, UtilisateurCourant
from models.pointage import Pointage
from schemas.pointage import PointageRead
from services import pointages

router = APIRouter(prefix="/pointages", tags=["pointages"])


@router.post("/arrivee", status_code=status.HTTP_201_CREATED)
def pointer_arrivee(utilisateur: UtilisateurCourant, session: SessionDep) -> PointageRead:
    """Pointe l'arrivée de l'utilisateur connecté.

    Répond 201 avec le pointage ouvert, 409 si une arrivée est déjà pointée.

    Parameters
    ----------
    utilisateur : User
        Utilisateur connecté.
    session : Session
        Session de base de données de la requête.

    Returns
    -------
    PointageRead
        Le pointage créé, sans sortie.
    """
    return pointages.pointer_arrivee(session, utilisateur)


@router.post("/sortie")
def pointer_sortie(utilisateur: UtilisateurCourant, session: SessionDep) -> PointageRead:
    """Pointe la sortie de l'utilisateur connecté.

    Répond 200 avec le pointage clôturé, 409 s'il n'y a aucune arrivée à clôturer.

    Parameters
    ----------
    utilisateur : User
        Utilisateur connecté.
    session : Session
        Session de base de données de la requête.

    Returns
    -------
    PointageRead
        Le pointage avec son heure de sortie.
    """
    return pointages.pointer_sortie(session, utilisateur)


@router.get("/me")
def get_my_pointages(utilisateur: UtilisateurCourant, session: SessionDep) -> list[PointageRead]:
    """Liste les pointages de l'utilisateur connecté, du plus récent au plus ancien.

    Parameters
    ----------
    utilisateur : User
        Utilisateur connecté.
    session : Session
        Session de base de données de la requête.

    Returns
    -------
    list[PointageRead]
        Ses pointages, vide s'il n'en a aucun.
    """
    return session.scalars(
        select(Pointage)
        .where(Pointage.user_id == utilisateur.id)
        .order_by(Pointage.arrivee.desc())
    ).all()
