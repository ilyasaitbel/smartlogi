from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response

from app.core.pagination import PaginatedResponse
from app.core.schemas import PositiveId
from app.modules.utilisateurs.dependencies import get_gestionnaire, get_gestionnaire_ou_client
from .dependencies import get_destinataire_service
from .mapper import to_response
from .schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate
from .service import DestinataireService

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])
Service = Annotated[DestinataireService, Depends(get_destinataire_service)]
SortField = Literal['id', '-id', 'nom', '-nom', 'prenom', '-prenom', 'email', '-email']


@router.post("/", response_model=DestinataireResponse, status_code=201, dependencies=[Depends(get_gestionnaire_ou_client)])
def create_item(data: DestinataireCreate, service: Service):
    return service.create(data)


@router.get("/", response_model=PaginatedResponse[DestinataireResponse], dependencies=[Depends(get_gestionnaire)])
def list_items(service: Service, page: int = Query(1, ge=1, le=100000),
               size: int = Query(10, ge=1, le=100), q: str | None = Query(None, max_length=100),
               sort: SortField = "id"):
    return service.list(page, size, q, sort)


@router.get("/{item_id}", response_model=DestinataireResponse, dependencies=[Depends(get_gestionnaire)])
def get_item(item_id: PositiveId, service: Service):
    return to_response(service.get(item_id))


@router.put("/{item_id}", response_model=DestinataireResponse, dependencies=[Depends(get_gestionnaire)])
def update_item(item_id: PositiveId, data: DestinataireUpdate, service: Service):
    return service.update(item_id, data)


@router.delete("/{item_id}", status_code=204, dependencies=[Depends(get_gestionnaire)])
def delete_item(item_id: PositiveId, service: Service):
    service.delete(item_id)
    return Response(status_code=204)
