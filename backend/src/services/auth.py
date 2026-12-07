"""Logique métier de l'authentification : connexion avec un compte Microsoft.

À écrire par l'équipe. Tant que ``utilisateur_depuis_jeton`` lève
``NotImplementedError``, toutes les routes protégées répondent 500 dès
qu'un jeton est envoyé.

Fonctionnement prévu : le front connecte l'utilisateur chez Microsoft et
reçoit un jeton émis par Microsoft. Il l'envoie à l'API dans l'en-tête
``Authorization: Bearer <jeton>``. L'API ne crée aucun jeton elle-même :
elle vérifie celui de Microsoft, puis retrouve l'utilisateur par son e-mail.
"""

from sqlalchemy.orm import Session

from models.user import User


def utilisateur_depuis_jeton(session: Session, jeton: str) -> User:
    """Vérifie un jeton Microsoft et renvoie l'utilisateur correspondant.

    À vérifier sur le jeton : sa signature (avec les clés publiques de
    Microsoft), son émetteur (votre tenant), son audience (l'identifiant de
    l'API enregistrée chez Microsoft) et sa date d'expiration. Ensuite,
    l'e-mail lu dans le jeton, mis en minuscules, sert à retrouver le ``User``.
    Un compte Microsoft valide mais inconnu de la base n'a pas accès, pas plus
    qu'un utilisateur désactivé (``desactive_le`` rempli).

    Parameters
    ----------
    session : Session
        Session de base de données de la requête.
    jeton : str
        Le jeton Microsoft lu dans l'en-tête ``Authorization``.

    Returns
    -------
    User
        L'utilisateur dont l'e-mail correspond à celui du jeton.

    Raises
    ------
    HTTPException
        401 si le jeton est invalide ou expiré.
        403 si le compte Microsoft n'a pas d'utilisateur dans la base, ou si
        cet utilisateur est désactivé.
    """
    raise NotImplementedError
