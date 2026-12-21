# Décisions du projet

Ce fichier garde la trace des choix de l'équipe et de leurs raisons.

- Une décision = un numéro, qui ne change plus.
- Si on change d'avis, on ne supprime pas l'ancienne : on la passe en « Remplacée par n° X » et on en ajoute une nouvelle.
- **Statuts** : `Proposée` (à valider par l'équipe), `Validée`, `Remplacée`.

| N° | Décision | Statut | Dans le code |
|---|---|---|---|
| 1 | [Connexion Microsoft uniquement, sans mot de passe](#1-connexion-microsoft-uniquement-sans-mot-de-passe) | Proposée | À écrire |
| 2 | [Backend découpé en routes, services, schémas et modèles](#2-backend-découpé-en-routes-services-schémas-et-modèles) | Proposée | En place, services à écrire |
| 3 | [Un seul type d'utilisateur, avec un rôle](#3-un-seul-type-dutilisateur-avec-un-rôle) | Proposée | En place |
| 4 | [Un manager par équipe, une équipe par manager](#4-un-manager-par-équipe-une-équipe-par-manager) | Proposée | En place |
| 5 | [Solde de congés vérifié deux fois](#5-solde-de-congés-vérifié-deux-fois) | Proposée | À écrire |
| 6 | [Désactiver un utilisateur au lieu de le supprimer](#6-désactiver-un-utilisateur-au-lieu-de-le-supprimer) | Proposée | En place, sauf le refus de connexion |
| 7 | [Identifiants en UUID v7](#7-identifiants-en-uuid-v7) | Proposée | En place |
| 8 | [PATCH : distinguer « absent » et « null »](#8-patch--distinguer--absent--et--null-) | Proposée | En place |

---

## 1. Connexion Microsoft uniquement, sans mot de passe

*7 décembre 2026*

**Contexte.** L'école demande la connexion avec Microsoft. Au follow-up, bcrypt a aussi été évoqué pour protéger les mots de passe.

**Décision.** On se connecte seulement avec un compte Microsoft. L'API vérifie le jeton émis par Microsoft, puis retrouve l'utilisateur par son e-mail. Elle ne crée aucun jeton et ne stocke aucun mot de passe.

**Pourquoi.** Sans mot de passe en base, il n'y a rien à hacher ni à se faire voler : bcrypt n'a plus d'objet.

**Écarté.** Microsoft et mots de passe hachés avec bcrypt en parallèle : deux systèmes de connexion à écrire, tester et sécuriser.

**Conséquences.**

- L'équipe enregistre elle-même l'application dans Entra ID.
- Un compte Microsoft valide mais inconnu de notre base est refusé (403).
- L'admin crée donc les utilisateurs avant leur première connexion. Le premier admin est créé avec le script `creer_admin`.
- Si Microsoft est indisponible, plus personne ne peut se connecter.

## 2. Backend découpé en routes, services, schémas et modèles

*7 décembre 2026*

**Contexte.** Au follow-up, on nous a conseillé d'« éviter le MVC ».

**Décision.** On garde le découpage actuel :

| Dossier | Rôle |
|---|---|
| `routers/` | Reçoit la requête HTTP et renvoie la réponse |
| `services/` | Applique les règles métier (pointages, absences, équipes, connexion) |
| `schemas/` | Décrit et valide ce qui entre et sort de l'API |
| `models/` | Décrit les tables de la base |

**Pourquoi.** L'API renvoie du JSON et n'a pas de vues : l'affichage revient au front. Les règles métier sont isolées dans les services, ce qui permet de les tester sans passer par HTTP.

**Conséquences.**

- Une règle métier s'écrit dans un service, pas dans une route.
- Exception actuelle : le CRUD des utilisateurs, une partie de celui des équipes et les simples lectures (listes) parlent directement à la base depuis la route.

## 3. Un seul type d'utilisateur, avec un rôle

*7 décembre 2026*

**Décision.** Une seule table `users`, avec un rôle : `EMPLOYE`, `MANAGER` ou `ADMIN`. Le manager a les droits de l'employé, et l'admin a ceux du manager.

**Pourquoi.** L'admin est aussi un utilisateur : il pointe comme les autres. Changer de rôle revient à modifier un champ.

**Écarté.** Une classe `Admin` à part et un booléen `estManager`, présents dans l'ancien diagramme de classes.

**Conséquences.** Un admin peut traiter les absences de toutes les équipes.

## 4. Un manager par équipe, une équipe par manager

*7 décembre 2026*

**Décision.** Une équipe a exactement un manager, et un manager gère une seule équipe. La base l'impose (`manager_id` obligatoire et unique).

**Conséquences.** On ne peut pas désactiver un utilisateur qui gère une équipe (409) : il faut d'abord changer le manager de l'équipe.

## 5. Solde de congés vérifié deux fois

*7 décembre 2026*

**Décision.**

- **À la demande** : le solde doit couvrir les jours demandés, plus ceux des demandes de congés déjà en attente.
- **À l'acceptation** : le solde est revérifié, puis diminué.

**Pourquoi.** Compter les demandes en attente évite de demander plusieurs fois les mêmes jours. Le solde peut aussi changer entre la demande et la réponse du manager.

**Conséquences.** Seules les absences de type `CONGES` sont décomptées.

## 6. Désactiver un utilisateur au lieu de le supprimer

*7 décembre 2026*

**Décision.** `DELETE /users/{id}` ne supprime pas la ligne : il remplit `desactive_le` et retire l'utilisateur de son équipe. Le script `purger_desactives` supprime définitivement les comptes désactivés depuis plus de 365 jours, avec leurs pointages et leurs absences.

**Pourquoi.** On peut réactiver un compte désactivé par erreur, et les relevés du temps de travail doivent être conservés un an.

> À vérifier avant la soutenance : l'article du Code du travail qui fixe cette durée (référence notée : D3171-16).

**Conséquences.**

- Un utilisateur désactivé ne doit plus pouvoir se connecter (403).
- Son e-mail reste pris jusqu'à la purge.
- La purge se lance à la main pour l'instant. L'option `--simulation` montre qui serait supprimé.

## 7. Identifiants en UUID v7

*Octobre 2026*

**Décision.** Toutes les tables utilisent un UUID v7 comme identifiant, généré par Python.

**Pourquoi.** Contrairement à un entier qui augmente de 1, un UUID ne se devine pas et ne révèle pas le nombre d'enregistrements. La v7 commence par la date de création : les identifiants arrivent dans l'ordre, ce qui garde l'index efficace.

**Écarté.** L'entier auto-incrémenté (prévisible) et l'UUID v4 (aléatoire, donc index fragmenté).

**Conséquences.**

- Une ligne insérée directement en SQL n'a pas d'identifiant automatique : PostgreSQL 17 n'a pas de fonction `uuidv7()`.
- Un UUID ne remplace pas la vérification des droits.

## 8. PATCH : distinguer « absent » et « null »

*7 décembre 2026*

**Décision.** Dans `PATCH /users/{id}` :

- un champ absent n'est pas modifié ;
- `null` efface les champs facultatifs : `telephone`, `photo_profil`, `equipe_id` ;
- `null` est refusé (422) sur les champs obligatoires : `nom`, `prenom`, `mail`, `role`, `solde_conges`.

Même règle dans `PATCH /equipes/{id}`, où `nom` et `manager_id` sont obligatoires.

**Pourquoi.** Si l'API ignore les `null`, on ne peut pas effacer un numéro de téléphone.

---

## Modèle

```markdown
## N. Titre court

*Date*

**Contexte.** Le problème ou la contrainte.

**Décision.** Ce qu'on fait.

**Pourquoi.** La raison principale.

**Écarté.** Les autres options et pourquoi.

**Conséquences.** Ce que ça implique, y compris les inconvénients.
```
