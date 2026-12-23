from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response

from app.core.pagination import PaginatedResponse
from app.core.schemas import PositiveId
from .dependencies import get_livreur_service
from .mapper import to_response
from .schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from .service import LivreurService

router = APIRouter(prefix="/livreurs", tags=["Livreurs"])
Service = Annotated[LivreurService, Depends(get_livreur_service)]
SortField = Literal['id', '-id', 'nom', '-nom', 'prenom', '-prenom']


@router.post("/", response_model=LivreurResponse, status_code=201)
def create_item(data: LivreurCreate, service: Service):
    return service.create(data)


@router.get("/", response_model=PaginatedResponse[LivreurResponse])
def list_items(service: Service, page: int = Query(1, ge=1, le=100000),
               size: int = Query(10, ge=1, le=100), q: str | None = Query(None, max_length=100),
               sort: SortField = "id"):
    return service.list(page, size, q, sort)


@router.get("/{item_id}", response_model=LivreurResponse)
def get_item(item_id: PositiveId, service: Service):
    return to_response(service.get(item_id))


@router.put("/{item_id}", response_model=LivreurResponse)
def update_item(item_id: PositiveId, data: LivreurUpdate, service: Service):
    return service.update(item_id, data)


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: PositiveId, service: Service):
    service.delete(item_id)
    return Response(status_code=204)
