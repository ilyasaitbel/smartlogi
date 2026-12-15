"""Import all ORM models so SQLAlchemy metadata is complete for Alembic."""

from app.modules.clients.models import Client
from app.modules.colis.models import Colis, HistoriqueColis
from app.modules.destinataires.models import Destinataire
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone

__all__ = ["Client", "Colis", "Destinataire", "HistoriqueColis", "Livreur", "Zone"]
