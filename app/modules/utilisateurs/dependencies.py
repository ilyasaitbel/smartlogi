from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from .repository import UtilisateurRepository
from .service import AuthService


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(UtilisateurRepository(db))
