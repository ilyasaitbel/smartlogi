from pydantic import BaseModel, ConfigDict, Field


class ZoneCreate(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    code_postal: str = Field(min_length=1, max_length=10)


class ZoneUpdate(ZoneCreate):
    pass


class ZoneResponse(ZoneCreate):
    id: int

    model_config = ConfigDict(from_attributes=True) 