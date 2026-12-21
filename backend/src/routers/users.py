"""Routes de l'API pour les utilisateurs : création, lecture, modification, désactivation."""

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from dependencies import Admin, SessionDep, UtilisateurCourant
from models.absence import Absence
from models.equipe import Equipe
from models.pointage import Pointage
from models.user import User
from schemas.bilan import Bilan
from schemas.user import UserCreate, UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, session: SessionDep, admin: Admin) -> UserRead:
    """Crée un utilisateur (réservé à l'admin).

    Répond 201 avec l'utilisateur créé, 409 si l'e-mail est déjà utilisé ou si
    l'équipe n'existe pas, 422 si les données envoyées sont invalides.

    Parameters
    ----------
    user_data : UserCreate
        Données envoyées par le client, déjà validées par FastAPI.
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.

    Returns
    -------
    UserRead
        L'utilisateur enregistré, avec son identifiant.

    Raises
    ------
    HTTPException
        409 si un utilisateur a déjà cet e-mail, ou si l'équipe n'existe pas.
    """
    user = User(**user_data.model_dump())
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cet e-mail est déjà utilisé, ou l'équipe n'existe pas."
        ) from None
    session.refresh(user)
    return user


@router.get("/")
def get_users(
    session: SessionDep, admin: Admin, desactives: bool = False
) -> list[UserRead]:
    """Liste les utilisateurs actifs, ou les désactivés (réservé à l'admin).

    Répond 200 avec la liste, vide s'il n'y a aucun utilisateur.
    ``GET /users?desactives=true`` liste les comptes désactivés, pour
    retrouver celui à réactiver.

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.
    desactives : bool, optional
        ``True`` pour lister les comptes désactivés. ``False`` par défaut.

    Returns
    -------
    list[UserRead]
        Les utilisateurs demandés.
    """
    if desactives:
        filtre = User.desactive_le.is_not(None)
    else:
        filtre = User.desactive_le.is_(None)
    return session.scalars(select(User).where(filtre).order_by(User.id)).all()


@router.get("/me")
def get_me(utilisateur: UtilisateurCourant) -> UserRead:
    """Renvoie le profil de l'utilisateur connecté.

    Parameters
    ----------
    utilisateur : User
        Utilisateur connecté.

    Returns
    -------
    UserRead
        Son profil.
    """
    return utilisateur


@router.get("/me/bilan")
def get_my_bilan(utilisateur: UtilisateurCourant, session: SessionDep) -> Bilan:
    """Renvoie le bilan de l'utilisateur connecté : pointages, absences et solde.

    Parameters
    ----------
    utilisateur : User
        Utilisateur connecté.
    session : Session
        Session de base de données de la requête.

    Returns
    -------
    Bilan
        Ses pointages et ses absences, du plus récent au plus ancien, et son solde.
    """
    pointages = session.scalars(
        select(Pointage)
        .where(Pointage.user_id == utilisateur.id)
        .order_by(Pointage.arrivee.desc())
    ).all()
    absences = session.scalars(
        select(Absence)
        .where(Absence.user_id == utilisateur.id)
        .order_by(Absence.date_debut.desc())
    ).all()
    return Bilan(
        pointages=pointages, absences=absences, solde_conges=utilisateur.solde_conges
    )


@router.get("/{user_id}")
def get_user(user_id: uuid.UUID, session: SessionDep, admin: Admin) -> UserRead:
    """Renvoie un utilisateur à partir de son identifiant (réservé à l'admin).

    Répond 200 avec l'utilisateur, 404 s'il n'existe pas, 422 si
    l'identifiant n'est pas un UUID valide.

    Parameters
    ----------
    user_id : uuid.UUID
        Identifiant de l'utilisateur, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.

    Returns
    -------
    UserRead
        L'utilisateur trouvé.

    Raises
    ------
    HTTPException
        404 si aucun utilisateur n'a cet identifiant.
    """
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun utilisateur trouvé."
        )
    return user


@router.patch("/{user_id}")
def update_user(
    user_id: uuid.UUID, user_data: UserUpdate, session: SessionDep, admin: Admin
) -> UserRead:
    """Modifie un utilisateur (réservé à l'admin) : seuls les champs envoyés changent.

    Sert aussi à nommer ou retirer un manager, en changeant ``role``.
    Répond 200 avec l'utilisateur à jour, 404 s'il n'existe pas, 409 si le
    nouvel e-mail est déjà utilisé ou si l'équipe n'existe pas, 422 si les
    données sont invalides ou si l'identifiant n'est pas un UUID valide.
    Un corps vide ne change rien.

    Parameters
    ----------
    user_id : uuid.UUID
        Identifiant de l'utilisateur à modifier, lu dans l'adresse.
    user_data : UserUpdate
        Champs à modifier, déjà validés par FastAPI.
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.

    Returns
    -------
    UserRead
        L'utilisateur après modification.

    Raises
    ------
    HTTPException
        404 si aucun utilisateur n'a cet identifiant.
        409 si un autre utilisateur a déjà cet e-mail, ou si l'équipe n'existe pas.
    """
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun utilisateur trouvé."
        )
    champs_envoyes = user_data.model_dump(exclude_unset=True)
    for cle, nouvelle_valeur in champs_envoyes.items():
        setattr(user, cle, nouvelle_valeur)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cet e-mail est déjà utilisé, ou l'équipe n'existe pas."
        ) from None
    session.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def desactiver_user(user_id: uuid.UUID, session: SessionDep, admin: Admin) -> None:
    """Désactive un utilisateur au lieu de le supprimer (réservé à l'admin).

    La ligne reste en base, avec ses pointages et ses absences : il ne peut
    plus se connecter et quitte son équipe. Il peut être réactivé pendant un an,
    puis le script ``purger_desactives`` le supprime pour de bon.
    Répond 204 sans contenu, 404 s'il n'existe pas ou s'il est déjà désactivé,
    409 s'il gère une équipe (il faut d'abord changer le manager de l'équipe).

    Parameters
    ----------
    user_id : uuid.UUID
        Identifiant de l'utilisateur à désactiver, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.

    Raises
    ------
    HTTPException
        404 si aucun utilisateur actif n'a cet identifiant.
        409 si l'utilisateur gère une équipe.
    """
    user = session.get(User, user_id)
    if user is None or user.desactive_le is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun utilisateur actif trouvé."
        )
    equipe_geree = session.scalars(select(Equipe).where(Equipe.manager_id == user.id)).first()
    if equipe_geree is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cet utilisateur gère une équipe : changez d'abord son manager."
        )
    user.desactive_le = datetime.now(UTC)
    user.equipe_id = None
    session.commit()


@router.post("/{user_id}/reactiver")
def reactiver_user(user_id: uuid.UUID, session: SessionDep, admin: Admin) -> UserRead:
    """Réactive un utilisateur désactivé (réservé à l'admin).

    Il retrouve l'accès à l'application, sans équipe : l'admin ou un manager
    doit l'ajouter de nouveau à une équipe. Répond 200 avec l'utilisateur,
    404 s'il n'existe pas, 409 s'il est déjà actif.

    Parameters
    ----------
    user_id : uuid.UUID
        Identifiant de l'utilisateur à réactiver, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.

    Returns
    -------
    UserRead
        L'utilisateur réactivé.

    Raises
    ------
    HTTPException
        404 si aucun utilisateur n'a cet identifiant.
        409 si l'utilisateur est déjà actif.
    """
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun utilisateur trouvé."
        )
    if user.desactive_le is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cet utilisateur est déjà actif."
        )
    user.desactive_le = None
    session.commit()
    session.refresh(user)
    return user
