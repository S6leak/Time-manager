"""Modèle de la table des utilisateurs."""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from database.db import Base
from models.enums import Role


class User(Base):
    """Utilisateur de l'application : employé, manager ou admin selon son rôle.

    Pas de mot de passe : la connexion passe par Microsoft, et l'utilisateur est
    retrouvé grâce à l'e-mail contenu dans le jeton Microsoft.

    Un utilisateur « supprimé » est en réalité désactivé : sa ligne reste en
    base pendant un an (durée de conservation des relevés du temps de travail),
    ce qui permet de le réactiver. Le script ``purger_desactives`` le supprime
    ensuite pour de bon, avec ses pointages et ses absences.

    Attributes
    ----------
    id : uuid.UUID
        Identifiant unique, généré automatiquement (UUID v7) à l'insertion en base.
    nom : str
        Nom de famille.
    prenom : str
        Prénom.
    mail : str
        Adresse e-mail, unique : deux utilisateurs ne peuvent pas avoir la même.
    telephone : str or None
        Numéro de téléphone, gardé en texte pour conserver le 0 initial et le ``+33``.
    photo_profil : str or None
        Adresse (URL ou chemin) de la photo de profil.
    solde_conges : Decimal
        Jours de congés restants. ``Numeric`` plutôt que ``float``, qui est imprécis.
    role : Role
        ``EMPLOYE`` par défaut.
    equipe_id : uuid.UUID or None
        Équipe dont l'utilisateur est membre. Remis à ``None`` si l'équipe est
        supprimée, ou si l'utilisateur est désactivé.
    desactive_le : datetime or None
        Date de désactivation, ``None`` tant que le compte est actif.
    """

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid7)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    mail: Mapped[str] = mapped_column(String(254), unique=True)
    telephone: Mapped[str | None] = mapped_column(String(20))
    photo_profil: Mapped[str | None] = mapped_column(String(500))
    solde_conges: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0"))
    role: Mapped[Role] = mapped_column(default=Role.EMPLOYE)
    equipe_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("equipes.id", ondelete="SET NULL")
    )
    desactive_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
