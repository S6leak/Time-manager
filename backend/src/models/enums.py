"""Énumérations partagées par les modèles et les schémas."""

from enum import StrEnum


class Role(StrEnum):
    """Rôle d'un utilisateur. L'admin a tous les droits du manager, qui a ceux de l'employé."""

    EMPLOYE = "EMPLOYE"
    MANAGER = "MANAGER"
    ADMIN = "ADMIN"


class EtatAbsence(StrEnum):
    """État d'une demande d'absence."""

    EN_ATTENTE = "EN_ATTENTE"
    ACCEPTEE = "ACCEPTEE"
    REFUSEE = "REFUSEE"


class RaisonAbsence(StrEnum):
    """Motif d'une absence. Seules les absences ``CONGES`` sont décomptées du solde."""

    CONGES = "CONGES"
    MALADIE = "MALADIE"
    FORMATION = "FORMATION"
    AUTRE = "AUTRE"
