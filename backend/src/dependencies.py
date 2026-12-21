"""Dépendances partagées par les routes : session de base, utilisateur connecté, rôles."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from database.db import get_session
from models.enums import Role
from models.user import User
from services import auth

# Session de base de données, ouverte pour chaque requête puis refermée (voir get_session).
SessionDep = Annotated[Session, Depends(get_session)]

# Lit l'en-tête « Authorization: Bearer <jeton> » ; répond 401 s'il manque.
schema_bearer = HTTPBearer()


def get_utilisateur_courant(
    identifiants: Annotated[HTTPAuthorizationCredentials, Depends(schema_bearer)],
    session: SessionDep,
) -> User:
    """Renvoie l'utilisateur connecté, à partir du jeton de la requête.

    Parameters
    ----------
    identifiants : HTTPAuthorizationCredentials
        Contenu de l'en-tête ``Authorization``, lu par ``HTTPBearer``.
    session : Session
        Session de base de données de la requête.

    Returns
    -------
    User
        L'utilisateur à qui appartient le jeton.
    """
    return auth.utilisateur_depuis_jeton(session, identifiants.credentials)


# Utilisateur connecté, quel que soit son rôle.
UtilisateurCourant = Annotated[User, Depends(get_utilisateur_courant)]


def exiger_role(*roles: Role) -> Callable[[User], User]:
    """Fabrique une dépendance qui n'accepte que certains rôles.

    Parameters
    ----------
    *roles : Role
        Rôles autorisés.

    Returns
    -------
    Callable[[User], User]
        Dépendance qui renvoie l'utilisateur connecté, ou répond 403.
    """

    def verifier_role(utilisateur: UtilisateurCourant) -> User:
        """Laisse passer l'utilisateur connecté si son rôle est autorisé.

        Parameters
        ----------
        utilisateur : User
            Utilisateur connecté.

        Returns
        -------
        User
            Le même utilisateur.

        Raises
        ------
        HTTPException
            403 si son rôle n'est pas autorisé.
        """
        if utilisateur.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas le droit de faire cette action.",
            )
        return utilisateur

    return verifier_role


# Utilisateur connecté avec le rôle ADMIN.
Admin = Annotated[User, Depends(exiger_role(Role.ADMIN))]

# Utilisateur connecté avec le rôle MANAGER ou ADMIN (l'admin hérite du manager).
ManagerOuAdmin = Annotated[User, Depends(exiger_role(Role.MANAGER, Role.ADMIN))]
