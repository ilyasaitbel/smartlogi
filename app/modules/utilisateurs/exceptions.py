from app.core.exceptions import ConflictException, NotFoundException


class UtilisateurNotFoundException(NotFoundException):
    pass


class UtilisateurAlreadyExistsException(ConflictException):
    pass
