"""Crée le premier admin directement en base.

Indispensable une fois : ``POST /users`` est réservé à l'admin, donc il faut
un premier admin pour créer les autres utilisateurs. L'e-mail doit être celui
du compte Microsoft avec lequel l'admin se connectera.

Lancement depuis le conteneur, à la racine du projet ::

    docker compose -f docker-compose.yaml -f docker-compose.dev.yaml exec -w /app/src backend \\
        python -m scripts.creer_admin --mail prenom.nom@ecole.fr --nom Nom --prenom Prénom
"""

import argparse

from pydantic import BaseModel, ValidationError
from sqlalchemy import select

import models  # noqa: F401  (enregistre toutes les tables avant create_all)
from database.db import Base, SessionLocal, engine
from models.enums import Role
from models.user import User
from schemas.user import Email, Identite


class AdminInitial(BaseModel):
    """Données du premier admin, validées avec les mêmes règles que l'API.

    Attributes
    ----------
    mail : str
        E-mail du compte Microsoft, mis en minuscules.
    nom : str
        Nom de famille, de 1 à 100 caractères.
    prenom : str
        Prénom, de 1 à 100 caractères.
    """

    mail: Email
    nom: Identite
    prenom: Identite


def lire_arguments() -> argparse.Namespace:
    """Lit l'e-mail, le nom et le prénom passés en ligne de commande.

    Returns
    -------
    argparse.Namespace
        Les valeurs lues, dans ``mail``, ``nom`` et ``prenom``.
    """
    parseur = argparse.ArgumentParser(description="Crée le premier admin de Time Manager.")
    parseur.add_argument("--mail", required=True, help="E-mail du compte Microsoft")
    parseur.add_argument("--nom", required=True, help="Nom de famille")
    parseur.add_argument("--prenom", required=True, help="Prénom")
    return parseur.parse_args()


def creer_admin(donnees: AdminInitial) -> str:
    """Enregistre l'admin, ou donne le rôle ADMIN à l'utilisateur qui a déjà cet e-mail.

    Si cet utilisateur était désactivé, il est aussi réactivé.

    Crée aussi les tables si l'API n'a encore jamais démarré.

    Parameters
    ----------
    donnees : AdminInitial
        E-mail, nom et prénom validés.

    Returns
    -------
    str
        Message qui décrit ce qui a été fait.
    """
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        existant = session.scalars(select(User).where(User.mail == donnees.mail)).first()
        if existant is not None:
            if existant.role == Role.ADMIN and existant.desactive_le is None:
                return f"{donnees.mail} est déjà admin : rien à faire."
            existant.role = Role.ADMIN
            existant.desactive_le = None
            session.commit()
            return f"{donnees.mail} existait déjà : il est maintenant admin (et actif)."
        session.add(User(**donnees.model_dump(), role=Role.ADMIN))
        session.commit()
        return f"Admin créé : {donnees.prenom} {donnees.nom} <{donnees.mail}>."


def main() -> None:
    """Point d'entrée du script : valide les arguments puis crée l'admin."""
    arguments = lire_arguments()
    try:
        donnees = AdminInitial(mail=arguments.mail, nom=arguments.nom, prenom=arguments.prenom)
    except ValidationError as erreur:
        raise SystemExit(f"Données invalides :\n{erreur}") from None
    print(creer_admin(donnees))


if __name__ == "__main__":
    main()
