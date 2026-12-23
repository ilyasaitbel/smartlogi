from .models import Destinataire
from .schemas import DestinataireResponse


def to_response(item: Destinataire) -> DestinataireResponse:
    return DestinataireResponse.model_validate(item)
