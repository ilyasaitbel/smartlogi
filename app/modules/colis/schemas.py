from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.core.schemas import Name, PositiveId, RequestModel
from .models import PrioriteColis, StatutColis

Description = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
Weight = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2, allow_inf_nan=False)]
Comment = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]


class ParcelFields(RequestModel):
    description: Description
    poids: Weight
    priorite: PrioriteColis = PrioriteColis.NORMALE
    villedestination: Name
    iddestinataire: PositiveId
    idzone: PositiveId


class ColisCreate(ParcelFields):
    idclientexpediteur: PositiveId


class ColisUpdate(RequestModel):
    description: Description | None = None
    poids: Weight | None = None
    priorite: PrioriteColis | None = None
    villedestination: Name | None = None
    iddestinataire: PositiveId | None = None
    idzone: PositiveId | None = None

    @model_validator(mode="after")
    def nomodify_with_null(self):
        if not self.model_fields_set or any(getattr(self, f) is None for f in self.model_fields_set):
            raise ValueError("Indiquez au moins un champ à modifier, sans valeur nulle.")
        return self


class Assignment(RequestModel):
    idlivreur: PositiveId | None


class Transition(RequestModel):
    statut: StatutColis
    commentaire: Comment | None = None


class ColisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    numerosuivi: str
    description: str
    poids: Decimal
    statut: StatutColis
    priorite: PrioriteColis
    villedestination: str
    datecreation: datetime
    idclientexpediteur: int
    iddestinataire: int
    idzone: int
    idlivreur: int | None
    preuve_deposee: bool


class HistoryEvent(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    statut: StatutColis
    datechangement: datetime
    commentaire: str | None


class TrackingEvent(BaseModel):
    statut: StatutColis
    date: datetime


class TrackingResponse(BaseModel):
    # Seulement les donnees de suivi public, pas de fiche ni de commentaire.
    numerosuivi: str
    statut: StatutColis
    priorite: PrioriteColis
    villedestination: str
    datecreation: datetime
    etapes: list[TrackingEvent]
