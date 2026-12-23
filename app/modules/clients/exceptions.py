from app.core.exceptions import ConflictException, NotFoundException


class ClientNotFound(NotFoundException):
    pass


class ClientConflict(ConflictException):
    pass
