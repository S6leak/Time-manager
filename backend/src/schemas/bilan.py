"""Schéma Pydantic du bilan d'un utilisateur."""

from decimal import Decimal

from pydantic import BaseModel

from schemas.absence import AbsenceRead
from schemas.pointage import PointageRead


class Bilan(BaseModel):
    """Bilan renvoyé à un utilisateur : ses pointages, ses absences et son solde.

    Attributes
    ----------
    pointages : list[PointageRead]
        Ses pointages, du plus récent au plus ancien.
    absences : list[AbsenceRead]
        Ses absences, de la plus récente à la plus ancienne.
    solde_conges : Decimal
        Jours de congés restants.
    """

    pointages: list[PointageRead]
    absences: list[AbsenceRead]
    solde_conges: Decimal
