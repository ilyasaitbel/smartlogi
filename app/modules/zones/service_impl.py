from app.core.crud import CrudService
from .exceptions import ZoneConflict, ZoneNotFound
from .mapper import to_response
from .service import ZoneService


class ZoneServiceImpl(CrudService, ZoneService):
    unique_field = 'code_postal'

    def __init__(self, repo):
        super().__init__(repo, to_response, ZoneNotFound, ZoneConflict)

    def _check_delete(self, item):
        if self.repo.has_colis(item.id) or self.repo.has_livreurs(item.id):
            raise ZoneConflict("Suppression impossible : ressource liée.")
