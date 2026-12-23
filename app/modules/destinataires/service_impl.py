from app.core.crud import CrudService
from .exceptions import DestinataireConflict, DestinataireNotFound
from .mapper import to_response
from .service import DestinataireService


class DestinataireServiceImpl(CrudService, DestinataireService):
    unique_field = None

    def __init__(self, repo):
        super().__init__(repo, to_response, DestinataireNotFound, DestinataireConflict)

    def _check_delete(self, item):
        if self.repo.has_colis(item.id):
            raise DestinataireConflict("Suppression impossible : ressource liée.")
