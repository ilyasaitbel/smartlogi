from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response

from app.core.pagination import PaginatedResponse
from app.core.schemas import PositiveId
from app.modules.utilisateurs.dependencies import get_gestionnaire, get_gestionnaire_ou_client
from .dependencies import get_zone_service
from .mapper import to_response
from .schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from .service import ZoneService

router = APIRouter(prefix="/zones", tags=["Zones"])
Service = Annotated[ZoneService, Depends(get_zone_service)]
SortField = Literal['id', '-id', 'nom', '-nom', 'code_postal', '-code_postal']


@router.post("/", response_model=ZoneResponse, status_code=201, dependencies=[Depends(get_gestionnaire)])
def create_item(data: ZoneCreate, service: Service):
    return service.create(data)


@router.get("/", response_model=PaginatedResponse[ZoneResponse], dependencies=[Depends(get_gestionnaire_ou_client)])
def list_items(service: Service, page: int = Query(1, ge=1, le=100000),
               size: int = Query(10, ge=1, le=100), q: str | None = Query(None, max_length=100),
               sort: SortField = "id"):
    return service.list(page, size, q, sort)


@router.get("/{item_id}", response_model=ZoneResponse, dependencies=[Depends(get_gestionnaire_ou_client)])
def get_item(item_id: PositiveId, service: Service):
    return to_response(service.get(item_id))


@router.put("/{item_id}", response_model=ZoneResponse, dependencies=[Depends(get_gestionnaire)])
def update_item(item_id: PositiveId, data: ZoneUpdate, service: Service):
    return service.update(item_id, data)


@router.delete("/{item_id}", status_code=204, dependencies=[Depends(get_gestionnaire)])
def delete_item(item_id: PositiveId, service: Service):
    service.delete(item_id)
    return Response(status_code=204)
