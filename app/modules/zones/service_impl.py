from math import ceil
from app.core.pagination import PaginatedResponse
from app.modules.zones.service import ZoneService
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneResponse
from app.modules.zones.mapper import to_response
from app.modules.zones.exceptions import (
    ZoneNotFoundException,
    ZoneAlreadyExistsException
)


class ZoneServiceImpl(ZoneService):

    def __init__(self, repository: ZoneRepository):
        self.repository = repository

    def create(self, data: ZoneCreate):
        existing = self.repository.get_by_code_postal(data.code_postal)

        if existing is not None:
            raise ZoneAlreadyExistsException("Code postal déjà existant")

        zone = Zone(**data.model_dump())

        self.repository.create(zone)
        self.repository.db.commit()

        return to_response(zone)

    def get_by_id(self, zone_id: int):
        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise ZoneNotFoundException("Zone introuvable")

        return to_response(zone)

    def get_all(
        self,
        page: int,
        size: int,
        q: str | None = None,
        sort: str = "id"
    ):
        zones, total = self.repository.get_all(page, size, q, sort)

        return PaginatedResponse[ZoneResponse](
            items=[to_response(zone) for zone in zones],
            total=total,
            page=page,
            size=size,
            pages=ceil(total / size)
        )

    def update(self, zone_id: int, data: ZoneUpdate):
        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise ZoneNotFoundException("Zone introuvable")

        existing = self.repository.get_by_code_postal(data.code_postal)

        if existing is not None and existing.id != zone_id:
            raise ZoneAlreadyExistsException("Code postal déjà existant")

        zone.nom = data.nom
        zone.code_postal = data.code_postal

        self.repository.update(zone)
        self.repository.db.commit()

        return to_response(zone)

    def delete(self, zone_id: int):
        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise ZoneNotFoundException("Zone introuvable")

        self.repository.delete(zone)
        self.repository.db.commit()