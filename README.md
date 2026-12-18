# SmartLogi SDMS

API de gestion et de suivi des livraisons : zones, clients expéditeurs,
destinataires, livreurs, colis et historique. Basée sur FastAPI,
SQLAlchemy, PostgreSQL et Alembic.

## Démarrer sous Windows

Prérequis : Python 3.12 et une base PostgreSQL vide nommée `smartlogi`
accessible à l’utilisateur PostgreSQL choisi.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Modifiez `DATABASE_URL` dans `.env` avec vos identifiants PostgreSQL.
Ne commitez pas ce fichier. Puis lancez :

```powershell
.\.venv\Scripts\python -m alembic upgrade head
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8001
```

Ouvrez [Swagger](http://localhost:8001/docs). Sous Linux/macOS, utilisez
`python3.12`, `.venv/bin/python` et `cp` à la place de `py -3.12`,
`.\.venv\Scripts\python` et `Copy-Item`.

## Démo dans Swagger

1. Créez une zone, un client, un destinataire et un livreur rattaché à cette zone.
2. Sur `GET /zones/`, essayez `q=Marrakech`, `sort=nom`, `page=1` et `size=1`.
3. Créez un colis avec `POST /clients/{client_id}/colis`. Corps d’exemple
   (remplacez les identifiants par ceux de votre base) :

   ```json
   {
     "description": "Chaussures",
     "poids": "1.25",
     "priorite": "NORMALE",
     "villedestination": "Marrakech",
     "iddestinataire": 1,
     "idzone": 1
   }
   ```

4. Affectez le colis avec `PUT /colis/{colis_id}/affectation` et le corps
   `{"idlivreur": 1}`. Retrouvez-le avec `GET /livreurs/{livreur_id}/colis`.
5. Avec le livreur assigné, envoyez successivement
   `{"statut":"COLLECTE"}`, `{"statut":"EN_STOCK"}`, puis
   `{"statut":"EN_TRANSIT"}` à
   `PATCH /livreurs/{livreur_id}/colis/{colis_id}/statut`.
6. Déposez une preuve JPEG, PNG ou PDF de 5 Mo max en multipart, champ
   `fichier`, via `PUT /livreurs/{livreur_id}/colis/{colis_id}/preuve`.
   Passez ensuite à `LIVRE`.
7. Comparez l’historique complet `GET /colis/{colis_id}/historique`
   et le suivi par numéro `GET /colis/suivi/{numerosuivi}`.
   Le suivi par numéro ne montre pas les commentaires internes.

Le gestionnaire peut rechercher et filtrer avec `GET /colis/`
(`q`, `statut`, `priorite`, `idzone`, `ville`, `idlivreur`, `sort`,
`page`, `size`). Les clients peuvent lister leurs propres colis via
`GET /clients/{client_id}/colis`. Les erreurs suivent le format
`{"error":{"code":"…","message":"…","details":null}}`.

## Architecture

- **Router** : contrat HTTP et validation des paramètres.
- **Service / ServiceImpl** : règles métier, vérifications, transaction.
- **Repository** : lectures et écritures SQLAlchemy.
- **Mapper / schemas** : conversion vers les réponses et contrats d’entrée.

Les opérations sur le colis et les changements d’historique sont validés
dans une seule transaction SQL. La suppression est réservée aux colis CREE,
et leur historique est supprimé par la clé étrangère en cascade. Les preuves
restent dans le dossier privé défini par `PROOF_DIR` (local par défaut).
Le dépôt n’expose aucun lien vers un fichier de preuve.

Le brief ne demande pas d’authentification : l’identité du client ou du livreur
est simulée par l’identifiant de l’URL. **Ne pas exposer cette API à Internet
avec des données réelles** sans ajouter authentification et autorisations.

## Tests

```powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m pytest -q
```

Le test local par défaut utilise SQLite en mémoire. Pour la vérification
intégrée PostgreSQL, créez une base dédiée dont le nom finit par `_test`,
définissez `TEST_DATABASE_URL` sur celle-ci, puis relancez pytest.
Les tests appliquent Alembic et contrôlent la concordance entre schéma et modèles.
Le workflow GitHub Actions utilise une base PostgreSQL jetable.
