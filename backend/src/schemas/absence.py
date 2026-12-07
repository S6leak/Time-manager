"""Schémas Pydantic des absences : ce que l'API accepte et ce qu'elle renvoie."""

import uuid
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from models.enums import EtatAbsence, RaisonAbsence

# Commentaire libre : même longueur maximale que la colonne en base (VARCHAR(500)).
Commentaire = Annotated[str, Field(max_length=500)]


class AbsenceCreate(BaseModel):
    """Données reçues pour demander une absence.

    La vérification « début avant fin » et celle du solde de congés sont des
    règles métier : elles se font dans ``services/absences.py``.

    Attributes
    ----------
    date_debut : date
        Premier jour d'absence.
    date_fin : date
        Dernier jour d'absence.
    raison : RaisonAbsence
        Motif de l'absence.
    commentaire : str or None
        Précision libre, 500 caractères au plus.
    """

    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')

    date_debut: date
    date_fin: date
    raison: RaisonAbsence
    commentaire: Commentaire | None = None


class AbsenceRead(BaseModel):
    """Absence renvoyée par l'API.

    Attributes
    ----------
    id : uuid.UUID
        Identifiant unique de l'absence.
    user_id : uuid.UUID
        Utilisateur qui a demandé l'absence.
    date_debut : date
        Premier jour d'absence.
    date_fin : date
        Dernier jour d'absence.
    raison : RaisonAbsence
        Motif de l'absence.
    etat : EtatAbsence
        État de la demande.
    commentaire : str or None
        Précision libre.
    """

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    date_debut: date
    date_fin: date
    raison: RaisonAbsence
    etat: EtatAbsence
    commentaire: str | None


class AbsenceDecision(BaseModel):
    """Décision du manager sur une demande d'absence.

    Attributes
    ----------
    etat : {EtatAbsence.ACCEPTEE, EtatAbsence.REFUSEE}
        Nouvel état. ``EN_ATTENTE`` est refusé (erreur 422).
    """

    model_config = ConfigDict(extra='forbid')

    etat: Literal[EtatAbsence.ACCEPTEE, EtatAbsence.REFUSEE]
