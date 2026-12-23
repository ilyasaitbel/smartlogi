from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.modules.utilisateurs.mapper import to_response
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository


def test_utilisateur_repository_and_safe_response(test_engine):
    with Session(test_engine) as db:
        repository = UtilisateurRepository(db)
        account = repository.add(Utilisateur(
            email="test-admin@example.org",
            mot_de_passe_hash=hash_password("TestAdmin2026"),
            role=RoleUtilisateur.GESTIONNAIRE,
        ))
        db.flush()
        assert repository.get_by_id(account.id) == account
        assert repository.get_by_email("TEST-ADMIN@EXAMPLE.ORG") == account
        response = to_response(account).model_dump()
        assert "mot_de_passe_hash" not in response
        assert "password" not in response
        db.rollback()
