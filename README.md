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

Modifiez `DATABASE_URL` dans `.env` avec vos identifiants PostgreSQL, puis renseignez `JWT_SECRET_KEY` avec une clé secrète de 32 caractères minimum.
Ne commitez pas ce fichier. Puis lancez :

```powershell
.\.venv\Scripts\python -m alembic upgrade head
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8080
```

Ouvrez [Swagger](http://localhost:8080/docs). Sous Linux/macOS, utilisez
`python3.12`, `.venv/bin/python` et `cp` à la place de `py -3.12`,
`.\.venv\Scripts\python` et `Copy-Item`.

## Démo dans Swagger

Connectez-vous avec le gestionnaire via **Authorize**. Pour les opérations client
(et livreur), créez le compte lié à la fiche existante et changez de compte dans
Swagger. Le gestionnaire crée les fiches métier et affecte les colis ; le client peut créer ses destinataires et ses colis.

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
   et le suivi par numéro `GET /suivi/{numero_suivi}`.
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
Aucun lien public vers une preuve : le gestionnaire peut la consulter via GET /colis/{colis_id}/preuve.

Depuis la Partie 2, les routes métier exigent un JWT et les droits du compte connecté. L'URL ne suffit jamais à identifier un client ou un livreur.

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
## Partie 2 - Jour 1 : connexion JWT

1. Installer les dépendances : `pip install -r requirements-dev.txt`.
2. Générer une clé : `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
   Renseigner `JWT_SECRET_KEY` dans .env (jamais sur GitHub), et `JWT_EXPIRE_MINUTES=60`.
3. Appliquer la migration : `alembic upgrade head`.
4. Créer le premier compte : `python -m app.scripts.creer_gestionnaire --email admin@smartlogi.ma`.
   Saisir le mot de passe deux fois. Ne jamais le mettre dans la commande.
5. Lancer l'API et ouvrir /docs. Tester POST /auth/login avec username = email.
   Un bon mot de passe renvoie un jeton Bearer 60 minutes ; un mauvais renvoie 401.

Les droits d'accès et /auth/me sont implémentés au Jour 2.

## Partie 2 - Jour 2 : droits d'accès

Les deux routes métier publiques à ce stade sont POST /auth/login et GET
/suivi/{numero_suivi}. Le chatbot sera ajouté au Jour 3. Swagger et le schéma
OpenAPI restent accessibles pour tester l'API.

### Se connecter et utiliser les comptes

1. Ouvrir http://127.0.0.1:8080/docs. Cliquer sur **Authorize** et saisir
   l'email du gestionnaire dans username, puis son mot de passe.
2. Tester GET /auth/me : role et identifiants des fiches (sans le hash).
3. Créer une fiche livreur ou client via POST /livreurs/ ou POST /clients/.
4. Créer ensuite son compte via POST /utilisateurs. Exemple pour un livreur
   (remplacer l'identifiant et choisir un mot de passe personnel) :

   ```json
   {
     "email": "livreur@example.org",
     "mot_de_passe": "ChoisirUnMotDePasse",
     "role": "LIVREUR",
     "id_livreur": 1
   }
   ```

   Pour CLIENT, renseigner id_client_expediteur à la place de id_livreur.
   Pour GESTIONNAIRE, ne renseigner aucune fiche. Email unique,
   mot de passe de 8 caractères minimum et 72 octets UTF-8 maximum.

5. Se déconnecter dans Swagger (Logout dans Authorize), puis se reconnecter
   avec le compte client ou livreur. GET /auth/me confirme la fiche associée.

| Route | Gestionnaire | Client | Livreur |
|---|---|---|---|
| GET /auth/me | oui | oui | oui |
| CRUD zones | oui | lecture | non |
| CRUD clients et livreurs | oui | non | non |
| Destinataires | CRUD | création | non |
| Colis : gestion, affectation, historique, preuve | oui | non | non |
| POST/GET /clients/{client_id}/colis | non | propre fiche | non |
| Colis /livreurs/{livreur_id}/... | non | non | propre fiche |
| /utilisateurs | oui | non | non |

### Tests manuels

- Sans jeton GET /zones/ -> 401. Jeton invalide, expiré ou compte supprimé
  -> 401 au format d'erreur de l'API.
- Livreur sur GET /clients/ -> 403 ; sur la fiche d'un autre livreur -> 403.
- Client sur la fiche d'un autre client -> 403 ; sur sa propre fiche -> 200.
- Gestionnaire : GET /utilisateurs?page=1&size=10&role=LIVREUR liste les comptes.
- Supprimer son propre compte, un livreur avec des colis non livrés, ou une
  fiche liée à un compte -> 409. Supprimer le compte ne supprime pas la fiche.
- GET /suivi/{numero_suivi} sans jeton : les étapes contiennent seulement
  statut et date, sans commentaires ni données personnelles.

Les relations ORM compte sur ClientExpediteur et Livreur exploitent les clés
étrangères de la migration du Jour 1. Aucune nouvelle migration n'est requise.
