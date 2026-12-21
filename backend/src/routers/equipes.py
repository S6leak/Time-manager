"""Routes de l'API pour les équipes : gestion, membres, présences et absences."""

import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from dependencies import Admin, ManagerOuAdmin, SessionDep, UtilisateurCourant
from models.absence import Absence
from models.enums import EtatAbsence
from models.equipe import Equipe
from models.pointage import Pointage
from models.user import User
from schemas.absence import AbsenceRead
from schemas.equipe import EquipeCreate, EquipeRead, EquipeUpdate
from schemas.pointage import PointageRead
from schemas.user import UserRead
from services import equipes

router = APIRouter(prefix="/equipes", tags=["equipes"])

CONFLIT_EQUIPE = "Ce nom d'équipe est déjà pris, ou ce manager gère déjà une équipe."


def get_equipe_ou_404(session: Session, equipe_id: uuid.UUID) -> Equipe:
    """Charge une équipe, ou répond 404 si elle n'existe pas.

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    equipe_id : uuid.UUID
        Identifiant de l'équipe.

    Returns
    -------
    Equipe
        L'équipe trouvée.

    Raises
    ------
    HTTPException
        404 si aucune équipe n'a cet identifiant.
    """
    equipe = session.get(Equipe, equipe_id)
    if equipe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucune équipe trouvée."
        )
    return equipe


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_equipe(equipe_data: EquipeCreate, session: SessionDep, admin: Admin) -> EquipeRead:
    """Crée une équipe (réservé à l'admin).

    Répond 201 avec l'équipe créée, 404 si le manager n'existe pas, 409 si le
    nom est pris ou si le manager gère déjà une équipe, 422 s'il n'a pas le
    rôle ``MANAGER``.

    Parameters
    ----------
    equipe_data : EquipeCreate
        Nom et manager, déjà validés par FastAPI.
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.

    Returns
    -------
    EquipeRead
        L'équipe enregistrée, avec son identifiant.

    Raises
    ------
    HTTPException
        409 si le nom est pris ou si le manager gère déjà une équipe.
    """
    equipes.verifier_manager(session, equipe_data.manager_id)
    equipe = Equipe(**equipe_data.model_dump())
    session.add(equipe)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=CONFLIT_EQUIPE) from None
    session.refresh(equipe)
    return equipe


@router.get("/")
def get_equipes(session: SessionDep, admin: Admin) -> list[EquipeRead]:
    """Liste toutes les équipes (réservé à l'admin).

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.

    Returns
    -------
    list[EquipeRead]
        Toutes les équipes, par ordre alphabétique.
    """
    return session.scalars(select(Equipe).order_by(Equipe.nom)).all()


@router.get("/{equipe_id}")
def get_equipe(
    equipe_id: uuid.UUID, session: SessionDep, utilisateur: UtilisateurCourant
) -> EquipeRead:
    """Renvoie une équipe à partir de son identifiant.

    Répond 200 avec l'équipe, 404 si elle n'existe pas.

    Parameters
    ----------
    equipe_id : uuid.UUID
        Identifiant de l'équipe, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Utilisateur connecté.

    Returns
    -------
    EquipeRead
        L'équipe trouvée.
    """
    return get_equipe_ou_404(session, equipe_id)


@router.patch("/{equipe_id}")
def update_equipe(
    equipe_id: uuid.UUID, equipe_data: EquipeUpdate, session: SessionDep, admin: Admin
) -> EquipeRead:
    """Renomme une équipe ou change son manager (réservé à l'admin).

    Répond 200 avec l'équipe à jour, 404 si l'équipe ou le nouveau manager
    n'existe pas, 409 si le nom est pris ou si le manager gère déjà une
    équipe, 422 s'il n'a pas le rôle ``MANAGER``.

    Parameters
    ----------
    equipe_id : uuid.UUID
        Identifiant de l'équipe, lu dans l'adresse.
    equipe_data : EquipeUpdate
        Champs à modifier, déjà validés par FastAPI.
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.

    Returns
    -------
    EquipeRead
        L'équipe après modification.

    Raises
    ------
    HTTPException
        409 si le nom est pris ou si le manager gère déjà une équipe.
    """
    equipe = get_equipe_ou_404(session, equipe_id)
    champs_envoyes = equipe_data.model_dump(exclude_unset=True)
    if "manager_id" in champs_envoyes:
        equipes.verifier_manager(session, champs_envoyes["manager_id"])
    for cle, nouvelle_valeur in champs_envoyes.items():
        setattr(equipe, cle, nouvelle_valeur)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=CONFLIT_EQUIPE) from None
    session.refresh(equipe)
    return equipe


@router.delete("/{equipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_equipe(equipe_id: uuid.UUID, session: SessionDep, admin: Admin) -> None:
    """Supprime une équipe (réservé à l'admin). Ses membres n'ont plus d'équipe.

    Répond 204 sans contenu, 404 si l'équipe n'existe pas.

    Parameters
    ----------
    equipe_id : uuid.UUID
        Identifiant de l'équipe, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    admin : User
        Admin connecté.
    """
    equipe = get_equipe_ou_404(session, equipe_id)
    session.delete(equipe)
    session.commit()


@router.get("/{equipe_id}/membres")
def get_membres(
    equipe_id: uuid.UUID, session: SessionDep, utilisateur: ManagerOuAdmin
) -> list[UserRead]:
    """Liste les membres d'une équipe (son manager ou un admin).

    Répond 200 avec la liste, 403 si ce n'est pas son équipe, 404 si l'équipe
    n'existe pas.

    Parameters
    ----------
    equipe_id : uuid.UUID
        Identifiant de l'équipe, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Manager ou admin connecté.

    Returns
    -------
    list[UserRead]
        Les membres, par ordre alphabétique de nom.
    """
    equipe = get_equipe_ou_404(session, equipe_id)
    equipes.verifier_droits_equipe(utilisateur, equipe)
    return session.scalars(
        select(User).where(User.equipe_id == equipe.id).order_by(User.nom, User.prenom)
    ).all()


@router.put("/{equipe_id}/membres/{user_id}")
def ajouter_membre(
    equipe_id: uuid.UUID, user_id: uuid.UUID, session: SessionDep, utilisateur: ManagerOuAdmin
) -> UserRead:
    """Ajoute un utilisateur à une équipe (son manager ou un admin).

    S'il était dans une autre équipe, il la quitte (une équipe au plus par
    utilisateur). Répond 200 avec l'utilisateur à jour, 403 si ce n'est pas
    son équipe, 404 si l'équipe n'existe pas, ou si l'utilisateur n'existe pas
    ou est désactivé.

    Parameters
    ----------
    equipe_id : uuid.UUID
        Identifiant de l'équipe, lu dans l'adresse.
    user_id : uuid.UUID
        Identifiant de l'utilisateur à ajouter, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Manager ou admin connecté.

    Returns
    -------
    UserRead
        L'utilisateur, avec sa nouvelle équipe.

    Raises
    ------
    HTTPException
        404 si aucun utilisateur actif n'a cet identifiant.
    """
    equipe = get_equipe_ou_404(session, equipe_id)
    equipes.verifier_droits_equipe(utilisateur, equipe)
    membre = session.get(User, user_id)
    if membre is None or membre.desactive_le is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun utilisateur actif trouvé."
        )
    membre.equipe_id = equipe.id
    session.commit()
    session.refresh(membre)
    return membre


@router.delete("/{equipe_id}/membres/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def retirer_membre(
    equipe_id: uuid.UUID, user_id: uuid.UUID, session: SessionDep, utilisateur: ManagerOuAdmin
) -> None:
    """Retire un utilisateur d'une équipe (son manager ou un admin).

    Répond 204 sans contenu, 403 si ce n'est pas son équipe, 404 si l'équipe
    n'existe pas ou si l'utilisateur n'en est pas membre.

    Parameters
    ----------
    equipe_id : uuid.UUID
        Identifiant de l'équipe, lu dans l'adresse.
    user_id : uuid.UUID
        Identifiant de l'utilisateur à retirer, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Manager ou admin connecté.

    Raises
    ------
    HTTPException
        404 si l'utilisateur n'existe pas ou n'est pas membre de cette équipe.
    """
    equipe = get_equipe_ou_404(session, equipe_id)
    equipes.verifier_droits_equipe(utilisateur, equipe)
    membre = session.get(User, user_id)
    if membre is None or membre.equipe_id != equipe.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cet utilisateur n'est pas membre de l'équipe."
        )
    membre.equipe_id = None
    session.commit()


@router.get("/{equipe_id}/pointages")
def get_presences(
    equipe_id: uuid.UUID, session: SessionDep, utilisateur: ManagerOuAdmin
) -> list[PointageRead]:
    """Liste les pointages des membres d'une équipe (son manager ou un admin).

    Répond 200 avec la liste, 403 si ce n'est pas son équipe, 404 si l'équipe
    n'existe pas.

    Parameters
    ----------
    equipe_id : uuid.UUID
        Identifiant de l'équipe, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Manager ou admin connecté.

    Returns
    -------
    list[PointageRead]
        Les pointages des membres, du plus récent au plus ancien.
    """
    equipe = get_equipe_ou_404(session, equipe_id)
    equipes.verifier_droits_equipe(utilisateur, equipe)
    return session.scalars(
        select(Pointage)
        .join(User, Pointage.user_id == User.id)
        .where(User.equipe_id == equipe.id)
        .order_by(Pointage.arrivee.desc())
    ).all()


@router.get("/{equipe_id}/absences")
def get_absences_equipe(
    equipe_id: uuid.UUID,
    session: SessionDep,
    utilisateur: ManagerOuAdmin,
    etat: EtatAbsence | None = None,
) -> list[AbsenceRead]:
    """Liste les absences des membres d'une équipe (son manager ou un admin).

    ``?etat=EN_ATTENTE`` ne garde que les demandes à traiter. Répond 200 avec
    la liste, 403 si ce n'est pas son équipe, 404 si l'équipe n'existe pas.

    Parameters
    ----------
    equipe_id : uuid.UUID
        Identifiant de l'équipe, lu dans l'adresse.
    session : Session
        Session de base de données de la requête.
    utilisateur : User
        Manager ou admin connecté.
    etat : EtatAbsence or None
        Filtre facultatif sur l'état, lu dans l'adresse.

    Returns
    -------
    list[AbsenceRead]
        Les absences des membres, de la plus récente à la plus ancienne.
    """
    equipe = get_equipe_ou_404(session, equipe_id)
    equipes.verifier_droits_equipe(utilisateur, equipe)
    requete = (
        select(Absence)
        .join(User, Absence.user_id == User.id)
        .where(User.equipe_id == equipe.id)
        .order_by(Absence.date_debut.desc())
    )
    if etat is not None:
        requete = requete.where(Absence.etat == etat)
    return session.scalars(requete).all()
