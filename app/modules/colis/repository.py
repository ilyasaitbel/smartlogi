from sqlalchemy import select

from app.core.crud import CrudRepository

from .models import Colis, HistoriqueLivraison


class ColisRepository(CrudRepository):
    model = Colis
    search_fields = ("numerosuivi", "description", "villedestination")
    sort_fields = ("id", "numerosuivi", "datecreation", "priorite", "villedestination", "statut", "poids")

    def list_colis(self, page, size, q, sort, filters):
        conditions = []
        for field in ("statut", "priorite", "idzone", "idlivreur", "idclientexpediteur"):
            if filters.get(field) is not None:
                conditions.append(getattr(Colis, field) == filters[field])
        if filters.get("ville"):
            conditions.append(Colis.villedestination.icontains(filters["ville"], autoescape=True))
        return self.list(page, size, q, sort, *conditions)

    def add_event(self, colis, commentaire):
        self.db.add(HistoriqueLivraison(idcolis=colis.id, statut=colis.statut, commentaire=commentaire))

    def history(self, colis_id):
        return self.db.scalars(
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.idcolis == colis_id)
            .order_by(HistoriqueLivraison.datechangement.asc(), HistoriqueLivraison.id.asc())
        ).all()
