from pydantic import ConfigDict

from typing import Annotated

from pydantic import StringConstraints

from app.core.schemas import Name, RequestModel


class ZoneCreate(RequestModel):
    nom: Name
    code_postal: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[0-9]{5}$")]


class ZoneUpdate(ZoneCreate):
    pass


class ZoneResponse(ZoneCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
