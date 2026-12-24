"""Always use an isolated database; tests must not touch DATABASE_URL."""
import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

# Import the app with an inert engine even if a developer has a production .env.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = "isolated-tests-only-never-use-in-production"
os.environ["JWT_EXPIRE_MINUTES"] = "60"

from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app


@pytest.fixture(scope="session")
def test_engine():
    url = os.getenv("TEST_DATABASE_URL")
    if url:
        from alembic import command
        from alembic.config import Config

        database = make_url(url).database or ""
        if not database.endswith("_test"):
            pytest.fail("TEST_DATABASE_URL doit pointer vers une base dédiée dont le nom finit par _test.")
        settings.DATABASE_URL = url
        try:
            command.upgrade(Config("alembic.ini"), "head")
            command.check(Config("alembic.ini"))
        finally:
            settings.DATABASE_URL = "sqlite://"
        engine = create_engine(url)
    else:
        engine = create_engine(
            "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool,
        )

        @event.listens_for(engine, "connect")
        def sqlite_fk(dbapi_connection, _):
            dbapi_connection.execute("PRAGMA foreign_keys=ON")

        Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def api(test_engine, tmp_path, monkeypatch) -> Iterator[TestClient]:
    # Each test gets a real transaction; commits inside the app are only savepoints.
    with test_engine.connect() as connection:
        if connection.dialect.name == "sqlite":
            connection.exec_driver_sql("BEGIN")
            transaction = connection.get_transaction()
        else:
            transaction = connection.begin()

        def sessions():
            with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
                yield session

        assert transaction is not None
        app.dependency_overrides[get_db] = sessions
        monkeypatch.setattr(settings, "PROOF_DIR", tmp_path / "proofs")
        try:
            with TestClient(app) as client:
                yield client
        finally:
            app.dependency_overrides.clear()
            transaction.rollback()


@pytest.fixture
def admin_api(api):
    """Le gestionnaire est cree et connecte dans la base de test uniquement."""
    from app.scripts.creer_gestionnaire import create_gestionnaire

    sessions = api.app.dependency_overrides[get_db]()
    db = next(sessions)
    try:
        create_gestionnaire(db, "admin-jour2@example.org", "TestAdmin2026")
    finally:
        sessions.close()
    login = api.post("/auth/login", data={
        "username": "admin-jour2@example.org", "password": "TestAdmin2026",
    })
    assert login.status_code == 200, login.text
    api.headers["Authorization"] = f"Bearer {login.json()['access_token']}"
    return api


@pytest.fixture
def role_headers(admin_api):
    """Creer un compte via les vraies routes puis recuperer son jeton."""
    def create(role, fiche_id):
        email = f"{role.lower()}-{fiche_id}@example.org"
        data = {"email": email, "role": role, "mot_de_passe": "TestRole2026"}
        data["id_livreur" if role == "LIVREUR" else "id_client_expediteur"] = fiche_id
        response = admin_api.post("/utilisateurs", json=data)
        assert response.status_code == 201, response.text
        token = admin_api.post("/auth/login", data={"username": email, "password": "TestRole2026"})
        assert token.status_code == 200, token.text
        return {"Authorization": f"Bearer {token.json()['access_token']}"}
    return create
