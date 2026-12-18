from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from .repository import ClientRepository
from .service import ClientService
from .service_impl import ClientServiceImpl


def get_client_service(db: Annotated[Session, Depends(get_db)]) -> ClientService:
    return ClientServiceImpl(ClientRepository(db))
