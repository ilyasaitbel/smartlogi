from datetime import datetime, timezone
from uuid import uuid4

from app.core.crud import commit

from .exceptions import ColisConflict, ColisInvalid, ColisNotFound, LivreurNonAssigne
from .mapper import to_response
from .models import StatutColis
from .schemas import HistoryEvent, TrackingEvent, TrackingResponse
from .service import ColisService

NEXT_STATUS = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.EN_STOCK,
    StatutColis.EN_STOCK: StatutColis.EN_TRANSIT,
    StatutColis.EN_TRANSIT: StatutColis.LIVRE,
}
ASSIGNABLE = {StatutColis.CREE, StatutColis.COLLECTE, StatutColis.EN_STOCK}


class ColisServiceImpl(ColisService):
    def __init__(self, repo, zones, clients, destinataires, livreurs, proofs):
        self.repo = repo
        self.zones = zones
        self.clients = clients
        self.destinataires = destinataires
        self.livreurs = livreurs
        self.proofs = proofs

    def get(self, colis_id, *, lock=False):
        colis = self.repo.get(colis_id, lock=lock)
        if colis is None:
            raise ColisNotFound("Colis introuvable.")
        return colis

    def list(self, page, size, q, sort, **filters):
        items, total = self.repo.list_colis(page, size, q, sort, filters)
        return {"items": [to_response(x) for x in items], "total": total, "page": page, "size": size}

    def list_for_client(self, client_id, page, size, q, sort, **filters):
        self.clients.get(client_id)
        return self.list(page, size, q, sort, idclientexpediteur=client_id, **filters)

    def list_for_livreur(self, livreur_id, page, size, q, sort, **filters):
        self.livreurs.get(livreur_id)
        return self.list(page, size, q, sort, idlivreur=livreur_id, **filters)

    def _commit(self):
        commit(self.repo.db, lambda: ColisConflict("Opération impossible : conflit de données."))

    def create(self, data):
        self.zones.get(data.idzone, lock=True)
        self.clients.get(data.idclientexpediteur, lock=True)
        self.destinataires.get(data.iddestinataire, lock=True)
        # Un numéro aléatoire évite de deviner les numéros de suivi voisins.
        year = datetime.now(timezone.utc).year
        item = self.repo.add({
            **data.model_dump(), "statut": StatutColis.CREE,
            "numerosuivi": f"SL-{year}-{uuid4().hex.upper()}", "idlivreur": None,
        })
        # Le flush obtient l’ID sans valider la transaction : colis et historique restent liés.
        self.repo.db.flush()
        self.repo.add_event(item, "Création du colis.")
        self._commit()
        return to_response(item)

    def update(self, colis_id, data):
        item = self.get(colis_id, lock=True)
        values = data.model_dump(exclude_unset=True)
        if item.statut == StatutColis.LIVRE:
            raise ColisConflict("Un colis livré ne peut plus être modifié.")
        if item.statut != StatutColis.CREE and values.keys() - {"priorite"}:
            raise ColisConflict("Seule la priorité est modifiable après la collecte.")
        if "iddestinataire" in values:
            self.destinataires.get(values["iddestinataire"], lock=True)
        if "idzone" in values and item.idzone != values["idzone"]:
            self.zones.get(values["idzone"], lock=True)
            if item.idlivreur is not None:
                self.repo.add_event(item, f"Affectation annulée (livreur {item.idlivreur}) : changement de zone.")
                item.idlivreur = None
        for field, value in values.items():
            setattr(item, field, value)
        self._commit()
        return to_response(item)

    def delete(self, colis_id):
        item = self.get(colis_id, lock=True)
        if item.statut != StatutColis.CREE:
            raise ColisConflict("Seul un colis non collecté peut être supprimé.")
        self.repo.delete(item)
        self._commit()

    def assign(self, colis_id, livreur_id):
        item = self.get(colis_id, lock=True)
        if item.statut not in ASSIGNABLE:
            raise ColisConflict("Affectation impossible à ce statut.")
        if livreur_id == item.idlivreur:
            return to_response(item)
        if livreur_id is not None:
            livreur = self.livreurs.get(livreur_id, lock=True)
            if livreur.id_zone != item.idzone:
                raise ColisInvalid("Le livreur n'appartient pas à la zone du colis.")
            info = f"Affectation au livreur {livreur_id}"
            if item.idlivreur is not None:
                info += f" (ancien livreur {item.idlivreur})"
        else:
            info = f"Affectation annulée (livreur {item.idlivreur})"
        item.idlivreur = livreur_id
        self.repo.add_event(item, info + ".")
        self._commit()
        return to_response(item)

    @staticmethod
    def _check_assigned(item, livreur_id):
        if item.idlivreur != livreur_id:
            raise LivreurNonAssigne("Vous n'êtes pas le livreur affecté à ce colis.")

    def transition(self, colis_id, livreur_id, data):
        item = self.get(colis_id, lock=True)
        self._check_assigned(item, livreur_id)
        if NEXT_STATUS.get(item.statut) != data.statut:
            raise ColisConflict("Transition de statut interdite.")
        if data.statut == StatutColis.LIVRE and not item.preuve_deposee:
            raise ColisInvalid("Une preuve de livraison est obligatoire.")
        item.statut = data.statut
        self.repo.add_event(item, data.commentaire or None)
        self._commit()
        return to_response(item)

    def upload_proof(self, colis_id, livreur_id, file, mime):
        item = self.get(colis_id, lock=True)
        self._check_assigned(item, livreur_id)
        if item.statut != StatutColis.EN_TRANSIT:
            raise ColisConflict("Déposez la preuve lorsque le colis est en transit.")
        # Garder l’ancienne preuve jusqu’à ce que la nouvelle soit enregistrée.
        old_name = item.cheminpreuvelivraison
        new_name = self.proofs.store(file, mime)
        item.cheminpreuvelivraison = new_name
        if self.proofs.transactional:
            self.proofs.discard(old_name)
            self._commit()
            return to_response(item)
        try:
            self._commit()
        except Exception:
            self.proofs.discard(new_name)
            raise
        self.proofs.discard(old_name)
        return to_response(item)

    def history(self, colis_id):
        self.get(colis_id)
        return [HistoryEvent.model_validate(x) for x in self.repo.history(colis_id)]

    def track(self, numerosuivi):
        item = self.repo.find("numerosuivi", numerosuivi.strip().upper())
        if item is None:
            raise ColisNotFound("Numéro de suivi introuvable.")
        events = self.repo.history(item.id)
        # Le suivi par numéro ne révèle pas les commentaires internes.
        return TrackingResponse(
            numerosuivi=item.numerosuivi,
            statut=item.statut,
            priorite=item.priorite,
            villedestination=item.villedestination,
            datecreation=item.datecreation,
            etapes=[TrackingEvent(statut=x.statut, date=x.datechangement) for x in events],
        )

    def get_proof(self, colis_id):
        item = self.get(colis_id)
        path = self.proofs.get(item.cheminpreuvelivraison)
        if path is None:
            raise ColisNotFound("Preuve de livraison introuvable.")
        return path
