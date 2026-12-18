from app.core.exceptions import NotFoundException, ConflictException


class ZoneNotFoundException(NotFoundException):
    pass


class ZoneAlreadyExistsException(ConflictException):
    pass