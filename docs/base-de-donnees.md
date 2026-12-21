# Base de données

[← Retour au README](../README.md)

```bash
# Ouvrir un terminal PostgreSQL
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml exec db psql -U timemanager -d timemanager

# Lister les bases sans pagination
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml exec db psql -U timemanager -P pager=off -c '\l'
```

Dans `psql` : `\dt` liste les tables, `\q` quitte.

### Repartir d'une base vierge

```bash
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml down -v
```

⚠️ `-v` supprime le volume `db-data` : **toutes les données sont effacées**. À ne jamais lancer sur un serveur de préprod ou de prod.

PostgreSQL ne lit `POSTGRES_USER`, `POSTGRES_PASSWORD` et `POSTGRES_DB` qu'à la **création** de la base. Après une modification de ces variables, il faut supprimer le volume pour qu'elles soient prises en compte.
