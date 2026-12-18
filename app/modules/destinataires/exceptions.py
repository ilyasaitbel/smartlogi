from app.core.exceptions import ConflictException, NotFoundException


class DestinataireNotFound(NotFoundException):
    pass


class DestinataireConflict(ConflictException):
    pass
