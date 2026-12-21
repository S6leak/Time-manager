# Tests, lint et format

[← Retour au README](../README.md)

Les mêmes vérifications que la CI, à lancer **avant chaque commit**.

### Dans Docker (aucune installation locale nécessaire)

Avec l'environnement de dev démarré :

```bash
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml exec backend pytest
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml exec backend ruff check .
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml exec backend ruff format --check .
```

### En local avec uv

Depuis `backend/` :

```bash
uv run pytest                 # Tests
uv run pytest --cov           # Tests + couverture du code (objectif : 80 % au moins)
uv run ruff check .           # Lint
uv run ruff format --check .  # Vérifie le format sans modifier
uv run ruff format .          # Corrige le format automatiquement
```

> Les fichiers de test se lancent **avec pytest**, jamais directement avec `python` ni avec le bouton « Run » de l'éditeur : la configuration des imports (`pythonpath = ["src"]`) n'est lue que par pytest.
