from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Query, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.core.pagination import PaginatedResponse
from app.core.schemas import PositiveId

from .dependencies import get_colis_service
from .mapper import to_response
from .proof import ProofDocument
from .models import PrioriteColis, StatutColis
from .schemas import (
    Assignment, ColisCreate, ColisResponse, ColisUpdate, HistoryEvent,
    ParcelFields, TrackingResponse, Transition,
)
from .service import ColisService

router_gestion = APIRouter()
router_client = APIRouter()
router_livreur = APIRouter()
router_suivi = APIRouter()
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


@router_gestion.post("/colis/", response_model=ColisResponse, status_code=201, tags=["Colis"])
def create(data: ColisCreate, service: Service):
    return service.create(data)


@router_gestion.get("/colis/", response_model=PaginatedResponse[ColisResponse], tags=["Colis"])
def list_all(service: Service, options: ListQuery, idlivreur: PositiveId | None = None):
    return service.list(**options.model_dump(), idlivreur=idlivreur)


@router_suivi.get("/suivi/{numero_suivi}", response_model=TrackingResponse, tags=["Suivi"])
def track(numero_suivi: str, service: Service):
    return service.track(numero_suivi)


@router_gestion.get("/colis/{colis_id}", response_model=ColisResponse, tags=["Colis"])
def read(colis_id: PositiveId, service: Service):
    return to_response(service.get(colis_id))


@router_gestion.get("/colis/{colis_id}/preuve", tags=["Colis"])
def read_proof(colis_id: PositiveId, service: Service):
    path = service.get_proof(colis_id)
    if isinstance(path, ProofDocument):
        return Response(path.data, media_type=path.mime,
                        headers={"Content-Disposition": f'attachment; filename="{path.name}"',
                                 "Cache-Control": "private, no-store"})
    return FileResponse(path, filename=path.name, headers={"Cache-Control": "private, no-store"})


@router_gestion.get("/colis/{colis_id}/historique", response_model=list[HistoryEvent], tags=["Colis"])
def history(colis_id: PositiveId, service: Service):
    return service.history(colis_id)


@router_gestion.patch("/colis/{colis_id}", response_model=ColisResponse, tags=["Colis"])
def update(colis_id: PositiveId, data: ColisUpdate, service: Service):
    return service.update(colis_id, data)


@router_gestion.delete("/colis/{colis_id}", status_code=204, tags=["Colis"])
def delete(colis_id: PositiveId, service: Service):
    service.delete(colis_id)
    return Response(status_code=204)


@router_gestion.put("/colis/{colis_id}/affectation", response_model=ColisResponse, tags=["Colis"])
def assign(colis_id: PositiveId, data: Assignment, service: Service):
    return service.assign(colis_id, data.idlivreur)


@router_client.post("/clients/{client_id}/colis", status_code=201, response_model=ColisResponse, tags=["Clients"])
def create_for_client(client_id: PositiveId, data: ParcelFields, service: Service):
    return service.create(ColisCreate(idclientexpediteur=client_id, **data.model_dump()))


@router_client.get("/clients/{client_id}/colis", response_model=PaginatedResponse[ColisResponse], tags=["Clients"])
def list_for_client(client_id: PositiveId, service: Service, options: ListQuery):
    return service.list_for_client(client_id, **options.model_dump())


@router_livreur.get("/livreurs/{livreur_id}/colis", response_model=PaginatedResponse[ColisResponse], tags=["Livreurs"])
def list_for_driver(livreur_id: PositiveId, service: Service, options: ListQuery):
    return service.list_for_livreur(livreur_id, **options.model_dump())


@router_livreur.patch("/livreurs/{livreur_id}/colis/{colis_id}/statut", response_model=ColisResponse, tags=["Livreurs"])
def transition(livreur_id: PositiveId, colis_id: PositiveId, data: Transition, service: Service):
    return service.transition(colis_id, livreur_id, data)


@router_livreur.put("/livreurs/{livreur_id}/colis/{colis_id}/preuve", response_model=ColisResponse, tags=["Livreurs"])
def upload_proof(livreur_id: PositiveId, colis_id: PositiveId, service: Service, fichier: Annotated[UploadFile, File()]):
    return service.upload_proof(colis_id, livreur_id, fichier.file, fichier.content_type)
