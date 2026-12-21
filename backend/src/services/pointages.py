"""Logique métier du pointage (diagramme de séquence « pointage »).

À écrire par l'équipe. Tant qu'une fonction lève ``NotImplementedError``,
la route qui l'appelle répond 500.
"""

from sqlalchemy.orm import Session

from models.pointage import Pointage
from models.user import User


def pointer_arrivee(session: Session, utilisateur: User) -> Pointage:
    """Ouvre un pointage à l'heure actuelle.

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Utilisateur connecté.

    Returns
    -------
    Pointage
        Le pointage créé, enregistré en base, sans sortie.

    Raises
    ------
    HTTPException
        409 si l'utilisateur a déjà un pointage sans sortie.
    """
    raise NotImplementedError


def pointer_sortie(session: Session, utilisateur: User) -> Pointage:
    """Ferme le pointage ouvert de l'utilisateur à l'heure actuelle.

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Utilisateur connecté.

    Returns
    -------
    Pointage
        Le pointage clôturé, enregistré en base.

    Raises
    ------
    HTTPException
        409 si l'utilisateur n'a aucun pointage ouvert.
    """
    raise NotImplementedError
