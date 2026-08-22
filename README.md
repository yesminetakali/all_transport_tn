# All Transport TN

Application de gestion de transport (réservations, trajets, véhicules, chauffeurs) avec un backend Django et un frontend Vue.

## Structure du projet

## Backend (Django)

Stack : Django, Django REST Framework, Celery, géré avec `uv`.

Applications principales :
- `users` — authentification et profils (opérateurs, chauffeurs, passagers)
- `transport` — véhicules et moyens de transport
- `trajets` — gestion des trajets
- `reservations` — réservations
- `inventaire` — pièces et maintenance
- `notifications` — notifications utilisateurs
- `geolocalisation` — suivi géographique
- `core` — utilitaires partagés (pagination, permissions, exceptions...)

### Lancer le backend en local

```bash
runback
```

(alias qui lance le serveur Django depuis `all_transport_tn_backend`)

Un fichier `.env` est nécessaire à la racine du backend (non versionné) pour les variables sensibles (clé secrète Django, base de données, etc.).

## Frontend (Vue)

Stack : Vue 3, Vite, TypeScript, Vuetify.

### Lancer le frontend en local

```bash
runfront
```

(alias qui lance le serveur de dev Vite depuis `all_transport_tn_frontend`)

## Notes

- Les fichiers sensibles (`.env`, `db.sqlite3`, clés, credentials) sont exclus du dépôt via `.gitignore`.
- Un tunnel Cloudflare peut être utilisé pour exposer temporairement une démo en ligne.
