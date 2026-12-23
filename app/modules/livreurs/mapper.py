from .models import Livreur
from .schemas import LivreurResponse


def to_response(item: Livreur) -> LivreurResponse:
    return LivreurResponse.model_validate(item)
