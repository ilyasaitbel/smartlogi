from app.core.crud import CrudRepository
from app.modules.colis.models import Colis
from .models import ClientExpediteur


class ClientRepository(CrudRepository):
    model = ClientExpediteur
    search_fields = ('nom', 'prenom', 'email')
    sort_fields = ('id', 'nom', 'prenom', 'email')

    def has_colis(self, item_id):
        return self.has(Colis.idclientexpediteur == item_id)
