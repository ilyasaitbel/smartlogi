from pydantic import ConfigDict

from app.core.schemas import PersonInput


class DestinataireCreate(PersonInput):
    pass


class DestinataireUpdate(DestinataireCreate):
    pass


class DestinataireResponse(DestinataireCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
