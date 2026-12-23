from .models import Colis
from .schemas import ColisResponse


def to_response(item: Colis) -> ColisResponse:
    return ColisResponse.model_validate(item)
