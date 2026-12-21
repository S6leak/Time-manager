"""Supprime pour de bon les utilisateurs désactivés depuis plus d'un an.

Leurs pointages et leurs absences partent avec eux (``ondelete="CASCADE"``).
Un an correspond à la durée de conservation des relevés du temps de travail.
À lancer à la main, ou plus tard par une tâche planifiée (cron).

Lancement depuis le conteneur, à la racine du projet ::

    docker compose -f docker-compose.yaml -f docker-compose.dev.yaml exec -w /app/src backend \\
        python -m scripts.purger_desactives

Ajouter ``--simulation`` pour voir qui serait supprimé, sans rien supprimer.
"""

import argparse
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

import models  # noqa: F401  (enregistre toutes les tables)
from database.db import SessionLocal
from models.user import User

DUREE_CONSERVATION = timedelta(days=365)


def purger(simulation: bool) -> list[str]:
    """Supprime les utilisateurs désactivés depuis plus de ``DUREE_CONSERVATION``.

    Parameters
    ----------
    simulation : bool
        ``True`` pour seulement lister les utilisateurs concernés, sans les supprimer.

    Returns
    -------
    list[str]
        Les e-mails des utilisateurs supprimés, ou qui le seraient en simulation.
    """
    limite = datetime.now(UTC) - DUREE_CONSERVATION
    with SessionLocal() as session:
        anciens = session.scalars(
            select(User).where(User.desactive_le.is_not(None), User.desactive_le < limite)
        ).all()
        mails = [user.mail for user in anciens]
        if not simulation:
            for user in anciens:
                session.delete(user)
            session.commit()
    return mails


def main() -> None:
    """Point d'entrée du script : lit l'option ``--simulation`` puis purge."""
    parseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parseur.add_argument(
        "--simulation", action="store_true", help="Liste sans supprimer"
    )
    arguments = parseur.parse_args()
    mails = purger(arguments.simulation)
    verbe = "seraient supprimés" if arguments.simulation else "supprimés"
    print(f"{len(mails)} utilisateur(s) {verbe}.")
    for mail in mails:
        print(f"  - {mail}")


if __name__ == "__main__":
    main()
