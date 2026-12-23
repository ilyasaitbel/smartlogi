from .models import ClientExpediteur
from .schemas import ClientResponse


def to_response(item: ClientExpediteur) -> ClientResponse:
    return ClientResponse.model_validate(item)
