from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.modules.clients.dependencies import get_client_service
from app.modules.clients.service import ClientService
from app.modules.destinataires.dependencies import get_destinataire_service
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.service import LivreurService
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService

from .proof import DatabaseProofStorage, ProofStorage
from .repository import ColisRepository
from .service import ColisService
from .service_impl import ColisServiceImpl


def get_colis_service(
    db: Annotated[Session, Depends(get_db)],
    zones: Annotated[ZoneService, Depends(get_zone_service)],
    clients: Annotated[ClientService, Depends(get_client_service)],
    destinataires: Annotated[DestinataireService, Depends(get_destinataire_service)],
    livreurs: Annotated[LivreurService, Depends(get_livreur_service)],
) -> ColisService:
    proofs = DatabaseProofStorage(db) if settings.PROOF_STORAGE == "database" else ProofStorage(settings.PROOF_DIR)
    return ColisServiceImpl(ColisRepository(db), zones, clients, destinataires, livreurs, proofs)
