from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService
from .repository import LivreurRepository
from .service import LivreurService
from .service_impl import LivreurServiceImpl


def get_livreur_service(db: Annotated[Session, Depends(get_db)], zones: Annotated[ZoneService, Depends(get_zone_service)]) -> LivreurService:
    return LivreurServiceImpl(LivreurRepository(db), zones)
