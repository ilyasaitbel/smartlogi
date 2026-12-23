from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from .dependencies import get_auth_service
from .schemas import TokenResponse
from .service import AuthService


router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service),
):
    # Le formulaire OAuth2 utilise username, même si on se connecte par email.
    return service.login(form.username, form.password)
