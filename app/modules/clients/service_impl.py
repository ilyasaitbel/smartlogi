from app.core.crud import CrudService
from .exceptions import ClientConflict, ClientNotFound
from .mapper import to_response
from .service import ClientService


class ClientServiceImpl(CrudService, ClientService):
    unique_field = 'email'

    def __init__(self, repo):
        super().__init__(repo, to_response, ClientNotFound, ClientConflict)

    def _check_delete(self, item):
        if item.compte is not None:
            raise ClientConflict("Supprimez d'abord le compte lie au client.")
        if self.repo.has_colis(item.id):
            raise ClientConflict("Suppression impossible : ressource liée.")
