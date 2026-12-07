"""Schémas Pydantic des pointages : ce que l'API renvoie.

Pas de schéma d'entrée : pointer ne demande aucune donnée, l'heure est celle du serveur.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PointageRead(BaseModel):
    """Pointage renvoyé par l'API.

    Attributes
    ----------
    id : uuid.UUID
        Identifiant unique du pointage.
    user_id : uuid.UUID
        Utilisateur qui a pointé.
    arrivee : datetime
        Heure d'arrivée.
    sortie : datetime or None
        Heure de sortie, ``None`` si le pointage est encore ouvert.
    """

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    arrivee: datetime
    sortie: datetime | None
