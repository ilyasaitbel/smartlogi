from app.core.crud import CrudService
from app.modules.colis.models import StatutColis
from .exceptions import LivreurConflict, LivreurNotFound
from .mapper import to_response
from .service import LivreurService


class LivreurServiceImpl(CrudService, LivreurService):
    unique_field = None

    def __init__(self, repo, zones):
        super().__init__(repo, to_response, LivreurNotFound, LivreurConflict)
        self.zones = zones

    def _validate(self, values, current=None):
        super()._validate(values, current)
        if current is None or current.id_zone != values["id_zone"]:
            if current is not None and self.repo.has_parcels_other_than(current.id, StatutColis.LIVRE):
                raise LivreurConflict("Zone non modifiable : le livreur a des colis non livrés.")
            self.zones.get(values["id_zone"], lock=True)

    def count_colis_non_livres(self, livreur_id):
        return self.repo.count_colis_non_livres(livreur_id)

    def _check_delete(self, item):
        if item.compte is not None:
            raise LivreurConflict("Supprimez d'abord le compte lie au livreur.")
        if self.repo.has_colis(item.id):
            raise LivreurConflict("Suppression impossible : ressource liée.")
