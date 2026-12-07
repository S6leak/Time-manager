"""Logique métier des absences (diagramme de séquence « absence »).

À écrire par l'équipe. Tant qu'une fonction lève ``NotImplementedError``,
la route qui l'appelle répond 500.
"""

import uuid

from sqlalchemy.orm import Session

from models.absence import Absence
from models.enums import EtatAbsence
from models.user import User
from schemas.absence import AbsenceCreate


def demander_absence(session: Session, utilisateur: User, donnees: AbsenceCreate) -> Absence:
    """Crée une demande d'absence en attente.

    Règles : la date de début doit être avant ou égale à la date de fin. Pour
    des congés, le solde doit couvrir les jours demandés plus les jours des
    demandes de congés déjà en attente. Le solde n'est pas encore décompté.

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Utilisateur connecté, qui demande l'absence.
    donnees : AbsenceCreate
        Dates, raison et commentaire envoyés.

    Returns
    -------
    Absence
        L'absence créée, enregistrée en base, à l'état ``EN_ATTENTE``.

    Raises
    ------
    HTTPException
        422 si les dates sont incohérentes ou si le solde de congés est insuffisant.
    """
    raise NotImplementedError


def annuler_absence(session: Session, utilisateur: User, absence_id: uuid.UUID) -> None:
    """Supprime une demande d'absence encore en attente.

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Utilisateur connecté.
    absence_id : uuid.UUID
        Absence à annuler.

    Raises
    ------
    HTTPException
        404 si l'absence n'existe pas ou n'appartient pas à l'utilisateur.
        409 si l'absence a déjà été traitée.
    """
    raise NotImplementedError


def traiter_absence(
    session: Session, utilisateur: User, absence_id: uuid.UUID, etat: EtatAbsence
) -> Absence:
    """Accepte ou refuse une demande d'absence.

    Règles : seul le manager de l'équipe de l'employé, ou un admin, peut
    décider. Une absence déjà traitée ne change plus. Si des congés sont
    acceptés, le solde est revérifié puis diminué du nombre de jours.

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Utilisateur connecté (manager ou admin).
    absence_id : uuid.UUID
        Absence à traiter.
    etat : EtatAbsence
        ``ACCEPTEE`` ou ``REFUSEE``.

    Returns
    -------
    Absence
        L'absence avec son nouvel état, enregistrée en base.

    Raises
    ------
    HTTPException
        403 si l'utilisateur n'est ni le manager de cette équipe ni admin.
        404 si l'absence n'existe pas.
        409 si l'absence est déjà traitée, ou si le solde est devenu insuffisant.
    """
    raise NotImplementedError
