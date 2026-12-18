from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from .repository import ZoneRepository
from .service import ZoneService
from .service_impl import ZoneServiceImpl


def get_zone_service(db: Annotated[Session, Depends(get_db)]) -> ZoneService:
    return ZoneServiceImpl(ZoneRepository(db))
