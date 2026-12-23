from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Query, Response, UploadFile
from pydantic import BaseModel, Field

from app.core.pagination import PaginatedResponse
from app.core.schemas import PositiveId

from .dependencies import get_colis_service
from .mapper import to_response
from .models import PrioriteColis, StatutColis
from .schemas import (
    Assignment, ColisCreate, ColisResponse, ColisUpdate, HistoryEvent,
    ParcelFields, TrackingResponse, Transition,
)
from .service import ColisService

router = APIRouter()
Service = Annotated[ColisService, Depends(get_colis_service)]
SortField = Literal[
    "id", "-id", "numerosuivi", "-numerosuivi", "datecreation", "-datecreation",
    "priorite", "-priorite", "villedestination", "-villedestination",
    "statut", "-statut", "poids", "-poids",
]


class ParcelList(BaseModel):
    page: int = Field(1, ge=1, le=100000)
    size: int = Field(10, ge=1, le=100)
    q: str | None = Field(None, max_length=100)
    sort: SortField = "-datecreation"
    statut: StatutColis | None = None
    priorite: PrioriteColis | None = None
    idzone: PositiveId | None = None
    ville: str | None = Field(None, max_length=100)


ListQuery = Annotated[ParcelList, Query()]


@router.post("/colis/", response_model=ColisResponse, status_code=201, tags=["Colis"])
def create(data: ColisCreate, service: Service):
    return service.create(data)


@router.get("/colis/", response_model=PaginatedResponse[ColisResponse], tags=["Colis"])
def list_all(service: Service, options: ListQuery, idlivreur: PositiveId | None = None):
    return service.list(**options.model_dump(), idlivreur=idlivreur)


@router.get("/colis/suivi/{numerosuivi}", response_model=TrackingResponse, tags=["Suivi"])
def track(numerosuivi: str, service: Service):
    return service.track(numerosuivi)


@router.get("/colis/{colis_id}", response_model=ColisResponse, tags=["Colis"])
def read(colis_id: PositiveId, service: Service):
    return to_response(service.get(colis_id))


@router.get("/colis/{colis_id}/historique", response_model=list[HistoryEvent], tags=["Colis"])
def history(colis_id: PositiveId, service: Service):
    return service.history(colis_id)


@router.patch("/colis/{colis_id}", response_model=ColisResponse, tags=["Colis"])
def update(colis_id: PositiveId, data: ColisUpdate, service: Service):
    return service.update(colis_id, data)


@router.delete("/colis/{colis_id}", status_code=204, tags=["Colis"])
def delete(colis_id: PositiveId, service: Service):
    service.delete(colis_id)
    return Response(status_code=204)


@router.put("/colis/{colis_id}/affectation", response_model=ColisResponse, tags=["Colis"])
def assign(colis_id: PositiveId, data: Assignment, service: Service):
    return service.assign(colis_id, data.idlivreur)


@router.post("/clients/{client_id}/colis", status_code=201, response_model=ColisResponse, tags=["Clients"])
def create_for_client(client_id: PositiveId, data: ParcelFields, service: Service):
    return service.create(ColisCreate(idclientexpediteur=client_id, **data.model_dump()))


@router.get("/clients/{client_id}/colis", response_model=PaginatedResponse[ColisResponse], tags=["Clients"])
def list_for_client(client_id: PositiveId, service: Service, options: ListQuery):
    return service.list_for_client(client_id, **options.model_dump())


@router.get("/livreurs/{livreur_id}/colis", response_model=PaginatedResponse[ColisResponse], tags=["Livreurs"])
def list_for_driver(livreur_id: PositiveId, service: Service, options: ListQuery):
    return service.list_for_livreur(livreur_id, **options.model_dump())


@router.patch("/livreurs/{livreur_id}/colis/{colis_id}/statut", response_model=ColisResponse, tags=["Livreurs"])
def transition(livreur_id: PositiveId, colis_id: PositiveId, data: Transition, service: Service):
    return service.transition(colis_id, livreur_id, data)


@router.put("/livreurs/{livreur_id}/colis/{colis_id}/preuve", response_model=ColisResponse, tags=["Livreurs"])
def upload_proof(livreur_id: PositiveId, colis_id: PositiveId, service: Service, fichier: Annotated[UploadFile, File()]):
    return service.upload_proof(colis_id, livreur_id, fichier.file, fichier.content_type)
