from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.modules.zones.models import Zone


class ZoneRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, zone_id: int):
        return self.db.get(Zone, zone_id)

    def get_by_code_postal(self, code_postal: str):
        return self.db.query(Zone).filter(
            Zone.code_postal == code_postal
        ).first()

    def get_all(
        self,
        page: int,
        size: int,
        q: str | None = None,
        sort: str = "id"
    ):
        query = self.db.query(Zone)

        if q:
            query = query.filter(
                or_(
                    Zone.nom.ilike(f"%{q}%"),
                    Zone.code_postal.ilike(f"%{q}%")
                )
            )

        total = query.count()

        if sort == "nom":
            query = query.order_by(Zone.nom.asc(), Zone.id)
        elif sort == "-nom":
            query = query.order_by(Zone.nom.desc(), Zone.id)
        else:
            query = query.order_by(Zone.id)

        offset = (page - 1) * size

        zones = query.offset(offset).limit(size).all()

        return zones, total

    def create(self, zone: Zone):
        self.db.add(zone)
        self.db.flush()
        return zone

    def update(self, zone: Zone):
        self.db.flush()
        return zone

    def delete(self, zone: Zone):
        self.db.delete(zone)
        self.db.flush()