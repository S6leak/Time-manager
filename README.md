# Time Manager

Application de gestion du temps de travail : pointages, absences, équipes et KPI, avec trois rôles (admin/RH, manager, employé).

## Stack

| Couche | Technologie |
|---|---|
| Base de données | PostgreSQL 17 |
| Backend | Python 3.14, FastAPI, SQLAlchemy |
| Dépendances Python | uv |
| Lint / format | ruff |
| Tests | pytest |
| Conteneurs | Docker, Docker Compose |
| Frontend | à venir |

## Structure du dépôt

```
Time-manager/
├── backend/
│   ├── src/                # Code de l'API (main.py = point d'entrée)
│   ├── tests/              # Tests pytest
│   ├── pyproject.toml      # Dépendances + config ruff et pytest
│   ├── uv.lock             # Versions exactes des dépendances (généré par uv)
│   ├── .python-version     # Version de Python du projet
│   ├── Dockerfile.dev      # Image de développement
│   ├── Dockerfile.prod     # Image de production
│   └── .dockerignore
├── docs/                   # Documentation détaillée
├── frontend/
├── docker-compose.yaml     # Production : lancé par `docker compose up`
├── docker-compose.dev.yaml # Surcouche de développement
├── .env.example            # Variables d'environnement surchargeables
├── decisions.md            # Choix de l'équipe et leurs raisons
└── .gitignore
```

---

## Prérequis

| Outil | Obligatoire ? | Vérification |
|---|---|---|
| Git | Oui | `git --version` |
| Docker + Docker Compose | Oui | `docker --version` puis `docker compose version` |
| uv | Pour travailler sur le backend (dépendances, IDE, tests en local) | `uv --version` |

**Windows (WSL)** : Docker Desktop doit être lancé, avec l'intégration WSL activée pour la distribution utilisée (*Settings → Resources → WSL Integration*).

**Installer uv** :

```bash
# Linux / macOS / WSL
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

## Premier lancement

Toutes les commandes `docker compose` se lancent **depuis la racine du dépôt**.

```bash
git clone <url-du-repo>
cd Time-manager
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml up --build
```

Aucun fichier `.env` n'est nécessaire : `docker-compose.yaml` fournit des valeurs par défaut. Pour les modifier, créer un `.env` à partir du modèle :

```bash
cp .env.example .env
```

Une fois les conteneurs démarrés :

| Service | Adresse |
|---|---|
| API | http://127.0.0.1:8000/ |
| Documentation Swagger | http://127.0.0.1:8000/docs |
| PostgreSQL (dev uniquement) | `localhost:5432`, base / utilisateur / mot de passe : `timemanager` |

---

## Documentation

| Page | Contenu |
|---|---|
| [Développement](docs/developpement.md) | Lancer, arrêter, reconstruire, travailler avec uv, nettoyer |
| [Tests, lint et format](docs/tests.md) | Commandes à lancer avant chaque commit, couverture |
| [Base de données](docs/base-de-donnees.md) | Ouvrir `psql`, repartir d'une base vierge |
| [Production et préprod](docs/deploiement.md) | Lancer en production, différences avec le dev |
| [Dépannage](docs/depannage.md) | Erreurs fréquentes et solutions |
| [Conventions Git](docs/conventions-git.md) | Branches, pull requests, messages de commit |
| [Décisions](decisions.md) | Choix de l'équipe et leurs raisons |
