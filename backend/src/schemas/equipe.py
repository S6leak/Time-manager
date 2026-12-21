"""Schémas Pydantic des équipes : ce que l'API accepte et ce qu'elle renvoie."""

import uuid
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

# Nom d'équipe : même longueur maximale que la colonne en base (VARCHAR(100)).
NomEquipe = Annotated[str, Field(min_length=1, max_length=100)]


class EquipeCreate(BaseModel):
    """Données reçues pour créer une équipe (réservé à l'admin).

    Attributes
    ----------
    nom : str
        Nom de l'équipe, de 1 à 100 caractères, unique.
    manager_id : uuid.UUID
        Utilisateur qui gère l'équipe.
    """

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: NomEquipe
    manager_id: uuid.UUID


class EquipeRead(BaseModel):
    """Équipe renvoyée par l'API.

    Attributes
    ----------
    id : uuid.UUID
        Identifiant unique de l'équipe.
    nom : str
        Nom de l'équipe.
    manager_id : uuid.UUID
        Manager de l'équipe.
    """

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nom: str
    manager_id: uuid.UUID


class EquipeUpdate(BaseModel):
    """Données reçues pour modifier une équipe : seuls les champs envoyés changent.

    Attributes
    ----------
    nom : str or None
        Nouveau nom, ``None`` s'il n'est pas modifié.
    manager_id : uuid.UUID or None
        Nouveau manager, ``None`` s'il n'est pas modifié.
    """

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nom: NomEquipe | None = None
    manager_id: uuid.UUID | None = None

    @field_validator("nom", "manager_id")
    @classmethod
    def refuser_null(cls, value: object) -> object:
        """Refuse un ``null`` explicite : le nom et le manager sont obligatoires en base.

        Un champ absent de la requête n'est pas contrôlé : Pydantic ne passe pas
        les valeurs par défaut dans les validateurs.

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
