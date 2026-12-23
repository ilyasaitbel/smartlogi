from app.core.crud import CrudRepository
from app.modules.colis.models import Colis
from app.modules.livreurs.models import Livreur
from .models import Zone


class ZoneRepository(CrudRepository):
    model = Zone
    search_fields = ('nom', 'code_postal')
    sort_fields = ('id', 'nom', 'code_postal')

    def has_colis(self, item_id):
        return self.has(Colis.idzone == item_id)

    def has_livreurs(self, item_id):
        return self.has(Livreur.id_zone == item_id)
