from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.core.config import settings


PERSON = {
    "nom": "Test", "prenom": "Jour2", "telephone": "0600000000", "adresse": "Adresse test",
}


def create(api, path, data, **kwargs):
    result = api.post(path, json=data, **kwargs)
    assert result.status_code == 201, result.text
    return result.json()


@pytest.fixture
def fiches(admin_api):
    zone = create(admin_api, "/zones/", {"nom": "Test", "code_postal": "40000"})["id"]
    livreur = {"nom": "Test", "prenom": "Livreur", "telephone": "0600000000",
               "vehicule": "Fourgon", "id_zone": zone}
    d1 = create(admin_api, "/livreurs/", livreur)["id"]
    d2 = create(admin_api, "/livreurs/", livreur)["id"]
    c1 = create(admin_api, "/clients/", {**PERSON, "email": "fiche1@example.org"})["id"]
    c2 = create(admin_api, "/clients/", {**PERSON, "email": "fiche2@example.org"})["id"]
    return zone, d1, d2, c1, c2


def test_routes_protegees(api):
    schema = api.get("/openapi.json").json()
    public = {("/auth/login", "post"), ("/suivi/{numero_suivi}", "get"), ("/chatbot/messages", "post")}
    seen = set()
    for path, methods in schema["paths"].items():
        for method, operation in methods.items():
            if method not in {"get", "post", "put", "patch", "delete"}:
                continue
            op = operation["operationId"]
            assert op not in seen
            seen.add(op)
            assert bool(operation.get("security")) == ((path, method) not in public), path
    assert schema["components"]["securitySchemes"]["OAuth2PasswordBearer"]["flows"]["password"]["tokenUrl"] == "/auth/login"
    for path in ("/", "/zones/", "/clients/", "/livreurs/", "/destinataires/",
                 "/colis/", "/utilisateurs", "/auth/me", "/clients/1/colis", "/livreurs/1/colis"):
        result = api.get(path)
        assert result.status_code == 401, (path, result.text)
        assert "error" in result.json()
        assert result.headers["www-authenticate"] == "Bearer"
    assert api.get("/suivi/INCONNU").status_code == 404


def test_token_invalide_expire(admin_api):
    user = admin_api.get("/auth/me").json()
    assert user["role"] == "GESTIONNAIRE"
    assert user["id_livreur"] is None
    assert "mot_de_passe_hash" not in user
    expired = jwt.encode({"sub": str(user["id"]), "role": "GESTIONNAIRE",
                          "exp": datetime.now(timezone.utc) - timedelta(seconds=1)},
                         settings.JWT_SECRET_KEY, algorithm="HS256")
    for token in ("invalide", expired):
        assert admin_api.get("/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_livreur_et_client_proprietaires(admin_api, fiches, role_headers):
    zone, d1, d2, c1, c2 = fiches
    driver = role_headers("LIVREUR", d1)
    client = role_headers("CLIENT", c1)
    me = admin_api.get("/auth/me", headers=driver).json()
    assert me["id_livreur"] == d1
    assert admin_api.get(f"/livreurs/{d1}/colis", headers=driver).status_code == 200
    assert admin_api.get(f"/livreurs/{d2}/colis", headers=driver).status_code == 403
    assert admin_api.get("/clients/", headers=driver).status_code == 403
    assert admin_api.get("/zones/", headers=driver).status_code == 403
    assert admin_api.get("/utilisateurs", headers=driver).status_code == 403
    assert admin_api.get(f"/clients/{c1}/colis", headers=driver).status_code == 403
    assert admin_api.get(f"/clients/{c1}/colis", headers=client).status_code == 200
    assert admin_api.get(f"/clients/{c2}/colis", headers=client).status_code == 403
    assert admin_api.get("/zones/", headers=client).status_code == 200
    assert admin_api.get(f"/zones/{zone}", headers=client).status_code == 200
    assert admin_api.post("/zones/", json={"nom": "Non", "code_postal": "11111"}, headers=client).status_code == 403
    assert admin_api.get("/destinataires/", headers=client).status_code == 403
    dest = create(admin_api, "/destinataires/", {**PERSON, "email": "dest@example.org"}, headers=client)["id"]
    data = {"description": "Test", "poids": 1, "villedestination": "Test", "idzone": zone, "iddestinataire": dest}
    parcel = create(admin_api, f"/clients/{c1}/colis", data, headers=client)
    assert parcel["idclientexpediteur"] == c1
    assert admin_api.post(f"/clients/{c2}/colis", json=data, headers=client).status_code == 403
    assert admin_api.post("/colis/", json={**data, "idclientexpediteur": c2}, headers=client).status_code == 403
    assert admin_api.get(f"/colis/{parcel['id']}", headers=client).status_code == 403
    assert admin_api.get("/livreurs/", headers=client).status_code == 403
    assert admin_api.get(f"/livreurs/{d1}/colis", headers=client).status_code == 403
    assert admin_api.get(f"/livreurs/{d1}/colis").status_code == 403
    suivi = admin_api.get("/suivi/" + parcel["numerosuivi"], headers={"Authorization": ""}).json()
    assert set(suivi) == {"numerosuivi", "statut", "priorite", "villedestination", "datecreation", "etapes"}
    assert all(set(e) == {"statut", "date"} for e in suivi["etapes"])


def test_comptes_creation_pagination_et_validation(admin_api, fiches):
    _, d1, _, c1, _ = fiches
    endpoint = "/utilisateurs"
    data = {"email": "LIVREUR@EXAMPLE.ORG", "mot_de_passe": "TestCompte2026",
            "role": "LIVREUR", "id_livreur": d1}
    user = create(admin_api, endpoint, data)
    assert user["email"] == "livreur@example.org"
    assert "mot_de_passe" not in user and "mot_de_passe_hash" not in user
    assert admin_api.get(f"{endpoint}/{user['id']}").json() == user
    assert admin_api.get(f"{endpoint}/999999").status_code == 404
    assert admin_api.post(endpoint, json={**data, "email": "livreur@example.org"}).status_code == 409
    assert admin_api.post(endpoint, json={**data, "email": "autre@example.org"}).status_code == 409
    invalid = [
        {**data, "id_livreur": None},
        {**data, "id_client_expediteur": c1},
        {**data, "role": "CLIENT"},
        {**data, "role": "GESTIONNAIRE"},
        {**data, "mot_de_passe": "court"},
        {**data, "mot_de_passe": "\u00e9" * 37},
    ]
    for body in invalid:
        assert admin_api.post(endpoint, json=body).status_code == 422
    assert admin_api.post(endpoint, json={**data, "email": "inconnu@example.org", "id_livreur": 999999}).status_code == 404
    create(admin_api, endpoint, {"email": "client@example.org", "mot_de_passe": "TestCompte2026",
                                "role": "CLIENT", "id_client_expediteur": c1})
    page = admin_api.get(endpoint, params={"role": "LIVREUR", "page": 1, "size": 1}).json()
    assert page["total"] == 1 and page["items"] == [user] and page["pages"] == 1
    assert admin_api.get(endpoint, params={"role": "CLIENT"}).json()["total"] == 1


def test_suppression_compte_et_revocation(admin_api, fiches):
    _, d1, _, c1, _ = fiches
    manager_id = admin_api.get("/auth/me").json()["id"]
    assert admin_api.delete(f"/utilisateurs/{manager_id}").status_code == 409
    user = create(admin_api, "/utilisateurs", {
        "email": "client-delete@example.org", "mot_de_passe": "TestCompte2026",
        "role": "CLIENT", "id_client_expediteur": c1})
    login = admin_api.post("/auth/login", data={"username": user["email"], "password": "TestCompte2026"})
    headers = {"Authorization": "Bearer " + login.json()["access_token"]}
    assert admin_api.get("/auth/me", headers=headers).status_code == 200
    assert admin_api.delete(f"/clients/{c1}").status_code == 409
    assert admin_api.delete(f"/utilisateurs/{user['id']}", headers=headers).status_code == 403
    assert admin_api.delete(f"/utilisateurs/{user['id']}").status_code == 204
    assert admin_api.get("/auth/me", headers=headers).status_code == 401
    assert admin_api.get(f"/clients/{c1}").status_code == 200
    assert admin_api.delete(f"/clients/{c1}").status_code == 204

    user = create(admin_api, "/utilisateurs", {
        "email": "livreur-delete@example.org", "mot_de_passe": "TestCompte2026",
        "role": "LIVREUR", "id_livreur": d1})
    assert admin_api.delete(f"/livreurs/{d1}").status_code == 409
    assert admin_api.delete(f"/utilisateurs/{user['id']}").status_code == 204
    assert admin_api.get(f"/livreurs/{d1}").status_code == 200
    assert admin_api.delete(f"/livreurs/{d1}").status_code == 204


def test_livreur_compte_non_supprimable_avec_colis(admin_api, fiches):
    zone, driver, _, client, _ = fiches
    user = create(admin_api, "/utilisateurs", {
        "email": "actif@example.org", "mot_de_passe": "TestCompte2026",
        "role": "LIVREUR", "id_livreur": driver})
    dest = create(admin_api, "/destinataires/", {**PERSON, "email": "dest@example.org"})["id"]
    pid = create(admin_api, "/colis/", {
        "description": "Test", "poids": 1, "villedestination": "Test", "idzone": zone,
        "idclientexpediteur": client, "iddestinataire": dest})["id"]
    assert admin_api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 200
    assert admin_api.delete(f"/utilisateurs/{user['id']}").status_code == 409
    assert admin_api.delete(f"/livreurs/{driver}").status_code == 409
    assert admin_api.delete(f"/colis/{pid}").status_code == 204
    assert admin_api.delete(f"/utilisateurs/{user['id']}").status_code == 204
