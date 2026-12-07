"""Modèle de la table des absences."""

import uuid
from datetime import date

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from database.db import Base
from models.enums import EtatAbsence, RaisonAbsence


class Absence(Base):
    """Demande d'absence d'un utilisateur.

    Attributes
    ----------
    id : uuid.UUID
        Identifiant unique, généré automatiquement (UUID v7) à l'insertion en base.
    user_id : uuid.UUID
        Utilisateur qui demande l'absence. Ses absences ne sont supprimées qu'à la
        purge définitive de son compte, un an après sa désactivation.
    date_debut : date
        Premier jour d'absence.
    date_fin : date
        Dernier jour d'absence.
    raison : RaisonAbsence
        Motif de l'absence.
    etat : EtatAbsence
        ``EN_ATTENTE`` à la création, puis ``ACCEPTEE`` ou ``REFUSEE``.
    commentaire : str or None
        Précision libre de l'employé.
    """

    __tablename__ = "absences"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    date_debut: Mapped[date]
    date_fin: Mapped[date]
    raison: Mapped[RaisonAbsence]
    etat: Mapped[EtatAbsence] = mapped_column(default=EtatAbsence.EN_ATTENTE)
    commentaire: Mapped[str | None] = mapped_column(String(500))
