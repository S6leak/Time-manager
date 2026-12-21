# Conventions Git

[← Retour au README](../README.md)

- Une branche par fonctionnalité, nommée selon ce qu'elle fait (jamais par le nom d'une personne) : `feature/clock-in`, `fix/login-error`, `ci/github-actions`.
- Intégration par pull request uniquement, après review et CI au vert.
- Messages de commit en anglais, au format [Conventional Commits](https://www.conventionalcommits.org/) :

| Type | Usage |
|---|---|
| `feat` | Nouvelle fonctionnalité |
| `fix` | Correction de bug |
| `test` | Ajout ou modification de tests |
| `build` | Dépendances, Dockerfile, Compose |
| `ci` | Pipeline GitHub Actions |
| `docs` | Documentation |
| `chore` | Maintenance du dépôt |

Exemples : `feat(backend): add clock-in endpoint`, `build(backend): add sqlalchemy`, `docs: update readme`.
