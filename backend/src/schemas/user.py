"""Schémas Pydantic des utilisateurs : ce que l'API accepte et ce qu'elle renvoie."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, field_validator

from models.enums import Role


def texte_lower(value: str) -> str:
    """Met un texte en minuscules.

    Parameters
    ----------
    value : str
        Le texte à convertir.

    Returns
    -------
    str
        Le texte en minuscules.
    """
    return value.lower()


# Nom ou prénom : même longueur maximale que la colonne en base (VARCHAR(100)).
Identite = Annotated[str, Field(min_length=1, max_length=100)]

# E-mail valide, mis en minuscules : Alice@Mail.fr et alice@mail.fr sont un seul compte.
Email = Annotated[EmailStr, Field(max_length=254), AfterValidator(texte_lower)]

# Téléphone en texte (garde le 0 initial et le +33), longueur de la colonne en base.
Telephone = Annotated[str, Field(min_length=6, max_length=20)]

# Adresse de la photo de profil, longueur de la colonne en base.
PhotoProfil = Annotated[str, Field(max_length=500)]

# Solde de congés en jours : positif, 999,99 au plus comme la colonne NUMERIC(5, 2).
Solde = Annotated[Decimal, Field(ge=0, max_digits=5, decimal_places=2)]


class UserBase(BaseModel):
    """Champs communs aux schémas d'utilisateur, jamais utilisé seul.

    Attributes
    ----------
    nom : str
        Nom de famille, de 1 à 100 caractères.
    prenom : str
        Prénom, de 1 à 100 caractères.
    mail : str
        Adresse e-mail valide, 254 caractères au plus, enregistrée en minuscules.
        Doit être celle du compte Microsoft : c'est elle qui relie la connexion à l'utilisateur.
    telephone : str or None
        Numéro de téléphone, de 6 à 20 caractères, facultatif.
    photo_profil : str or None
        Adresse de la photo de profil, facultative.
    """

    nom: Identite
    prenom: Identite
    mail: Email
    telephone: Telephone | None = None
    photo_profil: PhotoProfil | None = None


class UserCreate(UserBase):
    """Données reçues pour créer un utilisateur (réservé à l'admin).

    Les espaces au début et à la fin des textes sont retirés. Tout champ non
    déclaré (un ``id`` par exemple) fait refuser la requête (erreur 422).

    Attributes
    ----------
    role : Role
        ``EMPLOYE`` si non précisé.
    solde_conges : Decimal
        Solde de congés de départ, 0 si non précisé.
    equipe_id : uuid.UUID or None
        Équipe de l'utilisateur, facultative.
    """

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    role: Role = Role.EMPLOYE
    solde_conges: Solde = Decimal("0")
    equipe_id: uuid.UUID | None = None


class UserRead(UserBase):
    """Utilisateur renvoyé par l'API.

    Peut être construit directement depuis un objet ``User`` de SQLAlchemy.

    Attributes
    ----------
    id : uuid.UUID
        Identifiant unique de l'utilisateur.
    role : Role
        Rôle de l'utilisateur.
    solde_conges : Decimal
        Jours de congés restants.
    equipe_id : uuid.UUID or None
        Équipe de l'utilisateur, ``None`` s'il n'en a pas.
    desactive_le : datetime or None
        Date de désactivation, ``None`` si le compte est actif.
    """

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    role: Role
    solde_conges: Decimal
    equipe_id: uuid.UUID | None
    desactive_le: datetime | None


class UserUpdate(BaseModel):
    """Données reçues pour modifier un utilisateur : seuls les champs envoyés changent.

    Les règles sont les mêmes qu'à la création, mais chaque champ est facultatif.
    Comme pour ``UserCreate``, les espaces autour des textes sont retirés et
    tout champ non déclaré fait refuser la requête (erreur 422).
    Envoyer ``null`` efface un champ facultatif (``telephone``, ``photo_profil``,
    ``equipe_id``) et fait refuser la requête sur les autres.

    Attributes
    ----------
    nom : str or None
        Nouveau nom de famille, ``None`` s'il n'est pas modifié.
    prenom : str or None
        Nouveau prénom, ``None`` s'il n'est pas modifié.
    mail : str or None
        Nouveau e-mail, ``None`` s'il n'est pas modifié.
    telephone : str or None
        Nouveau téléphone, ``None`` pour l'effacer.
    photo_profil : str or None
        Nouvelle photo de profil, ``None`` pour l'effacer.
    role : Role or None
        Nouveau rôle (nommer ou retirer un manager), ``None`` s'il n'est pas modifié.
    solde_conges : Decimal or None
        Nouveau solde de congés, ``None`` s'il n'est pas modifié.
    equipe_id : uuid.UUID or None
        Nouvelle équipe, ``None`` pour retirer l'utilisateur de son équipe.
    """

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: Identite | None = None
    prenom: Identite | None = None
    mail: Email | None = None
    telephone: Telephone | None = None
    photo_profil: PhotoProfil | None = None
    role: Role | None = None
    solde_conges: Solde | None = None
    equipe_id: uuid.UUID | None = None

    @field_validator("nom", "prenom", "mail", "role", "solde_conges")
    @classmethod
    def refuser_null(cls, value: object) -> object:
        """Refuse un ``null`` explicite sur les champs obligatoires en base.

        Un champ absent de la requête n'est pas contrôlé : Pydantic ne passe pas
        les valeurs par défaut dans les validateurs. ``telephone``, ``photo_profil``
        et ``equipe_id`` ne sont pas concernés : ``null`` sert à les effacer.

        Parameters
        ----------
        value : object
            Valeur envoyée, déjà validée par le type du champ.

        Returns
        -------
        object
            La même valeur, inchangée.

        Raises
        ------
        ValueError
            Si la valeur est ``None`` (l'API répond 422).
        """
        if value is None:
            raise ValueError("Ce champ est obligatoire : il ne peut pas être null.")
        return value
