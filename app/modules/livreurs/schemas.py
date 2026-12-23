from pydantic import ConfigDict

from app.core.schemas import Name, Phone, PositiveId, RequestModel


class LivreurCreate(RequestModel):
    nom: Name
    prenom: Name
    telephone: Phone
    vehicule: Name
    id_zone: PositiveId


class LivreurUpdate(LivreurCreate):
    pass


class LivreurResponse(LivreurCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
