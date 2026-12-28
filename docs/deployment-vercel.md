# Déploiement SmartLogi sur Vercel

## Démonstration publique (lecture seule)

Le backend FastAPI est déployé séparément du frontend Vite (racine `frontend/`).
Le projet backend utilise le preset FastAPI, le dossier racine du dépôt et le
fichier `vercel.json`. Aucun serveur local ni fournisseur de stockage supplémentaire
n'est nécessaire pour la démonstration : le fichier `app/demo/demo.sqlite3`
contient 36 colis fictifs, 4 zones, 4 clients, 4 livreurs, 8 destinataires,
102 événements historiques et 6 preuves de livraison générées.

Sur le backend, ajouter un secret JWT aléatoire d'au moins 32 caractères
dans les variables d'environnement Vercel (jamais dans Git, jamais dans Vite).
Ne fournir aucune clé Groq à la démo publique et laisser `DATABASE_URL`
absent pour activer le fichier SQLite en mode lecture seule. Cette configuration
bascule automatiquement `DEMO_READ_ONLY=true` et `PROOF_STORAGE=database`.
Les nouvelles sessions utilisent `POST /auth/demo/GESTIONNAIRE`,
`POST /auth/demo/CLIENT` ou `POST /auth/demo/LIVREUR`, sans mot de passe public.
Toutes les mutations sont refusées par le backend, et SQLite refuse lui-même les
écritures. Le chatbot démo répond à partir des données publiques et indique
explicitement « Mode démo sans IA ».

Le frontend utilise le proxy Vercel `/api/*` vers le backend ou, à défaut,
`VITE_API_URL=https://<backend>.vercel.app` avec
`CORS_ORIGINS=["https://<frontend>.vercel.app"]` sur le backend. Activer
`VITE_DEMO_MODE=true` au build du frontend.

Vérifier `/`, les trois rôles et le suivi `SL-DEMO-0001`.
Ne pas exposer de vraies identités ou adresses dans ce mode.

## Version complète avec PostgreSQL

Configurer `DATABASE_URL` vers une base PostgreSQL dédiée, avec
`JWT_SECRET_KEY` secrète, `PROOF_STORAGE=database` pour la persistance des
preuves (limite 4 Mo, compte tenu du multipart Vercel), et
`DEMO_READ_ONLY=false` uniquement pour une application privée administrée.
Migrer et remplir une base fictive vide explicitement :

```bash
python -m alembic upgrade head
python -m app.scripts.seed_demo --confirm-isolated-demo-db
```

Définir `DEMO_PASSWORD` dans l'environnement de la commande, de manière
privée. Le script n'écrase pas une base non vide, et le second passage sur la
base de démo n'ajoute pas de doublons. Utiliser `DEMO_READ_ONLY=true` si des
comptes publics sont exposés. Pour l'usage normal, créer les comptes privés via
les services existants et configurer la clé IA côté serveur.

## Régénération du fichier fictif

Le fichier SQLite fourni est reproductible à partir du seed.
Depuis le dépôt, déplacer le fichier de démo existant avant de lancer :

```bash
DATABASE_URL=sqlite:// JWT_SECRET_KEY=<secret-temporaire-local> python -m app.scripts.build_demo_database
```

La commande refuse de remplacer un fichier existant. Ce fichier ne contient
aucune donnée personnelle réelle, clé fournisseur ou mot de passe en clair.

### Interface Vercel de démonstration

L’interface et le backend sont déployés comme deux projets Vercel issus du même dépôt.
Le projet frontend utilise le répertoire racine `frontend/`. Le fichier `frontend/vercel.json`
active le mode démo et configure `VITE_API_URL=https://smartlogi-api-ilyas.vercel.app`
pour éviter les redirections des routes de collections. FastAPI autorise précisément
`https://smartlogi-ilyas.vercel.app` par CORS. Les liens publics sont :
- Interface : https://smartlogi-ilyas.vercel.app/
- API / Swagger : https://smartlogi-api-ilyas.vercel.app/docs

La base PostgreSQL Neon `smartlogi-demo-db` (plan Free) est dédiée aux données fictives.
Le backend reçoit `DATABASE_URL` via l’intégration Vercel, garde `DEMO_READ_ONLY=true`
et `PROOF_STORAGE=database`. Les déploiements Vercel sont en lecture seule par défaut,
évitant les écritures publiques depuis des previews. Aucune clé Groq n'est fournie.
Pour un usage complet en local, lancez le frontend normalement, sans `VITE_DEMO_MODE`,
avec votre base PostgreSQL et un compte authentifié. La base SQLite intégrée reste un
mode de secours pour un déploiement sans `DATABASE_URL`.
