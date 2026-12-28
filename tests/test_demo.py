from io import BytesIO

import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.database import get_db
from app.modules.colis.models import Colis, StatutColis
from app.modules.colis.proof import DatabaseProofStorage
from app.modules.zones.models import Zone
from app.scripts.seed_demo import seed_demo, demo_proof


def test_seed_readonly_demo_routes(api, monkeypatch):
    sessions = api.app.dependency_overrides[get_db]()
    db = next(sessions)
    try:
        counts = seed_demo(db, "FictionalDemoOnly2026!")
        assert counts["colis"] == 36
        assert counts["utilisateurs"] == 3
        assert counts["zones"] == 4
        assert counts["preuves_livraison"] > 0
        assert seed_demo(db, "ignored") == counts
        delivered = db.scalar(select(Colis).where(Colis.statut == StatutColis.LIVRE))
        delivered_id, tracking = delivered.id, delivered.numerosuivi
    finally:
        sessions.close()
    assert api.post("/auth/demo/GESTIONNAIRE").status_code == 404
    monkeypatch.setattr(settings, "DEMO_READ_ONLY", True)
    monkeypatch.setattr(settings, "PROOF_STORAGE", "database")
    for role in ("GESTIONNAIRE", "CLIENT", "LIVREUR"):
        token = api.post(f"/auth/demo/{role}")
        assert token.status_code == 200, token.text
        header = {"Authorization": "Bearer " + token.json()["access_token"]}
        profile = api.get("/auth/me", headers=header).json()
        assert profile["role"] == role
        path = {
            "GESTIONNAIRE": "/colis/",
            "CLIENT": f"/clients/{profile['id_client_expediteur']}/colis",
            "LIVREUR": f"/livreurs/{profile['id_livreur']}/colis",
        }[role]
        assert api.get(path, headers=header).json()["total"] > 0
        assert api.post("/zones/", headers=header, json={"nom": "No", "code_postal": "00000"}).status_code == 403
    token = api.post("/auth/demo/GESTIONNAIRE").json()["access_token"]
    proof = api.get(f"/colis/{delivered_id}/preuve", headers={"Authorization": "Bearer " + token})
    assert proof.status_code == 200 and proof.content.startswith(b"\x89PNG")
    assert api.get(f"/colis/{delivered_id}/preuve").status_code == 401
    assert api.get(f"/suivi/{tracking}").json()["statut"] == "LIVRE"
    answer = api.post("/chatbot/messages", json={"numero_suivi": tracking, "question": "Où est mon colis ?"})
    assert answer.status_code == 200 and "Mode démo sans IA" in answer.json()["reponse"]
    assert "livré" in answer.json()["reponse"]


def test_seed_refuses_existing_data(api):
    sessions = api.app.dependency_overrides[get_db]()
    db = next(sessions)
    try:
        db.add(Zone(nom="Real", code_postal="20000"))
        db.commit()
        with pytest.raises(RuntimeError):
            seed_demo(db, "FictionalDemoOnly2026!")
        assert db.scalar(select(Zone.nom)) == "Real"
    finally:
        sessions.close()


def test_database_proof_storage_persistence(api):
    sessions = api.app.dependency_overrides[get_db]()
    db = next(sessions)
    try:
        storage = DatabaseProofStorage(db)
        png = demo_proof("SL-DEMO-TEST")
        name = storage.store(BytesIO(png), "image/png")
        db.commit()
        assert storage.get(name).data == png
        storage.discard(name)
        db.commit()
        assert storage.get(name) is None
    finally:
        sessions.close()



def test_vercel_fixture_fallback(monkeypatch):
    from app.core.config import Settings
    from sqlalchemy import create_engine, text
    from sqlalchemy.exc import OperationalError

    monkeypatch.setenv("VERCEL", "1")
    config = Settings(DATABASE_URL=None, JWT_SECRET_KEY="only-for-test-never-production-use",
                      _env_file=None)
    assert config.DEMO_READ_ONLY and config.PROOF_STORAGE == "database"
    assert "mode=ro" in config.DATABASE_URL
    engine = create_engine(config.DATABASE_URL)
    try:
        with engine.begin() as connection:
            assert connection.scalar(text("SELECT count(*) FROM colis")) == 36
            with pytest.raises(OperationalError):
                connection.execute(text("INSERT INTO zones (nom, code_postal) VALUES ('No', '99999')"))
    finally:
        engine.dispose()
