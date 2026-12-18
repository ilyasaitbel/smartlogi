from fastapi import APIRouter, Depends, Query
from typing import Literal

from app.core.pagination import PaginatedResponse
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneResponse
from app.modules.zones.service import ZoneService
from app.modules.zones.dependencies import get_zone_service


router = APIRouter(prefix="/zones", tags=["Zones"])


@router.post("/", response_model=ZoneResponse, status_code=201)
def create_zone(
    data: ZoneCreate,
    service: ZoneService = Depends(get_zone_service)
):
    return service.create(data)


@router.get("/", response_model=PaginatedResponse[ZoneResponse])
def get_zones(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    q: str | None = Query(None),
    sort: Literal["id", "nom", "-nom"] = Query("id"),
    service: ZoneService = Depends(get_zone_service)
):
    return service.get_all(page, size, q, sort)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service)
):
    return service.get_by_id(zone_id)


@router.put("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    data: ZoneUpdate,
    service: ZoneService = Depends(get_zone_service)
):
    return service.update(zone_id, data)


@router.delete("/{zone_id}", status_code=204)
def delete_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service)
):
    service.delete(zone_id)