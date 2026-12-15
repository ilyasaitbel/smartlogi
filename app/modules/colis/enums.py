from enum import Enum

from sqlalchemy import Enum as SQLAlchemyEnum


class Statut(str, Enum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    EN_STOCK = "EN_STOCK"
    EN_TRANSIT = "EN_TRANSIT"
    LIVRE = "LIVRE"


class Priorite(str, Enum):
    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"


STATUT_ENUM = SQLAlchemyEnum(
    Statut,
    name="statut_colis",
    values_callable=lambda enum_cls: [member.value for member in enum_cls],
)
PRIORITE_ENUM = SQLAlchemyEnum(
    Priorite,
    name="priorite_colis",
    values_callable=lambda enum_cls: [member.value for member in enum_cls],
)
