from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneResponse


def to_response(zone: Zone) -> ZoneResponse:
    return ZoneResponse.model_validate(zone)

