# Dépannage

[← Retour au README](../README.md)

| Symptôme | Cause | Solution |
|---|---|---|
| `Path does not exist src/main.py` | Commande lancée depuis la racine | `cd backend` avant `uv run fastapi dev src/main.py` |
| `failed to read dockerfile: open Dockerfile.dev` | `docker build` lancé hors de `backend/` | `cd backend`, ou passer par `docker compose` depuis la racine |
| `The command 'docker' could not be found in this WSL 2 distro` | Intégration WSL désactivée | Docker Desktop → *Settings → Resources → WSL Integration* |
| `Cannot connect to the Docker daemon` | Docker Desktop fermé | Lancer Docker Desktop |
| `port is already allocated` | Port 8000 ou 5432 déjà utilisé | Arrêter le service qui l'occupe (`docker ps`) ou un PostgreSQL local |
| `ModuleNotFoundError: No module named 'main'` | Fichier de test lancé avec `python` | Lancer `uv run pytest` |
| Le backend n'arrive pas à se connecter à la base après un changement de mot de passe | Base créée avec l'ancien mot de passe | `down -v` puis `up` |
| `uv sync --locked` échoue au build | `uv.lock` pas à jour | `uv lock` dans `backend/`, puis committer `uv.lock` |
