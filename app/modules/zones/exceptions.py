from app.core.exceptions import ConflictException, NotFoundException


class ZoneNotFound(NotFoundException):
    pass


class ZoneConflict(ConflictException):
    pass
