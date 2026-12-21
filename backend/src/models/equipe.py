"""Modèle de la table des équipes."""

import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from database.db import Base


class Equipe(Base):
    """Équipe, gérée par un seul manager.

    Attributes
    ----------
    id : uuid.UUID
        Identifiant unique, généré automatiquement (UUID v7) à l'insertion en base.
    nom : str
        Nom de l'équipe, unique.
    manager_id : uuid.UUID
        Manager de l'équipe. Unique : un manager ne gère qu'une équipe. Un utilisateur
        qui gère une équipe ne peut pas être supprimé (la base refuse).
    """

    __tablename__ = "equipes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    nom: Mapped[str] = mapped_column(String(100), unique=True)
    # users.equipe_id pointe vers equipes et equipes.manager_id vers users : use_alter
    # crée cette clé étrangère après les deux tables, pour casser la boucle.
    manager_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", use_alter=True, name="fk_equipes_manager_id"), unique=True
    )
