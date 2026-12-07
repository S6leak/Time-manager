"""Logique métier des équipes : qui a le droit de gérer quoi.

À écrire par l'équipe. Tant qu'une fonction lève ``NotImplementedError``,
les routes qui l'appellent répondent 500.
"""

import uuid

from sqlalchemy.orm import Session

from models.equipe import Equipe
from models.user import User


def verifier_droits_equipe(utilisateur: User, equipe: Equipe) -> None:
    """Vérifie que l'utilisateur peut gérer cette équipe.

    Règle : un admin gère toutes les équipes, un manager seulement la sienne.

    Parameters
    ----------
    utilisateur : User
        Utilisateur connecté.
    equipe : Equipe
        Équipe concernée.

    Raises
    ------
    HTTPException
        403 si l'utilisateur n'a pas le droit.
    """
    raise NotImplementedError


def verifier_manager(session: Session, manager_id: uuid.UUID) -> None:
    """Vérifie qu'un utilisateur peut devenir manager d'une équipe.

    Règle : il doit exister et avoir le rôle ``MANAGER``. Qu'il ne gère pas déjà
    une autre équipe est garanti par la base (``manager_id`` unique, 409).

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    manager_id : uuid.UUID
        Utilisateur proposé comme manager.

    Raises
    ------
    HTTPException
        404 si l'utilisateur n'existe pas.
        422 s'il n'a pas le rôle ``MANAGER``.
    """
    raise NotImplementedError
