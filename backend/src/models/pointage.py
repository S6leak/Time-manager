"""Modèle de la table des pointages."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from database.db import Base


class Pointage(Base):
    """Une arrivée et, une fois pointée, la sortie correspondante.

    Attributes
    ----------
    id : uuid.UUID
        Identifiant unique, généré automatiquement (UUID v7) à l'insertion en base.
    user_id : uuid.UUID
        Utilisateur qui a pointé. Ses pointages ne sont supprimés qu'à la purge
        définitive de son compte, un an après sa désactivation.
    arrivee : datetime
        Heure d'arrivée, avec fuseau horaire.
    sortie : datetime or None
        Heure de sortie, ``None`` tant que la sortie n'est pas pointée (pointage « ouvert »).
    """

    __tablename__ = "pointages"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    arrivee: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    sortie: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
