# Production et préprod

[← Retour au README](../README.md)

Sur le serveur, créer un `.env` avec de vrais secrets, puis lancer `docker-compose.yaml` seul :

```bash
cp .env.example .env     # puis renseigner les vraies valeurs
docker compose up -d --build
```

| | Dev | Prod / préprod |
|---|---|---|
| Fichiers | `docker-compose.yaml` + `docker-compose.dev.yaml` | `docker-compose.yaml` seul |
| Image backend | `Dockerfile.dev` | `Dockerfile.prod` |
| Rechargement auto | Oui (code monté) | Non |
| Outils de dev (pytest, ruff) | Oui | Non |
| Utilisateur dans le conteneur | root | `appuser` (non-root) |
| Base accessible depuis l'hôte | Oui (port 5432) | Non (réseau Docker uniquement) |
| Redémarrage automatique | Non | Oui (`unless-stopped`) |

### Tester une image seule, sans Compose

Depuis `backend/` :

```bash
docker build -f Dockerfile.prod -t time-manager-backend:prod .
docker run --rm -p 8000:8000 -e APP_ENV=production time-manager-backend:prod
```
