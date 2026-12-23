from app.core.database import get_db
from app.core.security import decode_access_token
from app.scripts.creer_gestionnaire import create_gestionnaire


def test_login_valid_invalid_and_unknown_email(api):
    # La session utilisée ici appartient uniquement à la base de test.
    sessions = api.app.dependency_overrides[get_db]()
    db = next(sessions)
    try:
        account = create_gestionnaire(db, "Admin@Example.org", "TestAdmin2026")
        account_id = account.id
    finally:
        sessions.close()

    result = api.post("/auth/login", data={
        "username": "ADMIN@EXAMPLE.ORG", "password": "TestAdmin2026"
    })
    assert result.status_code == 200, result.text
    assert set(result.json()) == {"access_token", "token_type"}
    assert result.json()["token_type"] == "bearer"
    payload = decode_access_token(result.json()["access_token"])
    assert payload["sub"] == str(account_id)
    assert payload["role"] == "GESTIONNAIRE"
    assert payload["exp"] - payload["iat"] == 3600

    incorrect = api.post("/auth/login", data={
        "username": "admin@example.org", "password": "incorrect"
    })
    unknown = api.post("/auth/login", data={
        "username": "inconnu@example.org", "password": "incorrect"
    })
    assert incorrect.status_code == unknown.status_code == 401
    assert incorrect.json() == unknown.json()
    assert incorrect.json()["error"]["message"] == "Email ou mot de passe incorrect"
    assert incorrect.json()["error"]["code"] == 401
    assert incorrect.headers["www-authenticate"] == "Bearer"


def test_auth_contract(api):
    schema = api.get("/openapi.json").json()
    operation = schema["paths"]["/auth/login"]["post"]
    form = operation["requestBody"]["content"]["application/x-www-form-urlencoded"]["schema"]
    name = form["$ref"].rsplit("/", 1)[-1]
    definition = schema["components"]["schemas"][name]
    assert set(definition["properties"]) == {"username", "password"}
    assert set(definition["required"]) == {"username", "password"}
    assert api.post("/auth/login", data={"username": "admin@example.org"}).status_code == 422
