from .models import Zone
from .schemas import ZoneResponse


def to_response(item: Zone) -> ZoneResponse:
    return ZoneResponse.model_validate(item)
