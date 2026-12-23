from pydantic import ConfigDict

from app.core.schemas import PersonInput


class ClientCreate(PersonInput):
    pass


class ClientUpdate(ClientCreate):
    pass


class ClientResponse(ClientCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
