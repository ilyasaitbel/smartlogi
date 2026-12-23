"""Opérations CRUD communes ; les règles métier restent dans chaque service."""
from abc import ABC, abstractmethod
from collections.abc import Callable

from sqlalchemy import exists, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class CrudRepository:
    model = None
    search_fields: tuple[str, ...] = ()
    sort_fields: tuple[str, ...] = ("id",)

    def __init__(self, db: Session):
        self.db = db

    def get(self, item_id: int, *, lock: bool = False):
        return self.db.get(self.model, item_id, with_for_update=lock)

    def find(self, field, value):
        return self.db.scalar(select(self.model).where(getattr(self.model, field) == value))

    def has(self, *conditions):
        return self.db.scalar(select(exists().where(*conditions)))

    def list(self, page, size, q, sort, *conditions):
        query = select(self.model).where(*conditions)
        if q and q.strip() and self.search_fields:
            # % et _ tapés par l’utilisateur restent des caractères ordinaires.
            query = query.where(or_(*[
                getattr(self.model, field).icontains(q.strip(), autoescape=True)
                for field in self.search_fields
            ]))
        total = self.db.scalar(select(func.count()).select_from(query.subquery()))
        descending = sort.startswith("-")
        field = sort.lstrip("-")
        if field not in self.sort_fields:
            raise ValueError(f"Unsupported sort: {sort}")
        column = getattr(self.model, field)
        rows = self.db.scalars(
            query.order_by(column.desc() if descending else column.asc(), self.model.id.asc())
            .offset((page - 1) * size).limit(size)
        ).all()
        return rows, total

    def add(self, values):
        item = self.model(**values)
        self.db.add(item)
        return item

    def delete(self, item):
        self.db.delete(item)


def commit(db: Session, on_conflict: Callable[[], Exception]):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise on_conflict() from exc


class CrudContract(ABC):
    @abstractmethod
    def get(self, item_id: int, *, lock: bool = False): ...

    @abstractmethod
    def list(self, page, size, q, sort): ...

    @abstractmethod
    def create(self, data): ...

    @abstractmethod
    def update(self, item_id, data): ...

    @abstractmethod
    def delete(self, item_id): ...


class CrudService(CrudContract):
    unique_field = None

    def __init__(self, repo, mapper, not_found, conflict):
        self.repo = repo
        self.mapper = mapper
        self.not_found = not_found
        self.conflict = conflict

    def get(self, item_id, *, lock=False):
        item = self.repo.get(item_id, lock=lock)
        if item is None:
            raise self.not_found("Ressource introuvable.")
        return item

    def list(self, page, size, q, sort):
        items, total = self.repo.list(page, size, q, sort)
        return {"items": [self.mapper(x) for x in items], "total": total, "page": page, "size": size}

    def _validate(self, values, current=None):
        if self.unique_field:
            existing = self.repo.find(self.unique_field, values[self.unique_field])
            if existing and (current is None or current.id != existing.id):
                raise self.conflict(f"{self.unique_field} déjà utilisé.")

    def _check_delete(self, item):
        pass

    def create(self, data):
        values = data.model_dump()
        self._validate(values)
        item = self.repo.add(values)
        commit(self.repo.db, lambda: self.conflict("Création impossible : donnée déjà utilisée ou liée."))
        return self.mapper(item)

    def update(self, item_id, data):
        item = self.get(item_id, lock=True)
        values = data.model_dump()
        self._validate(values, item)
        for field, value in values.items():
            setattr(item, field, value)
        commit(self.repo.db, lambda: self.conflict("Modification impossible : donnée déjà utilisée ou liée."))
        return self.mapper(item)

    def delete(self, item_id):
        item = self.get(item_id, lock=True)
        self._check_delete(item)
        self.repo.delete(item)
        commit(self.repo.db, lambda: self.conflict("Suppression impossible : ressource liée."))
