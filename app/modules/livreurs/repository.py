from sqlalchemy import func, select

from app.core.crud import CrudRepository
from app.modules.colis.models import Colis
from app.modules.colis.models import StatutColis
from .models import Livreur


class LivreurRepository(CrudRepository):
    model = Livreur
    search_fields = ('nom', 'prenom', 'telephone', 'vehicule')
    sort_fields = ('id', 'nom', 'prenom')

    def has_colis(self, item_id):
        return self.has(Colis.idlivreur == item_id)

    def count_colis_non_livres(self, livreur_id):
        query = select(func.count()).select_from(Colis).where(
            Colis.idlivreur == livreur_id, Colis.statut != StatutColis.LIVRE
        )
        return self.db.scalar(query)

    def has_parcels_other_than(self, item_id, status: StatutColis):
        return self.has(Colis.idlivreur == item_id, Colis.statut != status)
