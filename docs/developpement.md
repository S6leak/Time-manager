# Développement

[← Retour au README](../README.md)

## Développement au quotidien

### Lancer et arrêter l'environnement de dev

```bash
# Démarrer (logs dans le terminal, Ctrl+C pour arrêter)
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml up

# Démarrer en arrière-plan
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml up -d

# Arrêter et supprimer les conteneurs (les données de la base sont conservées)
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml down
```

Le dossier `backend/` est monté dans le conteneur : chaque fichier enregistré recharge l'API automatiquement, sans reconstruire l'image.

### Quand faut-il ajouter `--build` ?

Après toute modification de :

- `pyproject.toml` ou `uv.lock` (nouvelle dépendance) ;
- `Dockerfile.dev` ou `Dockerfile.prod` ;
- après un `git pull` qui touche l'un de ces fichiers.

```bash
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml up --build
```

Une modification de code dans `src/` ou `tests/` ne nécessite **pas** de rebuild en dev.

### Suivre l'état des services

```bash
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml ps              # Services lancés et état (healthy…)
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml logs -f backend # Logs du backend en continu
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml logs -f db      # Logs de PostgreSQL
```

### Ouvrir un shell dans le conteneur backend

```bash
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml exec backend sh
```

## Travailler en local avec uv

### Installer l'environnement après un clone ou un `git pull`

Depuis `backend/` :

```bash
uv sync
```

Crée ou met à jour `backend/.venv` à partir de `uv.lock`, avec la version de Python fixée dans `.python-version`. Dans l'éditeur, sélectionner l'interpréteur `backend/.venv/bin/python`.

### Lancer l'API sans Docker

Depuis `backend/` :

```bash
uv run fastapi dev src/main.py
```

`uv run` exécute la commande dans le `.venv` du projet, sans avoir à l'activer.

Pour disposer de la base sans lancer le backend dans Docker :

```bash
# Depuis la racine
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml up -d db
```

### Gérer les dépendances

Depuis `backend/` :

```bash
uv add <paquet>            # Dépendance de l'application
uv add --dev <paquet>      # Outil de développement (tests, lint…), absent de l'image de prod
uv remove <paquet>         # Retirer une dépendance
uv lock --check            # Vérifier que uv.lock est à jour
```

Règles :

1. Toujours passer par `uv add` / `uv remove`, jamais par `pip install` : `uv.lock` ne serait pas mis à jour.
2. Toujours committer `pyproject.toml` **et** `uv.lock` ensemble.
3. Reconstruire l'image ensuite (`up --build`).

Les images Docker sont construites avec `uv sync --locked` : le build échoue si `uv.lock` ne correspond pas à `pyproject.toml`.

## Nettoyage

```bash
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml down    # Conteneurs supprimés, données conservées
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml down -v # + suppression de la base
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml build --no-cache backend  # Rebuild complet, sans cache
docker image prune         # Supprime les images inutilisées
```
