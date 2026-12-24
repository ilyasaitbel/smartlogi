from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

from app.core.schemas import Email, PositiveId, RequestModel
from .models import RoleUtilisateur


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UtilisateurCreate(RequestModel):
    email: Email
    mot_de_passe: str
    role: RoleUtilisateur
    id_livreur: PositiveId | None = None
    id_client_expediteur: PositiveId | None = None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, email: str) -> str:
        return email.strip().lower()

    @field_validator("mot_de_passe")
    @classmethod
    def validate_password(cls, password: str) -> str:
        # bcrypt limite les octets UTF-8, et non uniquement les caracteres.
        if len(password) < 8 or len(password.encode("utf-8")) > 72:
            raise ValueError("Mot de passe : 8 caracteres minimum et 72 octets maximum.")
        return password

    @model_validator(mode="after")
    def validate_role(self):
        livreur = self.id_livreur is not None
        client = self.id_client_expediteur is not None
        coherent = (
            (self.role == RoleUtilisateur.GESTIONNAIRE and not livreur and not client)
            or (self.role == RoleUtilisateur.LIVREUR and livreur and not client)
            or (self.role == RoleUtilisateur.CLIENT and client and not livreur)
        )
        if not coherent:
            raise ValueError("Le role et la fiche liee sont incoherents.")
        return self


class UtilisateurResponse(BaseModel):
    # Le hash n'est jamais present dans les reponses.
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: RoleUtilisateur
    date_creation: datetime
    id_livreur: int | None
    id_client_expediteur: int | None
