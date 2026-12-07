"""Routes de l'API pour les absences : demande, annulation, décision et historique."""

import uuid

from fastapi import APIRouter, status
from sqlalchemy import select

from dependencies import ManagerOuAdmin, SessionDep, UtilisateurCourant
from models.absence import Absence
from schemas.absence import AbsenceCreate, AbsenceDecision, AbsenceRead
from services import absences

router = APIRouter(prefix="/absences", tags=["absences"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def demander_absence(
    absence_data: AbsenceCreate, utilisateur: UtilisateurCourant, session: SessionDep
) -> AbsenceRead:
    """Demande une absence pour l'utilisateur connecté.

    Répond 201 avec la demande en attente, 422 si les dates sont incohérentes
    ou si le solde de congés est insuffisant.

    Parameters
    ----------
    absence_data : AbsenceCreate
        Dates, raison et commentaire, déjà validés par FastAPI.
    utilisateur : User
        Utilisateur connecté.
    session : Session
        Session de base de données de la requête.

    Returns
    -------
    AbsenceRead
        La demande créée, à l'état ``EN_ATTENTE``.
    """
    return absences.demander_absence(session, utilisateur, absence_data)


@router.get("/me")
def get_my_absences(utilisateur: UtilisateurCourant, session: SessionDep) -> list[AbsenceRead]:
    """Liste les absences de l'utilisateur connecté, de la plus récente à la plus ancienne.

    Parameters
    ----------
    utilisateur : User
        Utilisateur connecté.
    session : Session
        Session de base de données de la requête.

    Returns
    -------
    list[AbsenceRead]
        Ses absences, vide s'il n'en a aucune.
    """
    return session.scalars(
        select(Absence)
        .where(Absence.user_id == utilisateur.id)
        .order_by(Absence.date_debut.desc())
    ).all()


@router.delete("/{absence_id}", status_code=status.HTTP_204_NO_CONTENT)
def annuler_absence(
    absence_id: uuid.UUID, utilisateur: UtilisateurCourant, session: SessionDep
) -> None:
    """Annule une demande d'absence encore en attente de l'utilisateur connecté.

    Répond 204 sans contenu, 404 si l'absence n'existe pas ou n'est pas à lui,
    409 si elle a déjà été traitée.

    Parameters
    ----------
    absence_id : uuid.UUID
        Absence à annuler, lue dans l'adresse.
    utilisateur : User
        Utilisateur connecté.
    session : Session
        Session de base de données de la requête.
    """
    absences.annuler_absence(session, utilisateur, absence_id)


@router.patch("/{absence_id}")
def traiter_absence(
    absence_id: uuid.UUID,
    decision: AbsenceDecision,
    utilisateur: ManagerOuAdmin,
    session: SessionDep,
) -> AbsenceRead:
    """Accepte ou refuse une demande d'absence (manager de l'équipe ou admin).

    Répond 200 avec l'absence traitée, 403 si ce n'est pas son équipe, 404 si
    l'absence n'existe pas, 409 si elle est déjà traitée ou si le solde est
    devenu insuffisant.

    Parameters
    ----------
    absence_id : uuid.UUID
        Absence à traiter, lue dans l'adresse.
    decision : AbsenceDecision
        ``ACCEPTEE`` ou ``REFUSEE``.
    utilisateur : User
        Manager ou admin connecté.
    session : Session
        Session de base de données de la requête.

    Returns
    -------
    AbsenceRead
        L'absence avec son nouvel état.
    """
    return absences.traiter_absence(session, utilisateur, absence_id, decision.etat)
