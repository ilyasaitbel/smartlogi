from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token
from fastapi.security import OAuth2PasswordRequestForm

from app.core.pagination import PaginatedResponse
from app.core.schemas import PositiveId

from .dependencies import get_auth_service, get_gestionnaire, get_utilisateur_connecte, get_utilisateur_service
from .mapper import to_response
from .models import RoleUtilisateur, Utilisateur
from .schemas import TokenResponse, UtilisateurCreate, UtilisateurResponse
from .service import AuthService, UtilisateurService


router = APIRouter(prefix="/auth", tags=["Authentification"])
comptes_router = APIRouter(prefix="/utilisateurs", tags=["Utilisateurs"])


@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service),
):
    # Le formulaire OAuth2 utilise username pour l'email de connexion.
    return service.login(form.username, form.password)


@router.post("/demo/{role}", response_model=TokenResponse, include_in_schema=settings.DEMO_READ_ONLY)
def demo_login(role: RoleUtilisateur, db: Session = Depends(get_db)):
    # Aucun mot de passe public : seuls les trois comptes fictifs sont accessibles.
    if not settings.DEMO_READ_ONLY:
        raise HTTPException(status_code=404, detail="Démonstration désactivée.")
    email = f"{role.value.lower()}.demo@example.com"
    user = db.scalar(select(Utilisateur).where(Utilisateur.email == email, Utilisateur.role == role))
    if not user:
        raise HTTPException(status_code=404, detail="Compte de démonstration indisponible.")
    return TokenResponse(access_token=create_access_token(user.id, user.role.value))


@router.get("/me", response_model=UtilisateurResponse)
def me(utilisateur: Utilisateur = Depends(get_utilisateur_connecte)):
    return to_response(utilisateur)


@comptes_router.post("", response_model=UtilisateurResponse, status_code=201)
def create_compte(data: UtilisateurCreate, service: UtilisateurService = Depends(get_utilisateur_service)):
    return service.create(data)


@comptes_router.get("", response_model=PaginatedResponse[UtilisateurResponse])
def list_comptes(
    page: int = Query(1, ge=1, le=100000),
    size: int = Query(10, ge=1, le=100),
    role: RoleUtilisateur | None = None,
    service: UtilisateurService = Depends(get_utilisateur_service),
):
    return service.list(page, size, role)


@comptes_router.get("/{utilisateur_id}", response_model=UtilisateurResponse)
def get_compte(utilisateur_id: PositiveId, service: UtilisateurService = Depends(get_utilisateur_service)):
    return to_response(service.get(utilisateur_id))


@comptes_router.delete("/{utilisateur_id}", status_code=204)
def delete_compte(
    utilisateur_id: PositiveId,
    gestionnaire: Utilisateur = Depends(get_gestionnaire),
    service: UtilisateurService = Depends(get_utilisateur_service),
):
    service.delete(utilisateur_id, gestionnaire.id)
    return Response(status_code=204)
