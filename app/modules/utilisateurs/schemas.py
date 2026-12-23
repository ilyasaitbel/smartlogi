from datetime import datetime

from pydantic import BaseModel, ConfigDict

from .models import RoleUtilisateur


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UtilisateurResponse(BaseModel):
    # Le hash n'est jamais présent dans la réponse de l'API.
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: RoleUtilisateur
    date_creation: datetime
    id_livreur: int | None
    id_client_expediteur: int | None
