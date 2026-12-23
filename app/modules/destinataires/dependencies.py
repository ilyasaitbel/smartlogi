from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from .repository import DestinataireRepository
from .service import DestinataireService
from .service_impl import DestinataireServiceImpl


def get_destinataire_service(db: Annotated[Session, Depends(get_db)]) -> DestinataireService:
    return DestinataireServiceImpl(DestinataireRepository(db))
